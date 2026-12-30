"""The ancient-world test (30 Nov 2026, Session 1 of claude/punic-wars-prompt.md): a made-up chapter on BCE dates, to try what the Punic Wars
need without any of Morgan's data. Everything here is invented: a "Test war" of three sides (Red, Purple, Black) on today's ground of the
Mediterranean, with made-up places, forces and dates. None of it is history.

  python3 tests/orientation/make_punic_demo.py     write tests/orientation/demo-punic-campaign and demo-punic-battle, and run the checks

What it exercises, through the real path (rows -> tools/export_battles.py -> pipeline/battlefile.py -> app/player.js):
  - dates before 1 CE, written as the workbook would hold them ("-0255-06-01": 256 BCE), shifted inside the tools and written back unshifted;
  - an event dated only to a season and one only to a year (date_precision, season);
  - a campaign in two legs with a fleet on a sea lane (Routes kind sea) and an army on land, tied to their clashes (the connection rule);
  - Carthage's purple (a side whose frame is purple), plain pennants at the closing stop;
  - the place-names index (Gazetteer and Name forms), an ancient form that changes on a date, labels and control places that name it;
  - other proposed readings on the map (Hypotheses alt_*): a route with two others and a site with one;
  - an approximate region shaded softly, dated (a reconstruction feature of kind region);
  - a battle with a phase clock (Phases rows; Positions and Events phase_from) over the regional map, with the finer middle relief and the
    faster ease through the gap (presets ancient and punic-wars).
Then the checks must catch: a sea route that crosses land, a movement that misses its event, and a label with no form for a mode.
"""
import copy, contextlib, io, json, os, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
import make_demo as D
bf, E, CC, build = D.bf, D.E, D.CC, D.build

CPB, BPB = 'punic-campaign-test', 'punic-battle-test'
WIN = [-7.5, 33.0, 23.5, 46.5]   # Morgan's window (30 Nov 2026)
FIELD = [16.04, 41.25, 16.20, 41.35]
SIDES = [('TPW-RD', 'RD', 'Red side', 'Red', 'red'), ('TPW-PU', 'PU', 'Purple side', 'Purple', 'purple'), ('TPW-BK', 'BK', 'Black side', 'Black', 'black')]

# the places of the made-up index: id, kind, lat, lon, modern name, country, ident, forms [(name, language, kind, from, to)]
GAZ = [('PN-T1', 'city', 38.12, 13.36, 'Testermo', 'Italy', 'certain', [('Panormia', 'Latin', 'main', None, None), ('Panormos', 'Greek', 'alt', None, None)]),
       ('PN-T2', 'city', 38.19, 15.55, 'Testina', 'Italy', 'certain', [('Zanclea', 'Greek', 'earlier', None, '-0289-12-31'), ('Messania', 'Latin', 'main', '-0288-01-01', None)]),
       ('PN-T3', 'city', 36.85, 10.32, 'Testage', 'Tunisia', 'certain', [('Testhago', 'Latin', 'main', None, None), ('Qart-test', 'Punic', 'alt', None, None)]),
       ('PN-T4', 'town', 36.08, 9.42, 'Testa', 'Tunisia', 'disputed', [('Zamatest', 'Latin', 'main', None, None)])]

C_PLACES = [('YQ1', 'Panormia', 'PN-T1', 'city', 38.12, 13.36, [('-0256-01-01', 'PU', 'Held from the start', None), ('-0255-06-18', 'RD', 'Taken after the sea fight', 'Y12')]),
            ('YQ2', 'Messania', 'PN-T2', 'city', 38.19, 15.55, [('-0256-01-01', 'RD', 'A Red port', None)]),
            ('YQ3', 'Testhago', 'PN-T3', 'city', 36.85, 10.32, [('-0256-01-01', 'PU', 'The Purple capital', None)])]
C_EVENTS = [('Y11', '-0255-06-08', '-0255-06-08', 'A skirmish ashore', 'The Purple army drives off a Black war band west of the capital.', 'P3; K1', None, None),
            ('Y12', '-0255-06-18', '-0255-06-18', 'The sea fight off Panormia', 'The Red fleet beats the Purple squadron off Panormia.', 'F4; G2', None, None),
            ('Y13', '-0255-06-01', '-0255-08-31', 'A raid in the summer', 'A made-up raid dated only to a season.', None, 'season', 'summer'),
            ('Y14', '-0255-01-01', '-0255-12-31', 'A treaty that year', 'A made-up treaty dated only to a year.', None, 'year', None)]
