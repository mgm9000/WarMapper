"""C-4 of Morgan's map review of Chapter 2 (claude/punic-wars-map-review-ch2-prompts.md): `pw2-hannibal-march` (2a), HM1 to HM8.
Safe to run any number of times: every row is found by its id and written with the same values; a new row is added once.

    python3 pipeline/punic_c4_hannibal_march_2026_12_06.py
    ITINERE=<itinere_roads.geojson> python3 pipeline/punic_c4_hannibal_march_2026_12_06.py --coast    # Hamilcar's march along the coast
    ITINERE=<itinere_roads.geojson> python3 pipeline/route_infer.py --routes RPW-T2a-HC-03,RPW-T2a-HC-04,RPW-T2a-HS-02 --write
    python3 tools/export_battles.py && python3 tools/build.py && python3 tools/export_battles.py --check && python3 tools/consistency_check.py

HM1 (reported first, 6 Dec 2026; Morgan's answers the same morning: "237 only", "Short prologue", "March, then cross", "Keep '221 to 218'").
Read on the Mac (printed pages): Polybius 2.1.5-9, 2.13.1-2, 2.36.1-3, 3.11.5-7, 3.13.3-7 (Paton); Diodorus 25.8, 25.10.1-4, 25.12, 25.15
(Loeb vol. XI, pp. 155-159); Appian, Iberica 5 and Hannibalica 2 (Loeb, p. 147); Livy 21.1.4, 21.2-4, 21.5.3-4, 30.35.10 (Penguin pp. 23-27,
664); Walbank I, pp. 151-152, 167; Lazenby, Hannibal's War, pp. 20-21, 129, 227; Goldsworthy pp. 137, 147, 156 and n. 23 (p. 379).
  - Every source has Hamilcar cross at the straits in 237; Polybius names Hannibal, aged nine, with him; Appian and Diodorus name Gades.
    No source describes the way along Africa: Walbank sets the march (Gsell, Lenschau) against the coasting voyage (Meltzer, from Diodorus
    25.10.1). Morgan: the march, then the crossing (PWH-125, decided); the voyage is a dagger.
  - Livy alone (21.3.2-4.2) has Hannibal sent back to Spain at Hasdrubal's request, with no year, and contradicts it at 30.35.10; Diodorus
    25.10.4 has Hannibal at Acra Leuce in winter 229/8. Morgan: 237 only; Livy's reading a dagger and a line in the pane (PWH-126).
  - The prologue: a new force, Hamilcar (T2a-HC), from Carthage along the African coast to the straits and over to Gades (237); in winter
    229/8 before Helice (perhaps Ilici, Elche: Diodorus 25.10.3-4; the place is PWH-124, proposed) he is routed and drowns, and his army joins
    Hasdrubal (T2a-HS), who comes to Acra Leuce, takes the command (Diodorus 25.12) and founds New Carthage (about 228: Polybius 2.13.1;
    Walbank p. 167); in 221 Hasdrubal is murdered and his army becomes Hannibal's (Polybius 2.36.1-3, 3.13.3-4). The years between pass by
    three skips, each with a note, so the prologue plays in a few seconds; on the time bar it takes a small share (`lead`, with the
    playback's focus on 221 to 218). Every new row is inferred and low except Gades (Appian, Diodorus) and New Carthage (Polybius), stated.
HM2: a clash for the Olcades' town (PWC-79 on PWE-44; Althaea in Polybius 3.13.5, Cartala in Livy 21.5.4; not located: a 40 km circle on
     the people's area, PWH-76), disputed, so it carries a dagger.
HM5: trail_keep on T2a-HA from the Ebro (PWE-47) to the Ticinus (PWC-25), as C-2 built it (SR-61; Morgan, 5 Dec 2026: "Approve, Punic Wars").
HM6 to HM8: the camera plan (SR-54, with C-3's margin): Carthage to Gades at 200 km; Spain at 100 km from 237 to 218; the march from the Ebro
     at 100 km; the Rhone (the crossing and the cavalry skirmish) at 20 km; October (the Alps, Scipio back to Pisa, Gnaeus to Spain) at 100 km;
     the plain of the Po from 12 Nov at 50 km and the Trebia camps at 20 km.
New ids: units PW-T2a-HC, PW-T2a-HS; assignments A549, A550; positions T2a-HC-01 to 04, T2a-HS-01, 02; routes RPW-T2a-HC-02 to 04,
RPW-T2a-HS-02; events PWE-155 to 157; clash PWC-79; hypotheses PWH-124 to 126. No rating raised; no existing position moved."""
import json
import os
import sys
import openpyxl

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W = os.path.join(ROOT, 'data', 'WarMapper battle data', 'Punic Wars.xlsx')
PB, CAMP = 'pw2-hannibal-march', 'PUN2-A'
WHO = "Proposed by Claude (Opus 5.5) in C-4, 6 Dec 2026, after Morgan's answers on HM1 (\"237 only\", \"Short prologue\", \"March, then cross\")"
TB = "The playback's ordering inside the year or season the sources give; never printed as a day."
T0 = '-0236-06-01'

