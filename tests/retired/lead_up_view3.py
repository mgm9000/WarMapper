"""[A part of tests/pages/lead_up.py (21 Dec 2026, the check diet): until then tests/views/check_fix6.py. Its comparisons with "main as the fix found it"
are cut (tests/pages/data_guard.py and tests/preview/check_preview.py ask that of every branch against origin/main); its rules are kept.]

Checks for Fix 6 of the HIST 340 Greene lead-up (13 Dec 2026; Fix 6 of claude/hist-340-greene-lead-up-fixes2-prompt.md).

  python3 tests/pages/parts/lead_up_view3.py      the data checks, then the lead-up preview page (playbacks/greene-lead-up-1780) in headless Chrome

  - workbook row 9: View 2's box line 5 is Morgan's words, the "DRAFT FOR MORGAN" mark is gone from the page's view lines, and "13 of 18"
    is true: of the 18 clashes tied to that line 13 are won_by US and 5 are won_by CR; the line keeps its two icons (red square, blue circle);
    the box at 1280 by 720, 1440 by 900 and 1920 by 1080 is no longer than it was (overflow at most 144, 14 and 0 px on main);
  - View 3 about 20% faster: stepper.3.seconds is 39 and the ride, from the first frame to the end of the last number, takes about 39 s;
  - View 3's slow move: stepper.3.end_fit and end_seconds are set, View 3's places stay as before (no restriction, so every page place incl. Savannah is drawn); after the last
    number the camera makes one move of about 6 s; at its end Savannah is on the map beside the box and named, nothing is under the box, the
    colony names that were drawn before the move and are Morgan's (NORTH CAROLINA, MA, CT, NJ, DE) are still drawn, and number 8 at
    Charlotte is still on the map; Back from View 4 shows View 3 at its own camera; Next from the end of View 3 goes on to View 4.
"""
import json, os, sys, time
import os, sys; sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))); import fonts_ready  # noqa: E402,F401  every page opened here waits for its fonts

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, os.path.join(ROOT, 'tests', 'preview')); sys.path.insert(0, os.path.join(ROOT, 'tests', 'views')); sys.path.insert(0, os.path.join(ROOT, 'tools'))
sys.path.insert(0, HERE); import lead_up_beats as C5

PB = 'greene-lead-up-1780'
LINE5 = 'Numerous raids and skirmishes throughout this period. Americans win 13 of 18.'   # Morgan's own edit of 15 Dec 2026 (his upload of View lines, commit 0cc7f9b); Fix 11 follows his words
BOX_MAX = {(1280, 720): 144, (1440, 900): 14, (1920, 1080): 0}     # View 2's box overflow on main (0d01c7b), the most it may be now
SIZES = ((1280, 720), (1440, 900), (1920, 1080))
KEPT_NAMES = ('NORTH CAROLINA', 'MA', 'CT', 'NJ', 'DE')
BOXJS = """(function(){var b=document.getElementById('vwbox'),l=b&&b.querySelectorAll('.vwl')[4];
 return {sh:b.scrollHeight,ch:b.clientHeight,text:l?l.textContent.replace(/^5/,'').trim():null,icons:l?l.querySelectorAll('svg.oic').length:0}})()"""
EIGHT = """(function(){var v=__wm.views(),z=__wm.mv.map.getContainer().getBoundingClientRect(),n=null;
 [].forEach.call(document.querySelectorAll('g.vwmk'),function(g){if(g.textContent.trim()==='8'){var b=g.getBoundingClientRect();n=[b.left-z.left,b.top-z.top,b.right-z.left,b.bottom-z.top]}});
 return {r:n,w:z.width,h:z.height,box:v.box}})()"""


