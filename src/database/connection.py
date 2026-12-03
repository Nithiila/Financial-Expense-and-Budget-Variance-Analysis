import os
import sqlite3
from contextlib import closing
from pathlib import Path


DEFAULT_DATABASE_PATH = (
    Path(__file__).resolve().parents[2] / "data" / "database" / "finance_analysis.db"
)
SCHEMA_PATH = Path(__file__).with_name("schema.sql")


def resolve_database_path(path=None):
    """Resolve an explicit path, the environment override, or the project default."""
    if path is None:
        path = os.environ.get("FINANCE_DB_PATH") or DEFAULT_DATABASE_PATH
    return Path(path).expanduser().resolve()


def connect_database(path=None):
    """Open an existing database. The caller owns the connection and its lifetime."""
    database_path = resolve_database_path(path)
    # mode=rw avoids silently creating an empty database on a bad path.
    connection = sqlite3.connect(f"{database_path.as_uri()}?mode=rw", uri=True)
    try:
        connection.execute("PRAGMA foreign_keys = ON")
        connection.row_factory = sqlite3.Row
    except sqlite3.Error:
        connection.close()
        raise
    return connection


def initialize_database(path=None):
    """Create the database schema in one transaction, preserving existing rows."""
    database_path = resolve_database_path(path)
    schema = SCHEMA_PATH.read_text(encoding="utf-8")
    database_path.parent.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(database_path)) as connection, connection:
        connection.execute("PRAGMA foreign_keys = ON")
        connection.executescript(schema)
    return database_path
