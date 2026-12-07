"""C-12 of the Chapter 2 map review (claude/punic-wars-map-review-ch2-prompts.md): `metaurus`, ME1 to ME6.
Safe to run any number of times: rows are found by id; new rows are added once; cells are set to the same values each time.

  python3 pipeline/punic_c12_metaurus_2026_12_06.py
  python3 tools/export_battles.py && python3 tools/build.py

Read first, on Morgan's Mac (printed pages): Polybius 11.1-3 (Paton); Livy 27.47-50 (Penguin pp. 490-494); Lazenby, Hannibal's War,
pp. 188-190; Goldsworthy, The Punic Wars, pp. 240-242 (the prompt's pp. 244-245 were written from memory); Appian, Hannibalic War 52-53 (White).

ME3, ME6, reported to Morgan first (6 Dec 2026). How the battle ended:
  - the Spaniards: most cut down where they stood, attacked front and rear (Polybius 11.1.10-11; Livy 27.48.17); Appian (Hann. 53) has some
    Celtiberians escape, some home and some to Hannibal;
  - the elephants: six killed with their drivers, four broke through and were taken later without their riders (Polybius 11.1.12; Lazenby p. 189);
  - Hasdrubal rode into a Roman cohort and died (Polybius 11.2.1; Livy 27.49.4);
  - the Gauls on the hill: killed or taken at midday, last of all (Livy 27.48.15-17); the Romans plundered the camp and killed many lying drunk
    on their bedding (Polybius 11.3.1); Goldsworthy (p. 242) has them driven from the hill and the camp stormed;
  - the next day the Gauls and Ligurians who had escaped moved off together without leaders, and Livius would not send cavalry after them
    (Livy 27.49.8-9); no source gives their way;
  - Nero ended the fight on the Spaniards' rear (Polybius 11.1.10; Livy 27.48.14; Lazenby p. 189: his force "curled right round the
    Carthaginian right"); that night he started back for Apulia (Livy 27.50.1).
Morgan's answers (6 Dec 2026): the Gauls and Ligurians "Broken, no line"; the result box in a "Short 7th phase, camp taken"; Nero's cohorts
"Sent off from his wing; stay".

Built:
  - the Spaniards (PW-ME-HS) and the elephants (PW-ME-HE) end `destroyed` on a new clash row PWC-82 (on PWE-ME6, won by Rome; on a battle page
    the row draws nothing: F-1), each with a box;
  - the Ligurians (PW-ME-HL) and the Gauls (PW-ME-HG) end `broken` after phase 7, each with a box; no line, the way not being told (the
    Ligurians stand, faded, through phase 7: their box and the elephants' came on together and overlapped);
  - phase 7, "The camp taken" (PH-PW-ME7, PWE-ME7): the Roman right goes up into the camp on the hill, the Gauls are caught there; its box is
    the battle's result (about both sides, so placed as before: SR-59);
  - Nero's cohorts (PW-ME-ND): origin `continues` from the Roman right ("Sent off"); a second route on record (RPW-ME2) from the Spaniards'
    flank round their end to their rear; they stay to the end. RPW-ME1 (behind the Roman line and round its left) was already on record, but
    the symbol did not follow it: a line moving to a line is blended straight across (R-6), so the cohorts slid through the Roman line while
    the route was drawn behind it. PW-ME33 and PW-ME34 are now points (a column on the march, at the middle of the lines they were), so the
    symbol follows both routes and opens out into its line on the Spaniards' rear.
Part B: ME1, the camera plan (5 km over the column and Sena's camps at the opening, easing in to 2 km for the lines); ME2, Nero's arrow runs
a little ahead of him while his route is drawn in behind him (arrows.reach_seconds 2, with the player's fix in app/player.js).
No rating raised. Only `metaurus` changes.
"""
import json, os, openpyxl
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W = os.path.join(ROOT, 'data', 'WarMapper battle data', 'Punic Wars.xlsx')
PB = 'metaurus'
WHO = 'Added by Claude (Opus 5.5) in C-12, 6 Dec 2026'
WHY = "Morgan's map review of Chapter 2 (ME1 to ME6); C-12 (6 Dec 2026)"
TB = ("Livy gives one time of day: it was midday when the killing was at its height (27.48.17). Otherwise no hour is in any source read, and "
      "the row is placed by phase, in the order Livy and Polybius tell it (SR-45).")
