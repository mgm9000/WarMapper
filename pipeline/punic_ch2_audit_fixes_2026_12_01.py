"""1 Dec 2026: the Opus audit of the Chapter 2 battle rows (the Trebia, Cannae, the Metaurus, Zama), its clear fixes, and the elephants.

  python3 pipeline/punic_ch2_audit_fixes_2026_12_01.py && python3 tools/export_battles.py && python3 tools/build.py

Morgan, 1 Dec 2026: "Do an audit in Opus" and "Where are the elephants?". Two Opus reviewers read every position row of Sessions 10 and 11
against Polybius (the Greek for section numbers), Livy (the Loeb Latin), Lazenby, Goldsworthy, Walbank's commentary on Book 3, O'Connell,
the Hoyos Companion and Appian (claude/punic-wars-session10-11-audit.md). This script makes what they classed as clear errors: a wrong
section or page, a claim that is not in the passage cited, a slip of fact. It raises no rating and moves no body of troops. Where the
reviewers found two readings of a source presented as one, the text now gives both and a hypothesis row records them; which to follow is
Morgan's. Run again it does nothing.

The elephants. At Zama more than eighty elephants were one unit drawn as one small box. They are now three groups across the front, each
doing what Polybius and Livy say some of them did (15.12.1-4; 30.33.13-16): the left turns back on Hannibal's own Numidians, the middle
runs down the lanes, the right is driven onto the Carthaginian horse. That the groups were thirds is drawn, and the rows say so. The
elephant itself is now drawn as an elephant (app/player.js); `symbols.elephants` = left turns the animals to face the Romans at Zama.
"""
import os, sys
import openpyxl

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import punic_ch2_common_2026_12_01 as K
ROOT = os.path.dirname(HERE); FOLDER = os.path.join(ROOT, 'data', 'WarMapper battle data')
WAR = os.path.join(FOLDER, 'Punic Wars.xlsx'); SHARED = os.path.join(FOLDER, 'Sources and notes.xlsx')
FZ, ln = K.FZ, K.ln

# ---------------------------------------------------------------- the time basis of each battle's rows (was: "No hour is in any source read")
TIME = {
    'TREBIA': 'No hour of the day is in any source read; Polybius gives only first light for the Numidians\' ride (3.71.10). The row is placed by phase, in the order Polybius and Livy tell it (SR-45).',
    'CANNAE': 'No hour of the day is in any source read; Polybius gives only sunrise for the army\'s leaving camp (3.113.1). The row is placed by phase, in the order Polybius and Livy tell it (SR-45).',
    'METAURUS': 'Livy gives one time of day: it was midday when the killing was at its height (27.48.17). Otherwise no hour is in any source read, and the row is placed by phase, in the order Livy and Polybius tell it (SR-45).',
    'ZAMA': 'Polybius has both armies led out at daybreak (15.9.2). No other time of day is in any source read, so the row is placed by phase, in the order Polybius and Livy tell it (SR-45).',
}

