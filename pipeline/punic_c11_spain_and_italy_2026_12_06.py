"""C-11 of the Chapter 2 map review (claude/punic-wars-map-review-ch2-prompts.md): `pw2-spain-and-italy` (2f), SI1 and SI2.
Safe to run any number of times: rows are found by id; new rows are added once; cells are set to the same values each time.

  python3 pipeline/punic_c11_spain_and_italy_2026_12_06.py
  ITINERE=<itinere_roads.geojson> python3 pipeline/route_infer.py --routes RPW-T2f-HB-07,RPW-T2f-HB-08,RPW-T2f-HB-03,RPW-T2f-HB-09,RPW-T2f-HB-10,RPW-T2f-HB-04,RPW-T2f-NP-03,RPW-T2f-NP-04,RPW-T2f-NP-05 --write
  python3 tools/export_battles.py && python3 tools/build.py

SI1, read first (6 Dec 2026, Opus), the pages as read on the Mac (offsets of the shared block):
  Polybius 10.39.8 (Paton): after Baecula Hasdrubal retreats along the Tagus toward the pass over the Pyrenees and the Gauls there;
    10.40.11: Scipio sends a force to the pass over the Pyrenees to watch him. 11.1.1: his coming into Italy much easier and quicker than
    Hannibal's.
  Livy 27.19.1 (Penguin p. 454): along the Tagus for the Pyrenees; the Penguin note there: autumn 208, the Alps the next spring, and Appian
    has him cross the Pyrenees near the Atlantic. 27.20.1 (p. 455): Scipio sends a small force to hold the Pyrenees. 27.36.1-4 (p. 476):
    Massilia reports him in Gaul with gold to hire men. 27.39.1-7 (pp. 480-481): he leaves winter quarters; the Arverni and other Gallic and
    Alpine peoples let him through and join him; the way made passable by his brother's crossing. 27.43.10 (p. 486): Nero's messengers to
    Larinum, the Marrucini, the Frentani and the Praetutii; he turns north toward Picenum.
  Appian, Iberica 28: he moves along the northern coast to fool Scipio and crosses the Pyrenees into Gaul. Hannibalic War 52: received
    kindly by the Gauls, over the Alps by the road Hannibal had opened, in two months where Hannibal took six.
  Lazenby, Hannibal's War: p. 142 (to the Tagus, and eventually Italy); p. 143 (Scipio's small force to the Pyrenees; the whole line could not
    be held); pp. 181-182 (Massilia; the dispatch from Porcius; Livy and Appian have Hannibal's route, Varro in Servius denies it; if Hannibal
    used the Clapier, Hasdrubal may have taken the easier Mont Cenis from the same Arc valley; the siege of Placentia; down the line of the
    later Via Aemilia); p. 186 (Nero expects him on the coastal route east of the Apennines; the four peoples; north toward Picenum).
  Goldsworthy, The Punic Wars: p. 278 (north toward the Tagus valley and the long march to Italy); p. 239 (a route like his brother's, fewer
    fights; Massilia; the Alps early in spring 207; Placentia); p. 240 (Nero north toward Picenum, about 250 miles).
  No source names either pass. Two corrections to the notes: Livy 27.20 does not send Hasdrubal toward the Ocean (it is Hasdrubal son of Gisgo
  who calls the west by Gades and the Ocean loyal); the Ocean crossing is Appian's. PWH-58 said Lazenby names no pass: he suggests the Mont Cenis.

Morgan's answers (6 Dec 2026, one question card): draw an inferred route (yes); the Pyrenees by Hannibal's pass, the eastern coast pass
(Appian's western crossing the dagger); the Alps by the Mont Cenis (Lazenby; Hannibal's Clapier the dagger); Nero onto the coast road.

Built:
  - Hasdrubal (T2f-HB): four new steps, every one inferred, low: T2f-HB-07 on the Tagus among the Carpetani (July 208); T2f-HB-08 at the coast
    pass of the Pyrenees, Hannibal's of 218 (September 208); T2f-HB-09 up the Arc, on Hannibal's line (March 207); T2f-HB-10 at the Mont
    Cenis (April 207). The rows read: Baecula, the Tagus, the Pyrenees, the winter in Gaul (unchanged point), the Arc, the Mont Cenis,
    Placentia, Sena. Their routes are drawn by R-4's method (route_infer.py), so no route here is from a source.
  - PWH-58 decided (the Mont Cenis; the Clapier a dagger at its summit); PWH-127, new, decided (the eastern pass; Appian's western end a dagger
    at Oiasso, the crossing nearest the Ocean).
  - Nero's column (T2f-NP): the Marrucini's step moves from Teate (Chieti) to Aternum (Pescara), their port on the coast road; the
    Praetutii's from Interamnia (Teramo) to Castrum Novum (Giulianova) on the coast road. The three legs are drawn again by the method.
No rating raised. New ids: positions T2f-HB-07 to T2f-HB-10; routes RPW-T2f-HB-07 to RPW-T2f-HB-10; hypothesis PWH-127.
"""
import os, json, openpyxl
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W = os.path.join(ROOT, 'data', 'WarMapper battle data', 'Punic Wars.xlsx')
PB = 'pw2-spain-and-italy'
WHY = "Morgan's map review of Chapter 2 (SI1, SI2); C-11 (6 Dec 2026)"
BY = ('C-11 (6 Dec 2026, SI1; Morgan: an inferred route, the eastern Pyrenees, the Mont Cenis, Nero on the coast road). '
      'Written by Claude (Opus 5.5).')
