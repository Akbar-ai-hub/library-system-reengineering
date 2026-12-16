#!/usr/bin/env bash
# Writes metrics/coverage.json. Needs Tk + Xvfb for the "full" numbers (CI installs them).
set -euo pipefail
PY=${PYTHON:-python}
pct() { "$PY" -m coverage report --format=total; }
"$PY" -m pytest tests --impl legacy --ignore=tests/gui -q -p no:cacheprovider --cov=legacy --cov-branch >/dev/null; b1=$(pct)
"$PY" -m pytest tests --impl refactored --ignore=tests/gui -q -p no:cacheprovider --cov=library --cov=app --cov-branch >/dev/null; a1=$(pct)
xvfb-run -a "$PY" -m pytest tests -q -p no:cacheprovider --cov=legacy --cov-branch >/dev/null; b2=$(pct)
xvfb-run -a "$PY" -m pytest tests -q -p no:cacheprovider --cov=library --cov=app --cov-branch >/dev/null; a2=$(pct)
mkdir -p metrics
printf '{"before_no_gui": %s, "after_no_gui": %s, "before_full": %s, "after_full": %s}\n' "$b1" "$a1" "$b2" "$a2" \
  | tee metrics/coverage.json
