"""30 Nov 2026, Morgan, on the South Carolina orientation: "Units in May, June and July 1780 are flashing on screen too quickly. Units flashing
on screen too quickly in November and December of 1780. Moultrie, Prevost and Lincoln units are still moving too quick and jerky in 1779. Make
unit movements slower and less jerky on the screen. Clinton is also moving too fast." Asked the same day whether the campaign and every later
orientation should take the same pace: "Yes. make the same pace".

Measured in a browser before the change (tests/orientation/pace_check.py): a day's march was drawn in about 0.4 s (200 to 600 px a second on
a desktop screen, Clinton's fleet 850), and a force standing at a fight for a day was at full strength for 0.3 to 0.7 s. Every orientation
now sets its pace by what is seen: a ceiling on how much ground a force crosses in a second of play, and a least time on the map for a short
stand. No date or place changes.

The values go in the preset `orientation` (Sources and notes.xlsx, Playback presets), so South Carolina, the campaign and every later
orientation share them; a playback's own row of the same name (South Carolina had them for an hour) is removed. Safe to run again. VALUES
can be edited and the script run again; then tools/export_battles.py and tools/build.py."""
import os, openpyxl
D = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'data', 'WarMapper battle data')
WHY = ('Morgan, 30 Nov 2026: "Make unit movements slower and less jerky on the screen"; "Clinton is also moving too fast"; forces "flashing on screen too quickly"; '
       'the campaign and later orientations: "Yes. make the same pace"')
VALUES = [
    ('orientation.march_km_second', 35, 'The most ground a marching force crosses in a second of play, in km: the clock slows to keep to it'),
    ('orientation.voyage_km_second', 50, 'The same for a force at sea'),
    ('orientation.march_ramp_seconds', 0.6, 'Seconds a force takes to gather speed as it sets out, and to slow as it arrives'),
    ('orientation.stand_seconds', 3, 'A force on record only for a stand of under 3 days stays on the map, placed, at least this many seconds'),
]
# the preset
P = os.path.join(D, 'Sources and notes.xlsx'); wb = openpyxl.load_workbook(P); ws = wb['Playback presets']; C = {c.value: i + 1 for i, c in enumerate(ws[1])}
for key, val, what in VALUES:
    have = {(ws.cell(r, C['preset']).value, ws.cell(r, C['setting']).value): r for r in range(2, ws.max_row + 1)}
    r = have.get(('orientation', key))
    if r is None: r = max(x for (p, _), x in have.items() if p == 'orientation') + 1; ws.insert_rows(r)
    for k, v in (('preset', 'orientation'), ('setting', key), ('value', val), ('what it does', what), ('why', WHY)): ws.cell(r, C[k], v)
    print('preset orientation:', key, val)
wb.save(P)
# a playback's own rows of the same names give way to the preset
P = os.path.join(D, 'Revolutionary War.xlsx'); wb = openpyxl.load_workbook(P); ws = wb['Playback settings']; C = {c.value: i + 1 for i, c in enumerate(ws[1])}
keys = {k for k, _, _ in VALUES}
for r in range(ws.max_row, 1, -1):
    if ws.cell(r, C['setting']).value in keys: print('removed:', ws.cell(r, C['playback_id']).value, ws.cell(r, C['setting']).value); ws.delete_rows(r)
wb.save(P)
