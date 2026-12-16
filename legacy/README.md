# Legacy code (upstream, unchanged)

`backend.py` and `main.py` are the original files by Abhinav Sinha
(https://github.com/AbhiSinha08/Library-Manangement-System-GUI, MIT License, last upstream commit bf7bb8d, 2021-11-16).
They are kept **byte-for-byte unchanged** (only moved into this folder with `git mv`) so that:
* the regression tests can run against them, and
* operators can roll back with `LIBRARY_IMPL=legacy python app.py`.

`git log --follow legacy/backend.py` shows the full upstream history.
