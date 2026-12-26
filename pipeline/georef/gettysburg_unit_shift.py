"""What the new fit of the 1876 map would do to the units read off it (25 Dec 2026). It moves nothing: it reads Positions.csv and writes gettysburg_unit_shift.csv.
The record of Prompt 1: the rows were moved on 26 Dec 2026 (gettysburg_moves.py), so it is not to be run again.

  python3 pipeline/georef/gettysburg_unit_shift.py <folder of the park's layers, unzipped>

Each position whose place was read off Bachelder's 1876 sheet (`coord_source` map_read) is taken back to its pixel through the old fit (gettysburg_georef.py), carried to Warren's scan, and from there to the
ground through gettysburg_warren_fits.py. `stands_wrong_side_of`: the roads, runs, wood edges and fences between where the row stands now and where the new fit puts it: what a reader would see it on the wrong
side of, on a map drawn to the true ground, if it were not moved. A line is judged at five places along it and counted where at least three agree. Roads are today's lines of the old roads; runs, woods and fences are
the park's 1863 layers, corrected.
"""
import csv, json, math, os, sys
import numpy as np
from shapely.geometry import LineString, MultiLineString, Polygon
from shapely.ops import unary_union

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); sys.path.insert(0, HERE)
import gettysburg_georef as OLD, gettysburg_warren_fits as W

ROADS = {'Chambersburg Road': 'Chambersburg Pike', 'Chambersburg Street': 'Chambersburg Pike', 'Buford Avenue': 'Chambersburg Pike', 'Mummasburg Road': 'Mummasburg road', 'Mummasburg Street': 'Mummasburg road', 'Biglerville Road': 'Carlisle road', 'Carlisle Street': 'Carlisle road', 'Old Harrisburg Road': 'Harrisburg road',
         'Harrisburg Street': 'Harrisburg road', 'Hunterstown Road': 'Hunterstown road', 'York Road': 'York pike', 'York Street': 'York pike', 'Hanover Road': 'Hanover road', 'Fairfield Road': 'Fairfield road', 'West Middle Street': 'Fairfield road', 'Herrs Ridge Road': 'Herr Ridge road', 'Old Mill Road': 'Old Mill road',
         'Table Rock Road': 'Table Rock road', 'Baltimore Pike': 'Baltimore Pike', 'Baltimore Street': 'Baltimore Pike', 'Emmitsburg Road': 'Emmitsburg road', 'Taneytown Road': 'Taneytown road', 'Seminary Ridge Avenue': 'Seminary lane', 'Hanover Subdivision': 'railroad bed'}


def new(lat, lon):
    e, n = OLD.ll2m(lat, lon); e, n = e - OLD.tx, n - OLD.ty; k = OLD.a ** 2 + OLD.b ** 2; px = ((OLD.a * e - OLD.b * n) / k, (-OLD.b * e - OLD.a * n) / k); back = OLD.px2ll(*px); assert abs(back[0] - lat) < 1e-7 and abs(back[1] - lon) < 1e-7
    return W.warren_to_ground(W.bachelder_to_warren([px]))[0]


def unpack(s):
    x = y = 0; out = []
    for i, q in enumerate(s.split(';')): a, b = map(int, q.split(',')); x, y = (a, b) if i == 0 else (x + a, y + b); out.append((x / 1e5, y / 1e5))
    return np.array(out)


def layer(folder, name):
    import shapefile
    for d, _, fs in os.walk(folder):
        for f in fs:
            if f.upper() == name.upper() + '.SHP':
                for s in shapefile.Reader(os.path.join(d, f)).shapeRecords():
                    p = np.array(s.shape.points); q = (list(getattr(s.shape, 'parts', [0])) or [0]) + [len(p)]
                    if len(p): z = W.park(p); yield s.record.as_dict(), [W.xy(z[a:b, 1], z[a:b, 0]) for a, b in zip(q, q[1:])]


