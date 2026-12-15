"""HIST 340 Greene lead-up, Fix 9 (Sonnet, 15 Dec 2026): SOUTH CAROLINA inside its borders and under the symbols, and Cornwallis's label.

Morgan, 15 Dec 2026, 07:54 PT: "Place 'South Carolina' inside the borders of South Carolina. It should be underneath any unit, movement and event
symbol. Remove the arrow that points to South Carolina from the label." And: "Place the Cornwallis label and unit symbol such that 'Cornwallis' is
not overlapping events."
Run once from the repository root:
    python3 pipeline/greene_leadup_fixes_fix9_2026_12_15.py
Safe to run again: each change sets a cell to its new value, or adds a row that is not there yet. No position row, method, confidence or
precision_m is touched.
"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import data_io

B = 'Revolutionary War'; PB = 'greene-lead-up-1780'
SAID = 'Morgan, 15 Dec 2026, 07:54 PT'


def setting(name, value, what=None, why=None):
    t = data_io.table(B, 'Playback settings'); cells = {'value': value}
    if what is not None: cells['what it does'] = what
    if why is not None: cells['why'] = why
    if t.has((PB, name)): t.set((PB, name), cells)
    else: t.add(dict({'playback_id': PB, 'setting': name, 'what it does': '', 'why': ''}, **cells))


def cell(table, key, col):
    return data_io.table(B, table).get(key, col)


def names(key, add=(), drop=()):
    cur = json.loads(cell('Playback settings', (PB, key), 'value'))
    cur = [n for n in cur if n not in drop] + [n for n in add if n not in cur]
    return json.dumps(cur, ensure_ascii=False)


def name_at(key, put):
    cur = json.loads(cell('Playback settings', (PB, key), 'value')); cur.update(put)
    return json.dumps(cur, ensure_ascii=False)


# ---- 1. SOUTH CAROLINA inside its borders, no line (D-256). The names are drawn first, so they are already under every force, flag, number,
# clash mark and line; nothing is needed for "underneath" (no name_under option). The spots are the result of a search at 1280x720, 1440x900 and
# 1920x1080 (and 1366, 1536): the name's whole box inside the state's polygon, clear of the box and the screen edge, and the fewest other names,
# clash marks and symbols under it (tests/views/check_fix9.py plays every view and measures it).
setting('stepper.2.name_at', name_at('stepper.2.name_at', {'SOUTH CAROLINA': [-80.6, 33.3]}), None,
        'Fix 4; Fix 9, D-256: off the Congaree River name it sat on at every size')
setting('stepper.4.name_at', name_at('stepper.4.name_at', {'SOUTH CAROLINA': [-80.8, 33.3]}), None,
        'Fix 4; Fix 9, D-256: off the Georgetown Precinct and Congaree River names it sat on at every size')

# ---- 2. View 1: the arrow goes. The state is a small part of the screen on View 1 (the camera takes in the whole seaboard): the widest flat run
# of the state clear of the box is 133 px at 1280, 156 at 1440 and 224 at 1920 wide, and the name is 172 px. So the full name fits inside only at
# about 1700 px and wider. Until Morgan chooses (the pictures are in the outcome note), View 1 draws the abbreviation SC inside the state, like MD,
# MA, CT, NJ and DE (D-257); a spot found clear of the box, the edge and every symbol at seven sizes from 1100 to 2560.
t = data_io.table(B, 'Labels')
row = {'playback_id': PB, 'text': 'SC', 'other_name': '', 'lat': '34.7', 'lon': '-81.9', 'angle': '', 'level': '0', 'kind': 'area', 'show': 'recon', 'approximate': '', 'recon': ''}
if not any(r[0] == PB and r[1] == 'SC' and r[7] == 'area' for r in t.rows): t.add(row)
setting('stepper.1.name_at', name_at('stepper.1.name_at', {'SC': [-81.9, 34.7]}), None, 'Fix 9, D-257: SC inside South Carolina, where the full name does not fit')
setting('stepper.1.skip_names', names('stepper.1.skip_names', add=['SOUTH CAROLINA']), None,
        'Fix 3, colony names; Fix 9, D-257: View 1 draws SC, not SOUTH CAROLINA')
for n in (2, 3, 4):
    setting('stepper.%d.skip_names' % n, names('stepper.%d.skip_names' % n, add=['SC']), None, 'Fix 3, colony names; Fix 9, D-257: these views draw SOUTH CAROLINA')
data_io.table(B, 'Playback settings').remove((PB, 'stepper.1.name_leader'))   # D-258: the leader is not used by any view now; the option stays in the code

# ---- 3. Cornwallis's label (D-259). A label-only fix: the label above and to the left of his symbol, with a thin tie to it. His position rows,
# methods, confidences and precision_m are untouched. The symbol is where the rows put it, set out on the ring as before.
setting('stepper.2.label_side', json.dumps({'GL-CW': ['above', -20, -24]}), 'View 2: the side of its symbol a force\'s name is drawn on, and how far, in pixels, it is moved from there (a thin tie joins it to the symbol)',
        SAID + ': "Place the Cornwallis label ... such that \'Cornwallis\' is not overlapping events." Fix 9, D-259: clear of every event, number and clash mark at Charlotte and at Winnsboro at 1280, 1440 and 1920')

data_io.save()
print('Fix 9 rows written')
