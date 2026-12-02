"""2 Dec 2026, Session 14 of claude/punic-wars-prompt.md: the Siege of Carthage, spring 147 to spring 146 BCE (Chapter 3, section 3b). Run once.

  python3 -I pipeline/recon/punic_ch3_carthage_2026_12_02.py     first: the plan of Carthage (data/recon/carthage-146.geojson)
  python3 pipeline/punic_ch3_siege_2026_12_02.py
  python3 tools/export_battles.py && python3 tools/build.py

It adds to `Punic Wars.xlsx` the campaign PUN3, the battle CARTHAGE with its thirteen phases (each with its own date), the order of battle
(Units, Assignments), the positions by phase, the routes, events, hypotheses, gaps, the playback `carthage-siege` with its settings, tracks,
labels and reconstruction; to `Sources and notes.xlsx` the sources S230 to S232 and three names of the index. Run again it does nothing.
The rows are in pipeline/punic_ch3_siege_rows_2026_12_02.py, which says how they were read and rated.

New in the workbook: Phases columns `date_precision` and `season` (with the `start` and `end` the sheet already had), for a playback whose
phases are seasons apart. New in a reconstruction's GeoJSON: `phase_from`, `phase_to`, `phase_share` on a feature that comes on in a phase.
Both are read by tools/export_battles.py and are optional: no other playback has them.

Not done here (Session 15): the end summary, the bridge, the Next links and the course page's slot. Section 3a (pw3-war-declared) is not built.
"""
import os, sys, json, math
import openpyxl

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, 'recon')); sys.path.insert(0, HERE)
import med_ancient as M
import punic_ch3_carthage_2026_12_02 as SK
import punic_ch3_siege_rows_2026_12_02 as R

ROOT = os.path.dirname(HERE)
FOLDER = os.path.join(ROOT, 'data', 'WarMapper battle data')
WAR = os.path.join(FOLDER, 'Punic Wars.xlsx'); SHARED = os.path.join(FOLDER, 'Sources and notes.xlsx')
CAMP, BID, PB_ID, RID, TODAY, REV = R.CAMP, R.BID, R.PB_ID, R.RECON, R.TODAY, R.REV
POS, UNITS, PHASES, EVENTS, PB, LABELS = R.POS, R.UNITS, R.PHASES, R.EVENTS, R.PLAYBACK, R.LABELS
DEM = 'S185'; SHEET = R.SHEET; N = R.NPH; D0 = R.ZERO
WHY = 'Session 14, 2 Dec 2026 (Claude; Morgan to confirm)'
def T(n): return '%sT%02d:00' % (D0, n - 1)     # the moment phase n begins on the playback's own clock

# ---------------------------------------------------------------- the playback
REG = [[0, 250, 1000], [6.5, 100, 500], [8.6, 50, 250], [10.2, 20, 100]]
T_LOCAL = ("Today's ground, from the Mapzen Terrain Tiles (SRTM and GMTED2010 courtesy of the U.S. Geological Survey), cleaned of buildings and smoothed. "
           'It is not a survey of the ancient ground: the coast, the lake and the low ground of the isthmus have changed, and today\'s city covers the site.')
T_REG = "Today's ground, from the Mapzen Terrain Tiles, read at tile zoom 6 and smoothed: not a survey of the ancient ground."

