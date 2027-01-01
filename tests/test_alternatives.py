"""Tests for the Tunisian alternatives feature (Majda)."""
import json
from pathlib import Path

from app.catalog import Catalog

DATA_FILE = Path(__file__).resolve().parent.parent / "data" / "products.json"

SAMPLE = {
    "source": "test",
    "boycotted": [
        {"id": "t1", "brand": "Brand Cola", "products": [], "category": "soft-drinks", "reason": "test"},
        {"id": "t2", "brand": "Brand Tea", "products": [], "category": "tea", "reason": "test"},
    ],
    "alternatives": [
        {"name": "Local Soda", "brand": "Local", "category": "soft-drinks", "city": "Tunis"},
        {"name": "Local Coffee", "brand": "Local", "category": "coffee"},
    ],
}


def test_alternatives_have_same_category():
    result = Catalog(SAMPLE).search("brand cola")
    assert [a["name"] for a in result.alternatives] == ["Local Soda"]


def test_no_alternatives_for_clear_product():
    assert Catalog(SAMPLE).search("unknown thing").alternatives == []


def test_categories_are_sorted_and_unique():
    assert Catalog(SAMPLE).categories() == ["soft-drinks", "tea"]


def test_page_shows_alternative_cards(client):
    resp = client.get("/?q=Example+Cola")
    assert "Alternatives tunisiennes".encode() in resp.data
    assert b"Tunisian Soda A" in resp.data


def test_page_lists_tracked_categories(client):
    resp = client.get("/")
    assert "Catégories suivies".encode() in resp.data
    assert b"soft-drinks" in resp.data


def test_data_file_every_category_has_an_alternative():
    data = json.loads(DATA_FILE.read_text(encoding="utf-8"))
    alt_categories = {a["category"] for a in data["alternatives"]}
    for entry in data["boycotted"]:
        assert entry["category"] in alt_categories, f"no Tunisian alternative for {entry['brand']}"


def test_data_file_ids_are_unique():
    data = json.loads(DATA_FILE.read_text(encoding="utf-8"))
    ids = [e["id"] for e in data["boycotted"]]
    assert len(ids) == len(set(ids))