# ---------------------------------------------------------------- text replacements: (old, new), made wherever the old text stands in the war workbook
REPL = [
    # ---- the Trebia
    ('Both consular armies; Scipio, wounded at the Ticinus, stayed in camp (Polybius 3.70.2).',
     'Both consular armies; Scipio, wounded at the Ticinus, was unwell and left the command to Sempronius (Polybius 3.70.2; Lazenby p. 56); Livy has him lead the camp\'s garrison to Placentia after the battle (21.56.9; Lazenby p. 57).'),
    ('3.73.6: the light troops were taken back through the gaps and the heavy infantry met. Livy 21.54.6.',
     '3.73.6: the Carthaginians took their own skirmishers back through the gaps as the heavy infantry met; the Roman javelin men presumably fell back the same way (Lazenby p. 57; Goldsworthy p. 179). Livy 21.54.6.'),
    ('S196 3.72.2, 3.73.1-3, 3.73.6; S227 21.54.6', 'S196 3.72.2, 3.73.1-3, 3.73.6; S227 21.54.6; S226 p. 57'),
    ('Livy 21.55.2, 21.55.6, 21.55.9 (the Baliares sent to the wings).',
     'Livy 21.55.2 (the Baliares in front), 21.55.4 (withdrawn and sent to the wings), 21.55.6 (their missiles on the Roman horse), 21.55.9 (their missiles on the Roman flanks).'),
    ('S227 21.55.2, 21.55.5-6, 21.55.9; S226 p. 57', 'S227 21.55.2, 21.55.4-6, 21.55.9; S226 p. 57'),
    ('Wading the river breast-deep, in sleet, unfed', 'Wading the river breast-deep on a snowy day, unfed'),
    ('S227 21.54-55 (S202 pp. 80-81)', 'S227 21.54-55 (S202 pp. 80-82)'),
    ('S227 21.55-56 (S202 pp. 81-82)', 'S227 21.55-56 (S202 pp. 81-83)'),
    ('Hannibal\'s camp is set about 40 stades from the Roman camp (Polybius 3.68.7) and the line about 8 stades in front of it (3.72.8),',
     'Hannibal\'s camp is drawn about 9 km from the Roman camp, where Polybius gives about 40 stades, some 7 km (3.68.7; Lazenby p. 54), and the line about 8 stades in front of it (3.72.8),'),
    ('Lazenby (S226 p. 54) suggests Sarturano, a little to the south-west.', 'Lazenby (S226 p. 54) suggests a site possibly near Sarturano.'),
    ('Half the cavalry is drawn on each wing. Livy puts the Gallic auxiliaries, the Cenomani, on the far left (21.56.1).',
     'Half the cavalry is drawn on each wing. Livy has the elephants driven to the far left against the Gallic auxiliaries, the Cenomani (21.56.1); whose left is not said, and Hannibal\'s left faced the Roman right.'),
    ('Livy puts the Cenomani, Gallic auxiliaries, on the far left, where the elephants were turned on them (21.56.1).',
     'Livy has the elephants driven to the far left against the Cenomani, Gallic auxiliaries (21.56.1); whose left is not said, and Hannibal\'s left faced the Roman right, so they may have stood on the other wing.'),
    ('Polybius has the ten thousand cut off from their camp by the river (3.74.5) and go straight to Placentia.',
     'Polybius has the ten thousand cut off from their camp by the river (3.74.5) and withdraw in a body to Placentia (3.74.6); Livy has them take the straight way (21.56.3).'),
    ('c) A Roman camp west of the river and a battle east of it: the reading Livy\'s night crossing on rafts would need (21.56.8). Not argued in a book read.',
     'c) A Roman camp west of the river and a battle east of it: the reading Livy\'s night crossing on rafts needs (21.56.8). Walbank (S225 p. 399) says Livy clearly puts the battle on the right bank; Lazenby\'s notes 10 and 14 (S226 p. 288) give the argument, '
     'that the ten thousand broke out toward Placentia, and reject it; Fronda in the Companion (S201 p. 243) simply states the eastern bank.'),
    ('b) The east (right) bank: the reading that follows Livy, who has the garrison of the camp and the unarmed survivors cross the Trebia on rafts in the night to reach Placentia (21.56.8). No modern book read argues it.',
     'b) The east (right) bank: the reading that follows Livy, who has the garrison of the camp and the unarmed survivors cross the Trebia on rafts in the night to reach Placentia (21.56.8). Walbank (S225 p. 399) says Livy clearly places the battle there; '
     'Fronda in the Companion (S201 p. 243) states the eastern bank. Walbank, Kromayer as he reports him, Lazenby (S226 p. 288, notes 10 and 14) and Goldsworthy keep the west bank.'),
    # ---- Cannae
    ('3.114.1: armed with picked Roman arms taken in the earlier battles.', '3.114.1: armed with picked Roman arms from the spoils of the previous battle (Livy 22.46.4: partly the Trebia, mostly Trasimene).'),
    ('of whom 10,000 foot were left in the larger camp (3.117.8).', 'of whom 10,000 foot were left in Aemilius\'s own camp (3.117.8), taken to be the larger (Lazenby p. 79; Goldsworthy p. 206).'),
    ('One body, as Polybius gives it. Servilius (with Atilius in Polybius, Minucius in Livy) commanded the centre, Paullus the right and Varro the left of the whole line (PWH-68).',
     'One body, as Polybius gives it. Servilius commanded the centre: with "Marcus" (Atilius) in Polybius (3.114.6), alone in Livy (22.45.8), who had sent Atilius back to Rome (22.40.6); Lazenby (p. 80) and Walbank (pp. 442, 446) think Polybius confused Atilius '
     'with M. Minucius, killed in the battle (Livy 22.49.16). Paullus had the right and Varro the left of the whole line (PWH-68).'),
    ('Polybius 3.116.6-8; Livy 22.48.5-6, who has Hasdrubal commanding on that wing and five hundred Numidians feign desertion.',
     'Polybius 3.116.6-8; Livy 22.48.1-6: five hundred Numidians feign desertion (1-4); Hasdrubal, commanding on that wing, sends the Numidians after the fugitives and the Spanish and Gallic horse to help the Africans (5-6).'),
    ('c) Lazenby (S226 p. 80): each legion more likely had its own allied cohorts beside it; he follows Polybius for the commanders and notes that Livy had sent Atilius back to Rome (22.40.6).',
     'c) Lazenby (S226 p. 80): each legion more likely had its own allied cohorts beside it; Polybius probably confused M. Atilius, whom Livy has sent back to Rome (22.40.6) and who lived to be censor (Lazenby p. 85), with M. Minucius, killed in the battle (Livy 22.49.16), '
     'who may have led Atilius\'s troops in the centre. Walbank (S225 pp. 442, 446-447) takes Polybius\'s "Marcus" the same way.'),
    ('Polybius counts about 70,000 Roman dead and 10,000 taken in the camp;', 'Polybius counts about 70,000 Roman dead and some 10,000 taken who had not fought in the battle, most of them in the camp;'),
    ('Roman dead about 70,000, 10,000 taken in the camp,', 'Roman dead about 70,000, some 10,000 taken who had not fought in the battle, most of them in the camp (3.117.3, 3.117.11-12),'),
    ('Livy\'s lower figures are the ones most modern books prefer (not checked in a book read here).', 'Lazenby (S226 p. 84) and Goldsworthy (S199 p. 213) prefer Livy\'s lower figures.'),
    ('No source gives a place on the ground: the order is Polybius\'s, the place and the lengths are drawn.',
     'The place drawn is about 1.5 km downstream of the "probable site" on Goldsworthy\'s map, and Goldsworthy (pp. 204-205) and O\'Connell (S200 p. 149) rest the Roman left on the high ground of Cannae itself, facing nearer south-west: PWH-75. '
     'No source gives a place on the ground: the order is Polybius\'s, the place and the lengths are drawn.'),
    # ---- the Metaurus
    ('27.48.14: Spaniards and Ligurians were cut down from front, flank and rear.', '27.48.15: Spaniards and Ligurians were cut down from front, flank and rear.'),
    ('S227 27.48.7, 27.48.10, 27.48.14; S226 p. 189', 'S227 27.48.7, 27.48.10, 27.48.15; S226 p. 189'),
    ('27.48.14-15: the slaughter reached the Gauls at last.', '27.48.15: the slaughter had now reached the Gauls.'),
    ('S227 27.48.4, 27.48.8, 27.48.12, 27.48.14-15', 'S227 27.48.4, 27.48.8, 27.48.12, 27.48.15'),
    ('Livy says only that the slaughter had now reached the Gauls (27.48.14); that Nero\'s wing went up the hill is drawn.',
     'Livy says only that the slaughter had now reached the Gauls (27.48.15); that Nero\'s wing went up the hill is drawn (Goldsworthy, p. 242, has the Gauls driven from their hill).'),
    ('27.48.15-16: there was least fighting there: many had slipped away in the night, and the rest were worn out.',
     '27.48.15-16: the slaughter reached the Gauls last; there was least fighting there, for many had slipped away in the night and lay asleep in the fields, and the rest were worn out.'),
    ('Many had dropped out in the night and lay asleep in the fields (Livy 27.48.15).', 'Many had dropped out in the night and lay asleep in the fields (Livy 27.48.16).'),
    ('S227 27.48.6, 27.48.8-10, 27.48.14, 27.49.3-4', 'S227 27.48.6, 27.48.8-10, 27.48.14-15, 27.49.3-4'),
    ('(Goldsworthy, S199 p. 242, his map\'s title;', '(Goldsworthy, S199 p. 238, the heading of his section on the battle;'),
    ('A camp by Sena puts a long night march before the river; Lazenby (p. 188) notes the men had some twenty kilometres to go before they reached it.',
     'Either camp puts a long night march before the river: Lazenby (p. 188) reckons some twenty kilometres from the Cesano to the Metaurus.'),
    ('Hasdrubal has learned that a second consul has joined the army facing him by Sena.', 'Hasdrubal, hearing the trumpet sound twice in the consul\'s camp, has guessed that a second consul has joined the army facing him by Sena.'),
    ('fifteen in Appian, as Goldsworthy reports him (p. 242).', 'fifteen in Appian (Hann. 52; Goldsworthy p. 242).'),
    ('Livy\'s is the fuller order and does not contradict Polybius on where the fight was. The elephants are drawn between the two readings and the row says so.',
     'Livy\'s is the fuller order and does not contradict Polybius on where the fight was. The elephants are drawn between the two readings and the row says so; as drawn, Nero\'s attack on the flank does not fall "by the elephants" as Polybius has it (11.1.7), '
     'which reading c) would give: Morgan to choose.'),
    # ---- Zama
    ('Livy 30.33.8, 30.33.1', 'Livy 30.33.7, 30.33.1'), ('S227 30.33.8, 30.33.1', 'S227 30.33.7, 30.33.1'),
    ('Livy 30.33.6-7, 30.34.12-35.2.', 'Livy 30.33.6, 30.34.12-35.2.'), ('S227 30.33.6-7, 30.34.12-35.2', 'S227 30.33.6, 30.34.12-35.2'),
    ('Livy 30.32.11-33.8. The field is not known', 'Livy 30.32.11-33.7. The field is not known'),
    ('15.13.7: when the hastati were thrown into disorder', '15.13.3: the lines behind followed the hastati and cheered them on. 15.13.7: when the hastati were thrown into disorder'),
    ('S196 15.9.7, 15.13.7, 15.14.4-6', 'S196 15.9.7, 15.13.3, 15.13.7, 15.14.4-6'),
    ('Closing with the mercenaries, sword to sword, and pressing forward', 'Closing with the mercenaries hand to hand, man against man, and pressing forward'),
    ('Following close and cheering the first line on; the principes stand when the hastati are disordered',
     'Following close and cheering the first line on; when the hastati are disordered the principes halt (Lazenby p. 224) or are fed into the fight (Goldsworthy p. 306): PWH-74'),
    ('Thrown into disorder by the Carthaginians\' charge, then cutting them down',
     'Thrown into disorder by the Carthaginians\' desperate fight (Polybius 15.13.6-7; Livy has them disordered crossing the heaps of dead, 30.34.10), then cutting them down'),
    ('(S202 pp. 654-663, as Sessions 8 and 9 recorded)', '(S202 pp. 660-663)'),
    ('Appian\'s figures are not trusted (Goldsworthy p. 302): PWH-73.', 'Appian\'s figures need caution: Goldsworthy (p. 302) finds his account of the battle generally unconvincing, while Lazenby (p. 221) thinks his Roman figure may be right: PWH-73.'),
    ('Appian gives 50,000, which Goldsworthy does not trust (p. 302): PWH-73.', 'Appian gives 50,000; Goldsworthy (p. 302) finds his account of the battle generally unconvincing: PWH-73.'),
    ('c) Numbers: Appian gives Hannibal 50,000 and Scipio 23,000 foot and 1,500 horse besides Masinissa\'s men, which Goldsworthy does not trust (S199 p. 302); Polybius gives only',
     'c) Numbers: Appian (Lib. 40-41) gives Hannibal 50,000 and Scipio 23,000 foot and 1,500 horse besides Masinissa\'s men. Lazenby (S226 p. 221) thinks the Roman figure may be right and reckons Hannibal at about 36,000 foot and 4,000 horse; '
     'Goldsworthy (S199 p. 302) says Appian must be used with caution, and the Companion (S201 p. 336) that his totals are generally discounted. Polybius gives only'),
    ('c) Livy 30.34.5-8 has the second line shut its ranks against the fleeing first; Polybius has the mercenaries attack it and gives the levelled spears to the third line (15.13.9).',
     'c) Both writers have the fleeing mercenaries attack the second line (Polybius 15.13.4-6; Livy 30.34.6-7). Livy has the second line itself close its ranks and push them out to the wings (30.34.8); Polybius has Hannibal\'s veterans keep them out with levelled spears (15.13.9-10).'),
    ('more than a stade (about 185 m) behind the second.', 'more than a stade (about 180 m) behind the second.'),
    # ---- smaller points of accuracy from the audit's suggestions
    ('Livy 21.56.2 (the centre, of Gallic auxiliaries, broken through).', 'Livy 21.56.2 (through the middle of the African line, where Gallic auxiliaries strengthened it).'),
    ('Which watercourse is not known: the place is drawn.',
     'Which watercourse is not known: Kromayer suggested the Rio Colomba or the Rio Gerosa (Walbank, S225 p. 404) and Goldsworthy (p. 177) puts it south of the Roman line; the place is drawn.'),
    ('Drawn north down the west bank and over the lower Trebbia to Placentia. Not from a source: where they crossed the river again is not said (PWH-63).',
     'Drawn north down the west bank and over the lower Trebbia to Placentia, as Lazenby (p. 57) and Goldsworthy (p. 180) reconstruct it; Walbank (S225 p. 407) supposes a bridge near where the Trebia meets the Po. No ancient source gives the way (PWH-63).'),
    ('over the lower Trebbia: no source gives it, and Livy', 'over the lower Trebbia, as Lazenby (p. 57) and Goldsworthy (p. 180) reconstruct it: no ancient source gives it, and Livy'),
    ('forms on the right bank of the Aufidus (modern Ofanto) facing south', 'forms on the right bank of the Aufidus (modern Ofanto; the bank as drawn, PWH-04) facing south'),
    ("O'Connell (S200 pp. 143-144, as Session 3 read him)", "O'Connell (S200 pp. 143-144, 148-149)"),
    ('The Gauls, many asleep or drunk, are killed last.',
     'The slaughter reaches the Gauls last, where there is least fighting (Livy); more are killed drunk in their beds when the camp is plundered after the battle (Polybius).'),
    ('Polybius 11.3.1: the Romans killed many of the Celts asleep on their bedding, drunk.', 'Polybius 11.3.1: after the victory, plundering the camp, the Romans killed many of the Celts asleep on their bedding, drunk.'),
    ('(Livy 27.43, as Sessions 8 and 9 read it)', '(Livy 27.43.11; Goldsworthy p. 240)'),
    ('Goldsworthy (pp. 241-242) reads it as the left wing.', 'Goldsworthy (pp. 241-242) thinks Livy seems to imply this, and that Nero may have kept some horse on the right.'),
    ("led them round behind the line and charged the enemy's flank,", "led them round behind the line and charged the enemy's right flank,"),
    ('Masinissa had brought 6,000 foot and 4,000 horse (Polybius 15.5.12; Livy 30.29.4);',
     'Masinissa had brought 6,000 foot and 4,000 horse (Polybius 15.5.12 as printed; Livy 30.29.4; the manuscripts of Polybius have 6,000 horse: Lazenby p. 219);'),
    # ---- the mark in the playbacks' own words
    ('and a box with an arched back and trunk is elephants.', 'and the elephants are drawn as elephants.'),
]
# the Sources and notes workbook
SREPL = [('the Metaurus pp. 241-242 (and its date in the map title)', 'the Metaurus p. 238 (its date, in the heading of his section on the battle) and pp. 241-242')]

