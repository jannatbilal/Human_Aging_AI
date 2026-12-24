#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Human_Aging_AI step 3: protein sequence feature engineering.

AAC (20), DPC (400), reduced-alphabet 3-mer (125), physicochemical summaries.
Sequences are fetched from UniProt REST for the 100 candidate genes already on
the website, cached locally, and never invented. Missing = blank / documented.

Run (Windows-safe, UTF-8):
  py train_protein_features.py
Optional offline rerun after first download:
  py train_protein_features.py --offline
"""
from __future__ import annotations

import argparse
import itertools
import json
import math
import re
import time
import warnings
warnings.filterwarnings("ignore", category=FutureWarning)
from pathlib import Path

import numpy as np
import pandas as pd
import requests
from scipy.stats import mannwhitneyu
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, balanced_accuracy_score, f1_score, roc_auc_score
from sklearn.model_selection import RepeatedStratifiedKFold
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parent
GENE_FILE = PROJECT / "age_prediction" / "data" / "genes_for_compound_analysis.csv"
CACHE = HERE / "uniprot_sequences_cache.json"
AA = list("ACDEFGHIKLMNPQRSTVWY")
# Reduced alphabet for 3-mers: 5 classes -> 125 features (manageable at n~95)
CLASSES = {
    "H": set("AVILMFYW"),  # hydrophobic / aromatic
    "P": set("STNQC"),     # polar
    "+": set("KRH"),       # positive
    "-": set("DE"),        # negative
    "S": set("GP"),        # special (glycine/proline)
}
CLASS_OF = {a: c for c, members in CLASSES.items() for a in members}
CLASS_LETTERS = list(CLASSES.keys())  # H P + - S ; names below are CSV-safe
CLASS_NAMES = {"H": "HYD", "P": "POL", "+": "POS", "-": "NEG", "S": "SPE"}
# Kyte-Doolittle hydropathy
KD = {"A":1.8,"R":-4.5,"N":-3.5,"D":-3.5,"C":2.5,"Q":-3.5,"E":-3.5,"G":-0.4,
      "H":-3.2,"I":4.5,"L":3.8,"K":-3.9,"M":1.9,"F":2.8,"P":-1.6,"S":-0.8,
      "T":-0.7,"W":-0.9,"Y":-1.3,"V":4.2}
# Average residue masses (Da, after water loss) + water, for approx MW check
RESIDUE_MASS = {"A":71.08,"R":156.19,"N":114.10,"D":115.09,"C":103.14,"Q":128.13,
                "E":129.12,"G":57.05,"H":137.14,"I":113.16,"L":113.16,"K":128.17,
                "M":131.19,"F":147.18,"P":97.12,"S":87.08,"T":101.11,"W":186.21,
                "Y":163.18,"V":99.13}
# Simple pKa set for approximate pI by bisection (documented approximation)
PKA_POS = {"Nterm": 7.5, "K": 10.5, "R": 12.5, "H": 6.0}
PKA_NEG = {"Cterm": 3.5, "D": 3.9, "E": 4.3, "C": 8.3, "Y": 10.1}


def clean_seq(seq: str) -> str:
    return re.sub(r"[^A-Z]", "", (seq or "").upper())


def approx_pi(seq: str) -> float:
    counts = {a: seq.count(a) for a in AA}
    def charge(ph: float) -> float:
        pos = 1.0 / (1.0 + 10 ** (ph - PKA_POS["Nterm"]))
        for a in "KRH":
            pos += counts[a] / (1.0 + 10 ** (ph - PKA_POS[a]))
        neg = 1.0 / (1.0 + 10 ** (PKA_NEG["Cterm"] - ph))
        for a in "DECY":
            neg += counts[a] / (1.0 + 10 ** (PKA_NEG[a] - ph))
        return pos - neg
    lo, hi = 0.0, 14.0
    for _ in range(60):
        mid = (lo + hi) / 2
        if charge(mid) > 0:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def protein_name(entry: dict) -> str:
    desc = entry.get("proteinDescription", {}) or {}
    for key in ("recommendedName", "submissionNames"):
        v = desc.get(key)
        if isinstance(v, dict):
            fn = v.get("fullName", {})
            if isinstance(fn, dict) and fn.get("value"):
                return fn["value"]
        if isinstance(v, list) and v:
            fn = v[0].get("fullName", {})
            if isinstance(fn, dict) and fn.get("value"):
                return fn["value"]
    return ""


def gene_names(entry: dict):
    primary, synonyms = "", []
    for g in entry.get("genes", []) or []:
        gn = (g.get("geneName") or {}).get("value", "")
        if gn and not primary:
            primary = gn
        for s in g.get("synonyms", []) or []:
            if s.get("value"):
                synonyms.append(s["value"])
    return primary, synonyms


def refseq_xrefs(entry: dict):
    out = []
    for x in entry.get("uniProtKBCrossReferences", []) or []:
        if x.get("database") == "RefSeq" and x.get("id"):
            out.append(x["id"])
    return out


def fetch_uniprot(symbol: str, reviewed_only: bool):
    query = f'gene_exact:{symbol} AND organism_id:9606'
    if reviewed_only:
        query += " AND reviewed:true"
    r = requests.get(
        "https://rest.uniprot.org/uniprotkb/search",
        params={
            "query": query,
            "fields": "accession,id,gene_names,protein_name,length,mass,sequence,xref_refseq",
            "format": "json",
            "size": 25,
        },
        timeout=60,
    )
    r.raise_for_status()
    return r.json().get("results", []), r.url


def choose_entry(symbol: str, refseq: str, entries: list):
    """Rank candidates; never accept a non-exact gene-name match."""
    scored = []
    for e in entries:
        primary, synonyms = gene_names(e)
        seq = clean_seq((e.get("sequence") or {}).get("value", ""))
        if not seq:
            continue
        exact_primary = primary.upper() == symbol.upper()
        exact_syn = symbol.upper() in [s.upper() for s in synonyms]
        if not (exact_primary or exact_syn):
            continue
        xrefs = refseq_xrefs(e)
        refseq_match = bool(refseq) and refseq in xrefs
        reviewed = "reviewed" in (e.get("entryType") or "").lower()
        score = (4 if refseq_match else 0) + (2 if exact_primary else 0) + (1 if reviewed else 0)
        status = []
        status.append("reviewed" if reviewed else "unreviewed")
        status.append("primary_gene_exact" if exact_primary else "synonym_exact_primary=" + primary)
        if refseq_match:
            status.append("refseq_xref_match")
        elif refseq:
            status.append("refseq_xref_no_match")
        scored.append((score, e, ";".join(status), primary, synonyms, xrefs))
    if not scored:
        return None
    scored.sort(key=lambda t: (-t[0], t[1].get("primaryAccession", "")))
    return scored[0]


def get_sequences(genes: pd.DataFrame, offline: bool) -> list[dict]:
    cache = {}
    if CACHE.exists():
        cache = json.loads(CACHE.read_text(encoding="utf-8"))
    rows = []
    for _, g in genes.iterrows():
        symbol = str(g["Symbol"]).strip()
        refseq = "" if pd.isna(g.get("Protein_Product")) else str(g["Protein_Product"]).strip()
        if symbol in cache and cache[symbol].get("_complete"):
            rows.append(cache[symbol])
            continue
        if offline:
            row = {"gene": symbol, "refseq_project": refseq, "mapping_status": "missing_offline_no_cache",
                   "uniprot_accession": "", "sequence": "", "_complete": True}
            rows.append(row); cache[symbol] = row; continue
        chosen, url_used, errors = None, "", []
        for reviewed_only in (True, False):
            try:
                entries, url_used = fetch_uniprot(symbol, reviewed_only)
            except Exception as exc:  # network failure documented, not hidden
                errors.append(f"{type(exc).__name__}: {exc}")
                continue
            chosen = choose_entry(symbol, refseq, entries)
            if chosen:
                break
            time.sleep(0.15)
        if chosen is None:
            row = {"gene": symbol, "refseq_project": refseq,
                   "mapping_status": "missing_no_exact_uniprot_sequence" + (";errors=" + "|".join(errors) if errors else ""),
                   "uniprot_accession": "", "uniprot_id": "", "primary_gene_uniprot": "",
                   "protein_name": "", "sequence": "", "sequence_length": "",
                   "uniprot_mass_da": "", "source_url": url_used, "entry_url": "",
                   "refseq_xrefs_uniprot": "", "_complete": True}
        else:
            _, e, status, primary, synonyms, xrefs = chosen
            acc = e.get("primaryAccession", "")
            seq = clean_seq((e.get("sequence") or {}).get("value", ""))
            row = {"gene": symbol, "refseq_project": refseq, "mapping_status": status,
                   "uniprot_accession": acc, "uniprot_id": e.get("uniProtkbId", ""),
                   "primary_gene_uniprot": primary,
                   "synonyms_uniprot": ";".join(synonyms),
                   "protein_name": protein_name(e), "sequence": seq,
                   "sequence_length": len(seq),
                   "uniprot_mass_da": (e.get("sequence") or {}).get("molWeight", ""),
                   "source_url": url_used,
                   "entry_url": f"https://www.uniprot.org/uniprotkb/{acc}/entry" if acc else "",
                   "refseq_xrefs_uniprot": ";".join(xrefs), "_complete": True}
        rows.append(row); cache[symbol] = row
        CACHE.write_text(json.dumps(cache, indent=1), encoding="utf-8")
        print(f"{symbol}: {row['mapping_status']} {row.get('uniprot_accession','')} len={row.get('sequence_length','')}")
    return rows


def features_for(seq: str) -> dict:
    seq = clean_seq(seq)
    # Keep only standard 20 AA for composition denominators; report others separately
    std = [a for a in seq if a in AA]
    n = len(std)
    feats = {}
    counts = {a: std.count(a) for a in AA}
    for a in AA:
        feats[f"AAC_{a}"] = counts[a] / n if n else np.nan
    pairs = list(zip(std, std[1:]))
    pair_counts = {}
    for a, b in pairs:
        pair_counts[a + b] = pair_counts.get(a + b, 0) + 1
    for a, b in itertools.product(AA, repeat=2):
        feats[f"DPC_{a}{b}"] = pair_counts.get(a + b, 0) / len(pairs) if pairs else np.nan
    mapped = [CLASS_OF[a] for a in std]
    triples = list(zip(mapped, mapped[1:], mapped[2:]))
    tri_counts = {}
    for t in triples:
        k = "".join(t); tri_counts[k] = tri_counts.get(k, 0) + 1
    for t in itertools.product(CLASS_LETTERS, repeat=3):
        name = "KMER3_" + "_".join(CLASS_NAMES[c] for c in t)
        feats[name] = tri_counts.get("".join(t), 0) / len(triples) if triples else np.nan
    feats["phys_length"] = len(seq)
    feats["phys_length_standard_aa"] = n
    feats["phys_nonstandard_aa_count"] = len(seq) - n
    feats["phys_mw_approx_da"] = sum(RESIDUE_MASS[a] for a in std) + 18.015 if n else np.nan
    feats["phys_gravy"] = float(np.mean([KD[a] for a in std])) if n else np.nan
    feats["phys_aromatic_fraction_FWY"] = sum(counts[a] for a in "FWY") / n if n else np.nan
    feats["phys_positive_fraction_KRH"] = sum(counts[a] for a in "KRH") / n if n else np.nan
    feats["phys_negative_fraction_DE"] = sum(counts[a] for a in "DE") / n if n else np.nan
    feats["phys_hydrophobic_fraction_AVILMFYW"] = sum(counts[a] for a in "AVILMFYW") / n if n else np.nan
    feats["phys_pi_approx"] = approx_pi("".join(std)) if n else np.nan
    return feats


def bh_fdr(pvals):
    p = np.asarray(pvals, dtype=float); n = len(p)
    order = np.argsort(p); ranked = p[order] * n / (np.arange(n) + 1)
    ranked = np.minimum.accumulate(ranked[::-1])[::-1]
    out = np.empty(n); out[order] = np.minimum(ranked, 1.0)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--offline", action="store_true", help="use cache only, no UniProt requests")
    args = ap.parse_args()
    genes = pd.read_csv(GENE_FILE, encoding="utf-8")
    assert len(genes) == 100 and genes["Symbol"].nunique() == 100, "expected 100 candidate genes"
    assert "FOXO3" not in set(genes["Symbol"]), "FOXO3 must not be added"
    seq_rows = get_sequences(genes, offline=args.offline)
    seq_df = pd.DataFrame(seq_rows)
    meta = genes.rename(columns={"Symbol": "gene"}).merge(seq_df, on="gene", how="left", suffixes=("", "_seq"))
    meta.to_csv(HERE / "protein_sequences.csv", index=False, encoding="utf-8")

    have = meta[meta["sequence"].fillna("").astype(str).str.len() > 0].copy()
    feat_rows = []
    for _, r in have.iterrows():
        f = features_for(r["sequence"]); f["gene"] = r["gene"]; feat_rows.append(f)
    feats = pd.DataFrame(feat_rows).set_index("gene")
    feats.to_csv(HERE / "protein_features_matrix.csv", encoding="utf-8")
    data = have.set_index("gene").join(feats)
    data["direction"] = np.where(data["age_association"].str.contains("Increases", case=False), 1, 0)
    # 1 = increases with age, 0 = decreases

    # --- EDA: increasing vs decreasing, AAC + DPC ---
    eda = []
    for col in [c for c in feats.columns if c.startswith(("AAC_", "DPC_"))]:
        a = data.loc[data.direction == 1, col].dropna(); b = data.loc[data.direction == 0, col].dropna()
        if a.nunique() <= 1 and b.nunique() <= 1:
            continue
        try:
            u, p = mannwhitneyu(a, b, alternative="two-sided")
            r_rb = 2 * u / (len(a) * len(b)) - 1  # rank-biserial, + = higher in increasing
        except Exception:
            p, r_rb = np.nan, np.nan
        eda.append({"feature": col, "n_increasing": len(a), "n_decreasing": len(b),
                    "median_increasing": a.median(), "median_decreasing": b.median(),
                    "median_difference_inc_minus_dec": a.median() - b.median(),
                    "mean_increasing": a.mean(), "mean_decreasing": b.mean(),
                    "rank_biserial_effect": r_rb, "mannwhitney_p": p})
    eda_df = pd.DataFrame(eda)
    eda_df["bh_fdr_q"] = bh_fdr(eda_df["mannwhitney_p"].fillna(1.0))
    eda_df = eda_df.sort_values("mannwhitney_p")
    eda_df.to_csv(HERE / "eda_aac_dpc_by_direction.csv", index=False, encoding="utf-8")

    # Significant (n=2) vs exploratory: descriptive only, no p-value claim
    sig = data[data["significance"] == "Statistically significant"]
    sig_rows = []
    for _, r in sig.iterrows():
        top_aac = sorted([(a, r[f"AAC_{a}"]) for a in AA], key=lambda x: -x[1])[:5]
        sig_rows.append({"gene": r.name, "direction": r["age_association"], "length": r["phys_length"],
                         "gravy": r["phys_gravy"], "pi_approx": r["phys_pi_approx"],
                         "top_aac": "; ".join(f"{a} {v:.3f}" for a, v in top_aac)})
    pd.DataFrame(sig_rows).to_csv(HERE / "significant_genes_descriptive.csv", index=False, encoding="utf-8")

    # --- Classifier: direction from protein features, repeated CV ---
    feature_sets = {
        "AAC+phys": [c for c in feats.columns if c.startswith("AAC_") or c.startswith("phys_")],
        "AAC+DPC+KMER3+phys": list(feats.columns),
    }
    models = {
        "LogisticRegression": lambda: make_pipeline(StandardScaler(), LogisticRegression(max_iter=2000, C=1.0)),
        "RandomForest": lambda: RandomForestClassifier(n_estimators=400, random_state=42, n_jobs=-1, min_samples_leaf=2),
        "SVM_RBF": lambda: make_pipeline(StandardScaler(), SVC(C=1.0, gamma="scale", probability=True, random_state=42)),
        "KNN_k5": lambda: make_pipeline(StandardScaler(), KNeighborsClassifier(n_neighbors=5)),
    }
    y = data["direction"].astype(int).values
    majority = max(y.mean(), 1 - y.mean())
    cv = RepeatedStratifiedKFold(n_splits=5, n_repeats=10, random_state=42)
    results, oof_store = [], {}
    for fs_name, cols in feature_sets.items():
        X = data[cols].astype(float).values
        for model_name, make in models.items():
            fold = []
            oof = np.full(len(y), np.nan); oof_n = np.zeros(len(y))
            for tr, te in cv.split(X, y):
                m = make(); m.fit(X[tr], y[tr])
                prob = m.predict_proba(X[te])[:, 1]; pred = (prob >= 0.5).astype(int)
                fold.append({
                    "accuracy": accuracy_score(y[te], pred),
                    "balanced_accuracy": balanced_accuracy_score(y[te], pred),
                    "roc_auc": roc_auc_score(y[te], prob),
                    "f1": f1_score(y[te], pred, zero_division=0),
                })
                # accumulate out-of-fold probs (each sample seen 10x across repeats)
                oof[te] = np.nansum(np.vstack([oof[te], prob]), axis=0); oof_n[te] += 1
            oof = oof / np.maximum(oof_n, 1)
            oof_store[(fs_name, model_name)] = oof
            fdf = pd.DataFrame(fold)
            row = {"feature_set": fs_name, "n_features": len(cols), "model": model_name,
                   "n_proteins": len(y), "n_increasing": int(y.sum()), "n_decreasing": int((1-y).sum()),
                   "majority_baseline_accuracy": majority, "cv": "RepeatedStratifiedKFold 5x10, random_state=42"}
            for metric in fdf.columns:
                row[f"{metric}_mean"] = fdf[metric].mean(); row[f"{metric}_sd"] = fdf[metric].std()
            results.append(row)
            print(fs_name, model_name, {k: round(row[k], 3) for k in row if k.endswith("_mean")})
    res_df = pd.DataFrame(results)
    res_df.to_csv(HERE / "classifier_results_direction.csv", index=False, encoding="utf-8")

    # Website-ready per-gene table; prediction = OOF from AAC+phys Logistic (interpretable, low-dim)
    # Also include best-AUC model OOF for transparency in report, but website column is fixed a priori.
    web_prob = oof_store[("AAC+phys", "LogisticRegression")]
    prob_map = dict(zip(data.index, web_prob))
    web_rows = []
    for _, r in meta.iterrows():
        gene = r["gene"]
        if gene in data.index:
            d = data.loc[gene]
            top_aac = sorted([(a, d[f"AAC_{a}"]) for a in AA], key=lambda x: -x[1])[:5]
            dpc_cols = [c for c in feats.columns if c.startswith("DPC_")]
            top_dpc = sorted([(c[4:], d[c]) for c in dpc_cols], key=lambda x: -x[1])[:5]
            prob = float(prob_map[gene])
            web_rows.append({
                "gene": gene, "age_association": r["age_association"],
                "spearman_correlation": r["spearman_correlation"], "adjusted_p_value": r["adjusted_p_value"],
                "significance": r["significance"], "refseq_project": r.get("refseq_project", ""),
                "uniprot_accession": r.get("uniprot_accession", ""), "protein_name": r.get("protein_name", ""),
                "primary_gene_uniprot": r.get("primary_gene_uniprot", ""), "mapping_status": r.get("mapping_status", ""),
                "sequence_length": int(d["phys_length"]), "mw_approx_da": round(float(d["phys_mw_approx_da"]), 1),
                "gravy": round(float(d["phys_gravy"]), 3), "pi_approx": round(float(d["phys_pi_approx"]), 2),
                "top_aac_residues": "; ".join(f"{a} {v:.1%}" for a, v in top_aac),
                "top_dipeptides": "; ".join(f"{a} {v:.1%}" for a, v in top_dpc),
                "classifier_oof_prob_increasing": round(prob, 3),
                "classifier_oof_prediction": "Increases with age" if prob >= 0.5 else "Decreases with age",
                "classifier_note": "AAC+phys Logistic Regression, repeated-CV out-of-fold; research prioritization only",
                "uniprot_entry_url": r.get("entry_url", ""),
            })
        else:
            web_rows.append({
                "gene": gene, "age_association": r["age_association"],
                "spearman_correlation": r["spearman_correlation"], "adjusted_p_value": r["adjusted_p_value"],
                "significance": r["significance"], "refseq_project": r.get("refseq_project", ""),
                "uniprot_accession": "", "protein_name": "", "primary_gene_uniprot": "",
                "mapping_status": r.get("mapping_status", ""), "sequence_length": "",
                "mw_approx_da": "", "gravy": "", "pi_approx": "", "top_aac_residues": "",
                "top_dipeptides": "", "classifier_oof_prob_increasing": "",
                "classifier_oof_prediction": "", "classifier_note": "No verified UniProt sequence; left blank, not invented",
                "uniprot_entry_url": "",
            })
    web_df = pd.DataFrame(web_rows)
    web_df.to_csv(HERE / "website_gene_protein_features.csv", index=False, encoding="utf-8")

    # Sensitivity: exclude 9 synonym-mapped proteins (renamed/pseudogene/lncRNA primaries)
    sens_data = data[~data["mapping_status"].str.contains("synonym_exact", na=False)]
    sens_rows = []
    if len(sens_data) >= 40:
        ys = sens_data["direction"].astype(int).values
        for fs_name, cols in feature_sets.items():
            Xs = sens_data[cols].astype(float).values
            for model_name in ("LogisticRegression", "RandomForest"):
                fold = []
                for tr, te in cv.split(Xs, ys):
                    m = models[model_name](); m.fit(Xs[tr], ys[tr])
                    prob = m.predict_proba(Xs[te])[:, 1]; pred = (prob >= 0.5).astype(int)
                    fold.append({"accuracy": accuracy_score(ys[te], pred),
                                 "balanced_accuracy": balanced_accuracy_score(ys[te], pred),
                                 "roc_auc": roc_auc_score(ys[te], prob),
                                 "f1": f1_score(ys[te], pred, zero_division=0)})
                fdf = pd.DataFrame(fold)
                row = {"subset": "primary_gene_exact_only_excluding_synonym_mappings",
                       "feature_set": fs_name, "model": model_name, "n_proteins": len(ys),
                       "n_increasing": int(ys.sum()), "n_decreasing": int((1-ys).sum())}
                for metric in fdf.columns:
                    row[f"{metric}_mean"] = fdf[metric].mean(); row[f"{metric}_sd"] = fdf[metric].std()
                sens_rows.append(row); print("sensitivity", fs_name, model_name, round(row["roc_auc_mean"],3))
    pd.DataFrame(sens_rows).to_csv(HERE / "classifier_sensitivity_primary_only.csv", index=False, encoding="utf-8")

    summary = {
        "n_candidate_genes": int(len(meta)), "n_with_sequence": int(len(have)),
        "n_missing": int(len(meta) - len(have)),
        "missing_genes": meta.loc[~meta.gene.isin(have["gene"]), "gene"].tolist(),
        "n_increasing_with_sequence": int(y.sum()), "n_decreasing_with_sequence": int((1-y).sum()),
        "feature_dimensions": {k: len(v) for k, v in feature_sets.items()},
        "majority_baseline_accuracy": float(majority),
    }
    (HERE / "run_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2))
    print("DONE")


if __name__ == "__main__":
    main()
