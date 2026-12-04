import sqlite3
from pathlib import Path

connection = sqlite3.connect(Path(__file__).resolve().parent.parent / "database" / "aging_platform.db")

query = """
SELECT
    g.gene_symbol,
    p.accession,
    p.protein_name
FROM genes g
JOIN gene_proteins gp ON g.gene_id = gp.gene_id
JOIN proteins p ON p.protein_id = gp.protein_id
WHERE g.gene_symbol IN ('PTPRC', 'DNA2', 'CAPN3')
"""

results = connection.execute(query).fetchall()

for row in results:
    print(row)

connection.close()