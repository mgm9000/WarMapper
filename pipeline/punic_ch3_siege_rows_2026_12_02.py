"""Session 14 (2 Dec 2026): the Siege of Carthage, spring 147 to spring 146 BCE (Chapter 3, section 3b). The order of battle, the thirteen phases
and the positions by phase, with the playback's texts, labels, hypotheses, gaps, sources and names. Loaded by pipeline/punic_ch3_siege_2026_12_02.py.

How it is told. Appian's Libyca 117-131 is the one continuous account (read in full for these rows in Horace White's translation, S203, by
section). He gives the ORDER of the siege and its seasons, and a few lengths of time (twenty days and nights for the lines, three days between
the fleet's first sally and the battle, twenty-two days at Nepheris, six days and nights in the streets), but no day and no hour. So the siege
plays on the phase clock (SR-45), and each phase carries its own date at the precision the sources give ("summer 147 BCE").

How the rows are rated (Morgan, 30 Nov 2026: low and inferred unless a cited source places the unit). The plan of the city is itself a sketch
with every line low (pipeline/recon/punic_ch3_carthage_2026_12_02.py), so no position can be better than low overall. A row is `stated` only
where Appian names the place the body was at (the lines across the isthmus, the mole, the quay, the round harbour, the forum, the temple on
Byrsa, Nepheris); every other row is `inferred`. Two places are known on the ground, the round harbour and the hill of Byrsa, and a stated
row at one of them has its place rated medium; nothing else is above low and nothing is high.

What was read in this session. Appian 95-97 and 112-132 in full (White). Goldsworthy, The Punic Wars, pp. 346-354 (S199: the page number is at the
foot, printed page = PDF page - 4). Le Bohec in the Hoyos Companion, pp. 439-442 (S201: the page number is in the running head; at these pages
printed page = PDF page - 19). Polybius 38, the fragments on Hasdrubal's parley and the fall, in Paton (S196); the Digireads file prints no chapter
numbers, so the numbers cited (38.7-8, 38.19-22) are the Loeb's as Session 13 checked them in the Greek on Perseus. Morgan attached the books at
08:59 on 2 Dec 2026. Both modern books follow Appian, so they are not a second independent witness (PWG-37).
"""
import json, math, os

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
CAMP, BID, PB_ID, RECON, TODAY, REV = 'PUN3', 'CARTHAGE', 'carthage-siege', 'carthage-146', '2026-12-02', 'Needs review'
ROM, CAR = 'PUN-ROM', 'PUN-CAR'
APP, POLY, GOLD, HOY, DEM, PLEI, HS, YL, HURST = 'S203', 'S196', 'S199', 'S201', 'S185', 'S186', 'S230', 'S231', 'S232'
PH = 'PH-PW-CA%d'
ZERO = '-0146-03-01'                      # the playback's own clock starts here: a counting device, never shown as a day
NOHOUR = 'No day and no hour is in any source: the row is placed by phase, in the order Appian tells it (SR-45).'
SRC = 'S203; S199; S201'                 # Appian (White); Goldsworthy; Le Bohec in the Hoyos Companion
SRCP = 'S203; S196; S199; S201'          # with Polybius 38
S13 = 'read for this session, 2 Dec 2026'
ZR = 'read on the page, 2 Dec 2026, in the copies Morgan attached'   # Zonaras in Loeb Dio II (pp. 391-397) and Lendering\'s Periochae 51; first read that morning through a web reader, then checked on the page
def with_ids(src, text):
    """The source ids of a row: the body's, with any of Polybius, Zonaras and the Periochae that its cross-check cites by id."""
    ids = src.split('; ')
    return '; '.join(ids + [s for s in ('S196', 'S216', 'S229') if s in (text or '') and s not in ids])

G = json.load(open(os.path.join(ROOT, 'data', 'recon', RECON + '.geojson')))
FEAT = {f['properties']['id']: f for f in G['features']}
SHEET = G['sheet']
KX = 111.32 * math.cos(math.radians(36.85)); KY = 110.9
def east(p, m): return (p[0], round(p[1] + m / (KX * 1000), 6))       # a (lat, lon) moved m metres east
def north(p, m): return (round(p[0] + m / (KY * 1000), 6), p[1])
def ll(c): return (c[1], c[0])                                         # a GeoJSON [lon, lat] as (lat, lon)

# ---------------------------------------------------------------- the places the rows are set from (lat, lon)
QUAY = [ll(c) for c in FEAT['CAR-QUAY']['geometry']['coordinates']]    # the quay, south to north
MOLE = [ll(FEAT['CAR-MOLE-01']['geometry']['coordinates'][0]), ll(FEAT['CAR-MOLE-10']['geometry']['coordinates'][1])]
WALL = [ll(c) for c in FEAT['CAR-WALL-LAND']['geometry']['coordinates']]
FRONT = [ll(c) for c in FEAT['CAR-LINE-FRONT']['geometry']['coordinates']]; REAR = [ll(c) for c in FEAT['CAR-LINE-REAR']['geometry']['coordinates']]
LINES_LON = round((FRONT[0][1] + REAR[0][1]) / 2, 5)
BYRSA = (36.85261, 10.32352); COTHON = (36.84565, 10.324804); FORUM = (36.84815, 10.32432)
NEPHERIS = (36.61511, 10.38307)           # the names index point (PN-NEPHERIS, Pleiades 315094: Henchir Bou Beker; probable, PWH-12)
CAMP_R = (36.8625, 10.2350)               # Scipio's first camp: "not far from Carthage" (Appian 114); drawn about 2.6 km outside the wall
CAMP_C = (36.8640, 10.2540)               # the Carthaginian camp five stades outside the wall (Appian 114)

DRAWN = ('Drawn on the WarMapper sketch of Carthage (carthage-146), where every line is rated low: the walls, the lines, the mole, the quay and the streets are drawn from Appian\'s description, not found on the ground. '
         'What the body did is Appian\'s; the place and every length are drawn.')
PHASE_DATE = {  # phase -> (first, last, precision, season): the span the sources give
    1: ('-0146-03-01', '-0146-05-31', 'season', 'spring'), 2: ('-0146-03-01', '-0146-05-31', 'season', 'spring'), 3: ('-0146-01-01', '-0146-12-31', 'year', None),
    4: ('-0146-01-01', '-0146-12-31', 'year', None), 5: ('-0146-06-01', '-0146-08-31', 'season', 'summer'), 6: ('-0146-06-01', '-0146-08-31', 'season', 'summer'),
    7: ('-0146-06-01', '-0146-08-31', 'season', 'summer'), 8: ('-0146-12-01', '-0145-02-28', 'season', 'winter'),
    9: ('-0145-03-01', '-0145-05-31', 'season', 'spring'), 10: ('-0145-03-01', '-0145-05-31', 'season', 'spring'), 11: ('-0145-03-01', '-0145-05-31', 'season', 'spring'),
    12: ('-0145-03-01', '-0145-05-31', 'season', 'spring'), 13: ('-0145-03-01', '-0145-05-31', 'season', 'spring')}
NPH = len(PHASE_DATE)

POS = []; UNITS = []; TRACKS = {}; WORD = {}; ROUTES = []; _n = [0]


def U(key, name, label, side, branch, ech, notes, cmd, strength, src, wording, pages, cross, parent=None, hide=None, loose=None, draw=True):
    """One body of the siege, with the wording, the sections and the cross-check its rows carry unless a row gives its own."""
    uid = 'PW-CA-%s' % key; base = src; src = with_ids(src, cross)
    UNITS.append((uid, name, label, side, 'Rome' if side == ROM else 'Carthage', ech, src, notes, parent and 'PW-CA-%s' % parent, cmd, strength, src, BID, branch))
    WORD[uid] = (base, wording, pages, cross)
    if draw: TRACKS[uid] = (hide, loose)
    return uid


def P(key, ph, activity, place, geom, extra='', method='inferred', conf='low', prec=800, cconf='low', csrc='estimate', callout=None, notes=None, wording=None, pages=None, cross=None):
    """One Positions row. `ph` is (first phase, last phase) or one phase; `geom` a (lat, lon) or a pair of them (a line)."""
    uid = 'PW-CA-%s' % key; src, w, pg, x = WORD[uid]; src = with_ids(src, cross or x)
    if isinstance(ph, int): ph = (ph, ph)
    line = isinstance(geom[0], tuple); a, b = (geom if line else (geom, None))
    _n[0] += 1; pid = 'PW-CA%02d' % _n[0]; d = PHASE_DATE[ph[0]]
    a = (round(a[0], 6), round(a[1], 6)); b = b and (round(b[0], 6), round(b[1], 6))
    POS.append(dict(pos_id=pid, campaign_id=CAMP, battle_id=BID, unit_id=uid, start_earliest=None, start_latest=None, end_earliest=None, end_latest=None, time_basis=NOHOUR, activity=activity,
                    place_description=place, geometry='line' if line else 'point', lat=a[0], lon=a[1], line_end_lat=b[0] if b else None, line_end_lon=b[1] if b else None, via=None,
                    coord_source=csrc, coord_precision_m=prec, coordinate_basis=(DRAWN + ' ' + extra).strip(), coordinate_confidence=cconf,
                    source_ids=src, source_wording=wording or w, position_method=method, overall_confidence=conf, notes=notes, review_status=REV, source_pages=pages or pg, cross_checked_by=cross or x,
                    phase_from=PH % ph[0], phase_to=PH % ph[1], date_precision=d[2], season=d[3], callout=callout))
    return pid


def RT(n, key, a, b, pts, kind, src, wording, notes):
    ROUTES.append({'route_id': 'RPW-CA%d' % n, 'campaign_id': CAMP, 'battle_id': BID, 'unit_id': 'PW-CA-%s' % key, 'kind': kind, 'start': None, 'end': None, 'from_pos_id': a, 'to_pos_id': b,
                   'waypoints (lat, lon; ...)': '; '.join('%.5f, %.5f' % p for p in pts), 'source_ids': src, 'source_wording': wording, 'confidence': 'low', 'notes': notes, 'playback': 'yes'})


# cross-checks, by part of the siege (Goldsworthy and Le Bohec by printed page; Polybius by the Loeb's book, chapter and section)
X_CAMP = 'S199 p. 348: Hasdrubal camped just over half a mile (5 stades) off with 6,000 foot and 1,000 horse (%s). Goldsworthy follows Appian here.' % S13
X_MEG = 'S199 pp. 348-349: two assaulting parties by night against two widely separated sections of wall; S201 p. 440 (%s). Le Bohec calls it a landing of 4,000 men toward Djebel Khaoui; Appian has a night attack by land (PWH-84). Zonaras 9.29 (S216, Loeb Dio II p. 393): Piso camped opposite certain gates, others were sent to a small gate far off, and about midnight Scipio got inside the wall with deserters as guides and opened the small gate from within: by land and by night, as Appian. But Zonaras has the Carthaginians give up the rest of the city at once for the Cothon and Byrsa, where Appian has Scipio withdraw (117); and his Megalia is the cliff-top place Mancinus had seized from his ships and still held (p. 391) (%s).' % (S13, ZR)
X_LINES = 'S199 p. 349: he moved forward onto the isthmus; twenty days; a great rectangle of ditches with a rampart 12 feet high and towers. S201 p. 440: a double fortification barring the isthmus (%s). Zonaras 9.29 (S216, Loeb Dio II p. 393) says only that Scipio shut the Carthaginians in with a palisade and a wall after they fled to the Cothon and Byrsa (%s).' % (S13, ZR)
X_FAM = 'S199 p. 349: a few ships kept getting through; the supplies kept for the 30,000 defenders. Polybius 38.8 (S196): famine, deaths and desertions while Hasdrubal feasted (%s). Zonaras 9.29 (S216, Loeb Dio II p. 393): Bithias ran merchantmen into the harbour from the mainland opposite when it blew a gale; 9.30 (p. 395): famine, desertions and deaths once the harbour was shut (%s).' % (S13, ZR)
X_MOLE = ('S199 p. 349; S201 p. 440 (%s). Polybius 38.19.1 (S196, from Plutarch) speaks of the mole. Livy, Periochae 51.2 (S229): Scipio blocked the old harbour. Zonaras 9.29-30 (S216, Loeb Dio II pp. 393-395): the narrow entrance was filled up, '
          'with many fights during the work, and the work was finished (%s). Appian says only that Scipio meant to close the mouth (121).' % (S13, ZR))
