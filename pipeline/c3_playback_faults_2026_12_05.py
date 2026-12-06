"""C-3 of Morgan's map review of Chapter 2 (claude/punic-wars-map-review-ch2-prompts.md; issues HM3, HM4, TT1, TT5, TT6, TB6), 5 Dec 2026.

The causes were reported to Morgan first; his answers (5 Dec 2026, evening):
- SR-62, a frame changes side only when its own row says the body faced about (TB6): "Every war".
- SR-63, a march passes through its dated rows without stopping (TT1, TT5): "Every war" (every orientation).
- The quiet-time speed-up only where it can reach full speed and slow again (the surge in June 217): "Punic Wars only".
- SR-64, the closing stop of a page: "Fade lines, keep forces" (the Punic Wars, as every new rule unless he says every war).
- SR-54's margin clear of the boxes (HM3, HM4): the Punic Wars, as the camera plan itself (the prompt: "a camera rule: Punic only, as SR-54").

What this script does (safe to run again; it finds rows by preset and setting and overwrites only the cells it owns):
Sources and notes.xlsx, Playback presets:
  all          rules.frame_side          row
  orientation  orientation.pass_days     5
  punic-wars   pace.quiet.min_seconds    6
  punic-wars   lifecycle.close_clear     True
  punic-wars   camera.clear_boxes        True
No war's workbook changes: the Positions column faced_about (SR-62) is optional and no row needs it yet; add it to a war's Positions sheet
when the first row says a body faced about (the exporter reads it where it is). No position, route, rating, result, date or text changes.

Then: python3 tools/export_battles.py; python3 tools/build.py; python3 tools/export_battles.py --check; python3 tools/consistency_check.py."""
import os, openpyxl
D = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'data', 'WarMapper battle data')
ROWS = [
    ('all', 'rules.frame_side', 'row',
     'Which side of its line a unit\'s frame sits on is set once for each row: away from the nearest enemy at the unit\'s first row drawn as a line, '
     'then the side nearest the rear it had at the row before, so it turns with the line; only a row with faced_about (the body faced about) puts it '
     'on the other side; never because the enemy moved, broke or left (SR-62)',
     'Morgan, 5 Dec 2026 (C-3 of the Chapter 2 review, TB6: the Carthaginian frames at the Trebia flipped to their front at 06:00, when the '
     'broken Roman wings left the map; 169 such flips in 13 of 15 battles): "Every war"'),
    ('orientation', 'orientation.pass_days', 5,
     'A force that reached a row by a route and goes on by a route, and would stand there less than this many days, passes through the row '
     'without stopping (one move through the row\'s place on the row\'s day); a row of more than a day, a row with a clash of its own, and a longer '
     'stand keep their stop (SR-63)',
     'Morgan, 5 Dec 2026 (C-3 of the Chapter 2 review, TT1 and TT5: "jerky movements", "pauses in June"; Hannibal stood 1.3 s at Arretium and '
     '0.6 s at Cortona): "Every war". 5 days is the length of a move\'s tail (orientation.move_tail_days)'),
    ('punic-wars', 'pace.quiet.min_seconds', 6,
     'A quiet stretch shorter than this many seconds of play at the normal pace is left alone: long enough for the clock to reach full speed and '
     'slow again (at 4 times over 1 s ramps), so a short gap never gets a burst of speed',
     'Morgan, 5 Dec 2026 (C-3 of the Chapter 2 review: in June 217 the speed-up reached 1.7 times in a 10-day rest and braked at once): '
     '"Punic Wars only"'),
    ('punic-wars', 'lifecycle.close_clear', True,
     'At a page\'s closing stop the route lines finish fading, and the forces at the battle ahead (the battle the next page tells) come up to '
     'full strength with the frame their row\'s confidence gives (SR-64)',
     'Morgan, 5 Dec 2026 (C-3 of the Chapter 2 review, TT6: "Symbols disappear at the end and the lines stay"): "Fade lines, keep forces"'),
    ('punic-wars', 'camera.clear_boxes', True,
     'A camera plan\'s view keeps every force and clash of its stretch clear of the Key, the clock, the scale and the map\'s menus: it pans '
     'just far enough, or widens a little, no further than the one bar step the plan allows (SR-54)',
     'C-3 of the Chapter 2 review (HM3, HM4: Hannibal under the Key at New Carthage and at the map\'s edge at Saguntum), 5 Dec 2026; the Punic '
     'Wars, as the camera plan itself'),
]

P = os.path.join(D, 'Sources and notes.xlsx'); wb = openpyxl.load_workbook(P); ws = wb['Playback presets']; C = {c.value: i + 1 for i, c in enumerate(ws[1])}
ws_rows = lambda: {(ws.cell(r, C['preset']).value, ws.cell(r, C['setting']).value): r for r in range(2, ws.max_row + 1)}
old = ws_rows().get(('punic-wars', 'orientation.close_clear'))   # the first run of 5 Dec named it under orientation: it belongs with the lifecycle (it is read on orientations only)
if old: ws.delete_rows(old); print('preset punic-wars: orientation.close_clear removed (now lifecycle.close_clear)')
for preset, key, val, what, why in ROWS:
    have = {(ws.cell(r, C['preset']).value, ws.cell(r, C['setting']).value): r for r in range(2, ws.max_row + 1)}
    r = have.get((preset, key))
    if r is None:
        mine = [x for (p, _), x in have.items() if p == preset]
        r = (max(mine) + 1) if mine else ws.max_row + 1; ws.insert_rows(r)
    for k, v in (('preset', preset), ('setting', key), ('value', val), ('what it does', what), ('why', why)): ws.cell(r, C[k], v)
    print('preset %s: %s = %s' % (preset, key, val))
wb.save(P)
