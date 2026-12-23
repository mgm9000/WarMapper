"""How the camera check judges a recording (23 Dec 2026; SR-58). No browser: made-up recordings are given to tests/orientation/pulse_check.py's judge.

  python3 tests/data/check_camera_judge.py

  - a camera that slides north at one scale has not changed its scale, though its zoom number has; a small change that no slide explains, with or
    without a slide, still fails, and so does a zoom out and in again on the way;
  - on a page with a camera plan a force that stands faded may be off the screen, one that moves or stands on its current row may not; on a page without
    a plan every drawn force counts;
  - a page not played to its end fails;
  - a shader refused with no reason is the machine's graphics giving out (the page is played once more); one refused with its reason, or any other error
    beside it, is the page's.
"""
import argparse, contextlib, io, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, 'tests', 'orientation'))
import pulse_check as P

A = argparse.Namespace(gap=12, move=0.05, small=0.15, on_screen=0.9, lenient=False, who=False)
UP = 6.0 + math.log2(math.cos(math.radians(43.1)) / math.cos(math.radians(39.4)))   # the zoom number that keeps zoom 6.0's scale 3.7 degrees farther north


def rest(z, lat, n=70): return [(z, lat)] * n
def slide(z0, la0, z1, la1, n=25): return [(z0 + (z1 - z0) * k / n, la0 + (la1 - la0) * k / n) for k in range(1, n + 1)]


def rec(path, plan=0, off=(), ended=True):
    """a recording: ten forces drawn all the time; `off`: how many of each kind are off the screen"""
    kinds = ['after'] * 5 + ['moving'] * 5; gone = [('F%d' % i, k) for k, n in off for i in [j for j, q in enumerate(kinds) if q == k][:n]]
    rows = [[i * 200, z, 5.0, la, 't%d' % i, 1, 10, 10 - len(gone), '100 km', [[a, b, 99] for a, b in gone], [['F%d' % j, q] for j, q in enumerate(kinds)]] for i, (z, la) in enumerate(path)]
    return {'opening': {'zoom': 6.0, 'bar': '100 km'}, 'rows': rows, 'calm': False, 'plan': plan, 'ended': ended}


CASES = [   # what, the recording, the words its failures must hold (none: it passes)
    ('a slide north at one scale', rec(rest(6, 39.4) + slide(6, 39.4, UP, 43.1) + rest(UP, 43.1), 3), []),
    ('the zoom catching up after the slide', rec(rest(6, 39.4) + slide(6, 39.4, 6, 43.1) + slide(6, 43.1, UP, 43.1) + rest(UP, 43.1), 3), []),
    ('a small jump closer', rec(rest(6, 40) + slide(6, 40, 6.1, 40, 4) + rest(6.1, 40), 3), ['a small change of scale']),
    ('a small jump closer on a slide', rec(rest(6, 40) + slide(6, 40, 6.12, 41.05, 4) + rest(6.12, 41.05), 3), ['a small change of scale']),
    ('out and in again on a slide', rec(rest(6, 39.4) + slide(6, 39.4, 5.34, 41) + slide(5.34, 41, UP, 43.1) + rest(UP, 43.1), 3), ['a pulse']),
    ('one change of scale', rec(rest(6, 40) + slide(6, 40, 7, 40) + rest(7, 40), 3), []),
    ('a plan: three standing faded are off', rec(rest(6, 40), 3, [('after', 3)]), []),
    ('a plan: one on the move is off', rec(rest(6, 40), 3, [('moving', 1)]), ['only 80% of the units that are moving']),
    ('no plan: three standing faded are off', rec(rest(6, 40), 0, [('after', 3)]), ['only 70% of the drawn units']),
    ('not played to its end', rec(rest(6, 40), 3, ended=False), ['not played to its end']),
]


NONE = 'page error Could not compile fragment shader: '
ERRORS = [([NONE, NONE], True), (['Could not compile vertex shader: null'], True), ([NONE + "ERROR: 0:12: 'x' : undeclared identifier"], False), ([NONE, "page error TypeError: x is null"], False), ([], False)]


def main():
    bad = ['graphics_lost(%s) is %s' % (e, not want) for e, want in ERRORS if P.graphics_lost(e) != want]
    for name, data, want in CASES:
        with contextlib.redirect_stdout(io.StringIO()): got, notes, row = P.judge('pw2-africa', data, A)
        if bool(got) != bool(want) or any(not any(w in g for g in got) for w in want): bad.append('%s: %s, not %s' % (name, got or 'passes', want or 'a pass'))
    for b in bad: print('  FAIL ' + b)
    print('the camera check: %s' % ('%d made-up recordings judged right' % len(CASES) if not bad else '%d failure(s)' % len(bad)))
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