SOURCE = {'source_id': 'S225', 'title': 'A Historical Commentary on Polybius, vol. I: Commentary on Books I-VI', 'author': 'F. W. Walbank', 'date': '1957', 'type': 'Modern scholarly secondary',
          'citation': 'F. W. Walbank, A Historical Commentary on Polybius, vol. I (Oxford: Clarendon Press, 1957)', 'page verified?': 'yes (1 Dec 2026, the Opus audit): printed page = PDF page - 20', 'url': None,
          'rights': 'In copyright: cite by page, facts only; never host or copy. Morgan\'s copy came from a shadow library: never in the repository or the Project.',
          'notes': 'Supplied by Morgan on 1 Dec 2026 (the id was proposed that day in claude/punic-wars-ch1-realignment.md). Read by the Opus audit for Polybius 3.68-74 and 3.107-117: pp. 399-407 (the Trebia: the bank, the camps) and pp. 435-448 (Cannae: the commanders, the prisoners). '
                   'Volume II, on Books 7 to 18 (the Metaurus and Zama), has not been supplied.',
          'used_for': 'the Trebia, Cannae (Punic Wars, the Opus audit of Sessions 10 and 11)', 'kind': 'book', 'war': 'PUN', 'rights_status': 'in copyright', 'may_host': 'no: cite', 'rights_checked': K.TODAY, 'site': None,
          'local_copy': None, 'page_offset': -20, 'part_of': None}