# --- HM1: the prologue's rows ---------------------------------------------------------------------------------------------------------------
UNITS = [
    {'unit_id': 'PW-T2a-HC', 'unit_name': "Hamilcar's army", 'map_label': 'Hamilcar', 'side_id': 'PUN-CAR', 'nation': 'Carthage', 'branch': 'Infantry',
     'echelon': 'Army', 'source_ids': 'S196; S215; S203; S202; S225; S226; S199', 'sourced?': 'yes',
     'notes': ("C-4 (6 Dec 2026; Morgan, HM1): the army Carthage sent to Spain with Hamilcar Barca in 237, his son Hannibal, aged nine, with him "
               "(Polybius 2.1.5-6, 3.11.5-7). Size: no figure in the sources read.")},
    {'unit_id': 'PW-T2a-HS', 'unit_name': "Hasdrubal's army (Hamilcar's son-in-law)", 'map_label': 'Hasdrubal (son-in-law)', 'side_id': 'PUN-CAR',
     'nation': 'Carthage', 'branch': 'Infantry', 'echelon': 'Army', 'source_ids': 'S196; S215; S202; S225; S226; S199', 'sourced?': 'yes',
     'notes': ("C-4 (6 Dec 2026): the army in Spain under Hasdrubal, Hamilcar's son-in-law (not Hannibal's brother Hasdrubal, PW-T2a-HD), from "
               "Hamilcar's death in winter 229/8 to his own murder in 221 (Polybius 2.1.9, 2.36.1; Diodorus 25.12). Size: Diodorus 25.12 gives "
               "figures, not drawn.")},
]
ASSIGNS = [
    {'assign_id': 'A549', 'unit_id': 'PW-T2a-HC', 'commander': 'Hamilcar Barca; his son Hannibal, aged nine, with him (Polybius 2.1.6)',
     'strength / equipment': 'no figure in the sources read', 'valid_from': T0, 'valid_to': '-0228-12-01',
     'source_ids': 'S196; S215; S203', 'notes': 'C-4 row (track T2a-HC): the prologue of 2a, 237 to 229/8.'},
    {'assign_id': 'A550', 'unit_id': 'PW-T2a-HS', 'commander': "Hasdrubal, Hamilcar's son-in-law",
     'strength / equipment': 'Diodorus 25.12 gives figures for his army; not drawn', 'valid_from': '-0228-12-01', 'valid_to': '-0220-03-01',
     'source_ids': 'S196; S215', 'notes': 'C-4 row (track T2a-HS): the prologue of 2a, 229/8 to 221.'},
]
POS = [   # pos_id, unit, date, lat, lon, precision_m, method, confidence, activity, place, basis, sources, pages, precision, season, callout
    ('T2a-HC-01', 'PW-T2a-HC', T0, '-0236-07-15', 36.85306, 10.32306, 5000, 'inferred', 'low',
     'Hamilcar sets out for Spain with his army and his son Hannibal, aged nine',
     'Carthage', 'Carthage (PN-CARTHAGO): Carthage sends him (Polybius 2.1.5); no source says where the army set out from',
     'S196; S202', 'S196 2.1.5-6, 3.11.5-7; S202 21.1.4 (p. 23)', 'year', None, None),
    ('T2a-HC-02', 'PW-T2a-HC', '-0236-09-20', None, 35.785, -5.81, 30000, 'inferred', 'low',
     'At the straits, ready to cross', "The African shore of the straits, near modern Tangier",
     ("Polybius 2.1.6 has him cross at the Pillars of Heracles, Appian (Iberica 5) the straits to Gades; that he marched along the African coast "
      "to them is Gsell's and Lenschau's reading (Walbank pp. 151-152), chosen by Morgan on 6 Dec 2026 (PWH-125); the point on the shore is not in a source"),
     'S196; S203; S225', 'S196 2.1.6; S203 Iberica 5 (p. 147); S225 pp. 151-152', 'year', None,
     ("Hamilcar marches west along the African coast to the straits. No source describes the way: this is the reading of Gsell and Lenschau "
      "(Walbank pp. 151-152); Meltzer, from Diodorus 25.10.1, has the army go by sea (†).")),
    ('T2a-HC-03', 'PW-T2a-HC', '-0236-10-01', None, 36.52928, -6.29312, 1000, 'stated', 'medium',
     'Over the straits to Gades', 'Gades (modern Cadiz)',
     'Appian, Iberica 5 (p. 147): he crossed the straits to Gades; Diodorus 25.10.1 (p. 155): Gadeira. Point: names index PN-GADES',
     'S203; S215; S196', 'S203 Iberica 5 (p. 147); S215 25.10.1 (p. 155); S196 2.1.6', 'year', None,
     ("With his army and his son Hannibal, aged nine, Hamilcar crosses the straits to Gades (Polybius 2.1.6; Appian, Iberica 5; Diodorus 25.10.1). "
      "No source says how he came to the straits: overland along Africa, as drawn, or by sea along the coast (†).")),
    ('T2a-HC-04', 'PW-T2a-HC', '-0228-12-01', '-0228-12-15', 38.2669, -0.6984, 30000, 'inferred', 'low',
     'Besieging Helice: routed by the king of the Orissi; Hamilcar drowns in a river in flood',
     'Before Helice, perhaps Ilici (modern Elche); not located',
     ("Diodorus 25.10.3-4 (p. 157): before Helice, with most of his army wintering at Acra Leuce; Helice perhaps Ilici, Elche (the Loeb note; "
      "Walbank p. 152, winter 229/8). Livy 24.41.3 puts it near Castrum Album, Alicante or in the Sierra Morena near Castulo (Lazenby p. 129): a "
      "dagger (PWH-124). Goldsworthy p. 137: an ambush by the Oretani; no place"),
     'S215; S225; S226; S199', 'S215 25.10.3-4 (p. 157); S225 p. 152; S226 pp. 21, 129; S199 p. 137', 'season', 'winter 229/228', None),
    ('T2a-HS-01', 'PW-T2a-HS', '-0228-12-15', None, 38.3452, -0.4810, 10000, 'stated', 'low',
     'Hasdrubal comes to Acra Leuce and is acclaimed general', 'Acra Leuce (modern Alicante, perhaps)',
     'Diodorus 25.12 (p. 157): on news of the disaster Hasdrubal broke camp and made for Acra Leuce, where the army acclaimed him; Acra Leuce is Alicante in the Loeb note and in Walbank p. 152, not certain',
     'S215; S225; S196', 'S215 25.12 (pp. 157-159); S225 p. 152; S196 2.1.9', 'season', 'winter 229/228', None),
    ('T2a-HS-02', 'PW-T2a-HS', '-0227-04-01', '-0220-03-01', 37.60279, -0.98795, 1000, 'stated', 'medium',
     'Hasdrubal founds New Carthage', 'Carthago Nova (modern Cartagena)',
     'Polybius 2.13.1-2: Hasdrubal founds the city some call Carthage and others the New Town; about 228 (Walbank p. 167; Diodorus 25.12). Point: names index PN-CARTHAGO-NOVA',
     'S196; S215; S225; S226', 'S196 2.13.1-2; S215 25.12 (p. 159); S225 p. 167; S226 p. 21', 'year', None,
     ("Hasdrubal founds New Carthage on its harbour, well placed for Spain and for Africa (Polybius 2.13.1-2; about 228: Walbank p. 167). He rules "
      "for eight years, more by friendship with the chiefs than by war (Polybius 2.36.1-2).")),
]
TRACKS = [   # track_id, unit, rows, label, end_state, end_into, end_text, end_sources, origin, origin_track, origin_text, origin_sources
    ('T2a-HC', 'PW-T2a-HC', 'T2a-HC-01; T2a-HC-02; T2a-HC-03; T2a-HC-04', 'Hamilcar', 'merges', 'T2a-HS',
     ("Hamilcar is routed before Helice in winter 229/8 and drowns in a river in flood; his sons Hannibal and Hasdrubal reach Acra Leuce, where "
      "most of the army is wintering (Diodorus 25.10.3-4; Polybius 2.1.7-8). Where he fell is not certain (†)."),
     'S215; S196', None, None, None, None),
    ('T2a-HS', 'PW-T2a-HS', 'T2a-HS-01; T2a-HS-02', 'Hasdrubal (son-in-law)', 'merges', 'T2a-HA',
     ("Hasdrubal is murdered in his lodging by a Celt in 221, after eight years in command (Polybius 2.36.1; Livy 21.2.6). The army chooses "
      "Hannibal as its general (Polybius 3.13.3-4)."),
     'S196; S202',
     'arrives', None,
     ("Hamilcar's son-in-law and chief naval officer comes to Acra Leuce on the news of the disaster and is acclaimed general by the army and by "
      "Carthage (Diodorus 25.12; Polybius 2.1.9)."),
     'S215; S196'),
]
HA_ORIGIN = ('continues', 'T2a-HS',
             ("The army in Spain chooses Hannibal, Hamilcar's elder son, aged 26, as its general, and the people of Carthage ratify the choice "
              "(Polybius 3.13.3-4; Goldsworthy p. 137)."), 'S196; S199')
