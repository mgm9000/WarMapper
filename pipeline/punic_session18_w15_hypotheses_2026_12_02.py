"""2 Dec 2026, Session 18 (Sonnet), P-1 task W-15: the 25 Proposed hypotheses checked against Lazenby and Goldsworthy (Morgan's D-08 rule).

Books read from Morgan's copies: Lazenby, The First Punic War (1996) and Hannibal's War (1978); Goldsworthy, The Punic Wars. Page numbers are the printed ones.
Lazenby wrote nothing on the Third War, so the siege rows rest on Goldsworthy alone.

  Decided (both books agree, or Goldsworthy alone for the Third War): PWH-21, 27, 42, 43, 59, 64, 65, 72, 86, 88, 89, 92
  Left Proposed, pages added to next_step (only one book speaks, or neither): PWH-16, 40, 44, 70, 84, 85, 90, 93, 95, 97
  Left Proposed, for Morgan or P-2 (the books would move a drawn position or change a unit's numbers): PWH-36, 68, 96

Only the Hypotheses sheet of Punic Wars.xlsx is touched. Safe to run again.
Run: python3 pipeline/punic_session18_w15_hypotheses_2026_12_02.py, then python3 tools/export_battles.py
"""
import os
import openpyxl

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PW = os.path.join(ROOT, 'data', 'WarMapper battle data', 'Punic Wars.xlsx')
TAG = 'Session 18 (Sonnet), 2 Dec 2026'

wb = openpyxl.load_workbook(PW)
ws = wb['Hypotheses']
col = {c.value: i + 1 for i, c in enumerate(ws[1]) if c.value}
rows = {ws.cell(r, col['hypothesis_id']).value: r for r in range(2, ws.max_row + 1)}


def get(pid, c):
    return ws.cell(rows[pid], col[c]).value or ''


def put(pid, c, v):
    ws.cell(rows[pid], col[c]).value = v


def add(pid, c, text, marker):
    """Append text to a cell once (marker is a phrase that is in text)."""
    v = get(pid, c)
    if marker not in v:
        put(pid, c, (v + ' ' if v else '') + text)


def decide(pid, finding, third_war=False):
    assert get(pid, 'status') in ('Proposed', 'Decided'), pid
    who = ('D-08: Goldsworthy alone (Lazenby wrote nothing on the Third War).' if third_war
           else 'D-08: Lazenby and Goldsworthy.')
    add(pid, 'history', '%s: %s %s' % (TAG, who, finding), 'D-08')
    put(pid, 'status', 'Decided')
    put(pid, 'decided_by', 'Morgan')
    put(pid, 'decided_on', '2026-12-02')
    put(pid, 'reviewed_on', '2026-12-02')


def pages(pid, text):
    add(pid, 'next_step', 'W-15 (2 Dec 2026): ' + text, 'W-15')


# ---------------------------------------------------------------- decided: both books agree
decide('PWH-21', "Both keep Polybius's 130 Carthaginian ships over Diodorus's 200 (Lazenby p. 70; Goldsworthy p. 107); neither gives a Roman number (Lazenby p. 70 can only reckon one).")
decide('PWH-27', "Both treat Polybius's fleet totals as the figures on record and doubt them without replacing them (Lazenby pp. 83-86 would put the Roman fleet nearer 230; Goldsworthy p. 111 says doubting gives no better number); neither gives a squadron number.")
decide('PWH-42', "Neither gives a drawn-up order beyond one Roman line facing the enemy; Goldsworthy (p. 108) calls the two-line idea plausible but unprovable, so the single drawn line stands.")
decide('PWH-43', "Goldsworthy (p. 124) has the strong west wind on 10 March, turning easterly during the battle, as the phase text says; Lazenby agrees on the west wind.")
decide('PWH-59', "Both give Polybius's figures for the dead with Livy's beside them, as the texts do.")
decide('PWH-64', "Both put the elephants in front of the wings of the foot, as drawn.")
decide('PWH-65', "Both give Polybius's numbers with Livy's beside them, as the texts do.")
decide('PWH-72', "Lazenby (p. 225) has the hastati in the middle and the principes and triarii closed up on either wing, almost certainly half of each to each side; Goldsworthy (p. 306) has the hastati in the middle and the other two lines on either flank. Neither says which line stood outside, so the row still says the order is drawn.")

