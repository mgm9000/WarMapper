"""Trenton opens on the reconstructed 1776 map; Faden's 1777 plan moves to the i button (24 Dec 2026).

Morgan, 24 Dec 2026, 13:55 PT, asked A (make it the default), B (keep Faden) or C (fix first): "A" (D-459). So:
- the new map (base r76t) comes on to the Type of map menu, and the page opens on it by SR-02;
- Faden (base fd) goes off the menu and is offered in the map details with a note (SR-15); his sheet as printed is still behind the 1:1 button on it;
- the words that sent a reader to "the 1777 map" name the new one, and the note on the printed sheet says how to go back now.

No unit, position, route or event row is touched. Run once, from the repo root, after pipeline/trenton_recon_2026_12_24.py: python3 pipeline/trenton_recon_default_2026_12_24.py
"""
import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(ROOT, 'tools'))
import data_io

RW = 'Revolutionary War'; WHY = 'SR-15: one main map on the Type of map menu; the main map here is r76t (Morgan, 24 Dec 2026: "A", D-459).'
B = data_io.table(RW, 'Playback settings'); T = lambda k: ('trenton', k)
assert B.get(T('bases.6.id'), 'value') == 'r76t' and B.get(T('bases.3.id'), 'value') == 'fd' and B.has(T('bases.6.hidden')), 'run it once, after trenton_recon_2026_12_24.py'
for k in ('hidden', 'note'): B.remove(T('bases.6.' + k))   # the two rows that kept the new map off the menu go; Faden gets his own
B.add(dict(playback_id='trenton', setting='bases.3.hidden', value=True, why=WHY, **{'what it does': 'Kept off the Type of map menu: the map details offer it, with the note'}), after=T('bases.3.backdrop'))
B.add(dict(playback_id='trenton', setting='bases.3.note', value="William Faden's plan of the campaign (London, 1777), stretched to fit the ground. Places between the towns can be 2 km out. The 1:1 button on it shows the sheet as he printed it."), after=T('bases.3.hidden'))
B.set(T('bases.2.hidden'), why='SR-15: one main map on the Type of map menu (Morgan, 24 Nov 2026); the main map here is r76t since 24 Dec 2026 (D-459).')
M = data_io.table(RW, 'Maps'); OFF = M.head.index('off_note_text'); MAP = M.head.index('map_id')
for r in M.rows:
    if r[0] == 'trenton' and r[MAP] == 'wiederhold-1776' and r[OFF]:
        assert 'the 1777 map' in r[OFF]; r[OFF] = r[OFF].replace('the 1777 map', 'the 1776 map with terrain')
NOTE = M.head.index('note')
for r in M.rows:
    if r[0] == 'trenton' and r[MAP] == 'faden-1777-sheet' and r[NOTE]:
        assert 'Press 1777 map to go back.' in r[NOTE]; r[NOTE] = r[NOTE].replace('Press 1777 map to go back.', 'To go back, press the i button and choose 1777 map.')
data_io.save(); print('Trenton opens on r76t; fd is in the map details')
