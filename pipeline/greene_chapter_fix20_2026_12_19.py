"""HIST 340 Greene chapter, Fix 20 (Sonnet, 19 Dec 2026): Event 2's number, "Stewart", the Coates and Burdell's callouts, and the gates' side names.

Morgan, 19 Dec 2026, 11:18 PT (typos cleaned): Event 2 of South Carolina 1781 "shows 'Greene marches on Camden', but the 2 event is placed elsewhere on
the map"; "Don't write 'Hessian and British', just write 'British'"; "Event 7 calls out Coates but he isn't shown next to a unit symbol. Same with
Burdell"; "Correct spelling is 'Stewart'." (claude/hist-340-greene-fix20-21-prompt.md in the Project, Fix 20.)

His answers to the three questions of the session, 19 Dec 2026: Coates: (b), reword both lines to name what is drawn; Burdell's: (a), put the name on
Greene's label; the two march lines: yes, move the number to the place the line names.

Rows only (Chapter view lines, Positions, Events, Hypotheses); no position, route, event date, method, confidence or precision_m is set or moved.
The one cell of Positions touched is `label` (GS-GR-12). The exporter takes a gate's side names from the page (tools/export_battles.py `sd`).
Run once from the repository root; safe to run again.

1. Chapter view lines, greene-sc-1781, ties:   1.2 route:GS-GR-02 -> GS-GR-02 (Greene before Camden)  Event 2, the number stood in empty country 107 km from Camden
                                               3.4 GS-GR-04 -> place:GSP08 (Ninety Six)          Morgan's yes, 19 Dec: to the place the line names
                                               5.1 route:GS-GR-06 -> GS-GR-05 (Greene at Ninety Six on 19 Jun, where the siege is lifted)
                                               8.2 GS-ST-02 -> GS-ST-03 (Eutaw Springs)          Morgan's yes, 19 Dec
2. Chapter view lines 6.1 and 6.2: Coates is not drawn on this page; the lines name what is drawn (the British).
3. Positions GS-GR-13: label "Greene from Burdell's Tavern" (label text only). GS-GR-12 (the tavern) is an instant the clock runs through, so its own label
   would show only on the way in, before number 8.4 is on; GS-GR-13's shows while Greene marches from the tavern to Eutaw Springs, when 8.4 is lit.
4. "Stuart" -> "Stewart" where it is Lt. Col. Alexander Stewart: Events GSE25, 27, 33, 36 and 40 (name and summary), Positions GS-ST-02 time_basis,
   Hypotheses GRH21, and four box lines of Chapter view lines. Other men's names (Lt. Col. James Stuart of the Guards, Capt. Dugald Stuart of the 71st,
   Stuart in Stevens's brigade, John Stuart on the Faden sheet), the title of a report as the source prints it and Units GS-ST's note on the spelling stay.
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import data_io

SN = 'Sources and notes'; REV = 'Revolutionary War'; CH = 'hist-340-greene'; PB = 'greene-sc-1781'
FIX = 'Fix 20, 19 Dec 2026'
BURDELL = "Greene from Burdell's Tavern"

TIES = {   # (view, order): (new tie, what it was, why)
    ('1', '2'): ('GS-GR-02', 'route:GS-GR-02',
                 "the number stood at the middle of the inferred road from Ramsay's Mill (107 km from Camden, on no mark: this page draws no route line); it now stands beside Greene's symbol before Camden (GS-GR-02, where the march ends, 4.5 km from the town, so the town's name stays clear). Morgan: \"the 2 event is placed elsewhere on the map\""),
    ('3', '4'): ('place:GSP08', 'GS-GR-04',
                 "the number stood at Ancrum's on the Congaree (97 km from Ninety Six, on Fort Granby's number); it now stands beside Ninety Six (GSP08), the place the line names. Morgan, 19 Dec: yes"),
    ('5', '1'): ('GS-GR-05', 'route:GS-GR-06',
                 "the number stood at the middle of the inferred road to Tim's Ordinary, on no mark; it now stands beside Greene's symbol at Ninety Six (GS-GR-05, to 19 Jun), where the siege is lifted"),
    ('8', '2'): ('GS-ST-03', 'GS-ST-02',
                 "the number stood at the camp near the Congaree (43 km from Eutaw Springs); it now stands at Eutaw Springs (GS-ST-03), the place the line names. Morgan, 19 Dec: yes"),
}
LINES = {   # (view, order): (old text, new text)
    ('6', '1'): ("**Biggin Church**, 16 Jul: Coates's sortie is beaten back; he burns his stores and leaves Monck's Corner.",
                 "**Biggin Church**, 16 Jul: the British sortie from Monck's Corner is beaten back; they burn their stores and leave."),
    ('6', '2'): ("**Quinby Bridge**, 17 Jul: Lee and Maham take Coates's rear guard, but the attack on him fails for want of ammunition.",
                 "**Quinby Bridge**, 17 Jul: Lee and Maham take the British rear guard, but the attack on the main body fails for want of ammunition."),
}
STEWART_LINES = [('5', '4'), ('7', '2'), ('8', '2'), ('8', '6')]
STEWART_CELLS = [(REV, 'Events', k, c) for k in ('GSE25', 'GSE27', 'GSE33', 'GSE36', 'GSE40') for c in ('name', 'summary')]   # a cell without the word is passed over
STEWART_CELLS += [(REV, 'Positions', 'GS-ST-02', 'time_basis'), (REV, 'Hypotheses', 'GRH21', 'evidence_against')]


def run():
    edited = []
    V = data_io.table(SN, 'Chapter view lines')
    for (v, o), (tie, was, why) in TIES.items():
        key = (CH, PB, v, o); r = V.get(key)
        if r['tie'] == tie: continue   # run twice
        assert r['tie'] == was, (key, r['tie'])
        V.set(key, tie=tie, notes=(r['notes'] + '. ' if r['notes'] else '') + '%s: %s.' % (FIX, why))
        edited.append(('Chapter view lines', '%s view %s line %s' % (PB, v, o), 'tie', was + ' -> ' + tie))
    for (v, o), (old, new) in LINES.items():
        key = (CH, PB, v, o); r = V.get(key)
        if r['text'] == new: continue   # run twice
        assert r['text'] == old, (key, r['text'])
        V.set(key, text=new, notes=(r['notes'] + '. ' if r['notes'] else '') + '%s (Morgan: "Event 7 calls out Coates but he isn\'t shown next to a unit symbol"; his choice (b)): '
              "Coates's force is not drawn on this page, so the line names the British; Coates stays in the event, the leg's text and the sources." % FIX)
        edited.append(('Chapter view lines', '%s view %s line %s' % (PB, v, o), 'text', 'Coates -> the British'))
    for v, o in STEWART_LINES:
        key = (CH, PB, v, o); r = V.get(key)
        if 'Stuart' not in r['text']: continue   # run twice
        V.set(key, text=r['text'].replace('Stuart', 'Stewart'))
        edited.append(('Chapter view lines', '%s view %s line %s' % (PB, v, o), 'text', 'Stuart -> Stewart'))
    for book, sheet, key, col in STEWART_CELLS:
        T = data_io.table(book, sheet); r = T.get(key)
        if 'Stuart' not in r[col]: continue   # run twice
        T.set(key, **{col: r[col].replace('Stuart', 'Stewart')})
        edited.append((sheet, key, col, 'Stuart -> Stewart'))
    P = data_io.table(REV, 'Positions')
    if P.get('GS-GR-12')['label'] != '':   # a first try of this script put the name on the row that stands at the tavern, but that row is an instant: it shows only while Greene
        P.set('GS-GR-12', label='')         # is still on his way in (4 to 6 Sep on the clock), before number 8.4 comes on; taken off again
    if P.get('GS-GR-13')['label'] != BURDELL:
        assert P.get('GS-GR-13')['label'] == ''
        P.set('GS-GR-13', label=BURDELL)
        edited.append(('Positions', 'GS-GR-13', 'label', "'' -> " + BURDELL))
    data_io.save()
    return edited


if __name__ == '__main__':
    for e in run(): print(' | '.join(e))
