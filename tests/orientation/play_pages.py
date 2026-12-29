"""Play a page through once, at a reader's speed, and ask two checks of the one play-through (28 Dec 2026, claude/check-speed-prompt.md, step 4):

  - the camera, on every page (tests/orientation/pulse_check.py, SR-58): no pulse, no small change of scale, the units on the screen, played to its end;
  - the forces, on every Punic page (tests/orientation/check_punic_lifecycle.py, SR-55, SR-16, SR-61, SR-67): none leaves without a reason shown, and its line goes.

  python3 tests/orientation/play_pages.py zama trenton            the pages named
  python3 tests/orientation/play_pages.py --all --part 2/7        the second of seven shares of all of them (tests/orientation/shares.py)

Until 28 Dec 2026 each Punic page was played twice, once for each check. They can share one because they ask for the same thing: a window of 1440 by 900, the
info boxes in Full (what a desktop opens with, and what the forces' check used to ask for in the address), Play pressed once and nothing touched after it but a
stop's button. Each judge is the one its own script has, with its own sampling: the page itself records the camera five times a second, and this script looks at
the forces four times a second until the clock first stops, which is where that check always ended. Both scripts still run alone.
"""
import argparse, json, os, sys, time
import os, sys; sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); import fonts_ready  # noqa: E402,F401  every page opened here waits for its fonts
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pulse_check as CAM
import check_punic_lifecycle as FORCES
from check_page import graphics_lost, serve
from shares import share

ROOT = CAM.ROOT; SIZE = (1440, 900)


def every():
    return sorted(d for d in os.listdir(os.path.join(ROOT, 'playbacks')) if os.path.exists(os.path.join(ROOT, 'playbacks', d, 'battle.json')))


def one(pb, limit, cam_args, keep=None):
    """the page played once: the failures of both judges, each named, and what is known of the run"""
    why = CAM.skip(pb); punic = FORCES.punic(pb)
    if why and not punic: print('\n== %s: skipped, %s' % (pb, why), flush=True); return []
    assert not why, '%s: a Punic page the camera skips (%s) would leave its forces unasked' % (pb, why)
    watch = (lambda: FORCES.Watch(pb)) if punic else None
    data, errs = CAM.record(pb, limit, SIZE, None, watch)
    if graphics_lost(errs): print("%s: the machine's graphics gave out (%s): played once more" % (pb, errs[0].strip()), flush=True); data, errs = CAM.record(pb, limit, SIZE, None, watch)
    w = data.pop('forces'); bad, _, row = CAM.judge(pb, data, cam_args)
    if keep is not None: keep[pb] = dict(data, summary=row, forces=w and {'took': w.took, 'crowd': w.crowd, 'samples': w.samples, 'bad': w.verdict()})
    if punic:
        print('   the forces: watched for %.0f s, %d looks; at most %d faded forces on screen at once; %d problem(s)' % (w.took, w.samples, w.crowd, len(w.verdict())), flush=True)
        bad += w.verdict()
    return bad + ['%s: page error %s' % (pb, e) for e in errs]


def main(argv):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0]); ap.add_argument('playbacks', nargs='*'); ap.add_argument('--all', action='store_true')
    ap.add_argument('--part', help='with --all: 2/7 plays the second of seven shares of the pages'); ap.add_argument('--limit', type=float, default=2400); ap.add_argument('--json', help='keep every sample')
    a = ap.parse_args(argv); names = every() if a.all else a.playbacks; bad = []; keep = {} if a.json else None
    if a.part: names = share(names, a.part, 'play')
    if not names: ap.error('name a page, or --all')
    for pb in names:
        t0 = time.time(); bad += one(pb, a.limit, CAM.options([]), keep); print('   %s: %.0f s' % (pb, time.time() - t0), flush=True)
    if a.json: json.dump(keep, open(a.json, 'w'))
    print('\n'.join(['', 'THE CAMERA PULSES OR LOSES ITS UNITS, OR A FORCE OR ITS LINE GOES WRONG:'] + ['  FAIL ' + x for x in bad]) if bad else '\nall kept: the camera on %d page(s), the forces on the Punic ones' % len(names))
    return 1 if bad else 0


if __name__ == '__main__': sys.exit(main(sys.argv[1:]))
