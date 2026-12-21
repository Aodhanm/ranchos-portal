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
- **Register right, GLO 1881 misprinted (no change):** Bolsa del Pájaro 5,496.50, San Marcos 35,573.10, Todos Santos y San Antonio 20,772.17, Rio de los Putos patent date Dec. 18, 1858, Santa Gertrudes patent date Aug. 19, 1870.
- **Correction to this record (2026-12-21):** La Merced was listed here as a GLO 1881 misprint. It is not one. The 1881 table prints 2,363.75 (p. 539), the same as the register and SG 1886 (p. 9). The 2,863.25 came from the OCR parse, not the page.

## 2026-12-21: every patented row compared with both tables
The first pass matched rows on patent date and covered about 286 rows. This pass covers every patented row.
- **Method:** the 1881 table was transcribed by hand from all 17 page images (620 rows; `audit/glo-1881-table-hh-transcribed.tsv`, where `?` marks a figure not legible at that scale) and joined to the register on map number. Each disagreement was then looked up in SG 1886 (`audit/sg-1886-readings-2026-12-21.tsv`). Every corrected value was re-read on a zoomed crop of the 1886 page, and the four rows where all three sources differ were also zoomed on the 1881 page.
- **Agree to the cent with GLO 1881:** 399 of the 466 patented rows that have a map-number match.
- **New corrections (35 errata, 33 errors), where GLO 1881 and SG 1886 agree against the register:**
  - Acres or patent acres (19): Arroyo del Rodeo, Bodega, Butano, Los Carneros (McDougal), Cuca, Felix, Locoallomi, Monte del Diablo, Noche Buena, El Pescadero (Grimes), Punta de los Reyes (Randall), Ranchería del Río Estanislao, El Rincón (Yorba), San Gabriel (White tract), San Vicente (Munrass), Sanjón de Santa Rita, Santa Paula y Saticoy, Sausal, Los Vergeles. Monte del Diablo and El Pescadero had lost their cents.
  - Patent date (14 errors; 16 entries, because Potreros de San Juan Capistrano sits on 3 duplicate rows): Bolsa Nueva y Moro Cojo, Cañón de Santa Ana, Laguna de la Merced, Laguna de los Palos Colorados, Mallacomes y Plan de Agua Caliente, Paso de Robles, Potreros de San Juan Capistrano, Rincón de los Esteros (Berreyesa), Rincón de Sanjón, San José de Buenos Ayres, San Lorenzo (Sánchez), San Luis Gonzaga, Santa Ysabel, Temascal.
- **Register right where GLO 1881 differs (SG 1886 agrees with the register; no change):** Ballona, Cañada de Pala, Cañada de los Pinos, Mission (ex) Soledad, Rancho del Puerto, Los Putos, San Antonio (Lugo), San Bernardo (Soberanes), San Francisquito (Rodríguez), San José (Pacheco), the Potreros de San Juan Capistrano acreage, and the patent dates of Los Carneros (Littlejohn), Huerta de Cuati, La Laguna (Stearns), Tequepis and the two Santa Clara tracts (ND 143, ND 361). Only some of these 1881 rows were re-read at full zoom, so a few may be misreadings of the 1881 page rather than misprints.
- **Held (the witnesses disagree, or the 1881 figure predates the patent):**
  - Arroyo Seco (Torre): register 16,523; 1881 16,523.75; 1886 16,523.35.
  - Caymus: register 11,814.52 is wrong in both tables, but they disagree on the cents (1881 11,886.53, 1886 11,886.63).
  - Lomas de la Purificación: register 13,341.39; 1881 13,341.30; 1886 13,341.38.
  - El Sobrante, Las Vírgenes, Vallecitos de San Marcos and Las Cruces: patented 1883. SG 1886 gives a different area from the register (20,565.42, 8,885.04, 8,975.17 and 8,888.00), but 1881's matching figure predates the patent, so it is not an independent second witness.
- **Added to the rulings list below:** the row named "Santa Ana del Chino (Addition To)" (SD 182) carries the main grant's patent (22,234.20, Feb. 15, 1869, map 477 in both tables). The addition is 13,366.16, patented Apr. 29, 1869 (map 478).
- **Not corrected:** on 16 rows the register's `glo_patent_no` differs from the 1881 map number, but the acreage agrees with the table entry under the other number. The two tables also number some grants differently (La Habra 452 in 1881, 462 in 1886; Los Carneros 244 and 224), so these were left as they are.

## Cause
The truncated values were already present in the first commit of the map data (california-history-maps `e155020`, 2026-08-23). The ArcGIS Case1_Summary text prints thousands separators as "17.754.73" or "13, 309.85". The import kept the last digit group: 754, 309, and 52 from "052". The import script was never committed, so the mechanism is inferred from the pattern, which fits all 13 cases.

The digit slips (for example 43,834.27 for 48,834.27) are in the patent fields, whose source is recorded as Perez 1982. I have not checked whether the slips are Perez's or were introduced in transcription.

## Prevention
`scripts/acreage_gate.py` runs four sanity tests: format, map ratio, leagues ratio, and acres against patent acres. It exits 1 for any flagged row that is not yet disclosed in data/errata.json. **Run it on the v1.1 candidate before cutting the release.**

## Open: rulings needed (gate output, 26 rows)
1. **Patent data on the wrong row:**
   - San José (SD 122) and San José Addition (SD 128): the patent number, date and acreage sit on the opposite rows from the names and polygons (SG 1886 p. 15: map 458 "San José" 22,340.41; map 457 "San José, addition to" 4,430.64). Settle which case number is which from the case files.
   - Santa Ana del Chino (SD 182) is named "(Addition To)" but carries the main grant's patent (22,234.20, Feb. 15, 1869; map 477). The addition (13,366.16, Apr. 29, 1869; map 478) is row u-4 (SD 335), which has no acreage. Added 2026-12-21.
   - Rincón de los Carneros (ND 365) carries Edward Wilson's Entre Napa part (335.28, patented 1881). The table's "Rincon de los Carneros" is Julius Martin, 2,557.68, patented April 3, 1858, and the map polygon measures 2,550 (SG 1886 p. 7).
2. **Shared case:** the four Nicasio features (ND 392) each carry 30,848. SG 1886 p. 11 lists four parts: 9,478.82, 8,695.27, 7,598.10 and 30,848.85 (Halleck).
3. **San Joaquín ND 003** carries the same 7,424.69 as SD 178 (Cervantes, SG 1886 p. 15).
4. **acres ≠ patent_acres, with SG 1886 supporting the patent figure:** Mallacomes (280 vs 2,559.94), Peñasquitos (13,316 vs 8,486.01), Rincón de los Esteros (2,000 vs 2,308.17), Cañada de Guadalupe (700 vs 942.93), Potrero Chico (100 vs 83.46). Whether `acres` is meant to equal the patent area is a definition question.
5. **Polygons on the wrong feature (map, not register):**
   - The San Francisquito pair (SD 247 ↔ ND 206) and the San Joaquín pair (SD 185 ↔ SD 178) appear swapped.
   - These also need checking: Tucho, Paso de Bartolo, New Helvetia, San José.
6. **Leagues field:** Shoquel Augmentation, Muscupiabe, Corral de Piedra, Ballona, Nogales, Escorpión, Azusa and Alcatraz carry league counts that do not fit their acreage.