SITE = ("Drawn for the playback on the right (south) bank of today's Metauro about four miles above its mouth, by S. Angelo, the site Morgan "
        "adopted on 1 Dec 2026 (PWH-17). The field is not known: Lazenby (S226 pp. 188-189) says only that it was south of the river somewhere "
        "between Fano and Fossombrone, and Goldsworthy (S199 p. 241) that it is unknown. ")
CAMP = ("Where Hasdrubal's camp stood is not known: Livy has him begin to lay it out on a hill above the river bank (27.48.2), and the Gauls "
        "held the hill on his left (27.48.7). It is drawn on that hill, where the page set the Gauls. ")
P7 = 'PH-PW-ME7'

POS = [  # pos_id, unit, geometry, (lat, lon), line_end or None, activity, place, basis, wording, pages
    ('PW-ME42', 'PW-ME-RR', 'line', (43.77350, 13.02450), (43.77850, 13.02450),
     'Up the hill and into the camp', "In Hasdrubal's camp on the high ground above the right bank",
     SITE + CAMP + "Which Roman troops took the camp is not said: drawn as the right wing, the troops facing the hill.",
     "Polybius 11.3.1: having won the battle, the Romans at once plundered the enemy's camp and killed many of the Celts lying drunk and asleep "
     "on their bedding. Livy 27.48.16-17: even the Gauls on the left were beginning to fall; it was midday.",
     'S196 11.3.1; S227 27.48.16-17 (S202 p. 493); S199 p. 242'),
    ('PW-ME43', 'PW-ME-HG', 'point', (43.77580, 13.02150), None,
     'Caught in the camp: many killed drunk and asleep on their bedding, the rest scattered', "In Hasdrubal's camp on the high ground above the right bank",
     SITE + CAMP,
     "Polybius 11.3.1: the Romans plundered the camp and butchered many of the Celts whom they found drunk and asleep on their litter beds. "
     "Livy 27.48.15-17: many Gauls had slipped away in the night and lay asleep in the fields; those at their posts were worn out; at midday, "
     "gasping with thirst and heat, they were killed or taken. 27.49.8-9: the next day the Gauls and Ligurians who had escaped moved off "
     "together without leaders.",
     'S196 11.3.1; S227 27.48.15-17, 27.49.8-9 (S202 pp. 493-494); S199 p. 242'),
]
TO_P7 = ['PW-ME22', 'PW-ME23', 'PW-ME35', 'PW-ME36', 'PW-ME37',   # Roman rows that stand through the new phase
         'PW-ME40']   # and the Ligurians, who leave the field with the Gauls at its end (their box and the elephants' would otherwise come on together)

ROUTES = [  # route_id, unit, from, to, waypoints, basis, wording
    ('RPW-ME2', 'PW-ME-ND', 'PW-ME34', 'PW-ME35', [(43.75930, 13.01780)],
     "From the Spaniards' open flank round the end of their line onto their rear; no source gives the way.",
     "Livy 27.48.14: so quickly was it done that the Romans were round on the rear almost as soon as they had appeared on the flank. "
     "Polybius 11.1.10: the Iberians were attacked in front and in rear. Lazenby p. 189: his force seems to have curled right round the "
     "Carthaginian right."),
]
# ME4: on a phase clock a line moving to a line keeps its shape and is blended straight across, its route drawn beside it (R-6); so Nero's
# cohorts, drawn as lines, slid straight through the Roman line while their route was drawn behind it. As a column (a point) on the march
# they follow the route and open out into their line at its end (player.js move()).
AS_COLUMN = {
    'PW-ME33': (43.77496, 13.03322, "Drawn out of the rear of the right wing as a column (C-12, 6 Dec 2026, ME4: a point, so that on the march it "
                                     "follows its route behind the Roman line; it was a line from 43.77271 to 43.77721 N at 13.03322 E)."),
    'PW-ME34': (43.75873, 13.02296, "On the Spaniards' open flank, south of their line, as a column (C-12, 6 Dec 2026, ME4: a point at the middle "
                                     "of the line it was, 13.02638 to 13.01954 E at 43.75873 N, so that it comes round the Roman left by its route and "
                                     "goes on round the Spaniards' end to their rear)."),
}
RPW_ME1_BASIS = ("Out of the rear of the Roman right, east behind the whole Roman line, south round the end of the Roman left and west onto the "
                 "Spaniards' flank, in the order Polybius (11.1.7) and Livy (27.48.13-14) give; how wide he swung is not said. Checked in C-12 "
                 "(6 Dec 2026, ME4): kept as drawn.")

