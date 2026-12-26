#!/usr/bin/env python3
"""Build the Zenodo deposit bundle for register v1.1.0 from the audited candidate.

Usage:
  python3 scripts/make_release_bundle.py DEPOSIT_V10_DIR OUT_DIR [YYYY-MM-DD]

DEPOSIT_V10_DIR is the folder of files actually deposited as v1.0.0 (the diff in
CHANGES-v1.0-to-v1.1.csv is computed against THOSE bytes, not against data/, which
drifted from the deposit on 2026-10-25). The date defaults to today; rebuild on the
day of upload so CITATION.cff, the JSON header and the README carry that date.

Writes six files: ranchos-register.csv, ranchos-register.json,
CHANGES-v1.0-to-v1.1.csv, README.md, CITATION.cff, LICENSE.md. Reads only;
touches nothing in data/.
"""
import csv, datetime, hashlib, io, json, re, sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, "/Users/aodhan/vault-harness/scripts")
import harness_safety as hs

REPO = Path(__file__).resolve().parent.parent
CAND = REPO / "audit" / "v1.1-candidate"
TITLE = "Ranchos of California: A Register of the Land Grants of Alta California"
CONCEPT_DOI = "10.5281/zenodo.22185500"
VERSION = "1.1.0"


def main(dep_dir, out_dir, date):
    hs.check_not_frozen()
    dep = json.load(open(Path(dep_dir) / "ranchos-register.json", encoding="utf-8"))
    cand = json.load(open(CAND / "ranchos-register.json", encoding="utf-8"))
    rows = list(csv.DictReader(open(CAND / "ranchos-register.csv", encoding="utf-8")))
    hdr = list(rows[0].keys())
    D = {r["id"]: r for r in dep["records"]}
    C = {r["id"]: r for r in cand["records"]}
    assert set(D) == set(C) and len(C) == 672, "row sets differ from the v1.0 deposit"

    # ---- every changed value, v1.0 deposit -> v1.1, with its evidence ----
    ch = json.load(open(CAND / "CHANGES.json", encoding="utf-8"))["applied"]
    ev = {}
    for a in ch:
        f = "governor" if a["field"] == "governor+grantor_office" else a["field"]
        ev[(a["id"], f)] = a.get("evidence", "")
    # Supreme Court citations: Hoffman's table, checked against the official reports
    for v in json.load(open(REPO / "audit" / "scotus-verification.json", encoding="utf-8"))["records"]:
        if (v["id"], "scotus_cite") not in ev:
            ev[(v["id"], "scotus_cite")] = (
                f"Hoffman (1862), appendix: \"{v['evidence'].strip()}\" Checked against the "
                f"official reports (Caselaw Access Project metadata): {v.get('reports_case_name', '')}, "
                f"{v.get('us_reports_cite', '')}; verdict {v.get('verdict', '')}.")
    errata = json.load(open(REPO / "data" / "errata.json", encoding="utf-8"))["entries"]
    LABEL = {"grantee": "grantee", "grant year": "year", "granting governor": "governor",
             "adjudication outcome": "outcome", "acres": "acres", "patent acres": "patent_acres",
             "patent date": "patent_date", "name": "name", "leagues": "leagues",
             "glo patent no": "glo_patent_no", "era": "era", "land case": "land_case"}
    LABEL["county"] = "county"; LABEL["supreme court citation"] = "scotus_cite"; LABEL["mapped"] = "mapped"; LABEL["bancroft scan url"] = "bancroft_scan_url"
    for e in errata:  # the disclosed record; combined with the builder's own evidence
        fl = e["field"].lower()
        if fl == "patent" and e["source"].startswith("Encoding fault"):
            targets = ["patent_to"]  # an encoding fix touches only the name
        elif fl == "patent":
            # only the parts this erratum actually changes (2026-12-23: it used to claim all three)
            wp, np_ = [x.strip() for x in (e["was"] or "").split(";")], [x.strip() for x in e["now"].split(";")]
            targets = [f for f, a, b in zip(["patent_to", "patent_date", "patent_acres"],
                                            wp + [""] * 3, np_) if a != b] if len(np_) == 3 else []
        else:
            targets = (["mapped", "portal_url"] if fl == "mapped"  # an unmapped row loses its portal page
                       else ["acres", "patent_acres"] if fl == "acres, patent acres"
                       else [LABEL[fl]] if fl in LABEL else [])
        for t in targets:
            prior = ev.get((e["id"], t), "")
            # the builder records an erratum as "errata DATE: <source, cut at 220>": the same text
            core = re.sub(r"^errata \d{4}-\d{2}-\d{2}: ", "", prior).rstrip(".… ")[:150]
            same = not prior or core in e["source"] or e["source"] in prior
            ev[(e["id"], t)] = e["source"] if same else e["source"] + " | " + prior
    def norm(v):
        return "" if v is None else str(v)
    changes = []
    for i in sorted(C):
        for f in D[i]:
            if norm(D[i][f]) != norm(C[i].get(f)):
                changes.append({"id": i, "name": C[i]["name"], "field": f,
                                "v1_0": norm(D[i][f]), "v1_1": norm(C[i].get(f)),
                                "evidence": ev.get((i, f), "")})
    no_ev = [c for c in changes if not c["evidence"]]
    assert not no_ev, f"{len(no_ev)} changes without evidence, e.g. {no_ev[:3]}"
    by_field = Counter(c["field"] for c in changes).most_common()
    n_rows = len({c["id"] for c in changes})

    # ---- counts for the README ----
    filled = {k: sum(1 for r in rows if (r[k] or "").strip()) for k in hdr}
    outc = Counter(r["outcome"] for r in rows if r["outcome"])
    rel = Counter(r["docket_relation"] for r in rows)
    mapped = Counter(r["mapped"] for r in rows)
    cvals = {r["county"] for r in rows if r["county"]}
    odd = sorted(c for c in cvals if c in ("various", "Colusi"))
    counties = len(cvals - set(odd))
    county_note = ("; " + ", ".join(f"{sum(1 for r in rows if r['county'] == c)} rows carry '{c}'" for c in odd)
                   + " (claims to lands at many missions, so no single county)") if odd else ""
    both = [r for r in rows if r["acres"] and r["patent_acres"]]
    agree = sum(1 for r in both if abs(float(r["patent_acres"].replace(",", "")) - float(r["acres"])) <= 1)
    added_scotus = sum(1 for c in changes if c["field"] == "scotus_cite" and not c["v1_0"])

    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    files = {}

    # CSV: the candidate, byte for byte
    files["ranchos-register.csv"] = (CAND / "ranchos-register.csv").read_bytes()

    # JSON: the candidate's records (v1.0 types kept) under a release header
    head = {"title": TITLE, "version": VERSION, "license": "https://creativecommons.org/licenses/by/4.0/",
            "doi": CONCEPT_DOI, "source": "https://ranchos.archivesofcalifornia.com/",
            "cite": f"Coyne, Aodhan. {TITLE}. Version {VERSION}, 2026. doi:{CONCEPT_DOI}",
            "generated": date, "count": len(cand["records"]), "records": cand["records"]}
    files["ranchos-register.json"] = json.dumps(head, ensure_ascii=False, indent=1).encode("utf-8") + b"\n"

    # CHANGES
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=["id", "name", "field", "v1_0", "v1_1", "evidence"])
    w.writeheader()
    for c in changes:
        w.writerow(c)
    files["CHANGES-v1.0-to-v1.1.csv"] = buf.getvalue().encode("utf-8")

    fields_line = ", ".join(f"`{k}` {v}" for k, v in by_field)
    files["README.md"] = README.format(
        title=TITLE, version=VERSION, date=date, ncols=len(hdr), nchanges=len(changes), nrows=n_rows,
        fields_line=fields_line, doi=CONCEPT_DOI, counties=counties, agree=agree, both=len(both),
        added_scotus=added_scotus, mapped_yes=mapped["yes"], mapped_no=mapped["no"],
        oc=outc["Confirmed"], orj=outc["Rejected"], op=outc["Patented"],
        rel_sole=rel["sole"], rel_primary=rel["primary"], rel_dup=rel["duplicate"],
        rel_share=rel["share_of_grant"], rel_alt=rel["alternate_dating"], rel_unres=rel["unresolved"],
        rel_shared=len(rows) - rel["sole"], dotted=sum(1 for r in rows if "." in (r["land_case"] or "")),
        county_note=county_note, county_changes=sum(1 for c in changes if c["field"] == "county"),
        glo_corrected=sum(1 for c in changes if c["field"] == "glo_patent_no" and c["v1_0"]),
        glo_filled=sum(1 for c in changes if c["field"] == "glo_patent_no" and not c["v1_0"]),
        fixed_scotus=sum(1 for c in changes if c["field"] == "scotus_cite" and c["v1_0"]),
        **{"f_" + k: v for k, v in filled.items()}).encode("utf-8")
    files["CITATION.cff"] = CFF.format(title=TITLE, doi=CONCEPT_DOI, version=VERSION, date=date).encode("utf-8")
    files["LICENSE.md"] = LICENSE.format(title_a="Ranchos of California: A Register of the Land Grants of",
                                         title_b="Alta California", version=VERSION, doi=CONCEPT_DOI).encode("utf-8")

    for name, data in files.items():
        hs.safe_write(out / name, data, verify=lambda p, d=data: p.read_bytes() == d)
    for name in files:
        print(f"{hashlib.md5((out / name).read_bytes()).hexdigest()}  {len((out / name).read_bytes()):>8}  {name}")
    print(f"\n{len(changes)} values changed on {n_rows} rows (vs the v1.0 deposit); by field: {fields_line}")


