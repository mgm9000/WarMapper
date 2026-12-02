"""Punic Wars, Session 12 (2 Dec 2026): load section 2a, Hannibal's march (221 to December 218 BCE), and chain it into the course.

  python3 pipeline/punic_ch2_session12_rows_2026_12_01.py         first: regenerate the rows into pipeline/punic_ch2_session12_rows/
  python3 pipeline/punic_ch2_session12_load_2a_2026_12_02.py      then this, once (it stops if its rows are loaded)

The rows are the ones proposed on 1 Dec 2026 (claude/punic-wars-session12-outcome.md) with Morgan's decisions of 2 Dec 2026 applied
(claude/punic-wars-session12-decisions-2a.md): 1 a side "Peoples acting for themselves", black triangle, labelled by people; 2 the
Ticinus near Lomello, Vigevano a dagger; 3 Arbucala at Toro, the six new places from Pleiades; 4 the Olcades on the upper Guadiana,
Altea a dagger; 5 Saguntum "late 219", only the Italian figures on Hannibal's label, the fifteen days as Lazenby reads them, Sempronius
gone from Lilybaeum by mid-September. Like Session 7's loader, it changes no fact: it lays the rows out the way the sheets want them.

It writes:
  Punic Wars.xlsx        Sides (PUN-IND), Campaigns (PUN2-A), Units, Assignments, Tracks, Positions, Routes, Events, Clashes, Control places,
                         Control, Hypotheses (PWH-45, 46, 48, 49, 50, 76), Summaries, Playbacks, Playback settings, Nations, Next links
                         (NPW07 now leads to 2a; NPW12 from 2a to the Trebia).
  Sources and notes.xlsx Gazetteer (7 places added, PN-B-TICINUS moved to Laumellum), Name forms.
  courses/punic-wars/course.json   2a built.
"""
import csv, json, os, re, sys
import openpyxl

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from punic_ch1_session7_2026_12_01 import Sheet, ids_in, num

ROWS = os.path.join(HERE, 'punic_ch2_session12_rows')
DIR = os.path.join(ROOT, 'data', 'WarMapper battle data')
WAR = os.path.join(DIR, 'Punic Wars.xlsx'); SHARED = os.path.join(DIR, 'Sources and notes.xlsx')
COURSE = os.path.join(ROOT, 'courses', 'punic-wars', 'course.json')
PB, CAMP = 'pw2-hannibal-march', 'PUN2-A'
SIDE = {'ROM': 'PUN-ROM', 'CAR': 'PUN-CAR', 'IND': 'PUN-IND'}
NATION = {'ROM': 'Rome', 'CAR': 'Carthage', 'IND': 'Independent peoples'}
TODAY = '2026-12-02'
LOADED = 'Proposed by Claude (Opus 5.5) on 1 Dec 2026 (Session 12); Morgan\'s decisions of 2 Dec 2026 applied; loaded 2 Dec 2026'
WRITTEN = 'Written by Claude (Opus 5.5) from the loaded rows, 2 Dec 2026 (Session 12); not yet reviewed by Morgan'
SAID = 'Morgan, 2 Dec 2026 (claude/punic-wars-session12-decisions-2a.md)'


def read(name): return list(csv.DictReader(open(os.path.join(ROWS, name), newline='', encoding='utf-8')))


