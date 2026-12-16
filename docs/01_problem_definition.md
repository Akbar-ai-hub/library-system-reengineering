# 1. Problem definition

## 1.1 System context
**System:** *Library Management System GUI* by Abhinav Sinha —
https://github.com/AbhiSinha08/Library-Manangement-System-GUI (MIT License, 6 upstream commits,
2021-08-11 … 2021-11-16, last commit `bf7bb8d`). It is an existing third-party open-source codebase; this project
did not write the original code.

The application is a desktop tool (Python 3, Tkinter, SQLite) that a small library (e.g. a school or college
library) uses to keep a catalogue of books, search it by title/author/genre, mark books as borrowed/returned,
add and remove books. Upstream it consists of `backend.py` (111 lines, database functions), `main.py`
(147 lines, GUI), a seed file `example.json` and a binary database `library.db` with 53 books.

**Usage scenario for this project:** a library has used the tool for several years with its catalogue in
`library.db`. It now wants to extend it (borrower tracking, scripting/automation, more search options), but the
developer who inherited the code cannot change it safely.

## 1.2 Business problem
1. **Wrong loan status.** For a title that contains a hyphen (e.g. *Nineteen Eighty-Four*), "Borrow Book" greys
   the row out on screen but never updates the database; "Remove Book" hides the row but keeps the book
   (defect D4, proved on the real data in `tests/gui/test_legacy_gui_defects.py`).
2. **No record of who borrowed a book.** The GUI always stores an empty borrower name (D5).
3. **Crashes and corrupted catalogue data** when an author name contains `"` (crash) or `%`/`_`
   (book silently assigned to another author); a crafted author name changes the SQL query (D1, D2).
4. **Incomplete search:** searching an author returns only books of the first matching author (D3).
5. **Change is risky and slow:** 0 automated tests, no CI, GUI and logic mixed in one script that runs at import
   time, `import *`, bare `except:`; reseeding requires editing source code (uncommenting lines).
6. **Data drift:** the shipped `library.db` cannot be reproduced from `example.json` (54 vs 53 books) (D7).

## 1.3 Stakeholders
| Stakeholder | Interest / need | Influence | Engagement |
|---|---|---|---|
| Library manager (sponsor) | Correct loan records, low cost, no disruption | High | Approves scope, milestone demos |
| Librarians (end users) | Same familiar screen, reliable buttons | Medium | Acceptance of GUI behaviour |
| Readers (borrowers) | Correct availability information | Low | Indirect (via librarians) |
| Maintainer / developer (student) | Testable, understandable code | High | Does the work |
| Upstream author (A. Sinha) | Attribution under MIT licence | Low | Licence and credit kept |
| Course instructor (examiner) | Evidence of method and results | High | Assessment, defense |

## 1.4 Constraints
* **Data:** the existing `library.db` must keep working unchanged (no schema change, no data migration).
* **Users:** the look and buttons of the GUI stay the same.
* **Technology:** Python standard library only at run time (tkinter, sqlite3); runs offline on Windows/Linux.
* **Licence:** MIT — the original copyright notice (`LICENSE`) must be kept.
* **Resources:** one developer, about 6 weeks, no budget.

## 1.5 Modernization objectives and success criteria
| ID | Objective | Measurable success criterion | Result (see 06_evaluation.md) |
|---|---|---|---|
| O1 | Preserve behaviour | All characterization tests pass on legacy **and** refactored code; 400-step random differential test identical | Met |
| O2 | Remove defects D1–D4 | Each defect has a test that **fails on upstream** (strict xfail) and **passes** after refactoring | Met (D1–D4; D5 fixed in GUI) |
| O3 | Security | Bandit medium/high = 0 with **no** `nosec` suppressions; no SQL built from strings | Met (5 → 0 findings) |
| O4 | Maintainability | Average Maintainability Index ≥ 65; flake8 violations = 0; no wildcard imports / bare except | Met (52.4 → 77.4; 106 → 0) |
| O5 | Testability | Statement+branch coverage ≥ 90 % incl. GUI; logic testable without a display | Met (74 % → 100 %; no-GUI 37 % → 72 %) |
| O6 | Safe delivery | CI with quality gates; rollback to upstream GUI in < 1 minute without data migration | Met (`LIBRARY_IMPL=legacy`) |
