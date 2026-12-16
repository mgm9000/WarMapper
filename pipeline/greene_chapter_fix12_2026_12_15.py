"""HIST 340 Greene chapter, Fix 12 (Sonnet, 15 Dec 2026): the lead-up's View 4 and Gate 0.

Morgan, 15 Dec 2026, 18:44 PT: "For View 4 and Gate 0 change Greene's symbol from HQ to an Army 'XXXX'." "Remove the Gate 0 - 31 Dec 1780 view. It's not needed."
(His other lines for View 4 are held, see the outcome note: the supply line's number 6 at two places needs the player; the dash and indent of the
first "Greene..." line come from how the player draws every unnumbered line.)

Run once from the repository root:
    python3 pipeline/greene_chapter_fix12_2026_12_15.py
Safe to run again: each change sets a cell to its new value or adds a row that is not there yet. Rows only, plus one schema line (the Chapter display
setting gates.off); no position, method, confidence or precision_m is touched, and no row is deleted.

1. Greene's symbol on View 4 only. Views 3 and 4 shared one track of Greene (GL-GR, echelon headquarters), and the player draws a symbol from its track's
   echelon, so View 4 gets a track of its own, GL-GR4: the same unit, the two rows View 4 draws (his camp on Hicks's Creek, 26 to 31 Dec, and the plan
   "cover Cross Creek"), echelon army (XXXX above the frame) and frame empty (nothing inside it, as Morgan asked on 12 Dec for Greene). View 4's list of
   tracks names GL-GR4 in place of GL-GR. Views 1 to 3 keep what they have.
2. Gate 0 off. A new Chapter display setting, gates.off (a JSON list of gate ids a page leaves out of the chapter file), names GRG0 on the lead-up.
   The gate's row, its scorecard rows (Objective status) and its plans (Chapter plans) stay where they are; deleting the gates.off row brings the
   step back. The exporter (tools/export_battles.py, chapters) is the only code that changes.
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import data_io

REV = 'Revolutionary War'; S = 'Sources and notes'; CH = 'hist-340-greene'; LU = 'greene-lead-up-1780'
SAY = 'Fix 12, 15 Dec 2026 (Morgan, 15 Dec 2026, 18:44 PT)'


def schema():
    p = os.path.join(data_io.schema_dir(), 'Chapter display.csv'); rows = data_io.read_file(p)
    for r in rows:
        if r[0] == 'setting' and 'gates.off' not in [x.strip() for x in r[3].split(';')]: r[3] += '; gates.off'
    data_io.write_file(p, rows)
    data_io._schema.clear(); data_io._tables.clear()


def main():
    schema()
    # 1. Greene on View 4: a track of his own
    T = data_io.table(REV, 'Tracks'); key = (LU, 'GL-GR4')
    cells = {'unit_id': 'GL-GR', 'rows': 'GL-SA-05; GL-GR-P2', 'label': 'Greene', 'echelon': 'army', 'frame': 'empty'}
    if T.has(key): T.set(key, cells)
    else: T.add(dict({'playback_id': LU, 'track_id': 'GL-GR4'}, **cells), after=(LU, 'GL-GR'))
    P = data_io.table(REV, 'Playback settings'); k = (LU, 'stepper.4.tracks')
    P.set(k, {'value': '["GL-GR4", "GL-MO", "GL-MA", "GL-CW"]',
              'why': SAY + ': View 4 draws Greene from his own track, GL-GR4 (echelon army, frame empty: XXXX above an empty frame); Views 1 to 3 keep HQ. Was ["GL-GR", "GL-MO", "GL-MA", "GL-CW"]'})
    # 2. Gate 0 off
    D = data_io.table(S, 'Chapter display'); k = (CH, LU, 'gates.off')
    cells = {'value': '["GRG0"]', 'why': SAY + ': "Remove the Gate 0 - 31 Dec 1780 view. It\'s not needed." The lead-up ends on View 4. The gate\'s rows stay (Chapter gates GRG0, its Objective status and Chapter plans rows); delete this row to bring the step back'}
    if D.has(k): D.set(k, cells)
    else: D.add(dict({'chapter_id': CH, 'playback_id': LU, 'setting': 'gates.off'}, **cells))
    data_io.save()


if __name__ == '__main__':
    main()
