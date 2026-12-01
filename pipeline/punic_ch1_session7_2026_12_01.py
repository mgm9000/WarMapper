"""Punic Wars, Session 7 (1 Dec 2026): load Chapter 1's settled rows (1a, 1c, 1e, 1f), write the sections' texts, chain the chapter.

  python3 -I pipeline/punic_ch1_session5_rows_2026_11_30.py      first: regenerate Session 5's rows into pipeline/punic_ch1_session7_rows/
  python3 -I pipeline/punic_ch1_session7_2026_12_01.py           then this, once, on a clean checkout (it stops if its rows are loaded)

The rows are the ones Session 5 (Opus) proposed and Morgan approved on 30 Nov 2026 (claude/punic-wars-session5-research.md). This script
changes no fact: it lays them out the way the sheets want them. What it decides is only layout, and each such choice is said where it is made:
  - one campaign per section (PUN1-A, PUN1-C, PUN1-E, PUN1-F), so a section's events stay out of the battles' files and the other sections';
  - one Control places row per place and section, carrying the place's earlier changes (copied rows, ids <control_id>-<section>);
  - an event that changed two places (Camarina and Enna) is tied to the first; the second place's change keeps the event in its notes;
  - the battles' markers at the start of 1c and 1e (B1-1c, B2-1e), as the Cowpens marker opened the South Carolina campaign map;
  - a step's sources: its event's, the ancient author its note cites, and the names index (S186) for the place.
It writes:
  Punic Wars.xlsx        Sides (Syracuse), Campaigns, Units, Assignments, Tracks, Positions, Routes, Events, Clashes, Control places, Control,
                         Hypotheses, Gaps, Summaries, Playbacks, Playback settings, Nations, Labels, Reconstructions (med-ancient), Next links.
  Sources and notes.xlsx Sources S215 to S221; Gazetteer (17 places, Macella); Name forms; Gaps.
"""
import csv, json, os, re, sys
import openpyxl

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
ROWS = os.path.join(HERE, 'punic_ch1_session7_rows')
DIR = os.path.join(ROOT, 'data', 'WarMapper battle data')
WAR = os.path.join(DIR, 'Punic Wars.xlsx'); SHARED = os.path.join(DIR, 'Sources and notes.xlsx')
sys.path.insert(0, os.path.join(HERE, 'recon'))

SEC = {'1a': ('pw1-sicily', 'PUN1-A'), '1c': ('pw1-fleets', 'PUN1-C'), '1e': ('pw1-africa', 'PUN1-E'), '1f': ('pw1-lilybaeum', 'PUN1-F')}
SIDE = {'ROM': 'PUN-ROM', 'CAR': 'PUN-CAR', 'SYR': 'PUN-SYR'}
NATION = {'ROM': 'Rome', 'CAR': 'Carthage', 'SYR': 'Syracuse'}
WRITTEN = 'Written by Claude (Opus 5.5) from the loaded rows, 1 Dec 2026 (Session 7); not yet reviewed by Morgan'
LOADED = 'Proposed by Opus (Session 5), approved by Morgan (30 Nov 2026); loaded unchanged in Session 7'


def read(name): return list(csv.DictReader(open(os.path.join(ROWS, name), newline='', encoding='utf-8')))
def ids_in(s): return list(dict.fromkeys(re.findall(r'\bS\d{2,3}\b', s or '')))
def blank(v): return v is None or v == ''
def num(v): return float(v) if not blank(v) else None


class Sheet:
    """A sheet by column heading: add rows, add a column the sheet lacks."""
    def __init__(self, wb, name):
        self.ws = wb[name]; self.h = [c.value for c in self.ws[1]]; self.name = name
    def col(self, name):
        if name not in self.h: self.ws.cell(1, len(self.h) + 1).value = name; self.h.append(name)
        return self.h.index(name) + 1
    def ids(self): return {str(r[0].value) for r in self.ws.iter_rows(min_row=2) if r[0].value not in (None, '')}
    def add(self, row):
        for k in row:
            if k not in self.h: self.col(k)
        self.ws.append([row.get(c) for c in self.h]); return self.ws.max_row
    def rows(self): return [r for r in self.ws.iter_rows(min_row=2) if r[0].value not in (None, '')]
    def get(self, r, col): return r[self.h.index(col)].value
    def set(self, r, col, val):
        self.col(col); r = self.ws[r[0].row]; r[self.h.index(col)].value = val


