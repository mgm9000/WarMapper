r"""The regression check of Cowpens (`cowpens`), opened from the HIST 340 Greene chapter and alone (21 Dec 2026, the check diet: what
check_fix13, check_fix14 and check_fix23 asked of this page, without the snapshots of the day each fix was built).

  python3 tests/pages/cowpens.py                 the quick tier: the rows and settings (no browser), the page played through at 1440x900, a phone
  python3 tests/pages/cowpens.py --tier full     and the full tier: two more sizes, presenter mode, Back, a reload, Start over, a link of Morgan's,
                                                 the reader's own moves, the page alone

What it holds the page to, and whose decision each is:
  - D-301..D-308 (Fix 14, Morgan 15-16 Dec 2026): the opening at the lead-up's View 4 window with five forces and seven posts, none under the box or
    on another; the nine approved lines, sourced, tied to their events; the opening stands 2 s, the zoom takes 3 s, the camera moves twice; Tarleton
    not before 06:48, about 3 s to the field on his road, then his column opens in about 5 s with no jump over 8 px a frame; every number once, in
    order, its line lit, each grows; at the end every line lit, nine numbers and Next;
  - SR-66 (info boxes) and D-304: nothing under the box, no number on a symbol, a line, another number or a button, at any frame;
  - SR-58 / D-397..D-405 (Fix 23): the clock never runs while the camera moves; `glide` and the quiet pace (factor 6, 1 s, ramp 0.5 s);
  - D-291..D-300 (Fix 13): Morgan X and Tarleton III (27 Dec 2026; XXX until then), no dot or two dots, militia with no mark or II;
  - SR-72: opened without the chapter, no box, no numbers, the battle's own close zoom;
  - SR-24 and D-367..D-386 (Fix 21): a phone has no box, a card, the nine lines in the pane, no source lines on the map's sheet.
  - D-453 (27 Dec 2026): opened alone, no box hops as it is moved aside to make room, and the page keeps its length (common.judge_aside);
"""
import copy, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C

PAGE = 'cowpens'
APPROVED = [
    ('CE01', 'CP01', '**Morgan forms** three lines, with his cavalry in reserve.'), ('CE03', 'CP61', '**Tarleton deploys** in one line, with a reserve behind it.'),
    ('CE05', 'CP62', '**The British advance** about sunrise, their two guns firing.'), ('CE07', 'CP10', "**The militia volleys:** Pickens's men fire by regiments."),
    ('CE08', 'CP33', '**The militia withdraw;** dragoons chase them and are driven back.'), ('CE10', 'CP24', "**Howard's line falls back** in good order after an order goes wrong."),
    ('CE11', 'CP65', "**Volley and bayonet:** Howard's line turns, fires and charges."), ('CE12', 'CP104', '**Double envelopment:** cavalry and militia close round both flanks.'),
    ('CE14', 'CP37', '**Pursuit:** Tarleton gets away; Morgan counts over 500 prisoners.')]
FORCES = [('Morgan', 'SC-M8-US-06', 'brigade'), ('Tarleton', 'SC-M8b-CR-02', 'regiment'), ('Cornwallis', 'GC-CW-01', 'army'), ('Greene (31 Dec)', 'GL-SA-05', 'army'), ('Marion (31 Dec)', 'GL-MA-03', 'battalion')]
POSTS = {'Charleston': True, 'Georgetown': True, 'Savannah': True, 'Camden': False, 'Ninety Six': False, 'Augusta': False, "Nelson's Ferry": False}
END = 510                      # 08:30, the battle's last minute, in the page's minutes from 00:00 less 06:00 (t)
LENGTH = (121, 141)            # the page's seconds from the chapter (131 since Fix 23, D-403), 10 s either way

ALONE = 143.4                  # the page's seconds opened alone, from play to the end (27 Dec 2026, D-453)


