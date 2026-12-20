r"""Checks for Fix 22 (20 Dec 2026): the gates' scorecards fit the pane; lead-up View 1's "DE" stands clear of the boundary lines on a phone (check_fix8 reads that).

Morgan, 19 Dec 2026 (SC-11, "Fix it"): Gate II's scorecard "is cut off at the right edge of the pane at 1440 px"; Gates I, III and IV to be checked for the same
fault. (SC-19, "Fix it") the page checks that failed: check_fix8, check_fix11 and check_fix6 (their own files carry the changes).

  python3 tests/views/check_fix22.py            format checks, then the browser (about 4 minutes)
  python3 tests/views/check_fix22.py --format   no browser

  - format, against origin/main: the files changed are only app/core.css and app/player.js (the scorecard's wrapper and its rules), the lead-up's own
    battle file and page, the Playback settings sheet, the tests and the dated script; no other page's battle file or page changed; the lead-up's battle
    file differs from main's in one number (the lon of the DE label, 75.36 W to 75.30 W); every scorecard row is still in the chapter file (nothing taken out);
  - the player's markup: the scorecard is a table inside a `.chscw` wrapper (the rules below read it);
  - Gates I to IV, in a pane 200 to 420 px wide in steps of 10 (Gate I, which the page never shows because the clock cannot stop at the campaign page's first
    moment, is drawn from the chapter's own rows with the player's own markup): nothing reaches past the wrapper's right edge and the wrapper never scrolls;
    each of the four rows' texts is still there (the table keeps its four columns, a narrow pane stacks them: no column or word is taken out);
  - Gates II, III and IV on the real pages, at 1024, 1280, 1366, 1440, 1536 and 1920 wide and at 390x844 and 844x390: the pane does not scroll sideways, and
    the table ends inside the pane (the 26 px that Gate II lost at 1440 is the case Morgan found);
  - the standard pages open as before (no scorecard rule reaches them): `table.chsc` is on no page opened without the chapter.
"""
import functools, http.server, json, os, re, socketserver, subprocess, sys, threading
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
CH = '?chapter=hist-340-greene'
SIZES = ((1024, 768), (1280, 720), (1366, 768), (1440, 900), (1536, 864), (1920, 1080), (390, 844), (844, 390))
ALLOWED = ('app/core.css', 'app/player.js', 'playbacks/greene-lead-up-1780/battle.json', 'playbacks/greene-lead-up-1780/index.html',
           'data/WarMapper battle data/csv/Revolutionary War/Labels.csv')
ALLOWED_PREFIX = ('tests/', 'pipeline/', 'docs/')


def git(*a): return subprocess.run(['git'] + list(a), cwd=ROOT, capture_output=True).stdout


def diffs(x, y, p=''):
    if type(x) != type(y): return [(p, x, y)]
    if isinstance(x, dict):
        out = []
        for k in sorted(set(x) | set(y)):
            if k not in x or k not in y: out.append((p + '/' + k, x.get(k), y.get(k)))
            else: out += diffs(x[k], y[k], p + '/' + k)
        return out
    if isinstance(x, list):
        if len(x) != len(y): return [(p, len(x), len(y))]
        return [d for i, (u, v) in enumerate(zip(x, y)) for d in diffs(u, v, p + '/%d' % i)]
    return [] if x == y else [(p, x, y)]


def formats():
    bad = []; notes = []
    ref = os.environ.get('FIX22_BASE', 'origin/main')
    changed = [f for f in git('diff', '--name-only', '-z', '--ignore-cr-at-eol', ref).decode().split('\0') if f]
    changed += [f for f in git('ls-files', '-z', '--others', '--exclude-standard').decode().split('\0') if f]
    for f in changed:
        if f in ALLOWED or f.startswith(ALLOWED_PREFIX): continue
        # a file whose only difference from main is line endings (a working tree checked out on another system) is not a change
        if subprocess.run(['git', 'diff', '--ignore-cr-at-eol', '--quiet', ref, '--', f], cwd=ROOT).returncode == 0 and f in git('ls-files', '-z').decode().split('\0'): continue
        bad.append('format: %s changed (not one of the files this fix may change)' % f)
    new = json.load(open(os.path.join(ROOT, 'playbacks', 'greene-lead-up-1780', 'battle.json'), encoding='utf-8'))
    old = json.loads(git('show', ref + ':playbacks/greene-lead-up-1780/battle.json'))
    d = diffs(old, new)
    if [p for p, *_ in d] != ['/labels/92/at/0'] or d[0][2] != -75.3:
        bad.append("format: the lead-up's battle file differs from main's in more than the DE label's longitude: %s" % [x[0] for x in d][:6])
    notes.append("lead-up battle file: %s" % ', '.join('%s %s -> %s' % x for x in d))
    a = json.loads(git('show', ref + ':chapters/hist-340-greene.json')); b = json.load(open(os.path.join(ROOT, 'chapters', 'hist-340-greene.json'), encoding='utf-8'))
    if a != b: bad.append('format: the chapter file changed (this fix reads it only)')
    js = open(os.path.join(ROOT, 'app', 'player.js'), encoding='utf-8').read()
    if '<div class="chscw"><table class="chsc">' not in js: bad.append('player: the scorecard is not inside the .chscw wrapper')
    css = open(os.path.join(ROOT, 'app', 'core.css'), encoding='utf-8').read()
    if '@container chsc' not in css or '.chscw{container' not in css.replace(' ', ''): bad.append('core.css: the scorecard rules (container and stacking) are missing')
    return bad, notes


