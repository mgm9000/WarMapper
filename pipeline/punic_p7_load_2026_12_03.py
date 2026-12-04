"""Punic Wars, P-7 (3 Dec 2026, Sonnet): load the rest of Chapter 2 (2c-1, 2c-2, 2e, 2f, 2h), the Chapter 1 to 2 bridge rows, and chain the course.

  python3 pipeline/punic_p7_load_2026_12_03.py        once on a clean checkout (it stops if its rows are loaded)

The rows are the ones P-5 placed (claude/punic-wars-session23-outcome.md), as changed by Morgan's decisions and the Opus audit of 3 Dec 2026
(claude/punic-wars-session23-audit-outcome.md, section 7), and the bridge rows P-4 researched (claude/punic-wars-session21-outcome.md, section 3).
Like Session 12's loader this script changes no fact: it lays the rows out the way the sheets want them. It writes:
  Punic Wars.xlsx          Campaigns (PUN2-C1, PUN2-C2, PUN2-E, PUN2-F, PUN2-H, PUN-BR), Units, Assignments, Tracks, Positions, Routes, Events, Clashes,
                           Control places, Control, Hypotheses (21 rows), Gaps (PWG-42, 45, 46; PWG-40 closed), Summaries, Playbacks, Playback settings, Nations,
                           Next links (NPW08, 09, 10, 15 rewritten; NPW16 to NPW20 new).
  Sources and notes.xlsx   Gazetteer (32 places), Name forms.
  courses/punic-wars/course.json   the five sections built; Chapters 2 and 3 marked `gate`.
Section 3a was loaded in Session 13 (pull request 117); this script only gives the siege's opening text 3a's bridge and closes PWG-40.
The words are in punic_p7_texts_2026_12_03.py.
"""
import csv, json, os, re, sys
import openpyxl

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from punic_ch1_session7_2026_12_01 import Sheet, ids_in, num
import punic_p7_texts_2026_12_03 as T

ROWS = os.path.join(HERE, 'punic_p5_rows')
DIR = os.path.join(ROOT, 'data', 'WarMapper battle data')
WAR = os.path.join(DIR, 'Punic Wars.xlsx'); SHARED = os.path.join(DIR, 'Sources and notes.xlsx')
COURSE = os.path.join(ROOT, 'courses', 'punic-wars', 'course.json')
SIDE = {'ROM': 'PUN-ROM', 'CAR': 'PUN-CAR', 'IND': 'PUN-IND'}
NATION = {'ROM': 'Rome', 'CAR': 'Carthage', 'IND': 'Independent peoples'}
SHORT = {'Rome': 'Roman', 'Carthage': 'Carthaginian', 'Independent peoples': 'Independent'}
BRANCH = {'infantry': 'Infantry', 'cavalry': 'Cavalry', 'naval': 'Naval'}
TODAY = '2026-12-03'
LOADED = 'Placed by Claude (Fable 5.2) in P-5, audited by Opus and decided by Morgan on 3 Dec 2026; loaded unchanged by P-7 (Sonnet 5.5), 3 Dec 2026'
ORDER = ['2c1', '2c2', '2e', '2f', '2h']
# Three forces stand at one place and are tied only to a plain event (no clash, no change of hands). The connection rule (SR-33, checked by consistency_check.py) needs every
# symbol tied to one of those, so they are loaded (unit, assignment, position) but given no Tracks row: they are not drawn, and the events' callouts tell them. For Morgan (D-55).
NOT_DRAWN = {'T2c1-SE': 'Servilius at Ariminum (PWE-64)', 'T2e-MR': 'Marcius north of the Ebro (PWE-81)', 'T2f-NS': "Nero at Tarraco (PWE-84)"}
EXTENT = (-7.5, 33.0, 23.5, 46.5)    # the terrain's extent (west, south, east, north)
SRC_BY_AUTHOR = [(r'Lazenby', 'S226'), (r'Walbank', 'S225'), (r'Polybius', 'S196'), (r'Livy', 'S227'), (r'Goldsworthy', 'S199'), (r'Appian', 'S203'), (r'Hoyos', 'S201'), (r'Kromayer', 'S239')]


def read(name): return list(csv.DictReader(open(os.path.join(ROWS, name), newline='', encoding='utf-8')))


# --------------------------------------------------------------------------- the 32 places of P-5's names index rows: kind and country (the rest is in the csv)
KIND = {'PN-MASSICUS': 'mountain', 'PN-PLESTINUS': 'lake', 'PN-MAGO': 'island', 'PN-PULCHRI-PR': 'cape', 'PN-CROTON': 'city', 'PN-METAPONTUM': 'city', 'PN-THURII': 'city',
        'PN-LEONTINI': 'city', 'PN-HIPPO-REGIUS': 'city'}
COUNTRY = {'PN-HIPPO-REGIUS': 'Algeria', 'PN-ILORCI': 'Spain', 'PN-SUCRO': 'Spain', 'PN-MAGO': 'Spain', 'PN-PULCHRI-PR': 'Tunisia'}   # the rest is Italy
ALT = {'PN-NARNIA': ['Nequinum'], 'PN-ARPI': ['Argyrippa'], 'PN-HERDONEA': ['Herdoniae'], 'PN-MURGANTIA': ['Morgantina'], 'PN-GERUNIUM': ['Gereonium']}

