"""Punic Wars, Chapter 3, section 3a (the consuls' war, early 149 to spring 147 BCE): the rows Session 13 step 2 places (2 Dec 2026, Opus).

  python3 -I pipeline/punic_ch3_session13_rows_2026_12_02.py

Session 13 step 1 (claude/punic-wars-session13-events.md) listed the events and Morgan approved the list "as written" about noon on 2 Dec 2026
(claude/punic-wars-session13-approval.md): all 42 rows for 3a, the tier 2 rows drawn, the hypotheses as proposed. This is step 2: every event and
every waypoint put on the ground, each movement tied to its events (the connection rule, SR-33), the routes kept to their element (SR-46), the
legs and callouts written. It writes CSV files into pipeline/punic_ch3_session13_rows/; pipeline/punic_ch3_session13_load_3a_2026_12_02.py loads them.

Read on the page for this step (public domain): Appian, Libyca 74-117 (White, in the Perseus encoding, with the Greek of section 94); Zonaras
9.26-29 (Cary's Loeb, Dio vol. II pp. 367-393, on LacusCurtius); Florus 1.31 (Forster's Loeb, pp. 137-141, on LacusCurtius); Orosius 4.22-23
(Zangemeister's Latin, The Latin Library); Livy, Periochae 49-51 (the Latin, The Latin Library). Goldsworthy and the Hoyos Companion are cited as
Session 13 read them (printed pages); they were not reopened here.

Every place on the ground is inferred and low unless a source names the town and the names index identifies it as certain; then stated and medium.
Nothing is high. The ancient sources give no day in this war: what is printed is the season or the year; the day is the playback's ordering only.
"""
import csv, heapq, json, math, os

import numpy as np
import shapely
from shapely.geometry import LineString, Point, shape
from shapely.ops import unary_union

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
GAZ = os.path.join(ROOT, 'data', 'WarMapper battle data', 'csv', 'Sources and notes', 'Gazetteer.csv')
MED = os.path.join(ROOT, 'data', 'recon', 'med-ancient.geojson')
OUT = os.path.join(HERE, 'punic_ch3_session13_rows'); os.makedirs(OUT, exist_ok=True)
POLY, APP, ZON, PER, GOLD, HOY, PLE, FLOR, OROS, PERL = 'S196', 'S203', 'S216', 'S229', 'S199', 'S201', 'S186', 'S235', 'S236', 'S237'

g = {r['place_id']: r for r in csv.DictReader(open(GAZ, encoding='utf-8'))}
P = {}


def gz(key, pid, prec=None, basis=None, at=None):
    r = g[pid]; la, lo = at or (float(r['lat']), float(r['lon']))
    P[key] = dict(place_id=pid, lat=la, lon=lo, prec=int(prec or r['precision_m'] or 1000),
                  basis=basis or 'Names index %s (%s; %s)' % (pid, r['modern_name'], r['point_set_by'] or 'Pleiades representative point (S186)'),
                  named=basis is None and at is None and r['ident_status'] == 'certain')


def pt(key, lat, lon, prec, basis, pid='', named=False): P[key] = dict(place_id=pid, lat=lat, lon=lon, prec=prec, basis=basis, named=named)


for k, pid in {'carthage': 'PN-CARTHAGO', 'utica': 'PN-UTICA', 'lilybaeum': 'PN-LILYBAEUM', 'aspis': 'PN-ASPIS', 'cirta': 'PN-CIRTA'}.items():
    gz(k, pid)
gz('cornelia', 'PN-CASTRA-CORNELIA', 2000)   # probable: inferred (Orosius 4.22.1 and Appian name the camp; the site is not certain)

# New names index rows (Session 13 section 8; points from Pleiades, read on 2 Dec 2026 from its JSON)
PLE_PT = "Pleiades representative point (S186), read from the place's JSON on 2 Dec 2026"
NEW = [  # key, id, kind, ancient, modern, country, lat, lon, prec, status, basis, pleiades id
    ('acholla', 'PN-ACHOLLA', 'town', 'Acholla (Greek Acholla; also Acylla)', 'Henchir Botria, near Chebba', 'Tunisia', 35.078973, 11.019749, 1000, 'certain',
     'Appian 94 (the Greek: Acholle) names it among the towns that supplied the Romans; ' + PLE_PT + ' (324653, Barrington 33 H2)', '324653'),
    ('thapsus', 'PN-THAPSUS', 'town', 'Thapsus', 'Ras Dimass, Bekalta', 'Tunisia', 35.621369, 11.042709, 1000, 'certain',
     "Appian 94 names it (the Greek: Thapsos; White's English prints 'Saxo'); " + PLE_PT + ' (324827)', '324827'),
    ('leptis', 'PN-LEPTIS-MINOR', 'town', 'Leptis (Minor)', 'Lamta', 'Tunisia', 35.678102, 10.866332, 1000, 'certain',
     'Appian 94 names Leptis among the five towns; the Leptis of the Sahel, by Hadrumetum and Thapsus, not Lepcis Magna; ' + PLE_PT + ' (324767, Lepti Minus)', '324767'),
    ('neapolis', 'PN-NEAPOLIS-AFR', 'town', 'Neapolis', 'Nabeul', 'Tunisia', 36.440338, 10.718354, 1500, 'certain',
     'Zonaras 9.29 names the town Piso razed (Appian 110 leaves it unnamed); ' + PLE_PT + ' (315093). A new slug: PN-NEAPOLIS is Naples', '315093'),
    ('neph_camp', 'PN-B-NEPHERIS', 'camp', "Hasdrubal's camp at Nepheris", 'near Henchir Bou Beker', 'Tunisia', 36.615106, 10.383068, 5000, 'disputed',
     "Appian 102-103, 108, 126: Hasdrubal's strong camp at Nepheris, beyond a river; drawn at the Nepheris point (Pleiades 315094, Barrington 32 F3) with a 5 km circle (PWH-12)", ''),
]
for k, pid, kind, anc, mod, ctry, la, lo, pr, st, b, _ in NEW:
    pt(k, la, lo, pr, 'Proposed names index %s (%s): %s' % (pid, mod, b), pid, named=(st == 'certain'))
P['neph_camp']['named'] = False

# Hippagreta: Bizerte, low (Morgan, 2 Dec 2026, PWH-81 a). A names index row of its own (PN-HIPPAGRETA, added by the loader), so that the
# Hippo Diarrhytus label on every other map is unchanged.
pt('hippo', 37.285, 9.850, 10000, "Hippagreta, read as Bizerte (Hippo Diarrhytus, PN-HIPPO-DIARRHYTUS; Le Bohec, Hoyos Companion p. 439), rated low: Appian 110 puts it "
   "between Carthage and Utica and Pleiades leaves it unlocated (430364951) (PWH-81, decided by Morgan on 2 Dec 2026). The point is on the regional map's land at Bizerte", 'PN-HIPPAGRETA')

# Places on the ground no source names closely: an inference, rated low
pt('utica_hbr', 37.080, 10.060, 3000, "Off Utica, where the fleet lay (Polybius 36.6.1; Appian 75, 78); the ancient shore is the regional map's correction (S187)")
pt('off_carth', 36.860, 10.360, 3000, 'At anchor off the city (Appian 90: Censorinus with 20 quinqueremes); not located closer')
pt('mani_camp', 36.865, 10.238, 3000, "Manilius's camp on the isthmus (Appian 97); drawn by the camp Scipio made in 147 (the siege's row PW-CA01), since Appian puts both on the isthmus; "
   "Le Bohec puts it north-west, beyond Sidi Daoud (Hoyos Companion p. 439) (PWH-80)")
pt('cens_lake', 36.842, 10.288, 2500, "Censorinus's camp on the lake under the walls (Appian 97); not located: drawn on the lake's north shore below the wall across the isthmus. "
   "Le Bohec has it first toward Kheredine (Hoyos Companion p. 439) (PWH-80)")
