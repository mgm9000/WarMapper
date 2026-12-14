"""HIST 340 Greene lead-up, Fix 5 (Opus, 13 Dec 2026): two-second beats, the fade, the slow move to Savannah, View 4's camera.

Prompt: Fix 5 of claude/hist-340-greene-lead-up-fixes2-prompt.md in the WarMapper Project (Morgan's words of 13 Dec 2026, rows 3, 4, 7 to 10).
Decisions D-222 onward are in claude/greene-chapter-decisions-update-lead-up-fixes.md, Fix 5 section. Written against tools/data_io.py (SR-23).
Run once from the repository root:
    python3 pipeline/greene_leadup_fixes_fix5_2026_12_13.py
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


# ---- Two seconds an event (Morgan, 13 Dec: "Cycle through 1 to 6 at 2 seconds each"; View 4: "Like the previous views, cycle through the
# events with number. 2 seconds per event"). Views 2 and 4: their numbered lines (1 to 6, 1 to 5). View 1 has no numbered line (it never had
# one: its three lines are dashes), so the setting would do nothing there and is not set (D-222). View 3 stays on Greene's steady ride.
for n in (2, 4):
    setting('stepper.%d.beat_seconds' % n, 2,
            'Each numbered line its own 2-second beat: its number comes on, grows and shrinks once, its line lights, then the next',
            'Morgan, 13 Dec 2026: "Cycle through 1 to 6 at 2 seconds each"; "cycle through the events with number. 2 seconds per event" (Fix 5)')

# ---- The fade (Morgan, 13 Dec: "Fade out the red movement line of Cornwallis moving to Winnsboro"). The only red movement line of Cornwallis
# to Winnsboro on the page is View 2's line 6, the fixed line Charlotte to Winnsboro (4 px; View 1 has only the 1 px leader of his symbol,
# which points at where he stands and is not a move). Reading c: it comes on with number 6, is held, and fades over the last second of its
# beat (D-223).
setting('stepper.2.fade_routes', '["GL-CW-05"]',
        "Cornwallis's line to Winnsboro comes on with number 6 and fades out over the last second of its beat",
        'Morgan, 13 Dec 2026: "Fade out the red movement line of Cornwallis moving to Winnsboro" (reading c; Fix 5)')
setting('stepper.2.fade_seconds', 1, 'The fade takes the last second of the 2-second beat', 'Reading c: "fades away over about a second"')

# ---- The slow move to Savannah (Morgan, 13 Dec: "At the end of the sequence slowly move the map so that Savannah is in view"). One eased
# move of 6 s after the last beat, to ground that keeps the Carolinas and takes in Savannah, nothing under the box (measured at 1440x900,
# 1920x1080 and 1280x720; D-224). Back shows View 2 at its own camera. SR-58's exception is Morgan's to word.
setting('stepper.2.end_fit', '[-83.3, 31.75, -78.6, 36.3]',
        'After the last beat the camera moves once, slowly, so that Savannah is in view with the Carolinas',
        'Morgan, 13 Dec 2026: "At the end of the sequence slowly move the map so that Savannah is in view" (reading d; Fix 5)')
# Savannah has to be named when it comes into view: its mark (GLP17, as in Views 1 and 4) is added to View 2's places. Its square shows from the
# start, at the bottom edge of the first picture, and its name with it (D-224).
setting('stepper.2.places', '["GLP19", "GLP22", "GLP24", "GLP20", "GLP17"]')
setting('stepper.2.end_seconds', 6, 'The slow move takes 6 seconds, eased', 'Fix 5 brief: "suggest 6 seconds, eased"')

# ---- View 4's camera (Morgan, 13 Dec: "The map doesn't move east or west"; "Start the map with more of it in view so that the arrows don't
# go under the info box"). The 1775 map with terrain is drawn only to 84.9 W, and the map may never show past that edge; View 4's camera
# asked for ground whose left lies under the box, past that edge, so the map was pushed east toward the box and pinned there: it could
# not be dragged west at all (D-225). past_edge lets this view's map go past the edge, and the new fit shows more ground (D-226).
setting('stepper.4.past_edge', True,
        'The map may go past the edge of the 1775 terrain map, so the camera sits where the view asks and the reader can drag east and west',
        'Morgan, 13 Dec 2026: "The map doesn\'t move east or west" (reading (i); Fix 5)')
setting('stepper.4.fit', '[-83.0, 31.75, -77.7, 35.95]', why='Fix 5 (D-226): more ground in view, so the plan arrows, their words and the forces clear the box at 1440x900, 1920x1080 and 1280x720 and "cover Cross Creek: plan" clears the map buttons; was [-82.5, 31.9, -78.6, 35.85]')

data_io.save()
