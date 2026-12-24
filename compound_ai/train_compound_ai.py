#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Human_Aging_AI step 4: compound chemical AI (RDKit fingerprints/descriptors, QSAR prioritization).

What it does
------------
1. Reads the existing V3 compound file (95-gene scope, 173 rows; 85 named-compound rows).
   It never edits that file and never invents a SMILES / CID / identifier.
2. Looks up a verified structure for each named compound:
   - ChEMBL ID in the source row  -> ChEMBL API (canonical SMILES + standard InChIKey),
     then PubChem by InChIKey for the CID.
   - PubChem CID in the source row -> PubChem PUG REST by CID.
   - CAS number in the source row  -> PubChem by CAS, checked against PubChem synonyms.
   - Otherwise by name -> PubChem by name, accepted only if the PubChem Title or one of
     its synonyms exactly matches the queried name (normalised). Otherwise the compound
     is left blank as ambiguous/unverified.
   Antibodies, protein ligands, peptides, ADCs and combinations are marked
   not_a_small_molecule and left blank on purpose: a small-molecule QSAR fingerprint
   is not meaningful for them.
3. Downloads DrugAge (Human Ageing Genomic Resources) dataset.zip, aggregates each
   compound's median average-lifespan change across assays, and labels it
   positive if median > +5% (a meaningful extension, not tiny noise), else negative.
   Structures are looked up in PubChem with the same exact-match rule and deduplicated
   by standard InChIKey, so the same compound cannot appear in train and test.
4. RDKit features: Morgan fingerprint (radius 2, 1024 bits) + physicochemical
   descriptors (MolWt, LogP, TPSA, HBD, HBA, rotatable bonds, rings, fraction CSP3,
   QED, Lipinski violations, ...).
5. QSAR models (Logistic Regression, Random Forest, SVM, KNN) on descriptors /
   fingerprints / both, repeated stratified 5-fold CV, scaling inside folds,
   plus a Murcko-scaffold GroupKFold sensitivity check. This predicts
   "chemically resembles compounds that extended lifespan in model organisms".
   It is research prioritization only: NOT proof of efficacy, safety, or
   anti-aging effect in humans.
6. Scores our candidate compounds 0-1 with the best-CV model, adds nearest
   DrugAge neighbour by Tanimoto similarity, and writes a website-ready CSV
   for step 5 (final combined prioritization). Compounds without a verified
   SMILES get a blank AI score with the reason stated.

Run (Windows):
    cd J:\\Human_Aging_AI\\compound_ai
    py -m pip install rdkit scikit-learn pandas numpy
    py train_compound_ai.py
First run needs internet (PubChem / ChEMBL / DrugAge) and takes several minutes
because PubChem asks for at most ~5 requests/second. Responses are cached in
cache/, so later runs are fast; use --offline to rerun from cache only.

