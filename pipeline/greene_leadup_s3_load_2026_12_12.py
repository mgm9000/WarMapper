"""HIST 340 Greene lead-up, Session 3 (Sonnet, 12 Dec 2026): load the rows Morgan approved in Session 2 as the new page greene-lead-up-1780.

Written against tools/data_io.py (SR-23, D-124). Run once from the repository root:  python3 pipeline/greene_leadup_s3_load_2026_12_12.py
It reads the Session 2 rows from pipeline/greene_leadup_s3_rows/ (copies of claude/greene-lead-up-session2-*.csv in the WarMapper Project, as they stood
after Morgan's answers D-164 to D-170 on 12 Dec 2026), stops if an id is taken, and changes nothing it has already changed.

WHAT IT LOADS (Revolutionary War book unless named)
  Campaigns            ARW-GL
  Playbacks            greene-lead-up-1780 (the page), Playback settings, Summaries (the four views), View lines (the box of each view)
  Units, Tracks        GL-* (copies of the brief's GB-* units where a row is the same force; GL-MO and GL-FR-S are new)
  Positions, Routes    GL-* (copies of GB-* and SC-M* rows with the Session 2 changes; the new rows named in Session 2)
  Events, Clashes      GLE*, GLC* (copies of the SCC* rows of sc-orientation; Ramsour's Mill and Charlotte are new here, D-129 stays on Session 7's list)
  Control places       GLP* (copies of CBP* rows) and Control GLF01-16
  Hypotheses           GRH27-37
It does NOT touch greene-operational-brief or sc-orientation: removing the brief waits for Morgan's yes (pipeline/greene_leadup_s3_remove_brief_*.py).

Every text it writes says "Draft" in `how written` / review_status: Morgan has not read it on the page (D-09).
No position is `stated` or `high` unless the Session 2 row (with its cited source and page) says so (SR-21).
"""
import csv, os, re, sys, copy

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import data_io

B = 'Revolutionary War'
ROWS = os.path.join(HERE, 'greene_leadup_s3_rows')
PB = 'greene-lead-up-1780'; CAMP = 'ARW-GL'; BRIEF = 'greene-operational-brief'
WHEN = 'Session 3 (Sonnet), 12 Dec 2026'
DRAFT = 'Draft, %s: Morgan has not read it on the page.' % WHEN


def rd(name):
    with open(os.path.join(ROWS, name), encoding='utf-8', newline='') as f: return list(csv.DictReader(f))


def T(sheet): return data_io.table(B, sheet)


def get(sheet, key): return T(sheet).get(key)


def add(sheet, row):
    t = T(sheet)
    if t.key and t.has(tuple(row[c] for c in t.key)): raise SystemExit('%s: %s is taken' % (sheet, row[t.key[0]]))
    t.add(row)


def seen(sheet, key):
    t = T(sheet)
    try: return t.has(key)
    except KeyError: return False


if seen('Playbacks', PB): print('already loaded'); sys.exit(0)

# ---- a new column or two this page needs (already in the schema since Session 1; the CSV files get the columns now)
T('Positions').add_column('label', after='callout')
T('Tracks').add_column('trail_keep_until'); T('Tracks').add_column('frame')

S2P = {r['pos_id']: r for r in rd('s2-positions.csv')}
S2C = rd('s2-clashes.csv'); S2F = rd('s2-control.csv'); S2L = rd('s2-view-lines.csv'); S2H = rd('s2-hypotheses.csv')

# ============================================================== Campaign and playback
add('Campaigns', {'campaign_id': CAMP, 'war_id': 'ARW', 'name': 'Why Greene is sent south: the war to 31 December 1780 (HIST 340 Greene lead-up)',
                  'start_date': '1780-01-01', 'end_date': '1780-12-31',
                  'notes': 'The lead-up page of the HIST 340 Greene chapter (claude/hist-340-greene-lead-up-prompt.md): four views, 1780. It replaces the operational brief (campaign ARW-GR0) in the chapter. Loaded in %s.' % WHEN})
brief = get('Playbacks', BRIEF)
add('Playbacks', {'playback_id': PB, 'battle_file_id': 'greene-lead-up-1780', 'campaign_id': CAMP,
                  'title': 'Greene takes command, 1780', 'subtitle': 'The war in 1780, why Greene was sent south, how he took command and what he planned (preview)',
                  'time_unit': 'day', 'time_zero': '1780-01-01', 'time_start': '1780-01-01', 'time_end': '1780-12-31', 'calendar_first': '1780-01-01', 'days_numbered': 'no',
                  'origin_lat': brief['origin_lat'], 'origin_lon': brief['origin_lon'], 'west': brief['west'], 'south': brief['south'], 'east': brief['east'], 'north': brief['north'],
                  'opening_label': 'The situation, fall 1780',
                  'opening_text': 'Press Next to step through four views: the situation in the fall of 1780, why Greene was sent south, his journey, and how his plan took shape.'})

# ============================================================== Units and tracks
def unit(uid, src, **over):
    row = dict(get('Units', src)); row.update(over); row['unit_id'] = uid; row['notes'] = (row.get('notes') or '')
    row['notes'] = (row['notes'] + ' ' if row['notes'] else '') + 'Copy of %s for the lead-up page (%s).' % (src, WHEN); add('Units', row)


unit('GL-GR', 'GB-GR', unit_name='Greene (and, from 3 Dec 1780, the main army at Charlotte)', map_label='Greene')
unit('GL-WA', 'GB-WA'); unit('GL-CL', 'GB-CL'); unit('GL-FR', 'GB-FR'); unit('GL-AR', 'GB-AR'); unit('GL-SA', 'GB-SA'); unit('GL-CW', 'GB-CW'); unit('GL-LE', 'GB-LE'); unit('GL-MA', 'GB-MA')
unit('GL-FR-S', 'GB-AR', unit_name="Ternay's French squadron at Newport", map_label='French ships', side_id=get('Units', 'GB-FR')['side_id'], nation='France', source_ids='S148; S244')
unit('GL-MO', 'GB-SA', unit_name="Morgan's detachment", map_label='Morgan', echelon='Detachment', source_ids='S244; S100; S92')

