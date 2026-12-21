r"""Checks for Fix 23 of the HIST 340 Greene chapter (20 Dec 2026): Guilford's battle at Cowpens's speed, and the chain in 10 minutes.

Morgan, 19 Dec 2026: SC-14 "Have it play faster, same as Cowpens"; SC-13 "shorten it to no more than 10 minutes". 20 Dec, his choice "A. Cut waiting
first": the campaign's and South Carolina 1781's boxes stay 2 s after their last number and fade over 0.5 s, the camera's move between legs takes 2 s,
and their marches take about as long as when he approved them, at every screen size (pace_seconds).

  python3 tests/views/check_fix23.py                 format checks, then the five pages from the chapter at 1440x900 (about 9 minutes)
  python3 tests/views/check_fix23.py --sizes 1920x1080,1280x720,390x844   the same at other sizes
  python3 tests/views/check_fix23.py --format        no browser
  FIX23_MAIN=<a checkout of main> python3 tests/views/check_fix23.py --frames
                                                     every drawn frame of the lead-up from the chapter, and of the four other pages opened without the
                                                     chapter, compared with main's (the pages this fix did not choose)

Every page runs on the test's own clock, 80 ms a frame, with the text pane hidden as every page opens since 19 Dec, presenter mode off, as Fixes 14, 16
and 19 measured them. A gate's wait for a click is not counted (it is reported apart).
  - format: the chapter file holds Fix 23's settings; no battle file, standard page, position, route, event, method, confidence or precision_m differs
    from main as Fix 23 found it; the exporter refuses a bad pace_seconds;
  - each page's play time, and the chain: 600 s or less;
  - the Guilford battle from 12:44: its moving symbols cross the screen at about the speed of Cowpens's battle from 06:52 (within a quarter);
  - the least gap between two numbers on every page, and every pair under 2 s, named; on Guilford only numbers 7 and 8 may be under 2 s, never under 1 s;
  - the clock never runs while the camera moves, on any page.
"""
import functools, http.server, json, os, socketserver, statistics, subprocess, sys, threading
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, 'tools')); sys.path.insert(0, os.path.join(ROOT, 'pipeline'))
STEP = 80; CH = '?chapter=hist-340-greene'; BASE = os.environ.get('FIX23_BASE', '2ef5112')   # main as Fix 23 found it
PAGES = ['greene-lead-up-1780', 'cowpens', 'greene-carolina-campaign', 'guilford-courthouse', 'greene-sc-1781']
CHAIN = 600; PACE = {'greene-carolina-campaign': 74, 'greene-sc-1781': 88}
INIT = """()=>{window.U=null;window.R=[];window.__wmProbe=o=>{window.U={t:o.t,u:o.units.map(u=>[u.id,u.x,u.y])}};
 window.REC=()=>{const m=__wm.mv.map,c=m.getCenter(),k=__wm.keyBox(),v=__wm.views();const r={c:[c.lng,c.lat,m.getZoom()],u:window.U?window.U.u:[],dt:window.U?window.U.t:null};
  if(k){r.t=k.t;r.ph=k.phase;r.mv=k.moving;r.pl=k.playing;r.mk=k.marks.map(x=>String(x.n))}
  else{r.t=v.t;r.i=v.i;r.ph=v.phase;r.mv=m.isMoving()||v.phase==='ease';r.gate=v.gateId;r.mk=v.marks.map(x=>x.key)}
  window.R.push(r);return [r.t,r.ph,r.i,r.gate,r.mv,r.pl]}}"""


def git(*a): return subprocess.run(['git'] + list(a), cwd=ROOT, capture_output=True).stdout


