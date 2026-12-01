"""Punic Wars, Chapter 1: the rows Session 5 proposed (30 Nov 2026, Opus), regenerated in the repo for Session 7 (1 Dec 2026).

  python3 -I pipeline/punic_ch1_session5_rows_2026_11_30.py

This is the Session 5 script of the Project (`claude/pw-ch1-session5-scripts.py`: ch1_places, ch1_events, ch1_tracks, ch1_grid, ch1_route,
ch1_build, ch1_more), retyped into one file with its paths pointed at the repo. It changes no fact. It writes the eight files that Session 5
put in the Project (`claude/pw-ch1-*-proposed.*`) into pipeline/punic_ch1_session7_rows/, where the Session 7 load script reads them.

One thing differs from the Project copies, as Session 6 asked: the points come from the names index as it stands now, so the Mylae steps
and the routes into them use the moved point PN-B-MYLAE (38.268, 15.310; PWH-41, decided by Morgan on 1 Dec 2026), not 38.27, 15.20.
"""
import csv, heapq, json, math, os, sys

import numpy as np
import shapely
from shapely.geometry import LineString, Point, shape
from shapely.ops import substring, unary_union

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
GAZ = os.path.join(ROOT, 'data', 'WarMapper battle data', 'csv', 'Sources and notes', 'Gazetteer.csv')
MED = os.path.join(ROOT, 'data', 'recon', 'med-ancient.geojson')
OUT = os.path.join(HERE, 'punic_ch1_session7_rows'); os.makedirs(OUT, exist_ok=True)

# ==================== ch1_places ====================
g = {r['place_id']: r for r in csv.DictReader(open(GAZ, encoding='utf-8'))}


def gz(pid, prec=None, basis=None):
    r = g[pid]
    return dict(place_id=pid, lat=float(r['lat']), lon=float(r['lon']), prec=int(prec or r['precision_m'] or 1000),
                basis=basis or f"Names index {pid} ({r['modern_name']}; {r['point_set_by'] or 'Pleiades point'})", src='S186' if not basis else '')


P = {}
for key, pid in {
    'messana': 'PN-MESSANA', 'rhegium': 'PN-RHEGIUM',
    'lipara': 'PN-LIPARA', 'tyndaris': 'PN-TYNDARIS', 'segesta': 'PN-SEGESTA', 'panormus': 'PN-PANORMUS',
    'hercte': 'PN-HERCTE', 'thermae': 'PN-THERMAE', 'agrigentum': 'PN-AGRIGENTUM', 'phintias': 'PN-PHINTIAS',
    'ecnomus': 'PN-ECNOMUS', 'heraclea': 'PN-HERACLEA-MINOA', 'camarina': 'PN-CAMARINA', 'pachynus': 'PN-PACHYNUM',
    'syracuse': 'PN-SYRACUSAE', 'lilybaeum': 'PN-LILYBAEUM', 'drepana': 'PN-DREPANA', 'eryx': 'PN-ERYX',
    'aegusa': 'PN-AEGUSA', 'hiera': 'PN-HIERA', 'sulci': 'PN-SULCI', 'aleria': 'PN-ALALIA', 'cumae': 'PN-CUMAE',
    'locri': 'PN-LOCRI', 'carthage': 'PN-CARTHAGO', 'aspis': 'PN-ASPIS', 'tunes': 'PN-TUNES',
    'hermaeum': 'PN-HERMAEUM', 'meninx': 'PN-MENINX', 'roma': 'PN-ROMA',
    'b_mylae': 'PN-B-MYLAE', 'b_tyndaris': 'PN-B-TYNDARIS', 'b_ecnomus': 'PN-B-ECNOMUS', 'b_adys': 'PN-B-ADYS',
    'b_tunes': 'PN-B-TUNES', 'b_hermaeum': 'PN-B-HERMAEUM', 'b_panormus': 'PN-B-PANORMUS',
    'b_drepana': 'PN-B-DREPANA', 'b_aegates': 'PN-B-AEGATES',
}.items():
    P[key] = gz(pid)

# Not in the index yet: Pleiades points (S186), proposed as new Gazetteer rows
NEW = [
    # key, proposed id, ancient, modern, pleiades id, lat, lon, prec, status, note
    ('hippana', 'PN-HIPPANA', 'Hippana', 'Monte dei Cavalli, Prizzi', '462247', 37.70185, 13.43578, 1000, 'probable', "Diodorus 23.9.5's Sittana is probably the same place (Lazenby p. 76)"),
    ('mytistratus', 'PN-MYTISTRATUS', 'Mytistratus (Mytistraton)', 'Monte Castellazzo di Marianopoli', '462381', 37.60426, 13.93402, 1000, 'probable', 'Coins inscribed MYTI found near Marianopoli (Lazenby p. 75)'),
    ('henna', 'PN-HENNA', 'Henna (Enna)', 'Enna', '462236', 37.56720, 14.28015, 1000, 'certain', ''),
    ('cephaloedium', 'PN-CEPHALOEDIUM', 'Cephaloedium (Kephaloidion)', 'Cefalu', '462154', 38.03814, 14.02557, 1000, 'certain', ''),
    ('solus', 'PN-SOLUS', 'Solus (Solous)', 'Solanto, Santa Flavia', '462497', 38.08250, 13.52745, 1000, 'certain', 'The later town Soluntum (Solunto) is Pleiades 462498'),
    ('selinus', 'PN-SELINUS', 'Selinus', 'Selinunte (ruins)', '462489', 37.58828, 12.82489, 1000, 'certain', ''),
    ('olbia', 'PN-OLBIA', 'Olbia', 'Olbia, Sardinia', '471987', 40.92300, 9.50043, 1000, 'certain', ''),
    ('caralis', 'PN-CARALIS', 'Caralis', 'Cagliari', '471899', 39.214886, 9.109522, 1000, 'certain', 'A waypoint only (the sea route round southern Sardinia)'),
    ('cossyra', 'PN-COSSYRA', 'Cossyra', 'Pantelleria (the harbour town)', '462167', 36.83146, 11.94504, 1000, 'certain', ''),
    ('melita', 'PN-MELITA', 'Melita', 'Malta', '462311', 35.88781, 14.43845, 10000, 'certain', 'Pleiades gives a rough point for the island'),
    ('palinurus', 'PN-PALINURUS-PR', 'Palinurus Promontorium', 'Capo Palinuro', '452399', 40.03048, 15.27285, 1000, 'certain', ''),
    ('gela', 'PN-GELA', 'Gela', 'Gela', '462214', 37.06309, 14.25847, 1000, 'certain', ''),
    ('echetla', 'PN-ECHETLA', 'Echetla', 'Echetla (Grammichele?)', '465884', 37.23276, 14.62406, 1000, 'probable', ''),
    ('hadranum', 'PN-HADRANUM', 'Hadranum (Adranon)', 'Adrano', '462074', 37.66197, 14.83337, 1000, 'certain', ''),
    ('centuripa', 'PN-CENTURIPA', 'Centuripa', 'Centuripe', '462153', 37.62407, 14.74002, 1000, 'certain', ''),
    ('vaticanum', 'PN-VATICANUM-PR', 'the Italian headland (Vaticanum Pr.?)', 'Capo Vaticano', '452467', 38.61937, 15.82819, 1000, 'disputed', 'PWH-22: Lazenby p. 67, "perhaps"'),
    ('halycus', 'PN-HALYCUS', 'Halycus', 'Platani (river)', '462229', 37.50186, 13.54158, 1000, 'certain', 'River; Carthalo rests his fleet at its mouth (Diodorus 24.1.8)'),
]
for key, pid, anc, mod, pl, lat, lon, prec, st, note in NEW:
    P[key] = dict(place_id=pid, lat=lat, lon=lon, prec=prec, basis=f'Pleiades {pl} ({mod}), proposed new index row {pid}', src='S186',
                  new=dict(ancient=anc, modern=mod, pleiades=pl, status=st, note=note))

# Macella: the index has no point. Pleiades 465948 (rough): "near Camporeale". Camporeale: Wikipedia (37.900, 13.100). Low, 8 km.
P['macella'] = dict(place_id='PN-MACELLA', lat=37.900, lon=13.100, prec=8000,
                    basis='Pleiades 465948 (rough): near Camporeale; the point is Camporeale (Wikipedia, 37.900 N 13.100 E); proposed for the index row, low',
                    src='S186; S218', upd=True)

# Storm points (Morgan, 30 Nov 2026: a storm icon where the ships were approximately lost): computed offshore, wide circles
P['storm_camarina'] = dict(place_id='', lat=36.835, lon=14.420, prec=20000,
                           basis='Computed: about 4 km off Camarina (PN-CAMARINA), seaward; the sources name Camarina (Polybius 1.37, 1.54; Diodorus 23.18.1, 24.1.9), and Diodorus has wreckage as far as Pachynus (23.18.1)', src='')
P['storm_palinurus'] = dict(place_id='', lat=40.005, lon=15.240, prec=25000,
                            basis='Computed: about 4 km off Capo Palinuro (Pleiades 452399), seaward; Orosius 4.9.11 names the cape (via Lazenby p. 118); Polybius 1.39.6 only says on the open-sea run to Rome', src='')


def at(key, prec, basis):
    d = dict(P[key]); d['prec'] = prec; d['basis'] = basis; return d


P['b_messana'] = at('messana', 5000, 'At Messana (PN-MESSANA): Polybius 1.11 to 12 places both fights outside the city; not closer')
P['b_agrigentum'] = at('agrigentum', 3000, 'Outside Agrigentum (PN-AGRIGENTUM): Polybius 1.19, between the Roman lines and the hill Torus, not placed closer')
P['b_lipara'] = at('lipara', 1500, 'The harbour of Lipara (PN-LIPARA): Polybius 1.21.6 to 8')
P['b_vaticanum'] = at('vaticanum', 15000, 'Off Capo Vaticano (proposed PN-VATICANUM-PR): Polybius 1.21.11 says only the Italian headland; Lazenby p. 67 "perhaps" Cape Vaticano (PWH-22)')
P['b_thermae'] = at('thermae', 15000, 'Between Paropus (not located) and Thermae (PN-THERMAE): Polybius 1.24.4; drawn at Thermae with a wide circle')
P['b_aleria'] = at('aleria', 2000, "Aleria (PN-ALALIA): Zonaras 8.11; Scipio's epitaph")
P['b_sulci'] = at('sulci', 3000, 'The harbour of Sulci (PN-SULCI): Zonaras 8.12 and Dio; Polybius 1.24.6 "one of the harbours of Sardinia" (PWH-25)')
P['b_drepana254'] = at('drepana', 3000, 'Drepana (PN-DREPANA): Diodorus 23.18.3; not placed closer')
P['b_phintias'] = at('phintias', 5000, 'Off Phintias (PN-PHINTIAS): Diodorus 24.1.7; Polybius 1.53.10 a small town with no harbour, not named (PWH-34)')
P['b_lilybaeum'] = at('lilybaeum', 2000, 'Lilybaeum (PN-LILYBAEUM): the siege lines, Polybius 1.41 to 48')
P['b_meninx'] = at('meninx', 10000, 'The shoals by Meninx (Djerba): Polybius 1.39.3 names the island only; its point with a 10 km circle')

# ==================== ch1_events ====================
# Dates: years BCE. span = (earliest, latest) as (y, m, d) BCE; show = the playback's reading, an ordering inside the sources' span, never
# printed as a day (date_precision says what is printed).


def Y(y): return ((y, 1, 1), (y, 12, 31))


def SEASON(y, s):
    return {'spring': ((y, 3, 1), (y, 5, 31)), 'summer': ((y, 6, 1), (y, 8, 31)), 'autumn': ((y, 9, 1), (y, 11, 30)), 'early summer': ((y, 5, 1), (y, 7, 15)),
            'July': ((y, 6, 28), (y, 7, 26)), 'early': ((y, 1, 1), (y, 4, 30))}[s]


E = []


def ev(**k):
    for a, b in (('dagger', ''), ('hyp', ''), ('result', ''), ('season', ''), ('prec', 'year'), ('confidence', 'medium'), ('method', 'stated'), ('control', None), ('drawn', True)):
        k.setdefault(a, b)
    E.append(k)


for _id, _pl, _nm, _src, _sids in [
        ('PWP-00a', 'carthage', 'Carthage', 'S196; S214', 'S196; S214'),
        ('PWP-00b', 'lilybaeum', 'Lilybaeum', 'S215 (23.1.2: Hanno gathers his forces at Lilybaeum); S214 p. 47', 'S215; S214'),
        ('PWP-00c', 'panormus', 'Panormus', 'S196 (1.21.6, 1.24.3); S214 p. 66', 'S196; S214'),
        ('PWP-00d', 'agrigentum', 'Agrigentum', 'S215 (23.1.2: the citizens join Carthage, Hanno fortifies the citadel); S214 p. 47', 'S215; S214'),
        ('PWP-00e', 'lipara', 'Lipara', 'S214 p. 66 (a Carthaginian base by 264, Diod 22.13.7)', 'S214'),
        ('PWP-00f', 'heraclea', 'Heraclea Minoa', 'S196 (1.18.8); S214 p. 58', 'S196; S214'),
        ('PWP-00g', 'thermae', 'Thermae', 'S196 (1.39.13: taken from Carthage in 252); S214 p. 119', 'S196; S214'),
        ('PWP-00h', 'syracuse', 'Syracuse', 'S196 (1.11.7: Hiero, allied with Carthage)', 'S196')]:
    ev(id=_id, sec='1a', kind='control', name=f'{_nm} at the start', span=Y(264), show=(264, 1, 1), place=_pl,
       control=(_nm, 'Syracusan (Hiero)' if _nm == 'Syracuse' else 'Carthaginian', 'opening state'), method='stated', confidence='medium', src=_src, sids=_sids, callout='')

# ---------------- 1a pw1-sicily, orientation 264-260 ----------------
ev(id='PWP-01', sec='1a', kind='control', name='Messana: the Carthaginian garrison put out', span=Y(264), show=(264, 4, 1), place='messana',
   control=('Messana', 'Mamertines (Roman protection)', 'from Carthaginian garrison'), src='S196 (1.11.4-5); S214 p. 43', sids='S196; S214',
   callout='The Mamertines of Messana (modern Messina) push out the Carthaginian garrison and call on Rome; Carthage crucifies its commander.')
