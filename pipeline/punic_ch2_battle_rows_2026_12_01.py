"""Sessions 10 and 11 (1 Dec 2026): everything the loader pipeline/punic_ch2_battles_2026_12_01.py writes, gathered from the two session files,
with the battle rows, the playbacks' texts, the labels, the hypotheses, the gaps and the sources."""
import punic_ch2_common_2026_12_01 as K
import punic_ch2_s10_trebia_cannae_2026_12_01 as S10
import punic_ch2_s11_metaurus_zama_2026_12_01 as S11

CAMP, TODAY, REV = K.CAMP, K.TODAY, K.REV
BATTLES, POS, UNITS, TRACKS = K.BATTLES, K.POS, K.UNITS, K.TRACKS
ROUTES = K.ROUTES
FT, FC, FM, FZ = K.FT, K.FC, K.FM, K.FZ
PHASES = {'TREBIA': S10.TR_PHASES, 'CANNAE': S10.CN_PHASES, 'METAURUS': S11.ME_PHASES, 'ZAMA': S11.ZA_PHASES}
EVENTS = K.events('TREBIA', S10.TR_EVENTS) + K.events('CANNAE', S10.CN_EVENTS) + K.events('METAURUS', S11.ME_EVENTS) + K.events('ZAMA', S11.ZA_EVENTS)

# ---------------------------------------------------------------- the adopted bank: a check, not data
# battle -> (the river's feature id on its sheet, is (lat, lon) on the adopted side of the river's nearest point (qlat, qlon)?, unused)
def _right_of_ne(la, lo, qa, qo): return (lo - qo) * 80.0 - (la - qa) * 110.9 > -0.05      # south-east of a river that runs north-east: its right bank
BANK = {'TREBIA': ('TRE-RIV-TREBIA', lambda la, lo, qa, qo: lo < qo + 0.0005, None),
        'CANNAE': ('CAN-RIV-AUFIDUS', _right_of_ne, None),
        'METAURUS': ('MET-RIV-METAURUS', _right_of_ne, None)}
# rows that are rightly across the river: the Roman camp and the crossing at the Trebia, Placentia; at Cannae the camps of the left bank
BANK_FREE = {p['pos_id'] for p in POS if (p['battle_id'] == 'TREBIA' and (p['phase_from'] in ('PH-PW-TR1', 'PH-PW-TR2') or p['place_description'].startswith('Placentia')))
             or (p['battle_id'] == 'CANNAE' and p['unit_id'] == 'PW-CN-RGD')}

# ---------------------------------------------------------------- battles
def battle_row(bid, name, src, notes, km):
    B = BATTLES[bid]
    return dict(battle_id=bid, campaign_id=CAMP, parent_battle_id=None, name=name, start_earliest=B['first'], start_latest=B['last'], end_earliest=B['first'], end_latest=B['last'], lat=B['at'][0], lon=B['at'][1],
                coord_precision='battle', coord_source=src, wikidata_qid=None, cdb90_id=None, war_atlas_slug=None, notes=notes, extent_km=km)
BATTLE_ROWS = [
    battle_row('TREBIA', 'Battle of the Trebia', 'Drawn on the west bank of today\'s Trebbia (PWH-06, Morgan, 1 Dec 2026), about 600 m from the names index point PN-B-TREBIA, which was set on Goldsworthy\'s map (S199 p. 174).',
               'Dated to December 218 BCE: Polybius says about the winter solstice (3.72.3), Goldsworthy "late December" (S199 p. 173, his chapter heading), Lazenby about 22 or 23 December (S226 p. 56). No day is in an ancient source, so the month is shown. Wikidata id not looked up.', 14),
    battle_row('CANNAE', 'Battle of Cannae', 'Drawn on the right bank of today\'s Ofanto north-east of the hill of Cannae (PWH-04, Morgan, 1 Dec 2026), about 3 km from the names index point PN-B-CANNAE, which was set on Goldsworthy\'s map (S199 p. 201) beside a river whose old course is unknown.',
               'Dated 2 August 216 BCE by the Roman calendar of the time (Goldsworthy, S199 p. 197; Lazenby, S226 p. 77, from Aulus Gellius 5.17.5 and Macrobius 1.16.26); never converted (SR-44). Polybius gives no day. Wikidata id not looked up.', 8),
    battle_row('METAURUS', 'Battle of the Metaurus', 'Drawn on the right bank of today\'s Metauro about four miles above its mouth (PWH-17, Morgan, 1 Dec 2026). The field is not known. The names index point PN-B-METAURUS was moved to this reading by this session.',
               'Dated 22 June 207 BCE by the Roman calendar (Goldsworthy, S199 p. 242, his map\'s title; Lazenby, S226 p. 189: possibly, from Ovid, Fasti 6.770); never converted (SR-44). Neither Polybius nor Livy gives a day. Wikidata id not looked up.', 22),
    battle_row('ZAMA', 'Battle of Zama', 'An illustration in the plain of Draa el Metnan, south-west of El Kef (PWH-01, Morgan, 1 Dec 2026): no site is known. About 5 km from the names index point PN-B-ZAMA, inside its own 15 km.',
               'Dated to the year only, 202 BCE (Goldsworthy\'s map title, S199 p. 301). No ancient source read gives a day or a season; the autumn of the prompt and "19 October" are modern (PWH-73). The last fight of the war fell on the first day of the Saturnalia that December (Livy 30.36.8; Lazenby, S226 p. 227). Wikidata id not looked up.', 8),
]

