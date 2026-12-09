"""N-10 item 3 (claude/punic-wars-map-review-round2-prompts.md): `metaurus`, phase 7 "The camp taken" folded into phase 6.
Safe to run any number of times: rows are found by id; cells are set to the same values each time.

  python3 pipeline/punic_n10_metaurus_fold_2026_12_08.py
  python3 tools/export_battles.py && python3 tools/build.py

Morgan's word (8 Dec 2026, N-10, after the report on phase 7): "Fold into phase 6". C-12 (6 Dec 2026) had added phase 7 (PH-PW-ME7) at his
earlier word for a short seventh phase holding the result box. Now:
  - PH-PW-ME6 takes phase 7's text and basis; PH-PW-ME7 is removed (the clock goes back to six phases of an hour: time_end 06:00);
  - every position that ran to phase 7 (PW-ME22, 23, 35, 36, 37, 40) now runs to phase 6; PW-ME42 (the Roman right goes up into the camp) and
    PW-ME43 (the Gauls in it) now belong to phase 6;
  - the result event PWE-ME7 (its box) now comes in phase 6, with its text and rows unchanged.
No source is added or removed, no rating or coordinate changes. Only `metaurus` changes.
"""
import os, openpyxl
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W = os.path.join(ROOT, 'data', 'WarMapper battle data', 'Punic Wars.xlsx')
P6, P7 = 'PH-PW-ME6', 'PH-PW-ME7'
WHO = "N-10 (8 Dec 2026): phase 7 folded into phase 6 at Morgan's word."


def main():
    wb = openpyxl.load_workbook(W)

    def heads(ws): return {c.value: i + 1 for i, c in enumerate(ws[1]) if c.value}

    def find(ws, H, key, val):
        return next((r for r in range(2, ws.max_row + 1) if ws.cell(r, H[key]).value == val), None)

    def add(cell_val, add_text):
        v = cell_val or ''
        return v if add_text.strip() in v else (v + ' ' + add_text.strip()).strip()

    ws = wb['Phases']; H = heads(ws)
    r6 = find(ws, H, 'phase_id', P6); r7 = find(ws, H, 'phase_id', P7)
    if r7 is not None:   # first run: carry the camp's text and sources into phase 6, then drop phase 7
        t7, b7, s7 = ws.cell(r7, H['text']).value, ws.cell(r7, H['basis']).value, ws.cell(r7, H['source_ids']).value
        ws.cell(r6, H['text']).value = add(ws.cell(r6, H['text']).value, t7)
        ws.cell(r6, H['basis']).value = add(ws.cell(r6, H['basis']).value, b7)
        have = [s.strip() for s in (ws.cell(r6, H['source_ids']).value or '').split(';') if s.strip()]
        for s in [x.strip() for x in (s7 or '').split(';') if x.strip()]:
            if s not in have: have.append(s)
        ws.cell(r6, H['source_ids']).value = '; '.join(have)
        ws.cell(r6, H['notes']).value = add(ws.cell(r6, H['notes']).value, WHO)
        ws.delete_rows(r7)
    print('Phases: PH-PW-ME7 into PH-PW-ME6; ME7 rows left: %s' % (find(ws, H, 'phase_id', P7) is not None))

    ws = wb['Positions']; H = heads(ws); n = 0
    for r in range(2, ws.max_row + 1):
        if ws.cell(r, H['battle_id']).value != 'METAURUS': continue
        hit = False
        for col in ('phase_from', 'phase_to'):
            if ws.cell(r, H[col]).value == P7: ws.cell(r, H[col]).value = P6; hit = True
        if hit:
            n += 1; ws.cell(r, H['reviewer_notes']).value = add(ws.cell(r, H['reviewer_notes']).value, WHO)
    print('Positions: %d rows moved from phase 7 to phase 6' % n)

    ws = wb['Events']; H = heads(ws)
    r = find(ws, H, 'event_id', 'PWE-ME7'); ws.cell(r, H['phase_from']).value = P6
    ws.cell(r, H['notes']).value = add(ws.cell(r, H['notes']).value, WHO)
    print('Events: PWE-ME7 in phase 6')

    ws = wb['Playbacks']; H = heads(ws); r = find(ws, H, 'playback_id', 'metaurus')
    ws.cell(r, H['time_end']).value = '-0206-06-22 06:00'
    ws.cell(r, H['opening_text']).value = ws.cell(r, H['opening_text']).value.replace('told in seven phases', 'told in six phases')
    print('Playbacks: metaurus time_end 06:00, six phases')
    wb.save(W)


if __name__ == '__main__':
    main()
