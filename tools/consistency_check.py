"""Check that every WarMapper battle keeps to the shared rules (docs/standing-rules.md, docs/presets.md).

  python3 tools/consistency_check.py                    rebuild every battle, then report (1) to (4) below
  python3 tools/consistency_check.py --against main     also list, battle by battle, what changed since main (a branch, a commit or a tag)
  python3 tools/consistency_check.py --against main --expect trenton,cowpens
                                                        and fail if any other battle's file changed (a change you did not mean to make)

(1) Rebuild. Every battle file is written again from the CSV files, in a temporary folder, and compared with the one in the repo, and
    every page with its battle file. A difference means the data or the exporter changed and the export (or build) was not run.
(2) Changes since another version (--against): for each battle, the playback settings that changed (before -> after) and the other parts
    of the battle file that changed. Battles with no change are listed as such.
(3) Presets: for each battle, the presets it is based on and every row of its own that differs from them, with its reason (the why
    column) or "no reason recorded". Rows that only repeat a preset are listed too: they can go.
(4) Rules a program can check, each named by its number in the register. A broken rule fails the check; a warning (units of the two
    sides drawn on top of each other, a difference with no reason) is listed but does not.
(5) The names index (Sources and notes, Gazetteer and Name forms) checked whole, used by a playback or not: a place with no source, a
    certain identification or a battle site placed with no source that makes it so, and the other rules of export_battles.names_index_rules.

Exit code 0 when nothing failed. It changes no file.
"""
import argparse, json, math, os, re, subprocess, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools')); sys.path.insert(0, os.path.join(ROOT, 'pipeline'))
import export_battles as E
import battlefile as bf

AMPM = re.compile(r'\b\d{1,2}(?::\d{2})?\s?(?:[ap]\.\s?m\.|[AP]M\b|[ap]m\b)|\b(?:a\.m\.|p\.m\.)', re.I)


def flat(o, pre=''):
    """{'zoom.max': 8, 'bases.2.short': 'Modern', ...}: a nested setting as the dotted names of the Playback settings sheet."""
    out = {}
    if isinstance(o, dict):
        for k, v in o.items(): out.update(flat(v, pre + str(k) + '.'))
    elif isinstance(o, list) and o and all(isinstance(v, dict) for v in o):
        for i, v in enumerate(o): out.update(flat(v, pre + str(i + 1) + '.'))
    else: out[pre[:-1]] = o
    return out


def show(v):
    s = json.dumps(v, ensure_ascii=False); return s if len(s) <= 70 else s[:67] + '...'


def rebuild(W):
    """{playback: (battle file text as the exporter writes it now, the battle)}, each written to a temporary file beside the battle's own
    (where its map pictures are, which the format check looks for) and removed again."""
    import contextlib, io
    out = {}
    for pb in W['Playbacks']:
        folder = os.path.join(ROOT, 'playbacks', pb['playback_id']); os.makedirs(folder, exist_ok=True)
        fd, p = tempfile.mkstemp(prefix='.check-', suffix='.json', dir=folder); os.close(fd)
        try:
            with contextlib.redirect_stdout(io.StringIO()): b = bf.write(E.export(pb, W), p)
            out[pb['playback_id']] = (open(p, encoding='utf-8').read(), b)
        finally: os.remove(p)
    return out


def build_retired():
    """The retired pages (tools/build.py RETIRED): their data stays, their page is a pointer."""
    sys.path.insert(0, os.path.join(ROOT, 'tools')); import build
    return build.RETIRED


def page_current(name):
    """Whether the page has the battle file the repo has (tools/build.py writes it in)."""
    sys.path.insert(0, os.path.join(ROOT, 'tools')); import build
    p = os.path.join(ROOT, 'playbacks', name, 'index.html')
    if name in build.RETIRED: return os.path.exists(p) and open(p, encoding='utf-8').read() == build.retired_page(name)   # a retired page (20 Dec 2026, SC-20) is its pointer
    return os.path.exists(p) and open(p, encoding='utf-8').read() == build.site_page(name)


def changes(old, new):
    """Lines saying what changed in one battle file: settings one by one, the rest by part."""
    lines = []
    a, b = flat(old.get('playback') or {}), flat(new.get('playback') or {})
    for k in sorted(set(a) | set(b)):
        if a.get(k, '<unset>') != b.get(k, '<unset>'):
            lines.append('  setting %s: %s -> %s' % (k, show(a[k]) if k in a else 'not set', show(b[k]) if k in b else 'not set'))
    for part in sorted(set(old) | set(new)):
        if part == 'playback' or old.get(part) == new.get(part): continue
        if part == 'tracks':
            A = {s['id']: s for t in old['tracks'] for s in t['steps']}; B = {s['id']: s for t in new['tracks'] for s in t['steps']}
            ch = [i for i in set(A) | set(B) if A.get(i) != B.get(i)]
            lines.append('  tracks: %d steps changed (%s)' % (len(ch), ', '.join(sorted(ch)[:12]) + (' ...' if len(ch) > 12 else '')))
        else: lines.append('  %s changed' % part)
    return lines


def git_file(ref, path):
    try: return subprocess.run(['git', 'show', '%s:%s' % (ref, path)], cwd=ROOT, capture_output=True, text=True, check=True).stdout
    except subprocess.CalledProcessError: return None


def overrides(W, name):
    """(presets, [(setting, own value, preset value, why)], [settings that only repeat a preset]) for one battle."""
    rows = [r for r in W['Playback settings'] if r.get('playback_id') == name]
    own = E.settings(rows); names = E.chain(own); P = E.preset_table(W); F = {}
    for n in names: F.update(flat(E.settings(P.get(n, []))))
    use = {m.group(1): str(r['value']) for r in rows for m in [re.match(r'bases\.(\d+)\.use$', str(r['setting']))] if m}
    pb = next(p for p in W['Playbacks'] if p['playback_id'] == name)
    D = {k: v for k, v in F.items() if not k.startswith('base.')}; D = E.settings([{'setting': k, 'value': json.dumps(v) if isinstance(v, (list, dict)) else v} for k, v in D.items()])
    D.setdefault('rate', own.get('rate'))
    if D.get('rate') is None: D.pop('rate')
    E.derive(D, {'time_unit': pb['time_unit'], 'extent': [float(pb[k]) for k in ('west', 'south', 'east', 'north')]})
    for k, v in flat(D).items():
        if k not in F and k != 'rate': F[k] = v          # worked out from the battle (arrows.min_km, arrows.reach_minutes, trails.fade_after ...)
    diff, same = [], []
    for r in rows:
        s = str(r['setting']); v = E.settings([{'setting': 'x', 'value': r['value']}])['x']
        m = re.match(r'bases\.(\d+)\.(.+)$', s)
        key = 'base.%s.%s' % (use[m.group(1)], m.group(2)) if m and m.group(1) in use and m.group(2) != 'use' else s
        if key in F:
            if F[key] == v: same.append(s)
            else: diff.append((s, v, F[key], E.text(r.get('why'))))
    return names, diff, same


def rules(b, W):
    """(failures, warnings) for one battle file: the rules of the register that a program can check. Dates before 1 CE are compared as the
    tools carry them (shifted: pipeline/battlefile.py, BCE_SHIFT) and printed back as the file writes them."""
    fail, warn = _rules(bf.shift_tree(b), W)
    back = lambda m: bf.unshift(m.group(0))
    real = lambda xs: [re.sub(r'(?<![\d-])[5-9]\d{3}-\d\d-\d\d(?:T\d\d:\d\d)?', back, x) for x in xs]
    return real(fail), real(warn)


def unpack(t):
    """The battle file's packed points ('lon,lat;dlon,dlat;...' in 0.00001 degree) as [[lon, lat], ...]."""
    out = []; x = y = 0
    for i, q in enumerate(str(t).split(';')):
        a, c = (int(v) for v in q.split(',')); x, y = (a, c) if i == 0 else (x + a, y + c); out.append([x / 1e5, y / 1e5])
    return out


