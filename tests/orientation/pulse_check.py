"""Play a playback in a browser and check that the camera does not pulse (SR-58, 5 Dec 2026; Morgan, for every map: "Maps should not pulse in
and out over short periods of time. These small zoom changes are distracting."). The camera is recorded five times a second from the moment
play is pressed to the end (stops are clicked through); every change of scale is listed.

  python3 tests/orientation/pulse_check.py pw1-sicily                  one playback
  python3 tests/orientation/pulse_check.py --all                       every playback on the site, one after another (about three hours on GitHub)
  python3 tests/orientation/pulse_check.py --all --part 2/5            the second of five shares of them (tests/orientation/shares.py)
  python3 tests/orientation/pulse_check.py cowpens --json out.json     keep every sample
  python3 tests/orientation/pulse_check.py --read out.json             judge a recording made earlier

A move is a stretch in which the zoom goes one way by at least --move (0.05 of a zoom level, about 3.5 per cent of the scale).
Checks (exit 1 on a failure):
  - a pulse: a move one way, then a move the other way that begins less than --gap (12) seconds after the first began;
  - a small change of scale: a move of less than --small (0.15 of a zoom level) that stands alone (the calm camera closes in by at least 0.4 and widens
    by at least 0.3; a camera plan changes scale only at a keyframe);
  - with units drawn, fewer than --on-screen (0.9) of them on the screen over the whole playback (reported, not failed, with --lenient). On a page with
    a camera plan (SR-54) a force that stands faded, its move over or not yet begun, is not counted: the plan goes to where the action is, and
    SR-58 asks that what moves, arrives or retreats stays on the screen (rules 3 and 6: "zoom in on the more important / bigger battle"). Those
    forces are still named in the output. On a page without a plan every drawn force counts;
  - a page not played to its end within --limit seconds (until 23 Dec 2026 the limit was 900 s and said nothing: on GitHub the last third of
    pw2-the-long-war was never judged).
It also prints the scale bar's readings, the opening view, and how long the playback took.

Two kinds of page are skipped, and named as skipped: a page retired to a pointer (tools/build.py RETIRED), which has no map; and a page in
views (top-level `views` in its battle file, the lead-up), which has no Play button: its camera moves only on Next, and tests/pages/table_views.py
checks that it stands still while a view plays.

Headless Chrome draws about 10 frames a second; the camera eases by time, so the record is the same as a reader's. Needs playwright and Chrome.
"""
import argparse, json, math, os, sys, time
import os, sys; sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); import fonts_ready  # noqa: E402,F401  every page opened here waits for its fonts
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from check_page import serve, NET, graphics_lost
from shares import share

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

SAMPLER = '''()=>{window.__Z=[];var w=window.__wm,m=w.mv.map;setInterval(function(){var c=m.getCenter(),at=(/at=([^&]*)/.exec(w.link())||[])[1]||'';
  var F=window.__F||[],f=F.length?F[F.length-1]:null,u=f?f.units:[],cv=m.getCanvas(),W=cv.clientWidth,H=cv.clientHeight,off=u.filter(function(q){return !(q.x>=0&&q.x<=W&&q.y>=0&&q.y<=H)}),on=u.length-off.length;
  window.__Z.push([Math.round(performance.now()),+m.getZoom().toFixed(4),+c.lng.toFixed(4),+c.lat.toFixed(4),decodeURIComponent(at),document.documentElement.classList.contains('wm-playing')?1:0,u.length,on,
    (document.querySelector('#scale .sb span')||{}).textContent||'',off.map(function(q){return [q.id,q.kind||'',Math.round(Math.max(-q.x,q.x-W,-q.y,q.y-H,0))]}),u.map(function(q){return [q.id,q.kind||'']})])},200)}'''