def formats(rep):
    """the rows and settings (no browser)"""
    import export_battles as EB
    E = {e['page']: e for e in C.chapter()['playbacks']}; V = E[PAGE].get('event_view'); b = C.battle(PAGE)
    if not rep.ok(V, 'format: the chapter gives cowpens no event_view'): return
    ev = {e['id']: e for e in b['events']}
    sc = [(x['at'], x.get('show'), x.get('recon')) for x in b['labels'] if x['text'] == 'SOUTH CAROLINA']
    rep.ok(sc == [([-80.8, 33.22], 'recon', None)], "D-257 (27 Dec 2026): the regional map's SOUTH CAROLINA is %s" % sc)
    got = [(x['event'], x['row'], x['text']) for x in V['lines']]
    rep.ok(got == APPROVED, 'format: the lines are not the approved ones (D-302): %s' % [g for g, a in zip(got, APPROVED) if g != a])
    for i, x in enumerate(V['lines']):
        rep.ok(x['number'] == i + 1 and x['sources'] and x['at'] == ev[x['event']]['at'] and x['row'] in ev[x['event']]['steps'], 'format: line %d is not numbered, sourced and tied to its event' % (i + 1))
    rep.ok([(f['label'], f['row'], f['echelon']) for f in V['opening']['forces']] == FORCES, 'format: the opening has %s' % [(f['label'], f['row'], f['echelon']) for f in V['opening']['forces']])
    for f in V['opening']['forces']:
        k = [s for t in C.battle(f['page'])['tracks'] if t['id'] == f['id'] for s in t['steps'] if s['id'] == f['row']]
        if not k or len(k[0]['at']) != 1 or max(abs(k[0]['at'][0][i] - f['at'][i]) for i in (0, 1)) > 1e-6: rep.fail('format: %s does not stand on its row %s' % (f['label'], f['row']))
        elif (k[0]['method'], k[0]['confidence']) != (f['method'], f['confidence']): rep.fail('format: %s is rated otherwise than its row' % f['label'])
        rep.ok(f['to'] >= '1781-01-17' or '(31 Dec)' in f['label'], 'format: %s does not say its date' % f['label'])
    rep.ok({p['name']: bool(p.get('flag')) for p in V['opening']['posts']} == POSTS, 'format: the posts are %s' % V['opening']['posts'])
    for p in V['opening']['posts']:
        rep.ok([q['at'] for q in C.battle(p['page'])['places'] if q['id'] == p['id']] == [p['at']], 'format: %s is not where its page has it' % p['name'])
    rep.ok(V['opening']['fit'] == C.battle('greene-lead-up-1780')['views'][3]['fit'], "format: the opening's window is not the lead-up's View 4")
    rep.ok(V.get('glide') and (E[PAGE].get('playback') or {}).get('pace', {}).get('quiet') == {'factor': 6, 'min_seconds': 1, 'ramp_seconds': 0.5}, 'format: Cowpens lacks glide or its quiet pace (D-400)')
    rep.ok(not b.get('views') and not b.get('event_view'), 'format: the standard page carries the chapter\'s view (SR-72)')
    # Fix 13's unit sizes on this page are held by tests/pages/chapter.py (every page of the chapter)
    # the exporter refuses bad values of the event view (Fix 14)
    W = EB.load(); D = {r['setting'][6:]: r['value'] for r in W['Chapter display'] if r['playback_id'] == PAGE and r['setting'].startswith('views.')}
    VC = {k: (json.loads(v) if v[:1] in '[{' else v) for k, v in D.items()}; L = [r for r in W['Chapter view lines'] if r['playback_id'] == PAGE]; n = 0
    def refuse(what, f):
        nonlocal n
        v = copy.deepcopy(VC); l = copy.deepcopy(L); f(v, l)
        try: EB.chapter_event_view(PAGE, b, v, l, C.battle)
        except (AssertionError, KeyError): n += 1; return
        rep.fail('format: %s was not refused' % what)
    EB.chapter_event_view(PAGE, b, copy.deepcopy(VC), L, C.battle)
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
    rep.note('format: 9 lines, 5 forces, 7 posts; %d bad values refused' % n)


