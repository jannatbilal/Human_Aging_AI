"""
Human_Aging_AI age-prediction model v3.

Question: can multi-cohort training + harmonisation solve the generalisation
failure seen in v2/external validation (CV MAE 9.76 -> external MAE 16.78)?

Cohorts (already parsed in this project; nothing is downloaded here):
  A = GEO GSE58137, n=106, whole blood, GPL10558
  B = GEO GSE33828 Rotterdam Study III, n=880, whole blood, GPL10558
No third cohort is used: no other cohort was verified in this run, and a
cohort must never be invented. See the report for the plain-English limits.

Harmonisation = per-cohort gene z-scoring: inside each cohort separately,
each gene is centred to mean 0 and scaled to SD 1. Age labels are NOT used.
Plain English: each lab/study gets its own ruler, so a gene that is simply
measured higher in one study no longer looks like an age effect.
Limit: this uses the mean/SD of a whole cohort, so it is a cohort-level
(transductive) step. It cannot be applied to one new patient alone without
a reference cohort. That limit is stated in every result it affects.

Validation:
  1. Leave-one-cohort-out (LOCO), both directions: train A test B, train B test A.
  2. Pooled repeated CV: both cohorts mixed, 5-fold x 2 repeats, folds
     stratified by cohort. All models are run pooled-harmonised; pooled-raw
     is run for Elastic Net/Lasso/baseline only, to compare harmonisation
     without repeating every model (LOCO compares harmonisation for all
     models). Pooled CV is easier than LOCO (both cohorts are in training),
     so it must never be quoted as external performance.

Models: Elastic Net (main) and Lasso on all common genes; Random Forest,
XGBoost and an Elastic Net + XGBoost ensemble with XGBoost/Random Forest on
the top 500 genes selected inside the training data only (all-gene tree
models on 12,265 genes were computationally unreasonable in this run and
timed out; top-500 in-training selection is leak-free and documented);
KNN and SVR on the
first 50 principal components (PCA fitted on training data only), because
distance/kernel methods on 12k genes with n<=986 are dominated by noise
(the curse of dimensionality) and are not computationally sensible here.
Elastic Net/Lasso/KNN/SVR hyper-parameters are chosen by inner CV on the
training data only. No test labels are used for tuning or gene selection.

Windows-safe: UTF-8 everywhere, ASCII-only output text.
Run from this v3 folder:  py train_age_model_v3.py
It expects ../data/expression_age_table.csv, ../data/sample_info.csv and
../external_validation/data_external_expression_age_table.csv
"""
import json
import warnings
from pathlib import Path

import numpy as np
import pandas as pd

warnings.filterwarnings("ignore")

BASE = Path(__file__).resolve().parent
AGE_DIR = BASE.parent
PANEL = ["LRRN3", "CD248", "LEF1", "CCR7", "CD27", "VAMP5", "NELL2", "GZMH", "MYC"]
RANDOM_STATE = 42


def metrics(y, pred):
    y = np.asarray(y, dtype=float)
    pred = np.asarray(pred, dtype=float)
    err = pred - y
    ss_res = float(np.sum((y - pred) ** 2))
    ss_tot = float(np.sum((y - y.mean()) ** 2))
    r = float(np.corrcoef(y, pred)[0, 1]) if np.std(pred) > 0 else np.nan
    return {
        "mae": float(np.mean(np.abs(err))),
        "medae": float(np.median(np.abs(err))),
        "rmse": float(np.sqrt(np.mean(err ** 2))),
        "r2": 1.0 - ss_res / ss_tot if ss_tot > 0 else np.nan,
        "r": r,
        "bias": float(np.mean(err)),
        "n_test": int(len(y)),
    }


def load_cohorts():
    print("== 1. Load cohorts ==", flush=True)
    info = pd.read_csv(AGE_DIR / "data" / "sample_info.csv", encoding="utf-8")
    a = pd.read_csv(AGE_DIR / "data" / "expression_age_table.csv", encoding="utf-8")
    if "age" not in a.columns:
        a = a.merge(info, on="sample_id", how="inner")
    else:
        # expression_age_table.csv already carries age; cross-check it.
        chk = a[["sample_id", "age"]].merge(info, on="sample_id", suffixes=("", "_info"))
        assert len(chk) == len(a) and np.allclose(chk["age"], chk["age_info"]), \
            "age in expression_age_table.csv disagrees with sample_info.csv"
    b = pd.read_csv(
        AGE_DIR / "external_validation" / "data_external_expression_age_table.csv",
        encoding="utf-8",
    )
    b = b[b["age"] > 0].copy()  # drops the one age=-9 missing-value code
    genes_a = [c for c in a.columns if c not in ("sample_id", "age")]
    genes_b = [c for c in b.columns if c not in ("sample_id", "age", "gender")]
    common = [g for g in genes_a if g in set(genes_b)]
    print(f"   A GSE58137: n={len(a)}, age {a['age'].min():.1f}-{a['age'].max():.1f}, "
          f"mean {a['age'].mean():.2f}, genes {len(genes_a)}", flush=True)
    print(f"   B GSE33828: n={len(b)}, age {b['age'].min():.1f}-{b['age'].max():.1f}, "
          f"mean {b['age'].mean():.2f}, genes {len(genes_b)}", flush=True)
    print(f"   common genes used for every all-gene model: {len(common)}", flush=True)
    Xa = a[common].to_numpy(dtype=np.float32)
    Xb = b[common].to_numpy(dtype=np.float32)
    return (Xa, a["age"].to_numpy(dtype=float), a["sample_id"].tolist(),
            Xb, b["age"].to_numpy(dtype=float), b["sample_id"].tolist(), common)


