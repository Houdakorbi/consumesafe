"""Product catalog: loads the boycott list and Tunisian alternatives, and searches it."""
from __future__ import annotations

import difflib
import json
import unicodedata
from dataclasses import dataclass, field
from pathlib import Path


def normalize(text: str) -> str:
    """Lowercase, strip accents and extra spaces so 'Café ' matches 'cafe'."""
    text = unicodedata.normalize("NFKD", text or "")
    text = "".join(c for c in text if not unicodedata.combining(c))
    return " ".join(text.lower().split())


@dataclass
class SearchResult:
    query: str
    boycotted: bool
    match: dict | None = None
    alternatives: list[dict] = field(default_factory=list)
    suggestions: list[str] = field(default_factory=list)


class Catalog:
    FUZZY_CUTOFF = 0.8

    def __init__(self, data: dict):
        self.source = data.get("source", "unknown")
        self.boycotted = data.get("boycotted", [])
        self.alternatives = data.get("alternatives", [])
        # index: normalized brand or product name -> boycott entry
        self._index: dict[str, dict] = {}
        for entry in self.boycotted:
            self._index[normalize(entry["brand"])] = entry
            for product in entry.get("products", []):
                self._index[normalize(product)] = entry

    @classmethod
    def from_file(cls, path: str | Path) -> "Catalog":
        with open(path, encoding="utf-8") as fh:
            return cls(json.load(fh))

    def alternatives_for(self, category: str) -> list[dict]:
        """Tunisian products of the same category as a boycotted product."""
        if not category:
            return []
        return [a for a in self.alternatives if a.get("category") == category]

    def categories(self) -> list[str]:
        return sorted({e.get("category") for e in self.boycotted if e.get("category")})

    def search(self, query: str) -> SearchResult:
        q = normalize(query)
        if not q:
            return SearchResult(query=query, boycotted=False)

        # 1. exact match on a brand or product name
        entry = self._index.get(q)
        # 2. partial match: the query contains a brand, e.g. "example cola 33cl"
        if entry is None:
            for key, candidate in self._index.items():
                if len(key) >= 4 and key in q:
                    entry = candidate
                    break
        # 3. fuzzy match to tolerate typos, e.g. "exemple cola"
        if entry is None:
            close = difflib.get_close_matches(q, self._index.keys(), n=1, cutoff=self.FUZZY_CUTOFF)
            if close:
                entry = self._index[close[0]]

        if entry is not None:
            return SearchResult(
                query=query,
                boycotted=True,
                match=entry,
                alternatives=self.alternatives_for(entry.get("category")),
            )

        suggestions = difflib.get_close_matches(q, self._index.keys(), n=3, cutoff=0.5)
        return SearchResult(query=query, boycotted=False, suggestions=suggestions)
