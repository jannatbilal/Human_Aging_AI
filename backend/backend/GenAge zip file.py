import zipfile
import csv
from pathlib import Path

# Project ka main folder
BASE_DIR = Path(__file__).resolve().parent.parent

# GenAge ZIP file ka path
ZIP_PATH = BASE_DIR / "Data" / "human_genes.zip"

def load_genage_dataset():
    if not ZIP_PATH.exists():
        print("ERROR: ZIP file nahi mili:", ZIP_PATH)
        return

    try:
        with zipfile.ZipFile(ZIP_PATH, "r") as zip_file:
            # ZIP ke andar exact CSV filename
            csv_name = "genage_human.csv"

            if csv_name not in zip_file.namelist():
                print("ERROR: CSV file ZIP ke andar nahi mili.")
                print("Available files:", zip_file.namelist())
                return

            with zip_file.open(csv_name) as file:
                text = file.read().decode("utf-8-sig")

        # CSV ka delimiter detect karne ki koshish
        sample = text[:5000]
        try:
            dialect = csv.Sniffer().sniff(sample, delimiters=",\t;")
            delimiter = dialect.delimiter
        except csv.Error:
            delimiter = ","

        reader = csv.DictReader(text.splitlines(), delimiter=delimiter)
        rows = list(reader)

        print("GenAge dataset successfully loaded!")
        print("ZIP file:", ZIP_PATH.name)
        print("CSV file:", csv_name)
        print("Total gene records:", len(rows))
        print("\nColumn names:")
        print(reader.fieldnames)

        print("\nFirst 5 records:")
        for row in rows[:5]:
            print(row)

    except zipfile.BadZipFile:
        print("ERROR: ZIP file corrupt hai ya valid ZIP nahi hai.")
    except Exception as error:
        print("ERROR:", error)


if __name__ == "__main__":
    load_genage_dataset()