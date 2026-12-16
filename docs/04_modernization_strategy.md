# 4. Modernization strategy and target design

## 4.1 Feasible alternatives
| Option | Description | Advantages | Disadvantages |
|---|---|---|---|
| A. Stabilise only | Add tests and patch D1–D4 in place, keep the structure | Cheapest; tiny diff | GUI stays untestable, `import *`, global state; next change equally risky |
| **B. Incremental refactoring (chosen)** | Tests first, then extract data, service and presentation layers behind a backend-compatible API; keep upstream code for rollback (branch by abstraction) | Low risk, measurable, reversible, same data and UI | More files; temporary duplicate implementation |
| C. Rewrite as web application (e.g. Flask + SQLite) | New system, migrate users | Multi-user, modern UI | Librarians retrain, new hosting cost, no spec to rewrite from, long |
| D. Replace with off-the-shelf library software (e.g. Koha) | Buy/adopt instead of build | Rich features, community | Server, data migration, training, heavy for a 53-book catalogue |

## 4.2 Weighted decision matrix (scores 1–5, 5 = best)
| Criterion (weight) | A | **B** | C | D |
|---|---|---|---|---|
| Regression / business-disruption risk (25 %) | 5 | 4 | 1 | 2 |
| Fixes defects and security debt (20 %) | 1 | 5 | 5 | 4 |
| Maintainability and testability gain (20 %) | 1 | 5 | 5 | 2 |
| Effort and schedule fit (15 %) | 5 | 4 | 1 | 2 |
| Rollback ease (10 %) | 5 | 5 | 2 | 1 |
| Operating cost / no new infrastructure (10 %) | 5 | 5 | 2 | 1 |
| **Weighted score** | 3.40 | **4.60** | 2.80 | 2.20 |

**Selected strategy: B — incremental refactoring with branch by abstraction.**
Option A was rejected because the main debt (S1, untestable script) would remain; C and D solve problems the
sponsor does not have (multi-user, web) at high cost and with data-migration risk. B also keeps the path to C open:
the new service layer can later be reused by a web front end.

## 4.3 Refactorings applied (catalogue names after Fowler, *Refactoring*)
| Debt | Refactoring |
|---|---|
| S1 god script, import-time side effects | *Extract Class* (`LibraryApp`, `LibraryService`, `LibraryRepository`), *Introduce Parameter Object*/DI (connection passed in), `main()` entry point |
| D1, D2 string SQL | *Replace string building with parameterised query*; constant SQL strings only; exact `= ? COLLATE NOCASE` lookup |
| D3 | Correct sub-query (`IN` instead of `=`) |
| D4, D6 title parsing | *Replace Data Value with Object* (`Book`, `Row(book_id, text)`): the GUI keeps ids, never parses text |
| D5 | Borrower name dialog (injectable for tests) |
| S2 `import *` | Explicit imports |
| S3 bare except | Removed; `DROP TABLE IF EXISTS`; only `tk.TclError` caught for an optional icon |
| S4 duplication | *Extract Function* (`selected_book_id`, `refresh`, `build_rows`) |
| S5 recursion | *Replace Recursion with Iteration*: `get_or_create_author/genre` |
| S6 config by comments | `config.py` (`LIBRARY_DB`, `NOT_BORROWED`); `seed` CLI command replaces commented code |

## 4.4 Target architecture
```mermaid
flowchart TD
    USER[Librarian] --> APP{{app.py<br/>LIBRARY_IMPL switch}}
    APP -->|refactored, default| GUI[library/gui.py<br/>LibraryApp — Tk widgets only]
    APP -->|legacy, rollback| LEG[legacy/main.py + backend.py<br/>unchanged upstream]
    SCRIPT[Scripts / automation] --> CLI[library/cli.py]
    OLD[Old callers of backend.*] --> COMPAT[library/legacy_api.py<br/>same function names]
    GUI --> PRES[library/presenter.py<br/>row text, Row with book id]
    GUI --> SVC
    CLI --> SVC
    COMPAT --> SVC[library/services.py<br/>LibraryService — use cases]
    SVC --> REPO[library/repository.py<br/>constant, parameterised SQL]
    SVC --> MOD[library/models.py · config.py]
    REPO --> DBM[library/db.py] --> DB[(library.db<br/>schema unchanged)]
    LEG --> DB
```
Design principles: separation of concerns (presentation / application / data), dependency injection (the
connection and dialogs are passed in, so tests replace them), no work at import time, identity by primary key,
**database schema and file unchanged** (no data migration; both implementations can use the same file).

## 4.5 Implementation roadmap
| Step | Done in | Status |
|---|---|---|
| 1 Fork with upstream history, move upstream files to `legacy/` | `chore/move-legacy` | done |
| 2 Characterization + defect tests, GUI harness, baseline CI | `test/characterization`, `ci/baseline-metrics` | done, tag v0.2 |
| 3 Data layer, service, compatibility API, differential test | `refactor/data-layer` | done |
| 4 Id-based GUI, CLI, rollback switch, full CI | `refactor/gui-cli-switch` | done, tag v1.0 |
| 5 Pilot: librarians use refactored GUI for one month, legacy kept for rollback | next | planned |
| 6 Remove `legacy/` after a stable release; B14 input validation; optional web front end on `LibraryService` | later | backlog |
