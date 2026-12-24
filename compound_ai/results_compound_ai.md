# Step 4 — Compound chemical AI (RDKit fingerprints / descriptors, QSAR prioritization)

Research prioritization only. This does **not** prove that any compound reverses
aging, is safe, or works in humans. Every candidate compound remains
pending / under review, exactly as in the V3 compound file.

## Simple words first

- **SMILES** is a text code for a chemical structure, like a sentence describing
  which atoms connect to which. Example: ethanol is `CCO`.
- A **molecular fingerprint** turns that structure into 1,024 yes/no numbers:
  "does this molecule contain this small chemical piece?" It is like k-mer
  counting for protein sequences, but for chemicals.
- **Descriptors** are simple chemical measurements as numbers: molecular weight,
  LogP (fat- vs water-solubility), TPSA, hydrogen-bond donors/acceptors,
  rotatable bonds, rings, fraction CSP3, QED (drug-likeness), Lipinski violations.
- **QSAR** (Quantitative Structure–Activity Relationship) means: learn from
  compounds whose activity is already known, then predict a score for new
  compounds from their structure alone.
- **Tanimoto similarity** (0–1) says how similar two fingerprints are.
  1.0 = identical fingerprint, 0 = nothing in common.

## What was done

1. Started from the existing V3 compound file: 173 rows,
   85 named-compound rows (84 unique names),
   54 genes with no compound evidence. No file was overwritten.
2. Verified structures, never invented: ChEMBL ID in the source row first,
   then PubChem CID, then CAS, then PubChem name accepted only on an exact
   Title/synonym match. Result: **57 of 85
   named rows have a verified SMILES**; 19 are
   antibodies/proteins/peptides/ADCs/combinations (not small molecules, left
   blank on purpose); 9 could not be verified unambiguously
   (left blank, reason in `compound_smiles_verified.csv`).
