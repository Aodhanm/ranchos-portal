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

## Rulings (2026-12-21): the 26 open rows settled

Each ruling rests on the Bancroft Library's catalogue record for the land-case file, which quotes Bowman's *Index of the Spanish-Mexican private land grant records*, plus the two government tables where they apply. All are disclosed in data/errata.json (189 entries) and staged for v1.1.

1. **acres ≠ patent_acres.** On 475 of 483 patented rows `acres` equals the patent area, so `acres` is the patent area.
   - Where they differed, the register held the **claimed** area or an 1858 survey: Mallacomes (claim 280), Cañada de Guadalupe (claim 700), Rincón de los Esteros/White (claim 2,000), Potrero Chico (1858 survey 100.07).
   - Peñasquitos held 13,316.
   - Mission Vieja de la Purísima, ex-Mission San Fernando and the San Diego pueblo lands also differed.
   - All 8 now follow the patent: Bowman, plus both tables where the patent predates 1886.
2. **San José (SD 122, SD 128).** The Bancroft case records tie SD 122 to GLO 457 (the addition, 4,430.64) and SD 128 to GLO 458 (San José, 22,340.41).
   - The patent data were right; the **names** were swapped, and so were the map polygons, because they had been joined by name.
   - Names corrected (errata). Polygons swapped in the maps data and in `ranchos-data.js`.
3. **Rincón de los Carneros (ND 365)** is Edward Wilson's claim to part of Carneros (Entre Napa), and its patent (335.28, Apr. 8, 1881, map 74) is right.
   - The name belonged to Julius Martin's part (2,557.68, Apr. 3, 1858), which has no row of its own. Renamed, with map no. 74 added.
   - ⚠ The map polygon (2,550 acres) is Martin's tract. It stays until Martin's part is added as a row.
4. **Nicasio (ND 392).** Both tables list four patented parts: Black 9,478.82, Buckelew 8,695.27, Frink & Reynolds 7,598.10 and Halleck 30,848.85.
   - Each part row now carries its own area; Halleck's part is drawn as two map pieces.
   - Spellings corrected (Niscasio → Nicasio, Helleck → Halleck).
   - The whole grant was 16 leagues, not 30,848 acres.
5. **San Joaquín ND 003** is the same claim as SD 178 (Cruz Cervantes; the case was remanded from the Northern to the Southern District; Bancroft record: "3 ND, 178 SD, GLO 232").
   - Marked as a duplicate row to merge in v1.1; grantee and leagues corrected.
   - ⚠ Its map polygon (1,167 acres, Orange County) is not Cervantes's land. Held. (Correction 2026-12-23: the claim that it matches the Potreros de San Juan Capistrano is wrong. An independent check found the shape abuts SD 185's San Joaquín at Newport Bay and does not overlap the three Potreros polygons, about 45 km away; the 1,167 figure is a coincidence of area.)
6. **Santa Ana del Chino.** SD 182 is the main grant (22,234.20, map 477), not the addition: renamed, map number corrected. The addition (SD 335, row u-4) gets its patent (13,366.16, Apr. 29, 1869).
7. **Polygons swapped between pairs.** Each shape's area matches the partner's patent within 3% and lies in the partner's county:
   - San Francisquito (SD 247 Monterey ↔ ND 206 Santa Clara);
   - San Joaquín (SD 185 Orange Co. ↔ SD 178 San Benito);
   - San José (above).
   - Swapped, with their coordinates and county text, in `california-history-maps/data/ranchos-experimental.json` and `ranchos-data.js`.
8. **Leagues.** These five follow Bowman; the patent area corroborates each, and Hoffman (1862) also corroborates Corral de Piedra:
   - Shoquel Augmentation about 7;
   - Ballona about 3;
   - Escorpión 0.5;
   - Azusa (Dalton) 1;
   - Corral de Piedra 7 (2, plus an extension of 5 in 1846).
9. **Register right, gate accepted** (`audit/gate-accepted.json`, with reasons):
   - Muscupiabe (a 1-league grant patented for 30,144.88);
   - Nogales (1 league, patented 1,003.67);
   - Alcatraz (the Limantour claim: islands of 365.76 acres plus a league at Tiburón).

**The three held map shapes, settled 2026-12-22.** None is a misplaced polygon:
- **Paso de Bartolo** is drawn in two pieces, 7,380 + 1,467 = 8,847 acres, against 8,991.22.
- **New Helvetia** is drawn in two pieces, 44,815 + 12,645 = 57,460 acres, against the patent's 48,839.30, about 18% over.
- **Tucho**'s 630-acre polygon draws both 1867 Tucho tracts as one: Castro's 112.83 (the register row, an 800-vara grant) and David Jacks's 399.57, which has no row of its own.

