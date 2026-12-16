r"""Checks for Fix 12 of the HIST 340 Greene chapter (15 Dec 2026): the lead-up's View 4 and Gate 0.

Morgan, 15 Dec 2026, 18:44 PT: "For View 4 and Gate 0 change Greene's symbol from HQ to an Army 'XXXX'." "Remove the Gate 0 - 31 Dec 1780 view. It's not
needed." Done in this fix: Greene on View 4 (his own track, GL-GR4: echelon army, frame empty) and Gate 0 off (Chapter display gates.off). Held, and so not
checked here: the supply line's number 6 at two places and the first "Greene..." line's dash and indent (the player; see the outcome note).

  python3 tests/views/check_fix12.py           format checks, then the lead-up from the chapter in headless Chrome at 1440x900, 1920x1080, 1280x720, 390x844
  python3 tests/views/check_fix12.py --quick   1440x900 only

  - format (no browser):
    - Greene has a track of his own on View 4 (GL-GR4: the unit GL-GR, echelon army, frame empty, two of GL-GR's own rows); View 4 lists it in place of
      GL-GR, and Views 1 to 3 do not list it; GL-GR and GL-GR0 keep echelon headquarters;
    - no position row, unit row, view line or chapter gate row is changed (Positions, Units, View lines, Chapter gates, Objective status and Chapter plans are
      byte for byte as origin/main): the only rows that differ are the new track, View 4's list of tracks and the gates.off row;
    - the chapter file gives the lead-up no gate and the other pages the gates they had (GRG1 to GRG4); the gate's rows are still in the sheets, with
      their scorecard and plans; the exporter refuses a gates.off that names a gate the page does not have;
    - View 4's box lines are as Morgan's upload (the held items: the supply line still unnumbered, the first line still unnumbered);
  - browser, the lead-up from the chapter at View 4:
    - Greene's symbol is an empty frame with XXXX above it and no HQ; Cornwallis's army frame keeps its cross; the plan "cover Cross Creek" is still drawn
      from Greene's symbol; the numbers 1 to 5 are on the map; nothing is under the box; Greene's symbol covers no number or other force;
    - Views 1 and 3 still draw Greene as HQ;
    - the bar has four steps and no gate; Next on View 4 reads "Next page" and opens Cowpens in the chapter; the chapter lists no gate for the page;
    - Back from Cowpens: where the lead-up opens is recorded (View 1 or View 4);
    - presenter mode: Right steps view by view to the end of View 4 (no gate), and a Right there opens Cowpens.
"""
import csv, io, json, os, subprocess, sys, functools, http.server, socketserver, threading

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(ROOT, 'tools')); sys.path.insert(0, os.path.join(ROOT, 'pipeline'))
import check_fix5 as C5

CH = 'hist-340-greene'; LU = 'greene-lead-up-1780'
REV = 'data/WarMapper battle data/csv/Revolutionary War/'; SN = 'data/WarMapper battle data/csv/Sources and notes/'
PAGE = '/playbacks/%s/' % LU
SIZES = ((1440, 900), (1920, 1080), (1280, 720), (390, 844))

ECH = """(function(){var out=[];document.querySelectorAll('text.ech').forEach(function(t){var g=t.parentNode;if(t.textContent!=='')out.push([t.textContent,g.querySelectorAll('path').length,g.getBoundingClientRect().toJSON()])});
 var marks=[].map.call(document.querySelectorAll('g.vwmk'),function(g){return g.getBoundingClientRect().toJSON()});
 var txt=[].map.call(document.querySelectorAll('text'),function(t){return t.textContent});
 var v=__wm.views(),b=document.getElementById('vwnext');
 return {ech:out,marks:marks,txt:txt,intents:__wm.intents().map(function(x){return x.intent}),n:v.n,i:v.i,gate:!!v.gate,
   steps:[].map.call(document.querySelectorAll('.vwsteps button'),function(q){return q.textContent}),next:b?b.textContent:'',chGates:__wm.chapter().gates.length,
   phone:!!v.phone}})()"""


def git(*a): return subprocess.run(['git'] + list(a), cwd=ROOT, capture_output=True, text=True).stdout
def rows_at(rev, path):
    t = git('show', '%s:%s' % (rev, path)) if rev else open(os.path.join(ROOT, path), encoding='utf-8').read()
    return list(csv.reader(io.StringIO(t)))


