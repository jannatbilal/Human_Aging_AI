# Age prediction from gene expression - results v3 (multi-cohort, harmonised)

## In plain English - what problem scientists have, and what v3 tried

The unsolved problem in the papers is generalisation: an age clock works inside its own study and then fails on new people from a different study. Duran and Tsurumi (2025) saw correlation fall from r 0.93 to r 0.59 on external data; Fleischer et al. (2018) saw MAE rise from 7.7 to 18.1 years; Dorum et al. (2024) saw MAE rise from 4.35 to 9.29 years on an independent test. Our project reproduced exactly that failure: v2 cross-validation on GSE58137 gave Elastic Net MAE 9.76 years (R2 0.119, r 0.434, baseline 10.98), but the frozen v2 model on 880 new Rotterdam people (GSE33828) gave MAE 16.78 years (R2 -4.33, r 0.259, bias -16.69 years), worse than guessing the external mean age (MAE 6.21).

v3 tries the fixes the papers point to: (1) train on more than one cohort (106 + 880 = 986 people, wider age range, two ancestries/studies); (2) harmonise the cohorts so lab/study differences do not look like age; (3) test with leave-one-cohort-out validation, the gold-standard test Peters et al. (2015) used, in both directions; (4) compare Elastic Net, Lasso, KNN, SVR, Random Forest, XGBoost and an ensemble, and report which one generalises best, not only which one fits best; (5) check calibration and PCA, so we can see whether cohorts separate more than ages do.

## Cohorts used

- Cohort A: GEO GSE58137, whole blood, GPL10558, n=106, age 18.2-62.5, mean 42.98.
- Cohort B: GEO GSE33828 (Rotterdam Study III), whole blood, GPL10558, n=880, age 46.5-89.4, mean 59.80. One sample with age -9 (missing-value code) was excluded, as in external validation.
- Common genes present in both cohorts and used for every all-gene model: 12265.
- No third cohort was used. No other whole-blood cohort with per-sample age was verified in this run, so none was invented or added. Two cohorts is the honest scope of v3; Peters et al. (2015) used 14,983 people from many cohorts, which is why their mean absolute difference was 7.8 years.
- Note: Rotterdam was one of the Peters et al. discovery cohorts, so the published 9-gene panel is not fully independent of cohort B. The all-gene models here are trained only on the stated training cohort(s).

## Harmonisation - what it does and its limit

Method: per-cohort gene z-scoring. Inside each cohort separately, every gene is centred to mean 0 and scaled to SD 1. Age labels are not used, so there is no label leakage. Plain English: each study is measured with its own ruler, so a gene that is simply measured higher in one lab no longer looks like an age effect. This matters here because the two matrices were supplied with different per-gene centring (see external validation report).

Important finding about this harmonisation: centring every gene inside each cohort also removes the cohort-mean expression differences, so a harmonised LOCO model's predictions are centred near the TRAINING mean age (bias about -16.8 years train-A-test-B and +16.8 years in reverse). It can improve ranking (r) while making absolute MAE worse. That is a real scientific result, not a bug: per-cohort centring throws away the mean-age signal between cohorts. Raw LOCO and harmonised LOCO must therefore be read together - MAE for absolute age, r for ranking.

Limit, stated plainly: z-scoring uses the mean and SD of a whole cohort, so it is a cohort-level (transductive) step. It cannot be applied to one new patient on a website without a reference cohort to define the ruler. Raw (no harmonisation) results are reported beside harmonised results so the size of this effect is visible and not hidden.

## Headline answer - did LOCO/external MAE improve vs 16.78?

