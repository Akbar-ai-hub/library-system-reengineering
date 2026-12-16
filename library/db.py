"""Connection and schema. Same tables/columns as upstream, so existing library.db files work unchanged."""
import sqlite3

TABLES = ("books", "authors", "genres")
SCHEMA = (
    "CREATE TABLE IF NOT EXISTS authors(id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT)",
    "CREATE TABLE IF NOT EXISTS genres(id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT)",
    "CREATE TABLE IF NOT EXISTS books(id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT, "
    "author_id INT REFERENCES authors(id), genre_id INT REFERENCES genres(id), "
    "shelf CHAR(2), borrow TEXT)",
)


def connect(path):
    """Open (and if needed create) the database. Unlike upstream, nothing happens at import time."""
    conn = sqlite3.connect(path)
    create_schema(conn)
    return conn


def create_schema(conn):
    for statement in SCHEMA:
        conn.execute(statement)
    conn.commit()


def rebuild(conn):
    """Drop and recreate all tables (upstream rebuildDB without bare 'except: pass')."""
    for table in TABLES:
        conn.execute(f"DROP TABLE IF EXISTS {table}")  # nosec B608 - fixed table names, no user input
    create_schema(conn)
