"""What the two pages of the chapter in legs share (the campaign and South Carolina 1781): one numbered box a leg (Fix 11, Fix 16), played
through from the chapter on the page's own clock (common.play), and judged frame by frame.

  - SR-65: inside a leg the clock never stands still over 0.3 s while a force is on the move;
  - D-266..D-274 (Fix 11) and D-316..D-324 (Fix 16): nothing drawn while the camera eases to a leg; every number of a leg comes on once, in
    order, its line lit; the box covers no force, number or clash at any frame;
  - D-397..D-405 (Fix 23): after a leg's last number the box stays 2 s and fades over 0.5 s; the next leg follows with no click; the last leg
    keeps its box and offers Next page; the clock never runs while the camera moves; the page's length;
  - walk(), full tier: presenter mode holds once a leg and waits for Right; Back shows the leg before whole; on leg 1 Back leads to the page before; an
    event in the pane opens its leg with its detail; a phone's card names the leg; the page alone is not in views and keeps its legs.
Until 23 Dec 2026 the walks campaign_legs and sc_legs asked these on the machine's clock (tests/retired/).
"""
import common as C


def judge(R, rep, W, nums, length, presenter=False, after='Next page', skip={}):
    """skip: {leg: lines with no number before its number 1} (27 Dec 2026: the campaign's leg 1 opens on a paragraph)"""
    C.covered(R, rep, W, skip=lambda r: r.get('gate') is not None)
    C.eased_drawn(R, rep, W)
    C.halts(R, rep, W)
    rc = C.clock_while_camera(R); rep.ok(not rc, '%s: the clock runs while the camera moves (%d frames)' % (W, rc))
    L = C.legs(R)
    rep.ok(sorted(L) == list(range(len(nums))), '%s: legs seen %s (1 to %d wanted)' % (W, [k + 1 for k in sorted(L)], len(nums)))
    first, pairs = C.numbers(R, False); off = lambda k: (k[0], k[1] - skip.get(k[0], 0))   # a number's place among the leg's numbers
    first = {off(k): s for k, s in first.items()}; pairs = [(off(a), off(c), g) for a, c, g in pairs]
    for i, n in enumerate(nums):
        got = sorted(j for (v, j) in first if v == i)
        rep.ok(got == list(range(n)), '%s leg %d: numbers %s came on (1 to %d wanted)' % (W, i + 1, [j + 1 for j in got], n))
        order = sorted(got, key=lambda j: (round(first[(i, j)], 2), j)); rep.ok(order == got, '%s leg %d: the numbers came on out of order: %s' % (W, i + 1, [j + 1 for j in order]))
        lit = {j for r in L.get(i, []) for j, s in enumerate(r.get('ln') or []) if s == 'cur' and j >= skip.get(i, 0)}
        rep.ok(len(lit) >= n - sum(1 for a, c, g in pairs if a[0] == i and g < 0.05), '%s leg %d: %d of %d lines lit' % (W, i + 1, len(lit), n))
    C.box_after_last(R, rep, W, hold=None if presenter else 2.0)
    last = R[-1]; rep.ok((last.get('op') or 0) >= 0.99 and last.get('i') == len(nums) - 1, '%s: the last leg does not keep its box (leg %s, %s)' % (W, (last.get('i') or 0) + 1, last.get('op')))
    rep.ok(after in (last.get('nx') or ''), '%s: the bar on the last leg reads %r, not %s' % (W, last.get('nx'), after))   # South Carolina 1781 goes on to Gate IV first
    if presenter: rep.ok(last['holds'] == list(range(len(nums) - 1)) and all(last['waited']), '%s: held at legs %s (once a leg but the last), waited for Right: %s' % (W, [k + 1 for k in last['holds']], last['waited'])); return first, pairs
    sec = C.seconds(R); rep.ok(length[0] <= sec <= length[1], '%s: the page takes %.0f s (%d to %d wanted)' % (W, sec, length[0], length[1]))
    under = [(a, c, g) for a, c, g in pairs if g < 2 - 1e-6]
    rep.note('%s: page %.0f s; numbers %d; pairs under 2 s: %s' % (W, sec, len(first), ', '.join('%d.%d-%d %.1f' % (a[0] + 1, a[1] + 1, c[1] + 1, g) for a, c, g in under) or 'none'))
    return first, pairs


