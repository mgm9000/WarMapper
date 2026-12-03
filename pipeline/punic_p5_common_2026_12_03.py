"""Punic Wars, P-5 (3 Dec 2026, Fable): the machinery the P-5 rows script shares with Session 12's (pipeline/punic_ch2_session12_rows_2026_12_01.py).

Places, events, forces and their steps are declared by the rows script; this module ties each step to its event (the connection rule, SR-33),
finds a path for each route and checks it against land and sea (SR-46), rates each position (stated only where a cited source names the force
at the place; otherwise inferred, low), and writes the CSV files in the shapes Session 12's loader reads. It loads nothing.
"""
import csv, heapq, json, math, os

import numpy as np
import shapely
from shapely.geometry import LineString, Point, shape
from shapely.ops import unary_union

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
GAZ = os.path.join(ROOT, 'data', 'WarMapper battle data', 'csv', 'Sources and notes', 'Gazetteer.csv')
MED = os.path.join(ROOT, 'data', 'recon', 'med-ancient.geojson')
OUT = os.path.join(HERE, 'punic_p5_rows'); os.makedirs(OUT, exist_ok=True)

g = {r['place_id']: r for r in csv.DictReader(open(GAZ, encoding='utf-8'))}
P, NEW = {}, []


def gz(key, pid, prec=None, basis=None, named=None):
    """A place already in the names index. named: a cited source names the force or the event at this place (then stated, medium)."""
    r = g[pid]
    P[key] = dict(place_id=pid, lat=float(r['lat']), lon=float(r['lon']), prec=int(prec or r['precision_m'] or 1000),
                  basis=(basis + ' ' if basis else '') + 'Names index %s (%s; %s)' % (pid, r['modern_name'], r['point_set_by'] or 'Pleiades representative point (S186)'),
                  named=(basis is None and r['ident_status'] == 'certain') if named is None else named)


def pt(key, lat, lon, prec, basis, pid='', named=False): P[key] = dict(place_id=pid, lat=lat, lon=lon, prec=prec, basis=basis, named=named)


PLE = "Pleiades representative point (S186), read from the datasets' places.csv on 3 Dec 2026"


def pl(key, pid, ancient, modern, lat, lon, prec, plid, basis, named=False, status='certain', index=True):
    """A place taken from Pleiades. index=True proposes it as a new row of the names index."""
    if index and not any(n[0] == pid for n in NEW): NEW.append((pid, ancient, modern, lat, lon, min(prec, 3000), status, basis + '; ' + PLE + ' (%s)' % plid, plid))
    pt(key, lat, lon, prec, ('Proposed names index %s (%s): ' % (pid, modern) if index else '%s (%s): ' % (ancient, modern)) + basis + '; ' + PLE + ' (%s)' % plid, pid if index else '', named)


def iso(y, m, d): a = 1 - y; return '-%04d-%02d-%02d' % (-a, m, d) if a < 0 else '%04d-%02d-%02d' % (a, m, d)
def D(s): return iso(*s)
def dnum(s): y, m, d = s; return -y * 10000 + m * 100 + d
def days(s): y, m, d = s; return -y * 365.25 + (m - 1) * 30.44 + d


E, T, LEGS, HYP = [], [], [], []


def ev(sec, i, kind, name, a, b, show, prec, place, src, sids, result='', dagger='', hyp='', callout='', control=None, drawn=True, season=''):
    E.append(dict(id=i, sec=sec, kind=kind, name=name, a=a, b=b, show=show, prec=prec, place=place, src=src, sids=sids, result=result, dagger=dagger, hyp=hyp,
                  callout=callout, control=control, drawn=drawn, season=season))


def tr(sec, i, side, force, cmdr, branch, size, steps): T.append(dict(sec=sec, id=i, side=side, force=force, cmdr=cmdr, branch=branch, size=size, steps=steps))
def leg(sec, l, title, a, b, callout): LEGS.append((sec, l, title, a, b, callout))
def hyp(i, status, question, readings, adopted, why, rows, sids, next_step): HYP.append([i, status, question, readings, adopted, why, rows, sids, next_step])


