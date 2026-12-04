import sqlite3
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent.parent
DB_PATH = PROJECT_DIR / "database" / "aging_platform.db"


def ensure_column(cursor, table, column, definition):
    cursor.execute(f"PRAGMA table_info({table})")
    columns = [row[1] for row in cursor.fetchall()]

    if column not in columns:
        cursor.execute(
            f"ALTER TABLE {table} ADD COLUMN {column} {definition}"
        )


def setup_research_evidence():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(DB_PATH, timeout=30)
    cursor = connection.cursor()

    try:
        cursor.execute("PRAGMA foreign_keys = ON")

        cursor.execute("""
        CREATE TABLE IF NOT EXISTS research_evidence (
            evidence_id INTEGER PRIMARY KEY AUTOINCREMENT,
            gene_symbol TEXT NOT NULL,
            disease_phenotype TEXT,
            publication_title TEXT NOT NULL,
            authors TEXT,
            journal TEXT,
            publication_year INTEGER,
            volume TEXT,
            issue TEXT,
            page_range TEXT,
            doi TEXT UNIQUE,
            evidence_type TEXT,
            evidence_notes TEXT
        )
        """)

        # Compatibility migrations
        ensure_column(
            cursor, "research_evidence",
            "review_status", "TEXT DEFAULT 'pending'"
        )

        ensure_column(
            cursor, "research_evidence",
            "evidence_source", "TEXT"
        )

        cursor.execute("""
        UPDATE research_evidence
        SET review_status = 'pending'
        WHERE review_status IS NULL OR TRIM(review_status) = ''
        """)

        papers = [
            (
                "FOXO3",
                "Alzheimer disease",
                "Incidence of Alzheimer's Disease in Men with Late-Life Hypertension Is Ameliorated by FOXO3 Longevity Genotype",
                "Chen R, Morris BJ, Donlon TA, Ross GW, Kallianpur KJ, Allsopp RC, Nakagawa K, Willcox BJ, Masaki KH",
                "Journal of Alzheimer's Disease",
                2023,
                "95",
                "1",
                "79-91",
                "10.3233/JAD-230350",
                "Published research association",
                "Observational finding; not proof of causation."
            ),
            (
                "FOXO3",
                None,
                "TFEB, FOXO3 and TLR4 in resveratrol-induced autophagy in a mucopolysaccharidosis IIIB mouse model",
                None,
                None,
                2026,
                None,
                None,
                None,
                "10.1038/s12276-026-01643-0",
                "Compound-gene research",
                "Animal-model evidence; not proof of a human treatment effect."
            )
        ]

        cursor.executemany("""
        INSERT OR IGNORE INTO research_evidence (
            gene_symbol,
            disease_phenotype,
            publication_title,
            authors,
            journal,
            publication_year,
            volume,
            issue,
            page_range,
            doi,
            evidence_type,
            evidence_notes
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, papers)

        cursor.execute("""
        CREATE INDEX IF NOT EXISTS idx_research_gene
        ON research_evidence(gene_symbol)
        """)

        cursor.execute("""
        CREATE INDEX IF NOT EXISTS idx_research_review
        ON research_evidence(review_status)
        """)

        connection.commit()
        print("Research evidence setup completed successfully.")

        cursor.execute("""
        SELECT gene_symbol, publication_title,
               publication_year, doi, review_status
        FROM research_evidence
        ORDER BY evidence_id
        """)

        for record in cursor.fetchall():
            print(record)

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


if __name__ == "__main__":
    setup_research_evidence()