"""29 Nov 2026: the province lines of 1775 where Mouzon's traced lines stop (Morgan: "The dotted line border should continue along the
colonial borders of the time"; the rule SR-37 in claude/standing-rules.md). Adds the layer "province-lines" to sc-1775.geojson:

  South Carolina and Georgia   the Savannah River (Georgia's charter of 1732 makes it the line), then the Tugaloo and the Chattooga to
                               the North Carolina corner. The Savannah part is medium; above the forks the line was not settled until the
                               Treaty of Beaufort (1787), so it is low.
  North Carolina and South     the gaps Mouzon's lines leave (between the 1772 line and the Old Boundary Line, and west of the 1772 line to
  Carolina                     the Georgia corner). West of the 1772 line the land was Cherokee and the line was not run until 1813: low.
  Virginia and North Carolina  west of Fry and Jefferson's line to the sheet's edge (the line of 1749 was continued in 1779-80): low.

Every part follows today's state line (Natural Earth 1:10m, ne_10m_admin_1_states_provinces_lines, S136, public domain), which follows the
old surveys where they were run. Method interpolated (the format's word for a line not traced from a map of the time). Run after sc_1775.py (which calls it), or alone to patch the geojson.
  python3 pipeline/recon/province_lines_2026_11_29.py [path to ne_10m_admin_1_states_provinces_lines.geojson]
The Natural Earth lines used are kept in province_lines_ne.json beside this script, so a rebuild does not need the download.
"""
import json, math, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
OUT = os.path.join(ROOT, 'data', 'recon', 'sc-1775.geojson')
KEEP = os.path.join(HERE, 'province_lines_ne.json')
SHEET = [-83.45, 31.95, -77.0, 37.6]
PAIRS = {'SC-GA': {'South Carolina', 'Georgia'}, 'NC-SC': {'North Carolina', 'South Carolina'}, 'NC-VA': {'North Carolina', 'Virginia'},
         'TN-VA': {'Tennessee', 'Virginia'}}   # west of the North Carolina corner, Virginia's line with North Carolina of 1775 is today's with Tennessee


def ne_lines(path):
    """The three state lines from Natural Earth, each as one chain of [lon, lat]."""
    d = json.load(open(path)); out = {}
    for f in d['features']:
        p = f['properties']
        if p.get('ADM0_A3') != 'USA': continue
        for k, names in PAIRS.items():
            if {p.get('NAME_L'), p.get('NAME_R')} == names:
                g = f['geometry']; parts = g['coordinates'] if g['type'] == 'MultiLineString' else [g['coordinates']]
                out.setdefault(k, []).extend(parts)
    return {k: chain(v) for k, v in out.items()}


def chain(parts):
    """Join line pieces end to end into one line (the pieces come in no order)."""
    parts = [list(p) for p in parts if len(p) > 1]; line = parts.pop(0)
    d = lambda a, b: math.hypot(a[0] - b[0], a[1] - b[1])
    while parts:
        best = None
        for i, p in enumerate(parts):
            for rev_p in (False, True):
                q = p[::-1] if rev_p else p
                for at_end in (True, False):
                    gap = d(line[-1], q[0]) if at_end else d(q[-1], line[0])
                    if best is None or gap < best[0]: best = (gap, i, q, at_end)
        gap, i, q, at_end = best; parts.pop(i)
        line = line + q[1:] if at_end else q[:-1] + line
    out = [line[0]]
    for p in line[1:]:
        if p != out[-1]: out.append(p)
    return out


def between(line, lon0, lon1):
    """The part of a line whose longitude lies between lon0 and lon1, with the ends cut where it crosses them."""
    lo, hi = min(lon0, lon1), max(lon0, lon1); out = []
    for a, b in zip(line, line[1:]):
        for lon in (lo, hi):
            if (a[0] - lon) * (b[0] - lon) < 0:
                f = (lon - a[0]) / (b[0] - a[0]); p = [lon, a[1] + (b[1] - a[1]) * f]
                if out and (a[0] < lo or a[0] > hi): out.append(None)
                out.append(p)
        if lo <= b[0] <= hi: out.append(b)
    runs, cur = [], []
    for p in out:
        if p is None:
            if len(cur) > 1: runs.append(cur)
            cur = []
        else: cur.append(p)
    if len(cur) > 1: runs.append(cur)
    return max(runs, key=len) if runs else []


