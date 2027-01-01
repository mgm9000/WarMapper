"""The Annapolis cross-road comes off the 1776 seaboard map, and two roads say their map draws them in part (D-619; Morgan, 1 Jan 2027: "Remove it.").
Prompt 3 of claude/decision-register-1jan-prompts.md, Sonnet.

  python3 pipeline/road_cross_removed_2027_01_01.py        (from the repo's root; needs shapely and scipy; safe to run again)

Run it after the other scripts that write data/recon/seaboard-1776.geojson.

  - SB76-ROAD-ANNAPOLIS-CROSS is taken out. On the full scan (IIIF p16829coll42:2, read 31 Dec 2026) the line picked is the head of a river, not a
    road. No route used it.
  - SB76-ROAD-NY-PHILADELPHIA and SB76-ROAD-PHILADELPHIA-BALTIMORE say in their basis that their map draws them in part. Their lines, method,
    confidence and precision_m do not change.

The words are kept once, where the roads are made: NOT_A_ROAD and IN_PART in pipeline/recon/seaboard_1776_2026_12_10.py. This script runs that
script's own road step and takes the two bases from it. It stops if anything else in the file would change.

The words readers see that go with it are in pipeline/changes/2027-01-01-road-wording.csv, applied by tools/apply_changes.py.
"""
import copy, json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'pipeline', 'recon'))
import seaboard_1776_2026_12_10 as SB

FILE = os.path.join(ROOT, 'data', 'recon', 'seaboard-1776.geojson')
GONE = 'SB76-ROAD-ANNAPOLIS-CROSS'

text = open(FILE, encoding='utf-8').read(); G = json.loads(text); before = copy.deepcopy(G)
SB.roads(); made = {f['properties']['id']: f for f in SB.FEATURES}
assert GONE not in made, 'the road is still made'
G['features'] = [f for f in G['features'] if f['properties']['id'] != GONE]
P = {f['properties']['id']: f['properties'] for f in G['features']}
for rid, words in SB.IN_PART.items():
    fid = 'SB76-' + rid.upper(); new = made[fid]['properties']['basis']
    assert new.replace(words, '') == P[fid]['basis'].replace(words, ''), 'the basis of %s would change by more than the one sentence' % fid
    P[fid]['basis'] = new

# nothing else: the one road gone, and the basis of two
old = {f['properties']['id']: f for f in before['features']}; now = {f['properties']['id']: f for f in G['features']}
assert set(old) - set(now) <= {GONE} and set(now) <= set(old), 'another line would go or come'
for fid, f in now.items():
    a, b = copy.deepcopy(old[fid]), copy.deepcopy(f)
    if fid in {'SB76-' + r.upper() for r in SB.IN_PART}: a['properties'].pop('basis'); b['properties'].pop('basis')
    assert a == b, '%s would change' % fid
assert {k: v for k, v in G.items() if k != 'features'} == {k: v for k, v in before.items() if k != 'features'}
with open(FILE, 'w', encoding='utf-8') as f: json.dump(G, f, separators=(',', ':'), ensure_ascii='\\u' in text)
print('%d features before, %d after' % (len(before['features']), len(G['features'])))
