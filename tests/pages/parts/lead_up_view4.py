r"""[A part of tests/pages/own/greene_lead_up_1780.py (21 Dec 2026, the check diet): until then tests/views/check_fix12.py. Its comparisons with "main as the fix found it"
are cut (tests/pages/data_guard.py and tests/preview/check_preview.py ask that of every branch against origin/main); its rules are kept.]

Checks for Fix 12 of the HIST 340 Greene chapter (15 Dec 2026): the lead-up's View 4 and Gate 0.

Morgan, 15 Dec 2026, 18:44 PT: "For View 4 and Gate 0 change Greene's symbol from HQ to an Army 'XXXX'." "Remove the Gate 0 - 31 Dec 1780 view. It's not
needed." Done in this fix: Greene on View 4 (his own track, GL-GR4: echelon army, frame hq-cross since Fix 12b) and Gate 0 off (Chapter display gates.off).
Fix 12b (Morgan, 15 Dec 2026, 21:47 PT: "add the cross and keep the HQ in the box"; "Dash and indent: just for the Greene Line"): the frame holds the
infantry cross and keeps the HQ; View 4's first line is kind plain (no dash, no indent). The supply line's number 6 at two places, held here, was built in Fix 18.

  python3 tests/pages/parts/lead_up_view4.py           the lead-up from the chapter in headless Chrome at 1440x900, 1920x1080, 1280x720, 390x844
  python3 tests/pages/parts/lead_up_view4.py --quick   1440x900 only

  - browser, the lead-up from the chapter at View 4:
    - Greene's symbol is an army frame (XXXX above it) with the infantry cross and the word HQ in it (no staff); Cornwallis's army frame has the cross and no HQ;
      View 4's first box line has no dash and no indent, its supply line is number 6 (Fix 18); the plan "cover Cross Creek" is still drawn
      from Greene's symbol; the numbers 1 to 6 are on the map, 6 at two places; nothing is under the box; Greene's symbol covers no number or other force;
    - Views 1 and 3 still draw Greene as HQ;
"""
import os, sys, functools, http.server, socketserver, threading
import os, sys; sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))); import fonts_ready  # noqa: E402,F401  every page opened here waits for its fonts

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(ROOT, 'tools')); sys.path.insert(0, os.path.join(ROOT, 'pipeline'))
sys.path.insert(0, os.path.dirname(HERE)); import common as C   # C.CLEAR

CH = 'hist-340-greene'; LU = 'greene-lead-up-1780'
PAGE = '/playbacks/%s/' % LU
SIZES = ((1440, 900), (1920, 1080), (1280, 720), (390, 844))

ECH = """(function(){var out=[];document.querySelectorAll('text.ech:not(.in)').forEach(function(t){var g=t.parentNode;if(t.textContent!=='')out.push([t.textContent,g.querySelectorAll('path').length,g.getBoundingClientRect().toJSON(),!![].some.call(g.querySelectorAll('text.ech.in'),function(q){return q.textContent==='HQ'})])});
 var marks=[].map.call(document.querySelectorAll('g.vwmk'),function(g){return g.getBoundingClientRect().toJSON()});
 var txt=[].map.call(document.querySelectorAll('text'),function(t){return t.textContent});
 var v=__wm.views(),b=document.getElementById('vwnext');
 return {ech:out,marks:marks,txt:txt,intents:__wm.intents().map(function(x){return x.intent}),n:v.n,i:v.i,gate:!!v.gate,
   steps:[].map.call(document.querySelectorAll('.vwsteps button'),function(q){return q.textContent}),next:b?b.textContent:'',chGates:__wm.chapter().gates.length,
   phone:!!v.phone,lines:[].map.call(document.querySelectorAll('.vwbox .vwl'),function(l){return {plain:l.classList.contains('plain'),n:l.querySelector('.vwn')?l.querySelector('.vwn').textContent:null,x:l.querySelector('.vwt').getBoundingClientRect().left-l.getBoundingClientRect().left}})}})()"""


def serve():
    h = functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT); h.log_message = lambda *a: None
    s = socketserver.ThreadingTCPServer(('127.0.0.1', 0), h); s.daemon_threads = True
    threading.Thread(target=s.serve_forever, daemon=True).start(); return s, s.server_address[1]


def over(a, b): return a['left'] < b['right'] and a['right'] > b['left'] and a['top'] < b['bottom'] and a['bottom'] > b['top']


