"""Pure display logic, testable without Tk.

Upstream stored only display text in the list box and later parsed the title back out of it
(`name[1:name.index('-')-1]`), which breaks for titles containing '-' (defect D4).
Here each visible row is paired with the book id, so nothing is ever parsed back.
"""
from dataclasses import dataclass

GREY = "#777777"


@dataclass(frozen=True)
class Row:
    book_id: int
    text: str
    borrowed: bool


def format_row(book, author_name, genre_name):
    return f" {book.name} - {author_name} - {genre_name} - Shelf {book.shelf}"


def build_rows(service, books):
    rows = []
    for book in books:
        author_name, genre_name = service.describe(book)
        rows.append(Row(book.id, format_row(book, author_name, genre_name), book.is_borrowed))
    return rows


SEARCH_OPTIONS = {"1. Book Name": "name", "2. Author": "author", "3. Genre": "genre"}