# ---------------------------------------------------------------- playbacks: the texts
PB = {
    'TREBIA': dict(title='Battle of the Trebia, December 218 BCE', subtitle='Hannibal\'s first great victory in Italy: the river, the cold and the ambush', page='Battle of the Trebia (218 BCE) Playback', clock='The Trebia', base='218 BCE',
                   rom='Roman army', car='Hannibal\'s army', follow='[6000, 4300]', hold=(FT(-3.7, -6.7), FT(2.3, 3.1)),
                   note='Roman calendar: December, about the winter solstice (Polybius). No day is in the ancient sources.',
                   opening='Hannibal has crossed the Alps and beaten the Roman cavalry at the Ticinus. The consul Scipio, wounded, has fallen back across the Trebia (modern Trebbia) to the first hills, and the other consul, Sempronius Longus, has joined him. '
                           'Hannibal is camped across the river, about 40 stades away. Press play: the battle is told in seven phases. No source gives an hour or a place on the ground, so every position is drawn and marked doubtful.',
                   site='The battle is drawn on the west bank of the Trebbia, with the Roman camp east of the river near Rivergaro and Hannibal\'s by Campremoldo di Sopra, as Adrian Goldsworthy\'s map has them; J. F. Lazenby puts the fight on the same bank and says the exact place cannot be found. '
                        'A small cross marks the other reading, east of the river, which rests on Livy having the survivors cross the river to reach Placentia.',
                   numbers='The numbers are Polybius\'s: 36,000 Roman and allied foot and 4,000 horse against about 28,000 foot and over 10,000 horse. Livy gives the Romans 2,000 more. No source says how many elephants there were.',
                   map='The map is a WarMapper reconstruction: today\'s rivers from elevation data. The Trebbia is a gravel river that shifts its channels, so its line is good to a few hundred metres at best, and the watercourse where Mago hid cannot be identified. '
                       'Zoomed out, the sheet sits on the reconstruction of the Mediterranean for these wars. The i button lists each line with its source.'),
    'CANNAE': dict(title='Battle of Cannae, 2 August 216 BCE', subtitle='The double envelopment', page='Battle of Cannae (216 BCE) Playback', clock='Cannae', base='216 BCE',
                   rom='Roman army', car='Hannibal\'s army', follow='[3600, 2600]', hold=(FC(-1.7, -1.9), FC(1.5, 4.9)),
                   note='The day is the Roman calendar\'s, from later Roman writers, and is not converted to ours. Polybius gives no date.',
                   opening='Rome has put its largest army yet into the field under the consuls Varro and Paullus. Hannibal has seized the Roman depot at Cannae, in Apulia, and the consuls have followed him to the river Aufidus (modern Ofanto), where the armies have camped for days within sight of each other. '
                           'This morning it is Varro\'s turn to command. Press play: the battle is told in seven phases. No source gives an hour or a place on the ground, so every position is drawn and marked doubtful.',
                   site='The battle is drawn on the right bank of the Ofanto, north-east of the hill of Cannae, where Adrian Goldsworthy and J. F. Lazenby put it from Polybius: the Romans faced south with their right on the river. The river has changed its course since, and nobody knows where it ran that day, '
                        'so the lines are fitted to today\'s river. A small cross marks the other reading, on the left bank.',
                   numbers='The numbers are Polybius\'s: about 80,000 Roman foot (10,000 of them left in camp) and 6,000 horse against a little over 40,000 foot and 10,000 horse. Lazenby reckons the Roman line at about a kilometre and a half, far deeper than usual.',
                   map='The map is a WarMapper reconstruction: today\'s river and coast from elevation data. The Ofanto of 216 BCE ran somewhere else in this plain, and the camps are labels set from the distances Polybius gives, not found on the ground. '
                       'Zoomed out, the sheet sits on the reconstruction of the Mediterranean for these wars. The i button lists each line with its source.'),
    'METAURUS': dict(title='Battle of the Metaurus, 22 June 207 BCE', subtitle='Nero\'s march and the death of Hasdrubal', page='Battle of the Metaurus (207 BCE) Playback', clock='The Metaurus', base='207 BCE',
                     rom='Roman army', car='Hasdrubal\'s army', follow='[3600, 2600]', hold=(FM(-15.6, -6.6), FM(1.0, 3.6)),
                     note='The day is the Roman calendar\'s, taken from a line of the poet Ovid, and is not converted to ours. Neither Polybius nor Livy gives a date.',
                     opening='Hasdrubal has crossed the Alps with an army from Spain to join his brother Hannibal. The consul Livius and the praetor Porcius face him by Sena (modern Senigallia). Far to the south the other consul, Nero, has read Hasdrubal\'s captured letters, '
                             'slipped away from Hannibal with 7,000 picked men, marched the length of Italy and entered Livius\'s camp by night. Hasdrubal has guessed it. Press play: the battle is told in six phases. The field has never been found, so every position is drawn and marked doubtful.',
                     site='Nobody knows where on the Metauro this battle was fought. It is drawn on the right bank about four miles above the river\'s mouth, because Livy has Hasdrubal follow the bank upstream without finding a ford; J. F. Lazenby says only that it was south of the river, somewhere between Fano and Fossombrone. '
                          'Small crosses mark three other proposed sites.',
                     numbers='No ancient writer gives either army\'s strength. Polybius gives Hasdrubal ten elephants. The dead are 10,000 in Polybius and 56,000 in Livy.',
                     map='The map is a WarMapper reconstruction: today\'s rivers and coast from elevation data. The hill of the Gauls is simply the high ground above the bank at the place adopted. '
                         'Zoomed out, the sheet sits on the reconstruction of the Mediterranean for these wars. The i button lists each line with its source.'),
    'ZAMA': dict(title='Battle of Zama, 202 BCE', subtitle='Scipio and Hannibal: the last battle of the Second Punic War', page='Battle of Zama (202 BCE) Playback', clock='Zama', base='202 BCE',
                 rom='Scipio\'s army', car='Hannibal\'s army', follow='[4200, 3000]', hold=(FZ(-3.0, -2.7), FZ(3.9, 2.7)),
                 note='Roman calendar: the year only. No day or season is in the ancient sources read.',
                 opening='Scipio has carried the war to Africa, and Carthage has called Hannibal home from Italy. Hannibal has marched inland from Hadrumetum; Scipio, joined by the Numidian king Masinissa with 4,000 horse, has camped where there is water. '
                         'The two generals have met between the armies and parted without terms. Press play: the battle is told in seven phases. Where it was fought is not known: this map is an illustration of one possible field.',
                 site='This is an illustration of a possible field, not a located battlefield. The ancient writers put the fight near a town whose name is uncertain, and no site has been found. It is drawn in the plain of Draa el Metnan, south-west of El Kef in Tunisia, '
                      'which J. F. Lazenby calls a plausible hypothesis. Small crosses mark two other proposed places. Which way the armies faced is not recorded either: the Romans are drawn facing east.',
                 numbers='No ancient writer gives either army\'s strength, beyond Hannibal\'s more than eighty elephants and the 12,000 mercenaries of his first line. Polybius says the last lines to meet were about equal.',
                 map='The map is a WarMapper reconstruction of today\'s ground in the plain chosen for the illustration; the two camps are labels set about 30 stades apart, as Polybius says they were, and nothing more. '
                     'Zoomed out, the sheet sits on the reconstruction of the Mediterranean for these wars. The i button lists each line with its source.',
                 recon_note='This sheet is an illustration of one possible field of Zama: no site of the battle is known.'),
}

