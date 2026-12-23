r"""The full tier: everything, at every size, once before a pull request is merged (21 Dec 2026, the check diet). It runs by itself on GitHub for
every pull request and for main (.github/workflows/full-checks.yml), each group on a machine of its own, so no fix session waits for it.

  python3 tests/run_full.py                     every group, one after another (several hours on a 2-core machine)
  python3 tests/run_full.py --group chapter     one group: files, lead-up, chapter, standard, frames, orientation, lifecycle-1 to -4, camera-1 to -5, punic
  python3 tests/run_full.py --list              the groups and their steps

Groups:
  files        the quick tier's file checks; the data tools (check_data); the names index rules; the Punic chain's files; the made-up test pages
               rebuilt (make_demo, make_punic_demo, make_views_demo) with their format checks
  lead-up      the HIST 340 Greene chapter's first page, full tier (tests/pages/lead_up.py --tier full: three sizes, Back, the walks of its fixes)
  chapter      the chapter's other four pages and the chapter itself, full tier (tests/pages/*.py --tier full: three sizes, presenter mode, Back,
               reloads, the walks of the fixes that built them)
  standard     every page as anyone opens it: Options, small screens, the map's room; check_preview --browser (a made-up chapter on four real pages,
               the views test page, the sea off the Carolinas)
  frames       every page's drawn frames against main's, when app/ changed (tests/pages/standard.py --frames)
  orientation  the orientation and Punic Wars page checks (check_page, check_punic_page, check_punic_battles, check_punic_ch2_battles,
               check_punic_siege, check_punic_ch1/ch2/ch3, check_punic_chain --browser, check_med_ancient)
  lifecycle-1 to -4  the unit lifecycle on every Punic page (SR-55), a quarter of the pages each (tests/orientation/shares.py)
  camera-1 to -5     the camera's pulse on every page (SR-58), a fifth of the pages each
  punic        the side of every line unit's frame (SR-62), the sea battles' camera (SR-54), the pace of the Carolinas campaign's forces (SR-68); and,
               reported only, the info boxes and the pace across the Punic pages (SR-65, SR-66)
Every page is played at a reader's speed in the lifecycle and camera groups, so their time is the pages' own; until 23 Dec 2026 they were one group of
5 h 37 min with the punic one.
"""
import os, re, subprocess, sys, tempfile, time
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); PY = sys.executable
sys.path.insert(0, os.path.join(HERE, 'pages'))
from common import reasons
SHOTS = os.environ.get('WM_SHOTS') or tempfile.mkdtemp(prefix='wm-shots-')

LIFECYCLE, CAMERA = 4, 5   # shares: each a machine of its own on GitHub


def page_check(m): return 'pages/%s.py --tier full' % m, [PY, 'tests/pages/%s.py' % m, '--tier', 'full']