def sea_land_rules(b, fail, warn, tol=1500):
    """Fleets and armies keep to their element (30 Nov 2026, the Punic Wars; SR-08, the connection rule). Against the reconstruction's sea
    (features of kind sea): a route of kind sea that crosses land fails; with playback.checks.sea_land on, so does a land route that crosses open
    sea, unless the route is a named crossing (Routes crossing yes, the Strait of Messina). A stretch within `tol` metres of the traced coast is
    allowed, because a traced coast is good to a kilometre or two. Pure Python: ray casting, and the distance to the coast only where needed."""
    seas = [[unpack(r) for r in (a if isinstance(a, list) else [a])] for rc in b.get('reconstructions', []) for f in rc.get('features', []) if f.get('kind') == 'sea'
            for a in (f['at'] if f.get('shape') == 'areas' else [f['at']])]   # an `areas` feature (several areas under one record) is each of its areas (30 Nov 2026, Session 2)
    if not seas: return
    lat0 = b['view']['origin'][1]; kx = 111320 * math.cos(math.radians(lat0)); ky = 111040
    def inside(pt, ring):
        x, y = pt; c = False
        for (x1, y1), (x2, y2) in zip(ring, ring[1:] + ring[:1]):
            if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1: c = not c
        return c
    def at_sea(pt): return any(inside(pt, poly[0]) and not any(inside(pt, h) for h in poly[1:]) for poly in seas)
    def to_coast(pt):
        best = 1e18; X, Y = pt[0] * kx, pt[1] * ky
        for poly in seas:
            for ring in poly:
                for (x1, y1), (x2, y2) in zip(ring, ring[1:] + ring[:1]):
                    ax, ay, bx, by = x1 * kx, y1 * ky, x2 * kx, y2 * ky; dx, dy = bx - ax, by - ay; L = dx * dx + dy * dy
                    f = 0 if L == 0 else max(0, min(1, ((X - ax) * dx + (Y - ay) * dy) / L)); d = (X - ax - f * dx) ** 2 + (Y - ay - f * dy) ** 2
                    if d < best: best = d
        return best ** 0.5
    def samples(pts, step=1000):
        for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
            n = max(1, int(math.hypot((x2 - x1) * kx, (y2 - y1) * ky) / step))
            for i in range(n + 1): yield [x1 + (x2 - x1) * i / n, y1 + (y2 - y1) * i / n]
    centre = lambda g: [sum(q[0] for q in g) / len(g), sum(q[1] for q in g) / len(g)]
    both = ((b.get('playback') or {}).get('checks') or {}).get('sea_land')
    naval = {u['id'] for u in b.get('units', []) if u.get('branch') == 'naval'}
    for tr in b.get('tracks', []):
        st = [s for s in tr['steps'] if s.get('at')]
        for a, c in zip(st, st[1:]):
            kind = c.get('route_kind') or ('voyage' if c.get('via_basis') == 'voyage' else 'sea' if both and tr['unit'] in naval else 'land')   # a fleet's move with no route on record is by sea (30 Nov 2026: squadrons in a sea battle), where the playback asks for the check   # voyage: a fleet drawn before 30 Nov 2026, warned only
            if kind == 'crossing' or kind in ('river', 'lake') or (kind == 'land' and not both): continue   # river, lake: on the water's own line (SR-53)
            if kind == 'strait': kind = 'sea'   # a strait is sea, with the traced coast's allowance (SR-53)
            pts = [centre(a['at'])] + (c.get('via') or []) + [centre(c['at'])]
            if kind == 'voyage': pts = [a.get('berth') or centre(a['at'])] + (c.get('via') or []) + [c.get('berth') or centre(c['at'])]   # 12 Dec 2026 (SR-53 for every war): a ship that stands at a berth sails from it and to it, not from the port's own point
            # a port or a shore named by the sources is often a town's point a little inland (1 Dec 2026, Punic Wars Session 7): near each end of a
            # leg of kind sea or land, within 3 km or the end's own precision (up to 10 km), the line is not tested (the Session 5 rule the rows were made to)
            ends = [(centre(s['at']), max(3000, min(10000, (s.get('location') or {}).get('precision_m') or 0))) for s in (a, c)] if kind in ('sea', 'land') else []
            near_end = lambda q: any(math.hypot((q[0] - p[0]) * kx, (q[1] - p[1]) * ky) <= r for p, r in ends)
            for q in samples(pts):
                if near_end(q): continue
                wrong = (not at_sea(q)) if kind in ('sea', 'voyage') else at_sea(q)
                if wrong and to_coast(q) > tol:
                    (warn if kind == 'voyage' else fail).append('Sea and land: %s from %s to %s %s near %.3f, %.3f' % (tr['id'], a['id'], c['id'], 'crosses land' if kind in ('sea', 'voyage') else 'crosses open sea', q[1], q[0])); break


def naval_rules(b, fail, warn, force=False):
    """SR-53 (4 Dec 2026, R-1 of Morgan's map review; Punic Wars only, playback.naval.offshore): a naval unit is never drawn on land. Its drawn
    point at every step (the berth where the exporter set one, else the row's place) must be at sea, with no allowance for the traced coast;
    along every move it is sampled at every 1 per cent of the line the player draws (the route's waypoints, else a straight line), and a sample
    on land fails unless it lies within 3 km of either end of the move and within 1.5 km of the coast (SR-46's allowance, kept for the ends).
    A move on a route of kind river or lake is not tested (it follows the water's own line); one of kind strait keeps the 1.5 km allowance all
    along (no traced coast is finer than a strait is wide). Returns the failing items, so a session can count them."""
    P = b.get('playback') or {}
    if not (force or (P.get('naval') or {}).get('offshore')): return []
    import seamask
    polys = [p for rc in b.get('reconstructions', []) for p in seamask.sea_polys(rc.get('features', []))]
    if not polys: return []
    sea = seamask.Sea(polys, b['view']['origin'][1]); bad = []
    centre = lambda g: [sum(q[0] for q in g) / len(g), sum(q[1] for q in g) / len(g)]
    drawn = lambda s: s.get('berth') or centre(s['at'])
    naval = {u['id'] for u in b.get('units', []) if u.get('branch') == 'naval'}
    for tr in b.get('tracks', []):
        if tr['unit'] not in naval: continue
        st = [s for s in tr['steps'] if s.get('at')]
        strict = (P.get('naval') or {}).get('strict') or force
        out = fail if strict else warn       # a playback not yet swept (R-12) is warned, not failed
        for s in st:
            if s.get('route_kind') == 'land' and not s.get('berth'):   # the fleet's men marching on land: a modelling gap, not a fleet afloat on land
                warn.append('Naval on land (SR-53): %s reaches %s by land: a fleet\'s track that marches inland wants a ground track of its own' % (tr['id'], s['id'])); continue
            if not sea.at_sea(drawn(s)):
                m = 'Naval on land (SR-53): %s at %s is drawn on land near %.3f, %.3f (%.1f km from the coast)' % (tr['id'], s['id'], drawn(s)[1], drawn(s)[0], sea.to_coast(drawn(s)) / 1000)
                out.append(m); bad.append(('step', tr['id'], s['id']))
        for a, c in zip(st, st[1:]):
            kind = c.get('route_kind') or ''
            if kind in ('river', 'lake', 'land'): continue   # up a river or on a lake the route follows the water's line; a march on land is warned above
            V = c['via'] if c.get('via') and len(c['via']) > 1 else [drawn(a), drawn(c)]
            segs = list(zip(V, V[1:])); L = sum(sea.metres(p, q) for p, q in segs)
            if L < 1: continue
            ends = [V[0], V[-1]]
            for i in range(101):
                d = L * i / 100; q = V[-1]
                for p0, p1 in segs:
                    s_ = sea.metres(p0, p1)
                    if d <= s_: f = d / s_ if s_ else 0; q = [p0[0] + (p1[0] - p0[0]) * f, p0[1] + (p1[1] - p0[1]) * f]; break
                    d -= s_
                if sea.at_sea(q): continue
                tol = kind == 'strait' or any(sea.metres(q, e) <= 3000 for e in ends)
                if tol and sea.to_coast(q, within=2000) <= 1500: continue
                out.append('Naval on land (SR-53): %s moving from %s to %s crosses land near %.3f, %.3f (%d%% along)' % (tr['id'], a['id'], c['id'], q[1], q[0], i))
                bad.append(('route', tr['id'], a['id'] + '>' + c['id'])); break
    return bad


def branch_rules(b, fail):
    """SR-73 (Morgan, 24 Dec 2026, D-452; every war): a unit named dragoons is of branch dragoons, and a militia body never is. Headquarters show HQ. Whether the
    sources call a unit dragoons whose name does not say so is a person's to read (docs/standing-rules.md SR-73)."""
    for u in b.get('units', []):
        dr = 'dragoon' in (u['name'] + ' ' + (u.get('label') or '')).lower(); mi = 'militia' in (u['name'] + ' ' + (u.get('label') or '')).lower()
        if dr and u['branch'] != 'dragoons' and u['echelon'] != 'headquarters': fail.append('SR-73: %s (%s) is named dragoons and its branch is %s' % (u['id'], u['name'], u['branch']))
        if mi and not dr and u['branch'] == 'dragoons': fail.append('SR-73: %s (%s) is militia and its branch is dragoons' % (u['id'], u['name']))


