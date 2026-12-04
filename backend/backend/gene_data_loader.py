from pathlib import Path
import pandas as pd

DATA_DIR = Path(__file__).resolve().parent.parent / "Data"

CANDIDATES_FILE = DATA_DIR / "integration_gene_candidates.csv"
PROTEIN_FILE = DATA_DIR / "final_gene_protein_information.csv"


def load_gene_data():
    candidates = pd.read_csv(CANDIDATES_FILE)
    proteins = pd.read_csv(PROTEIN_FILE)

    merged = candidates.merge(
        proteins,
        on="Symbol",
        how="inner",
        suffixes=("_candidate", "_protein"),
        validate="one_to_one"
    )

    print("GENE DATA LOADED SUCCESSFULLY")
    print("Candidate genes:", len(candidates))
    print("Protein records:", len(proteins))
    print("Merged genes:", len(merged))
    print("Missing protein products:",
          proteins["Protein_Product"].isna().sum())

    print(merged.head(5).to_string(index=False))

    return merged


if __name__ == "__main__":
    load_gene_data()