"""Gettysburg opens on the reconstructed 1863 map; Bachelder's 1876 map moves to the i button (26 Dec 2026, claude/gettysburg-recon-prompts.md, Prompt 4).

Morgan, 26 Dec 2026, shown both maps side by side and asked A (the 1863 map), B (keep 1876) or C (fix first): "A: the 1863 map" (D-518).

- The new map (base r63t) comes on to the Type of map menu, and the page opens on it by SR-02.
- Bachelder's map (base old) goes off the menu and is offered in the map details with a note (SR-15).
- The settings that tied the page to the edges of the 1876 sheet follow the new map: see EDGE below.
- The words that describe the maps say what each is. The units still rest on Bachelder's map, and the text says so.

No unit, position, route, event, time or rating is touched. Run once, from the repo root: python3 pipeline/gettysburg_recon_default_2026_12_26.py
"""
import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(ROOT, 'tools'))
import data_io

CW = 'U.S. Civil War'; WHY = 'SR-15: one main map on the Type of map menu; the main map here is r63t (Morgan, 26 Dec 2026, D-518).'
B = data_io.table(CW, 'Playback settings'); G = lambda k: ('gettysburg', k)
assert B.get(G('bases.4.id'), 'value') == 'r63t' and B.has(G('bases.4.hidden')) and not B.has(G('bases.1.hidden')), 'run it once, after pull request 260'
for k in ('hidden', 'note'): B.remove(G('bases.4.' + k))      # the two rows that kept the new map off the menu go; the 1876 map gets its own
B.add(dict(playback_id='gettysburg', setting='bases.1.hidden', value=True, why=WHY, **{'what it does': 'Kept off the Type of map menu: the map details offer it, with the note'}), after=G('bases.1.fade'))
B.add(dict(playback_id='gettysburg', setting='bases.1.note', value="Bachelder's map of the first day (1876). The units on this page were read from it. It prints the whole day's troops at once."), after=G('bases.1.hidden'))

# EDGE: what followed the edges of the 1876 sheet
B.remove(G('bounds'))                                          # Fit now frames the ground the 1863 map draws (the Playbacks row, below)
B.remove(G('bases.2.clip')); B.remove(G('bases.3.clip'))       # today's map and the photographs are no longer cut to the 1876 sheet
B.set(G('modern.reach'), value=3, why='The ground is about a third wider than the 1876 sheet was, so 3 widths reach as far out as 4 did.')
B.add(dict(playback_id='gettysburg', setting='arrows.min_km', value=0.5, why='What SR-06 gave this battle on the 1876 sheet (6% of its width). The new map is wider, and without this row a march of 500 to 640 m would lose its arrow: the map changed, not the moves.',
           **{'what it does': 'Moves shorter than this get no arrow'}), after=G('modern.reach'))
P = data_io.table(CW, 'Playbacks'); P.set('gettysburg', west=-77.305, south=39.78, east=-77.18, north=39.9)      # the sheet of gettysburg-1863

# WORDS
B.set(G('about.3'), value="Main map: the ground in July 1863 as WarMapper reconstructs it, over today's relief. It is drawn from the army's survey under G. K. Warren (1868 to 1873), a county map of 1858 and the Park Service's layers of 1863. It is not a period map; the map details (i) say what each line rests on. The units do not come from it: most were read from John B. Bachelder's map of the first day (1876, Boston Public Library copy), which is in the map details too. Its printed red and blue bars show the whole day at once.")
B.set(G('about.4'), value="Current map: the USGS topographic map of today. Satellite: aerial photography from the USGS. North is up on every map, so the 1876 sheet sits about 1° askew. That sheet is laid on today's ground through 34 fixed points; on the first day's field it lies within about 8 metres of true in the middle case and 22 at most, so a unit stands on the same ground whichever map is under it.")
B.set(G('texts.stated'), value="A report, a tablet or Bachelder's 1876 map puts the unit here.")
B.set(G('found.map_read'), value="read from Bachelder's 1876 map")
data_io.save(); print('Gettysburg opens on r63t; the 1876 map is in the map details')