- Train GSE58137 -> test GSE33828, Elastic Net, harmonised: MAE 16.83 years, R2 -4.21, r 0.285, bias -16.82 years (v2 frozen external: MAE 16.78, R2 -4.33, r 0.259, bias -16.69).
- Same direction, Elastic Net, raw (no harmonisation): MAE 14.83 years, R2 -3.35, r 0.262, bias -14.71 years.
- Reverse direction, train GSE33828 (n=880) -> test GSE58137 (n=106), Elastic Net, harmonised: MAE 16.95 years, R2 -1.59, r 0.453, bias 16.82 years. Training on 880 people and testing on 106 is the fairer test of whether more training data helps.
- Pooled CV (both cohorts in train and test, harmonised), Elastic Net: MAE 6.66 +/- 0.47 years, R2 0.13, r 0.372. Pooled CV is EASIER than LOCO because both cohorts appear in training; it must never be quoted as external performance.
- Pooled CV, raw, Elastic Net: MAE 5.84 years, R2 0.44, r 0.688.

Read the full table below before quoting any single number. MAE = average error in years (lower is better); MedAE = median error; RMSE penalises big errors more; R2 = 1 is perfect, 0 is guessing the mean, negative is worse than guessing the mean; r = correlation of predicted with real age; bias = mean predicted minus real age (negative = guesses too young).

## Full results