HIST = 'The Opus audit of 1 Dec 2026: written from its findings.'
def Hy(hid, battle, qn, a, b, c, ev_for, ev_against, adopted, because, rows, srcs, nxt):
    return dict(hypothesis_id=hid, battle_id=battle, question=qn, reading_a=a, reading_b=b, reading_c=c, evidence_for=ev_for, evidence_against=ev_against, adopted_reading=adopted, adopted_because=because, confidence='low',
                status='Proposed', decided_by='Claude (session default); Morgan to confirm', decided_on=K.TODAY, reviewed_on=K.TODAY, rows=rows, source_ids=srcs, next_step=nxt, history=HIST)
HYP = [
    Hy('PWH-74', 'ZAMA', 'Zama: what the principes did when the hastati were thrown into disorder (Polybius 15.13.7)',
       'a) Their officers halted them and kept them out of the confusion (Lazenby, S226 p. 224, who thinks some may have been drawn in all the same).',
       'b) Some of them were fed into the fight and renewed the push (Goldsworthy, S199 p. 306); the Companion has hastati and principes together beat the mercenaries (S201 p. 337).', None,
       'The Greek verb can be read either way, and the translations differ (Paton: brought up; Shuckburgh: caused their lines to advance).', 'Polybius goes on to have Scipio recall the hastati and bring the principes and triarii up level with them (15.14.3-4), which fits a line not yet engaged.',
       'a) Halted: the principes stay behind the hastati until the last phase.', 'The reading that needs no move the sources do not describe; the row gives both.', 'PW-ZA26 to PW-ZA29', 'S196; S199; S201; S226', 'Morgan to choose.'),
    Hy('PWH-75', 'CANNAE', 'Cannae: where on the right bank the lines stood, and which way they faced',
       'a) North-east of the hill, about 4 km from it, facing due south with the Roman right on today\'s river: as drawn, from Polybius 3.113.2-3 (facing south, the right on the river) fitted to the river as it runs now.',
       'b) Close under the hill of Cannae, the Roman left resting on its high ground and the line facing nearer south-west (Goldsworthy, S199 pp. 204-205 and the "probable site" on his map p. 201; O\'Connell, S200 p. 149). '
       'It needs the river of 216 BCE to have run further north than today\'s, as Goldsworthy\'s map draws it.', None,
       'Lazenby (S226 p. 79): not upstream of Cannae; the hill gives the best view of the field, toward the sea. Today\'s river runs only about 1.5 km north of the hill, too little for the armies if they stood there on today\'s ground.',
       'The drawn place is about 1.5 km downstream of Goldsworthy\'s "probable site", by the audit\'s measurement of his map. Reading b) is two modern books\' reading; a) is this session\'s fitting.',
       'a) As drawn.', 'The bank is decided (PWH-04); the place on it is not. Drawn where the armies fit between today\'s river and the high ground. Morgan to choose whether to redraw under the hill, with the old river drawn as a conjecture.', 'PW-CN01 to PW-CN36', 'S196; S199; S200; S226',
       'Morgan to choose: keep, or redraw under the hill of Cannae.'),
]

