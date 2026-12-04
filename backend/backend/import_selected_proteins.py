import csv
import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR.parent / "database" / "aging_platform.db"
CSV_PATH = BASE_DIR.parent / "Data" / "selected_protein_mappings.csv"


def find_column(columns, possible_names):
    for name in possible_names:
        if name in columns:
            return name
    return None


def import_selected_proteins():

    if not DB_PATH.exists():
        raise FileNotFoundError("Database file not found.")

    if not CSV_PATH.exists():
        raise FileNotFoundError("Selected mapping CSV not found.")

    with open(CSV_PATH, encoding="utf-8-sig", newline="") as file:
        mappings = list(csv.DictReader(file))

    if not mappings:
        return {"status": "error", "message": "CSV is empty."}

    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row

    try:
        cursor = connection.cursor()

        def get_columns(table):
            return {
                row["name"]
                for row in cursor.execute(
                    f'PRAGMA table_info("{table}")'
                ).fetchall()
            }

        protein_columns = get_columns("proteins")
        link_columns = get_columns("gene_proteins")
        gene_columns = get_columns("genes")

        accession_col = find_column(
            protein_columns,
            ["accession", "uniprot_accession", "protein_accession"]
        )

        name_col = find_column(
            protein_columns,
            ["protein_name", "name"]
        )

        protein_id_col = find_column(
            protein_columns, ["protein_id", "id"]
        )

        gene_id_col = find_column(
            gene_columns, ["gene_id", "id"]
        )

        symbol_col = find_column(
            gene_columns, ["gene_symbol", "symbol"]
        )

        link_gene_col = find_column(
            link_columns, ["gene_id"]
        )

        link_protein_col = find_column(
            link_columns, ["protein_id"]
        )

        required = [
            accession_col, name_col, protein_id_col,
            gene_id_col, symbol_col,
            link_gene_col, link_protein_col
        ]

        if any(value is None for value in required):
            raise RuntimeError(
                "Database schema does not match expected columns. "
                "Import stopped without changing records."
            )

        optional_columns = {
            "organism": find_column(protein_columns, ["organism"]),
            "source": find_column(protein_columns, ["source"]),
            "gene_name": find_column(
                protein_columns, ["gene_name", "gene_symbol"]
            )
        }

        new_proteins = 0
        existing_proteins = 0
        new_links = 0
        existing_links = 0
        skipped = []

        with connection:

            for row in mappings:

                accession = row.get("uniprot_accession", "").strip()
                symbol = row.get("gene_symbol", "").strip()
                protein_name = row.get("protein_name", "").strip()

                if not accession or not symbol:
                    skipped.append(accession or "Missing data")
                    continue

                gene = cursor.execute(
                    f"""
                    SELECT "{gene_id_col}"
                    FROM genes
                    WHERE UPPER("{symbol_col}") = UPPER(?)
                    """,
                    (symbol,)
                ).fetchone()

                if not gene:
                    skipped.append(symbol)
                    continue

                gene_id = gene[0]

                protein = cursor.execute(
                    f"""
                    SELECT "{protein_id_col}"
                    FROM proteins
                    WHERE "{accession_col}" = ?
                    """,
                    (accession,)
                ).fetchone()

                if protein:
                    protein_id = protein[0]
                    existing_proteins += 1

                else:
                    values = {
                        accession_col: accession,
                        name_col: protein_name or accession
                    }

                    if optional_columns["organism"]:
                        values[optional_columns["organism"]] = "Homo sapiens"

                    if optional_columns["source"]:
                        values[optional_columns["source"]] = "UniProt"

                    if optional_columns["gene_name"]:
                        values[optional_columns["gene_name"]] = symbol

                    columns_sql = ", ".join(
                        f'"{column}"' for column in values
                    )
                    placeholders = ", ".join("?" for _ in values)

                    cursor.execute(
                        f"""
                        INSERT INTO proteins ({columns_sql})
                        VALUES ({placeholders})
                        """,
                        list(values.values())
                    )

                    protein_id = cursor.lastrowid
                    new_proteins += 1

                link = cursor.execute(
                    f"""
                    SELECT 1
                    FROM gene_proteins
                    WHERE "{link_gene_col}" = ?
                    AND "{link_protein_col}" = ?
                    """,
                    (gene_id, protein_id)
                ).fetchone()

                if link:
                    existing_links += 1
                else:
                    cursor.execute(
                        f"""
                        INSERT INTO gene_proteins
                        ("{link_gene_col}", "{link_protein_col}")
                        VALUES (?, ?)
                        """,
                        (gene_id, protein_id)
                    )
                    new_links += 1

        return {
            "status": "success",
            "selected_records": len(mappings),
            "new_proteins": new_proteins,
            "existing_proteins": existing_proteins,
            "new_gene_protein_links": new_links,
            "existing_links": existing_links,
            "skipped_records": skipped,
            "message": "Protein import completed."
        }

    finally:
        connection.close()


if __name__ == "__main__":
    print(import_selected_proteins())