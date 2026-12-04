import json
import re
import sqlite3
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError


BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "database" / "aging_platform.db"

UNIPROT_URL = "https://rest.uniprot.org/uniprotkb/search"
USER_AGENT = "AgingGeneCompoundPlatform/1.0"


def get_next_page_url(link_header):
    if not link_header:
        return None

    for link in link_header.split(","):
        if 'rel="next"' in link:
            match = re.search(r"<([^>]+)>", link)

            if match:
                return match.group(1)

    return None


def fetch_uniprot_page(url):
    request = Request(
        url,
        headers={
            "User-Agent": USER_AGENT,
            "Accept": "application/json"
        }
    )

    try:
        with urlopen(request, timeout=30) as response:
            data = json.loads(
                response.read().decode("utf-8")
            )

            next_url = get_next_page_url(
                response.headers.get("Link")
            )

            return data, next_url

    except HTTPError as error:
        raise Exception(
            f"UniProt API HTTP error: {error.code}"
        ) from error

    except URLError as error:
        raise Exception(
            f"Could not connect to UniProt: {error.reason}"
        ) from error

    except TimeoutError as error:
        raise Exception(
            "UniProt API request timed out."
        ) from error

    except json.JSONDecodeError as error:
        raise Exception(
            "UniProt returned invalid JSON data."
        ) from error


def import_proteins_for_gene(gene_symbol):
    gene_symbol = gene_symbol.strip().upper()

    if not gene_symbol:
        raise ValueError("Gene symbol cannot be empty.")

    conn = sqlite3.connect(DB_PATH)

    try:
        conn.execute("PRAGMA foreign_keys = ON")

        columns = [
            row[1]
            for row in conn.execute(
                "PRAGMA table_info(genes)"
            ).fetchall()
        ]

        symbol_column = next(
            (
                col for col in [
                    "gene_symbol",
                    "symbol",
                    "gene_name"
                ]
                if col in columns
            ),
            None
        )

        if not symbol_column:
            raise Exception(
                "Gene symbol column not found in genes table."
            )

        gene = conn.execute(
            f"""
            SELECT gene_id
            FROM genes
            WHERE UPPER("{symbol_column}") = ?
            """,
            (gene_symbol,)
        ).fetchone()

        if not gene:
            raise Exception(
                f"Gene {gene_symbol} not found in database."
            )

        gene_id = gene[0]

        params = urlencode({
            "query": (
                f"gene_exact:{gene_symbol} "
                "AND organism_id:9606"
            ),
            "format": "json",
            "size": 500,
            "fields": (
                "accession,protein_name,organism_name,"
                "length,cc_function"
            )
        })

        next_url = UNIPROT_URL + "?" + params

        proteins_found = 0
        new_proteins = 0
        new_relationships = 0
        existing_relationships = 0
        skipped = 0

        while next_url:
            data, next_page = fetch_uniprot_page(next_url)

            results = data.get("results", [])
            proteins_found += len(results)

            for item in results:
                accession = item.get("primaryAccession")

                if not accession:
                    skipped += 1
                    continue

                description = item.get(
                    "proteinDescription", {}
                )

                recommended = description.get(
                    "recommendedName", {}
                )

                full_name = recommended.get(
                    "fullName", {}
                )

                protein_name = full_name.get("value")

                if not protein_name:
                    submissions = description.get(
                        "submissionNames", []
                    )

                    if submissions:
                        protein_name = (
                            submissions[0]
                            .get("fullName", {})
                            .get("value")
                        )

                protein_name = protein_name or accession

                organism = item.get(
                    "organism", {}
                ).get("scientificName")

                sequence_length = item.get(
                    "sequence", {}
                ).get("length")

                function_list = []

                for comment in item.get("comments", []):
                    if comment.get("commentType") != "FUNCTION":
                        continue

                    for text_item in comment.get("texts", []):
                        value = text_item.get("value")

                        if value:
                            function_list.append(value)

                protein_function = (
                    "; ".join(function_list) or None
                )

                source_url = (
                    f"https://www.uniprot.org/uniprotkb/{accession}"
                )

                existing_protein = conn.execute(
                    """
                    SELECT protein_id
                    FROM proteins
                    WHERE accession = ?
                    """,
                    (accession,)
                ).fetchone()

                conn.execute(
                    """
                    INSERT OR IGNORE INTO proteins (
                        accession,
                        protein_name,
                        organism,
                        sequence_length,
                        protein_function,
                        source,
                        source_url
                    )
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        accession,
                        protein_name,
                        organism,
                        sequence_length,
                        protein_function,
                        "UniProt",
                        source_url
                    )
                )

                if not existing_protein:
                    new_proteins += 1

                protein = conn.execute(
                    """
                    SELECT protein_id
                    FROM proteins
                    WHERE accession = ?
                    """,
                    (accession,)
                ).fetchone()

                if not protein:
                    skipped += 1
                    continue

                protein_id = protein[0]

                conn.execute(
                    """
                    UPDATE proteins
                    SET
                        protein_name = COALESCE(
                            NULLIF(protein_name, ''),
                            ?
                        ),
                        organism = COALESCE(
                            NULLIF(organism, ''),
                            ?
                        ),
                        sequence_length = COALESCE(
                            sequence_length,
                            ?
                        ),
                        protein_function = COALESCE(
                            NULLIF(protein_function, ''),
                            ?
                        ),
                        source = COALESCE(
                            NULLIF(source, ''),
                            ?
                        ),
                        source_url = COALESCE(
                            NULLIF(source_url, ''),
                            ?
                        )
                    WHERE protein_id = ?
                    """,
                    (
                        protein_name,
                        organism,
                        sequence_length,
                        protein_function,
                        "UniProt",
                        source_url,
                        protein_id
                    )
                )

                existing_link = conn.execute(
                    """
                    SELECT id
                    FROM gene_proteins
                    WHERE gene_id = ?
                    AND protein_id = ?
                    """,
                    (gene_id, protein_id)
                ).fetchone()

                if existing_link:
                    existing_relationships += 1
                    continue

                cursor = conn.execute(
                    """
                    INSERT OR IGNORE INTO gene_proteins (
                        gene_id,
                        protein_id,
                        relationship_type,
                        evidence_source
                    )
                    VALUES (?, ?, ?, ?)
                    """,
                    (
                        gene_id,
                        protein_id,
                        "Encoded protein",
                        "UniProt"
                    )
                )

                if cursor.rowcount > 0:
                    new_relationships += 1
                else:
                    skipped += 1

            next_url = next_page

        conn.commit()

        return {
            "gene": gene_symbol,
            "source": "UniProt",
            "proteins_found": proteins_found,
            "new_proteins": new_proteins,
            "new_relationships": new_relationships,
            "already_existing_relationships": (
                existing_relationships
            ),
            "skipped": skipped,
            "status": "success"
        }

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()