ev(id='PWE-01', sec='1a', kind='event', name='Carthage and Hiero besiege Messana', span=Y(264), show=(264, 6, 1), place='messana',
   src='S196 (1.11.6-8); S215 (23.1.3); S214 p. 48', sids='S196; S215; S214',
   callout='A Carthaginian fleet off Cape Pelorias and an army at Synes, with Hiero of Syracuse on the Chalcidian mount, close in on Messana.')
ev(id='PWE-02', sec='1a', kind='event', name='Appius Claudius crosses the strait by night', span=Y(264), show=(264, 8, 1), place='messana',
   dagger='an earlier attempt failed (Dio, Zonaras)', src='S196 (1.11.9); S216 (Dio, Loeb pp. 391-397); S214 pp. 45-49, 81', sids='S196; S216; S214',
   callout='The consul Appius Claudius gets his army across the strait from Rhegium by night: the first Roman army to leave Italy.')
ev(id='PWC-01', sec='1a', kind='clash', name='Claudius beats Hiero outside Messana', span=Y(264), show=(264, 8, 20), place='b_messana', result='Roman',
   dagger='result (Philinus)', hyp='PWH-19', src='S196 (1.11.10-15); S215 (23.3); S214 pp. 49-51', sids='S196; S215; S214',
   callout='Claudius attacks Hiero first; Hiero falls back to Syracuse.')
ev(id='PWC-02', sec='1a', kind='clash', name='Claudius beats the Carthaginians outside Messana', span=Y(264), show=(264, 9, 5), place='b_messana', result='Roman',
   dagger='result (Philinus)', hyp='PWH-19', src='S196 (1.12.1-4); S215 (23.3); S214 pp. 49-51', sids='S196; S215; S214',
   callout='He then turns on the Carthaginians, who scatter to the towns nearby, and Messana is relieved.')
ev(id='PWE-03', sec='1a', kind='event', name='The consuls of 263 land; the cities come over', span=Y(263), show=(263, 5, 1), place='hadranum',
   dagger='how many cities (Diodorus 67, Eutropius 50)', src='S196 (1.16.1-3); S215 (23.4); S214 p. 52', sids='S196; S215; S214',
   callout='Both consuls of 263 cross with four legions; Hadranum (modern Adrano) is stormed and most of the Sicilian cities go over to Rome.')
ev(id='PWP-02', sec='1a', kind='control', name='Syracuse: Hiero makes peace with Rome', span=Y(263), show=(263, 7, 1), place='syracuse',
   control=('Syracuse', 'Roman ally (Hiero)', 'from Syracusan, allied to Carthage'), dagger='indemnity', hyp='PWH-39',
   src='S196 (1.16.4-10); S215 (23.4.1); S214 p. 53', sids='S196; S215; S214',
   callout="Hiero returns his prisoners, pays 100 talents and becomes Rome's ally; he stays one for the rest of the war.")
ev(id='PWE-04', sec='1a', kind='event', name='Carthage gathers mercenaries at Agrigentum', span=Y(262), show=(262, 3, 15), place='agrigentum',
   src='S196 (1.17.4-5); S214 p. 55', sids='S196; S214',
   callout='Carthage hires Ligurian, Celtic and Spanish mercenaries and makes Agrigentum (modern Agrigento) its base.')
ev(id='PWE-05', sec='1a', kind='event', name='The consuls besiege Agrigentum', span=SEASON(262, 'summer'), prec='season', season='summer', show=(262, 6, 15), place='agrigentum',
   src='S196 (1.17.6-18.6); S214 p. 57; S199 p. 79', sids='S196; S214; S199',
   callout='The consuls Postumius and Mamilius shut Agrigentum in with two camps and a double ditch; their supplies come through Herbesus.')
ev(id='PWE-06', sec='1a', kind='event', name='Hanno gathers at Heraclea Minoa and takes Herbesus', span=((262, 9, 1), (262, 12, 31)), prec='year', show=(262, 11, 1), place='heraclea',
   dagger='strength', hyp='PWH-20', src='S196 (1.18.8-19.4); S215 (23.8.1); S214 p. 58; S199 p. 79', sids='S196; S215; S214; S199',
   callout='After five months of siege a relief army under Hanno, with about fifty elephants, gathers at Heraclea Minoa and cuts the Roman supply line at Herbesus.')
ev(id='PWC-03', sec='1a', kind='clash', name='Battle outside Agrigentum', span=((262, 11, 1), (261, 2, 28)), show=(261, 1, 10), place='b_agrigentum', result='Roman',
   dagger='date, losses', hyp='PWH-20', src='S196 (1.19.5-11); S215 (23.8.1); S214 pp. 58-59', sids='S196; S215; S214',
   callout='After two months camped on the hill Torus, Hanno attacks and is beaten; most of his elephants are taken.')
ev(id='PWP-03', sec='1a', kind='control', name='Agrigentum falls', span=((262, 11, 1), (261, 4, 30)), show=(261, 1, 20), place='agrigentum',
   control=('Agrigentum', 'Roman', 'from Carthaginian'), dagger='262 or 261', hyp='PWH-20', src='S196 (1.19.12-15); S215 (23.9.1); S214 p. 60; S199 p. 392', sids='S196; S215; S214; S199',
   callout='The garrison breaks out by night; the Romans sack the city and sell its people.')
ev(id='PWE-07', sec='1a', kind='event', name='Rome builds a fleet', span=((261, 1, 1), (260, 4, 30)), show=(261, 9, 1), place='roma', drawn=False,
   dagger='how fast (Pliny: sixty days)', src='S196 (1.20.7-16, 1.21.1-3); S214 pp. 62-64; S201 p. 152', sids='S196; S214; S201',
   callout='Carthaginian ships raid the coast of Italy; Rome orders 100 quinqueremes and 20 triremes, copied from a stranded Carthaginian ship, and trains crews on land.')
ev(id='PWC-04', sec='1a', kind='clash', name='Lipara: Scipio taken', span=SEASON(260, 'spring'), prec='year', show=(260, 4, 15), place='b_lipara', result='Carthaginian',
   src='S196 (1.21.4-8); S216 (Dio, Loeb pp. 401-403); S214 p. 66; S201 p. 153', sids='S196; S216; S214; S201',
   callout='The consul Cn. Cornelius Scipio takes 17 ships to Lipara on a promise of betrayal and is trapped in the harbour by Boodes with 20; he and his ships are captured.')
ev(id='PWC-05', sec='1a', kind='clash', name='The Italian headland', span=SEASON(260, 'spring'), prec='year', show=(260, 5, 1), place='b_vaticanum', result='Roman',
   dagger='place', hyp='PWH-22', src='S196 (1.21.9-11); S214 p. 67', sids='S196; S214',
   callout='Hannibal, scouting with 50 ships, runs into the new Roman fleet off a headland of Italy and loses most of them.')
ev(id='PWE-08', sec='1a', kind='event', name='Duilius takes over the fleet', span=Y(260), show=(260, 5, 15), place='messana',
   src='S196 (1.22.1, 1.23.1); S201 pp. 153-154; S214 p. 70', sids='S196; S201; S214',
   callout='The other consul, Duilius, leaves the army to his tribunes and takes over the fleet, now fitted with the boarding bridge Polybius calls the raven.')
ev(id='B1', sec='1a', kind='marker', name='Mylae (the battle is 1b)', span=Y(260), show=(260, 6, 15), place='b_mylae', result='Roman',
   src='S196 (1.23); S214 pp. 70-72; S201 p. 154', sids='S196; S214; S201',
   callout="Off Mylae (modern Milazzo) Duilius meets Hannibal's fleet: Rome's first victory at sea.")

# ---------------- 1c pw1-fleets, campaign 260-256 ----------------
ev(id='PWE-09', sec='1c', kind='event', name='Segesta relieved', span=Y(260), show=(260, 7, 15), place='segesta',
   dagger="a tribune's force ambushed near Segesta (Zonaras)", src='S196 (1.24.1-2); S214 p. 72', sids='S196; S214',
   callout='After Mylae the Romans raise the siege of Segesta.')
ev(id='PWP-04', sec='1c', kind='control', name='Macella stormed', span=Y(260), show=(260, 8, 1), place='macella',
   control=('Macella', 'Roman', 'from Carthaginian'), dagger='site', hyp='PWH-38', confidence='low', src='S196 (1.24.2); S214 p. 72; S186 (465948)', sids='S196; S214; S186',
   callout='On the way back they take Macella by assault.')
ev(id='PWP-05', sec='1c', kind='control', name='Drepana fortified; Eryx emptied', span=((260, 1, 1), (259, 12, 31)), show=(259, 10, 1), place='drepana',
   control=('Drepana', 'Carthaginian (fortified)', 'new base'), dagger='260 or 259', src='S215 (23.9.4); S214 p. 75', sids='S215; S214',
   callout='Hamilcar fortifies Drepana (modern Trapani) and moves the people of Eryx there.')
ev(id='PWC-06', sec='1c', kind='clash', name='Between Paropus and Thermae', span=((260, 7, 1), (259, 12, 31)), show=(259, 4, 15), place='b_thermae', result='Carthaginian',
   dagger='year, losses', hyp='PWH-23', confidence='low', src='S196 (1.24.3-4); S215 (23.9.4); S201 p. 154; S214 pp. 72-73', sids='S196; S215; S201; S214',
   callout="Hamilcar catches Rome's Sicilian allies moving camp near Thermae (modern Termini Imerese) and kills about 4,000.")
ev(id='PWC-07', sec='1c', kind='clash', name='Aleria taken', span=Y(259), show=(259, 5, 15), place='b_aleria', result='Roman', control=('Aleria', 'Roman', 'from Carthaginian'),
   src="S216 (Zonaras 8.11); S214 p. 74 (Scipio's epitaph, CIL I2.8-9); S201 p. 154", sids='S216; S214; S201',
   callout='The consul L. Cornelius Scipio sails to Corsica and takes Aleria.')
ev(id='PWE-10', sec='1c', kind='event', name='Scipio at Olbia', span=Y(259), show=(259, 6, 15), place='olbia',
   dagger='taken or not', hyp='PWH-24', src='S201 p. 154; S216 (Zonaras 8.11); S214 p. 74', sids='S201; S216; S214',
   callout='He goes on to Sardinia, scatters some Carthaginian ships and reaches Olbia; the sources differ on whether he took it.')
ev(id='PWP-06', sec='1c', kind='control', name='Camarina and Enna betrayed to Hamilcar', span=Y(259), show=(259, 8, 1), place='camarina',
   control=('Camarina; Enna', 'Carthaginian', 'from Roman side'), src='S215 (23.9.4); S201 p. 154; S214 p. 75', sids='S215; S201; S214',
   callout='Hamilcar takes Camarina and Enna through traitors.')
ev(id='PWE-11', sec='1c', kind='event', name='The Romans offer battle at Panormus', span=SEASON(258, 'spring'), prec='year', show=(258, 4, 1), place='panormus',
   src='S196 (1.24.9-10); S214 p. 75', sids='S196; S214',
   callout='The consul Atilius Caiatinus marches on Panormus (modern Palermo), where the Carthaginians are wintering; they will not come out.')
ev(id='PWP-07', sec='1c', kind='control', name='Hippana stormed', span=Y(258), show=(258, 5, 1), place='hippana',
   control=('Hippana', 'Roman', 'from Carthaginian'), src='S196 (1.24.10); S215 (23.9.5); S214 pp. 75-76', sids='S196; S215; S214', callout='He storms Hippana.')
ev(id='PWC-08', sec='1c', kind='clash', name='Sulci', span=((259, 1, 1), (258, 12, 31)), show=(258, 5, 15), place='b_sulci', result='Roman',
   dagger='harbour named only by Zonaras; 259 or 258', hyp='PWH-25',
   src='S196 (1.24.5-7); S216 (Zonaras 8.12; Dio, Loeb p. 419); S201 p. 154; S214 pp. 76-77; S199 p. 392', sids='S196; S216; S201; S214; S199',
   callout="In Sardinia the consul Sulpicius beats Hannibal's fleet; the survivors are caught in the harbour at Sulci and Hannibal is put to death by his own officers.")
ev(id='PWP-08', sec='1c', kind='control', name='Mytistratus taken and razed', span=Y(258), show=(258, 6, 15), place='mytistratus',
   control=('Mytistratus', 'Roman (razed)', 'from Carthaginian'), src='S196 (1.24.11); S215 (23.9.4); S216 (Zonaras 8.11); S214 p. 75', sids='S196; S215; S216; S214',
   callout='Mytistratus falls at the third attempt and is razed.')
ev(id='PWP-09', sec='1c', kind='control', name='Camarina and Enna retaken', span=Y(258), show=(258, 8, 1), place='camarina',
   control=('Camarina; Enna', 'Roman', 'from Carthaginian'), src='S196 (1.24.12); S201 p. 154; S214 pp. 75-76', sids='S196; S201; S214',
   callout='Camarina and Enna are won back.')
ev(id='PWE-12', sec='1c', kind='event', name='An attack on Lipara fails', span=Y(258), show=(258, 9, 1), place='lipara', dagger='result',
   src='S196 (1.24.13); S216 (Zonaras 8.12); S214 p. 76', sids='S196; S216; S214', drawn=False, callout='A Roman attack on Lipara is beaten off.')
ev(id='PWC-09', sec='1c', kind='clash', name='Tyndaris', span=SEASON(257, 'summer'), prec='year', show=(257, 6, 15), place='b_tyndaris', result='Roman',
   dagger='numbers', hyp='PWH-26', src='S196 (1.25.1-4); S216 (Zonaras 8.12); S201 p. 155; S214 pp. 78-79; S199 p. 109', sids='S196; S216; S201; S214; S199',
   callout='Off Tyndaris (modern Tindari) the consul C. Atilius Regulus loses nine of his ten leading ships, then the rest of his fleet takes 10 Carthaginian ships and sinks 8.')
ev(id='PWE-13', sec='1c', kind='event', name='Malta raided', span=Y(257), show=(257, 8, 1), place='melita', drawn=False,
   dagger='before or after Tyndaris', src='S214 pp. 78-79 (Naevius; Orosius 4.8.5); S201 p. 155', sids='S214; S201', callout='Regulus raids Malta.')
