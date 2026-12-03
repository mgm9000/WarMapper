"""P-6 (3 Dec 2026, Fable): Lake Trasimene, June 217 BCE. The order of battle, the phases and the positions by phase.
Loaded by pipeline/punic_p6_trasimene_2026_12_03.py. The builders (U, P, events) are those of the four land battles of Chapter 2
(pipeline/punic_ch2_common_2026_12_01.py).

Morgan's three answers of 3 Dec 2026, on which everything here rests:
  the chain   2c is cut in two round this battle: 2c-1 (to Trasimene), this battle, 2c-2 (Fabius to Cannae's depot); the course has 20 slots (18 before: one more for the cut, one for the battle).
  the defile  the north-east shore between Passignano and Torricella (PWH-05 a), where Lazenby and Goldsworthy both put it.
  the date    "June 217 BCE": the month is printed, not a day.

How the ground was read. The shore is today's, as the sheet trasimene-217 draws it from the elevation tiles (the lake's flat). TRACK is a line
250 m inland of that shore from the west end of the Tuoro plain to Torricella, and from there up the little valley to the saddle north of
Montecolognola (the lowest way over the ridge on the tiles, about 110 m above the lake). It is the way a column would have to go, not a road
anyone has found. A body is placed by its distance along TRACK in kilometres (s) and its distance to the left of it, away from the lake (off).
Marks along TRACK: the Roman camp s 2.3; the Montigeto headland s 8.5; the Passignano headland s 10.5; Torricella s 16.3; the saddle s 17.6.
"""
import math
from punic_ch2_common_2026_12_01 import *      # U, P, events, BATTLES, POS, UNITS, TRACKS, WORD, DRAWN, ROM, CAR, CAMP, REV

TODAY = '2026-12-03'
WALB, OCON, HOYOS, KV = 'S225', 'S200', 'S201', 'S239'
SRC = 'S196; S227; S226; S199'             # Polybius (Paton; the Greek on Perseus), Livy (Loeb, Perseus), Lazenby 1978, Goldsworthy 2000
SRCW = SRC + '; S225'                      # with Walbank's commentary
T = 'TRASIMENE'

# ---------------------------------------------------------------- the ground
TRACK = [(43.18666, 12.03), (43.18547, 12.03313), (43.18812, 12.03867), (43.18911, 12.04453), (43.19215, 12.05259), (43.19237, 12.06851), (43.19109, 12.07173), (43.1891, 12.07447), (43.18983, 12.07519),
         (43.19249, 12.07517), (43.19534, 12.07674), (43.19653, 12.0792), (43.19654, 12.08409), (43.1939, 12.08815), (43.19482, 12.08934), (43.19562, 12.09277), (43.19492, 12.09616), (43.19506, 12.09978),
         (43.19341, 12.10783), (43.19191, 12.1101), (43.19175, 12.11307), (43.19074, 12.11575), (43.18944, 12.11734), (43.19152, 12.12045), (43.19185, 12.12774), (43.19085, 12.13111), (43.18771, 12.13345),
         (43.18516, 12.13829), (43.1859, 12.1405), (43.18588, 12.1453), (43.18423, 12.15084), (43.1844, 12.15503), (43.18389, 12.15799), (43.18282, 12.16067), (43.1804, 12.16331), (43.18112, 12.166),
         (43.18137, 12.17079), (43.18106, 12.17625), (43.17968, 12.17935), (43.17821, 12.18165), (43.17178, 12.18717), (43.16406, 12.19034),
         # from Torricella up the valley to the saddle north of Montecolognola
         (43.1612, 12.1905), (43.1590, 12.1925), (43.1570, 12.1960), (43.1553, 12.1995), (43.1546, 12.2022)]
_KX, _KY = 111.32 * math.cos(math.radians(43.17)), 110.9
_XY = [((lo - 12.0) * _KX, (la - 43.0) * _KY) for la, lo in TRACK]
_CUM = [0.0]
for (_a, _b) in zip(_XY, _XY[1:]): _CUM.append(_CUM[-1] + math.hypot(_b[0] - _a[0], _b[1] - _a[1]))
LENGTH = _CUM[-1]


def S(s, off=0.0):
    """(lat, lon) of the point s km along TRACK and off km to its left (away from the lake; a negative off is toward the water)."""
    s = max(0.0, min(LENGTH, s)); i = max(k for k in range(len(_CUM) - 1) if _CUM[k] <= s)
    a, b = _XY[i], _XY[i + 1]; d = _CUM[i + 1] - _CUM[i]; t = (s - _CUM[i]) / d
    # the direction is taken over a longer stretch than one piece, so a kink in the shore does not throw the offset about
    p0 = _at(max(0.0, s - 0.6)); p1 = _at(min(LENGTH, s + 0.6)); ux, uy = p1[0] - p0[0], p1[1] - p0[1]; n = math.hypot(ux, uy) or 1.0
    x = a[0] + (b[0] - a[0]) * t - uy / n * off; y = a[1] + (b[1] - a[1]) * t + ux / n * off
    return (round(43.0 + y / _KY, 5), round(12.0 + x / _KX, 5))


def _at(s):
    i = max(k for k in range(len(_CUM) - 1) if _CUM[k] <= s) if s < LENGTH else len(_CUM) - 2
    a, b = _XY[i], _XY[i + 1]; t = (s - _CUM[i]) / (_CUM[i + 1] - _CUM[i]); return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)


def SEG(s0, s1, off=0.0, step=0.45):
    """A line along TRACK from s0 to s1, off km to its left: (start, end) and the bends between them."""
    n = max(1, int(round(abs(s1 - s0) / step))); pts = [S(s0 + (s1 - s0) * k / n, off) for k in range(n + 1)]
    return (pts[0], pts[-1]), pts[1:-1]


def PS(key, ph, activity, place, s0, s1, off=0.0, extra='', **kw):
    """A Positions row for a body drawn along TRACK."""
    g, via = SEG(s0, s1, off); return P(T, key, ph, activity, place, g, extra, via=via or None, **kw)


BATTLES[T] = dict(pb='trasimene', code='TS', ph='PH-PW-TS%d', first='-0216-06-01', last='-0216-06-30', precision='month', season=None, recon='trasimene-217', at=(43.168, 12.187), index='PN-B-TRASIMENE', F=None)
TIME_BASIS = ('The sources give first light for the march into the defile (Polybius 3.83.7; Livy 22.4.4), about three hours for the fighting (Livy 22.6.1) and the mist lifting as the sun grew hot (Livy 22.6.9), '
              'and no other hour. The row is placed by phase, in the order Polybius and Livy tell it (SR-45).')
DRAWN[T] = ('Drawn for the playback on the north-east shore of the lake between Passignano and Torricella, the reading Morgan adopted on 3 Dec 2026 (PWH-05): Lazenby (S226 pp. 62-64, Map 6) and Goldsworthy '
            '(S199 map p. 186) both put the ambush there, after Kromayer (Walbank, S225 pp. 415-418 and map p. 416). The shore is today\'s, as the sheet draws it, not that of 217 BCE. No ancient writer gives a '
            'place on the ground for any body: the order is Polybius\'s and Livy\'s, the place and the lengths are drawn.')
