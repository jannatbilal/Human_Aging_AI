
import csv
import json
import subprocess
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "analysis" / "data"

INPUT_FILE = DATA / "chembl_compound_protein_evidence.csv"

# Separate outputs preserve the earlier lookup results.
LOOKUP_FILE = DATA / "chembl_compound_name_lookup_set.csv"
OUTPUT_FILE = DATA / "chembl_compound_protein_evidence_named_set.csv"

BASE_URL = "https://www.ebi.ac.uk/chembl/api/data"
BATCH_SIZE = 50


LOOKUP_FIELDS = [
    "compound_chembl_id",
    "compound_name",
    "molecule_type",
    "max_phase",
    "lookup_status"
]


def read_csv(path):
    with open(path, "r", newline="", encoding="utf-8-sig") as file:
        return list(csv.DictReader(file))


def save_lookup(rows):
    with open(LOOKUP_FILE, "w", newline="", encoding="utf-8-sig") as file:
        writer = csv.DictWriter(file, fieldnames=LOOKUP_FIELDS)
        writer.writeheader()
        writer.writerows(rows)


def api_get(batch):
    ids = ";".join(batch)
    url = f"{BASE_URL}/molecule/set/{ids}.json"

    result = subprocess.run(
        [
            "curl.exe",
            "-sS",
            "--fail",
            "--max-time",
            "60",
            url
        ],
        capture_output=True,
        text=True,
        timeout=70
    )

    if result.returncode != 0:
        raise RuntimeError(result.stderr or "curl request failed")

    data = json.loads(result.stdout)
    return data.get("molecules", [])


def main():
    if not INPUT_FILE.exists():
        raise FileNotFoundError(INPUT_FILE)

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
        and row.get("lookup_status") in (
            "Name found",
            "No preferred name in ChEMBL"
        )
    }

    remaining = [
        cid for cid in compound_ids
        if cid not in lookup
    ]

    total_batches = (
        len(remaining) + BATCH_SIZE - 1
    ) // BATCH_SIZE

    print("Already completed:", len(lookup))
    print("IDs remaining:", len(remaining))
    print("Batches remaining:", total_batches)

    for batch_number, start in enumerate(
        range(0, len(remaining), BATCH_SIZE),
        start=1
    ):
        batch = remaining[start:start + BATCH_SIZE]

        print(
            f"\nBatch {batch_number}/{total_batches} "
            f"({len(batch)} IDs)",
            flush=True
        )

        try:
            molecules = None
            last_error = None

            for attempt in range(3):
                try:
                    molecules = api_get(batch)
                    break
                except Exception as error:
                    last_error = error
                    print(
                        f"Retry {attempt + 1}/3: {error}",
                        flush=True
                    )
                    time.sleep(3 * (attempt + 1))

            if molecules is None:
                raise RuntimeError(str(last_error))

            returned_ids = set()

            for molecule in molecules:
                cid = molecule.get("molecule_chembl_id")

                if not cid:
                    continue

                returned_ids.add(cid)
                preferred_name = molecule.get("pref_name") or ""

                lookup[cid] = {
                    "compound_chembl_id": cid,
                    "compound_name": preferred_name,
                    "molecule_type": molecule.get("molecule_type") or "",
                    "max_phase": molecule.get("max_phase", ""),
                    "lookup_status": (
                        "Name found"
                        if preferred_name
                        else "No preferred name in ChEMBL"
                    )
                }

            missing_from_response = [
                cid for cid in batch
                if cid not in returned_ids
            ]

            save_lookup(list(lookup.values()))

            print("Returned:", len(returned_ids))
            print("Not returned in this batch:", len(missing_from_response))
            print("Names found so far:", sum(
                bool(row["compound_name"])
                for row in lookup.values()
            ))
            print("Saved completed IDs:", len(lookup), flush=True)

            # Missing IDs are deliberately not marked completed.
            # They can be retried when the script runs again.

        except Exception as error:
            print("Batch failed:", error, flush=True)
            print("Previous progress has been saved.")
            break

        time.sleep(0.3)

    # Build a separate enriched evidence file.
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

    found = sum(
        row.get("lookup_status") == "Name found"
        for row in lookup.values()
    )

    blank_names = sum(
        row.get("lookup_status") == "No preferred name in ChEMBL"
        for row in lookup.values()
    )

    print("\n========== NAME RETRIEVAL SUMMARY ==========")
    print("Unique compound IDs:", len(compound_ids))
    print("Completed lookup IDs:", len(lookup))
    print("Preferred names found:", found)
    print("No preferred name:", blank_names)
    print("Not yet completed:", len(compound_ids) - len(lookup))
    print("Lookup CSV:", LOOKUP_FILE)
    print("Named evidence CSV:", OUTPUT_FILE)
    print("Original evidence CSV modified: NO")


if __name__ == "__main__":
    main()
