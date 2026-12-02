"""Punic Wars, Chapter 2, section 2a (Hannibal's march): the rows Session 12 proposes, for Morgan's review (1 Dec 2026, Opus).

  python3 -I pipeline/punic_ch2_session12_rows_2026_12_01.py

Sessions 8 and 9 ran only their step 1 (claude/punic-wars-session8-9-events.md: the list of events, approved by Morgan). This is their step 2
for 2a, done in Session 12 at Morgan's word ("Both, settled part first"): every event and every waypoint put on the ground, each movement tied
to its event (the connection rule, SR-33), the routes checked against land and sea (SR-46), the legs and callouts written. It loads nothing:
it writes CSV files into pipeline/punic_ch2_session12_rows/ for Morgan to review, as Session 5 did for Chapter 1.

The route over the Alps is Lazenby's (Morgan, 1 Dec 2026: "Lazenby's whole route"): Hannibal's War (S226) pp. 35-47, and his diary of the
march, Appendix III pp. 275-277. Lazenby says his absolute dates are arbitrary (he fixes the summit on 1 November) but the intervals almost
exact from the Rhone on. So his days are used only as the playback's order of steps ("show"); what is printed is the month or season the
sources give. Every place on the ground is inferred and low unless a source names the town.
"""
import csv, heapq, json, math, os

import numpy as np
import shapely
from shapely.geometry import LineString, Point, shape
from shapely.ops import unary_union

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
GAZ = os.path.join(ROOT, 'data', 'WarMapper battle data', 'csv', 'Sources and notes', 'Gazetteer.csv')
MED = os.path.join(ROOT, 'data', 'recon', 'med-ancient.geojson')
OUT = os.path.join(HERE, 'punic_ch2_session12_rows'); os.makedirs(OUT, exist_ok=True)
POLY, LIVY, LOEB, GOLD, LAZ, OCON, HOY, APP, PLE, WEB = 'S196', 'S202', 'S227', 'S199', 'S226', 'S200', 'S201', 'S203', 'S186', 'S228'

g = {r['place_id']: r for r in csv.DictReader(open(GAZ, encoding='utf-8'))}
P = {}


def gz(key, pid, prec=None, basis=None):
    r = g[pid]
    P[key] = dict(place_id=pid, lat=float(r['lat']), lon=float(r['lon']), prec=int(prec or r['precision_m'] or 1000),
                  basis=basis or 'Names index %s (%s; %s)' % (pid, r['modern_name'], r['point_set_by'] or 'Pleiades representative point (S186)'),
                  named=basis is None and r['ident_status'] == 'certain')   # a town a source names and the index identifies as certain; a disputed site is inferred


def pt(key, lat, lon, prec, basis, pid='', named=False): P[key] = dict(place_id=pid, lat=lat, lon=lon, prec=prec, basis=basis, named=named)


for k, pid in {'ncarthage': 'PN-CARTHAGO-NOVA', 'saguntum': 'PN-SAGUNTUM', 'dertosa': 'PN-DERTOSA', 'emporiae': 'PN-EMPORIAE', 'narbo': 'PN-NARBO',
               'massalia': 'PN-MASSALIA', 'pisae': 'PN-PISAE', 'crossing': 'PN-B-RHONE', 'island': 'PN-INSULA', 'clapier': 'PN-B-ALPS', 'placentia': 'PN-PLACENTIA',
               'clastidium': 'PN-CLASTIDIUM', 'ariminum': 'PN-ARIMINUM', 'tarraco': 'PN-TARRACO', 'cissa': 'PN-CISSA', 'lilybaeum': 'PN-LILYBAEUM',
               'cremona': 'PN-CREMONA', 'rhegium': 'PN-RHEGIUM', 'genua': 'PN-GENUA'}.items():
    gz(k, pid)

pt('arno', 43.68, 10.27, 3000, 'Off the mouth of the Arno, below Pisae, where the fleet lay (inferred: Polybius 3.41.4 says he sailed from Pisae)')

# New places (proposed Gazetteer rows): modern towns named by Lazenby or by the sources' editors. Points of today's towns, to be checked against
# Pleiades or GeoNames in the names-index way (Session 4) before loading; marked so.
TOWN = 'point of the modern town, to check against Pleiades or GeoNames (Session 4 method)'
PLE_PT = 'Pleiades representative point (S186), read from the datasets\' places.csv on 2 Dec 2026'
NEW = [  # key, id, ancient, modern, lat, lon, prec, status, basis, pleiades id   (Morgan, 2 Dec 2026: points from Pleiades; decision 3 in claude/punic-wars-session12-decisions-2a.md)
    ('salmantica', 'PN-SALMANTICA', 'Salmantica (Polybius: Helmantica; Livy: Hermandica)', 'Salamanca', 40.964964, -5.663086, 1000, 'certain', 'Walbank p. 317, Lazenby p. 22: Salamanca; ' + PLE_PT + ' (236642)', '236642'),
    ('arbucala', 'PN-ARBUCALA', 'Arbucala (Polybius: Arbukale; Livy: Arbocala; Itinerary: Albocela)', 'Toro', 41.525944, -5.394988, 2000, 'probable', 'Walbank p. 317 and Lazenby p. 22: Toro on the Douro. The Barrington directory reads El Alba de Villalazan, with a query; Morgan chose Toro, 2 Dec 2026. ' + PLE_PT + ' (236340, at Toro)', '236340'),
    ('iliberris', 'PN-ILIBERRIS', 'Iliberris (Illiberis; later Helena)', 'Elne', 42.599218, 2.972194, 1000, 'certain', 'Livy 21.24 names it; Walbank p. 372, Lazenby p. 34: Elne; ' + PLE_PT + ' (246433)', '246433'),
    ('ruscino', 'PN-RUSCINO', 'Ruscino', 'Chateau-Roussillon, Perpignan', 42.708581, 2.945160, 1000, 'certain', 'Livy 21.24 names it; Lazenby p. 34; ' + PLE_PT + ' (246348, Col. Ruscino)', '246348'),
    ('segusio', 'PN-SEGUSIO', 'Segusio', 'Susa', 45.138348, 7.048364, 1000, 'certain', 'The town below the Mont-Cenis group of passes (Walbank p. 386; Lazenby p. 47); ' + PLE_PT + ' (167919)', '167919'),
    ('taurini_town', 'PN-TAURINI-TOWN', "The Taurini's chief town (Appian: Taurasia)", 'Turin (probably)', 45.071780, 7.685998, 3000, 'probable', "Walbank p. 386 (after De Sanctis) and Lazenby p. 49: probably on the site of Turin; Appian, Hann. 5, calls it Taurasia (Pleiades 438849, unlocated). The point is that of Augusta Taurinorum, the later Roman town at Turin: " + PLE_PT + ' (383580)', '438849'),
]
for k, pid, anc, mod, la, lo, pr, st, b, _ in NEW: pt(k, la, lo, pr, 'Proposed names index %s (%s): %s' % (pid, mod, b), pid, named=(st == 'certain' and k != 'segusio'))   # Susa: on the adopted route, no source names it