TS = "The playback's ordering inside the year, season or month the sources give; never printed as a day."
WP = 'waypoints (lat, lon; ...)'

TOLETUM = (39.85668, -4.024491)          # Pleiades 266066
AD_PYRENAEUM = (42.4646429, 2.8629997)   # Pleiades 246139, Ad Pyrenaeum/Summus Pyrenaeus (the Col de Panissars by Le Perthus)
ARC = (45.276, 6.345)                    # T2a-HA-27, Hannibal's "Up the Arc"
MONT_CENIS = (45.2603, 6.9008)           # S228 (PWH-10's candidate point)
CLAPIER = (45.1675, 6.9228)              # PN-B-ALPS, Hannibal's pass as drawn (PWH-10)
OIASSO = (43.338169, -1.789233)          # Pleiades 246526
ATERNUM = (42.4648345, 14.214037)        # Pleiades 413039
CASTRUM_NOVUM = (42.752395, 13.962266)   # Pleiades 413073


def day(d):
    return {'start_earliest': d, 'start_latest': d, 'end_earliest': d, 'end_latest': d}


NEW_POS = {
    'T2f-HB-07': dict(day('-0207-07-10'), unit_id='PW-T2f-HB',
        activity='Back along the Tagus, among the Carpetani, bound for the Pyrenees (Polybius 10.39.8; Livy 27.19.1)',
        place_description='The Tagus by Toletum (modern Toledo), among the Carpetani',
        lat=TOLETUM[0], lon=TOLETUM[1], coord_source='estimate', coord_precision_m=60000,
        coordinate_basis=("After Baecula Hasdrubal fell back along the Tagus toward the pass over the Pyrenees (Polybius 10.39.8; Livy 27.19.1, "
                          "Penguin p. 454; Lazenby p. 142; Goldsworthy p. 278). No place is given: drawn on the Tagus at Toletum, among the "
                          "Carpetani where he had wintered (T2f-HB-01; Lazenby p. 134), Pleiades 266066 (S186), with a 60 km circle."),
        coordinate_confidence='low', source_ids='S196; S227; S202; S226; S199; S186',
        source_wording=("Polybius 10.39.8: retreated along the River Tagus in the direction of the pass over the Pyrenees. "
                        "Livy 27.19.1 (Penguin): set off along the Tagus for the Pyrenees."),
        position_method='inferred', overall_confidence='low',
        source_pages='S196 10.39.8; S227 27.19.1; S202 p. 454; S226 pp. 134, 142; S199 p. 278',
        callout='Hasdrubal: Gets away with his treasure and elephants and falls back along the Tagus toward the Pyrenees (Polybius 10.39.8; Livy 27.19.1).',
        notes='Tied to PWC-51 (he gets away north after Baecula).'),
    'T2f-HB-08': dict(day('-0207-09-20'), unit_id='PW-T2f-HB',
        activity="Over the Pyrenees, by the coast pass Hannibal had used in 218 (the end is not named: †)",
        place_description='The pass of the Pyrenees by Le Perthus (Ad Pyrenaeum, the Summus Pyrenaeus of the later road)',
        lat=AD_PYRENAEUM[0], lon=AD_PYRENAEUM[1], coord_source='estimate', coord_precision_m=10000,
        coordinate_basis=("No source names the pass. Polybius (10.40.11) and Livy (27.20.1, Penguin p. 455) have Scipio send a small force to the "
                          "Pyrenees to watch or hold it; Lazenby (p. 143) says the whole line could not be held; Goldsworthy (p. 239) has him "
                          "follow a route like his brother's. Drawn at the coast pass of 218, Hannibal's (T2a-HA-14 to 15), at Morgan's word "
                          "(6 Dec 2026, PWH-127): Ad Pyrenaeum, Pleiades 246139 (S186). The dagger is Appian's western crossing by the Ocean "
                          "(Iberica 28; the Penguin note p. 454)."),
        coordinate_confidence='low', source_ids='S196; S227; S202; S203; S226; S199; S186',
        source_wording=("Polybius 10.40.11: dispatched a force to the pass over the Pyrenees to observe the movements of Hasdrubal. "
                        "Appian, Iberica 28: moved along the northern coast and passed over the Pyrenees into Gaul."),
        position_method='inferred', overall_confidence='low',
        source_pages='S196 10.40.11; S227 27.20.1; S202 pp. 454-455; S203 Iberica 28; S226 p. 143; S199 p. 239',
        callout="Hasdrubal: Over the Pyrenees into Gaul, here by Hannibal's pass of 218; Appian has him cross at the western end, by the Ocean (†).",
        notes='Tied to PWE-86. The end of the Pyrenees: PWH-127.'),
    'T2f-HB-09': dict(day('-0206-03-28'), unit_id='PW-T2f-HB',
        activity="Into the Alps by the way Hannibal had opened, up the Arc (Livy 27.39.7; Appian, Hannibalic War 52)",
        place_description="The valley of the Arc (the Maurienne), on Hannibal's line",
        lat=ARC[0], lon=ARC[1], coord_source='estimate', coord_precision_m=10000,
        coordinate_basis=("Livy 27.39.6-7 (Penguin p. 481) and Appian (Hannibalic War 52) have him go by the way his brother had opened; Lazenby "
                          "(p. 182) has the two brothers share the route up the valley of the Arc, Hannibal turning off to the Clapier and "
                          "Hasdrubal going on to the easier Mont Cenis. Drawn on Hannibal's own step up the Arc (T2a-HA-27)."),
        coordinate_confidence='low', source_ids='S227; S202; S203; S226; S199',
        source_wording=("Livy 27.39.7 (Penguin): the formerly trackless mountain country had been, in most places, rendered practicable by "
                        "Hannibal's crossing. Appian, Hannibalic War 52: he passed over the Alps by the road that Hannibal had opened."),
        position_method='inferred', overall_confidence='low',
        source_pages='S227 27.39.6-7; S202 p. 481; S203 Hannibalic War 52; S226 pp. 181-182; S199 p. 239',
        callout='Hasdrubal: Leaves winter quarters and goes up into the Alps by the way his brother had opened; the Gauls let him through and join him (Livy 27.39.6-7).',
        notes='Tied to PWE-86.'),
    'T2f-HB-10': dict(day('-0206-04-10'), unit_id='PW-T2f-HB',
        activity='Over the Alps by the Mont Cenis (Lazenby), faster and more easily than his brother (the pass is not named: †)',
        place_description='The Col du Mont-Cenis',
        lat=MONT_CENIS[0], lon=MONT_CENIS[1], coord_source='estimate', coord_precision_m=3000,
        coordinate_basis=("No source names the pass (PWH-58). Lazenby (pp. 181-182) suggests the Mont Cenis: Varro (in Servius on the Aeneid "
                          "10.13) denied that Hasdrubal used Hannibal's pass, and if Hannibal took the Clapier both followed the Arc and only "
                          "the last pass differed. Drawn there at Morgan's word (6 Dec 2026); the point is S228's (PWH-10's candidate). The "
                          "dagger is Hannibal's own pass as drawn, the Col du Clapier (Livy 27.39; Appian, Hannibalic War 52)."),
        coordinate_confidence='low', source_ids='S226; S227; S203; S196; S228',
        source_wording=("Polybius 11.1.1: Hasdrubal's arrival in Italy was much easier and more rapid than Hannibal's had been. "
                        "Appian, Hannibalic War 52: accomplishing in two months the journey which had previously taken Hannibal six."),
        position_method='inferred', overall_confidence='low',
        source_pages='S226 pp. 181-182; S227 27.39.1-7; S202 pp. 480-481; S203 Hannibalic War 52; S196 11.1.1',
        callout="Hasdrubal: Over the Alps, here by the Mont Cenis (Lazenby); Livy and Appian have him use Hannibal's own way (†). Two months where Hannibal took six (Appian).",
        notes='Tied to PWE-86. The pass: PWH-58.'),
}

