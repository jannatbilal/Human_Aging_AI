import json
from backend.db import get_connection, table_columns, insert_returning_id
from pathlib import Path
from urllib.parse import quote
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "database" / "aging_platform.db"

PUBCHEM_BASE_URL = "https://pubchem.ncbi.nlm.nih.gov/rest/pug"


def fetch_compound_from_pubchem(compound_name):
    if not isinstance(compound_name, str) or not compound_name.strip():
        raise ValueError("A valid compound name is required.")

    encoded_name = quote(compound_name.strip(), safe="")

    url = (
        f"{PUBCHEM_BASE_URL}/compound/name/"
        f"{encoded_name}/property/"
        "MolecularFormula,MolecularWeight,IUPACName/JSON"
    )

    request = Request(
        url,
        headers={
            "User-Agent": "AgingGeneCompoundPlatform/1.0"
        }
    )

    try:
        with urlopen(request, timeout=30) as response:
            data = json.loads(response.read().decode("utf-8"))

    except HTTPError as error:
        if error.code == 404:
            raise ValueError(
                f"Compound '{compound_name}' not found in PubChem."
            )

        raise RuntimeError(
            f"PubChem HTTP error: {error.code}"
        )

    except URLError as error:
        raise RuntimeError(
            f"Could not connect to PubChem: {error.reason}"
        )

    except (json.JSONDecodeError, UnicodeDecodeError):
        raise RuntimeError(
            "Invalid response received from PubChem."
        )

    properties = (
        data.get("PropertyTable", {})
        .get("Properties", [])
    )

    if not properties:
        raise ValueError(
            "No compound information returned by PubChem."
        )
    if len(properties) != 1:
        raise ValueError(
            f"PubChem returned {len(properties)} possible matches "
            f"for '{compound_name}'. Manual verification is required."
        )

    return properties[0]    


def import_compound(
    compound_name,
    compound_type=None,
    description=None,
    expected_cid=None
):
    if not isinstance(compound_name, str) or not compound_name.strip():
        raise ValueError("Compound name cannot be empty.")

    compound_name = compound_name.strip()

    # Fetch compound information from PubChem
    data = fetch_compound_from_pubchem(compound_name)

    pubchem_cid = str(data["CID"])

    if expected_cid is not None:
        if str(expected_cid).strip() != pubchem_cid:
            raise ValueError(
                f"PubChem CID mismatch for '{compound_name}'. "
                f"Expected {expected_cid}, received {pubchem_cid}. "
                "No database changes were made."
        )
    molecular_formula = data.get("MolecularFormula")
    molecular_weight = data.get("MolecularWeight")
    iupac_name = data.get("IUPACName")

    if molecular_weight is not None:
        molecular_weight = float(molecular_weight)

    conn = get_connection()

    try:
        columns = set(table_columns(conn, "compounds"))

        required_columns = {
            "compound_id",
            "compound_name",
            "compound_id_external",
            "compound_type",
            "description",
            "molecular_formula",
            "molecular_weight",
            "iupac_name"
        }

        if not required_columns.issubset(columns):
            raise ValueError(
                "Compounds table does not have the expected columns."
            )

        # Prefer matching PubChem CID before matching name
        existing = conn.execute(
            """
            SELECT *
            FROM compounds
            WHERE compound_id_external = %s
            ORDER BY compound_id
            LIMIT 1
            """,
            (pubchem_cid,)
        ).fetchone()

       
        if existing is None:
            existing = conn.execute(
                """
                SELECT *
                FROM compounds
                WHERE LOWER(TRIM(compound_name)) =
                      LOWER(TRIM(%s))
                ORDER BY compound_id
                LIMIT 1
                """,
                (compound_name,)
            ).fetchone()

        if (
            existing
            and existing["compound_id_external"]
            and str(existing["compound_id_external"]) != pubchem_cid
        ):
            raise ValueError(
                "PubChem CID mismatch for this compound name. "
                "Please verify the compound before importing."
            )


        if existing:
            # Preserve existing information.
            # Fill only fields that are currently empty.
            updated_values = {
                "compound_id_external": (
                    existing["compound_id_external"] or pubchem_cid
                ),
                "compound_type": (
                    existing["compound_type"] or compound_type
                ),
                "description": (
                    existing["description"] or description
                ),
                "molecular_formula": (
                    existing["molecular_formula"] or molecular_formula
                ),
                "molecular_weight": (
                    existing["molecular_weight"]
                    if existing["molecular_weight"] is not None
                    else molecular_weight
                ),
                "iupac_name": (
                    existing["iupac_name"] or iupac_name
                )
            }

            changed = any(
                existing[column] != value
                for column, value in updated_values.items()
            )

            if changed:
                conn.execute(
                    """
                    UPDATE compounds
                    SET
                        compound_id_external = %s,
                        compound_type = %s,
                        description = %s,
                        molecular_formula = %s,
                        molecular_weight = %s,
                        iupac_name = %s
                    WHERE compound_id = %s
                    """,
                    (
                        updated_values["compound_id_external"],
                        updated_values["compound_type"],
                        updated_values["description"],
                        updated_values["molecular_formula"],
                        updated_values["molecular_weight"],
                        updated_values["iupac_name"],
                        existing["compound_id"]
                    )
                )

                conn.commit()

                return {
                    "status": "updated",
                    "message": "Existing compound information updated.",
                    "compound_id": existing["compound_id"],
                    "compound_name": existing["compound_name"],
                    "pubchem_cid": pubchem_cid
                }

            return {
                "status": "unchanged",
                "message": "Compound already exists with available information.",
                "compound_id": existing["compound_id"],
                "compound_name": existing["compound_name"],
                "pubchem_cid": pubchem_cid
            }

        # Insert new compound
        cursor = conn.execute(
            """
            INSERT INTO compounds (
                compound_name,
                compound_id_external,
                compound_type,
                description,
                molecular_formula,
                molecular_weight,
                iupac_name
            )
            VALUES (%s, %s, %s, %s, %s, %s, %s)
            RETURNING compound_id
            """,
            (
                compound_name,
                pubchem_cid,
                compound_type,
                description,
                molecular_formula,
                molecular_weight,
                iupac_name
            )
        )

        inserted = cursor.fetchone()
        new_compound_id = inserted["compound_id"] if inserted else None

        conn.commit()

        return {
            "status": "success",
            "message": "Compound imported successfully.",
            "compound_id": new_compound_id,
            "compound_name": compound_name,
            "pubchem_cid": pubchem_cid,
            "molecular_formula": molecular_formula,
            "molecular_weight": molecular_weight,
            "iupac_name": iupac_name
        }

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()