All files are written as UTF-8. Nothing is deployed and no existing file is changed.
"""
import argparse, hashlib, io, json, re, sys, time, urllib.error, urllib.parse, urllib.request, zipfile
from pathlib import Path

import numpy as np
import pandas as pd

try:
    from rdkit import Chem, RDLogger
    from rdkit.Chem import AllChem, Crippen, Descriptors, Lipinski, QED, rdMolDescriptors
    from rdkit.Chem.Scaffolds import MurckoScaffold
    from rdkit import DataStructs
    RDLogger.DisableLog("rdApp.*")
    RDKIT_OK = True
except Exception as e:  # pragma: no cover
    RDKIT_OK = False
    RDKIT_ERR = repr(e)

from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, balanced_accuracy_score, f1_score, roc_auc_score
from sklearn.model_selection import GroupKFold, RepeatedStratifiedKFold
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC
from sklearn.calibration import CalibratedClassifierCV

BASE = Path(__file__).resolve().parent
CACHE = BASE / "cache"
V3_CSV = BASE.parent / "compound_prioritization" / "compound_prioritization_v3_all95.csv"
DRUGAGE_URL = "https://genomics.senescence.info/drugs/dataset.zip"
PUBCHEM = "https://pubchem.ncbi.nlm.nih.gov/rest/pug"
CHEMBL = "https://www.ebi.ac.uk/chembl/api/data"
OFFLINE = False

# Biologics / peptides / ADCs / combinations in the V3 list: not small molecules.
NOT_SMALL = {
    "fgf2", "fgf3", "fgf4", "ontuxizumabmorab004",
    "anticlcf1monoclonalantibodyunnamedinabstract", "gsmtx4",
    "erythropoietinepo", "ev3erythropoietinsplicevariantlackingexon3",
    "thrombopoietintpo", "helixbsurfacepeptide", "hbsphelixbsurfacepeptide",
    "p16epoahelixderivedpeptide",
    "iga1fc", "cusatuzumabargx110", "vorsetuzumab", "mdx1411",
    "j87", "j87dxdj87deruxtecanadc", "huth69devcmmae",
    "avenanthramidecdoxorubicincombination",
}


def norm(s):
    return re.sub(r"[^a-z0-9]", "", str(s).lower())


def cache_path(url):
    return CACHE / (hashlib.sha256(url.encode("utf-8")).hexdigest()[:24] + ".json")


def fetch_json(url, throttle=0.0):
    """GET JSON with on-disk cache. Returns None on 404 / offline miss."""
    CACHE.mkdir(parents=True, exist_ok=True)
    cp = cache_path(url)
    if cp.exists():
        return json.loads(cp.read_text(encoding="utf-8"))
    if OFFLINE:
        return None
    if throttle:
        time.sleep(throttle)
    req = urllib.request.Request(url, headers={"User-Agent": "Human_Aging_AI student project (compound QSAR)"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            data = json.loads(r.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        if e.code == 404:
            cp.write_text("null", encoding="utf-8")
            return None
        raise
    cp.write_text(json.dumps(data), encoding="utf-8")
    return data


def pubchem_property(kind, value):
    url = f"{PUBCHEM}/compound/{kind}/{urllib.parse.quote(str(value), safe='')}/property/Title,IsomericSMILES,InChIKey,MolecularFormula/JSON"
    d = fetch_json(url, throttle=0.22)
    if not d:
        return None, url
    props = d.get("PropertyTable", {}).get("Properties", [])
    return (props[0] if props else None), url


def pubchem_synonyms(cid):
    url = f"{PUBCHEM}/compound/cid/{cid}/synonyms/JSON"
    d = fetch_json(url, throttle=0.22)
    if not d:
        return []
    info = d.get("InformationList", {}).get("Information", [])
    return info[0].get("Synonym", []) if info else []


def exact_match(prop, query):
    """Accept a PubChem hit only if Title or a synonym exactly matches the query."""
    if not prop:
        return False
    if norm(prop.get("Title", "")) == norm(query):
        return True
    return any(norm(s) == norm(query) for s in pubchem_synonyms(prop["CID"]))


def name_variants(name):
    out = []
    for v in [name, name.replace("_", " "), re.split(r"\(", name)[0],
              (re.search(r"\(([^)]+)\)", name).group(1) if "(" in name else "")]:
        v = v.strip(" ;,")
        if v and norm(v) not in [norm(x) for x in out]:
            out.append(v)
    return out


def lookup_by_name(name):
    for v in name_variants(name):
        prop, url = pubchem_property("name", v)
        if prop and exact_match(prop, v):
            return prop, url, f"PubChem name exact match: {v}"
    return None, "", "no exact PubChem name/synonym match (ambiguous or absent)"


def lookup_candidate(row):
    """Return dict with verified structure or blank + reason. Never invents."""
    name = str(row["compound_name"]).strip()
    src = str(row.get("compound_id_source", "") or "")
    blank = dict(pubchem_cid="", smiles="", inchikey="", molecular_formula="",
                 structure_source="", structure_source_url="", structure_status="")
    if norm(name) in NOT_SMALL:
        blank["structure_status"] = "not_a_small_molecule (antibody/protein/peptide/ADC/combination); QSAR fingerprint not applicable"
        return blank
    m = re.search(r"CHEMBL\d+", src)
    if m:
        chembl_id = m.group(0)
        url = f"{CHEMBL}/molecule/{chembl_id}.json"
        d = fetch_json(url, throttle=0.1)
        st = (d or {}).get("molecule_structures") or {}
        if st.get("canonical_smiles"):
            out = dict(blank, smiles=st["canonical_smiles"],
                       inchikey=st.get("standard_inchi_key", ""),
                       structure_source=f"ChEMBL {chembl_id}",
                       structure_source_url=f"https://www.ebi.ac.uk/chembl/compound_report_card/{chembl_id}/",
                       structure_status="verified_from_chembl_id_in_source_row")
            if out["inchikey"]:
                prop, _ = pubchem_property("inchikey", out["inchikey"])
                if prop:
                    out["pubchem_cid"] = prop.get("CID", "")
                    out["molecular_formula"] = prop.get("MolecularFormula", "")
            return out
        blank["structure_status"] = f"ChEMBL {chembl_id} returned no structure"
        return blank
    m = re.search(r"PubChem CID\s*(\d+)", src)
    if m:
        prop, url = pubchem_property("cid", m.group(1))
        if prop:
            return dict(blank, pubchem_cid=prop["CID"], smiles=prop.get("SMILES", ""),
                        inchikey=prop.get("InChIKey", ""), molecular_formula=prop.get("MolecularFormula", ""),
                        structure_source=f"PubChem CID {m.group(1)} (in source row)",
                        structure_source_url=f"https://pubchem.ncbi.nlm.nih.gov/compound/{m.group(1)}",
                        structure_status="verified_from_pubchem_cid_in_source_row")
    m = re.search(r"CAS\s*([\d-]+)", src)
    if m:
        prop, url = pubchem_property("name", m.group(1))
        if prop and exact_match(prop, m.group(1)):
            return dict(blank, pubchem_cid=prop["CID"], smiles=prop.get("SMILES", ""),
                        inchikey=prop.get("InChIKey", ""), molecular_formula=prop.get("MolecularFormula", ""),
                        structure_source=f"PubChem via CAS {m.group(1)} (in source row)",
                        structure_source_url=f"https://pubchem.ncbi.nlm.nih.gov/compound/{prop['CID']}",
                        structure_status="verified_from_cas_in_source_row")
        # fall through to name lookup, CAS alone was not conclusive
    prop, url, why = lookup_by_name(name)
    if prop:
        return dict(blank, pubchem_cid=prop["CID"], smiles=prop.get("SMILES", ""),
                    inchikey=prop.get("InChIKey", ""), molecular_formula=prop.get("MolecularFormula", ""),
                    structure_source="PubChem PUG REST",
                    structure_source_url=f"https://pubchem.ncbi.nlm.nih.gov/compound/{prop['CID']}",
                    structure_status=f"verified_{why}")
    blank["structure_status"] = f"unverified: {why}"
    return blank


def load_drugage():
    CACHE.mkdir(parents=True, exist_ok=True)
    zpath = CACHE / "drugage_dataset.zip"
    if not zpath.exists():
        if OFFLINE:
            raise SystemExit("DrugAge zip not in cache and --offline given")
        req = urllib.request.Request(DRUGAGE_URL, headers={"User-Agent": "Human_Aging_AI student project"})
        with urllib.request.urlopen(req, timeout=60) as r:
            zpath.write_bytes(r.read())
    z = zipfile.ZipFile(io.BytesIO(zpath.read_bytes()))
    release = z.read("release.html").decode("utf-8", errors="replace") if "release.html" in z.namelist() else ""
    build = re.search(r"DrugAge Build\s*(\d+)", release)
    df = pd.read_csv(io.BytesIO(z.read("drugage.csv")), encoding="utf-8")
    agg = (df.groupby("compound_name")
             .agg(n_assays=("avg_lifespan_change_percent", "size"),
                  median_avg_lifespan_change_percent=("avg_lifespan_change_percent", "median"),
                  max_avg_lifespan_change_percent=("avg_lifespan_change_percent", "max"),
                  species=("species", lambda s: "; ".join(sorted(set(map(str, s))))),
                  pubmed_ids=("pubmed_id", lambda s: ";".join(sorted(set(map(str, s.dropna().astype(str))))[:8])))
             .reset_index())
    agg = agg.dropna(subset=["median_avg_lifespan_change_percent"])
    agg["label_lifespan_extension_gt5pct"] = (agg["median_avg_lifespan_change_percent"] > 5).astype(int)
    return agg, (build.group(1) if build else "unknown"), len(df)


DESCRIPTOR_NAMES = ["MolWt", "ExactMolWt", "MolLogP", "TPSA", "NumHDonors", "NumHAcceptors",
                    "NumRotatableBonds", "RingCount", "NumAromaticRings", "NumAliphaticRings",
                    "FractionCSP3", "HeavyAtomCount", "NumValenceElectrons", "BertzCT",
                    "MolMR", "LabuteASA", "QED", "LipinskiViolations"]


def features(smiles):
    mol = Chem.MolFromSmiles(smiles) if smiles else None
    if mol is None:
        return None, None, None
    desc = [Descriptors.MolWt(mol), Descriptors.ExactMolWt(mol), Crippen.MolLogP(mol),
            rdMolDescriptors.CalcTPSA(mol), Lipinski.NumHDonors(mol), Lipinski.NumHAcceptors(mol),
            Lipinski.NumRotatableBonds(mol), Lipinski.RingCount(mol),
            Lipinski.NumAromaticRings(mol), Lipinski.NumAliphaticRings(mol),
            Lipinski.FractionCSP3(mol), mol.GetNumHeavyAtoms(),
            Descriptors.NumValenceElectrons(mol), Descriptors.BertzCT(mol),
            Crippen.MolMR(mol), rdMolDescriptors.CalcLabuteASA(mol), QED.qed(mol),
            int(Lipinski.NumHDonors(mol) > 5) + int(Lipinski.NumHAcceptors(mol) > 10)
            + int(Descriptors.MolWt(mol) > 500) + int(Crippen.MolLogP(mol) > 5)]
    fp = AllChem.GetMorganFingerprintAsBitVect(mol, 2, nBits=1024)
    arr = np.zeros(1024, dtype=np.float32)
    DataStructs.ConvertToNumpyArray(fp, arr)
    return np.array(desc, dtype=float), arr, fp


def scaffold(smiles):
    try:
        mol = Chem.MolFromSmiles(smiles)
        sc = MurckoScaffold.GetScaffoldForMol(mol)
        return Chem.MolToSmiles(sc) if sc and sc.GetNumAtoms() else "acyclic_or_none"
    except Exception:
        return "acyclic_or_none"


def make_models():
    return {
        "Logistic Regression": Pipeline([("sc", StandardScaler()),
                                         ("m", LogisticRegression(max_iter=2000, C=1.0))]),
        "Random Forest": RandomForestClassifier(n_estimators=400, min_samples_leaf=2,
                                                n_jobs=-1, random_state=42),
        "SVM RBF": Pipeline([("sc", StandardScaler()), ("m", SVC(C=1.0, gamma="scale"))]),
        "KNN k=5": Pipeline([("sc", StandardScaler()), ("m", KNeighborsClassifier(n_neighbors=5))]),
    }


def cv_scores(X, y, splits):
    rows = {}
    for name, model in make_models().items():
        acc, bacc, auc, f1 = [], [], [], []
        for tr, te in splits:
            from sklearn.base import clone
            m = clone(model).fit(X[tr], y[tr])
            pred = m.predict(X[te])
            score = m.predict_proba(X[te])[:, 1] if hasattr(m, "predict_proba") else m.decision_function(X[te])
            acc.append(accuracy_score(y[te], pred)); bacc.append(balanced_accuracy_score(y[te], pred))
            f1.append(f1_score(y[te], pred, zero_division=0)); auc.append(roc_auc_score(y[te], score))
        rows[name] = dict(accuracy=float(np.mean(acc)), accuracy_sd=float(np.std(acc)),
                          balanced_accuracy=float(np.mean(bacc)), roc_auc=float(np.mean(auc)),
                          roc_auc_sd=float(np.std(auc)), f1=float(np.mean(f1)))
    return rows


def main():
    global OFFLINE
    ap = argparse.ArgumentParser()
    ap.add_argument("--offline", action="store_true", help="use cache only, no network")
    args = ap.parse_args()
    OFFLINE = args.offline
    if not RDKIT_OK:
        print(f"RDKit is NOT available ({RDKIT_ERR}). Install it: py -m pip install rdkit")
        print("No descriptor/fingerprint values will be faked. Stopping.")
        return 2
    BASE.mkdir(parents=True, exist_ok=True)
    print("== 1. Candidate compounds from V3 ==")
    v3 = pd.read_csv(V3_CSV, encoding="utf-8", dtype=str).fillna("")
    named = v3[v3["compound_name"].str.strip() != ""].copy()
    print(f"V3 rows {len(v3)}; named-compound rows {len(named)}; "
          f"unique names {named['compound_name'].str.lower().nunique()}; "
          f"no-evidence rows {(v3['evidence_category']=='No evidence found in checked sources').sum()}")
    recs = []
    for i, (_, r) in enumerate(named.iterrows(), 1):
        s = lookup_candidate(r)
        recs.append({**{k: r[k] for k in ["gene", "compound_name", "compound_id_source",
                                          "evidence_category", "proof_level", "review_status",
                                          "pmid", "doi", "chembl_assay_id", "source_url",
                                          "aging_evidence", "activity_value_if_present"]}, **s})
        if i % 20 == 0:
            print(f"  candidate lookup {i}/{len(named)}")
    cand = pd.DataFrame(recs)
    cand.to_csv(BASE / "compound_smiles_verified.csv", index=False, encoding="utf-8")
    n_smiles = int((cand["smiles"] != "").sum())
    print(f"  verified SMILES rows: {n_smiles}/{len(cand)}")

    print("== 2. DrugAge training compounds ==")
    agg, build, n_entries = load_drugage()
    print(f"DrugAge build {build}: {n_entries} entries, {len(agg)} compounds with median lifespan change; "
          f"label>5%: {int(agg['label_lifespan_extension_gt5pct'].sum())} positive / "
          f"{int((1-agg['label_lifespan_extension_gt5pct']).sum())} negative")
    drecs = []
    for i, (_, r) in enumerate(agg.iterrows(), 1):
        prop, url, why = lookup_by_name(r["compound_name"])
        drecs.append({**r.to_dict(),
                      "pubchem_cid": prop["CID"] if prop else "",
                      "smiles": prop.get("SMILES", "") if prop else "",
                      "inchikey": prop.get("InChIKey", "") if prop else "",
                      "structure_status": f"verified_{why}" if prop else f"unverified: {why}",
                      "structure_source_url": f"https://pubchem.ncbi.nlm.nih.gov/compound/{prop['CID']}" if prop else ""})
        if i % 200 == 0:
            print(f"  DrugAge lookup {i}/{len(agg)}")
    drug = pd.DataFrame(drecs)
    drug = drug[drug["smiles"] != ""].copy()
    before = len(drug)
    drug = drug.sort_values("n_assays", ascending=False).drop_duplicates("inchikey", keep="first")
    print(f"  DrugAge with verified SMILES: {before}; after InChIKey dedup: {len(drug)} "
          f"({int(drug['label_lifespan_extension_gt5pct'].sum())} pos / "
          f"{int((1-drug['label_lifespan_extension_gt5pct']).sum())} neg)")
    drug.to_csv(BASE / "drugage_training_compounds.csv", index=False, encoding="utf-8")

    print("== 3. RDKit features ==")
    def feat_frame(df):
        D, F, FPS, keep = [], [], [], []
        for idx, smi in zip(df.index, df["smiles"]):
            d, f, fp = features(smi)
            if d is not None:
                D.append(d); F.append(f); FPS.append(fp); keep.append(idx)
        return keep, np.vstack(D), np.vstack(F), FPS
    dk, Dd, Df, drug_fps = feat_frame(drug)
    drug = drug.loc[dk].reset_index(drop=True)
    y = drug["label_lifespan_extension_gt5pct"].values.astype(int)
    ck, Cd, Cf, cand_fps = feat_frame(cand[cand["smiles"] != ""])
    cand_ok = cand.loc[ck].copy()
    print(f"  descriptors {len(DESCRIPTOR_NAMES)} dims; Morgan fingerprint 1024 bits; "
          f"training matrix {Dd.shape[0]} compounds; candidate scored rows {len(cand_ok)}")
    desc_out = cand_ok[["gene", "compound_name", "pubchem_cid", "inchikey", "smiles"]].copy()
    for j, nm in enumerate(DESCRIPTOR_NAMES):
        desc_out[nm] = Cd[:, j]
    desc_out.to_csv(BASE / "compound_features_descriptors.csv", index=False, encoding="utf-8")

    print("== 4. QSAR cross-validation (repeated stratified 5-fold x4) ==")
    splits = list(RepeatedStratifiedKFold(n_splits=5, n_repeats=4, random_state=42).split(Dd, y))
    majority = max(y.mean(), 1 - y.mean())
    results = []
    feature_sets = {"descriptors (18)": Dd, "Morgan fingerprint (1024)": Df,
                    "descriptors+fingerprint (1042)": np.hstack([Dd, Df])}
    for fs_name, X in feature_sets.items():
        for model_name, m in cv_scores(X, y, splits).items():
            results.append(dict(feature_set=fs_name, model=model_name, **m,
                                majority_baseline_accuracy=float(majority), n_compounds=len(y),
                                n_positive=int(y.sum()), n_negative=int((1-y).sum())))
            print(f"  {fs_name:38s} {model_name:20s} AUC {m['roc_auc']:.3f} acc {m['accuracy']:.3f}")
    res = pd.DataFrame(results).sort_values("roc_auc", ascending=False)
    res.to_csv(BASE / "model_results.csv", index=False, encoding="utf-8")
    best = res.iloc[0]
    print(f"  best: {best['model']} on {best['feature_set']}, AUC {best['roc_auc']:.3f}; "
          f"majority baseline accuracy {majority:.3f}")

    print("== 5. Murcko scaffold GroupKFold sensitivity (best feature set) ==")
    groups = drug["smiles"].map(scaffold).values
    gkf = list(GroupKFold(n_splits=5).split(Dd, y, groups))
    scaf = []
    for model_name, m in cv_scores(feature_sets[best["feature_set"]], y, gkf).items():
        scaf.append(dict(feature_set=best["feature_set"], model=model_name, **m,
                         n_scaffold_groups=int(len(set(groups)))))
        print(f"  scaffold {model_name:20s} AUC {m['roc_auc']:.3f} acc {m['accuracy']:.3f}")
    pd.DataFrame(scaf).to_csv(BASE / "scaffold_split_results.csv", index=False, encoding="utf-8")

    print("== 6. Score candidate compounds + nearest DrugAge neighbour ==")
    Xbest = feature_sets[best["feature_set"]]
    Cbest = {"descriptors (18)": Cd, "Morgan fingerprint (1024)": Cf,
             "descriptors+fingerprint (1042)": np.hstack([Cd, Cf])}[best["feature_set"]]
    final = make_models()[best["model"]]
    if best["model"] == "SVM RBF":
        final = CalibratedClassifierCV(final, cv=5)
    final.fit(Xbest, y)
    scores = final.predict_proba(Cbest)[:, 1]
    drug_keys = set(drug["inchikey"])
    pos_idx = np.where(y == 1)[0]
    sim_rows = []
    for fp in cand_fps:
        sims = np.array(DataStructs.BulkTanimotoSimilarity(fp, drug_fps))
        j = int(np.argmax(sims)); jp = int(pos_idx[np.argmax(sims[pos_idx])])
        sim_rows.append((float(sims[j]), drug.loc[j, "compound_name"], int(y[j]),
                         float(sims[jp]), drug.loc[jp, "compound_name"]))
    cand_ok = cand_ok.assign(
        ai_chemical_score=np.round(scores, 4),
        ai_model=f"{best['model']} on {best['feature_set']}, trained on DrugAge median lifespan change >5%",
        in_drugage_training_set=cand_ok["inchikey"].isin(drug_keys),
        nearest_drugage_compound=[s[1] for s in sim_rows],
        nearest_drugage_tanimoto=[round(s[0], 4) for s in sim_rows],
        nearest_drugage_label_positive=[s[2] for s in sim_rows],
        nearest_positive_drugage_compound=[s[4] for s in sim_rows],
        nearest_positive_tanimoto=[round(s[3], 4) for s in sim_rows])
    for j, nm in enumerate(DESCRIPTOR_NAMES):
        cand_ok[nm] = Cd[:, j]
    website = cand.merge(
        cand_ok[["gene", "compound_name", "ai_chemical_score", "ai_model",
                 "in_drugage_training_set", "nearest_drugage_compound",
                 "nearest_drugage_tanimoto", "nearest_drugage_label_positive",
                 "nearest_positive_drugage_compound", "nearest_positive_tanimoto"]
                + DESCRIPTOR_NAMES],
        on=["gene", "compound_name"], how="left")
    website["ai_score_note"] = np.where(
        website["ai_chemical_score"].notna(),
        "Research prioritization only: chemical similarity to model-organism lifespan-extending compounds. Not efficacy/safety/human proof. Compound remains pending/under review.",
        "Blank: no verified small-molecule SMILES (see structure_status), so no AI chemical score was invented.")
    website = website.sort_values("ai_chemical_score", ascending=False, na_position="last")
    website.to_csv(BASE / "website_compound_ai_scores.csv", index=False, encoding="utf-8")

    print("== 7. Descriptor EDA ==")
    eda = []
    for j, nm in enumerate(DESCRIPTOR_NAMES):
        eda.append(dict(descriptor=nm,
                        drugage_positive_median=float(np.median(Dd[y == 1, j])),
                        drugage_negative_median=float(np.median(Dd[y == 0, j])),
                        candidate_median=float(np.median(Cd[:, j])) if len(Cd) else ""))
    pd.DataFrame(eda).to_csv(BASE / "descriptor_eda.csv", index=False, encoding="utf-8")

    summary = dict(
        v3_rows=int(len(v3)), named_rows=int(len(named)),
        unique_named=int(named["compound_name"].str.lower().nunique()),
        verified_smiles_rows=n_smiles, scored_rows=int(len(cand_ok)),
        not_small_molecule=int(cand["structure_status"].str.startswith("not_a_small").sum()),
        unverified=int(cand["structure_status"].str.startswith("unverified").sum()),
        drugage_build=build, drugage_entries=int(n_entries),
        drugage_compounds_aggregated=int(len(agg)),
        drugage_training_compounds=int(len(drug)),
        drugage_positive=int(y.sum()), drugage_negative=int((1 - y).sum()),
        majority_baseline_accuracy=float(majority),
        best_model=str(best["model"]), best_feature_set=str(best["feature_set"]),
        best_roc_auc=float(best["roc_auc"]), best_accuracy=float(best["accuracy"]),
        descriptor_dims=len(DESCRIPTOR_NAMES), fingerprint_bits=1024)
    (BASE / "run_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    write_report(summary, res, pd.DataFrame(scaf), website, cand)
    (BASE / "requirements_compound_ai.txt").write_text(
        "rdkit\nscikit-learn\npandas\nnumpy\n", encoding="utf-8")
    print("DONE", json.dumps(summary))
    return 0


def write_report(s, res, scaf, website, cand):
    top = website.dropna(subset=["ai_chemical_score"]).head(15)
    top_lines = "\n".join(
        f"| {r.gene} | {r.compound_name} | {r.evidence_category} | {r.ai_chemical_score:.3f} | "
        f"{r.nearest_positive_drugage_compound} ({r.nearest_positive_tanimoto:.2f}) | pending |"
        for r in top.itertuples())
    res_lines = "\n".join(
        f"| {r.feature_set} | {r.model} | {r.accuracy:.3f} | {r.balanced_accuracy:.3f} | "
        f"{r.roc_auc:.3f} | {r.f1:.3f} |" for r in res.itertuples())
    scaf_lines = "\n".join(
        f"| {r.model} | {r.accuracy:.3f} | {r.roc_auc:.3f} |" for r in scaf.itertuples())
    examples = website[website["compound_name"].str.lower().isin(["oridonin", "sanguinarine"])]
    ex_lines = "\n".join(
        f"- **{r.compound_name}** ({r.gene}): CID {r.pubchem_cid}, InChIKey {r.inchikey}, "
        f"MolWt {r.MolWt:.1f}, LogP {r.MolLogP:.2f}, TPSA {r.TPSA:.1f}, "
        f"Lipinski violations {int(r.LipinskiViolations)}, AI score {r.ai_chemical_score:.3f}. "
        f"Aging evidence in V3: {r.aging_evidence}"
        for r in examples.itertuples() if pd.notna(r.ai_chemical_score)) or "- (see website_compound_ai_scores.csv)"
    md = f"""# Step 4 — Compound chemical AI (RDKit fingerprints / descriptors, QSAR prioritization)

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

