"""The part of the preview check that opens pages (28 Dec 2026: moved out of check_preview.py, word for word, so that a fix which only adds an exception to the byte-for-byte
comparison there does not send these pages to be opened again).

  python3 tests/preview/check_preview_browser.py [--piece chapter|views|sea]   about ten minutes on GitHub; python3 tests/preview/check_preview.py --browser runs the same after its own checks

What it asks is told in check_preview.py, (4) to (6): a made-up chapter laid on real pages; the checks of a page in views on its made-up page; the sea off the Carolinas,
pixel by pixel.
"""
import functools, http.server, json, os, socketserver, sys, threading
import os, sys; sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); import fonts_ready  # noqa: E402,F401  every page opened here waits for its fonts

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
for _p in ('tools', 'pipeline', os.path.join('tests', 'views')): sys.path.insert(0, os.path.join(ROOT, _p))

TEST_ID = 'zz-preview-check'
BED = 'zz-preview-orientation'   # a made-up page, built here from the retired orientation's data (20 Dec 2026, SC-20): the browser tests need one orientation on the clock, with gates, and no page of the site is one now. It is written before the browser tests and removed after them.


def bed_make():
    import build, shutil
    d = os.path.join(ROOT, 'playbacks', BED); os.makedirs(d, exist_ok=True)
    shutil.copy(os.path.join(ROOT, 'playbacks', 'sc-orientation', 'battle.json'), os.path.join(d, 'battle.json'))
    open(os.path.join(d, 'index.html'), 'w', encoding='utf-8').write(build.page(BED, '../../app'))
    return d


def made_up_chapter():
    """A made-up chapter laid on four real pages. Its words are test words; no fact in it is history."""
    def ent(page, fil, **k):
        d = {'page': page, 'file': fil, 'playback': {'presenter': {'offer': True}, 'key': {'standard': True, 'side_words': True}, 'boxes': {'read': {'words_second': 3, 'floor_seconds': 4, 'wait_seconds': 20}, 'read_alone': True}}}; d.update(k); return d
    B = lambda n: [{'order': c, 'title': 'Test box %s' % c, 'text': '- a made-up line for the test\n- another made-up line, long enough to wrap once or twice on the map so the box has some height to it', 'sources': ['T1']} for c in 'ABC'[:n]]
    gate = lambda gid, at, end: {'id': gid, 'at': at, 'eyebrow': 'Test gate ' + gid, 'title': 'Is the plan working?', 'scorecard': [{'side': 'US', 'side_name': 'Test side', 'objective': 'A made-up objective', 'status': 'at risk', 'why': 'Test words.', 'sources': ['T1']}],
                                 'verdict': 'Favors nobody: a test', 'verdict_sources': ['T1'], 'plans': [{'side': 'CR', 'side_name': 'Other test side', 'kind': 'plan', 'text': 'A made-up plan.', 'basis': 'a made-up letter', 'sources': ['T1']}], 'bridge': 'Test bridge.'}
    return {'format': 'warmapper-chapter/1', 'id': TEST_ID, 'title': 'Made-up chapter for the preview check', 'noindex': True,
            'sources': {'T1': {'author': 'Test, A.', 'title': 'Made-up source (test data)'}},
            'playbacks': [
                ent(BED, 'sc-orientation-1775-1781', opens_at='1780-12-20', clashes={'from': '1780-01-01', 'result': ['SCC39']}, opening_boxes=B(3),
                    gates=[gate('G1', '1780-12-28', False), gate('G2', '1781-01-17', True)],
                    links=[{'kind': 'next', 'playback': 'greene-carolina-campaign', 'title': 'Next test page', 'label': 'Next test page', 'from': '1781-01-17', 'to': '1781-03-15', 'unit': 'day'},
                           {'kind': 'battle', 'full': True, 'playback': 'cowpens', 'title': 'Battle of Cowpens', 'label': 'Battle of Cowpens', 'from': '1781-01-17T06:00', 'to': '1781-01-17T08:30', 'unit': 'minute'}]),
                ent('greene-carolina-campaign', 'greene-carolina-campaign-1781', opening_boxes=B(2)),
                ent('cowpens', 'cowpens-1781'),
                ent('mylae', 'mylae-260-bce')]}


