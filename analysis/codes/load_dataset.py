# import gzip



# with gzip.open(file_path, "rt", encoding="utf-8") as file:
#     for line in file:
#         if "age" in line.lower():
#             print(line.strip())

# import gzip



# with gzip.open(file_path, "rt", encoding="utf-8") as file:
#     for line in file:
# # beginning of actual expression able
#         if line.startswith("!series_matrix_table_begin"):
#             print("FOUND!")
#             print(next(file).strip())
#             break

#find sample
# import pandas as pd
# import gzip

# data = pd.read_csv(      #reads the dataset file.
#     file_path,            
#     sep="\t",            #tells Python that columns are separated by tabs.
#     comment="!",         #skips lines starting with ! while reading the table.
#     index_col=0          #uses the first column (probe IDs) as row labels.
# )
# print(data.columns[:5])  #prints the first 5 column names of the dataset.
# age=[]
# with open(file_path, "rt", encoding="utf-8") as file:
# # this tells that our sample and their age one by one This is called matching/alignment of metadata with expression data.
#     # for line in file:
#     #     if line.startswith("!Sample_characteristics_ch1"):
#     #         if "age" in line.lower():                
#     #             split_line=line.split("\t")
#     #             for i in split_line:
#     #                 if "age" in i.lower():
#     #                     age_value = i.split(":")
#     #                     cleaned_age=age_value[1].strip('" \n')
#     #                     age.append(float(cleaned_age))
#     #             print(len(age))
#     #             print(age)
#     for line in file:
#         if line.startswith("!Sample_characteristics_ch1"):
#             if "age" in line.lower():
#                 print(line)
#                 break
# # print(data.columns[:5])
# # print("Number of probes:", data.shape[0])
# # print("Number of samples:", data.shape[1])
# # print("Number of samples:", data.shape[1])
# # print("Number of ages:", len(age))
# # print(data.columns[0], age[0])

# #combines the sample IDs and ages into one table
# sample_info = pd.DataFrame({           #dataframe creates a table  
#     "sample_id": data.columns,         #sample id's stored in dat columns
#     "age": age
# })
# print(sample_info.head())              #head means show first 5 rows

# import pandas as pd
# import gzip
# age=[]
#     for line in range(100):
#         sample_line = next(file)
#         print(sample_line)
#         # if line.startswith("!Sample_characteristics_ch1"):
#         #     if "age" in line.lower():
#         #         split_line=line.split("\t")
#         #         for i in split_line:
#         #             if "age" in i.lower():
#         #                 age_value = i.split(":")
#         #                 cleaned_age=age_value[1].strip('" \n')
#         #                 age.append(float(cleaned_age))
#         #         print(len(age))
#         #         print(age)


import pandas as pd
import re
import os
file_path = __import__("pathlib").Path(__file__).resolve().parent.parent / "data" / "GSE58137-GPL10558_series_matrix (1).txt"

# Load gene expression data
data = pd.read_csv(
    file_path,
    sep="\t",
    comment="!",
    index_col=0
)

print("First 5 sample IDs:", data.columns[:5])
print("Number of probes:", data.shape[0])
print("Number of samples:", data.shape[1])

# Extract ages from the dataset file
age = []

with open(file_path, "rt", encoding="utf-8") as file:
    for line in file:
        if line.startswith("!Sample_characteristics_ch1"):
            if "age:" in line.lower():
                values = line.rstrip("\n").split("\t")

                for value in values:
                    match = re.search(r'age:\s*([\d.]+)', value, re.IGNORECASE)

                    if match:
                        age.append(float(match.group(1)))

                break

# Check the number of ages
print("Number of ages:", len(age))
print("First 5 ages:", age[:5])

# Create sample information only if the lengths match
if len(data.columns) == len(age):
    sample_info = pd.DataFrame({
        "sample_id": data.columns,
        "age": age
    })

    print(sample_info.head())

    # Save the sample information
    sample_info.to_csv(
        __import__("pathlib").Path(__file__).resolve().parent.parent / "data" / "sample_info.csv",
        index=False
    )

    print("Sample information saved successfully!")
else:
    print("Mismatch: sample IDs and ages have different lengths.")
    print("Samples:", len(data.columns))
    print("Ages:", len(age))

# STEP 2: Inspect and prepare gene-expression data

print("\n--- Dataset Inspection ---")

print("Original data shape:", data.shape)
print("Rows = probes, columns = samples")

# Check whether expression values are numeric
data = data.apply(pd.to_numeric, errors="coerce")

# Count missing values
print("Total missing values:", data.isna().sum().sum())

# Remove probes that have no expression values
data = data.dropna(axis=0, how="all")

# Fill remaining missing values with each probe's median
data = data.T.fillna(data.median(axis=1)).T

# Remove probes that still contain missing values
data = data.dropna(axis=0, how="any")

