#!/usr/bin/env python3
"""Markdown before/after table from metrics/before.json, metrics/after.json and metrics/coverage.json."""
import json
from pathlib import Path

before = json.loads(Path("metrics/before.json").read_text())
after = json.loads(Path("metrics/after.json").read_text())
coverage_file = Path("metrics/coverage.json")
coverage = json.loads(coverage_file.read_text()) if coverage_file.exists() else None

ROWS = [("Python files", "files"), ("Lines of code (LOC)", "loc"), ("Source LOC (SLOC)", "sloc"),
        ("Functions / methods", "functions"), ("Average cyclomatic complexity", "avg_cc"),
        ("Max cyclomatic complexity", "max_cc"), ("Functions with CC > 5", "functions_cc_gt_5"),
        ("Average Maintainability Index", "avg_maintainability_index"),
        ("Lowest-file Maintainability Index", "min_maintainability_index"),
        ("flake8 violations", "flake8_violations"), ("Bandit LOW", "bandit_low"),
        ("Bandit MEDIUM", "bandit_medium"), ("Bandit HIGH", "bandit_high")]

print("| Metric | Before (upstream) | After (refactored) |")
print("|---|---|---|")
for title, key in ROWS:
    print(f"| {title} | {before[key]} | {after[key]} |")
if coverage:
    print(f"| Statement coverage, characterization suite only (no GUI) | {coverage['before_no_gui']}% | "
          f"{coverage['after_no_gui']}% |")
    print(f"| Statement+branch coverage, full suite incl. headless GUI | {coverage['before_full']}% | "
          f"{coverage['after_full']}% |")