# ============================================================== Positions
P = T('Positions'); PH = P.head
CLEAR = ['reviewer_notes', 'your_review_v1', 'changed in v2', 'changed in v3', 'changed in v4', 'changed in v5', 'changed in v6', 'changed in v7', 'changed in v8',
         'check: Reardon and Vossler (S55)', 'check: Elliott (S59), S22 and JAR (S60, S61)', 'cross_checked_by', 'battle_id', 'place_ids', 'callout', 'map_id', 'map_xy', 'moves_along_line', 'arrive_at_pace']
REVIEW = 'Draft. Copied or written in %s from the Session 2 rows (claude/greene-lead-up-session2-positions.csv); Morgan has not read it on the page' % WHEN
UNIT_OF = {'GL-GR': 'GL-GR', 'GL-WA': 'GL-WA', 'GL-CL': 'GL-CL', 'GL-FR': 'GL-FR', 'GL-FR-S': 'GL-FR-S', 'GL-AR': 'GL-AR', 'GL-SA': 'GL-SA', 'GL-CW': 'GL-CW',
           'GL-LE': 'GL-LE', 'GL-MO': 'GL-MO', 'GL-MA': 'GL-MA'}
# where a Session 2 row has no coordinates, or its place was settled afterwards, from the sources named here (never from memory)
HALEY = ("Historical Marker Database, marker 31511 (Pee Dee Meeting, K-58): 34 54.132 N, 79 48.047 W, \"near the Hailey's Ferry crossing of the Pee Dee\"; read 12 Dec 2026. "
         "Not a source id of the data: a gazetteer point for the ferry itself was not found", '34.9022', '-79.8008')
HICKS = ("GNIS stream point for Hicks Creek, Marlboro County, S.C. (34.7198786, -79.8792302), read 12 Dec 2026. Stevens to Jefferson, 30 Dec 1780 (Founders Online, Jefferson 01-04-02-0317) "
         "puts the camp on the east side of the Pee Dee about two miles above the Cheraws", '34.71988', '-79.87923')


def prow(pid, src, over, unit_id, camp=CAMP):
    s = dict(zip(PH, T('Positions').rows[T('Positions').index(src)])) if src else {c: '' for c in PH}
    row = {c: s.get(c, '') for c in PH}
    for c in CLEAR: row[c] = ''
    row.update(over); row['pos_id'] = pid; row['campaign_id'] = camp; row['unit_id'] = unit_id
    return row


def from_s2(pid, src, unit_id, extra=None, label=None):
    r = S2P[pid]; o = {}
    def has(k): return r.get(k) and r[k] not in ('as source', 'see source rows')
    if has('start_earliest'): o.update(start_earliest=r['start_earliest'], start_latest=r['start_earliest'])
    if has('end_latest'): o.update(end_earliest=r['end_latest'], end_latest=r['end_latest'])
    for a, b in (('activity / label', 'activity'), ('place_description', 'place_description'), ('lat', 'lat'), ('lon', 'lon'), ('coord_precision_m', 'coord_precision_m'),
                 ('position_method', 'position_method'), ('overall_confidence', 'overall_confidence'), ('source_ids', 'source_ids'), ('source_pages', 'source_pages'),
                 ('intent', 'intent'), ('intent_basis', 'intent_basis')):
        if has(a): o[b] = r[a]
    if has('activity / label') and label is not False: o['label'] = r['activity / label']
    if has('notes'): o['notes'] = r['notes']
    o['review_status'] = REVIEW
    o.update(extra or {})
    return prow(pid, src, o, unit_id)


NEWBASIS = {'time_basis': 'Dates as the sources cited give them', 'geometry': 'point'}
rows = []   # (pos row)
# View 1 only: Greene at West Point as a picture of the fall (D-164): held to 31 Oct, so that he shows beside Cornwallis (Winnsboro from 29 Oct)
g00 = from_s2('GL-GR-01', 'GB-GR-01', 'GL-GR', {'pos_id': 'GL-GR-00', 'end_earliest': '1780-10-31', 'end_latest': '1780-10-31',
                                                'time_basis': 'A picture of the fall (D-164): Greene was at West Point to 21 Oct and Cornwallis was at Winnsboro from 29 Oct; the two were never both true on one day',
                                                'notes': 'View 1 only, as a picture of the season, not a day. The real row is GL-GR-01 (8 to 21 Oct). Greene left West Point on the morning of 21 Oct (S244 pp. 413-414).'})
g00['pos_id'] = 'GL-GR-00'; g00['label'] = ''; rows.append(g00)
g01 = from_s2('GL-GR-01', 'GB-GR-01', 'GL-GR'); g01['label'] = ''; rows.append(g01)
for n in range(2, 11):
    pid = 'GL-GR-%02d' % n; r = from_s2(pid, 'GB-GR-%02d' % n, 'GL-GR'); r['label'] = ''; rows.append(r)
rows.append(from_s2('GL-GR-11', None, 'GL-GR', dict(NEWBASIS, coord_source='S121', coordinate_basis='As GB-GR-10 (Charlotte): Wikipedia coordinate (S121)', coordinate_confidence='medium', lat='35.22694', lon='-80.84333')))
for pid, src, uid in (('GL-WA-01', 'GB-WA-01', 'GL-WA'), ('GL-CL-01', 'GB-CL-01', 'GL-CL'), ('GL-FR-01', 'GB-FR-01', 'GL-FR'), ('GL-AR-01', 'GB-AR-01', 'GL-AR'), ('GL-LE-01', 'GB-LE-01', 'GL-LE'),
                      ('GL-LE-02', 'GB-LE-02', 'GL-LE'), ('GL-MA-02', 'GB-MA-02', 'GL-MA'), ('GL-SA-01', 'GB-SA-01', 'GL-SA'), ('GL-SA-02', 'GB-SA-01B', 'GL-SA'),
                      ('GL-SA-03', 'GB-SA-02', 'GL-SA'), ('GL-CW-01', 'SC-M5b-CR-01', 'GL-CW'), ('GL-CW-02', 'SC-M5b-CR-02', 'GL-CW'),
                      ('GL-MO-01', 'SC-M8-US-01', 'GL-MO'), ('GL-MO-02', 'SC-M8-US-02', 'GL-MO'), ('GL-MO-03', 'SC-M8-US-03', 'GL-MO')):
    r = from_s2(pid, src, uid, label=(None if pid not in ('GL-WA-01', 'GL-CL-01', 'GL-FR-01', 'GL-AR-01', 'GL-CW-06', 'GL-CW-01', 'GL-CW-02', 'GL-MO-01', 'GL-MO-02', 'GL-MO-03', 'GL-MA-02', 'GL-LE-01', 'GL-LE-02') else False))
    rows.append(r)
