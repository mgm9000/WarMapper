"""The views test: a made-up page in views, to try the views of a page (12 Dec 2026, the Greene lead-up, Session 1 of
claude/hist-340-greene-lead-up-prompt.md in the Project) without Morgan's data.

Everything here is invented: the "Test war" of tests/orientation/make_demo.py (its sides, sources and made-up regional map, on the ground of
the Carolinas so the maps have something to show), and a page of four views over 1804. None of it is history. The rows are laid on top of
the real battle data in memory and go through the same exporter every page uses: rows -> tools/export_battles.py -> pipeline/battlefile.py
-> app/player.js. Nothing is written to the CSV files.

  python3 tests/views/make_views_demo.py      write tests/views/demo/battle.json and index.html, and the format checks on bad rows

What the page exercises, view by view (the shape of the Greene lead-up's four views):
  1 a picture at one moment: no play, the clock card in words ("Fall 1804"), an empty frame, a label by date, a fleet's ship mark at the
    chapter's size, flags on two places and squares and circles on the rest, three clashes chosen by id, a box of text with no list;
  2 a year on the regional map: three numbered clashes, a group line for the raids (icons on the map, no number), a ruled line, a heading,
    and a numbered move (a route) with its number on the route; the clock card in words with a note;
  3 a ride on the current map: five numbered stops of one force, its route kept to the end (trail_keep), the camera still throughout;
  4 a month on the regional map: dated lines with no number and no mark, a numbered plan arrow (an intent), a clash in the month.
Then the end gate of a made-up chapter (tests/views/check_views.py writes it for the browser check and removes it after).
"""
import copy, contextlib, io, json, os, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, 'tools')); sys.path.insert(0, os.path.join(ROOT, 'pipeline')); sys.path.insert(0, os.path.join(ROOT, 'tests', 'orientation'))
import export_battles as E, battlefile as bf, build
import make_demo as MD

OUT = os.path.join(HERE, 'demo')
VPB = 'views-test'
CAMP = 'TST-C4'
REG = [-83.0, 33.5, -79.5, 36.5]

# unit, name, label, side, branch, echelon, frame, [(pos id, from;to, lat, lon, place, label by date)]
UNITS = [
    ('VU-HQ', 'Blue commander', 'Blue commander', 'TST-BL', 'infantry', 'headquarters', 'empty',
     [('VQ1', '1804-09-20;1804-10-08', 35.95, -80.20, 'Uniform, where he is named', None), ('VQ2', '1804-10-14;1804-10-16', 35.55, -80.70, 'Victor', None),
      ('VQ3', '1804-10-24;1804-10-28', 35.10, -80.95, 'Whiskey', None), ('VQ4', '1804-11-06;1804-11-07', 34.70, -81.30, 'Xray', None),
      ('VQ5', '1804-11-16;1804-12-31', 34.35, -81.55, 'Yankee, where he takes command', None)]),
    ('VU-RD', 'Red army', 'Red army', 'TST-RD', 'infantry', 'army', None,
     [('VR1', '1804-01-01;1804-10-20', 35.05, -80.90, 'Zulu', None), ('VR2', '1804-10-30;1804-12-31', 34.45, -80.95, 'Alpha Camp', None)]),
    ('VU-BL', 'Blue army', 'Blue army', 'TST-BL', 'infantry', 'army', None,
     [('VB1', '1804-01-01;1804-08-31', 35.70, -79.95, 'Bravo Camp', 'Blue army'), ('VB2', '1804-09-01;1804-12-31', 35.75, -80.05, 'Bravo Camp', 'Blue army (Smith)')]),
    ('VU-FL', 'Red fleet', 'Red fleet', 'TST-RD', 'naval', 'squadron', None,
     [('VF1', '1804-01-01;1804-12-31', 32.70, -79.80, 'off Testport', None)]),
]
ROUTES = [('VRT1', 'VR1', 'VR2', '35.05, -80.90; 34.80, -80.85; 34.45, -80.95'),
          ('VRT2', 'VQ1', 'VQ2', '35.95, -80.20; 35.75, -80.50; 35.55, -80.70'), ('VRT3', 'VQ2', 'VQ3', '35.55, -80.70; 35.30, -80.90; 35.10, -80.95'),
          ('VRT4', 'VQ3', 'VQ4', '35.10, -80.95; 34.90, -81.20; 34.70, -81.30'), ('VRT5', 'VQ4', 'VQ5', '34.70, -81.30; 34.50, -81.45; 34.35, -81.55')]
