"""The full tier leaves nothing out, and only the faults on record pass as "known" (23 Dec 2026; by pieces since 28 Dec 2026). No browser.

  python3 tests/data/check_full_tier.py

  - every page is in the pieces that every page needs (tests/pieces.py): opened as anyone opens it, played through, its frames against main's; every Punic page has its forces watched as it
    is played, is opened by its chapter's check, and is in both reports; every battle drawn with lines has its frames' sides looked at;
  - every check table is read by a piece, or by all the pieces its check is cut into, and no piece asks for one it has not;
  - every check file a piece starts is there, no page check starts a retired one, and every check file in tests/ is started by some piece or named here with its reason;
  - dealt out to machines, each piece is on one machine and one only; a full run needs no more than 18, none for more than 45 minutes by the times on record (half an hour is the aim);
  - the workflow asks tests/which_checks.py what to run and gives each machine its share, and at night runs everything on main;
  - tests/run_full.py known(): the failures on record are known; the same step with any other failure beside them, or a worse one, still fails;
  - machine(): only a check whose every failure is the machine's graphics giving out is run once more.
"""
import json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path[:0] = [os.path.join(ROOT, 'tests'), os.path.join(ROOT, 'tests', 'orientation'), os.path.join(ROOT, 'tests', 'pages'), os.path.join(ROOT, 'tests', 'preview'), os.path.join(ROOT, 'tools')]
import pieces as PC
import run_full as F
import which_checks as W
sys.path.append(os.path.join(ROOT, 'tests', 'data'))
import check_page_lists as LISTS