X_CROSS = 'S225 pp. 415-420 (Walbank, after Kromayer); S239 Blatt 4 and cols. 18-20; S227 22.4-7 (S202 pp. 98-101)'
CAMP_R = ('The Roman camp of the night before is set at the east foot of Monte Gualandro, short of the Sanguineto stream, where Kromayer put it (Walbank, S225 p. 419; Lazenby, S226 p. 64); Goldsworthy\'s map '
          '(S199 p. 186) marks a possible site in the same plain. Polybius (3.83.7) and Livy (22.4.4) say only that Flaminius camped by the lake, late. No trace of it is known.')
CAMP_H = ('Hannibal\'s camp is set on the rise at the head of the little valley behind Torricella, by Montecolognola, where the way climbs about 110 m from the lake: the hill in front of the line of march that '
          'Polybius (3.83.2) has him occupy with the Iberians and Libyans, as Kromayer (Walbank, S225 p. 418), Lazenby (S226 p. 63: toward Magione) and Goldsworthy\'s map (S199 p. 186) place it. No trace of it is known.')
HILLS = ('Set on today\'s high ground beside the shore track, behind its crest as seen from the track: the hills are read from the elevation tiles. Kromayer keeps the ambush about a kilometre from the track '
         '(Schlachten-Atlas, S239 col. 19). Which hills, and how far back, no source says.')

# ---------------------------------------------------------------- the Roman army (C. Flaminius)
U(T, 'ROM', 'The Roman army under the consul C. Flaminius', 'Roman army', ROM, 'Infantry', 'Army',
  'Not drawn itself: its bodies are. A consular army of two legions with allies, on the march from Arretium after Hannibal. Its cavalry is not mentioned in the battle by Polybius or Livy and is not drawn. '
  'A crowd of camp followers with chains and fetters came with it (Polybius 3.82.8).', 'C. Flaminius, consul (killed)',
  'About 25,000, from Fabius Pictor\'s figures as Livy gives them, 15,000 killed and 10,000 scattered (22.7.2-4), which Lazenby (p. 61) and Walbank (p. 420) follow. Polybius has about 15,000 killed (3.84.7) and more '
  'than 15,000 prisoners (3.85.1). Livy\'s four legions (21.63.15) Lazenby takes for a doubling of two traditions.', SRCW,
  'Polybius 3.84.7, 3.85.1; Livy 22.7.2-4.', 'S196 3.82.7-8, 3.84.7, 3.85.1; S227 22.7.2-4; S226 p. 61; S225 pp. 419-420; S199 pp. 181, 189', X_CROSS, draw=False)
W_VAN = ('Polybius 3.83.7: at daybreak Flaminius led his van along the lake into the valley. 3.84.1: Hannibal gave the signal when the van was already in contact with him. 3.84.11-13: about 6,000 of those in the valley beat '
         'the men in front of them, pressed on seeing nothing, came out on the high ground, saw the disaster when the mist fell, and withdrew in a body to an Etruscan village. 3.84.14: they surrendered to Maharbal. '
         'Livy 22.6.8-12: about 6,000 of the head of the column broke out of the defile, halted on a hillock, marched off when the mist cleared, and surrendered the next day.')
PG_VAN = 'S196 3.83.7, 3.84.1, 3.84.11-14; S227 22.6.8-12; S226 p. 64; S199 pp. 187-189'
U(T, 'RVAN', 'The head of the Roman column', 'Roman van', ROM, 'Infantry', 'Brigade',
  'The part of the column that met Hannibal\'s foot, broke through and got out. Whom it broke through is not said: Kromayer and Walbank (p. 420) think the light troops, Goldsworthy (p. 189) perhaps the light infantry, '
  'Lazenby (p. 64) either the skirmishers or the Celts. It is drawn breaking out past the light troops. What troops formed it is not in a source; Goldsworthy (p. 187) gives the usual order of a Roman march.', None,
  'About 6,000 (Polybius 3.84.11; Livy 22.6.8).', SRCW, W_VAN, PG_VAN, X_CROSS, parent='ROM')
W_MAIN = ('Polybius 3.84.1: the signal came when most of the column was inside the valley. 3.84.2-5: attacked from the front, the rear and the flanks at once, the officers could not even grasp what was happening; most '
          'were cut down in the order of march. 3.84.6: Flaminius was killed by some Celts. 3.84.7: nearly 15,000 Romans fell in the valley, neither giving way nor able to do anything. Livy 22.4.7-22.6.5: the fight '
          'lasted about three hours, hardest round the consul, whom the Insubrian horseman Ducarius killed; then most of the army ran.')
PG_MAIN = 'S196 3.84.1-7; S227 22.4.4-7, 22.5.1-8, 22.6.1-5; S226 p. 64; S199 pp. 187-188'
U(T, 'RMAIN', 'The main body of the Roman column, with the consul', 'Roman main body', ROM, 'Infantry', 'Division',
  'The part of the column on the little plain at Torricella and the shore north of it when the signal was given. That the consul rode with it is Lazenby\'s reading (p. 64: probably killed in the valley); Polybius and Livy '
  'do not say where in the column he was. Drawn as one body: the sources do not divide the column further (PWH-110).', 'C. Flaminius, consul',
  'Not given. Nearly 15,000 fell in the valley by Polybius (3.84.7), which Walbank (p. 419) takes for the whole of the Roman dead.', SRCW, W_MAIN, PG_MAIN, X_CROSS, parent='ROM', hide='yes')
W_REAR = ('Polybius 3.84.8-10: those caught on the march in the narrows between the lake and the hillside died more wretchedly: pushed into the lake, some tried to swim in their armour and drowned; most waded out as far '
          'as they could and stood with only their heads above water, and when the cavalry rode in they were killed or killed themselves. Livy 22.6.5-7: many waded into the shallows up to their shoulders; those who '
          'tried to swim sank or struggled back and were cut down by the horsemen who rode into the water.')
PG_REAR = 'S196 3.84.8-10; S227 22.6.5-7; S226 p. 65; S199 p. 189; S225 pp. 417, 420'
U(T, 'RREAR', 'The rear of the Roman column', 'Roman rear', ROM, 'Infantry', 'Division',
  'The part of the column still in the narrows east of Passignano when the signal was given (Walbank p. 420: those between Passignano and Torricella). Lazenby (p. 64) has the tail of the column still near Passignano.', None,
  'Not given.', SRCW, W_REAR, PG_REAR, X_CROSS, parent='ROM', hide='yes')

# ---------------------------------------------------------------- Hannibal's army
U(T, 'CAR', 'Hannibal\'s army', 'Hannibal\'s army', CAR, 'Infantry', 'Army',
  'Not drawn itself: its bodies are. One elephant was left after the winter (Polybius 3.79.12) and none is in the battle.', 'Hannibal',
  'Not given by Polybius or Livy for this battle. Kromayer and Veith reckon about 40,000 foot and 10,000 horse (Schlachten-Atlas, Röm. Abt. col. 19); Goldsworthy (p. 185) says only that Flaminius was much outnumbered. '
  'Lost: about 1,500, most of them Celts, and thirty men of rank (Polybius 3.85.5); 2,500 in Livy, and many more of wounds (22.7.3).', SRCW + '; S239',
  'Polybius 3.83.2-4, 3.85.5; Livy 22.4.3, 22.7.3.', 'S196 3.83.2-4, 3.85.5; S227 22.4.3, 22.7.3; S239 col. 19; S199 pp. 185, 189', X_CROSS, draw=False)
