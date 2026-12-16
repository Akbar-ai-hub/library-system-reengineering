# 3. Project governance plan

## 3.1 SDLC comparison and chosen approach
| Criterion | Predictive (Waterfall) | Iterative / Agile (Scrum, Kanban) | **Hybrid (chosen)** |
|---|---|---|---|
| Are requirements known up front? | Required | Evolve | Objectives fixed (O1–O6), tasks discovered while reverse engineering |
| Fit for legacy work (defects found during analysis, e.g. D7) | Poor — late discovery is costly | Good | **Good** |
| Fixed academic deadline and deliverables | Good | Medium | **Good** — milestones are fixed |
| Overhead for one developer | Low | Scrum ceremonies are heavy | Light Kanban board + weekly review |
| Risk control | Late testing | Continuous testing | Tests first, CI on every merge |

**Decision:** hybrid — a predictive frame of six fixed milestones (required by the course timetable and the
sponsor) with one-week iterations inside, a Kanban board (To do / Doing / Review / Done), short-lived branches,
pull requests and CI (Agile/DevOps practices).

## 3.2 Scope
**In scope:** analysis of the upstream code and history; characterization and defect tests; headless GUI test
harness; refactoring into layers with a compatibility API; id-based GUI (fixes D4/D5); CLI; rollback switch;
CI/CD with quality gates and release job; metrics; documentation.
**Out of scope:** new database schema, web or mobile version, user accounts, due dates/fines, input validation
rules (backlog B14), contributing changes back upstream.

## 3.3 Prioritised backlog (MoSCoW) and three-point estimates
PERT expected effort E = (O + 4M + P) / 6, hours.
| ID | Backlog item | Priority | O | M | P | E |
|---|---|---|---|---|---|---|
| B1 | Select system, licence check, define objectives | Must | 2 | 3 | 5 | 3.2 |
| B2 | Repository history + architecture recovery | Must | 3 | 4 | 7 | 4.3 |
| B3 | Characterization tests for backend | Must | 4 | 6 | 10 | 6.3 |
| B4 | Defect tests D1–D3 (strict xfail) | Must | 2 | 3 | 5 | 3.2 |
| B5 | Headless GUI harness + D4 reproduction | Must | 3 | 5 | 9 | 5.3 |
| B6 | Baseline metrics + baseline CI | Must | 3 | 4 | 6 | 4.2 |
| B7 | Repository + service layer (parameterised SQL) | Must | 4 | 6 | 9 | 6.2 |
| B8 | Compatibility API + differential test | Must | 3 | 5 | 8 | 5.2 |
| B9 | Id-based GUI (fix D4, D5) | Must | 4 | 6 | 10 | 6.3 |
| B10 | CLI + rollback switch `app.py` | Should | 2 | 3 | 5 | 3.2 |
| B11 | Final CI: gates, GUI job, release job | Must | 2 | 4 | 6 | 4.0 |
| B12 | Evaluation and documentation | Must | 6 | 9 | 14 | 9.3 |
| B13 | Report, slides, defense rehearsal | Must | 8 | 12 | 18 | 12.3 |
| B14 | Input validation (empty title, shelf format) | Could | 2 | 3 | 5 | 3.2 |
| B15 | Loan export / due dates | Won't | – | – | – | – |

Must + Should total **E ≈ 73 h**, σ ≈ 3.3 h (σ = √Σ((P−O)/6)²), so the 90 % estimate is ≈ 77 h.
Capacity: about 14 h/week × 6 weeks = 84 h → ≈ 11 h (15 %) buffer; B14 is the first item dropped if late.

