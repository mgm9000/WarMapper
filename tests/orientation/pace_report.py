"""Pace across the Punic Wars playbacks (8 Dec 2026, N-3 of claude/punic-wars-map-review-round2-prompts.md; Morgan: "Long inactivity is
accelerated. Unit movement rate at a given playback speed is the same across all events.").

Plays each page at 1440 by 900, as a reader sees it, and keeps every frame the page draws: the clock, the scale of the map, and where each
symbol's place is on the ground (the symbol without its step aside on a ring, turned back into longitude and latitude, so a pan of the
camera is not counted as a march). Four times a second it also notes whether a box or a stop's bubbles are up. Then, per page:

  - the playback's length in seconds;
  - the longest quiet stretch: no symbol moving on the ground, none coming on or going, no box and no stop (its seconds, clock and dates);
  - how fast the clock runs in each leg (an orientation's legs, a battle's phases, or a year where a page has no legs): days a second
    (minutes a second on a battle's clock), as the leg's whole span over its seconds of play, and the median while something moves;
  - how fast a body crosses the ground: km of ground a second of play and screen pixels a second (the same km at the frame's own scale),
    for land bodies and for ships (a naval unit, or a land force while its place is at sea), as the median and the 90th centile over the
    samples in which it moves.

  python3 tests/orientation/pace_report.py --record DIR [pages]    play and keep the frames (DIR/<page>.json); every Punic page if none named
  python3 tests/orientation/pace_report.py --report DIR [--md OUT] the table, from frames already kept
  python3 tests/orientation/pace_report.py --compare BEFORE AFTER  the two tables side by side

A full run of the twenty pages takes about an hour. Needs playwright and a Chrome or Chromium.
"""
import argparse, glob, json, math, os, statistics, sys, time
import os, sys; sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); import fonts_ready  # noqa: E402,F401  every page opened here waits for its fonts
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'pipeline'))
from check_page import serve, NET

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PUNIC = ['pw1-sicily', 'mylae', 'pw1-fleets', 'ecnomus', 'pw1-africa', 'pw1-lilybaeum', 'aegates',
         'pw2-hannibal-march', 'trebia', 'trasimene', 'pw2-spain-217', 'pw2-italy-217-216', 'cannae', 'pw2-spain-and-italy', 'metaurus',
         'pw2-the-long-war', 'pw2-africa', 'zama', 'pw3-war-declared', 'carthage-siege']

PROBE = '''window.__F=[];window.__wmProbe=function(f){var w=window.__wm;if(!w||!w.mv||!w.mv.map)return;var m=w.mv.map;
  window.__F.push({w:performance.now(),t:f.t,mpp:w.mv.mPerPx(),u:f.units.map(function(u){var ll=m.unproject([u.cx,u.cy]);return [u.id,Math.round(ll.lng*1e5)/1e5,Math.round(ll.lat*1e5)/1e5,Math.round(u.op*100)/100,u.kind]})})}'''
SAMPLE = '''(()=>{var w=window.__wm,o=w.orientation,q=w.quiet?w.quiet():{};var F=window.__F;window.__F=[];
  return {w:performance.now(),frames:F,playing:document.documentElement.classList.contains('wm-playing'),boxes:w.boxes?w.boxes().length:0,
    stop:o?o.stop():null,halted:o?o.halted():false,qmul:q.mul||1,qwhy:q.why||'',link:w.link(),summary:w.summary?!!w.summary:false}})()'''


def launch(pw):
    proxy = os.environ.get('HTTPS_PROXY') or os.environ.get('https_proxy')
    exe = next((p for p in ('/usr/bin/google-chrome', '/usr/bin/chromium', '/usr/bin/chromium-browser') if os.path.exists(p)), None)
    args = ['--use-gl=swiftshader', '--enable-unsafe-swiftshader', '--enable-webgl', '--ignore-gpu-blocklist'] + (['--proxy-server=' + proxy, '--proxy-bypass-list=127.0.0.1;localhost'] if proxy else [])
    return pw.chromium.launch(executable_path=exe, args=args) if exe else pw.chromium.launch(args=args)