print("Shape after cleaning:", data.shape)

# Convert data into AI-friendly format:
# Each row = one sample
# Each column = one probe

X = data.T

print("AI input shape:", X.shape)
print("Sample information shape:", sample_info.shape)

# Check sample alignment
print("Sample order matches:",
      list(X.index) == list(sample_info["sample_id"]))

print("\nFirst 5 rows of AI input:")
print(X.iloc[:5, :5])

# STEP 3: Train an initial age-prediction model

from sklearn.model_selection import train_test_split              #train_test_split	Divides the data into training and testing groups
from sklearn.feature_selection import SelectKBest, f_regression   #f_regression	Scores probes based on their individual linear relationship with age
from sklearn.pipeline import Pipeline                         #Pipeline	Connects several steps into one workflow
from sklearn.preprocessing import StandardScaler       #StandardScaler	Puts selected features on comparable scales
from sklearn.linear_model import Ridge                #Ridge	Learns a relationship between expression and age
from sklearn.dummy import DummyRegressor                #DummyRegressor	Creates a simple baseline for comparison
from sklearn.metrics import mean_absolute_error, r2_score     #mean_absolute_error	Measures average prediction error in years,r2_score	Measures predictive performance relative to a mean-based reference

# X contains expression values; y contains sample ages
X = data.T

y = sample_info.set_index("sample_id").loc[X.index, "age"]

# Split samples into training and testing groups
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42
)

print("\nTraining samples:", len(X_train))
print("Testing samples:", len(X_test))

# Select informative probes, scale their values, and train Ridge Regression
model = Pipeline([
    ("selection", SelectKBest(score_func=f_regression, k=100)),
    ("scaling", StandardScaler()),
    ("regression", Ridge(alpha=1.0))
])

model.fit(X_train, y_train)

# Predict ages for unseen test samples
predictions = model.predict(X_test)

mae = mean_absolute_error(y_test, predictions)
r2 = r2_score(y_test, predictions)

print("\n--- Model Results ---")
print("Mean Absolute Error:", round(mae, 2), "years")
print("R-squared:", round(r2, 3))

# Compare against a simple median-age baseline
baseline = DummyRegressor(strategy="median")
baseline.fit(X_train, y_train)

baseline_predictions = baseline.predict(X_test)

baseline_mae = mean_absolute_error(y_test, baseline_predictions)

print("Baseline MAE:", round(baseline_mae, 2), "years")

# Rank selected probes by absolute model coefficient
selected_probes = X.columns[
    model.named_steps["selection"].get_support()
]

coefficients = model.named_steps["regression"].coef_

ranking = pd.DataFrame({
    "probe_id": selected_probes,
    "coefficient": coefficients,
    "importance": abs(coefficients)
})

ranking = ranking.sort_values(
    by="importance",
    ascending=False
)

print("\nTop 20 candidate probes:")
print(ranking.head(20).to_string(index=False))

# Save the ranking for further investigation
ranking.to_csv(
    __import__("pathlib").Path(__file__).resolve().parent.parent / "data" / "candidate_probe_ranking.csv",
    index=False
)

print("\nCandidate probe ranking saved!")
# Location of the annotation file
annotation_path = __import__("pathlib").Path(__file__).resolve().parent.parent / "data" / "GPL10558-50081.txt"
# Check whether the file exists
if os.path.exists(annotation_path):
    annotation = pd.read_csv(
        annotation_path,
        sep="\t",
        comment="#",
        low_memory=False
    )

    print("\nAnnotation file loaded successfully!")
    print("Columns:")
    print(annotation.columns.tolist())

    print("\nFirst 5 rows:")
    print(annotation.head())
else:
    print("File not found. Check the filename and folder.")

# Step: Match ranked probes with gene annotations

ranking_path = __import__("pathlib").Path(__file__).resolve().parent.parent / "data" / "candidate_probe_ranking.csv"
output_path = __import__("pathlib").Path(__file__).resolve().parent.parent / "data" / "annotated_candidate_genes.csv"

# Load the model's ranked probes
ranking = pd.read_csv(ranking_path)

# Keep only the annotation information we need
annotation_subset = annotation[
    ["ID", "Symbol", "Protein_Product", "Definition"]
].copy()

# Rename ID so it matches the model output column
annotation_subset = annotation_subset.rename(
    columns={"ID": "probe_id"}
)

# Connect each ranked probe to its annotation
annotated = ranking.merge(
    annotation_subset,
    on="probe_id",
    how="left"
)

# Save a new file without changing the original ranking
annotated.to_csv(output_path, index=False)

print("\n--- Annotated Candidate Genes ---")
print(annotated.head(20).to_string(index=False))
print("\nSaved annotated results to:")
print(output_path)

print("\nProbes with gene symbols:",
      annotated["Symbol"].notna().sum(),
      "out of", len(annotated))
