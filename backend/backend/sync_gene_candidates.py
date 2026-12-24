from backend.db import get_connection, table_columns, insert_returning_id
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "database" / "aging_platform.db"


def sync_candidate_genes():
    if not DB_PATH.exists():
        raise FileNotFoundError("Database not found.")

    connection = get_connection()

    try:
        connection.execute("BEGIN")

        candidates = connection.execute("""
            SELECT DISTINCT symbol
            FROM gene_candidates
            WHERE symbol IS NOT NULL
              AND TRIM(symbol) != ''
        """).fetchall()

        existing_symbols = {
            row["gene_symbol"].upper()
            for row in connection.execute(
                "SELECT gene_symbol FROM genes"
            ).fetchall()
        }

        inserted = 0
        already_existing = 0

        for (symbol,) in candidates:
            symbol = symbol.strip()

            if symbol.upper() in existing_symbols:
                already_existing += 1
                continue

            connection.execute("""
                INSERT INTO genes (
                    gene_symbol,
                    organism
                )
                VALUES (%s, 'Homo sapiens')
            """, (symbol,))

            existing_symbols.add(symbol.upper())
            inserted += 1

        connection.commit()

        return {
            "status": "success",
            "candidate_genes": len(candidates),
            "new_genes_added": inserted,
            "already_existing": already_existing,
            "message": "Candidate genes synchronized successfully."
        }

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


if __name__ == "__main__":
    try:
        print(sync_candidate_genes())
    except Exception as error:
        print("Synchronization failed:", error)