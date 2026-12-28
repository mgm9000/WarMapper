r"""The regression check of Greene's campaign in the Carolinas (`greene-carolina-campaign`), from the HIST 340 Greene chapter and alone
(21 Dec 2026, the check diet: what check_fix11, check_fix15, check_fix18 and check_fix23 asked of this page, without their snapshots).

  python3 tests/pages/campaign.py                the quick tier: the rows, routes and settings (no browser), the page played through at 1440x900, a phone
  python3 tests/pages/campaign.py --tier full    and two more sizes, presenter mode, Back, the pane, a phone, links to legs, the page alone

Rules and decisions:
  - D-265..D-274 (Fix 11): six views, one a leg, 4, 4, 4, 5, 6 and 5 numbered lines, each sourced and tied to a mark; the standard page has no views;
    the exporter refuses bad values; the legs' box rules (tests/pages/legs.py);
  - D-283..D-290 (Fix 15) and SR-56: every move follows a road or has a recorded reason; routes low, kind land, with a method and a basis; crossings as
    waypoints; no main river crossed but at a road; no march over 40 km a day but the one recorded;
  - D-325..D-332 (Fix 18): from the chapter Morgan (brigade since 27 Dec 2026) until Greene takes command on 30 Jan, then Greene (army), never both, never neither; no
    note calls a road "straight";
  - D-397..D-405 (Fix 23): pace_seconds 74, the box 2 s then a 0.5 s fade, the camera's move 2 s; the page about 106 s at every size;
  - SR-24, D-367..D-386: a phone has no box, a card that names the leg;
  - D-171 (Morgan, 27 Dec 2026: "I agree with the proposal a", "Also provide a link to the battle."): leg 1's box opens on one paragraph, the result of
    Cowpens, with no number, no dash and no indent; the map waits its reading time (3 words a second, at least 4 s) before number 1; under it "Open the
    full battle" opens Cowpens in a new tab by click, by key and by a tap on a phone, and the leg waits while the reader is away; Gate I is as it was.
"""
import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C, legs

PAGE = 'greene-carolina-campaign'; AMERICANS = {'GC-MO', 'GC-GR'}; NUMS = [4, 4, 4, 5, 6, 5]; LENGTH = (100, 120)   # 111 s since 27 Dec 2026 (106 before the opening paragraph)
OPENING = "Morgan has destroyed Tarleton's force at Cowpens. Cornwallis is already marching into North Carolina."   # the wording Morgan picked, 27 Dec 2026
READ = max(4, len(OPENING.split()) / 3); SKIP = {0: 1}   # leg 1 has one line before its number 1
C.MORE[PAGE] = {'names': ['Cowpens']}


def formats(rep):
    for v in C.entry(PAGE)['views']:
        want = {'pace_seconds': 74, 'run_on_seconds': 2, 'fade_out_seconds': 0.5, 'ease_seconds': 2}
        rep.ok({k: v.get(k) for k in want} == want, 'format: view %d has %s, not %s (D-401)' % (v['n'], {k: v.get(k) for k in want}, want))
    e = C.entry(PAGE); V = e['views']; top = V[0]['lines'][0]
    rep.ok((top['kind'], top['number'], top['text']) == ('plain', None, OPENING) and set(top['sources']) == {'S148', 'S166'}, 'format: leg 1 opens on %s (D-171)' % top)
    rep.ok(sum(l['kind'] == 'plain' for v in V for l in v['lines']) == 1 and [bool(v.get('read_first')) for v in V] == [True] + [False] * 5, 'format: the one opening paragraph, and its wait, are not on leg 1 alone (D-171)')
    C.part(rep, 'campaign_views')                     # Fix 11: six views, their lines, sources and ties; the exporter's refusals
    C.part(rep, 'campaign_routes')                    # Fix 15: the routes follow roads (files only)
    C.part(rep, 'campaign_commanders')                # Fix 18: Cornwallis by the Nation Ford road; no "straight"; the exporter's refusals (files only)