C_CLASHES = [('YD1', 'Y11', 'PU', 36.60, 9.70, 'west of Testhago', None), ('YD2', 'Y12', 'RD', 38.22, 13.45, 'off Panormia', 'RD')]
# forces: unit, label, side, branch, echelon, hide, [(pos, date, lat, lon, place, callout, precision)]
C_MOVES = [('TP-FL', 'Red fleet', 'TPW-RD', 'naval', 'fleet', False, [('F1', '-0255-06-02', 38.36, 15.45, 'off the strait, where the fleet sets out', None, 5000),
                                                                      ('F2', '-0255-06-08', 38.30, 14.90, 'along the coast', None, 8000),
                                                                      ('F3', '-0255-06-14', 38.25, 14.10, 'along the coast', 'Works west along the coast, out of sight of land by night.', 8000),
                                                                      ('F4', '-0255-06-18', 38.22, 13.45, 'off Panormia', 'Meets the Purple squadron off Panormia and beats it.', 5000)]),
           ('TP-SQ', 'Purple squadron', 'TPW-PU', 'naval', 'squadron', True, [('G1', '-0255-06-15', 38.40, 12.80, 'out of the west', None, 8000),
                                                                             ('G2', '-0255-06-18', 38.23, 13.44, 'off Panormia', None, 5000)]),
           ('TP-AR', 'Purple army (Libyan and Numidian foot)', 'TPW-PU', 'infantry', 'army', False, [('P1', '-0255-06-02', 36.84, 10.25, 'Testhago', None, 3000),
                                                                                                  ('P2', '-0255-06-05', 36.72, 9.95, 'on the road west', None, 5000),
                                                                                                  ('P3', '-0255-06-08', 36.60, 9.70, 'west of Testhago', 'Drives off the war band and turns back.', 3000),
                                                                                                  ('P4', '-0255-06-20', 36.82, 10.20, 'back at Testhago', None, 3000)]),
           ('TP-BK', 'Black war band (Numidian horse)', 'TPW-BK', 'cavalry', 'detachment', True, [('K1', '-0255-06-08', 36.61, 9.69, 'west of Testhago', None, 3000)])]
C_ROUTES = [('TPR1', 'F1', 'F2', 'sea', '38.40, 15.30; 38.38, 15.10'), ('TPR2', 'F2', 'F3', 'sea', '38.34, 14.60'), ('TPR3', 'F3', 'F4', 'sea', '38.30, 13.80'),
            ('TPR4', 'G1', 'G2', 'sea', '38.32, 13.10'), ('TPR5', 'P1', 'P2', 'land', '36.80, 10.10'), ('TPR6', 'P2', 'P3', 'land', '36.66, 9.82')]
C_SUMMARIES = [('leg', '-0255-06-01', '-0255-06-10', 'The two marches', 'The made-up first leg: the Red fleet sets out west; the Purple army clears the road west of its capital.'),
               ('leg', '-0255-06-11', '-0255-06-20', 'The sea fight', 'The made-up second leg: the Red fleet meets the Purple squadron off Panormia and wins.'),
               ('end', '-0255-06-21', '-0255-06-21', 'Where things stood in the summer of 256 BCE', 'The made-up closing summary of the campaign.')]
C_LABELS = [('Panormia', 38.12, 13.36, 'town', 'PN-T1'), ('Messania', 38.19, 15.55, 'town', 'PN-T2'), ('Zamatest', 36.08, 9.42, 'town', 'PN-T4')]
# disputed ground: a route with two other readings, and a site with one
HYP = [('TPH1', 'Which way did the fleet go?', 'route', 'RD', 'north of the islands: 38.70, 15.20; 38.75, 14.30; 38.50, 13.60 | inshore: 38.10, 14.90; 38.08, 14.20; 38.15, 13.60', CPB),
       ('TPH2', 'Where was the made-up field?', 'site', None, 'the other site: 41.36, 15.90', BPB)]
# the battle: four phases, no hours
PHASES = [('PH-TP1', 1, 'The lines form', 'Both made-up armies form on the plain.'), ('PH-TP2', 2, 'The centre advances', 'The Red centre presses forward.'),
          ('PH-TP3', 3, 'The horse turns', 'The Purple horse rides round the flank.'), ('PH-TP4', 4, 'The end', 'The Red centre is surrounded.')]
