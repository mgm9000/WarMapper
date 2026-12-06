"""C-8 of the Chapter 2 map review (claude/punic-wars-map-review-ch2-prompts.md): `pw2-italy-217-216` (2c-2), IT1 and IT2.
Safe to run any number of times: rows are found by id; new rows are added once; cells are set to the same values each time.

  python3 pipeline/punic_c8_italy_2026_12_06.py
  ITINERE=<itinere_roads.geojson> python3 pipeline/route_infer.py --routes RPW-T2c2-GS-03,RPW-T2c2-GS-06 --write
  python3 tools/export_battles.py && python3 tools/build.py

IT1, Morgan's answer (6 Dec 2026): "(a) Short visit": the Spanish moves stay on this page; the camera goes to Spain for the battle of the Ebro
in July 217 and for the Scipios' advance to Saguntum in the autumn, with a box each, then back to Italy.

The split (TR-18, W-22 b): Gnaeus Scipio's track T2c2-GS was his fleet and his army in one, so after the sea fight the galley walked inland to
Dertosa and Saguntum. Read first (6 Dec 2026):
  Polybius 3.76.11-13 (Hasdrubal winters at New Carthage; Gnaeus gathers his land and sea forces at Tarraco for the winter), 3.95.2-5 (Hasdrubal's
    40 ships under Hamilcar from New Carthage, his army along the shore; Gnaeus will not meet him on land, puts the best of his soldiers aboard
    35 ships as marines), 3.96 (the fight), 3.97.1-4 (Publius sent with 20 ships after the news of the victory; he joins his brother; the Romans
    had never before crossed the Ebro), 3.97.5-6 (the brothers cross, and camp about 40 stades from Saguntum by the temple of Aphrodite, a place
    supplied by sea, "for their fleet was coasting down parallel with them"). Perseus (Paton); section numbers as Paton's chapters run.
  Livy 22.19.4-5 (Scipio embarks some of his best troops; two days out of Tarraco), 22.22.1-3 (Publius with 30 ships, 8,000 men and supplies,
    anchors at Tarraco, lands his troops and joins his brother; they cross the Ebro and march on Saguntum); Penguin p. 118.
  Lazenby, Hannibal's War, pp. 126-128 (Gnaeus wintered at Tarraco with all his forces; the naval battle; Publius sent with twenty ships; the
    brothers cross the Ebro and camp near the temple of Aphrodite about 7 km from Saguntum; Livy's land campaigns before Publius are probably
    unhistorical, the fleet's raids make sense).
  Goldsworthy pp. 248-249 (Gnaeus wintered with the bulk of his army at Tarraco; thirty-five ships loaded with marines picked from the legions;
    Publius arrived late in 217 with twenty or thirty warships and 8,000 men; the brothers pushed across the Ebro towards Saguntum).
The books do not differ, and neither says where the fleet was after the battle. The prompt guessed it stayed at Tarraco or the Ebro; Polybius
3.97.6 has it coast down with the army to the camp by Saguntum, so it is drawn so (inferred, low).

Built:
  - PW-T2c2-GS becomes Gnaeus Scipio's fleet alone (rows GS-01, 02, 03 and a new GS-06 off the camp by Saguntum). GS-03 (back at Tarraco
    with the prizes) is dated two days after the fight, as the voyage out took two days (Polybius 3.95.5; Livy 22.19.5): an ordering date.
  - A new ground force, PW-T2c2-SA, "the Scipios' army": T2c2-SA-01 in winter quarters at Tarraco (the opening); T2c2-SA-02 its picked men
    aboard the fleet as marines in the fight off the Ebro (Polybius 3.95.5; the ship mark under its frame, as R-9 drew Regulus's army; this is
    also what ties the force to an event on the map, the connection rule, SR-33); T2c2-SA-03 back at Tarraco; T2c2-SA-04 Publius lands at
    Tarraco and joins (Livy 22.22.2), then the old rows GS-04 (over the Ebro by Dertosa) and GS-05 (the camp by Saguntum), now its own; their
    routes RPW-T2c2-GS-04 (from SA-02) and GS-05 move to it with their lines unchanged.
  - The autumn rows are ordered in the quiet month in Italy (Hannibal at Gerunium, 6 Sep to 10 Oct, before Minucius's fight), so the camera can
    visit Spain without missing a fight in Italy. Polybius tells the Scipios' advance (3.97-99) before Hannibal's march to Gerunium (3.100) and
    Minucius (3.101-105); Goldsworthy (p. 249) says Publius came late in 217. The days are the playback's ordering, never printed.
  - Origins (SR-55) for the four Spanish forces, each `start` (in winter quarters when the year opens).
  - Callouts on the moves; `boxes.callout` on this page for the two Roman tracks in Spain only (a new optional list, `boxes.callout.tracks`),
    so the advance to Saguntum has its box (Morgan's (a): "a box each"; the Ebro's box is its clash's).
IT2 and the Fabian months: the camera plan (Part B), `camera.fit` off (each keyframe shows its own ground).
No rating raised. New ids: unit PW-T2c2-SA, assignment A551, positions T2c2-SA-01 to SA-04, T2c2-GS-06, routes RPW-T2c2-GS-06, RPW-T2c2-SA-02, SA-03.
"""
import os, json, openpyxl
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W = os.path.join(ROOT, 'data', 'WarMapper battle data', 'Punic Wars.xlsx')
PB = 'pw2-italy-217-216'
WHY = "Morgan's map review of Chapter 2 (IT1, IT2); C-8 (6 Dec 2026)"
BY = 'C-8 (6 Dec 2026, IT1; Morgan: "(a) Short visit"). Written by Claude (Opus 5.5).'
TS = "The playback's ordering inside the year, season or month the sources give; never printed as a day."
TARRACO = (41.11689, 1.25834)


