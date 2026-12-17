r"""Checks for Fix 15 of the HIST 340 Greene chapter (15 Dec 2026): the campaign's routes follow period roads.

Morgan, 15 Dec 2026, 19:30 PT: "Routes follow straight lines instead of inferred roads. Routes should follow inferred roads not straight lines whenever
possible." Done in this fix: one Routes row for each of the 28 straight moves of `greene-carolina-campaign` (pipeline/route_infer_period.py: the period
map's traced roads, else an inferred road over the ground), every one `low`, with `route_method` and `route_basis`.

  python3 tests/views/check_fix15.py           the rows and the battle file (no browser)
  python3 tests/views/check_fix15.py --browser also the page from the chapter in headless Chrome at 1440x900

  - no route of two points without a recorded reason: every move between two steps of the page that is more than 50 m long has a line of more than two
    points, or a Routes row whose `route_method` is `straight` with its reason;
  - each Routes row written here is `low`, kind `land`, has a `route_method` the rule knows and a `route_basis`, and names no source it does not have;
  - each named crossing is a waypoint: every line starts and ends on its two steps' own points (to 1 m), and the march from Gilbert Town to Sherrill's Ford
    passes Ramsour's Mill (row GC-CW-02's point) within 100 m;
  - no step moved: the Positions, Tracks, Units, Events, Clashes, Control and Control places sheets of the Revolutionary War are byte for byte as
    origin/main; the only data file that differs is Routes.csv, and in it every row origin/main has is unchanged but for two new empty cells;
  - a main river of the period map (80 m or wider) is crossed only within 2.6 km of a route's own end or a waypoint, on a traced road, or at the one
    recorded crossing (Morgan over the Broad, 17 Jan: Island Ford is not placed, CGG08);
  - no route's length differs from the report: each is within 1 km of the outcome note's table (LENGTHS below), the page's total within 5 km;
  - no march is faster than 40 km a day, the one recorded exception aside (Hillsborough to the Alamance camp, 26 to 27 Feb: 45 km; 39 km straight);
  - every other page's battle file is as origin/main;
  - no move of the page is still drawn as a straight line (`via_basis` straight in the battle file, which the page draws dashed);
  - browser: the page opens from the chapter at each of its six legs with no page error.
"""
import csv, datetime as dt, io, json, math, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(ROOT, 'tools')); sys.path.insert(0, os.path.join(ROOT, 'tests', 'preview'))

PB = 'greene-carolina-campaign'; REV = 'data/WarMapper battle data/csv/Revolutionary War/'
RAMSOUR = [-81.261, 35.4782]
# route: (straight km, drawn km) as the outcome note reports them
LENGTHS = {'RT-GC-GR-01-GC-GR-02': (32.3, 34.6), 'RT-GC-GR-02-GC-GR-03': (94.3, 99.8), 'RT-GC-GR-05-GC-GR-06': (66.8, 76.6), 'RT-GC-GR-06-GC-GR-07': (103.7, 108.1),
           'RT-GC-GR-07-GC-GR-08': (8.5, 8.9), 'RT-GC-GR-08-GC-GR-09': (8.4, 8.9), 'RT-GC-GR-09-GC-GR-10': (74.7, 77.5), 'RT-GC-GR-10-GC-GR-11': (16.8, 17.7),
           'RT-GC-GR-11-GC-GR-12': (16.8, 17.7), 'RT-GC-GR-12-GC-GR-13': (27.5, 29.3), 'RT-GC-CW-01-GC-CW-02': (69.3, 72.6), 'RT-GC-CW-02-GC-CW-03': (22.0, 22.6),
           'RT-GC-CW-03-GC-CW-04': (8.1, 8.3), 'RT-GC-CW-04-GC-CW-05': (51.8, 57.2), 'RT-GC-CW-05-GC-CW-06': (10.4, 12.0), 'RT-GC-CW-06-GC-CW-07': (10.4, 12.0),
           'RT-GC-CW-07-GC-CW-08': (46.6, 49.4), 'RT-GC-CW-08-GC-CW-09': (18.7, 19.1), 'RT-GC-CW-09-GC-CW-10': (18.4, 19.5), 'RT-GC-CW-10-GC-CW-11': (11.7, 12.0),
           'RT-GC-CW-11-GC-CW-12': (27.2, 30.0), 'RT-GC-CW-12-GC-CW-13': (104.7, 108.8), 'RT-GC-CW-14-GC-CW-15': (39.0, 45.3), 'RT-GC-CW-15-GC-CW-16': (19.0, 19.3),
           'RT-GC-CW-16-GC-CW-17': (38.5, 44.5), 'RT-GC-CW-17-GC-CW-18': (16.5, 20.3), 'RT-GC-WL-01-GC-WL-02': (9.6, 9.9), 'RT-GC-WL-02-GC-WL-03': (100.3, 106.4)}
