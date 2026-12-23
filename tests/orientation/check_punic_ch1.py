"""Chapter 1 of the Punic Wars in a browser (1 Dec 2026, Session 7 of claude/punic-wars-prompt.md): the seven sections, read in order.

  python3 tests/orientation/check_punic_ch1.py --out DIR            the checks, with pictures at phone and desktop widths (DIR outside the repo)
  python3 tests/orientation/check_punic_ch1.py --out DIR --time     also play each section from start to end and time it (several minutes)

For each section: nothing drawn on the map before play (SR-02); at the end, the closing summary, its bridge ("What came next") and a Next
button (SR-35), and a way back to the section before; the place names in all three settings (Ancient, Modern, Both) on one view; the storm
icon in the key where a section has a storm; no hour and no weekday anywhere; no page errors.
"""
import argparse, json, os, re, sys, time
import os, sys; sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); import fonts_ready  # noqa: E402,F401  every page opened here waits for its fonts
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from check_page import serve, NET, SIZES

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CHAIN = ['pw1-sicily', 'mylae', 'pw1-fleets', 'ecnomus', 'pw1-africa', 'pw1-lilybaeum', 'aegates']
NAMES = {'pw1-sicily': ('Panormus', 'Palermo', [13.3, 38.1, 7.2]), 'pw1-fleets': ('Panormus', 'Palermo', [13.3, 38.1, 7.2]),
         'pw1-africa': ('Carthago', 'Carthage', [10.3, 36.85, 7.4]), 'pw1-lilybaeum': ('Lilybaeum', 'Marsala', [12.5, 37.9, 7.6])}
STORMS = {'pw1-africa', 'pw1-lilybaeum'}
WEEKDAY = re.compile(r'\b(Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|Sunday)\b')



# 21 Dec 2026 (the check diet): since pull request 220 (19 Dec) every page opens with the text pane hidden (Morgan's rule for every view). These
# checks read the closing summary, the bridge and the links in the pane, so they open the page as a reader who keeps the text shown (the same
# setting the player remembers for that reader). The rule they check is unchanged.
KEEP_PANE = "Storage.prototype.getItem=(g=>function(k){return /\\.pane$/.test(k)?'1':g.call(this,k)})(Storage.prototype.getItem)"