# ---------------------------------------------------------------- land and sea (SR-46): the med-ancient coast, a coarse grid for paths
G = json.load(open(MED, encoding='utf-8'))
sea = unary_union([shape(f['geometry']) for f in G['features'] if f['properties'].get('kind') == 'sea'])
LON0, LON1, LAT0, LAT1, DD = -7.4, 23.4, 33.1, 46.4, 0.03
nx, ny = int((LON1 - LON0) / DD) + 1, int((LAT1 - LAT0) / DD) + 1
X, Yg = np.meshgrid(LON0 + np.arange(nx) * DD, LAT0 + np.arange(ny) * DD)
SEA = shapely.contains_xy(sea.buffer(-0.01), X, Yg); LAND = ~shapely.contains_xy(sea.buffer(0.01), X, Yg)
def cell(la, lo): return int(round((la - LAT0) / DD)), int(round((lo - LON0) / DD))
def ll(c): return LAT0 + c[0] * DD, LON0 + c[1] * DD
def nearest(mask, c):
    for rad in range(0, 300):
        best = None
        for dr in range(-rad, rad + 1):
            for dc in range(-rad, rad + 1):
                if max(abs(dr), abs(dc)) != rad: continue
                r, cc = c[0] + dr, c[1] + dc
                if 0 <= r < ny and 0 <= cc < nx and mask[r, cc] and (best is None or dr * dr + dc * dc < best[0]): best = (dr * dr + dc * dc, (r, cc))
        if best: return best[1]
def los(mask, a, b):
    n = int(max(abs(a[0] - b[0]), abs(a[1] - b[1])) * 2) + 1
    return all(mask[round(a[0] + (b[0] - a[0]) * i / n), round(a[1] + (b[1] - a[1]) * i / n)] for i in range(n + 1))
def path(kind, A, B):
    mask = SEA if kind == 'sea' else LAND; s = nearest(mask, cell(*A)); t = nearest(mask, cell(*B)); cl = math.cos(math.radians(40))
    dist = {s: 0.0}; prev = {}; pq = [(0.0, s)]
    while pq:
        d, u = heapq.heappop(pq)
        if u == t: break
        if d > dist[u]: continue
        for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (-1, 1), (1, -1), (1, 1)):
            v = (u[0] + dr, u[1] + dc)
            if 0 <= v[0] < ny and 0 <= v[1] < nx and mask[v]:
                nd = d + math.hypot(dr, dc * cl)
                if nd < dist.get(v, 1e18): dist[v] = nd; prev[v] = u; heapq.heappush(pq, (nd, v))
    if t not in dist: return None
    seq = [t]
    while seq[-1] != s: seq.append(prev[seq[-1]])
    seq = seq[::-1]; out = [seq[0]]; i = 0
    while i < len(seq) - 1:
        j = len(seq) - 1
        while j > i + 1 and not los(mask, seq[i], seq[j]): j -= 1
        out.append(seq[j]); i = j
    return [A] + [ll(c) for c in out[1:-1]] + [B]
def hav(a, b):
    la1, lo1, la2, lo2 = map(math.radians, (a[0], a[1], b[0], b[1]))
    return 2 * 6371 * math.asin(math.sqrt(math.sin((la2 - la1) / 2) ** 2 + math.cos(la1) * math.cos(la2) * math.sin((lo2 - lo1) / 2) ** 2))
def crossing_km(kind, pts, ea, eb):
    line = LineString(pts)
    bad = line.difference(sea.buffer(0.0135)) if kind == 'sea' else line.intersection(sea.buffer(-0.0135))
    bad = bad.difference(Point(pts[0]).buffer(ea / 111).union(Point(pts[-1]).buffer(eb / 111)))
    L = 0
    for gg in ([bad] if bad.geom_type == 'LineString' else list(getattr(bad, 'geoms', []))):
        if gg.geom_type == 'LineString':
            cs = list(gg.coords); L += sum(hav((cs[i][1], cs[i][0]), (cs[i + 1][1], cs[i + 1][0])) for i in range(len(cs) - 1))
    return round(L, 1)
def length_km(pts): return sum(hav((pts[i][1], pts[i][0]), (pts[i + 1][1], pts[i + 1][0])) for i in range(len(pts) - 1))