def browser(sizes):
    from playwright.sync_api import sync_playwright
    fails, notes = [], []
    srv, port = serve(); base = 'http://127.0.0.1:%d' % port
    exe = next((p for p in ('/usr/bin/google-chrome', '/usr/bin/chromium') if os.path.exists(p)), None)
    with sync_playwright() as pw:
        br = pw.chromium.launch(executable_path=exe, args=['--use-gl=swiftshader', '--enable-webgl', '--ignore-gpu-blocklist']) if exe else pw.chromium.launch()
        for (w, h) in sizes:
            tag = '%dx%d' % (w, h); errs = []
            pg = br.new_page(viewport={'width': w, 'height': h}); pg.on('pageerror', lambda e: errs.append(str(e)))
            pg.goto(base + PAGE + '?chapter=%s#vw=4' % CH); pg.wait_for_timeout(7500)
            s = pg.evaluate(ECH)
            xs = [e for e in s['ech'] if e[0] == 'XXXX']
            empty = [e for e in xs if e[3]]; crossed = [e for e in xs if not e[3]]   # empty: Greene's frame (named so below), the one with HQ in it
            if len(empty) != 1 or empty[0][1] != 1: fails.append('%s View 4: Greene\'s army frame is not the cross with HQ in it (1 path and the word) (%s)' % (tag, [(e[0], e[1], e[3]) for e in xs]))
            if len(crossed) != 1 or crossed[0][1] != 1: fails.append('%s View 4: Cornwallis\'s army frame is not the cross alone (%s)' % (tag, [(e[0], e[1], e[3]) for e in xs]))
            L = s['lines']
            if w <= 860: L = None   # a phone has no box: a one-line card and the pane (the lines are checked at the other sizes)
            if L is None: pass
            elif not L or not L[0]['plain'] or L[0]['n'] is not None or L[0]['x'] > 1: fails.append('%s View 4: the first line has a dash or an indent (%s)' % (tag, L[:1]))
            if L is None: pass
            elif len(L) < 7 or L[-1]['plain'] or L[-1]['n'] != '6': fails.append('%s View 4: the supply line is not number 6 or is plain (%s)' % (tag, L[-1:]))
            if L is not None and [l['n'] for l in L[1:6]] != ['1', '2', '3', '4', '5']: fails.append('%s View 4: the numbered lines are %s' % (tag, [l['n'] for l in L]))
            if 'cover Cross Creek: plan' not in s['txt'] or 'GL-GR-P2' not in s['intents']: fails.append('%s View 4: the plan "cover Cross Creek" is not drawn from Greene (%s)' % (tag, s['intents']))
            if sorted(set(s['intents'])) != ['GL-GR-P2', 'GL-MO-P2', 'GL-MO-P3']: fails.append('%s View 4: the plan arrows are %s' % (tag, s['intents']))
            if empty:
                for m in s['marks']:
                    if over(empty[0][2], m): fails.append('%s View 4: Greene\'s symbol is under a number' % tag)
                for e in s['ech']:
                    if e is not empty[0] and over(empty[0][2], e[2]): fails.append('%s View 4: Greene\'s symbol covers another force (%s)' % (tag, e[0]))
            if len(s['marks']) != 7: fails.append('%s View 4: %d numbers on the map, not 7 (1 to 5, and 6 at two places)' % (tag, len(s['marks'])))
            c = pg.evaluate(C.CLEAR)
            if c['under']: fails.append('%s View 4: under the box: %s' % (tag, c['under'][:5]))
            if s['n'] != 4 or s['gate'] or s['chGates']: fails.append('%s: the lead-up has %d views, gate %s, chapter gates %d (4, none, 0 wanted)' % (tag, s['n'], s['gate'], s['chGates']))
            if errs: fails.append('%s: page errors: %s' % (tag, '; '.join(sorted(set(errs))[:3])))
            notes.append('%s View 4: army frames %s, plan arrows %s' % (tag, [(e[0], 'HQ+cross' if e[3] else 'cross') for e in xs], sorted(set(s['intents']))))
            if w == 1440:
                for vw in (1, 3):   # Views 1 to 3 keep HQ
                    pg.goto(base + PAGE + '?chapter=%s#vw=%d' % (CH, vw)); pg.reload(); pg.wait_for_timeout(7500)
                    if not pg.evaluate("[].some.call(document.querySelectorAll('text.ech.in'),function(q){return q.textContent==='HQ'})") or pg.evaluate(ECH)['ech'] and any(e[0] == 'XXXX' and e[3] for e in pg.evaluate(ECH)['ech']): fails.append('%s View %d: Greene is no longer HQ' % (tag, vw))
            pg.close()
        br.close()
    return fails, notes


def main(argv):
    quick = '--quick' in argv
    fails, notes = browser(SIZES[:1] if quick else SIZES)
    for n in notes: print('  note: ' + n)
    for f in fails: print('FAIL: ' + f)
    print('check_fix12: %s' % ('%d failure(s)' % len(fails) if fails else 'all pass'))
    return 1 if fails else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
