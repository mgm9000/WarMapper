"""HIST 340 Greene lead-up, Fix 8 (Opus, 14 Dec 2026): the colony borders, dashed, on every view.

Prompt: Fix 8 of claude/hist-340-greene-lead-up-fixes3-prompt.md in the WarMapper Project. Morgan's words (13 Dec 2026, 18:11 PT, View 1):
"Show the borders of the colonies using dashed lines on all these maps." Reading e: "all these maps" is every view of the lead-up and Gate 0;
greene-carolina-campaign and greene-sc-1781 keep their borders (a style change there would break the byte-identical rule).
Decisions D-243 onward are in claude/greene-chapter-decisions-update-lead-up-fixes-fix8.md. Written against tools/data_io.py (SR-23). The two
options it sets are new in this fix (app/player.js; docs/battle-file.md): bases[].lines_from and playback.borders.
Run once from the repository root:
    python3 pipeline/greene_leadup_fixes_fix8_2026_12_14.py
It is safe to run again: each change sets a cell to its new value. data/recon/seaboard-1776.geojson and sc-1775.geojson are not changed.
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import data_io

B = 'Revolutionary War'; PB = 'greene-lead-up-1780'
WORDS = 'Morgan, 13 Dec 2026 (View 1): "Show the borders of the colonies using dashed lines on all these maps."'

# The dashed style (Fix 8, item 3). Today's style on every reconstruction is a dot-dash, 5-2-1-2 line widths, 1.1 px at zoom 5, opacity 0.85,
# which reads as dotted. The values below are the style Morgan picks from the before-and-after pictures (D-244).
DASH = [4, 2]; WIDTH = 1.8; OPACITY = 0.9


def setting(name, value, what='', why=''):
    t = data_io.table(B, 'Playback settings')
    if t.has((PB, name)): t.set((PB, name), dict(value=value, **({'what it does': what} if what else {}), **({'why': why} if why else {})))
    else: t.add({'playback_id': PB, 'setting': name, 'value': value, 'what it does': what, 'why': why})


# ---- 1. The missing lines on the theater map alone (Views 1 and 3, base thr). seaboard-1776 draws no line inside its seam with sc-1775 (the
# Carolinas, which Mouzon's map governs). Rather than copy sc-1775's lines into seaboard-1776 (which would draw each twice in View 2, where both
# maps are on screen), the base draws sc-1775's own boundary features with its own: the same lines, dates and records (D-243).
setting('bases.2.lines_from', 'sc-1775',
        "This base also draws the colony and province lines of sc-1775 (the Carolinas and Georgia, from Mouzon's map of 1775), which seaboard-1776 leaves out",
        WORDS + ' Fix 8, D-243: Views 1 and 3 drew no North Carolina, South Carolina or Georgia line, and Virginia and North Carolina only east of 77 W (D-212)')
setting('bases.2.note',
        "The theater map alone, without the regional map of the Carolinas over it; the sea, the coast and the colony lines of the Carolinas and Georgia are the regional map's (Mouzon, 1775).",
        '', 'Fix 8, D-243: the colony lines are drawn from the regional map too')

# ---- 2. The page's border style: dashed, heavier (D-244). Only this page carries playback.borders; every other page keeps the dot-dash.
setting('borders.dash', str(DASH), 'The colony and province lines of both maps are dashed: dash and gap in line widths',
        WORDS + ' Fix 8, D-244: the dot-dash read as dotted')
setting('borders.width', WIDTH, 'The width of the colony and province lines at zoom 5, in pixels (1.45 times at zoom 9, 2.2 times at 13)', 'Fix 8, D-244')
setting('borders.opacity', OPACITY, 'The strength of the colony and province lines', 'Fix 8, D-244')

# ---- 3. The map's about text (Reconstructions, seaboard-1776; read by this page and by greene-operational-brief, both previews).
R = data_io.table(B, 'Reconstructions')
old = 'In the Carolinas the lines are the regional map\'s, from Mouzon\'s map of 1775.'
new = ('In the Carolinas the lines are the regional map\'s, from Mouzon\'s map of 1775, and so are the colony lines of the Carolinas and Georgia '
       'where a page draws them over this map (North Carolina with Virginia west of 77 W and with South Carolina, and South Carolina with Georgia '
       'on the Savannah and the Tugaloo).')
cur = dict(zip(R.head, [r for r in R.rows if r[R.head.index('recon_id')] == 'seaboard-1776'][0]))['about']
if old in cur: R.set('seaboard-1776', about=cur.replace(old, new))
else: assert new in cur, 'the about text of seaboard-1776 has changed: look before editing it'

# ---- 4. Colony names off the lines (Fix 8, item 4: "Borders never run over a colony name"). Found by tests/views/check_fix8.py, sampling every
# 2 s through each view at 1280x720, 1440x900, 1920x1080 and 390x844 (D-245):
# - DE (Views 1 and 3, desktop) sat on the line between the lower counties and Maryland at 38.45 N: moved into the middle of Delaware;
# - NEW YORK (the page's row; View 3 on a phone) sat on the 42nd parallel: moved north;
# - GEORGIA (the page's row, which a phone uses: name_at is not used under 1100 px wide) sat on the Savannah in View 4 and the gate: moved west
#   and south. On a desktop every view that shows Georgia sets its own place (name_at), which is unchanged.
L = data_io.table(B, 'Labels')
MOVE = {('DE', 'seaboard-1776'): (39.05, -75.42), ('NEW YORK', 'seaboard-1776'): (42.4, -76.1), ('GEORGIA', ''): (32.35, -82.35)}
for r in L.rows:
    k = (r[1], r[10] if len(r) > 10 else '')
    if r[0] == PB and r[7] == 'area' and k in MOVE: r[3], r[4] = str(MOVE[k][0]), str(MOVE[k][1])
import json
P = {r[1]: r for r in data_io.table(B, 'Playback settings').rows if r[0] == PB}
for n in (1, 3):
    na = json.loads(P['stepper.%d.name_at' % n][2]); na['DE'] = [-75.42, 39.05]
    setting('stepper.%d.name_at' % n, json.dumps(na, ensure_ascii=False), '', 'Fix 4, colony names; Fix 8, D-245: DE moved off the line between the lower counties and Maryland')

# - SOUTH CAROLINA (View 1's leader label, Fix 7) began where the North Carolina-South Carolina line, now drawn on View 1, reaches the coast at
#   1280x720: the name moves 0.25 degrees east, further out to sea, its line still ends near Marion (34.0 N 79.3 W). Its line passes a few pixels from the coastal end of the border at 1440x900 and 1920x1080; a point further south (Kingstree) or level inland (Conway) put the line over the Georgetown flag (tried 14 Dec).
setting('stepper.1.name_leader', json.dumps({'SOUTH CAROLINA': [-76.35, 33.75, -79.3, 34.0]}), '',
        'D-210 (Fix 4): option (1), the leader-line label; Fix 7; Fix 8, D-245: moved 0.25 degrees east, clear of the end of the North Carolina line')

data_io.save()
print('Fix 8 rows written')
