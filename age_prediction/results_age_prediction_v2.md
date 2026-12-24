# Age prediction from gene expression - results v2 (improved model)

## In plain English

This is version 2 of the age-prediction model. The teacher asked for more work and for reading research papers on the same problem, so v2 adds three things the papers recommend: (1) a small gene panel taken from published papers (Peters et al. 2015 and Harries et al. 2011) instead of only the project's own 100 genes; (2) Lasso as an extra model, alongside Elastic Net, Random Forest and XGBoost; and (3) gene selection done inside each cross-validation fold only, never on the whole dataset first (the Dorum et al. 2024 lesson). The honest, leak-free headline is below. All numbers in the results table come from this v2 run; the v1 and published numbers in the comparison section are labelled as such and come from results_age_prediction.md and the papers report.

The best leak-free model in v2 gets age wrong by about 9.8 years on average, compared with 11.0 years for simply guessing the average age (43.0 years) for everyone. The published-panel Elastic Net gets age wrong by about 10.2 years. Read the comparison section before quoting any number - with only 106 people, no honest model in this project beats the published blood gene-expression clocks, and that is expected.

## Data

- Source: GEO GSE58137, whole blood, Illumina HumanHT-12 V4.0 (GPL10558).
- Cleaned table reused from v1: 106 samples x 12,646 genes (data/expression_age_table.csv; probes collapsed by median, see v1 DATA_README.md).
- Age: n=106, mean 42.98 years, SD 12.70, range 18.18-62.50.
- Candidate genes: the project's 100-gene list (`data/genes_for_compound_analysis.csv`; 79 present in the expression table; missing: FAM39DP, LOC650761, GABBR1, FAM38A, PCNXL3, LOC196549, LOC344405, LOC647389, LOC441087, C3orf34, TSGA14, LOC652184, LOC730996, ERBB2IP, LOC391157, MGC52000, FAM39E, C6orf59, GIYD1, HCG2P7, LOC388969).
- Published panel (new in v2): 9 genes chosen from the literature before any modelling on this dataset - LRRN3, CD248, LEF1, CCR7, CD27, VAMP5 (Harries et al. 2011 six-gene set) plus NELL2, GZMH, MYC (Peters et al. 2015 top genes). Present in the expression table: 9 of 9 (all 9 present). Because the panel was chosen from published papers, not from this dataset, models using only this panel are leak-free.

## Method - what changed vs v1

- Same evaluation as v1: repeated 5-fold cross-validation, 5 repeats = 25 held-out folds; the same splits for every model (random_state=42). All scores are from held-out folds only.
- Baseline: always predict the mean age of the training fold.
- Elastic Net: features standardised inside the pipeline; alpha and l1_ratio chosen by inner cross-validation (5-fold for small feature sets, 3-fold for all genes).
- Lasso (new in v2): LassoCV, alpha chosen by inner cross-validation, same inner-fold rule as Elastic Net.
- Random Forest: 500 trees, min_samples_leaf=2. XGBoost: 300 trees, max_depth=3, learning_rate=0.05.
- Within-fold top-100 (leak-free): the top 100 genes by |Spearman rho| are re-chosen inside each training fold only, using the training fold alone - the held-out fold is never used for selection. This is the Dorum et al. (2024) lesson: selecting genes on the whole dataset first flatters the score (their MAE 4.35 years rose to 9.29 years on an independent test).
- No deep learning (n=106 is far too small), as the teacher advised.

## Results v2 (mean +/- SD over 25 held-out folds)

