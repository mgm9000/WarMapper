"""Open the three sea battles of the First Punic War in a browser and check what they show (30 Nov 2026, Session 6 of
claude/punic-wars-prompt.md): the clock counts phases and reads "Phase n of N"; no hour is shown anywhere on the page (SR-45); the date is
printed as closely as the sources give it and no closer (SR-44: "260 BCE", "summer 256 BCE", "10 Mar 241 BCE" with the calendar note);
the pane says what each phase rests on; both sides are on the map in every phase; no page errors. Pictures at phone and desktop widths
go to --out (outside the repo: they carry map tiles).

  python3 tests/orientation/check_punic_battles.py --out DIR
"""
import argparse, json, os, re, sys
import os, sys; sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); import fonts_ready  # noqa: E402,F401  every page opened here waits for its fonts
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from check_page import serve, NET, SIZES

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
MON = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
def phase_date(ph):
    """The date a phase with a date of its own prints (time.phases[].date: first, precision, season), as the player prints it; None for a phase
    that shows the playback's one date."""
    d = ph.get('date')
    if not d or not d.get('first'): return None
    f = d['first']; y = int(f[:5]); yr = '%d BCE' % (1 - y) if y <= 0 else str(y); pr = d.get('precision') or 'day'
    if pr == 'year': return yr
    if pr == 'season': return '%s %s' % (d.get('season'), yr)
    if pr == 'month': return '%s %s' % (MON[int(f[6:8]) - 1], yr)
    return '%d %s %s' % (int(f[9:11]), MON[int(f[6:8]) - 1], yr)


WANT = {'mylae': ('260 BCE', None), 'ecnomus': ('summer 256 BCE', None), 'aegates': ('10 Mar 241 BCE', 'Roman calendar')}
HOUR = re.compile(r'\b\d{1,2}:\d\d\b')


def main(argv):
    ap = argparse.ArgumentParser(); ap.add_argument('--out', default=os.path.expanduser('~/punic-battle-shots')); ap.add_argument('--chrome', default=None); ap.add_argument('--only', help='one or more of its battles (comma-separated)')
    a = ap.parse_args(argv); only = a.only.split(',') if a.only else list(WANT); os.makedirs(a.out, exist_ok=True)
    from playwright.sync_api import sync_playwright
    root = serve(); bad = []; errs = []
    proxy = os.environ.get('HTTPS_PROXY') or os.environ.get('https_proxy')
    with sync_playwright() as pw:
        exe = a.chrome or next((p for p in ('/usr/bin/google-chrome', '/usr/bin/chromium', '/usr/bin/chromium-browser') if os.path.exists(p)), None)
        args = ['--use-gl=swiftshader', '--enable-webgl', '--ignore-gpu-blocklist'] + (['--proxy-server=' + proxy, '--proxy-bypass-list=127.0.0.1;localhost'] if proxy else [])
        br = pw.chromium.launch(executable_path=exe, args=args) if exe else pw.chromium.launch(args=args)
        for pb, (date0, note) in ((k, WANT[k]) for k in only):
            b = json.load(open(os.path.join(ROOT, 'playbacks', pb, 'battle.json'), encoding='utf-8')); phases = b['time']['phases']; sides = {u['id']: u['side'] for u in b['units']}
            for name, w, h in SIZES:
                pg = br.new_page(viewport={'width': w, 'height': h}); tag = '%s %s' % (pb, name)
                pg.on('console', lambda m, n=tag: errs.append('%s: %s' % (n, m.text)) if m.type == 'error' and not NET.search(m.text) else None)
                pg.on('pageerror', lambda e, n=tag: errs.append('%s: page error %s' % (n, e)))
                seen = []; pg.expose_function('__wmProbe', lambda d: seen.append(d))
                pg.goto(root + 'playbacks/%s/index.html' % pb); pg.wait_for_function('window.__wm', timeout=30000); pg.wait_for_timeout(2500)
                pg.screenshot(path=os.path.join(a.out, '%s-%s-0-opening.png' % (pb, name)))
                pg.evaluate('__wm.begin()')   # leave the opening: the units come onto the map when the battle starts
                for i, ph in enumerate(phases):
                    date = phase_date(ph) or date0   # N-8 (10 Dec 2026): a phase with a date of its own (Trasimene's march, as the siege's phases) prints that date
                    pg.evaluate("__wm.setTime(__wm.battle.time('%s')+%d)" % (ph['from'], 20)); pg.wait_for_timeout(17000 if i == 0 else 6000)   # the camera eases in from the regional map, then glides from phase to phase
                    clock = pg.inner_text('#clock'); want = 'Phase %d of %d' % (i + 1, len(phases))
                    if clock.strip() != want: bad.append('%s: the clock reads %r in phase %d (want %r)' % (tag, clock, i + 1, want))
                    body = pg.inner_text('body'); hrs = HOUR.findall(body)
                    if hrs: bad.append('%s, phase %d: an hour is shown (%s)' % (tag, i + 1, ', '.join(sorted(set(hrs))[:4])))
                    panel = (pg.inner_text('#panel') if pg.query_selector('#panel') else body).lower(); low = lambda x: x.lower()   # the pane's small headings are set in capitals by the style sheet
                    if w > 700:
                        if low(date) not in panel: bad.append('%s, phase %d: the date %r is not in the pane' % (tag, i + 1, date))
                        if 'what this rests on' not in panel: bad.append('%s, phase %d: the pane does not say what the phase rests on' % (tag, i + 1))
                        if note and low(note) not in panel: bad.append('%s, phase %d: no %r beside the date' % (tag, i + 1, note))
                        if low(ph['title']) not in panel: bad.append('%s, phase %d: the phase title is not in the pane' % (tag, i + 1))
                    tip = pg.get_attribute('#clock', 'title') or ''
                    if tip != date: bad.append('%s, phase %d: the clock\'s tooltip reads %r (want %r)' % (tag, i + 1, tip, date))
                    drawn = {sides.get(t['unit']) for t in b['tracks'] for u in (seen[-1]['units'] if seen else []) if u['id'] == t['id'] or t['id'] in (u.get('lv') or [])}   # SR-69: a side folded into its army's mark is drawn
                    drawn |= set(seen[-1].get('groups') or []) if seen else set()   # N-6 (9 Dec 2026): a side drawn as its one group mark, zoomed right out (playback.groups), is drawn; its side is the group's code
                    drawn = {('PUN-' + d if d in ('ROM', 'CAR') else d) for d in drawn if d}
                    if len(drawn) < 2: bad.append('%s, phase %d: only %d side(s) drawn (SR-10)' % (tag, i + 1, len(drawn)))
                    pg.screenshot(path=os.path.join(a.out, '%s-%s-%d.png' % (pb, name, i + 1)))
                for bad_date in ('1 January', '1 June', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday'):
                    if bad_date in pg.inner_text('body'): bad.append('%s: %r on the page (a date closer than the sources give, or a weekday)' % (tag, bad_date))
                pg.close()
        br.close()
    for e in errs: print('  FAIL page error', e)
    for x in bad: print('  FAIL', x)
    print('Punic battles in the browser: %s' % ('all kept' if not bad and not errs else '%d failed' % (len(bad) + len(errs))))
    return 1 if bad or errs else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