def formats():
    bad = []; ch = json.load(open(os.path.join(ROOT, 'chapters', 'hist-340-greene.json'), encoding='utf-8')); E = {e['page']: e for e in ch['playbacks']}
    for p, sec in PACE.items():
        for v in E[p]['views']:
            want = {'pace_seconds': sec, 'run_on_seconds': 2, 'fade_out_seconds': 0.5, 'ease_seconds': 2}
            got = {k: v.get(k) for k in want}
            if got != want: bad.append('format: %s view %d has %s, not %s' % (p, v['n'], got, want))
    G = E['guilford-courthouse']; pc = {x['from'][11:]: x['rate'] for x in G['event_view']['pace']}
    if pc.get('12:44') != 4.5: bad.append('format: Guilford\'s battle from 12:44 runs at %s minutes a second (4.5 wanted)' % pc.get('12:44'))
    if float((G.get('playback') or {}).get('after', {}).get('grow_seconds') or 0) != 4: bad.append(   # the sheet's plain numbers reach the chapter file as text, as ship_scale's 1.45 does
        'format: Guilford\'s routes after the battle do not grow in 4 s')
    C = E['cowpens']
    if not C['event_view'].get('glide') or (C.get('playback') or {}).get('pace', {}).get('quiet') != {'factor': 6, 'min_seconds': 1, 'ramp_seconds': 0.5}: bad.append('format: Cowpens lacks glide or its quiet pace')
    head = subprocess.run(['git', 'log', '--format=%H', '--grep=^Fix 23', '-1'], cwd=ROOT, capture_output=True, text=True).stdout.strip()
    csv = 'data/WarMapper battle data/csv/Revolutionary War/'
    files = [csv + s + '.csv' for s in ('Positions', 'Events', 'Tracks', 'Units', 'Routes', 'Places', 'Playback settings', 'Summaries', 'Clashes', 'Hypotheses')]
    files += [l for l in git('ls-tree', '-r', '--name-only', BASE, 'playbacks', 'courses').decode().split('\n') if l]
    for f in files:
        old = git('show', '%s:%s' % (BASE, f)); new = git('show', '%s:%s' % (head, f)) if head else (open(os.path.join(ROOT, f), 'rb').read() if os.path.exists(os.path.join(ROOT, f)) else b'')
        if old != new: bad.append('format: Fix 23 changed %s' % f)
    import export_battles as EB
    W = EB.load(); rows = [r for r in W['Summaries'] if r['playback_id'] == 'greene-sc-1781' and r['kind'] == 'leg']; n = 0
    base = {'steady': True, 'pace': True, 'pace_seconds': 88}
    for what, cfg in (('a pace_seconds of 5', {str(i + 1): dict(base, pace_seconds=5) for i in range(len(rows))}),
                      ('a pace_seconds without pace', {str(i + 1): {'steady': True, 'pace_seconds': 88} for i in range(len(rows))}),
                      ('a pace_seconds on one view only', dict({'1': base}, **{str(i + 1): {'steady': True, 'pace': True} for i in range(1, len(rows))})),
                      ('two numbers on one page', dict({'1': dict(base, pace_seconds=60)}, **{str(i + 1): base for i in range(1, len(rows))}))):
        try: EB.views({'playback_id': 'greene-sc-1781'}, W, cfg, rows=rows, lines=[])
        except AssertionError: n += 1; continue
        bad.append('format: %s was not refused' % what)
    print('format: Fix 23\'s settings in the chapter; %d files as main had them; %d bad values refused' % (len(files), n)); return bad


def serve(root):
    class Q(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a): pass
    s = socketserver.ThreadingTCPServer(('127.0.0.1', 0), functools.partial(Q, directory=root)); threading.Thread(target=s.serve_forever, daemon=True).start(); return s


