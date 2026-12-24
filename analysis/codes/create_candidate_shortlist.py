
import pandas as pd

# File paths
from pathlib import Path
import pandas as pd

# Get the directory containing this Python script
BASE_DIR = Path(__file__).resolve().parent

# Define the data directory
DATA_DIR = BASE_DIR.parent / "data"

# Input and output files
input_path = DATA_DIR / "unique_candidate_genes.csv"
output_path = DATA_DIR / "candidate_gene_shortlist.csv"

print("Loading unique gene ranking...")

data = pd.read_csv(input_path)

# Identify statistically significant genes
data["significance"] = data["adjusted_p_value"].apply(
    lambda p: "Statistically significant"
    if p < 0.05
    else "Needs further investigation"
)

# Describe the direction of association
data["age_association"] = data["spearman_correlation"].apply(
    lambda r: "Increases with age"
    if r > 0
    else "Decreases with age"
    if r < 0
    else "No correlation"
)

# Keep the 100 highest-ranked genes for an initial shortlist
shortlist = data.head(100).copy()

# Save the shortlist
shortlist.to_csv(output_path, index=False)

print("Genes in shortlist:", len(shortlist))
print(
    "Statistically significant genes:",
    (shortlist["adjusted_p_value"] < 0.05).sum()
)

print("\nTop 20 candidate genes:")
print(
    shortlist[
        [
            "Symbol",
            "spearman_correlation",
            "adjusted_p_value",
            "significance",
            "age_association"
        ]
    ].head(20).to_string(index=False)
)

print("\nSaved shortlist to:")
print(output_path)
