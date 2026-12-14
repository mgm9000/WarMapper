"""HIST 340 Greene lead-up, Fix 7 (Opus, 13 Dec 2026): Greene's route arrow, faster numbers, the box's current line, Cornwallis's move in
View 2, and SOUTH CAROLINA on View 1 by a leader-line label.

Prompt: Fix 7 of claude/hist-340-greene-lead-up-fixes3-prompt.md in the WarMapper Project (Morgan's workbook "Greene lead-up Fix 3 decisions
for Morgan.xlsx", sent 13 Dec 2026, 18:11 PT, and his words of that message). Decisions D-235 onward are in
claude/greene-chapter-decisions-update-lead-up-fixes-fix7.md. Written against tools/data_io.py (SR-23). The player options it sets are new in
this fix (app/player.js; docs/battle-file.md, views): ahead_seconds, grow_seconds, move_routes, name_leader. The box's scroll needs no setting.
Run once from the repository root:
    python3 pipeline/greene_leadup_fixes_fix7_2026_12_13.py
It is safe to run again: each change sets a cell to its new value.
"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import data_io

B = 'Revolutionary War'; PB = 'greene-lead-up-1780'


def setting(name, value, what='', why=''):
    t = data_io.table(B, 'Playback settings')
    if t.has((PB, name)): t.set((PB, name), dict(value=value, **({'what it does': what} if what else {}), **({'why': why} if why else {})))
    else: t.add({'playback_id': PB, 'setting': name, 'value': value, 'what it does': what, 'why': why})


# ---- 1. Greene's route arrow (Morgan, 13 Dec: "Greene's movement arrow appears all at once on some legs. It should consistently be appearing
# ahead of his movement, showing his route. Don't have an entire leg of his route appear at once."; reading h). The arrow runs the ground he
# will cover in the next 2 seconds of his ride, along his route and on across each stop.
setting('stepper.3.ahead_seconds', 2,
        "The arrow ahead of Greene runs the ground he covers in the next 2 seconds of his ride, along his route and on across each stop; never a whole leg",
        'Morgan, 13 Dec 2026: "It should consistently be appearing ahead of his movement, showing his route. Don\'t have an entire leg of his route appear at once." (reading h; Fix 7)')

# ---- 3. Numbers 20% faster (Morgan, 13 Dec: "Speed up Greene's movement and info highlights by 20%"; reading f, second half): 1.6 s / 1.2.
setting('stepper.3.grow_seconds', 1.33, 'Each number grows for 1.33 seconds and shrinks for 1.33 seconds (the page-wide 1.6, 20% faster)',
        'Morgan, 13 Dec 2026: "Speed up Greene\'s movement and info highlights by 20%" (reading f, second half: 1.6 s / 1.2; Fix 7)')

# ---- 5. Cornwallis moves to Winnsboro in View 2 (Morgan, workbook row 3: "Show Cornwallis move to Winnsboro, then fade out the movement line.").
# He stands at Charlotte (GL-CW-04, to 14 Oct) until number 6, crosses to Winnsboro (GL-CW-05, 29 Oct: GRH27) in its 2-second beat with the line
# drawn behind him, then the line fades over 1 second. Everyone else stays as on 2 Dec (still_at).
setting('stepper.2.move_routes', '["GL-CW-05"]',
        "At number 6 Cornwallis moves from Charlotte to Winnsboro along his route during the beat, the line drawn behind him; then the line fades. Before it he stands at Charlotte, as on 14 Oct",
        'Morgan, 13 Dec 2026, workbook row 3: "Show Cornwallis move to Winnsboro, then fade out the movement line." (overrules "View 2 shows no unit movement" for Cornwallis alone; Fix 7)')
setting('stepper.2.fade_seconds', 1, 'The line fades over 1 second once Cornwallis has reached Winnsboro (number 6\'s beat is 3 seconds: 2 to move, 1 to fade)',
        'Reading c: "fades away over about a second"; Fix 7: the fade follows the move')

# ---- 6. SOUTH CAROLINA on View 1 (D-210): a leader-line label. The name stands at sea off Cape Fear, with a thin line in the map's border ink
# to a point inside the colony near Marion (34.0 N, 79.3 W; the line with North Carolina runs at about 34.5 N there). The spot was found by a
# search of every place 0.15 degrees apart, at 1280x720, 1440x900 and 1920x1080: it is the clear spot with the shortest line at all three
# (name and line over no force, flag, number, clash, name or the box). RI (D-214) has no such spot in View 1 at 1280x720, nor in View 3 at
# 1280x720 or 1440x900 (it lies off the right edge, under the map's buttons), so RI stays undrawn, as Fix 4 left it.
setting('stepper.1.name_leader', json.dumps({'SOUTH CAROLINA': [-76.6, 33.75, -79.3, 34.0]}),
        'SOUTH CAROLINA is named at sea off Cape Fear, with a thin line to a point inside the colony (no place inside it is clear of the box, a force, a flag or a clash)',
        'D-210 (Fix 4): option (1), the leader-line label; Fix 7')

# ---- Audit of 13 Dec 2026 (Opus subagent): View 2's pane text still said "Nothing moves on this view", which workbook row 3 made untrue. Only
# that sentence changes; the rest of the text is as it was.
S = data_io.table(B, 'Summaries')
key = (PB, 'view', '1780-01-01', '1780-12-02')
old = dict(S.get(key)) if S.has(key) else None
if old:
    t = old['text'].replace('Nothing moves on this view: Gates and Cornwallis stand where they were on 2 Dec, and the line from Charlotte to Winnsboro is fixed.',
                            'Only Cornwallis moves on this view: he stands at Charlotte, as on 14 Oct, until number 6, then falls back to Winnsboro and the line fades. Gates stands where he was on 2 Dec.')
    hw = old['how written']
    if 'Fix 7' not in hw: hw += ' Fix 7 (Opus), 13 Dec 2026: Cornwallis moves at number 6 (workbook row 3); the sentence on movement changed to match.'
    S.set(key, text=t, **{'how written': hw})

data_io.save()
