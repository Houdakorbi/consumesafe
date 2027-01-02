"""Shared helpers to read findings out of SARIF 2.1.0 reports (Semgrep, Trivy, Gitleaks...)."""
from __future__ import annotations

import json
from pathlib import Path

LEVEL_RANK = {"error": 3, "warning": 2, "note": 1, "none": 0}


def load_findings(paths: list[str]) -> list[dict]:
    """Return a flat list of findings: tool, rule, level, message, file, line."""
    findings: list[dict] = []
    for p in paths:
        path = Path(p)
        if not path.is_file():
            continue
        try:
            sarif = json.loads(path.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, UnicodeDecodeError):
            continue
        for run in sarif.get("runs", []):
            tool = run.get("tool", {}).get("driver", {}).get("name", path.stem)
            rules = {r.get("id"): r for r in run.get("tool", {}).get("driver", {}).get("rules", [])}
            for res in run.get("results", []):
                rule_id = res.get("ruleId", "unknown")
                rule = rules.get(rule_id, {})
                level = res.get("level") or rule.get("defaultConfiguration", {}).get("level", "warning")
                loc = (res.get("locations") or [{}])[0].get("physicalLocation", {})
                findings.append({
                    "tool": tool,
                    "rule": rule_id,
                    "level": level,
                    "message": (res.get("message", {}).get("text") or "").strip(),
                    "file": loc.get("artifactLocation", {}).get("uri", "?"),
                    "line": loc.get("region", {}).get("startLine"),
                })
    findings.sort(key=lambda f: LEVEL_RANK.get(f["level"], 0), reverse=True)
    return findings
