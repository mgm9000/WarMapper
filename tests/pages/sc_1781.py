r"""The regression check of South Carolina 1781 (`greene-sc-1781`, a preview-only page), from the HIST 340 Greene chapter and alone (21 Dec 2026,
the check diet: what check_fix15b, check_fix16, check_fix20, check_fix22 and check_fix23 asked of this page, without their snapshots).

  python3 tests/pages/sc_1781.py                the quick tier: rows, routes, numbers and settings (no browser), the page played through at 1440x900, a phone
  python3 tests/pages/sc_1781.py --tier full    and two more sizes, the gates, presenter mode, Back, the pane, a tap, a phone, the page alone; and the walks of
                                                check_fix20 and check_fix15b (tests/pages/parts/)

Rules and decisions:
  - D-316..D-324 (Fix 16): eight views, one a leg, 3, 3, 5, 4, 6, 2, 2 and 6 numbered lines, sourced and tied; Gates III and IV; the legs' box rules
    (tests/pages/legs.py); Gate III after leg 4;
  - D-309..D-315 (Fix 15b) and SR-56: routes by period roads, low, inferred; what the sources say of the way (Camden 200-225 km by the head of Lynches
    Creek, the Broad above the Tyger, the Congaree not the Santee, the Wateree at Camden); Laurens's and Burdell's on the south bank;
  - D-349..D-362 (Fix 20): each of the 31 numbers tied to a mark near the place its line names, and drawn near it; no Coates; Greene "from Burdell's
    Tavern" while 8.4 is lit;
  - D-397..D-405 (Fix 23): pace_seconds 88, the box 2 s then 0.5 s, the camera 2 s; the page about 136 s;
  - D-387..D-396 (Fix 22): Gates III and IV fit the pane (full tier, chapter.py);
  - SR-24 and D-367..D-386 (Fix 21): a phone has no box, a card that names the leg, no source lines.
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C, legs

PAGE = 'greene-sc-1781'; NUMS = [3, 3, 5, 4, 6, 2, 2, 6]; LENGTH = (126, 146)


def text_rows(rep):
    """24 Dec 2026 (D-141, D-356, D-358, D-359, D-447..D-449): the words and the one date Morgan approved, as built"""
    e = C.entry(PAGE); lines = [x for v in e['views'] for x in v['lines']]; text = json.dumps(C.battle(PAGE), ensure_ascii=False)
    rep.ok('he has not read its texts' not in text and 'Morgan has not read its texts' not in text, 'D-141: the draft line is back on the page')
    rep.ok(e['views'][0]['lines'][1]['at'] == '1781-04-19', "D-356: line 1.2 lights on %s (1781-04-19 wanted)" % e['views'][0]['lines'][1]['at'])
    for want in ("they burn their stores and leave Monck's Corner by night.", '**Rawdon sails from Charleston**, 21 Aug: Stewart'):
        rep.ok(any(want in x['text'] for x in lines), 'D-358, D-359: no line reads %r' % want)
    gates = {g['id']: g for g in e['gates']}
    rep.ok(any(x['why'].startswith('Marion, Sumter and Lee took Fort Watson') for x in gates['GRG3']['scorecard']), 'D-448: Gate III does not name Marion, Sumter and Lee')
    rep.ok([p['basis'] for p in gates['GRG4']['plans'] if 'Phase V' in p['text']] == ['One account (S148 p. 76)'], "D-447: Gate IV's Phase V line has no basis")
    rc = [r for r in C.battle(PAGE)['reconstructions'] if r['id'] == 'sc-1775'][0]
    rep.ok("today's state lines" in rc['about'] and "today's state lines" in rc['credit'], "D-449: the colony lines' credit still gives every line to Mouzon")


def formats(rep):
    text_rows(rep)
    for v in C.entry(PAGE)['views']:
        want = {'pace_seconds': 88, 'run_on_seconds': 2, 'fade_out_seconds': 0.5, 'ease_seconds': 2}
        rep.ok({k: v.get(k) for k in want} == want, 'format: view %d has %s, not %s (D-401)' % (v['n'], {k: v.get(k) for k in want}, want))
    C.part(rep, 'sc_views')                   # Fix 16: eight views, their lines, sources and ties; Gates III and IV
    C.part(rep, 'sc_routes')                  # Fix 15b: the routes and what the sources say of the way (files only)
    C.part(rep, 'sc_numbers', '--format')     # Fix 20: the 31 numbers near their places; Coates; Burdell's


def bar(pg, rep):
    """the bar reads 1 2 3 4 Gate III 5 6 7 8 Gate IV, on one row"""
    st = pg.evaluate("[...document.querySelectorAll('#vwbar .vwsteps button')].map(q=>[q.getAttribute('data-vw')!=null?'v'+q.getAttribute('data-vw'):'g'+q.getAttribute('data-vg'),q.offsetTop])")
    rep.ok([x[0] for x in st] == ['v0', 'v1', 'v2', 'v3', 'gGRG3', 'v4', 'v5', 'v6', 'v7', 'v8'], "the bar's steps are %s" % [x[0] for x in st]); rep.ok(len({x[1] for x in st}) == 1, "the bar's steps take two rows")


def gates_walk(br, rep):
    """Fix 16: Gate III by itself after leg 4, waiting for Continue; Gate IV after leg 8; Back through Gate III; a tap on a clash; a phone's card at the gate"""
    pg, errs = C.open_stepped(br, PAGE, 1440, 900); bar(pg, rep); pg.evaluate("__wm.viewGo(3,'play')"); s = None
    for _ in range(800):
        C.tick(pg)
        if pg.evaluate('__wm.views().gateId'): break
    s = legs.state(pg, 9)
    if rep.ok(s['gateId'] == 'GRG3', 'Gate III never came after leg 4 (%s)' % s['gateId']):
        rep.ok('Break the posts' in s['box'], "the box did not give way to Gate III's (%r)" % s['box'][:60]); rep.ok(s['go'] and 'Favors Greene' in s['pane'], 'the pane does not show Gate III with Continue')
        rep.ok(s['i'] == 3 and s['marks'] == list(range(1, NUMS[3] + 1)), "Gate III does not keep leg 4's picture (leg %d, numbers %s)" % (s['i'] + 1, s['marks']))
        rep.ok(legs.state(pg, 29)['gateId'] == 'GRG3', 'Gate III did not wait for Continue'); pg.evaluate("document.querySelector('#panel #gatego').click()"); s = legs.state(pg, 45)
        rep.ok(s['i'] == 4 and not s['gate'] and s['phase'] == 'play', 'Continue on Gate III did not play leg 5 (leg %d, %s)' % (s['i'] + 1, s['phase']))
    pg.evaluate("__wm.viewGo(7,'complete')"); s = legs.state(pg, 63); rep.ok(legs.whole(s, 7, NUMS[7]), "the last leg's box did not stay (gate %s, box %.2f)" % (s['gateId'], s['op']))
    pg.evaluate("document.getElementById('vwnext').click()"); s = legs.state(pg, 19)
    rep.ok(s['gateId'] == 'GRG4' and 'High Hills to Eutaw' in s['box'], 'Next on leg 8 did not show Gate IV (%s)' % s['gateId']); rep.ok('Next in this chapter' in s['pane'] and 'Next page' in s['next'], 'Gate IV does not offer the next page (%r)' % s['next'])
    pg.evaluate("__wm.viewGo(4,'complete')"); C.tick(pg, 45); back = "document.getElementById('vwback').click()"
    pg.evaluate(back); s = legs.state(pg, 19); rep.ok(s['gateId'] == 'GRG3', 'Back from leg 5 did not show Gate III (%s, leg %d)' % (s['gateId'], s['i'] + 1))
    pg.evaluate(back); s = legs.state(pg, 45); rep.ok(legs.whole(s, 3, NUMS[3]), 'Back from Gate III is not leg 4 whole (gate %s, leg %d, %s, numbers %s)' % (s['gateId'], s['i'] + 1, s['phase'], s['marks']))
    pg.evaluate("__wm.viewGo(1,'complete')"); C.tick(pg, 45)
    r = pg.evaluate("(()=>{const h=__wm.views().hits.filter(x=>x.id==='C:GSC02')[0];if(!h)return null;const b=(document.querySelector('.wrap')||document.body).getBoundingClientRect();return [b.left+(h.r[0]+h.r[2])/2,b.top+(h.r[1]+h.r[3])/2]})()")
    if rep.ok(r, "no clash symbol for Hobkirk's Hill on leg 2"):
        pg.mouse.click(r[0], r[1]); s = legs.state(pg, 15); rep.ok('Saunders' in s['pane'] or 'gives way' in s['pane'], "a tap on Hobkirk's Hill did not show its detail")
    rep.ok(not errs, 'the gates: page errors: %s' % errs[:2]); pg.close()
    for other in ('greene-carolina-campaign', 'greene-lead-up-1780'):   # the other pages in views have no gate inside them
        pg, errs = C.open_stepped(br, other, 1440, 900); mg = pg.evaluate('(()=>{const v=__wm.views();return v?v.midGates:null})()'); rep.ok(mg == [], '%s from the chapter: gates inside it %r ([] wanted)' % (other, mg)); pg.close()
    pg, errs = C.open_stepped(br, PAGE, C.PHONE[0], C.PHONE[1]); pg.evaluate("__wm.viewGo(3,'complete')"); C.tick(pg, 45); pg.evaluate('__wm.viewNext()'); s = legs.state(pg, 19)
    rep.ok(s['gate'] and 'Gate III' in (s['card'] or ''), '390x844: the card does not name Gate III (%r)' % s['card']); pg.close()


