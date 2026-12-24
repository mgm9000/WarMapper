"""Open the Siege of Carthage in a browser and check what it shows (2 Dec 2026, Session 14 of claude/punic-wars-prompt.md). The checks of the
other Punic Wars battles (tests/orientation/check_punic_battles.py): the clock counts phases, no hour is shown anywhere (SR-45), the pane says
what each phase rests on, both sides are on the map in every phase, no page errors. And what is new with the siege:

  - each phase prints its OWN date as closely as the sources give it and no closer (SR-44): "spring 147 BCE", "147 BCE", "summer 147 BCE",
    "winter 147/146 BCE", "spring 146 BCE";
  - the works of the siege come onto the map in their phases (SR-31 on a phase clock): none in phase 2, Scipio's lines by the end of phase 3,
    the mole growing through phase 4 and whole in phase 6, the new channel from phase 5, the brick wall from phase 8.

  - in phase 8 both sides have a mark at Nepheris, where it is fought, at every width (D-423 (c), 24 Dec 2026: a phone drew one mark a side at the
    middle of its bodies, by the lake and in the gulf). A side drawn as its one group mark (playback.groups) is not counted as drawn here.

Pictures at phone and desktop widths go to --out (outside the repo: they carry map tiles).

  python3 tests/orientation/check_punic_siege.py --out DIR
"""
import argparse, json, os, re, sys
import os, sys; sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); import fonts_ready  # noqa: E402,F401  every page opened here waits for its fonts
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from check_page import serve, NET, SIZES

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PB = 'carthage-siege'
DATES = ['spring 147 BCE', 'spring 147 BCE', '147 BCE', '147 BCE', 'summer 147 BCE', 'summer 147 BCE', 'summer 147 BCE', 'winter 147/146 BCE',
         'spring 146 BCE', 'spring 146 BCE', 'spring 146 BCE', 'spring 146 BCE', 'spring 146 BCE']
NOTE = 'Roman calendar'
HOUR = re.compile(r'\b\d{1,2}:\d\d\b')
# works on the map at the END of a phase: {phase: (ids that must be drawn, ids that must not be)}
WORKS = {2: ([], ['CAR-LINE-FRONT', 'CAR-MOLE-01', 'CAR-NEWCUT', 'CAR-BRICKWALL']), 3: (['CAR-LINE-FRONT', 'CAR-LINE-REAR', 'CAR-LINE-TOWER'], ['CAR-MOLE-01']),
         4: (['CAR-MOLE-01', 'CAR-MOLE-07'], ['CAR-MOLE-10', 'CAR-NEWCUT']), 6: (['CAR-MOLE-10', 'CAR-NEWCUT'], ['CAR-BRICKWALL']), 8: (['CAR-BRICKWALL', 'CAR-WALL-LAND'], [])}
SHOWN = """(() => { const m = __wm.mv.map, out = {}; for (const l of m.getStyle().layers) { if (!l.id.startsWith('rc-carthage-146')) continue;
  for (const f of m.querySourceFeatures(l.source, {filter: l.filter})) out[f.properties.id] = 1; } return Object.keys(out); })()"""


