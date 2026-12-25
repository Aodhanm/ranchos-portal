#!/usr/bin/env python3
"""Build a v1.1 candidate register from the staged corrections. Publishes nothing.

Writes to audit/v1.1-candidate/ so data/ranchos-register.{csv,json} stay
byte-identical to the Zenodo v1.0 deposit until Aodhan decides to cut v1.1.
Nothing here reaches the live site.

What it applies:
  1. Field corrections from audit/proposed-corrections-consolidated.json, but
     ONLY where the grader supplied an unambiguous replacement value. A
     correction whose text is an explanation rather than a value is reported as
     needing a human, not guessed at.
  2. Supreme Court citations from audit/proposed-scotus-citations.json, into the
     blank scotus_cite column.
  3. A docket_relation column from audit/proposed-docket-relation.json.
  4. grantor_office and grantor_office_verbatim columns from
     audit/grantor-office.json, for the grants whose granting officer was NOT a
     governor. Those corrections used to be deferred wholesale: the register had
     nowhere to say "an alcalde made this grant", so naming the alcalde in the
     governor column would have asserted he was governor. With the office
     recorded the name can be corrected without the false claim.

What it deliberately does NOT do:
  * It does not delete or suppress the four byte-identical duplicate rows. They
    are marked docket_relation=duplicate and left in place. Whether the register
    holds 672 rows or 668 is an editorial ruling about the sources, not a
    mechanical de-duplication, and three of the four need a case file to settle.
  * It does not touch outcome values resolved only at the weaker hoffman-table
    evidence tier.

Usage: python3 scripts/build_v11_candidate.py
"""
import csv
import json
import re
import sys
from collections import Counter
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
OUT = REPO / "audit" / "v1.1-candidate"

# A correction is applied only if its text yields a clean value. These patterns
# are deliberately strict: a wrong automated "correction" is worse than a
# deferred one, because it looks authoritative.
VALUE = [
    re.compile(r"^\s*([A-Z][\w'áéíóúñÁÉÍÓÚÑ.\- ]{2,60}?)\s*(?:,|\.|$| per | according)"),
    re.compile(r"^\s*(1[78]\d\d)\b"),
]


# Graders write "<value>, per the grant decree of ... 'quoted Spanish'". The value
# is the leading segment; the rest is the citation that makes it trustworthy.
# An earlier version length-checked the WHOLE string before extracting, so every
# well-cited correction was rejected for being long, which deferred 104 perfectly
# usable grantee corrections. Extract first, then judge the extracted value.
# "\.\s" as a boundary truncates "Juan B. Alvarado" to "Juan B", so a single
# initial followed by a stop does not end the value.
# Do NOT break on "(": graders write the Spanish form inline, as in
# "Charles William (Carlos Guillermo) Flugge", and breaking there truncates the
# surname off. Capture through to a real terminator, then strip parentheticals.
# Graders also separate value from citation with a dash, as in
# "Francisco Lopez and Jose Arellanes - concession decree" and
# "Rejected - D.C. decree 19 Feb 1862". Both hyphen and em dash terminate.
LEAD = re.compile(r"^\s*([^,;]{2,80}?)\s*(?:,|;|\s[-\u2013\u2014]\s|\bper\b"
                  r"|(?<![A-Z])\.\s|$)")
# A captured verb means the regex swallowed a clause, not a name:
# "Nicolas Gutierrez granted El Molino" is a sentence, not a value.
VERBY = re.compile(r"\b(granted|took|held|issued|signed|petitioned|bought|died|"
                   r"was|were|is|are|had|made|acted)\b", re.I)
PROSE = re.compile(r"\b(should|appears|probably|unclear|cannot|needs|structural|"
                   r"split|cannot be|cf\.|NOT )\b", re.I)
# A correction naming an office rather than a person is a CATEGORY correction:
# it says the grantor was not a governor at all. Squeezing the name into the
# governor column alone would assert he WAS governor, so these are handled
# separately, through audit/grantor-office.json, which carries the office too.
# Anything that file does not cover is still deferred here rather than guessed.
OFFICE = re.compile(r"\b(alcalde|prefect|vocal|junta|acting|interino|ayuntamiento|"
                    r"commandant|delegated|in exercise of|ex-officio|military)\b", re.I)