def opening(br, rep, w, h):
    """the opening at a size: the five forces and seven posts, on the map, clear of the box, the buttons and each other"""
    pg, errs = C.open_stepped(br, PAGE, w, h); k = pg.evaluate('__wm.keyBox()'); pg.close(); W = '%dx%d' % (w, h)
    rep.ok(k['phase'] == 'open', '%s: opens in phase %s' % (W, k['phase']))
    rep.ok(sorted(f['label'].replace(' ?', '') for f in k['forces']) == sorted(f[0] for f in FORCES), '%s: the opening draws %s' % (W, [f['label'] for f in k['forces']]))
    rep.ok(sorted(q['name'] for q in k['posts']) == sorted(POSTS), '%s: the opening draws the posts %s' % (W, [q['name'] for q in k['posts']]))
    z = k['size']; A = k['forces'] + k['posts']; bx = k['box']; ov = lambda a, b, p: a[0] < b[2] - p and b[0] < a[2] - p and a[1] < b[3] - p and b[1] < a[3] - p
    for i, f in enumerate(A):
        rep.ok(not (f['r'][0] < 0 or f['r'][1] < 0 or f['r'][2] > z['w'] or f['r'][3] > z['h']), '%s: %s is off the opening map' % (W, f['id']))
        rep.ok(not (bx and ov(f['r'], bx, 1)), '%s: %s is under the box on the opening map' % (W, f['id']))
        for u in k['ui']: rep.ok(not ov(f['r'], u, 4), '%s: %s lies under a button on the opening map' % (W, f['id']))
        for g in A[i + 1:]: rep.ok(not ov(f['r'], g['r'], 1), '%s: %s and %s lie on each other on the opening map' % (W, f['id'], g['id']))
    rep.ok(16 <= k['px'] <= 20, '%s: the box is set in %s px' % (W, k['px']))
    rep.ok(not errs, '%s: page errors: %s' % (W, errs[:2]))
    return k