ENDS = {  # track: end_state, end_event, end_text, end_sources
    'PW-ME-HS': ('destroyed', 'PWC-82',
        "Attacked in front and rear, most of the Spaniards are cut down where they stand (Polybius 11.1.10-11; Livy 27.48.17). Hasdrubal "
        "rides into a Roman cohort and dies fighting (Polybius 11.2.1; Livy 27.49.4). Appian (Hannibalic War 53) has some Celtiberians escape, "
        "some to their homes and some to Hannibal.", 'S196; S227; S203; S226'),
    'PW-ME-HE': ('destroyed', 'PWC-82',
        "Six elephants are killed with their drivers; the other four break through the lines and are taken later, wandering without their "
        "riders (Polybius 11.1.12; Lazenby p. 189). Livy says more were killed by their own drivers than by the enemy (27.49.1-2).",
        'S196; S227; S226'),
    'PW-ME-HL': ('broken', None,
        "Encircled with the Spaniards and cut down (Livy 27.48.17). Only Livy has Ligurians here; Polybius does not mention them, and Lazenby "
        "(p. 189) doubts they were there. The next day those who escaped move off with the Gauls, without leaders, and Livius will not send "
        "his cavalry after them (Livy 27.49.8-9). Which way they went is not told.", 'S227; S196; S226'),
    'PW-ME-HG': ('broken', None,
        "Driven from the hill: worn out by the night march, many are killed or taken at midday (Livy 27.48.15-17), and many more are killed "
        "drunk and asleep when the Romans plunder the camp (Polybius 11.3.1). The next day the survivors move off with the Ligurians, and "
        "Livius lets them go (Livy 27.49.8-9). Which way they went is not told.", 'S227; S196; S199'),
}
ORIGIN_ND = ('continues', 'PW-ME-RR',
             "Unable to get up the hill at the Gauls, Nero takes cohorts from the rear of his right wing, where they can do nothing, and leads "
             "them off behind the line (Polybius 11.1.7; Livy 27.48.13; Lazenby p. 189).", 'S196; S227; S226')
TRACK_ROWS = {'PW-ME-RR': 'PW-ME42', 'PW-ME-HG': 'PW-ME43'}

PH6 = ("Attacked in front and in rear, most of the Spaniards and Ligurians are cut down where they stand. Six elephants are killed and four "
       "break through, to be taken later. Hasdrubal rides into a Roman cohort and dies fighting. The slaughter reaches the Gauls on the hill "
       "last, where there is least fighting.",
       "Polybius 11.1.10-12, 11.2.1; Livy 27.48.14-49.4. Only Livy has Ligurians, and Lazenby (p. 189) doubts they were there.")
NEW_PHASE = (P7, 7, 'The camp taken',
             "The Romans go up the hill and plunder Hasdrubal's camp, killing many Gauls they find lying drunk and asleep on their bedding, and "
             "round up the rest of the prisoners. The next day the Gauls and Ligurians who escaped move off together without leaders, and "
             "Livius will not send his cavalry after them. That night Nero starts back for Apulia.",
             "Polybius 11.3.1-3; Livy 27.48.15-17, 27.49.6-9, 27.50.1; Goldsworthy p. 242 (the Gauls driven from the hill, the camp stormed); "
             "Lazenby pp. 189-190. Where the camp was is not known (Livy 27.48.2: on a hill above the river bank). The numbers of the dead differ "
             "very widely (PWH-59).")
EV6 = ('Hasdrubal falls', 'Hasdrubal falls',
       "Attacked in front and rear, the Spaniards are cut down where they stand. Six elephants are killed; four break through and are taken "
       "later. Hasdrubal rides into a Roman cohort and dies fighting.")
EV7 = ('PWE-ME7', 'The camp taken: a Roman victory', 'The result',
       "A decisive Roman victory: Hasdrubal's army is destroyed and he is dead. Polybius counts not fewer than 10,000 of his men dead against "
       "2,000 Romans, and the prisoners sold for over 300 talents; Livy has 56,000 dead, 5,400 taken and 8,000 Romans and allies killed. "
       "Livius lets the survivors go. That night Nero marches back to face Hannibal.",
       ['PW-ME42', 'PW-ME43'])