# Places on the ground no source names closely: Lazenby's placing, or an inference, rated low
pt('olcades', 38.994269, -4.562112, 40000, "The Olcades: on the upper waters of the Guadiana, in La Mancha (Walbank p. 317; Lazenby p. 22). Their town, Althaea in Polybius and Cartala in Livy, is not located (Walbank p. 317). Drawn as the people's area at the Pleiades point 'Olcades?' (265984, S186), 40 km; Altea (Lazenby's mention of Stephanus) is a dagger (PWH-76; Morgan, 2 Dec 2026)", 'PN-P-OLCADES')
pt('b_tagus', 39.857, -4.024, 25000, 'Walbank p. 317 and Lazenby p. 22: probably not far from Toledo on the Tagus; the ford is not located (point: Toledo)', 'PN-B-TAGUS')
pt('b_ilergetes', 41.617, 0.620, 40000, 'Among the Ilergetes, Bargusii, Aerenosii and Andosini north of the Ebro (Polybius 3.35.2); no town named: drawn at Ilerda (Lleida), the Ilergetes\' town, with a wide circle')
pt('ebro_x', 40.85, 0.50, 15000, 'The Ebro crossing: no source names the place; drawn by Dertosa (Tortosa), the lowest crossing, with a wide circle (inferred)')
pt('rhone_mouth', 43.40, 4.87, 10000, "The Massaliot (eastern) mouth of the Rhone (Polybius 3.41.5); the ancient mouth is not located: drawn at today's Grand Rhone mouth")
pt('b_skirmish', 43.62, 4.73, 20000, 'Between the Roman landing and Hannibal\'s camp (Polybius 3.45.1-3; Lazenby p. 37); not located')
pt('hanno_x', 43.95, 4.80, 8000, 'Lazenby p. 36: if the main crossing was at Beaucaire, Hanno\'s 200 stades upstream bring him to about opposite Avignon; the river has changed since')
pt('isere_conf', 44.985, 4.875, 4000, "Where the Isere joins the Rhone, north of Valence: Lazenby (pp. 40-41, plate II) has the army turn up the Isere here (inferred)")
pt('stnazaire', 45.065, 5.248, 5000, "Lazenby pp. 41, 276: the 800 stades from the Aygues end about St-Nazaire-en-Royans, where Polybius's 'ascent towards the Alps' begins; " + TOWN)
pt('b_bourne', 45.063, 5.400, 6000, 'Lazenby p. 42: perhaps the Gorges de la Bourne, by Choranche; Polybius 3.50-51 gives no place')
pt('allobroges_town', 45.071, 5.553, 6000, "Lazenby p. 43: the town the Allobroges came from, perhaps at Villard-de-Lans (others say Cularo, Grenoble); " + TOWN)
pt('tencin', 45.311, 5.958, 5000, 'Lazenby pp. 44, 276: four days on, near Tencin up the Isere, the tribesmen meet him with branches (Polybius 3.52.2-3); ' + TOWN)
pt('b_gorge', 45.448, 6.065, 4000, 'Lazenby p. 44: possibly the gorge between Pontcharra and La Rochette (Polybius 3.52.8-53.5)')
pt('aiguebelle', 45.543, 6.306, 3000, 'Lazenby p. 275: a possible rest-day at Aiguebelle, in the Maurienne (the valley of the Arc); ' + TOWN)
pt('stjean', 45.276, 6.345, 3000, "Up the Arc (the Maurienne), Lazenby p. 46: Saint-Jean-de-Maurienne as a waypoint on today's valley road; " + TOWN)
pt('bramans', 45.224, 6.776, 3000, 'Bramans, at the foot of the Clapier on the French side (Lazenby p. 46, plate IV); ' + TOWN)
pt('b_ticinus', 45.122041, 8.79735, 12000, "Walbank p. 399 and Lazenby p. 53: probably near Lomello (Laumellum), from Polybius's day and a half west of the Ticinus (3.65.1-2); the point is Laumellum, Pleiades 383690 (S186). Vigevano (Paton's note) is a dagger (PWH-49; Morgan, 2 Dec 2026)", 'PN-B-TICINUS')
pt('ticinus_bridge', 45.185, 9.155, 5000, "The Romans' bridge over the Ticinus, where 600 were taken (Polybius 3.66.1-4): not located; drawn at Pavia (inferred)")
pt('po_x', 45.08, 9.45, 10000, 'Hannibal bridges the Po two days upstream from the Ticinus (Polybius 3.66.6; Livy 21.47): not located (inferred)')
pt('cam_rom', 44.92, 9.6126, 1500, "The Roman camp east of the Trebbia, as drawn in the battle (row PW-TR04; Goldsworthy p. 172 near Rivergaro)")
pt('cam_car', 44.9885, 9.5498, 1500, "Hannibal's camp west of the Trebbia, as drawn in the battle (row PW-TR12; Goldsworthy's map by Campremoldo di Sopra)")
pt('roman_w_camp', 45.05, 9.42, 8000, "Scipio's camp west of the Trebbia before he fell back (Lazenby p. 54: some way west of Placentia); not located")
pt('b_trebia_skirmish', 44.96, 9.58, 3000, "Across the Trebbia between the camps (Polybius 3.69.8-14); not located")
gz('b_trebia', 'PN-B-TREBIA', 8000, 'The battle between the two camps, as the battle playback draws it (PN-B-TREBIA; the west bank, PWH-06), with a circle that takes in both camps')
pt('b_tarraco', 41.12, 1.20, 8000, 'Near Tarraco (Livy 21.61): the Roman crews scattered in the fields; not located closer')

