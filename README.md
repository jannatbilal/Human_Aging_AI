
# Human Aging AI

## An explainable machine learning framework for predicting age from gene expression and prioritizing aging-related compounds

**Live website:** https://anti-aging-gene-research.netlify.app/

Aging genes → proteins → prioritized anti-aging compounds, with proof.
Research prioritization only — not a claim that a compound reverses aging, is
safe, or is clinically effective. Not a clinical age test.

## Who this is for

Researchers and scientists studying aging. There are thousands of genes and
compounds, and checking all of them manually takes a lot of time. This
platform uses AI to narrow them down to a smaller list of promising
candidates worth investigating first. It does not directly create an
anti-aging drug; it helps researchers decide what to investigate first.

## What the software does

1. **Find important aging-related genes** from blood gene-expression data.
2. **Find possible targets** — genes/proteins worth studying, with SHAP explainability and protein sequence features.
3. **Find possible compounds** that interact with those targets, with source proof (PMID, DOI, ChEMBL assay ID).
4. **Prioritize them** with one transparent combined score and an explainable reason per record.

## Gene analysis

- GEO GSE58137, GPL10558, human whole blood; 21,394 probes × 106 samples
- Ages 18.2–62.5, mean age 42.98; 100 candidate genes
- 2 statistically significant after adjustment, 98 exploratory
- 54 increase with age, 46 decrease with age
- Rank 1 COL9A2 (rho 0.4896, adj p 0.00215); rank 2 CD8B (rho -0.4360, adj p 0.03196)

## Age-prediction AI model

Datasets: GSE58137 n=106 and GSE33828 Rotterdam n=880, both whole blood
GPL10558; combined v3 n=986, 12,265 common genes. Models compared: Elastic
Net and Lasso (main), Random Forest, XGBoost, KNN, SVR and an ensemble, with
SHAP, PCA, harmonisation and leave-one-cohort-out validation. No deep
learning at this sample size.

| Test                                           | Model                       |  MAE (years) |         R² |             r |
| ---------------------------------------------- | --------------------------- | -----------: | ----------: | ------------: |
| Inside GSE58137, v2 leak-free CV, n=106        | Elastic Net                 | 9.76 ± 1.55 |       0.119 |         0.434 |
| External: train 106, test 880 Rotterdam        | Elastic Net                 |        16.78 |       -4.33 |         0.259 |
| Leave-one-cohort-out v3: train 106 → test 880 | Lasso (best this direction) |        12.63 |       -2.50 |         0.242 |
| Pooled CV v3, both cohorts in train/test       | SVR / Elastic Net           |  6.21 / 6.66 | 0.30 / 0.13 | 0.583 / 0.372 |

Pooled CV is easier and is **not** external performance. Candidate-gene
MAE 8.02 is leakage-flagged. Top pooled SHAP genes: CD248, LRRN3, VAMP5.

## Related Work

Horvath (2013) DOI 10.1186/gb-2013-14-10-r115; Hannum et al. (2013)
10.1016/j.molcel.2012.10.016; Peters et al. (2015) 10.1038/ncomms9570;
Fleischer et al. (2018) 10.1186/s13059-018-1599-6; Holzscheck et al. (2021)
10.1038/s41514-021-00068-5; Dørum et al. (2024) 10.1016/j.fsigen.2023.102976;
Duran & Tsurumi (2025) 10.1007/s10522-025-10216-z; Urban et al. (2023)
10.18632/aging.204788. Main lesson: age clocks often fail on new cohorts, so
honest external testing matters more than a flattering internal score.

## Protein sequence features (AAC / DPC / k-mer)

Verified reviewed UniProt sequences for **89/100** candidate genes (11
missing, left blank). Features: AAC 20, DPC 400, reduced-alphabet 3-mer 125,
physicochemical 10 (555 total). Only 3/420 AAC/DPC features survived FDR,
all asparagine-related and higher in decreasing-with-age genes. Predicting
age-association direction from protein features: best ROC-AUC about **0.70**,
accuracy about 0.62–0.64 vs 0.528 majority baseline. PSSM was not computed
or faked; it needs evolutionary BLAST profiles and is future work.

