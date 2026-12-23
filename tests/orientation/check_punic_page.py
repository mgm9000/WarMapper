"""Open the ancient-world test pages in a browser and check what they show (30 Nov 2026, Session 1 of claude/punic-wars-prompt.md):
dates in BCE at the sources' precision and with no weekday, the phase clock, the place-names mode in its three settings, the other
readings on the map, and no page errors. Pictures at phone and desktop widths go to --out (outside the repo: they carry map tiles).

  python3 tests/orientation/make_punic_demo.py               first: write the test pages
  python3 tests/orientation/check_punic_page.py --out DIR     then: check them
"""
import argparse, os, re, sys
import os, sys; sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); import fonts_ready  # noqa: E402,F401  every page opened here waits for its fonts
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from check_page import serve, NET, SIZES

CAMP, BAT = 'tests/orientation/demo-punic-campaign/index.html', 'tests/orientation/demo-punic-battle/index.html'



# 21 Dec 2026 (the check diet): since pull request 220 (19 Dec) every page opens with the text pane hidden (Morgan's rule for every view). This
# check reads the other readings in the pane, so it opens the page as a reader who keeps the text shown. The rule it checks is unchanged.
KEEP_PANE = "Storage.prototype.getItem=(g=>function(k){return /\\.pane$/.test(k)?'1':g.call(this,k)})(Storage.prototype.getItem)"

def main(argv):
    ap = argparse.ArgumentParser(); ap.add_argument('--out', default=os.path.expanduser('~/punic-shots')); ap.add_argument('--chrome', default=None)
    a = ap.parse_args(argv); os.makedirs(a.out, exist_ok=True)
    from playwright.sync_api import sync_playwright
    root = serve(); bad = []; errs = []
    proxy = os.environ.get('HTTPS_PROXY') or os.environ.get('https_proxy')
    with sync_playwright() as pw:
        exe = a.chrome or next((p for p in ('/usr/bin/google-chrome', '/usr/bin/chromium', '/usr/bin/chromium-browser') if os.path.exists(p)), None)
        args = ['--use-gl=swiftshader', '--enable-webgl', '--ignore-gpu-blocklist'] + (['--proxy-server=' + proxy, '--proxy-bypass-list=127.0.0.1;localhost'] if proxy else [])
        br = pw.chromium.launch(executable_path=exe, args=args) if exe else pw.chromium.launch(args=args)
        for name, w, h in SIZES:
            pg = br.new_page(viewport={'width': w, 'height': h})
            pg.on('console', lambda m, n=name: errs.append('%s: %s' % (n, m.text)) if m.type == 'error' and not NET.search(m.text) else None)
            pg.on('pageerror', lambda e, n=name: errs.append('%s: page error %s' % (n, e)))
            # the campaign
            pg.add_init_script(KEEP_PANE); pg.goto(root + CAMP); pg.wait_for_function('window.__wm && window.__wm.orientation', timeout=30000); pg.wait_for_timeout(1500)
            pg.screenshot(path=os.path.join(a.out, '%s-campaign-1-opening.png' % name))
            pg.evaluate("__wm.setTime(__wm.battle.time('-0255-06-18'))"); pg.wait_for_timeout(800)
            clock = pg.inner_text('#clock')
            if not re.search(r'256 BCE$', clock): bad.append('%s: campaign clock reads %r (want a date ending "256 BCE")' % (name, clock))
            if re.search(r'day,', pg.inner_text('#when')): bad.append('%s: a weekday on a BCE date: %r' % (name, pg.inner_text('#when')))
            txt = pg.inner_text('body')
            for want in ('summer 256 BCE', '256 BCE'):
                if want not in txt: bad.append('%s: %r not in the page (an event dated at its precision)' % (name, want))
            ov = lambda: pg.inner_html('#ov')
            if 'class="alts"' not in ov() or '†' not in ov(): bad.append('%s: no dagger for the other readings' % name)
            g = re.search(r'class="alts"[^>]*>(.*?)</g>', ov(), re.S)
            if g and '<path' in g.group(1): bad.append('%s: a line drawn for another reading (Morgan: daggers only)' % name)
            if 'Disputed ground: other readings' not in pg.inner_text('body'): bad.append('%s: the other readings are not listed in the pane' % name)
            pg.evaluate("__wm.mv.map.jumpTo({center:[14.2,38.0],zoom:7.2})"); pg.wait_for_timeout(1200)
            seen = {}
            for mode in ('ancient', 'modern', 'both'):
                pg.evaluate("document.getElementById('pn-%s').click()" % mode); pg.wait_for_timeout(700); o = ov()
                seen[mode] = ('Messania' in o, 'Testina' in o)
                pg.screenshot(path=os.path.join(a.out, '%s-campaign-names-%s.png' % (name, mode)))
            if seen != {'ancient': (True, False), 'modern': (False, True), 'both': (True, True)}: bad.append('%s: place names by mode %r' % (name, seen))
            # the battle
            pg.goto('about:blank'); pg.goto(root + BAT); pg.wait_for_function('window.__wm', timeout=30000); pg.wait_for_timeout(1500)
            pg.screenshot(path=os.path.join(a.out, '%s-battle-1-opening.png' % name))
            for ph, at in ((1, '-0215-08-02T00:30'), (3, '-0215-08-02T02:30')):
                pg.evaluate("__wm.setTime(__wm.battle.time('%s'))" % at); pg.wait_for_timeout(600)
                c = pg.inner_text('#clock')
                if c != 'Phase %d of 4' % ph: bad.append('%s: battle clock reads %r (want "Phase %d of 4")' % (name, c, ph))
                if re.search(r'\d\d:\d\d', pg.inner_text('#when')): bad.append('%s: an hour on the phase clock: %r' % (name, pg.inner_text('#when')))
            if (pg.get_attribute('#clock', 'title') or '') != '2 August 216 BCE': bad.append('%s: the battle\'s date reads %r' % (name, pg.get_attribute('#clock', 'title')))
            pg.screenshot(path=os.path.join(a.out, '%s-battle-2-phase3.png' % name))
            pg.close()
        br.close()
    for e in errs: bad.append(e)
    for b in bad: print('  FAIL', b)
    print('ancient-world pages: %s' % ('as designed' if not bad else '%d problem(s)' % len(bad)))
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