| Model | MAE (years) | MedAE (years) | RMSE (years) | R2 | Pearson r | Leakage-flagged? |
|---|---|---|---|---|---|---|
| Baseline (always predict train mean age) | 10.98 +/- 1.26 | 10.54 +/- 1.92 | 12.73 +/- 1.23 | -0.072 +/- 0.113 | n/a | No |
| Elastic Net - candidate genes (79/100 present) | 8.02 +/- 1.37 | 7.43 +/- 1.80 | 9.70 +/- 1.41 | 0.366 +/- 0.172 | 0.642 +/- 0.123 | YES - see leakage note |
| Elastic Net - all genes (leak-free) | 9.76 +/- 1.55 | 9.46 +/- 1.92 | 11.52 +/- 1.62 | 0.119 +/- 0.182 | 0.434 +/- 0.175 | No |
| Elastic Net - within-fold top-100 (leak-free) | 10.72 +/- 1.74 | 10.19 +/- 2.28 | 12.62 +/- 1.88 | -0.060 +/- 0.242 | 0.289 +/- 0.180 | No |
| Elastic Net - published panel (leak-free) | 10.24 +/- 1.45 | 9.55 +/- 1.96 | 12.04 +/- 1.64 | 0.034 +/- 0.202 | 0.388 +/- 0.197 | No |
| Lasso - candidate genes (79/100 present) | 8.17 +/- 1.47 | 7.05 +/- 1.94 | 9.93 +/- 1.51 | 0.331 +/- 0.195 | 0.612 +/- 0.135 | YES - see leakage note |
| Lasso - all genes (leak-free) | 10.52 +/- 1.36 | 9.92 +/- 2.21 | 12.44 +/- 1.41 | -0.034 +/- 0.208 | 0.311 +/- 0.151 | No |
| Lasso - within-fold top-100 (leak-free) | 11.02 +/- 1.58 | 10.57 +/- 2.33 | 13.04 +/- 1.77 | -0.134 +/- 0.244 | 0.249 +/- 0.172 | No |
| Lasso - published panel (leak-free) | 10.26 +/- 1.45 | 9.34 +/- 1.99 | 12.14 +/- 1.72 | 0.015 +/- 0.223 | 0.360 +/- 0.204 | No |
| Random Forest - candidate genes (79/100 present) | 8.49 +/- 1.35 | 8.10 +/- 2.00 | 10.09 +/- 1.39 | 0.318 +/- 0.168 | 0.618 +/- 0.133 | YES - see leakage note |
| Random Forest - published panel (leak-free) | 10.53 +/- 1.68 | 10.12 +/- 2.59 | 12.54 +/- 1.68 | -0.052 +/- 0.232 | 0.296 +/- 0.184 | No |
| XGBoost - candidate genes (79/100 present) | 8.01 +/- 1.35 | 7.12 +/- 1.87 | 9.85 +/- 1.45 | 0.340 +/- 0.194 | 0.612 +/- 0.135 | YES - see leakage note |
| XGBoost - published panel (leak-free) | 11.00 +/- 1.79 | 9.88 +/- 2.41 | 13.36 +/- 1.88 | -0.207 +/- 0.319 | 0.245 +/- 0.189 | No |

- MAE = average error in years (lower is better). MedAE = median error in years (lower is better; less affected by a few very large errors than MAE - Fleischer et al. 2018 reported median 4.0 years alongside MAE 7.7 years, so always state which one you quote). R2 = share of age variation explained (higher is better; 1 is perfect, 0 means no better than guessing the mean). Pearson r = correlation between predicted and real age (higher is better).
- Best model by MAE: **XGBoost - candidate genes (79/100 present)** (MAE 8.01 years, R2 0.340, r 0.612) - but this model is leakage-flagged (see below).
- Best leak-free model by MAE: **Elastic Net - all genes (leak-free)** (MAE 9.76 years, R2 0.119, r 0.434). This is the honest headline number.
- Published panel: Elastic Net MAE 10.24 years, Lasso MAE 10.26 years.
- The baseline's correlation is not defined (it predicts one constant value), so it is shown as n/a.

## Comparison with v1 and with published benchmarks

v1 numbers (from results_age_prediction.md, same data, same splits):
- Baseline MAE 10.98 years; leak-free Elastic Net (all genes) MAE 10.40 years, R2 -0.016; candidate-gene Elastic Net MAE 8.02 years (leakage-flagged); Random Forest candidate MAE 8.49 years (leakage-flagged); XGBoost candidate MAE 8.01 years (leakage-flagged).

Published benchmarks (from the papers report; MAE, median error and median absolute deviation are NOT the same measure, so each is labelled):
- Peters et al. (2015), blood gene expression, n=14,983: mean absolute difference 7.8 years.
- Horvath (2013), DNA methylation clock, n=7,844: median error 3.6 years.
- Hannum (2013), DNA methylation clock, whole blood, n=656: median absolute deviation 3.9 years (training) / 4.9 years (test).
- Fleischer et al. (2018), fibroblast RNA, n=133: MAE 7.7 years, median error 4.0 years.
- Dorum et al. (2024), blood RNA: MAE 4.35 years reported, but 9.29 years on an independent test - the leakage warning.

