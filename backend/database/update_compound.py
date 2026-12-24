import psycopg
from backend.db import get_connection, table_columns, insert_returning_id
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent.parent
DB_PATH = PROJECT_DIR / "database" / "aging_platform.db"

COMPOUNDS = [
    ("445154", "Resveratrol"),
    ("4091", "Metformin")
]


def update_compound_ids():
    connection = get_connection()
    cursor = connection.cursor()

    try:
        for external_id, compound_name in COMPOUNDS:
            cursor.execute("""
                SELECT compound_id, compound_id_external
                FROM compounds
                WHERE LOWER(compound_name) = LOWER(%s)
            """, (compound_name,))

            record = cursor.fetchone()

            if record is None:
                print(f"{compound_name}: record not found.")
                continue

            compound_id, current_external_id = record

            # Check whether another compound uses this external ID
            cursor.execute("""
                SELECT compound_name
                FROM compounds
                WHERE compound_id_external = %s
                  AND compound_id != %s
            """, (external_id, compound_id))

            conflict = cursor.fetchone()

            if conflict:
                print(
                    f"{compound_name}: external ID conflict with "
                    f"{conflict[0]}. Update skipped."
                )
                continue

            if current_external_id == external_id:
                print(f"{compound_name}: external ID already correct.")
                continue

            cursor.execute("""
                UPDATE compounds
                SET compound_id_external = %s
                WHERE compound_id = %s
            """, (external_id, compound_id))

            print(f"{compound_name}: external ID updated.")

        connection.commit()

        cursor.execute("""
            SELECT compound_name, compound_id_external
            FROM compounds
            WHERE LOWER(compound_name) IN ('resveratrol', 'metformin')
            ORDER BY compound_name
        """)

        print("\nVerified compound records:")
        for record in cursor.fetchall():
            print(record)

    except psycopg.Error as error:
        connection.rollback()
        print("Database error:", error)
        raise

    finally:
        connection.close()


if __name__ == "__main__":
    update_compound_ids()