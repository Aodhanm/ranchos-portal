#!/usr/bin/env python3
"""Generate the static, crawlable layer of the ranchos portal.

WHY THIS EXISTS. index.html is a hash-routed single-page app: its six tabs all
live at one URL, so 672 ranchos, 27 dynasties and 38 brands are invisible to
search engines (a fragment is not an address). This script emits real pages at
real URLs alongside the app. It never modifies index.html; it only reads the
DATA / GEN / BRANDS objects out of it, so the static pages can never drift from
what the app shows. Re-run after any data change, then run verify-links.sh.

Usage:
    python3 build_pages.py            # write into the repo
    python3 build_pages.py /tmp/out   # dry run into a scratch dir
"""
import datetime
import html
import json
import os
import re
import sys
import unicodedata
import collections
from urllib.parse import quote as urlquote

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else ROOT
SITE = 'https://ranchos.archivesofcalifornia.com'
TODAY = datetime.date.today().isoformat()

CITE = ('Coyne, Aodhan. <i>Ranchos of California: A Register of the Land Grants of Alta '
        'California</i>. 2026. '
        '<a href="https://doi.org/10.5281/zenodo.22185500">doi:10.5281/zenodo.22185500</a>.')
CONTACT = 'aodhancoyne@gmail.com'
CITE_TEXT = ('Coyne, Aodhan. Ranchos of California: A Register of the Land Grants of Alta '
             'California. 2026. doi:10.5281/zenodo.22185500')
DOI = '10.5281/zenodo.22185500'


def esc(s):
    return html.escape(str(s if s is not None else ''), quote=True)


def load():
    """Read the three data objects out of the app. Single source of truth.

    The data moved out of index.html into ranchos-data.js on 2026-10-24 so the
    page Googlebot fetches is 48 KB rather than 2.5 MB. index.html stays the
    fallback so an older checkout still builds.
    """
    data_js = os.path.join(ROOT, 'ranchos-data.js')
    src = data_js if os.path.exists(data_js) else os.path.join(ROOT, 'index.html')
    s = open(src, encoding='utf-8').read()

    def grab(name):
        m = re.search(r'(?:const|var|let)\s+%s\s*=\s*' % name, s)
        i = s.index('{' if s[m.end()] == '{' else '[', m.end())
        return json.JSONDecoder().raw_decode(s[i:])[0]

    m = re.search(r'const\s+SOURCES_HTML\s*=\s*', s)
    src_html = json.JSONDecoder().raw_decode(s[s.index('"', m.end()):])[0]
    return grab('DATA'), grab('GEN'), grab('BRANDS'), src_html


def write(relpath, text):
    p = os.path.join(OUT, relpath)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    if '—' in text:
        raise SystemExit('REFUSING to write an em dash into ' + relpath)
    with open(p, 'w', encoding='utf-8') as f:
        f.write(text)
    return p


def page(title, desc, canon, body, ld=None):
    ldtag = ''
    if ld:
        ldtag = ('<script type="application/ld+json">'
                 + json.dumps(ld, ensure_ascii=False).replace('</', '<\\/') + '</script>\n')
    return (
        '<!DOCTYPE html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n'
        '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
        f'<title>{esc(title)}</title>\n'
        f'<meta name="description" content="{esc(desc)}">\n'
        f'<link rel="canonical" href="{canon}">\n'
        '<meta property="og:type" content="article">\n'
        f'<meta property="og:title" content="{esc(title)}">\n'
        f'<meta property="og:description" content="{esc(desc)}">\n'
        f'<meta property="og:url" content="{canon}">\n'
        '<link rel="icon" href="/assets/favicon.svg?v=3" type="image/svg+xml">\n'
        '<link rel="stylesheet" href="/assets/css/pages.css">\n'
        + ldtag +
        '</head>\n<body>\n'
        '<a class="skip" href="#main-content">Skip to the content</a>'
        '<header class="top"><a class="seal" href="/"><img src="/assets/ranchos-brand.svg" alt="" width="34" height="34"></a>'
        '<a class="wordmark" href="/">Ranchos de Alta California</a>'
        '<nav><a href="/#map">Map</a><a href="/register/">Register</a><a href="/dynasties/">Dynasties</a>'
        '<a href="/brands/">Brands</a><a href="/disenos/">Dise&ntilde;os</a><a href="/sources/">Sources</a>'
        '<a href="/errata/">Errata</a></nav></header>\n'
        '<main id="main-content">\n' + body + '\n</main>\n'
        '<footer><p>' + CITE + '</p>'
        '<p>Catalog data CC BY 4.0. Boundaries and land-case data from the ECAI/UCSD Spanish and Mexican '
        'Land Grants dataset; dise&ntilde;os from the Bancroft Library. Always verify a grant against the '
        'cited record before relying on it. Generated ' + TODAY + '.</p>'
        '<p><a href="/">Return to the interactive portal</a> &middot; '
'<a href="/errata/">Errata</a> &middot; '
'Corrections and questions: <a href="mailto:' + CONTACT + '">' + CONTACT + '</a></p></footer>\n</body>\n</html>\n')