def quick(br, rep):
    R, kb, gates, errs = C.recording(br, PAGE); rep.ok(not errs, '1440x900: page errors: %s' % errs[:2])
    legs.judge(R, rep, '1440x900', NUMS, LENGTH, after='Next')
    rep.ok('GRG3' in gates, '1440x900: Gate III never came (gates %s)' % gates)
    g3 = [i for i, r in enumerate(R) if r.get('gate') == 'GRG3']
    if g3: rep.ok(R[g3[0]].get('i') == 3, '1440x900: Gate III comes after leg %d, not leg 4' % ((R[g3[0]].get('i') or 0) + 1))
    C.phone(br, PAGE, rep)


def full(br, rep, argv):
    for w, h in C.FULL_SIZES[1:]:
        W = '%dx%d' % (w, h); R, kb, gates, errs = C.recording(br, PAGE, w, h); legs.judge(R, rep, W, NUMS, LENGTH, after='Next'); rep.ok('GRG3' in gates, '%s: Gate III never came (gates %s)' % (W, gates)); rep.ok(not errs, '%s: page errors: %s' % (W, errs[:2]))
    legs.walk(br, rep, PAGE, NUMS, 'guilford-courthouse', 'GSE31', 5, 'Shubrick', after='Next')
    gates_walk(br, rep)
    C.part(rep, 'sc_numbers')                 # Fix 20's walk: the numbers drawn near their places at three sizes
    C.part(rep, 'sc_routes', '--browser')


if __name__ == '__main__':
    sys.exit(C.run(sys.modules[__name__], sys.argv[1:]))