def playback_rows():
    lats = [p[0] for p in R.SETTINGS_EXTRA['hold']]; lons = [p[1] for p in R.SETTINGS_EXTRA['hold']]
    field = [min(lons), min(lats), max(lons), max(lats)]
    row = dict(playback_id=PB_ID, battle_file_id='carthage-siege-147-146-bce', campaign_id=CAMP, record_battles=BID, title=PB['title'], subtitle=PB['subtitle'], time_unit='minute', time_zero=D0 + ' 00:00', time_start=D0 + ' 00:00',
               time_end='%s %02d:00' % (D0, N), focus_start=None, focus_end=None, calendar_first=D0, days_numbered='no', calendar_days=None, calendar_note=PB['note'], date_precision='season', season='spring',
               origin_lat=36.85306, origin_lon=10.32306, west=SHEET[0], south=SHEET[1], east=SHEET[2], north=SHEET[3], opening_label='Before the siege', opening_text=PB['opening'])
    terr = lambda ext, z, steps, about: json.dumps({'extent': ext, 'zoom': z, 'open_m': 300 if z < 9 else 230, 'smooth_m': 400 if z < 9 else 60, 'relief': 6 if z < 9 else 4, 'spots_from': 9.6 if z < 9 else 12.5, 'doubt': False, 'steps': steps, 'about': about})
    S = [
        ('page_title', PB['page'], None, None),
        ('based_on', '["tactical", "world-maps", "ancient", "punic-wars"]', 'The presets this battle is based on (Playback presets sheet in Sources and notes.xlsx), laid on in turn after "all"; this battle\'s own rows win over them', None),
        ('clock_title', PB['clock'], None, None), ('clock', 'phase', 'The clock counts phases, not hours or days: Appian gives the order of the siege and its seasons (SR-45). Each phase has its own date (Phases start, end, date_precision, season)',
                                                   'Morgan, 30 Nov 2026 (Session 1): a phase clock for the Punic Wars. Session 13 (2 Dec 2026): the siege by phases, because days are known only for the last week.'),
        ('rules.blend', 25, 'Minutes of a phase (each is an hour of the playback\'s own counting) over which a unit moves to its next place', 'As the sea battles of Chapter 1 (Session 6): on a phase clock a move should take a good part of the phase to be seen.'),
        ('scale_bar', 'km', 'The scale bar\'s unit', WHY + ': a siege over an isthmus 4 km wide and a march of 25 km; the tactical preset\'s yards suit a field of a mile or two.'),
        ('follow.min', PB['follow'], 'Smallest box the camera frames, metres', WHY + ': the fight in the streets is a few hundred metres across.'), ('follow.margin', 120, None, None),
        ('follow.wait', json.dumps([{'from': T(4), 'tracks': ['PW-CA-ARMY']}, {'from': T(4), 'until': T(9), 'tracks': ['PW-CA-GAR']}, {'until': T(3), 'tracks': ['PW-CA-FLEET']}, {'from': T(7), 'tracks': ['PW-CA-FLEET']},
                                    {'until': T(8), 'tracks': ['PW-CA-SN', 'PW-CA-LAE']}]),
         'Bodies the camera leaves out of its frame for a stretch: `from` a moment on, `until` a moment, or between the two (times on the playback\'s own clock: phase n begins at hour n - 1)',
         WHY + ': the army stands in its lines from phase 4, the garrison on the wall until phase 9 and the fleet off the sea front before phase 3 and from phase 7; framing them would hold the camera 6 km wide while the fight is at the harbour. '
               'Scipio\'s and Laelius\'s columns stand in the lines in phase 7 only so that they can be seen setting off for Nepheris.'),
        ('follow.hold_until', '%sT00:12' % D0, 'The camera stays on the whole ground until the armies have been seen on it, then eases in (the opening hold)', WHY + ': Guilford lesson, set with the positions.'),
        ('preset.field', json.dumps(field), 'A named view: [west, south, east, north]', None), ('preset.city', json.dumps([10.3080, 36.8300, 10.3420, 36.8580]), None, None), ('preset.sheet', json.dumps(SHEET), None, None),
        ('views.1.preset', 'field', 'Named views; the first is the one the page opens on', None), ('views.1.label', 'The isthmus and the city', None, None), ('views.1.short', 'Siege', None, None),
        ('views.2.preset', 'city', None, None), ('views.2.label', 'The harbours and Byrsa', None, None), ('views.2.short', 'City', None, None),
        ('views.3.preset', 'sheet', None, None), ('views.3.label', 'The whole sheet, with Nepheris', None, None), ('views.3.short', 'Sheet', None, None),
        ('opening_zoom_out', 7, 'The page opens this many zoom levels wider than the battle\'s first view, on the Mediterranean map, and eases in', 'Morgan, 30 Nov 2026 (Session 1): option B, the regional map under each battle.'),
        ('groups', json.dumps([{'side': 'ROM', 'below': 0.008, 'label': PB['rom'], 'echelon': 'army'}, {'side': 'CAR', 'below': 0.008, 'label': PB['car'], 'echelon': 'army'}]),
         'Zoomed right out (below this many screen pixels to a metre) each side is one symbol', WHY + ': 0.008 keeps the bodies apart on the whole sheet and gathers them on the regional map.'),
        ('texts.stated', 'Appian names the place where this body was: the lines, the mole, the quay, the round harbour, the forum, the temple or Nepheris. Where that place lay on the ground is known only for the round harbour and Byrsa.', None, None),
        ('texts.inferred', 'What this body did is from Appian. He gives no place on the ground for it, and the plan of the city is itself a sketch, so the place and the size are drawn for this playback.', None, None),
        ('texts.moving', 'No source records this stretch. The body is drawn moving between two places.', None, None),
        ('texts.after', 'The last record for this body.', None, None), ('texts.lost', 'Not shown any more: it has broken, withdrawn or joined another body. Its last record is below.', None, None),
        ('found.estimate', 'drawn for this playback from what Appian says the body did; no source gives the place', None, None),
        ('found.named_place', 'the place Appian names, as the sketch of the city draws it', None, None),
        ('about.1', 'The positions come from the Punic Wars workbook, built from Appian\'s Libyca (sections 95 to 132, in Horace White\'s translation), the fragments of Polybius, Book 38 (W. R. Paton\'s translation), '
                    'Adrian Goldsworthy\'s The Punic Wars (2000) and Yann Le Bohec\'s chapter in A Companion to the Punic Wars (2011). Appian is the only continuous account, and both modern books follow him. Nothing here has been checked by a historian.', None, None),
        ('about.2', 'No ancient writer gives a day or an hour for anything in the siege, so the clock counts phases: thirteen stretches of the year from spring 147 to spring 146 BCE, in the order Appian tells them. '
                    'Each phase shows its own date as closely as the sources give it, a season or only the year, and the pane says what it rests on. ' + PB['note'], None, None),
        ('about.3', PB['site'], None, None),
        ('about.4', 'Every body of troops and ships is drawn where the story needs it. A few stand at a place Appian names; none stands at a place a source fixes on the ground, except by the round harbour and on Byrsa. '
                    'So every position is rated low and carries a question mark, and the lines are drawn long enough to read. ' + PB['numbers'], None, None),
        ('about.5', 'Rome is red and Carthage purple; Gulussa\'s Numidians fight for Rome and are labelled by their people. A crossed box is foot, a box with one stroke is horse, and a galley is ships. A line is a body drawn up along a wall, a ditch or a quay. '
                    'The marks above the boxes only rank the bodies by size: ancient armies had no divisions or brigades. Bodies that break, withdraw or join another are removed from the map.', None, None),
        ('about.6', PB['map'], None, None),
        ('about.7', 'Where the sources or the modern books disagree, the workbook\'s Hypotheses sheet gives each reading and says which one the playback follows. A small cross on the map marks another proposed site. '
                    'One disagreement matters for the whole map: Goldsworthy\'s sketch map puts the triple wall, and so the Roman lines, about 3 km nearer the city than they are drawn here.', None, None),
        ('bases.1.id', 'field', None, None), ('bases.1.label', '%s with terrain' % PB['base'], None, None), ('bases.1.short', PB['base'], None, None), ('bases.1.recon', RID, None, None),
        ('bases.1.terrain', terr([round(SHEET[0] - 0.05, 2), round(SHEET[1] - 0.04, 2), round(SHEET[2] + 0.05, 2), round(SHEET[3] + 0.04, 2)], 12, [[0, 100, 500], [10.2, 50, 250], [11.6, 20, 100], [12.8, 10, 50], [14.2, 5, 25]], T_LOCAL),
         None, WHY + ': tile zoom 12 with buildings cleaned off (open_m 230), as Manila: the site is under a modern city, and a street-scale fight needs the hill of Byrsa to read.'),
        ('bases.1.region', 'rgn', 'The regional map this sheet lies on: drawn round it and when zoomed out', None),
        ('bases.2.id', 'mod', None, None), ('bases.2.use', 'current', 'A standard map from the presets (base.current)', None),
        ('bases.3.id', 'rgn', None, None), ('bases.3.label', 'The Mediterranean, 264-146 BCE', None, None), ('bases.3.short', 'Region', None, None), ('bases.3.recon', 'med-ancient', None, None), ('bases.3.hidden', True, None, None),
        ('bases.3.note', 'The reconstruction of the Mediterranean the battle\'s own sheet lies on.', None, None), ('bases.3.terrain', terr(M.SHEET, 6, REG, T_REG), None, None),
    ]
    return row, S