def formats():
    fails, notes = [], []
    # tracks and View 4
    T = rows_at(None, REV + 'Tracks.csv'); H = T[0]; tr = {r[H.index('track_id')]: dict(zip(H, r)) for r in T[1:] if r[H.index('playback_id')] == LU}
    g4 = tr.get('GL-GR4')
    if not g4: fails.append('format: Greene has no track of his own on View 4 (GL-GR4)')
    else:
        if g4['unit_id'] != 'GL-GR' or g4['echelon'] != 'army' or g4['frame'] != 'empty': fails.append('format: GL-GR4 is %s' % {k: g4[k] for k in ('unit_id', 'echelon', 'frame')})
        own = [x.strip() for x in tr['GL-GR']['rows'].split(';')]
        mine = [x.strip() for x in g4['rows'].split(';')]
        if not mine or [x for x in mine if x not in own]: fails.append('format: GL-GR4 has rows that are not GL-GR\'s own: %s' % mine)
    for t in ('GL-GR', 'GL-GR0'):
        if tr[t]['echelon'] != 'headquarters' or tr[t]['frame']: fails.append('format: %s is no longer a plain headquarters track (%s, frame %r)' % (t, tr[t]['echelon'], tr[t]['frame']))
    b = json.load(open(os.path.join(ROOT, 'playbacks', LU, 'battle.json'), encoding='utf-8'))
    V = {v['n']: v for v in b['views']}
    if len(V) != 4: fails.append('format: the lead-up has %d views, not 4' % len(V))
    elif 'GL-GR4' not in V[4]['tracks'] or 'GL-GR' in V[4]['tracks']: fails.append('format: View 4 lists %s' % V[4]['tracks'])
    for n in (1, 2, 3):
        if n in V and 'GL-GR4' in (V[n].get('tracks') or []): fails.append('format: View %d lists Greene\'s View 4 track' % n)
    if 'GL-GR' not in (V[3].get('tracks') or []): fails.append('format: View 3 no longer lists GL-GR')
    # nothing else changed
    for path in (REV + 'Positions.csv', REV + 'Units.csv', REV + 'View lines.csv', SN + 'Chapter gates.csv', SN + 'Objective status.csv', SN + 'Chapter plans.csv'):
        if rows_at('origin/main', path) != rows_at(None, path): fails.append('format: %s differs from origin/main' % os.path.basename(path))
    a, c = rows_at('origin/main', REV + 'Tracks.csv'), rows_at(None, REV + 'Tracks.csv')
    if [r for r in c if r[:2] != [LU, 'GL-GR4']] != a: fails.append('format: Tracks differs from origin/main in more than the new GL-GR4 row')
    a, c = rows_at('origin/main', REV + 'Playback settings.csv'), rows_at(None, REV + 'Playback settings.csv')
    diff = [(x[:2]) for x, y in zip(a, c) if x != y]
    if len(a) != len(c) or diff != [[LU, 'stepper.4.tracks']]: fails.append('format: Playback settings differs from origin/main in more than %s: %s' % ('stepper.4.tracks', diff))
    a, c = rows_at('origin/main', SN + 'Chapter display.csv'), rows_at(None, SN + 'Chapter display.csv')
    if [r for r in c if r[:3] != [CH, LU, 'gates.off']] != a or len(c) != len(a) + 1: fails.append('format: Chapter display differs from origin/main in more than the gates.off row')
    d = [x for x in git('diff', '--name-only', 'origin/main', '--', 'data').split('\n') if x]
    ok = {REV + 'Tracks.csv', REV + 'Playback settings.csv', SN + 'Chapter display.csv', 'data/WarMapper battle data/schema/Chapter display.csv',
          REV + 'Routes.csv'}      # Routes: Fix 15 (the campaign's routes; tests/views/check_fix15.py checks that sheet)
    if set(d) - ok: fails.append('format: data files that should be as main differ: %s' % sorted(set(d) - ok))
    notes.append('format: the data files that differ from origin/main: %s' % ', '.join(os.path.basename(x) for x in d))
    # the chapter file and the exporter
    ch = json.load(open(os.path.join(ROOT, 'chapters', CH + '.json'), encoding='utf-8')); by = {e['page']: e for e in ch['playbacks']}
    if by[LU].get('gates'): fails.append('format: the lead-up still has gates %s in the chapter file' % [g['id'] for g in by[LU]['gates']])
    want = {'greene-carolina-campaign': ['GRG1'], 'guilford-courthouse': ['GRG2'], 'greene-sc-1781': ['GRG3', 'GRG4']}
    for p, w in want.items():
        if [g['id'] for g in by[p].get('gates', [])] != w: fails.append('format: %s has gates %s, not %s' % (p, [g['id'] for g in by[p].get('gates', [])], w))
    G = rows_at(None, SN + 'Chapter gates.csv'); gi = G[0].index('gate_id')
    if 'GRG0' not in [r[gi] for r in G[1:]]: fails.append('format: Gate 0 is gone from the Chapter gates sheet (it must stay, switched off)')
    S = rows_at(None, SN + 'Objective status.csv'); P = rows_at(None, SN + 'Chapter plans.csv')
    n_s = sum(1 for r in S[1:] if 'GRG0' in r); n_p = sum(1 for r in P[1:] if 'GRG0' in r)
    if not n_s or not n_p: fails.append('format: Gate 0\'s scorecard rows (%d) or plans (%d) are gone' % (n_s, n_p))
    notes.append('format: Gate 0 stays in the sheets: its gate row, %d scorecard rows (Objective status) and %d plans (Chapter plans); the chapter file has none for the lead-up' % (n_s, n_p))
    import export_battles as EB
    W = EB.load(); rows = [dict(r) for r in W['Chapter display']]
    for r in rows:
        if r['setting'] == 'gates.off' and r['playback_id'] == LU: r['value'] = '["GRG0", "NOPE"]'
    W['Chapter display'] = rows
    bad = [x for cid, bd, doc in EB.chapters(W, write=False) for x in bd]
    if not any('NOPE' in x for x in bad): fails.append('format: the exporter takes a gates.off that names a gate the page does not have (%s)' % bad[:3])
    # the held items stay as Morgan's upload
    Z = rows_at(None, REV + 'View lines.csv'); H = Z[0]
    l4 = [dict(zip(H, r)) for r in Z[1:] if r[0] == LU and r[1] == '4']
    if not (l4[0]['number'] == '' and l4[0]['text'].startswith('Greene moved')): fails.append('format: View 4 line 1 is not Morgan\'s unnumbered "Greene moved..." line')
    if not (l4[-1]['number'] == '' and 'Supply' in l4[-1]['text']): fails.append('format: View 4\'s supply line is not as Morgan\'s upload (held: number 6 needs the player)')
    notes.append('format: the held items stay as they were: the supply line (unnumbered) and the first "Greene..." line (unnumbered)')
    return fails, notes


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
            if any(e[0] == 'HQ' for e in s['ech']): fails.append('%s View 4: an HQ symbol is still drawn' % tag)
            empty = [e for e in xs if e[1] == 0]; crossed = [e for e in xs if e[1] > 0]
            if len(empty) != 1: fails.append('%s View 4: %d army frames with nothing inside (Greene\'s: 1 wanted; XXXX frames %s)' % (tag, len(empty), [(e[0], e[1]) for e in xs]))
            if len(crossed) != 1: fails.append('%s View 4: %d army frames with a cross (Cornwallis\'s: 1 wanted)' % (tag, len(crossed)))
            if 'cover Cross Creek: plan' not in s['txt'] or 'GL-GR-P2' not in s['intents']: fails.append('%s View 4: the plan "cover Cross Creek" is not drawn from Greene (%s)' % (tag, s['intents']))
            if sorted(set(s['intents'])) != ['GL-GR-P2', 'GL-MO-P2', 'GL-MO-P3']: fails.append('%s View 4: the plan arrows are %s' % (tag, s['intents']))
            if empty:
                for m in s['marks']:
                    if over(empty[0][2], m): fails.append('%s View 4: Greene\'s symbol is under a number' % tag)
                for e in s['ech']:
                    if e is not empty[0] and over(empty[0][2], e[2]): fails.append('%s View 4: Greene\'s symbol covers another force (%s)' % (tag, e[0]))
            if len(s['marks']) != 5: fails.append('%s View 4: %d numbers on the map, not 5' % (tag, len(s['marks'])))
            c = pg.evaluate(C5.CLEAR)
            if c['under']: fails.append('%s View 4: under the box: %s' % (tag, c['under'][:5]))
            if s['n'] != 4 or s['gate'] or s['chGates']: fails.append('%s: the lead-up has %d views, gate %s, chapter gates %d (4, none, 0 wanted)' % (tag, s['n'], s['gate'], s['chGates']))
            nsteps = [x for x in s['steps']]
            if len(nsteps) != 4 or any('Gate' in x for x in nsteps): fails.append('%s: the bar\'s steps are %s (four views, no gate)' % (tag, nsteps))
            if 'Next page' not in s['next']: fails.append('%s View 4: Next reads %r, not Next page' % (tag, s['next']))
            if errs: fails.append('%s: page errors: %s' % (tag, '; '.join(sorted(set(errs))[:3])))
            notes.append('%s View 4: army frames %s, plan arrows %s, steps %s, Next %r' % (tag, [(e[0], 'empty' if e[1] == 0 else 'cross') for e in xs], sorted(set(s['intents'])), len(nsteps), s['next']))
            if w == 1440:
                for vw in (1, 3):   # Views 1 to 3 keep HQ
                    pg.goto(base + PAGE + '?chapter=%s#vw=%d' % (CH, vw)); pg.reload(); pg.wait_for_timeout(7500)
                    if not any(e[0] == 'HQ' for e in pg.evaluate(ECH)['ech']): fails.append('%s View %d: Greene is no longer HQ' % (tag, vw))
                # Next from View 4 opens Cowpens in the chapter
                pg.goto(base + PAGE + '?chapter=%s#vw=4' % CH); pg.reload(); pg.wait_for_timeout(7500)
                with pg.expect_navigation(): pg.click('#vwnext')
                pg.wait_for_timeout(2500); u = pg.evaluate('location.pathname + location.search')
                if '/playbacks/cowpens/' not in u or 'chapter=' + CH not in u: fails.append('%s: Next from View 4 opened %s, not Cowpens in the chapter' % (tag, u))
                # Back from Cowpens
                pg.wait_for_timeout(4000)
                if pg.evaluate("!!document.querySelector('[data-lnk=\"%s\"]')" % LU):
                    with pg.expect_navigation(): pg.evaluate("document.querySelector('[data-lnk=\"%s\"]').click()" % LU)
                    pg.wait_for_timeout(7000); v = pg.evaluate("(function(){var v=__wm.views();return v?{i:v.i,gate:!!v.gate}:null})()"); hs = pg.evaluate('location.hash')
                    notes.append('%s: Back from Cowpens opens the lead-up on View %s (address %s); the player ignores the moment in the link (Back to the end of View 4 would need a player change)' % (tag, (v['i'] + 1) if v else '?', hs))
                else: notes.append('%s: Cowpens offers no Back link in its pane at this moment' % tag)
                # presenter mode: Right to the end of View 4, then Right opens Cowpens
                pg.goto(base + PAGE + '?chapter=%s' % CH); pg.reload(); pg.wait_for_timeout(7500)
                pg.evaluate('__wm.presenter.set(true)')
                for k in range(3):
                    pg.keyboard.press('ArrowRight'); pg.wait_for_timeout(1200)
                    for _ in range(60):
                        st = pg.evaluate("(function(){var v=__wm.views(),m=__wm.mv.map;return [v.i,v.phase,v.gate,m.isMoving()]})()")
                        if st[1] == 'end' and not st[3]: break
                        pg.wait_for_timeout(500)
                st = pg.evaluate("(function(){var v=__wm.views();return [v.i,v.phase,v.gate]})()")
                if st[0] != 3 or st[2]: fails.append('%s presenter: three Rights from View 1 reached %s, not the end of View 4 with no gate' % (tag, st))
                with pg.expect_navigation(): pg.keyboard.press('ArrowRight')
                pg.wait_for_timeout(2500)
                if '/playbacks/cowpens/' not in pg.evaluate('location.pathname'): fails.append('%s presenter: Right at the end of View 4 did not open Cowpens' % tag)
            pg.close()
        br.close()
    return fails, notes


def main(argv):
    quick = '--quick' in argv
    fails, notes = formats()
    f2, n2 = browser(SIZES[:1] if quick else SIZES)
    fails += f2; notes += n2
    for n in notes: print('  note: ' + n)
    for f in fails: print('FAIL: ' + f)
    print('check_fix12: %s' % ('%d failure(s)' % len(fails) if fails else 'all pass'))
    return 1 if fails else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
