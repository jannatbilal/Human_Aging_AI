#!/usr/bin/env python3
"""
Age prediction from gene expression — Human_Aging_AI (teacher-requested model).

Predicts chronological age (years) from whole-blood gene expression
(GEO GSE58137, Illumina HumanHT-12 V4.0, GPL10558).

Data
----
- data/GSE58137-GPL10558_series_matrix.txt.gz : 21,394 probes x 106 samples
- data/sample_info.csv                         : sample_id (GSM...), age
- data/GPL10558.annot.gz                      : probe -> gene symbol annotation
- data/genes_for_compound_analysis.csv        : the project's 100 candidate genes
  (downloaded read-only from the GitHub repo, analysis/data/)

Models (repeated 5-fold CV, 5 repeats, same splits for every model,
random_state=42 throughout; scores are held-out folds only, never training):
- Baseline: always predict the training-fold mean age.
- Elastic Net on the 100 candidate genes (tuned by inner 5-fold CV).
- Elastic Net on ALL genes (leak-free comparison).
- Elastic Net on within-fold top-100 genes by |Spearman| (leak-free comparison:
  gene selection is done inside each training fold only).
- Random Forest on the 100 candidate genes.
- XGBoost on the 100 candidate genes.

LEAKAGE NOTE (important, also stated in results_age_prediction.md):
The 100 candidate genes were selected using ALL 106 samples (Spearman
ranking of every probe against age). Any model trained on those 100 genes
therefore uses information from the held-out folds, so its CV scores are
optimistic. The two leak-free Elastic Net variants (all genes, and
within-fold top-100 selection) are the honest comparison; the 100-gene
models are reported for the teacher's requested comparison but flagged.

No deep learning (n=106 is far too small, as the teacher noted).

Outputs (all under this script's directory):
- data/expression_age_table.csv  : samples x genes (+ sample_id, age)
- data/DATA_README.md            : data checks, shapes, age stats
- results_age_prediction.csv    : one row per model, MAE/RMSE/R2/r mean +/- SD
- top_genes_stability.csv       : gene, model, times in top-20, mean importance
- shap_summary.csv              : mean |SHAP| per gene (best linear model)
- enrichment_results.csv        : Enrichr results, if the run succeeds
- results_age_prediction.md     : plain-English summary for the teacher
- requirements_age_model.txt    : packages + versions used

Run from the age_prediction folder with the project venv, e.g.:
    venv/bin/python train_age_model.py
No hard-coded absolute paths outside this folder.
"""

from __future__ import annotations

import gzip
import io
import sys
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import pearsonr, rankdata
from sklearn.dummy import DummyRegressor
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import ElasticNetCV
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import RepeatedKFold
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

warnings.filterwarnings("ignore")

BASE = Path(__file__).resolve().parent
DATA = BASE / "data"
RANDOM_STATE = 42
N_SPLITS, N_REPEATS = 5, 5

MATRIX = DATA / "GSE58137-GPL10558_series_matrix.txt.gz"
ANNOT = DATA / "GPL10558.annot.gz"
SAMPLE_INFO = DATA / "sample_info.csv"
CANDIDATES = DATA / "genes_for_compound_analysis.csv"


# ----------------------------------------------------------------- parsing
def parse_series_matrix(path: Path) -> pd.DataFrame:
    """Read the GEO series matrix: rows = probes, columns = GSM samples."""
    with gzip.open(path, "rt", encoding="utf-8", errors="replace") as fh:
        lines = fh.readlines()
    begin = next(i for i, l in enumerate(lines) if "series_matrix_table_begin" in l)
    end = next(i for i, l in enumerate(lines) if "series_matrix_table_end" in l)
    df = pd.read_csv(io.StringIO("".join(lines[begin + 1 : end])), sep="\t", index_col=0)
    df.columns = [c.strip('"') for c in df.columns]
    df.index = [str(i).strip('"') for i in df.index]
    return df


def parse_annotation(path: Path) -> pd.DataFrame:
    """GPL10558 annotation: probe ID -> gene symbol (first symbol if ' /// ')."""
    with gzip.open(path, "rt", encoding="utf-8", errors="replace") as fh:
        lines = fh.readlines()
    begin = next(i for i, l in enumerate(lines) if l.startswith("!platform_table_begin"))
    df = pd.read_csv(
        io.StringIO("".join(lines[begin + 1 :])),
        sep="\t",
        usecols=["ID", "Gene symbol"],
        dtype=str,
    )
    df = df.rename(columns={"ID": "probe_id", "Gene symbol": "symbol"})
    # Some symbols are "A /// B" with or without spaces — take the first.
    df["symbol"] = df["symbol"].fillna("").str.split(r"\s*///\s*", regex=True).str[0].str.strip()
    return df