def data_checks():
    import data_io
    fails = []; notes = []
    sheet = {s: [dict(zip(h, r)) for r in rows] for s, h, rows in data_io.read('Revolutionary War')}
    L = {(str(r['view']), str(r['order'])): r for r in sheet['View lines'] if r['playback_id'] == PB}
    five = L[('2', '5')]
    if five['text'] != LINE5: fails.append('data: View 2 line 5 reads %r' % five['text'])
    for r in L.values():
        for k in ('how written', 'notes'):
            if 'DRAFT FOR MORGAN' in (r.get(k) or ''): fails.append('data: "DRAFT FOR MORGAN" still on view %s line %s' % (r['view'], r['order']))
    clashes = {r['clash_id']: r for r in sheet['Clashes']}
    ties = [t.strip() for t in five['tie'].split(';')]
    won = {'US': 0, 'CR': 0}
    for t in ties:
        if t not in clashes: fails.append('data: line 5 names %s, not a clash' % t)
        else: won[clashes[t]['won_by']] = won.get(clashes[t]['won_by'], 0) + 1
    if len(ties) != 18 or won['US'] != 13 or won['CR'] != 5: fails.append('data: "13 of 18" does not hold: %d clashes, %s' % (len(ties), won))
    notes.append('data: line 5 ties %d clashes, won_by US %d, CR %d' % (len(ties), won['US'], won['CR']))
    built = json.load(open(os.path.join(ROOT, 'playbacks', PB, 'battle.json'), encoding='utf-8'))['views']
    v3 = [v for v in built if v['n'] == 3][0]
    if v3.get('seconds') != 39: fails.append('built: View 3 seconds is %r (39 wanted)' % v3.get('seconds'))
    if v3.get('end_seconds') != 6 or not v3.get('end_fit') or len(v3['end_fit']) != 4: fails.append('built: View 3 end_fit / end_seconds %r / %r' % (v3.get('end_fit'), v3.get('end_seconds')))
    # D-233 kept View 3 on every place of the page; Fix 7b (D-249) writes that list out, every place but View 2's Hillsborough (GLP38)
    allp = [p['id'] for p in json.load(open(os.path.join(ROOT, 'playbacks', PB, 'battle.json'), encoding='utf-8'))['places']]
    want3 = [x for x in allp if x != 'GLP38']
    if (v3.get('places') or allp) != want3: fails.append('built: View 3 places %r (every page place but GLP38 is wanted)' % v3.get('places'))
    pl = [r for r in sheet['Control places'] if 'GLP17' in [str(x) for x in r.values()]]
    if not pl or 'Savannah' not in [str(x) for x in pl[0].values()]: fails.append('data: GLP17 is not Savannah')
    return fails, notes


def ready(pg, i=None, secs=1.5):
    """Fix 22 (SC-19): wait for the page itself, not for a fixed time: the player is up, the wanted view is the one standing (when `i` is given),
    and the camera has stopped. A fixed sleep failed now and then when the machine was busy."""
    cond = "(function(){return window.__wm&&__wm.views&&__wm.views()&&__wm.mv&&__wm.mv.map&&!__wm.mv.map.isMoving()%s})()" % ('' if i is None else '&&__wm.views().i===%d' % i)
    try: pg.wait_for_function(cond, timeout=90000, polling=250)
    except Exception: pass   # the checks that follow say what is wrong
    pg.wait_for_timeout(int(secs * 1000))


