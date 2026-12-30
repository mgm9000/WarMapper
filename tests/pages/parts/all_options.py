r"""[A part of tests/pages/standard.py (21 Dec 2026, the check diet): until then tests/views/check_fix17.py. Its comparisons with "main as the fix found it"
are cut (tests/pages/data_guard.py and tests/preview/check_preview.py ask that of every branch against origin/main); its rules are kept.]

Checks for Fix 17 of the Greene chapter (17 Dec 2026): one Options button on every map.

Morgan, 15 Dec 2026, 18:44 PT: "Move 'Type of Map', 'Follow the Action', 'Map Option' and 'Battle Options' all under a small button under the hide the text
button on the right side of the map. Label the button 'Options'. When it is clicked open up the full range of options on the right side reading pane."
17 Dec, on the mock: "put the option button at the top of the stack of buttons on the right hand side"; "Every page now".

  python3 tests/pages/parts/all_options.py            format checks, then nine pages in headless Chrome at five sizes (about 12 minutes)
  python3 tests/pages/parts/all_options.py --quick    1440x900 only
  python3 tests/pages/parts/all_options.py --pages a,b   only those of the nine that are named
  python3 tests/pages/parts/all_options.py --format   no browser

The reference is the same page with the setting taken out (the row of menus over the map, as before Fix 17), so every control is compared with itself:
  - format: every playback page has the setting, from the preset `all`; against main as Fix 17 found it, no battle file differs in anything else;
  - the button reads Options, is the first of the buttons on the right at every size, the whole stack is on the map, and the row over the map is gone;
  - the stack with Options in it is no taller than it was without (20 px more on a phone on its side), so no button reaches down over a force;
  - the button is clear of the box, the phone's card, the Key and every force drawn, at the opening and at the end;
  - it opens the pane on Type of map, Follow the action, Map options and Battle options, in that order, less what the page does not have; every control
    of the old row is there, under its old name, and none is new;
  - presenter mode's bar is clear of Options, the box and the phone's card;
  - every control, used, leaves the map, the other controls and the address as it does on the reference page;
  - an address with a map, a moment and the info-boxes choice opens the same view; the keys work with Options open;
  - "Back to the text", the button and Escape close it; a unit, the i button and hiding the text close it; a pane folded away, or a phone's strip, is put back.
"""
import functools, http.server, json, os, re, socketserver, subprocess, sys, threading
import os, sys; sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))); import fonts_ready  # noqa: E402,F401  every page opened here waits for its fonts
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
BASE = os.environ.get('FIX17_BASE', '4e443c8')   # main as Fix 17 found it
CH = '/?chapter=greene-southern-campaign'
PAGES = [('cowpens', CH), ('guilford-courthouse', CH), ('greene-lead-up-1780', CH), ('greene-carolina-campaign', CH), ('greene-sc-1781', CH),   # the chapter's five
         ('greene-lead-up-1780', '/'), ('mylae', '/'), ('pw1-sicily', '/'), ('gettysburg', '/')]   # an orientation, a Punic battle, a Punic campaign, a standard battle
SIZES = [(1440, 900), (1920, 1080), (1024, 768), (390, 844), (844, 390)]
SET = re.compile(r'"controls": ?\{\s*"options": ?true\s*\},?\s*')
ROOM = """()=>{const w=document.getElementById('mapwrap').getBoundingClientRect(),R=e=>{if(!e||e.hidden||!e.offsetParent)return null;const r=e.getBoundingClientRect();return r.width?[r.left,r.top,r.right,r.bottom]:null},q=s=>R(document.querySelector(s));
 return {w:[w.left,w.top,w.right,w.bottom],b:q('#bopt'),text:(document.getElementById('bopt')||{textContent:''}).textContent,stack:[...document.querySelectorAll('.c-r .sq')].filter(e=>e.offsetParent).map(e=>[e.id,R(e)]),row:document.getElementById('ctl').children.length,
 box:q('#vwbox'),card:q('#vwcard'),key:q('#orkey'),clock:q('#when'),forces:__wm.mv.hits.filter(h=>h.r&&h.id&&!/^[CPN]:/.test(h.id)).map(h=>[h.id,[h.r[0]+w.left,h.r[1]+w.top,h.r[2]+w.left,h.r[3]+w.top]])}}"""
