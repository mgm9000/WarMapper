"""Punic Wars, Session 12, part A (1 Dec 2026): load what is settled of Chapter 2 before its five campaigns are placed.

  python3 -I pipeline/punic_ch2_session12_settled_2026_12_01.py      once, on a clean checkout (it stops if its rows are loaded)

Morgan, 1 Dec 2026 (Session 12's first question): "Both, settled part first". Sessions 8 and 9 ran only their step 1
(claude/punic-wars-session8-9-events.md), so the campaigns 2a, 2c, 2e, 2f and 2h have no rows yet. What is settled, and loaded here:
  - Morgan's answers to step 1 (same day): the Col du Clapier (PWH-10), the Rhone crossing at Roquemaure (PWH-07), the Island at the Rhone and
    Isere (PWH-08), Livy's Druentia off the drawn line with a dagger (PWH-09), the 800 stades up the Isere and the Arc (PWH-47, new). Each other
    pass gets a dagger at its summit (SR-48). The points of the passes were checked on 1 Dec 2026 (S228); Savine-Coche was not found and keeps
    its Session 3 point, marked to check (PWG-22).
  - The names index points PN-B-ALPS (moved to the Clapier), PN-B-RHONE and PN-INSULA say they are adopted.
  - The end summary and bridge of each of the four battles, written from their loaded rows and, for the bridge, from rows of the approved list
    that were read in full (never a row read only by keyword). Until the campaign after each battle is built, its bridge says so and Next leads
    back to the course page, as the Aegates did before Chapter 2 (Session 7).
  - The course page: Chapter 2 in nine sections (2e split, Morgan, 1 Dec 2026), the four battles built, Zama printed "202 BCE" (Morgan, 1 Dec 2026).
"""
import json, os
import openpyxl

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
DIR = os.path.join(ROOT, 'data', 'WarMapper battle data')
WAR = os.path.join(DIR, 'Punic Wars.xlsx'); SHARED = os.path.join(DIR, 'Sources and notes.xlsx')
COURSE = os.path.join(ROOT, 'courses', 'punic-wars', 'course.json')
TODAY = '2026-12-01'
SAID = 'Morgan, 1 Dec 2026 (his answers to Sessions 8 and 9, step 1, claude/punic-wars-session8-9-events.md)'
WRITTEN = 'Written by Claude (Opus 5.5) in Session 12, 1 Dec 2026, from the loaded rows and, for the bridge, the approved list of Sessions 8 and 9 (rows read in full only); not yet reviewed by Morgan'


def header(ws): return [c.value for c in ws[1]]
def last_row(ws):
    r = ws.max_row
    while r > 1 and ws.cell(r, 1).value in (None, ''): r -= 1
    return r
def add(ws, row):
    h = header(ws); r = last_row(ws) + 1
    for k in row: assert k in h, '%s: no column %r' % (ws.title, k)
    for c, name in enumerate(h, 1):
        if row.get(name) is not None: ws.cell(r, c, row[name])
def rows(ws): h = header(ws); return h, {r[0].value: r for r in ws.iter_rows(min_row=2) if r[0].value not in (None, '')}
def put(ws, rid, **kv):
    h, R = rows(ws); r = R[rid]
    for k, v in kv.items():
        assert k in h, '%s: no column %r' % (ws.title, k)
        r[h.index(k)].value = v
def get(ws, rid, k): h, R = rows(ws); return R[rid][h.index(k)].value


# The passes (PWH-10). Points checked 1 Dec 2026 against the Wikipedia articles and the Val-Cenis tourist office (S228), except where said.
PASSES = [
    ('Petit Mont-Cenis (2,183 m)', '45.2107, 6.8655'),
    ('Col du Mont-Cenis (2,085 m)', '45.2603, 6.9008'),
    ('Savine-Coche (point not checked: PWG-22)', '45.215, 6.905'),
    ('Col du Petit-Saint-Bernard (about 2,190 m; Livy rules it out)', '45.681, 6.884'),
    ('Montgenevre (1,860 m)', '44.9308, 6.7233'),
    ('Col de la Traversette (about 2,950 m)', '44.695, 7.063'),
    ('Col de la Croix (2,299 m) or Col Agnel (2,744 m, at 44.684, 6.979)', '44.7722, 7.0211'),
    ('Col de Larche or Argentiere (point not re-checked)', '44.420, 6.890'),
]
CLAPIER = (45.1675, 6.9228)

