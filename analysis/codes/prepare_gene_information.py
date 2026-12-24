
import pandas as pd

# Input files
shortlist_path = __import__("pathlib").Path(__file__).resolve().parent.parent / "data" / "candidate_gene_shortlist.csv"
annotation_path = __import__("pathlib").Path(__file__).resolve().parent.parent / "data" / "GPL10558-50081.txt"

# Output file
output_path = __import__("pathlib").Path(__file__).resolve().parent.parent / "data" / "genes_for_compound_analysis.csv"

print("Loading candidate shortlist...")
genes = pd.read_csv(shortlist_path)

print("Loading protein annotations...")
annotation = pd.read_csv(
    annotation_path,
    sep="\t",
    comment="#",
    low_memory=False
)

# Keep the required annotation columns
annotation = annotation[
    ["ID", "Symbol", "Protein_Product", "Definition"]
].copy()

# Remove empty gene symbols
annotation = annotation.dropna(subset=["Symbol"])

# Keep one annotation entry per gene symbol
annotation = annotation.drop_duplicates(
    subset=["Symbol"]
)

# Remove annotation fields already present in the shortlist
genes = genes.drop(
    columns=["Protein_Product", "Definition"],
    errors="ignore"
)

# Match candidates with protein information by gene symbol
result = genes.merge(
    annotation[["Symbol", "Protein_Product", "Definition"]],
    on="Symbol",
    how="left"
)

# Save the prepared information
result.to_csv(output_path, index=False)

print("\nCandidate genes:", len(result))
print(
    "Genes with protein information:",
    result["Protein_Product"].notna().sum()
)

print("\nPreview:")
print(
    result[
        ["Symbol", "Protein_Product", "adjusted_p_value"]
    ].head(10).to_string(index=False)
)

print("\nSaved to:")
print(output_path)