CLASH = dict(clash_id='PWC-82', playback_id=PB, event_id='PWE-ME6', kind='fight', won_by='ROM', result_method='stated',
             result=("Nero falls on the flank and rear of the Spaniards; attacked in front and rear, most are cut down where they stand, six elephants "
                     "are killed and four taken, and Hasdrubal dies fighting (Polybius 11.1.10-12, 11.2.1; Livy 27.48.14-49.4)."),
             place="The Carthaginian right, on the right bank of the Metauro", lat=43.76500, lon=13.02350, coord_source='estimate',
             coord_precision_m=1500,
             coordinate_basis="At the Spaniards' place in the last phase (PW-ME39), drawn for the playback: the field is not known (PWH-17)",
             coordinate_confidence='low', overall_confidence='low', source_ids='S196; S227; S226; S199',
             notes=("Pages: Polybius 11.1.10-12, 11.2.1; Livy 27.48.14-49.4 (Penguin pp. 492-493); Lazenby, Hannibal's War, p. 189; Goldsworthy "
                    "p. 242. Added by C-12 (Morgan, 6 Dec 2026) so that the Spaniards and the elephants can end as destroyed; on a battle page the "
                    "row draws nothing (F-1)."),
             review_status="Added by Claude (Opus 5.5) in C-12 at Morgan's word, 6 Dec 2026")

GROUPS = [{'side': 'ROM', 'below': 0.004, 'label': 'Roman army', 'echelon': 'army'},
          {'side': 'CAR', 'below': 0.004, 'label': "Hasdrubal's army", 'echelon': 'army'}]
FIELD = '43.767, 13.027'
KF = [  # at, centre, scale_km, ease_seconds, what
    ('phase:1', '43.716, 13.212; 43.812, 13.030', 5, 3,
     "ME1: the page opens over the river at 5 km with the Roman camps by Sena and Hasdrubal's column on the bank both in view, before the "
     "armies deploy (Morgan's opening for the land battles)"),
    ('phase:2', FIELD, 2, 24,
     'ME1: as Nero and Porcius catch the column and Livius comes up (phase 2), the camera eases in slowly to 2 km on the field for the lines, '
     'and holds while the lines form'),
    ('phase:4', '43.766, 13.026', 1, 8,
     "ME1, ME2: from Hasdrubal's attack the camera eases in to 1 km on the fight, so the lines, Nero's march behind the Roman line and round "
     "its left, and the camp on the hill read at 1440 by 900 (at 2 km the whole fight is about 200 px across); it holds to the end"),
]