EDIT_POS = {
    'T2f-HB-03': dict(activity='Winters in Gaul, hiring men with his gold; through the Arverni (Livy 27.36.1-4, 27.39.6)',
                      callout='Hasdrubal: Winters in Gaul; Massilia warns Rome that he is hiring Gauls with his gold (Livy 27.36.1-4).',
                      source_pages='S227 27.36.1-4, 27.39.6; S202 pp. 476, 481; S226 p. 181; S199 p. 239',
                      notes='Tied to PWE-86.'),
    'T2f-HB-04': dict(activity='Down from the Alps into the Po valley; besieges Placentia'),
    'T2f-NP-03': dict(activity='Through the Frentani to the Marrucini, on the coast road',
                      place_description="Aternum (modern Pescara), the Marrucini's port on the coast road",
                      lat=ATERNUM[0], lon=ATERNUM[1], coord_precision_m=20000,
                      coordinate_basis=("Nero's road: messengers went ahead through the lands of Larinum, the Marrucini, the Frentani and the "
                                        "Praetutii (Livy 27.43.10, Penguin p. 486), the peoples of the Adriatic side; Lazenby (p. 186) has Nero "
                                        "expect Hasdrubal on the coastal route, Goldsworthy (p. 240) has him swing north toward Picenum. Livy "
                                        "names peoples, not towns: the point is Aternum (Pescara), where the coast road crosses the Aternus, "
                                        "Pleiades 413039 (S186). C-11 (6 Dec 2026, Morgan): moved from Teate (Chieti), 13 km inland."),
                      source_ids='S227; S202; S226; S199; S186', source_pages='S227 27.43.10; S202 p. 486; S226 p. 186; S199 p. 240',
                      callout="Nero's column: Through the Frentani to the Marrucini, fed and carted by the towns on the road (Livy 27.43.10, 27.45)."),
    'T2f-NP-04': dict(activity='The Praetutii, on the coast road',
                      place_description='Castrum Novum (modern Giulianova), in the land of the Praetutii, on the coast road',
                      lat=CASTRUM_NOVUM[0], lon=CASTRUM_NOVUM[1], coord_precision_m=20000,
                      coordinate_basis=("Nero's road: the land of the Praetutii (Livy 27.43.10, Penguin p. 486), the last of the four peoples "
                                        "Livy names. The point is Castrum Novum (Giulianova), their town on the coast road, Pleiades 413073 "
                                        "(S186). C-11 (6 Dec 2026, Morgan): moved from Interamnia (Teramo), 25 km inland."),
                      source_ids='S227; S202; S226; S199; S186', source_pages='S227 27.43.10; S202 p. 486; S226 p. 186; S199 p. 240',
                      callout="Nero's column: The Praetutii; on up the coast road into Picenum (Livy 27.43.10-12)."),
}

