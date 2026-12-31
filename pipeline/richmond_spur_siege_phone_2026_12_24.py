"""Two decided rows of the Decision Register (24 Dec 2026, session E of claude/decision-register-24dec-prompts.md).

  python3 pipeline/richmond_spur_siege_phone_2026_12_24.py        (from the repo's root; safe to run again)

1. D-457 (was D-257 (audit); Morgan, 24 Dec 2026: "approved"): a short spur from the Falmouth to Petersburg road to Richmond, where Greene stopped
   from 16 to 21 Nov 1780. One new line in data/recon/seaboard-1776.geojson, SB76-ROAD-RICHMOND-SPUR, inferred, low; every other line is left
   byte for byte.

   What was measured first. The audit has the road 9 km above Richmond, because Sayer & Bennett mark Westham, which lay 9 km above it, and not
   Richmond. On the ground as this map draws it that is not so: the fit ties the map's Westham to Richmond's own point (pipeline/georef/sb1776_fit.json,
   control "Westham (Richmond lies 9 km below it)"), so the fitted road passes 2.2 km east of Richmond. The spur is therefore 2.4 km long.

   Why it leaves the road where it does. tools/export_battles.py along() cuts Greene's ride from the road's points and joins Richmond to the
   nearest of them, 77.39255 W 37.52828 N, on the way in and on the way out. The spur starts at that same point, so the ride lies on it and no
   route, step or date moves. It stays north of the James, as Richmond and the road there both are (the river is 0.8 km off at its nearest).

   Seen, and not changed here (D-458, for Morgan): on the full scan (IIIF p16829coll42:2, read 24 Dec 2026) Sayer & Bennett engrave this road from
   Falmouth to Newcastle only. From Newcastle their road goes on to Williamsburg; none is drawn from Newcastle to Westham, or from Westham to
   Petersburg, though SB76-ROAD-FALMOUTH-PETERSBURG is recorded as traced from them all the way.

   Since 31 Dec 2026 (D-458 settled; pipeline/road_newcastle_petersburg_2026_12_31.py) that road is two lines, end to end where the one was. The
   spur leaves the second, SB76-ROAD-NEWCASTLE-PETERSBURG, which is inferred. ROAD and the basis below say so; the spur's two points are the same.

   Its method. A line of a reconstruction may be traced, AI-extracted or interpolated ("not on any map: a closing edge, a join",
   docs/battle-file.md); the exporter refuses `inferred`, which is a step's word. So the record says interpolated, and its name and its basis,
   which the page prints when the line is tapped, say inferred. The format is not changed for one line.

2. D-423 (c) (Morgan, 24 Dec 2026: "fix this, what is needed?"): the Siege of Carthage on a phone. In phases 8 and 9 the camera stands at 5 km,
   which on a phone is about 0.0067 screen pixels to a metre; `groups` drew a whole side as one mark below 0.008. So a phone showed "Carthage"
   and "Scipio's army" at the middle of their bodies, by the lake and in the gulf, and nobody at Nepheris, where phase 8 is fought. Set to
   0.004, as the Trebia, Trasimene, the Metaurus and Zama have had since C-5, C-7 and C-14 for the same reason.
"""
import json, math, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import data_io

# ---- 1. the spur
FILE = os.path.join(ROOT, 'data', 'recon', 'seaboard-1776.geojson')
SPUR, ROAD, RICHMOND = 'SB76-ROAD-RICHMOND-SPUR', 'SB76-ROAD-NEWCASTLE-PETERSBURG', [-77.41972, 37.53139]   # Richmond: rows GL-GR-07 and GB-GR-07
G = json.load(open(FILE, encoding='utf-8'))
ids = [f['properties']['id'] for f in G['features']]
road = G['features'][ids.index(ROAD)]
near = min(road['geometry']['coordinates'], key=lambda q: (q[0] - RICHMOND[0]) ** 2 + (q[1] - RICHMOND[1]) ** 2)   # as along() measures it
km = math.hypot((near[0] - RICHMOND[0]) * 111.32 * math.cos(math.radians(RICHMOND[1])), (near[1] - RICHMOND[1]) * 110.99)
assert near == [-77.39255, 37.52828] and 2.3 < km < 2.5, (near, km)
P = {'id': SPUR, 'layer': 'roads', 'kind': 'road', 'name': 'Spur to Richmond (inferred)',
     'desc': 'A short way from the road to Richmond, which Sayer & Bennett do not mark', 'from': '1775-01-01', 'to': '1781-12-31', 'review': 'Needs review',
     'source_id': 'S244', 'method': 'interpolated', 'confidence': 'low', 'precision_m': 25000,   # 25000 since 27 Dec 2026 (D-256), as the road it leaves; was 15000
     'basis': ("Inferred: not on any map read. Greene stopped at Richmond from 16 to 21 Nov 1780 (S244 pp. 484-485, 500-501); Sayer & Bennett (S241) mark Westham, 9 km above it, "
               "and not Richmond. Method: a straight line of 2.4 km from Richmond's point (37.53139 N, 77.41972 W) to the nearest bend of this map's road from Newcastle to "
               "Petersburg (SB76-ROAD-NEWCASTLE-PETERSBURG, itself inferred), north of the James all the way. No source read says which way he came in or went out. It is no surer than the road it leaves, which is good to about 25 km."),
     'class': 'main'}
spur = {'type': 'Feature', 'properties': P, 'geometry': {'type': 'LineString', 'coordinates': [near, RICHMOND]}}
if SPUR in ids: G['features'][ids.index(SPUR)] = spur
else: G['features'].insert(ids.index(ROAD) + 1, spur)
with open(FILE, 'w', encoding='utf-8') as f: json.dump(G, f, separators=(',', ':'))


def note(T, key, col, text):
    old = T.get(key, col)
    if text not in old: T.set(key, **{col: old.rstrip().rstrip('.') + '. ' + text})


L = data_io.table('Revolutionary War', 'Recon layers')
note(L, ('seaboard-1776', 'roads'), 'how_read', "The 2.4 km spur to Richmond (24 Dec 2026) is not from their map: it is inferred, low.")
R = data_io.table('Revolutionary War', 'Routes')
for rid, way in (('RT-GB-GR-04', 'into'), ('RT-GL-GR-04', 'into'), ('RT-GB-GR-05', 'out of'), ('RT-GL-GR-05', 'out of')):
    note(R, rid, 'notes', '24 Dec 2026 (D-457): the last stretch into Richmond lies on the spur SB76-ROAD-RICHMOND-SPUR (inferred, low).' if way == 'into' else
         '24 Dec 2026 (D-457): the first stretch out of Richmond lies on the spur SB76-ROAD-RICHMOND-SPUR (inferred, low).')

# ---- 2. the siege on a phone
S = data_io.table('Punic Wars', 'Playback settings'); KEY = ('carthage-siege', 'groups')
v = json.loads(S.get(KEY, 'value')); assert [x['side'] for x in v] == ['ROM', 'CAR'] and {x['below'] for x in v} <= {0.008, 0.004}, v
for x in v: x['below'] = 0.004
S.set(KEY, value=json.dumps(v, ensure_ascii=False),
      why=("D-423 (c), 24 Dec 2026: 0.004 (was 0.008, Session 14), as at the Trebia, Trasimene, the Metaurus and Zama, so a phone at the 5 km views of phases 8 and 9 shows "
           "the bodies at Nepheris and in the city. At 0.008 it drew one mark a side at the middle of its bodies, where nobody stood."))
print(data_io.save())