# labels: battle -> (text, other name, (lat, lon), level, kind, show, approximate, place_id)
LABELS = {
    'TREBIA': [('Placentia', 'Piacenza', (45.05259, 9.69766), 0, 'town', 'both', None, 'PN-PLACENTIA'), ('Trebia', 'Trebbia', (44.938, 9.603), 0, 'water', 'recon', None, 'PN-TREBIA'), ('Padus', 'Po', (45.092, 9.56), 0, 'water', 'recon', None, 'PN-PADUS'),
               ('Roman camp (possible site)', None, FT(-3.6, -6.3), 0, 'place', 'recon', 'yes', None), ('Hannibal\'s camp (possible site)', None, FT(2.25, 1.45), 0, 'place', 'recon', 'yes', None)],
    'CANNAE': [('Cannae', 'Canne della Battaglia', (41.29668, 16.15183), 0, 'town', 'both', None, 'PN-CANNAE'), ('Aufidus', 'Ofanto', (41.300, 16.118), 0, 'water', 'recon', None, 'PN-AUFIDUS'),
               ('Canusium', 'Canosa di Puglia', (41.22143, 16.06558), 1, 'town', 'both', None, 'PN-CANUSIUM'),
               ('Larger Roman camp (possible site)', None, FC(-1.55, 2.35), 0, 'place', 'recon', 'yes', None), ('Smaller Roman camp (possible site)', None, FC(-1.75, -0.2), 0, 'place', 'recon', 'yes', None),
               ('Hannibal\'s camp (possible site)', None, FC(0.5, 4.85), 0, 'place', 'recon', 'yes', None)],
    'METAURUS': [('Fanum Fortunae', 'Fano', (43.8449, 13.01692), 0, 'town', 'both', None, 'PN-FANUM-FORTUNAE'), ('Sena Gallica', 'Senigallia', (43.71498, 13.21799), 0, 'town', 'both', None, 'PN-SENA-GALLICA'),
                 ('Metaurus', 'Metauro', (43.751, 12.952), 0, 'water', 'recon', None, 'PN-METAURUS'), ('Roman camps by Sena (place not known)', None, FM(-14.9, -6.6), 1, 'place', 'recon', 'yes', None)],
    'ZAMA': [('Sicca', 'El Kef', (36.18057, 8.7122), 0, 'town', 'both', None, 'PN-SICCA'), ('Naraggara', 'Sakiet Sidi Youssef', (36.22344, 8.35608), 0, 'town', 'both', None, 'PN-NARAGGARA'),
             ('A possible field of Zama (illustration)', None, FZ(-0.2, -2.9), 0, 'place', 'recon', 'yes', None),
             ('Scipio\'s camp (illustration)', None, FZ(-2.75, 0.3), 0, 'place', 'recon', 'yes', None), ('Hannibal\'s camp (illustration)', None, FZ(2.75, -0.5), 0, 'place', 'recon', 'yes', None)],
}

# ---------------------------------------------------------------- sources (Sources and notes.xlsx)
def S(sid, title, author, date, typ, citation, verified, url, rights, notes, kind, status, host, site, offset=None):
    return {'source_id': sid, 'title': title, 'author': author, 'date': date, 'type': typ, 'citation': citation, 'page verified?': verified, 'url': url, 'rights': rights, 'notes': notes,
            'used_for': 'the Trebia, Cannae, the Metaurus, Zama (Punic Wars, Sessions 10 and 11)', 'kind': kind, 'war': 'PUN', 'rights_status': status, 'may_host': host, 'rights_checked': TODAY, 'site': site,
            'local_copy': None, 'page_offset': offset, 'part_of': None}
