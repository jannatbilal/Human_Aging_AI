# Step 1 Results — Human_Aging_AI Age-Prediction Model

Date: 2026-12-09. All numbers below are real, from the actual GEO download and
the actual training run. Nothing here is invented or estimated.

## 1. Data downloaded

| File | Source URL | Size |
|---|---|---|
| `data/GSE58137-GPL10558_series_matrix.txt.gz` | https://ftp.ncbi.nlm.nih.gov/geo/series/GSE58nnn/GSE58137/matrix/GSE58137-GPL10558_series_matrix.txt.gz | 13,728,335 bytes (~13.1 MB) |
| `data/GPL10558.annot.gz` | https://ftp.ncbi.nlm.nih.gov/geo/platforms/GPL10nnn/GPL10558/annot/GPL10558.annot.gz | 7,290,886 bytes (~7.0 MB) |

Download date: 2026-12-09.

Note: the plain URL `GSE58137_series_matrix.txt.gz` does **not** exist — NCBI
returns a 404 for it. The real file name includes the platform:
`GSE58137-GPL10558_series_matrix.txt.gz`. (GSE58137 also has a second
platform, GPL6947, with a separate 31 MB matrix file. We used GPL10558 only,
because that is the platform in the project summary.)

GSE58137 = "Transcriptional landscape of aging in humans", human blood,
expression profiling by array, public since 15 Jun 2014. The values are
already quantile-normalised and log2-transformed by the data owners.

## 2. Verified numbers — do they match the project summary?

| Check | Project summary said | Actually found | Match? |
|---|---|---|---|
| Samples (GPL10558) | 106 | **106** | ✅ Yes |
| Probes in matrix | 21,394 | **21,394** | ✅ Yes |
| Age mean | 42.978 | **42.978** | ✅ Yes |
| Age SD | 12.704 | **12.704** | ✅ Yes |
| Age range | — | **18.18 – 62.50 years** | (new info) |

All four summary numbers match exactly. Ages come from the
`age:` field in each sample's characteristics in the series matrix.

Cross-check: a local file `data/sample_info.csv` (106 samples, already present
in this folder — not created by this step) has ages identical to the GEO
download, max difference 0.0. The local file and the GEO download agree.

## 3. The 100-gene matrix

Deliverable: `expression_age_matrix.csv` — 106 rows (one per sample) × 84
columns (`sample_id`, `age`, + 82 gene expression columns). No missing values.

- Candidate genes = 95 genes from `gap_audit_95_genes.csv` + the 5
  website-only genes G3BP1, EZH2, JAK1, TDP1, PTPN22. **No new gene was added.
  FOXO3 is NOT in the list and does NOT appear in any file.**
- Probe rule: when a gene has several probes, the **highest-variance probe**
  across the 106 samples was used. The chosen probe for every gene is in
  `data/gene_coverage_report.csv`; the full probe→gene map is in
  `data/probe_gene_map.csv`.
- **82 of 100 genes found. 18 genes have NO probe in this matrix** and are
  missing from `expression_age_matrix.csv`:
  C3orf34, C6orf59, ERBB2IP, FAM39DP, FAM39E, GABBR1, HCG2P7, LOC196549,
  LOC344405, LOC388969, LOC391157, LOC441087, LOC647389, LOC650761,
  LOC652184, LOC730996, PCNXL3, TSGA14.
  Most are old `LOC*` / pseudogene identifiers with no probe on this array.
  GABBR1 and TSGA14 do have probes in the annotation, but those probes were
  filtered out of the 21,394-probe matrix, so there is no expression value
  for them here.
- 3 genes were recovered only through their current official symbol (same
  gene, renamed by HGNC — not a new gene): FAM38A → PIEZO1 (ILMN_1752249),
  GIYD1 → SLX4IP (ILMN_1715625), MGC52000 → C12orf71 (ILMN_1844083).
  This is recorded in `data/gene_coverage_report.csv`.
