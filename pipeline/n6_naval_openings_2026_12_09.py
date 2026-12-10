"""N-6 of Morgan's second map review of the Punic Wars (claude/punic-wars-map-review-round2-prompts.md), 9 Dec 2026: every Punic page that
opens on a naval battle opens the same way.

Morgan's words: "Zoom in slowly to the current scale. Show naval units arriving at approximate starting positions in column. Then deploy
them into the drawn battle lines."

Measured first (Part A, on main e7f4058): `ecnomus` opened on the fight at a 2 km bar with both fleets already in their battle order, and
nothing moved in phase 1. Polybius names both anchorages (1.25.8-9); he gives the wedge as the order the Romans chose for the voyage
(1.26.10-16; Lazenby pp. 87-88; Goldsworthy p. 112), and says only that the Carthaginians changed their order on seeing it (1.27.3). How the
Carthaginians came up is where the books disagree: Lazenby p. 90, "presumably in several squadrons line ahead"; Goldsworthy p. 112, in line
abreast (PWH-129).

His answers (Step 0, 9 Dec 2026): "Lazenby: columns"; "The named anchorages"; "10 km to 2 km, ~15 s"; "All three in this chat".

What this script does for Ecnomus (safe to run again: rows found by id, new rows added once):
Punic Wars.xlsx
  Phases     new PH-PW-EC0 "The fleets put to sea" first (n 1); PH-PW-EC1 to 5 become n 2 to 6; PH-PW-EC1's text and basis tell the deployment.
  Events     new PWE-EC0 for the new phase; PWE-EC1's summary.
  Positions  thirteen new rows, all inferred, low:
               PW-EC101 to 107: the Roman wedge as drawn for the fight, set 4.5 km north-east toward the roadstead under Ecnomus (phase 1, to
                 0.4 of it), then sailing to its drawn place by the start of phase 2;
               PW-EC108 to 110: the Carthaginian centre, right wing and left wing as three columns line ahead about 3 km off Heraclea Minoa
                 (phase 1, to 0.08 of it);
               PW-EC111 to 113: the three columns about 3 km west of the line they form, where they sight the Roman order (from 0.9 of phase 1);
             the Carthaginian line rows of phase 2 (PW-EC60, 70, 80) begin at 0.85 of it (phase_from_share), so the columns deploy over phase 2.
  Tracks     each new row put at the head of its track's rows.
  Hypotheses new PWH-129 (the Carthaginian approach order), a dagger for Goldsworthy's reading during phase 1.
  Playbacks  ecnomus ends an hour later (six phases); the opening text.
  Playback settings  the camera plan (10 km on both anchorages, 5 km as the fleets close, 2 km from phase 2, 5 km from the last phase);
             about.4 and about.5.
No rating is raised; no existing position moves; every non-Punic battle is untouched.

Then: python3 tools/export_battles.py; python3 tools/build.py; python3 tools/export_battles.py --check; python3 tools/consistency_check.py."""
import math, os, openpyxl
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = os.path.join(ROOT, 'data', 'WarMapper battle data')
TAG = 'N-6 (9 Dec 2026)'
MORGAN = ('Morgan, 9 Dec 2026 (N-6 of the second map review, naval openings; Step 0: "Lazenby: columns", "The named anchorages", '
          '"10 km to 2 km, ~15 s")')


def off(lat, lon, north_km, east_km):
    return (round(lat + north_km / 111.132, 5), round(lon + east_km / (111.32 * math.cos(math.radians(lat))), 5))


def bearing_pt(lat, lon, brg, km):
    return off(lat, lon, km * math.cos(math.radians(brg)), km * math.sin(math.radians(brg)))


def column(lat, lon, brg, km):
    """A column line ahead of length km through (lat, lon), heading brg: [tail, head] as (lat, lon)."""
    return [bearing_pt(lat, lon, brg + 180, km / 2), bearing_pt(lat, lon, brg, km / 2)]


# ---------------------------------------------------------------- Ecnomus
EC = {}
# the Roman wedge as drawn for the fight (phase 2, PW-EC01, 05, 10, 20, 30, 40, 50), moved 3.3 km north and 4.0 km east, toward the roadstead
ROM_SHIFT = (0.03, 0.045)   # degrees of latitude and longitude
ROM = [('PW-EC101', 'PW-EC-MANL', 'PW-EC01'), ('PW-EC102', 'PW-EC-REG', 'PW-EC05'), ('PW-EC103', 'PW-EC-SQ1', 'PW-EC10'),
       ('PW-EC104', 'PW-EC-SQ2', 'PW-EC20'), ('PW-EC105', 'PW-EC-SQ3', 'PW-EC30'), ('PW-EC106', 'PW-EC-TRAN', 'PW-EC40'),
       ('PW-EC107', 'PW-EC-SQ4', 'PW-EC50')]
# the Carthaginian columns: heading 119 degrees (south-east down the coast) off Heraclea Minoa, 1 km apart, the left wing next to the land
A0 = (37.30, 13.38)
CAR_A = [('PW-EC108', 'PW-EC-CEN', 'PW-EC60', column(A0[0], A0[1], 119, 3.9)),
         ('PW-EC109', 'PW-EC-HAN', 'PW-EC70', column(*bearing_pt(A0[0], A0[1], 209, 1.0), 119, 3.9)),
         ('PW-EC110', 'PW-EC-LEFT', 'PW-EC80', column(*bearing_pt(A0[0], A0[1], 29, 1.0), 119, 3.9))]
# where they sight the Roman order: about 3 km west of the line they form, the left wing still next to the land; [tail, head] (lat, lon)
CAR_B = [('PW-EC111', 'PW-EC-CEN', 'PW-EC60', [(37.078, 13.785), (37.052, 13.815)]),
         ('PW-EC112', 'PW-EC-HAN', 'PW-EC70', [(37.053, 13.775), (37.027, 13.805)]),
         ('PW-EC113', 'PW-EC-LEFT', 'PW-EC80', [(37.098, 13.795), (37.072, 13.825)])]
EC_LINES = ['PW-EC60', 'PW-EC70', 'PW-EC80']