def browser(serve):
    from playwright.sync_api import sync_playwright
    fails = []; notes = []
    srv, port = serve(); url = 'http://127.0.0.1:%d%s' % (port, C5.BASE)
    exe = next((p for p in ('/usr/bin/google-chrome', '/usr/bin/chromium') if os.path.exists(p)), None)
    with sync_playwright() as pw:
        br = pw.chromium.launch(executable_path=exe, args=['--use-gl=swiftshader', '--enable-webgl', '--ignore-gpu-blocklist']) if exe else pw.chromium.launch()
        for w, h in SIZES:
            tag = '%dx%d' % (w, h)
            # View 2's box
            pg = br.new_page(viewport={'width': w, 'height': h}); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
            pg.goto(url + '#vw=2'); ready(pg, 1, 3)
            b = pg.evaluate(BOXJS); over = b['sh'] - b['ch']
            if b['text'] != LINE5: fails.append('%s View 2 line 5 reads %r' % (tag, b['text']))
            if b['icons'] != 2: fails.append('%s View 2 line 5 draws %d icons (2 wanted)' % (tag, b['icons']))
            if over > BOX_MAX[(w, h)]: fails.append('%s View 2 box overflows by %d px (%d on main)' % (tag, over, BOX_MAX[(w, h)]))
            notes.append('%s View 2 box overflow %d px (main: %d)' % (tag, over, BOX_MAX[(w, h)]))
            pg.close()
            # View 3: Next from View 2, the ride and the move
            pg = br.new_page(viewport={'width': w, 'height': h}); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
            pg.add_init_script(C5.PROBE); pg.goto(url + '#vw=2'); ready(pg, 1, 2)
            pg.click('#vwnext'); t0 = time.time(); rec = []; names0 = None; own = None
            while time.time() - t0 < 80:
                s = pg.evaluate(C5.NOW); s['s'] = time.time() - t0; rec.append(s)
                if s['phase'] == 'play' and own is None: own = (s['c'], s['z']); names0 = pg.evaluate(C5.CLEAR)['names']
                if s['phase'] == 'end' and s['s'] > 3 and not pg.evaluate('__wm.mv.map.isMoving()') and any(x['phase'] == 'end' and x['s'] < s['s'] - 7.5 for x in rec): break
                pg.wait_for_timeout(100)
            play = [s for s in rec if s['phase'] == 'play']
            if not play: fails.append('%s View 3 never played' % tag); pg.close(); continue
            ride = play[-1]['s'] - play[0]['s']
            if not 36.0 < ride < 42.0: fails.append('%s View 3 ride took %.1f s (about 39 wanted)' % (tag, ride))
            notes.append('%s View 3 ride %.1f s' % (tag, ride))
            ends = [s for s in rec if s['phase'] == 'end']
            beat_end = ends[0]['s'] if ends else None
            if beat_end is None: fails.append('%s View 3 never reached its end' % tag)
            else:
                moving = [s['s'] for s in ends if abs(s['c'][0] - rec[-1]['c'][0]) + abs(s['c'][1] - rec[-1]['c'][1]) > 1e-4]
                if not moving: fails.append('%s View 3: no slow move after the last number' % tag)
                else:
                    d = moving[-1] - beat_end
                    if not 4.5 < d < 7.5: fails.append('%s View 3: the slow move took %.1f s (6 wanted)' % (tag, d))
                    notes.append('%s View 3: the slow move took about %.1f s' % (tag, d))
                still = [s for s in play if abs(s['c'][0] - own[0][0]) + abs(s['c'][1] - own[0][1]) + abs(s['z'] - own[1]) > 1e-3]
                if still: fails.append('%s View 3: the camera moved during the ride' % tag)
            c = pg.evaluate(C5.CLEAR)
            if c['under']: fails.append('%s View 3 after the move: under the box: %s' % (tag, c['under'][:5]))
            if not (c['box'][2] + 10 < c['sav'][0] < c['w'] - 60 and 20 < c['sav'][1] < c['h'] - 20) or not c['savName']: fails.append('%s View 3 after the move: Savannah not in view and named (%s)' % (tag, c['sav']))
            lost = [n for n in KEPT_NAMES if n in (names0 or []) and n not in c['names']]
            if lost: fails.append('%s View 3 after the move: %s no longer drawn' % (tag, ', '.join(lost)))
            e8 = pg.evaluate(EIGHT)
            if not e8['r'] or not (0 <= e8['r'][0] and e8['r'][2] <= e8['w'] and 0 <= e8['r'][1] and e8['r'][3] <= e8['h']): fails.append('%s View 3 after the move: number 8 is not on the map (%s)' % (tag, e8['r']))
            if 8 not in rec[-1]['marks']: fails.append('%s View 3 after the move: number 8 is not drawn' % tag)
            # Next goes on to View 4, and Back from View 4 shows View 3 at its own camera
            pg.click('#vwnext'); ready(pg, 3, 2)
            if pg.evaluate('__wm.views().i') != 3: fails.append('%s: Next from the end of View 3 did not reach View 4' % tag)
            pg.click('#vwback'); ready(pg, 2, 2)
            now = pg.evaluate(C5.NOW)
            if now['i'] != 2: fails.append('%s: Back from View 4 did not reach View 3' % tag)
            elif abs(now['c'][0] - own[0][0]) > 0.05 or abs(now['c'][1] - own[0][1]) > 0.05 or abs(now['z'] - own[1]) > 0.03:
                fails.append('%s Back to View 3: the camera is not the view\'s own (centre %s zoom %.2f, own %s %.2f)' % (tag, now['c'], now['z'], own[0], own[1]))
            if errs: fails.append('%s View 3: page errors: %s' % (tag, '; '.join(errs[:3])))
            pg.close()
        br.close()
    return fails, notes


def main():
    import check_preview_browser as CP
    fails, notes = data_checks()
    if '--format' in sys.argv:   # 21 Dec 2026 (the check diet): the rows and the exporter's refusals alone, for the quick tier
        for n in notes: print('    ' + n)
        for x in fails: print('FAIL ' + x)
        return 1 if fails else 0
    f2, n2 = browser(CP.serve)
    fails += f2; notes += n2
    for n in notes: print('    ' + n)
    if fails:
        for f in fails: print('FAIL ' + f)
        return 1
    print('fix 6: all checks kept'); return 0


if __name__ == '__main__':
    sys.exit(main())
