r"""The regression check of Guilford Courthouse (`guilford-courthouse`), opened from the HIST 340 Greene chapter and alone (21 Dec 2026, the check
diet: what check_fix19, check_fix22 and check_fix23 asked of this page, without the snapshots of the day each fix was built).

  python3 tests/pages/guilford.py                the quick tier: the rows and settings (no browser), the page played through at 1440x900, a phone
  python3 tests/pages/guilford.py --tier full    and two more sizes, presenter mode, Back, reloads, Start over, a jump and a drag, the page alone

Rules and decisions:
  - D-333..D-341 (Fix 19, Morgan 16 Dec 2026 "play like Cowpens"): the nine approved lines, sourced and tied; the opening is the campaign page's last
    window with Greene and Cornwallis at their last rows; it stands 2 s, the zoom takes 3 s; the camera moves three times (the zoom, 10:12, 16:05);
    no stop; the British deployment about 5 s, every unit under way from its first frame; the retreat's units in the column before the last view;
    the wide ending's two routes clear of the box; Gate II, Next and the box together at the end;
  - SR-65 and D-397..D-405 (Fix 23, SC-14): the page 115 to 135 s; numbers at least 2 s apart but 7 and 8, never under 1 s; in the two deployments
    and the retreat no symbol over 8 px a frame, elsewhere 20 (in proportion at other sizes); the clock never runs while the camera moves (SR-58);
  - SR-66: nothing under the box, no number on a symbol, a line, a number or a button;
  - SR-72: alone, no box, no numbers, the two armies' own labels;
  - D-367..D-386 (Fix 21) and D-387..D-396 (Fix 22): a phone has no box, a card, the nine lines in the pane, no source lines; Gate II's scorecard fits.
  - D-453 (27 Dec 2026): opened alone, no box hops as it is moved aside to make room, and the page keeps its length (common.judge_aside);
"""
import copy, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C

PAGE = 'guilford-courthouse'; CAMP = 'greene-carolina-campaign'; END = 975
APPROVED = [
    ('GCE03', 'GP22', "**New Garden:** Lee fights Tarleton's advance guard."), ('GCE05', 'GP12', '**Greene forms** two lines of militia and one of Continentals.'),
    ('GCE06', 'GP210', '**The British deploy** astride the road as the guns trade fire.'), ('GCE07', 'GP161', '**The first line** fires, then breaks; most of the militia run.'),
    ('GCE09', 'GP09', '**The second line:** Virginia militia hold in the woods, then break.'), ('GCE11', 'GP143', '**Webster attacks the third line** and is thrown back, mortally wounded.'),
    ('GCE12', 'GP193', '**The Guards break the 2nd Maryland;** Greene orders the retreat.'), ('GCE13', 'GP60', '**Counterattack:** Washington and the 1st Maryland drive back the Guards.'),
    ('GCE15', 'GP77', '**Greene retreats** in good order, but leaves his four guns.')]
FORCES = [('Greene', 'GC-GR-13', 'army'), ('Cornwallis', 'GC-CW-18', 'army')]
BRITISH = ('G-BR-HQ', 'G-BR-33', 'G-BR-71', 'G-BR-BOSE', 'G-BR-1GDS', 'G-BR-2GDS', 'G-BR-GREN', 'G-BR-RA', 'G-BR-23', 'G-BR-JAG', 'G-BR-GLI', 'G-BR-TARL')
GATE = "(()=>{const p=document.getElementById('panel').textContent;return {gate:/Gate II/i.test(p)&&/The race to the Dan/.test(p),rows:document.querySelectorAll('#panel .chsc tbody tr').length,next:!!document.querySelector('#panel .cbl.on [data-lnk]')}})()"
AFTER = "[...document.querySelectorAll('#ov .after path')].map(p=>{const r=p.getBoundingClientRect(),w=document.getElementById('ov').getBoundingClientRect();return [r.left-w.left,r.top-w.top,r.right-w.left,r.bottom-w.top]})"