SOURCES = [
    S('S226', 'Hannibal\'s War: a military history of the Second Punic War', 'J. F. Lazenby', '1978', 'Modern scholarly secondary',
      'J. F. Lazenby, Hannibal\'s War: a military history of the Second Punic War (Warminster: Aris and Phillips, 1978)',
      'yes (1 Dec 2026): the page number is printed at the foot of the page. Printed page = PDF page - 20 at pp. 54-57 and 77-80, and PDF page - 30 at pp. 188-189, 218-219 and 227 (the plates fall between and carry no numbers)', None,
      'In copyright: cite by page, facts only; never host or copy. Morgan\'s copy came from a shadow library: never in the repository or the Project.',
      'Supplied by Morgan on 1 Dec 2026. Read for the four battles: the Trebia pp. 54-57; Cannae pp. 77-80; the Metaurus pp. 188-189; the site of Zama pp. 218-219 and the Saturnalia date p. 227. '
      'Not read: his narrative of Cannae after p. 80 and of Zama after p. 219, and his notes.', 'book', 'in copyright', 'no: cite', None, -20),
    S('S227', 'Livy, Ab urbe condita, Books 21-30, the Loeb text and translation (Perseus edition)', 'Livy; B. O. Foster (Books 21-22) and F. G. Moore (Books 23-30), editors and translators', 'c. 25 BCE; Loeb volumes 1929-1949',
      'Ancient narrative history (text and translation)',
      'Livy, Books XXI-XXII, ed. and trans. B. O. Foster (Loeb, 1929), and Books XXIII-XXX, ed. and trans. F. G. Moore (Loeb, 1940-1949), as encoded by the Perseus Digital Library '
      '(PerseusDL/canonical-latinLit, phi0914.phi001.perseus-eng1 and perseus-lat4)', 'n/a: cited by book, chapter and section', 'https://github.com/PerseusDL/canonical-latinLit',
      'The Perseus encoding is CC BY-SA; the Loeb volumes of 1929 are public domain in the US, those of the 1940s were not checked. Used for section numbers and facts only: nothing is quoted or hosted.',
      'Read 1 Dec 2026 for the section numbers of 21.48, 21.54-56, 22.44-50, 27.46-49, 30.29 and 30.32-35, which the Penguin translation (S202) does not print. One figure differs between the two: the Carthaginian dead at the Metaurus '
      'are 56,000 here (27.49.6) and 57,000 in the Penguin (PWH-59).', 'ancient text', 'not fully checked', 'no: cite', 'github.com'),
]
SOURCE_NOTES = {
    'S199': ' Sessions 10 and 11, 1 Dec 2026: read again for the four battles: p. 172 (Scipio\'s camp probably near Rivergaro), the Trebia map p. 174, the Cannae map and the site paragraph p. 201, the Metaurus pp. 241-242 (and its date in the map title), '
            'the Zama map p. 301 and p. 302 (site and forces). His narratives of the fighting at the Trebia, Cannae and Zama were not read again.',
    'S196': ' Sessions 10 and 11, 1 Dec 2026: the sections of 3.68-74, 3.107, 3.110-117, 11.1-3, 15.5-6, 15.9 and 15.11-14 were read in the Greek of the Perseus edition (Buettner-Wobst) for their numbers.',
    'S202': ' Sessions 10 and 11, 1 Dec 2026: the printed page is the PDF page less 2 (checked at p. 81, Livy 21.55). The pages cited for the four battles are those Sessions 8 and 9 recorded; the section numbers come from the Loeb text (S227).',
}
USED = ('S185', 'S196', 'S199', 'S202', 'S217')
GAZETTEER = {'PN-B-METAURUS': dict(lat=43.776, lon=13.012, precision_m=5000, modern_name='the right bank of the lower Metauro, about four miles above its mouth (the field is not known)',
                                   point_set_by='set by hand on the right bank about four miles above the river\'s mouth, by S. Angelo: the reading Morgan adopted on 1 Dec 2026 (PWH-17). '
                                                'Before that the point stood at La Lucrezia on the left bank (43.765, 12.94), the reading put to him in Session 3.')}

# ---------------------------------------------------------------- hypotheses
LAST = {b: max(p['pos_id'] for p in POS if p['battle_id'] == b) for b in BATTLES}
HIST = 'Sessions 10 and 11 (Fable), 1 Dec 2026: written with the battle rows.'
def Hy(hid, battle, qn, a, b, c, ev_for, ev_against, adopted, because, conf, rows, srcs, nxt, alt=None, status='Proposed', by='Claude (session default); Morgan to confirm', history=HIST):
    r = dict(hypothesis_id=hid, battle_id=battle, question=qn, reading_a=a, reading_b=b, reading_c=c, evidence_for=ev_for, evidence_against=ev_against, adopted_reading=adopted, adopted_because=because,
             confidence=conf, status=status, decided_by=by, decided_on=TODAY, reviewed_on=TODAY, rows=rows, source_ids=srcs, next_step=nxt, history=history)
    if alt: r.update(alt_playback=alt[0], alt_kind=alt[1], alt_readings=alt[2])
    return r