def who(R, rep, W, legs_=range(6)):
    """Fix 18 (D-325..D-332): Morgan until Greene takes command on 30 Jan, then Greene; never both, never neither; the clash is named on leg 1, clear of the box"""
    L = C.legs(R)
    for i in legs_:
        seen = []
        for r in L.get(i, []):
            if r['ph'] == 'ease' or not r['u']: continue
            g = {u[0] for u in r['u']} & AMERICANS
            if not seen or seen[-1] != g: seen.append(g)
        want = [{'GC-MO'}] if i == 0 else [{'GC-MO'}, {'GC-GR'}] if i == 1 else [{'GC-GR'}]
        rep.ok(seen == want, '%s leg %d: the Americans shown are %s, not %s' % (W, i + 1, [sorted(x) for x in seen], [sorted(x) for x in want]))
    F = [r for r in L.get(0, []) if r['ph'] == 'play']; N = [(q[1], r['box']) for r in F for q in r['x']['nm']]
    if rep.ok(N, '%s leg 1: the clash is not named "Cowpens"' % W):
        rep.ok(not any(b and a[0] < b[2] and a[2] > b[0] and a[1] < b[3] and a[3] > b[1] for a, b in N), '%s leg 1: "Cowpens" is under the box' % W)


def reading(R, rep, W):
    """D-171: the paragraph lit and whole for its reading time before number 1, no force moving and nothing numbered meanwhile"""
    F = []
    for r in C.legs(R).get(0, []):
        if r['ph'] != 'play': continue
        if r['mk']: break
        F.append(r)
    lit = [r for r in F if r['ln'][0] == 'cur' and (r.get('op') or 0) >= 0.99 and r['box']]; s = len(lit) * C.STEP / 1000
    rep.ok(READ - 0.1 <= s <= READ + 0.3, '%s leg 1: the opening paragraph stands %.1f s before number 1, not %.1f' % (W, s, READ))
    at = {tuple((u[0], round(u[1]), round(u[2])) for u in r['u']) for r in lit[2:]}; rep.ok(len(at) <= 1, '%s leg 1: a force moves while the opening paragraph is read' % W)
    rep.note('%s: the opening paragraph %.1f s' % (W, s))


TOP = """(()=>{const b=document.getElementById('vwbox'),h=b.querySelector('h2'),p=h.nextElementSibling,t=p.querySelector('.vwt'),k=p.querySelector('.vwfull'),x=e=>{const r=document.createRange();r.selectNodeContents(e);return r.getBoundingClientRect()},v=__wm.views();
 return {cls:p.className,words:t.textContent,num:!!p.querySelector('.vwn'),dash:/^[\\s\\u2013\\u2014-]/.test(t.textContent),in:Math.round(x(t).left-x(h).left),link:k?k.textContent.trim():null,name:k&&k.getAttribute('aria-label'),
  below:k?x(k).top>=x(t).bottom-1:false,links:[...document.querySelectorAll('.vwfull')].map(e=>e.closest('#vwbox')?'box':e.closest('#panel')?'text':'?'),over:v.over,read:v.read,web:/https?:/.test(p.textContent)}})()"""


def opens(pg, act, rep, W):
    """the act opens Cowpens as it stands in a new tab, and this page stays"""
    was = pg.url.split('#')[0]
    try:
        with pg.context.expect_page(timeout=15000) as q: act()
        u = q.value.url; q.value.close()
    except Exception as e: rep.fail('%s: the link opened no new tab (%s)' % (W, str(e)[:60])); return
    rep.ok(re.search(r'/playbacks/cowpens/$', u) and pg.url.split('#')[0] == was, '%s: the link opened %s, and the page is at %s' % (W, u, pg.url))


