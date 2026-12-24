# Protein sequence features (AAC / DPC / k-mer) — Human_Aging_AI step 3

**Plain-English summary for Jannat to explain to sir:** We took the proteins for the
100 candidate genes already on the website, downloaded their amino-acid sequences
from UniProt (with accession and link for every protein), turned each sequence into
numbers using AAC, DPC and k-mer feature engineering, and asked: *can protein
composition alone predict whether a gene increases or decreases with age?*
Answer: **partly — better than guessing, but far from perfect.** Best models reached
ROC-AUC about 0.69–0.70 and accuracy about 0.62–0.64 in repeated cross-validation,
against a majority-guess baseline accuracy of 0.528. That is a useful, honest
signal for research prioritization, not proof of aging mechanism and not a clinical test.

This is step 3 of the finishing plan: (1) v3 age model done, (2) Age Prediction +
Related Work website sections live, **(3) protein AAC/DPC — this report**,
(4) compound RDKit AI next, (5) final combined prioritization score, then one
README update for the whole finished project.

Research prioritization only. Nothing here claims a compound reverses aging or is
clinically effective. Compounds remain pending / under review.

## 1. What AAC, DPC and k-mer mean (with examples)

A protein sequence is a string of amino-acid letters, for example the start of
COL9A2 (UniProt Q14055, 689 amino acids): `MAAATASPRSLLVLLQVVVLALAQIRGPPGER...`
AI models cannot use letters directly, so feature engineering converts letters to numbers.

- **AAC — Amino Acid Composition (20 numbers).** Frequency of each of the 20 amino
  acids. Example: COL9A2 is 29.5% glycine (G) and 20.0% proline (P) — typical for a
  collagen. AAC loses order: `AG` and `GA` look the same to AAC.
- **DPC — Dipeptide Composition (400 numbers).** Frequency of each adjacent pair.
  Example: COL9A2 top dipeptides are PG 11.6%, GP 8.1%, PP 3.5%. DPC keeps a little
  local order.
- **k-mer (here: reduced-alphabet 3-mer, 125 numbers).** A full 3-mer alphabet would
  be 20×20×20 = 8,000 features — too many for only 89 proteins. So amino acids were
  grouped into 5 classes: hydrophobic/aromatic (A,V,I,L,M,F,W,Y), polar (S,T,N,Q,C),
  positive (K,R,H), negative (D,E), special (G,P). Then every 3-class word
  (5×5×5 = 125) was counted. This is the same idea as word-frequency / n-gram models
  in NLP, applied to a biological language.
- **Physicochemical summaries (10 numbers).** Length, approximate molecular weight
  (sum of average residue masses + water), GRAVY hydrophobicity (mean Kyte–Doolittle
  value; positive = more hydrophobic), aromatic / positive / negative / hydrophobic
  fractions, approximate isoelectric point pI (simple pKa bisection, documented in
  the script), standard-amino-acid count and non-standard count.

Feature sets used: **AAC+phys = 30 features** and
**AAC+DPC+KMER3+phys = 555 features**.

### PSSM — why it was not computed
A Position-Specific Scoring Matrix needs an evolutionary profile: searching each
protein against a large sequence database (BLAST / PSI-BLAST style) to learn which
positions are conserved. That is heavy compute, needs a database download, and
cannot be faked from a single sequence. No PSSM values were invented. PSSM is
explained here as future work for a few top proteins, exactly as planned.

## 2. Sequences: source, coverage, missing proteins

Source: UniProt REST (`https://rest.uniprot.org/uniprotkb/search`), human
(organism 9606), exact gene-name match required. Reviewed (Swiss-Prot) entries were
preferred; a candidate was ranked higher if its UniProt RefSeq cross-references
contained the project's RefSeq protein accession. Every row in
`protein_sequences.csv` keeps the UniProt accession, protein name, sequence,
length, mapping status, source query URL and entry URL
(`https://www.uniprot.org/uniprotkb/<accession>/entry`).

- Candidate genes (website list, no new genes, FOXO3 not included): **100**
- With a verified UniProt sequence: **89** (47 increasing with age, 42 decreasing)
- Missing — no exact UniProt sequence found, left blank, not invented: **11**
  - LOC650761, LOC196549, LOC344405, LOC647389, LOC441087, LOC652184,
    LOC730996, LOC391157, MGC52000, HCG2P7, LOC388969
  - These are mostly LOC / hypothetical / pseudogene-style symbols, so missing
    protein sequence is expected, not a coding error.
