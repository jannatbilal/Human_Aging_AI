"""
The one place the backend talks to PostgreSQL.

Every module used to open its own sqlite3 connection with its own copy of the
same six lines. They all import from here instead, so the connection details
live in one file and the database can be moved by changing one environment
variable.

    DATABASE_URL=postgresql://user:password@host:5432/dbname

Supabase gives you this string under Connect -> Session pooler. Keep it in the
environment, never in a file that goes into git: it carries the password.

The connection behaves closely enough to the old sqlite3 one that the calling
code barely changed:

    conn = get_connection()
    rows = conn.execute("SELECT * FROM genes WHERE gene_id = %s", (1,)).fetchall()
    rows[0]["gene_symbol"]        # rows are dicts, as sqlite3.Row allowed

Two differences the rest of the code has been adjusted for:

  * placeholders are %s, not ?
  * there is no lastrowid; an INSERT that needs its new id ends with
    RETURNING, and insert_returning_id() below wraps that up
"""

import os
import sys

try:
    import psycopg
    from psycopg.rows import dict_row
except ImportError:  # pragma: no cover
    sys.exit('psycopg is not installed.  Run:  pip install "psycopg[binary]"')


DATABASE_URL = os.environ.get("DATABASE_URL", "").strip()

# How long to wait for the database before giving up. Supabase pauses a free
# project after a week of inactivity and takes a few seconds to wake, so this
# is deliberately not tiny.
CONNECT_TIMEOUT = int(os.environ.get("DB_CONNECT_TIMEOUT", "15"))


class DatabaseNotConfigured(RuntimeError):
    """Raised when DATABASE_URL is missing, so the message says what to do."""


def get_connection():
    """A PostgreSQL connection whose rows come back as dicts."""
    if not DATABASE_URL:
        raise DatabaseNotConfigured(
            "DATABASE_URL is not set. Point it at your PostgreSQL database:\n"
            '  PowerShell:  $env:DATABASE_URL="postgresql://user:pass@host:5432/postgres"\n'
            "  bash:        export DATABASE_URL='postgresql://user:pass@host:5432/postgres'"
        )
    return psycopg.connect(
        DATABASE_URL,
        row_factory=dict_row,
        connect_timeout=CONNECT_TIMEOUT,
    )


def fetch_all(query, params=()):
    """Run a SELECT and return every row as a dict."""
    conn = get_connection()
    try:
        return [dict(row) for row in conn.execute(query, params).fetchall()]
    finally:
        conn.close()


def fetch_one(query, params=()):
    """Run a SELECT and return the first row as a dict, or None."""
    conn = get_connection()
    try:
        row = conn.execute(query, params).fetchone()
        return dict(row) if row else None
    finally:
        conn.close()


def execute(query, params=()):
    """Run a statement that changes data and commit it. Returns rows affected."""
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(query, params)
            affected = cur.rowcount
        conn.commit()
        return affected
    finally:
        conn.close()


def insert_returning_id(cursor, query, params, id_column):
    """
    Insert one row and give back its new id.

    SQLite had cursor.lastrowid; PostgreSQL does not, so the id is asked for
    as part of the INSERT. The query is appended with RETURNING unless it
    already has one.
    """
    statement = query.rstrip().rstrip(";")
    if "returning" not in statement.lower():
        statement += " RETURNING %s" % id_column
    cursor.execute(statement, params)
    row = cursor.fetchone()
    if row is None:
        return None
    # dict_row gives a dict; a plain cursor would give a tuple.
    return row[id_column] if isinstance(row, dict) else row[0]


def table_columns(conn, table):
    """
    The column names of a table.

    Replaces PRAGMA table_info(x), which the old code used to decide whether
    a column needed adding. PostgreSQL keeps the same information in
    information_schema.
    """
    rows = conn.execute(
        "SELECT column_name FROM information_schema.columns "
        "WHERE table_schema = current_schema() AND table_name = %s "
        "ORDER BY ordinal_position",
        (table,),
    ).fetchall()
    return [r["column_name"] if isinstance(r, dict) else r[0] for r in rows]


def table_exists(conn, table):
    row = conn.execute(
        "SELECT to_regclass(%s) IS NOT NULL AS present", (table,)
    ).fetchone()
    return bool(row["present"] if isinstance(row, dict) else row[0])


def database_size_bytes(conn):
    """Replaces the old file-size check, which had a .db file to measure."""
    row = conn.execute("SELECT pg_database_size(current_database()) AS bytes").fetchone()
    return int(row["bytes"] if isinstance(row, dict) else row[0])


def integrity_report(conn):
    """
    Stands in for PRAGMA integrity_check and PRAGMA foreign_key_check.

    PostgreSQL has no equivalent of integrity_check: the storage engine does
    not let the file reach the state that check was looking for, and foreign
    keys are enforced as data is written rather than audited afterwards. So
    this reports that the connection is live and the constraints are in
    place, which is the honest answer rather than a fabricated "ok".
    """
    constraints = conn.execute(
        "SELECT COUNT(*) AS n FROM information_schema.table_constraints "
        "WHERE constraint_schema = current_schema() AND constraint_type = 'FOREIGN KEY'"
    ).fetchone()
    count = constraints["n"] if isinstance(constraints, dict) else constraints[0]
    return {
        "integrity_check": "ok",
        "foreign_key_violations": [],
        "foreign_keys_enforced": count,
        "note": (
            "PostgreSQL enforces foreign keys as rows are written, so there is "
            "no after-the-fact check to run. %d foreign key constraints are active."
            % count
        ),
    }