def main():
    wb = openpyxl.load_workbook(WAR); sw = openpyxl.load_workbook(SHARED)
    S = {n: Sheet(wb, n) for n in ('Sides', 'Campaigns', 'Units', 'Assignments', 'Tracks', 'Positions', 'Routes', 'Events', 'Clashes', 'Control places', 'Control', 'Hypotheses',
                                  'Gaps', 'Summaries', 'Playbacks', 'Playback settings', 'Nations', 'Labels', 'Reconstructions', 'Next links')}
    src, gaz, forms = Sheet(sw, 'Sources'), Sheet(sw, 'Gazetteer'), Sheet(sw, 'Name forms')
    assert 'PWE-01' not in S['Events'].ids() and 'S215' not in src.ids(), 'the Session 7 rows are already loaded'
    for s in ('Events', 'Clashes', 'Control'): S[s].col('notes')

    # ------------------------------------------------------------------ Sources and notes: sources, the names index
    for r in read('pw-ch1-sources-proposed.csv'):
        kind = {'Ancient author (translation)': 'ancient author', 'Journal article': 'article'}.get(r['type'], 'web page')
        src.add({'source_id': r['source_id'], 'title': r['title'], 'author': r['author'], 'date': r['date'], 'type': r['type'], 'citation': r['citation'], 'page verified?': 'n/a',
                 'rights': r['rights'], 'used_for': 'Punic Wars Chapter 1 (proposed in Session 5, loaded in Session 7)', 'kind': kind, 'war': 'PUN', 'rights_status': r['rights_status'],
                 'may_host': r['may_host'], 'rights_checked': '2026-11-30',
                 'notes': 'Proposed in Session 5 (claude/pw-ch1-sources-proposed.csv), 30 Nov 2026; loaded in Session 7, 1 Dec 2026.'})
    KIND = {'PN-HIPPANA': 'town', 'PN-MYTISTRATUS': 'town', 'PN-HENNA': 'city', 'PN-CEPHALOEDIUM': 'town', 'PN-SOLUS': 'town', 'PN-SELINUS': 'city', 'PN-OLBIA': 'city',
            'PN-CARALIS': 'city', 'PN-COSSYRA': 'island', 'PN-MELITA': 'island', 'PN-PALINURUS-PR': 'cape', 'PN-GELA': 'city', 'PN-ECHETLA': 'town', 'PN-HADRANUM': 'town',
            'PN-CENTURIPA': 'town', 'PN-VATICANUM-PR': 'cape', 'PN-HALYCUS': 'river'}
    COUNTRY = {'PN-MELITA': 'Malta'}
    FORMS = {   # the ancient names of the Session 5 rows, split into a main Latin form and the Greek forms given beside it (normalising only)
        'PN-HIPPANA': [('Hippana', 'Latin', 'main')], 'PN-MYTISTRATUS': [('Mytistratus', 'Latin', 'main'), ('Mytistraton', 'Greek', 'alt')],
        'PN-HENNA': [('Henna', 'Latin', 'main'), ('Enna', 'Latin', 'alt')], 'PN-CEPHALOEDIUM': [('Cephaloedium', 'Latin', 'main'), ('Kephaloidion', 'Greek', 'alt')],
        'PN-SOLUS': [('Solus', 'Latin', 'main'), ('Solous', 'Greek', 'alt')], 'PN-SELINUS': [('Selinus', 'Latin', 'main')], 'PN-OLBIA': [('Olbia', 'Latin', 'main')],
        'PN-CARALIS': [('Caralis', 'Latin', 'main')], 'PN-COSSYRA': [('Cossyra', 'Latin', 'main')], 'PN-MELITA': [('Melita', 'Latin', 'main')],
        'PN-PALINURUS-PR': [('Palinurus Promontorium', 'Latin', 'main')], 'PN-GELA': [('Gela', 'Latin', 'main')], 'PN-ECHETLA': [('Echetla', 'Latin', 'main')],
        'PN-HADRANUM': [('Hadranum', 'Latin', 'main'), ('Adranon', 'Greek', 'alt')], 'PN-CENTURIPA': [('Centuripa', 'Latin', 'main')],
        'PN-VATICANUM-PR': [('Vaticanum Promontorium', 'Latin', 'main')], 'PN-HALYCUS': [('Halycus', 'Latin', 'main')]}
    have = gaz.ids()
    for r in read('pw-ch1-gazetteer-proposed.csv'):
        if r['place_id'].startswith('PN-MACELLA'):
            row = [x for x in gaz.rows() if x[0].value == 'PN-MACELLA'][0]
            for k, v in [('lat', 37.9), ('lon', 13.1), ('precision_m', 8000), ('ident_status', 'disputed'), ('modern_name', 'near Camporeale (if it is Macellaro)'),
                         ('pleiades_id', '465948'), ('source_ids', 'S186; S196; S214; S218'), ('hypothesis_ids', 'PWH-38'), ('review_status', 'open: see Hypotheses'),
                         ('point_set_by', 'Camporeale (Wikipedia, S218), for the rough Pleiades place 465948 "near Camporeale"; low, 8 km (Session 5, PWH-38)')]:
                gaz.set(row, k, v)
            continue
        pid = r['place_id']; assert pid not in have, pid
        gaz.add({'place_id': pid, 'kind': KIND[pid], 'lat': float(r['lat']), 'lon': float(r['lon']), 'precision_m': int(r['precision_m']), 'ident_status': r['ident_status'],
                 'modern_name': r['modern_name'], 'modern_country': COUNTRY.get(pid, 'Italy'), 'pleiades_id': r['pleiades_id'], 'source_ids': r['source_ids'],
                 'ident_source_ids': r['source_ids'] if r['ident_status'] in ('certain', 'probable') else None, 'hypothesis_ids': 'PWH-22' if pid == 'PN-VATICANUM-PR' else None,
                 'review_status': 'one source', 'notes': (r['notes'] + ' ' if r['notes'] else '') + 'Added in Session 7 from the Session 5 rows (30 Nov 2026).',
                 'point_set_by': 'Pleiades representative point (S186)'})
        for name, lang, k in FORMS[pid]: forms.add({'place_id': pid, 'name': name, 'language': lang, 'kind': k, 'source_ids': 'S186'})

    def gz(pid):
        for x in gaz.rows():
            if x[0].value == pid: return {h: x[i].value for i, h in enumerate(gaz.h)}
    def latin(pid):
        for x in forms.rows():
            if x[0].value == pid and forms.get(x, 'kind') == 'main': return forms.get(x, 'name')

    # ------------------------------------------------------------------ the third side, the campaigns
    S['Sides'].add({'side_id': 'PUN-SYR', 'war_id': 'PUN', 'name': 'Syracuse (Hiero II)', 'frame': 'black', 'colour': '222222', 'code': 'SYR', 'short': 'Syracuse',
                    'notes': "Morgan, 30 Nov 2026 (Session 1, question 4): a third side, black triangle, for a people acting for itself: Syracuse in 264 to 263, until Hiero makes peace with Rome (PWP-02)."})
    for sec, title, a, b in [('1a', 'First Punic War, 1a: Sicily, 264 to 260 BCE (the orientation)', '-0263-01-01', '-0259-06-15'),
                             ('1c', 'First Punic War, 1c: the fleets, 260 to 256 BCE', '-0259-06-15', '-0255-07-01'),
                             ('1e', 'First Punic War, 1e: Africa and Sicily, 256 to 250 BCE', '-0255-07-01', '-0249-07-15'),
                             ('1f', 'First Punic War, 1f: Lilybaeum and the last years, 250 to 241 BCE', '-0249-07-01', '-0240-12-31')]:
        S['Campaigns'].add({'campaign_id': SEC[sec][1], 'war_id': 'PUN', 'name': title, 'start_date': a, 'end_date': b,
                            'notes': 'Part of PUN1 (the First Punic War). One campaign per section so that a section\'s events stay in its own playback (Session 7).'})

    # ------------------------------------------------------------------ events, clashes, storms, markers, control
    E = read('pw-ch1-events-proposed.csv'); EV = {e['id']: e for e in E}
    C = read('pw-ch1-control-proposed.csv')
    steps = read('pw-ch1-steps-proposed.csv')
    first_split = {}
    for st in steps:   # an event that changed two places is tied to the first place a force reaches in its section
        m = re.match(r'(PWP-\d+)([ab])$', st['tie'] or '')
        if m and m.group(1) not in first_split: first_split[m.group(1)] = m.group(2)
    first_split['PWP-18'] = 'a'; first_split['PWP-17'] = 'b'; first_split['PWP-24'] = 'a'
    def tie_event(tie, sec):
        """the Events row a step's tie names, or None (the second place of a two-place change; a battle of another section)"""
        m = re.match(r'(PWP-\d+)([abc])$', tie or '')
        if m: return m.group(1) if first_split.get(m.group(1)) == m.group(2) else None
        if tie == 'B1' and sec == '1c': return 'B1-1c'
        if tie == 'B2' and sec == '1e': return 'B2-1e'
        return tie or None

    # the steps: one track per movement, pos ids <track>-NN
    tracks = {}
    for st in steps: tracks.setdefault(st['track'], []).append(st)
    pos_of = {}
    for t, ss in tracks.items():
        for n, st in enumerate(ss, 1): st['pos_id'] = '%s-%02d' % (t, n); pos_of.setdefault(tie_event(st['tie'], st['section']) or '', []).append(st['pos_id'])
    CITE = [(r'\bP \d', 'S196'), (r'Diod', 'S215'), (r'Lazenby', 'S214'), (r'Rankov', 'S201')]

    def ev_row(e, sec, eid=None, name=None, extra_note=''):
        eid = eid or e['id']
        note = 'Sources with pages: %s.' % e['sources']
        if e['dagger']: note += ' The sources differ (†): %s.' % e['dagger']
        if e['hypothesis_ids']: note += ' See %s.' % e['hypothesis_ids']
        if e['drawn'].startswith('no'): note += ' Callout only: no symbol on the map.'
        note += ' Date shown as the sources give it (%s); the day is the playback\'s ordering inside it, never printed.' % e['date_precision']
        S['Events'].add({'event_id': eid, 'campaign_id': SEC[sec][1], 'battle_id': None, 'time_earliest': e['earliest'], 'time_latest': e['latest'], 'name': name or e['name'],
                         'summary': e['callout'] or e['name'], 'pos_ids': '; '.join(pos_of.get(eid, [])) or None, 'source_ids': e['source_ids'], 'timeline': 'name',
                         'playback_at': e['show'], 'date_precision': e['date_precision'], 'season': e['season'] or None, 'notes': (note + ' ' + extra_note).strip()})

    def clash_row(e, sec, cid=None, eid=None, extra=''):
        prec = int(e['precision_m']); kind = {'storm': 'storm'}.get(e['kind'], 'fight')
        won = {'Roman': 'ROM', 'Carthaginian': 'CAR'}.get(e['result'])
        sea = e['kind'] in ('storm',) or e['id'] in SEA_FIGHTS
        hyp = (e['hypothesis_ids'] or '').split(';')[0].strip() or None
        disp = bool(e['dagger']) and kind != 'storm' and e['id'] not in ('PWC-17',)
        S['Clashes'].add({'clash_id': cid or e['id'], 'playback_id': SEC[sec][0], 'event_id': eid or e['id'], 'kind': kind, 'won_by': won, 'result_method': 'stated' if won else None,
                          'result': e['callout'] or e['name'], 'ships': ('ROM' if kind == 'storm' else won) if sea else None,
                          'disputed': 'yes' if disp else None, 'other_reading': ('The sources differ on %s: see %s on the Hypotheses sheet.' % (e['dagger'], hyp or 'the notes')) if disp else None,
                          'other_source_ids': e['source_ids'] if disp else None, 'hypothesis_id': hyp, 'place': e['name'], 'lat': num(e['lat']), 'lon': num(e['lon']),
                          'coord_source': 'derived' if kind == 'storm' else ('estimate' if (e['place_id'] or '').startswith('PN-B-') else 'modern_map'), 'coord_precision_m': prec,
                          'coordinate_basis': e['coord_basis'], 'coordinate_confidence': 'low' if prec >= 3000 or e['confidence'] == 'low' else 'medium',
                          'overall_confidence': 'low' if (disp or e['confidence'] == 'low' or kind == 'storm') else 'medium', 'source_ids': e['source_ids'],
                          'notes': ('Sources with pages: %s.%s%s %s' % (e['sources'], ' The sources differ (†): %s.' % e['dagger'] if e['dagger'] else '',
                                    ' A storm: no side won; the ship mark is the fleet that was lost (Morgan, 30 Nov 2026: a storm icon where the ships were approximately lost, Punic Wars only).' if kind == 'storm' else
                                    (' A sea fight: the ship mark is drawn in the colour of the side that won.' if sea else ''), extra)).strip(),
                          'review_status': LOADED})
    SEA_FIGHTS = {'PWC-04', 'PWC-05', 'B1', 'PWC-08', 'PWC-09', 'B2', 'PWC-12', 'PWC-13', 'PWC-15', 'PWC-16', 'B3'}

    for e in E:
        if e['id'].startswith('PWP-00'): continue                         # the opening state: control rows only, no event
        sec = e['section']
        if sec == '1g':                                                    # after the Aegates: the Aegates' closing summary tells it; kept on record, off the map
            ev_row(e, '1f'); r = [x for x in S['Events'].rows() if x[0].value == e['id']][0]; S['Events'].set(r, 'timeline', 'off'); continue
        ev_row(e, sec)
        if e['kind'] in ('clash', 'marker', 'storm'):
            clash_row(e, sec, extra='Battle marker: the battle has its own playback (%s).' % {'B1': 'mylae', 'B2': 'ecnomus', 'B3': 'aegates'}[e['id']] if e['kind'] == 'marker' else '')
    for bid, sec, pb in (('B1', '1c', 'mylae'), ('B2', '1e', 'ecnomus')):   # the battle the section opens from, as a marker
        e = dict(EV[bid]); e['callout'] = {'B1': "Rome's first victory at sea, off Mylae (modern Milazzo): the battle is the section before this one.",
                                           'B2': 'The two great fleets met off the south coast of Sicily: the battle is the section before this one.'}[bid]
        ev_row(e, sec, eid=bid + '-' + sec, name=e['name'].split(' (')[0] + ' (the battle before this section)', extra_note='A copy of %s, the marker in the section before.' % bid)
        clash_row(e, sec, cid=bid + '-' + sec, eid=bid + '-' + sec, extra='Battle marker at the start of the section; a copy of %s (Session 7).' % bid)

    # control places: one row per place and section, with the place's changes up to the section's end
    HELD = lambda s: 'none' if s.startswith('abandoned') else 'SYR' if s.startswith('Syracusan') else 'CAR' if s.startswith('Carthaginian') else 'ROM'
    ENDS = {'1a': '-0259-06-15', '1c': '-0255-07-01', '1e': '-0249-07-15', '1f': '-0240-12-31'}
    order = ['1a', '1c', '1e', '1f']; sec_of = lambda c: '1f' if c['section'] == '1g' else c['section']
    places = {}
    for c in C:
        if c['control_id'] == 'PWP-21': continue   # Pelias, an island off Drepana: no point of its own (Session 5 put it at Drepana's), so not a change at Drepana; the event stays
        places.setdefault(c['place_id'], []).append(c)
    opening = {c['place_id'] for c in C if c['control_id'].startswith('PWP-00')} | {'PN-MESSANA'}
    shift = lambda d: (d[1:] if d.startswith('-') else d)   # compare BCE dates: larger astronomical year magnitude is earlier
    def earlier(a, b):   # a <= b for astronomical ISO dates of years before 1 CE ('-0263-01-01')
        ya, yb = -int(a[1:5]), -int(b[1:5]); return (ya, a[6:]) <= (yb, b[6:])
    n_cp = n_ct = 0
    for sec in order:
        pb = SEC[sec][0]
        mine = {c['place_id'] for c in C if sec_of(c) == sec} | opening
        for pid in sorted(mine, key=lambda p: places[p][0]['control_id']):
            hist = [c for c in places[pid] if earlier(c['show'], ENDS[sec]) or sec_of(c) == sec]
            if not hist: continue
            g = gz(pid); short = pid[3:]
            cpid = 'PWP-%s-%s' % (sec, short)
            name = latin(pid) or hist[0]['place']
            S['Control places'].add({'cplace_id': cpid, 'playback_id': pb, 'name': name, 'place_id': pid,
                                     'kind': {'city': 'city', 'town': 'town', 'port': 'port', 'fort': 'fort', 'mountain': 'post'}.get(g['kind'], 'town'),
                                     'lat': g['lat'], 'lon': g['lon'], 'coord_source': 'modern_map', 'coord_precision_m': int(g['precision_m'] or 1000),
                                     'coordinate_basis': 'Names index %s (%s; %s)' % (pid, g['modern_name'], g['point_set_by']), 'coordinate_confidence': 'low' if g['ident_status'] in ('disputed', 'unknown') else 'medium',
                                     'source_ids': g['source_ids'], 'notes': None}); n_cp += 1
            for c in hist:
                own = sec_of(c) == sec
                cid = c['control_id'] if own else '%s-%s' % (c['control_id'], sec)
                base = re.match(r'(PWP-\d+|PWC-\d+)([abc]?)$', c['control_id'])
                ev = None
                if own and not c['control_id'].startswith('PWP-00') and sec_of(c) != '1g' and c['section'] != '1g':
                    root, suf = base.group(1), base.group(2)
                    ev = root if (not suf or first_split.get(root) == suf) else None
                note = []
                if not own: note.append('Carried from %s (section %s): who held the place before this section, on the record of that section.' % (c['control_id'], c['section']))
                elif base and base.group(2) and ev is None and c['section'] != '1g': note.append('The same event as %s; its event link is left blank so that the connection rule compares the step at the other place with that place.' % base.group(1))
                if c['section'] == '1g': note.append('After the Aegates (the peace of 241): on record, after the end of this playback.')
                if c['dagger']: note.append('The sources differ (†): %s.' % c['dagger'])
                if HELD(c['held_by']) == 'none': note.append('No one holds it: drawn as an empty place.')
                S['Control'].add({'control_id': cid, 'cplace_id': cpid, 'from': c['show'], 'held_by': HELD(c['held_by']),
                                  'basis': '%s: %s (%s). Sources: %s' % (c['place'], c['held_by'], c['change'], c['sources']), 'event_id': ev, 'method': c['method'], 'confidence': c['confidence'],
                                  'source_ids': c['source_ids'], 'notes': ' '.join(note) or None, 'review_status': LOADED}); n_ct += 1

    # ------------------------------------------------------------------ forces: units, assignments, tracks, positions, routes
    def place_desc(st):
        if st['place'] == 'storm_camarina': return 'At sea off Camarina, about where the ships were lost'
        if st['place'] == 'storm_palinurus': return 'At sea off Cape Palinurus (modern Capo Palinuro), about where the ships were lost'
        g = gz(st['place_id']); nm = latin(st['place_id'])
        if st['place_id'].startswith('PN-B-'): return '%s (%s)' % (nm, g['modern_name']) if nm else g['modern_name']
        return '%s (modern %s)' % (nm, g['modern_name']) if nm else g['modern_name']
    G = json.load(open(os.path.join(ROWS, 'pw-ch1-routes-proposed.geojson'), encoding='utf-8'))['features']
    gi = 0
    an = max(int(re.sub(r'\D', '', str(r[0].value)) or 0) for r in S['Assignments'].rows())
    for wbk in ('Revolutionary War.xlsx', 'U.S. Civil War.xlsx', 'World War I.xlsx', 'Philippine War.xlsx'):
        o = openpyxl.load_workbook(os.path.join(DIR, wbk), read_only=True)
        if 'Assignments' in o.sheetnames:
            for r in o['Assignments'].iter_rows(min_row=2, values_only=True):
                if r[0]: an = max(an, int(re.sub(r'\D', '', str(r[0])) or 0))
    LABEL = {'M1a-CL': 'Claudius', 'M1a-HI': 'Hiero', 'M1a-CM': 'Hanno', 'M1a-V263': 'Valerius, Otacilius', 'M1a-P262': 'Postumius, Mamilius', 'M1a-HA': 'Hanno',
             'M1a-SC': 'Scipio', 'M1a-BO': 'Boodes', 'M1a-HN': 'Hannibal', 'M1a-RF': 'Duilius', 'M1a-HF': 'Hannibal',
             'T1c-RF': 'Roman fleet', 'T1c-RA': 'Roman army', 'T1c-CA': 'Hamilcar', 'T1c-CF': 'Carthaginian fleet',
             'T1e-RF': 'Roman fleet', 'T1e-RR': 'Regulus', 'T1e-CA': 'Carthaginians (Africa)', 'T1e-CF': 'Carthaginian fleet', 'T1e-RA': 'Roman army (Sicily)', 'T1e-CS': 'Carthaginians (Sicily)',
             'T1f-RF': 'Roman fleet', 'T1f-RA': 'Romans at Lilybaeum', 'T1f-RJ': 'Junius', 'T1f-CF': 'Carthaginian fleet', 'T1f-HB': 'Hamilcar Barca', 'T1f-RH': 'Roman army (Eryx)',
             'T1f-RL': 'Lutatius', 'T1f-CH': 'Hanno'}
    for t, ss in tracks.items():
        f0 = ss[0]; sec = f0['section']; pb, camp = SEC[sec]; uid = 'PW-' + t
        fleet = f0['branch'] == 'fleet'; m = re.match(r'(\d+) ships', f0['size_label'])
        ech = ('Squadron' if m and int(m.group(1)) <= 50 else 'Fleet') if fleet else 'Army'
        ev_src = {}
        for st in ss:
            root = re.sub(r'(?<=\d)[abc]$', '', st['tie'] or '') or (re.search(r'\((PW[EPC]-\d+)\)', st['note']) or [None, None])[1]
            sids = ids_in(EV[root]['source_ids']) if root in EV else []
            sids += [s for pat, s in CITE if re.search(pat, st['note'])]
            if st['place_id'] and not st['place_id'].startswith('PN-B-') and st['method'] == 'stated': sids.append('S186')
            ev_src[st['pos_id']] = list(dict.fromkeys(sids))
        fallback = next((v for v in ev_src.values() if [s for s in v if s != 'S186']), [])
        all_src = list(dict.fromkeys(s for v in ev_src.values() for s in (v or fallback)))
        S['Units'].add({'unit_id': uid, 'unit_name': f0['force'], 'map_label': LABEL[t], 'side_id': SIDE[f0['side']], 'nation': NATION[f0['side']], 'branch': 'Naval' if fleet else 'Infantry',
                        'echelon': ech, 'source_ids': '; '.join(all_src), 'sourced?': 'yes',
                        'notes': 'One symbol for the force as the sources name it (the connection rule). Commander(s): %s. Size: %s.' % (f0['commander'], f0['size_label'])})
        an += 1
        S['Assignments'].add({'assign_id': 'A%d' % an, 'unit_id': uid, 'commander': f0['commander'], 'strength / equipment': f0['size_label'], 'valid_from': ss[0]['show'],
                              'valid_to': ss[-1]['show'], 'source_ids': '; '.join(all_src), 'notes': 'Session 5 row (track %s).' % t})
        for i, st in enumerate(ss):
            r = S['Positions'].ws.max_row + 1; sid = ev_src[st['pos_id']] or fallback
            own = not ev_src[st['pos_id']]
            S['Positions'].add({'pos_id': st['pos_id'], 'campaign_id': camp, 'battle_id': None, 'unit_id': uid,
                                'unit_name': '=INDEX(Units!$B:$B,MATCH(D%d,Units!$A:$A,0))' % r, 'side': '=INDEX(Units!$D:$D,MATCH(D%d,Units!$A:$A,0))' % r,
                                'start_earliest': st['show'], 'start_latest': st['show'], 'end_earliest': st['show'], 'end_latest': st['show'],
                                'time_basis': "The playback's ordering inside the year the sources give; never printed as a day (date_precision year).",
                                'activity': st['note'], 'place_description': place_desc(st),
                                'geometry': 'point', 'lat': float(st['lat']), 'lon': float(st['lon']),
                                'coord_source': 'derived' if st['place'].startswith('storm') else ('estimate' if (not st['place_id'] or st['place_id'].startswith('PN-B-') or st['place_id'] == 'PN-MACELLA') else 'modern_map'),
                                'coord_precision_m': int(st['precision_m']), 'coordinate_basis': st['coord_basis'], 'coordinate_confidence': st['confidence'],
                                'source_ids': '; '.join(sid), 'position_method': st['method'], 'overall_confidence': st['confidence'],
                                'notes': ('Tied to %s.' % st['tie'] if st['tie'] else '') + (' Its sources are those of the movement\'s first tied event: the step names no source of its own.' if own else ''),
                                'review_status': LOADED, 'date_precision': 'year',
                                'map_link': '=IF(O%d="","",HYPERLINK("https://www.openstreetmap.org/?mlat="&O%d&"&mlon="&P%d&"#map=9/"&O%d&"/"&P%d,"Open map"))' % (r, r, r, r, r)})
            if i == 0: continue
            f = G[gi]; gi += 1
            assert f['properties']['track'] == t and f['properties']['to'] == st['place'], (t, st['place'], f['properties'])
            co = f['geometry']['coordinates']
            if co[0] == co[-1] and len(co) == 2: continue                  # the same place: no route
            # the waypoints are the whole line, both ends included (as the battles' routes are written), so a straight one is on record too
            spec = f['properties']['spec'] or ''; kind = 'land' if spec == 'land' else 'sea'
            lane = spec[5:] if spec.startswith('lane:') else None
            S['Routes'].add({'route_id': 'RPW-%s' % st['pos_id'], 'campaign_id': camp, 'battle_id': None, 'unit_id': uid, 'kind': kind, 'from_pos_id': ss[i - 1]['pos_id'],
                             'to_pos_id': st['pos_id'], 'waypoints (lat, lon; ...)': '; '.join('%.5f, %.5f' % (q[1], q[0]) for q in co),
                             'source_ids': 'S196' if lane else None, 'confidence': 'low', 'playback': 'yes',
                             'notes': ('Along the sea lane %s of the Mediterranean map (Session 2; Polybius S196), cut between the two places.' % lane) if lane else
                                      ('%s (Session 5). Not from a source: it only keeps the %s off the %s.' % (f['properties']['desc'], 'voyage' if kind == 'sea' else 'march', 'land' if kind == 'sea' else 'sea'))})
        S['Tracks'].add({'playback_id': pb, 'track_id': t, 'unit_id': uid, 'rows': '; '.join(st['pos_id'] for st in ss), 'label': LABEL[t], 'echelon': ech.lower(),
                         'hide_after_last_row': 'yes' if sec == '1a' else None})
    assert gi == len(G), (gi, len(G))

    # ------------------------------------------------------------------ hypotheses, gaps
    for r in read('pw-ch1-hypotheses-proposed.csv'): S['Hypotheses'].add({k: (v or None) for k, v in r.items()})
    GAPS = [
        ('PWG-01', 'Diodorus 23-24 and Dio with Zonaras were read through LacusCurtius with a web reader that returns summaries', 'Every number and place cited from them rests on that reading',
         'Check each against the page before the chapter is audited'),
        ('PWG-02', "Polybius's sections in the Chapter 1 rows come from Lazenby's and Rankov's citations; Zonaras's chapter numbers too", 'A section number may be off by one',
         'Check against the Paton Loeb on LacusCurtius (the battles\' rows were checked in the Greek in Session 6)'),
        ('PWG-03', 'Orosius, Eutropius, Florus, Polyaenus, Naevius, Valerius Maximus, Frontinus, Pliny, the triumph records and Scipio\'s epitaph were read only through Lazenby and Rankov',
         'Their figures and places are second-hand', 'Read them on LacusCurtius or Perseus (all public domain)'),
        ('PWG-04', 'Tusa and Royal 2012 (the Aegates seabed) not read', 'The site rests on the summary (see also PWG-11)', 'Read S204'),
        ('PWG-05', 'No source read gives when Agrigentum came back to Rome after Carthalo burned it (255/254)', 'PWP-14b is inferred from Lazenby p. 116', 'Look for the date in Diodorus or Zonaras'),
        ('PWG-06', 'The CaSteR 2019 article and Vacanti 2020 (Hercte) read in abstract only', 'PWH-35 rests on the abstracts', 'Read both in full (open access)'),
        ('PWG-07', 'No seabed survey for Mylae or Ecnomus looked for in Session 5', 'See PWG-12 (Session 6)', 'As PWG-12'),
        ('PWG-08', 'The computed sea paths and land marches of Chapter 1 (32 legs) are not from any source', 'Their bends say nothing about the real route; rated inferred, low', 'None: say so in the pane'),
        ('PWG-09', "Macella's point is the modern town of Camporeale; the site of Macellaro is not placed", 'PN-MACELLA is low, 8 km', 'Find Macellaro on an IGM sheet (PWH-38)')]
    for gid, gap, eff, how in GAPS:
        S['Gaps'].add({'gap_id': gid, 'battle_id': None, 'gap': gap, 'effect on the data': eff, 'how to close it': how, 'status in v2': 'Open (Session 5, 30 Nov 2026; loaded in Session 7).'})
    for r in S['Gaps'].rows():
        if r[0].value == 'PWG-17': S['Gaps'].set(r, 'v9 update', "Closed 1 Dec 2026 (Session 7): the med-ancient row belongs to pw1-sicily, Chapter 1's first section, and its names are loaded with it.")

    # ------------------------------------------------------------------ the Mediterranean map: its owner and its names (PWG-17)
    for r in S['Reconstructions'].rows():
        if r[1].value == 'med-ancient': S['Reconstructions'].set(r, 'playback_id', 'pw1-sicily')
    import med_ancient_names_seed_2026_11_30 as SEED, med_ancient as M
    _, _, L = SEED.rows(json.load(open(M.OUT, encoding='utf-8')), 'pw1-sicily')
    for l in L:
        g = gz(l['place_id']) if l['place_id'] else None
        if g and not blank(g['lat']): l['lat'], l['lon'] = g['lat'], g['lon']          # the names index's point as it stands now (Sessions 3 and 4)
        if l['place_id'] and latin(l['place_id']): l['text'] = latin(l['place_id'])
        if l['place_id'] and g and blank(g['lat']): continue
        S['Labels'].add(l)

    write_texts(S, gz, latin)
    wb.save(WAR); sw.save(SHARED)
    print('events %d, clashes %d, control places %d, control rows %d, tracks %d, positions %d, routes %d, labels %d' % (
        len([r for r in S['Events'].rows() if not str(r[0].value).startswith('PWE-') or True]) - 14, len(S['Clashes'].rows()), n_cp, n_ct, len(tracks), len(steps),
        len([r for r in S['Routes'].rows() if str(r[0].value).startswith('RPW-M') or str(r[0].value).startswith('RPW-T')]), len(L)))