pt('lake_fleet', 36.832, 10.285, 2500, "The fleet in the Lake of Tunis by Censorinus's camp (Appian 97-98; Zonaras 9.27: the stay in the lake damaged it); not located")
pt('assault', 36.847, 10.282, 5000, "The first assaults: Manilius against the wall across the isthmus, Censorinus against the angle by the taenia (Appian 97); "
   "the circle takes in both (the wall's line is not known: PWH-79)")
pt('wall_isth', 36.856, 10.262, 2500, "The wall across the isthmus, as the siege's sketch draws it (PWH-79: the line is not known)")
pt('angle', 36.838, 10.303, 2000, "The low, neglected angle where the wall turns along the taenia toward the harbour (Appian 95, 97-98); not located")
pt('lake_c', 36.815, 10.260, 8000, "The camps round the Lake of Tunis in 149 (Appian 97): the circle takes in both Roman camps and Hasdrubal's across the lake")
pt('has_lake', 36.770, 10.230, 4000, "Hasdrubal's camp behind the Romans across the lake, not far off (Appian 97); not located: drawn south-west of the lake")
pt('wood', 36.762, 10.262, 4000, "Across the lake, where Censorinus's men cut timber (Appian 97); not located")
pt('sea_camp', 36.836, 10.318, 2000, "Censorinus's new camp by the sea, after the Dog Star (Appian 99); not located: drawn on the shore south of the harbours")
pt('sea_station', 36.818, 10.330, 2500, "The fleet's station by the sea, where the fire-ships reached it (Appian 99); not located")
pt('forage', 36.800, 10.120, 10000, "Foraging inland, toward Tunes (Appian 100: he turned to the mainland); not located")
pt('fort', 36.917, 10.290, 4000, "Manilius's fort on the shore where his supply ships came in (Appian 100-101); not located: drawn on the north shore of the peninsula, "
   "the nearest open sea to his camp on the regional map. Whether the Sebkha er-Riana was open water then is not known (PWG-33)")
pt('neph_appr', 36.700, 10.300, 8000, 'On the road to Nepheris, among crags, gorges and thickets (Appian 102); not located')
pt('b_neph_river', 36.632, 10.372, 5000, "The river bed a third of a mile from Hasdrubal's camp, with few and narrow fords (Appian 102-103); not located (PWH-12)")
pt('phameas_raid', 36.740, 10.200, 8000, 'Where Phameas fell on the column coming back from Nepheris (Appian 104); not located')
pt('mani_neph148', 36.648, 10.360, 5000, "Manilius's fortified camp before Nepheris in 148 (Appian 108); not located")
pt('aspis_sea', 36.845, 11.130, 3000, 'Off Aspis, for the attack from the sea (Appian 110)')
pt('off_cliffs', 36.875, 10.360, 1500, "Off the cliffs of Cape Carthage, where Mancinus's ships lay and Scipio's came in (Appian 113-114)")
pt('cliffs', 36.870, 10.348, 1500, "A stretch of wall above continuous cliffs (Appian 113); Zonaras 9.29 calls the place Megalia, inside the wall on a cliff reaching down to the sea. "
   "Drawn at the cliffs of Sidi Bou Said; La Marsa (Le Bohec, Hoyos Companion p. 440) is the dagger (PWH-83)")
pt('sc_camp', 36.8625, 10.2350, 3000, "Scipio's camp not far from Carthage (Appian 114), as the siege draws it (its row PW-CA01): where 3a ends and 3b begins")
pt('car_camp', 36.8640, 10.2540, 2000, "The Carthaginian camp five stades from the walls (Appian 114), as the siege draws it (its row PW-CA04)")
pt('b_siege', 36.8632, 10.2445, 3000, 'Before Carthage, between the two camps of spring 147: the siege is the next section')


# ---------------------------------------------------------------- events (the approved list, claude/punic-wars-session13-events.md section 3)
def iso(y, m, d): a = 1 - y; return '-%04d-%02d-%02d' % (-a, m, d) if a < 0 else '%04d-%02d-%02d' % (a, m, d)
def D(s): y, m, d = s; return iso(y, m, d)


E = []
def ev(i, kind, name, a, b, show, prec, place, src, sids, result='', dagger='', hyp='', callout='', control=None, drawn=True, season='', ships=''):
    E.append(dict(id=i, sec='3a', kind=kind, name=name, a=a, b=b, show=show, prec=prec, place=place, src=src, sids=sids, result=result, dagger=dagger, hyp=hyp,
                  callout=callout, control=control, drawn=drawn, season=season, ships=ships))


Y = lambda y: ((y, 1, 1), (y, 12, 31))
S149 = 'spring 149'
# Opening state (who held what in early 149), one row per place (Session 13 section 3; Appian 94)
OPEN = [('PWP-00m', 'carthage', 'Carthage at the start', 'CAR', 'Appian 74-75', APP, None),
        ('PWP-00n', 'utica', 'Utica at the start', 'CAR', 'Appian 75; Polybius 36.3', f'{APP}; {POLY}', "Carthage's ally until it gives itself up to Rome (PWE-103)."),
        ('PWP-00o', 'aspis', 'Aspis at the start', 'CAR', 'Appian 110', APP, 'Held for Carthage: it beats off Piso in 148.'),
        ('PWP-00p', 'hippo', 'Hippagreta at the start', 'CAR', 'Appian 110-111', APP, "Held for Carthage: it beats off Piso in 148. Hippagreta drawn at Bizerte, low (PWH-81)."),
        ('PWP-00q', 'neph_camp', 'Nepheris at the start', 'CAR', 'Appian 102, 126', APP, None),
        ('PWP-00r', None, 'Hadrumetum at the start', 'ROM', 'Appian 94', APP, 'On Rome\'s side from the first weeks: one of the five towns the Romans drew supplies from (Appian 94). When it went over is not told.'),
        ('PWP-00s', 'leptis', 'Leptis at the start', 'ROM', 'Appian 94', APP, 'On Rome\'s side from the first weeks (Appian 94). When it went over is not told.'),
        ('PWP-00t', 'thapsus', 'Thapsus at the start', 'ROM', 'Appian 94 (the Greek: Thapsos)', APP, 'On Rome\'s side from the first weeks (Appian 94). When it went over is not told.'),
        ('PWP-00u', 'acholla', 'Acholla at the start', 'ROM', 'Appian 94', APP, 'On Rome\'s side from the first weeks (Appian 94). When it went over is not told.'),
        ('PWP-00v', 'neapolis', 'Neapolis at the start', 'none', 'Appian 110; Zonaras 9.29', f'{APP}; {ZON}', 'No source says whose side it was on. Appian has its people say Piso attacked them against an agreement.')]
gz('hadrumetum', 'PN-HADRUMETUM')
for cid, key, name, held, src, sids, note in OPEN:
    ev(cid, 'control', name, *Y(149), (149, 1, 1), 'year', key or 'hadrumetum', src, sids, control=(name.replace(' at the start', ''), held, 'opening state', note))

# leg 0: early 149
ev('PWE-103', 'event', 'Utica gives itself up to Rome', (149, 1, 1), (149, 3, 31), (149, 2, 1), 'season', 'utica', 'Polybius 36.3; Appian 75; Livy, Periochae 49; Goldsworthy p. 338; Hoyos Companion p. 437',
   f'{POLY}; {APP}; {PERL}; {GOLD}; {HOY}', season='early 149',
   callout="Utica, the largest city of Africa after Carthage and only 60 stades from it, with good harbours, gives itself up to Rome before any army has sailed.")
ev('PWP-56', 'control', 'Utica goes over to Rome', (149, 1, 1), (149, 3, 31), (149, 2, 1), 'season', 'utica', 'Polybius 36.3; Appian 75; Livy, Periochae 49', f'{POLY}; {APP}; {PERL}', season='early 149',
   control=('Utica', 'ROM', 'gives itself up to Rome', None))