1. Started from the existing V3 compound file: {s['v3_rows']} rows,
   {s['named_rows']} named-compound rows ({s['unique_named']} unique names),
   54 genes with no compound evidence. No file was overwritten.
2. Verified structures, never invented: ChEMBL ID in the source row first,
   then PubChem CID, then CAS, then PubChem name accepted only on an exact
   Title/synonym match. Result: **{s['verified_smiles_rows']} of {s['named_rows']}
   named rows have a verified SMILES**; {s['not_small_molecule']} are
   antibodies/proteins/peptides/ADCs/combinations (not small molecules, left
   blank on purpose); {s['unverified']} could not be verified unambiguously
   (left blank, reason in `compound_smiles_verified.csv`).
3. Training data: DrugAge build {s['drugage_build']} (Human Ageing Genomic
   Resources, {DRUGAGE_URL}), {s['drugage_entries']} assay entries aggregated
   to {s['drugage_compounds_aggregated']} compounds. Label = median average
   lifespan change across assays **> +5%** (positive) vs ≤ +5% (negative).
   After verified-SMILES lookup and deduplication by standard InChIKey:
   **{s['drugage_training_compounds']} training compounds
   ({s['drugage_positive']} positive / {s['drugage_negative']} negative)**.
   Deduplication means the same compound cannot be in train and test.