DEC = 'Session 3 (Opus), 30 Nov 2026: readings laid out for Morgan. Sessions 10 and 11 (Fable), 1 Dec 2026: Morgan decided (his answer to the session\'s first question); the battle is drawn on this reading.'
HYP_UPDATE = [
    dict(hypothesis_id='PWH-06', battle_id='TREBIA', adopted_reading='a) The west (left) bank.', status='Decided', decided_by='Morgan', decided_on=TODAY, reviewed_on=TODAY, confidence='low',
         reading_b='b) The east (right) bank: the reading that follows Livy, who has the garrison of the camp and the unarmed survivors cross the Trebia on rafts in the night to reach Placentia (21.56.8). No modern book read argues it.',
         adopted_because='Morgan, 1 Dec 2026. Two scholarly histories that cite the reports agree: Goldsworthy\'s map (S199 p. 174) and Lazenby (S226 p. 56: the Romans formed on the left bank), who adds that Scipio must have camped west of the river before he fell back across it (p. 54) '
                         'and that the exact place of the battle cannot be determined (p. 56).',
         source_ids='S196; S199; S202; S226; S227', next_step='Read Walbank\'s note on Polybius 3.72-74 and Kromayer for the east-bank argument (PWG-26).', history=DEC, rows='PN-B-TREBIA; PN-TREBIA; PW-TR01 to ' + LAST['TREBIA']),
    dict(hypothesis_id='PWH-04', battle_id='CANNAE', adopted_reading='a) The right (south) bank.', status='Decided', decided_by='Morgan', decided_on=TODAY, reviewed_on=TODAY, confidence='medium',
         adopted_because='Morgan, 1 Dec 2026. Goldsworthy (S199 p. 201 and map), Lazenby (S226 pp. 77-78: no reason to doubt Polybius, who has the smaller camp east of the ford, the army facing south and its right on the river) and O\'Connell (S200 pp. 143-144, as Session 3 read him) agree. '
                         'Livy has 2,000 fugitives reach the village of Cannae itself (22.49.13), which stood on the right bank. The lines are fitted to today\'s river because the course of 216 BCE is unknown.',
         source_ids='S196; S199; S200; S202; S226; S227', history=DEC, rows='PN-B-CANNAE; PN-CANNAE; PN-AUFIDUS; PW-CN01 to ' + LAST['CANNAE']),
    dict(hypothesis_id='PWH-17', battle_id='METAURUS', adopted_reading='b) The right bank, about four miles above the mouth, by S. Angelo.', status='Decided', decided_by='Morgan', decided_on=TODAY, reviewed_on=TODAY, confidence='low',
         evidence_for='Livy 27.47.9-11 (S227): Hasdrubal marches at night for the river, one guide swims it, and he follows the bank upstream looking for a ford and finds none as the banks rise: so he had not crossed when he was caught. '
                      'Lazenby (S226 pp. 188-189): there is little doubt the ancient sources thought he went astray up the right bank; the battle was south of the river, somewhere between Fano and Fossombrone, across from the Via Flaminia; at least six sites south of the river have been proposed and none can be fixed. '
                      'Henderson (S206): S. Angelo, on the right bank about four miles from the mouth, is one of his two candidates.',
         evidence_against='Goldsworthy p. 241 (S199): the site is unknown and the suggestions vary widely. Henderson (S206) leans to La Lucrezia on the left bank, which needs Hasdrubal to have crossed, and argues from Nero\'s timings against any site beyond Fossombrone. '
                          'Lazenby names no site of his own.',
         adopted_because='Morgan, 1 Dec 2026, on this session\'s reading of Livy 27.47 and Lazenby pp. 188-189: a right-bank site. Which right-bank site is not settled by any source: S. Angelo is Henderson\'s, and the point is set on the high ground above the bank there on today\'s elevation.',
         alt_readings='La Lucrezia (left bank, Henderson): 43.765, 12.940 | Fossombrone to Furlo (the old tradition): 43.690, 12.800 | Montemaggiore al Metauro (right bank, further up): 43.734, 12.948',
         source_ids='S199; S202; S206; S226; S227', next_step='Read Lazenby\'s note 47 for the six right-bank sites, and Kromayer.', history=DEC, rows='PN-B-METAURUS; PN-METAURUS; PW-ME01 to ' + LAST['METAURUS']),
    dict(hypothesis_id='PWH-01', battle_id='ZAMA', adopted_reading='a) The plain of Draa el Metnan, drawn as an illustration of a possible field.', status='Decided', decided_by='Morgan', decided_on=TODAY, reviewed_on=TODAY, confidence='low',
         reading_a='a) The plain of Draa el Metnan, a little south of the road from Sidi Youssef to El Kef, near where the road from Kasserine joins it, about 27 km from Sidi Youssef: Lazenby (S226 p. 218), read directly on 1 Dec 2026, calls it a plausible hypothesis.',
         evidence_against='Goldsworthy p. 302 (S199): the battlefield cannot be located with any certainty, though it was clearly somewhere west of Zama. Lazenby (S226 p. 218): the ground round Sidi Youssef is too hilly for the battle; the Draa el Metnan reading cannot be squared with a camp at Sidi Youssef, '
                          'so either Scipio\'s Naraggara was not there or Livy turned Polybius\'s unknown Margaron into the better-known name.',
         adopted_because='Morgan, 1 Dec 2026: the sheet is an illustration of a possible field and is labelled so. Lazenby (S226 p. 218) gives this plain as a plausible hypothesis; the fight is drawn on the levellest ground there on today\'s elevation, about 5 km south-east of the names index point.',
         alt_readings='Siliana plain (the Picards): 36.08, 9.37 @ 36.06, 8.99 | Near Naraggara (Livy\'s camp): 36.224, 8.356',
         source_ids='S196; S199; S202; S211; S226; S227', next_step='Read Lazenby\'s note 29 and Kromayer and Veith for the plain\'s own argument.', history=DEC, rows='PN-B-ZAMA; PN-ZAMA; PN-NARAGGARA; PN-MARGARON; PW-ZA01 to ' + LAST['ZAMA']),
]
HYP = [
    Hy('PWH-59', 'METAURUS', 'The Metaurus: the dead',
       'a) Not fewer than 10,000 Carthaginians and Celts and about 2,000 Romans killed (Polybius 11.3.3).',
       'b) 56,000 of the enemy killed and 5,400 taken, about 8,000 Romans and allies killed, over 4,000 Roman prisoners freed (Livy 27.49.6-8, the Loeb text, S227); the Penguin translation prints 57,000 (S202 p. 493, as Sessions 8 and 9 read the page image).', None,
       'Polybius is the earlier writer and his figure the smaller. Goldsworthy (S199 p. 242) thinks Hasdrubal had significantly fewer than the Romans\' 40,000 or so, which Livy\'s figure cannot fit.',
       'Livy says no battle of the war killed so many and sets it against Cannae (27.49.5).', 'a) Polybius\'s figures in the texts, with Livy\'s beside them.',
       'The earlier writer; a figure the modern books can accept. Proposed by Sessions 8 and 9 (claude/punic-wars-session8-9-events.md), loaded here with the battle: Session 12 skips it.', 'low', 'PWE-ME6; PH-PW-ME6', 'S196; S199; S202; S227', None),
    Hy('PWH-63', 'TREBIA', 'The Trebia: where the camps were, and how the survivors reached Placentia',
       'a) The Roman camp east of the river near Rivergaro and Hannibal\'s west of it by Campremoldo di Sopra, both marked as possible sites (Goldsworthy, S199 p. 172 and map p. 174).',
       'b) The Roman camp possibly near Pieve Dugliara and Hannibal\'s possibly near Sarturano, about seven kilometres apart (Lazenby, S226 p. 54).',
       'c) A Roman camp west of the river and a battle east of it: the reading Livy\'s night crossing on rafts would need (21.56.8). Not argued in a book read.',
       'Polybius 3.68.5-7: Scipio crossed the Trebia and camped on the first hills; Hannibal camped about 40 stades away. 3.72.8: Hannibal formed about eight stades before his camp. a) and b) differ by two or three kilometres and put the battle on the same bank.',
       'Livy 21.56.8-9: the garrison of the camp and the survivors crossed the Trebia on rafts in the night, and Scipio led them to Placentia. On a west-bank battle the camp was already on Placentia\'s side of the river. Polybius has the ten thousand cut off from their camp by the river (3.74.5) and go straight to Placentia. '
       'No trace of either camp is known.',
       'a) Goldsworthy\'s sites, drawn from the distances Polybius gives; Lazenby\'s named beside them.', 'The index point was set on Goldsworthy\'s map in Session 3, and the two histories agree on the bank. The camps are labels marked approximate; the march of the ten thousand to Placentia is drawn and says so.', 'low',
       'PW-TR01 to PW-TR17; ' + LAST['TREBIA'], 'S196; S199; S226; S227', 'Read Walbank on Polybius 3.68 and 3.74 for how the ten thousand crossed back.'),
    Hy('PWH-64', 'TREBIA', 'The Trebia: where the elephants stood',
       'a) In front of the two wings of the foot: Polybius 3.72.9 as Lazenby reads him (S226 p. 56); they then pressed the Roman wings in front (3.74.2).',
       'b) Outside the cavalry wings (Livy 21.55.2); then at the centre, and driven by Hannibal to the far left against the Cenomani (21.55.9-56.1).',
       'c) In front of the cavalry (Appian, Hannibalic War 7, as Lazenby reports him, p. 56). Goldsworthy\'s map (S199 p. 174) draws them at the ends of the line of foot.',
       'Polybius 3.74.2 has the Roman wings pressed in front by the elephants and on the flanks by the light troops, which fits a).', 'Livy and Appian each put them elsewhere.',
       'a) In front of the wings of the foot.', 'Polybius, as a scholarly history reads him (Lazenby p. 56).', 'low', 'PW-TR-ELL; PW-TR-ELR', 'S196; S199; S226; S227', None),
    Hy('PWH-65', 'TREBIA', 'The Trebia: the numbers',
       'a) Romans: 16,000 citizens and 20,000 allies on foot, 4,000 horse, of whom 6,000 javelin men went out first. Hannibal: about 20,000 foot, 8,000 spearmen and slingers, over 10,000 horse, and Mago\'s 2,000 (Polybius 3.71.9, 3.72.2, 3.72.7-13).',
       'b) Romans: 18,000 citizens, 20,000 Latin allies and the Cenomani besides (Livy 21.55.4), which Lazenby thinks probably a slip (S226 p. 56). Hannibal: about 8,000 Baliares and light troops, 10,000 horse (21.55.2).', None,
       'Polybius calls 16,000 and 20,000 the full strength of two consular armies together (3.72.12).', 'Lazenby (p. 56): if Polybius is right, over 14,000 Celts had joined Hannibal since he reached Italy with 20,000 foot and 6,000 horse.',
       'a) Polybius\'s figures in the texts, with Livy\'s beside them.', 'The earlier writer; Lazenby follows him.', 'low', 'PWE-TR3', 'S196; S226; S227', None),
    Hy('PWH-66', 'CANNAE', 'Cannae: where the three camps were',
       'a) The larger Roman camp and Hannibal\'s on the left bank, the smaller Roman camp on the right bank: Lazenby (S226 p. 78) and Goldsworthy\'s map (S199 p. 201), from Polybius 3.110.8-10 and 3.111.11.',
       'b) Livy says only that the smaller camp was across the Aufidus and that the enemy had no post on that further bank (22.44.1-3).', None,
       'Polybius: two thirds of the army by the river, a third across it east of the ford, about ten stades from the larger camp and a little more from the enemy; Hannibal then camped on the same side of the river as the larger Roman camp. '
       'On the day Varro took the men of the larger camp over the river (3.113.2) and Hannibal crossed too (3.113.6).', 'Goldsworthy\'s map marks the line of the river in 216 BCE as unknown, so "left bank" and "right bank" are those of a course nobody has drawn. No trace of any camp is known.',
       'a) As Lazenby and Goldsworthy have them, set against today\'s river.', 'Two scholarly histories that cite Polybius agree. The camps are labels marked approximate.', 'low', 'PW-CN-RGD', 'S196; S199; S226; S227', None),
    Hy('PWH-67', 'CANNAE', 'Cannae: the numbers and the dead',
       'a) Romans about 80,000 foot and a little over 6,000 horse, 10,000 of the foot left in camp; Hannibal about 10,000 horse and a little over 40,000 foot. Roman dead about 70,000, 10,000 taken in the camp, about 3,000 foot and 370 horse escaped; '
       'Hannibal\'s dead about 4,000 Celts, 1,500 Iberians and Libyans, 200 horse (Polybius 3.113.5, 3.114.5, 3.117.2-11).',
       'b) Hannibal 40,000 foot and 10,000 horse (Livy 22.46.6). Roman dead 45,500 foot and 2,700 horse; 3,000 foot and 1,500 horse taken; 7,000 fled to the smaller camp, 10,000 to the larger, 2,000 to the village of Cannae; about 50 horsemen with Varro (22.49.13-18, 22.50.3).',
       'c) Lazenby (S226 pp. 79-80): at most about 70,000 Roman foot on the field, some 55,000 of the line and 15,000 light troops, on a front of about a kilometre and a half; about 2,400 Roman and 3,600 allied horse.',
       'Polybius is the earlier writer. Livy\'s 10,000 in the larger camp matches the 10,000 Polybius says were left there.', 'Polybius\'s 70,000 dead leaves almost no survivors, though legions were later formed from them; Livy\'s lower figures are the ones most modern books prefer (not checked in a book read here).',
       'a) Polybius\'s figures in the texts, with Livy\'s dead beside them.', 'Morgan\'s rule: what the best source gives, with the other reading beside it.', 'low', 'PWE-CN1; PWE-CN7', 'S196; S226; S227', 'Read Goldsworthy pp. 205-214 and Lazenby pp. 84-85 on the losses.'),
    Hy('PWH-68', 'CANNAE', 'Cannae: who commanded where, and where the allied foot stood',
       'a) Polybius 3.114.6-7: Paullus the Roman right, Varro the left, Atilius and Servilius (the consuls of the year before) the centre; Hasdrubal the Carthaginian left, Hanno the right, Hannibal with Mago the centre.',
       'b) Livy 22.45.8, 22.46.7: Paullus the right, Varro the left, Servilius the centre; Hasdrubal the left, Maharbal the right. He puts the allied foot on the left of the Roman foot (22.45.7) and names Minucius among the dead (22.49.16).',
       'c) Lazenby (S226 p. 80): each legion more likely had its own allied cohorts beside it; he follows Polybius for the commanders and notes that Livy had sent Atilius back to Rome (22.40.6).',
       'Polybius is the earlier writer and names four Roman commanders.', 'Livy has Hasdrubal commanding on the wing where the Numidians fought (22.48.5), against his own order of battle.',
       'a) Polybius\'s commanders; the foot drawn as one body.', 'The earlier writer. The foot is one symbol because Polybius gives it as one line.', 'low', 'PW-CN-RINF; PW-CN-NUM', 'S196; S226; S227', None),
    Hy('PWH-69', 'METAURUS', 'The Metaurus: Hasdrubal\'s line and the elephants',
       'a) Livy 27.48.5-7: Gauls on the left on a hill, Ligurians in the centre behind the elephants, Hasdrubal and the Spaniards on the right.',
       'b) Polybius 11.1.2-3: Iberians and Celts drawn up deep on a short front, ten elephants in front, Hasdrubal in the middle behind them, the attack made on the Roman left. He names no Ligurians.',
       'c) Lazenby (S226 p. 189): the Celts were left on the hill where the camp was begun and the Spaniards massed on the right with the elephants before their right, since Polybius has Nero strike the flank "by the elephants" (11.1.7); Livy is probably wrong about the Ligurians and the elephants.',
       'Both writers put the hard fighting on the Carthaginian right and the difficult ground on its left. Goldsworthy (S199 p. 242) thinks Polybius may have counted the Ligurians with the Spaniards.', 'Appian gives fifteen elephants (as Goldsworthy reports, p. 242).',
       'a) Livy\'s three bodies, with the elephants before the centre and the inner part of the right.', 'Livy\'s is the fuller order and does not contradict Polybius on where the fight was. The elephants are drawn between the two readings and the row says so.', 'low',
       'PW-ME-HG; PW-ME-HL; PW-ME-HS; PW-ME-HE', 'S196; S199; S226; S227', None),
    Hy('PWH-70', 'METAURUS', 'The Metaurus: where the armies had faced each other before the night march',
       'a) By Sena, the camps about 500 paces apart (Livy 27.46.4).', 'b) At the river Cesano, some 20 km from the Metaurus (Lazenby allows it, S226 p. 188).',
       'c) At Fanum, Hasdrubal never having crossed the Metaurus (a view Lazenby reports and rejects, p. 188).',
       'Livy names Sena. The Cesano runs between Sena and the Metaurus.', 'A camp by Sena puts a long night march before the river; Lazenby (p. 188) notes the men had some twenty kilometres to go before they reached it.',
       'a) By Sena, as Livy says.', 'The one ancient statement. The rows at Sena are stated and low: where by the town is not said.', 'low', 'PW-ME01 to PW-ME05', 'S226; S227', None),
    Hy('PWH-71', 'ZAMA', 'Zama: where Polybius and Livy differ on the order and the fight',
       'a) Polybius 15.11.1-3: elephants; 12,000 mercenaries (Ligurians, Celts, Balearic islanders, Moors); Libyans and Carthaginians; the army from Italy more than a stade behind. Laelius\'s charge routs the Carthaginian horse as the elephants flee (15.12.5).',
       'b) Livy 30.33.4-8: the same lines, with a legion of Macedonians in the second, and the third called Italians, most of them Bruttians, there under compulsion. The elephants, driven back, themselves put the Carthaginian horse on the right to flight (30.33.15-16).',
       'c) Livy 30.34.5-8 has the second line shut its ranks against the fleeing first; Polybius has the mercenaries attack it and gives the levelled spears to the third line (15.13.9).',
       'Polybius is the earlier writer and Livy follows him closely for most of the battle.', 'No Macedonian legion is in Polybius.',
       'a) Polybius.', 'The earlier writer.', 'low', 'PW-ZA-LIBC; PW-ZA-VET; PW-ZA-CCAV', 'S196; S227', 'Read Lazenby pp. 220-225 and Goldsworthy pp. 303-307 on the Macedonians.'),
    Hy('PWH-72', 'ZAMA', 'Zama: how Scipio\'s single line stood in the last phase',
       'a) Hastati in the middle, principes next to them on either side, triarii outside (the usual drawing).', 'b) Polybius says only that he closed up the principes and the triarii on either wing and brought them level with the hastati (15.14.4-5); Livy the same (30.34.11).', None,
       'Both writers put the hastati in the middle.', 'Neither says which of the two lines stood outside the other, or whether each was divided evenly.',
       'a) Principes inside, triarii outside, each line halved.', 'Drawn so the move can be seen; the rows say it is drawn.', 'low', 'PW-ZA-PRL; PW-ZA-PRR; PW-ZA-TRL; PW-ZA-TRR', 'S196; S227', None),
    Hy('PWH-73', 'ZAMA', 'Zama: the date and the numbers',
       'a) The year 202 BCE, with no day or season: Polybius, Livy and Goldsworthy (S199 p. 301, map title).', 'b) The autumn of 202, or 19 October: modern, and in no book read for this session.',
       'c) Numbers: Appian gives Hannibal 50,000 and Scipio 23,000 foot and 1,500 horse besides Masinissa\'s men, which Goldsworthy does not trust (S199 p. 302); Polybius gives only the elephants, the 12,000 mercenaries and Masinissa\'s 6,000 foot and 4,000 horse.',
       'Livy puts the war\'s last fight, against Vermina, on the first day of the Saturnalia that December (30.36.8; Lazenby, S226 p. 227: 12 December by the Roman calendar), so the battle was some weeks earlier.', 'The prompt and Sessions 8 and 9 wrote "autumn 202"; no source for the season was found.',
       'a) The year only on the clock; no number shown for either army.', 'Morgan\'s rule of 30 Nov 2026: dates at the precision the sources give.', 'low', 'ZAMA (Battles); zama (Playbacks)', 'S196; S199; S226; S227', 'Find the source of the autumn dating (the eclipse some writers mention) before printing a season.'),
]

