"""3 Dec 2026, P-6 of claude/punic-wars-next-session-prompts.md (Fable): Lake Trasimene, June 217 BCE, as a ninth battle playback, and the
chain round it (register W-14, D-11). Safe to run twice: run again it does nothing.

  python3 -I pipeline/recon/punic_trasimene_field_2026_12_03.py     first: the local sheet (data/recon/trasimene-217.geojson)
  python3 pipeline/punic_p6_trasimene_2026_12_03.py
  python3 tools/export_battles.py && python3 tools/build.py

Morgan's answers of 3 Dec 2026 (the session's one question):
  the chain   cut 2c in two round the battle: 2c-1 `pw2-to-trasimene` (the Apennines to Trasimene, spring 217), the battle `trasimene`, 2c-2
              `pw2-italy-217-216` (Fabius, the Falernian plain, Apulia, Cannae's depot). The course has 20 slots (18 before: one more for the cut, one for the battle; the prompt's "19" was a miscount). The two campaign slots are
              added to courses/punic-wars/course.json here; their rows are NOT loaded (P-5 places them, P-7 loads them).
  the defile  the north-east shore between Passignano and Torricella (PWH-05 a), where Lazenby and Goldsworthy both put it.
  the date    "June 217 BCE": the month, not a day.

It adds to `Punic Wars.xlsx` the battle TRASIMENE with its Phases, order of battle (Units, Assignments), positions by phase, events, playback,
settings, tracks, labels, reconstruction, five routes (the Roman march from the camp along the shore; the night march of the cavalry and the western Celts behind the hills), closing summary with its bridge and its Next link; decides PWH-05; adds PWH-109 and PWH-110
(Proposed, for Morgan: register D-39) and the gaps PWG-43 and PWG-44; and corrects one sentence of the Trebia's bridge, which named the old
2c as the next section. To `Sources and notes.xlsx` it adds S239 (Kromayer and Veith's Schlachten-Atlas), notes on the sources read, and
moves the index point PN-B-TRASIMENE out of the water. The rows are in pipeline/punic_p6_trasimene_rows_2026_12_03.py.

How the rows are rated (Morgan, 30 Nov 2026: low and inferred unless a cited source places the unit). No ancient writer gives a place on the
ground for any body of troops at Trasimene, and the site itself is a choice among readings. So every position is `inferred`, `low`: the ORDER
is Polybius's and Livy's (who lay on which side of the valley, who closed the entrance, who was in the narrows and who in the valley), the
PLACE and the LENGTHS are drawn against today's shore and say so on each row. Nothing is `stated`; nothing is `high`.
"""
import os, sys, json
import openpyxl

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, 'recon'))
import med_ancient as M
import punic_trasimene_field_2026_12_03 as FLD
import punic_p6_trasimene_rows_2026_12_03 as R

ROOT = os.path.dirname(HERE)
FOLDER = os.path.join(ROOT, 'data', 'WarMapper battle data')
WAR = os.path.join(FOLDER, 'Punic Wars.xlsx'); SHARED = os.path.join(FOLDER, 'Sources and notes.xlsx')
COURSE = os.path.join(ROOT, 'courses', 'punic-wars', 'course.json')
T, CAMP, TODAY, REV = R.T, R.CAMP, R.TODAY, R.REV
B = R.BATTLES[T]; X = R.PB
POS = [p for p in R.POS if p['battle_id'] == T]; UNITS = [u for u in R.UNITS if u[12] == T]
DEM = 'S185'
WHY = 'P-6, 3 Dec 2026 (Claude, Fable; Morgan to confirm)'
SLOT_1 = dict(id='pw2-to-trasimene', kind='campaign', title='Into Etruria, spring 217 BCE: the Apennines to Lake Trasimene', dates='spring to June 217 BCE',
              amh='Polybius, Histories, Book 3, chapters 77 to 82; Livy, Book 22, chapters 1 to 3', playback=None, parent=None)
SLOT_B = dict(id='trasimene', kind='battle', title='Battle of Lake Trasimene', dates='June 217 BCE (Roman calendar)',
              amh='Polybius, Histories, Book 3, chapters 83 to 85; Livy, Book 22, chapters 4 to 7', playback='trasimene', parent=None)
