import json
import sqlite3
from pathlib import Path
from datetime import datetime

# Project paths
BASE_DIR = Path(__file__).resolve().parent.parent
JSON_FILE = BASE_DIR / "Data" / "unique_gene_ranking.json"
DB_FILE = BASE_DIR / "database" / "aging_platform.db"


def import_gene_ranking():
    if not JSON_FILE.exists():
        raise FileNotFoundError(f"JSON file not found: {JSON_FILE}")

    with open(JSON_FILE, "r", encoding="utf-8") as file:
        data = json.load(file)

    ranked_genes = data.get("ranked_genes", [])

    if not ranked_genes:
        raise ValueError("No ranked_genes records found in JSON.")

    DB_FILE.parent.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(DB_FILE)

    try:
        cursor = connection.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS gene_rankings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                symbol TEXT NOT NULL UNIQUE,
                probe_id TEXT,
                spearman_correlation REAL,
                p_value REAL,
                adjusted_p_value REAL,
                significance TEXT,
                age_association TEXT,
                evidence_status TEXT,
                protein_accession TEXT,
                protein_product TEXT,
                rank INTEGER,
                updated_at TEXT
            )
        """)

        cursor.execute("CREATE INDEX IF NOT EXISTS idx_gene_rankings_rank ON gene_rankings(rank)")

        inserted = 0
        updated = 0

        for gene in ranked_genes:
            symbol = gene.get("symbol")

            if not symbol:
                continue

            cursor.execute(
                "SELECT id FROM gene_rankings WHERE symbol = ?",
                (symbol,)
            )

            existed = cursor.fetchone() is not None

            cursor.execute("""
                INSERT INTO gene_rankings (
                    symbol, probe_id, spearman_correlation,
                    p_value, adjusted_p_value, significance,
                    age_association, evidence_status,
                    protein_accession, protein_product,
                    rank, updated_at
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(symbol) DO UPDATE SET
                    probe_id = excluded.probe_id,
                    spearman_correlation = excluded.spearman_correlation,
                    p_value = excluded.p_value,
                    adjusted_p_value = excluded.adjusted_p_value,
                    significance = excluded.significance,
                    age_association = excluded.age_association,
                    evidence_status = excluded.evidence_status,
                    protein_accession = excluded.protein_accession,
                    protein_product = excluded.protein_product,
                    rank = excluded.rank,
                    updated_at = excluded.updated_at
            """, (
                symbol,
                gene.get("probe_id"),
                gene.get("spearman_correlation"),
                gene.get("p_value"),
                gene.get("adjusted_p_value"),
                gene.get("significance"),
                gene.get("age_association"),
                gene.get("evidence_status"),
                gene.get("protein_accession"),
                gene.get("protein_product"),
                gene.get("rank"),
                datetime.now().isoformat(timespec="seconds")
            ))

            if existed:
                updated += 1
            else:
                inserted += 1

        connection.commit()

        cursor.execute("SELECT COUNT(*) FROM gene_rankings")
        total = cursor.fetchone()[0]

        print({
            "status": "success",
            "source_records": len(ranked_genes),
            "new_records": inserted,
            "updated_records": updated,
            "total_database_rankings": total
        })

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


if __name__ == "__main__":
    import_gene_ranking()