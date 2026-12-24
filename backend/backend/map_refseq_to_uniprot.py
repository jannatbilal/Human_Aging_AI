import csv
import time
import requests
from backend.db import get_connection, table_columns, insert_returning_id
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "database" / "aging_platform.db"
OUTPUT_FILE = BASE_DIR / "Data" / "refseq_uniprot_mapping.csv"

API = "https://rest.uniprot.org"


def get_refseq_database_name(session):
    response = session.get(
        f"{API}/configure/idmapping/fields",
        timeout=30
    )
    response.raise_for_status()

    data = response.json()

    for group in data.get("groups", []):
        for item in group.get("items", []):
            display = item.get("displayName", "").lower()

            if (
                "refseq protein" in display
                and item.get("from") is True
            ):
                return item["name"]

    raise RuntimeError(
        "UniProt RefSeq Protein mapping source was not found."
    )


def get_accessions():
    if not DB_PATH.exists():
        raise FileNotFoundError("Database not found.")

    connection = get_connection()

    try:
        rows = connection.execute("""
            SELECT DISTINCT protein_accession
            FROM gene_candidates
            WHERE protein_accession IS NOT NULL
              AND TRIM(protein_accession) != ''
        """).fetchall()

        return sorted({row["protein_accession"].strip() for row in rows})

    finally:
        connection.close()


def map_refseq_accessions():
    session = requests.Session()
    session.headers.update({
        "User-Agent": "AgingGeneCompoundPlatform/1.0"
    })

    accessions = get_accessions()

    if not accessions:
        raise ValueError("No RefSeq accessions found.")

    from_database = get_refseq_database_name(session)

    submission = session.post(
        f"{API}/idmapping/run",
        data={
            "from": from_database,
            "to": "UniProtKB",
            "ids": ",".join(accessions)
        },
        timeout=60
    )
    submission.raise_for_status()

    job_id = submission.json()["jobId"]

    print("Mapping job submitted:", job_id)
    print("Total RefSeq accessions:", len(accessions))

    # Wait for UniProt mapping job.
    for attempt in range(60):
        response = session.get(
            f"{API}/idmapping/status/{job_id}",
            timeout=30
        )
        response.raise_for_status()

        status = response.json()

        if status.get("jobStatus") == "FINISHED":
            break

        if status.get("jobStatus") in ("FAILED", "ERROR"):
            raise RuntimeError(
                f"UniProt mapping failed: {status}"
            )

        if "results" in status or "failedIds" in status:
            break

        print("Waiting for mapping results...")
        time.sleep(3)

    else:
        raise TimeoutError(
            "UniProt mapping did not finish within the waiting period."
        )

    details_response = session.get(
        f"{API}/idmapping/details/{job_id}",
        timeout=30
    )
    details_response.raise_for_status()

    results_url = details_response.json()["redirectURL"]

    if "/results/" in results_url and "/stream/" not in results_url:
        results_url = results_url.replace(
            "/results/",
            "/results/stream/"
        )

    results_response = session.get(
        results_url,
        timeout=60
    )
    results_response.raise_for_status()

    result_data = results_response.json()

    mapping_rows = []
    mapped_sources = set()

    for item in result_data.get("results", []):
        refseq = item.get("from")
        target = item.get("to")

        if isinstance(target, dict):
            uniprot = (
                target.get("primaryAccession")
                or target.get("id")
            )
        else:
            uniprot = target

        if refseq and uniprot:
            mapping_rows.append({
                "refseq_accession": refseq,
                "uniprot_accession": uniprot,
                "mapping_status": "mapped"
            })
            mapped_sources.add(refseq)

    failed_ids = set(result_data.get("failedIds", []))
    failed_ids.update(set(accessions) - mapped_sources)

    for accession in sorted(failed_ids):
        mapping_rows.append({
            "refseq_accession": accession,
            "uniprot_accession": "",
            "mapping_status": "not_mapped"
        })

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

    with open(
        OUTPUT_FILE,
        "w",
        newline="",
        encoding="utf-8"
    ) as file:
        writer = csv.DictWriter(
            file,
            fieldnames=[
                "refseq_accession",
                "uniprot_accession",
                "mapping_status"
            ]
        )
        writer.writeheader()
        writer.writerows(mapping_rows)

    mapped_count = sum(
        row["mapping_status"] == "mapped"
        for row in mapping_rows
    )

    return {
        "status": "success",
        "submitted_accessions": len(accessions),
        "mapped_records": mapped_count,
        "unmapped_records": len(failed_ids),
        "output_file": str(OUTPUT_FILE)
    }


if __name__ == "__main__":
    try:
        print(map_refseq_accessions())
    except Exception as error:
        print("Mapping failed:", error)