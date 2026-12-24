
import pandas as pd

# File paths
shortlist_path = __import__("pathlib").Path(__file__).resolve().parent.parent / "data" / "genes_for_compound_analysis.csv"
annotation_path = __import__("pathlib").Path(__file__).resolve().parent.parent / "data" / "GPL10558-50081.txt"
output_path = __import__("pathlib").Path(__file__).resolve().parent.parent / "data" / "final_gene_protein_information.csv"

print("Loading candidate genes...")
genes = pd.read_csv(shortlist_path)

print("Loading gene annotations...")
annotation = pd.read_csv(
    annotation_path,
    sep="\t",
    comment="#",
    low_memory=False
)

# Keep only the useful annotation fields
annotation = annotation[
    ["Symbol", "Protein_Product", "Definition"]
].copy()

# Remove rows without gene symbols
annotation = annotation.dropna(subset=["Symbol"])

# Prefer annotation rows with a readable definition
annotation["has_definition"] = (
    annotation["Definition"].notna()
    & annotation["Definition"].astype(str).str.strip().ne("")
)

annotation = annotation.sort_values(
    "has_definition",
    ascending=False
)

# Keep one annotation record per gene
annotation = annotation.drop_duplicates(
    subset=["Symbol"],
    keep="first"
)

annotation = annotation.drop(columns=["has_definition"])

# Remove old annotation columns before merging
genes = genes.drop(
    columns=["Protein_Product", "Definition"],
    errors="ignore"
)

# Add protein information to the candidate genes
result = genes.merge(
    annotation,
    on="Symbol",
    how="left"
)

# Save final file
result.to_csv(output_path, index=False)

print("\nTotal candidate genes:", len(result))
print(
    "Genes with protein descriptions:",
    result["Definition"].notna().sum()
)

print("\nPreview:")
print(
    result[
        ["Symbol", "Protein_Product", "Definition"]
    ].head(10).to_string(index=False)
)

print("\nSaved to:")
print(output_path)
