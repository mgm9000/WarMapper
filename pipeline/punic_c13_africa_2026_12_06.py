"""C-13 of the Chapter 2 map review (claude/punic-wars-map-review-ch2-prompts.md): `pw2-africa` (2h), AF1 to AF4.
Safe to run any number of times: rows are found by id; new rows are added once; cells are set to the same values each time; text
replacements look for the old words and do nothing once they are gone.

  python3 pipeline/punic_c13_africa_2026_12_06.py
  python3 pipeline/route_infer.py --routes RPW-T2h-HG-10,RPW-T2h-HG-11,RPW-T2h-MG-09 --write
  python3 pipeline/punic_c13_africa_2026_12_06.py        # again: the army's voyage home copies the fleet's new line
  python3 tools/export_battles.py && python3 tools/build.py

Read first (6 Dec 2026), on Morgan's Mac (printed pages, by the shared block's offsets) and from Perseus (the Loeb, S227):
  Livy 28.16.8 and 28.17.10-18.12 (Penguin pp. 519-520): Mago goes to Gades in the ships Hasdrubal had sent back; Hasdrubal, driven from
    Spain, comes into Syphax's harbour with seven triremes at the moment Scipio does. Lazenby p. 294 n. 63: the meeting was probably at Siga
    (Takembrit), west of Oran (Walbank on Polybius 11.24a.4).
  Livy 28.36-37 (Penguin pp. 545-547): Mago ordered to take the fleet at Gades to Italy; the night attack on New Carthage; shut out of Gades;
    Pityusa; driven off the larger Balearic island; winters on the smaller.
  Livy 28.46.7-11 (Penguin p. 563; Loeb): in summer 205 Mago brings 12,000 foot and about 2,000 horse from Minorca on some thirty warships and
    many transports, takes Genua, puts in on the coast of the Alpine Ligurians, leaves his plunder and ten warships at Savo, sends the rest
    of the fleet to Carthage, and joins the Ingauni against the Epanterii.
  Livy 29.4.6, 29.5.1-3 (Penguin p. 572): 25 warships, 6,000 foot, 800 horse and 7 elephants sent to Mago; they put in on the coast between
    Genua and the Ingauni, where his fleet lay (the Loeb's note: Savo or Vada Sabatia).
  Livy 30.18-19.6 (Penguin pp. 641-643; Loeb): the battle in the land of the Insubres (203); Mago wounded in the thigh, his army breaks; by
    night marches to the sea in the land of the Ingauni (the Loeb's note: probably by the road down to Vada Sabatia); envoys from Carthage
    order him home; he embarks his troops and dies of his wound before he has cleared Sardinia; some scattered ships are taken by the Roman
    fleet off Sardinia. The Loeb's note: no other authority for the death at sea; Appian (Pun. 49, 59), Zonaras (9.13.10) and Nepos
    (Hann. 8) tell his end otherwise. The Penguin's note (p. 643): several conflicting versions.
  Livy 29.23.3-4 (Penguin p. 597): in 204 Hasdrubal son of Gisgo goes to Syphax and sends to Carthage for his daughter.
  Lazenby, Hannibal's War, pp. 154-155 (Mago's last months in Spain), 196-197 (Genua, Savo, the reinforcements), 214-215 (the battle; Livy
    believed Mago died on the voyage; most of his forces reached Africa safely). The prompt's pp. 200-202 are Locri and the landing.
  Goldsworthy, The Punic Wars, pp. 243-244 (Mago's campaign; he died of his wound on the way home), p. 302 (the first line at Zama appears
    to be the remains of Mago's army).
The two books agree with Livy that Mago died at sea; the other ancient versions go in a new hypothesis, PWH-128, with a dagger (D-08).

Built:
  AF3. Mago's track T2h-MG was his fleet and his army in one, so the galley walked from Savo to the land of the Insubres. Now:
    - PW-T2h-MG is the fleet alone: Gades, New Carthage, Gades, Minorca, Genua, Savo (ten warships kept there), then T2h-MG-08 off Vada
      Sabatia, where the army embarks (Livy 30.19.1-4), and T2h-MG-09 at sea off Sardinia (30.19.5). End `leaves` (Morgan's C-13 prompt).
    - PW-T2h-MA, Mago's army (new): winters on Minorca (T2h-MA-01; origin `continues` from the fleet), sails aboard to Genua (MA-02) and
      Savo (MA-03), gets its reinforcements (MA-04), marches into the land of the Insubres (T2h-MG-07, moved to the army with its route),
      retreats by night to the coast at Vada Sabatia (MA-05, a retreat line), sails and is at sea off Sardinia when Mago dies (MA-06). End
      `leaves`. The ship mark under its frame while aboard is R-1's, set by the exporter from the sea legs.
    - Mago's last summer is ordered after Cirta and the return to Tunis (an ordering inside 203, never printed), so the camera can go to
      north Italy without missing a fight in Africa; Lazenby (p. 215) has him leave Italy in the autumn of 203.
  AF4. Hasdrubal son of Gisgo named so everywhere on the page (unit, track label, callouts, pane, boxes, summaries); the opening says he is
    not Hasdrubal Barca, who fell at the Metaurus in 207. Found on the way: the page kept him at Gades from May 206 to the autumn of 204, but
    Livy (28.16.8, 28.17.12) has him leave Spain in 206 and come to Syphax's harbour as Scipio does. Two rows: T2h-HG-09 at Siga (Lazenby's
    probable place), T2h-HG-10 home at Carthage (an inference: in 204 he sends to Carthage for his daughter, Livy 29.23.4).
  AF1, AF2. The camera plan (camera.fit off): Spain at 100 km; the whole theatre at 200 km while Scipio sails to Rome (his sailing is
    ordered after Mago's return to Gades and voyage to Minorca, inside 206); 205 at 100 km following Scipio to Rome and Sicily, with a short visit to Liguria for
    Mago's landing, Savo and his reinforcements (ordered in June to early August 205, after Laelius's raid as Livy tells it, 29.4-5);
    Sicily and Africa at 100 km for 204; Carthage, Utica, the camps and western Sicily at 50 km for 203, with a short visit to north Italy
    and Sardinia for Mago's end; Africa at 50 km for 202. The view cannot go west of the map's edge (7.5 W), so Gades sits near the left
    side of the Spanish view.
Found on the way (TR-29): Hanno's horse (T2h-HN) and Syphax (T2h-SY) stood to the end though their clash rows (PWC-56, PWC-60) say
they were destroyed and taken: now `destroyed`, each with a box.
Since the audit (7 Dec 2026) this script stops without writing: run pipeline/punic_c13_audit_fixes_2026_12_07.py.
No rating raised. New ids: unit PW-T2h-MA, assignment A552, positions T2h-MA-01 to MA-06, T2h-MG-08, MG-09, T2h-HG-09, HG-10, routes
RPW-T2h-MA-02, MA-03, MA-05, MA-06, RPW-T2h-MG-08, MG-09, RPW-T2h-HG-10, HG-11 (RPW-T2h-HG-04 is taken out: Hasdrubal's voyage now starts at
Siga), hypothesis PWH-128.
"""
import json, os, re, openpyxl
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W = os.path.join(ROOT, 'data', 'WarMapper battle data', 'Punic Wars.xlsx')
PB = 'pw2-africa'
WHY = "Morgan's map review of Chapter 2 (AF1 to AF4); C-13 (6 Dec 2026)"
BY = 'C-13 (6 Dec 2026, AF3 and AF4). Written by Claude (Opus 5.5).'
NEWREV = "Proposed by Opus (C-13), 6 Dec 2026, for Morgan's map review of Chapter 2 (AF3, AF4)"
TS = "The playback's ordering inside the year, season or month the sources give; never printed as a day."
APPROVED = 'Morgan, 6 Dec 2026 (C-13 prompt, AF3: his recall and death at sea off Sardinia as the army\'s and the fleet\'s end)'
HG_FULL = 'Hasdrubal son of Gisgo'

