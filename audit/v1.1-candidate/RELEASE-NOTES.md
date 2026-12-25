# Ranchos register v1.1: release candidate

*Built 2026-12-21, rebuilt 2026-12-22, by `scripts/build_v11_candidate.py`. Nothing here is published. data/ranchos-register.* carries the v1.0 values apart from the San Diego pueblo patent (2 rows, 2026-10-25, now disclosed in errata) and the JSON header.*

## What the candidate contains
- **672 rows**, the same as v1.0. Five rows are marked `docket_relation = duplicate` and none is removed: the four byte-identical pairs, plus San Joaquín ND 003, which is the same claim as SD 178.
- **661 values changed on 402 rows** by the builder (its own count, against data/). Every one except the new `scotus_cite` values is on the errata page (568 entries; `UNDISCLOSED-CORRECTIONS.json` count 0).
- Values changed by field: county 186, grantee 134, governor+grantor_office 57, year 56, acres 41, patent_acres 39, era 32, patent_date 30, glo_patent_no 23, governor 18, patent_to 18, name 10, leagues 7, outcome 3, scotus_cite 3, land_case 2, docket_relation 1, mapped 1.
- **Against the v1.0 deposit itself** (the bytes on Zenodo, not data/): **625 values differ in 400 rows** (rebuilt 2026-12-23, second pass). That count includes the 6 San Diego pueblo values that data/ already carried. Listed one per line, with evidence, in the bundle's `CHANGES-v1.0-to-v1.1.csv`.
- **New columns:** `grantor_office` and `grantor_office_verbatim` (41 grants whose granting officer has been checked: 14 against the case file, 27 from Bowman's notes and Bancroft), and `docket_relation`. `scotus_cite` is NOT new: v1.0 had it on 14 rows, and v1.1 adds 29 citations from Hoffman (two page numbers corrected against the official reports).
- **JSON types follow v1.0:** `acres` is an integer and empty optional fields are `null` (fixed 2026-12-22; the builder had been writing every value as text).
- **`docket_relation` is re-checked against the final values:** La Laguna and the College Rancho (SD 388) no longer repeat one acreage, so both are `unresolved`.
- The per-change record, with the evidence for each change, is in `CHANGES.json`.

## Checks run on the candidate
- `scripts/acreage_gate.py`: **0 rows flagged.** Every acreage, leagues and patent correction passes. Rows that fail a ratio test but were checked and found right are listed with their sources in `audit/gate-accepted.json`: the multi-piece grants Paso de Bartolo, New Helvetia and Nicasio, the combined Tucho polygon, and four grants patented for more or less than granted.

## Settled before cutting (2026-12-21)
1. **All value corrections are now on the errata page** (283 entries). The 86 September case-file corrections, plus 8 grantor-office governor changes, were posted on 2026-12-21 with their case-file evidence. Apart from the new `scotus_cite` column, every value v1.1 changes is disclosed.
2. **Cañada del Hambre y las Bolsas, grant year: 1842.** Bowman's index (Bancroft catalogue record 256637): "Granted by Alvarado provisionally in 1838 and on May 8, 1842, to Teodora Soto". This agrees with the expediente decree of 8 May 1842 and with Hoffman. The 14 Dec 1841 date in the grant translation is the outlier, and v1.0's 1838 was the provisional grant.
3. **16 September corrections stay deferred** because their text is prose, not a value (`CHANGES.json` → `deferred_for_a_human`). They are not in v1.1.

## Settled 2026-12-22
- **Map numbers (13 rows).** The register took `glo_patent_no` from the "Associated Case Numbers" line of the Bancroft catalogue record. In 13 rows that line gives another grant's number, while Bowman's own note in the same record ("No. N General Land Office map") and the two government tables give the right one. Examples: Vallecitos de San Marcos carried Las Uvas's 200 (right: 517); Lompoc carried Lomerías Muertas's 239 (right: 374). All 13 are on the errata page with both tables' page numbers.
- **The seven acreages held on 2026-12-21:** no change to any.
  - **Caymus 11,814.52 is right.** Both tables print the 1857 survey's 11,886.63. The survey plat (Bancroft Land Case Map E-69, record 79414) records that the court cut off 72.11 acres, "Leaving in Survey 11,814.52 Acres", attached to the decree of 14 Aug. 1861.
  - **El Sobrante, Vallecitos de San Marcos, Las Cruces:** the 1886 figures are the 1881 table's pre-patent figures carried forward to the cent. Bowman's patent figure, which the register carries, is the only witness to the patent area.
  - **Arroyo Seco (Torre)** agrees to the acre everywhere; the tables differ only in the cents (.75 / .35). **Lomas de la Purificación** differs only in the cents (.39 / .30 / .38).
  - **Las Vírgenes stays open:** Bowman 8,878.76 (the register) against the 1886 report's 8,885.04. There is no plat in the case file, and the land office's annual reports give only counts.

## Settled 2026-12-23
- **Eras that never followed a corrected year or grantor (9):** era errata posted, e.g. San Pascual, now 1838 by Alvarado, was still `figueroa`. Ciénegas: the Board found the grant "dated in 1822 or 1823" and no action by Micheltorena, so governor is blank and era `unattributed`. 18 rows still fail an era-versus-year check: the 1822-24 (Argüello, Solá) and 1831 (Victoria) grants, which the era vocabulary has no class for, compound grantors, . That is a vocabulary ruling, not applied.
- **Patentee names split by the import (4):** Bowman's "Patent issued to Juan Martin May 23, 1862" had been split at the first "Mar" (Martin, Marron, Marsh). Fixed from Bowman and the 1881 table; Huichica's "Aug 3. 1859" too.
- **Escape codes in 8 patentee names** ("Jos\u00e9"): decoded.
- **Four counties** that had followed the San Francisquito and San Joaquín polygons, which the 2026-12-21 swap put back without the county field.
- **Supreme Court citation style:** the 27 taken from Hoffman now read "How." like the rest.
- **The site now shows v1.1's values** (scripts/sync_portal_to_v11.py into ranchos-data.js; every page rebuilt). Only the download keeps v1.0 until the deposit.

## Second pass 2026-12-23 (independent check)
Three read-only agents checked the commits; their findings and the fixes are in `audit/acreage-audit-2026-12-16.md` ("second pass") and the vault note `independent-review-2026-12-23.md`. Errata 325 → 528 (one entry, ND 003's county, withdrawn after the pre-commit check because its map shape is held); the San Miguelito map-number entries of 12-22 were backwards and are withdrawn and corrected.

## Rulings applied 2026-12-24 (Aodhan)
- **Two new eras:** `arguello` (Solá and Argüello, Mexican period, 1822–1825; 12 grants incl. Ciénegas) and `victoria` (1831; Jamul). Label and colour match the maps site's band.
- **Vergeles and Carpintería** (Sept 1835, Castro acting for Figueroa) → `figueroa`; Punta de Pinos (1833) → `figueroa`.
- **ND 003's wrong map shape removed;** the row is carried unmapped (534 mapped, 138 unmapped); its old page redirects to SD 178's.
- **After the independent check (same day):** u-50 (Victoria 1831) → `victoria` and Bolsa Nueva y Moro Cojo (Argüello, Feb. 1825) → `arguello`, both missed in the first pass; four 1822 grants named their grantor wrongly (u-33 "L. A. Arguello"; Conejo, Buena Vista SD 204 and Bolsa del Potrero "a Spanish governor"), now Solá per Bowman and Hoffman; Laguna de la Merced (26 Sept. 1835) and Buri Buri (18 Sept. 1835), Castro grants made before Figueroa's death, → `figueroa` with grantor José Castro (acting governor), as the Vergeles ruling requires; grantees fixed for Buri Buri (José Antonio Sánchez, not the 1852 claimant) and Buena Vista SD 204 (the Estradas, not the claimant's attorney).
- **Santa Gertrudes (SD 272) withdrawn back to v1.0:** the case file's Board decree confirms "a part of the Rancho called Santa Gertrudes granted to Josefa Cota by Governor Figueroa May 22nd 1834" and rejects Pico's 1846 augmentation, so the 12-21 change to 1846 / Pío Pico was wrong; year, grantor and era stand at 1834 / Figueroa / figueroa, and the grantee is Josefa Cota de Nieto (Sánchez Colima bought the part in 1841). The two staged corrections are moved to `withdrawn` in proposed-corrections-consolidated.json.
- **San José SD 122 / SD 128 (both case files read, 12-24):** both District Court decrees confirm "the one equal undivided one third part" of San José as regranted on 14 March 1840 to Palomares, Vejar and Arenas, so SD 122 → 1840 and the three grantees (was 1837, "Y. Palomares", the claimant); SD 128's 1840 stands, its erratum rewritten on the right grounds. SD 122 `leagues` "2" was the 1852 claim's figure, not a size the grant states: blanked, with an erratum.
- **2026-12-25:** u-121 (Island of Sacramento) 1845 → 1841 (Bowman; United States v. Noe, 23 How. 312, at 314: "The Governor, in March, 1841 ... grants the land asked for"); SD 058 grantee José Domingo (the claimant) → Felipe (Bowman "Felipe, Indian"; Hoffman claim 467). A sweep for grantees equal to Hoffman's claimant found 8 hits: 1 real (SD 058), 3 spelling variants, 4 where Hoffman's line is garbled or lists an earlier grant and Bowman agrees with the register. The pre-commit agent's sweep against Bowman's "Claim filed by" found 2 more, fixed the same day: Sobrante de San Jacinto (María del Rosario Estudillo de Aguirre, not her husband) and Bolsa de San Cayetano (José Ignacio Vallejo, not his son the claimant).
- **Open items settled 2026-12-25 (Aodhan: "whatever you think for each but have a documented reason why"), batch 1:** San Antonio ×2 → `spanish` and u-83 → `alvarado` (era follows the row's year); Milpitas grantor José Castro, acting governor (era stays interim: the league was complete only with the half-league of 2 Oct. 1835); Rincón de los Bueyes grantor recorded as military commandant, grantee + Camilo Lopez; the 12 Gutiérrez grants recorded as made by acting governor (Bancroft); Shoquel patent area 1,668.03 (both tables); Arroyo Seco (Pico) patentee tail; no "Other grants in County" heading for a blank county. Reasons: vault `ranchos-decisions-2026-12-25.md`.
- Milpitas (formerly open): see above. (two Castro grants, 25 Sept. and 2 Oct. 1835, either side of Figueroa's death).
- Still failing the era-versus-year check (not ruled): four rows with several grantors (era follows the last, year the first) .

## To cut the release (Aodhan)
The deposit bundle is built: `~/vault/06 Main Notes/Research Projects/ranchos-portal/_releases/ranchos-register-v1.1/` (six files; rebuild with `python3 scripts/make_release_bundle.py <v1.0 bundle dir> <out dir> <date>` if the upload is on a later day). The step-by-step is the vault note `ranchos-portal/v1.1-zenodo-new-version-2026-12-22.md`: Zenodo record 22185501, **New version**, swap in the six files, version 1.1.0, three description edits, publish. After publishing, the bundle's CSV and JSON go into data/ (so the site's download is again byte-identical to the deposit), CITATION.cff and LICENSE.md come from the bundle, and the errata page says the corrections are applied.