ev('PWE-104', 'event', 'War declared; the consuls sail for Sicily', (149, 2, 1), (149, 4, 30), (149, 3, 1), 'season', 'lilybaeum', 'Appian 75; Goldsworthy pp. 338, 340; Hoyos Companion p. 436',
   f'{APP}; {GOLD}; {HOY}', dagger='†', hyp='PWH-77', season=S149,
   callout="Rome declares war. The consul Manilius commands the army and his colleague Censorinus the fleet; they sail for Sicily with 50 quinqueremes and 100 hemioliae. Appian gives them 80,000 foot and about 4,000 horse; modern estimates are about half that.")
ev('PWE-105', 'event', '300 hostages sent to Lilybaeum', (149, 2, 1), (149, 4, 30), (149, 3, 15), 'season', 'lilybaeum', 'Polybius 36.4.6, 36.5.6-9; Appian 76-77; Livy, Periochae 49; Goldsworthy p. 338; Hoyos Companion p. 437',
   f'{POLY}; {APP}; {PERL}; {GOLD}; {HOY}', season=S149, drawn=False,
   callout="Within the thirty days allowed, Carthage sends 300 hostages, sons of its council and its elders, to the Romans at Lilybaeum; they are shipped on to Rome.")
ev('PWE-106', 'event', 'The consuls land at Utica', (149, 3, 1), (149, 5, 31), (149, 4, 1), 'season', 'cornelia', 'Polybius 36.6.1; Appian 75, 78; Orosius 4.22.1; Goldsworthy p. 338; Hoyos Companion p. 437',
   f'{POLY}; {APP}; {OROS}; {GOLD}; {HOY}', dagger='†', season=S149,
   callout="The consuls cross to Utica. The army camps on Scipio Africanus's old site, Castra Cornelia (Orosius names it); the fleet lies in Utica's harbour.")
P['cornelia_ev'] = dict(P['cornelia'], prec=7000)
E[-1]['place'] = 'cornelia_ev'
ev('PWE-107', 'event', 'The disarmament', (149, 3, 1), (149, 5, 31), (149, 4, 15), 'season', 'cornelia', 'Polybius 36.6.7; Appian 80; Zonaras 9.26; Orosius 4.22.2; Goldsworthy p. 338; Hoyos Companion p. 438',
   f'{POLY}; {APP}; {ZON}; {OROS}; {GOLD}; {HOY}', dagger='†', hyp='PWH-78', season=S149,
   callout="Told to give up its arms, Carthage sends a long train of wagons to the camp: armour for 200,000 men and 2,000 catapults. Zonaras and Orosius add ships; Appian has Carthage say it had none.")
ev('PWE-108', 'event', 'The last demand', (149, 3, 1), (149, 5, 31), (149, 4, 25), 'season', 'cornelia', 'Appian 81; Zonaras 9.26; Livy, Periochae 49; Orosius 4.22.3; Goldsworthy p. 338; Hoyos Companion p. 438',
   f'{APP}; {ZON}; {PERL}; {OROS}; {GOLD}; {HOY}', season=S149, drawn=False,
   callout="Then the last demand: leave the city, which is to be razed, and settle at least 80 stades (10 Roman miles) from the sea.")
ev('PWE-109', 'event', 'Censorinus anchors off Carthage', (149, 3, 1), (149, 5, 31), (149, 4, 26), 'season', 'off_carth', 'Appian 90', APP, season=S149,
   callout="Censorinus coasts along with 20 quinqueremes and anchors off Carthage as the envoys go home.")
ev('PWE-110', 'event', 'Carthage declares war', (149, 3, 1), (149, 5, 31), (149, 4, 27), 'season', 'carthage', 'Appian 92-93; Zonaras 9.26; Orosius 4.22.3-4; Goldsworthy p. 339; Hoyos Companion pp. 438-439',
   f'{APP}; {ZON}; {OROS}; {GOLD}; {HOY}', dagger='†', season=S149,
   callout="The same day Carthage declares war and frees its slaves. Hasdrubal, condemned months before, is recalled to command outside the walls with an army Appian puts at 30,000; another Hasdrubal, Masinissa's grandson, commands inside. The temples become workshops, making arms day and night.")
ev('PWE-111', 'event', 'Masinissa holds back; five towns feed the Romans', (149, 4, 1), (149, 6, 30), (149, 5, 10), 'season', 'utica', 'Appian 94; Zonaras 9.26; Hoyos Companion p. 436',
   f'{APP}; {ZON}; {HOY}', season=S149, drawn=False,
   callout="Masinissa, not consulted, holds back. The Romans can draw supplies only from Hadrumetum, Leptis, Thapsus, Utica and Acholla; Hasdrubal holds the rest of the country and feeds the city.")
# leg 1: summer and autumn 149
S2 = 'summer 149'
ev('PWE-112', 'event', 'The consuls march on Carthage', (149, 4, 1), (149, 6, 30), (149, 5, 15), 'season', 'mani_camp', 'Appian 94, 97', APP, season=S2,
   callout="Some days later the consuls march on Carthage, Manilius by the isthmus and Censorinus by the lake, expecting to take an unarmed city.")
ev('PWC-62', 'clash', 'The first assaults', (149, 4, 1), (149, 7, 31), (149, 5, 20), 'season', 'assault', 'Appian 97; Zonaras 9.26; Livy, Periochae 49; Goldsworthy p. 341; Hoyos Companion p. 439',
   f'{APP}; {ZON}; {PERL}; {GOLD}; {HOY}', result='CAR', season=S2,
   callout="Manilius attacks the wall across the isthmus; Censorinus sets ladders from the ground and from his ships against a low, neglected angle by the taenia. Finding the defenders armed again, both are beaten off, twice.")
ev('PWE-113', 'event', 'Two Roman camps; Hasdrubal across the lake', (149, 4, 1), (149, 7, 31), (149, 5, 25), 'season', 'lake_c', 'Appian 97; Goldsworthy p. 341 (map p. 342); Hoyos Companion p. 439',
   f'{APP}; {GOLD}; {HOY}', dagger='†', hyp='PWH-80', season=S2,
   callout="Wary of Hasdrubal, camped behind them across the lake, the consuls fortify two camps: Censorinus by the lake under the walls, Manilius on the isthmus.")
ev('PWC-63', 'clash', 'The woodcutters', (149, 4, 1), (149, 7, 31), (149, 6, 5), 'season', 'wood', 'Appian 97; Zonaras 9.26; Goldsworthy p. 341', f'{APP}; {ZON}; {GOLD}',
   result='CAR', dagger='†', season=S2,
   callout="Censorinus crosses the lake for timber to build engines; Himilco Phameas's horse fall on the woodcutters and kill about 500. Zonaras gives the ambush to Hasdrubal.")
ev('PWC-64', 'clash', 'The third assault', (149, 5, 1), (149, 7, 31), (149, 6, 15), 'season', 'assault', 'Appian 97; Goldsworthy p. 341', f'{APP}; {GOLD}', result='CAR', season=S2,
   callout="A third joint assault fails; Manilius breaks into the outworks only and gives up the attack from his side.")
ev('PWC-65', 'clash', 'The rams', (149, 5, 1), (149, 8, 31), (149, 7, 1), 'season', 'angle', 'Appian 98; Zonaras 9.26; Livy, Periochae 49; Goldsworthy pp. 341-343', f'{APP}; {ZON}; {PERL}; {GOLD}',
   result='CAR', season=S2,
   callout="Censorinus fills part of the lake along the taenia and brings up two great rams, one worked by 6,000 soldiers and one by his oarsmen; they break the wall. A night sally burns the engines, and the Romans who rush the breach are thrown out, covered by the tribune Scipio Aemilianus from the wall.")
