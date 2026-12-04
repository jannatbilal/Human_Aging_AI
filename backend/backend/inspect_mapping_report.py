import csv
from pathlib import Path
from collections import defaultdict

BASE_DIR = Path(__file__).resolve().parent
CSV_PATH = BASE_DIR.parent / "Data" / "refseq_uniprot_mapping.csv"

if not CSV_PATH.exists():
    print("ERROR: Mapping CSV file nahi mili:", CSV_PATH)
    raise SystemExit

mapped = defaultdict(set)
unmapped = set()
total_rows = 0

with open(CSV_PATH, "r", encoding="utf-8-sig", newline="") as file:
    reader = csv.DictReader(file)

    print("CSV Columns:", reader.fieldnames)

    for row in reader:
        total_rows += 1

        refseq = (row.get("refseq_accession") or "").strip()
        uniprot = (row.get("uniprot_accession") or "").strip()
        status = (row.get("mapping_status") or "").strip().lower()

        if not refseq:
            continue

        if status == "mapped" and uniprot:
            mapped[refseq].add(uniprot)
        else:
            unmapped.add(refseq)

print("\n========== MAPPING REPORT ==========")
print("Total CSV rows:", total_rows)
print("Unique mapped RefSeq:", len(mapped))
print("Unique unmapped RefSeq:", len(unmapped))
print("Total unique RefSeq:", len(set(mapped) | unmapped))

print("\n========== MAPPED ACCESSIONS ==========")
for refseq, accessions in sorted(mapped.items()):
    print(refseq, " -> ", ", ".join(sorted(accessions)))

print("\n========== UNMAPPED ACCESSIONS ==========")
for refseq in sorted(unmapped):
    print(refseq)

print("\n========== MULTIPLE MAPPINGS ==========")
multiple = {
    refseq: accessions
    for refseq, accessions in mapped.items()
    if len(accessions) > 1
}

if multiple:
    for refseq, accessions in sorted(multiple.items()):
        print(refseq, " -> ", ", ".join(sorted(accessions)))
else:
    print("No multiple mappings found.")

print("\n========== REPORT COMPLETE ==========")
from pathlib import Path

report = Path(__file__).resolve().parent.parent / "Data" / "mapping_full_report.txt"

with open(report, "w", encoding="utf-8") as f:
    f.write("MAPPED ACCESSIONS\n")
    for refseq, accessions in sorted(mapped.items()):
        f.write(f"{refseq} -> {', '.join(sorted(accessions))}\n")

    f.write("\nUNMAPPED ACCESSIONS\n")
    for refseq in sorted(unmapped):
        f.write(refseq + "\n")

print("Full report saved:", report)