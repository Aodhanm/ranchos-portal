#!/usr/bin/env python3
"""Carry the v1.0 -> v1.1 register corrections into the portal's DATA object.

Usage:
  python3 scripts/sync_portal_to_v11.py DEPOSIT_V10_DIR            # dry run: report only
  python3 scripts/sync_portal_to_v11.py DEPOSIT_V10_DIR --write    # rewrite ranchos-data.js

Every page and the map read DATA in ranchos-data.js, which until now carried the
v1.0 values, so the grant pages showed figures the errata page says are wrong.
This applies exactly the delta between the v1.0 deposit and the v1.1 candidate:
  * a field is changed only where DATA still holds the v1.0 value (anything else
    is reported as a conflict and left alone);
  * the prose summary is patched only by replacing the exact old value, once;
    a summary where the old value is absent or ambiguous is reported, not guessed;
  * grantor_office / grantor_office_verbatim are added where v1.1 has them, so a
    grant made by an alcalde or acting governor is not shown as "Gov.";
  * new Supreme Court citations get their Library of Congress U.S. Reports PDF.
Nothing outside the DATA object changes; DATA round-trips byte for byte.
"""
import json, re, sys
from pathlib import Path

sys.path.insert(0, "/Users/aodhan/vault-harness/scripts")
import harness_safety as hs

REPO = Path(__file__).resolve().parent.parent
JS = REPO / "ranchos-data.js"
SIMPLE = ["name", "year", "era", "governor", "grantee", "acres", "leagues", "county", "land_case", "outcome"]
PATENT = {"patent_to": "to", "patent_date": "date", "patent_acres": "acres", "glo_patent_no": "glo"}


def n(v):
    return "" if v is None else str(v).strip()


def loc_url(cite):
    """Library of Congress PDF for a Howard / Wallace / U.S. citation, else None."""
    m = re.match(r"(\d+) (How\.|Wall\.|U\.S\.) (\d+)$", cite.strip())
    if not m:
        return None
    v, rep, p = int(m.group(1)), m.group(2), int(m.group(3))
    vol = v + 41 if rep == "How." else v + 67 if rep == "Wall." else v
    return (f"https://tile.loc.gov/storage-services/service/ll/usrep/usrep{vol:03d}/"
            f"usrep{vol:03d}{p:03d}/usrep{vol:03d}{p:03d}.pdf")


