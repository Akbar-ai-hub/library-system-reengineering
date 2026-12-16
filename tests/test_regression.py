"""Characterization tests: pin the observable behaviour of upstream backend.py."""
import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent


@pytest.fixture
def seeded(lib):
    lib.newBook("Hamlet", "William Shakespear", "Drama", "1A")
    lib.newBook("Animal Farm", "George Orwell", "Satire", "2B")
    lib.newBook("The Tempest", "William Shakespear", "Drama", "1A")
    lib.newBook("Coming Up for Air", "George Orwell", "Satire", "2C")
    return lib


def test_new_book_creates_author_and_genre_once(seeded):
    assert seeded.author(1) == "William Shakespear"
    assert seeded.author(2) == "George Orwell"
    assert seeded.genre(1) == "Drama"
    assert seeded.genre(2) == "Satire"
    assert seeded.author(3) == 0          # unknown id -> 0 (legacy contract)
    assert seeded.genre(99) == 0


def test_search_by_name_returns_rows_in_insert_order(seeded):
    assert seeded.searchByName("") == [
        ("Hamlet", 1, 1, "1A", "NONE"),
        ("Animal Farm", 2, 2, "2B", "NONE"),
        ("The Tempest", 1, 1, "1A", "NONE"),
        ("Coming Up for Air", 2, 2, "2C", "NONE"),
    ]
    assert seeded.searchByName("am") == [("Hamlet", 1, 1, "1A", "NONE")]
    assert [r[0] for r in seeded.searchByName("an")] == ["Animal Farm"]
    assert seeded.searchByName("zzz") == []


def test_search_is_case_insensitive(seeded):
    assert [r[0] for r in seeded.searchByName("HAMLET")] == ["Hamlet"]


def test_author_lookup_is_case_insensitive_on_insert(seeded):
    seeded.newBook("Macbeth", "william shakespear", "drama", "1B")
    assert seeded.searchByName("Macbeth") == [("Macbeth", 1, 1, "1B", "NONE")]


def test_search_by_author_and_genre(seeded):
    assert [r[0] for r in seeded.searchByAuthor("orwell")] == ["Animal Farm", "Coming Up for Air"]
    assert [r[0] for r in seeded.searchByGenre("Dra")] == ["Hamlet", "The Tempest"]
    assert seeded.searchByAuthor("Tolkien") == []


def test_borrow_and_return(seeded):
    seeded.borrowBook("Hamlet", "Aigerim")
    assert seeded.searchByName("Hamlet")[0][4] == "Aigerim"
    seeded.returnBook("Hamlet")
    assert seeded.searchByName("Hamlet")[0][4] == "NONE"


def test_borrow_with_empty_person_as_gui_does(seeded):
    seeded.borrowBook("Hamlet", "")        # main.py calls borrowBook(name, '')
    assert seeded.searchByName("Hamlet")[0][4] == ""


def test_delete_book(seeded):
    seeded.deleteBook("Hamlet")
    assert [r[0] for r in seeded.searchByName("")] == ["Animal Farm", "The Tempest", "Coming Up for Air"]
    seeded.deleteBook("not there")         # silently ignored
    assert len(seeded.searchByName("")) == 3


def test_delete_removes_all_books_with_same_title(seeded):
    seeded.newBook("Hamlet", "Someone Else", "Drama", "3A")
    seeded.deleteBook("Hamlet")
    assert seeded.searchByName("Hamlet") == []


def test_reset_db_keeps_tables_but_removes_rows(seeded):
    seeded.resetDB()
    assert seeded.searchByName("") == []
    seeded.newBook("New", "A", "B", "1A")
    # AUTOINCREMENT ids do NOT restart after DELETE: next author/genre get id 3
    assert seeded.searchByName("New") == [("New", 3, 3, "1A", "NONE")]


def test_rebuild_db_recreates_empty_schema(seeded):
    seeded.rebuildDB()
    assert seeded.searchByName("") == []


def test_seed_from_example_json(lib):
    data = json.loads((ROOT / "example.json").read_text())
    for name, author, genre in data["Books"]:
        lib.newBook(name, author, genre, "1A")
    rows = lib.searchByName("")
    assert len(rows) == len(data["Books"])
    assert rows[0] == ("The Blue Umbrella", 1, 1, "1A", "NONE")


def test_shipped_database_differs_from_seed_file(upstream_lib):
    """Finding D7: library.db in the repository is not reproducible from example.json."""
    titles = [r[0] for r in upstream_lib.searchByName("")]
    seed = [b[0] for b in json.loads((ROOT / "example.json").read_text())["Books"]]
    assert sorted(set(seed) - set(titles)) == ["The Tempest"]


def test_reads_upstream_database_unchanged(upstream_lib):
    rows = upstream_lib.searchByName("")
    assert len(rows) == 53
    assert rows[0] == ("The Blue Umbrella", 1, 1, "1A", "NONE")
    assert upstream_lib.author(rows[0][1]) == "Ruskin Bond"
    assert [r[0] for r in upstream_lib.searchByName("Eighty")] == ["Nineteen Eighty-Four"]


def test_add_author_and_genre_are_reused_by_new_book(lib):
    lib.addAuthor("Abai Kunanbaiuly")
    lib.addGenre("Poetry")
    lib.newBook("Qara Sozder", "Abai Kunanbaiuly", "Poetry", "4D")
    assert lib.searchByName("Qara") == [("Qara Sozder", 1, 1, "4D", "NONE")]