def fold_metrics(y_true, y_pred) -> dict:
    y_true = np.asarray(y_true, dtype=float)
    y_pred = np.asarray(y_pred, dtype=float)
    mae = mean_absolute_error(y_true, y_pred)
    rmse = float(np.sqrt(mean_squared_error(y_true, y_pred)))
    r2 = r2_score(y_true, y_pred)
    if np.std(y_pred) == 0:
        r = float("nan")  # constant predictions (baseline): correlation undefined
    else:
        r = float(pearsonr(y_true, y_pred)[0])
    return {"mae": mae, "rmse": rmse, "r2": r2, "r": r}


def spearman_rho_per_gene(Xtr, ytr):
    """|Spearman rho| of every column vs y, without building a p x p matrix.

    scipy.stats.spearmanr on a (n x p) array builds the full p x p
    correlation matrix (~1.3 GB for p=12,646) and OOM-killed the run;
    ranking then correlating each column against y needs only O(n x p).
    """
    Xr = rankdata(Xtr, axis=0)
    yr = rankdata(ytr)
    Xr_c = Xr - Xr.mean(axis=0)
    yr_c = yr - yr.mean()
    denom = np.sqrt((Xr_c ** 2).sum(axis=0) * (yr_c ** 2).sum())
    return (Xr_c.T @ yr_c) / denom


def top20_from_fitted(model, feature_names, kind: str):
    """Top-20 features of a fitted model, by |coefficient| or importance."""
    if kind == "elasticnet":
        vals = np.abs(model[-1].coef_)
    else:
        vals = np.asarray(model.feature_importances_, dtype=float)
    order = np.argsort(vals)[::-1][:20]
    return [(feature_names[i], float(vals[i])) for i in order]


