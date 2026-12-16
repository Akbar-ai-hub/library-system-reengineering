from dataclasses import dataclass

from .config import NOT_BORROWED


@dataclass(frozen=True)
class Book:
    id: int
    name: str
    author_id: int
    genre_id: int
    shelf: str
    borrow: str

    @property
    def is_borrowed(self):
        return self.borrow != NOT_BORROWED

    def legacy_row(self):
        """Tuple shape returned by upstream search functions."""
        return (self.name, self.author_id, self.genre_id, self.shelf, self.borrow)