ALONE = 292.0                  # the page's seconds opened alone, from play to the end (27 Dec 2026, D-453)


def formats(rep):
    import export_battles as EB
    E = {e['page']: e for e in C.chapter()['playbacks']}; V = E[PAGE].get('event_view'); b = C.battle(PAGE)
    if not rep.ok(V, 'format: the chapter gives %s no event_view' % PAGE): return
    ev = {e['id']: e for e in b['events']}; got = [(x['event'], x['row'], x['text']) for x in V['lines']]
    rep.ok(got == APPROVED, 'format: the lines are not the approved ones (D-334): %s' % [g for g, a in zip(got, APPROVED) if g != a])
    for i, x in enumerate(V['lines']):
        rep.ok(x['number'] == i + 1 and x['sources'] and x['at'] == ev[x['event']]['at'] and x['row'] in ev[x['event']]['steps'], 'format: line %d is not numbered, sourced and tied to its event' % (i + 1))
    O = V['opening']; rep.ok(O['fit'] == E[CAMP]['views'][-1]['fit'], "format: the opening's window is not the campaign page's last view")
    rep.ok([(f['label'], f['row'], f['echelon']) for f in O['forces']] == FORCES and not O['posts'], 'format: the opening has %s' % [(f['label'], f['row']) for f in O['forces']])
    for f in O['forces']:
        k = [t for t in C.battle(CAMP)['tracks'] if t['id'] == f['id']][0]['steps'][-1]
        rep.ok(k['id'] == f['row'] and max(abs(k['at'][0][i] - f['at'][i]) for i in (0, 1)) <= 1e-6 and (k['method'], k['confidence']) == (f['method'], f['confidence']), 'format: %s is not at its last row on the campaign page' % f['label'])
    rep.ok([g['id'] for g in E[PAGE].get('gates') or []] == ['GRG2'], 'format: Gate II is gone')
    pc = {x['from'][11:]: x['rate'] for x in V['pace']}; rep.ok(pc.get('12:44') == 4.5, "format: Guilford's battle from 12:44 runs at %s minutes a second (4.5 wanted, D-398)" % pc.get('12:44'))
    rep.ok(float((E[PAGE].get('playback') or {}).get('after', {}).get('grow_seconds') or 0) == 4, "format: Guilford's routes after the battle do not grow in 4 s (D-402)")
    rep.ok(not b.get('views') and not b.get('event_view'), "format: the standard page carries the chapter's view (SR-72)")
    W = EB.load(); D = {r['setting'][6:]: r['value'] for r in W['Chapter display'] if r['playback_id'] == PAGE and r['setting'].startswith('views.')}
    VC = {k: (json.loads(v) if v[:1] in '[{' else v) for k, v in D.items()}; L = [r for r in W['Chapter view lines'] if r['playback_id'] == PAGE]; n = 0
    EB.chapter_event_view(PAGE, b, copy.deepcopy(VC), copy.deepcopy(L), C.battle)
    def refuse(what, f):
        nonlocal n
        v = copy.deepcopy(VC); f(v)
        try: EB.chapter_event_view(PAGE, b, v, copy.deepcopy(L), C.battle)
        except (AssertionError, KeyError): n += 1; return
        rep.fail('format: %s was not refused' % what)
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
    rep.note('format: 9 lines, 2 forces; %d bad values refused' % n)


def atend(pg, rep, W, sec=2):
    k = pg.evaluate('__wm.keyBox()')
    rep.ok([l['state'] for l in k['lines']] == [''] * 8 + ['cur'] and pg.evaluate("!!(document.getElementById('nextb')&&!document.getElementById('nextb').hidden)") and k['sec'] == sec,
           '%s: at the end the box reads %s, camera %s' % (W, [l['state'] for l in k['lines']], k['sec']))
    g = pg.evaluate(GATE); rep.ok(g['gate'] and g['rows'] == 8 and g['next'], '%s: Gate II at the end: %s' % (W, g))
    R = pg.evaluate(AFTER); bx = k['box']; ov = lambda a, b: a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]
    rep.ok(len(R) == 6, '%s: the ending draws %d parts of the two routes, not 6' % (W, len(R)))
    rep.ok(not (bx and any(ov(r, bx) for r in R)), '%s: a route of the ending runs under the box' % W)


