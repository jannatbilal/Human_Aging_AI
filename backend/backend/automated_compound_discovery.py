
import csv
import io
import sqlite3
import urllib.request
import zipfile
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "database" / "aging_platform.db"

DRUGAGE_URL = (
    "https://www.genomics.senescence.info/drugs/dataset.zip"
)

STAGING_DIR = BASE_DIR / "discovery_staging"
DRUGAGE_OUTPUT = STAGING_DIR / "drugage_records.csv"

EXPECTED_COLUMNS = {
    "compound_name",
    "species",
    "strain",
    "dosage",
    "age_at_initiation",
    "treatment_duration",
    "avg_lifespan_change_percent",
    "avg_lifespan_significance",
    "max_lifespan_change_percent",
    "max_lifespan_significance",
    "gender",
    "weight_change_percent",
    "weight_change_significance",
    "ITP",
    "pubmed_id",
}


def load_research_targets():
    if not DB_PATH.exists():
        raise FileNotFoundError(DB_PATH)

    conn = sqlite3.connect(str(DB_PATH), timeout=30)
    conn.row_factory = sqlite3.Row

    try:
        rows = conn.execute("""
            SELECT
                gr.rank,
                gr.symbol,
                gr.protein_accession AS ranked_accession,
                p.accession AS verified_protein_accession,
                p.protein_name
            FROM gene_rankings AS gr
            LEFT JOIN genes AS g
                ON UPPER(TRIM(g.gene_symbol)) =
                   UPPER(TRIM(gr.symbol))
            LEFT JOIN gene_proteins AS gp
                ON gp.gene_id = g.gene_id
            LEFT JOIN proteins AS p
                ON p.protein_id = gp.protein_id
            ORDER BY gr.rank, p.accession
        """).fetchall()

        targets = defaultdict(lambda: {
            "rank": None,
            "gene_symbol": None,
            "ranked_accession": None,
            "verified_proteins": []
        })

        for row in rows:
            item = targets[row["symbol"]]
            item["rank"] = row["rank"]
            item["gene_symbol"] = row["symbol"]
            item["ranked_accession"] = row["ranked_accession"]

            if row["verified_protein_accession"]:
                protein = {
                    "accession": row["verified_protein_accession"],
                    "protein_name": row["protein_name"]
                }

                if protein not in item["verified_proteins"]:
                    item["verified_proteins"].append(protein)

        if len(targets) != 100:
            raise ValueError(
                f"Expected 100 ranked genes; found {len(targets)}."
            )

        return dict(targets)

    finally:
        conn.close()


def download_drugage():
    request = urllib.request.Request(
        DRUGAGE_URL,
        headers={"User-Agent": "HumanAgingAI-Research/1.0"}
    )

    with urllib.request.urlopen(request, timeout=60) as response:
        archive_data = response.read()

    with zipfile.ZipFile(io.BytesIO(archive_data)) as archive:
        csv_files = [
            name for name in archive.namelist()
            if name.lower().endswith("drugage.csv")
        ]

        if len(csv_files) != 1:
            raise ValueError(
                f"Expected one DrugAge CSV; found {csv_files}"
            )

        with archive.open(csv_files[0]) as file:
            text_file = io.TextIOWrapper(
                file, encoding="utf-8-sig", newline=""
            )
            reader = csv.DictReader(text_file)

            actual_columns = set(reader.fieldnames or [])
            missing = EXPECTED_COLUMNS - actual_columns

            if missing:
                raise ValueError(
                    f"DrugAge CSV is missing columns: {sorted(missing)}"
                )

            records = list(reader)

    return records


def save_drugage_staging(records):
    STAGING_DIR.mkdir(parents=True, exist_ok=True)

    retrieved_at = datetime.now(timezone.utc).isoformat()

    extra_columns = [
        "source",
        "source_url",
        "retrieved_at_utc",
        "target_match_status"
    ]

    fieldnames = list(records[0].keys()) + extra_columns

    with DRUGAGE_OUTPUT.open(
        "w", encoding="utf-8-sig", newline=""
    ) as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()

        for record in records:
            output_record = dict(record)
            output_record.update({
                "source": "DrugAge",
                "source_url": DRUGAGE_URL,
                "retrieved_at_utc": retrieved_at,
                "target_match_status": "not_assessed"
            })
            writer.writerow(output_record)


def main():
    print("HUMAN AGING AI - COMPOUND DISCOVERY")
    print("----------------------------------")

    targets = load_research_targets()

    mapped = sum(
        bool(item["verified_proteins"])
        for item in targets.values()
    )

    print(f"Ranked genes loaded: {len(targets)}")
    print(f"Genes with verified protein mappings: {mapped}")
    print(f"Genes without verified protein mappings: {100 - mapped}")

    print("\nDownloading DrugAge...")
    records = download_drugage()

    if not records:
        raise ValueError("DrugAge returned no records.")

    unique_compounds = {
        row["compound_name"].strip()
        for row in records
        if row.get("compound_name", "").strip()
    }

    pubmed_records = sum(
        bool(row.get("pubmed_id", "").strip())
        for row in records
    )

    save_drugage_staging(records)

    print("\nDRUGAGE IMPORT SUMMARY")
    print("----------------------")
    print(f"Experiment records: {len(records)}")
    print(f"Unique compound names: {len(unique_compounds)}")
    print(f"Records with PubMed IDs: {pubmed_records}")
    print(f"Staging file: {DRUGAGE_OUTPUT}")
    print("\nDatabase unchanged.")
    print("Protein-target relationships not yet assessed.")


if __name__ == "__main__":
    main()
