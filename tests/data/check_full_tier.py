"""The full tier leaves nothing out, and only the faults on record pass as "known" (23 Dec 2026). No browser.

  python3 tests/data/check_full_tier.py

  - every group of tests/run_full.py has its machine in .github/workflows/full-checks.yml, and no other;
  - the shares of the two long runs (tests/orientation/shares.py) hold every page once;
  - every check file a group starts is there, and no page check starts a retired one;
  - tests/run_full.py known(): the failures on record are known; the same step with any other failure beside them, or a worse one, still fails.
"""
import os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path[:0] = [os.path.join(ROOT, 'tests'), os.path.join(ROOT, 'tests', 'orientation')]
import run_full as F
from shares import shares

NC = 'FAIL 1280x720 View 3: lines through colony names (points of a line inside each): name NORTH CAROLINA x NC75-BND-VA 3'
DE = 'FAIL 1280x720 View 1: lines through colony names (points of a line inside each): name DE x SB76-BND-26 1'
LU = 'pages/lead_up.py --tier full'
borders = lambda *w: '  FAIL part lead_up_borders: failed (512 s): ' + ' | '.join(w)
CASES = [   # step, its lines, known?
    (LU, [borders(NC), 'lead_up (full): 1 failure(s)'], True),
    (LU, [borders(NC, NC.replace('VA 3', 'VA 1'))], True),
    (LU, [borders(DE)], False),                                                                       # "DE" is fixed (D-431): a line through it fails again
    (LU, [borders(NC, DE)], False),
    (LU, [borders(NC.replace('NORTH CAROLINA', 'VIRGINIA'))], False),                                 # another name
    (LU, [borders(NC + ', name MD x SB76-BND-26 1')], False),                                         # another name in the same line
    (LU, [borders(NC.replace('VA 3', 'VA 9'))], False),                                               # farther into the label
    (LU, [borders(NC.replace('NC75-BND-VA', 'SB76-BND-11'))], False),                                 # another line
    (LU, [borders(NC.replace('View 3', 'View 2'))], False),                                           # another view
    (LU, [borders(NC, 'and 3 more')], False),                                                         # a failure not shown
    (LU, [borders(NC), '  FAIL 1440x900 View 2: numbers [2.4] s apart (2 wanted, D-223)'], False),   # another rule
    (LU, [borders(NC), 'Traceback (most recent call last):'], False),
    (LU, ['  FAIL part lead_up_borders_1780: failed (707 s): FAIL 1366x768 View 1: colony lines through colony names: DE|al x SB76-BND-26 (9)'], False),
    ('pages/chapter.py --tier full', [borders(NC)], False),                                          # another step
    ('pulse_check.py 3/5', ['  FAIL trenton: only 77% of the drawn units are on the screen', '  FAIL ypres: only 85% of the drawn units are on the screen'], True),
    ('pulse_check.py 3/5', ['  FAIL trenton: only 61% of the drawn units are on the screen'], False),                              # worse than on record
    ('pulse_check.py 3/5', ['  FAIL pw2-hannibal-march: only 90% of the units that are moving or in place on their current row are on the screen'], True),    # GitHub measures 89 or 90 (26 Dec 2026, D-525)
    ('pulse_check.py 3/5', ['  FAIL pw2-hannibal-march: only 87% of the units that are moving or in place on their current row are on the screen'], True),
    ('pulse_check.py 3/5', ['  FAIL pw2-hannibal-march: only 86% of the units that are moving or in place on their current row are on the screen'], False),   # worse than on record
    ('pulse_check.py 1/5', ['  FAIL pw2-the-long-war: only 90% of the units that are moving or in place on their current row are on the screen'], True),       # the same rounding (D-526)
    ('pulse_check.py 1/5', ['  FAIL pw2-the-long-war: only 85% of the units that are moving or in place on their current row are on the screen'], False),      # worse than on record
    ('pulse_check.py 3/5', ['  FAIL pw2-africa: only 90% of the units that are moving or in place on their current row are on the screen'], False),           # another page
    ('pulse_check.py 1/5', ['  FAIL cowpens: only 85% of the drawn units are on the screen'], False),                             # another page
    ('pulse_check.py 1/5', ['  FAIL pw2-the-long-war: a small change of scale at 375 s: +0.13 of a zoom level (-0213-01-01)'], True),
    ('pulse_check.py 1/5', ['  FAIL pw2-the-long-war: a small change of scale at 500 s: +0.13 of a zoom level (-0212-04-01)'], False),   # at another moment
    ('pulse_check.py 1/5', ['  FAIL pw2-the-long-war: a small change of scale at 222 s: +0.08 of a zoom level (-0213-01-01)', '  FAIL pw2-the-long-war: a small change of scale at 762 s: +0.10 of a zoom level (-0210-06-30)'], True),   # what GitHub's machines measure on some days (25 Dec 2026)
    ('pulse_check.py 2/5', ['  FAIL pw2-spain-and-italy: a small change of scale at 10 s: +0.09 of a zoom level (-0209-04-01)'], True),
    ('pulse_check.py 1/5', ['  FAIL pw2-the-long-war: a small change of scale at 248 s: +0.15 of a zoom level (-0213-01-01)'], False),   # bigger than on record
    ('pulse_check.py 2/5', ['  FAIL pw2-spain-and-italy: a small change of scale at 10 s: +0.15 of a zoom level (-0209-04-01)'], False),
    ('pulse_check.py 1/5', ['  FAIL pw2-the-long-war: a small change of scale at 500 s: +0.09 of a zoom level (-0212-04-01)'], False),   # at another moment
    ('pulse_check.py 1/5', ['  FAIL pw2-africa: a small change of scale at 60 s: +0.09 of a zoom level (-0204-01-01)'], False),   # another page
    ('pulse_check.py 1/5', ['  FAIL trenton: only 77% of the drawn units are on the screen', '  FAIL trenton: a pulse: closer at 48 s (+0.40), then wider at 52 s (-0.40), 4 s apart (1776-12-26T07:00)'], False),
    ('check_punic_siege.py', ['  FAIL carthage-siege phone, phase 8: only 0 side(s) drawn (SR-10)'], False),   # the siege on a phone is fixed (D-423 (c), 24 Dec 2026): it fails again
    ('check_data.py', ['  FAIL 174 of 175 CSV files come back identical from the generated workbooks: Revolutionary War/Labels'], False),   # fixed (D-423 a): fails again
]