| Validation | Harmonisation | Model | MAE | MedAE | RMSE | R2 | r | Bias | n test |
|---|---|---|---|---|---|---|---|---|---|
| LOCO train GSE58137 (n=106) -> test GSE33828 (n=880) | harmonised (per-cohort gene z-score) | Elastic Net (all common genes) | 16.83 | 15.82 | 18.56 | -4.21 | 0.285 | -16.82 | 880 |
| LOCO train GSE58137 (n=106) -> test GSE33828 (n=880) | harmonised (per-cohort gene z-score) | Lasso (all common genes) | 16.83 | 16.01 | 18.71 | -4.29 | 0.285 | -16.82 | 880 |
| LOCO train GSE58137 (n=106) -> test GSE33828 (n=880) | harmonised (per-cohort gene z-score) | Random Forest (top-500 genes, in-training selection) | 16.89 | 15.49 | 18.64 | -4.25 | 0.261 | -16.88 | 880 |
| LOCO train GSE58137 (n=106) -> test GSE33828 (n=880) | harmonised (per-cohort gene z-score) | XGBoost (top-500 genes, in-training selection) | 16.68 | 15.69 | 18.52 | -4.18 | 0.271 | -16.65 | 880 |
| LOCO train GSE58137 (n=106) -> test GSE33828 (n=880) | harmonised (per-cohort gene z-score) | KNN (PCA-50) | 17.90 | 16.91 | 19.78 | -4.91 | 0.112 | -17.90 | 880 |
| LOCO train GSE58137 (n=106) -> test GSE33828 (n=880) | harmonised (per-cohort gene z-score) | SVR (PCA-50) | 16.49 | 15.34 | 18.33 | -4.08 | 0.193 | -16.48 | 880 |
| LOCO train GSE58137 (n=106) -> test GSE33828 (n=880) | harmonised (per-cohort gene z-score) | Ensemble (Elastic Net + XGBoost mean) | 16.75 | 15.65 | 18.46 | -4.15 | 0.307 | -16.74 | 880 |
| LOCO train GSE58137 (n=106) -> test GSE33828 (n=880) | harmonised (per-cohort gene z-score) | Baseline (predict train mean age) | 16.82 | 15.92 | 18.68 | -4.28 | 0.000 | -16.82 | 880 |
| LOCO train GSE33828 (n=880) -> test GSE58137 (n=106) | harmonised (per-cohort gene z-score) | Elastic Net (all common genes) | 16.95 | 14.86 | 20.35 | -1.59 | 0.453 | 16.82 | 106 |
| LOCO train GSE33828 (n=880) -> test GSE58137 (n=106) | harmonised (per-cohort gene z-score) | Lasso (all common genes) | 16.94 | 14.81 | 20.30 | -1.58 | 0.461 | 16.82 | 106 |
| LOCO train GSE33828 (n=880) -> test GSE58137 (n=106) | harmonised (per-cohort gene z-score) | Random Forest (top-500 genes, in-training selection) | 17.23 | 14.59 | 21.05 | -1.77 | 0.249 | 17.11 | 106 |
| LOCO train GSE33828 (n=880) -> test GSE58137 (n=106) | harmonised (per-cohort gene z-score) | XGBoost (top-500 genes, in-training selection) | 16.97 | 14.34 | 20.65 | -1.67 | 0.313 | 16.80 | 106 |
| LOCO train GSE33828 (n=880) -> test GSE58137 (n=106) | harmonised (per-cohort gene z-score) | KNN (PCA-50) | 18.14 | 15.83 | 21.99 | -2.03 | 0.078 | 17.96 | 106 |
| LOCO train GSE33828 (n=880) -> test GSE58137 (n=106) | harmonised (per-cohort gene z-score) | SVR (PCA-50) | 16.60 | 13.57 | 20.36 | -1.59 | 0.273 | 16.32 | 106 |
| LOCO train GSE33828 (n=880) -> test GSE58137 (n=106) | harmonised (per-cohort gene z-score) | Ensemble (Elastic Net + XGBoost mean) | 16.95 | 14.28 | 20.47 | -1.62 | 0.403 | 16.81 | 106 |
| LOCO train GSE33828 (n=880) -> test GSE58137 (n=106) | harmonised (per-cohort gene z-score) | Baseline (predict train mean age) | 16.97 | 13.00 | 21.04 | -1.77 | 0.000 | 16.82 | 106 |
| LOCO train GSE58137 (n=106) -> test GSE33828 (n=880) | raw (no harmonisation) | Elastic Net (all common genes) | 14.83 | 13.71 | 16.96 | -3.35 | 0.262 | -14.71 | 880 |
| LOCO train GSE58137 (n=106) -> test GSE33828 (n=880) | raw (no harmonisation) | Lasso (all common genes) | 12.63 | 11.41 | 15.21 | -2.50 | 0.242 | -12.15 | 880 |
| LOCO train GSE58137 (n=106) -> test GSE33828 (n=880) | raw (no harmonisation) | Random Forest (top-500 genes, in-training selection) | 16.61 | 15.48 | 18.38 | -4.10 | 0.263 | -16.61 | 880 |
| LOCO train GSE58137 (n=106) -> test GSE33828 (n=880) | raw (no harmonisation) | XGBoost (top-500 genes, in-training selection) | 14.73 | 13.71 | 16.66 | -3.19 | 0.313 | -14.69 | 880 |
| LOCO train GSE58137 (n=106) -> test GSE33828 (n=880) | raw (no harmonisation) | KNN (PCA-50) | 14.67 | 13.42 | 17.16 | -3.45 | -0.008 | -14.61 | 880 |
| LOCO train GSE58137 (n=106) -> test GSE33828 (n=880) | raw (no harmonisation) | SVR (PCA-50) | 12.67 | 11.75 | 14.98 | -2.39 | 0.151 | -12.64 | 880 |
| LOCO train GSE58137 (n=106) -> test GSE33828 (n=880) | raw (no harmonisation) | Ensemble (Elastic Net + XGBoost mean) | 14.76 | 13.51 | 16.66 | -3.20 | 0.320 | -14.70 | 880 |
| LOCO train GSE58137 (n=106) -> test GSE33828 (n=880) | raw (no harmonisation) | Baseline (predict train mean age) | 16.82 | 15.92 | 18.68 | -4.28 | 0.000 | -16.82 | 880 |
| LOCO train GSE33828 (n=880) -> test GSE58137 (n=106) | raw (no harmonisation) | Elastic Net (all common genes) | 15.78 | 12.58 | 19.43 | -1.36 | 0.482 | 15.60 | 106 |
| LOCO train GSE33828 (n=880) -> test GSE58137 (n=106) | raw (no harmonisation) | Lasso (all common genes) | 15.64 | 12.29 | 19.27 | -1.32 | 0.490 | 15.45 | 106 |
| LOCO train GSE33828 (n=880) -> test GSE58137 (n=106) | raw (no harmonisation) | Random Forest (top-500 genes, in-training selection) | 16.52 | 13.43 | 20.42 | -1.61 | 0.268 | 16.32 | 106 |
| LOCO train GSE33828 (n=880) -> test GSE58137 (n=106) | raw (no harmonisation) | XGBoost (top-500 genes, in-training selection) | 16.59 | 13.77 | 20.37 | -1.60 | 0.330 | 16.43 | 106 |
| LOCO train GSE33828 (n=880) -> test GSE58137 (n=106) | raw (no harmonisation) | KNN (PCA-50) | 18.24 | 14.62 | 22.12 | -2.06 | 0.017 | 18.03 | 106 |
| LOCO train GSE33828 (n=880) -> test GSE58137 (n=106) | raw (no harmonisation) | SVR (PCA-50) | 15.27 | 11.79 | 19.25 | -1.32 | 0.337 | 14.94 | 106 |
| LOCO train GSE33828 (n=880) -> test GSE58137 (n=106) | raw (no harmonisation) | Ensemble (Elastic Net + XGBoost mean) | 16.18 | 13.12 | 19.88 | -1.47 | 0.433 | 16.01 | 106 |
| LOCO train GSE33828 (n=880) -> test GSE58137 (n=106) | raw (no harmonisation) | Baseline (predict train mean age) | 16.97 | 13.00 | 21.04 | -1.77 | 0.000 | 16.82 | 106 |
| Pooled CV 5-fold x2 (both cohorts in train and test) | harmonised (per-cohort gene z-score) | Elastic Net (all common genes) | 6.66 | 4.51 | 9.44 | 0.13 | 0.372 | -0.02 | 197 |
| Pooled CV 5-fold x2 (both cohorts in train and test) | harmonised (per-cohort gene z-score) | Lasso (all common genes) | 6.65 | 4.63 | 9.40 | 0.14 | 0.390 | -0.03 | 197 |
| Pooled CV 5-fold x2 (both cohorts in train and test) | harmonised (per-cohort gene z-score) | Random Forest (top-500 genes, in-training selection) | 6.58 | 4.58 | 9.34 | 0.15 | 0.402 | 0.03 | 197 |
| Pooled CV 5-fold x2 (both cohorts in train and test) | harmonised (per-cohort gene z-score) | XGBoost (top-500 genes, in-training selection) | 6.47 | 4.48 | 9.08 | 0.19 | 0.448 | -0.03 | 197 |
| Pooled CV 5-fold x2 (both cohorts in train and test) | harmonised (per-cohort gene z-score) | KNN (PCA-50) | 6.66 | 4.86 | 9.03 | 0.20 | 0.475 | 1.01 | 197 |
| Pooled CV 5-fold x2 (both cohorts in train and test) | harmonised (per-cohort gene z-score) | SVR (PCA-50) | 6.21 | 4.73 | 8.44 | 0.30 | 0.583 | 1.47 | 197 |
| Pooled CV 5-fold x2 (both cohorts in train and test) | harmonised (per-cohort gene z-score) | Ensemble (Elastic Net + XGBoost mean) | 6.46 | 4.38 | 9.17 | 0.18 | 0.438 | -0.02 | 197 |
| Pooled CV 5-fold x2 (both cohorts in train and test) | harmonised (per-cohort gene z-score) | Baseline (predict train mean age) | 7.21 | 4.79 | 10.16 | -0.01 | -0.000 | -0.00 | 197 |
| Pooled CV 5-fold x2 (both cohorts in train and test) | raw (no harmonisation) | Elastic Net (all common genes) | 5.84 | 4.68 | 7.52 | 0.44 | 0.688 | -0.11 | 197 |
| Pooled CV 5-fold x2 (both cohorts in train and test) | raw (no harmonisation) | Lasso (all common genes) | 5.97 | 4.83 | 7.65 | 0.42 | 0.671 | -0.09 | 197 |
| Pooled CV 5-fold x2 (both cohorts in train and test) | raw (no harmonisation) | Baseline (predict train mean age) | 7.21 | 4.79 | 10.16 | -0.01 | -0.000 | -0.00 | 197 |

