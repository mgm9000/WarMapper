"""Morgan, 31 Dec 2026 (D-506): "Keep, add Barlow's Knoll". The 1863 map of Gettysburg keeps the names of the time; "Barlow's Knoll", the one later name, is added
under "Blocher's Knoll" because most books use it. One row on Labels, at the same point as the row for Blocher's Knoll: the player writes a second hill name at one
point as a second line under the first. The modern map's own row does not change. Labels has no row id, so this is a script and not a change file.

  python3 pipeline/barlows_knoll_2026_12_31.py        adds the row; does nothing if it is there
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'tools'))
import data_io

T = data_io.table('U.S. Civil War', 'Labels')
rows = [dict(zip(T.head, r)) for r in T.rows]
first = [r for r in rows if r['playback_id'] == 'gettysburg' and r['text'] == "Blocher's Knoll" and r['show'] == 'recon']
assert len(first) == 1, 'expected one row for Blocher\'s Knoll on the 1863 map, found %d' % len(first)
if not any(r['playback_id'] == 'gettysburg' and r['text'] == "(Barlow's Knoll)" for r in rows):
    T.add(dict(first[0], text="(Barlow's Knoll)"))
    data_io.save()
    print('added')
else:
    print('already there')