W_LIB = ('Polybius 3.83.2: having passed through the valley beside the lake, Hannibal himself seized the hill in front of the line of march and camped on it with the Iberians and the Libyans. 3.84.1: he gave the signal '
         'when the Roman van was in contact with him. 3.84.14: after the battle Maharbal was sent with the Iberians and the spearmen after the six thousand. Livy 22.4.3: a camp in the open, for himself with the Africans and Spaniards only.')
PG_LIB = 'S196 3.83.2, 3.84.1, 3.84.14; S227 22.4.3-4; S226 pp. 63-64; S199 p. 187'
U(T, 'LIB', 'The Libyans and Iberians, with Hannibal', 'Libyans, Iberians', CAR, 'Infantry', 'Division',
  'The heavy foot, camped in the open across the head of the column, where the Romans could see them. Goldsworthy\'s map (p. 186) sets them on the hills beside the track east of Torricella, with the light troops across '
  'the way out to the south; the playback follows Polybius, Lazenby (p. 63) and Walbank (p. 418) and sets them across the way itself (PWH-109).', 'Hannibal',
  'Not given for this battle. Polybius gave 12,000 Libyan and 8,000 Iberian foot when Hannibal came down into Italy (3.56.4).', SRCW, W_LIB, PG_LIB, X_CROSS, parent='CAR')
W_LT = ('Polybius 3.83.3: the Balearic slingers and the spearmen he led round from the head of the march and hid, spread over a long front, under the hills to the right of the valley. 3.84.14: the spearmen went with '
        'Maharbal after the six thousand. Livy 22.4.3: the Baliares and the rest of the light-armed he led round behind the hills.')
PG_LT = 'S196 3.83.3, 3.84.14; S227 22.4.3; S226 p. 63; S225 pp. 418-419'
U(T, 'LT', 'The Balearic slingers and the spearmen', 'Slingers, spearmen', CAR, 'Infantry', 'Brigade',
  'The light troops, on the hills to the right of the valley as Hannibal marched: that is, between Montecolognola and the lake (Kromayer; Walbank p. 417, who shows that right and left are those of Hannibal\'s march).', None,
  'Not given for this battle. Walbank (p. 418) counts about 8,000, the number Polybius gives for them at the Trebia (3.72.7).', SRCW, W_LT, PG_LT, X_CROSS, parent='CAR')
W_CEL = ('Polybius 3.83.4: the cavalry and the Celts he led round the hills on the left in the same way and placed them in an unbroken line, so that the last of them were at the very entrance, between the lake and the '
         'hillside. 3.84.2-3: at the signal they came down from the higher ground at many points at once. 3.84.6: some Celts killed Flaminius. 3.85.5: most of Hannibal\'s dead were Celts. Livy 22.4.6: the columns ran down '
         'from several hills, each where it was nearest.')
PG_CEL = 'S196 3.83.4, 3.84.2-3, 3.84.6, 3.85.5; S227 22.4.5-6, 22.6.3-4; S226 pp. 63-64; S199 pp. 187-188'
CEL_NOTE = ('Polybius does not divide the Celts. They are drawn as two bodies because their line, as the modern books draw it, ran about five kilometres along the hills, and one symbol could not show the whole shore '
            'being attacked at once. Where one body ends and the other begins is drawn, not sourced.')
U(T, 'CELE', 'The Celts on the hills toward Torricella', 'Celts (east)', CAR, 'Infantry', 'Division', CEL_NOTE, None,
  'Not given. Kromayer reckons about 20,000 Celtic foot in all (as Walbank reports, p. 419).', SRCW, W_CEL, PG_CEL, X_CROSS, parent='CAR')
U(T, 'CELW', 'The Celts on the hills toward Passignano', 'Celts (west)', CAR, 'Infantry', 'Division', CEL_NOTE, None,
  'Not given. Kromayer reckons about 20,000 Celtic foot in all (as Walbank reports, p. 419).', SRCW, W_CEL, PG_CEL, X_CROSS, parent='CAR')
W_CAV = ('Polybius 3.83.4: the cavalry and the Celts in an unbroken line along the hills on the left, the last of them at the very entrance between the lake and the hillside. 3.84.10: the cavalry rode into the lake '
         'after the men standing in it. Livy 22.4.3: the horse he placed at the very mouth of the defile, hidden by hillocks, so that once the Romans were in, everything was shut by the lake and the mountains. '
         '22.6.7: the horsemen rode into the water.')
PG_CAV = 'S196 3.83.4, 3.84.10; S227 22.4.3, 22.6.7; S226 pp. 63-65; S199 p. 187; S225 p. 419'
U(T, 'CAV', 'The cavalry', 'Cavalry', CAR, 'Cavalry', 'Brigade',
  'At the entrance, to close the road behind the column: between the Montigeto headland and Passignano (Kromayer; Walbank p. 419; Lazenby p. 63; Goldsworthy\'s map p. 186). Kromayer allows that it may instead have stood '
  'between Passignano and Torricella (S239 col. 19). No commander is named for it in the battle; Livy gives Maharbal all the cavalry for the pursuit of the six thousand (22.6.11), Polybius the Iberians and spearmen (3.84.14).', None,
  'Not given for this battle. About 10,000 by Kromayer and Veith (S239 col. 19); Polybius gave over 10,000 at the Trebia (3.72.9).', SRCW + '; S239', W_CAV, PG_CAV, X_CROSS, parent='CAR')

# ---------------------------------------------------------------- positions by phase
PL_RCAMP = 'By the lake at the west end of the Tuoro plain (the Roman camp, possible site)'
PL_HCAMP = 'On the rise behind Torricella, by Montecolognola (Hannibal\'s camp, possible site)'
PL_SHORE = 'On the shore track between Passignano and Torricella'
PL_PLAIN = 'On the little plain at Torricella'
PL_NARROWS = 'In the narrows east of Passignano, between the hills and the lake'
SIDE = ' The bodies are set side by side by the camp so each can be seen.'
LIB_UP = ((43.1583, 12.2005), (43.1528, 12.1975))      # across the way at the head of the valley, just below the saddle
LIB_DOWN = ((43.1580, 12.1992), (43.1534, 12.1962))    # a little down the valley, on the head of the column
LT_HID = ((43.1528, 12.1935), (43.1507, 12.1845))      # the ridge south of the plain, between Montecolognola and the lake
LT_DOWN = ((43.1562, 12.1915), (43.1550, 12.1868))     # down onto the south edge of the plain
VAN_OUT = ((43.1493, 12.1905), (43.1478, 12.1868))     # through the light troops, onto the ridge
VAN_TOP = (43.1432, 12.1832)                           # the high ground south of Montecolognola (spot height about 420 m on the tiles)

