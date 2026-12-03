"""3 Dec 2026: Morgan's four decisions on Lake Trasimene (register D-39). Safe to run twice: every change finds its row by id and is
skipped when it is already made.

  python3 pipeline/punic_trasimene_decisions_2026_12_03.py
  python3 tools/export_battles.py && python3 tools/build.py

Morgan's words, 3 Dec 2026:
  "PWH-109: keep drawn as Lazenby and Polybius"
  "PWH-110: one long column per how its drawn"
  "PWH-111: keep the night"
  "Hannibal's numbers: use "50,0000+"" (a typing slip for 50,000+; printed as "50,000+")

What it does:
  Hypotheses PWH-109, 110, 111: Proposed -> Decided, a) in each case (as drawn); decided_by Morgan, decided_on 2026-12-03.
  Assignments A489 (PW-TS-CAR) strength, and Playback settings trasimene about.4: Hannibal's army is printed as "50,000+".
No position, rating, coordinate, source id or citation changes.
"""
import os, sys
import openpyxl

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE); FOLDER = os.path.join(ROOT, 'data', 'WarMapper battle data')
WAR = os.path.join(FOLDER, 'Punic Wars.xlsx')
done = []; skipped = []


def header(ws): return [c.value for c in ws[1]]
def rows(ws, where):
    h = header(ws); out = [r for r in ws.iter_rows(min_row=2) if r[0].value is not None and where(dict(zip(h, [c.value for c in r])))]
    assert out, '%s: no row found' % ws.title
    return h, out


def sub(ws, where, col, old, new, tag):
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


def decide(HY, hid, said):
    hyp = lambda d: d['hypothesis_id'] == hid
    h, rs = rows(HY, hyp)
    r = rs[0]; cell = lambda k: r[h.index(k)]
    prefix = 'Morgan, 3 Dec 2026 (register D-39): %s. ' % said
    if cell('status').value == 'Decided' and cell('decided_by').value == 'Morgan':
        for k in ('status', 'decided_by', 'decided_on', 'adopted_reading', 'adopted_because', 'next_step', 'history'): skipped.append('Hypotheses %s %s' % (hid, k))
        return
    assert cell('status').value == 'Proposed', hid
    put(HY, hyp, 'status', 'Decided', 'D-39')
    put(HY, hyp, 'decided_by', 'Morgan', 'D-39')
    put(HY, hyp, 'decided_on', '2026-12-03', 'D-39')
    sub(HY, hyp, 'adopted_reading', 'Proposed: ', '', 'D-39')
    v = cell('adopted_because').value
    put(HY, hyp, 'adopted_because', prefix + v, 'D-39')
    put(HY, hyp, 'next_step', 'Decided. Nothing moves.', 'D-39')
    put(HY, hyp, 'history', (cell('history').value or '') + ' Morgan decided a) on 3 Dec 2026 (D-39).', 'D-39')


def main():
    wb = openpyxl.load_workbook(WAR)
    HY, AS, ST = wb['Hypotheses'], wb['Assignments'], wb['Playback settings']

    decide(HY, 'PWH-109', 'keep the heavy foot (Libyans and Iberians) across the head of the Roman column, as Polybius and Lazenby have it, and as drawn')
    decide(HY, 'PWH-110', 'one long column, as drawn (three bodies end to end)')
    decide(HY, 'PWH-111', 'keep the ambush laid in the night, as drawn')

    # Hannibal's numbers: "50,000+"
    sub(AS, lambda d: d['unit_id'] == 'PW-TS-CAR', 'strength / equipment',
        'Not given by Polybius or Livy for this battle. Kromayer and Veith reckon about 40,000 foot and 10,000 horse (Schlachten-Atlas, Röm. Abt. col. 19); '
        'Lazenby (p. 65) has well over 60,000, more than twice Flaminius\'s army; Goldsworthy (p. 185) says only that Flaminius was much outnumbered. Lost:',
        '50,000+ (Morgan\'s choice, 3 Dec 2026: Polybius and Livy give no figure for this battle; Kromayer and Veith reckon about 40,000 foot and 10,000 horse, '
        'Schlachten-Atlas, Röm. Abt. col. 19; Lazenby, p. 65, has well over 60,000; Goldsworthy, p. 185, says only that Flaminius was much outnumbered). Lost:', 'D-39')
    sub(ST, lambda d: d['playback_id'] == 'trasimene' and d['setting'] == 'about.4', 'value',
        'Hannibal\'s numbers are not given by the ancient writers; Kromayer reckoned about 50,000 and Lazenby well over 60,000.',
        'Hannibal\'s army is given here as 50,000+: the ancient writers give no figure, Kromayer reckons about 50,000 and Lazenby well over 60,000.', 'D-39')

    wb.save(WAR)
    print('Trasimene, Morgan\'s decisions: %d cells changed, %d already as they should be' % (len(done), len(skipped)))
    for d in done: print('  ', d)


if __name__ == '__main__':
    main()
