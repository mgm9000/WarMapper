"""The road from Newcastle to Petersburg says that no map read shows it (D-458; Morgan, 31 Dec 2026: "Do (a)"). Prompt 5 of
claude/decision-register-31dec-prompts.md, Opus.

  python3 pipeline/road_newcastle_petersburg_2026_12_31.py        (from the repo's root; needs shapely and scipy; safe to run again)

SB76-ROAD-FALMOUTH-PETERSBURG in data/recon/seaboard-1776.geojson was recorded as traced from Sayer & Bennett (S241) all the way. On the full scan
(IIIF p16829coll42:2, read 24 and 31 Dec 2026) they draw it from Falmouth to Newcastle only; from there their road goes toward Williamsburg. This
script cuts the line in two at its bend nearest Newcastle, and moves no point:

  - SB76-ROAD-FALMOUTH-PETERSBURG keeps its id and `traced`, and ends at Newcastle. Its name and basis say so.
  - SB76-ROAD-NEWCASTLE-PETERSBURG is the rest: `interpolated` ("not on any map"), low, 25 km, its basis opening "Inferred: not on any map read".
  - SB76-ROAD-RICHMOND-SPUR now leaves the second part. Its basis names it; its line, method and figures are the same.

The words, the figures and the place of the cut are kept once, where the roads are made: NOT_DRAWN and ROAD_SURE in
pipeline/recon/seaboard_1776_2026_12_10.py. This script runs that script's own road step and takes the two records from it; it runs after the
spur (24 Dec) and the figures (27 Dec), whose scripts name the new road too. It stops if a point would move or any other line would change.

The rows that go with it (the four copies of the ride's two routes, the road layer's note and the map's note) are in
pipeline/changes/2026-12-31-road-newcastle-petersburg.csv, applied by tools/apply_changes.py.
"""
import json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'pipeline', 'recon'))
import seaboard_1776_2026_12_10 as SB

FILE = os.path.join(ROOT, 'data', 'recon', 'seaboard-1776.geojson')
FIRST, SECOND, SPUR = 'SB76-ROAD-FALMOUTH-PETERSBURG', 'SB76-ROAD-NEWCASTLE-PETERSBURG', 'SB76-ROAD-RICHMOND-SPUR'
WAS = "this map's road from Falmouth to Petersburg, north"
NOW = "this map's road from Newcastle to Petersburg (SB76-ROAD-NEWCASTLE-PETERSBURG, itself inferred), north"

G = json.load(open(FILE, encoding='utf-8')); was = {f['properties']['id']: json.dumps(f) for f in G['features']}
SB.roads(); made = {f['properties']['id']: json.loads(json.dumps(f)) for f in SB.FEATURES}
line = lambda f: f['geometry']['coordinates']
ids = [f['properties']['id'] for f in G['features']]; i = ids.index(FIRST)
old = line(G['features'][i]) + (line(G['features'][i + 1])[1:] if SECOND in ids else [])
assert line(made[FIRST])[-1] == line(made[SECOND])[0] and line(made[FIRST]) + line(made[SECOND])[1:] == old, 'a point of the road would move'
G['features'][i:i + (2 if SECOND in ids else 1)] = [made[FIRST], made[SECOND]]
spur = next(f for f in G['features'] if f['properties']['id'] == SPUR)
assert line(spur)[0] in line(made[SECOND]) and line(spur)[0] not in line(made[FIRST]), 'the spur does not leave the second part'
spur['properties']['basis'] = spur['properties']['basis'].replace(WAS, NOW); assert NOW in spur['properties']['basis']
now = {f['properties']['id']: json.dumps(f) for f in G['features']}
assert {k for k in now if now[k] != was.get(k)} <= {FIRST, SECOND, SPUR} and set(was) - set(now) == set() and len(now) == len(G['features']), 'another line would change'
with open(FILE, 'w', encoding='utf-8') as f: json.dump(G, f, separators=(',', ':'))
print('%s: %d points, to %s; %s: %d points' % (FIRST, len(line(made[FIRST])), line(made[FIRST])[-1], SECOND, len(line(made[SECOND]))))
