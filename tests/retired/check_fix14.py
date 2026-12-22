r"""Checks for Fix 14 of the HIST 340 Greene chapter (16 Dec 2026): Cowpens opens wide with the other forces, zooms in, and has a box of key events.

Morgan, 15 Dec 2026, 18:44 PT: "Start the battle of Cowpens zoomed out like the previous map, with the other units on the map. Then zoom in quickly to
Cowpens and begin the sequence." "Build info box on left hand side with key events." 16 Dec, 06:20 PT: "The 9 events are good."; on Tarleton's approach,
"Speed it up. Potentially show him on the map already showing a route line up to the point where he is ... then only take 3 seconds or so to view his approach."

  python3 tests/views/check_fix14.py           format checks, then the page in headless Chrome: played through at 1440x900, 1920x1080 and 1280x720,
                                               presenter mode and the reader's own moves at 1440x900, a phone at 390x844, the page alone
  python3 tests/views/check_fix14.py --quick   1440x900 only

The page runs on the test's own clock, 80 ms a frame, so the seconds below are the page's and not the machine's.
  - format (no browser): nine numbered lines in the approved words, each with a source, tied to its event and to one of that event's rows; every force and post
    of the opening stands exactly where its row or place stands in the page it comes from; a force whose last row is before 17 January says so in its label;
    Leslie and Winnsboro are not there; Positions, Events, Tracks, Units and Playback settings are byte for byte as Fix 14 found them, and so is the
    cowpens battle file; no other chapter page has an event view; the exporter refuses bad values;
  - the opening: at the lead-up's View 4 window, all five forces and seven posts on the map, none under the box, none on another;
  - the zoom: no unit is drawn at two places while the camera moves, at any camera move of the page; the zoom takes zoom_seconds and ends on the field;
  - every number comes on once, in order, and its box line lights with it; no number lies on a symbol, a line, another number, the box or a button; the box
    covers no force, number or flag at any moment;
  - Tarleton is not drawn before 06:40 (and Ogilvie with him), comes on at 06:48 on his own road, and takes about 3 s to the field; the seconds between
    numbers 1 and 2, and the page's whole length, are reported; his column then opens into its line in about 5 s with no stop, every unit setting out
    together and none jumping;
  - presenter mode holds once, on the opening; Right goes in; the battle then plays to its end;
  - Back from the next page shows the end: every line lit, every number on; a reload of the opening opens the opening; Start over goes back to it; after a
    drag the camera comes back; + and - keep working;
  - a phone has no box, a card that names the latest key event, and the lines in the pane;
  - opened without the chapter: no box, no numbers, and (since the orientation was retired, 20 Dec 2026, SC-20) no hand-off symbols, the battle's own zoom.
"""
import copy, functools, http.server, json, os, socketserver, subprocess, sys, threading
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, 'tools')); sys.path.insert(0, os.path.join(ROOT, 'pipeline'))
import data_io
PAGE = 'cowpens'; CH = '?chapter=hist-340-greene'; CSV = 'data/WarMapper battle data/csv/Revolutionary War/'
APPROVED = [
    ('CE01', 'CP01', '**Morgan forms** three lines, with his cavalry in reserve.'), ('CE03', 'CP61', '**Tarleton deploys** in one line, with a reserve behind it.'),
    ('CE05', 'CP62', '**The British advance** about sunrise, their two guns firing.'), ('CE07', 'CP10', "**The militia volleys:** Pickens's men fire by regiments."),
    ('CE08', 'CP33', '**The militia withdraw;** dragoons chase them and are driven back.'), ('CE10', 'CP24', "**Howard's line falls back** in good order after an order goes wrong."),
    ('CE11', 'CP65', "**Volley and bayonet:** Howard's line turns, fires and charges."), ('CE12', 'CP104', '**Double envelopment:** cavalry and militia close round both flanks.'),
    ('CE14', 'CP37', '**Pursuit:** Tarleton gets away; Morgan counts over 500 prisoners.')]