SENA_ROWS = ['PW-ME0%d' % i for i in range(1, 6)]
SENA_APPIAN = ' Appian, Hann. 52: the consuls joined their forces and camped opposite Hasdrubal near the town of Sena.'
HYP_ADD = {'PWH-70': ('evidence_for', ' Appian (Hann. 52) also has the consuls camp opposite Hasdrubal near the town of Sena.')}
HYP_SRC = {'PWH-06': ['S201', 'S225'], 'PWH-63': ['S201', 'S225'], 'PWH-67': ['S199'], 'PWH-68': ['S225'], 'PWH-73': ['S201'], 'PWH-04': ['S200'], 'PWH-70': ['S203']}
HYP_NEXT = {'PWH-06': 'Read by the Opus audit: Walbank (p. 399) and the Companion (p. 243) are now on the row. Morgan to confirm that the west bank stands.',
            'PWH-67': 'Read by the Opus audit: Lazenby p. 84 and Goldsworthy p. 213 prefer Livy\'s figures. Morgan to say which the texts should lead with.',
            'PWH-71': 'Read by the Opus audit: Lazenby (p. 222) leaves the Macedonians out; Goldsworthy (p. 302) says they are usually rejected because Polybius does not mention them.'}

# ---------------------------------------------------------------- Zama: the elephants in three groups
ELE_NOTE = ('One of three groups the elephants are drawn in. The groups are a drawing: Polybius says some turned back on the Numidians, the rest fell on the velites, and of those some ran down the lanes and others fled to the right (15.12.2-4); '
            'Livy that it was chiefly those of the left wing that turned back (30.33.13).')
