#understand ages of 106 people in the dataset
import pandas as pd
import matplotlib.pyplot as plt
# Load sample information
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"

file_path = DATA_DIR / "sample_info.csv"
data = pd.read_csv(file_path)
# Display basic information
print("Dataset information:")
print(data.info())
# Statistical summary of ages
print("\nAge statistical summary:")
print(data["age"].describe())
# Count samples in age groups
data["age_group"] = pd.cut(
    data["age"],
    bins=[0, 30, 60, 100],
    labels=["Young", "Middle-aged", "Older"]
)
print(data["age_group"].value_counts().sort_index())
# Plot age distribution
plt.figure(figsize=(8, 5))
plt.hist(data["age"], bins=15, edgecolor="black")
plt.title("Age Distribution")
plt.xlabel("Age")
plt.ylabel("Number of Samples")
plt.show()
#Histogram graph
print("\nLoading gene expression dataset...")

# STEP 2: Gene Expression Distribution
print("\nLoading gene expression dataset...")
expression_file = DATA_DIR / "GSE58137-GPL10558_series_matrix (1).txt"
expression = pd.read_csv(
    expression_file,
    sep="\t",
    comment="!",
    index_col=0
)
print("Dataset loaded successfully!")
# Convert expression values into numeric format
expression = expression.apply(pd.to_numeric, errors="coerce")
print("\nExpression dataset shape:")
print(expression.shape)
print("\nExpression statistical summary:")
print(expression.describe().loc[["mean", "std", "min", "max"]])
# Histogram
plt.figure(figsize=(8, 5))
plt.hist(
    expression.values.flatten(),
    bins=50,
    edgecolor="black"
)
plt.title("Gene Expression Distribution")
plt.xlabel("Gene Expression Values")
plt.ylabel("Frequency")
plt.show()
# STEP 3: Check missing values
print("\nMissing values in expression dataset:")
print(expression.isnull().sum().sum())
# STEP 6: Expression distribution across samples
sample_means = expression.mean(axis=0)
plt.figure(figsize=(10, 5))
plt.hist(sample_means, bins=20, edgecolor="black")
plt.title("Average Gene Expression Across Samples")
plt.xlabel("Average Expression")
plt.ylabel("Number of Samples")
plt.show()
# STEP 7: Expression variability across samples
sample_std = expression.std(axis=0)
plt.figure(figsize=(10, 5))
plt.hist(sample_std, bins=20, edgecolor="black")
plt.title("Gene Expression Variability Across Samples")
plt.xlabel("Standard Deviation")
plt.ylabel("Number of Samples")
plt.show()
# STEP 8: Verify sample matching
print("\nChecking sample matching...")
print("Age dataset samples:", len(data))
print("Expression dataset samples:", expression.shape[1])
print("Do sample IDs match in the same order?")
print(list(data["sample_id"]) == list(expression.columns))