Pooled CV rows are means over 10 held-out folds (5-fold x 2 repeats). Pooled-raw was run for Elastic Net, Lasso and baseline only (harmonisation comparison); pooled-harmonised and both LOCO directions ran all models. per-fold SDs are in results_age_prediction_v3.csv. LOCO rows are single held-out-cohort tests, so they have no fold SD.

## Models and features - exactly what each model used

- Elastic Net and Lasso: all common genes. Alpha (and l1_ratio for Elastic Net) chosen by inner 3-fold CV on the training data only. Random Forest and XGBoost: top 500 genes by |correlation with age| selected inside the training data only (never using test data), because all-gene tree models on 12,265 genes timed out in this environment; Random Forest 200 trees, min_samples_leaf=2, max_features=50; XGBoost 200 trees, max_depth=3, learning_rate=0.05. Ensemble = simple mean of Elastic Net (all genes) and XGBoost (top-500) predictions.
- KNN and SVR: first 50 principal components only, PCA fitted on training data only, k / C chosen by inner 3-fold CV. Reason: KNN/SVR use distances; on 12k genes with n<=986 distances are dominated by noise (curse of dimensionality), so PCA-50 is the honest, computable version. Their scores are therefore not directly comparable feature-for-feature with all-gene models, and that is stated here rather than hidden.
- No gene selection used test data. No deep learning: n=986 pooled is still far below the thousands the deep-learning papers used.

