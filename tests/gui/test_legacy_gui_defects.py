"""Defect D4 reproduced through the REAL upstream GUI (legacy/main.py) on the REAL upstream data.

main.py recovers the book title by cutting the list-box text at the first '-':
    dash = name.index('-'); title = name[1:dash-1]
so a title that itself contains '-' (e.g. 'Nineteen Eighty-Four') is truncated.
"""
import sqlite3


def _select(display, title):
    rows = display.get(0, "end")
    index = next(i for i, text in enumerate(rows) if text.startswith(" " + title + " - "))
    display.selection_clear(0, "end")
    display.selection_set(index)
    return index


def _borrow_value(title):
    with sqlite3.connect("library.db") as conn:
        return conn.execute("SELECT borrow FROM books WHERE name = ?", (title,)).fetchone()[0]


def test_legacy_gui_lists_all_53_upstream_books(legacy_gui):
    assert legacy_gui["display"].size() == 53


def test_legacy_gui_borrow_normal_title_works(legacy_gui):
    _select(legacy_gui["display"], "Animal Farm")
    legacy_gui["borrow"]()
    assert _borrow_value("Animal Farm") == ""        # borrowed (GUI stores empty borrower, D5)


def test_D4_legacy_gui_cannot_borrow_hyphenated_title(legacy_gui):
    _select(legacy_gui["display"], "Nineteen Eighty-Four")
    legacy_gui["borrow"]()
    # The row turns grey on screen, but the database was never updated:
    assert _borrow_value("Nineteen Eighty-Four") == "NONE"


def test_D4_legacy_gui_remove_hyphenated_title_only_hides_it(legacy_gui):
    display = legacy_gui["display"]
    _select(display, "Nineteen Eighty-Four")
    legacy_gui["rmBook"]()
    assert display.size() == 52                      # disappeared from the screen ...
    with sqlite3.connect("library.db") as conn:      # ... but is still in the database
        assert conn.execute("SELECT COUNT(*) FROM books WHERE name='Nineteen Eighty-Four'").fetchone()[0] == 1
