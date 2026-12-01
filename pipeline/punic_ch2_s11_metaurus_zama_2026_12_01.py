"""Session 11 (1 Dec 2026): the Metaurus and Zama. The order of battle, the phases and the positions by phase.
Loaded by pipeline/punic_ch2_battles_2026_12_01.py through pipeline/punic_ch2_battle_rows_2026_12_01.py."""
from punic_ch2_common_2026_12_01 import *

SRC = 'S196; S227; S226'          # Polybius (Paton), Livy (Loeb, Perseus), Lazenby 1978
SRCG = 'S196; S227; S226; S199'   # with Goldsworthy
SRCL = 'S227; S226; S199'         # Livy alone among the ancient writers

# ================================================================ THE METAURUS, 22 June 207 BCE (Roman calendar)
M = 'METAURUS'
DRAWN[M] = ('Drawn for the playback on the right (south) bank of today\'s Metauro about four miles above its mouth, by S. Angelo, the site Morgan adopted on 1 Dec 2026 (PWH-17). The field is not known: Lazenby (S226 pp. 188-189) says only that it was '
            'south of the river somewhere between Fano and Fossombrone, and Goldsworthy (S199 p. 241) that it is unknown. The hill is the high ground above the bank there on today\'s elevation. '
            'No source gives a place on the ground: the order is Livy\'s and Polybius\'s, the place and the lengths are drawn.')
MX = 'S227 27.47-49 (S202 pp. 490-493); S226 pp. 188-189; S199 pp. 241-242'
SENA = ('Livy (27.46.4) puts the consul Livius\'s camp by Sena, with Hasdrubal about 500 paces off, and the praetor\'s camp beside it (27.46.6). The point is by the names index point of Sena Gallica (PN-SENA-GALLICA); where by the town is not said. '
        'Lazenby (S226 p. 188) allows that the armies may have faced each other at the river Cesano, some 20 km from the Metaurus (PWH-70).')

U(M, 'ROM', 'The Roman armies under the consuls Livius Salinator and Claudius Nero', 'Roman army', ROM, 'Infantry', 'Army', 'Not drawn itself: its bodies are. The army of Livius, the army of the praetor Porcius, and the 7,000 picked men Nero had brought from the south.',
  'M. Livius Salinator and C. Claudius Nero, consuls', 'Not given by Livy or Polybius. Nero had brought 6,000 foot and 1,000 horse (Livy 27.43, as Sessions 8 and 9 read it); Goldsworthy (p. 242) doubts the Romans had many more than 40,000.', SRCL,
  'Livy 27.46.1-6, 27.48.1-4.', 'S227 27.46.1-6, 27.48.1-4; S199 p. 242', MX, draw=False)
U(M, 'NCAV', 'The Roman cavalry, with Nero in the pursuit', 'Roman horse', ROM, 'Cavalry', 'Brigade', 'The cavalry of all three armies (Goldsworthy p. 241). In the battle Livy has most of the horse on the left with Livius (27.48.10).', 'C. Claudius Nero, consul, in the pursuit', 'Not given.', SRCL,
  'Livy 27.48.1: Nero came up first with all the cavalry; then Porcius with the light-armed. 27.48.2: they harried the tired column from every side. 27.48.10: the greater part of the Roman foot and horse was where Livius and Hasdrubal fought.',
  'S227 27.48.1-2, 27.48.10; S199 p. 241', MX, parent='ROM')
U(M, 'PLT', 'The light-armed, with the praetor Porcius in the pursuit', 'Light-armed', ROM, 'Infantry', 'Brigade', 'Drawn behind the line in the battle: they are not mentioned again.', 'L. Porcius Licinus, praetor, in the pursuit', 'Not given.', SRCL,
  'Livy 27.48.1: after Nero and the cavalry, Porcius came up with the light-armed.', 'S227 27.48.1; S199 p. 241', MX, parent='ROM')
W_RL = ('Livy 27.48.3-4: Livius came up with all the foot, not in column but formed and armed for battle; Claudius took the right wing, Livius the left, and the praetor the centre. 27.48.8-10: the Spaniards met the Roman left; '
        'there both generals fought, and the greater part of the Roman foot and horse. Polybius 11.1.4: Livius went to meet the enemy and fought stoutly.')
U(M, 'RL', 'The Roman left wing under Livius', 'Livius (left)', ROM, 'Infantry', 'Division', None, 'M. Livius Salinator, consul (Livy 27.48.4; Polybius 11.1.4)', 'Not given.', SRC, W_RL, 'S196 11.1.4; S227 27.48.3-4, 27.48.8-10', MX, parent='ROM')
U(M, 'RC', 'The Roman centre under the praetor Porcius', 'Porcius (centre)', ROM, 'Infantry', 'Division', 'Polybius does not mention the praetor.', 'L. Porcius Licinus, praetor (Livy 27.48.4)', 'Not given.', SRCL,
  'Livy 27.48.4: the command of the centre was given to the praetor. 27.48.7: the Ligurians were in the centre behind the elephants.', 'S227 27.48.4, 27.48.7', MX, parent='ROM')
U(M, 'RR', 'The Roman right wing under Nero', 'Nero (right)', ROM, 'Infantry', 'Division', None, 'C. Claudius Nero, consul (Livy 27.48.4; Polybius 11.1.5)', 'Not given.', SRC,
  'Polybius 11.1.5: Claudius, on the right wing, could not go forward and outflank the enemy because of the difficult ground in front of him. Livy 27.48.8: the Roman right stood beyond the fighting with nothing to do; the hill in front kept it from attacking in front or in flank. '
  '27.48.12: Claudius tried in vain to lead his line up the hill. 27.48.14-15: the slaughter reached the Gauls at last.', 'S196 11.1.5-6; S227 27.48.4, 27.48.8, 27.48.12, 27.48.14-15', MX, parent='ROM')
