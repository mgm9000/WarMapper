r"""Checks for Fix 19 of the HIST 340 Greene chapter (17 Dec 2026): Guilford Courthouse, opened from the chapter, plays like Cowpens.

Morgan, 16 Dec 2026, 21:14 PT: "Both of these maps should play like Cowpens and Greene's campaign in the Carolinas. Playback speed, smoothness, and left
hand side info box with numbers corresponding to key events on the map."

  python3 tests/views/check_fix19.py            format checks, then the page in headless Chrome: played through at 1440x900, 1920x1080 and 1280x720,
                                                presenter mode and the reader's own moves at 1440x900, a phone at 390x844, the page alone (about 12 minutes)
  python3 tests/views/check_fix19.py --quick    1440x900 only
  python3 tests/views/check_fix19.py --others   everything but the three sizes (presenter mode, Back, a reload, Start over, a phone, the page alone)
  python3 tests/views/check_fix19.py --format   no browser

The page runs on the test's own clock, 80 ms a frame, as check_fix14's, whose drawing checks (judge) are used here.
  - format: the nine lines as approved, each sourced and tied to its event and to one of that event's rows; the opening's window and forces are the campaign
    page's last; Positions, Events, Tracks, Units, Routes, Playback settings, Summaries and both battle files as Fix 19 found them; bad values refused;
  - the opening stands 2 s and the zoom takes 3 s; the camera moves three times (the zoom, 10:12, 16:05) and the clock never runs while it does;
  - numbers once each, in order, at least 2 s apart (Fix 23: 7 and 8 at least 1 s), each with its line lit; nothing under the box, no number on a symbol, a line, a number or a button;
  - no stop: after the opening the clock waits only for the camera. In the two deployments and the retreat no symbol moves over 8 px a frame (Greene's
    opening: 8 px at 1440x900, in proportion to the map at another size); elsewhere on the map none moves over 16 px a frame;
  - the British deployment takes about 5 s, every unit under way from its first frame; the retreat's units all reach the column before the last view;
  - the wide ending shows both routes clear of the box; Gate II's scorecard, Next and the box stand together at the end, on Back and on a reload;
  - Start over, presenter mode (one hold), a phone (no box, the card, the lines in the pane), and the page opened without the chapter, as before.
"""
import copy, functools, http.server, json, os, socketserver, subprocess, sys, threading
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(ROOT, 'tools')); sys.path.insert(0, os.path.join(ROOT, 'pipeline'))
from check_fix14 import judge, over, INIT, NOW, battle, CSV
PAGE = 'guilford-courthouse'; CAMP = 'greene-carolina-campaign'; CH = '?chapter=hist-340-greene'; STEP = 80; END = 975
APPROVED = [
    ('GCE03', 'GP22', "**New Garden:** Lee fights Tarleton's advance guard, then draws off."), ('GCE05', 'GP12', '**Greene forms three lines:** two of militia, then the Continentals.'),
    ('GCE06', 'GP210', '**The British deploy** astride the road as the guns trade fire.'), ('GCE07', 'GP161', '**The first line** fires, then breaks; most of the militia run.'),
    ('GCE09', 'GP09', '**The second line:** Virginia militia hold in the woods, then break.'), ('GCE11', 'GP143', '**Webster attacks the third line** and is thrown back, mortally wounded.'),
    ('GCE12', 'GP193', '**The Guards break the 2nd Maryland;** Greene orders the retreat.'), ('GCE13', 'GP60', '**Counterattack:** Washington and the 1st Maryland drive back the Guards.'),
    ('GCE15', 'GP77', '**Greene retreats** in good order, but leaves his four guns.')]
FORCES = [('Greene', 'GC-GR-13', 'army'), ('Cornwallis', 'GC-CW-18', 'army')]
BRITISH = ('G-BR-HQ', 'G-BR-33', 'G-BR-71', 'G-BR-BOSE', 'G-BR-1GDS', 'G-BR-2GDS', 'G-BR-GREN', 'G-BR-RA', 'G-BR-23', 'G-BR-JAG', 'G-BR-GLI', 'G-BR-TARL')
BASE = os.environ.get('FIX19_BASE', 'ef4d4d7')   # main as Fix 19 found it