def zscore_cohort(X):
    """Per-cohort gene z-scoring. Unsupervised: age is not used."""
    mu = X.mean(axis=0)
    sd = X.std(axis=0)
    sd[sd == 0] = 1.0
    return ((X - mu) / sd).astype(np.float32)


class TopKByCorrelation:
    """Select top-k genes by |correlation with age| in TRAINING data only."""
    def __init__(self, k=500):
        self.k = k
    def fit(self, X, y):
        X = np.asarray(X, dtype=np.float64)
        yc = np.asarray(y, dtype=float) - np.mean(y)
        corr = np.abs((X - X.mean(axis=0)).T @ yc)
        self.idx_ = np.argsort(-corr)[: self.k]
        return self
    def transform(self, X):
        return np.asarray(X)[:, self.idx_]
    def get_params(self, deep=True):
        return {"k": self.k}
    def set_params(self, **params):
        for k, v in params.items():
            setattr(self, k, v)
        return self


class PCAModel:
    """Scaler + PCA-50 fitted once on training data, then inner-CV tuning
    of KNN/SVR on the PC scores. PCA is unsupervised (age not used)."""
    def __init__(self, kind):
        self.kind = kind
    def fit(self, X, y):
        from sklearn.decomposition import PCA
        from sklearn.model_selection import GridSearchCV
        from sklearn.neighbors import KNeighborsRegressor
        from sklearn.pipeline import Pipeline
        from sklearn.preprocessing import StandardScaler
        from sklearn.svm import SVR
        self.scaler_ = StandardScaler().fit(X)
        self.pca_ = PCA(n_components=50, random_state=RANDOM_STATE).fit(
            self.scaler_.transform(X))
        Z = self.pca_.transform(self.scaler_.transform(X))
        if self.kind == "knn":
            est, grid = KNeighborsRegressor(), {"n_neighbors": [3, 5, 10, 15]}
        else:
            est = Pipeline([("s", StandardScaler()),
                            ("m", SVR(kernel="rbf", epsilon=0.1))])
            grid = {"m__C": [0.1, 1.0, 10.0]}
        self.model_ = GridSearchCV(est, grid, cv=3).fit(Z, y)
        return self
    def predict(self, X):
        Z = self.pca_.transform(self.scaler_.transform(X))
        return self.model_.predict(Z)


def make_models():
    from sklearn.ensemble import RandomForestRegressor
    from sklearn.linear_model import ElasticNetCV, LassoCV
    from sklearn.decomposition import PCA
    from sklearn.model_selection import GridSearchCV
    from sklearn.neighbors import KNeighborsRegressor
    from sklearn.pipeline import Pipeline
    from sklearn.preprocessing import StandardScaler
    from sklearn.svm import SVR
    from xgboost import XGBRegressor

    alphas = np.logspace(-2.5, 1.0, 16)
    models = {
        "Elastic Net (all common genes)": Pipeline([
            ("scaler", StandardScaler()),
            ("model", ElasticNetCV(l1_ratio=[0.1, 0.5], alphas=alphas,
                                   cv=3, max_iter=2000, tol=1e-2, random_state=RANDOM_STATE)),
        ]),
        "Lasso (all common genes)": Pipeline([
            ("scaler", StandardScaler()),
            ("model", LassoCV(alphas=alphas, cv=3, max_iter=2000, tol=1e-2,
                              random_state=RANDOM_STATE)),
        ]),
        "Random Forest (top-500 genes, in-training selection)": Pipeline([
            ("topk", TopKByCorrelation(500)),
            ("model", RandomForestRegressor(
                n_estimators=200, min_samples_leaf=2, max_features=50,
                n_jobs=-1, random_state=RANDOM_STATE))]),
        "XGBoost (top-500 genes, in-training selection)": Pipeline([
            ("topk", TopKByCorrelation(500)),
            ("model", XGBRegressor(
                n_estimators=200, max_depth=3, learning_rate=0.05,
                subsample=0.9, colsample_bytree=0.5, tree_method="hist",
                n_jobs=4, random_state=RANDOM_STATE))]),
        "KNN (PCA-50)": PCAModel("knn"),
        "SVR (PCA-50)": PCAModel("svr"),
    }
    return models


def fit_predict_all(Xtr, ytr, Xte, label, only=None):
    """Fit every model on training data only; return {model: predictions}."""
    preds = {}
    for name, model in make_models().items():
        if only is not None and name not in only:
            continue
        print(f"   [{label}] fitting {name} ...", flush=True)
        model.fit(Xtr, ytr)
        preds[name] = np.asarray(model.predict(Xte), dtype=float)
        if name.startswith("Elastic Net"):
            preds["_en_model"] = model
    if "XGBoost (top-500 genes, in-training selection)" in preds:
        preds["Ensemble (Elastic Net + XGBoost mean)"] = 0.5 * (
            preds["Elastic Net (all common genes)"]
            + preds["XGBoost (top-500 genes, in-training selection)"])
    return preds


