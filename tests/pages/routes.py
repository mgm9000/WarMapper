r"""The routes a page draws (SR-56, D-283..D-290, D-309..D-315), from the files alone, as its table asks (29 Dec 2026, prompt 4; until then parts/campaign_routes.py and sc_routes.py).

A move is a pair of rows of one force, "GC-GR-02 to GC-GR-03", more than 50 m apart. Asked of every inferred route (one with a `route_method` in the sheet Routes): low, by land, drawn, with a
method and a basis; its ends its two rows' own points; no more than 1.45 times the straight line and 8 km; no more than 40 km a day. No move is drawn as a straight line but those a row names.
"""
import datetime as dt, json, math, os, re
import common as C

ROWS = {
    'routes': False,           # want: "<n> inferred of <m> moves", then as needed "| <n> on record as a march" (its kind in the sheet, for land)
    'straight move': False,    # item: a move; want: why it is drawn straight
    'fast march': False,       # item: a move of more than 40 km a day; want: why
    'waypoint': False,         # item: "<move>, <place>"; want: "[lon, lat] | <km> km": its route passes so near
    'route length': False,     # item: a move; want: "<a> to <b> km", or "<x> km straight | <y> km" as reported (within 0.2 and 1 km)
    'rivers': False,           # want: "<the map> | <m> m wide | <km> km": a river so wide is crossed only so near a route's end or waypoint, or on a road the map draws
    'river crossing': False,   # item: a move; want: "<river> | <why>": a crossing away from all of these
}


def km(a, b): k = 111.32 * math.cos(math.radians((a[1] + b[1]) / 2)); return math.hypot((a[0] - b[0]) * k, (a[1] - b[1]) * 110.9)
def length(l): return sum(km(a, b) for a, b in zip(l, l[1:]))
def pairs(l): return zip(l, l[1:])


def seg_dist(p, a, b):
    k = 111.32 * math.cos(math.radians(p[1])); ax, ay, bx, by = (a[0] - p[0]) * k, (a[1] - p[1]) * 110.9, (b[0] - p[0]) * k, (b[1] - p[1]) * 110.9
    dx, dy = bx - ax, by - ay; t = 0 if dx == dy == 0 else max(0, min(1, -(ax * dx + ay * dy) / (dx * dx + dy * dy))); return math.hypot(ax + t * dx, ay + t * dy)


def near(p, line): return min(seg_dist(p, a, b) for a, b in pairs(line))


def cross(p, q, r, s):
    d = (q[0] - p[0]) * (s[1] - r[1]) - (q[1] - p[1]) * (s[0] - r[0])
    if abs(d) < 1e-15: return None
    t = ((r[0] - p[0]) * (s[1] - r[1]) - (r[1] - p[1]) * (s[0] - r[0])) / d; u = ((r[0] - p[0]) * (q[1] - p[1]) - (r[1] - p[1]) * (q[0] - p[0])) / d
    return [p[0] + t * (q[0] - p[0]), p[1] + t * (q[1] - p[1])] if 0 <= t <= 1 and 0 <= u <= 1 else None


def crossings(line, river): return [x for u, v in pairs(line) for a, b in pairs(river) for x in [cross(u, v, a, b)] if x]
def ground(map_id): return json.load(open(os.path.join(C.ROOT, 'data', 'recon', map_id + '.geojson'), encoding='utf-8'))['features']


def moves(b):
    """{"A to B": (its two rows, its line)} of a battle file"""
    return {'%s to %s' % (p['id'], s['id']): (p, s, s['via']) for t in b['tracks'] for p, s in pairs(t['steps']) if s.get('via') and km(s['via'][0], s['via'][-1]) >= 0.05}


