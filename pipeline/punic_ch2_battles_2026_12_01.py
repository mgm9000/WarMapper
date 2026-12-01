"""1 Dec 2026, Sessions 10 and 11 of claude/punic-wars-prompt.md: the four land battles of the Second Punic War (Chapter 2):
the Trebia (December 218 BCE), Cannae (2 August 216 BCE), the Metaurus (22 June 207 BCE) and Zama (202 BCE). Run once.

  python3 -I pipeline/recon/punic_ch2_fields_2026_12_01.py     first: the four local sheets (data/recon/trebia-218, cannae-216, metaurus-207, zama-202)
  python3 pipeline/punic_ch2_battles_2026_12_01.py
  python3 tools/export_battles.py && python3 tools/build.py

It adds to `Punic Wars.xlsx` the campaign PUN2 and, for each battle, its Battles and Phases rows, order of battle (Units, Assignments), positions
by phase, events, hypotheses, gaps, playback, settings, tracks, labels and reconstruction; to `Sources and notes.xlsx` the sources S226 and
S227 and the index point of the Metaurus. Run again it does nothing. The rows are in
pipeline/punic_ch2_battle_rows_2026_12_01.py.

The sites are Morgan's decisions of 1 Dec 2026: the Trebia on the west bank (PWH-06), Cannae on the right bank (PWH-04), the Metaurus on the
right bank by S. Angelo (PWH-17), Zama drawn as an illustration in the plain of Draa el Metnan (PWH-01).

How the rows are rated (Morgan, 30 Nov 2026: low and inferred unless a cited source places the unit). No source gives a place on the ground
for any body of troops in any of the four battles, and three of the four fields are not located at all. So every position in a fight is
`inferred`, `low`: the ORDER is Polybius's and Livy's (who stood on which wing, who was in front, who moved round whom), the PLACE and the
LENGTHS are drawn for the playback and say so on each row. A few rows are `stated`, `low`: a town an ancient writer names (Placentia, the
camp by Sena). Nothing is `high`. Polybius is cited by book.chapter.section (the sections read in the Greek of the Perseus edition, the
translation Paton's, S196, and Shuckburgh's, S217); Livy by book.chapter.section (read in the Loeb text on Perseus, S227; the Penguin pages
of S202 are the ones Sessions 8 and 9 recorded); Lazenby (S226) and Goldsworthy (S199) by printed page, each page read for this session.
No hour is in any source: the clock counts phases (SR-45).
"""
import os, sys, json, math
import openpyxl

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, 'recon'))
import med_ancient as M
import punic_ch2_fields_2026_12_01 as FLD
import punic_ch2_battle_rows_2026_12_01 as R

ROOT = os.path.dirname(HERE)
FOLDER = os.path.join(ROOT, 'data', 'WarMapper battle data')
WAR = os.path.join(FOLDER, 'Punic Wars.xlsx'); SHARED = os.path.join(FOLDER, 'Sources and notes.xlsx')
CAMP, TODAY, REV = R.CAMP, R.TODAY, R.REV
BATTLES, POS, UNITS, PHASES, EVENTS, PB, LABELS = R.BATTLES, R.POS, R.UNITS, R.PHASES, R.EVENTS, R.PB, R.LABELS
DEM = 'S185'

# ---------------------------------------------------------------- playbacks
REG = [[0, 250, 1000], [6.5, 100, 500], [8.6, 50, 250], [10.2, 20, 100]]
def terr(ext, z, steps, about): return json.dumps({'extent': ext, 'zoom': z, 'open_m': 300 if z < 9 else 60, 'smooth_m': 400 if z < 9 else 80, 'relief': 6 if z < 9 else 3, 'spots_from': 9.6 if z < 9 else 11.5, 'doubt': False, 'steps': steps, 'about': about})
T_LOCAL = ("Today's ground, from the Mapzen Terrain Tiles (SRTM and GMTED2010 courtesy of the U.S. Geological Survey; EU-DEM, Copernicus), smoothed. "
           'It is not a survey of the ancient ground: rivers have moved and valley floors have filled since.')
T_REG = "Today's ground, from the Mapzen Terrain Tiles, read at tile zoom 6 and smoothed: not a survey of the ancient ground."
WHY = 'Sessions 10 and 11, 1 Dec 2026 (Claude; Morgan to confirm)'

def sheet_of(bid): return next(f for f in FLD.FIELDS if f[0] == BATTLES[bid]['recon'])

