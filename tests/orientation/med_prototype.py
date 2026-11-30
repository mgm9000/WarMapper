"""Prototype of option B for the Punic Wars (Session 1 of claude/punic-wars-prompt.md, 30 Nov 2026): a made-up battle on a made-up field
in Apulia, lying over a Mediterranean-wide regional sheet, so the hand-off from the whole sea to the field can be seen and measured.

Made-up rows on today's ground. The regional sheet (fixtures/test-med.geojson) is today's coast and a few rivers from Natural Earth
(public domain), simplified: a placeholder, not the Session 2 reconstruction. Dates are a test war's (1804): BCE dates come with the build.

  python3 tests/orientation/med_prototype.py [--window W,S,E,N] [--zoom Z]   write tests/orientation/proto-med/battle.json and index.html
"""
import argparse, contextlib, io, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
import make_demo as D

PB = 'med-battle-test'
FIELD = [16.04, 41.25, 16.20, 41.35]
UNITS = [('TM-RD1', 'Red centre', 'Red centre', 'TST-RD', 'infantry', 'division'), ('TM-RD2', 'Red horse', 'Red horse', 'TST-RD', 'cavalry', 'brigade'),
         ('TM-PU1', 'Purple centre', 'Purple centre', 'TST-BL', 'infantry', 'division'), ('TM-PU2', 'Purple horse', 'Purple horse', 'TST-BL', 'cavalry', 'brigade')]
POS = [('M1', 'TM-RD1', '08:00', '09:00', 41.318, 16.110, 41.312, 16.128), ('M2', 'TM-RD1', '09:20', '10:00', 41.309, 16.112, 41.303, 16.130),
       ('M3', 'TM-RD2', '08:00', '10:00', 41.320, 16.134, None, None), ('M4', 'TM-PU1', '08:00', '09:00', 41.300, 16.104, 41.294, 16.122),
       ('M5', 'TM-PU1', '09:20', '10:00', 41.303, 16.100, 41.297, 16.118), ('M6', 'TM-PU2', '08:00', '10:00', 41.296, 16.130, None, None)]
EVENTS = [('Z1', '08:10', 'Lines formed', 'Both made-up armies form on the plain.', 'M1; M4'), ('Z2', '09:20', 'The centre gives way', 'The made-up Red centre is pressed back.', 'M2; M5')]
REGION_LABELS = [('Rome', 41.90, 12.48), ('Carthage', 36.85, 10.32), ('Cartagena', 37.60, -0.98), ('Marseille', 43.30, 5.37), ('Syracuse', 37.07, 15.29),
                 ('Cádiz', 36.53, -6.29), ('Piacenza', 45.05, 9.69), ('Messina', 38.19, 15.55), ('Tunis', 36.80, 10.18), ('Taranto', 40.47, 17.23)]


def field_fixture(path):
    f = lambda i, layer, kind, name, coords, w: {'type': 'Feature', 'properties': {'id': i, 'layer': layer, 'kind': kind, 'name': name, 'desc': name, 'from': '1800-01-01',
        'to': '1810-12-31', 'source_id': 'TS1', 'method': 'traced', 'confidence': 'low', 'precision_m': 200, 'basis': 'Made up for the Mediterranean prototype',
        'review': 'Test data', 'width_m': w, 'min_px': 1.5}, 'geometry': {'type': 'LineString', 'coordinates': coords}}
    json.dump({'type': 'FeatureCollection', 'sheet': FIELD, 'features': [
        f('TMF-RV', 'fwater', 'stream', 'A made-up river', [[16.05, 41.27], [16.09, 41.29], [16.12, 41.296], [16.16, 41.31], [16.19, 41.33]], 60),
        f('TMF-RD', 'froads', 'road', 'A made-up road', [[16.06, 41.34], [16.11, 41.32], [16.15, 41.29], [16.19, 41.26]], 8)]}, open(path, 'w'), indent=0)


