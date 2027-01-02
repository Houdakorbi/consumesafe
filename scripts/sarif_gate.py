#!/usr/bin/env python3
"""Fail the build when a SARIF report contains findings at or above a level.

Usage: sarif_gate.py report.sarif [more.sarif] --fail-on error|warning|note
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from sarif_common import LEVEL_RANK, load_findings  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("reports", nargs="+")
    parser.add_argument("--fail-on", default="error", choices=["error", "warning", "note"])
    args = parser.parse_args()

    threshold = LEVEL_RANK[args.fail_on]
    findings = load_findings(args.reports)
    blocking = [f for f in findings if LEVEL_RANK.get(f["level"], 0) >= threshold]

    print(f"{len(findings)} finding(s), {len(blocking)} at level >= {args.fail_on}")
    for f in blocking:
        print(f"  [{f['level'].upper()}] {f['tool']} {f['rule']} - {f['file']}:{f['line']}")
    return 1 if blocking else 0


if __name__ == "__main__":
    sys.exit(main())
