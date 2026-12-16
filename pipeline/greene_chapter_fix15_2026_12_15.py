"""Fix 15 of Morgan's fifth review of the Greene chapter (15 Dec 2026): the campaign's routes follow period roads.

  python3 pipeline/greene_chapter_fix15_2026_12_15.py            # a dry run: prints each route and how it would be drawn
  python3 pipeline/greene_chapter_fix15_2026_12_15.py --write    # writes the Routes rows (Revolutionary War), then run the export, the build and the checks

Morgan (15 Dec 2026, 19:30 PT): "Routes follow straight lines instead of inferred roads. Routes should follow inferred roads not straight lines
whenever possible." He approved the method on the sample of legs 1 and 3 (21:49 PT: "yes do as stated"), with Ramsour's Mill as a waypoint on
Morgan's march, and this page first.

What it does: for every move between two steps of `greene-carolina-campaign` that is drawn as a straight line (28 of 30), one Routes row with
the line pipeline/route_infer_period.py draws (the period map's traced roads, else an inferred road over the ground), `low`, with
`route_method` and `route_basis`. The two moves already on a traced road (RT-GC-GR-04-GC-GR-05, RT-GC-CW-13-GC-CW-14) are not touched.
No Positions, Tracks, Units or Events row changes: every step keeps its point, dates, method, confidence and precision_m.
The Routes sheet of the Revolutionary War gains the columns `route_method` and `route_basis` (in the Routes schema since SR-56).
Safe to run any number of times: a second run draws the same lines and writes the same rows.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'tools'))
import route_infer_period

if __name__ == '__main__':
    route_infer_period.main(['--playback', 'greene-carolina-campaign'] + (['--write'] if '--write' in sys.argv[1:] else []) +
                            (['--out', sys.argv[sys.argv.index('--out') + 1]] if '--out' in sys.argv[1:] else []))