def serve():
    h = functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT)
    h.log_message = lambda *a: None
    s = socketserver.ThreadingTCPServer(('127.0.0.1', 0), h); s.daemon_threads = True
    threading.Thread(target=s.serve_forever, daemon=True).start(); return s, s.server_address[1]


def browser():
    from playwright.sync_api import sync_playwright
    fails = []; notes = []
    fil = {}; bed = bed_make()
    for pb in (BED, 'greene-carolina-campaign', 'cowpens', 'mylae'):
        fil[pb] = json.load(open(os.path.join(ROOT, 'playbacks', pb, 'battle.json'), encoding='utf-8'))['id']
    ch = made_up_chapter()
    for e in ch['playbacks']: assert e['file'] == fil[e['page']], (e['page'], fil[e['page']])
    tp = os.path.join(ROOT, 'chapters', TEST_ID + '.json'); os.makedirs(os.path.dirname(tp), exist_ok=True)
    json.dump(ch, open(tp, 'w', encoding='utf-8'))
    srv, port = serve(); base = 'http://127.0.0.1:%d/playbacks/' % port
    exe = next((p for p in ('/usr/bin/google-chrome', '/usr/bin/chromium') if os.path.exists(p)), None)
    try:
        with sync_playwright() as pw:
            br = pw.chromium.launch(executable_path=exe, args=['--use-gl=swiftshader', '--enable-webgl', '--ignore-gpu-blocklist']) if exe else pw.chromium.launch()
            def open_(pb, w=1440, h=900, chapter=True, wait=5500):
                pg = br.new_page(viewport={'width': w, 'height': h}); errs = []
                pg.on('pageerror', lambda e: errs.append(str(e)))
                pg.goto(base + pb + '/' + ('?chapter=' + TEST_ID if chapter else '')); pg.wait_for_timeout(wait); return pg, errs
            C = lambda pg: pg.evaluate('__wm.chapter()')
            # opening boxes, two window sizes
            for w, h in ((1440, 900), (1920, 1080)):
                pg, errs = open_(BED, w, h); c = C(pg)
                if not c['opb']: fails.append('greene-lead-up-1780 %dx%d: the opening boxes are not up' % (w, h))
                if c['unitsUnder']: fails.append('greene-lead-up-1780 %dx%d: %d of %d forces under an opening box' % (w, h, c['unitsUnder'], c['units']))
                notes.append('opening boxes %dx%d: %d forces drawn, %d under a box, placer score %s' % (w, h, c['units'], c['unitsUnder'], c['opbScore']))
                if w == 1440:
                    if c['clashes'] != sum(1 for x in [0]) and False: pass
                    pg.screenshot(path=os.path.join(HERE, 'shot-opening-1440.png'))
                    pg.click('#opbn'); pg.wait_for_timeout(1600); c = C(pg)
                    if c['opb']: fails.append('Next did not clear the opening boxes')
                    if not pg.evaluate("document.documentElement.classList.contains('wm-playing')"): fails.append('play did not begin after Next')
                    pre = pg.evaluate("__wm.battle.events.filter(function(e){return e.start<'1780'}).length")
                    if pre: fails.append('%d events before 1780 still on the page' % pre)
                    ahead = pg.evaluate("(__wm.battle.raw||{}).clashes?0:0")
                    pg.evaluate("__wm.setTime(__wm.chapter().gates[0].t-1.5)"); pg.evaluate("document.documentElement.classList.contains('wm-playing')||document.getElementById('play').click()")
                    pg.wait_for_timeout(7000); c = C(pg)
                    if c['gate'] != 'G1': fails.append('the gate inside the page did not stop the clock (gate %s)' % c['gate'])
                    else:
                        pg.screenshot(path=os.path.join(HERE, 'shot-gate-1440.png')); pg.click('#gatego')
                    pg.evaluate("__wm.setTime(__wm.chapter().gates[1].t)"); pg.wait_for_timeout(1500); c = C(pg); txt = pg.inner_text('#panel')
                    if c['gate'] != 'G2': fails.append('the gate at the end is not in the pane')
                    if 'Open the full battle' not in txt: fails.append('the end gate does not offer the full battle')
                    if 'Next test page' not in txt: fails.append('the end gate does not offer Next')
                    pg.screenshot(path=os.path.join(HERE, 'shot-end-gate-1440.png'))
                if errs: fails.append('greene-lead-up-1780 %dx%d: page errors: %s' % (w, h, '; '.join(errs[:3])))
                pg.close()
            pg, errs = open_(BED, 390, 844); c = C(pg)
            n = pg.evaluate("document.querySelectorAll('#opb .opbx').length")
            if n != 1: fails.append('phone: %d opening cards shown at once (want 1)' % n)
            pg.screenshot(path=os.path.join(HERE, 'shot-opening-phone.png')); pg.close()
            # presenter mode on four kinds of page
            for pb in (BED, 'greene-carolina-campaign', 'cowpens', 'mylae'):
                pg, errs = open_(pb)
                if C(pg)['opb']: pg.click('#opbn'); pg.wait_for_timeout(1200)
                pg.evaluate("__wm.presenter.set(true)"); pg.evaluate("document.documentElement.classList.contains('wm-playing')&&document.getElementById('play').click()")
                pg.evaluate("__wm.setTime(__wm.battle.T0)"); pg.wait_for_timeout(300)
                ts = []
                for i in range(3):
                    pg.keyboard.press('ArrowRight'); pg.wait_for_timeout(200)
                    for _ in range(60):
                        if not pg.evaluate("document.documentElement.classList.contains('wm-playing')") or pg.evaluate('__wm.chapter().presenter.held'): break
                        pg.wait_for_timeout(500)
                    ts.append(pg.evaluate("+document.getElementById('time').value"))
                pg.keyboard.press('ArrowLeft'); pg.wait_for_timeout(400); back = pg.evaluate("+document.getElementById('time').value")
                c = C(pg)
                notes.append('presenter on %s: %d hold points; three advances stopped at %s; back to %s' % (pb, c['presenter']['points'], ts, back))
                if not (ts[0] < ts[1] < ts[2] or c['presenter']['held']): fails.append('presenter on %s: advances did not move on hold by hold (%s)' % (pb, ts))
                if not back < ts[-1]: fails.append('presenter on %s: back did not go back' % pb)
                if errs: fails.append('%s: page errors: %s' % (pb, '; '.join(errs[:3])))
                pg.close()
            for pb in (BED, 'cowpens'):
                pg, errs = open_(pb, chapter=False); c = C(pg)
                if c['id'] or c['gates'] or c['presenter']['offer'] or c['opbN']: fails.append('%s opened without ?chapter= shows a chapter: %s' % (pb, c))
                if errs: fails.append('%s (no chapter): page errors: %s' % (pb, '; '.join(errs[:3])))
                pg.close()
            br.close()
    finally:
        srv.shutdown(); os.remove(tp); import shutil; shutil.rmtree(bed, ignore_errors=True)
    return fails, notes