ev('PWE-114', 'event', 'The Dog Star: Censorinus moves to the sea', (149, 7, 1), (149, 8, 31), (149, 7, 25), 'season', 'sea_camp', 'Appian 99; Goldsworthy p. 343', f'{APP}; {GOLD}', season='late July 149',
   callout="As the Dog Star rises, sickness breaks out in the camp by the stagnant lake, and Censorinus moves to the sea.")
ev('PWC-66', 'clash', 'The fire-ships', (149, 7, 1), (149, 9, 30), (149, 8, 5), 'season', 'sea_station', 'Appian 99; Zonaras 9.27; Goldsworthy p. 343', f'{APP}; {ZON}; {GOLD}',
   result='CAR', season=S2, ships='CAR',
   callout="With the wind behind them the Carthaginians send boats full of brushwood, pitch and brimstone, set alight, down on the Roman ships; they come close to burning the whole fleet.")
ev('PWE-115', 'event', 'Censorinus goes to Rome', (149, 8, 1), (149, 11, 30), (149, 9, 15), 'season', 'sea_camp', 'Appian 99; Zonaras 9.27; Orosius 4.22.7; Goldsworthy p. 343', f'{APP}; {ZON}; {OROS}; {GOLD}',
   season='autumn 149', drawn=False, callout="Censorinus sails for Rome to hold the elections.")
ev('PWC-67', 'clash', 'A night sally on Manilius\'s camp', (149, 8, 1), (149, 11, 30), (149, 9, 25), 'season', 'mani_camp', 'Appian 99; Livy, Periochae 49; Goldsworthy p. 343', f'{APP}; {PERL}; {GOLD}',
   result='ROM', season='autumn 149',
   callout="The Carthaginians sally by night against Manilius's camp, bridging the ditch with planks. Scipio takes the horse out of the back gate, round to the front, and drives them back into the city.")
ev('PWE-116', 'event', 'Manilius walls his camp and forages', (149, 8, 1), (149, 11, 30), (149, 10, 5), 'season', 'mani_camp', 'Appian 100-101; Goldsworthy pp. 343-344', f'{APP}; {GOLD}', season='autumn 149',
   callout="Manilius replaces the palisade with a wall, builds a fort on the shore where his supply ships come in, and forages inland with 10,000 foot and 4,000 horse. Phameas harries every party but Scipio's.")
ev('PWC-68', 'clash', 'The night attack on the shore fort', (149, 8, 1), (149, 12, 31), (149, 10, 25), 'season', 'fort', 'Appian 101; Livy, Periochae 49; Goldsworthy p. 344', f'{APP}; {PERL}; {GOLD}',
   result='ROM', season='autumn 149',
   callout="The Carthaginians attack the shore fort by night. Scipio's ten troops of horse ride round them with torches, and they fall back to the city.")
# leg 2: winter 149/148 to spring 148
ev('PWC-69', 'clash', 'Nepheris: the first march', (149, 9, 1), (149, 12, 31), (149, 11, 15), 'season', 'b_neph_river',
   'Appian 102-104; Livy, Periochae 49; Zonaras 9.27; Goldsworthy pp. 344-345', f'{APP}; {PERL}; {ZON}; {GOLD}', result='CAR', dagger='†', hyp='PWH-12', season='late 149',
   callout="Manilius marches on Hasdrubal's camp at Nepheris against Scipio's advice. Coming back, the column breaks up at the few, narrow fords and is cut down; three tribunes fall. Scipio's horse cover the crossing and later bring off four cohorts surrounded on a hill (two in the Periochae). Phameas and a sally from the city fall on the column on its return.")
ev('PWE-117', 'event', "The Senate's commissioners", (149, 11, 1), (148, 3, 31), (148, 1, 10), 'season', 'mani_camp', 'Appian 105; Zonaras 9.27; Goldsworthy p. 345', f'{APP}; {ZON}; {GOLD}',
   season='winter 149/148', drawn=False, callout="Commissioners from the Senate hear the whole army praise Scipio.")
ev('PWE-118', 'event', 'Masinissa dies', (148, 1, 1), (148, 3, 31), (148, 1, 20), 'season', 'cirta', 'Polybius 36.16.10; Appian 105-106; Zonaras 9.27; Livy, Periochae 50; Orosius 4.22.8; Goldsworthy p. 345',
   f'{POLY}; {APP}; {ZON}; {PERL}; {OROS}; {GOLD}', season='early 148',
   callout="Masinissa dies at 90, having asked for Scipio. Scipio divides the kingdom: Micipsa takes Cirta and the treasury, Gulussa the army, Mastanabal the courts.")
ev('PWE-119', 'event', 'Gulussa brings the Numidian horse', (148, 1, 1), (148, 3, 31), (148, 2, 10), 'season', 'mani_camp', 'Appian 107; Zonaras 9.27; Goldsworthy p. 345', f'{APP}; {ZON}; {GOLD}',
   season='early 148', callout="Scipio brings Gulussa and his Numidian horse to the Roman camp; they clear out the hiding places Phameas raided from.")
ev('PWE-120', 'event', 'Nepheris: the second march', (148, 2, 1), (148, 4, 30), (148, 2, 25), 'season', 'mani_neph148', 'Appian 108-109; Zonaras 9.27; Goldsworthy pp. 345-346', f'{APP}; {ZON}; {GOLD}',
   season='very early spring 148',
   callout="Manilius marches on Nepheris again with fifteen days' food and fortifies a camp first, as Scipio had urged. He achieves nothing.")
ev('PWE-121', 'event', 'Phameas goes over', (148, 2, 1), (148, 4, 30), (148, 3, 10), 'season', 'mani_neph148', 'Appian 108; Livy, Periochae 50; Zonaras 9.27; Goldsworthy p. 345', f'{APP}; {PERL}; {ZON}; {GOLD}',
   dagger='†', hyp='PWH-94', season='spring 148',
   callout="Himilco Phameas, after a parley with Scipio across a stream, comes over with about 2,200 horse; Hanno the White holds the rest. Manilius leaves on the seventeenth day.")
ev('PWE-122', 'event', 'The raid on the Great Plain', (148, 2, 1), (148, 4, 30), (148, 3, 16), 'season', 'mani_neph148', 'Appian 109', APP, season='spring 148', drawn=False,
   callout="On the way back Scipio, with Phameas and Gulussa, raids the plain Appian calls the Great Barathrum (not located), then sails to Rome with Phameas.")
# leg 3: 148, Piso
ev('PWE-123', 'event', 'Piso and Mancinus arrive', (148, 2, 1), (148, 4, 30), (148, 3, 25), 'season', 'utica', 'Appian 110; Goldsworthy p. 346', f'{APP}; {GOLD}', season='early spring 148',
   callout="The new consul, Calpurnius Piso, arrives with Lucius Mancinus to command the fleet. He leaves Carthage and Hasdrubal alone and turns on the towns along the coast.")
ev('PWC-70', 'clash', 'Aspis beats off Piso', (148, 3, 1), (148, 6, 30), (148, 4, 20), 'season', 'aspis', 'Appian 110; Zonaras 9.29; Goldsworthy p. 346; Hoyos Companion p. 439', f'{APP}; {ZON}; {GOLD}; {HOY}',
   result='CAR', season='spring 148',
   callout="Aspis (modern Kelibia), attacked by land and sea, beats the Romans off.")
P['aspis_ev'] = dict(P['aspis'], prec=3000); E[-1]['place'] = 'aspis_ev'
ev('PWP-52', 'control', 'A town near Aspis taken and destroyed', (148, 3, 1), (148, 7, 31), (148, 5, 5), 'season', 'neapolis', 'Appian 110; Zonaras 9.29', f'{APP}; {ZON}',
   dagger='†', hyp='PWH-82', season='spring 148', control=('Neapolis', 'ROM', 'taken and razed', "Appian leaves the town unnamed; Zonaras calls it Neapolis (PWH-82). Razed, so held by no one after; drawn as Rome's."),
   callout="Piso takes a town near Aspis and destroys it; its people say he broke an agreement. Zonaras calls it Neapolis (Nabeul).")