U(M, 'ND', 'The cohorts Nero took from the right wing', 'Nero\'s cohorts', ROM, 'Infantry', 'Detachment', 'Not a body by any ancient name: the men Nero drew out of the rear of his wing. Shown from the moment he takes them out.', 'C. Claudius Nero, consul',
  'Not given: "a number of cohorts" (Livy 27.48.13).', SRC,
  'Polybius 11.1.7: he took the soldiers from the right, behind the battle, passed the left of his own line and fell on the flank of the Carthaginians by the elephants. 11.1.10: as soon as Claudius\'s men fell on the enemy from behind, the fight was no longer equal: '
  'the Iberians were attacked in front and in rear. Livy 27.48.13-14: he drew off some cohorts from the right wing, led them round behind the line and charged the enemy\'s flank, and was soon on their rear.',
  'S196 11.1.7, 11.1.10; S227 27.48.13-14; S226 p. 189', MX, parent='ROM')
U(M, 'CAR', 'Hasdrubal\'s army', 'Hasdrubal\'s army', CAR, 'Infantry', 'Army', 'Not drawn itself: its bodies are. Neither Livy nor Polybius mentions any Carthaginian cavalry in the battle (Goldsworthy p. 242).', 'Hasdrubal Barca',
  'Not given. Goldsworthy (p. 242) thinks it significantly fewer than the Romans\' 40,000. The dead are 10,000 in Polybius (11.3.3) and 56,000 in the Loeb Livy, 57,000 in the Penguin (27.49.6): PWH-59.', SRC,
  'Polybius 11.1.2-3; Livy 27.48.5-7.', 'S196 11.1.2-3, 11.3.3; S227 27.48.5-7, 27.49.6', MX, draw=False)
ORDER = 'On the night march the bodies are drawn in the order of the later line; the order of march is not in a source.'
U(M, 'HG', 'The Gauls of the left wing, on the hill', 'Gauls (left)', CAR, 'Infantry', 'Division', ORDER + ' Many had dropped out in the night and lay asleep in the fields (Livy 27.48.15).', None, 'Not given.', SRC,
  'Livy 27.48.2: Hasdrubal gave up the march and began to lay out a camp on a hill above the bank of the river. 27.48.5, 7: on the left, facing Claudius, he placed the Gauls; a jutting hill covered them. 27.48.15-16: there was least fighting there: '
  'many had slipped away in the night, and the rest were worn out. Polybius 11.3.1: the Romans killed many of the Celts asleep on their bedding, drunk.', 'S196 11.3.1; S227 27.48.2, 27.48.5, 27.48.7, 27.48.15-16; S226 p. 189', MX, parent='CAR')
U(M, 'HL', 'The Ligurians of the centre', 'Ligurians (centre)', CAR, 'Infantry', 'Division', ORDER + ' Livy alone has Ligurians in the line; Polybius names only Iberians and Celts (PWH-69).', None, 'Not given.', SRCL,
  'Livy 27.48.7: the Ligurians were placed in the centre behind the elephants; the line was deep rather than long. 27.48.10: the Ligurians, a hardy race of fighters. 27.48.14: Spaniards and Ligurians were cut down from front, flank and rear.',
  'S227 27.48.7, 27.48.10, 27.48.14; S226 p. 189', MX, parent='CAR')
U(M, 'HS', 'The Spaniards of the right wing, with Hasdrubal', 'Spaniards (right)', CAR, 'Infantry', 'Division', ORDER + ' His veterans, on whom he rested his hopes.', 'Hasdrubal Barca (Livy 27.48.6; Polybius 11.1.3 has him in the middle of the line behind the elephants)', 'Not given.', SRC,
  'Polybius 11.1.2-3: he drew up the Iberians and the Celts with him, deepened the ranks so that the whole army stood on a short front, placed himself in the middle behind the elephants and attacked the Roman left. 11.1.10-11: attacked in front and in rear, most of the Iberians were cut down where they stood. '
  '11.2.1: Hasdrubal died fighting. Livy 27.48.6: the right wing, facing Livius, he took himself with the Spaniards. 27.49.4: he spurred into a Roman cohort and fell.',
  'S196 11.1.2-3, 11.1.10-11, 11.2.1; S227 27.48.6, 27.48.8-10, 27.48.14, 27.49.3-4; S226 p. 189', MX, parent='CAR')
U(M, 'HE', 'The elephants', 'Elephants (10)', CAR, 'Elephants', 'Detachment', ORDER + ' Drawn before the centre and the inner part of the right, between Polybius (in front), Livy (the Ligurians behind them) and Lazenby (before the right of the Spaniards, p. 189): PWH-69.', None,
  'Ten (Polybius 11.1.3); fifteen in Appian, as Goldsworthy reports him (p. 242).', SRC,
  'Polybius 11.1.3: he placed the elephants, ten in number, in front. 11.1.8-9: caught between the lines and struck by javelins from both, they threw Romans and Iberians alike into disorder. 11.1.12: six fell with their drivers; four broke through the lines and were taken later, alone. '
  'Livy 27.48.5, 27.48.10-11: their first charge broke the front ranks; then they ran loose between the lines. 27.49.1-2: more were killed by their own drivers, with mallet and chisel, than by the enemy.',
  'S196 11.1.3, 11.1.8-9, 11.1.12; S227 27.48.5, 27.48.10-11, 27.49.1-2; S226 p. 189', MX, parent='CAR')

PL_M = 'On the right bank of the Metauro, about four miles above its mouth'; PL_B = 'Along the right bank of the Metauro, below the field'; PL_S = 'By Sena (modern Senigallia)'
# phase 1: the night march
for k, x, y in (('NCAV', -14.9, -5.3), ('PLT', -15.2, -5.6), ('RR', -14.6, -5.7), ('RC', -14.9, -5.95), ('RL', -15.2, -6.25)):
    P(M, k, 1, 'In the camps by Sena', PL_S, FM(x, y), SENA + ' The bodies are set side by side so each can be seen.', method='stated', csrc='named_place', prec=5000,
      wording='Livy 27.46.4-6: the consul Livius\'s camp was by Sena, and Hasdrubal about five hundred paces off; Nero entered it by night; the praetor Porcius\'s camp adjoined the consuls\'.', pages='S227 27.46.4-6')