def main(argv):
    ap = argparse.ArgumentParser(); ap.add_argument('--out', default=os.path.expanduser('~/punic-ch1-shots')); ap.add_argument('--time', action='store_true')
    ap.add_argument('--only', default=None); a = ap.parse_args(argv); os.makedirs(a.out, exist_ok=True)
    from playwright.sync_api import sync_playwright
    root = serve(); bad = []; errs = []; times = {}
    proxy = os.environ.get('HTTPS_PROXY') or os.environ.get('https_proxy')
    chain = [x for x in CHAIN if not a.only or x in a.only.split(',')]
    with sync_playwright() as pw:
        exe = next((p for p in ('/usr/bin/google-chrome', '/usr/bin/chromium', '/usr/bin/chromium-browser') if os.path.exists(p)), None)
        args = ['--use-gl=swiftshader', '--enable-unsafe-swiftshader', '--enable-webgl', '--ignore-gpu-blocklist'] + (['--proxy-server=' + proxy, '--proxy-bypass-list=127.0.0.1;localhost'] if proxy else [])
        br = pw.chromium.launch(executable_path=exe, args=args) if exe else pw.chromium.launch(args=args)
        for pb in chain:
            b = json.load(open(os.path.join(ROOT, 'playbacks', pb, 'battle.json'), encoding='utf-8')); ori = (b.get('playback') or {}).get('style') == 'orientation'
            for name, w, h in SIZES:
                tag = '%s %s' % (pb, name); pg = br.new_page(viewport={'width': w, 'height': h})
                pg.on('console', lambda m, n=tag: errs.append('%s: %s' % (n, m.text)) if m.type == 'error' and not NET.search(m.text) else None)
                pg.on('pageerror', lambda e, n=tag: errs.append('%s: page error %s' % (n, e)))
                pg.add_init_script(KEEP_PANE); pg.goto(root + 'playbacks/%s/index.html' % pb); pg.wait_for_function('window.__wm', timeout=60000); pg.wait_for_timeout(3000)
                if ori and pg.evaluate('__wm.orientation.shown().length'): bad.append('%s: clashes drawn before play (SR-02)' % tag)
                pg.screenshot(path=os.path.join(a.out, '%s-%s-0-opening.png' % (pb, name)))
                if ori:   # the middle: forces and clashes on the map, the names in all three settings
                    mid = "(__wm.battle.time('%s')+__wm.battle.time('%s'))/2" % (b['time']['start'], b['time']['end'])
                    pg.evaluate('__wm.begin&&__wm.begin()'); pg.evaluate('__wm.setTime(%s)' % mid); pg.wait_for_timeout(2500)
                    pg.screenshot(path=os.path.join(a.out, '%s-%s-1-middle.png' % (pb, name)))
                    if pb in NAMES and w > 700:
                        anc, mod, (lon, lat, z) = NAMES[pb]
                        pg.evaluate("(()=>{var x=document.getElementById('bFollow');if(x&&x.getAttribute('aria-pressed')==='true')x.click()})()")   # R-9 (4 Dec 2026): a camera plan would carry the map off the place; the camera stays where it is put, as in check_punic_ch2
                        pg.evaluate('__wm.mv.map.jumpTo({center:[%f,%f],zoom:%f})' % (lon, lat, z)); seen = {}
                        pg.evaluate('__wm.setUnits(false)'); pg.wait_for_timeout(1500)   # the names alone: since R-2 (4 Dec 2026) forces stay on the map and a faded one can take a name's room
                        for mode in ('ancient', 'modern', 'both'):
                            pg.evaluate("document.getElementById('pn-%s').click()" % mode); pg.wait_for_timeout(900); o = pg.inner_html('#ov')
                            seen[mode] = (anc in o, mod in o)
                            pg.screenshot(path=os.path.join(a.out, '%s-%s-names-%s.png' % (pb, name, mode)))
                        pg.evaluate('__wm.setUnits(true)')
                        if seen != {'ancient': (True, False), 'modern': (False, True), 'both': (True, True)}: bad.append('%s: place names by setting %r (%s / %s)' % (tag, seen, anc, mod))
                        pg.evaluate("document.getElementById('pn-both').click()")
                # the end: the closing summary, its bridge, Next, and the way back
                pg.evaluate('__wm.begin&&__wm.begin()'); pg.evaluate("__wm.setTime(__wm.battle.time('%s'))" % b['time']['end']); pg.wait_for_timeout(3500)
                body = pg.inner_text('body')
                end = [x for x in b.get('summaries', []) if x['kind'] == 'end']
                if w > 700:
                    if not end or end[0]['title'] not in body: bad.append('%s: the closing summary is not in the pane at the end' % tag)
                    if 'What came next' not in body: bad.append('%s: no bridge ("What came next") at the end' % tag)
                    nx = [x for x in b.get('links', []) if x['kind'] == 'next']
                    if not nx: bad.append('%s: no Next link' % tag)
                    if CHAIN.index(pb) > 0 and 'before this, in the chapter' not in body.lower(): bad.append('%s: no way back to the section before' % tag)
                    if pb in STORMS and 'Ships lost in a storm' not in body: bad.append('%s: the storm is not in the key' % tag)
                if re.search(r'\b\d{1,2}:\d\d\b', pg.inner_text('#when') if pg.query_selector('#when') else ''): bad.append('%s: an hour under the clock' % tag)
                if WEEKDAY.search(body): bad.append('%s: a weekday on the page' % tag)
                pg.screenshot(path=os.path.join(a.out, '%s-%s-2-end.png' % (pb, name)))
                if a.time and w > 700:   # play from the start to the end, and time it
                    for tries in (1, 2):   # a reload after a long session can miss the map's load event once
                        pg.close(); pg = br.new_page(viewport={'width': w, 'height': h}); pg.add_init_script(KEEP_PANE); pg.goto(root + 'playbacks/%s/index.html' % pb)
                        try: pg.wait_for_function('window.__wm', timeout=90000); break   # a battle's regional relief keeps loading tiles, so map.loaded() can stay false
                        except Exception:
                            if tries == 2: raise
                    pg.wait_for_timeout(5000)
                    end_t = pg.evaluate("__wm.battle.time('%s')" % b['time']['end'])
                    pg.evaluate('()=>{window.__T=[];window.__wmProbe=function(f){window.__T.push(f.t)}}')
                    pg.click('#play'); t0 = time.time(); last = None
                    while time.time() - t0 < 900:
                        pg.wait_for_timeout(1000)
                        st = pg.evaluate('()=>[window.__T.length?window.__T[window.__T.length-1]:0,document.documentElement.classList.contains("wm-playing")]')
                        if st[0] >= end_t - 0.2 and not st[1]: break
                        if not st[1] and last is not None and st[0] == last:   # a stop that waits for a click (none expected: SR-30)
                            bad.append('%s: playing stopped before the end, at %s' % (tag, st[0])); break
                        last = st[0]
                    times[pb] = round(time.time() - t0); print('  played %-15s %4d s' % (pb, times[pb]), flush=True)
                    pg.screenshot(path=os.path.join(a.out, '%s-%s-3-played.png' % (pb, name)))
                pg.close()
        br.close()
    for e in errs: print('  FAIL page error', e)
    for x in bad: print('  FAIL', x)
    if times:
        for k, v in times.items(): print('  play time %-15s %4d s' % (k, v))
        print('  the chapter: %d s (%.1f min)' % (sum(times.values()), sum(times.values()) / 60))
    print('Chapter 1 in the browser: %s' % ('all kept' if not bad and not errs else '%d failed' % (len(bad) + len(errs))))
    return 1 if bad or errs else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
