
import pandas as pd

file_path = __import__("pathlib").Path(__file__).resolve().parent.parent / "data" / "integration_gene_candidates.csv"

data = pd.read_csv(file_path)

# Required fields for the next module
required_columns = [
    "Symbol",
    "spearman_correlation",
    "adjusted_p_value",
    "evidence_status",
    "Protein_Product",
    "Definition",
    "annotation_type",
    "protein_accession_status"
]

print("Testing integration file...\n")

# Check required columns
missing_columns = [
    col for col in required_columns
    if col not in data.columns
]

if missing_columns:
    print("Missing columns:", missing_columns)
else:
    print("PASS: All required columns are present.")

# Check gene symbols
if data["Symbol"].isna().any():
    print("WARNING: Some gene symbols are missing.")
else:
    print("PASS: All gene symbols are present.")

# Check duplicate genes
if data["Symbol"].duplicated().any():
    print("WARNING: Duplicate gene symbols found.")
else:
    print("PASS: No duplicate gene symbols.")

# Check the compound module's input candidates
usable = data[
    data["Protein_Product"].notna()
    & (data["Protein_Product"].astype(str).str.strip() != "")
]

print("\nTotal gene candidates:", len(data))
print("Candidates with protein accession IDs:", len(usable))
print("Candidates without protein accession IDs:", len(data) - len(usable))

print("\nFirst five candidates for the next module:")
print(
    usable[
        ["Symbol", "Protein_Product", "evidence_status"]
    ].head().to_string(index=False)
)

print("\nIntegration test complete.")
