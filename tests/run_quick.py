r"""The quick tier: what every fix session runs before its pull request (21 Dec 2026, the check diet). One command, one browser, one check at a
time. Target: under 10 minutes for the pages a fix touched (measured 21 Dec 2026: the Greene chapter's five pages together 6.9 minutes, one page about 2, the files alone about 1).

  python3 tests/run_quick.py --pages cowpens,guilford-courthouse
  python3 tests/run_quick.py --pages chapter                     the five pages of the HIST 340 Greene chapter, and the chain
  python3 tests/run_quick.py --pages cowpens --frozen positions  also fail if a place, a time, a route or a rating moved (a fix of words, pace,
                                                                 camera or boxes)
  python3 tests/run_quick.py --pages none                        the checks of the files only (no browser)

In order, timed:
  1. python3 tools/export_battles.py --check                     every battle file meets the format; the CSV files meet their schema (SR-23)
  2. python3 tools/consistency_check.py --against origin/main    every battle rebuilt from the CSV files; the shared rules a program can check (SR-01..SR-67);
                                                                 what changed since main, battle by battle
  3. python3 tests/preview/check_preview.py --against origin/main  every page the fix did not touch is byte for byte main's; nothing links to a preview
  4. tests/pages/data_guard.py                                   no quoted text or source wording changed; with --frozen positions, no place moved
  5. tests/data/: a failed check keeps its reason (check_runner_reasons); the full tier leaves out no group and no page, and only the faults on
     record pass as known (check_full_tier); a pull request runs every check its files can affect (check_selector); the camera check judges made-up recordings right (check_camera_judge); a broken chapter is not
     written (check_chapter_refusal); a change file with a wrong line writes nothing (check_apply_changes)
     And what every page check asks of the files alone (tests/pages/formats.py): some look over every page for a setting that belongs to one
  6. each named page's regression check, quick tier (tests/pages/<page>.py, or its table, tests/pages/tables/<page>.csv): its rows and settings, the page played through once at 1440x900 on the
     page's own clock, and opened on a phone; the chapter's own rules and the chain when any of its pages is named; and each named page's period-map
     pictures: fetched on first use, and its ready-made relief: no elevation tile before a zoom (standard.py)
The full tier (tests/run_full.py) runs on GitHub: on the pull request, the checks its changed files can affect (tests/which_checks.py says which); everything, every night.
"""
import os, subprocess, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(HERE, 'pages'))
from common import reasons
import catalog_pages

import check_table

MODULES = {'greene-lead-up-1780': 'lead_up', 'greene-carolina-campaign': 'campaign', 'greene-sc-1781': 'sc_1781'}   # a page's own program; the others have a table (tests/pages/tables/)
EXTRA = {'trenton-lead-up-1776': 'trenton_campaign', 'trenton': 'trenton_campaign', 'trenton-aftermath-1777': 'trenton_campaign'}   # checks a page has beside standard.py's (25 Dec 2026)


def step(name, cmd, out):
    t0 = time.time(); r = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True); dt = time.time() - t0
    lines = [l for l in (r.stdout + r.stderr).split('\n') if l.strip() and not l.startswith('[pid=') and 'agent-proxy' not in l]
    print('%-34s %s  %4.0f s' % (name, 'pass' if r.returncode == 0 else 'FAIL', dt), flush=True)
    if r.returncode:   # why it failed, then how it ended
        why = reasons(lines); why = why[:20] + (['and %d more' % (len(why) - 20)] if len(why) > 20 else [])
        print('    ' + '\n    '.join(why + [l for l in lines[-2:] if l.strip() not in why]))
    out.append((name, r.returncode == 0, dt)); return r.returncode == 0


