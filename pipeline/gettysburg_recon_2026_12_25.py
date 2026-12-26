"""Gettysburg: the rows of the reconstructed 1863 map, part 1 (25 Dec 2026; claude/gettysburg-recon-prompts.md, Prompt 2). A trial: the map is offered from the i button only; Gettysburg still opens on Bachelder's 1876 map.

Morgan's answers (25 Dec 2026, on a card; D-500 to D-503): the look is "Right as it is"; woods "Green tint, trees close up" (Prompt 3); the ground "Warren's sheet plus north"; the units read off the 1876 map are moved in Prompt 5.

No unit, position, route or event row is touched. The features themselves come from pipeline/recon/gettysburg_1863.py. Source ids start at S300, clear of a Trenton session at work the same evening.
Run once, from the repo root, after that script: python3 pipeline/gettysburg_recon_2026_12_25.py
"""
import json, math, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0] = [os.path.join(ROOT, 'tools'), os.path.join(ROOT, 'pipeline', 'georef')]
import data_io
import numpy as np
from shapely.geometry import LineString, Point
import gettysburg_warren_fits as W


def rows(T): return [dict(zip(T.head, r)) for r in T.rows]


SN, CW, RID, PB = 'Sources and notes', 'U.S. Civil War', 'gettysburg-1863', 'gettysburg'
F = json.load(open(os.path.join(ROOT, 'data', 'recon', RID + '.geojson'), encoding='utf-8'))['features']

# ---- sources
LOC = 'No known restriction: the Library of Congress lists it as free to use and reuse, with no rights advisory (item page read 25 Dec 2026). Credit: Library of Congress, Geography and Map Division.'
S = data_io.table(SN, 'Sources'); U = data_io.table(CW, 'Source uses')
NEW = (dict(source_id='S300', title='Battle field of Gettysburg', author='Gouverneur K. Warren, U.S. Army Corps of Engineers (surveyed under him; revised on the ground by P. M. Blake)', date='1868-69; revised 1873', type='Primary-era map: army survey of the ground, without troops',
            citation='Scale 1:12,000, contours every 4 feet. Library of Congress, Geography and Map Division, item 99448794 (cw0353500); scan 8,878 x 9,845 pixels', url='https://www.loc.gov/item/99448794/', rights=LOC, rights_status='public domain', may_host='yes, with credit', site='loc.gov',
            notes='The base Bachelder printed his troops on (S18). Laid on today\'s ground by 34 places with a gentle bend: 11 m at the median, 68 m at worst (the far south-west), each place left out in turn; 6.5 m at the median against 620 places along the roads (pipeline/georef/gettysburg_warren_fits.py). His sheet says objects are shown as near as possible as they were at the battle; park historians treat it as the ground of 1868.'),
       dict(source_id='S301', title='Map of Adams Co., Pennsylvania', author='G. M. Hopkins', date='1858', type='Primary-era map: county wall map', citation='Library of Congress, Geography and Map Division, item 2004629149 (la000697); scan 16,639 x 11,740 pixels', url='https://www.loc.gov/item/2004629149/',
            rights=LOC, rights_status='public domain', may_host='yes, with credit', site='loc.gov', notes='Five years before the battle. It says which roads there were north and west of Warren\'s sheet; it cannot place them (67 m at the median, 228 m at worst, each place left out in turn; pipeline/georef/gettysburg_hopkins_fit.py).'),
       dict(source_id='S302', title='Gettysburg National Military Park: the 1863 landscape layers (streams, wide streams, railroad, streets, ground cover, trees, fences, earthworks)', author='National Park Service, Gettysburg National Military Park (compiled by Curt Musselman)', date='1999', type='Modern dataset: the ground of 1863 as compiled by the park',
            citation='NPS DataStore records 1032539, 1032541, 1032542, 1032546, 1032553, 1032563, 1032565, 1032567, 1032570 (shapefiles, 1927 grid). Base map details for the park\'s General Management Plan of June 1999, made from photographs, the Warren maps of 1868 to 1869 and other period maps', url='https://irma.nps.gov/DataStore/Reference/Profile/1032563', rights='U.S. government work; access constraints "None"; no licence or credit line stated. Credited to the National Park Service.',
            rights_status='public domain (U.S. government work)', may_host='yes, with credit', site='irma.nps.gov', local_copy='Gettysburg Day 1/records-*/', notes='Taken off the 1927 grid and corrected onto today\'s roads: 3.5 m at the median, 17 m at the 90th percentile (park() in pipeline/georef/gettysburg_warren_fits.py). The layer called street63 in record 1032565 is the streams; the streets are in 1032567.'))
