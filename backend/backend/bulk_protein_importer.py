from backend.db import get_connection, table_columns, insert_returning_id
from pathlib import Path

from backend.protein_importer import import_proteins_for_gene


BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "database" / "aging_platform.db"


def bulk_import_proteins(limit=20):
    if not isinstance(limit, int) or isinstance(limit, bool):
        raise ValueError("Limit must be a valid integer.")

    if limit < 1 or limit > 307:
        raise ValueError("Limit must be between 1 and 307.")

    conn = get_connection()

    try:
        columns = list(table_columns(conn, "genes"))

        symbol_column = next(
            (
                col for col in ["gene_symbol", "symbol", "gene_name"]
                if col in columns
            ),
            None
        )

        if not symbol_column:
            raise ValueError("Gene symbol column not found.")

        genes = conn.execute(
            f'''
            SELECT DISTINCT TRIM("{symbol_column}") AS gene_symbol
            FROM genes
            WHERE "{symbol_column}" IS NOT NULL
              AND TRIM("{symbol_column}") != ''
            ORDER BY gene_id
            LIMIT %s
            ''',
            (limit,)
        ).fetchall()

        gene_symbols = [row["gene_symbol"] for row in genes]

    finally:
        conn.close()

    results = []
    successful = 0
    failed = 0
    total_proteins = 0

    for gene_symbol in gene_symbols:
        try:
            result = import_proteins_for_gene(gene_symbol)

            results.append(result)
            successful += 1

            total_proteins += result.get(
                "new_relationships", 0
            )

        except Exception as error:
            results.append({
                "gene": gene_symbol,
                "error": str(error)
            })

            failed += 1

    return {
        "total_genes_processed": len(gene_symbols),
        "successful_genes": successful,
        "failed_genes": failed,
        "total_new_relationships": total_proteins,
        "results": results
    }