FORCES = [('Morgan', 'SC-M8-US-06', 'corps'), ('Tarleton', 'SC-M8b-CR-02', 'corps'), ('Cornwallis', 'GC-CW-01', 'army'), ('Greene (31 Dec)', 'GL-SA-05', 'army'), ('Marion (31 Dec)', 'GL-MA-03', 'battalion')]
POSTS = {'Charleston': True, 'Georgetown': True, 'Savannah': True, 'Camden': False, 'Ninety Six': False, 'Augusta': False, "Nelson's Ferry": False}
BASE = os.environ.get('FIX14_BASE', '154fb03')   # main as Fix 14 found it: what this fix changed is asked of its own start, not of a later main


def battle(p): return json.load(open(os.path.join(ROOT, 'playbacks', p, 'battle.json'), encoding='utf-8'))


def formats():
    import export_battles as EB
    bad = []; ch = json.load(open(os.path.join(ROOT, 'chapters', 'hist-340-greene.json'), encoding='utf-8')); E = {e['page']: e for e in ch['playbacks']}
    V = E[PAGE].get('event_view')
    if not V: return ['format: the chapter gives cowpens no event_view']
    if [p for p in E if p not in (PAGE, 'guilford-courthouse') and E[p].get('event_view')]: bad.append('format: another page has an event view')   # Guilford Courthouse: Fix 19, 17 Dec 2026
    b = battle(PAGE); ev = {e['id']: e for e in b['events']}
    got = [(x['event'], x['row'], x['text']) for x in V['lines']]
    if got != APPROVED: bad.append('format: the lines are not the approved ones: %s' % [g for g, a in zip(got, APPROVED) if g != a])
    for i, x in enumerate(V['lines']):
        if x['number'] != i + 1 or not x['sources'] or x['at'] != ev[x['event']]['at'] or x['row'] not in ev[x['event']]['steps']: bad.append('format: line %d is not numbered, sourced and tied to its event' % (i + 1))
    if [(f['label'], f['row'], f['echelon']) for f in V['opening']['forces']] != FORCES: bad.append('format: the opening has %s' % [(f['label'], f['row'], f['echelon']) for f in V['opening']['forces']])
    for f in V['opening']['forces']:
        k = [s for t in battle(f['page'])['tracks'] if t['id'] == f['id'] for s in t['steps'] if s['id'] == f['row']]
        if not k or len(k[0]['at']) != 1 or max(abs(k[0]['at'][0][i] - f['at'][i]) for i in (0, 1)) > 1e-6: bad.append('format: %s does not stand on its row %s' % (f['label'], f['row']))
        elif (k[0]['method'], k[0]['confidence']) != (f['method'], f['confidence']): bad.append('format: %s is rated otherwise than its row' % f['label'])
        if f['to'] < '1781-01-17' and '(31 Dec)' not in f['label']: bad.append('format: %s does not say its date' % f['label'])
    if {p['name']: bool(p.get('flag')) for p in V['opening']['posts']} != POSTS: bad.append('format: the posts are %s' % V['opening']['posts'])
    for p in V['opening']['posts']:
        if [q['at'] for q in battle(p['page'])['places'] if q['id'] == p['id']] != [p['at']]: bad.append('format: %s is not where its page has it' % p['name'])
    if V['opening']['fit'] != battle('greene-lead-up-1780')['views'][3]['fit']: bad.append("format: the opening's window is not the lead-up's View 4")
    head = subprocess.run(['git', 'log', '--format=%H', '--grep=^Fix 14', '-1'], cwd=ROOT, capture_output=True, text=True).stdout.strip()   # this fix's own commit, once there is one
    for f in [CSV + s + '.csv' for s in ('Positions', 'Events', 'Tracks', 'Units', 'Playback settings', 'Summaries')] + ['playbacks/cowpens/battle.json']:
        old = subprocess.run(['git', 'show', '%s:%s' % (BASE, f)], cwd=ROOT, capture_output=True).stdout
        new = subprocess.run(['git', 'show', '%s:%s' % (head, f)], cwd=ROOT, capture_output=True).stdout if head else open(os.path.join(ROOT, f), 'rb').read()
        if old and old != new: bad.append('format: Fix 14 changed %s' % f)
    # bad values are refused
    W = EB.load(); D = {r['setting'][6:]: r['value'] for r in W['Chapter display'] if r['playback_id'] == PAGE and r['setting'].startswith('views.')}
    VC = {k: (json.loads(v) if v[:1] in '[{' else v) for k, v in D.items()}; L = [r for r in W['Chapter view lines'] if r['playback_id'] == PAGE]; n = 0
    def refuse(what, f, lines=None):
        nonlocal n
        v = copy.deepcopy(VC); l = copy.deepcopy(lines if lines is not None else L); f(v, l)
        try: EB.chapter_event_view(PAGE, b, v, l, battle)
        except (AssertionError, KeyError): n += 1; return
        bad.append('format: %s was not refused' % what)
    EB.chapter_event_view(PAGE, b, copy.deepcopy(VC), L, battle)
    refuse('a force at an old row with no date in its label', lambda v, l: v['opening']['forces'][3].update(label='Greene'))
    refuse('a row that is not there', lambda v, l: v['opening']['forces'][0].update(row='SC-M8-US-99'))
    refuse('a post no row says who held', lambda v, l: v['opening']['posts'].append({'page': 'greene-lead-up-1780', 'place': 'GLP35'}))
    refuse('a window that is not four numbers', lambda v, l: v['opening'].update(fit=[1, 2, 3]))
    refuse('a camera that starts after the battle', lambda v, l: v['each'][0].update({'from': '1781-01-17T06:10'}))
    refuse('an unknown setting', lambda v, l: v['all'].update(beat_seconds=2))
    refuse('an approach that steps past its row', lambda v, l: v['approach'].update(to='1781-01-17T06:55'))
    refuse('an approach by a row with no road', lambda v, l: v['approach'].update(row='CP40'))
    refuse('a line with no source', lambda v, l: l[2].update(source_ids=''))
    refuse("a line tied to another event's row", lambda v, l: l[2].update(tie='CE05; CP37'))
    refuse('numbers out of order', lambda v, l: l[2].update(number=7))
    print('format: 9 lines, 5 forces, 7 posts; %d bad values refused' % n)
    return bad


