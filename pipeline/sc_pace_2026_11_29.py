"""29 Nov 2026, Morgan: "Prevost, Moultrie and Clinton units are still moving too quickly. Slow them down about 20%". South Carolina's
orientation plays a day of a force's march in 0.375 s (the orientation preset's 0.3 s, 20% slower in speed). It sets the pace of every force
on the move in this orientation, not just those three. Safe to run again."""
import os, openpyxl
P = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'data', 'WarMapper battle data', 'Revolutionary War.xlsx')
wb = openpyxl.load_workbook(P); ws = wb['Playback settings']; C = {ws.cell(1, c).value: c for c in range(1, ws.max_column + 1)}
rr = [r for r in range(2, ws.max_row + 1) if ws.cell(r, C['playback_id']).value == 'sc-orientation' and ws.cell(r, C['setting']).value == 'orientation.move_day_seconds']
r = rr[0] if rr else ws.max_row + 1
for k, v in {'playback_id': 'sc-orientation', 'setting': 'orientation.move_day_seconds', 'value': 0.375, 'what it does': 'Seconds a day while a force is on the move',
             'why': 'Morgan, 29 Nov 2026: "Prevost, Moultrie and Clinton units are still moving too quickly. Slow them down about 20%" (preset orientation: 0.3)'}.items():
    ws.cell(r, C[k]).value = v
wb.save(P); print('row', r)
