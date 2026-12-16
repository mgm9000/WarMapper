"""HIST 340 Greene chapter, Fix 14 (Opus, 16 Dec 2026): Cowpens opens wide with the other forces, zooms in, and gets a box of key events.

Morgan, 15 Dec 2026, 18:44 PT: "Start the battle of Cowpens zoomed out like the previous map, with the other units on the map. Then zoom in quickly to
Cowpens and begin the sequence." "Build info box on left hand side with key events."
Morgan, 16 Dec 2026, 06:20 PT, to the proposal (claude/greene-review5-fix14-proposal.md in the Project): "The 9 events are good."; Greene and Marion at
their last rows with "(31 Dec)", Leslie and the Winnsboro square left off: "Yes."; Tarleton's approach: "Speed it up. Potentially show him on the map already
showing a route line up to the point where he is in order to save time on the movement and have him closer to his destination, then only take 3 seconds or so
to view his approach."

Everything here is for the page opened from the chapter: rows of Chapter display and Chapter view lines only. No position is set or moved; no row of Positions,
Events, Units, Tracks or Playback settings is touched, so the standard cowpens page is byte for byte as it was.

1. Schemas: Chapter display "setting" takes views.opening and views.approach; views.from may be "events".
2. Chapter display: five rows for cowpens.
3. Chapter view lines: nine rows for cowpens, each tied to its event and to the position row its number stands beside.
Run once from the repository root; safe to run again.
"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import data_io

SN = 'Sources and notes'; REV = 'Revolutionary War'; CH = 'hist-340-greene'; PB = 'cowpens'
LU = 'greene-lead-up-1780'
OPENING = {
    'fit': [-83.0, 31.75, -77.7, 35.95],   # the lead-up's View 4 window (its stepper.4.fit), so the map does not jump between the two pages
    'forces': [   # corps: the size marks of Fix 13 (D-292, D-293); sc-orientation still draws both with a dot (D-299, open)
        {'page': 'sc-orientation', 'track': 'SC-M8-US', 'row': 'SC-M8-US-06', 'label': 'Morgan', 'field': True, 'echelon': 'corps'},
        {'page': 'sc-orientation', 'track': 'SC-M8b-CR', 'row': 'SC-M8b-CR-02', 'label': 'Tarleton', 'field': True, 'echelon': 'corps'},
        {'page': 'greene-carolina-campaign', 'track': 'GC-CW', 'row': 'GC-CW-01', 'label': 'Cornwallis'},
        {'page': LU, 'track': 'GL-GR4', 'row': 'GL-SA-05', 'label': 'Greene (31 Dec)'},
        {'page': LU, 'track': 'GL-MA', 'row': 'GL-MA-03', 'label': 'Marion (31 Dec)'}],
    'posts': [
        {'page': LU, 'place': 'GLP19', 'flag': True}, {'page': LU, 'place': 'GLP23', 'flag': True}, {'page': LU, 'place': 'GLP17', 'flag': True},
        {'page': LU, 'place': 'GLP20'}, {'page': LU, 'place': 'GLP21'}, {'page': LU, 'place': 'GLP18'}, {'page': LU, 'place': 'GLP31'}]}
EACH = [{'from': '1781-01-17T06:00', 'fit': [-81.8184, 35.1304, -81.8047, 35.1381]},
        {'from': '1781-01-17T07:57', 'fit': [-81.8204, 35.1222, -81.7860, 35.1381]}]
APPROACH = {'track': 'C-BR-TARL', 'row': 'CP138', 'with': ['C-BR-OGIL'], 'from': '1781-01-17T06:40', 'to': '1781-01-17T06:48', 'seconds': 3, 'wait_seconds': 0.5,
            'deploy_until': '1781-01-17T06:58', 'deploy_seconds': 5}   # the last two: the six 2.5 s stops go and the column opens into line in one movement (Morgan, 16 Dec, 10:16 PT; delete the two to put the stops back)
DISPLAY = [
    ('views.from', 'events', 'Fix 14, 16 Dec 2026 (D-301; Morgan, 15 Dec: "Build info box on left hand side with key events"): from the chapter the battle has one box of numbered key events; the clock, the time bar and the standard page are unchanged'),
    ('views.all', {'hold_seconds': 2, 'zoom_seconds': 3, 'move_seconds': 2.5}, 'Fix 14 (D-303): the wide opening stands 2 s, the zoom is one eased move of 3 s, and the camera moves once more, before the pursuit; the clock waits for each'),
    ('views.each', EACH, 'Fix 14 (D-303): the ground of each stretch, from where the units stand during it: the field to 07:57, then the field and the road to row CP37'),
    ('views.opening', OPENING, 'Fix 14 (D-302; Morgan, 15 Dec: "zoomed out like the previous map, with the other units on the map"; 16 Dec: "Yes."): each force at a row already in the data; Greene and Marion have no row on 17 Jan and stand at their last, dated in the label; Leslie and Winnsboro left off'),
    ('views.approach', APPROACH, 'Fix 14 (D-304; Morgan, 16 Dec: "Speed it up ... only take 3 seconds or so to view his approach"): Tarleton comes on at 06:48 where his own rows put him, with the road behind him drawn; deploy_until and deploy_seconds (D-305; Morgan, 16 Dec: "remove the stops per your recommendation. Smooth deployment of Tarleton\'s units"): his column opens into line in one movement, without the six 2.5 s stops')]
LINES = [   # n, event, the row its number stands beside, the line (approved word for word)
    (1, 'CE01', 'CP01', '**Morgan forms** three lines, with his cavalry in reserve.'),
    (2, 'CE03', 'CP61', '**Tarleton deploys** in one line, with a reserve behind it.'),
    (3, 'CE05', 'CP62', '**The British advance** about sunrise, their two guns firing.'),
    (4, 'CE07', 'CP10', "**The militia volleys:** Pickens's men fire by regiments."),
    (5, 'CE08', 'CP33', '**The militia withdraw;** dragoons chase them and are driven back.'),
    (6, 'CE10', 'CP24', "**Howard's line falls back** in good order after an order goes wrong."),
    (7, 'CE11', 'CP65', "**Volley and bayonet:** Howard's line turns, fires and charges."),
    (8, 'CE12', 'CP104', '**Double envelopment:** cavalry and militia close round both flanks.'),
    (9, 'CE14', 'CP37', '**Pursuit:** Tarleton gets away; Morgan counts over 500 prisoners.')]


def schema():
    p = os.path.join(data_io.schema_dir(), 'Chapter display.csv'); rows = data_io.read_file(p)
    for r in rows:
        if r[0] != 'setting': continue
        have = [x.strip() for x in r[3].split(';')]
        for w in ('views.opening', 'views.approach'):
            if w not in have: have.insert(have.index('views.each') + 1 + (w == 'views.approach'), w)
        r[3] = '; '.join(have)
    data_io.write_file(p, rows)
    p = os.path.join(data_io.schema_dir(), 'Chapter view lines.csv'); rows = data_io.read_file(p)
    add = 'with views.from events (Fix 14, 16 Dec 2026), 1'
    for r in rows:
        if r[0] == 'view' and add not in r[5]: r[5] += '; ' + add
    data_io.write_file(p, rows); data_io._schema.clear(); data_io._tables.clear()


def main():
    schema()
    D = data_io.table(SN, 'Chapter display'); V = data_io.table(SN, 'Chapter view lines'); E = data_io.table(REV, 'Events')
    for s, v, why in DISPLAY:
        v = v if isinstance(v, str) else json.dumps(v); key = (CH, PB, s)
        if D.has(key): D.set(key, value=v, why=why)
        else: D.add({'chapter_id': CH, 'playback_id': PB, 'setting': s, 'value': v, 'why': why})
    for n, ev, row, text in LINES:
        r = {'number': n, 'kind': 'line', 'text': text, 'tie': '%s; %s' % (ev, row), 'source_ids': E.get(ev)['source_ids'],
             'how written': 'Proposed by Claude (Opus), Fix 14, 15 Dec 2026; approved as proposed by Morgan, 16 Dec 2026 (D-301)', 'notes': 'Written from %s' % ev}
        key = (CH, PB, 1, n)
        if V.has(key): V.set(key, r)
        else: V.add(dict(r, chapter_id=CH, playback_id=PB, view=1, order=n))
    data_io.save(); print('Fix 14 rows: %d display settings, %d lines' % (len(DISPLAY), len(LINES)))


if __name__ == '__main__': main()