def w(name, head, data):
    with open(os.path.join(OUT, name), 'w', newline='', encoding='utf-8') as f: c = csv.writer(f); c.writerow(head); c.writerows(data)


def run(sections):
    """Tie, route, rate and write. sections: [(code, file tag)]."""
    for e in E: e['pt'] = P[e['place']]
    EV = {e['id']: e for e in E}; assert len(EV) == len(E), 'an event id is used twice'
    problems, notes, summary = [], [], []
    for sec, tag in sections:
        ROUTES, rows = [], []
        for t in [t for t in T if t['sec'] == sec]:
            prev = prev_show = None; good = False; moved = False
            for n, st in enumerate(t['steps']):
                show, key, tie, kind, note = st[:5]; opt = st[5] if len(st) > 5 else {}
                p = P[key]; rdesc = cross = ''
                if prev_show is not None and dnum(show) < dnum(prev_show): problems.append((t['id'], key, 'step out of order in time'))
                if prev and (prev['lat'], prev['lon']) != (p['lat'], p['lon']):
                    moved = True
                    assert kind, (t['id'], key, 'a move with no route kind')
                    ea = min(10, max(3, prev['prec'] / 1000)); eb = min(10, max(3, p['prec'] / 1000))
                    straight = [(prev['lon'], prev['lat']), (p['lon'], p['lat'])]
                    if crossing_km(kind, straight, ea, eb) == 0: pts, rdesc = straight, '%s, straight (inferred)' % kind
                    else:
                        pp = path(kind, (prev['lat'], prev['lon']), (p['lat'], p['lon']))
                        pts = [(lo, la) for la, lo in pp] if pp else straight
                        rdesc = '%s, computed path round the %s (inferred, low; not from a source)' % (kind, 'land' if kind == 'sea' else 'sea') if pp else '%s, straight (NO PATH)' % kind
                    c = crossing_km(kind, pts, ea, eb)
                    if c: cross = '%s route crosses %s for %s km' % (kind, 'land' if kind == 'sea' else 'sea', c); problems.append((t['id'], key, cross))
                    km = length_km(pts); dd = max(1, days(show) - days(prev_show)); rate = km / dd
                    if rate > (150 if kind == 'sea' else 40): notes.append((t['id'], key, '%.0f km in %.0f days (%.0f km a day, %s)' % (km, dd, rate, kind)))
                    if opt.get('nodraw'): rdesc += '; NOT DRAWN: ' + opt['nodraw']
                    ROUTES.append(dict(track=t['id'], to=key, kind=kind, desc=rdesc, drawn='no' if opt.get('nodraw') else 'yes', coords=[[round(a, 5), round(b, 5)] for a, b in pts]))
                dist = lim = ok_d = ok = ''
                if tie:
                    e = EV[tie]; q = e['pt']; dist = round(hav((p['lat'], p['lon']), (q['lat'], q['lon'])), 2); lim = max(p['prec'], q['prec']) / 1000
                    assert e['sec'] == sec, (t['id'], tie, 'tied to an event of another section')
                    ok_d = dnum(e['a']) <= dnum(show) <= dnum(e['b']); ok = dist <= lim and ok_d
                    if not ok: problems.append((t['id'], key, 'tie %s: %s km (limit %s), dates ok %s' % (tie, dist, lim, ok_d)))
                    if ok and e['kind'] in ('clash', 'control', 'marker'): good = True
                named = p['named'] and not opt.get('inferred')
                method = 'stated' if named else 'inferred'; conf = 'medium' if named else 'low'
                rows.append([t['id'], sec, t['side'], t['force'], t['cmdr'], t['branch'], t['size'], D(show), key, p['place_id'], round(p['lat'], 5), round(p['lon'], 5), p['prec'],
                             p['basis'], method, conf, rdesc, cross, tie, dist, lim, ok_d, ok, note])
                prev, prev_show = p, show
            if moved and not good: problems.append((t['id'], '', 'a force that moves but meets no clash, change of control or battle (SR-33)'))
            if not moved: notes.append((t['id'], '', 'stands at one place (no movement to tie)'))
        es = [e for e in E if e['sec'] == sec]
        for e in es:
            if not (dnum(e['a']) <= dnum(e['show']) <= dnum(e['b'])): problems.append((e['id'], '', 'show date outside its own range'))
        w('pw-ch2-%s-steps-proposed.csv' % tag, ['track', 'section', 'side', 'force', 'commander', 'branch', 'size_label', 'show', 'place', 'place_id', 'lat', 'lon', 'precision_m', 'coord_basis',
                                                 'method', 'confidence', 'route_in', 'route_check', 'tie', 'dist_km', 'tie_limit_km', 'tie_dates_ok', 'tie_ok', 'note'], rows)
        w('pw-ch2-%s-events-proposed.csv' % tag, ['id', 'section', 'kind', 'name', 'earliest', 'latest', 'show', 'date_precision', 'season', 'place_id', 'lat', 'lon', 'precision_m', 'coord_basis', 'result',
                                                  'dagger', 'hypothesis_ids', 'method', 'confidence', 'drawn', 'sources', 'source_ids', 'callout'],
          [[e['id'], sec, e['kind'], e['name'], D(e['a']), D(e['b']), D(e['show']), e['prec'], e['season'], e['pt']['place_id'], round(e['pt']['lat'], 5), round(e['pt']['lon'], 5), e['pt']['prec'],
            e['pt']['basis'], e['result'], e['dagger'], e['hyp'], 'stated' if e['pt']['named'] else 'inferred', 'medium' if e['pt']['named'] else 'low', 'yes' if e['drawn'] else 'no (callout only)',
            e['src'], e['sids'], e['callout']] for e in es])
        w('pw-ch2-%s-control-proposed.csv' % tag, ['control_id', 'section', 'place', 'place_id', 'lat', 'lon', 'held_by', 'change', 'from', 'show', 'date_precision', 'sources', 'source_ids'],
          [[e['id'], sec, e['control'][0], e['pt']['place_id'], round(e['pt']['lat'], 5), round(e['pt']['lon'], 5), e['control'][1], e['control'][2], D(e['a']), D(e['show']), e['prec'], e['src'], e['sids']]
           for e in es if e['control']])
        w('pw-ch2-%s-legs-proposed.csv' % tag, ['section', 'leg', 'title', 'from', 'to', 'opening_callout'], [[s, l, ti, D(a), D(b), c] for s, l, ti, a, b, c in LEGS if s == sec])
        json.dump({'type': 'FeatureCollection', 'features': [{'type': 'Feature', 'properties': {k: v for k, v in r.items() if k != 'coords'}, 'geometry': {'type': 'LineString', 'coordinates': r['coords']}}
                                                             for r in ROUTES]}, open(os.path.join(OUT, 'pw-ch2-%s-routes-proposed.geojson' % tag), 'w', encoding='utf-8'))
        st = sum(1 for r in rows if r[14] == 'stated')
        summary.append('%s: %d rows (%d events, %d clashes, %d changes of control, %d markers), %d forces, %d steps (%d stated, %d inferred), %d routes' % (
            sec, len(es), sum(e['kind'] == 'event' for e in es), sum(e['kind'] == 'clash' for e in es), sum(e['kind'] == 'control' for e in es), sum(e['kind'] == 'marker' for e in es),
            len([t for t in T if t['sec'] == sec]), len(rows), st, len(rows) - st, len(ROUTES)))
    w('pw-ch2-p5-gazetteer-proposed.csv', ['place_id', 'ancient', 'modern_name', 'lat', 'lon', 'precision_m', 'ident_status', 'basis', 'pleiades_id'], [list(n) for n in NEW])
    w('pw-ch2-p5-hypotheses-proposed.csv', ['hypothesis_id', 'status', 'question', 'readings', 'adopted_reading', 'adopted_because', 'rows', 'source_ids', 'next_step'], HYP)
    for s in summary: print(s)
    print('%d new names-index places proposed; %d hypothesis rows' % (len(NEW), len(HYP)))
    for x in problems: print('PROBLEM', x)
    for x in notes: print('note', x)
    return problems