# the ships are a unit of their own (a fleet mark); ID GL-FR-S1 has no source row
rows.append(from_s2('GL-FR-S1', 'GB-AR-01', 'GL-FR-S', dict(coord_source='derived', coordinate_basis='Schematic: Newport harbour (the French squadron lay at Newport, S148 p. 72)', coordinate_confidence='low'), label=False))
# Gates's three rows from SC-M5-US-01..03 (Deep River, Rugeley's Mill, Camden)
for k, s in zip('ABC', ('SC-M5-US-01', 'SC-M5-US-02', 'SC-M5-US-03')):
    r = prow('GL-SA-00' + k, s, {'review_status': REVIEW, 'notes': 'Copy of %s of sc-orientation: Gates\'s approach and defeat, shown in View 2.' % s}, 'GL-SA'); rows.append(r)
# Cornwallis's rows that are new (GL-CW-03 to -05)
rows.append(from_s2('GL-CW-03', None, 'GL-CW', dict(NEWBASIS, coord_source='S121', coordinate_basis='As SC-M5b-CR-01 (Camden)', coordinate_confidence='medium', lat='34.23422', lon='-80.60403')))
rows.append(from_s2('GL-CW-04', None, 'GL-CW', dict(NEWBASIS, coord_source='S121', coordinate_basis='As GB-CW rows at Charlotte (Wikipedia, S121)', coordinate_confidence='medium')))
# GL-CW-05 and GL-CW-06 of Session 2 are one row here: a step that lasts no time (the arrival on 29 Oct) cannot carry a route, so GL-CW-05 is the Winnsboro row,
# 29 Oct to 31 Dec, and the move into it (14 to 29 Oct) is the route RT-GL-CW-02 from Charlotte. GL-CW-06 is not used.
w = from_s2('GL-CW-06', 'GB-CW-01', 'GL-CW', label=False); w['pos_id'] = 'GL-CW-05'; w['label'] = ''
w['notes'] = ('The move into this row is the numbered line 5 of View 2 (the route from GL-CW-04, 14 to 29 Oct, inferred, low). Winnsboro from 29 Oct: GRH27. '
              + (S2P['GL-CW-05']['notes'] or '')).strip()
w['time_basis'] = 'He left Charlotte on 14 Oct (S148 p. 73) and reached Winnsboro on 29 Oct (S244 pp. 410-411); he stayed there to the end of the year'
rows.append(w)
# Leslie and Marion
rows.append(from_s2('GL-LE-03', None, 'GL-LE', dict(NEWBASIS, coord_source='S121', coordinate_basis="As SCC16 (Charleston): the infobox coordinate (S121)", coordinate_confidence='low')))
rows.append(from_s2('GL-LE-04', None, 'GL-LE', dict(NEWBASIS, coord_source='S121', coordinate_basis="Wikipedia's coordinate for Moncks Corner, S.C. (S121)", coordinate_confidence='low',
                                              notes="Greene, 28 Dec, PS (S137): Leslie 'on the 24th was at Monk's corner on his way to Nelson's ferry'. His army marched on from there.")))
rows.append(from_s2('GL-MA-03', None, 'GL-MA', dict(NEWBASIS, coord_source='derived', coordinate_basis="As SCP18 (Kingstree) of sc-orientation, which stands on the Black River; Marion's camp is not named (S244 p. 605)", coordinate_confidence='low')))
# Greene's march to the Pee Dee: the arrival at Haley's Ferry and the camp on Hicks's Creek
rows.append(from_s2('GL-SA-04', None, 'GL-GR', dict(NEWBASIS, coord_source='marker', coordinate_basis=HALEY[0], coordinate_confidence='low', lat=HALEY[1], lon=HALEY[2], label=''), label=False))
rows.append(from_s2('GL-SA-05', None, 'GL-GR', dict(NEWBASIS, coord_source='derived', coordinate_basis=HICKS[0], coordinate_confidence='low', lat=HICKS[1], lon=HICKS[2], coord_precision_m='3000', label=''), label=False))
# the plans (BP-50): they are arrows, never moves
rows.append(from_s2('GL-MO-P1', 'GB-SA-P2', 'GL-MO', dict(start_earliest='1780-12-16', start_latest='1780-12-16', end_earliest='1780-12-16', end_latest='1780-12-16', show_from='1780-12-16', show_to='1780-12-21',
                                                          label='', activity='Morgan', coord_source='derived'), label=False))
rows.append(from_s2('GL-SA-P1', 'GB-SA-P1', 'GL-GR', dict(start_earliest='1780-12-16', start_latest='1780-12-16', end_earliest='1780-12-16', end_latest='1780-12-16', show_from='1780-12-16', show_to='1780-12-24',
                                                          label='', activity='Greene', lat=HALEY[1], lon=HALEY[2], coord_precision_m='10000', coord_source='marker', coordinate_basis=HALEY[0] + '. The plan named Haley\'s Ferry: Greene to Morgan, 16 Dec'), label=False))

for r in rows:
    if r['pos_id'] == 'GL-SA-03': r['label'] = 'Southern Army (Gates)'
    pid = r['pos_id']; t = T('Positions')
    if t.has(pid): raise SystemExit('Positions: %s is taken' % pid)
    t.rows.append([data_io.cell_text(r.get(c)) for c in t.head])
POSROWS = {r['pos_id'] for r in rows}

# ============================================================== Tracks
def track(tid, uid, rowids, label, ech, **more):
    row = {'playback_id': PB, 'track_id': tid, 'unit_id': uid, 'rows': '; '.join(rowids), 'label': label, 'echelon': ech}
    row.update(more); add('Tracks', row)