## 3.4 Schedule and milestones
| Week | Milestone | Backlog | Exit criterion / evidence |
|---|---|---|---|
| 1 | M1 System selected, baseline | B1, B2, B6 | tag `v0.1-upstream-baseline`; history and metrics in `evidence/` |
| 2 | M2 Safety net | B3, B4, B5 | tests green on upstream; defects proven; tag `v0.2-baseline-measured` |
| 3 | M3 New data layer | B7, B8 | all tests green on both implementations |
| 4 | M4 New GUI + delivery | B9, B10, B11 | GUI tests green under Xvfb; CI gates; tag `v1.0-refactored` |
| 5 | M5 Evaluation | B12 | before/after table, rollback rehearsal |
| 6 | M6 Defense | B13 (+ buffer) | report, slides, demo rehearsal |

*Dates are planned weeks; adjust to the real calendar and record actual hours for the report.*

## 3.5 Roles and responsibilities (RACI)
| Activity | Student (developer/PM) | Library manager (sponsor, simulated) | Librarian (user, simulated) | Instructor |
|---|---|---|---|---|
| Scope and priorities | R | A | C | I |
| Analysis, design, code, tests | R/A | I | – | C |
| GUI acceptance | R | A | C | I |
| Release / rollback decision | R | A | I | – |
| Assessment | R | – | – | A |

## 3.6 Change control and Git workflow
* Each backlog item → issue → short-lived branch (`test/…`, `ci/…`, `refactor/…`, `docs/…`) → pull request with
  green CI → `--no-ff` merge into `main` (visible in `git log --graph`).
* Upstream history is kept (`git log --follow legacy/backend.py`); upstream files under `legacy/` are never edited.
* Scope changes (e.g. discovering D7) are added to the backlog with priority and schedule impact before work starts.
* Releases are annotated tags: `v0.1-upstream-baseline`, `v0.2-baseline-measured`, `v1.0-refactored`,
  `v1.1-documented`. Pushing a `v*` tag runs the release job that packages the source archive.
* Commit messages follow Conventional Commits (`test:`, `ci:`, `refactor:`, `docs:`, `chore:`).

## 3.7 Risk register
Probability/Impact: 1 low – 3 high; score = P × I.
| ID | Risk | P | I | Score | Response / mitigation | Trigger → contingency |
|---|---|---|---|---|---|---|
| R1 | Refactoring silently changes behaviour | 2 | 3 | 6 | Characterization tests first; same tests on both versions; 400-step differential test | Red test → revert the commit |
| R2 | GUI cannot be tested automatically | 2 | 3 | 6 | Xvfb harness; logic moved to testable presenter/service | Xvfb unavailable → manual test script + CLI tests |
| R3 | Existing `library.db` becomes unreadable | 1 | 3 | 3 | Schema unchanged; tests run on a copy of the real file | Restore backup; `LIBRARY_IMPL=legacy` |
| R4 | Fixing defects breaks expectations of other callers | 2 | 2 | 4 | Compatibility API keeps names/return shapes; differences limited to D1–D3 and documented | Contract test fails → keep legacy behaviour behind flag |
| R5 | Schedule slip (single person) | 2 | 2 | 4 | 15 % buffer; MoSCoW | Drop B14, then B10 |
| R6 | Licence / attribution problem with third-party code | 1 | 3 | 3 | MIT allows modification; keep `LICENSE` and credit | – |
| R7 | CI environment differs from local (Tk, Python versions) | 2 | 1 | 2 | Matrix 3.11–3.13; Xvfb job | Pin versions |
| R8 | Academic-integrity issue (AI assistance, unexplained code) | 2 | 3 | 6 | Declaration `docs/AI_USE_AND_SOURCES.md`; student studies every file | Rehearse Q&A in `07_defense_qa.md` |

## 3.8 Stakeholder communication plan
| Audience | What | When | Channel |
|---|---|---|---|
| Sponsor (library manager) | Status: done / next / risks; demo | Weekly; demo at M2 and M4 | Short report / meeting |
| Librarians | GUI changes (borrower name prompt), how to roll back | Before release (M4) | One-page note + demo |
| Instructor | Progress and evidence | Milestones M2, M4, M6 | Repository + report |
| Upstream author | Optional: issue describing D1–D4 with tests | After M5 | GitHub issue |