BANK_NOTE = 'Livy has him follow the bank upstream through the river\'s bends, looking for a ford (27.47.10-11). Which stretch of the bank is not said: drawn below the adopted field.'
for k, x, y in (('HS', -0.2, 2.3), ('HE', -0.45, 3.4), ('HL', -1.0, 4.2), ('HG', -1.5, 4.7)):
    P(M, k, 1, 'Marching by night up the river bank, the guides gone, looking for a ford', PL_B, FM(x, y), BANK_NOTE, prec=3000,
      wording='Livy 27.47.8-11: he had the fires put out and marched at the first watch; one guide hid and the other swam the Metaurus; the column wandered; he ordered it to follow the bank until daylight, and made little way along the bends; '
              'the further from the sea, the higher the banks, and he found no ford.', pages='S227 27.47.8-11; S226 p. 188', callout='The guides desert. Hasdrubal follows the winding river bank in the dark and finds no ford.' if k == 'HS' else None)
# phase 2: caught
P(M, 'NCAV', 2, 'Up with the column: harrying it from every side', PL_M, ln(FM, -0.45, -0.1, 0.8), callout='Nero with the cavalry, then Porcius with the light-armed, catch the tired column.')
P(M, 'PLT', 2, 'Coming up behind the cavalry', PL_M, ln(FM, -0.95, -0.1, 0.8))
for k, x, y in (('RR', -3.4, -1.0), ('RC', -4.0, -1.3), ('RL', -4.6, -1.6)):
    P(M, k, 2, 'Coming up with Livius, formed and armed for battle', 'South-east of the field, on the way from Sena', FM(x, y), 'The way the Roman foot came is not in a source: drawn on the straight line from Sena.', prec=3000)
for k, x, y in (('HG', 0.35, 0.72), ('HL', 0.42, 0.38), ('HS', 0.48, 0.05), ('HE', 0.22, 0.38)):
    P(M, k, 2, 'Halted: beginning to lay out a camp on the hill above the river bank', 'On the high ground above the right bank', FM(x, y), 'The hill is the high ground above the bank on today\'s elevation; which hill it was is not known.')
# phase 3: the lines
P(M, 'RR', (3, 5), 'On the right, below the hill: unable to get at the Gauls', PL_M, ln(FM, -0.3, 0.22, 0.95))
P(M, 'RC', 3, 'In the centre', PL_M, ln(FM, -0.3, -0.3, 0.2))
P(M, 'RL', 3, 'On the left, facing the Spaniards', PL_M, ln(FM, -0.3, -1.1, -0.32))
P(M, 'NCAV', (3, 6), 'With the left wing', PL_M, ln(FM, -0.3, -1.5, -1.15), 'Drawn on the outer flank of the left: Livy says only that most of the horse was where Livius fought (27.48.10); Goldsworthy (pp. 241-242) reads it as the left wing.')
P(M, 'PLT', (3, 6), 'Behind the line', PL_M, ln(FM, -0.65, -0.3, 0.5), 'Drawn behind the line: the light-armed are not mentioned in the battle.')
P(M, 'HG', (3, 6), 'On the left, on the hill: hardly engaged until the end, when the slaughter reaches them', 'On the high ground above the right bank', ln(FM, 0.3, 0.25, 0.9), 'The hill is the high ground above the bank on today\'s elevation; which hill it was is not known.')
P(M, 'HL', 3, 'In the centre, behind the elephants; the line deep and short', PL_M, ln(FM, 0.3, -0.2, 0.22))
P(M, 'HS', 3, 'On the right, facing Livius', PL_M, ln(FM, 0.3, -0.9, -0.22))
P(M, 'HE', 3, 'In front of the line', PL_M, ln(FM, 0.1, -0.55, 0.15))
# phase 4: Hasdrubal attacks the Roman left
P(M, 'RL', (4, 5), 'Meeting Hasdrubal\'s attack: a hard and equal fight', PL_M, ln(FM, -0.13, -1.1, -0.32))
P(M, 'RC', (4, 5), 'Fighting the Ligurians', PL_M, ln(FM, -0.13, -0.3, 0.2))
P(M, 'HS', (4, 5), 'Attacking the Roman left', PL_M, ln(FM, 0.13, -0.9, -0.22), callout='Hasdrubal throws his Spaniards and the elephants at the Roman left. On the other wing the hill keeps Nero from the Gauls.')
P(M, 'HL', (4, 5), 'Fighting in the centre', PL_M, ln(FM, 0.13, -0.2, 0.22))
P(M, 'HE', (4, 5), 'Broken into the front ranks, then loose between the lines, hurting both sides', PL_M, ln(FM, 0.0, -0.75, -0.05), 'Drawn between the lines on the Carthaginian right, where both writers have them in the fight (Polybius 11.1.7-9; Livy 27.48.10-11).')
ME_OUT = P(M, 'ND', 4, 'Drawn out of the rear of the right wing', PL_M, ln(FM, -0.5, 0.3, 0.8), 'Drawn behind the right wing, where Nero took the men from.')
# phase 5: Nero's march round the rear
ME_FLANK = P(M, 'ND', 5, 'Led behind the whole line, round the Roman left, onto the Spaniards\' flank', PL_M, along(FM, -1.25, 0.05, 0.6), 'Drawn on the open flank of the Spaniards.',
  callout='Nero takes cohorts from his idle wing, marches them behind the whole line and falls on the Spaniards\' flank.')