def run(b, port, page, w, h, tail=CH, most=6000, frames=None):
    pg = b.new_page(viewport={'width': w, 'height': h}); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.route('**/elevation-tiles-prod/**', lambda r: r.abort()); pg.clock.install(); pg.goto('http://127.0.0.1:%d/playbacks/%s/%s' % (port, page, tail))
    pg.wait_for_function('window.__wm&&document.getElementById("ov").innerHTML.length>50', timeout=60000); pg.wait_for_timeout(1500)
    kb = pg.evaluate('!!__wm.keyBox()'); vw = pg.evaluate('!!__wm.views()')
    pg.clock.pause_at(pg.evaluate('Date.now()') + 1000); pg.evaluate(INIT if (kb or vw) else INIT.replace('k=__wm.keyBox(),v=__wm.views();', 'k=null,v={t:window.U?window.U.t:null,i:0,phase:"",gateId:null,marks:[]};'))   # a page opened without the chapter has neither
    pg.evaluate('__wm.mv.kick()')
    def tick(n=1):
        for _ in range(n): pg.clock.fast_forward(STEP)
    tick(4); gates = []
    if kb or not vw: pg.evaluate("document.getElementById('play').click()")
    else: pg.evaluate("__wm.viewGo(0,'play')")
    n = pg.evaluate('__wm.views()?__wm.views().n:0')
    for i in range(most if frames is None else frames):
        tick(); t, ph, vi, gate, mv, pl = pg.evaluate('REC()')
        if frames is not None: continue
        if kb:
            if i > 50 and not pl: break
        elif gate:
            if vi >= n - 1: break
            gates.append(gate); pg.evaluate('__wm.viewNext()')   # a gate inside the page waits for a click: not counted
        elif ph == 'end':
            if page == 'greene-lead-up-1780':
                if not mv:
                    if vi == n - 1: break
                    pg.evaluate('__wm.viewNext()')   # a view of the lead-up waits for Next once its camera stands
            elif vi == n - 1: break
    R = pg.evaluate('window.R'); pg.close(); return R, errs, kb, gates


def speed(R, lo, hi, W=5, thr=5):
    """the typical speed of a moving symbol: in each 0.4 s with the camera still, the median speed of the symbols that move (over 5 px/s), then the
    median of those. Fix 19's figures (Cowpens 19.6, Guilford 22.8 and its battle 15.5 px/s, measured then with the text pane shown) come out within 2 px/s."""
    fr = []
    for i in range(len(R) - W):
        a, c = R[i], R[i + W]
        if not (lo <= (c['t'] or 0) <= hi) or any(r['mv'] for r in R[i:i + W + 1]): continue
        A = {u[0]: u for u in a['u']}; q = [((u[1] - A[u[0]][1]) ** 2 + (u[2] - A[u[0]][2]) ** 2) ** .5 / (STEP / 1000 * W) for u in c['u'] if u[0] in A]
        q = [x for x in q if x > thr]
        if q: fr.append(statistics.median(q))
    return statistics.median(fr) if fr else 0


def numbers(R, kb):
    first = {}
    for i, r in enumerate(R):
        for k in r['mk']:
            if kb: first.setdefault((0, int(k)), i * STEP / 1000)
            else:
                v, j = k.split(':')
                if r.get('i') == int(v) and not r.get('gate'): first.setdefault((int(v), int(j)), i * STEP / 1000)
    pairs = []; ks = sorted(first)
    for a, c in zip(ks, ks[1:]):
        if a[0] == c[0]: pairs.append((a, c, round(first[c] - first[a], 2)))
    return first, pairs