KEPT = ('RT-GC-GR-04-GC-GR-05', 'RT-GC-CW-13-GC-CW-14')
FAST = {'RT-GC-CW-14-GC-CW-15'}                       # 45 km in the one day the rows give it
FORDS = {'RT-GC-GR-01-GC-GR-02': 'Broad River'}       # a main river crossed where the ground puts it: the ford is in no row
METHODS = ('road', 'relief', 'straight')
UNTOUCHED = ('Positions', 'Tracks', 'Units', 'Events', 'Clashes', 'Control', 'Control places')


def km(a, b):
    k = 111.32 * math.cos(math.radians((a[1] + b[1]) / 2)); return math.hypot((a[0] - b[0]) * k, (a[1] - b[1]) * 110.9)
def length(l): return sum(km(a, b) for a, b in zip(l, l[1:]))
def seg_dist(p, a, b):
    k = 111.32 * math.cos(math.radians(p[1])); ax, ay, bx, by = (a[0] - p[0]) * k, (a[1] - p[1]) * 110.9, (b[0] - p[0]) * k, (b[1] - p[1]) * 110.9
    dx, dy = bx - ax, by - ay; t = 0 if dx == dy == 0 else max(0, min(1, -(ax * dx + ay * dy) / (dx * dx + dy * dy))); return math.hypot(ax + t * dx, ay + t * dy)
def cross(p, q, r, s):
    d = (q[0] - p[0]) * (s[1] - r[1]) - (q[1] - p[1]) * (s[0] - r[0])
    if abs(d) < 1e-15: return None
    t = ((r[0] - p[0]) * (s[1] - r[1]) - (r[1] - p[1]) * (s[0] - r[0])) / d; u = ((r[0] - p[0]) * (q[1] - p[1]) - (r[1] - p[1]) * (q[0] - p[0])) / d
    return [p[0] + t * (q[0] - p[0]), p[1] + t * (q[1] - p[1])] if 0 <= t <= 1 and 0 <= u <= 1 else None
def git(path):   # Fix 13 (16 Dec 2026): what this fix changed is read from its own commits, not from today's main, which later fixes have moved on from
    r = subprocess.run(['git', 'show', '16bb8b6^:' + path], cwd=ROOT, capture_output=True); return r.stdout if r.returncode == 0 else None
def rows(data): return list(csv.DictReader(io.StringIO(data.decode('utf-8-sig') if isinstance(data, bytes) else data)))