X_CUT = 'S199 pp. 349-350: a new channel connecting the military harbour with the sea, fifty triremes; S201 p. 440: a new channel due east (%s).' % S13
X_SEA = 'S199 p. 350; S201 p. 440, who has the Carthaginians try their luck at sea twice in summer 147 (PWH-88) (%s). Livy, Periochae 51.2 (S229): a new harbour dug, a fleet built quickly and in secret, one sea battle, lost. Zonaras (S216) has no new channel and no sea battle (%s).' % (S13, ZR)
X_QUAY = 'S199 pp. 350-351, who has the Romans attack the quay from the new mole and the swimmers cross the harbour; S201 p. 441, who puts the foothold on Falbe\'s quadrilateral at the entry to the ports (PWH-87: the quay is drawn there); Polybius 38.19.1 (S196, Loeb VI pp. 433-435; from Plutarch; set under the fall of the city): with Scipio at the wall and the Carthaginians still defending from the citadel, Polybius advised blocking the shallow sea between them so that the enemy could not cross and attack the mole, and Scipio answered that it was absurd with the wall taken and the Romans inside the town (%s). Zonaras (S216) has no fight for a quay: only fighting by night and day and engines built against the Roman engines (9.30, Loeb Dio II p. 395) (%s).' % (S13, ZR)
X_NEPH = 'S199 p. 351: a main assault on the breach and a second party on the far side of the camp; Gulussa pursues; S201 p. 441 (%s). Livy, Periochae 51.3 (S229): Scipio destroyed Hasdrubal\'s stronghold on rough ground near Nepheris. Zonaras 9.30 (S216, Loeb Dio II p. 395) names no Nepheris: Scipio halves the army, sends Laelius against a fortress held by Bithias and goes between the two until it falls (%s).' % (S13, ZR)
X_END = ('S199 pp. 351-353; S201 pp. 441-442; Polybius 38.20-21 (S196), who was there (%s). Zonaras 9.30 (S216, Loeb Dio II p. 397): the houses taken over the roofs and through their walls; Hasdrubal and the deserters, with his wife and children, '
         'in the temple of Aesculapius, which the deserters fire; Hasdrubal comes out to Scipio as a suppliant. Livy, Periochae 51.5 (S229): his surrender and his wife\'s death (%s).' % (S13, ZR))       # the assault as a whole and the surrender
X_CITY = ('S199 pp. 351-353; S201 pp. 441-442 (%s). Zonaras 9.30 (S216, Loeb Dio II p. 397): the Carthaginians burn the dockyard and most other buildings by night and withdraw into Byrsa; the Romans take the harbour and work up to Byrsa '
          'over the roofs and through the house walls. He names no Laelius, forum or streets (%s).' % (S13, ZR))     # the harbour, the forum, the streets: Polybius\'s fragments do not reach them
X_LAE = ('Zonaras 9.30 (S216, Loeb Dio II p. 395) has Scipio put half the army under his lieutenant Gaius Laelius against a fortress held by Bithias, and names no Nepheris (%s): probably this march, which Appian alone ties to Nepheris (126). '
         'Goldsworthy (S199 p. 351) tells the attack on Nepheris without naming Laelius, and names him only at the harbour in spring 146 (%s).' % (ZR, S13))

# ================================================================ THE ORDER OF BATTLE
U('ROM', 'The Roman army and fleet before Carthage under the consul Scipio Aemilianus', 'Scipio\'s army', ROM, 'Infantry', 'Army',
  'Not drawn itself: its bodies are. Appian gives the consuls of 149 80,000 foot and about 4,000 horse (75); the modern books think four legions with allies, 40,000 to 50,000 (Goldsworthy p. 340; Le Bohec p. 436, as Session 13 read them: PWH-77, not yet on the sheet). '
  'Scipio brought reinforcements in 147 (Appian 112). No source gives its strength during the siege.',
  'P. Cornelius Scipio Aemilianus, consul 147, proconsul 146', 'Not given for 147 or 146.', SRC, 'Appian 112-114.', 'S203 112-114', X_CAMP, draw=False)
U('ARMY', 'The main body of Scipio\'s army', 'Scipio\'s army', ROM, 'Infantry', 'Corps',
  'The whole army but for the bodies drawn apart. From phase 3 it is inside the quadrangle of ditches across the isthmus, which was at once its camp and a fort (Appian 119-120).',
  'P. Cornelius Scipio Aemilianus', 'Not given.', SRC,
  'Appian 114: Scipio pitched his camp not far from Carthage. 119: master of the whole isthmus, he dug a ditch across it from sea to sea a stone\'s throw from the enemy, 25 stades long, then another facing the mainland and two across, with a wall 12 feet high and towers on the side toward Carthage; '
  'in twenty days and nights the work was done and he brought the whole army inside it. 120: it was a camp for himself and a long fort against the enemy\'s country, and the first cause of famine in the city.',
  'S203 114, 119-120', X_LINES, parent='ROM')
U('SC', 'Scipio\'s column for the night attack on Megara', 'Scipio (4,000)', ROM, 'Infantry', 'Brigade',
  'The men Scipio led himself against Megara. The 4,000 is the number he entered with (Appian 117); how many marched is not said.', 'P. Cornelius Scipio Aemilianus', '4,000 entered Megara (Appian 117).', SRC,
  'Appian 117: one night he tried to surprise Megara, a very large suburb next to the city wall, in two places. He sent a force round against the other side and himself advanced 20 stades with axes, ladders and crowbars in silence. He could not scale the wall; '
  'young men climbed an empty private tower outside it, as high as the wall, drove off the guards, threw planks across, got down inside and broke open a gate. He entered with 4,000. Among the gardens, walls, hedges and water channels he feared an ambush in the dark and withdrew.',
  'S203 117', X_MEG, parent='ROM', hide='yes')
U('RD', 'The force sent round against the other side of Megara', 'Second column', ROM, 'Infantry', 'Detachment',
  'Not a body by any name: the men Scipio sent round. Their number and their leader are not given.', None, 'Not given.', SRC,
  'Appian 117: he sent a force round against the opposite side. When a shout rose from the walls they shouted back, first Scipio\'s men and then those who had gone round, and the Carthaginians were terrified to be attacked on two sides at night.',
  'S203 117', X_MEG, parent='ROM', hide='yes')
U('FLEET', 'The Roman fleet off Carthage', 'Roman fleet', ROM, 'Naval', 'Fleet',
  'Serranus had come out with Scipio to take the fleet from Mancinus (Appian 114); Appian does not name him again. The fleet of 149 was 50 quinqueremes and 100 hemioliae, with open boats and transports (75); its strength in 147 is not given.',
  'Serranus (Appian 114)', 'Not given for 147.', SRC,
  'Appian 114: Serranus had come with Scipio to take command of the fleet. 120: Scipio\'s ships blockaded Carthage, but did not keep their place all the time or lie close together: there was no shelter and the sea was full of reefs, and they could not anchor near the city with the enemy on the walls and the sea breaking on the rocks. '
  '122: when the new fleet came out the Roman ships were in disorder, their sailors and rowers away at the siege of the walls. Three days later they met the Carthaginians in good order and fought until evening. 123: they attacked the ships moored at the quay.',
  'S203 114, 120, 122-123', X_SEA, parent='ROM')
U('SIDE', 'Five ships of Side, allies of Rome', 'Ships of Side (5)', ROM, 'Naval', 'Squadron',
  'Side, in Pamphylia. Their trick was copied by the whole fleet.', None, 'Five ships (Appian 123).', SRC,
  'Appian 123: five ships of the Sidetae, allies of Scipio, dropped anchor some way out on long ropes, rowed in to strike the Carthaginian ships and hauled themselves back stern first by the ropes. The whole fleet copied them and did great damage until night.',
  'S203 123', X_SEA, parent='FLEET', hide='yes')
U('MOLE', 'The working parties on the mole', 'Mole builders', ROM, 'Infantry', 'Detachment',
  'Appian has the whole army at the work by day and night; drawn as one body at the head of the work.', None, 'Not given: "the whole army" (Appian 121).', SRCP,
  'Appian 121: to close the harbour mouth he carried a mole into the sea from the tongue of land between the lake and the sea, straight for the mouth, of heavy stones, 24 feet wide at the top and four times that at the base, the whole army working day and night.',
  'S203 121; S196 38.19.1', X_MOLE, parent='ROM', hide='yes')
U('QF', 'The Roman force on the quay', 'On the quay', ROM, 'Infantry', 'Brigade',
  'In phase 7 the men and engines attacking the quay, whose number is not given; from the end of that phase the 4,000 Scipio put on his brick wall there.', None, '4,000 on the brick wall (Appian 125). The attacking force is not counted.', SRCP,
  'Appian 124: at daylight Scipio attacked the quay, because it commanded the harbour, and beat down part of its parapet with rams. 125: with new engines and mounds he burned the towers the Carthaginians had added and drove them off; '
  'master of the whole quay, he fortified it and built a brick wall as high as the wall of Carthage and not far from it, and put 4,000 men on it to throw darts and javelins. And the summer ended.',
  'S203 124-125', X_QUAY, parent='ROM')
U('LAE', 'The force under Gaius Laelius', 'Laelius', ROM, 'Infantry', 'Brigade',
  'Scipio\'s legate. Appian names him twice: sent by land to Nepheris (126) and first into the round harbour (127).', 'C. Laelius', 'Not given.', SRC,
  'Appian 126: Scipio went against Diogenes at Nepheris by the lake and sent Gaius Laelius by land. 127: while the Carthaginians were turned toward the rectangular part of the Cothon, which Hasdrubal had fired, Laelius climbed unseen onto the other, round part.',
  'S203 126-127', X_CITY, parent='ROM', hide='yes')
U('SN', 'The picked men Scipio led at Nepheris', 'Scipio (3,000)', ROM, 'Infantry', 'Regiment',
  'The 3,000 who attacked the breach. Scipio himself went to and fro between Carthage and Nepheris through the winter.', 'P. Cornelius Scipio Aemilianus', '3,000 picked men at the breach (Appian 126).', SRC,
  'Appian 126: at the beginning of winter Scipio went against Diogenes, who held Nepheris, going by the lake. He camped two stades from Diogenes, left Gulussa to press him, and went to and fro between the two places. '
  'When two of the spaces between Diogenes\'s towers were down he set 3,000 picked men before the breach, to attack in close bodies one behind another, and 1,000 in ambush in the rear.',
  'S203 126', X_NEPH, parent='ROM', hide='yes')
U('NA', 'The thousand in ambush at Nepheris', 'Ambush (1,000)', ROM, 'Infantry', 'Battalion', None, None, '1,000 picked men (Appian 126).', SRC,
  'Appian 126: the 1,000 in ambush, unseen, fell on the rear of the camp, tore down the palisade and climbed in. When the first were inside the Africans panicked and fled, thinking them far more than they were.',
  'S203 126', X_NEPH, parent='ROM', hide='yes')
U('GUL', 'Gulussa\'s Numidian horse and elephants', 'Numidians (Gulussa)', ROM, 'Cavalry', 'Brigade',
  'Gulussa, son of Masinissa, on Rome\'s side since 148 (Appian 107). His elephants are drawn with his horse as one body.', 'Gulussa, king of the Numidians', 'Not given.', SRC,
  'Appian 126: Scipio left Gulussa to keep Diogenes busy without pause. When the camp broke, Gulussa pursued with his Numidian cavalry and elephants and made a great slaughter.',
  'S203 126', X_NEPH, parent='ROM', hide='yes')
U('AS', 'Scipio\'s assault force in the city', 'Scipio\'s assault', ROM, 'Infantry', 'Division',
  'The men who fought from the harbour to Byrsa, relieved in turns for six days and nights (Appian 130). Their number is not given.', 'P. Cornelius Scipio Aemilianus', 'Not given.', SRCP,
  'Appian 127: when spring came Scipio attacked Byrsa and the harbour called Cothon. The wall round the Cothon taken, he seized the forum next to it and, night falling, stayed there under arms. 128: three streets climbed from the forum to Byrsa between houses six storeys high; '
  'the Romans took the first houses and fought from roof to roof over planks, and in the streets below. When Scipio reached Byrsa he fired the three streets together. 130: six days and nights went in this, the men relieved in turns.',
  'S203 127-130; S196 38.19-22', X_END, parent='ROM')
U('FR', 'The four thousand fresh troops of the second day', 'Fresh troops (4,000)', ROM, 'Infantry', 'Brigade', None, None, '4,000 (Appian 127).', SRC,
  'Appian 127: at daylight he brought in 4,000 fresh troops. They went into the temple of Apollo, whose statue stood there gilded in a shrine of beaten gold of 1,000 talents\' weight, and hacked it up with their swords, deaf to their officers, until they had shared it; then they went back to their duty.',
  'S203 127', X_CITY, parent='ROM', hide='yes')

U('CAR', 'The defenders of Carthage under Hasdrubal the Boetharch', 'Carthage', CAR, 'Infantry', 'Army',
  'Not drawn itself: its bodies are. Hasdrubal, who had commanded the field army at Nepheris, took command in the city in 148 (Appian 111).', 'Hasdrubal the Boetharch',
  '30,000 soldiers, the only ones he fed (Appian 120). The people of the city are not counted by any source read.', SRCP, 'Appian 114, 118, 120; Polybius 38.7-8.', 'S203 114, 118, 120; S196 38.7-8', X_FAM, draw=False)
