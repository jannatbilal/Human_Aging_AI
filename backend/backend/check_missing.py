import csv
from backend.db import get_connection, table_columns, insert_returning_id
from pathlib import Path

# Find the main project folder
PROJECT_DIR = Path(__file__).resolve().parents[2]

# Portable file paths
csv_path = PROJECT_DIR / "analysis" / "data" / "gene_age_association.csv"
db_path = PROJECT_DIR / "backend" / "database" / "aging_platform.db"

# Read Person 1 gene symbols
with open(csv_path, "r", newline="", encoding="utf-8-sig") as file:
    reader = csv.DictReader(file)
    person1 = {
        row["Symbol"].strip().upper()
        for row in reader
        if row["Symbol"]
    }

# Read Person 2 gene symbols
connection = get_connection()
cursor = connection.cursor()

cursor.execute("SELECT symbol FROM gene_candidates")

person2 = {
    row["symbol"].strip().upper()
    for row in cursor.fetchall()
    if row["symbol"]
}

connection.close()

print("Person 1 unique genes:", len(person1))
print("Person 2 unique genes:", len(person2))

print("\nIn Person 2 but NOT in Person 1:")
print(sorted(person2 - person1))

print("\nIn Person 1 but NOT in Person 2:")
print(sorted(person1 - person2))

print("\nAre both lists identical?", person1 == person2)