ev(id='PWE-14', sec='1c', kind='event', name='The Roman fleet gathers at Ecnomus', span=SEASON(256, 'summer'), prec='season', season='summer', show=(256, 6, 20), place='ecnomus',
   dagger='ship numbers', hyp='PWH-27', src='S196 (1.25.7-26.9); S214 pp. 84-85; S201 p. 155', sids='S196; S214; S201',
   callout='The consuls Manlius Vulso and Regulus bring 330 decked ships from Messana round Cape Pachynus to Ecnomus, where the army waits, and embark its best men in four squadrons.')
ev(id='PWE-15', sec='1c', kind='event', name='The Carthaginian fleet at Heraclea Minoa', span=SEASON(256, 'summer'), prec='season', season='summer', show=(256, 6, 25), place='heraclea',
   src='S196 (1.25.9); S201 p. 155; S214 p. 90', sids='S196; S201; S214',
   callout="Carthage sends 350 decked ships under Hanno and Hamilcar to Lilybaeum and on to Heraclea Minoa, across the Romans' road to Africa.")
ev(id='B2', sec='1c', kind='marker', name='Ecnomus (the battle is 1d)', span=SEASON(256, 'summer'), prec='season', season='summer', show=(256, 7, 1), place='b_ecnomus', result='Roman',
   dagger='site', hyp='PWH-13', confidence='low', src='S196 (1.26-28); S216 (Zonaras 8.12); S201 p. 156; S214 pp. 86-96 (p. 87: probably the greatest sea battle ever fought)', sids='S196; S216; S201; S214',
   callout='The two fleets meet off the south coast, near Heraclea as Zonaras has it: perhaps the largest sea battle ever fought.')

# ---------------- 1e pw1-africa, campaign 256-250 ----------------
ev(id='PWE-16', sec='1e', kind='event', name='The Romans refit; Hanno talks peace', span=SEASON(256, 'summer'), prec='season', season='summer', show=(256, 7, 10), place='agrigentum',
   dagger='where they refit', confidence='low', method='inferred', drawn=False, src='S196 (1.29.1); S216 (Zonaras 8.12; Dio fr. 43.21); S214 p. 97; S201 p. 156', sids='S196; S216; S214; S201',
   callout='The Romans repair their ships and the prizes; Hanno comes to talk peace, only to gain time.')
ev(id='PWE-17', sec='1e', kind='event', name='The fleet crosses to the Hermaeum', span=SEASON(256, 'summer'), prec='season', season='summer', show=(256, 7, 25), place='hermaeum',
   src='S196 (1.29.2-3); S201 p. 157; S214 p. 98', sids='S196; S201; S214', callout='The fleet crosses to the Hermaeum (Cape Bon), gathers, and sails on to Aspis.')
ev(id='PWP-10', sec='1e', kind='control', name='Aspis taken', span=Y(256), show=(256, 8, 10), place='aspis', control=('Aspis', 'Roman', 'from Carthaginian'),
   src='S196 (1.29.3-5); S214 p. 98; S199 p. 84', sids='S196; S214; S199',
   callout='The Romans beach their ships behind a ditch and palisade and take Aspis (modern Kelibia).')
ev(id='PWE-18', sec='1e', kind='event', name='Regulus stays; Manlius takes the fleet home', span=Y(256), show=(256, 9, 1), place='aspis',
   src='S196 (1.29.6-10); S201 p. 157', sids='S196; S201',
   callout='Over 20,000 slaves are taken; Manlius takes the fleet home and Regulus stays with 40 ships, 15,000 foot and 500 horse.')
ev(id='PWE-19', sec='1e', kind='event', name='Hamilcar recalled from Heraclea', span=Y(256), show=(256, 9, 15), place='carthage',
   src='S196 (1.30.1-2); S201 p. 157; S199 p. 85', sids='S196; S201; S199',
   callout='Carthage elects Hasdrubal son of Hanno and Bostar, and calls Hamilcar back from Heraclea with 5,000 foot and 500 horse.')
ev(id='PWC-10', sec='1e', kind='clash', name='Adys', span=Y(256), show=(256, 10, 1), place='b_adys', result='Roman', dagger='site', hyp='PWH-11', confidence='low',
   src='S196 (1.30.5-14); S201 p. 157; S214 pp. 100-101', sids='S196; S201; S214',
   callout='At Adys the Carthaginians camp on a hill where their elephants and cavalry are useless; Regulus attacks at dawn from two sides and takes the camp.')
ev(id='PWP-11', sec='1e', kind='control', name='Tunis taken', span=Y(256), show=(256, 10, 20), place='tunes', control=('Tunes', 'Roman', 'from Carthaginian'),
   src='S196 (1.30.15); S214 p. 101; S199 p. 87', sids='S196; S214; S199', callout='Regulus takes Tunis, 120 stades (about 22 km) from Carthage.')
ev(id='PWE-20', sec='1e', kind='event', name='Numidian raids; peace talks fail', span=((256, 10, 1), (255, 2, 28)), show=(256, 12, 1), place='carthage', drawn=False,
   src='S196 (1.31.2-8); S215 (23.12); S216 (Dio fr. 43.22)', sids='S196; S215; S216',
   callout="Numidians raid Carthage's land; Regulus offers terms so harsh that Carthage refuses them.")
ev(id='PWE-21', sec='1e', kind='event', name='Xanthippus trains the army', span=((256, 12, 1), (255, 4, 30)), show=(255, 3, 1), place='carthage',
   src='S196 (1.32-33); S215 (23.14); S214 p. 103', sids='S196; S215; S214',
   callout='A Spartan mercenary, Xanthippus, drills the Carthaginian army: 12,000 foot, 4,000 horse and nearly 100 elephants.')
ev(id='PWC-11', sec='1e', kind='clash', name='The battle on the plain near Tunis', span=SEASON(255, 'spring'), prec='season', season='spring', show=(255, 5, 5), place='b_tunes', result='Carthaginian',
   dagger='site, day', hyp='PWH-28', confidence='low', src='S196 (1.33-34); S201 p. 157; S214 pp. 103-106; S199 p. 393', sids='S196; S201; S214; S199',
   callout="On open ground the elephants and cavalry destroy Regulus's army; he is taken with about 500, and about 2,000 escape to Aspis.")
ev(id='PWP-12', sec='1e', kind='control', name='Tunis back to Carthage', span=SEASON(255, 'spring'), prec='season', season='spring', show=(255, 5, 10), place='tunes',
   control=('Tunes', 'Carthaginian', 'from Roman'), method='inferred', confidence='low', src='S214 p. 104 (Regulus may have withdrawn to Aspis for the winter)', sids='S214', callout='')
ev(id='PWE-22', sec='1e', kind='event', name='Aspis besieged', span=Y(255), show=(255, 5, 20), place='aspis', src='S196 (1.36.6); S214 p. 106', sids='S196; S214',
   callout='The Carthaginians besiege Aspis, but the survivors hold it.')
ev(id='PWE-23', sec='1e', kind='event', name='The relief fleet; Cossyra garrisoned', span=SEASON(255, 'early summer'), prec='season', season='summer', show=(255, 6, 1), place='cossyra',
   dagger='350 or fewer', hyp='PWH-29', src='S196 (1.36.10); S216 (Zonaras 8.14); S214 pp. 109, 112', sids='S196; S216; S214',
   callout='The consuls Aemilius Paullus and Fulvius Nobilior sail with 350 ships; driven to Cossyra (modern Pantelleria), they ravage it and leave a garrison.')
ev(id='PWC-12', sec='1e', kind='clash', name='Off the Hermaeum', span=SEASON(255, 'early summer'), prec='season', season='summer', show=(255, 6, 15), place='b_hermaeum', result='Roman',
   dagger='114 or 24 taken', hyp='PWH-29', src='S196 (1.36.8-11); S215 (23.18.1); S216 (Zonaras 8.14); S214 pp. 107-109; S199 p. 115', sids='S196; S215; S216; S214; S199',
   callout='Off the Hermaeum they rout about 200 Carthaginian ships and take 114 with their crews.')
ev(id='PWP-13', sec='1e', kind='control', name='Aspis evacuated', span=SEASON(255, 'early summer'), prec='season', season='summer', show=(255, 6, 20), place='aspis',
   control=('Aspis', 'Carthaginian', 'from Roman'), method='inferred', confidence='low', src='S196 (1.36.12); S214 p. 108', sids='S196; S214',
   callout='They take the survivors off at Aspis and leave Africa.')
ev(id='PWE-24', sec='1e', kind='storm', name='Storm off Camarina', span=SEASON(255, 'July'), prec='season', season='summer', show=(255, 7, 10), place='storm_camarina',
   dagger='numbers', hyp='PWH-30', confidence='low', method='inferred', src='S196 (1.37.1-5); S215 (23.18.1); S201 p. 158; S214 p. 111', sids='S196; S215; S201; S214',
   callout="Against their pilots' advice the consuls take the south coast in the season of storms; off Camarina only 80 of 364 ships survive.")
ev(id='PWP-14', sec='1e', kind='control', name='Agrigentum burned by Carthalo', span=((255, 7, 1), (254, 6, 30)), show=(255, 10, 1), place='agrigentum',
   control=('Agrigentum', 'Carthaginian (burned)', 'from Roman'), dagger='year', src='S215 (23.18.2); S214 p. 113; S201 p. 158', sids='S215; S214; S201',
   callout='Carthalo takes Agrigentum and burns it.')
ev(id='PWE-25', sec='1e', kind='event', name='A new fleet sails for the north coast', span=SEASON(254, 'spring'), prec='year', show=(254, 4, 1), place='messana',
   dagger='300 or 250 ships', src='S196 (1.38.5-7); S215 (23.18.3); S201 p. 158; S214 p. 114', sids='S196; S215; S201; S214',
   callout='Rome builds 220 ships in three months; the consuls Scipio (freed since Lipara) and Atilius Caiatinus sail with 300 along the north coast.')
ev(id='PWP-14b', sec='1e', kind='control', name='Agrigentum no longer held by Carthage', span=Y(254), show=(254, 8, 15), place='agrigentum',
   control=('Agrigentum', 'Roman side (not held by Carthage)', 'from Carthaginian'), method='inferred', confidence='low',
   src='S214 p. 116 (after 254 only Thermae, Drepana, Lilybaeum, Selinus and Heraclea Minoa were left to Carthage)', sids='S214', callout='')
ev(id='PWP-15', sec='1e', kind='control', name='Kephaloidion betrayed', span=Y(254), show=(254, 5, 1), place='cephaloedium',
   control=('Cephaloedium', 'Roman', 'from Carthaginian'), src='S215 (23.18.3); S201 p. 158; S214 p. 115', sids='S215; S201; S214',
   callout='Kephaloidion (modern Cefalu) is betrayed to them.')
ev(id='PWC-13', sec='1e', kind='clash', name='Drepana relieved by Carthalo', span=Y(254), show=(254, 5, 20), place='b_drepana254', result='Carthaginian', dagger='', confidence='low',
   src='S215 (23.18.3); S201 p. 159; S214 pp. 113, 115', sids='S215; S201; S214', callout='An attack on Drepana fails when Carthalo comes to its help.')
ev(id='PWP-16', sec='1e', kind='control', name='Panormus taken', span=Y(254), show=(254, 7, 1), place='panormus', control=('Panormus', 'Roman', 'from Carthaginian'),
   src='S196 (1.38.7-10); S215 (23.18.4-5); S214 pp. 115-116; S199 p. 393', sids='S196; S215; S214; S199',
   callout='At Panormus the sea tower falls, the new town is stormed and the old town surrenders.')
ev(id='PWP-17', sec='1e', kind='control', name='Tyndaris and Solus come over', span=Y(254), show=(254, 8, 1), place='solus', control=('Tyndaris; Solus', 'Roman', 'from Carthaginian'),
   src='S215 (23.18.5); S201 p. 158; S214 p. 116', sids='S215; S201; S214', callout='Tyndaris, Solus and other towns throw out their garrisons.')
ev(id='PWE-26', sec='1e', kind='event', name='The raid on Africa; aground at Meninx', span=SEASON(253, 'summer'), prec='year', show=(253, 6, 1), place='b_meninx',
   src='S196 (1.39.1-5); S201 p. 159; S214 pp. 117-118', sids='S196; S201; S214',
   callout='The consuls Servilius and Sempronius raid the African coast, run aground on the shoals by Meninx (modern Djerba), and only just float off.')
ev(id='PWE-27', sec='1e', kind='storm', name='Storm off Cape Palinurus', span=Y(253), show=(253, 8, 1), place='storm_palinurus', dagger='place', hyp='PWH-31', confidence='low', method='inferred',
   src='S196 (1.39.6); S214 p. 118 (Orosius 4.9.11); S201 p. 159; S199 p. 393', sids='S196; S214; S201; S199',
   callout='Taking the open sea from Panormus for Rome, they lose more than 150 ships in a storm, off Cape Palinurus as Orosius has it.')
ev(id='PWP-18', sec='1e', kind='control', name='Thermae and Lipara taken', span=Y(252), show=(252, 7, 1), place='thermae', control=('Thermae; Lipara', 'Roman', 'from Carthaginian'),
   src='S196 (1.39.7-13); S215 (23.19-20); S214 p. 119; S199 p. 393; S201 p. 162', sids='S196; S215; S214; S199; S201',
   callout='Afraid of the elephants, the Romans keep to the hills, but take Thermae and Lipara by siege.')
ev(id='PWE-28', sec='1e', kind='event', name='An attack on Hercte fails', span=Y(252), show=(252, 8, 1), place='hercte', drawn=False, src='S215 (23.20); S214 p. 119', sids='S215; S214', callout='')
ev(id='PWE-29', sec='1e', kind='event', name='Hasdrubal marches on Panormus', span=((251, 6, 1), (250, 6, 30)), show=(250, 5, 25), place='panormus', dagger='year', hyp='PWH-32',
   src='S196 (1.40.1-4); S214 p. 120', sids='S196; S214',
   callout='Hasdrubal marches from Lilybaeum when one consul has gone home with half the army, leaving Metellus at Panormus.')
ev(id='PWC-14', sec='1e', kind='clash', name='Panormus', span=((251, 6, 1), (250, 7, 31)), show=(250, 6, 15), place='b_panormus', result='Roman', dagger='year; elephants', hyp='PWH-32',
   src='S196 (1.40.5-15); S215 (23.21); S214 pp. 119-122; S199 p. 393', sids='S196; S215; S214; S199',
   callout='Metellus lets the elephants charge into the missiles from the ditch and wall, then sallies; every elephant is taken.')