U('GAR', 'Hasdrubal\'s garrison on the walls', 'Garrison (30,000)', CAR, 'Infantry', 'Corps',
  'Drawn on the wall across the isthmus, facing the Roman lines: where it stood is not said. The 30,000 are the soldiers Hasdrubal fed.', 'Hasdrubal the Boetharch', '30,000 (Appian 120).', SRCP,
  'Appian 119: as Scipio dug a stone\'s throw from them the enemy were not idle; he worked and fought the whole 25 stades. 120: what came in by sea Hasdrubal gave to his 30,000 soldiers alone, and the people starved. '
  '127: Hasdrubal one night fired the rectangular part of the Cothon, and the Carthaginians were turned toward that quarter.',
  'S203 119-120, 127; S196 38.8.11', X_FAM, parent='CAR', hide='yes')
U('HC', 'The camp of Hasdrubal and Bithya outside the walls', 'Camp outside the walls', CAR, 'Infantry', 'Brigade',
  'Abandoned in the panic of the night attack on Megara; Scipio burned it (Appian 119).', 'Hasdrubal the Boetharch and Bithya, the cavalry general', '6,000 foot and 1,000 horse, well trained, with Hasdrubal and Bithya, besides the men who had come out of the city (Appian 114; Goldsworthy p. 348).', SRC,
  'Appian 114: the Carthaginians came out five stades from the walls and fortified a camp opposite Scipio; Hasdrubal and Bithya joined them there with 6,000 foot and 1,000 horse. 117: in the alarm those camped outside left their fortification and rushed to Byrsa with the rest. '
  '119: Scipio burned the camp they had abandoned the day before.',
  'S203 114, 117, 119', X_CAMP, parent='CAR', hide='yes')
U('MG', 'The guards on the wall of Megara', 'Megara\'s guards', CAR, 'Infantry', 'Detachment', None, None, 'Not given.', SRC,
  'Appian 117: a shout was raised from the walls. Javelins from the tower drove the guards from the wall. When Scipio was inside, the Carthaginians fled to Byrsa as if the rest of the city were taken.',
  'S203 117', X_MEG, parent='CAR', hide='yes')
U('BI', 'Bithya\'s supply ships', 'Supply ships', CAR, 'Naval', 'Squadron',
  'Bithya himself was outside the city gathering food. Merchantmen under sail, with an occasional trader: drawn as one body.', 'Bithya, the cavalry general (sending them)', 'Not given.', SRCP,
  'Appian 120: Bithya, sent out earlier to gather food, did not dare break through Scipio\'s lines and sent supplies a long way round by sea. His ships, and a merchant now and then, waited for a strong wind off the sea, spread their sails and ran in; the Roman galleys could not catch merchantmen running before the wind.',
  'S203 120', X_FAM, parent='CAR', hide='yes')
U('CF', 'The new Carthaginian fleet', 'New fleet (50 triremes)', CAR, 'Naval', 'Fleet',
  'Built in secret from old timber while the mole advanced. Appian says triremes and quinqueremes were built and that fifty triremes came out.', None, '50 triremes, with pinnaces, brigantines and other small craft (Appian 121).', SRC,
  'Appian 121: they built triremes and quinqueremes from old material, in secret; at dawn they opened the new entrance and came out with fifty triremes and many small craft. 122: they only showed themselves and went back in. Three days later they came out to fight; the battle was even until evening. '
  '123: unable to get in at the mouth, the large ships took refuge at a wide quay built against the city wall and lay with their bows outward. At night those that survived withdrew into the city.',
  'S203 121-123', X_SEA, parent='CAR', hide='yes')
U('SB', 'The small craft of the new fleet', 'Small craft', CAR, 'Naval', 'Squadron', None, None, 'Not given.', SRC,
  'Appian 121: they came out at dawn with fifty triremes and many small craft. 122: in the battle the small boats ran in under the tall Roman ships, holed their sterns and broke oars and rudders. 123: the small boats withdrew first, tangled together at the entrance by their numbers and blocked the mouth, so that the large ships could not get in.',
  'S203 121-123', X_SEA, parent='CF', hide='yes')
U('QD', 'The defenders of the quay', 'Quay defenders', CAR, 'Infantry', 'Detachment', None, None, 'Not given.', SRCP,
  'Appian 123: a small parapet had been built on the quay during this war; the Carthaginians met the attack from the ships, from the quay and from the parapet. 125: by day they rebuilt the broken outwork and added towers; the Romans burned some and drove them off.',
  'S203 123, 125', X_QUAY, parent='CAR', hide='yes')
U('SW', 'The men of the night sally against the engines', 'Night swimmers', CAR, 'Infantry', 'Detachment', 'Naked, carrying unlit torches.', None, 'Not given.', SRCP,
  'Appian 124: by night they came against the Roman engines, not by land, for there was no way, nor in ships, for the water was too shallow, but naked with unlit torches, wading breast-deep or swimming. At the engines they lit the torches, took many wounds, burned the engines and put the Romans to flight; '
  'panic ran through the whole camp, and Scipio rode out with horsemen and had those who would not stop cut down. Then they swam home.',
  'S203 124', X_QUAY, parent='CAR', hide='yes')
U('DI', 'Diogenes\'s army in the camp by Nepheris', 'Diogenes', CAR, 'Infantry', 'Corps',
  'The Carthaginian field army, which had fed the city and kept Africa loyal. Diogenes had succeeded Hasdrubal in command of it.', 'Diogenes', 'Not given. Appian\'s 70,000 killed (counting those who were not soldiers), 10,000 taken and about 4,000 escaped are rated low (PWH-90).', SRC,
  'Appian 126: Diogenes held Nepheris as Hasdrubal\'s successor, in a camp with towers. When the breach was attacked in front the Africans were drawn there; the thousand broke in behind and they fled. The town of Nepheris was taken too, after a siege of 22 days in hard winter weather.',
  'S203 126', X_NEPH, parent='CAR', hide='yes')
U('HG', 'The guards of the Cothon', 'Harbour guards', CAR, 'Infantry', 'Detachment', None, None, 'Not given.', SRC,
  'Appian 127: the Romans climbed on all sides and bridged the gaps with timbers, engines and scaffolding; the guards resisted feebly, weak with hunger and downcast.',
  'S203 127', X_CITY, parent='CAR', hide='yes')
U('ST', 'The defenders of the three streets', 'Street defenders', CAR, 'Infantry', 'Division', 'Soldiers and townspeople together, fighting from the houses.', None, 'Not given.', SRC,
  'Appian 128: Byrsa, where most of the people had taken refuge. From the houses along the three streets the Romans were pelted with missiles. War went on across the roofs and in the streets below. 129: when the streets were fired, the old, the women and the children who had hidden in the houses fell with them. 130: on the seventh day 50,000 men and women came out of Byrsa by a narrow gate.',
  'S203 128-130', X_CITY, parent='CAR', hide='yes')
U('DE', 'The Roman deserters, with Hasdrubal and his family, in the temple of Eshmun', 'Deserters (900)', CAR, 'Infantry', 'Battalion',
  'Appian calls the god Aesculapius; the Punic god is Eshmun. Scipio refused terms to deserters.', 'Hasdrubal the Boetharch, until he gave himself up', 'About 900 (Appian 130).', SRCP,
  'Appian 130: on the seventh day suppliants came from the temple of Aesculapius, the richest in the citadel; Scipio granted life to all who would come out of Byrsa except the deserters, and 50,000 men and women came out by a narrow gate. '
  'About 900 Roman deserters went up into the temple with Hasdrubal, his wife and their two boys; it stood high on rock, reached by sixty steps. Worn out, they left its enclosure for the shrine and the roof. 131: Hasdrubal came secretly to Scipio with an olive branch; the deserters fired the temple and died in it, and his wife killed her children and herself.',
  'S203 130-131; S196 38.20', X_END, parent='CAR')

# ================================================================ THE POSITIONS, BY PHASE
PL_ISTH = 'On the isthmus west of the city'; PL_WALL = 'On the wall across the isthmus'; PL_MEG = 'At the wall of Megara, the northern suburb'
PL_HARB = 'At the harbours'; PL_QUAY = 'On the quay, by the old harbour mouth'; PL_SEA = 'Off the sea front of the city'
PL_ST = 'In the three streets between the forum and Byrsa'; PL_NEPH = 'By Nepheris (near modern Henchir Bou Beker), about 25 km south-south-east of Carthage'
N_CAMP = 'Appian says only "not far from Carthage" (114): drawn about 2.6 km outside the drawn wall, so that the 20 stades of the night march to Megara fit (117).'
N_C5 = 'Appian gives five stades from the walls (114): drawn 0.9 km outside the drawn wall, opposite the Roman camp. Where along the wall is not said.'
N_LINES = ('Appian puts the whole army inside the quadrangle (119). The quadrangle is drawn across the isthmus about 190 m outside the drawn wall (PWH-89); the body is a line between its two long ditches so it can be read.')
N_GAR = 'Drawn just inside the drawn line of the triple wall, facing the Roman lines. Appian does not say where in the city the soldiers stood.'
def lines_row(lat0, lat1): return ((lat0, LINES_LON), (lat1, LINES_LON))

# ---- phase 1: Scipio before Carthage
P('ARMY', (1, 2), 'In camp before Carthage; Scipio drives out the traders and restores discipline', PL_ISTH, CAMP_R, N_CAMP, prec=3000,
  wording='Appian 114: Scipio pitched his camp not far from Carthage. 115-117: he found discipline gone and a crowd of traders in the camp, called the army together, and expelled the useless.', pages='S203 114-117', cross=X_CAMP)
P('SC', 1, 'In camp with the army', PL_ISTH, north(east(CAMP_R, 250), -260), N_CAMP + ' Not a body apart until the night attack: set beside the main body so it can be seen setting off.', prec=3000, cross=X_CAMP)
P('RD', 1, 'In camp with the army', PL_ISTH, north(east(CAMP_R, 250), 260), N_CAMP + ' Not a body apart until the night attack: set beside the main body so it can be seen setting off.', prec=3000, cross=X_CAMP)
P('HC', 1, 'Camped five stades outside the walls, facing Scipio', PL_ISTH, CAMP_C, N_C5, prec=2000, callout='Hasdrubal and Bithya camp five stades outside the walls with 6,000 foot and 1,000 horse.')
P('MG', (1, 1), 'On the wall of Megara', PL_MEG, ((36.8765, WALL[0][1] + 0.0010), (36.8850, WALL[0][1] + 0.0010)),
  'Megara\'s wall is drawn as the northern stretch of the outer wall, where the suburb met the isthmus (PWH-84). Where Megara ended and the inner city began is not known.', prec=2000)
P('GAR', (1, 8), 'Holding the wall across the isthmus; from phase 3, fed while the people starve', PL_WALL, ((36.8545, WALL[0][1] + 0.0022), (36.8750, WALL[0][1] + 0.0022)), N_GAR, prec=2000)
# ---- phase 2: the night attack on Megara
SC_IN = P('SC', 2, 'By night to the wall of Megara, 20 stades; over by a private tower and in through a gate with 4,000; then withdrawn', 'Inside Megara, just within its wall', (36.8808, WALL[0][1] + 0.0052),
  'Drawn just inside the northern stretch of the drawn wall. The tower and the gate are not located. He withdrew the same night; the row is where he got to.', prec=2000,
  callout='Scipio gets into Megara by night with 4,000 men, then pulls back out of its gardens and ditches.')
RD_AT = P('RD', 2, 'Sent round against the other side of Megara; shouting from there when the alarm was raised', 'Outside the wall of Megara, on its Sebkha side', (36.8866, 10.2685),
  'Appian says "the opposite side" and no more. Drawn on the shore of the Sebkha outside the drawn wall, the only other side that can be reached by land from the isthmus (PWH-84).', prec=2500)
P('MG', 2, 'Driven from the wall; fleeing to Byrsa', 'Between Megara and Byrsa', (36.8600, 10.3180), 'Appian has them flee to Byrsa (117): drawn on the way, north of the hill.', prec=2000)
P('HC', 2, 'Abandoning the camp in the alarm and rushing into Byrsa', 'By Byrsa', (36.8530, 10.3195), 'Appian has those camped outside rush to Byrsa with the rest (117): drawn beside the hill. How they got in is not said.', prec=1500,
  callout='In the alarm the camp outside the walls is abandoned. Next day Hasdrubal tortures Roman prisoners on the wall.')
# ---- phase 3: the lines across the isthmus
P('ARMY', 3, 'Inside the quadrangle of ditches across the isthmus: a camp and a fort that shuts the city off from the land', 'In Scipio\'s lines across the isthmus', lines_row(36.8525, 36.8790), N_LINES,
  method='stated', csrc='named_place', prec=1500, callout='In twenty days and nights Scipio digs a quadrangle of ditches from sea to sea and brings the whole army inside. Nothing more reaches Carthage by land.')