def main():
    wb = openpyxl.load_workbook(WAR); sw = openpyxl.load_workbook(SHARED)
    S = {n: Sheet(wb, n) for n in ('Sides', 'Campaigns', 'Units', 'Assignments', 'Tracks', 'Positions', 'Routes', 'Events', 'Clashes', 'Control places', 'Control',
                                  'Hypotheses', 'Summaries', 'Playbacks', 'Playback settings', 'Nations', 'Next links')}
    gaz, forms = Sheet(sw, 'Gazetteer'), Sheet(sw, 'Name forms')
    assert 'PWE-46' not in S['Events'].ids(), 'section 2a is already loaded'

    # ------------------------------------------------------------------ the names index: the new places, the Ticinus, the Olcades
    KIND = {'PN-SALMANTICA': 'town', 'PN-ARBUCALA': 'town', 'PN-ILIBERRIS': 'town', 'PN-RUSCINO': 'town', 'PN-SEGUSIO': 'town', 'PN-TAURINI-TOWN': 'town'}
    COUNTRY = {'PN-SALMANTICA': 'Spain', 'PN-ARBUCALA': 'Spain', 'PN-ILIBERRIS': 'France', 'PN-RUSCINO': 'France', 'PN-SEGUSIO': 'Italy', 'PN-TAURINI-TOWN': 'Italy'}
    FORMS = {'PN-SALMANTICA': [('Salmantica', 'Latin', 'main'), ('Helmantike', 'Greek', 'alt')], 'PN-ARBUCALA': [('Arbucala', 'Latin', 'main'), ('Arbokale', 'Greek', 'alt'), ('Albocela', 'Latin', 'alt')],
             'PN-ILIBERRIS': [('Iliberris', 'Latin', 'main')], 'PN-RUSCINO': [('Ruscino', 'Latin', 'main')], 'PN-SEGUSIO': [('Segusio', 'Latin', 'main')],
             'PN-TAURINI-TOWN': [('Taurasia', 'Latin', 'main')], 'PN-P-OLCADES': [('Olcades', 'Latin', 'main'), ('Olkades', 'Greek', 'alt')]}
    have = gaz.ids()
    for r in read('pw-ch2-2a-gazetteer-proposed.csv'):
        pid = r['place_id']; assert pid not in have, pid
        gaz.add({'place_id': pid, 'kind': KIND[pid], 'lat': float(r['lat']), 'lon': float(r['lon']), 'precision_m': int(r['precision_m']), 'ident_status': r['ident_status'],
                 'modern_name': r['modern_name'], 'modern_country': COUNTRY[pid], 'pleiades_id': r['pleiades_id'], 'source_ids': 'S186; S225; S226',
                 'ident_source_ids': 'S225; S226', 'review_status': 'two sources', 'point_set_by': 'Pleiades representative point (S186), 2 Dec 2026',
                 'notes': r['basis'] + ' Added in Session 12 (2 Dec 2026).'})
        for name, lang, k in FORMS[pid]: forms.add({'place_id': pid, 'name': name, 'language': lang, 'kind': k, 'source_ids': 'S186; S196'})
    assert 'PN-P-OLCADES' not in have
    gaz.add({'place_id': 'PN-P-OLCADES', 'kind': 'people', 'lat': 38.994269, 'lon': -4.562112, 'precision_m': 40000, 'ident_status': 'area', 'modern_name': 'upper Guadiana, La Mancha',
             'modern_country': 'Spain', 'modern_note': 'A people, not a town: the area is approximate. Their town (Althaea in Polybius, Cartala in Livy) is not located.',
             'pleiades_id': '265984', 'source_ids': 'S186; S196; S225; S226', 'ident_source_ids': 'S225; S226', 'hypothesis_ids': 'PWH-76', 'review_status': 'open: see Hypotheses',
             'point_set_by': "Pleiades 265984 'Olcades?' (S186): on the upper Guadiana, as Walbank p. 317 and Lazenby p. 22 prefer (Morgan, 2 Dec 2026)",
             'notes': 'Added in Session 12 (2 Dec 2026).'})
    for name, lang, k in FORMS['PN-P-OLCADES']: forms.add({'place_id': 'PN-P-OLCADES', 'name': name, 'language': lang, 'kind': k, 'source_ids': 'S186; S196'})
    for r in gaz.rows():
        if r[0].value == 'PN-B-TICINUS':
            for k, v in [('lat', 45.122041), ('lon', 8.79735), ('precision_m', 12000), ('ident_status', 'disputed'), ('hypothesis_ids', 'PWH-49'),
                         ('point_set_by', 'Near Lomello (Laumellum, Pleiades 383690): Walbank p. 399 and Lazenby p. 53, adopted by Morgan on 2 Dec 2026 (PWH-49); Vigevano (Paton\'s note) is a dagger'),
                         ('source_ids', 'S186; S196; S202; S225; S226')]:
                gaz.set(r, k, v)

    def gz(pid):
        for x in gaz.rows():
            if x[0].value == pid: return {h: x[i].value for i, h in enumerate(gaz.h)}
    def latin(pid):
        for x in forms.rows():
            if x[0].value == pid and forms.get(x, 'kind') == 'main': return forms.get(x, 'name')

    # ------------------------------------------------------------------ the side, the campaign
    S['Sides'].add({'side_id': 'PUN-IND', 'war_id': 'PUN', 'name': 'Peoples acting for themselves', 'frame': 'black', 'colour': '222222', 'code': 'IND', 'short': 'Independent',
                    'notes': SAID + ', decision 1: one side for the peoples who fight on their own account, a black triangle as Session 1 designed it, each force labelled by its people '
                             '(the Volcae, the Allobroges, the Vaccaei, the Carpetani; later the Numidian kings). Gauls or Spaniards serving in an army are drawn with that army. '
                             'Syracuse keeps its own black side in Chapter 1; the two never share a map.'})
    S['Campaigns'].add({'campaign_id': CAMP, 'war_id': 'PUN', 'name': "Second Punic War, 2a: Hannibal's march, 221 to 218 BCE", 'start_date': '-0220-01-01', 'end_date': '-0217-12-31',
                        'notes': 'Part of PUN2 (the Second Punic War). One campaign per section, as Chapter 1 (Session 7).'})

    # ------------------------------------------------------------------ events, clashes, control
    E = read('pw-ch2-2a-events-proposed.csv'); EV = {e['id']: e for e in E}
    steps = read('pw-ch2-2a-steps-proposed.csv')
    tracks = {}
    for st in steps: tracks.setdefault(st['track'], []).append(st)
    pos_of = {}
    for t, ss in tracks.items():
        for n, st in enumerate(ss, 1):
            st['pos_id'] = '%s-%02d' % (t, n)
            if st['tie'] and EV[st['tie']]['kind'] in ('clash', 'marker', 'control'): pos_of.setdefault(st['tie'], []).append(st['pos_id'])   # only a clash or a change of hands names waypoints (the connection rule); the step's notes keep the rest
    WON = {'CAR': 'CAR', 'ROM': 'ROM'}
    for e in E:
        if e['id'].startswith('PWP-00'): continue
        note = 'Sources with pages: %s.' % e['sources']
        if e['dagger']: note += ' The sources or the scholars differ (†).'
        if e['hypothesis_ids']: note += ' See %s.' % e['hypothesis_ids']
        if e['drawn'].startswith('no'): note += ' Callout only: no symbol on the map.'
        note += " Date shown as the sources give it (%s); the day is the playback's ordering inside it (Lazenby's diary of the march, Appendix III, from the Rhone on), never printed." % e['date_precision']
        S['Events'].add({'event_id': e['id'], 'campaign_id': CAMP, 'battle_id': None, 'time_earliest': e['earliest'], 'time_latest': e['latest'], 'name': e['name'],
                         'summary': e['callout'] or e['name'], 'pos_ids': '; '.join(pos_of.get(e['id'], [])) or None, 'source_ids': e['source_ids'], 'timeline': 'name',
                         'playback_at': e['show'], 'date_precision': e['date_precision'], 'season': e['season'] or None, 'notes': note})
        if e['kind'] in ('clash', 'marker'):
            prec = int(e['precision_m']); won = WON.get(e['result']); hyp = (e['hypothesis_ids'] or '').split(';')[0].strip() or None
            disp = bool(e['dagger']); marker = e['kind'] == 'marker'
            S['Clashes'].add({'clash_id': e['id'], 'playback_id': PB, 'event_id': e['id'], 'kind': 'fight', 'won_by': won, 'result_method': 'stated' if won else None,
                              'result': ("The battle of the Trebia: the next section." if marker else (e['callout'] or e['name'])), 'ships': None,
                              'disputed': 'yes' if disp else None, 'other_reading': ('The sources or the scholars differ: see %s on the Hypotheses sheet.' % hyp) if (disp and hyp) else
                              ('The sources differ on details: see the event\'s notes.' if disp else None), 'other_source_ids': e['source_ids'] if disp else None, 'hypothesis_id': hyp,
                              'place': e['name'], 'lat': num(e['lat']), 'lon': num(e['lon']), 'coord_source': 'estimate' if (e['place_id'] or '').startswith(('PN-B-', 'PN-P-')) or not e['place_id'] else 'modern_map',
                              'coord_precision_m': prec, 'coordinate_basis': e['coord_basis'], 'coordinate_confidence': 'low' if prec >= 3000 or e['confidence'] == 'low' else 'medium',
                              'overall_confidence': 'low' if (disp or e['confidence'] == 'low') else 'medium', 'source_ids': e['source_ids'],
                              'notes': ('Sources with pages: %s.%s' % (e['sources'], ' Battle marker: the battle has its own playback (trebia).' if marker else '')), 'review_status': LOADED})
    n_cp = 0
    for e in E:
        if e['kind'] != 'control': continue
        g = gz(e['place_id']) if e['place_id'] else None
        cpid = 'PWP-2a-%s' % (e['place_id'][3:] if e['place_id'] else e['id'])
        if cpid not in S['Control places'].ids():
            S['Control places'].add({'cplace_id': cpid, 'playback_id': PB, 'name': latin(e['place_id']) or e['name'], 'place_id': e['place_id'] or None, 'kind': 'town',
                                     'lat': num(e['lat']), 'lon': num(e['lon']), 'coord_source': 'modern_map', 'coord_precision_m': int(e['precision_m']),
                                     'coordinate_basis': e['coord_basis'], 'coordinate_confidence': 'low' if (g and g['ident_status'] in ('disputed', 'unknown', 'probable')) else 'medium',
                                     'source_ids': (g['source_ids'] if g else None) or e['source_ids']}); n_cp += 1
        held = {'Saguntum at the start': 'ROM', 'New Carthage at the start': 'CAR', 'Clastidium at the start': 'ROM', 'Saguntum falls': 'CAR', "The Taurini's chief town taken": 'CAR',
                'Clastidium betrayed': 'CAR'}[e['name']]
        opening = e['id'].startswith('PWP-00')
        note = {'PWP-00j': "Saguntum was an independent town under Rome's protection (Polybius 3.15.5, 3.30.1), drawn on Rome's side until it falls.",
                'PWP-00k': 'A Roman store (Polybius 3.69.1).'}.get(e['id'])
        S['Control'].add({'control_id': e['id'], 'cplace_id': cpid, 'from': e['show'], 'held_by': held, 'basis': '%s. Sources: %s' % (e['name'], e['sources']),
                          'event_id': None if opening else e['id'], 'method': 'stated', 'confidence': 'medium', 'source_ids': e['source_ids'], 'notes': note, 'review_status': LOADED})
    # the Taurini's town before it falls: held by its own people
    for e in E:
        if e['id'] == 'PWP-26':
            S['Control'].add({'control_id': 'PWP-00l', 'cplace_id': 'PWP-2a-TAURINI-TOWN', 'from': '-0217-01-01', 'held_by': 'none', 'basis': "The Taurini's own town, held by no side of the war until it is stormed (Polybius 3.60.8-10).",
                              'event_id': None, 'method': 'stated', 'confidence': 'medium', 'source_ids': 'S196', 'notes': 'Opening state. Drawn as a place no side of the war holds.', 'review_status': LOADED})

    # ------------------------------------------------------------------ forces: units, assignments, tracks, positions, routes
    G = json.load(open(os.path.join(ROWS, 'pw-ch2-2a-routes-proposed.geojson'), encoding='utf-8'))['features']; gi = 0
    an = max(int(re.sub(r'\D', '', str(r[0].value)) or 0) for r in S['Assignments'].rows())
    for wbk in ('Revolutionary War.xlsx', 'U.S. Civil War.xlsx', 'World War I.xlsx', 'Philippine War.xlsx'):
        p = os.path.join(DIR, wbk)
        if not os.path.exists(p): continue
        o = openpyxl.load_workbook(p, read_only=True)
        if 'Assignments' in o.sheetnames:
            for r in o['Assignments'].iter_rows(min_row=2, values_only=True):
                if r[0]: an = max(an, int(re.sub(r'\D', '', str(r[0])) or 0))
    LABEL = {'T2a-HA': 'Hannibal', 'T2a-VA': 'Vaccaei', 'T2a-CP': 'Carpetani', 'T2a-IL': 'Ilergetes', 'T2a-HN': 'Hanno', 'T2a-HD': 'Hasdrubal', 'T2a-VO': 'Volcae',
             'T2a-AL': 'Allobroges', 'T2a-AG': 'Alpine tribes', 'T2a-PS': 'P. Scipio', 'T2a-RC': 'Roman horse', 'T2a-NU': 'Numidians', 'T2a-GS': 'Cn. Scipio', 'T2a-SE': 'Sempronius'}
    BRANCH = {'infantry': 'Infantry', 'cavalry': 'Cavalry', 'naval': 'Naval'}
    def place_desc(st):
        if st['place_id']:
            g = gz(st['place_id']); nm = latin(st['place_id'])
            if g:
                if st['place_id'].startswith(('PN-B-', 'PN-P-')): return '%s (%s)' % (nm, g['modern_name']) if nm else g['modern_name']
                return '%s (modern %s)' % (nm, g['modern_name']) if nm else g['modern_name']
        return st['coord_basis'].split(':')[0].split(';')[0][:120]
    for t, ss in tracks.items():
        f0 = ss[0]; uid = 'PW-' + t
        sids = list(dict.fromkeys(s for st in ss if st['tie'] for s in ids_in(EV[st['tie']]['source_ids'])))
        S['Units'].add({'unit_id': uid, 'unit_name': f0['force'], 'map_label': LABEL[t], 'side_id': SIDE[f0['side']], 'nation': NATION[f0['side']], 'branch': BRANCH[f0['branch']],
                        'echelon': 'Fleet' if f0['branch'] == 'naval' else 'Army', 'source_ids': '; '.join(sids), 'sourced?': 'yes',
                        'notes': 'One symbol for the force as the sources name it (the connection rule). Commander(s): %s. Size: %s.' % (f0['commander'], f0['size_label'])})
        an += 1
        S['Assignments'].add({'assign_id': 'A%d' % an, 'unit_id': uid, 'commander': f0['commander'], 'strength / equipment': f0['size_label'], 'valid_from': ss[0]['show'],
                              'valid_to': ss[-1]['show'], 'source_ids': '; '.join(sids), 'notes': 'Session 12 row (track %s).' % t})
        for i, st in enumerate(ss):
            r = S['Positions'].ws.max_row + 1
            own = ids_in(EV[st['tie']]['source_ids']) if st['tie'] else []
            cites = [s for pat, s in [(r'Lazenby', 'S226'), (r'Walbank', 'S225'), (r'Polybius', 'S196'), (r'Livy', 'S202')] if re.search(pat, st['note'] + ' ' + st['coord_basis'])]
            src = list(dict.fromkeys(own + cites + (['S186'] if 'Pleiades' in st['coord_basis'] or st['method'] == 'stated' else []))) or sids
            S['Positions'].add({'pos_id': st['pos_id'], 'campaign_id': CAMP, 'battle_id': None, 'unit_id': uid,
                                'unit_name': '=INDEX(Units!$B:$B,MATCH(D%d,Units!$A:$A,0))' % r, 'side': '=INDEX(Units!$D:$D,MATCH(D%d,Units!$A:$A,0))' % r,
                                'start_earliest': st['show'], 'start_latest': st['show'], 'end_earliest': st['show'], 'end_latest': st['show'],
                                'time_basis': "The playback's ordering inside the month or season the sources give (Lazenby's diary from the Rhone on); never printed as a day.",
                                'activity': st['note'], 'place_description': place_desc(st), 'geometry': 'point', 'lat': float(st['lat']), 'lon': float(st['lon']),
                                'coord_source': 'estimate' if (not st['place_id'] or st['place_id'].startswith(('PN-B-', 'PN-P-'))) else 'modern_map',
                                'coord_precision_m': int(st['precision_m']), 'coordinate_basis': st['coord_basis'], 'coordinate_confidence': st['confidence'],
                                'source_ids': '; '.join(src), 'position_method': st['method'], 'overall_confidence': st['confidence'],
                                'notes': ('Tied to %s.' % st['tie']) if st['tie'] else None, 'review_status': LOADED,
                                'map_link': '=IF(O%d="","",HYPERLINK("https://www.openstreetmap.org/?mlat="&O%d&"&mlon="&P%d&"#map=9/"&O%d&"/"&P%d,"Open map"))' % (r, r, r, r, r)})
            if i == 0 or (st['lat'], st['lon']) == (ss[i - 1]['lat'], ss[i - 1]['lon']): continue
            f = G[gi]; gi += 1
            assert f['properties']['track'] == t and f['properties']['to'] == st['place'], (t, st['place'], f['properties'])
            co = f['geometry']['coordinates']; kind = f['properties']['kind']
            S['Routes'].add({'route_id': 'RPW-%s' % st['pos_id'], 'campaign_id': CAMP, 'battle_id': None, 'unit_id': uid, 'kind': kind, 'from_pos_id': ss[i - 1]['pos_id'],
                             'to_pos_id': st['pos_id'], 'waypoints (lat, lon; ...)': '; '.join('%.5f, %.5f' % (q[1], q[0]) for q in co), 'source_ids': None, 'confidence': 'low', 'playback': 'yes',
                             'notes': '%s (Session 12). Not from a source: it only keeps the %s off the %s.' % (f['properties']['desc'], 'voyage' if kind == 'sea' else 'march', 'land' if kind == 'sea' else 'sea')})
        S['Tracks'].add({'playback_id': PB, 'track_id': t, 'unit_id': uid, 'rows': '; '.join(st['pos_id'] for st in ss), 'label': LABEL[t], 'echelon': 'army',
                         'hide_after_last_row': 'yes' if f0['side'] == 'IND' or t in ('T2a-RC', 'T2a-NU', 'T2a-HN') else None})
    assert gi == len(G), (gi, len(G))

    # ------------------------------------------------------------------ hypotheses decided on 2 Dec 2026
    H = [
        dict(hypothesis_id='PWH-45', question='When did Saguntum fall?', reading_a='a) Late autumn or early winter 219: Polybius 3.17 (eight months, the siege begun in spring), confirmed by 4.37.4 (Walbank p. 328); Lazenby p. 26 (attacked April or May 219).',
             reading_b='b) 218: Livy\'s own year; he notes the conflict himself (21.15, p. 38).', reading_c=None, adopted_reading='a) Late 219, printed "late 219".', adopted_because=SAID + ', decision 5: "Late 219".',
             confidence='medium', rows='PWP-25', source_ids='S196; S202; S199; S225; S226'),
        dict(hypothesis_id='PWH-46', question="How large was Hannibal's army on the march?",
             reading_a="a) Polybius: 90,000 foot and 12,000 horse at New Carthage (3.35.1); 50,000 and 9,000 over the Pyrenees (3.35.7); 38,000 and 8,000 across the Rhone (3.60.5); 20,000 and 6,000 in Italy, from Hannibal's own inscription at Lacinium (3.56.4).",
             reading_b="b) Walbank (p. 366): apart from the figures in Italy, hardly credible, though probably not invented; Lazenby (p. 33): \"if we are to believe Polybius\". Cincius Alimentus gave 80,000 foot and 10,000 horse at the start (Livy 21.38).",
             reading_c='c) Livy 21.38: writers give from 20,000 to 100,000 foot.', adopted_reading="Only the figures in Italy (the inscription) on the label; Polybius's earlier figures in the pane, as doubted.",
             adopted_because=SAID + ', decision 5: "agreed".', confidence='medium', rows='PW-T2a-HA', source_ids='S196; S202; S199; S225; S226'),
        dict(hypothesis_id='PWH-48', question='What do the "fifteen days" of the crossing of the Alps cover (Polybius 3.56.3; Livy 21.38)?',
             reading_a='a) Only the final pass, nine days up and six down: Lazenby pp. 46-47 (his diary has about 25 days from the foot of the ascent to the plain, pp. 275-277).',
             reading_b="b) The whole crossing, within a day to three of Polybius's own steps, which add up to 16-18 days (Walbank pp. 390-391, with De Sanctis's reconciliation).",
             reading_c='c) Uncertain; three to four weeks from the start of the ascent (Goldsworthy p. 166).', adopted_reading="a) Lazenby's: the playback shows the step dates and no fifteen-day count.",
             adopted_because=SAID + ', decision 5: "agreed, use Lazenby". 2a follows his route and diary.', confidence='low', rows='PWE-55; PWE-56; PWE-57', source_ids='S196; S202; S199; S225; S226'),
        dict(hypothesis_id='PWH-49', question='Where was the cavalry battle of the Ticinus fought?',
             reading_a="a) Near Lomello (Laumellum), between the Ticino and the Sesia: Walbank p. 399, from Polybius's day and a half west of the Ticinus with no second river (3.65.1-2); Lazenby p. 53.",
             reading_b="b) Near Victumulae (Livy 21.45.3); Paton's note puts Victumulae at Vigevano, on the right bank of the Ticino, with no argument.",
             reading_c='c) Not placed: Goldsworthy p. 169; the Hoyos Companion p. 300; O\'Connell pp. 108-109.', adopted_reading='a) Near Lomello, drawn inferred and low; Vigevano is a dagger.',
             adopted_because=SAID + ', decision 2: "go forward with recommendation".', confidence='low', rows='PWC-25; PN-B-TICINUS', source_ids='S186; S196; S202; S225; S226',
             alt_playback=PB, alt_kind='site', alt_readings='Vigevano (Paton): 45.3172, 8.8581'),
        dict(hypothesis_id='PWH-50', question="How did Sempronius's army reach Ariminum from Sicily in 218?",
             reading_a="a) By land, the men under oath to gather at Ariminum in forty days (Polybius 3.68.14); the forty days probably from Rhegium, so about sixty from Lilybaeum, there about mid-November (Walbank p. 396, after De Sanctis; Lazenby p. 55).",
             reading_b='b) By sea up the Adriatic (Livy 21.51, p. 77; Appian, Hann. 6, as Walbank cites him). Walbank: Livy may be right that the consul himself went by sea.',
             reading_c='c) Goldsworthy (pp. 173-174): distinctly possible that they went a fair distance by sea.', adopted_reading='a) By sea over the strait to Rhegium, then by land to Ariminum by about mid-November.',
             adopted_because=SAID + ', decision 5: "agreed".', confidence='low', rows='PW-T2a-SE; PWE-62', source_ids='S196; S202; S199; S225; S226'),
        dict(hypothesis_id='PWH-76', question='Where did the Olcades live, and where was their town (Althaea in Polybius, Cartala in Livy)?',
             reading_a='a) On the upper waters of the Guadiana, in La Mancha: Walbank p. 317; Lazenby p. 22 prefers it, since the campaign then leads into the march against the Vaccaei. The town is not located.',
             reading_b="b) Near New Carthage, with Althaea at Altea on the coast (Stephanus of Byzantium, as Lazenby p. 22 reports him; he sets it aside).",
             reading_c='c) "Beyond the Ebro" (Livy 21.5): Walbank calls it a glance at Livy\'s own Ebro treaty, not geography.',
             adopted_reading='a) The people\'s area on the upper Guadiana (Pleiades 265984 "Olcades?"), 40 km; Altea is a dagger.', adopted_because=SAID + ', decision 4: "Use Walbank and Lazenby\'s preference".',
             confidence='low', rows='PWE-44; PN-P-OLCADES', source_ids='S186; S196; S202; S225; S226', alt_playback=PB, alt_kind='site', alt_readings='Altea (Stephanus): 38.5989, -0.0514'),
    ]
    # the daggers' names on the map: short (the readings, with their heights, sources and notes, are in the hypothesis's own columns and the pane).
    # The points are unchanged. PWH-09 has one point: a dagger, not a line (SR-48).
    SHORT = {'PWH-07': 'Roquemaure: 44.05, 4.78 | Fourques: 43.690, 4.610',
             'PWH-08': 'Island at the Isere: 45.00, 4.88 | Island at the Durance (Torr): 43.950, 4.900',
             'PWH-09': 'Up the Drome (Penguin note): 44.750, 5.200',
             'PWH-10': 'Petit Mont-Cenis: 45.2107, 6.8655 | Mont-Cenis: 45.2603, 6.9008 | Savine-Coche: 45.215, 6.905 | Petit-Saint-Bernard: 45.681, 6.884 | '
                       'Montgenevre: 44.9308, 6.7233 | Traversette: 44.695, 7.063 | Croix or Agnel: 44.7722, 7.0211 | Larche: 44.420, 6.890'}
    for r in S['Hypotheses'].rows():
        hid = r[0].value
        if hid in SHORT:
            old = S['Hypotheses'].get(r, 'alt_readings')
            assert [q.split(':')[-1].strip() for q in SHORT[hid].split('|')] == [q.split(':')[-1].strip() for q in old.split('|')], (hid, old)   # same points, same order
            S['Hypotheses'].set(r, 'alt_readings', SHORT[hid])
        if hid == 'PWH-09': S['Hypotheses'].set(r, 'alt_kind', 'site')
    for h in H:
        h.update(status='Decided', decided_by='Morgan', decided_on=TODAY, reviewed_on=TODAY,
                 history='Proposed in Sessions 8 and 9 (step 1, 1 Dec 2026) or Session 12; the scholarship compared in claude/punic-wars-session12-decisions-2a.md; decided by Morgan on 2 Dec 2026; loaded in Session 12.')
        S['Hypotheses'].add({k: v for k, v in h.items() if v is not None})

    write_texts(S)
    wb.save(WAR); sw.save(SHARED); course()
    print('2a loaded: %d events, %d tracks, %d positions, %d routes, %d control places, %d hypotheses' % (len(E), len(tracks), len(steps), gi, n_cp, len(H)))