- Full matrix saved too: `data/full_expression_matrix.csv`
  (21,394 probes × 106 samples) for later steps that want all probes.

## 4. Model results (real run, 2026-12-09)

Script: `train_age_model.py`. Split: 80/20 train/test, random_state=42
(84 train / 22 test). Features: the 82 genes. Target: age in years.

### One 80/20 split (random_state=42), test set

| Model | MAE (years) | R² | Pearson corr |
|---|---|---|---|
| MeanAgeBaseline (always predicts 43.0) | 9.85 | -0.000 | n/a (correlation is undefined for a constant prediction) |
| **ElasticNet** | **7.32** | **0.462** | **0.722** |
| RandomForest | 8.00 | 0.329 | 0.580 |
| XGBoost | 8.15 | 0.276 | 0.554 |

ElasticNet is the best of the three on this split and beats the baseline by
about 2.5 years of MAE. All three models beat the baseline.

### ElasticNet stability — 5 different 80/20 splits (seeds 0–4)

| Split seed | MAE | R² | corr |
|---|---|---|---|
| 0 | 6.45 | 0.276 | 0.653 |
| 1 | 7.58 | 0.367 | 0.672 |
| 2 | 8.14 | 0.459 | 0.692 |
| 3 | 9.59 | 0.072 | 0.571 |
| 4 | 7.82 | 0.446 | 0.733 |
| **Mean ± SD** | **7.92 ± 1.13** | **0.324 ± 0.159** | **0.664 ± 0.060** |

Reading: the result is real but not stable — MAE swings from 6.5 to 9.6 years
depending on which 22 samples end up in the test set. That is expected with
only 106 samples. Do not quote a single split's numbers as "the" result;
the mean ± SD across splits is the honest summary.

### Warnings

- None in the final run. (An earlier run showed a scipy
  `ConstantInputWarning` for the baseline's correlation; the script now
  reports it as "n/a" instead, because correlation of a constant is
  undefined, not zero.)

### Reproducibility

The script was run 3 times; the metrics are identical every time
(same split, same random_state). The only change between runs was the
baseline correlation display (`nan` → `n/a`).

## 5. What is NOT done yet (next steps)

- SHAP explainability — clearly marked TODO in `train_age_model.py`.
- Repeated-run gene importance (which genes stay important across splits).
- Pathway enrichment of the top genes.
- The 18 missing genes: nothing to do unless a different dataset or
  platform is used — they simply have no probe in this matrix.
- Hyperparameter tuning (ElasticNet alpha / l1_ratio were left at 0.1 / 0.5).

## 6. Files created by this step

In `~/workspace/Human_Aging_AI/age_prediction/`:
- `expression_age_matrix.csv` — the Step 2 deliverable (106 × 84).
- `train_age_model.py` — training script (ElasticNet, RandomForest, XGBoost, baseline, 5-split stability).
- `parse_gse58137.py` — parser that built the matrix from the GEO download.
- `STEP1_RESULTS.md` — this file.
- `README_STEP1.md` — plain-English guide for the user.
- `venv/` — Python virtual environment (pandas, numpy, scikit-learn 1.9.1, xgboost 3.4.1, scipy).
- `data/GSE58137-GPL10558_series_matrix.txt.gz` — raw GEO download.
- `data/GPL10558.annot.gz` — raw platform annotation download.
- `data/full_expression_matrix.csv` — all 21,394 probes × 106 samples.
- `data/probe_gene_map.csv` — 16,602 matrix probes with a gene symbol.
- `data/gene_coverage_report.csv` — per-gene probe status for all 100 genes.

Note: six other files already present in `data/` (`sample_info.csv`,
`candidate_gene_shortlist.csv`, `genes_for_compound_analysis.csv`,
`unique_candidate_genes.csv`, `ranked_candidate_genes.csv`,
`full_gene_age_ranking.csv`) were **not** created by this step. They are the
project's earlier Spearman gene–age ranking analysis (top genes COL9A2,
CD8B, FGFRL1 — matching the project summary) and were left untouched.
