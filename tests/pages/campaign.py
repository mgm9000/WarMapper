r"""The regression check of Greene's campaign in the Carolinas (`greene-carolina-campaign`), from the HIST 340 Greene chapter and alone
(21 Dec 2026, the check diet: what check_fix11, check_fix15, check_fix18 and check_fix23 asked of this page, without their snapshots).

  python3 tests/pages/campaign.py                the quick tier: the rows, routes and settings (no browser), the page played through at 1440x900, a phone
  python3 tests/pages/campaign.py --tier full    and the walks of check_fix11 and check_fix18 at their sizes (tests/pages/parts/)

Rules and decisions:
  - D-265..D-274 (Fix 11): six views, one a leg, 4, 4, 4, 5, 6 and 5 numbered lines, each sourced and tied to a mark; the standard page has no views;
    the exporter refuses bad values; the legs' box rules (tests/pages/legs.py);
  - D-283..D-290 (Fix 15) and SR-56: every move follows a road or has a recorded reason; routes low, kind land, with a method and a basis; crossings as
    waypoints; no main river crossed but at a road; no march over 40 km a day but the one recorded;
  - D-325..D-332 (Fix 18): from the chapter Morgan (corps) until Greene takes command on 30 Jan, then Greene (army), never both, never neither; no
    note calls a road "straight";
  - D-397..D-405 (Fix 23): pace_seconds 74, the box 2 s then a 0.5 s fade, the camera's move 2 s; the page about 106 s at every size;
  - SR-24, D-367..D-386: a phone has no box, a card that names the leg.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C, legs

PAGE = 'greene-carolina-campaign'; NUMS = [4, 4, 4, 5, 6, 5]; LENGTH = (96, 116)


def formats(rep):
    for v in C.entry(PAGE)['views']:
        want = {'pace_seconds': 74, 'run_on_seconds': 2, 'fade_out_seconds': 0.5, 'ease_seconds': 2}
        rep.ok({k: v.get(k) for k in want} == want, 'format: view %d has %s, not %s (D-401)' % (v['n'], {k: v.get(k) for k in want}, want))
    C.part(rep, 'campaign_legs', '--format')          # Fix 11: six views, their lines, sources and ties; the exporter's refusals
    C.part(rep, 'campaign_routes')                    # Fix 15: the routes follow roads (files only)
    C.part(rep, 'campaign_commanders')                # Fix 18: Morgan, then Greene; Cornwallis by the Nation Ford road; no "straight" (files only)


def quick(br, rep):
    R, kb, gates, errs = C.recording(br, PAGE); rep.ok(not errs, '1440x900: page errors: %s' % errs[:2])
    legs.judge(R, rep, '1440x900', NUMS, LENGTH)
    C.phone(br, PAGE, rep)


def full(br, rep, argv):
    for w, h in C.FULL_SIZES[1:]:
        R, kb, gates, errs = C.recording(br, PAGE, w, h); legs.judge(R, rep, '%dx%d' % (w, h), NUMS, LENGTH)
    C.part(rep, 'campaign_legs')                      # Fix 11's walk: three sizes, Back, the pane's events, presenter mode, a phone, the page alone
    C.part(rep, 'campaign_routes', '--browser')
    C.part(rep, 'campaign_commanders', '--browser')


if __name__ == '__main__':
    sys.exit(C.run(sys.modules[__name__], sys.argv[1:]))