SITE = ("Ecnomus is drawn off the hill of Ecnomus (modern Licata), the site Morgan adopted on 1 Dec 2026 (PWH-13 a). ")
ROM_BASIS = (TAG + ': the wedge as drawn for the fight (Polybius 1.26.11-16), set about 5 km to the north-east, toward the roadstead under '
             'Ecnomus where the army embarked (Polybius 1.25.8, 1.26.5; Lazenby p. 84: Phintias had a roadstead, not a harbour), so the fleet '
             'is seen putting out and coming up to its place, as Morgan asked ("The named anchorages"). The wedge is the order Polybius says the '
             'Romans chose for the voyage across the open sea (1.26.10); Lazenby (pp. 87-88) reads it as a sailing order and Goldsworthy (p. 112) '
             'sees no reason to doubt it. No source gives where the wedge formed or its path: the place and the distance are drawn.')
CAR_A_BASIS = (TAG + ': three columns line ahead, heading south-east down the coast, about 3 km off Heraclea Minoa, where Polybius has the fleet '
               'lie at anchor (1.25.9) before it puts to sea (1.27.2). Columns are Lazenby\'s reading (p. 90, "presumably"), which Morgan chose '
               '(PWH-129 a); Goldsworthy (p. 112) has the fleet come up in line abreast. One column for each body drawn in the fight, the left '
               'wing next to the land and Hanno\'s to seaward, as in the line they form. No source gives the number of columns, their order, '
               'their length or their path; the 3.9 km of each column is chosen for drawing.')
CAR_B_BASIS = (TAG + ': the three columns about 3 km west of the line they form, where they sight the Roman order and change their own '
               '(Polybius 1.27.3; Lazenby p. 90). The place is drawn: no source says where the fleets sighted each other. Columns are Lazenby\'s '
               'reading (PWH-129 a).')
LINE_NOTE = (TAG + ': reached at 0.85 of phase 2 (phase_from_share), so the column deploys into this line over the phase, as Morgan asked '
             '("Then deploy them into the drawn battle lines"); the place is unchanged.')
TIME_BASIS = ('No hour is in any source read: the row is placed by phase (SR-45). Phase 1, the approach, is the time between putting to sea '
              'and the fleets sighting each other, in the order Polybius tells it (1.27.1-3).')


def ecnomus_positions(wb):
    ws = wb['Positions']; C = {c.value: i + 1 for i, c in enumerate(ws[1])}
    R = {ws.cell(r, 1).value: r for r in range(2, ws.max_row + 1) if ws.cell(r, 1).value}

    def row_from(pid, tmpl):
        if pid in R: return R[pid]
        r = ws.max_row + 1; t = R[tmpl]; R[pid] = r
        for c in range(1, ws.max_column + 1):
            v = ws.cell(t, c).value
            if isinstance(v, str) and v.startswith('='): v = v.replace(str(t), str(r))
            ws.cell(r, c, v)
        ws.cell(r, 1, pid)
        for k in [k for k in C if k and (k.startswith('changed in') or k.startswith('check:') or k == 'your_review_v1')]: ws.cell(r, C[k]).value = None
        return r

    def put(r, vals):
        for k, v in vals.items():
            assert k in C, k
            ws.cell(r, C[k]).value = v

    common = {'phase_from': 'PH-PW-EC0', 'phase_to': 'PH-PW-EC0', 'time_basis': TIME_BASIS, 'coord_source': 'estimate',
              'coordinate_confidence': 'low', 'position_method': 'inferred', 'overall_confidence': 'low', 'review_status': 'Needs review',
              'reviewer_notes': None, 'callout': None, 'via': None, 'moves_along_line': None, 'show_from': None, 'show_to': None,
              'date_precision': 'season', 'season': 'summer', 'cross_checked_by': 'S199 p. 112'}
    for pid, unit, tmpl in ROM:
        r = row_from(pid, tmpl); t = R[tmpl]
        lat, lon = ws.cell(t, C['lat']).value, ws.cell(t, C['lon']).value
        el, eo = ws.cell(t, C['line_end_lat']).value, ws.cell(t, C['line_end_lon']).value
        v = dict(common, unit_id=unit, lat=round(lat + ROM_SHIFT[0], 5), lon=round(lon + ROM_SHIFT[1], 5),
                 line_end_lat=round(el + ROM_SHIFT[0], 5) if el is not None else None, line_end_lon=round(eo + ROM_SHIFT[1], 5) if eo is not None else None,
                 geometry=ws.cell(t, C['geometry']).value, coord_precision_m=3000,
                 activity='Putting out from the roadstead under Ecnomus in the wedge' if unit not in ('PW-EC-MANL', 'PW-EC-REG')
                          else 'At the apex of the wedge, putting out from Ecnomus',
                 place_description='At sea off Ecnomus (modern Licata), south of the hill',
                 coordinate_basis=ROM_BASIS, source_ids='S196; S214; S199',
                 source_wording='Polybius 1.25.8: the Romans came round Cape Pachynus to Ecnomus, where their land forces were. 1.26.10: because '
                                'the voyage was across the open sea and the enemy faster, they drew up the fleet in an order safe and hard to attack.',
                 source_pages='S196 1.25.8, 1.26.10-16; S214 pp. 84, 87-88; S199 p. 112',
                 notes='New in ' + TAG + ': the Roman fleet putting out from Ecnomus, before the fleets meet.',
                 phase_from_share=None, phase_to_share=0.4)
        put(r, v); print('%s %s: %.5f, %.5f' % (pid, unit, v['lat'], v['lon']))
    for (pid, unit, tmpl, g), basis, act, place, share in (
            [(x, CAR_A_BASIS, 'In column, putting to sea from the anchorage off Heraclea Minoa', 'At sea off Heraclea Minoa, heading south-east down the coast', ('to', 0.08)) for x in CAR_A] +
            [(x, CAR_B_BASIS, 'In column, sighting the Roman fleet', 'At sea south-west of Ecnomus (modern Licata), west of where the line forms', ('from', 0.9)) for x in CAR_B]):
        r = row_from(pid, tmpl)
        v = dict(common, unit_id=unit, geometry='line', lat=g[0][0], lon=g[0][1], line_end_lat=g[1][0], line_end_lon=g[1][1], coord_precision_m=5000,
                 activity=act, place_description=place, coordinate_basis=basis, source_ids='S196; S214; S199',
                 source_wording='Polybius 1.25.9: the Carthaginians touched at Lilybaeum and came to anchor off Heraclea Minoa. 1.27.2-3: they '
                                'embarked and put to sea, and on seeing the Roman order their commanders adapted their own to it.',
                 source_pages='S196 1.25.9, 1.27.1-3; S214 p. 90; S199 p. 112',
                 notes='New in ' + TAG + ': the Carthaginian fleet coming down the coast in column (PWH-129 a), before it forms its line.',
                 phase_from_share=share[1] if share[0] == 'from' else None, phase_to_share=share[1] if share[0] == 'to' else None)
        put(r, v); print('%s %s: %s' % (pid, unit, g))
    for pid in EC_LINES:
        r = R[pid]; ws.cell(r, C['phase_from_share'], 0.85)
        n = ws.cell(r, C['notes']).value or ''
        if TAG not in n: ws.cell(r, C['notes'], (n + ' ' if n else '') + LINE_NOTE)
    print('lines %s: phase_from_share 0.85' % ', '.join(EC_LINES))

    wt = wb['Tracks']; T = {c.value: i + 1 for i, c in enumerate(wt[1])}
    new = {}
    for pid, unit, _ in ROM: new.setdefault(unit, []).append(pid)
    for pid, unit, _, _ in CAR_A + CAR_B: new.setdefault(unit, []).append(pid)
    for r in range(2, wt.max_row + 1):
        if wt.cell(r, T['playback_id']).value != 'ecnomus': continue
        u = wt.cell(r, T['track_id']).value
        if u not in new: continue
        rows = [x.strip() for x in str(wt.cell(r, T['rows']).value).split(';')]
        rows = new[u] + [x for x in rows if x not in new[u]]
        wt.cell(r, T['rows'], '; '.join(rows)); print('track %s: %s' % (u, '; '.join(rows)))