MINORCA = (39.88943, 4.26473)
GENUA = (44.40623, 8.93155)
SAVO = (44.31108, 8.47723)
VADA = (44.2706, 8.4357)       # Vada Sabatia (Vado Ligure)
OFF_SARDINIA = (40.00, 7.70)   # at sea off the west coast of Sardinia
SIGA = (35.266, -1.438)        # Siga (Takembrit)
CARTHAGE = (36.85306, 10.32306)
GADES = (36.52928, -6.29312)


def day(d):
    return {'start_earliest': d, 'start_latest': d, 'end_earliest': d, 'end_latest': d}


DEATH_SRC = 'S227; S202; S226; S199'
NEW_POS = {
    # Mago's army
    'T2h-MA-01': dict(day('-0205-12-05'), unit_id='PW-T2h-MA',
        activity='Winters on the smaller Balearic island and raises young men there (Livy 28.37.9, 28.46.7)',
        place_description='Mago (modern Mahon, Minorca)', lat=MINORCA[0], lon=MINORCA[1], coord_source='modern_map', coord_precision_m=15000,
        coordinate_basis=('Names index PN-MAGO (Mahon, Minorca). Mago wintered on the smaller Balearic island, his ships laid up in its harbour '
                          '(Livy 28.37.8-9; Lazenby p. 155), and there raised picked young men for the army he took to Italy (Livy 28.46.7). '
                          'Drawn ashore by the harbour, at the fleet\'s place (T2h-MG-04).'),
        coordinate_confidence='medium', source_ids='S227; S202; S226; S186',
        source_wording='Livy 28.46.7 (Loeb): embarked upon his fleet picked young men from the smaller of the Balearic Islands, where he had wintered.',
        position_method='stated', overall_confidence='medium',
        source_pages='S227 28.37.8-9, 28.46.7; S202 pp. 546, 563; S226 p. 155',
        callout="Mago's army: Ashore on Minorca for the winter, raising young men from the island (Livy 28.37.9, 28.46.7).", notes=None),
    'T2h-MA-02': dict(day('-0204-06-15'), unit_id='PW-T2h-MA',
        activity='Lands and takes Genua by surprise: 12,000 foot and about 2,000 horse (Livy 28.46.7-8)',
        place_description='Genua (modern Genova)', lat=GENUA[0], lon=GENUA[1], coord_source='modern_map', coord_precision_m=1000,
        coordinate_basis='Names index PN-GENUA (Genova; Pleiades representative point (S186)).',
        coordinate_confidence='medium', source_ids='S227; S202; S226; S199; S186',
        source_wording='Livy 28.46.8 (Loeb): upon his sudden arrival he also captured Genua, since no forces were guarding the sea-coast.',
        position_method='stated', overall_confidence='medium',
        source_pages='S227 28.46.7-8; S202 p. 563; S226 p. 196; S199 p. 243',
        callout="Mago's army: 12,000 foot and about 2,000 horse come over from Minorca and take Genua (Livy 28.46.7-8).",
        notes='Tied to PWE-92.'),
    'T2h-MA-03': dict(day('-0204-07-01'), unit_id='PW-T2h-MA',
        activity='Savo, on the coast of the Alpine Ligurians: with the Ingauni against the Epanterii; Gauls flock to him (Livy 28.46.9-11)',
        place_description='Savo (modern Savona)', lat=SAVO[0], lon=SAVO[1], coord_source='modern_map', coord_precision_m=5000,
        coordinate_basis=('Names index PN-SAVO (Savona). Mago put in with his fleet on the coast of the Alpine Ligurians, kept his plunder at '
                          'Savo and made war with the Ingauni on the mountain Epanterii (Livy 28.46.9-11; Lazenby p. 196, who has Savona as '
                          'his base). Where the army camped is not told: drawn at Savo.'),
        coordinate_confidence='medium', source_ids='S227; S202; S226; S186',
        source_wording='Livy 28.46.10 (Loeb): he deposited his booty in Savo, a town of the Alpine Ligurians.',
        position_method='stated', overall_confidence='medium',
        source_pages='S227 28.46.9-11; S202 p. 563; S226 p. 196',
        callout="Mago's army: To Savo, on the coast of the Alpine Ligurians; with the Ingauni against the mountain Epanterii, and the Gauls come in daily (Livy 28.46.9-11).",
        notes='Tied to PWE-92.'),
    'T2h-MA-04': dict(day('-0204-08-05'), unit_id='PW-T2h-MA',
        activity='Reinforcements from Carthage: 6,000 foot, 800 horse and 7 elephants, with 25 warships and money to hire Gauls (Livy 29.4.6, 29.5.1-3)',
        place_description='The coast between Genua and the Ingauni, where Mago\'s fleet lay (Livy 29.5.2)', lat=SAVO[0], lon=SAVO[1],
        coord_source='estimate', coord_precision_m=10000,
        coordinate_basis=('Livy 29.5.2: the ships from Carthage put in on the coast between the Ingauni (Albingaunum) and Genua, where Mago\'s '
                          'fleet happened to be; the Loeb\'s note reads it as Savo or Vada Sabatia. Drawn at Savo. Lazenby (p. 196) sees no '
                          'reason to doubt that they reached him (Livy 29.5.2); Goldsworthy (p. 243) gives the same draft.'),
        coordinate_confidence='low', source_ids='S227; S202; S226; S199',
        source_wording='Livy 29.4.6 (Loeb): six thousand infantry, eight hundred horsemen, seven elephants.',
        position_method='inferred', overall_confidence='low',
        source_pages='S227 29.4.6, 29.5.1-3; S202 p. 572; S226 p. 196; S199 p. 243',
        callout="Mago's army: 6,000 foot, 800 horse and 7 elephants come from Carthage on 25 warships (Livy 29.4.6, 29.5.2); he hires Gauls in secret.",
        notes=None),
    'T2h-MA-05': dict(day('-0202-08-20'), unit_id='PW-T2h-MA',
        activity='By night marches, as his wound allows, to the sea in the land of the Ingauni; envoys from Carthage order him home (Livy 30.19.1-2)',
        place_description='Vada Sabatia (modern Vado Ligure), the coast of the Ingauni', lat=VADA[0], lon=VADA[1],
        coord_source='estimate', coord_precision_m=15000,
        coordinate_basis=('Livy 30.19.1: he reached the sea in the country of the Ligurian Ingauni. The Loeb\'s note: presumably by the road down to '
                          'Vada Sabatia, which belonged to the Ingauni, as did Savo. Drawn at Vado Ligure; Lazenby (p. 215) says only that he '
                          'got back to the coast.'),
        coordinate_confidence='low', source_ids='S227; S202; S226',
        source_wording="Livy 30.19.1 (Loeb): he reached the sea in the country of the Ligurian Ingauni.",
        position_method='inferred', overall_confidence='low',
        source_pages='S227 30.19.1-4; S202 p. 642; S226 p. 215',
        callout=("Mago's army: Back to the sea in the land of the Ingauni by night marches; envoys from Carthage order him home, as Hannibal is "
                 "ordered (Livy 30.19.1-2)."),
        notes=None),
    'T2h-MA-06': dict(day('-0202-09-05'), unit_id='PW-T2h-MA',
        activity='Aboard for Africa; Mago dies of his wound before the fleet has cleared Sardinia (Livy 30.19.5)',
        place_description='At sea off Sardinia', lat=OFF_SARDINIA[0], lon=OFF_SARDINIA[1], coord_source='estimate', coord_precision_m=100000,
        coordinate_basis=('Livy 30.19.5: he embarked his troops and set sail, but had not yet cleared Sardinia when he died. No source gives the '
                          'course: drawn at sea off the west coast of Sardinia, on the way from Liguria to Africa, with a wide circle.'),
        coordinate_confidence='low', source_ids=DEATH_SRC,
        source_wording='Livy 30.19.5 (Loeb): he embarked his troops and sailed, but had hardly passed Sardinia when he died of his wound.',
        position_method='inferred', overall_confidence='low',
        source_pages='S227 30.19.4-6; S202 p. 643; S226 p. 215; S199 pp. 243-244',
        callout="Mago's army: Aboard for Africa; Mago dies of his wound before the fleet has cleared Sardinia (Livy 30.19.5).",
        notes='Tied to PWC-61. The sources differ on Mago\'s end (†): PWH-128.'),
    # Mago's fleet
    'T2h-MG-08': dict(day('-0202-08-20'), unit_id='PW-T2h-MG',
        activity='Off the coast of the Ingauni: the army embarks for Africa (Livy 30.19.1-4)',
        place_description='Vada Sabatia (modern Vado Ligure), the coast of the Ingauni', lat=VADA[0], lon=VADA[1],
        coord_source='estimate', coord_precision_m=15000,
        coordinate_basis=('Where Mago reached the sea and embarked (T2h-MA-05; Livy 30.19.1, 30.19.4; the Loeb\'s note: Vada Sabatia). The fleet '
                          'had been on this coast since 205 (Livy 28.46.10, 29.5.2).'),
        coordinate_confidence='low', source_ids='S227; S202; S226',
        source_wording='Livy 30.19.4 (Loeb): he embarked his troops and sailed.',
        position_method='inferred', overall_confidence='low',
        source_pages='S227 30.19.1-4; S202 pp. 642-643; S226 p. 215',
        callout="Mago's fleet: Takes the army aboard on the coast of the Ingauni (Livy 30.19.4).", notes=None),
    'T2h-MG-09': dict(day('-0202-09-05'), unit_id='PW-T2h-MG',
        activity='At sea off Sardinia: Mago dies; some ships, scattered, are taken by the Roman fleet off Sardinia (Livy 30.19.5-6)',
        place_description='At sea off Sardinia', lat=OFF_SARDINIA[0], lon=OFF_SARDINIA[1], coord_source='estimate', coord_precision_m=100000,
        coordinate_basis=('Livy 30.19.5-6: Mago died before the fleet had cleared Sardinia, and a number of ships, scattered in the open sea, '
                          'were taken by the Roman fleet off Sardinia. No source gives the course: drawn off the west coast of Sardinia, with a '
                          'wide circle.'),
        coordinate_confidence='low', source_ids=DEATH_SRC,
        source_wording='Livy 30.19.6 (Loeb): a considerable number of the Carthaginian ships, being scattered in the open sea, were captured.',
        position_method='inferred', overall_confidence='low',
        source_pages='S227 30.19.5-6; S202 p. 643; S226 p. 215',
        callout="Mago's fleet: Some ships, scattered at sea, are taken by the Roman fleet off Sardinia (Livy 30.19.6).",
        notes='Tied to PWC-61. The sources differ on Mago\'s end (†): PWH-128.'),
    # Hasdrubal son of Gisgo, 206
    'T2h-HG-09': dict(day('-0205-07-20'), unit_id='PW-T2h-HG',
        activity="Driven from Spain, comes into Syphax's harbour with seven warships just as Scipio does (Livy 28.17.12-18.12)",
        place_description="Siga (modern Takembrit), Syphax's harbour", lat=SIGA[0], lon=SIGA[1], coord_source='estimate', coord_precision_m=10000,
        coordinate_basis=("Livy (28.17.12) names no town: the king's harbour, opposite New Carthage (28.17.5). Lazenby (p. 294 n. 63, after "
                          "Walbank on Polybius 11.24a.4): the meeting was probably at Siga, modern Takembrit, west of Oran. Drawn there. "
                          "Mago had come to Gades in the ships Hasdrubal sent back (Livy 28.16.8), so Hasdrubal had left Gades before."),
        coordinate_confidence='low', source_ids='S227; S202; S226',
        source_wording='Livy 28.17.12 (Penguin): Hasdrubal, driven from Spain, entered the harbour with seven triremes.',
        position_method='inferred', overall_confidence='low',
        source_pages='S227 28.16.8, 28.17.10-18.12; S202 pp. 519-520; S226 p. 151, p. 294 n. 63',
        callout=HG_FULL + ": Driven from Spain, he comes into Syphax's harbour with seven warships just as Scipio does, and dines with him at the king's table (Livy 28.17.12-18.12).",
        notes='Tied to PWE-90.'),
    'T2h-HG-10': dict(day('-0205-09-01'), unit_id='PW-T2h-HG',
        activity='Home at Carthage (inferred)',
        place_description='Carthage', lat=CARTHAGE[0], lon=CARTHAGE[1], coord_source='modern_map', coord_precision_m=5000,
        coordinate_basis=('Names index PN-CARTHAGO. No source says where Hasdrubal went after the meeting with Scipio at Syphax\'s court. In 204 '
                          'he goes to Syphax to settle the king\'s marriage to his daughter and sends to Carthage for her (Livy 29.23.3-4); then '
                          'he raises an army near Carthage (Livy 29.35.9-11). Drawn home at Carthage after the meeting of 206: an inference.'),
        coordinate_confidence='low', source_ids='S227; S202; S186',
        source_wording='',
        position_method='inferred', overall_confidence='low',
        source_pages='S227 29.23.3-4; S202 p. 597',
        callout=HG_FULL + ': Home at Carthage; no source says when (Livy 29.23.3-4 has him there in 204).',
        notes=None),
}