TRACK_ROWS = 'T2f-HB-01; T2f-HB-02; T2f-HB-07; T2f-HB-08; T2f-HB-03; T2f-HB-09; T2f-HB-10; T2f-HB-04; T2f-HB-05; T2f-HB-06'

# routes: id -> (from, to); new ones are copied from RPW-T2f-HB-05 (a land route of this track), then drawn by route_infer.py
ROUTES = {
    'RPW-T2f-HB-07': ('T2f-HB-02', 'T2f-HB-07'),
    'RPW-T2f-HB-08': ('T2f-HB-07', 'T2f-HB-08'),
    'RPW-T2f-HB-03': ('T2f-HB-08', 'T2f-HB-03'),
    'RPW-T2f-HB-09': ('T2f-HB-03', 'T2f-HB-09'),
    'RPW-T2f-HB-10': ('T2f-HB-09', 'T2f-HB-10'),
    'RPW-T2f-HB-04': ('T2f-HB-10', 'T2f-HB-04'),
}
NERO_ROUTES = ('RPW-T2f-NP-03', 'RPW-T2f-NP-04', 'RPW-T2f-NP-05')
ROUTE_NOTE = ("C-11 (6 Dec 2026; SI1, Morgan's answers): Hasdrubal's march from Baecula to Italy is drawn (it was stored and not drawn under "
              "PWH-58). The line is the route method's (SR-56); no source gives the road.")
