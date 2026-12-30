r"""The full tier: everything, at every size (21 Dec 2026, the check diet). It runs by itself on GitHub (.github/workflows/full-checks.yml): on a pull request, the checks its
changed files can affect; on main, all of them every night at about 2 a.m. Pacific time, and the checks of the files after every merge (Morgan, 28 Dec 2026). No fix session
waits for it. tests/which_checks.py picks the checks and deals them out to machines; this file runs what it is given and says what came of it.

  python3 tests/run_full.py                     every group, one after another (several hours on a 2-core machine)
  python3 tests/run_full.py --group chapter     one group: files, standard, lead-up, chapter, frames, orientation, play, punic, reports
  python3 tests/run_full.py --run '["play | play_pages.py: zama"]'   the pieces named (a machine on GitHub is given its share so)
  python3 tests/run_full.py --list              the groups and their pieces

Groups (every piece of each: tests/pieces.py):
  files        always, on every run: every battle file rebuilt from the CSV files and held to the shared rules; every page nobody meant to touch held to main's, byte for byte;
               what each page check asks of the files alone (tests/pages/formats.py); the data tools; the names index; the Punic chain's files; the checks of the checks
  standard     every page as anyone opens it: Options, small screens, the map's room, its pictures and relief; woods and tree marks; check_preview_browser.py (a made-up
               chapter on four real pages, the views test page, the sea off the Carolinas)
  lead-up      the HIST 340 Greene chapter's first page (its table, tests/pages/tables/greene-lead-up-1780.csv): three sizes, Back, the walks of its fixes
  chapter      the chapter's other four pages, Trenton's three, and the chapter itself: three sizes, presenter mode, Back, reloads, the event buttons, the walks of the fixes that built them
  frames       every page's drawn frames against main's, when app/ changed (tests/pages/standard.py --frames)
  orientation  the orientation and Punic Wars page checks (check_page, check_punic_page, check_punic_battles, check_punic_ch2_battles, check_punic_siege, check_punic_ch1/ch2/ch3,
               check_punic_chain --browser, check_med_ancient)
  play         every page played through once, at a reader's speed (tests/orientation/play_pages.py): the camera does not pulse (SR-58), and on the Punic pages the forces enter
               and leave with a reason (SR-55). Until 28 Dec 2026 a Punic page was played twice, for the groups lifecycle and camera
  punic        the side of every line unit's frame (SR-62, reported), the sea battles' camera (SR-54), the pace of the Carolinas campaign's forces (SR-51)
  reports      at night and by hand: what the info boxes and the pace measure on the Punic pages (SR-65, SR-66). Reported, never failed
"""
import json, os, re, subprocess, sys, tempfile, time
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); PY = sys.executable
sys.path[:0] = [HERE, os.path.join(HERE, 'pages'), os.path.join(HERE, 'orientation')]
import pieces as PC
from common import reasons
from check_page import graphics_lost
SHOTS = os.environ.get('WM_SHOTS') or tempfile.mkdtemp(prefix='wm-shots-')


def command(piece): return [(PY if i == 0 and x == PC.PY else x).replace('{shots}', SHOTS) for i, x in enumerate(piece.cmd)]


# A failure already on main, fixed by a session of its own, not by a check: reported on every run as "known". Each reason a step gives for failing must be
# one of these from its first letter to its last, or the step fails as usual. Remove the line once main is fixed. By the check's name, or as much of it as begins it ("play_pages.py": every page's).
_IN = r'lines through colony names \(points of a line inside each\): '; _NC = r'name NORTH CAROLINA x NC75-BND-VA [1-3]'
BORDERS = r'FAIL 1280x720 View 3: ' + _IN + _NC
D577 = "D-577: Hannibal's march: the camera creeps a little closer at about 42 seconds, before it widens for the years 236 to 234 BCE, on some runs only: to be fixed in the player"
KNOWN = {'pages/check_table.py: greene-lead-up-1780': [(r'FAIL part lead_up_borders: failed \(\d+ s\): %s( \| %s)*' % (BORDERS, BORDERS),
                                           'D-439: at 1280x720 the Virginia line grazes the top of "NORTH CAROLINA" for three frames as View 3 ends: left as it is, Morgan, 23 Dec 2026')],
         # Morgan's answers of 23 Dec 2026 to the camera check's findings; the shares are what was measured, with room for a point or two
         'play_pages.py': [
             (r'FAIL trenton: only (7[5-9]|8\d)% of the drawn units are on the screen', 'D-434: Trenton: the men who got away leave the screen: to be fixed (the Hessians off during the night march are as intended)'),
             (r'FAIL ypres: only 8[3-9]% of the drawn units are on the screen', 'D-435: First Ypres: the view closes in on the salient and loses the forces to the north: to be fixed, showing the whole front'),
             (r'FAIL pw2-hannibal-march: only (?:8[7-9]|90)% of the units that are moving or in place on their current row are on the screen', "D-436: Hannibal's march: Sempronius's voyage from Sicily to Ariminum is off the screen: to be fixed"),
             # D-577, Morgan, 29 Dec 2026: "yes. known fault". Seen 12 times, 24 to 28 Dec: closer by 0.05 to 0.11 at 39 to 43 s, then the planned widening (0.44 to 0.53); it comes and goes with the machine
             (r'FAIL pw2-hannibal-march: a pulse: closer at (?:3[89]|4[0-5]) s \(\+0\.(?:0[5-9]|1[0-2])\), then wider at 4[1-7] s \(-0\.(?:4[2-9]|5[0-5])\), [0-7] s apart \(-0234-(?:0[3-9]|10)-\d\d\)', D577),
             (r'FAIL pw2-hannibal-march: a small change of scale at (?:3[89]|4[0-5]) s: \+0\.(?:0[5-9]|1[0-2]) of a zoom level \((?:-0236-1[12]|-0235-\d\d)-\d\d\)', D577),
             (r'FAIL pw2-the-long-war: only (?:8[6-9]|90)% of the units that are moving or in place on their current row are on the screen', 'D-437: The long war: the Scipios and Hasdrubal march in Spain while the camera is on Italy: as Morgan intends'),
             (r'FAIL pw2-the-long-war: a small change of scale at \d+ s: \+0\.(?:0[89]|1[0-4]) of a zoom level \((-0213-01-|-0211-01-|-0210-01-|-0210-0[67]-)\d\d\)', 'D-438: The long war: the camera jumps a little closer, stops, then closes in (going from 200 to 100 km): to be fixed in the player'),
             (r'FAIL pw2-spain-and-italy: a small change of scale at \d+ s: \+0\.(?:0[89]|1[0-4]) of a zoom level \((-0209-04-|-0208-01-)\d\d\)', 'D-438: Spain and Italy: the same small jump (200 to 100 km): to be fixed in the player')]}