SLOT_2 = dict(title='Italy, 217 to 216 BCE: Fabius, the Falernian plain and the road to Cannae', dates='June 217 to summer 216 BCE',
              amh='Polybius, Histories, Book 3, chapters 86 to 110; Livy, Book 22, chapters 8 to 44')

# ---------------------------------------------------------------- the playback
REG = [[0, 250, 1000], [6.5, 100, 500], [8.6, 50, 250], [10.2, 20, 100]]
def terr(ext, z, steps, about): return json.dumps({'extent': ext, 'zoom': z, 'open_m': 300 if z < 9 else 60, 'smooth_m': 400 if z < 9 else 80, 'relief': 6 if z < 9 else 3, 'spots_from': 9.6 if z < 9 else 11.5, 'doubt': False, 'steps': steps, 'about': about})
T_LOCAL = ("Today's ground, from the Mapzen Terrain Tiles (SRTM and GMTED2010 courtesy of the U.S. Geological Survey; EU-DEM, Copernicus), smoothed. "
           'It is not a survey of the ancient ground: the lake\'s level and shore have moved since.')
T_REG = "Today's ground, from the Mapzen Terrain Tiles, read at tile zoom 6 and smoothed: not a survey of the ancient ground."


def playback_rows():
    sheet = FLD.SHEET; n = len(R.PHASES); d = B['first']
    row = dict(playback_id=B['pb'], battle_file_id='%s-%d-bce' % (B['pb'], 1 - int(d[:5])), campaign_id=CAMP, record_battles=T, title=X['title'], subtitle=X['subtitle'], time_unit='minute', time_zero=d + ' 00:00',
               time_start=d + ' 00:00', time_end='%s %02d:00' % (d, n), focus_start=None, focus_end=None, calendar_first=d, days_numbered='no', calendar_days=None, calendar_note=X['note'], date_precision=B['precision'],
               season=B['season'], origin_lat=B['at'][0], origin_lon=B['at'][1], west=sheet[0], south=sheet[1], east=sheet[2], north=sheet[3], opening_label='Before the battle', opening_text=X['opening'])
    lats = [p[0] for p in R.HOLD]; lons = [p[1] for p in R.HOLD]; field = [round(min(lons) - 0.012, 3), round(min(lats) - 0.008, 3), round(max(lons) + 0.012, 3), round(max(lats) + 0.008, 3)]
    S = [
        ('page_title', X['page'], None, None),
        ('based_on', '["tactical", "world-maps", "ancient", "punic-wars"]', 'The presets this battle is based on (Playback presets sheet in Sources and notes.xlsx), laid on in turn after "all"; this battle\'s own rows win over them', None),
        ('clock_title', X['clock'], None, None), ('clock', 'phase', 'The clock counts phases, not hours: the sources give the order of events and no times (SR-45)', 'Morgan, 30 Nov 2026 (Session 1): a phase clock for the Punic Wars.'),
        ('rules.blend', 25, 'Minutes of a phase (each is an hour of the playback\'s own counting) over which a unit moves to its next place', 'As the sea battles of Chapter 1 (Session 6) and the four land battles of Chapter 2.'),
        ('scale_bar', 'km', 'The scale bar\'s unit', WHY + ': the ambush runs along more than seven kilometres of shore.'),
        ('follow.min', X['follow'], 'Smallest box the camera frames, metres', WHY + ': wider than the other land battles (6,000 by 4,300), because the column and the ambush are strung along the shore.'),
        ('follow.margin', 120, None, None),
        ('follow.hold_until', '%sT00:12' % d, 'The camera stays on the whole ground until the armies have been seen on it, then eases in (the opening hold)', WHY + ': Guilford lesson, set with the positions.'),
        ('preset.field', json.dumps(field), 'A named view: [west, south, east, north]', None), ('preset.sheet', json.dumps(sheet), None, None),
        ('views.1.preset', 'field', 'Named views; the first is the one the page opens on', None), ('views.1.label', 'The ambush', None, None), ('views.1.short', 'Ambush', None, None),
        ('views.2.preset', 'sheet', None, None), ('views.2.label', 'The whole sheet', None, None), ('views.2.short', 'Sheet', None, None),
        ('opening_zoom_out', 7, 'The page opens this many zoom levels wider than the battle\'s first view, on the Mediterranean map, and eases in', 'Morgan, 30 Nov 2026 (Session 1): option B, the regional map under each battle.'),
        ('groups', json.dumps([{'side': 'ROM', 'below': 0.012, 'label': X['rom'], 'echelon': 'army'}, {'side': 'CAR', 'below': 0.012, 'label': X['car'], 'echelon': 'army'}]),
         'Zoomed right out (below this many screen pixels to a metre) each side is one symbol', WHY + ': as the four land battles of Chapter 2.'),
        ('texts.stated', 'An ancient writer names the place where this body was. Where exactly by it is not said.', None, None),
        ('texts.inferred', 'The order is from Polybius and Livy: which side of the valley, who closed the entrance, who was in the narrows and who in the valley. No source gives a place on the ground, a distance or a length, so the place and the size are drawn for this playback, against today\'s shore.', None, None),
        ('texts.moving', 'No source records this stretch. The body is drawn moving between two places.', None, None),
        ('texts.after', 'The last record for this body.', None, None), ('texts.lost', 'Not shown any more: it has broken, left the field or joined another body. Its last record is below.', None, None),
        ('found.estimate', 'drawn for this playback from the order Polybius and Livy give; no source gives the place', None, None),
        ('found.named_place', 'the place an ancient writer names, from the names index', None, None),
        ('about.1', 'The positions come from the Punic Wars workbook, built from Polybius (in W. R. Paton\'s and E. S. Shuckburgh\'s translations, the sections checked in the Greek), Livy (the Loeb text, with the Penguin translation\'s pages), '
                    'J. F. Lazenby\'s Hannibal\'s War (1978), Adrian Goldsworthy\'s The Punic Wars (2000), F. W. Walbank\'s commentary on Polybius (1957) and the plan in Kromayer and Veith\'s Schlachten-Atlas (1922). '
                    'Nothing here has been checked by a historian.', None, None),
        ('about.2', 'The ancient writers give first light, about three hours of fighting and the mist lifting, and no other hour, so the clock counts phases: each phase is one stretch of the battle in the order Polybius and Livy tell it, '
                    'and the pane says what each rests on. ' + X['note'], None, None),
        ('about.3', X['site'], None, None),
        ('about.4', 'Every body of troops is drawn where the story needs it, not where a source puts it: the ancient writers give the order of the ambush, not places, distances or lengths. So every position is rated low and carries a question mark, '
                    'and the lines are drawn long enough to read. ' + X['numbers'], None, None),
        ('about.5', 'Rome is red and Carthage purple. A crossed box is foot and a box with one stroke is horse. A line is a body drawn up, lying in wait or strung out on the march. The marks above the boxes only rank the bodies by size: '
                    'ancient armies had no divisions or brigades. Bodies that break or leave the field are removed from the map. The Roman column is drawn as three bodies end to end and the Celts as two, so that the whole shore can be seen; '
                    'the sources divide neither.', None, None),
        ('about.6', X['map'], None, None),
        ('about.7', 'Where the sources or the modern books disagree, the workbook\'s Hypotheses sheet gives each reading and says which one the playback follows. A small cross on the map marks another proposed site.', None, None),
        ('bases.1.id', 'field', None, None), ('bases.1.label', '%s with terrain' % X['base'], None, None), ('bases.1.short', X['base'], None, None), ('bases.1.recon', B['recon'], None, None),
        ('bases.1.terrain', terr([round(sheet[0] - 0.05, 2), round(sheet[1] - 0.04, 2), round(sheet[2] + 0.05, 2), round(sheet[3] + 0.04, 2)], 10, [[0, 100, 500], [10.2, 50, 250], [11.6, 20, 100], [12.8, 10, 50]], T_LOCAL), None, None),
        ('bases.1.region', 'rgn', 'The regional map this sheet lies on: drawn round it and when zoomed out', None),
        ('bases.1.region_fade', '["stream", "water", "bank"]', 'Kinds of line on the regional map that fade out as this sheet fades in',
         WHY + ': the regional map draws the lake from Natural Earth, good to about a kilometre; beside the sheet\'s own finer shore it would show two lakes. The streams as the four land battles.'),
        ('bases.2.id', 'mod', None, None), ('bases.2.use', 'current', 'A standard map from the presets (base.current)', None),
        ('bases.3.id', 'rgn', None, None), ('bases.3.label', 'The Mediterranean, 264-146 BCE', None, None), ('bases.3.short', 'Region', None, None), ('bases.3.recon', 'med-ancient', None, None), ('bases.3.hidden', True, None, None),
        ('bases.3.note', 'The reconstruction of the Mediterranean the battle\'s own sheet lies on.', None, None), ('bases.3.terrain', terr(M.SHEET, 6, REG, T_REG), None, None),
    ]
    return row, S