# --------------------------------------------------------------------------- the bridge rows of P-4 (Session 21, section 3): Mercenary War and Hamilcar in Spain, 241 to 228 BCE
# (id, from, to, date_precision, season, name, what happened, source_ids, sources with pages, the place(s))
BR = [
    ('PWE-141', '-0240-09-01', '-0240-11-30', 'season', 'autumn 241', 'Hamilcar resigns; the mercenaries shipped over unpaid',
     'Hamilcar brings his army from Eryx to Lilybaeum and resigns; Gisgo ships the mercenaries over in batches; Carthage holds them unpaid, then sends them to Sicca.',
     'S196; S199; S214', 'Polybius 1.66.1-10; Goldsworthy p. 133; Lazenby 1996 p. 172', 'Lilybaeum to Sicca (PN-LILYBAEUM, PN-SICCA)'),
    ('PWE-142', '-0240-10-15', '-0240-12-31', 'season', 'late 241', 'The mercenaries camp at Tunis',
     "About 20,000 mercenaries refuse Hanno's offer at Sicca, march on Carthage and camp at Tunis, 120 stades out.",
     'S196; S214; S199', 'Polybius 1.67.1-13; Lazenby 1996 p. 172; Goldsworthy p. 134', 'Tunis (PN-TUNES)'),
    ('PWE-143', '-0240-10-15', '-0240-12-31', 'season', 'late 241', 'Gisgo seized; the Libyan towns rise',
     'Gisgo seized at Tunis; Mathos and Spendius made generals; the Libyan towns join (about 70,000); Utica and Hippacritae besieged.',
     'S196; S199; S201', 'Polybius 1.69.4-70.9, 1.73.3; Goldsworthy p. 134; Hoyos p. 206', 'Tunis; Utica; Hippacritae (PN-HIPPO-DIARRHYTUS)'),
    ('PWE-144', '-0239-01-01', '-0239-12-31', 'year', None, 'Hamilcar wins at the bridge on the Macaras',
     'Hamilcar, with about 10,000 men and 70 elephants, crosses the mouth of the Macaras (Bagradas) by night, wins at the bridge (about 6,000 killed, 2,000 taken) and raises the siege of Utica.',
     'S196; S199', 'Polybius 1.75.1-76.11; Goldsworthy p. 135 (in general terms only)', 'the Bagradas mouth (PN-BAGRADAS)'),
    ('PWE-145', '-0239-01-01', '-0239-12-31', 'year', None, 'Naravas comes over; Spendius beaten',
     'Naravas comes over with about 2,000 Numidians; Spendius and Autaritus beaten (about 10,000 killed, 4,000 taken).',
     'S196; S199', 'Polybius 1.77.1-78.15; Goldsworthy p. 135', 'not located'),
    ('PWE-146', '-0239-01-01', '-0239-12-31', 'year', None, 'Gisgo and the prisoners killed',
     'Gisgo and about 700 prisoners mutilated and killed.', 'S196; S199', 'Polybius 1.79.8-80.13; Goldsworthy p. 135', 'Tunis (callout)'),
    ('PWE-147', '-0238-05-01', '-0238-08-31', 'season', 'about mid-239', 'Utica and Hippacritae go over to the rebels',
     'Utica and Hippacritae go over to the rebels.', 'S196; S201; S199', 'Polybius 1.82.8-10; Hoyos p. 207; Goldsworthy p. 136', 'Utica; Hippacritae'),
    ('PWE-148', '-0238-01-01', '-0237-12-31', 'year', None, 'The rebels besiege Carthage',
     'Mathos and Spendius besiege Carthage; Hamilcar cuts their supplies and they raise the siege.', 'S196; S201', 'Polybius 1.82.11-84.2; Hoyos p. 209', 'Carthage'),
    ('PWE-149', '-0237-05-01', '-0237-08-31', 'season', 'about mid-238', 'The Saw: 40,000 trapped',
     'At "the Saw" (Prion) Hamilcar traps about 40,000; Spendius and nine leaders seized.', 'S196; S201', 'Polybius 1.84.3-85.7; Hoyos p. 209', 'not located'),
    ('PWE-150', '-0237-01-01', '-0237-12-31', 'year', None, 'The siege of Tunis; Hannibal crucified',
     "Siege of Tunis; Spendius crucified; Mathos storms the camp of Hamilcar's colleague Hannibal and crucifies him; Hamilcar falls back to the Macaras mouth.",
     'S196; S199', 'Polybius 1.86.1-9; Goldsworthy p. 135', 'Tunis'),
    ('PWE-151', '-0237-12-01', '-0236-02-28', 'season', 'winter 238/237', 'Mathos beaten near Leptis; the revolt ends',
     'Hamilcar and Hanno, reconciled, beat Mathos near Leptis; Mathos taken; Utica and Hippacritae surrender; the war has lasted three years and four months.',
     'S196; S201; S214; S199', 'Polybius 1.87.1-88.7; Hoyos p. 210; Lazenby 1996 p. 173; Goldsworthy p. 135', 'Leptis (PN-LEPTIS-MINOR)'),
    ('PWE-152', '-0236-01-01', '-0236-12-31', 'year', None, 'Rome takes Sardinia',
     'Rome takes Sardinia and 1,200 talents more.', 'S196; S214; S199', 'Polybius 1.88.8-12; Lazenby 1996 pp. 173-174 (summer 237); Goldsworthy p. 136', 'Sardinia (callout at the edge)'),
    ('PWE-153', '-0236-09-01', '-0236-12-31', 'season', 'late 237', 'Hamilcar crosses to Spain with Hannibal',
     'Hamilcar crosses to Spain with his army and his son Hannibal, aged nine, and lands at Gades.', 'S196; S203; S214; S199; S201',
     'Polybius 2.1.5-6; Appian, Iberica 5; Lazenby 1996 p. 175; Goldsworthy p. 137; Hoyos p. 214', 'Gades (PN-GADES)'),
    ('PWE-154', '-0228-12-01', '-0227-02-28', 'season', 'winter 229/228', 'Hamilcar killed; Hasdrubal takes the command',
     'Hamilcar killed in battle after about nine years; Hasdrubal, his son-in-law, takes the command.', 'S196; S203; S226; S199',
     "Polybius 2.1.7-9; Appian, Iberica 5-6; Lazenby, Hannibal's War p. 21; Goldsworthy p. 137 (229)", 'not located'),
]