README = """# {title}

Version {version} · 672 records · generated {date}

A structured register of the land grants made in Alta California under Spanish and
Mexican rule, carried forward through the United States land-claim process that followed
the 1848 cession: each grant is joined to its Land Commission and District Court land
case, to the federal patent that closed the case, and, where one exists, to the U.S.
Supreme Court opinion that decided it.

Live interface: https://ranchos.archivesofcalifornia.com
Errata and the source for every correction: https://ranchos.archivesofcalifornia.com/errata/
Author: Aodhan Coyne (ORCID 0009-0002-8630-3768)
License: CC BY 4.0 (see LICENSE.md)

## Files

| File | Contents |
|---|---|
| `ranchos-register.csv` | The full register, 672 rows, {ncols} columns, UTF-8, comma-delimited, header row. |
| `ranchos-register.json` | The same 672 records as objects under `records`, with a metadata header (`title`, `version`, `license`, `doi`, `source`, `cite`, `generated`, `count`). Types follow v1.0.0: `acres` is an integer; the patent fields, `glo_patent_no`, `bancroft_scan_url` and the two `grantor_office` fields are `null` when empty; the other fields are empty strings when empty. |
| `CHANGES-v1.0-to-v1.1.csv` | Every value that differs from v1.0.0, one line per row and field, with the evidence for the change. |
| `README.md` | This file: field documentation, provenance, and limits. |
| `CITATION.cff` | Machine-readable citation metadata. |
| `LICENSE.md` | Reuse terms. |

## Changes in {version}

{nchanges} values changed in {nrows} rows, compared with the v1.0.0 deposit, and three
columns were added (`grantor_office`, `grantor_office_verbatim`, `docket_relation`). No
row was added or removed. By field: {fields_line}.

- **Acreage, patent dates and map numbers** were compared with the two government
  tables of private land claims (General Land Office, 1881; State Surveyor-General,
  1886), read from the page images. Where both tables agreed against the register, the
  register was corrected. Fourteen acreages had kept only the digits after the last
  thousands separator of their source (17,754.73 stored as 754).
- **Grantees and grant years** were corrected chiefly from the Bancroft land case files,
  and from Hoffman (1862) and Bowman's index notes;
  **granting officers** from the case files (14), and from Bowman's index notes and
  Bancroft's account of each officer's term (the rest).
- **Supreme Court citations:** {added_scotus} added from Hoffman (1862), two of whose page
  numbers were corrected against the official reports; {fixed_scotus} existing citation corrected
  (Suisun: 17 How. 525, not 524).
- **Two era classes added:** `arguello` (Solá and Argüello, Mexican period, 1822-1825)
  and `victoria` (1831), which v1.0.0 lacked; the grants of those years were relabelled.
- **Two map shapes removed:** the duplicate row for land case ND 003 and the row for
  ND 401 (Mesa de Ojo de Agua) carried boundaries that were not their land; both are now
  `mapped` = `no`.
- **Other fixes:** eras brought into line with corrected years and granting
  officers; {county_changes} counties corrected or filled from the Bancroft catalogue
  titles and the grants' mapped locations; patentee names that had been split across
  the patentee and date fields or stored with escape codes; one grant entered under
  another grant's name.
- **Duplicate rows are marked, not removed** (`docket_relation` = `duplicate`).

Every correction is listed, with its source, on the errata page above.

## Scope

672 rows of grants, 1769 to 1846 ({f_year} records carry a year; the earliest entries are
mission and presidio establishments, which are included as land-holding institutions and
flagged in `era`). {mapped_yes} of the 672 are drawn as boundaries on the portal map; the
remaining {mapped_no} are grants for which no surveyed boundary is available, and they are
carried here so that the register is not silently truncated to the mappable subset.
Some grants appear in more than one row (a share of a grant, a duplicate, the same claim
under two dates or two indexes); `docket_relation` marks the {rel_shared} rows that share a docket.

The register is not a claim to be the complete universe of Alta California grants. About
813 claims were filed before the Land Commission and roughly 800 to 850 distinct grants
are usually estimated; 553 are confirmed in the California State Archives count. What is
here is the set that can be documented from the sources below.

## Fields

| Field | Filled | Meaning |
|---|---|---|
| `id` | {f_id} | Stable slug, also the portal page key (`/r/<id>.html`). |
| `name` | {f_name} | Rancho name as carried in the land-case record. |
| `year` | {f_year} | Year of the definitive grant. For a grant made in stages (a provisional concession, then a title), a few rows give the year of the first stage, as Hoffman's 1862 appendix dates the claim; Bowman's index notes in the linked catalogue records give every stage. |
| `era` | {f_era} | Granting regime: `spanish`, `arguello` (Solá and Argüello, Mexican period, 1822-1825), `echeandia`, `victoria` (1831), `figueroa`, `interim` (Gutierrez, Chico, Castro 1835-36), `alvarado`, `micheltorena`, `pico`, plus the institutional classes `mission`, `pueblo`, `presidio`, and `unattributed` where the granting governor is not yet confirmed. It labels the administration in which the grant was made, not the individual who signed. |
| `governor` | {f_governor} | The person who made the definitive grant, normally the governor. v1.0.0 recorded the sitting governor even where someone else made the grant; in v1.1.0 the {f_grantor_office} grants whose granting officer has been checked name the actual grantor (14 against the case file; the others from Bowman's index notes and Bancroft's account of the officers' terms), and `grantor_office` gives the office. Where an original concession was later subdivided, the subdivision's grantor is used. |
| `grantee` | {f_grantee} | Grantee named in the grant. |
| `acres` | {f_acres} | Acreage. Where a patent was issued, this is the patented acreage; otherwise it is the acreage of record in the claim summary. |
| `leagues` | {f_leagues} | Grant size in square leagues (sitios) where the grant states it. |
| `county` | {f_county} | Modern California county the grant falls in ({counties} counties represented){county_note}. |
| `land_case` | {f_land_case} | U.S. land case docket number, `ND nnn` (Northern District) or `SD nnn` (Southern District); {dotted} rows taken from another index write it `N.D. nn` / `S.D. nn`. |
| `outcome` | {f_outcome} | Final disposition of the land claim: `Confirmed` ({oc}), `Rejected` ({orj}), `Patented` ({op}). See the warning below. |
| `patent_to` | {f_patent_to} | Patentee, recorded only where a source states it verbatim. |
| `patent_date` | {f_patent_date} | Date the federal patent issued. |
| `patent_acres` | {f_patent_acres} | Acreage in the patent (agrees with `acres` within one acre in {agree} of the {both} records where both are present). |
| `glo_patent_no` | {f_glo_patent_no} | The grant's number on the General Land Office map of private land claims: the number Bowman's index cites as "No. N General Land Office map", and that the 1881 and 1886 tables print beside each claim. Parts of one grant can share a number. The field keeps its v1.0.0 name. |
| `scotus_cite` | {f_scotus_cite} | Citation to the U.S. Supreme Court opinion deciding the claim. |
| `bancroft_scan_url` | {f_bancroft_scan_url} | The digitized land-case file at the Bancroft Library (digicoll.lib.berkeley.edu). |
| `portal_url` | {f_portal_url} | The grant's page on the portal (mapped grants only). |
| `mapped` | {f_mapped} | `yes` ({mapped_yes}) if the grant has a boundary on the portal map, `no` ({mapped_no}) if not. |
| `grantor_office` | {f_grantor_office} | New in v1.1.0. The office under which the person in `governor` made the grant, where it has been checked (against the case file for 14 grants; from Bowman's index notes and Bancroft's account of the officers' terms for the others): `acting governor`, `prefect`, `alcalde`, `military commandant`, or `governor`. An empty value is not a claim that the office was checked: it is the register's standing assumption that the grant was gubernatorial. |
| `grantor_office_verbatim` | {f_grantor_office_verbatim} | New in v1.1.0. The office as the case file states it, in the original language where the source is Spanish. |
| `docket_relation` | {f_docket_relation} | New in v1.1.0. The row's relation to its land case docket: `sole` ({rel_sole}), the only row on its docket; `primary` ({rel_primary}), the first row of a docket shared with other rows; `share_of_grant` ({rel_share}), a distinct claimant's share of one grant, whose acreage repeats the grant's total; `alternate_dating` ({rel_alt}), the same claim entered twice under different dates; `duplicate` ({rel_dup}), the same claim entered twice; `unresolved` ({rel_unres}), shares a docket but cannot be classed from the register's own values. Only `duplicate` is decided mechanically (the rows are identical apart from `id`, or the case files show one claim under two numbers); the other classes are inferred from the register's values and have not been confirmed against the case files. |

## Sources

- **Bancroft Library land case files** (digicoll.lib.berkeley.edu), whose catalogue records quote Bowman's index. The authority for outcomes. Bowman's patent figures were checked against the two government tables below and corrected wherever both tables agreed against him.
- **General Land Office, *Annual Report of the Commissioner* for 1881, table H H** (list of private land claims in California), and **State Surveyor-General, *Corrected Report of Spanish and Mexican Grants in California* (1886)**, read from the page images, for patent acreage, patent dates and map numbers.
- **Bancroft Library land case maps** (the survey plats filed in the land cases), where the tables and the patent disagree.
- **Online Archive of California finding aid** for the land case collection (EAD XML, 857 cases), for scan URLs and GLO map numbers ({glo_corrected} of which were corrected, and {glo_filled} filled, in v1.1.0 against the two government tables and Bowman's notes).
- **Cris Perez, *Grants of Land in California Made by Spanish or Mexican Authorities* (California State Lands Commission, 1982)**, for patentee and date. OCR'd, therefore treated as unreliable for names on its own.
- **Ogden Hoffman, *Reports of Land Cases Determined in the United States District Court for the Northern District of California* (1862)**, whose appendix tabulates the claims keyed to the Jimeno (1 to 433) and Hartnell (434 to 579) indexes. Land Commission stage only: it cannot see post-1862 patents.
- **The "California Land Grants" ArcGIS project**, whose case summaries supplied grant, governor, date, and acreage fields.
- **U.S. Supreme Court opinions**, linked to the official Library of Congress PDFs.
- **Hubert Howe Bancroft, *History of California*, vols. iii and iv (1885-1886)**, for the terms of governors and acting governors, which decide `era` and `grantor_office`.
- **Zephyrin Engelhardt, *The Missions and Missionaries of California*, vol. iv (1915)**, which prints the Land Commission's opinion in claim 609, for the grants of La Laguna and the College Rancho.

## Known limits

1. **`outcome` is the final disposition, not the Land Commission's first decision.** An earlier build recorded the first decision; 12 grants marked "Rejected" had in fact been patented in the 1860s and 1870s. Those were corrected against the Bancroft files. Any downstream copy of an earlier version carries the error.
2. **Patentee is never inferred from grantee.** An audit of inferred patentees found two of three sampled to be wrong (one patentee had died before the patent issued; one "and brothers" attribution was false). 17 further inferred names were demoted to GLO-number-only. A blank `patent_to` therefore means "not stated in a source", not "no patent".
3. **Boundaries are not included in this deposit.** The portal's mapped polygons derive from the ECAI / UCSD Spanish and Mexican Land Grants dataset, surfaced through the "California Land Grants" ArcGIS project, which compiles them from the U.S. Public Land Survey plats and the confirmed-survey record. They are third-party data, they are surveyed reconstructions rather than legal lines, and they are not redistributed here. `mapped` and `portal_url` point to them on the portal.
4. **Spelling follows the source.** Names appear as the land-case record carries them, without silent normalization, so variants of the same family name occur.
5. **Do not sum acreage over every row.** {rel_shared} rows share a land case docket with another row (`docket_relation`). Some of them repeat one grant's acreage (duplicates, shares of one grant, the same claim under two dates, and a grant drawn as two map pieces), so a sum over every row counts those acres twice. Check each shared docket before totalling.
6. **Compiled with AI assistance against the sources named above.** Verify any record against its linked land case before citing the grant itself.

## Citation

Coyne, Aodhan. *{title}*. Version {version}, 2026. DOI: {doi} (resolves to the latest version).
"""

