"""Look at the Mediterranean reconstruction (med-ancient) in a browser, and measure what it costs a phone to load (Session 2 of
claude/punic-wars-prompt.md, 30 Nov 2026).

  python3 tests/orientation/med_ancient_preview.py --zoom 7             first: write the preview page
  python3 tests/orientation/check_med_ancient.py --out DIR shots        pictures at three zooms (the whole window, Sicily, Carthage's gulf), phone and
                                                                        desktop, in 216 BCE; the names in their three modes; the map following the clock
  python3 tests/orientation/check_med_ancient.py --out DIR load         the load on an emulated phone (390 x 844, CPU slowed 4x, 9 Mbit/s), as South
                                                                        Carolina's was measured (27 Nov 2026): seconds to the relief and what was downloaded

Pictures go outside the repo (they carry tiles from the internet). The checks print FAIL lines; the load prints one line per run.
"""
import argparse, json, os, re, sys, time
import os, sys; sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); import fonts_ready  # noqa: E402,F401  every page opened here waits for its fonts
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from check_page import serve, NET, SIZES

PAGE = 'tests/orientation/med-ancient-preview/index.html'
VIEWS = {   # name: (centre, zoom at desktop width, zoom at phone width)
    '1-whole': None,
    '2-sicily': ([14.0, 37.6], 7.4, 6.2),
    '3-carthage-gulf': ([10.55, 37.0], 9.3, 8.3),
}


def browser(pw, exe=None):
    proxy = os.environ.get('HTTPS_PROXY') or os.environ.get('https_proxy')
    exe = exe or next((p for p in ('/usr/bin/google-chrome', '/usr/bin/chromium', '/usr/bin/chromium-browser') if os.path.exists(p)), None)
    args = ['--use-gl=swiftshader', '--enable-webgl', '--ignore-gpu-blocklist'] + (['--proxy-server=' + proxy, '--proxy-bypass-list=127.0.0.1;localhost'] if proxy else [])
    return pw.chromium.launch(executable_path=exe, args=args) if exe else pw.chromium.launch(args=args)


def ready(pg, t=60000):
    pg.wait_for_function("window.__wm && Object.values(__wm.terrain).every(function(s){return s==='ready'||s==='fail'})", timeout=t)


def shots(a, root, bad, errs):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as pw:
        br = browser(pw, a.chrome)
        for name, w, h in SIZES:
            pg = br.new_page(viewport={'width': w, 'height': h})
            pg.on('console', lambda m, n=name: errs.append('%s: %s' % (n, m.text)) if m.type == 'error' and not NET.search(m.text) else None)
            pg.on('pageerror', lambda e, n=name: errs.append('%s: page error %s' % (n, e)))
            pg.goto(root + PAGE); pg.wait_for_function('window.__wm', timeout=30000); ready(pg)
            pg.evaluate('__wm.begin()'); pg.wait_for_timeout(500)
            pg.evaluate("__wm.setTime(__wm.battle.time('-0215-08-02'))"); pg.wait_for_timeout(1500)
            for v, spec in VIEWS.items():
                if spec: pg.evaluate("__wm.mv.map.jumpTo({center:%s,zoom:%s})" % (json.dumps(spec[0]), spec[1] if name == 'desktop' else spec[2]))
                pg.wait_for_timeout(2500)
                pg.screenshot(path=os.path.join(a.out, '%s-%s.png' % (name, v)))
                if v == '1-whole':
                    o = pg.inner_html('#ov')
                    for want in ('Carthago', 'Roma', 'Placentia'):
                        if want not in o: bad.append('%s: %r not named on the whole map in 216 BCE' % (name, want))
            # the names, in their three modes, on Sicily
            pg.evaluate("__wm.mv.map.jumpTo({center:[13.2,37.9],zoom:%s})" % (8.0 if name == 'desktop' else 7.2)); pg.wait_for_timeout(1500)
            seen = {}
            for mode in ('ancient', 'modern', 'both'):
                pg.evaluate("document.getElementById('pn-%s').click()" % mode); pg.wait_for_timeout(900); o = pg.inner_html('#ov')
                seen[mode] = ('Lilybaeum' in o, 'Marsala' in o)
                pg.screenshot(path=os.path.join(a.out, '%s-4-names-%s.png' % (name, mode)))
            if seen != {'ancient': (True, False), 'modern': (False, True), 'both': (True, True)}: bad.append('%s: names by mode %r' % (name, seen))
            # the map follows the clock: Italy in 256, 216 and 147 BCE; Carthage's harbours in 216 and 147
            pg.evaluate("__wm.mv.map.fitBounds([[8.6,40.8],[16.2,46.2]],{animate:false})")
            for y, d in (('256', '-0255-06-01'), ('216', '-0215-08-02'), ('147', '-0146-06-01')):
                pg.evaluate("__wm.setTime(__wm.battle.time('%s'))" % d); pg.wait_for_timeout(1500)
                o = pg.inner_html('#ov'); has = {'Placentia': 'Placentia' in o, 'Aquileia': 'Aquileia' in o}
                want = {'256': {'Placentia': False, 'Aquileia': False}, '216': {'Placentia': True, 'Aquileia': False}, '147': {'Placentia': True, 'Aquileia': True}}[y]
                if has != want: bad.append('%s: in %s BCE the colonies show %r (want %r)' % (name, y, has, want))
                roads = pg.evaluate("__wm.mv.map.queryRenderedFeatures({layers:['rc-med-ancient-roadedge']}).map(function(f){return f.properties.id})")
                fl = 'MED-ROAD-FLAMINIA' in roads; ae = 'MED-ROAD-AEMILIA' in roads
                wantr = {'256': (False, False), '216': (True, False), '147': (True, True)}[y]
                if (fl, ae) != wantr: bad.append('%s: in %s BCE Flaminia/Aemilia drawn %r (want %r)' % (name, y, (fl, ae), wantr))
                pg.screenshot(path=os.path.join(a.out, '%s-5-italy-%s-BCE.png' % (name, y)))
            pg.evaluate("__wm.mv.map.jumpTo({center:[10.325,36.844],zoom:%s})" % (14.2 if name == 'desktop' else 13.6))
            for y, d in (('216', '-0215-08-02'), ('147', '-0146-06-01')):
                pg.evaluate("__wm.setTime(__wm.battle.time('%s'))" % d); pg.wait_for_timeout(1800)
                hb = pg.evaluate("__wm.mv.map.queryRenderedFeatures({layers:['rc-med-ancient-water']}).map(function(f){return f.properties.id}).filter(function(i){return /CARTH/.test(i)})")
                if bool(hb) != (y == '147'): bad.append('%s: Carthage\'s harbours in %s BCE: %r' % (name, y, hb))
                pg.screenshot(path=os.path.join(a.out, '%s-6-carthage-harbours-%s-BCE.png' % (name, y)))
            # the map details (the i button): the reconstruction, every layer with its source, the relief's credit
            pg.evaluate("__wm.mv.map.fitBounds([[-7.5,33],[23.5,46.5]],{animate:false})"); pg.wait_for_timeout(800)
            pg.click('#binfo'); pg.wait_for_timeout(1200); txt = pg.inner_text('body')
            for want in ('WarMapper reconstruction', 'Natural Earth', 'Pleiades', 'Sea lanes'):
                if want not in txt: bad.append('%s: %r not in the map details' % (name, want))
            pg.screenshot(path=os.path.join(a.out, '%s-7-map-details.png' % name), full_page=True)
            pg.close()
        br.close()


