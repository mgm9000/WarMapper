"""30 Nov 2026, Morgan: "Units in May, June and July 1780 are flashing on screen too quickly. Units flashing on screen too quickly in November
and December of 1780. Moultrie, Prevost and Lincoln units are still moving too quick and jerky in 1779. Make unit movements slower and less
jerky on the screen. Clinton is also moving too fast."

Measured in a browser before the change: a day's march was drawn in about 0.4 s (150 to 500 px a second on a desktop screen, Clinton's fleet up
to 1,500), and a force standing at a fight for a day was at full strength for 0.3 to 0.5 s. South Carolina's orientation now sets its pace by
what is seen: a ceiling on how much ground a force crosses in a second of play, and a least time on the map for a short stand. No date or
place changes. Safe to run again. VALUES can be edited and the script run again."""
import os, sys, openpyxl
P = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'data', 'WarMapper battle data', 'Revolutionary War.xlsx')
WHY = 'Morgan, 30 Nov 2026: "Make unit movements slower and less jerky on the screen"; "Clinton is also moving too fast"; forces "flashing on screen too quickly"'
VALUES = [
    ('orientation.march_km_second', 35, 'The most ground a marching force crosses in a second of play, in km: the clock slows to keep to it'),
    ('orientation.voyage_km_second', 50, 'The same for a force at sea'),
    ('orientation.march_ramp_seconds', 0.6, 'Seconds a force takes to gather speed as it sets out, and to slow as it arrives'),
    ('orientation.stand_seconds', 3, 'A force on record only for a stand of under 3 days stays on the map, placed, at least this many seconds'),
]
wb = openpyxl.load_workbook(P); ws = wb['Playback settings']; C = {ws.cell(1, c).value: c for c in range(1, ws.max_column + 1)}
for key, val, what in VALUES:
    rr = [r for r in range(2, ws.max_row + 1) if ws.cell(r, C['playback_id']).value == 'sc-orientation' and ws.cell(r, C['setting']).value == key]
    r = rr[0] if rr else ws.max_row + 1
    for k, v in {'playback_id': 'sc-orientation', 'setting': key, 'value': val, 'what it does': what, 'why': WHY}.items(): ws.cell(r, C[k]).value = v
    print(key, val, 'row', r)
wb.save(P)
