
import csv
import json
import sqlite3
import time
import urllib.parse
import urllib.request
from pathlib import Path
from urllib.error import URLError, HTTPError

ROOT = Path(__file__).resolve().parents[2]
DB_PATH = ROOT / "backend" / "database" / "aging_platform.db"
OUTPUT_DIR = ROOT / "analysis" / "data"

EVIDENCE_FILE = OUTPUT_DIR / "chembl_compound_protein_evidence.csv"
COVERAGE_FILE = OUTPUT_DIR / "chembl_gene_coverage.csv"

BASE_URL = "https://www.ebi.ac.uk/chembl/api/data"
HEADERS = {"User-Agent": "HumanAgingAI-research/1.0"}
PAGE_SIZE = 100

EVIDENCE_FIELDS = [
    "gene_symbol", "uniprot_accession", "protein_name",
    "target_chembl_id", "target_type", "compound_name",
    "compound_chembl_id", "assay_chembl_id", "assay_description",
    "assay_confidence_score", "assay_type", "relationship_type",
    "measurement", "standard_value", "standard_units",
    "pchembl_value", "publication_title", "publication_year",
    "doi", "pubmed_id", "document_chembl_id", "source",
    "evidence_classification", "source_url"
]

COVERAGE_FIELDS = [
    "gene_symbol", "uniprot_accession", "protein_name",
    "human_single_protein_targets",
    "direct_binding_assays_confidence_9",
    "qualifying_activity_records", "status"
]


def api_get(endpoint, params=None):
    query = urllib.parse.urlencode(params or {})
    url = f"{BASE_URL}/{endpoint}.json"
    if query:
        url += "?" + query

    last_error = None

    for attempt in range(3):
        try:
            request = urllib.request.Request(url, headers=HEADERS)
            with urllib.request.urlopen(request, timeout=20) as response:
                return json.loads(response.read().decode("utf-8"))
        except (TimeoutError, URLError, HTTPError, OSError) as error:
            last_error = error
            print(f"    API retry {attempt + 1}/3: {error}")
            time.sleep(2 * (attempt + 1))

    raise RuntimeError(f"ChEMBL request failed: {last_error}")


def fetch_pages(endpoint, params, collection):
    offset = 0

    while True:
        page_params = dict(params)
        page_params.update({
            "limit": PAGE_SIZE,
            "offset": offset
        })

        data = api_get(endpoint, page_params)
        records = data.get(collection, [])

        for record in records:
            yield record

        if len(records) < PAGE_SIZE:
            break

        offset += PAGE_SIZE
        time.sleep(0.15)


def load_candidate_proteins():
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row

    query = """
        SELECT DISTINCT
            gc.symbol AS gene_symbol,
            gc.protein_accession AS refseq_accession,
            p.accession AS uniprot_accession,
            p.protein_name AS protein_name
        FROM gene_candidates gc
        JOIN genes g
            ON UPPER(g.gene_symbol) = UPPER(gc.symbol)
        JOIN gene_proteins gp
            ON gp.gene_id = g.gene_id
        JOIN proteins p
            ON p.protein_id = gp.protein_id
        WHERE p.accession IS NOT NULL
          AND LENGTH(TRIM(p.accession)) > 0
        ORDER BY gc.symbol
    """

    rows = connection.execute(query).fetchall()
    connection.close()
    return [dict(row) for row in rows]


def read_csv(path, fields):
    if not path.exists():
        return []

    with open(path, "r", newline="", encoding="utf-8-sig") as file:
        return list(csv.DictReader(file))


