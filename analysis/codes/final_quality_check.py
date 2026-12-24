
import pandas as pd

file_path = __import__("pathlib").Path(__file__).resolve().parent.parent / "data" / "final_gene_protein_information.csv"

data = pd.read_csv(file_path)

print("Total candidate genes:", len(data))
print("Duplicate gene symbols:", data["Symbol"].duplicated().sum())
print("Missing gene symbols:", data["Symbol"].isna().sum())
print("Missing protein descriptions:", data["Definition"].isna().sum())
print("Missing protein accession IDs:", data["Protein_Product"].isna().sum())

# Identify annotations marked as predicted
predicted = data["Definition"].fillna("").str.contains(
    "PREDICTED",
    case=False
)

print("Predicted annotations:", predicted.sum())

# Identify pseudogene annotations
pseudogene = data["Definition"].fillna("").str.contains(
    "pseudogene",
    case=False
)

print("Pseudogene annotations:", pseudogene.sum())

print("\nQuality check complete.")