GAPS = [
    ('PWG-24', None, 'The rivers of the four fields are today\'s, not those of the battles', 'The Trebbia shifts within a gravel bed a kilometre wide; the Ofanto\'s course by Cannae in 216 BCE is unknown; the Metauro has moved. The lines are valley floors from elevation data, rated low, and the battles are fitted to them.',
     'Read the geomorphology of the lower Ofanto and the Trebbia fan; look for the Italian IGM historical sheets the prompt names.'),
    ('PWG-25', None, 'The camps are labels set from distances, and the villages the books name were not checked against a gazetteer', 'Rivergaro, Pieve Dugliara, Campremoldo di Sopra, Sarturano and S. Angelo are named by Goldsworthy, Lazenby and Henderson; their points were not looked up in GeoNames, so the camp labels are placed from the distances Polybius gives and the lie of the ground, good to about 3 km.',
     'Look the villages up (GeoNames, CC BY) and move the labels if they are more than a kilometre out.'),
    ('PWG-26', None, 'The modern books were read only on the pages cited', 'Lazenby\'s Hannibal\'s War was read on pp. 54-57, 77-80, 188-189, 218-219 and 227; Goldsworthy on pp. 172, 174, 201, 241-242 and 301-302. Their narratives of the fighting at Cannae and Zama, their notes, '
     'Walbank\'s commentary on Polybius Book 3, Kromayer and Veith, and O\'Connell were not read for these rows.', 'Read them before the Opus audit, above all Walbank on 3.72-74 and 3.113-117.'),
    ('PWG-27', None, 'Appian was not read for any of the four battles', 'His Hannibalic War (the Trebia, Cannae, the Metaurus) and his African book (Zama) are cited only as Lazenby and Goldsworthy report them.', 'Read Appian, Hann. 7, 19-26, 52 and Lib. 40-47.'),
    ('PWG-28', 'ZAMA', 'Zama is an illustration: nothing on its sheet is evidence', 'The plain, the facing of the armies and the two camps are drawn. A reader could take the map for a located battlefield; the title, the details panel, the opening text and a label on the map all say it is not.',
     'If a site is ever argued from the ground, redraw. Morgan may prefer a plain diagram with no map under it.'),
]