def known(name, lines):
    """what a failed step's failures are known as: a list of their reasons' notes when every failure is a known one, else None"""
    rules = next((v for k, v in KNOWN.items() if name == k or name.startswith(k + ': ')), None); fl = [l.strip() for l in lines if 'FAIL ' in l and 'FAILED:' not in l]
    if not rules or not fl or any('Traceback' in l for l in lines): return None
    got = [next((why for rx, why in rules if re.fullmatch(rx, l)), None) for l in fl]
    return None if None in got else list(dict.fromkeys(got))


def machine(lines):
    """whether every failure a check names is the machine's graphics giving out (check_page.graphics_lost), and nothing else went wrong"""
    fl = [l.strip() for l in lines if 'FAIL ' in l and 'FAILED:' not in l]
    return not any('Traceback' in l for l in lines) and graphics_lost(fl)


def main(argv):
    P = PC.pieces()
    if '--list' in argv:
        for g in dict.fromkeys(p.group for p in P.values()): print(g + ':\n  ' + '\n  '.join(' '.join(command(p)) for p in P.values() if p.group == g))
        return 0
    if '--run' in argv: keys = json.loads(argv[argv.index('--run') + 1])
    elif '--group' in argv: g = argv[argv.index('--group') + 1]; keys = [k for k, p in P.items() if p.group == g]
    else: keys = [k for k, p in P.items() if p.group not in PC.NIGHT]
    gone = [k for k in keys if k not in P]
    if gone or not keys: print('FAIL: nothing to run, or no such piece: %s' % gone); return 1   # never a pass for a check that did not run
    t0 = time.time(); out = []
    for k in keys:
        g, name = P[k].group, P[k].name; t1 = time.time()
        for again in (False, True):
            r = subprocess.run(command(P[k]), cwd=ROOT, capture_output=True, text=True); dt = time.time() - t1
            ok = r.returncode == 0   # a report has nothing to fail on, but one that could not measure is a failure: from 21 to 28 Dec 2026 two of them ended in no time and were called reported
            lines = [l for l in (r.stdout + r.stderr).split('\n') if l.strip() and not l.startswith('[pid=') and 'agent-proxy' not in l and '"GET ' not in l]
            if ok or again or not machine(lines): break
            print("%-12s %-58s the machine's graphics gave out: run once more, and what it does then stands" % (g, name), flush=True)   # as the long runs do; 28 Dec 2026, every check
        why = None if ok else known(name, lines)
        if why:
            ok = True; print('%-12s %-58s %s %6.0f s   (%s)' % (g, name, 'known', dt, '; '.join(why)), flush=True)
            if os.environ.get('GITHUB_ACTIONS'):
                for x in why: print('::warning title=%s (known failure)::%s' % (name, x), flush=True)
            out.append((g, name, 'known', dt)); continue
        print('%-12s %-58s %s %6.0f s' % (g, name, 'FAIL' if not ok else 'report' if g in PC.REPORT_ONLY else 'pass', dt), flush=True)
        if not ok:   # the reasons that the last lines would not show
            early = [l for l in reasons(lines) if l not in [x.strip() for x in lines[-25:]]]
            if early: print('    ' + '\n    '.join(early[:40] + (['and %d more' % (len(early) - 40)] if len(early) > 40 else [])), flush=True)
        if not ok or '--verbose' in argv or g in PC.REPORT_ONLY: print('    ' + '\n    '.join(lines[-25:]), flush=True)
        if not ok and os.environ.get('GITHUB_ACTIONS'):   # on GitHub: an annotation on the pull request with what failed
            msg = ' | '.join(reasons(lines))[:1800]
            print('::error title=%s (%s)::%s' % (name, g, msg.replace('%', '%25').replace('\r', '').replace('\n', ' ')), flush=True)
        out.append((g, name, ok, dt))
    bad = [n for g, n, ok, _ in out if not ok]
    if os.environ.get('GITHUB_STEP_SUMMARY'):   # the table on the run's page
        with open(os.environ['GITHUB_STEP_SUMMARY'], 'a') as f:
            f.write('| Group | Check | Result | Seconds |\n|---|---|---|---|\n' + ''.join('| %s | %s | %s | %.0f |\n' % (g, n, 'known' if ok == 'known' else 'FAIL' if not ok else 'report' if g in PC.REPORT_ONLY else 'pass', dt) for g, n, ok, dt in out))
    print('\nfull tier (%s): %s in %.1f minutes' % (', '.join(dict.fromkeys(P[k].group for k in keys)), 'all kept' if not bad else 'FAILED: ' + ', '.join(bad), (time.time() - t0) / 60))
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