def save_csv(path, fields, rows):
    with open(path, "w", newline="", encoding="utf-8-sig") as file:
        writer = csv.DictWriter(file, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def main():
    if not DB_PATH.exists():
        raise FileNotFoundError(f"Database not found: {DB_PATH}")

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    proteins = load_candidate_proteins()
    print("Candidate proteins found:", len(proteins))

    if not proteins:
        print("STOP: No mapped candidate proteins found.")
        return

    evidence_rows = read_csv(EVIDENCE_FILE, EVIDENCE_FIELDS)
    coverage_rows = read_csv(COVERAGE_FILE, COVERAGE_FIELDS)

    completed_genes = {
        row["gene_symbol"]
        for row in coverage_rows
        if not row.get("status", "").startswith("Retrieval error")
    }

    document_cache = {}

    for index, protein in enumerate(proteins, start=1):
        gene = protein["gene_symbol"]
        accession = protein["uniprot_accession"]

        if gene in completed_genes:
            print(f"\n[{index}/{len(proteins)}] {gene} — already completed; skipping")
            continue

        print(f"\n[{index}/{len(proteins)}] {gene} | {accession}", flush=True)

        coverage = {
            "gene_symbol": gene,
            "uniprot_accession": accession,
            "protein_name": protein["protein_name"],
            "human_single_protein_targets": 0,
            "direct_binding_assays_confidence_9": 0,
            "qualifying_activity_records": 0,
            "status": ""
        }

        try:
            targets = list(fetch_pages(
                "target",
                {"target_components__accession": accession},
                "targets"
            ))

            targets = [
                target for target in targets
                if target.get("organism") == "Homo sapiens"
                and target.get("target_type") == "SINGLE PROTEIN"
            ]

            coverage["human_single_protein_targets"] = len(targets)

            for target in targets:
                target_id = target.get("target_chembl_id")
                if not target_id:
                    continue

                print(f"  Target: {target_id}", flush=True)

                assays = list(fetch_pages(
                    "assay",
                    {
                        "target_chembl_id": target_id,
                        "relationship_type": "D",
                        "assay_type": "B",
                        "confidence_score": 9
                    },
                    "assays"
                ))

                assays = [
                    assay for assay in assays
                    if assay.get("confidence_score") == 9
                    and assay.get("relationship_type") == "D"
                    and assay.get("assay_type") == "B"
                ]

                coverage["direct_binding_assays_confidence_9"] += len(assays)
                print(f"  Qualifying assays: {len(assays)}", flush=True)

                for assay in assays:
                    assay_id = assay.get("assay_chembl_id")
                    if not assay_id:
                        continue

                    activities = fetch_pages(
                        "activity",
                        {
                            "assay_chembl_id": assay_id,
                            "standard_type__in": "Ki,Kd,IC50"
                        },
                        "activities"
                    )

                    for activity in activities:
                        measurement = activity.get("standard_type")
                        value = activity.get("standard_value")
                        compound_id = activity.get("molecule_chembl_id")

                        if measurement not in ("Ki", "Kd", "IC50"):
                            continue
                        if value is None or not compound_id:
                            continue

                        document_id = activity.get("document_chembl_id")

                        if document_id and document_id not in document_cache:
                            try:
                                document_cache[document_id] = api_get(
                                    f"document/{document_id}"
                                )
                            except Exception as error:
                                print(f"    Publication lookup failed: {error}")
                                document_cache[document_id] = {}

                        document = document_cache.get(document_id, {})

                        # ChEMBL activity records may include the preferred
                        # compound name. Do not make another request per compound.
                        compound_name = (
                            activity.get("molecule_pref_name")
                            or activity.get("pref_name")
                            or ""
                        )

                        classification = (
                            "Binding affinity measurement"
                            if measurement in ("Ki", "Kd")
                            else "Activity from a binding assay; inspect assay details"
                        )

                        evidence_rows.append({
                            "gene_symbol": gene,
                            "uniprot_accession": accession,
                            "protein_name": protein["protein_name"],
                            "target_chembl_id": target_id,
                            "target_type": "Homo sapiens SINGLE PROTEIN",
                            "compound_name": compound_name,
                            "compound_chembl_id": compound_id,
                            "assay_chembl_id": assay_id,
                            "assay_description": assay.get("description"),
                            "assay_confidence_score": assay.get("confidence_score"),
                            "assay_type": assay.get("assay_type"),
                            "relationship_type": assay.get("relationship_type"),
                            "measurement": measurement,
                            "standard_value": value,
                            "standard_units": activity.get("standard_units"),
                            "pchembl_value": activity.get("pchembl_value"),
                            "publication_title": document.get("title"),
                            "publication_year": document.get("year"),
                            "doi": document.get("doi"),
                            "pubmed_id": document.get("pubmed_id"),
                            "document_chembl_id": document_id,
                            "source": "ChEMBL",
                            "evidence_classification": classification,
                            "source_url": (
                                "https://www.ebi.ac.uk/chembl/compound_report_card/"
                                f"{compound_id}/"
                            )
                        })

                        coverage["qualifying_activity_records"] += 1

                    print(
                        f"    Finished assay {assay_id}; "
                        f"records for this gene: "
                        f"{coverage['qualifying_activity_records']}",
                        flush=True
                    )

            if coverage["qualifying_activity_records"]:
                coverage["status"] = "Evidence records retrieved"
            elif coverage["direct_binding_assays_confidence_9"]:
                coverage["status"] = "Assays found; no qualifying activity records"
            elif coverage["human_single_protein_targets"]:
                coverage["status"] = "Human target found; no qualifying assays"
            else:
                coverage["status"] = "No qualifying human single-protein target found"

        except Exception as error:
            coverage["status"] = f"Retrieval error: {error}"
            print("  ERROR:", error, flush=True)

        coverage_rows = [
            row for row in coverage_rows
            if row["gene_symbol"] != gene
        ]
        coverage_rows.append(coverage)

        # Save after every gene, including genes with errors.
        save_csv(EVIDENCE_FILE, EVIDENCE_FIELDS, evidence_rows)
        save_csv(COVERAGE_FILE, COVERAGE_FIELDS, coverage_rows)

        print("  Result:", coverage["status"], flush=True)
        print("  Progress saved.", flush=True)

    print("\n========== BATCH COMPLETE ==========")
    print("Mapped proteins:", len(proteins))
    print("Genes with coverage entries:", len(coverage_rows))
    print("Evidence records:", len(evidence_rows))
    print("Evidence CSV:", EVIDENCE_FILE)
    print("Coverage CSV:", COVERAGE_FILE)
    print("Database modified: NO")


if __name__ == "__main__":
    main()
