r"""The routes a page draws (SR-56, D-283..D-290, D-309..D-315), from the files alone, as its table asks (29 Dec 2026, prompt 4; until then parts/campaign_routes.py and sc_routes.py).

A move is a pair of rows of one force, "GC-GR-02 to GC-GR-03", more than 50 m apart. Asked of every inferred route (one with a `route_method` in the sheet Routes): low, by land, drawn, with a
method and a basis; its ends its two rows' own points; no more than 1.45 times the straight line and 8 km; no more than 40 km a day. No move is drawn as a straight line but those a row names.
A route whose method is `source` (a source gives the way) is not an inferred one.

new_pages() asks every new or rebuilt page, with a table or without (D-314; Morgan, 1 Jan 2027): each march has its Routes row, with how the line was drawn and why. standard.py runs it.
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
    M = moves(table.b); steps = {s['id'] for t in table.b['tracks'] for s in t['steps']}; R = {'%s to %s' % (r['from_pos_id'], r['to_pos_id']): r for r in sheets()['Routes'] if (r.get('route_method') or 'source') != 'source'}; why = lambda k: {r['item']: r for r in table.all(k)}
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


# ---- new and rebuilt pages, of every war (SR-56 as of 1 Jan 2027, D-314) ------------------------------------------------------------------------------------------------------------
MARCH_KM = 5   # a move this long is a march on any page; on a small field, one long enough for an arrow ahead (SR-06, arrows.min_km) is


def marches(b):
    """[(its name, its track, its two rows)] of the moves the rule reaches: each one the page draws a route line for, and each one long enough to be a march"""
    least = min(MARCH_KM, ((b.get('playback') or {}).get('arrows') or {}).get('min_km') or MARCH_KM); out = []
    def centre(at): L = at if isinstance(at[0], list) else [at]; return [sum(q[i] for q in L) / len(L) for i in (0, 1)]
    for t in b['tracks']:
        for p, s in pairs(t['steps']):
            if not p.get('at') or not s.get('at') or p['id'] == s['id']: continue   # one row twice: a force sliding on as it arrives (the exporter's), no march on record
            line = s['via'] if len(s.get('via') or []) > 1 else None
            if length(line) >= 0.05 if line else km(centre(p['at']), centre(s['at'])) >= least: out.append(('%s to %s' % (p['id'], s['id']), t['id'], p, s))
    return out


def unexplained(page, b, W):
    """what a new page's routes lack, a line each"""
    import consistency_check as CC
    text = lambda r, k: str(r.get(k) or '').strip(); drawn = [r for r in W['Routes'] if text(r, 'playback').lower() == 'yes']; by = {(r['from_pos_id'], r['to_pos_id']): r for r in drawn}; ids = {r['route_id']: r for r in W['Routes']}
    start = {t['track_id']: [ids[i] for i in re.split(r'[;,\s]+', text(t, 'start_route')) if i in ids] for t in W['Tracks'] if t['playback_id'] == page}; out = []
    for k, track, p, s in marches(b):
        rows = [by[(p['id'], s['id'])]] if (p['id'], s['id']) in by else start.get(track, []) if p.get('virtual') or p.get('shared') else []
        if not rows: out.append('%s has no row in the sheet Routes: trace its way, or record why it is a straight line' % k)
        for r in rows:
            m = text(r, 'route_method'); why = text(r, 'route_basis'); i = r['route_id']
            if not m or not why: out.append('%s (%s) has no %s' % (k, i, ' and no '.join(x for x, v in (('route_method', m), ('route_basis', why)) if not v)))
            elif m not in CC.ROUTE_METHODS: out.append('%s (%s): no such route_method as %s' % (k, i, m))
            elif m == 'source': out += [] if text(r, 'source_ids') else ['%s (%s): its route_method is source and it cites none' % (k, i)]
            elif text(r, 'confidence') != 'low' or 'inferred' not in (why + ' ' + text(r, 'notes')).lower(): out.append('%s (%s) was worked out (%s), so it must be rated low and its route_basis or notes must say inferred' % (k, i, m))
    for r in ((b.get('playback') or {}).get('after') or {}).get('routes') or []:   # the routes after a battle (SR-43) are settings, not rows
        if not r.get('method') or not r.get('basis'): out.append('the route after the battle "%s" has no method or no basis' % r.get('label'))
    return list(dict.fromkeys(out))   # units that move as one share a row: said once


def new_pages(rep, older):
    """every page but the older ones (standard_pages.json, _routes_older)"""
    import build
    from table_rows import sheets
    W = sheets(); all_ = sorted(build.BATTLES); new = [p for p in all_ if p not in older]
    for p in older: rep.ok(p in all_, 'routes: _routes_older in standard_pages.json names %s, which is no page' % p)
    for p in new:
        for x in unexplained(p, C.battle(p), W): rep.fail('routes: %s: %s (SR-56, D-314)' % (p, x))
    made_up(rep); rep.note('routes: %d new or rebuilt pages asked how each route was drawn and why; %d older ones left as they are' % (len(new), len(older)))


def made_up(rep):
    """the question itself, on made-up rows, so that it is known to bite while there is no new page"""
    row = lambda **k: dict({'route_id': 'R1', 'from_pos_id': 'A', 'to_pos_id': 'B', 'playback': 'yes', 'route_method': 'road', 'route_basis': 'along the pike; inferred', 'confidence': 'low', 'source_ids': 'S1'}, **k)
    def ask(rows, far=0.2, via=None, **play): b = {'playback': play, 'tracks': [{'id': 'T', 'steps': [{'id': 'A', 'at': [-84.0, 34.0]}, dict({'id': 'B', 'at': [-84.0, 34.0 + far]}, **({'via': via} if via else {}))]}]}; return len(unexplained('made-up', b, {'Routes': rows, 'Tracks': []}))
    line = [[-84.0, 34.0], [-84.0, 34.01]]
    for what, got, want in (('a traced road with its reason', ask([row()]), 0), ('a straight line with its reason', ask([row(route_method='straight', route_basis='no road known; inferred')]), 0), ('a way a source gives', ask([row(route_method='source', confidence='medium')]), 0),
                            ('a march with no row', ask([]), 1), ('no method', ask([row(route_method='')]), 1), ('no reason', ask([row(route_basis='')]), 1), ('a worked-out way not marked inferred', ask([row(route_basis='along the pike')]), 1),
                            ('a worked-out way rated medium', ask([row(confidence='medium')]), 1), ('a source not named', ask([row(route_method='source', source_ids='')]), 1), ('a method nobody knows', ask([row(route_method='guess')]), 1),
                            ('a short move with no line', ask([], 0.01), 0), ('a short move with a line', ask([], 0.01, line), 1), ('a short move past the arrow limit of a small field', ask([], 0.01, arrows={'min_km': 0.5}), 1)):
        rep.ok(got == want, 'routes: the check of new pages finds %d faults in %s, not %d' % (got, what, want))
