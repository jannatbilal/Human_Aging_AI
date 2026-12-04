
import pandas as pd
import numpy as np
from io import StringIO
from scipy.stats import rankdata, t as t_distribution
from statsmodels.stats.multitest import multipletests

# File locations
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"

dataset_path = DATA_DIR / "GSE58137-GPL10558_series_matrix (1).txt"
annotation_path = DATA_DIR / "annotated_candidate_genes.csv"
sample_info_path = DATA_DIR / "sample_info.csv"
output_path = DATA_DIR / "gene_age_association.csv"

# 1. Load sample ages
sample_info = pd.read_csv(sample_info_path)
sample_info.columns = sample_info.columns.str.strip()

sample_info["age"] = pd.to_numeric(
    sample_info["age"], errors="coerce"
)
sample_info = sample_info.dropna(subset=["age"])

# 2. Load the expression table from the GEO file
with open(dataset_path, "r", encoding="utf-8", errors="replace") as file:
    lines = file.readlines()

header_index = None

for i, line in enumerate(lines):
    if line.startswith('"ID_REF"') or line.startswith("ID_REF"):
        header_index = i
        break

if header_index is None:
    raise ValueError("Could not find the ID_REF expression-table header.")

expression = pd.read_csv(
    StringIO("".join(lines[header_index:])),
    sep="\t",
    index_col=0,
    low_memory=False
)

expression.index.name = "probe_id"
expression = expression.apply(pd.to_numeric, errors="coerce")
expression = expression.dropna(axis=0, how="any")

# Samples become rows; probes become columns
X = expression.T

# 3. Match expression samples with their ages
sample_info = sample_info.set_index("sample_id")
common_samples = X.index.intersection(sample_info.index)

X = X.loc[common_samples]
ages = sample_info.loc[common_samples, "age"]

print("Expression shape:", expression.shape)
print("Samples matched:", len(common_samples))
print("Age values matched:", len(ages))

if len(common_samples) < 3:
    raise ValueError("Too few matched samples to calculate correlations.")

# 4. Calculate Spearman correlations efficiently
print("\nCalculating probe-age associations...")

expression_ranks = rankdata(X.to_numpy(), axis=0)
age_ranks = rankdata(ages.to_numpy())

age_centered = age_ranks - age_ranks.mean()
expression_centered = (
    expression_ranks - expression_ranks.mean(axis=0)
)

numerator = (
    expression_centered * age_centered[:, None]
).sum(axis=0)

denominator = np.sqrt(
    (expression_centered ** 2).sum(axis=0)
    * (age_centered ** 2).sum()
)

correlations = np.divide(
    numerator,
    denominator,
    out=np.zeros_like(numerator, dtype=float),
    where=denominator != 0
)

# Calculate approximate p-values
n = len(ages)
safe_r = np.clip(correlations, -0.999999999, 0.999999999)

t_values = safe_r * np.sqrt(
    (n - 2) / (1 - safe_r ** 2)
)

p_values = 2 * t_distribution.sf(
    np.abs(t_values), df=n - 2
)

results = pd.DataFrame({
    "probe_id": X.columns,
    "spearman_correlation": correlations,
    "p_value": p_values
})

# Correct for testing thousands of probes
results["adjusted_p_value"] = multipletests(
    results["p_value"].fillna(1),
    method="fdr_bh"
)[1]

# 5. Load the existing annotation CSV
annotation = pd.read_csv(
    annotation_path,
    sep=None,
    engine="python"
)

annotation.columns = annotation.columns.str.strip()

print("\nAnnotation columns:")
print(annotation.columns.tolist())

# Support common annotation column names
column_map = {
    "ID": "probe_id",
    "probe_id": "probe_id",
    "Symbol": "Symbol",
    "symbol": "Symbol",
    "Protein_Product": "Protein_Product",
    "Definition": "Definition"
}

available = {}
for original, standard in column_map.items():
    if original in annotation.columns and standard not in available.values():
        available[standard] = original

if "probe_id" not in available:
    raise ValueError(
        "The annotation file has no probe ID column. "
        "Check the printed annotation columns and use the original "
        "platform annotation file if necessary."
    )

annotation_subset = annotation[
    list(available.values())
].rename(columns={
    original: standard
    for standard, original in available.items()
})

# 6. Join associations with gene annotations
results = results.merge(
    annotation_subset,
    on="probe_id",
    how="left"
)

results = results.sort_values("adjusted_p_value")
results.to_csv(output_path, index=False)

print("\nTop 20 probe-age associations:")
print(results.head(20).to_string(index=False))

print("\nSaved results to:", output_path)
print(
    "Probes with adjusted p-value below 0.05:",
    (results["adjusted_p_value"] < 0.05).sum()
)
#COL9A2: Its measured expression tends to increase with age in these samples.
#CD8B: Its measured expression tends to decrease with age in these samples.