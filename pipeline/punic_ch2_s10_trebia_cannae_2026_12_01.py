"""Session 10 (1 Dec 2026): the Trebia and Cannae. The order of battle, the phases and the positions by phase.
Loaded by pipeline/punic_ch2_battles_2026_12_01.py through pipeline/punic_ch2_battle_rows_2026_12_01.py."""
from punic_ch2_common_2026_12_01 import *

SRC = 'S196; S227; S226'          # Polybius (Paton), Livy (Loeb, Perseus), Lazenby 1978
SRCG = 'S196; S227; S226; S199'   # with Goldsworthy

# ================================================================ THE TREBIA, December 218 BCE
T = 'TREBIA'
DRAWN[T] = ('Drawn for the playback on the west (left) bank of today\'s Trebbia, the bank Morgan adopted on 1 Dec 2026 (PWH-06), after Goldsworthy\'s map (S199 p. 174) and Lazenby (S226 p. 56), '
            'who says the exact place cannot be determined. No source gives a place on the ground: the order is Polybius\'s and Livy\'s, the place and the lengths are drawn.')
CAMP_R = ('The Roman camp is set east of the river on the first rising ground (Polybius 3.68.5: Scipio crossed the Trebia and camped on the first hills), where Goldsworthy (S199 p. 172, map p. 174) puts it, '
          'probably near Rivergaro, and Lazenby (S226 p. 54) possibly near Pieve Dugliara. No trace of it is known.')
CAMP_H = ('Hannibal\'s camp is set about 40 stades from the Roman camp (Polybius 3.68.7) and the line about 8 stades in front of it (3.72.8), in the area where Goldsworthy\'s map (S199 p. 174) marks a possible site '
          'by Campremoldo di Sopra; Lazenby (S226 p. 54) suggests Sarturano, a little to the south-west. No trace of it is known.')
X = dict(src=SRC, pages='S196 3.72.11-13, 3.73.7, 3.74.2-8; S227 21.55.3-4, 21.56.1-5; S226 pp. 56-57', cross='S227 21.55-56 (S202 pp. 81-82); S226 pp. 56-57; S199 map p. 174')

# ---- the Roman army (Ti. Sempronius Longus; P. Scipio lay wounded in camp)
U(T, 'ROM', 'The Roman army under the consul Sempronius Longus', 'Roman army', ROM, 'Infantry', 'Army', 'Not drawn itself: its bodies are. Both consular armies; Scipio, wounded at the Ticinus, stayed in camp (Polybius 3.70.2).',
  'Ti. Sempronius Longus, consul', '16,000 Roman and 20,000 allied foot and 4,000 horse (Polybius 3.72.11-13); Livy has 18,000 Romans, 20,000 Latin allies and the Cenomani (21.55.4): PWH-65.', SRC,
  'Polybius 3.72.11-13; Livy 21.55.4.', 'S196 3.72.11-13; S227 21.55.4', 'S226 p. 56', draw=False)
W_RCAV = ('Polybius 3.72.1: Tiberius sent out the cavalry first against the Numidians. 3.72.10, 13: he recalled it and placed it on both wings, 4,000 in all. 3.73.7: the Roman horse gave way before the charge of the '
          'Carthaginian horse on both wings. 3.74.8: most of the cavalry got away to Placentia. Livy 21.55.3-7.')
PG_RCAV = 'S196 3.72.1, 3.72.10, 3.72.13, 3.73.7, 3.74.8; S227 21.55.3-7'
U(T, 'RCVR', 'The Roman cavalry of the right wing', 'Roman horse (right)', ROM, 'Cavalry', 'Brigade', 'Half the cavalry is drawn on each wing: Polybius gives 4,000 on both wings together and no number for either.', None,
  'About 2,000 if the 4,000 were shared equally (Polybius 3.72.13); the share is not given.', SRC, W_RCAV, PG_RCAV, X['cross'], parent='ROM', hide='yes')
U(T, 'RCVL', 'The Roman cavalry of the left wing', 'Roman horse (left)', ROM, 'Cavalry', 'Brigade', 'Half the cavalry is drawn on each wing. Livy puts the Gallic auxiliaries, the Cenomani, on the far left (21.56.1).', None,
  'About 2,000 if the 4,000 were shared equally (Polybius 3.72.13); the share is not given.', SRC, W_RCAV, PG_RCAV, X['cross'], parent='ROM', hide='yes')
U(T, 'RLT', 'The Roman javelin men', 'Javelin men', ROM, 'Infantry', 'Brigade', 'Light infantry, sent out after the cavalry and tired before the battle began.', None, '6,000 (Polybius 3.72.2; Livy 21.54.6).', SRC,
  'Polybius 3.72.2: after the cavalry he sent out 6,000 javelin men on foot. 3.73.1-3: the light troops opened the battle; the Roman javelin men had been at work since dawn and had thrown most of their missiles, and the rest were wet. '
  '3.73.6: the light troops were taken back through the gaps and the heavy infantry met. Livy 21.54.6.', 'S196 3.72.2, 3.73.1-3, 3.73.6; S227 21.54.6', X['cross'], parent='ROM', hide='yes')
W_RINF = ('Polybius 3.72.11: the foot were drawn up in the usual Roman order, 16,000 Romans and 20,000 allies. 3.74.2: both wings, pressed in front by the elephants and on the flanks by the light troops, gave way and were '
          'pushed back to the river. 3.74.3-6: in the centre the rear ranks suffered from the ambush, but the front ranks broke through the Celts and part of the Libyans; seeing their wings driven off, and cut off from the camp '
          'by the river and the rain, they kept their ranks and withdrew to Placentia, not fewer than ten thousand. 3.74.7: most of the rest were killed by the river by the elephants and the horse. Livy 21.55.4, 21.56.1-5.')
PG_RINF = 'S196 3.72.11, 3.74.2-7; S227 21.55.4, 21.55.8-10, 21.56.1-5'
U(T, 'RRW', 'The right wing of the Roman foot', 'Roman right', ROM, 'Infantry', 'Division', 'A third of the line is drawn as each wing: Polybius speaks of the wings and the centre of the foot and gives no numbers for them.', None,
  'Not given. 16,000 Romans and 20,000 allies in the whole line (Polybius 3.72.11).', SRC, W_RINF, PG_RINF, X['cross'], parent='ROM', hide='yes')
U(T, 'RCEN', 'The centre of the Roman foot', 'Roman centre', ROM, 'Infantry', 'Division', 'The part of the line whose front ranks broke through and marched to Placentia. With which part of the line the consul rode is not said.', None,
  'Not given. Not fewer than 10,000 broke through (Polybius 3.74.6; Livy 21.56.2).', SRC, W_RINF, PG_RINF, X['cross'], parent='ROM')
U(T, 'RLW', 'The left wing of the Roman foot', 'Roman left', ROM, 'Infantry', 'Division', 'A third of the line is drawn as each wing. Livy puts the Cenomani, Gallic auxiliaries, on the far left, where the elephants were turned on them (21.56.1).', None,
  'Not given. 16,000 Romans and 20,000 allies in the whole line (Polybius 3.72.11).', SRC, W_RINF, PG_RINF, X['cross'], parent='ROM', hide='yes')

