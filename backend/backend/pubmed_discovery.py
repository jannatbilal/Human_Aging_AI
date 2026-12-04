
import csv
import json
import re
import sqlite3
import time
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path


# --------------------------------------------------
# PATHS
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent

DB_PATH = BASE_DIR / "database" / "aging_platform.db"

STAGING_DIR = BASE_DIR / "discovery_staging"

DRUGAGE_FILE = STAGING_DIR / "drugage_records.csv"

PUBLICATIONS_FILE = STAGING_DIR / "pubmed_publications.csv"

CANDIDATES_FILE = STAGING_DIR / "pubmed_candidate_matches.csv"

PUBMED_BASE = (
    "https://eutils.ncbi.nlm.nih.gov/entrez/eutils"
)

USER_AGENT = "HumanAgingAI-Research/1.0"

MAX_PUBLICATIONS = 1000
BATCH_SIZE = 100


# --------------------------------------------------
# LOAD EXISTING RESEARCH TARGETS
# --------------------------------------------------

def load_research_targets():

    if not DB_PATH.exists():
        raise FileNotFoundError(DB_PATH)

    conn = sqlite3.connect(str(DB_PATH), timeout=30)
    conn.row_factory = sqlite3.Row

    try:

        rows = conn.execute("""
            SELECT
                gr.rank,
                gr.symbol,
                p.accession,
                p.protein_name
            FROM gene_rankings AS gr

            LEFT JOIN genes AS g
                ON UPPER(TRIM(g.gene_symbol)) =
                   UPPER(TRIM(gr.symbol))

            LEFT JOIN gene_proteins AS gp
                ON gp.gene_id = g.gene_id

            LEFT JOIN proteins AS p
                ON p.protein_id = gp.protein_id

            ORDER BY gr.rank, p.accession
        """).fetchall()

        targets = {}

        for row in rows:

            symbol = row["symbol"]

            if symbol not in targets:
                targets[symbol] = {
                    "rank": row["rank"],
                    "proteins": []
                }

            if row["accession"]:

                protein = {
                    "accession": row["accession"],
                    "protein_name": row["protein_name"]
                }

                if protein not in targets[symbol]["proteins"]:
                    targets[symbol]["proteins"].append(protein)

        if len(targets) != 100:
            raise ValueError(
                f"Expected 100 ranked genes; found {len(targets)}"
            )

        return targets

    finally:
        conn.close()


# --------------------------------------------------
# LOAD DRUGAGE COMPOUNDS AND PUBLICATION IDS
# --------------------------------------------------

def load_drugage_records():

    if not DRUGAGE_FILE.exists():
        raise FileNotFoundError(
            f"DrugAge file not found: {DRUGAGE_FILE}"
        )

    compounds_by_pmid = {}

    with DRUGAGE_FILE.open(
        "r",
        encoding="utf-8-sig",
        newline=""
    ) as file:

        reader = csv.DictReader(file)

        required = {
            "compound_name",
            "pubmed_id"
        }

        if not required.issubset(reader.fieldnames or []):
            raise ValueError(
                "DrugAge CSV is missing required columns."
            )

        for row in reader:

            compound = row["compound_name"].strip()
            pmid = row["pubmed_id"].strip()

            if not compound or not pmid:
                continue

            if not pmid.isdigit():
                continue

            compounds_by_pmid.setdefault(pmid, set()).add(
                compound
            )

    return compounds_by_pmid


# --------------------------------------------------
# PUBMED REQUEST
# --------------------------------------------------

def pubmed_request(endpoint, parameters):

    url = (
        f"{PUBMED_BASE}/{endpoint}?"
        + urllib.parse.urlencode(parameters)
    )

    request = urllib.request.Request(
        url,
        headers={"User-Agent": USER_AGENT}
    )

    with urllib.request.urlopen(request, timeout=60) as response:
        return response.read()


# --------------------------------------------------
# FETCH PUBLICATION DETAILS
# --------------------------------------------------

def fetch_publications(pmids):

    publications = []

    for start in range(0, len(pmids), BATCH_SIZE):

        batch = pmids[start:start + BATCH_SIZE]

        data = pubmed_request(
            "efetch.fcgi",
            {
                "db": "pubmed",
                "id": ",".join(batch),
                "retmode": "xml"
            }
        )

        import xml.etree.ElementTree as ET

        root = ET.fromstring(data)

        for article in root.findall(".//PubmedArticle"):

            pmid_element = article.find(".//PMID")

            if pmid_element is None:
                continue

            pmid = (pmid_element.text or "").strip()

            title_element = article.find(".//ArticleTitle")

            title = (
                "".join(title_element.itertext())
                if title_element is not None
                else ""
            )

            abstract_parts = []

            for element in article.findall(
                ".//Abstract/AbstractText"
            ):

                text = "".join(element.itertext()).strip()

                if text:
                    abstract_parts.append(text)

            abstract = " ".join(abstract_parts)

            doi = ""

            for identifier in article.findall(
                ".//ArticleId"
            ):

                if identifier.attrib.get("IdType") == "doi":
                    doi = (identifier.text or "").strip()
                    break

            publications.append({
                "pubmed_id": pmid,
                "title": title,
                "abstract": abstract,
                "doi": doi,
                "pubmed_url": (
                    f"https://pubmed.ncbi.nlm.nih.gov/{pmid}/"
                )
            })

        print(
            f"Retrieved publication batch "
            f"{start // BATCH_SIZE + 1}"
        )

        time.sleep(0.4)

    return publications