PH_EC0 = {'phase_id': 'PH-PW-EC0', 'battle_id': 'ECNOMUS', 'label': 'The fleets put to sea', 'source_ids': 'S196; S214; S199', 'n': 1,
          'text': 'The Carthaginians, 350 ships, put to sea from their anchorage off Heraclea Minoa and come down the coast, drawn here in three '
                  'columns. The Romans, 330 ships, put out from Ecnomus in their wedge, the order they chose for the voyage. No source gives '
                  'either path. The dagger near Heraclea marks where one writer puts the battle itself.',
          'basis': 'Polybius 1.25.8-9 (the two anchorages), 1.26.10-16 (the wedge, chosen for the voyage) and 1.27.1-2 (the Carthaginians embark '
                   'and put to sea). Lazenby pp. 87-88 (the wedge as a sailing order) and p. 90 (down the coast, presumably in columns line ahead); '
                   'Goldsworthy p. 112 has them come up in line abreast (PWH-129). The numbers are Polybius\'s; modern writers have thought them '
                   'too high (Lazenby pp. 82-86).',
          'notes': 'New in ' + TAG + ': the approach, before the fleets meet.', 'date_precision': None, 'season': None}
PH_EC1 = {'text': 'The Carthaginian commanders see the Roman order and change their own: the columns swing into one long line reaching out to '
                  'sea, with a quarter of the fleet angled toward the land. The Romans keep their wedge: two squadrons in file behind the '
                  'consuls\' ships, a third across the base towing the horse transports, a fourth behind.',
          'basis': 'Polybius 1.26.11-16 (the wedge) and 1.27.3-6 (the Carthaginian line); Lazenby pp. 87 and 90; Goldsworthy p. 112. How the '
                   'columns deployed is drawn, not told (PWH-129).'}
EV_EC0 = {'event_id': 'PWE-EC0', 'campaign_id': 'PUN1', 'battle_id': 'ECNOMUS', 'time_earliest': '-0255-06-01', 'time_latest': '-0255-08-31',
          'name': 'The fleets put to sea',
          'summary': 'The Carthaginian fleet puts to sea from Heraclea Minoa and comes down the coast, drawn in three columns; the Roman fleet '
                     'puts out from Ecnomus in its wedge.',
          'pos_ids': 'PW-EC108; PW-EC109; PW-EC110',   # the box points at the Carthaginian columns, where its text begins (all 13 rows put its ring on the coast between the fleets)
          'source_ids': 'S196; S214; S199', 'timeline': 'name', 'playback_at': None, 'playback_label': 'The fleets put out', 'playback_text': None,
          'phase_from': 'PH-PW-EC0', 'date_precision': 'season', 'season': 'summer',
          'notes': 'New in ' + TAG + '.', 'box_side': None}
EV_EC1_SUMMARY = ('The Carthaginians see the Roman wedge and change their order: their columns swing into one long line across its course, '
                  'the right wing far out to sea and the left by the land.')
PWH129 = {'hypothesis_id': 'PWH-129', 'battle_id': 'ECNOMUS',
          'question': 'Ecnomus: in what order did the Carthaginian fleet come up before it formed its line?',
          'reading_a': 'a) In several columns line ahead, sailing south-east down the coast from Heraclea Minoa, then deployed into the line on '
                       'sighting the Romans: Lazenby p. 90 ("presumably"; he cites no source for it).',
          'reading_b': 'b) Already in line abreast, the usual order for battle, and only adjusted once the Roman fleet came into view: '
                       'Goldsworthy p. 112 ("apparently"; he cites no source for it).',
          'reading_c': None,
          'evidence_for': 'Polybius 1.27.3: on seeing the Roman order the Carthaginian commanders adapted their own to it, so their order '
                          'changed; he does not say what it was before. Lazenby (p. 88) argues that line ahead is far easier to keep over '
                          'any distance than line abreast.',
          'evidence_against': 'Neither book cites a source for the order of approach, and Polybius gives none.',
          'adopted_reading': 'a', 'adopted_because': 'Morgan, 9 Dec 2026 (N-6, Step 0): "Lazenby: columns". The two books disagree, so both '
                                                    'readings were put to him (D-08).',
          'confidence': 'low', 'status': 'Decided', 'decided_by': 'Morgan', 'decided_on': '2026-12-09', 'reviewed_on': '2026-12-09',
          'rows': 'PW-EC108; PW-EC109; PW-EC110; PW-EC111; PW-EC112; PW-EC113', 'source_ids': 'S196; S214; S199', 'next_step': None,
          'history': 'New in N-6 (Opus, 9 Dec 2026), from the Part A reading; decided by Morgan the same day.',
          'alt_playback': 'ecnomus', 'alt_kind': 'formation', 'alt_side': 'CAR',
          'alt_readings': 'Line abreast (Goldsworthy): 37.000, 13.720',
          'alt_from': '-0255-06-01 00:00', 'alt_to': '-0255-06-01 01:00'}