# ---------------------------------------------------------------- events (from the approved list, claude/punic-wars-session8-9-events.md)
def iso(y, m, d): a = 1 - y; return '-%04d-%02d-%02d' % (-a, m, d) if a < 0 else '%04d-%02d-%02d' % (a, m, d)
def D(s): y, m, d = s; return iso(y, m, d)

E = []
def ev(i, kind, name, a, b, show, prec, place, src, sids, result='', dagger='', hyp='', callout='', control=None, drawn=True, season=''):
    E.append(dict(id=i, sec='2a', kind=kind, name=name, a=a, b=b, show=show, prec=prec, place=place, src=src, sids=sids, result=result, dagger=dagger, hyp=hyp,
                  callout=callout, control=control, drawn=drawn, season=season))

Y = lambda y: ((y, 1, 1), (y, 12, 31))
# leg 0: Spain, 221 to 219 (years)
ev('PWP-00i', 'control', 'New Carthage at the start', *Y(221), (221, 1, 1), 'year', 'ncarthage', 'Polybius 2.13.1; Livy 21.2', f'{POLY}; {LIVY}', control=('New Carthage', 'CAR', 'opening state'), callout='')
ev('PWP-00j', 'control', 'Saguntum at the start', *Y(221), (221, 1, 1), 'year', 'saguntum', 'Polybius 3.15.5, 3.30.1 (under Roman protection); Livy 21.7', f'{POLY}; {LIVY}', control=('Saguntum', 'ROM', 'opening state: an independent town under Rome\'s protection'), callout='')
ev('PWE-44', 'event', 'Hannibal takes command; the Olcades subdued', *Y(221), (221, 8, 1), 'year', 'olcades', 'Polybius 3.13.5-7; Livy 21.5 (p. 27); Goldsworthy p. 394; Walbank p. 317; Lazenby p. 22', f'{POLY}; {LIVY}; {GOLD}; S225; {LAZ}',
   dagger='†', hyp='PWH-76', callout="Hannibal, given the command at twenty-six, storms the chief town of the Olcades, probably on the upper Guadiana (Polybius's Althaea, Livy's Cartala: not located), and winters at New Carthage.")
ev('PWC-18', 'clash', 'The Vaccaei: Salmantica and Arbucala stormed', (220, 4, 1), (220, 9, 30), (220, 6, 1), 'year', 'salmantica', 'Polybius 3.14.1; Livy 21.5 (p. 27); Lazenby p. 22', f'{POLY}; {LIVY}; {LAZ}',
   result='CAR', dagger='†', callout="Against the Vaccaei on the Douro Hannibal storms Helmantica (Salamanca) and Arbucala (Toro).")
ev('PWC-19', 'clash', 'The Carpetani beaten at the Tagus crossing', (220, 6, 1), (220, 10, 31), (220, 8, 15), 'year', 'b_tagus', 'Polybius 3.14.2-8; Livy 21.5 (pp. 27-28); Lazenby p. 22', f'{POLY}; {LIVY}; {LAZ}',
   result='CAR', dagger='†', callout="On the way back the Carpetani and their allies catch him at the Tagus; he crosses, waits for them in the ford, and routs them with his cavalry and about forty elephants.")
ev('PWP-25', 'control', 'Saguntum falls', (219, 10, 1), (218, 1, 31), (219, 12, 1), 'season', 'saguntum', 'Polybius 3.17 (eight months); Livy 21.7-15 (pp. 29-38); Goldsworthy pp. 144-145; Walbank p. 328; Lazenby p. 26', f'{POLY}; {LIVY}; {GOLD}; S225; {LAZ}',
   dagger='†', hyp='PWH-45', season='late 219', control=('Saguntum', 'CAR', 'stormed after an eight months\' siege'),
   callout="After eight months' siege Saguntum is stormed; its booty goes to Carthage. Rome demands Hannibal's surrender and declares war.")
ev('PWE-45', 'event', 'Troops exchanged between Spain and Africa; Hasdrubal left in Spain', (219, 11, 1), (218, 3, 31), (218, 2, 1), 'season', 'ncarthage', 'Polybius 3.33.5-16; Livy 21.21-22 (pp. 44-45)', f'{POLY}; {LIVY}',
   drawn=False, season='winter 219/218', callout="Hannibal sends Spanish troops to Africa and African troops to Spain, and leaves his brother Hasdrubal in Spain with 50 quinqueremes and 21 elephants.")
# leg 1
ev('PWE-46', 'event', 'Hannibal leaves New Carthage', (218, 4, 15), (218, 6, 30), (218, 6, 8), 'season', 'ncarthage', 'Polybius 3.35.1; Livy 21.23 (p. 46); Goldsworthy p. 154; Lazenby pp. 33, 275; Walbank p. 366', f'{POLY}; {LIVY}; {GOLD}; {LAZ}; S225',
   dagger='†', hyp='PWH-46', season='late spring 218', callout="Late spring 218: Hannibal marches from New Carthage with 37 elephants and an army Polybius puts at 90,000 foot and 12,000 horse, figures historians doubt.")
ev('PWE-47', 'event', 'The Ebro crossed in three columns', (218, 6, 1), (218, 8, 31), (218, 7, 15), 'season', 'ebro_x', 'Livy 21.23 (p. 46); Goldsworthy p. 158; Lazenby p. 275', f'{LIVY}; {GOLD}; {LAZ}',
   season='summer 218', callout="He crosses the Ebro in three columns.")
ev('PWC-20', 'clash', 'The peoples north of the Ebro subdued', (218, 6, 1), (218, 8, 31), (218, 8, 5), 'season', 'b_ilergetes', 'Polybius 3.35.2-3; Livy 21.23 (p. 46)', f'{POLY}; {LIVY}',
   result='CAR', season='summer 218', callout="North of the Ebro he subdues the Ilergetes, Bargusii, Aerenosii and Andosini, storming towns at heavy cost.")
ev('PWE-48', 'event', 'Hanno left north of the Ebro', (218, 6, 1), (218, 8, 31), (218, 8, 25), 'season', 'b_ilergetes', 'Polybius 3.35.4-7; Livy 21.23 (p. 46); Lazenby p. 34', f'{POLY}; {LIVY}; {LAZ}',
   dagger='†', season='summer 218', callout="He leaves Hanno north of the Ebro with 10,000 foot and 1,000 horse and the heavy baggage, sends as many home, and goes on with 50,000 foot and 9,000 horse.")