ROUTES = [   # route_id, unit, kind, from, to
    ('RPW-T2a-HC-02', 'PW-T2a-HC', 'land', 'T2a-HC-01', 'T2a-HC-02'),
    ('RPW-T2a-HC-03', 'PW-T2a-HC', 'sea', 'T2a-HC-02', 'T2a-HC-03'),
    ('RPW-T2a-HC-04', 'PW-T2a-HC', 'land', 'T2a-HC-03', 'T2a-HC-04'),
    ('RPW-T2a-HS-02', 'PW-T2a-HS', 'land', 'T2a-HS-01', 'T2a-HS-02'),
]
EVENTS = [
    dict(event_id='PWE-155', time_earliest='-0236-01-01', time_latest='-0236-12-31', name='Hamilcar crosses to Spain with Hannibal',
         summary=("Carthage sends Hamilcar Barca to Spain with an army; his son Hannibal, aged nine, goes with him, after swearing at the altar never to "
                  "be a friend to Rome. He crosses at the straits to Gades. How he came to the straits is not in the sources."),
         pos_ids=None, source_ids='S196; S215; S203; S202; S225; S226; S199', playback_at='-0236-10-01',
         date_precision='year',
         notes=("Sources with pages: Polybius 2.1.5-6, 3.11.5-7; Diodorus 25.10.1 (Loeb p. 155); Appian, Iberica 5 (p. 147); Livy 21.1.4 (p. 23); "
                "Walbank pp. 151-152; Lazenby, Hannibal's War, pp. 20-21; Goldsworthy pp. 137, 147. The sources or the scholars differ (†). See "
                "PWH-125 (the way to the straits) and PWH-126 (Livy's second coming). C-4 (6 Dec 2026). The bridge row PWE-153 (PUN-BR) tells the same.")),
    dict(event_id='PWE-156', time_earliest='-0228-10-01', time_latest='-0227-02-28', name='Hamilcar killed; Hasdrubal takes the command',
         summary=("Besieging Helice, Hamilcar is routed by the king of the Orissi and drowns in a river in flood; his sons reach Acra Leuce. "
                  "Hasdrubal, his son-in-law, is acclaimed general."),
         pos_ids='T2a-HC-04', source_ids='S196; S215; S202; S225; S226; S199', playback_at='-0228-12-01',
         date_precision='season', season='winter 229/228',
         notes=("Sources with pages: Polybius 2.1.7-9; Diodorus 25.10.3-4, 25.12 (Loeb p. 157); Livy 21.2.1-3 (p. 24), 24.41.3; Walbank p. 152; "
                "Lazenby, Hannibal's War, pp. 21, 129; Goldsworthy p. 137 (229; an ambush by the Oretani). The sources or the scholars differ (†). "
                "See PWH-124. C-4 (6 Dec 2026). The bridge row PWE-154 (PUN-BR) tells the same.")),
    dict(event_id='PWE-157', time_earliest='-0227-01-01', time_latest='-0227-12-31', name='Hasdrubal founds New Carthage',
         summary='Hasdrubal founds New Carthage, on a fine harbour facing Africa.',
         pos_ids='T2a-HS-02', source_ids='S196; S215; S225; S226', playback_at='-0227-04-01', date_precision='year',
         notes=("Sources with pages: Polybius 2.13.1-2; Diodorus 25.12 (Loeb p. 159); Walbank p. 167 (about 228); Lazenby, Hannibal's War, p. 21. "
                "C-4 (6 Dec 2026).")),
]
HYPS = [
    dict(hypothesis_id='PWH-124', question='Where was Hamilcar killed, in winter 229/228?',
         reading_a=("a) Before Helice, which he was besieging, perhaps Ilici (modern Elche): Diodorus 25.10.3-4 (Loeb p. 157 and its note); Walbank "
                    "p. 152 (winter 229/8; Tzetzes names the river the Iber)."),
         reading_b=("b) Near Castrum Album (Livy 24.41.3), usually taken for Alicante, Diodorus's Acra Leuce; Lazenby p. 129 notes it may have been "
                    "in the Sierra Morena near Castulo."),
         reading_c=('c) Not placed: Goldsworthy p. 137 (an ambush by the Oretani, 229); Lazenby p. 21 (probably winter 229/8); Polybius 2.1.8 '
                    '(in battle against a warlike people).'),
         evidence_for='Diodorus is the only account with a place; the Loeb note and Walbank take Helice for Ilici (Elche), 20 km from Acra Leuce.',
         evidence_against='Neither modern book chooses a place; Livy\'s Castrum Album may be near Castulo, about 270 km west.',
         adopted_reading='a) drawn before Helice (Elche), inferred, low, 30 km; near Castulo a dagger',
         adopted_because='C-4 (6 Dec 2026): the one ancient account with a place; proposed, for Morgan (register D-81).',
         confidence='low', status='Proposed', reviewed_on='2026-12-06', rows='T2a-HC-04; PWE-156',
         source_ids='S215; S225; S226; S199; S196; S227',
         next_step="Morgan's call (D-81). Not read: Livy 24.41 on the page in the Penguin; Tzetzes; Zonaras 8.19.",
         history='Proposed by C-4 (Opus 5.5, 6 Dec 2026).', alt_playback=PB, alt_kind='site',
         alt_readings='Castrum Album near Castulo (Lazenby p. 129): 38.03647, -3.62398', alt_from='-0228-12-01', alt_to='-0227-01-15'),
    dict(hypothesis_id='PWH-125', question='How did Hamilcar\'s army come from Carthage to the straits in 237?',
         reading_a=("a) Overland along the African coast, crossing at the straits to Gades: Gsell and Lenschau, as Walbank pp. 151-152 gives them; "
                    "Polybius 2.1.6 (at the Pillars of Heracles); Appian, Iberica 5 and Hannibalica 2 (across the straits to Gades)."),
         reading_b=("b) By sea along the coasts of Numidia and Mauretania and through the straits: Meltzer, from Diodorus 25.10.1 (Walbank p. 151)."),
         reading_c='c) Lazenby (Hannibal\'s War pp. 20-21) and Goldsworthy (p. 137) give no route.',
         evidence_for='Polybius and Appian name the crossing at the straits, which implies the army came to them by land.',
         evidence_against='Diodorus 25.10.1 has him range by sea as far as the Pillars and Gadeira; no source describes the march.',
         adopted_reading='a) the march along the coast, then the crossing to Gades, inferred, low; b) a dagger',
         adopted_because='Morgan, 6 Dec 2026 (C-4, HM1): "March, then cross".', confidence='low', status='Decided', decided_by='Morgan',
         decided_on='2026-12-06', reviewed_on='2026-12-06', rows='RPW-T2a-HC-02; RPW-T2a-HC-03; T2a-HC-02',
         source_ids='S196; S203; S215; S225; S226; S199', next_step='Decided. Gsell and Meltzer not read (cited through Walbank).',
         history='Proposed and decided in C-4 (6 Dec 2026).', alt_playback=PB, alt_kind='route',
         alt_readings=('By sea along the African coast (Meltzer, from Diodorus 25.10.1): 36.95, 10.20; 37.10, 9.00; 37.05, 6.50; 36.95, 4.00; '
                       '36.30, 1.00; 35.60, -2.00; 35.85, -5.40; 36.45, -6.20 @ 36.30, 1.00'),
         alt_from='-0236-07-15', alt_to='-0236-10-01'),
    dict(hypothesis_id='PWH-126', question='Did Hannibal go back to Carthage and come out to Spain again under Hasdrubal?',
         reading_a=("a) No: he went with his father in 237 and stayed (Polybius 2.1.6, 3.11.5-7); Diodorus 25.10.4 has him with his brother at Acra "
                    "Leuce in winter 229/8; Livy 30.35.10 has him see Carthage in 202 for the first time since he left it as a boy."),
         reading_b=("b) Yes: Livy 21.3.2-4.2 (Penguin p. 25): Hasdrubal wrote home for the young man, Hanno spoke against it, and he was sent to "
                    "Spain. Livy gives no year; it falls between 229/8 and 221 ('about 224' is a modern guess)."),
         reading_c=('c) Open: Goldsworthy p. 156 and n. 23 (p. 379): not clear whether he stayed in Spain from the age of nine. Lazenby p. 227 '
                    'gives Livy 30.35\'s figure and does not take up 21.3.'),
         evidence_for='Polybius, Diodorus and Livy\'s own Book 30 leave him in Spain.',
         evidence_against='Livy 21.3 tells the summons in detail, with Hanno\'s speech.',
         adopted_reading='a) one crossing, in 237; b) a dagger on the sea between Carthage and New Carthage, and a line in the pane',
         adopted_because='Morgan, 6 Dec 2026 (C-4, HM1): "237 only".', confidence='low', status='Decided', decided_by='Morgan',
         decided_on='2026-12-06', reviewed_on='2026-12-06', rows='T2a-HC-01; T2a-HC-03; PWE-155',
         source_ids='S196; S215; S202; S199; S226', next_step='Decided. Nepos, Hamilcar 3 not read.',
         history='Proposed and decided in C-4 (6 Dec 2026).', alt_playback=PB, alt_kind='route',
         alt_readings=("Sent out to Spain again, no year (Livy 21.3-4), Carthage to New Carthage by sea: 36.85306, 10.32306; 37.60279, -0.98795 "
                       "@ 37.30, 4.60"),
         alt_from='-0227-06-01', alt_to='-0221-12-31'),
]