def naval_rules_all(b, fail, warn, as_placed=False):
    """SR-53 for every war (12 Dec 2026, Morgan: "Naval units must either be in the ocean or a fresh body of water like a river or lake";
    "this must apply to ALL battle maps"). Every battle but the Punic Wars' (naval_rules above, playback.naval.offshore). It needs no
    setting and always fails: a ship drawn on land is wrong on any map.

    The water is what the battle's own map draws (seamask.water_of). A ship is a naval unit at every step, and on an orientation a land
    force while it waits to sail or sails (seamask.ship_steps: what the player draws with a ship mark).
    - Every step drawn as a ship: its drawn point (the berth, else the row's place) is on the water: inside a water area, or on a river's
      line (within the river's drawn width, at least 40 m). No allowance for the traced coast.
    - Every move of a ship is sampled at every 1 per cent of the line the player draws. A sample on land fails, except within 3 km of
      either end and 1.5 km of the coast (SR-46's allowance, kept for the ends), and except a land force's landing: the last stretch of its
      voyage, from the shore to its place, where the player draws its frame, not a ship.
    - The exceptions SR-53 already has: a route of kind river or lake follows the water's own line and is not tested; a naval unit all of
      whose routes are such (a river flotilla) is not tested against the sea at all. Where the map's own file traces no line for that river,
      the step is warned, not failed: the file cannot say where the river runs (as it could not for the Pasig and the Rio Grande on
      Luzon until they were traced into its file, 12 Dec 2026). A route of kind strait keeps the 1.5 km allowance all along.
    `as_placed`: test the rows' own places and recorded routes, ignoring berths (the count of what was on land before the berths).
    Returns the items found: ('step', track, row), ('route', track, 'a>b', samples on land), ('untraced', track, row)."""
    P = b.get('playback') or {}
    if (P.get('naval') or {}).get('offshore'): return []
    import seamask
    ships, nav = seamask.ship_steps(b)
    if not any(ships.values()) and not nav: return []
    W, _ = seamask.water_of(b)
    if not W:
        if any(ships.values()): warn.append('Naval (SR-53): the file draws ships but holds no water to test them against')
        return []
    centre = lambda g: [sum(q[0] for q in g) / len(g), sum(q[1] for q in g) / len(g)]
    drawn = (lambda s: centre(s['at'])) if as_placed else (lambda s: s.get('berth') or centre(s['at']))
    out = []
    for tr in b.get('tracks', []):
        if tr['id'] not in ships: continue
        on = {s['id'] for s in ships[tr['id']]}; st = [s for s in tr['steps'] if s.get('at')]; isnav = tr['id'] in nav
        flot = isnav and seamask.river_craft(tr)
        for i, s in enumerate(st):
            if s['id'] not in on: continue
            q = drawn(s)
            if W.wet(q): continue
            river = flot or s.get('route_kind') in ('river', 'lake') or (i + 1 < len(st) and st[i + 1].get('route_kind') in ('river', 'lake'))
            if river:
                warn.append('Naval (SR-53): %s at %s stands on a river or lake that this file does not trace (near %.3f, %.3f): not tested' % (tr['id'], s['id'], q[1], q[0]))
                out.append(('untraced', tr['id'], s['id'])); continue
            ln = W.to_line(q, within=20000)
            fail.append('Naval on land (SR-53): %s at %s is drawn on land near %.3f, %.3f (%.1f km from the water\'s edge%s)' % (
                tr['id'], s['id'], q[1], q[0], W.to_coast(q) / 1000, ', %.1f km from a river\'s line' % (ln[0] / 1000) if ln else ''))
            out.append(('step', tr['id'], s['id']))
        if flot: continue
        for a, c in zip(st, st[1:]):
            if not isnav and c.get('via_basis') != 'voyage': continue      # a land force's march
            kind = c.get('route_kind') or ''
            if kind in ('river', 'lake', 'land'): continue
            rec = c.get('via') if c.get('via') and len(c['via']) > 1 else None
            V = [list(p) for p in rec] if rec else [drawn(a), drawn(c)]
            segs = list(zip(V, V[1:])); L = sum(W.metres(p, q) for p, q in segs)
            if L < 1: continue
            ends = [V[0], V[-1]]; dry = []
            for i in range(101):
                d = L * i / 100; q = V[-1]
                for p0, p1 in segs:
                    s_ = W.metres(p0, p1)
                    if d <= s_: f = d / s_ if s_ else 0; q = [p0[0] + (p1[0] - p0[0]) * f, p0[1] + (p1[1] - p0[1]) * f]; break
                    d -= s_
                if W.wet(q): continue
                tol = kind == 'strait' or any(W.metres(q, e) <= 3000 for e in ends)
                if tol and W.to_coast(q, within=2000) <= 1500: continue
                dry.append((i, q))
            if dry and not isnav and c['id'] not in on:      # a land force coming ashore: from the last water to its place it is its frame
                last_wet = max([i for i in range(101) if i not in {k for k, _ in dry}] or [-1])
                dry = [(i, q) for i, q in dry if i < last_wet]
            if dry:
                i, q = dry[0]
                fail.append('Naval on land (SR-53): %s moving from %s to %s crosses land near %.3f, %.3f (%d%% along; %d of 101 points on land)' % (tr['id'], a['id'], c['id'], q[1], q[0], i, len(dry)))
                out.append(('route', tr['id'], a['id'] + '>' + c['id'], len(dry)))
    return out


SEA_POINTS = [(-78.0, 33.0), (-79.5, 32.3), (-77.3, 34.0)]   # [lon, lat]: open sea off the Carolinas (Morgan, 12 Dec 2026: "land jutting out into the Atlantic ocean that isn't real")


def sea_drawn_rules(b, fail, warn):
    """12 Dec 2026 (Fix 1 of Morgan's review of the Greene lead-up). seaboard-1776 leaves the sea off the Carolinas to sc-1775, so a base that
    drew seaboard-1776 alone drew land there. For every base of every battle: where a reconstruction on screen covers one of SEA_POINTS
    with its sheet, a reconstruction on screen must draw the sea there. On screen with a base: its own reconstruction, the one of its
    `region`, and the one it names in `coast_from` (the sea and coast only). The same is tested on the pages themselves, pixel by pixel,
    by tests/preview/check_preview.py --browser."""
    import seamask
    P = b.get('playback') or {}; rcs = {r['id']: r for r in b.get('reconstructions', [])}; bases = {x.get('id'): x for x in P.get('bases') or [] if x}
    seas = {}
    for x in bases.values():
        if not x.get('recon') or x['recon'] not in rcs: continue
        on = [x['recon']] + [bases[x['region']]['recon'] for _ in [0] if x.get('region') in bases and bases[x['region']].get('recon')] + ([x['coast_from']] if x.get('coast_from') else [])
        if x.get('coast_from') and x['coast_from'] not in rcs: fail.append('The sea (12 Dec 2026): base %s names coast_from %s, which is not a reconstruction of this file' % (x['id'], x['coast_from'])); continue
        for lon, lat in SEA_POINTS:
            inside = [r for r in on if r in rcs and rcs[r].get('sheet') and rcs[r]['sheet'][0] <= lon <= rcs[r]['sheet'][2] and rcs[r]['sheet'][1] <= lat <= rcs[r]['sheet'][3]]
            if not inside: continue
            wet = False
            for r in on:
                if r not in seas: seas[r] = seamask.Sea(seamask.sea_polys(rcs[r].get('features', [])), lat)
                if seas[r].at_sea([lon, lat]): wet = True; break
            if not wet: fail.append('The sea (12 Dec 2026): on base %s the point %.1f N %.1f W, open sea off the Carolinas, is drawn as land (maps on screen: %s)' % (x['id'], lat, -lon, ', '.join(on)))


