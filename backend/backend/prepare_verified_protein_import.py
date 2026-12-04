import csv
from pathlib import Path
from collections import defaultdict

BASE_DIR = Path(__file__).resolve().parent
INPUT_FILE = BASE_DIR.parent / "Data" / "verified_protein_mappings.csv"
OUTPUT_FILE = BASE_DIR.parent / "Data" / "selected_protein_mappings.csv"

# In six cases, reviewed UniProt IDs are preferred.
PREFERRED_IDS = {
    "NP_000787.2": "P35462",   # DRD3
    "NP_002296.1": "P09382",  # LGALS1
    "NP_006711.3": "O14639",  # ABLIM1
    "NP_060789.2": "Q9NUW8",  # TDP1
    "NP_938405.1": "Q13283",  # G3BP1
    "NP_958845.1": "P23193",  # TCEA1
}

if not INPUT_FILE.exists():
    raise FileNotFoundError(f"Input file not found: {INPUT_FILE}")

grouped = defaultdict(list)

with open(INPUT_FILE, encoding="utf-8-sig", newline="") as file:
    for row in csv.DictReader(file):
        grouped[row["refseq_accession"].strip()].append(row)

selected = []
manual_review = []

for refseq, rows in sorted(grouped.items()):
    preferred = PREFERRED_IDS.get(refseq)

    if preferred:
        match = next(
            (r for r in rows
             if r["uniprot_accession"].strip() == preferred),
            None
        )

        if match:
            match = dict(match)
            match["selection_reason"] = "manually_verified_preferred_id"
            selected.append(match)
        else:
            manual_review.append(refseq)
        continue

    # First preference: exact gene-symbol match with reviewed Swiss-Prot.
    reviewed = [
        r for r in rows
        if r["verification"] == "gene_symbol_match"
        and "reviewed" in r["entry_type"].lower()
        and "unreviewed" not in r["entry_type"].lower()
    ]

    # Second preference: any exact gene-symbol match.
    matches = [
        r for r in rows
        if r["verification"] == "gene_symbol_match"
    ]

    candidates = reviewed or matches

    if candidates:
        chosen = dict(candidates[0])
        chosen["selection_reason"] = (
            "reviewed_swiss_prot"
            if reviewed else "gene_symbol_match"
        )
        selected.append(chosen)
    else:
        manual_review.append(refseq)

fields = [
    "refseq_accession",
    "gene_symbol",
    "uniprot_accession",
    "uniprot_gene_names",
    "protein_name",
    "entry_type",
    "verification",
    "selection_reason"
]

with open(OUTPUT_FILE, "w", encoding="utf-8-sig", newline="") as file:
    writer = csv.DictWriter(file, fieldnames=fields)
    writer.writeheader()
    writer.writerows(selected)

print("\nFinal mapping preparation complete.")
print("Selected unique RefSeq:", len(selected))
print("Needs manual review:", len(manual_review))
print("Output file:", OUTPUT_FILE)

if manual_review:
    print("\nAccessions needing review:")
    for accession in manual_review:
        print(accession)