B_UNITS = [('TQ-RD1', 'Red centre', 'TPW-RD', 'infantry', 'division'), ('TQ-RD2', 'Red horse', 'TPW-RD', 'cavalry', 'brigade'),
           ('TQ-PU1', 'Purple centre (Celtic and Iberian foot)', 'TPW-PU', 'infantry', 'division'), ('TQ-PU2', 'Purple horse (Numidian)', 'TPW-PU', 'cavalry', 'brigade')]
B_POS = [('Q11', 'TQ-RD1', 'PH-TP1', 'PH-TP1', 41.318, 16.110, 41.312, 16.128), ('Q12', 'TQ-RD1', 'PH-TP2', 'PH-TP4', 41.306, 16.113, 41.300, 16.131),
         ('Q13', 'TQ-RD2', 'PH-TP1', 'PH-TP3', 41.320, 16.134, None, None), ('Q14', 'TQ-PU1', 'PH-TP1', 'PH-TP4', 41.298, 16.104, 41.292, 16.122),
         ('Q15', 'TQ-PU2', 'PH-TP1', 'PH-TP2', 41.296, 16.130, None, None), ('Q16', 'TQ-PU2', 'PH-TP3', 'PH-TP4', 41.322, 16.140, None, None)]
B_EVENTS = [('Z11', 'PH-TP1', 'Lines formed', 'Both made-up armies form on the plain.', 'Q11; Q14'), ('Z12', 'PH-TP3', 'The horse turns', 'The Purple horse rides round.', 'Q16')]
BRIDGE = {CPB: 'Some years later the two sides meet again in the south of Italy: the next section is the battle.',
          BPB: 'After the battle the Red side raises new armies. Nothing further is built: Next returns to the course page.'}


def region_fixture():
    """The Mediterranean prototype sheet (today's coast), with one approximate region of the Purple side, dated."""
    G = json.load(open(os.path.join(D.FIX, 'test-med.geojson')))
    for f in G['features']: f['properties'].update({'from': '-0300-01-01', 'to': '-0100-12-31'})
    G['features'].append({'type': 'Feature', 'properties': {'id': 'PM-RG-1', 'layer': 'regions', 'kind': 'region', 'name': 'Purple lands (made up, approximate)', 'side_colour': 'purple',
                          'approximate': True, 'from': '-0300-01-01', 'to': '-0146-12-31', 'source_id': 'TS1', 'method': 'interpolated', 'confidence': 'low', 'precision_m': 50000,
                          'basis': 'Made up for the ancient-world test', 'review': 'Test data'},
                          'geometry': {'type': 'Polygon', 'coordinates': [[[8.4, 37.0], [9.5, 37.3], [11.1, 37.1], [11.0, 35.6], [10.4, 34.6], [8.4, 35.0], [8.4, 37.0]]]}})
    path = os.path.join(D.FIX, 'test-med-punic.geojson'); json.dump(G, open(path, 'w'), separators=(',', ':')); return path