G = ['GL-GR-%02d' % n for n in range(1, 12)] + ['GL-SA-04', 'GL-SA-05', 'GL-SA-P1']
track('GL-GR0', 'GL-GR', ['GL-GR-00'], 'Greene', 'headquarters', frame='empty')
track('GL-GR', 'GL-GR', G, 'Greene', 'headquarters', frame='empty', trail_keep_until='1780-12-31')
track('GL-WA', 'GL-WA', ['GL-WA-01'], 'Washington', 'army'); track('GL-CL', 'GL-CL', ['GL-CL-01'], 'Clinton', 'army')
track('GL-FR', 'GL-FR', ['GL-FR-01'], 'French', 'army'); track('GL-FR-S', 'GL-FR-S', ['GL-FR-S1'], 'French ships', 'squadron'); track('GL-AR', 'GL-AR', ['GL-AR-01'], 'British ships', 'squadron')
track('GL-SA', 'GL-SA', ['GL-SA-00A', 'GL-SA-00B', 'GL-SA-00C', 'GL-SA-01', 'GL-SA-02', 'GL-SA-03'], 'Southern Army', 'army')
track('GL-CW', 'GL-CW', ['GL-CW-01', 'GL-CW-02', 'GL-CW-03', 'GL-CW-04', 'GL-CW-05'], 'Cornwallis', 'army', trail_keep_until='1780-12-02')
track('GL-LE', 'GL-LE', ['GL-LE-01', 'GL-LE-02', 'GL-LE-03', 'GL-LE-04'], 'Leslie', 'detachment')
track('GL-MO', 'GL-MO', ['GL-MO-01', 'GL-MO-02', 'GL-MO-03', 'GL-MO-P1'], 'Morgan', 'detachment')
track('GL-MA', 'GL-MA', ['GL-MA-02', 'GL-MA-03'], 'Marion', 'detachment')

# ============================================================== Routes
RT = T('Routes'); RH = RT.head
def route(rid, src, frm, to, **over):
    s = dict(zip(RH, RT.rows[RT.index(src)])) if src else {c: '' for c in RH}
    s.update(over); s.update(route_id=rid, campaign_id=CAMP, from_pos_id=frm, to_pos_id=to, playback='yes'); RT.rows.append([data_io.cell_text(s.get(c)) for c in RH])


for n in range(1, 8):
    s = dict(zip(RH, RT.rows[RT.index('RT-GB-GR-%02d' % n)]))
    route('RT-GL-GR-%02d' % n, 'RT-GB-GR-%02d' % n, s['from_pos_id'].replace('GB-GR', 'GL-GR'), s['to_pos_id'].replace('GB-GR', 'GL-GR'), unit_id='GL-GR', notes=(s['notes'] or '') + ' Copy of ' + s['route_id'] + '.')
route('RT-GL-CW-01', None, 'GL-CW-03', 'GL-CW-04', unit_id='GL-CW', kind='march', along_recon='SC75-ROAD-CHARLOTTE-CAMDEN', confidence='low',
      notes='Camden to Charlotte, 7 to 26 Sep: along the Charlotte-Camden road of the sc-1775 reconstruction. Route inferred, low.', source_ids='S244; S148')
route('RT-GL-CW-02', None, 'GL-CW-04', 'GL-CW-05', unit_id='GL-CW', kind='march', confidence='low', **{'waypoints (lat, lon; ...)': '35.22694, -80.84333; 34.37694, -81.08806'},
      notes='Charlotte to Winnsboro, 14 to 29 Oct: a straight line between the two places; no road is traced. Route inferred, low. Greene, 19 Nov (S244 p. 486): "the Enemy\'s first retreat of eleven miles from Charlotte".', source_ids='S244; S148; S144')
lv = dict(zip(RH, RT.rows[RT.index('RT-GB-LE-01')]))
route('RT-GL-LE-01', 'RT-GB-LE-01', 'GL-LE-01', 'GL-LE-02', unit_id='GL-LE', notes=(lv['notes'] or '') + ' Copy of RT-GB-LE-01, from Portsmouth.')

# ============================================================== Events and clashes
CL = T('Clashes'); EV = T('Events')
CMAP = {}   # Session 2 copy-of id (SCC16...) -> new clash id
for r in S2C:
    new = r['proposed_id']
    if r['copy of'] != 'new': CMAP[r['copy of']] = new
CMAP['GLC-RM'] = 'GLC-RM'; CMAP['GLC-CH'] = 'GLC-CH'
SKIP = {'GLC-LC'}   # Long Canes: not on the map (D-168)
GONE = []
for r in S2C:
    new = r['proposed_id']
    if new in SKIP: GONE.append(new); continue
    eid = 'GLE' + new[3:]
    if r['copy of'] != 'new':
        c = dict(zip(CL.head, CL.rows[CL.index(r['copy of'])])); e = dict(zip(EV.head, EV.rows[EV.index(c['event_id'])]))
        e.update(event_id=eid, campaign_id=CAMP, battle_id='', pos_ids='', notes=('As %s of sc-orientation. ' % c['event_id'] + (e.get('notes') or '')).strip())
        c.update(clash_id=new, playback_id=PB, event_id=eid, review_status='Draft: a copy of %s of sc-orientation (%s)' % (r['copy of'], WHEN))
        if new == 'GLC-38':
            e.update(time_earliest='1780-12-28', time_latest='1780-12-28', source_ids=r['source_ids'], notes=e['notes'] + ' Dated 28 Dec on this page (D-170, Morgan 12 Dec 2026): Coakley and Conn (S148 p. 125), Gordon (S254 pp. 127-128). SCC38 itself keeps 30 Dec (GRH12) until Session 7.')
            c.update(source_ids=r['source_ids'], notes=(c.get('notes') or '') + ' On this page dated 28 Dec (D-170).')
    else:
        m = re.match(r'([-0-9.]+), ([-0-9.]+) at (\d+) m \((.*)\)', r['coords']); lat, lon, prec, basis = m.groups()
        date = r['date']; pages = r['source_ids']; r = dict(r, source_ids='; '.join(re.sub(r' pp?\..*$', '', x.strip()) for x in r['source_ids'].split(';')), notes=(r['notes'] + ' Sources with pages: ' + pages + '.').strip())
        name = r['name']
        e = {c: '' for c in EV.head}; e.update(event_id=eid, campaign_id=CAMP, time_earliest=date, time_latest=date, name=name.split(' (')[0],
                                              summary={'GLC-RM': "Patriot militia beat a Loyalist muster at Ramsour's Mill, N.C.", 'GLC-CH': 'Davie\'s militia skirmish with Cornwallis\'s advance as the British enter Charlotte.'}[new],
                                              source_ids=r['source_ids'], timeline='name', notes=r['notes'])
        c = {k: '' for k in CL.head}
        c.update(clash_id=new, playback_id=PB, event_id=eid, kind='fight', won_by=r['won_by'], result_method='stated',
                 result={'GLC-RM': "Loyalist force dispersed", 'GLC-CH': 'The British entered the town after a skirmish'}[new], place=name.split(' (')[0], lat=lat, lon=lon, coord_source='derived',
                 coord_precision_m=prec, coordinate_basis='Marker or gazetteer point: ' + basis, coordinate_confidence='medium', overall_confidence='medium', source_ids=r['source_ids'],
                 notes=r['notes'], review_status='Draft: new on this page (%s); sc-orientation unchanged' % WHEN)
    EV.rows.append([data_io.cell_text(e.get(k)) for k in EV.head]); CL.rows.append([data_io.cell_text(c.get(k)) for k in CL.head])

