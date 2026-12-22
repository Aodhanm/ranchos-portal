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

## Settled before cutting (2026-12-21)
1. **All value corrections are now on the errata page** (283 entries). The 86 September case-file corrections, plus 8 grantor-office governor changes, were posted on 2026-12-21 with their case-file evidence. Apart from the new `scotus_cite` column, every value v1.1 changes is disclosed.
2. **Cañada del Hambre y las Bolsas, grant year: 1842.** Bowman's index (Bancroft catalogue record 256637): "Granted by Alvarado provisionally in 1838 and on May 8, 1842, to Teodora Soto". This agrees with the expediente decree of 8 May 1842 and with Hoffman. The 14 Dec 1841 date in the grant translation is the outlier, and v1.0's 1838 was the provisional grant.
3. **16 September corrections stay deferred** because their text is prose, not a value (`CHANGES.json` → `deferred_for_a_human`). They are not in v1.1.

## To cut the release (Aodhan)
Copy `audit/v1.1-candidate/ranchos-register.{csv,json}` over `data/`, bump the version in `CITATION.cff` and the README, upload to Zenodo as a new version of DOI 10.5281/zenodo.22185500, and update the errata page so it says the corrections are applied in v1.1.