# ---- Hannibal's army
U(T, 'CAR', 'Hannibal\'s army', 'Hannibal\'s army', CAR, 'Infantry', 'Army', 'Not drawn itself: its bodies are.', 'Hannibal',
  'About 20,000 heavy foot, 8,000 light troops and over 10,000 horse with the Celtic allies (Polybius 3.72.7-9), besides Mago\'s 2,000; the elephants are not counted (37 had crossed the Rhone, 3.42.11).', SRC,
  'Polybius 3.72.7-9.', 'S196 3.72.7-9', 'S226 p. 56', draw=False)
U(T, 'NUM', 'The Numidian horse', 'Numidians', CAR, 'Cavalry', 'Brigade', 'The lure. After it they are part of the 10,000 horse: Lazenby (p. 57) supposes them behind the heavier cavalry on each wing. Shown until they have drawn the Romans over the river.',
  None, 'Not given.', SRC,
  'Polybius 3.71.10: at first light Hannibal sent the Numidian horse to cross the river, ride up to the enemy\'s camp and draw him out by skirmishing. 3.72.10: they scattered and came on again by turns. '
  '3.73.7: the mass of the Numidians, with the spearmen, fell on the Roman flanks. Livy 21.54.4.', 'S196 3.71.10, 3.72.10, 3.73.7; S227 21.54.4', 'S227 21.54.4 (S202 p. 80); S226 pp. 56-57', parent='CAR', hide='yes', loose='yes')
U(T, 'MAGO', 'Mago\'s ambush', 'Mago', CAR, 'Cavalry', 'Detachment', 'Picked men, hidden in a watercourse with steep overgrown banks between the camps. Which watercourse is not known: the place is drawn.', 'Mago, Hannibal\'s brother',
  '1,000 horse and 1,000 foot (Polybius 3.71.9; Livy 21.54.4).', SRCG,
  'Polybius 3.71.1-4: a level, treeless place between the camps with a watercourse whose banks were steep and thick with thorns. 3.71.9: Mago was sent there by night with a thousand horse and as many foot. '
  '3.74.1: when the lines were engaged the men of the ambush rose and fell on the rear of the Roman centre. Livy 21.54.1-4, 21.55.9.', 'S196 3.71.1-4, 3.71.9, 3.74.1; S227 21.54.1-4, 21.55.9; S226 p. 56',
  'S227 21.54-55 (S202 pp. 80-81); S226 pp. 56-57; S199 map p. 174 (Mago south of the lines)', parent='CAR')
W_CLT = ('Polybius 3.72.7: as the Romans crossed, Hannibal sent forward the spearmen and the Balearic slingers, about 8,000, as a screen. 3.73.6: they were taken back through the gaps. 3.73.7: once the Roman horse had given way, '
         'the spearmen and the mass of the Numidians ran past their own front and fell on the Roman flanks. Livy 21.55.2, 21.55.6, 21.55.9 (the Baliares sent to the wings).')
PG_CLT = 'S196 3.72.7, 3.73.6-7; S227 21.55.2, 21.55.5-6, 21.55.9; S226 p. 57'
U(T, 'CLTL', 'The spearmen and slingers, left half', 'Light troops (left)', CAR, 'Infantry', 'Brigade', 'The screen is drawn in two halves because it ended on both Roman flanks; Polybius does not divide it.', None, 'About 8,000 in the whole screen (Polybius 3.72.7).', SRC,
  W_CLT, PG_CLT, X['cross'], parent='CAR')
U(T, 'CLTR', 'The spearmen and slingers, right half', 'Light troops (right)', CAR, 'Infantry', 'Brigade', 'The screen is drawn in two halves because it ended on both Roman flanks; Polybius does not divide it.', None, 'About 8,000 in the whole screen (Polybius 3.72.7).', SRC,
  W_CLT, PG_CLT, X['cross'], parent='CAR')
W_CINF = ('Polybius 3.72.8: about eight stades in front of the camp Hannibal drew up the foot in a single line, about 20,000 Iberians, Celts and Libyans. 3.73.8: the heavy infantry of both sides fought on even terms for a long time. '
          '3.74.4: the Romans of the front ranks broke through the Celts and a part of the Libyans. 3.74.9-10: the army followed as far as the river; few Iberians and Libyans fell, most of the dead were Celts. '
          'Livy 21.56.2 (the centre, of Gallic auxiliaries, broken through).')
PG_CINF = 'S196 3.72.8, 3.73.8, 3.74.4, 3.74.9-10; S227 21.55.2, 21.56.2; S226 pp. 56-57'
INF_ORDER = 'That the Celts stood in the centre with Libyans beside them is inferred from where the line broke (Polybius 3.74.4; Livy 21.56.2; Lazenby p. 56); Polybius does not give the order of the line.'
U(T, 'CINL', 'Libyans and Iberians of the left', 'Libyans, Iberians (left)', CAR, 'Infantry', 'Division', INF_ORDER, None, 'Not given. About 20,000 in the whole line (Polybius 3.72.8).', SRC, W_CINF, PG_CINF, X['cross'], parent='CAR')
U(T, 'CCEN', 'The Celts of the centre', 'Celts (centre)', CAR, 'Infantry', 'Division', INF_ORDER, None, 'Not given. Lazenby (p. 56) reckons about 9,000 Celtic foot had joined.', SRC, W_CINF, PG_CINF, X['cross'], parent='CAR')
U(T, 'CINR', 'Libyans and Iberians of the right', 'Libyans, Iberians (right)', CAR, 'Infantry', 'Division', INF_ORDER, None, 'Not given. About 20,000 in the whole line (Polybius 3.72.8).', SRC, W_CINF, PG_CINF, X['cross'], parent='CAR')
W_CCAV = ('Polybius 3.72.9: the horse, more than 10,000 with the Celtic allies, was divided and placed on each wing. 3.73.6-7: as soon as the heavy infantry met, the horse of both wings charged, and the Roman horse gave way. '
          '3.74.7: most of the Romans killed fell by the river to the elephants and the horse. Livy 21.55.2, 21.55.5-7.')
PG_CCAV = 'S196 3.72.9, 3.73.6-7, 3.74.7; S227 21.55.2, 21.55.5-7'
U(T, 'CCVL', 'The cavalry of the left wing', 'Horse (left)', CAR, 'Cavalry', 'Brigade', 'Iberian and Celtic horse (Lazenby p. 57); half the 10,000 is drawn on each wing.', None, 'Over 10,000 on both wings with the Celts (Polybius 3.72.9); the share is not given.', SRC,
  W_CCAV, PG_CCAV, X['cross'], parent='CAR')