EDIT_POS = {
    'T2h-MG-06': dict(day('-0204-07-01'), callout=("Mago's fleet: Savo: ten warships stay to guard his plunder; the rest are sent home to guard Africa's coast "
                               "(Livy 28.46.10)."),
                      source_pages='S227 28.46.9-10; S202 p. 563; S226 p. 196'),
    'T2h-MG-07': dict(day('-0202-08-10'), unit_id='PW-T2h-MA',
                      activity='Beaten in the land of the Insubres; Mago wounded in the thigh and carried off the field (Livy 30.18)',
                      callout=("Mago's army: Beaten by a praetor and a proconsul with four legions in the land of the Insubres; Mago is wounded in "
                               "the thigh and his army breaks (Livy 30.18; Lazenby p. 214).")),
    'T2h-RG-01': dict(day('-0202-08-10')),
    # Scipio sails for Rome late in 206, after Mago's voyage to Minorca: an ordering inside 206, so the camera can follow him (AF1)
    'T2h-SC-09': dict(day('-0205-12-15')),
}

UNIT_MA = {'unit_id': 'PW-T2h-MA', 'unit_name': "Mago's army", 'map_label': 'Mago', 'side_id': 'PUN-CAR', 'nation': 'Carthage',
           'branch': 'Infantry', 'echelon': 'Army', 'source_ids': 'S227; S202; S226; S199', 'sourced?': 'yes',
           'notes': ("C-13 (6 Dec 2026; TR-18, W-22 b, AF3): Mago's army, apart from his fleet (PW-T2h-MG). Commander: Mago son of Hamilcar, "
                     "Hannibal's brother. Size: 12,000 foot and about 2,000 horse at Genua (Livy 28.46.7); 6,000 foot, 800 horse and 7 "
                     "elephants sent after him (Livy 29.4.6); Ligurians and hired Gauls.")}
