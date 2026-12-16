# 5. Validation, security, migration and rollback

## 5.1 Validation criteria (automated in `.github/workflows/ci.yml`)
| Check | How | Gate |
|---|---|---|
| Behaviour preserved | `tests/test_regression.py` runs on upstream `backend.py` **and** `library.legacy_api` | 100 % pass |
| Equivalence | `tests/test_equivalence.py`: seeded 400-step random workload, every return value compared | identical |
| Defects fixed | `tests/test_known_defects.py` (strict xfail on upstream, pass on new), GUI tests under Xvfb | pass |
| Real data | tests open a copy of the shipped `library.db` (53 books) | pass |
| Coverage | pytest-cov, statement + branch, full suite with GUI | ≥ 90 % (actual 100 %) |
| Lint | flake8, max line 110 | 0 violations |
| Security | bandit `-ll` on `library/`, `app.py`; **no `# nosec` allowed** | 0 medium/high |
| Complexity | `radon cc -n C` | no function with CC > 10 |
| Compatibility | Python 3.11, 3.12, 3.13 matrix | pass |
| Smoke | CLI `list` / `search` on a copy of the shipped database | runs |

## 5.2 Security
* **Fixed:** SQL injection and crash through author/genre names (D1); wildcard misuse (D2). All SQL statements
  are constant strings with `?` parameters. Bandit before: 2 MEDIUM + 3 LOW; after: 0, with zero suppressions.
* **Error hiding removed:** 8 bare `except:` blocks.
* **Not addressed (limitations):** no user authentication (single-user desktop tool, out of scope); the SQLite file
  is not encrypted; no limits on input length. Threat model: the librarian is trusted, but data typed by them
  (e.g. author names copied from the web) must not break the database — this is what D1/D2 covered.

## 5.3 Migration risks
| Risk | Assessment | Control |
|---|---|---|
| Data migration | **None needed** — same schema, same `'NONE'` sentinel, same file | `test_reads_upstream_database_unchanged`, rollback rehearsal checks SHA-256 of `library.db` |
| Behaviour change for users | Borrow now asks for a borrower name; hyphenated titles now work | Communicated to librarians (governance 3.8) |
| Old scripts calling `backend.*` | Same function names in `library/legacy_api.py` | Regression + differential tests |
| Mixed use of old and new versions on one file | Both read/write the same columns and sentinel | Rollback rehearsal |

## 5.4 Rollback plan
| Level | Action | Time | Evidence |
|---|---|---|---|
| Application | `LIBRARY_IMPL=legacy python app.py` (Windows: `set LIBRARY_IMPL=legacy`) starts the unchanged upstream GUI on the same database | < 1 min | `evidence/rollback_rehearsal.txt` (both GUIs started, DB hash unchanged) |
| Release | `git checkout v0.2-baseline-measured` or `git revert -m 1 <merge-commit>` | minutes | tags in repository |
| Data | Before each release copy `library.db` to `library.db.bak-<date>`; restore by copying back | minutes | release checklist below |

**Rollback triggers:** a CI gate fails on `main`; a librarian reports a wrong loan status or missing book;
any exception in the GUI during the pilot month.

## 5.5 Release workflow (checklist)
1. Merge feature branch after green CI → 2. annotated tag `vX.Y` → 3. CI release job builds
`library-system-vX.Y.zip` → 4. back up `library.db` at the library → 5. install, start `python app.py` →
6. librarian acceptance check (search, borrow *Nineteen Eighty-Four*, return) → 7. keep `legacy/` until the pilot ends.