def day(d):
    return {'start_earliest': d, 'start_latest': d, 'end_earliest': d, 'end_latest': d}


NEW_POS = {
    'T2c2-SA-01': dict(day('-0216-06-25'), unit_id='PW-T2c2-SA',
        activity='In winter quarters at Tarraco; the best men go aboard the fleet as marines (Polybius 3.95.4-5)',
        place_description='Tarraco (modern Tarragona)', lat=TARRACO[0], lon=TARRACO[1], coord_source='modern_map', coord_precision_m=5000,
        coordinate_basis=('Names index PN-TARRACO (Tarragona; Pleiades representative point (S186)). Gnaeus gathered his land and sea forces at '
                          'Tarraco for the winter (Polybius 3.76.11-13; Lazenby p. 126; Goldsworthy p. 248). In the summer he would not meet '
                          'Hasdrubal on land and sent the best of his men to sea as marines (Polybius 3.95.4-5; Livy 22.19.4): no source says '
                          'where the rest of the army stood, so it is drawn at its winter quarters.'),
        coordinate_confidence='low', source_ids='S196; S227; S202; S226; S199; S186',
        source_wording=("Polybius 3.76.13: he collected his land and sea forces together in Tarraco, and there took up his winter quarters. "
                        "3.95.5: he gave up the idea of meeting them by land."),
        position_method='inferred', overall_confidence='low',
        source_pages='S196 3.76.11-13, 3.95.4-5; S227 22.19.4; S202 p. 115; S226 p. 126; S199 p. 248',
        callout='The Scipios\' army: Wintered at Tarraco; Gnaeus will not meet Hasdrubal on land and sends his best men to sea as marines (Polybius 3.95.4-5).',
        notes='Tied to PWC-34 (the marines aboard the fleet).'),
    'T2c2-SA-02': dict(day('-0216-07-10'), unit_id='PW-T2c2-SA',
        activity='The picked men fight aboard the fleet as marines off the mouth of the Ebro (Polybius 3.95.5)',
        place_description='Iberus (at sea off the mouth of the Ebro)', lat=40.68, lon=0.75, coord_source='estimate', coord_precision_m=12000,
        coordinate_basis=('At sea off the mouth of the Ebro, the fleet\'s place in the fight (T2c2-GS-02; PWC-34). Gnaeus put the best men of his '
                          'land forces aboard as marines (Polybius 3.95.5; Livy 22.19.4; Goldsworthy p. 248): the army\'s one symbol goes with them '
                          '(the ship mark under its frame, SR-53), as the sources name no other part of it that summer.'),
        coordinate_confidence='low', source_ids='S196; S227; S202; S199',
        source_wording='Polybius 3.95.5: taking on board the best men he could get from his land forces to serve as marines.',
        position_method='inferred', overall_confidence='low',
        source_pages='S196 3.95.5-3.96.6; S227 22.19.4-20.2; S202 pp. 115-116; S199 p. 248',
        callout="The Scipios' army: Its best men fight aboard the fleet as marines (Polybius 3.95.5).",
        notes='Tied to PWC-34.'),
    'T2c2-SA-03': dict(day('-0216-07-12'), unit_id='PW-T2c2-SA',
        activity='Back at Tarraco with the fleet',
        place_description='Tarraco (modern Tarragona)', lat=TARRACO[0], lon=TARRACO[1], coord_source='modern_map', coord_precision_m=5000,
        coordinate_basis=('Names index PN-TARRACO. No source says where the marines went after the fight: drawn back at the army\'s base with '
                          'the fleet (T2c2-GS-03), an ordering date.'),
        coordinate_confidence='low', source_ids='S196; S186', source_wording='',
        position_method='inferred', overall_confidence='low', source_pages='S196 3.96.6',
        callout="The Scipios' army: The marines come back to Tarraco with the fleet and its prizes.", notes=None),
    'T2c2-SA-04': dict(day('-0216-09-10'), unit_id='PW-T2c2-SA',
        activity='Publius Scipio lands at Tarraco and joins his brother (Polybius 3.97.2-4; Livy 22.22.1-2)',
        place_description='Tarraco (modern Tarragona)', lat=TARRACO[0], lon=TARRACO[1], coord_source='modern_map', coord_precision_m=5000,
        coordinate_basis=('Names index PN-TARRACO. Livy (22.22.2) has Publius anchor at Tarraco, land his troops and set out to join his brother; '
                          'Polybius (3.97.4) has him join Gnaeus and names no place. The day is the ordering inside the autumn (Goldsworthy '
                          'p. 249: late 217), set in the quiet month in Italy, after Hannibal camps at Gerunium.'),
        coordinate_confidence='low', source_ids='S196; S227; S202; S226; S199; S186',
        source_wording=("Polybius 3.97.4: when he arrived in Iberia, he effected a junction with his brother. Livy 22.22.2: there Scipio "
                        "disembarked his troops and set out to join his brother."),
        position_method='inferred', overall_confidence='low',
        source_pages='S196 3.97.1-4; S227 22.22.1-2; S202 p. 118; S226 p. 127; S199 p. 249',
        callout=('The Scipios\' army: Publius Scipio lands at Tarraco with 20 ships (Livy: 30, and 8,000 men) and joins his brother '
                 '(Polybius 3.97.2-4; Livy 22.22.1-2).'),
        notes='Tied to PWE-73.'),
    'T2c2-GS-06': dict(day('-0216-09-18'), unit_id='PW-T2c2-GS',
        activity='Coasts down beside the army to the camp by Saguntum (Polybius 3.97.6)',
        place_description='At sea off the Scipios\' camp by Saguntum',
        lat=39.70, lon=-0.13, coord_source='estimate', coord_precision_m=10000,
        coordinate_basis=('Polybius 3.97.6: the camp by the temple of Aphrodite was chosen to be supplied by sea, for the fleet was coasting '
                          'down parallel with the army. No source places the ships: drawn off the coast opposite the camp (T2c2-GS-05).'),
        coordinate_confidence='low', source_ids='S196; S226',
        source_wording='Polybius 3.97.6: for their fleet was coasting down parallel with them.',
        position_method='inferred', overall_confidence='low',
        source_pages='S196 3.97.6; S226 p. 128',
        callout='Cn. Scipio\'s fleet: Coasts down beside the army, so the camp by Saguntum can be supplied by sea (Polybius 3.97.6).',
        notes='Tied to PWE-73.'),
}