# the plan arrow of view 4: a plan of the Blue commander's, from 16 Dec
PLAN = ('VQP', 'VU-HQ', '1804-12-16;1804-12-31', 34.10, -80.30, 'Delta River, where he means to go', 'a made-up order of 16 Dec 1804')
# event, date, name, clash, won_by, lat, lon
EVENTS = [('VE1', '1804-03-15', 'Echo Fort', 'VC1', 'RD', 33.80, -80.30), ('VE2', '1804-05-20', 'Foxtrot', 'VC2', 'RD', 34.60, -80.70),
          ('VE3', '1804-07-02', 'Golf Mill', 'VC3', 'BL', 35.20, -81.60), ('VE4', '1804-08-10', 'Hotel Ford', 'VC4', 'RD', 34.30, -79.90),
          ('VE5', '1804-09-05', 'India Hill', 'VC5', 'BL', 34.95, -81.75), ('VE6', '1804-11-12', 'Juliet Swamp', 'VC6', 'BL', 33.95, -79.70),
          ('VE7', '1804-12-12', 'Kilo Store', 'VC7', 'BL', 34.75, -81.85)]
PLACES = [('VP1', 'Testport', 'port', 32.79, -79.93, 'RD'), ('VP2', 'Northtown', 'town', 35.95, -80.25, 'BL'), ('VP3', 'Lima Post', 'post', 34.25, -80.60, 'RD'),
          ('VP4', 'Mike Fort', 'fort', 33.90, -81.20, 'RD')]
VIEWS = [('1804-10-10', '1804-10-10', 'The situation, fall 1804 (test)', '- A made-up box of text for the first view.\n- Its sources are in the pane, never in the box.\n- None of it is history.'),
         ('1804-01-01', '1804-11-30', 'Why the commander is sent (test)', 'The made-up war in the region, January to 30 November 1804.'),
         ('1804-10-08', '1804-11-16', 'The commander\'s ride (test)', 'Five made-up stops.'),
         ('1804-11-16', '1804-12-31', 'How the plan took shape (test)', 'Made-up letters, one numbered plan.')]
SETTINGS = [('based_on', '["orientation", "us-maps"]'), ('page_title', 'Views test (made-up)'), ('clock_title', 'Views test'),
            ('bases.1.id', 'rgn'), ('bases.1.label', '1800 (made-up)'), ('bases.1.short', '1800'), ('bases.1.recon', 'test-region'),
            ('bases.2.use', 'current'), ('bases.2.id', 'mod'), ('orientation.flags.sides', '{"RD": "union-1606", "BL": "grand-union-1776"}'),
            ('symbols.ship_scale', 1.45), ('trails.keep_allowed', True), ('presenter.offer', True),
            ('stepper.1.base', 'mod'), ('stepper.1.fit', '[-82.2, 32.5, -79.4, 36.2]'), ('stepper.1.clock', 'Fall 1804'),
            ('stepper.1.clashes', '["VC1", "VC3", "VC5"]'), ('stepper.1.flags', '["VP1", "VP2"]'),
            ('stepper.2.base', 'rgn'), ('stepper.2.fit', '[-82.2, 33.5, -79.5, 36.0]'), ('stepper.2.clock', '1804'), ('stepper.2.clock_note', 'January to 30 November'),
            ('stepper.2.tracks', '["VU-RD", "VU-BL"]'), ('stepper.2.seconds', 14),
            ('stepper.3.base', 'mod'), ('stepper.3.fit', '[-82.0, 34.0, -79.8, 36.2]'), ('stepper.3.tracks', '["VU-HQ"]'), ('stepper.3.places', '["VP2"]'),
            ('stepper.4.base', 'rgn'), ('stepper.4.fit', '[-82.2, 33.6, -79.6, 35.6]'), ('stepper.4.tracks', '["VU-HQ", "VU-RD"]'), ('stepper.4.clashes', '["VC7"]'),
            ('stepper.4.side_colours', True), ('stepper.4.plan_marks', True),   # 25 Dec 2026 (D-475): the number in the force's colour and beside it, "plan" on the arrow
            ('about', '["A test of a page in views, with made-up rows. None of it is history."]')]