def legs_of(b):
    """The stretches to time the clock over: an orientation's legs, else a battle's phases, else each year (as ISO or phase strings)."""
    legs = [(s.get('title') or 'leg %d' % (i + 1), s['from'], s['to'], 'leg') for i, s in enumerate(x for x in b.get('summaries', []) if x.get('kind') == 'leg')]
    if legs: return legs
    ph = b['time'].get('phases') or []
    if ph: return [('phase %d' % (p.get('n') or i + 1), p['from'], p['to'], 'phase') for i, p in enumerate(ph)]
    y0, y1 = int(b['time']['start'][:5]), int(b['time']['end'][:5])
    return [('%d BCE' % (1 - y), '%05d-01-01' % y if y >= 0 else '-%04d-01-01' % -y, '%05d-12-31' % y if y >= 0 else '-%04d-12-31' % -y, 'year') for y in range(y0, y1 + 1)]


def record_page(br, root, pb, limit):
    b = json.load(open(os.path.join(ROOT, 'playbacks', pb, 'battle.json'), encoding='utf-8')); errs = []
    pg = br.new_page(viewport={'width': 1440, 'height': 900})
    pg.on('pageerror', lambda e: errs.append('page error %s' % e))
    pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' and not NET.search(m.text) else None)
    pg.add_init_script(PROBE)
    pg.goto(root + 'playbacks/%s/index.html' % pb); pg.wait_for_function('window.__wm&&window.__wm.mv', timeout=90000); pg.wait_for_timeout(5000)
    legs = legs_of(b)
    tl = pg.evaluate('(L)=>L.map(function(g){var B=window.__wm.battle;return [g[0],B.time(g[1]),B.time(g[2])+(g[3]==="phase"?0:0.995),g[3]]})', legs)
    pg.evaluate('()=>{window.__F=[]}')
    pg.click('#play'); t0 = time.time(); samples = []; frames = []; idle = 0
    while time.time() - t0 < limit:
        pg.wait_for_timeout(250)
        s = pg.evaluate(SAMPLE); frames += s.pop('frames'); samples.append(s)
        idle = idle + 1 if not s['playing'] else 0
        if idle >= 12: break   # three seconds stopped: the end (or a stop waiting for a click, which a Punic page does not have)
    took = time.time() - t0; pg.close()
    return {'page': pb, 'legs': tl, 'samples': samples, 'frames': frames, 'took': took, 'errors': errs}


def seas(b):
    import seamask
    fs = [f for r in b.get('reconstructions', []) for f in (r.get('features') or [])]
    polys = seamask.sea_polys(fs)
    if not polys: return None
    ext = b['view']['extent']; return seamask.Sea(polys, (ext[1] + ext[3]) / 2)


def km(a, b):
    k = math.cos(math.radians((a[1] + b[1]) / 2))
    return math.hypot((a[0] - b[0]) * 111.32 * k, (a[1] - b[1]) * 110.57)


def pct(v, p):
    if not v: return None
    v = sorted(v); return v[min(len(v) - 1, int(p * len(v)))]


