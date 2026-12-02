"""Punic Wars, Session 13 step 2 (2 Dec 2026, Opus): load section 3a, the consuls' war (early 149 to spring 147 BCE), and chain it into the course.

  python3 -I pipeline/punic_ch3_session13_rows_2026_12_02.py        first: regenerate the rows into pipeline/punic_ch3_session13_rows/
  python3 -I pipeline/punic_ch3_session13_load_3a_2026_12_02.py     then this, once (it stops if its rows are loaded)

The rows are Session 13's list (claude/punic-wars-session13-events.md, section 3), approved by Morgan "as written" on 2 Dec 2026
(claude/punic-wars-session13-approval.md), placed by the rows script. Like Session 12's loader, it changes no fact: it lays the rows out the way the
sheets want them. Two ids are new beyond the list: PWP-56 (Utica's change of hands, which the list gives as an event, PWE-103) and B8-3a, the siege
marker that ends the section (as B4-2a ends 2a). Session 13's 3b ids PWP-53 to 55 were not used by the siege (Session 14), so PWP-56 is clear of them.

It writes:
  Punic Wars.xlsx        Campaigns (PUN3-A), Units, Assignments, Tracks, Positions, Routes, Events, Clashes, Control places, Control,
                         Hypotheses (PWH-77, 78, 80, 81, 82, 83, 91, 94; PWH-12's rows), Gaps (PWG-29, 41 new; PWG-30, 40 updated), Summaries (3a's legs
                         and end; Zama's bridge), Playbacks, Playback settings, Nations, Next links (NPW11 now leads Zama to 3a; NPW14 from 3a to the siege).
  Sources and notes.xlsx Gazetteer (6 places), Name forms, Sources (S235 Florus, S236 Orosius, S237 the Periochae in Latin; notes on S203, S216, S229).
  courses/punic-wars/course.json   3a built.
"""
import csv, json, os, re, sys
import openpyxl

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from punic_ch1_session7_2026_12_01 import Sheet, ids_in, num

ROWS = os.path.join(HERE, 'punic_ch3_session13_rows')
DIR = os.path.join(ROOT, 'data', 'WarMapper battle data')
WAR = os.path.join(DIR, 'Punic Wars.xlsx'); SHARED = os.path.join(DIR, 'Sources and notes.xlsx')
COURSE = os.path.join(ROOT, 'courses', 'punic-wars', 'course.json')
PB, CAMP = 'pw3-war-declared', 'PUN3-A'
TITLE = 'The Third Punic War: war declared, 149 to 147 BCE'
SIDE = {'ROM': 'PUN-ROM', 'CAR': 'PUN-CAR'}
NATION = {'ROM': 'Rome', 'CAR': 'Carthage'}
TODAY = '2026-12-02'
LOADED = 'Listed in Session 13 step 1 and approved by Morgan "as written" (2 Dec 2026); placed and loaded by Claude (Opus 5.5) in Session 13 step 2, 2 Dec 2026'
WRITTEN = 'Written by Claude (Opus 5.5) from the loaded rows, 2 Dec 2026 (Session 13 step 2); not yet reviewed by Morgan'
SAID = 'Morgan, 2 Dec 2026 (claude/punic-wars-session13-approval.md: the list approved "as written", hypotheses as proposed)'
APP, POLY, ZON, PERL, PER, FLOR, OROS, GOLD, HOY, PLE = 'S203', 'S196', 'S216', 'S237', 'S229', 'S235', 'S236', 'S199', 'S201', 'S186'


def read(name): return list(csv.DictReader(open(os.path.join(ROWS, name), newline='', encoding='utf-8')))