# rows that exist: what changes (the army's two rows move to PW-T2c2-SA; dates are ordering only)
EDIT_POS = {
    'T2c2-GS-01': dict(activity='Tarraco, its winter quarters (Polybius 3.76.13, 3.95.4-5)',
                       callout='Cn. Scipio\'s fleet: 35 ships at Tarraco, with the best of the army aboard as marines (Polybius 3.95.5).'),
    'T2c2-GS-03': dict(day('-0216-07-12'),
                       coordinate_basis=('Names index PN-TARRACO (Tarragona; Pleiades representative point (S186)). No source says where the fleet went '
                                         'after the fight (Polybius 3.96.6: it sailed away; Livy 22.20.3 has it raid the coast to the south): drawn back '
                                         'at its base, two days after the fight, as the voyage out took two days (Polybius 3.95.5). An ordering date.'),
                       callout='Cn. Scipio\'s fleet: Back with 25 captured ships (Polybius 3.96.6; Livy 22.20.2).'),
    'T2c2-GS-04': dict(day('-0216-09-14'), unit_id='PW-T2c2-SA',
                       activity='Over the Ebro, the first Roman army to cross it (Polybius 3.97.5)',
                       callout='The Scipios\' army: The brothers cross the Ebro, which no Roman army had crossed before (Polybius 3.97.5; Livy 22.22.3).',
                       source_pages='S196 3.97.5; S227 22.22.3; S202 p. 118; S226 p. 128; S199 p. 249'),
    'T2c2-GS-05': dict(day('-0216-09-18'), unit_id='PW-T2c2-SA',
                       callout=('The Scipios\' army: Camp by the temple of Aphrodite, about 40 stades (7 km) from Saguntum, supplied by the fleet '
                                '(Polybius 3.97.6; Lazenby p. 128).'),
                       source_pages='S196 3.97.6; S227 22.22.3; S202 p. 118; S226 p. 128; S199 p. 249'),
}