CAMERA_EC = [  # (n, at, centre, scale_km, ease_seconds, what, why)
    (1, 'phase:PH-PW-EC0', '37.215, 13.63', 10, 3,
     'The page opens here, on both anchorages: Heraclea Minoa, where the Carthaginian columns put to sea, and Ecnomus, where the Romans do',
     MORGAN + ': "Zoom in slowly to the current scale"; both starting places in view'),
    (2, 'phase:PH-PW-EC0+25', '37.12, 13.72', 5, 8,
     'As the columns come down the coast, the camera closes in on the stretch where the fleets will meet', MORGAN),
    (3, 'phase:PH-PW-EC1', '37.035, 13.868', 2, 10,
     'The fight at 2 km (E3) by the time the Carthaginian columns have swung into their line', MORGAN + '; the 2 km of R-8 (E1, E3) kept'),
    (4, 'phase:PH-PW-EC5', '37.035, 13.880', 5, 4,
     'At the start of the last phase the camera eases out (E3)', 'R-8 (E3), kept; its phase named by id since N-6 added a phase'),
]
ABOUT_EC = {
    'about.4': 'Every squadron is drawn where the story needs it, not where a source puts it: Polybius gives the order of the ships, not places, '
               'distances or lengths. So every position is rated low and carries a question mark, and the lines are drawn long enough to read: '
               'about 30 metres of line for each ship where Polybius gives a number of ships, and no count is meant where he gives none. The '
               'ship numbers are Polybius\'s, 330 and 350; modern writers have thought them too high. No source gives the strength of any '
               'squadron. The approach is drawn too: Polybius names the two anchorages, Heraclea Minoa and Ecnomus, but not the paths.',
    'about.5': 'Rome is red and Carthage purple. A line is a body of ships drawn up side by side or in file; a ship symbol alone is a single '
               'flagship or a fleet too far off to show its line. The Romans come up in their wedge, the order Polybius says they chose for '
               'the voyage. The Carthaginians come down the coast in three columns, J. F. Lazenby\'s reading (Adrian Goldsworthy has them in '
               'line abreast: the dagger), and swing into their line once they see the Roman order. A line is solid where it stands in its '
               'place for the phase and dashed while it moves; each consul\'s flagship is drawn at the head of his squadron. Hamilcar\'s centre '
               'leaves the map with a box when it breaks. Hanno\'s wing draws off along a dashed line with an arrowhead, a retreat, toward the '
               'open sea as Polybius says; the bearing and the distance are drawn. Of the left wing only the few ships that slipped away along '
               'the shore are left. The key on the map says the same.',
}
OPENING_EC = ('Rome means to carry the war to Africa. Its two consuls have embarked the army at Ecnomus and are about to sail west along the '
              'south coast of Sicily with 330 ships, horse transports in tow. A Carthaginian fleet of 350 lies at anchor off Heraclea Minoa, '
              'up the coast, to stop them. Press play: the battle is told in six phases, starting as the fleets put to sea. No source gives an '
              'hour or a place on the water, so every position is drawn and marked doubtful.')


def upsert(ws, key_col, key, vals):
    C = {c.value: i + 1 for i, c in enumerate(ws[1])}
    r = next((r for r in range(2, ws.max_row + 1) if ws.cell(r, C[key_col]).value == key), None)
    if r is None: r = ws.max_row + 1
    for k, v in vals.items():
        assert k in C, (ws.title, k)
        ws.cell(r, C[k]).value = v
    return r


def settings(ws, pb, rows):
    """rows: {setting: (value, what, why)}; finds the row by playback and setting, else appends after the playback's last row."""
    C = {c.value: i + 1 for i, c in enumerate(ws[1])}
    for key, (val, what, why) in rows.items():
        have = {(ws.cell(r, 1).value, ws.cell(r, 2).value): r for r in range(2, ws.max_row + 1)}
        r = have.get((pb, key))
        if r is None:
            mine = [x for (p, _), x in have.items() if p == pb]
            r = (max(mine) + 1) if mine else ws.max_row + 1; ws.insert_rows(r)
        ws.cell(r, C['playback_id'], pb); ws.cell(r, C['setting'], key); ws.cell(r, C['value'], val)
        if what is not None: ws.cell(r, C['what it does'], what)
        if why is not None: ws.cell(r, C['why'], why)
        print('setting %s %s = %s' % (pb, key, str(val)[:70]))


def camera(ws, pb, frames):
    C = {c.value: i + 1 for i, c in enumerate(ws[1])}
    # drop this playback's old keyframe rows past the new count, then write the new ones
    n_new = len(frames)
    for r in range(ws.max_row, 1, -1):
        k = str(ws.cell(r, C['setting']).value or '')
        if ws.cell(r, C['playback_id']).value == pb and k.startswith('camera.keyframes.') and int(k.split('.')[2]) > n_new: ws.delete_rows(r)
    rows = {}
    for n, at, centre, km, ease, what, why in frames:
        rows['camera.keyframes.%d.at' % n] = (at, what, why)
        rows['camera.keyframes.%d.centre' % n] = (centre, None, None)
        rows['camera.keyframes.%d.scale_km' % n] = (km, 'The bar reads %g km at 1440 by 900' % km, None)
        rows['camera.keyframes.%d.ease_seconds' % n] = (ease, None, None)
    settings(ws, pb, rows)


def ecnomus():
    P = os.path.join(D, 'Punic Wars.xlsx'); wb = openpyxl.load_workbook(P)
    ws = wb['Phases']; C = {c.value: i + 1 for i, c in enumerate(ws[1])}
    for r in range(2, ws.max_row + 1):
        pid = ws.cell(r, 1).value
        if pid and pid.startswith('PH-PW-EC') and pid != 'PH-PW-EC0': ws.cell(r, C['n'], int(pid[-1]) + 1)
    upsert(ws, 'phase_id', 'PH-PW-EC0', PH_EC0); upsert(ws, 'phase_id', 'PH-PW-EC1', PH_EC1)
    print('phases: PH-PW-EC0 first; EC1 to EC5 are n 2 to 6')
    ws = wb['Events']; upsert(ws, 'event_id', 'PWE-EC0', EV_EC0); upsert(ws, 'event_id', 'PWE-EC1', {'summary': EV_EC1_SUMMARY})
    print('events: PWE-EC0, PWE-EC1')
    ecnomus_positions(wb)
    upsert(wb['Hypotheses'], 'hypothesis_id', 'PWH-129', PWH129); print('hypothesis PWH-129')
    upsert(wb['Playbacks'], 'playback_id', 'ecnomus', {'time_end': '-0255-06-01 06:00', 'opening_text': OPENING_EC}); print('playback ecnomus: six phases')
    ws = wb['Playback settings']
    camera(ws, 'ecnomus', CAMERA_EC)
    settings(ws, 'ecnomus', {k: (v, None, None) for k, v in ABOUT_EC.items()})
    wb.save(P)