NERO_NOTE = ("C-11 (6 Dec 2026; Morgan): Nero's steps moved onto the coast road (Aternum, Castrum Novum); the line drawn again by the route "
             "method (SR-56); no source gives the road.")

PWH58 = dict(
    question='By which pass did Hasdrubal cross the Alps in 207?',
    reading_a=("Hannibal's way and pass (on this course the Col du Clapier, PWH-10): Livy 27.39.6-7 (Penguin p. 481), the way made passable "
               "by his brother's crossing; Appian, Hannibalic War 52, by the road Hannibal had opened. Polybius 11.1.1 says only that he came "
               "much more easily and quickly."),
    reading_b=("The Mont Cenis: Lazenby pp. 181-182. Varro (in Servius on the Aeneid 10.13) denied that Hasdrubal used Hannibal's pass; if "
               "Hannibal took the Clapier, the brothers shared the route up the Arc and Hasdrubal took the easier pass at its head."),
    reading_c="Goldsworthy pp. 238-239: a route like his brother's; no pass named.",
    evidence_for="Lazenby's reading keeps Livy's and Appian's 'Hannibal's way' (the Arc valley) and Varro's 'not Hannibal's pass'.",
    evidence_against="No source names a pass; Varro's own location of Hannibal's pass is almost certainly wrong (Lazenby p. 182).",
    adopted_reading=("b) The Mont Cenis, up the Arc on Hannibal's line (T2f-HB-09, T2f-HB-10), drawn inferred, low; a) the Clapier is the "
                     "dagger at its summit."),
    adopted_because=("Morgan, 6 Dec 2026 (C-11, SI1): an inferred route instead of no line, by the Mont Cenis (Lazenby). The two passes are "
                     "about 10 km apart at the head of the same valley."),
    confidence='low', status='Decided', decided_by='Morgan', decided_on='2026-12-06', reviewed_on='2026-12-06',
    rows='PWE-86; T2f-HB; T2f-HB-09; T2f-HB-10; RPW-T2f-HB-09; RPW-T2f-HB-10; RPW-T2f-HB-04',
    source_ids='S227; S202; S203; S196; S199; S226; S228',
    next_step=None,
    alt_playback=PB, alt_kind='site', alt_side=None,
    alt_readings="Hannibal's pass, the Clapier (Livy; Appian): %.4f, %.4f" % CLAPIER,
    alt_from='-0206-03-15', alt_to='-0206-05-01',
)
PWH58_HISTORY = ("C-11 (Opus 5.5, 6 Dec 2026): read again (Livy 27.36, 27.39; Appian, Hannibalic War 52; Polybius 11.1; Lazenby pp. 181-182; "
                 "Goldsworthy pp. 238-239); Lazenby does suggest a pass (the Mont Cenis), which the earlier row missed. Morgan chose an "
                 "inferred route by the Mont Cenis the same day.")
PWH127 = dict(
    hypothesis_id='PWH-127', battle_id=None,
    question='By which end of the Pyrenees did Hasdrubal cross into Gaul in 208?',
    reading_a=("The eastern end, by the coast pass Hannibal used in 218 (Ad Pyrenaeum, by Le Perthus): no source names it; Goldsworthy "
               "p. 239 has him follow a route like his brother's."),
    reading_b=("The western end, by the Ocean: Appian, Iberica 28 (he moved along the northern coast to fool Scipio and crossed into Gaul); "
               "the Penguin note to Livy 27.19 (p. 454) reads Appian so."),
    reading_c=("No end named: Polybius 10.39.8 and 10.40.11, Livy 27.19.1 and 27.20.1 (toward the Pyrenees; Scipio sends a small force to "
               "watch or hold the pass); Lazenby p. 143 (the whole line could not be held)."),
    evidence_for="Appian is the only source that names an end; the others say only 'the Pyrenees'.",
    evidence_against="Polybius's and Livy's single watched pass may be the coast pass on the Roman side of Spain.",
    adopted_reading=("a) The eastern coast pass (T2f-HB-08), drawn inferred, low, its legs by the route method; b) a dagger at Oiasso (Irun), "
                     "the crossing nearest the Ocean."),
    adopted_because="Morgan, 6 Dec 2026 (C-11, SI1): 'Eastern, Hannibal's pass'.",
    confidence='low', status='Decided', decided_by='Morgan', decided_on='2026-12-06', reviewed_on='2026-12-06',
    rows='T2f-HB; T2f-HB-07; T2f-HB-08; RPW-T2f-HB-08; RPW-T2f-HB-03',
    source_ids='S196; S227; S202; S203; S226; S199; S186',
    next_step=None,
    history="New in C-11 (Opus 5.5, 6 Dec 2026), from the reading for SI1; decided by Morgan the same day.",
    alt_playback=PB, alt_kind='site', alt_side=None,
    alt_readings='The western end, by the Ocean (Appian): %.5f, %.5f' % OIASSO,
    alt_from='-0207-08-01', alt_to='-0207-11-01',
)

