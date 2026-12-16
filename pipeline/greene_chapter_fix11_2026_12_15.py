"""HIST 340 Greene chapter, Fix 11 (Opus, 15 Dec 2026): a draft view of the campaign, one fading box a leg, from the chapter only.

Morgan, 15 Dec 2026, 07:54 PT: "There is far too much delay between each movement." "Instead of having individual info boxes, build a draft view
that is similar to this map [the lead-up]: major events are identified by #s and an info box on the left hand side describes the events briefly.
Show the consolidated info box for 3 seconds after the last event, fade out the info box, then transition to the new info box for the next section."
Morgan's answers, 15 Dec 2026 (AskUserQuestion, after claude/greene-review4-fix11-proposal.md in the Project): the 28 major events and their
wording as proposed; route A (a chapter layer: the standard page and its battle file unchanged); the page's own pace (SR-65); the lead-up's leg bar.

Run once from the repository root:
    python3 pipeline/greene_chapter_fix11_2026_12_15.py
Safe to run again: it writes the schema lines that are not there yet, sets the chapter's display rows to their values, removes the two reading-time
rows of the campaign, and writes the Chapter view lines rows of the campaign afresh. Chapter sheets and schema only: no row of any war's sheets
and no position, method, confidence or precision_m is touched.
"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import data_io

S = 'Sources and notes'; CH = 'hist-340-greene'; CAMP = 'greene-carolina-campaign'
HOW = 'Proposed by Claude (Opus), Fix 11, 15 Dec 2026; approved as proposed by Morgan, 15 Dec 2026 (D-266)'

# ---- the schema: a new sheet, three new Chapter display settings, the new view options
SCHEMA = [['column', 'type', 'required', 'allowed values', 'points to', 'notes'],
          ['chapter_id', 'text', 'yes', '', 'Chapters.chapter_id', ''],
          ['playback_id', 'text', 'yes', '', 'Playbacks.playback_id', 'the page shown in views from the chapter (Chapter display views.from)'],
          ['view', 'number', 'yes', '', '', "the view: with views.from legs, the Nth of the page's Summaries rows of kind leg"],
          ['order', 'number', 'yes', '', '', "the line's place in the box"],
          ['number', 'number', '', '', '', 'the number shown in the box and beside its mark on the map; blank: no number and no mark'],
          ['kind', 'text', 'yes', 'line; heading; rule; group', '', 'as View lines'],
          ['text', 'text', 'yes', '', '', 'what the box says; **words** between two pairs of stars are bold'],
          ['tie', 'text', '', '', 'Clashes.clash_id or Events.event_id or Positions.pos_id (list)', 'what the number stands beside, as View lines; also place:<place id> (Control places), beside a place\'s mark, with `at`'],
          ['at', 'date', '', '', '', "when the line becomes the current one, where that is not its tie's moment"],
          ['source_ids', 'text', '', '', 'Sources.source_id (in text)', 'required but on a heading'],
          ['how written', 'text', '', '', '', ''],
          ['notes', 'text', '', '', '', '']]
SETTINGS = [('stepper.N.pace', 'true/false', "view N, with steady and no seconds: the fastest force on the move crosses the screen at the page's own speed, orientation.march_px_second (SR-65; Fix 11, 15 Dec 2026)"),
            ('stepper.N.space_seconds', 'number', 'view N, with steady: each numbered line comes on at least this long after the one before; the time comes from the waits between them (the clock runs through them); only with no wait between does the clock hold (Fix 11: 2, D-222)'),
            ('stepper.N.run_on', 'true/false', 'view N: after its last number it holds run_on_seconds, its box fades over fade_out_seconds, and the next view comes by itself (never past the last view); presenter mode holds there until Right (Fix 11)'),
            ('stepper.N.run_on_seconds', 'number', 'view N, with run_on: how long the box stays after the last number (3)'),
            ('stepper.N.fade_out_seconds', 'number', 'view N, with run_on: how long the box takes to fade (1)'),
            ('stepper.N.pane_events', 'text', "view N: the pane lists the view's every event and all of the page's, each a button to its view; true, or the list's heading (\"In this leg\")"),
            ('stepper.N.word', 'text', 'view N: what a step is called in the pane, the phone card and presenter mode ("Leg"; default View)'),
            ('stepper.N.dates', 'text', "view N: the dates after the box's heading (\"17 to 25 Jan\"); from a chapter's legs, written from the leg's from and to")]
DISPLAY_NEW = ['views.from', 'views.all', 'views.each']

# ---- the views (one a leg) and their boxes
ALL = {'steady': True, 'pace': True, 'space_seconds': 2, 'grow_seconds': 0.9, 'ahead_seconds': 2, 'run_on': True, 'run_on_seconds': 3,
       'fade_out_seconds': 1, 'pane_events': 'In this leg', 'word': 'Leg'}
EACH_GROUND = [([-82.05, 34.76, -80.83, 35.73], ['CGC01']),          # where the forces stand during the leg (and Cheraw in leg 2), 6 per cent around
               ([-81.49, 34.58, -79.75, 35.84], ['CGC02', 'CGC03']),
               ([-81.14, 35.34, -79.71, 36.23], ['CGC04', 'CGC10']),
               ([-80.66, 35.55, -78.76, 36.88], ['CGC05']),
               ([-80.01, 35.92, -78.79, 36.86], ['CGC06', 'CGC07', 'CGC11', 'CGC12']),
               ([-80.04, 35.94, -79.45, 36.37], ['CGC08', 'CGC09', 'CGC13', 'CGC14'])]
# room for the names to the right of a mark ("Guilford Court House", "Halifax Court House") and above a symbol, so none runs under the map's buttons,
# and a little to the west, so a symbol at the edge of the ground stays clear of the box
EACH = [{'fit': [round(w - 0.05 * (e - w) - 0.04, 2), round(s_, 2), round(e + 0.12 * (e - w) + 0.05, 2), round(n + 0.06 * (n - s_) + 0.03, 2)], 'clashes': c} for (w, s_, e, n), c in EACH_GROUND]
# (view, number, text, tie, at, sources, rows written from)
LINES = [
    (1, 1, "**The Cowpens**, 17 to 18 Jan: Morgan marches north-east with his prisoners; Leslie joins Cornwallis.", 'route:GC-GR-02', '1781-01-17', 'S92; S173; S166; S97; S149', 'CGE02; leg 1 summary'),
    (1, 2, "**Turkey Creek**, 19 Jan: Cornwallis starts late after Morgan.", 'route:GC-CW-02', '1781-01-19', 'S97; S149; S92; S150', 'CGE03; leg 1 summary'),
    (1, 3, "**Sherrill's Ford**, 23 Jan: Morgan crosses the Catawba, six days after the Cowpens.", 'GC-GR-03', '', 'S100; S161; S150; S92; S162', 'CGE04; GC-GR-03 callout'),
    (1, 4, "**Ramsour's Mill**, 25 Jan: Cornwallis burns most of his baggage and wagons.", 'GC-CW-02', '', 'S166; S97; S92; S144', 'CGE05; GC-CW-02 callout'),
    (2, 1, "**Cheraw**, 28 Jan: Huger brings the main army north; Greene rides ahead for Morgan.", 'place:CGP06', '1781-01-28', 'S92; S150; S162', 'CGE06; leg 2 summary'),
    (2, 2, "**The Catawba**, 28 to 31 Jan: the flooded river holds Cornwallis for four days.", 'GC-CW-03', '', 'S92; S144; S162', 'CGE07; leg 2 summary'),
    (2, 3, "**Sherrill's Ford**, 30 Jan: Greene arrives and takes command of Morgan's men.", 'GC-GR-04', '', 'S162; S144; S92; S173', 'CGE08; GC-GR-04 callout'),
    (2, 4, "**Cowan's Ford and Tarrant's Tavern**, 1 Feb: Cornwallis forces the Catawba near dawn and Davidson is killed; Tarleton scatters the militia at the tavern.", 'CGC02', '', 'S166; S162; S97; S149; S167; S92; S148; S144; S179; S180; S181', 'CGE09, CGE10; GC-CW-04 callout; CGC03'),
    (3, 1, "**Trading Ford**, 2 to 3 Feb: Greene and Morgan cross the Yadkin with the boats; the river rises behind them.", 'GC-GR-05', '', 'S100; S161; S149; S167; S92; S158', 'CGE11; leg 3 summary'),
    (3, 2, "**Trading Ford**, 3 Feb: O'Hara's Guards drive in the rearguard and take a few wagons, but the boats are on the far bank.", 'CGC04', '', 'S166; S162; S167; S149; S144; S97; S180; S181', 'CGE12; CGC04'),
    (3, 3, "**Salisbury**, 4 Feb: unable to cross, Cornwallis marches up the Yadkin for the Shallow Ford.", 'GC-CW-07', '', 'S166; S144; S180', 'GC-CW-07 callout'),
    (3, 4, "**Guilford Court House**, 6 Feb: the Americans arrive after 47 miles in 48 hours.", 'GC-GR-06', '', 'S161; S100; S162; S92; S144', 'CGE13; GC-GR-06 callout'),
    (4, 1, "**Shallow Ford**, 6 to 7 Feb: Cornwallis crosses the Yadkin.", 'GC-CW-08', '', 'S162; S158; S92; S144; S180; S181', 'CGE14'),
    (4, 2, "**Guilford Court House**, 8 Feb: Williams's 700 light troops march off between the armies.", 'GC-WL-01', '', 'S161; S100; S162; S92', 'CGE15; leg 4 summary'),
    (4, 3, "**Guilford Court House**, 10 Feb: Greene's main army leaves for Virginia.", 'route:GC-GR-07', '1781-02-10', 'S92; S167', 'CGE16; leg 4 summary'),
    (4, 4, "**Bruce's Crossroads**, 11 Feb: Lee's dragoons cut up Tarleton's advanced guard.", 'CGC05', '', 'S172; S170; S100; S97; S171; S167; S92', 'CGE17; CGC05'),
    (4, 5, "**Boyd's and Irwin's ferries**, 13 to 14 Feb: the army and then the light troops cross the Dan with every boat.", 'GC-GR-07', '', 'S161; S100; S163; S149; S92; S148; S144; S170', 'CGE18; leg 4 summary; GC-GR-07 callout'),
    (5, 1, "**Halifax Court House**, 15 to 17 Feb: Greene rests his army and gathers Virginians.", 'GC-GR-08', '', 'S161; S100; S92; S122', 'CGE20; leg 5 summary'),
    (5, 2, "**Hillsborough**, 20 Feb: Cornwallis raises the King's standard.", 'GC-CW-14', '', 'S164; S166; S100; S97; S149; S179', 'CGE22'),
    (5, 3, "**The Dan**, 22 to 23 Feb: Greene recrosses into North Carolina.", 'GC-GR-09', '', 'S164; S167; S149; S92; S144', 'CGE24'),
    (5, 4, "**Pyle's defeat**, 25 Feb: Lee's Legion and Pickens's militia cut up Pyle's Loyalists on the Haw.", 'CGC06', '', 'S97; S164; S166; S167; S149; S148; S144; S158; S179; S180; S181', 'CGE25; leg 5 summary'),
    (5, 5, "**The Alamance**, 26 to 27 Feb: Cornwallis leaves Hillsborough and moves west.", 'route:GC-CW-15', '1781-02-26', 'S164; S97; S149', 'CGE26; GC-CW-15 callout'),
    (5, 6, "**Clapp's Mill**, 2 Mar: Lee's ambush hits Tarleton's horse; the Americans fall back under fire.", 'CGC07', '', 'S166; S165; S97; S158; S171; S180; S181', 'CGE27; CGC07'),
    (6, 1, "**Wetzell's Mill**, 6 Mar: Webster and Tarleton drive Williams's light troops over Reedy Fork.", 'CGC08', '', 'S165; S166; S97; S149; S167; S92; S148; S144; S158; S180; S181', 'CGE28'),
    (6, 2, "**Troublesome Creek iron works**, 7 to 12 Mar: Greene waits while Virginia and North Carolina reinforcements join him.", 'GC-GR-11', '', 'S165; S140; S161', 'CGE29; GC-GR-11 notes (S165)'),
    (6, 3, "**Deep River meeting house**, 13 Mar: Cornwallis learns Greene is at Guilford, twelve miles off.", 'GC-CW-17', '', 'S166; S139; S97; S144', 'CGE30; GC-CW-17 callout'),
    (6, 4, "**Guilford Court House**, 14 Mar: Greene, about 4,400 strong, camps on ground he has chosen.", 'GC-GR-13', '', 'S140; S161; S100; S139; S149; S144', 'CGE31; GC-GR-13 callout'),
    (6, 5, "**Guilford Court House**, 15 Mar: Cornwallis marches at dawn; the battle comes next.", 'CGC09', '', 'S139; S140', 'CGE32; leg 6 summary'),
]
WHY = {'views.from': 'Fix 11, 15 Dec 2026 (D-265): from the chapter the campaign is a page in views, one view for each of its six legs; the standard page is unchanged',
       'views.all': 'Fix 11 (D-267, D-268): one steady pace (SR-65), 2 s between numbers (D-222), the box 3 s after the last number then a 1 s fade, the next leg by itself; the pane keeps the leg\'s events',
       'views.each': 'Fix 11 (D-269): each leg\'s ground, from where the forces stand during it, and its clashes (minor ones as small marks)'}


def schema():
    sd = data_io.schema_dir()
    p = os.path.join(sd, 'Chapter view lines.csv')
    if not os.path.exists(p): data_io.write_file(p, SCHEMA)
    p = os.path.join(sd, 'sheets.csv'); rows = data_io.read_file(p)
    if not any(r[0] == 'Chapter view lines' for r in rows):
        rows.insert([r[0] for r in rows].index('Chapter boxes') + 1, ['Chapter view lines', 'table', 'chapter_id + playback_id + view + order', S, '15',
                                                                       "a page shown in views from a chapter only (Fix 11, 15 Dec 2026): the lines of each view's box"])
        data_io.write_file(p, rows)
    f = data_io.path(S, 'Chapter view lines')
    if not os.path.exists(f): data_io.write_file(f, [[r[0] for r in SCHEMA[1:]]])
    p = os.path.join(sd, 'settings.csv'); rows = data_io.read_file(p); have = {r[0] for r in rows}
    rows += [list(a) for a in SETTINGS if a[0] not in have]; data_io.write_file(p, [rows[0]] + sorted(rows[1:], key=lambda r: r[0]))
    p = os.path.join(sd, 'Chapter display.csv'); rows = data_io.read_file(p)
    for r in rows:
        if r[0] == 'setting':
            for k in DISPLAY_NEW:
                if k not in [x.strip() for x in r[3].split(';')]: r[3] += '; ' + k
    data_io.write_file(p, rows)
    data_io._schema.clear(); data_io._tables.clear()


def rows():
    T = data_io.table(S, 'Chapter display')
    val = {'views.from': 'legs', 'views.all': json.dumps(ALL), 'views.each': json.dumps(EACH)}
    for k in DISPLAY_NEW:
        key = (CH, CAMP, k)
        try: T.get(key, 'value'); T.set(key, value=val[k], why=WHY[k])
        except KeyError: T.add({'chapter_id': CH, 'playback_id': CAMP, 'setting': k, 'value': val[k], 'why': WHY[k]})
    for k in ('playback.boxes.read', 'playback.boxes.read_alone'):   # reading d: the automatic pop-up boxes and their reading holds go, on the campaign in the chapter only
        try: T.remove((CH, CAMP, k))
        except KeyError: pass
    L = data_io.table(S, 'Chapter view lines')
    for (v, nmb, text, tie, at, src, frm) in LINES:
        key = (CH, CAMP, str(v), str(nmb))
        cells = {'number': str(nmb), 'kind': 'line', 'text': text, 'tie': tie, 'at': at, 'source_ids': src, 'how written': HOW, 'notes': 'Written from ' + frm}
        try: L.get(key, 'text'); L.set(key, cells)
        except KeyError: L.add(dict({'chapter_id': CH, 'playback_id': CAMP, 'view': str(v), 'order': str(nmb)}, **cells))
    data_io.save()


if __name__ == '__main__':
    schema(); rows()