# view, order, number, kind, text, tie, at
LINES = [(2, 1, 1, 'line', '**Echo Fort**, 15 Mar: a made-up Red win', 'VC1', None),
         (2, 2, 2, 'line', '**Foxtrot**, 20 May: another made-up Red win', 'VC2', None),
         (2, 3, 3, 'line', '**Hotel Ford**, 10 Aug: the Blue army routed (made up)', 'VC4', None),
         (2, 4, None, 'group', '**Raids and skirmishes**: the other icons on the map', 'VC3; VC5', None),
         (2, 5, None, 'rule', 'Late September: a made-up council sends the commander south.', None, '1804-09-25'),
         (2, 6, None, 'heading', 'While he rode south', None, None),
         (2, 7, 4, 'line', '**To Alpha Camp**, Oct: the Red army falls back', 'route:VR2', None),
         (2, 8, None, 'group', '**Raids and skirmishes** go on', 'VC6', None),
         (3, 1, 1, 'line', '**Uniform**, to 8 Oct: named to the command', 'VQ1', None),
         (3, 2, 2, 'line', '**Victor**, 14 Oct: a made-up stop', 'VQ2', None),
         (3, 3, 3, 'line', '**Whiskey**, 24 Oct: a made-up stop', 'VQ3', None),
         (3, 4, 4, 'line', '**Xray**, 6 Nov: a made-up stop', 'VQ4', None),
         (3, 5, 5, 'line', '**Yankee**, 16 Nov: takes command', 'VQ5', None),
         (4, 1, None, 'line', '20 Nov, a made-up letter: no clothing, no wagons', None, '1804-11-20'),
         (4, 2, None, 'line', '5 Dec, a made-up letter: the army must move to its food', None, '1804-12-05'),
         (4, 3, 1, 'line', '16 Dec, a made-up order: march to the Delta River', 'VQP', None),
         (4, 4, None, 'line', '28 Dec, a made-up letter: his reasons, after the march', None, '1804-12-28')]
GATE = {'id': 'VG0', 'at': '1804-12-31', 'eyebrow': 'Gate 0: test', 'title': 'Is the made-up plan working?', 'verdict': 'Favors nobody: a test', 'verdict_sources': ['T1'],
        'scorecard': [{'side': 'BL', 'side_name': 'Blue', 'objective': 'A made-up objective', 'status': 'at risk', 'why': 'Test words.', 'sources': ['T1']}],
        'plans': [{'side': 'RD', 'side_name': 'Red', 'kind': 'plan', 'text': 'A made-up plan.', 'basis': 'a made-up letter', 'sources': ['T1']}], 'bridge': 'Test bridge.'}
CHAPTER_ID = 'zz-views-check'
STEPS_ID = 'zz-views-steps'   # 25 Dec 2026 (D-475): a second made-up chapter, whose bar counts its views across two pages and which hands a battle a regional map


def pos(pid, uid, a, b, lat, lon, place, label=None, **more):
    p = {'pos_id': pid, 'campaign_id': CAMP, 'unit_id': uid, 'battle_id': None, 'start_earliest': a, 'start_latest': a, 'end_earliest': b, 'end_latest': b,
         'show_from': None, 'show_to': None, 'lat': lat, 'lon': lon, 'via': None, 'line_end_lat': None, 'line_end_lon': None, 'map_id': None, 'map_xy': None,
         'moves_along_line': None, 'arrive_at_pace': None, 'activity': 'At ' + place, 'place_description': place, 'source_wording': None,
         'position_method': 'inferred', 'overall_confidence': 'low', 'time_basis': 'Made up', 'coord_source': 'estimate', 'coordinate_basis': 'Made up',
         'coordinate_confidence': 'low', 'coord_precision_m': 3000, 'source_ids': 'TS1', 'notes': None, 'review_status': 'Test data', 'callout': None, 'label': label}
    p.update(more); return p


