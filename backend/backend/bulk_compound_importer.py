import time

from backend.compound_importer import import_compound


# Common compounds used in aging-related research
DEFAULT_COMPOUNDS = [
    "Metformin",
    "Resveratrol",
    "Rapamycin",
    "Spermidine",
    "Quercetin",
    "Fisetin",
    "Curcumin",
    "Nicotinamide",
    "Nicotinamide Riboside",
    "Urolithin A",
]


def bulk_import_compounds(compound_names=None):

    if compound_names is None:
        compound_names = DEFAULT_COMPOUNDS

    if not isinstance(compound_names, (list, tuple)):
        raise ValueError(
            "Compound names must be provided as a list."
        )

    # Remove empty names and duplicates
    cleaned_names = []
    seen = set()

    for name in compound_names:
        if not isinstance(name, str) or not name.strip():
            continue

        name = name.strip()
        key = name.casefold()

        if key not in seen:
            seen.add(key)
            cleaned_names.append(name)

    if not cleaned_names:
        raise ValueError("No valid compound names provided.")

    if len(cleaned_names) > 100:
        raise ValueError(
            "Maximum 100 compounds can be imported at once."
        )

    results = []
    successful = 0
    failed = 0
    new_compounds = 0
    updated_compounds = 0
    unchanged_compounds = 0

    for index, name in enumerate(cleaned_names):

        # Small delay between external API requests
        if index > 0:
            time.sleep(0.3)

        try:
            result = import_compound(name)

            if not isinstance(result, dict):
                raise ValueError(
                    "Compound importer returned an invalid response."
                )

            status = result.get("status")

            if status == "success":
                successful += 1
                new_compounds += 1

            elif status == "updated":
                successful += 1
                updated_compounds += 1

            elif status in ("unchanged", "existing"):
                successful += 1
                unchanged_compounds += 1

            else:
                failed += 1

            results.append({
                "compound": name,
                "status": status or "failed",
                "compound_id": result.get("compound_id"),
                "pubchem_cid": result.get("pubchem_cid"),
                "message": result.get("message"),
            })

        except Exception as error:
            failed += 1

            results.append({
                "compound": name,
                "status": "failed",
                "error": str(error),
            })

    return {
        "total_compounds": len(cleaned_names),
        "successful": successful,
        "failed": failed,
        "new_compounds": new_compounds,
        "updated_compounds": updated_compounds,
        "unchanged_compounds": unchanged_compounds,
        "results": results,
    }