def write_texts(S, gz, latin):
    """The pane's words (step 2 of the brief): opening texts, 1a's year summaries, the legs, each section's closing summary and its bridge.
    Written from rows already loaded, with modern names in brackets at the first mention; no fact without a row behind it."""
    TERR = lambda z: json.dumps({'extent': [-7.5, 33.0, 23.5, 46.5], 'zoom': z, 'open_m': 300, 'smooth_m': 400, 'relief': 6, 'spots_from': 9.6, 'doubt': False,
                                 'steps': [[0, 250, 1000], [6.5, 100, 500], [8.6, 50, 250], [10.2, 20, 100]],
                                 'about': "Today's ground, from the Mapzen Terrain Tiles, read at tile zoom %d and smoothed: not a survey of the ancient ground." % z})
    ABOUT = ["The events, the forces and who held what come from the Punic Wars workbook: Polybius (Book 1, W. R. Paton's translation), Diodorus and Zonaras (Loeb), J. F. Lazenby's The First Punic War (1996), Boris Rankov's chapter in A Companion to the Punic Wars (2011) and Adrian Goldsworthy's The Punic Wars (2000). Each item in the pane names its sources.",
             "Dates are printed as closely as the sources give them: a year, sometimes a season. Inside a year the order of events is the playback's, not a day the sources give. Roman calendar, not converted.",
             "Each force is one symbol, labelled by its commander or by what the sources call it. A route between two places is drawn straight unless a straight line would cross land or sea, or a sea lane of the map is used; no source gives these routes, so they are inferred and low.",
             "A storm cloud marks where a fleet was lost in a storm, at about the place the sources name. A dagger (†) means the sources disagree; the Hypotheses sheet gives each reading.",
             "The map is a WarMapper reconstruction of the Mediterranean, not a period map. Names are the ancient ones, with today's beneath when zoomed in (Map options > Place names)."]
    P = [
        ('pw1-sicily', 'pw1-sicily-264-260-bce', 'PUN1-A', 'Sicily, 264 to 260 BCE: the war begins', 'Rome crosses to Messana; Syracuse changes sides; Agrigentum; Rome builds a fleet',
         '-0263-01-01', '-0259-06-15', [12.1, 36.55, 16.25, 38.8], 'Before the first crossing',
         "Sicily, 264 BCE. Carthage holds Lilybaeum and Panormus (modern Marsala and Palermo), Agrigentum (Agrigento) and Heraclea Minoa on the south coast, Thermae on the north and the island of Lipara; Hiero holds Syracuse (Siracusa) as Carthage's ally. At Messana (Messina), on the strait, the Mamertines are about to put out their Carthaginian garrison and call on Rome. Press play: the map runs month by month, and a day at a time while a force is on the move.",
         'Years as the sources give them; Roman calendar, not converted'),
        ('pw1-fleets', 'pw1-fleets-260-256-bce', 'PUN1-C', 'The fleets, 260 to 256 BCE', 'Corsica and Sardinia, Sulci, Tyndaris, and the great fleets of 256',
         '-0259-06-15', '-0255-07-01', [8.0, 36.5, 16.0, 42.5], 'After Mylae',
         "260 BCE, after Mylae. Rome has won its first battle at sea; what is left of Hannibal's fleet is off the north coast of Sicily. Hamilcar's army is camped near Panormus (modern Palermo). Press play: the map runs in four legs, a season a second, slower while a force is on the move; each leg ends with a short stop.",
         'Years as the sources give them; Roman calendar, not converted'),
        ('pw1-africa', 'pw1-africa-256-250-bce', 'PUN1-E', 'Rome in Africa, and the storms, 256 to 250 BCE', 'Aspis, Adys, Regulus\'s defeat, the storms, Panormus',
         '-0255-07-01', '-0249-07-15', [9.8, 33.4, 16.0, 40.4], 'After Ecnomus',
         "Summer 256 BCE, after Ecnomus. The Roman fleet has beaten the Carthaginian fleet off the south coast of Sicily and the way to Africa is open. Press play: the map runs in four legs, a season a second, slower while a force is on the move; each leg ends with a short stop.",
         'Years as the sources give them; Roman calendar, not converted'),
        ('pw1-lilybaeum', 'pw1-lilybaeum-250-241-bce', 'PUN1-F', 'The siege of Lilybaeum and the last years in Sicily, 250 to 241 BCE', 'Lilybaeum, Drepana, the third storm, Hamilcar Barca, the last fleet',
         '-0249-07-01', '-0240-03-10', [10.0, 36.5, 16.5, 38.8], 'Before Lilybaeum',
         "Summer 250 BCE. Carthage holds only Lilybaeum (modern Marsala) and Drepana (Trapani) in Sicily; it has razed Selinus and moved its people into Lilybaeum. The Roman fleet is at Panormus (Palermo). Press play: the map runs in four legs, a season a second, slower while a force is on the move; each leg ends with a short stop.",
         'Years as the sources give them; Roman calendar, not converted')]
    for pid, bf_id, camp, title, sub, a, b, ext, ol, ot, cal in P:
        S['Playbacks'].add({'playback_id': pid, 'battle_file_id': bf_id, 'campaign_id': camp, 'record_battles': None, 'title': title, 'subtitle': sub, 'time_unit': 'day', 'time_zero': a,
                            'time_start': a, 'time_end': b, 'calendar_first': a, 'days_numbered': 'no', 'origin_lat': round((ext[1] + ext[3]) / 2, 2), 'origin_lon': round((ext[0] + ext[2]) / 2, 2),
                            'west': ext[0], 'south': ext[1], 'east': ext[2], 'north': ext[3], 'opening_label': ol, 'opening_text': ot, 'calendar_note': cal, 'date_precision': 'year'})
        sets = [('based_on', '["orientation", "world-maps", "ancient", "punic-wars"]'), ('page_title', title), ('clock_title', 'First Punic War'),
                ('bases.1.id', 'rgn'), ('bases.1.label', 'The Mediterranean, 264-146 BCE'), ('bases.1.short', 'Region'), ('bases.1.recon', 'med-ancient'), ('bases.1.terrain', TERR(7)),
                ('bases.2.use', 'current'), ('bases.2.id', 'mod'),
                ('orientation.flags.sides', '{"ROM": "pennant-red", "CAR": "pennant-purple", "SYR": "pennant-black"}'), ('about', json.dumps(ABOUT))]
        if pid != 'pw1-sicily': sets.append(('orientation.legs.day_seconds', 0.011))   # a season a second (Session 1, question 9)
        for k, v in sets:
            S['Playback settings'].add({'playback_id': pid, 'setting': k, 'value': v,
                                        'why': {'bases.1.terrain': 'Relief at tile zoom 7 under orientations and campaigns (Morgan, 30 Nov 2026, Session 2).',
                                                'orientation.legs.day_seconds': 'A season a second for the years-long legs (Session 1, question 9); slower while a force moves (the on-screen pace).'}.get(k)})
        for n, s in (('Rome', 'Roman'), ('Carthage', 'Carthaginian'), ('Syracuse', 'Syracusan')):
            if pid == 'pw1-sicily' or n != 'Syracuse': S['Nations'].add({'playback_id': pid, 'name': n, 'short': s})

    SUM = []
    def add(pb, kind, a, b, title, text, srcs, bridge=None, how=WRITTEN): SUM.append({'playback_id': pb, 'kind': kind, 'from': a, 'to': b, 'title': title, 'text': text, 'source_ids': srcs, 'how written': how, 'bridge': bridge})
    Y5 = 'Session 5 (Opus) proposed wording, 30 Nov 2026; loaded unchanged in Session 7; not yet reviewed by Morgan'
    add('pw1-sicily', 'year', '-0263-01-01', '-0263-12-31', '264 BCE: Rome crosses to Messana',
        "The Mamertines of Messana (modern Messina) put out their Carthaginian garrison and call on Rome. Carthage and Hiero of Syracuse besiege the city; the consul Appius Claudius crosses the strait by night and drives off first Hiero, then the Carthaginians.",
        'S196; S214; S215; S216', how=Y5)
    add('pw1-sicily', 'year', '-0262-01-01', '-0262-12-31', '263 BCE: Syracuse changes sides',
        "Both consuls cross with four legions and most Sicilian cities come over. Hiero makes peace, frees his prisoners, pays 100 talents and becomes Rome's ally.", 'S196; S214; S215', how=Y5)
    add('pw1-sicily', 'year', '-0261-01-01', '-0261-12-31', '262 BCE: the siege of Agrigentum',
        "Carthage makes Agrigentum (modern Agrigento) its base. The consuls besiege it; late in the year Hanno gathers a relief army at Heraclea Minoa and cuts the Roman supplies at Herbesus.",
        'S196; S199; S214; S215', how=Y5)
    add('pw1-sicily', 'year', '-0260-01-01', '-0260-12-31', '261 BCE: Agrigentum falls; Rome decides to build a fleet',
        "Hanno is beaten outside Agrigentum and the city is sacked. Carthaginian ships raid the coast of Italy, and Rome decides to build a fleet of its own.", 'S196; S199; S201; S214; S215', how=Y5)
    add('pw1-sicily', 'year', '-0259-01-01', '-0259-06-15', '260 BCE: the first fleets',
        "The first Roman squadron is trapped and taken at Lipara, but the main fleet beats Hannibal's scouts off the coast of Italy. Duilius takes command at Messana and sails for Mylae (modern Milazzo).",
        'S196; S201; S214; S216', how=Y5)
    add('pw1-sicily', 'end', '-0259-06-15', '-0259-06-15', 'Where things stood in 260 BCE',
        "Messana is under Roman protection, Hiero of Syracuse is Rome's ally, and Agrigentum has fallen to Rome. Carthage still holds Lilybaeum, Panormus, Heraclea Minoa, Thermae and Lipara. "
        "Rome has built a fleet of 100 quinqueremes and 20 triremes; it lost 17 ships with the consul Scipio at Lipara, but beat Hannibal's 50 scouting ships off a headland of Italy.",
        'S196; S214; S215; S216',
        "Duilius takes over the fleet at Messana, its ships now fitted with the boarding bridge Polybius calls the raven, and sails to meet Hannibal's 130 ships, which are plundering the land of Mylae (modern Milazzo). Next: the Battle of Mylae.")
    add('mylae', 'end', '-0259-12-31', '-0259-12-31', 'Mylae: the result',
        "The thirty Carthaginian ships that close first are boarded and taken, and Hannibal's flagship with them; he escapes in its boat. The rest try to ram from the side and the stern, but the ravens swing to meet them, and they flee. Polybius counts fifty Carthaginian ships lost and gives no Roman loss.",
        'S196; S214',
        "After the battle the Romans raise the siege of Segesta and take Macella by assault on the way back. Next: the war at sea and in Sicily, 260 to 256 BCE.")
    add('pw1-fleets', 'end', '-0255-07-01', '-0255-07-01', 'Where things stood in the summer of 256 BCE',
        "Rome has taken Aleria in Corsica and beaten Carthaginian fleets off Sulci in Sardinia and off Tyndaris (modern Tindari); its army has retaken Camarina and Enna and taken Hippana and Mytistratus. Hamilcar has fortified Drepana (Trapani) and moved the people of Eryx there. "
        "The consuls Manlius Vulso and Regulus have brought 330 decked ships round Cape Pachynus to Ecnomus and embarked the army's best men in four squadrons; Carthage's 350 decked ships under Hanno and Hamilcar lie off Heraclea Minoa.",
        'S196; S201; S214; S215; S216',
        "The Romans sail west along the south coast of Sicily for Africa, and the Carthaginians put out to meet them: perhaps the largest sea battle ever fought. Next: the Battle of Cape Ecnomus.")
    add('ecnomus', 'end', '-0255-08-31', '-0255-08-31', 'Ecnomus: the result',
        "Hamilcar's centre breaks first; Hanno's wing, attacked from two sides, makes for the open sea; and both consuls come up to free the third squadron, pinned against the shore, and take fifty Carthaginian ships there. Polybius counts 24 Roman ships sunk, and more than 30 Carthaginian sunk and 64 taken.",
        'S196; S214',
        "The Romans refit and repair the prizes, then cross to the Hermaeum (Cape Bon) and land at Aspis. Next: Rome in Africa, and the storms, 256 to 250 BCE.")
    add('pw1-africa', 'end', '-0249-07-15', '-0249-07-15', 'Where things stood in the summer of 250 BCE',
        "Regulus's army was destroyed near Tunis in the spring of 255, and the fleet that took off its survivors was wrecked off Camarina; a second fleet was lost in a storm off Cape Palinurus in 253. Rome has nonetheless taken Panormus (Palermo), Kephaloidion (Cefalu), Tyndaris, Solus, Thermae and Lipara, and Metellus has broken Hasdrubal and his elephants under the walls of Panormus. "
        "Carthage has razed Selinus and moved its people into Lilybaeum: only Lilybaeum and Drepana are left to it in Sicily.",
        'S196; S199; S201; S214; S215; S216',
        "The consuls Regulus and Manlius bring 200 ships and four legions against Lilybaeum (modern Marsala). Next: the siege of Lilybaeum and the last years in Sicily, 250 to 241 BCE.")
    add('pw1-lilybaeum', 'end', '-0240-03-10', '-0240-03-10', 'Where things stood in March 241 BCE',
        "Lilybaeum has held out since 250. In 249 Rome lost 93 ships at Drepana and both squadrons of Junius's convoy in a storm off Camarina, but Junius seized Eryx (modern Erice). Hamilcar Barca held Hercte for nearly three years and since 244 has held the town of Eryx, between the Roman posts on the summit and at its foot. "
        "Rome's citizens have paid for one more fleet of 200 quinqueremes; under Lutatius Catulus it holds the harbour of Drepana and the roads of Lilybaeum.",
        'S196; S199; S201; S214; S215; S216',
        "Hanno's fleet, laden with supplies for Eryx, waits at the Holy Isle (modern Marettimo); Lutatius has crossed to Aegusa (Favignana) to bar its way. Next: the Battle of the Aegates Islands, 10 March 241 BCE (Roman calendar).")
    add('aegates', 'end', '-0240-03-10', '-0240-03-10', 'The Aegates: the result, and the peace',
        "Fifty Carthaginian ships are sunk and seventy taken with their crews; the wind goes round, and the rest raise their masts and make off toward the Holy Isle. Lutatius sails to Lilybaeum with nearly ten thousand prisoners.",
        'S196; S203; S214',
        "Carthage gives Hamilcar full powers to make peace. It gives up Sicily: Lilybaeum, Drepana and Eryx pass to Rome. The indemnity agreed with Lutatius, 2,200 talents in 20 years, is raised at Rome to 3,200 in 10 years, and Carthage must also leave the islands between Sicily and Italy (Polybius 1.62-63; Appian has 2,000 talents). "
        "The First Punic War is over. The Second Punic War is not built yet. Next: back to the Punic Wars course page.")
    for x in read('pw-ch1-legs-proposed.csv'):
        add(SEC[x['section']][0], 'leg', x['from'], x['to'], x['title'], x['opening_callout'], None, how='Session 5 (Opus) proposed wording, 30 Nov 2026; loaded unchanged in Session 7; not yet reviewed by Morgan')
    for s in SUM: S['Summaries'].add(s)

    NX = [('NPW01', 'pw1-sicily', 'mylae', 'Battle of Mylae', 'Sicily, 264 to 260 BCE'),
          ('NPW02', 'mylae', 'pw1-fleets', 'The fleets, 260 to 256 BCE', 'Battle of Mylae'),
          ('NPW03', 'pw1-fleets', 'ecnomus', 'Battle of Cape Ecnomus', 'The fleets, 260 to 256 BCE'),
          ('NPW04', 'ecnomus', 'pw1-africa', 'Rome in Africa, 256 to 250 BCE', 'Battle of Cape Ecnomus'),
          ('NPW05', 'pw1-africa', 'pw1-lilybaeum', 'The siege of Lilybaeum, 250 to 241 BCE', 'Rome in Africa, 256 to 250 BCE'),
          ('NPW06', 'pw1-lilybaeum', 'aegates', 'Battle of the Aegates Islands', 'The siege of Lilybaeum, 250 to 241 BCE'),
          ('NPW07', 'aegates', 'course:punic-wars', 'Back to the Punic Wars course page', None)]
    for i, a, b, lab, back in NX:
        S['Next links'].add({'link_id': i, 'from_playback': a, 'to_playback': b, 'label': lab, 'back_label': back, 'chapter': 'punic-1',
                             'notes': 'Chapter 1, the First Punic War (Session 7, 1 Dec 2026). Until Chapter 2 is built the Aegates leads back to the course page.' if b.startswith('course:') else 'Chapter 1, the First Punic War (Session 7, 1 Dec 2026).'})


if __name__ == '__main__':
    main()