# ---------------------------------------------------------------- shared helpers for Mylae and the Aegates
def positions_sheet(wb):
    ws = wb['Positions']; C = {c.value: i + 1 for i, c in enumerate(ws[1])}
    R = {ws.cell(r, 1).value: r for r in range(2, ws.max_row + 1) if ws.cell(r, 1).value}

    def row_from(pid, tmpl):
        if pid in R: return R[pid]
        r = ws.max_row + 1; t = R[tmpl]; R[pid] = r
        for c in range(1, ws.max_column + 1):
            v = ws.cell(t, c).value
            if isinstance(v, str) and v.startswith('='): v = v.replace(str(t), str(r))
            ws.cell(r, c, v)
        ws.cell(r, 1, pid)
        for k in [k for k in C if k and (k.startswith('changed in') or k.startswith('check:') or k == 'your_review_v1')]: ws.cell(r, C[k]).value = None
        return r

    def put(r, vals):
        for k, v in vals.items():
            assert k in C, k
            ws.cell(r, C[k]).value = v
    return ws, C, R, row_from, put


def note_once(ws, C, r, col, text):
    n = ws.cell(r, C[col]).value or ''
    if TAG not in n: ws.cell(r, C[col], (n + ' ' if n else '') + text)


def tracks_prepend(wb, pb, new, after=None):
    """new: {track_id: [pos ids]}, put at the head of the track's rows (or after the row `after[track]`)."""
    wt = wb['Tracks']; T = {c.value: i + 1 for i, c in enumerate(wt[1])}
    for r in range(2, wt.max_row + 1):
        if wt.cell(r, T['playback_id']).value != pb: continue
        u = wt.cell(r, T['track_id']).value
        if u not in new: continue
        rows = [x.strip() for x in str(wt.cell(r, T['rows']).value).split(';') if x.strip() not in new[u]]
        rows = new[u] + rows
        wt.cell(r, T['rows'], '; '.join(rows)); print('track %s: %s' % (u, '; '.join(rows)))


def common_rows(phase, precision, season):
    return {'phase_from': phase, 'phase_to': phase, 'coord_source': 'estimate', 'coordinate_confidence': 'low', 'position_method': 'inferred',
            'overall_confidence': 'low', 'review_status': 'Needs review', 'reviewer_notes': None, 'callout': None, 'via': None,
            'moves_along_line': None, 'show_from': None, 'show_to': None, 'date_precision': precision, 'season': season}


def renumber(ws, prefix, new_id):
    C = {c.value: i + 1 for i, c in enumerate(ws[1])}
    for r in range(2, ws.max_row + 1):
        pid = ws.cell(r, 1).value
        if pid and pid.startswith(prefix) and pid != new_id: ws.cell(r, C['n'], int(pid[len(prefix):]) + 1)


# ---------------------------------------------------------------- Mylae
MY_TIME = ('No hour is in any source read: the row is placed by phase (SR-45). Phase 1, before the fleets sight each other: Duilius sails '
           'from Messana and the Carthaginian fleet lies off the land of Mylae (Polybius 1.23.3).')
MY_ROM_BASIS = (TAG + ': the Roman fleet in column, putting out from Messana, where Lazenby (p. 70) has Duilius join it "presumably"; Polybius '
                '(1.23.3) says only that he learnt of the raid on the land of Mylae and sailed against it with his whole force, and Goldsworthy '
                '(p. 106) has the fleet work round the coast toward Mylae. No source gives the Romans\' order of sailing: a column is drawn, as '
                'Morgan asked for a fleet coming up to a sea battle ("in column, then deploy"; Messana, round Cape Pelorus). The path is R-1\'s '
                'sea lane from Messana to Mylae (RPW-M1a-RF-04): through the strait, round the cape and along the coast. The 3 km of the column '
                'is chosen for drawing.')
MY_ROM_B_BASIS = (TAG + ': the column about 5 km east of the line it forms (PW-MY01), where the two fleets come in sight of each other '
                  '(Polybius 1.23.3-4). The place is drawn; no source gives it.')
MY_CAR_BASIS = (TAG + ': the Carthaginian fleet lying close in off the east shore of the Milazzo peninsula while its men plunder the land of '
                'Mylae (Polybius 1.23.3), drawn along the shore where it puts out from in the next phase. No source says where the ships lay, '
                'beached or at anchor; the place is drawn, inshore of the rows of the next phase. It comes out in no order (Polybius 1.23.4; '
                'PWH-130 a, Morgan\'s choice), so no column is drawn for it.')
MY_LINE_NOTE = (TAG + ': reached at 0.6 of phase 2 (phase_from_share), so the Roman column forms this line over the phase, as Morgan asked '
                '("Then deploy them into the drawn battle lines"); the place is unchanged.')
PH_MY0 = {'phase_id': 'PH-PW-MY0', 'battle_id': 'MYLAE', 'label': 'Duilius puts to sea', 'source_ids': 'S196; S214; S199', 'n': 1,
          'text': 'Learning that the Carthaginians are plundering the land of Mylae, the consul Duilius puts to sea with the whole Roman fleet, '
                  'drawn here in column from Messana, round Cape Pelorus and along the coast. The Carthaginian fleet lies off the shore of '
                  'Mylae. No source gives the Romans\' order of sailing or their path.',
          'basis': 'Polybius 1.23.3 (Duilius learns of the raid and sails with his whole force). Lazenby p. 70 (he joined the fleet presumably at '
                   'Messana); Goldsworthy p. 106 (the fleet worked round the coast toward Mylae). The column, its start and its path are drawn.',
          'notes': 'New in ' + TAG + ': the approach, before the fleets sight each other.', 'date_precision': None, 'season': None}
PH_MY1 = {'text': 'Duilius\'s column comes along the coast and forms its line. The Carthaginians, who have been plundering the land of Mylae, '
                  'put out with 130 ships and make straight for him in no order.',
          'basis': 'Polybius 1.23.2-4. He gives the Romans no number. That the Romans came from Messana is presumed by Lazenby (p. 70) and '
                   'Rankov (p. 153), not said by Polybius. How the Roman column formed its line is drawn, not told. Lazenby (p. 71) supposes the '
                   'Carthaginians came on in a single line abreast (PWH-130).'}
