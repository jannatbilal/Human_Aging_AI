
import csv
import json
import re
import sqlite3
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "database" / "aging_platform.db"
STAGING_DIR = BASE_DIR / "discovery_staging"

DRUGAGE_FILE = STAGING_DIR / "drugage_records.csv"

PUBLICATIONS_FILE = (
    STAGING_DIR / "pubmed_target_publications.csv"
)

CANDIDATES_FILE = (
    STAGING_DIR / "pubmed_target_candidates.csv"
)

PUBMED_BASE = (
    "https://eutils.ncbi.nlm.nih.gov/entrez/eutils"
)

USER_AGENT = "HumanAgingAI-Research/1.0"

TOP_COMPOUNDS = 30
MAX_RESULTS_PER_COMPOUND = 100
BATCH_SIZE = 100



def pubmed_request(endpoint, parameters):

    import time
    import urllib.error
    import http.client

    max_attempts = 5

    for attempt in range(max_attempts):

        url = (
            f"{PUBMED_BASE}/{endpoint}?"
            + urllib.parse.urlencode(parameters)
        )

        request = urllib.request.Request(
            url,
            headers={"User-Agent": USER_AGENT}
        )

        try:

            with urllib.request.urlopen(
                request,
                timeout=90
            ) as response:

                return response.read()

        except urllib.error.HTTPError as error:

            if error.code not in (429, 500, 502, 503, 504):
                raise

            if attempt == max_attempts - 1:
                raise

        except (
            urllib.error.URLError,
            TimeoutError,
            ConnectionError,
            http.client.RemoteDisconnected,
            http.client.IncompleteRead
        ):

            if attempt == max_attempts - 1:
                raise

        wait_seconds = 2 ** (attempt + 1)

        print(
            f"Temporary PubMed connection issue. "
            f"Retrying in {wait_seconds} seconds "
            f"({attempt + 1}/{max_attempts})..."
        )

        time.sleep(wait_seconds)

    raise RuntimeError("PubMed request failed after retries.")


def load_top_compounds():

    if not DRUGAGE_FILE.exists():
        raise FileNotFoundError(DRUGAGE_FILE)

    counts = Counter()

    with DRUGAGE_FILE.open(
        "r",
        encoding="utf-8-sig",
        newline=""
    ) as file:

        reader = csv.DictReader(file)

        for row in reader:

            name = row.get("compound_name", "").strip()

            if name:
                counts[name] += 1

    return counts.most_common(TOP_COMPOUNDS)



def make_search_term(compound, target_batch):

    target_terms = set()

    for symbol, item in target_batch:

        target_terms.add(
            f'"{symbol}"[Title/Abstract]'
        )

        for protein in item["proteins"]:

            name = protein["protein_name"].strip()

            if name and len(name) >= 4:
                target_terms.add(
                    f'"{name}"[Title/Abstract]'
                )

    compound_term = (
        f'"{compound}"[Title/Abstract]'
    )

    target_expression = " OR ".join(
        sorted(target_terms)
    )

    return (
        f"{compound_term} AND ({target_expression})"
    )


def search_pubmed(compound, targets):

    target_items = list(targets.items())

    batch_size = 8

    all_pmids = set()
    total_hits = 0

    for start in range(0, len(target_items), batch_size):

        target_batch = target_items[
            start:start + batch_size
        ]

        term = make_search_term(
            compound,
            target_batch
        )

        data = pubmed_request(
            "esearch.fcgi",
            {
                "db": "pubmed",
                "term": term,
                "retmode": "json",
                "retmax": MAX_RESULTS_PER_COMPOUND
            }
        )

        result = json.loads(data)["esearchresult"]

        total_hits += int(
            result.get("count", "0")
        )

        all_pmids.update(
            result.get("idlist", [])
        )

        time.sleep(0.4)

    return sorted(all_pmids), total_hits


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

                part = "".join(element.itertext()).strip()

                if part:
                    abstract_parts.append(part)

            abstract = " ".join(abstract_parts)

            doi = ""

            for identifier in article.findall(".//ArticleId"):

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

        time.sleep(0.4)

    return publications


def contains_term(text, term):

    term = term.strip()

    if not term:
        return False

    # Multiword protein names are checked as phrases.
    if " " in term:
        return term.casefold() in text.casefold()

    # Gene symbols and accessions require word boundaries.
    pattern = (
        r"(?<![A-Za-z0-9])"
        + re.escape(term)
        + r"(?![A-Za-z0-9])"
    )

    return bool(
        re.search(pattern, text, flags=re.IGNORECASE)
    )


