"""Gettysburg: the rows of the reconstructed 1863 map, part 2 (25 Dec 2026; claude/gettysburg-recon-prompts.md, Prompt 3): woods, orchards, wet ground, fences, houses. The map stays a trial, behind the i button.

No unit, position, route or event row is touched. The features come from pipeline/recon/gettysburg_1863_cover.py. No new source: Warren (S300) and the park's layers (S302) are on file.
Run once, from the repo root, after that script: python3 pipeline/gettysburg_recon_2026_12_25b.py
"""
import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(ROOT, 'tools'))
import data_io
SN, CW, RID, PB = 'Sources and notes', 'U.S. Civil War', 'gettysburg-1863', 'gettysburg'
S = data_io.table(SN, 'Sources'); L = data_io.table(CW, 'Recon layers'); R = data_io.table(CW, 'Reconstructions'); G = data_io.table(CW, 'Labels'); B = data_io.table(CW, 'Playback settings')
WR = ('S300', S.get('S300', 'url'), 'Warren (1868-73)'); NP = ('S302', 'https://irma.nps.gov/DataStore/Reference/Profile/1032539', 'Park Service 1863 ground cover'); FE = ('S302', 'https://irma.nps.gov/DataStore/Reference/Profile/1032546', 'Park Service 1863 fences')
for i, (lid, title, kind, src, conf, how) in enumerate((
        ('woods', 'Woods, orchards and single trees', 'wood', NP, 'medium', 'The park\'s 1863 layer, made from old photographs and Warren\'s maps, moved on to Warren\'s ink with the fences round it. In the strips along the west and east edges, which the park\'s layer leaves out, the woods are read by eye off Warren and are those of 1868 to 1869. The tree marks come in close up; each is a mark, not a tree that was counted.'),
        ('wet', 'Wet ground', 'marks', NP, 'medium', '22 of the 62 areas the park\'s layer calls only "other": those where Warren marks tufts of grass. The rest, brush and open or rocky ground, are left blank.'),
        ('fences', 'Fences and stone walls', 'marks', FE, 'medium', 'The park says which fences there were. Where each ran, and whether it was a worm fence, post and rail or a stone wall, is read off Warren\'s sheet by program and checked by eye: right on 85 of 93 pieces, wrong on none, left blank on 8. The wall on Oak Ridge is a guess, and says so. They come in close up.'),
        ('houses', 'Houses, barns and the blocks of the town', 'detail', WR, 'low', 'Black blocks lifted off Warren\'s sheet by program. The farms of the first day\'s fight can be tapped, with the letter he gives for brick, stone or wood. He surveyed five years after the battle; his first drawing, which marks what was not there in 1863, could not be opened.')), 7):
    L.add(dict(recon_id=RID, layer_id=lid, order=i, title=title, kind=kind, source_id=src[0], link=src[1], link_label=src[2], method='AI-extracted', confidence=conf, how_read=how, review_status='Needs review', **{'from': '1863-07-01', 'to': '1863-07-03'}))
KEY = tuple(dict(playback_id=PB, recon_id=RID)[k] for k in R.key)
about = R.get(KEY, 'about'); notes = R.get(KEY, 'notes')
a, b = 'Woods, fences and houses are not drawn yet. ', 'Not yet drawn: woods, orchards, fences, houses, field works, mill dams. '
assert a in about and b in notes
R.set(KEY, about=about.replace(a, 'The woods, orchards and fences are those the Park Service\'s historians give for 1863, set on Warren\'s lines; what kind each fence was, and the houses, are read off his sheet, so a house may be of 1868. North of his sheet no source shows woods, fences or houses, and none are drawn. '),
      notes=notes.replace(b, 'Woods in the strips along the west and east edges are Warren\'s, of 1868 to 1869. No field works are drawn: the park\'s layer has 38 without a date, and Warren says many were dug after the fighting. The rail barricade at the seminary (1 July) is left off, because no source gives its line. Not drawn: mill dams, and the fences no line of Warren\'s answers to. '))
G.add(dict(playback_id=PB, text='Herbst Woods', lat=39.8348, lon=-77.2530, level=1, kind='landmark', show='recon'))
B.set((PB, 'bases.4.note'), value='The ground in 1863 as WarMapper reconstructs it, with the lie of the land: roads, runs, woods, fences and houses from the army\'s survey of 1868 to 1873 and the Park Service\'s layers of 1863. A trial.')
data_io.save(); print('done')