# --------------------------------------------------
# SAVE PUBLICATIONS
# --------------------------------------------------

def save_publications(publications):

    STAGING_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    retrieved_at = datetime.now(
        timezone.utc
    ).isoformat()

    fields = [
        "pubmed_id",
        "title",
        "abstract",
        "doi",
        "pubmed_url",
        "source",
        "retrieved_at_utc"
    ]

    with PUBLICATIONS_FILE.open(
        "w",
        encoding="utf-8-sig",
        newline=""
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=fields
        )

        writer.writeheader()

        for publication in publications:

            row = dict(publication)

            row["source"] = "PubMed"
            row["retrieved_at_utc"] = retrieved_at

            writer.writerow(row)


# --------------------------------------------------
# IDENTIFY CANDIDATE MENTIONS
# --------------------------------------------------

def find_candidate_matches(
    publications,
    compounds_by_pmid,
    targets
):

    candidates = []

    for publication in publications:

        pmid = publication["pubmed_id"]

        compounds = compounds_by_pmid.get(
            pmid,
            set()
        )

        text = (
            publication["title"]
            + " "
            + publication["abstract"]
        ).lower()

        for compound in compounds:

            # Require the compound name to appear in the
            # publication title or abstract.
            if compound.lower() not in text:
                continue

            for gene_symbol, target in targets.items():

                for protein in target["proteins"]:

                    accession = protein["accession"]

                    protein_name = (
                        protein["protein_name"] or ""
                    )

                    # Search for accession and protein name.
                    terms = [
                        accession,
                        protein_name
                    ]

                    matched_terms = []

                    for term in terms:

                        term = term.strip()

                        if not term:
                            continue

                        if len(term) < 4:
                            continue

                        if term.lower() in text:
                            matched_terms.append(term)

                    if not matched_terms:
                        continue

                    candidates.append({

                        "gene_rank": target["rank"],

                        "gene_symbol": gene_symbol,

                        "protein_accession": accession,

                        "protein_name": protein_name,

                        "compound_name": compound,

                        "pubmed_id": pmid,

                        "doi": publication["doi"],

                        "publication_title": (
                            publication["title"]
                        ),

                        "matched_protein_terms": "; ".join(
                            matched_terms
                        ),

                        "evidence_source": "PubMed",

                        "relationship_type": (
                            "candidate_compound_protein_association"
                        ),

                        "review_status": "pending",

                        "direct_interaction_verified": "no",

                        "publication_url": (
                            publication["pubmed_url"]
                        )
                    })

    return candidates


# --------------------------------------------------
# SAVE CANDIDATE MATCHES
# --------------------------------------------------

def save_candidates(candidates):

    fields = [
        "gene_rank",
        "gene_symbol",
        "protein_accession",
        "protein_name",
        "compound_name",
        "pubmed_id",
        "doi",
        "publication_title",
        "matched_protein_terms",
        "evidence_source",
        "relationship_type",
        "review_status",
        "direct_interaction_verified",
        "publication_url"
    ]

    with CANDIDATES_FILE.open(
        "w",
        encoding="utf-8-sig",
        newline=""
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=fields
        )

        writer.writeheader()
        writer.writerows(candidates)


# --------------------------------------------------
# MAIN
# --------------------------------------------------

def main():

    print("HUMAN AGING AI - PUBMED DISCOVERY")
    print("--------------------------------")

    if not DRUGAGE_FILE.exists():
        raise FileNotFoundError(
            "Run DrugAge discovery first."
        )

    targets = load_research_targets()

    mapped_genes = sum(
        bool(item["proteins"])
        for item in targets.values()
    )

    print(f"Ranked genes: {len(targets)}")
    print(f"Genes with verified proteins: {mapped_genes}")

    compounds_by_pmid = load_drugage_records()

    pmids = sorted(compounds_by_pmid.keys())

    print(f"Unique DrugAge PubMed IDs: {len(pmids)}")

    if len(pmids) > MAX_PUBLICATIONS:

        print(
            f"Limiting this run to the first "
            f"{MAX_PUBLICATIONS} PubMed IDs."
        )

        pmids = pmids[:MAX_PUBLICATIONS]

    print("\nRetrieving PubMed publications...")

    publications = fetch_publications(pmids)

    print(
        f"\nPublication records retrieved: "
        f"{len(publications)}"
    )

    save_publications(publications)

    print("\nChecking candidate compound-protein mentions...")

    candidates = find_candidate_matches(
        publications,
        compounds_by_pmid,
        targets
    )

    save_candidates(candidates)

    print("\nPUBMED DISCOVERY SUMMARY")
    print("------------------------")

    print(f"Publications retrieved: {len(publications)}")
    print(f"Candidate matches: {len(candidates)}")

    print(f"\nPublication file: {PUBLICATIONS_FILE}")
    print(f"Candidate file: {CANDIDATES_FILE}")

    print("\nDatabase was not modified.")
    print("All candidate relationships remain pending.")
    print("Text mentions do not establish direct interactions.")


if __name__ == "__main__":
    main()
