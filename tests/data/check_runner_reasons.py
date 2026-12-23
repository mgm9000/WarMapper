"""A failed check keeps its reason (22 Dec 2026, code review section 4 item 4). No browser. Sample output in each style the checks print is
fed to the runner that runs a page's part (tests/pages/common.py, part) and to reasons(), which run_quick.py and run_full.py use; every reason
must come through.

  python3 tests/data/check_runner_reasons.py
"""
import os, subprocess, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'pages'))
import common as C

WHY = ['1440x900: Back lands on the wrong page', 'phone: the Next button is missing']
STYLES = {   # name: what a failing script prints
    'a heading FAIL, one a line (all_options.py)': ['looked at 3 pages', 'FAIL'] + WHY,
    'a heading FAILED:, indented (chapter_walk.py)': ['a note: an Error the walk allows', '', 'FAILED:'] + ['  ' + w for w in WHY],
    'FAIL on each line (Report.show)': ['    a note'] + ['  FAIL ' + w for w in WHY] + ['chapter (full): 2 failure(s)'],
    'FAIL: on each line': ['FAIL: ' + w for w in WHY] + ['check: 2 failure(s)'] + ['a note'] * 8,
    'under "N problem(s)" (export_battles.py --check)': ['chapter x: 2 problem(s)'] + ['  ' + w for w in WHY] + ['names index: all checked rules kept'] * 8,
    'a page error marked FAIL (the Punic checks)': ['  FAIL page error ' + w for w in WHY] + ['  play time %d s' % i for i in range(9)],
    'a traceback': ['Traceback (most recent call last):', '  File "x.py", line 1', 'AssertionError: ' + WHY[0], 'KeyError: ' + WHY[1]],
}


def through_part(lines):
    """common.part() run for real, the script replaced by its printed lines and exit 1: what the report keeps of them."""
    real = C.subprocess.run
    C.subprocess.run = lambda *a, **k: subprocess.CompletedProcess(a, 1, '\n'.join(lines) + '\n', '')
    try:
        rep = C.Report('sample'); C.part(rep, 'sample'); return rep.fails[0]
    finally: C.subprocess.run = real


def main():
    bad = []
    for name, lines in STYLES.items():
        for runner, got in (('part()', through_part(lines)), ('reasons()', ' | '.join(C.reasons([l for l in lines if l.strip()])))):
            lost = [w for w in WHY if w not in got]
            if lost: bad.append('%s, %s: lost %s' % (runner, name, lost))
    many = through_part(['FAILED:'] + ['  reason %d' % i for i in range(20)])
    if 'reason 7' not in many or 'and 12 more' not in many: bad.append('a long list does not say how many reasons are left out: %r' % many[-60:])
    walk = through_part(['FAILED:', '  ' + WHY[0]] + ['127.0.0.1 - - [22/Dec/2026 15:58:06] "GET /a.webp HTTP/1.1" 200 -'] * 30)
    if 'GET' in walk or 'more' in walk: bad.append('web server lines are counted as reasons: %r' % walk[-120:])
    for b in bad: print('  FAIL ' + b)
    print('the runners keep each reason: %s' % ('all kept, %d styles' % len(STYLES) if not bad else '%d failure(s)' % len(bad)))
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