# --- HM2: the Olcades' town -----------------------------------------------------------------------------------------------------------------
CLASH = dict(clash_id='PWC-79', playback_id=PB, event_id='PWE-44', kind='fight', won_by='CAR', result_method='stated',
             result=("Hannibal storms the Olcades' strongest town, Althaea in Polybius, Cartala in Livy; the rest of the people submit and pay "
                     "tribute, and he winters at New Carthage (Polybius 3.13.5-7; Livy 21.5.3-4)."),
             disputed='yes',
             other_reading=("Polybius 3.13.5 calls the town Althaea and Livy 21.5.4 Cartala; neither is located. The people are drawn on the upper "
                            "Guadiana (Walbank p. 317; Lazenby p. 22); Altea on the coast is a dagger (PWH-76)."),
             other_source_ids='S196; S202; S225; S226', hypothesis_id='PWH-76', place="The Olcades' town (Althaea or Cartala): not located",
             lat=38.994269, lon=-4.562112, coord_source='estimate', coord_precision_m=40000,
             coordinate_basis="The people's area on the upper Guadiana (PN-P-OLCADES; Pleiades 265984 'Olcades?'), 40 km: the town is not located",
             coordinate_confidence='low', overall_confidence='low', source_ids='S196; S202; S225; S226',
             notes=('Pages: Polybius 3.13.5-7; Livy 21.5.3-4 (Penguin p. 27); Walbank p. 317; Lazenby p. 22. C-4 (6 Dec 2026; HM2): the clash the '
                    'pane line PWE-44 already told, drawn as a circle since the town is not located.'),
             review_status=WHO)

