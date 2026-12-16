"""Entry point with a rollback switch.

    python app.py                     -> refactored GUI (default)
    LIBRARY_IMPL=legacy python app.py -> original upstream GUI (legacy/main.py, unchanged)

Both use the same ./library.db file (schema unchanged), so switching needs no data migration.
"""
import os
import runpy
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def choose(env=os.environ):
    impl = env.get("LIBRARY_IMPL", "refactored")
    if impl not in ("refactored", "legacy"):
        raise ValueError(f"LIBRARY_IMPL must be 'refactored' or 'legacy', got {impl!r}")
    return impl


def main():  # pragma: no cover - starts a GUI
    impl = choose()
    os.chdir(ROOT)
    if impl == "legacy":
        sys.path.insert(0, str(ROOT / "legacy"))
        runpy.run_path(str(ROOT / "legacy" / "main.py"), run_name="__main__")
    else:
        from library.gui import main as gui_main
        gui_main()


if __name__ == "__main__":  # pragma: no cover
    main()
