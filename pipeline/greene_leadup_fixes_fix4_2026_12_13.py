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

data_io.save()
print('Fix 4: data written')
