"""N-10 item 4 (claude/punic-wars-map-review-round2-prompts.md): `mylae`, the engagement boxes ("The ravens...") last their phase.
Safe to run any number of times: rows are found by id; cells are set to the same values each time.

  python3 pipeline/punic_n10_mylae_box_2026_12_08.py
  python3 tools/export_battles.py && python3 tools/build.py

Timed on the page at 1440 x 900 (8 Dec 2026): each of the four phases plays about 17 s; the engagement box stood about 4.1 to 4.6 s, held the
clock, and came down where the phase's moves began; the fight played after it. The cause is the player's, not the page's: a box is a fixed
number of seconds of wall-clock time (boxes.engagement.seconds) that holds the clock when it comes up, and the phase's moves start after it
(rules.phase_moves "start"), so it is not tied to its event's span. Not changed here (N-10: no change to app/player.js; written for N-2).
This page's settings only: the box lasts 11 s (with its 0.4 s and 0.5 s fades, 11.9 s: the phase is about 12 s of play once the box no longer holds the clock; at 16 s the box ran 4 s into the next phase and two were up together) and does not hold the clock, so the engagement plays under it. The setting is per kind of box
(`engagement`), so it covers all four phase boxes on this page. Only `mylae` changes; no data row, rating or source.
"""
import os, openpyxl
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W = os.path.join(ROOT, 'data', 'WarMapper battle data', 'Punic Wars.xlsx')
PB = 'mylae'
WHY = "Morgan's map review (N-10, 8 Dec 2026): the Mylae 'ravens' box"
ROWS = [('boxes.engagement.seconds', 11,
         "An engagement box stays up for this long as its phase plays (the phase is about 12 s of play on this page once the box does not hold the clock), so it lasts from the start of its event to the end with the fight playing under it. The preset's 4 s held the clock and came down where the moves began"),
        ('boxes.engagement.hold', False,
         "Whether the clock waits while the engagement box is up; off here, so the fight plays under the box")]


def main():
    wb = openpyxl.load_workbook(W)
    ws = wb['Playback settings']; H = {c.value: i + 1 for i, c in enumerate(ws[1]) if c.value}
    for key, val, what in ROWS:
        r = next((x for x in range(2, ws.max_row + 1) if ws.cell(x, H['playback_id']).value == PB and ws.cell(x, H['setting']).value == key), None)
        if r is None:
            r = max(x for x in range(2, ws.max_row + 1) if ws.cell(x, H['playback_id']).value == PB) + 1; ws.insert_rows(r)
            ws.cell(r, H['playback_id']).value = PB; ws.cell(r, H['setting']).value = key
        ws.cell(r, H['value']).value = val; ws.cell(r, H['what it does']).value = what; ws.cell(r, H['why']).value = WHY
        print('Playback settings: %s %s = %s' % (PB, key, val))
    wb.save(W)


if __name__ == '__main__':
    main()
