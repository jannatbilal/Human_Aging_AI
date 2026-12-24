# Age-prediction data — README

Source: GEO GSE58137 (whole blood, Illumina HumanHT-12 V4.0, GPL10558), series matrix file `GSE58137-GPL10558_series_matrix.txt.gz`, probe annotation `GPL10558.annot.gz`, ages from `sample_info.csv` (ages taken from the GEO sample characteristics, cross-checked against the series matrix header — they agree).

- Expression matrix as downloaded: 21394 probes x 106 samples.
- Probes with no gene symbol in GPL10558 annotation, dropped: 4792.
- Probes kept: 16602; unique genes before collapsing: 12644.
- Duplicate probes for the same gene were collapsed by taking the **median** across probes (robust to a single outlying probe).
- Final modelling table `expression_age_table.csv`: 106 samples (rows) x 12644 genes (columns) + sample_id + age.
- Missing values in final table: 0.
- Expression values: normalised values as supplied in the GEO series matrix (range -16.32 to 16.10, mean 0.00); no re-normalisation was applied; models standardise features inside their pipeline.
- Age (n=106): mean 42.978 years, SD 12.704, median 46.795, range 18.18–62.50.
- Sample IDs in `sample_info.csv` match the matrix columns exactly (same 106 GSM IDs, no mismatch).
- Data quirk: some ages are recorded to 0.5-year precision (e.g. 20.5, 57.5, 62.5) and some to many decimals; ages were used as given.