# ============================================================== Control places and control
CP = T('Control places'); CO = T('Control')
PMAP = {}
for r in S2F:
    src = r['cplace']
    if src.startswith('new:'):
        pid = 'GLP31'
        row = {k: '' for k in CP.head}
        row.update(cplace_id=pid, playback_id=PB, name="Nelson's Ferry", kind='post', lat='33.43072', lon='-80.3262', coord_source='derived', coord_precision_m='1500',
                  coordinate_basis="GNIS: Nelsons Ferry (historical), a crossing, Orangeburg County, S.C. (USGS Eutawville quadrangle; 33.43072, -80.32620), read 12 Dec 2026 on TopoQuest. The 1780 ferry stood on the Santee",
                  coordinate_confidence='medium', source_ids='S122; S244', notes='New on this page (%s). A guard of 80 Hessians held it (Marion, 22 Dec: S244 p. 605).' % WHEN)
    else:
        pid = 'GLP' + src[3:]
        row = dict(zip(CP.head, CP.rows[CP.index(src)])); row.update(cplace_id=pid, playback_id=PB)
    PMAP[src] = pid; CP.rows.append([data_io.cell_text(row.get(k)) for k in CP.head])
    CO.rows.append([data_io.cell_text({'control_id': r['proposed_id'], 'cplace_id': pid, 'from': r['since'], 'held_by': r['held_by'], 'basis': r['basis'], 'event_id': '',
                                       'method': r['method'], 'confidence': r['confidence'], 'source_ids': r['source_ids'], 'notes': (r['source_pages'] + ' ' + r['notes']).strip(),
                                       'review_status': 'Draft: Session 2 row (%s)' % WHEN}.get(k)) for k in CO.head])


# ============================================================== Events that tie each force to the map (the connection rule, 27 Nov 2026)
# Every track must be tied to an event (Events.pos_ids) that has a clash, or a change of hands, at the waypoint. Where a clash exists the event gets
# pos_ids; elsewhere an event is added and a Control row carries it (event_id), as the brief did.
def ev_set(eid, pos):
    i = EV.index(eid); row = EV.rows[i]; row[EV.head.index('pos_ids')] = pos
ev_set('GLE03', 'GL-SA-00C; GL-CW-02')          # Camden, 16 Aug: the Southern Army's last stand and Cornwallis's army
ev_set('GLE-37', 'GL-MA-02')                    # Halfway Swamp, 12-13 Dec: Marion

def ev_new(eid, start, end, name, summary, pos, src, pages, tl='dot'):
    e = {k: '' for k in EV.head}
    e.update(event_id=eid, campaign_id=CAMP, time_earliest=start, time_latest=end, name=name, summary=summary, pos_ids=pos, source_ids=src, timeline=tl,
             notes=('Sources with pages: %s. Draft, Session 3 (Sonnet), 12 Dec 2026, from the rows and their cited sources; Morgan has not read it. New so that the force is tied to an event on the map (connection rule).' % pages))
    EV.rows.append([data_io.cell_text(e.get(k)) for k in EV.head])

def ctl_event(cid, eid):
    i = CO.index(cid); row = CO.rows[i]; row[CO.head.index('event_id')] = eid
    k = CO.head.index('notes'); row[k] = (row[k] + ' Tied to ' + eid + ' on this page (connection rule); the row itself is unchanged.').strip()

def place_copy(src, pid, **over):
    row = dict(zip(CP.head, CP.rows[CP.index(src)])); row.update(cplace_id=pid, playback_id=PB); row.update(over)
    CP.rows.append([data_io.cell_text(row.get(k)) for k in CP.head])

def ctl_new(cid, pid, **over):
    row = {k: '' for k in CO.head}; row.update(control_id=cid, cplace_id=pid, review_status='Draft: Session 3 (Sonnet), 12 Dec 2026; Morgan has not read it'); row.update(over)
    CO.rows.append([data_io.cell_text(row.get(k)) for k in CO.head])

# West Point: Greene's post, 8 to 21 Oct (GL-GR-00, GL-GR-01)
row = {k: '' for k in CP.head}
row.update(cplace_id='GLP32', playback_id=PB, name='West Point', kind='post', lat='41.395', lon='-73.955', coord_source='derived', coord_precision_m='2000',
           coordinate_basis='The same point as the page\'s own rows GL-GR-00 and GL-GR-01 (West Point, N.Y.; Session 2, 12 Dec 2026)', coordinate_confidence='medium', source_ids='S244',
           notes='New on this page (%s): not drawn; it carries the event that ties Greene\'s two West Point rows to the map.' % WHEN)
CP.rows.append([data_io.cell_text(row.get(k)) for k in CP.head])
ctl_new('GLF17', 'GLP32', **{'from': '1780-10-08', 'held_by': 'US', 'basis': "Greene's post: he arrived on the evening of 8 Oct and left on 21 Oct", 'event_id': 'GLE-WP',
        'method': 'inferred', 'confidence': 'medium', 'source_ids': 'S244', 'notes': 'S244 pp. 373, 388, 412-414. West Point held by the Americans in Oct 1780 is read from Greene\'s command there; no source page is cited that states it in so many words.'})