ev('PWC-71', 'clash', 'Hippagreta', (148, 6, 1), (148, 9, 30), (148, 7, 15), 'season', 'hippo', 'Appian 110-111; Zonaras 9.29; Goldsworthy p. 346; Hoyos Companion p. 439', f'{APP}; {ZON}; {GOLD}; {HOY}',
   result='CAR', dagger='†', hyp='PWH-81', season='summer 148',
   callout="Piso besieges Hippagreta, a walled port built up by Agathocles that preyed on Roman supply ships, all summer. Two sallies burn his engines and he gives up. The place is drawn at Bizerte; Appian puts it between Carthage and Utica.")
ev('PWE-124', 'event', 'Piso winters at Utica', (148, 9, 1), (148, 12, 31), (148, 10, 15), 'season', 'utica', 'Appian 110', APP, season='autumn 148',
   callout="Foiled, Piso goes back to Utica for the winter.")
ev('PWE-125', 'event', 'Bithya comes over to Carthage', (148, 1, 1), (148, 12, 31), (148, 9, 1), 'year', 'carthage', 'Appian 111; Goldsworthy p. 346', f'{APP}; {GOLD}',
   callout="Bithya, a Numidian chief, deserts Gulussa and brings 800 horse to Carthage.")
P['carthage_ev'] = dict(P['carthage'], prec=6000); E[-1]['place'] = 'carthage_ev'
ev('PWE-126', 'event', 'Hasdrubal takes command in the city', (148, 1, 1), (148, 12, 31), (148, 10, 1), 'year', 'carthage', 'Appian 111; Livy, Periochae 50; Orosius 4.22.8; Goldsworthy p. 346',
   f'{APP}; {PERL}; {OROS}; {GOLD}', drawn=False,
   callout="Hasdrubal of the field army accuses the Hasdrubal in the city, Gulussa's nephew, of treason; the council beats him to death with the benches, and the general from outside takes command in the city.")
ev('PWE-127', 'event', 'Carthage asks for allies', (148, 1, 1), (148, 12, 31), (148, 10, 20), 'year', 'carthage', 'Appian 111; Goldsworthy p. 346', f'{APP}; {GOLD}', drawn=False,
   callout="In high spirits, Carthage asks Micipsa, Mastanabal, the free Moors and the pretender in Macedonia for help.")
ev('PWE-128', 'event', 'Scipio elected consul', (148, 7, 1), (148, 12, 31), (148, 12, 1), 'year', None, 'Appian 112; Livy, Periochae 50; Zonaras 9.29; Goldsworthy pp. 346-347; Hoyos Companion p. 440',
   f'{APP}; {PERL}; {ZON}; {GOLD}; {HOY}', drawn=False,
   callout="In Rome, Scipio stands for the aedileship and is elected consul for 147, though under age; Africa is given him by vote.")
# leg 4: spring 147, Scipio
S7 = 'spring 147'
ev('PWC-72', 'clash', "Mancinus's lodgment", (147, 2, 1), (147, 5, 31), (147, 3, 20), 'season', 'cliffs', 'Appian 113-114; Zonaras 9.29; Goldsworthy pp. 347-348; Hoyos Companion p. 440',
   f'{APP}; {ZON}; {GOLD}; {HOY}', result='CAR', dagger='†', hyp='PWH-83', season=S7,
   callout="Mancinus sees a stretch of wall left unguarded above the cliffs. His men climb it, chase a sally back through a gate and get inside; by nightfall he holds a strong point by the wall with 500 armed men and 3,000 unarmed, and no food.")
ev('PWE-129', 'event', 'Scipio arrives and takes Mancinus off', (147, 2, 1), (147, 5, 31), (147, 3, 21), 'season', 'off_cliffs', 'Appian 113-114; Zonaras 9.29; Goldsworthy p. 348', f'{APP}; {ZON}; {GOLD}',
   dagger='†', season=S7,
   callout="Scipio reaches Utica that same evening, sails at the last watch with his men crowding the decks, and comes in sight at dawn as Mancinus is being driven to the cliff's edge; the Carthaginians draw back and he takes the men off. Zonaras has him leave Mancinus to hold the place.")
ev('PWE-130', 'event', 'Scipio camps before Carthage', (147, 2, 1), (147, 5, 31), (147, 4, 1), 'season', 'b_siege', 'Appian 114; Goldsworthy p. 348', f'{APP}; {GOLD}', season=S7,
   callout="Serranus takes over the fleet and Mancinus goes home. Scipio camps not far from Carthage; Hasdrubal and Bithya camp five stades from the walls, facing him, with 6,000 foot and about 1,000 horse.")
ev('PWE-131', 'event', 'Scipio restores discipline', (147, 2, 1), (147, 5, 31), (147, 4, 5), 'season', 'sc_camp', 'Appian 115-117; Goldsworthy p. 348', f'{APP}; {GOLD}', season=S7, drawn=False,
   callout="Scipio drives the traders and camp followers out and restores discipline in Piso's idle army.")
ev('B8-3a', 'marker', 'The Siege of Carthage', (147, 3, 1), (147, 5, 31), (147, 4, 10), 'season', 'b_siege', 'Appian 114-131', APP, result='ROM', season=S7, callout='')

for e in E: e['pt'] = P[e['place']] if e['place'] else None
EV = {e['id']: e for e in E}

# ---------------------------------------------------------------- forces and their steps (one symbol a side; SR-33)
T = []
def tr(i, side, force, cmdr, branch, size, steps, hide=False): T.append(dict(id=i, side=side, force=force, cmdr=cmdr, branch=branch, size=size, steps=steps, hide=hide))
# step: (show (y,m,d), place, tie, route kind into it, note)
SIZE = ("Appian gives the consuls 80,000 foot and about 4,000 horse (75); Goldsworthy (p. 340) and Le Bohec (Hoyos Companion p. 436) put the army at four legions "
        "with allies, some 40,000 to 50,000 (PWH-77)")
