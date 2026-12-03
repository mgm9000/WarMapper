"""Punic Wars, P-5 (3 Dec 2026, Fable): Chapter 2's last sections placed. The rows this session proposes, for P-7 to load.

  python3 -I pipeline/punic_p5_rows_2026_12_03.py

Sections: 2c1 pw2-to-trasimene (spring to June 217), 2c2 pw2-italy-217-216 (June 217 to 2 August 216), 2e pw2-the-long-war (216 to 211),
2f pw2-spain-and-italy (211 to 207), 2h pw2-africa (206 to 202). The events are the list Morgan approved on 1 Dec 2026
(claude/punic-wars-session8-9-events.md), with 2c cut in two round Lake Trasimene (P-6). This is step 2 for them: every event and every
waypoint put on the ground, each movement tied to an event (SR-33), the routes checked against land and sea (SR-46). It loads nothing: it
writes CSV files into pipeline/punic_p5_rows/ in the shapes Session 12's loader reads (pipeline/punic_ch2_session12_load_2a_2026_12_02.py).

Read for this, 3 Dec 2026: Livy 23.18-19, 23.44-46, 24.14-20, 24.46-47, 25.20-22, 25.37-39, 26.1, 27.1-2, 27.12-14, 28.24-29, 28.36-37, 29.3-9,
29.26-28, 29.34-35, 30.25, 30.29 in full in the Loeb translation (S227); the Penguin (S202) beside it for its pages and notes; Polybius 3.86-92
and 3.106-108 in Paton (S196); Appian, Hannibalic War 9-11 (S203); Lazenby, Hannibal's War (S226) and Goldsworthy (S199) at the pages cited.
Morgan's rule D-08: where Lazenby and Goldsworthy give a reading, the row follows it. Every place on the ground is inferred and low unless a
cited source names the force at the town. The days are the order of the steps only; what is printed is the season or the year the sources give.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from punic_p5_common_2026_12_03 import P, gz, pt, pl, ev, tr, leg, hyp, run

POLY, LIVY, LOEB, GOLD, LAZ, OCON, HOY, APP, WAL = 'S196', 'S202', 'S227', 'S199', 'S226', 'S200', 'S201', 'S203', 'S225'
PL, LG = f'{POLY}; {LOEB}', f'{LAZ}; {GOLD}'
Y = lambda y: ((y, 1, 1), (y, 12, 31))

# ================================================================ places
# ---- already in the names index
for k, pid, kw in [
    ('ariminum', 'PN-ARIMINUM', {}), ('arretium', 'PN-ARRETIUM', {}), ('roma', 'PN-ROMA', {}), ('capua', 'PN-CAPUA', {}), ('casilinum', 'PN-CASILINUM', {}),
    ('nola', 'PN-NOLA', {}), ('tarentum', 'PN-TARENTUM', {}), ('syracuse', 'PN-SYRACUSAE', {}), ('agrigentum', 'PN-AGRIGENTUM', {}), ('heraclea_minoa', 'PN-HERACLEA-MINOA', {}),
    ('locri', 'PN-LOCRI', {}), ('carthage', 'PN-CARTHAGO', {}), ('ncarthage', 'PN-CARTHAGO-NOVA', {}), ('tarraco', 'PN-TARRACO', {}), ('saguntum', 'PN-SAGUNTUM', {}),
    ('emporiae', 'PN-EMPORIAE', {}), ('gades', 'PN-GADES', {}), ('genua', 'PN-GENUA', {}), ('placentia', 'PN-PLACENTIA', {}), ('lilybaeum', 'PN-LILYBAEUM', {}),
    ('messana', 'PN-MESSANA', {}), ('tunes', 'PN-TUNES', {}), ('cirta', 'PN-CIRTA', {}), ('hadrumetum', 'PN-HADRUMETUM', {}), ('leptis', 'PN-LEPTIS-MINOR', {}),
    ('canusium', 'PN-CANUSIUM', {}), ('cannae', 'PN-CANNAE', {}), ('castra_cornelia', 'PN-CASTRA-CORNELIA', dict(named=True)), ('venusia', 'PN-VENUSIA', {}),
    ('brundisium', 'PN-BRUNDISIUM', {}), ('utica', 'PN-UTICA', {})]:
    gz(k, pid, **kw)
gz('b_trasimene', 'PN-B-TRASIMENE', 11000, 'The battle on the north-east shore, as the battle playback draws it (PWH-05), with a circle that takes in both camps of the evening before.')
gz('ts_field', 'PN-B-TRASIMENE', 3000, 'The field of Lake Trasimene, where the battle left him.')
gz('b_cannae', 'PN-B-CANNAE', 5000, 'The battle by the Aufidus, as the battle playback draws it (the right bank, PWH-04), with a circle that takes in the camps.')
gz('b_metaurus', 'PN-B-METAURUS', 20000, 'The battle on the right bank of the Metaurus, as the battle playback draws it (PWH-17), with a circle that takes in the camps by Sena, about 18 km off, where the armies had faced each other (Livy 27.46.4; PWH-70).')
gz('b_zama', 'PN-B-ZAMA', 15000, 'The battle, drawn at Draa el Metnan as an illustration of a possible field (PWH-01; Morgan, 1 Dec 2026).')
gz('b_ebro', 'PN-B-EBRO', 12000, 'At sea off the mouth of the Ebro (Polybius 3.95.4-96.6; Livy 22.19-20).')
gz('b_baecula', 'PN-B-BAECULA', 5000, "Baecula: the hills east of Bailen, where Lazenby p. 141 puts Hasdrubal's hill (the town 'probably' Bailen). Morgan, 3 Dec 2026 (D-47); the names index was changed the same day. The other reading, the Cerro de las Albahacas by Santo Tome (55 km east, the battlefield archaeology of 2016), is the dagger (PWH-14).", named=False)
gz('b_ilipa', 'PN-B-ILIPA', 15000, 'The plain by Ilipa (Alcala del Rio), PWH-15, Open: the field is not located (Polybius 11.20.1; Livy 28.12.14-15 calls the town Silpia).', named=False)
gz('zama_town', 'PN-ZAMA', 40000, "Polybius's Zama, five days' march west of Carthage (15.5.3): which Zama is argued (Jama here; Lazenby p. 218: Seba Biar). PWH-01.", named=False)
gz('naraggara', 'PN-NARAGGARA', 40000, "Livy's Naraggara (30.29.9), Polybius's Margaron (15.5.14): PWH-02, PWH-03, both Open. Drawn at Sakiet Sidi Youssef with a wide circle; the battle playback's illustration lies 27 km east of it (Lazenby p. 219).", named=False)

# ---- the camps and marks of the four battles these sections lead to (the battle playbacks' own points)
pt('ts_cam_car', 43.1555, 12.199, 1500, "Hannibal's camp on the rise behind Torricella, as drawn in the battle (the opening rows of trasimene; a possible site)")
pt('ts_cam_rom', 43.194, 12.061, 1500, 'The Roman camp by the lake at the east foot of Monte Gualandro, as drawn in the battle (the opening rows of trasimene; a possible site)')
pt('cn_cam_car', 41.305, 16.105, 2000, "Hannibal's camp by the Aufidus, as the battle playback labels it (a possible site; Polybius 3.111-112)")
pt('cn_cam_rom', 41.32, 16.15, 2000, 'The larger Roman camp, as the battle playback labels it (row PW-CN-RGD; a possible site; Polybius 3.110.8-10)')
pt('sena_cam_rom', 43.71049, 13.21235, 3000, 'The Roman camps by Sena, as the battle playback labels them (Livy 27.46.4: place not known closer)', named=True)
pt('sena_cam_car', 43.716, 13.204, 3000, "Hasdrubal's camp, about 500 paces from Livius's (Livy 27.46.4); not located closer", named=True)
pt('me_bank', 43.80, 13.035, 3000, "Along the right bank of the Metauro below the field, where the battle playback opens with Hasdrubal's column (rows PW-ME06 to 09)")
pt('za_cam_rom', 36.13229, 8.64941, 3000, "Scipio's camp, as the battle playback labels it (an illustration: PWH-01)")
pt('za_cam_car', 36.13951, 8.71059, 3000, "Hannibal's camp, 30 stades from Scipio's (Polybius 15.6.2), as the battle playback labels it (an illustration: PWH-01)")

# ---- from Pleiades (new rows proposed for the names index where a town is an event's place)
pl('faesulae', 'PN-FAESULAE', 'Faesulae', 'Fiesole', 43.808183, 11.293772, 6000, '413124', 'Polybius 3.82.1: Hannibal left the country round Faesulae; Lazenby p. 61', named=True)
pl('narnia', 'PN-NARNIA', 'Narnia (Nequinum)', 'Narni', 42.518764, 12.515683, 5000, '413225', 'Polybius 3.88.8: Fabius met the army from Ariminum near Narnia (Livy 22.11.5: at Ocriculum, 12 km south); Lazenby p. 68', named=True)
pl('tibur', 'PN-TIBUR', 'Tibur', 'Tivoli', 41.963602, 12.79818, 5000, '423081', 'Livy 22.11.3, 22.12.1: the new legions gather at Tibur and Fabius comes there; Lazenby p. 68', named=True)
pl('praeneste', 'PN-PRAENESTE', 'Praeneste', 'Palestrina', 41.839484, 12.892308, 5000, '423013', 'Livy 22.12.2: by Praeneste and cross-roads to the Latin Way; Lazenby p. 68', named=True)
pl('luceria', 'PN-LUCERIA', 'Luceria', 'Lucera', 41.508648, 15.335475, 10000, '442640', "Polybius 3.88.5: Hannibal laid waste the country round Luceria (the land, not the town); Livy 23.48.3 and 24.14.1 put Gracchus's army at Luceria")
pl('luceria_r', 'PN-LUCERIA', 'Luceria', 'Lucera', 41.508648, 15.335475, 3000, '442640', 'Livy 23.48.3: Gracchus moved his legions from Cumae to Luceria; Livy 24.14.1; Lazenby pp. 97, 100', named=True)
pl('vibinum', 'PN-VIBINUM', 'Vibinum', 'Bovino', 41.251192, 15.341247, 6000, '442851', "Polybius 3.88.6: he camped near 'Vibo' (the manuscripts; usually read as Vibinum, to check in Walbank)", status='probable')
pl('aecae', 'PN-AECAE', 'Aecae', 'Troia', 41.361189, 15.308894, 5000, '442450', 'Polybius 3.88.9: Fabius camped near Aecae, 50 stades from the enemy (Livy 22.12.2: in the land of Arpi); Goldsworthy p. 193; Lazenby p. 68', named=True)
pt('aecae_offer', 41.335, 15.315, 5000, 'Before the Roman camp near Aecae, where Hannibal drew up and offered battle (Polybius 3.89.1); not located closer')
pl('arpi', 'PN-ARPI', 'Arpi (Argyrippa)', 'near Foggia', 41.475654, 15.555444, 3000, '442476', 'Livy 23.46.8: Hannibal wintered near Arpi; Livy 24.46-47: Fabius camped 500 paces off and took it; Lazenby pp. 97, 105', named=True)
pt('arpi_join', 41.46, 15.60, 20000, "Where the new consuls joined the army, three or four days' march from Cannae: Lazenby p. 76, 'perhaps near Arpi' (Polybius 3.108.2, 3.110.1)")
pl('telesia', 'PN-TELESIA', 'Telesia', 'near San Salvatore Telesino', 41.223454, 14.504175, 8000, '433147', "Livy 22.13.1: Telesia taken; Polybius 3.90.8 has an unwalled 'Venusia' in the manuscripts (Paton prints Telesia); Lazenby p. 69 doubts both", status='probable')
gz('beneventum_land', 'PN-BENEVENTUM', 15000, "Polybius 3.90.8: he overran the territory of Beneventum (the land, not the town).", named=False)
gz('beneventum', 'PN-BENEVENTUM', None, 'Livy 24.14.1-2: Gracchus entered Beneventum; 24.16.14: the army returned to it.', named=True)
pt('calor', 41.115, 14.83, 5000, "By the river Calor about three miles from Beneventum, where Hanno had camped (Livy 24.14.2); the side of the town is not given")
pt('benev_camp', 41.155, 14.79, 6000, "Hanno's supply camp on a height about three miles from Beneventum (Livy 25.13.4, 25.14); the side of the town is not given")
gz('falernus', 'PN-FALERNUS', 15000, 'Polybius 3.92.1: camp by the Volturnus (the manuscripts: Athyrnus) in the Falernian plain; Livy 22.13.9-14.1; Lazenby p. 69.', named=True)
pl('massicus', 'PN-MASSICUS', 'Massicus mons', 'Monte Massico', 41.166892, 13.919899, 8000, '432931', 'Livy 22.14.1: Fabius kept to the ridge of Mount Massicus; Lazenby p. 69', named=True)
pt('callicula', 41.33, 14.175, 10000, "The pass out of the Falernian plain (Polybius: by the hill Eribianus, 3.92.1, 10-11; Livy: Callicula, 22.15.4, 22.16.5): not fixed. Drawn where Lazenby p. 70 puts it as 'one plausible theory', by Pietravairano and the pass of Borgo S. Antonio (point of the modern village, to check against a gazetteer). PWH-53")
pt('allifae', 41.3287, 14.33329, 8000, "Livy 22.17.7: he camped in the land of Allifae (Alife; the point is Pleiades 983012055, the cryptoporticus at Alife, S186)", named=True)
pl('aesernia_via', 'PN-AESERNIA', 'Aesernia', 'Isernia', 41.596276, 14.232433, 10000, '432652', "Lazenby p. 71: round the north end of the Matese by Aesernia (his reading of Polybius's 'Mount Liburnus', 3.100.2); no source names the town", index=False)
pl('bovianum_via', 'PN-BOVIANUM', 'Bovianum', 'Boiano', 41.48673, 14.473913, 10000, '432725', 'Lazenby p. 71: back to Apulia by Bovianum; no source names the town', index=False)
pt('gerunium', 41.665, 15.145, 12000, "Gerunium, 200 stades from Luceria (Polybius 3.100.3): drawn where Lazenby p. 71 puts it, 'somewhere between Dragonara and Casalnuovo Monterotaro' (the middle of the two, to check against a gazetteer). Pleiades and the Barrington Atlas put 'Gereonium?' near Casacalenda (442599: 41.752, 14.890), 22 km west: a dagger. PWH-54", 'PN-GERUNIUM')
pt('larinum_camp', 41.76, 15.02, 12000, "The Roman camp in the land of Larinum, on a height called Calena (Polybius 3.101.3; Lazenby p. 71): not located")
pt('minucius_camp', 41.69, 15.12, 12000, "Minucius's own camp, about twelve stades from Fabius's (Polybius 3.103.8); Lazenby p. 72: perhaps the forward camp Hannibal had left. Not located: drawn about 2 km from the hill, toward Gerunium")
pt('b_minucius1', 41.70, 15.10, 12000, 'The hill between the camps that Minucius took (Polybius 3.101.4-102.11): not located')
pt('b_minucius2', 41.695, 15.11, 12000, 'The hill and the hollows round it where Minucius was ambushed (Polybius 3.104-105; Livy 22.28-29): not located')
pt('cn_50st', 41.36, 16.12, 5000, "The Roman camp 50 stades from the enemy (Polybius 3.110.1): Lazenby p. 77, 'probably a little east of Trinitapoli'")
pt('b_cn_skirmish', 41.34, 16.125, 5000, 'On the march toward the Aufidus, where Hannibal attacked the column (Polybius 3.110.5-7): not located')
pt('po_winter', 44.9885, 9.5498, 40000, 'Winter quarters among the Celts of the Po valley (Polybius 3.77.3, 3.78.2-5): not located. Drawn where the Trebia left him, with a wide circle')
gz('bononia_via', 'PN-BONONIA', 15000, 'Lazenby p. 60: down the Po to the neighbourhood of Bologna, then south; no source names the town.', named=False)
pt('porretta', 44.03, 10.93, 15000, "The crossing of the Apennines: no ancient source names the pass. Lazenby pp. 60-61: probably the road of today's SS64 from Bologna to Pistoia by the Porretta pass; Goldsworthy p. 184: probably the Porretta, perhaps the Collina. Drawn at the watershed on that road (to check against a gazetteer). PWH-51")
pt('marshes', 43.87, 11.10, 15000, 'The marshes of the flooded Arno (Polybius 3.78.6-79.12; Livy 22.2.2): Lazenby p. 61, probably between Pistoia and Faesulae')
pt('arretium_past', 43.40, 11.80, 10000, 'Past the Roman camp at Arretium, into the Val di Chiana (Polybius 3.82.1-2): the road is not given')
pt('cortona_road', 43.25, 11.95, 8000, 'Below Cortona, with the town and its hills on his left and the lake on his right (Polybius 3.82.9; Livy 22.4.1)', named=True)
pl('plestia', 'PN-PLESTINUS', 'Plestinus lacus', 'the plain of Colfiorito', 43.023575, 12.875864, 25000, '413265', "Appian, Hannibalic War 9-11: Centenius held the narrows by the Plestine marsh in Umbria; Lazenby p. 65 and n. 27: probably the 'Umbrian lake' near Assisi, 22 km west. Polybius 3.86.1-5 and Livy 22.8.1 give no place. PWH-112", status='disputed')
pt('umbria_via', 42.956, 12.703, 25000, "Through Umbria (Polybius 3.86.9): the road is not given. Livy's attack on Spoletium (22.9.1-2) is not followed (Lazenby p. 66)")
pt('picenum_coast', 43.17, 13.79, 40000, 'The Adriatic coast of Picenum, reached on the tenth day (Polybius 3.86.9-87.1; Livy 22.9.3): not located')
pt('hatria_land', 42.5802, 13.981081, 20000, 'The lands of the Praetutii and of Hadria (Polybius 3.88.3; Livy 22.9.5); the point is Hatria (Atri), Pleiades 413163 (S186)')
pt('frentani_land', 42.02, 14.72, 30000, 'The lands of the Marrucini and the Frentani (Polybius 3.88.3; Livy 22.9.5)')
pt('flaminia_via', 43.55, 12.65, 40000, "On the Flaminian Way between Ariminum and Umbria: Servilius was marching to join Flaminius when the battle at the lake was fought (Lazenby p. 65: possibly coming down the via Flaminia; Goldsworthy p. 190: hurrying to join, the horse sent on ahead). No source gives the place: drawn on the road about Cagli with a wide circle. PWH-122")
pt('ebro_shore', 40.71, 0.66, 12000, "On the shore by the mouth of the Ebro, where Hasdrubal's army stood while the fleets fought (Polybius 3.95.3, 3.96.2-3)")
pt('sag_camp', 39.70, -0.25, 8000, 'The camp about 40 stades from Saguntum, by the temple of Aphrodite (Polybius 3.97.6): not located')
gz('dertosa_x', 'PN-DERTOSA', 15000, 'The crossing of the Ebro (Polybius 3.97.5): the place is not given; drawn by Dertosa.', named=False)
gz('spain_coast', 'PN-CARTHAGO-NOVA', 150000, 'The coast of Spain from the Ebro to New Carthage and across to Ebusus, raided by the Roman fleet (Livy 22.20.3-10): an anchor for a callout, not a place.', named=False)
gz('pisae', 'PN-PISAE', None, 'Polybius 3.96.9: the Carthaginian fleet touched at Pisae.', named=True)
pl('hippo_regius', 'PN-HIPPO-REGIUS', 'Hippo Regius', 'Annaba', 36.882539, 7.750146, 5000, '305090', "Livy 29.3.7: Laelius reached 'Hippo Regius' by night and plundered the country (which Hippo is meant is argued; not gone into)", named=True, status='probable')

# ================================================================ 2c1  pw2-to-trasimene: spring to June 217
S = '2c1'
ev(S, 'PWE-64', 'event', 'The consuls take post: Flaminius at Arretium, Servilius at Ariminum', (217, 3, 15), (217, 5, 31), (217, 4, 10), 'season', 'arretium',
   'Polybius 3.77.1-2; Livy 21.63.1, 22.2.1; Goldsworthy p. 182; Lazenby pp. 61-62', f'{PL}; {GOLD}; {LAZ}', season='spring 217',
   callout='The new consuls guard the two roads south: Flaminius at Arretium (Arezzo) in Etruria, Servilius at Ariminum (Rimini) on the Adriatic.')
ev(S, 'PWE-65', 'event', 'Over the Apennines and through the marshes of the Arno', (217, 4, 15), (217, 6, 10), (217, 5, 26), 'season', 'marshes',
   'Polybius 3.78.6-79.12; Livy 22.2 (p. 96); Goldsworthy p. 184; Lazenby pp. 60-61', f'{PL}; {LIVY}; {GOLD}; {LAZ}', dagger='†', hyp='PWH-51; PWH-121', season='spring 217',
   callout='Hannibal crosses the Apennines and takes the short way, through the flooded marshes of the Arno: four days and three nights in water. He loses most of his pack animals and the sight of one eye.')
ev(S, 'PWE-66', 'event', 'Past Flaminius, laying the country waste', (217, 5, 15), (217, 6, 25), (217, 6, 18), 'month', 'cortona_road',
   'Polybius 3.80.1-82.10; Livy 22.3-4.1 (pp. 97-98); Lazenby p. 62', f'{PL}; {LIVY}; {LAZ}', season='June 217',
   callout='From near Faesulae Hannibal marches past the consul at Arretium and burns the country to draw him on. Flaminius follows without waiting for Servilius. The road runs below Cortona toward Lake Trasimene.')
ev(S, 'B9-2c1', 'marker', 'Lake Trasimene', (217, 6, 1), (217, 6, 30), (217, 6, 21), 'month', 'b_trasimene', 'Polybius 3.83-85; Livy 22.4-7; Goldsworthy pp. 184-190; Lazenby pp. 62-65', f'{PL}; {GOLD}; {LAZ}',
   result='CAR', dagger='†', hyp='PWH-05', season='June 217', callout='')
tr(S, 'T2c1-HA', 'CAR', "Hannibal's army", 'Hannibal', 'infantry', '50,000+ at the lake (Morgan, 3 Dec 2026; Kromayer about 50,000, Lazenby p. 65 well over 60,000)', [
    ((217, 3, 1), 'po_winter', '', None, 'Winter among the Celts of the Po valley (Polybius 3.77.3)'),
    ((217, 5, 12), 'bononia_via', '', 'land', 'Down the Po valley, then south (Lazenby p. 60)'),
    ((217, 5, 19), 'porretta', '', 'land', 'Over the Apennines, probably by the Porretta pass'),
    ((217, 5, 26), 'marshes', 'PWE-65', 'land', 'Four days and three nights through the flooded marshes (Livy 22.2.7; Lazenby p. 61; Goldsworthy p. 184 has three days and nights)'),
    ((217, 5, 30), 'faesulae', '', 'land', 'Rests near Faesulae (Polybius 3.82.1)'),
    ((217, 6, 14), 'arretium_past', '', 'land', 'Past the Roman camp at Arretium'),
    ((217, 6, 18), 'cortona_road', 'PWE-66', 'land', 'Cortona on the left, the lake on the right'),
    ((217, 6, 20), 'ts_cam_car', 'B9-2c1', 'land', 'Camp on the rise at the far end of the shore road, the evening before')])
tr(S, 'T2c1-FL', 'ROM', "Flaminius's army", 'C. Flaminius, consul', 'infantry', 'about 25,000 (Lazenby p. 61, from Livy 22.7.2-4)', [
    ((217, 3, 15), 'ariminum', '', None, 'Takes over the army at Ariminum (Livy 21.63.1; Lazenby p. 62)'),
    ((217, 4, 10), 'arretium', 'PWE-64', 'land', 'In camp at Arretium (Polybius 3.77.1)'),
    ((217, 6, 19), 'cortona_road', '', 'land', 'Follows a day behind', {'inferred': True}),
    ((217, 6, 20), 'ts_cam_rom', 'B9-2c1', 'land', 'Camps by the lake at the foot of Monte Gualandro, the evening before')])
tr(S, 'T2c1-SE', 'ROM', "Servilius's army", 'Cn. Servilius Geminus, consul', 'infantry', 'a consular army, with no fewer than 4,000 horse (Polybius 3.86.3)', [
    ((217, 4, 20), 'ariminum', '', None, 'At Ariminum, on the Adriatic road (Polybius 3.77.2)')])
leg(S, 'L1', 'Spring 217: the Apennines and the marshes', (217, 3, 1), (217, 5, 31), 'Spring 217. Two new consuls bar the roads into the peninsula; Hannibal leaves the Po valley.')
leg(S, 'L2', 'June 217: past Flaminius to the lake', (217, 6, 1), (217, 6, 21), 'June 217: Hannibal marches past the consul at Arretium and draws him after him.')

# ================================================================ 2c2  pw2-italy-217-216: June 217 to 2 August 216
S = '2c2'
ev(S, 'PWP-00a-2c2', 'control', 'Gerunium at the start', *Y(217), (217, 6, 22), 'year', 'gerunium', 'Polybius 3.100.1-4 (a town of Apulia on the Roman side until Hannibal took it); Lazenby p. 71', f'{POLY}; {LAZ}', control=('Gerunium', 'ROM', 'opening state'))
ev(S, 'PWP-00b-2c2', 'control', 'Cannae at the start', *Y(217), (217, 6, 22), 'year', 'cannae', 'Polybius 3.107.2-3 (a Roman store); Lazenby p. 76 (the Roman supply base)', f'{POLY}; {LAZ}', control=('Cannae', 'ROM', 'opening state'))
ev(S, 'PWC-30', 'clash', "Centenius's four thousand horse destroyed", (217, 6, 22), (217, 7, 10), (217, 6, 26), 'month', 'plestia',
   'Polybius 3.86.1-5; Livy 22.8.1 (p. 102); Appian, Hannibalic War 9-11; Goldsworthy p. 190; Lazenby pp. 65-66', f'{PL}; {LIVY}; {APP}; {GOLD}; {LAZ}', result='CAR', dagger='†', hyp='PWH-112', season='June 217',
   callout="Servilius has sent his 4,000 horse ahead under Centenius. Maharbal, with the spearmen and part of the cavalry, kills half and takes the rest next day. Polybius and Livy give no place; Appian puts it by the Plestine marsh in Umbria.")
ev(S, 'PWE-67', 'event', 'Fabius made dictator', (217, 6, 25), (217, 7, 20), (217, 7, 1), 'month', 'roma', 'Polybius 3.86.7, 3.87.6-9; Livy 22.8.5-7 (p. 103); Lazenby p. 67', f'{PL}; {LIVY}; {LAZ}',
   drawn=False, season='summer 217', callout='At Rome Quintus Fabius Maximus is made dictator, with Marcus Minucius as his Master of Horse.')
ev(S, 'PWE-68', 'event', 'To the Adriatic in ten days, then down the coast into Apulia', (217, 6, 25), (217, 8, 10), (217, 7, 5), 'season', 'picenum_coast',
   'Polybius 3.86.8-88.6; Livy 22.9.1-5 (p. 103); Goldsworthy p. 192; Lazenby pp. 66-68', f'{PL}; {LIVY}; {GOLD}; {LAZ}', dagger='†', season='summer 217',
   callout="Through Umbria and Picenum Hannibal reaches the Adriatic on the tenth day, rests and re-arms his Africans with Roman weapons, then marches down the coast into Apulia. Livy's attack on Spoletium is not followed.")
ev(S, 'PWE-69', 'event', 'Fabius camps near Aecae and refuses battle', (217, 7, 15), (217, 8, 31), (217, 8, 6), 'season', 'aecae',
   'Polybius 3.88.7-89.9; Livy 22.12 (p. 107); Goldsworthy p. 193; Lazenby p. 68', f'{PL}; {LIVY}; {GOLD}; {LAZ}', dagger='†', season='summer 217',
   callout='Fabius, with four legions, camps near Aecae (Troia) about six miles from Hannibal (Livy: by Arpi). Hannibal offers battle; Fabius keeps to the hills and follows.')
ev(S, 'PWE-70', 'event', 'Through Samnium into the Falernian plain', (217, 8, 1), (217, 9, 20), (217, 8, 16), 'season', 'falernus',
   'Polybius 3.90.7-92.7; Livy 22.13-14 (pp. 108-110); Goldsworthy pp. 193-194; Lazenby p. 69', f'{PL}; {LIVY}; {GOLD}; {LAZ}', dagger='†', season='summer 217',
   callout="Hannibal crosses into Samnium, overruns the land of Beneventum, takes an unwalled town (Livy's Telesia) and comes down into the Falernian plain, the richest land of Rome's own. Fabius watches from Mount Massicus.")
ev(S, 'PWC-31', 'clash', 'The pass out of the Falernian plain: the oxen with burning faggots', (217, 8, 10), (217, 10, 15), (217, 8, 24), 'season', 'callicula',
   'Polybius 3.92.8-94.6; Livy 22.15-18 (pp. 111-114); Goldsworthy p. 194; Lazenby pp. 70-71', f'{PL}; {LIVY}; {GOLD}; {LAZ}', result='CAR', dagger='†', hyp='PWH-53', season='late summer 217',
   callout="Fabius blocks the pass with 4,000 men. By night Hannibal drives 2,000 oxen with burning faggots on their horns at a saddle beside it; the guard runs to the lights, and the army walks through the pass. About 1,000 Romans are killed at dawn.")
ev(S, 'PWP-28', 'control', 'Gerunium taken for winter quarters', (217, 8, 20), (217, 10, 31), (217, 9, 3), 'season', 'gerunium',
   'Polybius 3.100.1-8; Livy 22.18.7 (p. 114); Goldsworthy p. 195; Lazenby p. 71', f'{PL}; {LIVY}; {GOLD}; {LAZ}', dagger='†', hyp='PWH-54', season='autumn 217',
   control=('Gerunium', 'CAR', 'taken and kept as a granary (Polybius: stormed; Livy: found empty)'),
   callout='Hannibal takes Gerunium in Apulia, 200 stades from Luceria, keeps its houses as granaries and camps before it for the winter. The Roman army camps in the land of Larinum.')
ev(S, 'PWC-32', 'clash', "Minucius's success before Gerunium", (217, 9, 10), (217, 11, 30), (217, 10, 10), 'season', 'b_minucius1',
   'Polybius 3.101-102; Livy 22.24 (pp. 121-122); Goldsworthy p. 195; Lazenby p. 71; Hoyos Companion p. 301', f'{PL}; {LIVY}; {GOLD}; {LAZ}; {HOY}', result='ROM', season='autumn 217',
   callout='With Fabius away at Rome, Minucius takes a hill between the camps, cuts up the foragers and presses Hannibal back to Gerunium. Rome makes him the equal of the dictator.')
ev(S, 'PWC-33', 'clash', 'Minucius ambushed, and saved by Fabius', (217, 10, 1), (217, 12, 31), (217, 11, 5), 'season', 'b_minucius2',
   'Polybius 3.104-105; Livy 22.28-29 (pp. 126-128); Goldsworthy pp. 195-196; Lazenby pp. 72-73; Hoyos Companion p. 301', f'{PL}; {LIVY}; {GOLD}; {LAZ}; {HOY}', result='CAR', season='autumn 217',
   callout='Hannibal hides men in the hollows round another hill and draws Minucius onto it. His half of the army is breaking when Fabius brings up the other half; Hannibal draws off. Minucius puts himself back under Fabius.')
ev(S, 'PWC-34', 'clash', 'The mouth of the Ebro: the fleets', (217, 5, 15), (217, 8, 31), (217, 7, 10), 'season', 'b_ebro',
   'Polybius 3.95-96.6; Livy 22.19-20.2 (pp. 115-116); Lazenby pp. 126-127', f'{PL}; {LIVY}; {LAZ}', result='ROM', season='summer 217',
   callout="Off the mouth of the Ebro Gnaeus Scipio's 35 ships meet Hamilcar's 40, with Hasdrubal's army drawn up on the shore. The Carthaginian crews run their ships aground and flee to the army: six ships are lost in the fighting and 25 of the 40 are taken in all.")
ev(S, 'PWE-71', 'event', 'Roman raids down the Spanish coast', (217, 6, 1), (217, 10, 31), (217, 8, 10), 'season', 'spain_coast', 'Livy 22.20.3-21.8 (pp. 116-117); Lazenby p. 127', f'{LOEB}; {LIVY}; {LAZ}',
   drawn=False, season='summer 217', callout='The Roman fleet raids Onusa, the land round New Carthage, Longuntica and the island of Ebusus (Ibiza). Livy alone tells it.')
ev(S, 'PWE-72', 'event', 'A Carthaginian fleet off Pisae', (217, 6, 1), (217, 10, 31), (217, 7, 20), 'season', 'pisae', 'Polybius 3.96.8-14; Lazenby pp. 60, 68 (Livy 22.11.6-7 has a Punic fleet taking supply ships off Cosa, and does not name Pisae)', f'{PL}; {LAZ}',
   drawn=False, season='summer 217', callout='Seventy Carthaginian ships touch at Sardinia and Pisae, hoping to meet Hannibal. Servilius chases them off with 120 ships and raids the African coast.')
ev(S, 'PWE-73', 'event', 'The Scipios cross the Ebro and camp by Saguntum', (217, 8, 1), (217, 12, 31), (217, 10, 20), 'season', 'sag_camp',
   'Polybius 3.97; Livy 22.22.1-3 (p. 118); Lazenby pp. 127-128', f'{PL}; {LIVY}; {LAZ}', season='autumn 217',
   callout='Publius Scipio joins his brother with 20 ships (Livy: 30, and 8,000 men). For the first time the Romans cross the Ebro, and camp about 40 stades from Saguntum.')
ev(S, 'PWE-74', 'event', 'Abelux and the Spanish hostages', (217, 8, 1), (217, 12, 31), (217, 11, 1), 'season', 'saguntum', 'Polybius 3.98-99; Livy 22.22.4-21 (pp. 118-119); Lazenby p. 128', f'{PL}; {LIVY}; {LAZ}',
   drawn=False, season='autumn 217', callout='A Spaniard, Abelux, tricks the Carthaginian commander at Saguntum into handing him the hostages of the Spanish peoples, and gives them to the Scipios to send home.')
ev(S, 'PWP-29', 'control', 'The citadel of Cannae and the Roman stores seized', (216, 5, 15), (216, 7, 15), (216, 6, 15), 'season', 'cannae',
   'Polybius 3.107.1-5; Goldsworthy p. 200; Lazenby p. 76 (Livy 22.43.9, p. 143, has only the camp by the village of Cannae)', f'{PL}; {LIVY}; {GOLD}; {LAZ}', season='early summer 216',
   control=('Cannae', 'CAR', 'the citadel and the stores seized'),
   callout='When the crops are ripe enough to live on, Hannibal leaves Gerunium and seizes the citadel of Cannae, where the Romans keep the grain of the country round Canusium.')
ev(S, 'PWE-75', 'event', 'The consuls come up with eight legions', (216, 7, 1), (216, 8, 1), (216, 7, 28), 'month', 'cn_50st',
   'Polybius 3.107.6-110.1; Goldsworthy pp. 198-201; Lazenby pp. 75-77 (Livy 22.40.5-6 differs: the consuls join at Gerunium, before Hannibal moves to Cannae; both books prefer Polybius); Livy 22.44.1 (p. 144) for the camps', f'{PL}; {LIVY}; {GOLD}; {LAZ}', dagger='†', hyp='PWH-67', season='late July 216',
   callout='Paullus and Varro join the army with the new levies: eight legions, the largest army Rome has fielded. In two days they camp 50 stades from the enemy.')
ev(S, 'PWC-35', 'clash', "Varro's day: the column attacked on the march", (216, 7, 15), (216, 8, 1), (216, 7, 29), 'month', 'b_cn_skirmish',
   'Polybius 3.110.4-7; Goldsworthy p. 202; Lazenby p. 77 (Livy 22.41.1-3 has a different fight, a foraging clash by Gerunium on Paullus\'s day)', f'{PL}; {GOLD}; {LAZ}', result='ROM', season='late July 216',
   callout="On Varro's day of command the army moves on. Hannibal's horse and light troops attack the column; the legions hold them, and the Romans have the better of it by nightfall.")
ev(S, 'PWE-76', 'event', 'Two Roman camps on the Aufidus', (216, 7, 15), (216, 8, 1), (216, 7, 30), 'month', 'cn_cam_rom',
   'Polybius 3.110.8-11; Livy 22.44.1-3 (p. 144); Goldsworthy p. 202; Lazenby p. 77', f'{PL}; {LIVY}; {GOLD}; {LAZ}', dagger='†', hyp='PWH-04; PWH-66', season='late July 216',
   callout='Paullus camps on the river with two thirds of the army and puts the other third across it in a smaller camp, to cover his foragers and threaten the enemy\'s.')
ev(S, 'B5-2c2', 'marker', 'Cannae', (216, 8, 1), (216, 8, 3), (216, 8, 2), 'day', 'b_cannae', 'Polybius 3.110-117; Livy 22.44-49; Goldsworthy pp. 200-214; Lazenby pp. 77-85', f'{PL}; {GOLD}; {LAZ}',
   result='CAR', dagger='†', hyp='PWH-04', callout='')
HA_SIZE = '40,000 foot and 10,000 horse at Cannae (Polybius 3.114.5)'
tr(S, 'T2c2-HA', 'CAR', "Hannibal's army", 'Hannibal', 'infantry', HA_SIZE, [
    ((217, 6, 22), 'ts_field', '', None, 'After the battle by the lake'),
    ((217, 6, 28), 'umbria_via', '', 'land', 'Through Umbria'),
    ((217, 7, 5), 'picenum_coast', 'PWE-68', 'land', 'The Adriatic, on the tenth day; rest'),
    ((217, 7, 22), 'hatria_land', '', 'land', 'The lands of the Praetutii and of Hadria'),
    ((217, 7, 27), 'frentani_land', '', 'land', 'The Marrucini and the Frentani'),
    ((217, 7, 31), 'luceria', '', 'land', 'Into Apulia: the country round Luceria laid waste'),
    ((217, 8, 3), 'vibinum', '', 'land', "Camp near 'Vibo' (Polybius 3.88.6)"),
    ((217, 8, 6), 'aecae_offer', 'PWE-69', 'land', 'Offers battle before the Roman camp'),
    ((217, 8, 11), 'beneventum_land', '', 'land', 'Over the Apennines into Samnium'),
    ((217, 8, 13), 'telesia', '', 'land', 'An unwalled town taken (Telesia in Livy)'),
    ((217, 8, 16), 'falernus', 'PWE-70', 'land', 'The Falernian plain: camp by the Volturnus'),
    ((217, 8, 24), 'callicula', 'PWC-31', 'land', 'Out by the pass, behind the oxen'),
    ((217, 8, 26), 'allifae', '', 'land', 'Camp in the land of Allifae (Livy 22.17.7)'),
    ((217, 8, 29), 'aesernia_via', '', 'land', 'Round the Matese (Lazenby p. 71, reading Polybius 3.100.2; Livy 22.18.6-7 has a feint toward Rome through the Paeligni instead)'),
    ((217, 8, 31), 'bovianum_via', '', 'land', 'By Bovianum (Lazenby p. 71)'),
    ((217, 9, 3), 'gerunium', 'PWP-28', 'land', 'Gerunium taken; winter quarters'),
    ((217, 10, 10), 'b_minucius1', 'PWC-32', 'land', 'The forward camp and the hill, lost to Minucius'),
    ((217, 10, 14), 'gerunium', '', 'land', 'Back to Gerunium'),
    ((217, 11, 5), 'b_minucius2', 'PWC-33', 'land', 'The ambush round the hill'),
    ((217, 11, 8), 'gerunium', '', 'land', 'Winter at Gerunium'),
    ((216, 6, 15), 'cannae', 'PWP-29', 'land', 'The citadel of Cannae seized', {'inferred': False}),
    ((216, 6, 20), 'cn_cam_car', '', 'land', 'Camp by the Aufidus'),
    ((216, 7, 29), 'b_cn_skirmish', 'PWC-35', 'land', 'Horse and light troops attack the Roman column'),
    ((216, 7, 30), 'cn_cam_car', '', 'land', 'Back in camp'),
    ((216, 8, 2), 'cn_cam_car', 'B5-2c2', 'land', 'Cannae')])
tr(S, 'T2c2-MA', 'CAR', "Maharbal's detachment", 'Maharbal', 'cavalry', 'the spearmen and part of the cavalry (Polybius 3.86.4)', [
    ((217, 6, 23), 'ts_field', '', None, 'Sent from the lake against the Roman horse'),
    ((217, 6, 26), 'plestia', 'PWC-30', 'land', 'Half killed at the first charge; the rest surrender next day')])
tr(S, 'T2c2-CE', 'ROM', "Centenius's horse", 'C. Centenius', 'cavalry', '4,000 horse (Polybius 3.86.3)', [
    ((217, 6, 16), 'ariminum', '', None, 'Sent ahead by Servilius (Polybius 3.86.3)'),
    ((217, 6, 26), 'plestia', 'PWC-30', 'land', 'Destroyed')])
tr(S, 'T2c2-RO', 'ROM', "The Roman army in the field", "Servilius; from July 217 the dictator Fabius, with Minucius in command in his absence; in the winter of 217/216 the proconsuls Servilius and Atilius Regulus; in 216 the consuls Paullus and Varro", 'infantry',
   'four legions and allies under Fabius, at least 40,000 (Goldsworthy p. 193); eight legions in 216 (Polybius 3.107.9)', [
    ((217, 6, 16), 'ariminum', '', None, "Servilius's army at Ariminum"),
    ((217, 6, 22), 'flaminia_via', '', 'land', 'On the Flaminian Way, marching to join Flaminius, when the news of the lake reaches him; he falls back (Lazenby p. 65; Goldsworthy pp. 190-191). Morgan, 3 Dec 2026 (D-53 f)', {'inferred': True}),
    ((217, 7, 8), 'narnia', '', 'land', 'Fabius takes it over near Narnia (Polybius 3.88.8)'),
    ((217, 7, 14), 'tibur', '', 'land', 'By Tibur, where the new legions gather (Livy 22.12.1)'),
    ((217, 7, 17), 'praeneste', '', 'land', 'Praeneste and the Latin Way (Livy 22.12.2)'),
    ((217, 8, 5), 'aecae', 'PWE-69', 'land', 'Camp near Aecae, 50 stades from Hannibal'),
    ((217, 8, 18), 'massicus', '', 'land', 'On Mount Massicus, above the plain'),
    ((217, 8, 24), 'callicula', 'PWC-31', 'land', 'On the hill by the pass; 4,000 men in the pass itself'),
    ((217, 9, 6), 'larinum_camp', '', 'land', 'In the land of Larinum, at Calena, facing Gerunium. Polybius 3.94.8-10 and 3.101.1-3: Minucius brings the army here, Fabius having gone to Rome (Lazenby p. 71 thinks him probably right); Livy 22.18.8 has Fabius still with it'),
    ((217, 10, 10), 'b_minucius1', 'PWC-32', 'land', 'Minucius, in command while Fabius is at Rome, takes the hill'),
    ((217, 10, 20), 'b_minucius1', '', 'land', 'Fabius returns; the army, now camped by the hill Minucius took (Polybius 3.102.10-11), is divided'),
    ((217, 11, 5), 'b_minucius2', 'PWC-33', 'land', 'Fabius brings his half up and saves Minucius'),
    ((217, 11, 8), 'b_minucius1', '', 'land', 'One camp again, before Gerunium, for the winter (Polybius 3.105.10-11); the proconsuls Servilius and Atilius take over (Polybius 3.106.2; Livy 22.32.1)'),
    ((216, 7, 26), 'arpi_join', '', 'land', 'Follows Hannibal south; the new consuls join'),
    ((216, 7, 28), 'cn_50st', 'PWE-75', 'land', 'Camp 50 stades from the enemy'),
    ((216, 7, 29), 'b_cn_skirmish', 'PWC-35', 'land', "Varro's day: attacked on the march"),
    ((216, 7, 30), 'cn_cam_rom', 'PWE-76', 'land', 'The larger camp; a third of the army across the river'),
    ((216, 8, 2), 'cn_cam_rom', 'B5-2c2', 'land', 'Cannae')])
tr(S, 'T2c2-MI', 'ROM', "Minucius's half of the army", 'M. Minucius Rufus, Master of Horse', 'infantry', 'half of the army (Polybius 3.103.7-8)', [
    ((217, 10, 25), 'minucius_camp', '', None, 'A camp of his own, about twelve stades from Fabius'),
    ((217, 11, 5), 'b_minucius2', 'PWC-33', 'land', 'Drawn onto the hill and ambushed')])
tr(S, 'T2c2-GS', 'ROM', "Gnaeus Scipio's fleet and army", 'Cn. Cornelius Scipio; from autumn 217 with his brother Publius', 'naval', '35 ships (Polybius 3.95.5)', [
    ((217, 6, 25), 'tarraco', '', None, 'Tarraco (Polybius 3.95.4-5)'),
    ((217, 7, 10), 'b_ebro', 'PWC-34', 'sea', 'Two days down the coast: the fleets meet off the Ebro'),
    ((217, 7, 20), 'tarraco', '', 'sea', 'Back with 25 prizes', {'inferred': True}),
    ((217, 10, 10), 'dertosa_x', '', 'land', 'With Publius, over the Ebro'),
    ((217, 10, 20), 'sag_camp', 'PWE-73', 'land', 'Camp 40 stades from Saguntum')])
tr(S, 'T2c2-HF', 'CAR', "Hamilcar's fleet", 'Hamilcar (Polybius 3.95.2; Livy 22.19.3 calls him Himilco)', 'naval', '40 decked ships (Polybius 3.95.2)', [
    ((217, 6, 22), 'ncarthage', '', None, 'New Carthage (Polybius 3.95.2)'),
    ((217, 7, 10), 'b_ebro', 'PWC-34', 'sea', 'Beaten off the Ebro; the crews flee ashore')])
tr(S, 'T2c2-HD', 'CAR', "Hasdrubal's army in Spain", 'Hasdrubal Barca', 'infantry', 'no figure in the sources read', [
    ((217, 6, 22), 'ncarthage', '', None, 'New Carthage'),
    ((217, 7, 10), 'ebro_shore', 'PWC-34', 'land', 'On the shore beside the fleet'),
    ((217, 9, 1), 'ncarthage', '', 'land', 'Falls back', {'inferred': True})])
leg(S, 'L1', 'June and July 217: after the lake', (217, 6, 22), (217, 7, 31), 'After the lake: no Roman army stands between Hannibal and Rome, but he turns east, to the Adriatic.')
leg(S, 'L2', 'August 217: Fabius, Samnium and the Falernian plain', (217, 8, 1), (217, 9, 5), 'Rome names a dictator, Fabius, who follows Hannibal and will not fight him.')
leg(S, 'L3', 'Autumn 217 to spring 216: Gerunium, and Spain', (217, 9, 6), (216, 5, 31), 'Hannibal winters at Gerunium in Apulia; in Spain the Scipios cross the Ebro.')
leg(S, 'L4', 'Summer 216: to Cannae', (216, 6, 1), (216, 8, 2), 'Summer 216: Hannibal seizes the Roman stores at Cannae, and Rome sends both consuls with eight legions.')

# ================================================================ places for 2e and 2f (Italy, Sicily, Spain)
pl('compsa', 'PN-COMPSA', 'Compsa', 'Conza della Campania', 40.870455, 15.330481, 3000, '442550', 'Livy 23.1.1-3: Compsa was handed over to Hannibal after Cannae; Lazenby p. 89', named=True)
gz('neapolis_land', 'PN-NEAPOLIS', 12000, 'Livy 23.1.5-10: he came down toward Neapolis and did not attack it; Lazenby p. 89.', named=False)
gz('capua_ravage', 'PN-CAPUA', 8000, "Livy 23.46.9-10: Fabius moved his camp nearer Capua and laid its land waste.", named=False)
gz('capua_lines', 'PN-CAPUA', 4000, 'Before Capua: the three camps and the double line of ditch and rampart (Livy 25.22.7-9, 25.22.16, 26.1.2).', named=True)
gz('tifata', 'PN-TIFATA', 4000, "Hannibal's camp on Mount Tifata above Capua (Livy 23.36.1, 24.12.3, 26.5.4).", named=True)
pl('suessula', 'PN-SUESSULA', 'Suessula', 'near Acerra (Cancello)', 40.99008, 14.398617, 4000, '433133', "Livy 23.39.8, 23.46.9, 24.17.2, 24.46.1, 25.22.7: the Roman camp above Suessula (the 'Claudian Camp'); Lazenby pp. 97, 100", named=True)
pl('petelia', 'PN-PETELIA', 'Petelia', 'Strongoli', 39.266064, 17.05108, 3000, '452403', 'Polybius 7.1.3; Livy 23.20.4-10, 23.30.1-5; Lazenby p. 95', named=True)
pl('croton', 'PN-CROTON', 'Croton', 'Crotone', 39.08116, 17.12796, 3000, '452317', 'Livy 24.2-3 (taken by the Bruttians), 29.36.4 and 30.19.11 (Hannibal fights in its territory), 30.20.6 (the temple of Juno Lacinia, before he sails); Lazenby pp. 96, 215', named=True)
pt('bruttium_pt', 38.95, 16.55, 60000, "In Bruttium (Livy 23.46.8, 24.20.2: Hanno sent back, and withdrawing, 'into the land of the Bruttii'): no town is named")
pt('lucania_pt', 40.45, 15.85, 60000, "In Lucania (Livy 24.20.1, 24.44.9, 25.1.5: Gracchus's province): no town is named")
pt('b_centenius', 40.40, 15.70, 60000, 'In Lucania, where Hannibal had halted after following Appius Claudius (Livy 25.19.6-17): no place is given')
pt('b_gracchus', 40.55, 15.75, 60000, "Where Gracchus was killed: 'the Old Plains' in Lucania, not located (Livy 25.16.5-24); another account put it by the Calor near Beneventum (Livy 25.17.1-3; Lazenby p. 113). PWH-113")
pl('herdonea', 'PN-HERDONEA', 'Herdonea (Herdoniae)', 'Ordona', 41.310441, 15.622395, 5000, '442613', 'Livy 25.21.1 (212) and 27.1.3-4 (210): the Roman army in camp near Herdonea; Lazenby pp. 114, 171; Goldsworthy p. 236', named=True)
pl('salapia', 'PN-SALAPIA', 'Salapia', 'near Trinitapoli (by the Salpi lagoon)', 41.39857, 15.95987, 3000, '442758', 'Livy 24.20.15, 24.47.10 (Hannibal winters there), 26.38.6-14 (betrayed to Marcellus); Lazenby pp. 102, 170', named=True)
pl('metapontum', 'PN-METAPONTUM', 'Metapontum', 'Metaponto', 40.383641, 16.824332, 3000, '442658', 'Livy 25.15.5-7, 27.1.14, 27.16.11-16, 27.42.16; Lazenby pp. 112, 185', named=True)
pl('thurii', 'PN-THURII', 'Thurii', 'Sibari', 39.717328, 16.494262, 3000, '452457', 'Livy 25.15.7-17, 27.1.14; Lazenby p. 112', named=True)
pt('tarentum_near', 40.50, 17.22, 6000, 'Before Tarentum: camp about a mile from the walls (Livy 24.20.11); Polybius 8.24-34', named=True)
pt('tarentum_5mi', 40.52, 17.18, 8000, 'Five miles from Tarentum, where he halted on hearing it was lost (Livy 27.16.10-11); the side of the town is not given', named=True)
pl('leontini', 'PN-LEONTINI', 'Leontini', 'Lentini', 37.285478, 14.998115, 3000, '462279', 'Livy 24.30.1: Marcellus stormed Leontini at the first assault; Lazenby p. 104', named=True)
pl('murgantia', 'PN-MURGANTIA', 'Murgantia (Morgantina)', 'Serra Orlando, near Aidone', 37.428845, 14.476982, 3000, '462372', 'Livy 24.36.10; Lazenby p. 108: plausibly the site at Serra Orlando', named=True, status='probable')
pt('syr_camp', 37.052, 15.262, 4000, 'The Roman camp by the Olympieum, a mile and a half from Syracuse (Livy 24.33.3)', named=True)
pt('anapus_camp', 37.05, 15.16, 8000, "Himilco's camp by the river Anapus, about eight miles from Syracuse (Livy 24.36.1-2); not located closer", named=True)
pt('syr_marsh', 37.05, 15.25, 5000, 'The low ground by the Great Harbour, where the plague destroyed the Carthaginian army (Livy 25.26.7-15)', named=True)
gz('cumae', 'PN-CUMAE', None, "Livy 23.48.3: Gracchus's legions at Cumae before they moved to Luceria.", named=True)
pt('caudium_land', 41.06255, 14.636762, 12000, 'The land round Caudium, laid waste by Fabius (Livy 24.20.3-5); the point is Caudium (Montesarchio), Pleiades 432773 (S186)', named=True)
pt('ibera', 40.79, 0.53, 15000, "Near Ibera, a town on the south bank of the Ebro by its mouth (Livy 23.28.9-12; Lazenby p. 128; Goldsworthy p. 250): the field is not located. Drawn across the river from Dertosa")
pt('upper_baetis', 38.0, -3.2, 60000, "The Scipios' advance to 'Amtorgis', where the armies divided (Livy 25.32.9): not located (Lazenby p. 130). Drawn on the upper Baetis with a wide circle. PWH-56")
pt('castulo_area', 38.03647, -3.62398, 40000, "Where Publius Scipio fell: not located. Lazenby p. 130: perhaps as far as Castulo (Appian, Iberica 16); drawn at Castulo with a wide circle (Pleiades 265855, S186). PWH-56")
pt('castulo_w', 37.9, -4.3, 60000, "Mago and Hasdrubal son of Gisgo, about five days' march from the Romans (Livy 25.32.4-6): not located")
pl('ilorci', 'PN-ILORCI', 'Ilorci', 'Lorqui (if it is Ilorci)', 38.081834, -1.254941, 20000, '265927', "Where Gnaeus Scipio fell: Pliny, Natural History 3.9 (not read), as Lazenby p. 131 cites and places it, 'plausibly' at Lorqui north of Murcia. Livy 25.35-36 names no place. PWH-56", status='disputed')
pt('ebro_n', 41.0, 0.9, 30000, 'North of the Ebro, where Marcius and Fonteius fortified a camp (Livy 25.37.5-7): not located')
pt('anio_camp', 41.922, 12.548, 4000, "Hannibal's camp by the Anio, three miles from Rome (Livy 26.10.3; Polybius 9.5.9: 40 stades, after he had crossed the river, so on the Rome side): not located closer; drawn on the south bank between today's Ponte Nomentano and Ponte Mammolo", named=True)
pt('anio_ford', 41.920, 12.567, 5000, "The crossing of the Anio where the Romans fell on his rear (Polybius 9.7.2-5): not located; drawn on the river by today's Ponte Mammolo")
gz('rhegium_land', 'PN-RHEGIUM', 10000, 'Polybius 9.7.10 and Livy 26.12.2: he came down on Rhegium so fast that he took many of its people in the fields.', named=True)
pl('sulmo', 'PN-SULMO', 'Sulmo', 'Sulmona', 42.046817, 13.925673, 10000, '433134', "Coelius's route, in Livy 26.11.10-11: by the Paeligni and Sulmo; Lazenby p. 122", index=False)
pl('alba', 'PN-ALBA-FUCENS', 'Alba Fucens', 'Albe', 42.079904, 13.411179, 10000, '413005', "Coelius's route (Livy 26.11.11): by Alba and the Marsi; Lazenby p. 122", index=False)
pl('amiternum', 'PN-AMITERNUM', 'Amiternum', 'San Vittorino', 42.400467, 13.306221, 10000, '413013', "Coelius's route (Livy 26.11.11); Lazenby p. 122", index=False)
pl('reate', 'PN-REATE', 'Reate', 'Rieti', 42.403067, 12.861183, 10000, '413283', "Coelius's route (Livy 26.11.11); Lazenby p. 122", index=False)
pl('eretum', 'PN-ERETUM', 'Eretum', 'near Monterotondo', 42.101134, 12.626047, 8000, '413121', "Coelius's route (Livy 26.11.11); the grove of Feronia, which all agree he plundered, lies 4 km off (Livy 26.11.8-9); Lazenby p. 122", index=False)
pt('samnium_via', 41.45, 14.40, 30000, "'Through Samnium' (Polybius 9.5.8): the road is not given")
pl('numistro', 'PN-NUMISTRO', 'Numistro', 'Muro Lucano (probably)', 40.753046, 15.486234, 4000, '442693', 'Livy 27.2.4: Marcellus camped by Numistro in sight of Hannibal; Lazenby p. 171: Muro Lucano', named=True, status='probable')
pt('venusia_land', 40.99, 15.85, 10000, 'Near Venusia, where Marcellus overtook him (Livy 27.2.11) and where both stood in 207 (Livy 27.42.14-16)', named=True)
pt('samnium_mm', 41.25, 14.90, 50000, 'Marmoreae and Meles in Samnium, stormed by Marcellus (Livy 27.1.1-2): not located')
pt('canusium_field', 41.20, 16.03, 15000, 'Near Canusium, in open country where Marcellus overtook him (Livy 27.12.7-10): not located')
pl('caulonia', 'PN-CAULONIA', 'Caulonia', 'Monasterace Marina', 38.447335, 16.579371, 3000, '452352', 'Livy 27.12.6, 27.15.8, 27.16.9: besieged from Rhegium, relieved by Hannibal; Lazenby pp. 175-176', named=True)
pl('manduria', 'PN-MANDURIA', 'Manduria', 'Manduria', 40.397704, 17.636381, 3000, '442644', 'Livy 27.15.4: Fabius took Manduria by storm on his way to Tarentum', named=True)
gz('lacinium', 'PN-LACINIUM', 8000, 'Livy 27.25.12: Hannibal was reported at the Lacinian promontory.', named=True)
pt('venusia_bantia', 40.915, 15.92, 12000, 'Between Venusia and Bantia, where the consuls joined and were ambushed on a wooded hill between the camps (Livy 27.25.13-14, 27.26-27; Polybius 10.32; Lazenby p. 178): not located closer')
pt('locri_siege', 38.23, 16.25, 4000, 'Before Locri (Livy 27.25.11, 27.28.13-17)', 'PN-LOCRI', named=True)
pl('grumentum', 'PN-GRUMENTUM', 'Grumentum', 'Grumento Nova', 40.285193, 15.906914, 4000, '442603', "Livy 23.37.10 (215: Sempronius Longus fought Hanno at Grumentum; Lazenby p. 96) and 27.41.3-42.8 (207: Hannibal's camp by the walls of Grumentum, Nero's 1,500 paces off; Lazenby p. 185)", named=True)
pt('canusium_cam', 41.21, 16.05, 8000, "The camps near Canusium, Hannibal's and Nero's (Livy 27.42.16-17, 27.43.4; Goldsworthy p. 240): not located closer", named=True)
gz('larinum_via', 'PN-LARINUM', 15000, "Nero's road: supplies ordered through the land of Larinum (Livy 27.43.10); the towns on the line are inferred.", named=False)
pt('marrucini_via', 42.3446529, 14.1659738, 20000, "Nero's road: the land of the Marrucini (Livy 27.43.10); the point is Teate (Chieti), Pleiades 413333 (S186)")
pt('praetutii_via', 42.661254, 13.698507, 20000, "Nero's road: the land of the Praetutii (Livy 27.43.10); the point is Interamnia (Teramo), Pleiades 413179 (S186)")
pt('carpetania', 40.0, -3.9, 80000, 'Hasdrubal Barca among the Carpetani in the winter of 210/209 (Polybius 10.7.5; Lazenby p. 134); no place is given')
pt('gaul_winter', 45.7, 3.1, 150000, "Hasdrubal's winter in Gaul; he came through the Arverni (Livy 27.36.1-4, 27.39.6): no place is given")
pt('ebro_mouth', 40.78, 0.56, 12000, 'The mouth of the Ebro, where Scipio gathered fleet and army (Polybius 10.9.6-7; Lazenby p. 135)', named=True)
pl('puteoli', 'PN-PUTEOLI', 'Puteoli', 'Pozzuoli', 40.825838, 14.121741, 3000, '432815', 'Livy 26.17.2: Nero embarked his troops at Puteoli', named=True, index=False)

# ================================================================ 2e  pw2-the-long-war: autumn 216 to 211 (an orientation: years)
S = '2e'
def op(i, name, key, side, src, sids, why='opening state'): ev(S, i, 'control', name + ' at the start', *Y(216), (216, 8, 3), 'year', key, src, sids, control=(name, side, why))
op('PWP-00a-2e', 'Capua', 'capua', 'ROM', 'Livy 23.2-7; Polybius 7.1.1-2', PL)
op('PWP-00b-2e', 'Casilinum', 'casilinum', 'ROM', 'Livy 23.17.7-12 (a garrison of Praenestines and Perusians)', LOEB)
op('PWP-00c-2e', 'Petelia', 'petelia', 'ROM', 'Livy 23.20.4-10; Polybius 7.1.3', PL)
op('PWP-00d-2e', 'Locri', 'locri', 'ROM', 'Livy 23.30.8, 24.1', LOEB)
op('PWP-00e-2e', 'Syracuse', 'syracuse', 'ROM', 'Polybius 7.2-8; Livy 24.4.1 (Hiero, an ally of Rome, to 215)', PL, "opening state: Hiero's kingdom, Rome's ally")
op('PWP-00f-2e', 'Leontini', 'leontini', 'ROM', "Livy 24.7.1-2, 24.29-30 (a town of Hiero's kingdom)", LOEB, "opening state: a town of Hiero's kingdom")
op('PWP-00g-2e', 'Agrigentum', 'agrigentum', 'ROM', 'Livy 24.35.5 (Roman until Himilco took it)', LOEB)
op('PWP-00h-2e', 'Murgantia', 'murgantia', 'ROM', 'Livy 24.36.10 (a Roman store with a garrison)', LOEB)
op('PWP-00i-2e', 'Arpi', 'arpi', 'CAR', 'Livy 22.61.11; Polybius 3.118.3 (went over after Cannae)', PL, 'opening state: went over to Hannibal after Cannae')
op('PWP-00j-2e', 'Tarentum', 'tarentum', 'ROM', 'Polybius 8.24.1-3; Livy 24.13.1-5', PL)
op('PWP-00k-2e', 'Metapontum', 'metapontum', 'ROM', 'Livy 25.15.5-6 (a Roman garrison until 212)', LOEB)
op('PWP-00l-2e', 'Thurii', 'thurii', 'ROM', 'Livy 25.15.7-17', LOEB)
op('PWP-00m-2e', 'Croton', 'croton', 'ROM', "Livy 23.30.6-7, 24.2-3 (a Greek city on Rome's side until the Bruttians took it); Lazenby p. 88", f'{LOEB}; {LAZ}')
op('PWP-00n-2e', 'Saguntum', 'saguntum', 'CAR', 'Polybius 3.17; Livy 21.14-15, 24.42.9 (Carthaginian since Hannibal took it in 219)', PL, 'opening state: Carthaginian since 219')
ev(S, 'PWP-30', 'control', 'Capua goes over to Hannibal', (216, 8, 15), (216, 12, 31), (216, 9, 20), 'season', 'capua',
   'Polybius 7.1.1-2; Livy 23.2-10 (pp. 170-180); Goldsworthy pp. 222-224; Lazenby pp. 89-90; Hoyos Companion p. 305', f'{PL}; {LIVY}; {GOLD}; {LAZ}; {HOY}', season='autumn 216',
   control=('Capua', 'CAR', 'went over by treaty'), callout='After Cannae much of the south changes sides. Capua, the second city of Italy, makes a treaty with Hannibal and admits him.')
ev(S, 'PWC-36', 'clash', 'Nola: Marcellus beats off Hannibal', (216, 9, 1), (216, 12, 31), (216, 10, 5), 'season', 'nola',
   'Livy 23.14.5-16.16 (pp. 183-187); Lazenby pp. 90-92; Hoyos Companion p. 301', f'{LOEB}; {LIVY}; {LAZ}; {HOY}', result='ROM', dagger='†', season='autumn 216',
   callout="At Nola the praetor Marcellus sallies from three gates and drives Hannibal off. Livy doubts his own sources' figures; it was the first check since Cannae.")
ev(S, 'PWP-31', 'control', 'Casilinum starved into surrender', (216, 11, 1), (215, 4, 30), (215, 3, 1), 'season', 'casilinum',
   'Livy 23.17.7-19.18 (pp. 187-192); Goldsworthy p. 225; Lazenby pp. 92-93', f'{LOEB}; {LIVY}; {GOLD}; {LAZ}', dagger='†', season='late winter 216/215',
   control=('Casilinum', 'CAR', 'surrendered for a ransom after a winter of blockade'),
   callout='Casilinum, on the Volturnus, holds out through the winter with a garrison of Praenestines and Perusians, fed by jars and nuts floated down the river. At the end of winter it surrenders for a ransom.')
ev(S, 'PWP-32', 'control', 'Petelia falls after eleven months', *Y(215), (215, 6, 15), 'year', 'petelia',
   'Polybius 7.1.3; Livy 23.30.1-5 (p. 205); Lazenby p. 95', f'{PL}; {LIVY}; {LAZ}', control=('Petelia', 'CAR', 'starved out after a siege of eleven months'),
   callout='Petelia, the one Bruttian town that stayed with Rome, is starved out after eleven months.')
ev(S, 'PWP-33', 'control', 'Locri goes over', *Y(215), (215, 7, 1), 'year', 'locri',
   'Livy 23.30.8, 23.41.12 (pp. 205, 219); Lazenby pp. 95-96 (Livy 24.1.1, pp. 229-231, tells it again and brings Hanno to Locri only after Nola)', f'{LOEB}; {LIVY}; {LAZ}', control=('Locri', 'CAR', 'went over to the Bruttians and Carthaginians'),
   callout="Locri goes over, and with it and Croton most of the toe of Italy; Rhegium stays Roman.")
ev(S, 'PWE-77', 'event', 'Bomilcar lands men, elephants and supplies at Locri', *Y(215), (215, 7, 25), 'year', 'locri',
   'Livy 23.41.10-12 (p. 219); Lazenby p. 98; Goldsworthy p. 238 (215; at p. 226 he gives 214)', f'{LOEB}; {LIVY}; {LAZ}; {GOLD}', dagger='†', hyp='PWH-114',
   callout='Bomilcar brings soldiers, elephants and supplies from Carthage to Locri: the only reinforcement to reach Hannibal by sea in the whole war.')
ev(S, 'PWC-74', 'clash', 'Grumentum (215): Sempronius Longus beats Hanno', *Y(215), (215, 6, 20), 'year', 'grumentum',
   'Livy 23.37.10-11; Lazenby p. 96; Hoyos Companion p. 302', f'{LOEB}; {LAZ}; {HOY}', result='ROM', dagger='†',
   callout="At Grumentum in Lucania Sempronius Longus, the consul beaten at the Trebia in 218, beats Hanno, who falls back among the Bruttians. Livy gives over 2,000 enemy dead and 41 standards taken. He alone tells it, and Lazenby adds 'if Livy is right'; Goldsworthy does not mention it.")
ev(S, 'PWP-58', 'control', 'Croton taken by the Bruttians', *Y(215), (215, 8, 25), 'year', 'croton',
   'Livy 23.30.6-7, 24.2-3; Lazenby pp. 88, 96; Goldsworthy p. 223', f'{LOEB}; {LAZ}; {GOLD}', control=('Croton', 'CAR', 'taken by the Bruttians; the citadel given up, its people moved to Locri'),
   callout="The Bruttians, Hannibal's allies, take the half-empty Greek city of Croton. Its nobles hold the citadel for a time, then agree to leave for Locri.")
ev(S, 'PWC-37', 'clash', 'Ibera, by the Ebro: the Scipios beat Hasdrubal', (216, 9, 1), (215, 8, 31), (215, 4, 1), 'season', 'ibera',
   'Livy 23.28.7-29.17 (pp. 202-204); Goldsworthy p. 250; Lazenby p. 128; Hoyos Companion p. 322', f'{LOEB}; {LIVY}; {GOLD}; {LAZ}; {HOY}', result='ROM', dagger='†', season='spring 215',
   callout='Hasdrubal, ordered to Italy, meets the Scipios near Ibera on the Ebro. His Spanish centre gives way and his army is destroyed: no second army will leave Spain for Italy for seven years.')
ev(S, 'PWC-38', 'clash', 'Nola again: Marcellus beats Hannibal in the open', *Y(215), (215, 8, 10), 'year', 'nola',
   'Livy 23.44.3-46.7 (pp. 223-225); Lazenby p. 97; Hoyos Companion p. 301', f'{LOEB}; {LIVY}; {LAZ}; {HOY}', result='ROM', dagger='†',
   callout='A year later Hannibal, joined by Hanno from Bruttium, tries Nola again. Marcellus fights him in the plain and drives him to his camp; Livy gives 5,000 Carthaginian dead. Hannibal goes to winter near Arpi.')
ev(S, 'PWE-78', 'event', 'A treaty with Philip of Macedon; Hiero of Syracuse dies', *Y(215), (215, 9, 1), 'year', 'syracuse',
   'Polybius 7.9; Livy 23.33-34, 24.4 (pp. 208-210, 233); Goldsworthy pp. 255-256, 261', f'{PL}; {LIVY}; {GOLD}', drawn=False,
   callout="Hannibal and Philip V of Macedon swear a treaty, which the Romans capture with its bearers. At Syracuse old king Hiero, Rome's ally for fifty years, dies; his grandson Hieronymus turns to Carthage.")
ev(S, 'PWC-39', 'clash', 'The Calor, by Beneventum: Gracchus and the slave volunteers beat Hanno', *Y(214), (214, 6, 15), 'year', 'calor',
   'Livy 24.14-16 (pp. 247-250); Goldsworthy p. 226; Lazenby p. 102; Hoyos Companion p. 302', f'{LOEB}; {LIVY}; {GOLD}; {LAZ}; {HOY}', result='ROM',
   callout="By the Calor, three miles from Beneventum, Gracchus's two legions of slave volunteers, promised their freedom, destroy Hanno's 17,000 Bruttians and Lucanians and 1,200 horse; fewer than 2,000 escape.")
ev(S, 'PWC-73', 'clash', 'Nola a third time: Marcellus and Hannibal', *Y(214), (214, 6, 28), 'year', 'nola',
   'Livy 24.13.8-11, 24.17.1-8; Lazenby pp. 101-102; Goldsworthy p. 230; Hoyos Companion p. 301', f'{LOEB}; {LAZ}; {GOLD}; {HOY}', result='ROM', dagger='†',
   callout="Called in by the commons of Nola, Hannibal tries the town a third time. Marcellus, now consul, comes from Cales by Suessula and fights him; Nero's cavalry, sent round by night, never arrive. Livy gives 2,000 Carthaginian dead. On the third night Hannibal leaves for Tarentum.")
ev(S, 'PWP-34', 'control', 'Casilinum retaken by Fabius and Marcellus', *Y(214), (214, 7, 20), 'year', 'casilinum',
   'Livy 24.19 (pp. 253-254); Goldsworthy p. 228; Lazenby p. 102; Hoyos Companion p. 303', f'{LOEB}; {LIVY}; {GOLD}; {LAZ}; {HOY}', control=('Casilinum', 'ROM', 'retaken by the two consuls'),
   callout='The consuls Fabius and Marcellus besiege Casilinum together. While its Campanians are asking Fabius for terms, Marcellus seizes a gate and takes the town.')
ev(S, 'PWP-35', 'control', 'Syracuse turns to Carthage', *Y(214), (214, 10, 5), 'year', 'syracuse',
   'Polybius 7.2-8; Livy 24.21-32 (pp. 256-270); Goldsworthy pp. 261-263; Lazenby pp. 103-106; Hoyos Companion pp. 327-328', f'{PL}; {LIVY}; {GOLD}; {LAZ}; {HOY}',
   control=('Syracuse', 'CAR', "taken over by Hannibal's agents Hippocrates and Epicydes"),
   callout="Hieronymus is murdered at Leontini. After months of faction Hannibal's agents, the brothers Hippocrates and Epicydes, raise the soldiers and seize Syracuse.")
ev(S, 'PWP-36', 'control', 'Leontini stormed by Marcellus', *Y(214), (214, 9, 20), 'year', 'leontini',
   'Livy 24.29.1-30.1 (pp. 266-267); Lazenby p. 104; Hoyos Companion p. 328', f'{LOEB}; {LIVY}; {LAZ}; {HOY}', control=('Leontini', 'ROM', 'stormed at the first assault'),
   callout='Marcellus, now in Sicily, storms Leontini at the first assault after Hippocrates and Epicydes raid Roman posts from it.')
ev(S, 'PWC-40', 'clash', 'Syracuse assaulted by land and sea; the engines of Archimedes', (214, 9, 1), (213, 12, 31), (213, 4, 1), 'year', 'syracuse',
   'Polybius 8.3-7; Livy 24.33.9-34.16 (pp. 272-273); Goldsworthy pp. 263-264; Lazenby pp. 106-107', f'{PL}; {LIVY}; {GOLD}; {LAZ}', result='CAR', dagger='†',
   callout="Marcellus attacks the sea wall of Achradina with 60 quinqueremes and Appius the Hexapylon by land. Archimedes's engines break both assaults, and the Romans settle to a blockade. Livy tells it under 214.")
ev(S, 'PWE-79', 'event', 'Himilco lands at Heraclea Minoa', *Y(213), (213, 5, 20), 'year', 'heraclea_minoa',
   'Livy 24.35.3-5 (p. 274); Goldsworthy p. 264; Lazenby p. 107', f'{LOEB}; {LIVY}; {GOLD}; {LAZ}',
   callout='Carthage sends Himilco to Sicily with 25,000 foot, 3,000 horse and 12 elephants; he lands at Heraclea Minoa.')
ev(S, 'PWP-37', 'control', 'Agrigentum taken by Himilco', *Y(213), (213, 6, 10), 'year', 'agrigentum',
   'Livy 24.35.5 (p. 274); Lazenby p. 107', f'{LOEB}; {LIVY}; {LAZ}', control=('Agrigentum', 'CAR', 'taken within days of the landing'),
   callout='Within days Himilco has Agrigentum, before Marcellus can reach it.')
ev(S, 'PWP-38', 'control', 'Murgantia betrays its Roman garrison', *Y(213), (213, 8, 1), 'year', 'murgantia',
   'Livy 24.36.10 (p. 276); Lazenby p. 108', f'{LOEB}; {LIVY}; {LAZ}', control=('Murgantia', 'CAR', 'betrayed with its garrison and stores'),
   callout='Murgantia, a Roman store, hands its garrison to Himilco; other towns follow.')
ev(S, 'PWP-39', 'control', 'Arpi retaken by the younger Fabius', *Y(213), (213, 6, 1), 'year', 'arpi',
   'Livy 24.45-47.11 (pp. 285-288); Lazenby p. 105; Goldsworthy p. 228 (who puts it near the end of Fabius\'s year of office, which reads as the father, in the winter of 214/213); Hoyos Companion p. 310', f'{LOEB}; {LIVY}; {GOLD}; {LAZ}; {HOY}', dagger='†', hyp='PWH-118', control=('Arpi', 'ROM', 'entered by night in the rain; its people changed sides in the streets'),
   callout="The consul Fabius, the dictator's son, gets 600 picked men over the wall of Arpi in a night of rain. In the streets the townsmen change sides; the garrison's thousand Spaniards come over and the rest are let go.")
ev(S, 'PWP-40', 'control', 'Tarentum betrayed to Hannibal by night', (213, 11, 1), (212, 5, 31), (212, 2, 15), 'season', 'tarentum',
   'Polybius 8.24-34; Livy 25.7.10-11.20 (pp. 303-309); Goldsworthy pp. 229-232; Lazenby pp. 110-112; Hoyos Companion p. 300', f'{PL}; {LIVY}; {GOLD}; {LAZ}; {HOY}', dagger='†', hyp='PWH-116', season='winter 213/212',
   control=('Tarentum', 'CAR', 'betrayed by night; the Roman garrison held the citadel to the end'),
   callout="Young nobles of Tarentum let Hannibal in by night through two gates. The Roman garrison keeps the citadel, which commands the harbour mouth, and holds it until the city is retaken.")
ev(S, 'PWP-41', 'control', 'Metapontum goes over', *Y(212), (212, 6, 25), 'year', 'metapontum',
   'Livy 25.15.5-7 (p. 314); Lazenby p. 112; Hoyos Companion p. 313', f'{LOEB}; {LIVY}; {LAZ}; {HOY}', control=('Metapontum', 'CAR', 'went over when its garrison left for Tarentum'), callout='Metapontum goes over as soon as its Roman garrison leaves to hold the citadel of Tarentum.')
ev(S, 'PWP-41b', 'control', 'Thurii goes over', *Y(212), (212, 7, 10), 'year', 'thurii',
   'Livy 25.15.7-17 (pp. 314-315); Lazenby p. 112', f'{LOEB}; {LIVY}; {LAZ}', control=('Thurii', 'CAR', 'betrayed to Hanno and Mago'), callout='Thurii follows: the whole coast of the instep is Carthaginian.')
ev(S, 'PWC-41', 'clash', "Beneventum: Hanno's supply camp stormed", *Y(212), (212, 5, 15), 'year', 'benev_camp',
   'Livy 25.13-14 (pp. 311-313); Lazenby pp. 112-113; Hoyos Companion p. 306', f'{LOEB}; {LIVY}; {LAZ}; {HOY}', result='ROM',
   callout="Hanno gathers grain for Capua in a camp near Beneventum. The consul Fulvius marches by night from Bovianum and storms it; the Capuans' carts are taken with it.")
ev(S, 'PWC-42', 'clash', 'Gracchus killed in an ambush', *Y(212), (212, 6, 1), 'year', 'b_gracchus',
   'Livy 25.16-17 (pp. 316-319); Lazenby p. 113; Goldsworthy p. 395', f'{LOEB}; {LIVY}; {LAZ}; {GOLD}', result='CAR', dagger='†', hyp='PWH-113',
   callout="Gracchus is betrayed by a Lucanian guest-friend and killed in an ambush: at 'the Old Plains' in Lucania in most accounts, by the Calor in another. His slave volunteers disband.")
ev(S, 'PWC-75', 'clash', 'Lucania: the centurion Centenius destroyed', *Y(212), (212, 7, 10), 'year', 'b_centenius',
   'Livy 25.19.6-17; Lazenby p. 113; Goldsworthy p. 233; Hoyos Companion p. 301', f'{LOEB}; {LAZ}; {GOLD}; {HOY}', result='CAR', dagger='†',
   callout="A former chief centurion, Marcus Centenius Paenula, talks the Senate into giving him 8,000 men, gathers volunteers on the road and meets Hannibal in Lucania. He is killed and his force destroyed; barely a thousand escape. Livy has it nearly 16,000 strong; Goldsworthy gives 8,000, and Lazenby finds the details of Livy's story scarcely credible.")
ev(S, 'PWP-57', 'control', 'Saguntum retaken by the Scipios', (214, 1, 1), (211, 12, 31), (212, 9, 1), 'year', 'saguntum',
   'Livy 24.42.9-11; Lazenby pp. 109, 129', f'{LOEB}; {LAZ}', dagger='†', hyp='PWH-117', control=('Saguntum', 'ROM', 'the Carthaginian garrison driven out; the town given back to its people'),
   callout="The Scipios drive the Carthaginian garrison out of Saguntum, the town the war began over, and give it back to its surviving people. Livy tells it under 214 but says it was the eighth year since the town fell, which points to 212 or 211 (Lazenby). Shown about 212.")
ev(S, 'PWC-43', 'clash', "Herdonea: the praetor Fulvius's army destroyed", *Y(212), (212, 8, 1), 'year', 'herdonea',
   'Livy 25.20.6-21.10 (pp. 322-324); Goldsworthy p. 236; Lazenby p. 114; Hoyos Companion pp. 300-301', f'{LOEB}; {LIVY}; {GOLD}; {LAZ}; {HOY}', result='CAR', dagger='†',
   callout="Near Herdonea Hannibal hides 3,000 light troops in farms and woods and 2,000 horse on the roads, then attacks. Of the praetor Fulvius's 18,000 men about 2,000 escape. Some scholars think it a double of the battle of 210; Lazenby and Goldsworthy keep both.")
ev(S, 'PWE-80', 'event', 'The siege lines round Capua are closed', (212, 8, 1), (211, 3, 15), (212, 10, 1), 'season', 'capua_lines',
   'Polybius 9.3.1-4.6; Livy 25.22.5-16, 26.1.2-4 (pp. 325-326, 356); Goldsworthy pp. 233-234; Lazenby p. 114', f'{PL}; {LIVY}; {GOLD}; {LAZ}', season='autumn 212',
   callout='Three Roman armies, six legions, camp round Capua and dig a double ditch and rampart round it. The consuls are told not to leave until it falls.')
ev(S, 'PWP-42', 'control', 'Syracuse falls', (212, 6, 1), (212, 12, 31), (212, 10, 1), 'season', 'syracuse',
   'Polybius 8.37; Livy 25.23-31 (pp. 327-338); Goldsworthy pp. 265-267; Lazenby pp. 115-119; Hoyos Companion p. 303', f'{PL}; {LIVY}; {GOLD}; {LAZ}; {HOY}', dagger='†', season='autumn 212',
   control=('Syracuse', 'ROM', 'Epipolae climbed during a festival; the Island betrayed; Achradina surrendered'),
   callout="During a festival of Artemis the Romans climb the wall of Epipolae. Plague destroys Himilco's relieving army in the marshes; Bomilcar's fleet turns away; the Island is betrayed and Achradina surrenders. Archimedes is killed in the sack.")
ev(S, 'PWC-44', 'clash', 'Publius Scipio killed', (212, 1, 1), (211, 12, 31), (211, 5, 25), 'year', 'castulo_area',
   'Livy 25.32-34 (pp. 338-342); Appian, Iberica 16; Goldsworthy pp. 251-252; Lazenby pp. 129-130', f'{LOEB}; {LIVY}; {APP}; {GOLD}; {LAZ}', result='CAR', dagger='†', hyp='PWH-56',
   callout="The Scipios divide their army against three Carthaginian armies. Publius, beset by Masinissa's Numidians, marches by night against Indibilis and is caught between them all and killed. Livy puts it in 212; Goldsworthy and Lazenby in 211.")
ev(S, 'PWC-45', 'clash', 'Gnaeus Scipio killed', (212, 1, 1), (211, 12, 31), (211, 6, 20), 'year', 'ilorci',
   'Livy 25.35-36 (pp. 342-345); Goldsworthy pp. 252-253; Lazenby pp. 130-131; Hoyos Companion p. 322', f'{LOEB}; {LIVY}; {GOLD}; {LAZ}; {HOY}', result='CAR', dagger='†', hyp='PWH-56',
   callout="Twenty-nine days later Gnaeus, deserted by his Celtiberians and overtaken on a bare hill, is killed with most of his men. Rome keeps only the coast north of the Ebro.")
ev(S, 'PWE-81', 'event', 'Marcius rallies the survivors north of the Ebro', (212, 1, 1), (211, 12, 31), (211, 7, 15), 'year', 'ebro_n',
   'Livy 25.37-39 (pp. 345-350); Goldsworthy p. 253; Lazenby pp. 131-132; Hoyos Companion p. 322', f'{LOEB}; {LIVY}; {GOLD}; {LAZ}; {HOY}', drawn=False, dagger='†',
   callout="A Roman knight, Lucius Marcius, is chosen general by the survivors and holds a camp north of the Ebro. Livy's sources gave him two captured camps and up to 37,000 enemy dead; Goldsworthy and Lazenby think the victories much exaggerated.")
ev(S, 'PWC-46', 'clash', 'Hannibal attacks the lines at Capua and is held', *Y(211), (211, 4, 15), 'year', 'capua_lines',
   'Polybius 9.3-4; Livy 26.5-6 (pp. 361-363); Goldsworthy p. 234; Lazenby pp. 120-121; Hoyos Companion pp. 300-301', f'{PL}; {LIVY}; {GOLD}; {LAZ}; {HOY}', result='ROM',
   callout='Hannibal comes down from Tifata and attacks the Roman lines from outside while the Capuans sally from within. The lines hold.')
ev(S, 'PWE-82', 'event', 'The march on Rome', *Y(211), (211, 5, 18), 'year', 'anio_camp',
   'Polybius 9.5-7; Livy 26.7-11 (pp. 363-369); Goldsworthy pp. 221, 235; Lazenby pp. 121-123', f'{PL}; {LIVY}; {GOLD}; {LAZ}', dagger='†', hyp='PWH-55',
   callout="To draw the legions off Capua Hannibal marches on Rome and camps by the Anio three miles from the walls. Rome does not recall the army; in Livy storms stop a battle on two days. He rides up to the Colline Gate and goes.")
ev(S, 'PWC-47', 'clash', "At the Anio: Hannibal's rear caught at the crossing", *Y(211), (211, 5, 22), 'year', 'anio_ford',
   'Polybius 9.7.2-5; Lazenby p. 122; Hoyos Companion p. 301', f'{POLY}; {LAZ}; {HOY}', result='ROM', dagger='†',
   callout="As he withdraws the consul Sulpicius breaks the bridges and falls on his rear at the river, taking back much of the booty. Polybius alone tells it; a few days later Hannibal turns at night and mauls his pursuers' camp.")
ev(S, 'PWE-83', 'event', 'Hannibal turns south to Rhegium', *Y(211), (211, 7, 1), 'year', 'rhegium_land',
   'Polybius 9.7.7-10; Livy 26.12.1-2 (p. 369); Lazenby p. 122; Goldsworthy p. 235 (back to Bruttium; he does not name Rhegium)', f'{PL}; {LIVY}; {GOLD}; {LAZ}',
   callout='Leaving Capua to its fate, he marches the length of the south and falls on Rhegium so fast that he all but takes it.')
ev(S, 'PWP-43', 'control', 'Capua surrenders', *Y(211), (211, 9, 1), 'year', 'capua',
   'Livy 26.12-16 (pp. 369-376); Goldsworthy pp. 234-235; Lazenby pp. 123-124; Hoyos Companion p. 309', f'{LOEB}; {LIVY}; {GOLD}; {LAZ}; {HOY}', control=('Capua', 'ROM', 'surrendered; its senators executed, its land made Roman'),
   callout='Capua opens its gates. Vibius Virrius and some 27 senators take poison first; the proconsul Fulvius has 53 others beheaded. The city is left standing with no government of its own.')

tr(S, 'T2e-HA', 'CAR', "Hannibal's army", 'Hannibal', 'infantry', HA_SIZE, [
    ((216, 8, 3), 'cn_cam_car', '', None, 'After Cannae'),
    ((216, 8, 22), 'compsa', '', 'land', 'Compsa handed over (Livy 23.1.1-3)'),
    ((216, 9, 8), 'neapolis_land', '', 'land', 'Toward Neapolis; no attack'),
    ((216, 9, 20), 'capua', 'PWP-30', 'land', 'Enters Capua'),
    ((216, 10, 5), 'nola', 'PWC-36', 'land', 'Beaten off from Nola'),
    ((216, 11, 5), 'casilinum', '', 'land', 'A first attempt on Casilinum fails (Livy 23.18.1-9)'),
    ((216, 11, 20), 'capua', '', 'land', 'Winter at Capua (Livy 23.18.10)'),
    ((215, 3, 1), 'casilinum', 'PWP-31', 'land', 'Casilinum surrenders'),
    ((215, 5, 1), 'tifata', '', 'land', 'Camp on Mount Tifata'),
    ((215, 8, 10), 'nola', 'PWC-38', 'land', 'Beaten before Nola a second time'),
    ((215, 11, 1), 'arpi', '', 'land', 'Winter near Arpi (Livy 23.46.8)'),
    ((214, 4, 15), 'tifata', '', 'land', 'Back to Tifata (Livy 24.12.3)'),
    ((214, 6, 28), 'nola', 'PWC-73', 'land', 'Nola a third time (Livy 24.17.1-8); on the third night he leaves for Tarentum'),
    ((214, 8, 15), 'tarentum_near', '', 'land', 'Before Tarentum: no gate opens (Livy 24.20.9-15)'),
    ((214, 11, 1), 'salapia', '', 'land', 'Winter at Salapia (Livy 24.20.15)'),
    ((212, 2, 15), 'tarentum', 'PWP-40', 'land', 'Tarentum betrayed'),
    ((212, 3, 5), 'tarentum_near', '', 'land', "In camp by Tarentum while the citadel is walled off (Polybius 8.32-34 puts the camp about 40 stades off, on the Galaesus). He then winters three days' march away, at a camp no source places (Polybius 8.34.13; Lazenby p. 111): not drawn", {'inferred': True}),
    ((212, 6, 15), 'tifata', '', 'land', 'To the neighbourhood of Capua: a cavalry fight before the town (Livy 25.19.1-5)', {'inferred': True}),
    ((212, 7, 10), 'b_centenius', 'PWC-75', 'land', 'Into Lucania after Appius Claudius; destroys Centenius (Livy 25.19.6-17)'),
    ((212, 8, 1), 'herdonea', 'PWC-43', 'land', 'Herdonea'),
    ((212, 9, 15), 'tarentum_near', '', 'land', 'To Tarentum, then toward Brundisium (Livy 25.22.14)'),
    ((211, 4, 15), 'capua_lines', 'PWC-46', 'land', 'Attacks the siege lines'),
    ((211, 4, 25), 'samnium_via', '', 'land', 'Through Samnium (Polybius 9.5.8)'),
    ((211, 5, 3), 'sulmo', '', 'land', "By the Paeligni (Coelius's route)"),
    ((211, 5, 7), 'alba', '', 'land', 'Alba and the Marsi'),
    ((211, 5, 11), 'amiternum', '', 'land', 'Amiternum'),
    ((211, 5, 14), 'reate', '', 'land', 'Reate'),
    ((211, 5, 17), 'eretum', '', 'land', 'Eretum; the grove of Feronia plundered'),
    ((211, 5, 18), 'anio_camp', 'PWE-82', 'land', 'Camp by the Anio, three miles from Rome'),
    ((211, 5, 22), 'anio_ford', 'PWC-47', 'land', 'The rear caught at the river'),
    ((211, 7, 1), 'rhegium_land', 'PWE-83', 'land', 'Down on Rhegium')])
tr(S, 'T2e-HN', 'CAR', "Hanno's army in Bruttium", 'Hanno', 'infantry', '17,000 foot, mostly Bruttians and Lucanians, and 1,200 horse in 214 (Livy 24.15.2)', [
    ((215, 6, 20), 'grumentum', 'PWC-74', None, 'Beaten at Grumentum by Sempronius Longus and driven back among the Bruttians (Livy 23.37.10-11)'),
    ((215, 7, 1), 'locri', 'PWP-33', 'land', 'In Bruttium: Locri comes over (Livy 23.30.8; in 24.1.1 Hanno himself reaches Locri only after Nola)', {'inferred': True}),
    ((215, 8, 8), 'nola', 'PWC-38', 'land', 'Brings men and elephants to Hannibal before Nola (Livy 23.43.6)'),
    ((215, 10, 1), 'bruttium_pt', '', 'land', 'Sent back to Bruttium (Livy 23.46.8)'),
    ((214, 6, 15), 'calor', 'PWC-39', 'land', 'Destroyed on the Calor'),
    ((214, 8, 1), 'bruttium_pt', '', 'land', 'Back into Bruttium (Livy 24.20.2)'),
    ((212, 5, 15), 'benev_camp', 'PWC-41', 'land', 'The supply camp near Beneventum stormed'),
    ((212, 6, 15), 'bruttium_pt', '', 'land', 'Back to Bruttium (Livy 25.14.14)'),
    ((212, 7, 10), 'thurii', 'PWP-41b', 'land', 'Thurii betrayed to him and Mago, who were among the Bruttians (Livy 25.15.8-17)')])
tr(S, 'T2e-MA', 'ROM', "Marcellus's army", 'M. Claudius Marcellus', 'infantry', 'the survivors of Cannae in 216; two city legions in 215 and 214 (Lazenby p. 95); in Sicily three or four legions, the Cannae legions among them, and a fleet of 100 ships (Livy 24.27.5; Lazenby pp. 107-108; Goldsworthy p. 264)', [
    ((216, 8, 28), 'canusium', '', None, 'Takes over the survivors of Cannae at Canusium (Livy 22.57.1, 22.57.7-8; Lazenby p. 90)'),
    ((216, 9, 25), 'casilinum', '', 'land', 'At Casilinum with his army; from there round to Nola (Livy 23.14.10-13; Lazenby p. 91)'),
    ((216, 10, 5), 'nola', 'PWC-36', 'land', 'Holds Nola'),
    ((216, 11, 1), 'suessula', '', 'land', 'The camp above Suessula'),
    ((215, 8, 10), 'nola', 'PWC-38', 'land', 'Nola again'),
    ((214, 6, 28), 'nola', 'PWC-73', 'land', 'Consul: from Cales by Suessula into Nola (Livy 24.13.9-11); fights Hannibal a third time'),
    ((214, 7, 20), 'casilinum', 'PWP-34', 'land', 'With Fabius, takes Casilinum'),
    ((214, 8, 25), 'rhegium_land', '', 'land', 'To Sicily (Livy 24.21.1)', {'inferred': True}),
    ((214, 9, 1), 'messana', '', 'sea', 'Over the strait', {'inferred': True}),
    ((214, 9, 20), 'leontini', 'PWP-36', 'land', 'Storms Leontini'),
    ((213, 4, 1), 'syr_camp', 'PWC-40', 'land', 'The assault fails; the blockade begins'),
    ((212, 10, 1), 'syr_camp', 'PWP-42', 'land', 'Syracuse falls')])
tr(S, 'T2e-GR', 'ROM', "Gracchus's slave volunteers", 'Ti. Sempronius Gracchus', 'infantry', 'two legions of slave volunteers (Livy 24.14.3)', [
    ((215, 6, 1), 'cumae', '', None, 'At Cumae (Livy 23.48.3)'),
    ((215, 11, 1), 'luceria_r', '', 'land', 'Moved to Luceria (Livy 23.48.3)'),
    ((214, 6, 10), 'beneventum', '', 'land', 'To Beneventum (Livy 24.14.1-2)'),
    ((214, 6, 15), 'calor', 'PWC-39', 'land', 'The Calor: the volunteers win their freedom'),
    ((214, 6, 20), 'beneventum', '', 'land', 'Feasted at Beneventum (Livy 24.16.14-19)'),
    ((213, 6, 1), 'lucania_pt', '', 'land', 'In Lucania'),
    ((212, 6, 1), 'b_gracchus', 'PWC-42', 'land', 'Gracchus killed; the army disbands')])
tr(S, 'T2e-FA', 'ROM', "Fabius's army", 'Q. Fabius Maximus; in 213 his son, the consul', 'infantry', 'two legions and allies (Lazenby p. 100)', [
    ((215, 7, 1), 'suessula', '', None, 'The Claudian camp above Suessula (Livy 23.39.8; Lazenby p. 96)'),
    ((215, 10, 15), 'capua_ravage', '', 'land', "Nearer Capua, laying its land waste (Livy 23.46.9-10)"),
    ((214, 7, 20), 'casilinum', 'PWP-34', 'land', 'Besieges and takes Casilinum'),
    ((214, 8, 15), 'caudium_land', '', 'land', 'Into Samnium: the land round Caudium (Livy 24.20.3-5)'),
    ((213, 5, 1), 'suessula', '', 'land', 'The younger Fabius sets out from Suessula (Livy 24.46.1)'),
    ((213, 6, 1), 'arpi', 'PWP-39', 'land', 'Arpi retaken')])
tr(S, 'T2e-CA', 'ROM', "The consuls' armies before Capua", 'Q. Fulvius Flaccus and Ap. Claudius Pulcher', 'infantry', 'with the praetor Nero, six legions (Livy 25.22.7-8; Lazenby p. 114)', [
    ((212, 5, 10), 'bovianum_via', '', None, 'The consuls at Bovianum (Livy 25.13.8)', {'inferred': True}),
    ((212, 5, 15), 'benev_camp', 'PWC-41', 'land', "Fulvius storms Hanno's camp"),
    ((212, 6, 10), 'capua_lines', '', 'land', 'Before Capua'),
    ((212, 10, 1), 'capua_lines', 'PWE-80', 'land', 'The lines closed'),
    ((211, 4, 15), 'capua_lines', 'PWC-46', 'land', 'The lines hold'),
    ((211, 9, 1), 'capua', 'PWP-43', 'land', 'Capua surrenders')])
tr(S, 'T2e-FU', 'ROM', "The praetor Fulvius's army in Apulia", 'Cn. Fulvius Flaccus, praetor', 'infantry', '18,000 men (Livy 25.21.10)', [
    ((212, 6, 15), 'herdonea', '', None, 'In camp near Herdonea (Livy 25.21.1)'),
    ((212, 8, 1), 'herdonea', 'PWC-43', 'land', 'Destroyed')])
tr(S, 'T2e-RC', 'ROM', "The consuls' legions at Rome", 'P. Sulpicius Galba and Cn. Fulvius Centumalus, consuls', 'infantry', 'the legions then being enrolled at Rome (Polybius 9.6.6)', [
    ((211, 5, 15), 'roma', '', None, 'At Rome (Polybius 9.6.5-7)'),
    ((211, 5, 22), 'anio_ford', 'PWC-47', 'land', "Falls on Hannibal's rear at the crossing")])
tr(S, 'T2e-SY', 'CAR', 'The Syracusans', 'Hippocrates and Epicydes', 'infantry', 'no figure in the passages read', [
    ((214, 10, 5), 'syracuse', 'PWP-35', None, 'Syracuse seized, after Leontini falls: the soldiers sent to relieve it are won over on the road (Livy 24.30.3-32.9)'),
    ((213, 4, 1), 'syracuse', 'PWC-40', 'land', 'The assault beaten off'),
    ((212, 10, 1), 'syracuse', 'PWP-42', 'land', 'The city falls')])
tr(S, 'T2e-HI', 'CAR', "Himilco's army", 'Himilco', 'infantry', '25,000 foot, 3,000 horse, 12 elephants (Livy 24.35.3)', [
    ((213, 5, 1), 'carthage', '', None, 'From Carthage', {'inferred': True}),
    ((213, 5, 20), 'heraclea_minoa', 'PWE-79', 'sea', 'Lands at Heraclea Minoa'),
    ((213, 6, 10), 'agrigentum', 'PWP-37', 'land', 'Takes Agrigentum'),
    ((213, 7, 15), 'anapus_camp', '', 'land', 'Camp by the Anapus, eight miles from Syracuse (Livy 24.36.2)'),
    ((213, 8, 1), 'murgantia', 'PWP-38', 'land', 'Marches off to raise the towns: Murgantia betrayed to him (Livy 24.36.8-10)'),
    ((213, 11, 1), 'agrigentum', '', 'land', 'Falls back from Enna to Agrigentum for the winter (Livy 24.39.10; Goldsworthy p. 264)'),
    ((212, 9, 15), 'syr_marsh', 'PWP-42', 'land', 'Back to relieve Syracuse (Livy 25.26.3-4); destroyed by plague in the low ground by the harbour')])
tr(S, 'T2e-BO', 'CAR', "Bomilcar's fleet", 'Bomilcar', 'naval', 'soldiers, elephants and supplies (Livy 23.41.10)', [
    ((215, 7, 5), 'carthage', '', None, 'From Carthage', {'inferred': True}),
    ((215, 7, 25), 'locri', 'PWP-33', 'sea', 'Lands at Locri, now in Carthaginian hands (PWE-77)')])
tr(S, 'T2e-SC', 'ROM', "The Scipios' army", 'P. and Cn. Cornelius Scipio; in 211 Gnaeus with a third of it', 'infantry', 'no figure in the passages read', [
    ((216, 9, 1), 'tarraco', '', None, 'North of the Ebro', {'inferred': True}),
    ((215, 4, 1), 'ibera', 'PWC-37', 'land', 'Ibera'),
    ((215, 10, 1), 'tarraco', '', 'land', 'Winter quarters', {'inferred': True}),
    ((212, 9, 1), 'saguntum', 'PWP-57', 'land', 'Saguntum retaken (Livy 24.42.9-11, told under 214; about 212 by Lazenby pp. 109, 129)', {'inferred': True}),
    ((211, 5, 1), 'upper_baetis', '', 'land', "South to 'Amtorgis'; the armies divide (Livy 25.32.9-10)"),
    ((211, 6, 20), 'ilorci', 'PWC-45', 'land', 'Gnaeus overtaken and killed')])
tr(S, 'T2e-PS', 'ROM', "Publius Scipio's two thirds", 'P. Cornelius Scipio', 'infantry', 'two thirds of the army (Livy 25.32.7)', [
    ((211, 5, 1), 'upper_baetis', '', None, 'Sent against Mago and Hasdrubal son of Gisgo'),
    ((211, 5, 25), 'castulo_area', 'PWC-44', 'land', 'Caught between three forces and killed')])
tr(S, 'T2e-HB', 'CAR', "Hasdrubal Barca's army", 'Hasdrubal Barca', 'infantry', 'no figure in the passages read', [
    ((216, 10, 1), 'ncarthage', '', None, 'In Spain', {'inferred': True}),
    ((215, 4, 1), 'ibera', 'PWC-37', 'land', 'Beaten at Ibera'),
    ((215, 7, 1), 'ncarthage', '', 'land', 'Falls back south', {'inferred': True}),
    ((211, 5, 1), 'upper_baetis', '', 'land', "Facing the Scipios near 'Amtorgis' (Livy 25.32.5-9)"),
    ((211, 6, 20), 'ilorci', 'PWC-45', 'land', 'Joins the others against Gnaeus')])
tr(S, 'T2e-MG', 'CAR', "Mago's and Hasdrubal son of Gisgo's armies", 'Mago and Hasdrubal son of Gisgo', 'infantry', "with Masinissa's Numidian horse (Livy 25.34.1-6)", [
    ((211, 5, 1), 'castulo_w', '', None, "Five days' march from the Romans"),
    ((211, 5, 25), 'castulo_area', 'PWC-44', 'land', 'Publius Scipio destroyed'),
    ((211, 6, 20), 'ilorci', 'PWC-45', 'land', 'Then Gnaeus')])
tr(S, 'T2e-SL', 'ROM', "Sempronius Longus's force", 'Ti. Sempronius Longus, the consul of 218 (Lazenby p. 96: presumably now a legate)', 'infantry', 'no figure in the passages read', [
    ((215, 6, 20), 'grumentum', 'PWC-74', None, 'Beats Hanno at Grumentum (Livy 23.37.10-11)')])
tr(S, 'T2e-CN', 'ROM', "Centenius's force", 'M. Centenius Paenula, a former centurion (not the Centenius of 217)', 'infantry', '8,000 given him by the Senate and nearly doubled by volunteers (Livy 25.19.12-13); 8,000 (Goldsworthy p. 233)', [
    ((212, 7, 10), 'b_centenius', 'PWC-75', None, 'Meets Hannibal in Lucania and is destroyed')])
tr(S, 'T2e-MR', 'ROM', 'The survivors under Marcius', 'L. Marcius', 'infantry', 'the remnants of two armies (Livy 25.37.4)', [
    ((211, 7, 15), 'ebro_n', '', None, 'A camp north of the Ebro (PWE-81)')])
for n, (y, c) in enumerate([(216, 'After Cannae: Capua goes over, and Marcellus holds Nola.'), (215, 'Casilinum, Petelia and Locri fall; in Spain the Scipios stop Hasdrubal at Ibera.'),
                            (214, 'Rome wins on the Calor and retakes Casilinum; Syracuse turns to Carthage.'), (213, 'Marcellus is beaten off from Syracuse; Carthage lands an army in Sicily; Rome retakes Arpi.'),
                            (212, 'Tarentum is betrayed; Hannibal destroys an army at Herdonea; Capua is ringed; Syracuse falls.'),
                            (211, 'The Scipios are killed in Spain; Hannibal marches on Rome; Capua surrenders.')]):
    leg(S, 'L%d' % (n + 1), '%d BCE' % y, (y, 8, 3) if y == 216 else (y, 1, 1), (y, 12, 31), c)

# ================================================================ 2f  pw2-spain-and-italy: late 211 to 22 June 207 (an orientation: years)
S = '2f'
def op(i, name, key, side, src, sids, why='opening state'): ev(S, i, 'control', name + ' at the start', *Y(211), (211, 10, 1), 'year', key, src, sids, control=(name, side, why))
op('PWP-00a-2f', 'Salapia', 'salapia', 'CAR', 'Livy 24.20.15, 26.38.6 (held for Hannibal since Cannae)', LOEB, 'opening state: went over after Cannae')
op('PWP-00b-2f', 'Agrigentum', 'agrigentum', 'CAR', 'Livy 24.35.6, 26.40.1-13', LOEB, 'opening state: Carthaginian since 213 (PWP-37)')
op('PWP-00c-2f', 'New Carthage', 'ncarthage', 'CAR', 'Polybius 10.8; Livy 26.42.2-4', PL)
op('PWP-00d-2f', 'Tarentum', 'tarentum', 'CAR', 'Polybius 8.24-34; Livy 25.11', PL, 'opening state: Carthaginian since 212 (PWP-40); the citadel Roman')
op('PWP-00e-2f', 'Capua', 'capua', 'ROM', 'Livy 26.14-16', LOEB, 'opening state: Roman again since 211 (PWP-43)')
op('PWP-00f-2f', 'Syracuse', 'syracuse', 'ROM', 'Livy 25.31', LOEB, 'opening state: Roman since 212 (PWP-42)')
op('PWP-00g-2f', 'Placentia', 'placentia', 'ROM', 'Polybius 3.40.5; Livy 27.39.11-14 (a Roman colony, held throughout)', PL)
ev(S, 'PWE-84', 'event', 'Nero sent to Spain', (211, 9, 1), (211, 12, 31), (211, 11, 20), 'season', 'tarraco',
   'Livy 26.17.1-3 (p. 377); Lazenby p. 132; Goldsworthy p. 268 (Hoyos Companion p. 322 dates his arrival to 210)', f'{LOEB}; {LIVY}; {LAZ}; {GOLD}; {HOY}', season='late 211',
   callout='With Capua taken, Rome ships Claudius Nero from Puteoli to Tarraco with 6,000 Roman foot and 300 horse and as many Latin foot and 800 horse, to hold the line of the Ebro.')
ev(S, 'PWE-85', 'event', 'The younger Scipio lands at Emporiae', *Y(210), (210, 8, 1), 'year', 'emporiae',
   'Livy 26.19.10-20.4 (p. 380); Polybius 10.6.7, 10.9.6; Goldsworthy p. 271; Lazenby pp. 132-133', f'{PL}; {LIVY}; {GOLD}; {LAZ}',
   callout='Publius Scipio, son and nephew of the dead generals, lands at Emporiae with 10,000 foot and 1,000 horse and marches to Tarraco: 28,000 foot and 3,000 horse in all, as Lazenby and Goldsworthy count them from Polybius, against three Carthaginian armies. Livy puts his sending in 211; both books say 210.')
ev(S, 'PWP-44', 'control', 'Salapia betrayed to Marcellus', *Y(210), (210, 4, 1), 'year', 'salapia',
   'Livy 26.38.6-14 (p. 404); Goldsworthy p. 236; Lazenby p. 170', f'{LOEB}; {LIVY}; {GOLD}; {LAZ}', control=('Salapia', 'ROM', 'betrayed; 500 Numidian horse cut down'),
   callout="Salapia is betrayed to Marcellus. Its garrison of 500 Numidians, Hannibal's best horse, fight to the last fifty.")
ev(S, 'PWC-48', 'clash', 'Herdonea again: the proconsul Fulvius Centumalus killed', *Y(210), (210, 6, 1), 'year', 'herdonea',
   'Livy 27.1.3-15 (pp. 425-426); Goldsworthy p. 236; Lazenby pp. 170-171; Hoyos Companion pp. 300-301', f'{LOEB}; {LIVY}; {GOLD}; {LAZ}; {HOY}', result='CAR', dagger='†',
   callout='Hannibal comes by forced marches from Bruttium on the proconsul Fulvius Centumalus near Herdonea. His cavalry take the camp and the rear; Fulvius and eleven tribunes fall, with 7,000 or 13,000 men. Hannibal burns the town and moves its people to Metapontum and Thurii.')
ev(S, 'PWC-49', 'clash', 'Numistro: Marcellus and Hannibal, no result', *Y(210), (210, 6, 20), 'year', 'numistro',
   'Livy 27.2.1-10 (pp. 426-427); Lazenby p. 171; Hoyos Companion pp. 300-301', f'{LOEB}; {LIVY}; {LAZ}; {HOY}', result='', dagger='†',
   callout='Marcellus follows into Lucania and fights Hannibal at Numistro from mid-morning until dark with no result. Hannibal slips away by night; Frontinus (not read) gives him the victory.')
ev(S, 'PWP-45', 'control', 'Agrigentum betrayed to Laevinus; the war in Sicily ends', *Y(210), (210, 10, 15), 'year', 'agrigentum',
   'Livy 26.40.1-13 (p. 407); Lazenby p. 172', f'{LOEB}; {LIVY}; {LAZ}', control=('Agrigentum', 'ROM', 'betrayed by the Numidian Mottones'),
   callout="The Numidian cavalry leader Mottones, slighted by Hanno, opens a gate of Agrigentum to the consul Laevinus. Sicily is Rome's.")
ev(S, 'PWP-46', 'control', 'New Carthage stormed in a day', (210, 3, 1), (209, 12, 31), (209, 4, 8), 'year', 'ncarthage',
   'Polybius 10.9-15; Livy 26.42-46 (pp. 410-416); Goldsworthy pp. 271-277; Lazenby pp. 134-140', f'{PL}; {LIVY}; {GOLD}; {LAZ}', dagger='†', hyp='PWH-57',
   control=('New Carthage', 'ROM', 'stormed by land, by sea and across the lagoon'),
   callout="Scipio marches from the Ebro in seven days while Laelius brings the fleet. He assaults the land wall and the sea front and, when the lagoon ebbs, sends 500 men wading to an unguarded wall. Carthage's base in Spain, its treasure and the Spanish hostages fall in a day. Livy puts it in 210.")
ev(S, 'PWC-50', 'clash', 'Canusium: Marcellus and Hannibal, three days', *Y(209), (209, 5, 1), 'year', 'canusium_field',
   'Livy 27.12.7-14.15 (pp. 441-446); Goldsworthy p. 236; Lazenby p. 175; Hoyos Companion p. 302', f'{LOEB}; {LIVY}; {GOLD}; {LAZ}; {HOY}', result='', dagger='†', hyp='PWH-115',
   callout="Marcellus pins Hannibal near Canusium while Fabius moves on Tarentum. In Livy the first day is drawn, the second lost with 2,700 dead, the third won. Goldsworthy calls the fighting confused and indecisive; Lazenby doubts the victory. Hannibal goes south by night; Marcellus cannot follow.")
ev(S, 'PWP-47', 'control', 'Tarentum retaken by Fabius', *Y(209), (209, 6, 25), 'year', 'tarentum',
   'Livy 27.15.4-16.9 (pp. 447-449); Goldsworthy pp. 235-236; Lazenby pp. 175-176 (Polybius 10.1 has only the harbours and Fabius\'s purpose: his account of the taking is lost)', f'{PL}; {LIVY}; {GOLD}; {LAZ}', control=('Tarentum', 'ROM', "betrayed by the commander of its Bruttian guard"),
   callout="The commander of the Bruttians in Tarentum's garrison lets Fabius over the wall by night. The city is sacked; 30,000 are sold. Hannibal, hurrying from Caulonia, halts five miles off.")
ev(S, 'PWC-51', 'clash', 'Baecula: Scipio beats Hasdrubal Barca', *Y(208), (208, 6, 1), 'year', 'b_baecula',
   'Polybius 10.38-40; Livy 27.18-19 (pp. 452-454); Goldsworthy pp. 277-279; Lazenby pp. 141-142; Hoyos Companion p. 323', f'{PL}; {LIVY}; {GOLD}; {LAZ}; {HOY}', result='ROM', dagger='†', hyp='PWH-14',
   callout='Scipio attacks Hasdrubal on a terraced hill near Baecula, pinning the front with light troops and climbing both flanks. Hasdrubal gets away north with his treasure and elephants, bound for Italy.')
ev(S, 'PWC-52', 'clash', 'The consuls ambushed; Marcellus killed', *Y(208), (208, 7, 1), 'year', 'venusia_bantia',
   'Polybius 10.32; Livy 27.26-27 (pp. 463-466); Goldsworthy pp. 236-237; Lazenby p. 178', f'{PL}; {LIVY}; {GOLD}; {LAZ}', result='CAR',
   callout='Between Venusia and Bantia the consuls Marcellus and Crispinus ride out with 220 horse to look at a wooded hill between the camps. Numidians are waiting in it. Marcellus is killed; Crispinus dies of his wounds.')
ev(S, 'PWE-86', 'event', 'Hasdrubal winters in Gaul and crosses the Alps', (208, 9, 1), (207, 5, 31), (207, 4, 10), 'season', 'gaul_winter',
   'Livy 27.36.1-4, 27.39.1-9 (pp. 476-481); Appian, Hannibalic War 52; Goldsworthy pp. 238-239; Lazenby pp. 181-182', f'{LOEB}; {LIVY}; {APP}; {GOLD}; {LAZ}', dagger='†', hyp='PWH-58', season='winter 208/207 to spring 207',
   callout="Hasdrubal winters in Gaul, hiring as he goes, and crosses the Alps in spring faster and more easily than his brother; no source names his pass.")
ev(S, 'PWC-53', 'clash', 'Placentia besieged; the siege given up', *Y(207), (207, 5, 1), 'year', 'placentia',
   'Livy 27.39.10-14, 27.43.1 (p. 481); Goldsworthy p. 239; Lazenby p. 182', f'{LOEB}; {LIVY}; {GOLD}; {LAZ}', result='ROM',
   callout='In the Po valley Hasdrubal besieges the colony of Placentia, to impress the Gauls, and fails. He sends six riders with a letter to his brother and marches for the Adriatic.')
ev(S, 'PWC-54', 'clash', 'Grumentum (207): Nero and Hannibal', *Y(207), (207, 5, 1), 'year', 'grumentum',
   'Livy 27.41-42 (pp. 483-485); Lazenby p. 185; Hoyos Companion p. 302', f'{LOEB}; {LIVY}; {LAZ}; {HOY}', result='ROM', dagger='†',
   callout='In Lucania the consul Nero hides cohorts behind a hill and beats Hannibal before Grumentum (Livy: 8,000 dead). Hannibal slips away to Venusia and Metapontum and back to Canusium, with Nero at his heels.')
ev(S, 'PWE-87', 'event', "Hasdrubal's letter taken near Tarentum", *Y(207), (207, 6, 10), 'year', 'canusium_cam',
   'Livy 27.43.1-5 (pp. 485-486); Goldsworthy pp. 239-240; Lazenby p. 186', f'{LOEB}; {LIVY}; {GOLD}; {LAZ}', drawn=False,
   callout="Hasdrubal's six riders, looking for Hannibal, stray near Tarentum and are taken. The letter, asking his brother to meet him in Umbria, is brought to Nero near Canusium.")
ev(S, 'PWE-88', 'event', "Nero's march", *Y(207), (207, 6, 20), 'year', 'sena_cam_rom',
   'Livy 27.43.6-46.5, 27.50.1 (pp. 486-489, 494); Goldsworthy p. 240; Lazenby pp. 186-187', f'{LOEB}; {LIVY}; {GOLD}; {LAZ}', dagger='†', hyp='PWH-60',
   callout="Nero picks 6,000 foot and 1,000 horse, gives out a raid into Lucania, and marches north by the Adriatic side, fed and carted by the towns on the road. About 250 miles on by Goldsworthy's count (Lazenby reckons the way back at more than 470 km), he enters Livius's camp by Sena at night. Livy gives no count of days out and six for the return, which Lazenby finds hard to believe.")
ev(S, 'B6-2f', 'marker', 'The Metaurus', (207, 6, 15), (207, 6, 30), (207, 6, 22), 'day', 'b_metaurus', 'Polybius 11.1-3; Livy 27.46-49; Goldsworthy pp. 238-243; Lazenby pp. 187-190', f'{PL}; {GOLD}; {LAZ}',
   result='ROM', dagger='†', hyp='PWH-17; PWH-70', callout='')
tr(S, 'T2f-HA', 'CAR', "Hannibal's army", 'Hannibal', 'infantry', 'no figure in the passages read', [
    ((211, 11, 1), 'bruttium_pt', '', None, 'In Bruttium'),
    ((210, 6, 1), 'herdonea', 'PWC-48', 'land', 'By forced marches to Herdonea'),
    ((210, 6, 20), 'numistro', 'PWC-49', 'land', 'Numistro'),
    ((210, 7, 5), 'venusia_land', '', 'land', 'Skirmishes near Venusia (Livy 27.2.11)'),
    ((209, 5, 1), 'canusium_field', 'PWC-50', 'land', 'Three days with Marcellus'),
    ((209, 6, 10), 'caulonia', '', 'land', 'Relieves Caulonia (Livy 27.15.8, 27.16.9)'),
    ((209, 6, 28), 'tarentum_5mi', 'PWP-47', 'land', 'Too late: halts five miles from Tarentum'),
    ((209, 7, 15), 'metapontum', '', 'land', 'Metapontum (Livy 27.16.11-16)'),
    ((208, 6, 1), 'lacinium', '', 'land', 'By the Lacinian cape (Livy 27.25.12)'),
    ((208, 7, 1), 'venusia_bantia', 'PWC-52', 'land', 'The ambush of the consuls'),
    ((208, 8, 1), 'locri_siege', '', 'land', 'Relieves Locri (Livy 27.28.13-17)'),
    ((207, 5, 1), 'grumentum', 'PWC-54', 'land', 'Grumentum. Livy 27.40.10-12 also has him near Larinum earlier in 207, which Lazenby p. 185 thinks belongs to 208: not drawn'),
    ((207, 5, 20), 'venusia_land', '', 'land', 'Venusia (Livy 27.42.14-15)'),
    ((207, 6, 1), 'metapontum', '', 'land', 'Metapontum, for its garrison (Livy 27.42.16)'),
    ((207, 6, 10), 'canusium_cam', '', 'land', 'In camp near Canusium, waiting for word of his brother')])
tr(S, 'T2f-MA', 'ROM', "Marcellus's army", 'M. Claudius Marcellus', 'infantry', 'two legions and allies', [
    ((210, 4, 1), 'salapia', 'PWP-44', None, 'Salapia betrayed to him'),
    ((210, 5, 1), 'samnium_mm', '', 'land', 'Marmoreae and Meles stormed (Livy 27.1.1-2)'),
    ((210, 6, 20), 'numistro', 'PWC-49', 'land', 'Numistro'),
    ((210, 7, 5), 'venusia_land', '', 'land', 'Overtakes Hannibal near Venusia'),
    ((210, 11, 1), 'venusia', '', 'land', 'Winter quarters (the place is not given: Livy 27.12.7)', {'inferred': True}),
    ((209, 5, 1), 'canusium_field', 'PWC-50', 'land', 'Three days of battle'),
    ((209, 6, 15), 'venusia', '', 'land', 'To Venusia with his wounded, in billets from midsummer (Livy 27.20.10, 27.21.3)'),
    ((208, 7, 1), 'venusia_bantia', 'PWC-52', 'land', 'Marcellus killed')])
tr(S, 'T2f-FC', 'ROM', "Fulvius Centumalus's army", 'Cn. Fulvius Centumalus, proconsul', 'infantry', 'two legions and allies (Livy 27.1.8-11)', [
    ((210, 5, 15), 'herdonea', '', None, 'In camp by Herdonea (Livy 27.1.3-4)'),
    ((210, 6, 1), 'herdonea', 'PWC-48', 'land', 'Destroyed')])
tr(S, 'T2f-FA', 'ROM', "Fabius's army", 'Q. Fabius Maximus, consul', 'infantry', 'a consular army, with the fleet', [
    ((209, 5, 25), 'manduria', '', None, 'Manduria stormed (Livy 27.15.4)'),
    ((209, 6, 25), 'tarentum', 'PWP-47', 'land', 'Tarentum retaken')])
tr(S, 'T2f-CR', 'ROM', "Crispinus's army", 'T. Quinctius Crispinus, consul', 'infantry', 'a consular army', [
    ((208, 5, 15), 'locri_siege', '', None, 'Tries Locri (Livy 27.25.11)'),
    ((208, 7, 1), 'venusia_bantia', 'PWC-52', 'land', 'Joins Marcellus; both ambushed')])
tr(S, 'T2f-LA', 'ROM', "Laevinus's army in Sicily", 'M. Valerius Laevinus, consul', 'infantry', 'no figure in the passages read', [
    ((210, 9, 1), 'syracuse', '', None, 'At Syracuse (Livy 26.40.1)'),
    ((210, 10, 15), 'agrigentum', 'PWP-45', 'land', 'Agrigentum betrayed to him')])
tr(S, 'T2f-HS', 'CAR', 'The Carthaginians at Agrigentum', 'Hanno, with Mottones', 'infantry', 'no figure in the passages read', [
    ((211, 11, 1), 'agrigentum', '', None, 'Holding Agrigentum'),
    ((210, 10, 15), 'agrigentum', 'PWP-45', 'land', 'Betrayed; Hanno flees to Africa')])
tr(S, 'T2f-NS', 'ROM', "Nero's army in Spain", 'C. Claudius Nero', 'infantry', '6,000 Roman and 6,000 Latin foot, 1,100 horse (Livy 26.17.1)', [
    ((211, 11, 20), 'tarraco', 'PWE-84', None, 'Lands at Tarraco from Puteoli')])
tr(S, 'T2f-SC', 'ROM', "Scipio's army", 'P. Cornelius Scipio', 'infantry', '25,000 foot and 2,500 horse on the march to New Carthage (Polybius 10.9.6)', [
    ((210, 8, 1), 'emporiae', 'PWE-85', None, 'Lands at Emporiae'),
    ((210, 8, 20), 'tarraco', '', 'land', 'Tarraco; winter'),
    ((209, 4, 1), 'ebro_mouth', '', 'land', 'Army and fleet gather at the mouth of the Ebro'),
    ((209, 4, 8), 'ncarthage', 'PWP-46', 'land', "New Carthage, on the seventh day by Polybius's count (10.9.7): about 55 km a day, more than an army marches"),
    ((209, 11, 1), 'tarraco', '', 'land', 'Winter at Tarraco'),
    ((208, 6, 1), 'b_baecula', 'PWC-51', 'land', 'Baecula'),
    ((208, 10, 1), 'tarraco', '', 'land', 'Back to Tarraco (Livy 27.20.3)')])
tr(S, 'T2f-LF', 'ROM', "Laelius's fleet", 'C. Laelius', 'naval', 'the fleet (Polybius 10.9.1-4; Livy 26.42.5)', [
    ((209, 4, 1), 'b_ebro', '', None, 'Off the mouth of the Ebro', {'inferred': True}),
    ((209, 4, 8), 'ncarthage', 'PWP-46', 'sea', 'Into the harbour of New Carthage as the army arrives')])
tr(S, 'T2f-HB', 'CAR', "Hasdrubal Barca's army", 'Hasdrubal Barca', 'infantry', 'no agreed figure (Lazenby p. 190: between 20,000 and 30,000 at the Metaurus)', [
    ((211, 11, 1), 'carpetania', '', None, 'In the interior: among the Carpetani by the winter of 210/209 (Polybius 10.7.5; Lazenby p. 134); for 211/210 Livy 26.20.6 has him near Saguntum'),
    ((208, 6, 1), 'b_baecula', 'PWC-51', 'land', 'Beaten at Baecula; gets away with treasure and elephants'),
    ((208, 11, 1), 'gaul_winter', '', 'land', 'North round the Pyrenees to winter in Gaul', {'nodraw': 'no source gives the road round the western Pyrenees (Polybius 10.39.7-8; Livy 27.19.1)'}),
    ((207, 5, 1), 'placentia', 'PWC-53', 'land', 'Over the Alps; besieges Placentia', {'nodraw': 'the pass is not named: no line over the Alps (PWH-58)'}),
    ((207, 6, 18), 'sena_cam_car', '', 'land', "Down the Adriatic side to a camp 500 paces from Livius's"),
    ((207, 6, 22), 'me_bank', 'B6-2f', 'land', 'The night retreat up the Metaurus')])
tr(S, 'T2f-LI', 'ROM', "Livius's and Porcius's armies", 'M. Livius Salinator, consul, with the praetor L. Porcius Licinus', 'infantry', 'no agreed figure', [
    ((207, 6, 10), 'sena_cam_rom', '', None, 'In camp by Sena (Livy 27.46.4)'),
    ((207, 6, 22), 'sena_cam_rom', 'B6-2f', 'land', 'Still in camp by Sena: the battle playback opens here, and follows Hasdrubal to the Metaurus')])
tr(S, 'T2f-NE', 'ROM', "Nero's army facing Hannibal", 'C. Claudius Nero, consul', 'infantry', '40,000 foot and 2,500 horse (Livy 27.40.14)', [
    ((207, 5, 1), 'grumentum', 'PWC-54', None, 'Grumentum'),
    ((207, 5, 20), 'venusia_land', '', 'land', 'After Hannibal to Venusia'),
    ((207, 6, 10), 'canusium_cam', '', 'land', 'In camp near Canusium; left under Q. Catius (Livy 27.43.12)')])
tr(S, 'T2f-NP', 'ROM', "Nero's picked force", 'C. Claudius Nero, consul', 'infantry', '6,000 foot and 1,000 horse (Livy 27.43.11)', [
    ((207, 6, 13), 'canusium_cam', '', None, 'Leaves the camp by night'),
    ((207, 6, 15), 'larinum_via', '', 'land', 'The land of Larinum'),
    ((207, 6, 17), 'marrucini_via', '', 'land', 'The Marrucini'),
    ((207, 6, 18), 'praetutii_via', '', 'land', 'The Praetutii'),
    ((207, 6, 20), 'sena_cam_rom', 'PWE-88', 'land', "Into Livius's camp by night"),
    ((207, 6, 22), 'sena_cam_rom', 'B6-2f', 'land', 'In camp by Sena: the battle playback opens here')])
for n, (y, a, c) in enumerate([(210, (211, 10, 1), 'Late 211 and 210: Rome sends Nero and then the younger Scipio to Spain; Hannibal wins again at Herdonea; Sicily is won.'),
                               (209, (209, 1, 1), 'Scipio storms New Carthage; Fabius retakes Tarentum.'), (208, (208, 1, 1), 'Baecula: Hasdrubal leaves Spain for Italy. Marcellus is killed.'),
                               (207, (207, 1, 1), 'Hasdrubal crosses the Alps; Nero marches north to meet him.')]):
    leg(S, 'L%d' % (n + 1), ('Late 211 and 210 BCE' if y == 210 else '%d BCE' % y), a, (y, 12, 31) if y != 207 else (207, 6, 22), c)

# ================================================================ places for 2h (Spain, Liguria, Africa)
pt('castulo_206', 38.03647, -3.62398, 20000, 'Scipio came by Castulo and Baecula, gathering his allies (Polybius 11.20.3-8; Livy 28.13.1-5); the point is Castulo, Pleiades 265855 (S186)', named=True)
pt('ilipa_car', 37.53, -5.95, 15000, "The Carthaginian camp at the foot of the hills by Ilipa (Polybius 11.20.1): not located", named=True)
pl('sucro', 'PN-SUCRO', 'Sucro', 'by the Jucar (Albalat de la Ribera?)', 39.150204, -0.43809, 10000, '266052', "Livy 28.24.5: the camp 'at the Sucro' where 8,000 men mutinied; Lazenby pp. 152-153; Goldsworthy p. 284", named=True, status='probable')
pl('mago_minorca', 'PN-MAGO', 'Mago (the smaller Balearic island)', 'Mahon, Minorca', 39.889433, 4.264729, 15000, '265960', "Livy 28.37.8-9: Mago wintered on the smaller Balearic island, above its harbour; Lazenby p. 155 (tradition names Mahon after him)", named=True)
pl('savo', 'PN-SAVO', 'Savo', 'Savona', 44.311085, 8.477232, 5000, '383770', 'Livy 28.46.8-10: Mago made Savo his base among the Ligurian Ingauni; Lazenby p. 196', named=True)
pt('b_mago', 45.45, 9.2, 60000, 'In the land of the Insubrian Gauls (Livy 30.18.1): no place is given. Drawn at their centre, about Milan, with a wide circle')
pl('cap_farina', 'PN-PULCHRI-PR', 'Pulchri promunturium (the Fair Promontory, Apollo\'s cape)', 'Ras Sidi Ali el Mekki (Cap Farina)', 37.177665, 10.280488, 6000, '315120', 'Livy 29.27.12-13: the fleet came in at the Promontory of the Fair One and the army landed; Goldsworthy p. 291 and Lazenby p. 204: Cap Farina', named=True)
pt('utica_camp', 37.045, 10.045, 3000, "Scipio's camp about a mile from Utica, moved up from the shore (Livy 29.34.3; 29.35.6-7)", named=True)
pt('salaeca_town', 37.0, 9.83, 25000, "Salaeca, about fifteen miles from the Roman camp (Livy 29.34.6): not located (Pleiades 321693 has no point). Drawn west of Utica with a wide circle")
pt('b_salaeca', 37.02, 9.95, 15000, "Where Masinissa drew Hanno's horse onto Scipio's cavalry, by the hills near the Roman camp (Livy 29.34.8-17): not located")
pt('b_camps', 36.99, 10.04, 8000, "The two camps of Hasdrubal and Syphax, ten stades apart and about sixty stades from Scipio's (Polybius 14.1.14, 14.4.1): Lazenby p. 207 puts them on two hills south of Utica (Douar Touba and Koudiat el Mabtouha, not checked on a map). Drawn 60 stades from Castra Cornelia")
gz('campi_magni', 'PN-CAMPI-MAGNI', 15000, "The Great Plains, five days' march from Utica (Polybius 14.8.2; Livy 30.8.3): Lazenby p. 209 and Goldsworthy p. 295, probably the plain of Souk el Khemis (Bou Salem). The names index point was brought to Bou Salem on 3 Dec 2026 (Morgan, D-49). PWH-62", named=False)
pt('abba', 36.91, 9.95, 12000, "Abba, the town 'quite near' where Syphax halted after the fire (Polybius 14.6.12; Livy 30.7.3: a fortified place about eight miles off; Lazenby pp. 208-209; Goldsworthy p. 294): not located. Drawn eight Roman miles from the burned camps, on the inland side")
pt('utica_sea', 37.075, 10.10, 4000, 'In the roadstead between Utica and the Roman camp, where the transports were moored in rows as a wall (Polybius 14.10.9-12; Livy 30.10)', named=True)
pt('b_syphax', 36.3, 6.95, 80000, "In Syphax's own kingdom, some days' march from the Roman camp (Livy 30.11): not located. Drawn east of Cirta with a wide circle")
pt('bagradas_towns', 36.6, 9.6, 50000, 'The towns of the Bagradas valley, which Scipio took by storm one after another (Polybius 15.4.1-3): none is named')
pt('numidia_e', 36.2, 7.8, 100000, "Masinissa's kingdom, the Massylii of eastern Numidia (Polybius 15.4.3, 15.5.12): no place is given")
pt('ostia', 41.755, 12.29, 5000, 'The mouth of the Tiber, for Rome (Livy 28.38.1: Scipio returned to Rome with ten ships)')
pt('siga_note', 35.3, -1.45, 30000, "Syphax's court, reached by sea, where Scipio and Hasdrubal son of Gisgo dined at one table (Livy 28.17.10-18.12 names no place; Siga, on the coast of western Algeria, is the usual reading, not checked): a callout only")

# ================================================================ 2h  pw2-africa: 206 to 202
S = '2h'
def op(i, name, key, side, src, sids, why='opening state'): ev(S, i, 'control', name + ' at the start', *Y(206), (206, 3, 1), 'year', key, src, sids, control=(name, side, why))
op('PWP-00a-2h', 'Gades', 'gades', 'CAR', 'Livy 28.16.8, 28.23.6-8', LOEB)
op('PWP-00b-2h', 'New Carthage', 'ncarthage', 'ROM', 'Polybius 10.15; Livy 26.46', PL, 'opening state: Roman since 209 (PWP-46)')
op('PWP-00c-2h', 'Locri', 'locri', 'CAR', 'Livy 29.6.1', LOEB, 'opening state: Carthaginian since 215 (PWP-33)')
op('PWP-00d-2h', 'Utica', 'utica', 'CAR', 'Polybius 14.1-2; Livy 29.35.6-12 (besieged, never taken)', PL)
op('PWP-00e-2h', 'Tunis', 'tunes', 'CAR', 'Polybius 14.10.2-5; Livy 30.9.10-12 (held for Carthage until its garrison fled before Scipio in 203)', PL)
op('PWP-00f-2h', 'Cirta', 'cirta', 'CAR', "Livy 30.12.3-10 (Syphax's capital; Syphax is Carthage's ally from 205)", LOEB, "opening state: the capital of Syphax, who sides with Carthage from 205")
ev(S, 'PWE-89', 'event', 'Hasdrubal son of Gisgo and Mago gather by Ilipa', (206, 3, 1), (206, 6, 30), (206, 4, 5), 'season', 'ilipa_car',
   'Polybius 11.20.1-2; Livy 28.12.13-15 (p. 513); Goldsworthy p. 279; Lazenby p. 145', f'{PL}; {LIVY}; {GOLD}; {LAZ}', dagger='†', season='spring 206',
   callout='For a last effort in Spain Hasdrubal son of Gisgo and Mago gather an army by Ilipa: 70,000 foot, 4,000 horse and 32 elephants in Polybius; Livy has 50,000 foot.')
ev(S, 'PWC-55', 'clash', 'Ilipa', (206, 3, 1), (206, 7, 31), (206, 4, 25), 'season', 'b_ilipa',
   'Polybius 11.20-24; Livy 28.13-16 (pp. 513-518); Goldsworthy pp. 279-285; Lazenby pp. 145-150; Hoyos Companion p. 323', f'{PL}; {LIVY}; {GOLD}; {LAZ}; {HOY}', result='ROM', dagger='†', hyp='PWH-15', season='spring 206',
   callout="After days of forming with his legions in the centre, Scipio comes out at dawn with the Spaniards in the centre and the legions on the wings, and wheels the wings in on the enemy's weaker flanks. A cloudburst ends the day; the Carthaginian army breaks up in the retreat.")
ev(S, 'PWE-90', 'event', 'Scipio crosses to Syphax', *Y(206), (206, 7, 20), 'year', 'siga_note',
   'Livy 28.17.10-18.12 (pp. 519-521); Polybius 11.24a.4; Lazenby p. 151', f'{LOEB}; {LIVY}; {POLY}; {LAZ}', drawn=False,
   callout='Scipio sails to Africa with two quinqueremes to win over the Numidian king Syphax, and finds Hasdrubal son of Gisgo at the same table.')
ev(S, 'PWE-91', 'event', 'Mutiny in the camp at the Sucro', *Y(206), (206, 8, 15), 'year', 'sucro',
   'Polybius 11.25-30; Livy 28.24-29 (pp. 529-538); Goldsworthy p. 284; Lazenby pp. 152-153', f'{PL}; {LIVY}; {GOLD}; {LAZ}', drawn=False,
   callout='While Scipio lies ill, 8,000 men in the camp at the Sucro drive out their tribunes over arrears of pay. He calls them to New Carthage to be paid, surrounds them, and has the 35 ringleaders beheaded.')
ev(S, 'PWP-48', 'control', 'Gades goes over to Rome', (206, 6, 1), (206, 12, 31), (206, 11, 15), 'season', 'gades',
   'Livy 28.37.10 (p. 547); Goldsworthy p. 285; Lazenby p. 155', f'{LOEB}; {LIVY}; {GOLD}; {LAZ}', season='autumn 206', control=('Gades', 'ROM', 'surrendered when Mago sailed'),
   callout="Mago, shut out of Gades, crucifies its magistrates and sails for the Balearic islands. Gades surrenders to Rome: Carthage holds nothing in Spain.")
ev(S, 'PWE-92', 'event', 'Mago lands at Genua', *Y(205), (205, 6, 15), 'year', 'genua',
   'Livy 28.46.7-11 (p. 563); Lazenby p. 196', f'{LOEB}; {LIVY}; {LAZ}', season='summer 205',
   callout='From Minorca Mago crosses with 30 warships, 12,000 foot and about 2,000 horse, takes Genua by surprise and bases himself at Savo among the Ligurians.')
ev(S, 'PWP-49', 'control', 'Locri retaken', *Y(205), (205, 9, 1), 'year', 'locri',
   'Livy 29.6-8 (pp. 573-577); Goldsworthy pp. 289-290; Lazenby pp. 199-200; Hoyos Companion p. 300', f'{LOEB}; {LIVY}; {GOLD}; {LAZ}; {HOY}', control=('Locri', 'ROM', 'one citadel betrayed; Hannibal driven off by Scipio'),
   callout="Craftsmen let 3,000 men from Rhegium into one of Locri's two citadels. Hannibal comes up to retake it; Scipio crosses from Messana, sallies, and Hannibal withdraws. Scipio's officer Pleminius then plunders the town.")
ev(S, 'PWE-93', 'event', 'Laelius raids the African coast', *Y(205), (205, 7, 20), 'year', 'hippo_regius',
   'Livy 29.1.14, 29.3.7-5.1 (pp. 571-572); Lazenby p. 197', f'{LOEB}; {LIVY}; {LAZ}', drawn=False,
   callout="Laelius lands by night at 'Hippo Regius' in Livy's text and plunders the country; Carthage thinks Scipio has come. Masinissa rides in to urge the invasion.")
ev(S, 'PWE-94', 'event', 'Scipio sails from Lilybaeum and lands by Utica', *Y(204), (204, 6, 25), 'year', 'cap_farina',
   'Livy 29.24.10-27.13 (pp. 598-602); Goldsworthy pp. 290-291; Lazenby pp. 203-204', f'{LOEB}; {LIVY}; {GOLD}; {LAZ}', dagger='†', hyp='PWH-61', season='summer 204',
   callout='Forty warships and about 400 transports leave Lilybaeum. After two nights of fog the fleet comes in at the Fair Promontory (Cap Farina), north of Utica, and the army lands. Coelius alone wrote of a storm.')
ev(S, 'PWC-56', 'clash', "Salaeca: Hanno's cavalry destroyed", *Y(204), (204, 8, 1), 'year', 'b_salaeca',
   'Livy 29.34 (pp. 610-611); Goldsworthy p. 292; Lazenby pp. 205-206', f'{LOEB}; {LIVY}; {GOLD}; {LAZ}', result='ROM',
   callout="Hanno quarters 4,000 new horse in a town called Salaeca, fifteen miles off. Masinissa rides up and draws them out past the hills where Scipio's cavalry wait: Hanno and a thousand fall at once, 2,000 more in the pursuit.")
ev(S, 'PWE-95', 'event', 'Utica besieged; winter on the headland', *Y(204), (204, 9, 1), 'year', 'utica',
   'Livy 29.35.6-15 (pp. 612-613); Goldsworthy p. 292; Lazenby p. 206', f'{LOEB}; {LIVY}; {GOLD}; {LAZ}', season='autumn 204',
   callout='Scipio besieges Utica by land and sea for forty days. When Hasdrubal and Syphax come up with far larger armies he gives it up and winters on a headland nearby, later called Castra Cornelia.')
ev(S, 'PWC-57', 'clash', 'The two camps burned by night', (203, 2, 15), (203, 5, 15), (203, 4, 1), 'season', 'b_camps',
   'Polybius 14.1-5; Livy 30.3-6 (pp. 622-625); Goldsworthy pp. 293-294; Lazenby pp. 207-208', f'{PL}; {LIVY}; {GOLD}; {LAZ}', result='ROM', dagger='†', season='spring 203',
   callout="All winter Scipio talks peace and his envoys study the enemy's camps, built of wood and reeds. At the first sign of spring he fires Syphax's camp by night and falls on Hasdrubal's as its men run to help. Both armies are destroyed; the figures differ.")
ev(S, 'PWC-58', 'clash', 'The Great Plains', (203, 4, 1), (203, 7, 31), (203, 5, 5), 'season', 'campi_magni',
   'Polybius 14.7-8; Livy 30.8 (p. 627); Goldsworthy p. 295; Lazenby pp. 209-211', f'{PL}; {LIVY}; {GOLD}; {LAZ}', result='ROM', dagger='†', hyp='PWH-62', season='spring 203',
   callout="Within thirty days Hasdrubal and Syphax have 30,000 men again, with 4,000 Celtiberians, at the Great Plains. Scipio marches there in five days. His horse break both wings; the Celtiberians stand and are cut down.")
ev(S, 'PWP-50', 'control', 'Tunis occupied', *Y(203), (203, 5, 25), 'year', 'tunes',
   'Polybius 14.10.2-5; Livy 30.9.10-12 (p. 628); Goldsworthy p. 296; Lazenby p. 211', f'{PL}; {LIVY}; {GOLD}; {LAZ}', control=('Tunis', 'ROM', 'occupied when its garrison fled'),
   callout='Scipio occupies Tunis, in sight of Carthage, 120 stades off.')
ev(S, 'PWC-59', 'clash', 'The fleet at Utica: sixty transports towed away', *Y(203), (203, 6, 1), 'year', 'utica_sea',
   'Livy 30.10 (pp. 629-630); Goldsworthy p. 296; Lazenby p. 211; Polybius 14.10.6-12 for the wall of transports only (his book breaks off there)', f'{PL}; {LIVY}; {GOLD}; {LAZ}', result='CAR',
   callout='The Carthaginian fleet puts out against the ships at Utica, which are loaded with siege engines. Scipio hurries back and moors transports in rows as a wall. The Carthaginians drag away about sixty with grapnels (Livy alone gives the number, and one manuscript reads six).')
ev(S, 'PWC-60', 'clash', 'Syphax beaten and taken', *Y(203), (203, 6, 22), 'year', 'b_syphax',
   'Livy 30.11-12.5 (pp. 632-634); Goldsworthy pp. 296-297; Lazenby p. 212', f'{LOEB}; {LIVY}; {GOLD}; {LAZ}', result='ROM',
   callout="Laelius and Masinissa follow Syphax into his own kingdom. His new levies break when the Roman foot come up, and the king is taken as his horse falls. Polybius's account is lost.")
ev(S, 'PWP-51', 'control', 'Cirta opens its gates to Masinissa', *Y(203), (203, 6, 28), 'year', 'cirta',
   'Livy 30.12.3-10 (p. 632); Lazenby p. 212; Goldsworthy p. 297 (who has Laelius move on Cirta and take it)', f'{LOEB}; {LIVY}; {GOLD}; {LAZ}', dagger='†', hyp='PWH-119', control=('Cirta', 'ROM', 'surrendered to Masinissa at the sight of Syphax in chains'),
   callout="Masinissa rides ahead to Cirta, with Laelius following, and shows its people their king in chains; the town surrenders. Rome makes him king of Numidia.")
ev(S, 'PWC-61', 'clash', 'Mago beaten in the land of the Insubres', *Y(203), (203, 6, 15), 'year', 'b_mago',
   'Livy 30.18-19.5 (pp. 641-643); Lazenby pp. 213-214; Hoyos Companion p. 300', f'{LOEB}; {LIVY}; {LAZ}; {HOY}', result='ROM',
   callout='A praetor and a proconsul with four legions beat Mago in the land of the Insubrian Gauls. Wounded in the thigh, he is recalled to Africa and dies at sea off Sardinia.')
ev(S, 'PWE-96', 'event', 'Hannibal recalled: from Croton to Leptis', (203, 8, 1), (203, 12, 31), (203, 10, 20), 'season', 'leptis',
   'Livy 30.19.11-20.9, 30.25.11-12 (pp. 643-649); Goldsworthy p. 244; Lazenby p. 215 (Leptis Minor, Lamta)', f'{LOEB}; {LIVY}; {GOLD}; {LAZ}', season='autumn 203',
   callout='After fifteen years in Italy Hannibal is called home. He sails from Croton with the men he can carry, about 12,000 by Lazenby\'s reckoning, lands at Leptis and moves to Hadrumetum.')
ev(S, 'PWE-97', 'event', 'The armistice broken', (203, 10, 1), (202, 5, 31), (202, 2, 1), 'season', 'carthage',
   'Polybius 15.1-2; Livy 30.24.5-25.10 (pp. 647-649); Goldsworthy pp. 298-300 (p. 299 prints spring 203 for the convoy, a slip for 202); Lazenby pp. 215-216 (probably early 202)', f'{PL}; {LIVY}; {GOLD}; {LAZ}', drawn=False, season='winter 203/202',
   callout="With terms agreed, a Roman supply convoy is driven ashore in sight of Carthage and seized, and Scipio's envoys are attacked at sea on their way back. The war begins again.")
ev(S, 'PWE-98', 'event', 'Scipio storms the towns of the Bagradas valley', *Y(202), (202, 8, 1), 'year', 'bagradas_towns',
   'Polybius 15.4.1-4; Goldsworthy p. 300; Lazenby p. 217', f'{POLY}; {GOLD}; {LAZ}',
   callout='Scipio marches up the Bagradas, storming the towns and selling their people, and sends again and again to Masinissa to come.')
ev(S, 'PWE-99', 'event', 'Hannibal marches from Hadrumetum to Zama', *Y(202), (202, 9, 20), 'year', 'zama_town',
   'Polybius 15.5.3; Livy 30.29.1-2 (p. 654); Goldsworthy p. 300; Lazenby p. 218', f'{PL}; {LIVY}; {GOLD}; {LAZ}', dagger='†', hyp='PWH-01',
   callout="Pressed by Carthage, Hannibal marches inland from Hadrumetum and camps at Zama, five days' march west of Carthage. His scouts are caught and shown round the Roman camp.")
ev(S, 'PWE-100', 'event', 'Masinissa joins Scipio; the camp at Naraggara', *Y(202), (202, 10, 5), 'year', 'naraggara',
   'Polybius 15.5.12-14; Livy 30.29.4-10 (p. 654); Goldsworthy p. 301; Lazenby pp. 218-219', f'{PL}; {LIVY}; {GOLD}; {LAZ}', dagger='†', hyp='PWH-02; PWH-03',
   callout="Masinissa arrives with 6,000 foot and 4,000 horse (Livy; Lazenby reads Polybius as 6,000 horse). Scipio then moves to a town Livy calls Naraggara (Polybius's manuscripts have Margaron) and camps where water is within a javelin's throw; Hannibal comes up to a hill 30 stades away, with none.")
ev(S, 'B7-2h', 'marker', 'Zama', *Y(202), (202, 10, 15), 'year', 'b_zama', 'Polybius 15.5-16; Livy 30.29-35; Goldsworthy pp. 300-307; Lazenby pp. 218-227', f'{PL}; {GOLD}; {LAZ}',
   result='ROM', dagger='†', hyp='PWH-01; PWH-73', callout='')
tr(S, 'T2h-SC', 'ROM', "Scipio's army", 'P. Cornelius Scipio', 'infantry', 'figures differ: Livy 29.25.1-4 gives three counts for the army that sailed, from 10,000 foot and 2,200 horse to 35,000 in all', [
    ((206, 3, 1), 'tarraco', '', None, 'Tarraco (Livy 28.13.4)'),
    ((206, 4, 10), 'castulo_206', '', 'land', 'By Castulo and Baecula, gathering allies'),
    ((206, 4, 25), 'b_ilipa', 'PWC-55', 'land', 'Ilipa'),
    ((206, 7, 4), 'tarraco', '', 'land', "Back to Tarraco, a march of seventy days (Livy 28.16.9-10)"),
    ((206, 7, 16), 'ncarthage', '', 'land', 'By forced marches to New Carthage; from there to Syphax with two ships, and back (Livy 28.17.11-18.12; PWE-90)'),
    ((206, 8, 3), 'castulo_206', '', 'land', "Storms Iliturgi, five days from New Carthage (its site is argued: not placed), then takes Castulo (Livy 28.19.3-20.12; Lazenby p. 152, who notes Appian's 'Castax')"),
    ((206, 8, 15), 'ncarthage', '', 'land', 'New Carthage: his illness, and the mutineers from the Sucro (PWE-91)'),
    ((206, 10, 15), 'tarraco', '', 'land', 'Back to Tarraco; hands over Spain (Livy 28.35.12, 28.38.1)'),
    ((206, 11, 15), 'ostia', '', 'sea', 'To Rome with ten ships', {'inferred': True}),
    ((205, 6, 1), 'syracuse', '', 'sea', 'Consul: to Sicily, to make an army (Livy 29.1.1-18)'),
    ((205, 8, 28), 'messana', '', 'sea', 'Messana (Livy 29.7.1-2)'),
    ((205, 9, 1), 'locri', 'PWP-49', 'sea', 'Into Locri with the fleet; Hannibal draws off'),
    ((205, 9, 10), 'messana', '', 'sea', 'Back to Messana (Livy 29.8.5)'),
    ((204, 6, 15), 'lilybaeum', '', 'land', 'Army and fleet gather at Lilybaeum (Livy 29.24.7-11)'),
    ((204, 6, 25), 'cap_farina', 'PWE-94', 'sea', 'Lands at the Fair Promontory'),
    ((204, 7, 10), 'utica_camp', '', 'sea', 'Along the shore with the fleet to a camp a mile from Utica (Livy 29.28.11, 29.34.3)'),
    ((204, 8, 1), 'b_salaeca', 'PWC-56', 'land', "The cavalry ambush"),
    ((204, 9, 1), 'utica_camp', 'PWE-95', 'land', 'Forty days before Utica'),
    ((204, 10, 20), 'castra_cornelia', '', 'land', 'Winter on the headland (Livy 29.35.13-14)'),
    ((203, 4, 1), 'b_camps', 'PWC-57', 'land', 'The night attack on the two camps'),
    ((203, 4, 5), 'castra_cornelia', '', 'land', 'Back before Utica'),
    ((203, 5, 5), 'campi_magni', 'PWC-58', 'land', 'The Great Plains, on the fifth day'),
    ((203, 5, 25), 'tunes', 'PWP-50', 'land', 'Tunis occupied'),
    ((203, 6, 1), 'castra_cornelia', 'PWC-59', 'land', 'Hurries back: the wall of transports'),
    ((203, 7, 15), 'tunes', '', 'land', 'Tunis again; Carthage asks for terms (Livy 30.16.1-3)'),
    ((202, 8, 1), 'bagradas_towns', 'PWE-98', 'land', 'Up the Bagradas, storming the towns'),
    ((202, 10, 5), 'za_cam_rom', 'PWE-100', 'land', "Joined by Masinissa at a camp no source places, he moves to the town Livy calls Naraggara (Polybius's manuscripts: Margaron) and camps with water within a javelin's throw (Polybius 15.5.12-14; Livy 30.29.4, 30.29.9). Drawn at the Roman camp of the Zama illustration, 27 km east of Sidi Youssef, where the names index puts Naraggara (PWH-02, PWH-03)"),
    ((202, 10, 12), 'za_cam_rom', 'B7-2h', 'land', 'In camp before the battle')])
tr(S, 'T2h-HG', 'CAR', "Hasdrubal son of Gisgo's army", 'Hasdrubal son of Gisgo; in Spain with Mago', 'infantry', '70,000 foot, 4,000 horse, 32 elephants at Ilipa in Polybius (11.20.2); 30,000 foot and 3,000 horse before Utica (Livy 29.35.10)', [
    ((206, 4, 5), 'ilipa_car', 'PWE-89', None, 'Camp by Ilipa'),
    ((206, 4, 25), 'b_ilipa', 'PWC-55', 'land', 'Ilipa'),
    ((206, 5, 20), 'gades', '', 'land', 'To the sea and by ship to Gades (Livy 28.16.8)'),
    ((204, 9, 20), 'carthage', '', 'sea', 'In Africa: a new army raised near Carthage (Livy 29.35.9-11)', {'inferred': True}),
    ((204, 10, 10), 'b_camps', '', 'land', 'Camp near Utica when Syphax comes (Livy 29.35.11-12)'),
    ((203, 4, 1), 'b_camps', 'PWC-57', 'land', 'The camp burned'),
    ((203, 4, 10), 'carthage', '', 'land', 'Escapes toward Carthage (Polybius 14.6.1-3)', {'inferred': True}),
    ((203, 5, 5), 'campi_magni', 'PWC-58', 'land', 'The Great Plains')])
tr(S, 'T2h-SY', 'IND', "Syphax's Numidians", 'Syphax, king of the Masaesyli', 'cavalry', '50,000 foot and 10,000 horse (Livy 29.35.11), figures that are doubted', [
    ((204, 9, 25), 'cirta', '', None, 'His kingdom', {'inferred': True}),
    ((204, 10, 10), 'b_camps', '', 'land', 'Joins Hasdrubal before Utica (Livy 29.35.11-12)'),
    ((203, 4, 1), 'b_camps', 'PWC-57', 'land', 'His camp of reeds fired first'),
    ((203, 4, 20), 'abba', '', 'land', 'Halts at Abba; about to go home, he is met by 4,000 Celtiberians and persuaded to fight on (Polybius 14.6.12-7.6; Livy 30.7.3-9)', {'inferred': True}),
    ((203, 5, 5), 'campi_magni', 'PWC-58', 'land', 'The Great Plains'),
    ((203, 6, 22), 'b_syphax', 'PWC-60', 'land', 'Beaten and taken')])
tr(S, 'T2h-LM', 'ROM', 'Laelius and Masinissa', 'C. Laelius, with Masinissa', 'cavalry', "the Numidians and part of the Roman horse and foot (Polybius 14.9.2)", [
    ((203, 5, 8), 'campi_magni', '', None, 'Sent after Syphax from the Great Plains'),
    ((203, 6, 22), 'b_syphax', 'PWC-60', 'land', 'Syphax taken'),
    ((203, 6, 28), 'cirta', 'PWP-51', 'land', 'Cirta surrenders')])
tr(S, 'T2h-MS', 'IND', "Masinissa's Numidians", 'Masinissa, king of the Massylii', 'cavalry', "6,000 foot and 4,000 horse (Livy 30.29.4; Polybius 15.5.12 in Paton's text; Lazenby p. 219 reads Polybius as 6,000 horse)", [
    ((202, 9, 1), 'numidia_e', '', None, 'In his kingdom, securing it'),
    ((202, 9, 28), 'bagradas_towns', '', 'land', "Joins Scipio at his camp (Polybius 15.5.12; Livy 30.29.4): the place is not given; drawn where Scipio's last step stands", {'inferred': True}),
    ((202, 10, 5), 'za_cam_rom', 'PWE-100', 'land', 'With Scipio to the camp at Naraggara'),
    ((202, 10, 12), 'za_cam_rom', 'B7-2h', 'land', 'With Scipio before the battle')])
tr(S, 'T2h-HN', 'CAR', "Hanno's cavalry", 'Hanno son of Hamilcar', 'cavalry', 'about 4,000 horse (Livy 29.34.6)', [
    ((204, 7, 25), 'salaeca_town', '', None, 'Quartered in Salaeca'),
    ((204, 8, 1), 'b_salaeca', 'PWC-56', 'land', 'Drawn out and destroyed')])
tr(S, 'T2h-CF', 'CAR', 'The Carthaginian fleet', 'not named', 'naval', 'no figure in the passages read', [
    ((203, 5, 30), 'carthage', '', None, 'Puts out from Carthage (Polybius 14.10.6-9)'),
    ((203, 6, 1), 'utica_sea', 'PWC-59', 'sea', 'Tows away about sixty transports')])
tr(S, 'T2h-MG', 'CAR', "Mago's fleet and army", 'Mago', 'naval', '30 warships, 12,000 foot and about 2,000 horse at Genua (Livy 28.46.7)', [
    ((206, 5, 20), 'gades', '', None, 'Gades (Livy 28.16.13, 28.36.1-3)'),
    ((206, 10, 20), 'ncarthage', '', 'sea', 'A night attack on New Carthage, beaten off (Livy 28.36.4-13)'),
    ((206, 11, 10), 'gades', 'PWP-48', 'sea', 'Shut out of Gades; anchors at Cimbii nearby (Livy 28.37.1-2)'),
    ((206, 12, 1), 'mago_minorca', '', 'sea', 'By Pityusa (Ibiza) to the smaller Balearic island for the winter (Livy 28.37.3-9)'),
    ((205, 6, 15), 'genua', 'PWE-92', 'sea', 'Takes Genua'),
    ((205, 8, 1), 'savo', '', 'sea', 'Savo, among the Ligurians'),
    ((203, 6, 15), 'b_mago', 'PWC-61', 'land', 'Beaten in the land of the Insubres; recalled, he dies at sea')])
tr(S, 'T2h-RG', 'ROM', 'The Roman armies in Gaul', 'P. Quinctilius Varus, praetor, and M. Cornelius Cethegus, proconsul', 'infantry', 'four legions (Livy 30.18.1-2)', [
    ((203, 6, 15), 'b_mago', 'PWC-61', None, 'Beats Mago')])
tr(S, 'T2h-HA', 'CAR', "Hannibal's army", 'Hannibal', 'infantry', 'about 12,000 brought from Italy (Lazenby p. 215); 36,000 foot at Zama in the battle playback', [
    ((206, 3, 1), 'bruttium_pt', '', None, 'In Bruttium'),
    ((205, 9, 1), 'locri_siege', 'PWP-49', 'land', 'Comes up to save Locri, and draws off (Livy 29.7.3-10)'),
    ((204, 8, 1), 'croton', '', 'land', 'The territory of Croton (Livy 29.36.4, in 204; 30.19.11 and 30.20.6, in 203)'),
    ((203, 10, 20), 'leptis', 'PWE-96', 'sea', 'Lands at Leptis'),
    ((203, 11, 5), 'hadrumetum', '', 'land', 'Hadrumetum (Livy 30.29.1; Polybius 15.5.3)'),
    ((202, 9, 20), 'zama_town', 'PWE-99', 'land', 'Camp at Zama'),
    ((202, 10, 12), 'za_cam_car', 'B7-2h', 'land', 'A hill 30 stades from Scipio, with no water')])
leg(S, 'L1', '206: the end in Spain', (206, 3, 1), (206, 12, 31), 'Spring 206. Hasdrubal Barca is dead at the Metaurus; in Spain two Carthaginian generals stake everything on one more battle.')
leg(S, 'L2', '205 and 204: Sicily, Locri and the landing', (205, 1, 1), (204, 12, 31), 'Scipio, consul, has Sicily and leave to cross to Africa; Mago lands in Liguria to keep Italy alight.')
leg(S, 'L3', '203: the camps, the Great Plains, Syphax; Hannibal recalled', (203, 1, 1), (203, 12, 31), 'Spring 203: two armies lie in camps of wood and reeds, seven miles from Scipio.')
leg(S, 'L4', '202: to Zama', (202, 1, 1), (202, 10, 15), '202: the armistice is broken, and Hannibal is in Africa.')

# ================================================================ the names index: two proposed rows that are not Pleiades points
from punic_p5_common_2026_12_03 import NEW
NEW.append(('PN-GERUNIUM', 'Gerunium (Gereonium)', 'between Dragonara and Casalnuovo Monterotaro (Lazenby); or near Casacalenda (Barrington)', 41.665, 15.145, 12000, 'disputed',
            "Polybius 3.100.3: 200 stades from Luceria. Lazenby p. 71 puts it between Dragonara and Casalnuovo Monterotaro; Pleiades 442599 'Gereonium?' is near Casacalenda (41.752, 14.890). PWH-54, for Morgan", '442599'))

# ================================================================ hypotheses (the ids Session 8-9 proposed, kept for the same questions; new ones from PWH-112)
D08 = 'Morgan\'s rule D-08 (2 Dec 2026): Lazenby and Goldsworthy agree'
hyp('PWH-51', 'Decided (by the rule D-08)', 'Where did Hannibal cross the Apennines in 217?',
    'a) the Porretta pass, on the road from Bologna to Pistoia (Lazenby pp. 60-61, probably; Goldsworthy p. 184, probably); b) the Collina pass (Goldsworthy p. 184, perhaps); c) no ancient source names a pass (Polybius 3.78.6; Livy 22.2.1-2)',
    'a) the Porretta road, as one point with a 15 km circle; inferred, low', D08 + ' on the Porretta as the probable way.', 'PWE-65; T2c1-HA', 'S196; S227; S226; S199',
    'The point is the watershed on today\'s SS64, not checked against a gazetteer (none could be reached on 3 Dec 2026).')
hyp('PWH-53', 'Proposed', 'Where was the pass out of the Falernian plain (Polybius: by the hill Eribianus; Livy: Callicula)?',
    "a) by Pietravairano and the pass of Borgo S. Antonio (Lazenby p. 70: 'one plausible theory'); b) unknown: the names index has PN-CALLICULA with no point; Goldsworthy p. 194 names no place",
    'a) as one point with a 10 km circle; inferred, low; both ancient names in the pane', 'Lazenby alone gives a place; Goldsworthy is silent and does not differ.', 'PWC-31; T2c2-HA; T2c2-RO; PN-CALLICULA', 'S196; S227; S226; S199',
    'For Morgan: confirm, or draw no point. The point of the modern village is to check against a gazetteer. Walbank vol. I on 3.92 was not read.')
hyp('PWH-54', 'Decided (Morgan, 3 Dec 2026, D-45)', 'Where was Gerunium, Hannibal\'s winter quarters of 217/216?',
    "a) between Dragonara and Casalnuovo Monterotaro (Lazenby p. 71), about 24 km from Luceria; b) near Casacalenda, at Gerione (Pleiades 442599 'Gereonium?', after the Barrington Atlas), about 46 km from Luceria. Polybius 3.100.3 gives 200 stades (about 35 km) from Luceria; Goldsworthy p. 195 gives no place",
    "a) Lazenby's, with a 12 km circle; inferred, low; b) as a dagger", "Morgan, 3 Dec 2026 (D-45): 'Use Lazenby'. The book rule: Lazenby gives a place and Goldsworthy is silent. Neither reading matches Polybius's distance.", 'PWP-28; T2c2-HA; PN-GERUNIUM', 'S196; S226; S199; S186',
    'Decided. The two modern places are not checked against a gazetteer. Walbank vol. I on 3.100 was not read.')
hyp('PWH-55', 'Decided (Morgan, 3 Dec 2026, D-46)', 'By which road did Hannibal march on Rome in 211?',
    "a) through Samnium, by the Paeligni, Sulmo, Alba, the Marsi, Amiternum, Reate and Eretum: Coelius's route in Livy 26.11.10-13, which Lazenby pp. 121-122 takes as the true road out, agreeing with Polybius 9.5.8 ('through Samnium'); b) by the Latin Way: Cales, Casinum, Fregellae, Frusino, Labici, Tusculum, Gabii (Livy 26.9); Goldsworthy p. 234 gives no road",
    "a) Coelius's route as Lazenby reads it; every waypoint inferred, low; b) as a dagger on the Latin Way", "Morgan, 3 Dec 2026 (D-46): 'Use Lazenby'. The book rule: Lazenby gives a reading and Goldsworthy is silent. Session 8-9 had proposed b); this changes it.", 'PWE-82; T2e-HA', 'S196; S227; S226; S199',
    'Decided. Livy 26.7-11 was read in Session 8-9, not again here.')
hyp('PWH-56', 'Decided (by the rule D-08) for the year; the places Proposed', 'When and where were the Scipios killed?',
    "The year: a) 211 (Goldsworthy pp. 251-253; Lazenby pp. 129-131); b) 212 (Livy 25.32-36). The places: Publius 'perhaps as far as Castulo' (Lazenby p. 130, from Appian, Iberica 16); Gnaeus at Ilorci (Pliny, as Lazenby p. 131 cites him), 'plausibly' Lorqui; Livy names only 'Amtorgis', not located",
    '211; Publius about Castulo with a 40 km circle; Gnaeus at Lorqui with a 20 km circle; all inferred, low', D08 + ' on 211. The places are Lazenby\'s; Goldsworthy gives none.', 'PWC-44; PWC-45; T2e-SC; T2e-PS; T2e-HB; T2e-MG', 'S227; S203; S199; S226',
    'Pliny, Natural History 3.9, was not read. Lorqui is 200 km from Castulo: the two deaths lie far apart on the map, as Lazenby\'s readings put them.')
hyp('PWH-57', 'Decided (by the rule D-08)', 'In which year did New Carthage fall?', 'a) 209 (Goldsworthy p. 271; Lazenby p. 135; Polybius\'s order); b) 210 (Livy 26.41-51)', '209; Livy\'s year in the pane', D08 + '.', 'PWP-46', 'S196; S227; S199; S226', '')
hyp('PWH-58', 'Proposed', 'By which pass did Hasdrubal cross the Alps in 207?',
    'No source names it. Livy 27.39.6-7: through the Arverni and by the way his brother had opened; Appian, Hannibalic War 52: by Hannibal\'s pass; Goldsworthy p. 239 and Lazenby pp. 181-182 name none',
    'No line over the Alps: a step in Gaul and a step at Placentia, the route between them not drawn', 'No source gives the pass; Morgan\'s route for Hannibal (the Clapier) is itself inferred.', 'PWE-86; T2f-HB', 'S227; S203; S199; S226', 'Lazenby pp. 180-183 were read only at the passages on Placentia and the letter.')
hyp('PWH-60', 'Proposed', "How many days did Nero's march to Sena take?", 'a) not given: about 250 miles (Goldsworthy p. 240); b) six days back (Livy 27.50.1), over more than 472 km, which Lazenby p. 190 finds very hard to believe; c) seven days out (the Penguin note, no source)', "'About a week': the steps run 13 to 20 June as an order only; the days in the pane",
    'Livy gives no count for the way out.', 'PWE-88; T2f-NP', 'S227; S202; S199', 'The drawn pace, about 55 km a day, is what 250 miles in a week needs.')
hyp('PWH-61', 'Decided (by the rule D-08)', 'Where did Scipio land in 204?',
    "a) the Promontory of the Fair One, Cap Farina or Ras Sidi Ali el Mekki (Livy 29.27.12; Goldsworthy p. 291; Lazenby p. 204); b) the Emporia, far to the south, which Livy 29.25.12 says he had named to his pilots; c) driven by storm to Aegimurus (Coelius, in Livy 29.27.14-15)",
    'a) Cap Farina; stated (Livy names the cape and the landing)', D08 + '.', 'PWE-94; T2h-SC; PN-PULCHRI-PR', 'S227; S199; S226', '')
hyp('PWH-62', 'Decided (by the rule D-08)', 'Where were the Great Plains?',
    "a) the plain of Souk el Khemis (Bou Salem) on the middle Bagradas (Goldsworthy p. 295, probably; Lazenby p. 209, probably); b) Pleiades' point for the plain (315066), 11 km west-south-west, which the names index used until 3 Dec 2026",
    'a) with a 15 km circle; inferred, low', D08 + '.', 'PWC-58; PN-CAMPI-MAGNI', 'S196; S227; S199; S226', "Done: Morgan agreed on 3 Dec 2026 (D-49) and the names index row PN-CAMPI-MAGNI now stands at Bou Salem (pipeline/punic_p5_decisions_2026_12_03.py).")
hyp('PWH-112', 'Proposed', 'Where was Centenius\'s cavalry destroyed, a few days after Trasimene?',
    "a) by the Plestine marsh in Umbria, on the plain of Colfiorito (Appian, Hannibalic War 9-11); b) the 'Umbrian lake' near Assisi (Lazenby p. 65 and n. 27, probably); c) no place (Polybius 3.86.1-5; Livy 22.8.1; Goldsworthy p. 190)",
    'One point at the Plestine lake with a 25 km circle that takes in Assisi; inferred, low', 'Appian is the only ancient writer to give a place, and Lazenby\'s lies 22 km from it.', 'PWC-30; T2c2-MA; T2c2-CE; PN-PLESTINUS', 'S196; S227; S203; S226; S199',
    "Lazenby's note 27 cites De Sanctis and Walbank I pp. 420-421 (neither read); the bibliographic note in his reprint reports Alfieri (1986) arguing for Appian's Plestine lake, without endorsing it (read by the audit of 3 Dec). Appian makes Centenius a private citizen with 8,000 men sent from Rome, and has Hannibal himself attack in front: neither Polybius nor Livy supports that.")
hyp('PWH-113', 'Proposed', 'Where was Gracchus killed in 212?', "a) at 'the Old Plains' (Campi Veteres) in Lucania, not located (Livy 25.16.5-24); b) by the Calor near Beneventum (Livy 25.17.1-3); Lazenby p. 113 gives both",
    'a) a point in Lucania with a 60 km circle; inferred, low; b) as a dagger by Beneventum', 'Livy tells a) as his main account; no modern book read fixes the place.', 'PWC-42; T2e-GR', 'S227; S226', '')
hyp('PWH-114', 'Decided (Morgan, 3 Dec 2026, D-48)', 'In which year did Bomilcar land reinforcements at Locri?', 'a) 215 (Livy 23.41.10-12; Lazenby p. 98; Goldsworthy p. 238); b) 214 (Goldsworthy p. 226, against his own p. 238)', '215',
    'Morgan, 3 Dec 2026 (D-48): "Livy and Lazenby". Livy tells it under 215 and Lazenby follows; Goldsworthy gives 214 on p. 226 and 215 on p. 238 (the audit of 3 Dec).', 'PWE-77; T2e-BO', 'S227; S226; S199', 'Decided: 215; 214 in the pane as the other reading.')
hyp('PWH-115', 'Proposed', 'Who won at Canusium in 209?',
    "a) no clear winner: 'confused and indecisive' (Goldsworthy p. 236); the victory 'doubtful', and Marcellus was blamed at Rome for two defeats (Lazenby p. 175, from Livy 27.21.3); b) Marcellus, on the third day, with 8,000 enemy dead (Livy 27.14)",
    'a) no winner shown (a grey mark, out of the wins); Livy\'s account in the callout', D08 + ' that it was not a clear Roman victory.', 'PWC-50', 'S227; S199; S226', '')
hyp('PWH-116', 'Proposed', 'When did Tarentum fall to Hannibal?',
    "a) in the winter of 213/212 (Lazenby p. 110: Polybius 8.34.13 and Livy 25.11.20 both put him back in winter quarters after it); b) 212 (Goldsworthy p. 395; the majority of Livy's sources, 25.11.20); c) 213 (others of Livy's sources)",
    "Printed 'winter 213/212'; the step shown in February 212", 'Lazenby\'s winter and Goldsworthy\'s 212 both fit the first weeks of 212.', 'PWP-40', 'S196; S227; S226; S199', '')
hyp('PWH-117', 'Decided (Morgan, 3 Dec 2026, D-53 a)', 'In which year did the Scipios retake Saguntum?',
    "a) about 212 (Lazenby pp. 109, 129: 212 or 211, counting Livy's 'eighth year' from the town's fall in 219); b) 214, where Livy tells it (24.42.9-11); Goldsworthy gives no year",
    "a) shown about 212; Livy's year in the pane", "Morgan, 3 Dec 2026 (D-53 a): add the row, in 212. The book rule: Lazenby gives a year and Goldsworthy is silent.", 'PWP-57; T2e-SC', 'S227; S226; S199', '')
hyp('PWH-118', 'Decided (Morgan, 3 Dec 2026, D-53 b)', 'Who retook Arpi, and when?',
    "a) the consul of 213, the dictator's son (Livy 24.45-47; Lazenby p. 105); b) the father, near the end of his year of office, in the winter of 214/213 (as Goldsworthy p. 228 reads)",
    'a) the son, 213', "Morgan, 3 Dec 2026 (D-53 b): keep the son. The two books differ, so the rule brought both to him.", 'PWP-39; T2e-FA', 'S227; S226; S199', '')
hyp('PWH-119', 'Decided (Morgan, 3 Dec 2026, D-53 c)', 'Who took Cirta in 203?',
    'a) Masinissa rode ahead and the town surrendered to him, Laelius following (Livy 30.12.6-8; Lazenby p. 212); b) Laelius moved on Cirta and took it (Goldsworthy p. 297)',
    'a) Masinissa', "Morgan, 3 Dec 2026 (D-53 c): keep Masinissa. The two books differ.", 'PWP-51; T2h-LM', 'S227; S226; S199', '')
hyp('PWH-120', 'Decided (Morgan, 3 Dec 2026, D-53 d)', 'What did Hannibal do at Luceria in 217?',
    'a) laid its land waste (Polybius 3.88.5; Lazenby p. 68); b) captured the colony (Goldsworthy p. 193)',
    'a) the land laid waste; no change of control', "Morgan, 3 Dec 2026 (D-53 d): keep 'laid waste'. The two books differ; Polybius does not support a capture.", 'T2c2-HA; PN-LUCERIA', 'S196; S226; S199', '')
hyp('PWH-121', 'Decided (Morgan, 3 Dec 2026, D-53 e)', 'How long was Hannibal in the marshes of the Arno?',
    "a) four days and three nights (Livy 22.2.7; Lazenby p. 61, citing Polybius 3.79.8); b) three days and nights (Goldsworthy p. 184; Paton's translation of Polybius)",
    'a) four days and three nights', "Morgan, 3 Dec 2026 (D-53 e): four days. The two books differ.", 'PWE-65; T2c1-HA', 'S196; S227; S226; S199', '')
hyp('PWH-122', 'Decided (Morgan, 3 Dec 2026, D-53 f)', 'Where was Servilius when Trasimene was fought?',
    "a) about Ariminum (Polybius 3.86.1-3); b) already on the march south to join Flaminius, probably by the Flaminian Way, and then falling back (Lazenby p. 65; Goldsworthy pp. 190-191)",
    'At Ariminum on 16 June, when he sends the horse ahead; one step on the Flaminian Way on 22 June, inferred, low, 40 km', "Morgan, 3 Dec 2026 (D-53 f): add the step. The two books agree that he was marching.", 'T2c2-RO', 'S196; S226; S199', '')
# PWH-14 (Baecula) is not proposed here any more: Morgan decided it on 3 Dec 2026 (D-47) and pipeline/punic_p5_decisions_2026_12_03.py wrote the
# decision to the workbook (Hypotheses PWH-14, Decided, b) near Bailen; names index PN-B-BAECULA and PN-BAECULA).

if __name__ == '__main__':
    probs = run([('2c1', '2c1'), ('2c2', '2c2'), ('2e', '2e'), ('2f', '2f'), ('2h', '2h')])
    sys.exit(1 if probs else 0)
