"""N-3 of Morgan's second map review of the Punic Wars (claude/punic-wars-map-review-round2-prompts.md), 8 Dec 2026.

Morgan's words: "Long inactivity is accelerated. Unit movement rate at a given playback speed is the same across all events."
Measured first (claude/punic-wars-n3-pace-part-a.md, tests/orientation/pace_report.py). Morgan's answers the same evening (Step 0):
- "the same rate" is (a), the same on the screen: every marching body crosses the same pixels a second at the scale the camera shows,
  battles and orientations alike, with his earlier 60 px/s on land and 85 at sea (SR-51);
- stored as an optional setting, playback.pace.move, set by the preset punic-wars (the format name stays warmapper-battle/1).

What this script does (safe to run again; it finds rows by preset and setting and overwrites only the cells it owns):
Sources and notes.xlsx, Playback presets:
  punic-wars  pace.move.land_px_second  60
  punic-wars  pace.move.ship_px_second  85
  punic-wars  pace.move.most            2.5
No war's workbook changes. No position, route, rating, result, date or text changes.

Then: python3 tools/export_battles.py; python3 tools/build.py; python3 tools/export_battles.py --check; python3 tools/consistency_check.py."""
import os, openpyxl
D = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'data', 'WarMapper battle data')
WHY = ('Morgan, 8 Dec 2026 (N-3 of the second map review: "Long inactivity is accelerated. Unit movement rate at a given playback speed is the '
       'same across all events"; Step 0, his pick (a): "Same on screen", as an optional setting). Measured before: orientation marches 15 to 68 px/s, '
       'battle moves 6 to 150 px/s (every battle move took 25 clock minutes whatever its length)')
ROWS = [
    ('punic-wars', 'pace.move.land_px_second', 60,
     'While bodies move, the clock runs so the fastest land body crosses this many screen pixels a second at the scale the camera shows '
     '(the camera plan\'s view; a 1440 by 900 window), at the opening speed: a long move slows the clock, a short one is brought up to it'),
    ('punic-wars', 'pace.move.ship_px_second', 85,
     'The same for a ship (a naval unit; on an orientation a force on a sea route)'),
    ('punic-wars', 'pace.move.most', 2.5,
     'A move slower than the rate is brought up to it by running the clock at most this many times its pace (gathering speed over half a '
     'second; never while a box, a stop or a summary is up), so a short shift still takes a moment to see'),
]
P = os.path.join(D, 'Sources and notes.xlsx'); wb = openpyxl.load_workbook(P); ws = wb['Playback presets']; C = {c.value: i + 1 for i, c in enumerate(ws[1])}
for preset, key, val, what in ROWS:
    have = {(ws.cell(r, C['preset']).value, ws.cell(r, C['setting']).value): r for r in range(2, ws.max_row + 1)}
    r = have.get((preset, key))
    if r is None:
        mine = [x for (p, _), x in have.items() if p == preset]
        r = (max(mine) + 1) if mine else ws.max_row + 1; ws.insert_rows(r)
    for k, v in (('preset', preset), ('setting', key), ('value', val), ('what it does', what), ('why', WHY)): ws.cell(r, C[k], v)
    print('preset %s: %s = %s' % (preset, key, val))
wb.save(P)