U(T, 'CCVR', 'The cavalry of the right wing', 'Horse (right)', CAR, 'Cavalry', 'Brigade', 'Iberian and Celtic horse (Lazenby p. 57); half the 10,000 is drawn on each wing.', None, 'Over 10,000 on both wings with the Celts (Polybius 3.72.9); the share is not given.', SRC,
  W_CCAV, PG_CCAV, X['cross'], parent='CAR')
W_ELE = ('Polybius 3.72.9: the elephants were divided and placed in front of the wings. 3.74.2: both Roman wings were pressed in front by the elephants. 3.74.11: all the elephants but one died afterwards of the rain and snow. '
         'Livy puts them outside the wings (21.55.2) and has them driven from the centre to the far left against the Cenomani (21.55.9-56.1): PWH-64.')
PG_ELE = 'S196 3.72.9, 3.74.2, 3.74.11; S227 21.55.2, 21.55.7, 21.55.9-56.1, 21.56.6; S226 pp. 56-57'
ELE_NOTE = 'Drawn in front of the wings of the foot, as Lazenby reads Polybius (p. 56); Livy puts them outside the cavalry (PWH-64). How many is not said: 37 had crossed the Rhone (Polybius 3.42.11).'
U(T, 'ELL', 'The elephants before the left wing', 'Elephants', CAR, 'Elephants', 'Detachment', ELE_NOTE, None, 'Not given.', SRC, W_ELE, PG_ELE, X['cross'], parent='CAR')
U(T, 'ELR', 'The elephants before the right wing', 'Elephants', CAR, 'Elephants', 'Detachment', ELE_NOTE, None, 'Not given.', SRC, W_ELE, PG_ELE, X['cross'], parent='CAR')

RC = (-3.4, -5.9); HC = (2.0, 1.3)       # the camps, in the frame: Roman, Hannibal's
PL_CAMP = 'By the Roman camp, east of the Trebbia'; PL_HCAMP = 'By Hannibal\'s camp, west of the Trebbia'; PL_F = 'West of the Trebbia, between the river and Hannibal\'s camp'
# phase 1: the night and the dawn
for k, y in (('RCVR', -5.5), ('RLT', -5.7), ('RRW', -5.9), ('RCEN', -6.1), ('RLW', -6.3), ('RCVL', -6.5)):
    P(T, k, 1, 'In camp, not yet fed', PL_CAMP, FT(-3.2, y), CAMP_R + ' The bodies are set side by side by the camp so each can be seen.', prec=3000)
P(T, 'NUM', 1, 'Crossing the river at first light and riding up to the Roman camp to draw the army out', 'Before the Roman camp', FT(-2.8, -5.6), CAMP_R, prec=3000)
P(T, 'MAGO', (1, 4), 'Lying hidden in the watercourse since the night', 'In a watercourse between the camps (not identified)', FT(-0.7, -2.9),
  'Polybius and Livy put the ambush between the camps; Goldsworthy\'s map (S199 p. 174) puts it south of the lines. Which watercourse it was is not known, and none is drawn (the sheet\'s NOT_DRAWN list).', prec=3000)
for k, y0, y1 in (('CCVL', 2.5, 2.9), ('CINL', 2.0, 2.4), ('ELL', 2.75, 2.76), ('CCEN', 1.5, 1.9), ('CINR', 1.0, 1.4), ('CCVR', 0.5, 0.9), ('CLTL', 1.75, 2.15), ('CLTR', 1.25, 1.65), ('ELR', 0.65, 0.66)):
    xx = 1.45 if k.startswith('CLT') else (1.6 if k.startswith('EL') else 1.75)
    P(T, k, (1, 2), 'By the camp fires: fed, oiled and armed, waiting for the signal', PL_HCAMP, ln(FT, xx, y0, y1) if not k.startswith('EL') else FT(xx, y0), CAMP_H + ' The bodies are set side by side before the camp so each can be seen.', prec=3000)
# phase 2: the Romans cross
P(T, 'NUM', 2, 'Giving ground and drawing the Romans over the river', 'At the Trebbia, falling back to the west bank', FT(-1.2, -2.4), 'Where the Numidians and the Romans crossed is not in a source.', prec=3000,
  callout='The Numidians give ground and draw the whole Roman army over the river.')
P(T, 'RCVR', 2, 'Over the river after the Numidians', 'West of the Trebbia', FT(-1.3, -1.9), 'Where the Romans crossed is not in a source.', prec=3000)
P(T, 'RCVL', 2, 'Over the river after the Numidians', 'West of the Trebbia', FT(-1.3, -2.9), 'Where the Romans crossed is not in a source.', prec=3000)
P(T, 'RLT', 2, 'Following the cavalry over the river', 'At the Trebbia', FT(-1.7, -2.5), 'Where the Romans crossed is not in a source.', prec=3000)
for k, x, y in (('RRW', -2.0, -2.9), ('RCEN', -2.3, -3.4), ('RLW', -2.6, -3.9)):
    P(T, k, 2, 'Wading the river breast-deep, in sleet, unfed', 'At the Trebbia', FT(x, y), 'Where the Romans crossed is not in a source: drawn on the way from their camp to the field.', prec=3000,
      callout='The legions wade the swollen river breast-deep on a day of snow, without having eaten.' if k == 'RCEN' else None)