EV_MY0 = {'event_id': 'PWE-MY0', 'campaign_id': 'PUN1', 'battle_id': 'MYLAE', 'time_earliest': '-0259-01-01', 'time_latest': '-0259-12-31',
          'name': 'Duilius puts to sea',
          'summary': 'Hearing that the Carthaginians are plundering the land of Mylae, Duilius puts to sea from Messana with the whole Roman '
                     'fleet, drawn in column round Cape Pelorus; the Carthaginian fleet lies off the shore of Mylae.',
          'pos_ids': 'PW-MY101', 'source_ids': 'S196; S214; S199', 'timeline': 'name', 'playback_at': None, 'playback_label': 'Duilius sails',
          'playback_text': None, 'phase_from': 'PH-PW-MY0', 'date_precision': 'year', 'season': None, 'notes': 'New in ' + TAG + '.', 'box_side': None}
PWH130 = {'hypothesis_id': 'PWH-130', 'battle_id': 'MYLAE',
          'question': 'Mylae: in what order did the Carthaginian fleet come out against the Romans?',
          'reading_a': 'a) In no order, every ship making straight for the enemy, the leading ships racing ahead: Polybius 1.23.4; Goldsworthy '
                       'p. 107 (the fleet got out of hand at once, Hannibal\'s seven in the van).',
          'reading_b': 'b) In a single line abreast, the usual order of a fleet that thought itself the stronger: Lazenby p. 71 ("presumably").',
          'reading_c': None,
          'evidence_for': 'Polybius 1.23.4 says the Carthaginians did not think it worth keeping order in the attack. Goldsworthy (p. 107) '
                          'reads it so.',
          'evidence_against': 'Lazenby (p. 71) reads Polybius\'s "straight at the enemy" as a line abreast; he cites no other source for it.',
          'adopted_reading': 'a', 'adopted_because': 'Morgan, 9 Dec 2026 (N-6): "As Polybius: no order". Lazenby differs from the sheet and '
                                                    'Goldsworthy agrees with it, so both readings were put to him (D-08).',
          'confidence': 'low', 'status': 'Decided', 'decided_by': 'Morgan', 'decided_on': '2026-12-09', 'reviewed_on': '2026-12-09',
          'rows': 'PW-MY10; PW-MY15; PW-MY20; PW-MY103; PW-MY104; PW-MY105', 'source_ids': 'S196; S214; S199', 'next_step': None,
          'history': 'New in N-6 (Opus, 9 Dec 2026), from the reading for Mylae; decided by Morgan the same day.',
          'alt_playback': 'mylae', 'alt_kind': 'formation', 'alt_side': 'CAR',
          'alt_readings': 'Line abreast (Lazenby): 38.236, 15.300',
          'alt_from': '-0259-01-01 01:00', 'alt_to': '-0259-01-01 02:00'}
RPW_MY2 = {'route_id': 'RPW-MY2', 'campaign_id': 'PUN1', 'battle_id': 'MYLAE', 'unit_id': 'PW-MY-ROM', 'kind': 'strait',
           'from_pos_id': 'PW-MY101', 'to_pos_id': 'PW-MY102',
           'waypoints (lat, lon; ...)': '38.20500, 15.58000; 38.22500, 15.59200; 38.24500, 15.63200; 38.26200, 15.65200; 38.28800, 15.66800; '
                                        '38.31400, 15.58000; 38.30000, 15.45000; 38.28550, 15.40750',
           'source_ids': 'S196; S214; S199',
           'source_wording': 'Polybius 1.23.3: learning that the enemy were ravaging the territory of Mylae, Duilius sailed against them with '
                             'his whole force.',
           'confidence': 'low', 'notes': 'New in ' + TAG + ': drawn for the playback, not from a source.', 'playback': 'yes',
           'route_method': 'keep', 'route_basis': 'R-1\'s sea lane from Messana to Mylae (RPW-M1a-RF-04): through the Strait of Messina, round '
                                                  'Cape Pelorus and along the north coast; kind strait (SR-53); no source gives the path'}
CAMERA_MY = [
    (1, 'phase:PH-PW-MY0', '38.25, 15.45', 10, 3, 'The page opens here: Messana, the strait, Cape Pelorus and Mylae in one view',
     MORGAN.replace('"The named anchorages"', '"Messana, round Cape Pelorus"').replace('"10 km to 2 km, ~15 s"', '"Same as Ecnomus"')),
    (2, 'phase:PH-PW-MY0+25', '38.27, 15.40', 5, 8, 'As the column comes along the coast, the camera closes in on the gulf of Mylae', None),
    (3, 'phase:PH-PW-MY1', '38.272, 15.318', 2, 10, 'The fight at 2 km (M1, M5) by the time the Roman column has formed its line',
     'R-6\'s 2 km kept; the centre 1.2 km east of R-6\'s so the column forming its line is in view'),
]
ABOUT_MY = {
    'about.4': 'Every squadron is drawn where the story needs it, not where a source puts it: Polybius gives the order of the ships, not places, '
               'distances or lengths. So every position is rated low and carries a question mark, and the lines are drawn long enough to read: '
               'about 30 metres of line for each ship where Polybius gives a number of ships, and no count is meant where he gives none. Polybius '
               'gives the Carthaginians 130 ships and the Romans no number at all, so none is shown for them. The Romans\' voyage from Messana is '
               'drawn too: J. F. Lazenby presumes they set out from there; no source gives their path or their order of sailing.',
    'about.5': 'Rome is red and Carthage purple. A line is a body of ships drawn up side by side or in file; a ship symbol alone is a single '
               'flagship or a fleet too far off to show its line. The Romans come along the coast in column and form their line. A line is solid '
               'where it stands in its place for the phase, dashed while it moves, and dotted where the ships come on in no order (the leading '
               'thirty and the rest of the Carthaginian fleet): Polybius says they kept no order; J. F. Lazenby supposes a line abreast (the '
               'dagger). The leading thirty and Hannibal\'s flagship leave the map with a box when they are taken; the rest of the Carthaginian '
               'fleet is drawn fleeing along a dashed line with an arrowhead, a retreat, whose direction no source gives. The key on the map '
               'says the same.',
}
OPENING_MY = ('Rome has built its first battle fleet and fitted each ship with a boarding bridge, the raven. Its consul Duilius hears that a '
              'Carthaginian fleet under Hannibal is plundering the land of Mylae (modern Milazzo), on the north coast of Sicily, and puts to sea '
              'to meet it. Press play: the battle is told in five phases, starting as the Roman fleet sails. No source gives an hour or a place '
              'on the water, so every position is drawn and marked doubtful.')