def record(pb, limit, size, chrome, watch=None):
    """`watch` (28 Dec 2026, tests/orientation/play_pages.py): makes the judge of the forces (check_punic_lifecycle.Watch), which then looks at the same play-through four
    times a second until its own end; the camera's record is made by the page itself, five times a second, with it or without."""
    from playwright.sync_api import sync_playwright
    proxy = os.environ.get('HTTPS_PROXY') or os.environ.get('https_proxy'); errs = []
    with sync_playwright() as pw:
        exe = chrome or next((p for p in ('/usr/bin/google-chrome', '/usr/bin/chromium', '/usr/bin/chromium-browser') if os.path.exists(p)), None)
        args = ['--use-gl=swiftshader', '--enable-unsafe-swiftshader', '--enable-webgl', '--ignore-gpu-blocklist'] + (['--proxy-server=' + proxy, '--proxy-bypass-list=127.0.0.1;localhost'] if proxy else [])
        br = pw.chromium.launch(executable_path=exe, args=args) if exe else pw.chromium.launch(args=args)
        pg = br.new_page(viewport={'width': size[0], 'height': size[1]})
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' and not NET.search(m.text) else None)
        pg.add_init_script('window.__F=[];window.__wmProbe=function(f){window.__F.push(f);if(window.__F.length>5)window.__F.shift()}')
        pg.goto(serve() + 'playbacks/%s/index.html' % pb)
        pg.wait_for_function('window.__wm&&window.__wm.mv', timeout=90000); pg.wait_for_timeout(6000)
        opening = pg.evaluate("(()=>{var m=__wm.mv.map,c=m.getCenter();return {zoom:m.getZoom(),lng:c.lng,lat:c.lat,bar:(document.querySelector('#scale .sb span')||{}).textContent||''}})()")
        pg.evaluate(SAMPLER); pg.click('#play'); t0 = time.time(); idle = 0; ended = False; w = watch() if watch else None
        while time.time() - t0 < limit:
            t1 = time.time()
            while w and not w.ended and time.time() - t1 < 1: w.sample(pg); time.sleep(0.25)
            pg.wait_for_timeout(max(1, 1000 * (1 - (time.time() - t1))))
            playing = pg.evaluate("document.documentElement.classList.contains('wm-playing')")
            idle = idle + 1 if not playing else 0
            if not playing and idle >= 2:   # a stop waiting for a click (a day's end, a leg, a recap): go on; the last stop of all has no such button
                for sel in ('#ask-off', '#sumgo', '#cont'):
                    el = pg.query_selector(sel)
                    if el and el.is_visible():
                        el.click(); idle = 0; break
            if idle >= 6: ended = True; break
        rows = pg.evaluate('window.__Z'); calm = pg.evaluate('window.__wm.calm?window.__wm.calm():null'); plan = pg.evaluate('window.__wm.camera?window.__wm.camera():null'); br.close()
    return {'opening': opening, 'ended': ended, 'rows': rows, 'calm': bool(calm), 'calm_moves': (calm or {}).get('moves', []), 'plan': (plan or {}).get('keyframes', 0), 'forces': w}, errs


def same_scale(rows, i, j, least):
    """Whether the zoom's change from sample i to j is only what holding one scale takes. At one zoom number a kilometre is drawn larger the farther north
    the map is centred, so a camera that slides from Sicily to Liguria at 100 km a bar changes its zoom number by 0.08 to 0.1 on the way and the reader
    sees no change of scale. (Until 23 Dec 2026 that was failed as a small change of scale: pw2-africa twice, pw2-hannibal-march once.) Measured from
    where the camera stood before the slide to where it stands after it; a zoom out and in again on the way is more than the slide takes, so it counts."""
    stands = lambda a, b: abs(a[1] - b[1]) < 1e-3 and abs(a[2] - b[2]) + abs(a[3] - b[3]) < 1e-3
    while i > 0 and not stands(rows[i - 1], rows[i]): i -= 1
    while j + 1 < len(rows) and not stands(rows[j], rows[j + 1]): j += 1
    takes = lambda a, b: math.log2(math.cos(math.radians(b[3])) / math.cos(math.radians(a[3])))   # the zoom number's change that keeps the scale
    whole = takes(rows[i], rows[j]); went = max(abs(r[1] - rows[i][1]) for r in rows[i:j + 1])
    return abs(rows[j][1] - rows[i][1] - whole) < least and went < abs(whole) + least


def moves(rows, least):
    """Stretches in which the zoom goes one way: [direction, start s, end s, zoom from, zoom to, clock from, clock to]. Samples taken while the
    clock stands (a stop, the end) count too: the camera may still be easing. A stretch that only holds the scale while the map slides north or south
    is left out (same_scale)."""
    if not rows: return []
    t0 = rows[0][0] / 1000.0; pts = [(r[0] / 1000.0 - t0, r[1], r[4], i) for i, r in enumerate(rows)]; out = []; d = 0; start = prev = pts[0]; still = 0
    for p in pts[1:]:
        dz = p[1] - prev[1]; s = 1 if dz > 0.0015 else (-1 if dz < -0.0015 else 0)
        if s == 0:
            still += 1
            if still >= 5 and d:   # a second without change ends the move
                out.append([d, start, last]); d = 0
        else:
            still = 0
            if s != d:
                if d: out.append([d, start, last])
                d = s; start = prev
            last = p
        prev = p
    if d: out.append([d, start, last])
    return [[m[0], m[1][0], m[2][0], m[1][1], m[2][1], m[1][2], m[2][2]] for m in out if abs(m[2][1] - m[1][1]) >= least and not same_scale(rows, m[1][3], m[2][3], least)]