def opening(br, rep):
    """D-171: the paragraph and its link, on the page itself; the link by click and by key; the leg waits for a reader who is away; a phone"""
    for w, h in C.FULL_SIZES:
        pg, errs = C.open_stepped(br, PAGE, w, h); W = '%dx%d leg 1' % (w, h); pg.evaluate("__wm.viewGo(0,'play')"); C.tick(pg); s = pg.evaluate(TOP)   # from the leg's first moment, however long the page took to load
        rep.ok(s['cls'].split()[:2] == ['vwl', 'plain'] and s['words'] == OPENING, '%s: the box opens on %r' % (W, s['words'][:60]))
        rep.ok(not s['num'] and not s['dash'] and abs(s['in']) <= 1, '%s: the paragraph has a number or a dash, or is set in by %d px' % (W, s['in']))
        rep.ok(s['link'] == 'Open the full battle \u2197' and s['below'] and not s['web'], '%s: the link reads %r, on a line of its own: %s' % (W, s['link'], s['below']))
        rep.ok(s['links'] == ['text', 'box'] or s['links'] == ['box', 'text'] or s['links'] == ['box'], '%s: the link stands in %s' % (W, s['links']))
        if (w, h) != (1280, 720): rep.ok(s['over'] == 0, '%s: the box scrolls (%d px too long)' % (W, s['over']))
        else: rep.note('%s: the box is %d px too long' % (W, s['over']))
        if (w, h) == (1440, 900):
            C.tick(pg, 40); s = pg.evaluate('(()=>{const v=__wm.views();return [v.phase,v.read,v.marks.length]})()'); rep.ok(s[0] == 'play' and abs(s[1] - READ) < 0.01 and s[2] == 0, '%s: the wait is %s (the link\'s words must not count)' % (W, s))
            opens(pg, lambda: pg.click('#vwbox .vwfull'), rep, W + ', a click'); pg.focus('#vwbox .vwfull')
            opens(pg, lambda: pg.keyboard.press('Enter'), rep, W + ', Enter'); opens(pg, lambda: pg.keyboard.press(' '), rep, W + ', Space')
            see = "x=>{Object.defineProperty(document,'visibilityState',{value:x,configurable:true});document.dispatchEvent(new Event('visibilitychange'))}"
            C.tick(pg, 40); a = pg.evaluate('(()=>{const v=__wm.views();return [v.i,v.phase,v.t]})()'); pg.evaluate("document.querySelector('#vwbox .vwfull').click()"); pg.evaluate(see, 'hidden'); pg.clock.fast_forward(90000); pg.evaluate(see, 'visible'); C.tick(pg)
            b = pg.evaluate('(()=>{const v=__wm.views();return [v.i,v.phase,v.t]})()'); rep.ok(a[:2] == b[:2] == [0, 'play'] and b[2] - a[2] < 0.5, '%s: after 90 s away at the battle the page went from %s to %s' % (W, a, b))
            C.tick(pg, 25); q = pg.evaluate("[__wm.views().lines.map(l=>l.state).indexOf('cur'),document.activeElement.className]"); rep.ok(q[0] > 0 and q[1] == 'vwfull', '%s: with line %d lit the link has lost the keyboard (%r)' % (W, q[0], q[1]))
        rep.ok(not errs, '%s: page errors: %s' % (W, errs[:2])); pg.close()
    cx = br.b.new_context(viewport={'width': C.PHONE[0], 'height': C.PHONE[1]}, has_touch=True, is_mobile=True); pg = cx.new_page(); W = 'a phone, leg 1'
    pg.goto('http://127.0.0.1:%d/playbacks/%s/%s' % (C.serve(), PAGE, C.CH)); pg.wait_for_function("window.__wm&&__wm.views()&&__wm.views().phase==='play'", timeout=90000)
    rep.ok(pg.evaluate('__wm.views().read') == 0, '%s: the map waits though no text is shown' % W)
    pg.tap('#bpane'); pg.evaluate("__wm.viewGo(0,'play')"); pg.wait_for_function("__wm.views().phase==='play'", timeout=30000); rep.ok(abs(pg.evaluate('__wm.views().read') - READ) < 0.01, '%s: with its text open the map does not wait' % W)
    q = pg.evaluate("(()=>{const l=[...document.querySelectorAll('#panel .vwpl .vwl')],k=l[0].querySelector('.vwfull');return [l[0].className.indexOf('plain')>0,!!k,k?k.getBoundingClientRect().height:0]})()"); rep.ok(q[0] and q[1] and q[2] >= 44, '%s: the text does not open on the paragraph with a link a finger high: %s' % (W, q))
    pg.locator('#panel .vwfull').scroll_into_view_if_needed(); y = pg.evaluate("document.getElementById('panel').scrollTop"); pg.wait_for_function("__wm.views().lines.map(l=>l.state).indexOf('cur')>1", timeout=60000); y2 = pg.evaluate("document.getElementById('panel').scrollTop")
    rep.ok(abs(y - y2) <= 1, '%s: the text jumped from %d to %d px when a line lit' % (W, y, y2)); opens(pg, lambda: pg.tap('#panel .vwfull'), rep, W + ', a tap'); cx.close()