tr('T3a-MA', 'ROM', "Manilius's army", "M'. Manilius, consul (149-148)", 'infantry', SIZE, [
    ((149, 3, 1), 'lilybaeum', 'PWE-104', None, 'In Sicily, to cross to Africa (Appian 75 names Sicily; Lilybaeum, where the hostages were handed over, is inferred)'),
    ((149, 4, 1), 'cornelia', 'PWE-106', 'sea', "Lands at Utica and camps on Scipio Africanus's old site"),
    ((149, 4, 15), 'cornelia', 'PWE-107', None, 'The arms and the catapults brought in'),
    ((149, 5, 15), 'mani_camp', 'PWE-112', 'land', 'Marches on Carthage by the isthmus'),
    ((149, 5, 20), 'wall_isth', 'PWC-62', 'land', 'Attacks the wall across the isthmus; beaten off twice'),
    ((149, 5, 25), 'mani_camp', 'PWE-113', 'land', 'Fortifies a camp on the isthmus'),
    ((149, 6, 15), 'wall_isth', 'PWC-64', 'land', 'The third assault: into the outworks only'),
    ((149, 6, 18), 'mani_camp', '', 'land', 'Back in camp'),
    ((149, 9, 25), 'mani_camp', 'PWC-67', None, "A night sally against the camp; Scipio's horse drive it off"),
    ((149, 10, 5), 'mani_camp', 'PWE-116', None, 'Walls the camp'),
    ((149, 10, 12), 'forage', '', 'land', 'Foraging inland with 10,000 foot and 4,000 horse'),
    ((149, 10, 20), 'mani_camp', '', 'land', 'Back in camp'),
    ((149, 10, 25), 'fort', 'PWC-68', 'land', "Scipio's horse relieve the fort on the shore"),
    ((149, 10, 28), 'mani_camp', '', 'land', 'Back in camp'),
    ((149, 11, 10), 'neph_appr', '', 'land', 'On the road to Nepheris, among crags and thickets'),
    ((149, 11, 15), 'b_neph_river', 'PWC-69', 'land', 'Over the river against Hasdrubal; cut up at the fords coming back'),
    ((149, 11, 20), 'phameas_raid', '', 'land', 'Phameas falls on the beaten column'),
    ((149, 11, 25), 'mani_camp', '', 'land', 'Back before Carthage; a sally from the city meets it'),
    ((148, 2, 25), 'mani_neph148', 'PWE-120', 'land', "Nepheris again, with fifteen days' food; a fortified camp first"),
    ((148, 3, 10), 'mani_neph148', 'PWE-121', None, 'Phameas comes over'),
    ((148, 3, 25), 'utica', 'PWE-123', 'land', 'To Utica (Zonaras 9.27), where Piso takes over'),
], hide=True)
tr('T3a-CE', 'ROM', "Censorinus's army", 'L. Marcius Censorinus, consul (149)', 'infantry', 'part of the consular army (no figure for it alone)', [
    ((149, 3, 1), 'lilybaeum', 'PWE-104', None, 'In Sicily (inferred: Lilybaeum)'),
    ((149, 4, 1), 'cornelia', 'PWE-106', 'sea', 'At Utica'),
    ((149, 5, 15), 'cens_lake', '', 'land', 'Along the lake to the walls'),
    ((149, 5, 20), 'angle', 'PWC-62', 'land', 'Ladders against the neglected angle by the taenia; beaten off'),
    ((149, 5, 25), 'cens_lake', 'PWE-113', 'land', 'A camp by the lake under the walls'),
    ((149, 6, 5), 'wood', 'PWC-63', 'sea', 'Across the lake for timber; about 500 woodcutters lost'),
    ((149, 6, 8), 'cens_lake', '', 'sea', 'Back across the lake with some timber'),
    ((149, 6, 15), 'angle', 'PWC-64', 'land', 'The third joint assault'),
    ((149, 7, 1), 'angle', 'PWC-65', None, 'The rams breach the wall; the breach is lost'),
    ((149, 7, 25), 'sea_camp', 'PWE-114', 'land', 'Sickness by the lake: the camp moves to the sea'),
    ((149, 8, 5), 'sea_camp', 'PWC-66', None, 'The fire-ships come down on the fleet'),
    ((149, 9, 15), 'sea_camp', 'PWE-115', None, 'Censorinus sails for Rome; the camp by the sea is not heard of again'),
], hide=True)
tr('T3a-FL', 'ROM', 'The Roman fleet', 'Censorinus (149); L. Hostilius Mancinus (148-147)', 'naval', '50 quinqueremes and 100 hemioliae, with open boats and transports (Appian 75)', [
    ((149, 3, 1), 'lilybaeum', 'PWE-104', None, 'At Lilybaeum (inferred)'),
    ((149, 4, 1), 'utica_hbr', 'PWE-106', 'sea', "In Utica's harbour"),
    ((149, 4, 26), 'off_carth', 'PWE-109', 'sea', '20 quinqueremes anchor off Carthage'),
    ((149, 5, 20), 'lake_fleet', 'PWC-62', 'sea', 'Into the lake: ladders from the decks against the angle'),
    ((149, 7, 1), 'lake_fleet', 'PWC-65', None, 'The oarsmen work one of the rams'),
    ((149, 7, 25), 'sea_station', 'PWE-114', 'sea', 'Out of the lake to the open sea'),
    ((149, 8, 5), 'sea_station', 'PWC-66', None, 'Fire-ships down the wind'),
    ((149, 11, 1), 'utica_hbr', '', 'sea', 'To Utica for the winter (inferred)'),
    ((148, 4, 20), 'aspis_sea', 'PWC-70', 'sea', 'Mancinus attacks Aspis from the sea'),
    ((148, 10, 15), 'utica_hbr', 'PWE-124', 'sea', 'Back to Utica for the winter'),
    ((147, 3, 20), 'off_cliffs', 'PWC-72', 'sea', 'Mancinus, sailing past Carthage, puts men up the cliffs'),
])
tr('T3a-PI', 'ROM', "Piso's army", 'L. Calpurnius Piso Caesoninus, consul (148)', 'infantry', "the consular army in Africa (no figure)", [
    ((148, 3, 25), 'utica', 'PWE-123', None, 'Takes over the army (Appian 110 names no place; Utica is inferred)'),
    ((148, 4, 20), 'aspis', 'PWC-70', 'land', 'Aspis attacked by land and sea; beaten off'),
    ((148, 5, 5), 'neapolis', 'PWP-52', 'land', 'A town near Aspis taken and razed'),
    ((148, 7, 15), 'hippo', 'PWC-71', 'land', 'Hippagreta besieged all summer; the engines burned twice'),
    ((148, 10, 15), 'utica', 'PWE-124', 'land', 'Winter quarters at Utica'),
    ((147, 4, 1), 'sc_camp', 'PWE-130', 'land', "Scipio takes over Piso's army and the symbol leaves the map (Appian 115; Zonaras 9.29). Piso had been besieging a town in the interior (Appian 113), not located"),
], hide=True)
tr('T3a-SC', 'ROM', "Scipio's army", 'P. Cornelius Scipio Aemilianus, consul (147)', 'infantry', 'the troops he brought from Italy (Appian 113); then Piso\'s army as well', [
    ((147, 3, 10), 'lilybaeum', '', None, 'In Sicily (Appian 113: by Sicily to Utica; the port is not named)'),
    ((147, 3, 20), 'utica', '', 'sea', 'Utica, the evening the news from Mancinus comes'),
    ((147, 3, 21), 'off_cliffs', 'PWE-129', 'sea', "Off the cliffs at dawn; Mancinus's men taken off"),
    ((147, 3, 24), 'utica', '', 'sea', 'Back to Utica (inferred: where he landed is not said)'),
    ((147, 4, 1), 'sc_camp', 'PWE-130', 'land', 'Camps not far from Carthage'),
    ((147, 4, 10), 'sc_camp', 'B8-3a', None, 'Before Carthage: the siege'),
])
tr('T3a-GU', 'ROM', "Gulussa's Numidian horse", 'Gulussa, son of Masinissa', 'cavalry', 'no figure in the sources (Bithya took 800 of them over to Carthage)', [
    ((148, 1, 20), 'cirta', 'PWE-118', None, "Cirta: Scipio gives Gulussa Masinissa's army (inferred: Appian names Cirta as Micipsa's share, not where the king died)"),
    ((148, 2, 10), 'mani_camp', 'PWE-119', 'land', 'To the Roman camp before Carthage'),
    ((148, 3, 10), 'mani_neph148', 'PWE-121', 'land', 'At Nepheris when Phameas comes over'),
    ((148, 3, 25), 'utica', 'PWE-123', 'land', 'With the army at Utica (inferred)'),
    ((147, 4, 1), 'sc_camp', 'PWE-130', 'land', "With Scipio's army before Carthage (inferred; the siege brings Gulussa to Nepheris in the winter)"),
    ((147, 4, 10), 'sc_camp', 'B8-3a', None, 'Before Carthage'),
], hide=True)
tr('T3a-HA', 'CAR', "Hasdrubal's army", 'Hasdrubal, general outside the city (149-148), then in it', 'infantry',
   '20,000 when he camped near Carthage (Appian 80), 30,000 by the declaration of war (Appian 93)', [
    ((149, 4, 27), 'has_lake', '', None, 'Recalled to command outside the city; already camped near Carthage (Appian 80)'),
    ((149, 5, 25), 'has_lake', 'PWE-113', None, 'Behind the Romans, across the lake'),
    ((149, 10, 1), 'neph_camp', '', 'land', 'A strong camp at Nepheris (when he moved there is not told)'),
    ((149, 11, 15), 'neph_camp', 'PWC-69', None, "Manilius's column cut up at the fords"),
    ((148, 3, 10), 'neph_camp', 'PWE-121', None, 'Manilius before Nepheris again; Phameas goes over'),
    ((148, 10, 1), 'carthage', 'PWE-126', 'land', 'Into the city, where he takes command (Appian 111; Goldsworthy p. 346). Appian 114 still calls him the commander in the country, so where he was is not certain'),
    ((147, 4, 1), 'car_camp', 'PWE-130', 'land', 'With Bithya, a camp five stades outside the walls: 6,000 foot and about 1,000 horse'),
    ((147, 4, 10), 'car_camp', 'B8-3a', None, 'Facing Scipio'),
])
tr('T3a-PH', 'CAR', "Phameas's horse", 'Himilco Phameas', 'cavalry', 'no figure; about 2,200 went over with him (Appian 108)', [
    ((149, 5, 25), 'has_lake', 'PWE-113', None, "With Hasdrubal's army across the lake"),
    ((149, 6, 5), 'wood', 'PWC-63', 'land', 'Falls on the woodcutters'),
    ((149, 6, 8), 'has_lake', '', 'land', 'Back to the camp'),
    ((149, 10, 12), 'forage', '', 'land', 'Harries the Roman foragers from thickets and ravines'),
    ((149, 11, 1), 'neph_camp', '', 'land', "With Hasdrubal at Nepheris"),
    ((149, 11, 20), 'phameas_raid', '', 'land', 'Falls on the column coming back from Nepheris'),
    ((149, 12, 1), 'neph_camp', '', 'land', 'Back to Nepheris'),
    ((148, 3, 10), 'mani_neph148', 'PWE-121', 'land', 'Goes over to Scipio with about 2,200 horse'),
], hide=True)
tr('T3a-BI', 'CAR', "Bithya's horse", 'Bithya, a Numidian chief', 'cavalry', '800 horse (Appian 111)', [
    ((148, 8, 25), 'utica', '', None, "With Gulussa's horse (inferred)"),
    ((148, 9, 1), 'carthage', 'PWE-125', 'land', 'Deserts to Carthage with 800 horse'),
    ((147, 4, 1), 'car_camp', 'PWE-130', 'land', 'With Hasdrubal, five stades outside the walls'),
    ((147, 4, 10), 'car_camp', 'B8-3a', None, 'Facing Scipio'),
], hide=True)