ev_new('GLE-WP', '1780-10-08', '1780-10-21', 'Greene at West Point',
       "Greene, in command at West Point, learns on 14 Oct that Washington means him to command in the South. He leaves on the morning of 21 Oct.", 'GL-GR-00; GL-GR-01', 'S244', 'S244 pp. 373, 388, 412-414')

# Preakness and Portsmouth: copies of the brief's places and control rows
place_copy('GBP01', 'GLP33'); place_copy('GBP02', 'GLP34')
for src, new, pid, eid in (('GBP01-1', 'GLF18', 'GLP33', 'GLE-PK'), ('GBP02-1', 'GLF19', 'GLP34', 'GLE-LE')):
    row = dict(zip(CO.head, CO.rows[CO.index(src)])); row.update(control_id=new, cplace_id=pid, event_id=eid, review_status='Draft: a copy of %s of the earlier Greene brief page (Session 3 (Sonnet), 12 Dec 2026)' % src)
    CO.rows.append([data_io.cell_text(row.get(k)) for k in CO.head])
ev_new('GLE-PK', '1780-10-22', '1780-10-22', "Washington's orders at Preakness",
       "At his headquarters at Preakness, Washington gives Greene his orders for the southern command.", 'GL-GR-02; GL-WA-01', 'S244', 'S244 pp. 421-424')
ev_new('GLE-LE', '1780-10-31', '1780-11-16', 'Leslie in the Chesapeake',
       "Leslie's 2,500 land at Portsmouth, Virginia, on 31 Oct and stay in the bay until they sail for Charleston.", 'GL-LE-01', 'S244; S148', 'S244 pp. 448, 486, 490; S148 p. 73')

# Rows already on this page that gain an event: New York, Newport, Charlotte
ev_new('GLE-NY', '1780-10-08', '1780-12-31', 'Clinton holds New York', "Clinton's army holds New York.", 'GL-CL-01', 'S148; S244', 'S148 pp. 77, 101; S244 p. 470')
ctl_event('GLF03', 'GLE-NY')
ev_new('GLE-NP', '1780-10-08', '1780-12-31', 'The French at Newport, blockaded',
       "Rochambeau's army and Ternay's squadron lie at Newport, blockaded by Arbuthnot's fleet.", 'GL-FR-01; GL-FR-S1; GL-AR-01', 'S148; S244', 'S148 pp. 72, 121; S244 p. 470')
ctl_event('GLF02', 'GLE-NP')
ev_new('GLE-GC', '1780-12-02', '1780-12-20', 'Greene at Charlotte',
       "Greene reaches the Southern Army at Charlotte on 2 Dec and takes command on 3 Dec. On 16 Dec his orders send Morgan west of the Catawba; the marches begin on 20 Dec.",
       'GL-GR-10; GL-GR-11; GL-SA-03; GL-MO-01', 'S244; S148; S137', 'S244 pp. 542-544, 589-590; S148 pp. 73-74, 125', tl='name')
ctl_event('GLF16', 'GLE-GC')

# ============================================================== Hypotheses
HY = T('Hypotheses')
for r in S2H:
    row = {k: '' for k in HY.head}
    row.update(hypothesis_id=r['hypothesis_id'], question=r['question'], reading_a=r['reading_a'], reading_b=r['reading_b'], evidence_for=r['evidence_for (a)'], evidence_against=r['evidence_against (a)'],
               adopted_reading=r['adopted_reading (proposed)'], adopted_because=r['adopted_because'], confidence=r['confidence'], status='Proposed in Session 2 (Opus, 12 Dec 2026); Morgan has read the research note',
               rows=r['rows'], source_ids=r['source_ids'], next_step=r['next_step'])
    HY.rows.append([data_io.cell_text(row.get(k)) for k in HY.head])

# ============================================================== The page's own state: written by part 2 (settings, summaries, view lines)
# ---- settings, summaries and view lines

import json

PS = T('Playback settings')
def setting(k, v):
    PS.rows.append([data_io.cell_text(x) for x in (PB, k, v if isinstance(v, str) else json.dumps(v) if isinstance(v, (list, dict)) else v)] + [''] * (len(PS.head) - 3))


def copy_setting(k, new=None, frm=BRIEF):
    for r in PS.rows:
        if r[0] == frm and r[1] == k: setting(new or k, r[2]); return
    raise SystemExit('no setting %s on %s' % (k, frm))


setting('based_on', ["orientation", "us-maps"])
setting('page_title', 'Greene takes command, 1780')
setting('clock_title', 'Greene takes command 1780')
for k in ('bases.1.id', 'bases.1.label', 'bases.1.short', 'bases.1.recon', 'bases.1.region', 'bases.1.region_lines', 'bases.1.region_zooms',
          'bases.2.id', 'bases.2.label', 'bases.2.recon', 'bases.2.terrain', 'bases.2.hidden', 'bases.2.note', 'bases.3.use', 'bases.3.id'): copy_setting(k)
for r in [r for r in PS.rows if r[0] == 'sc-orientation' and r[1].startswith('bases.1.')]: setting(r[1].replace('bases.1.', 'bases.4.'), r[2])
setting('bases.4.hidden', 'True')   # SR-15: one main map on the menu (the regional map); the sc-orientation map stays a hidden base, as thr does on the brief
copy_setting('orientation.flags.sides'); copy_setting('regional_labels_skip'); copy_setting('other_maps')
copy_setting('sides.CR.short'); copy_setting('sides.CR.name')
setting('symbols.ship_scale', 1.45); setting('trails.keep_allowed', 'True')
about = json.loads([r[2] for r in PS.rows if r[0] == BRIEF and r[1] == 'about'][0])
about[2] = ('The forces, the journey and the plans on this page are drafts placed in %s; Morgan has not read their texts. A dashed arrow with the word plan or hope is something a commander '
            'meant or hoped for, from the letter its box names: it did not happen as drawn. View 1 is a picture of the season, not of one day: Greene at West Point to 21 Oct, '
            'Cornwallis at Winnsboro from 29 Oct.' % '12 Dec 2026')
