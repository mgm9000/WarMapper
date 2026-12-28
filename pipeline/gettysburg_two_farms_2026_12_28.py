"""Gettysburg: two farms missing from the 1863 map (D-527, 28 Dec 2026): Wm. Culp's, at the south-east edge of the town, and M. Bushman's, well south of the first day's field.

The buildings are read off Warren's sheet (pipeline/recon/gettysburg_1863_ink/picks.py says why they had been missed) and drawn by pipeline/recon/gettysburg_1863_cover.py, which reads the names on the map from `Labels`:
run this first, once, from the repo root, then that. One name on the map (Culp's) and one sentence of the houses layer. No unit, position, time, route or event row is touched.
"""
import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(ROOT, 'tools'))
import data_io
CW = 'U.S. Civil War'; G = data_io.table(CW, 'Labels'); L = data_io.table(CW, 'Recon layers')
G.add(dict(playback_id='gettysburg', text="Wm. Culp's", lat=39.8291, lon=-77.22372, level=1, kind='landmark', show='recon'))
k = tuple(dict(recon_id='gettysburg-1863', layer_id='houses')[c] for c in L.key); a, b = 'The farms of the first day\'s fight can be tapped,', 'The farms of the first day\'s fight can be tapped, and M. Bushman\'s to the south,'
v = L.get(k, 'how_read'); assert v.count(a) == 1; L.set(k, how_read=v.replace(a, b))
data_io.save(); print('done')