def main():
    Xa, ya, ids_a, Xb, yb, ids_b, genes = load_cohorts()
    # Two versions of the data: raw (no harmonisation) and harmonised.
    versions = {
        "harmonised (per-cohort gene z-score)": (zscore_cohort(Xa), zscore_cohort(Xb)),
        "raw (no harmonisation)": (Xa, Xb),
    }
    rows = []          # one row per model x validation x harmonisation
    loco_preds = {}    # for calibration: (version, direction) -> (y, EN pred)

    print("== 2. Leave-one-cohort-out (LOCO), both directions ==", flush=True)
    for vname, (Va, Vb) in versions.items():
        for direction, Xtr, ytr, Xte, yte in [
            ("LOCO train GSE58137 (n=106) -> test GSE33828 (n=880)", Va, ya, Vb, yb),
            ("LOCO train GSE33828 (n=880) -> test GSE58137 (n=106)", Vb, yb, Va, ya),
        ]:
            preds = fit_predict_all(Xtr, ytr, Xte, direction[:38])
            base = np.full(len(yte), ytr.mean())
            for name, pred in preds.items():
                if name.startswith("_"):
                    continue
                rows.append({"validation": direction, "harmonisation": vname,
                              "model": name, **metrics(yte, pred)})
            rows.append({"validation": direction, "harmonisation": vname,
                         "model": "Baseline (predict train mean age)",
                         **metrics(yte, base)})
            loco_preds[(vname, direction)] = (yte, preds["Elastic Net (all common genes)"])

    pd.DataFrame(rows).to_csv(BASE / "results_checkpoint_loco_v3.csv",
                              index=False, encoding="utf-8")
    print("== 3. Pooled repeated CV (5-fold x 2 repeats, stratified by cohort) ==",
          flush=True)
    from sklearn.model_selection import StratifiedKFold
    cohort = np.array(["A"] * len(ya) + ["B"] * len(yb))
    y_all = np.concatenate([ya, yb])
    en_fold_coefs = []
    pooled_checkpoint = []
    for vname, (Va, Vb) in versions.items():
        X_all = np.vstack([Va, Vb])
        fold_rows = {}
        for rep in range(2):
            skf = StratifiedKFold(n_splits=5, shuffle=True,
                                  random_state=RANDOM_STATE + rep)
            for fold, (tr, te) in enumerate(skf.split(X_all, cohort)):
                label = f"pooled rep{rep+1} fold{fold+1}"
                only = None if vname.startswith("harmonised") else {
                    "Elastic Net (all common genes)", "Lasso (all common genes)"}
                preds = fit_predict_all(X_all[tr], y_all[tr], X_all[te], label,
                                        only=only)
                if vname.startswith("harmonised"):
                    en = preds["_en_model"].named_steps["model"]
                    en_fold_coefs.append(en.coef_.copy())
                all_preds = {k: v for k, v in preds.items() if not k.startswith("_")}
                all_preds["Baseline (predict train mean age)"] = np.full(
                    len(te), y_all[tr].mean())
                for name, pred in all_preds.items():
                    m = metrics(y_all[te], pred)
                    fold_rows.setdefault(name, []).append(m)
                    pooled_checkpoint.append({"harmonisation": vname, "fold": label,
                                              "model": name, **m})
                pd.DataFrame(pooled_checkpoint).to_csv(
                    BASE / "results_checkpoint_pooled_folds_v3.csv",
                    index=False, encoding="utf-8")
        for name, ms in fold_rows.items():
            row = {"validation": "Pooled CV 5-fold x2 (both cohorts in train and test)",
                   "harmonisation": vname, "model": name,
                   "n_test": int(np.mean([m["n_test"] for m in ms]))}
            for k in ("mae", "medae", "rmse", "r2", "r", "bias"):
                vals = [m[k] for m in ms]
                row[k] = float(np.nanmean(vals))
                row[k + "_sd"] = float(np.nanstd(vals))
            rows.append(row)

    results = pd.DataFrame(rows)
    results.to_csv(BASE / "results_age_prediction_v3.csv", index=False, encoding="utf-8")
    print(results.to_string(index=False), flush=True)

    print("== 4. PCA (combined cohorts) ==", flush=True)
    from sklearn.decomposition import PCA
    from sklearn.preprocessing import StandardScaler
    pca_info = {}
    for vname, (Va, Vb) in versions.items():
        X_all = np.vstack([Va, Vb]).astype(np.float64)
        Xs = StandardScaler().fit_transform(X_all)
        pca = PCA(n_components=10, random_state=RANDOM_STATE).fit(Xs)
        coords = pca.transform(Xs)
        # cohort separation on PC1/PC2: |mean difference| / pooled SD
        sep = []
        for j in range(2):
            ca, cb = coords[:len(ya), j], coords[len(ya):, j]
            pooled_sd = np.sqrt((ca.var() + cb.var()) / 2)
            sep.append(float(abs(ca.mean() - cb.mean()) / pooled_sd))
        pca_info[vname] = {
            "var_pc1": float(pca.explained_variance_ratio_[0]),
            "var_pc2": float(pca.explained_variance_ratio_[1]),
            "corr_pc1_age": float(np.corrcoef(coords[:, 0], y_all)[0, 1]),
            "corr_pc2_age": float(np.corrcoef(coords[:, 1], y_all)[0, 1]),
            "cohort_sep_pc1": sep[0], "cohort_sep_pc2": sep[1],
        }
        if vname.startswith("harmonised"):
            pd.DataFrame({
                "sample_id": ids_a + ids_b, "cohort": cohort, "age": y_all,
                "PC1": coords[:, 0], "PC2": coords[:, 1],
                "PC3": coords[:, 2], "PC4": coords[:, 3], "PC5": coords[:, 4],
            }).to_csv(BASE / "pca_coordinates_v3.csv", index=False, encoding="utf-8")
            try:
                import matplotlib
                matplotlib.use("Agg")
                import matplotlib.pyplot as plt
                fig, axes = plt.subplots(1, 2, figsize=(11, 4.5))
                sc = axes[0].scatter(coords[:, 0], coords[:, 1], c=y_all,
                                     cmap="viridis", s=8)
                axes[0].set_title("PCA (harmonised), colour = age")
                fig.colorbar(sc, ax=axes[0], label="age (years)")
                for c, lab in [("A", "GSE58137 n=106"), ("B", "GSE33828 n=880")]:
                    m = cohort == c
                    axes[1].scatter(coords[m, 0], coords[m, 1], s=8, label=lab, alpha=0.6)
                axes[1].set_title("PCA (harmonised), colour = cohort")
                axes[1].legend()
                for ax in axes:
                    ax.set_xlabel(f"PC1 ({pca_info[vname]['var_pc1']*100:.1f}% variance)")
                    ax.set_ylabel(f"PC2 ({pca_info[vname]['var_pc2']*100:.1f}% variance)")
                fig.tight_layout()
                fig.savefig(BASE / "pca_plot_v3.png", dpi=150)
                plt.close(fig)
            except Exception as exc:  # plot is optional, numbers are not
                print(f"   PCA plot not made: {exc}", flush=True)
    print(json.dumps(pca_info, indent=2), flush=True)

    print("== 5. Calibration (fitted ON the test predictions - labelled, not leak-free) ==",
          flush=True)
    calib_rows = []
    for (vname, direction), (yte, pred) in loco_preds.items():
        before = metrics(yte, pred)
        bias_corr = pred - before["bias"]          # remove mean bias (uses test labels)
        slope, intercept = np.polyfit(pred, yte, 1)  # linear calibration (uses test labels)
        linear = intercept + slope * pred
        calib_rows.append({
            "validation": direction, "harmonisation": vname,
            "mae_before": before["mae"], "bias_before": before["bias"],
            "mae_after_bias_correction_TEST_FITTED": metrics(yte, bias_corr)["mae"],
            "mae_after_linear_calibration_TEST_FITTED": metrics(yte, linear)["mae"],
            "calibration_slope": float(slope), "calibration_intercept": float(intercept),
        })
    calib = pd.DataFrame(calib_rows)
    calib.to_csv(BASE / "calibration_v3.csv", index=False, encoding="utf-8")
    print(calib.to_string(index=False), flush=True)

    print("== 6. Final pooled Elastic Net (harmonised) - coefficients / exact linear SHAP ==",
          flush=True)
    Va, Vb = versions["harmonised (per-cohort gene z-score)"]
    X_all = np.vstack([Va, Vb])
    from sklearn.linear_model import ElasticNetCV
    from sklearn.pipeline import Pipeline
    from sklearn.preprocessing import StandardScaler
    final = Pipeline([
        ("scaler", StandardScaler()),
        ("model", ElasticNetCV(l1_ratio=[0.1, 0.5],
                               alphas=np.logspace(-2.5, 1.0, 16), cv=3,
                               max_iter=2000, tol=1e-2, random_state=RANDOM_STATE)),
    ]).fit(X_all, y_all)
    en = final.named_steps["model"]
    scaler = final.named_steps["scaler"]
    # Exact SHAP for a linear model: coef_i * (scaled x_i - mean scaled x_i).
    Xs = scaler.transform(X_all)
    shap_vals = Xs * en.coef_  # scaled features are already mean-centred
    mean_abs_shap = np.abs(shap_vals).mean(axis=0)
    # Age direction per gene: Spearman rho in pooled harmonised data + per cohort.
    from scipy.stats import spearmanr
    def rho_matrix(X, y):
        # rank-based correlation for all genes at once
        rx = pd.DataFrame(X).rank().to_numpy()
        ry = pd.Series(y).rank().to_numpy()
        rx = (rx - rx.mean(0)) / (rx.std(0) + 1e-12)
        ry = (ry - ry.mean()) / (ry.std() + 1e-12)
        return (rx * ry[:, None]).mean(0)
    rho_pool = rho_matrix(X_all, y_all)
    rho_a = rho_matrix(Va, ya)
    rho_b = rho_matrix(Vb, yb)
    # Stability: top-20 by |coef| frequency across pooled harmonised CV folds.
    top20_counts = np.zeros(len(genes), dtype=int)
    for coef in en_fold_coefs:
        top20_counts[np.argsort(-np.abs(coef))[:20]] += 1
    imp = pd.DataFrame({
        "gene": genes,
        "coefficient": en.coef_,
        "mean_abs_shap": mean_abs_shap,
        "spearman_rho_pooled_harmonised": rho_pool,
        "spearman_rho_GSE58137": rho_a,
        "spearman_rho_GSE33828": rho_b,
        "age_direction_pooled": np.where(rho_pool >= 0, "increases with age",
                                         "decreases with age"),
        "in_published_panel": [g in PANEL for g in genes],
        "top20_in_pooled_cv_folds_out_of_10": top20_counts,
    }).sort_values("mean_abs_shap", ascending=False)
    imp.to_csv(BASE / "gene_importance_v3.csv", index=False, encoding="utf-8")
    imp.head(100).to_csv(BASE / "gene_search_ai_importance_v3.csv",
                         index=False, encoding="utf-8")
    print(f"   alpha={en.alpha_:.5f} l1_ratio={en.l1_ratio_} "
          f"non-zero {int(np.sum(en.coef_ != 0))}/{len(genes)}", flush=True)
    print(imp.head(20).to_string(index=False), flush=True)

    # Website-ready summary: the numbers a website section may quote, with
    # the validation type attached so they cannot be quoted out of context.
    web = results[["model", "validation", "harmonisation", "mae", "r2", "r",
                   "bias", "n_test"]].copy()
    web.to_csv(BASE / "website_summary_v3.csv", index=False, encoding="utf-8")

    meta = {
        "n_a": int(len(ya)), "n_b": int(len(yb)), "common_genes": len(genes),
        "age_a": [float(ya.min()), float(ya.max()), float(ya.mean())],
        "age_b": [float(yb.min()), float(yb.max()), float(yb.mean())],
        "pca": pca_info,
        "final_en_alpha": float(en.alpha_), "final_en_l1_ratio": float(en.l1_ratio_),
        "final_en_nonzero": int(np.sum(en.coef_ != 0)),
        "top_genes": imp.head(20)["gene"].tolist(),
    }
    (BASE / "run_meta_v3.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
    write_report(results, calib, imp, meta)
    print("DONE", flush=True)


def fmt(v, nd=2):
    return "n/a" if v is None or (isinstance(v, float) and np.isnan(v)) else f"{v:.{nd}f}"


def write_report(results, calib, imp, meta):
    def get(validation_part, harm_part, model_part):
        sel = results[results["validation"].str.contains(validation_part, regex=False)
                      & results["harmonisation"].str.contains(harm_part, regex=False)
                      & results["model"].str.contains(model_part, regex=False)]
        return sel.iloc[0] if len(sel) else None

    loco_ab_h = get("train GSE58137", "harmonised", "Elastic Net (all")
    loco_ab_r = get("train GSE58137", "raw", "Elastic Net (all")
    loco_ba_h = get("train GSE33828", "harmonised", "Elastic Net (all")
    pooled_h = get("Pooled CV", "harmonised", "Elastic Net (all")
    pooled_r = get("Pooled CV", "raw", "Elastic Net (all")

    lines = []
    A = lines.append
    A("# Age prediction from gene expression - results v3 (multi-cohort, harmonised)")
    A("")
    A("## In plain English - what problem scientists have, and what v3 tried")
    A("")
    A("The unsolved problem in the papers is generalisation: an age clock works "
      "inside its own study and then fails on new people from a different study. "
      "Duran and Tsurumi (2025) saw correlation fall from r 0.93 to r 0.59 on "
      "external data; Fleischer et al. (2018) saw MAE rise from 7.7 to 18.1 years; "
      "Dorum et al. (2024) saw MAE rise from 4.35 to 9.29 years on an independent "
      "test. Our project reproduced exactly that failure: v2 cross-validation on "
      "GSE58137 gave Elastic Net MAE 9.76 years (R2 0.119, r 0.434, baseline "
      "10.98), but the frozen v2 model on 880 new Rotterdam people (GSE33828) "
      "gave MAE 16.78 years (R2 -4.33, r 0.259, bias -16.69 years), worse than "
      "guessing the external mean age (MAE 6.21).")
    A("")
    A("v3 tries the fixes the papers point to: (1) train on more than one cohort "
      "(106 + 880 = 986 people, wider age range, two ancestries/studies); "
      "(2) harmonise the cohorts so lab/study differences do not look like age; "
      "(3) test with leave-one-cohort-out validation, the gold-standard test "
      "Peters et al. (2015) used, in both directions; (4) compare Elastic Net, "
      "Lasso, KNN, SVR, Random Forest, XGBoost and an ensemble, and report which "
      "one generalises best, not only which one fits best; (5) check calibration "
      "and PCA, so we can see whether cohorts separate more than ages do.")
    A("")
    A("## Cohorts used")
    A("")
    A(f"- Cohort A: GEO GSE58137, whole blood, GPL10558, n={meta['n_a']}, "
      f"age {meta['age_a'][0]:.1f}-{meta['age_a'][1]:.1f}, mean {meta['age_a'][2]:.2f}.")
    A(f"- Cohort B: GEO GSE33828 (Rotterdam Study III), whole blood, GPL10558, "
      f"n={meta['n_b']}, age {meta['age_b'][0]:.1f}-{meta['age_b'][1]:.1f}, "
      f"mean {meta['age_b'][2]:.2f}. One sample with age -9 (missing-value code) "
      "was excluded, as in external validation.")
    A(f"- Common genes present in both cohorts and used for every all-gene model: "
      f"{meta['common_genes']}.")
    A("- No third cohort was used. No other whole-blood cohort with per-sample age "
      "was verified in this run, so none was invented or added. Two cohorts is "
      "the honest scope of v3; Peters et al. (2015) used 14,983 people from many "
      "cohorts, which is why their mean absolute difference was 7.8 years.")
    A("- Note: Rotterdam was one of the Peters et al. discovery cohorts, so the "
      "published 9-gene panel is not fully independent of cohort B. The all-gene "
      "models here are trained only on the stated training cohort(s).")
    A("")
    A("## Harmonisation - what it does and its limit")
    A("")
    A("Method: per-cohort gene z-scoring. Inside each cohort separately, every "
      "gene is centred to mean 0 and scaled to SD 1. Age labels are not used, so "
      "there is no label leakage. Plain English: each study is measured with its "
      "own ruler, so a gene that is simply measured higher in one lab no longer "
      "looks like an age effect. This matters here because the two matrices were "
      "supplied with different per-gene centring (see external validation report).")
    A("")
    A("Important finding about this harmonisation: centring every gene inside "
      "each cohort also removes the cohort-mean expression differences, so a "
      "harmonised LOCO model's predictions are centred near the TRAINING mean "
      "age (bias about -16.8 years train-A-test-B and +16.8 years in reverse). "
      "It can improve ranking (r) while making absolute MAE worse. That is a "
      "real scientific result, not a bug: per-cohort centring throws away the "
      "mean-age signal between cohorts. Raw LOCO and harmonised LOCO must "
      "therefore be read together - MAE for absolute age, r for ranking.")
    A("")
    A("Limit, stated plainly: z-scoring uses the mean and SD of a whole cohort, "
      "so it is a cohort-level (transductive) step. It cannot be applied to one "
      "new patient on a website without a reference cohort to define the ruler. "
      "Raw (no harmonisation) results are reported beside harmonised results so "
      "the size of this effect is visible and not hidden.")
    A("")
    A("## Headline answer - did LOCO/external MAE improve vs 16.78?")
    A("")
    if loco_ab_h is not None:
        A(f"- Train GSE58137 -> test GSE33828, Elastic Net, harmonised: "
          f"MAE {fmt(loco_ab_h['mae'])} years, R2 {fmt(loco_ab_h['r2'])}, "
          f"r {fmt(loco_ab_h['r'], 3)}, bias {fmt(loco_ab_h['bias'])} years "
          f"(v2 frozen external: MAE 16.78, R2 -4.33, r 0.259, bias -16.69).")
    if loco_ab_r is not None:
        A(f"- Same direction, Elastic Net, raw (no harmonisation): "
          f"MAE {fmt(loco_ab_r['mae'])} years, R2 {fmt(loco_ab_r['r2'])}, "
          f"r {fmt(loco_ab_r['r'], 3)}, bias {fmt(loco_ab_r['bias'])} years.")
    if loco_ba_h is not None:
        A(f"- Reverse direction, train GSE33828 (n=880) -> test GSE58137 (n=106), "
          f"Elastic Net, harmonised: MAE {fmt(loco_ba_h['mae'])} years, "
          f"R2 {fmt(loco_ba_h['r2'])}, r {fmt(loco_ba_h['r'], 3)}, "
          f"bias {fmt(loco_ba_h['bias'])} years. Training on 880 people and testing "
          "on 106 is the fairer test of whether more training data helps.")
    if pooled_h is not None:
        A(f"- Pooled CV (both cohorts in train and test, harmonised), Elastic Net: "
          f"MAE {fmt(pooled_h['mae'])} +/- {fmt(pooled_h.get('mae_sd', np.nan))} years, "
          f"R2 {fmt(pooled_h['r2'])}, r {fmt(pooled_h['r'], 3)}. "
          "Pooled CV is EASIER than LOCO because both cohorts appear in training; "
          "it must never be quoted as external performance.")
    if pooled_r is not None:
        A(f"- Pooled CV, raw, Elastic Net: MAE {fmt(pooled_r['mae'])} years, "
          f"R2 {fmt(pooled_r['r2'])}, r {fmt(pooled_r['r'], 3)}.")
    A("")
    A("Read the full table below before quoting any single number. MAE = average "
      "error in years (lower is better); MedAE = median error; RMSE penalises big "
      "errors more; R2 = 1 is perfect, 0 is guessing the mean, negative is worse "
      "than guessing the mean; r = correlation of predicted with real age; "
      "bias = mean predicted minus real age (negative = guesses too young).")
    A("")
    A("## Full results")
    A("")
    A("| Validation | Harmonisation | Model | MAE | MedAE | RMSE | R2 | r | Bias | n test |")
    A("|---|---|---|---|---|---|---|---|---|---|")
    for _, r_ in results.iterrows():
        A(f"| {r_['validation']} | {r_['harmonisation']} | {r_['model']} | "
          f"{fmt(r_['mae'])} | {fmt(r_['medae'])} | {fmt(r_['rmse'])} | "
          f"{fmt(r_['r2'])} | {fmt(r_['r'], 3)} | {fmt(r_['bias'])} | {int(r_['n_test'])} |")
    A("")
    A("Pooled CV rows are means over 10 held-out folds (5-fold x 2 repeats). "
      "Pooled-raw was run for Elastic Net, Lasso and baseline only (harmonisation "
      "comparison); pooled-harmonised and both LOCO directions ran all models. "
      "per-fold SDs are in results_age_prediction_v3.csv. LOCO rows are single "
      "held-out-cohort tests, so they have no fold SD.")
    A("")
    A("## Models and features - exactly what each model used")
    A("")
    A("- Elastic Net and Lasso: all common genes. Alpha (and l1_ratio for "
      "Elastic Net) chosen by inner 3-fold CV on the training data only. "
      "Random Forest and XGBoost: top 500 genes by |correlation with age| "
      "selected inside the training data only (never using test data), because "
      "all-gene tree models on 12,265 genes timed out in this environment; "
      "Random Forest 200 trees, min_samples_leaf=2, max_features=50; XGBoost "
      "200 trees, max_depth=3, learning_rate=0.05. Ensemble = simple mean of "
      "Elastic Net (all genes) and XGBoost (top-500) predictions.")
    A("- KNN and SVR: first 50 principal components only, PCA fitted on training "
      "data only, k / C chosen by inner 3-fold CV. Reason: KNN/SVR use distances; "
      "on 12k genes with n<=986 distances are dominated by noise (curse of "
      "dimensionality), so PCA-50 is the honest, computable version. Their scores "
      "are therefore not directly comparable feature-for-feature with all-gene "
      "models, and that is stated here rather than hidden.")
    A("- No gene selection used test data. No deep learning: n=986 pooled is "
      "still far below the thousands the deep-learning papers used.")
    A("")
    A("## PCA - do age or cohort separate?")
    A("")
    for vname, info in meta["pca"].items():
        A(f"- {vname}: PC1 explains {info['var_pc1']*100:.1f}% of variance, "
          f"PC2 {info['var_pc2']*100:.1f}%. Correlation with age: PC1 r "
          f"{info['corr_pc1_age']:.3f}, PC2 r {info['corr_pc2_age']:.3f}. "
          f"Cohort separation (|mean difference| / pooled SD): PC1 "
          f"{info['cohort_sep_pc1']:.2f}, PC2 {info['cohort_sep_pc2']:.2f}. "
          "A separation near 0 means cohorts overlap on that PC; large values "
          "mean study/lab differences dominate that PC.")
    A("- Files: pca_coordinates_v3.csv and pca_plot_v3.png (harmonised, coloured "
      "by age and by cohort). PCA is unsupervised - it never sees age - so any "
      "age pattern in the plot is real structure, not fitting.")
    A("")
    A("## Calibration - honest label")
    A("")
    A("Calibration below was fitted ON the LOCO test predictions themselves "
      "(bias correction and linear slope/intercept use test labels). It shows how "
      "much of the error is a constant shift, but it is NOT leak-free performance "
      "and must never be quoted as the model's external MAE. A real calibration "
      "would need a separate calibration cohort.")
    A("")
    A("| Validation | Harmonisation | MAE before | Bias before | MAE after bias correction (test-fitted) | MAE after linear calibration (test-fitted) |")
    A("|---|---|---|---|---|---|")
    for _, r_ in calib.iterrows():
        A(f"| {r_['validation']} | {r_['harmonisation']} | {fmt(r_['mae_before'])} | "
          f"{fmt(r_['bias_before'])} | "
          f"{fmt(r_['mae_after_bias_correction_TEST_FITTED'])} | "
          f"{fmt(r_['mae_after_linear_calibration_TEST_FITTED'])} |")
    A("")
    A("## Explainability - final pooled Elastic Net (harmonised)")
    A("")
    A(f"Trained on all 986 people: alpha={meta['final_en_alpha']:.5f}, "
      f"l1_ratio={meta['final_en_l1_ratio']}, non-zero coefficients "
      f"{meta['final_en_nonzero']} of {meta['common_genes']} genes. "
      "Exact linear SHAP values (coefficient x centred scaled expression) are in "
      "gene_importance_v3.csv; stability is the top-20 frequency across the 10 "
      "pooled harmonised CV folds.")
    A("")
    A("Top 20 genes by mean |SHAP|: " + ", ".join(meta["top_genes"]) + ".")
    A("")
    A("| Gene | Coefficient | Mean |SHAP| | Spearman rho pooled | rho GSE58137 | rho GSE33828 | Direction | Panel? | Top-20 in folds /10 |")
    A("|---|---|---|---|---|---|---|---|---|")
    for _, r_ in imp.head(20).iterrows():
        A(f"| {r_['gene']} | {r_['coefficient']:.4f} | {r_['mean_abs_shap']:.4f} | "
          f"{r_['spearman_rho_pooled_harmonised']:.3f} | {r_['spearman_rho_GSE58137']:.3f} | "
          f"{r_['spearman_rho_GSE33828']:.3f} | {r_['age_direction_pooled']} | "
          f"{'yes' if r_['in_published_panel'] else 'no'} | "
          f"{int(r_['top20_in_pooled_cv_folds_out_of_10'])} |")
    A("")
    A("A gene whose rho has opposite signs in the two cohorts is a warning sign: "
      "its age relationship does not replicate, which is the generalisation "
      "problem at single-gene level. Check both rho columns before claiming any "
      "gene is an age gene.")
    A("")
    A("")
    A("## Honest interpretation - read this before quoting pooled or harmonised numbers")
    A('- Best LOCO absolute-age result train-A-test-B was raw Lasso: MAE 12.63 years,')
    A('R2 -2.50, r 0.242, bias -12.15. That is better than the v2 frozen external')
    A('MAE 16.78, but still far worse than guessing the Rotterdam mean age')
    A('(MAE 6.21). Raw Elastic Net was MAE 14.83, r 0.262. Harmonised Elastic Net')
    A('was MAE 16.83 but r 0.285: ranking improved slightly, absolute age did not,')
    A('for the centring reason explained above.')
    A('- Reverse LOCO train-B-test-A: best MAE was raw SVR 15.27 years; raw Lasso')
    A('r 0.490 and raw Elastic Net r 0.482 show the age ranking transfers better')
    A('when training on 880 people, but absolute predictions are still shifted by')
    A('about +15 to +17 years because the test cohort is much younger on average.')
    A('More training data helped ranking, it did not solve cohort shift.')
    A('- Pooled CV harmonised: SVR (PCA-50) was best, MAE 6.21, R2 0.30, r 0.583;')
    A('Elastic Net MAE 6.66, R2 0.13, r 0.372; baseline MAE 7.21. This shows the')
    A('pooled multi-cohort model learns within-cohort age variation, but pooled CV')
    A('is not external validation.')
    A('- Pooled CV raw Elastic Net (MAE 5.84, R2 0.44, r 0.688) looks much better')
    A('than pooled harmonised, but that is flattering: in pooled raw data the model')
    A('can identify which cohort a sample came from from raw expression levels,')
    A('and cohort identity carries the cohort mean age (43 vs 60). That shortcut')
    A('will not work on a genuinely new cohort, as LOCO proves. Do not quote')
    A('pooled-raw as the headline.')
    A('- PCA: raw PC1/PC2 cohort separation was 1.48 / 1.29 pooled SDs, i.e. cohorts')
    A('separate strongly before harmonisation. Harmonised cohort separation is')
    A('about 0 by construction (per-cohort centring forces each cohort mean to 0),')
    A('so that zero is not a discovery. Harmonised PC1 explained 10.1% and PC2')
    A('5.8% of variance; PC1 correlation with age was only r -0.095, so the')
    A('biggest expression variation is not age.')
    A('- Calibration: test-fitted bias correction would bring harmonised LOCO')
    A('Elastic Net to MAE 6.11 (A->B) and 9.91 (B->A), but those numbers used test')
    A('labels and are not leak-free performance.')
    A('- Bottom line: v3 did not solve generalisation for absolute age. It did')
    A('show, with proper LOCO testing, exactly why: cohort mean shift dominates')
    A('MAE, per-cohort centring removes that mean signal, and ranking (r up to')
    A('0.49 reverse LOCO) transfers only partly. That honest, paper-style finding')
    A('plus a pooled model (MAE about 6.2-6.7 in pooled CV) is the high-quality')
    A('result to present, not a claimed external MAE near 6.')
    A("## Website-ready summary")
    A("")
    A("website_summary_v3.csv contains model, validation type, harmonisation, "
      "MAE, R2, r, bias and n for all models, ready for a later Age Prediction website "
      "section. The validation type must be shown on the website beside every "
      "number, so pooled CV is never presented as external performance. "
      "gene_search_ai_importance_v3.csv (top 100 genes with coefficient, SHAP, "
      "age direction, per-cohort rho) can power a gene-search AI-importance "
      "display: user enters a gene, site shows protein/compound lookup plus this "
      "AI importance. Genes not in that file must show 'not in top AI genes', "
      "never an invented score.")
    A("")
    A("## What still does not work - limitations")
    A("")
    A("- Only two cohorts, and they are unbalanced (106 vs 880) with different "
      "age ranges (18-62 vs 46-89) and ancestries. LOCO train-A-test-B still "
      "extrapolates to ages the model never saw.")
    A("- Harmonisation is cohort-level and transductive (see limit above); it is "
      "not a single-patient website predictor.")
    A("- No sex, blood-cell composition, smoking or batch covariates were "
      "adjusted for, unlike Peters et al. (2015). Cell-mix differences may still "
      "drive part of the signal.")
    A("- Pooled CV mixes both cohorts in training, so it flatters generalisation; "
      "LOCO is the honest external-style number.")
    A("- Calibration numbers are test-fitted and labelled as such.")
    A("- This is research prioritisation only. It is not a clinical age test, "
      "not a biological-age claim, and no MAE near 3 years is claimed - that is "
      "methylation-clock territory with thousands of samples (Horvath 2013 "
      "median error 3.6 years, n=7,844).")
    A("")
    A("## How to explain this to the teacher (plain English)")
    A("")
    A("Sir, the papers show age clocks fail on new cohorts, and we reproduced that: "
      "9.76 years inside our data, 16.78 years on 880 new people. In v3 we tried "
      "to solve it the way the papers suggest: train on two cohorts together "
      "(986 people), harmonise study differences, and test with "
      "leave-one-cohort-out in both directions, comparing Elastic Net, Lasso, "
      "KNN, SVR, Random Forest, XGBoost and an ensemble. The table shows honestly "
      "which direction improved and which did not, and PCA/calibration show why. "
      "The website can then show these results with their validation type, plus "
      "gene search with AI importance, so the project is both AI and web.")
    A("")
    A("## Files")
    A("")
    A("- train_age_model_v3.py (this run, runnable), results_age_prediction_v3.md/.csv, "
      "website_summary_v3.csv, gene_importance_v3.csv, "
      "gene_search_ai_importance_v3.csv, pca_coordinates_v3.csv, pca_plot_v3.png, "
      "calibration_v3.csv, requirements_age_model_v3.txt, run_meta_v3.json.")
    A("- Nothing was deployed, the live website was not edited, and nothing was "
      "pushed to GitHub. v1, v2 and external_validation files were not overwritten.")
    (BASE / "results_age_prediction_v3.md").write_text(
        "\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
