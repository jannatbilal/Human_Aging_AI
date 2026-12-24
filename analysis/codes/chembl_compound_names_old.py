
import csv
import json
import time
import urllib.parse
import urllib.request
from pathlib import Path
from urllib.error import HTTPError, URLError

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "analysis" / "data"

INPUT_FILE = DATA / "chembl_compound_protein_evidence.csv"
LOOKUP_FILE = DATA / "chembl_compound_name_lookup.csv"
OUTPUT_FILE = DATA / "chembl_compound_protein_evidence_named.csv"

BASE_URL = "https://www.ebi.ac.uk/chembl/api/data"
BATCH_SIZE = 80
PAGE_SIZE = 1000

HEADERS = {"User-Agent": "HumanAgingAI-research/1.0"}

LOOKUP_FIELDS = [
    "compound_chembl_id",
    "compound_name",
    "molecule_type",
    "max_phase",
    "lookup_status"
]


def api_get(params):
    query = urllib.parse.urlencode(params)
    url = f"{BASE_URL}/molecule.json?{query}"

    last_error = None

    for attempt in range(3):
        try:
            request = urllib.request.Request(url, headers=HEADERS)

            with urllib.request.urlopen(request, timeout=25) as response:
                return json.loads(response.read().decode("utf-8"))

        except (HTTPError, URLError, TimeoutError, OSError) as error:
            last_error = error
            print(f"  Retry {attempt + 1}/3: {error}", flush=True)
            time.sleep(2 * (attempt + 1))

    raise RuntimeError(str(last_error))


def read_csv(path):
    with open(path, "r", newline="", encoding="utf-8-sig") as file:
        return list(csv.DictReader(file))


def save_lookup(rows):
    with open(LOOKUP_FILE, "w", newline="", encoding="utf-8-sig") as file:
        writer = csv.DictWriter(file, fieldnames=LOOKUP_FIELDS)
        writer.writeheader()
        writer.writerows(rows)


def main():
    if not INPUT_FILE.exists():
        raise FileNotFoundError(INPUT_FILE)

    DATA.mkdir(parents=True, exist_ok=True)

    evidence = read_csv(INPUT_FILE)

    compound_ids = sorted({
        row["compound_chembl_id"].strip()
        for row in evidence
        if row.get("compound_chembl_id", "").strip()
    })

    print("Evidence records:", len(evidence))
    print("Unique compound IDs:", len(compound_ids))

    if LOOKUP_FILE.exists():
        lookup_rows = read_csv(LOOKUP_FILE)
    else:
        lookup_rows = []

    lookup = {
        row["compound_chembl_id"]: row
        for row in lookup_rows
        if row.get("compound_chembl_id")
    }

    remaining = [
        cid for cid in compound_ids
        if cid not in lookup
    ]

    total_batches = (len(remaining) + BATCH_SIZE - 1) // BATCH_SIZE

    print("Already looked up:", len(lookup))
    print("IDs remaining:", len(remaining))
    print("Batches remaining:", total_batches)

    for batch_number, start in enumerate(
        range(0, len(remaining), BATCH_SIZE), start=1
    ):
        batch = remaining[start:start + BATCH_SIZE]

        print(
            f"\nBatch {batch_number}/{total_batches} "
            f"({len(batch)} IDs)",
            flush=True
        )

        try:
            data = api_get({
                "molecule_chembl_id__in": ",".join(batch),
                "limit": PAGE_SIZE,
                "offset": 0,
                "only": "molecule_chembl_id,pref_name,molecule_type,max_phase"
            })

            returned = data.get("molecules", [])

            for molecule in returned:
                cid = molecule.get("molecule_chembl_id")

                if not cid:
                    continue

                lookup[cid] = {
                    "compound_chembl_id": cid,
                    "compound_name": molecule.get("pref_name") or "",
                    "molecule_type": molecule.get("molecule_type") or "",
                    "max_phase": molecule.get("max_phase", ""),
                    "lookup_status": (
                        "Name found"
                        if molecule.get("pref_name")
                        else "No preferred name in ChEMBL"
                    )
                }

            returned_ids = {
                molecule.get("molecule_chembl_id")
                for molecule in returned
            }

            # Record IDs not returned so they can be reviewed separately.
            for cid in batch:
                if cid not in returned_ids:
                    lookup[cid] = {
                        "compound_chembl_id": cid,
                        "compound_name": "",
                        "molecule_type": "",
                        "max_phase": "",
                        "lookup_status": "Not returned by ChEMBL"
                    }

            save_lookup(list(lookup.values()))

            print(
                "Names found so far:",
                sum(bool(x["compound_name"]) for x in lookup.values()),
                "| Saved IDs:",
                len(lookup),
                flush=True
            )

        except Exception as error:
            print("Batch failed:", error, flush=True)
            print("Progress from previous batches is saved.", flush=True)

            # Do not mark failed IDs as completed.
            break

        time.sleep(0.3)

    # Create a separate enriched copy; original evidence stays unchanged.
    lookup = {
        row["compound_chembl_id"]: row
        for row in read_csv(LOOKUP_FILE)
    } if LOOKUP_FILE.exists() else {}

    output_fields = list(evidence[0].keys()) if evidence else []
    if "compound_name" not in output_fields:
        output_fields.append("compound_name")

    with open(OUTPUT_FILE, "w", newline="", encoding="utf-8-sig") as file:
        writer = csv.DictWriter(file, fieldnames=output_fields)
        writer.writeheader()

        for row in evidence:
            result = dict(row)
            cid = result.get("compound_chembl_id", "")
            result["compound_name"] = lookup.get(cid, {}).get(
                "compound_name", ""
            )
            writer.writerow(result)

    named_count = sum(
        bool(row.get("compound_name"))
        for row in lookup.values()
    )

    print("\n========== NAME RETRIEVAL SUMMARY ==========")
    print("Unique compound IDs:", len(compound_ids))
    print("IDs in lookup:", len(lookup))
    print("Names found:", named_count)
    print("Names still missing:", len(compound_ids) - named_count)
    print("Lookup CSV:", LOOKUP_FILE)
    print("Named evidence CSV:", OUTPUT_FILE)
    print("Original evidence CSV modified: NO")


if __name__ == "__main__":
    main()