4. RDKit features: Morgan fingerprint radius 2, 1,024 bits + {s['descriptor_dims']}
   descriptors. Models: Logistic Regression, Random Forest, SVM, KNN.
   Repeated stratified 5-fold CV ×4, scaling inside folds, plus a
   Murcko-scaffold GroupKFold check (test compounds have different core
   scaffolds from training — a harder, more honest split).

## Model results (DrugAge lifespan-extension label)

Majority-class baseline accuracy: **{s['majority_baseline_accuracy']:.3f}** (AUC 0.50 by definition).

| Feature set | Model | Accuracy | Balanced acc | ROC-AUC | F1 |
|---|---|---:|---:|---:|---:|
{res_lines}

Best model: **{s['best_model']} on {s['best_feature_set']}**,
ROC-AUC {s['best_roc_auc']:.3f}, accuracy {s['best_accuracy']:.3f}.
Read AUC honestly: 0.50 = guessing, 1.00 = perfect. Chemical structure alone
only partly predicts lifespan extension in model organisms — dose, species,
and biology matter, and none of that is in a fingerprint.

Scaffold-split sensitivity (best feature set, harder test):

| Model | Accuracy | ROC-AUC |
|---|---:|---:|
{scaf_lines}

If scaffold AUC is much lower than random-split AUC, the model is partly
memorising chemical families. Quote both numbers to your teacher.