def mylae():
    P = os.path.join(D, 'Punic Wars.xlsx'); wb = openpyxl.load_workbook(P)
    ws = wb['Phases']; renumber(ws, 'PH-PW-MY', 'PH-PW-MY0')
    upsert(ws, 'phase_id', 'PH-PW-MY0', PH_MY0); upsert(ws, 'phase_id', 'PH-PW-MY1', PH_MY1); print('phases: PH-PW-MY0 first; MY1 to MY4 are n 2 to 5')
    upsert(wb['Events'], 'event_id', 'PWE-MY0', EV_MY0)
    upsert(wb['Events'], 'event_id', 'PWE-MY1', {'summary': 'Duilius\'s column comes along the coast and forms its line. Hannibal puts out '
                                                           'with 130 ships and makes straight for him, prow-on and in no order.'})
    print('events PWE-MY0, PWE-MY1')
    ws, C, R, row_from, put = positions_sheet(wb)
    cm = common_rows('PH-PW-MY0', None, None)
    cm['time_basis'] = MY_TIME
    rom_a = column(38.205, 15.58, 35, 3.0)
    spec = [('PW-MY101', 'PW-MY-ROM', 'PW-MY01', rom_a, 'In column, putting out from Messana', 'At sea off Messana, in the strait',
             MY_ROM_BASIS, 3000, ('to', 0.08), 'S196; S214; S199', 'S196 1.23.3; S214 p. 70; S199 p. 106'),
            ('PW-MY102', 'PW-MY-ROM', 'PW-MY01', [(38.287, 15.425), (38.284, 15.39)], 'In column, coming along the coast toward Mylae',
             'At sea off the north coast of Sicily, east of the gulf of Mylae', MY_ROM_B_BASIS, 3000, ('from', 0.9), 'S196; S214; S199',
             'S196 1.23.3-4; S214 p. 70; S199 p. 106'),
            ('PW-MY103', 'PW-MY-VAN', 'PW-MY10', [(38.2355, 15.2575), (38.2515, 15.2555)], 'Lying close in off the shore while the land is plundered',
             'Off the east shore of the Milazzo peninsula', MY_CAR_BASIS, 2000, None, 'S196; S214; S199', 'S196 1.23.3-4; S199 p. 107'),
            ('PW-MY104', 'PW-MY-FLAG', 'PW-MY15', [(38.2435, 15.258)], 'Hannibal\'s seven, off the shore of Mylae',
             'Off the east shore of the Milazzo peninsula', MY_CAR_BASIS, 2000, None, 'S196; S214; S199', 'S196 1.23.3-4; S199 p. 107'),
            ('PW-MY105', 'PW-MY-MAIN', 'PW-MY20', [(38.2255, 15.2505), (38.2335, 15.2555)], 'Lying close in off the shore while the land is plundered',
             'Off the east shore of the Milazzo peninsula, by Mylae', MY_CAR_BASIS, 2000, None, 'S196; S214; S199', 'S196 1.23.3-4; S199 p. 107')]
    for pid, unit, tmpl, g, act, place, basis, prec, share, sids, pages in spec:
        r = row_from(pid, tmpl)
        v = dict(cm, unit_id=unit, geometry='line' if len(g) > 1 else 'point', lat=g[0][0], lon=g[0][1],
                 line_end_lat=g[1][0] if len(g) > 1 else None, line_end_lon=g[1][1] if len(g) > 1 else None, coord_precision_m=prec,
                 activity=act, place_description=place, coordinate_basis=basis, source_ids=sids, source_pages=pages,
                 source_wording='Polybius 1.23.3-4: learning that the enemy were ravaging the territory of Mylae, Duilius sailed against them '
                                'with his whole force; the Carthaginians, on sighting him, put to sea with 130 ships and sailed straight at him '
                                'without keeping order.',
                 cross_checked_by='S199 pp. 106-107', notes='New in ' + TAG + ': before the fleets sight each other.',
                 phase_from_share=share[1] if share and share[0] == 'from' else None, phase_to_share=share[1] if share and share[0] == 'to' else None)
        put(r, v); print('%s %s: %s' % (pid, unit, g))
    r = R['PW-MY01']; ws.cell(r, C['phase_from_share'], 0.6); note_once(ws, C, r, 'notes', MY_LINE_NOTE); print('PW-MY01: phase_from_share 0.6')
    tracks_prepend(wb, 'mylae', {'PW-MY-ROM': ['PW-MY101', 'PW-MY102'], 'PW-MY-VAN': ['PW-MY103'], 'PW-MY-FLAG': ['PW-MY104'], 'PW-MY-MAIN': ['PW-MY105']})
    upsert(wb['Routes'], 'route_id', 'RPW-MY2', RPW_MY2); print('route RPW-MY2')
    upsert(wb['Hypotheses'], 'hypothesis_id', 'PWH-130', PWH130); print('hypothesis PWH-130')
    upsert(wb['Playbacks'], 'playback_id', 'mylae', {'time_end': '-0259-01-01 05:00', 'opening_text': OPENING_MY}); print('playback mylae: five phases')
    ws = wb['Playback settings']; camera(ws, 'mylae', CAMERA_MY); settings(ws, 'mylae', {k: (v, None, None) for k, v in ABOUT_MY.items()})
    wb.save(P)


# ---------------------------------------------------------------- the Aegates
AE_TIME = ('No hour is in any source read: the row is placed by phase (SR-45). Phase 1 is the day before the battle, when Hanno reaches the '
           'Holy Isle and Lutatius crosses to Aegusa (Polybius 1.60.3-4).')
AE_CAR_BASIS = (TAG + ': Hanno\'s fleet in column, coming up from the south-west on its way from Carthage to the Holy Isle (Polybius '
                '1.60.2-3; Goldsworthy p. 124: the route Hannibal had taken in 250). No source gives its order of sailing: a column is drawn, '
                'as Morgan asked for a fleet coming up to a sea battle. It enters 35 km south-south-west of the Holy Isle, at the edge of the '
                'opening view, and rounds the south of the island; the path is drawn.')
AE_ROM_BASIS = (TAG + ': Lutatius\'s fleet in column leaving Drepana, whose harbour it held while the consul besieged the town (Polybius '
                '1.59.8; Lazenby p. 152), to cross to Aegusa with picked men from the army (Polybius 1.60.4). Morgan chose Drepana as the start '
                '(9 Dec 2026); Polybius calls Aegusa the island "off Lilybaeum", and the army was before both towns. No source gives the order '
                'of sailing or the path; a column is drawn and the crossing is straight over open water.')