def recon_rows():
    row = dict(playback_id=PB_ID, recon_id=RID, title=SK.TITLE, label='%s (a sketch)' % PB['base'], about=R.ABOUT, file='data/recon/%s.geojson' % RID, style=None, made=TODAY, review_status=REV,
               notes='Every line is rated low. Not drawn: ' + '; '.join(n[0][0].lower() + n[0][1:] for n in SK.NOT_DRAWN) + ' (pipeline/recon/punic_ch3_carthage_2026_12_02.py, NOT_DRAWN).',
               credit='WarMapper sketch from Appian\'s description, on the Mapzen Terrain Tiles (USGS)')
    layers = [dict(recon_id=RID, layer_id=l[0], order=l[1], title=l[2], kind=l[3], source_id=l[4], link=l[5], link_label=l[6], method=l[7], confidence=l[8], **{'from': SK.SPAN[0], 'to': SK.SPAN[1]}, how_read=l[9], review_status=REV)
              for l in SK.layers()]
    return row, layers

# ---------------------------------------------------------------- checks before anything is written
def checks():
    """Every row names a body and phases that exist and lies on the sheet; every drawn body has a row; a ship lies on water and a body of men on
    land (the builders on the mole excepted); a route by sea keeps to the water and a route by land to the land, within 150 m of the drawn shore."""
    from shapely.geometry import shape, Point, LineString
    from shapely.ops import unary_union
    bad = []; uids = {u[0]: u for u in UNITS}; G = json.load(open(os.path.join(ROOT, 'data', 'recon', RID + '.geojson')))
    water = unary_union([shape(f['geometry']) for f in G['features'] if f['properties']['kind'] in ('sea', 'water')]).buffer(0)
    near = water.buffer(0.0015); inland = water.buffer(-0.0015)
    seen = set()
    for p in POS:
        if p['pos_id'] in seen: bad.append('%s: twice' % p['pos_id'])
        seen.add(p['pos_id'])
        if p['unit_id'] not in uids: bad.append('%s: no unit %s' % (p['pos_id'], p['unit_id'])); continue
        for k in ('phase_from', 'phase_to'):
            if not (1 <= int(p[k][8:]) <= N): bad.append('%s: phase %s' % (p['pos_id'], p[k]))
        naval = uids[p['unit_id']][13] == 'Naval'
        pts = [(p['lat'], p['lon'])] + ([(p['line_end_lat'], p['line_end_lon'])] if p['line_end_lat'] is not None else [])
        for la, lo in pts:
            if not (SHEET[0] <= lo <= SHEET[2] and SHEET[1] <= la <= SHEET[3]): bad.append('%s: %.4f, %.4f is off the sheet' % (p['pos_id'], la, lo))
            wet = water.contains(Point(lo, la))
            if naval and not wet: bad.append('%s: a ship at %.5f, %.5f, which is on land' % (p['pos_id'], la, lo))
            if not naval and wet and p['pos_id'] not in R.ON_WATER_OK: bad.append('%s: a body of men at %.5f, %.5f, which is on water' % (p['pos_id'], la, lo))
        if p['position_method'] == 'stated' and 'Appian' not in p['source_wording']: bad.append('%s: stated, with no wording from a source' % p['pos_id'])
        if p['overall_confidence'] != 'low': bad.append('%s: rated above low' % p['pos_id'])
    for u in UNITS:
        if u[0] in R.TRACKS and not any(p['unit_id'] == u[0] for p in POS): bad.append('%s: a drawn unit with no row' % u[0])
    at = {p['pos_id']: p for p in POS}
    for r in R.ROUTES:
        a, b = at[r['from_pos_id']], at[r['to_pos_id']]
        mid = lambda p: ((p['lat'] + (p['line_end_lat'] if p['line_end_lat'] is not None else p['lat'])) / 2, (p['lon'] + (p['line_end_lon'] if p['line_end_lon'] is not None else p['lon'])) / 2)
        pts = [mid(a)] + [tuple(float(x) for x in q.split(',')) for q in r['waypoints (lat, lon; ...)'].split(';')] + [mid(b)]
        line = LineString([(lo, la) for la, lo in pts])
        if r['kind'] == 'sea':
            dry = line.difference(near)
            if dry.length * 100 > 0.05: bad.append('%s: a route by sea with %.0f m over land' % (r['route_id'], dry.length * 100000))
        else:
            wet = line.intersection(inland)
            if wet.length * 100 > 0.05: bad.append('%s: a route by land with %.0f m over water' % (r['route_id'], wet.length * 100000))
    return bad