for r in NEW:
    S.add(dict(r, **{'page verified?': 'yes (image)' if r['source_id'] != 'S302' else 'yes (files read)', 'used_for': 'GETT', 'kind': 'map' if r['source_id'] != 'S302' else 'dataset', 'war': 'ACW', 'rights_checked': '2026-12-25'}))
    U.add(dict(source_id=r['source_id'], title=r['title'], campaign_id='ACW-GETT', playback_id=PB, notes='The reconstructed 1863 map only (25 Dec 2026)'))
if not any(u['source_id'] == 'S39' and u['playback_id'] == PB for u in rows(U)): U.add(dict(source_id='S39', title=S.get('S39', 'title'), campaign_id='ACW-GETT', playback_id=PB, notes='Today\'s lines of the old roads on the reconstructed 1863 map; extract of 25 Dec 2026, 39.76 to 39.93 N (25 Dec 2026)'))

# ---- the reconstruction and its layers
data_io.table(CW, 'Reconstructions').add(dict(playback_id=PB, recon_id=RID, title='Gettysburg, July 1863: a WarMapper reconstruction', label='1863 (reconstructed)', file='data/recon/gettysburg-1863.geojson', style='period-1899', made='2026-12-25', review_status='Needs review',
    about='This is a WarMapper reconstruction, not a period map. The roads, lanes, streets and railroad are those of the army\'s own survey under G. K. Warren, made in 1868 and 1869 and revised in 1873. His sheet says it shows things as near as possible as they were at the battle, but it is the ground of five years later. It fits today\'s ground to about 11 m in the middle case; '
          'where today\'s road still lies on his line, today\'s road is drawn. North of his sheet, above about 39.857 N, an 1858 county map says which roads there were, and they are drawn on today\'s lines. The runs are the Park Service\'s, compiled from old photographs and Warren\'s maps. '
          'West of the depot the railroad was a graded bed without track. The ground itself is today\'s. Woods, fences and houses are not drawn yet. Nothing here has been checked by a historian.',
    notes='Good to about 20 m: the field of the first day, the town and the north of Warren\'s sheet. About 30 m elsewhere on it, and up to 70 m in the far south-west, beyond the Black Horse Tavern. The roads north of it rest on today\'s map, and the smaller runs there are left off. '
          'Left off because they came after the battle: the National Cemetery, the park avenues, US 15, the Springs road and its horse railroad. Not yet drawn: woods, orchards, fences, houses, field works, mill dams. The units on this map were read off Bachelder\'s 1876 map and have not been moved: some stand up to about 75 m from their true ground.',
    credit='WarMapper reconstruction from G. K. Warren, 1868 to 1873, and G. M. Hopkins, 1858 (Library of Congress, Geography and Map Division), and the 1863 layers of Gettysburg National Military Park (National Park Service); roads that keep their old lines from OpenStreetMap contributors'))
L = data_io.table(CW, 'Recon layers'); WR = ('S300', S.get('S300', 'url'), 'Warren (1868-73)'); NP = ('S302', S.get('S302', 'url'), 'Park Service 1863 layers')
for i, (lid, title, kind, src, meth, how) in enumerate((
        ('pikes', 'The pikes and roads that meet at the town', 'road', WR, 'traced', 'Today\'s road where it lies on Warren\'s line (6.5 m at the median), his own line where it does not: the Fairfield road by the Black Horse Tavern, and the Mummasburg and Harrisburg roads where they enter the town. Beyond his sheet, Hopkins\'s 1858 map says the road was there and today\'s line is drawn.'),
        ('roads', 'Cross roads', 'road', WR, 'traced', 'As the pikes.'),
        ('lanes', 'Farm lanes', 'road', WR, 'traced', 'Read by eye off Warren\'s sheet laid on the ground. The main ones only; many short lanes are left off.'),
        ('streets', 'The streets and alleys of the town', 'road', WR, 'traced', 'Warren\'s streets on today\'s lines; the alleys and the Diamond from the park\'s layer of the 1863 borough.'),
        ('railroad', 'The railroad and the unfinished bed', 'rail', WR, 'traced', 'Track from the depot east, the graded bed only to the west.'),
        ('water', 'Creeks and runs', 'stream', NP, 'AI-extracted', 'Lifted by program from the park\'s layer: both banks where it draws them, else one line. North of it, today\'s larger streams.')), 1):
    L.add(dict(recon_id=RID, layer_id=lid, order=i, title=title, kind=kind, source_id=src[0], link=src[1], link_label=src[2], method=meth, confidence='medium', how_read=how, review_status='Needs review', **{'from': '1863-07-01', 'to': '1863-07-03'}))