def analyse(data):
    pb = data['page']; b = json.load(open(os.path.join(ROOT, 'playbacks', pb, 'battle.json'), encoding='utf-8'))
    naval = {u['id'] for u in b['units'] if u.get('branch') == 'naval' or u.get('echelon') in ('fleet', 'squadron')}
    tr_naval = {t['id'] for t in b['tracks'] if t['unit'] in naval}
    sea = seas(b); minute = b['time'].get('unit') != 'day'
    F = [f for f in data['frames'] if f['u'] is not None]
    S = data['samples']
    if not F: return {'page': pb, 'took': data['took'], 'empty': True}
    # the page's own time: its clock moves at most 0.1 s a frame (core.js WM.clock), so where headless Chrome draws fewer than 10 frames a
    # second the clock runs slow. Every duration below is counted as the page counts it (what a reader at 60 frames a second sees): each
    # frame's step at most 100 ms. Stops held by the wall clock are slightly undercounted on a slow page.
    import bisect
    cw = [F[0]['w']]; ct = [0.0]
    for x, y in zip(F, F[1:]): cw.append(y['w']); ct.append(ct[-1] + min(100.0, y['w'] - x['w']))
    def PT(w):
        i = bisect.bisect_left(cw, w)
        if i <= 0: return ct[0] - (cw[0] - w)
        if i >= len(cw): return ct[-1] + min(100.0, w - cw[-1])
        a, b = cw[i - 1], cw[i]; return ct[i - 1] + (ct[i] - ct[i - 1]) * (w - a) / max(1e-9, b - a)
    for f in F: f['w'] = PT(f['w'])
    for x in S: x['w'] = PT(x['w'])
    w0 = F[0]['w']
    # speeds: each symbol between two frames, over windows of at least 0.3 s, so headless Chrome's uneven frames do not make noise
    land_km, land_px, ship_km, ship_px = [], [], [], []; moving_at = []; fast = {}   # fast: the fastest body's px a second, per tenth of a second of play
    last = {}
    for f in F:
        for uid, lng, lat, op, kind in f['u']:
            p = last.get(uid)
            if p is None or f['w'] - p[0] > 1500: last[uid] = (f['w'], lng, lat, f['t']); continue
            dt = (f['w'] - p[0]) / 1000
            if dt < 0.3: continue
            d = km((p[1], p[2]), (lng, lat)); last[uid] = (f['w'], lng, lat, f['t'])
            if d / dt < 0.02 * f['mpp'] / 1000 * 60: continue   # under about 1 px a second at this scale: standing (a ring's settling, rounding)
            v = d / dt; px = v * 1000 / f['mpp']
            moving_at.append(f['w'])
            at_sea = uid in tr_naval or (sea is not None and sea.at_sea([lng, lat]))
            (ship_km if at_sea else land_km).append(v); (ship_px if at_sea else land_px).append(px)
            b_ = int(f['w'] / 100); k_ = 'S' if at_sea else 'L'; fast[(k_, b_)] = max(fast.get((k_, b_), 0), px)
    # activity per sample: something moving on the ground, a symbol coming on or going (or changing strength), a box, a stop
    moving_at.sort(); import bisect
    def moved(a, c): i = bisect.bisect_left(moving_at, a); return i < len(moving_at) and moving_at[i] <= c
    fw = [f['w'] for f in F]
    def ids_near(w):
        i = min(len(F) - 1, bisect.bisect_left(fw, w)); return {(u[0], round(u[3], 1)) for u in F[i]['u']}, F[i]['t']
    act = []; prev = None
    for s in S:
        ids, tt = ids_near(s['w'])
        busy = s['boxes'] > 0 or s['stop'] or s['halted'] or s['summary'] or moved(s['w'] - 400, s['w'] + 100) or (prev is not None and ids != prev)
        act.append((s['w'], bool(busy), tt, s['playing'])); prev = ids
    # the longest quiet run while the clock plays
    best = (0, None, None); run = None; runs = []   # every quiet run of 3 s or more, as well as the longest
    for w, busy, tt, pl in act + [(act[-1][0] + 1, True, act[-1][2], True)]:
        if not busy and pl:
            if run is None: run = (w, tt)
        else:
            if run is not None and w - run[0] > best[0]: best = (w - run[0], run, (w, tt))
            if run is not None and w - run[0] >= 3000: runs.append((round((w - run[0]) / 1000, 1), date_of(b, run[1]), date_of(b, tt)))
            run = None
    T = lambda v: date_of(b, v)
    quiet = {'seconds': round(best[0] / 1000, 1), 'at': round((best[1][0] - w0) / 1000, 1) if best[1] else None,
             'from': T(best[1][1]) if best[1] else None, 'to': T(best[2][1]) if best[2] else None, 'runs': runs}
    # the clock in each leg: its span over its seconds of play; and the median rate while something moves in it
    legs = []
    for name, a, c, kind in data['legs']:
        fr = [f for f in F if a - 1e-6 <= f['t'] <= c + 1e-6]
        if len(fr) < 2: legs.append({'leg': name, 'kind': kind, 'seconds': 0}); continue
        secs = (fr[-1]['w'] - fr[0]['w']) / 1000; span = fr[-1]['t'] - fr[0]['t']
        rates = []
        for x, y in zip(fr, fr[1:]):
            dt = (y['w'] - x['w']) / 1000
            if 0.05 < dt < 1 and y['t'] > x['t'] and moved(x['w'] - 200, y['w'] + 200): rates.append((y['t'] - x['t']) / dt)
        legs.append({'leg': name, 'kind': kind, 'seconds': round(secs, 1), 'per_second': span / secs if secs else None, 'moving_per_second': pct(rates, 0.5),
                     'unit': 'min' if minute else 'days'})
    fl = [v for (k_, _), v in fast.items() if k_ == 'L']; fs = [v for (k_, _), v in fast.items() if k_ == 'S']
    return {'fast_land': pct(fl, 0.5), 'fast_land90': pct(fl, 0.9), 'fast_ship': pct(fs, 0.5), 'fast_ship90': pct(fs, 0.9),
            'page': pb, 'style': b['playback'].get('style'), 'took': round(data['took'], 1), 'length': round((F[-1]['w'] - w0) / 1000, 1), 'quiet': quiet, 'legs': legs,
            'land_km': pct(land_km, 0.5), 'land_km90': pct(land_km, 0.9), 'land_px': pct(land_px, 0.5), 'land_px90': pct(land_px, 0.9), 'land_n': len(land_km),
            'ship_km': pct(ship_km, 0.5), 'ship_km90': pct(ship_km, 0.9), 'ship_px': pct(ship_px, 0.5), 'ship_px90': pct(ship_px, 0.9), 'ship_n': len(ship_km),
            'errors': data.get('errors', [])}