3. Training data: DrugAge build 5 (Human Ageing Genomic
   Resources, https://genomics.senescence.info/drugs/dataset.zip), 3423 assay entries aggregated
   to 1038 compounds. Label = median average
   lifespan change across assays **> +5%** (positive) vs ≤ +5% (negative).
   After verified-SMILES lookup and deduplication by standard InChIKey:
   **774 training compounds
   (434 positive / 340 negative)**.
   Deduplication means the same compound cannot be in train and test.
4. RDKit features: Morgan fingerprint radius 2, 1,024 bits + 18
   descriptors. Models: Logistic Regression, Random Forest, SVM, KNN.
   Repeated stratified 5-fold CV ×4, scaling inside folds, plus a
   Murcko-scaffold GroupKFold check (test compounds have different core
   scaffolds from training — a harder, more honest split).

## Model results (DrugAge lifespan-extension label)

Majority-class baseline accuracy: **0.561** (AUC 0.50 by definition).

| Feature set | Model | Accuracy | Balanced acc | ROC-AUC | F1 |
|---|---|---:|---:|---:|---:|
| Morgan fingerprint (1024) | Random Forest | 0.603 | 0.584 | 0.624 | 0.676 |
| descriptors+fingerprint (1042) | Random Forest | 0.599 | 0.577 | 0.620 | 0.681 |
| descriptors+fingerprint (1042) | SVM RBF | 0.593 | 0.559 | 0.609 | 0.699 |
| Morgan fingerprint (1024) | SVM RBF | 0.590 | 0.554 | 0.606 | 0.698 |
| descriptors (18) | Random Forest | 0.576 | 0.559 | 0.592 | 0.649 |
| descriptors+fingerprint (1042) | Logistic Regression | 0.575 | 0.571 | 0.585 | 0.616 |
| descriptors (18) | Logistic Regression | 0.567 | 0.537 | 0.584 | 0.669 |
| Morgan fingerprint (1024) | Logistic Regression | 0.573 | 0.568 | 0.583 | 0.613 |
| descriptors (18) | KNN k=5 | 0.576 | 0.563 | 0.582 | 0.638 |
| descriptors (18) | SVM RBF | 0.571 | 0.528 | 0.560 | 0.696 |
| descriptors+fingerprint (1042) | KNN k=5 | 0.555 | 0.531 | 0.544 | 0.639 |
| Morgan fingerprint (1024) | KNN k=5 | 0.552 | 0.522 | 0.540 | 0.653 |

Best model: **Random Forest on Morgan fingerprint (1024)**,
ROC-AUC 0.624, accuracy 0.603.
Read AUC honestly: 0.50 = guessing, 1.00 = perfect. Chemical structure alone
only partly predicts lifespan extension in model organisms — dose, species,
and biology matter, and none of that is in a fingerprint.

Scaffold-split sensitivity (best feature set, harder test):

| Model | Accuracy | ROC-AUC |
|---|---:|---:|
| Logistic Regression | 0.570 | 0.581 |
| Random Forest | 0.565 | 0.561 |
| SVM RBF | 0.570 | 0.578 |
| KNN k=5 | 0.516 | 0.493 |

If scaffold AUC is much lower than random-split AUC, the model is partly
memorising chemical families. Quote both numbers to your teacher.

## Candidate compound AI scores

The best model, retrained on all DrugAge training compounds, scored
57 candidate rows 0–1. A high score means "chemically similar
to compounds that extended lifespan in worms/flies/yeast/mice" — nothing more.
Compounds already in the DrugAge training set are flagged
(`in_drugage_training_set`), because their score is partly in-sample.
Compounds without a verified SMILES have a blank score; no value was invented.

Top scored candidates (all still **pending**, evidence type unchanged —
Direct > Functional > Screening > Computational > Indirect):

| Gene | Compound | Evidence category | AI chemical score | Nearest positive DrugAge compound (Tanimoto) | Status |
|---|---|---|---:|---|---|
| IFRD1 | Oridonin | Functional inhibition/activation | 0.840 | Oridonin (1.00) | pending |
| PTPRC | OLEANOLIC_ACID | Functional inhibition/activation | 0.819 | Oleanolic acid (1.00) | pending |
| KCMF1 | Plantainoside D | Computational prediction | 0.778 | Echinacoside (0.72) | pending |
| KCMF1 | Rhoifolin | Direct binding | 0.774 | Naringin (0.61) | pending |
| SLC16A10 | 3,5,3'-triiodothyronine (T3) | Functional inhibition/activation | 0.762 | Triiodothyronine (1.00) | pending |
| PDE7A | BRL50481 | Functional inhibition/activation | 0.735 | BRL 50481 (1.00) | pending |
| SRP54 | TAS-103 (Takeda103A; BMS-247615) | Direct binding | 0.711 | Urolithin B (0.25) | pending |
| EIF4G2 | 4-aminobiphenyl (4-ABP) | Computational prediction | 0.699 | Felbinac (0.38) | pending |
| DRD3 | HALOPERIDOL | Direct binding | 0.698 | Haloperidol (1.00) | pending |
| P2RX7 | A-804598 | Direct binding | 0.671 | Chloroquine (0.23) | pending |
| DRD3 | NAXAGOLIDE | Direct binding | 0.667 | (R,R)-cis-Diethyl tetrahydro-2,8-chrysenediol (0.28) | pending |
| MYO3B | K-252a | Functional inhibition/activation | 0.656 | Staurosporine (0.61) | pending |
| ANO9 | FLUNISOLIDE | Functional inhibition/activation | 0.648 | Fluprednisolone (0.64) | pending |
| PPM1A | SMIP-30 | Functional inhibition/activation | 0.645 | Naproxen (0.28) | pending |
| PHGDH | BI-4924 | Functional inhibition/activation | 0.628 | Chloramphenicol (0.23) | pending |

Examples with known aging evidence in V3:

- **Oridonin** (IFRD1): CID 5321010, InChIKey SDHTXBWLVGWJFT-XKCURVIJSA-N, MolWt 364.4, LogP 0.38, TPSA 107.2, Lipinski violations 0, AI score 0.840. Aging evidence in V3: PubMed lifespan/healthspan (not DrugAge): oridonin prolonged yeast replicative lifespan up to 48.9% and extended average lifespan of naturally aged mice by 21.6% and of doxorubicin-induced premature-aging mice by 53.8% with improved healthspan, via AKT signalling — An et al. Front Pharmacol 2022, DOI 10.3389/fphar.2022.888247; PMID not verified in checked sources, left blank. This is a lifespan effect of the compound, not proof that IFRD1 modulation causes it; research prioritization only, no anti-aging efficacy claim.
- **Sanguinarine** (PPM1A): CID 5154, InChIKey INVGWHRKADIJHF-UHFFFAOYSA-N, MolWt 332.3, LogP 3.43, TPSA 40.8, Lipinski violations 0, AI score 0.623. Aging evidence in V3: PubMed lifespan/healthspan: sanguinarine 0.2 mM increased mean C. elegans lifespan by 25% (0.1 mM +16%, 0.4 mM +9%) and extended healthspan via ROS/PMK-1/SKN-1 — Liu et al. iScience 2022, PMID 35243236, DOI 10.1016/j.isci.2022.103874. Mechanism of the lifespan effect is not shown to be via PPM1A; sanguinarine is non-selective; research prioritization only, no anti-aging efficacy claim.

## Limitations — say these to your teacher

- DrugAge labels come from model organisms (mostly *C. elegans*, *Drosophila*,
  yeast, mice), at varied doses. A high AI score is not human evidence.
- Median lifespan change > +5% is a simplification: a compound can extend
  lifespan in one species/dose and shorten it in another.
- Only 57 of 85 named candidate rows are
  verified small molecules; antibodies/proteins/peptides cannot be scored this way.
- Name-based structure lookup can miss salts/isomers; exact-match rules were
  used and ambiguous compounds were left blank rather than guessed.
- The AI score must be combined with gene importance and evidence strength in
  step 5. A high chemical score with weak (computational/indirect) evidence
  must not outrank a compound with direct-binding proof.

## Files

- `train_compound_ai.py` — this pipeline (UTF-8, Windows-safe, cached API calls)
- `compound_smiles_verified.csv` — every named candidate row, verified SMILES/CID/InChIKey or blank + reason
- `drugage_training_compounds.csv` — DrugAge training compounds with label and structure source
- `compound_features_descriptors.csv` — RDKit descriptors for scored candidates
- `model_results.csv`, `scaffold_split_results.csv` — CV results
- `website_compound_ai_scores.csv` — website-ready scores for step 5 final prioritization
- `descriptor_eda.csv`, `run_summary.json`, `requirements_compound_ai.txt`

Cite DrugAge: Barardo et al. (2017), *Aging Cell* 16:594–597.
Structure sources: PubChem PUG REST and ChEMBL API, URL per compound in the CSVs.
