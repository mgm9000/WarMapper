r"""Checks for Fix 21 (19 Dec 2026): small screens show no reconstruction box on the map and no source lines in the text; the i button holds both.

Morgan, 19 Dec 2026, 11:18 PT: "On small screens remove the 'WarMapper reconstruction' info box on the map, and move that to the info button. On small
screens remove all sourcing in the description."; that afternoon: every map (SC-06), "one tap away" (SC-07), "Build out a reference section in the info
button" (SC-08).

  python3 tests/views/check_fix21.py            format checks, then every page in headless Chrome (about 40 minutes)
  python3 tests/views/check_fix21.py --quick    the chapter's five pages only
  python3 tests/views/check_fix21.py --alone    the 32 pages opened without the chapter only
  python3 tests/views/check_fix21.py --format   no browser

A small screen is the player's phone layout: 860 px wide or less (the text is a sheet under the map), or a phone on its side (landscape, 500 px high or less).
  - format: no battle file, page, course page or data row changed; the chapter file changed only in what it says of its sources (date, citation, link; and
    the two sources only Guilford's settings cite);
  - at 390x844, on every page, in every state walked (the opening, each view and gate, clashes, places, units at two moments, the end): no source tag,
    no list of sources, no "Sources" heading, no source's title on a line of its own; no reconstruction box on the map; every scorecard fits the sheet;
  - the i button: a reconstruction's words open it; then "Sources for this page", with every source the page's rows cite, each with its title; nothing of
    Morgan's own files is named; it opens at a gate too, and Back gives the gate again;
  - another map's credit still shows on a phone as it did (nothing but the reconstruction's box is gone), and the i button still ends with the credits;
  - at 1024x768 and 1440x900 the same walk draws the same text, map and credit as main, letter for letter, and the same picture at the opening (no
    pixel more than 6 levels of 255 off: main differs from itself by up to 4); the i button's panel is main's with the new section put in and nothing taken out;
  - 861 px wide is not a small screen; 860 is; 844x390 is; turning the phone or resizing the window draws the text again.
"""
import functools, http.server, io, json, os, re, shutil, socketserver, subprocess, sys, tempfile, threading
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
CH = '?chapter=hist-340-greene'; PAGES = ('greene-lead-up-1780', 'cowpens', 'greene-carolina-campaign', 'guilford-courthouse', 'greene-sc-1781')
BASE = os.environ.get('FIX21_BASE', '7eb4870')   # main as Fix 21 found it (pull requests 219 and 220 merged)


def git(*a): return subprocess.run(['git'] + list(a), cwd=ROOT, capture_output=True).stdout


