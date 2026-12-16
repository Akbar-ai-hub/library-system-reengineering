# 7. Defense preparation

Study the answers until you can say them in your own words; examiners ask follow-up questions.

## 7.1 Likely questions
1. **Why this system?** A real third-party open-source project (MIT), small enough to analyse completely, with
   real history, real data (53 books) and real defects that matter to a business (wrong loan status).
2. **Is it legal to modify it?** Yes, MIT allows use, modification and redistribution if the copyright notice is
   kept; `LICENSE` is unchanged and the author is credited in README and `legacy/README.md`.
3. **Why a hybrid SDLC?** Fixed milestones from the course and sponsor (predictive frame), but legacy work is
   discovery-driven — D7 and the low-complexity finding appeared only during analysis — so one-week iterations,
   Kanban and PR-based changes inside.
4. **How did you estimate?** Three-point PERT per backlog item, E = (O+4M+P)/6; total ≈ 73 h, σ ≈ 3.3 h; capacity
   84 h gives a 15 % buffer; Could items are dropped first.
5. **Top risks?** Silent behaviour change (R1), untestable GUI (R2), academic integrity (R8). Mitigations:
   tests before changes, Xvfb harness, declaration and rehearsal.
6. **What did reverse engineering reveal?** Two files, `import *` coupling, global connection, code at import time,
   books identified by title, title parsed from screen text. Complexity low (avg 1.73) — so the debt is
   architectural, security and correctness, not complexity.
7. **What is a characterization test?** A test that records what the code *does now* (Feathers). Two of my first
   assumptions were wrong (ids continue after DELETE; "am" does not match "Animal Farm"), and the tests were
   corrected to the real behaviour — that is the point.
8. **How do you prove behaviour is unchanged?** Same tests on both implementations through one fixture, plus a
   seeded 400-step random differential test comparing every return value.
9. **How do you prove the defects are real?** Strict xfail: on upstream the tests must fail, otherwise pytest
   reports an error. D4 is shown on the real upstream GUI under Xvfb and in screenshots.
10. **Explain D4.** `main.py` keeps only text like " Nineteen Eighty-Four - George Orwell - …" and cuts the title at
    the first "-", giving "Nineteen Eighty"; the UPDATE matches no row, but the row is still greyed. Fix: keep book
    ids next to rows (`presenter.Row`).
11. **Explain the SQL injection.** `f'… WHERE name LIKE "{author}"'`; author `x" OR 1=1 --` makes the condition
    always true, so the book gets another author's id. Fix: constant SQL with `?` parameters; bandit 5 → 0 with
    no suppressions (CI fails if `nosec` appears).
12. **Why not rewrite as a web app or buy Koha?** Decision matrix 4.60 vs 2.80 / 2.20: data migration, retraining,
    hosting cost and risk for a single-user catalogue; the new service layer keeps a web front end possible later.
13. **What is branch by abstraction here?** `app.py` chooses the implementation via `LIBRARY_IMPL`;
    `legacy_api.py` offers the old function names on top of the new layers. Both use the same database.
14. **Rollback?** `LIBRARY_IMPL=legacy python app.py` in under a minute; no data migration because the schema is
    unchanged; rehearsed (`evidence/rollback_rehearsal.txt`, DB hash unchanged). Also git tags and DB backup.
15. **Lines of code doubled — is that worse?** LOC is not quality. Defects 5 → 0, lint 106 → 0, security 5 → 0,
    MI 52 → 77, testable code 37 % → 72 % without display. About 300 lines disappear when the legacy part is removed.
16. **What does the CI do?** Tests on Python 3.11–3.13; headless GUI tests; coverage ≥ 90 %; flake8; bandit;
    complexity gate; CLI smoke test; metrics as artefacts; on a `v*` tag, a release archive.
17. **Cyclomatic complexity / Maintainability Index?** CC = number of independent paths (decisions + 1). MI combines
    Halstead volume, CC and LOC into a 0–100 score (radon's variant).
18. **Limitations?** Small system, simulated stakeholders, CI run locally until pushed, D6 kept in compatibility API,
    no input validation yet.

## 7.2 Demonstration script (3–5 minutes)
```bash
python -m pytest tests -q --ignore=tests/gui            # behaviour + defects (4 expected failures on upstream)
python -m pytest tests/test_known_defects.py -v -rx      # show D1-D3: XFAIL on legacy, PASS on refactored
python -m library.cli search name Eighty-Four            # works without a display
python -m library.cli borrow 23 Aigerim && python -m library.cli search author orwell
LIBRARY_IMPL=legacy python app.py                        # Windows: set LIBRARY_IMPL=legacy && python app.py
#   -> borrow "Nineteen Eighty-Four": grey row, but CLI search shows it is NOT borrowed
python app.py                                            # refactored GUI: asks borrower, works
```
Then show `docs/06_evaluation.md` (before/after table) and the green CI run.
Before the demo back up the data: `cp library.db library.db.bak` (the upstream GUI always uses `./library.db`);
restore afterwards with `cp library.db.bak library.db`, or `git checkout library.db`.