def rows():
    """The real rows with the made-up war of the orientation test, and the views page on top (in memory only)."""
    W = MD.rows_storyline(MD.rows())
    W['Campaigns'].append({'campaign_id': CAMP, 'war_id': 'TST', 'name': 'Test campaign, views'})
    W['Playbacks'].append({'playback_id': VPB, 'battle_file_id': VPB, 'campaign_id': CAMP, 'record_battles': None, 'title': 'Views test: four made-up views, 1804',
                           'subtitle': 'Not history: a page in views', 'time_unit': 'day', 'time_zero': '1804-01-01', 'time_start': '1804-01-01', 'time_end': '1804-12-31',
                           'focus_start': None, 'focus_end': None, 'calendar_first': '1804-01-01', 'days_numbered': 'no', 'calendar_days': None,
                           'origin_lat': 34.8, 'origin_lon': -80.8, 'west': -83.0, 'south': 32.4, 'east': -79.2, 'north': 36.5, 'opening_label': 'The views',
                           'opening_text': 'Four made-up views.'})
    W['Playback settings'] += [{'playback_id': VPB, 'setting': k, 'value': v} for k, v in SETTINGS]
    for uid, name, label, side, br, ech, frame, steps in UNITS:
        W['Units'].append({'unit_id': uid, 'unit_name': name, 'map_label': label, 'side_id': side, 'nation': None, 'branch': br, 'echelon': ech, 'source_ids': 'TS1', 'notes': None})
        W['Tracks'].append({'track_id': uid, 'playback_id': VPB, 'unit_id': uid, 'rows': '; '.join([s[0] for s in steps] + (['VQP'] if uid == 'VU-HQ' else [])),
                            'hide_after_last_row': None, 'frame': frame, 'trail_keep_until': '1804-12-31' if uid in ('VU-HQ', 'VU-RD') else None})
        for pid, d, lat, lon, place, lab in steps:
            a, b = d.split(';'); W['Positions'].append(pos(pid, uid, a, b, lat, lon, place, lab))
    pid, uid, d, lat, lon, place, basis = PLAN; a, b = d.split(';')
    W['Positions'].append(pos(pid, uid, a, a, lat, lon, place, show_from=a, show_to=b, intent='plan', intent_basis=basis, activity='Blue commander'))
    for rid, a, b, way in ROUTES:
        W['Routes'].append({'route_id': rid, 'campaign_id': CAMP, 'from_pos_id': a, 'to_pos_id': b, 'playback': 'yes', 'kind': None, 'waypoints (lat, lon; ...)': way, 'along_recon': None})
    for ev, d, name, cid, won, lat, lon in EVENTS:
        W['Events'].append({'event_id': ev, 'campaign_id': CAMP, 'battle_id': None, 'time_earliest': d, 'time_latest': d, 'name': name, 'summary': 'A made-up clash at ' + name + '.',
                            'pos_ids': None, 'source_ids': 'TS1', 'timeline': 'name', 'playback_at': None, 'playback_label': None, 'playback_text': None})
        W['Clashes'].append({'clash_id': cid, 'playback_id': VPB, 'event_id': ev, 'kind': 'fight', 'won_by': won, 'result_method': 'stated', 'result': name + ': made-up result',
                             'captured': None, 'captured_by': None, 'ships': None, 'disputed': None, 'other_won_by': None, 'other_reading': None, 'other_source_ids': None,
                             'hypothesis_id': None, 'place': name, 'lat': lat, 'lon': lon, 'coord_source': 'estimate', 'coord_precision_m': 2000, 'coordinate_basis': 'Made up',
                             'coordinate_confidence': 'low', 'overall_confidence': 'medium', 'source_ids': 'TS1', 'notes': None, 'review_status': 'Test data'})
    for pid, name, kind, lat, lon, by in PLACES:
        W['Control places'].append({'cplace_id': pid, 'playback_id': VPB, 'name': name, 'kind': kind, 'lat': lat, 'lon': lon, 'coord_source': 'estimate', 'coord_precision_m': 1000,
                                    'coordinate_basis': 'Made up', 'coordinate_confidence': 'low', 'source_ids': 'TS1', 'notes': None})
        W['Control'].append({'control_id': pid + '-1', 'cplace_id': pid, 'from': '1804-01-01', 'held_by': by, 'basis': 'Made up', 'event_id': None, 'method': 'stated',
                             'confidence': 'medium', 'source_ids': 'TS1', 'notes': None, 'review_status': 'Test data'})
    W['Summaries'] += [{'playback_id': VPB, 'kind': 'view', 'from': a, 'to': b, 'title': ti, 'text': tx, 'source_ids': 'TS2'} for a, b, ti, tx in VIEWS]
    W.setdefault('View lines', [])
    W['View lines'] += [{'playback_id': VPB, 'view': v, 'order': o, 'number': n, 'kind': k, 'text': tx, 'tie': tie, 'at': at, 'source_ids': None if k == 'heading' else 'TS1; TS3',
                         'how written': 'Made up for the test', 'notes': None} for v, o, n, k, tx, tie, at in LINES]
    return W