# SI2, the camera plan (Part B). The legs: 1 late 211 and 210 BCE, 2 209, 3 208, 4 207 (to 22 June). At 200 km the view is taller than the
# map's ground, so the camera stands at 40.07 N, 6.0 E whatever the centre (TR-33, C-10): there New Carthage is under the Key.
THEATRE = '40.00, 6.00'
KF = [  # at, centre, scale_km, ease_seconds, what
    ('leg:1', THEATRE, 200, 3,
     'The opening, the whole theatre at 200 km: Hannibal in Bruttium, Hasdrubal Barca among the Carpetani, Hanno at Agrigentum'),
    ('event:PWP-44', '41.05, 15.60', 100, 4,
     'Apulia at 100 km from Salapia (PWP-44, spring 210 BCE): Herdonea, Numistro and the skirmishes by Venusia, Hannibal and Marcellus'),
    ('event:PWE-85', THEATRE, 200, 4,
     'The whole theatre again when the younger Scipio lands at Emporiae (PWE-85, 210 BCE); Agrigentum falls to Laevinus in October'),
    ('leg:2', '39.70, -0.30', 100, 4,
     'Spain at 100 km for 209 BCE: Scipio gathers army and fleet at the mouth of the Ebro and reaches New Carthage on the seventh day '
     '(PWP-46); Tarraco, the Ebro and New Carthage clear of the Key'),
    ('event:PWC-50', '40.30, 16.30', 100, 4,
     'South Italy at 100 km from Canusium (PWC-50, May 209 BCE): Manduria, Tarentum retaken (PWP-47), Caulonia, Metapontum'),
    ('-0208-10-15', THEATRE, 200, 4,
     'The whole theatre from the autumn of 209 BCE through 208: Scipio back to Tarraco; Locri, Baecula (PWC-51) and the ambush that kills '
     'Marcellus (PWC-52) in the same summer'),
    ('-0207-10-02', '43.60, 4.50', 100, 5,
     'SI1: following Hasdrubal Barca at 100 km once he is over the Pyrenees and Scipio is back at Tarraco (1 Oct 208 BCE): the winter in '
     'Gaul, up the Arc and over the Alps; Tarraco, Gaul, the Alps and Placentia in view. His march along the Tagus to the Pyrenees is '
     'seen in the 200 km view (at 100 km here the Tagus would be under the Key)'),
    ('event:PWC-53', '42.90, 12.70', 100, 5,
     'SI2: from Hasdrubal\'s arrival in Italy (Placentia, PWC-53, spring 207 BCE), Italy at 100 km: his march down to the Adriatic, and '
     'Nero after Hannibal from Grumentum to Canusium'),
    ('event:PWE-87', '42.45, 14.60', 50, 5,
     'SI2: north Italy at 50 km once Hasdrubal\'s letter is taken (PWE-87): the camps at Canusium, Nero\'s march up the coast road and the '
     'camps at Sena all in view'),
    ('-0206-06-20', 'PN-SENA-GALLICA', 50, 4,
     'SI2: the end at 50 km on Sena as Nero comes into Livius\'s camp by night, to hand over to metaurus'),
]

PWE86_SUMMARY = ("Hasdrubal crosses the Pyrenees, winters in Gaul hiring men with his gold, and in spring crosses the Alps by the way his "
                 "brother had opened, faster and more easily; no source names either pass.")