def write_texts(S):
    TERR = json.dumps({'extent': [-7.5, 33.0, 23.5, 46.5], 'zoom': 7, 'open_m': 300, 'smooth_m': 400, 'relief': 6, 'spots_from': 9.6, 'doubt': False,
                       'steps': [[0, 250, 1000], [6.5, 100, 500], [8.6, 50, 250], [10.2, 20, 100]],
                       'about': "Today's ground, from the Mapzen Terrain Tiles, read at tile zoom 7 and smoothed: not a survey of the ancient ground."})
    ABOUT = ["The events, the forces and who held what come from the Punic Wars workbook: Polybius (Book 3, W. R. Paton's translation), Livy (Book 21, Aubrey de Selincourt's translation), F. W. Walbank's Historical Commentary on Polybius, J. F. Lazenby's Hannibal's War (1978) and Adrian Goldsworthy's The Punic Wars (2000). Each item in the pane names its sources.",
             "Dates are printed as closely as the sources give them: a year, a season or a month. Inside them the order of events is the playback's, following Lazenby's diary of the march from the Rhone on; he says himself that its days are arbitrary. Roman calendar, not converted.",
             "The route over the Alps is J. F. Lazenby's (Hannibal's War, pp. 35-47): the Rhone crossed at Beaucaire-Tarascon, the Island at the Aygues, up the Rhone and the Isere, across by the Gorges de la Bourne, the ambush between Pontcharra and La Rochette, up the Arc to the Col du Clapier and down to Susa. No ancient source names the pass. A dagger (†) marks each other reading; the Hypotheses sheet gives them all.",
             "Each force is one symbol, labelled by its commander or by its people. Peoples who fought for themselves (the Gauls of the Rhone and the Alps, the tribes of Spain) are a black triangle. A route between two places is drawn straight unless a straight line would cross land or sea; no source gives these routes, so they are inferred and low.",
             "The map is a WarMapper reconstruction of the Mediterranean, not a period map. Names are the ancient ones, with today's beneath when zoomed in (Map options > Place names)."]
    a, b = '-0220-01-01', '-0217-12-22'
    S['Playbacks'].add({'playback_id': PB, 'battle_file_id': 'pw2-hannibal-march-221-218-bce', 'campaign_id': CAMP, 'record_battles': None, 'title': "Hannibal's march, 221 to 218 BCE",
                        'subtitle': 'Spain, the Ebro, the Pyrenees, the Rhone, the Alps, the Po; Scipio at the Rhone; the Ticinus', 'time_unit': 'day', 'time_zero': a, 'time_start': a, 'time_end': b,
                        'calendar_first': a, 'days_numbered': 'no', 'origin_lat': 41.5, 'origin_lon': 3.5, 'west': -7.0, 'south': 36.5, 'east': 13.5, 'north': 46.3,
                        'opening_label': 'Spain, 221 BCE',
                        'opening_text': "Spain, 221 BCE. Carthage holds the south and east of Spain from New Carthage (modern Cartagena); Saguntum (Sagunto), further north, is under Rome's protection. The army in Spain has just chosen Hannibal, son of Hamilcar Barca, as its general. Press play: the map runs in six legs, slower while a force is on the move; each leg ends with a short stop.",
                        'calendar_note': 'Years, seasons and months as the sources give them; Roman calendar, not converted', 'date_precision': 'month'})
    sets = [('based_on', '["orientation", "world-maps", "ancient", "punic-wars"]'), ('page_title', "Hannibal's march, 221 to 218 BCE"), ('clock_title', 'Second Punic War'),
            ('bases.1.id', 'rgn'), ('bases.1.label', 'The Mediterranean, 264-146 BCE'), ('bases.1.short', 'Region'), ('bases.1.recon', 'med-ancient'), ('bases.1.terrain', TERR),
            ('bases.2.use', 'current'), ('bases.2.id', 'mod'), ('orientation.flags.sides', '{"ROM": "pennant-red", "CAR": "pennant-purple", "IND": "pennant-black"}'),
            ('about', json.dumps(ABOUT)), ('orientation.legs.day_seconds', 0.02)]
    for k, v in sets:
        S['Playback settings'].add({'playback_id': PB, 'setting': k, 'value': v, 'why': {
            'bases.1.terrain': 'Relief at tile zoom 7 under orientations and campaigns (Morgan, 30 Nov 2026, Session 2).',
            'orientation.legs.day_seconds': 'About a month in about half a second while no force moves; while forces move the on-screen pace sets the clock (SR-32), so the march plays slowly.'}.get(k)})
    for n, s in (('Rome', 'Roman'), ('Carthage', 'Carthaginian'), ('Independent peoples', 'Independent')): S['Nations'].add({'playback_id': PB, 'name': n, 'short': s})
    for x in read('pw-ch2-2a-legs-proposed.csv'):
        S['Summaries'].add({'playback_id': PB, 'kind': 'leg', 'from': x['from'], 'to': x['to'], 'title': x['title'], 'text': x['opening_callout'], 'source_ids': None, 'how written': WRITTEN})
    S['Summaries'].add({'playback_id': PB, 'kind': 'end', 'from': b, 'to': b, 'title': 'Where things stood in December 218 BCE', 'how written': WRITTEN, 'source_ids': 'S196; S202; S225; S226',
        'text': "Hannibal has crossed from New Carthage to the Po in five months. He came down into Italy with, by his own count, 20,000 foot and 6,000 horse. He has stormed the Taurini's town, beaten the Roman cavalry at the Ticinus and taken Clastidium (modern Casteggio) with its stores. "
                "Both consuls now face him: Scipio, wounded, in camp on the hills by the Trebia, and Sempronius, whose army has come up from Sicily. In Spain Gnaeus Scipio has landed at Emporiae, beaten Hanno at Cissa and holds the coast to the Ebro.",
        'bridge': "Sempronius, eager to fight before his year of office runs out, is drawn across the river by Hannibal's Numidians at dawn in the snow (Polybius 3.70-72; Livy 21.53-54). Next: the Battle of the Trebia."})
    # the Aegates now leads to 2a: its bridge loses "not built yet"
    for r in S['Summaries'].rows():
        if S['Summaries'].get(r, 'playback_id') == 'aegates' and S['Summaries'].get(r, 'kind') == 'end':
            br = S['Summaries'].get(r, 'bridge')
            S['Summaries'].set(r, 'bridge', br.replace("The First Punic War is over. The Second Punic War is not built yet. Next: back to the Punic Wars course page.",
                                                      "The First Punic War is over. Twenty years later Hannibal, son of Hamilcar Barca, is chosen to command Carthage's army in Spain (Polybius 3.13). Next: Hannibal's march, 221 to 218 BCE."))
            assert 'Next: Hannibal' in S['Summaries'].get(r, 'bridge')
    for r in S['Next links'].rows():
        if r[0].value == 'NPW07':
            S['Next links'].set(r, 'to_playback', PB); S['Next links'].set(r, 'label', "Hannibal's march, 221 to 218 BCE"); S['Next links'].set(r, 'back_label', 'Battle of the Aegates Islands')
            S['Next links'].set(r, 'notes', 'Chapter 1 to Chapter 2 (Session 7; changed in Session 12, 2 Dec 2026, when 2a was built).')
    S['Next links'].add({'link_id': 'NPW12', 'from_playback': PB, 'to_playback': 'trebia', 'label': 'Battle of the Trebia', 'back_label': "Hannibal's march, 221 to 218 BCE", 'chapter': 'punic-2',
                         'notes': 'Chapter 2 (Session 12, 2 Dec 2026).'})


def course():
    c = json.load(open(COURSE, encoding='utf-8')); sec = c['sections'][0]
    p = next(x for x in sec['playbacks'] if x['id'] == PB); p.update(playback=PB, title="Hannibal's march, 221 to 218 BCE", dates='221 to December 218 BCE')
    ch = next(x for x in sec['chapters'] if x['id'] == 'punic-2')
    ch['about'] = "Nine sections, read in order: Hannibal's march, four land battles and the campaigns between them. Hannibal's march and the four battles are built; the other four campaigns are not built yet."
    open(COURSE, 'w', encoding='utf-8').write(json.dumps(c, ensure_ascii=False, indent=1))


if __name__ == '__main__':
    main()
