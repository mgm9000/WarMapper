"""Play an orientation in a browser and time what a viewer sees: how long each force is on the map, how long at full strength, and how fast
its symbol crosses the screen. Written 30 Nov 2026 after three rounds of "too quick", "jerky" and "flashing": before changing the pace
again, measure it.

  python3 tests/orientation/pace_check.py                                  the Carolinas campaign from 17 Jan 1781 (greene-carolina-campaign)
  python3 tests/orientation/pace_check.py --from 1781-01-17 --to 1781-03-15  a stretch of it
  python3 tests/orientation/pace_check.py --json out.json                  keep every frame (wall time, clock, each force's place and strength)

For each force it prints: seconds on the map; seconds at full strength (opacity 0.75 or more); how far its symbol travelled on the screen
and its fastest speed (px a second, over a third of a second); the same for the place it stands for (the symbol without its step aside on
a ring); and how often its name changed sides. It fails (exit 1) if a force that is on the map is at full strength for less than
--least-seconds (2), or if a force's place moves faster than the playback's own pace (orientation.march_km_second, or voyage_km_second for
a force with a route by sea; since 30 Nov 2026 march_px_second, as the page turns it into km at its own view) by more than a fifth. A playback with no pace set is only reported.

The speeds are for a 1440 x 900 window on the view in --view (South Carolina and its coast); the pace itself is set in km of ground a
second, so it is the same share of the screen at every size. Headless Chrome draws about 10 frames a second, so speeds between two frames
are noisy: that is why they are averaged over a third of a second. Needs playwright and a Chrome or Chromium.

A page in views (the lead-up) has no Play button and sets its own pace, so this check does not measure it; tests/pages/table_views.py does. The
default page was South Carolina's orientation until it was retired on 20 Dec 2026, then the lead-up, which this check could not play.
"""
import argparse, collections, functools, http.server, json, math, os, sys, threading, time
import os, sys; sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); import fonts_ready  # noqa: E402,F401  every page opened here waits for its fonts

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from check_page import graphics_lost


def serve():
    class Quiet(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a): pass
    srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Quiet, directory=ROOT))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return 'http://127.0.0.1:%d/' % srv.server_address[1]


def record(pb, start, end, view, limit):
    from playwright.sync_api import sync_playwright
    url = '%splaybacks/%s/#at=%s&view=%s' % (serve(), pb, start, view)
    with sync_playwright() as pw:
        exe = next((p for p in ('/usr/bin/google-chrome', '/usr/bin/chromium', '/usr/bin/chromium-browser') if os.path.exists(p)), None)
        args = ['--use-gl=swiftshader', '--enable-unsafe-swiftshader', '--enable-webgl', '--ignore-gpu-blocklist']
        br = pw.chromium.launch(executable_path=exe, args=args) if exe else pw.chromium.launch(args=args)
        pg = br.new_page(viewport={'width': 1440, 'height': 900}); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.goto(url); pg.wait_for_function('window.__wm&&window.__wm.orientation&&window.__wm.mv.map.loaded()', timeout=90000); pg.wait_for_timeout(3000)
        end_t = pg.evaluate('(d)=>window.__wm.battle.time(d)', end)
        info = pg.evaluate('''()=>{var w=window.__wm,p=w.mv.map.project.bind(w.mv.map),c=w.mv.map.getCenter(),a=p([c.lng,c.lat]),b=p([c.lng+0.1,c.lat]),pc=w.orientation.pace?w.orientation.pace():null;
          return {px_km:Math.hypot(b.x-a.x,b.y-a.y)/(0.1*111.32*Math.cos(c.lat*Math.PI/180)),pace:pc}}''')
        pg.evaluate('''()=>{window.__F=[];window.__wmProbe=function(f){f.w=performance.now();window.__F.push(f)}}''')
        pg.click('#play'); t0 = time.time()
        while True:
            pg.wait_for_timeout(1500)
            r = pg.evaluate('()=>{var F=window.__F;return [F.length?F[F.length-1].t:0,document.documentElement.classList.contains("wm-playing")]}')
            if r[0] >= end_t or not r[1] or time.time() - t0 > limit: break
        frames = pg.evaluate('()=>window.__F'); br.close()
    return frames, info, errs


