# Library Management System — reengineering project

Course **SFT7303 Software Development Management and Reengineering**, final project,
topic 2 *Technical debt management and refactoring*.

**Subject system:** the open-source [Library-Manangement-System-GUI](https://github.com/AbhiSinha08/Library-Manangement-System-GUI)
by Abhinav Sinha (Python, Tkinter, SQLite, MIT License). Its full Git history is kept in this repository;
the original files are unchanged under `legacy/`.

What was done: reverse engineering and technical-debt analysis, characterization tests on the upstream code,
proof of 5 real defects (including a GUI defect reproduced on the real data), incremental refactoring into layers
behind a compatibility API, a CLI, CI/CD with quality gates and a one-line rollback.

## Run
Requires Python 3.11+ with Tkinter (included in the python.org installers for Windows/macOS;
on Ubuntu `sudo apt install python3-tk`). No third-party packages are needed to run the application.
```bash
python app.py                              # refactored GUI (uses ./library.db)
LIBRARY_IMPL=legacy python app.py          # rollback: original upstream GUI, same database
                                           # Windows cmd:  set LIBRARY_IMPL=legacy && python app.py
python -m library.cli list                 # command line, no display needed
python -m library.cli search author orwell
python -m library.cli borrow 23 Aigerim
python -m library.cli seed example.json --rebuild --db fresh.db
```

## Reproduce the evidence
```bash
pip install -r requirements-dev.txt
python -m pytest tests -q --ignore=tests/gui          # 45 passed, 4 xfailed (expected upstream defects)
xvfb-run -a python -m pytest tests -q                  # incl. GUI tests (Linux + Xvfb): 57 passed, 4 xfailed
python scripts/collect_metrics.py before legacy
python scripts/collect_metrics.py after library app.py
bash scripts/coverage_summary.sh                       # needs Xvfb
python scripts/compare_metrics.py                      # before/after table
python scripts/import_graph.py legacy                  # recovered dependency graph (Mermaid)
```

## Repository layout
| Path | Content |
|---|---|
| `legacy/` | upstream `backend.py`, `main.py`, README — unchanged, used for tests and rollback |
| `library/` | refactored code: `config`, `db`, `models`, `repository`, `services`, `presenter`, `gui`, `cli`, `legacy_api` |
| `app.py` | entry point with the `LIBRARY_IMPL` rollback switch |
| `tests/` | characterization, defect, differential, CLI tests; `tests/gui/` headless GUI tests |
| `scripts/` | metrics, coverage summary, dependency-graph recovery |
| `.github/workflows/ci.yml` | CI: test matrix, GUI job, quality gates, release job on `v*` tags |
| `docs/` | 01 problem · 02 current state · 03 governance · 04 strategy · 05 validation/rollback · 06 evaluation · 07 defense · sources/AI |
| `evidence/`, `metrics/` | saved tool outputs, before/after metrics, screenshots in `docs/screenshots/` |
| `library.db`, `example.json`, `icon.png` | upstream data and assets |

## Git history
```bash
git log --graph --oneline --decorate     # upstream commits (2021) followed by project branches and tags
git log --follow --oneline legacy/main.py
```
Tags: `v0.1-upstream-baseline`, `v0.2-baseline-measured`, `v1.0-refactored`, `v1.1-documented`.

## Licence
Upstream code © 2021 Abhinav Sinha, MIT License (`LICENSE`). Project additions are released under the same licence.