GATE1 = r"""(async()=>{const ch=await (await fetch('/chapters/hist-340-greene.json')).json();const g=ch.playbacks.find(p=>p.page==='greene-carolina-campaign').gates[0];
 const S=ch.sources,SD={US:'American',CR:'British'};const esc=x=>String(x==null?'':x).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
 const src=ids=>'<span class="chsrc">'+(ids||[]).map(id=>{const s=S[id];return esc(s?((s.author?String(s.author).split(',')[0]+', ':'')+(s.short||s.title||id)):id)}).join('; ')+'</span>';
 let h='<div class="chscw"><table class="chsc"><thead><tr><th>Side</th><th>Objective</th><th>Status</th><th>Why</th></tr></thead><tbody>';
 g.scorecard.forEach(r=>{h+='<tr><td class="chsd">'+esc(SD[r.side]||r.side)+'</td><td>'+esc(r.objective)+'</td><td><span class="chst">'+esc(r.status)+'</span></td><td>'+esc(r.why)+' '+src(r.sources)+'</td></tr>'});
 document.getElementById('panel').innerHTML='<h2>'+esc(g.title)+'</h2>'+h+'</tbody></table></div>';return g.scorecard.length})()"""
SWEEP = r"""(W=>{const c=document.querySelector('#panel .chscw'),p=document.getElementById('panel');p.style.width=(W+30)+'px';p.style.maxWidth='none';c.style.width=W+'px';
 const t=c.querySelector('table'),mode=getComputedStyle(t).display==='table'?'table':'stacked',cr=c.getBoundingClientRect();let worst=0;
 c.querySelectorAll('*').forEach(e=>{const r=e.getBoundingClientRect();worst=Math.max(worst,r.right-cr.right)});
 const rows=[...t.querySelectorAll('tbody tr')].map(r=>[...r.children].map(x=>x.textContent.trim().length));
 return {mode:mode,over:worst,sw:c.scrollWidth-c.clientWidth,rows:rows}})"""
REAL = r"""(()=>{const p=document.getElementById('panel'),t=document.querySelector('#panel table.chsc');if(!t)return null;
 const pr=p.getBoundingClientRect(),cs=getComputedStyle(p),tr=t.getBoundingClientRect();
 const inner=pr.right-parseFloat(cs.paddingRight)-(p.offsetWidth-p.clientWidth);
 return {title:(p.querySelector('h2')||{}).textContent,over:Math.round(tr.right-inner),scroll:p.scrollWidth-p.clientWidth,mode:getComputedStyle(t).display}})()"""