## Compound chemical AI (RDKit QSAR)

85 named gene–compound rows; **57/85** had verified SMILES (19 not small
molecules, 9 unverified/ambiguous, left blank). Morgan fingerprints
(1,024 bits) + 18 RDKit descriptors were trained on 774 DrugAge compounds
labelled by median lifespan change > +5% in model organisms. Best model,
Random Forest on fingerprints: accuracy 0.603, ROC-AUC **0.624** random
split and **0.561** scaffold split vs 0.50 guessing. A high AI chemical
score means chemical similarity to model-organism lifespan-extending
compounds — not human efficacy or safety.

## Compound evidence

95 genes searched individually; 41 genes had at least one compound record
and 54 had no evidence in checked sources. Evidence order: Direct binding >
Functional > Screening > Computational > Indirect. Every record needs a
verifiable source or the field stays blank; identifiers are never invented.
All compound records remain pending / under review.

## Final combined prioritization score

`Total /100 = Gene importance 20 + Evidence strength 35 + Lifespan/aging evidence 20 + AI chemical score 10 + Proof completeness 10 + Protein features 5`

Evidence dominates AI chemistry: Direct binding (35) vs Computational
prediction (10) is a 25-point gap, larger than the whole AI component, so a
computational-only compound cannot outrank direct-binding proof on chemistry
alone. 85 named rows were scored with an explainable reason each.

Top records include IFRD1/Oridonin (82.38/100),
DRD3/haloperidol, PPM1A/sanguinarine and PTPRC/oleanolic acid — all pending,
with model-organism lifespan evidence and important safety/selectivity
questions outside this score. KCMF1/Plantainoside D has a high AI chemical
score (0.779) but computational-only evidence, so it ranks
83rd at 42.16/100, below every
direct-binding record. Full ranking and per-gene summary are in the
`final_prioritization/` outputs.

## Website

Sections: Gene Ranking dashboard and search, Final Prioritization top-20,
Age Prediction, Related Work, Limitations. Clicking a gene shows protein
information, AAC/DPC summary, backend compound records, compound AI scores
and the final priority score where data exist. Frontend is static on
Netlify with `/api/*` proxied to a FastAPI backend on PythonAnywhere;
final-prioritization data are embedded statically, so no backend change was
needed for step 5.

## How to run locally

Backend (leave running):

```powershell
cd J:\Human_Aging_AI\backend
py -m uvicorn main:app --reload
```

Frontend (second PowerShell window):

```powershell
cd J:\Human_Aging_AI\frontend
node server.js
```

Open http://localhost:5000

## Project structure

```
Human_Aging_AI/
├── analysis/              # Gene analysis and compound evidence
├── age_prediction/        # Age models v1, v2, v3/
├── protein_features/      # AAC/DPC/k-mer features and classifier
├── compound_ai/           # RDKit fingerprints/descriptors, QSAR scores
├── final_prioritization/  # Combined score ranking, website files, reports
├── backend/               # FastAPI backend, SQLite database
├── frontend/              # Node frontend; public/ = index.html, script.js, style.css
├── legacy_mongodb/        # Legacy; do not delete without checking use
├── netlify.toml
└── README.md
```

## Limitations — what this does not prove

- Small, unbalanced age data (106 vs 880); absolute age does not generalise
  yet (best leave-one-cohort-out MAE 12.63, worse than guessing the other
  cohort mean). More cohorts, covariate adjustment (sex, cell composition,
  smoking, batch) and a separate calibration cohort are future work.
- Pooled age results must never be quoted as external performance.
- Protein and compound AI signals are modest (ROC-AUC about 0.70 and
  0.624/0.561); missing sequences/SMILES are left blank, not invented.
- Final-score weights are transparent but chosen by us; safety, toxicity,
  dose and selectivity are not scored.
- Compounds are pending research prioritization, not approved treatments,
  clinical proof, or evidence that aging can be reversed.

## Future work

PSSM/evolutionary protein profiles for top proteins; more age cohorts with
covariate adjustment and independent calibration; manual review of pending
compound records, renamed protein mappings and unnamed ChEMBL rows; safety/
toxicity filtering before any laboratory follow-up.
