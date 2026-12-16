"""Compatibility facade with the exact function names of upstream backend.py.

Lets old callers (and the regression suite) use the new layers unchanged; differences are only the
documented defect fixes D1-D3. New code should use LibraryService directly.
"""
from . import db
from .config import NOT_BORROWED
from .repository import LibraryRepository
from .services import LibraryService

_conn = None
_repo = None
_service = None


def init_db(path):
    global _conn, _repo, _service
    _conn = db.connect(path)
    _repo = LibraryRepository(_conn)
    _service = LibraryService(_repo)


def rebuildDB():
    _service.rebuild()


def resetDB():
    _service.clear()


def addAuthor(name):
    _repo.add_author(name)


def addGenre(name):
    _repo.add_genre(name)


def newBook(name, author, genre, shelf):
    _service.add_book(name, author, genre, shelf)


def deleteBook(name):
    _repo.delete_books_by_name(name)


def searchByName(name):
    return [b.legacy_row() for b in _service.search("name", name)]


def searchByAuthor(author):
    return [b.legacy_row() for b in _service.search("author", author)]


def searchByGenre(genre):
    return [b.legacy_row() for b in _service.search("genre", genre)]


def author(id):  # noqa: A002 - name kept for compatibility
    return _repo.author_name(id) or 0


def genre(id):  # noqa: A002
    return _repo.genre_name(id) or 0


def borrowBook(book, person):
    _repo.set_borrower_by_name(book, person)


def returnBook(book):
    _repo.set_borrower_by_name(book, NOT_BORROWED)