# phase 1: the evening before
CAMP_ROW = {}; MARCH_ROW = {}
for k, s in (('RREAR', 1.9), ('RMAIN', 2.3), ('RVAN', 2.7)):
    CAMP_ROW[k] = P(T, k, (1, 2), 'Camping by the lake late in the day, after a day\'s march behind Hannibal', PL_RCAMP, S(s, 0.3), CAMP_R + SIDE, prec=3000,
      callout='Flaminius reaches the lake at sunset and camps. He sends out no scouts.' if k == 'RMAIN' else None)
P(T, 'LIB', (1, 3), 'Camped in the open on the hill across the line of march, in sight', PL_HCAMP, LIB_UP, CAMP_H, prec=2000,
  callout='Hannibal camps in plain sight at the far end of the shore, with his Libyans and Iberians.')
HALT_ROW = {}; HID_ROW = {}
for k, la, lo in (('LT', 43.1572, 12.1918), ('CELE', 43.1602, 12.1918), ('CELW', 43.1632, 12.1908), ('CAV', 43.1662, 12.1898)):
    HALT_ROW[k] = P(T, k, 1, 'Halted below the camp at the end of the day\'s march along the shore', PL_PLAIN, (la, lo),
      'Drawn on the plain below the camp: Polybius (3.83.2-4) has the army pass along the lake before the bodies are led round to their places; where each halted is not said.' + SIDE, prec=2000)
# phase 2: the night
P(T, 'LT', (2, 3), 'Led round in the night and hidden under the hills on the right of the valley, on a long front', 'On the ridge between Montecolognola and the lake', LT_HID, HILLS, prec=2000)
PS('CELE', (2, 3), 'Led round behind the hills on the left in the night and hidden above the shore, in one line with the rest', 'On the hills above the shore, toward Torricella', 13.9, 15.9, 0.8, HILLS, prec=2000,
   callout='In the night the Celts and the cavalry are led round behind the hills, in one unbroken line as far as the entrance.')
HID_ROW['CELW'] = PS('CELW', (2, 3), 'Led round behind the hills on the left in the night and hidden above the shore, in one line with the rest', 'On the hills above the shore, toward Passignano', 11.1, 13.6, 0.8, HILLS, prec=2000)
HID_ROW['CAV'] = PS('CAV', (2, 3), 'Hidden behind the hillocks at the entrance, to close the road once the column has passed', 'Behind the hills between the Montigeto headland and Passignano', 8.4, 10.3, 0.85,
   HILLS + ' Livy (22.4.3) speaks of hillocks that hid the horse by the mouth of the defile.', prec=2000)
# phase 3: first light, in mist: the column marches into the defile
MARCH_ROW['RVAN'] = PS('RVAN', 3, 'Leading the column along the shore in thick mist, toward the camp seen the evening before', PL_SHORE, 14.0, 15.2, 0.0,
   'Drawn along the shore track. Lazenby (p. 64) has the army strung out in one long line; Goldsworthy (p. 187) thinks it may have marched in three columns (PWH-110).',
   callout='At first light, in thick mist off the lake, the column marches into the narrows.')
MARCH_ROW['RMAIN'] = PS('RMAIN', 3, 'On the march along the shore, the hills above hidden in mist', PL_NARROWS, 11.0, 13.8, 0.0, 'Drawn along the shore track (PWH-110).')
MARCH_ROW['RREAR'] = PS('RREAR', 3, 'On the march along the shore toward the narrows', 'On the shore track west of Passignano', 8.0, 10.8, 0.0, 'Drawn along the shore track, passing below the hidden cavalry (PWH-110).')
# phase 4: the signal
PS('RVAN', 4, 'Climbing toward Hannibal\'s foot and meeting it', 'In the little valley behind Torricella', 16.2, 17.05, 0.0,
   'Drawn in the valley below the saddle: Polybius (3.84.1) has the van in contact with Hannibal when the signal is given.')
PS('RMAIN', (4, 4), 'Caught in the order of march as the attack comes out of the mist from in front, behind and the side', PL_PLAIN + ' and the shore north of it', 13.4, 16.1, 0.0,
   'Drawn along the shore track: Polybius (3.84.1) says most of the column was in the valley when the signal was given; Walbank (p. 419) notes that the little valley itself could not hold so many.',
   callout='When the head of the column touches his line, Hannibal gives the signal. The attack comes down out of the mist everywhere at once.')
PS('RREAR', (4, 5), 'Caught in the narrows; the road behind is shut by the cavalry', PL_NARROWS, 10.6, 13.3, -0.05, 'Drawn along the shore track, the tail just past Passignano as Lazenby has it (p. 64).')
P(T, 'LIB', (4, 4), 'Holding the head of the column and coming down on it', 'In the little valley behind Torricella', LIB_DOWN, 'Drawn down the valley from the camp, across the way.')
P(T, 'LT', 4, 'Down from the ridge on the right of the column\'s head', PL_PLAIN, LT_DOWN, 'Drawn at the south edge of the plain, below the ridge where they lay.')
PS('CELE', (4, 5), 'Charging downhill onto the flank of the column', PL_PLAIN + ' and the shore north of it', 14.0, 16.0, 0.22, 'Drawn close along the track on the side of the hills.')
PS('CELW', (4, 7), 'Charging downhill onto the flank of the column in the narrows, and holding the shore when the fighting is over', PL_NARROWS, 11.6, 13.4, 0.2, 'Drawn close along the track on the side of the hills.')
P(T, 'CAV', (4, 5), 'Down to the shore behind the column, shutting the way back', 'Across the shore track at Passignano', (S(10.15, 0.42), S(10.2, -0.2)),
  'Drawn across the track at the Passignano headland, behind the tail of the column: Livy (22.4.3) has the horse close the entrance once the Romans are in.',
  callout='The cavalry closes the road behind the column.')
# phase 5: the valley: about three hours; Flaminius killed; the head of the column breaks out
P(T, 'RVAN', 5, 'Beating the men in front and pressing on in the mist, onto the high ground', 'On the ridge south of the plain', VAN_OUT,
  'Drawn through the place of the light troops, as Kromayer and Walbank (p. 420) read it; Polybius (3.84.11) says only that they beat those in front of them.',
  callout='About six thousand at the head of the column break through and climb out, seeing nothing of what is behind them.')
PS('RMAIN', 5, 'Fighting for about three hours where they stand, in knots, not in line; the consul killed', PL_PLAIN, 14.6, 16.35, 0.0,
   'Drawn pressed forward onto the plain: Kromayer supposes the column kept crowding toward its head (S239 col. 19).',
   callout='Flaminius is killed: by some Celts in Polybius, by the Insubrian horseman Ducarius in Livy.')
P(T, 'LIB', (5, 7), 'Pressing the head of the column back onto the plain', PL_PLAIN, ((43.1606, 12.1942), (43.1565, 12.1922)), 'Drawn at the mouth of the little valley.')
P(T, 'LT', (5, 7), 'Passed by the six thousand; turning on the men on the plain', PL_PLAIN, ((43.1572, 12.1905), (43.1560, 12.1862)),
  'Drawn at the south edge of the plain. After the battle the spearmen went with Maharbal and the Iberians after the six thousand (Polybius 3.84.14); where to is not known, and that march is not drawn.')