NC = 'FAIL 1280x720 View 3: lines through colony names (points of a line inside each): name NORTH CAROLINA x NC75-BND-VA 3'
DE = 'FAIL 1280x720 View 1: lines through colony names (points of a line inside each): name DE x SB76-BND-26 1'
LU = 'pages/check_table.py: greene-lead-up-1780: lead_up_borders'
borders = lambda *w: '  FAIL part lead_up_borders: failed (512 s): ' + ' | '.join(w)
HM = 'play_pages.py: pw2-hannibal-march'
def pulse(s, c, t, w, gap, day): return '  FAIL pw2-hannibal-march: a pulse: closer at %d s (%+.2f), then wider at %d s (%+.2f), %d s apart (-0234-%s)' % (s, c, t, -w, gap, day)
def small(s, c, day): return '  FAIL pw2-hannibal-march: a small change of scale at %d s: %+.2f of a zoom level (%s)' % (s, c, day)
CASES = [   # step, its lines, known?
    (LU, [borders(NC), 'table of greene-lead-up-1780: lead_up_borders: 1 failure(s)'], True),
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
    ('pages/check_table.py: greene-southern-campaign: walk', [borders(NC)], False),                             # another step
    ('play_pages.py: trenton', ['  FAIL trenton: only 77% of the drawn units are on the screen'], True),
    ('play_pages.py: ypres', ['  FAIL ypres: only 85% of the drawn units are on the screen'], False),   # D-435 fixed on 31 Dec 2026: if the fault comes back, the run fails
    ('play_pages.py: trenton', ['  FAIL trenton: only 61% of the drawn units are on the screen'], False),                              # worse than on record
    ('play_pages.py: pw2-hannibal-march', ['  FAIL pw2-hannibal-march: only 90% of the units that are moving or in place on their current row are on the screen'], True),    # GitHub measures 89 or 90 (26 Dec 2026, D-525)
    ('play_pages.py: pw2-hannibal-march', ['  FAIL pw2-hannibal-march: only 87% of the units that are moving or in place on their current row are on the screen'], True),
    ('play_pages.py: pw2-hannibal-march', ['  FAIL pw2-hannibal-march: only 86% of the units that are moving or in place on their current row are on the screen'], False),   # worse than on record
    (HM, [pulse(41, .07, 43, .49, 2, '10-14'), small(41, .07, '-0236-11-01')], True),                # D-577, as GitHub measured it, 24 to 28 Dec 2026
    (HM, [pulse(41, .11, 43, .53, 2, '10-14'), small(41, .11, '-0236-11-01')], True),
    (HM, [pulse(39, .06, 45, .44, 6, '07-12')], True),
    (HM, [pulse(42, .06, 42, .45, 0, '03-29'), small(42, .06, '-0235-04-02')], True),
    (HM, [pulse(40, .05, 43, .44, 3, '10-14'), '  FAIL pw2-hannibal-march: only 89% of the units that are moving or in place on their current row are on the screen'], True),
    (HM, [pulse(41, .16, 43, .53, 2, '10-14')], False),                                               # bigger than on record
    (HM, [pulse(41, .07, 43, .90, 2, '10-14')], False),                                               # the widening is another one
    (HM, [pulse(141, .07, 143, .49, 2, '10-14')], False),                                             # at another moment
    (HM, [pulse(41, .07, 43, .49, 2, '10-14').replace('-0234-', '-0217-')], False),
    (HM, [small(41, -.07, '-0236-11-01')], False),                                                    # the other way
    (HM, [small(326, -.07, '-0217-07-15')], False),                                                   # another small change, seen before 23 Dec 2026
    (HM, [pulse(41, .07, 43, .49, 2, '10-14'), '  FAIL pw2-hannibal-march: PW-X vanished at -0217-01-01 with no box (its end state: stays)'], False),   # another rule beside it
    ('play_pages.py: pw2-the-long-war', [pulse(41, .07, 43, .49, 2, '10-14').replace('pw2-hannibal-march', 'pw2-the-long-war')], False),             # another page
    ('play_pages.py: pw2-the-long-war', ['  FAIL pw2-the-long-war: only 90% of the units that are moving or in place on their current row are on the screen'], True),       # the same rounding (D-526)
    ('play_pages.py: pw2-the-long-war', ['  FAIL pw2-the-long-war: only 85% of the units that are moving or in place on their current row are on the screen'], False),      # worse than on record
    ('play_pages.py: pw2-africa', ['  FAIL pw2-africa: only 90% of the units that are moving or in place on their current row are on the screen'], False),           # another page
    ('play_pages.py: cowpens', ['  FAIL cowpens: only 85% of the drawn units are on the screen'], False),                             # another page
    ('play_pages.py: pw2-the-long-war', ['  FAIL pw2-the-long-war: a small change of scale at 375 s: +0.13 of a zoom level (-0213-01-01)'], True),
    ('play_pages.py: pw2-the-long-war', ['  FAIL pw2-the-long-war: a small change of scale at 500 s: +0.13 of a zoom level (-0212-04-01)'], False),   # at another moment
    ('play_pages.py: pw2-the-long-war', ['  FAIL pw2-the-long-war: a small change of scale at 222 s: +0.08 of a zoom level (-0213-01-01)', '  FAIL pw2-the-long-war: a small change of scale at 762 s: +0.10 of a zoom level (-0210-06-30)'], True),   # what GitHub's machines measure on some days (25 Dec 2026)
    ('play_pages.py: pw2-spain-and-italy', ['  FAIL pw2-spain-and-italy: a small change of scale at 10 s: +0.09 of a zoom level (-0209-04-01)'], True),
    ('play_pages.py: pw2-the-long-war', ['  FAIL pw2-the-long-war: a small change of scale at 248 s: +0.15 of a zoom level (-0213-01-01)'], False),   # bigger than on record
    ('play_pages.py: pw2-spain-and-italy', ['  FAIL pw2-spain-and-italy: a small change of scale at 10 s: +0.15 of a zoom level (-0209-04-01)'], False),
    ('play_pages.py: pw2-the-long-war', ['  FAIL pw2-the-long-war: a small change of scale at 500 s: +0.09 of a zoom level (-0212-04-01)'], False),   # at another moment
    ('play_pages.py: pw2-africa', ['  FAIL pw2-africa: a small change of scale at 60 s: +0.09 of a zoom level (-0204-01-01)'], False),   # another page
    ('play_pages.py: trenton', ['  FAIL trenton: only 77% of the drawn units are on the screen', '  FAIL trenton: a pulse: closer at 48 s (+0.40), then wider at 52 s (-0.40), 4 s apart (1776-12-26T07:00)'], False),
    ('play_pages.py: trebia', ['  FAIL trebia: PW-TR1 vanished at -0217-12-25 with no box (its end state: stays)'], False),   # the forces' judge has no failure on record
    ('play_pages.py: pw2-the-long-war', ['  FAIL pw2-the-long-war: a small change of scale at 375 s: +0.13 of a zoom level (-0213-01-01)', '  FAIL pw2-the-long-war: PW-X vanished at -0213-01-01 with no box (its end state: stays)'], False),   # nor does the camera's cover it
    ('check_punic_siege.py', ['  FAIL carthage-siege phone, phase 8: only 0 side(s) drawn (SR-10)'], False),   # the siege on a phone is fixed (D-423 (c), 24 Dec 2026): it fails again
    ('check_data.py', ['  FAIL 174 of 175 CSV files come back identical from the generated workbooks: Revolutionary War/Labels'], False),   # fixed (D-423 a): fails again
]