ABOUT = ('This is a WarMapper reconstruction, not a period map: no map of these years can be fitted to the ground. The lake and the streams are today\'s, read from elevation data. '
         'No road, wood, reed bed or building of the time is drawn, because none is known. Nothing here has been checked by a historian.')
def recon_rows():
    row = dict(playback_id=B['pb'], recon_id=B['recon'], title=FLD.TITLE, label='%s (reconstructed)' % X['base'], about=ABOUT + ' ' + X['recon_note'], file='data/recon/%s.geojson' % B['recon'], style=None, made=TODAY,
               review_status=REV, notes='The lake good to about 60 m as the shore lies today; streams good to 200 or 300 m in a cut valley and to a kilometre on a flat. Not drawn: '
               + '; '.join(n[0][0].lower() + n[0][1:] for n in FLD.NOT_DRAWN) + ' (pipeline/recon/punic_trasimene_field_2026_12_03.py, NOT_DRAWN).',
               credit='WarMapper reconstruction from the Mapzen Terrain Tiles (USGS, Copernicus EU-DEM)')
    layers = [dict(recon_id=B['recon'], layer_id=l[0], order=l[1], title=l[2], kind=l[3], source_id=l[4], link=l[5], link_label=l[6], method=l[7], confidence=l[8], **{'from': FLD.SPAN[0], 'to': FLD.SPAN[1]}, how_read=l[9], review_status=REV)
              for l in FLD.layers()]
    return row, layers