ev(id='PWP-19', sec='1e', kind='control', name='Selinus razed', span=Y(250), show=(250, 7, 1), place='selinus', control=('Selinus', 'abandoned (razed)', 'from Carthaginian'),
   src='S215 (24.1.1); S201 p. 160; S214 p. 125', sids='S215; S201; S214',
   callout='Carthage razes Selinus and moves its people into Lilybaeum: only Lilybaeum and Drepana are left to it in Sicily.')

# ---------------- 1f pw1-lilybaeum, campaign 250-241 ----------------
ev(id='PWE-30', sec='1f', kind='event', name='The siege of Lilybaeum opens', span=SEASON(250, 'summer'), prec='year', show=(250, 7, 15), place='lilybaeum', dagger='numbers',
   src='S196 (1.41.3-42.13); S215 (24.1.1); S201 p. 160; S214 pp. 123-126', sids='S196; S215; S201; S214',
   callout='The consuls Regulus and Manlius bring 200 ships and four legions against Lilybaeum (modern Marsala), held by Himilco with about 10,000 mercenaries.')
ev(id='PWC-17', sec='1f', kind='clash', name='The siege of Lilybaeum', span=((250, 7, 1), (241, 6, 30)), show=(250, 7, 16), place='b_lilybaeum', result='Carthaginian',
   dagger='a siege: the city holds until the peace', src='S196 (1.41-48, 1.66); S215 (24.1.1-3); S201 p. 160; S214 pp. 123-131', sids='S196; S215; S201; S214', callout='')
ev(id='PWE-31', sec='1f', kind='event', name='Hannibal runs into Lilybaeum', span=Y(250), show=(250, 8, 15), place='aegusa', src='S196 (1.44); S201 p. 160; S214 p. 128', sids='S196; S201; S214',
   callout='Hannibal waits at the Aegusae islands for a following wind, then sails 50 ships with 10,000 men straight into the harbour past the Romans.')
ev(id='PWE-32', sec='1f', kind='event', name='The Rhodian runs the blockade', span=Y(250), show=(250, 9, 1), place='lilybaeum', drawn=False, src='S196 (1.46-47, 1.59.8); S214 p. 129', sids='S196; S214',
   callout="A blockade-runner called the Rhodian goes in and out at will until he is caught; his ship becomes the model for Rome's last fleet.")
ev(id='PWE-33', sec='1f', kind='event', name='The siege works burned', span=Y(250), show=(250, 10, 1), place='lilybaeum', src='S196 (1.48); S215 (24.1.3); S214 p. 129', sids='S196; S215; S214',
   callout='In a gale the garrison sets fire to the Roman siege works.')
ev(id='PWC-15', sec='1f', kind='clash', name='Drepana', span=Y(249), show=(249, 5, 1), place='b_drepana', result='Carthaginian', dagger='losses', hyp='PWH-33',
   src='S196 (1.49-51); S215 (24.1.5); S201 p. 161; S214 pp. 132-136; S199 map p. 119', sids='S196; S215; S201; S214; S199',
   callout='The consul P. Claudius Pulcher attacks Drepana at dawn; Adherbal gets out of the harbour, pins the Romans against the shore and takes 93 ships.')
ev(id='PWE-34', sec='1f', kind='event', name='Carthalo strikes at Lilybaeum', span=Y(249), show=(249, 6, 1), place='lilybaeum', src='S196 (1.53.1-7); S215 (24.1.7); S214 p. 138', sids='S196; S215; S214',
   callout='Carthalo, with 100 ships, burns and tows off Roman ships at Lilybaeum, then goes to meet a Roman convoy.')
ev(id='PWC-16', sec='1f', kind='clash', name='Off Phintias', span=Y(249), show=(249, 7, 1), place='b_phintias', result='Carthaginian', dagger='losses; town not named by Polybius', hyp='PWH-34',
   confidence='low', src='S196 (1.53.8-13); S215 (24.1.7); S201 p. 161; S214 pp. 138-140', sids='S196; S215; S201; S214',
   callout='The convoy for Lilybaeum shelters under a small town, Phintias in Diodorus, and fights off Carthalo with catapults from the walls.')
ev(id='PWE-35', sec='1f', kind='storm', name='Storm off Camarina', span=Y(249), show=(249, 7, 10), place='storm_camarina', dagger='numbers', hyp='PWH-34', confidence='low', method='inferred',
   src='S196 (1.54); S215 (24.1.9); S201 pp. 161-162; S214 p. 139', sids='S196; S215; S201; S214',
   callout="Carthalo's pilots see bad weather coming; he rounds Pachynus, and the storm destroys both Roman squadrons on the open coast near Camarina.")
ev(id='PWP-20', sec='1f', kind='control', name='Eryx seized by Junius', span=Y(249), show=(249, 9, 1), place='eryx', control=('Eryx', 'Roman', 'from Carthaginian'),
   src='S196 (1.55.7-10); S215 (24.1.10); S201 p. 162; S214 p. 140', sids='S196; S215; S201; S214',
   callout='The consul Junius, who has lost his fleet, seizes Eryx (modern Erice), its town and the temple of Aphrodite on the summit.')
ev(id='PWP-21', sec='1f', kind='control', name='Pelias taken', span=Y(247), show=(247, 5, 1), place='drepana', control=('Pelias', 'Roman', 'from Carthaginian'), dagger='which island', confidence='low',
   src='S216 (Zonaras 8.16); S214 p. 146; S201 p. 162', sids='S216; S214; S201',
   callout='The consul Fabius Buteo takes the island of Pelias by night and joins it to the shore for the siege of Drepana.')
ev(id='PWE-36', sec='1f', kind='event', name='Hamilcar Barca raids Bruttium', span=Y(247), show=(247, 6, 1), place='locri', src='S196 (1.56.1-3); S214 pp. 145-146; S201 p. 162', sids='S196; S214; S201',
   callout='Hamilcar Barca takes command in the eighteenth year of the war and raids Locri and Bruttium.')
ev(id='PWP-22', sec='1f', kind='control', name='Hamilcar seizes Hercte', span=Y(247), show=(247, 7, 1), place='hercte', control=('Hercte', 'Carthaginian', 'new'), dagger='site', hyp='PWH-35', confidence='low',
   src='S196 (1.56.3-11); S214 p. 147; S201 p. 162', sids='S196; S214; S201',
   callout='He lands on the coast near Panormus and seizes Hercte, a sheer-sided mountain with a harbour; he holds it for nearly three years.')
ev(id='PWE-37', sec='1f', kind='event', name='Raids to Cumae; the Romans dig in by Hercte', span=((247, 1, 1), (244, 12, 31)), show=(246, 6, 1), place='cumae', drawn=False,
   src='S196 (1.56.9-58.9); S214 p. 148', sids='S196; S214',
   callout='His ships raid the coast of Italy as far as Cumae; the Romans camp less than a kilometre from his lines.')
ev(id='PWP-23', sec='1f', kind='control', name='Hamilcar takes the town of Eryx', span=Y(244), show=(244, 6, 1), place='eryx', control=('Eryx (town)', 'Carthaginian', 'from Roman'),
   src='S196 (1.58.2-6); S215 (24.8); S214 pp. 148-149; S199 p. 393', sids='S196; S215; S214; S199',
   callout='Hamilcar moves by night to Eryx and takes the town between the Roman posts on the summit and at the foot; both sides are besieged for two more years.')
ev(id='PWP-23b', sec='1f', kind='control', name='Hercte left', span=Y(244), show=(244, 6, 2), place='hercte', control=('Hercte', 'abandoned', 'from Carthaginian'), method='inferred', confidence='low',
   src='S196 (1.58.2); S214 p. 148', sids='S196; S214', callout='')
ev(id='PWE-38', sec='1f', kind='event', name='The last fleet', span=((243, 6, 1), (242, 5, 31)), show=(242, 3, 1), place='roma', drawn=False, src='S196 (1.59.6-8); S214 p. 150; S201 p. 163', sids='S196; S214; S201',
   callout="With the treasury empty, citizens pay for 200 quinqueremes on the model of the Rhodian's ship, to be repaid if the war is won.")
ev(id='PWE-39', sec='1f', kind='event', name='Lutatius seizes the harbours', span=SEASON(242, 'early summer'), prec='season', season='summer', show=(242, 6, 1), place='drepana',
   src='S196 (1.59.8-9); S216 (Zonaras 8.17); S214 p. 152; S201 p. 163', sids='S196; S216; S214; S201',
   callout='The consul Lutatius Catulus seizes the harbour of Drepana and the roads of Lilybaeum, empty of Carthaginian ships, and besieges Drepana.')
ev(id='PWE-40', sec='1f', kind='event', name='Hanno at the Holy Isle', span=((241, 1, 1), (241, 3, 10)), show=(241, 3, 8), place='hiera', dagger='size of fleet', hyp='PWH-36',
   src='S196 (1.60.1-3); S215 (24.11.1); S201 p. 163; S214 p. 155', sids='S196; S215; S201; S214',
   callout='A Carthaginian fleet under Hanno, laden with supplies for Eryx, puts in at the Holy Isle (modern Marettimo).')
ev(id='PWE-41', sec='1f', kind='event', name='Lutatius crosses to Aegusa', span=((241, 1, 1), (241, 3, 10)), show=(241, 3, 9), place='aegusa',
   src='S196 (1.60.4-5); S214 p. 155; S201 p. 163', sids='S196; S214; S201',
   callout='Lutatius takes picked soldiers on board and crosses to Aegusa (modern Favignana) to bar the way.')
ev(id='B3', sec='1f', kind='marker', name='The Aegates (the battle is 1g)', span=((241, 3, 10), (241, 3, 10)), prec='day', show=(241, 3, 10), place='b_aegates', result='Roman',
   dagger='numbers', hyp='PWH-16; PWH-36', src='S196 (1.60.6-61.8); S215 (24.11); S214 pp. 152 (Eutropius 2.27.2: 10 March), 155-157; S201 p. 163', sids='S196; S215; S214; S201',
   callout='At dawn on 10 March 241 BCE (Roman calendar), with the wind against him, Lutatius attacks.')

# After the Aegates (1g's closing summary)
ev(id='PWE-42', sec='1g', kind='event', name='The peace', span=Y(241), show=(241, 5, 1), place='eryx', drawn=False, dagger='indemnity', hyp='PWH-37',
   src='S196 (1.62.3-63.3); S203 (Sicily 2); S214 pp. 157-158', sids='S196; S203; S214', callout='')
ev(id='PWP-24', sec='1g', kind='control', name='Lilybaeum, Drepana and Eryx to Rome', span=Y(241), show=(241, 6, 1), place='lilybaeum',
   control=('Lilybaeum; Drepana; Eryx', 'Roman', 'from Carthaginian'), src='S196 (1.66.1-2); S203 (Sicily 2); S214 pp. 158-159', sids='S196; S203; S214', callout='')
ev(id='PWE-43', sec='1g', kind='event', name='Lutatius and Falto triumph', span=((241, 10, 4), (241, 10, 6)), prec='day', show=(241, 10, 4), place='roma', drawn=False,
   src='S214 p. 159 (the triumph records)', sids='S214', callout='')

# ==================== ch1_tracks ====================
# Each step: (show date BCE (y,m,d), place key, tie id or '', route into this step, note). route: 'land' straight; 'sea' straight;
# 'sea:A>B' through the computed waypoints named; 'lane:ID' along a Session 2 lane.
W = {
    'w_lipari_s': (38.36, 15.05, 'south of the Aeolian islands'), 'w_tyrrh': (40.20, 12.20, 'open Tyrrhenian Sea'),
    'w_bellavista': (39.93, 9.85, 'off Capo Bellavista, east Sardinia'), 'w_carbonara': (39.05, 9.60, 'off Capo Carbonara'),
    'w_spartivento': (38.80, 8.85, 'off Capo Spartivento'), 'w_palmas': (38.95, 8.55, 'the Gulf of Palmas'), 'w_cefalu_n': (38.15, 14.0, 'off Cefalu'),
    'w_sanvito': (38.27, 12.72, 'off Capo San Vito'), 'w_trapani_w': (38.02, 12.42, 'between Trapani and the Aegates'), 'w_farina': (37.30, 10.35, 'off Cape Farina'),
    'w_bon_n': (37.17, 11.00, 'north of Cape Bon'), 'w_bon_e': (36.95, 11.20, 'east of Cape Bon'), 'w_hadrumetum': (35.85, 10.75, 'off Hadrumetum'),
    'w_kerkennah': (34.70, 11.40, 'off the Kerkennah islands'), 'w_meninx_n': (33.95, 10.95, 'north of Meninx'), 'w_selinus_s': (37.50, 12.75, 'off Selinus'),
    'w_pachynus_s': (36.62, 15.12, 'off Cape Pachynus'), 'w_ionian': (37.60, 16.00, 'the Ionian Sea'), 'w_strait_n': (38.30, 15.60, 'the northern mouth of the strait'),
    'w_strait': (38.17, 15.60, 'the strait of Messina'), 'w_ustica': (38.40, 13.60, 'north of Panormus'), 'w_vaticano_w': (38.62, 15.72, 'off Capo Vaticano'),
    'w_palinurus': (40.00, 15.20, 'off Capo Palinuro'), 'w_drepana_n': (38.08, 12.48, 'north of Drepana'), 'w_eryx_coast': (38.05, 12.53, 'the shore below Eryx'),
    'w_bonifacio': (41.30, 9.30, 'the strait of Bonifacio'),
}

T = []


def tr(**k): T.append(k)


tr(id='M1a-CL', sec='1a', side='ROM', force="Claudius's army", cmdr='Ap. Claudius', branch='infantry', size='a consular army (no figure in the sources read)',
   steps=[((264, 7, 20), 'rhegium', '', None, 'Rhegium'), ((264, 8, 1), 'messana', '', 'sea', 'Across the strait by night (PWE-02)'),
          ((264, 8, 20), 'b_messana', 'PWC-01', 'land', 'Against Hiero'), ((264, 9, 5), 'b_messana', 'PWC-02', 'land', 'Against the Carthaginians; the symbol leaves')])