def browser(sizes):
    from playwright.sync_api import sync_playwright
    bad = []; s = serve(ROOT); out = {}
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=os.environ.get('CHROME_BIN') or None)
        for w, h in sizes:
            W = '%dx%d' % (w, h); tot = 0; spd = {}
            for page in PAGES:
                R, errs, kb, gates = run(b, s.server_address[1], page, w, h); sec = len(R) * STEP / 1000; tot += sec
                if errs: bad.append('%s %s: page errors: %s' % (W, page, errs[:2]))
                # the frame a camera move starts or ends on may also be the clock's last or first step: a move counts from the frame after it starts to the frame before it ends
                runcam = sum(1 for z, a, c, d in zip(R, R[1:], R[2:], R[3:]) if z['mv'] and a['mv'] and c['mv'] and d['mv'] and c['dt'] is not None and a['dt'] is not None and abs(c['dt'] - a['dt']) > 1e-9)
                if runcam: bad.append('%s %s: the clock runs while the camera moves (%d frames)' % (W, page, runcam))
                first, pairs = numbers(R, kb); under = [(x, y, g) for x, y, g in pairs if g < 2 - 1e-6]
                if page == 'guilford-courthouse':
                    if [(x[1], y[1]) for x, y, g in under] not in ([], [(7, 8)]) or any(g < 1 for *_, g in under): bad.append('%s Guilford: numbers under 2 s apart: %s' % (W, under))
                    spd['g'] = speed(R, 764, 9999)
                if page == 'cowpens': spd['c'] = speed(R, 412, 9999)
                least = min([g for *_, g in pairs] or [0])
                print('%s %s: %.0f s%s; numbers %d, least gap %.1f s; under 2 s: %s' % (W, page, sec, (' (gates %s not counted)' % gates) if gates else '', len(first), least,
                      ', '.join('%s.%s-%s %.1f' % (x[0] + 1, x[1] + 1 if not kb else x[1], y[1] + 1 if not kb else y[1], g) for x, y, g in under) or 'none'), flush=True)
                out[(W, page)] = sec
            print('%s: chain %.0f s (%.1f minutes); Guilford battle %.1f px/s, Cowpens battle %.1f px/s' % (W, tot, tot / 60, spd['g'], spd['c']), flush=True)
            if tot > CHAIN: bad.append('%s: the chain takes %.0f s (600 or less wanted)' % (W, tot))
            if not 0.75 <= spd['g'] / max(1e-6, spd['c']) <= 1.25: bad.append('%s: Guilford\'s battle moves at %.1f px/s, Cowpens\'s at %.1f' % (W, spd['g'], spd['c']))
        b.close()
    s.shutdown(); return bad


def frames():
    """every drawn frame of the pages Fix 23 did not choose, against main's: each symbol's place, the camera and the clock, frame by frame"""
    from playwright.sync_api import sync_playwright
    other = os.environ.get('FIX23_MAIN'); bad = []
    if not other: return ['--frames needs FIX23_MAIN, a checkout of main']
    s1 = serve(ROOT); s2 = serve(other)
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=os.environ.get('CHROME_BIN') or None)
        for page, tail, n in (('greene-lead-up-1780', CH, None), ('cowpens', '', 1900), ('guilford-courthouse', '', 3750), ('greene-carolina-campaign', '', 1600), ('greene-sc-1781', '', 2050)):
            if os.environ.get('FIX23_PAGES') and page not in os.environ['FIX23_PAGES'].split(','): continue   # a part of the comparison, to run it in pieces
            for w, h in ((1440, 900), (1920, 1080)):
                A = run(b, s1.server_address[1], page, w, h, tail, frames=n)[0]; Z = run(b, s2.server_address[1], page, w, h, tail, frames=n)[0]
                diff = sum(1 for x, y in zip(A, Z) if json.dumps([x['c'], x['u'], x['t']]) != json.dumps([y['c'], y['u'], y['t']]))
                if diff or len(A) != len(Z): bad.append('%s%s at %dx%d: %d of %d frames differ from main (%d and %d frames)' % (page, ' from the chapter' if tail else ' alone', w, h, diff, len(A), len(A), len(Z)))
                print('frames: %s%s at %dx%d: %d frames, %d differ from main' % (page, ' from the chapter' if tail else ' alone', w, h, len(A), diff), flush=True)
        b.close()
    s1.shutdown(); s2.shutdown(); return bad


if __name__ == '__main__':
    bad = formats()
    if '--frames' in sys.argv: bad += frames()
    elif '--format' not in sys.argv:
        sz = sys.argv[sys.argv.index('--sizes') + 1] if '--sizes' in sys.argv else '1440x900'
        bad += browser([tuple(int(v) for v in x.split('x')) for x in sz.split(',')])
    for x in bad[:60]: print('FAIL:', x)
    print('check_fix23: %s' % ('all kept' if not bad else '%d failure(s)' % len(bad))); sys.exit(bool(bad))