# phase 6: the narrows: driven into the lake
PS('RMAIN', 6, 'Broken after the consul\'s death; cut down or running for the lake and the hills', PL_PLAIN, 15.0, 16.2, -0.12, 'Drawn at the water\'s edge of the plain. Livy (22.6.5) has most of the army run after the consul fell.')
PS('RREAR', 6, 'Pushed into the lake: wading out to their necks, some trying to swim in their armour', 'In the shallows east of Passignano', 10.9, 13.2, -0.33,
   'Drawn in the water just off today\'s shore: how far out a man could wade on the shore of 217 BCE is not known.',
   callout='The men in the narrows are driven into the lake. They wade out until only their heads show.')
PS('CELE', (6, 7), 'Cutting down the men on the plain', PL_PLAIN, 14.6, 16.1, 0.12, 'Drawn along the track at the plain.')
PS('CAV', (6, 7), 'Riding into the water after the men standing in it', 'On the shore east of Passignano', 10.7, 12.2, -0.2, 'Drawn at the water\'s edge: Polybius (3.84.10) and Livy (22.6.7) have the horsemen ride into the lake.',
   callout='The cavalry rides into the water after them.')
# phase 7: the mist lifts
P(T, 'RVAN', 7, 'Halted on the high ground; as the mist lifts they see the army destroyed, and march off', 'On the high ground south of Montecolognola', VAN_TOP,
  'Drawn on the highest ground south of the valley, as Walbank\'s map (p. 416) shows their way out; Walbank (p. 420) says the hills behind Montecolognola. The Etruscan village they made for (Polybius 3.84.13) is not '
  'identified, and their march to it and their surrender to Maharbal the next day are not drawn.', prec=3000,
  callout='As the sun burns off the mist the six thousand see the army destroyed. They march off, and surrender the next day.')

# the march from the camp along the shore (phase 2 to phase 3): drawn along TRACK, so that no body is shown crossing the lake
for _n, (_k, _s0, _s1) in enumerate((('RVAN', 2.7, 14.6), ('RMAIN', 2.3, 12.4), ('RREAR', 1.9, 9.4)), 1):
    RT(T, _k, _n, CAMP_ROW[_k], MARCH_ROW[_k], [S(_s0 + 0.5 * i) for i in range(1, int((_s1 - _s0) / 0.5))], 'S196; S227; S226',
       'Polybius 3.83.7: at daybreak Flaminius led the van along the lake into the valley. Livy 22.4.4: he passed the narrows in the half light without scouting. Lazenby p. 64: on past Passignano, strung out in a long line.',
       'Drawn along the shore track (250 m inland of today\'s shore on the sheet) from the camp to the body\'s place in the column. Not from a source: no trace of the way is known.')

# the night march of the cavalry and the western Celts (phase 1 to phase 2): drawn behind the crest of the hills, not along the shore
for _n, (_k, _pts) in enumerate((('CELW', [(43.1745, 12.1960), (43.1860, 12.1850), (43.1925, 12.1720)]),
                                 ('CAV', [(43.1745, 12.1960), (43.1865, 12.1860), (43.1955, 12.1670), (43.1990, 12.1440)])), 4):
    RT(T, _k, _n, HALT_ROW[_k], HID_ROW[_k], _pts, 'S196; S227; S199',
       'Polybius 3.83.4: the cavalry and the Celts he led round the hills on the left. Livy 22.4.3: the light-armed led round behind the mountains. Goldsworthy p. 187: in the night Hannibal led his columns round behind the hills.',
       'Drawn behind the crest of the hills above the shore, as read from the elevation tiles. Not from a source: the way is not known, and Lazenby (p. 63) thinks some bodies were dropped off as the army marched in along the shore.')

HOLD = [S(8.4, 0.9), S(10.2, -0.3), S(13.0, 0.9), (43.1583, 12.2022), VAN_TOP, LT_HID[1]]     # the corners of the fight, for the named view

PHASES = [
    (1, 'The evening before: two camps by the lake', 'Hannibal has marched along the north shore of the lake, burning the country as he goes, and camps in the open at the far end of a narrow shore, where the way turns inland and climbs. '
        'Flaminius, a day behind, reaches the lake at sunset and camps.',
     'Polybius 3.82.9-83.2, 3.83.7; Livy 22.4.1-4. Neither camp has been found: both are set where Kromayer, Lazenby and Goldsworthy put them, and marked as possible sites.', SRCW),
    (2, 'The night: the ambush is laid', 'In the night Hannibal leads the Balearic slingers and the spearmen round under the hills on one side of the valley, and the Celts and the cavalry round the hills above the shore, '
        'in one line as far back as the entrance. Only the Libyans and Iberians stay in sight.',
     'Polybius 3.83.2-5; Livy 22.4.3. Goldsworthy (p. 187) has the bodies led round behind the hills in the night; Lazenby (p. 63) thinks some were dropped off as the army marched in. Which hills hid them is not in a source.', SRCW),
    (3, 'First light: into the narrows, in mist', 'At daybreak Flaminius marches without scouting. A thick mist lies on the lake and the low ground; the hills above are clearer. The column files past Passignano along the shore, '
        'toward the camp it saw the evening before.',
     'Polybius 3.83.7-84.1; Livy 22.4.4, 22.4.6. Lazenby (p. 64) has one long column; Goldsworthy (p. 187) thinks three columns possible (PWH-110).', SRC),
    (4, 'The signal', 'When the head of the column touches the Libyans and Iberians, Hannibal gives the signal and passes it along the hills. The attack comes down from many places at once, and the cavalry shuts the road behind. '
        'The Romans hear the shouting before they can see who is on them.',
     'Polybius 3.84.1-4; Livy 22.4.5-7. Goldsworthy\'s map (p. 186) has the light troops, not the heavy foot, across the way out (PWH-109).', SRC),
    (5, 'About three hours: the consul killed, the van breaks out', 'There is no line to form. Men fight in knots where they stand for about three hours, and no one notices an earthquake. Flaminius is killed. '
        'About six thousand at the head of the column beat what is in front of them and climb out of the mist onto the hills.',
     'Polybius 3.84.5-7, 3.84.11-12; Livy 22.5.1-8, 22.6.1-4, 22.6.8. Polybius has the consul lose his head and die at the hands of some Celts; Livy has him rally his men until the Insubrian Ducarius kills him. '
     'Whom the six thousand broke through is not said.', SRCW),
    (6, 'The narrows: driven into the lake', 'With the consul dead most of the army breaks. The men caught between the hills and the water are pushed into the lake. Some try to swim in their armour and drown; '
        'most wade out to their necks, and the cavalry rides in and kills them.',
     'Polybius 3.84.8-10; Livy 22.6.5-7. Today\'s shore is drawn; where the water\'s edge lay in 217 BCE is not known (PWG-43).', SRC),
    (7, 'The mist lifts', 'As the sun burns off the mist, the six thousand on the high ground see what has happened and march away to an Etruscan village. They surrender the next day to Maharbal on a promise of their lives. '
        'Hannibal chains the Romans and sends the Italian allies home without ransom.',
     'Polybius 3.84.12-85.4; Livy 22.6.8-12, 22.7.5. Polybius sends Maharbal with the Iberians and the spearmen, Livy with all the cavalry; the village is not identified.', SRC),
]