# ---------------------------------------------------------------- checks before anything is written
def checks():
    """Every row names a unit and phases that exist; every drawn unit has a row; every point lies inside the sheet; every row is inferred and low;
    and every point lies on land as the sheet draws the lake, unless the row is one of the two that say they are at or in the water."""
    from shapely.geometry import Point, shape
    bad = []; uids = {u[0] for u in UNITS}; box = FLD.SHEET
    g = json.load(open(os.path.join(ROOT, 'data', 'recon', B['recon'] + '.geojson'))); lake = shape(next(f for f in g['features'] if f['properties']['id'] == 'TRA-LAKE')['geometry'])
    wet_ok = {p['pos_id'] for p in POS if 'water' in (p['coordinate_basis'] or '') or 'lake' in (p['activity'] or '').lower()}
    seen = set()
    for p in POS:
        if p['unit_id'] not in uids: bad.append('%s: no unit %s' % (p['pos_id'], p['unit_id']))
        if p['pos_id'] in seen: bad.append('%s: twice' % p['pos_id'])
        seen.add(p['pos_id'])
        if (p['position_method'], p['overall_confidence']) != ('inferred', 'low'): bad.append('%s: rated %s, %s (no source places a body at Trasimene)' % (p['pos_id'], p['position_method'], p['overall_confidence']))
        pts = [(p['lat'], p['lon'])] + ([tuple(float(v) for v in x.split(',')) for x in p['via'].split(';')] if p['via'] else []) + ([(p['line_end_lat'], p['line_end_lon'])] if p['line_end_lat'] is not None else [])
        for la, lo in pts:
            if not (box[0] <= lo <= box[2] and box[1] <= la <= box[3]): bad.append('%s: %.4f, %.4f is off the sheet' % (p['pos_id'], la, lo))
            if p['pos_id'] not in wet_ok and lake.contains(Point(lo, la)): bad.append('%s: %.4f, %.4f lies in the lake' % (p['pos_id'], la, lo))
    for u in UNITS:
        if u[0] in R.TRACKS and not any(p['unit_id'] == u[0] for p in POS): bad.append('%s: a drawn unit with no row' % u[0])
    for la, lo in [l[2] for l in R.LABELS if l[4] != 'water']:
        if lake.contains(Point(lo, la)): bad.append('label at %.4f, %.4f lies in the lake' % (la, lo))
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
def find(ws, key, col=1):
    for row in ws.iter_rows(min_row=2):
        if row[col - 1].value == key: return row
    return None