def speeds(rows, ix, iy, win=0.33):
    """Distance travelled, and the fastest and the 90th-centile speed over a sliding window of `win` seconds."""
    seg = [math.hypot(b[ix] - a[ix], b[iy] - a[iy]) if b[0] - a[0] < 0.5 else 0 for a, b in zip(rows, rows[1:])]
    out = []; j = 0
    for i in range(len(rows)):
        while rows[i][0] - rows[j][0] > win: j += 1
        if i > j and rows[i][0] - rows[j][0] > win * 0.6: out.append(sum(seg[j:i]) / (rows[i][0] - rows[j][0]))
    out.sort()
    return sum(seg), (out[-1] if out else 0), (out[int(len(out) * 0.9)] if out else 0)


def main(argv):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('playback', nargs='?', default='greene-carolina-campaign'); ap.add_argument('--from', dest='start', default='1781-01-17'); ap.add_argument('--to', dest='end', default=None)
    ap.add_argument('--view', default='-80.95,33.70633,6.85'); ap.add_argument('--json', default=None); ap.add_argument('--least-seconds', type=float, default=2.0)
    ap.add_argument('--limit', type=float, default=1500, help='stop after this many seconds whatever the clock says')
    a = ap.parse_args(argv)
    battle = json.load(open(os.path.join(ROOT, 'playbacks', a.playback, 'battle.json'))); ori = battle['playback'].get('orientation', {})
    end = a.end or battle['time']['end']; march = ori.get('march_km_second'); voyage = ori.get('voyage_km_second') or (march * 2 if march else None)
    by_sea = {t['id'] for t in battle['tracks'] if any(s.get('via_basis') == 'voyage' for s in t['steps'])}
    frames, info, errs = record(a.playback, a.start, end, a.view, a.limit)
    if graphics_lost(errs):   # as the long runs do (check_page.py); since 28 Dec 2026 here too: it failed this check on seven runs in four days
        print('the machine\'s graphics gave out (%s): played once more' % errs[0].strip(), flush=True); frames, info, errs = record(a.playback, a.start, end, a.view, a.limit)
    if a.json: json.dump({'frames': frames, 'info': info}, open(a.json, 'w'))
    if ori.get('march_px_second') and (info.get('pace') or {}).get('march'):   # since 30 Nov 2026 the pace is set on the screen: the page says what it came to in km
        march, voyage = info['pace']['march'], info['pace']['voyage']
    if not frames: print('FAIL nothing was drawn'); return 1
    w0 = frames[0]['w']; by = collections.defaultdict(list)
    for f in frames:
        for u in f['units']: by[u['id']].append(((f['w'] - w0) / 1000, u['x'], u['y'], u['cx'], u['cy'], u['op'], u['lab']))
    wall = (frames[-1]['w'] - w0) / 1000; k = info['px_km']; bad = []
    print('%s, %s to %s: %.0f s of play, %d frames (%.0f a second); %.2f px to the km' % (a.playback, a.start, end, wall, len(frames), len(frames) / wall, k))
    if march: print('pace set: %g km a second on land (%.0f px a second here), %g by sea (%.0f px)' % (march, march * k, voyage, voyage * k))
    print('%-18s %6s %6s | %7s %6s %5s | %7s %6s %5s | %s' % ('force', 'on s', 'full s', 'symbol', 'max', 'p90', 'place', 'max', 'p90', 'name changes side'))
    for tid, r in sorted(by.items(), key=lambda kv: kv[1][0][0]):
        on = r[-1][0] - r[0][0]; full = sum(b[0] - x[0] for x, b in zip(r, r[1:]) if x[5] >= 0.75 and b[0] - x[0] < 0.5)
        d, mx, p90 = speeds(r, 1, 2); d2, mx2, p902 = speeds(r, 3, 4); flips = sum(1 for x, b in zip(r, r[1:]) if x[6] != b[6] and x[6] >= 0 and b[6] >= 0)
        print('%-18s %6.1f %6.1f | %7.0f %6.0f %5.0f | %7.0f %6.0f %5.0f | %d' % (tid, on, full, d, mx, p90, d2, mx2, p902, flips))
        cut = r[-1][0] > wall - 1 or r[0][0] < 1   # still on the map when the measuring stopped, or already on it when it began
        if full < a.least_seconds and not cut: bad.append('%s is at full strength for %.1f s (least %.1f)' % (tid, full, a.least_seconds))
        cap = (voyage if tid in by_sea else march)
        if cap and mx2 > cap * k * 1.2: bad.append('%s crosses the screen at up to %.0f px a second; its pace allows %.0f' % (tid, mx2, cap * k))
    for e in errs: bad.append('page error: ' + e)
    print('\n'.join(['', 'NOT AS SET:'] + ['  FAIL ' + b for b in bad]) if bad else '\nall as set')
    return 1 if bad else 0


if __name__ == '__main__': sys.exit(main(sys.argv[1:]))