def quick(br, rep):
    R, kb, gates, errs = C.recording(br, PAGE); rep.ok(not errs, '1440x900: page errors: %s' % errs[:2])
    legs.judge(R, rep, '1440x900', NUMS, LENGTH, skip=SKIP); who(R, rep, '1440x900'); reading(R, rep, '1440x900')
    opening(br, rep)
    C.phone(br, PAGE, rep)


def full(br, rep, argv):
    for w, h in C.FULL_SIZES[1:]:
        W = '%dx%d' % (w, h); R, kb, gates, errs = C.recording(br, PAGE, w, h); legs.judge(R, rep, W, NUMS, LENGTH, skip=SKIP); who(R, rep, W); reading(R, rep, W); rep.ok(not errs, '%s: page errors: %s' % (W, errs[:2]))
    legs.walk(br, rep, PAGE, NUMS, 'cowpens', 'CGE25', 4, 'Pyle', skip=SKIP)
    pg, errs = C.open_stepped(br, PAGE, C.PHONE[0], C.PHONE[1]); pg.evaluate('q=>{window.__more=q}', C.MORE[PAGE]); R, kb, gates = C.play(pg, PAGE, stop_at=2); who(R, rep, '390x844', (0, 1)); rep.ok(not errs, '390x844: page errors: %s' % errs[:2]); pg.close()
    drawn = 'window.U?U.u.map(u=>u[0]):[]'
    for vw, want in ((1, 'GC-MO'), (2, 'GC-GR'), (3, 'GC-GR'), (6, 'GC-GR')):   # a link to a leg shows the leg's end; a link to leg 1 plays it
        pg, errs = C.open_stepped(br, PAGE, 1440, 900, C.CH + '#vw=%d' % vw)
        for _ in range(60):
            if pg.evaluate(drawn): break
            C.tick(pg)
        g = set(pg.evaluate(drawn)) & AMERICANS; rep.ok(g == {want} and not errs, 'a link to leg %d: the Americans shown are %s, not %s %s' % (vw, sorted(g), want, errs[:1])); pg.close()
    for day in ('1781-01-18', '1781-01-28', '1781-01-30', '1781-02-02'):   # the standard page shows Greene throughout
        pg, errs = C.open_stepped(br, PAGE, 1440, 900, '#at=' + day); C.tick(pg, 10); u = set(pg.evaluate(drawn)); rep.ok('GC-GR' in u and 'GC-MO' not in u and not errs, '%s without the chapter: %s %s' % (day, sorted(u), errs[:1])); pg.close()
    C.part(rep, 'campaign_routes', '--browser')


if __name__ == '__main__':
    sys.exit(C.run(sys.modules[__name__], sys.argv[1:]))