def hyp_readings(text):
    """'a) ...; b) ...; c) ...' into (a, b, c). A text without the letters is reading a alone."""
    parts = re.split(r'(?:^|; )(?=[abc]\) )', text.strip())
    parts = [p.strip().rstrip(';').strip() for p in parts if p.strip()]
    if not parts or not re.match(r'a\) ', parts[0]): return [text.strip(), None, None]
    parts = (parts + [None, None, None])[:3]
    return parts


def main():
    wb = openpyxl.load_workbook(WAR); sw = openpyxl.load_workbook(SHARED)
    S = {n: Sheet(wb, n) for n in ('Campaigns', 'Units', 'Assignments', 'Tracks', 'Positions', 'Routes', 'Events', 'Clashes', 'Control places', 'Control', 'Hypotheses',
                                  'Gaps', 'Summaries', 'Playbacks', 'Playback settings', 'Nations', 'Next links')}
    gaz, forms = Sheet(sw, 'Gazetteer'), Sheet(sw, 'Name forms')
    if 'PWE-64' in S['Events'].ids():
        print('the P-7 rows are already loaded: nothing done'); course(); return
    # the ids must be free before anything is written
    E = {s: read('pw-ch2-%s-events-proposed.csv' % s) for s in ORDER}
    ev_ids = [e['id'] for s in ORDER for e in E[s] if not e['id'].startswith('PWP-00')]
    taken = S['Events'].ids() | S['Clashes'].ids() | S['Control'].ids()
    clash = [i for i in ev_ids if i in taken]; assert not clash, clash
    assert not ({b[0] for b in BR} & taken), 'a bridge row id is taken'
    H = read('pw-ch2-p5-hypotheses-proposed.csv'); assert not ({h['hypothesis_id'] for h in H} & S['Hypotheses'].ids()), 'a hypothesis id is taken'
    assert not ({'PWG-42', 'PWG-45', 'PWG-46'} & S['Gaps'].ids()), 'a gap id is taken'
    assert not ({'PUN2-C1', 'PUN2-C2', 'PUN2-E', 'PUN2-F', 'PUN2-H', 'PUN-BR'} & S['Campaigns'].ids()), 'a campaign id is taken'
    for s in ORDER: assert T.SEC[s]['pb'] not in S['Playbacks'].ids(), s

    # ------------------------------------------------------------------ the names index: 32 places
    have = gaz.ids(); G = read('pw-ch2-p5-gazetteer-proposed.csv')
    hyp_of = {}
    for h in H:
        for pid in re.findall(r'PN-[A-Z0-9-]+', h['rows']): hyp_of.setdefault(pid, []).append(h['hypothesis_id'])
    for r in G:
        pid = r['place_id']
        if pid in have: print('names index: %s is already there, left as it is' % pid); continue
        main_name = r['ancient'].split(' (')[0].strip()
        srcs = ['S186'] + [s for pat, s in SRC_BY_AUTHOR if re.search(pat, r['basis'])]
        gaz.add({'place_id': pid, 'kind': KIND.get(pid, 'town'), 'lat': float(r['lat']), 'lon': float(r['lon']), 'precision_m': int(r['precision_m']), 'ident_status': r['ident_status'],
                 'modern_name': r['modern_name'], 'modern_country': COUNTRY.get(pid, 'Italy'), 'pleiades_id': r['pleiades_id'] or None, 'source_ids': '; '.join(dict.fromkeys(srcs)),
                 'ident_source_ids': '; '.join(dict.fromkeys(srcs)), 'hypothesis_ids': '; '.join(hyp_of.get(pid, [])) or None,
                 'review_status': 'Placed by Claude in P-5 (3 Dec 2026), audited by Opus; loaded by P-7',
                 'point_set_by': 'Pleiades representative point (S186), read from the datasets on 3 Dec 2026 (P-5)' if r['pleiades_id'] else 'Set by hand in P-5 (3 Dec 2026)',
                 'notes': r['basis'] + ' Added in P-7 (3 Dec 2026).'})
        forms.add({'place_id': pid, 'name': main_name, 'language': 'Latin', 'kind': 'main', 'source_ids': 'S186; S196'})
        for a in ALT.get(pid, []): forms.add({'place_id': pid, 'name': a, 'language': 'Latin', 'kind': 'alt', 'source_ids': 'S186; S196'})

    def gz(pid):
        for x in gaz.rows():
            if x[0].value == pid: return {h: x[i].value for i, h in enumerate(gaz.h)}
    def latin(pid):
        for x in forms.rows():
            if x[0].value == pid and forms.get(x, 'kind') == 'main': return forms.get(x, 'name')

    # ------------------------------------------------------------------ the campaigns
    an = max(int(re.sub(r'\D', '', str(r[0].value)) or 0) for r in S['Assignments'].rows())
    for wbk in ('Revolutionary War.xlsx', 'U.S. Civil War.xlsx', 'World War I.xlsx', 'Philippine War.xlsx'):
        p = os.path.join(DIR, wbk)
        if not os.path.exists(p): continue
        o = openpyxl.load_workbook(p, read_only=True)
        if 'Assignments' in o.sheetnames:
            for r in o['Assignments'].iter_rows(min_row=2, values_only=True):
                if r[0]: an = max(an, int(re.sub(r'\D', '', str(r[0])) or 0))
    n_total = dict(events=0, tracks=0, steps=0, routes=0, cp=0)
    started = {}   # section -> (start, end)

    for sec in ORDER:
        M = T.SEC[sec]; PB, CAMP = M['pb'], M['camp']
        legs = read('pw-ch2-%s-legs-proposed.csv' % sec); a, b = legs[0]['from'], legs[-1]['to']; started[sec] = (a, b)
        assert b == T.END[sec]['date'], (sec, b, T.END[sec]['date'])
        S['Campaigns'].add({'campaign_id': CAMP, 'war_id': 'PUN', 'name': 'Second Punic War, %s: %s' % (sec.replace('2c', '2c-') if sec in ('2c1', '2c2') else sec, M['title']),
                            'start_date': a, 'end_date': b, 'notes': 'Part of PUN2 (the Second Punic War). One campaign per section, as Chapters 1 and 2 (Sessions 7 and 12). Loaded in P-7, 3 Dec 2026.'})
        Es = E[sec]; EV = {e['id']: e for e in Es}
        steps = read('pw-ch2-%s-steps-proposed.csv' % sec); tracks = {}
        for st in steps: tracks.setdefault(st['track'], []).append(st)
        pos_of = {}
        for t, ss in tracks.items():
            for n, st in enumerate(ss, 1):
                st['pos_id'] = '%s-%02d' % (t, n)
                if st['tie'] and EV[st['tie']]['kind'] in ('clash', 'marker', 'control'): pos_of.setdefault(st['tie'], []).append(st['pos_id'])   # only a clash or a change of hands names waypoints (the connection rule)
        # ---------------------------------------------------------------- events and clashes
        for e in Es:
            if e['id'].startswith('PWP-00'): continue
            note = 'Sources with pages: %s.' % e['sources']
            if e['dagger']: note += ' The sources or the scholars differ (†).'
            if e['hypothesis_ids']: note += ' See %s.' % e['hypothesis_ids']
            if e['drawn'].startswith('no'): note += ' Callout only: no symbol on the map.'
            note += " Date shown as the sources give it (%s); the day is the playback's ordering inside it, never printed." % e['date_precision']
            S['Events'].add({'event_id': e['id'], 'campaign_id': CAMP, 'battle_id': None, 'time_earliest': e['earliest'], 'time_latest': e['latest'], 'name': e['name'],
                             'summary': e['callout'] or e['name'], 'pos_ids': '; '.join(pos_of.get(e['id'], [])) or None, 'source_ids': e['source_ids'], 'timeline': 'name',
                             'playback_at': e['show'], 'date_precision': e['date_precision'], 'season': e['season'] or None, 'notes': note}); n_total['events'] += 1
            if e['kind'] in ('clash', 'marker'):
                prec = int(e['precision_m']); won = {'CAR': 'CAR', 'ROM': 'ROM'}.get(e['result']) or 'indecisive'; hyp = (e['hypothesis_ids'] or '').split(';')[0].strip() or None
                disp = bool(e['dagger']); marker = e['kind'] == 'marker'
                nxt = {'B9-2c1': 'trasimene', 'B5-2c2': 'cannae', 'B6-2f': 'metaurus', 'B7-2h': 'zama'}.get(e['id'])
                S['Clashes'].add({'clash_id': e['id'], 'playback_id': PB, 'event_id': e['id'], 'kind': 'fight', 'won_by': won, 'result_method': 'stated',
                                  'result': ("The battle of %s: the next section." % e['name'] if marker else (e['callout'] or e['name'])), 'ships': None,
                                  'disputed': 'yes' if disp else None, 'other_reading': ('The sources or the scholars differ: see %s on the Hypotheses sheet.' % hyp) if (disp and hyp) else
                                  ('The sources differ on details: see the event\'s notes.' if disp else None), 'other_source_ids': e['source_ids'] if disp else None, 'hypothesis_id': hyp,
                                  'place': e['name'], 'lat': num(e['lat']), 'lon': num(e['lon']), 'coord_source': 'estimate' if (e['place_id'] or '').startswith(('PN-B-', 'PN-P-')) or not e['place_id'] else 'modern_map',
                                  'coord_precision_m': prec, 'coordinate_basis': e['coord_basis'], 'coordinate_confidence': 'low' if prec >= 3000 or e['confidence'] == 'low' else 'medium',
                                  'overall_confidence': 'low' if (disp or e['confidence'] == 'low') else 'medium', 'source_ids': e['source_ids'],
                                  'notes': 'Sources with pages: %s.%s' % (e['sources'], (' Battle marker: the battle has its own playback (%s).' % nxt) if marker else ''), 'review_status': LOADED})
        # ---------------------------------------------------------------- control places and control
        C = read('pw-ch2-%s-control-proposed.csv' % sec)
        for c in C:
            g = gz(c['place_id']) if c['place_id'] else None
            cpid = 'PWP-%s-%s' % (sec, c['place_id'][3:])
            if cpid not in S['Control places'].ids():
                S['Control places'].add({'cplace_id': cpid, 'playback_id': PB, 'name': latin(c['place_id']) or c['place'], 'place_id': c['place_id'], 'kind': 'town',
                                         'lat': num(c['lat']), 'lon': num(c['lon']), 'coord_source': 'modern_map', 'coord_precision_m': int(EV[c['control_id']]['precision_m']),
                                         'coordinate_basis': EV[c['control_id']]['coord_basis'],
                                         'coordinate_confidence': 'low' if (g and g['ident_status'] in ('disputed', 'unknown', 'probable')) else 'medium',
                                         'source_ids': (g['source_ids'] if g else None) or c['source_ids']}); n_total['cp'] += 1
            opening = c['control_id'].startswith('PWP-00')
            S['Control'].add({'control_id': c['control_id'], 'cplace_id': cpid, 'from': c['show'], 'held_by': c['held_by'],
                              'basis': '%s. Sources: %s' % (EV[c['control_id']]['name'], c['sources']), 'event_id': None if opening else c['control_id'],
                              'method': EV[c['control_id']]['method'], 'confidence': EV[c['control_id']]['confidence'], 'source_ids': c['source_ids'],
                              'notes': ('Opening state: %s.' % c['change'].split(': ', 1)[1] if (opening and ': ' in c['change']) else ('Opening state.' if opening else c['change'][:1].upper() + c['change'][1:] + '.')),
                              'review_status': LOADED})
        # ---------------------------------------------------------------- forces: units, assignments, tracks, positions, routes
        GJ = json.load(open(os.path.join(ROWS, 'pw-ch2-%s-routes-proposed.geojson' % sec), encoding='utf-8'))['features']; gi = 0
        for t, ss in tracks.items():
            f0 = ss[0]; uid = 'PW-' + t
            assert uid not in S['Units'].ids(), uid
            sids = list(dict.fromkeys(s for st in ss if st['tie'] for s in ids_in(EV[st['tie']]['source_ids'])))
            S['Units'].add({'unit_id': uid, 'unit_name': f0['force'], 'map_label': T.LABEL[t], 'side_id': SIDE[f0['side']], 'nation': NATION[f0['side']], 'branch': BRANCH[f0['branch']],
                            'echelon': 'Fleet' if f0['branch'] == 'naval' else 'Army', 'source_ids': '; '.join(sids), 'sourced?': 'yes',
                            'notes': 'One symbol for the force as the sources name it (the connection rule). Commander(s): %s. Size: %s.%s' % (f0['commander'], f0['size_label'], (' NOT DRAWN: it stands at one place and no clash or change of hands ties it, which the connection rule needs (SR-33); the event callout tells it. For Morgan (D-55).' if t in NOT_DRAWN else ''))})
            an += 1
            S['Assignments'].add({'assign_id': 'A%d' % an, 'unit_id': uid, 'commander': f0['commander'], 'strength / equipment': f0['size_label'], 'valid_from': ss[0]['show'],
                                  'valid_to': ss[-1]['show'], 'source_ids': '; '.join(sids), 'notes': 'P-7 row (track %s).' % t})
            for i, st in enumerate(ss):
                r = S['Positions'].ws.max_row + 1
                own = ids_in(EV[st['tie']]['source_ids']) if st['tie'] else []
                text = st['note'] + ' ' + st['coord_basis']
                cites = [s for pat, s in SRC_BY_AUTHOR if re.search(pat, text)]
                src = list(dict.fromkeys(own + cites + (['S186'] if 'Pleiades' in st['coord_basis'] else []))) or sids
                S['Positions'].add({'pos_id': st['pos_id'], 'campaign_id': CAMP, 'battle_id': None, 'unit_id': uid,
                                    'unit_name': '=INDEX(Units!$B:$B,MATCH(D%d,Units!$A:$A,0))' % r, 'side': '=INDEX(Units!$D:$D,MATCH(D%d,Units!$A:$A,0))' % r,
                                    'start_earliest': st['show'], 'start_latest': st['show'], 'end_earliest': st['show'], 'end_latest': st['show'],
                                    'time_basis': "The playback's ordering inside the year, season or month the sources give; never printed as a day.",
                                    'activity': st['note'], 'place_description': place_desc(st, gz, latin), 'geometry': 'point', 'lat': float(st['lat']), 'lon': float(st['lon']),
                                    'coord_source': 'estimate' if (not st['place_id'] or st['place_id'].startswith(('PN-B-', 'PN-P-'))) else 'modern_map',
                                    'coord_precision_m': int(st['precision_m']), 'coordinate_basis': st['coord_basis'], 'coordinate_confidence': st['confidence'],
                                    'source_ids': '; '.join(src), 'position_method': st['method'], 'overall_confidence': st['confidence'],
                                    'notes': ('Tied to %s.' % st['tie']) if st['tie'] else None, 'review_status': LOADED,
                                    'map_link': '=IF(O%d="","",HYPERLINK("https://www.openstreetmap.org/?mlat="&O%d&"&mlon="&P%d&"#map=9/"&O%d&"/"&P%d,"Open map"))' % (r, r, r, r, r)})
                n_total['steps'] += 1
                if i == 0 or (st['lat'], st['lon']) == (ss[i - 1]['lat'], ss[i - 1]['lon']): continue
                f = GJ[gi]; gi += 1
                assert f['properties']['track'] == t and f['properties']['to'] == st['place'], (sec, t, st['place'], f['properties'])
                co = f['geometry']['coordinates']; kind = f['properties']['kind']; drawn = f['properties'].get('drawn', 'yes') != 'no'
                S['Routes'].add({'route_id': 'RPW-%s' % st['pos_id'], 'campaign_id': CAMP, 'battle_id': None, 'unit_id': uid, 'kind': kind, 'from_pos_id': ss[i - 1]['pos_id'],
                                 'to_pos_id': st['pos_id'], 'waypoints (lat, lon; ...)': '; '.join('%.5f, %.5f' % (q[1], q[0]) for q in co), 'source_ids': None, 'confidence': 'low',
                                 'playback': 'yes' if drawn else 'no',
                                 'notes': '%s (P-5, loaded by P-7). Not from a source: it only keeps the %s off the %s.%s' % (
                                     f['properties']['desc'], 'voyage' if kind == 'sea' else 'march', 'land' if kind == 'sea' else 'sea',
                                     '' if drawn else ' Stored, not drawn: no source gives the pass (PWH-58).')}); n_total['routes'] += 1
            if t in NOT_DRAWN: continue
            S['Tracks'].add({'playback_id': PB, 'track_id': t, 'unit_id': uid, 'rows': '; '.join(st['pos_id'] for st in ss), 'label': T.LABEL[t], 'echelon': 'army',
                             'hide_after_last_row': 'yes' if t in T.HIDE else None}); n_total['tracks'] += 1
        assert gi == len(GJ), (sec, gi, len(GJ))
        # ---------------------------------------------------------------- the playback, its settings, nations, legs, end summary
        pts = [(float(st['lat']), float(st['lon'])) for st in steps] + [(float(e['lat']), float(e['lon'])) for e in Es if e['lat']] + [(float(c['lat']), float(c['lon'])) for c in C]
        la, lo = [p[0] for p in pts], [p[1] for p in pts]
        west, south, east, north = max(EXTENT[0], min(lo) - 1.5), max(EXTENT[1], min(la) - 1.2), min(EXTENT[2], max(lo) + 1.5), min(EXTENT[3], max(la) + 1.2)
        nations = [n for n in M['nations']]
        flags = {'ROM': 'pennant-red', 'CAR': 'pennant-purple'}
        if 'Independent peoples' in nations: flags['IND'] = 'pennant-black'
        S['Playbacks'].add({'playback_id': PB, 'battle_file_id': M['file'], 'campaign_id': CAMP, 'record_battles': None, 'title': M['title'], 'subtitle': M['subtitle'], 'time_unit': 'day',
                            'time_zero': a, 'time_start': a, 'time_end': b, 'calendar_first': a, 'days_numbered': 'no', 'origin_lat': round((south + north) / 2, 3), 'origin_lon': round((west + east) / 2, 3),
                            'west': round(west, 2), 'south': round(south, 2), 'east': round(east, 2), 'north': round(north, 2), 'opening_label': M['label'], 'opening_text': M['opening'],
                            'calendar_note': 'Years, seasons and months as the sources give them; Roman calendar, not converted', 'date_precision': M['prec']})
        TERR = json.dumps({'extent': list(EXTENT), 'zoom': 7, 'open_m': 300, 'smooth_m': 400, 'relief': 6, 'spots_from': 9.6, 'doubt': False,
                           'steps': [[0, 250, 1000], [6.5, 100, 500], [8.6, 50, 250], [10.2, 20, 100]],
                           'about': "Today's ground, from the Mapzen Terrain Tiles, read at tile zoom 7 and smoothed: not a survey of the ancient ground."})
        sets = [('based_on', '["orientation", "world-maps", "ancient", "punic-wars"]'), ('page_title', M['title']), ('clock_title', M['clock']),
                ('bases.1.id', 'rgn'), ('bases.1.label', 'The Mediterranean, 264-146 BCE'), ('bases.1.short', 'Region'), ('bases.1.recon', 'med-ancient'), ('bases.1.terrain', TERR),
                ('bases.2.use', 'current'), ('bases.2.id', 'mod'), ('orientation.flags.sides', json.dumps(flags)), ('about', json.dumps(T.about(sec))), ('orientation.legs.day_seconds', 0.02)]
        for k, v in sets:
            S['Playback settings'].add({'playback_id': PB, 'setting': k, 'value': v, 'why': {
                'bases.1.terrain': 'Relief at tile zoom 7 under orientations and campaigns (Morgan, 30 Nov 2026, Session 2).',
                'orientation.legs.day_seconds': 'About a month in about half a second while no force moves; while forces move the on-screen pace sets the clock (SR-32).'}.get(k)})
        for n in nations: S['Nations'].add({'playback_id': PB, 'name': n, 'short': SHORT[n]})
        for x in legs:
            S['Summaries'].add({'playback_id': PB, 'kind': 'leg', 'from': x['from'], 'to': x['to'], 'title': x['title'], 'text': x['opening_callout'], 'source_ids': None, 'how written': T.WRITTEN})
        en = T.END[sec]
        S['Summaries'].add({'playback_id': PB, 'kind': 'end', 'from': b, 'to': b, 'title': en['title'], 'text': en['text'], 'source_ids': en['sids'], 'how written': T.WRITTEN, 'bridge': en['bridge']})

    # ------------------------------------------------------------------ the bridge rows of P-4 (Chapter 1 to 2): events with no playback, off the timeline
    S['Campaigns'].add({'campaign_id': 'PUN-BR', 'war_id': 'PUN', 'name': 'Between the wars: the Mercenary War and Hamilcar in Spain, 241 to 228 BCE', 'start_date': '-0240-09-01', 'end_date': '-0227-02-28',
                        'notes': "The rows behind the bridge from Chapter 1 to Chapter 2 (PWE-141 to 154, researched by P-4, Session 21). No playback draws them: `timeline` is off, and the words are in the Aegates's bridge."})
    for (eid, fr, to, prec, season, name, what, sids, srcs, place) in BR:
        S['Events'].add({'event_id': eid, 'campaign_id': 'PUN-BR', 'battle_id': None, 'time_earliest': fr, 'time_latest': to, 'name': name, 'summary': what, 'pos_ids': None,
                         'source_ids': sids, 'timeline': 'off', 'playback_at': None, 'date_precision': prec, 'season': season,
                         'notes': 'Sources with pages: %s. Place: %s. Proposed by P-4 (Opus 5.5, 3 Dec 2026); loaded by P-7 as a callout row with no position: the bridge tells it, no map draws it. '
                                  'Date as the sources give it (%s); astronomical years, Roman calendar not converted.' % (srcs, place, prec)}); n_total['events'] += 1

    # ------------------------------------------------------------------ hypotheses (21; PWH-14 is already on the sheet)
    for h in H:
        ra, rb, rc = hyp_readings(h['readings'])
        st = h['status']; rule = 'D-08' in st
        if st.startswith('Proposed') or 'Proposed' in st:
            status, by, on = 'Proposed', 'Claude (session default); Morgan to confirm', None
        else:
            status, by, on = 'Decided', ('Morgan (his rule D-08, 2 Dec 2026)' if rule else 'Morgan'), TODAY
        why = h['adopted_because']
        if h['hypothesis_id'] == 'PWH-56': why += ' The year (211) follows Morgan\'s rule D-08; the two places are Proposed, for Morgan.'
        low = status == 'Proposed' or 'low' in h['adopted_reading'] or 'inferred' in h['adopted_reading']
        S['Hypotheses'].add({k: v for k, v in dict(
            hypothesis_id=h['hypothesis_id'], question=h['question'], reading_a=ra, reading_b=rb, reading_c=rc, adopted_reading=h['adopted_reading'], adopted_because=why,
            confidence='low' if low else 'medium', status=status, decided_by=by, decided_on=on, reviewed_on=TODAY, rows=h['rows'], source_ids=h['source_ids'], next_step=h['next_step'] or None,
            history='Proposed by P-5 (Fable 5.2, 3 Dec 2026), audited by Opus and answered by Morgan the same day (claude/punic-wars-session23-audit-outcome.md); loaded by P-7 (Sonnet 5.5), 3 Dec 2026.').items() if v is not None})

    # ------------------------------------------------------------------ the gaps
    gap_cols = S['Gaps'].h
    for r in S['Gaps'].rows():
        if r[0].value == 'PWG-40':
            S['Gaps'].set(r, 'v9 update', 'Closed 3 Dec 2026 (P-7). Section 3a was loaded in Session 13 step 2 (pull request 117), checked against Appian, Zonaras and Polybius by P-4 (Session 21; claude/punic-wars-session21-outcome.md section 1), '
                                          "marked a gate chapter and chained to the siege by P-7, whose opening text now begins with 3a's bridge.")
    new_gaps = [
        dict(gap_id='PWG-42', battle_id=None, gap="The bridge from Chapter 1 to Chapter 2 was written without Diodorus 25.2-10, Nepos's Hamilcar 2-4 and Livy 21.1-2",
             **{'effect on the data': "The rows PWE-141 to 154 (the Mercenary War, 241 to 237, and Hamilcar in Spain to his death) rest on Polybius 1.65-88 and 2.1, Appian Iberica 4-6, Goldsworthy, Lazenby (1996 and Hannibal's War) and Hoyos. "
                                      "How Hamilcar died is told three ways (Appian: burning wagons drawn by oxen; Goldsworthy: an ambush by the Oretani; Diodorus's version, through Helice, was not read), and the bridge gives only the death and the date. "
                                      "Appian Iberica 4 (Hamilcar tried, then sent with Hanno against Numidians) is left out; Hoyos p. 206 thinks Appian has mixed up his wars.",
                'how to close it': 'Read Diodorus 25.2-10 (Loeb), Nepos Hamilcar 2-4 and Livy 21.1-2, and add what they change to the bridge rows; decide whether Appian Iberica 4 goes in as his version.',
                'status in v2': 'Open (new on 3 Dec 2026, P-7; reserved by P-4, Session 21).'}),
        dict(gap_id='PWG-45', battle_id=None, gap='What P-5 and its audit did not read for the five sections of Chapter 2 loaded in P-7',
             **{'effect on the data': "Not read: Walbank on Polybius 3.88 (Vibinum), 3.92 (the hill Eribianus) and 3.100 (Gerunium); Lazenby's notes (only his text); Pliny on Ilorci; Frontinus on Numistro; Polybius 10 and 11 and 14 to 15 beyond the passages checked "
                                      "(10.9-15 and 11.20-30 line by line); Livy 26.7-11 and the 30s outside the chapters listed; Walbank in general; the second reading of Livy 24.46-47, 25.21-22, 25.37-39, 26.1, 27.12-14, 28.24-29 and 29.3-9 in the Penguin; O'Connell. "
                                      "The audit did not open the citations of the 13 opening control rows of 2f and 2h, and checked 37 Penguin page numbers only. Bellon and others 2016 on Baecula (S205) is still to read in full. "
                                      "The modern places Pietravairano, Dragonara and Casalnuovo Monterotaro, the Porretta watershed and Douar Touba were not checked against a gazetteer. The preview copy tests/orientation/punic-names-preview/names.csv was not rebuilt.",
                'how to close it': 'Read the passages listed, a section at a time, and check each against the rows that cite it; check the four modern places against a gazetteer when one can be reached.',
                'status in v2': 'Open (new on 3 Dec 2026, P-7; reserved by P-5, Session 23).'}),
        dict(gap_id='PWG-46', battle_id=None, gap='Events not drawn as rows, places with no location, and daggers shown only in the pane (Chapter 2, 2c-1 to 2h)',
             **{'effect on the data': "Sardinia in 215 (Manlius and Hampsicora, Livy 23.40-41) and Cumae in 215 are not rows: they were not on the list Morgan approved. Places no source locates are drawn with circles of 12 to 150 km "
                                      "(the winter quarters of 218/217, the Picene coast, Amtorgis, Marmoreae and Meles, Salaeca, Syphax's last battle, Abba, Mago's defeat, Hasdrubal's winter in Gaul, Masinissa's kingdom). "
                                      "The other readings the daggers (†) mark are given in the Hypotheses sheet's text and the event's pane; no dagger point is drawn for the new rows of these five sections except where a hypothesis row carries alt_readings. "
                                      "Hasdrubal's two legs to Gaul and over the Alps are stored but not drawn (PWH-58). Eleven forces stand at one place and move nowhere; three of them (Servilius at Ariminum, Marcius north of the Ebro, Nero at Tarraco) are tied only to a plain event, which the connection rule does not accept, so their unit and position rows are loaded and they have no Tracks row (not drawn; D-55).",
                'how to close it': 'Ask Morgan whether to add Sardinia and Cumae (215) as rows; draw the dagger points as alt_readings where a book names one; place a source-named point for the unlocated places if one turns up.',
                'status in v2': 'Open (new on 3 Dec 2026, P-7).'}),
    ]
    for g in new_gaps: S['Gaps'].add(g)

    # ------------------------------------------------------------------ the old bridges (each loses "not built yet"), the siege's opening text, the Next links
    for r in S['Summaries'].rows():
        pid, kind = S['Summaries'].get(r, 'playback_id'), S['Summaries'].get(r, 'kind')
        if kind != 'end': continue
        br = S['Summaries'].get(r, 'bridge') or ''
        if pid in T.BRIDGE_TAIL:
            old, new = T.BRIDGE_TAIL[pid]; assert br.count(old) == 1, (pid, br)
            S['Summaries'].set(r, 'bridge', br.replace(old, new))
            S['Summaries'].set(r, 'how written', (S['Summaries'].get(r, 'how written') or '') + '; bridge rewritten by Claude (Sonnet 5.5), 3 Dec 2026 (P-7), so that it opens the section it leads to')
        if pid == 'aegates':
            assert br.count(T.AEGATES_OLD_TAIL) == 1, br
            S['Summaries'].set(r, 'bridge', br.replace(T.AEGATES_OLD_TAIL, T.AEGATES_NEW_TAIL))
            S['Summaries'].set(r, 'source_ids', (S['Summaries'].get(r, 'source_ids') or '') + '; S196; S199; S201; S203; S214')
            S['Summaries'].set(r, 'how written', (S['Summaries'].get(r, 'how written') or '') + '; bridge rewritten by Claude (Sonnet 5.5), 3 Dec 2026 (P-7), from PWE-141 to 154')
    for r in S['Playbacks'].rows():
        if S['Playbacks'].get(r, 'playback_id') == 'carthage-siege':
            ot = S['Playbacks'].get(r, 'opening_text'); assert ot.count(T.SIEGE_OLD) == 1, ot
            S['Playbacks'].set(r, 'opening_text', ot.replace(T.SIEGE_OLD, T.SIEGE_NEW))
    P = {s: T.SEC[s]['pb'] for s in ORDER}; TT = {s: T.SEC[s]['title'] for s in ORDER}
    chain = [('NPW08', 'trebia', P['2c1'], TT['2c1'], 'Battle of the Trebia'), ('NPW16', P['2c1'], 'trasimene', 'Battle of Lake Trasimene', TT['2c1']),
             ('NPW15', 'trasimene', P['2c2'], TT['2c2'], 'Battle of Lake Trasimene'), ('NPW17', P['2c2'], 'cannae', 'Battle of Cannae', TT['2c2']),
             ('NPW09', 'cannae', P['2e'], TT['2e'], 'Battle of Cannae'), ('NPW18', P['2e'], P['2f'], TT['2f'], TT['2e']),
             ('NPW19', P['2f'], 'metaurus', 'Battle of the Metaurus', TT['2f']), ('NPW10', 'metaurus', P['2h'], TT['2h'], 'Battle of the Metaurus'),
             ('NPW20', P['2h'], 'zama', 'Battle of Zama', TT['2h'])]
    have_l = {str(r[0].value): r for r in S['Next links'].rows()}
    for lid, frm, to, label, back in chain:
        note = 'Chapter 2 (P-7, 3 Dec 2026): every section of the chapter is built, so Next goes to the section that follows and Back to the one before.'
        if lid in have_l:
            r = have_l[lid]
            for k, v in (('from_playback', frm), ('to_playback', to), ('label', label), ('back_label', back), ('chapter', 'punic-2'), ('notes', note)): S['Next links'].set(r, k, v)
        else:
            S['Next links'].add({'link_id': lid, 'from_playback': frm, 'to_playback': to, 'label': label, 'back_label': back, 'chapter': 'punic-2', 'notes': note})

    wb.save(WAR); sw.save(SHARED); course()
    print('P-7 loaded: %d events (with 14 bridge rows), %d forces, %d steps, %d routes, %d control places, %d hypotheses, %d names-index rows read' % (
        n_total['events'], n_total['tracks'], n_total['steps'], n_total['routes'], n_total['cp'], len(H), len(G)))