GROUPS = {
    'files': [
        ('export_battles.py --check', [PY, 'tools/export_battles.py', '--check']),
        ('consistency_check.py', [PY, 'tools/consistency_check.py', '--against', 'origin/main']),
        ('check_preview.py (files)', [PY, 'tests/preview/check_preview.py', '--against', 'origin/main']),
        ('data_guard.py', [PY, 'tests/pages/data_guard.py']),
        ('check_data.py', [PY, 'tests/data/check_data.py']),
        ('check_runner_reasons.py', [PY, 'tests/data/check_runner_reasons.py']),
        ('check_full_tier.py', [PY, 'tests/data/check_full_tier.py']),
        ('check_camera_judge.py', [PY, 'tests/data/check_camera_judge.py']),
        ('check_chapter_refusal.py', [PY, 'tests/data/check_chapter_refusal.py']),
        ('check_names_index_rules.py', [PY, 'tests/orientation/check_names_index_rules.py']),
        ('check_punic_chain.py (files)', [PY, 'tests/orientation/check_punic_chain.py']),
        ('make_views_demo.py', [PY, 'tests/views/make_views_demo.py']),
    ],
    'lead-up': [page_check('lead_up')],
    'chapter': [page_check(m) for m in ('cowpens', 'campaign', 'guilford', 'sc_1781', 'chapter')],
    'standard': [
        ('pages/standard.py --tier full', [PY, 'tests/pages/standard.py', '--tier', 'full']),
        ('check_preview.py --browser', [PY, 'tests/preview/check_preview.py', '--browser', '--against', 'origin/main']),
    ],
    'frames': [('pages/standard.py --frames', [PY, 'tests/pages/standard.py', '--frames'])],
    'orientation': [
        ('make_demo.py + check_page.py', ['sh', '-c', '%s tests/orientation/make_demo.py && %s tests/orientation/check_page.py --out %s/orient' % (PY, PY, SHOTS)]),
        ('make_punic_demo.py + check_punic_page.py', ['sh', '-c', '%s tests/orientation/make_punic_demo.py && %s tests/orientation/check_punic_page.py --out %s/punic-page' % (PY, PY, SHOTS)]),
        ('check_punic_battles.py', [PY, 'tests/orientation/check_punic_battles.py', '--out', SHOTS + '/pb']),
        ('check_punic_ch2_battles.py', [PY, 'tests/orientation/check_punic_ch2_battles.py', '--out', SHOTS + '/pb2']),
        ('check_punic_siege.py', [PY, 'tests/orientation/check_punic_siege.py', '--out', SHOTS + '/siege']),
        ('check_punic_ch1.py', [PY, 'tests/orientation/check_punic_ch1.py', '--out', SHOTS + '/ch1']),
        ('check_punic_ch2.py', [PY, 'tests/orientation/check_punic_ch2.py', '--out', SHOTS + '/ch2']),
        ('check_punic_ch3.py', [PY, 'tests/orientation/check_punic_ch3.py', '--out', SHOTS + '/ch3']),
        ('check_punic_chain.py --browser', [PY, 'tests/orientation/check_punic_chain.py', '--browser', '--out', SHOTS + '/chain']),
        ('check_med_ancient.py', ['sh', '-c', '%s tests/orientation/med_ancient_preview.py && %s tests/orientation/check_med_ancient.py --out %s/med shots' % (PY, PY, SHOTS)]),
    ],
    'punic': [
        ('pace_check.py (the Carolinas campaign)', [PY, 'tests/orientation/pace_check.py']),
        ('side_check.py --all', [PY, 'tests/orientation/side_check.py', '--all']),
        ('camera_check.py (sea battles)', [PY, 'tests/orientation/camera_check.py', 'mylae', 'ecnomus', 'aegates']),
        ('box_check.py (report)', [PY, 'tests/orientation/box_check.py']),
        ('pace_report.py (report)', [PY, 'tests/orientation/pace_report.py']),
    ],
}
for k in range(1, LIFECYCLE + 1): GROUPS['lifecycle-%d' % k] = [('check_punic_lifecycle.py %d/%d' % (k, LIFECYCLE), [PY, 'tests/orientation/check_punic_lifecycle.py', '--all', '--part', '%d/%d' % (k, LIFECYCLE)])]
for k in range(1, CAMERA + 1): GROUPS['camera-%d' % k] = [('pulse_check.py %d/%d' % (k, CAMERA), [PY, 'tests/orientation/pulse_check.py', '--all', '--part', '%d/%d' % (k, CAMERA)])]
REPORT_ONLY = {'box_check.py (report)', 'pace_report.py (report)'}
# A failure already on main, fixed by a session of its own, not by a check: reported on every run as "known". Each reason a step gives for failing must be
# one of these from its first letter to its last, or the step fails as usual. Remove the line once main is fixed. A step's name without its share ("3/5").
_IN = r'lines through colony names \(points of a line inside each\): '; _DE = r'name DE x SB76-BND-26 '; _NC = r'name NORTH CAROLINA x NC75-BND-VA [1-3]'
BORDERS = (r'FAIL (1280x720 View 1: ' + _IN + _DE + r'[12]|390x844 View 1: ' + _IN + _DE + r'[1-5]|1280x720 View 3: ' + _IN + '(' + _DE + r'[12]|' + _DE + r'[12], ' + _NC + '|' + _NC + ')'
           r'|1366x768 View 1: colony lines through colony names: DE\|al x SB76-BND-26 \([1-9]\))')
KNOWN = {'check_data.py': [(r'FAIL \d+ of \d+ CSV files come back identical from the generated workbooks: Revolutionary War/Labels', 'D-423: a Labels cell written "38.0" comes back from the workbook as "38" (lead-up VIRGINIA label): fix the cell or the round trip')],
         'pages/lead_up.py --tier full': [(r'FAIL part lead_up_borders(_1780)?: failed \(\d+ s\): %s( \| %s)*' % (BORDERS, BORDERS), 'D-431: the colony line SB76-BND-26 reaches up to 2 px into the "DE" label (View 1 at 1280x720, 1366x768 and on a phone; View 3 at 1280x720). '
                                           'D-439: at 1280x720 the Virginia line grazes the top of "NORTH CAROLINA" for three frames as View 3 ends. No deeper, and no other name or line')],
         'pages/guilford.py --tier full': [(r'FAIL (1920x1080|1280x720)( at 1[56]:\d\d: numbers 7 and 8 lie on each other|: G-BR-GLI moves 1[6-9]\.\d px in a frame at 12:3\d \(deploy.*|: G-US-LEEI moves [89]\.\d px in a frame at 16:0\d \(retreat.*)',
                                            'D-423: Guilford at 1920x1080 and 1280x720: numbers 7 and 8 touch as 8 grows, G-BR-GLI 17 px and G-US-LEEI 8.7 px in a frame (on main since Fix 21c; Fix 23 note): for a Guilford fix')],
         'check_punic_siege.py': [(r'FAIL carthage-siege phone, phase [89]: only 0 side\(s\) drawn \(SR-10\).*',
                                   'D-423: the Siege of Carthage on a phone draws no force in phases 8 and 9 (zoom 8.7; desktop draws both sides): on main on 21 Dec 2026, for a Punic fix')],
         # Morgan's answers of 23 Dec 2026 to the camera check's findings; the shares are what was measured, with room for a point or two
         'pulse_check.py': [
             (r'FAIL trenton: only (7[5-9]|8\d)% of the drawn units are on the screen', 'D-434: Trenton: the men who got away leave the screen: to be fixed (the Hessians off during the night march are as intended)'),
             (r'FAIL ypres: only 8[3-9]% of the drawn units are on the screen', 'D-435: First Ypres: the view closes in on the salient and loses the forces to the north: to be fixed, showing the whole front'),
             (r'FAIL greene-operational-brief: only (6[6-9]|7\d|8\d)% of the units that are moving or in place on their current row are on the screen', 'D-426: the Greene brief closes in on the Carolinas and loses the North: the page is to be retired, the lead-up (greene-lead-up-1780) takes its place (Morgan, 23 Dec 2026)'),
             (r'FAIL pw2-hannibal-march: only 8[7-9]% of the units that are moving or in place on their current row are on the screen', "D-436: Hannibal's march: Sempronius's voyage from Sicily to Ariminum is off the screen: to be fixed"),
             (r'FAIL pw2-the-long-war: only 8[6-9]% of the units that are moving or in place on their current row are on the screen', 'D-437: The long war: the Scipios and Hasdrubal march in Spain while the camera is on Italy: as Morgan intends'),
             (r'FAIL pw2-the-long-war: a small change of scale at \d+ s: \+0\.1[1-4] of a zoom level \((-0213-01-|-0211-01-|-0210-01-|-0210-0[67]-)\d\d\)', 'D-438: The long war: the camera jumps a little closer, stops, then closes in (going from 200 to 100 km): to be fixed in the player'),
             (r'FAIL pw2-spain-and-italy: a small change of scale at \d+ s: \+0\.1[1-4] of a zoom level \((-0209-04-|-0208-01-)\d\d\)', 'D-438: Spain and Italy: the same small jump (200 to 100 km): to be fixed in the player')]}


