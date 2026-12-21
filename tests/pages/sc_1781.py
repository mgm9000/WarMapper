r"""The regression check of South Carolina 1781 (`greene-sc-1781`, a preview-only page), from the HIST 340 Greene chapter and alone (21 Dec 2026,
the check diet: what check_fix15b, check_fix16, check_fix20, check_fix22 and check_fix23 asked of this page, without their snapshots).

  python3 tests/pages/sc_1781.py                the quick tier: rows, routes, numbers and settings (no browser), the page played through at 1440x900, a phone
  python3 tests/pages/sc_1781.py --tier full    and the walks of check_fix16, check_fix20 and check_fix15b (tests/pages/parts/)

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
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C, legs

PAGE = 'greene-sc-1781'; NUMS = [3, 3, 5, 4, 6, 2, 2, 6]; LENGTH = (126, 146)


def formats(rep):
    for v in C.entry(PAGE)['views']:
        want = {'pace_seconds': 88, 'run_on_seconds': 2, 'fade_out_seconds': 0.5, 'ease_seconds': 2}
        rep.ok({k: v.get(k) for k in want} == want, 'format: view %d has %s, not %s (D-401)' % (v['n'], {k: v.get(k) for k in want}, want))
    C.part(rep, 'sc_legs', '--format')        # Fix 16: eight views, their lines, sources and ties; Gates III and IV
    C.part(rep, 'sc_routes')                  # Fix 15b: the routes and what the sources say of the way (files only)
    C.part(rep, 'sc_numbers', '--format')     # Fix 20: the 31 numbers near their places; Coates; Burdell's


def quick(br, rep):
    R, kb, gates, errs = C.recording(br, PAGE); rep.ok(not errs, '1440x900: page errors: %s' % errs[:2])
    legs.judge(R, rep, '1440x900', NUMS, LENGTH)
    rep.ok('GRG3' in gates, '1440x900: Gate III never came (gates %s)' % gates)
    g3 = [i for i, r in enumerate(R) if r.get('gate') == 'GRG3']
    if g3: rep.ok(R[g3[0]].get('i') == 3, '1440x900: Gate III comes after leg %d, not leg 4' % ((R[g3[0]].get('i') or 0) + 1))
    C.phone(br, PAGE, rep)


def full(br, rep, argv):
    for w, h in C.FULL_SIZES[1:]:
        R, kb, gates, errs = C.recording(br, PAGE, w, h); legs.judge(R, rep, '%dx%d' % (w, h), NUMS, LENGTH)
    C.part(rep, 'sc_legs')                    # Fix 16's walk: three sizes, the gates, Back, the pane, a tap, presenter mode, a phone, the page alone
    C.part(rep, 'sc_numbers')                 # Fix 20's walk: the numbers drawn near their places at three sizes
    C.part(rep, 'sc_routes', '--browser')


if __name__ == '__main__':
    sys.exit(C.run(sys.modules[__name__], sys.argv[1:]))