FL1 = P('FLEET', (3, 5), 'Blockading, loosely: no shelter, reefs, and the sea breaking under the walls', PL_SEA, ((36.8420, 10.3430), (36.8600, 10.3500)),
  'Appian says the ships could not anchor near the city or keep station (120): drawn as a line about 1.5 km off the sea front. Where they lay is not said.', prec=3000)
BI1 = P('BI', 3, 'Waiting off the gulf for a strong wind from the sea', 'Out in the gulf, east of the city', (36.8440, 10.3950), 'From where the ships came is not said ("a long way around by water", 120): drawn out in the gulf to the east.', prec=8000)
# ---- phase 4: the mole
BI2 = P('BI', 4, 'Running in before the wind to the harbour mouth, past the Roman ships', 'At the harbour mouth', (36.8349, 10.3272),
  'Drawn at the drawn harbour mouth. That the supplies came in by the harbour mouth is an inference from Appian 121: it was on seeing this that Scipio planned to close the mouth.', prec=1000,
  callout='Supply ships run the blockade on strong onshore winds. Hasdrubal feeds only his 30,000 soldiers.')
P('MOLE', 4, 'Building the mole out from the tongue of land, by day and night', 'On the mole, about a quarter of the way out', north(east(MOLE[0], 90), 65), 'On the drawn mole (PWH-85), about a quarter of the way out.', method='stated', csrc='named_place', prec=700,
  callout='Scipio builds a mole of heavy stones from the sandbar straight for the harbour mouth.')
CF0 = P('CF', 4, 'Being built in secret inside the harbour, from old timber', 'In the round harbour', north(COTHON, 108), 'Appian says the work went on inside the harbour (121) and that the round harbour held the ship sheds (96): drawn on its water.', prec=250, cconf='medium',
  notes='The place is rated medium because the round harbour is known on the ground (the lagoon at Salammbo); that the ships were built in it and not in the rectangular harbour is an inference.')
# ---- phase 5: the new channel and the new fleet
P('MOLE', 5, 'Carrying the mole on toward the harbour mouth', 'On the mole, at its seaward end', north(east(MOLE[1], -110), -75), 'On the drawn mole (PWH-85), near the drawn mouth.', method='stated', csrc='named_place', prec=700)
CF1 = P('CF', 5, 'Out by the new entrance at dawn with fifty triremes; shows itself and goes back in', 'Off the new entrance', (36.8446, 10.3338), 'Drawn just outside the drawn new channel (PWH-86).', prec=800,
  callout='At dawn the Carthaginians open a new channel to the open sea and bring out fifty new triremes. They only parade, and go back in.')
SB1 = P('SB', 5, 'Out with the fleet', 'Off the new entrance', (36.8436, 10.3330), 'Drawn beside the fleet.', prec=800)
# ---- phase 6: the battle off the harbour
FL2 = P('FLEET', 6, 'Fighting the new fleet until evening; then attacking the ships at the quay, and hurt each time it turns away', 'Off the quay', (east(QUAY[0], 330), east(QUAY[-1], 330)),
  'Drawn as a line about 330 m off the drawn quay (PWH-87). Where the day\'s fighting began is not said.', prec=1000)
P('SIDE', 6, 'Anchored out on long ropes: rowing in to strike and hauling back stern first', 'Off the quay, outside the Roman line', east(QUAY[2], 620), 'Drawn outside the Roman line. Appian says only "at some distance" (123).', prec=1000,
  callout='Five ships of Side anchor on long ropes, row in to ram and haul themselves back. The whole fleet copies them.')
CF2 = P('CF', 6, 'Shut out of the harbour by its own small craft: moored at the quay, bows outward, fighting until night', 'Along the quay', (east(QUAY[0], 55), east(QUAY[-1], 55)),
  'Appian puts the large ships at the quay with their bows outward (123). The quay is drawn beside the old harbour mouth (PWH-87, Morgan\'s choice of 2 Dec 2026, after Goldsworthy p. 351); the ships are a line just off it.', method='stated', csrc='named_place', prec=700,
  callout='Three days later the fleets fight until evening. The small craft jam the new mouth, and the triremes are caught at the quay.')
SB2 = P('SB', 6, 'First back, tangled together and blocking the new entrance', 'In the mouth of the new channel', (36.8451, 10.3303), 'Drawn at the seaward end of the drawn new channel (PWH-86).', prec=600)
P('QD', (6, 7), 'On the quay and its parapet; rebuilding the outwork with towers; at last driven off', PL_QUAY, (east(QUAY[1], -12), east(QUAY[-1], -12)), 'On the drawn quay (PWH-87).', prec=700)
# ---- phase 7: the fight for the quay
FL3 = P('FLEET', (7, 13), 'Lying off the harbours', PL_SEA, ((36.8400, 10.3400), (36.8520, 10.3440)), 'Not mentioned again by Appian after the battle: drawn off the harbours, where the blockade needed it.', prec=3000)
CF3 = P('CF', 7, 'Withdrawn into the city by night, as many as survived; not named again by Appian', 'In the round harbour', north(COTHON, 108), 'Appian says they withdrew "to the city" (123). Drawn on the water of the round harbour, which is known on the ground; that they lay there is an inference.', prec=250, cconf='medium')
P('QF', 7, 'Rams against the parapet of the quay; the engines burned in the night; new engines and mounds; the quay taken', 'At the south end of the quay', east(QUAY[0], -15),
  'On the drawn quay, at the end nearest the drawn mole (PWH-87). Appian does not say how the Romans reached it, only that the swimmers had no way to the engines by land (124); Goldsworthy (p. 351) has the attack made from the new mole. Where the engines stood is not known.', prec=700, callout='Scipio batters the quay. Naked swimmers burn his engines by night and panic the camp. He builds again and takes it.')
P('SW', 7, 'Wading and swimming to the engines by night with unlit torches; burning them; swimming home', 'At the Roman engines by the quay', north(east(QUAY[0], -2), 38), 'Drawn at the south end of the drawn quay, beside the Roman force. Appian says they could not reach the engines by land (124); where the engines stood is not known.', prec=700)
# ---- phase 8: Nepheris
P('QF', 8, '4,000 men on the brick wall on the quay, level with the city wall: darts and javelins', 'On Scipio\'s brick wall on the quay', (east(QUAY[0], -20), east(QUAY[-1], -20)),
  'Appian puts 4,000 men on the brick wall he built on the quay (125). The wall is drawn along the drawn quay (PWH-87).', method='stated', csrc='named_place', prec=700)
N_NEPH = ('Nepheris is at the names index point (Henchir Bou Beker: probable, PWH-12). Diogenes\'s camp, the breach and the ambush are not located: the camp is drawn about 550 m north of the town point, the Romans two stades (about 360 m) beyond it, as Appian gives the distance.')
SN0 = P('SN', 7, 'In the lines, before the march (the 3,000 were picked later, at Nepheris)', 'In Scipio\'s lines across the isthmus', (36.8500, LINES_LON), 'Not on record before the march: drawn at the south end of the lines, where Appian put the whole army (119).', prec=1500, pages='S203 119, 126')
LA0 = P('LAE', 7, 'In the lines, before the march', 'In Scipio\'s lines across the isthmus', (36.8815, LINES_LON), 'Not on record before the march: drawn at the north end of the lines, where Appian put the whole army (119).', prec=1500, pages='S203 119, 126-127', cross=X_LAE)
SN1 = P('SN', 8, 'By the lake to Nepheris; camped two stades from Diogenes; 3,000 picked men attack the breach in close bodies', PL_NEPH, ((36.6238, 10.3800), (36.6238, 10.3862)), N_NEPH, prec=5000,
  callout='At the beginning of winter Scipio goes against the field army at Nepheris. 3,000 picked men attack a breach while 1,000 break in behind.')
LA1 = P('LAE', 8, 'Sent by land to Nepheris', PL_NEPH, (36.6262, 10.3770), N_NEPH + ' What Laelius did there is not said: drawn beside Scipio\'s men.', prec=5000, cross=X_LAE)
P('NA', 8, 'In ambush in the rear of the camp; over the palisade when the breach is attacked', PL_NEPH, (36.6172, 10.3840), N_NEPH + ' The rear is drawn on the side of the camp away from the Romans.', prec=5000)
P('GUL', 8, 'Pressing Diogenes without pause; then pursuing with horse and elephants', PL_NEPH, (36.6205, 10.3935), N_NEPH + ' Drawn on the flank of the camp, on the way the fugitives would run.', prec=5000,
  callout='Gulussa\'s Numidian horse and elephants ride down the fugitives. The town falls after 22 more days.')
P('DI', 8, 'In a camp with towers by Nepheris; drawn to the breach, broken from behind', PL_NEPH, ((36.6203, 10.3796), (36.6203, 10.3866)), N_NEPH, method='stated', csrc='named_place', prec=5000)
# ---- phase 9: the Cothon
P('GAR', 9, 'Turned toward the rectangular harbour, which Hasdrubal has set on fire in the night (the 30,000 is Appian\'s figure for 147)', 'By the rectangular harbour', (36.8414, 10.3232),
  'Drawn on the city side of the rectangular harbour, which is known on the ground. Appian says the Carthaginians were turned to that quarter (127); where they stood is drawn.', prec=400)
P('AS', 9, 'Gathered for the assault on the Cothon', 'At the captured quay', north(east(QUAY[0], -40), 40),
  'Appian does not say where Scipio\'s attack came from (127). Goldsworthy (p. 351) has the assault use the captured quay as its base: drawn at the south end of the drawn quay, by the old harbour mouth (PWH-87).', prec=800)
LA2 = P('LAE', 9, 'Up onto the round part of the Cothon, unseen, while the defenders look the other way', 'On the wall of the round harbour', north(east(COTHON, 131), 131),
  'Appian names the round part of the Cothon (127). The round harbour is known on the ground (the lagoon at Salammbo; Pleiades 836358555); on which side Laelius climbed is not said: drawn on the seaward side.', method='stated', csrc='named_place', prec=250, cconf='medium',
  callout='Hasdrubal fires the rectangular harbour, expecting the attack there. Laelius climbs into the round harbour instead.')
P('HG', 9, 'On the wall round the Cothon: a feeble resistance, weak with hunger', 'On the wall of the round harbour', north(COTHON, 195), 'Drawn on the landward side of the drawn ring.', prec=300)
# ---- phase 10: the forum and the temple of Apollo
P('AS', 10, 'In the forum next to the Cothon, under arms through the night', 'In the forum', FORUM,
  'Appian names the forum next to the Cothon (127). The forum has not been found: drawn just north of the round harbour.', method='stated', csrc='named_place', prec=400,
  callout='The wall round the harbour falls. Scipio seizes the forum and holds it under arms through the night.')
P('FR', 10, 'Brought in at daylight; plundering the gold of the temple of Apollo before they will fight', 'At the temple of Apollo, by the forum', north(east(FORUM, 110), 35),
  'Appian puts the temple where the forum was (127). Neither is found: drawn beside the drawn forum.', prec=400, callout='4,000 fresh troops strip the gold from the temple of Apollo before they return to their duty.')
P('ST', 10, 'In the six-storey houses along the three streets', PL_ST, ((36.8491, 10.3224), (36.8491, 10.3256)), 'Across the lower end of the three drawn streets (illustrative lines).', prec=400)
# ---- phase 11: the three streets
P('AS', 11, 'House by house and roof to roof up the three streets, and in the streets below', PL_ST, ((36.8492, 10.3223), (36.8492, 10.3256)), 'Across the three drawn streets (illustrative lines), a third of the way up.', prec=400,
  callout='Three streets of six-storey houses climb to Byrsa. The Romans take them roof by roof, on planks.')
P('ST', 11, 'Fighting from the houses and the roofs', PL_ST, ((36.8503, 10.3221), (36.8503, 10.3254)), 'Across the upper end of the three drawn streets (illustrative lines).', prec=400)
# ---- phase 12: Byrsa reached
P('AS', (12, 13), 'At Byrsa: the three streets fired and cleared for the columns; six days and nights, the men relieved in turns', 'Under the wall of Byrsa', ((36.8507, 10.3220), (36.8507, 10.3252)),
  'At the top of the three drawn streets, under the drawn ring of Byrsa.', prec=400, callout='Reaching Byrsa, Scipio burns the three streets and clears them. The fighting has lasted six days and nights.')
P('ST', 12, 'Driven into Byrsa', 'In Byrsa', (36.8519, 10.3238), 'Inside the drawn ring of Byrsa.', prec=300)
# ---- phase 13: the seventh day
P('DE', 13, 'In the temple of Eshmun on Byrsa, sixty steps up; they fire it and die in it', 'On Byrsa, at the temple of Eshmun (Aesculapius)', (36.8530, 10.3236),
  'Appian names the temple of Aesculapius in the citadel (130). Byrsa is known on the ground (the hill of Saint-Louis; Pleiades 560130183); where on it the temple stood is drawn at the summit.', method='stated', csrc='named_place', prec=300, cconf='medium',
  callout='On the seventh day 50,000 come out of Byrsa. 900 deserters burn themselves in the temple; Hasdrubal gives himself up.')

