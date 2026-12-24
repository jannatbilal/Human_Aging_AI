# Age prediction from gene expression — results

## In plain English

We used gene expression from the blood of 106 people (GEO GSE58137) to predict each person's age. The honest, leak-free answer: a model that chooses its genes without peeking at the held-out samples gets the age wrong by about 10.4 years on average — barely better than simply guessing the average age (43.0 years) for everyone, which is wrong by about 11.0 years. When the model is allowed to use the project's pre-selected candidate genes — genes chosen using all 106 samples, so the score is optimistic — the error drops to about 8.0 years. That gap is the leakage, and it is the most important finding: with only 106 people, selecting genes on the full data flatters the result. See the leakage note below before quoting any number.

## Data

- Source: GEO GSE58137, whole blood, Illumina HumanHT-12 V4.0 (GPL10558).
- Expression matrix: 21394 probes x 106 samples; 4792 probes had no gene symbol and were dropped; duplicate probes for the same gene were combined by taking the median.
- Final table: 106 samples x 12644 genes (see `data/expression_age_table.csv`, details in `data/DATA_README.md`).
- Age: n=106, mean 42.98 years, SD 12.70, range 18.18–62.50.
- Candidate genes: the project's 100-gene list (`data/genes_for_compound_analysis.csv`, 100 unique symbols; 79 of them are present in the expression table; missing: FAM39DP, LOC650761, GABBR1, FAM38A, PCNXL3, LOC196549, LOC344405, LOC647389, LOC441087, C3orf34, TSGA14, LOC652184, LOC730996, ERBB2IP, LOC391157, MGC52000, FAM39E, C6orf59, GIYD1, HCG2P7, LOC388969).
  Note: the file `ranked_candidate_genes.csv` in the same folder contains only 94 probes / 89 unique genes, so the 100-gene list used here is `genes_for_compound_analysis.csv`.
  Why only 79 of the 100 are in the table: in the GPL10558 annotation used here (2016), 11 of the 21 missing genes have a newer symbol (e.g. FAM38A→PIEZO1, TSGA14→CEP41, ERBB2IP→ERBIN), and the other 10 (including GABBR1 and the LOC/pseudogene symbols) have no symbol at all in this annotation, so their probes were dropped. A sensitivity run using the project's own probe→symbol mapping (`full_gene_age_ranking.csv`) is in `results_age_prediction_supplement.md`.

## Method

- Repeated 5-fold cross-validation, 5 repeats = 25 held-out folds; the same splits were used for every model (random_state=42). All scores are from held-out folds only — training-set scores are never reported.
- Baseline: always predict the mean age of the training fold.
- Elastic Net: features standardised inside the pipeline; alpha and l1_ratio chosen by inner cross-validation (5-fold for the 100-gene model, 3-fold for the all-gene model).
- Random Forest: 500 trees, min_samples_leaf=2.
- XGBoost: 300 trees, max_depth=3, learning_rate=0.05.
- No deep learning (n=106 is far too small), as the teacher advised.

## Results (mean ± SD over 25 held-out folds)

| Model | MAE (years) | RMSE (years) | R² | Pearson r | Leakage-flagged? |
|---|---|---|---|---|---|
| Baseline (always predict train mean age) | 10.98 ± 1.26 | 12.73 ± 1.23 | -0.072 ± 0.113 | n/a | No |
| Elastic Net — candidate genes (79/100 present) | 8.02 ± 1.37 | 9.70 ± 1.41 | 0.366 ± 0.172 | 0.642 ± 0.123 | YES — see leakage note |
| Elastic Net — all genes (leak-free) | 10.41 ± 1.63 | 12.34 ± 1.58 | -0.018 ± 0.222 | 0.327 ± 0.185 | No |
| Elastic Net — within-fold top-100 (leak-free) | 10.72 ± 1.74 | 12.62 ± 1.88 | -0.060 ± 0.242 | 0.289 ± 0.180 | No |
| Random Forest — candidate genes (79/100 present) | 8.49 ± 1.35 | 10.09 ± 1.39 | 0.318 ± 0.168 | 0.618 ± 0.133 | YES — see leakage note |
| XGBoost — candidate genes (79/100 present) | 8.01 ± 1.35 | 9.85 ± 1.45 | 0.340 ± 0.194 | 0.612 ± 0.135 | YES — see leakage note |

- MAE = average error in years (lower is better). R² = share of age variation explained (higher is better; 1 is perfect, 0 means no better than guessing the mean). Pearson r = correlation between predicted and real age (higher is better).
- Best model by MAE: **XGBoost — candidate genes (79/100 present)** (MAE 8.01 years, R² 0.340, r 0.612) — but this model is leakage-flagged (see below).
- Best leak-free model by MAE: **Elastic Net — all genes (leak-free)** (MAE 10.41 years, R² -0.018, r 0.327). This is the honest headline number.
- The baseline's correlation is not defined (it predicts one constant value), so it is shown as n/a.

## ⚠️ Leakage note — read this before quoting the 100-gene results

The 100 candidate genes were chosen by ranking all probes against age using **all 106 samples**. A model trained on those 100 genes has therefore already 'seen' the held-out samples during gene selection, so its scores are optimistic. The honest, leak-free numbers are the two Elastic Net variants: 'all genes' and 'within-fold top-100' (where the top 100 genes are re-chosen inside each training fold). Compare the 100-gene models against those, not against the baseline alone.

## Explainability

SHAP run with shap.LinearExplainer on the Elastic Net (candidate genes, 79 present) fitted on all 106 samples, with all 106 samples as the background; mean |SHAP| per gene saved in shap_summary.csv.

Most stable genes for the Elastic Net (candidate genes) — top-20 by |coefficient| in the most folds:

- BAG1: in top-20 in 25/25 folds
- FCGBP: in top-20 in 25/25 folds
- MKRN2: in top-20 in 25/25 folds
- PHGDH: in top-20 in 25/25 folds
- CC2D1B: in top-20 in 25/25 folds
- CD248: in top-20 in 24/25 folds
- MTMR11: in top-20 in 24/25 folds
- MEIS3P1: in top-20 in 23/25 folds
- COL9A2: in top-20 in 22/25 folds
- CISH: in top-20 in 20/25 folds

Full stability counts for every model are in `top_genes_stability.csv`.

## Pathway enrichment

Pathway enrichment NOT run: ImportError: DLL load failed while importing gse: An Application Control policy has blocked this file.

## Limitations

- n=106 is small: with ~15,000 genes and 106 people, models can overfit and the CV scores vary a lot between folds (see the ± SD values).
- The 100-gene results are leakage-flagged (see above).
- One dataset, one tissue (whole blood), one population (mostly African-American women in GSE58137); results may not generalise to other groups. No independent test set was available.
- Ages were used as recorded in GEO; some are rounded to 0.5 years.
- No deep learning was tried (too little data).

## Next steps

1. Show these numbers to the teacher and agree which model to present (recommend leading with the leak-free Elastic Net).
2. If the teacher wants it on the website: add a backend endpoint that serves `results_age_prediction.csv` and the top stable genes, plus a frontend 'Age prediction' section — a separate step, not done here.
3. If a second, independent ageing dataset can be found, test the trained model on it — that is the strongest check of all.
