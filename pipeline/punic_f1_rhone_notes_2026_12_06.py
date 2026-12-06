"""F-1 Part B (Morgan, 6 Dec 2026, D-77 "(a) Leave it"): the Massaliot-mouth point of 2a stays where it is; its rows say why it is drawn in water.
Safe to run any number of times (a note already carrying the F-1 sentence is left).

  python3 pipeline/punic_f1_rhone_notes_2026_12_06.py
  python3 tools/export_battles.py && python3 tools/build.py

Looked for first: Pleiades 148128 "Massalioticum? Ostium" is an undetermined location, the Barrington grid square 43.0-43.5 N, 4.5-5.0 E
(precision rough, read 6 Dec 2026 from its JSON); the Barrington Atlas Directory, Map 15 (Loseby), p. 223 lists it at D3 from Pliny NH 3.33 with
no point, and p. 219 says the delta has changed constantly and considerably since antiquity; Lazenby, Hannibal's War, p. 35 puts the Roman landing
"somewhere near the eastern mouth" (Livy 21.26.4); Goldsworthy p. 161 has the fleet anchored off the mouth near Massilia. None gives a coordinate.
No position, route line or rating changes; only the notes.
"""
import os, openpyxl
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WB = os.path.join(ROOT, 'data', 'WarMapper battle data', 'Punic Wars.xlsx')
MARK = 'D-77 a'
POS = ('The traced coast (Natural Earth 1:10m), not the sources, puts this point in water. No source gives a coordinate for the eastern mouth '
       '(Polybius 3.41.5; Livy 21.26.4; Lazenby, Hannibal\'s War, p. 35; Goldsworthy p. 161); Pleiades (148128) has it only as a Barrington grid '
       'square; and the delta has built out since 218 BCE (Barrington Atlas Directory, Map 15, p. 219), so today\'s shore is not the ancient one. '
       'Left where it is, inside its own 10 km (Morgan, 6 Dec 2026, D-77 a).')
RTE = ('This leg {} at the Massaliot mouth, which the traced coast, not the sources, puts in water (see T2a-RC-01; Morgan, 6 Dec 2026, D-77 a).')
POSITIONS = ['T2a-RC-01', 'T2a-PS-03', 'T2a-PS-05']
ROUTES = {'RPW-T2a-RC-02': 'starts', 'RPW-T2a-PS-04': 'starts', 'RPW-T2a-PS-05': 'ends'}


def cols(ws): return {c.value: i + 1 for i, c in enumerate(ws[1]) if c.value}


def add(ws, C, idcol, rid, text):
    for i in range(2, ws.max_row + 1):
        if ws.cell(i, C[idcol]).value == rid:
            old = ws.cell(i, C['notes']).value or ''
            if MARK in old: return 0
            ws.cell(i, C['notes'], (old.rstrip() + ' ' + text).strip()); return 1
    raise SystemExit('not found: ' + rid)


wb = openpyxl.load_workbook(WB); n = 0
P = wb['Positions']; PC = cols(P)
for p in POSITIONS: n += add(P, PC, 'pos_id', p, POS)
R = wb['Routes']; RC = cols(R)
for r, w in ROUTES.items(): n += add(R, RC, 'route_id', r, RTE.format(w))
wb.save(WB); print('notes added: %d (of %d rows)' % (n, len(POSITIONS) + len(ROUTES)))