CLASH2 = dict(clash_id='PWC-80', playback_id=PB, event_id='PWE-156', kind='fight', won_by='IND', result_method='stated',
              result=("Besieging Helice, Hamilcar is routed by the king of the Orissi, who comes to its relief, and drowns in a river in flood; "
                      "his sons reach Acra Leuce (Diodorus 25.10.3-4; Polybius 2.1.7-8)."),
              disputed='yes',
              other_reading=("Where: Diodorus has Helice, perhaps Ilici (Elche); Livy 24.41.3 Castrum Album, Alicante or near Castulo (Lazenby p. 129); "
                             "Goldsworthy p. 137 an ambush by the Oretani, with no place (PWH-124)."),
              other_source_ids='S215; S227; S226; S199', hypothesis_id='PWH-124', place='Before Helice (perhaps Elche): not located',
              lat=38.2669, lon=-0.6984, coord_source='estimate', coord_precision_m=30000,
              coordinate_basis="At Hamilcar's row T2a-HC-04: Helice, perhaps Ilici (Elche), as the Loeb note and Walbank p. 152 read Diodorus; not located",
              coordinate_confidence='low', overall_confidence='low', source_ids='S215; S196; S225; S226; S199',
              notes='Pages: Diodorus 25.10.3-4 (Loeb p. 157); Polybius 2.1.7-8; Walbank p. 152; Lazenby, Hannibal\'s War, pp. 21, 129; Goldsworthy p. 137. C-4 (6 Dec 2026).',
              review_status=WHO)
# New Carthage on the map from its founding (about 228), not from 221: the opening-state row PWP-00i becomes the founding, tied to PWE-157
NC_CONTROL = {'from': '-0227-04-01', 'event_id': 'PWE-157',
              'basis': 'Founded by Hasdrubal about 228 (Polybius 2.13.1-2; Diodorus 25.12; Walbank p. 167); Carthage holds it from then. Sources: Polybius 2.13.1; Livy 21.2',
              'source_ids': 'S196; S202; S215; S225'}

# --- the legs, the skips and the camera (HM6 to HM8) ----------------------------------------------------------------------------------------
LEGS = [
    ('-0236-06-01', '-0236-10-31', '237: Hamilcar crosses to Spain',
     ("Carthage sends Hamilcar Barca to Spain with an army; his son Hannibal, aged nine, goes with him. He crosses at the straits to Gades.")),
    ('-0236-11-01', '-0221-12-31', '237 to 222: Hamilcar and Hasdrubal',
     ("Hamilcar wins much of southern Spain for Carthage and is killed in winter 229/228. His son-in-law Hasdrubal takes the command and "
      "founds New Carthage.")),
]
LEG_HOW = 'Written by Claude (Opus 5.5) in C-4 from the loaded rows, 6 Dec 2026; not yet reviewed by Morgan'
SKIPS = [   # from, to, after_seconds, note: the prologue in a few seconds (Morgan's HM1 answer); measured, it played in about 140 s without them
    ('-0236-07-24', '-0236-09-13', 1.5, ('237 BCE: Hamilcar marches west along the African coast to the straits (no source gives the way; '
                                         'Walbank pp. 151-152).')),
    ('-0236-11-02', '-0228-11-24', 1.5, '237 to 229 BCE: Hamilcar wins much of southern Spain for Carthage, by war and by treaty (Polybius 2.1.7-8).'),
    ('-0227-04-08', '-0221-11-20', 1.5, ("228 to 221 BCE: Hasdrubal rules Carthage's Spain, more by friendship with the chiefs than by war "
                                         "(Polybius 2.36.1-2).")),
]
KF = [   # at, centre (lat, lon), scale_km, ease_seconds, why; measured with tests/orientation/camera_check.py (see the outcome note).
    # The map's world is the reconstruction's ground, 7.5 W to 23.5 E and 33 to 46.5 N, and the camera cannot pass its edge: at 200 km it shows
    # all of it and cannot move, with the straits and Gades under the Key; at 100 km the centre can go no further south than about 36.95 N nor
    # west than about 1.2 W. So the prologue follows Hamilcar at 100 km and closes to 50 km for the straits.
    (T0, '36.95, 6.30', 100, 3, 'HM1: the prologue opens on Carthage and the African coast at 100 km'),
    ('-0236-09-14', '35.90, -3.60', 50, 4, 'HM1: the straits and Gades at 50 km (at 100 km they stand under the Key at the edge of the map\'s ground)'),
    ('-0228-10-20', '36.95, -1.20', 100, 4, "HM1: southern Spain at 100 km: Gades, Helice, Acra Leuce and New Carthage (229 to 221)"),
    ('-0221-12-01', '39.30, -1.20', 100, 5, 'HM6: Spain at 100 km, 221 to 218: New Carthage, the Olcades, the Tagus, the Douro and Saguntum in view, clear of the Key'),
    ('event:PWE-47', '42.60, 3.80', 100, 6, 'HM6: from the Ebro (July 218) the march at 100 km: the Pyrenees, Narbo and the Rhone; Hanno and the Ilergetes north of the Ebro clear of the Key (Pisa comes into view with the Rhone)'),
    ('-0217-09-18', '43.60, 4.77', 20, 6, "HM6: the Rhone at 20 km (Morgan: \"Sep 218 when he starts fighting Scipio\"): the crossing, Scipio's fleet at the mouth, the cavalry skirmish"),
    ('-0217-10-04', '43.60, 5.60', 100, 6, "HM7: early October at 100 km: Hannibal up the Rhone to the Isere and the Allobroges, Publius Scipio's voyage back to Pisa (15 Oct), Gnaeus's to Emporiae (10 Oct)"),
    ('-0217-10-16', '43.55, 10.10', 100, 6, 'HM7 (Morgan: "Two frames at 100 km"), frame 2: the Alps, Pisa and the Po at 100 km; centred east enough that Gnaeus at Emporiae and Cissa, under the Key otherwise, is off the screen (an edge pointer) rather than under it, and the Alpine tribes clear of the menus'),
    ('-0217-11-12', '44.75, 10.10', 50, 6, 'HM8: the plain of the Po at 50 km: the Taurini, the Ticinus, Placentia, Sempronius at Ariminum'),
    ('-0217-12-04', '44.98, 9.45', 20, 6, 'HM8: the Trebia camps at 20 km: Hannibal 40 stades from the Romans, Clastidium, Sempronius joins Scipio'),
]
CAM_FIT = False   # the plan's own ground, not widened to the stretch's action (SR-58's fit): in November Spain's moves would widen the Po frame