def playback_rows(bid):
    B = BATTLES[bid]; X = PB[bid]; rid = B['recon']; sheet = sheet_of(bid)[1]; n = len(PHASES[bid]); d = B['first']
    row = dict(playback_id=B['pb'], battle_file_id='%s-%d-bce' % (B['pb'], 1 - int(d[:5])), campaign_id=CAMP, record_battles=bid, title=X['title'], subtitle=X['subtitle'], time_unit='minute', time_zero=d + ' 00:00', time_start=d + ' 00:00',
               time_end='%s %02d:00' % (d, n), focus_start=None, focus_end=None, calendar_first=d, days_numbered='no', calendar_days=None, calendar_note=X['note'], date_precision=B['precision'], season=B['season'],
               origin_lat=B['at'][0], origin_lon=B['at'][1], west=sheet[0], south=sheet[1], east=sheet[2], north=sheet[3], opening_label='Before the battle', opening_text=X['opening'])
    lats = [p[0] for p in X['hold']]; lons = [p[1] for p in X['hold']]; field = [round(min(lons) - 0.012, 3), round(min(lats) - 0.008, 3), round(max(lons) + 0.012, 3), round(max(lats) + 0.008, 3)]
    S = [
        ('page_title', X['page'], None, None),
        ('based_on', '["tactical", "world-maps", "ancient", "punic-wars"]', 'The presets this battle is based on (Playback presets sheet in Sources and notes.xlsx), laid on in turn after "all"; this battle\'s own rows win over them', None),
        ('clock_title', X['clock'], None, None), ('clock', 'phase', 'The clock counts phases, not hours: the sources give the order of events and no times (SR-45)', 'Morgan, 30 Nov 2026 (Session 1): a phase clock for the Punic Wars.'),
        ('rules.blend', 25, 'Minutes of a phase (each is an hour of the playback\'s own counting) over which a unit moves to its next place', 'As the sea battles of Chapter 1 (Session 6): on a phase clock a move should take a good part of the phase to be seen.'),
        ('scale_bar', 'km', 'The scale bar\'s unit', WHY + ': fields several kilometres across; the tactical preset\'s yards suit a field of a mile or two.'),
        ('follow.min', X['follow'], 'Smallest box the camera frames, metres', None), ('follow.margin', 120, None, None),
        ('follow.hold_until', '%sT00:12' % d, 'The camera stays on the whole ground until the armies have been seen on it, then eases in (the opening hold)', WHY + ': Guilford lesson, set with the positions.'),
        ('preset.field', json.dumps(field), 'A named view: [west, south, east, north]', None), ('preset.sheet', json.dumps(sheet), None, None),
        ('views.1.preset', 'field', 'Named views; the first is the one the page opens on', None), ('views.1.label', 'The fight', None, None), ('views.1.short', 'Fight', None, None),
        ('views.2.preset', 'sheet', None, None), ('views.2.label', 'The whole sheet', None, None), ('views.2.short', 'Sheet', None, None),
        ('opening_zoom_out', 7, 'The page opens this many zoom levels wider than the battle\'s first view, on the Mediterranean map, and eases in', 'Morgan, 30 Nov 2026 (Session 1): option B, the regional map under each battle.'),
        ('groups', json.dumps([{'side': 'ROM', 'below': 0.012, 'label': X['rom'], 'echelon': 'army'}, {'side': 'CAR', 'below': 0.012, 'label': X['car'], 'echelon': 'army'}]),
         'Zoomed right out (below this many screen pixels to a metre) each side is one symbol', WHY + ': 0.012 keeps the bodies apart on the field and gathers them on the whole sheet and the regional map.'),
        ('texts.stated', 'An ancient writer names the town or camp where this body was. Where exactly by it is not said.', None, None),
        ('texts.inferred', 'The order is from Polybius and Livy: which wing, which line, who was in front and who went round whom. No source gives a place on the ground, a distance or a length, so the place and the size are drawn for this playback.', None, None),
        ('texts.moving', 'No source records this stretch. The body is drawn moving between two places.', None, None),
        ('texts.after', 'The last record for this body.', None, None), ('texts.lost', 'Not shown any more: it has broken, left the field or joined another body. Its last record is below.', None, None),
        ('found.estimate', 'drawn for this playback from the order Polybius and Livy give; no source gives the place', None, None),
        ('found.named_place', 'the town or camp an ancient writer names, from the names index', None, None),
        ('about.1', 'The positions come from the Punic Wars workbook, built from Polybius (in W. R. Paton\'s and E. S. Shuckburgh\'s translations, the sections checked in the Greek), Livy (the Loeb text, with the Penguin translation\'s pages), '
                    'J. F. Lazenby\'s Hannibal\'s War (1978) and Adrian Goldsworthy\'s The Punic Wars (2000). Nothing here has been checked by a historian.', None, None),
        ('about.2', 'No ancient writer gives an hour, so the clock counts phases: each phase is one stretch of the battle in the order Polybius and Livy tell it, and the pane says what each rests on. ' + X['note'], None, None),
        ('about.3', X['site'], None, None),
        ('about.4', 'Every body of troops is drawn where the story needs it, not where a source puts it: the ancient writers give the order of the line, not places, distances or lengths. So every position in the fight is rated low and carries a question mark, '
                    'and the lines are drawn long enough to read. ' + X['numbers'], None, None),
        ('about.5', 'Rome is red and Carthage purple. A crossed box is foot, a box with one stroke is horse, and a box with an arched back and trunk is elephants. A line is a body drawn up for battle. The marks above the boxes only rank the bodies by size: '
                    'ancient armies had no divisions or brigades. Bodies that break, leave the field or join another are removed from the map.', None, None),
        ('about.6', X['map'], None, None),
        ('about.7', 'Where the sources or the modern books disagree, the workbook\'s Hypotheses sheet gives each reading and says which one the playback follows. A small cross on the map marks another proposed site.', None, None),
        ('bases.1.id', 'field', None, None), ('bases.1.label', '%s with terrain' % X['base'], None, None), ('bases.1.short', X['base'], None, None), ('bases.1.recon', rid, None, None),
        ('bases.1.terrain', terr([round(sheet[0] - 0.05, 2), round(sheet[1] - 0.04, 2), round(sheet[2] + 0.05, 2), round(sheet[3] + 0.04, 2)], 10 if bid != 'ZAMA' else 9, [[0, 100, 500], [10.2, 50, 250], [11.6, 20, 100], [12.8, 10, 50]], T_LOCAL), None, None),
        ('bases.1.region', 'rgn', 'The regional map this sheet lies on: drawn round it and when zoomed out', None),
        ('bases.1.region_fade', '["stream"]', 'Kinds of line on the regional map that fade out as this sheet fades in',
         WHY + ': the regional map draws these rivers coarsely (the Ofanto to about 3 km); beside the sheet\'s own finer line they would show two rivers.'),
        ('bases.2.id', 'mod', None, None), ('bases.2.use', 'current', 'A standard map from the presets (base.current)', None),
        ('bases.3.id', 'rgn', None, None), ('bases.3.label', 'The Mediterranean, 264-146 BCE', None, None), ('bases.3.short', 'Region', None, None), ('bases.3.recon', 'med-ancient', None, None), ('bases.3.hidden', True, None, None),
        ('bases.3.note', 'The reconstruction of the Mediterranean the battle\'s own sheet lies on.', None, None), ('bases.3.terrain', terr(M.SHEET, 6, REG, T_REG), None, None),
    ]
    return row, S