UNIT_SA = {'unit_id': 'PW-T2c2-SA', 'unit_name': "The Scipios' army in Spain", 'map_label': 'Scipios', 'side_id': 'PUN-ROM', 'nation': 'Rome',
           'branch': 'Infantry', 'echelon': 'Army', 'source_ids': 'S196; S227; S202; S226; S199', 'sourced?': 'yes',
           'notes': ("C-8 (6 Dec 2026; TR-18, W-22 b): Gnaeus Scipio's army, apart from his fleet (PW-T2c2-GS). Wintered at Tarraco (Polybius "
                     "3.76.13); joined by Publius Scipio in the autumn of 217 (Polybius 3.97.4; Livy 22.22.2: 8,000 men); crosses the Ebro and "
                     "camps by Saguntum (Polybius 3.97.5-6). Size: no figure for Gnaeus's army in the sources read.")}
UNIT_GS = {'unit_name': "Gnaeus Scipio's fleet", 'map_label': "Scipio's fleet",
           'notes': ("One symbol for the force as the sources name it (the connection rule). Commander(s): Cn. Cornelius Scipio; from autumn 217 "
                     "with his brother Publius. Size: 35 ships (Polybius 3.95.5); Publius brings 20 more (Polybius 3.97.2; Livy 22.22.1: 30). "
                     "C-8 (6 Dec 2026): the fleet alone; the army is PW-T2c2-SA.")}
ASSIGN = {'assign_id': 'A551', 'unit_id': 'PW-T2c2-SA', 'commander': 'Cn. Cornelius Scipio; from autumn 217 with his brother Publius',
          'strength / equipment': 'no figure for Gnaeus\'s army; Publius brings 8,000 men (Livy 22.22.1)', 'valid_from': '-0216-06-25',
          'valid_to': '-0216-09-18', 'source_ids': 'S196; S227; S202; S226; S199',
          'notes': 'C-8 row (track T2c2-SA): the army, split from the fleet (A503).'}

ORIGIN = {  # track: text, sources
    'T2c2-GS': ('In winter quarters at Tarraco with the army (Polybius 3.76.13).', 'S196; S226'),
    'T2c2-SA': ('In winter quarters at Tarraco (Polybius 3.76.13; Lazenby p. 126; Goldsworthy p. 248).', 'S196; S226; S199'),
    'T2c2-HD': ('Wintered at New Carthage and leads his army out in the spring (Polybius 3.76.11, 3.95.2).', 'S196'),
    'T2c2-HF': ('Repaired and manned at New Carthage over the winter (Polybius 3.95.2).', 'S196'),
}