def part(line, a, b):
    """The stretch of a line between the points on it nearest a and b."""
    near = lambda q: min(range(len(line)), key=lambda i: math.hypot(line[i][0] - q[0], line[i][1] - q[1]))
    i, j = sorted((near(a), near(b))); return [list(a)] + line[i + 1:j] + [list(b)] if j > i else [list(a), list(b)]


def rnd(line): return [[round(x, 5), round(y, 5)] for x, y in line]


def feature(fid, name, line, conf, basis):
    return {'type': 'Feature', 'properties': {'id': fid, 'layer': 'province-lines', 'kind': 'boundary', 'name': name, 'desc': name,
            'from': '1775-01-01', 'to': '1781-12-31', 'source_id': 'S136', 'method': 'interpolated', 'review': 'Needs review',
            'confidence': conf, 'precision_m': 2000 if conf == 'medium' else 5000, 'basis': basis},
            'geometry': {'type': 'LineString', 'coordinates': rnd(line)}}


def features(L):
    sg = L['SC-GA']; sg = sg if sg[0][1] < sg[-1][1] else sg[::-1]   # from the sea up the river
    fork = min(range(len(sg)), key=lambda i: math.hypot(sg[i][0] + 82.84, sg[i][1] - 34.37))   # the Tugaloo and the Seneca join (now under Lake Hartwell)
    ns = L['NC-SC']; ns = ns if ns[0][0] < ns[-1][0] else ns[::-1]
    nv = chain([L['TN-VA'], L['NC-VA']]); nv = nv if nv[0][0] < nv[-1][0] else nv[::-1]
    E72, W64 = [-81.037031, 35.131926], [-80.849658, 34.991446]   # the ends of Mouzon's 1772 line and Old Boundary Line (SC75-BND-NC-*)
    E64, W64E = [-79.976172, 34.811026], [-79.92795, 34.808736]
    TODAY = "Today's state line (Natural Earth 1:10m, S136), which follows the old line where it was run. "
    return [
        feature('PROV-SC-GA-SAVANNAH', 'South Carolina and Georgia: the Savannah River', sg[:fork + 1], 'medium',
                TODAY + "Georgia's charter of 1732 makes the Savannah the line; Mouzon (S135) draws Georgia across it."),
        feature('PROV-SC-GA-TUGALOO', 'South Carolina and Georgia: the Tugaloo and the Chattooga', sg[fork:], 'low',
                TODAY + 'Above the forks of the Savannah the line was not settled until the Treaty of Beaufort (1787); the land was Cherokee until 1777.'),
        feature('PROV-NC-SC-CATAWBA', 'North Carolina and South Carolina (between the lines of 1764 and 1772)', part(ns, E72, W64), 'low',
                TODAY + "Fills the gap Mouzon's traced lines leave between the 1772 line and the Old Boundary Line, by the Catawba lands."),
        feature('PROV-NC-SC-1764', 'North Carolina and South Carolina (the corner of the 1764 lines)', part(ns, E64, W64E), 'low',
                TODAY + "Joins the two lines of 1764 where Mouzon's traced lines leave a gap of about 4 km."),
        feature('PROV-NC-SC-WEST', 'North Carolina and South Carolina (west of the 1772 line)', part(ns, ns[0], [-82.050084, 35.195478]), 'low',
                TODAY + 'West of the 1772 line the land was Cherokee; the line there was not run until 1813.'),
        feature('PROV-NC-VA-WEST', 'Virginia and North Carolina (west of the line of 1749)', between(nv, SHEET[0], -81.66539), 'low',
                TODAY + "The line of 1728 was run west to Steep Rock Creek in 1749 and continued in 1779-80; west of Fry and Jefferson's line it follows today's."),
    ]


def add(feats):
    """Called by sc_1775.py: replace the province lines in a list of features."""
    L = json.load(open(KEEP))
    feats[:] = [f for f in feats if f['properties'].get('layer') != 'province-lines'] + features(L)


if __name__ == '__main__':
    if len(sys.argv) > 1:
        json.dump(ne_lines(sys.argv[1]), open(KEEP, 'w'))
    G = json.load(open(OUT)); add(G['features'])
    json.dump(G, open(OUT, 'w'), indent=0)
    for f in G['features']:
        if f['properties']['layer'] == 'province-lines':
            c = f['geometry']['coordinates']; print(f['properties']['id'], len(c), c[0], c[-1])
