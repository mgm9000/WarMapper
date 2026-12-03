"""3 Dec 2026: the fixes from the Opus audit of Lake Trasimene's rows (P-6; Morgan, 3 Dec 2026: "Yes, do an Opus Audit").
The audit's report is claude/punic-wars-session22-audit-outcome.md in the Project. Safe to run twice: every change finds its row by id and
is skipped when it is already made.

  python3 pipeline/punic_p6_audit_fixes_2026_12_03.py
  python3 tools/export_battles.py && python3 tools/build.py

What it does (the audit's numbers):
  A1   phase 3 and PW-TS13 no longer say the Romans had seen Hannibal's camp the evening before (no cited source says so)
  A2   PW-TS14: the mist lay thicker on the low ground than on the hills (Livy 22.4.6)
  A3, A4, B2   PWH-110 rewritten: a single column is LONGER than the shore (Goldsworthy p. 187; Kromayer), and Kromayer's col. 20 rejects
       an attack in three columns at Sanguineto, not a march in three columns
  A5, B5   PWH-109: Goldsworthy's arrangement is in his text (p. 187) as well as his map; Kromayer's waiting position added
  A6   Hannibal's strength: Lazenby's "well over 60,000" (p. 65) given beside Kromayer's 50,000
  A7   Kromayer's column numbers (col. 20; cols. 19-20)
  A8   the hidden bodies are no longer said to lie "behind the crest as seen from the track": on today's bare ground most of them can be seen
  A9   the night routes of the Celts and the cavalry no longer cite Livy 22.4.3, which speaks of the light troops
  A10  the label of Hannibal's camp moved onto the rise (it sat 95 m below it, on the far side)
  A11  the closing bridge: the praetor's announcement comes before the news of Centenius, not after
  A12  the consul: Lazenby says where he probably died, not where he rode
  B1   a new hypothesis, PWH-111: when and how the ambush was laid (Lazenby against Goldsworthy); Proposed, for Morgan
  B4   the cavalry's note gains Lazenby's Map 6
  C1, C2, C4, C5, C6, C7, C9, C10, C13, C14   smaller points of accuracy (the audit note lists them); C4 moves the three Roman camp rows
       about 400 m east, off the slope of Monte Gualandro and onto the flat by the lake

No rating changes: all 32 positions stay `inferred`, `low`. Three positions move (PW-TS01 to 03, the camp) and two labels.
"""
import os, sys
import openpyxl

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import punic_p6_trasimene_rows_2026_12_03 as R      # S(s, off): the same shore track the rows were placed on

ROOT = os.path.dirname(HERE); FOLDER = os.path.join(ROOT, 'data', 'WarMapper battle data')
WAR = os.path.join(FOLDER, 'Punic Wars.xlsx')
AUDIT = 'the Opus audit, 3 Dec 2026'
done = []; skipped = []


def header(ws): return [c.value for c in ws[1]]
def rows(ws, where):
    h = header(ws); out = [r for r in ws.iter_rows(min_row=2) if r[0].value is not None and where(dict(zip(h, [c.value for c in r])))]
    assert out, '%s: no row found' % ws.title
    return h, out


def sub(ws, where, col, old, new, tag):
    """Replace `old` by `new` in column `col` of every row `where` picks. Already made: skipped. Neither text there: stop."""
    h, rs = rows(ws, where)
    for r in rs:
        c = r[h.index(col)]; v = c.value or ''
        if old in v: c.value = v.replace(old, new); done.append('%s %s %s (%s)' % (ws.title, r[0].value, col, tag))
        elif new in v: skipped.append('%s %s %s' % (ws.title, r[0].value, col))
        else: raise AssertionError('%s %s %s: neither the old nor the new text is there (%s)' % (ws.title, r[0].value, col, tag))


def put(ws, where, col, value, tag):
    h, rs = rows(ws, where)
    for r in rs:
        c = r[h.index(col)]
        if c.value == value: skipped.append('%s %s %s' % (ws.title, r[0].value, col))
        else: c.value = value; done.append('%s %s %s (%s)' % (ws.title, r[0].value, col, tag))


def append(ws, where, col, text, tag):
    h, rs = rows(ws, where)
    for r in rs:
        c = r[h.index(col)]; v = c.value or ''
        if text.strip() in v: skipped.append('%s %s %s' % (ws.title, r[0].value, col))
        else: c.value = v + text; done.append('%s %s %s (%s)' % (ws.title, r[0].value, col, tag))


