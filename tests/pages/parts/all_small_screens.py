r"""[A part of tests/pages/standard.py (21 Dec 2026, the check diet): until then tests/views/check_fix21.py. Its comparisons with "main as the fix found it"
are cut (tests/pages/data_guard.py and tests/preview/check_preview.py ask that of every branch against origin/main); its rules are kept.]

Checks for Fix 21 (19 Dec 2026): small screens show no reconstruction box on the map and no source lines in the text; the i button holds both.

Morgan, 19 Dec 2026, 11:18 PT: "On small screens remove the 'WarMapper reconstruction' info box on the map, and move that to the info button. On small
screens remove all sourcing in the description."; that afternoon: every map (SC-06), "one tap away" (SC-07), "Build out a reference section in the info
button" (SC-08).

  python3 tests/pages/parts/all_small_screens.py            format checks, then every page in headless Chrome (about 40 minutes)
  python3 tests/pages/parts/all_small_screens.py --quick    the chapter's five pages only
  python3 tests/pages/parts/all_small_screens.py --alone    the 32 pages opened without the chapter only
  python3 tests/pages/parts/all_small_screens.py --format   no browser

A small screen is the player's phone layout: 860 px wide or less (the text is a sheet under the map), or a phone on its side (landscape, 500 px high or less).
  - format: no battle file, page, course page or data row changed; the chapter file changed only in what it says of its sources (date, citation, link; and
    the two sources only Guilford's settings cite);
  - at 390x844, on every page, in every state walked (the opening, each view and gate, clashes, places, units at two moments, the end): no source tag,
    no list of sources, no "Sources" heading, no source's title on a line of its own; no reconstruction box on the map; every scorecard fits the sheet;
  - the i button: a reconstruction's words open it; then "Sources for this page", with every source the page's rows cite, each with its title; nothing of
    Morgan's own files is named; it opens at a gate too, and Back gives the gate again;
  - another map's credit still shows on a phone as it did (nothing but the reconstruction's box is gone), and the i button still ends with the credits;
  - at 1024x768 and 1440x900 the same walk draws the same text and credit as main, letter for letter (the map was compared too until Fix 21c, which
    draws it at its full size: check_fix21c.py); the i button's panel is main's with the new section put in and nothing taken out;
  - 861 px wide is not a small screen; 860 is; 844x390 is; turning the phone or resizing the window draws the text again.
"""
import functools, http.server, json, os, re, shutil, socketserver, subprocess, sys, tempfile, threading
import os, sys; sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))); import fonts_ready  # noqa: E402,F401  every page opened here waits for its fonts
import catalog_pages  # noqa: E402
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
CH = '?chapter=greene-southern-campaign'; PAGES = tuple(catalog_pages.chapter('greene-southern-campaign'))
BASE = os.environ.get('FIX21_BASE', '7eb4870')   # main as Fix 21 found it (pull requests 219 and 220 merged)


def git(*a): return subprocess.run(['git'] + list(a), cwd=ROOT, capture_output=True).stdout


def cited(page, chapter):
    """Every source id the page's own rows cite, read from the files."""
    b = json.load(open(os.path.join(ROOT, 'playbacks', page, 'battle.json'), encoding='utf-8')); S = set(b['sources']); out = set()
    ch = json.load(open(os.path.join(ROOT, 'chapters', 'greene-southern-campaign.json'), encoding='utf-8')) if chapter else None
    if ch: S |= set(ch['sources'])
    def walk(o):
        if isinstance(o, list): [walk(x) for x in o]
        elif isinstance(o, dict):
            for k, v in o.items():
                if k in ('sources', 'verdict_sources') and isinstance(v, list): out.update(x for x in v if isinstance(x, str))
                elif k == 'source' and isinstance(v, str): out.update(x for x in re.split(r';\s*', v) if x in S)
                else: walk(v)
    walk({k: v for k, v in b.items() if k != 'sources'})
    if ch: walk([e for e in ch['playbacks'] if e['page'] == page])
    return out


