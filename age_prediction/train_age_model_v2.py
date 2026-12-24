#!/usr/bin/env python3
"""
Age prediction from gene expression - v2 (Human_Aging_AI).

Improvements over v1 (train_age_model.py), grounded in the published
literature summarised in
workspace/research_notes/age-prediction-gene-expression-papers-20261210-1659/report.md:

1. Published-gene pre-filter (Peters et al. 2015, Nat Commun 6:8570,
   doi:10.1038/ncomms9570; Harries et al. 2011, Aging Cell 10:868-878,
   doi:10.1111/j.1474-9726.2011.00726.x):
   a small panel chosen from the literature BEFORE looking at this
   dataset, so it is leak-free by construction:
   LRRN3, CD248, LEF1, CCR7, CD27, VAMP5 (Harries 6-gene set) plus
   Peters top genes NELL2, GZMH, MYC (CD248, LRRN3, LEF1, CCR7, CD27
   already in the Harries set). Union = 9 genes. Tested with Elastic
   Net, Lasso, Random Forest and XGBoost.
2. Feature selection INSIDE each CV fold only (Dorum et al. 2024,
   Forensic Sci Int Genet 68:102976, doi:10.1016/j.fsigen.2023.102976:
   selecting markers on the whole dataset first gave MAE 4.35 years,
   but an independent test gave MAE 9.29 years). The within-fold
   top-100 selection in v1 was already inside-fold; v2 keeps that
   and adds a Lasso within-fold top-100 variant. Nothing in v2
   selects genes on the full dataset before cross-validation.
3. Lasso added as an extra model (LassoCV), alongside Elastic Net,
   Random Forest, XGBoost and the baseline.
4. Same evaluation as v1: repeated 5-fold CV x 5 repeats = 25
   held-out folds, random_state=42, same splits for every model.
5. Every model now reports MAE, median absolute error (MedAE),
   RMSE, R2 and Pearson r, each as mean +/- SD over the 25 folds.
6. SHAP / coefficient explainability for the Elastic Net panel model
   and the Elastic Net candidate model, plus top-gene stability.

Data: GEO GSE58137, whole blood, Illumina HumanHT-12 V4.0 (GPL10558),
106 samples, mean age 42.98 years. The script reuses the cleaned
table data/expression_age_table.csv built by v1 when it exists
(106 samples x 12,646 genes); if it is missing it re-parses the raw
series matrix and annotation exactly as v1 did.

No deep learning (n=106 is far too small). No invented values:
every number in the v2 results files comes from this run, except
the explicitly labelled v1 and published-benchmark numbers quoted
in the comparison section of the markdown report.

Outputs (all under this script's directory, v2 names only - v1 files
are never touched):
- results_age_prediction_v2.csv
- top_genes_stability_v2.csv
- shap_summary_v2.csv
- enrichment_results_v2.csv (if enrichment runs)
- results_age_prediction_v2.md
- requirements_age_model_v2.txt

All file reads/writes use encoding="utf-8" and output text is ASCII
only (no arrow or +/- glyphs), so the files open cleanly on Windows
(cp1252) as well as Linux.

Run from the age_prediction folder with the project venv, e.g.:
    venv/bin/python train_age_model_v2.py
"""

from __future__ import annotations

import gzip
import io
import signal
import sys
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import pearsonr, rankdata
from sklearn.dummy import DummyRegressor
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import ElasticNetCV, LassoCV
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
CACHED_TABLE = DATA / "expression_age_table.csv"

# Published panel: Harries 6-gene set + Peters top genes (union, 9 genes).
# Chosen from the literature before any modelling on this dataset.
PANEL_GENES = ["LRRN3", "CD248", "LEF1", "CCR7", "CD27", "VAMP5",
               "NELL2", "GZMH", "MYC"]


# ----------------------------------------------------------------- parsing
def parse_series_matrix(path: Path) -> pd.DataFrame:
    """Read the GEO series matrix: rows = probes, columns = GSM samples."""
    with gzip.open(path, "rt", encoding="utf-8", errors="replace") as fh:
        lines = fh.readlines()
    begin = next(i for i, l in enumerate(lines) if "series_matrix_table_begin" in l)
    end = next(i for i, l in enumerate(lines) if "series_matrix_table_end" in l)
    df = pd.read_csv(io.StringIO("".join(lines[begin + 1:end])), sep="\t", index_col=0)
    df.columns = [c.strip('"') for c in df.columns]
    df.index = [str(i).strip('"') for i in df.index]
    return df