def chapter():
    """A made-up chapter of one page, the views test, with an end gate: for the browser check (written into chapters/ and removed after)."""
    fid = json.load(open(os.path.join(OUT, 'battle.json'), encoding='utf-8'))['id']
    return {'format': 'warmapper-chapter/1', 'id': CHAPTER_ID, 'title': 'Made-up chapter for the views check', 'noindex': True,
            'sources': {'T1': {'author': 'Test, A.', 'title': 'Made-up source (test data)'}},
            'playbacks': [{'page': 'views-test', 'file': fid, 'gates': [GATE], 'playback': {'presenter': {'offer': True}, 'symbols': {'ship_scale': 1.45}},
                           'links': [{'kind': 'next', 'course': 'us-military-history', 'url': '../../../courses/us-military-history/', 'label': 'Back to the course page (test)', 'title': 'Test'}]}]}


def steps_chapter():
    """A made-up chapter of two pages: a real battle (Trenton) as step 1, given the seaboard of 1776 as its regional map, then the views test as steps 2 to 5."""
    fid = json.load(open(os.path.join(OUT, 'battle.json'), encoding='utf-8'))
    prev = {'kind': 'previous', 'playback': 'trenton', 'title': 'Trenton', 'label': 'Trenton', 'from': '1776-12-25T18:00', 'to': '1776-12-26T11:30', 'unit': 'minute'}
    back = {'kind': 'previous', 'playback': 'views-test', 'title': 'Views test', 'label': 'Views test', 'from': '1804-01-01', 'to': '1804-12-31', 'unit': 'day'}
    return {'format': 'warmapper-chapter/1', 'id': STEPS_ID, 'title': 'Made-up chapter for the steps check', 'noindex': True, 'sources': {},
            'steps': [{'n': 1, 'page': 'trenton', 'title': 'A battle (test)'}] + [{'n': i + 2, 'page': 'views-test', 'view': i + 1, 'title': v['title']} for i, v in enumerate(fid['views'])],
            'playbacks': [{'page': 'trenton', 'file': 'trenton-1776', 'links': [back], 'regional': {'page': 'greene-lead-up-1780', 'base': 'thr', 'under': 'r76t'}},
                          {'page': 'views-test', 'file': fid['id'], 'links': [prev, {'kind': 'next', 'course': 'us-military-history', 'url': '../../../courses/us-military-history/', 'label': 'Back to the start (test)', 'title': 'Test'}]}]}


def bad_regional():
    """What a chapter may not hand a battle as its regional map: each must be refused, with its own message."""
    b = lambda p: json.load(open(os.path.join(ROOT, 'playbacks', p, 'battle.json'), encoding='utf-8')); ok = {'page': 'greene-lead-up-1780', 'base': 'thr', 'under': 'r76t'}; built = ['greene-lead-up-1780', 'trenton', 'cowpens']; out = []
    for why, p, v, want in (('a regional map the page can take', 'trenton', ok, None), ('a page not in the chapter', 'trenton', dict(ok, page='mylae'), 'is not another built page'),
                            ('a base with no reconstructed map', 'trenton', dict(ok, base='mod'), 'has no base'), ('no such base to lay it under', 'trenton', dict(ok, under='nope'), 'the page has no base'),
                            ('a base that has a region', 'cowpens', dict(ok, under='r81t'), 'has a region of its own'), ('a name to skip that is not there', 'trenton', dict(ok, skip=['Nowhere']), 'is no name of the map'),
                            ('a setting not known', 'trenton', dict(ok, zoom=3), 'the last two if wanted')):
        try: E.chapter_regional(p, b(p), v, built, b); got = None
        except AssertionError as e: got = str(e)
        out.append((why, 'accepted' if want is None and got is None else want if want and got and want in got else None if got is None else 'wrong message: ' + got[:300]))
    return out


def export(W, name=VPB):
    with contextlib.redirect_stdout(io.StringIO()), tempfile.TemporaryDirectory() as td:
        return bf.write(E.export([p for p in W['Playbacks'] if p['playback_id'] == name][0], W), os.path.join(td, 'battle.json'))