def ground(folder):
    G = {}
    for k, c, n, s in json.load(open(os.path.join(ROOT, 'playbacks', 'gettysburg', 'battle.json'), encoding='utf-8'))['base']['lines']:
        if n in ROADS: p = unpack(s); G.setdefault(('road', ROADS[n]), []).append(LineString(W.xy(p[:, 1], p[:, 0])))
    for r, parts in layer(folder, 'stream63'): G.setdefault(('run', 'a run'), []).extend(LineString(p) for p in parts if len(p) > 1)
    for r, parts in layer(folder, 'cover63'):
        if r['COVER'] == 'woods': G.setdefault(('wood', "a wood's edge"), []).extend(LineString(p) for p in parts if len(p) > 2)
    for r, parts in layer(folder, 'fenall63'): G.setdefault(('fence', 'a fence'), []).extend(LineString(p) for p in parts if len(p) > 1)
    return {k: unary_union(v) for k, v in G.items()}


def main(folder):
    G = ground(folder); rows = []; names = {r['unit_id']: r for r in csv.DictReader(open(os.path.join(ROOT, 'data', 'WarMapper battle data', 'csv', 'U.S. Civil War', 'Units.csv'), encoding='utf-8'))}
    for r in csv.DictReader(open(os.path.join(ROOT, 'data', 'WarMapper battle data', 'csv', 'U.S. Civil War', 'Positions.csv'), encoding='utf-8')):
        if r['campaign_id'] != 'ACW-GETT' or r['coord_source'] != 'map_read': continue
        P = [(float(r['lat']), float(r['lon']))] + [tuple(map(float, q.split(','))) for q in (r['via'] or '').split(';') if q.strip()] + ([(float(r['line_end_lat']), float(r['line_end_lon']))] if r['line_end_lat'] else [])
        A = np.array([W.xy(*p) for p in P]); B = np.array([W.xy(*new(*p)) for p in P]); 
        if len(A) == 1: a, b = A, B
        else: la, lb = LineString(A), LineString(B); a, b = (np.array([g.interpolate(f, normalized=True).coords[0] for f in (.1, .3, .5, .7, .9)]) for g in (la, lb))
        d = B.mean(0) - A.mean(0); m = float(np.hypot(*d)); side = 'N NE E SE S SW W NW'.split()[int(((math.degrees(math.atan2(d[0], d[1])) + 22.5) % 360) // 45)]; wrong = []
        for (kind, name), g in G.items():
            hit = sum(LineString([p, q]).crosses(g) for p, q in zip(a, b))
            if hit * 2 > len(a): wrong.append(name)
        rows.append(dict(pos_id=r['pos_id'], unit_id=r['unit_id'], unit=names[r['unit_id']].get('label') or names[r['unit_id']].get('unit_name') or r['unit_id'], drawn_from=(r['show_from'] or r['start_earliest'])[5:], drawn_to=(r['show_to'] or r['end_latest'])[5:], moves_m=round(m), toward=side, east_m=round(float(d[0])), north_m=round(float(d[1])), stands_wrong_side_of='; '.join(wrong)))
    rows.sort(key=lambda q: -q['moves_m'])
    with open(os.path.join(HERE, 'gettysburg_unit_shift.csv'), 'w', newline='', encoding='utf-8') as f: w = csv.DictWriter(f, rows[0].keys(), lineterminator='\n'); w.writeheader(); w.writerows(rows)
    m = np.array([q['moves_m'] for q in rows]); print(len(rows), 'positions; median', np.median(m), 'worst', m.max(), 'over 25 m:', (m > 25).sum(), 'over 50 m:', (m > 50).sum())
    from collections import Counter
    c = Counter(x for q in rows for x in q['stands_wrong_side_of'].split('; ') if x); print(c, 'any', sum(bool(q['stands_wrong_side_of']) for q in rows), 'other than a fence', sum(any(x and x != 'a fence' for x in q['stands_wrong_side_of'].split('; ')) for q in rows))
    return rows


if __name__ == '__main__': main(sys.argv[1])