def course():
    """The two slots of 2c and the battle's slot, in reading order; the chapter's order and its words. Run again it changes nothing."""
    c = json.load(open(COURSE, encoding='utf-8')); sec = c['sections'][0]; pbs = sec['playbacks']; ids = [p['id'] for p in pbs]
    if 'trasimene' not in ids:
        i = ids.index('pw2-italy-217-216'); pbs[i].update(SLOT_2); pbs[i:i] = [dict(SLOT_1), dict(SLOT_B)]
        ch = next(x for x in sec['chapters'] if x['id'] == 'punic-2'); j = ch['order'].index('pw2-italy-217-216'); ch['order'][j:j] = ['pw2-to-trasimene', 'trasimene']
        ch['about'] = ('Eleven sections, read in order: Hannibal\'s march, five land battles and the campaigns between them. Hannibal\'s march and the five battles (the Trebia, Lake Trasimene, Cannae, the Metaurus and Zama) are built; '
                       'the other five campaigns are not built yet.')
        c['about'] = c['about'].replace('Chapter 2\'s four battles and Hannibal\'s march on 1 and 2 Dec 2026 (Sessions 10 to 12); its other campaigns are not built yet.',
                                        'Chapter 2\'s four battles and Hannibal\'s march on 1 and 2 Dec 2026 (Sessions 10 to 12) and Lake Trasimene on 3 Dec 2026 (P-6), when the section for 217 to 216 was cut in two round it; its other campaigns are not built yet.')
        json.dump(c, open(COURSE, 'w', encoding='utf-8'), indent=1, ensure_ascii=False); open(COURSE, 'a', encoding='utf-8').write('\n')
        return True
    return False