CSS = """/* Static-page layer for the ranchos portal. Tokens copied verbatim from the
   app's inline theme so the generated pages match it. Do not edit by hand:
   this file is emitted by build_pages.py. */
:root{
  --ground:#141009; --top:#0E0A05; --card:#1A130B; --card-2:#20180E; --stripe:#181109;
  --ink:#EEE3CB; --ink-soft:#B9AC8C; --ink-faint:#8B7E60;
  --rule:#39301E; --rule-2:#2A2214;
  --gold:#D6A64E; --gold-deep:#E8C77B; --verm:#C24A34; --oak:#8FA06A;
  --disp:"Baskerville","Hoefler Text","Palatino Linotype",Palatino,Georgia,serif;
  --serif:"Iowan Old Style","Palatino Linotype",Palatino,"Book Antiqua",Georgia,serif;
  --body:Charter,"Iowan Old Style",Georgia,Cambria,serif;
  --mono:ui-monospace,"SF Mono",Menlo,Consolas,monospace;
}
.skip{position:absolute;left:-9999px;top:0;background:var(--gold);color:#141009;padding:10px 16px;font-family:var(--mono);font-size:12px;z-index:99;text-decoration:none}
.skip:focus{left:0}
*{box-sizing:border-box}
body{margin:0;background:var(--ground);color:var(--ink);font-family:var(--body);font-size:17px;line-height:1.6}
a{color:var(--gold)}
a:hover{color:var(--gold-deep)}
.top{display:flex;align-items:center;gap:0 16px;flex-wrap:wrap;padding:9px 22px;
  background:var(--top);border-bottom:1px solid var(--rule)}
.top .seal{display:flex;line-height:0}
.wordmark{font-family:var(--disp);font-size:19px;color:var(--gold);text-decoration:none;letter-spacing:.02em}
.top nav{display:flex;flex-wrap:wrap;margin-left:auto}
.top nav a{font-family:var(--mono);font-size:10px;letter-spacing:.1em;text-transform:uppercase;
  color:var(--ink-faint);text-decoration:none;padding:8px 11px}
.top nav a:hover{color:var(--gold)}
main{max-width:900px;margin:0 auto;padding:26px 22px 40px}
h1{font-family:var(--disp);font-size:33px;line-height:1.15;color:var(--gold);margin:0 0 6px}
h2{font-family:var(--disp);font-size:22px;color:var(--gold-deep);margin:30px 0 8px;
  border-bottom:1px solid var(--rule-2);padding-bottom:5px}
.kicker{font-family:var(--mono);font-size:11px;letter-spacing:.12em;text-transform:uppercase;
  color:var(--ink-faint);margin:0 0 16px}
.summ{font-size:18px;color:var(--ink)}
dl.facts{display:grid;grid-template-columns:auto 1fr;gap:0;margin:18px 0;
  border-top:1px solid var(--rule-2)}
dl.facts dt{font-family:var(--mono);font-size:10.5px;letter-spacing:.1em;text-transform:uppercase;
  color:var(--ink-faint);padding:10px 18px 10px 0;border-bottom:1px solid var(--rule-2);white-space:nowrap}
dl.facts dd{margin:0;padding:10px 0;border-bottom:1px solid var(--rule-2);color:var(--ink)}
.ok{color:var(--oak);font-weight:700}
.no{color:var(--verm);font-weight:700}
.disenos{display:flex;flex-wrap:wrap;gap:10px;margin:12px 0}
.disenos a{display:block;line-height:0;border:1px solid var(--rule);background:var(--card)}
.disenos img{height:132px;width:auto;display:block}
ul.plain{list-style:none;padding:0}
ul.plain li{padding:7px 0;border-bottom:1px solid var(--rule-2)}
ul.src li{font-size:15px;color:var(--ink-soft)}
table{border-collapse:collapse;width:100%;font-size:15px;margin-top:10px}
th{font-family:var(--mono);font-size:10px;letter-spacing:.1em;text-transform:uppercase;
  color:var(--ink-faint);text-align:left;padding:9px 10px;border-bottom:1px solid var(--rule)}
td{padding:9px 10px;border-bottom:1px solid var(--rule-2);vertical-align:top}
tr:nth-child(even) td{background:var(--stripe)}
.cols{columns:2;column-gap:26px}
@media(max-width:640px){.cols{columns:1}h1{font-size:26px}dl.facts{grid-template-columns:1fr}
  dl.facts dt{padding-bottom:0;border-bottom:none}}
.brandgrid{display:grid;grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:14px}
.brandcard{background:#fff;border:1px solid var(--rule);padding:12px;text-align:center}
.brandcard img{width:100%;height:96px;object-fit:contain}
.brandcard .cap{font-size:12px;color:#222;margin-top:7px;line-height:1.35}
footer{max-width:900px;margin:0 auto;padding:18px 22px 50px;border-top:1px solid var(--rule);
  font-size:13px;color:var(--ink-faint)}
footer p{margin:5px 0}
"""


def slug(s):
    s = re.sub(r'[^A-Za-z0-9]+', '-', s.strip().lower()).strip('-')
    return s or 'x'


