import csv
from backend.db import get_connection, table_columns, insert_returning_id
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "database" / "aging_platform.db"
DATA_DIR = Path(__file__).resolve().parent.parent / "Data"

INTEGRATION_FILE = DATA_DIR / "integration_gene_candidates.csv"
PROTEIN_FILE = DATA_DIR / "final_gene_protein_information.csv"


def read_csv_file(file_path):
    if not file_path.exists():
        raise FileNotFoundError(
            f"Required CSV file not found: {file_path}"
        )

    with open(file_path, "r", encoding="utf-8-sig", newline="") as file:
        return list(csv.DictReader(file))


def clean_value(value):
    if value is None:
        return None

    value = str(value).strip()

    return value if value else None


def to_float(value, field_name, gene_symbol):
    value = clean_value(value)

    if value is None:
        return None

    try:
        return float(value)
    except ValueError:
        raise ValueError(
            f"Invalid {field_name} for gene {gene_symbol}: {value}"
        )


def validate_data(integration_data, protein_data):
    required_integration = [
        "Symbol",
        "spearman_correlation",
        "adjusted_p_value",
        "age_association",
        "evidence_status",
        "Protein_Product",
        "Definition",
        "annotation_type",
        "protein_accession_status",
    ]

    required_protein = [
        "Symbol",
        "probe_id",
        "p_value",
        "significance",
        "Protein_Product",
    ]

    if not integration_data:
        raise ValueError("Integration CSV is empty.")

    if not protein_data:
        raise ValueError("Protein information CSV is empty.")

    for column in required_integration:
        if column not in integration_data[0]:
            raise ValueError(
                f"Missing integration CSV column: {column}"
            )

    for column in required_protein:
        if column not in protein_data[0]:
            raise ValueError(
                f"Missing protein CSV column: {column}"
            )

    integration_symbols = [
        clean_value(row.get("Symbol"))
        for row in integration_data
    ]

    protein_symbols = [
        clean_value(row.get("Symbol"))
        for row in protein_data
    ]

    if None in integration_symbols or None in protein_symbols:
        raise ValueError("Some gene symbols are missing.")

    if len(integration_symbols) != len(set(integration_symbols)):
        raise ValueError("Duplicate gene symbols in integration CSV.")

    if len(protein_symbols) != len(set(protein_symbols)):
        raise ValueError("Duplicate gene symbols in protein CSV.")

    if set(integration_symbols) != set(protein_symbols):
        raise ValueError(
            "Gene symbols do not match between the two CSV files."
        )


def setup_candidate_table(connection):
    connection.execute("""
        CREATE TABLE IF NOT EXISTS gene_candidates (
            symbol TEXT PRIMARY KEY,
            probe_id TEXT,
            spearman_correlation DOUBLE PRECISION,
            p_value DOUBLE PRECISION,
            adjusted_p_value DOUBLE PRECISION,
            age_association TEXT,
            evidence_status TEXT,
            significance TEXT,
            protein_accession TEXT,
            protein_product TEXT,
            annotation_type TEXT,
            accession_status TEXT,
            definition TEXT
        )
    """)

    required_columns = {
        "symbol",
        "probe_id",
        "spearman_correlation",
        "p_value",
        "adjusted_p_value",
        "age_association",
        "evidence_status",
        "significance",
        "protein_accession",
        "protein_product",
        "annotation_type",
        "accession_status",
        "definition",
    }

    actual_columns = set(table_columns(connection, "gene_candidates"))

    missing = required_columns - actual_columns

    if missing:
        raise RuntimeError(
            "Existing gene_candidates table is missing columns: "
            + ", ".join(sorted(missing))
        )


def import_gene_candidates():
    if not DB_PATH.exists():
        raise FileNotFoundError(
            f"Database not found: {DB_PATH}"
        )

    integration_data = read_csv_file(INTEGRATION_FILE)
    protein_data = read_csv_file(PROTEIN_FILE)

    validate_data(integration_data, protein_data)

    protein_lookup = {
        clean_value(row["Symbol"]): row
        for row in protein_data
    }

    connection = get_connection()

    inserted = 0
    updated = 0

    try:
        setup_candidate_table(connection)

        for gene in integration_data:
            symbol = clean_value(gene["Symbol"])
            protein = protein_lookup[symbol]

            values = (
                symbol,
                clean_value(protein.get("probe_id")),
                to_float(
                    gene.get("spearman_correlation"),
                    "spearman_correlation",
                    symbol
                ),
                to_float(
                    protein.get("p_value"),
                    "p_value",
                    symbol
                ),
                to_float(
                    gene.get("adjusted_p_value"),
                    "adjusted_p_value",
                    symbol
                ),
                clean_value(gene.get("age_association")),
                clean_value(gene.get("evidence_status")),
                clean_value(protein.get("significance")),
                clean_value(gene.get("Protein_Product")),
                clean_value(protein.get("Protein_Product")),
                clean_value(gene.get("annotation_type")),
                clean_value(gene.get("protein_accession_status")),
                clean_value(gene.get("Definition")),
            )

            existing = connection.execute(
                "SELECT 1 FROM gene_candidates WHERE symbol = %s",
                (symbol,)
            ).fetchone()

            if existing:
                connection.execute("""
                    UPDATE gene_candidates
                    SET
                        probe_id = %s,
                        spearman_correlation = %s,
                        p_value = %s,
                        adjusted_p_value = %s,
                        age_association = %s,
                        evidence_status = %s,
                        significance = %s,
                        protein_accession = %s,
                        protein_product = %s,
                        annotation_type = %s,
                        accession_status = %s,
                        definition = %s
                    WHERE symbol = %s
                """, values[1:] + (symbol,))

                updated += 1

            else:
                connection.execute("""
                    INSERT INTO gene_candidates (
                        symbol,
                        probe_id,
                        spearman_correlation,
                        p_value,
                        adjusted_p_value,
                        age_association,
                        evidence_status,
                        significance,
                        protein_accession,
                        protein_product,
                        annotation_type,
                        accession_status,
                        definition
                    )
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                """, values)

                inserted += 1

        connection.commit()

        total = connection.execute(
            "SELECT COUNT(*) AS total FROM gene_candidates"
        ).fetchone()["total"]

        return {
            "status": "success",
            "message": "Gene candidates imported successfully.",
            "source_records": len(integration_data),
            "new_records": inserted,
            "updated_records": updated,
            "total_database_candidates": total,
        }

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


if __name__ == "__main__":
    try:
        result = import_gene_candidates()
        print(result)
    except Exception as error:
        print("Import failed:", error)