def main():
    bad = checks()
    assert not bad, '\n'.join(bad)
    wb = openpyxl.load_workbook(WAR)
    if find(wb['Playbacks'], 'trasimene') is not None: print('trasimene is already in the workbook: nothing done'); course(); return
    # ---- Sources and notes.xlsx
    sh = openpyxl.load_workbook(SHARED); ws = sh['Sources']; h = header(ws); have = {r[0].value for r in ws.iter_rows(min_row=2)}
    for s in R.SOURCES:
        assert s['source_id'] not in have, s['source_id'] + ' is taken'; add(ws, s)
    for row in ws.iter_rows(min_row=2):
        sid = row[0].value
        if sid in R.SOURCE_NOTES: c = row[h.index('notes')]; c.value = (c.value or '') + R.SOURCE_NOTES[sid]
        if sid in R.USED:
            c = row[h.index('used_for')]
            if 'Trasimene' not in (c.value or ''): c.value = ((c.value + '; ') if c.value else '') + 'Lake Trasimene (P-6)'
    ws = sh['Gazetteer']; gh = header(ws)
    for row in ws.iter_rows(min_row=2):
        u = R.GAZETTEER.get(row[0].value)
        if u:
            for k, v in u.items(): row[gh.index(k)].value = v
    rm = sh['Read me']; rm.insert_rows(1, 3)
    rm.cell(1, 1, 'What changed on 3 December 2026: Lake Trasimene, a ninth battle of the Punic Wars (P-6)')
    rm.cell(2, 1, 'Punic Wars.xlsx: Lake Trasimene (June 217 BCE), playback "trasimene" on the phase clock: %d units, %d position rows (all inferred, low), %d events; PWH-05 decided by Morgan (the north-east shore, Passignano to Torricella); '
                  'PWH-109 and PWH-110 proposed; gaps PWG-43 and PWG-44. Source S239 (Kromayer and Veith, Schlachten-Atlas, 1922). The index point PN-B-TRASIMENE moved out of the water to 43.168, 12.187. '
                  'Written by pipeline/punic_p6_trasimene_2026_12_03.py and pipeline/recon/punic_trasimene_field_2026_12_03.py.' % (len(UNITS), len(POS), len(R.EVENTS)))
    # ---- the war workbook
    add(wb['Battles'], R.BATTLE_ROW)
    for n, label, text, basis, src in R.PHASES:
        add(wb['Phases'], dict(phase_id=B['ph'] % n, battle_id=T, label=label, start=None, end=None, source_ids=src, notes=None, n=n, text=text, basis=basis))
    n = 0
    for name in os.listdir(FOLDER):
        if name.endswith('.xlsx') and not name.startswith('~') and name != os.path.basename(SHARED):
            o = openpyxl.load_workbook(os.path.join(FOLDER, name), read_only=True)
            n = max([n] + [int(r[0][1:]) for r in o['Assignments'].iter_rows(min_row=2, values_only=True) if r and r[0]])
    first_a = n + 1
    for (uid, name, label, side, nation, ech, src, notes, parent, cmd, strength, asrc, bid, branch) in UNITS:
        add(wb['Units'], {'unit_id': uid, 'unit_name': name, 'map_label': label, 'side_id': side, 'nation': nation, 'branch': branch, 'echelon': ech, 'source_ids': src, 'sourced?': 'yes', 'notes': notes})
        n += 1
        add(wb['Assignments'], {'assign_id': 'A%03d' % n, 'unit_id': uid, 'parent_unit_id': parent, 'commander': cmd, 'strength / equipment': strength, 'valid_from': B['first'], 'valid_to': B['last'], 'source_ids': asrc})
    ws = wb['Positions']
    for p in POS:
        r = last_row(ws) + 1
        add(ws, dict(p, unit_name='=INDEX(Units!$B:$B,MATCH(D%d,Units!$A:$A,0))' % r, side='=INDEX(Units!$D:$D,MATCH(D%d,Units!$A:$A,0))' % r,
                     map_link='=IF(O%d="","",HYPERLINK("https://www.openstreetmap.org/?mlat="&O%d&"&mlon="&P%d&"#map=13/"&O%d&"/"&P%d,"Open map"))' % (r, r, r, r, r)))
    for rt in R.ROUTES: add(wb['Routes'], rt)
    ids = {p['pos_id'] for p in POS}
    for (eid, bid, ph, name, summary, rows, src, label) in R.EVENTS:
        for x in rows.split('; '): assert x in ids, (eid, x)
        add(wb['Events'], dict(event_id=eid, campaign_id=CAMP, battle_id=T, time_earliest=B['first'], time_latest=B['last'], name=name, summary=summary, pos_ids=rows, source_ids=src, timeline='name', playback_label=label,
                               phase_from=B['ph'] % ph, date_precision=B['precision'], season=B['season']))
    ws = wb['Hypotheses']; hh = header(ws)
    for u in R.HYP_UPDATE:
        row = find(ws, u['hypothesis_id']); u = dict(u); hist = u.pop('_history'); u['rows'] = u['rows'] % len(POS)
        for k, v in u.items(): row[hh.index(k)].value = v
        c = row[hh.index('history')]; c.value = (c.value or '') + hist
    for hrow in R.HYP:
        assert find(ws, hrow['hypothesis_id']) is None, hrow['hypothesis_id'] + ' is taken'; add(ws, hrow)
    for gid, bid, gap, effect, close in R.GAPS:
        assert find(wb['Gaps'], gid) is None, gid + ' is taken'
        add(wb['Gaps'], {'gap_id': gid, 'battle_id': bid, 'gap': gap, 'effect on the data': effect, 'how to close it': close, 'status in v2': 'Open (new on 3 Dec 2026, P-6).'})
    titles = {r[0]: r[1] for r in sh['Sources'].iter_rows(min_row=2, values_only=True)}
    row, settings = playback_rows(); add(wb['Playbacks'], row)
    for s in settings: add(wb['Playback settings'], {'playback_id': B['pb'], 'setting': s[0], 'value': s[1], 'what it does': s[2], 'why': s[3]})
    add(wb['Nations'], dict(playback_id=B['pb'], name='Rome', short='Roman')); add(wb['Nations'], dict(playback_id=B['pb'], name='Carthage', short='Carthaginian'))
    for u in UNITS:
        if u[0] in R.TRACKS:
            hide, loose = R.TRACKS[u[0]]; add(wb['Tracks'], dict(playback_id=B['pb'], track_id=u[0], unit_id=u[0], rows='; '.join(p['pos_id'] for p in POS if p['unit_id'] == u[0]), hide_after_last_row=hide, loose=loose))
    for (text, other, ll, level, kind, show, approx, place) in R.LABELS:
        add(wb['Labels'], dict(playback_id=B['pb'], text=text, other_name=other, lat=ll[0], lon=ll[1], level=level, kind=kind, show=show, approximate=approx, recon=B['recon'] if show == 'recon' else None, place_id=place))
    rrow, layers = recon_rows(); add(wb['Reconstructions'], rrow)
    for l in layers: add(wb['Recon layers'], l)
    used = sorted({s.strip() for p in POS for s in p['source_ids'].split(';')} | {DEM}, key=lambda s: int(s[1:]))
    ws = wb['Source uses']
    for sid in used:
        r = last_row(ws) + 1
        add(ws, dict(source_id=sid, title=titles[sid], campaign_id=CAMP, playback_id=B['pb'],
                     positions='=COUNTIFS(Positions!$X:$X,"*"&$A%d&"*",Positions!$C:$C,"%s")' % (r, T), events='=COUNTIFS(Events!$I:$I,"*"&$A%d&"*",Events!$C:$C,"%s")' % (r, T),
                     routes='=COUNTIFS(Routes!$K:$K,"*"&$A%d&"*",Routes!$C:$C,"%s")' % (r, T), units='=COUNTIFS(Units!$J:$J,"*"&$A%d&"*",Units!$A:$A,"PW-%s-*")' % (r, B['code']),
                     period_maps='=COUNTIFS(Maps!$G:$G,$A%d,Maps!$A:$A,$D%d)' % (r, r), total='=SUM(E%d:I%d)' % (r, r)))
    # ---- the closing summary, the bridge and Next (the chain: tests/orientation/check_punic_chain.py)
    Sm = R.SUMMARY
    add(wb['Summaries'], {'playback_id': B['pb'], 'kind': 'end', 'from': B['last'], 'to': B['last'], 'title': Sm['title'], 'text': Sm['text'], 'source_ids': Sm['source_ids'], 'how written': Sm['how'], 'bridge': Sm['bridge']})
    ws = wb['Next links']; nl = max(int(r[0].value[3:]) for r in ws.iter_rows(min_row=2) if r[0].value)
    add(ws, dict(link_id='NPW%02d' % (nl + 1), from_playback=B['pb'], to_playback='course:punic-wars', label='Back to the Punic Wars course page', chapter='punic-2',
                 notes='Chapter 2 (P-6, 3 Dec 2026). The slots before and after this battle (2c-1 pw2-to-trasimene, 2c-2 pw2-italy-217-216) are not built, so Next leads back to the course page and there is no way back; the full load (P-7) rewrites it.'))
    ws = wb['Summaries']; sh_ = header(ws); row = next(r for r in ws.iter_rows(min_row=2) if r[0].value == 'trebia' and r[1].value == 'end'); c = row[sh_.index('bridge')]
    old = 'Italy, 217 to 216 BCE, the next section, is not built yet.'; new = 'The next section, the Apennines to Lake Trasimene in the spring of 217 BCE, is not built yet.'
    assert old in c.value, 'the Trebia bridge has changed: read it'; c.value = c.value.replace(old, new)
    r2 = wb['Read me']
    for row in r2.iter_rows(min_row=1):
        if row[0].value and str(row[0].value).startswith('What is here so far'):
            row[1].value = (row[1].value or '') + (' P-6 (3 Dec 2026): Lake Trasimene, a fifth land battle of Chapter 2 (battle TRASIMENE; phases PH-PW-TS1 to 7; units PW-TS-..; positions PW-TS01 to PW-TS%02d; events PWE-TS1 to 7; '
                                                   'playback trasimene with its settings, labels, reconstruction trasimene-217, closing summary and Next link; PWH-05 decided, PWH-109 and PWH-110 proposed; gaps PWG-43 and PWG-44).' % len(POS))
    wb.save(WAR); sh.save(SHARED); course()
    print('Lake Trasimene: %d units (%d drawn), %d positions (all inferred, low), %d events, assignments A%03d to A%03d, 1 hypothesis decided and %d new, %d gaps, %d source' % (
        len(UNITS), len(R.TRACKS), len(POS), len(R.EVENTS), first_a, n, len(R.HYP), len(R.GAPS), len(R.SOURCES)))


if __name__ == '__main__':
    if '--check' in sys.argv: print('\n'.join(checks()) or 'every row is on its sheet, on land unless it says it is in the water, and inferred and low')
    else: main()
