# Third-party code, AI use and sources

## Third-party code
* **Upstream system:** Abhinav Sinha, *Library-Manangement-System-GUI*,
  https://github.com/AbhiSinha08/Library-Manangement-System-GUI, MIT License (see `LICENSE`, unchanged).
  Files under `legacy/`, plus `library.db`, `example.json` and `icon.png`, come from upstream.
  The upstream README notes that the icon is from flaticon.com.
* Everything else (`library/`, `app.py`, `tests/`, `scripts/`, `docs/`, CI) was written for this project.

## AI assistance (adapt to your instructor's rules before submission)
This repository was prepared with the help of an AI model (Claude, Anthropic): selection of the upstream project,
analysis, refactored code, tests, CI and draft documentation. Before submission the student must:
1. check the instructor's rules on AI-assisted work and keep or adapt this declaration accordingly;
2. read, run and understand every file — the defense requires explaining all components;
3. fill in name/group, adapt the schedule to the real calendar and record actual hours.

## Tools
Python 3.11–3.13, SQLite, Tkinter, pytest, pytest-cov, radon, flake8, bandit, Xvfb, ImageMagick (screenshots),
Git, GitHub Actions.

## References to cite in the report
* M. Fowler, *Refactoring: Improving the Design of Existing Code*, 2nd ed., Addison-Wesley, 2018.
* M. Feathers, *Working Effectively with Legacy Code*, Prentice Hall, 2004 (characterization tests, seams).
* T. McCabe, "A Complexity Measure", *IEEE TSE*, 1976.
* P. Oman, J. Hagemeister, "Metrics for assessing a software system's maintainability", ICSM 1992.
* W. Cunningham, "The WyCash Portfolio Management System", OOPSLA 1992 (technical-debt metaphor).
* OWASP Top 10 — A03 Injection; CWE-89 SQL Injection.
* J. Humble, D. Farley, *Continuous Delivery*, Addison-Wesley, 2010.
* M. Fowler, "BranchByAbstraction", martinfowler.com, 2014.