# ---------------------------------------------------------------- decided: Goldsworthy alone (Third War)
decide('PWH-86', "Goldsworthy (p. 349): the Carthaginians cut a new channel connecting the military harbour with the sea, in secret and at night; no place on the ground.", third_war=True)
decide('PWH-88', "Goldsworthy (p. 350): one battle, three days after the fleet came out, close to the shore, ending at the quay at nightfall.", third_war=True)
decide('PWH-89', "Goldsworthy (pp. 348-349): the army camped outside Carthage, Hasdrubal about 5 stades away; Scipio then moved forward onto the isthmus and dug the rectangle of ditches over twenty days. He locates neither camp.", third_war=True)
decide('PWH-92', "Goldsworthy (p. 352) reads the six days differently from the sheet: the street fighting comes first, uncounted; the six days are the clearing of the burned houses into three roads to the Byrsa; the surrender comes the next day. The count of days to the surrender is the same, so only the text of reading a) is affected (no event or position moves).", third_war=True)
add('PWH-92', 'adopted_because', "Goldsworthy (S199 p. 352) puts Appian's six days on the clearing of the burned streets and the fighting before them; the surrender is on the day after in both.", 'Goldsworthy (S199 p. 352)')

# ---------------------------------------------------------------- left Proposed: pages for next_step
pages('PWH-16', "Neither book mentions the seabed survey and neither gives a site. Lazenby, The First Punic War pp. 155-156; Goldsworthy pp. 124-125 (the Marsala wrecks, p. 125).")
pages('PWH-40', "Only Lazenby speaks (The First Punic War pp. 87 and 96); Goldsworthy p. 112 has the two consuls in the first two squadrons at the apex of the wedge; read it against the question of which squadron stood on which side.")
pages('PWH-44', "Lazenby p. 155 names Aegusa; Goldsworthy p. 124 says only 'another of the islands'; neither addresses the finds north-west of Levanzo.")
pages('PWH-70', "Only Lazenby speaks on the site (Hannibal's War pp. 183, 187-188); Goldsworthy pp. 240-241 gives the 500 paces and no place.")
pages('PWH-84', "Goldsworthy pp. 348-349: two night parties on two widely separated stretches of wall, an empty tower, a gate opened, Scipio in with 4,000 men; no place given, so the site (a) or Le Bohec's landing (b) is not settled by him.")
pages('PWH-85', "Goldsworthy p. 349 says only that the mole ran across the channel towards the narrow harbour entrance; the sketch map is on p. 342. Look at the map again before deciding.")
pages('PWH-90', "Goldsworthy p. 351 gives no figures for Nepheris (he has the camp stormed in the months after the brick wall, autumn 147).")
pages('PWH-93', "Goldsworthy pp. 353-354 calls the salt story a late invention (reading c) and is silent on the curse and on Macrobius.")
pages('PWH-95', "Goldsworthy p. 351 gives no route for Scipio to Nepheris.")
pages('PWH-97', "Goldsworthy p. 347 'early 147', p. 349 the twenty days of the lines, p. 351 the brick wall finished at the beginning of autumn 147; he gives no season for the mole or the sea battle.")

# ---------------------------------------------------------------- left Proposed: for Morgan / P-2
pages('PWH-36', "For P-2: both books give about 250 Carthaginian ships (Diodorus's figure); the sheet shows no Carthaginian total on the map (A343 says Diodorus's 250 in the record only). Day and losses agree with the sheet. Showing 250 would change a unit's numbers.")
pages('PWH-68', "For Morgan: the books disagree with each other. Lazenby (Hannibal's War pp. 80, 82, 85) keeps Polybius's four Roman commanders and has Hasdrubal left, Hanno (probably) leading the Numidians on the right; Goldsworthy (pp. 205, 207) names only Servilius Geminus for the Roman centre and has Maharbal, on Livy, with the Numidians.")
pages('PWH-96', "For P-2: Goldsworthy (p. 352) puts the Agora next to the civil (rectangular) harbour and has the Romans reach it from the naval harbour; the sheet draws the forum just north of the round harbour. A drawn position would move.")

wb.save(PW)
print('done')