## PCA - do age or cohort separate?

- harmonised (per-cohort gene z-score): PC1 explains 10.1% of variance, PC2 5.8%. Correlation with age: PC1 r -0.095, PC2 r -0.047. Cohort separation (|mean difference| / pooled SD): PC1 0.00, PC2 0.00. A separation near 0 means cohorts overlap on that PC; large values mean study/lab differences dominate that PC.
- raw (no harmonisation): PC1 explains 10.7% of variance, PC2 5.9%. Correlation with age: PC1 r 0.096, PC2 r -0.216. Cohort separation (|mean difference| / pooled SD): PC1 1.48, PC2 1.29. A separation near 0 means cohorts overlap on that PC; large values mean study/lab differences dominate that PC.
- Files: pca_coordinates_v3.csv and pca_plot_v3.png (harmonised, coloured by age and by cohort). PCA is unsupervised - it never sees age - so any age pattern in the plot is real structure, not fitting.

## Calibration - honest label

Calibration below was fitted ON the LOCO test predictions themselves (bias correction and linear slope/intercept use test labels). It shows how much of the error is a constant shift, but it is NOT leak-free performance and must never be quoted as the model's external MAE. A real calibration would need a separate calibration cohort.

| Validation | Harmonisation | MAE before | Bias before | MAE after bias correction (test-fitted) | MAE after linear calibration (test-fitted) |
|---|---|---|---|---|---|
| LOCO train GSE58137 (n=106) -> test GSE33828 (n=880) | harmonised (per-cohort gene z-score) | 16.83 | -16.82 | 6.11 | 6.02 |
| LOCO train GSE33828 (n=880) -> test GSE58137 (n=106) | harmonised (per-cohort gene z-score) | 16.95 | 16.82 | 9.91 | 9.65 |
| LOCO train GSE58137 (n=106) -> test GSE33828 (n=880) | raw (no harmonisation) | 14.83 | -14.71 | 6.65 | 6.05 |
| LOCO train GSE33828 (n=880) -> test GSE58137 (n=106) | raw (no harmonisation) | 15.78 | 15.60 | 10.06 | 9.51 |

## Explainability - final pooled Elastic Net (harmonised)

Trained on all 986 people: alpha=1.16591, l1_ratio=0.5, non-zero coefficients 147 of 12265 genes. Exact linear SHAP values (coefficient x centred scaled expression) are in gene_importance_v3.csv; stability is the top-20 frequency across the 10 pooled harmonised CV folds.

Top 20 genes by mean |SHAP|: CD248, LRRN3, VAMP5, AGPAT4, FBLN2, FCGBP, CD8B, TSHZ2, TMEM41B, CEP41, ECHDC3, UTY, CR2, FASN, RAB34, SCD, AUTS2, LRRC26, SQLE, ABLIM1.

