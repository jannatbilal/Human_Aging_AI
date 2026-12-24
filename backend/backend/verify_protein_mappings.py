import csv
import json
from backend.db import get_connection, table_columns, insert_returning_id
import time
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.error import URLError, HTTPError
from urllib.parse import quote

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR.parent / "database" / "aging_platform.db"
MAPPING_FILE = BASE_DIR.parent / "Data" / "refseq_uniprot_mapping.csv"
OUTPUT_FILE = BASE_DIR.parent / "Data" / "verified_protein_mappings.csv"

# RefSeq accession ke saath original gene symbol hasil karo
connection = get_connection()
candidate_rows = connection.execute(
    "SELECT symbol, protein_accession FROM gene_candidates"
).fetchall()
connection.close()

refseq_to_symbols = {}

for symbol, accession in candidate_rows:
    if symbol and accession:
        refseq = str(accession).strip()
        refseq_to_symbols.setdefault(refseq, set()).add(str(symbol).strip())

results = []

with open(MAPPING_FILE, encoding="utf-8-sig", newline="") as file:
    reader = csv.DictReader(file)

    for row in reader:
        refseq = row["refseq_accession"].strip()
        uniprot = row["uniprot_accession"].strip()
        status = row["mapping_status"].strip().lower()

        if status != "mapped" or not uniprot:
            continue

        symbols = sorted(refseq_to_symbols.get(refseq, set()))

        try:
            url = (
                "https://rest.uniprot.org/uniprotkb/"
                + quote(uniprot, safe="")
                + ".json"
            )
            request = Request(
                url,
                headers={"User-Agent": "AgingGeneResearchPlatform/1.0"}
            )

            with urlopen(request, timeout=30) as response:
                data = json.loads(response.read().decode("utf-8"))

            gene_names = []

            for gene in data.get("genes", []):
                name = gene.get("geneName", {}).get("value")
                if name:
                    gene_names.append(name)

                for synonym in gene.get("synonyms", []):
                    value = synonym.get("value")
                    if value:
                        gene_names.append(value)

            gene_names = sorted(set(gene_names))

            if not symbols:
                match_status = "gene_symbol_not_found"
            elif any(s.upper() in [g.upper() for g in gene_names]
                     for s in symbols):
                match_status = "gene_symbol_match"
            else:
                match_status = "gene_symbol_mismatch"

            protein_name = (
                data.get("proteinDescription", {})
                .get("recommendedName", {})
                .get("fullName", {})
                .get("value", "")
            )

            results.append({
                "refseq_accession": refseq,
                "gene_symbol": "; ".join(symbols),
                "uniprot_accession": uniprot,
                "uniprot_gene_names": "; ".join(gene_names),
                "protein_name": protein_name,
                "entry_type": data.get("entryType", ""),
                "verification": match_status
            })

            print(refseq, uniprot, match_status)

        except (HTTPError, URLError, TimeoutError, ValueError, KeyError) as error:
            results.append({
                "refseq_accession": refseq,
                "gene_symbol": "; ".join(symbols),
                "uniprot_accession": uniprot,
                "uniprot_gene_names": "",
                "protein_name": "",
                "entry_type": "",
                "verification": "api_error: " + str(error)
            })

        time.sleep(0.2)

fields = [
    "refseq_accession",
    "gene_symbol",
    "uniprot_accession",
    "uniprot_gene_names",
    "protein_name",
    "entry_type",
    "verification"
]

with open(OUTPUT_FILE, "w", encoding="utf-8-sig", newline="") as file:
    writer = csv.DictWriter(file, fieldnames=fields)
    writer.writeheader()
    writer.writerows(results)

print("\nVerification complete.")
print("Total mapping records:", len(results))
print("Gene symbol matches:",
      sum(r["verification"] == "gene_symbol_match" for r in results))
print("Mismatches:",
      sum(r["verification"] == "gene_symbol_mismatch" for r in results))
print("Output:", OUTPUT_FILE)