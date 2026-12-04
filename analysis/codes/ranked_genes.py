
import pandas as pd

# Input: results from our age-association analysis
input_path = __import__("pathlib").Path(__file__).resolve().parent.parent / "data" / "gene_age_association.csv"

# Output: ranked candidates for researchers
output_path = __import__("pathlib").Path(__file__).resolve().parent.parent / "data" / "ranked_candidate_genes.csv"

# Load the association results
data = pd.read_csv(input_path)

# Keep rows with a known gene symbol
data = data.dropna(subset=["Symbol"]).copy()

# Keep probes with valid statistical results
data = data.dropna(
    subset=["spearman_correlation", "adjusted_p_value"]
)

# Rank the candidates by adjusted p-value,
# with the strongest statistical evidence first
data = data.sort_values(
    by=["adjusted_p_value", "p_value"],
    ascending=True
)

# Add a simple evidence category
data["evidence_category"] = data["adjusted_p_value"].apply(
    lambda p: (
        "Statistically significant"
        if p < 0.05
        else "Needs further investigation"
    )
)

# Save the ranked list
data.to_csv(output_path, index=False)

print("Total ranked probe records:", len(data))
print("\nTop 20 candidates:")
print(
    data[
        [
            "probe_id",
            "Symbol",
            "spearman_correlation",
            "adjusted_p_value",
            "evidence_category"
        ]
    ].head(20).to_string(index=False)
)

print("\nSaved ranked candidates to:")
print(output_path)