tr(id='M1a-HI', sec='1a', side='SYR', force="Hiero's army", cmdr='Hiero II', branch='infantry', size='no figure in the sources read',
   steps=[((264, 5, 1), 'syracuse', '', None, 'Syracuse'), ((264, 6, 1), 'messana', '', 'land', 'The Chalcidian mount, before Messana (PWE-01); not placed closer'),
          ((264, 8, 20), 'b_messana', 'PWC-01', 'land', 'Beaten; withdraws to Syracuse (callout)')])
tr(id='M1a-CM', sec='1a', side='CAR', force='The Carthaginian army at Messana', cmdr='Hanno', branch='infantry', size='no figure in the sources read',
   steps=[((264, 6, 1), 'messana', '', None, 'At Synes, near Messana (not located); the fleet off Cape Pelorias (PWE-01)'),
          ((264, 9, 5), 'b_messana', 'PWC-02', 'land', 'Beaten; scatters to the towns')])
tr(id='M1a-V263', sec='1a', side='ROM', force='The consular armies of 263', cmdr='Valerius and Otacilius', branch='infantry', size='four legions (P 1.16.2)',
   steps=[((263, 4, 15), 'messana', '', None, 'Messana'), ((263, 5, 1), 'hadranum', '', 'land', 'Hadranum stormed (PWE-03)'),
          ((263, 5, 20), 'centuripa', '', 'land', 'Centuripa besieged (Diod 23.4)'), ((263, 7, 1), 'syracuse', 'PWP-02', 'land', 'Before Syracuse; Hiero makes peace')])
tr(id='M1a-P262', sec='1a', side='ROM', force='The consular armies of 262', cmdr='Postumius and Mamilius', branch='infantry', size='four legions (P 1.17.6, both consuls)',
   steps=[((262, 5, 15), 'messana', '', None, 'Messana (inferred start: where Roman armies landed)'), ((262, 6, 15), 'agrigentum', '', 'land', 'The siege lines (PWE-05)'),
          ((261, 1, 10), 'b_agrigentum', 'PWC-03', 'land', 'Beat Hanno'), ((261, 1, 20), 'agrigentum', 'PWP-03', 'land', 'Agrigentum falls')])
tr(id='M1a-HA', sec='1a', side='CAR', force="Hanno's relief army", cmdr='Hanno', branch='infantry', size='about 50 elephants (P 1.19.2)',
   steps=[((262, 9, 15), 'lilybaeum', '', None, 'Lilybaeum (Diod 23.8.1; Lazenby p. 58)'), ((262, 11, 1), 'heraclea', '', 'land', 'Gathers at Heraclea Minoa (PWE-06)'),
          ((261, 1, 10), 'b_agrigentum', 'PWC-03', 'land', 'Beaten outside Agrigentum')])
tr(id='M1a-SC', sec='1a', side='ROM', force="Scipio's squadron", cmdr='Cn. Cornelius Scipio', branch='fleet', size='17 ships (P 1.21.4)',
   steps=[((260, 4, 1), 'messana', '', None, 'Messana'), ((260, 4, 15), 'b_lipara', 'PWC-04', 'sea:w_strait_n>w_lipari_s', 'Taken in the harbour')])
tr(id='M1a-BO', sec='1a', side='CAR', force="Boodes's squadron", cmdr='Boodes', branch='fleet', size='20 ships (P 1.21.6)',
   steps=[((260, 4, 5), 'panormus', '', None, 'Panormus (P 1.21.6: sent by Hannibal from Panormus)'), ((260, 4, 15), 'b_lipara', 'PWC-04', 'sea:w_ustica', 'By night to Lipara')])
tr(id='M1a-HN', sec='1a', side='CAR', force="Hannibal's scouting squadron", cmdr='Hannibal', branch='fleet', size='50 ships (P 1.21.9)',
   steps=[((260, 4, 20), 'panormus', '', None, 'Panormus'), ((260, 5, 1), 'b_vaticanum', 'PWC-05', 'sea:w_ustica>w_lipari_s>w_vaticano_w', 'Rounding the Italian headland; loses most')])
tr(id='M1a-RF', sec='1a', side='ROM', force='The new Roman fleet', cmdr='Duilius (from Messana)', branch='fleet', size='100 quinqueremes and 20 triremes built (P 1.20.9), less 17 taken at Lipara',
   steps=[((260, 4, 25), 'b_vaticanum', '', None, 'Coming down the coast of Italy (P 1.21.9-11)'), ((260, 5, 1), 'b_vaticanum', 'PWC-05', 'sea', 'Meets Hannibal'),
          ((260, 5, 15), 'messana', '', 'sea:w_vaticano_w>w_strait_n>w_strait', 'Messana; Duilius takes over (PWE-08)'),
          ((260, 6, 15), 'b_mylae', 'B1', 'lane:MED-LANE-MESSANA-MYLAE', 'To Mylae (the battle is 1b)')])
tr(id='M1a-HF', sec='1a', side='CAR', force="Hannibal's fleet", cmdr='Hannibal', branch='fleet', size='130 ships (P 1.23.3)',
   steps=[((260, 6, 1), 'panormus', '', None, 'Panormus'), ((260, 6, 15), 'b_mylae', 'B1', 'sea:w_ustica>w_cefalu_n', 'Ravaging the land of Mylae (P 1.23.3)')])

tr(id='T1c-RF', sec='1c', side='ROM', force='The Roman fleet', cmdr='Duilius (260); L. Cornelius Scipio (259); Sulpicius (258); C. Atilius Regulus (257); the consuls (256)', branch='fleet',
   size='by year: the Mylae fleet; 330 decked ships in 256 (P 1.25.7)',
   steps=[((260, 6, 15), 'b_mylae', 'B1', None, 'Opens at Mylae, where 1b ends'),
          ((259, 5, 15), 'b_aleria', 'PWC-07', 'sea:w_lipari_s>w_tyrrh', 'Scipio to Corsica (route not in a source; the fleet wintered in Italy, not drawn)'),
          ((259, 6, 15), 'olbia', '', 'sea:w_bonifacio', 'Olbia (PWE-10)'),
          ((258, 5, 15), 'b_sulci', 'PWC-08', 'sea:w_bellavista>w_carbonara>w_spartivento>w_palmas', 'Sulpicius: Sulci'),
          ((257, 6, 15), 'b_tyndaris', 'PWC-09', 'sea:w_spartivento>w_sanvito>w_ustica>w_cefalu_n', 'Regulus: Tyndaris'),
          ((256, 6, 1), 'messana', '', 'lane:MED-LANE-MESSANA-MYLAE', 'Messana (P 1.25.7)'),
          ((256, 6, 10), 'pachynus', '', 'lane:MED-LANE-MESSANA-PACHYNUS', 'Round Cape Pachynus'),
          ((256, 6, 20), 'ecnomus', '', 'lane:MED-LANE-PACHYNUS-LILYBAEUM', 'Ecnomus: the army embarks (PWE-14)'),
          ((256, 7, 1), 'b_ecnomus', 'B2', 'lane:MED-LANE-PACHYNUS-LILYBAEUM', 'The battle (1d)')])
tr(id='T1c-RA', sec='1c', side='ROM', force='The Roman army in Sicily', cmdr='Duilius (260); Aquillius Florus (259); Atilius Caiatinus (258); Cornelius Blasio (257)', branch='infantry',
   size='two legions (Lazenby p. 74), four in 258 (both consuls)',
   steps=[((260, 7, 15), 'segesta', '', None, 'Segesta relieved (PWE-09)'), ((260, 8, 1), 'macella', 'PWP-04', 'land', 'Macella stormed'),
          ((259, 4, 15), 'b_thermae', 'PWC-06', 'land', "The allies' camp near Thermae"), ((258, 4, 1), 'panormus', '', 'land', 'Offers battle at Panormus (PWE-11)'),
          ((258, 5, 1), 'hippana', 'PWP-07', 'land', 'Hippana'), ((258, 6, 15), 'mytistratus', 'PWP-08', 'land', 'Mytistratus'),
          ((258, 8, 1), 'camarina', 'PWP-09a', 'land', 'Camarina'), ((258, 8, 20), 'henna', 'PWP-09b', 'land', 'Enna. The army stays inland through 257 (not placed)'),
          ((256, 6, 20), 'ecnomus', '', 'land', 'Ecnomus: embarks on the fleet (PWE-14)'), ((256, 7, 1), 'b_ecnomus', 'B2', 'sea', 'On board for the battle')])
tr(id='T1c-CA', sec='1c', side='CAR', force="Hamilcar's army", cmdr='Hamilcar', branch='infantry', size='no figure in the sources read',
   steps=[((260, 7, 1), 'panormus', '', None, 'Camped near Panormus (P 1.24.3)'), ((259, 4, 15), 'b_thermae', 'PWC-06', 'land', 'Falls on the Roman allies'),
          ((259, 8, 1), 'camarina', 'PWP-06a', 'land', 'Camarina betrayed'), ((259, 8, 15), 'henna', 'PWP-06b', 'land', 'Enna betrayed'),
          ((259, 10, 1), 'drepana', 'PWP-05', 'land', 'Fortifies Drepana and moves the people of Eryx there. Winters at Panormus in 258 (PWE-11), not drawn as a move')])
tr(id='T1c-CF', sec='1c', side='CAR', force='The Carthaginian fleet', cmdr='Hannibal (260-258); Hamilcar (257); Hanno and Hamilcar (256)', branch='fleet', size='350 decked ships in 256 (P 1.25.9)',
   steps=[((260, 6, 15), 'b_mylae', 'B1', None, 'What is left after Mylae'),
          ((260, 9, 1), 'carthage', '', 'sea:w_ustica>w_sanvito>w_trapani_w>w_bon_n', 'Hannibal sails home (P 1.24.5)'),
          ((258, 5, 15), 'b_sulci', 'PWC-08', 'sea:w_farina>w_spartivento>w_palmas', 'To Sardinia; trapped at Sulci'),
          ((257, 6, 15), 'b_tyndaris', 'PWC-09', 'sea:w_palmas>w_spartivento>w_sanvito>w_ustica>w_cefalu_n', "Hamilcar's fleet at Tyndaris (P 1.27.5)"),
          ((257, 6, 25), 'lipara', '', 'sea', 'Falls back to the Lipari Islands (P 1.25.4)'),
          ((256, 6, 1), 'carthage', '', 'sea:w_ustica>w_sanvito>w_trapani_w>w_bon_n', 'The new fleet of 256 gathers at Carthage (inferred)'),
          ((256, 6, 15), 'lilybaeum', '', 'sea:w_bon_n', 'Lilybaeum (P 1.25.9)'),
          ((256, 6, 25), 'heraclea', '', 'lane:MED-LANE-PACHYNUS-LILYBAEUM', 'Heraclea Minoa (PWE-15)'),
          ((256, 7, 1), 'b_ecnomus', 'B2', 'sea', 'The battle (1d)')])

tr(id='T1e-RF', sec='1e', side='ROM', force='The Roman fleet',
   cmdr='Manlius Vulso and Regulus (256); Aemilius Paullus and Fulvius Nobilior (255); Scipio Asina and Atilius Caiatinus (254); Servilius and Sempronius (253)', branch='fleet',
   size='by year (P): 330 (256); 350, then 364 (255); 300 (254)',
   steps=[((256, 7, 1), 'b_ecnomus', 'B2', None, 'Opens off Heraclea, where 1d ends'),
          ((256, 7, 25), 'hermaeum', '', 'sea:w_selinus_s>w_bon_n', "Across to the Hermaeum (PWE-17); the crossing from near Selinus is Rankov's route"),
          ((256, 8, 10), 'aspis', 'PWP-10', 'lane:MED-LANE-ASPIS-CARTHAGE', 'Aspis'),
          ((256, 10, 15), 'messana', '', 'sea:w_bon_e>w_pachynus_s', 'Manlius takes the fleet home (route and harbour not in a source)'),
          ((255, 6, 1), 'cossyra', '', 'sea:w_pachynus_s', 'The relief fleet: driven to Cossyra (PWE-23)'),
          ((255, 6, 15), 'b_hermaeum', 'PWC-12', 'sea', 'Off the Hermaeum'),
          ((255, 6, 20), 'aspis', 'PWP-13', 'lane:MED-LANE-ASPIS-CARTHAGE', 'The survivors taken off'),
          ((255, 7, 10), 'storm_camarina', 'PWE-24', 'sea:w_bon_e>w_selinus_s', 'Along the south coast: the storm'),
          ((255, 7, 20), 'syracuse', '', 'sea', 'The 80 survivors round Pachynus into Syracuse (Rankov p. 158)'),
          ((254, 4, 1), 'messana', '', 'lane:MED-LANE-MESSANA-PACHYNUS', 'The new fleet at Messana (PWE-25)'),
          ((254, 5, 20), 'b_drepana254', 'PWC-13', 'sea:w_strait_n>w_cefalu_n>w_ustica>w_sanvito>w_drepana_n', 'Drepana: beaten off'),
          ((254, 7, 1), 'panormus', 'PWP-16', 'sea:w_drepana_n>w_sanvito', 'Panormus'),
          ((253, 6, 1), 'b_meninx', '', 'sea:w_sanvito>w_trapani_w>w_bon_n>w_bon_e>w_hadrumetum>w_kerkennah>w_meninx_n', 'Raids Africa; aground at Meninx (PWE-26)'),
          ((253, 7, 15), 'panormus', '', 'sea:w_meninx_n>w_kerkennah>w_hadrumetum>w_bon_e>w_bon_n>w_trapani_w>w_sanvito', 'Back by Lilybaeum to Panormus'),
          ((253, 8, 1), 'storm_palinurus', 'PWE-27', 'sea:w_ustica', 'The open-sea run for Rome: the storm')])
tr(id='T1e-RR', sec='1e', side='ROM', force="Regulus's army", cmdr='M. Atilius Regulus', branch='infantry', size='15,000 foot and 500 horse (P 1.29.9)',
   steps=[((256, 9, 1), 'aspis', '', None, 'Left at Aspis'), ((256, 10, 1), 'b_adys', 'PWC-10', 'land', 'Adys'), ((256, 10, 20), 'tunes', 'PWP-11', 'land', 'Tunis'),
          ((255, 5, 5), 'b_tunes', 'PWC-11', 'land', 'Destroyed on the plain; the symbol stays as a broken unit is not drawn (Cowpens rule)')])
