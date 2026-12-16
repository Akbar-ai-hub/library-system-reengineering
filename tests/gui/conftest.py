"""GUI tests need Tk and a display. Run them with:  xvfb-run -a python -m pytest tests/gui
They are skipped automatically where Tk or a display is unavailable."""
import os
import shutil
import sys
from pathlib import Path

import pytest

tkinter = pytest.importorskip("tkinter")
if not os.environ.get("DISPLAY"):
    pytest.skip("no DISPLAY (run under xvfb-run)", allow_module_level=True)

ROOT = Path(__file__).resolve().parents[2]


class _StopBeforeMainloop(Exception):
    pass


@pytest.fixture
def gui_workdir(tmp_path, monkeypatch):
    """Temporary working dir holding a copy of the real upstream database and icon."""
    shutil.copy(ROOT / "library.db", tmp_path / "library.db")
    shutil.copy(ROOT / "icon.png", tmp_path / "icon.png")
    monkeypatch.chdir(tmp_path)
    return tmp_path


@pytest.fixture
def legacy_gui(gui_workdir, monkeypatch):
    """Execute the UNCHANGED upstream legacy/main.py, stopping where it would enter mainloop()."""
    def stop(self, n=0):
        raise _StopBeforeMainloop
    monkeypatch.setattr(tkinter.Tk, "mainloop", stop)
    sys.modules.pop("backend", None)
    monkeypatch.syspath_prepend(str(ROOT / "legacy"))
    namespace = {"__name__": "legacy_main"}
    code = compile((ROOT / "legacy" / "main.py").read_text(), "legacy/main.py", "exec")
    with pytest.raises(_StopBeforeMainloop):
        exec(code, namespace)  # noqa: S102 - executing the project's own legacy source under test
    yield namespace
    namespace["window"].destroy()
    namespace["sql"].close()
