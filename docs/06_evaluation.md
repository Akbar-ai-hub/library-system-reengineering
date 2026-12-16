# 6. Evaluation (before / after)

Sources: `metrics/before.json`, `metrics/after.json`, `metrics/coverage.json`, `evidence/`.
Reproduce: see README "Reproduce the evidence". "Before" = upstream `legacy/`; "after" = `library/` + `app.py`.

## 6.1 Quantitative results
| Metric | Before (upstream) | After (refactored) |
|---|---|---|
| Python files | 2 | 10 |
| Lines of code (LOC) | 258 | 584 |
| Source LOC (SLOC) | 219 | 401 |
| Functions / methods | 22 | 80 |
| Average cyclomatic complexity | 1.73 | 1.54 |
| Max cyclomatic complexity | 4 | 3 |
| Functions with CC > 5 | 0 | 0 |
| Average Maintainability Index | 52.4 | 77.4 |
| Lowest-file Maintainability Index | 44.8 | 53.2 |
| flake8 violations | 106 | 0 |
| Bandit LOW | 3 | 0 |
| Bandit MEDIUM | 2 | 0 |
| Bandit HIGH | 0 | 0 |
| Statement coverage, characterization suite only (no GUI) | 37% | 72% |
| Statement+branch coverage, full suite incl. headless GUI | 74% | 100% |

Structural debt counters (`evidence/structural_debt_counters.txt`):

| Counter | Before | After |
|---|---|---|
| Wildcard imports | 2 | 0 |
| Bare `except:` | 8 | 0 |
| SQL statements built with f-strings | 2 | 0 |
| Code executed at import time (DB connection / window) | yes / yes | no / no |
| Books identified in the GUI by | parsed title text | primary key |
| Known defects D1–D5 present | 5 | 0 |
| Automated tests | 0 | 61 (57 pass + 4 expected failures on upstream) |

## 6.2 Functional results
| Scenario on the real `library.db` | Upstream | Refactored |
|---|---|---|
| Borrow *Nineteen Eighty-Four* in the GUI | row grey, DB still `NONE` | DB `Aigerim`, row grey |
| Remove *Nineteen Eighty-Four* in the GUI | hidden, still in DB | deleted |
| Add a book by `Dwayne "The Rock" Johnson` | `sqlite3.OperationalError` | stored |
| Add a book by author `W%` | assigned to *William Shakespear* | new author `W%` |
| Search author "Rowling" with two Rowling spellings | first author only | both |
| Use without a display (scripts, CI) | impossible | `python -m library.cli …` |
| Reseed from `example.json` | edit source code | `python -m library.cli seed example.json --rebuild` |

## 6.3 Interpretation (honest reading)
* **Complexity was not the problem.** Upstream average CC was already 1.73 (max 4); after the refactoring it is
  1.54 (max 3). The debt was architectural (S1), security (D1/D2), correctness (D3–D5) and process (S7) —
  which is why the evaluation relies on defect tests, coverage, lint/security findings and structural counters
  rather than on complexity alone.
* **Maintainability Index** improved on average from 52.4 to 77.4; the lowest file went from 44.8 (`main.py`)
  to 53.2 (`library/services.py`, a dense file of short methods). MI penalises size, so this is the next
  candidate if the service grows.
* **Size grew** (SLOC 219 → 401, functions 22 → 80) because of explicit layers, docstrings, the CLI (new
  feature) and the compatibility API that exists only for the migration period. Fewer lines is not the goal; lower
  change risk is. After the pilot, deleting `legacy/` and `legacy_api.py` removes about 300 lines.
* **Testability:** without a display, the tests can now execute 72 % of the application (37 % before; the GUI
  script was 0 %). With the headless GUI harness both versions can be tested; the new one is fully covered
  (100 % statement + branch), the upstream one reaches 74 % because its GUI was driven only for the defect scenarios (it is being replaced, so writing full GUI tests for it was not worth the effort).
* **Behaviour:** 15 characterization tests × 2 implementations and a 400-step differential test give identical
  results; the only intended differences are the five documented defect fixes.

## 6.4 Limitations
1. The system is small (258 LOC, 53 books). The method scales, but the absolute numbers do not prove much about
   large systems.
2. Static metrics only (radon, flake8, bandit) plus tests; no mutation testing, no performance benchmark
   (not a concern at this data size), no usability study with real librarians — the stakeholders are simulated.
3. The CI workflow was executed **locally step by step** (`evidence/ci_local_run.txt`); it runs on GitHub Actions
   only after the repository is pushed.
4. The compatibility API intentionally keeps D6 (delete/borrow by title) for old callers.
5. Input validation (empty titles, shelf format) is still missing (backlog B14).
6. Effort figures in `03_governance_plan.md` are estimates, not time-tracked actuals.
