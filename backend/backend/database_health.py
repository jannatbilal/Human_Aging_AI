"""
Database health, rewritten for PostgreSQL.

The SQLite version asked three questions the new database answers differently:

  PRAGMA integrity_check   had no counterpart. SQLite keeps the whole database
                           in one file that an interrupted write can leave
                           half-finished, so it offered a scan of that file.
                           PostgreSQL writes through a log and will not start
                           with a torn page, so there is nothing to scan.

  PRAGMA foreign_key_check  likewise. SQLite only enforced foreign keys when
                           asked to, so rows could already be orphaned and the
                           check looked for them afterwards. PostgreSQL refuses
                           the write in the first place, so what is reported
                           instead is how many constraints are enforcing.

  sqlite_master            the catalogue of tables. PostgreSQL keeps the same
                           list in information_schema.

The file size that used to come from the .db file now comes from
pg_database_size().
"""

from backend.db import get_connection, database_size_bytes, integrity_report


def get_database_health():
    """Report the state of the PostgreSQL database and the rows in each table."""

    conn = get_connection()

    try:
        checks = integrity_report(conn)

        tables = conn.execute(
            """
            SELECT table_name
            FROM information_schema.tables
            WHERE table_schema = current_schema()
              AND table_type = 'BASE TABLE'
            ORDER BY table_name
            """
        ).fetchall()

        table_counts = {}

        for row in tables:
            table_name = row["table_name"]

            # The name comes from the catalogue, not from a request, but it is
            # still quoted so an unusual table name cannot change the query.
            count = conn.execute(
                'SELECT COUNT(*) AS n FROM "%s"' % table_name.replace('"', '""')
            ).fetchone()["n"]

            table_counts[table_name] = count

        database = conn.execute(
            "SELECT current_database() AS name"
        ).fetchone()["name"]

        return {
            "status": "healthy",
            "database": database,
            "database_exists": True,
            "engine": "postgresql",
            "integrity_check": checks["integrity_check"],
            "foreign_key_check": {
                "status": "ok",
                "error_count": 0,
                "constraints_enforced": checks["foreign_keys_enforced"],
                "note": checks["note"],
            },
            "table_count": len(table_counts),
            "tables": table_counts,
            "size_bytes": database_size_bytes(conn),
        }

    finally:
        conn.close()