ABOUT = [
    ("The events, the forces and who held what come from the Punic Wars workbook: Polybius (Books 2 and 3, W. R. Paton's translation), Livy "
     "(Book 21, Aubrey de Selincourt's translation), Diodorus (Book 25, F. R. Walton's translation), Appian (Iberica), F. W. Walbank's Historical "
     "Commentary on Polybius, J. F. Lazenby's Hannibal's War (1978) and Adrian Goldsworthy's The Punic Wars (2000). Each item in the pane names "
     "its sources."),
    ("The page opens in 237 BCE with a short prologue: Hamilcar Barca's crossing to Spain with his son Hannibal, aged nine; his death in 229/228; "
     "and his son-in-law Hasdrubal's command, until the army chooses Hannibal in 221. The years between pass in a moment. Dates are printed as "
     "closely as the sources give them: a year, a season or a month. Inside them the order of events is the playback's, following Lazenby's diary "
     "of the march from the Rhone on; he says himself that its days are arbitrary. Roman calendar, not converted."),
    None,   # the route over the Alps: kept as it is
    ("Each force is one symbol, labelled by its commander or by its people. Peoples who fought for themselves (the Gauls of the Rhone and the "
     "Alps, the tribes of Spain) are a black triangle. Marches follow the roads and the ground, voyages keep to the coasts; no source gives these "
     "routes, so they are inferred and low. Hannibal's line of march stays on the map from the Ebro to the Ticinus. A galley is a fleet; a small "
     "sailing ship under a force's frame means it is aboard."),
    None,
]


