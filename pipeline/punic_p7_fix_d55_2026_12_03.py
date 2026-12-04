"""P-7 follow-up (3 Dec 2026): the three undrawn forces are decision D-55, not D-54 (the register's D-54 is the merge of pull request 131).
Replaces 'D-54' by 'D-55' in the cells P-7 wrote (Units notes, Gaps PWG-46, Events notes). Safe to run twice.
  python3 pipeline/punic_p7_fix_d55_2026_12_03.py
"""
import os, sys, openpyxl
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
WAR = os.path.join(ROOT, 'data', 'WarMapper battle data', 'Punic Wars.xlsx')
wb = openpyxl.load_workbook(WAR); n = 0
for ws in wb.worksheets:
    for row in ws.iter_rows():
        for c in row:
            if isinstance(c.value, str) and 'D-54' in c.value:
                c.value = c.value.replace('D-54', 'D-55'); n += 1
wb.save(WAR); print('D-54 -> D-55 in', n, 'cells')