# ---- rows added after the Opus audit of 2 Dec 2026 (at the end, so that no row id above changes)
P('ARMY', (4, 13), 'Holding the lines across the isthmus; its working parties and assault columns are drawn apart', 'In Scipio\'s lines across the isthmus', lines_row(36.8525, 36.8790),
  'Appian puts the whole army inside the quadrangle when it is finished (119) and calls it Scipio\'s camp (120). He does not place the army again: he has the whole army at work on the mole (121) and a panic through "the whole camp" '
  'during the fight for the quay (124), without saying which camp. That the main body lay in the lines to the end is inferred. The quadrangle is drawn across the isthmus about 190 m outside the drawn wall (PWH-89).', prec=1500)
P('QF', (9, 13), 'Holding the brick wall on the quay', 'On Scipio\'s brick wall on the quay', (east(QUAY[0], -20), east(QUAY[-1], -20)),
  'Appian puts the 4,000 on the wall at the end of the summer of 147 (125) and does not mention them again; Goldsworthy (p. 351) has the last assault use the captured quay as its base. That they stayed on the wall through the spring is inferred. '
  'The wall is drawn along the drawn quay (PWH-87).', prec=700)
P('FLEET', (1, 2), 'Off Carthage, having brought Scipio from Utica', PL_SEA, ((36.8420, 10.3430), (36.8600, 10.3500)),
  'Appian brings the fleet to Carthage with Scipio (114) and does not say where it lay afterwards: drawn where the blockade is drawn from phase 3.', prec=3000, pages='S203 114')

# ---- the ways the playback draws between rows (none is in a source)
RT(1, 'SC', 'PW-CA02', SC_IN, [(36.8700, 10.2470), (36.8790, 10.2580), (36.8808, 10.2632)], 'land', 'S203', 'Appian 117: he advanced 20 stades in silence.',
   'Drawn from the drawn camp to the northern stretch of the drawn wall, about 3.6 km. That he marched 20 stades is Appian\'s; the way is not in a source.')
RT(2, 'RD', 'PW-CA03', RD_AT, [(36.8740, 10.2440), (36.8835, 10.2560), (36.8850, 10.2650)], 'land', 'S203', 'Appian 117: he sent a force round against the opposite side.', 'Drawn round by the shore of the Sebkha. The way is not in a source.')
RT(3, 'BI', BI1, BI2, [(36.8400, 10.3600), (36.8356, 10.3320)], 'sea', 'S203', 'Appian 120: they spread their sails before a strong wind from the sea and ran in.', 'Drawn from the gulf to the drawn harbour mouth. The course is not in a source.')
WEST = [(36.8450, 10.2350), (36.8350, 10.2050), (36.8150, 10.1800), (36.7900, 10.1750), (36.7600, 10.2100), (36.7300, 10.2600), (36.6900, 10.3100), (36.6500, 10.3550)]
RT(4, 'SN', SN0, SN1, WEST + [(36.6300, 10.3780)], 'land', 'S203', 'Appian 126: he moved in person to Nepheris, going by the lake.',
   'Drawn round the west shore of the lake, past Tunes, and south-east to Nepheris. "By the lake" may mean along its shore or across it by boat (PWH-95); the way is not in a source.')
RT(5, 'LAE', LA0, LA1, [(36.8600, 10.2350), (36.8200, 10.1600), (36.7650, 10.1500), (36.7100, 10.2200), (36.6600, 10.3300), (36.6320, 10.3740)], 'land', 'S203', 'Appian 126: sending Gaius Laelius by land.',
   'Drawn inland of Scipio\'s way, west of the lake. The way is not in a source.')
RT(6, 'LAE', LA1, LA2, [(36.6600, 10.3450), (36.7150, 10.2900), (36.7600, 10.2800), (36.7750, 10.2798), (36.7905, 10.2815), (36.8070, 10.3000), (36.8200, 10.3108), (36.8300, 10.3196), (36.8362, 10.3238), (36.8372, 10.3268), (36.8400, 10.3274), (36.8440, 10.3290)], 'land',
   'S203', 'Appian 127: Laelius mounted the round part of the Cothon.',
   'How Laelius came back from Nepheris and how he reached the harbour are not in a source. Drawn up the tongue of land between the lake and the sea, by which the Romans had reached the mole, and along the shore to the round harbour.')
RT(7, 'CF', CF0, CF1, [(36.84570, 10.32640), (36.84545, 10.32800), (36.84505, 10.33050)], 'sea', 'S203', 'Appian 121: they opened the new entrance at dawn and passed out.', 'Along the drawn new channel (PWH-86).')
RT(8, 'CF', CF2, CF3, [(36.8415, 10.3302), (36.8452, 10.3312), (36.84545, 10.32800), (36.84570, 10.32640)], 'sea', 'S203', 'Appian 123: night ended the battle and the Carthaginians withdrew to the city.', 'North along the sea front from the drawn quay and back by the drawn new channel (PWH-86, PWH-87). Appian does not say by which way they got in; Goldsworthy (p. 350) supposes the new entrance had been cleared.')

# rows that are rightly on the water though the body is not a ship (the builders on the mole), and ships that lie inside the harbour
ON_WATER_OK = {p['pos_id'] for p in POS if p['unit_id'] == 'PW-CA-MOLE'}

# ================================================================ THE PHASES
# (n, label, text, basis, sources)
PHASES = [
    (1, 'Scipio before Carthage', 'Scipio Aemilianus, consul for 147, has taken over an army that had lost its discipline. He clears the traders out of the camp. Hasdrubal and Bithya have brought 6,000 foot and 1,000 horse into a camp five stades outside the walls, facing him.',
     'Appian 114-117. The season is Le Bohec\'s (p. 440: Scipio\'s siege began in the spring of 147; Goldsworthy p. 347 has "early 147"): Appian gives none. Where either camp stood is not known.', SRC),
    (2, 'The night attack on Megara', 'By night Scipio attacks Megara, the great garden suburb, in two places. His men cross from an empty tower to the wall and open a gate, and he enters with 4,000. The defenders, and the camp outside, flee to Byrsa. Among walls, hedges and water channels in the dark he withdraws. '
     'Next day Hasdrubal tortures Roman prisoners on the wall and kills councillors who protest.',
     'Appian 117-118. Le Bohec makes it a landing (PWH-84). Where the wall was crossed is not known.', SRC),
    (3, 'The lines across the isthmus', 'Scipio burns the abandoned camp. A stone\'s throw from the walls he digs a ditch across the isthmus from sea to sea, 25 stades long; then a second facing the mainland, and two across. On the side toward Carthage he builds a wall 12 feet high with towers, '
     'the tallest in the middle with a wooden lookout of four storeys. It takes twenty days and nights, fighting all the while. The city is cut off from the land and begins to starve.',
     'Appian 119-120. Appian gives the twenty days and no season: it falls between the spring and the summer of 147. Zonaras (9.29) has only a palisade and a wall round the Carthaginians. Where the lines ran is not known (PWH-89).', SRC + '; S216'),
    (4, 'The mole', 'Food still comes in by sea when the wind is strong. To close the harbour mouth Scipio builds a mole of heavy stones from the tongue of land toward the mouth, 24 feet wide at the top, the army working day and night. The Carthaginians, in secret, start to dig another way out and to build ships from old timber.',
     'Appian 120-121; Polybius 38.19.1. No source read gives the season in which the mole was begun, so the year alone is shown. The line of the mole is not known (PWH-85).', SRCP),
    (5, 'The new channel and the new fleet', 'As the mole nears the mouth, the Carthaginians, women and children digging too, open a new entrance toward the open sea at dawn and bring out fifty triremes and many small craft. The Roman ships are unmanned and in disorder. The new fleet only shows itself and goes back in.',
     'Appian 121-122; Goldsworthy pp. 349-350. The summer is Le Bohec\'s (p. 440) and fits Appian 125, where the summer ends with the quay. Where the channel was cut is not known (PWH-86). Appian says Scipio meant to close the old mouth and not that he did; the Periochae (51.2) and Zonaras (9.30) say it was closed.', SRC + '; S216; S229'),
    (6, 'The battle off the harbour', 'Three days later the fleets fight until evening, and the small Carthaginian craft do the tall Roman ships much harm. Withdrawing, the small craft jam the new mouth. The triremes moor along a quay under the city wall with their bows outward. '
     'The Romans attack them and suffer whenever they turn away, until five ships of Side show how to strike and haul back on anchor ropes. Night ends it.',
     'Appian 122-123. Le Bohec counts two battles (PWH-88). Where the quay was is argued (PWH-87): it is drawn beside the old harbour mouth.', SRC),
    (7, 'The fight for the quay', 'At daylight Scipio batters the quay\'s parapet with rams. By night naked Carthaginians wade and swim to the engines and burn them, and panic runs through the Roman camp. The defenders rebuild with towers; Scipio builds new engines and mounds, burns the towers and takes the quay. '
     'On it he builds a brick wall as high as the city wall and mans it with 4,000. The summer ends.',
     'Appian 124-125, who ends the summer here; Goldsworthy (p. 351) has the brick wall finished at the beginning of autumn 147.', SRC),
    (8, 'Nepheris', 'At the beginning of winter Scipio turns on the field army that feeds the city. He goes to Nepheris by the lake and sends Laelius by land, camps two stades from Diogenes, and leaves Gulussa to press him. When two stretches between the towers are down, 3,000 picked men attack the breach '
     'and 1,000 break in behind. Gulussa\'s horse and elephants pursue. The town falls after 22 more days, and the rest of Africa gives up.',
     'Appian 126. Polybius records a parley this winter between Hasdrubal and Gulussa (38.7-8). Appian\'s 70,000 dead are rated low (PWH-90). The site is probable, not certain (PWH-12).', SRCP),
    (9, 'The Cothon', 'When spring comes Scipio attacks Byrsa and the harbour called Cothon. In the night Hasdrubal sets fire to the rectangular part, expecting the attack there. While the defenders look that way, Laelius climbs unseen onto the round part. The Romans swarm up on all sides; the starving guards resist feebly.',
     'Appian 127. Goldsworthy (p. 351) has the assault start from the captured quay; Appian does not say.', SRC),
    (10, 'The forum and the temple of Apollo', 'The wall round the Cothon is taken and Scipio seizes the forum beside it. Night falls, and he holds it under arms. At daylight he brings in 4,000 fresh troops, who hack the gold from the temple of Apollo before they will go on.',
     'Appian 127. The forum and the temple have not been found.', SRC),
    (11, 'The three streets', 'Three streets climb from the forum to Byrsa between houses six storeys high. The Romans take the first houses and cross from roof to roof on planks, while another fight goes on in the streets below.',
     'Appian 128. Streets of the time have been dug on the slope of Byrsa; which three Appian means is not known (PWH-96).', SRC),
    (12, 'Byrsa reached: the streets burned', 'When Scipio reaches Byrsa he fires the three streets together and has the wreckage cleared so the columns can pass. The old, the women and the children hidden in the houses die in them. Six days and nights go in this fighting, the soldiers relieved in turns; Scipio does not rest.',
     'Appian 128-130.', SRC),
    (13, 'The seventh day', 'On the seventh day suppliants come down from the temple of Eshmun. Scipio grants life to all who will leave Byrsa but the deserters, and 50,000 men and women come out by a narrow gate. About 900 deserters hold the temple with Hasdrubal and his family. '
     'Hasdrubal slips out and surrenders; the deserters fire the temple, and his wife kills her children and herself. Carthage has fallen.',
     'Appian 130-131; Polybius 38.20, who was there. How long the city then burned is in writers not yet read (PWH-92).', SRCP),
]
# (phase, name, summary, sources, short label)
EVENT_ROWS = [
    (1, 'Scipio before Carthage', 'Scipio camps near Carthage and restores discipline. Hasdrubal and Bithya camp five stades outside the walls with 6,000 foot and 1,000 horse.', SRC, 'The camps'),
    (2, 'The night attack on Megara', 'Scipio breaks into Megara by night with 4,000 men and withdraws. The defenders and the camp outside flee to Byrsa. Hasdrubal tortures prisoners on the wall.', SRC, 'Megara'),
    (3, 'The lines across the isthmus', 'In twenty days and nights Scipio digs a quadrangle of ditches from sea to sea, 25 stades long, with a wall and towers facing the city. Carthage is cut off by land and begins to starve.', SRC, 'The lines'),
    (4, 'The mole', 'Scipio builds a mole from the tongue of land toward the harbour mouth to stop the supply ships. The Carthaginians begin a new channel and a new fleet in secret.', SRCP, 'The mole'),
    (5, 'The new channel and the new fleet', 'The Carthaginians open a new entrance at dawn and bring out fifty triremes. They parade before the unready Roman fleet and go back in.', SRC, 'New channel'),
    (6, 'The battle off the harbour', 'Three days later the fleets fight until evening. The small craft jam the new mouth and the triremes are attacked at the quay until night.', SRC, 'Sea battle'),
    (7, 'The fight for the quay', 'Scipio batters the quay; swimmers burn his engines by night; he rebuilds, takes the quay and builds a brick wall on it for 4,000 men. The summer ends.', SRC, 'The quay'),
    (8, 'Nepheris', 'At the beginning of winter Scipio storms Diogenes\'s camp by Nepheris (near modern Henchir Bou Beker) with a frontal attack and an ambush; Gulussa pursues. The town falls after 22 days and Africa gives up.', SRCP, 'Nepheris'),
    (9, 'The Cothon', 'In spring Hasdrubal fires the rectangular harbour by night. Laelius climbs into the round harbour unseen and the Romans swarm over its wall.', SRC, 'The Cothon'),
    (10, 'The forum and the temple of Apollo', 'Scipio seizes the forum and holds it overnight. At daylight 4,000 fresh troops plunder the temple of Apollo.', SRC, 'The forum'),
    (11, 'The three streets', 'The Romans fight up three streets of six-storey houses toward Byrsa, from roof to roof and in the streets below.', SRC, 'Three streets'),
    (12, 'Byrsa reached: the streets burned', 'Scipio reaches Byrsa, burns the three streets and clears them. The fighting has lasted six days and nights.', SRC, 'Six days'),
    (13, 'The seventh day', '50,000 come out of Byrsa under a promise of life. The deserters burn themselves in the temple of Eshmun; Hasdrubal surrenders. Carthage has fallen.', SRCP, 'Carthage falls'),
]
def events():
    out = []
    for ph, name, summary, src, label in EVENT_ROWS:
        ids = [p['pos_id'] for p in POS if p['phase_from'] == PH % ph]
        out.append(('PWE-CA%d' % ph, ph, name, summary, '; '.join(ids), src, label))
    return out