# End states (SR-55) for the three Italian detachments that otherwise stand faded to the end of the page, far from the camps on the Aufidus,
# each from its sources; and Minucius's origin (he takes half the army: Polybius 3.103.7-8).
END = {  # track: state, event, into, text, sources
    'T2c2-CE': ('destroyed', 'PWC-30', None,
                "Centenius's 4,000 horse: nearly half killed at the first encounter, the rest taken next day on a hill (Polybius 3.86.4-5).", 'S196'),
    'T2c2-MA': ('merges', None, 'T2c2-HA',
                'Maharbal rejoins Hannibal\'s army with the spearmen and the horse he was sent with (Polybius 3.86.4).', 'S196'),
    'T2c2-MI': ('merges', None, 'T2c2-RO',
                'Saved by Fabius, Minucius\'s half of the army joins his camp again (Polybius 3.105.10).', 'S196'),
}
ORIGIN_MI = ('continues', 'T2c2-RO', 'Minucius, made equal to the dictator, takes half the army and camps apart (Polybius 3.103.7-8).', 'S196')

KF = [  # at, centre, scale_km, ease_seconds, what
    ('-0216-06-22', '43.05, 12.75', 50, 3,
     'The opening: after the lake. Trasimene, Ariminum and the Plestine marsh in view at 50 km (Centenius, then Hannibal into Umbria)'),
    ('-0216-06-28', '42.40, 13.70', 100, 6,
     'The Fabian months at 100 km: Hannibal through Umbria and Picenum to the Adriatic, Fabius taking over at Narnia, Rome in view'),
    ('-0216-07-02', '39.45, 0.40', 100, 4,
     'IT1 (a): to Spain for the battle of the Ebro (PWC-34): Hasdrubal and the fleet up the coast from New Carthage, Scipio from Tarraco'),
    ('-0216-07-15', '42.00, 14.20', 100, 5,
     'Back to Italy at 100 km after the fleet is home with its prizes: Hannibal down the Adriatic into Apulia, Fabius from Tibur'),
    ('-0216-08-02', '41.35, 14.75', 50, 6,
     'At 50 km: Apulia, Samnium and the Falernian plain (Aecae, the oxen at the pass, back over the Matese to Gerunium)'),
    ('-0216-09-06', '39.25, 0.50', 100, 4,
     'IT1 (a): to Spain, while Hannibal is at Gerunium: Publius joins at Tarraco, the brothers cross the Ebro and camp by Saguntum'),
    ('-0216-09-23', '41.68, 15.10', 50, 5,
     'Back to Gerunium at 50 km before Minucius takes the hill (PWC-32) and is ambushed (PWC-33); then the winter'),
    ('-0215-05-20', '41.50, 15.65', 50, 5,
     'IT2: from Gerunium the camera centres on the march to Cannae at 50 km: Hannibal to the citadel of Cannae'),
    ('-0215-07-24', '41.40, 15.90', 50, 4,
     'IT2: the consuls come up from the north-west with the new legions and follow Hannibal toward the Aufidus'),
    ('-0215-07-29', '41.32, 16.12', 20, 6,
     'IT2: the camps on the Aufidus at 20 km (Varro\'s day, the two Roman camps), to hand over to cannae'),
]