def main():
    bad = []
    yml = open(os.path.join(ROOT, '.github', 'workflows', 'full-checks.yml'), encoding='utf-8').read()
    machines = re.split(r',\s*', re.search(r'(?s)\n        group: \[(.*?)\]', yml).group(1).strip())
    if sorted(machines) != sorted(F.GROUPS): bad.append('the workflow runs %s; run_full.py has %s' % (sorted(set(machines) - set(F.GROUPS)) or 'no group more', 'also %s' % sorted(set(F.GROUPS) - set(machines)) if set(F.GROUPS) - set(machines) else 'no group more'))
    pages = sorted(d for d in os.listdir(os.path.join(ROOT, 'playbacks')) if os.path.exists(os.path.join(ROOT, 'playbacks', d, 'battle.json')))
    for kind, n in (('lifecycle', F.LIFECYCLE), ('camera', F.CAMERA)):
        got = sorted(p for s in shares(pages, n, kind) for p in s)
        if got != pages: bad.append('%s: the %d shares hold %d pages, not each of the %d once' % (kind, n, len(got), len(pages)))
    for g, steps in F.GROUPS.items():
        for name, cmd in steps:
            for f in re.findall(r'(?:tests|tools)/\S+\.py', ' '.join(cmd)):
                if not os.path.exists(os.path.join(ROOT, f)): bad.append('%s, %s: %s is not there' % (g, name, f))
    P = os.path.join(ROOT, 'tests', 'pages')
    for f in sorted(os.listdir(P)):
        if f.endswith('.py'):
            for m in re.findall(r"C\.part\(rep, '(\w+)'", open(os.path.join(P, f), encoding='utf-8').read()):
                if not os.path.exists(os.path.join(P, 'parts', m + '.py')): bad.append('tests/pages/%s runs %s, which is not in tests/pages/parts/' % (f, m))
    for i, (name, lines, want) in enumerate(CASES):
        if bool(F.known(name, lines)) != want: bad.append('known(): case %d (%s) is %s: %s' % (i + 1, name, 'not known' if want else 'taken as known', lines[0][:160]))
    for b in bad: print('  FAIL ' + b)
    print('the full tier: %s' % ('%d groups, each with its machine; every page in one share; %d cases of known failures judged right' % (len(F.GROUPS), len(CASES)) if not bad else '%d failure(s)' % len(bad)))
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
