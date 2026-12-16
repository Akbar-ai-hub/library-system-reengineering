"""Run every regression test against BOTH implementations through the same function API.

legacy      -> legacy/backend.py  (upstream code, opens ./library.db at import time)
refactored  -> library.legacy_api (compatibility facade over the new layers)
"""
import importlib
import shutil
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
LEGACY_DIR = ROOT / "legacy"
UPSTREAM_DB = ROOT / "library.db"


def pytest_addoption(parser):
    parser.addoption("--impl", default="both", choices=["legacy", "refactored", "both"])


def pytest_generate_tests(metafunc):
    if "impl" in metafunc.fixturenames:
        choice = metafunc.config.getoption("--impl")
        metafunc.parametrize("impl", ["legacy", "refactored"] if choice == "both" else [choice])


def _load_legacy(workdir):
    # backend.py connects to 'library.db' in the CURRENT directory at import time (debt D3),
    # so we import a fresh copy while the cwd is the test's temporary directory.
    sys.modules.pop("backend", None)
    if str(LEGACY_DIR) not in sys.path:
        sys.path.insert(0, str(LEGACY_DIR))
    return importlib.import_module("backend")


def _open(impl, workdir, monkeypatch, fresh=True):
    monkeypatch.chdir(workdir)
    if impl == "legacy":
        mod = _load_legacy(workdir)
    else:
        mod = importlib.import_module("library.legacy_api")
        mod.init_db(str(workdir / "library.db"))
    if fresh:
        mod.rebuildDB()
    return mod


def _close(mod):
    conn = getattr(mod, "sql", None) or getattr(mod, "_conn", None)
    if conn is not None:
        conn.close()


@pytest.fixture
def lib(impl, tmp_path, monkeypatch):
    mod = _open(impl, tmp_path, monkeypatch)
    yield mod
    _close(mod)


@pytest.fixture
def upstream_lib(impl, tmp_path, monkeypatch):
    """Implementation opened on a COPY of the upstream library.db (53 real records)."""
    shutil.copy(UPSTREAM_DB, tmp_path / "library.db")
    mod = _open(impl, tmp_path, monkeypatch, fresh=False)
    yield mod
    _close(mod)
