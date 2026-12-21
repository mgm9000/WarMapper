"""What the two pages of the chapter in legs share (the campaign and South Carolina 1781): one numbered box a leg (Fix 11, Fix 16), played
through from the chapter on the page's own clock (common.play), and judged frame by frame.

  - SR-65: inside a leg the clock never stands still over 0.3 s while a force is on the move;
  - D-266..D-274 (Fix 11) and D-316..D-324 (Fix 16): nothing drawn while the camera eases to a leg; every number of a leg comes on once, in
    order, its line lit; the box covers no force, number or clash at any frame;
  - D-397..D-405 (Fix 23): after a leg's last number the box stays 2 s and fades over 0.5 s; the next leg follows with no click; the last leg
    keeps its box; the clock never runs while the camera moves; the page's length.
"""
import common as C


def judge(R, rep, W, nums, length, mid_gate=None):
    C.covered(R, rep, W, skip=lambda r: r.get('gate') is not None)
    C.eased_drawn(R, rep, W)
    C.halts(R, rep, W)
    rc = C.clock_while_camera(R); rep.ok(not rc, '%s: the clock runs while the camera moves (%d frames)' % (W, rc))
    L = C.legs(R)
    rep.ok(sorted(L) == list(range(len(nums))), '%s: legs seen %s (1 to %d wanted)' % (W, [k + 1 for k in sorted(L)], len(nums)))
    first, pairs = C.numbers(R, False)
    for i, n in enumerate(nums):
        got = sorted(j for (v, j) in first if v == i)
        rep.ok(got == list(range(n)), '%s leg %d: numbers %s came on (1 to %d wanted)' % (W, i + 1, [j + 1 for j in got], n))
        order = sorted(got, key=lambda j: (round(first[(i, j)], 2), j)); rep.ok(order == got, '%s leg %d: the numbers came on out of order: %s' % (W, i + 1, [j + 1 for j in order]))
        lit = {j for r in L.get(i, []) for j, s in enumerate(r.get('ln') or []) if s == 'cur'}
        rep.ok(len(lit) >= n - sum(1 for a, c, g in pairs if a[0] == i and g < 0.05), '%s leg %d: %d of %d lines lit' % (W, i + 1, len(lit), n))
    C.box_after_last(R, rep, W)
    last = R[-1]; rep.ok((last.get('op') or 0) >= 0.99 and last.get('i') == len(nums) - 1, '%s: the last leg does not keep its box (leg %s, %s)' % (W, (last.get('i') or 0) + 1, last.get('op')))
    sec = C.seconds(R); rep.ok(length[0] <= sec <= length[1], '%s: the page takes %.0f s (%d to %d wanted)' % (W, sec, length[0], length[1]))
    under = [(a, c, g) for a, c, g in pairs if g < 2 - 1e-6]
    rep.note('%s: page %.0f s; numbers %d; pairs under 2 s: %s' % (W, sec, len(first), ', '.join('%d.%d-%d %.1f' % (a[0] + 1, a[1] + 1, c[1] + 1, g) for a, c, g in under) or 'none'))
    return first, pairs