def main():
    wb = openpyxl.load_workbook(W)

    def heads(ws): return {c.value: i + 1 for i, c in enumerate(ws[1]) if c.value}

    def find(ws, H, cond): return next((r for r in range(2, ws.max_row + 1) if cond(lambda k: ws.cell(r, H[k]).value)), None)

    def note(ws, H, r, col, add):
        n = str(ws.cell(r, H[col]).value or '')
        if add not in n: ws.cell(r, H[col]).value = (n + ' ' + add).strip()

    # Positions
    ws = wb['Positions']; H = heads(ws)
    for pid, vals in EDIT_POS.items():
        r = find(ws, H, lambda g: g('pos_id') == pid); assert r, pid
        for k, v in vals.items(): ws.cell(r, H[k]).value = v
        note(ws, H, r, 'reviewer_notes', BY)
    tmpl = find(ws, H, lambda g: g('pos_id') == 'T2c2-GS-01')
    for pid, vals in NEW_POS.items():
        r = find(ws, H, lambda g: g('pos_id') == pid)
        if r is None: r = ws.max_row + 1
        for k in ('campaign_id', 'geometry', 'time_basis'):
            ws.cell(r, H[k]).value = ws.cell(tmpl, H[k]).value
        ws.cell(r, H['pos_id']).value = pid
        ws.cell(r, H['time_basis']).value = TS
        ws.cell(r, H['unit_name']).value = '=INDEX(Units!$B:$B,MATCH(D%d,Units!$A:$A,0))' % r
        ws.cell(r, H['side']).value = '=INDEX(Units!$D:$D,MATCH(D%d,Units!$A:$A,0))' % r
        ws.cell(r, H['map_link']).value = ('=IF(O%d="","",HYPERLINK("https://www.openstreetmap.org/?mlat="&O%d&"&mlon="&P%d&"#map=9/"&O%d&"/"&P%d,"Open map"))'
                                          % ((r,) * 5))
        for k, v in vals.items(): ws.cell(r, H[k]).value = v
        ws.cell(r, H['review_status']).value = "Proposed by Opus (C-8), 6 Dec 2026, for Morgan's map review of Chapter 2 (IT1)"
        ws.cell(r, H['reviewer_notes']).value = BY
    print('Positions: %d edited, %d new' % (len(EDIT_POS), len(NEW_POS)))

    # Routes: the army's two marches move to the army (lines unchanged); the fleet's new voyage to the camp (route_infer.py draws it)
    ws = wb['Routes']; H = heads(ws); WP = 'waypoints (lat, lon; ...)'
    r = find(ws, H, lambda g: g('route_id') == 'RPW-T2c2-GS-04'); assert r
    ws.cell(r, H['unit_id']).value = 'PW-T2c2-SA'; ws.cell(r, H['from_pos_id']).value = 'T2c2-SA-04'
    note(ws, H, r, 'notes', 'C-8 (6 Dec 2026): the march of the Scipios\' army (PW-T2c2-SA) from Tarraco (T2c2-SA-04); the line is R-4\'s, unchanged.')
    r = find(ws, H, lambda g: g('route_id') == 'RPW-T2c2-GS-05'); assert r
    ws.cell(r, H['unit_id']).value = 'PW-T2c2-SA'
    note(ws, H, r, 'notes', 'C-8 (6 Dec 2026): the march of the Scipios\' army (PW-T2c2-SA); the line is R-4\'s, unchanged.')
    src = find(ws, H, lambda g: g('route_id') == 'RPW-T2c2-GS-03'); assert src
    r = find(ws, H, lambda g: g('route_id') == 'RPW-T2c2-GS-06')
    if r is None:
        r = ws.max_row + 1
        for c in range(1, ws.max_column + 1): ws.cell(r, c).value = ws.cell(src, c).value
        ws.cell(r, H['route_id']).value = 'RPW-T2c2-GS-06'
        ws.cell(r, H['from_pos_id']).value = 'T2c2-GS-03'; ws.cell(r, H['to_pos_id']).value = 'T2c2-GS-06'
        ws.cell(r, H[WP]).value = '%.5f, %.5f; %.5f, %.5f' % (TARRACO[0], TARRACO[1], 39.70, -0.13)
        ws.cell(r, H['source_ids']).value = 'S196'
        ws.cell(r, H['notes']).value = ('C-8 (6 Dec 2026): the fleet coasts down beside the army to the camp by Saguntum (Polybius 3.97.6); '
                                        'the line by the route method (SR-56); no source gives the course.')
    for nid, fid, a, b in (('RPW-T2c2-SA-02', 'RPW-T2c2-GS-02', 'T2c2-SA-01', 'T2c2-SA-02'), ('RPW-T2c2-SA-03', 'RPW-T2c2-GS-03', 'T2c2-SA-02', 'T2c2-SA-03')):
        f = find(ws, H, lambda g: g('route_id') == fid); assert f
        r = find(ws, H, lambda g: g('route_id') == nid) or ws.max_row + 1
        for c in range(1, ws.max_column + 1): ws.cell(r, c).value = ws.cell(f, c).value
        ws.cell(r, H['route_id']).value = nid; ws.cell(r, H['unit_id']).value = 'PW-T2c2-SA'
        ws.cell(r, H['from_pos_id']).value = a; ws.cell(r, H['to_pos_id']).value = b
        ws.cell(r, H['notes']).value = ('C-8 (6 Dec 2026): the marines aboard the fleet (Polybius 3.95.5): the fleet\'s own line (%s), '
                                        'copied so the army\'s symbol sails with it.' % fid)
    print('Routes: RPW-T2c2-GS-04 and GS-05 to PW-T2c2-SA; RPW-T2c2-GS-06, RPW-T2c2-SA-02, RPW-T2c2-SA-03 (new)')

    # Units and Assignments
    ws = wb['Units']; H = heads(ws)
    r = find(ws, H, lambda g: g('unit_id') == 'PW-T2c2-GS'); assert r
    for k, v in UNIT_GS.items(): ws.cell(r, H[k]).value = v
    r2 = find(ws, H, lambda g: g('unit_id') == 'PW-T2c2-SA')
    if r2 is None: ws.insert_rows(r + 1); r2 = r + 1
    for k, v in UNIT_SA.items(): ws.cell(r2, H[k]).value = v
    ws = wb['Assignments']; H = heads(ws)
    r = find(ws, H, lambda g: g('assign_id') == 'A551') or ws.max_row + 1
    for k, v in ASSIGN.items(): ws.cell(r, H[k]).value = v
    r = find(ws, H, lambda g: g('assign_id') == 'A503'); assert r
    ws.cell(r, H['strength / equipment']).value = '35 ships (Polybius 3.95.5); Publius brings 20 more (Polybius 3.97.2; Livy 22.22.1: 30)'
    note(ws, H, r, 'notes', 'C-8 (6 Dec 2026): the fleet alone; the army is A551.')
    print('Units: PW-T2c2-GS (the fleet), PW-T2c2-SA (new); Assignments: A551 (new), A503')

    # Tracks
    ws = wb['Tracks']; H = heads(ws)
    r = find(ws, H, lambda g: g('playback_id') == PB and g('track_id') == 'T2c2-GS'); assert r
    ws.cell(r, H['rows']).value = 'T2c2-GS-01; T2c2-GS-02; T2c2-GS-03; T2c2-GS-06'
    ws.cell(r, H['label']).value = "Scipio's fleet"; ws.cell(r, H['echelon']).value = 'fleet'
    r2 = find(ws, H, lambda g: g('playback_id') == PB and g('track_id') == 'T2c2-SA')
    if r2 is None: ws.insert_rows(r + 1); r2 = r + 1
    for k, v in (('playback_id', PB), ('track_id', 'T2c2-SA'), ('unit_id', 'PW-T2c2-SA'),
                 ('rows', 'T2c2-SA-01; T2c2-SA-02; T2c2-SA-03; T2c2-SA-04; T2c2-GS-04; T2c2-GS-05'), ('label', 'Scipios'), ('echelon', 'army'), ('end_state', 'stays')):
        ws.cell(r2, H[k]).value = v
    for tid, (text, srcs) in ORIGIN.items():
        r = find(ws, H, lambda g: g('playback_id') == PB and g('track_id') == tid); assert r, tid
        ws.cell(r, H['origin']).value = 'start'; ws.cell(r, H['origin_text']).value = text; ws.cell(r, H['origin_sources']).value = srcs
    for tid, (st, ev, into, text, srcs) in END.items():
        r = find(ws, H, lambda g: g('playback_id') == PB and g('track_id') == tid); assert r, tid
        ws.cell(r, H['end_state']).value = st; ws.cell(r, H['end_event']).value = ev; ws.cell(r, H['end_into']).value = into
        ws.cell(r, H['end_text']).value = text; ws.cell(r, H['end_sources']).value = srcs
    r = find(ws, H, lambda g: g('playback_id') == PB and g('track_id') == 'T2c2-MI'); assert r
    for k, v in zip(('origin', 'origin_track', 'origin_text', 'origin_sources'), ORIGIN_MI): ws.cell(r, H[k]).value = v
    print('Tracks: T2c2-GS rows; T2c2-SA (new); origins for %d forces; end states for %d' % (len(ORIGIN) + 1, len(END)))

    # Events: the Saguntum advance and the hostages in the quiet month in Italy (ordering only); the Ebro names the army's marines
    ws = wb['Events']; H = heads(ws)
    for eid, at in (('PWE-73', '-0216-09-18'), ('PWE-74', '-0216-09-21')):
        r = find(ws, H, lambda g: g('event_id') == eid); assert r, eid
        ws.cell(r, H['playback_at']).value = at
        note(ws, H, r, 'notes', 'C-8 (6 Dec 2026): shown in the quiet month in Italy, as Polybius tells it (3.97-99) before Gerunium (3.100).')
    r = find(ws, H, lambda g: g('event_id') == 'PWC-34'); ids = [x.strip() for x in str(ws.cell(r, H['pos_ids']).value or '').split(';') if x.strip()]
    if 'T2c2-SA-02' not in ids: ws.cell(r, H['pos_ids']).value = '; '.join(ids + ['T2c2-SA-02'])
    # PWE-73 names no rows: the connection rule ties a waypoint only to a clash or a change of hands (D-55); the rows say "Tied to PWE-73"
    r = find(ws, H, lambda g: g('event_id') == 'PWE-73'); ws.cell(r, H['pos_ids']).value = None
    print('Events: PWE-73, PWE-74')

    # Playback settings: the camera plan, camera.fit off, the move boxes for the Romans in Spain
    ws = wb['Playback settings']; H = heads(ws)

    def put(key, val, what=None, why=None):
        r = find(ws, H, lambda g: g('playback_id') == PB and g('setting') == key)
        if r is None:
            r = max(x for x in range(2, ws.max_row + 1) if ws.cell(x, H['playback_id']).value == PB) + 1; ws.insert_rows(r)
            ws.cell(r, H['playback_id'], PB); ws.cell(r, H['setting'], key)
        ws.cell(r, H['value'], val)
        if what: ws.cell(r, H['what it does'], what)
        if why: ws.cell(r, H['why'], why)
    for r in reversed(range(2, ws.max_row + 1)):   # a keyframe numbered past the plan (an earlier draft of it) goes
        k = str(ws.cell(r, H['setting']).value or '')
        if ws.cell(r, H['playback_id']).value == PB and k.startswith('camera.keyframes.') and int(k.split('.')[2]) > len(KF): ws.delete_rows(r)
    for i, (at, c, km, ease, what) in enumerate(KF, 1):
        put('camera.keyframes.%d.at' % i, at, what, WHY)
        put('camera.keyframes.%d.centre' % i, c)
        put('camera.keyframes.%d.scale_km' % i, km)
        put('camera.keyframes.%d.ease_seconds' % i, ease)
    put('camera.fit', False, 'Off: each keyframe shows its own ground, not widened to take in Italy while the camera is in Spain, or Spain while in Italy',
        'C-8 (6 Dec 2026): Morgan\'s IT1 (a), a short visit to Spain, and the Fabian months at 50 to 100 km')
    put('boxes.callout.seconds', 3, "A move's box (its waypoint's callout) shows for this long as its force arrives, as well as at the leg's end",
        'C-8 (6 Dec 2026), Morgan\'s IT1 (a): "a box each" for the visits to Spain; TR-30')
    put('boxes.callout.tracks', json.dumps(['T2c2-GS', 'T2c2-SA']),
        'Only these forces\' moves show their box as they arrive (the Romans in Spain); every other callout shows at its leg\'s end as before',
        'C-8 (6 Dec 2026), Morgan\'s IT1 (a)')
    print('Playback settings: %d keyframes, camera.fit, boxes.callout.seconds, boxes.callout.tracks' % len(KF))
    wb.save(W)


if __name__ == '__main__':
    main()