UNIT_MG = {'unit_name': "Mago's fleet", 'map_label': "Mago's fleet",
           'notes': ("One symbol for the force as the sources name it (the connection rule). Commander(s): Mago. Size: some thirty warships "
                     "and many transports to Genua (Livy 28.46.7); ten kept at Savo, the rest sent to Africa (28.46.10); 25 more warships come "
                     "with the reinforcements (29.4.6). C-13 (6 Dec 2026): the fleet alone; the army is PW-T2h-MA.")}
UNIT_HG = {'map_label': HG_FULL}
ASSIGN = {'assign_id': 'A552', 'unit_id': 'PW-T2h-MA', 'commander': 'Mago son of Hamilcar',
          'strength / equipment': ('12,000 foot and about 2,000 horse at Genua (Livy 28.46.7); 6,000 foot, 800 horse and 7 elephants sent '
                                   'after him (Livy 29.4.6)'),
          'valid_from': '-0205-12-05', 'valid_to': '-0202-09-05', 'source_ids': 'S227; S202; S226; S199',
          'notes': 'C-13 row (track T2h-MA): the army, split from the fleet (A545).'}

END_TEXT_MA = ("Mago dies of his wound at sea before the fleet has cleared Sardinia (Livy 30.19.5; Goldsworthy p. 243). Most of his men reach "
               "Africa (Lazenby p. 215); Goldsworthy (p. 302) sees them in Hannibal's first line at Zama. Other writers tell Mago's end "
               "otherwise (†).")
END_TEXT_MG = ("Some of Mago's ships, scattered at sea, are taken by the Roman fleet off Sardinia (Livy 30.19.6); the rest carry the army on "
               "to Africa (Lazenby p. 215).")
ORIGIN_MA = ('continues', 'T2h-MG', "Mago's men come ashore on Minorca for the winter, and he raises more on the island (Livy 28.37.9, 28.46.7).",
             'S227; S202; S226')

END_OTHER = {  # found while looking at the page (TR-29): two forces whose clash rows say they were destroyed or taken still stood
    'T2h-HN': ('destroyed', 'PWC-56', ("Drawn out past the hills where Scipio's horse wait, Hanno and a thousand of his men fall at once, 2,000 "
                                       "more in the pursuit (Livy 29.34; Lazenby pp. 205-206)."), 'S227; S202; S226'),
    'T2h-SY': ('destroyed', 'PWC-60', ("His new levies break when the Roman foot come up, and the king is taken as his horse falls (Livy "
                                       "30.11-12.5; Lazenby p. 212)."), 'S227; S202; S226'),
}