def load(a, root):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as pw:
        br = browser(pw, a.chrome)
        for name, w, h in SIZES:
            for run in range(a.runs):
                ctx = br.new_context(viewport={'width': w, 'height': h}); pg = ctx.new_page(); cdp = ctx.new_cdp_session(pg)
                cdp.send('Network.enable'); cdp.send('Network.setCacheDisabled', {'cacheDisabled': True})
                if name == 'phone':
                    cdp.send('Network.emulateNetworkConditions', {'offline': False, 'latency': 40, 'downloadThroughput': 9e6 / 8, 'uploadThroughput': 2e6 / 8})
                    cdp.send('Emulation.setCPUThrottlingRate', {'rate': 4})
                got = {'bytes': 0, 'tiles': 0, 'tile_bytes': 0}; urls = {}
                cdp.on('Network.responseReceived', lambda e: urls.__setitem__(e['requestId'], e['response']['url']))
                def fin(e):
                    got['bytes'] += e.get('encodedDataLength', 0)
                    if 'elevation-tiles' in urls.get(e['requestId'], ''): got['tiles'] += 1; got['tile_bytes'] += e.get('encodedDataLength', 0)
                cdp.on('Network.loadingFinished', fin)
                t0 = time.time(); pg.goto(root + PAGE); pg.wait_for_function('window.__wm', timeout=120000); ready(pg, 180000); t1 = time.time() - t0
                heap = pg.evaluate('performance.memory ? performance.memory.usedJSHeapSize : 0')
                print('%s run %d: relief in %.1f s; %.1f MB downloaded (%d elevation tiles, %.1f MB); JS heap %.0f MB' % (name, run + 1, t1, got['bytes'] / 1e6, got['tiles'], got['tile_bytes'] / 1e6, heap / 1e6))
                ctx.close()
        br.close()


def main(argv):
    ap = argparse.ArgumentParser(); ap.add_argument('what', choices=['shots', 'load']); ap.add_argument('--out', default=os.path.expanduser('~/med-shots'))
    ap.add_argument('--chrome', default=None); ap.add_argument('--runs', type=int, default=1)
    a = ap.parse_args(argv); os.makedirs(a.out, exist_ok=True)
    root = serve(); bad = []; errs = []
    if a.what == 'shots': shots(a, root, bad, errs)
    else: load(a, root)
    for e in errs: bad.append(e)
    for b in bad: print('  FAIL', b)
    if a.what == 'shots': print('med-ancient preview: %s' % ('as designed' if not bad else '%d problem(s)' % len(bad)))
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