EVENTS = events()

# ================================================================ THE BATTLE, THE PLAYBACK
BATTLE_ROW = dict(battle_id=BID, campaign_id=CAMP, parent_battle_id=None, name='Siege of Carthage', start_earliest='-0146-03-01', start_latest='-0146-05-31', end_earliest='-0145-03-01', end_latest='-0145-05-31',
                  lat=36.85306, lon=10.32306, coord_precision='battle', coord_source='The names index point of Carthage (PN-CARTHAGO, Pleiades 314921).', wikidata_qid=None, cdb90_id=None, war_atlas_slug=None,
                  notes='Scipio Aemilianus\'s siege, from his arrival in spring 147 BCE to the fall of the city in spring 146 BCE (astronomical years -0146 and -0145). The seasons are Appian\'s (125: the summer ends; 126: the beginning of winter; 127: when spring returned) '
                        'and the modern books\' (Le Bohec p. 440: spring and summer 147; Goldsworthy p. 351: the beginning of autumn 147, the spring of 146). No day of the siege is in any source read. The consuls\' siege of 149 to 148 belongs to section 3a. Wikidata id not looked up.', extent_km=45)
PLAYBACK = dict(
    title='The Siege of Carthage, 147 to 146 BCE', subtitle='Scipio Aemilianus shuts the city in by land and sea, and takes it street by street', page='The Siege of Carthage (147-146 BCE) Playback', clock='Carthage', base='146 BCE',
    rom='Scipio\'s army', car='Carthage', follow='[2600, 1900]',
    note='Seasons as Appian and the modern books give them. No day of the siege is in any source read. Roman calendar, not converted.',
    opening='Carthage has been at war with Rome for two years and has held out against three consuls. The city stands on a peninsula, joined to Africa by an isthmus 25 stades wide; its harbours open on the sea, and an army in the country at Nepheris sends it food. '
            'In 147 BCE Rome sends Scipio Aemilianus. Press play: the siege is told in thirteen phases over a year, from his camp before the walls to the temple on Byrsa. '
            'Appian gives the order of events and the seasons, not days or hours; the plan of the city is a sketch, and every position is drawn and marked doubtful.',
    site='The plan of Carthage here is a WarMapper sketch, not a survey: no plan of the city in 146 BCE exists. The two harbours and the hill of Byrsa are known on the ground. Everything else is drawn from Appian\'s description: '
         'the walls, the three streets, the quay, Scipio\'s lines, the mole and the new channel. The quay is drawn beside the old harbour mouth, where Adrian Goldsworthy has the Romans attack it from the mole; a small cross marks the other reading, on the seafront further north (Henry Hurst, who dug the harbours).',
    numbers='The numbers are Appian\'s and are few: 4,000 into Megara, 30,000 soldiers fed in the city, fifty new triremes, 4,000 on the brick wall, 3,000 and 1,000 at Nepheris, 50,000 out of Byrsa and 900 deserters. '
            'His 70,000 dead at Nepheris are not trusted. No source gives the strength of Scipio\'s army during the siege.',
    map='The map is a WarMapper sketch on today\'s ground from elevation data. The coast is today\'s, changed in two places: the harbour front is carried about 55 m out, where the old shore lay, and the sandbar between the lake and the sea is narrowed to the half stade Appian gives. '
        'Scipio\'s lines, the mole, the new channel and the brick wall come onto the map in the phase in which Appian has them made. '
        'Zoomed out, the sheet sits on the reconstruction of the Mediterranean for these wars. The i button lists each line with its source.')
ABOUT = ('This is a WarMapper sketch, not a period map and not a survey: no plan of Carthage in 146 BCE exists. The ground and the coast are today\'s, from elevation data, changed in two places that the layers record. '
         'The two harbours and the hill of Byrsa are known on the ground; the walls, the streets, the quay and every work of the siege are drawn from Appian\'s description, and every line is rated low. '
         'Nothing is traced from a modern reconstruction. Nothing here has been checked by a historian.')
# labels: (text, other name, (lat, lon), level, kind, show, approximate, place_id)
LABELS = [
    ('Carthago', 'Carthage', (36.8560, 10.3290), 0, 'town', 'both', None, 'PN-CARTHAGO'),
    ('Byrsa', 'Byrsa hill (Saint-Louis)', (36.8539, 10.3235), 1, 'hill', 'recon', None, 'PN-BYRSA'),
    ('Cothon (the round harbour)', 'the lagoons at Salammbo', (36.8443, 10.3222), 1, 'water', 'recon', None, 'PN-COTHON'),
    ('Megara', 'La Marsa and Sidi Bou Said', (36.8820, 10.3050), 0, 'area', 'recon', 'yes', 'PN-MEGARA-CARTH'),
    ('The lake', 'Lake of Tunis', (36.8150, 10.2500), 0, 'water', 'recon', None, 'PN-LACUS-TUNETANUS'),
    ('The taenia', 'the sandbar of Le Kram and La Goulette', (36.8175, 10.3125), 1, 'place', 'recon', 'yes', 'PN-TAENIA'),
    ('Sebkha er-Riana (sea or lagoon: not known)', None, (36.9080, 10.2400), 0, 'water', 'recon', 'yes', None),
    ('The isthmus', None, (36.8650, 10.2480), 1, 'area', 'recon', None, None),
    ('Forum (place not known)', None, (36.8477, 10.3222), 1, 'place', 'recon', 'yes', None),
    ('Temple of Eshmun (place on the hill not known)', None, (36.8534, 10.3250), 1, 'place', 'recon', 'yes', None),
    ('The quay', None, (36.8383, 10.3293), 1, 'place', 'recon', 'yes', None),
    ('Tunes', 'Tunis', (36.79923, 10.17165), 0, 'town', 'both', None, 'PN-TUNES'),
    ('Nepheris', 'Henchir Bou Beker', NEPHERIS, 0, 'town', 'both', 'yes', 'PN-NEPHERIS'),
    ('Diogenes\'s camp (place not known)', None, (36.6193, 10.3880), 1, 'place', 'recon', 'yes', None),
]
SETTINGS_EXTRA = dict(hold=((36.840, 10.228), (36.892, 10.352)))   # the opening view: the isthmus, the lines and the city

# ================================================================ SOURCES (Sources and notes.xlsx): the three Session 13 proposed for the plan, loaded here because the sheet cites them
def S(sid, title, author, date, typ, citation, url, rights, notes, kind, status, site):
    return {'source_id': sid, 'title': title, 'author': author, 'date': date, 'type': typ, 'citation': citation, 'page verified?': 'no: the pages are as Session 13 recorded them through a summarising reader (PWG-38)', 'url': url, 'rights': rights, 'notes': notes,
            'used_for': 'the plan of Carthage, carthage-146 (Punic Wars, Session 14)', 'kind': kind, 'war': 'PUN', 'rights_status': status, 'may_host': 'no: cite', 'rights_checked': TODAY, 'site': site, 'local_copy': None, 'page_offset': None, 'part_of': None}
SOURCES = [
    S('S230', 'A metropolitan landscape: the Late Punic port of Carthage', 'H. Hurst and L. E. Stager', '1978', 'Modern scholarly secondary (excavation report)',
      'H. Hurst and L. E. Stager, "A metropolitan landscape: the Late Punic port of Carthage", World Archaeology 9.3 (1978), pp. 334-346', None, 'In copyright: cite, facts only.',
      'Proposed by Session 13 (2 Dec 2026), which read it through a summarising web reader; loaded by Session 14 with the plan of Carthage. Used for: the two lagoons as the harbours and their size (p. 334); the entrance at the south on the Bay of Kram (p. 334); the sea about 1 m lower (p. 334); '
      'a drowned strip averaging 60 m along the front (p. 335); the canal at La Goulette modern (p. 334). Not read in this session.', 'article', 'in copyright', None),
    S('S231', 'Offshore survey at Carthage, Tunisia, 1973', 'R. A. Yorke and J. H. Little', '1975', 'Modern scholarly secondary (survey report)',
      'R. A. Yorke and J. H. Little, "Offshore survey at Carthage, Tunisia, 1973", International Journal of Nautical Archaeology 4.1 (1975), pp. 85-101', None, 'In copyright: cite, facts only.',
      'Proposed by Session 13 (2 Dec 2026), which read it through a summarising web reader; loaded by Session 14. Used for: Falbe\'s quadrilateral, about 150 by 500 m in 0.2 to 4.3 m of water (p. 85); the mole\'s place not known (p. 86); '
      'the ancient coast 50 to 60 m beyond today\'s on the east front and the entrance on the Bay of Kram (p. 94); Gsell\'s reading of the quadrilateral as Appian\'s quay (p. 97). Not read in this session.', 'article', 'in copyright', None),
    S('S232', 'Understanding Carthage as a Roman port', 'H. Hurst', '2010', 'Modern scholarly secondary',
      'H. Hurst, "Understanding Carthage as a Roman port", Bollettino di Archeologia on line I (2010), volume speciale B / B7 / 6, pp. 49-68', None, 'Licence not stated on what was read: cite, facts only.',
      'Proposed by Session 13 (2 Dec 2026), which read it through a summarising web reader; loaded by Session 14. Used for: the taenia as the sandbar of Le Kram and La Goulette, and the lake\'s opening probably far from the city (pp. 52-53); the Punic entrance north of the later Roman one (p. 53); '
      'the quay on the seafront north of Falbe\'s quadrilateral, only whose north mole is possibly Punic (pp. 62-63); Appian\'s "west" a simplification (p. 64 n. 38). Not read in this session.', 'article', 'not stated', None),
    dict(S('S229', 'Livy, Periochae 49-51, trans. J. Lendering', 'Livy (ancient summaries of his lost books); J. Lendering (translator)', 'Ancient summaries; translation on Livius.org (site copyright 1995-2026)', 'Ancient author (translation)',
           'Livy, Periochae, book 51, trans. J. Lendering, Livius.org, "Livy, Periochae 51-55"', 'https://www.livius.org/sources/content/livy/livy-periochae-51-55/', 'In copyright (Livius.org, all rights reserved): cite, facts only.',
           'Proposed by Session 13 (2 Dec 2026) for books 49 to 51; loaded by Session 14 for book 51 only, read in the extract of the page Morgan supplied the same day (books 51 to 55). Used for: the old harbour blocked, a new one dug, a fleet built in secret and one sea battle lost (51.2); '
           'Hasdrubal\'s stronghold near Nepheris destroyed (51.3); Hasdrubal\'s surrender and his wife\'s death (51.5). Books 49 and 50 belong to section 3a and were not read here.', 'ancient author', 'in copyright', 'livius.org'),
         **{'page verified?': 'yes, for book 51: the text of the Livius.org page as Morgan supplied it, 2 Dec 2026', 'used_for': 'the Siege of Carthage (Punic Wars, Session 14)'}),
]
SOURCE_NOTES = {
    'S203': ' Session 14, 2 Dec 2026: sections 95-97 and 112-132 read in full for the siege, in Horace White\'s translation as the Perseus Digital Library encodes it (PerseusDL/canonical-greekLit, tlg0551.tlg009.perseus-eng2: the Macmillan edition of 1899, the same translation the Loeb of 1912 reprints with the Greek).',
    'S199': ' Session 14, 2 Dec 2026: pp. 346-354 read for the siege of 147 to 146 (printed page = PDF page - 4, checked at p. 348). He gives no season for Scipio\'s arrival beyond "early 147" (p. 347) and has the brick wall on the quay finished at the beginning of autumn 147 (p. 351).',
    'S201': ' Session 14, 2 Dec 2026: Le Bohec pp. 439-442 read for the siege. At these pages the printed page is the PDF page less 19, not less 21 (the offset recorded for Rankov\'s chapter): check the running head.',
    'S196': ' Session 14, 2 Dec 2026: the fragments of Book 38 on Hasdrubal\'s parley with Gulussa and on the fall were read in Paton. The chapter numbers cited (38.7-8, 38.19-22) are the Loeb\'s as Session 13 checked them in the Greek on Perseus; the file prints none. The same day they were read on the page in the copy of Loeb vol. VI that Morgan attached (first printed 1927; a 1968 reprint; printed page = PDF page - 10): chapters 7-8 stand under "The Third Punic War" on pp. 403-409 (8.11 the feasting, 8.12-13 the famine and the desertions) and 19-22 under "The Fall of Carthage" on pp. 433-439 (19.1 the mole, from Plutarch; 20 the surrender; 21 Scipio\'s words; 22 his tears, from Appian 132). No citation had to change.',
    'S216': ' Session 14, 2 Dec 2026: Zonaras 9.29-30 (Dio, fragments of Book 21: Loeb vol. II, pp. 391-397) read on the page for the Siege of Carthage, in the copy Morgan attached (first printed 1914; a 1970 reprint; printed page = PDF page - 12; the English is on the odd pages, with "Zonaras 9, 29." or "9, 30." at the head). Chapter 30 begins on p. 395, when the harbour mouth has been filled. A first reading that morning was through a web reader on LacusCurtius.',
}
USED = ('S185', 'S186', 'S196', 'S199', 'S201', 'S203', 'S216')