| Gene | Coefficient | Mean |SHAP| | Spearman rho pooled | rho GSE58137 | rho GSE33828 | Direction | Panel? | Top-20 in folds /10 |
|---|---|---|---|---|---|---|---|---|
| CD248 | -0.6925 | 0.5467 | -0.282 | -0.407 | -0.303 | decreases with age | yes | 10 |
| LRRN3 | -0.5049 | 0.3973 | -0.275 | -0.335 | -0.298 | decreases with age | yes | 10 |
| VAMP5 | 0.4948 | 0.3820 | 0.291 | 0.146 | 0.344 | increases with age | yes | 10 |
| AGPAT4 | 0.3839 | 0.3116 | 0.090 | 0.315 | 0.090 | increases with age | no | 10 |
| FBLN2 | -0.3684 | 0.2819 | -0.193 | -0.317 | -0.217 | decreases with age | no | 10 |
| FCGBP | -0.3252 | 0.2584 | -0.224 | -0.324 | -0.245 | decreases with age | no | 7 |
| CD8B | -0.3134 | 0.2227 | -0.136 | -0.448 | -0.136 | decreases with age | no | 10 |
| TSHZ2 | 0.2686 | 0.2174 | 0.053 | 0.206 | 0.045 | increases with age | no | 8 |
| TMEM41B | -0.2535 | 0.2030 | -0.249 | -0.259 | -0.283 | decreases with age | no | 6 |
| CEP41 | -0.2388 | 0.1877 | -0.173 | -0.362 | -0.181 | decreases with age | no | 6 |
| ECHDC3 | 0.2369 | 0.1830 | 0.111 | 0.229 | 0.110 | increases with age | no | 5 |
| UTY | -0.2281 | 0.1797 | -0.067 | -0.099 | -0.071 | decreases with age | no | 6 |
| CR2 | -0.2287 | 0.1792 | -0.139 | -0.191 | -0.153 | decreases with age | no | 4 |
| FASN | -0.2122 | 0.1711 | -0.186 | -0.069 | -0.221 | decreases with age | no | 3 |
| RAB34 | 0.2118 | 0.1669 | 0.127 | 0.275 | 0.142 | increases with age | no | 6 |
| SCD | -0.2007 | 0.1584 | -0.170 | -0.209 | -0.185 | decreases with age | no | 4 |
| AUTS2 | -0.1918 | 0.1507 | -0.199 | 0.001 | -0.232 | decreases with age | no | 4 |
| LRRC26 | -0.1787 | 0.1408 | -0.126 | -0.221 | -0.137 | decreases with age | no | 4 |
| SQLE | -0.1757 | 0.1394 | -0.154 | -0.209 | -0.167 | decreases with age | no | 3 |
| ABLIM1 | -0.1618 | 0.1253 | -0.209 | -0.372 | -0.219 | decreases with age | no | 1 |

A gene whose rho has opposite signs in the two cohorts is a warning sign: its age relationship does not replicate, which is the generalisation problem at single-gene level. Check both rho columns before claiming any gene is an age gene.

## Honest interpretation - read this before quoting pooled or harmonised numbers

- Best LOCO absolute-age result train-A-test-B was raw Lasso: MAE 12.63 years,
  R2 -2.50, r 0.242, bias -12.15. That is better than the v2 frozen external
  MAE 16.78, but still far worse than guessing the Rotterdam mean age
  (MAE 6.21). Raw Elastic Net was MAE 14.83, r 0.262. Harmonised Elastic Net
  was MAE 16.83 but r 0.285: ranking improved slightly, absolute age did not,
  for the centring reason explained above.
- Reverse LOCO train-B-test-A: best MAE was raw SVR 15.27 years; raw Lasso
  r 0.490 and raw Elastic Net r 0.482 show the age ranking transfers better
  when training on 880 people, but absolute predictions are still shifted by
  about +15 to +17 years because the test cohort is much younger on average.
  More training data helped ranking, it did not solve cohort shift.
- Pooled CV harmonised: SVR (PCA-50) was best, MAE 6.21, R2 0.30, r 0.583;
  Elastic Net MAE 6.66, R2 0.13, r 0.372; baseline MAE 7.21. This shows the
  pooled multi-cohort model learns within-cohort age variation, but pooled CV
  is not external validation.