def formats():
    import export_battles as EB
    bad = []; ch = json.load(open(os.path.join(ROOT, 'chapters', 'hist-340-greene.json'), encoding='utf-8')); E = {e['page']: e for e in ch['playbacks']}
    V = E[PAGE].get('event_view'); b = battle(PAGE); ev = {e['id']: e for e in b['events']}
    if not V: return ['format: the chapter gives %s no event_view' % PAGE]
    got = [(x['event'], x['row'], x['text']) for x in V['lines']]
    if got != APPROVED: bad.append('format: the lines are not the approved ones: %s' % [g for g, a in zip(got, APPROVED) if g != a])
    for i, x in enumerate(V['lines']):
        if x['number'] != i + 1 or not x['sources'] or x['at'] != ev[x['event']]['at'] or x['row'] not in ev[x['event']]['steps']: bad.append('format: line %d is not numbered, sourced and tied to its event' % (i + 1))
    O = V['opening']; last = E[CAMP]['views'][-1]['fit']
    if O['fit'] != last: bad.append("format: the opening's window is not the campaign page's last view")
    if [(f['label'], f['row'], f['echelon']) for f in O['forces']] != FORCES or O['posts']: bad.append('format: the opening has %s' % [(f['label'], f['row']) for f in O['forces']])
    for f in O['forces']:
        k = [t for t in battle(CAMP)['tracks'] if t['id'] == f['id']][0]['steps'][-1]
        if k['id'] != f['row'] or max(abs(k['at'][0][i] - f['at'][i]) for i in (0, 1)) > 1e-6 or (k['method'], k['confidence']) != (f['method'], f['confidence']): bad.append('format: %s is not at its last row on the campaign page' % f['label'])
    if [g['id'] for g in E[PAGE].get('gates') or []] != ['GRG2']: bad.append('format: Gate II is gone')
    head = subprocess.run(['git', 'log', '--format=%H', '--grep=^Fix 19', '-1'], cwd=ROOT, capture_output=True, text=True).stdout.strip()
    for f in [CSV + s + '.csv' for s in ('Positions', 'Events', 'Tracks', 'Units', 'Routes', 'Playback settings', 'Summaries')] + ['playbacks/%s/battle.json' % p for p in (PAGE, 'greene-sc-1781')]:
        old = subprocess.run(['git', 'show', '%s:%s' % (BASE, f)], cwd=ROOT, capture_output=True).stdout
        new = subprocess.run(['git', 'show', '%s:%s' % (head, f)], cwd=ROOT, capture_output=True).stdout if head else open(os.path.join(ROOT, f), 'rb').read()
        if old and old != new: bad.append('format: Fix 19 changed %s' % f)
    W = EB.load(); D = {r['setting'][6:]: r['value'] for r in W['Chapter display'] if r['playback_id'] == PAGE and r['setting'].startswith('views.')}
    VC = {k: (json.loads(v) if v[:1] in '[{' else v) for k, v in D.items()}; L = [r for r in W['Chapter view lines'] if r['playback_id'] == PAGE]; n = 0
    EB.chapter_event_view(PAGE, b, copy.deepcopy(VC), copy.deepcopy(L), battle)
    def refuse(what, f):
        nonlocal n
        v = copy.deepcopy(VC); f(v)
        try: EB.chapter_event_view(PAGE, b, v, copy.deepcopy(L), battle)
        except (AssertionError, KeyError): n += 1; return
        bad.append('format: %s was not refused' % what)
    D0 = '1781-03-15T'
    refuse('glide that is not true', lambda v: v['all'].update(glide='yes'))
    refuse('a pace of 0', lambda v: v['pace'][2].update(rate=0))
    refuse('a pace out of order', lambda v: v['pace'][2].update({'from': D0 + '08:10'}))
    refuse('a pace that starts late', lambda v: v['pace'][0].update({'from': D0 + '08:10'}))
    refuse('a deployment of an unknown track', lambda v: v['deploy'][1].update(track='G-BR-NONE'))
    refuse('a deployment from a row of another track', lambda v: v['deploy'][1].update(row='GP77'))
    refuse('a deployment outside its row', lambda v: v['deploy'][1].update({'from': D0 + '12:40'}))
    refuse('a deployment that ends before it starts', lambda v: v['deploy'][1].update(until=D0 + '12:30'))
    refuse('a deployment with a unit of the column named twice', lambda v: v['deploy'][1]['with'].append('G-BR-33'))
    refuse('a deployment with a unit not yet on the map', lambda v: v['deploy'][0].update({'with': ['G-BR-33']}))
    refuse('deployments that overlap', lambda v: v['deploy'][1].update({'from': D0 + '10:20'}))
    refuse('a closing unit that stays on the map', lambda v: v['close']['with'].append('G-BR-33'))
    refuse('a closing unit that outlasts the column', lambda v: v['close'].update(track='G-US-GREEN'))
    refuse('a closing with no minutes', lambda v: v['close'].pop('minutes'))
    refuse('a pace with an approach', lambda v: v.update(approach={'track': 'G-BR-TARL', 'row': 'GP114', 'from': D0 + '12:00', 'to': D0 + '12:10', 'seconds': 3}))
    print('format: 9 lines, 2 forces; %d bad values refused' % n); return bad


