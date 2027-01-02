"""Chapter 2 of the Punic Wars in a browser (1 Dec 2026, Session 12 of claude/punic-wars-prompt.md): every section built so far.

  python3 tests/orientation/check_punic_ch2.py --out DIR            the checks, with pictures at phone and desktop widths (DIR outside the repo)
  python3 tests/orientation/check_punic_ch2.py --out DIR --time     also play each section from start to end and time it (several minutes)

For each section built: at the end, the closing summary, its bridge ("What came next") and a Next button (SR-35); no hour and no weekday;
no page errors. For each disputed reading (SR-48): the map zoomed out to show the adopted place and the reading's dagger together, the dagger
and its name on the map, the reading in the pane's table, and a picture of it. The sections not built yet are skipped and listed.
"""
import argparse, json, os, re, sys, time
import os, sys; sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); import fonts_ready  # noqa: E402,F401  every page opened here waits for its fonts
import catalog_pages  # noqa: E402
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from check_page import serve

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.append(os.path.join(ROOT, 'tools')); import reader_words  # noqa: E402
WEEKDAY = re.compile(r'\b(Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|Sunday)\b')



# 21 Dec 2026 (the check diet): since pull request 220 (19 Dec) every page opens with the text pane hidden (Morgan's rule for every view). These
# checks read the closing summary, the bridge and the links in the pane, so they open the page as a reader who keeps the text shown (the same
# setting the player remembers for that reader). The rule they check is unchanged.
KEEP_PANE = "Storage.prototype.getItem=(g=>function(k){return /\\.pane$/.test(k)?'1':g.call(this,k)})(Storage.prototype.getItem)"

def chain():
    return catalog_pages.chapter('punic-2')


