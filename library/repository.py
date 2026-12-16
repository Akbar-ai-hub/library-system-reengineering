"""Data access. Every statement is parameterised (fixes D1/D2: injection and LIKE-wildcard author matching)."""
from .config import NOT_BORROWED
from .models import Book

_BOOK_COLUMNS = "id, name, author_id, genre_id, shelf, borrow"
_SEARCH_SQL = {
    "name": f"SELECT {_BOOK_COLUMNS} FROM books WHERE name LIKE ? ORDER BY id",
    # IN instead of '=' fixes D3 (upstream returned books of the FIRST matching author only)
    "author": f"SELECT {_BOOK_COLUMNS} FROM books WHERE author_id IN "
              "(SELECT id FROM authors WHERE name LIKE ?) ORDER BY id",
    "genre": f"SELECT {_BOOK_COLUMNS} FROM books WHERE genre_id IN "
             "(SELECT id FROM genres WHERE name LIKE ?) ORDER BY id",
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
        # exact, case-insensitive match (what upstream intended with LIKE "{name}")
        found = self._scalar(f"SELECT id FROM {table} WHERE name = ? COLLATE NOCASE ORDER BY id",  # nosec B608
                             (name,))
        if found is not None:
            return found
        return self._write(f"INSERT INTO {table}(name) VALUES(?)", (name,)).lastrowid  # nosec B608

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
        return self._write("INSERT INTO books(name, author_id, genre_id, shelf, borrow) VALUES(?, ?, ?, ?, ?)",
                           (name, author_id, genre_id, shelf, NOT_BORROWED)).lastrowid

    def search(self, field, term):
        rows = self.conn.execute(_SEARCH_SQL[field], ("%" + term + "%",)).fetchall()
        return [Book(*row) for row in rows]

    def get_book(self, book_id):
        row = self.conn.execute(f"SELECT {_BOOK_COLUMNS} FROM books WHERE id = ?", (book_id,)).fetchone()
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
        for table in ("books", "authors", "genres"):
            self.conn.execute(f"DELETE FROM {table}")  # nosec B608 - fixed table names
        self.conn.commit()
