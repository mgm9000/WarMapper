"""C-2 of Morgan's map review of Chapter 2 (claude/punic-wars-map-review-ch2-prompts.md; issues ME5, TT7, HM5), 5 Dec 2026.

Morgan's answers (5 Dec 2026, about 16:50 PT), each shown first as a picture of the page now and as proposed:
- SR-59, a box sits on the side it is about (ME5): "Yes, Punic Wars".
- SR-60, the next page's battle shows as "battle ahead", with no winner (TT7): "Yes, every war" (the nine Punic marks and South Carolina's two).
- SR-61, a march may keep its trail (HM5): "Approve, Punic Wars"; set on Hannibal's track (T2a-HA) in C-4, not here.

What this script does (safe to run again; it finds rows by id and overwrites only the cells it owns):
1. Sources and notes.xlsx, Playback presets, preset `punic-wars`: boxes.side (on), trails.keep_allowed (on).
2. Punic Wars.xlsx: new columns Clashes `ahead`, Events `box_side`, Tracks `trail_keep_from` and `trail_keep_until` (left empty: C-4 sets
   Hannibal's). `ahead` = yes on the nine bridge marks; `box_side` = CAR on PWE-ME6 ("Hasdrubal falls", whose rows are of both sides).
3. Revolutionary War.xlsx: new column Clashes `ahead`; yes on SCC39 (Cowpens, at the end of sc-orientation) and CGC09 (Guilford Court House, at
   the end of greene-carolina-campaign).
No position, route, rating, result, date or text changes; `won_by` stays on every row (the next page's battle still has its winner on record).

Then: python3 tools/export_battles.py; python3 tools/build.py; python3 tools/export_battles.py --check; python3 tools/consistency_check.py."""
import os, openpyxl
D = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'data', 'WarMapper battle data')
WHY = 'Morgan, 5 Dec 2026 (C-2 of the Chapter 2 review, ME5 and HM5): "Yes, Punic Wars"; "Approve, Punic Wars"'
PUNIC = [
    ('boxes.side', True, 'A box about one side (a force retreats, breaks, leaves, joins or arrives; a phase whose rows are all one side\'s, or whose '
                         'event names its box_side) is set on that side\'s side of the line between the two sides\' forces near it (SR-59)'),
    ('trails.keep_allowed', True, 'A track may keep its march line at full strength from trail_keep_from until trail_keep_until, then fade as usual (SR-61)'),
]
AHEAD = {'Punic Wars.xlsx': ['B1', 'B2', 'B3', 'B4-2a', 'B9-2c1', 'B5-2c2', 'B6-2f', 'B7-2h', 'B8-3a'], 'Revolutionary War.xlsx': ['SCC39', 'CGC09']}
BOX_SIDE = {'PWE-ME6': 'CAR'}


def cols(ws, names):
    H = {c.value: i + 1 for i, c in enumerate(ws[1]) if c.value}
    for n in names:
        if n not in H: H[n] = ws.max_column + 1; ws.cell(1, H[n], n); print('%s: column %s added' % (ws.title, n))
    return H


P = os.path.join(D, 'Sources and notes.xlsx'); wb = openpyxl.load_workbook(P); ws = wb['Playback presets']; C = {c.value: i + 1 for i, c in enumerate(ws[1])}
for key, val, what in PUNIC:
    have = {(ws.cell(r, C['preset']).value, ws.cell(r, C['setting']).value): r for r in range(2, ws.max_row + 1)}
    r = have.get(('punic-wars', key))
    if r is None: r = max(x for (p, _), x in have.items() if p == 'punic-wars') + 1; ws.insert_rows(r)
    for k, v in (('preset', 'punic-wars'), ('setting', key), ('value', val), ('what it does', what), ('why', WHY)): ws.cell(r, C[k], v)
    print('preset punic-wars: %s = %s' % (key, val))
wb.save(P)

for book, ids in AHEAD.items():
    W = os.path.join(D, book); wb = openpyxl.load_workbook(W)
    S = wb['Clashes']; H = cols(S, ['ahead']); left = set(ids)
    for r in range(2, S.max_row + 1):
        cid = S.cell(r, H['clash_id']).value
        if cid in left: S.cell(r, H['ahead'], 'yes'); left.discard(cid); print('%s Clashes %s: ahead = yes' % (book, cid))
    assert not left, '%s: clashes not found: %s' % (book, sorted(left))
    if book == 'Punic Wars.xlsx':
        E = wb['Events']; HE = cols(E, ['box_side']); todo = dict(BOX_SIDE)
        for r in range(2, E.max_row + 1):
            eid = E.cell(r, HE['event_id']).value
            if eid in todo: E.cell(r, HE['box_side'], todo.pop(eid)); print('Events %s: box_side = %s' % (eid, BOX_SIDE[eid]))
        assert not todo, 'events not found: %s' % sorted(todo)
        cols(wb['Tracks'], ['trail_keep_from', 'trail_keep_until'])
    wb.save(W)