EVENTS = events(T, [
    (1, 'Two camps by the lake', 'Hannibal camps in sight at the far end of the narrow shore; Flaminius reaches the lake at sunset and camps (Polybius 3.83.2, 3.83.7; Livy 22.4.3-4).', SRCW, 'The evening before'),
    (2, 'The ambush is laid', 'In the night the slingers and spearmen, the Celts and the cavalry are led round behind the hills, the last of them at the entrance (Polybius 3.83.3-5; Livy 22.4.3).', SRCW, 'The night'),
    (3, 'Into the narrows', 'At first light, in thick mist and without scouting, the Roman column marches along the shore past Passignano (Polybius 3.83.7-84.1; Livy 22.4.4).', SRC, 'First light'),
    (4, 'The signal', 'When the Roman van touches his line Hannibal gives the signal: the attack comes down from the hills everywhere at once and the cavalry shuts the road (Polybius 3.84.1-4; Livy 22.4.5-7).', SRC, 'The signal'),
    (5, 'The consul killed; the van breaks out', 'About three hours of fighting where they stood. Flaminius is killed; about six thousand at the head of the column break through onto the hills '
        '(Polybius 3.84.5-7, 3.84.11-12; Livy 22.5-6.4, 22.6.8).', SRCW, 'Three hours'),
    (6, 'Driven into the lake', 'The men in the narrows are pushed into the water and killed there by the cavalry (Polybius 3.84.8-10; Livy 22.6.5-7).', SRC, 'The lake'),
    (7, 'The mist lifts', 'The six thousand see the disaster, march off, and surrender the next day to Maharbal (Polybius 3.84.12-14; Livy 22.6.8-12).', SRC, 'The end'),
])

PB = dict(
    title='Battle of Lake Trasimene, June 217 BCE', subtitle='The ambush on the shore: a consular army destroyed in a morning', page='Battle of Lake Trasimene (217 BCE) Playback', clock='Lake Trasimene',
    note='Roman calendar: June. Goldsworthy (p. 181) and Lazenby (p. 60, from Ovid) put the battle about the 21st of the month; the day is not shown.',
    opening=('Hannibal has crossed the Apennines and the marshes of the Arno and marched past the consul Flaminius at Arretium (Arezzo), burning the country to draw him on. Flaminius follows, a day behind, without waiting for the '
             'other consul. The road runs along the north shore of Lake Trasimene (Lago Trasimeno), where the hills come down to the water. Press play: the battle is told in seven phases, from the evening before. '
             'No source gives a place on the ground, so every position is drawn and marked doubtful.'),
    follow='[9000, 6500]', rom='Roman army', car='Hannibal\'s army', base='217 BCE',
    site=('The ambush is drawn on the north-east shore, between Passignano and Torricella: the narrows east of Passignano, the little plain at Torricella and the valley that climbs from it toward Magione. '
          'J. F. Lazenby and Adrian Goldsworthy both put it there, after Johannes Kromayer, and F. W. Walbank agrees; Goldsworthy adds that the place cannot now be known for certain. '
          'A small cross marks the other main reading, the basin of Tuoro and Sanguineto further west, which the local tradition and several scholars prefer.'),
    numbers=('The Roman army was about 25,000 by the figures of Fabius Pictor that Livy gives: 15,000 killed and 10,000 scattered. Polybius has about 15,000 killed and more than 15,000 taken. Hannibal\'s numbers are not given; '
             'Kromayer reckoned about 50,000. He lost about 1,500, most of them Celts (Polybius), or 2,500 (Livy).'),
    map=('The map is a WarMapper reconstruction: today\'s lake and today\'s streams from elevation data. The shore of 217 BCE is not known: the lake is shallow and has no natural outlet, and its level has moved. '
         'The villages named are today\'s, shown so the ground can be followed. Zoomed out, the sheet sits on the reconstruction of the Mediterranean for these wars. The i button lists each line with its source.'),
    recon_note=('The lake is today\'s, read from the flat of the elevation tiles; the streams are today\'s torrents. The shore of 217 BCE is argued and is not corrected.'),
)

# text, other name, (lat, lon), level, kind, show, approximate, place id
LABELS = [
    ('Trasumennus lacus', 'Lago Trasimeno', (43.150, 12.105), 0, 'water', 'recon', None, 'PN-TRASIMENUS'),
    ('Roman camp (possible site)', None, S(2.3, 0.75), 0, 'place', 'recon', 'yes', None),
    ('Hannibal\'s camp (possible site)', None, (43.1532, 12.2065), 0, 'place', 'recon', 'yes', None),
    ('Passignano (modern)', None, (43.1866, 12.1356), 0, 'place', 'recon', 'yes', None),
    ('Torricella (modern)', None, (43.1597, 12.1893), 0, 'place', 'recon', 'yes', None),
    ('Montecolognola (modern)', None, (43.1500, 12.2035), 1, 'place', 'recon', 'yes', None),
    ('Tuoro (modern)', None, (43.2068, 12.0746), 1, 'place', 'recon', 'yes', None),
]

BATTLE_ROW = dict(battle_id=T, campaign_id=CAMP, name='Battle of Lake Trasimene', start_earliest='-0216-06-01', start_latest='-0216-06-30', end_earliest='-0216-06-01', end_latest='-0216-06-30',
                  lat=43.168, lon=12.187, coord_precision='battle',
                  coord_source='Drawn on the north-east shore between Passignano and Torricella (PWH-05, Morgan, 3 Dec 2026). The point is the names index point PN-B-TRASIMENE, moved on 3 Dec 2026 from 43.170, 12.175 '
                               '(in the water, on today\'s shore) to the edge of the little plain at Torricella.',
                  notes='Dated to June 217 BCE (astronomical year -0216): Goldsworthy has "c. 21 June" (S199 p. 181, his heading), Lazenby about 21 June from Ovid, Fasti 6.767-8 (S226 p. 60), Walbank about 21 June (S225 p. 421). '
                        'Morgan, 3 Dec 2026: print the month. Roman calendar, not converted. Wikidata id not looked up.', extent_km=16)