def border_rules(b, fail, warn):
    """14 Dec 2026 (Fix 8 of Morgan's review of the Greene lead-up: "Show the borders of the colonies using dashed lines on all these maps"; Fix 8b).
    - bases[].lines_from names another reconstruction of the file that has boundary features, on a base with its own `recon`, and not
      the base's own region (whose lines are on screen already);
    - playback.borders, where set: `dash` 2 to 6 numbers above 0 and at most 50; `dot_dash` 2 to 6 numbers from 0 to 50, not all 0;
      `width` and `dot_width` 0.3 to 6 px; `opacity` 0.1 to 1; `unrun` a list of ids of boundary features of the file's reconstructions;
      no other key. True and false are not numbers here."""
    P = b.get('playback') or {}; rcs = {r['id']: r for r in b.get('reconstructions', [])}
    bounds = {f['id'] for r in rcs.values() for f in r.get('features', []) if f.get('kind') == 'boundary'}
    bases = {x.get('id'): x for x in P.get('bases') or [] if x}
    num = lambda v: isinstance(v, (int, float)) and not isinstance(v, bool)
    for x in bases.values():
        lf = x.get('lines_from')
        if not lf: continue
        if not x.get('recon'): fail.append('Borders (14 Dec 2026): base %s names lines_from but has no reconstruction of its own' % x.get('id')); continue
        if lf not in rcs or lf == x['recon']: fail.append('Borders (14 Dec 2026): base %s names lines_from %s, which is not another reconstruction of this file' % (x.get('id'), lf)); continue
        if not any(f.get('kind') == 'boundary' for f in rcs[lf].get('features', [])): fail.append('Borders (14 Dec 2026): base %s names lines_from %s, which draws no boundary' % (x.get('id'), lf))
        rg = bases.get(x.get('region')) or {}
        if rg.get('recon') == lf: fail.append('Borders (14 Dec 2026): base %s names lines_from %s, which is its own region already' % (x.get('id'), lf))
    D = P.get('borders')
    if D is None: return
    keys = {'dash', 'width', 'opacity', 'unrun', 'dot_dash', 'dot_width'}
    if not isinstance(D, dict) or set(D) - keys: fail.append('Borders (14 Dec 2026): playback.borders takes only %s (%r)' % (', '.join(sorted(keys)), D)); return
    d = D.get('dash')
    if d is not None and not (isinstance(d, list) and 2 <= len(d) <= 6 and all(num(v) and 0 < v <= 50 for v in d)): fail.append('Borders (14 Dec 2026): borders.dash must be 2 to 6 numbers above 0, at most 50 (%r)' % (d,))
    d = D.get('dot_dash')
    if d is not None and not (isinstance(d, list) and 2 <= len(d) <= 6 and all(num(v) and 0 <= v <= 50 for v in d) and any(d)): fail.append('Borders (14 Dec 2026): borders.dot_dash must be 2 to 6 numbers from 0 to 50, not all 0 (%r)' % (d,))
    for k in ('width', 'dot_width'):
        w = D.get(k)
        if w is not None and not (num(w) and 0.3 <= w <= 6): fail.append('Borders (14 Dec 2026): borders.%s must be 0.3 to 6 px (%r)' % (k, w))
    o = D.get('opacity')
    if o is not None and not (num(o) and 0.1 <= o <= 1): fail.append('Borders (14 Dec 2026): borders.opacity must be 0.1 to 1 (%r)' % (o,))
    u = D.get('unrun')
    if u is not None:
        if not (isinstance(u, list) and u and all(isinstance(v, str) for v in u)): fail.append('Borders (14 Dec 2026): borders.unrun must be a list of feature ids (%r)' % (u,))
        else:
            miss = [v for v in u if v not in bounds]
            if miss: fail.append('Borders (14 Dec 2026): borders.unrun names no boundary of this file\'s reconstructions: %s' % ', '.join(miss))


def lifecycle_rules(b, fail, warn):
    """SR-55 (4 Dec 2026, R-2 of Morgan's map review; the Punic Wars only, playback.lifecycle.on): no force leaves the map, or comes on, without
    a reason the reader is shown, and every movement is named.
    - end_state_rules: every track has an end state; `destroyed` names a clash (end.event) the force's side lost and that names one of its rows;
      `broken` is for a battle only; `merges` names a track that is on the map when the force joins it; `leaves` carries Morgan's approval
      (end.approved); `retreats` has a move on a retreat route. A bad end state always fails: it is the record, not a sweep still to do.
    - continuity_rules: on an orientation, a force that comes on after the opening day has an origin (start, continues, edge, arrives, raised).
    - coverage_rules: on an orientation, every move longer than a symbol's width at the opening view (22 px of the extent at 1100 px) is named
      by an event (its pos_ids) or a callout on the row it reaches, or opens a retreat box.
    The last two fail on a playback with lifecycle.strict (Chapter 1 once R-5 to R-11 have written their data, as naval.strict) and are
    warned elsewhere, one line a playback. Returns the counts, so a session can report them."""
    P = b.get('playback') or {}; L = P.get('lifecycle') or {}
    if not L.get('on'): return {}
    import math
    out = fail if L.get('strict') else warn; ori = P.get('style') == 'orientation'
    tracks = {t['id']: t for t in b.get('tracks', [])}; units = {u['id']: u for u in b.get('units', [])}
    code = {s['id']: s['code'] for s in b.get('sides', [])}; clashes = {}
    for c in b.get('clashes', []): clashes[c['event']] = c; clashes[c['id']] = c
    evsteps = {}
    for e in b.get('events', []):
        for sid in e.get('steps') or []: evsteps.setdefault(sid, []).append(e['id'])
    when = lambda s: bf.stamp(s) if 'T' in s else bf.stamp(s + 'T00:00')
    n = {'tracks': len(tracks), 'no_end': 0, 'bad_end': 0, 'no_origin': 0, 'unnamed_moves': 0, 'moves': 0}
    for tr in tracks.values():
        en = tr.get('end'); w = 'Lifecycle (SR-55): %s' % tr['id']
        if not en: fail.append(w + ' has no end state (Tracks end_state)'); n['no_end'] += 1; continue
        st = en.get('state'); ids = {s['id'] for s in tr['steps']}; bad = None
        if st == 'destroyed':
            c = clashes.get(en.get('event') or '')
            side = code.get(units.get(tr['unit'], {}).get('side'))
            if not c: bad = 'is destroyed but end_event %r is not a clash of this playback' % en.get('event')
            elif c.get('won_by') == side: bad = 'is destroyed at %s, which its own side won' % en['event']
        elif st == 'broken' and ori: bad = 'is broken, which is for a battle only (an orientation\'s force is destroyed, merges, retreats or leaves)'
        elif st == 'merges':
            T = tracks.get(en.get('into') or '')
            if not T: bad = 'merges into %r, which is not a track of this playback' % en.get('into')
            else:
                at = when(tr['steps'][-1]['show'][1]); t0 = when(T['steps'][0]['show'][0]); t1 = when(T['steps'][-1]['show'][1])
                if at < t0 or (at > t1 and (T.get('end') or {}).get('state') not in (None, 'stays', 'retreats')): bad = 'merges into %s, which is not on the map then' % T['id']
        elif st == 'leaves' and not en.get('approved'): bad = 'leaves the map with no approval from Morgan (Tracks end_approved)'
        elif st == 'retreats' and not any(s.get('retreat') for s in tr['steps'][1:]): bad = 'retreats, but no move of it is on a retreat route (Routes retreat)'
        if bad: fail.append(w + ' ' + bad); n['bad_end'] += 1
    if not ori: return n
    T0 = when(b['time']['start']); miss = []
    for tr in tracks.values():
        if (when(tr['steps'][0]['show'][0]) - T0).total_seconds() > 86400 and not (tr.get('origin') or {}).get('kind'): miss.append(tr['id'])   # on the map within the opening day: `start`
    n['no_origin'] = len(miss)
    if miss:
        if L.get('strict'): fail.extend('Lifecycle (SR-55): %s comes on after the opening with no origin (Tracks origin)' % i for i in miss)
        else: warn.append('Lifecycle (SR-55): %d of %d forces come on after the opening with no origin (Tracks origin): %s' % (len(miss), len(tracks), ', '.join(miss)))
    ext = b['view']['extent']; lat = (ext[1] + ext[3]) / 2
    km_px = (ext[2] - ext[0]) * 111.32 * math.cos(math.radians(lat)) / 1100; lim = 22 * km_px
    km = lambda p, q: 6371 * math.hypot(math.radians(q[0] - p[0]) * math.cos(math.radians((p[1] + q[1]) / 2)), math.radians(q[1] - p[1]))
    cen = lambda g: [sum(x[0] for x in g) / len(g), sum(x[1] for x in g) / len(g)]
    un = []
    for tr in tracks.values():
        st = [s for s in tr['steps'] if s.get('at')]
        for a, c in zip(st, st[1:]):
            if km(cen(a['at']), cen(c['at'])) < lim: continue
            n['moves'] += 1
            if c['id'] in evsteps or c.get('callout') or c.get('retreat'): continue
            un.append(c['id'])
    n['unnamed_moves'] = len(un)
    if un:
        if L.get('strict'): fail.extend('Lifecycle (SR-55): the move to %s (over %.0f km) is named by no event, callout or retreat box' % (i, lim) for i in un)
        else: warn.append('Lifecycle (SR-55): %d of %d moves over %.0f km are named by no event, callout or retreat box: %s' % (len(un), n['moves'], lim, ', '.join(un)))
    return n


def chapter_next(page):
    """The playback a page's Next opens in a chapter, or None (25 Dec 2026): a page's Next and Back stand in its chapter's file (chapters/<id>.json), not
    in its own, so the check that a page marked "battle ahead" leads on (SR-60) reads both. A Next that leads to the course, not a playback, is none."""
    d = os.path.join(ROOT, 'chapters')
    for f in sorted(os.listdir(d)) if os.path.isdir(d) else []:
        if not f.endswith('.json'): continue
        with open(os.path.join(d, f), encoding='utf-8') as fh: ch = json.load(fh)
        for p in ch.get('playbacks', []):
            for l in p.get('links', []) if p.get('page') == page else []:
                if l.get('kind') == 'next' and l.get('playback'): return l['playback']
    return None