- Pooled CV raw Elastic Net (MAE 5.84, R2 0.44, r 0.688) looks much better
  than pooled harmonised, but that is flattering: in pooled raw data the model
  can identify which cohort a sample came from from raw expression levels,
  and cohort identity carries the cohort mean age (43 vs 60). That shortcut
  will not work on a genuinely new cohort, as LOCO proves. Do not quote
  pooled-raw as the headline.
- PCA: raw PC1/PC2 cohort separation was 1.48 / 1.29 pooled SDs, i.e. cohorts
  separate strongly before harmonisation. Harmonised cohort separation is
  about 0 by construction (per-cohort centring forces each cohort mean to 0),
  so that zero is not a discovery. Harmonised PC1 explained 10.1% and PC2
  5.8% of variance; PC1 correlation with age was only r -0.095, so the
  biggest expression variation is not age.
- Calibration: test-fitted bias correction would bring harmonised LOCO
  Elastic Net to MAE 6.11 (A->B) and 9.91 (B->A), but those numbers used test
  labels and are not leak-free performance.
- Bottom line: v3 did not solve generalisation for absolute age. It did
  show, with proper LOCO testing, exactly why: cohort mean shift dominates
  MAE, per-cohort centring removes that mean signal, and ranking (r up to
  0.49 reverse LOCO) transfers only partly. That honest, paper-style finding
  plus a pooled model (MAE about 6.2-6.7 in pooled CV) is the high-quality
  result to present, not a claimed external MAE near 6.

## Website-ready summary

website_summary_v3.csv contains model, validation type, MAE, R2, r, bias and n for harmonised models, ready for a later Age Prediction website section. The validation type must be shown on the website beside every number, so pooled CV is never presented as external performance. gene_search_ai_importance_v3.csv (top 100 genes with coefficient, SHAP, age direction, per-cohort rho) can power a gene-search AI-importance display: user enters a gene, site shows protein/compound lookup plus this AI importance. Genes not in that file must show 'not in top AI genes', never an invented score.

## What still does not work - limitations

- Only two cohorts, and they are unbalanced (106 vs 880) with different age ranges (18-62 vs 46-89) and ancestries. LOCO train-A-test-B still extrapolates to ages the model never saw.
- Harmonisation is cohort-level and transductive (see limit above); it is not a single-patient website predictor.
- No sex, blood-cell composition, smoking or batch covariates were adjusted for, unlike Peters et al. (2015). Cell-mix differences may still drive part of the signal.
- Pooled CV mixes both cohorts in training, so it flatters generalisation; LOCO is the honest external-style number.
- Calibration numbers are test-fitted and labelled as such.
- This is research prioritisation only. It is not a clinical age test, not a biological-age claim, and no MAE near 3 years is claimed - that is methylation-clock territory with thousands of samples (Horvath 2013 median error 3.6 years, n=7,844).

## How to explain this to the teacher (plain English)

Sir, the papers show age clocks fail on new cohorts, and we reproduced that: 9.76 years inside our data, 16.78 years on 880 new people. In v3 we tried to solve it the way the papers suggest: train on two cohorts together (986 people), harmonise study differences, and test with leave-one-cohort-out in both directions, comparing Elastic Net, Lasso, KNN, SVR, Random Forest, XGBoost and an ensemble. The table shows honestly which direction improved and which did not, and PCA/calibration show why. The website can then show these results with their validation type, plus gene search with AI importance, so the project is both AI and web.

## Files

- train_age_model_v3.py (this run, runnable), results_age_prediction_v3.md/.csv, website_summary_v3.csv, gene_importance_v3.csv, gene_search_ai_importance_v3.csv, pca_coordinates_v3.csv, pca_plot_v3.png, calibration_v3.csv, requirements_age_model_v3.txt, run_meta_v3.json.
- Nothing was deployed, the live website was not edited, and nothing was pushed to GitHub. v1, v2 and external_validation files were not overwritten.
