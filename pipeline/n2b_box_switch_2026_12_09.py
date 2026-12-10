"""N-2b of Morgan's second map review (claude/punic-wars-n2b-box-switch-prompt.md), 9 Dec 2026: a reader's switch for the info boxes.

Since N-2 (SR-66) every Punic info box stays up until it has been read, and the clock waits for it: the twenty pages play 44 per cent longer
(D-107). Morgan's answers (Step 0, 9 Dec): the switch on every war's pages (the preset `all`); the choice carried to the next page by the Next and
Back links (no browser storage); the default Full on a desktop and Headlines on a phone; the label "Info boxes: Full / Headlines / Off".

What this script does (safe to run again: it finds the row by preset and setting and overwrites only what it owns):
Sources and notes.xlsx, Playback presets: `all` boxes.switch = true.
A page shows the switch only where it has boxes to switch (a lifecycle, or an orientation's stops); elsewhere the row does nothing.
No position, route, rating, result or date changes.

Then: python3 tools/export_battles.py; python3 tools/build.py; python3 tools/export_battles.py --check; python3 tools/consistency_check.py."""
import os, openpyxl
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = os.path.join(ROOT, 'data', 'WarMapper battle data')
WHY = ('Morgan, 9 Dec 2026 (N-2b, D-107; Step 0: every war\'s pages; the choice carried by the Next and Back links; Headlines on a phone, '
       'Full on a desktop; "Info boxes: Full / Headlines / Off"). Since N-2 the Punic pages play 44% longer because the clock waits for each box to be read')
ROWS = [
    ('all', 'boxes.switch', True,
     'Shows "Info boxes: Full / Headlines / Off" in Battle options on a page that has info boxes. Full: as built. Headlines: each box in its short form, '
     'read in the floor alone (boxes.read.floor_seconds, where set). Off: no box and no stop bubble on the map, and the clock never waits for one; '
     'the pane still tells every event. The page\'s link carries the choice (boxes=full|short|off) when it is not the default (Full; Headlines on a phone), '
     'and so do the Next and Back links'),
]


def presets():
    P = os.path.join(D, 'Sources and notes.xlsx'); wb = openpyxl.load_workbook(P); ws = wb['Playback presets']; C = {c.value: i + 1 for i, c in enumerate(ws[1])}
    for preset, key, val, what in ROWS:
        have = {(ws.cell(r, C['preset']).value, ws.cell(r, C['setting']).value): r for r in range(2, ws.max_row + 1)}
        r = have.get((preset, key))
        if r is None:
            mine = [x for (p, _), x in have.items() if p == preset]
            r = (max(mine) + 1) if mine else ws.max_row + 1; ws.insert_rows(r)
        for k, v in (('preset', preset), ('setting', key), ('value', val), ('what it does', what), ('why', WHY)): ws.cell(r, C[k], v)
        print('preset %s: %s = %s (row %d)' % (preset, key, val, r))
    wb.save(P)


if __name__ == '__main__':
    presets()