# phase 6: the end
P(M, 'ND', 6, 'On the rear of the Spaniards', PL_M, ln(FM, 0.6, -0.95, -0.25))
P(M, 'RL', 6, 'Pressing the Spaniards in front', PL_M, ln(FM, 0.0, -1.0, -0.32))
P(M, 'RC', 6, 'Pressing the Ligurians in front', PL_M, ln(FM, 0.0, -0.3, 0.2))
P(M, 'RR', 6, 'Up the hill at last, among the Gauls', 'On the high ground above the right bank', ln(FM, 0.08, 0.25, 0.9), 'Livy says only that the slaughter had now reached the Gauls (27.48.14); that Nero\'s wing went up the hill is drawn.')
P(M, 'HS', 6, 'Attacked in front and rear: most cut down where they stand. Hasdrubal rides into a Roman cohort and is killed', PL_M, ln(FM, 0.28, -0.85, -0.25), callout='Attacked in front and rear, the Spaniards are cut down. Hasdrubal rides into the Roman ranks and dies fighting.')
P(M, 'HL', 6, 'Cut down with the Spaniards', PL_M, ln(FM, 0.28, -0.2, 0.2))
P(M, 'HE', 6, 'Six killed with their drivers; four break through and are taken later', PL_M, FM(0.05, -0.5), 'Drawn where they fought.')

RT(M, 'ND', 1, ME_OUT, ME_FLANK, [FM(-0.8, 0.3), FM(-0.85, -0.6), FM(-0.8, -1.7), FM(-0.3, -1.65)], 'S196; S227', 'Polybius 11.1.7: behind the battle, past the left of his own line. Livy 27.48.13-14: round behind the line.',
   'Drawn behind the Roman line and round its left. That he went behind the line is from both writers; how wide he swung is not said.')

ME_PHASES = [
    (1, 'The night march', 'Hasdrubal has learned that a second consul has joined the army facing him by Sena. In the night he marches for the Metaurus. His guides desert; he follows the winding bank upstream in the dark, looking for a ford, and finds none.',
     'Livy 27.46.4-47.11. Polybius\'s account of the march is lost. Where the armies had faced each other is argued (PWH-70).', SRCL),
    (2, 'Caught at daylight', 'Nero comes up with the cavalry, then the praetor Porcius with the light-armed, and they harry the tired column. Hasdrubal halts and begins a camp on a hill above the river bank.',
     'Livy 27.48.1-2. Which hill is not known.', SRCL),
    (3, 'The lines', 'Livius arrives with the foot in battle order. Nero takes the right, Porcius the centre, Livius the left. Hasdrubal stops work on the camp: Gauls on the hill on his left, Ligurians in the centre, his Spaniards on the right, ten elephants in front, the whole line deep and short.',
     'Livy 27.48.3-7; Polybius 11.1.2-3, who names only Iberians and Celts and puts Hasdrubal in the middle (PWH-69).', SRC),
    (4, 'Hasdrubal attacks the Roman left', 'Hasdrubal attacks Livius with the Spaniards and the elephants. The fight is hard and even; the elephants break the front ranks and then run loose between the lines. On the Roman right Nero cannot get up the hill at the Gauls.',
     'Polybius 11.1.3-6, 11.1.8-9; Livy 27.48.8-12.', SRC),
    (5, 'Nero marches round the rear', 'Nero takes cohorts from his idle right wing, leads them behind the whole Roman line and round its left, and falls on the flank of the Spaniards.',
     'Polybius 11.1.7; Livy 27.48.13-14.', SRC),
    (6, 'Hasdrubal falls', 'Attacked in front and in rear, most of the Spaniards and Ligurians are cut down where they stand. Six elephants are killed and four taken. Hasdrubal rides into the Roman ranks and dies. The Gauls, many asleep or drunk, are killed last.',
     'Polybius 11.1.10-12, 11.2.1, 11.3.1-3; Livy 27.48.14-49.9. The numbers of the dead differ very widely (PWH-59).', SRC),
]
ME_EVENTS = [
    (1, 'The night march', 'Hasdrubal breaks camp by Sena (modern Senigallia) in the night and makes for the Metaurus (modern Metauro). His guides desert and the column follows the winding bank upstream, finding no ford.', SRCL, 'Night march'),
    (2, 'Caught at daylight', 'Nero with the cavalry and Porcius with the light-armed overtake the column. Hasdrubal begins a camp on a hill above the bank.', SRCL, 'Caught'),
    (3, 'The lines', 'Livius comes up with the foot ready for battle. Nero has the Roman right, Porcius the centre, Livius the left. Hasdrubal sets his Gauls on the hill, the Ligurians in the centre and his Spaniards on the right, with ten elephants in front.', SRC, 'The lines'),
    (4, 'Hasdrubal attacks the Roman left', 'The Spaniards and the elephants attack Livius. The fight is even, and the elephants run loose between the lines. The hill keeps Nero from the Gauls.', SRC, 'The attack'),
    (5, 'Nero marches round the rear', 'Nero leads cohorts from his right wing behind the Roman line, round its left, and onto the flank and rear of the Spaniards.', SRC, 'Nero\'s move'),
    (6, 'Hasdrubal falls', 'The Spaniards are cut down and Hasdrubal dies in the Roman ranks. Polybius counts not fewer than 10,000 of his army dead and about 2,000 Romans; Livy 56,000 and 8,000.', SRC, 'The end'),
]

# ================================================================ ZAMA, 202 BCE: an illustration of a possible field
Z = 'ZAMA'
DRAWN[Z] = ('An illustration, not a located battlefield: no site of Zama is known (Goldsworthy, S199 p. 302; Lazenby, S226 p. 218). It is drawn in the plain of Draa el Metnan, south-west of El Kef, which Lazenby (p. 218) calls a plausible hypothesis '
            'and Morgan chose on 1 Dec 2026 (PWH-01): the levellest ground there on today\'s elevation. The Romans are drawn facing east because Hannibal came from the east; no source gives the facing. '
            'The order is Polybius\'s and Livy\'s; the place, the facing and every length are drawn.')