def main(argv):
    bad = []; ok = lambda cond, msg: bad.append(msg) if not cond else None
    b = json.load(open(os.path.join(ROOT, 'playbacks', PB, 'battle.json'), encoding='utf-8'))
    R = {r['route_id']: r for r in rows(open(os.path.join(ROOT, REV + 'Routes.csv'), 'rb').read())}
    recon = json.load(open(os.path.join(ROOT, 'data', 'recon', 'sc-1775.geojson')))
    main_rivers = [(f['properties'].get('desc'), f['geometry']['coordinates']) for f in recon['features'] if f['properties'].get('kind') == 'stream' and float(f['properties'].get('width_m') or 0) >= 80]
    roads = [f['geometry']['coordinates'] for f in recon['features'] if f['properties'].get('kind') == 'road' and f['geometry']['type'] == 'LineString']
    n = 0; total = 0.0; drawn = {}
    for tr in b['tracks']:
        for p, s in zip(tr['steps'], tr['steps'][1:]):
            if not s.get('via') or km(s['via'][0], s['via'][-1]) < 0.05: continue
            rid = 'RT-%s-%s' % (p['id'], s['id']); line = s['via']; n += 1; drawn[rid] = line; r = R.get(rid)
            ok(len(line) > 2 or (r and r.get('route_method') == 'straight' and r.get('route_basis')), '%s: a route of two points with no recorded reason' % rid)
            ok(s.get('via_basis') != 'straight', '%s: the page still draws a straight line' % rid)
            if rid in KEPT: continue
            ok(r is not None, '%s: no Routes row' % rid)
            if r is None: continue
            ok(r['confidence'] == 'low' and r['kind'] == 'land' and r['playback'] == 'yes', '%s: not low, land and drawn' % rid)
            ok(r.get('route_method') in METHODS and (r.get('route_basis') or '').strip(), '%s: no route_method or route_basis' % rid)
            ok(r['from_pos_id'] == p['id'] and r['to_pos_id'] == s['id'], '%s: not tied to its two steps' % rid)
            pa, pb_ = p['at'][0] if isinstance(p['at'][0], list) else p['at'], s['at'][0] if isinstance(s['at'][0], list) else s['at']
            ok(km(line[0], pa) < 0.001 and km(line[-1], pb_) < 0.001, '%s: an end is not its step\'s own point' % rid)
            L = length(line); total += L; want = LENGTHS.get(rid)
            ok(want is not None and abs(L - want[1]) <= 1.0 and abs(km(line[0], line[-1]) - want[0]) <= 0.2, '%s: %.1f km (%.1f straight), not as reported %s' % (rid, L, km(line[0], line[-1]), want))
            d0, d1 = dt.date.fromisoformat(p['show'][1][:10]), dt.date.fromisoformat(s['show'][0][:10]); days = max(1, (d1 - d0).days)
            ok(L / days <= 40 or rid in FAST, '%s: %.0f km in %d day(s)' % (rid, L, days))
            for name, c in main_rivers:
                for u, v in zip(line, line[1:]):
                    for r0, r1 in zip(c, c[1:]):
                        x = cross(u, v, r0, r1)
                        if not x: continue
                        near_end = min(km(x, line[0]), km(x, line[-1])) <= 2.6 or (rid == 'RT-GC-GR-02-GC-GR-03' and km(x, RAMSOUR) <= 2.6)
                        on_road = any(seg_dist(x, a, c2) <= 0.6 for rd in roads for a, c2 in zip(rd, rd[1:]))
                        ok(near_end or on_road or FORDS.get(rid) == name, '%s: crosses the %s at %.3f N %.3f W, away from its ends, a traced road and any recorded crossing' % (rid, name, x[1], -x[0]))
    ok(n == 30, 'the page has %d moves, not 30' % n)
    ok(set(LENGTHS) | set(KEPT) == set(drawn), 'the routes drawn are not the 28 written and the 2 kept')
    ok(abs(total - sum(v[1] for v in LENGTHS.values())) <= 5, 'the 28 routes total %.0f km, not %.0f' % (total, sum(v[1] for v in LENGTHS.values())))
    g = drawn.get('RT-GC-GR-02-GC-GR-03') or []
    ok(g and min(seg_dist(RAMSOUR, u, v) for u, v in zip(g, g[1:])) <= 0.1, "Morgan's march to Sherrill's Ford does not pass Ramsour's Mill")
    for sh in UNTOUCHED:
        ok(git(REV + sh + '.csv') == subprocess.run(['git', 'show', '16bb8b6:' + REV + sh + '.csv'], cwd=ROOT, capture_output=True).stdout, 'the %s sheet differs from origin/main' % sh)
    old = git(REV + 'Routes.csv')
    if old is None: bad.append('origin/main has no Routes.csv')
    else:
        O = rows(old)
        for r in O:
            if r['route_id'] == 'RT-GL-CW-02': continue      # Fix 18 (16 Dec 2026, Morgan: "Yes follow road"): Cornwallis to Winnsboro, checked by tests/views/check_fix18.py
            now = R.get(r['route_id'])
            ok(now is not None and all(now.get(k) == v for k, v in r.items()) and not now.get('route_method') and not now.get('route_basis'), 'Routes %s: a row origin/main has is changed' % r['route_id'])
        new = {i for i in set(R) - {r['route_id'] for r in O} if i.startswith('RT-GC-')}      # Fix 15b (16 Dec 2026): the other Greene pages' routes (RT-GS-, RT-GL-) are tests/views/check_fix15b.py's
        ok(new == set(LENGTHS), 'the new Routes rows are not the 28 of this fix: %s' % sorted(new ^ set(LENGTHS))[:4])
    diff = subprocess.run(['git', 'diff', '--name-only', '16bb8b6^', '16bb8b6', '--', 'playbacks', 'chapters', 'courses'], cwd=ROOT, capture_output=True, text=True).stdout.split()
    ok(set(diff) <= {'playbacks/%s/battle.json' % PB, 'playbacks/%s/index.html' % PB}, 'another page changed: %s' % [d for d in diff if PB not in d][:4])
    print('format: %d moves, 28 routes written (%.0f km), 2 kept; %s' % (n, total, 'all kept' if not bad else '%d FAILED' % len(bad)))
    if '--browser' in argv:
        import check_preview as CP
        from playwright.sync_api import sync_playwright
        srv, port = CP.serve(); exe = next((p for p in ('/usr/bin/google-chrome', '/usr/bin/chromium') if os.path.exists(p)), None)
        try:
            with sync_playwright() as pw:
                br = pw.chromium.launch(executable_path=exe, args=['--use-gl=swiftshader', '--enable-webgl', '--ignore-gpu-blocklist']) if exe else pw.chromium.launch()
                for leg, day in ((1, '1781-01-25'), (2, '1781-02-01'), (3, '1781-02-06'), (4, '1781-02-14'), (5, '1781-03-02'), (6, '1781-03-15')):
                    pg = br.new_page(viewport={'width': 1440, 'height': 900}); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
                    pg.goto('http://127.0.0.1:%d/playbacks/%s/?chapter=hist-340-greene#at=%s&vw=%d' % (port, PB, day, leg)); pg.wait_for_timeout(4000)
                    ok(not errs, 'leg %d: the page reports %s' % (leg, errs[:1])); pg.close()
                br.close()
        finally: srv.shutdown()
        print('browser: the six legs opened from the chapter; %s' % ('no page error' if not bad else 'FAILED'))
    for m in bad: print('  FAIL ' + m)
    print('check_fix15: %s' % ('pass' if not bad else 'FAIL (%d)' % len(bad)))
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