# ================================================================ NAMES INDEX (Sources and notes.xlsx, Gazetteer and Name forms): four of the rows Session 13 proposed
GAZ = [
    dict(place_id='PN-MEGARA-CARTH', kind='district', lat=36.8820, lon=10.3050, precision_m=3000, ident_status='area', modern_name='the north of the Carthage peninsula (La Marsa, Sidi Bou Said, Gammarth)', modern_country='Tunisia', modern_admin='Tunis',
         modern_note='A suburb of gardens next to the city wall (Appian, Libyca 117). No outline is known: the point only carries the name.', pleiades_id=None, wikidata_id=None, geonames_id=None, source_ids='S203', review_status=REV,
         notes='Proposed by Session 13; loaded by Session 14 for the siege. No Pleiades record was found by Session 13.', ident_source_ids='S203', hypothesis_ids='PWH-84', point_set_by='set by hand in the north of the peninsula: an area, not a site'),
    dict(place_id='PN-TAENIA', kind='cape', lat=36.8175, lon=10.3125, precision_m=1500, ident_status='probable', modern_name='the sandbar of Le Kram and La Goulette', modern_country='Tunisia', modern_admin='Tunis',
         modern_note='Appian\'s tongue of land between the lake and the sea, half a stade wide (Libyca 95, 121). Today\'s bar is far wider and is cut by a ship canal.', pleiades_id=None, wikidata_id=None, geonames_id=None, source_ids='S203; S232', review_status=REV,
         notes='Proposed by Session 13; loaded by Session 14. The identification is Hurst\'s (S232 p. 53, as Session 13 read him).', ident_source_ids='S232', hypothesis_ids=None, point_set_by='set by hand on the drawn bar (carthage-146, CAR-TAENIA)'),
    dict(place_id='PN-LACUS-TUNETANUS', kind='lake', lat=36.8150, lon=10.2500, precision_m=3000, ident_status='certain', modern_name='Lake of Tunis (El Bahira)', modern_country='Tunisia', modern_admin='Tunis',
         modern_note='Appian calls it only "the lake" (Libyca 95, 97, 121, 126). Its shore then is not known.', pleiades_id=None, wikidata_id=None, geonames_id=None, source_ids='S203; S232', review_status=REV,
         notes='Proposed by Session 13; loaded by Session 14. No ancient proper name is attested in what was read: the index id is a label of convenience, and the name shown is "the lake".', ident_source_ids='S232; S230', hypothesis_ids=None,
         point_set_by='set by hand in the middle of the lake'),
]
FORMS = [
    dict(place_id='PN-MEGARA-CARTH', name='Megara', language='Greek', kind='main', valid_from=None, valid_to=None, source_ids='S203', notes='Appian, Libyca 117 and 135 (Megara). Whether the name is Punic in origin was not looked up.'),
    dict(place_id='PN-TAENIA', name='the taenia', language='Greek', kind='main', valid_from=None, valid_to=None, source_ids='S203', notes='Appian\'s word (tainia, a ribbon), Libyca 95; White: "tongue of land".'),
    dict(place_id='PN-LACUS-TUNETANUS', name='the lake', language='Greek', kind='main', valid_from=None, valid_to=None, source_ids='S203', notes='Appian\'s "the lake" (limne), Libyca 95. No proper name in the sources read.'),
]

# ================================================================ HYPOTHESES
def rows_of(*keys, ph=None):
    """The position rows of these bodies (in these phases, if given), as the Hypotheses sheet lists them."""
    return '; '.join(p['pos_id'] for p in POS if p['unit_id'][6:] in keys and (ph is None or int(p['phase_from'][8:]) in ph))
HIST = 'Session 13 (Opus), 2 Dec 2026: laid out in claude/punic-wars-session13-events.md. Session 14 (Fable), 2 Dec 2026: loaded with the siege rows.'
HIST14 = 'Session 14 (Fable), 2 Dec 2026: written with the siege rows.'
def Hy(hid, qn, a, b, c, ev_for, ev_against, adopted, because, conf, rows, srcs, nxt, alt=None, status='Proposed', by='Claude (session default); Morgan to confirm', history=HIST):
    r = dict(hypothesis_id=hid, battle_id=BID, question=qn, reading_a=a, reading_b=b, reading_c=c, evidence_for=ev_for, evidence_against=ev_against, adopted_reading=adopted, adopted_because=because,
             confidence=conf, status=status, decided_by=by, decided_on=TODAY, reviewed_on=TODAY, rows=rows, source_ids=srcs, next_step=nxt, history=history)
    if alt: r.update(alt_playback=alt[0], alt_kind=alt[1], alt_readings=alt[2])
    return r