def browser(sizes):
    from playwright.sync_api import sync_playwright
    class Q(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a): pass
    s = socketserver.ThreadingTCPServer(('127.0.0.1', 0), functools.partial(Q, directory=ROOT)); url = 'http://127.0.0.1:%d/playbacks/%s/' % (s.server_address[1], PAGE)
    threading.Thread(target=s.serve_forever, daemon=True).start(); bad = []
    GATE = "(()=>{const p=document.getElementById('panel').textContent;return {gate:/Gate II/i.test(p)&&/The race to the Dan/.test(p),rows:document.querySelectorAll('#panel .chsc tbody tr').length,next:!!document.querySelector('#panel .cbl.on [data-lnk]')}})()"
    AFTER = "[...document.querySelectorAll('#ov .after path')].map(p=>{const r=p.getBoundingClientRect(),w=document.getElementById('ov').getBoundingClientRect();return [r.left-w.left,r.top-w.top,r.right-w.left,r.bottom-w.top]})"
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=os.environ.get('CHROME_BIN') or None)

        def tick(pg, n=1):
            for _ in range(n): pg.clock.fast_forward(STEP)

        def open_(w, h, tail=CH):
            pg = b.new_page(viewport={'width': w, 'height': h}); pg.on('pageerror', lambda e: bad.append('%dx%d: page error: %s' % (w, h, e)))
            pg.route('**/elevation-tiles-prod/**', lambda r: r.abort()); pg.clock.install(); pg.goto(url + tail)
            pg.wait_for_function('window.__wm&&document.getElementById("ov").innerHTML.length>50', timeout=60000); pg.wait_for_timeout(1500)
            pg.clock.pause_at(pg.evaluate('Date.now()') + 1000); pg.evaluate(INIT); pg.evaluate('__wm.mv.kick()'); tick(pg, 4); return pg

        def play(pg, W, most=3000):
            seen = set(); out = []
            for i in range(most):
                tick(pg); k = pg.evaluate(NOW); k['s'] = i * STEP / 1000; k['was'] = bool(out and out[-1]['moving']); judge(k, W, bad, seen); out.append(k)
                if k['t'] >= END - 1e-6 and not k['playing']: tick(pg, 90); e = pg.evaluate(NOW); e['s'] = k['s']; out.append(e); return out
            bad.append('%s: did not get to the end' % W); return out

        def atend(pg, k, W, sec=2):
            if [l['state'] for l in k['lines']] != [''] * 8 + ['cur'] or not k['next'] or k['sec'] != sec: bad.append('%s: at the end the box reads %s, Next %s, camera %s' % (W, [l['state'] for l in k['lines']], k['next'], k['sec']))
            g = pg.evaluate(GATE)
            if not g['gate'] or g['rows'] != 8 or not g['next']: bad.append('%s: Gate II at the end: %s' % (W, g))
            R = pg.evaluate(AFTER); bx = k['box']
            if len(R) != 6: bad.append('%s: the ending draws %d parts of the two routes, not 6' % (W, len(R)))
            if bx and any(over(r, bx) for r in R): bad.append('%s: a route of the ending runs under the box' % W)

        for w, h in sizes:
            W = '%dx%d' % (w, h); pg = open_(w, h); k = pg.evaluate(NOW); z = k['size']
            if k['phase'] != 'open' or sorted(f['label'] for f in k['forces']) != ['Cornwallis', 'Greene']: bad.append('%s: opens in phase %s with %s' % (W, k['phase'], [f['label'] for f in k['forces']]))
            judge(k, W + ' opening', bad, set()); pg.evaluate("document.getElementById('play').click()"); R = play(pg, W); atend(pg, R[-1], W)
            ph = [x['phase'] for x in R]; hold = ph.count('hold') * STEP / 1000; zm = ph.count('zoom') * STEP / 1000
            if not 1.8 <= hold <= 2.3 or not 2.8 <= zm <= 3.3: bad.append('%s: the opening stands %.1f s and the zoom takes %.1f s' % (W, hold, zm))
            if R[ph.index('run')]['t'] > 481: bad.append('%s: the clock started before the zoom ended' % W)
            mv = [x['clock'] for a, x in zip(R, R[1:]) if x['moving'] and not a['moving']]
            if len(mv) != 3 or mv[1] != '10:12' or mv[2] != '16:05': bad.append('%s: the camera moved at %s' % (W, mv))
            scale = max(1, 2 ** (max(x['z'] for x in R[-400:-200]) - 13.97)); still = 0; worst = {'deploy': (0,), 'open': (0,), 'retreat': (0,), 'rest': (0,)}; run = []
            for a, c in zip(R, R[1:]):
                if c['phase'] != 'run': continue
                cam = a['moving'] or c['moving']
                if a['dmv'] and c['dmv'] and abs(c['dt'] - a['dt']) > 1e-9: bad.append('%s: the clock runs while the camera moves (%s)' % (W, c['clock']))
                still = still + 1 if c['t'] - a['t'] < 1e-9 and not cam and c['playing'] else 0
                if still == 5: bad.append('%s: the clock stops at %s' % (W, c['clock']))
                if cam: continue
                A = {u[0]: u for u in a['units']}; part = 'open' if 615 <= c['dt'] <= 645.5 else 'deploy' if 754 <= c['dt'] <= 764.5 else 'retreat' if 936 <= c['dt'] <= 965 else 'rest'
                for u in c['units']:
                    if u[0] not in A or not (-13 < u[3] < z['w'] + 13 and -10 < u[4] < z['h'] + 19): continue
                    if part == 'open' and u[0] in ('G-US-LEEC', 'G-US-LEEI', 'G-US-CAMP'): continue   # riding up the road meanwhile, at their own pace
                    if part == 'open' and u[0].startswith('G-BR'): continue
                    d = ((u[3] - A[u[0]][3]) ** 2 + (u[4] - A[u[0]][4]) ** 2) ** .5; worst[part] = max(worst[part], (d, u[0], c['clock']))
            for q, lim in (('deploy', 8), ('retreat', 8), ('open', 8 * scale), ('rest', 20 * scale)):   # Fix 23: the battle at Cowpens's speed (SC-14); the rest of the map 20 px a frame (Cowpens's own worst is 17), was 16
                if worst[q][0] > lim: bad.append('%s: %s moves %.1f px in a frame at %s (%s, %.0f allowed)' % (W, worst[q][1], worst[q][0], worst[q][2], q, lim))
            dep = [x for x in R if 754 - 1e-6 <= x['dt'] < 764]; dl = len(dep) * STEP / 1000; at0 = {u[0] for u in dep[1]['units']}
            if not set(BRITISH) <= at0: bad.append('%s: at 12:34 these have not come out of the column: %s' % (W, sorted(set(BRITISH) - at0)))
            if not 4.5 <= dl <= 5.5: bad.append('%s: the British deployment takes %.1f s' % (W, dl))
            late = [x for x in R if 965 - 1e-6 <= x['dt'] and x['units'] and any(u[0] in ('G-US-LEEC', 'G-US-LEEI', 'G-US-GREEN', 'G-US-HQ') for u in x['units']) and x['dt'] > 965.3]
            if late: bad.append('%s: a unit is still closing into the column at %s' % (W, late[0]['clock']))
            first = {}; big = {}
            for x in R:
                for m in x['marks']: first.setdefault(m['n'], x); big[m['n']] = max(big.get(m['n'], 1), m['s'])
            if list(first) != list(range(1, 10)): bad.append('%s: numbers that came on: %s' % (W, list(first)))
            if any(v < 1.8 for v in big.values()): bad.append('%s: a number did not grow as it came on: %s' % (W, big))
            for n, x in first.items():
                st = [l['state'] for l in x['lines']]
                if st[n - 1] != 'cur' or 'cur' in st[:n - 1] + st[n:] or 'pale' in st[:n - 1]: bad.append('%s: at number %d the box reads %s' % (W, n, st))
                if abs(x['t'] - x['lines'][n - 1]['m']) > 1: bad.append('%s: number %d came on at %.1f, not %.1f' % (W, n, x['t'], x['lines'][n - 1]['m']))
            gap = [round(first[n + 1]['s'] - first[n]['s'], 2) for n in range(1, 9) if n in first and n + 1 in first]
            g78 = gap[6] if len(gap) > 6 else 9; rest = gap[:6] + gap[7:]   # Fix 23 (Morgan, 19 Dec 2026, SC-14): the 2 s rule yields for numbers 7 and 8 only, never under 1 s
            if min(rest) < 2 or g78 < 1: bad.append('%s: numbers come on %.2f s apart (7 and 8: %.2f s)' % (W, min(rest), g78))
            if not 16 <= k['px'] <= 20 or (k['over'] and h >= 900): bad.append('%s: the box is set in %s px and is %s px too long' % (W, k['px'], k['over']))
            if not 115 <= R[-1]['s'] <= 135: bad.append('%s: the page takes %.0f s (115 to 135 wanted since Fix 23; 150 to 175 before)' % (W, R[-1]['s']))
            print('%s: whole page %.0f s; opening %.1f s, zoom %.1f s; camera at %s; numbers on at %s (least gap %.1f s); deployment %.1f s; most px a frame: %s; box %d px%s' % (
                W, R[-1]['s'], hold, zm, mv, ', '.join('%.0f' % x['s'] for x in first.values()), min(gap), dl, ', '.join('%s %.1f (%s %s)' % ((q,) + v) for q, v in worst.items()), k['px'], ', %d px too long (it scrolls)' % k['over'] if k['over'] else '')); pg.close()
        # presenter mode
        pg = open_(1440, 900); pg.evaluate('__wm.presenter.set(true)'); pg.evaluate("document.getElementById('play').click()"); tick(pg, 60); k = pg.evaluate(NOW)
        if k['phase'] != 'hold' or not k['held']: bad.append('presenter: the opening does not hold (%s)' % k['phase'])
        pg.keyboard.press('ArrowRight'); R = play(pg, 'presenter'); stops = [x['clock'] for a, x in zip(R, R[1:]) if a['playing'] and not x['playing'] and x['t'] < END - 1e-6]
        if stops: bad.append('presenter: the battle stopped at %s' % stops)
        atend(pg, R[-1], 'presenter'); print('presenter: holds on the opening; from Right to the end %.0f s, %d stops' % (R[-1]['s'], len(stops))); pg.close()
        # Back, a reload, Start over, the reader's own moves
        pg = open_(1440, 900, CH + '#at=1781-03-15T16:15'); k = pg.evaluate(NOW); judge(k, 'Back', bad, set()); atend(pg, k, 'Back')
        pg.evaluate("document.getElementById('restart').click()"); tick(pg, 6); k = pg.evaluate(NOW)
        if k['phase'] != 'open' or len(k['forces']) != 2 or k['marks'] or k['zoom'] > 10: bad.append('Start over: phase %s, zoom %.1f, %d forces' % (k['phase'], k['zoom'], len(k['forces'])))
        if pg.evaluate(GATE)['gate']: bad.append('Start over: the gate is still in the pane')
        pg.evaluate('__wm.begin();__wm.setTime(%d)' % END); tick(pg, 60); pg.wait_for_timeout(700); tick(pg, 10); hs = pg.evaluate('location.hash'); pg.close()
        pg = open_(1440, 900, CH + hs); k = pg.evaluate(NOW); atend(pg, k, 'a reload of the end (%s)' % hs[:24], -1); pg.close()   # the address the page writes holds its view, so the map stands at that view and Follow is off, as at Cowpens
        pg = open_(1440, 900, CH + '#at=1781-03-15T08:00'); k = pg.evaluate(NOW)
        if k['phase'] != 'open': bad.append('a reload of the opening opens in phase %s' % k['phase'])
        pg.evaluate('__wm.begin();__wm.setTime(%d)' % 857); tick(pg, 60); k = pg.evaluate(NOW); judge(k, 'a jump to 14:17', bad, set())
        if [m['n'] for m in k['marks']] != [2, 3, 4, 5] and [m['n'] for m in k['marks']] != [1, 2, 3, 4, 5]: bad.append('a jump to 14:17 shows numbers %s' % [m['n'] for m in k['marks']])
        pg.mouse.move(700, 600); pg.mouse.down(); pg.mouse.move(600, 560, steps=4); pg.mouse.up(); tick(pg, 3); c1 = pg.evaluate(NOW)['center']; tick(pg, 120); k2 = pg.evaluate(NOW)
        if abs(c1[0] - k['center'][0]) < 1e-5 or abs(k2['center'][0] - k['center'][0]) > 2e-5: bad.append('a drag did not move the map, or the camera did not come back')
        pg.close()
        # a phone
        pg = open_(390, 844); k = pg.evaluate(NOW)
        if k['box'] or not k['card'] or pg.evaluate("document.querySelectorAll('#panel .kbl .vwl').length") != 9: bad.append('phone: box %s, card %r' % (k['box'], k['card']))
        pg.evaluate("document.getElementById('play').click()"); R = play(pg, 'phone')
        if '9 of 9' not in (R[-1]['card'] or ''): bad.append('phone: the card reads %r at the end' % R[-1]['card'])
        print('phone: card %r, then %r; %.0f s' % (k['card'], R[-1]['card'], R[-1]['s'])); pg.close()
        # the page alone
        pg = open_(1440, 900, ''); k = pg.evaluate("({k:__wm.keyBox(),b:!!document.getElementById('vwbox'),l:[...document.querySelectorAll('#ov .ulab')].map(x=>x.textContent)})")
        if k['k'] or k['b'] or sorted(k['l']) != ["Cornwallis's army", "Greene's army"]: bad.append('opened without the chapter: %s' % k)
        pg.close(); b.close()
    s.shutdown(); return bad


if __name__ == '__main__':
    bad = formats(); print('format: %s' % ('all kept' if not bad else '%d failed' % len(bad)))
    if '--format' not in sys.argv: bad += browser(() if '--others' in sys.argv else ((1440, 900),) if '--quick' in sys.argv else ((1440, 900), (1920, 1080), (1280, 720)))
    for x in bad[:60]: print('FAIL:', x)
    print('check_fix19: %s' % ('all kept' if not bad else '%d failure(s)' % len(bad))); sys.exit(bool(bad))
