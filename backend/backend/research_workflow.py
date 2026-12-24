from backend.db import get_connection, table_columns, insert_returning_id
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "database" / "aging_platform.db"


def get_gene_research_report(gene_symbol):
    conn = get_connection()

    try:
        gene_columns = list(table_columns(conn, "genes"))

        symbol_column = next(
            (col for col in ["gene_symbol", "symbol", "gene_name"]
             if col in gene_columns),
            None
        )

        if not symbol_column:
            raise ValueError("Gene symbol column not found.")

        gene = conn.execute(
            f'SELECT * FROM genes WHERE UPPER("{symbol_column}") = UPPER(%s)',
            (gene_symbol,)
        ).fetchone()

        if not gene:
            raise ValueError(f"Gene {gene_symbol} not found.")

        gene = dict(gene)
        gene_id = gene["gene_id"]

        proteins = conn.execute("""
            SELECT p.*, gp.relationship_type, gp.evidence_source
            FROM proteins p
            JOIN gene_proteins gp ON p.protein_id = gp.protein_id
            WHERE gp.gene_id = %s
        """, (gene_id,)).fetchall()

       
        compounds = conn.execute("""
            SELECT
                c.*,
                l.link_id,
                l.relationship_type,
                l.evidence_source,
                l.evidence_notes,
                l.evidence_type,
                l.pubmed_id,
                l.doi,
                COALESCE(l.review_status, 'pending') AS review_status
            FROM compounds c
            JOIN gene_compound_links l
                ON c.compound_id = l.compound_id
            WHERE l.gene_id = %s
            ORDER BY LOWER(c.compound_name)
        """, (gene_id,)).fetchall()


        evidence = conn.execute("""
            SELECT *
            FROM research_evidence
            WHERE UPPER(gene_symbol) = UPPER(%s)
            ORDER BY publication_year DESC
        """, (gene_symbol,)).fetchall()

        return {
            "gene": gene,
            "proteins": [dict(row) for row in proteins],
            "compounds": [dict(row) for row in compounds],
            "research_evidence": [dict(row) for row in evidence],
            "summary": {
                "total_proteins": len(proteins),
                "total_compounds": len(compounds),
                "total_research_evidence": len(evidence)
            }
        }

    finally:
        conn.close()