CFF = """cff-version: 1.2.0
message: "If you use this register, please cite it as below. Verify any grant against its linked land case before citing the grant itself."
title: "{title}"
type: dataset
authors:
  - family-names: Coyne
    given-names: Aodhan
    orcid: "https://orcid.org/0009-0002-8630-3768"
doi: {doi}
repository-code: "https://github.com/Aodhanm/ranchos-portal"
url: "https://ranchos.archivesofcalifornia.com/"
abstract: >-
  A structured register of the 672 documented land grants made in Alta
  California under Spanish and Mexican rule, 1769 to 1846, each joined to
  its United States land case, to the federal patent that closed the case,
  and, where one exists, to the Supreme Court opinion that decided it.
  Fields cover grantee, granting governor and era, acreage in acres and
  square leagues, county, land case docket, final disposition, patentee,
  patent date and acreage, General Land Office map number, and a deep
  link to the digitized land case file at the Bancroft Library. Compiled
  from the Bancroft land case files, the Online Archive of California
  finding aid, Perez (1982), Hoffman (1862), and the General Land Office
  and Surveyor-General tables of private land claims (1881, 1886).
keywords:
  - California history
  - land grants
  - ranchos
  - Mexican California
  - Spanish borderlands
  - land tenure
  - public land survey
  - digital humanities
license: CC-BY-4.0
version: {version}
date-released: "{date}"
"""

