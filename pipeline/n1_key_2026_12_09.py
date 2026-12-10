"""N-1 of Morgan's second map review of the Punic Wars (claude/punic-wars-map-review-round2-prompts.md), 9 Dec 2026: one standard key, and
a forward line of troops (FLOT).

Morgan's list ("WarMapper Wide" and pw1-sicily): a standard legend, expandable and collapsible; NATO-standard unit symbols; battle icons by
side; icons for occupied cities; advance and retreat lines; a FLOT; the exceptions that are not NATO symbols (galleys, elephants, ships lost
in a storm); renames ("A fleet" to the galley label, "Aboard ship, at sea" to "Armies aboard ship", "A retreat" to "Retreat"); "Battle
Ahead" left out of the key.
Measured first (Part A, claude/punic-wars-n1-key-part-a.md, on main a9fca87): a collapsible key already stood on all 20 Punic pages; the
battle icons, the third side, the town holders (Control places, Control) and NATO-style unit frames were already drawn; the key named few
of them.
His answers (Step 0, 9 Dec 2026): Punic pages first; the simpler NATO set; "War galleys"; keep the black triangle for the third side; town
holders back in the key; the FLOT worked out from the lines; the "Comes in" line kept and named in the key; unit marks, route lines, the
exceptions, the dagger and the boxes all keyed.

What this script does (safe to run again: rows are found by preset and setting):
Sources and notes.xlsx, Playback presets (punic-wars):
  key.standard True   SR-70: the standard key (stdKeyHtml in app/player.js) on the chapter maps and the phase-clock battles
  flot.on True        SR-70: a front line worked out midway between two sides' facing lines, on the phase-clock battles
  flot.gap_m 1200     the most metres between the two facing edges for a front line to be drawn there
  flot.strips 14      the strips across the way from one army to the other in which the facing edges are taken
No other data changes. No rating changes.

Then: python3 tools/export_battles.py; python3 tools/build.py; python3 tools/export_battles.py --check; python3 tools/consistency_check.py."""
import os, openpyxl
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = os.path.join(ROOT, 'data', 'WarMapper battle data')
WHY = ('Morgan, 9 Dec 2026 (N-1 of the second map review, the key; Step 0: Punic pages first, the simpler NATO set, "War galleys", town '
       'holders back in the key, the FLOT worked out, every symbol the page draws keyed, "Battle Ahead" left out)')
PRESETS = [
    ('punic-wars', 'key.standard', True,
     'SR-70: the standard key, in groups (battles, towns, forces, lines, other), a small picture and a word for each thing the page draws, '
     'only the rows the page uses; closed on a phone and open on a desktop, remembered for the visit only'),
    ('punic-wars', 'flot.on', True,
     'SR-70: on a phase-clock battle, a front line (FLOT) is drawn midway between two sides\' lines where they face each other; worked out '
     'from the drawn positions, not from a source'),
    ('punic-wars', 'flot.gap_m', 1200, 'SR-70: the most metres between the two facing edges for a front line to be drawn there'),
    ('punic-wars', 'flot.strips', 14, 'SR-70: how many strips, across the way from one army to the other, the facing edges are taken in'),
]


def presets():
    P = os.path.join(D, 'Sources and notes.xlsx'); wb = openpyxl.load_workbook(P); ws = wb['Playback presets']; C = {c.value: i + 1 for i, c in enumerate(ws[1])}
    for preset, key, val, what in PRESETS:
        have = {(ws.cell(r, C['preset']).value, ws.cell(r, C['setting']).value): r for r in range(2, ws.max_row + 1)}
        r = have.get((preset, key))
        if r is None:
            mine = [x for (p, _), x in have.items() if p == preset]
            r = (max(mine) + 1) if mine else ws.max_row + 1; ws.insert_rows(r)
        for k, v in (('preset', preset), ('setting', key), ('value', val), ('what it does', what), ('why', WHY)): ws.cell(r, C[k], v)
        print('preset %s: %s = %s' % (preset, key, val))
    wb.save(P)


if __name__ == '__main__':
    presets()