def c2_rules(b, fail, warn):
    """C-2 of Morgan's Chapter 2 review (5 Dec 2026). SR-59: an event's box_side is honoured only where playback.boxes.side is on (the Punic Wars).
    SR-61: a track's trail_keep only where playback.trails.keep_allowed is on (the Punic Wars), its from before its until, both inside the
    playback. SR-60 (every war): a clash marked `ahead` stands on a page with a Next link; and a clash at an orientation's very end, on a page whose
    Next is a battle, that is drawn with its winner is warned (the reader would see the next page's result before it is fought). Only on an
    orientation: a battle page's clash rows (F-1, 6 Dec 2026: Mylae, Trasimene) draw nothing and exist so that a force can end as destroyed."""
    P = b.get('playback') or {}
    if any(e.get('box_side') for e in b.get('events', [])) and not (P.get('boxes') or {}).get('side'):
        fail.append('SR-59 box side: an event sets box_side, but boxes.side is off (the rule is for the Punic Wars: Morgan, 5 Dec 2026)')
    t0, t1 = bf.stamp(b['time']['start']), bf.stamp(b['time']['end'])
    for tr in b.get('tracks', []):
        kp = tr.get('trail_keep')
        if not kp: continue
        if not (P.get('trails') or {}).get('keep_allowed'): fail.append('SR-61 trail_keep: track %s keeps its line, but the rule is for the Punic Wars only (trails.keep_allowed)' % tr['id']); continue
        for k in ('from', 'until'):
            if kp.get(k) and not (t0 <= bf.stamp(kp[k]) <= t1): fail.append('SR-61 trail_keep: track %s %s %s is outside the playback' % (tr['id'], k, kp[k]))
    nxt = [l for l in b.get('links', []) if l.get('kind') == 'next']
    ev = {e['id']: e for e in b.get('events', [])}
    for c in b.get('clashes', []):
        e = ev.get(c.get('event')) or {}
        if c.get('ahead') and not nxt and not chapter_next(b.get('id')): fail.append('SR-60 battle ahead: clash %s is marked ahead, but the page has no Next' % c['id'])
        if not c.get('ahead') and P.get('style') == 'orientation' and nxt and nxt[0].get('playback') and e.get('at') and e['at'][:10] >= b['time']['end'][:10] and c.get('won_by') not in (None, 'indecisive') and c.get('kind') == 'fight':
            warn.append('SR-60 battle ahead: clash %s stands at the page\'s end, where %s begins, and shows its winner (mark it ahead?)' % (c['id'], nxt[0]['playback']))


CAM_STEPS_KM = (0.01, 0.02, 0.05, 0.1, 0.2, 0.5, 1, 1.5, 2, 5, 10, 20, 50, 100, 200, 500, 1000, 2000)


def camera_rules(b, fail, warn):
    """SR-54 (4 Dec 2026, R-3 of Morgan's map review). The camera plan (playback.camera.keyframes) is for the Punic Wars only (Morgan, 4 Dec 2026:
    the preset punic-wars sets camera.allowed); each keyframe has a moment inside the playback, a centre inside its reach, a scale_km the bar can
    read, and an ease of at least half a second; the first keyframe is at the playback's start (the page opens on it). The quiet-time speed-up
    (playback.pace.quiet, every war) has a factor above 1 and a ramp of at least a quarter second. Whether the bar reads the plan's scale on the
    page, and whether a phase shows nothing, is tests/orientation/camera_check.py (a browser)."""
    P = b.get('playback') or {}; C = P.get('camera') or {}; K = C.get('keyframes') or []
    Q = (P.get('pace') or {}).get('quiet')
    if Q:
        if not (float(Q.get('factor') or 0) > 1): fail.append('pace.quiet: factor %r is not above 1' % Q.get('factor'))
        if float(Q.get('ramp_seconds') if Q.get('ramp_seconds') is not None else 1) < 0.25: fail.append('pace.quiet: ramp_seconds under 0.25 would be a jump, not a ramp')
        if Q.get('most_seconds') is not None and float(Q['most_seconds']) <= float(Q.get('ramp_seconds') if Q.get('ramp_seconds') is not None else 1): fail.append('pace.quiet: most_seconds %r is not longer than the ramp' % Q.get('most_seconds'))   # D-103
    M = (P.get('pace') or {}).get('move')   # SR-65 (N-3, 8 Dec 2026): one movement rate on the screen
    if M:
        if not (float(M.get('land_px_second') or 0) > 0): fail.append('pace.move: land_px_second %r is not above 0' % M.get('land_px_second'))
        if M.get('ship_px_second') is not None and not (float(M['ship_px_second']) > 0): fail.append('pace.move: ship_px_second %r is not above 0' % M.get('ship_px_second'))
        if M.get('most') is not None and float(M['most']) < 1: fail.append('pace.move: most %r is under 1 (it would slow every slow move further)' % M.get('most'))
    BR = (P.get('boxes') or {}).get('read'); BL = (P.get('boxes') or {}).get('long')   # SR-66 (N-2, 9 Dec 2026): info boxes read and placed
    if BR:
        for k in ('words_second', 'floor_seconds', 'wait_seconds'):
            if BR.get(k) is not None and not (float(BR[k]) > 0): fail.append('boxes.read: %s %r is not above 0' % (k, BR.get(k)))
    if BL:
        for k in ('km', 'phases'):
            if BL.get(k) is not None and not (float(BL[k]) > 0): fail.append('boxes.long: %s %r is not above 0' % (k, BL.get(k)))
    AG = (P.get('arrows') or {}).get('grow'); GS = (P.get('trails') or {}).get('gone_seconds')   # SR-67 (N-4, 9 Dec 2026): lines grow and go
    if AG is not None and AG not in ('wait', 'speed'): fail.append('arrows.grow: %r is neither "wait" nor "speed"' % AG)
    if GS is not None and not (float(GS) > 0): fail.append('trails.gone_seconds: %r is not above 0' % GS)
    SA = (P.get('rules') or {}).get('set_aside')   # D-453 (27 Dec 2026): a symbol moved aside slides. An orientation slides by itself, and only a battle followed by the clock opened alone reads this
    if SA is not None and SA != 'slide': fail.append('rules.set_aside: %r is not "slide"' % SA)
    if SA is not None and (P.get('style') == 'orientation' or (b.get('time') or {}).get('phases')): fail.append('rules.set_aside: only a battle followed by the clock takes it (D-453)')
    NS = (P.get('rules') or {}).get('name_side')   # D-542 (31 Dec 2026): a name keeps its side of its symbol, and fades when it must change
    if NS is not None and NS != 'hold': fail.append('rules.name_side: %r is not "hold"' % NS)
    if NS is not None and P.get('style') == 'orientation': fail.append('rules.name_side: an orientation does not take it (D-542)')
    if not K: return
    if not C.get('allowed'): fail.append('SR-54 camera plan: playback.camera.keyframes is set, but the camera plan is for the Punic Wars only (Morgan, 4 Dec 2026; the preset punic-wars sets camera.allowed)'); return
    t0, t1 = bf.stamp(b['time']['start']), bf.stamp(b['time']['end']); z0 = bf.stamp(b['time']['zero'])
    w, s_, e, n = b['view']['extent']; dx, dy = (e - w) * 1.5, (n - s_) * 1.5
    prev = None
    for i, k in enumerate(K):
        at = bf.stamp(k['at']); tag = 'SR-54 camera plan, keyframe %d (%s)' % (i + 1, k.get('at_ref') or k['at'])
        if at < min(t0, z0) or at > t1: fail.append('%s: %s is outside the playback (%s to %s)' % (tag, k['at'], b['time']['start'], b['time']['end']))
        if prev is not None and at < prev: fail.append('%s: out of order' % tag)
        prev = at
        c = k.get('center') or [None, None]
        if c[0] is None or not (w - dx <= c[0] <= e + dx and s_ - dy <= c[1] <= n + dy): fail.append('%s: the centre %s is far outside the playback\'s ground' % (tag, c))
        if not any(abs(float(k.get('scale_km') or 0) - v) < 1e-9 for v in CAM_STEPS_KM): fail.append('%s: scale_km %r is not a reading of the scale bar' % (tag, k.get('scale_km')))
        if float(k.get('ease_seconds') if k.get('ease_seconds') is not None else 3) < 0.5: fail.append('%s: ease_seconds under 0.5 would be a jump' % tag)
    if bf.stamp(K[0]['at']) > max(t0, z0): warn.append('SR-54 camera plan: the first keyframe (%s) is after the start: the page opens on it all the same' % K[0].get('at_ref'))