ev('PWE-49', 'event', 'Over the Pyrenees; the Gauls at Ruscino bought off', (218, 8, 1), (218, 9, 15), (218, 9, 2), 'season', 'iliberris', 'Livy 21.24 (p. 47); Polybius 3.40.1', f'{LIVY}; {POLY}',
   season='late summer 218', callout="Over the Pyrenees he camps at Iliberris (Elne); the Gauls gathered at Ruscino are won over with gifts.")
# leg 2
ev('PWE-50', 'event', 'P. Scipio sails to the Rhone', (218, 8, 15), (218, 9, 30), (218, 9, 21), 'month', 'rhone_mouth', 'Polybius 3.41.4-6; Livy 21.26 (p. 49)', f'{POLY}; {LIVY}',
   season='Sept 218', callout="The consul Publius Scipio sails from Pisae with sixty ships and lands at the eastern mouth of the Rhone, not knowing Hannibal is so near.")
ev('PWC-21', 'clash', 'The Rhone crossing', (218, 9, 1), (218, 9, 30), (218, 9, 25), 'month', 'crossing', 'Polybius 3.42-43; Livy 21.26-28 (pp. 49-51); Goldsworthy pp. 159-160; Lazenby pp. 35-36', f'{POLY}; {LIVY}; {GOLD}; {LAZ}',
   result='CAR', dagger='†', hyp='PWH-07', callout="Hanno crosses 200 stades upstream, signals by smoke, and falls on the Volcae from behind as the army crosses in boats; the Gauls scatter.")
ev('PWE-51', 'event', 'The elephants ferried over', (218, 9, 1), (218, 9, 30), (218, 9, 27), 'month', 'crossing', 'Polybius 3.46; Livy 21.28 (p. 51); Goldsworthy p. 160; Lazenby p. 37', f'{POLY}; {LIVY}; {GOLD}; {LAZ}',
   drawn=False, callout="The 37 elephants are ferried over on rafts covered with earth; some fall in and wade across.")
ev('PWC-22', 'clash', 'Cavalry skirmish by the Rhone', (218, 9, 1), (218, 9, 30), (218, 9, 26), 'month', 'b_skirmish', 'Polybius 3.44.3, 3.45.1-3; Livy 21.29 (p. 52); Goldsworthy pp. 161-162', f'{POLY}; {LIVY}; {GOLD}',
   result='ROM', dagger='†', callout="300 Roman horse and Gallic mercenaries meet 500 Numidians scouting for Hannibal and drive them off: about 140 dead on the Roman side and over 200 Numidians (Livy has 160).")
ev('PWE-52', 'event', 'Scipio three days late; Gnaeus sent to Spain', (218, 9, 15), (218, 10, 15), (218, 9, 30), 'month', 'crossing', 'Polybius 3.49.1-4; Livy 21.32 (p. 56); Goldsworthy p. 162', f'{POLY}; {LIVY}; {GOLD}',
   dagger='†', callout="Scipio reaches the empty camp three days after Hannibal has gone. He sends his brother Gnaeus on to Spain with the army and sails back to Italy himself.")
# leg 3
ev('PWE-53', 'event', 'The Island', (218, 9, 20), (218, 10, 10), (218, 9, 30), 'month', 'island', 'Polybius 3.49.5-13; Livy 21.31 (p. 55); Lazenby pp. 37-39', f'{POLY}; {LIVY}; {LAZ}',
   dagger='†', hyp='PWH-08', callout="Four days up the river, at the Island, Hannibal helps the elder of two brothers to the throne; in return he gets food, weapons, clothes and boots, and an escort.")
ev('PWE-54', 'event', 'Ten days "along the river"', (218, 10, 1), (218, 10, 31), (218, 10, 14), 'month', 'stnazaire', 'Polybius 3.50.1; Livy 21.31-32 (pp. 55-56); Lazenby pp. 39-41', f'{POLY}; {LIVY}; {LAZ}',
   dagger='†', hyp='PWH-09; PWH-47', callout="Ten days and 800 stades along the river (Lazenby: up the Rhone and into the Isere valley) bring him to the foot of the climb.")
# leg 4
ev('PWC-23', 'clash', 'The first defile: the Allobroges', (218, 10, 1), (218, 10, 31), (218, 10, 16), 'month', 'b_bourne', 'Polybius 3.50.2-51.13; Livy 21.32-33 (pp. 56-58); Goldsworthy pp. 163-164; Lazenby pp. 42-43', f'{POLY}; {LIVY}; {GOLD}; {LAZ}',
   result='CAR', dagger='†', callout="The Allobroges hold the heights over a defile by day. Hannibal seizes them by night, beats off their attack on the column, and takes their town and its stores.")
ev('PWC-24', 'clash', 'The ambush in the gorge', (218, 10, 15), (218, 11, 5), (218, 10, 23), 'month', 'b_gorge', 'Polybius 3.52-53; Livy 21.34-35 (pp. 58-60); Goldsworthy p. 165; Lazenby p. 44', f'{POLY}; {LIVY}; {GOLD}; {LAZ}',
   result='CAR', dagger='†', callout="Tribesmen who came with branches and hostages lead him into a gorge and attack. He spends the night by a white rock; the column gets through with heavy loss.")
ev('PWE-55', 'event', 'The summit', (218, 10, 20), (218, 11, 10), (218, 11, 1), 'month', 'clapier', 'Polybius 3.53.9-54.3; Livy 21.35 (p. 60); Goldsworthy pp. 163, 165; Lazenby pp. 45-46', f'{POLY}; {LIVY}; {GOLD}; {LAZ}',
   dagger='†', hyp='PWH-10', callout="On the ninth day he reaches the pass and waits two days for stragglers, near the setting of the Pleiades, with snow on the heights; he shows his men the plain of the Po.")
ev('PWE-56', 'event', 'The descent and the landslip', (218, 11, 1), (218, 11, 15), (218, 11, 6), 'month', 'segusio', 'Polybius 3.54.4-55.9; Livy 21.35-37 (pp. 60-62); O\'Connell pp. 103-104; Lazenby p. 47', f'{POLY}; {LIVY}; {OCON}; {LAZ}',
   dagger='†', hyp='PWH-48', callout="Going down, a landslip has carried away the path. A day's work makes a way for the horses and mules; three more for the starving elephants.")