# ---- names: the period name only, one to a place (SR-38), on this map only
G = data_io.table(CW, 'Labels'); had = {r['text']: r for r in rows(G) if r['playback_id'] == PB and r['kind'] in ('hill', 'ridge', 'area')}
def add(text, lat, lon, level, kind, angle=None, rough=None): G.add(dict(playback_id=PB, text=text, lat=round(float(lat), 6), lon=round(float(lon), 6), angle=angle, level=level, kind=kind, show='recon', approximate='yes' if rough else None))
def on(fid, x, y, text, level, kind='road'):
    """A name laid along a line, at its nearest point to a place (metres from the Diamond), turned as the line runs there."""
    best = None
    for f in F:
        p = f['properties']
        if not (p['id'].startswith('GET63-' + fid) or p.get('name') == fid): continue
        g = f['geometry']; C = g['coordinates']; C = [C] if g['type'] == 'LineString' else C
        for c in C:
            c = np.array(c); l = LineString(W.xy(c[:, 1], c[:, 0])); d = l.distance(Point(x, y))
            if best is None or d < best[0]: best = (d, l)
    d, l = best; assert d < 600, (fid, text, d); s = l.project(Point(x, y)); h = min(110, l.length / 2); a, m, b = (l.interpolate(min(max(q, 0), l.length)) for q in (s - h, s, s + h))
    an = -math.degrees(math.atan2(b.y - a.y, b.x - a.x)); an = an - 180 if an > 90 else an + 180 if an < -90 else an; la, lo = W.latlon([(m.x, m.y)])[0]; add(text, la, lo, level, kind, round(an))
def at(x, y, text, level, kind): la, lo = W.latlon([(x, y)])[0]; add(text, la, lo, level, kind)
for text, q in (('Chambersburg Pike', ('CHAMBERSBURG', (-5700, 3130, 0), (-4000, 2080, 0), (-2000, 880, 0), (-900, 240, 1))), ('Fairfield road', ('FAIRFIELD', (-5600, -1430, 0), (-3000, -840, 0), (-1600, -340, 0))), ('Baltimore Pike', ('BALTIMORE', (650, -1480, 0), (1950, -3000, 0), (3800, -4800, 0))),
                ('York pike', ('YORK', (900, 360, 1), (2000, 1120, 0), (3600, 1950, 0))), ('Hanover road', ('HANOVER', (2000, -340, 0), (3800, -1100, 0))), ('Carlisle road', ('CARLISLE', (-10, 1450, 0), (-230, 2420, 0), (-900, 5100, 0))), ('Harrisburg road', ('HARRISBURG', (480, 1130, 1), (1050, 2080, 0), (2300, 4500, 0))),
                ('Mummasburg road', ('MUMMASBURG', (-640, 1190, 1), (-1500, 2090, 0), (-3500, 4300, 0))), ('Hunterstown road', ('HUNTERSTOWN', (1720, 1500, 0), (3400, 3650, 0))), ('Emmitsburg road', ('EMMITSBURG', (-700, -1990, 0), (-1850, -4000, 0))), ('Taneytown road', ('TANEYTOWN', (0, -2200, 0), (60, -4700, 0))), ('Table Rock road', ('TABLE-ROCK', (110, 2350, 1), (240, 5200, 0)))):
    for x, y, lv in q[1:]: on('RD-' + q[0], x, y, text, lv)
for fid, x, y, text in (('LN-SEMINARY', -1150, 130, 'Seminary lane'), ('LN-LONG', -600, -880, 'Long Lane'), ('RD-GRANITE', 600, -2920, 'Granite Schoolhouse lane'), ('RD-CHAMBERSBURG', -260, 0, 'Chambersburg Street'), ('RD-YORK', 190, 3, 'York Street'), ('RD-CARLISLE', 0, 330, 'Carlisle Street'), ('RD-BALTIMORE', 0, -380, 'Baltimore Street'),
                        ('ST-WASHINGTON', -190, -400, 'Washington Street'), ('ST-STRATTON', 185, 330, 'Stratton Street'), ('ST-MIDDLE', 250, -130, 'Middle Street'), ('ST-HIGH', -330, -262, 'High Street'), ('BED', -3300, 1880, 'railroad bed'), ('BED', -1900, 1010, 'railroad bed'), ('RAIL', 640, 330, 'Gettysburg and Hanover Railroad'), ('RAIL', 2300, 1800, 'Gettysburg and Hanover Railroad')): on(fid, x, y, text, 1)