All three are in `audit/gate-accepted.json` with their sources. The gate now flags nothing on the register or on the v1.1 candidate. Redrawing the New Helvetia boundary or splitting Tucho would need a survey plat.

## 2026-12-22: the seven held acreages, and map numbers
All 610 Bancroft catalogue records the register links to were fetched and compared with the v1.1 candidate.

**Bowman is not an independent witness for the register.** In 22 rows Bowman's patent acreage, as quoted in the catalogue, differs from the corrected v1.1 value. In all 22 the register originally carried Bowman's figure, and both government tables corrected it (for example Suey 43,834.27 for 48,834.27, Chimiles 762.44 for 17,762.44). The same holds for 15 patent dates. So where Bowman agrees with the register, that is often one source counted twice. No new acreage or date errors were found.

**The seven acreages held on 2026-12-21 (no change to any):**
- **Caymus (ND 32), 11,814.52: right.** Both tables print 11,886.63 (1881 misprints .53). That is the 1857 survey's area. The plat (Bancroft Land Case Map E-69, digicoll record 79414) reads "Containing 11,886 63/100 Acres", then "Area as above 11886.63 Acres / Cut off 72.11 / Leaving in Survey 11,814.52 Acres" (two strips of 32.31 and 39.80 acres), and is labelled "Attached to Decree approving Survey, filed Aug 14, 1861". The 1863 patent is for the reduced area.
- **El Sobrante (ND 403), Vallecitos de San Marcos (SD 192), Las Cruces (ND 430):** the 1886 areas (20,565.42; 8,975.17; 8,888.00) equal the 1881 table's to the cent, and the 1881 table lists all three as unpatented. So 1886 carried the pre-patent figure forward and added the 1883 patent date. It is not a witness to the patent area. The register follows Bowman's patent figures, the only witness found. The 1879 claim survey of Las Cruces (Land Case Map E-935) gives 8,144.86, which is neither figure.
- **Arroyo Seco (Torre, SD 40):** the register and Bowman have 16,523; 1881 has 16,523.75; 1886 has 16,523.35. They agree to the acre.
- **Lomas de la Purificación (SD 115):** the register and Bowman have 13,341.39; 1881 has .30; 1886 has .38 (re-read at full zoom). The difference is in the cents only.
- **Las Vírgenes (SD 265): still open.** Bowman (the register) has 8,878.76; 1886 has 8,885.04; 1881 has no row. The case file holds only diseños, and the GLO annual reports for FY1883 and FY1884 give counts, not names. Settling it needs the patent or its record.

**Map numbers: 13 corrections (errata, 2026-12-22).** The register's `glo_patent_no` came from the "Associated Case Numbers: GLO N" line of the catalogue record. In these rows that line carries another grant's number, often a neighbouring one. Bowman's own note in the same record ("No. N General Land Office map") and both tables give the right one:
- San Gabriel SD 063: 453 → 417
- San Gabriel SD 139: 415 → 416
- San Benito: 303 → 304
- San Bernardo (Cane): 306 → 326
- El Alisal (Bernal): 267 → 265
- Santa Rita (Malo): 323 → 371
- Castac: 346 → 345
- Vallecitos de San Marcos: 200 → 517 (200 is Las Uvas)
- Lompoc: 239 → 374 (239 is Lomerías Muertas)
- San Miguelito (Ábila, SD 037): 335 → 309
- San Miguelito (Gonzales, SD 018): blank → 335 (1886; 1881 prints 35, read as a dropped digit)
- San Antonio, A. M. Peralta's part (two ND 098 rows): 130 → 129

