"""C-14 follow-up (7 Dec 2026, evening): Morgan's answers to D-96 and the Opus audit of C-14's rows.
Safe to run any number of times: rows are found by id; cells are set to the same values each time.

  python3 pipeline/punic_c14_followup_2026_12_07.py
  python3 tools/export_battles.py && python3 tools/build.py

Morgan's answers to D-96 (7 Dec 2026, 18:45 PT):
  (1) Lazenby's camps: "Keep this open" (the illustration stays as it is; the question stays open).
  (2) The camp bodies set out in a column beside each label at the opening: "ok".
  (3) Phase 1 held about 11 s with nothing moving: "That's too long". The quiet-time speed-up does not run while a box is on the map, and
      phase 1's boxes stand all through it. Measured: the clock holds about 4.5 s at 00:00 for phase 1's box (every phase's box does), then
      ran the hour at about 5.5 minutes a second. So the page skips the rest of phase 1 while playing: half a second after 00:01 the clock
      jumps to 00:55 (`skip`, the setting Trenton and Luzon 1899 use; nothing moves in that stretch, so nothing on the map jumps). The box's
      pause is kept. Moving the clock by hand is not affected. Phase 2 had the same dead end once its columns were out (they move in the
      first 25 minutes of the phase): with phase 1 shorter, camera_check.py found 4 s of phase 2 with nothing moving and no box. So the
      clock also jumps from 01:30 to 01:55.
  (4) "Yes, do audit": the audit's fixes are applied below (see claude/punic-wars-map-review-c14-audit.md).
"""
import os, openpyxl
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W = os.path.join(ROOT, 'data', 'WarMapper battle data', 'Punic Wars.xlsx')
PB = 'zama'
WHY = "Morgan, D-96 (3), 7 Dec 2026: phase 1 \"too long\" (about 11 s with nothing moving); C-14 follow-up"

SKIP = [('skip.1.from', '-0201-01-01T00:01', "While playing, phase 1 (the armies in camp at daybreak, nothing moving) is skipped once its box has been "
         "read: the clock jumps from 00:01 to 00:55, so phase 1 plays in about 6 seconds, most of it the box's own pause"),
        ('skip.1.to', '-0201-01-01T00:55', None),
        ('skip.1.after_seconds', 0.5, None),
        ('skip.2.from', '-0201-01-01T01:30', "While playing, the end of phase 2 (the columns stand still once they are out, 01:25 to 02:00) is "
         "skipped, so the columns go on to form their lines without a pause; camera_check.py found 4 s with nothing moving and no box"),
        ('skip.2.to', '-0201-01-01T01:55', None),
        ('skip.2.after_seconds', 0.5, None)]


def main():
    wb = openpyxl.load_workbook(W)

    def heads(ws): return {c.value: i + 1 for i, c in enumerate(ws[1]) if c.value}

    ws = wb['Playback settings']; H = heads(ws)

    def put(key, val, what=None, why=None):
        r = next((x for x in range(2, ws.max_row + 1) if ws.cell(x, H['playback_id']).value == PB and ws.cell(x, H['setting']).value == key), None)
        if r is None:
            r = max(x for x in range(2, ws.max_row + 1) if ws.cell(x, H['playback_id']).value == PB) + 1; ws.insert_rows(r)
            ws.cell(r, H['playback_id'], PB); ws.cell(r, H['setting'], key)
        ws.cell(r, H['value'], val)
        if what: ws.cell(r, H['what it does'], what)
        if why: ws.cell(r, H['why'], why)
    for k, v, what in SKIP:
        put(k, v, what, WHY if what else None)
    print('Playback settings: zama skip.1')

    audit_fixes(wb, heads)
    wb.save(W)