def rows():
    W = D.rows()
    W['Wars'].append({'war_id': 'TPW', 'name': 'Test war (ancient)'})
    for c, n in (('TPW-C1', 'Test campaign, 256 BCE'), ('TPW-C2', 'Test battle, 216 BCE')): W['Campaigns'].append({'campaign_id': c, 'war_id': 'TPW', 'name': n})
    W['Sides'] += [{'side_id': i, 'war_id': 'TPW', 'name': n, 'frame': f, 'code': c, 'short': s} for i, c, n, s, f in SIDES]
    for pid, kind, lat, lon, mod, ctry, ident, forms in GAZ:
        W.setdefault('Gazetteer', []).append({'place_id': pid, 'kind': kind, 'lat': lat, 'lon': lon, 'precision_m': 2000, 'ident_status': ident, 'modern_name': mod, 'modern_country': ctry,
                                              'modern_admin': None, 'modern_note': None, 'source_ids': 'TS1', 'review_status': 'Test data'})
        for nm, lang, k, a, b in forms:
            W.setdefault('Name forms', []).append({'place_id': pid, 'name': nm, 'language': lang, 'kind': k, 'valid_from': a, 'valid_to': b, 'source_ids': 'TS1'})
    pos = lambda pid, camp, uid, a, b, lat, lon, place, callout, prec, lat2=None, lon2=None, ph=(None, None): {
        'pos_id': pid, 'campaign_id': camp, 'unit_id': uid, 'battle_id': None, 'start_earliest': a, 'start_latest': a, 'end_earliest': b, 'end_latest': b,
        'show_from': None, 'show_to': None, 'lat': lat, 'lon': lon, 'via': None, 'line_end_lat': lat2, 'line_end_lon': lon2, 'map_id': None, 'map_xy': None,
        'moves_along_line': None, 'arrive_at_pace': None, 'activity': 'Made up', 'place_description': place, 'source_wording': None,
        'position_method': 'inferred', 'overall_confidence': 'low', 'time_basis': 'Made up', 'coord_source': 'estimate', 'coordinate_basis': 'Made up',
        'coordinate_confidence': 'low', 'coord_precision_m': prec, 'source_ids': 'TS1', 'notes': None, 'review_status': 'Test data', 'callout': callout,
        'phase_from': ph[0], 'phase_to': ph[1]}
    terr = lambda ext, z, steps: json.dumps({'extent': ext, 'zoom': z, 'open_m': 300, 'smooth_m': 400, 'relief': 6, 'spots_from': 9.6, 'doubt': False, 'steps': steps})
    REG = [[0, 250, 1000], [6.5, 100, 500], [8.6, 50, 250], [10.2, 20, 100]]
    region_fixture()
    for rid, pb, f, title in [('test-med-punic', CPB, 'test-med-punic.geojson', 'The Mediterranean, 256 BCE: a WarMapper test (today\'s coast)'),
                              ('test-med-field2', BPB, 'test-med-field.geojson', 'A made-up field, 216 BCE')]:
        W['Reconstructions'].append({'recon_id': rid, 'playback_id': pb, 'title': title, 'label': 'Made-up', 'about': 'Made up for the ancient-world test. None of it is history.',
                                     'credit': 'WarMapper test data; coast and rivers from Natural Earth (public domain)', 'file': os.path.relpath(os.path.join(D.FIX, f), ROOT),
                                     'made': '2026-11-30', 'review_status': 'Test data', 'notes': None, 'style': None})
    for rid, lid, kind, a, b in [('test-med-punic', 'coast', 'shore', '-0300-01-01', '-0100-12-31'), ('test-med-punic', 'rivers', 'stream', '-0300-01-01', '-0100-12-31'),
                                 ('test-med-punic', 'regions', 'region', '-0300-01-01', '-0100-12-31'),
                                 ('test-med-field2', 'fwater', 'stream', '1800-01-01', '1810-12-31'), ('test-med-field2', 'froads', 'road', '1800-01-01', '1810-12-31')]:
        W['Recon layers'].append({'recon_id': rid, 'layer_id': lid, 'title': 'Made-up ' + lid, 'kind': kind, 'source_id': 'TS1', 'link': None, 'link_label': None, 'method': 'traced',
                                  'confidence': 'low', 'from': a, 'to': b, 'how_read': 'Made up', 'review_status': 'Test data', 'notes': None, 'order': 1})
    # the campaign orientation
    W['Playbacks'].append({'playback_id': CPB, 'battle_file_id': CPB, 'campaign_id': 'TPW-C1', 'record_battles': None, 'title': 'Ancient test: a made-up campaign, summer 256 BCE',
                           'subtitle': 'Not history: BCE dates, a fleet, three sides, the names index', 'time_unit': 'day', 'time_zero': '-0255-06-01', 'time_start': '-0255-06-01',
                           'time_end': '-0255-06-21', 'focus_start': None, 'focus_end': None, 'calendar_first': '-0255-06-01', 'days_numbered': 'no', 'calendar_days': None,
                           'calendar_note': 'Conventional dates (made up); Roman calendar, not converted', 'origin_lat': 37.4, 'origin_lon': 12.2,
                           'west': 8.0, 'south': 35.0, 'east': 16.5, 'north': 39.5, 'opening_label': 'Before the first leg',
                           'opening_text': 'A made-up campaign of 256 BCE: a fleet on a sea lane, an army on land. Press play.'})
    for k, v in [('based_on', '["orientation", "world-maps", "ancient", "punic-wars"]'), ('page_title', 'Ancient test: campaign (made-up)'), ('clock_title', 'Test: 256 BCE'),
                 ('bases.1.id', 'rgn'), ('bases.1.label', '256 BCE (made-up)'), ('bases.1.short', '256 BCE'), ('bases.1.recon', 'test-med-punic'), ('bases.1.terrain', terr(WIN, 7, REG)),
                 ('bases.2.use', 'current'), ('bases.2.id', 'mod'), ('orientation.flags.sides', '{"RD": "pennant-red", "PU": "pennant-purple", "BK": "pennant-black"}'),
                 ('zoom.full_names', 0.0005), ('about', '["A test of the ancient-world support with made-up rows. None of it is history."]')]:
        W['Playback settings'].append({'playback_id': CPB, 'setting': k, 'value': v})
    for i, a, b, n, tx, ps, prec, season in C_EVENTS:
        W['Events'].append({'event_id': i, 'campaign_id': 'TPW-C1', 'battle_id': None, 'time_earliest': a, 'time_latest': b, 'name': n, 'summary': tx, 'pos_ids': ps,
                            'source_ids': 'TS1', 'timeline': 'name', 'playback_at': None, 'playback_label': None, 'playback_text': None, 'date_precision': prec, 'season': season})
    for i, ev, won, lat, lon, place, ships in C_CLASHES:
        W['Clashes'].append({'clash_id': i, 'playback_id': CPB, 'event_id': ev, 'kind': 'fight', 'won_by': won, 'result_method': 'stated', 'result': place + ': made-up result',
                             'captured': None, 'captured_by': None, 'ships': ships, 'disputed': None, 'other_won_by': None, 'other_reading': None, 'other_source_ids': None,
                             'hypothesis_id': None, 'place': place, 'lat': lat, 'lon': lon, 'coord_source': 'estimate', 'coord_precision_m': 5000, 'coordinate_basis': 'Made up',
                             'coordinate_confidence': 'low', 'overall_confidence': 'medium', 'source_ids': 'TS1', 'notes': None, 'review_status': 'Test data'})
    for uid, label, side, branch, ech, hide, steps in C_MOVES:
        W['Units'].append({'unit_id': uid, 'unit_name': label, 'map_label': label, 'side_id': side, 'nation': None, 'branch': branch, 'echelon': ech, 'source_ids': 'TS1', 'notes': None})
        W['Tracks'].append({'track_id': uid, 'playback_id': CPB, 'unit_id': uid, 'rows': '; '.join(x[0] for x in steps), 'hide_after_last_row': 'yes' if hide else None,
                            'end_state': 'leaves' if hide else 'stays', 'end_approved': 'made-up rows for the test' if hide else None})   # 21 Dec 2026 (the check diet): SR-55 asks every track's end state (made-up rows)
        for pid, d, lat, lon, place, callout, prec in steps: W['Positions'].append(pos(pid, 'TPW-C1', uid, d, d, lat, lon, place, callout, prec))
    for rid, a, b, kind, way in C_ROUTES:
        W['Routes'].append({'route_id': rid, 'campaign_id': 'TPW-C1', 'from_pos_id': a, 'to_pos_id': b, 'playback': 'yes', 'kind': kind, 'waypoints (lat, lon; ...)': way, 'along_recon': None})
    for pid, name, place, kind, lat, lon, ch in C_PLACES:
        W['Control places'].append({'cplace_id': pid, 'playback_id': CPB, 'name': name, 'place_id': place, 'kind': kind, 'lat': lat, 'lon': lon, 'coord_source': 'estimate',
                                    'coord_precision_m': 2000, 'coordinate_basis': 'Made up', 'coordinate_confidence': 'low', 'source_ids': 'TS1', 'notes': None})
        for n, (d, by, basis, ev) in enumerate(ch):
            W['Control'].append({'control_id': '%s-%d' % (pid, n + 1), 'cplace_id': pid, 'from': d, 'held_by': by, 'basis': basis, 'event_id': ev, 'method': 'stated',
                                 'confidence': 'medium', 'source_ids': 'TS1', 'notes': None, 'review_status': 'Test data'})
    W['Summaries'] += [{'playback_id': CPB, 'kind': k, 'from': a, 'to': b, 'title': ti, 'text': tx, 'source_ids': 'TS2', 'bridge': BRIDGE[CPB] if k == 'end' else None} for k, a, b, ti, tx in C_SUMMARIES]
    W['Labels'] += [{'playback_id': CPB, 'text': t, 'other_name': None, 'lat': lat, 'lon': lon, 'angle': None, 'level': 0, 'kind': k, 'show': 'recon', 'approximate': None,
                     'recon': 'test-med-punic', 'place_id': pl} for t, lat, lon, k, pl in C_LABELS]
    for hid, q, kind, side, readings, pb in HYP:
        W['Hypotheses'].append({'hypothesis_id': hid, 'battle_id': None, 'question': q, 'reading_a': 'the adopted reading', 'reading_b': 'others', 'adopted_reading': 'a', 'source_ids': 'TS1',
                                'alt_playback': pb, 'alt_kind': kind, 'alt_side': side, 'alt_readings': readings, 'alt_from': None, 'alt_to': None})
    # the battle, on a phase clock
    W['Playbacks'].append({'playback_id': BPB, 'battle_file_id': BPB, 'campaign_id': 'TPW-C2', 'record_battles': 'TPB', 'title': 'Ancient test: a made-up battle, 2 Aug 216 BCE',
                           'subtitle': 'Not history: a phase clock over the Mediterranean map', 'time_unit': 'minute', 'time_zero': '-0215-08-02 00:00', 'time_start': '-0215-08-02 00:00',
                           'time_end': '-0215-08-02 04:00', 'focus_start': None, 'focus_end': None, 'calendar_first': '-0215-08-02', 'days_numbered': 'no', 'calendar_days': None,
                           'calendar_note': 'The conventional date (made up); Roman calendar, not converted', 'origin_lat': 41.30, 'origin_lon': 16.12,
                           'west': FIELD[0], 'south': FIELD[1], 'east': FIELD[2], 'north': FIELD[3], 'opening_label': 'Before the battle',
                           'opening_text': 'Picking up from the campaign: a made-up battle, told phase by phase.'})
    for k, v in [('based_on', '["tactical", "world-maps", "ancient", "punic-wars"]'), ('page_title', 'Ancient test: battle (made-up)'), ('clock_title', 'Test: 216 BCE'), ('clock', 'phase'),
                 ('bases.1.id', 'r04t'), ('bases.1.label', 'Made-up field'), ('bases.1.short', 'Field'), ('bases.1.recon', 'test-med-field2'),
                 ('bases.1.terrain', terr([FIELD[0] - 0.05, FIELD[1] - 0.04, FIELD[2] + 0.05, FIELD[3] + 0.04], 12, [[0, 20, 100], [12.4, 5, 25], [14.4, 1, 5]])),
                 ('bases.1.region', 'rgn'), ('bases.2.use', 'current'), ('bases.2.id', 'mod'),
                 ('bases.3.id', 'rgn'), ('bases.3.label', 'The Mediterranean (test)'), ('bases.3.short', 'Region'), ('bases.3.recon', 'test-med-punic'), ('bases.3.hidden', True),
                 ('bases.3.note', 'The made-up regional map the field lies on.'), ('bases.3.terrain', terr(WIN, 7, REG)),
                 ('groups', '[{"side": "PU", "below": 0.03, "label": "Purple army", "echelon": "army"}, {"side": "RD", "below": 0.03, "label": "Red army", "echelon": "army"}]'),
                 ('opening_zoom_out', 7), ('follow.min', '[1400, 1000]'), ('follow.margin', 120),
                 ('about', '["A made-up battle on a phase clock over a made-up regional map. None of it is history."]')]:
        W['Playback settings'].append({'playback_id': BPB, 'setting': k, 'value': v})
    for pid, n, label, tx in PHASES:
        W['Phases'].append({'phase_id': pid, 'battle_id': 'TPB', 'label': label, 'start': None, 'end': None, 'source_ids': 'TS1', 'notes': None, 'n': n, 'text': tx, 'basis': 'Made up'})
    for uid, name, side, br, ech in B_UNITS:
        W['Units'].append({'unit_id': uid, 'unit_name': name, 'map_label': name, 'side_id': side, 'nation': None, 'branch': br, 'echelon': ech, 'source_ids': 'TS1', 'notes': None})
        W['Tracks'].append({'track_id': uid, 'playback_id': BPB, 'unit_id': uid, 'rows': None, 'end_state': 'stays'})   # 21 Dec 2026: SR-55's end state
    for pid, uid, a, b, lat, lon, lat2, lon2 in B_POS:
        W['Positions'].append(pos(pid, 'TPW-C2', uid, None, None, lat, lon, 'The made-up field', None, 150, lat2, lon2, (a, b)))
    for i, ph, n, tx, ps in B_EVENTS:
        W['Events'].append({'event_id': i, 'campaign_id': 'TPW-C2', 'battle_id': 'TPB', 'time_earliest': '-0215-08-02', 'time_latest': '-0215-08-02', 'name': n, 'summary': tx,
                            'pos_ids': ps, 'source_ids': 'TS1', 'timeline': 'name', 'playback_at': None, 'playback_label': None, 'playback_text': None, 'phase_from': ph})
    W['Summaries'].append({'playback_id': BPB, 'kind': 'end', 'from': '-0215-08-02', 'to': '-0215-08-02', 'title': 'A made-up result', 'text': 'The made-up end summary.',
                           'source_ids': 'TS2', 'bridge': BRIDGE[BPB]})
    W['Labels'].append({'playback_id': BPB, 'text': 'The made-up field', 'other_name': None, 'lat': 41.30, 'lon': 16.12, 'angle': None, 'level': 0, 'kind': 'place', 'show': 'recon',
                        'approximate': None, 'recon': 'test-med-field2'})
    W['Next links'] += [{'link_id': 'NTP1', 'from_playback': CPB, 'to_playback': BPB, 'label': 'The battle test', 'back_label': 'The campaign test', 'opens_at': None, 'back_opens_at': None, 'chapter': 'punic-test'},
                        {'link_id': 'NTP2', 'from_playback': BPB, 'to_playback': 'course:us-military-history', 'label': 'Back to the course page', 'back_label': None, 'opens_at': None, 'back_opens_at': None, 'chapter': 'punic-test'}]
    return bf.shift_tree(W)   # as export_battles.load does to a workbook's rows: BCE dates carried shifted


