"""Trenton in four views made public (Prompt 8; D-520, D-521). Rows only, found by id; safe to run twice.
No unit, place, time, route, method, confidence or precision moves.

Morgan, 26 Dec 2026, on the list of what a visitor would see change and the draft wording still showing: "Yes to all, publish now".

- D-520: the chapter trenton-campaign is promoted: no noindex, and listed on the HIST 340 course page.
- D-521: the notes a visitor read on tapping a force, clash or town of Views 1, 2 and 4 ("a draft; Morgan to review", "Audited by Claude ...")
  now read "Needs review", as the rest of the site does. Who audited what stays on record in claude/trenton-p4-position-audit.md, the fix-1
  outcome note and this file's history. The battle page's About line no longer speaks of a "data pilot spreadsheet (61 Trenton rows)".

  python3 pipeline/trenton_public_2026_12_26.py
"""
import os, re, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'tools'))
import data_io
RW = 'Revolutionary War'
WORKING = re.compile(r'Morgan to review|by Claude')
MINE = {'Positions': ('pos_id', lambda r: r['campaign_id'] in ('ARW-TL', 'ARW-TA')),
        'Clashes': ('clash_id', lambda r: r['clash_id'].startswith(('TLC', 'TAC'))),
        'Control': ('control_id', lambda r: r['control_id'].startswith(('TLF', 'TAF')))}

for sheet, (key, mine) in MINE.items():
    T = data_io.table(RW, sheet)
    ids = [r[key] for _, head, rows in data_io.read(RW) if _ == sheet for r in (dict(zip(head, x)) for x in rows) if mine(r) and WORKING.search(r['review_status'])]
    for i in ids: T.set(i, review_status='Needs review')
    print(sheet, len(ids))

data_io.table(RW, 'Playback settings').set(('trenton', 'about.1'), value="Unit positions are built from Washington's report, Stryker's 1898 history, markers, "
                                           "the current street map and Lt. Wiederhold's sketch. Nothing here has been checked by a historian.")
data_io.table('Sources and notes', 'Chapters').set('trenton-campaign', course_id='hist-340', noindex='False',
    notes='Trenton in four views (Prompt 4, 25 Dec 2026). Public since 26 Dec 2026 (Prompt 8, D-520; Morgan: "Yes to all, publish now"): listed on the HIST 340 course page and linked from the WarMapper main page and war-mapper.com.')
data_io.save()
