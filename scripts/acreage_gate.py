#!/usr/bin/env python3
"""Acreage gate: run on any register candidate before cutting a release.

Read-only. Prints every row that fails a sanity test and exits 1 if any
row fails that is not listed in data/errata.json (i.e. not yet disclosed).

Why it exists (2026-12-16 audit): the v1.0 register shipped acreages that
had kept only the digit group after the last thousands separator of the
ArcGIS Case1_Summary text ("17.754.73" -> 754, "31, 052.18" -> 52), plus
single-digit slips copied from a secondary list (43,834.27 for 48,834.27).
None of the original checks compared a row with itself or with its map.

Tests
  T1 format    acres < 1,000 while the grant is mapped at >= 10,000 acres,
               or leagues >= 1 (the truncation signature)
  T2 map       acres / mapped polygon area outside 1/3 .. 3
  T3 leagues   acres / (leagues x 4,438.68) outside 1/3 .. 3
  T4 internal  acres differs from round(patent_acres) by more than 1

A flag is a question, not a verdict: settle it from the 1881 GLO table H H
(IA annualreportofco00unse_45, pp. 533-549) and the 1886 Corrected Report
(IA correctedreporto00cali), read off the page images, never the OCR.

Usage: python3 scripts/acreage_gate.py REGISTER.json MAP.json
  MAP.json = california-history-maps/data/ranchos-experimental.json
"""
import json, math, sys

SQ_LEAGUE = 4438.68


def rows(path):
    r = json.load(open(path, encoding="utf-8"))
    return r if isinstance(r, list) else next(v for v in r.values() if isinstance(v, list))


def map_polygons(path):
    out = {}
    def walk(x):
        if isinstance(x, dict):
            if str(x.get("id", "")).startswith("rancho-") and x.get("polygon"):
                out[x["id"]] = x["polygon"]
            for v in x.values():
                walk(v)
        elif isinstance(x, list):
            for v in x:
                walk(v)
    walk(json.load(open(path, encoding="utf-8")))
    return out


def ring_acres(ring):
    lat0 = sum(p[0] for p in ring) / len(ring)
    R = 6371008.8
    pts = [(math.radians(p[1]) * R * math.cos(math.radians(lat0)), math.radians(p[0]) * R) for p in ring]
    a = sum(x1 * y2 - x2 * y1 for (x1, y1), (x2, y2) in zip(pts, pts[1:] + pts[:1]))
    return abs(a) / 2 / 4046.8564224


def poly_acres(poly):
    if isinstance(poly[0][0], (int, float)):
        return ring_acres(poly)
    if isinstance(poly[0][0][0], (int, float)):
        return ring_acres(poly[0]) - sum(ring_acres(h) for h in poly[1:])
    return sum(poly_acres(p) for p in poly)


def num(s):
    if s in (None, ""):
        return None
    try:
        return float(str(s).replace(",", ""))
    except ValueError:
        return None


def leagues(s):
    if not s:
        return None
    try:
        return sum(float(a) / float(b) if "/" in p else float(p)
                   for p in str(s).split() for a, b in [p.split("/") if "/" in p else (p, 1)])
    except (ValueError, ZeroDivisionError):
        return None


def main(reg_path, map_path):
    polys = map_polygons(map_path)
    # 2026-12-21: a row counts as disclosed only if an erratum touches a field these tests
    # look at. Before, ANY erratum (a grantee spelling, a grant year) silenced an acreage flag.
    RELEVANT = ("acre", "league", "patent", "duplicate", "name")
    disclosed = {e["id"] for e in json.load(open("data/errata.json", encoding="utf-8"))["entries"]
                 if any(k in e["field"].lower() for k in RELEVANT)}
    # Rows that fail a test but were checked and found right (each with its reason and source),
    # e.g. a 1-league grant later patented for far more. Kept in audit/gate-accepted.json.
    try:
        accepted = json.load(open("audit/gate-accepted.json", encoding="utf-8"))["rows"]
    except FileNotFoundError:
        accepted = {}
    disclosed |= set(accepted)
    new = 0
    for x in rows(reg_path):
        a, pa, L = num(x.get("acres")), num(x.get("patent_acres")), leagues(x.get("leagues"))
        m = poly_acres(polys[x["id"]]) if x["id"] in polys else None
        flags = []
        if a is not None and a < 1000 and ((m and m >= 10000) or (L and L >= 1)):
            flags.append("T1 format")
        if a and m and m > 200 and not (1 / 3 <= a / m <= 3):
            flags.append(f"T2 map x{a / m:.2f}")
        if a and L and not (1 / 3 <= a / (L * SQ_LEAGUE) <= 3):
            flags.append(f"T3 leagues x{a / (L * SQ_LEAGUE):.2f}")
        if a is not None and pa is not None and abs(round(pa) - a) > 1:
            flags.append("T4 acres!=patent_acres")
        if flags:
            known = x["id"] in disclosed
            new += not known
            print(f"{'errata' if known else 'NEW   '}  {x['id']:40} acres={x.get('acres')} patent={x.get('patent_acres')} "
                  f"leagues={x.get('leagues')} map={round(m) if m else None}  {'; '.join(flags)}")
    print(f"\n{new} flagged row(s) not yet in data/errata.json")
    return 1 if new else 0


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    sys.exit(main(sys.argv[1], sys.argv[2]))