def main():
    wb = openpyxl.load_workbook(W)

    def heads(ws): return {c.value: i + 1 for i, c in enumerate(ws[1]) if c.value}

    def find(ws, H, key, val):
        return next((r for r in range(2, ws.max_row + 1) if ws.cell(r, H[key]).value == val), None)

    def put_row(ws, H, r, vals):
        for k, v in vals.items():
            if k in H: ws.cell(r, H[k]).value = v

    def note(ws, H, r, col, add):
        v = ws.cell(r, H[col]).value or ''
        if add.strip() not in v: ws.cell(r, H[col]).value = (v + ' ' + add.strip()).strip()

    # Phases: phase 6's text; a seventh phase
    ws = wb['Phases']; H = heads(ws)
    r = find(ws, H, 'phase_id', 'PH-PW-ME6'); put_row(ws, H, r, {'text': PH6[0], 'basis': PH6[1]})
    pid, n, label, txt, basis = NEW_PHASE
    r = find(ws, H, 'phase_id', pid)
    if r is None:
        r = find(ws, H, 'phase_id', 'PH-PW-ME6') + 1; ws.insert_rows(r)
    put_row(ws, H, r, {'phase_id': pid, 'battle_id': 'METAURUS', 'label': label, 'text': txt, 'basis': basis, 'n': n,
                       'source_ids': 'S196; S227; S226; S199', 'notes': WHO + ' (ME3: the camp taken and the result).'})
    print('Phases: PH-PW-ME6 text; PH-PW-ME7 added')

    # Positions
    ws = wb['Positions']; H = heads(ws)
    for pid, unit, geom, (lat, lon), le, act, place, basis, wording, pages in POS:
        r = find(ws, H, 'pos_id', pid) or ws.max_row + 1
        vals = {'pos_id': pid, 'campaign_id': 'PUN2', 'battle_id': 'METAURUS', 'unit_id': unit, 'time_basis': TB, 'activity': act,
                'place_description': place, 'geometry': geom, 'lat': lat, 'lon': lon,
                'line_end_lat': le[0] if le else None, 'line_end_lon': le[1] if le else None, 'coord_source': 'estimate',
                'coord_precision_m': 1500, 'coordinate_basis': basis, 'coordinate_confidence': 'low', 'source_ids': 'S196; S227; S199',
                'source_wording': wording, 'position_method': 'inferred', 'overall_confidence': 'low', 'review_status': 'Needs review',
                'reviewer_notes': WHO + ' (ME3); written from the pages read on the Mac.', 'source_pages': pages,
                'cross_checked_by': 'S226 pp. 189-190; S199 p. 242', 'phase_from': P7, 'phase_to': P7, 'date_precision': 'day'}
        vals['unit_name'] = '=INDEX(Units!$B:$B,MATCH(D%d,Units!$A:$A,0))' % r
        vals['side'] = '=INDEX(Units!$D:$D,MATCH(D%d,Units!$A:$A,0))' % r
        vals['map_link'] = '=IF(O%d="","",HYPERLINK("https://www.openstreetmap.org/?mlat="&O%d&"&mlon="&P%d&"#map=13/"&O%d&"/"&P%d,"Open map"))' % ((r,) * 5)
        put_row(ws, H, r, vals)
    for pid, (lat, lon, add) in AS_COLUMN.items():
        r = find(ws, H, 'pos_id', pid)
        put_row(ws, H, r, {'geometry': 'point', 'lat': lat, 'lon': lon, 'line_end_lat': None, 'line_end_lon': None})
        note(ws, H, r, 'coordinate_basis', add)
        note(ws, H, r, 'reviewer_notes', 'C-12 (6 Dec 2026, ME4): drawn as a column; see the basis.')
    for pid in TO_P7:
        r = find(ws, H, 'pos_id', pid); ws.cell(r, H['phase_to']).value = P7
        note(ws, H, r, 'reviewer_notes', 'C-12 (6 Dec 2026, ME3): stands through the new phase 7, the camp taken.' if pid != 'PW-ME40' else 'C-12 (6 Dec 2026, ME3): stands through phase 7; the Ligurians leave the field with the Gauls at its end.')
    print('Positions: PW-ME42, PW-ME43 added; %d rows to phase 7' % len(TO_P7))

    # Routes
    ws = wb['Routes']; H = heads(ws)
    for rid, unit, a, b, wp, basis, wording in ROUTES:
        r = find(ws, H, 'route_id', rid) or ws.max_row + 1
        put_row(ws, H, r, {'route_id': rid, 'campaign_id': 'PUN2', 'battle_id': 'METAURUS', 'unit_id': unit, 'kind': 'land', 'from_pos_id': a,
                           'to_pos_id': b, 'waypoints (lat, lon; ...)': '; '.join('%.5f, %.5f' % p for p in wp),
                           'source_ids': 'S196; S227; S226', 'source_wording': wording, 'confidence': 'low', 'playback': 'yes',
                           'route_basis': basis, 'notes': "Drawn for the playback (C-12, 6 Dec 2026; ME4, ME6) on today's ground. Inferred, low."})
    r = find(ws, H, 'route_id', 'RPW-ME1'); ws.cell(r, H['route_basis']).value = RPW_ME1_BASIS
    print('Routes: RPW-ME2 added; RPW-ME1 basis')

    # Tracks
    ws = wb['Tracks']; H = heads(ws)
    def trow(tid): return next(x for x in range(2, ws.max_row + 1) if ws.cell(x, H['playback_id']).value == PB and ws.cell(x, H['track_id']).value == tid)
    for tid, new in TRACK_ROWS.items():
        r = trow(tid); rows = [x.strip() for x in ws.cell(r, H['rows']).value.split(';')]
        if new not in rows: rows.append(new)
        ws.cell(r, H['rows']).value = '; '.join(rows)
    for tid, (st, ev, txt, src) in ENDS.items():
        r = trow(tid); put_row(ws, H, r, {'end_state': st, 'end_event': ev, 'end_text': txt, 'end_sources': src,
                                          'end_approved': "Morgan, 6 Dec 2026 (C-12, ME3)"})
    r = trow('PW-ME-ND')
    put_row(ws, H, r, {'origin': ORIGIN_ND[0], 'origin_track': ORIGIN_ND[1], 'origin_text': ORIGIN_ND[2], 'origin_sources': ORIGIN_ND[3]})
    print('Tracks: RR and HG rows; HS, HE destroyed on PWC-82; HL, HG broken; ND sent off from RR')

    # Events
    ws = wb['Events']; H = heads(ws)
    r = find(ws, H, 'event_id', 'PWE-ME6'); put_row(ws, H, r, {'name': EV6[0], 'playback_label': EV6[1], 'summary': EV6[2]})
    eid, name, label, summ, ids = EV7
    r = find(ws, H, 'event_id', eid)
    if r is None:
        r = find(ws, H, 'event_id', 'PWE-ME6') + 1; ws.insert_rows(r)
    put_row(ws, H, r, {'event_id': eid, 'campaign_id': 'PUN2', 'battle_id': 'METAURUS', 'time_earliest': '-0206-06-22', 'time_latest': '-0206-06-22',
                       'name': name, 'summary': summ, 'pos_ids': '; '.join(ids), 'source_ids': 'S196; S227; S226; S199', 'timeline': 'name',
                       'playback_label': label, 'phase_from': P7, 'date_precision': 'day',
                       'notes': WHO + " (ME3: the battle's result box; about both sides, so no box_side)."})
    print('Events: PWE-ME6 text; PWE-ME7 added')

    # Clashes
    ws = wb['Clashes']; H = heads(ws)
    r = find(ws, H, 'clash_id', CLASH['clash_id']) or ws.max_row + 1
    put_row(ws, H, r, CLASH)
    print('Clashes: PWC-82')

    # Playbacks: a seventh phase on the clock
    ws = wb['Playbacks']; H = heads(ws)
    r = find(ws, H, 'playback_id', PB)
    ws.cell(r, H['time_end']).value = '-0206-06-22 07:00'
    ws.cell(r, H['opening_text']).value = ws.cell(r, H['opening_text']).value.replace('told in six phases', 'told in seven phases')

    # Playback settings: the camera plan; the arrow ahead
    ws = wb['Playback settings']; H = heads(ws)

    def put(key, val, what=None, why=None):
        r = next((x for x in range(2, ws.max_row + 1) if ws.cell(x, H['playback_id']).value == PB and ws.cell(x, H['setting']).value == key), None)
        if r is None:
            r = max(x for x in range(2, ws.max_row + 1) if ws.cell(x, H['playback_id']).value == PB) + 1; ws.insert_rows(r)
            ws.cell(r, H['playback_id'], PB); ws.cell(r, H['setting'], key)
        ws.cell(r, H['value'], val)
        if what: ws.cell(r, H['what it does'], what)
        if why: ws.cell(r, H['why'], why)
    for i, (at, c, km, ease, what) in enumerate(KF, 1):
        put('camera.keyframes.%d.at' % i, at, what, WHY)
        put('camera.keyframes.%d.centre' % i, c)
        put('camera.keyframes.%d.scale_km' % i, km)
        put('camera.keyframes.%d.ease_seconds' % i, ease)
    for x in range(ws.max_row, 1, -1):   # keyframes beyond the plan, if an earlier run of this script set more
        s = str(ws.cell(x, H['setting']).value or '')
        if ws.cell(x, H['playback_id']).value == PB and s.startswith('camera.keyframes.') and int(s.split('.')[2]) > len(KF): ws.delete_rows(x)
    put('groups', json.dumps(GROUPS), 'Zoomed right out (below this many screen pixels to a metre) each side is one symbol',
        WHY + ": the plan's 5 km opening on a phone (about 150 m to a pixel) was below 0.012, so each army was one symbol and the column "
        "and the camps could not be told apart; 0.004, as on the Trebia and Trasimene (C-5, C-7). Was 0.012 (Sessions 10 and 11).")
    put('arrows.reach_seconds', 2,
        "ME2: Nero's arrow runs about 2 seconds of play (10 minutes of the phase clock) ahead of him while he moves, so his route is seen "
        "drawn in behind him as he goes, not shown whole at once (the preset's 6 s is a whole 25-minute move)", WHY)
    print('Playback settings: %d keyframes; arrows.reach_seconds; Playbacks: time_end, opening text' % len(KF))
    wb.save(W)


if __name__ == '__main__':
    main()