HYP_UPDATE = [
    dict(hypothesis_id='PWH-12',
         evidence_for='Le Bohec (Hoyos p. 439, read again in Session 14) gives some 25 km south of Carthage, which agrees with the Barrington point; the Companion\'s map 4 puts it south-east of Tunes. '
                      'Goldsworthy (S199 p. 344, read in Session 14) puts it just under 20 miles south-east of Tunis, which also agrees: the index point is about 28 km (17 miles) from Tunes on the sheet.',
         evidence_against='The prompt\'s note that Le Bohec calls the site unsettled is not in his text (checked 30 Nov 2026, evening). Goldsworthy (p. 344) calls the area that of the modern Djebel Zaghouan, '
                          'a mountain that stands some 45 km south of Tunis (Session 13\'s reading of the map): his distance fits the Barrington point and the mountain\'s name does not.',
         source_ids='S186; S199; S201; S203', rows='PN-NEPHERIS; ' + rows_of('SN', 'LAE', 'NA', 'GUL', 'DI', ph=(8,)),
         history='Session 3 (Opus), 30 Nov 2026: readings laid out for Morgan; the proposed reading is not adopted until he decides (SR-48). Session 13 (Opus), 2 Dec 2026: Goldsworthy\'s placing added. '
                 'Session 14 (Fable), 2 Dec 2026: Goldsworthy p. 344 and Le Bohec p. 439 read; the siege draws Nepheris at Henchir Bou Beker, rated low; still for Morgan to decide.'),
]
HYP = [
    Hy('PWH-79', 'The line of the triple wall across the isthmus', 'a) Not known. One straight line where today\'s isthmus is about 25 stades wide between the lake and the Sebkha.',
       'b) Much nearer the city: Goldsworthy\'s sketch map (S199 p. 342, looked at in Session 14 for checking only; nothing copied) draws the triple wall from the root of the taenia north-north-west, by its own scale bar roughly 2 km west of Byrsa, with the Roman lines just outside it.',
       'c) Lancel 1988 and 1995 argue a line from the remains (not read: PWG-31).',
       'Appian 95: the isthmus 25 stades wide; a triple wall toward the mainland. 119: Scipio\'s ditch, a stone\'s throw from the wall, was 25 stades from sea to sea. Reading a) puts the wall where today\'s isthmus has that width: 4.4 km on this drawing.',
       'No line on the ground was read. Today\'s lake and Sebkha shores are not those of 147 BCE. Goldsworthy\'s sketch does not follow today\'s shores (on today\'s ground the neck 2 km west of Byrsa is over 6 km wide), so it cannot be laid on this sheet without redrawing the lake; but it is a scholarly placing and it is some 3 km east of this one. '
       'If he is right, Megara and the Roman lines lie much nearer the city than drawn here.',
       'a) One straight line where the isthmus is 25 stades wide, rated low.', 'Morgan, 2 Dec 2026, shown Goldsworthy\'s placing after Session 14\'s audit: "keep as is". It was Session 13\'s proposal: Appian\'s one measure, on today\'s ground; nothing better can be drawn without Lancel.', 'low',
       'carthage-146: CAR-WALL-LAND, CAR-LINE-FRONT, CAR-LINE-REAR; ' + rows_of('GAR', 'MG', 'ARMY', 'HC', ph=(1, 3)), 'S203; S199', 'Read Lancel 1988 and 1995 (PWG-31).', status='Decided', by='Morgan', history=HIST + ' Decided by Morgan the same day, after the audit: keep reading a).'),
    Hy('PWH-84', 'Where Scipio broke into Megara', 'a) The landward wall of Megara in the north-west of the peninsula, with the second column on the Sebkha side.',
       'b) A landing of 4,000 men toward Djebel Khaoui, to the north (Le Bohec, S201 p. 440).', None,
       'Appian 117: two attacks at once by night; he advanced 20 stades with ladders and crowbars, and sent a force round to the opposite side; a private tower outside the wall. Nothing about ships. Zonaras 9.29 (S216, Loeb Dio II p. 393, read on the page): Piso opposite certain gates, others sent to a small gate far off, Scipio inside the wall about midnight with deserters as guides, opening the small gate from within. Both ancient accounts have an attack by land at night. The landing from ships at Megalia in Zonaras (p. 391) is Mancinus\'s, before Scipio came, as in Appian 113.', 'Neither Appian nor Zonaras gives a place. In Zonaras Mancinus still holds Megalia when Scipio attacks, and the Carthaginians then give up all but the Cothon and Byrsa; in Appian Mancinus is taken off (114) and Scipio withdraws from Megara (117).',
       'a) The landward wall in the north-west, rated low.', 'Session 13\'s proposal, from Appian\'s wording: an attack by land.', 'low', rows_of('MG', 'SC', 'RD', ph=(1, 2)) + '; RPW-CA1; RPW-CA2', 'S199; S201; S203; S216', None),
    Hy('PWH-85', 'The line of Scipio\'s mole', 'a) From the tongue of land north-east to the harbour mouth on the Bay of Kram.', 'b) Location unknown (Yorke and Little, S231 p. 86, as Session 13 read them).',
       'c) Goldsworthy\'s sketch map draws it from the taenia to the entrance of the civil harbour (S199 p. 342, looked at in Session 14 for checking only; nothing copied).',
       'Appian 121: from the tongue of land between the lake and the sea, straight for the harbour mouth.', 'No remains are identified.', 'a) From the drawn taenia to the drawn mouth, rated low.',
       'Appian\'s two ends, on the sketch. About 520 m on this drawing; the length is not in a source.', 'low', 'carthage-146: CAR-MOLE-01 to CAR-MOLE-10; ' + rows_of('MOLE'), 'S203; S231; S199', None),
    Hy('PWH-86', 'Where the Carthaginians cut the new channel', 'a) From the round harbour east to the open sea.', 'b) Due east (Le Bohec, S201 p. 440); connecting the military harbour with the sea (Goldsworthy, S199 p. 349): the same reading, no place on the ground.', None,
       'Appian 121: at another part of the harbour, toward the open sea, where the depth and the wind made a mole impossible.', 'No remains are identified.', 'a) An eastward cut from the round harbour, rated low.', 'Session 13\'s proposal; both modern books read agree with it.', 'low',
       'carthage-146: CAR-NEWCUT; ' + rows_of('CF', 'SB') + '; RPW-CA7; RPW-CA8', 'S199; S201; S203', None),
    Hy('PWH-87', 'Where was the quay (Appian\'s choma)?', 'a) By the old harbour mouth, where the mole came in: on or beside Falbe\'s quadrilateral, the platform off the Point of Salammbo (Gsell, as Yorke and Little report him, S231 p. 97; Le Bohec, S201 p. 441). Goldsworthy (S199 p. 351) has the quay attacked from the new mole and names no place.',
       'b) The seafront north of the quadrilateral (Hurst 2010, S232 pp. 62-63, who dug the harbours and finds only the quadrilateral\'s north mole possibly Punic).', None,
       'Appian 123: a wide quay built against the city wall for unloading merchant ships. 124: the swimmers could not reach the engines by land, and the water was too shallow for ships. Polybius 38.19.1 (from Plutarch, set by the Loeb at the fall of the city): the sea between the wall Scipio had reached and the defenders was not deep, and Polybius advised blocking it so that the enemy could not cross and attack the mole (Loeb VI pp. 433-435, read on the page: Scipio is at the wall and the Carthaginians defend from the citadel; the Greek has chomata, in the plural: Appian\'s word for the mole (121), for the quay (123-125) and for the mounds the Romans raised against its towers (125), so the word does not settle which work is meant).', 'Neither reading rests on a find dated to 147 BCE in what was read. Hurst, who dug the harbours, finds only the quadrilateral\'s north mole possibly Punic (S232 pp. 62-63, as Session 13 read him; not read on the page, PWG-38). Goldsworthy names no place: that his quay is the shore by the old mouth follows from his mole and is this playback\'s inference.',
       'a) By the old harbour mouth: the drawn sea front where the drawn mole comes in.', 'Morgan, 2 Dec 2026, after Session 14\'s audit: "adjust to Goldsworthy and note". Goldsworthy (S199 p. 351) has the Romans attack the quay from the newly built mole, the swimmers cross the harbour, and the last assault start from the captured quay against the rectangular harbour. Morgan\'s first choice the same morning (Session 13, question 3) was b), made before Goldsworthy was read; b) is now the dagger.', 'low',
       'carthage-146: CAR-QUAY, CAR-BRICKWALL; ' + rows_of('FLEET', 'SIDE', 'CF', 'QD', 'QF', 'SW', 'AS', ph=(6, 7, 8, 9)), 'S196; S199; S201; S203; S231; S232', 'Read Hurst 2010 and Yorke and Little 1975 on the page (PWG-38); an open plan of Falbe\'s quadrilateral would let its outline be drawn.', alt=(PB_ID, 'site', 'The seafront north of Falbe\'s quadrilateral (Hurst): 36.8476, 10.3309'), status='Decided', by='Morgan',
       history=HIST + ' Decided by Morgan for b) in Session 13; changed by Morgan to a) the same day, after Session 14\'s audit, and the quay, the brick wall and the rows on them moved.'),
    Hy('PWH-88', 'One sea battle in 147 or two?', 'a) One battle, three days after the fleet first showed itself, ending at the quay the same evening (Appian 122-123; Goldsworthy, S199 p. 350).',
       'b) The Carthaginians tried their luck at sea twice in summer 147 and lost both battles (Le Bohec, S201 p. 440).', 'c) One battle, lost (Livy, Periochae 51.2, S229). Zonaras (S216, Loeb Dio II pp. 393-395) has many fights over the filling of the harbour mouth and no sea battle.',
       'Appian tells a parade and then one battle.', 'Le Bohec may count the parade or the fight at the quay as a second.', 'a) One battle (Appian).', 'The one full account, and Goldsworthy follows it.', 'low', 'PWE-CA5; PWE-CA6', 'S199; S201; S203; S216; S229', None),
    Hy('PWH-89', 'Where Scipio\'s army lay in 147', 'a) First "not far from Carthage" (Appian 114), then inside the quadrangle of ditches on the isthmus (119).', 'b) No other placing was read.', None,
       'Appian 119-120: the lines were at once his camp and a fort.', 'Neither camp is located. Appian 124 speaks of panic in "the whole camp" during the fight for the quay, which may be a second camp by the harbour or the lines.',
       'a) The drawn quadrangle, rated low; the first camp about 2.6 km outside the drawn wall.', 'Appian. The first camp is set so that the 20 stades of the night march fit.', 'low', rows_of('ARMY') + '; carthage-146: CAR-LINE-FRONT, CAR-LINE-REAR, CAR-LINE-NORTH, CAR-LINE-SOUTH, CAR-LINE-TOWER', 'S203', None),
    Hy('PWH-90', 'Nepheris, winter 147/146: the dead', 'a) 70,000 killed, counting those who were not soldiers, 10,000 taken and about 4,000 escaped (Appian 126).', 'b) No other figure was read.', None,
       'Appian is the only source with numbers.', 'Appian\'s totals for this war are high throughout (Session 13).', 'a) Appian\'s figures in the texts, rated low.', 'Session 13\'s proposal.', 'low', 'PW-CA-DI; PWE-CA8', 'S203', None),
    Hy('PWH-92', 'How long the final assault lasted', 'a) Six days and nights of fighting in the streets, and the surrender on the seventh day (Appian 130).', 'b) The city then burned for seventeen days (Florus 1.31; Orosius 4.23: through a summary only, PWG-30).', None,
       'Appian\'s count is from the forum to the surrender of Byrsa.', 'How long the taking of the Cothon and the night in the forum took before the six days is not counted by Appian.',
       'a) Appian; the seventeen days only once read.', 'Session 13\'s proposal.', 'low', 'PWE-CA11; PWE-CA12; PWE-CA13', 'S203', 'Read Florus 1.31 and Orosius 4.22-23 (PWG-30).'),
    Hy('PWH-95', 'How Scipio went to Nepheris "by the lake"', 'a) By land along the shore of the lake.', 'b) Across the lake by boat, then overland.', None,
       'Appian 126 sets Scipio "by the lake" against Laelius "by land", which reads more naturally as water against land.', 'Appian 97 has Censorinus cross the lake for timber in 149, so boats on the lake are attested; but no boat is mentioned in 126.',
       'a) Drawn round the west shore of the lake.', 'The playback has to draw one way; neither is supported. The row says so.', 'low', 'RPW-CA4; RPW-CA5', 'S203', None, history=HIST14),
    Hy('PWH-96', 'Where the forum and the three streets were', 'a) The forum just north of the round harbour; the three streets up the south slope of Byrsa.', 'b) Not known.', None,
       'Appian 127: the forum was next to the Cothon. 128: three streets climbed from it to Byrsa. Goldsworthy (S199 p. 352): streets of the period on a grid have been dug in this area, the main ones about 7 m wide, sloping up to the citadel at about 1 in 7. Le Bohec (S201 p. 441): the agora and its temple have been dug by German archaeologists.',
       'Goldsworthy puts the agora beside the civil (rectangular) harbour; Le Bohec says it has been found. Neither gives a place that could be put on the map from what was read, and the dug quarter was not traced here.', 'a) Three illustrative lines, rated low.', 'Appian\'s two fixed ends, the harbour and Byrsa, are both known on the ground; the streets are drawn between them.', 'low',
       'carthage-146: CAR-STREETS; ' + rows_of('AS', 'FR', 'ST', ph=(10, 11, 12)), 'S199; S201; S203', 'Read Lancel 1995 on the Byrsa quarter (PWG-31).', history=HIST14),
    Hy('PWH-97', 'The seasons of 147: when the siege began and when the lines were dug', 'a) Scipio arrives and attacks Megara in spring 147; the lines follow; the mole and the sea battle fall in the summer, which ends with the quay taken.',
       'b) Appian gives no season before "the summer came to an end" (125).', None,
       'Le Bohec (S201 p. 440): Scipio\'s siege began in the spring of 147, and the sea fights were in summer 147. Goldsworthy: "early 147" (S199 p. 347); the brick wall finished at the beginning of autumn 147 and the assault renewed in the spring of 146 (p. 351). Appian 125-127: summer ends; the beginning of winter; spring. Polybius 38.8.3 (S196, Loeb VI p. 407): at Hasdrubal\'s parley with Gulussa the choice of new consuls was near and winter was coming; 38.7.9 (p. 405): Hasdrubal had not yet heard what had happened to his force in the field. That sets the parley late in 147.',
       'Appian dates nothing in 147 before the end of summer. The twenty days of the lines are his; when they fell, and when the mole was begun, is not said by anyone read. Session 13\'s note gave the spring and the summer to Goldsworthy pp. 348-349; on the page they are Le Bohec\'s.',
       'a) Spring for phases 1 and 2, the year alone for phases 3 and 4, summer for phases 5 to 7.', 'A scholarly history that cites Appian; phases 3 and 4 print only "147 BCE" because no source read gives their season.', 'low', 'PH-PW-CA1 to PH-PW-CA7', 'S196; S199; S201; S203', None, history=HIST14),
]

# ================================================================ GAPS
# gap id, gap, effect on the data, how to close it
GAPS = [
    ('PWG-30', 'Florus 1.31, Orosius 4.22-23 and Diodorus 32 were not read for the siege',
     'The seventeen days of burning (PWH-92) rest on a summary. The rest of what Session 13 listed under this gap is closed for the siege: Zonaras 9.29-30 (Loeb Dio II pp. 391-397), Polybius 38 (Loeb VI pp. 403-409 and 433-439) '
     'and Livy\'s Periochae 51 were read on the page on 2 Dec 2026 in the copies Morgan attached, and every cross-check taken from them was checked against the page.',
     'Read Florus and Orosius. For section 3a, Zonaras 9.26-28 and the Periochae 49-50 are still to read on the page (Session 13 read them through a web reader): widen this row then.'),
    ('PWG-31', 'Lancel 1988 (the city wall in the Third War) and Lancel 1995 (Carthage, pp. 415-429) were not read', 'The line of the wall, the camps and the assault route have no scholarly basis here: all drawn, all low.', 'Read both (in copyright: check only) and redraw the wall if he gives a line.'),
    ('PWG-32', 'The 50 to 60 m of lost shore and the 1 m of sea level are measured on the harbour front only', 'North of the Antonine Baths the coast of the sketch is today\'s.', 'Read Gifford, Rapp and Vitali 1992 (PWG-35).'),
    ('PWG-33', 'The Sebkha er-Riana in 147 BCE: open sea or lagoon?', 'Drawn as the low ground the elevation tiles give, which they join to the sea through a gap in today\'s bar. Appian\'s "from sea to sea" (119) fits either.', 'A geoarchaeological study of the Sebkha; the RE article "Karthago".'),
    ('PWG-34', 'Where the Lake of Tunis met the sea in 147 BCE', 'The taenia is drawn unbroken inside the sheet.', 'Hurst 2010 thinks the opening lay toward Rades; no direct evidence was read.'),
    ('PWG-35', 'Gifford, Rapp and Vitali 1992 and Goiran and others 2025 on the coast and the round harbour were not read', 'The coast changes rest on two older papers read through a summary.', 'Read them.'),
    ('PWG-36', 'Harvard\'s georeferenced copy of the 1897 French army map: licence not read; neither it nor Falbe\'s plan of 1833 is fitted', 'The playback has only the WarMapper sketch. Morgan approved both maps on 2 Dec 2026; the i button does not offer them yet.',
     'An Opus session (project rule 2: fitting a map to the ground): fit Falbe\'s plan from the Commons scan and Harvard\'s copy if its licence allows, and list both in the i button.'),
    ('PWG-37', 'The siege rests on one ancient narrative', 'Appian was read in full for the rows, with Goldsworthy pp. 346-354, Le Bohec pp. 439-442 and the fragments of Polybius 38. Both modern books follow Appian, so SR-20\'s second source is not independent for most rows; '
     'Polybius, who was there, survives only for the parley and the last day.', 'Zonaras 9.29-30 and the Periochae 51 are now cited from the page; they are short and add little that Appian lacks. Read Florus 1.31, Orosius 4.22-23 and Diodorus 32 (PWG-30); read Lancel (PWG-31).'),
    ('PWG-38', 'Sources S230, S231 and S232 were read by Session 13 through a summarising web reader, not on the page', 'Every fact the sketch takes from them (the harbours\' size, the entrance, the lost shore, the quay) is at second hand.', 'Read the three papers on the page and mark the Sources rows verified.'),
    ('PWG-39', 'Phases 9 to 13 compress the final assault', 'Appian\'s six days and nights are two phases (11 and 12); the night in the forum and the second morning are one (10). The playback cannot show day by day what no source tells day by day.', 'None, unless a source with days is found.'),
]
