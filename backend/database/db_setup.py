import sqlite3
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent.parent
DB_PATH = PROJECT_DIR / "database" / "aging_platform.db"


def ensure_column(cursor, table, column, definition):
    cursor.execute(f"PRAGMA table_info({table})")
    existing_columns = [row[1] for row in cursor.fetchall()]

    if column not in existing_columns:
        cursor.execute(
            f"ALTER TABLE {table} ADD COLUMN {column} {definition}"
        )
        print(f"Added: {table}.{column}")


def setup_database():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(DB_PATH, timeout=30)
    cursor = connection.cursor()

    try:
        cursor.execute("PRAGMA foreign_keys = ON")

        # Genes table
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS genes (
            gene_id INTEGER PRIMARY KEY AUTOINCREMENT,
            gene_symbol TEXT NOT NULL UNIQUE,
            gene_name TEXT,
            organism TEXT DEFAULT 'Homo sapiens',
            aging_evidence TEXT
        )
        """)

        # Compounds table
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS compounds (
            compound_id INTEGER PRIMARY KEY AUTOINCREMENT,
            compound_name TEXT NOT NULL,
            compound_id_external TEXT UNIQUE,
            compound_type TEXT,
            description TEXT
        )
        """)

        # Gene-compound relationships
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS gene_compound_links (
            link_id INTEGER PRIMARY KEY AUTOINCREMENT,
            gene_id INTEGER NOT NULL,
            compound_id INTEGER NOT NULL,
            relationship_type TEXT,
            evidence_source TEXT,
            evidence_notes TEXT,
            FOREIGN KEY (gene_id) REFERENCES genes(gene_id),
            FOREIGN KEY (compound_id) REFERENCES compounds(compound_id),
            UNIQUE (gene_id, compound_id, relationship_type)
        )
        """)

        # Database migrations for existing installations
        ensure_column(cursor, "genes", "ensembl_id", "TEXT")

        ensure_column(
            cursor,
            "gene_compound_links",
            "review_status",
            "TEXT DEFAULT 'pending'"
        )

        ensure_column(
            cursor,
            "gene_compound_links",
            "pubmed_id",
            "TEXT"
        )

        ensure_column(
            cursor,
            "gene_compound_links",
            "doi",
            "TEXT"
        )

        # Normalize missing review statuses
        cursor.execute("""
        UPDATE gene_compound_links
        SET review_status = 'pending'
        WHERE review_status IS NULL OR TRIM(review_status) = ''
        """)

        # Save FOXO3 Ensembl ID
        cursor.execute("""
        UPDATE genes
        SET ensembl_id = ?
        WHERE gene_symbol = ?
        """, ("ENSG00000118689", "FOXO3"))

        # Indexes for faster queries
        cursor.execute("""
        CREATE INDEX IF NOT EXISTS idx_gene_compound_gene
        ON gene_compound_links(gene_id)
        """)

        cursor.execute("""
        CREATE INDEX IF NOT EXISTS idx_gene_compound_compound
        ON gene_compound_links(compound_id)
        """)

        cursor.execute("""
        CREATE INDEX IF NOT EXISTS idx_gene_compound_review
        ON gene_compound_links(review_status)
        """)

        connection.commit()

        print("Database setup and migrations completed successfully.")

        cursor.execute("""
        SELECT gene_symbol, ensembl_id
        FROM genes
        WHERE gene_symbol = 'FOXO3'
        """)

        result = cursor.fetchone()

        if result:
            print("FOXO3 Ensembl ID:", result[1])
        else:
            print("FOXO3 was not found in the genes table.")

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


if __name__ == "__main__":
    setup_database()