# phase 3: the lines form
P(T, 'RLT', 3, 'Screening the line as it forms', PL_F, ln(FT, -0.65, -1.5, 1.5))
P(T, 'RRW', (3, 3), 'Formed in three lines, advancing slowly', PL_F, ln(FT, -0.9, 0.57, 1.7))
P(T, 'RCEN', (3, 3), 'Formed in three lines, advancing slowly', PL_F, ln(FT, -0.9, -0.55, 0.55))
P(T, 'RLW', (3, 3), 'Formed in three lines, advancing slowly', PL_F, ln(FT, -0.9, -1.7, -0.57))
P(T, 'RCVR', 3, 'Recalled from the chase and placed on the wing', PL_F, ln(FT, -0.9, 1.75, 2.3))
P(T, 'RCVL', 3, 'Recalled from the chase and placed on the wing', PL_F, ln(FT, -0.9, -2.3, -1.75))
P(T, 'CLTL', 3, 'Thrown forward as a screen while the army forms', PL_F, ln(FT, 0.15, 0.05, 1.5))
P(T, 'CLTR', 3, 'Thrown forward as a screen while the army forms', PL_F, ln(FT, 0.15, -1.5, -0.05))
P(T, 'CINL', (3, 3), 'In line about eight stades before the camp', PL_F, ln(FT, 0.5, 0.62, 1.7), CAMP_H)
P(T, 'CCEN', (3, 3), 'In line about eight stades before the camp', PL_F, ln(FT, 0.5, -0.6, 0.6), CAMP_H)
P(T, 'CINR', (3, 3), 'In line about eight stades before the camp', PL_F, ln(FT, 0.5, -1.7, -0.62), CAMP_H)
P(T, 'CCVL', 3, 'On the wing', PL_F, ln(FT, 0.5, 1.75, 2.5))
P(T, 'CCVR', 3, 'On the wing', PL_F, ln(FT, 0.5, -2.5, -1.75))
P(T, 'ELL', (3, 3), 'Before the wing of the foot', PL_F, ln(FT, 0.3, 1.15, 1.7))
P(T, 'ELR', (3, 3), 'Before the wing of the foot', PL_F, ln(FT, 0.3, -1.7, -1.15))
# phase 4: the light troops, the lines meet, the cavalry charges
P(T, 'RLT', (4, 5), 'Worsted, out of javelins, taken back through the gaps of the line', PL_F, ln(FT, -0.6, -1.2, 1.2), 'Drawn behind the line: where the javelin men went after they were withdrawn is not said.')
P(T, 'RRW', (4, 5), 'Fighting in front, then struck on the flank by the light troops and pressed by the elephants', PL_F, ln(FT, -0.16, 0.57, 1.7))
P(T, 'RCEN', (4, 5), 'Fighting the Celts on even terms; then struck in the rear by the ambush', PL_F, ln(FT, -0.16, -0.55, 0.55))
P(T, 'RLW', (4, 5), 'Fighting in front, then struck on the flank by the light troops and pressed by the elephants', PL_F, ln(FT, -0.16, -1.7, -0.57))
P(T, 'RCVR', 4, 'Outnumbered and tired, giving way toward the river', 'West of the Trebbia, toward the river', FT(-1.3, 2.4), 'Which way the Roman horse fled is not said; most of it reached Placentia (Polybius 3.74.8).')
P(T, 'RCVL', 4, 'Outnumbered and tired, giving way toward the river', 'West of the Trebbia, toward the river', FT(-1.3, -2.4), 'Which way the Roman horse fled is not said; most of it reached Placentia (Polybius 3.74.8).')
P(T, 'CLTL', 4, 'Taken back through the gaps, behind the line', PL_F, ln(FT, 0.6, 0.6, 1.9), 'Lazenby (p. 57): the skirmishers had re-formed behind their own line.')
P(T, 'CLTR', 4, 'Taken back through the gaps, behind the line', PL_F, ln(FT, 0.6, -1.9, -0.6), 'Lazenby (p. 57): the skirmishers had re-formed behind their own line.')
P(T, 'CINL', (4, 5), 'Fighting the Roman right', PL_F, ln(FT, 0.16, 0.62, 1.7))
P(T, 'CCEN', (4, 5), 'Fighting the Roman centre on even terms', PL_F, ln(FT, 0.16, -0.6, 0.6))
P(T, 'CINR', (4, 5), 'Fighting the Roman left', PL_F, ln(FT, 0.16, -1.7, -0.62))
P(T, 'CCVL', 4, 'Charging; the Roman horse gives way', PL_F, ln(FT, -0.75, 1.9, 2.6), callout='The cavalry of both Carthaginian wings charges, and the Roman horse gives way.')
P(T, 'CCVR', 4, 'Charging; the Roman horse gives way', PL_F, ln(FT, -0.75, -2.6, -1.9))
P(T, 'ELL', (4, 5), 'Pressing the front of the Roman right wing', PL_F, ln(FT, 0.0, 1.15, 1.7))
P(T, 'ELR', (4, 5), 'Pressing the front of the Roman left wing', PL_F, ln(FT, 0.0, -1.7, -1.15))
# phase 5: the flanks and the ambush
P(T, 'CLTL', (5, 6), 'Round the uncovered flank of the Roman right, with the Numidians', PL_F, along(FT, 1.85, -0.75, -0.05), 'Drawn along the open flank of the wing.')
P(T, 'CLTR', (5, 6), 'Round the uncovered flank of the Roman left, with the Numidians', PL_F, along(FT, -1.85, -0.75, -0.05), 'Drawn along the open flank of the wing.')
P(T, 'CCVL', (5, 7), 'Driving the Roman horse to the river; then cutting down the fugitives on the bank', 'By the Trebbia', ln(FT, -1.45, 1.6, 2.4))
P(T, 'CCVR', (5, 7), 'Driving the Roman horse to the river; then cutting down the fugitives on the bank', 'By the Trebbia', ln(FT, -1.45, -2.4, -1.6))
P(T, 'MAGO', (5, 7), 'Out of the ambush and into the rear of the Roman centre', PL_F, ln(FT, -0.7, -0.6, 0.2), 'Drawn behind the Roman centre: Polybius says the rear of the centre, Livy the rear.',
  callout='Mago\'s two thousand rise from the watercourse and strike the Roman centre from behind.')
# phase 6: the wings break, the centre breaks through
P(T, 'RRW', 6, 'Broken, driven back on the river', 'By the Trebbia', ln(FT, -1.25, 0.7, 1.6), 'Drawn on the river bank behind the wing\'s place in the line.')
P(T, 'RLW', 6, 'Broken, driven back on the river', 'By the Trebbia', ln(FT, -1.25, -1.6, -0.7), 'Drawn on the river bank behind the wing\'s place in the line.')
TR_BREAK = P(T, 'RCEN', 6, 'The front ranks cut their way through the Celts and part of the Libyans', 'West of Hannibal\'s line', ln(FT, 0.95, -0.4, 0.4), 'Drawn beyond the Carthaginian centre: how far they went before turning for Placentia is not said.',
  callout='Ten thousand Romans of the centre break through the Celts, with the river and the enemy behind them.')
P(T, 'CINL', (6, 7), 'Following the broken Roman right as far as the river', 'By the Trebbia', ln(FT, -0.85, 0.7, 1.7))
P(T, 'CINR', (6, 7), 'Following the broken Roman left as far as the river', 'By the Trebbia', ln(FT, -0.85, -1.7, -0.7))
P(T, 'CCEN', (6, 7), 'Broken through, with the heaviest loss of the day', PL_F, ln(FT, 0.16, -0.6, 0.6))
P(T, 'ELL', (6, 7), 'Driving the Roman right to the river', 'By the Trebbia', ln(FT, -1.0, 1.0, 1.5), callout='All the elephants but one die of the cold after the battle.')
P(T, 'ELR', (6, 7), 'Driving the Roman left to the river', 'By the Trebbia', ln(FT, -1.0, -1.5, -1.0))
# phase 7: to Placentia
TR_PLAC = P(T, 'RCEN', 7, 'Keeping their ranks, at Placentia: not fewer than ten thousand', 'Placentia (modern Piacenza)', (45.0526, 9.6977),
  'The town is the names index point of Placentia (PN-PLACENTIA). The way there is drawn north down the west bank and over the lower Trebbia: no source gives it, and Livy has the survivors of the camp cross the river on rafts that night (21.56.8), '
  'the evidence for the other bank (PWH-06, PWH-63).', method='stated', csrc='named_place', prec=1000,
  wording='Polybius 3.74.6: keeping their ranks they withdrew in a body, in safety, to Placentia, not fewer than ten thousand. Livy 21.56.2-3: about ten thousand took the straight way to Placentia.',
  pages='S196 3.74.5-6; S227 21.56.2-3')