ev('PWE-57', 'event', 'Into the plain of the Po', (218, 11, 1), (218, 11, 20), (218, 11, 8), 'month', 'segusio', 'Polybius 3.56.1-4; Livy 21.38 (pp. 62-63); Goldsworthy pp. 166-167; Lazenby p. 277', f'{POLY}; {LIVY}; {GOLD}; {LAZ}',
   dagger='†', callout="Five months from New Carthage he is in Italy with, by his own inscription, 12,000 African and 8,000 Iberian foot and no more than 6,000 horse.")
# leg 5
ev('PWE-58', 'event', 'Scipio over the Po', (218, 10, 15), (218, 11, 30), (218, 11, 15), 'month', 'placentia', 'Polybius 3.56.5-6, 3.60.11-12; Livy 21.32, 21.39 (pp. 56, 64); Lazenby p. 52', f'{POLY}; {LIVY}; {LAZ}',
   dagger='†', callout="Scipio lands at Pisae, takes over the praetors' army and crosses the Po at Placentia.")
ev('PWP-26', 'control', "The Taurini's chief town taken", (218, 11, 1), (218, 11, 30), (218, 11, 13), 'month', 'taurini_town', 'Polybius 3.60.8-10; Livy 21.39 (p. 64); Lazenby p. 49', f'{POLY}; {LIVY}; {LAZ}',
   control=("The Taurini's town", 'CAR', 'stormed in three days'), callout="The Taurini refuse his friendship; he storms their chief town in three days.")
ev('PWC-25', 'clash', 'The Ticinus', (218, 11, 1), (218, 12, 10), (218, 11, 25), 'month', 'b_ticinus', 'Polybius 3.64-65; Livy 21.45-46 (pp. 70-72); Lazenby p. 53; Hoyos Companion p. 300', f'{POLY}; {LIVY}; {LAZ}; {HOY}',
   result='CAR', dagger='†', hyp='PWH-49', callout="West of the Ticinus the two generals' cavalry meet. The Numidians ride round the Roman flanks; Scipio is wounded and carried off.")
ev('PWE-59', 'event', 'Scipio falls back to Placentia; Hannibal over the Po', (218, 11, 15), (218, 12, 10), (218, 11, 28), 'month', 'ticinus_bridge', 'Polybius 3.66; Livy 21.47 (pp. 72-73); Lazenby p. 53', f'{POLY}; {LIVY}; {LAZ}',
   callout="Scipio falls back over the Ticinus and the Po to Placentia. Hannibal takes the 600 left to break the bridge and crosses the Po two days upstream on boats.")
ev('PWE-60', 'event', 'Gauls desert the Roman camp', (218, 11, 15), (218, 12, 15), (218, 12, 2), 'month', 'roman_w_camp', 'Polybius 3.67.1-3; Livy 21.48 (p. 73)', f'{POLY}; {LIVY}',
   drawn=False, callout="2,000 Gallic foot and about 200 horse kill the guards at the gates and go over to Hannibal.")
ev('PWE-61', 'event', 'Scipio moves to the Trebia', (218, 11, 20), (218, 12, 15), (218, 12, 4), 'month', 'cam_rom', 'Polybius 3.67.9-68.5; Livy 21.48 (p. 73); Lazenby p. 54', f'{POLY}; {LIVY}; {LAZ}',
   callout="Scipio crosses the Trebia to the first hills and camps; Hannibal camps across the river about 40 stades off.")
ev('PWP-00k', 'control', 'Clastidium at the start', *Y(218), (218, 1, 1), 'year', 'clastidium', 'Polybius 3.69.1 (a Roman store)', f'{POLY}', control=('Clastidium', 'ROM', 'opening state'))
ev('PWP-27', 'control', 'Clastidium betrayed', (218, 11, 20), (218, 12, 20), (218, 12, 8), 'month', 'clastidium', 'Polybius 3.69.1-4; Livy 21.48 (p. 73); Lazenby p. 55', f'{POLY}; {LIVY}; {LAZ}',
   control=('Clastidium', 'CAR', 'betrayed by its commander'), callout="Clastidium (Casteggio), the Roman store, is betrayed to him by its commander, a man of Brundisium.")
ev('PWE-62', 'event', "Sempronius's army from Sicily", (218, 9, 1), (218, 12, 10), (218, 11, 15), 'month', 'ariminum', 'Polybius 3.61, 3.68.12-14; Livy 21.51 (p. 77); Walbank p. 396; Lazenby p. 55', f'{POLY}; {LIVY}; S225; {LAZ}',
   dagger='†', hyp='PWH-50', callout="Recalled from Lilybaeum, the consul Sempronius sends his army north under oath to gather at Ariminum (Rimini); it marches most of the way by land and is there about the middle of November. Livy has it go by sea.")
ev('PWC-26', 'clash', 'Skirmish across the Trebia', (218, 12, 10), (218, 12, 31), (218, 12, 18), 'month', 'b_trebia_skirmish', 'Polybius 3.69.8-14; Livy 21.52 (p. 78)', f'{POLY}; {LIVY}',
   result='ROM', callout="Sempronius's horse and light troops drive off Hannibal's raiders across the Trebia; the success makes him eager for battle.")
ev('B4-2a', 'marker', 'The Trebia', (218, 12, 15), (218, 12, 31), (218, 12, 22), 'month', 'b_trebia', 'PWH-06', f'{POLY}; {LIVY}', result='CAR', dagger='†', hyp='PWH-06',
   callout="")
# Spain, 218
ev('PWE-63', 'event', 'Gnaeus Scipio lands at Emporiae', (218, 9, 15), (218, 11, 15), (218, 10, 10), 'season', 'emporiae', 'Polybius 3.76.1-4; Livy 21.60 (p. 87)', f'{POLY}; {LIVY}',
   season='autumn 218', callout="Gnaeus Scipio lands at Emporiae and wins over the coast as far as the Ebro.")
ev('PWC-27', 'clash', 'Cissa', (218, 9, 15), (218, 12, 15), (218, 11, 10), 'season', 'cissa', 'Polybius 3.76.5-7; Livy 21.60 (p. 87)', f'{POLY}; {LIVY}',
   result='ROM', dagger='†', hyp='PWH-18', season='autumn 218', callout="Near Cissa he beats Hanno, takes him and his camp, and with it the baggage Hannibal left behind.")