def off_screen(pb, rows):
    """Which forces leave the screen, when, and by how far: one line a force, the most often gone first (23 Dec 2026). A stretch is named by the
    page's clock; a gap of under two seconds does not end it."""
    if not rows or len(rows[0]) < 11: return []
    b = json.load(open(os.path.join(ROOT, 'playbacks', pb, 'battle.json'), encoding='utf-8')); lab = {t['id']: t.get('label') or t['id'] for t in b['tracks']}
    t0 = rows[0][0]; O = {}; drawn = {}
    for r in rows:
        for i, _ in r[10]: drawn[i] = drawn.get(i, 0) + 1
        for i, kind, px in r[9]:
            q = O.setdefault(i, {'n': 0, 'px': 0, 'kinds': {}, 'runs': []}); s = (r[0] - t0) / 1000.0
            q['n'] += 1; q['px'] = max(q['px'], px); q['kinds'][kind] = q['kinds'].get(kind, 0) + 1
            if q['runs'] and s - q['runs'][-1][1] < 2: q['runs'][-1][1] = s; q['runs'][-1][3] = r[4]
            else: q['runs'].append([s, s, r[4], r[4]])
    every = sum(q['n'] for q in O.values()); out = []
    for i, q in sorted(O.items(), key=lambda x: -x[1]['n']):
        out.append('%s (%s): off for %.0f s of the %.0f s it is drawn (%.0f%% of all that is off), up to %d px, %s; %s' % (i, lab.get(i, '?'), q['n'] / 5.0, drawn.get(i, 0) / 5.0, 100.0 * q['n'] / every, q['px'],
                   ', '.join('%s %.0f s' % (k or '-', v / 5.0) for k, v in sorted(q['kinds'].items(), key=lambda z: -z[1])), '; '.join('%.0f to %.0f s (%s to %s)' % tuple(x) for x in q['runs'][:6]) + (' and %d more' % (len(q['runs']) - 6) if len(q['runs']) > 6 else '')))
    return out


def judge(pb, data, a):
    rows = data['rows']; mv = moves(rows, a.move); bad = []; notes = []; o = data['opening']
    kind = 'a camera plan (%d keyframes)' % data['plan'] if data.get('plan') else ('the calm camera' if data.get('calm') else 'one view')
    secs = (rows[-1][0] - rows[0][0]) / 1000.0 if rows else 0
    bars = []
    for r in rows:
        if r[8] and (not bars or bars[-1] != r[8]): bars.append(r[8])
    drawn = sum(r[6] for r in rows); on = sum(r[7] for r in rows)
    print('\n== %s: %s; opens at zoom %.2f (bar %s); played in %.0f s; %d change%s of scale; bar: %s' % (pb, kind, o['zoom'], o['bar'], secs, len(mv), '' if len(mv) == 1 else 's', ' > '.join(bars[:14]) + (' ...' if len(bars) > 14 else '')))
    for m in mv: print('   %s %6.1f to %6.1f s   zoom %.2f to %.2f (%+.2f)   %s to %s' % ('closer' if m[0] > 0 else 'wider ', m[1], m[2], m[3], m[4], m[4] - m[3], m[5], m[6]))
    if not data.get('ended', True): bad.append('%s: not played to its end in %.0f s (--limit): the clock stood at %s, and the rest was not judged' % (pb, secs, rows[-1][4] if rows else '?'))
    for p, q in zip(mv, mv[1:]):
        if p[0] != q[0] and q[1] - p[1] < a.gap:
            bad.append('%s: a pulse: %s at %.0f s (%+.2f), then %s at %.0f s (%+.2f), %.0f s apart (%s)' % (pb, 'closer' if p[0] > 0 else 'wider', p[1], p[4] - p[3], 'closer' if q[0] > 0 else 'wider', q[1], q[4] - q[3], q[1] - p[1], q[5]))
    for i, m in enumerate(mv):
        if abs(m[4] - m[3]) < a.small:
            joined = any(n[0] == m[0] and (abs(n[1] - m[2]) < 3 or abs(m[1] - n[2]) < 3) for j, n in enumerate(mv) if j != i)   # the tail or the start of a longer move the same way
            if not joined: bad.append('%s: a small change of scale at %.0f s: %+.2f of a zoom level (%s)' % (pb, m[1], m[4] - m[3], m[5]))
    if drawn:
        share = on / float(drawn)
        print('   drawn units on the screen: %.1f%% of all samples' % (100 * share))
        if share < a.on_screen or a.who:
            for x in off_screen(pb, rows): print('     ' + x)
        what = 'drawn units'
        if data.get('plan') and len(rows[0]) > 10:   # a camera plan goes to where the action is; a force that stands faded elsewhere, its move over or not begun, may leave the view
            acting = sum(1 for r in rows for q in r[10] if q[1] != 'after'); lost = sum(1 for r in rows for q in r[9] if q[1] != 'after')
            if acting: share = 1 - lost / float(acting); what = 'units that are moving or in place on their current row'; print('   of those not standing faded (the page has a camera plan): %.1f%%' % (100 * share))
        if share < a.on_screen: (notes if a.lenient else bad).append('%s: only %.0f%% of the %s are on the screen' % (pb, 100 * share, what))
    return bad, notes, {'playback': pb, 'kind': kind, 'opening_zoom': round(o['zoom'], 2), 'opening_bar': o['bar'], 'seconds': round(secs), 'moves': len(mv), 'bars': bars,
                        'pulses': sum(1 for p, q in zip(mv, mv[1:]) if p[0] != q[0] and q[1] - p[1] < a.gap), 'on_screen': round(on / float(drawn), 3) if drawn else None}


