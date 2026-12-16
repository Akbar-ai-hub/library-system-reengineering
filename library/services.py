"""Use cases of the library. The GUI and CLI talk only to this class."""
import json

from . import db
from .config import NOT_BORROWED, SEARCH_FIELDS


class LibraryService:
    def __init__(self, repo):
        self.repo = repo

    def add_book(self, name, author, genre, shelf):
        author_id = self.repo.get_or_create_author(author)
        genre_id = self.repo.get_or_create_genre(genre)
        return self.repo.insert_book(name, author_id, genre_id, shelf)

    def search(self, field, term=""):
        if field not in SEARCH_FIELDS:
            raise ValueError(f"field must be one of {SEARCH_FIELDS}, got {field!r}")
        return self.repo.search(field, term)

    def list_all(self):
        return self.repo.search("name", "")

    def describe(self, book):
        """Author and genre names for display; 0 for a dangling id (upstream behaviour)."""
        return (self.repo.author_name(book.author_id) or 0, self.repo.genre_name(book.genre_id) or 0)

    def borrow(self, book_id, borrower):
        self.repo.set_borrower(book_id, borrower)

    def return_book(self, book_id):
        self.repo.set_borrower(book_id, NOT_BORROWED)

    def delete_book(self, book_id):
        self.repo.delete_book(book_id)

    def get_book(self, book_id):
        return self.repo.get_book(book_id)

    def clear(self):
        self.repo.clear_all()

    def rebuild(self):
        db.rebuild(self.repo.conn)

    def seed_from_json(self, path, shelf="1A"):
        """Replaces the commented-out block at the bottom of upstream backend.py."""
        with open(path, encoding="utf-8") as handle:
            books = json.load(handle)["Books"]
        for name, author, genre in books:
            self.add_book(name, author, genre, shelf)
        return len(books)