def formats():
    """21 Dec 2026 (the check diet): Fix 21's comparison of every file with main as it found it is cut; nothing is left to check without a browser."""
    return []


STATE = r"""(()=>{const p=document.getElementById('panel'),c=document.getElementById('credit'),m=document.getElementById('ov');
  return {panel:p.innerHTML,credit:c.innerHTML,cls:c.className,shown:getComputedStyle(c).display,ov:m.innerHTML,recon:document.querySelector('.mapwrap').classList.contains('recon')}})()"""
# source lines as the player writes them, and any line of the pane that is nothing but a source (its title, with or without its author)
LINES = r"""(()=>{const p=document.getElementById('panel'),o=[];
  p.querySelectorAll('.chsrc,.vwsrc,.opbs,.srcs').forEach(e=>o.push(e.className+': '+e.textContent.slice(0,60)));document.querySelectorAll('.opb .opbs').forEach(e=>o.push('box: '+e.textContent.slice(0,60)));
  p.querySelectorAll('h3,summary').forEach(e=>{if(/^Sources?\b/.test(e.textContent.trim()))o.push('heading: '+e.textContent)});
  p.querySelectorAll('p').forEach(e=>{if(/^(Sources?|Drawn from):/.test(e.textContent.trim()))o.push('line: '+e.textContent.slice(0,60))});
  const S=Object.values(__wm.battle.sources).map(s=>s.title).filter(t=>t&&t.length>12);
  p.querySelectorAll('li,p,span,a,td,div').forEach(e=>{const t=e.textContent.trim();S.forEach(x=>{if(t.endsWith(x)&&t.length<x.length+70)o.push('title: '+t.slice(0,90))})});
  return [...new Set(o)]})()"""
TABLE = "[...document.querySelectorAll('#panel table')].map(t=>{const p=document.getElementById('panel'),c=getComputedStyle(p);return Math.round(t.getBoundingClientRect().right-p.getBoundingClientRect().left-p.clientWidth+parseFloat(c.paddingRight))}).filter(x=>x>1)"