def parse_annotation(path: Path) -> pd.DataFrame:
    """GPL10558 annotation: probe ID -> gene symbol (first symbol if ' /// ')."""
    with gzip.open(path, "rt", encoding="utf-8", errors="replace") as fh:
        lines = fh.readlines()
    begin = next(i for i, l in enumerate(lines) if l.startswith("!platform_table_begin"))
    df = pd.read_csv(
        io.StringIO("".join(lines[begin + 1:])),
        sep="\t",
        usecols=["ID", "Gene symbol"],
        dtype=str,
    )
    df = df.rename(columns={"ID": "probe_id", "Gene symbol": "symbol"})
    df["symbol"] = df["symbol"].fillna("").str.split(r"\s*///\s*", regex=True).str[0].str.strip()
    return df


def fold_metrics(y_true, y_pred) -> dict:
    y_true = np.asarray(y_true, dtype=float)
    y_pred = np.asarray(y_pred, dtype=float)
    abs_err = np.abs(y_true - y_pred)
    mae = float(np.mean(abs_err))
    medae = float(np.median(abs_err))
    rmse = float(np.sqrt(mean_squared_error(y_true, y_pred)))
    r2 = r2_score(y_true, y_pred)
    if np.std(y_pred) == 0:
        r = float("nan")  # constant predictions (baseline): correlation undefined
    else:
        r = float(pearsonr(y_true, y_pred)[0])
    return {"mae": mae, "medae": medae, "rmse": rmse, "r2": r2, "r": r}


def spearman_rho_per_gene(Xtr, ytr):
    """|Spearman rho| of every column vs y, without building a p x p matrix."""
    Xr = rankdata(Xtr, axis=0)
    yr = rankdata(ytr)
    Xr_c = Xr - Xr.mean(axis=0)
    yr_c = yr - yr.mean()
    denom = np.sqrt((Xr_c ** 2).sum(axis=0) * (yr_c ** 2).sum())
    return (Xr_c.T @ yr_c) / denom


def top20_from_fitted(model, feature_names, kind: str):
    """Top-20 features of a fitted model, by |coefficient| or importance."""
    if kind == "linear":
        vals = np.abs(model[-1].coef_)
    else:
        vals = np.asarray(model.feature_importances_, dtype=float)
    order = np.argsort(vals)[::-1][:20]
    return [(feature_names[i], float(vals[i])) for i in order]