def place_desc(st, gz, latin):
    if st['place_id']:
        g = gz(st['place_id']); nm = latin(st['place_id'])
        if g:
            if st['place_id'].startswith(('PN-B-', 'PN-P-')): return '%s (%s)' % (nm, g['modern_name']) if nm else g['modern_name']
            return '%s (modern %s)' % (nm, g['modern_name']) if nm else g['modern_name']
    return st['coord_basis'].split(':')[0].split(';')[0][:120]


def course():
    c = json.load(open(COURSE, encoding='utf-8')); sec = c['sections'][0]
    dates = {'2c1': 'spring to June 217 BCE', '2c2': 'June 217 to summer 216 BCE', '2e': '216 to 211 BCE', '2f': '211 to 207 BCE', '2h': '206 to 202 BCE'}
    for s in ORDER:
        p = next(x for x in sec['playbacks'] if x['id'] == T.SEC[s]['pb']); p.update(playback=T.SEC[s]['pb'], title=T.SEC[s]['title'], dates=dates[s])
    ch2 = next(x for x in sec['chapters'] if x['id'] == 'punic-2'); ch3 = next(x for x in sec['chapters'] if x['id'] == 'punic-3')
    ch2['about'] = ("Eleven sections, read in order: Hannibal's march, five land battles and the campaigns between them. All eleven are built: the five battles (the Trebia, Lake Trasimene, Cannae, "
                    "the Metaurus and Zama) and the six campaigns, each ending with a summary and a Next button.")
    ch2['gate'] = True; ch3['gate'] = True
    c['about'] = ("The three wars between Rome and Carthage, 264 to 146 BCE, told on maps in sections read in order (claude/punic-wars-prompt.md). Chapter 1 was built on 1 Dec 2026 (Session 7); "
                  "Chapter 2's four battles and Hannibal's march on 1 and 2 Dec 2026 (Sessions 10 to 12), Lake Trasimene on 3 Dec 2026 (P-6), and its other five campaigns (2c-1, 2c-2, 2e, 2f and 2h) on 3 Dec 2026 (P-7). "
                  "Chapter 3's Siege of Carthage was built on 2 Dec 2026 (Session 14) and given its closing summary on the same day (Session 15); the section before it, the consuls' war of 149 to 147, was built on 2 Dec 2026 (Session 13). "
                  "Chapters 1 to 3 are all built and are gate chapters. Edit this file, then run python3 tools/build.py courses.")
    open(COURSE, 'w', encoding='utf-8').write(json.dumps(c, ensure_ascii=False, indent=1))


if __name__ == '__main__':
    main()