ELE_UNITS = [('PW-ZA-ELL', 'The elephants of the left'), ('PW-ZA-ELR', 'The elephants of the right')]
THIRDS = 'That the elephants were in three groups, a third each, is drawn so that what Polybius says some of them did can be seen.'
# pos_id -> (unit, phase from, phase to, activity, geometry, extra basis, callout)
ELE_ROWS = [
    ('PW-ZA09', 'PW-ZA-ELE', 1, 1, 'In front of the centre of the army', ln(FZ, 0.2, -0.4, 0.4), THIRDS, None),
    ('PW-ZA15', 'PW-ZA-ELE', 2, 2, 'Charging the velites in the Roman centre', ln(FZ, -0.08, -0.4, 0.4), THIRDS, 'Hannibal sends in more than eighty elephants. The trumpets turn those of his left back onto his own Numidians.'),
    ('PW-ZA18', 'PW-ZA-ELE', 3, 3, 'Driven down the lanes between the maniples and out behind the Roman army', ln(FZ, -0.75, -0.35, 0.35), THIRDS + ' Drawn passing through the Roman lines by the lanes (Polybius 15.12.4).', None),
    ('PW-ZA43', 'PW-ZA-ELL', 1, 1, 'In front of the left of the army', ln(FZ, 0.2, 0.4, 1.2), THIRDS, None),
    ('PW-ZA44', 'PW-ZA-ELL', 2, 2, 'Frightened by the trumpets and horns, turned back on the Numidians of their own left', ln(FZ, 0.5, 1.2, 1.9),
     THIRDS + ' Polybius says some turned back on the Numidians (15.12.2); Livy that it was chiefly on the left wing (30.33.13). Drawn onto the Numidians\' place.', None),
    ('PW-ZA45', 'PW-ZA-ELR', 1, 1, 'In front of the right of the army', ln(FZ, 0.2, -1.2, -0.4), THIRDS, None),
    ('PW-ZA46', 'PW-ZA-ELR', 2, 2, 'Charging the velites on the Roman left', ln(FZ, -0.08, -1.2, -0.4), THIRDS, None),
    ('PW-ZA47', 'PW-ZA-ELR', 3, 3, 'Fled to the right and driven out of the battle by the javelins of the horse', ln(FZ, 0.6, -1.9, -1.3),
     THIRDS + ' Polybius: others fled to the right and were driven off the field by the cavalry\'s javelins (15.12.4). Livy (30.33.16) and Goldsworthy (p. 304) send them onto the Carthaginian horse of Hannibal\'s own right, where they are drawn.', None),
]
EVENT_ADD = {'PWE-ZA1': ['PW-ZA43', 'PW-ZA45'], 'PWE-ZA2': ['PW-ZA44', 'PW-ZA46'], 'PWE-ZA3': ['PW-ZA47']}