# ---------------------------------------------------------------- writing
def header(ws): return [c.value for c in ws[1]]
def last_row(ws):
    r = ws.max_row
    while r > 1 and ws.cell(r, 1).value in (None, ''): r -= 1
    return r
def add(ws, row):
    h = header(ws); r = last_row(ws) + 1
    for k in row: assert k in h, '%s: no column %r' % (ws.title, k)
    for c, name in enumerate(h, 1):
        v = row.get(name)
        if v is not None: ws.cell(r, c, v)
    return r
def column(ws, name):
    h = header(ws)
    if name not in h: ws.cell(1, len(h) + 1, name)


def main():
    bad = checks()
    assert not bad, '\n'.join(bad)
    wb = openpyxl.load_workbook(WAR)
    if any(row[0].value == PB_ID for row in wb['Playbacks'].iter_rows(min_row=2)): print('%s is already in the workbook: nothing done' % PB_ID); return
    # ---- Sources and notes.xlsx
    sh = openpyxl.load_workbook(SHARED); ws = sh['Sources']; h = header(ws); have = {r[0].value for r in ws.iter_rows(min_row=2)}
    for s in R.SOURCES:
        assert s['source_id'] not in have, s['source_id']; add(ws, s)
    for row in ws.iter_rows(min_row=2):
        sid = row[0].value
        if sid in R.SOURCE_NOTES: c = row[h.index('notes')]; c.value = (c.value or '') + R.SOURCE_NOTES[sid]
        if sid in R.USED:
            c = row[h.index('used_for')]
            if 'Session 14' not in (c.value or ''): c.value = ((c.value + '; ') if c.value else '') + 'the Siege of Carthage (Session 14)'
    gz = sh['Gazetteer']; have = {r[0].value for r in gz.iter_rows(min_row=2)}
    for g in R.GAZ:
        assert g['place_id'] not in have, g['place_id']; add(gz, g)
    for f in R.FORMS: add(sh['Name forms'], f)
    rm = sh['Read me']; rm.insert_rows(1, 3)
    rm.cell(1, 1, 'What changed on 2 December 2026: the Siege of Carthage (Punic Wars, Session 14)')
    rm.cell(2, 1, 'Punic Wars.xlsx: the Siege of Carthage, spring 147 to spring 146 BCE, playback "carthage-siege" on the phase clock in thirteen phases, each with its own date: %d bodies, %d position rows, %d routes, %d events, '
                  'hypotheses PWH-79, PWH-84 to PWH-90, PWH-92 and PWH-95 to PWH-97 (PWH-79 and PWH-87 decided by Morgan; PWH-12 updated) and gaps PWG-30 to PWG-39. Sources S229 (the Periochae) and S230 to S232 (the archaeology of the harbours, as Session 13 read them). '
                  'Three names in the index: Megara, the taenia and the lake. The plan of the city is a WarMapper sketch, every line low; every position is low. '
                  'Written by pipeline/punic_ch3_siege_2026_12_02.py and pipeline/recon/punic_ch3_carthage_2026_12_02.py.' % (len(UNITS), len(POS), len(R.ROUTES), len(EVENTS)))
    # ---- the war workbook
    add(wb['Campaigns'], dict(campaign_id=CAMP, war_id='PUN', name='The Third Punic War', start_date='-0148-01-01', end_date='-0145-12-31',
                              notes='149 to 146 BCE (astronomical years -0148 to -0145). Session 14 loads the siege of 147 to 146; section 3a (the consuls\' war of 149 to 147) and the chapter\'s chain come with Session 15.'))
    add(wb['Battles'], R.BATTLE_ROW)
    column(wb['Phases'], 'date_precision'); column(wb['Phases'], 'season')
    for n, label, text, basis, src in PHASES:
        d = R.PHASE_DATE[n]
        add(wb['Phases'], dict(phase_id=R.PH % n, battle_id=BID, label=label, start=d[0], end=d[1], source_ids=src, notes=None, n=n, text=text, basis=basis, date_precision=d[2], season=d[3]))
    n = 0
    for name in os.listdir(FOLDER):
        if name.endswith('.xlsx') and not name.startswith('~') and name != os.path.basename(SHARED):
            o = openpyxl.load_workbook(os.path.join(FOLDER, name), read_only=True)
            n = max([n] + [int(r[0][1:]) for r in o['Assignments'].iter_rows(min_row=2, values_only=True) if r and r[0]])
    for (uid, name, label, side, nation, ech, src, notes, parent, cmd, strength, asrc, bid, branch) in UNITS:
        add(wb['Units'], {'unit_id': uid, 'unit_name': name, 'map_label': label, 'side_id': side, 'nation': nation, 'branch': branch, 'echelon': ech, 'source_ids': src, 'sourced?': 'yes', 'notes': notes})
        n += 1
        add(wb['Assignments'], {'assign_id': 'A%03d' % n, 'unit_id': uid, 'parent_unit_id': parent, 'commander': cmd, 'strength / equipment': strength, 'valid_from': '-0146-03-01', 'valid_to': '-0145-05-31', 'source_ids': asrc})
    ws = wb['Positions']
    for p in POS:
        r = last_row(ws) + 1
        add(ws, dict(p, unit_name='=INDEX(Units!$B:$B,MATCH(D%d,Units!$A:$A,0))' % r, side='=INDEX(Units!$D:$D,MATCH(D%d,Units!$A:$A,0))' % r,
                     map_link='=IF(O%d="","",HYPERLINK("https://www.openstreetmap.org/?mlat="&O%d&"&mlon="&P%d&"#map=14/"&O%d&"/"&P%d,"Open map"))' % (r, r, r, r, r)))
    for rt in R.ROUTES: add(wb['Routes'], rt)
    ids = {p['pos_id'] for p in POS}
    for (eid, ph, name, summary, rows, src, label) in EVENTS:
        d = R.PHASE_DATE[ph]
        for x in rows.split('; '): assert x in ids, (eid, x)
        add(wb['Events'], dict(event_id=eid, campaign_id=CAMP, battle_id=BID, time_earliest=d[0], time_latest=d[1], name=name, summary=summary, pos_ids=rows, source_ids=src, timeline='name', playback_label=label,
                               phase_from=R.PH % ph, date_precision=d[2], season=d[3]))
    ws = wb['Hypotheses']; hh = header(ws); have = {r[0].value for r in ws.iter_rows(min_row=2)}
    for u in R.HYP_UPDATE:
        row = next(r for r in ws.iter_rows(min_row=2) if r[0].value == u['hypothesis_id'])
        for k, v in u.items(): row[hh.index(k)].value = v
    for hrow in R.HYP:
        assert hrow['hypothesis_id'] not in have, hrow['hypothesis_id']; add(ws, hrow)
    have = {r[0].value for r in wb['Gaps'].iter_rows(min_row=2)}
    for gid, gap, effect, close in R.GAPS:
        assert gid not in have, gid
        add(wb['Gaps'], {'gap_id': gid, 'battle_id': BID, 'gap': gap, 'effect on the data': effect, 'how to close it': close, 'status in v2': 'Open (new on 2 Dec 2026, Session 14; PWG-30 to PWG-36 as Session 13 proposed them).'})
    titles = {r[0]: r[1] for r in sh['Sources'].iter_rows(min_row=2, values_only=True)}
    row, settings = playback_rows(); add(wb['Playbacks'], row)
    for s in settings: add(wb['Playback settings'], {'playback_id': PB_ID, 'setting': s[0], 'value': s[1], 'what it does': s[2], 'why': s[3]})
    add(wb['Nations'], dict(playback_id=PB_ID, name='Rome', short='Roman')); add(wb['Nations'], dict(playback_id=PB_ID, name='Carthage', short='Carthaginian'))
    for u in UNITS:
        if u[0] in R.TRACKS:
            hide, loose = R.TRACKS[u[0]]; add(wb['Tracks'], dict(playback_id=PB_ID, track_id=u[0], unit_id=u[0], rows='; '.join(p['pos_id'] for p in POS if p['unit_id'] == u[0]), hide_after_last_row=hide, loose=loose))
    for (text, other, ll, level, kind, show, approx, place) in LABELS:
        for where in (['recon'] + (['current'] if level == 0 else []) if show == 'both' else [show]):
            add(wb['Labels'], dict(playback_id=PB_ID, text=text, other_name=other, lat=ll[0], lon=ll[1], level=level, kind=kind, show=where, approximate=approx, recon=RID if where == 'recon' else None, place_id=place))
    rrow, layers = recon_rows(); add(wb['Reconstructions'], rrow)
    for l in layers: add(wb['Recon layers'], l)
    used = sorted({s.strip() for p in POS for s in p['source_ids'].split(';')} | {l[4] for l in SK.layers()} | {DEM}, key=lambda s: int(s[1:]))
    ws = wb['Source uses']
    for sid in used:
        r = last_row(ws) + 1
        add(ws, dict(source_id=sid, title=titles[sid], campaign_id=CAMP, playback_id=PB_ID,
                     positions='=COUNTIFS(Positions!$X:$X,"*"&$A%d&"*",Positions!$C:$C,"%s")' % (r, BID), events='=COUNTIFS(Events!$I:$I,"*"&$A%d&"*",Events!$C:$C,"%s")' % (r, BID),
                     routes='=COUNTIFS(Routes!$K:$K,"*"&$A%d&"*",Routes!$C:$C,"%s")' % (r, BID), units='=COUNTIFS(Units!$J:$J,"*"&$A%d&"*",Units!$A:$A,"PW-CA-*")' % r,
                     period_maps='=COUNTIFS(Maps!$G:$G,$A%d,Maps!$A:$A,$D%d)' % (r, r), total='=SUM(E%d:I%d)' % (r, r)))
    r2 = wb['Read me']
    for row in r2.iter_rows(min_row=1):
        if row[0].value and str(row[0].value).startswith('What is here so far'):
            row[1].value = (row[1].value or '') + (' Session 14 (2 Dec 2026): the campaign PUN3 and the Siege of Carthage, 147 to 146 BCE (battle CARTHAGE, phases PH-PW-CA1 to 13 each with its own date, units PW-CA-.., positions PW-CA01 to PW-CA%02d, '
                                                   'routes RPW-CA1 to 8, events PWE-CA1 to 13, playback carthage-siege with its settings, labels and the sketch carthage-146; hypotheses PWH-79, PWH-84 to 90, 92, 95 to 97; gaps PWG-30 to PWG-39).' % len(POS))
    wb.save(WAR); sh.save(SHARED)
    print('The Siege of Carthage: %d bodies, %d positions (%d stated, %d inferred; all low), %d routes, %d events, %d hypotheses new and %d updated, %d gaps, %d sources' % (
        len(UNITS), len(POS), sum(p['position_method'] == 'stated' for p in POS), sum(p['position_method'] == 'inferred' for p in POS), len(R.ROUTES), len(EVENTS), len(R.HYP), len(R.HYP_UPDATE), len(R.GAPS), len(R.SOURCES)))


