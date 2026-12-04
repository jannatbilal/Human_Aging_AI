import sqlite3
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "database" / "aging_platform.db"


def get_connection():
    if not DB_PATH.exists():
        raise Exception(
            f"Database not found: {DB_PATH}"
        )

    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")

    return conn


def setup_protein_database():
    conn = get_connection()

    try:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS proteins (
                protein_id INTEGER PRIMARY KEY AUTOINCREMENT,
                accession TEXT UNIQUE NOT NULL,
                protein_name TEXT NOT NULL,
                organism TEXT,
                sequence_length INTEGER,
                protein_function TEXT,
                source TEXT,
                source_url TEXT
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS gene_proteins (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                gene_id INTEGER NOT NULL,
                protein_id INTEGER NOT NULL,
                relationship_type TEXT,
                evidence_source TEXT,
                FOREIGN KEY (gene_id)
                    REFERENCES genes(gene_id),
                FOREIGN KEY (protein_id)
                    REFERENCES proteins(protein_id),
                UNIQUE(gene_id, protein_id)
            )
        """)

        conn.execute("""
            CREATE INDEX IF NOT EXISTS idx_proteins_accession
            ON proteins(accession)
        """)

        conn.execute("""
            CREATE INDEX IF NOT EXISTS idx_gene_proteins_gene
            ON gene_proteins(gene_id)
        """)

        conn.execute("""
            CREATE INDEX IF NOT EXISTS idx_gene_proteins_protein
            ON gene_proteins(protein_id)
        """)

        conn.commit()

        return {
            "message": "Protein database setup successful.",
            "tables": [
                "proteins",
                "gene_proteins"
            ],
            "status": "success"
        }

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()


def get_all_proteins(limit=100):
    if not isinstance(limit, int) or not 1 <= limit <= 1000:
        raise ValueError(
            "Limit must be between 1 and 1000."
        )

    conn = get_connection()

    try:
        rows = conn.execute("""
            SELECT *
            FROM proteins
            ORDER BY protein_id ASC
            LIMIT ?
        """, (limit,)).fetchall()

        return [dict(row) for row in rows]

    finally:
        conn.close()


def get_proteins_for_gene(gene_symbol):
    if not gene_symbol or not gene_symbol.strip():
        raise ValueError(
            "Gene symbol cannot be empty."
        )

    gene_symbol = gene_symbol.strip().upper()

    conn = get_connection()

    try:
        gene_columns = [
            row["name"]
            for row in conn.execute(
                "PRAGMA table_info(genes)"
            ).fetchall()
        ]

        symbol_column = next(
            (
                col for col in [
                    "gene_symbol",
                    "symbol",
                    "gene_name"
                ]
                if col in gene_columns
            ),
            None
        )

        if not symbol_column:
            raise Exception(
                "Gene symbol column not found in genes table."
            )

        # Check whether the gene exists
        gene = conn.execute(
            f"""
            SELECT gene_id
            FROM genes
            WHERE UPPER("{symbol_column}") = ?
            """,
            (gene_symbol,)
        ).fetchone()

        if not gene:
            raise ValueError(
                f"Gene {gene_symbol} not found in database."
            )

        gene_id = gene["gene_id"]

        # Retrieve all proteins associated with the gene
        rows = conn.execute("""
            SELECT
                p.*,
                gp.relationship_type,
                gp.evidence_source
            FROM proteins p
            INNER JOIN gene_proteins gp
                ON p.protein_id = gp.protein_id
            WHERE gp.gene_id = ?
            ORDER BY p.protein_id ASC
        """, (gene_id,)).fetchall()

        return [dict(row) for row in rows]

    finally:
        conn.close()