HYP = {'hypothesis_id': 'PWH-128', 'battle_id': None,
       'question': 'How did Mago, Hannibal\'s brother, die?',
       'reading_a': ('a) Of his wound, at sea before the fleet had cleared Sardinia, on the way home in 203: Livy 30.19.5; Lazenby p. 215 '
                     '("Livy believed"); Goldsworthy p. 243.'),
       'reading_b': ('b) Otherwise, as the Loeb\'s note to Livy 30.19.5 lists them (not read in the sources themselves): still in Liguria '
                     'after Zama (Appian, Pun. 49, 59); sent back to Italy after reaching Africa (Zonaras 9.13.10); ten years later, in a '
                     'shipwreck or at his slaves\' hands (Nepos, Hann. 8).'),
       'reading_c': None,
       'evidence_for': ('Livy gives a place and a cause; both books follow him, and Goldsworthy (p. 302) finds the remains of Mago\'s army in '
                        'Hannibal\'s first line at Zama.'),
       'evidence_against': ('The Loeb\'s note: no further authority for the death at sea. The Penguin\'s note (p. 643): several conflicting '
                            'versions.'),
       'adopted_reading': 'a) Proposed: his end at sea off Sardinia, as the end of his army and fleet (T2h-MA, T2h-MG).',
       'adopted_because': 'D-08: Lazenby and Goldsworthy both follow Livy; the prompt for C-13 asks for it if the sources agree.',
       'confidence': 'low', 'status': 'Proposed', 'decided_by': None, 'decided_on': None, 'reviewed_on': '2026-12-06',
       'rows': 'T2h-MA; T2h-MG; T2h-MA-06; T2h-MG-09; PWC-61', 'source_ids': 'S227; S202; S226; S199',
       'next_step': 'Morgan to confirm; read Appian Pun. 49 and Zonaras 9.13 on the Mac if he wants the other readings checked.',
       'history': 'New in C-13 (Opus 5.5, 6 Dec 2026), from the reading for AF3.'}

# AF4: every bare "Hasdrubal" on this page is Hasdrubal son of Gisgo (Hasdrubal Barca is always named so)
BARE = re.compile(r"\bHasdrubal\b(?! son of Gisgo)(?! Barca)(?! Gisgo)")
POS_TEXT = ('activity', 'place_description', 'coordinate_basis', 'callout', 'notes')
EV_TEXT = ('name', 'summary', 'playback_label', 'playback_text')

OPENING = ("Spain, spring 206 BCE. Hannibal's brother Hasdrubal Barca fell at the Metaurus in 207. The Hasdrubal of this page is another "
           "man: Hasdrubal son of Gisgo, who with Mago, Hannibal's brother, gathers an army by Ilipa to meet Scipio, who has held New "
           "Carthage since 209 (Polybius 11.20; Livy 28.12). Press play: the map runs in four legs, slower while a force is on the move; "
           "each leg ends with a short stop.")
LEG1 = ("Spring 206. Hannibal's brother Hasdrubal Barca fell at the Metaurus the year before; in Spain two other Carthaginian generals, "
        "Hasdrubal son of Gisgo and Mago, stake everything on one more battle.")
LEG3_TITLE = '203: the camps, the Great Plains, Syphax; Mago and Hannibal recalled'
END_ADD = (" Mago, beaten in the land of the Insubres, was recalled and died of his wound at sea off Sardinia (Livy 30.18-19; Lazenby "
           "pp. 214-215).")
PWC61 = ('A praetor and a proconsul with four legions beat Mago in the land of the Insubrian Gauls. Mago is wounded in the thigh and carried '
         'off the field, and his army\'s retreat turns into a rout (Livy 30.18).')

# The camera plan (AF1, AF2). Legs: 1 = 206, 2 = 205 and 204, 3 = 203, 4 = 202.
SPAIN = '37.35, -2.20'
THEATRE = '40.00, 6.00'
SOUTH = '38.30, 13.50'
KF = [  # at, centre, scale_km, ease_seconds, what
    ('leg:1', SPAIN, 100, 3,
     'AF1: the opening on Spain at 100 km: Ilipa, Gades, New Carthage and Tarraco clear of the Key and the menus; Siga across the strait '
     'and Minorca at the edge. The view stops at the map\'s western edge (7.5 W), so Gades is near the left side, just above the Key'),
    ('-0205-11-05', THEATRE, 200, 4,
     'AF1: the whole theatre at 200 km to follow Scipio as he sails from Tarraco to Rome (T2h-SC-09); Mago goes from Gades to Minorca in the same weeks'),
    ('leg:2', '39.40, 13.20', 100, 4,
     'AF1: following Scipio at 100 km in 205: Rome, then Sicily (Syracuse); Hannibal in Bruttium; Carthage at the foot, clear of the Key'),
    ('-0204-06-03', '43.10, 8.20', 100, 5,
     'AF3: to Liguria at 100 km while Mago crosses from Minorca, takes Genua and settles at Savo, and his reinforcements come (Livy 28.46, '
     '29.5)'),
    ('-0204-08-12', SOUTH, 100, 5,
     'AF1: back to Sicily and the toe of Italy at 100 km: Scipio from Messana into Locri, Hannibal draws off; Carthage at the foot'),
    ('-0203-05-15', '37.50, 11.20', 100, 5,
     'AF1: Sicily and Africa at 100 km for 204: Scipio gathers at Lilybaeum and lands by Utica; Salaeca, the siege of Utica, Syphax and '
     'Hasdrubal son of Gisgo; Croton in view'),
    ('leg:3', '37.00, 10.20', 50, 5,
     'AF2: 203 closer in, at 50 km: Utica, Carthage, Tunis, the two camps and the Great Plains, with western Sicily'),
    ('-0202-05-09', '36.75, 8.70', 50, 4,
     'AF2: at 50 km a little west while Laelius and Masinissa follow Syphax into his kingdom (Cirta), Utica and Tunis still in view'),
    ('-0202-07-01', '37.00, 10.20', 50, 4,
     'AF2: back on Carthage and Utica at 50 km as Scipio returns to Tunis'),
    ('-0202-07-25', '42.40, 8.90', 100, 5,
     'AF3: a short visit to north Italy and Sardinia at 100 km: Mago beaten in the land of the Insubres (PWC-61), back to the coast, and '
     'dead at sea off Sardinia'),
    ('-0202-09-12', '36.60, 10.60', 50, 5,
     'AF2: Africa at 50 km again for Hannibal\'s landing at Leptis and Hadrumetum'),
    ('leg:4', '36.35, 9.40', 50, 4,
     'AF2: 202 at 50 km: the Bagradas towns, Masinissa coming in, Hannibal from Hadrumetum to Zama and the camps by Naraggara'),
]