def judge_play(R, rep, W):
    """one play-through from the chapter (the records of common.play)"""
    C.covered(R, rep, W)
    ph = [x['ph'] for x in R]; hold = ph.count('hold') * C.STEP / 1000; zm = ph.count('zoom') * C.STEP / 1000
    run = R[ph.index('run')] if 'run' in ph else R[0]
    rep.ok(1.8 <= hold <= 2.3, '%s: the opening stands %.1f s (2 wanted)' % (W, hold))
    rep.ok(2.8 <= zm <= 3.3, '%s: the zoom takes %.1f s (3 wanted)' % (W, zm))
    rep.ok(run['t'] <= 360.5, '%s: the clock started before the zoom ended' % W)
    moves = sum(1 for a, c in zip(R, R[1:]) if c['mv'] and not a['mv'])
    rep.ok(moves == 2, '%s: the camera moved %d times (the zoom, and once before the pursuit)' % (W, moves))
    rc = C.clock_while_camera(R); rep.ok(not rc, '%s: the clock runs while the camera moves (%d frames)' % (W, rc))
    first = {}; big = {}
    for x in R:
        for n, s in zip(x['mk'], x['ms']): first.setdefault(int(n), x); big[int(n)] = max(big.get(int(n), 1), s)
    rep.ok(sorted(first) == list(range(1, 10)), '%s: numbers that came on: %s' % (W, sorted(first)))
    for n, x in sorted(first.items()):
        st = x['ln']
        rep.ok(st[n - 1] == 'cur' and 'cur' not in st[:n - 1] + st[n:] and 'pale' not in st[:n - 1], '%s: at number %d the box reads %s' % (W, n, st))
        rep.ok(abs(x['t'] - x['lm'][n - 1]) <= 1, '%s: number %d came on at %.1f, not %.1f' % (W, n, x['t'], x['lm'][n - 1]))
    rep.ok(all(v >= 1.8 for v in big.values()), '%s: a number did not grow as it came on: %s' % (W, big))
    gaps = [round((R.index(first[n + 1]) - R.index(first[n])) * C.STEP / 1000, 2) for n in range(1, 9) if n in first and n + 1 in first]
    T = [x for x in R if any(u[0] == 'C-BR-TARL' and (u[3] or 0) > 0.02 for u in x['u'])]
    early = [x for x in R if (x['dt'] or 0) < 408 - 1e-6 and any(u[0] in ('C-BR-TARL', 'C-BR-OGIL') for u in x['u'])]
    rep.ok(not early, '%s: Tarleton is on the map at %s' % (W, early and early[0]['clock']))
    if not T or abs(T[0]['dt'] - 408) > 0.6: rep.fail('%s: Tarleton comes on at %s, not 06:48' % (W, T and T[0]['clock']))
    else: rep.ok(T[0]['road'] or (len(T) > 1 and T[1]['road']), '%s: no road is drawn behind Tarleton' % W)
    run_ = [x for x in T if 408 + 1e-6 < x['dt'] < 410.5]; ap = len(run_) * C.STEP / 1000
    rep.ok(2.5 <= ap <= 3.5, '%s: the approach takes %.1f s (about 3 wanted)' % (W, ap))
    col = ('C-BR-HQ', 'C-BR-LI', 'C-BR-LEGI', 'C-BR-7', 'C-BR-RA1', 'C-BR-RA2', 'C-BR-71', 'C-BR-LEGC', 'C-BR-17'); dep = [x for x in R if 413 - 1e-6 <= (x['dt'] or 0) <= 419.2]
    jump = (0, '', '')
    if rep.ok(dep, '%s: no frame of the deployment' % W):
        at0 = {u[0] for u in dep[0]['u']} & set(col)
        rep.ok(at0 == set(col), '%s: at 06:53 only %s have come out of the column' % (W, sorted(at0)))
        for a, c in zip(dep, dep[1:]):
            A = {u[0]: u for u in a['u']}
            for u in c['u']:
                if u[0] in col and u[0] in A: jump = max(jump, (((u[1] - A[u[0]][1]) ** 2 + (u[2] - A[u[0]][2]) ** 2) ** .5, u[0], c['clock']))
        rep.ok(jump[0] <= 8, '%s: in the deployment %s jumps %.0f px at %s' % (W, jump[1], jump[0], jump[2]))
        dl = sum(1 for x in dep if x['dt'] < 418) * C.STEP / 1000
        rep.ok(4.6 <= dl <= 5.5, '%s: the deployment takes %.1f s (about 5 wanted)' % (W, dl))
    end = R[-1]
    rep.ok(end['ln'] == [''] * 8 + ['cur'] and len(end['mk']) == 9 and end['next'], '%s: at the end the box reads %s, %d numbers, Next %s' % (W, end['ln'], len(end['mk']), end['next']))
    sec = C.seconds(R); rep.ok(LENGTH[0] <= sec <= LENGTH[1], '%s: the page takes %.0f s (%d to %d wanted)' % (W, sec, LENGTH[0], LENGTH[1]))
    rep.note('%s: page %.0f s; opening %.1f s, zoom %.1f s; number gaps %s; approach %.1f s; deployment jump %.1f px; Cowpens battle %.1f px/s'
             % (W, sec, hold, zm, gaps, ap, jump[0], C.speed(R, 412, 9999)))


def quick(br, rep):
    opening(br, rep, 1440, 900)
    R, kb, gates, errs = C.recording(br, PAGE)
    rep.ok(not errs, '1440x900: page errors: %s' % errs[:2])
    judge_play(R, rep, '1440x900')
    C.phone(br, PAGE, rep, pane_lines=9)
    C.judge_aside(br, PAGE, rep, END, ALONE)