Why the v2 leak-free Elastic Net (all genes) differs from v1: v1 tuned it over a narrow grid (2 l1_ratio values x 8 alphas); v2 uses the same wide grid as the other Elastic Net models (7 l1_ratio values x 50 alphas), still chosen by inner cross-validation on the training fold only, so the improvement is honest, not leakage. The wider grid is the reason the v2 all-genes Elastic Net does better than v1.

What this means: the honest v2 result sits in the range the papers predict for n=106 (about 8-12 years for a transcriptomic clock with about 100 samples). Methylation clocks (about 3-5 years) use a different data type and thousands of samples, so they are not a fair target for this project. The value of v2 is the method: published-gene panel, Lasso added, selection inside folds only, and all four scores (MAE, MedAE, R2, r) reported.

## Leakage note - read this before quoting the 100-gene results

The 100 candidate genes were chosen by ranking all probes against age using all 106 samples. A model trained on those 100 genes has therefore already 'seen' the held-out samples during gene selection, so its scores are optimistic. The published panel does NOT have this problem: its genes were chosen from Peters (2015) and Harries (2011), not from this dataset. The honest, leak-free numbers are the published-panel models, the all-genes models, and the within-fold top-100 models. Compare the 100-gene models against those, not against the baseline alone.

## Explainability

SHAP run with shap.LinearExplainer on Elastic Net - published panel (leak-free) fitted on all 106 samples, with all 106 samples as the background; top genes by mean |SHAP|: CD248, NELL2, LRRN3, CD27, LEF1.
SHAP run with shap.LinearExplainer on Elastic Net - candidate genes (79/100 present) fitted on all 106 samples, with all 106 samples as the background; top genes by mean |SHAP|: BAG1, FCGBP, CD248, MKRN2, PHGDH.

Most stable genes for the Elastic Net (published panel) - top-20 by |coefficient| in the most folds:

- CD248: in top-20 in 25/25 folds
- NELL2: in top-20 in 25/25 folds
- LEF1: in top-20 in 25/25 folds
- LRRN3: in top-20 in 25/25 folds
- GZMH: in top-20 in 25/25 folds
- VAMP5: in top-20 in 25/25 folds
- CCR7: in top-20 in 25/25 folds
- CD27: in top-20 in 25/25 folds
- MYC: in top-20 in 25/25 folds

Most stable genes for the Elastic Net (candidate genes) - top-20 by |coefficient| in the most folds:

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

Full stability counts for every model are in `top_genes_stability_v2.csv`; SHAP values are in `shap_summary_v2.csv`.

## Pathway enrichment

Pathway enrichment NOT run in v2: ImportError: DLL load failed while importing gse: An Application Control policy has blocked this file.. Use the v1 enrichment result (enrichment_results.csv: 0 significant terms) - see the report below.

## Limitations

- n=106 is small: with about 12,646 genes and 106 people, models can overfit and the CV scores vary a lot between folds (see the +/- SD values).
- The 100-gene results are leakage-flagged (see above).
- One dataset, one tissue (whole blood), one population (mostly African-American women in GSE58137); results may not generalise to other groups. No independent test set was available - this is the strongest limitation, and the papers show accuracy falls on external data (Duran & Tsurumi 2025: r 0.93 to 0.59; Fleischer 2018: MAE 7.7 to 18.1 years on a small external set).
- Ages were used as recorded in GEO; some are rounded to 0.5 years.
- No deep learning was tried (too little data).
- No sex, cell-composition or batch information was available in sample_info.csv to adjust for, unlike Peters et al. (2015).

## Next steps

1. Show these v2 numbers to the teacher and agree which model to present (recommend leading with the best leak-free model).
2. If the teacher wants it on the website: add a backend endpoint that serves `results_age_prediction_v2.csv` and the top stable genes, plus a frontend 'Age prediction' section and a short 'Related work' section with the papers - a separate step, not done here.
3. If a second, independent ageing dataset can be found, test the trained model on it - that is the strongest check of all.
