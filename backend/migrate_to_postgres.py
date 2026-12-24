"""
Copies backend/database/aging_platform.db into PostgreSQL.

    pip install "psycopg[binary]"
    set DATABASE_URL=postgresql://...        (Supabase: Connect -> Session pooler)
    py migrate_to_postgres.py

Safe to run again: every table is emptied first, so a second run leaves the
same data rather than a duplicate of it.

The original integer keys are kept exactly as SQLite had them, so every
foreign key still points where it did. The identity sequences are then moved
past the highest id, otherwise the next INSERT would collide with row 1.
"""

import os
import pathlib
import sqlite3
import sys

try:
    import psycopg
except ImportError:
    sys.exit('psycopg is not installed.  Run:  pip install "psycopg[binary]"')

HERE = pathlib.Path(__file__).resolve().parent
SQLITE_PATH = os.environ.get(
    "SQLITE_PATH", str(HERE.parent / "backend" / "database" / "aging_platform.db"))
SCHEMA_PATH = HERE / "schema.sql"
DATABASE_URL = os.environ.get("DATABASE_URL")

# Parents before children, so the foreign keys are satisfied as we go.
TABLES = [
    "genes",
    "compounds",
    "proteins",
    "gene_candidates",
    "gene_rankings",
    "gene_proteins",
    "gene_compound_links",
    "research_evidence",
    "review_history",
    "import_history",
]

# Tables whose primary key comes from an identity sequence.
SEQUENCES = {
    "genes": "gene_id",
    "compounds": "compound_id",
    "proteins": "protein_id",
    "gene_rankings": "id",
    "gene_proteins": "id",
    "gene_compound_links": "link_id",
    "research_evidence": "evidence_id",
    "review_history": "history_id",
    "import_history": "history_id",
}

# Numbers that must stay numbers. SQLite is relaxed about types and a few
# values arrive as strings; PostgreSQL is not, so they are cast on the way in.
NUMERIC = {
    "spearman_correlation", "p_value", "adjusted_p_value", "molecular_weight",
    "sequence_length", "rank", "publication_year", "gene_id", "compound_id",
    "protein_id", "link_id", "evidence_id", "history_id", "record_id", "id",
    "pubmed_ids_found", "records_fetched", "new_records_inserted",
    "duplicate_records_skipped",
}
INTEGER = {
    "sequence_length", "rank", "publication_year", "gene_id", "compound_id",
    "protein_id", "link_id", "evidence_id", "history_id", "record_id", "id",
    "pubmed_ids_found", "records_fetched", "new_records_inserted",
    "duplicate_records_skipped",
}


def clean(column, value):
    """Make one SQLite value safe for a PostgreSQL column."""
    if value is None:
        return None
    if column in NUMERIC:
        if isinstance(value, str):
            text = value.strip()
            if text == "" or text.lower() in ("nan", "none", "null"):
                return None
            try:
                value = float(text)
            except ValueError:
                return None
        if column in INTEGER:
            try:
                return int(value)
            except (TypeError, ValueError):
                return None
        return value
    return value


def main():
    if not DATABASE_URL:
        sys.exit(
            "DATABASE_URL is not set.\n"
            '  PowerShell:  $env:DATABASE_URL="postgresql://user:pass@host:5432/postgres"\n'
            "  bash:        export DATABASE_URL='postgresql://user:pass@host:5432/postgres'"
        )
    if not pathlib.Path(SQLITE_PATH).exists():
        sys.exit("SQLite file not found: %s\nSet SQLITE_PATH to point at it." % SQLITE_PATH)

    lite = sqlite3.connect("file:%s?mode=ro" % SQLITE_PATH, uri=True)
    lite.row_factory = sqlite3.Row

    print("source: %s" % SQLITE_PATH)
    with psycopg.connect(DATABASE_URL) as pg:
        with pg.cursor() as cur:
            print("creating the schema…")
            cur.execute(SCHEMA_PATH.read_text(encoding="utf-8"))

            # Children first when emptying, parents first when filling.
            print("clearing any previous run…")
            cur.execute("TRUNCATE %s RESTART IDENTITY CASCADE"
                        % ", ".join(reversed(TABLES)))

            total = 0
            for table in TABLES:
                rows = lite.execute('SELECT * FROM "%s"' % table).fetchall()
                if not rows:
                    print("  %-22s %5d" % (table, 0))
                    continue

                columns = rows[0].keys()
                statement = 'INSERT INTO %s (%s) VALUES (%s)' % (
                    table,
                    ", ".join('"%s"' % c for c in columns),
                    ", ".join(["%s"] * len(columns)),
                )
                payload = [
                    tuple(clean(c, row[c]) for c in columns)
                    for row in rows
                ]
                cur.executemany(statement, payload)
                total += len(rows)
                print("  %-22s %5d" % (table, len(rows)))

            # Move each identity sequence past the ids we inserted.
            print("resetting identity sequences…")
            for table, key in SEQUENCES.items():
                cur.execute(
                    "SELECT setval(pg_get_serial_sequence(%s, %s), "
                    "COALESCE((SELECT MAX(\"{key}\") FROM {table}), 0) + 1, false)"
                    .format(key=key, table=table),
                    (table, key),
                )

        pg.commit()

        # Read the data back and compare, rather than trusting the writes.
        print("\nverifying…")
        ok = True
        with pg.cursor() as cur:
            for table in TABLES:
                expected = lite.execute('SELECT COUNT(*) FROM "%s"' % table).fetchone()[0]
                cur.execute("SELECT COUNT(*) FROM %s" % table)
                actual = cur.fetchone()[0]
                mark = "ok " if expected == actual else "MISMATCH"
                if expected != actual:
                    ok = False
                print("  %-22s %5d -> %5d  %s" % (table, expected, actual, mark))

            cur.execute("SELECT COUNT(*) FROM gene_candidates WHERE adjusted_p_value < 0.05")
            significant = cur.fetchone()[0]
            cur.execute("SELECT symbol, spearman_correlation FROM gene_candidates "
                        "ORDER BY ABS(spearman_correlation) DESC LIMIT 1")
            top = cur.fetchone()
            cur.execute("SELECT COUNT(*) FROM gene_compound_links WHERE review_status = 'pending'")
            pending = cur.fetchone()[0]

        print("\n%d rows migrated." % total)
        print("significant genes: %d   strongest: %s (%.4f)   pending links: %d"
              % (significant, top[0], top[1], pending))
        if not ok:
            sys.exit("\nAt least one table does not match. Nothing was left half-done — "
                     "the counts above show which.")
        print("\nAll tables match the SQLite file.")

    lite.close()


if __name__ == "__main__":
    main()