AE_ANCHOR_NOTE = (TAG + ': reached at 0.8 of phase 1 (phase_from_share), so the fleet is seen arriving in column; the place is unchanged.')
AE_COL_NOTE = (TAG + ': drawn as a column through the same middle point (it was a point), heading the way the fleet goes, as Morgan asked '
               '("Show naval units arriving ... in column. Then deploy them into the drawn battle lines"). No source gives the order of sailing; '
               'the 3 km length is chosen for drawing.')
RPW_AE2 = {'route_id': 'RPW-AE2', 'campaign_id': 'PUN1', 'battle_id': 'AEGATES', 'unit_id': 'PW-AE-CAR', 'kind': 'sea',
           'from_pos_id': 'PW-AE101', 'to_pos_id': 'PW-AE10', 'waypoints (lat, lon; ...)': '37.94200, 12.10500',
           'source_ids': 'S196; S199', 'source_wording': 'Polybius 1.60.3: Hanno set sail and reached the so-called Holy Isle.',
           'confidence': 'low', 'notes': 'New in ' + TAG + ': drawn for the playback, not from a source.', 'playback': 'yes',
           'route_method': 'straight', 'route_basis': 'Open water: from the edge of the opening view to the Holy Isle, round the south-east '
                                                      'point of the island (one waypoint); no source gives the path'}
CAMERA_AE = [
    (1, 'phase:PH-PW-AE1', '37.86, 12.20', 10, 3, 'The page opens here: Drepana, Aegusa, the Holy Isle and the sea to the south-west, where '
     'Hanno\'s fleet comes up', MORGAN.replace('"The named anchorages"', '"Lutatius from Drepana"').replace('"10 km to 2 km, ~15 s"', '"Same as Ecnomus"')),
    (2, 'phase:PH-PW-AE1+20', '37.944, 12.249', 5, 13, 'The camera eases in to 5 km (AE1, AE2) as the two fleets reach their anchorages',
     'R-11\'s 5 km view kept as the scale it reaches'),
]
ABOUT_AE5 = ('Rome is red and Carthage purple. A line is a body of ships drawn up side by side or in file; a ship symbol alone is a single '
             'flagship or a fleet too far off to show its line. Both fleets are drawn coming up in column the day before, putting out in column '
             'at dawn and forming their lines; no source gives their order of sailing. Ships that are taken or flee are removed from the map.')


def aegates():
    P = os.path.join(D, 'Punic Wars.xlsx'); wb = openpyxl.load_workbook(P)
    ws, C, R, row_from, put = positions_sheet(wb)
    cm = common_rows('PH-PW-AE1', ws.cell(R['PW-AE01'], C['date_precision']).value, ws.cell(R['PW-AE01'], C['season']).value)
    cm['time_basis'] = AE_TIME
    han = column(*bearing_pt(37.975, 12.092, 205, 35), 25, 3.0)
    dre = column(38.0, 12.475, 230, 3.0)
    spec = [('PW-AE101', 'PW-AE-CAR', 'PW-AE10', han, 'In column, on the way from Carthage to the Holy Isle', 'At sea south-south-west of the Holy Isle',
             AE_CAR_BASIS, 5000, 'S196 1.60.2-3; S199 p. 124'),
            ('PW-AE102', 'PW-AE-ROM', 'PW-AE01', dre, 'In column, leaving Drepana for Aegusa with picked men from the army', 'At sea off Drepana (modern Trapani)',
             AE_ROM_BASIS, 3000, 'S196 1.59.8, 1.60.4; S214 pp. 152, 155')]
    for pid, unit, tmpl, g, act, place, basis, prec, pages in spec:
        r = row_from(pid, tmpl)
        v = dict(cm, unit_id=unit, geometry='line', lat=g[0][0], lon=g[0][1], line_end_lat=g[1][0], line_end_lon=g[1][1], coord_precision_m=prec,
                 activity=act, place_description=place, coordinate_basis=basis, source_ids='S196; S214; S199', source_pages=pages,
                 source_wording='Polybius 1.60.3-4: Hanno set sail and reached the so-called Holy Isle; Lutatius, learning of it, took on board '
                                'picked men from the army and sailed to the island of Aegusa, which lies off Lilybaeum.',
                 cross_checked_by='S214 p. 155; S199 p. 124', notes='New in ' + TAG + ': the fleets coming up the day before the battle.',
                 phase_from_share=None, phase_to_share=0.08)
        put(r, v); print('%s %s: %s' % (pid, unit, g))
    for pid in ('PW-AE01', 'PW-AE10'):
        r = R[pid]; ws.cell(r, C['phase_from_share'], 0.8); note_once(ws, C, r, 'notes', AE_ANCHOR_NOTE)
    print('PW-AE01, PW-AE10: phase_from_share 0.8')
    # dawn: the two fleets put out in column (each row's point becomes a column through it, heading the way it goes)
    for pid, brg in (('PW-AE02', 340), ('PW-AE11', 55)):
        r = R[pid]
        if ws.cell(r, C['geometry']).value == 'point':
            g = column(ws.cell(r, C['lat']).value, ws.cell(r, C['lon']).value, brg, 3.0)
            put(r, {'geometry': 'line', 'lat': g[0][0], 'lon': g[0][1], 'line_end_lat': g[1][0], 'line_end_lon': g[1][1]})
            note_once(ws, C, r, 'coordinate_basis', AE_COL_NOTE); print('%s: column %s' % (pid, g))
    tracks_prepend(wb, 'aegates', {'PW-AE-CAR': ['PW-AE101'], 'PW-AE-ROM': ['PW-AE102']})
    upsert(wb['Routes'], 'route_id', 'RPW-AE2', RPW_AE2); print('route RPW-AE2')
    ws = wb['Phases']; Cp = {c.value: i + 1 for i, c in enumerate(ws[1])}
    for r in range(2, ws.max_row + 1):
        if ws.cell(r, 1).value == 'PH-PW-AE1':
            t = ws.cell(r, Cp['text']).value
            if 'in column' not in t: ws.cell(r, Cp['text'], t + ' Both are drawn coming up in column; no source gives their order of sailing.')
            b = ws.cell(r, Cp['basis']).value
            if 'Drepana' not in b: ws.cell(r, Cp['basis'], b + ' Lutatius drawn from Drepana, whose harbour he held (Polybius 1.59.8; Lazenby p. 152).')
    ws = wb['Playback settings']; camera(ws, 'aegates', CAMERA_AE); settings(ws, 'aegates', {'about.5': (ABOUT_AE5, None, None)})
    wb.save(P)


if __name__ == '__main__':
    ecnomus(); mylae(); aegates()