def identify_candidates(
    publications_by_compound,
    targets
):

    candidates = []

    for compound, publications in publications_by_compound.items():

        for publication in publications:

            text = (
                publication["title"]
                + " "
                + publication["abstract"]
            )

            if not contains_term(text, compound):
                continue

            for symbol, target in targets.items():

                for protein in target["proteins"]:

                    matched = []

                    if contains_term(text, symbol):
                        matched.append(symbol)

                    name = protein["protein_name"]

                    if name and contains_term(text, name):
                        matched.append(name)

                    if not matched:
                        continue

                    candidates.append({

                        "gene_rank": target["rank"],
                        "gene_symbol": symbol,

                        "protein_accession": (
                            protein["accession"]
                        ),

                        "protein_name": name,

                        "compound_name": compound,

                        "pubmed_id": (
                            publication["pubmed_id"]
                        ),

                        "doi": publication["doi"],

                       "publication_title": (
    publication["title"]
),

"abstract": publication["abstract"],

"matched_terms": "; ".join(matched),

                        "evidence_source": "PubMed",

                        "review_status": "pending",

                        "direct_interaction_verified": "no",

                        "publication_url": (
                            publication["pubmed_url"]
                        )
                    })

    return candidates


def save_publications(publications):

    fields = [
        "compound_name",
        "pubmed_id",
        "title",
        "abstract",
        "doi",
        "pubmed_url",
        "source",
        "retrieved_at_utc"
    ]

    retrieved_at = datetime.now(timezone.utc).isoformat()

    with PUBLICATIONS_FILE.open(
        "w",
        encoding="utf-8-sig",
        newline=""
    ) as file:

        writer = csv.DictWriter(file, fieldnames=fields)
        writer.writeheader()

        for compound, records in publications.items():

            for record in records:

                output = dict(record)
                output["compound_name"] = compound
                output["source"] = "PubMed"
                output["retrieved_at_utc"] = retrieved_at

                writer.writerow(output)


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
        "abstract",
        "matched_terms",
        "evidence_source",
        "review_status",
        "direct_interaction_verified",
        "publication_url"
    ]

    with CANDIDATES_FILE.open(
        "w",
        encoding="utf-8-sig",
        newline=""
    ) as file:

        writer = csv.DictWriter(file, fieldnames=fields)
        writer.writeheader()
        writer.writerows(candidates)
def load_targets():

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

                item = {
                    "accession": row["accession"],
                    "protein_name": row["protein_name"] or ""
                }

                if item not in targets[symbol]["proteins"]:
                    targets[symbol]["proteins"].append(item)

        if len(targets) != 100:
            raise ValueError(
                f"Expected 100 genes, found {len(targets)}"
            )

        return targets

    finally:
        conn.close()


def main():

    print("PUBMED COMPOUND-PROTEIN TARGET SEARCH")
    print("------------------------------------")

    targets = load_targets()

    mapped = sum(
        bool(item["proteins"])
        for item in targets.values()
    )

    print(f"Ranked genes: {len(targets)}")
    print(f"Genes with verified proteins: {mapped}")

    compounds = load_top_compounds()

    print(f"Compounds selected: {len(compounds)}")

    publications_by_compound = {}

    total_search_hits = 0

    for number, (compound, count) in enumerate(
        compounds,
        start=1
    ):

        print(
            f"\n[{number}/{len(compounds)}] "
            f"{compound} ({count} DrugAge records)"
        )

        pmids, total = search_pubmed(compound, targets)

        total_search_hits += int(total)

        print(f"PubMed matching records: {total}")
        print(f"IDs retrieved: {len(pmids)}")

        records = fetch_publications(pmids)

        publications_by_compound[compound] = records

        time.sleep(0.4)

    save_publications(publications_by_compound)

    candidates = identify_candidates(
        publications_by_compound,
        targets
    )

    save_candidates(candidates)

    total_publications = sum(
        len(records)
        for records in publications_by_compound.values()
    )

    print("\nPUBMED TARGET SEARCH SUMMARY")
    print("----------------------------")
    print(f"Compound searches: {len(compounds)}")
    print(f"Total PubMed search hits: {total_search_hits}")
    print(f"Publication records retrieved: {total_publications}")
    print(f"Candidate gene-protein mentions: {len(candidates)}")

    print(f"\nPublications: {PUBLICATIONS_FILE}")
    print(f"Candidates: {CANDIDATES_FILE}")

    print("\nDatabase was not modified.")
    print("All candidate relationships remain pending.")
    print("Text mentions do not prove direct protein interactions.")


if __name__ == "__main__":
    main()
