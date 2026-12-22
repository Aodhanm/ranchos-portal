# Ranchos register v1.1: release candidate

*Built 2026-12-21 by `scripts/build_v11_candidate.py`. Nothing here is published: data/ranchos-register.* stays byte-identical to the Zenodo v1.0 deposit until v1.1 is cut.*

## What the candidate contains
- **672 rows**, the same as v1.0. Five rows are marked `docket_relation = duplicate` and none is removed: the four byte-identical pairs, plus San Joaquín ND 003, which is the same claim as SD 178.
- **312 values changed on 217 rows.** 210 of these are listed on the errata page; see "Before cutting" below for the rest.
- Values changed by field: grantee 106, year 51, acres 41, patent_acres 37, patent_date 18, governor 16, governor+grantor_office 14, name 9, leagues 6, glo_patent_no 3, land_case 2, outcome 2, scotus_cite 2, era 2, patent_to 2, docket_relation 1.
- **New columns:** `scotus_cite` (Supreme Court citations from Hoffman; two page numbers corrected against the official reports), `grantor_office` and `grantor_office_verbatim` (14 grants made by someone other than a governor), and `docket_relation`.
- The per-change record, with the evidence for each change, is in `CHANGES.json`.

## Checks run on the candidate
- `scripts/acreage_gate.py`: every acreage, leagues and patent correction passes. Rows checked and found right are listed with sources in `audit/gate-accepted.json`. Three rows are still flagged: **Tucho, Paso de Bartolo and New Helvetia.** In each case the map polygon does not match the patent. That is a map problem, not a register value, and settling it needs a GIS reference.

## Before cutting v1.1 (Aodhan's decisions)
1. **86 value corrections are not yet on the errata page** (`UNDISCLOSED-CORRECTIONS.json`): grantee 50, year 22, governor 8, era 2, land_case 2, name 1, outcome 1. They come from the September blind audit and case-file census, and each carries its evidence. Under the errata policy, either post them to the errata page first or drop them from v1.1.
2. **Cañada del Hambre y las Bolsas (both rows), grant year.** The September case-file reading gives the grant decree as 14 Dec 1841, with a provisional decree of 8 May 1842 (grant translation, stamped p. 30). The errata page follows Hoffman, "granted May 18th, 1842". The candidate follows the errata page (1842), so the release matches what is published. The case file can settle it.
3. **16 September corrections are deferred** because their text is prose, not a value (listed in `CHANGES.json` → `deferred_for_a_human`).

## To cut the release (Aodhan)
Copy `audit/v1.1-candidate/ranchos-register.{csv,json}` over `data/`, bump the version in `CITATION.cff` and the README, upload to Zenodo as a new version of DOI 10.5281/zenodo.22185500, and update the errata page so it says the corrections are applied in v1.1.
