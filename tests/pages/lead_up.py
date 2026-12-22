r"""The regression check of the lead-up, "Greene takes command, 1780" (`greene-lead-up-1780`, a preview-only page in four views), from the HIST
340 Greene chapter (21 Dec 2026, the check diet: what check_fix4 to check_fix9, check_fix12 and check_fix18 asked of this page, without their
snapshots).

  python3 tests/pages/lead_up.py                the quick tier: the views' settings and the exporter's refusals (no browser), the four views played
                                                through at 1440x900, a phone
  python3 tests/pages/lead_up.py --tier full    and the walks of the lead-up fixes at their sizes (tests/pages/parts/lead_up_*.py)

Rules and decisions (Lead-up Fixes 1 to 9 and Chapter Fix 12, D-180..D-259, D-275..D-282):
  - D-222..D-229 (Lead-up Fix 5): View 2's numbers 1 to 4 and 6 come on 2 s apart, the eighteen raids with number 5; View 4's 1 to 6, 2 s apart;
    nothing drawn while the camera eases (Next and Back); the camera stands still through the beats;
  - D-230..D-234 (Fix 6): View 3 about 39 s, the slow move after it; D-235..D-250 (Fix 7, 7b): Greene's ride steady, no halt, an arrow ahead;
    Cornwallis to Winnsboro on number 6's beat;
  - D-243..D-255 (Fix 8, 8b, SR-37): the colony lines of 1780, dashed and dotted, in one style, clear of the colony names;
  - D-256..D-259 (Fix 9): SOUTH CAROLINA inside its borders and under the symbols; Cornwallis's label clear of the events;
  - D-275..D-282 (Fix 12, 12b): Greene an army (XXXX, the cross and HQ) on View 4; Gate 0 off; View 4's first line plain; D-325..D-332 (Fix 18):
    the supply line number 6 at two places;
  - SR-66: the box covers no force, flag, number or clash at any frame; the page from the chapter about 89 s (D-403);
  - SR-24 and D-367..D-386 (Fix 21): a phone has no box over the map, a card, no source lines.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C

PAGE = 'greene-lead-up-1780'; LENGTH = (80, 98)


def formats(rep):
    C.part(rep, 'lead_up_beats', '--format')       # Fix 5: the exporter refuses bad beats, fades and fits; no other page carries them
    C.part(rep, 'lead_up_moves', '--format')       # Fix 7: move_routes, grow_seconds, ahead_seconds, name_leader
    C.part(rep, 'lead_up_borders', '--format')     # Fix 8: borders and lines_from
    C.part(rep, 'lead_up_borders_1780', '--format')  # Fix 8b: border_rules
    C.part(rep, 'lead_up_view4', '--format')       # Fix 12: Greene's own track on View 4, Gate 0 off, the gate rows kept
    C.part(rep, 'lead_up_view3', '--format')       # Fix 6: View 2's line 5 is Morgan's words and true; View 3's seconds and end_fit
    rep.ok(not C.battle(PAGE).get('gates'), 'format: the lead-up has a gate of its own')


def judge(R, rep, W):
    C.covered(R, rep, W, skip=lambda r: r.get('gate') is not None)
    C.eased_drawn(R, rep, W)
    rc = C.clock_while_camera(R); rep.ok(not rc, '%s: the clock runs while the camera moves (%d frames)' % (W, rc))
    first, pairs = C.numbers(R, False)
    by = {}
    for (v, j), s in sorted(first.items(), key=lambda q: q[1]): by.setdefault(v, []).append(s)
    for v, want in ((1, [2, 2, 2, 4]), (3, [2, 2, 2, 2, 2])):
        g = [round(b - a, 2) for a, b in zip(by.get(v, []), by.get(v, [])[1:])]
        rep.ok(len(g) == len(want) and all(abs(x - y) <= 0.35 for x, y in zip(g, want)), '%s View %d: numbers %s s apart (%s wanted, D-223)' % (W, v + 1, g, want))
    L = C.legs(R)
    for v in (1, 3):   # the camera stands still through the beats (View 2 until its slow move, View 4 throughout)
        play = [r for r in L.get(v, []) if r.get('ph') == 'play']
        if play:
            c0 = play[0]['c']; moved = [r for r in play if abs(r['c'][0] - c0[0]) + abs(r['c'][1] - c0[1]) + abs(r['c'][2] - c0[2]) > 1e-3]
            rep.ok(not moved, '%s View %d: the camera moved during the beats' % (W, v + 1))
    ride = [r for r in L.get(2, []) if r.get('ph') == 'play']; rs = len(ride) * C.STEP / 1000
    rep.ok(34 <= rs <= 44, '%s View 3: Greene\'s ride takes %.0f s (about 39 wanted, D-231)' % (W, rs))
    still = 0; worst = 0
    for a, c in zip(ride, ride[1:]):
        A = {u[0]: u for u in a['u']}; g = [u for u in c['u'] if u[0].startswith('GL-GR') and u[0] in A]
        still = still + 1 if g and all(abs(u[1] - A[u[0]][1]) + abs(u[2] - A[u[0]][2]) < 0.05 for u in g) else 0; worst = max(worst, still)
    rep.ok(worst * C.STEP / 1000 <= 0.3 + 1e-9, '%s View 3: Greene stands still %.1f s during his ride (no halt, D-236)' % (W, worst * C.STEP / 1000))
    # grow_seconds (Lead-up Fix 7, D-237): in View 3 a number grows and shrinks over 2 x 1.33 s, so it stands above 1.02 of its size for about 2.47 s
    grown = {}
    for i, r in enumerate(L.get(2, [])):
        for k, sc in zip(r.get('mk') or [], r.get('ms') or []):
            if sc > 1.02: grown.setdefault(k, []).append(i)
    for k, fr in sorted(grown.items()):
        dur = (fr[-1] - fr[0] + 1) * C.STEP / 1000
        rep.ok(2.1 <= dur <= 2.75, '%s View 3: number %s stands enlarged for %.2f s (about 2.47 wanted, D-237)' % (W, k, dur))
    rep.ok(len(grown) >= 6, '%s View 3: only %d numbers grew as they came on' % (W, len(grown)))
    sec = C.seconds(R); rep.ok(LENGTH[0] <= sec <= LENGTH[1], '%s: the page takes %.0f s (%d to %d wanted)' % (W, sec, LENGTH[0], LENGTH[1]))
    rep.note('%s: page %.0f s; View 2 and 4 beats %s; ride %.0f s' % (W, sec, {v + 1: [round(b - a, 2) for a, b in zip(by.get(v, []), by.get(v, [])[1:])] for v in (1, 3)}, rs))


def quick(br, rep):
    R, kb, gates, errs = C.recording(br, PAGE); rep.ok(not errs, '1440x900: page errors: %s' % errs[:2])
    judge(R, rep, '1440x900')
    C.phone(br, PAGE, rep)


def full(br, rep, argv):
    for w, h in C.FULL_SIZES[1:]:
        R, kb, gates, errs = C.recording(br, PAGE, w, h); judge(R, rep, '%dx%d' % (w, h))
    for name in ('lead_up_clock_names', 'lead_up_beats', 'lead_up_view3', 'lead_up_moves', 'lead_up_borders', 'lead_up_borders_1780', 'lead_up_sc_name', 'lead_up_view4'):
        C.part(rep, name)


if __name__ == '__main__':
    sys.exit(C.run(sys.modules[__name__], sys.argv[1:]))
