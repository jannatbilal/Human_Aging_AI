
import pandas as pd

input_path = __import__("pathlib").Path(__file__).resolve().parent.parent / "data" / "ranked_candidate_genes.csv"
output_path = __import__("pathlib").Path(__file__).resolve().parent.parent / "data" / "unique_candidate_genes.csv"

# Load the ranked probe results
data = pd.read_csv(input_path)

# Remove empty gene symbols
data = data.dropna(subset=["Symbol"]).copy()

# Keep the strongest-evidence probe for each gene
data = data.sort_values(
    by=["adjusted_p_value", "p_value"],
    ascending=True
)

unique_genes = data.drop_duplicates(
    subset=["Symbol"],
    keep="first"
).copy()

# Rank genes by statistical evidence
unique_genes = unique_genes.reset_index(drop=True)
unique_genes.insert(
    0,
    "rank",
    range(1, len(unique_genes) + 1)
)

# Save the unique gene list
unique_genes.to_csv(output_path, index=False)

print("Unique genes:", unique_genes["Symbol"].nunique())
print("\nTop 20 unique gene candidates:")

print(
    unique_genes[
        [
            "rank",
            "Symbol",
            "spearman_correlation",
            "adjusted_p_value",
            "evidence_category"
        ]
    ].head(20).to_string(index=False)
)

print("\nSaved to:", output_path)