def main():
    wb = openpyxl.load_workbook(WAR); sw = openpyxl.load_workbook(SHARED)
    S = {n: Sheet(wb, n) for n in ('Campaigns', 'Units', 'Assignments', 'Tracks', 'Positions', 'Routes', 'Events', 'Clashes', 'Control places', 'Control',
                                  'Hypotheses', 'Gaps', 'Summaries', 'Playbacks', 'Playback settings', 'Nations', 'Next links')}
    gaz, forms, src = Sheet(sw, 'Gazetteer'), Sheet(sw, 'Name forms'), Sheet(sw, 'Sources')
    assert 'PWE-103' not in S['Events'].ids(), 'section 3a is already loaded'
    for i in ('S235', 'S236', 'S237'): assert i not in src.ids(), i

    # ------------------------------------------------------------------ sources
    src.add({'source_id': FLOR, 'title': 'Florus, Epitome of Roman History, trans. E. S. Forster', 'author': 'L. Annaeus Florus; E. S. Forster (translator)', 'date': '2nd c. CE; translation 1929',
             'type': 'Ancient author (translation)', 'citation': 'Florus, Epitome, trans. E. S. Forster (Loeb Classical Library, 1929), on LacusCurtius; cited by book and chapter (1.31 = II.15) and Loeb page',
             'page verified?': 'yes: the LacusCurtius transcription carries the Loeb pages (1.31 on pp. 137-141)', 'url': 'https://penelope.uchicago.edu/Thayer/E/Roman/Texts/Florus/Epitome/1I*.html',
             'rights': 'Public domain (LacusCurtius: the 1929 translation, copyright not renewed).', 'notes': 'Read on the page in Session 13 step 2 (2 Dec 2026): 1.31, the Third Punic War, in full. '
             'Used for: the surrendered fleet burnt within sight of the city (1.31.7; PWH-78); 36,000 men surrendering with Hasdrubal; the city burning for seventeen days (1.31.18; PWH-92).',
             'used_for': 'Punic Wars, section 3a (Session 13 step 2)', 'kind': 'ancient author', 'war': 'PUN', 'rights_status': 'public domain', 'may_host': 'yes (the text)', 'rights_checked': TODAY,
             'site': 'penelope.uchicago.edu'})
    src.add({'source_id': OROS, 'title': 'Orosius, Historiae adversus paganos, Book 4 (Latin)', 'author': 'Paulus Orosius', 'date': 'c. 417 CE; text ed. C. Zangemeister (1889)',
             'type': 'Ancient author (original language)', 'citation': 'Orosius 4.22-23, Latin text as given by The Latin Library (Zangemeister\'s edition); cited by book, chapter and section',
             'page verified?': 'n/a (cited by section)', 'url': 'https://www.thelatinlibrary.com/orosius/orosius4.shtml', 'rights': 'Public domain (the ancient text; the 1889 edition).',
             'notes': 'Read on the page in Session 13 step 2 (2 Dec 2026): 4.22 and 4.23 in full, in Latin; no English translation used. Used for: the consuls and Scipio at Africanus\'s old camp near Utica (4.22.1); '
             'arms and ships demanded (4.22.2); ten miles from the sea (4.22.3); Manilius takes and sacks a town Tezaga, 12,000 killed and 6,000 taken (4.22.8: not on the map, PWG-41); 25,000 women and 30,000 men '
             'surrender and the city burns seventeen days (4.23.3, 4.23.5).', 'used_for': 'Punic Wars, section 3a (Session 13 step 2)', 'kind': 'ancient author', 'war': 'PUN',
             'rights_status': 'public domain', 'may_host': 'yes (the text)', 'rights_checked': TODAY, 'site': 'thelatinlibrary.com'})
    src.add({'source_id': PERL, 'title': 'Livy, Periochae 49-51 (Latin)', 'author': 'Livy (ancient summaries of his lost books)', 'date': 'Ancient summaries',
             'type': 'Ancient author (original language)', 'citation': 'Livy, Periochae 49, 50 and 51, Latin text as given by The Latin Library; cited by book',
             'page verified?': 'n/a (cited by book)', 'url': 'https://www.thelatinlibrary.com/livy/liv.per49.shtml', 'rights': 'Public domain (the ancient text).',
             'notes': "Read on the page in Session 13 step 2 (2 Dec 2026): books 49, 50 and 51 in full, in Latin. The Latin of S229's English (Lendering, in copyright). Used for: Utica's surrender before the fleet sailed; "
             "300 hostages; ten miles from the sea; two tribunes rescued by Scipio at a neglected stretch of wall; a fort relieved by night; the camp saved; two cohorts brought off from the pass (49); Masinissa's death past 90; "
             "Phameas won over; Scipio consul under age; Manilius takes several towns round Carthage (50: not on the map, PWG-41); the city's circuit, 23 miles (51).",
             'used_for': 'Punic Wars, section 3a (Session 13 step 2)', 'kind': 'ancient author', 'war': 'PUN', 'rights_status': 'public domain', 'may_host': 'yes (the text)',
             'rights_checked': TODAY, 'site': 'thelatinlibrary.com'})
    NOTE = {APP: ' Session 13 step 2, 2 Dec 2026: sections 74-117 read in full for section 3a (Perseus, White), with the Greek of section 94, where White prints "Saxo" and the Greek has Thapsos.',
            ZON: ' Session 13 step 2, 2 Dec 2026: Zonaras 9.26-29 (Dio, fragments of Book 21: Loeb vol. II pp. 367-393) read on the page on LacusCurtius for section 3a.',
            PER: ' Session 13 step 2, 2 Dec 2026: books 49 and 50 checked in the Latin (S237) for section 3a; Lendering\'s English was not reopened.'}
    for r in src.rows():
        if r[0].value in NOTE: src.set(r, 'notes', (src.get(r, 'notes') or '') + NOTE[r[0].value])
        if r[0].value == APP: src.set(r, 'used_for', (src.get(r, 'used_for') or '') + '; section 3a (Session 13 step 2)')
        if r[0].value == ZON: src.set(r, 'used_for', (src.get(r, 'used_for') or '') + '; section 3a (Session 13 step 2)')

    # ------------------------------------------------------------------ the names index
    FORMS = {'PN-ACHOLLA': [('Acholla', 'Latin', 'main'), ('Acholle', 'Greek', 'alt')], 'PN-THAPSUS': [('Thapsus', 'Latin', 'main'), ('Thapsos', 'Greek', 'alt')],
             'PN-LEPTIS-MINOR': [('Leptis', 'Latin', 'main'), ('Leptis Minor', 'Latin', 'later')], 'PN-NEAPOLIS-AFR': [('Neapolis', 'Latin', 'main')],
             'PN-B-NEPHERIS': [('Nepheris', 'Latin', 'main')], 'PN-HIPPAGRETA': [('Hippagreta', 'Greek', 'main')]}
    FSRC = {'PN-ACHOLLA': 'S186; S203', 'PN-THAPSUS': 'S186; S203', 'PN-LEPTIS-MINOR': 'S186; S203', 'PN-NEAPOLIS-AFR': 'S186; S216', 'PN-B-NEPHERIS': 'S186; S203', 'PN-HIPPAGRETA': 'S186; S203'}
    have = gaz.ids()
    for r in read('pw-ch3-3a-gazetteer-proposed.csv'):
        pid = r['place_id']; assert pid not in have, pid
        gaz.add({'place_id': pid, 'kind': r['kind'], 'lat': float(r['lat']), 'lon': float(r['lon']), 'precision_m': int(r['precision_m']), 'ident_status': r['ident_status'],
                 'modern_name': r['modern_name'], 'modern_country': r['modern_country'], 'pleiades_id': r['pleiades_id'] or None, 'source_ids': FSRC[pid],
                 'ident_source_ids': 'S186', 'hypothesis_ids': 'PWH-12' if pid == 'PN-B-NEPHERIS' else None, 'review_status': 'open: see Hypotheses' if pid == 'PN-B-NEPHERIS' else 'one source (Pleiades)',
                 'point_set_by': 'Pleiades representative point (S186), read 2 Dec 2026' if r['pleiades_id'] else 'The Nepheris point (Pleiades 315094), 5 km circle',
                 'notes': r['basis'] + '. Added in Session 13 step 2 (2 Dec 2026).'})
    gaz.add({'place_id': 'PN-HIPPAGRETA', 'kind': 'city', 'lat': 37.285, 'lon': 9.85, 'precision_m': 10000, 'ident_status': 'disputed',
             'modern_name': 'Bizerte (doubtful)', 'modern_country': 'Tunisia',
             'modern_note': "Appian's town; read as Bizerte (Hippo Diarrhytus) by Le Bohec, rated low. Appian puts it between Carthage and Utica, and Pleiades does not locate it.",
             'pleiades_id': '430364951', 'source_ids': 'S186; S201; S203', 'ident_source_ids': 'S201', 'hypothesis_ids': 'PWH-81', 'review_status': 'open: see Hypotheses',
             'point_set_by': "Decided by Morgan on 2 Dec 2026 (PWH-81 a): Bizerte, low; the point is on the regional map's land at Bizerte, 1.6 km from Hippo Diarrhytus's",
             'notes': "A row of its own, not a form of Hippo Diarrhytus, so that the label at Bizerte on the other maps is unchanged. Added in Session 13 step 2 (2 Dec 2026)."})
    for pid, fl in FORMS.items():
        for name, lang, k in fl: forms.add({'place_id': pid, 'name': name, 'language': lang, 'kind': k, 'source_ids': FSRC[pid]})

    def gz(pid):
        for x in gaz.rows():
            if x[0].value == pid: return {h: x[i].value for i, h in enumerate(gaz.h)}
    def latin(pid):
        for x in forms.rows():
            if x[0].value == pid and forms.get(x, 'kind') == 'main': return forms.get(x, 'name')

    # ------------------------------------------------------------------ the campaign
    S['Campaigns'].add({'campaign_id': CAMP, 'war_id': 'PUN', 'name': "Third Punic War, 3a: the consuls' war, 149 to 147 BCE", 'start_date': '-0148-01-01', 'end_date': '-0146-04-10',
                        'notes': 'Part of PUN3 (the Third Punic War). One campaign per section, as Chapters 1 and 2. Ends where the siege (3b) begins.'})

    # ------------------------------------------------------------------ events, clashes, control
    E = read('pw-ch3-3a-events-proposed.csv'); EV = {e['id']: e for e in E}
    steps = read('pw-ch3-3a-steps-proposed.csv')
    tracks = {}
    for st in steps: tracks.setdefault(st['track'], []).append(st)
    pos_of = {}
    for t, ss in tracks.items():
        for n, st in enumerate(ss, 1):
            st['pos_id'] = '%s-%02d' % (t, n)
            if st['tie'] and EV[st['tie']]['kind'] in ('clash', 'marker', 'control'): pos_of.setdefault(st['tie'], []).append(st['pos_id'])
    for e in E:
        if e['id'].startswith('PWP-00'): continue
        note = 'Sources with pages: %s.' % e['sources']
        if e['dagger']: note += ' The sources or the scholars differ (†).'
        if e['hypothesis_ids']: note += ' See %s.' % e['hypothesis_ids']
        if e['drawn'].startswith('no'): note += ' Callout only: no symbol on the map.'
        note += " Date shown as the sources give it (%s); the day is the playback's ordering inside it, never printed. Roman calendar, not converted." % (e['season'] or e['date_precision'])
        S['Events'].add({'event_id': e['id'], 'campaign_id': CAMP, 'battle_id': None, 'time_earliest': e['earliest'], 'time_latest': e['latest'], 'name': e['name'],
                         'summary': e['callout'] or e['name'], 'pos_ids': '; '.join(pos_of.get(e['id'], [])) or None, 'source_ids': e['source_ids'], 'timeline': 'name',
                         'playback_at': e['show'], 'date_precision': e['date_precision'], 'season': e['season'] or None, 'notes': note})
        if e['kind'] in ('clash', 'marker'):
            prec = int(e['precision_m']); won = e['result'] or None; hyp = (e['hypothesis_ids'] or '').split(';')[0].strip() or None
            disp = bool(e['dagger']); marker = e['kind'] == 'marker'
            notes = 'Sources with pages: %s.' % e['sources']
            if e['ships']: notes += ' A sea fight: the ship mark is drawn in the colour of the side that won.'
            if marker: notes += ' Battle marker: the siege has its own playback (carthage-siege), the next section.'
            S['Clashes'].add({'clash_id': e['id'], 'playback_id': PB, 'event_id': e['id'], 'kind': 'fight', 'won_by': won, 'result_method': 'stated' if won else None,
                              'result': ('The Siege of Carthage: the next section.' if marker else (e['callout'] or e['name'])), 'ships': e['ships'] or None,
                              'disputed': 'yes' if disp else None, 'other_reading': ('The sources or the scholars differ: see %s on the Hypotheses sheet.' % hyp) if (disp and hyp) else
                              ('The sources differ on details: see the event\'s notes.' if disp else None), 'other_source_ids': e['source_ids'] if disp else None, 'hypothesis_id': hyp,
                              'place': e['name'], 'lat': num(e['lat']), 'lon': num(e['lon']), 'coord_source': 'estimate' if (e['place_id'] or '').startswith(('PN-B-', 'PN-P-', 'PN-HIPPAGRETA')) or not e['place_id'] else 'modern_map',
                              'coord_precision_m': prec, 'coordinate_basis': e['coord_basis'], 'coordinate_confidence': 'low' if prec >= 3000 or e['confidence'] == 'low' else 'medium',
                              'overall_confidence': 'low' if (disp or e['confidence'] == 'low') else 'medium', 'source_ids': e['source_ids'], 'notes': notes, 'review_status': LOADED})
    n_cp = 0
    for e in E:
        if e['kind'] != 'control': continue
        g = gz(e['place_id']) if e['place_id'] else None
        cpid = 'PWP-3a-%s' % e['place_id'][3:]
        if cpid not in S['Control places'].ids():
            S['Control places'].add({'cplace_id': cpid, 'playback_id': PB, 'name': latin(e['place_id']) or e['name'], 'place_id': e['place_id'], 'kind': 'town',
                                     'lat': num(e['lat']), 'lon': num(e['lon']), 'coord_source': 'modern_map' if g and g['ident_status'] == 'certain' else 'estimate', 'coord_precision_m': int(e['precision_m']),
                                     'coordinate_basis': e['coord_basis'], 'coordinate_confidence': 'low' if (g and g['ident_status'] in ('disputed', 'unknown', 'probable')) else 'medium',
                                     'source_ids': (g['source_ids'] if g else None) or e['source_ids']}); n_cp += 1
        cn = [x for x in read('pw-ch3-3a-control-proposed.csv') if x['control_id'] == e['id']][0]
        opening = e['id'].startswith('PWP-00')
        S['Control'].add({'control_id': e['id'], 'cplace_id': cpid, 'from': e['show'], 'held_by': cn['held_by'], 'basis': '%s. Sources: %s' % (e['name'], e['sources']),
                          'event_id': None if opening else e['id'], 'method': 'inferred' if e['id'] == 'PWP-00v' else 'stated',
                          'confidence': 'low' if e['place_id'] in ('PN-HIPPAGRETA', 'PN-B-NEPHERIS') or e['dagger'] or e['id'] == 'PWP-00v' else 'medium', 'source_ids': e['source_ids'],
                          'notes': ('Opening state. ' if opening else '') + (cn['note'] or ''), 'review_status': LOADED})

    # ------------------------------------------------------------------ forces: units, assignments, tracks, positions, routes
    G = json.load(open(os.path.join(ROWS, 'pw-ch3-3a-routes-proposed.geojson'), encoding='utf-8'))['features']; gi = 0
    an = 0
    for wbk in ('Punic Wars.xlsx', 'Revolutionary War.xlsx', 'U.S. Civil War.xlsx', 'World War I.xlsx', 'Philippine War.xlsx'):
        o = wb if wbk == 'Punic Wars.xlsx' else openpyxl.load_workbook(os.path.join(DIR, wbk), read_only=True)
        if 'Assignments' in o.sheetnames:
            for r in o['Assignments'].iter_rows(min_row=2, values_only=True):
                if r[0]: an = max(an, int(re.sub(r'\D', '', str(r[0])) or 0))
    LABEL = {'T3a-MA': 'Manilius', 'T3a-CE': 'Censorinus', 'T3a-FL': 'Roman fleet', 'T3a-PI': 'Piso', 'T3a-SC': 'Scipio', 'T3a-GU': 'Numidians (Gulussa)',
             'T3a-HA': 'Hasdrubal', 'T3a-PH': 'Phameas', 'T3a-BI': 'Bithya'}
    BRANCH = {'infantry': 'Infantry', 'cavalry': 'Cavalry', 'naval': 'Naval'}
    def place_desc(st):
        if st['place_id']:
            g = gz(st['place_id']); nm = latin(st['place_id'])
            if g and st['place_id'] != 'PN-HIPPAGRETA':
                if st['place_id'].startswith(('PN-B-', 'PN-P-')): return '%s (%s)' % (nm, g['modern_name']) if nm else g['modern_name']
                return '%s (modern %s)' % (nm, g['modern_name']) if nm else g['modern_name']
        return SHORT[st['place']]
    for t, ss in tracks.items():
        f0 = ss[0]; uid = 'PW-' + t
        sids = list(dict.fromkeys(s for st in ss if st['tie'] for s in ids_in(EV[st['tie']]['source_ids'])))
        S['Units'].add({'unit_id': uid, 'unit_name': f0['force'], 'map_label': LABEL[t], 'side_id': SIDE[f0['side']], 'nation': NATION[f0['side']], 'branch': BRANCH[f0['branch']],
                        'echelon': 'Fleet' if f0['branch'] == 'naval' else 'Army', 'source_ids': '; '.join(sids), 'sourced?': 'yes',
                        'notes': 'One symbol for the force as the sources name it (the connection rule). Commander(s): %s. Size: %s.' % (f0['commander'], f0['size_label'])})
        an += 1
        S['Assignments'].add({'assign_id': 'A%d' % an, 'unit_id': uid, 'commander': f0['commander'], 'strength / equipment': f0['size_label'], 'valid_from': ss[0]['show'],
                              'valid_to': ss[-1]['show'], 'source_ids': '; '.join(sids), 'notes': 'Session 13 step 2 row (track %s).' % t})
        for i, st in enumerate(ss):
            r = S['Positions'].ws.max_row + 1
            own = ids_in(EV[st['tie']]['source_ids']) if st['tie'] else []
            cites = [s for pat, s in [(r'Appian', APP), (r'Zonaras', ZON), (r'Orosius', OROS), (r'Polybius', POLY), (r'Goldsworthy', GOLD), (r'Le Bohec|Hoyos', HOY), (r'Pleiades', PLE)]
                     if re.search(pat, st['note'] + ' ' + st['coord_basis'])]
            srcs = list(dict.fromkeys(own + cites)) or sids
            S['Positions'].add({'pos_id': st['pos_id'], 'campaign_id': CAMP, 'battle_id': None, 'unit_id': uid,
                                'unit_name': '=INDEX(Units!$B:$B,MATCH(D%d,Units!$A:$A,0))' % r, 'side': '=INDEX(Units!$D:$D,MATCH(D%d,Units!$A:$A,0))' % r,
                                'start_earliest': st['show'], 'start_latest': st['show'], 'end_earliest': st['show'], 'end_latest': st['show'],
                                'time_basis': "The playback's ordering inside the season or year the sources give; never printed as a day.",
                                'activity': st['note'], 'place_description': place_desc(st), 'geometry': 'point', 'lat': float(st['lat']), 'lon': float(st['lon']),
                                'coord_source': 'estimate' if (not st['place_id'] or st['place_id'].startswith(('PN-B-', 'PN-P-')) or st['method'] == 'inferred') else 'modern_map',
                                'coord_precision_m': int(st['precision_m']), 'coordinate_basis': st['coord_basis'], 'coordinate_confidence': st['confidence'],
                                'source_ids': '; '.join(srcs), 'position_method': st['method'], 'overall_confidence': st['confidence'],
                                'notes': ('Tied to %s.' % st['tie']) if st['tie'] else None, 'review_status': LOADED,
                                'map_link': '=IF(O%d="","",HYPERLINK("https://www.openstreetmap.org/?mlat="&O%d&"&mlon="&P%d&"#map=9/"&O%d&"/"&P%d,"Open map"))' % (r, r, r, r, r)})
            if i == 0 or (st['lat'], st['lon']) == (ss[i - 1]['lat'], ss[i - 1]['lon']): continue
            f = G[gi]; gi += 1
            assert f['properties']['track'] == t and f['properties']['to'] == st['place'], (t, st['place'], f['properties'])
            co = f['geometry']['coordinates']; kind = f['properties']['kind']
            S['Routes'].add({'route_id': 'RPW-%s' % st['pos_id'], 'campaign_id': CAMP, 'battle_id': None, 'unit_id': uid, 'kind': kind, 'from_pos_id': ss[i - 1]['pos_id'],
                             'to_pos_id': st['pos_id'], 'waypoints (lat, lon; ...)': '; '.join('%.5f, %.5f' % (q[1], q[0]) for q in co), 'source_ids': None, 'confidence': 'low', 'playback': 'yes',
                             'notes': '%s (Session 13 step 2). Not from a source: it only keeps the %s off the %s.' % (f['properties']['desc'], 'voyage' if kind == 'sea' else 'march', 'land' if kind == 'sea' else 'water')})
        S['Tracks'].add({'playback_id': PB, 'track_id': t, 'unit_id': uid, 'rows': '; '.join(st['pos_id'] for st in ss), 'label': LABEL[t], 'echelon': 'army',
                         'hide_after_last_row': 'yes' if f0['hide_after_last_row'] == 'yes' else None})
    assert gi == len(G), (gi, len(G))

    # ------------------------------------------------------------------ hypotheses (Session 13 section 7, approved as proposed)
    H = [
        dict(hypothesis_id='PWH-77', question='How large was the Roman army of 149?',
             reading_a='a) 80,000 foot and about 4,000 horse, in 50 quinqueremes and 100 hemioliae with open boats and transports (Appian 75).',
             reading_b='b) Four legions with allies, perhaps 40,000 to 50,000 men (Goldsworthy p. 340, after Brunt).', reading_c='c) About 20,000 legionaries and 4,000 horse, with allies some 50,000 (Le Bohec, Hoyos Companion p. 436).',
             adopted_reading="Appian's figures in the pane; the modern estimate in the callout. The label gives no figure.", confidence='low', rows='PWE-104; PW-T3a-MA; PW-T3a-CE', source_ids='S203; S199; S201'),
        dict(hypothesis_id='PWH-78', question="Did Carthage give up, or lose, warships in 149?",
             reading_a="a) Burnt at Utica (Le Bohec, Hoyos Companion p. 438, who gives no source). Florus 1.31.7 has the surrendered fleet burnt within sight of the city, without naming the place.",
             reading_b='b) Ships demanded with the arms: triremes (Zonaras 9.26), ships (Orosius 4.22.2).', reading_c='c) Carthage had none to give: its envoys say so (Appian 79, 82).',
             adopted_reading='Not drawn; the pane gives the three readings.', confidence='low', rows='PWE-107', source_ids='S203; S216; S235; S236; S201'),
        dict(hypothesis_id='PWH-80', question='Where were the Roman camps of 149?',
             reading_a="a) Censorinus by the lake under the walls, then by the sea; Manilius on the isthmus (Appian 97, 99).",
             reading_b='b) Censorinus first south, toward Kheredine, then east by the sea; Manilius north-west, beyond Sidi Daoud (Le Bohec, Hoyos Companion p. 439).', reading_c=None,
             adopted_reading="a) Appian's description, each camp a point rated low; Manilius's drawn by the camp of 147 (the siege's row PW-CA01).", confidence='low',
             rows='PWE-113; PW-T3a-MA; PW-T3a-CE', source_ids='S203; S201'),
        dict(hypothesis_id='PWH-81', question='Where was Hippagreta, which Piso besieged in 148?',
             reading_a="a) Bizerte (Hippo Diarrhytus): Le Bohec, Hoyos Companion p. 439.", reading_b="b) Not known: Appian 110 puts it between Carthage and Utica; Pleiades does not locate it (430364951).",
             reading_c=None, adopted_reading='a) Bizerte, rated low, with a 10 km circle; b) in the pane.', confidence='low', rows='PWC-71; PWP-00p; PN-HIPPAGRETA', source_ids='S203; S201; S186',
             decided='Morgan, 2 Dec 2026 (Session 13, question 4): "Bizerte, rated low".'),
        dict(hypothesis_id='PWH-82', question='Which town did Piso take and raze near Aspis in 148?',
             reading_a='a) Neapolis (Nabeul): Zonaras 9.29.', reading_b='b) Unnamed, near Aspis; its people said he broke an agreement (Appian 110).', reading_c=None,
             adopted_reading='a) Neapolis, the point rated low; drawn as a tier 2 row.', confidence='low', rows='PWP-52; PWP-00v', source_ids='S203; S216; S186'),
        dict(hypothesis_id='PWH-83', question='Where did Mancinus get in, in spring 147?',
             reading_a="a) A stretch of wall above continuous cliffs, left unguarded (Appian 113); Zonaras 9.29 calls the place Megalia, inside the wall on a cliff reaching to the sea.",
             reading_b='b) Toward La Marsa (Le Bohec, Hoyos Companion p. 440).', reading_c=None,
             adopted_reading='a) The cliffs of Cape Carthage at Sidi Bou Said, rated low; La Marsa is the dagger.', confidence='low', rows='PWC-72; PW-T3a-FL', source_ids='S203; S216; S201',
             alt_playback=PB, alt_kind='site', alt_readings='La Marsa (Le Bohec): 36.8780, 10.3250', alt_from='-0146-02-01'),
        dict(hypothesis_id='PWH-91', question="In which year did Masinissa destroy Hasdrubal's army near Oroscopa?",
             reading_a="a) 150 (the Loeb's margin to Appian 70-73; Goldsworthy pp. 334-336).", reading_b='b) 153 (Le Bohec, Hoyos Companion p. 435).', reading_c=None,
             adopted_reading="a) 150: in the opening text only (the battle is before the section's first date, and its place is not known).", confidence='medium', rows='3a opening text', source_ids='S203; S199; S201'),
        dict(hypothesis_id='PWH-94', question='When did Himilco Phameas go over to Rome?',
             reading_a="a) Spring 148, during Manilius's second march on Nepheris (Appian 107-108; Livy, Periochae 50; Zonaras 9.27; Goldsworthy p. 345).", reading_b='b) In the last year of the war (Le Bohec, Hoyos Companion p. 441).',
             reading_c=None, adopted_reading='a) Spring 148.', confidence='medium', rows='PWE-121; PW-T3a-PH', source_ids='S203; S237; S216; S199; S201'),
    ]
    for h in H:
        dec = h.pop('decided', None)
        h.update(status='Decided', decided_by='Morgan', decided_on=TODAY, reviewed_on=TODAY, adopted_because=dec or (SAID + '.'),
                 history='Proposed in Session 13 step 1 (claude/punic-wars-session13-events.md, section 7); approved by Morgan on 2 Dec 2026; loaded in Session 13 step 2.')
        if h['hypothesis_id'] == 'PWH-78': h['history'] += ' Step 2 added Florus 1.31.7 and Orosius 4.22.2, read on the page.'
        S['Hypotheses'].add({k: v for k, v in h.items() if v is not None})
    for r in S['Hypotheses'].rows():
        if r[0].value == 'PWH-12':
            S['Hypotheses'].set(r, 'rows', (S['Hypotheses'].get(r, 'rows') or '') + '; PWC-69; PWE-120; PN-B-NEPHERIS')

    # ------------------------------------------------------------------ gaps
    GAPS = S['Gaps']
    GAPS.add({'gap_id': 'PWG-29', 'battle_id': None, 'gap': 'Polybius 36 and 38 were checked against the Greek only at the sections cited',
              'effect on the data': "Session 13 read the fragments in Paton and checked the Loeb (Büttner-Wobst) numbers in the Greek on Perseus for the sections it cites; other sections were not checked. Shuckburgh's numbers for these books differ.",
              'how to close it': 'Check any further Polybius citation in Chapter 3 against the Greek before it is loaded.', 'status in v2': 'Open (proposed in Session 13 step 1; loaded in step 2, 2 Dec 2026).'})
    GAPS.add({'gap_id': 'PWG-41', 'battle_id': None, 'gap': 'Operations of 149 to 147 that are not on the 3a map',
              'effect on the data': "Not in the approved list and not drawn: Manilius takes and sacks a town Tezaga, killing 12,000 and taking 6,000 (Orosius 4.22.8), and several towns round Carthage (Livy, Periochae 50); "
                                    "Censorinus takes Aegimurus (Zembra) on his way home (Zonaras 9.27); Piso besieges a town in the interior in 147 (Appian 113; Zonaras 9.29 has him far inland). None is located.",
              'how to close it': 'Identify Tezaga (no identification found) and the interior town, and ask Morgan whether to add them.', 'status in v2': 'Open (new on 2 Dec 2026, Session 13 step 2).'})
    for r in GAPS.rows():
        if r[0].value == 'PWG-30':
            GAPS.set(r, 'v3 update', 'Session 13 step 2 (2 Dec 2026): for section 3a, Zonaras 9.26-29 (Loeb Dio II pp. 367-393, on LacusCurtius), Livy\'s Periochae 49-51 (the Latin, S237), '
                     'Florus 1.31 (S235, Loeb pp. 137-141) and Orosius 4.22-23 (the Latin, S236) were read on the page. Florus 1.31.18 and Orosius 4.23.5 both give the seventeen days of burning, '
                     'which PWH-92 can now cite. What is still open: Diodorus 32.')
        if r[0].value == 'PWG-40':
            GAPS.set(r, 'v3 update', "Session 13 step 2 (2 Dec 2026): the list was approved by Morgan about noon on 2 Dec, and 3a (pw3-war-declared) is placed and loaded: it ends at Scipio's camp (36.8625, 10.2350) "
                     "and the Carthaginian camp (36.8640, 10.2540) in spring 147, and its Next leads to the siege. Still to do (a Sonnet chat): the siege's opening text to pick up 3a's bridge, and Chapter 3 marked `gate`.")

    write_texts(S)
    wb.save(WAR); sw.save(SHARED); course()
    print('3a loaded: %d events, %d tracks, %d positions, %d routes, %d control places, %d hypotheses' % (len(E), len(tracks), len(steps), gi, n_cp, len(H)))