ev('PWC-28', 'clash', 'Hasdrubal near Tarraco', (218, 10, 1), (218, 12, 31), (218, 11, 25), 'season', 'b_tarraco', 'Polybius 3.76.8-11; Livy 21.61 (pp. 88-89)', f'{POLY}; {LIVY}',
   result='CAR', season='autumn 218', callout="Too late to save Hanno, Hasdrubal crosses the Ebro, cuts up the Roman crews scattered near Tarraco, and falls back over the river.")

for e in E: e['pt'] = P[e['place']]
EV = {e['id']: e for e in E}

# ---------------------------------------------------------------- forces and their steps (one symbol a side; SR-33)
T = []
def tr(i, side, force, cmdr, branch, size, steps): T.append(dict(id=i, side=side, force=force, cmdr=cmdr, branch=branch, size=size, steps=steps))
# step: (show (y,m,d), place, tie, route kind into it, note)
tr('T2a-HA', 'CAR', "Hannibal's army", 'Hannibal', 'infantry', "20,000 foot and 6,000 horse in Italy, from Hannibal's own inscription at Lacinium (Polybius 3.56.4); Polybius's earlier figures are doubted (PWH-46)", [
    ((221, 3, 1), 'ncarthage', '', None, 'New Carthage, 221'),
    ((221, 8, 1), 'olcades', 'PWE-44', 'land', 'The Olcades subdued; their town stormed (not located)'),
    ((221, 11, 1), 'ncarthage', '', 'land', 'Winter at New Carthage'),
    ((220, 6, 1), 'salmantica', 'PWC-18', 'land', 'Salmantica stormed'),
    ((220, 7, 1), 'arbucala', '', 'land', 'Arbucala stormed'),
    ((220, 8, 15), 'b_tagus', 'PWC-19', 'land', 'The Carpetani routed at the Tagus'),
    ((220, 11, 1), 'ncarthage', '', 'land', 'Winter at New Carthage'),
    ((219, 5, 1), 'saguntum', '', 'land', 'The siege begins, just before summer'),
    ((219, 12, 1), 'saguntum', 'PWP-25', 'land', 'Saguntum stormed'),
    ((218, 1, 15), 'ncarthage', '', 'land', 'Winter at New Carthage'),
    ((218, 6, 8), 'ncarthage', 'PWE-46', 'land', 'The march begins (Lazenby\'s diary: 8 June, an arbitrary date)'),
    ((218, 7, 15), 'ebro_x', 'PWE-47', 'land', 'The Ebro, in three columns'),
    ((218, 8, 5), 'b_ilergetes', 'PWC-20', 'land', 'The peoples north of the Ebro'),
    ((218, 8, 28), 'emporiae', '', 'land', 'Emporium (Lazenby p. 275)'),
    ((218, 9, 2), 'iliberris', 'PWE-49', 'land', 'Iliberris; the Gauls at Ruscino bought off'),
    ((218, 9, 9), 'narbo', '', 'land', 'Narbo'),
    ((218, 9, 20), 'crossing', '', 'land', 'At the Rhone, four days from the sea'),
    ((218, 9, 25), 'crossing', 'PWC-21', 'land', 'The crossing forced'),
    ((218, 9, 30), 'island', 'PWE-53', 'land', 'The Island'),
    ((218, 10, 10), 'isere_conf', '', 'land', 'Up the Rhone to the Isere (Lazenby pp. 40-41)'),
    ((218, 10, 14), 'stnazaire', 'PWE-54', 'land', 'The foot of the climb, after ten days along the river'),
    ((218, 10, 16), 'b_bourne', 'PWC-23', 'land', 'The first defile'),
    ((218, 10, 17), 'allobroges_town', '', 'land', "The Allobroges' town, a day's rest"),
    ((218, 10, 21), 'tencin', '', 'land', 'The tribesmen with branches'),
    ((218, 10, 23), 'b_gorge', 'PWC-24', 'land', 'The ambush in the gorge'),
    ((218, 10, 25), 'aiguebelle', '', 'land', 'Into the Maurienne'),
    ((218, 10, 28), 'stjean', '', 'land', 'Up the Arc'),
    ((218, 10, 31), 'bramans', '', 'land', 'The foot of the pass'),
    ((218, 11, 1), 'clapier', 'PWE-55', 'land', 'The summit; two days\' halt'),
    ((218, 11, 6), 'segusio', 'PWE-56', 'land', 'The landslip; the way down'),
    ((218, 11, 8), 'segusio', 'PWE-57', 'land', 'In the plain'),
    ((218, 11, 13), 'taurini_town', 'PWP-26', 'land', "The Taurini's town stormed"),
    ((218, 11, 25), 'b_ticinus', 'PWC-25', 'land', 'The Ticinus'),
    ((218, 11, 28), 'ticinus_bridge', 'PWE-59', 'land', 'The 600 at the bridge'),
    ((218, 11, 30), 'po_x', '', 'land', 'Over the Po on boats'),
    ((218, 12, 4), 'cam_car', '', 'land', 'Camp 40 stades from the Romans'),
    ((218, 12, 22), 'cam_car', 'B4-2a', 'land', 'The Trebia'),
])
tr('T2a-VA', 'IND', 'The Vaccaei', 'Vaccaei', 'infantry', 'no figure in the sources', [
    ((220, 4, 1), 'arbucala', '', None, 'On the middle Douro (Walbank p. 317)'),
    ((220, 6, 1), 'salmantica', 'PWC-18', 'land', 'Salmantica stormed')])
tr('T2a-CP', 'IND', 'The Carpetani and their neighbours', 'Carpetani', 'infantry', 'over 100,000 in Polybius (3.14.2), a figure no one follows', [
    ((220, 7, 1), 'b_tagus', '', None, 'Gathering north of the Tagus'),
    ((220, 8, 15), 'b_tagus', 'PWC-19', 'land', 'Routed in the ford')])
tr('T2a-IL', 'IND', 'The peoples north of the Ebro', 'Ilergetes and neighbours', 'infantry', 'no figure in the sources', [
    ((218, 7, 15), 'b_ilergetes', '', None, 'The Ilergetes, Bargusii, Aerenosii and Andosini'),
    ((218, 8, 5), 'b_ilergetes', 'PWC-20', 'land', 'Subdued')])