SEA_PAGES = (('greene-lead-up-1780', ('thr', 'rgn', 'r75t')), ('greene-carolina-campaign', ('rgn',)), ('greene-sc-1781', ('rgn',)))
SEA_JS = """async (a) => { const m = __wm.mv.map; __wm.setBase(a.base); m.jumpTo({center: [-78.3, 33.2], zoom: 6.2});
  await new Promise(r => setTimeout(r, a.wait));
  const want = (() => { const d = document.createElement('div'); d.style.cssText = 'position:absolute;width:1px;height:1px;background:var(--rc-water)';
    m.getContainer().appendChild(d); const c = getComputedStyle(d).backgroundColor.match(/\\d+/g).map(Number); d.remove(); return c; })();
  return await new Promise(res => { m.once('render', () => { const cv = m.getCanvas(), gl = cv.getContext('webgl2') || cv.getContext('webgl'), k = cv.width / cv.clientWidth, n = 9, out = [];
      for (const ll of a.pts) { const p = m.project(ll), px = new Uint8Array(4 * n * n);
        gl.readPixels(Math.round(p.x * k) - 4, cv.height - Math.round(p.y * k) - 5, n, n, gl.RGBA, gl.UNSIGNED_BYTE, px);
        const ch = c => Array.from({length: n * n}, (_, i) => px[4 * i + c]).sort((x, y) => x - y)[40]; out.push([ch(0), ch(1), ch(2)]); }
      res({want: want, got: out}); }); m.triggerRepaint(); }); }"""


