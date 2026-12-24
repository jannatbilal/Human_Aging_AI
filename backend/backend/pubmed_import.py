from backend.db import get_connection, table_columns, insert_returning_id
from pathlib import Path
import requests
import xml.etree.ElementTree as ET

DB_PATH = Path(__file__).resolve().parent.parent / "database" / "aging_platform.db"
BASE_URL = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils"



def fetch_publications(gene_symbol="FOXO3", email=None, max_results=5):
    if not isinstance(gene_symbol, str) or not gene_symbol.strip():
        raise ValueError("Gene symbol is required.")

    gene_symbol = gene_symbol.strip().upper()

    search = requests.get(
        f"{BASE_URL}/esearch.fcgi",
        params={
            "db": "pubmed",
            "term": f'{gene_symbol} AND aging',
            "retmax": max_results,
            "retmode": "json",
        },
        timeout=30,
    )
    search.raise_for_status()
    ids = search.json()["esearchresult"]["idlist"]

    if not ids:
        return []

    response = requests.get(
        f"{BASE_URL}/efetch.fcgi",
        params={
            "db": "pubmed",
            "id": ",".join(ids),
            "retmode": "xml",
        },
        timeout=30,
    )
    response.raise_for_status()
    root = ET.fromstring(response.content)

    records = []

    for article in root.findall(".//PubmedArticle"):
        def get_text(path):
            element = article.find(path)
            return "".join(element.itertext()).strip() if element is not None else ""

        authors = []
        for author in article.findall(".//AuthorList/Author"):
            fore = author.findtext("ForeName", default="")
            last = author.findtext("LastName", default="")
            name = f"{fore} {last}".strip()
            if name:
                authors.append(name)

        doi = ""
        for item in article.findall(".//ArticleIdList/ArticleId"):
            if item.get("IdType") == "doi":
                doi = (item.text or "").strip()
                break

        abstract = " ".join(
            "".join(part.itertext()).strip()
            for part in article.findall(".//Abstract/AbstractText")
        )

        title = get_text(".//Article/ArticleTitle")
        combined = f"{title} {abstract}".lower()

        if gene_symbol.lower() not in combined:
            continue

        year = get_text(".//Article/Journal/JournalIssue/PubDate/Year")
        if not year:
            year = get_text(".//Article/Journal/JournalIssue/PubDate/MedlineDate")[:4]

        records.append({
            "pmid": get_text(".//MedlineCitation/PMID"),
            "title": title,
            "authors": ", ".join(authors),
            "journal": get_text(".//Article/Journal/Title"),
            "year": int(year) if year.isdigit() else None,
            "doi": doi,
            "abstract": abstract,
        })

    return records

def fetch_publication_by_pmid(pmid):
    if not str(pmid).strip().isdigit():
        raise ValueError("A valid PubMed ID is required.")

    response = requests.get(
        f"{BASE_URL}/efetch.fcgi",
        params={
            "db": "pubmed",
            "id": str(pmid).strip(),
            "retmode": "xml",
        },
        timeout=30,
    )
    response.raise_for_status()

    root = ET.fromstring(response.content)
    article = root.find(".//PubmedArticle")

    if article is None:
        return []

    # Reuse the existing importer format.
    records = []

    def get_text(path):
        element = article.find(path)
        return "".join(element.itertext()).strip() if element is not None else ""

    authors = []
    for author in article.findall(".//AuthorList/Author"):
        fore = author.findtext("ForeName", default="")
        last = author.findtext("LastName", default="")
        name = f"{fore} {last}".strip()
        if name:
            authors.append(name)

    doi = ""
    for item in article.findall(".//ArticleIdList/ArticleId"):
        if item.get("IdType") == "doi":
            doi = (item.text or "").strip()
            break

    year = get_text(".//Article/Journal/JournalIssue/PubDate/Year")
    if not year:
        year = get_text(".//Article/Journal/JournalIssue/PubDate/MedlineDate")[:4]

    records.append({
        "pmid": get_text(".//MedlineCitation/PMID"),
        "title": get_text(".//Article/ArticleTitle"),
        "authors": ", ".join(authors),
        "journal": get_text(".//Article/Journal/Title"),
        "year": int(year) if year.isdigit() else None,
        "doi": doi,
        "abstract": " ".join(
            "".join(part.itertext()).strip()
            for part in article.findall(".//Abstract/AbstractText")
        ),
    })

    return records

def import_records(records, gene_symbol="FOXO3"):
    gene_symbol = gene_symbol.strip().upper()

    connection = get_connection()
    inserted = 0
    skipped = 0

    try:
        for record in records:
            exists = connection.execute(
                """
                SELECT 1 FROM research_evidence
                WHERE (
                    pubmed_id IS NOT NULL
                    AND TRIM(pubmed_id) != ''
                    AND TRIM(pubmed_id) = TRIM(%s)
                )
                OR (
                    doi IS NOT NULL
                    AND doi != ''
                    AND lower(doi) = lower(%s)
                )
                OR (
                    lower(publication_title) = lower(%s)
                    AND upper(gene_symbol) = upper(%s)
                )
                LIMIT 1
                """,
                (
                    record["pmid"],
                    record["doi"],
                    record["title"],
                    gene_symbol
                ),
            ).fetchone()

            if exists:
                skipped += 1
                continue

            notes = (
                f"PubMed PMID: {record['pmid']}. "
                f"Automatically imported for {gene_symbol}; "
                "gene relevance requires manual review. "
                f"Abstract: {record['abstract'][:1500]}"
            )

            connection.execute(
                """
                INSERT INTO research_evidence
                (
                    gene_symbol,
                    publication_title,
                    authors,
                    journal,
                    publication_year,
                    pubmed_id,
                    doi,
                    evidence_type,
                    evidence_notes,
                    review_status
                )
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                """,
                (
                    gene_symbol,
                    record["title"],
                    record["authors"],
                    record["journal"],
                    record["year"],
                    record["pmid"] or None,
                    record["doi"] or None,
                    "PubMed research; review required",
                    notes,
                    "pending",
                ),
            )

            inserted += 1

        connection.commit()

        return {
            "new_records_inserted": inserted,
            "duplicate_records_skipped": skipped,
            "records_fetched": len(records)
        }

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()

def import_pubmed(gene_symbol, email=None, max_results=10):
    gene_symbol = gene_symbol.strip().upper()

    records = fetch_publications(
        gene_symbol=gene_symbol,
        email=email,
        max_results=max_results
    )

    report = import_records(
        records,
        gene_symbol=gene_symbol
    )

    return {
        "gene_symbol": gene_symbol,
        "pubmed_ids_found": len(records),
        **report
    }



if __name__ == "__main__":
    try:
        records = fetch_publications()
        print(f"FOXO3-related records found: {len(records)}")
        import_records(records)
    except Exception as error:
        print("Import failed:", error)
        print("No partial database changes were committed.")