def main(argv):
    ap = argparse.ArgumentParser(); ap.add_argument('--out', default=os.path.expanduser('~/punic-ch2-shots')); ap.add_argument('--time', action='store_true')
    ap.add_argument('--only', default=None); a = ap.parse_args(argv); os.makedirs(a.out, exist_ok=True)
    from playwright.sync_api import sync_playwright
    root = serve(); bad = []; errs = []; times = {}; skipped = []; alts = 0
    built = [pb for pb in chain() if os.path.exists(os.path.join(ROOT, 'playbacks', pb, 'battle.json'))]
    skipped = [pb for pb in chain() if pb not in built]
    if a.only: built = [pb for pb in built if pb in a.only.split(',')]
    with sync_playwright() as pw:
        br = pw.chromium.launch(args=['--use-gl=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        for pb in built:
            b = json.load(open(os.path.join(ROOT, 'playbacks', pb, 'battle.json'), encoding='utf-8'))
            for name, (w, h) in (('desktop', (1440, 900)), ('phone', (390, 844))):
                tag = '%s %s' % (pb, name)
                pg = br.new_page(viewport={'width': w, 'height': h}); pg.on('pageerror', lambda e, t=tag: errs.append('%s: %s' % (t, e)))
                pg.add_init_script(KEEP_PANE); pg.goto(root + 'playbacks/%s/index.html' % pb); pg.wait_for_function('window.__wm', timeout=90000); pg.wait_for_timeout(3000)
                pg.evaluate('__wm.begin&&__wm.begin()'); pg.evaluate("__wm.setTime(__wm.battle.time('%s'))" % b['time']['end']); pg.wait_for_timeout(3500)
                body = pg.inner_text('body'); end = [x for x in b.get('summaries', []) if x['kind'] == 'end']
                if w > 700:
                    if not end or end[0]['title'] not in body: bad.append('%s: the closing summary is not in the pane at the end' % tag)
                    if 'What came next' not in body: bad.append('%s: no bridge ("What came next") at the end' % tag)
                    if not [x for x in b.get('links', []) if x['kind'] == 'next']: bad.append('%s: no Next link' % tag)
                    if b.get('alternatives') and 'Disputed ground: other readings' not in pg.inner_html('body'): bad.append('%s: no table of the other readings' % tag)
                if re.search(r'\b\d{1,2}:\d\d\b', pg.inner_text('#when') if pg.query_selector('#when') else ''): bad.append('%s: an hour under the clock' % tag)
                if WEEKDAY.search(body): bad.append('%s: a weekday on the page' % tag)
                pg.screenshot(path=os.path.join(a.out, '%s-%s-end.png' % (pb, name)))
                # every other reading: the adopted place and the dagger in one view
                o = b['view']['origin']
                words = reader_words.page_pairs(ROOT, pb)   # D-382 (1 Jan 2027): a label on the map is written without its historians
                pg.evaluate("(()=>{var x=document.getElementById('bFollow');if(x&&x.getAttribute('aria-pressed')==='true')x.click()})()")   # the camera stays where it is put
                for alt in b.get('alternatives', []):
                    if alt.get('from'):   # C-4 (6 Dec 2026): a reading shown only between two dates (2a's prologue, 237 to 221) is looked for then, not at the end
                        pg.evaluate("__wm.setTime(__wm.battle.time('%s'))" % alt['from']); pg.wait_for_timeout(1500)
                    for i, r in enumerate(alt['readings']):
                        k = r.get('mark') or (r['at'][len(r['at']) >> 1] if r.get('at') else None)
                        if not k: continue
                        lo0, lo1 = min(o[0], k[0]), max(o[0], k[0]); la0, la1 = min(o[1], k[1]), max(o[1], k[1])
                        pg.evaluate('__wm.mv.map.fitBounds([[%f,%f],[%f,%f]],{padding:%d,duration:0,maxZoom:10})' % (lo0, la0, lo1, la1, 60 if w < 700 else 140))
                        pg.wait_for_timeout(1800); ov = pg.inner_html('#ov')
                        if 'class="alts"' not in ov or '†' not in ov: bad.append('%s: %s %s: no dagger on the map' % (tag, alt['id'], r.get('label')))
                        elif r.get('label') and w > 700 and (reader_words.on_map(r['label'], words).replace('&', '&amp;') not in ov): bad.append('%s: %s: the dagger has no name (%s)' % (tag, alt['id'], r['label']))
                        pg.screenshot(path=os.path.join(a.out, '%s-%s-alt-%s-%d.png' % (pb, name, alt['id'], i + 1))); alts += 1
                if a.time and w > 700:
                    pg.close(); pg = br.new_page(viewport={'width': w, 'height': h}); pg.add_init_script(KEEP_PANE); pg.goto(root + 'playbacks/%s/index.html' % pb)
                    pg.wait_for_function('window.__wm', timeout=90000); pg.wait_for_timeout(5000)
                    end_t = pg.evaluate("__wm.battle.time('%s')" % b['time']['end'])
                    pg.evaluate('()=>{window.__T=[];window.__wmProbe=function(f){window.__T.push(f.t)}}')
                    pg.click('#play'); t0 = time.time(); last = None
                    while time.time() - t0 < 900:
                        pg.wait_for_timeout(1000)
                        st = pg.evaluate('()=>[window.__T.length?window.__T[window.__T.length-1]:0,document.documentElement.classList.contains("wm-playing")]')
                        if st[0] >= end_t - 0.2 and not st[1]: break
                        if not st[1] and last is not None and st[0] == last: bad.append('%s: playing stopped before the end, at %s' % (tag, st[0])); break
                        last = st[0]
                    times[pb] = round(time.time() - t0); print('  played %-20s %4d s' % (pb, times[pb]), flush=True)
                pg.close()
        br.close()
    for e in errs: print('  FAIL page error', e)
    for x in bad: print('  FAIL', x)
    print('  disputed readings pictured: %d' % alts)
    if skipped: print('  not built yet: %s' % ', '.join(skipped))
    if times:
        for k, v in times.items(): print('  play time %-20s %4d s' % (k, v))
        print('  the sections built: %d s (%.1f min)' % (sum(times.values()), sum(times.values()) / 60))
    print('Chapter 2 in the browser: %s' % ('all kept' if not bad and not errs else '%d failed' % (len(bad) + len(errs))))
    return 1 if bad or errs else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