STATE = """(()=>{const v=__wm.views(),c=document.getElementById('vwcard');return {i:v.i,phase:v.phase,gate:v.gate,gateId:v.gateId,op:v.op,lines:v.lines.map(x=>x.state),
 marks:v.marks.filter(q=>q.key.split(':')[0]===String(v.i)).map(q=>q.n).sort(),card:c&&!c.hidden?c.textContent:null,box:(document.getElementById('vwbox')||{}).textContent||'',
 pane:document.getElementById('panel').textContent,next:(document.getElementById('vwnext')||{}).textContent||'',go:!!document.querySelector('#panel #gatego')}})()"""


def state(pg, frames=0):
    C.tick(pg, frames); return pg.evaluate(STATE)


def whole(s, i, n):
    """leg i as it stands at its end: every number on, every line lit, the box full"""
    return s['i'] == i and s['phase'] == 'end' and not s['gate'] and s['marks'] == list(range(1, n + 1)) and 'pale' not in s['lines'] and s['op'] > 0.99


def walk(br, rep, page, nums, before, event, leg, words, after='Next page', skip={}):
    """at 1440x900: presenter mode played through; Back; an event of the pane (its id, its leg, a word of its detail); then a phone and the page alone"""
    R, kb, gates, errs = C.recording(br, page, presenter=True); judge(R, rep, '1440x900 presenter', nums, None, presenter=True, after=after, skip=skip); rep.ok(not errs, 'presenter: page errors: %s' % errs[:2])
    pg, errs = C.open_stepped(br, page, 1440, 900); pg.evaluate("__wm.viewGo(2,'complete')"); C.tick(pg, 45); pg.evaluate("document.getElementById('vwback').click()"); s = state(pg, 45)
    rep.ok(whole(s, 1, nums[1]), 'Back from leg 3: not leg 2 whole (leg %d, %s, numbers %s, lines %s, box %.2f)' % (s['i'] + 1, s['phase'], s['marks'], s['lines'], s['op']))
    pg.evaluate("__wm.viewGo(0,'complete')"); C.tick(pg, 45); bk = pg.evaluate("p=>[!document.getElementById('vwback').disabled,!!document.querySelector('#panel [data-lnk=\"'+p+'\"]')]", before)
    rep.ok(bk == [True, True], 'leg 1: Back to %s is not offered (bar %s, pane %s)' % (before, bk[0], bk[1]))
    pg.evaluate("e=>{const d=document.querySelector('#panel details.evs');if(d)d.open=true;const b=document.querySelector('#panel button[data-orev=\"'+e+'\"]');if(b)b.click()}", event); s = state(pg, 45)
    rep.ok(s['i'] == leg and s['phase'] == 'end' and words in s['pane'], 'the pane: %s did not open leg %d with its detail (leg %d, %s)' % (event, leg + 1, s['i'] + 1, s['phase']))
    rep.ok(not errs, 'Back and the pane: page errors: %s' % errs[:2]); pg.close()
    pg, errs = C.open_stepped(br, page, C.PHONE[0], C.PHONE[1]); s = state(pg, 10); rep.ok('Leg 1 of %d' % len(nums) in (s['card'] or ''), '390x844: the card does not name the leg (%r)' % s['card']); pg.close()
    pg, errs = C.open_stepped(br, page, 1440, 900, ''); alone = pg.evaluate('[__wm.views(),__wm.orientation.legs()]')
    rep.ok(alone == [None, len(nums)] and not errs, 'the page alone: views %r, legs %r (no views and its %d legs wanted) %s' % (alone[0], alone[1], len(nums), errs[:1])); pg.close()