tr('T2a-HN', 'CAR', "Hanno's force north of the Ebro", 'Hanno', 'infantry', '10,000 foot, 1,000 horse (Polybius 3.35.5)', [
    ((218, 8, 25), 'b_ilergetes', 'PWE-48', None, 'Left north of the Ebro'),
    ((218, 11, 10), 'cissa', 'PWC-27', 'land', 'Beaten and taken at Cissa')])
tr('T2a-HD', 'CAR', "Hasdrubal's army in Spain", 'Hasdrubal', 'infantry', 'no figure in the sources read for 218', [
    ((218, 3, 1), 'ncarthage', 'PWE-45', None, 'Left in Spain'),
    ((218, 11, 15), 'dertosa', '', 'land', 'Over the Ebro, too late for Hanno'),
    ((218, 11, 25), 'b_tarraco', 'PWC-28', 'land', 'The Roman crews cut up near Tarraco; back over the Ebro')])
tr('T2a-VO', 'IND', 'The Volcae', 'Volcae', 'infantry', 'no figure in the sources', [
    ((218, 9, 20), 'crossing', '', None, 'On the east bank'),
    ((218, 9, 25), 'crossing', 'PWC-21', 'land', 'Scattered')])
tr('T2a-AL', 'IND', 'The Allobroges', 'Allobroges', 'infantry', 'no figure in the sources', [
    ((218, 10, 14), 'allobroges_town', '', None, 'Their town'),
    ((218, 10, 16), 'b_bourne', 'PWC-23', 'land', 'On the heights of the defile')])
tr('T2a-AG', 'IND', 'The tribesmen of the gorge', 'Alpine Gauls', 'infantry', 'no figure in the sources', [
    ((218, 10, 21), 'tencin', '', None, 'With branches and hostages'),
    ((218, 10, 23), 'b_gorge', 'PWC-24', 'land', 'The ambush')])
tr('T2a-PS', 'ROM', 'Publius Scipio', 'P. Cornelius Scipio, consul', 'infantry', '60 ships to the Rhone (Polybius 3.41.4); in Italy the praetors\' legions (3.40.14, 3.56.6)', [
    ((218, 9, 15), 'pisae', '', None, 'Pisae'),
    ((218, 9, 16), 'arno', '', 'land', 'The fleet sails'),
    ((218, 9, 21), 'rhone_mouth', 'PWE-50', 'sea', 'The Massaliot mouth of the Rhone, five days on'),
    ((218, 9, 30), 'crossing', 'PWE-52', 'land', 'Three days late at the crossing'),
    ((218, 10, 3), 'rhone_mouth', '', 'land', 'Back to the ships; the army goes on to Spain under Gnaeus'),
    ((218, 10, 14), 'arno', '', 'sea', 'Back off the Arno'),
    ((218, 10, 15), 'pisae', '', 'land', 'Back at Pisae (Polybius 3.56.5; Livy has Genua)'),
    ((218, 11, 15), 'placentia', 'PWE-58', 'land', "Takes over the praetors' army; over the Po at Placentia"),
    ((218, 11, 25), 'b_ticinus', 'PWC-25', 'land', 'The Ticinus; wounded'),
    ((218, 11, 29), 'roman_w_camp', '', 'land', 'Back over the Ticinus and the Po'),
    ((218, 12, 4), 'cam_rom', 'PWE-61', 'land', 'To the hills over the Trebia'),
    ((218, 12, 22), 'cam_rom', 'B4-2a', 'land', 'The Trebia')])
tr('T2a-RC', 'ROM', "Scipio's cavalry", 'Roman horse', 'cavalry', '300 horse with Gallic mercenaries (Polybius 3.41.9)', [
    ((218, 9, 23), 'rhone_mouth', '', None, 'Sent out to scout'),
    ((218, 9, 26), 'b_skirmish', 'PWC-22', 'land', 'The skirmish')])
tr('T2a-NU', 'CAR', 'The Numidian scouts', 'Numidian horse', 'cavalry', '500 horse (Polybius 3.44.3)', [
    ((218, 9, 25), 'crossing', '', None, 'Sent down the river'),
    ((218, 9, 26), 'b_skirmish', 'PWC-22', 'land', 'Driven back')])
tr('T2a-GS', 'ROM', "Gnaeus Scipio's army and fleet", 'Cn. Cornelius Scipio', 'naval', 'the greater part of the consul\'s forces (Polybius 3.49.4)', [
    ((218, 9, 30), 'crossing', 'PWE-52', None, 'Sent on to Spain from the empty camp'),
    ((218, 10, 3), 'rhone_mouth', '', 'land', 'Back to the ships'),
    ((218, 10, 10), 'emporiae', 'PWE-63', 'sea', 'Lands at Emporiae'),
    ((218, 11, 10), 'cissa', 'PWC-27', 'land', 'Cissa')])
tr('T2a-SE', 'ROM', "Sempronius's army", 'Ti. Sempronius Longus, consul', 'infantry', 'a consular army (no figure in the passage)', [
    ((218, 9, 15), 'lilybaeum', '', None, 'Recalled from Lilybaeum (about mid-September: Walbank p. 396, after De Sanctis)'),
    ((218, 9, 25), 'rhegium', '', 'sea', 'Over the strait'),
    ((218, 11, 15), 'ariminum', 'PWE-62', 'land', "Ariminum, forty days' march from Rhegium (Walbank p. 396; Lazenby p. 55)"),
    ((218, 12, 6), 'cam_rom', '', 'land', 'Joins Scipio'),
    ((218, 12, 18), 'b_trebia_skirmish', 'PWC-26', 'land', 'The skirmish across the Trebia'),
    ((218, 12, 22), 'cam_rom', 'B4-2a', 'land', 'The Trebia')])

# ---------------------------------------------------------------- land and sea (SR-46): the med-ancient coast, a coarse grid for paths
G = json.load(open(MED, encoding='utf-8'))
sea = unary_union([shape(f['geometry']) for f in G['features'] if f['properties'].get('kind') == 'sea'])
LON0, LON1, LAT0, LAT1, DD = -7.0, 19.0, 35.0, 46.4, 0.03
nx, ny = int((LON1 - LON0) / DD) + 1, int((LAT1 - LAT0) / DD) + 1
X, Yg = np.meshgrid(LON0 + np.arange(nx) * DD, LAT0 + np.arange(ny) * DD)
SEA = shapely.contains_xy(sea.buffer(-0.01), X, Yg); LAND = ~shapely.contains_xy(sea.buffer(0.01), X, Yg)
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
    mask = SEA if kind == 'sea' else LAND; s = nearest(mask, cell(*A)); t = nearest(mask, cell(*B)); cl = math.cos(math.radians(41))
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