def _rules(b, W):
    P = b.get('playback') or {}; fail = []; warn = []; day = b['time']['unit'] == 'day'
    ori = P.get('style') == 'orientation'   # an orientation (25 Nov 2026): clashes and places, no units, so the rules about units do not apply
    bases = P.get('bases') or []
    # Morgan, 28 Dec 2026: no page says that nothing has been checked by a historian
    if 'checked by a historian' in json.dumps(b): fail.append('the "checked by a historian" note is back (removed from every page, 28 Dec 2026)')
    # SR-01: 24-hour time in everything shown as the playback's own words (a source's own wording, quoted, keeps its form)
    shown = [('event %s' % e['id'], (e.get('name') or '') + ' ' + (e.get('label') or '') + ' ' + (e.get('text') or '')) for e in b['events']]
    shown += [('summary %s' % s['from'], s['title'] + ' ' + s['text']) for s in b.get('summaries', [])]
    shown += [('opening text', (b.get('opening') or {}).get('text') or '')] + [('about %d' % (i + 1), t) for i, t in enumerate(P.get('about') or [])]
    shown += [('texts.%s' % k, v) for k, v in (P.get('texts') or {}).items()]
    shown += [('clash %s' % c['id'], ' '.join(str(c.get(k) or '') for k in ('result', 'captured', 'place')) + ' ' + str((c.get('other') or {}).get('text') or '')) for c in b.get('clashes', [])]
    for where, t in shown:
        m = AMPM.search(t)
        if m: fail.append('SR-01 24-hour time: %s says "%s"' % (where, t[max(0, m.start() - 25):m.end() + 5].strip()))
    # SR-02: a battle with its own reconstructed map opens on it
    recon = [x for x in bases if x.get('recon') and not x.get('hidden')]
    if recon:
        start = P.get('start_base')
        if start and start not in [x['id'] for x in recon]: fail.append('SR-02 landing view: it has a reconstructed map (%s) but opens on %s' % (recon[0]['id'], start))
        if not start and bases and not bases[0].get('recon'): fail.append('SR-02 landing view: it has a reconstructed map (%s) but does not open on it' % recon[0]['id'])
    def covers(q, box):                               # the player's inQuad: is point q inside the four corners
        sg = 0
        for i in range(4):
            p0, p1 = box[i], box[(i + 1) % 4]; c = (p1[0] - p0[0]) * (q[1] - p0[1]) - (p1[1] - p0[1]) * (q[0] - p0[0])
            if c:
                if sg and (c > 0) != (sg > 0): return False
                sg = c
        return True
    def start_map():                                  # the player's startBase(): start_base, else a period map over the opening view, else current
        if P.get('start_base'): return next((x for x in bases if x['id'] == P['start_base']), None)
        V = b['view']; bx = (V.get('presets') or {}).get((P.get('views') or [{}])[0].get('preset')) if P.get('views') else None; bx = bx or V['extent']
        dx, dy = (bx[2] - bx[0]) * 0.04, (bx[3] - bx[1]) * 0.04
        C = [[bx[0] + dx, bx[1] + dy], [bx[2] - dx, bx[1] + dy], [bx[2] - dx, bx[3] - dy], [bx[0] + dx, bx[3] - dy]]
        maps_ = {m['id']: m for m in b['maps']}
        for x in bases:
            m = maps_.get(x.get('map'))
            if m and m.get('georeferenced') is not False and not x.get('series') and m['images'] and m['images'][0].get('corners') and all(covers(c, m['images'][0]['corners']) for c in C): return x
        return next((x for x in bases if x.get('current')), bases[0] if bases else None)
    sb = start_map()
    if sb and sb.get('hidden'): fail.append('SR-02 landing view: it opens on %s, which is kept off the Type of map menu' % sb['id'])
    # SR-03 and SR-26: the Current map is today's topographic map, and its button says "Modern"
    cur = [x for x in bases if x.get('current')]
    if not cur: fail.append('SR-03 current map: no base is the current map')
    if not (P.get('modern') or {}).get('tiles'): fail.append('SR-03 current map: no modern topographic map (modern.tiles)')
    for x in cur:
        if x.get('short') != 'Modern': fail.append('SR-26 the current-map button says "%s", not "Modern"' % x.get('short'))
    # SR-04: opens wide and eases in when play is pressed
    if P.get('opening_zoom_out') is not None and P['opening_zoom_out'] < 1: fail.append('SR-04 opening view: opening_zoom_out is %s (at least 1)' % P['opening_zoom_out'])
    if P.get('follow') and (P['follow'].get('glide_seconds') or 6) < 10: fail.append('SR-04 opening view: Follow eases in over %s s (the rule is a slow ease: 10 s or more)' % (P['follow'].get('glide_seconds') or 6))
    if not P.get('follow') and not P.get('opening_ease'): fail.append('SR-04 opening view: no Follow and no opening_ease, so nothing eases in slowly from the whole ground')
    # SR-05: longer than two days, it pauses at each day's end with a summary
    import datetime as dt
    span = bf.stamp   # BCE-safe (30 Nov 2026)
    n = (span(b['time']['end']) - span(b['time']['start'])).total_seconds() / 86400   # the days this playback covers
    sea_land_rules(b, fail, warn)   # 30 Nov 2026: fleets keep to the sea, armies to the land
    naval_rules(b, fail, warn)      # 4 Dec 2026, SR-53: no fleet drawn on land (Punic Wars: playback.naval.offshore)
    branch_rules(b, fail)   # 24 Dec 2026, SR-73: dragoons and militia, on any battle map
    naval_rules_all(b, fail, warn)  # 12 Dec 2026, SR-53 for every war: no ship drawn on land, on any battle map
    sea_drawn_rules(b, fail, warn)  # 12 Dec 2026: the sea off the Carolinas is drawn on every base
    border_rules(b, fail, warn)  # 14 Dec 2026: lines_from and a page's border style
    camera_rules(b, fail, warn)     # 4 Dec 2026, SR-54: the camera plan (Punic Wars: camera.allowed) and the quiet-time speed-up (every war)
    lifecycle_rules(b, fail, warn)  # 4 Dec 2026, SR-55: units enter and leave with a reason, every move named (Punic Wars: playback.lifecycle.on)
    c2_rules(b, fail, warn)         # 5 Dec 2026, C-2: SR-59 boxes on their side (Punic), SR-60 the battle ahead (every war), SR-61 a kept march line (Punic)
    for pid, pl in sorted(((b.get('names') or {}).get('places') or {}).items()):   # 30 Nov 2026: the place-names mode needs a name for each of its three settings
        if not pl.get('modern'): fail.append('Names: %s has no modern name (Gazetteer, modern_name): the Modern and Both settings would have nothing to show' % pid)
        if not [f for f in pl.get('forms', []) if (f[2] or 'main') in ('main', 'earlier', 'later')]: fail.append('Names: %s has no ancient form (Name forms, kind main, earlier or later): the Ancient setting would fall back to the label' % pid)
    if ori: orientation_rules(b, fail, warn); return fail, warn
    if n > 2 and P.get('day_pause') is False: fail.append('SR-05 day pauses: %.0f days and day_pause is off' % n)
    if n > 2 and not b.get('summaries'): warn.append('SR-05 day pauses: %.0f days and no summaries (the pause shows the day\'s events instead)' % n)
    # SR-06 and SR-07: arrows ahead of long moves, scaled to the battle, running a little way ahead
    A = P.get('arrows') or {}
    if A.get('on') is False: fail.append('SR-06 arrows: switched off')
    if A.get('min_km') is None: fail.append('SR-06 arrows: no limit set for this battle (the player would use 20 km)')
    if not A.get('reach_minutes'): fail.append('SR-07 arrows: no reach (reach_minutes): an arrow would run to the end of a long road')
    # SR-09: every map shown carries its credit (the player shows it, then keeps it in the i panel)
    maps = {m['id']: m for m in b['maps']}; recs = {r['id']: r for r in b.get('reconstructions', [])}
    for x in bases:
        if x.get('map') and not (maps.get(x['map']) or {}).get('credit'): fail.append('SR-09 credits: map %s has no credit' % x['map'])
        if x.get('imagery') and not x['imagery'].get('credit'): fail.append('SR-09 credits: imagery base %s has no credit' % x['id'])
        if x.get('recon') and not (recs.get(x['recon']) or {}).get('credit'): fail.append('SR-09 credits: reconstruction %s has no credit' % x['recon'])
    if not (P.get('modern') or {}).get('credit'): fail.append('SR-09 credits: the modern map has no credit')
    # SR-10: units of both sides on the map
    units = {u['id']: u for u in b['units']}
    sides = {units[t['unit']]['side'] for t in b['tracks'] if any(s.get('at') for s in t['steps'])}
    if len(sides) < 2: fail.append('SR-10 both sides: only %s has units on the map' % ', '.join(sides))
    # SR-11: symbols outside the current event stay clearly visible
    if (P.get('event_dim') if P.get('event_dim') is not None else 0.32) < 0.7: fail.append('SR-11 symbols: units outside the current event drawn at %s (the rule is 0.7)' % (P.get('event_dim') if P.get('event_dim') is not None else '0.32, the default'))
    # SR-15: one main map on the Type of map menu (the current map and the satellite view besides)
    main = [x['id'] for x in bases if not x.get('hidden') and not x.get('of') and not x.get('current') and not x.get('imagery')]
    if len(main) != 1: fail.append('SR-15 one main map: %d on the Type of map menu (%s)' % (len(main), ', '.join(main) or 'none'))
    # SR-16: the routes-taken layer
    if not (P.get('trails') or {}) or (P.get('trails') or {}).get('on') is False: fail.append('SR-16 routes taken: no routes-taken layer')
    # SR-17: events tied to the units on the map
    bare = [e['id'] for e in b['events'] if not e.get('steps')]
    if bare: warn.append('SR-17 events: %d of %d name no position rows (%s)' % (len(bare), len(b['events']), ', '.join(bare[:6]) + (' ...' if len(bare) > 6 else '')))
    # SR-21: never stated or high without a cited source
    for t in b['tracks']:
        for s in t['steps']:
            if s.get('virtual'): continue
            if (s.get('method') == 'stated' or s.get('confidence') == 'high') and not s.get('sources'):
                fail.append('SR-21 sources: row %s is %s with no source' % (s['id'], 'stated' if s.get('method') == 'stated' else 'high'))
    # SR-22: every source and map says what its rights are
    for k, s in (b.get('sources') or {}).items():
        if not s.get('rights'): warn.append('SR-22 rights: source %s has no rights recorded' % k)
    # SR-24 (labels and hover): every unit on the map has a name and a label
    for t in b['tracks']:
        u = units[t['unit']]
        if not (t.get('label') or u.get('label')) or not u.get('name'): fail.append('SR-24 labels: track %s has no %s' % (t['id'], 'label' if u.get('name') else 'name'))
    # SR-25: no "Times are estimates" note under the clock
    if P.get('time_note'): fail.append('SR-25 clock note: "%s" is shown under the clock' % P['time_note'].get('text'))
    # SR-27: the battlefields share their settings unless a reason is recorded (checked with the presets, below)
    # opposing symbols drawn on top of each other (battles followed by the clock)
    hits = E.contacts(b)
    if hits: warn.append('units of the two sides drawn within 50 m of each other: %d times (first: %s)' % (len(hits), hits[0]))
    over = [] if b["time"].get("phases") else E.pace(b)   # a phase clock has no real minutes to measure a pace by (30 Nov 2026)
    if over: warn.append('implausibly fast moves: %d (first: %s)' % (len(over), over[0]))
    return fail, warn


