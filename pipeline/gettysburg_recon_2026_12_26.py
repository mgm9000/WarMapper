"""Gettysburg: the rows of the reconstructed 1863 map, part 3 (26 Dec 2026): what the park's own inventory of the first day's ground adds. Morgan supplied it (Gettysburg Day 1/cli-first-day-ufcb.pdf).

One new source (S303), one new layer (the rail breastwork at the seminary), and the texts that said the wall was a guess and that no field work was drawn. No unit, position, route or event row is touched.
The features come from pipeline/recon/gettysburg_1863_cover.py. Run once, from the repo root, after that script: python3 pipeline/gettysburg_recon_2026_12_26.py
"""
import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(ROOT, 'tools'))
import data_io
SN, CW, RID, PB = 'Sources and notes', 'U.S. Civil War', 'gettysburg-1863', 'gettysburg'
S = data_io.table(SN, 'Sources'); L = data_io.table(CW, 'Recon layers'); R = data_io.table(CW, 'Reconstructions')
URL = 'https://www.npshistory.com/publications/gett/cli-first-day-ufcb.pdf'
S.add({'source_id': 'S303', 'title': 'Cultural Landscapes Inventory: First Day, Union 1st Corps Battlefield, Gettysburg National Military Park', 'author': 'National Park Service (prepared by Jeff Killion, Olmsted Center for Landscape Preservation)', 'date': '2021', 'type': 'Modern: the park\'s inventory of the ground, field by field, as it was in 1863 and is now',
       'citation': '105 pages; page numbers here are those printed on the pages (the file runs two ahead). It rests on the park\'s Cultural Landscape Report of 2021 (SUNY ESF) and the National Register nomination of 2004. Figure 4, p. 40, is Kathy Georg Harrison\'s map of the ground in 1863', 'page verified?': 'yes (read)', 'url': URL,
       'rights': 'National Park Service. Cited, not hosted: figure 4 was edited by SUNY ESF, and its terms are not stated.', 'notes': 'Figure 4 laid on Warren\'s sheet (S300) by matching fences: 3.4 m at the median (pipeline/recon/gettysburg_1863_ink/12_park_inventory.py). It also names breastworks of Gamble\'s brigade on 1 July in a field of McPherson\'s, without a line, and Confederate works of 4 July.',
       'used_for': 'GETT', 'kind': 'report', 'war': 'ACW', 'rights_status': 'facts only', 'may_host': 'no: link and cite', 'rights_checked': '2026-12-26', 'site': 'npshistory.com', 'local_copy': 'Gettysburg Day 1/cli-first-day-ufcb.pdf'})
L.add(dict(recon_id=RID, layer_id='works', order=11, title='The rail breastwork at the seminary', kind='detail', source_id='S303', link=URL, link_label='The park\'s inventory (PDF)', method='interpolated', confidence='low',
           how_read='The inventory puts it along the west edge of the seminary grove; the grove\'s edge is read off the map of 1863 printed in it. Where the work began and ended is not known. Drawn on 1 July only.', review_status='Needs review', **{'from': '1863-07-01', 'to': '1863-07-01'}))
def swap(t, k, c, a, b): v = t.get(k, c); assert v.count(a) == 1, (a, v); t.set(k, **{c: v.replace(a, b)})
key = lambda t, **d: tuple(d[k] for k in t.key)
F, W = key(L, recon_id=RID, layer_id='fences'), key(L, recon_id=RID, layer_id='woods'); K = key(R, playback_id=PB, recon_id=RID)
swap(L, F, 'how_read', 'The wall on Oak Ridge is a guess, and says so.', 'The wall on Oak Ridge is from the park\'s inventory of the ground (S303).')
swap(L, W, 'how_read', 'The tree marks come in close up;', 'McLean\'s grove, on the east slope of Oak Ridge, and what the thicket on Oak Hill was, are from the park\'s inventory of the ground (S303). The tree marks come in close up;')
swap(R, K, 'notes', 'No field works are drawn: the park\'s layer has 38 without a date, and Warren says many were dug after the fighting. The rail barricade at the seminary (1 July) is left off, because no source gives its line.',
     'One field work is drawn, the rail breastwork at the seminary (1 July), along the edge of the grove. The park\'s layer has 38 more without a date, and Warren says many were dug after the fighting: they are left off. So are the breastworks of Gamble\'s brigade (1 July), because no source gives their line.')
data_io.save(); print('done')