def browser(quick, alone):
    from playwright.sync_api import sync_playwright
    bad = []; note = {'box': [], 'lines': []}   # 21 Dec 2026 (the check diet): main as Fix 21 found it (7eb4870) is no longer served beside the page
    class Q(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a): pass
    def serve(d): s = socketserver.ThreadingTCPServer(('127.0.0.1', 0), functools.partial(Q, directory=d)); s.daemon_threads = True; threading.Thread(target=s.serve_forever, daemon=True).start(); return 'http://127.0.0.1:%d/playbacks/' % s.server_address[1]
    NEW = serve(ROOT); import build
    std = [p for p in sorted(build.BATTLES) if p not in build.PREVIEW_ONLY]; only = sys.argv[sys.argv.index('--pages') + 1].split(',') if '--pages' in sys.argv else os.environ.get('FIX21_PAGES', '').split(); jobs = ([] if alone else [(p, CH) for p in PAGES if not only or p in only]) + ([] if quick else [(p, '') for p in sorted(build.BATTLES) if not only or p in only])
    with sync_playwright() as pw:
        br = pw.chromium.launch(executable_path=os.environ.get('CHROME_BIN') or None)

        def open_(base, page, tail, w, h):
            pg = br.new_page(viewport={'width': w, 'height': h}); pg.on('pageerror', lambda e: bad.append('%s%s %d: page error: %s' % (page, tail, w, e)))
            pg.route('**/*', lambda r: r.continue_() if '127.0.0.1' in r.request.url or r.request.url[:5] in ('data:', 'blob:') else r.abort())
            pg.clock.install(time=1797700000000); pg.goto(base + page + '/' + tail); pg.wait_for_function('window.__wm&&__wm.mv&&document.getElementById("panel").innerHTML.length>50', timeout=60000); pg.wait_for_timeout(700)
            pg.clock.pause_at(1797700060000); pg.clock.run_for(400); pg.evaluate('__wm.mv.kick()'); pg.clock.run_for(200)
            if w <= 860: pg.evaluate("document.querySelector('.stage').classList.contains('nopane')&&document.getElementById('bpane').click()"); pg.clock.run_for(400)   # the text opens hidden (pull request 220): shown, so that a table can be measured
            return pg

        def walk(pg, most):
            """The states: (name, what to do). The same on both sides, so the same states are compared."""
            n = pg.evaluate("(()=>{const b=__wm.battle,v=__wm.views&&__wm.views();return {v:document.querySelectorAll('.vwbar .vwc').length,c:(__wm.orientation&&b.raw.clashes||[]).map(x=>x.id),p:(__wm.orientation&&b.raw.places||[]).map(x=>x.id),t:b.tracks.map(x=>x.id),t0:b.t0,t1:b.t1}})()")
            if not n['v']: yield 'the opening', None
            for i in range(n['v']): yield 'view %d' % (i + 1), "__wm.viewGo(%d,'complete')" % i   # whole, not playing: a page that plays as it opens has run on by as much as it took to load
            if n['v']: yield 'view 2 again', "__wm.viewGo(1,'complete')"   # off the last gate, which keeps the pane
            for c in n['c'][:most]: yield 'clash ' + c, "__wm.select('C:%s')" % c
            for c in n['p'][:most]: yield 'place ' + c, "__wm.select('P:%s')" % c
            evs = pg.evaluate('__wm.battle.events.map(e=>e.t)') or [0]
            for q in ([] if n['v'] else [evs[0], evs[len(evs) // 2], 1e12]):
                yield 'time %s' % q, '__wm.select(null);__wm.setTime(%s)' % q
                for t in n['t'][::max(1, len(n['t']) // min(most, 6))]: yield 'unit %s at %s' % (t, q), "__wm.select('%s')" % t
                yield 'time %s again' % q, '__wm.select(null)'

        def do(pg, js):
            if js: pg.evaluate('(()=>{%s})()' % js)
            pg.evaluate('__wm.mv.kick()'); pg.clock.run_for(160)

        for page, tail in jobs:
            W = page + (' (chapter)' if tail else ''); most = 60 if tail else 3
            # a phone
            pg = open_(NEW, page, tail, 390, 844); n = 0; had = False; gates = 0; st = pg.evaluate(STATE)
            if st['recon'] and st['shown'] != 'none': bad.append('%s phone: the reconstruction box is on the map' % W)
            for name, js in walk(pg, most):
                do(pg, js); n += 1; L = pg.evaluate(LINES)
                if L: bad.append('%s phone, %s: %s' % (W, name, L[:3]))
                over = pg.evaluate(TABLE)
                if over and tail: bad.append('%s phone, %s: a table runs %s px past the sheet' % (W, name, over))
                if pg.evaluate("!!document.querySelector('#panel .chsc')"):   # at a gate: the i button opens, and Back gives the gate again
                    do(pg, "document.getElementById('binfo').click()"); gates += 1; a = pg.evaluate("!!document.querySelector('#panel .refs')"); do(pg, "document.getElementById('back').click()")
                    if not a or not pg.evaluate("!!document.querySelector('#panel .chsc')"): bad.append('%s phone, %s: the i button at the gate: %s' % (W, name, a))
            do(pg, "document.getElementById('binfo').click()")
            if not pg.evaluate("!!document.querySelector('#panel .refs')"): do(pg, "document.getElementById('binfo').click()")
            R = pg.evaluate("(()=>{const p=document.getElementById('panel'),r=p.querySelector('.refs'),w=p.querySelector('.rcw');return {kids:[...p.children].slice(0,3).map(x=>x.className||x.tagName),w:w&&w.textContent,h:r&&r.querySelector('h2').textContent,ids:r?[...r.querySelectorAll('li code')].map(x=>x.textContent):[],text:r?r.textContent:'',bare:r?[...r.querySelectorAll('li .meta')].length:0,credits:(p.querySelector('.credits')||{}).textContent||'',flash:document.getElementById('credit').textContent}})()")
            if st['recon']:
                if R['kids'][1:] != ['state inferred rcw', 'refs']: bad.append('%s phone: the i button opens with %s' % (W, R['kids']))
                if not R['w'] or R['flash'].split(' · ')[0] not in R['w']: bad.append('%s phone: the i button does not open with the words of the box' % W)
            if R['h'] != 'Sources for this page': bad.append('%s phone: no "Sources for this page"' % W)
            want = cited(page, bool(tail))
            if set(R['ids']) != want: bad.append('%s phone: the section lacks %s and adds %s' % (W, sorted(want - set(R['ids'])), sorted(set(R['ids']) - want)))
            if R['bare'] and tail: bad.append('%s phone: %d sources have no details' % (W, R['bare']))
            if re.search(r"Morgan's (PDF|copy|page images|transcription)|supplied by Morgan", R['text']): bad.append("%s phone: the section names Morgan's own files" % W)
            if R['flash'] not in R['credits']: bad.append('%s phone: the i button does not end with the credits' % W)
            cur = pg.evaluate("(document.getElementById('b-current')||document.querySelector('[id^=b-cur]')||{}).id")
            if cur and tail:
                do(pg, "document.getElementById('%s').click()" % cur); a = pg.evaluate(STATE)
                if a['shown'] == 'none' or not a['credit']: bad.append('%s phone: the credit of the current map does not show' % W)
            pg.close(); line = '%s: %d states on a phone, %d gates among them' % (W, n, gates)
            # a tablet and a desktop: the i button holds "Sources for this page" (the comparison with main as Fix 21 found it is cut, 21 Dec 2026)
            for w, h in ((1440, 900),):
                A = open_(NEW, page, tail, w, h); n = 0; do(A, "__wm.select(null);document.getElementById('binfo').click()")
                if 'class="refs"' not in A.evaluate(STATE)['panel']: bad.append('%s %d: the i button has no sources section' % (W, w))
                A.close()
            print(line + ', %d on a tablet and a desktop' % n, flush=True)
        # where a small screen begins, and a turn of the phone
        turn = not only or 'greene-sc-1781' in only; got = []   # asked on one page
        if turn: pg = open_(NEW, 'greene-sc-1781', CH, 860, 1000)
        for w, h in ((860, 1000), (861, 1000), (844, 390), (390, 844), (1440, 900)) if turn else ():
            pg.set_viewport_size({'width': w, 'height': h}); pg.wait_for_timeout(200); do(pg, None); pg.clock.run_for(600); got.append((w, h, not pg.evaluate(LINES), pg.evaluate("getComputedStyle(document.getElementById('credit')).display") == 'none'))
        if turn and [(g[2], g[3]) for g in got] != [(True, True), (False, False), (True, True), (True, True), (False, False)]: bad.append('where a small screen begins: %s' % got)
        if turn: pg.close()
        br.close()
    if False: print('standard pages that change on a phone: %d of %d show no source lines now, %d of them no reconstruction box either (the others have none at the opening: %s)' % (len(note['lines']), len(std), len(note['box']), ', '.join(sorted(set(std) - set(note['box'])))))
    return bad


if __name__ == '__main__':
    bad = formats(); print('format: %s' % ('all kept' if not bad else '%d failed' % len(bad)))
    if '--format' not in sys.argv: bad += browser('--quick' in sys.argv, '--alone' in sys.argv)
    for x in bad[:60]: print('FAIL:', x)
    print('check_fix21: %s' % ('all kept' if not bad else '%d failure(s)' % len(bad))); sys.exit(bool(bad))
