import sqlite3
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
import time
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "database" / "aging_platform.db"

ESEARCH_URL = (
    "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi"
)
EFETCH_URL = (
    "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi"
)


def pubmed_request(url, parameters):
    query = urllib.parse.urlencode(parameters)

    request = urllib.request.Request(
        f"{url}?{query}",
        headers={
            "User-Agent": "AgingGeneCompoundPlatform/1.0"
        }
    )

    with urllib.request.urlopen(request, timeout=30) as response:
        return response.read()


def setup_database():
    conn = sqlite3.connect(DB_PATH)

    try:
        columns = [
            row[1]
            for row in conn.execute(
                "PRAGMA table_info(research_evidence)"
            ).fetchall()
        ]

        if "pubmed_id" not in columns:
            conn.execute(
                """
                ALTER TABLE research_evidence
                ADD COLUMN pubmed_id TEXT
                """
            )
            conn.commit()
            print("PubMed ID column created.")

    finally:
        conn.close()


def search_pubmed(gene_symbol, email, max_results=10):
    search_term = (
        f'"{gene_symbol}"[Title/Abstract] AND '
        '(aging[Title/Abstract] OR ageing[Title/Abstract] '
        'OR longevity[Title/Abstract])'
    )

    data = pubmed_request(
        ESEARCH_URL,
        {
            "db": "pubmed",
            "term": search_term,
            "retmax": max_results,
            "retmode": "xml",
            "tool": "AgingGeneCompoundPlatform",
            "email": email
        }
    )

    root = ET.fromstring(data)

    return [
        item.text
        for item in root.findall(".//Id")
        if item.text
    ]


def fetch_pubmed_records(pmids, email):
    if not pmids:
        return []

    data = pubmed_request(
        EFETCH_URL,
        {
            "db": "pubmed",
            "id": ",".join(pmids),
            "retmode": "xml",
            "tool": "AgingGeneCompoundPlatform",
            "email": email
        }
    )

    root = ET.fromstring(data)

    return root.findall(".//PubmedArticle")


def get_text(element, path):
    item = element.find(path)

    if item is None:
        return None

    value = "".join(item.itertext()).strip()

    return value or None


def extract_record(article):
    citation = article.find(".//MedlineCitation")
    article_data = article.find(".//Article")

    if citation is None or article_data is None:
        return None

    pmid = get_text(citation, "PMID")
    title = get_text(article_data, "ArticleTitle")

    if not pmid or not title:
        return None

    authors = []

    for author in article_data.findall(".//Author"):
        last = get_text(author, "LastName")
        initials = get_text(author, "Initials")

        if last:
            authors.append(
                f"{last} {initials or ''}".strip()
            )

    year = get_text(
        article_data,
        "Journal/JournalIssue/PubDate/Year"
    )

    if not year:
        year = get_text(
            article_data,
            "Journal/JournalIssue/PubDate/MedlineDate"
        )

        if year:
            year = year[:4]

    try:
        year = int(year) if year else None
    except ValueError:
        year = None

    doi = None

    for item in article.findall(
        ".//PubmedData/ArticleIdList/ArticleId"
    ):
        if item.attrib.get("IdType") == "doi":
            doi = item.text
            break

    return {
        "pmid": pmid,
        "title": title,
        "authors": ", ".join(authors) if authors else None,
        "journal": get_text(article_data, "Journal/Title"),
        "year": year,
        "volume": get_text(
            article_data,
            "Journal/JournalIssue/Volume"
        ),
        "issue": get_text(
            article_data,
            "Journal/JournalIssue/Issue"
        ),
        "pages": get_text(
            article_data,
            "Pagination/MedlinePgn"
        ),
        "doi": doi
    }


def save_records(gene_symbol, records):
    conn = sqlite3.connect(DB_PATH)

    try:
        gene_symbol = gene_symbol.upper()

        gene = conn.execute(
            """
            SELECT 1 FROM genes
            WHERE gene_symbol = ?
            """,
            (gene_symbol,)
        ).fetchone()

        if not gene:
            raise ValueError(
                f"Gene {gene_symbol} not found in database."
            )

        inserted = 0
        skipped = 0

        for record in records:
            existing = conn.execute(
                """
                SELECT evidence_id
                FROM research_evidence
                WHERE gene_symbol = ?
                AND pubmed_id = ?
                """,
                (gene_symbol, record["pmid"])
            ).fetchone()

            if not existing and record["doi"]:
                existing = conn.execute(
                    """
                    SELECT evidence_id
                    FROM research_evidence
                    WHERE gene_symbol = ?
                    AND doi = ?
                    """,
                    (gene_symbol, record["doi"])
                ).fetchone()

            if not existing:
                existing = conn.execute(
                    """
                    SELECT evidence_id
                    FROM research_evidence
                    WHERE gene_symbol = ?
                    AND LOWER(publication_title) = LOWER(?)
                    AND publication_year IS ?
                    """,
                    (
                        gene_symbol,
                        record["title"],
                        record["year"]
                    )
                ).fetchone()

            if existing:
                conn.execute(
                    """
                    UPDATE research_evidence
                    SET pubmed_id = COALESCE(pubmed_id, ?)
                    WHERE evidence_id = ?
                    """,
                    (record["pmid"], existing[0])
                )

                skipped += 1
                continue

            conn.execute(
                """
                INSERT INTO research_evidence (
                    gene_symbol,
                    publication_title,
                    authors,
                    journal,
                    publication_year,
                    volume,
                    issue,
                    page_range,
                    doi,
                    evidence_type,
                    evidence_notes,
                    pubmed_id
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    gene_symbol,
                    record["title"],
                    record["authors"],
                    record["journal"],
                    record["year"],
                    record["volume"],
                    record["issue"],
                    record["pages"],
                    record["doi"],
                    "PubMed record; review required",
                    (
                        f"Imported from PubMed. "
                        f"PMID: {record['pmid']}. "
                        "Relevance requires review."
                    ),
                    record["pmid"]
                )
            )

            inserted += 1

        conn.commit()

        return inserted, skipped

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()


def import_pubmed(gene_symbol, email, max_results=10):
    gene_symbol = gene_symbol.strip().upper()

    if not gene_symbol:
        raise ValueError("Gene symbol is required.")

    if not email or "@" not in email:
        raise ValueError("A valid email address is required.")

    if not 1 <= max_results <= 100:
        raise ValueError(
            "max_results must be between 1 and 100."
        )

    setup_database()

    print(f"Searching PubMed for {gene_symbol}...")

    pmids = search_pubmed(
        gene_symbol,
        email,
        max_results
    )

    print("PubMed IDs found:", len(pmids))

    time.sleep(0.4)

    articles = fetch_pubmed_records(pmids, email)

    records = []

    for article in articles:
        result = extract_record(article)

        if result is not None:
            records.append(result)

    inserted, skipped = save_records(
        gene_symbol,
        records
    )

    report = {
        "gene_symbol": gene_symbol,
        "pubmed_ids_found": len(pmids),
        "records_fetched": len(records),
        "new_records_inserted": inserted,
        "duplicate_records_skipped": skipped
    }

    print("Import report:", report)

    return report


if __name__ == "__main__":
    gene = input(
        "Enter gene symbol (example: FOXO3): "
    ).strip()

    email = input(
        "Enter your email for NCBI requests: "
    ).strip()

    try:
        report = import_pubmed(
            gene,
            email,
            max_results=10
        )

        print("\nFinal Import Report:")

        for key, value in report.items():
            print(f"{key}: {value}")

    except Exception as error:
        print("Import failed:", error)