def export(W, name, folder=None):
    pb = [p for p in W['Playbacks'] if p['playback_id'] == name][0]
    with contextlib.redirect_stdout(io.StringIO()):
        if folder: return D.write(W, name, folder)
        with tempfile.TemporaryDirectory() as td: return bf.write(E.export(pb, W), os.path.join(td, 'battle.json'))


def main():
    W = rows(); bad = 0; files = {}
    for name, folder in ((CPB, os.path.join(HERE, 'demo-punic-campaign')), (BPB, os.path.join(HERE, 'demo-punic-battle'))):
        b = files[name] = export(W, name, folder)
        fail, warn = CC.rules(b, W)
        for w in warn: print('  warn', w)
        for f in fail: print('  FAIL', f)
        print('%s: %d tracks, %d clashes, %d events; rules %s' % (name, len(b['tracks']), len(b.get('clashes', [])), len(b['events']), 'kept' if not fail else 'BROKEN'))
        bad += bool(fail)
    c, t = files[CPB], files[BPB]
    def ok(what, cond): nonlocal bad; print(('  ok   ' if cond else '  FAIL ') + what); bad += not cond
    # dates: what the workbook holds is what the file holds
    ok('BCE dates written as the workbook holds them (time.zero %s, a step %s)' % (c['time']['zero'], c['tracks'][0]['steps'][0]['show'][0]),
       c['time']['zero'] == '-0255-06-01' and c['tracks'][0]['steps'][0]['show'][0] == '-0255-06-02')
    ok('no shifted date left in either file', not any(d in json.dumps(x) for x in (c, t) for d in ('9745-', '9785-')))
    ev = {e['id']: e for e in c['events']}
    ok('a season and a year carried with their precision', ev['Y13'].get('precision') == 'season' and ev['Y13'].get('season') == 'summer' and ev['Y14'].get('precision') == 'year')
    ok('the sea lane drawn as a voyage, kind sea', any(s.get('via_basis') == 'voyage' and s.get('route_kind') == 'sea' for tr in c['tracks'] for s in tr['steps']))
    ok('three sides, one purple', [s['colour'] for s in c['sides']] == ['red', 'purple', 'black'])
    nm = c.get('names') or {}
    ok('names index in the file (%d places)' % len(nm.get('places', {})), set(nm.get('places', {})) == {'PN-T1', 'PN-T2', 'PN-T4', 'PN-T3'} and nm.get('default') == 'both')
    ok('every named place has an ancient and a modern form (the three modes)', all(p.get('modern') and p.get('forms') for p in nm.get('places', {}).values()))
    ok('other readings on the map', len(c.get('alternatives', [])) == 1 and len(c['alternatives'][0]['readings']) == 2 and len(t.get('alternatives', [])) == 1)
    rg = [f for r in c.get('reconstructions', []) for f in r['features'] if f['kind'] == 'region']
    ok('a dated, approximate region', len(rg) == 1 and rg[0]['to'] == '-0146-12-31' and rg[0].get('side_colour') == 'purple')
    ph = t['time'].get('phases') or []
    ok('the battle on a phase clock: %d phases, steps with no times' % len(ph), len(ph) == 4 and all(s['start'] == [None, None] for tr in t['tracks'] for s in tr['steps']))
    ok('presets reach the battle (finer middle relief, faster gap)', (t['playback'].get('region_relief') or {}).get('from_zoom') == 8 and (t['playback'].get('opening_ease_gap') or {}).get('factor') == 4)
    ok('the pace in pixels reaches the campaign', (c['playback'].get('orientation') or {}).get('march_px_second') == 60)
    # the checks must catch what is wrong
    W2 = copy.deepcopy(W)
    for r in W2['Routes']:
        if r['route_id'] == 'TPR2': r['waypoints (lat, lon; ...)'] = '37.60, 14.40'   # through the middle of the island
    f2, _ = CC.rules(export(W2, CPB), W2); hit = [f for f in f2 if f.startswith('Sea and land') and 'TP-FL' in f]
    ok('a sea route over land is caught: ' + (hit[0] if hit else 'NOT CAUGHT'), bool(hit))
    W3 = copy.deepcopy(W)
    for r in W3['Routes']:
        if r['route_id'] == 'TPR5': r['waypoints (lat, lon; ...)'] = '37.40, 11.00'   # an army across the open sea
    f3, _ = CC.rules(export(W3, CPB), W3); hit = [f for f in f3 if f.startswith('Sea and land') and 'TP-AR' in f]
    ok('a land route over open sea is caught: ' + (hit[0] if hit else 'NOT CAUGHT'), bool(hit))
    W4 = copy.deepcopy(W)
    for p in W4['Positions']:
        if p['pos_id'] == 'P3': p['lat'] = 36.20; p['lon'] = 9.20   # some 60 km off the skirmish
    f4, _ = CC.rules(export(W4, CPB), W4); hit = [f for f in f4 if f.startswith('Connection rule') and 'P3' in f]
    ok('a movement that misses its event is caught: ' + (hit[0] if hit else 'NOT CAUGHT'), bool(hit))
    W5 = copy.deepcopy(W); W5['Name forms'] = [r for r in W5['Name forms'] if r['place_id'] != 'PN-T4']
    f5, _ = CC.rules(export(W5, CPB), W5); hit = [f for f in f5 if f.startswith('Names')]
    ok('a place with no ancient form is caught: ' + (hit[0] if hit else 'NOT CAUGHT'), bool(hit))
    # the gate on the made-up chapter
    own = {'c': {'playback': CPB}, 'b': {'playback': BPB}}; ch = {'id': 'punic-test', 'order': ['c', 'b'], 'gate': True}
    g = build.chapter_gate(ch, own, lambda n: files[n], 'us-military-history'); ok('the storyline gate on the made-up chapter' + ('' if not g else ': ' + '; '.join(g)), not g)
    # the names index page, from the made-up Gazetteer (a course's page will be written the same way by tools/build.py)
    mine = {g[0] for g in GAZ}   # only the made-up places: the real Gazetteer has rows since Session 3 (30 Nov 2026)
    html, csvt = build.names_index(bf.shift_tree([g for g in W['Gazetteer'] if g['place_id'] in mine], bf.unshift),
                                   bf.shift_tree([f for f in W['Name forms'] if f['place_id'] in mine], bf.unshift), 'Places and their names (made-up test)', '../../../',
                                   {'PN-T1': '../demo-punic-campaign/index.html#view=13.36,38.12,9'})
    out = os.path.join(HERE, 'demo-punic-names'); os.makedirs(out, exist_ok=True)
    open(os.path.join(out, 'index.html'), 'w', encoding='utf-8').write(html); open(os.path.join(out, 'names.csv'), 'w', encoding='utf-8').write(csvt)
    ok('the names index page: %d places, a CSV' % (csvt.count('\n') - 1), csvt.count('\n') - 1 == len(GAZ) and 'Zanclea (Greek, earlier)' in html)
    print('ancient-world test: %s' % ('all kept' if not bad else '%d problem(s)' % bad))
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
