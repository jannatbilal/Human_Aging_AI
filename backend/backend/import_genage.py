import csv
import io
import sqlite3
import zipfile
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
ZIP_PATH = BASE_DIR / "Data" / "human_genes.zip"
DB_PATH = BASE_DIR / "database" / "aging_platform.db"

def main():
    if not ZIP_PATH.exists():
        print("ERROR: GenAge ZIP file nahi mili.")
        return

    if not DB_PATH.exists():
        print("ERROR: Database file nahi mili.")
        return

    with zipfile.ZipFile(ZIP_PATH, "r") as z:
        csv_name = next(
            (n for n in z.namelist()
             if n.lower().endswith("genage_human.csv")),
            None
        )
        if not csv_name:
            print("ERROR: GenAge CSV ZIP mein nahi mili.")
            print(z.namelist())
            return

        content = z.read(csv_name).decode("utf-8-sig")

    sample = content[:5000]
    try:
        delimiter = csv.Sniffer().sniff(
            sample, delimiters=",\t;"
        ).delimiter
    except csv.Error:
        delimiter = ","

    reader = csv.DictReader(
        io.StringIO(content), delimiter=delimiter
    )

    if not reader.fieldnames or "symbol" not in reader.fieldnames:
        print("ERROR: CSV columns expected format mein nahi hain.")
        print("Columns:", reader.fieldnames)
        return

    connection = sqlite3.connect(DB_PATH)

    try:
        columns = {
            row[1] for row in
            connection.execute("PRAGMA table_info(genes)")
        }

        required = {
            "gene_symbol", "gene_name", "organism",
            "aging_evidence", "ensembl_id"
        }

        if not required.issubset(columns):
            print("ERROR: genes table ka schema expected format se different hai.")
            print("Available columns:", sorted(columns))
            return

        added = 0
        skipped = 0

        for row in reader:
            symbol = (row.get("symbol") or "").strip()
            name = (row.get("name") or "").strip()
            why = (row.get("why") or "").strip()

            if not symbol:
                skipped += 1
                continue

            exists = connection.execute(
                "SELECT 1 FROM genes WHERE gene_symbol = ?",
                (symbol,)
            ).fetchone()

            if exists:
                skipped += 1
                continue

            connection.execute(
                """
                INSERT INTO genes
                (gene_symbol, gene_name, organism,
                 aging_evidence, ensembl_id)
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    symbol,
                    name or symbol,
                    "Homo sapiens",
                    why or "GenAge human gene dataset",
                    None
                )
            )
            added += 1

        connection.commit()
        print("GenAge import complete!")
        print("New genes added:", added)
        print("Existing/invalid records skipped:", skipped)

    except Exception as error:
        connection.rollback()
        print("Import failed:", error)

    finally:
        connection.close()

if __name__ == "__main__":
    main()