def judge_play(R, rep, W, size):
    C.covered(R, rep, W)
    ph = [x['ph'] for x in R]; hold = ph.count('hold') * C.STEP / 1000; zm = ph.count('zoom') * C.STEP / 1000
    rep.ok(1.8 <= hold <= 2.3 and 2.8 <= zm <= 3.3, '%s: the opening stands %.1f s and the zoom takes %.1f s (2 and 3 wanted)' % (W, hold, zm))
    rep.ok('run' in ph and R[ph.index('run')]['t'] <= 481, '%s: the clock started before the zoom ended' % W)
    mv = [x['clock'] for a, x in zip(R, R[1:]) if x['mv'] and not a['mv']]
    rep.ok(len(mv) == 3 and mv[1] == '10:12' and mv[2] == '16:05', '%s: the camera moved at %s (the zoom, 10:12 and 16:05 wanted)' % (W, mv))
    rc = C.clock_while_camera(R); rep.ok(not rc, '%s: the clock runs while the camera moves (%d frames)' % (W, rc))
    z = {'w': size[0], 'h': size[1]}; zooms = [x['c'][2] for x in R[-400:-200]] or [13.97]
    scale = max(1, 2 ** (max(zooms) - 13.97)); still = 0; worst = {'deploy': (0,), 'open': (0,), 'retreat': (0,), 'rest': (0,)}
    for a, c in zip(R, R[1:]):
        if c['ph'] != 'run': continue
        cam = a['mv'] or c['mv']
        still = still + 1 if c['t'] - a['t'] < 1e-9 and not cam and c['pl'] else 0
        if still == 5: rep.fail('%s: the clock stops at %s' % (W, c['clock']))
        if cam: continue
        A = {u[0]: u for u in a['u']}; part = 'open' if 615 <= c['dt'] <= 645.5 else 'deploy' if 754 <= c['dt'] <= 764.5 else 'retreat' if 936 <= c['dt'] <= 965 else 'rest'
        for u in c['u']:
            if u[0] not in A or not (-13 < u[1] < z['w'] + 13 and -10 < u[2] < z['h'] + 19): continue
            if part == 'open' and (u[0] in ('G-US-LEEC', 'G-US-LEEI', 'G-US-CAMP') or u[0].startswith('G-BR')): continue
            d = ((u[1] - A[u[0]][1]) ** 2 + (u[2] - A[u[0]][2]) ** 2) ** .5; worst[part] = max(worst[part], (d, u[0], c['clock']))
    for q, lim in (('deploy', 8), ('retreat', 8), ('open', 8 * scale), ('rest', 20 * scale)):
        if worst[q][0] > lim: rep.fail('%s: %s moves %.1f px in a frame at %s (%s, %.0f allowed)' % (W, worst[q][1], worst[q][0], worst[q][2], q, lim))
    dep = [x for x in R if 754 - 1e-6 <= (x['dt'] or 0) < 764]; dl = len(dep) * C.STEP / 1000
    if rep.ok(len(dep) > 1, '%s: no frame of the British deployment' % W):
        at0 = {u[0] for u in dep[1]['u']}; rep.ok(set(BRITISH) <= at0, '%s: at 12:34 these have not come out of the column: %s' % (W, sorted(set(BRITISH) - at0)))
    rep.ok(4.5 <= dl <= 5.5, '%s: the British deployment takes %.1f s (about 5 wanted)' % (W, dl))
    late = [x for x in R if (x['dt'] or 0) > 965.3 and any(u[0] in ('G-US-LEEC', 'G-US-LEEI', 'G-US-GREEN', 'G-US-HQ') for u in x['u'])]
    rep.ok(not late, '%s: a unit is still closing into the column at %s' % (W, late and late[0]['clock']))
    first = {}; big = {}
    for x in R:
        for n, s in zip(x['mk'], x['ms']): first.setdefault(int(n), x); big[int(n)] = max(big.get(int(n), 1), s)
    rep.ok(sorted(first) == list(range(1, 10)), '%s: numbers that came on: %s' % (W, sorted(first)))
    rep.ok(all(v >= 1.8 for v in big.values()), '%s: a number did not grow as it came on: %s' % (W, big))
    for n, x in first.items():
        st = x['ln']
        rep.ok(st[n - 1] == 'cur' and 'cur' not in st[:n - 1] + st[n:] and 'pale' not in st[:n - 1], '%s: at number %d the box reads %s' % (W, n, st))
        rep.ok(abs(x['t'] - x['lm'][n - 1]) <= 1, '%s: number %d came on at %.1f, not %.1f' % (W, n, x['t'], x['lm'][n - 1]))
    gap = [round((R.index(first[n + 1]) - R.index(first[n])) * C.STEP / 1000, 2) for n in range(1, 9) if n in first and n + 1 in first]
    g78 = gap[6] if len(gap) > 6 else 9; rest = gap[:6] + gap[7:]
    rep.ok(rest and min(rest) >= 2 and g78 >= 1, '%s: numbers come on %.2f s apart (7 and 8: %.2f s; 2 and 1 wanted, D-404)' % (W, min(rest or [0]), g78))
    sec = C.seconds(R); rep.ok(115 <= sec <= 135, '%s: the page takes %.0f s (115 to 135 wanted since Fix 23)' % (W, sec))
    rep.note('%s: page %.0f s; opening %.1f s, zoom %.1f s; camera at %s; gaps %s; deployment %.1f s; most px a frame: %s; Guilford battle %.1f px/s'
             % (W, sec, hold, zm, mv, gap, dl, ', '.join('%s %.1f' % (q, v[0]) for q, v in worst.items()), C.speed(R, 764, 9999)))


