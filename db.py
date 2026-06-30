import sqlite3
import os

# Path to the shared database file
# Walk up from this file: services/billing-service -> services -> demo-corpus
_HERE = os.path.dirname(os.path.abspath(__file__))
_DEMO_ROOT = os.path.abspath(os.path.join(_HERE, "..", ".."))
DB_PATH = os.path.join(_DEMO_ROOT, "db", "cir_demo.db")


def get_connection():
    """Open and return a new SQLite connection to the demo database."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row  # return rows as dict-like objects
    return conn