
import pandas as pd

# File paths
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"

results_path = DATA_DIR / "gene_age_association.csv"
annotation_path = DATA_DIR / "GPL10558-50081.txt"
output_path = DATA_DIR / "full_gene_age_ranking.csv"
print("Loading age-association results...")
results = pd.read_csv(results_path)

print("Loading full platform annotation...")
annotation = pd.read_csv(
    annotation_path,
    sep="\t",
    comment="#",
    low_memory=False
)

# Clean column names
annotation.columns = annotation.columns.str.strip()

print("\nAnnotation columns:")
print(annotation.columns.tolist())

# Check the probe ID column
if "ID" not in annotation.columns:
    raise ValueError(
        "The annotation file does not contain an 'ID' column. "
        "Check the printed column names."
    )

# Keep available gene annotation fields
wanted_columns = [
    "ID",
    "Symbol",
    "Protein_Product",
    "Definition"
]

available_columns = [
    column for column in wanted_columns
    if column in annotation.columns
]

annotation = annotation[available_columns].copy()
print("\nSample probe IDs from results:")
print(results["probe_id"].head(10).tolist())

print("\nSample annotation IDs:")
print(annotation["ID"].head(10).tolist())

print("\nAnnotation ID data type:")
print(annotation["ID"].dtype)

print("\nAnnotation IDs matching results:")
print(
    annotation["ID"].astype(str).isin(
        results["probe_id"].astype(str)
    ).sum()
)
annotation = annotation.rename(columns={"ID": "probe_id"})
# Remove old annotation columns to avoid duplicate names
results = results.drop(
    columns=["Symbol", "Protein_Product", "Definition"],
    errors="ignore"
)
# Merge every age-associated probe with its annotation
results["probe_id"] = results["probe_id"].astype(str).str.strip()
annotation["probe_id"] = annotation["probe_id"].astype(str).str.strip()

full_results = results.merge(
    annotation,
    on="probe_id",
    how="left"
)

# Rank by adjusted p-value
full_results = full_results.sort_values(
    "adjusted_p_value",
    ascending=True
)

# Save all annotated probe results
full_results.to_csv(output_path, index=False)

print("\nTotal probes analyzed:", len(full_results))
print(
    "Probes with gene symbols:",
    full_results["Symbol"].notna().sum()
    if "Symbol" in full_results.columns else 0
)

print("\nTop 20 results:")
display_columns = [
    column for column in [
        "probe_id",
        "Symbol",
        "spearman_correlation",
        "adjusted_p_value"
    ]
    if column in full_results.columns
]

print(full_results[display_columns].head(20).to_string(index=False))

print("\nSaved full ranking to:")
print(output_path)
# Positive correlation (+): expression tended to increase with age.
# Negative correlation (−): expression tended to decrease with age.