HYP = {
    'PWH-10': dict(
        reading_c="d) The Col du Mont-Cenis (Torr lists it). e) The Savine-Coche (O'Connell). f) The Col du Petit-Saint-Bernard (web; Livy 21.38 rejects the passes to the Salassi). "
                  "g) Montgenevre (Torr). h) The Col de Larche, or Argentiere (Torr: close behind the Traversette). i) The Col de la Croix or Col Agnel, the other southern cols Mahaney's team names (S208).",
        adopted_reading='b) The Col du Clapier (2,477 m), drawn; the other eight are daggers at their summits.',
        adopted_because=SAID + ': "Route A, the Col du Clapier". No source names a pass. The Clapier is one of the two passes O\'Connell (S200 pp. 102-103) says most scholars favour; '
                        'with the Island at the Isere it fits Polybius\'s distances (claude/punic-wars-session8-9-events.md, sections 1 and 2). Drawn inferred and low. Under it, Livy\'s Tricastini, '
                        'Vocontii, Tricorii and Druentia are not on the line (PWH-09).',
        status='Decided', decided_by='Morgan', decided_on=TODAY, reviewed_on=TODAY,
        rows='PN-B-ALPS; PN-ALPIS-GRAIA; PN-ALPIS-COTTIA; PN-POENINUS',
        next_step="Read Hoyos, 'Crossing the Durance with Hannibal and Livy', Klio 88 (2006) (PWG-18); find the Savine-Coche's point (PWG-22).",
        alt_readings=' | '.join('%s: %s' % p for p in PASSES),
        src_add=['S228'],
        history_add=' Sessions 8 and 9 (Opus), 1 Dec 2026: the proposal withdrawn, nine candidates in four families laid out; Morgan chose the Clapier the same day. '
                    'Session 12, 1 Dec 2026: decided on the sheet; the pass points checked (S228); PN-B-ALPS moved to the Clapier.'),
    'PWH-07': dict(
        adopted_reading='a) Near Roquemaure, drawn; Tarascon-Beaucaire and Fourques-Arles are daggers.',
        adopted_because=SAID + ': "Follow the pass". With the pass in the north and the Island at the Isere, Roquemaure fits best Polybius\'s four days\' march from the sea (3.42.1) and the 600 stades '
                         'his own figures leave from the crossing to the Island. This is the reasoning of Sessions 8 and 9 from Polybius\'s figures, not a source\'s placing; Law (S209) was seen only in his '
                         'table of contents. Drawn inferred and low.',
        status='Decided', decided_by='Morgan', decided_on=TODAY, reviewed_on=TODAY, next_step="Read Law (1866) and de Beer on the crossing.",
        history_add=' Sessions 8 and 9 (Opus), 1 Dec 2026: the three readings tested against Polybius\'s figures; Morgan chose Roquemaure the same day. Session 12: decided on the sheet.'),
    'PWH-08': dict(
        reading_a="a) Between the Rhone and the Isere: Polybius's printed Greek and Paton read Isaras (S196; S217); Livy's text prints Isaras too (21.31).",
        reading_c="c) At the Aygues: the Penguin translator's note to Livy 21.31 (S202 p. 55) reads Livy's Isaras as probably the Aygues, though disputed. (Sessions 8 and 9 corrected Session 3, "
                  "which had the Penguin supporting the Isere.)",
        evidence_for="Polybius (S196): four days' march from the crossing, between the Rhone and a river; his 1,400 stades from the crossing to the foot of the ascent (3.39.9) less his 800 stades "
                     "from the Island to it (3.50.1) leave about 600 stades (about 110 km) from the crossing to the Island: the Rhone-Isere confluence is at about that distance from Roquemaure, "
                     "and neither the Aygues nor the Durance is (claude/punic-wars-session8-9-events.md, section 1).",
        adopted_reading='a) Between the Rhone and the Isere, drawn; the Durance (Torr) and the Aygues (the Penguin note) are daggers.',
        adopted_because=SAID + ': the Island at the Rhone and Isere confluence, with the pass (PWH-10). The 600-stade test favours it; it does not prove it.',
        status='Decided', decided_by='Morgan', decided_on=TODAY, reviewed_on=TODAY,
        alt_readings='Between the Rhone and the Durance (Torr): 43.950, 4.900 | At the Aygues mouth (the Penguin note): 44.0884, 4.7369',
        history_add=' Sessions 8 and 9 (Opus), 1 Dec 2026: the Penguin reading corrected and the 600-stade test added; Morgan chose the Isere. Session 12: decided on the sheet.'),
    'PWH-09': dict(
        adopted_reading="a) The Durance, as the name. Under the adopted pass Livy's way (the Tricastini, the Vocontii, the Tricorii and the Druentia) is not on the drawn line: it is listed in the pane, with a dagger on the Durance.",
        adopted_because=SAID + ': "Under route A, Livy\'s Tricastini, Vocontii, Tricorii and Druentia are not on the drawn line. They go in the pane\'s table, with a dagger on the Durance." '
                         'The dagger stands at the names index point of the Durance (PN-DRUENTIA): no source places Livy\'s crossing of it.',
        status='Decided', decided_by='Morgan', decided_on=TODAY, reviewed_on=TODAY,
        alt_readings="Livy's way, by the Tricastini, the Vocontii, the Tricorii and the Druentia (the Durance): 44.16514, 5.86143 | Up the Drome (the Penguin note): 44.750, 5.200",
        history_add=' Morgan, 1 Dec 2026: Livy\'s way listed and marked, not drawn. Session 12: decided on the sheet.'),
}
NEW_HYP = dict(hypothesis_id='PWH-47', question='Which river did Hannibal follow for the 800 stades from the Island to the foot of the ascent (Polybius 3.50.1)?',
               reading_a="a) Up the Isere, then the Arc: the Isere is Paton's insertion (his note says Polybius writes only \"the river\"), and the Arc leads to the Clapier (PWH-10).",
               reading_b='b) The Rhone: Polybius 3.39.9 has the 1,400 stades from the crossing run "along the river itself as toward its sources".',
               reading_c="c) The Durance: Livy's Druentia (21.32; PWH-09).",
               evidence_for='Polybius 3.50.1 (S196): 800 stades in ten days "along the river". From the Rhone-Isere confluence, 148 km reaches about Montmelian, where the Arc comes in.',
               evidence_against='The Greek names no river at 3.50.1; the reading follows the choice of pass.',
               adopted_reading='a) Up the Isere, then the Arc, drawn inferred and low.', adopted_because=SAID + ': it follows the pass (PWH-10).', confidence='low', status='Decided',
               decided_by='Morgan', decided_on=TODAY, reviewed_on=TODAY, rows='PN-ISARA; PN-B-ALPS', source_ids='S196; S202; S217',
               history='Proposed in Sessions 8 and 9 (Opus), 1 Dec 2026; decided by Morgan with the pass; loaded in Session 12.')