tr(id='T1e-CA', sec='1e', side='CAR', force='The Carthaginian army in Africa', cmdr='Hasdrubal son of Hanno, Bostar and Hamilcar; then Xanthippus', branch='infantry',
   size='12,000 foot, 4,000 horse, nearly 100 elephants in 255 (P 1.32.9)',
   steps=[((256, 9, 15), 'carthage', '', None, 'Carthage (PWE-19)'), ((256, 10, 1), 'b_adys', 'PWC-10', 'land', 'Beaten at Adys'),
          ((256, 10, 25), 'carthage', '', 'land', 'Back to Carthage (inferred)'), ((255, 5, 5), 'b_tunes', 'PWC-11', 'land', "Xanthippus's victory"),
          ((255, 5, 10), 'tunes', 'PWP-12', 'land', 'Tunis (inferred)'), ((255, 6, 20), 'aspis', 'PWP-13', 'land', 'The siege of Aspis (PWE-22); the Romans leave')])
tr(id='T1e-CF', sec='1e', side='CAR', force='The Carthaginian fleet', cmdr='Hanno and Hamilcar (256); not named (255); Carthalo (254)', branch='fleet', size='about 200 ships manned in 255 (P 1.36.9)',
   steps=[((256, 7, 1), 'b_ecnomus', 'B2', None, 'What is left after Ecnomus'), ((256, 7, 20), 'carthage', '', 'sea:w_selinus_s>w_bon_n', 'Home to guard the city (P 1.29.8)'),
          ((255, 6, 15), 'b_hermaeum', 'PWC-12', 'lane:MED-LANE-ASPIS-CARTHAGE', 'Off the Hermaeum'), ((255, 6, 25), 'carthage', '', 'lane:MED-LANE-ASPIS-CARTHAGE', 'Home (inferred)'),
          ((254, 5, 20), 'b_drepana254', 'PWC-13', 'sea:w_bon_n>w_trapani_w', 'Carthalo relieves Drepana')])
tr(id='T1e-RA', sec='1e', side='ROM', force='The Roman army in Sicily', cmdr='Scipio Asina and Atilius Caiatinus (254); Aurelius Cotta and Servilius (252); Metellus (251-250)', branch='infantry',
   size='no figure in the sources read',
   steps=[((254, 4, 1), 'messana', '', None, 'Messana, with the fleet (PWE-25)'), ((254, 5, 1), 'cephaloedium', 'PWP-15', 'land', 'Kephaloidion'),
          ((254, 7, 1), 'panormus', 'PWP-16', 'land', 'Panormus'), ((254, 8, 1), 'solus', 'PWP-17b', 'land', 'Solus comes over'),
          ((252, 7, 1), 'thermae', 'PWP-18a', 'land', 'Thermae'), ((250, 6, 15), 'b_panormus', 'PWC-14', 'land', 'Metellus at Panormus')])
tr(id='T1e-CS', sec='1e', side='CAR', force='The Carthaginian army in Sicily', cmdr='Carthalo (255); Hasdrubal (251-250)', branch='infantry', size='140 elephants with Hasdrubal (P 1.38.2)',
   steps=[((255, 8, 1), 'heraclea', '', None, 'Heraclea Minoa (inferred start)'), ((255, 10, 1), 'agrigentum', 'PWP-14', 'land', 'Agrigentum burned'),
          ((251, 6, 1), 'lilybaeum', '', 'land', 'Hasdrubal at Lilybaeum'), ((250, 6, 15), 'b_panormus', 'PWC-14', 'land', 'Beaten at Panormus')])

tr(id='T1f-RF', sec='1f', side='ROM', force='The Roman fleet', cmdr='Regulus and Manlius (250); Claudius Pulcher (249)', branch='fleet', size='200 ships (P 1.41.3); about 123 at Drepana (Lazenby p. 131)',
   steps=[((250, 7, 1), 'panormus', '', None, 'Panormus (Diod 24.1.1)'), ((250, 7, 15), 'b_lilybaeum', 'PWC-17', 'sea:w_sanvito>w_trapani_w', 'The siege of Lilybaeum'),
          ((249, 5, 1), 'b_drepana', 'PWC-15', 'sea:w_trapani_w', 'Drepana: 93 ships lost'), ((249, 5, 5), 'b_lilybaeum', 'PWC-17', 'sea:w_trapani_w', 'About 30 escape back to Lilybaeum')])
tr(id='T1f-RA', sec='1f', side='ROM', force='The Roman army before Lilybaeum', cmdr='the consuls of each year', branch='infantry', size='four legions (Lazenby p. 124)',
   steps=[((250, 7, 15), 'b_lilybaeum', 'PWC-17', None, 'The siege lines, held to the end of the war')])
tr(id='T1f-RJ', sec='1f', side='ROM', force="Junius's convoy", cmdr='L. Junius Pullus and the quaestors', branch='fleet', size='120 warships and about 800 transports (P 1.52.5-6)',
   steps=[((249, 6, 1), 'messana', '', None, 'Messana (P 1.52.6)'), ((249, 6, 10), 'syracuse', '', 'lane:MED-LANE-MESSANA-PACHYNUS', 'Syracuse (P 1.52.6)'),
          ((249, 7, 1), 'b_phintias', 'PWC-16', 'sea:w_pachynus_s', 'The convoy attacked off Phintias'), ((249, 7, 10), 'storm_camarina', 'PWE-35', 'sea', 'The storm near Camarina'),
          ((249, 7, 12), 'camarina', '', 'sea', 'Junius ashore with the survivors (two ships, Diod 24.1.9)'),
          ((249, 8, 1), 'lilybaeum', '', 'land', 'Reaches the camp at Lilybaeum overland (P 1.55.7)'), ((249, 9, 1), 'eryx', 'PWP-20', 'land', 'Seizes Eryx')])
tr(id='T1f-CF', sec='1f', side='CAR', force='The Carthaginian fleet', cmdr='Hannibal (250); Adherbal (249); Carthalo (249)', branch='fleet', size='50 ships (250, P 1.44.2); 100 with Carthalo (P 1.53.2)',
   steps=[((250, 8, 1), 'carthage', '', None, 'Carthage'), ((250, 8, 15), 'aegusa', '', 'sea:w_bon_n', 'Waits at the Aegusae (PWE-31)'),
          ((250, 8, 16), 'b_lilybaeum', 'PWC-17', 'sea', 'Runs into Lilybaeum'), ((250, 9, 1), 'drepana', '', 'sea:w_trapani_w', 'On to Drepana, to Adherbal (P 1.46.1-3)'),
          ((249, 5, 1), 'b_drepana', 'PWC-15', 'sea', "Adherbal's victory"), ((249, 6, 1), 'lilybaeum', '', 'sea:w_trapani_w', 'Carthalo strikes at Lilybaeum (PWE-34)'),
          ((249, 7, 1), 'b_phintias', 'PWC-16', 'lane:MED-LANE-PACHYNUS-LILYBAEUM', 'Off Phintias; then rounds Pachynus and rides out the storm (callout)')])
tr(id='T1f-HB', sec='1f', side='CAR', force="Hamilcar Barca's army", cmdr='Hamilcar Barca', branch='infantry', size='no figure in the sources read',
   steps=[((247, 5, 1), 'carthage', '', None, 'Carthage (inferred start)'), ((247, 6, 1), 'locri', '', 'sea:w_bon_e>w_pachynus_s>w_ionian', 'Raids Locri and Bruttium (PWE-36)'),
          ((247, 7, 1), 'hercte', 'PWP-22', 'sea:w_ionian>w_strait>w_strait_n>w_cefalu_n>w_ustica', 'Seizes Hercte'),
          ((244, 6, 1), 'eryx', 'PWP-23', 'sea:w_ustica>w_sanvito>w_drepana_n>w_eryx_coast', 'By sea at night, then the climb: the town of Eryx (Diod 24.8)')])
tr(id='T1f-RH', sec='1f', side='ROM', force='The Roman army facing Hamilcar', cmdr='the consuls of each year', branch='infantry', size='no figure in the sources read',
   steps=[((247, 8, 1), 'panormus', '', None, 'Panormus'), ((247, 9, 1), 'hercte', 'PWP-22', 'land', 'Camps by Hercte (P 1.56.11)'),
          ((244, 6, 1), 'eryx', 'PWP-23', 'land', 'Holds the summit and the foot of Eryx (P 1.58.2)')])
tr(id='T1f-RL', sec='1f', side='ROM', force="Lutatius's fleet", cmdr='C. Lutatius Catulus', branch='fleet', size='200 quinqueremes (P 1.59.8)',
   steps=[((242, 6, 1), 'drepana', '', None, 'Seizes the harbour of Drepana (PWE-39)'), ((241, 3, 9), 'aegusa', '', 'sea:w_trapani_w', 'Crosses to Aegusa (PWE-41)'),
          ((241, 3, 10), 'b_aegates', 'B3', 'sea', 'The battle (1g)')])
tr(id='T1f-CH', sec='1f', side='CAR', force="Hanno's relief fleet", cmdr='Hanno', branch='fleet', size='no figure in Polybius; 250 warships (Diod 24.11.1)',
   steps=[((241, 2, 15), 'carthage', '', None, 'Carthage'), ((241, 3, 8), 'hiera', '', 'sea:w_farina', 'The Holy Isle (PWE-40)'),
          ((241, 3, 10), 'b_aegates', 'B3', 'sea', 'Running for Eryx under sail: the battle (1g)')])

# ==================== ch1_grid and ch1_route ====================
G = json.load(open(MED, encoding='utf-8'))
sea = unary_union([shape(f['geometry']) for f in G['features'] if f['properties'].get('kind') == 'sea'])
lanes = {f['properties']['id']: shape(f['geometry']) for f in G['features'] if f['properties'].get('kind') == 'lane'}
LON0, LON1, LAT0, LAT1, D = 7.5, 18.5, 33.0, 42.6, 0.02
nx, ny = int((LON1 - LON0) / D) + 1, int((LAT1 - LAT0) / D) + 1
X, Yg = np.meshgrid(LON0 + np.arange(nx) * D, LAT0 + np.arange(ny) * D)
SEA = shapely.contains_xy(sea.buffer(-0.006), X, Yg)      # sea cells kept about 0.6 km off the coast
LAND = ~shapely.contains_xy(sea.buffer(0.006), X, Yg)     # land cells


def cell(lat, lon): return int(round((lat - LAT0) / D)), int(round((lon - LON0) / D))
def ll(c): return LAT0 + c[0] * D, LON0 + c[1] * D


def nearest(mask, c):
    r0, c0 = c
    for rad in range(0, 200):
        best = None
        for dr in range(-rad, rad + 1):
            for dc in range(-rad, rad + 1):
                if max(abs(dr), abs(dc)) != rad: continue
                r, cc = r0 + dr, c0 + dc
                if 0 <= r < ny and 0 <= cc < nx and mask[r, cc]:
                    d = dr * dr + dc * dc
                    if best is None or d < best[0]: best = (d, (r, cc))
        if best: return best[1]


def los(mask, a, b):
    n = int(max(abs(a[0] - b[0]), abs(a[1] - b[1])) * 2) + 1
    for i in range(n + 1):
        t = i / n; r = round(a[0] + (b[0] - a[0]) * t); c = round(a[1] + (b[1] - a[1]) * t)
        if not mask[r, c]: return False
    return True