setting('about', about)

# ---- the views: stretch of time, map, camera, what each shows
def places_of(n, flags=False):
    out = []
    for r in S2F:
        v = r['view(s)']; nums = re.findall(r'\d', v.split('(')[0])
        if str(n) in nums and (not flags or '(square' not in v): out.append(PMAP[r['cplace']])
    return out


V = {
    1: dict(base='thr', fit=[-84.0, 31.5, -70.0, 42.3], clock='Fall 1780', clock_note='A picture of the fall: Greene at West Point to 21 Oct, Cornwallis at Winnsboro from 29 Oct',
            tracks=['GL-GR0', 'GL-WA', 'GL-CL', 'GL-FR', 'GL-FR-S', 'GL-AR', 'GL-SA', 'GL-CW', 'GL-LE'], clashes=['GLC01', 'GLC03', 'GLC04'], places=places_of(1), flags=places_of(1, True)),
    2: dict(base='rgn', fit=[-82.4, 32.4, -78.6, 36.4], clock='1780', clock_note='January to 2 December', tracks=['GL-SA', 'GL-CW'], places=places_of(2), flags=places_of(2, True)),
    3: dict(base='thr', fit=[-83.0, 34.5, -72.8, 41.9], tracks=['GL-GR'], progress='True', places=[]),
    4: dict(base='r75t', fit=[-82.2, 32.4, -79.2, 35.7], tracks=['GL-GR', 'GL-MO', 'GL-LE', 'GL-MA', 'GL-CW'], places=places_of(4), flags=places_of(4, True), progress='True'),
}
for n, d in V.items():
    for k, v in d.items(): setting('stepper.%d.%s' % (n, k), v)

# ---- Summaries: the four views, with their pane texts (drafts; every quotation is Greene's own words, checked in Session 2)
SUM = T('Summaries')
VIEWS = [
    ('1780-10-31', '1780-10-31', 'The Situation, Fall 1780',
     "This is a picture of the fall of 1780, not of one day: Greene was at West Point until 21 Oct, and Cornwallis reached Winnsboro on 29 Oct. "
     "In the North Clinton holds New York, Washington's army watches him, and Rochambeau's French army has been at Newport since July with its squadron blockaded. "
     "In the South the Americans have lost Lincoln's army at Charleston and Gates's at Camden; Britain holds the ports and the inland posts, and Marion and Sumter keep the fight alive between them. "
     "Flags show who held each town and since when; squares and circles are the posts. Leslie's 2,500 are at Portsmouth, Virginia, on a landing Greene heard of on 31 Oct (low confidence).",
     'S148; S87; S244; S247', 'S148 pp. 70-74, 77, 120-124; S87 pp. 94-96; S244 pp. 373, 385-386, 410-411, 448, 469-470, 486, 543; S247'),
    ('1780-01-01', '1780-12-02', 'Why Greene is sent south',
     "By 2 Dec 1780 the war in the South had gone badly for the Americans. Charleston fell on 12 May, Buford's Virginians were cut down at the Waxhaws on 29 May, and Gates was routed at Camden on 16 Aug. "
     "Frontier militia destroyed Ferguson at Kings Mountain on 7 Oct. On 5 Oct Congress ordered an inquiry into Gates and left the choice of his successor to Washington, who named Greene on 14 Oct. "
     "While Greene rode south Cornwallis fell back from Charlotte to Winnsboro (14 to 29 Oct); his route between them is inferred, a straight line. "
     "The fifteen clashes grouped as raids and skirmishes are named in the list below with their dates and sources. Cornwallis is drawn from Camden in August, as on the South Carolina page; Charleston stands for the siege in which he served under Clinton.",
     'S148; S244; S131; S116; S118; S144', 'S148 pp. 70-74, 120-125; S244 pp. 385-387, 408, 410-411; S131 pp. 454-504; S144 p. 21; S116; S118'),
    ('1780-10-08', '1780-12-02', "Greene's journey south",
     "Greene left West Point on 21 Oct, took Washington's orders at Preakness on 22 Oct, and found a Congress, a Maryland and a Virginia that could give him little money, clothing or transport. "
     "Head of Elk (5 Nov) and Mount Vernon (12 to 13 Nov) are plain dated dots on the route. He met the army at Charlotte on 2 Dec and took command on 3 Dec. "
     "Roads are those traced from Sayer and Bennett (1776) and Mouzon (1775); the stops are the places where his letters are dated.",
     'S244; S148; S92', 'S244 pp. 385-386, 413-414, 421-426, 436, 447-448, 462, 473, 479, 485-487, 496-497, 506-507, 512-513, 530, 542-543; S148 pp. 124-125; S92 p. 749'),
    ('1780-12-02', '1780-12-31', 'How Greene\'s plan took shape, Oct to Dec 1780',
     "In Philadelphia (31 Oct) Greene wrote to Washington of a flying army of horse and foot and \"a kind of partizan war untill we can levy and equip a larger force\". He hoped for a French landing in Virginia (3 Nov); Washington answered on 8 Nov that the blockade at Newport prevented it. "
     "On the road the problem became supply: no wagons in Virginia, rivers to be surveyed for boats. At Charlotte he wrote of troops \"starving with Cold and Hunger\" (to Jefferson, 6 Dec), and told Washington on 7 Dec that \"it must be by moving to the provisions\". "
     "On 12 Dec he told Sumter he had proposed an attack on Cornwallis and that Smallwood and Morgan thought it impracticable, adding \"I am not altogether of their opinion\"; how seriously he meant it is not settled (GRH32). "
     "On 16 Dec he ordered Morgan to the west side of the Catawba \"either offensively or defensively\"; the same letters planned a camp for the main army on the Pee Dee. The dashed arrows are those plans, from their letters. They are not moves: the march itself is drawn after them. "
     "On 28 Dec, from the camp on the Pee Dee, he gave Washington his reasons: \"It is also a camp of repose, and no Army ever wanted one more.\" "
     "Historians read the division in their own words, named here and not Greene's: Coakley and Conn say he held back from battle until his strength was built up (S148 p. 74); Ward says he could neither offer battle nor seem to retreat, so he divided to threaten both British flanks (S92 pp. 750-751); Davis calls it his first and perhaps most important strategic decision (S150 p. 61); Gordon says he needed time to build a regular force and to keep Cornwallis spread out and unsure (S254 p. 126). "
     "Not drawn: Sumter, wounded at Blackstock's and out of action for weeks, and Lee's Legion, still on its way from Richmond. Long Canes (11 Dec) has no site and is left off the map. "
     "Gaps: Greene's late-December letters (Papers vol. VII) and Johnson's first volume were not available; the 28 Dec letter to Washington is the only source for the last line.",
     'S244; S137; S148; S92; S150; S254; S95', 'S244 pp. 447-448, 462, 470, 486-487, 512-513, 530-531, 543-544, 548-550, 554-555, 563-564, 581, 586, 588-590, 594, 599, 602, 607; S137; S148 pp. 74, 125; S92 pp. 750-752; S150 pp. 60-61; S254 pp. 123-128; S95 p. 164'),
]
for a, b, ti, tx, src, pages in VIEWS:
    row = {k: '' for k in SUM.head}
    row.update(playback_id=PB, kind='view', title=ti, text=tx, source_ids=src, **{'from': a, 'to': b}, **{'how written': 'Sources with pages: %s. %s' % (pages, DRAFT)})
    SUM.rows.append([data_io.cell_text(row.get(k)) for k in SUM.head])