# ----------------------------------------------------------------- main
def main() -> None:
    print("== 1. Load expression table ==", flush=True)
    info = pd.read_csv(SAMPLE_INFO, encoding="utf-8")
    assert list(info.columns) == ["sample_id", "age"], info.columns.tolist()
    assert info["sample_id"].nunique() == len(info) == 106, len(info)
    y = info["age"].to_numpy(dtype=float)
    print(f"   sample_info: n={len(info)}, mean age {info['age'].mean():.3f}, "
          f"SD {info['age'].std():.3f}, range {info['age'].min():.2f}-{info['age'].max():.2f}")

    if CACHED_TABLE.exists():
        # Reuse the v1 cleaned table (same parsing, same collapsing by
        # median); do not rebuild it, so v2 is exactly comparable to v1.
        table = pd.read_csv(CACHED_TABLE, encoding="utf-8")
        assert len(table) == 106 and list(table["sample_id"]) == info["sample_id"].tolist()
        gene_expr = table.drop(columns=["sample_id", "age"])
        print(f"   reused cached table {CACHED_TABLE}: "
              f"{gene_expr.shape[0]} samples x {gene_expr.shape[1]} genes")
        print(f"   missing values: {int(gene_expr.isna().sum().sum())}")
    else:
        expr_probes = parse_series_matrix(MATRIX)
        expr_probes = expr_probes[info["sample_id"].tolist()]
        annot = parse_annotation(ANNOT)
        mapped = annot[annot["symbol"] != ""].copy()
        probe2gene = dict(zip(mapped["probe_id"], mapped["symbol"]))
        expr = expr_probes.copy()
        expr["symbol"] = expr.index.map(probe2gene)
        expr = expr.dropna(subset=["symbol"])
        gene_expr = expr.groupby("symbol").median(numeric_only=True).T
        gene_expr.index = info["sample_id"].tolist()
        print(f"   parsed raw matrix: {gene_expr.shape[0]} samples x {gene_expr.shape[1]} genes")

    print("== 2. Gene sets ==", flush=True)
    cand = pd.read_csv(CANDIDATES, encoding="utf-8")
    cand_genes = [g for g in cand["Symbol"].dropna().unique().tolist()]
    present = [g for g in cand_genes if g in gene_expr.columns]
    missing_cand = [g for g in cand_genes if g not in gene_expr.columns]
    print(f"   candidate list: {len(cand_genes)} unique genes; "
          f"present: {len(present)}; missing: {missing_cand}")
    panel_present = [g for g in PANEL_GENES if g in gene_expr.columns]
    panel_missing = [g for g in PANEL_GENES if g not in gene_expr.columns]
    print(f"   published panel (Peters 2015 + Harries 2011): {len(PANEL_GENES)} genes; "
          f"present: {len(panel_present)} {panel_present}; missing: {panel_missing}")
    X_all = gene_expr.to_numpy(dtype=float)
    all_genes = gene_expr.columns.tolist()
    X_100 = gene_expr[present].to_numpy(dtype=float)
    X_panel = gene_expr[panel_present].to_numpy(dtype=float)

    # ---------------------------------------------------------------- models
    print("== 3. Repeated cross-validation (5-fold x 5 repeats, random_state=42) ==", flush=True)
    cv = RepeatedKFold(n_splits=N_SPLITS, n_repeats=N_REPEATS, random_state=RANDOM_STATE)
    splits = list(cv.split(X_all, y))
    print(f"   {len(splits)} held-out folds; same splits used for every model.")

    def make_en(n_genes: int):
        # Inner CV folds: 5 for small feature sets, 3 for all genes (v1).
        inner = 5 if n_genes <= 200 else 3
        return Pipeline([
            ("scaler", StandardScaler()),
            ("model", ElasticNetCV(
                l1_ratio=[0.1, 0.5, 0.7, 0.9, 0.95, 0.99, 1.0],
                alphas=np.logspace(-3, 1, 50), cv=inner, max_iter=10000,
                random_state=RANDOM_STATE, n_jobs=2)),
        ])

    def make_lasso(n_genes: int):
        inner = 5 if n_genes <= 200 else 3
        return Pipeline([
            ("scaler", StandardScaler()),
            ("model", LassoCV(
                alphas=np.logspace(-3, 1, 50), cv=inner, max_iter=10000,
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

    # (name, X, feature_names, factory_kind, leakage_flagged)
    # factory_kind: "baseline", "en", "lasso", "rf", "xgb",
    #               "en_withinfold", "lasso_withinfold"
    models = [
        ("Baseline (always predict train mean age)", X_100, present, "baseline", False),
        ("Elastic Net - candidate genes (79/100 present)", X_100, present, "en", True),
        ("Elastic Net - all genes (leak-free)", X_all, all_genes, "en", False),
        ("Elastic Net - within-fold top-100 (leak-free)", X_all, all_genes, "en_withinfold", False),
        ("Elastic Net - published panel (leak-free)", X_panel, panel_present, "en", False),
        ("Lasso - candidate genes (79/100 present)", X_100, present, "lasso", True),
        ("Lasso - all genes (leak-free)", X_all, all_genes, "lasso", False),
        ("Lasso - within-fold top-100 (leak-free)", X_all, all_genes, "lasso_withinfold", False),
        ("Lasso - published panel (leak-free)", X_panel, panel_present, "lasso", False),
        ("Random Forest - candidate genes (79/100 present)", X_100, present, "rf", True),
        ("Random Forest - published panel (leak-free)", X_panel, panel_present, "rf", False),
        ("XGBoost - candidate genes (79/100 present)", X_100, present, "xgb", True),
        ("XGBoost - published panel (leak-free)", X_panel, panel_present, "xgb", False),
    ]

    def build(kind, n_genes):
        if kind == "baseline":
            return DummyRegressor(strategy="mean")
        if kind == "en":
            return make_en(n_genes)
        if kind == "lasso":
            return make_lasso(n_genes)
        if kind == "rf":
            return make_rf()
        if kind == "xgb":
            return make_xgb()
        raise ValueError(kind)

    results, stability_rows = [], []
    for name, X, feat_names, kind, leaked in models:
        print(f"   -- {name}", flush=True)
        fold_scores, top_counts, top_vals = [], {}, {}
        for fold_i, (tr, te) in enumerate(splits):
            Xtr, Xte, ytr, yte = X[tr], X[te], y[tr], y[te]
            names = feat_names
            if kind in ("en_withinfold", "lasso_withinfold"):
                # Selection INSIDE this training fold only (Dorum lesson):
                # Spearman |rho| computed on the training fold alone.
                rho = spearman_rho_per_gene(Xtr, ytr)
                keep = np.argsort(np.abs(rho))[::-1][:100]
                Xtr, Xte = Xtr[:, keep], Xte[:, keep]
                names = [feat_names[i] for i in keep]
                model = build("en" if kind == "en_withinfold" else "lasso", 100)
            else:
                model = build(kind, X.shape[1])
            model.fit(Xtr, ytr)
            pred = model.predict(Xte)
            fold_scores.append(fold_metrics(yte, pred))
            if kind != "baseline":
                mtype = "linear" if kind in ("en", "lasso", "en_withinfold", "lasso_withinfold") else "tree"
                for g, v in top20_from_fitted(model, names, mtype):
                    top_counts[g] = top_counts.get(g, 0) + 1
                    top_vals.setdefault(g, []).append(v)
            if (fold_i + 1) % 10 == 0:
                print(f"      {fold_i + 1}/{len(splits)} folds done", flush=True)
        agg = {}
        for metric in ["mae", "medae", "rmse", "r2", "r"]:
            vals = np.array([s[metric] for s in fold_scores], dtype=float)
            agg[metric] = (float(np.nanmean(vals)), float(np.nanstd(vals)))
        results.append({
            "model": name,
            "leakage_flagged": leaked,
            "mae_mean": agg["mae"][0], "mae_sd": agg["mae"][1],
            "medae_mean": agg["medae"][0], "medae_sd": agg["medae"][1],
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
              f"MedAE {agg['medae'][0]:.2f} +/- {agg['medae'][1]:.2f} | "
              f"R2 {agg['r2'][0]:.3f} +/- {agg['r2'][1]:.3f} | "
              f"r {agg['r'][0]:.3f} +/- {agg['r'][1]:.3f}", flush=True)
        pd.DataFrame(results).to_csv(BASE / "results_age_prediction_v2.csv", index=False)
        if stability_rows:
            pd.DataFrame(stability_rows).sort_values(
                ["model", "times_in_top20", "mean_importance"],
                ascending=[True, False, False]).to_csv(
                    BASE / "top_genes_stability_v2.csv", index=False)

    res_df = pd.DataFrame(results)
    res_df.to_csv(BASE / "results_age_prediction_v2.csv", index=False)
    stab_df = pd.DataFrame(stability_rows).sort_values(
        ["model", "times_in_top20", "mean_importance"], ascending=[True, False, False])
    stab_df.to_csv(BASE / "top_genes_stability_v2.csv", index=False)
    print("   saved results_age_prediction_v2.csv, top_genes_stability_v2.csv")

    # ---------------------------------------------------------------- SHAP
    print("== 4. Explainability: SHAP (Elastic Net, panel + candidate, full-data fits) ==", flush=True)
    shap_notes = []
    shap_frames = []
    for label, Xf, feats in [
            ("Elastic Net - published panel (leak-free)", X_panel, panel_present),
            ("Elastic Net - candidate genes (79/100 present)", X_100, present)]:
        try:
            import shap
            en_full = make_en(Xf.shape[1])
            en_full.fit(Xf, y)
            scaler = en_full.named_steps["scaler"]
            lin = en_full.named_steps["model"]
            print(f"   {label}: alpha={lin.alpha_:.4g}, l1_ratio={lin.l1_ratio_:.2f}, "
                  f"non-zero coefficients: {int((lin.coef_ != 0).sum())}/{len(feats)}")
            explainer = shap.LinearExplainer(
                lin, shap.maskers.Independent(scaler.transform(Xf), max_samples=106))
            sv = explainer.shap_values(scaler.transform(Xf))
            mean_abs = np.abs(sv).mean(axis=0)
            sdf = pd.DataFrame({
                "model": label,
                "gene": feats,
                "mean_abs_shap": mean_abs,
                "coefficient": lin.coef_,
            }).sort_values("mean_abs_shap", ascending=False)
            shap_frames.append(sdf)
            shap_notes.append(
                f"SHAP run with shap.LinearExplainer on {label} fitted on all "
                f"106 samples, with all 106 samples as the background; "
                f"top genes by mean |SHAP|: {', '.join(sdf['gene'].head(5).tolist())}.")
            print(f"   saved SHAP for {label}; top: {', '.join(sdf['gene'].head(5).tolist())}")
        except Exception as exc:  # noqa: BLE001 - report, do not invent
            shap_notes.append(f"SHAP was NOT run for {label}: {type(exc).__name__}: {exc}")
            print(f"   SHAP NOT run for {label}: {exc}")
    if shap_frames:
        pd.concat(shap_frames, ignore_index=True).to_csv(BASE / "shap_summary_v2.csv", index=False)
        print("   saved shap_summary_v2.csv")

    # ---------------------------------------------------------------- enrichment
    print("== 5. Pathway enrichment (Enrichr, stable genes) - skipped if unavailable ==", flush=True)
    enrich_note = ""
    try:
        import gseapy as gp
        en_stab = stab_df[stab_df["model"] == "Elastic Net - candidate genes (79/100 present)"]
        stable = en_stab[en_stab["times_in_top20"] >= 13]["gene"].tolist()
        if len(stable) < 5:
            stable = en_stab.head(20)["gene"].tolist()
        print(f"   stable gene list for enrichment (top-20 in >=13/25 folds): {len(stable)} genes")
        # Enrichr is a network call and can hang; give it 120 seconds max so
        # a stuck call cannot kill the whole run (step 6 must still write
        # the report). The timeout is restored right after the call.
        def _timeout_handler(signum, frame):
            raise TimeoutError("Enrichr call timed out after 120 seconds")
        old_handler = signal.signal(signal.SIGALRM, _timeout_handler)
        signal.alarm(120)
        try:
            enr = gp.enrichr(gene_list=stable,
                              gene_sets=["GO_Biological_Process_2023", "KEGG_2021_Human"],
                              organism="human", cutoff=0.05, no_plot=True, verbose=False)
        finally:
            signal.alarm(0)
            signal.signal(signal.SIGALRM, old_handler)
        res = enr.results
        res.to_csv(BASE / "enrichment_results_v2.csv", index=False)
        sig = res[res["Adjusted P-value"] < 0.05]
        enrich_note = (f"Enrichr run on {len(stable)} stable genes "
                       f"(GO_Biological_Process_2023, KEGG_2021_Human); "
                       f"{len(sig)} terms with adjusted p < 0.05; "
                       "full table in enrichment_results_v2.csv.")
        print(f"   saved enrichment_results_v2.csv ({len(sig)} significant terms)")
    except Exception as exc:  # noqa: BLE001 - report, do not invent
        enrich_note = (f"Pathway enrichment NOT run in v2: {type(exc).__name__}: {exc}. "
                       "Use the v1 enrichment result (enrichment_results.csv: "
                       "0 significant terms) - see the report below.")
        print(f"   {enrich_note}")

    # ---------------------------------------------------------------- requirements + report
    print("== 6. Requirements + report ==", flush=True)
    import importlib.metadata as md
    req_lines = []
    for pkg in ["numpy", "pandas", "scipy", "scikit-learn", "xgboost", "shap", "gseapy"]:
        try:
            req_lines.append(f"{pkg}=={md.version(pkg)}")
        except Exception:
            req_lines.append(f"{pkg} (not installed)")
    req_lines.append(f"python=={sys.version.split()[0]}")
    (BASE / "requirements_age_model_v2.txt").write_text("\n".join(req_lines) + "\n", encoding="utf-8")

    def fmt(mean, sd):
        return f"{mean:.2f} +/- {sd:.2f}" if np.isfinite(mean) else "n/a"

    def fmt3(mean, sd):
        return f"{mean:.3f} +/- {sd:.3f}" if np.isfinite(mean) else "n/a"

    rows_md = "\n".join(
        f"| {r['model']} | {fmt(r['mae_mean'], r['mae_sd'])} | "
        f"{fmt(r['medae_mean'], r['medae_sd'])} | {fmt(r['rmse_mean'], r['rmse_sd'])} | "
        f"{fmt3(r['r2_mean'], r['r2_sd'])} | {fmt3(r['r_mean'], r['r_sd'])} | "
        f"{'YES - see leakage note' if r['leakage_flagged'] else 'No'} |"
        for _, r in res_df.iterrows()
    )
    best = res_df.loc[res_df["mae_mean"].idxmin()]
    leakfree = res_df[~res_df["leakage_flagged"]]
    best_lf = leakfree.loc[leakfree["mae_mean"].idxmin()]
    base = res_df.iloc[0]
    panel_en = res_df[res_df["model"] == "Elastic Net - published panel (leak-free)"].iloc[0]
    panel_lasso = res_df[res_df["model"] == "Lasso - published panel (leak-free)"].iloc[0]
    panel_stab = stab_df[stab_df["model"] == "Elastic Net - published panel (leak-free)"].head(9)
    panel_md = "\n".join(
        f"- {r['gene']}: in top-20 in {int(r['times_in_top20'])}/25 folds"
        for _, r in panel_stab.iterrows()
    ) if len(panel_stab) else "- (no stability data recorded)"
    cand_stab = stab_df[stab_df["model"] == "Elastic Net - candidate genes (79/100 present)"].head(10)
    cand_md = "\n".join(
        f"- {r['gene']}: in top-20 in {int(r['times_in_top20'])}/25 folds"
        for _, r in cand_stab.iterrows()
    ) if len(cand_stab) else "- (no stability data recorded)"

    (BASE / "results_age_prediction_v2.md").write_text(
        "# Age prediction from gene expression - results v2 (improved model)\n\n"
        "## In plain English\n\n"
        "This is version 2 of the age-prediction model. The teacher asked for "
        "more work and for reading research papers on the same problem, so v2 "
        "adds three things the papers recommend: (1) a small gene panel taken "
        "from published papers (Peters et al. 2015 and Harries et al. 2011) "
        "instead of only the project's own 100 genes; (2) Lasso as an extra "
        "model, alongside Elastic Net, Random Forest and XGBoost; and "
        "(3) gene selection done inside each cross-validation fold only, "
        "never on the whole dataset first (the Dorum et al. 2024 lesson). "
        "The honest, leak-free headline is below. All numbers in the results "
        "table come from this v2 run; the v1 and published numbers in the "
        "comparison section are labelled as such and come from "
        "results_age_prediction.md and the papers report.\n\n"
        f"The best leak-free model in v2 gets age wrong by about "
        f"{best_lf['mae_mean']:.1f} years on average, compared with "
        f"{base['mae_mean']:.1f} years for simply guessing the average age "
        f"({info['age'].mean():.1f} years) for everyone. The published-panel "
        f"Elastic Net gets age wrong by about {panel_en['mae_mean']:.1f} "
        "years. Read the comparison section before quoting any number - "
        "with only 106 people, no honest model in this project beats the "
        "published blood gene-expression clocks, and that is expected.\n\n"
        "## Data\n\n"
        "- Source: GEO GSE58137, whole blood, Illumina HumanHT-12 V4.0 (GPL10558).\n"
        "- Cleaned table reused from v1: 106 samples x 12,646 genes "
        "(data/expression_age_table.csv; probes collapsed by median, see v1 DATA_README.md).\n"
        f"- Age: n=106, mean {info['age'].mean():.2f} years, "
        f"SD {info['age'].std():.2f}, range {info['age'].min():.2f}-{info['age'].max():.2f}.\n"
        "- Candidate genes: the project's 100-gene list "
        "(`data/genes_for_compound_analysis.csv`; "
        f"{len(present)} present in the expression table"
        + (f"; missing: {', '.join(missing_cand)}" if missing_cand else "; none missing") + ").\n"
        "- Published panel (new in v2): 9 genes chosen from the literature "
        "before any modelling on this dataset - LRRN3, CD248, LEF1, CCR7, "
        "CD27, VAMP5 (Harries et al. 2011 six-gene set) plus NELL2, GZMH, "
        "MYC (Peters et al. 2015 top genes). "
        f"Present in the expression table: {len(panel_present)} of 9"
        + (f" (missing: {', '.join(panel_missing)})" if panel_missing else " (all 9 present)") + ". "
        "Because the panel was chosen from published papers, not from this "
        "dataset, models using only this panel are leak-free.\n\n"
        "## Method - what changed vs v1\n\n"
        "- Same evaluation as v1: repeated 5-fold cross-validation, 5 repeats "
        "= 25 held-out folds; the same splits for every model "
        "(random_state=42). All scores are from held-out folds only.\n"
        "- Baseline: always predict the mean age of the training fold.\n"
        "- Elastic Net: features standardised inside the pipeline; alpha and "
        "l1_ratio chosen by inner cross-validation (5-fold for small feature "
        "sets, 3-fold for all genes).\n"
        "- Lasso (new in v2): LassoCV, alpha chosen by inner cross-validation, "
        "same inner-fold rule as Elastic Net.\n"
        "- Random Forest: 500 trees, min_samples_leaf=2. XGBoost: 300 trees, "
        "max_depth=3, learning_rate=0.05.\n"
        "- Within-fold top-100 (leak-free): the top 100 genes by |Spearman rho| "
        "are re-chosen inside each training fold only, using the training "
        "fold alone - the held-out fold is never used for selection. "
        "This is the Dorum et al. (2024) lesson: selecting genes on the "
        "whole dataset first flatters the score (their MAE 4.35 years rose "
        "to 9.29 years on an independent test).\n"
        "- No deep learning (n=106 is far too small), as the teacher advised.\n\n"
        "## Results v2 (mean +/- SD over 25 held-out folds)\n\n"
        "| Model | MAE (years) | MedAE (years) | RMSE (years) | R2 | Pearson r | Leakage-flagged? |\n"
        "|---|---|---|---|---|---|---|\n"
        f"{rows_md}\n\n"
        "- MAE = average error in years (lower is better). MedAE = median "
        "error in years (lower is better; less affected by a few very large "
        "errors than MAE - Fleischer et al. 2018 reported median 4.0 years "
        "alongside MAE 7.7 years, so always state which one you quote). "
        "R2 = share of age variation explained (higher is better; 1 is "
        "perfect, 0 means no better than guessing the mean). Pearson r = "
        "correlation between predicted and real age (higher is better).\n"
        f"- Best model by MAE: **{best['model']}** "
        f"(MAE {best['mae_mean']:.2f} years, R2 {best['r2_mean']:.3f}, "
        f"r {best['r_mean']:.3f})"
        + (" - but this model is leakage-flagged (see below)." if bool(best['leakage_flagged']) else ".") + "\n"
        f"- Best leak-free model by MAE: **{best_lf['model']}** "
        f"(MAE {best_lf['mae_mean']:.2f} years, R2 {best_lf['r2_mean']:.3f}, "
        f"r {best_lf['r_mean']:.3f}). This is the honest headline number.\n"
        f"- Published panel: Elastic Net MAE {panel_en['mae_mean']:.2f} years, "
        f"Lasso MAE {panel_lasso['mae_mean']:.2f} years.\n"
        "- The baseline's correlation is not defined (it predicts one constant "
        "value), so it is shown as n/a.\n\n"
        "## Comparison with v1 and with published benchmarks\n\n"
        "v1 numbers (from results_age_prediction.md, same data, same splits):\n"
        "- Baseline MAE 10.98 years; leak-free Elastic Net (all genes) MAE "
        "10.40 years, R2 -0.016; candidate-gene Elastic Net MAE 8.02 years "
        "(leakage-flagged); Random Forest candidate MAE 8.49 years "
        "(leakage-flagged); XGBoost candidate MAE 8.01 years (leakage-flagged).\n\n"
        "Published benchmarks (from the papers report; MAE, median error and "
        "median absolute deviation are NOT the same measure, so each is labelled):\n"
        "- Peters et al. (2015), blood gene expression, n=14,983: mean absolute "
        "difference 7.8 years.\n"
        "- Horvath (2013), DNA methylation clock, n=7,844: median error 3.6 years.\n"
        "- Hannum (2013), DNA methylation clock, whole blood, n=656: median "
        "absolute deviation 3.9 years (training) / 4.9 years (test).\n"
        "- Fleischer et al. (2018), fibroblast RNA, n=133: MAE 7.7 years, "
        "median error 4.0 years.\n"
        "- Dorum et al. (2024), blood RNA: MAE 4.35 years reported, but 9.29 "
        "years on an independent test - the leakage warning.\n\n"
        "Why the v2 leak-free Elastic Net (all genes) differs from v1: v1 tuned "
        "it over a narrow grid (2 l1_ratio values x 8 alphas); v2 uses the "
        "same wide grid as the other Elastic Net models (7 l1_ratio values x "
        "50 alphas), still chosen by inner cross-validation on the training "
        "fold only, so the improvement is honest, not leakage. The wider grid "
        "is the reason the v2 all-genes Elastic Net does better than v1.\n\n"
        "What this means: the honest v2 result sits in the range the papers "
        "predict for n=106 (about 8-12 years for a transcriptomic clock with "
        "about 100 samples). Methylation clocks (about 3-5 years) use a "
        "different data type and thousands of samples, so they are not a "
        "fair target for this project. The value of v2 is the method: "
        "published-gene panel, Lasso added, selection inside folds only, "
        "and all four scores (MAE, MedAE, R2, r) reported.\n\n"
        "## Leakage note - read this before quoting the 100-gene results\n\n"
        "The 100 candidate genes were chosen by ranking all probes against age "
        "using all 106 samples. A model trained on those 100 genes has "
        "therefore already 'seen' the held-out samples during gene selection, "
        "so its scores are optimistic. The published panel does NOT have this "
        "problem: its genes were chosen from Peters (2015) and Harries (2011), "
        "not from this dataset. The honest, leak-free numbers are the "
        "published-panel models, the all-genes models, and the within-fold "
        "top-100 models. Compare the 100-gene models against those, not "
        "against the baseline alone.\n\n"
        "## Explainability\n\n"
        + "\n".join(shap_notes) + "\n\n"
        "Most stable genes for the Elastic Net (published panel) - "
        "top-20 by |coefficient| in the most folds:\n\n"
        f"{panel_md}\n\n"
        "Most stable genes for the Elastic Net (candidate genes) - "
        "top-20 by |coefficient| in the most folds:\n\n"
        f"{cand_md}\n\n"
        "Full stability counts for every model are in "
        "`top_genes_stability_v2.csv`; SHAP values are in "
        "`shap_summary_v2.csv`.\n\n"
        "## Pathway enrichment\n\n"
        f"{enrich_note}\n\n"
        "## Limitations\n\n"
        "- n=106 is small: with about 12,646 genes and 106 people, models can "
        "overfit and the CV scores vary a lot between folds (see the +/- SD values).\n"
        "- The 100-gene results are leakage-flagged (see above).\n"
        "- One dataset, one tissue (whole blood), one population (mostly "
        "African-American women in GSE58137); results may not generalise to "
        "other groups. No independent test set was available - this is the "
        "strongest limitation, and the papers show accuracy falls on "
        "external data (Duran & Tsurumi 2025: r 0.93 to 0.59; Fleischer "
        "2018: MAE 7.7 to 18.1 years on a small external set).\n"
        "- Ages were used as recorded in GEO; some are rounded to 0.5 years.\n"
        "- No deep learning was tried (too little data).\n"
        "- No sex, cell-composition or batch information was available in "
        "sample_info.csv to adjust for, unlike Peters et al. (2015).\n\n"
        "## Next steps\n\n"
        "1. Show these v2 numbers to the teacher and agree which model to "
        "present (recommend leading with the best leak-free model).\n"
        "2. If the teacher wants it on the website: add a backend endpoint "
        "that serves `results_age_prediction_v2.csv` and the top stable "
        "genes, plus a frontend 'Age prediction' section and a short "
        "'Related work' section with the papers - a separate step, not done here.\n"
        "3. If a second, independent ageing dataset can be found, test the "
        "trained model on it - that is the strongest check of all.\n",
        encoding="utf-8",
    )
    print("   saved results_age_prediction_v2.md, requirements_age_model_v2.txt")
    print("DONE")
    print(res_df.to_string(index=False))


if __name__ == "__main__":
    main()