S228 = {'source_id': 'S228', 'title': 'The Alpine passes: coordinates and heights', 'author': 'Wikipedia (English) and the Val-Cenis tourist office', 'date': '2026',
        'type': 'Web page', 'citation': 'Wikipedia, "Col de Clapier", "Mont Cenis", "Col Agnel", "Colle della Croce", "Col de Montgenevre", "Aigues"; Val-Cenis tourist office, "Petit Mont-Cenis Pass" (read 1 Dec 2026)',
        'page verified?': 'n/a', 'rights': 'Coordinates and heights only (facts); no text or image used.', 'kind': 'web page', 'war': 'PUN', 'rights_status': 'facts only', 'may_host': 'no: cite',
        'rights_checked': TODAY, 'used_for': "The points of the candidate passes of Hannibal's crossing (PWH-10) and the mouth of the Aygues (PWH-08; Punic Wars Session 12)",
        'notes': 'Read in Session 12, 1 Dec 2026. Moved the Clapier 3.6 km and the Petit Mont-Cenis 2.7 km from the points Session 3 had set. The Savine-Coche was not found; Larche and the Petit-Saint-Bernard were not re-checked.'}

GAZ = {
    'PN-B-ALPS': dict(lat=CLAPIER[0], lon=CLAPIER[1], precision_m=1000,
                      notes='Candidates: Clapier (adopted), Petit Mont-Cenis, Mont-Cenis, Savine-Coche, Petit-Saint-Bernard, Montgenevre, Traversette, Croix or Agnel, Larche (PWH-10).',
                      point_set_by='The Col du Clapier, adopted by Morgan on 1 Dec 2026 (PWH-10); the point from S228. Before that the point stood at the Traversette (44.695, 7.063), the reading put to him in Session 3.',
                      source_ids='S196; S199; S200; S202; S207; S208; S228'),
    'PN-B-RHONE': dict(point_set_by='Roquemaure, adopted by Morgan on 1 Dec 2026 (PWH-07): the reasoning of Sessions 8 and 9 from Polybius\'s figures, not a source\'s placing.'),
    'PN-INSULA': dict(point_set_by='Set by hand between the Rhone and the Isere: the reading Morgan adopted on 1 Dec 2026 (PWH-08).'),
}

