
import pandas as pd

file_path = __import__("pathlib").Path(__file__).resolve().parent.parent / "data" / "GPL10558-50081.txt"

annotation = pd.read_csv(
    file_path,
    sep="\t",
    comment="#",
    low_memory=False
)

print("Available protein-related columns:")

for column in annotation.columns:
    if any(
        word in column.lower()
        for word in ["protein", "symbol", "definition", "entrez", "refseq"]
    ):
        print(column)

print("\nExample protein annotations:")

print(
    annotation[
        ["Symbol", "Protein_Product", "Definition"]
    ].head(10).to_string(index=False)
)