def check(table, rep):
    """the rows of ROWS; what to say of it"""
    if not table.all('routes'): return ''
    from table_rows import number, sheets, span
    M = moves(table.b); steps = {s['id'] for t in table.b['tracks'] for s in t['steps']}; R = {'%s to %s' % (r['from_pos_id'], r['to_pos_id']): r for r in sheets()['Routes'] if r.get('route_method')}; why = lambda k: {r['item']: r for r in table.all(k)}
    straight, fast, cut = why('straight move'), why('fast march'), why('river crossing'); way = {}; n = march = 0; total = 0
    for r in table.all('waypoint'): at, _, d = r['want'].partition(' | '); m, _, place = r['item'].partition(', '); way.setdefault(m, []).append((json.loads(at), number(d), place, r))
    for k in [k for w in (straight, fast, cut, way, why('route length')) for k in w]: rep.ok(k in M, 'routes: the table speaks of %s, which is no move of the page' % k)
    wide = table.want('rivers'); G = ground(wide.split(' | ')[0]) if wide else []
    rivers = [f for f in G if f['properties'].get('kind') == 'stream' and float(f['properties'].get('width_m') or 0) >= number(wide.split(' | ')[1])]; roads = [f['geometry']['coordinates'] for f in G if f['properties'].get('kind') == 'road' and f['geometry']['type'] == 'LineString']
    for k, (p, s, line) in M.items():
        r = R.get(k)
        if k not in straight: rep.ok(len(line) > 2 and s.get('via_basis') != 'straight', 'routes: %s is drawn as a straight line (SR-56)' % k)
        for at, d, place, w in way.get(k, []): rep.ok(near(at, line) <= d, 'routes: %s does not pass %s (%.1f km; %s)' % (k, place, near(at, line), w['guards']))
        if not r: continue   # a road traced on the map, on record as such
        n += 1; march += r['kind'] == 'march'; D, S = length(line), km(line[0], line[-1]); total += D; pt = lambda q: q['at'][0] if isinstance(q['at'][0], list) else q['at']
        rep.ok(r['confidence'] == 'low' and r['kind'] in ('land', 'march') and r['playback'] == 'yes' and r['route_method'] in ('road', 'relief', 'straight') and (r.get('route_basis') or '').strip(), 'routes: %s is not low, by land and drawn, with a method and a basis (SR-56)' % k)
        rep.ok(km(line[0], pt(p)) < 0.001 and km(line[-1], pt(s)) < 0.001, "routes: an end of %s is not its row's own point" % k); rep.ok(D <= 1.45 * S + 8, 'routes: %s is %.0f km against %.0f straight' % (k, D, S))
        days = max(1, (dt.date.fromisoformat(s['show'][0][:10]) - dt.date.fromisoformat(p['show'][1][:10])).days); rep.ok(D / days <= 40 or k in fast, 'routes: %s is %.0f km in %d day(s)' % (k, D, days))
        for f in rivers:
            for x in crossings(line, f['geometry']['coordinates']):
                by = min([km(x, line[0]), km(x, line[-1])] + [km(x, at) for at, *_ in way.get(k, [])]) <= number(wide.split(' | ')[2]); name = f['properties'].get('desc')
                rep.ok(by or any(seg_dist(x, a, b) <= 0.6 for l in roads for a, b in pairs(l)) or (k in cut and cut[k]['want'].split(' | ')[0] == name), 'routes: %s crosses the %s at %.3f N %.3f W, away from its ends, a road of the map and any crossing on record' % (k, name, x[1], -x[0]))
    q = table.want('routes'); want = [int(x) for x in re.findall(r'\d+', q)] + [0]; rep.ok([n, len(M), march] == want[:3], 'routes: %d inferred of %d moves, %d on record as a march, not %s' % (n, len(M), march, q))
    held = [k for k in R if set(k.split(' to ')) <= steps]; rep.ok(sorted(held) == sorted(k for k in M if k in R), 'routes: on record and not drawn: %s' % sorted(set(held) - set(M)))
    for k, r in why('route length').items():
        if k not in M: continue
        line = M[k][2]; D = length(line)
        if ' straight | ' in r['want']: a, b = [number(x) for x in r['want'].split(' | ')]; ok = abs(D - b) <= 1 and abs(km(line[0], line[-1]) - a) <= 0.2
        else: a, b = span(r['want'].replace(' km', '')); ok = a <= D <= b
        rep.ok(ok, 'routes: %s is %.1f km (%.1f straight), not %s (%s)' % (k, D, km(line[0], line[-1]), r['want'], r['guards']))
    return '; %d routes, %.0f km' % (n, total)