def known(name, lines):
    """what a failed step's failures are known as: a list of their reasons' notes when every failure is a known one, else None"""
    rules = KNOWN.get(re.sub(r' \d+/\d+$', '', name)); fl = [l.strip() for l in lines if 'FAIL ' in l and 'FAILED:' not in l]
    if not rules or not fl or any('Traceback' in l for l in lines): return None
    got = [next((why for rx, why in rules if re.fullmatch(rx, l)), None) for l in fl]
    return None if None in got else list(dict.fromkeys(got))


def main(argv):
    if '--list' in argv:
        for g, steps in GROUPS.items(): print(g + ':\n  ' + '\n  '.join(' '.join(c) for _, c in steps))
        return 0
    groups = [argv[argv.index('--group') + 1]] if '--group' in argv else list(GROUPS)
    t0 = time.time(); out = []
    for g in groups:
        for name, cmd in GROUPS[g]:
            t1 = time.time(); r = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True); dt = time.time() - t1
            ok = r.returncode == 0 or name in REPORT_ONLY
            lines = [l for l in (r.stdout + r.stderr).split('\n') if l.strip() and not l.startswith('[pid=') and 'agent-proxy' not in l and '"GET ' not in l]
            why = None if ok else known(name, lines)
            if why:
                ok = True; print('%-12s %-42s %s %6.0f s   (%s)' % (g, name, 'known', dt, '; '.join(why)), flush=True)
                if os.environ.get('GITHUB_ACTIONS'):
                    for x in why: print('::warning title=%s (known failure)::%s' % (name, x), flush=True)
                out.append((g, name, 'known', dt)); continue
            print('%-12s %-42s %s %6.0f s' % (g, name, 'pass' if r.returncode == 0 else ('report' if ok else 'FAIL'), dt), flush=True)
            if not ok:   # the reasons that the last lines would not show
                early = [l for l in reasons(lines) if l not in [x.strip() for x in lines[-25:]]]
                if early: print('    ' + '\n    '.join(early[:40] + (['and %d more' % (len(early) - 40)] if len(early) > 40 else [])), flush=True)
            if not ok or '--verbose' in argv: print('    ' + '\n    '.join(lines[-25:]), flush=True)
            if not ok and os.environ.get('GITHUB_ACTIONS'):   # on GitHub: an annotation on the pull request with what failed
                msg = ' | '.join(reasons(lines))[:1800]
                print('::error title=%s (%s)::%s' % (name, g, msg.replace('%', '%25').replace('\r', '').replace('\n', ' ')), flush=True)
            out.append((g, name, ok, dt))
    bad = [n for g, n, ok, _ in out if not ok]
    if os.environ.get('GITHUB_STEP_SUMMARY'):   # the table on the run's page
        with open(os.environ['GITHUB_STEP_SUMMARY'], 'a') as f:
            f.write('| Group | Check | Result | Seconds |\n|---|---|---|---|\n' + ''.join('| %s | %s | %s | %.0f |\n' % (g, n, 'known' if ok == 'known' else 'pass' if ok else 'FAIL', dt) for g, n, ok, dt in out))
    print('\nfull tier (%s): %s in %.1f minutes' % (', '.join(groups), 'all kept' if not bad else 'FAILED: ' + ', '.join(bad), (time.time() - t0) / 60))
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
