# Human Aging AI

Aging Gene and Compound Prioritization Platform

## What is this project?

This project finds genes that change with age in human blood, maps them to proteins, and prioritizes compounds that may act on those proteins — with lifespan / healthspan evidence where it exists.

It is research prioritization only. It does **not** claim that any compound reverses aging, is safe, or is clinically effective.

## Main objective — anti-aging, not genes alone

1. **Aging genes** — from human blood data, find genes that go up or down with age.
2. **Proteins** — map each gene to its protein (RefSeq / UniProt).
3. **Compounds** — find compounds that act on that protein, with proof (PMID, DOI, or ChEMBL assay ID).
4. **Prioritization** — rank compounds by evidence type first, then by lifespan / healthspan evidence, then by potency.
5. **Website** — show Gene → Protein → Compound on the website, with the source link and its limitation, and with its review status.

## Gene analysis — summary

- Dataset: GEO series GSE58137, GPL10558, human blood
- 21,394 probes × 106 samples, ages 18–62, age mean 42.98, SD 12.70
- 100 unique candidate genes
- 2 statistically significant after adjustment, 98 exploratory
- 54 increase with age, 46 decrease with age
- Rank 1: COL9A2 (rho 0.4896, adj p 0.00215)
- Rank 2: CD8B (rho -0.4360, adj p 0.03196)
- Rank 3: FGFRL1 (rho 0.4180, adj p 0.05893, exploratory)

Full details are in the project summary PDF (2026-12-04).

## Compound work — status at 2026-12-04

- Scope: 100 genes, minus 5 genes already on the website (G3BP1, EZH2, JAK1, TDP1, PTPN22) = **95 genes**
- V3 (2026-12-04): all 95 genes searched individually, no gene skipped
  - **41 genes have a compound, 54 have no evidence** in the checked sources
  - 119 compound rows, all `pending`
  - 81 verified from source, 38 source-claim unverified
  - 85 named rows were inserted into the local database, 34 unnamed ChEMBL-ID rows were skipped until a real name is resolved — no name was invented

Sources used: DrugAge, PubMed, ChEMBL and BindingDB for target / assay / activity, PubChem for chemical identity only, KEGG for pathway / context.

Evidence categories, in ranking order:
Direct binding > Functional inhibition / activation > Screening / chemical proteomics > Computational prediction > Indirect association > Uncertain / manual review

Do not upgrade a category. Docking is computational only. Pathway or expression change is indirect only, not direct binding.

Examples of aging evidence found:
- IFRD1 / Oridonin — yeast +48.9% / mice +21.6% lifespan
- PPM1A / Sanguinarine — C. elegans +25% lifespan
- PTPRC / Oleanolic acid — DrugAge lifespan, C. elegans
- DRD3 / Haloperidol — PubMed lifespan

## Review status — what the website shows

- **Approved** — manually approved, with matching approved research evidence
- **Scientific evidence — under review** — compound found with a source (PMID / DOI / ChEMBL), verified from source, still pending manual approval
- **Uncertain — needs manual review** — compound found, but the source claim is unverified, still pending manual approval
- **No compound research is currently available** — no compound with evidence was found for that gene in the checked sources

New records are always `pending`. Nothing is auto-approved.

The website evidence score (max 60) measures completeness of the evidence metadata only — source 15, notes 15, relationship 10, evidence type 20. It does **not** measure scientific quality, efficacy, safety, or anti-aging benefit.

## Website — what you see

### Dashboard
- 5 statistics cards: total genes, significant, exploratory, increasing with age, decreasing with age
- 2 charts side by side:
  - Gene Correlation Distribution — histogram of Spearman correlation across 100 genes
  - Top 10 Genes by Age Association — horizontal bars, green = increasing with age, red = decreasing
- Gene Ranking table with search, filter by increasing / decreasing, and sort by correlation or p-value. Click a gene to open its details.

### Gene details page
- Aging analysis: correlation, adjusted p-value, and a note that association does not prove causation
- Protein Information: Original RefSeq accession, UniProt accession (link opens the UniProt website page), protein name
  - Sequence length and Relationship are shown only when they are present in the database. If they are missing, the line is hidden instead of showing "Not available".
  - 146 of 203 proteins have a sequence length and relationship; 57 do not, including IFRD1.
- Prioritized Compounds: compound name, relationship, evidence type, review status badge, evidence notes, PubMed / DOI links where available, and the disclaimer: "Relationships under review are preliminary research records. They do not establish validated protein targets, clinical effectiveness, or anti-aging benefits."

## Project structure

```
Human_Aging_AI/
├── analysis/          # Gene analysis, compound evidence files (Step 3 / Step 4)
├── backend/           # FastAPI backend, SQLite database
│   ├── backend/       # main.py, prioritization.py, gene_compound_manager.py, compound_routes.py, ...
│   └── database/      # aging_platform.db (local only, not pushed to GitHub)
├── frontend/          # Node.js / Express frontend
│   ├── server.js      # Serves public/, proxies /api/* to the backend
│   └── public/        # index.html, script.js, style.css
├── legacy_mongodb/    # Legacy data, not used by the website — do not delete without a backup
└── README.md          # This file
```

## How to run locally

You need Python and Node.js installed.

### 1. Backend — FastAPI, port 8000

```powershell
cd J:\Human_Aging_AI\backend
py -m uvicorn backend.main:app --reload
```

Backend API: http://127.0.0.1:8000
API docs: http://127.0.0.1:8000/docs

### 2. Frontend — Express, port 5000

Open a second terminal:

```powershell
cd J:\Human_Aging_AI\frontend
node server.js
```

Website: http://localhost:5000

The frontend proxies `/api/*` to the backend at `http://127.0.0.1:8000` (or the `API_URL` environment variable).

## How to add new compounds (safe, pending-only)

1. Back up the database first:
   ```powershell
   copy backend\database\aging_platform.db backend\database\aging_platform.db.bak
   ```
2. Prepare a CSV with one row per gene-compound link, all `review_status=pending`, with gene, compound name, evidence category, PMID / DOI / source URL, limitations, and proof level. Never invent a PMID, DOI, or compound name.
3. Run the import script in dry-run mode first, check the counts, then run it with `--force`. The script is duplicate-safe, transactional, inserts only as pending, never updates an existing row, and never creates a gene.
4. Restart the backend and frontend, and check the gene on the website.

## Files not on GitHub

Some files are on your computer only, and are hidden from GitHub with `.gitignore`:
- `original_command.txt` — internal note
- `backend/database/*.db` and `*.bak` — local database and backups
- `frontend/node_modules/` — installed packages, not your code
- `.env` — secrets

`.gitignore` only stops future pushes. If a file is already on GitHub, untrack it once with `git rm --cached <file>`, then commit and push.

## Team

- Person 1: Aging dataset → AI model → important / candidate genes
- Person 2: Gene → Protein / Target → Compounds → Compound prioritization
- Person 3: Website, connecting the real outputs from Person 1 and Person 2

Final integration: Person 1 output → Person 2 → Person 3 website.

## Known limits

- Exhaustive Step 4 ChEMBL extraction (7,536 records) was not fully parsed in V3.
- Per-gene DrugAge scan was not done as a full structured scan (the local DrugAge file has no gene column).
- 26 protein sequence / isoform checks remain.
- 57 proteins in the database have no sequence length / relationship recorded — the website hides those two lines when they are missing.
- 34 unnamed ChEMBL rows cannot be inserted until a real compound name is resolved.
- Step 5 website upload remains not ready until mapping and evidence review are complete.
- GitHub Pages cannot run this website — the FastAPI backend needs to run locally. Preview at http://localhost:5000 only.
