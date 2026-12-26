r"""The event buttons (26 Dec 2026, D-498, SR-74): "Next event" and "Back one event", on every page with a box of numbered events. Used by the page checks:
trenton_campaign.py (its three pages, quick tier) and chapter.py (the five Greene pages, full tier).

What it holds: Next event lights every numbered line in order, none left out, however fast it is pressed, and always reaches the end; a run takes about a
second and never waits at an event; the camera's rule stands (nothing runs while a battle's camera moves); Back one event goes one back at each press; a
page with no such box has no buttons; on a phone they stand beside the card and under nothing.
"""
import common as C

GO, BACK = "document.getElementById('ffgo').click()", "document.getElementById('ffback').click()"
VW = "(()=>{const v=__wm.views();return {i:v.i,n:v.n,ph:v.phase,gate:v.gate,t:v.t,lit:v.lines.filter(l=>l.n!=null&&l.state!=='pale').map(l=>+l.n),all:v.lines.filter(l=>l.n!=null).map(l=>+l.n)}})()"
KB = "(()=>{const k=__wm.keyBox();return {ph:k.phase,t:k.t,pl:k.playing,mv:k.moving,T1:__wm.battle.isoOf(k.t),lit:k.lines.filter(l=>l.state!=='pale').map(l=>+l.n),all:k.lines.map(l=>+l.n)}})()"


def views(br, rep, page, tail):
    W = 'event buttons, ' + page; pg, errs = C.open_stepped(br, page, 1440, 900, tail)
    pg.evaluate("__wm.viewGo(0,'play')"); n = pg.evaluate(VW)['n']; done, seen, slow, presses = {}, set(), 0, 0
    while presses < 90:
        s = pg.evaluate(VW)
        if s['ph'] == 'ease' and not s['gate']: C.tick(pg); continue
        if s['i'] >= n or (s['i'] == n - 1 and s['ph'] == 'end'): break
        done.setdefault(s['i'], (s['lit'], s['all'])); lit = len(s['lit']); pg.evaluate(GO); presses += 1; took = 0
        while took < 40:      # until a line more is lit, or the view (or the gate) gives way
            C.tick(pg); took += 1; q = pg.evaluate(VW); seen.add((q['i'], tuple(q['lit'])))
            if q['i'] != s['i'] or q['gate'] != s['gate'] or len(q['lit']) > lit or q['ph'] == 'end': break
        slow = max(slow, took * C.STEP / 1000); done[q['i']] = (q['lit'], q['all'])
    rep.ok(presses < 90 and sorted(done) == list(range(n)), '%s: the button does not reach the last view: %s' % (W, sorted(done)))
    bad = {i + 1: v for i, v in done.items() if v[0] != v[1]}; rep.ok(not bad, '%s: numbered lines never lit: %s' % (W, bad))
    rep.ok(slow <= 1.5, '%s: a press takes %.1f s to show its event' % (W, slow))
    s = pg.evaluate(VW); was = len(s['lit'])
    for k in range(min(3, was - 1)):
        pg.evaluate(BACK); C.tick(pg, 2); q = pg.evaluate(VW); rep.ok(q['ph'] == 'play' and (len(q['lit']) < was or (not k and len(q['lit']) == was)),   # the first press may take the last event again
                '%s: Back one event, press %d: %d lines lit, %d before' % (W, k + 1, len(q['lit']), was)); was = len(q['lit'])
    rep.ok(not errs, '%s: page errors: %s' % (W, errs[:3])); rep.note('%s: %d presses, %d views' % (W, presses, n)); pg.close()


def battle(br, rep, page, tail):
    W = 'event buttons, ' + page; pg, errs = C.open_stepped(br, page, 1440, 900, tail, drawn=False)
    ran, slow, presses, order = 0, 0, 0, []
    while presses < 30:
        s = pg.evaluate(KB); pg.evaluate(GO); presses += 1; took = 0; last = s
        while took < 160:
            C.tick(pg); q = pg.evaluate(KB); took += 0 if q['mv'] or q['ph'] != 'run' else 1
            if q['mv'] and last['mv'] and abs(q['t'] - last['t']) > 1e-6: ran += 1
            last = q
            if len(q['lit']) > len(s['lit']) or (q['ph'] == 'run' and not q['pl']): break
        slow = max(slow, took * C.STEP / 1000); order.append(len(q['lit']))
        if not q['pl']: break
    rep.ok(presses < 30 and last['lit'] == last['all'] and order[:len(last['all'])] == [i + 1 for i in range(len(last['all']))], '%s: the presses light %s of %d lines' % (W, order, len(last['all'])))
    rep.ok(not ran, '%s: the clock ran in %d frames while the camera moved' % (W, ran)); rep.ok(slow <= 2, '%s: a press takes %.1f s to show its event' % (W, slow))
    was = len(last['lit'])
    for k in range(3):
        pg.evaluate(BACK); C.tick(pg, 2); q = pg.evaluate(KB); rep.ok(q['pl'] and len(q['lit']) == was - (1 if k else 0), '%s: Back one event, press %d: %d lines lit, %d before' % (W, k + 1, len(q['lit']), was)); was = len(q['lit'])
    rep.ok(not errs, '%s: page errors: %s' % (W, errs[:3])); rep.note('%s: %d presses' % (W, presses)); pg.close()


def phone(br, rep, page, tail):
    """on a phone: on the map, at the end of the card, clear of the card and of the map's own buttons, and the bar as it was"""
    pg = br.b.new_page(viewport={'width': C.PHONE[0], 'height': C.PHONE[1]}); pg.goto('http://127.0.0.1:%d/playbacks/%s/%s' % (C.serve(), page, tail))
    pg.wait_for_function('window.__wm&&document.getElementById("ffgo")', timeout=90000); pg.wait_for_timeout(800)
    q = pg.evaluate("""(()=>{const r=e=>{const b=e.getBoundingClientRect();return [b.left,b.top,b.right,b.bottom]},f=document.querySelector('.ffg');
      return {f:r(f),o:['#vwcard','#bset','.ctl.c-r'].map(s=>document.querySelector(s)).filter(e=>e&&e.offsetParent).map(r),bar:!!f.closest('.tlbar')}})()"""); a = q['f']
    hit = [b for b in q['o'] if a[0] < b[2] - 1 and a[2] > b[0] + 1 and a[1] < b[3] - 1 and a[3] > b[1] + 1]
    rep.ok(not q['bar'] and a[2] > a[0] and not hit, 'event buttons, %s on a phone: %s over %s' % (page, a, hit)); pg.close()


def none(br, rep, page):
    """a page with no box of numbered events: no buttons"""
    pg = br.b.new_page(viewport={'width': 1440, 'height': 900}); pg.goto('http://127.0.0.1:%d/playbacks/%s/' % (C.serve(), page))
    pg.wait_for_function('window.__wm&&__wm.mv&&document.getElementById("panel").innerHTML.length>50', timeout=90000); pg.wait_for_timeout(800)
    rep.ok(not pg.evaluate("!!document.getElementById('ffgo')"), 'event buttons: %s opened alone has them and no box' % page); pg.close()