# The end summaries and bridges. Facts from the loaded rows (PWE-TR6-7, CN7, ME6, ZA7) and, for the bridges, rows of the approved list read in full.
NOT_BUILT = ' %s, the next section, is not built yet. Next: back to the Punic Wars course page.'
SUM = [
    ('trebia', '-0217-12-31', 'The Trebia: the result',
     "The Roman wings are driven back on the river. About ten thousand of the centre break through the Celts and part of the Libyans and march in good order to Placentia (modern Piacenza); the rest are cut down "
     "by the river or scattered. Polybius says few of Hannibal's Iberians and Libyans fell and most of his dead were Celts, and that all his elephants but one died of the cold.",
     'S196; S226; S227',
     "In the spring of 217 the new consuls take post, Flaminius at Arretium (Arezzo) and Servilius at Ariminum (Rimini). Hannibal crosses the Apennines and spends four days and three nights in flooded "
     "marshland, where he loses the sight of an eye (Polybius 3.77-79; Livy 22.2)." + NOT_BUILT % 'Italy, 217 to 216 BCE'),
    ('cannae', '-0215-08-02', 'Cannae: the result',
     "Surrounded, the Roman foot is cut down where it stands. Polybius counts about 70,000 Roman dead and some 10,000 taken who had not fought in the battle, most of them in the camp; Livy gives 45,500 foot "
     "and 2,700 horse dead. Hannibal loses about 5,700, most of them Celts.",
     'S196; S226; S227',
     "Before the year is out Capua (modern Santa Maria Capua Vetere) goes over to Hannibal (Polybius 7.1; Goldsworthy p. 395)." + NOT_BUILT % 'The long war, 216 to 211 BCE'),
    ('metaurus', '-0206-06-22', 'The Metaurus: the result',
     "Hasdrubal's Spaniards are cut down and he dies in the Roman ranks. Polybius counts not fewer than 10,000 of his army dead and about 2,000 Romans; Livy 56,000 and 8,000. Nero is back in his camp facing "
     "Hannibal in under six days (Livy 27.50; Goldsworthy p. 240).",
     'S196; S199; S226; S227',
     "In Spain, in the spring of 206, Hasdrubal son of Gisgo and Mago gather an army by Ilipa (near modern Alcala del Rio) to meet Scipio (Polybius 11.20; Livy 28.12)." + NOT_BUILT % 'Spain and Africa, 206 to 202 BCE'),
    ('zama', '-0201-12-31', 'Zama: the result, and the peace',
     "Laelius and Masinissa return and strike Hannibal's veterans from behind. Polybius counts over 20,000 of Hannibal's army dead and nearly as many taken, and over 1,500 Romans dead.",
     'S196; S199; S227',
     "Carthage makes peace in 201. It keeps its cities and lands in Africa; gives up all its warships but ten triremes, and its elephants; makes no war outside Africa, and none in Africa without Rome's leave; "
     "restores Masinissa's lands; pays 10,000 talents over 50 years; and gives 100 hostages (Polybius 15.18; Livy 30.37). The Second Punic War is over. The Third Punic War is not built yet. "
     "Next: back to the Punic Wars course page."),
]
NEXT = [('NPW08', 'trebia'), ('NPW09', 'cannae'), ('NPW10', 'metaurus'), ('NPW11', 'zama')]