def restraighten(ws, H, r, pa, pb):
    """A route whose ends are not its two steps' points (a new row, or a step that moved) becomes the straight line between them, with no
    method, so route_infer.py draws it again; a route already drawn between the right ends is left as it is (safe to run twice)."""
    cur = [p for p in str(ws.cell(r, H[WP]).value or '').split(';') if p.strip()]
    ok = len(cur) >= 2 and bool(ws.cell(r, H['route_method']).value)
    if ok:
        f = [float(x) for x in cur[0].split(',')]; l = [float(x) for x in cur[-1].split(',')]
        ok = max(abs(f[0] - pa[0]), abs(f[1] - pa[1]), abs(l[0] - pb[0]), abs(l[1] - pb[1])) < 1e-4
    if not ok:
        ws.cell(r, H[WP]).value = '%.5f, %.5f; %.5f, %.5f' % (pa[0], pa[1], pb[0], pb[1])
        ws.cell(r, H['route_method']).value = None; ws.cell(r, H['route_basis']).value = None


def main():
    wb = openpyxl.load_workbook(W)

    def heads(ws): return {c.value: i + 1 for i, c in enumerate(ws[1]) if c.value}

    ws = wb['Positions']; H = heads(ws)
    if any(ws.cell(r, H['pos_id']).value == 'T2f-HB-11' for r in range(2, ws.max_row + 1)):
        # C-11's audit has run (pipeline/punic_c11_audit_fixes_2026_12_06.py): it changes rows this script writes, so this run stops here
        print('C-11 audit fixes already applied: nothing to do (run punic_c11_audit_fixes_2026_12_06.py instead)'); return

    def find(ws, H, cond): return next((r for r in range(2, ws.max_row + 1) if cond(lambda k: ws.cell(r, H[k]).value)), None)

    def note(ws, H, r, col, add):
        n = str(ws.cell(r, H[col]).value or '')
        if add not in n: ws.cell(r, H[col]).value = (n + ' ' + add).strip()

    # Positions
    ws = wb['Positions']; H = heads(ws)
    for pid, vals in EDIT_POS.items():
        r = find(ws, H, lambda g: g('pos_id') == pid); assert r, pid
        for k, v in vals.items(): ws.cell(r, H[k]).value = v
        note(ws, H, r, 'reviewer_notes', BY)
    tmpl = find(ws, H, lambda g: g('pos_id') == 'T2f-HB-03'); assert tmpl
    after = find(ws, H, lambda g: g('pos_id') == 'T2f-HB-06'); assert after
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
        ws.cell(r, H['review_status']).value = "Proposed by Opus (C-11), 6 Dec 2026, for Morgan's map review of Chapter 2 (SI1); the route choices are Morgan's"
        ws.cell(r, H['reviewer_notes']).value = BY
    print('Positions: %d edited, %d new' % (len(EDIT_POS), len(NEW_POS)))

    # Routes
    ws = wb['Routes']; H = heads(ws)
    src = find(ws, H, lambda g: g('route_id') == 'RPW-T2f-HB-05'); assert src
    P = {}
    pws = wb['Positions']; PH = heads(pws)
    for r in range(2, pws.max_row + 1):
        P[pws.cell(r, PH['pos_id']).value] = (pws.cell(r, PH['lat']).value, pws.cell(r, PH['lon']).value)
    for rid, (a, b) in ROUTES.items():
        r = find(ws, H, lambda g: g('route_id') == rid)
        if r is None:
            r = ws.max_row + 1
            for c in range(1, ws.max_column + 1): ws.cell(r, c).value = ws.cell(src, c).value
            ws.cell(r, H['route_id']).value = rid
        ws.cell(r, H['from_pos_id']).value = a; ws.cell(r, H['to_pos_id']).value = b
        ws.cell(r, H['playback']).value = 'yes'
        ws.cell(r, H['confidence']).value = 'low'
        ws.cell(r, H['source_ids']).value = None; ws.cell(r, H['source_wording']).value = None
        if ROUTE_NOTE not in str(ws.cell(r, H['notes']).value or ''): ws.cell(r, H['notes']).value = ROUTE_NOTE   # route_infer.py adds its line after
        restraighten(ws, H, r, P[a], P[b])
    for rid in NERO_ROUTES:
        r = find(ws, H, lambda g: g('route_id') == rid); assert r, rid
        a, b = ws.cell(r, H['from_pos_id']).value, ws.cell(r, H['to_pos_id']).value
        restraighten(ws, H, r, P[a], P[b])
        note(ws, H, r, 'notes', NERO_NOTE)
    print('Routes: %s; Nero %s' % (', '.join(ROUTES), ', '.join(NERO_ROUTES)))

    # Tracks
    ws = wb['Tracks']; H = heads(ws)
    r = find(ws, H, lambda g: g('playback_id') == PB and g('track_id') == 'T2f-HB'); assert r
    ws.cell(r, H['rows']).value = TRACK_ROWS
    print('Tracks: T2f-HB rows')

    # Hypotheses
    ws = wb['Hypotheses']; H = heads(ws)
    r = find(ws, H, lambda g: g('hypothesis_id') == 'PWH-58'); assert r
    for k, v in PWH58.items(): ws.cell(r, H[k]).value = v
    note(ws, H, r, 'history', PWH58_HISTORY)
    r = find(ws, H, lambda g: g('hypothesis_id') == 'PWH-127')
    if r is None: r = ws.max_row + 1
    for k, v in PWH127.items(): ws.cell(r, H[k]).value = v
    print('Hypotheses: PWH-58 decided; PWH-127')

    # Events
    ws = wb['Events']; H = heads(ws)
    r = find(ws, H, lambda g: g('event_id') == 'PWE-86'); assert r
    ws.cell(r, H['name']).value = 'Hasdrubal crosses the Pyrenees, winters in Gaul and crosses the Alps'
    ws.cell(r, H['summary']).value = PWE86_SUMMARY
    ws.cell(r, H['source_ids']).value = 'S196; S227; S202; S203; S199; S226'
    n = str(ws.cell(r, H['notes']).value or '')
    n = n.replace('Livy 27.36.1-4, 27.39.1-9 (pp. 476-481); Appian, Hannibalic War 52; Goldsworthy pp. 238-239; Lazenby pp. 181-182.',
                  'Polybius 10.39.8, 10.40.11, 11.1.1; Livy 27.19.1, 27.20.1, 27.36.1-4, 27.39.1-9 (pp. 454-455, 476-481); Appian, Iberica 28, '
                  'Hannibalic War 52; Goldsworthy pp. 238-239, 278; Lazenby pp. 142-143, 181-182.')
    n = n.replace('See PWH-58.', 'See PWH-58; PWH-127.') if 'PWH-127' not in n else n
    ws.cell(r, H['notes']).value = n
    ws.cell(r, H['time_earliest']).value = '-0207-08-01'
    ws.cell(r, H['season']).value = 'autumn 208 to spring 207'
    print('Events: PWE-86')

    # Playback settings: the camera plan (SI2), camera.fit off
    ws = wb['Playback settings']; H = heads(ws)

    def put(key, val, what=None, why=None):
        r = find(ws, H, lambda g: g('playback_id') == PB and g('setting') == key)
        if r is None:
            r = max(x for x in range(2, ws.max_row + 1) if ws.cell(x, H['playback_id']).value == PB) + 1; ws.insert_rows(r)
            ws.cell(r, H['playback_id'], PB); ws.cell(r, H['setting'], key)
        ws.cell(r, H['value'], val)
        if what: ws.cell(r, H['what it does'], what)
        if why: ws.cell(r, H['why'], why)
    for r in reversed(range(2, ws.max_row + 1)):   # a keyframe numbered past the plan (an earlier draft of it) goes
        k = str(ws.cell(r, H['setting']).value or '')
        if ws.cell(r, H['playback_id']).value == PB and k.startswith('camera.keyframes.') and int(k.split('.')[2]) > len(KF): ws.delete_rows(r)
    for i, (at, c, km, ease, what) in enumerate(KF, 1):
        put('camera.keyframes.%d.at' % i, at, what, WHY)
        put('camera.keyframes.%d.centre' % i, c)
        put('camera.keyframes.%d.scale_km' % i, km)
        put('camera.keyframes.%d.ease_seconds' % i, ease)
    put('camera.fit', False, 'Off: each keyframe shows its own ground, not widened to take in Spain while the camera is over Italy, or Italy while it follows Hasdrubal',
        "C-11 (6 Dec 2026): Morgan's SI2, Spain and Italy at 100 to 200 km, then north Italy at 50 to 100 km")
    print('Playback settings: %d keyframes, camera.fit' % len(KF))

    wb.save(W)


if __name__ == '__main__':
    main()
