"""30 Nov 2026, evening: Morgan's answers to Session 2 of claude/punic-wars-prompt.md (claude/punic-wars-session2-outcome.md).

  - "Keep sea lanes hidden. Use dots for fleet routes": the player draws no feature of kind lane, and a fleet's route (a step by sea,
    via_basis voyage) is drawn in dots where the playback's routes.voyage_dots is on. Set here in the preset ancient (every war before
    1 CE); South Carolina's fleet keeps its dashes unless Morgan asks for it too.
Safe to run again. Run: python3 pipeline/med_ancient_decisions_2026_11_30.py, then tools/export_battles.py.
"""
import os
import openpyxl
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BOOK = os.path.join(ROOT, 'data', 'WarMapper battle data', 'Sources and notes.xlsx')
ROWS = [('ancient', 'routes.voyage_dots', True, 'A fleet\'s route (a step by sea) is drawn in dots, not dashes',
         'Morgan, 30 Nov 2026 (Session 2 of claude/punic-wars-prompt.md): "Keep sea lanes hidden. Use dots for fleet routes".')]
wb = openpyxl.load_workbook(BOOK); ws = wb['Playback presets']; head = [c.value for c in ws[1]]
col = {h: i + 1 for i, h in enumerate(head)}
have = {(ws.cell(r, col['preset']).value, ws.cell(r, col['setting']).value): r for r in range(2, ws.max_row + 1)}
for preset, setting, value, what, why in ROWS:
    r = have.get((preset, setting)) or ws.max_row + 1; have[(preset, setting)] = r
    for k, v in (('preset', preset), ('setting', setting), ('value', value), ('what it does', what), ('why', why)): ws.cell(r, col[k], v)
wb.save(BOOK); print('done: %d preset rows' % len(ROWS))