ROUTES, rows, problems = [], [], []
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
                rdesc = '%s, computed path round the %s (inferred, low; not from a source)' % (kind, 'land' if kind == 'sea' else 'sea') if pp else '%s, straight (NO PATH)' % kind
            c = crossing_km(kind, pts, ea, eb)
            if c: cross = '%s route crosses %s for %s km' % (kind, 'land' if kind == 'sea' else 'sea', c); problems.append((t['id'], key, cross))
            ROUTES.append(dict(track=t['id'], to=key, kind=kind, desc=rdesc, coords=[[round(a, 5), round(b, 5)] for a, b in pts]))
        dist = lim = ok_d = ok = ''
        if tie:
            e = EV[tie]; q = e['pt']; dist = round(hav((p['lat'], p['lon']), (q['lat'], q['lon'])), 2); lim = max(p['prec'], q['prec']) / 1000
            ok_d = dnum(e['a']) <= dnum(show) <= dnum(e['b']); ok = dist <= lim and ok_d
            if not ok: problems.append((t['id'], key, 'tie %s: %s km (limit %s), dates ok %s' % (tie, dist, lim, ok_d)))
        if n == len(t['steps']) - 1 and (not tie or EV[tie]['kind'] not in ('clash', 'control', 'marker')):
            problems.append((t['id'], key, 'last step not tied to a clash, a change of control or the battle'))
        method = 'stated' if p['named'] else 'inferred'; conf = 'medium' if method == 'stated' else 'low'
        rows.append([t['id'], '2a', t['side'], t['force'], t['cmdr'], t['branch'], t['size'], D(show), key, p['place_id'], round(p['lat'], 5), round(p['lon'], 5), p['prec'],
                     p['basis'], method, conf, rdesc, cross, tie, dist, lim, ok_d, ok, note])
        prev = p


def w(name, head, data):
    with open(os.path.join(OUT, name), 'w', newline='', encoding='utf-8') as f: c = csv.writer(f); c.writerow(head); c.writerows(data)


w('pw-ch2-2a-steps-proposed.csv', ['track', 'section', 'side', 'force', 'commander', 'branch', 'size_label', 'show', 'place', 'place_id', 'lat', 'lon', 'precision_m', 'coord_basis',
                                    'method', 'confidence', 'route_in', 'route_check', 'tie', 'dist_km', 'tie_limit_km', 'tie_dates_ok', 'tie_ok', 'note'], rows)
w('pw-ch2-2a-events-proposed.csv', ['id', 'section', 'kind', 'name', 'earliest', 'latest', 'show', 'date_precision', 'season', 'place_id', 'lat', 'lon', 'precision_m', 'coord_basis', 'result',
                                     'dagger', 'hypothesis_ids', 'method', 'confidence', 'drawn', 'sources', 'source_ids', 'callout'],
  [[e['id'], '2a', e['kind'], e['name'], D(e['a']), D(e['b']), D(e['show']), e['prec'], e['season'], e['pt']['place_id'], round(e['pt']['lat'], 5), round(e['pt']['lon'], 5), e['pt']['prec'],
    e['pt']['basis'], e['result'], e['dagger'], e['hyp'], 'stated' if e['pt']['named'] else 'inferred', 'medium' if e['pt']['named'] else 'low', 'yes' if e['drawn'] else 'no (callout only)',
    e['src'], e['sids'], e['callout']] for e in E])
w('pw-ch2-2a-control-proposed.csv', ['control_id', 'section', 'place', 'place_id', 'lat', 'lon', 'held_by', 'change', 'from', 'show', 'date_precision', 'sources', 'source_ids'],
  [[e['id'], '2a', e['control'][0], e['pt']['place_id'], round(e['pt']['lat'], 5), round(e['pt']['lon'], 5), e['control'][1], e['control'][2], D(e['a']), D(e['show']), e['prec'], e['src'], e['sids']]
   for e in E if e['control']])
w('pw-ch2-2a-gazetteer-proposed.csv', ['place_id', 'ancient', 'modern_name', 'lat', 'lon', 'precision_m', 'ident_status', 'basis', 'pleiades_id'], [[pid, anc, mod, la, lo, pr, st, b, pl] for _, pid, anc, mod, la, lo, pr, st, b, pl in NEW])
LEGS = [('L0', '221 to 219: Spain', (221, 1, 1), (218, 5, 31), 'Before the march: Hannibal takes command in Spain, campaigns on the Tagus and the Douro, and takes Saguntum.'),
        ('L1', 'Summer 218: to the Pyrenees', (218, 6, 1), (218, 9, 10), 'Late spring 218: Hannibal marches from New Carthage for Italy.'),
        ('L2', 'September 218: the Rhone', (218, 9, 11), (218, 9, 30), 'At the Rhone the Volcae hold the far bank, and a Roman consul has landed at its mouth.'),
        ('L3', 'Late September to mid-October 218: to the foot of the Alps', (218, 10, 1), (218, 10, 15), 'Hannibal turns up the river, away from the Roman army.'),
        ('L4', 'October and November 218: the Alps', (218, 10, 16), (218, 11, 10), 'The climb: two attacks by the mountain peoples, the pass, and the way down.'),
        ('L5', 'November and December 218: the Po, and Spain', (218, 11, 11), (218, 12, 22), 'In the plain of the Po both Roman consuls come against him; in Spain, Gnaeus Scipio lands.')]
w('pw-ch2-2a-legs-proposed.csv', ['section', 'leg', 'title', 'from', 'to', 'opening_callout'], [['2a', l, ti, D(a), D(b), c] for l, ti, a, b, c in LEGS])
json.dump({'type': 'FeatureCollection', 'features': [{'type': 'Feature', 'properties': {k: v for k, v in r.items() if k != 'coords'}, 'geometry': {'type': 'LineString', 'coordinates': r['coords']}}
                                                     for r in ROUTES]}, open(os.path.join(OUT, 'pw-ch2-2a-routes-proposed.geojson'), 'w', encoding='utf-8'))
print('2a: %d events, %d tracks, %d steps, %d routes' % (len(E), len(T), len(rows), len(ROUTES)))
for x in problems: print('PROBLEM', x)
