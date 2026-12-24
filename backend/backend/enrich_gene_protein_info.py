from backend.db import get_connection, table_columns, insert_returning_id
import requests
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "database" / "aging_platform.db"

MYGENE_URL = "https://mygene.info/v3/query"
UNIPROT_URL = "https://rest.uniprot.org/uniprotkb"

session = requests.Session()
session.headers.update({
    "User-Agent": "AgingGeneCompoundPlatform/1.0"
})


def get_ensembl_id(data):
    ensembl = data.get("ensembl")

    if isinstance(ensembl, dict):
        return ensembl.get("gene")

    if isinstance(ensembl, list) and ensembl:
        for item in ensembl:
            if isinstance(item, dict) and item.get("gene"):
                return item["gene"]

    return None


def fetch_gene_information(symbol):
    try:
        response = session.get(
            MYGENE_URL,
            params={
                "q": f"symbol:{symbol}",
                "fields": "symbol,name,ensembl.gene",
                "species": "human",
                "size": 10
            },
            timeout=20
        )
        response.raise_for_status()

        hits = response.json().get("hits", [])

        for hit in hits:
            if hit.get("symbol", "").upper() == symbol.upper():
                return {
                    "gene_name": hit.get("name"),
                    "ensembl_id": get_ensembl_id(hit)
                }

    except requests.RequestException as error:
        print(f"Gene lookup failed for {symbol}: {error}")

    return None


def fetch_protein_information(accession):
    try:
        response = session.get(
            f"{UNIPROT_URL}/{accession}.json",
            timeout=20
        )

        if response.status_code == 404:
            return None

        response.raise_for_status()
        data = response.json()

        protein_data = data.get("proteinDescription", {})
        recommended = protein_data.get(
            "recommendedName", {}
        )

        protein_name = (
            recommended.get("fullName", {}).get("value")
        )

        if not protein_name:
            submitted = protein_data.get(
                "submissionNames", []
            )
            if submitted:
                protein_name = (
                    submitted[0].get("fullName", {}).get("value")
                )

        protein_function = None

        for comment in data.get("comments", []):
            if comment.get("commentType") == "FUNCTION":
                texts = comment.get("texts", [])
                if texts:
                    protein_function = texts[0].get("value")
                    break

        return {
            "protein_name": protein_name,
            "protein_function": protein_function
        }

    except requests.RequestException as error:
        print(f"Protein lookup failed for {accession}: {error}")

    return None


def main():
    connection = get_connection()
    cursor = connection.cursor()

    gene_updated = 0
    protein_updated = 0
    failed = 0

    try:
        genes = cursor.execute("""
            SELECT gene_id, gene_symbol, gene_name, ensembl_id
            FROM genes
        """).fetchall()

        print(f"Total genes found: {len(genes)}")

        for gene in genes:
            info = fetch_gene_information(
                gene["gene_symbol"]
            )

            if not info:
                failed += 1
                continue

            new_name = info.get("gene_name")
            new_ensembl = info.get("ensembl_id")

            cursor.execute("""
                UPDATE genes
                SET
                    gene_name = COALESCE(gene_name, %s),
                    ensembl_id = COALESCE(ensembl_id, %s)
                WHERE gene_id = %s
            """, (
                new_name,
                new_ensembl,
                gene["gene_id"]
            ))

            if new_name or new_ensembl:
                gene_updated += 1

            connection.commit()

        proteins = cursor.execute("""
            SELECT protein_id, accession,
                   protein_name, protein_function
            FROM proteins
        """).fetchall()

        print(f"Total proteins found: {len(proteins)}")

        for protein in proteins:
            info = fetch_protein_information(
                protein["accession"]
            )

            if not info:
                failed += 1
                continue

            cursor.execute("""
                UPDATE proteins
                SET
                    protein_name = COALESCE(protein_name, %s),
                    protein_function = COALESCE(
                        protein_function, %s
                    )
                WHERE protein_id = %s
            """, (
                info.get("protein_name"),
                info.get("protein_function"),
                protein["protein_id"]
            ))

            if info.get("protein_name") or info.get("protein_function"):
                protein_updated += 1

            connection.commit()

        print("\nEnrichment completed.")
        print({
            "status": "success",
            "genes_processed": len(genes),
            "genes_updated": gene_updated,
            "proteins_processed": len(proteins),
            "proteins_updated": protein_updated,
            "failed_lookups": failed
        })

    finally:
        connection.close()


if __name__ == "__main__":
    main()