def main():
    wb = openpyxl.load_workbook(W)

    def heads(ws):
        return {c.value: i + 1 for i, c in enumerate(ws[1]) if c.value}

    def find(ws, H, cond):
        return next((r for r in range(2, ws.max_row + 1) if cond(lambda k: ws.cell(r, H[k]).value)), None)

    def put_row(ws, H, r, vals):
        for k, v in vals.items():
            if k in H: ws.cell(r, H[k]).value = v   # None clears a cell (ws.cell(r, c, None) would leave it)

    # Units and Assignments
    ws = wb['Units']; H = heads(ws)
    for u in UNITS:
        r = find(ws, H, lambda g: g('unit_id') == u['unit_id'])
        if r is None:
            rr = find(ws, H, lambda g: g('unit_id') == 'PW-T2a-HA'); ws.insert_rows(rr); r = rr
        put_row(ws, H, r, u)
    ws = wb['Assignments']; H = heads(ws)
    for a in ASSIGNS:
        r = find(ws, H, lambda g: g('assign_id') == a['assign_id']) or ws.max_row + 1
        put_row(ws, H, r, a)
    print('Units: PW-T2a-HC, PW-T2a-HS; Assignments: A549, A550')

    # Positions (appended, so no row's own-row formulas shift)
    ws = wb['Positions']; H = heads(ws)
    for (pid, unit, d0, d1, lat, lon, prec, meth, conf, act, place, basis, src, pages, dp, season, callout) in POS:
        r = find(ws, H, lambda g: g('pos_id') == pid) or ws.max_row + 1
        vals = {'pos_id': pid, 'campaign_id': CAMP, 'unit_id': unit, 'start_earliest': d0, 'start_latest': d0, 'end_earliest': d1 or d0,
                'end_latest': d1 or d0, 'time_basis': TB, 'activity': act, 'place_description': place, 'geometry': 'point', 'lat': lat, 'lon': lon,
                'coord_source': 'modern_map' if prec <= 10000 else 'estimate', 'coord_precision_m': prec, 'coordinate_basis': basis,
                'coordinate_confidence': 'low' if meth == 'inferred' or conf == 'low' else 'medium', 'source_ids': src, 'position_method': meth,
                'overall_confidence': conf, 'notes': 'C-4 (6 Dec 2026; Morgan, HM1): the prologue of 2a.', 'review_status': WHO,
                'reviewer_notes': 'C-4: written from the sources read on the page (printed pages in source_pages).', 'source_pages': pages,
                'date_precision': dp, 'season': season, 'callout': callout}
        vals['unit_name'] = '=INDEX(Units!$B:$B,MATCH(D%d,Units!$A:$A,0))' % r
        vals['side'] = '=INDEX(Units!$D:$D,MATCH(D%d,Units!$A:$A,0))' % r
        vals['map_link'] = '=IF(O%d="","",HYPERLINK("https://www.openstreetmap.org/?mlat="&O%d&"&mlon="&P%d&"#map=9/"&O%d&"/"&P%d,"Open map"))' % ((r,) * 5)
        put_row(ws, H, r, vals)
    print('Positions: %d rows (T2a-HC-01 to 04, T2a-HS-01, 02)' % len(POS))

    # Routes: the ends only; route_infer.py draws them (SR-56)
    ws = wb['Routes']; H = heads(ws)
    P = {}
    for (pid, unit, d0, d1, lat, lon, *_rest) in POS: P[pid] = (lat, lon)
    for rid, unit, kind, a, b in ROUTES:
        r = find(ws, H, lambda g: g('route_id') == rid)
        new = r is None
        if new: r = ws.max_row + 1
        vals = {'route_id': rid, 'campaign_id': CAMP, 'unit_id': unit, 'kind': kind, 'from_pos_id': a, 'to_pos_id': b, 'confidence': 'low',
                'playback': 'yes', 'source_ids': 'S196; S203; S225' if rid.startswith('RPW-T2a-HC-0') and rid != 'RPW-T2a-HC-04' else '',
                }
        if new:   # the line, its method and its note are the route method's, written once by --coast and route_infer.py
            vals['waypoints (lat, lon; ...)'] = '%.5f, %.5f; %.5f, %.5f' % (P[a][0], P[a][1], P[b][0], P[b][1])
            vals['notes'] = 'C-4 (6 Dec 2026): a leg of the prologue (HM1). Not from a source: the line is the route method\'s (SR-56).'
        put_row(ws, H, r, vals)
    print('Routes: %s (ends; route_infer.py draws them)' % ', '.join(x[0] for x in ROUTES))

    # Tracks: the two new forces before Hannibal; Hannibal's origin and trail_keep (HM5)
    ws = wb['Tracks']; H = heads(ws)
    for (tid, unit, rows, label, es, into, etext, esrc, og, otr, otext, osrc) in TRACKS:
        r = find(ws, H, lambda g: g('playback_id') == PB and g('track_id') == tid)
        if r is None:
            rr = find(ws, H, lambda g: g('playback_id') == PB and g('track_id') == 'T2a-HA'); ws.insert_rows(rr); r = rr
        put_row(ws, H, r, {'playback_id': PB, 'track_id': tid, 'unit_id': unit, 'rows': rows, 'label': label, 'echelon': 'army',
                           'end_state': es, 'end_into': into, 'end_text': etext, 'end_sources': esrc, 'origin': og, 'origin_track': otr,
                           'origin_text': otext, 'origin_sources': osrc})
    r = find(ws, H, lambda g: g('playback_id') == PB and g('track_id') == 'T2a-HA'); assert r
    put_row(ws, H, r, {'origin': HA_ORIGIN[0], 'origin_track': HA_ORIGIN[1], 'origin_text': HA_ORIGIN[2], 'origin_sources': HA_ORIGIN[3],
                       'trail_keep_from': 'PWE-47', 'trail_keep_until': 'PWC-25'})
    print('Tracks: T2a-HC, T2a-HS (new); T2a-HA origin (continues, T2a-HS) and trail_keep PWE-47 to PWC-25')

    # Events: three new; PWE-44 names Hannibal's row at the Olcades (HM2)
    ws = wb['Events']; H = heads(ws)
    for e in EVENTS:
        r = find(ws, H, lambda g: g('event_id') == e['event_id'])
        if r is None:
            rr = find(ws, H, lambda g: g('event_id') == 'PWE-44'); ws.insert_rows(rr); r = rr
        put_row(ws, H, r, dict(e, campaign_id=CAMP, timeline='name'))
    r = find(ws, H, lambda g: g('event_id') == 'PWE-44'); assert r
    ws.cell(r, H['pos_ids'], 'T2a-HA-02')
    n = str(ws.cell(r, H['notes']).value or ''); add = ' C-4 (6 Dec 2026; HM2): drawn as the clash PWC-79 on Hannibal\'s row T2a-HA-02.'
    if add.strip() not in n: ws.cell(r, H['notes'], n + add)
    print('Events: PWE-155 to 157 (new); PWE-44 pos_ids T2a-HA-02')

    # Clashes
    ws = wb['Clashes']; H = heads(ws)
    r = find(ws, H, lambda g: g('clash_id') == CLASH['clash_id'])
    if r is None:
        rr = find(ws, H, lambda g: g('clash_id') == 'PWC-18'); ws.insert_rows(rr); r = rr
    put_row(ws, H, r, CLASH)
    r = find(ws, H, lambda g: g('clash_id') == CLASH2['clash_id'])
    if r is None:
        rr = find(ws, H, lambda g: g('clash_id') == 'PWC-79'); ws.insert_rows(rr); r = rr
    put_row(ws, H, r, CLASH2)
    print('Clashes: PWC-79 (new) on PWE-44; PWC-80 (new) on PWE-156')
    ws = wb['Control']; H = heads(ws)
    r = find(ws, H, lambda g: g('control_id') == 'PWP-00i'); assert r
    put_row(ws, H, r, NC_CONTROL)
    n = str(ws.cell(r, H['notes']).value or ''); add = 'C-4 (6 Dec 2026): was the opening state in 221; the page now opens in 237, so the city comes on when it is founded.'
    if add not in n: ws.cell(r, H['notes'], (n + ' ' + add).strip())
    print('Control: PWP-00i (New Carthage from its founding, PWE-157)')

    # Hypotheses: three new; PWH-76 names the clash
    ws = wb['Hypotheses']; H = heads(ws)
    for h in HYPS:
        r = find(ws, H, lambda g: g('hypothesis_id') == h['hypothesis_id']) or ws.max_row + 1
        put_row(ws, H, r, h)
    r = find(ws, H, lambda g: g('hypothesis_id') == 'PWH-124'); assert r
    ws.cell(r, H['rows'], 'T2a-HC-04; PWE-156; PWC-80')
    r = find(ws, H, lambda g: g('hypothesis_id') == 'PWH-76'); assert r
    rows = str(ws.cell(r, H['rows']).value or '')
    if 'PWC-79' not in rows: ws.cell(r, H['rows'], rows + '; PWC-79')
    print('Hypotheses: PWH-124 (proposed), PWH-125, PWH-126 (decided by Morgan); PWH-76 rows')

    # Summaries: two prologue legs before 221
    ws = wb['Summaries']; H = heads(ws)
    for (a, b, title, text) in LEGS:
        r = find(ws, H, lambda g: g('playback_id') == PB and g('kind') == 'leg' and g('from') == a)
        if r is None:
            rr = find(ws, H, lambda g: g('playback_id') == PB and g('kind') == 'leg'); ws.insert_rows(rr); r = rr
        put_row(ws, H, r, {'playback_id': PB, 'kind': 'leg', 'from': a, 'to': b, 'title': title, 'text': text,
                           'source_ids': 'S196; S215; S203; S225', 'how written': LEG_HOW})
    print('Summaries: two prologue legs')

    # Playbacks: the clock starts in 237; the opening
    ws = wb['Playbacks']; H = heads(ws)
    r = find(ws, H, lambda g: g('playback_id') == PB); assert r
    put_row(ws, H, r, {'time_zero': T0, 'time_start': T0, 'calendar_first': T0, 'south': 34.8, 'focus_start': '-0220-01-01', 'focus_end': '-0217-12-22',
                       'subtitle': "From Hamilcar's crossing (237) to the Trebia: Spain, the Ebro, the Pyrenees, the Rhone, the Alps, the Po; Scipio at the Rhone; the Ticinus",
                       'opening_label': 'Carthage, 237 BCE',
                       'opening_text': ("Carthage, 237 BCE. Carthage has crushed its mutinous mercenaries and lost Sicily and Sardinia to Rome. It sends Hamilcar "
                                        "Barca to Spain with an army; his son Hannibal, aged nine, goes with him. Press play: a short prologue carries the "
                                        "story to 221, when the army in Spain chooses Hannibal as its general; then the map runs in six legs, slower "
                                        "while a force is on the move; each leg ends with a short stop.")})
    print('Playbacks: time_start %s; south 34.8; the opening' % T0)

    # Playback settings: skips, the camera plan, the about text
    ws = wb['Playback settings']; H = heads(ws)

    def put(key, val, what=None, why=None):
        r = find(ws, H, lambda g: g('playback_id') == PB and g('setting') == key)
        if r is None:
            r = max(x for x in range(2, ws.max_row + 1) if ws.cell(x, H['playback_id']).value == PB) + 1; ws.insert_rows(r)
            ws.cell(r, H['playback_id'], PB); ws.cell(r, H['setting'], key)
        ws.cell(r, H['value'], val)
        if what: ws.cell(r, H['what it does'], what)
        if why: ws.cell(r, H['why'], why)
    WHY = "Morgan's map review of Chapter 2 (HM1, HM6 to HM8); C-4 (6 Dec 2026)"
    for i, (a, b, sec, note) in enumerate(SKIPS, 1):
        put('skip.%d.from' % i, a, 'While playing, the prologue\'s quiet years are shown for a moment and then skipped, with a note', WHY)
        put('skip.%d.to' % i, b); put('skip.%d.after_seconds' % i, sec); put('skip.%d.note' % i, note)
    for r in reversed(range(2, ws.max_row + 1)):   # a keyframe numbered past the plan (an earlier draft of it) goes
        k = str(ws.cell(r, H['setting']).value or '')
        if ws.cell(r, H['playback_id']).value == PB and k.startswith('camera.keyframes.') and int(k.split('.')[2]) > len(KF): ws.delete_rows(r)
    for i, (at, c, km, ease, what) in enumerate(KF, 1):
        put('camera.keyframes.%d.at' % i, at, what, WHY)
        put('camera.keyframes.%d.centre' % i, c)
        put('camera.keyframes.%d.scale_km' % i, km)
        put('camera.keyframes.%d.ease_seconds' % i, ease)
    put('lead.share', 0.12, "The prologue (237 to 221) takes this share of the time bar; the playback's focus, 221 to 218, the rest",
        "C-4 (6 Dec 2026): sixteen years of prologue would otherwise fill five sixths of the bar (Morgan: \"Keep '221 to 218'\")")
    put('camera.fit', CAM_FIT, "Off: each keyframe shows its own ground (with C-3's margin clear of the boxes), not widened to the stretch's action",
        "C-4 (6 Dec 2026): Morgan's HM8 asks for the Po at 20 to 50 km in November and December 218, while Hasdrubal and Gnaeus Scipio move and fight in Spain; with fit on, the Po's frame widened to take them in")
    r = find(ws, H, lambda g: g('playback_id') == PB and g('setting') == 'about'); assert r
    about = json.loads(ws.cell(r, H['value']).value)
    for i, s in enumerate(ABOUT):
        if s is not None: about[i] = s
    ws.cell(r, H['value'], json.dumps(about, ensure_ascii=False))
    put('page_title', "Hannibal's march, 221 to 218 BCE", None, 'Morgan, 6 Dec 2026 (C-4, HM1): "Keep \'221 to 218\'", with the prologue from 237')
    print('Playback settings: %d skips, %d keyframes, about' % (len(SKIPS), len(KF)))

    wb.save(W)


