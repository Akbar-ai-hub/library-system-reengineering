"""Command-line interface (works without a display; used for demos, scripting and smoke tests).

Examples:
  python -m library.cli list
  python -m library.cli search author orwell
  python -m library.cli add "Abai Joly" "Mukhtar Auezov" Novel 3A
  python -m library.cli borrow 24 Aigerim
  python -m library.cli return 24
  python -m library.cli seed example.json --rebuild
"""
import argparse
import sys

from . import config, presenter
from .db import connect
from .repository import LibraryRepository
from .services import LibraryService


def build_parser():
    parser = argparse.ArgumentParser(prog="library", description="Library Management System CLI")
    parser.add_argument("--db", default=config.DB_PATH,
                        help="SQLite file (default: %(default)s or $LIBRARY_DB)")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("list")
    search = sub.add_parser("search")
    search.add_argument("field", choices=config.SEARCH_FIELDS)
    search.add_argument("term")
    add = sub.add_parser("add")
    for name in ("name", "author", "genre", "shelf"):
        add.add_argument(name)
    borrow = sub.add_parser("borrow")
    borrow.add_argument("book_id", type=int)
    borrow.add_argument("borrower")
    for name in ("return", "delete"):
        sub.add_parser(name).add_argument("book_id", type=int)
    seed = sub.add_parser("seed")
    seed.add_argument("json_path")
    seed.add_argument("--rebuild", action="store_true", help="drop and recreate tables first")
    return parser


def _print_books(service, books, out):
    for row in presenter.build_rows(service, books):
        flag = "  [borrowed]" if row.borrowed else ""
        print(f"{row.book_id:>4} |{row.text}{flag}", file=out)
    print(f"{len(books)} book(s)", file=out)


def _list(service, args, out):
    _print_books(service, service.list_all(), out)
    return 0


def _search(service, args, out):
    _print_books(service, service.search(args.field, args.term), out)
    return 0


def _add(service, args, out):
    book_id = service.add_book(args.name, args.author, args.genre, args.shelf)
    print(f"added book id {book_id}", file=out)
    return 0


def _seed(service, args, out):
    if args.rebuild:
        service.rebuild()
    print(f"seeded {service.seed_from_json(args.json_path)} books", file=out)
    return 0


_BOOK_CHANGES = {
    "borrow": lambda service, args: service.borrow(args.book_id, args.borrower),
    "return": lambda service, args: service.return_book(args.book_id),
    "delete": lambda service, args: service.delete_book(args.book_id),
}


def _change_book(service, args, out):
    if service.get_book(args.book_id) is None:
        print(f"error: no book with id {args.book_id}", file=out)
        return 1
    _BOOK_CHANGES[args.command](service, args)
    print("ok", file=out)
    return 0


COMMANDS = {"list": _list, "search": _search, "add": _add, "seed": _seed,
            "borrow": _change_book, "return": _change_book, "delete": _change_book}


def run(argv, out=sys.stdout):
    args = build_parser().parse_args(argv)
    conn = connect(args.db)
    try:
        return COMMANDS[args.command](LibraryService(LibraryRepository(conn)), args, out)
    finally:
        conn.close()


if __name__ == "__main__":  # pragma: no cover
    sys.exit(run(sys.argv[1:]))