def main(argv):
    pages = argv[argv.index('--pages') + 1] if '--pages' in argv else 'none'
    pages = [] if pages == 'none' else catalog_pages.chapter('hist-340-greene') if pages == 'chapter' else pages.split(',')
    frozen = ['--frozen', argv[argv.index('--frozen') + 1]] if '--frozen' in argv else []
    t0 = time.time(); out = []; py = sys.executable
    step('export_battles.py --check', [py, 'tools/export_battles.py', '--check'], out)
    step('consistency_check.py', [py, 'tools/consistency_check.py', '--against', 'origin/main'], out)
    step('check_preview.py (byte for byte)', [py, 'tests/preview/check_preview.py', '--against', 'origin/main'], out)
    step('data_guard.py' + (' ' + ' '.join(frozen) if frozen else ''), [py, 'tests/pages/data_guard.py'] + frozen, out)
    step('check_runner_reasons.py', [py, 'tests/data/check_runner_reasons.py'], out)
    step('check_full_tier.py', [py, 'tests/data/check_full_tier.py'], out)
    step('check_selector.py', [py, 'tests/data/check_selector.py'], out)
    step('pages/formats.py', [py, 'tests/pages/formats.py'], out)
    step('check_camera_judge.py', [py, 'tests/data/check_camera_judge.py'], out)
    step('check_chapter_refusal.py', [py, 'tests/data/check_chapter_refusal.py'], out)
    step('check_apply_changes.py', [py, 'tests/data/check_apply_changes.py'], out)
    if pages:
        import common as C
        own = set(MODULES) | set(check_table.pages()); mods = [check_table.Table(p) if p in check_table.pages() else __import__(MODULES[p]) for p in pages if p in own]; other = [p for p in pages if p not in own]
        greene = [p for p in pages if p in C.CHAPTER_PAGES]; chapter = bool(greene); br = C.Browser()
        try:
            for m in mods + ([__import__('chapter')] if chapter else []):
                t1 = time.time(); rep = C.Report(m.__name__); m.formats(rep)
                if m.__name__ == 'chapter': m.quick(br, rep, greene)
                else: m.quick(br, rep)
                ok = rep.show(); out.append((m.__name__, ok, time.time() - t1))
                print('%-34s %s  %4.0f s' % (m.__name__ if ' ' in m.__name__ else 'pages/%s.py' % m.__name__, 'pass' if ok else 'FAIL', time.time() - t1), flush=True)
            if mods:   # what every page inherits from standard.py and the chapter's own modules do not ask: pictures on first use
                import standard
                t1 = time.time(); rep = C.Report('pictures and relief')
                for p in pages:
                    if p in own: standard.pictures(br, rep, p); standard.relief(br, rep, p); standard.dragoons(br, rep, p); standard.standard_key(br, rep, p)
                ok = rep.show(); out.append(('pictures and relief', ok, time.time() - t1))
                print('%-34s %s  %4.0f s' % ('pages/standard.py pictures, relief', 'pass' if ok else 'FAIL', time.time() - t1), flush=True)
            if other:
                import standard
                t1 = time.time(); rep = C.Report('standard'); standard.formats(rep); standard.quick(br, rep, other); ok = rep.show(); out.append(('standard', ok, time.time() - t1))
                print('%-34s %s  %4.0f s' % ('pages/standard.py ' + ','.join(other), 'pass' if ok else 'FAIL', time.time() - t1), flush=True)
            for name in sorted({EXTRA[p] for p in pages if p in EXTRA}):
                m = __import__(name); t1 = time.time(); rep = C.Report(name); m.formats(rep); m.quick(br, rep); ok = rep.show(); out.append((name, ok, time.time() - t1))
                print('%-34s %s  %4.0f s' % ('pages/%s.py' % name, 'pass' if ok else 'FAIL', time.time() - t1), flush=True)
        finally: br.close()
    bad = [n for n, ok, _ in out if not ok]
    print('\nquick tier: %s in %.1f minutes (%d steps)' % ('all kept' if not bad else 'FAILED: ' + ', '.join(bad), (time.time() - t0) / 60, len(out)))
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