RT(T, 'RCEN', 1, TR_BREAK, TR_PLAC, [FT(0.9, 2.6), FT(-1.0, 6.0), FT(-4.5, 8.3)], 'S196; S227', 'Polybius 3.74.5-6 says only that they withdrew in a body to Placentia; Livy 21.56.3 that they took the straight way there.',
   'Drawn north down the west bank and over the lower Trebbia to Placentia. Not from a source: where they crossed the river again is not said (PWH-63).')

TR_PHASES = [
    (1, 'Before dawn: the ambush and the lure', 'In the night Hannibal\'s brother Mago hides with two thousand picked men in a watercourse between the camps. At first light the Numidian horse cross the river and ride up to the Roman camp.',
     'Polybius 3.71.1-11; Livy 21.54.1-5. The watercourse is not identified, and the camps are placed from the distances Polybius gives.', SRCG),
    (2, 'The Romans cross the river', 'The consul Sempronius sends out his cavalry, then six thousand javelin men, then the whole army. It is about the winter solstice and snowing; the men have not eaten. They wade the swollen Trebia breast-deep.',
     'Polybius 3.72.1-6; Livy 21.54.6-9. Where they crossed is not in a source.', SRC),
    (3, 'The lines form', 'Hannibal sends eight thousand light troops forward and forms about eight stades before his camp: twenty thousand foot in one line, more than ten thousand horse on the wings, the elephants before the wings. '
        'The Romans form in their usual three lines, cavalry on the wings, and come on slowly.', 'Polybius 3.72.7-13; Livy 21.55.1-4. Livy puts the elephants outside the wings (PWH-64).', SRC),
    (4, 'The lines meet; the cavalry charges', 'The light troops skirmish and are drawn back. As the heavy infantry close, the cavalry of both Carthaginian wings charges; the tired, outnumbered Roman horse gives way.',
     'Polybius 3.73.1-7; Livy 21.55.4-7.', SRC),
    (5, 'The flanks and the ambush', 'With the Roman horse gone, the spearmen, slingers and Numidians fall on both flanks of the Roman foot while the elephants press the wings in front. Mago\'s men rise from the watercourse and strike the centre from behind.',
     'Polybius 3.73.7-74.1; Livy 21.55.8-11.', SRC),
    (6, 'The wings break; the centre cuts its way out', 'Both Roman wings give way and are driven back on the river. In the centre the front ranks break through the Celts and part of the Libyans, about ten thousand men.',
     'Polybius 3.74.2-5; Livy 21.56.1-2.', SRC),
    (7, 'To Placentia', 'Cut off from their camp by the river and the storm, the ten thousand close their ranks and march to Placentia (modern Piacenza). Most of the rest are killed on the river bank. The storm stops the pursuit at the river, and the cold kills all the elephants but one.',
     'Polybius 3.74.5-11; Livy 21.56.3-9. Livy has the camp\'s survivors cross the river on rafts that night, which is the difficulty of the west-bank reading (PWH-63).', SRC),
]
TR_EVENTS = [
    (1, 'The ambush and the lure', 'Mago lies hidden with a thousand horse and a thousand foot in a watercourse between the camps. At first light Hannibal sends the Numidian horse over the Trebia (modern Trebbia) to ride up to the Roman camp.', SRC, 'The lure'),
    (2, 'The Romans cross the river', 'Sempronius sends out his cavalry, six thousand javelin men and then the whole army after the Numidians. Unfed, on a day of snow near the winter solstice, they wade the swollen river breast-deep.', SRC, 'The crossing'),
    (3, 'The lines form', 'Hannibal forms about eight stades before his camp: some twenty thousand Iberians, Celts and Libyans in one line, over ten thousand horse on the wings, the elephants before the wings. The Romans form sixteen thousand citizens and twenty thousand allies in three lines, four thousand horse on the wings.', SRC, 'The lines'),
    (4, 'The cavalry charges', 'The light troops skirmish and withdraw. As the heavy infantry meet, the Carthaginian cavalry charges on both wings and the Roman horse gives way, baring the flanks of the foot.', SRC, 'The charge'),
    (5, 'The flanks and the ambush', 'Spearmen, slingers and Numidians fall on the Roman flanks; the elephants press the wings; Mago\'s men rise and strike the rear of the centre.', SRC, 'The ambush'),
    (6, 'The centre cuts its way out', 'The Roman wings are driven back on the river. The front ranks of the centre, about ten thousand, break through the Celts and part of the Libyans.', SRC, 'Breakthrough'),
    (7, 'To Placentia', 'The ten thousand march in good order to Placentia (modern Piacenza). The rest are cut down by the river or scattered. Polybius says few Iberians and Libyans fell and most of Hannibal\'s dead were Celts; all his elephants but one died of the cold.', SRC, 'The end'),
]

# ================================================================ CANNAE, 2 August 216 BCE (Roman calendar)
C = 'CANNAE'
DRAWN[C] = ('Drawn for the playback on the right (south-east) bank of today\'s Ofanto, north-east of the hill of Cannae, the bank Morgan adopted on 1 Dec 2026 (PWH-04) after Goldsworthy (S199 p. 201 and map) and Lazenby (S226 pp. 77-78). '
            'The river\'s course in 216 BCE is not known (Goldsworthy\'s map), so the lines are fitted to today\'s river: the Roman right and the Carthaginian left rest on it, as Polybius says (3.113.3, 3.113.7), and the Romans face south (3.113.2). '
            'No source gives a place on the ground: the order is Polybius\'s, the place and the lengths are drawn.')
CX = 'S227 22.45-49 (S202 pp. 145-149); S226 pp. 77-80; S199 map p. 201'
CAMPS = ('The camps are set from Polybius: two thirds of the Roman army by the Aufidus and a third across the river east of the ford, about ten stades off (3.110.8-10); Hannibal on the same side as the larger Roman camp (3.111.11). '
         'Lazenby (S226 p. 78) and Goldsworthy\'s map (S199 p. 201) put the larger camp and Hannibal\'s on the left bank and the smaller on the right. No trace of any is known.')

U(C, 'ROM', 'The Roman army under the consuls Varro and Paullus', 'Roman army', ROM, 'Infantry', 'Army', 'Not drawn itself: its bodies are. Varro held the command on the day (Polybius 3.113.1).', 'C. Terentius Varro and L. Aemilius Paullus, consuls',
  'About 80,000 foot and a little over 6,000 horse with the allies (Polybius 3.113.5), of whom 10,000 foot were left in the larger camp (3.117.8). Lazenby (pp. 79-80) reckons at most about 55,000 foot of the line and 15,000 light troops on the field: PWH-67.',
  SRC, 'Polybius 3.113.5, 3.117.8.', 'S196 3.113.5, 3.117.8', 'S226 pp. 79-80', draw=False)