- All 89 sequences are from reviewed UniProt entries.
- Primary gene name exact match: 80. Synonym exact match (renamed gene): 9 —
  FAM39DP→WASH3P (C4AMC7), FAM38A→PIEZO1 (Q92508), PCNXL3→PCNX3 (Q9H6A9),
  C3orf34→CEP19 (Q96LK0), TSGA14→CEP41 (Q9BYV8), ERBB2IP→ERBIN (Q96RT1),
  FAM39E→WASHC1 (A8K0Z3), C6orf59→AGPAT4-IT1 (Q9H0P7), GIYD1→SLX1A (Q9BQ83).
  Caution: WASH3P and AGPAT4-IT1 are pseudogene / lncRNA-style primaries; those two
  mappings need manual review before any website claim. A sensitivity check
  excluding all 9 synonym mappings is in `classifier_sensitivity_primary_only.csv`.
- RefSeq cross-reference check: 57 proteins have the project's RefSeq accession in
  their UniProt cross-references, 29 do not, and 3 had no project RefSeq accession
  (FAM39DP, MEIS3P1, C6orf59). Important limitation: the sequence used is the
  **canonical UniProt sequence**, which is not guaranteed to be the exact RefSeq
  isoform from the original probe annotation. Example: CD8B project accession in
  `genes_for_compound_analysis.csv` is NP_742097.1, while UniProt P10966
  cross-references include NP_004922.1 and other isoforms, not NP_742097.1.
  Do not claim exact isoform identity.

## 3. Exploratory analysis: increasing vs decreasing with age

Mann–Whitney U test per AAC/DPC feature (47 increasing vs 42 decreasing),
Benjamini–Hochberg FDR across 420 features. Full table:
`eda_aac_dpc_by_direction.csv`.

Only **3 of 420 features survive FDR q < 0.05**, and all three are asparagine (N)
related — proteins of genes that **decrease** with age are richer in asparagine:

| Feature | Median increasing | Median decreasing | Rank-biserial effect | p | FDR q |
|---|---:|---:|---:|---:|---:|
| AAC_N (asparagine frequency) | 0.0269 | 0.0414 | -0.49 | 6.8e-05 | 0.022 |
| DPC_NI | 0.0000 | 0.0030 | -0.47 | 1.0e-04 | 0.022 |
| DPC_NA | 0.0000 | 0.0024 | -0.44 | 2.6e-04 | 0.036 |

Negative effect = higher in decreasing-with-age genes. Next features (DPC_KN,
DPC_PN, q ≈ 0.069) do not survive FDR and must not be claimed. 72 features had
uncorrected p < 0.05, which is expected by chance/multiple testing at this scale —
that is why FDR correction matters. With n=89 this is an exploratory association,
not proof that asparagine causes aging direction; protein family composition
(e.g. leucine-rich / collagen / membrane proteins) can confound it.

Other AAC differences were weaker and not FDR-significant: decreasing genes tended
to have more D and I; increasing genes tended to have more R, P, L and A
(uncorrected p 0.017–0.081, q ≥ 0.25). Report them only as trends.

### Significant vs exploratory genes — descriptive only
Only 2 genes are statistically significant, so no group test is meaningful.
Descriptively (`significant_genes_descriptive.csv`):
- COL9A2 (increases, 689 aa, GRAVY -0.745, pI approx 9.55): G 29.5%, P 20.0% — collagen-like.
- CD8B (decreases, 210 aa, GRAVY -0.006, pI approx 10.41): L 13.8%, R/S/V 7.6% each.

## 4. Classifier: predict age-association direction from protein features

Label: increases with age (1, n=47) vs decreases with age (0, n=42), from the
original GSE58137 candidate-gene analysis. Validation: repeated stratified
5-fold cross-validation × 10 repeats (50 held-out folds, random_state=42).
Scaling is inside each training fold (pipeline), so no test leakage.
Majority baseline (always guess "increases"): accuracy **0.528**, balanced accuracy 0.50, AUC 0.50.

| Feature set | Model | Accuracy | Balanced acc. | ROC-AUC | F1 |
|---|---|---:|---:|---:|---:|
| AAC+phys (30) | Logistic Regression | 0.598 ± 0.091 | 0.597 | 0.613 | 0.622 |
| AAC+phys (30) | Random Forest | **0.640 ± 0.089** | **0.638** | 0.695 | 0.667 |
| AAC+phys (30) | SVM RBF | 0.616 ± 0.084 | 0.610 | 0.687 | 0.665 |
| AAC+phys (30) | KNN k=5 | 0.604 ± 0.105 | 0.601 | 0.650 | 0.637 |
| AAC+DPC+KMER3+phys (555) | Logistic Regression | 0.615 ± 0.107 | 0.613 | 0.654 | 0.635 |
| AAC+DPC+KMER3+phys (555) | Random Forest | 0.624 ± 0.094 | 0.618 | 0.690 | 0.663 |
| AAC+DPC+KMER3+phys (555) | SVM RBF | 0.634 ± 0.089 | 0.625 | **0.698** | 0.687 |
| AAC+DPC+KMER3+phys (555) | KNN k=5 | 0.612 ± 0.097 | 0.597 | 0.674 | 0.704 |