def path(kind, A, B):
    mask = SEA if kind == 'sea' else LAND
    s = nearest(mask, cell(*A)); t = nearest(mask, cell(*B))
    coslat = math.cos(math.radians(38))
    dist = {s: 0.0}; prev = {}; pq = [(0.0, s)]
    nb = [(-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (-1, 1), (1, -1), (1, 1)]
    while pq:
        d, u = heapq.heappop(pq)
        if u == t: break
        if d > dist[u]: continue
        for dr, dc in nb:
            v = (u[0] + dr, u[1] + dc)
            if not (0 <= v[0] < ny and 0 <= v[1] < nx) or not mask[v]: continue
            nd = d + math.hypot(dr, dc * coslat)
            if nd < dist.get(v, 1e18): dist[v] = nd; prev[v] = u; heapq.heappush(pq, (nd, v))
    if t not in dist: return None
    seq = [t]
    while seq[-1] != s: seq.append(prev[seq[-1]])
    seq = seq[::-1]
    out = [seq[0]]; i = 0                                   # string pulling
    while i < len(seq) - 1:
        j = len(seq) - 1
        while j > i + 1 and not los(mask, seq[i], seq[j]): j -= 1
        out.append(seq[j]); i = j
    return [A] + [ll(c) for c in out[1:-1]] + [B]

# ==================== ch1_build ====================


def iso(d):  # (y BCE, m, d) -> astronomical ISO
    y, m, dd = d; a = 1 - y
    return f"-{abs(a):04d}-{m:02d}-{dd:02d}" if a < 0 else f"{a:04d}-{m:02d}-{dd:02d}"


def dnum(d): y, m, dd = d; return -y * 10000 + m * 100 + dd


def hav(a, b):
    la1, lo1, la2, lo2 = map(math.radians, (a[0], a[1], b[0], b[1]))
    h = math.sin((la2 - la1) / 2) ** 2 + math.cos(la1) * math.cos(la2) * math.sin((lo2 - lo1) / 2) ** 2
    return 2 * 6371.0 * math.asin(math.sqrt(h))


CTRL_SPLIT = {'PWP-06': [('a', 'camarina'), ('b', 'henna')], 'PWP-09': [('a', 'camarina'), ('b', 'henna')],
              'PWP-17': [('a', 'tyndaris'), ('b', 'solus')], 'PWP-18': [('a', 'thermae'), ('b', 'lipara')],
              'PWP-24': [('a', 'lilybaeum'), ('b', 'drepana'), ('c', 'eryx')]}
EV = {}
for e in E:
    e['pt'] = P[e['place']]; EV[e['id']] = e
    if e['id'] in CTRL_SPLIT:
        for (suf, key), nm in zip(CTRL_SPLIT[e['id']], e['control'][0].split('; ')):
            d = dict(e); d['id'] = e['id'] + suf; d['pt'] = P[key]; d['place'] = key; d['control'] = (nm, e['control'][1], e['control'][2]); EV[d['id']] = d

with open(os.path.join(OUT, 'pw-ch1-events-proposed.csv'), 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f)
    w.writerow(['id', 'section', 'kind', 'name', 'earliest', 'latest', 'show', 'date_precision', 'season', 'place_id', 'lat', 'lon', 'precision_m', 'coord_basis', 'result', 'dagger',
                'hypothesis_ids', 'method', 'confidence', 'drawn', 'sources', 'source_ids', 'callout'])
    for e in E:
        p = e['pt']
        w.writerow([e['id'], e['sec'], e['kind'], e['name'], iso(e['span'][0]), iso(e['span'][1]), iso(e['show']), e['prec'], e['season'], p.get('place_id', ''), round(p['lat'], 5),
                    round(p['lon'], 5), p['prec'], p['basis'], e['result'], e['dagger'], e['hyp'], e['method'], e['confidence'], 'yes' if e['drawn'] else 'no (callout only)',
                    e['src'], e['sids'], e['callout']])

with open(os.path.join(OUT, 'pw-ch1-control-proposed.csv'), 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f)
    w.writerow(['control_id', 'section', 'place', 'place_id', 'lat', 'lon', 'held_by', 'change', 'from', 'show', 'date_precision', 'method', 'confidence', 'dagger', 'sources', 'source_ids'])
    for i, e in EV.items():
        if e['kind'] != 'control' and not (e['kind'] == 'clash' and e.get('control')): continue
        if i in CTRL_SPLIT: continue
        p = e['pt']; c = e['control']
        w.writerow([i, e['sec'], c[0], p.get('place_id', ''), round(p['lat'], 5), round(p['lon'], 5), c[1], c[2], iso(e['span'][0]), iso(e['show']), e['prec'], e['method'],
                    e['confidence'], e['dagger'], e['src'], e['sids']])


def lane_path(lid, a, b):
    L = lanes[lid]; pa, pb = Point(a[1], a[0]), Point(b[1], b[0]); da, db = L.project(pa), L.project(pb)
    coords = list(substring(L, min(da, db), max(da, db)).coords)
    if da > db: coords = coords[::-1]
    return [(a[1], a[0])] + coords + [(b[1], b[0])], max(pa.distance(L), pb.distance(L))


def check(kind, pts, ea=3.0, eb=3.0):
    line = LineString(pts)
    bad = line.difference(sea.buffer(0.0135)) if kind == 'sea' else line.intersection(sea.buffer(-0.0135))   # about 1.5 km allowance at the traced coast
    bad = bad.difference(Point(pts[0]).buffer(ea / 111).union(Point(pts[-1]).buffer(eb / 111)))           # 3 km at a port or shore, or the point's own circle up to 10 km
    if bad.is_empty: return 0.0
    L = 0
    for gg in ([bad] if bad.geom_type == 'LineString' else list(getattr(bad, 'geoms', []))):
        if gg.geom_type != 'LineString': continue
        cs = list(gg.coords)
        for i in range(len(cs) - 1): L += hav((cs[i][1], cs[i][0]), (cs[i + 1][1], cs[i + 1][0]))
    return round(L, 1)


def route(spec, a, b, ea=3.0, eb=3.0):
    if spec is None: return None, '', 0
    if spec.startswith('lane:'):
        lid = spec[5:]; pts, off = lane_path(lid, a, b)
        return pts, f'along {lid} (Session 2 lane, Polybius S196)', off
    kind = 'land' if spec == 'land' else 'sea'
    straight = [(a[1], a[0]), (b[1], b[0])]
    if check(kind, straight, ea, eb) == 0: return straight, f'{kind}, straight (inferred)', 0
    pp = path(kind, a, b)
    if pp is None and (round(a[0], 5), round(a[1], 5), round(b[0], 5), round(b[1], 5)) in SESSION5_PATHS:   # Session 5's published path (see SESSION5_PATHS)
        pp = SESSION5_PATHS[(round(a[0], 5), round(a[1], 5), round(b[0], 5), round(b[1], 5))]
    if pp is None: print('NO PATH', kind, a, b); return straight, f'{kind}, straight (NO PATH FOUND)', 0
    return [(lo, la) for la, lo in pp], f'{kind}, computed path round the {"land" if kind == "sea" else "sea"} ({len(pp) - 2} bends; inferred, low; not from a source)', 0


# The search finds no sea path into or out of Sulci here (its nearest grid cell of open sea is not joined to the rest on this grid), where
# Session 5's run did. These are Session 5's computed paths as published in claude/pw-ch1-routes-proposed.geojson, (lat, lon) from end to end.
_S5 = {'olbia>sulci': [[9.50043, 40.923], [9.62, 40.94], [9.74, 40.94], [9.76, 40.92], [9.84, 40.5], [9.64, 39.2], [9.52, 39.08], [8.84, 38.86], [8.64, 38.84], [8.58, 38.9], [8.45147, 39.07149]],
       'sulci>tyndaris': [[8.45147, 39.07149], [8.6, 38.88], [8.64, 38.84], [15.0, 38.2], [15.03, 38.17]],
       'carthage>sulci': [[10.32306, 36.85306], [10.36, 36.86], [10.26, 37.22], [8.58, 38.9], [8.45147, 39.07149]]}
SESSION5_PATHS = {(c[0][1], c[0][0], c[-1][1], c[-1][0]): [(q[1], q[0]) for q in c] for c in _S5.values()}

ROUTES = []; rows = []; problems = []
for t in T:
    prev = None
    for n, (show, key, tie, spec, note) in enumerate(t['steps']):
        p = P[key]
        ea = min(10, max(3, prev['prec'] / 1000)) if prev else 3; eb = min(10, max(3, p['prec'] / 1000))
        pts, rdesc, off = route(spec, (prev['lat'], prev['lon']), (p['lat'], p['lon']), ea, eb) if prev else (None, '', 0)
        cross = ''
        if pts:
            ROUTES.append(dict(track=t['id'], to=key, spec=spec, desc=rdesc, coords=pts))
            kind = 'land' if spec == 'land' else 'sea'
            c = check(kind, pts, ea, eb)
            if c > 0: cross = f'{kind} route crosses {"land" if kind == "sea" else "open sea"} for {c} km'; problems.append((t['id'], key, cross))
        dist = lim = ok_d = ok = ''
        if tie:
            q = EV[tie]['pt']; dist = round(hav((p['lat'], p['lon']), (q['lat'], q['lon'])), 2); lim = max(p['prec'], q['prec']) / 1000
            ok_d = dnum(EV[tie]['span'][0]) <= dnum(show) <= dnum(EV[tie]['span'][1]); ok = (dist <= lim) and ok_d
            if not ok: problems.append((t['id'], key, f'tie {tie}: {dist} km (limit {lim}), dates ok {ok_d}'))
        if n == len(t['steps']) - 1 and (not tie or EV[tie]['kind'] not in ('clash', 'control', 'marker', 'storm')):
            problems.append((t['id'], key, 'last step not tied to a clash, control change, battle or storm'))
        method = 'stated' if (p.get('src') == 'S186' and not key.startswith('storm') and 'inferred' not in note.lower() and 'not located' not in note.lower()) else 'inferred'
        conf = 'medium' if method == 'stated' else 'low'
        if key.startswith('b_') and tie and EV[tie]['confidence'] == 'low': conf = 'low'
        rows.append([t['id'], t['sec'], t['side'], t['force'], t['cmdr'], t['branch'], t['size'], iso(show), key, p.get('place_id', ''), round(p['lat'], 5), round(p['lon'], 5),
                     p['prec'], p['basis'], method, conf, rdesc, cross, tie, dist, lim, ok_d, ok, note])
        prev = p

with open(os.path.join(OUT, 'pw-ch1-steps-proposed.csv'), 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f)
    w.writerow(['track', 'section', 'side', 'force', 'commander', 'branch', 'size_label', 'show', 'place', 'place_id', 'lat', 'lon', 'precision_m', 'coord_basis', 'method', 'confidence',
                'route_in', 'route_check', 'tie', 'dist_km', 'tie_limit_km', 'tie_dates_ok', 'tie_ok', 'note'])
    w.writerows(rows)
json.dump({'type': 'FeatureCollection', 'features': [{'type': 'Feature', 'properties': {k: v for k, v in r.items() if k != 'coords'},
                                                       'geometry': {'type': 'LineString', 'coordinates': r['coords']}} for r in ROUTES]},
          open(os.path.join(OUT, 'pw-ch1-routes-proposed.geojson'), 'w', encoding='utf-8'))
print(len(E), 'events;', len(rows), 'steps;', len(T), 'tracks;', len(ROUTES), 'route legs')
for p_ in problems: print('PROBLEM', p_)

# ==================== ch1_more: hypotheses, sources, names index rows, legs ====================
DEC = ('Morgan', '2026-11-30')
H = []


def h(i, battle, q, a, b, c, ev_for, ev_against, adopted, because, conf, status, rows_, sids, nxt, alt_pb='', alt_kind='', alt_readings=''):
    H.append(dict(hypothesis_id=i, battle_id=battle, question=q, reading_a=a, reading_b=b, reading_c=c, evidence_for=ev_for, evidence_against=ev_against, adopted_reading=adopted,
                  adopted_because=because, confidence=conf, status=status, decided_by=DEC[0] if status == 'Decided' else '', decided_on=DEC[1] if status == 'Decided' else '',
                  reviewed_on='2026-11-30', rows=rows_, source_ids=sids, next_step=nxt,
                  history=('Session 5 (Opus), 30 Nov 2026: readings laid out; Morgan agreed the recommendations the same evening.' if status == 'Decided'
                           else 'Session 5 (Opus), 30 Nov 2026: readings laid out.'),
                  alt_playback=alt_pb, alt_kind=alt_kind, alt_side='', alt_readings=alt_readings, alt_from='', alt_to=''))


h('PWH-19', '', 'Messana, 264: did Claudius win both fights?', 'a) Two Roman wins, first over Hiero, then over the Carthaginians (Polybius 1.11.10-12.4).',
  "b) Philinus's version, which Polybius argues against (1.15): the Romans were worsted. Diodorus 23.3: Hiero left believing the Carthaginians had let the Romans cross; the Romans were repulsed at Echetla.", '',
  "Polybius's argument (1.15.6 ff.): the withdrawal of both enemies makes no sense if they had won (Lazenby p. 50).", 'Claudius was not granted a triumph (Lazenby pp. 50-52).',
  'a) with a dagger', 'Polybius, weighed by Lazenby. Decided by Morgan, 30 Nov 2026.', 'low', 'Decided', 'PWC-01; PWC-02', 'S196; S215; S214', '')
h('PWH-20', '', 'Agrigentum, 262-261: when it fell, how long the siege ran and how strong Hanno was',
  'a) The fall about January 261 (Lazenby pp. 58-60); siege of about five months, then two more with Hanno on the Torus (Polybius 1.18-19); about 50 elephants (Polybius 1.19.2).',
  'b) Six months (Diodorus 23.9.1); 50,000 foot, 6,000 horse and 60 elephants (Diodorus 23.8.1, from Philinus). Goldsworthy p. 392 puts the fall in 261.', '', '', '',
  "a) early 261; Polybius's elephants on the label, Diodorus's figures in the pane", 'Decided by Morgan, 30 Nov 2026.', 'medium', 'Decided', 'PWE-06; PWC-03; PWP-03', 'S196; S215; S214; S199', '')
h('PWH-22', '', "\"the Cape of Italy\", 260: where Hannibal's 50 ships met the Roman fleet", 'a) Capo Vaticano (Lazenby p. 67, "perhaps").', 'b) Not placed (Polybius 1.21.11).', '',
  '', '', 'a) Capo Vaticano, 15 km, low', 'Decided by Morgan, 30 Nov 2026.', 'low', 'Decided', 'PWC-05; PN-VATICANUM-PR', 'S196; S214', '')
h('PWH-23', '', "Hamilcar's victory between Paropus and Thermae: year and losses", 'a) 259 (Rankov p. 154; Lazenby pp. 72-73); about 4,000 allies killed (Polybius 1.24.4).',
  'b) 260 (Lazenby p. 62 allows it); 6,000 (Diodorus 23.9.4).', '', '', 'Paropus is not located.', 'a) 259; 4,000 on the label', 'Decided by Morgan, 30 Nov 2026.', 'low', 'Decided', 'PWC-06', 'S196; S215; S201; S214', '')
h('PWH-24', '', 'Olbia, 259: did Scipio take it?', 'a) Taken (Valerius Maximus 5.1.2; Florus; Rankov p. 154).', 'b) Not taken: Scipio withdrew when the Carthaginian fleet came back (Zonaras 8.11; Lazenby p. 74).', '',
  '', '', 'Not drawn as a change of control; a callout says the sources differ', 'Decided by Morgan, 30 Nov 2026.', 'low', 'Decided', 'PWE-10', 'S201; S216; S214', '')
h('PWH-25', '', 'Sulci, 258', "a) Sulpicius beats Hannibal's fleet; the survivors are caught in the harbour of Sulci; Hannibal is killed by his own men (Zonaras 8.12; Dio, Loeb p. 419; Rankov p. 154; Lazenby pp. 76-77).",
  'b) Polybius 1.24.5-7: Hannibal blockaded in "one of the harbours of Sardinia" and crucified by his own officers, placed before the consuls of 258.', '', '', '',
  'One clash at Sulci in 258, Roman', 'Decided by Morgan, 30 Nov 2026.', 'medium', 'Decided', 'PWC-08', 'S196; S216; S201; S214', '')
h('PWH-26', '', 'Tyndaris, 257: numbers', "a) Polybius 1.25.2-4: the Romans lose the ten leading ships but the admiral's; the Carthaginians lose 10 taken and 8 sunk.",
  'b) Polyaenus 8.20: 200 Roman ships against 80, with a ruse (via Lazenby pp. 78-79).', '', '', '', 'a) Polybius', 'Decided by Morgan, 30 Nov 2026.', 'medium', 'Decided', 'PWC-09', 'S196; S214', '')
h('PWH-28', '', "Xanthippus's battle, 255: where and when", 'a) A level plain south-west of Tunis (Lazenby p. 104); near Tunis (Goldsworthy p. 393). Spring, probably early May (Lazenby p. 103).',
  'b) Unknown (Rankov p. 157).', 'c) By the Bagradas (later sources: not read).', '', '', "a) the index's point near Tunis, 20 km, low", 'Decided by Morgan, 30 Nov 2026.', 'low', 'Decided', 'PWC-11; PN-B-TUNES',
  'S196; S214; S201; S199', 'Read the Bagradas tradition (Orosius, Valerius Maximus, Gellius).')
h('PWH-29', '', 'Off the Hermaeum, 255: numbers', 'a) 114 Carthaginian ships taken (Polybius 1.36.11); the Roman fleet 350 (1.36.10).',
  'b) 24 taken (Diodorus 23.18.1); Roman fleet about 250 (modern; Lazenby pp. 107-108).', '', '', '', 'a) Polybius on the label, Diodorus in the pane', 'Decided by Morgan, 30 Nov 2026.', 'low', 'Decided',
  'PWC-12; PWE-23', 'S196; S215; S214', '')
h('PWH-30', '', 'The storm off Camarina, 255: losses', 'a) 80 of 364 ships left (Polybius 1.37.2).', 'b) 340 warships lost, wreckage as far as Pachynus (Diodorus 23.18.1).', '', '', '', 'a) Polybius',
  'Decided by Morgan, 30 Nov 2026.', 'medium', 'Decided', 'PWE-24', 'S196; S215', '')
h('PWH-31', '', 'The storm of 253: where', 'a) Off Cape Palinurus (Orosius 4.9.11, via Lazenby p. 118; Rankov p. 159; Goldsworthy p. 393).',
  'b) Not placed: on the open-sea run from Panormus to Rome (Polybius 1.39.6).', '', '', '', 'a) a storm icon off Capo Palinuro, 25 km, low', 'Decided by Morgan, 30 Nov 2026.', 'low', 'Decided',
  'PWE-27', 'S196; S214; S201; S199', '')
h('PWH-32', '', 'The battle at Panormus: the year, and the elephants', 'a) June 250 (Lazenby pp. 119-120; Goldsworthy p. 393).', "b) 251 (Diodorus's Loeb editor; Eutropius and Orosius via Lazenby).",
  'c) Elephants: ten with their drivers, then the rest rounded up (Polybius 1.40.15); 60 taken (Diodorus 23.21).', '', '', 'a) 250, with a dagger on the year', 'Decided by Morgan, 30 Nov 2026.', 'low',
  'Decided', 'PWE-29; PWC-14', 'S196; S215; S214; S199', '')
h('PWH-33', '', 'Drepana, 249: the Roman losses', 'a) 93 ships taken, about 30 escape (Polybius 1.51.11-12).', 'b) 117 ships and 20,000 men (Diodorus 24.1.5; his editor thinks the figures corrupt).', '',
  '', '', 'a) Polybius', 'Decided by Morgan, 30 Nov 2026.', 'medium', 'Decided', 'PWC-15', 'S196; S215; S214', '')
h('PWH-34', '', "Junius's convoy and the storm, 249",
  'a) Polybius 1.53-54: the convoy shelters under a small town with no harbour; Carthalo withdraws; the storm wrecks both Roman squadrons; Carthalo rounds Pachynus.',
  'b) Diodorus 24.1.7-9: a fight off Phintias (17 warships sunk, 13 disabled, 50 freighters); Carthalo rests at the Halycus; the storm off Camarina leaves two of 105 warships.', '', '', '',
  'One clash off Phintias and one storm off Camarina; numbers from Polybius where he gives them', 'Decided by Morgan, 30 Nov 2026.', 'low', 'Decided', 'PWC-16; PWE-35', 'S196; S215; S214; S201', '')
h('PWH-35', '', "Where was Hercte (Heirkte), Hamilcar's base of 247-244?",
  "a) Monte Pellegrino, above Palermo: Paton's note; Pleiades 462230 (Barrington); a 2019 survey of Carthaginian military positions of the First Punic War on Monte Pellegrino (CaSteR 4); Vacanti 2020 argues the archaeology settles it for Monte Pellegrino (abstracts read only).",
  'b) Monte Castellaccio above Sferracavallo, about 10 km north-west of Palermo (Lazenby 1996 p. 147); ToposText marks Sferracavallo, low (38.196, 13.269).',
  'c) Monte Palmeto (Pottino, Giambona: not read).', 'Polybius 1.56.3-11: between Eryx and Panormus on the coast, with a harbour.',
  'Scholars who place it further west find Monte Pellegrino too close to Panormus.', 'a) Monte Pellegrino (the index point stays)',
  'Two newer studies report Carthaginian works of this war on Monte Pellegrino (abstracts read). First agreed as b (Lazenby); changed to a on that evidence and confirmed by Morgan, 30 Nov 2026 ("Ok").',
  'low', 'Decided', 'PN-HERCTE; PWP-22; PWP-23b', 'S196; S214; S186; S219; S220; S221', 'Read the CaSteR 2019 article and Vacanti 2020 in full (both open access).',
  'pw1-lilybaeum', 'site', 'Monte Castellaccio, Sferracavallo (Lazenby): 38.196, 13.269')
h('PWH-37', '', 'The peace of 241: the indemnity',
  'a) 2,200 Euboic talents in 20 years, then raised by the commissioners to 3,200 in 10 years with the islands between Sicily and Italy (Polybius 1.62.9, 1.63.3).',
  'b) 2,000 talents in 20 years (Appian, Sicily 2).', '', '', '', 'a) Polybius, Appian in the pane', 'Decided by Morgan, 30 Nov 2026.', 'medium', 'Decided', 'PWE-42', 'S196; S203; S214', '')
h('PWH-38', '', 'Where was Macella?', 'a) Near Camporeale, western Sicily (the Barrington directory through Pleiades 465948, rough); Lazenby p. 53 (Macellaro, "if it is correctly identified").',
  'b) Unknown.', '', '', '', 'a) a point at Camporeale, 8 km, low', 'The only placing in hand.', 'low', 'Open', 'PN-MACELLA; PWP-04', 'S186; S214; S218', 'Find the Macellaro site (IGM sheet).')
h('PWH-39', '', "Hiero's indemnity, 263", 'a) 100 talents and the prisoners freed (Polybius 1.16.9).', 'b) 200 talents (Eutropius 2.19.2, Orosius 4.7.3, via Lazenby p. 53).',
  'c) 150,000 drachmas and a 15-year peace (Diodorus 23.4.1).', '', '', 'a) Polybius in the callout', 'Decided by Morgan, 30 Nov 2026.', 'medium', 'Decided', 'PWP-02', 'S196; S215; S214', '')
# PWH-13, PWH-21, PWH-27 and PWH-36 are on the sheet since Session 6 (later than Session 5's versions): not written here.

cols = ['hypothesis_id', 'battle_id', 'question', 'reading_a', 'reading_b', 'reading_c', 'evidence_for', 'evidence_against', 'adopted_reading', 'adopted_because', 'confidence', 'status',
        'decided_by', 'decided_on', 'reviewed_on', 'rows', 'source_ids', 'next_step', 'history', 'alt_playback', 'alt_kind', 'alt_side', 'alt_readings', 'alt_from', 'alt_to']
with open(os.path.join(OUT, 'pw-ch1-hypotheses-proposed.csv'), 'w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, fieldnames=cols); w.writeheader(); w.writerows(H)

S = [   # S214 (Lazenby) is on the sheet since Session 6
    ('S215', 'Diodorus Siculus, Library of History, Books 23-24 (fragments), trans. F. R. Walton', 'Diodorus; F. R. Walton (translator)', 'c. 30 BCE; translation 1957', 'Ancient author (translation)',
     'Diodorus, Library of History, vol. XI, trans. F. R. Walton (Loeb, 1957), on LacusCurtius; cited by book, fragment and Loeb page', 'Public domain (LacusCurtius)', 'public domain', 'yes (the text)'),
    ('S216', 'Cassius Dio, Roman History, Book 11 fragments with Zonaras, trans. E. Cary', 'Cassius Dio; Zonaras; E. Cary (translator)', 'c. 230 CE; 12th c.; translation 1914', 'Ancient author (translation)',
     'Dio, Roman History, vol. I, trans. E. Cary (Loeb, 1914), on LacusCurtius; Zonaras cited by chapter (8.9-8.17), Loeb page', 'Public domain', 'public domain', 'yes (the text)'),
    ('S217', 'Polybius, Histories, trans. E. S. Shuckburgh (Perseus edition)', 'Polybius; E. S. Shuckburgh (translator)', 'translation 1889', 'Ancient author (translation)',
     'Perseus Digital Library, canonical-greekLit tlg0543.tlg001.perseus-eng2; used for the chapter numbers of Book 1 only', 'Translation public domain; Perseus encoding CC BY-SA', 'public domain', 'facts only'),
    ('S218', 'Camporeale (Wikipedia)', 'Wikipedia contributors', 'accessed 2026-11-30', 'Web page (encyclopedia)', 'Wikipedia, "Camporeale": 37.900 N 13.100 E', 'CC BY-SA: facts only', 'CC BY-SA', 'no: cite'),
    ('S219', 'Le postazioni militari cartaginesi della prima guerra punica su Monte Pellegrino (Palermo)', 'CaSteR 4 (2019), Univ. of Palermo', '2019', 'Journal article',
     'CaSteR 4 (2019), iris.unipa.it/bitstream/10447/382753; read: the search abstract only', 'In copyright (open access): facts only', 'in copyright', 'no: cite'),
    ('S220', 'Operazione Heirkte. Monte Pellegrino e la campagna di Amilcare Barca in Sicilia (247-244 a.C.)', 'Claudio Vacanti', '2020', 'Journal article',
     'C. Vacanti 2020 (iris.unicampania.it/handle/11591/428826); read: the abstract only', 'In copyright (open access): facts only', 'in copyright', 'no: cite'),
    ('S221', 'Hercte (Sicily) 4 Sferracavallo?', 'ToposText', 'accessed 2026-11-30', 'Gazetteer (web)', 'topostext.org/place/382133HHer: 38.196 N 13.269 E, confidence low',
     'Rights not checked: facts only', 'not checked', 'no: cite'),
]
with open(os.path.join(OUT, 'pw-ch1-sources-proposed.csv'), 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f); w.writerow(['source_id', 'title', 'author', 'date', 'type', 'citation', 'rights', 'rights_status', 'may_host']); w.writerows(S)

with open(os.path.join(OUT, 'pw-ch1-gazetteer-proposed.csv'), 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f); w.writerow(['place_id', 'ancient', 'modern_name', 'pleiades_id', 'lat', 'lon', 'precision_m', 'ident_status', 'source_ids', 'notes'])
    for key, pid, anc, mod, pl, lat, lon, prec, st, note in NEW: w.writerow([pid, anc, mod, pl, lat, lon, prec, st, 'S186', note])
    w.writerow(['PN-MACELLA (update)', 'Macella', 'near Camporeale', '465948', 37.900, 13.100, 8000, 'unknown -> disputed', 'S186; S214; S218', 'PWH-38: the index has no point now'])

L = [
    ('1c', 'L1', '260 to 259: after Mylae', '-0259-06-15', '-0258-12-31', 'T1c-RF; T1c-RA; T1c-CA; T1c-CF', 'PWC-06; PWC-07', 'After Mylae the Romans take the war to Corsica and Sardinia, while Hamilcar wins back ground in Sicily.'),
    ('1c', 'L2', '258', '-0257-01-01', '-0257-12-31', 'T1c-RF; T1c-RA; T1c-CF', 'PWC-08', "Rome's fleet wins off Sardinia and its army retakes the towns of central Sicily."),
    ('1c', 'L3', '257', '-0256-01-01', '-0256-12-31', 'T1c-RF; T1c-CF', 'PWC-09', 'Both sides fight off Tyndaris and come away building fleets for a decision at sea.'),
    ('1c', 'L4', '256: the great fleets', '-0255-05-01', '-0255-07-01', 'T1c-RF; T1c-RA; T1c-CF', 'B2', 'Rome sets out to carry the war to Africa; Carthage puts its largest fleet across the road.'),
    ('1e', 'L1', '256: Africa', '-0255-07-01', '-0255-12-31', 'T1e-RF; T1e-RR; T1e-CA; T1e-CF', 'PWC-10', 'The Romans land at Aspis, beat the Carthaginians at Adys and take Tunis.'),
    ('1e', 'L2', '255: defeat, the Hermaeum and the storm', '-0254-01-01', '-0254-12-31', 'T1e-RF; T1e-RR; T1e-CA; T1e-CF; T1e-CS', 'PWC-11; PWC-12; PWE-24',
     "Xanthippus destroys Regulus's army; the rescue fleet wins at sea and is wrecked on the way home."),
    ('1e', 'L3', '254 to 253: Panormus and the second storm', '-0253-01-01', '-0252-12-31', 'T1e-RF; T1e-RA; T1e-CF', 'PWC-13; PWE-27', 'A new Roman fleet takes Panormus; a raid on Africa ends in another storm.'),
    ('1e', 'L4', '252 to 250: the battle at Panormus', '-0251-01-01', '-0249-07-15', 'T1e-RA; T1e-CS', 'PWC-14', 'Rome fights on land; Metellus breaks Hasdrubal and his elephants under the walls of Panormus.'),
    ('1f', 'L1', '250: Lilybaeum', '-0249-07-01', '-0249-12-31', 'T1f-RF; T1f-RA; T1f-CF', 'PWC-17', 'Rome lays siege to Lilybaeum by land and sea, but Carthage still gets ships through.'),
    ('1f', 'L2', '249: Drepana and the third storm', '-0248-01-01', '-0248-12-31', 'T1f-RF; T1f-RA; T1f-RJ; T1f-CF', 'PWC-15; PWC-16; PWE-35',
     'Drepana, the lost convoy and a storm leave Rome with almost no ships at sea.'),
    ('1f', 'L3', '248 to 243: Hamilcar Barca', '-0247-01-01', '-0242-12-31', 'T1f-RA; T1f-HB; T1f-RH', 'PWP-22; PWP-23', 'Hamilcar Barca holds Hercte and then Eryx; on land neither side can finish the other.'),
    ('1f', 'L4', '242 to 241: the last fleet', '-0241-01-01', '-0240-03-10', 'T1f-RA; T1f-RL; T1f-CH', 'B3', "Rome's citizens pay for one more fleet; it shuts the harbours, and Carthage must fight to feed Eryx."),
]
with open(os.path.join(OUT, 'pw-ch1-legs-proposed.csv'), 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f); w.writerow(['section', 'leg', 'title', 'from', 'to', 'tracks', 'clashes_and_storms', 'opening_callout']); w.writerows(L)
print(len(H), 'hypotheses;', len(S), 'sources;', len(NEW) + 1, 'names index rows;', len(L), 'legs')