ZX = 'S227 30.32.11-35.3 (S202 pp. 654-663, as Sessions 8 and 9 recorded); S199 p. 302 and map p. 301'
ZS = 'S196; S227; S199'
U(Z, 'ROM', 'The Roman army under P. Cornelius Scipio', 'Scipio\'s army', ROM, 'Infantry', 'Army', 'Not drawn itself: its bodies are.', 'P. Cornelius Scipio, proconsul',
  'Not given by Polybius or Livy. Masinissa had brought 6,000 foot and 4,000 horse (Polybius 15.5.12; Livy 30.29.4); where his foot stood is not said. Appian\'s figures are not trusted (Goldsworthy p. 302): PWH-73.', ZS,
  'Polybius 15.5.12, 15.9.6-10; Livy 30.29.4, 30.32.11-33.3.', 'S196 15.5.12, 15.9.6-10; S227 30.29.4, 30.32.11-33.3', ZX, draw=False)
U(Z, 'LAEL', 'The Italian cavalry, on the left', 'Laelius (Italian horse)', ROM, 'Cavalry', 'Brigade', None, 'C. Laelius (Polybius 15.9.8; quaestor that year, Livy 30.33.2)', 'Not given.', ZS,
  'Polybius 15.9.8: on the left wing Gaius Laelius with the Italian horse. 15.12.5-6: as the elephants were driven off, Laelius charged the Carthaginian horse, put it to headlong flight and pursued it hard. '
  '15.14.7-8: Masinissa and Laelius came back from the pursuit at the right moment and fell on Hannibal\'s men from behind. Livy 30.33.2, 30.33.16, 30.35.1.', 'S196 15.9.8, 15.12.5-6, 15.14.7-8; S227 30.33.2, 30.33.16, 30.35.1', ZX, parent='ROM')
U(Z, 'MAS', 'The Numidian cavalry, on the right', 'Masinissa (Numidians)', ROM, 'Cavalry', 'Brigade', None, 'Masinissa (Polybius 15.9.8)', '4,000 horse had come with him (Polybius 15.5.12); Goldsworthy (p. 302) gives the right wing 4,000.', ZS,
  'Polybius 15.9.8: on the right Masinissa with all his Numidians. 15.12.2: some of the elephants turned back on the Numidians who had come to help the Carthaginians, and Masinissa quickly stripped their left wing bare. 15.12.6: he joined the pursuit. '
  '15.14.7-8: he and Laelius returned and fell on Hannibal\'s men from behind. Livy 30.33.2, 30.33.13, 30.35.1.', 'S196 15.9.8, 15.12.2, 15.12.6, 15.14.7-8; S227 30.33.2, 30.33.13, 30.35.1', ZX, parent='ROM')
U(Z, 'VEL', 'The velites, in the lanes between the maniples', 'Velites', ROM, 'Infantry', 'Brigade', 'Light troops. Drawn just ahead of the first line so they can be seen; they stood in its gaps.', None, 'Not given.', ZS,
  'Polybius 15.9.9-10: he filled the gaps between the first maniples with the companies of the velites, with orders to begin the battle and, if the elephants pressed them, to run back down the straight lanes to the rear, or aside into the spaces between the lines. '
  '15.12.3-4: the elephants fell on the velites between the lines; hurt and frightened, some ran down the lanes, which the Romans left open. Livy 30.33.3, 30.33.14-15.', 'S196 15.9.9-10, 15.12.3-4; S227 30.33.3, 30.33.14-15', ZX, parent='ROM')
U(Z, 'HAS', 'The hastati (the first line)', 'Hastati', ROM, 'Infantry', 'Division', None, None, 'Not given.', ZS,
  'Polybius 15.9.7: first the hastati, with gaps between their maniples. 15.12.8-13.2: they closed with the mercenaries and, by their order and arms, pressed forward. 15.13.7: the Carthaginians, fighting in desperation, threw the maniples of the hastati into disorder. '
  '15.14.3: Scipio recalled them from the pursuit by trumpet and set them in front of the ground of the fight, opposite the enemy\'s centre. Livy 30.32.11, 30.34.3-4, 30.34.10-11.', 'S196 15.9.7, 15.12.8-13.2, 15.13.7, 15.14.3; S227 30.32.11, 30.34.3-4, 30.34.10-11', ZX, parent='ROM')
W_PT = ('Polybius 15.9.7: behind the hastati the principes, their maniples not opposite the gaps of the first line as the Roman custom is, but straight behind the maniples in front, at a distance, because of the number of the enemy\'s elephants; last the triarii. '
        '15.13.7: when the hastati were thrown into disorder the officers of the principes, seeing it, halted their own ranks (the verb is also translated "brought up"). 15.14.4: he closed up the principes and the triarii on either wing and led them forward over the dead. '
        '15.14.5-6: when they had come level with the hastati the two lines charged; in number, spirit and arms they were alike, and the fight was long in doubt. Livy 30.32.11-33.1, 30.34.11-13.')