Full results with SDs: `classifier_results_direction.csv`.

**Honest reading:** protein composition carries a real but modest signal about
age direction (AUC ~0.69–0.70 for the best models, accuracy ~0.62–0.64 vs 0.528
baseline). Adding 525 DPC/k-mer features did **not** clearly beat AAC+phys
(Random Forest AAC+phys accuracy 0.640 is the highest; SVM full-feature AUC 0.698
is only slightly above AAC+phys Random Forest 0.695), which is expected when
features (555) greatly outnumber proteins (89). Do not quote training accuracy;
only these cross-validated numbers.

**Sensitivity check:** excluding all 9 synonym-mapped proteins (n=80, 40 vs 40),
Logistic Regression AUC was 0.598 (AAC+phys) / 0.612 (full) and Random Forest AUC
0.630 / 0.631, accuracy 0.57–0.60 (`classifier_sensitivity_primary_only.csv`).
So part of the headline AUC depends on the synonym subset and/or the smaller
sample; the primary-only signal is weaker. Quote both, not only the higher number.

A high-importance classifier was not trained: only 9 candidate genes appear in the
v3 top-100 SHAP list (ABLIM1, CD248, CD8B, COL9A2, FCGBP, LGALS1, LRRN3, P2RX7,
RCN2), too few positive examples for an honest classifier. Their protein features
are in the website table for descriptive use.

Example out-of-fold predictions (AAC+phys Logistic Regression, fixed a priori for
the website table because it is low-dimensional and interpretable — note it is not
the best model): COL9A2 prob. increasing 0.735 (correct), LRRN3 0.192 (correct,
decreasing), BAG1 0.798 (correct), but CD8B 0.932, CD248 0.925 and FCGBP 0.926
are confidently wrong. Those errors are part of the honest result: composition
alone does not determine age direction.

## 5. Website-ready table

`website_gene_protein_features.csv` has one row per candidate gene (100 rows):
gene, age association, correlation, adjusted p-value, RefSeq project accession,
UniProt accession + entry URL, protein name, mapping status, sequence length,
approx MW, GRAVY, approx pI, top-5 AAC residues, top-5 dipeptides, and the
out-of-fold classifier probability/prediction. Missing proteins are blank with
the note "No verified UniProt sequence; left blank, not invented".
This file is ready for the later gene-search / final prioritization step; the live
website was not changed in this step.

## 6. How this fits the pipeline

Gene expression (age model v1–v3: honest MAE 9.76 inside, 16.78 external,
best leave-one-cohort-out 12.63, pooled 6.21 not external; top SHAP
CD248/LRRN3/VAMP5) → **protein sequence features (this step: AAC/DPC/k-mer,
direction AUC ~0.70)** → compound chemical AI (next: RDKit fingerprints/descriptors)
→ final combined prioritization score with explainable reasons on the website.
Each layer adds a different kind of evidence; none alone proves anti-aging effect.

## 7. Limitations

- n=89 proteins, 555 features in the full set: overfitting risk, wide fold SDs (~0.09–0.12).
- Labels come from one cohort's candidate-gene directions (98/100 exploratory);
  label noise limits any classifier.
- Canonical UniProt sequence may differ from the exact RefSeq isoform (see §2).
- 9 synonym mappings, including pseudogene/lncRNA primaries, need manual review.
- AAC/DPC/k-mer ignore 3D structure, domains, post-translational modifications,
  expression level and cell type. PSSM/structure features are future work.
- Association is not causation; asparagine enrichment is exploratory.

## 8. Files and how to rerun

- `train_protein_features.py` — runnable, UTF-8, Windows-safe
  (`py train_protein_features.py`, or `--offline` to reuse the sequence cache)
- `requirements_protein_features.txt`
- `protein_sequences.csv` — 100 genes, accessions, sequences, source/entry URLs
- `uniprot_sequences_cache.json` — cached UniProt responses for offline rerun
- `protein_features_matrix.csv` — 89 × 555 feature matrix
- `eda_aac_dpc_by_direction.csv` — 420-feature EDA with FDR
- `classifier_results_direction.csv`, `classifier_sensitivity_primary_only.csv`
- `significant_genes_descriptive.csv`
- `website_gene_protein_features.csv` — website-ready per-gene table
- `run_summary.json`, `run.log`

## One-line conclusion for sir

"Sir, we converted each candidate protein sequence into AAC, DPC and reduced
k-mer numbers from verified UniProt sequences for 89 of 100 genes; protein
composition predicts age-association direction with cross-validated AUC about
0.70 versus 0.50 guessing, asparagine-rich proteins were enriched among
decreasing-with-age genes after FDR correction, and we report the 11 missing
proteins and isoform limits honestly instead of inventing sequences."
