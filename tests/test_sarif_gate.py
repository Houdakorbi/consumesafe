"""Tests for the SARIF severity gate used to block the pipeline (Majda)."""
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from sarif_common import load_findings  # noqa: E402

GATE = ROOT / "scripts" / "sarif_gate.py"


def make_sarif(tmp_path, results, rules=None):
    sarif = {"version": "2.1.0", "runs": [{
        "tool": {"driver": {"name": "Semgrep", "rules": rules or []}},
        "results": results,
    }]}
    path = tmp_path / "report.sarif"
    path.write_text(json.dumps(sarif), encoding="utf-8")
    return path


def finding(rule, level=None, file="app/x.py", line=3):
    res = {"ruleId": rule, "message": {"text": rule},
           "locations": [{"physicalLocation": {"artifactLocation": {"uri": file}, "region": {"startLine": line}}}]}
    if level:
        res["level"] = level
    return res


def run_gate(path, level="error"):
    return subprocess.run([sys.executable, str(GATE), str(path), "--fail-on", level],
                          capture_output=True, text=True).returncode


def test_findings_are_sorted_most_severe_first(tmp_path):
    path = make_sarif(tmp_path, [finding("low", "note"), finding("high", "error")])
    assert [f["rule"] for f in load_findings([str(path)])] == ["high", "low"]


def test_level_comes_from_rule_when_result_has_none(tmp_path):
    rules = [{"id": "r1", "defaultConfiguration": {"level": "error"}}]
    path = make_sarif(tmp_path, [finding("r1")], rules)
    assert load_findings([str(path)])[0]["level"] == "error"


def test_missing_or_broken_reports_are_ignored(tmp_path):
    broken = tmp_path / "broken.sarif"
    broken.write_text("not json", encoding="utf-8")
    assert load_findings([str(broken), str(tmp_path / "missing.sarif")]) == []


def test_gate_fails_on_error(tmp_path):
    assert run_gate(make_sarif(tmp_path, [finding("ssti", "error")])) == 1


def test_gate_passes_on_warning_only(tmp_path):
    assert run_gate(make_sarif(tmp_path, [finding("style", "warning")])) == 0


def test_gate_passes_on_clean_report(tmp_path):
    assert run_gate(make_sarif(tmp_path, [])) == 0
