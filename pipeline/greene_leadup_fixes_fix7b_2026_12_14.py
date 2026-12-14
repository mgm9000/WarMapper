"""HIST 340 Greene lead-up, Fix 7b (Opus, 14 Dec 2026): Gates's headquarters at Hillsborough in View 2, then his march to Charlotte.

Morgan, 14 Dec 2026, 06:02 PT, on the audit's question (Gates and Cornwallis both at Charlotte in View 2 during numbers 1 to 5): "Show Gates HQ
in the appropriate location prior to late November, and then show him move to CHarlotte." Decisions D-247 onward in
claude/greene-chapter-decisions-update-lead-up-fixes-fix7.md (Fix 7b section). Written against tools/data_io.py (SR-23). The player option it
sets, end_moves, is new in this fix (app/player.js; docs/battle-file.md, views). No position row changes: the rows already put the Southern
Army at Hillsborough from 20 Aug to 10 Nov (GL-SA-01, stated, medium), near Salisbury 12 to 22 Nov (GL-SA-02, inferred, low) and at Charlotte
from 25 Nov (GL-SA-03, stated, medium). Run once from the repository root:
    python3 pipeline/greene_leadup_fixes_fix7b_2026_12_14.py
It is safe to run again.
"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import data_io

B = 'Revolutionary War'; PB = 'greene-lead-up-1780'
T = data_io.table(B, 'Playback settings')


def setting(name, value, what='', why=''):
    if T.has((PB, name)): T.set((PB, name), dict(value=value, **({'what it does': what} if what else {}), **({'why': why} if why else {})))
    else: T.add({'playback_id': PB, 'setting': name, 'value': value, 'what it does': what, 'why': why})


WHY = 'Morgan, 14 Dec 2026: "Show Gates HQ in the appropriate location prior to late November, and then show him move to CHarlotte." (Fix 7b)'

# Gates stands at Hillsborough (GL-SA-01 ends 10 Nov) through numbers 1 to 6; after Cornwallis's line has faded, he marches by Salisbury
# (GL-SA-02) to Charlotte (GL-SA-03) in a beat of his own, the line drawn behind him and then faded, like Cornwallis's.
setting('stepper.2.end_moves', json.dumps([['GL-SA-02', 'GL-SA-03']]),
        'After number 6, Gates marches from Hillsborough by Salisbury to Charlotte in a beat of his own, the line drawn behind him, then faded; until then he stands at Hillsborough', WHY)
setting('stepper.2.fade_routes', json.dumps(['GL-CW-05', 'GL-SA-02', 'GL-SA-03']),
        "The lines of Cornwallis's move and of Gates's march fade once each has arrived", WHY)

# Hillsborough named on the page, so the reader sees where Gates stands; the place as on greene-carolina-campaign (CGP03)
P = data_io.table(B, 'Control places')
if not P.has('GLP38'):
    P.add({'cplace_id': 'GLP38', 'playback_id': PB, 'name': 'Hillsborough', 'kind': 'town', 'lat': 36.0736, 'lon': -79.0956, 'coord_source': 'S121',
           'coord_precision_m': 1500, 'coordinate_basis': 'As CGP03 (greene-carolina-campaign): Hillsborough Historic District (NRHP 73001363)',
           'coordinate_confidence': 'medium', 'source_ids': '', 'notes': "Fix 7b (14 Dec 2026): where Gates's headquarters stands in View 2 until his march to Charlotte"})
cur = json.loads(dict(T.get((PB, 'stepper.2.places')))['value'])
if 'GLP38' not in cur:
    cur.append('GLP38')
    T.set((PB, 'stepper.2.places'), value=json.dumps(cur))

# View 3 draws every place of the page when its list is empty (D-233), so GLP38 would appear there too and push its number 6 onto NORTH
# CAROLINA at the end of the move to Savannah (measured 14 Dec 2026). Its list is written out as the 22 places it drew before, so View 3 is
# unchanged; a place added to the page later must be added to it by hand.
before = ['GLP01', 'GLP03', 'GLP06', 'GLP07', 'GLP10', 'GLP11', 'GLP14', 'GLP19', 'GLP17', 'GLP23', 'GLP20', 'GLP21', 'GLP18', 'GLP22', 'GLP31',
          'GLP24', 'GLP32', 'GLP33', 'GLP34', 'GLP35', 'GLP36', 'GLP37']
T.set((PB, 'stepper.3.places'), value=json.dumps(before))

# D-249 moved Greene's symbol in View 1 a little (places View 1 does not draw no longer push it), so its label "Greene" touched CT (D-214's
# place, 41.55 N 72.8 W) at 1440x900 and 1920x1080. CT moves north within Connecticut, to 41.8 N 72.7 W (the line with Massachusetts runs at 42.05).
na = json.loads(dict(T.get((PB, 'stepper.1.name_at')))['value'])
if na.get('CT') != [-72.7, 41.8]:
    na['CT'] = [-72.7, 41.8]
    T.set((PB, 'stepper.1.name_at'), value=json.dumps(na))

# View 2's pane text: the sentence on movement
S = data_io.table(B, 'Summaries')
key = (PB, 'view', '1780-01-01', '1780-12-02')
row = dict(S.get(key))
old = 'Only Cornwallis moves on this view: he stands at Charlotte, as on 14 Oct, until number 6, then falls back to Winnsboro and the line fades. Gates stands where he was on 2 Dec.'
new = ('Cornwallis stands at Charlotte, as on 14 Oct, until number 6, then falls back to Winnsboro and the line fades. Gates keeps his headquarters '
       'at Hillsborough, where the army rallied after Camden; once Cornwallis has gone he marches by Salisbury to Charlotte (10 to 25 Nov), and that '
       'line fades too. Both marches are drawn as straight lines; the stop near Salisbury is inferred.')
if old in row['text']:
    hw = row['how written'] + ' Fix 7b (Opus), 14 Dec 2026: Gates at Hillsborough, then his march to Charlotte (Morgan).'
    S.set(key, text=row['text'].replace(old, new), **{'how written': hw})

data_io.save()