def clean_value(text, field):
    if not text:
        return None
    t = text.strip()
    if field == "year":
        m = re.match(r"^\s*(1[78]\d\d)\b", t)
        return m.group(1) if m else None
    if field == "governor" and OFFICE.search(t):
        return None
    # graders sometimes labelled the value ("Original grantees = Lucas Olivera",
    # "Grantee = Cesario Lataillade", "Don Jose Mariano Estrada"); strip the label
    t = re.sub(r"^(?:original\s+)?grantees?\s*=\s*", "", t, flags=re.I)
    t = re.sub(r"^(?:Don|Do[nñ]a)\s+", "", t)
    m = LEAD.match(t)
    if not m:
        return None
    v = m.group(1)
    # An unbalanced "(" means the capture ended inside a gloss, e.g.
    # "William Dickey (Sp" or "Jose Joaquin de la Torre (grant of June 22".
    # Cut back to before it rather than keeping the fragment.
    if v.count("(") != v.count(")"):
        v = v.split("(")[0]
    v = re.sub(r"\s*\([^)]*\)\s*", " ", v)                    # drop inline glosses
    v = re.sub(r"\s{2,}", " ", v).strip(" .,'\"")
    if not (2 < len(v) <= 60) or PROSE.search(v) or VERBY.search(v):
        return None
    if not re.match(r"^[A-Z0-9]", v):
        return None
    # a personal name needs a surname; a lone forename or initial is a truncation
    if field in ("governor", "grantee", "patent_to") and len(v.split()) < 2:
        return None
    return v