def opening(br, rep, w, h):
    pg, errs = C.open_stepped(br, PAGE, w, h); k = pg.evaluate('__wm.keyBox()'); W = '%dx%d' % (w, h)
    rep.ok(k['phase'] == 'open' and sorted(f['label'] for f in k['forces']) == ['Cornwallis', 'Greene'], '%s: opens in phase %s with %s' % (W, k['phase'], [f['label'] for f in k['forces']]))
    rep.ok(16 <= k['px'] <= 20 and not k['over'], '%s: the box is set in %s px and is %s px too long' % (W, k['px'], k['over']))
    bw, snug = pg.evaluate("(()=>{const b=document.getElementById('vwbox');return [b.offsetWidth,b.classList.contains('snug')]})()")   # D-423 (b): set closer and wider only where it would scroll
    rep.ok(bw <= 470 and snug == (h < 900), '%s: the box is %s px wide, set closer: %s' % (W, bw, snug))
    pg.close()


def at_end(br, rep, w, h):
    """the page left at its end, as a reader who played it sees it (the recording ends there)"""
    pg, errs = C.open_stepped(br, PAGE, w, h); C.play(pg, PAGE); C.tick(pg, 90); atend(pg, rep, '%dx%d end' % (w, h)); pg.close()


def quick(br, rep):
    opening(br, rep, 1440, 900)
    R, kb, gates, errs = C.recording(br, PAGE); rep.ok(not errs, '1440x900: page errors: %s' % errs[:2])
    judge_play(R, rep, '1440x900', (1440, 900))
    pg, errs = C.open_stepped(br, PAGE, 1440, 900, C.CH + '#at=1781-03-15T16:15'); C.tick(pg, 10); atend(pg, rep, 'Back'); pg.close()
    C.phone(br, PAGE, rep, pane_lines=9)
    C.judge_aside(br, PAGE, rep, END, ALONE)