CTL = """()=>{const o=[];['bFollow'].concat(['pType','layers','pBattle'].flatMap(p=>[...document.querySelectorAll('#'+p+' button,#'+p+' input')].map(e=>e.id))).forEach(id=>{const e=document.getElementById(id);if(!e||e.hidden)return;
 const l=e.closest('label');o.push([id,((l||e).textContent||e.getAttribute('aria-label')||'').trim(),e.type==='checkbox'?e.checked:e.type==='range'?e.value:e.getAttribute('aria-pressed')])});return o}"""
STATE = "()=>({link:__wm.link(),ctl:(%s)(),box:__wm.boxMode(),body:document.getElementById('mapwrap').className})" % CTL
# the text shown, as a reader may choose: pages open with it hidden since 19 Dec 2026, and opening Options then brings the pane back and narrows the map, which the old menus did not
KEEP = "Storage.prototype.getItem=(g=>function(k){return /\\.pane$/.test(k)?'1':g.call(this,k)})(Storage.prototype.getItem)"
PANE = """()=>{const a=document.getElementById('optpane'),p=document.getElementById('panel'),r=a.getBoundingClientRect();return {open:!a.hidden,text:!p.hidden,hid:document.querySelector('.stage').classList.contains('nopane'),r:[r.left,r.top,r.right,r.bottom],
 exp:document.getElementById('bopt').getAttribute('aria-expanded'),sec:[...a.querySelectorAll('section')].filter(s=>!s.hidden).map(s=>s.id==='osFollow'?s.textContent.trim():s.querySelector('h3').firstChild.textContent.trim()),
 wide:a.scrollWidth-a.clientWidth,focus:(document.activeElement||{}).id,sheet:p.hidden?a.offsetHeight:p.offsetHeight}}"""


SLIDING = "()=>document.getAnimations().filter(a=>a instanceof CSSTransition&&a.playState==='running').length"


def settle(pg, most=3.0):
    """Wait, on the machine's own clock, until no CSS slide is running. The phone sheet opens over 0.25 s
    (.stage.sheet-anim), and the stepped page clock does not move CSS transitions: a slow machine measured it mid-slide."""
    import time
    end = time.time() + most
    while pg.evaluate(SLIDING) and time.time() < end: time.sleep(0.05)


def over(a, b): return bool(a and b and a[0] < b[2] - .5 and b[0] < a[2] - .5 and a[1] < b[3] - .5 and b[1] < a[3] - .5)


def formats():
    bad = []; n = 0
    for p in sorted(os.listdir(os.path.join(ROOT, 'playbacks'))):
        f = 'playbacks/%s/battle.json' % p
        if not os.path.exists(os.path.join(ROOT, f)): continue
        b = json.load(open(os.path.join(ROOT, f), encoding='utf-8')); n += 1
        if (b.get('playback') or {}).get('controls') != {'options': True}: bad.append('format: %s has no Options button' % p)
        # 21 Dec 2026 (the check diet): the comparison with main as Fix 17 found it is cut (tests/preview/check_preview.py holds standard pages to origin/main)
    # 27 Dec 2026 (D-430, Morgan: 'The label should be "Options" on all pages'): no sentence sends a reader to "Battle options". The heading
    # inside the open pane and the hover text of the button still name that group of settings.
    seen = ['app/page.html', 'app/player.js', 'tools/build.py'] + ['%s/%s/index.html' % (d, p) for d in ('playbacks', 'chapters', 'for-students', 'wars-and-campaigns')
            for p in sorted(os.listdir(os.path.join(ROOT, d))) if os.path.exists(os.path.join(ROOT, d, p, 'index.html'))] + ['index.html']
    for f in seen:
        if re.search(r'(?i)\b(in|under) Battle options', open(os.path.join(ROOT, f), encoding='utf-8').read()): bad.append('format: %s still sends a reader to "Battle options"' % f)
    print('format: %d pages, each with the Options setting' % n if not bad else 'format: %d pages' % n); return bad