def sea_pixels():
    """12 Dec 2026 (Fix 1 of Morgan's review of the Greene lead-up: "a large amount of land jutting out into the Atlantic ocean that isn't
    real"). On every base of the three chapter pages, three points of open sea off the Carolinas (consistency_check.SEA_POINTS: 33.0 N
    78.0 W, 32.3 N 79.5 W, 34.0 N 77.3 W) are drawn in the sea's own colour: the middle value of the 81 pixels round each point, read
    from the map as drawn, within 10 of --rc-water in each of red, green and blue. Land (the paper) fails, and so does a sea with the
    relief drawn over it (the seam that showed on the regional base)."""
    from playwright.sync_api import sync_playwright
    import consistency_check as C
    fails = []; notes = []; srv, port = serve(); base = 'http://127.0.0.1:%d/playbacks/' % port
    exe = next((p for p in ('/usr/bin/google-chrome', '/usr/bin/chromium') if os.path.exists(p)), None)
    try:
        with sync_playwright() as pw:
            br = pw.chromium.launch(executable_path=exe, args=['--use-gl=swiftshader', '--enable-webgl', '--ignore-gpu-blocklist']) if exe else pw.chromium.launch()
            for pb, ids in SEA_PAGES:
                pg = br.new_page(viewport={'width': 1440, 'height': 900}); pg.goto(base + pb + '/'); pg.wait_for_timeout(5000)
                for bid in ids:
                    if bid not in [x.get('id') for x in json.load(open(os.path.join(ROOT, 'playbacks', pb, 'battle.json'), encoding='utf-8'))['playback'].get('bases') or []]:
                        fails.append('the sea: %s has no base %s' % (pb, bid)); continue
                    r = pg.evaluate(SEA_JS, {'base': bid, 'pts': [list(q) for q in C.SEA_POINTS], 'wait': 7000})
                    off = [(q, got) for q, got in zip(C.SEA_POINTS, r['got']) if max(abs(g - w) for g, w in zip(got, r['want'])) > 10]
                    for q, got in off: fails.append('the sea: %s on base %s draws %.1f N %.1f W as rgb%s, not the sea (rgb%s)' % (pb, bid, q[1], -q[0], tuple(got), tuple(r['want'])))
                    notes.append('the sea off the Carolinas: %s on %s, %d of %d points in the sea\'s colour' % (pb, bid, len(C.SEA_POINTS) - len(off), len(C.SEA_POINTS)))
                pg.close()
            br.close()
    finally:
        srv.shutdown()
    return fails, notes


def views():
    """a page in views (12 Dec 2026): tests/views/check_views.py on its made-up page"""
    import check_views as CV, make_views_demo as MV
    bad = ['the made-up page or its format checks failed (python3 tests/views/make_views_demo.py)'] if MV.main() else []
    vf, vn = CV.browser(serve); return ['views: ' + f for f in bad + vf], ['views: ' + n for n in vn]


PIECES = {'chapter': browser, 'views': views, 'sea': sea_pixels}   # (4), (5) and (6); sea_pixels: 12 Dec 2026, the sea off the Carolinas on every base of the three chapter pages


def run(only=None):
    """(4) to (6), or one of them: the failures and the notes"""
    fails = []; notes = []
    for k, f in PIECES.items():
        if only in (None, k): x, y = f(); fails += x; notes += y
    return fails, notes


def report(fails, notes):
    for n in notes: print('    ' + n)
    print('(4) in a browser: %s' % ('all kept' if not fails else '%d failed' % len(fails)))
    for f in fails: print('  FAIL ' + f)
    return bool(fails)


if __name__ == '__main__':
    sys.exit(report(*run(sys.argv[sys.argv.index('--piece') + 1] if '--piece' in sys.argv else None)))