Left as they are: La Habra (462: Bowman and 1886; 1881 prints 452), San Antonio (Ygnacio Peralta) 130, and Sausal 264. (Correction 2026-12-23: the 1881 page prints 130 for Ygnacio Peralta's part; the 129 was a slip in my transcription, now fixed in the TSV. Sausal's 284 is the table's.) Boca de la Cañada del Pinole 125, Ausaymas y San Felipe 233 and Los Putos 88 are right; Bowman's notes (225, 223, 68) are the slips. San Gabriel 452 is the two Sexton tracts, listed jointly in 1881 (1886 prints "452 } 418" without saying which is which).

**How to catch it:** within each catalogue record, compare the associated-numbers line with Bowman's note; where they differ, the tables decide. Also flag any map number that two different grants share.

## 2026-12-23: the site brought up to v1.1, and what that turned up
The grant pages, the register table and the map read `DATA` in ranchos-data.js, which still carried the v1.0 values; only the errata page showed the corrections. `scripts/sync_portal_to_v11.py` now applies exactly the v1.0 → v1.1 delta (a field changes only where DATA still holds the v1.0 value; summaries are patched only at the fixed phrase, once). Doing it exposed:
- **Eras not following corrected years or grantors** (9 errata; Ciénegas's grantor blanked, see the release notes).
- **Patentee names split at "Mar"** (Martin, Marron, Marsh: 4 errata from Bowman and the 1881 table) and Huichica's date.
- **Escape codes in 8 patentee names**, shown raw on the pages.
- **Counties left behind by the 2026-12-21 polygon swap** (4 errata). The swap had moved the polygons and the county sentence but not the `county` field, and the grant pages had not been rebuilt since, so they still showed the old county.
- **Open, not fixed:** compared with the Bancroft catalogue titles, about 35 u-rows carry the county of the time (Monterey for San Benito, Los Angeles for Orange) although the field promises the modern county; about six single-county rows disagree (e.g. San Pedro ND 82 Marin vs the catalogue's San Mateo; Los Cerritos SD 17 Orange vs Los Angeles); 143 rows are blank where the catalogue names a county. Suisun's citation "17 How. 524" has no case beginning on that page in the Library of Congress set.

## 2026-12-23 (second pass): an independent check, and what it corrected
Three read-only agents checked the commits of 2026-12-21 to 12-23 (record: vault `independent-review-2026-12-23.md`). Corrected here (errata 325 → 528):
- **My own errata wrong:** San Miguelito map numbers were backwards (309 is Gonzales's grant in Monterey, 335 Ávila's in San Luis Obispo, as v1.0 had); Ciénegas's grantor is named (José de la Guerra y Noriega, comandante: Bowman and Hoffman); text errors in the Tularcitos, Lompoc, split-patentee and San Diego entries.
- **Missed by the 12-21 comparison:** 5 patent dates where both tables agree against the register (Niguel, Arroyo Seco (Pico), Lomas de la Purificación, Río de los Americanos, Sobrante de San Jacinto), all re-read on the 1886 images.
- **Map numbers:** 6 blanks filled (Tucho 258, Médanos 111, Santa Cruz Island 404, Potrero de Santa Clara 178, Guadalasca 406, Cañada Verde 170); u-101 carried Río de Santa Clara's 403 (the catalogue read Bowman's index entry 403 as a GLO number).
- **Rows:** SD 125 renamed Aguaje del Centinela (every value was Centinela's); La Laguna's own patent filled (Bishop J. S. Alemany, Feb. 4, 1859, 4,157.02, map 332: 1881 p. 538 and 1886 p. 8); Los Angeles city lands patentee; Vergeles grantor (Castro, 1835); Pulgas grantee (José Estrada for the children of Luis Argüello, who died in 1830); u-2 grantor (Manuel Castro, prefect); Posolmi spelling; Suisun citation (17 How. 525).
- **Counties:** 182 corrected or filled where the Bancroft catalogue title and the Census county of the grant's map point agree (or, for unmapped rows, from the catalogue; for 10 rows with no catalogue county, from the map point). Held: 3 multi-county u-rows, Mesa de Ojo de Agua, San Luis Gonzaga (polygon may be misplaced), San Joaquín ND 003 (its polygon is held, so a county label would contradict the map).
- **Granting offices:** 27 more (13 Jimeno, 9 Castro of Sept.-Dec. 1835: acting governor; Castro prefect 1839, commandant 1846; Manuel Castro prefect 1846; de la Guerra comandante).
- **docket_relation:** the docket parser read "N.D. 23" as no docket; fixed (sole 643 → 588).
- **Still open, for a ruling:** the era vocabulary (Argüello 1822-25, Victoria 1831); Santa Gertrudes 1846; ND 003 polygon; u-49; u-52/u-126 citations; the maps site's rancho layer (still v1.0).

**Gate fix (2026-12-21):** `acreage_gate.py` used to treat a row as disclosed if it had *any* erratum, so a grantee correction could hide an acreage flag. It now counts only errata on acreage, leagues, patent, name or duplicate fields, plus the accepted list.