def full(br, rep, argv):
    C.judge_aside(br, PAGE, rep, END, ALONE, full=True)
    at_end(br, rep, 1440, 900)
    for w, h in C.FULL_SIZES[1:]:
        opening(br, rep, w, h); R, kb, gates, errs = C.recording(br, PAGE, w, h); judge_play(R, rep, '%dx%d' % (w, h), (w, h))
    pg, errs = C.open_stepped(br, PAGE, 1440, 900); pg.evaluate('__wm.presenter.set(true)'); pg.evaluate("document.getElementById('play').click()"); C.tick(pg, 60)
    k = pg.evaluate('__wm.keyBox()'); rep.ok(k['phase'] == 'hold' and k['held'], 'presenter: the opening does not hold (%s)' % k['phase'])
    pg.keyboard.press('ArrowRight')
    for _ in range(3000):
        C.tick(pg); pg.evaluate('REC()'); q = pg.evaluate('(()=>{const k=__wm.keyBox();return [k.t,k.playing]})()')
        if q[0] >= END - 1e-6 and not q[1]: break
    R = pg.evaluate('window.R'); stops = [x['clock'] for a, x in zip(R, R[1:]) if a['pl'] and not x['pl'] and x['t'] < END - 1e-6]
    rep.ok(not stops, 'presenter: the battle stopped at %s' % stops); C.tick(pg, 90); atend(pg, rep, 'presenter'); pg.close()
    pg, errs = C.open_stepped(br, PAGE, 1440, 900, C.CH + '#at=1781-03-15T16:15'); pg.evaluate("document.getElementById('restart').click()"); C.tick(pg, 6); k = pg.evaluate('__wm.keyBox()')
    rep.ok(k['phase'] == 'open' and len(k['forces']) == 2 and not k['marks'] and k['zoom'] <= 10, 'Start over: phase %s, zoom %.1f, %d forces' % (k['phase'], k['zoom'], len(k['forces'])))
    rep.ok(not pg.evaluate(GATE)['gate'], 'Start over: the gate is still in the pane')
    pg.evaluate('__wm.begin();__wm.setTime(%d)' % END); C.tick(pg, 60); pg.wait_for_timeout(700); C.tick(pg, 10); hs = pg.evaluate('location.hash'); pg.close()
    pg, errs = C.open_stepped(br, PAGE, 1440, 900, C.CH + hs); C.tick(pg, 10); atend(pg, rep, 'a reload of the end', -1); pg.close()
    pg, errs = C.open_stepped(br, PAGE, 1440, 900, C.CH + '#at=1781-03-15T08:00'); rep.ok(pg.evaluate('__wm.keyBox().phase') == 'open', 'a reload of the opening opens in another phase')
    pg.evaluate('__wm.begin();__wm.setTime(857)'); C.tick(pg, 60); k = pg.evaluate('__wm.keyBox()')
    rep.ok([m['n'] for m in k['marks']] in ([2, 3, 4, 5], [1, 2, 3, 4, 5]), 'a jump to 14:17 shows numbers %s' % [m['n'] for m in k['marks']])
    pg.mouse.move(700, 600); pg.mouse.down(); pg.mouse.move(600, 560, steps=4); pg.mouse.up(); C.tick(pg, 3); c1 = pg.evaluate('__wm.keyBox().center'); C.tick(pg, 120); c2 = pg.evaluate('__wm.keyBox().center')
    rep.ok(abs(c1[0] - k['center'][0]) >= 1e-5 and abs(c2[0] - k['center'][0]) <= 2e-5, 'a drag did not move the map, or the camera did not come back'); pg.close()
    pg, errs = C.open_stepped(br, PAGE, 1440, 900, ''); k = pg.evaluate("({k:__wm.keyBox(),b:!!document.getElementById('vwbox'),l:[...document.querySelectorAll('#ov .ulab')].map(x=>x.textContent)})")
    rep.ok(not (k['k'] or k['b'] or sorted(k['l']) != ["Cornwallis's army", "Greene's army"]), 'opened without the chapter: %s' % k); pg.close()


if __name__ == '__main__':
    sys.exit(C.run(sys.modules[__name__], sys.argv[1:]))