# Hamilcar's march along the African coast (PWH-125 a; Morgan: "March, then cross"). route_infer.py, run on the leg's two ends, takes Itiner-e's
# main roads inland (by Ammaedara, Cirta and Sitifis: 2,027 km, down to 33.9 N), which is not the coast. So the leg is drawn by the same method
# (SR-56) between the coastal towns of Itiner-e's roads of about 150 CE, in order; where no road joins two of them, over the relief.
COAST = [('Carthago', 10.32306, 36.85306), ('Hippo Regius', 7.75015, 36.88254), ('Rusicade', 6.906, 36.877), ('Igilgili', 5.766, 36.82),
         ('Saldae', 5.065, 36.755), ('Icosium', 3.06, 36.785), ('Iol Caesarea', 2.19, 36.61), ('Cartennae', 1.31, 36.51),
         ('Portus Magnus', -0.29, 35.833), ('Siga', -1.44, 35.26), ('Rusaddir', -2.94, 35.29), ('the African shore of the straits', -5.81, 35.785)]


def coast():
    sys.path.insert(0, os.path.join(ROOT, 'pipeline'))
    import route_infer as R
    recon = R.Recon(); segs = R.itinere(); line, roads, how = [], [], []
    for (n1, x1, y1), (n2, x2, y2) in zip(COAST, COAST[1:]):
        a, b = [x1, y1], [x2, y2]; sea = recon.sea((y1 + y2) / 2)
        rp, why = R.road_path(a, b, 5.0, segs, sea, [])
        if rp: seg = rp['line']; roads += ['%s (%s, %s)' % (n, (t or '').replace(' Road', '').lower(), bib) for n, t, bib in rp['roads']]; m = 'road'
        else:
            cp, why2 = R.relief_path(a, b, recon, sea, [])
            seg, m = (cp['line'], 'relief') if cp else ([a, b], 'straight')
        how.append('%s to %s %s, %.0f km' % (n1, n2, m, R.length(seg)))
        line += seg if not line else seg[1:]
    basis = ('along the African coast, as Morgan chose (PWH-125 a): the roads Itiner-e draws for about 150 CE (S198) between the coastal towns in '
             'order, over the relief where no road joins them (%s); %.0f km. No road of these years is dated and no source gives the way: the likely '
             'line, not a source\'s' % ('; '.join(how), R.length(line)))
    wb = openpyxl.load_workbook(W); ws = wb['Routes']; C = {c.value: i + 1 for i, c in enumerate(ws[1])}
    r = next(i for i in range(2, ws.max_row + 1) if ws.cell(i, C['route_id']).value == 'RPW-T2a-HC-02')
    ws.cell(r, C['waypoints (lat, lon; ...)'], R.fmt([[round(p[0], 5), round(p[1], 5)] for p in line]))
    ws.cell(r, C['route_method'], 'road'); ws.cell(r, C['route_basis'], basis)
    ws.cell(r, C['notes'], "C-4 (6 Dec 2026): a leg of the prologue (HM1). " + basis + '.')
    wb.save(W); print('RPW-T2a-HC-02: %d points, %.0f km; %s' % (len(line), R.length(line), '; '.join(how)))


if __name__ == '__main__':
    coast() if '--coast' in sys.argv else main()
