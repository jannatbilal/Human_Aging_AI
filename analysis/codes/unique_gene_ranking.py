
import pandas as pd

# File paths
input_path = __import__("pathlib").Path(__file__).resolve().parent.parent / "data" / "full_gene_age_ranking.csv"
output_path = __import__("pathlib").Path(__file__).resolve().parent.parent / "data" / "unique_gene_ranking.csv"

print("Loading full gene ranking...")

data = pd.read_csv(input_path)

# Keep rows that have a gene symbol
data = data.dropna(subset=["Symbol"])

# Remove empty gene symbols
data = data[data["Symbol"].astype(str).str.strip() != ""]

# Sort by adjusted p-value
data = data.sort_values("adjusted_p_value", ascending=True)

# Keep one row per gene
unique_genes = data.drop_duplicates(
    subset=["Symbol"],
    keep="first"
)

# Save the unique gene ranking
unique_genes.to_csv(output_path, index=False)

print("Total annotated probes:", len(data))
print("Unique genes:", unique_genes["Symbol"].nunique())

print("\nTop 20 unique candidate genes:")
print(
    unique_genes[
        [
            "Symbol",
            "spearman_correlation",
            "adjusted_p_value"
        ]
    ].head(20).to_string(index=False)
)

print("\nSaved unique gene ranking to:")
print(output_path)