def course():
    c = json.load(open(COURSE, encoding='utf-8')); sec = c['sections'][0]; pbs = {p['id']: p for p in sec['playbacks']}
    for k in ('trebia', 'cannae', 'metaurus', 'zama'): pbs[k]['playback'] = k
    pbs['cannae']['dates'] = '2 August 216 BCE (Roman calendar)'
    pbs['metaurus'].update(dates='22 June 207 BCE (Roman calendar)', amh='Polybius, Histories, Book 11; Livy, Book 27')
    pbs['zama']['dates'] = '202 BCE'
    pbs['pw2-hannibal-march']['dates'] = '221 to December 218 BCE'
    pbs['pw2-the-long-war'].update(title='The long war, 216 to 211 BCE', dates='216 to 211 BCE', amh='Polybius, Histories, Books 7 to 9; Livy, Books 23 to 26')
    pbs['pw2-africa'].update(title='Spain and Africa, 206 to 202 BCE', dates='206 to 202 BCE', amh='Polybius, Histories, Books 11, 14 and 15; Livy, Books 28 to 30')
    new = {'id': 'pw2-spain-and-italy', 'kind': 'orientation', 'title': 'Spain and Italy, 211 to 207 BCE', 'dates': '211 to 207 BCE',
           'amh': 'Polybius, Histories, Book 10; Livy, Books 26 and 27', 'playback': None, 'parent': None}
    i = [p['id'] for p in sec['playbacks']].index('pw2-the-long-war'); sec['playbacks'].insert(i + 1, new)
    ch = next(x for x in sec['chapters'] if x['id'] == 'punic-2')
    ch['order'] = ['pw2-hannibal-march', 'trebia', 'pw2-italy-217-216', 'cannae', 'pw2-the-long-war', 'pw2-spain-and-italy', 'metaurus', 'pw2-africa', 'zama']
    ch['about'] = 'Nine sections, read in order: Hannibal\'s march, four land battles and the campaigns between them. The four battles are built; the five campaigns are not built yet.'
    c['about'] = c['about'].replace('Chapters 2 and 3 are not built yet.', 'Chapter 2\'s four battles were built on 1 Dec 2026 (Sessions 10 to 12); its campaigns and Chapter 3 are not built yet.')
    open(COURSE, 'w', encoding='utf-8').write(json.dumps(c, ensure_ascii=False, indent=1))


def main():
    wb = openpyxl.load_workbook(WAR); sw = openpyxl.load_workbook(SHARED)
    H = wb['Hypotheses']
    if 'PWH-47' in rows(H)[1]: print('Session 12, part A is already loaded: nothing done'); return
    src = sw['Sources']; add(src, S228)
    for hid, kv in HYP.items():
        kv = dict(kv); sa = kv.pop('src_add', []); ha = kv.pop('history_add', '')
        s = get(H, hid, 'source_ids') or ''; ids = [x.strip() for x in s.split(';') if x.strip()] + [x for x in sa if x not in s]
        kv['source_ids'] = '; '.join(ids); kv['history'] = (get(H, hid, 'history') or '') + ha
        put(H, hid, **kv)
    add(H, NEW_HYP)
    G = sw['Gazetteer']
    for pid, kv in GAZ.items(): put(G, pid, **kv)
    S = wb['Summaries']
    for pb, at, title, text, srcs, bridge in SUM:
        add(S, {'playback_id': pb, 'kind': 'end', 'from': at, 'to': at, 'title': title, 'text': text, 'source_ids': srcs, 'how written': WRITTEN, 'bridge': bridge})
    N = wb['Next links']
    for lid, pb in NEXT:
        add(N, {'link_id': lid, 'from_playback': pb, 'to_playback': 'course:punic-wars', 'label': 'Back to the Punic Wars course page', 'chapter': 'punic-2',
                'notes': 'Chapter 2 (Session 12, part A, 1 Dec 2026). Until the campaign after this battle is built, Next leads back to the course page; the full load rewrites it.'})
    wb.save(WAR); sw.save(SHARED); course()
    print('Session 12, part A: PWH-07 to 10 decided, PWH-47 added, S228 added, 3 index points updated, 4 end summaries, 4 Next links, the course page in nine sections')


if __name__ == '__main__':
    main()
