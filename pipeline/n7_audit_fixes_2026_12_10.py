"""Fixes from the Opus audit of Hanno's position rows (pw1-sicily, N-7), made at Morgan's word on 10 Dec 2026. Safe to run any number of times:
each cell is found by its row id and written with the same value.

    python3 pipeline/n7_audit_fixes_2026_12_10.py

Run it after pipeline/n7_camera_2026_12_09.py if that script is ever run again: N-7's script writes the old text back.

Then: python3 tools/export_battles.py; python3 tools/build.py; python3 tools/export_battles.py --check; python3 tools/consistency_check.py.

What the audit found (claude/punic-wars-map-review-n7-outcome.md, "Opus audit"):
  - Lazenby and Goldsworthy agree that Hanno's army gathered at Heraclea Minoa. Lazenby (p. 57) takes it that the army from Africa landed at Lilybaeum;
    Goldsworthy (p. 79) names no port and never mentions Lilybaeum. The old note on M1a-HA-05 said Goldsworthy had "not Lilybaeum": he does not say so.
  - Diodorus 23.8.1 (Loeb p. 91) has Hanno set out from Lilybaeum with his whole army; no source says the army landed there. The march out of
    Lilybaeum is Lazenby p. 58, not p. 57. Rankov (in Hoyos, Companion, S201) p. 151 has the reinforcements come probably through Lilybaeum.
  - "To join Hanno" is Polybius's version (1.18.8); in Diodorus Hanno brings the army himself.
  - The track's origin point was about 40 m off the row's point.
No rating changes: M1a-HA-05 stays inferred, low; M1a-HA-01 stays stated, medium. The dates stay as they are (Morgan, 10 Dec 2026).
"""
import os
import openpyxl

D = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'data', 'WarMapper battle data')
W = os.path.join(D, 'Punic Wars.xlsx')
NOTE = "N-7 audit (10 Dec 2026, Opus audit; fixes at Morgan's word)."


def heads(ws):
    return {c.value: i + 1 for i, c in enumerate(ws[1]) if c.value}


def row_of(ws, H, key, val):
    r = next((r for r in range(2, ws.max_row + 1) if ws.cell(r, H[key]).value == val), None)
    assert r, (ws.title, val)
    return r


def main():
    wb = openpyxl.load_workbook(W)

    ws = wb['Positions']; H = heads(ws)
    r = row_of(ws, H, 'pos_id', 'M1a-HA-05')
    ws.cell(r, H['source_ids'], 'S196; S215; S214; S199; S186')
    ws.cell(r, H['notes'],
            'Inferred, low: the place of embarkation is not in any source read (Polybius 1.18.8; Diodorus 23.8.1; Lazenby p. 57; Goldsworthy p. 79). '
            "The date is the first day of PWE-06's window (1 Sep 262), the playback's ordering inside the year the sources give; Lazenby (p. 57) and "
            'Walbank (on 1.18.6) put the relief about November 262. Goldsworthy (p. 79, S199) has the shipped forces concentrated at Heraclea Minoa and '
            'names no landing port; Lazenby also has them concentrate at Heraclea Minoa (p. 58), after landing at Lilybaeum (p. 57). '
            "N-7 (9 Dec 2026, Sonnet): Morgan's map review N-7. " + NOTE)
    ws.cell(r, H['source_pages'],
            'S196 1.18.8; S215 23.8.1 (Loeb p. 89); S214 p. 57 (forces collected in Africa and shipped; no port of embarkation named); S199 p. 79')
    ws.cell(r, H['callout'],
            "Carthage ships fresh troops and elephants across to Sicily for Hanno's relief army (Polybius 1.18.8; Diodorus 23.8.1).")
    print('Positions: M1a-HA-05 (notes, source_ids, source_pages, callout)')

    r = row_of(ws, H, 'pos_id', 'M1a-HA-01')
    ws.cell(r, H['source_ids'], 'S215; S214; S201; S186')
    ws.cell(r, H['source_pages'], 'S215 23.8.1 (Loeb p. 91); S214 pp. 57-58; S201 p. 151')
    ws.cell(r, H['callout'],
            'Hanno marches out of Lilybaeum with his whole army (Diodorus 23.8.1). Lazenby (p. 57) takes it that the army from Africa landed there; '
            'Polybius names no port.')
    old = ws.cell(r, H['reviewer_notes']).value or ''
    if NOTE not in old:
        ws.cell(r, H['reviewer_notes'], (old + ' ' + NOTE).strip())
    print('Positions: M1a-HA-01 (source_ids, source_pages, callout)')

    ws = wb['Tracks']; H = heads(ws)
    r = next(r for r in range(2, ws.max_row + 1)
             if ws.cell(r, H['playback_id']).value == 'pw1-sicily' and ws.cell(r, H['track_id']).value == 'M1a-HA')
    ws.cell(r, H['origin_at'], '36.85306, 10.32306')
    print('Tracks: M1a-HA origin_at matched to M1a-HA-05')

    wb.save(W)


if __name__ == '__main__':
    main()