# ----------------------------------------------------------------- main
def main() -> None:
    print("== 1. Parse expression matrix ==", flush=True)
    expr_probes = parse_series_matrix(MATRIX)
    print(f"   matrix: {expr_probes.shape[0]} probes x {expr_probes.shape[1]} samples")
    print(
        "   value range: "
        f"{expr_probes.values.min():.2f} to {expr_probes.values.max():.2f}, "
        f"mean {expr_probes.values.mean():.2f} "
        "(normalised expression values as supplied in the GEO series matrix; "
        "no re-normalisation was applied)"
    )
    print(f"   missing values in matrix: {int(expr_probes.isna().sum().sum())}")

    print("== 2. Sample ages ==", flush=True)
    info = pd.read_csv(SAMPLE_INFO)
    assert list(info.columns) == ["sample_id", "age"], info.columns.tolist()
    assert info["sample_id"].nunique() == len(info) == 106, len(info)
    assert info["age"].isna().sum() == 0
    matrix_ids = set(expr_probes.columns)
    info_ids = set(info["sample_id"])
    print(f"   sample_info: n={len(info)}, mean age {info['age'].mean():.3f}, "
          f"SD {info['age'].std():.3f}, range {info['age'].min():.2f}-{info['age'].max():.2f}")
    print(f"   sample IDs match matrix columns exactly: {matrix_ids == info_ids}")
    if matrix_ids != info_ids:
        print(f"   MISMATCH: only in matrix: {sorted(matrix_ids - info_ids)}")
        print(f"   MISMATCH: only in sample_info: {sorted(info_ids - matrix_ids)}")
        sys.exit(1)
    expr_probes = expr_probes[info["sample_id"].tolist()]
    y = info["age"].to_numpy(dtype=float)

    print("== 3. Probe -> gene mapping (GPL10558) ==", flush=True)
    annot = parse_annotation(ANNOT)
    mapped = annot[annot["symbol"] != ""].copy()
    print(f"   annotation rows: {len(annot)}, with a gene symbol: {len(mapped)}, "
          f"unique symbols in annotation: {mapped['symbol'].nunique()}")
    probe2gene = dict(zip(mapped["probe_id"], mapped["symbol"]))
    expr = expr_probes.copy()
    expr["symbol"] = expr.index.map(probe2gene)
    n_unmapped = int(expr["symbol"].isna().sum())
    expr = expr.dropna(subset=["symbol"])
    print(f"   matrix probes with no gene symbol (dropped): {n_unmapped}")
    print(f"   probes kept: {len(expr)}, unique genes before collapsing: {expr['symbol'].nunique()}")

    # Collapse duplicate probes per gene by MEDIAN (robust to one bad probe).
    gene_expr = expr.groupby("symbol").median(numeric_only=True).T  # samples x genes
    gene_expr.index = info["sample_id"].tolist()
    print(f"   collapsed table (median of probes per gene): "
          f"{gene_expr.shape[0]} samples x {gene_expr.shape[1]} genes")
    print(f"   missing values after collapsing: {int(gene_expr.isna().sum().sum())}")

    table = gene_expr.copy()
    table.insert(0, "sample_id", info["sample_id"].tolist())
    table["age"] = y
    table.to_csv(DATA / "expression_age_table.csv", index=False)
    print(f"   saved {DATA / 'expression_age_table.csv'}")

    (DATA / "DATA_README.md").write_text(
        "# Age-prediction data — README\n\n"
        "Source: GEO GSE58137 (whole blood, Illumina HumanHT-12 V4.0, GPL10558), "
        "series matrix file `GSE58137-GPL10558_series_matrix.txt.gz`, "
        "probe annotation `GPL10558.annot.gz`, ages from `sample_info.csv` "
        "(ages taken from the GEO sample characteristics, cross-checked against "
        "the series matrix header — they agree).\n\n"
        f"- Expression matrix as downloaded: {expr_probes.shape[0]} probes x "
        f"{expr_probes.shape[1]} samples.\n"
        f"- Probes with no gene symbol in GPL10558 annotation, dropped: {n_unmapped}.\n"
        f"- Probes kept: {len(expr)}; unique genes before collapsing: "
        f"{expr['symbol'].nunique()}.\n"
        "- Duplicate probes for the same gene were collapsed by taking the "
        "**median** across probes (robust to a single outlying probe).\n"
        f"- Final modelling table `expression_age_table.csv`: "
        f"{table.shape[0]} samples (rows) x {table.shape[1] - 2} genes (columns) "
        f"+ sample_id + age.\n"
        f"- Missing values in final table: {int(table.isna().sum().sum())}.\n"
        f"- Expression values: normalised values as supplied in the GEO series "
        f"matrix (range {expr_probes.values.min():.2f} to {expr_probes.values.max():.2f}, "
        "mean 0.00); no re-normalisation was applied; models standardise features inside "
        "their pipeline.\n"
        f"- Age (n=106): mean {info['age'].mean():.3f} years, "
        f"SD {info['age'].std():.3f}, median {info['age'].median():.3f}, "
        f"range {info['age'].min():.2f}–{info['age'].max():.2f}.\n"
        "- Sample IDs in `sample_info.csv` match the matrix columns exactly "
        "(same 106 GSM IDs, no mismatch).\n"
        "- Data quirk: some ages are recorded to 0.5-year precision "
        "(e.g. 20.5, 57.5, 62.5) and some to many decimals; ages were used as given.\n",
        encoding="utf-8",
    )

    print("== 4. Candidate genes ==", flush=True)
    cand = pd.read_csv(CANDIDATES)
    cand_genes = [g for g in cand["Symbol"].dropna().unique().tolist()]
    print(f"   candidate list ({CANDIDATES.name}): {len(cand_genes)} unique genes")
    present = [g for g in cand_genes if g in gene_expr.columns]
    missing = [g for g in cand_genes if g not in gene_expr.columns]
    print(f"   of those, present in the expression table: {len(present)}; missing: {missing}")
    X_all = gene_expr.to_numpy(dtype=float)
    all_genes = gene_expr.columns.tolist()
    X_100 = gene_expr[present].to_numpy(dtype=float)

    # ---------------------------------------------------------------- models
    print("== 5. Repeated cross-validation (5-fold x 5 repeats, random_state=42) ==", flush=True)
    cv = RepeatedKFold(n_splits=N_SPLITS, n_repeats=N_REPEATS, random_state=RANDOM_STATE)
    splits = list(cv.split(X_all, y))
    print(f"   {len(splits)} held-out folds; same splits used for every model.")

    def make_en100():
        return Pipeline([
            ("scaler", StandardScaler()),
            ("model", ElasticNetCV(
                l1_ratio=[0.1, 0.5, 0.7, 0.9, 0.95, 0.99, 1.0],
                alphas=np.logspace(-3, 1, 50), cv=5, max_iter=10000,
                random_state=RANDOM_STATE, n_jobs=2)),
        ])

    def make_en_all():
        return Pipeline([
            ("scaler", StandardScaler()),
            ("model", ElasticNetCV(
                l1_ratio=[0.9, 1.0],
                alphas=np.logspace(-2, 0.5, 8), cv=3, max_iter=10000,
                random_state=RANDOM_STATE, n_jobs=2)),
        ])

    def make_rf():
        return RandomForestRegressor(n_estimators=500, min_samples_leaf=2,
                                     random_state=RANDOM_STATE, n_jobs=-1)

    def make_xgb():
        from xgboost import XGBRegressor
        return XGBRegressor(n_estimators=300, max_depth=3, learning_rate=0.05,
                            subsample=0.8, colsample_bytree=0.8,
                            random_state=RANDOM_STATE, n_jobs=-1)

    models = [
        ("Baseline (always predict train mean age)", X_100, present,
         lambda: DummyRegressor(strategy="mean"), "baseline", False),
        ("Elastic Net — candidate genes (79/100 present)", X_100, present,
         make_en100, "elasticnet", True),
        ("Elastic Net — all genes (leak-free)", X_all, all_genes,
         make_en_all, "elasticnet", False),
        ("Elastic Net — within-fold top-100 (leak-free)", X_all, all_genes,
         None, "elasticnet_withinfold", False),
        ("Random Forest — candidate genes (79/100 present)", X_100, present,
         make_rf, "tree", True),
        ("XGBoost — candidate genes (79/100 present)", X_100, present,
         make_xgb, "tree", True),
    ]

    results, stability_rows = [], []
    for name, X, feat_names, factory, kind, leaked in models:
        print(f"   -- {name}", flush=True)
        fold_scores, top_counts, top_vals = [], {}, {}
        for fold_i, (tr, te) in enumerate(splits):
            Xtr, Xte, ytr, yte = X[tr], X[te], y[tr], y[te]
            names = feat_names
            if kind == "elasticnet_withinfold":
                rho = spearman_rho_per_gene(Xtr, ytr)
                keep = np.argsort(np.abs(rho))[::-1][:100]
                Xtr, Xte = Xtr[:, keep], Xte[:, keep]
                names = [feat_names[i] for i in keep]
                model = make_en100()
            else:
                model = factory()
            model.fit(Xtr, ytr)
            pred = model.predict(Xte)
            fold_scores.append(fold_metrics(yte, pred))
            if kind != "baseline":
                for g, v in top20_from_fitted(
                        model, names,
                        "elasticnet" if kind.startswith("elasticnet") else "tree"):
                    top_counts[g] = top_counts.get(g, 0) + 1
                    top_vals.setdefault(g, []).append(v)
            if (fold_i + 1) % 10 == 0:
                print(f"      {fold_i + 1}/{len(splits)} folds done", flush=True)
        agg = {}
        for metric in ["mae", "rmse", "r2", "r"]:
            vals = np.array([s[metric] for s in fold_scores], dtype=float)
            agg[metric] = (float(np.nanmean(vals)), float(np.nanstd(vals)))
        results.append({
            "model": name,
            "leakage_flagged": leaked,
            "mae_mean": agg["mae"][0], "mae_sd": agg["mae"][1],
            "rmse_mean": agg["rmse"][0], "rmse_sd": agg["rmse"][1],
            "r2_mean": agg["r2"][0], "r2_sd": agg["r2"][1],
            "r_mean": agg["r"][0], "r_sd": agg["r"][1],
            "n_folds": len(splits),
        })
        for g, c in sorted(top_counts.items(), key=lambda kv: -kv[1]):
            stability_rows.append({
                "model": name, "gene": g, "times_in_top20": c,
                "n_folds": len(splits),
                "mean_importance": float(np.mean(top_vals[g])),
            })
        print(f"      MAE {agg['mae'][0]:.2f} +/- {agg['mae'][1]:.2f} | "
              f"R2 {agg['r2'][0]:.3f} +/- {agg['r2'][1]:.3f} | "
              f"r {agg['r'][0]:.3f} +/- {agg['r'][1]:.3f}", flush=True)
        # Checkpoint after every model, so a crash/OOM does not lose
        # the models that already finished.
        pd.DataFrame(results).to_csv(BASE / "results_age_prediction.csv", index=False)
        if stability_rows:  # baseline records no top-20 genes
            pd.DataFrame(stability_rows).sort_values(
                ["model", "times_in_top20", "mean_importance"],
                ascending=[True, False, False]).to_csv(
                    BASE / "top_genes_stability.csv", index=False)

    res_df = pd.DataFrame(results)
    res_df.to_csv(BASE / "results_age_prediction.csv", index=False)
    stab_df = pd.DataFrame(stability_rows).sort_values(
        ["model", "times_in_top20", "mean_importance"], ascending=[True, False, False])
    stab_df.to_csv(BASE / "top_genes_stability.csv", index=False)
    print("   saved results_age_prediction.csv, top_genes_stability.csv")

    # ---------------------------------------------------------------- SHAP
    print("== 6. Explainability: SHAP (Elastic Net, candidate genes, full-data fit) ==", flush=True)
    shap_note = ""
    try:
        import shap
        en_full = make_en100()
        en_full.fit(X_100, y)
        scaler = en_full.named_steps["scaler"]
        lin = en_full.named_steps["model"]
        print(f"   full-data Elastic Net: alpha={lin.alpha_:.4g}, l1_ratio={lin.l1_ratio_:.2f}, "
              f"non-zero coefficients: {int((lin.coef_ != 0).sum())}/{len(present)}")
        explainer = shap.LinearExplainer(
            lin, shap.maskers.Independent(scaler.transform(X_100), max_samples=106))
        sv = explainer.shap_values(scaler.transform(X_100))
        mean_abs = np.abs(sv).mean(axis=0)
        shap_df = pd.DataFrame({
            "gene": present,
            "mean_abs_shap": mean_abs,
            "coefficient": lin.coef_,
        }).sort_values("mean_abs_shap", ascending=False)
        shap_df.to_csv(BASE / "shap_summary.csv", index=False)
        shap_note = ("SHAP run with shap.LinearExplainer on the Elastic Net "
                     "(candidate genes, 79 present) fitted on all 106 samples, "
                     "with all 106 samples as the background; "
                     "mean |SHAP| per gene saved in shap_summary.csv.")
        print("   saved shap_summary.csv; top genes by mean |SHAP|: "
              + ", ".join(shap_df["gene"].head(5).tolist()))
    except Exception as exc:  # noqa: BLE001 - report, do not invent
        shap_note = f"SHAP was NOT run: {type(exc).__name__}: {exc}"
        print(f"   {shap_note}")

    # ---------------------------------------------------------------- enrichment
    print("== 7. Pathway enrichment (Enrichr, stable genes) ==", flush=True)
    enrich_note = ""
    try:
        import gseapy as gp
        en_stab = stab_df[stab_df["model"] == "Elastic Net — candidate genes (79/100 present)"]
        stable = en_stab[en_stab["times_in_top20"] >= 13]["gene"].tolist()
        if len(stable) < 5:
            stable = en_stab.head(20)["gene"].tolist()
        print(f"   stable gene list for enrichment (top-20 in >=13/25 folds): {len(stable)} genes")
        enr = gp.enrichr(gene_list=stable,
                          gene_sets=["GO_Biological_Process_2023", "KEGG_2021_Human"],
                          organism="human", cutoff=0.05, no_plot=True, verbose=False)
        res = enr.results
        res.to_csv(BASE / "enrichment_results.csv", index=False)
        sig = res[res["Adjusted P-value"] < 0.05]
        enrich_note = (f"Enrichr run on {len(stable)} stable genes "
                       f"(GO_Biological_Process_2023, KEGG_2021_Human); "
                       f"{len(sig)} terms with adjusted p < 0.05; "
                       "full table in enrichment_results.csv.")
        print(f"   saved enrichment_results.csv ({len(sig)} significant terms)")
    except Exception as exc:  # noqa: BLE001 - report, do not invent
        enrich_note = f"Pathway enrichment NOT run: {type(exc).__name__}: {exc}"
        print(f"   {enrich_note}")

    # ---------------------------------------------------------------- requirements + report
    print("== 8. Requirements + report ==", flush=True)
    import importlib.metadata as md
    req_lines = []
    for pkg in ["numpy", "pandas", "scipy", "scikit-learn", "xgboost", "shap", "gseapy"]:
        try:
            req_lines.append(f"{pkg}=={md.version(pkg)}")
        except Exception:
            req_lines.append(f"{pkg} (not installed)")
    req_lines.append(f"python=={sys.version.split()[0]}")
    (BASE / "requirements_age_model.txt").write_text("\n".join(req_lines) + "\n", encoding="utf-8")

    def fmt(mean, sd):
        return f"{mean:.2f} ± {sd:.2f}" if np.isfinite(mean) else "n/a"

    def fmt3(mean, sd):
        return f"{mean:.3f} ± {sd:.3f}" if np.isfinite(mean) else "n/a"

    rows_md = "\n".join(
        f"| {r['model']} | {fmt(r['mae_mean'], r['mae_sd'])} | "
        f"{fmt(r['rmse_mean'], r['rmse_sd'])} | {fmt3(r['r2_mean'], r['r2_sd'])} | "
        f"{fmt3(r['r_mean'], r['r_sd'])} | {'YES — see leakage note' if r['leakage_flagged'] else 'No'} |"
        for _, r in res_df.iterrows()
    )
    best = res_df.loc[res_df["mae_mean"].idxmin()]
    leakfree = res_df[~res_df["leakage_flagged"]]
    best_lf = leakfree.loc[leakfree["mae_mean"].idxmin()]
    base = res_df.iloc[0]
    en_stab = stab_df[stab_df["model"] == "Elastic Net — candidate genes (79/100 present)"].head(10)
    stable_md = "\n".join(
        f"- {r['gene']}: in top-20 in {int(r['times_in_top20'])}/25 folds"
        for _, r in en_stab.iterrows()
    ) if len(en_stab) else "- (no stability data recorded)"

    (BASE / "results_age_prediction.md").write_text(
        "# Age prediction from gene expression — results\n\n"
        "## In plain English\n\n"
        "We used gene expression from the blood of 106 people (GEO GSE58137) to "
        "predict each person's age. The honest, leak-free answer: a model that "
        "chooses its genes without peeking at the held-out samples gets the age "
        f"wrong by about {best_lf['mae_mean']:.1f} years on average — barely better "
        "than simply guessing the average age "
        f"({info['age'].mean():.1f} years) for everyone, which is wrong by about "
        f"{base['mae_mean']:.1f} years. When the model is allowed to use the "
        "project's pre-selected candidate genes — genes chosen using all 106 "
        "samples, so the score is optimistic — the error drops to about "
        f"{best['mae_mean']:.1f} years. That gap is the leakage, and it is the most "
        "important finding: with only 106 people, selecting genes on the full "
        "data flatters the result. See the leakage note below before quoting "
        "any number.\n\n"
        "## Data\n\n"
        f"- Source: GEO GSE58137, whole blood, Illumina HumanHT-12 V4.0 (GPL10558).\n"
        f"- Expression matrix: {expr_probes.shape[0]} probes x {expr_probes.shape[1]} samples; "
        f"{n_unmapped} probes had no gene symbol and were dropped; duplicate probes "
        "for the same gene were combined by taking the median.\n"
        f"- Final table: {table.shape[0]} samples x {table.shape[1] - 2} genes "
        "(see `data/expression_age_table.csv`, details in `data/DATA_README.md`).\n"
        f"- Age: n=106, mean {info['age'].mean():.2f} years, "
        f"SD {info['age'].std():.2f}, range {info['age'].min():.2f}–{info['age'].max():.2f}.\n"
        "- Candidate genes: the project's 100-gene list "
        "(`data/genes_for_compound_analysis.csv`, 100 unique symbols; "
        f"{len(present)} of them are present in the expression table"
        + (f"; missing: {', '.join(missing)}" if missing else "; none missing") + ").\n"
        "  Note: the file `ranked_candidate_genes.csv` in the same folder contains "
        "only 94 probes / 89 unique genes, so the 100-gene list used here is "
        "`genes_for_compound_analysis.csv`.\n"
        "  Why only 79 of the 100 are in the table: in the GPL10558 annotation "
        "used here (2016), 11 of the 21 missing genes have a newer symbol "
        "(e.g. FAM38A→PIEZO1, TSGA14→CEP41, ERBB2IP→ERBIN), and the other 10 "
        "(including GABBR1 and the LOC/pseudogene symbols) have no symbol at all "
        "in this annotation, so their probes were dropped. "
        "A sensitivity run using the project's own probe→symbol mapping "
        "(`full_gene_age_ranking.csv`) is in `results_age_prediction_supplement.md`.\n\n"
        "## Method\n\n"
        "- Repeated 5-fold cross-validation, 5 repeats = 25 held-out folds; the "
        "same splits were used for every model (random_state=42). All scores are "
        "from held-out folds only — training-set scores are never reported.\n"
        "- Baseline: always predict the mean age of the training fold.\n"
        "- Elastic Net: features standardised inside the pipeline; alpha and "
        "l1_ratio chosen by inner cross-validation (5-fold for the 100-gene "
        "model, 3-fold for the all-gene model).\n"
        "- Random Forest: 500 trees, min_samples_leaf=2.\n"
        "- XGBoost: 300 trees, max_depth=3, learning_rate=0.05.\n"
        "- No deep learning (n=106 is far too small), as the teacher advised.\n\n"
        "## Results (mean ± SD over 25 held-out folds)\n\n"
        "| Model | MAE (years) | RMSE (years) | R² | Pearson r | Leakage-flagged? |\n"
        "|---|---|---|---|---|---|\n"
        f"{rows_md}\n\n"
        "- MAE = average error in years (lower is better). R² = share of age "
        "variation explained (higher is better; 1 is perfect, 0 means no better "
        "than guessing the mean). Pearson r = correlation between predicted and "
        "real age (higher is better).\n"
        f"- Best model by MAE: **{best['model']}** "
        f"(MAE {best['mae_mean']:.2f} years, R² {best['r2_mean']:.3f}, "
        f"r {best['r_mean']:.3f}) — but this model is leakage-flagged (see below).\n"
        f"- Best leak-free model by MAE: **{best_lf['model']}** "
        f"(MAE {best_lf['mae_mean']:.2f} years, R² {best_lf['r2_mean']:.3f}, "
        f"r {best_lf['r_mean']:.3f}). This is the honest headline number.\n"
        "- The baseline's correlation is not defined (it predicts one constant "
        "value), so it is shown as n/a.\n\n"
        "## ⚠️ Leakage note — read this before quoting the 100-gene results\n\n"
        "The 100 candidate genes were chosen by ranking all probes against age "
        "using **all 106 samples**. A model trained on those 100 genes has "
        "therefore already 'seen' the held-out samples during gene selection, "
        "so its scores are optimistic. The honest, leak-free numbers are the "
        "two Elastic Net variants: 'all genes' and 'within-fold top-100' "
        "(where the top 100 genes are re-chosen inside each training fold). "
        "Compare the 100-gene models against those, not against the baseline alone.\n\n"
        "## Explainability\n\n"
        f"{shap_note}\n\n"
        "Most stable genes for the Elastic Net (candidate genes) — "
        "top-20 by |coefficient| in the most folds:\n\n"
        f"{stable_md}\n\n"
        "Full stability counts for every model are in `top_genes_stability.csv`.\n\n"
        "## Pathway enrichment\n\n"
        f"{enrich_note}\n\n"
        "## Limitations\n\n"
        "- n=106 is small: with ~15,000 genes and 106 people, models can overfit "
        "and the CV scores vary a lot between folds (see the ± SD values).\n"
        "- The 100-gene results are leakage-flagged (see above).\n"
        "- One dataset, one tissue (whole blood), one population (mostly "
        "African-American women in GSE58137); results may not generalise to "
        "other groups. No independent test set was available.\n"
        "- Ages were used as recorded in GEO; some are rounded to 0.5 years.\n"
        "- No deep learning was tried (too little data).\n\n"
        "## Next steps\n\n"
        "1. Show these numbers to the teacher and agree which model to present "
        "(recommend leading with the leak-free Elastic Net).\n"
        "2. If the teacher wants it on the website: add a backend endpoint that "
        "serves `results_age_prediction.csv` and the top stable genes, plus a "
        "frontend 'Age prediction' section — a separate step, not done here.\n"
        "3. If a second, independent ageing dataset can be found, test the "
        "trained model on it — that is the strongest check of all.\n",
        encoding="utf-8",
    )
    print("   saved results_age_prediction.md, requirements_age_model.txt")
    print("DONE")
    print(res_df.to_string(index=False))


if __name__ == "__main__":
    main()