def browser(sizes, only=None):
    global PAGES
    if only: PAGES = [q for q in PAGES if q[0] in only]
    if not PAGES: print('none of the pages this part opens is named'); return []
    from playwright.sync_api import sync_playwright
    class Q(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a): pass
    s = socketserver.ThreadingTCPServer(('127.0.0.1', 0), functools.partial(Q, directory=ROOT)); url = 'http://127.0.0.1:%d/playbacks/' % s.server_address[1]
    threading.Thread(target=s.serve_forever, daemon=True).start(); bad = []

    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=os.environ.get('CHROME_BIN') or None)

        def tick(pg, n):
            for _ in range(n): pg.clock.fast_forward(100)

        def rest(pg):
            last = None
            for _ in range(20):
                tick(pg, 5); c = pg.evaluate('__wm.link()')
                if c == last: return
                last = c

        def open_(page, tail, w, h, old=False, hash_=''):
            pg = b.new_page(viewport={'width': w, 'height': h}); pg.add_init_script(KEEP); W = '%s %dx%d' % (page, w, h); pg.on('pageerror', lambda e: bad.append('%s: page error: %s' % (W, e)))
            def send(r):
                if r.request.resource_type != 'document': return r.continue_() if '127.0.0.1' in r.request.url else r.abort()
                x = r.fetch(); t = x.text(); assert len(SET.findall(t)) == 1, W; r.fulfill(response=x, body=SET.sub('', t) if old else t)
            pg.route('**/*', send); pg.clock.install(); pg.goto(url + page + tail + hash_); pg.wait_for_function('!!window.__wm', timeout=60000); pg.wait_for_timeout(900)
            pg.clock.pause_at(pg.evaluate('Date.now()') + 1000); rest(pg); return pg

        def room(pg, W, w, h):
            k = pg.evaluate(ROOM); ids = [x[0] for x in k['stack']]; x0, y0, x1, y1 = k['w']
            if k['text'].strip() != 'Options' or not k['b']: bad.append('%s: no Options button' % W); return
            if ids[0] != 'bopt' or any(r[1] < k['b'][3] for i, r in k['stack'][1:]): bad.append('%s: Options is not at the top of the stack: %s' % (W, ids))
            n = len(ids) - 1; size, gap = (30, 4) if h <= 500 else (32, 6) if w <= 860 else (34, 6); was = n * size + (n - 1) * gap + (20 if h <= 500 else 0)   # a phone on its side: 20 px more
            tall = max(r[3] for i, r in k['stack']) - k['b'][1]
            if tall > was + .5: bad.append('%s: the buttons on the right reach %.0f px down, %.0f before Options' % (W, tall, was))
            if 'bpane' not in ids: bad.append('%s: the hide-the-text button is gone' % W)
            if k['row']: bad.append('%s: the row over the map is still there' % W)
            for i, r in k['stack']:
                if r[0] < x0 or r[1] < y0 or r[2] > x1 or r[3] > y1: bad.append('%s: %s runs off the map' % (W, i))
            for n in ('box', 'card', 'key', 'clock'):
                if over(k['b'], k[n]): bad.append('%s: Options lies on the %s' % (W, n))
            for i, r in k['forces']:
                if over(k['b'], r): bad.append('%s: Options lies on %s' % (W, i))

        def opened(pg, W, want, yes=True):
            settle(pg)
            k = pg.evaluate(PANE)
            if k['open'] != yes or k['text'] == yes or k['exp'] != ('true' if yes else 'false'): bad.append('%s: Options open %s, the text %s, the button says %s' % (W, k['open'], k['text'], k['exp']))
            if yes and (k['sec'] != want or k['wide'] > 0 or k['hid']): bad.append('%s: the pane holds %s (%d px too wide, folded away %s)' % (W, k['sec'], k['wide'], k['hid']))
            return k

        for w, h in sizes:
            phone = w <= 860 and h > 500
            for page, tail in PAGES:
                W = '%s %dx%d' % (page, w, h); pg = open_(page, tail, w, h); room(pg, W, w, h)
                fol = pg.evaluate("!!document.getElementById('bFollow')&&!document.getElementById('bFollow').hidden")
                want = ['Type of map'] + (['Follow the action'] if fol else []) + ['Map options', 'Battle options']
                h0 = pg.evaluate(PANE)['sheet']; pg.click('#bopt'); tick(pg, 8); k = opened(pg, W, want); m = pg.evaluate(ROOM)['w']
                if phone and not (k['r'][1] >= m[3] and k['r'][3] - k['r'][1] > 250) or not phone and abs(k['r'][0] - m[2]) > 1: bad.append('%s: Options is not in the place of the text: %s, the map %s' % (W, k['r'], m))
                if k['focus'] != 'optpane': bad.append('%s: the keyboard is not in Options (%s)' % (W, k['focus']))
                pg.click('#optback'); tick(pg, 5); k = opened(pg, W + ' back', want, False)
                if k['focus'] != 'bopt': bad.append('%s: Back to the text leaves the keyboard on %s' % (W, k['focus']))
                pg.click('#bopt'); tick(pg, 5); pg.click('#binfo'); tick(pg, 5); opened(pg, W + ' i', want, False)
                if not re.search('map', pg.inner_text('#panel')[:400], re.I): bad.append('%s: the i button did not show the map details' % W)
                pg.click('#bopt'); tick(pg, 5); pg.click('#binfo'); tick(pg, 5); opened(pg, W + ' i again', want, False)   # i was on underneath: still the map details
                if not re.search('map', pg.inner_text('#panel')[:400], re.I): bad.append('%s: the i button from Options did not show the map details' % W)
                pg.click('#bopt'); tick(pg, 5); pg.click('#bpane'); tick(pg, 5); k = pg.evaluate(PANE)
                if not k['hid'] or k['open']: bad.append('%s: hiding the text with Options open' % W)
                pg.click('#bopt'); tick(pg, 5); opened(pg, W + ' folded', want); pg.keyboard.press('Escape'); tick(pg, 5); k = pg.evaluate(PANE)
                if k['open'] or not k['hid']: bad.append('%s: Escape does not put a folded pane back' % W)
                pg.click('#bpane'); tick(pg, 5); opened(pg, W + ' shown', want, False)
                if phone:
                    pg.evaluate("document.getElementById('grab').click()"); a = pg.evaluate(PANE)['sheet']; pg.click('#bopt'); tick(pg, 8); up = pg.evaluate(PANE)['sheet']; pg.click('#bopt'); tick(pg, 8); z = pg.evaluate(PANE)['sheet']
                    if up < 250 or abs(z - a) > 2: bad.append('%s: the sheet went %d, %d, %d px' % (W, a, up, z))
                u = pg.evaluate("(__wm.scene().filter(x=>x.drawn)[0]||{}).id||null")
                if u:
                    pg.click('#bopt'); tick(pg, 5); pg.evaluate('u=>__wm.select(u)', u); tick(pg, 5); opened(pg, W + ' a unit', want, False); pg.evaluate('__wm.select(null)')
                if pg.evaluate("!!document.getElementById('cPres')"):   # the presenter's bar: beside the box, under the card, clear of Options
                    pg.evaluate('__wm.presenter.set(true)'); tick(pg, 6); q = pg.evaluate(ROOM); z = pg.evaluate("()=>{const r=document.getElementById('prpill').getBoundingClientRect();return [r.left,r.top,r.right,r.bottom]}")
                    for what, r in [('Options', q['b']), ('box', q['box']), ('card', q['card'])]:
                        if over(z, r): bad.append('%s: the presenter bar lies on the %s' % (W, what))
                    pg.evaluate('__wm.presenter.set(false)'); tick(pg, 3)
                n = pg.evaluate('__wm.views()?__wm.views().n:0')
                pg.evaluate("n=>{if(n)__wm.viewGo(n-1,'complete');else{const a=document.getElementById('time');a.value=a.max;a.dispatchEvent(new Event('input',{bubbles:true}))}}", n); rest(pg); room(pg, W + ' at the end', w, h); pg.close()
            print('%dx%d: %d pages looked at' % (w, h, len(PAGES)))
        # every control against the old row
        for page, tail in PAGES:
            new, old = open_(page, tail, 1440, 900), open_(page, tail, 1440, 900, True); new.click('#bopt'); P = (new, old)
            def both(f, arg=None):
                for q in P: q.evaluate(f, arg); rest(q)
                return [q.evaluate(STATE) for q in P]
            if not new.evaluate('__wm.views()?1:0'): both("()=>{const a=document.getElementById('time');a.value=2200;a.dispatchEvent(new Event('input',{bubbles:true}))}")
            else: both("()=>__wm.viewGo(1,'complete')")   # a page in views plays its first view by itself: both stand still at the end of the second
            A, B = [q.evaluate(STATE) for q in P]
            if [x[:2] for x in A['ctl']] != [x[:2] for x in B['ctl']]: bad.append('%s: the controls are not those of the old row: %s' % (page, [x for x in A['ctl'] if x[:2] not in [y[:2] for y in B['ctl']]] + [y for y in B['ctl'] if y[:2] not in [x[:2] for x in A['ctl']]]))
            n = 0
            for cid, label, v in A['ctl']:
                if cid == 'bLink': continue   # it writes the clipboard; the address it copies is compared at every step
                f = "id=>{const e=document.getElementById(id);if(e.type==='range'){e.value=40;e.dispatchEvent(new Event('input',{bubbles:true}))}else e.click()}"
                a, o = both(f, cid); n += 1
                if a != o: bad.append('%s: "%s" does not do what it did: %s' % (page, label, [(k, a[k], o[k]) for k in a if a[k] != o[k]][:2]))
                if not new.evaluate("!document.getElementById('optpane').hidden"): bad.append('%s: "%s" closes Options' % (page, label)); new.click('#bopt')
            for key in 'mfnup':   # the keys, with Options open
                for q in P: q.evaluate("document.activeElement&&document.activeElement.blur()"); q.keyboard.press(key); rest(q)
                a, o = [q.evaluate(STATE) for q in P]
                if a != o: bad.append('%s: the key %s does not do what it did' % (page, key.upper()))
            link = new.evaluate('__wm.link()'); new.close(); old.close()
            if 'boxes=' not in link: link += '&boxes=off'
            P = (open_(page, tail, 1440, 900, False, link), open_(page, tail, 1440, 900, True, link)); a, o = [q.evaluate(STATE) for q in P]
            if a != o: bad.append('%s: the address %s opens differently' % (page, link))
            [q.close() for q in P]; print('%s: %d controls and 5 keys do what they did; the address opens the same view' % (page, n))
        b.close()
    return bad


if __name__ == '__main__':
    bad = formats()
    if '--format' not in sys.argv: bad += browser(SIZES[:1] if '--quick' in sys.argv else SIZES, sys.argv[sys.argv.index('--pages') + 1].split(',') if '--pages' in sys.argv else None)
    print('\n'.join(['FAIL'] + bad) if bad else 'All Fix 17 checks pass.'); sys.exit(1 if bad else 0)