def full(br, rep, argv):
    """the other sizes, presenter mode, Back, a reload, Start over, a link, the reader's own moves, the page alone (check_fix14's walk)"""
    C.judge_aside(br, PAGE, rep, END, ALONE, full=True)
    for w, h in C.FULL_SIZES[1:]:
        opening(br, rep, w, h); R, kb, gates, errs = C.recording(br, PAGE, w, h); judge_play(R, rep, '%dx%d' % (w, h))
    # presenter mode: holds once, on the opening; Right goes in; then the battle plays to its end with no stop
    pg, errs = C.open_stepped(br, PAGE, 1440, 900); pg.evaluate('__wm.presenter.set(true)'); pg.evaluate("document.getElementById('play').click()"); C.tick(pg, 60)
    k = pg.evaluate('__wm.keyBox()'); rep.ok(k['phase'] == 'hold' and k['held'], 'presenter: the opening does not hold (%s)' % k['phase'])
    pg.keyboard.press('ArrowRight'); C.tick(pg, 8); rep.ok(pg.evaluate('__wm.keyBox().phase') == 'zoom', 'presenter: Right on the opening does not go in')
    for _ in range(3000):
        C.tick(pg); pg.evaluate('REC()')
        k = pg.evaluate('(()=>{const k=__wm.keyBox();return [k.t,k.playing]})()')
        if k[0] >= END - 1e-6 and not k[1]: break
    R = pg.evaluate('window.R'); stops = [x['clock'] for a, x in zip(R, R[1:]) if a['pl'] and not x['pl'] and x['t'] < END - 1e-6]
    rep.ok(not stops, 'presenter: the battle stopped at %s' % stops); pg.close()
    # Back from the next page shows the end; Start over goes back to the opening
    pg, errs = C.open_stepped(br, PAGE, 1440, 900, C.CH + '#at=1781-01-17T08:30'); k = pg.evaluate('__wm.keyBox()')
    rep.ok(k['phase'] == 'run' and len(k['marks']) == 9 and [l['state'] for l in k['lines']] == [''] * 8 + ['cur'] and k['sec'] == 1 and pg.evaluate("!!(document.getElementById('nextb')&&!document.getElementById('nextb').hidden)"),
           'Back: the end state is %s' % {q: k[q] for q in ('phase', 'sec')})
    pg.evaluate("document.getElementById('restart').click()"); C.tick(pg, 6); k = pg.evaluate('__wm.keyBox()')
    rep.ok(k['phase'] == 'open' and len(k['forces']) == 5 and not k['marks'] and k['zoom'] <= 7, 'Start over: phase %s, zoom %.1f, %d forces' % (k['phase'], k['zoom'], len(k['forces']))); pg.close()
    # Morgan's own link, a jump, a drag, the + button
    pg, errs = C.open_stepped(br, PAGE, 1440, 900, C.CH + '#at=1781-01-17T06:00&map=r81t&view=-81.41733,35.13450,7.00'); k = pg.evaluate('__wm.keyBox()')
    rep.ok(k['phase'] == 'open' and len(k['forces']) == 5, "Morgan's own link opens in phase %s with %d forces" % (k['phase'], len(k['forces'])))
    pg.evaluate("document.getElementById('play').click()")
    for _ in range(1500):
        C.tick(pg)
        if pg.evaluate('__wm.keyBox().t') > 400: break
    z0 = pg.evaluate('__wm.mv.map.getZoom()'); pg.evaluate('__wm.setTime(450)'); C.tick(pg, 45); k = pg.evaluate('__wm.keyBox()')
    rep.ok([m['n'] for m in k['marks']] == [1, 2, 3, 4] and abs(k['zoom'] - z0) <= 0.02, 'a jump to 07:30 shows numbers %s' % [m['n'] for m in k['marks']])
    pg.mouse.move(700, 600); pg.mouse.down(); pg.mouse.move(600, 560, steps=4); pg.mouse.up(); C.tick(pg, 3); c1 = pg.evaluate('__wm.keyBox().center'); C.tick(pg, 120); c2 = pg.evaluate('__wm.keyBox().center')
    rep.ok(abs(c1[0] - k['center'][0]) >= 1e-5, 'a drag did not move the map'); rep.ok(abs(c2[0] - k['center'][0]) <= 2e-5, 'after a drag the camera did not come back')
    pg.evaluate("document.getElementById('zin').click()"); C.tick(pg, 120); rep.ok(pg.evaluate('__wm.mv.map.getZoom()') >= k['zoom'] + 0.3, '+ does not bring the map closer'); pg.close()
    # the page alone
    pg, errs = C.open_stepped(br, PAGE, 1440, 900, ''); k = pg.evaluate("({k:__wm.keyBox(),b:!!document.getElementById('vwbox'),l:[...document.querySelectorAll('#ov .ulab')].map(x=>x.textContent),z:__wm.mv.map.getZoom()})")
    rep.ok(not (k['k'] or k['b'] or k['l'] or k['z'] < 10), 'opened without the chapter: %s' % k); pg.close()


if __name__ == '__main__':
    sys.exit(C.run(sys.modules[__name__], sys.argv[1:]))