# ---- View lines: the boxes, from the Session 2 file, with the clash ids of the new page
VL = T('View lines')
def mapid(x): return PMAP_C.get(x, x)
PMAP_C = dict(CMAP)
POS_OK = POSROWS
for r in S2L:
    tie = '; '.join(mapid(x.strip()) if not x.strip().startswith('route:') else x.strip() for x in (r['tie'] or '').split(';') if x.strip())
    row = {k: '' for k in VL.head}
    row.update(playback_id=PB, view=r['view'], order=r['order'], number=r['number'], kind=r['kind'], text=r['text'], tie=tie, at=(r['at'] or ('1780-10-31' if r['view'] == '1' else '')), source_ids=r['source_ids'],
               **{'how written': 'Draft: written in Session 2 (Opus, 12 Dec 2026), loaded in %s; Morgan has not read it on the page.' % WHEN}, notes=r['notes'])
    VL.rows.append([data_io.cell_text(row.get(k)) for k in VL.head])

# ---- the chapter

SN = 'Sources and notes'
CAROLINA = 'greene-carolina-campaign'; SC1781 = 'greene-sc-1781'; CH = 'hist-340-greene'
CT = data_io.table(SN, 'Chapters')
# the path: the new page, then the Carolina campaign, then South Carolina 1781. sc-orientation is out of the path; its page and its rows are not touched.
CT.set(CH, order='%s; %s; %s' % (PB, CAROLINA, SC1781))
CT.set(CH, notes=(CT.get(CH, 'notes') or '') + ' Path changed 12 Dec 2026 (lead-up Session 3): greene-lead-up-1780 replaces greene-operational-brief and sc-orientation (D-153, D-163); the brief goes after Morgan says yes.')

CD = data_io.table(SN, 'Chapter display')
def disp(pb, setting, value, why):
    CD.add({'chapter_id': CH, 'playback_id': pb, 'setting': setting, 'value': value, 'why': why})
WHY = 'Lead-up Session 3, 12 Dec 2026: '
disp(PB, 'playback.presenter.offer', 'True', WHY + 'presenter mode on the preview pages (item 7), as the other pages')
disp(PB, 'playback.key.side_words', 'True', WHY + "the key names the sides in this war's words (item 4), as the other pages")
for pb in (CAROLINA, SC1781): disp(pb, 'playback.symbols.ship_scale', '1.45', WHY + 'ship marks at 1.45 on every page opened from the chapter (D-157, D-145)')
# the Cowpens result and its link to the full battle now open the Carolina campaign (it starts on the day of the battle)
CD.set((CH, CAROLINA, 'battle_links'), value='["cowpens", "guilford-courthouse"]', why=WHY + "the Cowpens link moves here from sc-orientation (Morgan's lead-up prompt, step 3); Guilford's stays (item 10)")

# Gate 0 follows View 4, dated 31 Dec; Gate I opens the Carolina campaign
G = data_io.table(SN, 'Chapter gates')
G.set('GRG0', playback_id=PB, at='1780-12-31', eyebrow='Gate 0 · 31 Dec 1780',
      text="Greene's army, about 1,500 fit men when he took command, is in a camp of repose on the Pee Dee; Morgan's corps is west of the Catawba. Cornwallis waits at Winnsboro for Leslie, who has landed at Charleston. Britain holds every port and post.",
      verdict_why="They hold every post and have the larger army; Greene's is smaller, only half Continental, and has only just left a country that could not feed it.",
      bridge='In January 1781 Tarleton marches against Morgan; they meet at the Cowpens on 17 Jan.',
      **{'how written': 'Draft. Written in Session 3 (Opus), 10 Dec 2026, and loaded in Session 5 (Sonnet), 11 Dec 2026; re-dated to 31 Dec 1780 and its words brought to that day in lead-up Session 3 (Sonnet), 12 Dec 2026 (D-153: Gate 0 follows View 4). Morgan has not read it on the page. Pages: S148 pp. 70, 73-74, 125; S244 p. 547 (Greene to Knox, 7 Dec); S137 (Greene to Washington, 28 Dec: Leslie landed on the 21st; the camp of repose). Bridge: S96; S148 p. 126.'})
G.set('GRG0', verdict_source_ids='S148; S244; S137')
G.set('GRG1', playback_id=CAROLINA, at='1781-01-17',
      **{'how written': G.get('GRG1', 'how written') + ' Moved 12 Dec 2026 (lead-up Session 3) from sc-orientation to the opening of the Carolina campaign, which begins on the day of Cowpens.'})
OS = data_io.table(SN, 'Objective status')
OS.set('GOS-0-US4', why='The army is divided: Morgan west of the Catawba, the main body on the Pee Dee. No action has yet tested the division.', source_ids='S244; S137',
       **{'how written': OS.get('GOS-0-US4', 'how written') + ' Words brought to 31 Dec 1780 (lead-up Session 3, 12 Dec 2026): the division is carried out. Pages: S137.'})


print(data_io.save())