def main(argv):
    ap = argparse.ArgumentParser(); ap.add_argument('--out', default=os.path.expanduser('~/punic-siege-shots')); ap.add_argument('--chrome', default=None); ap.add_argument('--only', default=None)
    a = ap.parse_args(argv); os.makedirs(a.out, exist_ok=True)
    from playwright.sync_api import sync_playwright
    root = serve(); bad = []; errs = []
    proxy = os.environ.get('HTTPS_PROXY') or os.environ.get('https_proxy')
    b = json.load(open(os.path.join(ROOT, 'playbacks', PB, 'battle.json'), encoding='utf-8')); phases = b['time']['phases']; sides = {u['id']: u['side'] for u in b['units']}
    if len(phases) != len(DATES): bad.append('%d phases in the file, %d dates expected' % (len(phases), len(DATES)))
    with sync_playwright() as pw:
        exe = a.chrome or next((p for p in ('/usr/bin/google-chrome', '/usr/bin/chromium', '/usr/bin/chromium-browser') if os.path.exists(p)), None)
        args = ['--use-gl=swiftshader', '--enable-webgl', '--ignore-gpu-blocklist'] + (['--proxy-server=' + proxy, '--proxy-bypass-list=127.0.0.1;localhost'] if proxy else [])
        br = pw.chromium.launch(executable_path=exe, args=args) if exe else pw.chromium.launch(args=args)
        for name, w, h in SIZES:
            if a.only and a.only != name: continue
            pg = br.new_page(viewport={'width': w, 'height': h}); tag = '%s %s' % (PB, name)
            pg.on('console', lambda m, n=tag: errs.append('%s: %s' % (n, m.text)) if m.type == 'error' and not NET.search(m.text) else None)
            pg.on('pageerror', lambda e, n=tag: errs.append('%s: page error %s' % (n, e)))
            seen = []; pg.expose_function('__wmProbe', lambda d: seen.append(d))
            pg.goto(root + 'playbacks/%s/index.html' % PB); pg.wait_for_function('window.__wm', timeout=30000); pg.wait_for_timeout(2500)
            pg.screenshot(path=os.path.join(a.out, '%s-%s-00-opening.png' % (PB, name)))
            pg.evaluate('__wm.begin()')
            for i, (ph, date) in enumerate(zip(phases, DATES)):
                pg.evaluate("__wm.setTime(__wm.battle.time('%s')+%d)" % (ph['from'], 56)); pg.wait_for_timeout(17000 if i == 0 else 7000)   # near the end of the phase, so its works are up
                clock = pg.inner_text('#clock'); want = 'Phase %d of %d' % (i + 1, len(phases))
                if clock.strip() != want: bad.append('%s: the clock reads %r in phase %d (want %r)' % (tag, clock, i + 1, want))
                body = pg.inner_text('body'); hrs = HOUR.findall(body)
                if hrs: bad.append('%s, phase %d: an hour is shown (%s)' % (tag, i + 1, ', '.join(sorted(set(hrs))[:4])))
                panel = (pg.inner_text('#panel') if pg.query_selector('#panel') else body).lower()
                if w > 700:
                    if ('· ' + date).lower() not in panel: bad.append('%s, phase %d: the date %r is not in the pane' % (tag, i + 1, date))
                    if 'what this rests on' not in panel: bad.append('%s, phase %d: the pane does not say what the phase rests on' % (tag, i + 1))
                    if NOTE.lower() not in panel: bad.append('%s, phase %d: no %r beside the date' % (tag, i + 1, NOTE))
                    if ph['title'].lower() not in panel: bad.append('%s, phase %d: the phase title is not in the pane' % (tag, i + 1))
                tip = pg.get_attribute('#clock', 'title') or ''
                if tip != date: bad.append('%s, phase %d: the clock\'s tooltip reads %r (want %r)' % (tag, i + 1, tip, date))
                drawn = {sides.get(t['unit']) for t in b['tracks'] for u in (seen[-1]['units'] if seen else []) if u['id'] == t['id'] or t['id'] in (u.get('lv') or [])}   # SR-69: a side folded into its army's mark is drawn
                if len(drawn) < 2: bad.append('%s, phase %d: only %d side(s) drawn (SR-10)' % (tag, i + 1, len(drawn)))
                if i + 1 == 8:
                    at = next(k['at'][0] for t in b['tracks'] for k in t['steps'] if t['unit'] == 'PW-CA-DI' and k.get('at') and k['show'][0] <= ph['to'] and k['show'][1] >= ph['from'])
                    q = pg.evaluate('(p) => { const c = __wm.mv.map.project(p); return [c.x, c.y]; }', at)
                    by = {u['side'] for u in (seen[-1]['units'] if seen else []) if abs(u['x'] - q[0]) < 60 and abs(u['y'] - q[1]) < 60}
                    if by != {'ROM', 'CAR'}: bad.append('%s, phase 8: at Nepheris only %s drawn' % (tag, sorted(by) or 'nobody'))
                if i + 1 in WORKS:
                    up = set(pg.evaluate(SHOWN)); yes, no = WORKS[i + 1]
                    for f in yes:
                        if f not in up: bad.append('%s, end of phase %d: %s is not on the map' % (tag, i + 1, f))
                    for f in no:
                        if f in up: bad.append('%s, end of phase %d: %s is on the map too early' % (tag, i + 1, f))
                pg.screenshot(path=os.path.join(a.out, '%s-%s-%02d.png' % (PB, name, i + 1)))
            for bad_date in ('1 March', '1 Mar', '1 June', '1 Dec', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday'):
                if re.search(r'\b%s\b' % bad_date, pg.inner_text('body')): bad.append('%s: %r on the page (a date closer than the sources give, or a weekday)' % (tag, bad_date))
            pg.close()
        br.close()
    for e in errs: print('  FAIL page error', e)
    for x in bad: print('  FAIL', x)
    print('The Siege of Carthage in the browser: %s' % ('all kept' if not bad and not errs else '%d failed' % (len(bad) + len(errs))))
    return 1 if bad or errs else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