SHADER = '  FAIL page error aegates phone: page error Could not compile fragment shader: '
MACHINE = [   # a check's lines, and whether the machine's graphics alone failed it: then it is run once more
    ([SHADER, 'Punic battles in the browser: 1 failed'], True),
    ([SHADER, SHADER.replace('phone', 'desktop')], True),
    ([SHADER, '  FAIL aegates phone: a ship lies on land'], False),                       # another failure beside it
    ([SHADER.rstrip() + " ERROR: 0:12: 'x' : undeclared identifier"], False),              # a shader that is wrong says why
    ([SHADER, 'Traceback (most recent call last):'], False),
    (['Punic battles in the browser: 1 failed'], False),                                   # no reason named
]


# check files that no piece starts, each with its reason
NOT_RUN = {'tests/orientation/check_battle_crossings.py': 'a list of things to look at, made by hand for one battle (R-8)'}


def main():
    bad = []; P = PC.pieces(); import build, check_table, side_check, check_preview_browser
    pages = PC.pages(); has = lambda g, n: ('%s | %s' % (g, n)) in P
    if pages != sorted(build.BATTLES): bad.append('the pages with a battle file are %s, tools/build.py builds %s' % (pages, sorted(build.BATTLES)))
    for p in pages:
        for g, n in [('standard', 'pages/standard.py: ' + p), ('frames', 'pages/standard.py --frames: ' + p)] + ([('play', 'play_pages.py: ' + p)] if not PC.in_views(p) else []) + (
                [('reports', 'box_check.py: ' + p), ('reports', 'pace_report.py: ' + p)] if PC.is_punic(p) else []) + ([('punic', 'side_check.py: ' + p)] if p in side_check.LINE_BATTLES else []):
            if not has(g, n): bad.append('%s: no piece %s | %s' % (p, g, n))
        if PC.is_punic(p) and PC.in_views(p): bad.append('%s: a Punic page in views is not played, so its forces are not watched' % p)
        if PC.is_punic(p) and not any(has('orientation', 'check_punic_ch%d.py: %s' % (k, p)) for k in (1, 2, 3)): bad.append('%s: in no check of a Punic chapter' % p)
    def compare(name, want):
        got = {q.name[len(name) + 2:] for q in P.values() if q.name.startswith(name + ': ')}
        if want != got: bad.append('%s has %s, its pieces are %s' % (name, sorted(want - got) or 'nothing more', sorted(got - want) or 'nothing more'))
    compare('check_preview_browser.py', set(check_preview_browser.PIECES))
    for p in check_table.every():   # 29 Dec 2026: every check table is read, whole or in all the pieces its check has, and is of a page or a chapter
        t = check_table.of(p); cut = set(t.pieces()) if hasattr(t, 'pieces') else set(); compare('pages/check_table.py: ' + p, cut)
        if p not in pages and p not in W.CHAPTERS: bad.append('the check table %s.csv is of no page and no chapter' % p)
        if not cut and not any(q.name == 'pages/check_table.py: ' + p for q in P.values()): bad.append('%s: its check table is read by no piece' % p)
    started = set()
    for k, q in P.items():
        for f in W.scripts(q):
            if not os.path.exists(os.path.join(ROOT, f)): bad.append('%s: %s is not there' % (k, f))
        started |= W.reach(W.scripts(q))
    D = [d for d in ('pages', 'pages/parts', 'pages/own', 'orientation', 'preview', 'views', 'data')]
    for f in ['tests/%s/%s' % (d, x) for d in D for x in sorted(os.listdir(os.path.join(ROOT, 'tests', d))) if x.endswith('.py')]:
        own = f.startswith('tests/pages/own/')   # opened by its page's name (standard.own)
        if (f not in started and not own and f not in NOT_RUN and re.search(r'/(check_\w+|\w+_check|all_\w+)\.py$|/parts/', f)): bad.append('%s: a check that no piece starts' % f)
    for q in (P, {k: v for k, v in P.items() if v.group not in PC.NIGHT}, {k: v for k, v in P.items() if v.looks_at != {'app'} and v.group not in PC.NIGHT}):
        J = PC.deal(q); dealt = sorted(k for _, keys, _ in J for k in keys)
        if dealt != sorted(q): bad.append('dealt out, %d pieces are %d' % (len(q), len(dealt)))
        if len(J) > PC.MOST: bad.append('a run needs %d machines (%d at the most)' % (len(J), PC.MOST))
        longest = max(J, key=lambda j: j[2])
        if q is not P and longest[2] > 45 * 60: bad.append('%s takes %.0f minutes by the times on record (30 is the aim, 45 the most): split its longest piece, or give the group another machine (tests/pieces.py)' % (longest[0], longest[2] / 60))
    yml = open(os.path.join(ROOT, '.github', 'workflows', 'full-checks.yml'), encoding='utf-8').read()
    for words in ('tests/which_checks.py $what --github', 'fromJSON(needs.choose.outputs.jobs)', 'tests/run_full.py --run "$RUN"', 'schedule) what="--all --night"', 'push) what="--files-only"', "- cron: '"):
        if words not in yml: bad.append('the workflow has lost: %s' % words)
    P_ = os.path.join(ROOT, 'tests', 'pages')
    for d in (P_, os.path.join(P_, 'own')):
        for f in sorted(os.listdir(d)):
            if f.endswith('.py'):
                for m in re.findall(r"C\.part\(rep, '(\w+)'", open(os.path.join(d, f), encoding='utf-8').read()):
                    if not os.path.exists(os.path.join(P_, 'parts', m + '.py')): bad.append('%s runs %s, which is not in tests/pages/parts/' % (os.path.relpath(os.path.join(d, f), ROOT), m))
    for i, (name, lines, want) in enumerate(CASES):
        if bool(F.known(name, lines)) != want: bad.append('known(): case %d (%s) is %s: %s' % (i + 1, name, 'not known' if want else 'taken as known', lines[0][:160]))
    for i, (lines, want) in enumerate(MACHINE):
        if F.machine(lines) != want: bad.append('machine(): case %d is %s: %s' % (i + 1, 'not taken as the graphics' if want else 'taken as the graphics', lines[0].strip()[:120]))
    bad += LISTS.failures()   # no chapter's or war's page list is typed into a check or a tool: they ask catalog.json (29 Dec 2026)
    for b in bad: print('  FAIL ' + b)
    print('the full tier: %s' % ('%d pieces, none left out, on %d machines; %d cases of known failures judged right' % (len(P), len(PC.deal({k: v for k, v in P.items() if v.group not in PC.NIGHT})), len(CASES)) if not bad else '%d failure(s)' % len(bad)))
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