SHORT = {'utica_hbr': 'Off Utica', 'off_carth': 'At anchor off Carthage', 'mani_camp': "Manilius's camp on the isthmus (not located)", 'cens_lake': "Censorinus's camp by the lake (not located)",
         'lake_fleet': 'In the Lake of Tunis, by the camp', 'assault': 'Before the walls', 'wall_isth': 'The wall across the isthmus (its line is not known)',
         'angle': 'The angle of the wall by the taenia (not located)', 'lake_c': 'Round the Lake of Tunis', 'has_lake': "Hasdrubal's camp across the lake (not located)",
         'wood': 'Across the lake (not located)', 'sea_camp': "Censorinus's camp by the sea (not located)", 'sea_station': "The fleet's station by the sea (not located)",
         'forage': 'Inland, toward Tunes (not located)', 'fort': "Manilius's fort on the shore (not located)", 'neph_appr': 'On the road to Nepheris (not located)',
         'b_neph_river': 'The river below Hasdrubal\'s camp at Nepheris (not located)', 'phameas_raid': 'On the way back from Nepheris (not located)',
         'mani_neph148': "Manilius's camp before Nepheris (not located)", 'aspis_sea': 'Off Aspis (modern Kelibia)', 'off_cliffs': 'Off the cliffs of Cape Carthage',
         'cliffs': 'The cliffs of Cape Carthage, by Sidi Bou Said (not located closer)', 'sc_camp': "Scipio's camp before Carthage, on the isthmus", 'car_camp': 'Five stades outside the walls',
         'b_siege': 'Before Carthage', 'hippo': 'Hippagreta, drawn at Bizerte (doubtful)', 'neph_camp': "Hasdrubal's camp at Nepheris (near Henchir Bou Beker)", 'cornelia': 'Castra Cornelia, near Utica'}