def browser(serve):
    from playwright.sync_api import sync_playwright
    fails = []; notes = []
    srv, port = serve(); base = 'http://127.0.0.1:%d/playbacks/' % port
    exe = next((p for p in ('/usr/bin/google-chrome', '/usr/bin/chromium') if os.path.exists(p)), None)

    def open_(br, page, w, h):
        pg = br.new_page(viewport={'width': w, 'height': h}); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.route('**/*', lambda r: r.continue_() if '127.0.0.1' in r.request.url or r.request.url[:5] in ('data:', 'blob:') else r.abort())
        pg.clock.install(time=1797700000000); pg.goto(base + page + '/' + CH)
        pg.wait_for_function('window.__wm&&__wm.mv&&document.getElementById("panel").innerHTML.length>50', timeout=60000); pg.wait_for_timeout(700)
        pg.clock.pause_at(1797700060000); pg.clock.run_for(400); pg.evaluate('__wm.mv.kick()'); pg.clock.run_for(200)
        if pg.evaluate("document.querySelector('.stage').classList.contains('nopane')"): pg.evaluate("document.getElementById('bpane').click()"); pg.clock.run_for(400)
        return pg, errs

    def gate_at(pg, which):
        if which == 'II': pg.evaluate('__wm.setTime(1e12)')
        else:
            n = pg.evaluate('__wm.views().n'); mg = pg.evaluate('__wm.views().midGates')
            if which == 'III': pg.evaluate("__wm.viewGo(%d,'complete')" % mg[0]['after']); pg.evaluate('__wm.viewNext()')
            else: pg.evaluate("__wm.viewGo(%d,'complete')" % n)
        pg.evaluate('__wm.mv.kick()'); pg.clock.run_for(300)

    with sync_playwright() as pw:
        br = pw.chromium.launch(executable_path=exe) if exe else pw.chromium.launch()
        # 1. the sweep: a pane of every width from 200 to 420 px
        for page, gate in (('greene-carolina-campaign', 'I'), ('guilford-courthouse', 'II'), ('greene-sc-1781', 'III'), ('greene-sc-1781', 'IV')):
            pg, errs = open_(br, page, 1600, 1000)
            if gate == 'I': pg.evaluate(GATE1)
            else: gate_at(pg, gate)
            if not pg.evaluate("!!document.querySelector('#panel .chscw table.chsc')"): fails.append('Gate %s: the scorecard is not a table inside .chscw' % gate); pg.close(); continue
            title = pg.evaluate("document.querySelector('#panel h2').textContent"); first = None; modes = []
            for W in range(200, 421, 10):
                r = pg.evaluate(SWEEP + '(%d)' % W)
                if first is None: first = r['rows']
                elif r['rows'] != first: fails.append('Gate %s at %d px: the text of a cell changed' % (gate, W))
                if r['over'] > 1 or r['sw'] > 0: fails.append('Gate %s (%s) at %d px: %s reaches %.0f px past the right edge, wrapper scrolls %d px' % (gate, title[:24], W, r['mode'], max(r['over'], 0), r['sw']))
                if not modes or modes[-1][1] != r['mode']: modes.append((W, r['mode']))
            notes.append('Gate %s %r: %d rows, every width 200-420 px fits; %s' % (gate, title[:30], len(first), ', '.join('%s from %d px' % (m, w) for w, m in modes)))
            if errs: fails.append('Gate %s: page errors %s' % (gate, errs[:2]))
            pg.close()
        # 2. the real pages
        for w, h in SIZES:
            for page, gates in (('guilford-courthouse', ('II',)), ('greene-sc-1781', ('III', 'IV'))):
                for gate in gates:
                    pg, errs = open_(br, page, w, h)
                    try: gate_at(pg, gate); m = pg.evaluate(REAL)
                    except Exception as ex: fails.append('%dx%d Gate %s: could not reach it (%s)' % (w, h, gate, str(ex)[:80])); pg.close(); continue
                    if not m: fails.append('%dx%d Gate %s: no scorecard on the page' % (w, h, gate))
                    else:
                        if m['over'] > 1 or m['scroll'] > 0: fails.append('%dx%d Gate %s (%s): the table reaches %d px past the pane, the pane scrolls %d px' % (w, h, gate, m['title'][:24], m['over'], m['scroll']))
                        notes.append('%dx%d Gate %s: table %s, %+d px from the pane edge, scrolls %d' % (w, h, gate, 'stacked' if m['mode'] != 'table' else 'table', m['over'], m['scroll']))
                    if errs: fails.append('%dx%d Gate %s: page errors %s' % (w, h, gate, errs[:2]))
                    pg.close()
        # 3. a standard page has no scorecard
        pg = br.new_page(viewport={'width': 1440, 'height': 900})
        pg.goto(base + 'guilford-courthouse/'); pg.wait_for_timeout(4000)
        if pg.evaluate("!!document.querySelector('table.chsc,.chscw')"): fails.append('the standard Guilford page has a scorecard')
        pg.close(); br.close()
    return fails, notes


def serve():
    class H(http.server.SimpleHTTPRequestHandler):
        def __init__(s, *a, **k): super().__init__(*a, directory=ROOT, **k)
        def log_message(s, *a): pass
    srv = socketserver.ThreadingTCPServer(('127.0.0.1', 0), H); srv.daemon_threads = True
    threading.Thread(target=srv.serve_forever, daemon=True).start(); return srv, srv.server_address[1]


def main():
    fails, notes = formats()
    if '--format' not in sys.argv:
        f2, n2 = browser(serve); fails += f2; notes += n2
    for n in notes: print('  ' + n)
    for f in fails: print('FAIL ' + f)
    print('fix 22: %s' % ('all checks kept' if not fails else '%d failed' % len(fails)))
    sys.exit(1 if fails else 0)


if __name__ == '__main__':
    main()