## Candidate compound AI scores

The best model, retrained on all DrugAge training compounds, scored
{s['scored_rows']} candidate rows 0–1. A high score means "chemically similar
to compounds that extended lifespan in worms/flies/yeast/mice" — nothing more.
Compounds already in the DrugAge training set are flagged
(`in_drugage_training_set`), because their score is partly in-sample.
Compounds without a verified SMILES have a blank score; no value was invented.

Top scored candidates (all still **pending**, evidence type unchanged —
Direct > Functional > Screening > Computational > Indirect):

| Gene | Compound | Evidence category | AI chemical score | Nearest positive DrugAge compound (Tanimoto) | Status |
|---|---|---|---:|---|---|
{top_lines}

Examples with known aging evidence in V3:

{ex_lines}

## Limitations — say these to your teacher

- DrugAge labels come from model organisms (mostly *C. elegans*, *Drosophila*,
  yeast, mice), at varied doses. A high AI score is not human evidence.
- Median lifespan change > +5% is a simplification: a compound can extend
  lifespan in one species/dose and shorten it in another.
- Only {s['verified_smiles_rows']} of {s['named_rows']} named candidate rows are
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
"""
    (BASE / "results_compound_ai.md").write_text(md, encoding="utf-8")


if __name__ == "__main__":
    sys.exit(main())
