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
  - SR-24, D-367..D-386: a phone has no box, a card that names the leg.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C, legs

PAGE = 'greene-carolina-campaign'; AMERICANS = {'GC-MO', 'GC-GR'}; NUMS = [4, 4, 4, 5, 6, 5]; LENGTH = (96, 116)
C.MORE[PAGE] = {'names': ['Cowpens']}


def formats(rep):
    for v in C.entry(PAGE)['views']:
        want = {'pace_seconds': 74, 'run_on_seconds': 2, 'fade_out_seconds': 0.5, 'ease_seconds': 2}
        rep.ok({k: v.get(k) for k in want} == want, 'format: view %d has %s, not %s (D-401)' % (v['n'], {k: v.get(k) for k in want}, want))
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


def quick(br, rep):
    R, kb, gates, errs = C.recording(br, PAGE); rep.ok(not errs, '1440x900: page errors: %s' % errs[:2])
    legs.judge(R, rep, '1440x900', NUMS, LENGTH); who(R, rep, '1440x900')
    C.phone(br, PAGE, rep)


def full(br, rep, argv):
    for w, h in C.FULL_SIZES[1:]:
        W = '%dx%d' % (w, h); R, kb, gates, errs = C.recording(br, PAGE, w, h); legs.judge(R, rep, W, NUMS, LENGTH); who(R, rep, W); rep.ok(not errs, '%s: page errors: %s' % (W, errs[:2]))
    legs.walk(br, rep, PAGE, NUMS, 'cowpens', 'CGE25', 4, 'Pyle')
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