ABOUT = ('This is a WarMapper reconstruction, not a period map: no map of these years can be fitted to the ground. The rivers are today\'s valley floors, read from elevation data; every one of them has moved since and none is corrected. '
         'No road, wood, marsh or building of the time is drawn, because none is known. Nothing here has been checked by a historian.')
def recon_rows(bid):
    B = BATTLES[bid]; f = sheet_of(bid); rid, sheet, span, pre, title = f[0], f[1], f[2], f[3], f[4]
    row = dict(playback_id=B['pb'], recon_id=rid, title=title, label='%s (reconstructed)' % PB[bid]['base'], about=ABOUT + (' ' + PB[bid]['recon_note'] if PB[bid].get('recon_note') else ''),
               file='data/recon/%s.geojson' % rid, style=None, made=TODAY, review_status=REV,
               notes='Rivers good to 200 or 300 m in a cut valley and to a kilometre on a flat, as they run today. Not drawn: ' + '; '.join(n[0][0].lower() + n[0][1:] for n in FLD.NOT_DRAWN) + ' (pipeline/recon/punic_ch2_fields_2026_12_01.py, NOT_DRAWN).',
               credit='WarMapper reconstruction from the Mapzen Terrain Tiles (USGS, Copernicus EU-DEM)')
    layers = [dict(recon_id=rid, layer_id=l[0], order=l[1], title=l[2], kind=l[3], source_id=l[4], link=l[5], link_label=l[6], method=l[7], confidence=l[8], **{'from': span[0], 'to': span[1]}, how_read=l[9], review_status=REV)
              for l in FLD.layers(rid)]
    return row, layers

