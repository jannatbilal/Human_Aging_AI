# Human Aging AI

An explainable research platform that ranks aging-associated genes and
prioritizes compounds based on protein features, chemical similarity, and
verifiable evidence.

**Live website:** https://anti-aging-gene-research.netlify.app/

> **Research use only.** This project does not demonstrate that a compound
> reverses aging, is safe, or is clinically effective. It does not provide a
> validated biological age test or medical advice.

## Overview

The platform combines several analyses:

1. Identifies aging-associated genes from human whole-blood gene-expression data.
2. Estimates gene importance and provides SHAP-based explanations.
3. Adds UniProt protein sequence features.
4. Scores compounds with RDKit molecular fingerprints and descriptors.
5. Combines gene importance, evidence strength, aging/lifespan evidence,
   chemical similarity, proof completeness, and protein features into a
   transparent ranking.

The static website can show embedded project data without a database. The
FastAPI backend provides live searches, evidence review, imports, authentication,
and database-backed results.

## Key results

### Gene expression

- GEO: GSE58137, GPL10558, whole blood
- 106 samples, ages 18.2–62.5 years
- 21,394 probes; 100 candidate genes
- 54 genes increase with age and 46 decrease with age
- 2 genes remain statistically significant after multiple-testing adjustment;
  the remaining 98 are exploratory
- Rank 1: COL9A2, Spearman rho 0.4896, adjusted p 0.00215
- Rank 2: CD8B, Spearman rho -0.4360, adjusted p 0.03196

### Age-prediction models

The analysis compares Elastic Net, Lasso, Random Forest, XGBoost, KNN, SVR,
and an ensemble using GSE58137 (n=106) and GSE33828/Rotterdam (n=880).

| Validation | Best reported result |
| --- | --- |
| Leak-free cross-validation within GSE58137 | Elastic Net MAE 9.76 ± 1.55 years |
| Train GSE58137, test Rotterdam | Elastic Net MAE 16.78 years |
| Leave-one-cohort-out, v3 | Lasso MAE 12.63 years |
| Pooled cross-validation, v3 | SVR MAE 6.21 years / Elastic Net MAE 6.66 years |

Pooled cross-validation is easier than external validation and must not be
presented as an estimate of performance on a new cohort. The leave-one-cohort-out
result showed weak external generalization and reinforced the need for independent
cohorts and covariate adjustment.

### Protein features

Reviewed UniProt sequences were available for 89 of 100 candidate genes.
The 555 features include:

- 20 amino-acid composition features
- 400 dipeptide composition features
- 125 reduced-alphabet 3-mer features
- 10 physicochemical features

Three of 420 AAC/DPC features remained significant after FDR correction.
These were asparagine-related and higher in genes that decreased with age.
A direction classifier reached approximately 0.70 ROC-AUC; PSSM/evolutionary
profiles were not computed and remain future work.

### Compound chemical AI

Morgan fingerprints and 18 RDKit descriptors were trained on 774 DrugAge
records labelled from median model-organism lifespan change.

- Random Forest accuracy: 0.603
- Random split ROC-AUC: 0.624
- Scaffold split ROC-AUC: 0.561

A high chemical score indicates similarity to compounds associated with
lifespan extension in model-organism data. It does not indicate human efficacy,
toxicity, dose, or safety.

### Evidence and final ranking

Evidence is ranked from direct binding through functional and screening evidence
to computational and indirect evidence. Source identifiers are included where
available and missing evidence is left blank rather than fabricated.

The combined score is:

```text
Total /100 =
  gene importance           20 +
  evidence strength         35 +
  lifespan/aging evidence   20 +
  AI chemical score         10 +
  proof completeness        10 +
  protein features           5
```

Evidence strength dominates the AI component. For example, direct binding can
contribute 35 points while a computational prediction contributes 10, preventing
chemistry alone from overriding direct experimental evidence. Every named record
is marked pending/review and has an explainable reason for its score.

## Technology

- **Frontend:** HTML, CSS, JavaScript, Express static server
- **Backend:** Python, FastAPI, Pydantic
- **Database:** PostgreSQL/Supabase
- **Machine learning:** scikit-learn, XGBoost, SHAP
- **Chemistry:** RDKit
- **Deployment:** Netlify frontend, hosted FastAPI API

## Project structure

```text
Human_Aging_AI/
├── analysis/                 # Gene analysis and compound-evidence pipeline
├── age_prediction/           # Age models, validation, and result reports
├── protein_features/         # Amino-acid, DPC, k-mer, and protein results
├── compound_ai/              # RDKit descriptors and QSAR training
├── final_prioritization/     # Combined rankings and website data
├── backend/
│   ├── backend/              # FastAPI application modules and routes
│   ├── database/             # SQLite source used for migration
│   ├── Data/                 # Supporting protein/gene datasets
│   ├── schema.sql            # PostgreSQL schema
│   ├── migrate_to_postgres.py
│   └── create_user.py
├── frontend/
│   ├── public/               # Static website
│   └── server.js             # Local static server and API proxy
├── legacy_mongodb/           # Legacy MongoDB seed data
└── netlify.toml
```