def header(ws): return [c.value for c in ws[1]]
def last_row(ws):
    r = ws.max_row
    while r > 1 and ws.cell(r, 1).value in (None, ''): r -= 1
    return r
def add(ws, row):
    h = header(ws); r = last_row(ws) + 1
    for k in row: assert k in h, '%s: no column %r' % (ws.title, k)
    for c, name in enumerate(h, 1):
        if row.get(name) is not None: ws.cell(r, c, row[name])
    return r


def main():
    wb = openpyxl.load_workbook(WAR)
    if any(r[0].value == 'PWH-74' for r in wb['Hypotheses'].iter_rows(min_row=2)): print('the audit fixes are already in the workbook: nothing done'); return
    hits = [0] * len(REPL)
    for ws in wb:
        for row in ws.iter_rows(min_row=2):
            for c in row:
                if isinstance(c.value, str) and not c.value.startswith('='):
                    v = c.value
                    for i, (old, new) in enumerate(REPL):
                        if old in v: v = v.replace(old, new); hits[i] += 1
                    if v != c.value: c.value = v
    missed = [REPL[i][0][:70] for i, n in enumerate(hits) if not n]
    assert not missed, 'not found:\n' + '\n'.join(missed)
    # the time basis, battle by battle
    ws = wb['Positions']; h = header(ws); n_time = 0
    for row in ws.iter_rows(min_row=2):
        b = row[h.index('battle_id')].value
        if b in TIME: row[h.index('time_basis')].value = TIME[b]; n_time += 1
    # Sena: Appian is a second source for the camps (the five rows rated stated, low, on Livy 27.46.4)
    n_sena = 0
    for row in ws.iter_rows(min_row=2):
        if row[0].value in SENA_ROWS:
            w, pg, ids = row[h.index('source_wording')], row[h.index('source_pages')], row[h.index('source_ids')]
            assert 'Appian' not in w.value; w.value += SENA_APPIAN; pg.value += '; S203 Hann. 52'; ids.value += '; S203'; n_sena += 1
    assert n_sena == len(SENA_ROWS)
    # Zama: the elephants
    U = wb['Units']; uh = header(U); base = next(r for r in U.iter_rows(min_row=2) if r[0].value == 'PW-ZA-ELE'); bu = {k: c.value for k, c in zip(uh, base)}
    base[uh.index('unit_name')].value = 'The elephants of the centre'; base[uh.index('map_label')].value = 'Elephants'; base[uh.index('notes')].value = ELE_NOTE
    A = wb['Assignments']; ah = header(A); ba = next({k: c for k, c in zip(ah, r)} for r in A.iter_rows(min_row=2) if r[ah.index('unit_id')].value == 'PW-ZA-ELE')
    ba['strength / equipment'].value = 'Over eighty in all (Polybius 15.11.1); eighty (Livy 30.33.4). The share of each group is not given.'
    n = 0
    for name in os.listdir(FOLDER):
        if name.endswith('.xlsx') and not name.startswith('~') and name != os.path.basename(SHARED):
            o = openpyxl.load_workbook(os.path.join(FOLDER, name), read_only=True)
            n = max([n] + [int(r[0][1:]) for r in o['Assignments'].iter_rows(min_row=2, values_only=True) if r and r[0]])
    for uid, name in ELE_UNITS:
        add(U, dict(bu, unit_id=uid, unit_name=name, map_label='Elephants', notes=ELE_NOTE))
        n += 1; add(A, dict({k: c.value for k, c in ba.items()}, assign_id='A%03d' % n, unit_id=uid))
    P = wb['Positions']; ph = header(P); rows = {r[0].value: r for r in P.iter_rows(min_row=2)}; tmpl = {k: c.value for k, c in zip(ph, rows['PW-ZA09'])}
    drawn = tmpl['coordinate_basis'].split(' The order is Polybius')[0] + ' The order is Polybius\'s and Livy\'s; the place, the facing and every length are drawn.'
    for pid, uid, p0, p1, act, (a, b), extra, callout in ELE_ROWS:
        vals = dict(unit_id=uid, activity=act, lat=a[0], lon=a[1], line_end_lat=b[0], line_end_lon=b[1], coordinate_basis=drawn + ' ' + extra, phase_from='PH-PW-ZA%d' % p0, phase_to='PH-PW-ZA%d' % p1, callout=callout)
        if pid in rows:
            for k, v in vals.items(): rows[pid][ph.index(k)].value = v
        else:
            r = last_row(P) + 1
            add(P, dict(tmpl, pos_id=pid, **vals, unit_name='=INDEX(Units!$B:$B,MATCH(D%d,Units!$A:$A,0))' % r, side='=INDEX(Units!$D:$D,MATCH(D%d,Units!$A:$A,0))' % r,
                        map_link='=IF(O%d="","",HYPERLINK("https://www.openstreetmap.org/?mlat="&O%d&"&mlon="&P%d&"#map=13/"&O%d&"/"&P%d,"Open map"))' % (r, r, r, r, r)))
    T = wb['Tracks']
    add(T, dict(playback_id='zama', track_id='PW-ZA-ELL', unit_id='PW-ZA-ELL', rows='PW-ZA43; PW-ZA44', hide_after_last_row='yes'))
    add(T, dict(playback_id='zama', track_id='PW-ZA-ELR', unit_id='PW-ZA-ELR', rows='PW-ZA45; PW-ZA46; PW-ZA47', hide_after_last_row='yes'))
    E = wb['Events']; eh = header(E)
    for row in E.iter_rows(min_row=2):
        if row[0].value in EVENT_ADD: c = row[eh.index('pos_ids')]; c.value = c.value + '; ' + '; '.join(EVENT_ADD[row[0].value])
    add(wb['Playback settings'], {'playback_id': 'zama', 'setting': 'symbols.elephants', 'value': 'left', 'what it does': 'Which way the elephants face on this battle\'s map (right unless set)',
                                  'why': 'The audit of 1 Dec 2026 (Claude; Morgan to confirm): at Zama the Romans are drawn to the west, so Hannibal\'s elephants face left, toward them.'})
    for hrow in HYP: add(wb['Hypotheses'], hrow)
    H = wb['Hypotheses']; hh = header(H)
    for row in H.iter_rows(min_row=2):
        extra = HYP_SRC.get(row[0].value)
        if extra:
            c = row[hh.index('source_ids')]; have = [x.strip() for x in (c.value or '').split(';') if x.strip()]
            c.value = '; '.join(sorted(set(have) | set(extra), key=lambda x: int(x[1:])))
        if row[0].value in HYP_ADD: k, t = HYP_ADD[row[0].value]; row[hh.index(k)].value = (row[hh.index(k)].value or '') + t
        if row[0].value in HYP_NEXT: row[hh.index('next_step')].value = HYP_NEXT[row[0].value]; row[hh.index('reviewed_on')].value = K.TODAY
    # Sources and notes
    sh = openpyxl.load_workbook(SHARED); S = sh['Sources']; sn = [0] * len(SREPL)
    assert not any(r[0].value == 'S225' for r in S.iter_rows(min_row=2)); add(S, SOURCE)
    for row in S.iter_rows(min_row=2):
        for c in row:
            if isinstance(c.value, str):
                for i, (old, new) in enumerate(SREPL):
                    if old in c.value: c.value = c.value.replace(old, new); sn[i] += 1
    assert all(sn), 'a source note was not found'
    rm = sh['Read me']; rm.insert_rows(1, 2)
    rm.cell(1, 1, 'What changed on 1 December 2026, later: the Opus audit of the four land battles of the Second Punic War, and the elephants')
    rm.cell(2, 1, 'Punic Wars.xlsx: %d texts corrected in %d cells from the audit\'s clear findings (wrong sections and pages, claims not in the passage cited); the time basis of all %d rows reworded battle by battle; '
                  'hypotheses PWH-74 (the principes at Zama) and PWH-75 (where on the right bank at Cannae); Zama\'s elephants drawn as three groups (units PW-ZA-ELL and PW-ZA-ELR, rows PW-ZA43 to PW-ZA47). No rating was raised and no other body moved. '
                  'Source S225 (Walbank, Commentary I). Written by pipeline/punic_ch2_audit_fixes_2026_12_01.py; the findings are in claude/punic-wars-session10-11-audit.md.' % (len(REPL), sum(hits), n_time))
    wb.save(WAR); sh.save(SHARED)
    print('audit fixes: %d replacements in %d cells; time basis on %d rows; 2 hypotheses; Zama elephants in three groups (5 new rows, 2 new units)' % (len(REPL), sum(hits), n_time))


if __name__ == '__main__':
    main()
