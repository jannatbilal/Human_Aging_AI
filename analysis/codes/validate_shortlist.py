
import pandas as pd

file_path = __import__("pathlib").Path(__file__).resolve().parent.parent / "data" / "candidate_gene_shortlist.csv"

data = pd.read_csv(file_path)

print("Total rows:", len(data))
print("Missing gene symbols:", data["Symbol"].isna().sum())
print("Duplicate gene symbols:", data["Symbol"].duplicated().sum())
print("Missing adjusted p-values:", data["adjusted_p_value"].isna().sum())
print("Missing correlations:", data["spearman_correlation"].isna().sum())

print("\nSignificance label check:")
print(data["significance"].value_counts())

print("\nValidation complete.")
