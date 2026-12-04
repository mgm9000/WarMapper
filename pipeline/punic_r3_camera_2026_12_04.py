"""R-3 of Morgan's map review of 4 Dec 2026: the camera plan and the pace (claude/punic-wars-map-review-prompts.md; issues S1, S10, S11, M1, M5,
E1, E2, E3, A3, A4, L1, L3, L5, AE1, AE2).

Morgan's answers the same day:
- scope: the quiet-time speed-up for every war ("this is the case for all battles"); the camera plan for the Punic Wars only;
- "scale" in his notes is what the scale bar reads at a 1440 by 900 window (D-58), the same ground on a phone;
- the camera plan as designed (SR-54): keyframes by phase, leg, date or clash with a centre and a scale in km; the page opens on the first, with no
  glide from the wide view; it pans before it closes in; it widens slowly, one bar step at most, to keep what happens at the same time in view;
- the speed-up as designed: 4 times faster through a quiet stretch, gathering speed over about 1 s and slowing again before the next action;
  stretches under about 2 s of play left alone.

What this script does (safe to run again; it finds rows by preset and setting and writes the same values):
Sources and notes.xlsx, Playback presets:
  - preset `all` (every battle, orientation and campaign of every war): pace.quiet.factor 4, pace.quiet.ramp_seconds 1, pace.quiet.min_seconds 2;
  - preset `punic-wars`: camera.allowed true (a playback of the Punic Wars may carry a camera plan; the check refuses one elsewhere).
No playback gets a plan here: the per-playback values are R-5 to R-11's, one playback at a time. No position, route, rating, text or id changes.

Then: python3 tools/export_battles.py; python3 tools/build.py; python3 tools/export_battles.py --check; python3 tools/consistency_check.py."""
import os, openpyxl
D = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'data', 'WarMapper battle data')
WHY_Q = ('Morgan, map review of 4 Dec 2026 (S11: "this is the case for all battles"; L5); R-3, 4 Dec 2026: every war, 4 times, about 1 s to '
         'gather speed and to slow, stretches under 2 s of play left alone')
WHY_C = 'Morgan, 4 Dec 2026 (R-3; M1, E1, AE1 and the scales of S1 to AE2): the camera plan (SR-54), for the Punic Wars only'
ALL = [
    ('pace.quiet.factor', 4, 'Through a stretch where nothing moves, fights or is said, the clock runs up to this many times its pace'),
    ('pace.quiet.ramp_seconds', 1, 'Seconds of play the clock takes to gather speed into a quiet stretch and to slow again before the next action: never a jump'),
    ('pace.quiet.min_seconds', 2, 'A quiet stretch shorter than this many seconds of play at the normal pace is left alone'),
]
PUNIC = [('camera.allowed', True, 'A playback may carry a camera plan (camera.keyframes.N.at, .centre, .scale_km, .ease_seconds): where the camera '
                                  'is and at what scale, by phase, leg, date or clash (SR-54)')]

P = os.path.join(D, 'Sources and notes.xlsx'); wb = openpyxl.load_workbook(P); ws = wb['Playback presets']; C = {c.value: i + 1 for i, c in enumerate(ws[1])}
for preset, rows, why in (('all', ALL, WHY_Q), ('punic-wars', PUNIC, WHY_C)):
    for key, val, what in rows:
        have = {(ws.cell(r, C['preset']).value, ws.cell(r, C['setting']).value): r for r in range(2, ws.max_row + 1)}
        r = have.get((preset, key))
        if r is None: r = max(x for (p, _), x in have.items() if p == preset) + 1; ws.insert_rows(r)
        for k, v in (('preset', preset), ('setting', key), ('value', val), ('what it does', what), ('why', why)): ws.cell(r, C[k], v)
        print('preset %s: %s = %s' % (preset, key, val))
wb.save(P)