def rows(window, zoom):
    W = D.rows()
    W['Campaigns'].append({'campaign_id': 'TST-CM', 'war_id': 'TST', 'name': 'Test battle over the Mediterranean'})
    terr = lambda ext, z, steps: json.dumps({'extent': ext, 'zoom': z, 'open_m': 300, 'smooth_m': 400, 'relief': 6, 'spots_from': 9.6, 'doubt': False, 'steps': steps})
    REG_STEPS = [[0, 250, 1000], [6.5, 100, 500], [8.6, 50, 250], [10.2, 20, 100]]
    W['Playbacks'].append({'playback_id': PB, 'battle_file_id': PB, 'campaign_id': 'TST-CM', 'record_battles': None, 'title': 'Prototype: a made-up battle over the Mediterranean',
                           'subtitle': 'Not history: option B on a Mediterranean-wide sheet', 'time_unit': 'minute', 'time_zero': '1804-06-02T00:00', 'time_start': '1804-06-02T08:00',
                           'time_end': '1804-06-02T10:00', 'focus_start': None, 'focus_end': None, 'calendar_first': '1804-06-02', 'days_numbered': 'no', 'calendar_days': None,
                           'origin_lat': 41.30, 'origin_lon': 16.12, 'west': FIELD[0], 'south': FIELD[1], 'east': FIELD[2], 'north': FIELD[3], 'opening_label': 'Before the battle',
                           'opening_text': 'Prototype: the page opens on the whole Mediterranean and eases in to a made-up field in Apulia.'})
    for k, v in [('based_on', '["tactical", "world-maps"]'), ('page_title', 'Prototype: Mediterranean hand-off'), ('clock_title', 'Prototype (made-up)'),
                 ('bases.1.id', 'r04t'), ('bases.1.label', 'Made-up field'), ('bases.1.short', 'Field'), ('bases.1.recon', 'test-med-field'),
                 ('bases.1.terrain', terr([FIELD[0] - 0.05, FIELD[1] - 0.04, FIELD[2] + 0.05, FIELD[3] + 0.04], 12, [[0, 20, 100], [12.4, 5, 25], [14.4, 1, 5]])),
                 ('bases.1.region', 'rgn'), ('bases.2.use', 'current'), ('bases.2.id', 'mod'),
                 ('bases.3.id', 'rgn'), ('bases.3.label', 'The Mediterranean (prototype)'), ('bases.3.short', 'Region'), ('bases.3.recon', 'test-med'), ('bases.3.hidden', True),
                 ('bases.3.note', "Prototype: today's coast and rivers (Natural Earth), not the reconstruction."), ('bases.3.terrain', terr(window, zoom, REG_STEPS)),
                 ('groups', '[{"side": "BL", "below": 0.03, "label": "Purple army", "echelon": "army"}, {"side": "RD", "below": 0.03, "label": "Red army", "echelon": "army"}]'),
                 ('opening_zoom_out', 7), ('follow.min', '[1400, 1000]'), ('follow.margin', 120),
                 ('about', '["A prototype of the regional hand-off on a Mediterranean-wide sheet, with made-up rows. None of it is history."]')]:
        W['Playback settings'].append({'playback_id': PB, 'setting': k, 'value': v})
    pos = lambda pid, uid, a, b, lat, lon, lat2, lon2: {
        'pos_id': pid, 'campaign_id': 'TST-CM', 'unit_id': uid, 'battle_id': None, 'start_earliest': a, 'start_latest': a, 'end_earliest': b, 'end_latest': b,
        'show_from': None, 'show_to': None, 'lat': lat, 'lon': lon, 'via': None, 'line_end_lat': lat2, 'line_end_lon': lon2, 'map_id': None, 'map_xy': None,
        'moves_along_line': None, 'arrive_at_pace': None, 'activity': 'Made up', 'place_description': 'The made-up field', 'source_wording': None,
        'position_method': 'inferred', 'overall_confidence': 'low', 'time_basis': 'Made up', 'coord_source': 'estimate', 'coordinate_basis': 'Made up',
        'coordinate_confidence': 'low', 'coord_precision_m': 150, 'source_ids': 'TS1', 'notes': None, 'review_status': 'Test data', 'callout': None}
    for uid, name, label, side, br, ech in UNITS:
        W['Units'].append({'unit_id': uid, 'unit_name': name, 'map_label': label, 'side_id': side, 'nation': None, 'branch': br, 'echelon': ech, 'source_ids': 'TS1', 'notes': None})
        W['Tracks'].append({'track_id': uid, 'playback_id': PB, 'unit_id': uid, 'rows': None})
    for pid, uid, a, b, lat, lon, lat2, lon2 in POS:
        W['Positions'].append(pos(pid, uid, '1804-06-02 ' + a, '1804-06-02 ' + b, lat, lon, lat2, lon2))
    for i, a, n, tx, ps in EVENTS:
        W['Events'].append({'event_id': i, 'campaign_id': 'TST-CM', 'battle_id': None, 'time_earliest': '1804-06-02 ' + a, 'time_latest': '1804-06-02 ' + a, 'name': n, 'summary': tx,
                            'pos_ids': ps, 'source_ids': 'TS1', 'timeline': 'name', 'playback_at': None, 'playback_label': None, 'playback_text': None})
    W['Summaries'].append({'playback_id': PB, 'kind': 'end', 'from': '1804-06-02', 'to': '1804-06-02', 'title': 'Made-up result', 'text': 'Prototype end summary.',
                           'source_ids': 'TS2', 'bridge': 'Prototype bridge: Next would open the next section.'})
    for rid, f, title in [('test-med', 'test-med.geojson', 'The Mediterranean: a prototype sheet (today\'s coast)'), ('test-med-field', 'test-med-field.geojson', 'A made-up field')]:
        W['Reconstructions'].append({'recon_id': rid, 'playback_id': PB, 'title': title, 'label': 'Prototype', 'about': 'Made up for the Mediterranean prototype. None of it is history.',
                                     'credit': "WarMapper test data; coast and rivers from Natural Earth (public domain)", 'file': os.path.relpath(os.path.join(D.FIX, f), ROOT),
                                     'made': '2026-11-30', 'review_status': 'Test data', 'notes': None, 'style': None})
    for rid, lid, kind in [('test-med', 'coast', 'shore'), ('test-med', 'rivers', 'stream'), ('test-med-field', 'fwater', 'stream'), ('test-med-field', 'froads', 'road')]:
        W['Recon layers'].append({'recon_id': rid, 'layer_id': lid, 'title': 'Prototype ' + lid, 'kind': kind, 'source_id': 'TS1', 'link': None, 'link_label': None, 'method': 'traced',
                                  'confidence': 'low', 'from': '1800-01-01', 'to': '1810-12-31', 'how_read': 'Prototype', 'review_status': 'Test data', 'notes': None, 'order': 1})
    W['Labels'] += [{'playback_id': PB, 'text': t, 'other_name': None, 'lat': lat, 'lon': lon, 'angle': None, 'level': 0, 'kind': 'town', 'show': 'recon', 'approximate': None,
                     'recon': 'test-med'} for t, lat, lon in REGION_LABELS]
    W['Labels'] += [{'playback_id': PB, 'text': 'The made-up field', 'other_name': None, 'lat': 41.30, 'lon': 16.12, 'angle': None, 'level': 0, 'kind': 'place', 'show': 'recon',
                     'approximate': None, 'recon': 'test-med-field'}]
    return W


def main(argv):
    ap = argparse.ArgumentParser(); ap.add_argument('--window', default='-7.5,33,23.5,46.5'); ap.add_argument('--zoom', type=int, default=7)
    ap.add_argument('--out', default=os.path.join(HERE, 'proto-med'))
    a = ap.parse_args(argv)
    field_fixture(os.path.join(D.FIX, 'test-med-field.geojson'))
    W = rows([float(x) for x in a.window.split(',')], a.zoom)
    with contextlib.redirect_stdout(io.StringIO()): b = D.write(W, PB, a.out)
    fail, warn = D.CC.rules(b, W)
    for w in warn: print('  warn', w)
    for f in fail: print('  FAIL', f)
    print('%s: %d tracks, window %s at zoom %d; %d KB' % (PB, len(b['tracks']), a.window, a.zoom, os.path.getsize(os.path.join(a.out, 'battle.json')) // 1024))
    return 1 if fail else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