for nm, q in (('Willoughby Run', ((-2450, 2900, 0), (-2140, 560, 0), (-2960, -1650, 0), (-3500, -4500, 1))), ('Rock Creek', ((330, 2150, 0), (1140, -350, 0), (1850, -3900, 0), (900, 3500, 0))), ('Marsh Creek', ((-5450, 500, 0), (-4400, -2700, 0), (-4100, -4200, 0), (-5600, 4000, 1))), ('Stevens Run', ((-700, -420, 1), (520, 520, 1))), ('Plum Run', ((-700, -3500, 1),)), ('White Run', ((2800, -4600, 1),))):
    for x, y, lv in q: on(nm, x, y, nm, lv, 'water')
at(0, 0, 'Gettysburg', 0, 'town'); add('Mummasburg', 39.8855, -77.2900, 0, 'town')
for text, new in (('Herr Ridge', None), ('McPherson Ridge', None), ('Oak Ridge', None), ('Cemetery Ridge', None), ('Oak Hill', None), ("Barlow's Knoll", "Blocher's Knoll"), ("Benner's Hill", None), ("Culp's Hill", None), ('Cemetery Hill', None), ('Little Round Top', None), ('Big Round Top', 'Round Top'), ('Powers Hill', None), ('Wolf Hill', None), ("Devil's Den", None), ('The Peach Orchard', 'Peach Orchard'), ('Railroad Cut', 'railroad cut')):
    r = dict(had[text]); r['lat'] = 39.8035 if text == 'Cemetery Ridge' else r['lat']   # further south along the crest: zoomed out, a ridge's name slides to find room, and this one slid over the town
    add(new or text, r['lat'], r['lon'], int(r['level']), r['kind'], int(r['angle']) if r['angle'] not in (None, '') else None)
for r in [r for r in rows(G) if r['playback_id'] == PB and r['text'] == 'Seminary Ridge' and r['show'] != 'recon' and r['kind'] == 'ridge']: add('Seminary Ridge', r['lat'], r['lon'], int(r['level']), 'ridge', int(r['angle']))
for x, y, text in ((-2627, 1261, 'Herr Tavern'), (354, 1014, 'almshouse'), (-827, 1621, "McLean's"), (-1252, 1761, "Forney's"), (-627, 1175, "Hagy's"), (-755, 2564, "Cobean's"), (845, 1797, "Benner's"), (-2454, -50, "Harman's"), (-2104, -232, "Herbst's"), (-1188, 441, "Thompson's"), (155, -1361, 'Evergreen Cemetery')): at(x, y, text, 1, 'landmark')
for la, lo, text in ((39.832160, -77.244382, 'Lutheran Seminary'), (39.834962, -77.234236, 'Pennsylvania College'), (39.836966, -77.251355, "McPherson's"), (39.819049, -77.283887, 'Black Horse Tavern')): add(text, la, lo, 1, 'landmark')

# ---- the base: in the i button, not on the menu; the 1876 map stays the opening map
B = data_io.table(CW, 'Playback settings'); why = 'A trial (Morgan, 24 and 25 Dec 2026, claude/gettysburg-recon-prompts.md): offered from the i button until he decides, in Prompt 4, whether it becomes the main map (SR-02, SR-15).'
for k, v in (('id', 'r63t'), ('label', '1863 with terrain'), ('short', '1863'), ('recon', RID), ('hidden', True), ('note', 'The ground in 1863 as WarMapper reconstructs it, with the lie of the land: roads, streets, railroad and runs from the army\'s survey of 1868 to 1873. A trial: woods, fences and houses are still to come.'),
             ('terrain', json.dumps({'zoom': 14, 'extent': [-77.418, 39.745, -77.072, 39.935], 'open_m': 40, 'smooth_m': 30, 'relief': 2, 'tint': False, 'spots_from': 13.6, 'doubt': False,
                                     'about': 'In the United States these tiles come from the USGS\'s National Elevation Dataset, a survey of the bare ground with no buildings or trees in it. Bumps narrower than about 40 m are taken off and the rest smoothed over about 30 m. Heights are in metres, good to a metre or two. This is today\'s ground, not that of 1863: '
                                              'US 15 and its ramps, the quarry and the lake east of the town, the railroad\'s cuts and banks, and the filled ground of newer streets still show in the shading.',
                                     'beyond': 'Beyond the dotted line the roads and runs stop: only today\'s relief and contours are drawn there, so the map fills the window.'}))):
    B.add(dict(playback_id=PB, setting='bases.4.' + k, value=v, **{'why': why if k == 'hidden' else None, 'what it does': 'Kept off the Type of map menu: the map details offer it, with the note' if k == 'hidden' else None}))
data_io.save(); print('done; recon names:', sum(1 for r in rows(G) if r['playback_id'] == PB and r['show'] == 'recon'))
