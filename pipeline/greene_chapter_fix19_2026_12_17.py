"""HIST 340 Greene chapter, Fix 19 (Opus, 17 Dec 2026): Guilford Courthouse, opened from the chapter, plays like Cowpens.

Morgan, 16 Dec 2026, 21:14 PT: "Both of these maps should play like Cowpens and Greene's campaign in the Carolinas. Playback speed, smoothness, and left
hand side info box with numbers corresponding to key events on the map." The nine lines are approved by his starting the prompt
(claude/hist-340-greene-guilford-sc1781-prompt.md in the Project, Part 2, A).

Everything here is for the page opened from the chapter: rows of Chapter display and Chapter view lines only. No position is set or moved; no row of
Positions, Events, Units, Tracks or Playback settings is touched, so the standard guilford-courthouse page is byte for byte as it was.

1. Schema: Chapter display "setting" takes views.deploy, views.close and views.pace.
2. Chapter display: seven rows for guilford-courthouse.
3. Chapter view lines: nine rows, each tied to its event and to the position row its number stands beside.
Run once from the repository root; safe to run again.
"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import data_io

SN = 'Sources and notes'; REV = 'Revolutionary War'; CH = 'hist-340-greene'; PB = 'guilford-courthouse'
CAMP = 'greene-carolina-campaign'
OPENING = {'fit': [-80.11, 35.94, -79.33, 36.43], 'forces': [
    {'page': CAMP, 'track': 'GC-GR', 'row': 'GC-GR-13', 'label': 'Greene', 'field': True},
    {'page': CAMP, 'track': 'GC-CW', 'row': 'GC-CW-18', 'label': 'Cornwallis', 'field': True}]}
EACH = [{'from': '1781-03-15T08:00', 'fit': [-79.9035, 36.0850, -79.8310, 36.1370]},
        {'from': '1781-03-15T10:12', 'fit': [-79.8610, 36.1230, -79.8325, 36.1397]},
        {'from': '1781-03-15T16:05', 'fit': [-80.02, 35.5, -78.88, 36.36]}]
ALL = {'hold_seconds': 2, 'zoom_seconds': 3, 'move_seconds': 2.5, 'glide': True, 'edge': True, 'tight': True}
DEPLOY = [{'track': 'G-US-ARMY', 'row': 'GP01', 'from': '1781-03-15T10:15', 'until': '1781-03-15T10:45'},
          {'track': 'G-BR-ARMY', 'row': 'GP102', 'with': ['G-BR-23', 'G-BR-JAG', 'G-BR-GLI', 'G-BR-TARL'], 'from': '1781-03-15T12:34', 'until': '1781-03-15T12:44'}]
CLOSE = {'track': 'G-US-COLUMN', 'with': ['G-US-1MD', 'G-US-WASH', 'G-US-HAWES', 'G-US-HQ', 'G-US-GREEN', 'G-US-LEEC', 'G-US-LEEI'], 'minutes': 5}
PACE = [{'from': '1781-03-15T' + a, 'rate': r} for a, r in (('08:00', 6), ('08:22', 3.5), ('09:34', 6), ('10:12', 4), ('11:15', 15), ('11:48', 5), ('12:12', 3), ('12:30', 2), ('12:44', 2.4), ('15:50', 2), ('15:57', 1.5))]
DISPLAY = [
    ('views.from', 'events', 'Fix 19, 17 Dec 2026 (D-333; Morgan, 16 Dec: "left hand side info box with numbers corresponding to key events on the map"): from the chapter the battle has one box of nine numbered key events, as Cowpens; the standard page is unchanged'),
    ('views.all', ALL, 'Fix 19 (D-335): the opening stands 2 s, the zoom is one eased move of 3 s, a later camera move 2.5 s; the clock waits for each. glide (D-339): no jump and no stop when a symbol makes room or a unit leaves its column. edge (D-339): a force on the road behind the box fades out at its edge. tight (D-333): the two-row title fits at 16 px'),
    ('views.each', EACH, 'Fix 19 (D-335): the ground of each stretch, from where the units stand during it: New Garden to the courthouse; from 10:12 the battlefield, before the army opens into its lines; from 16:05 the ground of playback.after (Greene\'s retreat, the march to Wilmington), a little wider to the east beside the box'),
    ('views.opening', OPENING, 'Fix 19 (D-334): the window and the two forces as the campaign page leaves them (its leg 6, rows GC-GR-13 and GC-CW-18); no other force has a row on 15 March, so none is drawn'),
    ('views.deploy', DEPLOY, 'Fix 19 (D-337; as D-305, "Smooth deployment"): Greene\'s army opens into its three lines, and Cornwallis\'s column into his, each in one eased move with no stop; the 23rd, the jaegers, the Guards light infantry and Tarleton have earlier rows at New Garden and slide from where they stand on the road'),
    ('views.close', CLOSE, 'Fix 19 (D-338): the units that go off with Greene close into his column, each in one eased move, in place of six stops of 2.6 s. Campbell\'s riflemen are not among them: their last row is the fight in the south, a mile off, and they fade there'),
    ('views.pace', PACE, 'Fix 19 (D-336): minutes of the clock a second. 2.4 from 12:44: 2.5 is the most that leaves 2 s between numbers 7 and 8 (15:02, 15:07); slower where bodies ride fast, faster while the British are on the road out of the window')]
LINES = [   # n, event, the row its number stands beside, the line (approved by Morgan word for word)
    (1, 'GCE03', 'GP22', "**New Garden:** Lee fights Tarleton's advance guard, then draws off."),
    (2, 'GCE05', 'GP12', '**Greene forms three lines:** two of militia, then the Continentals.'),
    (3, 'GCE06', 'GP210', '**The British deploy** astride the road as the guns trade fire.'),
    (4, 'GCE07', 'GP161', '**The first line** fires, then breaks; most of the militia run.'),
    (5, 'GCE09', 'GP09', '**The second line:** Virginia militia hold in the woods, then break.'),
    (6, 'GCE11', 'GP143', '**Webster attacks the third line** and is thrown back, mortally wounded.'),
    (7, 'GCE12', 'GP193', '**The Guards break the 2nd Maryland;** Greene orders the retreat.'),
    (8, 'GCE13', 'GP60', '**Counterattack:** Washington and the 1st Maryland drive back the Guards.'),
    (9, 'GCE15', 'GP77', '**Greene retreats** in good order, but leaves his four guns.')]


def schema():
    p = os.path.join(data_io.schema_dir(), 'Chapter display.csv'); rows = data_io.read_file(p)
    for r in rows:
        if r[0] != 'setting': continue
        have = [x.strip() for x in r[3].split(';')]
        for w, after in (('views.deploy', 'views.approach'), ('views.close', 'views.deploy'), ('views.pace', 'views.close')):
            if w not in have: have.insert(have.index(after) + 1, w)
        r[3] = '; '.join(have)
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
             'how written': 'Proposed by Claude (Opus), 16 Dec 2026; approved by Morgan by starting the Fix 19 prompt, 17 Dec 2026 (D-333)', 'notes': 'Written from %s' % ev}
        key = (CH, PB, 1, n)
        if V.has(key): V.set(key, r)
        else: V.add(dict(r, chapter_id=CH, playback_id=PB, view=1, order=n))
    data_io.save(); print('Fix 19 rows: %d display settings, %d lines' % (len(DISPLAY), len(LINES)))


if __name__ == '__main__': main()