def course():
    """The course page's slot for the siege: built, so it can be opened from the page. The chapter is not gated yet: the end summary, the bridge
    and the Next links come with Session 15."""
    f = os.path.join(ROOT, 'courses', 'punic-wars', 'course.json'); c = json.load(open(f, encoding='utf-8')); sec = c['sections'][0]; pbs = {p['id']: p for p in sec['playbacks']}
    if pbs['carthage-siege'].get('playback'): return
    pbs['carthage-siege'].update(playback=PB_ID, title='The Siege of Carthage', dates='147 to 146 BCE', amh='Appian, Libyca, sections 117 to 131')
    pbs['pw3-war-declared'].update(amh='Appian, Libyca, sections 74 to 116')   # Morgan, 2 Dec 2026 (Session 13, question 1): 3a ends at Scipio's camp before Carthage
    ch = next(x for x in sec['chapters'] if x['id'] == 'punic-3')
    ch['about'] = 'Two sections, read in order. The Siege of Carthage is built (Session 14, 2 Dec 2026); the campaign before it, and the summaries and Next buttons that join the two, are not built yet.'
    c['about'] = c['about'].replace('its campaigns and Chapter 3 are not built yet.', 'its other campaigns are not built yet. Of Chapter 3 the Siege of Carthage was built on 2 Dec 2026 (Session 14).')
    open(f, 'w', encoding='utf-8').write(json.dumps(c, ensure_ascii=False, indent=1))


if __name__ == '__main__':
    if '--check' in sys.argv: print('\n'.join(checks()) or 'every row is on the sheet, every ship on water, every body of men on land')
    else: main(); course()