PG_PT = 'S196 15.9.7, 15.13.7, 15.14.4-6; S227 30.32.11-33.1, 30.34.11-13'
HALF = ' Drawn as a left half and a right half because in the last phase Scipio moved the line to both wings (Polybius 15.14.4); it was one line until then.'
U(Z, 'PRL', 'The principes (the second line), left half', 'Principes', ROM, 'Infantry', 'Division', HALF.strip(), None, 'Not given.', ZS, W_PT, PG_PT, ZX, parent='ROM')
U(Z, 'PRR', 'The principes (the second line), right half', 'Principes', ROM, 'Infantry', 'Division', HALF.strip(), None, 'Not given.', ZS, W_PT, PG_PT, ZX, parent='ROM')
U(Z, 'TRL', 'The triarii (the third line), left half', 'Triarii', ROM, 'Infantry', 'Division', HALF.strip(), None, 'Not given.', ZS, W_PT, PG_PT, ZX, parent='ROM')
U(Z, 'TRR', 'The triarii (the third line), right half', 'Triarii', ROM, 'Infantry', 'Division', HALF.strip(), None, 'Not given.', ZS, W_PT, PG_PT, ZX, parent='ROM')
U(Z, 'CAR', 'Hannibal\'s army', 'Hannibal\'s army', CAR, 'Infantry', 'Army', 'Not drawn itself: its bodies are.', 'Hannibal',
  'Not given in all. Over eighty elephants and 12,000 mercenaries in the first line (Polybius 15.11.1). Appian gives 50,000, which Goldsworthy does not trust (p. 302): PWH-73.', ZS,
  'Polybius 15.11.1-3; Livy 30.33.4-8.', 'S196 15.11.1-3; S227 30.33.4-8', ZX, draw=False)
U(Z, 'ELE', 'The elephants', 'Elephants (80)', CAR, 'Elephants', 'Detachment', 'In front of the whole army.', None, 'Over eighty (Polybius 15.11.1); eighty (Livy 30.33.4).', ZS,
  'Polybius 15.11.1: the elephants, more than eighty, in front of the whole force. 15.12.1-4: ordered to charge; at the noise of trumpets and horns some turned back on the Numidians of their own left; the rest fell on the velites, suffered much and did much harm, '
  'then fled, some down the lanes, others off to the right, driven out of the field by the javelins of the horse. Livy 30.33.4, 30.33.12-16; eleven were taken (30.35.3).', 'S196 15.11.1, 15.12.1-4; S227 30.33.4, 30.33.12-16, 30.35.3', ZX, parent='CAR', hide='yes')
U(Z, 'MER', 'The mercenaries (the first line)', 'Mercenaries (12,000)', CAR, 'Infantry', 'Division', 'Ligurians, Celts, Balearic islanders and Moors.', None, 'About 12,000 (Polybius 15.11.1).', ZS,
  'Polybius 15.11.1: behind the elephants the mercenaries, about 12,000: Ligurians, Celts, Balearic islanders, Moors. 15.13.1-4: at first their skill and daring wounded many Romans; the Carthaginians did not come up to support them; they gave way and, '
  'thinking themselves abandoned, turned on those behind them. 15.13.9-10: Hannibal would not let the survivors into his line; his men levelled their spears, and they went off to the wings and the open ground. Livy 30.33.5, 30.34.3-8.',
  'S196 15.11.1, 15.13.1-4, 15.13.9-10; S227 30.33.5, 30.34.3-8', ZX, parent='CAR', hide='yes')
U(Z, 'LIBC', 'The Libyans and Carthaginians (the second line)', 'Libyans, Carthaginians', CAR, 'Infantry', 'Division', 'Livy adds a legion of Macedonians (30.33.5), which Polybius does not have (PWH-71).', None, 'Not given.', ZS,
  'Polybius 15.11.2: behind them the native Libyans and the Carthaginians. 15.13.3: they did not come up to help the mercenaries. 15.13.5-8: attacked by their own mercenaries and by the Romans at once, they fought in desperation and killed many of both, '
  'and threw the hastati into disorder; most of them and of the mercenaries were cut down there. Livy 30.33.5, 30.34.5-8.', 'S196 15.11.2, 15.13.3, 15.13.5-8; S227 30.33.5, 30.34.5-8', ZX, parent='CAR', hide='yes')
U(Z, 'VET', 'The army from Italy (the third line)', 'Hannibal\'s veterans', CAR, 'Infantry', 'Division', 'Livy calls them Italians, most of them Bruttians (30.33.6): PWH-71.', 'Hannibal', 'Not given. Polybius says they were about equal in number to the Romans who met them (15.14.6).', ZS,
  'Polybius 15.11.2: last of all those who had come with him from Italy, more than a stade behind the rest. 15.12.7: they stayed where they were while the other lines advanced. 15.13.9: he kept the fugitives out of their ranks with levelled spears. '
  '15.14.5-9: the lines met; the fight was long in doubt, until the cavalry fell on them from behind; most were cut down in their ranks, and few of those who fled escaped, the ground being level. Livy 30.33.6-7, 30.34.12-35.2.',
  'S196 15.11.2, 15.12.7, 15.13.9, 15.14.5-9; S227 30.33.6-7, 30.34.12-35.2', ZX, parent='CAR')
U(Z, 'CCAV', 'The Carthaginian cavalry, on the right', 'Carthaginian horse', CAR, 'Cavalry', 'Brigade', None, None, 'Not given.', ZS,
  'Polybius 15.11.3: he covered the wings with the horse, the Carthaginians on the right. 15.12.5: Laelius charged them as the elephants fled and drove them in headlong flight. Livy 30.33.8, 30.33.15-16, who has the elephants themselves put them to flight.',
  'S196 15.11.3, 15.12.5; S227 30.33.8, 30.33.15-16', ZX, parent='CAR', hide='yes')
U(Z, 'NUM', 'The Numidian allies, on the left', 'Numidian horse', CAR, 'Cavalry', 'Brigade', None, None, 'Not given.', ZS,
  'Polybius 15.11.3: the Numidian allies on the left wing. 15.12.1-2: the Numidian horse of both sides had been skirmishing for some time; some elephants turned back on them, and Masinissa stripped the left wing bare. Livy 30.33.8, 30.33.13.',
  'S196 15.11.3, 15.12.1-2; S227 30.33.8, 30.33.13', ZX, parent='CAR', hide='yes')