def main():
    wb = openpyxl.load_workbook(W)
    hy = wb['Hypotheses']
    if any('just after the fleet' in str(c.value or '') for row in hy.iter_rows() for c in row):
        print('The audit fixes of 7 Dec 2026 are in: run pipeline/punic_c13_audit_fixes_2026_12_07.py instead. Nothing written.')
        return

    def heads(ws): return {c.value: i + 1 for i, c in enumerate(ws[1]) if c.value}

    def find(ws, H, cond): return next((r for r in range(2, ws.max_row + 1) if cond(lambda k: ws.cell(r, H[k]).value)), None)

    def note(ws, H, r, col, add):
        n = str(ws.cell(r, H[col]).value or '')
        if add not in n: ws.cell(r, H[col]).value = (n + ' ' + add).strip()

    def full(s):
        return BARE.sub(HG_FULL, s) if isinstance(s, str) else s

    # ---- Positions
    ws = wb['Positions']; H = heads(ws)
    for pid, vals in EDIT_POS.items():
        r = find(ws, H, lambda g: g('pos_id') == pid); assert r, pid
        for k, v in vals.items(): ws.cell(r, H[k]).value = v
        note(ws, H, r, 'reviewer_notes', BY)
    tmpl = find(ws, H, lambda g: g('pos_id') == 'T2h-MG-01')
    for pid, vals in NEW_POS.items():
        r = find(ws, H, lambda g: g('pos_id') == pid)
        if r is None: r = ws.max_row + 1
        for k in ('campaign_id', 'geometry'):
            ws.cell(r, H[k]).value = ws.cell(tmpl, H[k]).value
        ws.cell(r, H['pos_id']).value = pid
        ws.cell(r, H['time_basis']).value = TS
        ws.cell(r, H['unit_name']).value = '=INDEX(Units!$B:$B,MATCH(D%d,Units!$A:$A,0))' % r
        ws.cell(r, H['side']).value = '=INDEX(Units!$D:$D,MATCH(D%d,Units!$A:$A,0))' % r
        ws.cell(r, H['map_link']).value = ('=IF(O%d="","",HYPERLINK("https://www.openstreetmap.org/?mlat="&O%d&"&mlon="&P%d&"#map=9/"&O%d&"/"&P%d,"Open map"))'
                                          % ((r,) * 5))
        for k, v in vals.items(): ws.cell(r, H[k]).value = v
        ws.cell(r, H['review_status']).value = NEWREV
        ws.cell(r, H['reviewer_notes']).value = BY
    # AF4 in the page's own rows (never in the sources' own words)
    n_af4 = 0
    for r in range(2, ws.max_row + 1):
        if str(ws.cell(r, H['campaign_id']).value or '') != 'PUN2-H': continue
        for k in POS_TEXT:
            v = ws.cell(r, H[k]).value
            if isinstance(v, str) and BARE.search(v):
                ws.cell(r, H[k]).value = full(v); n_af4 += 1
    print('Positions: %d edited, %d new; %d texts name Hasdrubal son of Gisgo' % (len(EDIT_POS), len(NEW_POS), n_af4))

    # ---- Routes
    ws = wb['Routes']; H = heads(ws); WP = 'waypoints (lat, lon; ...)'

    def wps(r): return [tuple(float(x) for x in p.split(',')) for p in str(ws.cell(r, H[WP]).value).split(';') if p.strip()]

    def fmt(pts): return '; '.join('%.5f, %.5f' % p for p in pts)

    def route(rid, unit, kind, a, b, pts, notes, src, method=None, basis=None, retreat=None, copy_from=None):
        r = find(ws, H, lambda g: g('route_id') == rid)
        if r is None:
            r = ws.max_row + 1
            if pts: ws.cell(r, H[WP]).value = fmt(pts)       # a first line; route_infer.py may redraw it (then left alone here)
        ws.cell(r, H['route_id']).value = rid; ws.cell(r, H['campaign_id']).value = 'PUN2-H'; ws.cell(r, H['unit_id']).value = unit
        ws.cell(r, H['kind']).value = kind; ws.cell(r, H['from_pos_id']).value = a; ws.cell(r, H['to_pos_id']).value = b
        ws.cell(r, H['confidence']).value = 'low'; ws.cell(r, H['playback']).value = 'yes'; ws.cell(r, H['source_ids']).value = src
        ws.cell(r, H['notes']).value = notes; ws.cell(r, H['retreat']).value = retreat
        if copy_from:
            f = find(ws, H, lambda g: g('route_id') == copy_from); assert f, copy_from
            for k in (WP, 'route_method', 'route_basis'): ws.cell(r, H[k]).value = ws.cell(f, H[k]).value
        if method: ws.cell(r, H['route_method']).value = method; ws.cell(r, H['route_basis']).value = basis
        return r

    # the army aboard the fleet: the fleet's own lines, copied
    route('RPW-T2h-MA-02', 'PW-T2h-MA', 'sea', 'T2h-MA-01', 'T2h-MA-02', None,
          "C-13 (6 Dec 2026): the army aboard the fleet from Minorca to Genua (Livy 28.46.7): the fleet's own line (RPW-T2h-MG-05), copied.",
          'S227; S202', copy_from='RPW-T2h-MG-05')
    route('RPW-T2h-MA-03', 'PW-T2h-MA', 'sea', 'T2h-MA-02', 'T2h-MA-03', None,
          "C-13 (6 Dec 2026): with the fleet along the coast to Savo (Livy 28.46.9: he put in with his fleet on the coast of the Alpine "
          "Ligurians): the fleet's own line (RPW-T2h-MG-06), copied.", 'S227; S202', copy_from='RPW-T2h-MG-06')
    # the march into the land of the Insubres moves to the army, from its last row at Savo
    r = find(ws, H, lambda g: g('route_id') == 'RPW-T2h-MG-07'); assert r
    ws.cell(r, H['unit_id']).value = 'PW-T2h-MA'; ws.cell(r, H['from_pos_id']).value = 'T2h-MA-04'
    note(ws, H, r, 'notes', "C-13 (6 Dec 2026): the march of Mago's army (PW-T2h-MA) from Savo; the line is R-4's, unchanged.")
    march = wps(r)
    # the retreat to the coast: the same roads back to Savo, then along the shore to Vada Sabatia (the Loeb's note to Livy 30.19.1)
    route('RPW-T2h-MA-05', 'PW-T2h-MA', 'land', 'T2h-MG-07', 'T2h-MA-05', list(reversed(march)) + [VADA],
          ("C-13 (6 Dec 2026): Mago's night marches back to the sea in the land of the Ingauni (Livy 30.19.1). No source gives the way: the "
           "roads of his march out (RPW-T2h-MG-07, Itiner-e for about 150 CE) taken back to Savo, then 4 km along the shore to Vada Sabatia, "
           "the Loeb's note's reading."), 'S227; S202; S226', method='road',
          basis=("the roads of RPW-T2h-MG-07 taken back (Itiner-e, about 150 CE, S198), then the shore to Vada Sabatia; no source gives the "
                 "way: the likely line, not a source's"), retreat='yes')
    ws.cell(find(ws, H, lambda g: g('route_id') == 'RPW-T2h-MA-05'), H[WP]).value = fmt(list(reversed(march)) + [VADA])
    # the fleet: Savo to Vada Sabatia (4 km), then to sea off Sardinia (drawn by route_infer.py)
    route('RPW-T2h-MG-08', 'PW-T2h-MG', 'sea', 'T2h-MG-06', 'T2h-MG-08', [SAVO, VADA],
          'C-13 (6 Dec 2026): from Savo to the shore of Vada Sabatia, where the army embarks (Livy 30.19.4).', 'S227',
          method='straight', basis="straight: the leg (4 km) is shorter than the places' own precision (15 km)")
    route('RPW-T2h-MG-09', 'PW-T2h-MG', 'sea', 'T2h-MG-08', 'T2h-MG-09', [VADA, OFF_SARDINIA],
          'C-13 (6 Dec 2026): from Liguria for Africa; Mago dies before the fleet has cleared Sardinia (Livy 30.19.5). No source gives the course.',
          'S227')
    rf = find(ws, H, lambda g: g('route_id') == 'RPW-T2h-MG-09')
    route('RPW-T2h-MA-06', 'PW-T2h-MA', 'sea', 'T2h-MA-05', 'T2h-MA-06', None,
          "C-13 (6 Dec 2026): the army aboard (Livy 30.19.4): the fleet's own line (RPW-T2h-MG-09), copied.", 'S227',
          copy_from='RPW-T2h-MG-09')
    # Hasdrubal son of Gisgo: Gades to Siga, Siga to Carthage (drawn by route_infer.py); the old Gades-to-Carthage voyage goes
    route('RPW-T2h-HG-10', 'PW-T2h-HG', 'sea', 'T2h-HG-03', 'T2h-HG-09', [GADES, SIGA],
          "C-13 (6 Dec 2026): Hasdrubal son of Gisgo leaves Spain for Syphax's harbour with seven warships (Livy 28.17.12). No source gives the course.",
          'S227; S202')
    route('RPW-T2h-HG-11', 'PW-T2h-HG', 'sea', 'T2h-HG-09', 'T2h-HG-10', [SIGA, CARTHAGE],
          'C-13 (6 Dec 2026): home to Carthage (an inference: Livy 29.23.3-4). No source gives the voyage.', 'S227; S202')
    r = find(ws, H, lambda g: g('route_id') == 'RPW-T2h-HG-04')
    if r: ws.delete_rows(r)
    print('Routes: RPW-T2h-MA-02, 03, 05, 06, RPW-T2h-MG-08, 09, RPW-T2h-HG-10, 11 (new or redone); RPW-T2h-MG-07 to the army; RPW-T2h-HG-04 out')

    # ---- Units and Assignments
    ws = wb['Units']; H = heads(ws)
    r = find(ws, H, lambda g: g('unit_id') == 'PW-T2h-MG'); assert r
    for k, v in UNIT_MG.items(): ws.cell(r, H[k]).value = v
    r2 = find(ws, H, lambda g: g('unit_id') == 'PW-T2h-MA')
    if r2 is None: ws.insert_rows(r + 1); r2 = r + 1
    for k, v in UNIT_MA.items(): ws.cell(r2, H[k]).value = v
    r = find(ws, H, lambda g: g('unit_id') == 'PW-T2h-HG'); assert r
    for k, v in UNIT_HG.items(): ws.cell(r, H[k]).value = v
    ws = wb['Assignments']; H = heads(ws)
    r = find(ws, H, lambda g: g('assign_id') == 'A552') or ws.max_row + 1
    for k, v in ASSIGN.items(): ws.cell(r, H[k]).value = v
    r = find(ws, H, lambda g: g('assign_id') == 'A545'); assert r
    ws.cell(r, H['strength / equipment']).value = ('some thirty warships and many transports (Livy 28.46.7); ten kept at Savo (28.46.10); '
                                                   '25 more with the reinforcements (29.4.6)')
    ws.cell(r, H['valid_to']).value = '-0202-09-05'
    note(ws, H, r, 'notes', 'C-13 (6 Dec 2026): the fleet alone; the army is A552.')
    print('Units: PW-T2h-MG (the fleet), PW-T2h-MA (new), PW-T2h-HG (label); Assignments: A552 (new), A545')

    # ---- Tracks
    ws = wb['Tracks']; H = heads(ws)
    r = find(ws, H, lambda g: g('playback_id') == PB and g('track_id') == 'T2h-MG'); assert r
    vals = {'rows': 'T2h-MG-01; T2h-MG-02; T2h-MG-03; T2h-MG-04; T2h-MG-05; T2h-MG-06; T2h-MG-08; T2h-MG-09',
            'label': "Mago's fleet", 'echelon': 'fleet', 'end_state': 'leaves', 'end_text': END_TEXT_MG, 'end_sources': 'S227; S202; S226',
            'end_approved': APPROVED}
    for k, v in vals.items(): ws.cell(r, H[k]).value = v
    r2 = find(ws, H, lambda g: g('playback_id') == PB and g('track_id') == 'T2h-MA')
    if r2 is None: ws.insert_rows(r + 1); r2 = r + 1
    vals = {'playback_id': PB, 'track_id': 'T2h-MA', 'unit_id': 'PW-T2h-MA',
            'rows': 'T2h-MA-01; T2h-MA-02; T2h-MA-03; T2h-MA-04; T2h-MG-07; T2h-MA-05; T2h-MA-06', 'label': 'Mago', 'echelon': 'army',
            'end_state': 'leaves', 'end_text': END_TEXT_MA, 'end_sources': DEATH_SRC, 'end_approved': APPROVED,
            'origin': ORIGIN_MA[0], 'origin_track': ORIGIN_MA[1], 'origin_text': ORIGIN_MA[2], 'origin_sources': ORIGIN_MA[3]}
    for k, v in vals.items(): ws.cell(r2, H[k]).value = v
    r = find(ws, H, lambda g: g('playback_id') == PB and g('track_id') == 'T2h-HG'); assert r
    ws.cell(r, H['label']).value = HG_FULL
    ws.cell(r, H['rows']).value = ('T2h-HG-01; T2h-HG-02; T2h-HG-03; T2h-HG-09; T2h-HG-10; T2h-HG-04; T2h-HG-05; T2h-HG-06; T2h-HG-07; '
                                   'T2h-HG-08')
    for k in ('end_text', 'origin_text'):
        v = ws.cell(r, H[k]).value
        if isinstance(v, str): ws.cell(r, H[k]).value = full(v)
    for tid, (st, ev, text, srcs) in END_OTHER.items():
        r = find(ws, H, lambda g: g('playback_id') == PB and g('track_id') == tid); assert r, tid
        ws.cell(r, H['end_state']).value = st; ws.cell(r, H['end_event']).value = ev
        ws.cell(r, H['end_text']).value = text; ws.cell(r, H['end_sources']).value = srcs
    print('Tracks: T2h-MG (the fleet, leaves), T2h-MA (new, leaves), T2h-HG (label, rows); T2h-HN, T2h-SY destroyed')

    # ---- Events and Clashes
    ws = wb['Events']; H = heads(ws)
    n = 0
    for r in range(2, ws.max_row + 1):
        if str(ws.cell(r, H['campaign_id']).value or '') != 'PUN2-H': continue
        for k in EV_TEXT:
            v = ws.cell(r, H[k]).value
            if isinstance(v, str) and BARE.search(v): ws.cell(r, H[k]).value = full(v); n += 1
    r = find(ws, H, lambda g: g('event_id') == 'PWC-61'); assert r
    ws.cell(r, H['summary']).value = PWC61
    ws.cell(r, H['playback_at']).value = '-0202-08-10'
    ids = [x.strip() for x in str(ws.cell(r, H['pos_ids']).value or '').split(';') if x.strip()]
    ws.cell(r, H['pos_ids']).value = '; '.join(ids)
    note(ws, H, r, 'notes', "The sources or the scholars differ (†). See PWH-128. C-13 (6 Dec 2026): ordered after the return to Tunis; "
                            "Lazenby (p. 215) has Mago and Hannibal leave Italy in the autumn of 203.")
    ws2 = wb['Clashes']; H2 = heads(ws2)
    for r in range(2, ws2.max_row + 1):
        if ws2.cell(r, H2['playback_id']).value != PB: continue
        v = ws2.cell(r, H2['result']).value
        if isinstance(v, str) and BARE.search(v): ws2.cell(r, H2['result']).value = full(v); n += 1
        if ws2.cell(r, H2['clash_id']).value == 'PWC-61':
            ws2.cell(r, H2['result']).value = PWC61; ws2.cell(r, H2['hypothesis_id']).value = 'PWH-128'
    print('Events and Clashes: %d texts name Hasdrubal son of Gisgo; PWC-61 (summary, ordering, PWH-128)' % n)

    # ---- Hypotheses
    ws = wb['Hypotheses']; H = heads(ws)
    r = find(ws, H, lambda g: g('hypothesis_id') == 'PWH-128') or ws.max_row + 1
    for k, v in HYP.items(): ws.cell(r, H[k]).value = v
    print('Hypotheses: PWH-128')

    # ---- Playbacks and Summaries
    ws = wb['Playbacks']; H = heads(ws)
    r = find(ws, H, lambda g: g('playback_id') == PB); assert r
    ws.cell(r, H['opening_text']).value = OPENING
    ws = wb['Summaries']; H = heads(ws)
    for r in range(2, ws.max_row + 1):
        if ws.cell(r, H['playback_id']).value != PB: continue
        kind, frm = ws.cell(r, H['kind']).value, ws.cell(r, H['from']).value
        if kind == 'leg' and frm == '-0205-03-01': ws.cell(r, H['text']).value = LEG1
        if kind == 'leg' and frm == '-0202-01-01': ws.cell(r, H['title']).value = LEG3_TITLE
        t = ws.cell(r, H['text']).value
        if kind == 'end' and isinstance(t, str):
            t = full(t)
            if 'Mago, beaten' not in t:
                t = t.replace(' Hannibal was recalled from Italy', END_ADD + ' Hannibal was recalled from Italy')
            ws.cell(r, H['text']).value = t
        ws.cell(r, H['how written']).value = (str(ws.cell(r, H['how written']).value or '').split(' C-13')[0] +
                                              ' C-13 (6 Dec 2026): Hasdrubal son of Gisgo named in full; Mago\'s end (Opus 5.5).')
    print('Playbacks: opening text; Summaries: leg 1 text, leg 3 title, the end')

    # ---- Playback settings: the camera plan, camera.fit off
    ws = wb['Playback settings']; H = heads(ws)

    def put(key, val, what=None, why=None):
        r = find(ws, H, lambda g: g('playback_id') == PB and g('setting') == key)
        if r is None:
            r = max(x for x in range(2, ws.max_row + 1) if ws.cell(x, H['playback_id']).value == PB) + 1; ws.insert_rows(r)
            ws.cell(r, H['playback_id'], PB); ws.cell(r, H['setting'], key)
        ws.cell(r, H['value'], val)
        if what: ws.cell(r, H['what it does'], what)
        if why: ws.cell(r, H['why'], why)
    for r in reversed(range(2, ws.max_row + 1)):
        k = str(ws.cell(r, H['setting']).value or '')
        if ws.cell(r, H['playback_id']).value == PB and k.startswith('camera.keyframes.') and int(k.split('.')[2]) > len(KF): ws.delete_rows(r)
    for i, (at, c, km, ease, what) in enumerate(KF, 1):
        put('camera.keyframes.%d.at' % i, at, what, WHY)
        put('camera.keyframes.%d.centre' % i, c)
        put('camera.keyframes.%d.scale_km' % i, km)
        put('camera.keyframes.%d.ease_seconds' % i, ease)
    put('camera.fit', False, 'Off: each keyframe shows its own ground, not widened to take in Liguria while the camera is over Africa',
        'C-13 (6 Dec 2026): Morgan\'s AF1 and AF2, Spain at 100 km, Africa at 50 km in 203')
    print('Playback settings: %d keyframes, camera.fit' % len(KF))
    wb.save(W)


if __name__ == '__main__':
    main()