def skip(pb):
    """Why a playback cannot be played to the end with the Play button, or None."""
    sys.path.insert(0, os.path.join(ROOT, 'tools'))
    from build import RETIRED
    if pb in RETIRED: return 'retired on %s (its address is a pointer)' % RETIRED[pb]['on']
    if json.load(open(os.path.join(ROOT, 'playbacks', pb, 'battle.json'))).get('views'): return 'a page in views (tests/pages/table_views.py checks its camera)'
    return None


def options(argv):
    """the command line, with what the judge asks for (--gap, --move, --small, --on-screen)"""
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('playbacks', nargs='*'); ap.add_argument('--all', action='store_true'); ap.add_argument('--part', default=None, help='with --all: 2/5 plays the second of five shares of the pages (tests/orientation/shares.py)'); ap.add_argument('--json', default=None); ap.add_argument('--read', action='append', default=[])
    ap.add_argument('--limit', type=float, default=2400); ap.add_argument('--size', default='1440x900'); ap.add_argument('--chrome', default=None)
    ap.add_argument('--gap', type=float, default=12, help='two moves in opposite directions that begin less than this many seconds apart are a pulse')
    ap.add_argument('--move', type=float, default=0.05); ap.add_argument('--small', type=float, default=0.15); ap.add_argument('--on-screen', type=float, default=0.9)
    ap.add_argument('--who', action='store_true', help='name the forces off the screen, and when, on every page (without it: on a page below --on-screen)')
    ap.add_argument('--lenient', action='store_true', help='report units off the screen, do not fail on them'); ap.add_argument('--summary', default=None, help='write one line a playback as JSON')
    return ap.parse_args(argv)


def main(argv):
    a = options(argv); size = tuple(int(x) for x in a.size.split('x')); keep = {}; bad = []; notes = []; table = []
    for f in a.read: keep.update(json.load(open(f)))
    names = sorted(d for d in os.listdir(os.path.join(ROOT, 'playbacks')) if os.path.exists(os.path.join(ROOT, 'playbacks', d, 'battle.json'))) if a.all else a.playbacks
    if a.part: names = share(names, a.part, 'camera')
    for pb in names:
        why = skip(pb); t0 = time.time()
        if why: print('\n== %s: skipped, %s' % (pb, why), flush=True); continue
        data, errs = record(pb, a.limit, size, a.chrome)
        if graphics_lost(errs): print('%s: the machine\'s graphics gave out (%s): played once more' % (pb, errs[0].strip()), flush=True); data, errs = record(pb, a.limit, size, a.chrome)
        data.pop('forces', None); keep[pb] = data; print('%s: %.0f s' % (pb, time.time() - t0), flush=True)
        bad += ['%s: page error %s' % (pb, e) for e in errs]
    for pb in sorted(keep):
        b, n, row = judge(pb, keep[pb], a); bad += b; notes += n; table.append(row)
    if a.json: json.dump(keep, open(a.json, 'w'))
    if a.summary: json.dump(table, open(a.summary, 'w'), indent=1)
    if notes: print('\n'.join(['', 'REPORTED, not failed:'] + ['  ' + x for x in notes]))
    print('\n'.join(['', 'THE CAMERA PULSES OR LOSES ITS UNITS:'] + ['  FAIL ' + x for x in bad]) if bad else '\nno pulse: every change of scale stands alone')
    return 1 if bad else 0


if __name__ == '__main__': sys.exit(main(sys.argv[1:]))