HYP_UPDATE = [dict(
    hypothesis_id='PWH-05', battle_id=T,
    reading_a='a) The north-east shore, from Passignano to Torricella and the valley that climbs toward Magione: Kromayer\'s site (Antike Schlachtfelder III.1; Schlachten-Atlas, Röm. Abt. Blatt 4), which Walbank adopts '
              '(S225 pp. 415-418, map p. 416), Lazenby calls the only stretch that fits both Polybius\'s ground and his dispositions (S226 pp. 62-63, Map 6), and Goldsworthy\'s map marks as the probable site (S199 p. 186).',
    reading_b='b) The basin of Tuoro and Sanguineto, between Borghetto and Tuoro: the local tradition; Grundy and Reuss, and with Hannibal\'s camp at Sanguineto Sadée, Lehmann and Caspari (as Walbank lists them, p. 415); '
              'the Italian scholars Lazenby reports, who join it to cremation graves at Sanguineto and a shore further north (p. 62); Goldsworthy\'s alternative site (map p. 186). Lazenby (pp. 62-63) thinks Livy meant this basin '
              'and that it cannot be squared with Polybius\'s dispositions.',
    reading_c='c) The whole north shore from Borghetto to the Montigeto headland: Pareti, De Sanctis, Hallward and Scullard (as Walbank lists them, p. 415, and argues against, pp. 417-418). '
              'A site further north-west toward Cortona and Ossaia was found only on the web and in no book read.',
    evidence_for='Polybius 3.83.1-4 (S196): a level valley on the way with high hills along both long sides, a steep hill across the far end and the lake at the near end, leaving only a narrow way in along the hillside; '
                 'Hannibal on the hill in front, the slingers and spearmen under the hills on the right, the Celts and cavalry along the hills on the left as far as the entrance. 3.84.7-8 sets those killed in the valley '
                 'apart from those caught in the narrows by the lake. Livy 22.4.2-3 (S227): where the lake comes closest to the hills of Cortona, a very narrow way, then a little plain, then hills.',
    evidence_against='The valley behind Torricella is small, and squarer than Polybius\'s words suggest (Lazenby p. 63; Walbank p. 418, who answers that the ambush took in the five kilometres of shore as well). '
                     'Goldsworthy (S199 p. 187) says that where on the northern or eastern shore the ambush was set cannot now be known and that the shore of the time is uncertain. No find confirms any site.',
    adopted_reading='a) The north-east shore, Passignano to Torricella.',
    adopted_because='Morgan, 3 Dec 2026 (P-6, the session\'s first question), by his rule of 2 Dec 2026 (D-08): Lazenby and Goldsworthy both give this reading, so the sheet follows it and the other is the dagger. '
                    'Walbank and Kromayer agree. The battle playback `trasimene` is drawn on it.',
    confidence='low', status='Decided', decided_by='Morgan', decided_on=TODAY, reviewed_on=TODAY,
    rows='PN-B-TRASIMENE; PN-TRASIMENUS; PW-TS01 to PW-TS%02d',
    source_ids='S196; S199; S225; S226; S227; S239',
    next_step='Read Kromayer, Antike Schlachtfelder III.1 pp. 148-193 (on Morgan\'s Mac, in German) and De Sanctis III.2 pp. 109-116 for the arguments in full; find a dated study of the lake\'s level (PWG-43).',
    alt_playback='trasimene', alt_kind='site', alt_readings='The basin of Tuoro and Sanguineto: 43.2035, 12.0700',
    _history=' P-6 (Fable), 3 Dec 2026: Lazenby pp. 60-66, Goldsworthy pp. 181-190 and Walbank pp. 414-421 read in full, and Kromayer and Veith\'s plate and its text; the readings rewritten from them; Morgan decided a). '
             'The index point moved out of the water.')]

HYP = [
    dict(hypothesis_id='PWH-109', battle_id=T, question='Trasimene: which of Hannibal\'s bodies stood across the head of the Roman column?',
         reading_a='a) The Libyans and Iberians, with Hannibal, on the rise where the way leaves the shore and climbs toward Magione; the slingers and spearmen on the hills to the right of it, between Montecolognola and the lake. '
                   'Polybius 3.83.2-3; Lazenby (S226 p. 63, Map 6); Walbank (S225 pp. 417-418, map p. 416); Kromayer and Veith (S239 Blatt 4).',
         reading_b='b) The slingers and javelin men across the way out, south of Torricella toward Monte del Lago, with the Libyans and Iberians on the hills beside the track east of Torricella: Goldsworthy\'s map (S199 p. 186). '
                   'His text (p. 187) says the light troops were probably to the left of the heavy foot, ready to close the exit, and (pp. 187-188) that the Roman van met either the skirmishers or the Libyans and Spanish.',
         evidence_for='Polybius has Hannibal seize the hill facing the line of march and the Roman van in contact with him when he gives the signal (3.83.2, 3.84.1).',
         evidence_against='Livy (22.4.3) says only that the camp was in the open and the light troops were led round behind the hills. Goldsworthy does not argue the point; his map draws it.',
         adopted_reading='Proposed: a), as Polybius, Lazenby and Walbank have it.',
         adopted_because='The two books Morgan\'s rule of 2 Dec 2026 follows do not draw the far end alike. Lazenby gives a reading with his reasons and it is Polybius\'s; Goldsworthy\'s text leaves it open and only his map differs. '
                         'The playback draws a) until Morgan says otherwise (register D-39).',
         confidence='low', status='Proposed', reviewed_on=TODAY, rows='PW-TS-LIB; PW-TS-LT; the rows of those two bodies', source_ids='S196; S199; S225; S226; S239',
         next_step='Morgan to confirm a) or choose b). If b), the rows of PW-TS-LIB and PW-TS-LT move and the six thousand break out to the south along the shore.',
         history='P-6 (Fable), 3 Dec 2026: written when the two books were read side by side for the positions.'),
    dict(hypothesis_id='PWH-110', battle_id=T, question='Trasimene: did the Roman army march in one column or in three?',
         reading_a='a) One long column, its head climbing toward Hannibal\'s foot while its tail was still near Passignano: Lazenby (S226 p. 64). Polybius says most were cut down in the order of march (3.84.4). '
                   'Kromayer (S239 col. 20) rejects an advance in three columns.',
         reading_b='b) Perhaps three columns, ready to wheel into the usual three lines, since Flaminius expected to fight that day: Goldsworthy (S199 p. 187), who notes that a single column would have been at least five miles long; '
                   'O\'Connell (S200 p. 119) says the same.',
         evidence_for='From the Passignano headland to the saddle behind Torricella is about 7.5 km by the shore track as measured on the sheet, which fits a single column of about 25,000.',
         evidence_against='The sources do not describe the order of march. The width of the level ground by the lake in 217 BCE is not known (Goldsworthy p. 187).',
         adopted_reading='Proposed: a) one column, drawn as three bodies end to end (the head, the main body, the rear).',
         adopted_because='Lazenby states it and Polybius\'s wording supports it; Goldsworthy offers three columns only as a possibility. The drawing would hardly change: three columns side by side on a strip a few hundred '
                         'metres wide are one line at this scale. For Morgan to confirm (register D-39).',
         confidence='low', status='Proposed', reviewed_on=TODAY, rows='PW-TS-RVAN; PW-TS-RMAIN; PW-TS-RREAR; their rows', source_ids='S196; S199; S200; S226; S239',
         next_step='Morgan to confirm. Nothing moves either way; the texts would say "columns".', history='P-6 (Fable), 3 Dec 2026.'),
]