PL_Z = 'The plain of Draa el Metnan, south-west of El Kef (an illustration: the field is not known)'
IY = (-1.2, 1.2); LY = (-2.0, -1.25); RY = (1.25, 2.0)
DEPTH = 'The lines are drawn about 250 m apart so each can be seen; Polybius gives a distance only for Hannibal\'s third line, more than a stade (about 185 m) behind the second.'
# phase 1: the armies form
P(Z, 'LAEL', (1, 2), 'On the left wing', PL_Z, ln(FZ, -0.35, *LY))
P(Z, 'MAS', 1, 'On the right wing, skirmishing with the Numidians opposite', PL_Z, ln(FZ, -0.35, *RY))
P(Z, 'VEL', (1, 2), 'In the lanes between the maniples of the first line; they meet the elephants', PL_Z, ln(FZ, -0.2, *IY))
P(Z, 'HAS', (1, 3), 'The first line, with lanes between its maniples', PL_Z, ln(FZ, -0.35, *IY), DEPTH, callout='Scipio sets his maniples one behind another, not chequered, leaving straight lanes through the army for the elephants.')
for k, x, y0, y1 in (('PRL', -0.6, -1.2, 0), ('PRR', -0.6, 0, 1.2), ('TRL', -0.85, -1.2, 0), ('TRR', -0.85, 0, 1.2)):
    P(Z, k, (1, 3), 'Straight behind the maniples in front, not covering the gaps', PL_Z, ln(FZ, x, y0, y1), DEPTH)
P(Z, 'ELE', 1, 'In front of the whole army', PL_Z, ln(FZ, 0.2, *IY))
P(Z, 'MER', (1, 3), 'The first line', PL_Z, ln(FZ, 0.45, *IY), DEPTH)
P(Z, 'LIBC', (1, 3), 'The second line', PL_Z, ln(FZ, 0.7, *IY), DEPTH)
P(Z, 'VET', (1, 5), 'The third line, more than a stade behind: it stands fast while the others advance', PL_Z, ln(FZ, 1.15, *IY), DEPTH)
P(Z, 'CCAV', (1, 2), 'On the right wing', PL_Z, ln(FZ, 0.45, *LY))
P(Z, 'NUM', 1, 'On the left wing, skirmishing with Masinissa\'s Numidians', PL_Z, ln(FZ, 0.45, *RY))
# phase 2: the elephants
P(Z, 'ELE', 2, 'Charging; at the blast of the trumpets some turn back on their own left', PL_Z, ln(FZ, -0.08, *IY), callout='Hannibal sends in more than eighty elephants. The trumpets turn some of them back onto his own Numidians.')
P(Z, 'MAS', 2, 'Charging the Numidians as the elephants throw them into disorder', PL_Z, ln(FZ, 0.5, *RY))
P(Z, 'NUM', 2, 'Thrown into disorder by their own elephants and driven off by Masinissa', 'East of the field', ln(FZ, 1.35, 1.5, 2.2), 'Which way they fled is not said.')
# phase 3: the lanes; Laelius
P(Z, 'ELE', 3, 'Driven down the lanes and off the field by the javelins', PL_Z, ln(FZ, -0.75, -1.0, 1.0), 'Drawn passing through the Roman lines by the lanes; others fled off to the right (Polybius 15.12.4).')
P(Z, 'VEL', (3, 7), 'Withdrawn behind the army', PL_Z, ln(FZ, -1.1, -1.0, 1.0), 'Drawn behind the triarii: Polybius\'s orders sent them to the rear by the lanes (15.9.10).')
P(Z, 'LAEL', 3, 'Charging the Carthaginian horse and driving it from the field', PL_Z, ln(FZ, 0.6, *LY), callout='Laelius and Masinissa drive both wings of Hannibal\'s cavalry from the field and ride off after them.')
P(Z, 'CCAV', 3, 'In headlong flight', 'East of the field', ln(FZ, 1.4, -2.3, -1.6), 'Which way they fled is not said.')
P(Z, 'MAS', 3, 'Pursuing', 'East of the field', FZ(1.9, 2.1), 'Which way the pursuit went is not said.')
for k, y in (('LAEL', -2.5), ('MAS', 2.5)):
    P(Z, k, (4, 6), 'Away in pursuit of the routed cavalry', 'Off the field to the east', FZ(3.6, y), 'How far and which way the pursuit went is not said: Livy says a considerable distance (30.35.1). Drawn east of the field, the way Hannibal\'s army had come.', prec=3000)
# phase 4: the foot closes
P(Z, 'HAS', 4, 'Closing with the mercenaries, sword to sword, and pressing forward', PL_Z, ln(FZ, 0.05, *IY))
for k, x, y0, y1 in (('PRL', -0.2, -1.2, 0), ('PRR', -0.2, 0, 1.2), ('TRL', -0.45, -1.2, 0), ('TRR', -0.45, 0, 1.2)):
    P(Z, k, (4, 5), 'Following close and cheering the first line on; the principes stand when the hastati are disordered', PL_Z, ln(FZ, x, y0, y1))