# ---------------------------------------------------------------- checks before anything is written
def checks():
    """Every row names a unit and phases that exist; every unit has a row; every line and point lies inside its battle's sheet; on the three
    sheets with a decided bank, every row in the fight lies on that bank of today's river as the sheet draws it."""
    from shapely.geometry import LineString, Point
    bad = []; uids = {u[0]: u[12] for u in UNITS}
    for p in POS:
        if p['unit_id'] not in uids: bad.append('%s: no unit %s' % (p['pos_id'], p['unit_id']))
        elif uids[p['unit_id']] != p['battle_id']: bad.append('%s: unit of another battle' % p['pos_id'])
        box = sheet_of(p['battle_id'])[1]
        pts = [(p['lat'], p['lon'])] + ([(p['line_end_lat'], p['line_end_lon'])] if p['line_end_lat'] is not None else [])
        for la, lo in pts:
            if not (box[0] <= lo <= box[2] and box[1] <= la <= box[3]): bad.append('%s: %.4f, %.4f is off its sheet' % (p['pos_id'], la, lo))
    for u in UNITS:
        if u[0] in R.TRACKS and not any(p['unit_id'] == u[0] for p in POS): bad.append('%s: a drawn unit with no row' % u[0])
    seen = set()
    for p in POS:
        if p['pos_id'] in seen: bad.append('%s: twice' % p['pos_id'])
        seen.add(p['pos_id'])
    for bid, (fid, side_of, lo_ph) in R.BANK.items():
        g = json.load(open(os.path.join(ROOT, 'data', 'recon', BATTLES[bid]['recon'] + '.geojson')))
        river = next(f for f in g['features'] if f['properties']['id'] == fid)['geometry']['coordinates']
        lines = [LineString(l) for l in river]
        for p in POS:
            if p['battle_id'] != bid or p['pos_id'] in R.BANK_FREE: continue
            for la, lo in [(p['lat'], p['lon'])] + ([(p['line_end_lat'], p['line_end_lon'])] if p['line_end_lat'] is not None else []):
                # the nearest point of the river: is the row on the side the battle is drawn on?
                pt = Point(lo, la); l = min(lines, key=lambda x: x.distance(pt)); q = l.interpolate(l.project(pt))
                if not side_of(la, lo, q.y, q.x): bad.append('%s: %.4f, %.4f lies across the river from the adopted bank' % (p['pos_id'], la, lo))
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


