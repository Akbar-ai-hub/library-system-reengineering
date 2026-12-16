# 2. Current-state analysis (reverse engineering of the upstream code)

All numbers below are reproducible; raw tool output is in `evidence/baseline_*`.

## 2.1 Life-cycle assessment
The upstream project followed an **ad-hoc / code-and-fix life cycle**: one developer, no requirements document,
no issue tracker use, no tests, no CI, no releases or tags. The README is the only documentation (3 sentences).
Operational procedures are done by editing source code (to reseed the database you uncomment lines 104–111 of
`backend.py`). The system is now in the **maintenance phase** without a maintenance process.

## 2.2 Repository history (`evidence/upstream_git_history.txt`)
| Date | Commit | Change |
|---|---|---|
| 2021-08-11 | `77605f0` Initial Commit | all code, `library.db`, `example.json` in one commit |
| 2021-08-11 | `89617fe` Fixed window size | main.py +13/−4 |
| 2021-09-14 | `da989be` / `6e89edf` | 1–2 line edits in main.py and backend.py (web editor) |
| 2021-11-16 | `feee482`, `bf7bb8d` | MIT licence added, merge |

Findings: a single author, 6 commits, inactive since November 2021, binary database committed to version control,
commit messages do not explain *why*. `main.py` is the change hotspot (3 of 4 code-changing commits).

## 2.3 Recovered architecture (current state)
Dependency graph recovered from source by `scripts/import_graph.py` (`evidence/baseline_import_graph.mmd`):

```mermaid
flowchart LR
    MAIN["main.py<br/>GUI + event handlers<br/>(runs at import: builds window, queries DB)"]
    BACK["backend.py<br/>DB functions<br/>(opens ./library.db at import)"]
    TK[tkinter]
    DB[(library.db<br/>books / authors / genres)]
    JSON[example.json]
    MAIN -. "from backend import *" .-> BACK
    MAIN -. "from tkinter import *" .-> TK
    BACK -->|"global cursor 'db', f-string SQL"| DB
    JSON -. "commented-out seed code" .-> BACK
```

Data model (unchanged by this project):
`authors(id, name)`, `genres(id, name)`, `books(id, name, author_id → authors, genre_id → genres, shelf CHAR(2), borrow TEXT)`,
where `borrow = 'NONE'` means "on the shelf", any other value means "borrowed".

**Key architectural observations**
* Two-layer "architecture" in name only: `main.py` reaches into the backend through `import *`, uses its global
  connection `sql` (`sql.close()` at the end of `main.py`), and contains business decisions (what "borrowed" means,
  how a selected row is mapped to a book).
* The GUI does not keep book ids. It stores only display text and later **parses the title back** out of it:
  `dash = name.index('-'); title = name[1:dash-1]` (main.py lines 88–89, 98–99, 111–112) → root cause of D4.
* Books are identified by **title**, not id, in `deleteBook`, `borrowBook`, `returnBook` → deleting one "Hamlet"
  deletes every book with that title.
* Import-time side effects: importing `backend` opens a database in the *current directory*; importing `main`
  builds and runs the window. Nothing can be unit-tested without a display and a file in the working directory.

## 2.4 Baseline metrics (`metrics/before.json`)
| Metric | Value | Comment |
|---|---|---|
| Files / LOC / SLOC | 2 / 258 / 219 | |
| Functions | 22 | 45 statements of `main.py` run at module level |
| Average / max cyclomatic complexity | 1.73 / 4 | **low** — complexity is *not* the problem here |
| Maintainability Index (avg / worst file) | 52.4 / 44.8 (`main.py`) | |
| flake8 violations (max line 110) | **106** | 48× F405 + 2× F403 (wildcard imports), 8× E722 bare `except`, 22× E302 … |
| Bandit findings | 2 MEDIUM (B608 SQL injection, `backend.py:52,58`) + 3 LOW (B110 `try/except/pass`) | |
| Automated tests before project | 0 | |
| Coverage achievable without a display | 37 % | `main.py` 0 % — untestable |

## 2.5 Code smells, defects and technical-debt hotspots
| ID | Finding | Location | Type | Impact | Priority |
|---|---|---|---|---|---|
| D1 | SQL built with f-strings: crash on `"`; injection `x" OR 1=1 --` re-uses another author | backend.py 52, 58 | Security / defect | Crash, wrong data | **Critical** |
| D2 | `LIKE "{author}"` treats `%`/`_` as wildcards → book assigned to wrong author | backend.py 52, 58 | Defect | Silent data corruption | High |
| D3 | `author_id = (SELECT … LIKE ?)` returns only the first matching author | backend.py 76, 79 | Defect | Incomplete search | Medium |
| D4 | Title parsed from display text at first `-` → borrow/remove fail for hyphenated titles | main.py 88–112 | Defect (design) | Wrong loan status shown | **Critical** |
| D5 | GUI always borrows with empty borrower name `''` | main.py 99 | Missing function | Who has the book is unknown | High |
| D6 | Books identified by title, not id; delete removes all copies | backend.py 68–100 | Design debt | Data loss | Medium |
| D7 | Shipped `library.db` ≠ `example.json` ("The Tempest" missing); binary DB in VCS | repository | Data / process debt | Not reproducible | Low |
| S1 | God script: GUI, event handling and logic at module level, import-time side effects | main.py, backend.py | Architecture debt | Untestable | **Critical** |
| S2 | Wildcard imports (`from backend import *`, `from tkinter import *`) | main.py 2, 4 | Code smell | Hidden coupling, 48 F405 | High |
| S3 | Bare `except:` / `except: pass` (8×) | both | Code smell | Hides real errors | Medium |
| S4 | Duplicated code: `borrow()` and `returnB()` almost identical; 4 copies of selection handling | main.py 82–115 | Code smell | Change in 4 places | Medium |
| S5 | Unbounded recursion in `newBook` instead of get-or-create | backend.py 51–66 | Code smell | Hard to follow | Low |
| S6 | Configuration by commenting code; magic string `'NONE'`; unused `os` | backend.py 102–111 | Code smell | Ops risk | Low |
| S7 | No tests, no CI, no release process | repository | Process debt | Every change risky | **Critical** |

**Prioritisation** (risk × likelihood of change; the sponsor's goal is correct loan data and future extension):
S7 → D4 → D1 → S1 → D2 → D5 → S2 → D3 → S3/S4 → D6, D7, S5, S6.
D6 (id-based identification) is fixed in the new GUI/CLI but intentionally **kept** in the compatibility API.

## 2.6 Proof that the defects are real
* `tests/test_known_defects.py` — D1, D1-injection, D2, D3 run against the unchanged upstream `backend.py`
  as **strict xfail** (the test would error if the upstream code unexpectedly passed).
* `tests/gui/test_legacy_gui_defects.py` — executes the unchanged upstream `main.py` under Xvfb on the real
  `library.db` and shows D4: after "Borrow Book" on *Nineteen Eighty-Four* the row is grey but the database
  still says `NONE`; after "Remove Book" the row is gone but the book is still in the database.
  Screenshot: `docs/screenshots/legacy_gui_after_borrow_1984.png`.