P(Z, 'MER', 4, 'Fighting the hastati; unsupported', PL_Z, ln(FZ, 0.3, *IY))
P(Z, 'LIBC', 4, 'Not coming up to support the mercenaries', PL_Z, ln(FZ, 0.68, *IY))
# phase 5: the first two lines break
P(Z, 'MER', 5, 'Giving way, and turning on the Carthaginians behind them', PL_Z, ln(FZ, 0.5, -1.1, 1.1), callout='The mercenaries give way and turn on the Carthaginians behind them. Hannibal\'s veterans level their spears to keep the fugitives out.')
P(Z, 'LIBC', 5, 'Fighting their own mercenaries and the Romans at once; most are cut down', PL_Z, ln(FZ, 0.7, *IY))
P(Z, 'HAS', 5, 'Thrown into disorder by the Carthaginians\' charge, then cutting them down', PL_Z, ln(FZ, 0.35, *IY))
# phase 6: one line
ONE = 'That the principes stood next to the hastati and the triarii outside them is drawn: Polybius says only that both were closed up on either wing (15.14.4): PWH-72.'
P(Z, 'HAS', (6, 7), 'Recalled by trumpet and re-formed beyond the ground of the fight, opposite the enemy\'s centre', PL_Z, ln(FZ, 0.55, -0.5, 0.5), callout='Scipio halts, clears the wounded and forms one line: hastati in the middle, principes and triarii on both wings.')
P(Z, 'PRL', (6, 7), 'Brought up level with the hastati, on the left', PL_Z, ln(FZ, 0.55, -1.0, -0.5), ONE)
P(Z, 'PRR', (6, 7), 'Brought up level with the hastati, on the right', PL_Z, ln(FZ, 0.55, 0.5, 1.0), ONE)
P(Z, 'TRL', (6, 7), 'Brought up level with the hastati, on the far left', PL_Z, ln(FZ, 0.55, -1.5, -1.0), ONE)
P(Z, 'TRR', (6, 7), 'Brought up level with the hastati, on the far right', PL_Z, ln(FZ, 0.55, 1.0, 1.5), ONE)
P(Z, 'VET', (6, 7), 'Meeting the single Roman line: a long and equal fight, until the cavalry strikes from behind', PL_Z, ln(FZ, 0.85, -1.5, 1.5))
# phase 7: the cavalry returns
P(Z, 'LAEL', 7, 'Back from the pursuit: onto the rear of Hannibal\'s veterans', PL_Z, ln(FZ, 1.2, -1.4, -0.05), callout='Laelius and Masinissa return from the pursuit and fall on the rear of Hannibal\'s veterans.')
P(Z, 'MAS', 7, 'Back from the pursuit: onto the rear of Hannibal\'s veterans', PL_Z, ln(FZ, 1.2, 0.05, 1.4))

ZA_PHASES = [
    (1, 'Dawn: the armies form', 'Scipio forms his three lines with the maniples one behind another, leaving lanes, and fills the gaps of the first line with velites; Laelius has the Italian horse on the left, Masinissa the Numidians on the right. '
        'Hannibal puts more than eighty elephants in front, then twelve thousand mercenaries, then the Libyans and Carthaginians, and more than a stade behind them the army he brought from Italy; Carthaginian horse on his right, Numidians on his left.',
     'Polybius 15.9.2, 15.9.6-10, 15.11.1-3; Livy 30.32.11-33.8. The field is not known: this sheet is an illustration (PWH-01).', ZS),
    (2, 'The elephants', 'After the Numidian horse of both sides have skirmished, Hannibal orders the elephants to charge. Frightened by the trumpets, some turn back on the Numidians of his own left, and Masinissa charges and drives that wing away.',
     'Polybius 15.12.1-2; Livy 30.33.12-13.', ZS),
    (3, 'The lanes; the cavalry leaves the field', 'The other elephants fall on the velites, are hurt, and run down the lanes or off to the flank. Laelius charges the Carthaginian horse and routs it. Both Roman wings ride off in pursuit.',
     'Polybius 15.12.3-6; Livy 30.33.14-16, who has the elephants themselves rout the Carthaginian horse (PWH-71).', ZS),
    (4, 'The foot closes', 'The lines of foot advance, all but Hannibal\'s veterans, who stand fast. The hastati meet the mercenaries; the Romans, better ordered and armed, gain ground. The Carthaginians of the second line do not support the first.',
     'Polybius 15.12.7-13.3; Livy 30.34.1-5.', ZS),
    (5, 'The first two lines break', 'The mercenaries give way and turn on the Carthaginians behind them, who fight both them and the Romans and throw the hastati into disorder before most are cut down. Hannibal\'s veterans level their spears and force the survivors out to the wings.',
     'Polybius 15.13.4-10; Livy 30.34.6-8.', ZS),
    (6, 'One line against the veterans', 'The ground between is covered with the dead. Scipio has the wounded carried back, recalls the hastati by trumpet and brings the principes and triarii up on both wings. The two lines meet, alike in number and arms, and the fight is long in doubt.',
     'Polybius 15.14.1-6; Livy 30.34.9-13. Which line stood outside the other on the wings is not said (PWH-72).', ZS),
    (7, 'The cavalry returns', 'Masinissa and Laelius come back from the pursuit and fall on the rear of Hannibal\'s line. Most of his men are cut down in their ranks. Hannibal escapes to Hadrumetum.',
     'Polybius 15.14.7-9; Livy 30.35.1-4.', ZS),
]
ZA_EVENTS = [
    (1, 'The armies form', 'Scipio forms three lines with straight lanes between the maniples and cavalry on both wings. Hannibal forms three lines too, his veterans from Italy well behind, with more than eighty elephants in front. No one knows where this plain was: the map shows one possible field.', ZS, 'The lines'),
    (2, 'The elephants', 'The elephants charge. Some, frightened by the trumpets, turn back on Hannibal\'s own Numidians, and Masinissa drives that wing from the field.', ZS, 'Elephants'),
    (3, 'The lanes', 'The rest of the elephants are driven down the lanes between the maniples or off to the flank. Laelius routs the Carthaginian horse. The Roman cavalry rides away in pursuit.', ZS, 'The lanes'),
    (4, 'The foot closes', 'The hastati meet Hannibal\'s mercenaries and gain ground. His second line hangs back; his veterans stand fast.', ZS, 'First line'),
    (5, 'The first two lines break', 'The mercenaries turn on the Carthaginians behind them. Both lines are broken, and the veterans keep the fugitives out with levelled spears.', ZS, 'Two lines break'),
    (6, 'One line against the veterans', 'Scipio re-forms in a single line, hastati in the middle and principes and triarii on the wings, and meets Hannibal\'s veterans. The fight is even.', ZS, 'One line'),
    (7, 'The cavalry returns', 'Laelius and Masinissa return and strike the veterans from behind. Polybius counts over 20,000 of Hannibal\'s army dead and nearly as many taken, and over 1,500 Romans dead. Carthage sues for peace.', ZS, 'The end'),
]