def main():
    wb = openpyxl.load_workbook(WAR)
    PH, POS, UN, AS, RT, EV, HY, GP, ST, SM, LB = (wb[n] for n in ('Phases', 'Positions', 'Units', 'Assignments', 'Routes', 'Events', 'Hypotheses', 'Gaps', 'Playback settings', 'Summaries', 'Labels'))
    ph = lambda n: (lambda d: d['phase_id'] == 'PH-PW-TS%d' % n)
    pos = lambda *ids: (lambda d: d['pos_id'] in ['PW-TS%02d' % i for i in ids])
    unit = lambda k: (lambda d: d['unit_id'] == 'PW-TS-' + k)
    hyp = lambda i: (lambda d: d['hypothesis_id'] == i)
    setting = lambda s: (lambda d: d['playback_id'] == 'trasimene' and d['setting'] == s)

    # ---- A1, A2, C6, C7: what the Romans saw, the mist, the scouting
    sub(PH, ph(3), 'text', 'toward the camp it saw the evening before.', 'toward Hannibal\'s camp at the far end.', 'A1')
    append(PH, ph(3), 'basis', ' Goldsworthy (p. 187) thinks Flaminius could perhaps see the camp at dawn; no source cited here has the Romans see it the evening before.', 'A1')
    sub(POS, pos(13), 'activity', 'toward the camp seen the evening before', 'toward Hannibal\'s camp at the far end of the shore', 'A1')
    sub(POS, pos(14), 'activity', 'On the march along the shore, the hills above hidden in mist', 'On the march along the shore, in mist lying thicker on the low ground than on the hills', 'A2')
    sub(POS, pos(2), 'callout', 'Flaminius reaches the lake at sunset and camps. He sends out no scouts.', 'Flaminius reaches the lake at sunset and camps.', 'C6')
    sub(POS, pos(13), 'callout', 'At first light, in thick mist off the lake, the column marches into the narrows.', 'At first light, in thick mist off the lake and without scouting ahead, the column marches into the narrows.', 'C6')
    sub(PH, ph(5), 'text', 'climb out of the mist onto the hills.', 'climb onto the hills, still in mist.', 'C7')
    sub(EV, lambda d: d['event_id'] == 'PWE-TS5', 'summary', 'Livy 22.5-6.4, 22.6.8', 'Livy 22.5.1-6.4, 22.6.8', 'C14')

    # ---- A7, A8: the hidden bodies (PW-TS09 to 12)
    sub(POS, pos(9, 10, 11, 12), 'coordinate_basis',
        'Set on today\'s high ground beside the shore track, behind its crest as seen from the track: the hills are read from the elevation tiles. Kromayer keeps the ambush about a kilometre from the track '
        '(Schlachten-Atlas, S239 col. 19). Which hills, and how far back, no source says.',
        'Set on today\'s high ground 0.7 to 0.9 km from the shore track, read from the elevation tiles. On today\'s bare ground most of it can be seen from the track (%s: a sight-line test on the same tiles): '
        'Kromayer, who keeps the ambush about a kilometre from the track, relies on folds in the ground and probably woods (Schlachten-Atlas, S239 col. 20). Which hills, and how far back, no source says.' % AUDIT, 'A7, A8')
    # ---- C4: the Roman camp rows, off the slope and onto the flat by the lake
    h = header(POS)
    for n, s in ((1, 2.3), (2, 2.7), (3, 3.1)):
        la, lo = R.S(s, 0.2)
        put(POS, pos(n), 'lat', la, 'C4'); put(POS, pos(n), 'lon', lo, 'C4')
    append(POS, pos(1, 2, 3), 'coordinate_basis', ' Moved about 400 m east on 3 Dec 2026 (%s): the first points lay on the slope of Monte Gualandro, about 60 m above the lake.' % AUDIT, 'C4')
    sub(POS, pos(32), 'place_description', 'On the high ground south of Montecolognola', 'On the high ground south-west of Montecolognola', 'C5')

    # ---- A12, B4, A7: unit notes
    sub(UN, unit('RMAIN'), 'notes', 'That the consul rode with it is Lazenby\'s reading (p. 64: probably killed in the valley); Polybius and Livy do not say where in the column he was.',
        'Lazenby (p. 64) thinks the consul was probably killed in the valley, where this body is drawn; where in the column he rode is not said by Polybius or Livy.', 'A12')
    sub(UN, unit('CAV'), 'notes', 'between Passignano and Torricella (S239 col. 19).',
        'between Passignano and Torricella (S239 cols. 19-20). Lazenby\'s Map 6 prints the cavalry, with a question mark, on the hills just east of Passignano, though his text (p. 63) has it near the passage west of the town.', 'A7, B4')
    # ---- A6, C2: strengths
    sub(AS, unit('CAR'), 'strength / equipment', '(Schlachten-Atlas, Röm. Abt. col. 19); Goldsworthy (p. 185)',
        '(Schlachten-Atlas, Röm. Abt. col. 19); Lazenby (p. 65) has well over 60,000, more than twice Flaminius\'s army; Goldsworthy (p. 185)', 'A6')
    sub(AS, unit('LIB'), 'strength / equipment', 'when Hannibal came down into Italy (3.56.4).',
        'when Hannibal came down into Italy (3.56.4), the light troops included; Kromayer puts the heavy foot here at about 12,000 (Antike Schlachtfelder III.1 p. 156, as the Opus audit read it).', 'C2')
    sub(ST, setting('about.4'), 'value', 'Hannibal\'s numbers are not given; Kromayer reckoned about 50,000.',
        'Hannibal\'s numbers are not given by the ancient writers; Kromayer reckoned about 50,000 and Lazenby well over 60,000.', 'A6')
    sub(ST, setting('about.3'), 'value', 'J. F. Lazenby and Adrian Goldsworthy both put it there, after Johannes Kromayer, and F. W. Walbank agrees;',
        'J. F. Lazenby and Adrian Goldsworthy both put it there. It is the site Johannes Kromayer argued for in 1912, which F. W. Walbank adopts;', 'C10')

    # ---- A9: the night routes
    night = lambda d: d['route_id'] in ('RPW-TS4', 'RPW-TS5')
    sub(RT, night, 'source_wording', ' Livy 22.4.3: the light-armed led round behind the mountains.', '', 'A9')
    put(RT, night, 'source_ids', 'S196; S199', 'A9')
    sub(RT, night, 'notes', 'Drawn behind the crest of the hills above the shore, as read from the elevation tiles.', 'Drawn over the hills inland of the shore, as read from the elevation tiles.', 'A8')

    # ---- A10, C4: labels
    lab = lambda t: (lambda d: d['playback_id'] == 'trasimene' and d['text'] == t)
    put(LB, lab('Hannibal\'s camp (possible site)'), 'lat', 43.1549, 'A10'); put(LB, lab('Hannibal\'s camp (possible site)'), 'lon', 12.2020, 'A10')
    la, lo = R.S(2.7, 0.7)
    put(LB, lab('Roman camp (possible site)'), 'lat', la, 'C4'); put(LB, lab('Roman camp (possible site)'), 'lon', lo, 'C4')

    # ---- A11: the bridge
    put(SM, lambda d: d['playback_id'] == 'trasimene' and d['kind'] == 'end', 'bridge',
        'At Rome the praetor tells the crowd, "We have been beaten in a great battle". Three days later comes word that Maharbal has destroyed four thousand cavalry that the other consul, Servilius, had sent ahead '
        'under Gaius Centenius, and Fabius Maximus is made dictator. Hannibal does not march on Rome: he crosses Umbria and Picenum and reaches the Adriatic on the tenth day (Polybius 3.85.7-86.9; Livy 22.7.6-8.6). '
        'The next section, Fabius, the Falernian plain and the road to Cannae, is not built yet. Next: back to the Punic Wars course page.', 'A11')

    # ---- the hypotheses
    append(HY, hyp('PWH-05'), 'reading_a', ' This is the view Walbank lists as (b), with Henderson, Kahrstedt and Oehler (p. 415).', 'C1')
    append(HY, hyp('PWH-05'), 'reading_b', ' These are the views Walbank lists as (c), with Ashby hesitant, and (d).', 'C1')
    append(HY, hyp('PWH-05'), 'reading_c', ' The first of these is the view Walbank lists as (a).', 'C1')
    sub(HY, hyp('PWH-109'), 'evidence_against', 'Goldsworthy does not argue the point; his map draws it.', 'Goldsworthy states his arrangement in his text (p. 187) and draws it on his map (p. 186), without arguing it.', 'A5')
    sub(HY, hyp('PWH-109'), 'adopted_because', 'Goldsworthy\'s text leaves it open and only his map differs.',
        'Goldsworthy\'s text (p. 187) and map (p. 186) put the heavy foot on the flank near the camp and, probably, the light troops across the exit, without arguing it. Kromayer has the heavy foot wait along the hill '
        'north of the pass and fight across the head of the valley (Antike Schlachtfelder III.1 p. 156, as the Opus audit read it), which is nearer Goldsworthy than this row first said.', 'A5, B5')
    sub(HY, hyp('PWH-110'), 'reading_a', 'Kromayer (S239 col. 20) rejects an advance in three columns.',
        'Kromayer (S239 col. 20) rejects an attack in three columns in the Sanguineto reconstruction; he does not discuss the order of march there.', 'A4')
    put(HY, hyp('PWH-110'), 'evidence_for', 'Polybius 3.84.4: most were cut down in the order of march.', 'A3')
    put(HY, hyp('PWH-110'), 'evidence_against',
        'A single column of this army is longer than the shore. Goldsworthy (S199 p. 187) reckons at least five miles and probably much more, too long for any likely ambush position. Kromayer reckons 9 to 10 km for the troops '
        'and about 15 km with the baggage, so that the tail was still outside the entrance when the head reached the pass (Antike Schlachtfelder III.1 p. 155, as the Opus audit read it). Polybius (3.82.8) says the camp '
        'followers outnumbered the soldiers. As drawn the column is about 6.5 km long: its lines are not to scale. The sources do not describe the order of march, and the width of the level ground in 217 BCE is not known '
        '(Goldsworthy p. 187).', 'A3, B2')
    put(HY, hyp('PWH-110'), 'adopted_because',
        'Lazenby states one column with its tail near Passignano, and Polybius\'s wording supports a column. Goldsworthy offers three columns as a possibility because one would not fit; Kromayer leaves the tail outside the '
        'entrance. Where the tail was is part of the same question. The drawing would hardly change: three columns side by side on a strip a few hundred metres wide are one line at this scale. For Morgan to confirm (register D-39).', 'A3, B2')
    h = header(HY)
    if not any(r[0].value == 'PWH-111' for r in HY.iter_rows(min_row=2)):
        new = dict(hypothesis_id='PWH-111', battle_id='TRASIMENE', question='Trasimene: when and how were the ambushing bodies put in their places?',
                   reading_a='a) In the night, by a march round behind the hills from the camp at the far end: Polybius 3.83.5 says the preparations were made in the night; Goldsworthy (S199 p. 187) has several columns led round '
                             'behind the hills in the night.',
                   reading_b='b) On the way in: Hannibal dropped the contingents off at their places as the army marched along the shore the day before: Lazenby (S226 p. 63, "probably"). Kromayer has the move begin by day and end in '
                             'the night (Antike Schlachtfelder III.1 p. 157 n. 2, as the Opus audit read it).',
                   evidence_for='Polybius 3.83.2-5 tells it in this order: through the valley, the hill occupied, the bodies led round, and then that all this was made ready in the night.',
                   evidence_against='Polybius\'s right and left are those of the line of march (Walbank, S225 p. 417), which suits bodies leaving the column as it went. A night march of 6 to 8 km back over the hills, a few kilometres '
                                    'from the Roman camp, is hard; Goldsworthy (p. 187) says so and credits the army with it.',
                   adopted_reading='Proposed: a), drawn as a halt below the camp at the end of the day (PW-TS05 to 08) and a night march to the hills (routes RPW-TS4 and 5).',
                   adopted_because='The two books Morgan\'s rule of 2 Dec 2026 follows differ, so the choice is his (register D-39). a) is drawn because it is what Polybius says and Goldsworthy follows. Under b) the four halted rows of '
                                   'phase 1 and the two night routes go, and the bodies stand on their hills from phase 1.',
                   confidence='low', status='Proposed', reviewed_on='2026-12-03', rows='PW-TS05 to PW-TS12; RPW-TS4; RPW-TS5', source_ids='S196; S199; S225; S226',
                   next_step='Morgan to confirm a) or choose b).', history='The Opus audit of 3 Dec 2026 (finding B1): written from it.')
        r = HY.max_row
        while r > 1 and HY.cell(r, 1).value in (None, ''): r -= 1
        for k, v in new.items(): HY.cell(r + 1, h.index(k) + 1, v)
        done.append('Hypotheses PWH-111 (B1, new)')
    else: skipped.append('Hypotheses PWH-111')

    # ---- the gaps
    gap = lambda i: (lambda d: d['gap_id'] == i)
    append(GP, gap('PWG-43'), 'effect on the data', ' Kromayer (Antike Schlachtfelder III.1 p. 151 n. 1, as the Opus audit read it): the lake\'s outlet is man-made, and its highest possible level is about 264 m, '
           'some 5 m above the level of his day; at that level Torricella is under water.', 'C9')
    sub(GP, gap('PWG-44'), 'effect on the data', 'Ovid, Fasti 6.765-768', 'Ovid, Fasti 6.767-8', 'C13')
    append(GP, gap('PWG-44'), 'effect on the data', ' The Opus audit of 3 Dec 2026 then read Kromayer III.1 on Trasimene, Appian, Hannibalic War 8-11, and Zonaras 8.25 (in the Loeb Dio, vol. 2, pp. 103-107): what they add is in '
           'claude/punic-wars-session22-audit-outcome.md. Still not read: De Sanctis, Ovid on the page, Silius, Plutarch, and Kromayer\'s own Karten 4 and 5.', 'audit')
    wb.save(WAR)
    print('Trasimene, the audit\'s fixes: %d cells changed, %d already as they should be' % (len(done), len(skipped)))
    for d in done: print('  ', d)


if __name__ == '__main__':
    main()