def main():
    D, G, B, SRC_HTML = load()
    recs = D['records']
    eras = {l['id']: l['label'] for l in D['legend']}
    mapped = [r for r in recs if r.get('mapped')]
    by_county = {}
    for r in mapped:
        by_county.setdefault(r.get('county') or '', []).append(r)

    fam_slug = {f: slug(f) for f in G}
    fams_by_len = sorted(G, key=len, reverse=True)
    # Brands are matched to grants by CORROBORATION, not by name. Matching on the
    # search term alone was wrong: it hung the Mission San Gabriel brand on all
    # eight ranchos called San Gabriel, the Mission San Miguel brand on three more,
    # and Antonio Maria Lugo's Los Angeles brand on Luis Maria Peralta's Alameda
    # rancho. A brand is only attached when
    #   (1) it is a rancho brand, never a mission brand,
    #   (2) exactly one mapped grant carries that name, and
    #   (3) a surname is shared between the brand's owner and the grant's grantee.
    def _surnames(text):
        drop = {'de', 'la', 'las', 'los', 'del', 'y', 'family', 'the', 'and', 'et', 'al',
                'maria', 'jose', 'juan', 'antonio', 'don', 'dona', 'heirs', 'of'}
        # Strip combining marks BEFORE splitting. Splitting first treats the
        # combining acute in "Maria" as a separator and yields "mari" on both
        # sides of a comparison, which manufactures a false match.
        flat = unicodedata.normalize('NFKD', text or '')
        flat = ''.join(c for c in flat if not unicodedata.combining(c))
        toks = [t.lower() for t in re.split(r'[^A-Za-z]+', flat)]
        return {t for t in toks if len(t) > 2 and t not in drop}

    name_count = collections.Counter((r.get('name') or '').lower() for r in mapped)
    brand_by_search = {}
    brand_skipped = 0
    for b in B['brands']:
        key = (b.get('search') or '').lower()
        if b.get('mission') or str(b.get('rancho', '')).lower().startswith('mission'):
            brand_skipped += 1
            continue
        if name_count.get(key, 0) != 1:
            brand_skipped += 1
            continue
        brand_by_search.setdefault(key, b)

    urls = [SITE + '/', SITE + '/register/', SITE + '/dynasties/', SITE + '/brands/']

    # ---------- per-rancho pages ----------
    def _title_of(r):
        n = r['name']
        g = r.get('era') not in ('pueblo', 'mission', 'presidio')
        a = n.lower().startswith(('rancho', 'mission', 'pueblo', 'presidio',
                                  'ex-mission', 'city lands', 'ex mission'))
        return f'Rancho {n}' if (g and not a) else n
    def _base(r):
        y = str(r.get('year') or '')
        return _title_of(r) + (f' ({y})' if y else '')

    def _discs(r):
        d = []
        if r.get('county'):
            d.append(f"{r['county']} County")
        if r.get('grantee'):
            d.append(f"granted to {r['grantee']}")
        if r.get('land_case'):
            d.append(f"land case {r['land_case']}")
        d.append(r['id'])
        return d

    # Headlines must be globally unique: duplicate <title> tags are a real SEO
    # problem and several records share a name, a year and even a county. Add
    # discriminators cumulatively until every page in a colliding group differs.
    # The heading stays readable: base name plus at most ONE discriminator. The
    # <title> must additionally be globally unique, so where records remain
    # indistinguishable (genuine duplicate rows in the source) it takes a numeric
    # suffix rather than a pile-up of every field.
    headline_of, title_of = {}, {}
    groups = collections.defaultdict(list)
    for r in mapped:
        groups[_base(r)].append(r)
    for base, grp in groups.items():
        if len(grp) == 1:
            headline_of[grp[0]['id']] = title_of[grp[0]['id']] = base
            continue
        for r in grp:
            d = _discs(r)
            headline_of[r['id']] = base + (', ' + d[0] if d and d[0] != r['id'] else '')
        seen = collections.Counter()
        for r in grp:
            h = headline_of[r['id']]
            seen[h] += 1
            title_of[r['id']] = h if seen[h] == 1 else f'{h} ({seen[h]})'
    for r in mapped:
        name, rid = r['name'], r['id']
        county = r.get('county') or ''
        year = str(r.get('year') or '')
        gov, grantee = r.get('governor') or '', r.get('grantee') or ''
        canon = f'{SITE}/r/{rid}.html'
        canonical_href = f'{SITE}/r/{r["canonical_to"]}.html' if r.get('canonical_to') else canon
        # Only private grants take the "Rancho" prefix. Pueblo commons, ex-mission
        # lands, presidios and city lands were not ranchos and must not be labelled as one.
        is_grant = r.get('era') not in ('pueblo', 'mission', 'presidio')
        already = name.lower().startswith(('rancho', 'mission', 'pueblo', 'presidio',
                                           'ex-mission', 'city lands', 'ex mission'))
        title = f'Rancho {name}' if (is_grant and not already) else name
        headline = headline_of[r['id']]
        page_title = title_of[r['id']]
        # Not every grant was made by a governor. Seventeen were made by an
        # alcalde, a prefect, a military commandant or the senior vocal of the
        # departmental junta acting as governor, each verified from the land case
        # file. Calling those men Governor would be a plain factual error, so the
        # title comes from grantor_office where the record carries one. An empty
        # grantor_office keeps the register's default, a gubernatorial grant.
        office = (r.get('grantor_office') or '').strip()
        gov_title = (office.title() if office and office.lower() != 'governor' and ';' not in office
                     else 'Governor')
        _compound_gov = gov and (';' in gov or ' and ' in gov)
        # A phrase, not a name ("a Spanish governor", "the interim government"): no title before it.
        _phrase_gov = bool(re.match(r'(a|an|the) ', gov, re.I))
        desc = (r.get('summary') or
                f'{title}, a land grant of {county or "Alta California"}'
                + (f' granted {year}' if year else '')
                + ((f' by {gov}' if (_phrase_gov or _compound_gov) else f' by {gov_title} {gov}') if gov else '')
                + (f' to {grantee}' if grantee else '') + '.')[:300]

        facts = []
        # A compound governor field lists every authority involved across the
        # grant's life (e.g. "Sola; Arguello; Micheltorena" spans 1820 to 1845).
        # Rendering "Granted <year> by Governor <all of them>" asserts they all
        # granted it in that one year, which is false. Split it.
        # A claim rejected as a forgery never was a grant. Its year and its
        # governor are the forger's assertions, so the record must report them
        # as claimed, never state them as fact.
        ground = (r.get('rejection_ground') or '').strip()
        _lab = 'Claimed' if ground else 'Granted'
        if year and not gov:
            facts.append((_lab, esc(year)))
        elif year and _compound_gov:
            facts.append((_lab, esc(year)))
            facts.append(('Granting authorities', esc(gov)))
        elif year and _phrase_gov:
            facts.append((_lab, esc(year) + ' by ' + esc(gov)))
        elif year:
            facts.append((_lab, esc(year) + (f' under a grant purportedly by {gov_title} {esc(gov)}'
                                             if ground else f' by {gov_title} {esc(gov)}')))
        if office and office.lower() != 'governor':
            vb = (r.get('grantor_office_verbatim') or '').strip()
            _names, _offs = [x.strip() for x in gov.split(';')], [x.strip() for x in office.split(';')]
            _who = ('; '.join(f'{esc(n)} ({esc(o)})' for n, o in zip(_names, _offs))
                    if ';' in office and len(_names) == len(_offs) else f'{esc(gov)}, {esc(office)}')
            facts.append(('Granting officer',
                          _who
                          + (f' <span class="kicker" style="display:inline">'
                             f'({esc(vb)} in the case file)</span>' if vb else '')))
        if grantee:
            facts.append(('Grantee', esc(grantee)))
        size = []
        if r.get('acres'):
            size.append(f'{r["acres"]:,} acres' if isinstance(r['acres'], (int, float)) else esc(r['acres']) + ' acres')
        if r.get('leagues'):
            size.append(esc(r['leagues']) + ' square leagues')
        if size:
            facts.append(('Size', ', '.join(size)))
        if county:
            facts.append(('County', esc(county) + ' County, California'))
        if r.get('era') in eras:
            facts.append(('Period', esc(eras[r['era']])))
        if r.get('land_case'):
            facts.append(('U.S. land case', esc(r['land_case']) + ', Board of Land Commissioners, 1852'))
        if r.get('outcome'):
            cls = 'no' if re.search(r'reject', r['outcome'], re.I) else 'ok'
            # "Rejected" alone cannot tell a manufactured document from a real
            # grant voided for want of authority. Name the ground when we know it.
            oc_txt = esc(r['outcome']) + (f' ({esc(ground)})' if ground else '')
            facts.append(('Adjudication', f'<span class="{cls}">{oc_txt}</span>'))
        pt = r.get('patent')
        if pt:
            bits = []
            if pt.get('to'):
                bits.append(f"issued to {esc(pt['to'])}")
            if pt.get('date'):
                bits.append(esc(pt['date']))
            if pt.get('acres'):
                bits.append(f"{esc(pt['acres'])} acres")
            if pt.get('glo'):
                bits.append(f"General Land Office map no. {esc(pt['glo'])}")
            if bits:
                src = f' <span class="kicker" style="display:inline">({esc(pt["source"])})</span>' if pt.get('source') else ''
                facts.append(('U.S. patent', ', '.join(bits) + src))

        body = [f'<p class="kicker">{esc(county + " County" if county else "Alta California")}'
                f'{" &middot; " + esc(eras.get(r.get("era"), "")) if r.get("era") in eras else ""}</p>',
                f'<h1>{esc(headline)}</h1>']
        if r.get('summary'):
            body.append(f'<p class="summ">{esc(r["summary"])}</p>')
        body.append('<dl class="facts">' + ''.join(
            f'<dt>{k}</dt><dd>{v}</dd>' for k, v in facts) + '</dl>')

        if r.get('mapped'):
            # #map/<term> is handled by __fromHash in the app, which runs __mapSearch,
            # so this actually finds the grant rather than only opening the tab.
            body.append(f'<p><a href="/#map/{urlquote(name)}">Open {esc(name)} on the interactive '
                        'boundary map</a>, where the grant is drawn against its neighbours.</p>')

        ds = r.get('disenos') or []
        if ds:
            body.append(f'<h2>Dise&ntilde;os</h2><p>The hand-drawn grant maps filed with this claim '
                        f'({len(ds)} held).</p><div class="disenos">')
            for d in ds[:24]:
                body.append(f'<a href="{esc(d.get("img"))}"><img src="{esc(d.get("thumb"))}" '
                            f'alt="Dise&ntilde;o of {esc(name)}" loading="eager"></a>')
            body.append('</div>')

        br = brand_by_search.get((name or '').lower())
        if br and not (_surnames(br.get('owner')) & _surnames(grantee)):
            br = None  # owner and grantee share no surname: not this rancho's brand
        if br:
            body.append('<h2>Cattle brand</h2><div class="brandgrid"><div class="brandcard">'
                        f'<img src="/{esc(br["file"])}" alt="Cattle brand of {esc(br.get("owner"))}">'
                        f'<div class="cap">{esc(br.get("owner"))}'
                        f'{", " + esc(br.get("year")) if br.get("year") else ""}<br>{esc(br.get("src"))}</div>'
                        '</div></div>')

        sc = r.get('scotus')
        if sc:
            links = []
            for c in sc:
                links.append(f'<a href="{esc(c["url"])}">{esc(c["cite"])}</a>' if c.get('url')
                             else esc(c['cite']))
            body.append('<h2>United States Supreme Court</h2>'
                        '<p>The title to this grant was litigated to the U.S. Supreme Court: '
                        + ', '.join(links) + '. '
                        '<span class="kicker" style="display:inline">Opinions from the official '
                        'United States Reports at the Library of Congress.</span></p>')

        fam = next((f for f in fams_by_len if grantee and f.lower() in grantee.lower()), None)
        if fam:
            body.append(f'<h2>Family</h2><p>The grantee belongs to the '
                        f'<a href="/dynasties/{fam_slug[fam]}.html">{esc(fam)} family</a>, one of the '
                        'landholding dynasties of Mexican California.</p>')

        srcs = list(r.get('sources') or [])
        if r.get('scan_url') and not any((c.get('u') or '') == r['scan_url'] for c in srcs):
            srcs.append({'c': 'Manuscript land case file, The Bancroft Library (digitized)', 'u': r['scan_url']})
        if srcs:
            body.append('<h2>Sources</h2><ul class="plain src">')
            for s_ in srcs:
                c = esc(s_.get('c'))
                body.append(f'<li><a href="{esc(s_["u"])}">{c}</a></li>' if s_.get('u') else f'<li>{c}</li>')
            body.append('</ul>')

        sib = [x for x in by_county.get(county, []) if x['id'] != rid][:14]
        if sib and county:  # 2026-12-25: no 'Other grants in  County' heading for a blank county
            body.append(f'<h2>Other grants in {esc(county)} County</h2><ul class="plain cols">')
            for x in sib:
                body.append(f'<li><a href="/r/{x["id"]}.html">{esc(x["name"])}</a>'
                            f'{" (" + esc(str(x["year"])) + ")" if x.get("year") else ""}</li>')
            body.append('</ul>')
        if r.get('see_also'):
            body.append(f'<p class="kicker">This grant also appears as a second boundary tracing of the '
                        f'same U.S. land case: <a href="/r/{esc(r["see_also"])}.html">see the companion record</a>.</p>')
        body.append(f'<p><a href="/register/">Back to the full register of {D["counts"]["total"]} grants and claims</a></p>')

        ld = {'@context': 'https://schema.org', '@type': 'Place', 'name': title,
              'description': desc, 'url': canon,
              'additionalType': 'https://www.wikidata.org/wiki/Q1080794'}
        if county:
            ld['containedInPlace'] = {'@type': 'AdministrativeArea', 'name': county + ' County, California'}
        if r.get('coords'):
            ld['geo'] = {'@type': 'GeoCoordinates', 'latitude': r['coords'][0], 'longitude': r['coords'][1]}
        write(f'r/{rid}.html', page(f'{page_title} | Ranchos of California', desc, canonical_href, '\n'.join(body), ld))
        urls.append(canon)

    # ---------- register ----------
    rows = []
    for r in sorted(recs, key=lambda x: (x.get('county') or 'zz', x['name'])):
        if r.get('suppress_register'): continue
        nm = esc(r['name'])
        cell = f'<a href="/r/{r["id"]}.html">{nm}</a>' if r.get('mapped') else nm
        oc = r.get('outcome') or ''
        ocls = 'no' if re.search(r'reject', oc, re.I) else ('ok' if oc else '')
        lc = r.get('land_case') or ''
        lc_cell = f'<a href="{esc(r["scan_url"])}">{esc(lc)}</a>' if r.get('scan_url') and lc else esc(lc)
        pt = r.get('patent') or {}
        if pt.get('date') or pt.get('glo'):
            top = esc(pt.get('date')) if pt.get('date') else (f"GLO {esc(pt.get('glo'))}" if pt.get('glo') else '')
            sub = esc(pt.get('to')) if pt.get('to') else (f"GLO {esc(pt.get('glo'))}" if pt.get('date') and pt.get('glo') else '')
            pcell = f"{top}<br><span class=\"kicker\" style=\"display:inline\">{sub}</span>"
        else:
            pcell = ''
        # Most of these records have no detail page, so the register row is the
        # only place a forged claim can be marked as one.
        rg = (r.get('rejection_ground') or '').strip()
        gov_cell = esc(r.get('governor'))
        _off = (r.get('grantor_office') or '').strip()
        if _off and _off.lower() != 'governor' and gov_cell:
            gov_cell += f' <span class="kicker" style="display:inline">({esc(_off)})</span>'
        if rg and gov_cell:
            gov_cell += ' <span class="kicker" style="display:inline">(purported)</span>'
        oc_cell = esc(oc) + (f' <span class="kicker" style="display:inline">({esc(rg)})</span>' if rg else '')
        rows.append(f'<tr id="{esc(r["id"])}"><td>{cell}</td><td>{esc(r.get("year"))}</td>'
                    f'<td>{gov_cell}</td><td>{esc(r.get("grantee"))}</td>'
                    f'<td>{esc(r.get("county"))}</td><td>{lc_cell}</td>'
                    f'<td class="{ocls}">{oc_cell}</td><td>{pcell}</td></tr>')
    c = D['counts']
    npat = sum(1 for r in recs if not r.get('suppress_register') and (r.get('patent') or {}).get('date'))
    rdesc = (f'The full register of {c["total"]} Spanish and Mexican land grants and claims of Alta '
             f'California, 1769 to 1846: grant year, granting governor, grantee, county, United States '
             f'land case number, adjudication outcome and, for {npat} of them, the United States patent '
             f'with its patentee, date and patented acreage, across {c["counties"]} counties.')
    rbody = ('<h1>Register of the ranchos</h1>'
             '<p class="kicker">Download the full dataset: '
             '<a href="/data/ranchos-register.csv">CSV</a> &middot; '
             '<a href="/data/ranchos-register.json">JSON</a> &middot; CC BY 4.0. '
             'Every field below, plus the U.S. patent, GLO map number, land-case scan and Supreme Court citation.</p>'
             f'<p class="summ">Every grant and claim we hold: <b>{c["total"]}</b> records across '
             f'{c["counties"]} counties, of which <b>{c["mapped"]}</b> have a mapped boundary and their own '
             'page. The remaining ' + str(c['unmapped']) + ' are claims recorded in the United States land '
             'case files for which no surveyed boundary survives.</p>'
             '<table><thead><tr><th>Grant</th><th>Year</th><th>Governor</th><th>Grantee</th>'
             '<th>County</th><th>Land case</th><th>Outcome</th><th>U.S. patent</th></tr></thead><tbody>'
             + ''.join(rows) + '</tbody></table>')
    write('register/index.html', page('Register of the ranchos | Ranchos of California', rdesc,
                                      SITE + '/register/', rbody,
                                      {'@context': 'https://schema.org', '@type': 'Dataset',
                                       'name': 'Register of the Spanish and Mexican land grants of Alta California',
                                       'description': rdesc, 'url': SITE + '/register/',
                                       'license': 'https://creativecommons.org/licenses/by/4.0/',
                                       'creator': {'@type': 'Person',
                                                   '@id': 'https://aodhancoyne.com/#person',
                                                   'name': 'Aodhan Coyne',
                                                   'url': 'https://aodhancoyne.com/',
                                                   'sameAs': 'https://orcid.org/0009-0002-8630-3768'},
                                       'distribution': [
                                           {'@type': 'DataDownload', 'encodingFormat': 'text/csv',
                                            'contentUrl': SITE + '/data/ranchos-register.csv'},
                                           {'@type': 'DataDownload', 'encodingFormat': 'application/json',
                                            'contentUrl': SITE + '/data/ranchos-register.json'}]}))

    # ---------- dynasties ----------
    dlinks = []
    for fam, f in sorted(G.items()):
        sl = fam_slug[fam]
        canon = f'{SITE}/dynasties/{sl}.html'
        mem = f.get('members') or []
        desc = (f.get('summary') or '')[:300]
        body = [f'<p class="kicker">Californio landholding families</p><h1>The {esc(fam)} family</h1>']
        if f.get('patriarch'):
            body.append(f'<p class="kicker">Patriarch: {esc(f["patriarch"])}</p>')
        if f.get('summary'):
            body.append(f'<p class="summ">{esc(f["summary"])}</p>')
        if f.get('origin'):
            body.append(f'<h2>Origin</h2><p>{esc(f["origin"])}</p>')
        if mem:
            body.append('<h2>Members</h2><table><thead><tr><th>Name</th><th>Relation</th>'
                        '<th>Ranchos</th></tr></thead><tbody>')
            for m in mem:
                body.append(f'<tr><td>{esc(m.get("name"))}</td><td>{esc(m.get("relation"))}</td>'
                            f'<td>{esc(m.get("ranchos"))}</td></tr>')
            body.append('</tbody></table>')
        if f.get('confidence'):
            body.append(f'<p class="kicker">Genealogical confidence: {esc(f["confidence"])}</p>')
        if f.get('sources'):
            src = f['sources']
            body.append('<h2>Sources</h2><ul class="plain src">' + ''.join(
                f'<li>{esc(x if isinstance(x, str) else x.get("c"))}</li>' for x in src) + '</ul>')
        body.append('<p><a href="/dynasties/">All families</a> &middot; '
                    '<a href="/register/">The full register</a></p>')
        write(f'dynasties/{sl}.html',
              page(f'The {fam} family | Ranchos of California', desc or f'The {fam} family of Mexican California.',
                   canon, '\n'.join(body),
                   {'@context': 'https://schema.org', '@type': 'Article',
                    'headline': f'The {fam} family of Mexican California',
                    'description': desc, 'url': canon,
                    'author': {'@type': 'Person', 'name': 'Aodhan Coyne'}}))
        urls.append(canon)
        dlinks.append(f'<li><a href="/dynasties/{sl}.html">{esc(fam)}</a> '
                      f'<span class="kicker" style="display:inline">{len(mem)} members</span></li>')
    ddesc = (f'The {len(G)} landholding families of Spanish and Mexican California: patriarchs, members, '
             'the ranchos they held, and the sources behind each line.')
    write('dynasties/index.html', page('Californio dynasties | Ranchos of California', ddesc,
                                       SITE + '/dynasties/',
                                       f'<h1>Californio dynasties</h1><p class="summ">{ddesc}</p>'
                                       '<ul class="plain cols">' + ''.join(dlinks) + '</ul>'))

    # ---------- brands ----------
    cards = []
    for b in B['brands']:
        cap = esc(b.get('owner') or b.get('rancho'))
        sub = ', '.join(x for x in [esc(b.get('rancho')), esc(b.get('year'))] if x)
        cards.append(f'<div class="brandcard"><img src="/{esc(b["file"])}" alt="Cattle brand, {cap}">'
                     f'<div class="cap"><b>{cap}</b><br>{sub}<br>{esc(b.get("src"))}</div></div>')
    bdesc = (f'The {len(B["brands"])} surviving cattle brands of the California ranchos and missions, '
             'traced from the county brand registers and the mission brand chart.')
    write('brands/index.html', page('Cattle brands of the ranchos | Ranchos of California', bdesc,
                                    SITE + '/brands/',
                                    f'<h1>Cattle brands</h1><p class="summ">{bdesc}</p>'
                                    '<div class="brandgrid">' + ''.join(cards) + '</div>'
                                    f'<h2>Source</h2><p>{esc(B.get("source"))}</p>'))

    # ---------- errata ----------
    ERR = json.load(open(os.path.join(ROOT, 'data', 'errata.json'), encoding='utf-8'))
    # 2026-12-28: link a grant only if it has a page (built above, or a stub kept in the repo);
    # unmapped records (all 61 were u- rows) have none, and linking them gave 70 dead links
    def has_page(rid):
        return any(os.path.exists(os.path.join(d, 'r', rid + '.html')) for d in (OUT, ROOT))
    if ERR['entries']:
        rows = ''.join(
            '<tr><td>{cell}</td><td>{field}</td><td>{was}</td>'
            '<td>{now}</td><td>{src}</td><td>{when}</td></tr>'.format(
                cell=('<a href="/r/{}.html">{}</a>'.format(esc(e['id']), esc(e.get('name', e['id'])))
                      if has_page(e['id']) else esc(e.get('name', e['id']))),
                field=esc(e['field']),
                was=esc(e['was']), now=esc(e['now']), src=esc(e['source']),
                # 2026-12-28: an entry added after the v1.1.0 deposit carries status "pending" until
                # the next version is cut; the grant pages and the download do not show it yet
                when=esc(e['date']) + (' (pending, next version)' if e.get('status') == 'pending' else ''))
            for e in ERR['entries'])
        table = ('<table><tr><th>Grant</th><th>Field</th><th>Was</th><th>Now</th>'
                 '<th>Settled by</th><th>Corrected</th></tr>' + rows + '</table>')
        npend = sum(1 for e in ERR['entries'] if e.get('status') == 'pending')
        count = '{} corrections recorded{}.'.format(
            len(ERR['entries']), ' ({} pending for the next version)'.format(npend) if npend else '')
    else:
        table = ''
        count = ('No corrections recorded yet. This page went up with the accuracy audit, on '
                 '1 September 2026, and will fill as the audit and readers turn things up. '
                 'An empty register this early means the checking has only just begun, '
                 'not that the register is clean.')
    edesc = ('Corrections made to the ranchos register after publication, with the source that '
             'settled each one.')
    write('errata/index.html', page(
        'Errata | Ranchos of California', edesc, SITE + '/errata/',
        '<h1>Errata</h1>'
        f'<p class="summ">{esc(ERR["policy"])}</p>'
        f'<p>{count}</p>' + table +
        '<h2>How corrections are found</h2>'
        '<p>Two ways. A blind sample of 100 of the 672 records was drawn on 1 September 2026, '
        'committed to the public repository with its checksum before any of it was checked, and was '
        'then verified field by field against the land case files; that pass is complete and its '
        'results are in section 10 of the <a href="/sources/">Sources and Method</a> page. And readers write in. If a grant here '
        'contradicts a document you hold, the document wins: '
        f'<a href="mailto:{CONTACT}">{CONTACT}</a>.</p>'
        '<h2>What counts as an erratum</h2>'
        '<p>A value that was published and is wrong. A field left blank because no source states it '
        'is not an error, and is not listed here. Where the register and a source disagree about a '
        'grant, the land case file is the authority.</p>'))

    urls.append(SITE + '/errata/')

    # ---------- sources and method ----------
    sdesc = ('How this portal was built: where the boundaries, land-case outcomes, dise' + "\u00f1" + 'os, '
             'governors and acreages come from, why the counts differ between sources, and how to cite it.')
    write('sources/index.html', page('Sources and Method | Ranchos of California', sdesc,
                                     SITE + '/sources/', SRC_HTML,
                                     {'@context': 'https://schema.org', '@type': 'Article',
                                      'headline': 'Sources and Method: Ranchos of Spanish and Mexican California',
                                      'description': sdesc, 'url': SITE + '/sources/',
                                      'author': {'@type': 'Person', 'name': 'Aodhan Coyne'}}))
    urls.append(SITE + '/sources/')

    # ---------- dise\u00f1os, an index plus one page per county ----------
    dz = json.load(open(os.path.join(ROOT, 'gallery', 'disenos-data.json')))
    GAL = 'https://maps.archivesofcalifornia.com/gallery/'
    by_group = collections.defaultdict(list)
    for it in dz['items']:
        by_group[it.get('group') or 'County not stated'].append(it)
    intro_of = {g['id']: g.get('intro', '') for g in (dz.get('groups') or [])}
    dz_rows = []
    for grp in sorted(by_group, key=lambda g: (-len(by_group[g]), g)):
        items = by_group[grp]
        gs = slug(grp)
        canon = f'{SITE}/disenos/{gs}.html'
        gdesc = (f'{len(items)} manuscript dise' + '\u00f1' + f'os from the {grp} land-grant claims, held by '
                 'The Bancroft Library and filed in the United States private land-claim cases.')[:300]
        body = [f'<p class="kicker">Dise' + '\u00f1' + f'os</p><h1>{esc(grp)}</h1>',
                f'<p class="summ">{esc(intro_of.get(grp) or gdesc)}</p>',
                '<div class="disenos">']
        for it in items:
            f_ = it['file']
            cap = it.get('title') or it.get('caption') or f_
            body.append(f'<a href="{GAL}disenos-img/{esc(f_)}" title="{esc(cap[:180])}">'
                        f'<img src="{GAL}disenos-thumb/{esc(f_)}" loading="lazy" '
                        f'alt="Dise' + '\u00f1' + f'o: {esc(cap[:110])}"></a>')
        body.append('</div>')
        body.append('<h2>The sheets</h2><ul class="plain src">')
        for it in items:
            t = esc(it.get('title') or it.get('file'))
            u = it.get('source_url')
            cr = esc(it.get('credit') or '')
            body.append(f'<li>' + (f'<a href="{esc(u)}">{t}</a>' if u else t)
                        + (f' <span class="kicker" style="display:inline">{cr}</span>' if cr else '') + '</li>')
        body.append('</ul><p><a href="/disenos/">All counties</a> &middot; '
                    '<a href="/register/">The register</a></p>')
        write(f'disenos/{gs}.html',
              page(f'Dise' + '\u00f1' + f'os of {grp} | Ranchos of California', gdesc, canon, '\n'.join(body),
                   {'@context': 'https://schema.org', '@type': 'ImageGallery',
                    'name': f'Dise' + '\u00f1' + f'os of {grp}', 'description': gdesc, 'url': canon}))
        urls.append(canon)
        dz_rows.append(f'<li><a href="/disenos/{gs}.html">{esc(grp)}</a> '
                       f'<span class="kicker" style="display:inline">{len(items)} sheets</span></li>')
    idesc = (f'{len(dz["items"])} manuscript dise' + '\u00f1' + 'os, the hand-drawn maps filed with Spanish and '
             f'Mexican land-grant claims, arranged by county across {len(by_group)} groups. '
             'Held by The Bancroft Library.')
    write('disenos/index.html', page('Dise' + '\u00f1' + 'os, the land-grant maps | Ranchos of California',
                                     idesc, SITE + '/disenos/',
                                     '<h1>Dise' + '\u00f1' + 'os</h1>'
                                     f'<p class="summ">{esc(idesc)}</p>'
                                     f'<p>{esc(str(dz.get("note") or ""))}</p>'
                                     '<ul class="plain cols">' + ''.join(dz_rows) + '</ul>'))
    urls.append(SITE + '/disenos/')

    # ---------- machine-readable data export (CSV + JSON) ----------
    import csv as _csv, io as _io
    EXPORT_COLS = ['id', 'name', 'year', 'era', 'governor', 'grantee', 'acres', 'leagues',
                   'county', 'land_case', 'outcome', 'patent_to', 'patent_date', 'patent_acres',
                   'glo_patent_no', 'scotus_cite', 'bancroft_scan_url', 'portal_url', 'mapped']
    def _row(r):
        pt = r.get('patent') or {}
        sc = r.get('scotus') or []
        return {
            'id': r.get('id'), 'name': r.get('name'), 'year': r.get('year'), 'era': r.get('era'),
            'governor': r.get('governor'), 'grantee': r.get('grantee'), 'acres': r.get('acres'),
            'leagues': r.get('leagues'), 'county': r.get('county'), 'land_case': r.get('land_case'),
            'outcome': r.get('outcome'), 'patent_to': pt.get('to'), 'patent_date': pt.get('date'),
            'patent_acres': pt.get('acres'), 'glo_patent_no': pt.get('glo'),
            'scotus_cite': '; '.join(c.get('cite', '') for c in sc), 'bancroft_scan_url': r.get('scan_url'),
            'portal_url': f'{SITE}/r/{r["id"]}.html' if r.get('mapped') else '',
            'mapped': 'yes' if r.get('mapped') else 'no',
        }
    rows_ = [_row(r) for r in recs if not r.get('suppress_register')]
    buf = _io.StringIO(newline='')
    w = _csv.DictWriter(buf, fieldnames=EXPORT_COLS)
    w.writeheader()
    for rr in rows_:
        w.writerow(rr)
    # 2026-12-23: the download is the deposited dataset, not a by-product of a page build.
    # Rebuilding pages must never change it silently; write it only when asked to.
    if os.environ.get('RANCHOS_WRITE_DOWNLOAD') == '1':
        write('data/ranchos-register.csv', buf.getvalue())
        write('data/ranchos-register.json', json.dumps(
            {'title': 'Ranchos of California: A Register of the Land Grants of Alta California',
             'license': 'https://creativecommons.org/licenses/by/4.0/',
             'doi': DOI, 'source': SITE + '/', 'cite': CITE_TEXT,
             'generated': TODAY, 'count': len(rows_), 'records': rows_},
            ensure_ascii=False, indent=1))

    write('assets/css/pages.css', CSS)
    write('sitemap.xml',
          '<?xml version="1.0" encoding="UTF-8"?>\n'
          '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
          + ''.join(f'<url><loc>{u}</loc><lastmod>{TODAY}</lastmod></url>\n' for u in urls)
          + '</urlset>\n')

    print(f'wrote into {OUT}:')
    print(f'  {len(mapped)} rancho pages, 1 register ({len(rows_)} rows), '
          f'{len(G)} dynasty pages + index, 1 brands page, pages.css, sitemap.xml ({len(urls)} urls)')


if __name__ == '__main__':
    main()
