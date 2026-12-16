#!/usr/bin/env python3
"""Collect maintainability / quality / security metrics for one or more source paths.

Usage: python scripts/collect_metrics.py <label> <path> [<path> ...]
Writes metrics/<label>.json and prints it.
"""
import json
import subprocess
import sys
from pathlib import Path


def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True)


def collect(label, targets):
    cc = json.loads(run(["radon", "cc", "-j", "-s", *targets]).stdout or "{}")
    mi = json.loads(run(["radon", "mi", "-j", *targets]).stdout or "{}")
    raw = json.loads(run(["radon", "raw", "-j", *targets]).stdout or "{}")
    raw = {k: v for k, v in raw.items() if v["sloc"] > 0}  # ignore empty files
    mi = {k: v for k, v in mi.items() if k in raw}

    blocks = [b for f in cc.values() for b in f if isinstance(b, dict)]
    complexities = [b["complexity"] for b in blocks]

    # --isolated: ignore setup.cfg (which excludes legacy/) so both sides are measured the same way
    flake = run(["flake8", "--isolated", "--count", "--max-line-length=110", "-qq", *targets])
    flake_count = int((flake.stdout.strip().splitlines() or ["0"])[-1])

    bandit = json.loads(run(["bandit", "-r", *targets, "-f", "json", "-q"]).stdout or "{}")
    sev = {"LOW": 0, "MEDIUM": 0, "HIGH": 0}
    for issue in bandit.get("results", []):
        sev[issue["issue_severity"]] += 1

    return {
        "label": label,
        "files": len(raw),
        "loc": sum(v["loc"] for v in raw.values()),
        "sloc": sum(v["sloc"] for v in raw.values()),
        "functions": len(blocks),
        "avg_cc": round(sum(complexities) / len(complexities), 2) if complexities else 0,
        "max_cc": max(complexities, default=0),
        "functions_cc_gt_5": sum(1 for x in complexities if x > 5),
        "avg_maintainability_index": round(sum(v["mi"] for v in mi.values()) / len(mi), 1) if mi else 0,
        "min_maintainability_index": round(min((v["mi"] for v in mi.values()), default=0), 1),
        "flake8_violations": flake_count,
        "bandit_low": sev["LOW"], "bandit_medium": sev["MEDIUM"], "bandit_high": sev["HIGH"],
    }


def main():
    label, targets = sys.argv[1], sys.argv[2:]
    result = collect(label, targets)
    Path("metrics").mkdir(exist_ok=True)
    Path(f"metrics/{label}.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
