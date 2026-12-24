
import csv
import io
import zipfile
import urllib.request
from pathlib import Path
from datetime import datetime, timezone


BASE_DIR = Path(__file__).resolve().parent.parent

OUTPUT_DIR = BASE_DIR / "discovery_staging"
OUTPUT_FILE = OUTPUT_DIR / "drugage_records.csv"

DRUGAGE_URL = (
    "https://www.genomics.senescence.info/drugs/dataset.zip"
)

EXPECTED_COLUMNS = [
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
]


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
                f"Unexpected DrugAge CSV files: {csv_files}"
            )

        with archive.open(csv_files[0]) as file:
            text_file = io.TextIOWrapper(
                file,
                encoding="utf-8-sig",
                newline=""
            )

            reader = csv.DictReader(text_file)

            if reader.fieldnames != EXPECTED_COLUMNS:
                raise ValueError(
                    "DrugAge CSV columns have changed.\n"
                    f"Found: {reader.fieldnames}"
                )

            records = list(reader)

    if not records:
        raise ValueError("DrugAge returned no records.")

    return records


def save_staging_records(records):
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    retrieved_at = datetime.now(timezone.utc).isoformat()

    extra_columns = [
        "source",
        "source_url",
        "retrieved_at_utc",
        "target_match_status",
    ]

    fieldnames = EXPECTED_COLUMNS + extra_columns

    with OUTPUT_FILE.open(
        "w",
        encoding="utf-8-sig",
        newline=""
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=fieldnames
        )

        writer.writeheader()

        for record in records:
            output = dict(record)

            output.update({
                "source": "DrugAge",
                "source_url": DRUGAGE_URL,
                "retrieved_at_utc": retrieved_at,
                "target_match_status": "not_assessed",
            })

            writer.writerow(output)


def main():
    print("DRUGAGE DISCOVERY")
    print("-----------------")

    print("Downloading DrugAge dataset...")

    records = download_drugage()

    unique_compounds = {
        row["compound_name"].strip()
        for row in records
        if row["compound_name"].strip()
    }

    records_with_pubmed = sum(
        bool(row["pubmed_id"].strip())
        for row in records
    )

    save_staging_records(records)

    print("\nDOWNLOAD SUMMARY")
    print("----------------")
    print(f"Experiment records: {len(records)}")
    print(f"Unique compounds: {len(unique_compounds)}")
    print(f"Records with PubMed IDs: {records_with_pubmed}")
    print(f"Saved to: {OUTPUT_FILE}")

    print("\nExisting database was not modified.")
    print("Direct protein interactions have not been established.")


if __name__ == "__main__":
    main()