U(C, 'RCAV', 'The Roman cavalry, on the right by the river', 'Roman horse', ROM, 'Cavalry', 'Brigade', 'The citizen cavalry.', 'L. Aemilius Paullus, consul (Polybius 3.114.6)', 'Not given by Polybius; about 2,400 as Lazenby reckons it (p. 80).', SRC,
  'Polybius 3.113.3: the Roman horse on the right wing, by the river itself. 3.115.2-4: the Iberian and Celtic horse met them; they fought dismounted, man to man; most of the Romans were killed and the rest driven along the river. Livy 22.45.6, 22.47.1-3.',
  'S196 3.113.3, 3.115.2-4; S227 22.45.6, 22.47.1-3', CX, parent='ROM', hide='yes')
U(C, 'RINF', 'The Roman and allied foot', 'Roman foot', ROM, 'Infantry', 'Division', 'One body, as Polybius gives it. Servilius (with Atilius in Polybius, Minucius in Livy) commanded the centre, Paullus the right and Varro the left of the whole line (PWH-68).',
  'Cn. Servilius Geminus in the centre (Polybius 3.114.6; Livy 22.45.8)', 'Not given for the line. About 80,000 foot in all, 10,000 of them left in camp (Polybius 3.113.5, 3.117.8); a front of about a kilometre and a half as Lazenby reckons it (p. 80).', SRC,
  'Polybius 3.113.3: the foot next to the Roman horse, the maniples closer together than usual and each many times deeper than its front. 3.115.5-6: they forced back the Iberians and Celts and pressed after them, crowding in toward the centre. '
  '3.115.8-12: they went so far that the Libyans were on both their flanks; they no longer fought in line but man by man and maniple by maniple, turning to face those on their flanks. 3.116.8-11: attacked in the rear by Hasdrubal; '
  'surrounded, they were cut down as the ring closed. Livy 22.45.6-7, 22.47.4-10.', 'S196 3.113.3, 3.115.5-12, 3.116.8-11; S227 22.45.6-7, 22.47.4-10; S226 p. 80', CX, parent='ROM')
U(C, 'RLT', 'The Roman light troops', 'Light troops', ROM, 'Infantry', 'Brigade', 'Drawn behind the line after the first clash: they are not mentioned again.', None, 'Not given; about 15,000 as Lazenby reckons it (p. 80).', SRC,
  'Polybius 3.113.4: the light troops were placed a little in front of the whole army. 3.115.1: the battle began with the light troops in front, and at first neither had the better of it. 3.115.4: the heavy infantry took their place. Livy 22.45.7, 22.47.1.',
  'S196 3.113.4, 3.115.1, 3.115.4; S227 22.45.7, 22.47.1', CX, parent='ROM')
U(C, 'ACAV', 'The allied cavalry, on the left', 'Allied horse', ROM, 'Cavalry', 'Brigade', None, 'C. Terentius Varro, consul (Polybius 3.114.6)', 'Not given by Polybius; rather more than 3,600 as Lazenby reckons it (p. 79).', SRC,
  'Polybius 3.113.4: the horse of the allies on the left wing. 3.116.5: the Numidians kept them busy, attacking from several sides, without much loss either way. 3.116.6: when Hasdrubal came up from the left they did not wait for him but fled. '
  '3.116.13: a few escaped to Venusia, Gaius Terentius among them. Livy 22.45.7, 22.48.1-5.', 'S196 3.113.4, 3.116.5-6, 3.116.13; S227 22.45.7, 22.48.1-5', CX, parent='ROM', hide='yes')
U(C, 'RGD', 'The ten thousand left in the larger camp', 'Camp guard (10,000)', ROM, 'Infantry', 'Division', 'Lazenby (p. 79) takes them for one legion with its allies. Livy does not mention them, but has 10,000 flee into the larger camp (22.49.13).', None,
  '10,000 foot (Polybius 3.117.8).', SRC,
  'Polybius 3.117.8: Aemilius left ten thousand foot in his own camp to fall on the enemy\'s camp during the battle. 3.117.10-11: they attacked the guard Hannibal had left; when the battle was won Hannibal came up, drove them back, '
  'shut them in their own camp, killed two thousand and took the rest alive.', 'S196 3.117.8-11; S226 p. 79', 'S226 p. 79; S227 22.49.13 (S202 p. 149)', parent='ROM')
U(C, 'CAR', 'Hannibal\'s army', 'Hannibal\'s army', CAR, 'Infantry', 'Army', 'Not drawn itself: its bodies are.', 'Hannibal',
  'About 10,000 horse and not much more than 40,000 foot with the Celts (Polybius 3.114.5; Livy 22.46.6).', SRC, 'Polybius 3.114.5.', 'S196 3.114.5; S227 22.46.6', 'S226 p. 81', draw=False)
U(C, 'CLT', 'The Balearic slingers and the spearmen', 'Slingers, spearmen', CAR, 'Infantry', 'Brigade', 'Drawn behind the line after the first clash: they are not mentioned again.', None, 'Not given.', SRC,
  'Polybius 3.113.6: Hannibal sent the Balearic slingers and the spearmen over the river first and placed them before the army. 3.115.1: the light troops opened the battle on even terms. Livy 22.46.1, 22.47.1.',
  'S196 3.113.6, 3.115.1; S227 22.46.1, 22.47.1', CX, parent='CAR')
U(C, 'HCAV', 'The Iberian and Celtic horse, on the left by the river', 'Hasdrubal\'s horse', CAR, 'Cavalry', 'Brigade', None, 'Hasdrubal (Polybius 3.114.7; Livy 22.46.7)', 'Not given. About 10,000 horse in all (Polybius 3.114.5).', SRC,
  'Polybius 3.113.7: on the left, by the river itself, the Iberian and Celtic horse facing the Roman horse. 3.115.2-4: they fought dismounted and killed most of the Romans, driving the rest along the river. '
  '3.116.6-8: Hasdrubal then came from the left to help the Numidians; the allied horse fled; leaving the pursuit to the Numidians he fell on the rear of the legions, charging at many points at once. Livy 22.46.2, 22.47.1-3, 22.48.5-6.',
  'S196 3.113.7, 3.115.2-4, 3.116.6-8; S227 22.46.2, 22.47.1-3, 22.48.5-6', CX, parent='CAR')
W_LIB = ('Polybius 3.113.7: next to the horse half of the heavy-armed Libyans; then the Iberians and Celts; then the other half of the Libyans. 3.113.9: kept as a reserve. 3.114.1: armed with picked Roman arms taken in the earlier battles. '
         '3.115.8-11: when the Romans had pressed after the Celts so far that the Libyans were on both their flanks, those on the right turned to the left and those on the left to the right and fell on the flanks. Livy 22.46.3-4, 22.47.7-8.')