# ---------------------------------------------------------------- land and sea (SR-46): the regional map's coast, a grid for paths
G = json.load(open(MED, encoding='utf-8'))
sea = unary_union([shape(f['geometry']) for f in G['features'] if f['properties'].get('kind') == 'sea'])
LON0, LON1, LAT0, LAT1, DD = 6.0, 13.2, 34.6, 38.4, 0.01
nx, ny = int((LON1 - LON0) / DD) + 1, int((LAT1 - LAT0) / DD) + 1
X, Yg = np.meshgrid(LON0 + np.arange(nx) * DD, LAT0 + np.arange(ny) * DD)
SEA = shapely.contains_xy(sea.buffer(-0.004), X, Yg); LAND = ~shapely.contains_xy(sea.buffer(0.004), X, Yg)
def cell(la, lo): return int(round((la - LAT0) / DD)), int(round((lo - LON0) / DD))
def ll(c): return LAT0 + c[0] * DD, LON0 + c[1] * DD
def nearest(mask, c):
    for rad in range(0, 300):
        best = None
        for dr in range(-rad, rad + 1):
            for dc in range(-rad, rad + 1):
                if max(abs(dr), abs(dc)) != rad: continue
                r, cc = c[0] + dr, c[1] + dc
                if 0 <= r < ny and 0 <= cc < nx and mask[r, cc] and (best is None or dr * dr + dc * dc < best[0]): best = (dr * dr + dc * dc, (r, cc))
        if best: return best[1]
def los(mask, a, b):
    n = int(max(abs(a[0] - b[0]), abs(a[1] - b[1])) * 2) + 1
    return all(mask[round(a[0] + (b[0] - a[0]) * i / n), round(a[1] + (b[1] - a[1]) * i / n)] for i in range(n + 1))
def path(kind, A, B):
    mask = SEA if kind == 'sea' else LAND; s = nearest(mask, cell(*A)); t = nearest(mask, cell(*B)); cl = math.cos(math.radians(37))
    dist = {s: 0.0}; prev = {}; pq = [(0.0, s)]
    while pq:
        d, u = heapq.heappop(pq)
        if u == t: break
        if d > dist[u]: continue
        for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (-1, 1), (1, -1), (1, 1)):
            v = (u[0] + dr, u[1] + dc)
            if 0 <= v[0] < ny and 0 <= v[1] < nx and mask[v]:
                nd = d + math.hypot(dr, dc * cl)
                if nd < dist.get(v, 1e18): dist[v] = nd; prev[v] = u; heapq.heappush(pq, (nd, v))
    if t not in dist: return None
    seq = [t]
    while seq[-1] != s: seq.append(prev[seq[-1]])
    seq = seq[::-1]; out = [seq[0]]; i = 0
    while i < len(seq) - 1:
        j = len(seq) - 1
        while j > i + 1 and not los(mask, seq[i], seq[j]): j -= 1
        out.append(seq[j]); i = j
    return [A] + [ll(c) for c in out[1:-1]] + [B]
def hav(a, b):
    la1, lo1, la2, lo2 = map(math.radians, (a[0], a[1], b[0], b[1]))
    return 2 * 6371 * math.asin(math.sqrt(math.sin((la2 - la1) / 2) ** 2 + math.cos(la1) * math.cos(la2) * math.sin((lo2 - lo1) / 2) ** 2))
def crossing_km(kind, pts, ea, eb):
    line = LineString(pts)
    bad = line.difference(sea.buffer(0.0135)) if kind == 'sea' else line.intersection(sea.buffer(-0.0135))
    bad = bad.difference(Point(pts[0]).buffer(ea / 111).union(Point(pts[-1]).buffer(eb / 111)))
    L = 0
    for gg in ([bad] if bad.geom_type == 'LineString' else list(getattr(bad, 'geoms', []))):
        if gg.geom_type == 'LineString':
            cs = list(gg.coords); L += sum(hav((cs[i][1], cs[i][0]), (cs[i + 1][1], cs[i + 1][0])) for i in range(len(cs) - 1))
    return round(L, 1)
def dnum(s): y, m, d = s; return -y * 10000 + m * 100 + d

# where each point should lie: on land, or at sea (a fleet's anchorage)
AT_SEA = {'utica_hbr', 'off_carth', 'lake_fleet', 'sea_station', 'aspis_sea', 'off_cliffs'}
problems = []
for k, p in P.items():
    if k in ('lake_c',): continue
    if k == 'acholla': continue   # a coastal town whose Pleiades point lies 60 m off the regional map's traced coast: kept as Pleiades gives it
    wet = bool(sea.contains(Point(p['lon'], p['lat'])))
    if wet != (k in AT_SEA): problems.append(('point', k, 'at sea' if wet else 'on land'))

# Only where a source puts this force at this named place is a row stated (and then medium); every other row is inferred and low.
STATED = {('T3a-MA', (148, 3, 25)),    # Zonaras 9.27: Manilius went to Utica and stayed there
          ('T3a-PI', (148, 4, 20)),    # Appian 110: Aspis attacked by land and sea
          ('T3a-PI', (148, 10, 15)),   # Appian 110: back to Utica for the winter
          ('T3a-SC', (147, 3, 20))}    # Appian 113: Scipio reaches Utica that evening
