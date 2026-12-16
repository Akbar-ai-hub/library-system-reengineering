import shutil
from io import StringIO
from pathlib import Path

import pytest

import app
from library import cli, presenter
from library.db import connect
from library.repository import LibraryRepository
from library.services import LibraryService

ROOT = Path(__file__).resolve().parent.parent


@pytest.fixture
def db_copy(tmp_path):
    path = tmp_path / "library.db"
    shutil.copy(ROOT / "library.db", path)
    return str(path)


@pytest.fixture
def service(db_copy):
    conn = connect(db_copy)
    yield LibraryService(LibraryRepository(conn))
    conn.close()


def test_row_text_identical_to_upstream_gui_format(service):
    book = service.search("name", "Eighty")[0]
    # upstream main.py: f" {item[0]} - {author(item[1])} - {genre(item[2])} - Shelf {item[3]}"
    assert presenter.format_row(book, *service.describe(book)) == \
        " Nineteen Eighty-Four - George Orwell - Fiction - Shelf 1A"


def test_rows_keep_book_ids_and_borrowed_flag(service):
    book = service.search("name", "Eighty")[0]
    service.borrow(book.id, "Aigerim")
    row = presenter.build_rows(service, [service.get_book(book.id)])[0]
    assert (row.book_id, row.borrowed) == (book.id, True)


def test_invalid_search_field_rejected(service):
    with pytest.raises(ValueError):
        service.search("isbn", "x")


def test_describe_dangling_ids_returns_zero(service):
    service.add_book("Orphan", "A", "B", "1A")
    service.repo.conn.execute("DELETE FROM authors WHERE name = 'A'")
    orphan = service.search("name", "Orphan")[0]
    assert service.describe(orphan) == (0, "B")


def _cli(db, *argv):
    out = StringIO()
    code = cli.run(["--db", db, *argv], out=out)
    return code, out.getvalue()


def test_cli_list_and_search(db_copy):
    code, text = _cli(db_copy, "list")
    assert code == 0 and text.strip().endswith("53 book(s)")
    code, text = _cli(db_copy, "search", "author", "orwell")
    assert "Nineteen Eighty-Four - George Orwell" in text and text.strip().endswith("4 book(s)")


def test_cli_borrow_return_delete_hyphenated_title(db_copy):
    code, text = _cli(db_copy, "search", "name", "Eighty-Four")
    book_id = text.split("|")[0].strip()
    assert _cli(db_copy, "borrow", book_id, "Aigerim") == (0, "ok\n")
    assert "[borrowed]" in _cli(db_copy, "search", "name", "Eighty-Four")[1]
    assert _cli(db_copy, "return", book_id) == (0, "ok\n")
    assert _cli(db_copy, "delete", book_id) == (0, "ok\n")
    assert _cli(db_copy, "search", "name", "Eighty-Four")[1].strip() == "0 book(s)"
    assert _cli(db_copy, "delete", book_id) == (1, f"error: no book with id {book_id}\n")


def test_cli_add_and_seed(tmp_path):
    db = str(tmp_path / "new.db")
    assert _cli(db, "add", "Abai Joly", "Mukhtar Auezov", "Novel", "3A") == (0, "added book id 1\n")
    # example.json has 54 books; the shipped library.db has 53 ('The Tempest' is missing: data drift D7)
    assert _cli(db, "seed", str(ROOT / "example.json"), "--rebuild")[1] == "seeded 54 books\n"
    assert _cli(db, "list")[1].strip().endswith("54 book(s)")


def test_switch_defaults_to_refactored_and_allows_rollback():
    assert app.choose({}) == "refactored"
    assert app.choose({"LIBRARY_IMPL": "legacy"}) == "legacy"
    with pytest.raises(ValueError):
        app.choose({"LIBRARY_IMPL": "other"})


def test_cli_seed_without_rebuild_appends(db_copy):
    assert _cli(db_copy, "seed", str(ROOT / "example.json"))[1] == "seeded 54 books\n"
    assert _cli(db_copy, "list")[1].strip().endswith("107 book(s)")