PG_LIB = 'S196 3.113.7, 3.113.9, 3.114.1, 3.115.8-11; S227 22.46.3-4, 22.47.7-8'
U(C, 'LIBL', 'The Libyans of the left', 'Libyans (left)', CAR, 'Infantry', 'Division', 'Half the heavy African foot.', None, 'Not given.', SRC, W_LIB, PG_LIB, CX, parent='CAR')
U(C, 'CEN', 'The Iberians and Celts of the centre', 'Iberians, Celts (centre)', CAR, 'Infantry', 'Division', 'Companies of Celts and Iberians by turns (Polybius 3.114.4).', 'Hannibal, with his brother Mago (Polybius 3.114.7)',
  'Not given. Of Hannibal\'s dead about 4,000 were Celts and 1,500 Iberians and Libyans (Polybius 3.117.6).', SRC,
  'Polybius 3.113.8: Hannibal led the middle companies of the Iberians and Celts forward and set the rest beside them in steps, so that the line bulged like a crescent and grew thin toward its ends. 3.115.5-7: for a while they kept their ranks, '
  'then gave way under the weight and fell back, and the crescent was broken; the centre had met the enemy before the wings. 3.116.4: Hannibal was there from the start. Livy 22.46.3, 22.47.4-7.',
  'S196 3.113.8-9, 3.114.4, 3.115.5-7, 3.116.4; S227 22.46.3, 22.47.4-7', CX, parent='CAR')
U(C, 'LIBR', 'The Libyans of the right', 'Libyans (right)', CAR, 'Infantry', 'Division', 'Half the heavy African foot.', None, 'Not given.', SRC, W_LIB, PG_LIB, CX, parent='CAR')
U(C, 'NUM', 'The Numidian horse, on the right', 'Numidians', CAR, 'Cavalry', 'Brigade', 'Polybius gives the right wing to Hanno, Livy to Maharbal (PWH-68).', 'Hanno (Polybius 3.114.7); Maharbal in Livy (22.46.7)', 'Not given.', SRC,
  'Polybius 3.113.7: on the right wing the Numidian horse. 3.116.5: they attacked the horse of the Roman left from several sides, doing and suffering little, but kept it out of the fight. '
  '3.116.7, 3.116.12: Hasdrubal left the pursuit to them; they cut down or unhorsed most of the fugitives. Livy 22.46.3, 22.48.1-5 (the five hundred who feigned desertion).',
  'S196 3.113.7, 3.116.5, 3.116.7, 3.116.12; S227 22.46.3, 22.48.1-5', CX, parent='CAR', hide='yes')

PL_C = 'On the right bank of the Ofanto, north-east of the hill of Cannae'
RY = (0.95, 1.2); IY = (-0.65, 0.95); AY = (-1.35, -0.65)      # across the Roman front: the Roman horse (by the river), the foot, the allied horse
# phase 1: the armies cross and form
P(C, 'RCAV', (1, 2), 'On the right wing, by the river', PL_C, ln(FC, -0.75, *RY))
P(C, 'RINF', 1, 'Across the river and formed facing south, the maniples close and deep', PL_C, ln(FC, -0.75, *IY), callout='The Roman foot forms with its maniples closer together and far deeper than usual.')
P(C, 'RLT', (1, 2), 'A little in front of the whole army', PL_C, ln(FC, -0.5, -0.6, 0.9))
P(C, 'ACAV', (1, 3), 'On the left wing', PL_C, ln(FC, -0.75, *AY))
P(C, 'RGD', (1, 2), 'Left in the larger camp, with orders to fall on Hannibal\'s camp', 'The larger Roman camp, on the left bank of the Ofanto', FC(-1.39, 2.17), CAMPS, prec=3000)
P(C, 'CLT', (1, 2), 'Sent over the river first, in front of the army', PL_C, ln(FC, 0.5, -0.6, 0.9))
P(C, 'HCAV', (1, 2), 'On the left wing, by the river, facing the Roman horse', PL_C, ln(FC, 0.75, 0.95, 1.45))
P(C, 'LIBL', (1, 4), 'In line beside the horse; held back as a reserve', PL_C, ln(FC, 0.75, 0.6, 0.95))
P(C, 'CEN', 1, 'In line between the two halves of the Libyans', PL_C, ln(FC, 0.75, -0.4, 0.6))
P(C, 'LIBR', (1, 4), 'In line beside the Numidians; held back as a reserve', PL_C, ln(FC, 0.75, -0.75, -0.4))
P(C, 'NUM', (1, 3), 'On the right wing', PL_C, ln(FC, 0.75, -1.5, -0.75))
# phase 2: the crescent
P(C, 'CEN', (2, 3), 'Led forward by Hannibal, the middle companies furthest: a crescent, thin toward its ends', PL_C, (FC(0.72, 0.6), FC(0.72, -0.4)), via=[FC(0.3, 0.1)],
  extra='How far the crescent bulged is not said: drawn about 400 m.', callout='Hannibal leads the Iberians and Celts of the centre forward in a crescent and keeps his Libyans back.')
P(C, 'RINF', (2, 3), 'Advancing', PL_C, ln(FC, -0.35, *IY))
# phase 3: the light troops; the cavalry by the river
P(C, 'RLT', (3, 7), 'Withdrawn behind the foot after the first clash', PL_C, ln(FC, -0.75, -0.5, 0.8), 'Drawn behind the line: where the light troops went is not said.')
P(C, 'CLT', (3, 7), 'Withdrawn behind the line after the first clash', PL_C, ln(FC, 1.3, -0.5, 0.8), 'Drawn behind the line: where the light troops went is not said.')
P(C, 'RCAV', 3, 'Fighting dismounted, man to man; most are killed', PL_C, ln(FC, -0.45, *RY))
P(C, 'HCAV', 3, 'Charging head-on between the river and the foot; no room to wheel', PL_C, ln(FC, -0.2, 0.95, 1.3), callout='By the river Hasdrubal\'s horsemen dismount and fight hand to hand. The Roman cavalry is destroyed.')
P(C, 'RGD', (3, 6), 'Attacking the guard of Hannibal\'s camp', 'Hannibal\'s camp, on the left bank of the Ofanto', FC(0.5, 4.6), CAMPS, prec=3000)
# phase 4: the foot meets; the crescent gives way
P(C, 'RINF', 4, 'Forcing the Iberians and Celts back; crowding in from the wings toward the centre', PL_C, ln(FC, 0.3, -0.5, 0.8))
P(C, 'CEN', 4, 'Holding for a while, then giving ground: the crescent is flattened', PL_C, ln(FC, 0.62, -0.4, 0.6))
P(C, 'HCAV', 4, 'Chasing what is left of the Roman horse along the river', 'By the Ofanto, behind the Roman right', ln(FC, -1.15, 1.0, 1.3))
P(C, 'ACAV', (4, 5), 'Held in play by the Numidians', PL_C, ln(FC, -0.55, *AY))
P(C, 'NUM', (4, 5), 'Attacking from several sides and drawing off: keeping the allied horse out of the battle', PL_C, ln(FC, -0.2, -1.55, -0.8))
# phase 5: the Libyans turn in
P(C, 'RINF', 5, 'Deep in the hollow left by the Celts, pressed together, the Libyans on both flanks', PL_C, ln(FC, 0.85, -0.36, 0.56))
P(C, 'CEN', (5, 7), 'Fallen back past the Libyans; the line now hollow', PL_C, (FC(1.0, 0.6), FC(1.0, -0.4)), via=[FC(1.22, 0.1)])
P(C, 'LIBL', (5, 6), 'Turned to the right and fallen on the Roman flank', PL_C, along(FC, 0.72, 0.35, 1.0), 'Drawn along the flank of the Roman foot.',
  callout='The Libyans on both sides turn inward and fall on the flanks of the crowded Roman foot.')
