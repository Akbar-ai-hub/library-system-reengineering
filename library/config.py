"""Settings and constants that were hard-coded or implicit in the upstream code."""
import os

DB_PATH = os.environ.get("LIBRARY_DB", "library.db")
NOT_BORROWED = "NONE"          # sentinel stored in books.borrow (kept for data compatibility)
SEARCH_FIELDS = ("name", "author", "genre")
