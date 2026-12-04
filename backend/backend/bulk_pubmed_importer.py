import sqlite3
import time
from pathlib import Path
from datetime import datetime, timezone

from backend.pubmed_importer import import_pubmed

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "database" / "aging_platform.db"


def setup_history_table():
    conn = sqlite3.connect(DB_PATH)

    try:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS import_history (
                history_id INTEGER PRIMARY KEY AUTOINCREMENT,
                gene_symbol TEXT NOT NULL,
                imported_at TEXT NOT NULL,
                status TEXT NOT NULL,
                pubmed_ids_found INTEGER DEFAULT 0,
                records_fetched INTEGER DEFAULT 0,
                new_records_inserted INTEGER DEFAULT 0,
                duplicate_records_skipped INTEGER DEFAULT 0,
                error_message TEXT
            )
        """)
        conn.commit()

    finally:
        conn.close()


def save_import_history(gene_symbol, status, report=None, error=None):
    report = report or {}

    conn = sqlite3.connect(DB_PATH)

    try:
        conn.execute("""
            INSERT INTO import_history (
                gene_symbol,
                imported_at,
                status,
                pubmed_ids_found,
                records_fetched,
                new_records_inserted,
                duplicate_records_skipped,
                error_message
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            gene_symbol,
            datetime.now(timezone.utc).isoformat(),
            status,
            report.get("pubmed_ids_found", 0),
            report.get("records_fetched", 0),
            report.get("new_records_inserted", 0),
            report.get("duplicate_records_skipped", 0),
            error
        ))

        conn.commit()

    finally:
        conn.close()


def get_gene_symbols(offset=0, limit=5):
    conn = sqlite3.connect(DB_PATH)

    try:
        rows = conn.execute("""
            SELECT gene_symbol
            FROM genes
            WHERE gene_symbol IS NOT NULL
              AND TRIM(gene_symbol) != ''
            ORDER BY gene_id
            LIMIT ? OFFSET ?
        """, (limit, offset)).fetchall()

        return [row[0] for row in rows]

    finally:
        conn.close()


def bulk_import_pubmed(
    email,
    offset=0,
    limit=5,
    max_results_per_gene=10
):
    if not email or "@" not in email:
        raise ValueError("A valid email address is required.")

    if offset < 0:
        raise ValueError("Offset cannot be negative.")

    if not 1 <= limit <= 10:
        raise ValueError("Limit must be between 1 and 10.")

    if not 1 <= max_results_per_gene <= 100:
        raise ValueError(
            "max_results_per_gene must be between 1 and 100."
        )

    setup_history_table()

    genes = get_gene_symbols(offset, limit)
    results = []

    for index, gene in enumerate(genes):
        try:
            report = import_pubmed(
                gene_symbol=gene,
                email=email,
                max_results=max_results_per_gene
            )

            save_import_history(
                gene,
                "success",
                report=report
            )

            results.append({
                "gene_symbol": gene,
                "status": "success",
                **report
            })

        except Exception as error:
            save_import_history(
                gene,
                "failed",
                error=str(error)
            )

            results.append({
                "gene_symbol": gene,
                "status": "failed",
                "error": str(error)
            })

        if index < len(genes) - 1:
            time.sleep(0.5)

    successful = sum(
        1 for item in results
        if item["status"] == "success"
    )

    return {
        "message": "Bulk PubMed import completed.",
        "genes_processed": len(genes),
        "successful_genes": successful,
        "failed_genes": len(genes) - successful,
        "results": results
    }