def bad_rows():
    """The format checks on made-up faults: each must stop the export, with its own message."""
    cases = []
    def case(why, change, want):
        W = rows(); change(W)
        try: export(W); cases.append((why, None))
        except SystemExit as e: cases.append((why, want if want in str(e) else 'wrong message: ' + str(e)[:300]))
        except AssertionError as e: cases.append((why, want if want in str(e) else 'wrong message: ' + str(e)[:300]))
    def line(W, v, o): return [x for x in W['View lines'] if x['playback_id'] == VPB and x['view'] == v and x['order'] == o][0]
    case('a numbered line with no mark', lambda W: line(W, 2, 1).update(tie=None, at='1804-03-15'), 'its number would have no mark')
    case('a number on a rule line', lambda W: line(W, 2, 5).update(number=9), 'a number on a rule line')
    # 13 Dec 2026 (Greene lead-up Fix 3): a group line may carry a number when it is tied to its icons and says when they come on together
    def group_numbered(W, at='1804-09-20', tie='VC3; VC5'):
        g = line(W, 2, 4); g.update(number=4, at=at, tie=tie); line(W, 2, 7).update(number=5)
    case('a numbered group line with no `at`', lambda W: group_numbered(W, at=None), 'needs `at`')
    case('a numbered group line tied to no icon', lambda W: group_numbered(W, tie=None), 'is tied to its icons')
    case('numbers out of order', lambda W: line(W, 2, 2).update(number=3), 'where 2 comes next')
    case('a tie to a missing id', lambda W: line(W, 3, 2).update(tie='NOPE'), "tie 'NOPE' is not a clash")
    case('a line without a source', lambda W: line(W, 4, 1).update(source_ids=None), 'a line without a source')
    case('a group line tied to a force', lambda W: line(W, 2, 8).update(tie='VQ2'), 'a group line names clashes only')
    case('a view setting not known', lambda W: W['Playback settings'].append({'playback_id': VPB, 'setting': 'stepper.2.zoomz', 'value': 3}), 'is not a view setting')
    case('a view naming a track the page lacks', lambda W: [s.update(value='["VU-HQ", "NOPE"]') for s in W['Playback settings'] if s['playback_id'] == VPB and s['setting'] == 'stepper.3.tracks'], "tracks names 'NOPE'")
    # 25 Dec 2026 (D-475): the two plans in their sides' colours, a plan's number beside its force, and the flags the player knows
    def setting(k, v): return lambda W: W['Playback settings'].append({'playback_id': VPB, 'setting': k, 'value': v})
    case('side_colours on a line tied to a clash', setting('stepper.2.side_colours', True), 'is tied to no force')
    case('plan_marks on a view with no plan', setting('stepper.3.plan_marks', True), 'is tied to a plan or a hope')
    case('a flag the player does not know', lambda W: [s.update(value='{"RD": "union-1606", "BL": "grand-union-1775"}') for s in W['Playback settings'] if s['playback_id'] == VPB and s['setting'] == 'orientation.flags.sides'], 'is no flag the player draws')
    W = rows(); group_numbered(W)   # the accepted case: ties and `at` given, the numbers running on
    try: export(W); cases.append(('a numbered group line with its ties and `at`, accepted', 'accepted'))
    except (SystemExit, AssertionError) as e: cases.append(('a numbered group line with its ties and `at`, accepted', 'wrong message: ' + str(e)[:300]))
    return cases


def main():
    W = rows(); os.makedirs(OUT, exist_ok=True)
    battle = bf.write(E.export([p for p in W['Playbacks'] if p['playback_id'] == VPB][0], W), os.path.join(OUT, 'battle.json'))
    open(os.path.join(OUT, 'index.html'), 'w', encoding='utf-8').write(build.page(VPB, '../../../app', '../../../', folder=OUT))
    V = battle['views']
    print('views-test: %d views (%s), %d lines, %d numbered' % (len(V), ', '.join('%s to %s' % (v['from'], v['to']) for v in V), sum(len(v.get('lines', [])) for v in V),
                                                           sum(1 for v in V for L in v.get('lines', []) if L.get('number') is not None)))
    bad = 0
    if 'views' in battle.get('playback', {}) or 'stepper' in battle.get('playback', {}): print('  FAIL the stepper settings are left in playback'); bad += 1
    for why, got in bad_rows() + bad_regional():
        ok = got is not None and not str(got).startswith('wrong message')
        print('  %sformat check, %s: %s' % ('' if ok else 'FAIL ', why, ('accepted' if got == 'accepted' else 'caught') if ok else ('NOT CAUGHT' if got is None else got))); bad += not ok
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
