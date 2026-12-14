"""HIST 340 Greene lead-up, Fix 6 (Sonnet, 13 Dec 2026): Morgan's workbook row 9, View 3 about 20% faster, View 3's slow move to Savannah.

Prompt: Fix 6 of the lead-up fixes prompt in the WarMapper Project (Morgan's workbook "Greene lead-up Fix 3 decisions for Morgan.xlsx", sent
13 Dec 2026, 18:11 PT, and his words of that message). Decisions are in claude/greene-chapter-decisions-update-lead-up-fixes.md, Fix 6 section.
Written against tools/data_io.py (SR-23). Settings and data only: no change to app/player.js.
Run once from the repository root:
    python3 pipeline/greene_leadup_fixes_fix6_2026_12_13.py
It is safe to run again: each change sets a cell to its new value.
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import data_io

B = 'Revolutionary War'; PB = 'greene-lead-up-1780'


def setting(name, value, what='', why=''):
    t = data_io.table(B, 'Playback settings')
    if t.has((PB, name)): t.set((PB, name), dict(value=value, **({'what it does': what} if what else {}), **({'why': why} if why else {})))
    else: t.add({'playback_id': PB, 'setting': name, 'value': value, 'what it does': what, 'why': why})


# ---- Workbook row 9 (Morgan, 13 Dec 2026, 18:11 PT): View 2's box line 5, in his words. The two icons are drawn by the group line (kind group
# and its ties), so only the words change. 13 of the 18 clashes tied to the line are won_by US and 5 are CR (checked against Clashes.csv in
# tests/views/check_fix6.py), so "13 of 18" stands. The draft mark is cleared: his words replaced the draft.
V = data_io.table(B, 'View lines')
V.set((PB, '2', '5'),
      text='There are numerous raids and skirmishes throughout this period. Americans win 13 of 18.',
      **{'how written': "Morgan's own words, workbook row 9 (13 Dec 2026, 18:11 PT), entered in Fix 6 (Sonnet), 13 Dec 2026; replaces the Fix 3 draft. Morgan has not read it on the page."},
      notes='Morgan\'s words replaced the Fix 3 draft; its draft mark is cleared. "13 of 18" checked against Clashes.csv: of the 18 ties, 13 are won_by US and 5 are CR (Monck\'s Corner, Lenud\'s Ferry, Rocky Mount, Fishing Creek and Charlotte); eight of the eighteen carry a disputed flag, and the count follows won_by. One line replaces both "Raids and skirmishes" group lines (D-158). All eighteen come on the map together at this line (reading b: raids and skirmishes are number 5 and Cornwallis\'s move number 6). The pane names each with its date and sources. GLC-RM = Ramsour\'s Mill, GLC-CH = Charlotte (new on this page only). Tearcoat Swamp 25 Oct, Fish Dam Ford 9 Nov and Blackstock\'s 20 Nov are in the group (S148 pp. 124-125).')

# ---- View 3 about 20% faster (Morgan, 13 Dec: "Speed up Greene's movement and info highlights by 20%"; reading f, first half). 47 / 1.2 = 39.2.
# The numbers' own grow and shrink (1.6 s each) has no option today: that is Fix 7's.
setting('stepper.3.seconds', 39, 'The ride takes about 39 seconds',
        'Morgan, 13 Dec 2026: "Speed up Greene\'s movement and info highlights by 20%" (reading f, first half: 47 s / 1.2; Fix 6). Was 47 (Fix 3)')

# ---- View 3 ends with the slow move to Savannah (Morgan, 13 Dec: "At the end of the sequence slowly move the map so that Savannah is in view";
# reading g: as in View 2, one eased move of 6 s after the last number; Back shows the view at its own camera). The brief said to add Savannah's mark
# (GLP17) to View 3's places. Not done, and it must not be: in View 3 `places` is an empty list, which the player reads as "no restriction" (every
# place of the page is drawn: West Point, Preakness, New York, Philadelphia, Baltimore, Annapolis, Richmond, Portsmouth, Charlotte, Salisbury,
# Camden, Ninety Six and the rest, named). A list of one place would have turned all of those off (measured: 33 place marks before, none after).
# GLP17 is already one of the page's places, so Savannah is drawn and named when the move brings it into view with no change to `places`.
setting('stepper.3.end_fit', '[-83.0, 31.4, -72.8, 41.9]',
        "After Greene's last number the camera moves once, slowly, to ground that keeps his whole route and takes in Savannah",
        'Morgan, 13 Dec 2026: "At the end of the sequence slowly move the map so that Savannah is in view" (reading g; Fix 6)')
setting('stepper.3.end_seconds', 6, 'The slow move takes 6 seconds, eased', 'As View 2 (Fix 5): 6 seconds, eased')

data_io.save()