INIT = """()=>{window.U=null;window.__wmProbe=o=>{const m=__wm.mv.map,k=__wm.keyBox();window.U={t:o.t,z:m.getZoom(),mv:k&&k.moving,ph:k&&k.phase,u:o.units.map(u=>[u.id,u.cx,u.cy,u.x,u.y,u.pts,u.op]),g:o.units.map(u=>{const q=m.unproject([u.cx,u.cy]);return [u.id,q.lng,q.lat]})}}}"""   # what was drawn, taken as it is drawn
NOW = """()=>{const k=__wm.keyBox(),m=__wm.mv.map;if(!k)return null;const c=m.getCenter();
 const on=window.U&&k.phase!=='open'&&k.phase!=='hold';k.units=on?U.u:[];k.ground=on?U.g:[];k.z=on?U.z:m.getZoom();k.dt=on?U.t:k.t;k.dmv=on&&U.mv;
 k.next=!!(document.getElementById('nextb')&&!document.getElementById('nextb').hidden);k.clock=document.getElementById('clock').textContent;
 k.road=!!document.querySelector('.kbroad');k.syms=[...document.querySelectorAll('#ov .ulab')].map(x=>x.textContent);return k}"""


def over(a, b, pad=0): return a[0] < b[2] - pad and b[0] < a[2] - pad and a[1] < b[3] - pad and b[1] < a[3] - pad