def cited(page, chapter):
    """Every source id the page's own rows cite, read from the files."""
    b = json.load(open(os.path.join(ROOT, 'playbacks', page, 'battle.json'), encoding='utf-8')); S = set(b['sources']); out = set()
    ch = json.load(open(os.path.join(ROOT, 'chapters', 'hist-340-greene.json'), encoding='utf-8')) if chapter else None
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
    bad = []; head = git('log', '--format=%H', '--grep=^Fix 21', '-1').decode().strip()
    now = (lambda f: git('show', '%s:%s' % (head, f))) if head else (lambda f: open(os.path.join(ROOT, f), 'rb').read() if os.path.exists(os.path.join(ROOT, f)) else b'')
    files = [f for f in git('ls-tree', '-r', '-z', '--name-only', BASE, '--', 'playbacks', 'courses', 'index.html', 'data').decode().split('\0') if f.endswith(('.json', '.html', '.csv'))]
    for f in files:
        if git('show', '%s:%s' % (BASE, f)) != now(f): bad.append('format: %s changed' % f)
    a, b = (json.loads(x) for x in (git('show', BASE + ':chapters/hist-340-greene.json'), now('chapters/hist-340-greene.json'))); sa, sb = a.pop('sources'), b.pop('sources')
    if a != b: bad.append('format: the chapter file changed outside its sources')
    if set(sb) - set(sa) != {'S183', 'S184'} or set(sa) - set(sb): bad.append('format: the chapter file gained or lost the sources %s' % sorted(set(sa) ^ set(sb)))
    for k, v in sb.items():
        if {x: v.get(x) for x in ('author', 'title')} != {x: sa.get(k, v).get(x) for x in ('author', 'title')} or set(v) - {'author', 'title', 'date', 'citation', 'url'}: bad.append('format: %s is described otherwise in the chapter file' % k)
    print('format: %d battle files, pages and data files as on main; the chapter file tells more of its %d sources and nothing else' % (len(files), len(sb))); return bad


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
    from PIL import Image, ImageChops
    old = tempfile.mkdtemp(prefix='fix21-'); subprocess.run('git archive %s app chapters playbacks courses index.html | tar -x -C %s' % (BASE, old), shell=True, cwd=ROOT, check=True); bad = []; note = {'box': [], 'lines': []}
    class Q(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a): pass
    def serve(d): s = socketserver.ThreadingTCPServer(('127.0.0.1', 0), functools.partial(Q, directory=d)); s.daemon_threads = True; threading.Thread(target=s.serve_forever, daemon=True).start(); return 'http://127.0.0.1:%d/playbacks/' % s.server_address[1]
    NEW, OLD = serve(ROOT), serve(old); import build
    std = [p for p in sorted(build.BATTLES) if p not in build.PREVIEW_ONLY]; only = os.environ.get('FIX21_PAGES', '').split(); jobs = ([] if alone else [(p, CH) for p in PAGES]) + ([] if quick else [(p, '') for p in sorted(build.BATTLES) if not only or p in only])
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
            pg = open_(NEW, page, tail, 390, 844); po = open_(OLD, page, tail, 390, 844); n = 0; had = False; gates = 0; st = pg.evaluate(STATE); so = po.evaluate(STATE)
            if st['recon'] and st['shown'] != 'none': bad.append('%s phone: the reconstruction box is on the map' % W)
            if st['recon'] and so['shown'] != 'none' and not tail and page in std: note['box'].append(page)
            for name, js in walk(pg, most):
                do(pg, js); n += 1; L = pg.evaluate(LINES)
                if L: bad.append('%s phone, %s: %s' % (W, name, L[:3]))
                if not had: do(po, js); had = bool(po.evaluate(LINES))
                over = pg.evaluate(TABLE)
                if over and tail: bad.append('%s phone, %s: a table runs %s px past the sheet' % (W, name, over))
                if pg.evaluate("!!document.querySelector('#panel .chsc')"):   # at a gate: the i button opens, and Back gives the gate again
                    do(pg, "document.getElementById('binfo').click()"); gates += 1; a = pg.evaluate("!!document.querySelector('#panel .refs')"); do(pg, "document.getElementById('back').click()")
                    if not a or not pg.evaluate("!!document.querySelector('#panel .chsc')"): bad.append('%s phone, %s: the i button at the gate: %s' % (W, name, a))
            if had and not tail and page in std: note['lines'].append(page)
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
                for x in (pg, po): do(x, "document.getElementById('%s').click()" % cur)
                a, o = pg.evaluate(STATE), po.evaluate(STATE)
                if a['shown'] == 'none' or (a['shown'], a['credit'], a['cls']) != (o['shown'], o['credit'], o['cls']): bad.append('%s phone: the credit of the current map is not as on main' % W)
            pg.close(); po.close(); line = '%s: %d states on a phone, %d gates among them' % (W, n, gates)
            # a tablet and a desktop
            for w, h in ((1024, 768), (1440, 900)):
                A, O = open_(NEW, page, tail, w, h), open_(OLD, page, tail, w, h); n = 0
                for x in (A, O): do(x, "__wm.views&&__wm.views()&&__wm.viewGo(0,'complete')"); x.clock.run_for(6000); x.wait_for_timeout(900)   # the credit has faded
                i1, i2 = (Image.open(io.BytesIO(x.screenshot())).convert('RGB') for x in (A, O)); d = ImageChops.difference(i1, i2); d = d.convert('L').point(lambda v: 255 if v > 6 else 0).getbbox()   # up to 4 levels of 255 here and there is the drawing's own rounding: main shows it against itself (pw1-africa, 19 Dec)
                if d: bad.append('%s %d: the opening picture differs from main in %s' % (W, w, d))
                for name, js in walk(A, most):
                    do(A, js); do(O, js); n += 1; a, o = A.evaluate(STATE), O.evaluate(STATE)
                    for k in ('panel', 'credit', 'shown', 'ov'):
                        if a[k] != o[k]:
                            j = next((q for q, (x, y) in enumerate(zip(str(a[k]), str(o[k]))) if x != y), 0); bad.append('%s %d, %s: the %s differs from main: ...%s... / ...%s...' % (W, w, name, k, str(a[k])[max(0, j - 30):j + 50], str(o[k])[max(0, j - 30):j + 50])); break
                for x in (A, O): do(x, "__wm.select(null);document.getElementById('binfo').click()")
                if not O.evaluate("/The map on screen/.test(document.getElementById('panel').textContent)"): do(O, "document.querySelector('.vwbar .vwc')&&document.querySelector('.vwbar .vwc').click()"); do(O, "document.getElementById('binfo').click()"); do(A, "document.getElementById('back').click()"); do(A, "document.querySelector('.vwbar .vwc')&&document.querySelector('.vwbar .vwc').click()"); do(A, "document.getElementById('binfo').click()")
                a, o = A.evaluate(STATE)['panel'], O.evaluate(STATE)['panel']; cut = re.sub(r'<section class="refs">.*?</section>', '', a, flags=re.S)
                if 'class="refs"' not in a: bad.append('%s %d: the i button has no sources section' % (W, w))
                if 'The map on screen' in o and cut != o: bad.append('%s %d: the i button lost or changed something besides the new section' % (W, w))
                A.close(); O.close()
            print(line + ', %d on a tablet and a desktop' % n, flush=True)
        # where a small screen begins, and a turn of the phone
        pg = open_(NEW, 'greene-sc-1781', CH, 860, 1000); got = []
        for w, h in ((860, 1000), (861, 1000), (844, 390), (390, 844), (1440, 900)):
            pg.set_viewport_size({'width': w, 'height': h}); pg.wait_for_timeout(200); do(pg, None); pg.clock.run_for(600); got.append((w, h, not pg.evaluate(LINES), pg.evaluate("getComputedStyle(document.getElementById('credit')).display") == 'none'))
        if [(g[2], g[3]) for g in got] != [(True, True), (False, False), (True, True), (True, True), (False, False)]: bad.append('where a small screen begins: %s' % got)
        pg.close(); br.close()
    shutil.rmtree(old)
    if not quick: print('standard pages that change on a phone: %d of %d show no source lines now, %d of them no reconstruction box either (the others have none at the opening: %s)' % (len(note['lines']), len(std), len(note['box']), ', '.join(sorted(set(std) - set(note['box'])))))
    return bad


if __name__ == '__main__':
    bad = formats(); print('format: %s' % ('all kept' if not bad else '%d failed' % len(bad)))
    if '--format' not in sys.argv: bad += browser('--quick' in sys.argv, '--alone' in sys.argv)
    for x in bad[:60]: print('FAIL:', x)
    print('check_fix21: %s' % ('all kept' if not bad else '%d failure(s)' % len(bad))); sys.exit(bool(bad))
