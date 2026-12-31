"""How sure the seaboard roads are (D-256 (audit); Morgan, 27 Dec 2026: "Move forward with recommendation"). Prompt 5 of
claude/decision-register-27dec-prompts.md, Opus.

  python3 pipeline/seaboard_road_precision_2026_12_27.py        (from the repo's root; needs shapely and scipy; safe to run again)

Every main road of data/recon/seaboard-1776.geojson said it was good to 15 km. The fit that carried the roads to the ground is worse than that
south of Pennsylvania (pipeline/georef/sb1776_fit.json, each town left out in turn: about the Chesapeake a median 24.3 km, Baltimore 32.1; Hillsborough
31.0). This script changes `precision_m` and `basis` on eight roads, and nothing else in the file; it stops if anything else would change.

  - Seven roads take 25 or 30 km, each with its reason in its basis. The figures and reasons are kept once, where the roads are made: ROAD_SURE in
    pipeline/recon/seaboard_1776_2026_12_10.py.
  - The spur to Richmond (D-457) goes to 25 km. Its own basis says it is no surer than the road it leaves, SB76-ROAD-FALMOUTH-PETERSBURG, so it
    follows that road. pipeline/richmond_spur_siege_phone_2026_12_24.py, which writes it, says the same. Since 31 Dec 2026 (D-458) that road is
    two lines, and the spur leaves the second, SB76-ROAD-NEWCASTLE-PETERSBURG (LEAVES, below), which is good to 25 km as well.
  - New York to Philadelphia and Philadelphia to York keep 15 km: New Jersey and Pennsylvania fit to a median of 10.8 km.

Three texts said the roads were good to 3 km in southside Virginia and about 25 km about the Chesapeake, which no longer agrees with the roads' own
records: the About text of the lead-up and of the retired brief, and the note on the map's road layer.
"""
import copy, json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(ROOT, 'tools'), os.path.join(ROOT, 'pipeline', 'recon')]
import data_io
from seaboard_1776_2026_12_10 import ROAD_SURE

FILE = os.path.join(ROOT, 'data', 'recon', 'seaboard-1776.geojson')
SPUR, LEAVES = 'SB76-ROAD-RICHMOND-SPUR', 'SB76-ROAD-NEWCASTLE-PETERSBURG'   # until 31 Dec 2026 SB76-ROAD-FALMOUTH-PETERSBURG
text = open(FILE, encoding='utf-8').read(); G = json.loads(text); before = copy.deepcopy(G)
P = {f['properties']['id']: f['properties'] for f in G['features']}
for rid, (sure, why) in ROAD_SURE.items():
    p = P['SB76-' + rid.upper()]
    p['precision_m'] = sure
    if why not in p['basis']: p['basis'] += why
P[SPUR]['precision_m'] = P[LEAVES]['precision_m']
P[SPUR]['basis'] = P[SPUR]['basis'].replace('which is good to about 15 km.', 'which is good to about 25 km.')
assert P[SPUR]['basis'].endswith('good to about %d km.' % (P[LEAVES]['precision_m'] / 1000))

# nothing but the two fields, on these eight roads alone
ours = {'SB76-' + r.upper() for r in ROAD_SURE} | {SPUR}; check = copy.deepcopy(G)
for f, old in zip(check['features'], before['features']):
    if f['properties']['id'] in ours:
        for k in ('precision_m', 'basis'): f['properties'][k] = old['properties'][k]
assert check == before, 'more than precision_m and basis would change'
with open(FILE, 'w', encoding='utf-8') as f: json.dump(G, f, separators=(',', ':'), ensure_ascii='\\u' in text)


def swap(T, key, col, old, new):
    cur = T.get(key, col)
    if old in cur: T.set(key, **{col: cur.replace(old, new)})
    else: assert new in cur, 'the text of %s has changed: look before editing it' % (key,)


S = data_io.table('Revolutionary War', 'Playback settings')
for page in ('greene-lead-up-1780', 'greene-operational-brief'):
    swap(S, (page, 'about'), 'value', 'good to 3 km in southside Virginia and to about 25 km about the Chesapeake.',
         'good to about 15 km from New York to Philadelphia and York, and to 25 to 30 km south of there.')
swap(data_io.table('Revolutionary War', 'Recon layers'), ('seaboard-1776', 'roads'), 'how_read', 'good to about 3 km in southside Virginia and 25 km about the Chesapeake.',
     'good to about 15 km from New York to Philadelphia and York, and to 25 to 30 km south of there (each road\'s own record says why).')
print(data_io.save())