LICENSE = """# License

The register in this deposit (`ranchos-register.csv`, `ranchos-register.json`,
`CHANGES-v1.0-to-v1.1.csv`, and the documentation in `README.md`) is licensed
**Creative Commons Attribution 4.0 International (CC BY 4.0)**:
https://creativecommons.org/licenses/by/4.0/

You may share and adapt it, including commercially, provided you give credit.

Suggested attribution:

> Coyne, Aodhan. *{title_a}
> {title_b}*, v{version}, 2026. DOI: {doi}.
> CC BY 4.0.

## Third-party material not covered by this license

- **Boundary polygons.** Not included in this deposit. They derive from the ECAI / UCSD
  Spanish and Mexican Land Grants dataset via the "California Land Grants" ArcGIS
  project, and their terms are set by those sources.
- **Linked scans and images.** The Bancroft Library land case files, the diseño images,
  and the Library of Congress opinion PDFs are linked, not redistributed. Rights in those
  materials rest with the holding institutions; the Bancroft land case maps are public
  domain and credited as such on the portal.
- **Underlying facts** taken from Hoffman (1862), Perez (1982), the General Land Office
  patent record, and published court opinions are matters of public record. The
  compilation, structure, joins, and corrections are the licensed contribution here.
"""

if __name__ == "__main__":
    if len(sys.argv) not in (3, 4):
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv) == 4 else datetime.date.today().isoformat())
