
import pandas as pd

# Input and output paths
input_path = __import__("pathlib").Path(__file__).resolve().parent.parent / "data" / "final_gene_protein_information.csv"
output_path = __import__("pathlib").Path(__file__).resolve().parent.parent / "data" / "integration_gene_candidates.csv"

print("Loading final gene information...")

data = pd.read_csv(input_path)

# Mark statistical evidence
data["evidence_status"] = data["adjusted_p_value"].apply(
    lambda p: "Statistically significant"
    if pd.notna(p) and p < 0.05
    else "Exploratory candidate"
)

# Flag uncertain annotations

# Check annotation quality and protein accession separately
definitions = data["Definition"].fillna("")
accessions = data["Protein_Product"]

data["annotation_type"] = definitions.apply(
    lambda d: "Predicted annotation"
    if "PREDICTED" in d.upper()
    else "Pseudogene annotation"
    if "pseudogene" in d.lower()
    else "Standard annotation"
)

data["protein_accession_status"] = accessions.apply(
    lambda p: "Missing accession"
    if pd.isna(p) or str(p).strip() == ""
    else "Accession available; verify if needed"
)


# Keep fields useful for the compound-analysis module
columns = [
    "Symbol",
    "spearman_correlation",
    "adjusted_p_value",
    "age_association",
    "evidence_status",
    "Protein_Product",
    "Definition",
    "annotation_type",
    "protein_accession_status"
]

integration_data = data[columns].copy()

# Save integration file
integration_data.to_csv(output_path, index=False)

print("\nTotal genes prepared:", len(integration_data))
print("\nEvidence status:")
print(integration_data["evidence_status"].value_counts())

print("\nAnnotation types:")
print(integration_data["annotation_type"].value_counts())

print("\nProtein accession status:")
print(integration_data["protein_accession_status"].value_counts())

print("\nPreview:")
print(integration_data.head(10).to_string(index=False))

print("\nIntegration file saved to:")
print(output_path)