def audit_fixes(wb, heads):
    """The Opus audit of C-14's rows (7 Dec 2026, at Morgan's word; claude/punic-wars-map-review-c14-audit.md). One error and six smaller
    points, all applied:
      E1 Paton (S196) prints "Naragara" at 15.5.14; Margaron is the manuscripts' reading (Lazenby p. 218); Goldsworthy p. 301 has Magaron.
      S1 Hannibal's camp: 15.6.2 alone (15.6.1 is Scipio's message).  S2 Masinissa's arrival: 15.5.12 in phase 1's basis.
      S3 Goldsworthy pp. 301-302 for the camps.  S4 Polybius has "not more than thirty stades", not "about"; 5.5 km is the page's
      distance (Lazenby: about five kilometres).  S5 the column rows said "Drawn for the playback." twice.  S6 a Source uses row for S226.
    Left as it is: the velites' and hastati's columns stand about 90 m apart (their lines are 150 m apart; both are drawn in the intervals)."""
    CAMPS = ("Drawn for the playback. The camps are the page's two labels, about 5.5 km apart on the illustrated field (Lazenby pp. 218-219: about "
             "five kilometres). Polybius has Hannibal camp not more than thirty stades from Scipio (15.6.2); Livy 30.29 says four miles, "
             "Goldsworthy p. 302 just under four miles. No site of either is known (PWH-01, PWG-28). Lazenby (S226 p. 219) suggests the hill of "
             "Koudiat el Behaina, with a spring, for Scipio's camp and Koudiat Bougrine, about 5.5 km south-east of it, for Hannibal's; the "
             "labels are not set there (D-96, kept open by Morgan). The whole army is drawn in one camp a side: no source speaks of a second camp.")
    COLUMN = ("No source gives the order of march out of either camp, the way, or how long the armies took to form: each body is drawn in "
              "column about three fifths of the way from its camp to its place in the line, on open ground. ")
    ROMW = ("Polybius 15.5.12-14 (sections as Lazenby p. 219 and the Loeb give them): Masinissa joined Scipio, who then camped by a town, in "
            "a good place with water within a javelin's throw. Paton prints the town as Naragara; the manuscripts have Margaron (Lazenby "
            "p. 218), Goldsworthy (p. 301) Magaron, Livy (30.29) Naraggara. 15.9.2: the day after the meeting, at daybreak, both generals "
            "led their armies out. Livy 30.32.")
    CARW = ("Polybius 15.6.2: Hannibal came within not more than thirty stades of the Romans and camped on a hill that suited him but lay "
            "too far from water. 15.9.2: at daybreak both led their armies out. Livy 30.29 (a hill four miles off), 30.32.")
    ws = wb['Positions']; H = heads(ws)
    for r in range(2, ws.max_row + 1):
        pid = ws.cell(r, H['pos_id']).value
        if not (isinstance(pid, str) and pid.startswith('PW-ZA') and pid[5:].isdigit() and 48 <= int(pid[5:]) <= 79): continue
        n = int(pid[5:])
        if n <= 55:
            ws.cell(r, H['place_description']).value = ("Scipio's camp, by the town Livy calls Naraggara (Polybius's manuscripts: Margaron; an "
                                                        "illustration: the site is not known)")
            ws.cell(r, H['coordinate_basis']).value = CAMPS
            ws.cell(r, H['source_wording']).value = ROMW
            ws.cell(r, H['source_pages']).value = 'S196 15.5.12-14, 15.9.2; S227 30.29, 30.32 (S202 pp. 654, 658-659); S226 pp. 218-219; S199 pp. 301-302'
        elif n <= 63:
            ws.cell(r, H['place_description']).value = ("Hannibal's camp, on a hill not more than thirty stades from Scipio's (an illustration: "
                                                        "the site is not known)")
            ws.cell(r, H['coordinate_basis']).value = CAMPS
            ws.cell(r, H['source_wording']).value = CARW
            ws.cell(r, H['source_pages']).value = 'S196 15.6.2, 15.9.2; S227 30.29, 30.32 (S202 pp. 654, 658-659); S226 p. 219; S199 pp. 301-302'
        else:
            ws.cell(r, H['coordinate_basis']).value = COLUMN + CAMPS
    ws = wb['Phases']; H = heads(ws)
    for r in range(2, ws.max_row + 1):
        if ws.cell(r, H['phase_id']).value == 'PH-PW-ZA0A':
            ws.cell(r, H['text']).value = ("The day after the two generals met between the armies. Scipio's army is in its camp by a town Livy "
                                          "calls Naraggara (Polybius's manuscripts: Margaron), with water close by; Masinissa and his Numidians "
                                          "have joined him. Hannibal's army is on a hill not more than thirty stades off, short of water. At "
                                          "daybreak both generals lead their armies out.")
            ws.cell(r, H['basis']).value = ("Polybius 15.5.12-14, 15.6.2-3, 15.9.2; Livy 30.29, 30.32; Lazenby pp. 218-220; Goldsworthy "
                                           "pp. 301-302. Where the camps were is not known: they are labels set about 5.5 km apart on the "
                                           "illustrated field (PWH-01, PWG-28).")
    ws = wb['Events']; H = heads(ws)
    for r in range(2, ws.max_row + 1):
        if ws.cell(r, H['event_id']).value == 'PWE-ZA0A':
            ws.cell(r, H['summary']).value = ("Scipio's camp has water close by; Hannibal's, on a hill not more than thirty stades off, is short "
                                             "of it. At daybreak, the day after the generals' meeting, both lead their armies out.")
    ws = wb['Source uses']; H = heads(ws)
    if not any(ws.cell(r, 1).value == 'S226' and ws.cell(r, H['playback_id']).value == PB for r in range(2, ws.max_row + 1)):
        r = ws.max_row + 1
        vals = ['S226', "Hannibal's War: a military history of the Second Punic War", 'PUN2', PB,
                '=COUNTIFS(Positions!$X:$X,"*"&$A{0}&"*",Positions!$C:$C,"ZAMA")', '=COUNTIFS(Events!$I:$I,"*"&$A{0}&"*",Events!$C:$C,"ZAMA")',
                '=COUNTIFS(Routes!$K:$K,"*"&$A{0}&"*",Routes!$C:$C,"ZAMA")', '=COUNTIFS(Units!$J:$J,"*"&$A{0}&"*",Units!$A:$A,"PW-ZA-*")',
                '=COUNTIFS(Maps!$G:$G,$A{0},Maps!$A:$A,$D{0})', '=SUM(E{0}:I{0})',
                'Added by the C-14 follow-up (7 Dec 2026): the audit found zama cited S226 with no row here']
        for c, v in enumerate(vals, 1): ws.cell(r, c).value = v.format(r) if isinstance(v, str) else v
    print('Audit fixes: PW-ZA48 to 79 texts, PH-PW-ZA0A, PWE-ZA0A, Source uses S226/zama')


if __name__ == '__main__':
    main()
