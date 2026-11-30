"""30 Nov 2026, afternoon (Morgan, on the open question of Session 1 of claude/punic-wars-prompt.md: "Movement Speed: make them match"):
the on-screen pace becomes every orientation's. The rows orientation.march_px_second (60) and orientation.voyage_px_second (85) move from the
preset punic-wars to the preset orientation, so South Carolina's orientation and its campaign map glide at the same speed on the screen as the
Punic Wars maps, each at its own view (the km a second follow from the view). The km rows stay as the fall-back for a page that cannot measure.
Safe to run again. Run: python3 pipeline/orientation_px_pace_2026_11_30.py, then tools/export_battles.py.
"""
import os
import openpyxl
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BOOK = os.path.join(ROOT, 'data', 'WarMapper battle data', 'Sources and notes.xlsx')
WHY = 'Morgan, 30 Nov 2026: "Movement Speed: make them match" (every orientation; the glide he approved on South Carolina, measured on the screen)'
ROWS = [('orientation.march_px_second', 60, 'The pace on the screen: the fastest force crosses no more than this many pixels a second at the playback\'s own view (in place of march_km_second)'),
        ('orientation.voyage_px_second', 85, 'The same for a fleet at sea (South Carolina\'s ratio of sea to land pace, 50 to 35)')]
wb = openpyxl.load_workbook(BOOK); ws = wb['Playback presets']; head = [c.value for c in ws[1]]
col = {h: i + 1 for i, h in enumerate(head)}
for r in range(ws.max_row, 1, -1):   # out of punic-wars
    if ws.cell(r, col['preset']).value == 'punic-wars' and ws.cell(r, col['setting']).value in [x[0] for x in ROWS]: ws.delete_rows(r)
have = {(ws.cell(r, col['preset']).value, ws.cell(r, col['setting']).value): r for r in range(2, ws.max_row + 1)}
last = max(r for (p, _), r in have.items() if p == 'orientation')
for setting, value, what in ROWS:
    r = have.get(('orientation', setting))
    if r is None:
        ws.insert_rows(last + 1); r = last + 1; last = r
        have = {k: (v + 1 if v >= r else v) for k, v in have.items()}; have[('orientation', setting)] = r
    for k, v in (('preset', 'orientation'), ('setting', setting), ('value', value), ('what it does', what), ('why', WHY)): ws.cell(r, col[k], v)
wb.save(BOOK); print('done: the pace on the screen is in the preset orientation')