def main(dep_dir, write):
    s = JS.read_text(encoding="utf-8")
    m = re.search(r"const\s+DATA\s*=\s*", s)
    i = s.index("{", m.end())
    D, j = json.JSONDecoder().raw_decode(s[i:])
    assert json.dumps(D, ensure_ascii=False, separators=(",", ":")) == s[i:i + j], "DATA does not round-trip"
    P = {r["id"]: r for r in D["records"]}
    color = {l["id"]: l["color"] for l in D["legend"]}
    V0 = {r["id"]: r for r in json.load(open(Path(dep_dir) / "ranchos-register.json", encoding="utf-8"))["records"]}
    V1 = {r["id"]: r for r in json.load(open(REPO / "audit/v1.1-candidate/ranchos-register.json", encoding="utf-8"))["records"]}
    # 2026-12-23: the previous committed candidate is also a known starting point. A field the
    # portal took from an earlier candidate, and which a later correction changed back or
    # onward, must follow it (otherwise a withdrawn correction would stay on the site).
    import subprocess
    PREV = {r["id"]: r for r in json.loads(subprocess.check_output(
        ["git", "show", "HEAD:audit/v1.1-candidate/ranchos-register.json"], cwd=REPO))["records"]}

    applied, conflicts, summ_todo, url_todo = [], [], [], []
    for rid, new in V1.items():
        r, old, prev = P.get(rid), V0[rid], PREV.get(rid, {})
        if r is None:
            continue
        summ = r.get("summary") or ""
        # ---- case-file link (2026-12-25): a link that v1.1 blanks because it was borrowed from
        # another claim leaves the portal too, with the diseños joined through that claim ----
        if (not n(new.get("bancroft_scan_url")) and n(old.get("bancroft_scan_url"))
                and n(r.get("scan_url")) == n(old.get("bancroft_scan_url"))):
            r["scan_url"] = None
            r["disenos"] = []
            r["dz_n"] = 0
            applied.append((rid, "scan_url+disenos", n(old.get("bancroft_scan_url")), ""))
        # ---- simple fields ----
        for f in SIMPLE:
            cur_raw = r.get(f)
            if n(cur_raw) == n(new.get(f)):
                continue  # already carries the v1.1 value
            if n(cur_raw) not in (n(old.get(f)), n(prev.get(f))):
                conflicts.append((rid, f, n(cur_raw), n(old.get(f)), n(new.get(f))))
                continue
            r[f] = new.get(f) if f != "acres" else new.get("acres")
            applied.append((rid, f, n(cur_raw), n(new.get(f))))
            if f == "era":
                r["color"] = color[new["era"]]
            # summary: replace the old value only in its fixed position in the sentence,
            # and only if that phrase occurs exactly once; otherwise report it
            o, w = n(cur_raw), n(new.get(f))
            if f in ("era", "leagues", "name") or not o:
                continue
            form = {"year": ("Granted {}", "Granted {}"), "governor": ("by Gov. {}", "\x00GOV\x00"),
                    "county": ("Present-day {} County.", "Present-day {} County."),
                    "grantee": (" to {}.", " to {}."), "land_case": ("land case {}", "land case {}"),
                    "outcome": (": {}.", ": {}."), "acres": ("{} acres", "{} acres")}[f]
            if f == "acres":
                o = f"{cur_raw:,}" if isinstance(cur_raw, int) else ""
                w = f"{new['acres']:,}" if new.get("acres") is not None else ""
            phrase = form[0].format(o)
            # the other fixed forms some summaries use
            if summ.count(phrase) != 1:
                alt = {"governor": "by {}", "grantee": "Grantee: {}."}.get(f)
                if alt and summ.count(alt.format(o)) == 1:
                    phrase = alt.format(o)
                    if f == "grantee":
                        form = (alt, alt)
            cnt = summ.count(phrase)
            if cnt == 1 and f == "governor" and not w:
                summ = summ.replace(" " + phrase, "", 1)   # grantor no longer established
            elif cnt == 1 and (w or f == "governor"):
                summ = summ.replace(phrase, form[1].format(w) if f != "governor" else form[1])
            elif o in summ:
                summ_todo.append((rid, f, o, w, r.get("summary")))
        # ---- granting officer ----
        off = n(new.get("grantor_office"))
        if off:
            r["grantor_office"] = off
            if n(new.get("grantor_office_verbatim")):
                r["grantor_office_verbatim"] = n(new.get("grantor_office_verbatim"))
            applied.append((rid, "grantor_office", "", off))
        # an office added without a change of name (e.g. Jimeno, acting governor): fix the title
        if off and off.lower() != "governor" and ";" not in off and "\x00GOV\x00" not in summ:
            ph = f"by Gov. {n(new.get('governor'))}"
            if summ.count(ph) == 1:
                summ = summ.replace(ph, f"by {off} {n(new.get('governor'))}")
        if "\x00GOV\x00" in summ:
            title = "Gov." if (not off or off.lower() == "governor") else off
            summ = summ.replace("\x00GOV\x00", f"by {title} {n(new.get('governor'))}")
        if summ != (r.get("summary") or ""):
            r["summary"] = summ
        # ---- patent ----
        for f, k in PATENT.items():
            pt = r.get("patent") or {}
            if n(pt.get(k)) == n(new.get(f)):
                continue  # already carries the v1.1 value
            if n(pt.get(k)) not in (n(old.get(f)), n(prev.get(f))):
                conflicts.append((rid, f, n(pt.get(k)), n(old.get(f)), n(new.get(f))))
                continue
            if n(new.get(f)):
                pt[k] = n(new.get(f))
            else:
                pt.pop(k, None)
            if pt:
                r["patent"] = pt
            else:
                r.pop("patent", None)
            applied.append((rid, f, n(old.get(f)), n(new.get(f))))
        # a patent whose figures now differ from v1.0 no longer rests on its old source alone
        pt = r.get("patent") or {}
        if pt.get("source") and "corrected" not in pt["source"] and any(
                n(old.get(f)) != n(new.get(f)) for f in PATENT):
            pt["source"] = pt["source"] + "; corrected, see the errata page"
        # ---- Supreme Court citation ----
        have = "; ".join(c.get("cite", "") for c in (r.get("scotus") or []))
        if n(have) != n(new.get("scotus_cite")):
            if n(have) not in (n(old.get("scotus_cite")), n(prev.get("scotus_cite"))):
                conflicts.append((rid, "scotus_cite", have, n(old.get("scotus_cite")), n(new.get("scotus_cite"))))
            else:
                lst = []
                for c in n(new.get("scotus_cite")).split(";"):
                    c = c.strip()
                    u = loc_url(c)
                    if not u:
                        url_todo.append((rid, c))
                    lst.append({"cite": c, "url": u})
                r["scotus"] = lst
                applied.append((rid, "scotus_cite", n(old.get("scotus_cite")), n(new.get("scotus_cite"))))

    # ---- hand fixes to summaries (2026-12-23), each an exact phrase, applied only if present ----
    HAND = {
        "rancho-laguna-seca-1": ("Granted 1823.", "Granted 1834."),
        "rancho-san-antonio-2": ("Grantee: Antonio Peralta. 15,206 acres.", "Grantee: Luís María Peralta. 15,207 acres."),
        "rancho-san-antonio-3": ("Grantee: Antonio Peralta. 15,206 acres.", "Grantee: Luis María Peralta. 15,207 acres."),
        "rancho-san-bernardo-1": ("Grantee: Maria Antonio [ie. Antonia] Snook.", "Grantee: Jose Francisco Snook."),
        "rancho-yokaya": (" Later confirmed on appeal.", ""),
        "rancho-molinos": ("Granted 1836 by governor; acting governor Jose Figueroa; Nicolas Gutierrez to J. B. R. Cooper.",
                           "Granted 1836 by acting governor Nicolas Gutierrez, on a grant of 1833 by Gov. Jose Figueroa, to J. B. R. Cooper."),
        "rancho-cienegas": ("Granted 1822 or 1823 to Francisco Abila; a concession of 1823 by Jose de la Guerra y Noriega is cited.",
                            "Granted 1822 or 1823 by military commandant Jose de la Guerra y Noriega to Francisco Abila."),
    }
    HAND["rancho-potrero-rincon-san-pedro-reglado"] = (
        "Granted 1842 under Jose E. Estrada (Prefect); Jose Jimeno to Jose R. Buelna; Jose Arana.",
        "Two tracts: one granted 15 Aug. 1842 to Jose Arana (Board decree); for Jose R. Buelna's tract no dated grant survives.")
    # 2026-12-25: the row is the Arana tract; the grantors are those of the Board decree
    HAND_POTRERO_2 = ("Two tracts: one granted 15 Aug. 1842 to Jose Arana (Board decree); for Jose R. Buelna's tract no dated grant survives.",
                      "Granted 15 Aug. 1842 by José Bolcoff and Manuel Jimeno to José Arana (Board decree); the same case also confirmed José R. Buelna's tract, the Mesa del Ojo de Agua.")
    # 2026-12-24: SD 272 is a part of the 1834 grant, bought in 1841; the 1846 augmentation was rejected.
    HAND["rancho-santa-gertrudes"] = (
        "Granted 1834 by Gov. Figueroa to Josefa Cota de Nieto.",
        "Part of the Santa Gertrudes granted 1834 by Gov. Figueroa to Josefa Cota de Nieto, bought from her by Tomás Sánchez Colima in 1841; his claim to an augmentation granted by Pío Pico in 1846 was rejected.")
    # 2026-12-25: Alcatraz's 365 acres were the three islands of the Limantour claim (blanked);
    # Jimeno granted Mare Island provisionally as acting governor, Alvarado in fee
    HAND["rancho-alcatraz"] = (" 365 acres. U.S. land case ND 429", " U.S. land case ND 429")
    HAND["rancho-mare-island"] = ("granted 1840 by Gov. Jimeno and 1841 by Gov. Alvarado to Victor Castro",
                                  "granted provisionally in 1840 by acting governor Jimeno and in fee in 1841 by Gov. Alvarado to Victor Castro")
    _p = P.get("rancho-potrero-rincon-san-pedro-reglado")
    if _p and (_p.get("summary") or "").count(HAND_POTRERO_2[0]) == 1:
        _p["summary"] = _p["summary"].replace(*HAND_POTRERO_2)
        applied.append(("rancho-potrero-rincon-san-pedro-reglado", "summary (hand)",) + HAND_POTRERO_2)
    for rid, (a, b) in HAND.items():
        r = P.get(rid)
        if r and (r.get("summary") or "").count(a) == 1:
            r["summary"] = r["summary"].replace(a, b)
            applied.append((rid, "summary (hand)", a, b))
    # ---- the sources page's counts follow the data ----
    import re as _re
    mm = _re.search(r"const\s+SOURCES_HTML\s*=\s*", s)
    st = s.index('"', mm.end())
    H, hj = json.JSONDecoder().raw_decode(s[st:])
    assert st > i + j, "SOURCES_HTML must follow DATA in the file"
    cnt = lambda f: sum(1 for v in V1.values() if n(v.get(f)))
    H2 = _re.sub(r"\d+ carry a land-case number,\n\d+ a General Land Office (?:patent|map) number, \d+ a link to the Bancroft case scan,\nand \d+ a Supreme Court citation\.",
                 f"{cnt('land_case')} carry a land-case number,\n{cnt('glo_patent_no')} a General Land Office map number, {cnt('bancroft_scan_url')} a link to the Bancroft case scan,\nand {cnt('scotus_cite')} a Supreme Court citation.", H)
    H2 = H2.replace("Version 1.0.0, 2026. ", "2026. ")
    print(f"applied {len(applied)} field changes on {len({a[0] for a in applied})} records")
    print(f"conflicts (DATA no longer holds the v1.0 value; left alone): {len(conflicts)}")
    for c in conflicts:
        print("   ", c)
    print(f"summaries not patched cleanly: {len(summ_todo)}")
    for t in summ_todo:
        print("   ", t)
    print(f"citations without a Library of Congress link: {url_todo}")
    if write:
        out = s[:i] + json.dumps(D, ensure_ascii=False, separators=(",", ":")) + s[i + j:st] + json.dumps(H2, ensure_ascii=False) + s[st + hj:]
        hs.check_not_frozen()
        hs.safe_write(JS, out, verify=lambda p: p.read_text(encoding="utf-8") == out)
        print("wrote", JS)
    return applied


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    main(sys.argv[1], "--write" in sys.argv)
