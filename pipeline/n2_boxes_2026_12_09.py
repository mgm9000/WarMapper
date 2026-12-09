"""N-2 of Morgan's second map review of the Punic Wars (claude/punic-wars-map-review-round2-prompts.md), 9 Dec 2026: the info boxes.

Morgan's rules: a box shows from the beginning to the end of its event or movement; boxes never overlap so that text is blocked; a box never
covers a unit, a movement line or an objective; it sits on the side of what it describes; with no fight at sea it goes over idle water; any
long movement gets a box; a box stays up long enough to read. Measured first (tests/orientation/box_check.py). His answers (Step 0, 9 Dec):
"3 words/s, 4 s floor"; "Side by side; queue if no room"; "Slow the clock"; "Over 1 phase or 100 km".

What this script does (safe to run again; it finds rows by preset, playback and setting, and by pos_id, and overwrites only what it owns):
Sources and notes.xlsx, Playback presets (punic-wars):
  boxes.read.words_second 3, boxes.read.floor_seconds 4, boxes.read.wait_seconds 20, boxes.long.km 100, boxes.long.phases 1
Punic Wars.xlsx, Playback settings: removes mylae's boxes.engagement.seconds (11) and boxes.engagement.hold (false), set by N-10 as a stop-gap
  for the "ravens" box; the shared rule now does what they did (each box lasts its phase's event and is read under it).
Punic Wars.xlsx, Positions: a callout on each long move (over 100 km on an orientation) that has none, restating the row's own activity and
  place, no claim added (as R-12 did); `reviewer_notes` says so. The list is LONG below (found with tests/orientation/box_check.py's moves).
No position, route, rating, result or date changes.

Then: python3 tools/export_battles.py; python3 tools/build.py; python3 tools/export_battles.py --check; python3 tools/consistency_check.py."""
import json, os, re, sys, openpyxl
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = os.path.join(ROOT, 'data', 'WarMapper battle data')
WHY = ('Morgan, 9 Dec 2026 (N-2 of the second map review, the info boxes; Step 0: "3 words/s, 4 s floor", "Side by side; queue if no room", '
       '"Slow the clock", "Over 1 phase or 100 km"). Measured before with tests/orientation/box_check.py: boxes up a fixed 3 or 4 s whatever their '
       'length, overlapping each other and covering units and lines')
ROWS = [
    ('punic-wars', 'boxes.read.words_second', 3,
     'A box stays up until what it tells is over and it has been read at this many words a second; while it is up and not yet read the clock '
     'runs no faster than lets its event end as the reader finishes (a moment with no span holds the clock)'),
    ('punic-wars', 'boxes.read.floor_seconds', 4, 'The shortest a box stays up, however few its words'),
    ('punic-wars', 'boxes.read.wait_seconds', 20,
     'A box with no room beside a box already up waits (the clock holds at its start) until that box has been read and goes; after this many '
     'seconds it comes up where it can'),
    ('punic-wars', 'boxes.long.km', 100,
     'On an orientation a move longer than this on the ground shows its own words in a box from setting out to arriving'),
    ('punic-wars', 'boxes.long.phases', 1,
     'In a battle a move that takes longer than this many phases shows its row\'s words in a box from setting out to arriving'),
]
LONG = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'n2_long_moves.json')   # [pos_id, ...] written by --find


def clean(x):
    """A row's words for a box: no citations (a bracket with a number or an author in it, or one left open), no workbook ids."""
    x = (x or '').replace('(callout)', '').strip()
    x = re.sub(r'\s*\([^()]*(\d|Polybius|Livy|Appian|Diodorus|Zonaras|Lazenby|Goldsworthy|Plutarch|Walbank|Hoyos|Pleiades|S\d)[^()]*\)', '', x)
    if x.count('(') > x.count(')'): x = x[:x.rfind('(')]
    x = re.sub(r'\b(PW[A-Z]?-[\w-]+|T\d\w*-[\w-]+|S\d{2,3})\b', '', x)
    return re.sub(r'\s{2,}', ' ', x).strip(' ;,:.')


def presets():
    P = os.path.join(D, 'Sources and notes.xlsx'); wb = openpyxl.load_workbook(P); ws = wb['Playback presets']; C = {c.value: i + 1 for i, c in enumerate(ws[1])}
    for preset, key, val, what in ROWS:
        have = {(ws.cell(r, C['preset']).value, ws.cell(r, C['setting']).value): r for r in range(2, ws.max_row + 1)}
        r = have.get((preset, key))
        if r is None:
            mine = [x for (p, _), x in have.items() if p == preset]
            r = (max(mine) + 1) if mine else ws.max_row + 1; ws.insert_rows(r)
        for k, v in (('preset', preset), ('setting', key), ('value', val), ('what it does', what), ('why', WHY)): ws.cell(r, C[k], v)
        print('preset %s: %s = %s' % (preset, key, val))
    wb.save(P)


def war():
    P = os.path.join(D, 'Punic Wars.xlsx'); wb = openpyxl.load_workbook(P)
    ws = wb['Playback settings']; C = {c.value: i + 1 for i, c in enumerate(ws[1])}
    for r in range(ws.max_row, 1, -1):
        if ws.cell(r, C['playback_id']).value == 'mylae' and ws.cell(r, C['setting']).value in ('boxes.engagement.seconds', 'boxes.engagement.hold'):
            print('mylae: removed %s = %s' % (ws.cell(r, C['setting']).value, ws.cell(r, C['value']).value)); ws.delete_rows(r)
    ids = json.load(open(LONG)) if os.path.exists(LONG) else []
    ws = wb['Positions']; C = {c.value: i + 1 for i, c in enumerate(ws[1])}; n = 0
    for r in range(2, ws.max_row + 1):
        pid = ws.cell(r, C['pos_id']).value
        if pid not in ids: continue
        if ws.cell(r, C['callout']).value: continue
        act = clean(ws.cell(r, C['activity']).value); place = clean(ws.cell(r, C['place_description']).value)
        nm = place.split(' (')[0].split(',')[0].strip().lower()
        txt = act if (not place or nm in act.lower() or act.lower() in place.lower() or len(place) > 70) else '%s: %s' % (act, place)
        if not act: txt = place
        if not txt: continue
        ws.cell(r, C['callout'], txt[0].upper() + txt[1:] + '.')
        note = ws.cell(r, C['reviewer_notes']).value or ''
        add = 'N-2 (9 Dec 2026): callout added because the move is over 100 km (Morgan: any long movement gets a box); it restates the row\'s own activity and place, no claim added.'
        if add not in note: ws.cell(r, C['reviewer_notes'], (note + ' ' if note else '') + add)
        n += 1
    print('callouts written: %d' % n)
    wb.save(P)


if __name__ == '__main__':
    presets(); war()
