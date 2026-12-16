"""HIST 340 Greene chapter, Fix 12b (Sonnet, 15 Dec 2026, 21:47 PT): Morgan's answers to the two Fix 12 questions.

Morgan: "Greene's frame: add the cross and keep the HQ in the box. Dash and indent: just for the Greene Line."

1. Greene on View 4 (track GL-GR4): the army frame (XXXX above) now holds the infantry cross and keeps the HQ word, no staff: Tracks frame
   "hq-cross" (was "empty"). A new frame value, so the player draws it (app/player.js, unitSvg).
2. View 4's first line, "Greene moved the main body...": kind "plain" (was "line"): an unnumbered line drawn with no dash and no indent. A new line kind
   (format check, schema, app/player.js vwLineHtml and core.css). The unnumbered supply line (order 7) and every other view's unnumbered lines are unchanged.
Run once from the repository root; safe to run again. Two schema lines (allowed values and notes); no position, method, confidence or precision_m is touched.
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import data_io

REV = 'Revolutionary War'; LU = 'greene-lead-up-1780'


def schema():
    for sheet, col, add, note in (
            ('View lines', 'kind', 'plain', ' plain: an unnumbered line drawn with no dash and no indent (Fix 12b, 15 Dec 2026, Morgan: the first Greene line on View 4)'),
            ('Tracks', 'frame', 'hq-cross', ' hq-cross: the frame holds the infantry cross and keeps the HQ word, no staff (Fix 12b, 15 Dec 2026, Morgan: Greene on View 4)')):
        p = os.path.join(data_io.schema_dir(), sheet + '.csv'); rows = data_io.read_file(p)
        for r in rows:
            if r[0] != col: continue
            if add not in [x.strip() for x in r[3].split(';')]: r[3] += '; ' + add
            if add + ':' not in r[5]: r[5] += ';' + note
        data_io.write_file(p, rows)
    data_io._schema.clear(); data_io._tables.clear()


def main():
    schema()
    T = data_io.table(REV, 'Tracks'); T.set((LU, 'GL-GR4'), {'frame': 'hq-cross'})
    V = data_io.table(REV, 'View lines')
    V.set((LU, '4', '1'), {'kind': 'plain'})
    data_io.save()


if __name__ == '__main__':
    main()