def orientation_rules(b, fail, warn):
    """The rules of an orientation playback (SR-28 to SR-30, 25 Nov 2026), and the shared rules that still apply to it. The rules about
    units (SR-05 day pauses, SR-06 and SR-07 arrows, SR-10 both sides' units, SR-16 routes, SR-17 events tied to units) do not: it has
    none. Morgan's choice for the pauses: one stop, at the end (no day_pause), with a summary for each year and a closing summary."""
    P = b.get('playback') or {}; bases = P.get('bases') or []
    maps = {m['id']: m for m in b['maps']}; recs = {r['id']: r for r in b.get('reconstructions', [])}
    for x in bases:   # SR-09, SR-15, SR-25 as for every battle
        if x.get('map') and not (maps.get(x['map']) or {}).get('credit'): fail.append('SR-09 credits: map %s has no credit' % x['map'])
        if x.get('imagery') and not x['imagery'].get('credit'): fail.append('SR-09 credits: imagery base %s has no credit' % x['id'])
        if x.get('recon') and not (recs.get(x['recon']) or {}).get('credit'): fail.append('SR-09 credits: reconstruction %s has no credit' % x['recon'])
    if not (P.get('modern') or {}).get('credit'): fail.append('SR-09 credits: the modern map has no credit')
    main = [x['id'] for x in bases if not x.get('hidden') and not x.get('of') and not x.get('current') and not x.get('imagery')]
    if len(main) > 1: fail.append('SR-15 one main map: %d on the Type of map menu (%s)' % (len(main), ', '.join(main)))
    if not main: warn.append('SR-15 one main map: no period or reconstructed map yet (the modern map only)')
    if P.get('time_note'): fail.append('SR-25 clock note: "%s" is shown under the clock' % P['time_note'].get('text'))
    if P.get('day_pause') not in (False, None): fail.append('SR-05 (orientation): it pauses during play (day_pause %r); Morgan chose one stop, at the end' % P.get('day_pause'))
    # SR-28: every clash is drawn by who won, from a cited source; a disputed one gives both readings
    C = b.get('clashes', [])
    if not C: warn.append('SR-28 clashes: an orientation with no clashes')
    for c in C:
        if not c.get('sources'): fail.append('SR-28 clashes: %s has no source for its result' % c['id'])
        if (c.get('method') == 'stated' or c.get('confidence') == 'high') and not c.get('sources'): fail.append('SR-21 sources: clash %s is %s with no source' % (c['id'], 'stated' if c.get('method') == 'stated' else 'high'))
        if c.get('disputed') and not (c.get('other') or {}).get('sources'): fail.append('SR-28 clashes: %s is disputed but its other reading cites no source' % c['id'])
    # SR-29: every change of control is dated and sourced
    for p in b.get('places', []):
        if not p.get('control'): warn.append('SR-29 control: %s has no record of who held it' % p['id'])
        for h in p.get('control', []):
            if not h.get('sources'): fail.append('SR-29 control: %s from %s (%s) has no source' % (p['id'], h['from'], h['held_by']))
            if (h.get('method') == 'stated' or h.get('confidence') == 'high') and not h.get('sources'): fail.append('SR-21 sources: %s from %s is %s with no source' % (p['id'], h['from'], h.get('method') or h.get('confidence')))
    # the pane's summaries: one for each year played, and one at the end
    y0, y1 = int(b['time']['start'][:4]), int(b['time']['end'][:4]); S = b.get('summaries', [])
    have = {y for x in S if x['kind'] == 'year' for y in range(int(x['from'][:4]), int(x['to'][:4]) + 1)}
    miss = [str(y) for y in range(y0, y1 + 1) if y not in have]
    if miss and not any(x['kind'] == 'leg' for x in S): warn.append('SR-28 summaries: no year summary for %s' % ', '.join(miss))
    if not any(x['kind'] == 'end' for x in S): warn.append('SR-28 summaries: no closing summary (kind end)')
    if any(x['kind'] == 'end' and not x.get('bridge') for x in S) and any(x['kind'] == 'next' for x in b.get('links', [])):
        warn.append('Storyline: the closing summary has no bridge to what comes next (Summaries, column bridge)')
    movement_rules(b, fail, warn)
    for k, s in (b.get('sources') or {}).items():   # SR-22
        if not s.get('rights'): warn.append('SR-22 rights: source %s has no rights recorded' % k)


def metres(p, q):
    """Distance in metres between two [lon, lat] points (an equirectangular approximation: good to well under 1% at these distances)."""
    import math
    k = math.cos(math.radians((p[1] + q[1]) / 2))
    return math.hypot((p[0] - q[0]) * 111320 * k, (p[1] - q[1]) * 110574)


def standing_purpose(step):
    """The operational or tactical purpose a standing force's note opens with, where a source the row cites follows it in brackets; else None"""
    m = re.match(r'Purpose: (\S.{9,}?) \((S\d+)\b[^)]*\)\.', step.get('notes') or '')
    return m.group(1) if m and m.group(2) in (step.get('sources') or []) else None