ROUTES, rows = [], []
for t in T:
    prev = None
    for n, (show, key, tie, kind, note) in enumerate(t['steps']):
        p = P[key]; rdesc = cross = ''
        if prev and kind and (prev['lat'], prev['lon']) != (p['lat'], p['lon']):
            ea = min(10, max(3, prev['prec'] / 1000)); eb = min(10, max(3, p['prec'] / 1000))
            straight = [(prev['lon'], prev['lat']), (p['lon'], p['lat'])]
            if crossing_km(kind, straight, ea, eb) == 0: pts, rdesc = straight, '%s, straight (inferred)' % kind
            else:
                pp = path(kind, (prev['lat'], prev['lon']), (p['lat'], p['lon']))
                pts = [(lo, la) for la, lo in pp] if pp else straight
                rdesc = '%s, computed path round the %s (inferred, low; not from a source)' % (kind, 'land' if kind == 'sea' else 'water') if pp else '%s, straight (NO PATH)' % kind
                if not pp and key == 'lake_fleet':   # the lake's mouth in 149 is not known (PWG-34): straight over the sandbar, which the check allows near the coast
                    rdesc = 'sea, straight over the sandbar into the lake (inferred, low): where the Lake of Tunis opened to the sea in 149 is not known (PWG-34)'
            c = crossing_km(kind, pts, ea, eb)
            if c: cross = '%s route crosses %s for %s km' % (kind, 'land' if kind == 'sea' else 'water', c)
            if c and not (key == 'lake_fleet' and c <= 0.5): problems.append((t['id'], key, cross))
            ROUTES.append(dict(track=t['id'], to=key, n=n, kind=kind, desc=rdesc, coords=[[round(a, 5), round(b, 5)] for a, b in pts]))
        elif prev and kind is None and (prev['lat'], prev['lon']) != (p['lat'], p['lon']):
            problems.append((t['id'], key, 'a move with no route kind'))
        dist = lim = ok_d = ok = ''
        if tie:
            e = EV[tie]; q = e['pt']
            ok_d = dnum(e['a']) <= dnum(show) <= dnum(e['b'])
            if q:
                dist = round(hav((p['lat'], p['lon']), (q['lat'], q['lon'])), 2); lim = max(p['prec'], q['prec']) / 1000; ok = dist <= lim and ok_d
            else: ok = ok_d
            if not ok: problems.append((t['id'], key, 'tie %s: %s km (limit %s), dates ok %s' % (tie, dist, lim, ok_d)))
        if n == len(t['steps']) - 1 and not tie: problems.append((t['id'], key, 'last step not tied to an event'))
        method = 'stated' if (p['named'] and (t['id'], show) in STATED) else 'inferred'; conf = 'medium' if method == 'stated' else 'low'
        rows.append([t['id'], '3a', t['side'], t['force'], t['cmdr'], t['branch'], t['size'], 'yes' if t['hide'] else '', D(show), key, p['place_id'], round(p['lat'], 5), round(p['lon'], 5), p['prec'],
                     p['basis'], method, conf, rdesc, cross, tie, dist, lim, ok_d, ok, note])
        prev = p
    if not any(st[2] and EV[st[2]]['kind'] in ('clash', 'control', 'marker') for st in t['steps']):
        problems.append((t['id'], '-', 'no tie to a clash, a change of control or the siege'))
    for a, b in zip(t['steps'], t['steps'][1:]):
        if dnum(b[0]) < dnum(a[0]): problems.append((t['id'], b[1], 'steps out of order'))


def w(name, head, data):
    with open(os.path.join(OUT, name), 'w', newline='', encoding='utf-8') as f: c = csv.writer(f); c.writerow(head); c.writerows(data)


w('pw-ch3-3a-steps-proposed.csv', ['track', 'section', 'side', 'force', 'commander', 'branch', 'size_label', 'hide_after_last_row', 'show', 'place', 'place_id', 'lat', 'lon', 'precision_m',
                                    'coord_basis', 'method', 'confidence', 'route_in', 'route_check', 'tie', 'dist_km', 'tie_limit_km', 'tie_dates_ok', 'tie_ok', 'note'], rows)
w('pw-ch3-3a-events-proposed.csv', ['id', 'section', 'kind', 'name', 'earliest', 'latest', 'show', 'date_precision', 'season', 'place_id', 'lat', 'lon', 'precision_m', 'coord_basis', 'result',
                                     'ships', 'dagger', 'hypothesis_ids', 'method', 'confidence', 'drawn', 'sources', 'source_ids', 'callout', 'control_note'],
  [[e['id'], '3a', e['kind'], e['name'], D(e['a']), D(e['b']), D(e['show']), e['prec'], e['season'], (e['pt'] or {}).get('place_id', ''),
    round(e['pt']['lat'], 5) if e['pt'] else '', round(e['pt']['lon'], 5) if e['pt'] else '', e['pt']['prec'] if e['pt'] else '', e['pt']['basis'] if e['pt'] else '',
    e['result'], e['ships'], e['dagger'], e['hyp'], 'stated' if e['pt'] and e['pt']['named'] else 'inferred', 'medium' if e['pt'] and e['pt']['named'] else 'low',
    'yes' if e['drawn'] else 'no (callout only)', e['src'], e['sids'], e['callout'], (e['control'] or (None,) * 4)[3] or ''] for e in E])
w('pw-ch3-3a-control-proposed.csv', ['control_id', 'section', 'place', 'place_id', 'lat', 'lon', 'held_by', 'change', 'from', 'show', 'date_precision', 'sources', 'source_ids', 'note'],
  [[e['id'], '3a', e['control'][0], e['pt']['place_id'], round(e['pt']['lat'], 5), round(e['pt']['lon'], 5), e['control'][1], e['control'][2], D(e['a']), D(e['show']), e['prec'], e['src'], e['sids'], e['control'][3] or '']
   for e in E if e['control']])
w('pw-ch3-3a-gazetteer-proposed.csv', ['place_id', 'kind', 'ancient', 'modern_name', 'modern_country', 'lat', 'lon', 'precision_m', 'ident_status', 'basis', 'pleiades_id'],
  [[pid, kind, anc, mod, ctry, la, lo, pr, st, b, pl] for _, pid, kind, anc, mod, ctry, la, lo, pr, st, b, pl in NEW])
LEGS = [('L0', 'Early 149: the ultimatum', (149, 1, 1), (149, 5, 14), 'Early 149 BCE: Utica goes over to Rome, and the consuls cross from Sicily with the largest army Rome has sent to Africa.'),
        ('L1', 'Summer and autumn 149: the first assaults', (149, 5, 15), (149, 10, 31), 'The consuls march on a city they believe is unarmed.'),
        ('L2', 'Winter 149/148 to spring 148: Nepheris and Masinissa', (149, 11, 1), (148, 3, 20), "Manilius turns against Hasdrubal's army in the country, at Nepheris."),
        ('L3', '148: Piso and the coastal towns', (148, 3, 21), (148, 12, 31), 'A new consul, Calpurnius Piso, leaves Carthage alone and turns on the towns along the coast.'),
        ('L4', 'Spring 147: Scipio', (147, 1, 1), (147, 4, 10), 'Scipio Aemilianus, elected consul though under age, sails for Africa.')]
w('pw-ch3-3a-legs-proposed.csv', ['section', 'leg', 'title', 'from', 'to', 'opening_callout'], [['3a', l, ti, D(a), D(b), c] for l, ti, a, b, c in LEGS])
json.dump({'type': 'FeatureCollection', 'features': [{'type': 'Feature', 'properties': {k: v for k, v in r.items() if k != 'coords'}, 'geometry': {'type': 'LineString', 'coordinates': r['coords']}}
                                                     for r in ROUTES]}, open(os.path.join(OUT, 'pw-ch3-3a-routes-proposed.geojson'), 'w', encoding='utf-8'))
print('3a: %d events, %d tracks, %d steps, %d routes' % (len(E), len(T), len(rows), len(ROUTES)))
for x in problems: print('PROBLEM', x)