def main():
    rows = list(csv.DictReader(open(REPO / "data" / "ranchos-register.csv", encoding="utf-8")))
    hdr = list(rows[0].keys())
    idx = {r["id"]: r for r in rows}

    corr = json.load(open(REPO / "audit" / "proposed-corrections-consolidated.json",
                          encoding="utf-8"))["corrections"]
    rel = json.load(open(REPO / "audit" / "proposed-docket-relation.json",
                         encoding="utf-8"))["relation"]
    scotus = json.load(open(REPO / "audit" / "proposed-scotus-citations.json",
                            encoding="utf-8"))["records"]
    office_path = REPO / "audit" / "grantor-office.json"
    office = ({o["id"]: o for o in
               json.load(open(office_path, encoding="utf-8"))["records"]}
              if office_path.exists() else {})

    tally = Counter()
    applied, deferred = [], []
    for c in corr:
        r = idx.get(c["id"])
        if not r:
            tally["record not in register"] += 1
            continue
        f = c["field"]
        if f not in r:
            tally["field not exported"] += 1
            continue
        if f == "governor" and c["id"] in office:
            continue          # handled below, with its office
        v = clean_value(c.get("correction"), f)
        if not v:
            tally["deferred: correction is prose, not a value"] += 1
            deferred.append({**c, "reason": "no unambiguous replacement value"})
            continue
        if (r[f] or "").strip() == v:
            tally["already correct"] += 1
            continue
        applied.append({"id": c["id"], "field": f, "from": r[f], "to": v,
                        "evidence": (c.get("evidence") or "")[:220]})
        r[f] = v
        tally["applied"] += 1

    # The staged citations were taken as printed in Hoffman and only ever checked
    # structurally. scripts/verify_scotus_cites.py has now read them against the
    # official reports: two carry a WRONG PAGE NUMBER in the printed table, and
    # both are fixed by the claimant Hoffman's own entry names (Bolsa de Tomales
    # 22 How. 87 to 89, United States v. Galbraith; Nemshas 24 How. 151 to 131,
    # United States v. Chana). Prefer the verified citation where one exists.
    ver_path = REPO / "audit" / "scotus-verification.json"
    verified = ({v["id"]: v for v in
                 json.load(open(ver_path, encoding="utf-8"))["records"]}
                if ver_path.exists() else {})
    for s in scotus:
        r = idx.get(s["id"])
        if r is None or (r.get("scotus_cite") or "").strip():
            continue
        v = verified.get(s["id"], {})
        pc = v.get("proposed_correction")
        if pc:
            r["scotus_cite"] = pc["cite"]
            applied.append({"id": s["id"], "field": "scotus_cite",
                            "from": "", "to": pc["cite"],
                            "evidence": pc["why"][:220]})
            tally["scotus citation added, page corrected against the reports"] += 1
        else:
            # Hoffman prints "23 Howard, 273"; the register's own style (v1.0) is "23 How. 273".
            r["scotus_cite"] = re.sub(r"\bHoward\b,?", "How.", s["hoffman_scotus_cite"]).replace("How. .", "How.")
            tally["scotus citation added"] += 1

    # The granting officer and his office. An EMPTY grantor_office is not a claim
    # that the office was checked; it is the register's standing assumption that
    # the grant was gubernatorial, which holds for the great majority and has not
    # been separately verified row by row.
    for col in ("grantor_office", "grantor_office_verbatim"):
        if col not in hdr:
            hdr.append(col)
    for r in rows:
        r.setdefault("grantor_office", "")
        r.setdefault("grantor_office_verbatim", "")
    for rid, o in office.items():
        r = idx.get(rid)
        if r is None:
            tally["office record not in register"] += 1
            continue
        was = r["governor"]
        r["governor"] = o["grantor_name"]
        r["grantor_office"] = o["office"]
        r["grantor_office_verbatim"] = o["office_verbatim"]
        applied.append({"id": rid, "field": "governor+grantor_office",
                        "from": was, "to": f'{o["grantor_name"]} ({o["office"]})',
                        "evidence": (o.get("evidence") or "")[:220]})
        tally["applied"] += 1
        tally["grantor office recorded"] += 1
        # Some grantor corrections drag a dependent field with them. Micheltorena
        # was not governor in 1834 and Jose Castro was not a Spanish governor in
        # 1820, so changing the name alone would leave the row contradicting
        # itself. Those rows carry an explicit also_changes block with its reason;
        # a correction that needed one and did not have it stayed deferred.
        for f2, v2 in (o.get("also_changes") or {}).items():
            if f2 not in r:
                tally["dependent field not exported"] += 1
                continue
            applied.append({"id": rid, "field": f2, "from": r[f2], "to": v2,
                            "evidence": "dependent on the grantor correction: "
                                        + (o.get("also_changes_why") or "")[:180]})
            r[f2] = v2
            tally["applied"] += 1
            tally["dependent field change"] += 1

    if "docket_relation" not in hdr:
        hdr.append("docket_relation")
    for r in rows:
        r["docket_relation"] = rel.get(r["id"], "sole")

    # 5. The public errata page (data/errata.json), applied LAST so the disclosed record
    # wins (added 2026-12-21). Until then this builder read only the September
    # consolidated corrections, so every acreage, patent, name and leagues correction
    # made since (the 2026-12-16/21 audits) would have been left out of v1.1.
    # An erratum whose "now" is prose rather than a value is deferred, never guessed.
    before = {(a["id"], a["field"]): a["to"] for a in applied}
    errata = json.load(open(REPO / "data" / "errata.json", encoding="utf-8"))["entries"]
    FIELD = {"grantee": "grantee", "grant year": "year", "granting governor": "governor",
             "adjudication outcome": "outcome", "acres": "acres", "patent acres": "patent_acres",
             "patent date": "patent_date", "name": "name", "leagues": "leagues",
             "glo patent no": "glo_patent_no",
             # 2026-12-23: these two were "unknown field" and deferred, which only
             # worked because the September path had staged the same values
             "era": "era", "land case": "land_case", "county": "county",
             "supreme court citation": "scotus_cite", "mapped": "mapped",
             "bancroft scan url": "bancroft_scan_url"}
    NUM = re.compile(r"^\s*([\d,]+(?:\.\d+)?)\s*$")
    def put(rid, f, v, e):
        r = idx[rid]
        if (r.get(f) or "").strip() == v:
            tally["errata: already so"] += 1
            return
        prior = before.get((rid, f))
        if prior is not None and prior != v:
            tally["errata: overrides an earlier staged value"] += 1
        applied.append({"id": rid, "field": f, "from": r.get(f, ""), "to": v,
                        "evidence": ("errata " + e["date"] + ": " + e["source"])[:220]})
        r[f] = v
        tally["errata: applied"] += 1
    for e in errata:
        rid, fld, now = e["id"], e["field"], (e["now"] or "").strip()
        if rid not in idx:
            tally["errata: record not in register"] += 1
            continue
        try:
            # 2026-12-25: "(blank)" empties a field whose value was borrowed from another
            # record or describes something else; nothing is put in its place
            if now.lower().startswith("(blank") and fld != "leagues":
                tgt = {"acres": "acres"}.get(fld) or FIELD.get(fld)
                if not tgt:
                    raise ValueError("no field to blank")
                put(rid, tgt, "", e)
                continue
            if fld in ("acres", "acres, patent acres"):
                m = NUM.match(now)
                if not m:
                    raise ValueError("not a number")
                put(rid, "acres", str(int(float(m.group(1).replace(",", "")))), e)
                if fld == "acres, patent acres":
                    put(rid, "patent_acres", m.group(1), e)
            elif fld == "patent acres":
                if not NUM.match(now):
                    raise ValueError("not a number")
                put(rid, "patent_acres", now, e)
            elif fld == "grant year":
                m = re.match(r"^\s*(1[78]\d\d)\b", now)
                if not m:
                    raise ValueError("no year")
                put(rid, "year", m.group(1), e)
            elif fld == "adjudication outcome":
                put(rid, "outcome", re.split(r"\s*[(;]", now)[0].strip(), e)
            elif fld == "granting governor":
                put(rid, "governor", re.sub(r"\s*\([^)]*\)", "", now).strip(), e)
            elif fld == "leagues" and now.lower().startswith("(blank"):
                # 2026-12-24: a size the grant does not state is removed, not replaced
                put(rid, "leagues", "", e)
            elif fld == "leagues":
                # Bowman's "about 7" is kept in the evidence; the column stays numeric
                m = re.match(r"^\s*(?:about\s+)?(\d+(?:\.\d+)?)", now)
                if not m:
                    raise ValueError("no number")
                put(rid, "leagues", m.group(1), e)
            elif fld == "patent" and not now.startswith("Not "):
                parts = [p.strip() for p in now.split(";")]
                m = re.match(r"^([\d,]+\.\d+) acres$", parts[-1]) if len(parts) == 3 else None
                if not m:
                    raise ValueError("not 'to; date; N acres'")
                put(rid, "patent_to", parts[0], e)
                put(rid, "patent_date", parts[1], e)
                put(rid, "patent_acres", m.group(1), e)
            elif fld == "duplicate row":
                put(rid, "docket_relation", "duplicate", e)
            elif fld == "grantee":
                # errata values are curated, so take them whole unless they read as prose
                # (clean_value would cut "Marcelo, Pío and Cristóbal" at the first comma)
                if len(now) > 80 or PROSE.search(now) or VERBY.search(now) or ":" in now:
                    raise ValueError("prose, not a value")
                put(rid, "grantee", now, e)
            elif fld == "patent" and now.startswith("Not ") and rid == "rancho-laguna":
                # the erratum says the row's patent figures belong to the College Rancho
                # (the other property in claim 609) and La Laguna's own are unknown:
                # blank them rather than ship them on the wrong property
                for f in ("patent_to", "patent_date", "patent_acres", "glo_patent_no"):
                    put(rid, f, "", e)
            elif fld in FIELD:
                put(rid, FIELD[fld], now, e)
            else:
                raise ValueError("unknown field")
        except ValueError as why:
            tally["errata: deferred (" + str(why) + ")"] += 1
            deferred.append({"id": rid, "field": fld, "correction": now,
                             "reason": "errata entry is not a clean value: " + str(why)})

    # an unmapped row has no portal page (2026-12-24: ND 003's wrong shape was removed)
    for r in rows:
        if (r.get("mapped") or "").strip() == "no":
            r["portal_url"] = ""

    # 6. Re-check docket_relation against the FINAL values (2026-12-22). The column was
    # proposed from the v1.0 values; 'share_of_grant' means every row on the docket
    # repeats one patent acreage. Where the corrections above broke that (La Laguna's
    # patent figures were blanked as the College Rancho's), the label no longer holds,
    # so those rows fall back to 'unresolved', which is what the proposing script's own
    # rule gives on these values.
    def dkey(r):
        m = re.match(r"\s*([NS])\.?\s*D\.?\s*0*(\d+)", r.get("land_case") or "")
        return (m.group(1), int(m.group(2))) if m else None
    groups = {}
    for r in rows:
        groups.setdefault(dkey(r), []).append(r)
    broken = []   # decide every group first, then relabel, so order cannot matter
    for r in rows:
        if r["docket_relation"] == "share_of_grant":
            g = [o for o in groups[dkey(r)] if o["docket_relation"] == "share_of_grant"]
            if len({(o.get("patent_acres") or "") for o in g}) != 1 or not (r.get("patent_acres") or ""):
                broken.extend(g)
    for r in {id(o): o for o in broken}.values():
        r["docket_relation"] = "unresolved"
        tally["docket_relation: share_of_grant no longer holds -> unresolved"] += 1

    OUT.mkdir(parents=True, exist_ok=True)
    with open(OUT / "ranchos-register.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=hdr)
        w.writeheader()
        for r in rows:
            w.writerow(r)
    # 2026-12-22: keep the JSON conventions of the v1.0 deposit, so v1.1 does not change
    # any field's type under a reuser: acres is an integer (null when blank), and the
    # optional fields that v1.0 wrote as null when empty stay null. The CSV is unaffected.
    NULL_WHEN_EMPTY = ("patent_to", "patent_date", "patent_acres", "glo_patent_no",
                       "bancroft_scan_url", "grantor_office", "grantor_office_verbatim")
    def typed(r):
        o = dict(r)
        a = (o.get("acres") or "").replace(",", "").strip()
        o["acres"] = int(a) if a else None
        for f in NULL_WHEN_EMPTY:
            if f in o and not (o[f] or "").strip():
                o[f] = None
        return o
    (OUT / "ranchos-register.json").write_text(json.dumps(
        {"title": "Ranchos of California: A Register of the Land Grants of Alta California",
         "version": "1.1-candidate", "license": "https://creativecommons.org/licenses/by/4.0/",
         "note": ("CANDIDATE, not published. Corrections from the accuracy audit and the "
                  "case-file census applied, then every value correction on the public errata page "
                  "(data/errata.json) applied last; Supreme Court citations from Hoffman added; "
                  "docket_relation added. The four byte-identical duplicate rows are MARKED, "
                  "not removed: whether the register holds 672 rows or 668 is an editorial "
                  "ruling, not a mechanical de-duplication."),
         "count": len(rows), "records": [typed(r) for r in rows]}, ensure_ascii=False, indent=1), encoding="utf-8")
    (OUT / "CHANGES.json").write_text(json.dumps(
        {"applied": applied, "deferred_for_a_human": deferred,
         "tally": dict(tally.most_common())}, ensure_ascii=False, indent=1), encoding="utf-8")

    print("v1.1 CANDIDATE (published files untouched)\n")
    for k, v in tally.most_common():
        print(f"  {v:4d}  {k}")
    print(f"\n  rows {len(rows)} (unchanged; 4 duplicates marked, not removed)")
    print(f"  docket_relation: {dict(Counter(r['docket_relation'] for r in rows).most_common())}")
    offs = Counter(r["grantor_office"] for r in rows if r["grantor_office"])
    print(f"  grantor_office:  {dict(offs.most_common())} "
          f"({sum(offs.values())} of {len(rows)}; the rest are recorded as gubernatorial)")
    print(f"\nwrote {OUT.relative_to(REPO)}/")
    return 0


if __name__ == "__main__":
    sys.exit(main())
