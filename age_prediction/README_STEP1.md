# Step 1 — Age-Prediction Model: Starter Pack (plain English)

## What is GSE58137?

It is a public dataset from GEO (a free database of gene-expression data,
run by NCBI, the US National Center for Biotechnology Information).

- 106 people gave a blood sample.
- For each person, scientists measured how active about 21,394 genes were
  in their blood (using a machine called an Illumina HumanHT-12 V4 array).
- Each person also has an age (18 to 62 years, average about 43).
- The idea of our project: **can we guess a person's age just from how
  active their genes are?** That is what the model learns to do.

The teacher asked for this: start with a simple model (Elastic Net), then
compare two other models (Random Forest and XGBoost), and check all of them
against a very simple baseline — a model that always guesses the average age
(43 years). If our models are not better than just guessing 43 every time,
they are useless. We also skipped deep learning on purpose, because 106
people is too few for it.

## What did Step 1 do?

1. Downloaded the real dataset from GEO (no need to hunt for your local file).
2. Checked the numbers: 106 samples, 21,394 probes, average age 42.978 —
   all match the project summary exactly.
3. Built a table with one row per person: their age + the activity of our
   100 candidate genes.
4. Trained the first models and measured how close their age guesses are.

## Files made, and where they go on your computer

Everything is in `J:\Human_Aging_AI\age_prediction\` (copy the whole folder
from the workspace to that place on your computer):

| File | What it is |
|---|---|
| `expression_age_matrix.csv` | **The main table for Step 2.** 106 rows (one per person), columns: `sample_id`, `age`, + 82 genes. |
| `train_age_model.py` | The training script. Run it to train the models and see the scores. |
| `parse_gse58137.py` | The script that built the table from the GEO download. You normally do not need to run it again. |
| `STEP1_RESULTS.md` | The full results with all the real numbers. |
| `README_STEP1.md` | This file. |
| `venv/` | A Python folder with the libraries the scripts need (pandas, scikit-learn, xgboost). |
| `data/` | Raw downloads + extra tables (see below). |

Inside `data/`:
- `GSE58137-GPL10558_series_matrix.txt.gz` — the raw GEO download.
- `GPL10558.annot.gz` — the file that tells us which probe belongs to which gene.
- `full_expression_matrix.csv` — all 21,394 probes (not just our 100 genes), in case a later step wants them.
- `gene_coverage_report.csv` — for each of the 100 genes: found or not, and which probe was used.
- `probe_gene_map.csv` — the full probe-to-gene list.

## How to run the training

On your computer (Windows), open a terminal in `J:\Human_Aging_AI\age_prediction\` and run:

```
venv\Scripts\python train_age_model.py
```

(If you use the workspace copy on this machine instead, it is
`venv/bin/python train_age_model.py`.)

It takes a few seconds and prints the scores. No internet is needed to run it.

## What the scores mean (simple version)

- **MAE** (mean absolute error): on average, how many years is the guess
  wrong by? Smaller is better. The "always guess 43" baseline is wrong by
  9.85 years. Our best model (ElasticNet) is wrong by 7.32 years — better,
  but still not exact.
- **R²**: how much of the age differences the model explains. 0 means
  nothing, 1 means perfect. Baseline is 0. ElasticNet got 0.46 on one
  split, 0.32 on average over 5 splits.
- **Correlation**: how strongly the guesses move with the real ages.
  1 is perfect, 0 is no relation. ElasticNet got 0.72 on one split,
  0.66 on average.

Honest note: the result changes a lot depending on which people end up in
the test set (MAE 6.5 to 9.6 years across 5 splits). With only 106 people,
that is normal. Do not present one lucky split as the final result.

## Two things to know

1. **18 of the 100 genes are missing from the table.** They have no probe
   on this array (mostly old `LOC*` names). That is fine — the model uses
   the 82 genes we do have. The missing ones are listed in
   `data/gene_coverage_report.csv` and in `STEP1_RESULTS.md`.
2. **If your own local file is different, your local file wins.** This
   starter pack used the public GEO download so Step 2 can start without
   waiting. If the file in `J:\Human_Aging_AI\analysis\data\` has different
   samples or values, tell us — your local file is the real project data
   and we will rebuild the table from it instead.

## What is next (Step 2 and Step 3)?

- Step 2: try the models more carefully (for example, test different
  settings, and check which genes the model uses most).
- Step 3: SHAP explainability — a method that shows, for each prediction,
  which genes pushed the guess up or down. The script already has a marked
  TODO for this; it is not done yet.