## Run locally

### Prerequisites

- Python 3.10+
- Node.js 18+
- A PostgreSQL database, such as Supabase

### 1. Configure PostgreSQL

Create the schema and migrate the source database:

```bash
cd backend
python -m pip install -r requirements.txt
export DATABASE_URL="postgresql://USER:PASSWORD@HOST:5432/postgres"
psql "$DATABASE_URL" -f schema.sql
export SQLITE_PATH="database/aging_platform.db"
python migrate_to_postgres.py
```

PowerShell:

```powershell
cd backend
py -m pip install -r requirements.txt
$env:DATABASE_URL = "postgresql://USER:PASSWORD@HOST:5432/postgres"
$env:SQLITE_PATH = "database\aging_platform.db"
psql "$env:DATABASE_URL" -f schema.sql
py migrate_to_postgres.py
```

Keep `DATABASE_URL` and database passwords out of source files and Git.
See [README-POSTGRES.md](README-POSTGRES.md) for the full setup.

### 2. Start the backend

Run this command from the `backend/` directory:

```bash
python -m uvicorn backend.main:app --reload
```

The API will be available at http://127.0.0.1:8000.
Interactive documentation is available at http://127.0.0.1:8000/docs.

### 3. Start the frontend

In a second terminal:

```bash
cd frontend
npm install
node server.js
```

Open http://localhost:5000. The frontend forwards `/api/*` requests to
`http://127.0.0.1:8000` by default. To use another backend:

```bash
API_URL=https://example-api.example PORT=5000 node server.js
```

## Authentication

The website supports public read-only screens and role-based write access:

- `viewer`: read access
- `reviewer`: submit, approve, and reject evidence
- `admin`: reviewer access plus imports and database operations

Set `AUTH_SECRET`, run `schema.sql`, and create an account:

```bash
cd backend
export AUTH_SECRET="replace-with-a-long-random-secret"
python create_user.py
```

Generate a secret with:

```bash
python -c "import secrets; print(secrets.token_urlsafe(48))"
```

See [README-AUTH.md](README-AUTH.md) for roles and setup details.

## Reproduce the analyses

Machine-learning scripts require their specific generated or downloaded data.
The raw GEO and ChEMBL files are intentionally excluded from Git.

```bash
pip install -r age_prediction/requirements_age_model_v2.txt
python age_prediction/train_age_model_v2.py
```

The remaining training scripts use their generated result files and should be
run from the project root after installing their required scientific packages.
Check each script header and the step-specific README files before running a
pipeline. Raw GEO/ChEMBL inputs are documented in [AUDIT.md](AUDIT.md).

## Deployment

The Netlify configuration publishes `frontend/public` and proxies `/api/*` to
the hosted FastAPI service. Configure the backend API URL in `netlify.toml`.
Do not commit database URLs, passwords, or `AUTH_SECRET` values.

## Limitations

- The age data are small and include strong cohort differences.
- External cohort performance has not established a generalizable age clock.
- Pooled cross-validation is not external validation.
- Protein and compound AI results are modest and are not clinically validated.
- Missing protein sequences and SMILES are left blank rather than inferred.
- Combined-score weights are project decisions, not biological or clinical
  validation.
- Safety, toxicity, dose, metabolism, off-target effects, and clinical
  selectivity are not fully scored.
- Compound records remain pending research candidates, not approved treatments.

## Related work

- Horvath, 2013 — DOI 10.1186/gb-2013-14-10-r115
- Hannum et al., 2013 — DOI 10.1016/j.molcel.2012.10.016
- Peters et al., 2015 — DOI 10.1038/ncomms9570
- Fleischer et al., 2018 — DOI 10.1186/s13059-018-1599-6
- Holzscheck et al., 2021 — DOI 10.1038/s41514-021-00068-5
- Dørum et al., 2024 — DOI 10.1016/j.fsigen.2023.102976
- Duran and Tsurumi, 2025 — DOI 10.1007/s10522-025-10216-z
- Urban et al., 2023 — DOI 10.18632/aging.204788

The main lesson across these studies is that age clocks often fail on new cohorts,
so honest external testing and independent validation matter more than flattering
internal scores.

## Additional documentation

- [START-HERE.md](START-HERE.md): first-time setup and project handoff
- [README-POSTGRES.md](README-POSTGRES.md): PostgreSQL and migration setup
- [README-AUTH.md](README-AUTH.md): authentication and role setup
- [AUDIT.md](AUDIT.md): data provenance and implementation audit
