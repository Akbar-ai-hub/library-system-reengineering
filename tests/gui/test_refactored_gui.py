"""The refactored GUI on the same real upstream data: defect D4 is gone, borrower name is recorded (D5)."""
import sqlite3
import tkinter as tk

import pytest

from library.db import connect
from library.gui import LibraryApp
from library.repository import LibraryRepository
from library.services import LibraryService


@pytest.fixture
def app(gui_workdir):
    conn = connect("library.db")
    root = tk.Tk()
    application = LibraryApp(root, LibraryService(LibraryRepository(conn)),
                             confirm=lambda *a: True, ask_borrower=lambda: "Aigerim")
    yield application
    root.destroy()
    conn.close()


def _select(app, title):
    texts = app.listbox.get(0, "end")
    index = next(i for i, text in enumerate(texts) if text.startswith(" " + title + " - "))
    app.listbox.selection_clear(0, "end")
    app.listbox.selection_set(index)


def _db(sql, *params):
    with sqlite3.connect("library.db") as conn:
        return conn.execute(sql, params).fetchone()[0]


def test_lists_all_53_upstream_books_with_same_text(app):
    assert app.listbox.size() == 53
    assert app.listbox.get(0) == " The Blue Umbrella - Ruskin Bond - Fiction - Shelf 1A"


def test_D4_fixed_borrow_hyphenated_title_records_borrower(app):
    _select(app, "Nineteen Eighty-Four")
    app.borrow_selected()
    assert _db("SELECT borrow FROM books WHERE name='Nineteen Eighty-Four'") == "Aigerim"
    index = next(i for i, r in enumerate(app.rows) if r.text.startswith(" Nineteen Eighty-Four"))
    assert app.listbox.itemcget(index, "fg") == "#777777"


def test_D4_fixed_remove_hyphenated_title_deletes_it(app):
    _select(app, "Nineteen Eighty-Four")
    app.remove_selected()
    assert app.listbox.size() == 52
    assert _db("SELECT COUNT(*) FROM books WHERE name='Nineteen Eighty-Four'") == 0


def test_return_and_cancelled_borrow(app):
    _select(app, "Animal Farm")
    app.borrow_selected()
    _select(app, "Animal Farm")
    app.return_selected()
    assert _db("SELECT borrow FROM books WHERE name='Animal Farm'") == "NONE"
    app.ask_borrower = lambda: None            # user pressed Cancel
    _select(app, "Animal Farm")
    app.borrow_selected()
    assert _db("SELECT borrow FROM books WHERE name='Animal Farm'") == "NONE"


def test_nothing_selected_is_harmless(app):
    app.listbox.selection_clear(0, "end")
    app.borrow_selected()
    app.return_selected()
    app.remove_selected()
    assert app.listbox.size() == 53


def test_search_by_author_and_genre(app):
    app.search_by.set("2. Author")
    app.search_text.set("orwell")
    app.on_search()
    assert app.listbox.size() == 4
    app.search_by.set("3. Genre")
    app.search_text.set("Fantasy")
    app.on_search()
    assert all("Fantasy" in text for text in app.listbox.get(0, "end"))


def test_add_dialog_and_clear(app):
    dialog, fields, submit = app.open_add_dialog()
    for key, value in zip(("Book Name", "Author", "Genre", "Shelf"),
                          ("Abai Joly", "Mukhtar Auezov", "Novel", "3A")):
        fields[key].set(value)
    submit()
    assert app.listbox.get("end") == " Abai Joly - Mukhtar Auezov - Novel - Shelf 3A"
    app.clear_database()
    assert app.listbox.size() == 0
    assert _db("SELECT COUNT(*) FROM books") == 0


def test_clear_cancelled_keeps_data(app):
    app.confirm = lambda *a: False
    app.clear_database()
    assert app.listbox.size() == 53