def date_of(b, v):
    """A clock value as the page would name it: a date on a day clock, a phase and minutes on a phase clock."""
    if v is None: return None
    ph = b['time'].get('phases')
    if ph:
        n = int(v // 60); return 'phase %d +%02d min' % (n + 1, int(v % 60))
    import datetime
    z = b['time']['zero']; y = int(z[:5]) if z.startswith('-') else int(z[:4]); md = z[-5:]
    d0 = datetime.date(2000 if y < 1 else y, int(md[:2]), int(md[3:]))   # a counting device only (BCE dates are never converted): month and day from the zero
    d = d0 + datetime.timedelta(days=int(v)); yy = y + (d.year - d0.year)
    return '%d %s %s' % (d.day, d.strftime('%b'), ('%d BCE' % (1 - yy)) if yy < 1 else str(yy))


def fmt(x, n=1):
    return '-' if x is None else ('%.*f' % (n, x))


def table(rows):
    out = ['| Page | Length (s) | Longest quiet stretch | Clock per leg (span / seconds; median while moving) | Land body: km/s, px/s (median; 90th) | Ship: km/s, px/s (median; 90th) | Fastest body, px/s: land; ship (median, 90th) |',
           '|---|---|---|---|---|---|---|']
    for r in rows:
        if r.get('empty'): out.append('| %s | %s | (nothing drawn) | | | | |' % (r['page'], fmt(r['took']))); continue
        q = r['quiet']; qs = '%s s at %s s (%s to %s)' % (fmt(q['seconds']), fmt(q['at'], 0), q['from'], q['to']) if q['seconds'] else 'none'
        lg = '; '.join('%s: %s, %s %s/s' % (l['leg'], fmt(l.get('per_second'), 2 if (l.get('per_second') or 0) < 10 else 0), fmt(l.get('moving_per_second'), 2 if (l.get('moving_per_second') or 0) < 10 else 0), l.get('unit', ''))
                       for l in r['legs'] if l.get('seconds'))
        land = '%s, %s (%s, %s)' % (fmt(r['land_km'], 2), fmt(r['land_px'], 0), fmt(r['land_km90'], 2), fmt(r['land_px90'], 0)) if r['land_n'] else '-'
        ship = '%s, %s (%s, %s)' % (fmt(r['ship_km'], 2), fmt(r['ship_px'], 0), fmt(r['ship_km90'], 2), fmt(r['ship_px90'], 0)) if r['ship_n'] else '-'
        fb = '%s, %s; %s, %s' % (fmt(r.get('fast_land'), 0), fmt(r.get('fast_land90'), 0), fmt(r.get('fast_ship'), 0), fmt(r.get('fast_ship90'), 0))
        out.append('| %s | %s | %s | %s | %s | %s | %s |' % (r['page'], fmt(r['length'], 0), qs, lg, land, ship, fb))
    return '\n'.join(out)


def main(argv):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('pages', nargs='*'); ap.add_argument('--record'); ap.add_argument('--report'); ap.add_argument('--md'); ap.add_argument('--json')
    ap.add_argument('--limit', type=float, default=900)
    a = ap.parse_args(argv)
    if a.record:
        os.makedirs(a.record, exist_ok=True)
        from playwright.sync_api import sync_playwright
        root = serve()
        with sync_playwright() as pw:
            br = launch(pw)
            for pb in (a.pages or PUNIC):
                d = record_page(br, root, pb, a.limit); json.dump(d, open(os.path.join(a.record, pb + '.json'), 'w'))
                print('%-22s %5.0f s, %d frames%s' % (pb, d['took'], len(d['frames']), (', errors: ' + '; '.join(d['errors'][:3])) if d['errors'] else ''), flush=True)
            br.close()
    if a.report:
        rows = []
        for pb in (a.pages or PUNIC):
            p = os.path.join(a.report, pb + '.json')
            if os.path.exists(p): rows.append(analyse(json.load(open(p))))
        t = table(rows); print(t)
        if a.md: open(a.md, 'w').write(t + '\n')
        if a.json: json.dump(rows, open(a.json, 'w'), indent=1)
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