P(C, 'LIBR', (5, 6), 'Turned to the left and fallen on the Roman flank', PL_C, along(FC, -0.52, 0.35, 1.0), 'Drawn along the flank of the Roman foot.')
P(C, 'HCAV', 5, 'Riding from the river behind the Roman army toward the other wing', 'Behind the Roman army', ln(FC, -1.1, -0.6, -0.1), 'Drawn passing behind the Roman foot: Polybius says only that Hasdrubal came from the left to help the Numidians.')
# phase 6: the allied horse flees; the rear
P(C, 'ACAV', 6, 'Fleeing before Hasdrubal reaches them', 'East of the field', FC(-1.9, -1.9), 'Which way they fled is not said; some reached Venusia (Polybius 3.116.13), far to the south-west.', prec=3000)
P(C, 'NUM', 6, 'Left to the pursuit: cutting down and unhorsing the fugitives', 'East of the field', FC(-1.6, -1.6), 'Which way the pursuit went is not said.', prec=3000)
P(C, 'HCAV', (6, 7), 'Fallen on the rear of the legions, charging troop after troop at many points', PL_C, ln(FC, 0.1, -0.4, 0.6), callout='Hasdrubal leaves the chase to the Numidians and falls on the rear of the legions. The ring is closed.')
P(C, 'RINF', 6, 'Attacked in front, on both flanks and in the rear', PL_C, ln(FC, 0.8, -0.34, 0.54))
# phase 7: the ring
P(C, 'RINF', 7, 'Surrounded: the outer ranks fall and the ring shrinks until all are killed', PL_C, ln(FC, 0.72, -0.22, 0.42))
P(C, 'LIBL', 7, 'Closing in', PL_C, along(FC, 0.56, 0.4, 0.95))
P(C, 'LIBR', 7, 'Closing in', PL_C, along(FC, -0.36, 0.4, 0.95))
P(C, 'RGD', 7, 'Driven back and shut into their own camp: two thousand killed, the rest taken', 'The larger Roman camp, on the left bank of the Ofanto', FC(-1.39, 2.17), CAMPS, prec=3000)

CN_PHASES = [
    (1, 'Sunrise: both armies cross and form', 'Varro, whose day of command it is, leads the army out of both camps just after sunrise, takes the men of the larger camp over the river and forms facing south: Roman cavalry on the right by the river, the foot in deep, close maniples, '
        'allied cavalry on the left. Hannibal crosses at two places and forms opposite: Iberian and Celtic horse by the river, half his Libyans, the Iberians and Celts, the other Libyans, the Numidians.',
     'Polybius 3.113.1-7, 3.114.5-8; Livy 22.45.5-46.9. The river\'s course that day is unknown (PWH-04).', SRCG),
    (2, 'The crescent', 'Hannibal leads the middle of his Iberians and Celts forward, the companies on either side stepped back, so that the line bulges toward the Romans and thins at its ends. The Libyans stay back.',
     'Polybius 3.113.8-9. Livy calls it a wedge (22.47.5).', SRC),
    (3, 'The light troops, and the cavalry by the river', 'The light troops skirmish on even terms. By the river the Iberian and Celtic horse meet the Roman cavalry in a space too narrow to wheel: the men dismount and fight hand to hand, and most of the Romans are killed.',
     'Polybius 3.115.1-4; Livy 22.47.1-3. The ten thousand Romans left in camp attack Hannibal\'s camp as the battle begins (3.117.10).', SRC),
    (4, 'The crescent gives way', 'The legions meet the Iberians and Celts, who hold for a while and then fall back. The Romans press after them, crowding in from the wings toward the centre. On the other wing the Numidians keep the allied cavalry busy.',
     'Polybius 3.115.5-7, 3.116.5; Livy 22.47.4-6, 22.48.1-4.', SRC),
    (5, 'The Libyans turn in', 'The Romans have pushed so far into the hollow that the Libyans stand on both their flanks. Each half turns inward and attacks. Hasdrubal, done with the Roman cavalry, rides to the other wing.',
     'Polybius 3.115.8-12, 3.116.6; Livy 22.47.7-10.', SRC),
    (6, 'The cavalry closes the ring', 'The allied cavalry flees before Hasdrubal arrives. He leaves the pursuit to the Numidians and falls on the rear of the legions.',
     'Polybius 3.116.6-8; Livy 22.48.5-6, who has Hasdrubal commanding on that wing and five hundred Numidians feign desertion.', SRC),
    (7, 'The ring', 'Surrounded, the Romans fight on as the ring shrinks. Paullus and Servilius are killed; Varro escapes to Venusia with seventy horsemen. The ten thousand who attacked Hannibal\'s camp are driven back into their own and taken.',
     'Polybius 3.116.9-117.12; Livy 22.49. The numbers of the dead differ (PWH-67).', SRC),
]
CN_EVENTS = [
    (1, 'Both armies cross and form', 'Varro leads the army out at sunrise and forms on the right bank of the Aufidus (modern Ofanto) facing south, the cavalry of the citizens by the river. Hannibal crosses at two places and forms facing north, with about 10,000 horse and a little over 40,000 foot against some 80,000 foot and 6,000 horse.', SRCG, 'The lines'),
    (2, 'The crescent', 'Hannibal leads the Iberians and Celts of his centre forward in a crescent, thin at its ends, and keeps the Libyans back on either side of it.', SRC, 'The crescent'),
    (3, 'The cavalry by the river', 'The light troops skirmish. Hasdrubal\'s Iberian and Celtic horse meet the Roman cavalry by the river; the men dismount and fight hand to hand, and the Roman cavalry is destroyed.', SRC, 'By the river'),
    (4, 'The crescent gives way', 'The legions force the Iberians and Celts back and follow, crowding toward the centre. The Numidians hold the allied cavalry in play on the other wing.', SRC, 'The centre yields'),
    (5, 'The Libyans turn in', 'The Romans have gone so far forward that the Libyans stand on both their flanks. Each half turns inward and attacks.', SRC, 'The flanks'),
    (6, 'The cavalry closes the ring', 'Hasdrubal rides round to the other wing; the allied cavalry flees and the Numidians pursue. He turns on the rear of the legions.', SRC, 'The rear'),
    (7, 'The ring', 'Surrounded, the Roman foot is cut down where it stands. Polybius counts about 70,000 Roman dead and 10,000 taken in the camp; Livy 45,500 foot and 2,700 horse dead. Hannibal loses about 5,700, most of them Celts.', SRC, 'The end'),
]