def write_texts(S):
    TERR = json.dumps({'extent': [-7.5, 33.0, 23.5, 46.5], 'zoom': 7, 'open_m': 300, 'smooth_m': 400, 'relief': 6, 'spots_from': 9.6, 'doubt': False,
                       'steps': [[0, 250, 1000], [6.5, 100, 500], [8.6, 50, 250], [10.2, 20, 100]],
                       'about': "Today's ground, from the Mapzen Terrain Tiles, read at tile zoom 7 and smoothed: not a survey of the ancient ground."})
    ABOUT = ["The events, the forces and who held what come from the Punic Wars workbook. Appian's Libyca (Horace White's translation) is the only continuous account of these years; the fragments of Polybius, the summaries of Zonaras, Florus, Orosius and Livy's lost books (the Periochae), Adrian Goldsworthy's The Punic Wars (2000) and Yann Le Bohec's chapter in the Hoyos Companion (2011) add to it. Each item in the pane names its sources.",
             "No ancient source gives a day in this war. Dates are printed as the sources give them, a season or a year; inside them the order of events is the playback's. Roman calendar, not converted.",
             "Most of what happened here rests on Appian alone, and most places are not known on the ground: every camp, every assault point and the route of every march is drawn from his description and marked doubtful. Hippagreta is drawn at Bizerte; Appian puts it between Carthage and Utica. A dagger (†) marks another reading; the Hypotheses sheet gives them all.",
             "Each force is one symbol, labelled by its commander. A route between two places is drawn straight unless a straight line would cross land or water; no source gives these routes.",
             "The map is a WarMapper reconstruction of the Mediterranean, not a period map. Names are the ancient ones, with today's beneath when zoomed in (Map options > Place names)."]
    a, b = '-0148-01-01', '-0146-04-10'
    S['Playbacks'].add({'playback_id': PB, 'battle_file_id': 'pw3-war-declared-149-147-bce', 'campaign_id': CAMP, 'record_battles': None, 'title': TITLE,
                        'subtitle': 'The ultimatum, Utica and the disarmament; the first assaults; Nepheris; Masinissa and Phameas; Piso on the coast; Scipio', 'time_unit': 'day',
                        'time_zero': a, 'time_start': a, 'time_end': b, 'calendar_first': a, 'days_numbered': 'no', 'origin_lat': 36.9, 'origin_lon': 10.5,
                        'west': 8.6, 'south': 34.9, 'east': 12.9, 'north': 38.3, 'opening_label': 'Africa, 149 BCE',
                        'opening_text': "Africa, early 149 BCE. Fifty years after Zama, Carthage has gone to war with Rome's ally Masinissa of Numidia without Rome's leave, and lost: in 150 its army was surrounded near Oroscopa and starved, and few came home (Appian 70-73; Le Bohec dates it to 153). Rome has been gathering an army for months. Press play: the map runs in five legs, slower while a force is on the move; each leg ends with a short stop.",
                        'calendar_note': 'Years on the clock; in the pane, seasons and years as the sources give them. Roman calendar, not converted', 'date_precision': 'year'})
    sets = [('based_on', '["orientation", "world-maps", "ancient", "punic-wars"]'), ('page_title', TITLE), ('clock_title', 'Third Punic War'),
            ('bases.1.id', 'rgn'), ('bases.1.label', 'The Mediterranean, 264-146 BCE'), ('bases.1.short', 'Region'), ('bases.1.recon', 'med-ancient'), ('bases.1.terrain', TERR),
            ('bases.2.use', 'current'), ('bases.2.id', 'mod'), ('orientation.flags.sides', '{"ROM": "pennant-red", "CAR": "pennant-purple"}'),
            ('about', json.dumps(ABOUT)), ('orientation.legs.day_seconds', 0.02),
            ('preset.whole', '[8.6, 34.9, 12.9, 38.3]'), ('preset.carthage', '[9.75, 36.5, 11.2, 37.35]'),
            ('views.1.preset', 'whole'), ('views.1.label', 'Sicily and Africa'), ('views.1.short', 'Region'),
            ('views.2.preset', 'carthage'), ('views.2.label', 'Carthage and its country'), ('views.2.short', 'Carthage')]
    for k, v in sets:
        S['Playback settings'].add({'playback_id': PB, 'setting': k, 'value': v, 'why': {
            'bases.1.terrain': 'Relief at tile zoom 7 under orientations and campaigns (Morgan, 30 Nov 2026, Session 2).',
            'orientation.legs.day_seconds': "As 2a: about a month in about half a second while no force moves; while forces move the on-screen pace sets the clock (SR-32).",
            'preset.whole': 'A named view: [west, south, east, north]. The whole sheet, from Lilybaeum to Acholla, which the page opens on.',
            'preset.carthage': 'A named view: [west, south, east, north]. Almost everything in 3a happens within 60 km of Carthage, too small to read on the whole sheet (Session 13 step 2).',
            'views.1.preset': 'Named views; the first is the one the page opens on (as at Mylae and the Aegates).'}.get(k)})
    for n, s in (('Rome', 'Roman'), ('Carthage', 'Carthaginian')): S['Nations'].add({'playback_id': PB, 'name': n, 'short': s})
    for x in read('pw-ch3-3a-legs-proposed.csv'):
        S['Summaries'].add({'playback_id': PB, 'kind': 'leg', 'from': x['from'], 'to': x['to'], 'title': x['title'], 'text': x['opening_callout'], 'source_ids': None, 'how written': WRITTEN})
    S['Summaries'].add({'playback_id': PB, 'kind': 'end', 'from': b, 'to': b, 'title': 'Where things stood in spring 147 BCE', 'how written': WRITTEN, 'source_ids': 'S203; S216; S237; S199',
        'text': "Two years after Rome declared war, Carthage still stands. Its people, disarmed in 149, made new weapons and beat off every assault; Hasdrubal's army in the country won twice at Nepheris; Aspis and Hippagreta held out against Piso. "
                "Rome holds Utica and the towns of the coast to the south, has won over Phameas and his horsemen, and has Gulussa's Numidians with it; Bithya has taken 800 of them over to Carthage. "
                "Now Scipio Aemilianus, consul, has brought off Mancinus's men from under the walls and camped before the city; Hasdrubal and Bithya face him from a camp five stades outside them (Appian 113-114).",
        'bridge': "Scipio drives the traders out of his camp and restores discipline; then, one night, he attacks Megara, the great suburb of gardens inside the walls (Appian 115-117). Next: The Siege of Carthage."})
    for r in S['Summaries'].rows():
        if S['Summaries'].get(r, 'playback_id') == 'zama' and S['Summaries'].get(r, 'kind') == 'end':
            br = S['Summaries'].get(r, 'bridge'); old = "In 149, more than fifty years later, Rome sends Carthage an ultimatum and the Third Punic War begins; of it, only the siege that ended it is built so far. Next: back to the Punic Wars course page."
            assert old in br, br
            S['Summaries'].set(r, 'bridge', br.replace(old, "In 149, more than fifty years later, Rome declares war again and sends both consuls to Africa (Appian 74-75). Next: " + TITLE + '.'))
    for r in S['Next links'].rows():
        if r[0].value == 'NPW11':
            S['Next links'].set(r, 'to_playback', PB); S['Next links'].set(r, 'label', TITLE); S['Next links'].set(r, 'back_label', 'Battle of Zama')
            S['Next links'].set(r, 'notes', 'Chapter 2 to Chapter 3 (Session 12, part A; changed in Session 13 step 2, 2 Dec 2026, when 3a was built).')
    S['Next links'].add({'link_id': 'NPW14', 'from_playback': PB, 'to_playback': 'carthage-siege', 'label': 'The Siege of Carthage', 'back_label': TITLE, 'chapter': 'punic-3',
                         'notes': 'Chapter 3 (Session 13 step 2, 2 Dec 2026).'})


def course():
    c = json.load(open(COURSE, encoding='utf-8')); sec = c['sections'][0]
    p = next(x for x in sec['playbacks'] if x['id'] == PB); p.update(playback=PB, title=TITLE, dates='149 to spring 147 BCE')
    ch = next(x for x in sec['chapters'] if x['id'] == 'punic-3')
    ch['about'] = "Two sections, read in order: the consuls' war of 149 to 147, then the Siege of Carthage, which ends with a summary of the fall and of what came next; Next then returns to this page."
    open(COURSE, 'w', encoding='utf-8').write(json.dumps(c, ensure_ascii=False, indent=1))


if __name__ == '__main__':
    main()
