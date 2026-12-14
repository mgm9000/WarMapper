"""HIST 340 Greene lead-up, Fix 4 (Sonnet, 13 Dec 2026): the clock card, colony names, a stray red line, colony borders.

Prompt: Fix 4 of claude/hist-340-greene-lead-up-fixes2-prompt.md in the WarMapper Project. Decisions D-207 onward are in
claude/greene-chapter-decisions-update-lead-up-fixes.md, Fix 4 section. Written against tools/data_io.py (SR-23). Run once from the repository root:
    python3 pipeline/greene_leadup_fixes_fix4_2026_12_13.py
It is safe to run again: each change sets a cell to its new value, and a row is removed only if it is there.
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import data_io

B = 'Revolutionary War'; PB = 'greene-lead-up-1780'


def T(sheet, book=B): return data_io.table(book, sheet)


def setting(name, value, what='', why=''):
    t = T('Playback settings')
    if t.has((PB, name)): t.set((PB, name), value=value)
    else: t.add({'playback_id': PB, 'setting': name, 'value': value, 'what it does': what, 'why': why})


# ---- The clock card's second line (Morgan, 13 Dec 2026: "Remove the byline under the Date. For instance, in 'Greene takes command,
# 1780', under 'Fall 1780', remove 'A picture of the fall...'"): all four views. The gate shows the card of View 4, so it loses its line too.
PS = T('Playback settings')
for n in (1, 2, 3, 4):
    key = (PB, 'stepper.%d.clock_note' % n)
    if PS.has(key): PS.remove(key)

# ---- Colony names (Morgan, 13 Dec 2026: "show South Carolina on the map", "show North Carolina and South Carolina"). A name's row is one place for
# the whole page, and no one place is clear of every force, flag, number and clash in every view at three window sizes, so each view sets its own
# (name_at {name: [lon, lat]}, a new view option, inert on other pages; the name keeps its place over the map's crowding rule). Each place was
# searched on a 0.15-degree grid at 1440x900, 1920x1080 and 1280x720, at the view's own camera and at Morgan's link camera, at the view's end,
# for a clear name 180 px wide: no force, flag, number, clash, the box, the card or the controls under it, and no other place name under it.
# View 1's SOUTH CAROLINA has no such place inside South Carolina (the box, Augusta, Ninety Six, Camden, Charleston and Georgetown fill it), so
# View 1 sets no place for it: that is Fix 5's leader-line label, and Morgan has the options.
NAME_AT = {
    1: {'NORTH CAROLINA': [-78.6, 35.5], 'GEORGIA': [-83.45, 32.65]},
    2: {'NORTH CAROLINA': [-79.5, 35.65], 'SOUTH CAROLINA': [-81.2, 33.8], 'GEORGIA': [-83.0, 32.8]},
    3: {'NORTH CAROLINA': [-80.25, 36.4]},
    4: {'NORTH CAROLINA': [-79.5, 35.5], 'SOUTH CAROLINA': [-80.75, 33.95], 'GEORGIA': [-81.8, 32.5]},
}
import json
for n, m in NAME_AT.items():
    setting('stepper.%d.name_at' % n, json.dumps(m, ensure_ascii=False),
            'Where this view draws these colony names; each keeps its place over the crowding rule (name_at)', 'Fix 4, colony names')

# ---- Morgan's answers in "Greene lead-up Fix 3 decisions for Morgan.xlsx" (attached 13 Dec 2026, 14:41 PT). Rows 13, 14 and 21 change data:
# row 13 (five colonies with no room for a full name): "Put abbreviations on map"  -> MA, CT, NJ, DE below; RI has no clear place (see the outcome note)
# row 14 (greene-carolina-campaign, a standard page): "Add the 'South Caronlia' on the map" -> his option 3, "accept a change to the standard page now"
# row 21 (S258 has no URL): he gave https://www.davidson.edu/offices-and-services/archives-and-special-collections
# Places were searched on the pages themselves (a name 28 px wide, clear of every force, flag, number, clash and the box, at 1440x900 and 1920x1080 at
# each view's camera and at Morgan's link camera; the standard page at 36 moments of its play).
L = T('Labels')
def label(pb, text, lat, lon, recon=''):
    if not any(r[0] == pb and r[1] == text and r[7] == 'area' for r in L.rows):
        L.rows.append([pb, text, '', str(lat), str(lon), '', '0', 'area', 'recon', '', recon])
for text, lat, lon in (('MA', 42.45, -72.5), ('CT', 41.55, -72.8), ('NJ', 40.2, -74.3), ('DE', 38.75, -75.55)): label(PB, text, lat, lon, 'seaboard-1776')
label('greene-carolina-campaign', 'SOUTH CAROLINA', 34.75, -80.6)
# A page row's name is dropped by the map's crowding rule (View 1 drew only NJ), so each view that has the colony in its window sets the place (name_at):
# View 1 the page's places; View 3 its own for MA and CT (a force or the box is on the page's place at 1440x900). RI has no clear place in any view.
NAME_AT[1].update({'MA': [-72.5, 42.45], 'CT': [-72.8, 41.55], 'NJ': [-74.3, 40.2], 'DE': [-75.55, 38.75]})
NAME_AT[3].update({'MA': [-73.2, 42.15], 'CT': [-73.2, 41.6], 'NJ': [-74.3, 40.2], 'DE': [-75.55, 38.75]})
for n in (1, 3):
    setting('stepper.%d.name_at' % n, json.dumps(NAME_AT[n], ensure_ascii=False), 'Where this view draws these colony names; each keeps its place over the crowding rule (name_at)', 'Fix 4, colony names')

S = T('Sources', 'Sources and notes')
S.set('S258', url='https://www.davidson.edu/offices-and-services/archives-and-special-collections',
      notes='URL given by Morgan, 13 Dec 2026 (workbook row 21): the archives\' home page; the Oliphant\'s Mill page itself is not linked.')

data_io.save()
print('Fix 4: data written')
