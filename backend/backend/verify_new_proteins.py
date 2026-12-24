from backend.db import get_connection, table_columns, insert_returning_id
from pathlib import Path

connection = get_connection()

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