def judge(k, W, bad, seen):
    """One drawing of the page: nothing under the box, no number on anything."""
    def say(key, x):
        if key not in seen: seen.add(key); bad.append('%s at %02d:%02d: %s' % (W, int(k['t']) // 60, int(k['t']) % 60, x))
    bx = k['box']
    if bx:
        for u in k['units']:
            if over([u[3] - 13, u[4] - 18, u[3] + 13, u[4] + 9], bx, 1): say('u' + u[0], '%s is under the box' % u[0])
            for p in u[5] or []:
                if bx[0] < p[0] < bx[2] - 1 and bx[1] < p[1] < bx[3] - 1: say('l' + u[0], "%s's line runs under the box" % u[0])
        for f in k['forces'] + k['posts']:
            if over(f['r'], bx, 1): say('f' + f['id'], '%s is under the box' % f['id'])
        for m in k['marks']:
            if over(m['r'], bx): say('n%d' % m['n'], 'number %d is under the box' % m['n'])
    if not k['moving'] and not k.get('was'):
        for i, m in enumerate(k['marks']):
            if m['gl']: continue   # sliding to a clear place
            for u in k['units']:
                if over(m['r'], [u[3] - 13, u[4] - 18, u[3] + 13, u[4] + 9], 1): say('o%d%s' % (m['n'], u[0]), 'number %d lies on %s' % (m['n'], u[0]))
                P = u[5] or []
                for a, b in zip(P, P[1:]):
                    for j in range(21):
                        x = a[0] + (b[0] - a[0]) * j / 20; y = a[1] + (b[1] - a[1]) * j / 20
                        if m['r'][0] + 1 < x < m['r'][2] - 1 and m['r'][1] + 1 < y < m['r'][3] - 1: say('p%d%s' % (m['n'], u[0]), "number %d lies on %s's line" % (m['n'], u[0])); break
            for q in k['marks'][i + 1:]:
                if over(m['r'], q['r'], 1): say('q%d%d' % (m['n'], q['n']), 'numbers %d and %d lie on each other' % (m['n'], q['n']))
            for q in k['ui']:
                if over(m['r'], q, 4): say('b%d' % m['n'], 'number %d lies on a button or a card' % m['n'])


def browser(sizes, quick):
    from playwright.sync_api import sync_playwright
    class Q(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a): pass
    s = socketserver.ThreadingTCPServer(('127.0.0.1', 0), functools.partial(Q, directory=ROOT)); url = 'http://127.0.0.1:%d/playbacks/%s/' % (s.server_address[1], PAGE)
    threading.Thread(target=s.serve_forever, daemon=True).start(); bad = []; STEP = 80
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=os.environ.get('CHROME_BIN') or None)

        def open_(w, h, tail=CH, relief=False):
            pg = b.new_page(viewport={'width': w, 'height': h}); pg.on('pageerror', lambda e: bad.append('%dx%d: page error: %s' % (w, h, e)))
            if not relief: pg.route('**/elevation-tiles-prod/**', lambda r: r.abort())   # the relief takes most of a frame's time and decides nothing here
            pg.clock.install(); pg.goto(url + tail); pg.wait_for_function('window.__wm&&document.getElementById("ov").innerHTML.length>200', timeout=60000); pg.wait_for_timeout(1500)
            pg.clock.pause_at(pg.evaluate('Date.now()') + 1000); pg.evaluate(INIT); pg.evaluate('__wm.mv.kick()'); tick(pg, 4); return pg

        def tick(pg, n=1):
            for _ in range(n): pg.clock.fast_forward(STEP)

        def play(pg, W, until, each=None, most=4000):
            seen = set(); out = []; last = None
            for i in range(most):
                tick(pg); k = pg.evaluate(NOW); k['s'] = i * STEP / 1000; k['was'] = bool(last and last['moving']); judge(k, W, bad, seen); out.append(k)
                if last and (k['moving'] or last['moving']):   # no unit moves while the camera does
                    A = {g[0]: g for g in last['ground']}
                    if k['dmv'] and last['dmv'] and abs(k['dt'] - last['dt']) > 1e-9: bad.append('%s: the clock runs while the camera moves (%s)' % (W, k['clock']))
                    tol = 4 * 156543 / 2 ** min(k['z'], last['z']) / 2 / 111000   # 4 px, in degrees
                    for g in k['ground']:
                        if g[0] in A and max(abs(g[1] - A[g[0]][1]), abs(g[2] - A[g[0]][2])) > tol and k['dmv'] and last['dmv']: bad.append('%s: %s moves while the camera does (%s)' % (W, g[0], k['clock']))
                if each: each(k)
                last = k
                if until(k):
                    tick(pg, 6); e = pg.evaluate(NOW); e['s'] = k['s']; out.append(e); break
            else: bad.append('%s: did not get there in %d s' % (W, most * STEP / 1000))
            return out

        for w, h in sizes:
            W = '%dx%d' % (w, h); pg = open_(w, h); k = pg.evaluate(NOW)
            if k['phase'] != 'open': bad.append('%s: opens in phase %s' % (W, k['phase']))
            if sorted(f['label'].replace(' ?', '') for f in k['forces']) != sorted(f[0] for f in FORCES): bad.append('%s: the opening draws %s' % (W, [f['label'] for f in k['forces']]))
            if sorted(q['name'] for q in k['posts']) != sorted(POSTS): bad.append('%s: the opening draws the posts %s' % (W, [q['name'] for q in k['posts']]))
            judge(k, W + ' opening', bad, set()); z = k['size']; A = k['forces'] + k['posts']
            for i, f in enumerate(A):
                if f['r'][0] < 0 or f['r'][1] < 0 or f['r'][2] > z['w'] or f['r'][3] > z['h']: bad.append('%s: %s is off the opening map' % (W, f['id']))
                for u in k['ui']:
                    if over(f['r'], u, 4): bad.append('%s: %s lies under a button on the opening map' % (W, f['id']))
                for g in A[i + 1:]:
                    if over(f['r'], g['r'], 1): bad.append('%s: %s and %s lie on each other on the opening map' % (W, f['id'], g['id']))
            zoom0 = k['zoom']; pg.evaluate("document.getElementById('play').click()")
            R = play(pg, W, lambda k: k['t'] >= 510 - 1e-6 and not k['playing'])
            ph = [x['phase'] for x in R]; hold = ph.count('hold') * STEP / 1000; zm = ph.count('zoom') * STEP / 1000; run = R[ph.index('run')]
            if not 1.8 <= hold <= 2.3: bad.append('%s: the opening stands %.1f s' % (W, hold))
            if not 2.8 <= zm <= 3.3: bad.append('%s: the zoom takes %.1f s' % (W, zm))
            if run['t'] > 360.5: bad.append('%s: the clock started before the zoom ended' % W)
            moves = sum(1 for a, c in zip(R, R[1:]) if c['moving'] and not a['moving'])
            if moves != 2: bad.append('%s: the camera moved %d times (the zoom, and once before the pursuit)' % (W, moves))
            first = {}
            for x in R:
                for m in x['marks']: first.setdefault(m['n'], x)
            if sorted(first) != list(range(1, 10)): bad.append('%s: numbers that came on: %s' % (W, sorted(first)))
            for n, x in sorted(first.items()):
                st = [l['state'] for l in x['lines']]
                if st[n - 1] != 'cur' or 'cur' in st[:n - 1] + st[n:] or any(q == 'pale' for q in st[:n - 1]): bad.append('%s: at number %d the box reads %s' % (W, n, st))
                if abs(x['t'] - x['lines'][n - 1]['m']) > 1: bad.append('%s: number %d came on at %.1f, not %.1f' % (W, n, x['t'], x['lines'][n - 1]['m']))
            big = {}
            for x in R:
                for m in x['marks']: big[m['n']] = max(big.get(m['n'], 1), m['s'])
            if any(v < 1.8 for v in big.values()): bad.append('%s: a number did not grow as it came on: %s' % (W, big))
            T = [x for x in R if any(u[0] == 'C-BR-TARL' and u[6] > 0.02 for u in x['units'])]
            early = [x for x in R if x['dt'] < 408 - 1e-6 and any(u[0] in ('C-BR-TARL', 'C-BR-OGIL') for u in x['units'])]
            if early: bad.append('%s: Tarleton is on the map at %s' % (W, early[0]['clock']))
            if not T or abs(T[0]['dt'] - 408) > 0.6: bad.append('%s: Tarleton comes on at %s, not 06:48' % (W, T and T[0]['clock']))
            elif not T[0]['road'] and not T[1]['road']: bad.append('%s: no road is drawn behind Tarleton' % W)
            mv_ = [x for x in T if 408 - 1e-6 <= x['dt'] < 410.5]; run_ = [x for x in mv_ if x['dt'] > 408 + 1e-6]; ap = len(run_) * STEP / 1000
            if not 2.5 <= ap <= 3.5: bad.append('%s: the approach takes %.1f s' % (W, ap))
            q = [[u for u in x['units'] if u[0] == 'C-BR-TARL'][0] for x in run_]; px = sum(((a[1] - c[1]) ** 2 + (a[2] - c[2]) ** 2) ** .5 for a, c in zip(q, q[1:]))
            # the deployment: one smooth slide, no stop, no unit popping on or jumping (Morgan, 16 Dec: "Smooth deployment of Tarleton's units")
            col = ('C-BR-HQ', 'C-BR-LI', 'C-BR-LEGI', 'C-BR-7', 'C-BR-RA1', 'C-BR-RA2', 'C-BR-71', 'C-BR-LEGC', 'C-BR-17'); dep = [x for x in R if 413 - 1e-6 <= x['dt'] <= 419.2]
            at0 = {u[0] for u in dep[0]['units']} & set(col); jump = (0, '', '')
            if at0 != set(col): bad.append('%s: at 06:53 only %s have come out of the column' % (W, sorted(at0)))
            for a, c in zip(dep, dep[1:]):
                A = {u[0]: u for u in a['units']}
                for u in c['units']:
                    if u[0] in col and u[0] in A: jump = max(jump, (((u[3] - A[u[0]][3]) ** 2 + (u[4] - A[u[0]][4]) ** 2) ** .5, u[0], c['clock']))
            if jump[0] > 8: bad.append('%s: in the deployment %s jumps %.0f px at %s' % (W, jump[1], jump[0], jump[2]))
            dl = sum(1 for x in dep if x['dt'] < 418) * STEP / 1000
            if not 4.6 <= dl <= 5.5: bad.append('%s: the deployment takes %.1f s' % (W, dl))
            end = R[-1]
            if [l['state'] for l in end['lines']] != [''] * 8 + ['cur'] or len(end['marks']) != 9 or not end['next']: bad.append('%s: at the end the box reads %s, %d numbers, Next %s' % (W, [l['state'] for l in end['lines']], len(end['marks']), end['next']))
            if not 16 <= k['px'] <= 20: bad.append('%s: the box is set in %s px' % (W, k['px']))
            far = max((m['far'], m['n'], x['clock']) for x in R for m in x['marks'])
            print('%s: zoom %.1f to %.1f; opening %.1f s, zoom %.1f s; whole page %.0f s; number 1 at %.1f s, number 2 at %.1f s (%.1f s between); approach %.1f s, %.0f px; deployment %.1f s, no symbol over %.1f px a frame; box %d px%s; furthest number %.0f px from its spot (%d at %s)' % (
                W, zoom0, run['zoom'], hold, zm, end['s'], first[1]['s'], first[2]['s'], first[2]['s'] - first[1]['s'], ap, px, dl, jump[0], k['px'], ', %d px too long (it scrolls)' % k['over'] if k['over'] else '', far[0], far[1], far[2]))
            print('   numbers on at ' + ', '.join('%d: %.0f s' % (n, x['s']) for n, x in sorted(first.items()))); pg.close()
        # presenter mode
        pg = open_(1440, 900); pg.evaluate('__wm.presenter.set(true)'); pg.evaluate("document.getElementById('play').click()"); tick(pg, 60); k = pg.evaluate(NOW)
        if k['phase'] != 'hold' or not k['held']: bad.append('presenter: the opening does not hold (%s)' % k['phase'])
        pg.keyboard.press('ArrowRight'); R = play(pg, 'presenter', lambda k: k['t'] >= 510 - 1e-6 and not k['playing'])
        stops = [x['clock'] for a, x in zip(R, R[1:]) if a['playing'] and not x['playing'] and x['t'] < 510 - 1e-6]
        if stops: bad.append('presenter: the battle stopped at %s' % stops)
        print('presenter: holds on the opening; from Right to the end %.0f s, %d stops' % (R[-1]['s'], len(stops))); pg.close()
        pg = open_(1440, 900); pg.evaluate('__wm.presenter.set(true)'); pg.keyboard.press('ArrowRight'); tick(pg, 8)
        if pg.evaluate(NOW)['phase'] != 'zoom': bad.append('presenter: Right on the opening does not go in')
        pg.close()
        # Back, a reload, Start over, the reader's own moves
        pg = open_(1440, 900, CH + '#at=1781-01-17T08:30'); k = pg.evaluate(NOW)
        if k['phase'] != 'run' or len(k['marks']) != 9 or [l['state'] for l in k['lines']] != [''] * 8 + ['cur'] or k['sec'] != 1 or not k['next']: bad.append('Back: the end state is %s' % {q: k[q] for q in ('phase', 'sec', 'next', 'lines')})
        judge(k, 'Back', bad, set()); pg.evaluate("document.getElementById('restart').click()"); tick(pg, 6); k = pg.evaluate(NOW)
        if k['phase'] != 'open' or len(k['forces']) != 5 or k['marks'] or k['zoom'] > 7: bad.append('Start over: phase %s, zoom %.1f, %d forces' % (k['phase'], k['zoom'], len(k['forces'])))
        pg.close()
        pg = open_(1440, 900, CH + '#at=1781-01-17T06:00&map=r81t&view=-81.41733,35.13450,7.00'); k = pg.evaluate(NOW)
        if k['phase'] != 'open' or len(k['forces']) != 5: bad.append("Morgan's own link opens in phase %s with %d forces" % (k['phase'], len(k['forces'])))
        pg.evaluate("document.getElementById('play').click()"); play(pg, 'own link', lambda k: k['t'] > 400); z0 = pg.evaluate(NOW)['zoom']
        pg.evaluate("__wm.setTime(450)"); tick(pg, 45); k = pg.evaluate(NOW); judge(k, 'a jump to 07:30', bad, set())
        if [m['n'] for m in k['marks']] != [1, 2, 3, 4] or abs(k['zoom'] - z0) > 0.02: bad.append('a jump to 07:30 shows numbers %s' % [m['n'] for m in k['marks']])
        pg.mouse.move(700, 600); pg.mouse.down(); pg.mouse.move(600, 560, steps=4); pg.mouse.up(); tick(pg, 3); c1 = pg.evaluate(NOW)['center']; tick(pg, 120); k2 = pg.evaluate(NOW)
        if abs(c1[0] - k['center'][0]) < 1e-5: bad.append('a drag did not move the map')
        if abs(k2['center'][0] - k['center'][0]) > 2e-5: bad.append('after a drag the camera did not come back')
        pg.evaluate("document.getElementById('zin').click()"); tick(pg, 120)
        if pg.evaluate(NOW)['zoom'] < k['zoom'] + 0.3: bad.append('+ does not bring the map closer')
        pg.close()
        # a phone
        pg = open_(390, 844); k = pg.evaluate(NOW)
        if k['box'] or not k['card']: bad.append('phone: box %s, card %r' % (k['box'], k['card']))
        if len(k['forces']) != 5 or len(k['posts']) != 7: bad.append('phone: the opening draws %d forces and %d posts' % (len(k['forces']), len(k['posts'])))
        if pg.evaluate("document.querySelectorAll('#panel .kbl .vwl').length") != 9: bad.append('phone: the pane does not hold the nine lines')
        pg.evaluate("document.getElementById('play').click()"); R = play(pg, 'phone', lambda k: k['t'] >= 510 - 1e-6 and not k['playing'])
        if '9 of 9' not in (R[-1]['card'] or ''): bad.append('phone: the card reads %r at the end' % R[-1]['card'])
        print('phone: card %r, then %r' % (k['card'], R[-1]['card'])); pg.close()
        # the page alone
        pg = open_(1440, 900, ''); k = pg.evaluate("({k:__wm.keyBox(),b:!!document.getElementById('vwbox'),l:[...document.querySelectorAll('#ov .ulab')].map(x=>x.textContent),z:__wm.mv.map.getZoom()})")
        if k['k'] or k['b'] or k['l'] or k['z'] < 10: bad.append('opened without the chapter: %s' % k)   # 20 Dec 2026 (SC-20): no hand-off from the orientation now, so no two detachment symbols and the battle's own close zoom
        pg.close(); b.close()
    s.shutdown(); return bad



if __name__ == '__main__':
    bad = formats(); print('format: %s' % ('all kept' if not bad else '%d failed' % len(bad)))
    if '--format' not in sys.argv: bad += browser(((1440, 900),) if '--quick' in sys.argv else ((1440, 900), (1920, 1080), (1280, 720)), '--quick' in sys.argv)
    for x in bad[:60]: print('FAIL:', x)
    print('check_fix14: %s' % ('all kept' if not bad else '%d failure(s)' % len(bad))); sys.exit(bool(bad))
