# Acreage audit, 2026-12-16

Trigger: a reader's comparison of the register with the ArcGIS case summaries (2026-12-14) found 13 acreages that had kept only the digit group after the last thousands separator.

## Sources (read off the page images, never the OCR)
- **GLO 1881:** Annual Report of the Commissioner of the General Land Office, FY1881 (H.R. Exec. Doc. No. 1, 47th Cong., 1st Sess., Serial 2017), table H H, pp. 533–549. IA `annualreportofco00unse_45`; the BookReader n-index is the printed page + 9.
- **SG 1886:** Corrected Report of Spanish and Mexican Grants in California, complete to February 25, 1886 (State Surveyor-General, supplement to the Report of 1883–84), pp. 3–19. IA `correctedreporto00cali`. Its djvu OCR is empty, and the pages are printed sideways.

Each settled row was matched on the table's map number, which equals the register's `glo_patent_no` in every case except Guadalasca, which has no GLO number.

## Corrections (all in data/errata.json, queued for v1.1)
- **Truncation (commit 34df17c, plus Saucos in c77e22b):** Ausaymas y San Felipe, Chimiles, Conejo, Cuyamaca, Guadalasca, Punta de la Concepción, Quito, Real de las Aguilas, Santa Rosa (Moreno), Suisun, Los Ulpinos, Valle de San José, Yokaya, Saucos.
- **Digit slips settled when GLO 1881 and SG 1886 agree (commit c77e22b):**
  - Acres or patent acres: Suey, Cerritos, Fernandez, Encinal y Buena Esperanza, Tularcitos (Higuera), Tularcitos (Gomez), Yerba Buena, El Rincón (Arellanes), San Antonio (Mesa).
  - Cents only: Carneros (Littlejohn), San Bernabe.
  - Patent date: Ranchita de Santa Fé.
- **Where the two government tables disagree, the 1886 corrected report is followed, with a third witness:**
  - Suisun: 17,754.73, agreeing with ArcGIS; GLO 1881 prints .75.
  - Saucos: 22,212.21, agreeing with ArcGIS; GLO 1881 prints 22,112.27.
- **Register right, GLO 1881 misprinted (no change):** Bolsa del Pájaro 5,496.50, San Marcos 35,573.10, Todos Santos y San Antonio 20,772.17, La Merced 2,363.75, Rio de los Putos patent date Dec. 18, 1858, Santa Gertrudes patent date Aug. 19, 1870.

## Cause
The truncated values were already present in the first commit of the map data (california-history-maps `e155020`, 2026-08-23). The ArcGIS Case1_Summary text prints thousands separators as "17.754.73" or "13, 309.85". The import kept the last digit group: 754, 309, and 52 from "052". The import script was never committed, so the mechanism is inferred from the pattern, which fits all 13 cases.

The digit slips (for example 43,834.27 for 48,834.27) are in the patent fields, whose source is recorded as Perez 1982. I have not checked whether the slips are Perez's or were introduced in transcription.

## Prevention
`scripts/acreage_gate.py` runs four sanity tests: format, map ratio, leagues ratio, and acres against patent acres. It exits 1 for any flagged row that is not yet disclosed in data/errata.json. **Run it on the v1.1 candidate before cutting the release.**

## Open: rulings needed (gate output, 26 rows)
1. **Patent data on the wrong row:**
   - San José (SD 122) and San José Addition (SD 128): the patent number, date and acreage sit on the opposite rows from the names and polygons (SG 1886 p. 15: map 458 "San José" 22,340.41; map 457 "San José, addition to" 4,430.64). Settle which case number is which from the case files.
   - Rincón de los Carneros (ND 365) carries Edward Wilson's Entre Napa part (335.28, patented 1881). The table's "Rincon de los Carneros" is Julius Martin, 2,557.68, patented April 3, 1858, and the map polygon measures 2,550 (SG 1886 p. 7).
2. **Shared case:** the four Nicasio features (ND 392) each carry 30,848. SG 1886 p. 11 lists four parts: 9,478.82, 8,695.27, 7,598.10 and 30,848.85 (Halleck).
3. **San Joaquín ND 003** carries the same 7,424.69 as SD 178 (Cervantes, SG 1886 p. 15).
4. **acres ≠ patent_acres, with SG 1886 supporting the patent figure:** Mallacomes (280 vs 2,559.94), Peñasquitos (13,316 vs 8,486.01), Rincón de los Esteros (2,000 vs 2,308.17), Cañada de Guadalupe (700 vs 942.93), Potrero Chico (100 vs 83.46). Whether `acres` is meant to equal the patent area is a definition question.
5. **Polygons on the wrong feature (map, not register):**
   - The San Francisquito pair (SD 247 ↔ ND 206) and the San Joaquín pair (SD 185 ↔ SD 178) appear swapped.
   - These also need checking: Tucho, Paso de Bartolo, New Helvetia, San José.
6. **Leagues field:** Shoquel Augmentation, Muscupiabe, Corral de Piedra, Ballona, Nogales, Escorpión, Azusa and Alcatraz carry league counts that do not fit their acreage.