def main():
    bad = checks()
    assert not bad, '\n'.join(bad)
    wb = openpyxl.load_workbook(WAR)
    if any(row[0].value == 'trebia' for row in wb['Playbacks'].iter_rows(min_row=2)): print('trebia is already in the workbook: nothing done'); return
    # ---- Sources and notes.xlsx
    sh = openpyxl.load_workbook(SHARED); ws = sh['Sources']; h = header(ws); have = {r[0].value for r in ws.iter_rows(min_row=2)}
    for s in R.SOURCES:
        assert s['source_id'] not in have, s['source_id']; add(ws, s)
    for row in ws.iter_rows(min_row=2):
        sid = row[0].value
        if sid in R.SOURCE_NOTES: c = row[h.index('notes')]; c.value = (c.value or '') + R.SOURCE_NOTES[sid]
        if sid in R.USED:
            c = row[h.index('used_for')]
            if 'Sessions 10 and 11' not in (c.value or ''): c.value = ((c.value + '; ') if c.value else '') + 'the Trebia, Cannae, the Metaurus, Zama (Sessions 10 and 11)'
    ws = sh['Gazetteer']; gh = header(ws)
    for row in ws.iter_rows(min_row=2):
        u = R.GAZETTEER.get(row[0].value)
        if u:
            for k, v in u.items(): row[gh.index(k)].value = v
    rm = sh['Read me']; rm.insert_rows(1, 3)
    rm.cell(1, 1, 'What changed on 1 December 2026: the four land battles of the Second Punic War (Punic Wars, Sessions 10 and 11)')
    rm.cell(2, 1, 'Punic Wars.xlsx: the Trebia (December 218 BCE), Cannae (2 August 216 BCE), the Metaurus (22 June 207 BCE) and Zama (202 BCE), playbacks "trebia", "cannae", "metaurus" and "zama" on the phase clock: %d units, %d position rows, %d events, '
                  'hypotheses PWH-59 and PWH-63 to PWH-73 (PWH-01, PWH-04, PWH-06 and PWH-17 decided by Morgan) and gaps PWG-24 to PWG-28. Sources S226 (Lazenby, Hannibal\'s War) and S227 (the Loeb Livy on Perseus). '
                  'A new branch of unit, elephants, with its own mark. The index point of the Metaurus moved to the right bank. Every position in a fight is inferred and low. '
                  'Written by pipeline/punic_ch2_battles_2026_12_01.py and pipeline/recon/punic_ch2_fields_2026_12_01.py.' % (len(UNITS), len(POS), len(EVENTS)))
    # ---- the war workbook
    add(wb['Campaigns'], dict(campaign_id=CAMP, war_id='PUN', name='The Second Punic War', start_date='-0217-01-01', end_date='-0200-12-31',
                              notes='218 to 201 BCE (astronomical years -0217 to -0200). Sessions 10 and 11 load its four battles; the chapter\'s campaign and orientation playbacks come with Session 12.'))
    for b in R.BATTLE_ROWS: add(wb['Battles'], b)
    for bid, rows in PHASES.items():
        for n, label, text, basis, src in rows:
            add(wb['Phases'], dict(phase_id=BATTLES[bid]['ph'] % n, battle_id=bid, label=label, start=None, end=None, source_ids=src, notes=None, n=n, text=text, basis=basis))
    n = 0
    for name in os.listdir(FOLDER):
        if name.endswith('.xlsx') and not name.startswith('~') and name != os.path.basename(SHARED):
            o = openpyxl.load_workbook(os.path.join(FOLDER, name), read_only=True)
            n = max([n] + [int(r[0][1:]) for r in o['Assignments'].iter_rows(min_row=2, values_only=True) if r and r[0]])
    for (uid, name, label, side, nation, ech, src, notes, parent, cmd, strength, asrc, bid, branch) in UNITS:
        add(wb['Units'], {'unit_id': uid, 'unit_name': name, 'map_label': label, 'side_id': side, 'nation': nation, 'branch': branch, 'echelon': ech, 'source_ids': src, 'sourced?': 'yes', 'notes': notes})
        n += 1; B = BATTLES[bid]
        add(wb['Assignments'], {'assign_id': 'A%03d' % n, 'unit_id': uid, 'parent_unit_id': parent, 'commander': cmd, 'strength / equipment': strength, 'valid_from': B['first'], 'valid_to': B['last'], 'source_ids': asrc})
    ws = wb['Positions']
    for p in POS:
        r = last_row(ws) + 1
        add(ws, dict(p, unit_name='=INDEX(Units!$B:$B,MATCH(D%d,Units!$A:$A,0))' % r, side='=INDEX(Units!$D:$D,MATCH(D%d,Units!$A:$A,0))' % r,
                     map_link='=IF(O%d="","",HYPERLINK("https://www.openstreetmap.org/?mlat="&O%d&"&mlon="&P%d&"#map=13/"&O%d&"/"&P%d,"Open map"))' % (r, r, r, r, r)))
    for rt in R.ROUTES: add(wb['Routes'], rt)
    ids = {p['pos_id'] for p in POS}
    for (eid, bid, ph, name, summary, rows, src, label) in EVENTS:
        B = BATTLES[bid]
        for x in rows.split('; '): assert x in ids, (eid, x)
        add(wb['Events'], dict(event_id=eid, campaign_id=CAMP, battle_id=bid, time_earliest=B['first'], time_latest=B['last'], name=name, summary=summary, pos_ids=rows, source_ids=src, timeline='name', playback_label=label,
                               phase_from=B['ph'] % ph, date_precision=B['precision'], season=B['season']))
    ws = wb['Hypotheses']; hh = header(ws)
    for u in R.HYP_UPDATE:
        row = next(r for r in ws.iter_rows(min_row=2) if r[0].value == u['hypothesis_id'])
        for k, v in u.items(): row[hh.index(k)].value = v
    for hrow in R.HYP: add(ws, hrow)
    for gid, bid, gap, effect, close in R.GAPS: add(wb['Gaps'], {'gap_id': gid, 'battle_id': bid, 'gap': gap, 'effect on the data': effect, 'how to close it': close, 'status in v2': 'Open (new on 1 Dec 2026, Sessions 10 and 11).'})
    titles = {r[0]: r[1] for r in sh['Sources'].iter_rows(min_row=2, values_only=True)}
    for bid, B in BATTLES.items():
        row, settings = playback_rows(bid); add(wb['Playbacks'], row)
        for s in settings: add(wb['Playback settings'], {'playback_id': B['pb'], 'setting': s[0], 'value': s[1], 'what it does': s[2], 'why': s[3]})
        add(wb['Nations'], dict(playback_id=B['pb'], name='Rome', short='Roman')); add(wb['Nations'], dict(playback_id=B['pb'], name='Carthage', short='Carthaginian'))
        for u in UNITS:
            if u[12] == bid and u[0] in R.TRACKS:
                hide, loose = R.TRACKS[u[0]]; add(wb['Tracks'], dict(playback_id=B['pb'], track_id=u[0], unit_id=u[0], rows='; '.join(p['pos_id'] for p in POS if p['unit_id'] == u[0]), hide_after_last_row=hide, loose=loose))
        for (text, other, ll, level, kind, show, approx, place) in LABELS[bid]:
            for where in (['recon'] + (['current'] if level == 0 else []) if show == 'both' else [show]):
                add(wb['Labels'], dict(playback_id=B['pb'], text=text, other_name=other, lat=ll[0], lon=ll[1], level=level, kind=kind, show=where, approximate=approx, recon=B['recon'] if where == 'recon' else None, place_id=place))
        rrow, layers = recon_rows(bid); add(wb['Reconstructions'], rrow)
        for l in layers: add(wb['Recon layers'], l)
        used = sorted({s.strip() for p in POS if p['battle_id'] == bid for s in p['source_ids'].split(';')} | {DEM}, key=lambda s: int(s[1:]))
        ws = wb['Source uses']
        for sid in used:
            r = last_row(ws) + 1
            add(ws, dict(source_id=sid, title=titles[sid], campaign_id=CAMP, playback_id=B['pb'],
                         positions='=COUNTIFS(Positions!$X:$X,"*"&$A%d&"*",Positions!$C:$C,"%s")' % (r, bid), events='=COUNTIFS(Events!$I:$I,"*"&$A%d&"*",Events!$C:$C,"%s")' % (r, bid),
                         routes='=COUNTIFS(Routes!$K:$K,"*"&$A%d&"*",Routes!$C:$C,"%s")' % (r, bid), units='=COUNTIFS(Units!$J:$J,"*"&$A%d&"*",Units!$A:$A,"PW-%s-*")' % (r, B['code']),
                         period_maps='=COUNTIFS(Maps!$G:$G,$A%d,Maps!$A:$A,$D%d)' % (r, r), total='=SUM(E%d:I%d)' % (r, r)))
    r2 = wb['Read me']
    for row in r2.iter_rows(min_row=1):
        if row[0].value and str(row[0].value).startswith('What is here so far'):
            row[1].value = (row[1].value or '') + (' Sessions 10 and 11 (1 Dec 2026): the campaign PUN2 and the four land battles of Chapter 2, the Trebia, Cannae, the Metaurus and Zama (battles, phases, units, positions PW-TR.., PW-CN.., PW-ME.., PW-ZA.., '
                                                   'events PWE-TR1 to PWE-ZA7, playbacks trebia, cannae, metaurus and zama with their settings, labels and reconstructions; hypotheses PWH-59 and PWH-63 to PWH-73; gaps PWG-24 to PWG-28).')
    wb.save(WAR); sh.save(SHARED)
    print('Punic Wars, Chapter 2 battles: %d units, %d positions (%d stated, %d inferred; all low), %d events, %d hypotheses new and %d updated, %d gaps, %d sources' % (
        len(UNITS), len(POS), sum(p['position_method'] == 'stated' for p in POS), sum(p['position_method'] == 'inferred' for p in POS), len(EVENTS), len(R.HYP), len(R.HYP_UPDATE), len(R.GAPS), len(R.SOURCES)))


if __name__ == '__main__':
    if '--check' in sys.argv: print('\n'.join(checks()) or 'every row is on its sheet and on the adopted bank')
    else: main()
