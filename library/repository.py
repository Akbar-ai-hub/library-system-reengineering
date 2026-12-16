"""Data access layer.

Every statement is a constant string with '?' parameters: no SQL is ever built from user input
(fixes D1 injection and D2 LIKE-wildcard author matching).
"""
from .config import NOT_BORROWED
from .models import Book

_SEARCH_SQL = {
    "name": "SELECT id, name, author_id, genre_id, shelf, borrow FROM books "
            "WHERE name LIKE ? ORDER BY id",
    # IN instead of '=' fixes D3 (upstream returned books of the FIRST matching author only)
    "author": "SELECT id, name, author_id, genre_id, shelf, borrow FROM books "
              "WHERE author_id IN (SELECT id FROM authors WHERE name LIKE ?) ORDER BY id",
    "genre": "SELECT id, name, author_id, genre_id, shelf, borrow FROM books "
             "WHERE genre_id IN (SELECT id FROM genres WHERE name LIKE ?) ORDER BY id",
    "id": "SELECT id, name, author_id, genre_id, shelf, borrow FROM books WHERE id = ?",
}
_LOOKUP = {  # exact, case-insensitive match - what upstream intended with LIKE "{name}"
    "authors": ("SELECT id FROM authors WHERE name = ? COLLATE NOCASE ORDER BY id",
                "INSERT INTO authors(name) VALUES(?)"),
    "genres": ("SELECT id FROM genres WHERE name = ? COLLATE NOCASE ORDER BY id",
               "INSERT INTO genres(name) VALUES(?)"),
}


class LibraryRepository:
    def __init__(self, conn):
        self.conn = conn

    def _scalar(self, sql, params):
        row = self.conn.execute(sql, params).fetchone()
        return None if row is None else row[0]

    def _write(self, sql, params=()):
        cur = self.conn.execute(sql, params)
        self.conn.commit()
        return cur

    # authors / genres -------------------------------------------------
    def _get_or_create(self, table, name):
        select_sql, insert_sql = _LOOKUP[table]
        found = self._scalar(select_sql, (name,))
        if found is not None:
            return found
        return self._write(insert_sql, (name,)).lastrowid

    def get_or_create_author(self, name):
        return self._get_or_create("authors", name)

    def get_or_create_genre(self, name):
        return self._get_or_create("genres", name)

    def add_author(self, name):
        return self._write("INSERT INTO authors(name) VALUES(?)", (name,)).lastrowid

    def add_genre(self, name):
        return self._write("INSERT INTO genres(name) VALUES(?)", (name,)).lastrowid

    def author_name(self, author_id):
        return self._scalar("SELECT name FROM authors WHERE id = ?", (author_id,))

    def genre_name(self, genre_id):
        return self._scalar("SELECT name FROM genres WHERE id = ?", (genre_id,))

    # books ------------------------------------------------------------
    def insert_book(self, name, author_id, genre_id, shelf):
        return self._write(
            "INSERT INTO books(name, author_id, genre_id, shelf, borrow) VALUES(?, ?, ?, ?, ?)",
            (name, author_id, genre_id, shelf, NOT_BORROWED)).lastrowid

    def search(self, field, term):
        rows = self.conn.execute(_SEARCH_SQL[field], ("%" + term + "%",)).fetchall()
        return [Book(*row) for row in rows]

    def get_book(self, book_id):
        row = self.conn.execute(_SEARCH_SQL["id"], (book_id,)).fetchone()
        return None if row is None else Book(*row)

    def set_borrower(self, book_id, borrower):
        self._write("UPDATE books SET borrow = ? WHERE id = ?", (borrower, book_id))

    def delete_book(self, book_id):
        self._write("DELETE FROM books WHERE id = ?", (book_id,))

    # name-based operations kept only for the compatibility API --------
    def set_borrower_by_name(self, name, borrower):
        self._write("UPDATE books SET borrow = ? WHERE name = ?", (borrower, name))

    def delete_books_by_name(self, name):
        self._write("DELETE FROM books WHERE name = ?", (name,))

    def clear_all(self):
        for statement in ("DELETE FROM books", "DELETE FROM authors", "DELETE FROM genres"):
            self.conn.execute(statement)
        self.conn.commit()