def movement_rules(b, fail, warn):
    """The connection rule (27 Nov 2026, Morgan: "each movement should connect in timing and location with the actions/events currently on
    the map"). In an orientation every force's symbol (a track) is a movement or a standing pair at a clash, and:
      - it is tied to at least one event: an event names one of its waypoints (Events pos_ids);
      - that waypoint is at the event's clash, or at the place whose change of hands the event is: no further from it than the larger of
        the two precision_m;
      - and the waypoint's dates overlap the event's (compared by the day).
    On a page in views, a force with one waypoint, which never moves, needs no event but must say why it stood there (Morgan, 25 Dec 2026: "only if
    the stationary unit is at a location for some verified operational or tactical purpose"): its note opens "Purpose: ... (S59 p. 30)", with a source
    the row cites. One that does name an event is still held to its place and dates; a force with two waypoints or more still needs its event.
    A waypoint at a place with a record of who held it, held then by the force's enemy with no event tying the two, is a warning: the
    arrival must not contradict the Control row (show Morgan; change neither quietly)."""
    steps = {s['id']: (tr, s) for tr in b.get('tracks', []) for s in tr['steps']}
    side = {u['id']: u['side'] for u in b.get('units', [])}; code = {sd['id']: sd['code'] for sd in b.get('sides', [])}
    clash = {c['event']: c for c in b.get('clashes', [])}; changed = {}
    for p in b.get('places', []):
        for h in p.get('control', []):
            if h.get('event'): changed[h['event']] = p
    centre = lambda g: [sum(q[0] for q in g) / len(g), sum(q[1] for q in g) / len(g)]
    tied = {}
    for e in b['events']:
        for sid in e.get('steps', []):
            if sid not in steps: continue
            tr, st = steps[sid]; tied.setdefault(tr['id'], []).append(e['id'])
            target = clash.get(e['id']) or changed.get(e['id'])
            if not target: fail.append('Connection rule: event %s names %s\'s waypoint %s but has no clash or change of hands on the map' % (e['id'], tr['id'], sid)); continue
            if not st.get('at'): fail.append('Connection rule: %s waypoint %s (event %s) has no place' % (tr['id'], sid, e['id'])); continue
            d = metres(centre(st['at']), target['at']); lim = max((st.get('location') or {}).get('precision_m') or 0, (target.get('location') or {}).get('precision_m') or 0)
            if d > lim: fail.append('Connection rule: %s waypoint %s is %.1f km from %s (event %s), more than the precision of either (%.1f km)' % (tr['id'], sid, d / 1000, target['id'], e['id'], lim / 1000))
            a, z = st['show'][0][:10], st['show'][1][:10]; ea, ez = e['start'][:10], e['end'][:10]
            if z < ea or a > ez: fail.append('Connection rule: %s waypoint %s (%s to %s) is not on the dates of event %s (%s to %s)' % (tr['id'], sid, a, z, e['id'], ea, ez))
    for tr in b.get('tracks', []):
        # a track that only repeats rows of another track of the same unit (a symbol of its own on one view, Fix 12: Greene's army symbol on View 4)
        # holds no waypoint of its own; the track it repeats carries the tie
        twin = [o for o in b.get('tracks', []) if o['id'] != tr['id'] and o['unit'] == tr['unit'] and o['id'] in tied
                and tr['steps'] and {s['id'] for s in tr['steps']} <= {s['id'] for s in o['steps']}]
        # a page in views (25 Dec 2026): a force that never moves is a picture of who stood where; its purpose there, not an event, earns it its place
        stands = bool(b.get('views')) and len(tr['steps']) == 1 and tr['steps'][0].get('at')
        if tr['id'] not in tied and not twin and stands and not standing_purpose(tr['steps'][0]):
            fail.append('Standing force: %s (%s) has no event and does not say why it stood there: its note must open "Purpose: ... (S59 p. 30)", with a source the row cites' % (tr['id'], tr.get('label') or tr['unit']))
        if tr['id'] not in tied and not twin and not stands: fail.append('Connection rule: %s (%s) is tied to no event on the map (Events pos_ids)' % (tr['id'], tr.get('label') or tr['unit']))
        me = code.get(side.get(tr['unit']))
        for st in tr['steps']:
            if not st.get('at') or st['id'] in {s for e in b['events'] for s in e.get('steps', [])}: continue
            for p in b.get('places', []):
                lim = max((st.get('location') or {}).get('precision_m') or 0, (p.get('location') or {}).get('precision_m') or 0)
                if metres(centre(st['at']), p['at']) > lim: continue
                held = [h for h in p.get('control', []) if bf.shift(h.get('from') or '') <= bf.shift(st['show'][0][:10])]
                if held and held[-1]['held_by'] not in (me, 'contested'):
                    warn.append('Connection rule (control): %s waypoint %s is at %s on %s, which the record has held by %s then; check it against the Control row' % (tr['id'], st['id'], p['name'], st['show'][0][:10], held[-1]['held_by']))


ROUTE_METHODS = ('road', 'relief', 'coast', 'open-sea', 'straight', 'source', 'keep')


def route_ground_rules(W):
    """SR-56 (proposed; R-4 of Morgan's map review, 4 Dec 2026; the Punic Wars): routes follow the ground, and a straight line needs a recorded
    reason. Over the Routes rows of kind land or sea: a row of any war whose `route_method` is set (written by pipeline/route_infer.py or
    pipeline/route_infer_period.py, or by hand after R-4) fails if the method is not one the rule knows, or if it gives no `route_basis` (the reason, which for a line of two
    points says why it is straight); a row of the Punic Wars with no `route_method` (drawn before R-4) is warned, counted by campaign, if it has two points or
    fewer. Returns (failures, warnings)."""
    fail, warn, legacy = [], [], {}
    for r in W.get('Routes', []):
        if str(r.get('kind') or '') not in ('land', 'sea'): continue
        pts = [q for q in str(r.get('waypoints (lat, lon; ...)') or '').split(';') if q.strip()]
        m = str(r.get('route_method') or '').strip(); why = str(r.get('route_basis') or '').strip()
        if not m and not str(r.get('campaign_id') or '').startswith('PUN'): continue      # a row with a method is checked in every war (Fix 15, 15 Dec 2026); the legacy warning is the Punic Wars'
        if m:
            if m not in ROUTE_METHODS: fail.append('Routes %s: route_method %r is not one of %s' % (r['route_id'], m, ', '.join(ROUTE_METHODS)))
            elif not why: fail.append('Routes %s: route_method %s but no route_basis%s' % (r['route_id'], m, ' (a straight line needs its reason)' if len(pts) <= 2 else ''))
        elif len(pts) <= 2 and not r.get('battle_id'):
            legacy.setdefault(r.get('campaign_id'), []).append(r['route_id'])
    for c, ids in sorted(legacy.items()):
        warn.append('Routes of %s: %d straight route(s) drawn before R-4 with no recorded reason (run pipeline/route_infer.py): %s%s' % (c, len(ids), ', '.join(ids[:4]), ', ...' if len(ids) > 4 else ''))
    return fail, warn


def main(argv):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0]); ap.add_argument('--against'); ap.add_argument('--expect', default=None)
    a = ap.parse_args(argv)
    W = E.load(); R = rebuild(W); failed = 0
    print('(1) Rebuild from the CSV files')
    for name, (text, b) in R.items():
        path = os.path.join(ROOT, 'playbacks', name, 'battle.json')
        have = open(path, encoding='utf-8').read() if os.path.exists(path) else None
        if have != text:
            failed += 1; print('  %s: FAIL, the battle file in the repo is not what the CSV files give (run tools/export_battles.py)' % name)
            if have: print('\n'.join(changes(json.loads(have), b)))
        elif not page_current(name): failed += 1; print('  %s: FAIL, the page is out of date (run tools/build.py)' % name)
        else: print('  %s: battle file and page current' % name)
    if E.data_io.report(lambda line: print('  ' + line)): failed += 1   # the CSV files against their schema (D-124)
    if a.against:
        print('\n(2) Changes since %s' % a.against); expect = set((a.expect or '').split(',')) - {''}
        for name, (text, b) in R.items():
            old = git_file(a.against, 'playbacks/%s/battle.json' % name)
            if old is None: print('  %s: new' % name); continue
            lines = changes(json.loads(old), b)
            if not lines: print('  %s: unchanged' % name); continue
            bad = a.expect is not None and name not in expect
            if bad: failed += 1
            print('  %s: %s%d change(s)' % (name, 'FAIL, not expected to change: ' if bad else '', len(lines))); print('\n'.join(lines))
    print('\n(3) Presets and the rows that differ from them')
    for name in R:
        names, diff, same = overrides(W, name)
        print('  %s: based on %s' % (name, ', '.join(names)))
        for s, v, pv, why in diff: print('    %s = %s (preset: %s): %s' % (s, show(v), show(pv), why or 'NO REASON RECORDED'))
        if not diff: print('    no differences')
        if same: print('    repeat a preset and can go: %s' % ', '.join(same))
    print('\n(4) Rules')
    for name, (text, b) in R.items():
        fail, warn = rules(b, W)
        if name in build_retired(): fail = [f for f in fail if not (f.startswith('SR-60 battle ahead') and f.endswith('has no Next'))]   # a retired page leads on to nothing (20 Dec 2026, SC-20); its last clash keeps its row
        failed += len(fail)
        print('  %s: %s' % (name, 'all checked rules kept' if not fail else '%d rule(s) broken' % len(fail)))
        for f in fail: print('    FAIL ' + f)
        for w in warn: print('    warn ' + w)
    print('\n(5) The names index (Gazetteer and Name forms, whole)')
    nfail, nwarn = E.names_index_rules(W); failed += len(nfail)
    print('  %d places: %s' % (len(W.get('Gazetteer', [])), 'all checked rules kept' if not nfail else '%d rule(s) broken' % len(nfail)))
    for f in nfail: print('    FAIL ' + f)
    for w in nwarn: print('    warn ' + w)
    print('\n(6) Routes that follow the ground (SR-56 proposed, R-4: the Punic Wars)')
    rfail, rwarn = route_ground_rules(W); failed += len(rfail)
    print('  %s' % ('all checked rules kept' if not rfail else '%d rule(s) broken' % len(rfail)))
    for f in rfail: print('    FAIL ' + f)
    for w in rwarn: print('    warn ' + w)
    print('\n%s' % ('Nothing failed.' if not failed else '%d failure(s).' % failed))
    return 1 if failed else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
