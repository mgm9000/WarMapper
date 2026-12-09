"""D-103 of the Punic Wars register (N-3's third question), 9 Dec 2026.

Morgan's answer: "Empty years should take 4 seconds." After N-3 (SR-65), 1f's empty years (Sep 247 to May 244 BCE, 3.7 years with nothing
moving and no box) still took about 8 s at the quiet-time speed-up's 4 times.

What this script does (safe to run again; it finds the row by preset and setting and overwrites only the cells it owns):
Sources and notes.xlsx, Playback presets:
  punic-wars  pace.quiet.most_seconds  4
  punic-wars  pace.quiet.ramp_seconds  0.5   (asked: with 1 s ramps the gaps took 5 to 5.5 s; Morgan chose "Shorter ramps")
A quiet stretch that at 4 times its pace would still take longer than 4 s of play gets a speed-up of its own, so that, ramps included, it
takes about 4 s. Shorter stretches keep 4 times. No war's workbook changes; no position, route, rating, date or text changes.

Then: python3 tools/export_battles.py; python3 tools/build.py; python3 tools/export_battles.py --check; python3 tools/consistency_check.py."""
import os, openpyxl
D = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'data', 'WarMapper battle data')
ROWS = [('punic-wars', 'pace.quiet.most_seconds', 4,
         'A quiet stretch (nothing moving, no box, no stop) that at the speed-up\'s factor would still take longer than this many seconds of '
         'play gets a factor of its own, so that, ramps included, it takes about this long; shorter stretches keep the factor',
         'Morgan, 9 Dec 2026 (D-103, after N-3): "Empty years should take 4 seconds". Before: 1f\'s empty years 248 to 243 BCE took about 8 s at 4 times'),
        ('punic-wars', 'pace.quiet.ramp_seconds', 0.5,
         'The quiet-time speed-up gathers and sheds its speed over this many seconds of play (the preset all keeps 1 s)',
         'Morgan, 9 Dec 2026 (D-103): with 1 s ramps the empty years still took 5 to 5.5 s; asked, he chose "Shorter ramps": half a second, the Punic Wars only')]
P = os.path.join(D, 'Sources and notes.xlsx'); wb = openpyxl.load_workbook(P); ws = wb['Playback presets']; C = {c.value: i + 1 for i, c in enumerate(ws[1])}
for preset, key, val, what, why in ROWS:
    have = {(ws.cell(r, C['preset']).value, ws.cell(r, C['setting']).value): r for r in range(2, ws.max_row + 1)}
    r = have.get((preset, key))
    if r is None:
        mine = [x for (p, _), x in have.items() if p == preset]
        r = (max(mine) + 1) if mine else ws.max_row + 1; ws.insert_rows(r)
    for k, v in (('preset', preset), ('setting', key), ('value', val), ('what it does', what), ('why', why)): ws.cell(r, C[k], v)
    print('preset %s: %s = %s' % (preset, key, val))
wb.save(P)