GAPS = [
    ('PWG-43', T, 'The shore of Lake Trasimene in 217 BCE is not known',
     'Today\'s shore is drawn, from elevation data. The lake is shallow and closed and its level has moved: Kromayer and Veith print 259 m in 1922; Lazenby (p. 62) reports and doubts the argument that the north shore lay '
     'further north in 217; Goldsworthy (p. 187) calls the third-century shore uncertain. Every body is placed against today\'s shore, and the men "in the lake" stand just off it.',
     'Find a dated study of the lake\'s level and north shore (the Italian work Lazenby cites in his note 25; Susini; the geomorphology of the Tuoro plain). If the shore moved by more than a few hundred metres, redraw the lake and re-place the rows.'),
    ('PWG-44', T, 'Trasimene: what was not read',
     'Read in full: Polybius 3.80-86 (the Greek for the sections), Livy 22.3-8 (the Loeb text), Lazenby pp. 60-66, Goldsworthy pp. 181-190, Walbank pp. 414-421, O\'Connell pp. 118-121, Kromayer and Veith\'s plate 4 and its text. '
     'Not read: Kromayer, Antike Schlachtfelder III.1 pp. 148-193 (the full argument for the site; in Morgan\'s folder, in German); De Sanctis III.2; Appian, Hannibalic War 9-10; Zonaras 8.25; Silius Italicus 5; '
     'Ovid, Fasti 6.765-768 (the day: known only as Lazenby cites it); Plutarch, Fabius 3. The village points (Passignano, Torricella, Montecolognola, Tuoro) are set from the elevation tiles and one web page each, not a gazetteer.',
     'Read Kromayer III.1 and Appian and Zonaras for the next audit; check the four village points against a gazetteer when one can be reached (PWG-25 has the same need for the other fields).'),
]

SOURCES = [dict(
    source_id='S239', title='Schlachten-Atlas zur antiken Kriegsgeschichte, 1. Lieferung, Römische Abteilung I: Älteste Zeit und Punische Kriege bis Cannae', author='Johannes Kromayer and Georg Veith (eds.); plate 4 and its text by J. Kromayer',
    date='1922', type='Modern scholarly secondary (atlas of battle plans with text)',
    citation='J. Kromayer and G. Veith, Schlachten-Atlas zur antiken Kriegsgeschichte (Leipzig: Wagner & Debes, 1922), 1. Lieferung, Röm. Abt. Blatt 4 (Apenninübergang Hannibals und Schlacht am Trasimenischen See) and text cols. 17-20; '
             'Heidelberg University Library digital copy, doi:10.11588/diglit.7153',
    **{'page verified?': 'yes (3 Dec 2026): the plate and the column numbers read on the scan'}, url='https://doi.org/10.11588/diglit.7153',
    rights='Public domain by age (1922; Kromayer died in 1934, Veith in 1925). The Heidelberg scan has its own terms of use (https://www.ub.uni-heidelberg.de/helios/digi/nutzung/Welcome.html), not read for hosting: cite only until they are.',
    notes='Morgan\'s copy (downloaded 2 Dec 2026) is in WarMapper/Historical Info/Rome/untitled folder with Antike Schlachtfelder III.1 (1912), which was not read. Read 3 Dec 2026 (P-6): plate 4, map 2 (the battle at 1:50,000: the camp, '
          'the march, the ambush and battle positions) and the text of cols. 18-20 (the site between Montigeto and Montecolognola; about 40,000 foot and 10,000 horse; the six thousand out through the light troops; the lake at 259 m). '
          'The plate could be fitted to the ground and offered under the i button, as Walbank\'s map is based on it: not done (it needs Morgan\'s yes and the scan\'s terms read).',
    used_for='Lake Trasimene (Punic Wars, P-6)', kind='book', war='PUN', rights_status='public domain (work); scan terms not read', may_host='not yet: cite', rights_checked=TODAY, site='digi.ub.uni-heidelberg.de')]
SOURCE_NOTES = {
    'S226': ' P-6, 3 Dec 2026: pp. 60-66 read in full for Trasimene (the site pp. 62-63 and Map 6; the battle pp. 64-65; the date p. 60). Printed page = PDF page - 20 here too.',
    'S199': ' P-6, 3 Dec 2026: pp. 181-190 read in full for Trasimene (map p. 186; the site and the shore p. 187).',
    'S225': ' P-6, 3 Dec 2026: pp. 414-421 read in full for Polybius 3.82-86 (the four views of the site p. 415; the map after Kromayer p. 416; Kromayer\'s site adopted p. 418).',
    'S200': ' P-6, 3 Dec 2026: pp. 118-121 read for Trasimene (printed page = PDF page - 22).',
    'S227': ' P-6, 3 Dec 2026: 22.3-8 read in full, Latin and English, for Trasimene.',
    'S196': ' P-6, 3 Dec 2026: 3.80-86 read in full for Trasimene; the sections from the Greek of the Perseus edition. The lake is "Tarsimennen limnen" in the Greek of 3.82.9, so the index\'s Greek form should end in -e (not changed here).',
    'S202': ' P-6, 3 Dec 2026: 22.4-7 are on printed pp. 98-101 (printed page = PDF page - 2).',
}
USED = ('S196', 'S199', 'S200', 'S202', 'S225', 'S226', 'S227', 'S185')
GAZETTEER = {'PN-B-TRASIMENE': dict(lat=43.168, lon=12.187, precision_m=3000, ident_status='disputed', review_status='decided by Morgan, 3 Dec 2026: see Hypotheses',
                                   modern_name='the north-east shore of Lago Trasimeno, between Passignano and Torricella',
                                   notes='The defile is argued. Morgan, 3 Dec 2026: the north-east shore between Passignano and Torricella, where Lazenby (pp. 62-63) and Goldsworthy (map p. 186) put it, after Kromayer; '
                                         'the basin of Tuoro and Sanguineto is the other main reading (PWH-05). Goldsworthy says the exact place cannot now be known (p. 187).',
                                   source_ids='S196; S199; S225; S226; S227', ident_source_ids='S199; S226',
                                   point_set_by='set by hand on the sheet trasimene-217 (3 Dec 2026): the edge of the little plain at Torricella, where the shore track meets the valley. Before that 43.170, 12.175, which lay in the water.')}

SUMMARY = dict(
    title='Lake Trasimene: the result',
    text=('The consular army is destroyed in a morning. Flaminius is dead. By the figures of Fabius Pictor, which Livy gives, 15,000 were killed and 10,000 scattered; Polybius has about 15,000 killed and more than 15,000 taken, '
          'the six thousand of the van among them. Hannibal loses about 1,500 men, most of them Celts. He puts the Roman prisoners in chains and sends the Italian allies home without ransom, saying that he has come to fight Rome, not Italy.'),
    source_ids='S196; S227; S226; S199',
    how='Written by Claude (Fable 5.2) in P-6, 3 Dec 2026, from the loaded rows and Polybius 3.84-86 and Livy 22.7-8, read in full; not yet reviewed by Morgan',
    bridge=('A few days later Maharbal destroys four thousand cavalry that the other consul, Servilius, had sent ahead under Gaius Centenius. At Rome the praetor tells the crowd, "We have been beaten in a great battle", and Fabius Maximus '
            'is made dictator. Hannibal does not march on Rome: he crosses Umbria and Picenum and reaches the Adriatic on the tenth day (Polybius 3.86; Livy 22.7-8). The next section, Fabius, the Falernian plain and the road to Cannae, '
            'is not built yet. Next: back to the Punic Wars course page.'))

for _p in POS:
    if _p['battle_id'] == T: _p['time_basis'] = TIME_BASIS
