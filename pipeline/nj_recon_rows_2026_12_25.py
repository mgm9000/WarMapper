"""The rows of the New Jersey regional map `nj-1776` (Prompt 3 of claude/trenton-four-views-prompts.md, 25 Dec 2026). READY, NOT LOADED.

A reconstruction's rows must belong to a page (tools/export_battles.py refuses rows of a page it does not know), and the two pages that will show this map are made in Prompt 4. So no sheet was touched: the map file
(data/recon/nj-1776.geojson) lies in the repo with no page using it, and every page is as it was. In Prompt 4, after the rows of the two new pages are on the Playbacks sheet, run from the repo root:

  python3 pipeline/nj_recon_rows_2026_12_25.py          adds the sources, the reconstruction, its layers and its names, owned by trenton-lead-up-1776; and prints the two settings that go with it
  python3 tools/make_relief.py --pages trenton-lead-up-1776,trenton-aftermath-1777      once the pages' `bases` rows name the map

Then, on the pages:
  - trenton-lead-up-1776 and trenton-aftermath-1777: a base with `recon` nj-1776 and `terrain` TERRAIN below. A page that does not own the map gets it, with its names, by naming it in a base.
  - trenton, from the chapter only (D-475): the same base, hidden, as the `region` of r76t. Leave `region_fade` unset: inside the Trenton sheet this map draws the Trenton map's own lines, so nothing has to give way.
S275 to S280 are Prompt 2's sources (claude/trenton-p2-sources.csv); S279 and S280 are used here and must be loaded first or with these.
"""
import json, math, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(ROOT, 'tools'))

SN, RW, RID, OWNER = 'Sources and notes', 'Revolutionary War', 'nj-1776', 'trenton-lead-up-1776'
D0, D1 = '1776-11-01', '1777-01-31'
NYHS = 'The library: free for educational or scholarly use; commercial and other uses of the image need its written permission. Cited and linked, not hosted. The survey itself is of 1778 to 1781.'
ERS = dict(author='Robert Erskine, Geographer to the Army of the United States, and assistants', type='Primary: army road survey (manuscript map)', rights=NYHS, kind='map', war='ARW', rights_status='image: educational use only', may_host='no: link and cite', rights_checked='2026-12-25', site='nyhistory.org')
ERS['page verified?'] = 'yes (image)'
NY = 'https://digitalcollections.nyhistory.org/items/'
USED = 'trenton-lead-up-1776; trenton-aftermath-1777'
SOURCES = [
    {'source_id': 'S281', 'title': 'The Province of New Jersey, Divided into East and West, commonly called the Jerseys', 'author': 'William Faden, from the survey of 1769 by Bernard Ratzer and another by Gerard Bancker', 'date': '1 Dec 1777', 'type': 'Period map (engraved)', 'citation': 'London: William Faden, 1 December 1777. Library of Congress, Geography and Map Division, G3810 1777 .F3; the scan is 6,836 x 9,502 pixels',
     'page verified?': 'yes (image)', 'url': 'https://www.loc.gov/item/74692203/', 'rights': 'The Library of Congress knows of no copyright or other restriction on it; free to use and reuse.', 'kind': 'map', 'war': 'ARW', 'rights_status': 'public domain', 'may_host': 'yes, with credit', 'rights_checked': '2026-12-25', 'site': 'loc.gov', 'local_copy': 'Historical Info/Revolutionary War/',
     'notes': 'Read on the full scan on 25 Dec 2026. Not S37, Faden\'s plan of the operations. Shows which towns, roads and rivers there were; cannot place them: laid on 46 towns, each left out in turn, a town comes back a median 3.3 km off and 9.7 km at worst (pipeline/georef/nj_1776_fits.py). Draws no road between the post road and the Allentown road. The picture is not in the repo.'},
    dict(ERS, source_id='S282', title='Contraction in the Jerseys, 1 mile an inch. No 106, A', date='about 1780', citation='New-York Historical Society, Robert Erskine-Simeon DeWitt maps, 1778-1783, No 106 A', url=NY + '137001-contraction-jerseys-1-mile-inch-no-106-s-dewitt-ab-robert-erskine-frs-geogr-us-and',
         notes='Read in the library\'s viewer on 25 Dec 2026; the date is that of the series. The surveyors\' own fair copy of their road surveys, Morristown to Somerset, Brunswick, Amboy, Elizabethtown and Newark. One shift, turn and scale holds 15 places to a median 370 m when each is left out, 1.2 km at worst (Amboy).'),
    dict(ERS, source_id='S283', title="Road from James Sippingwills thro' Slabtown, Black Horse, Crosswicks, Allantown, Hightstown and Cranbury to near the Cross Roads. No 87, G", date='1779', citation='New-York Historical Society, Robert Erskine-Simeon DeWitt maps, 1778-1783, No 87 G; image 6,962 x 5,159 pixels', url=NY + '137098-road-james-sippingwills-thro-slabtown-black-horse-crosswicks-allantown-hightstown-and',
         notes='Read in the library\'s viewer on 25 Dec 2026. Two drawings on one sheet; laid along today\'s roads each by itself, they come out at the same scale to about one per cent and lie a median 87 m and 48 m from them. The road beyond Allentown was not used.'),
    dict(ERS, source_id='S284', title='From where a road branches to Middle Bush to Princeton and a little way farther towards Trenton. No 121, A', date='1780-81', citation='New-York Historical Society, Robert Erskine-Simeon DeWitt maps, 1778-1783, No 121 A (n000268m)', url=NY + '136915-where-road-branches-middle-bush-princeton-little-way-farther-towds-trenton-no-121',
         notes='Read in the library\'s viewer on 25 Dec 2026. 43 stations lie a median 40 m, at most 290 m, from today\'s Route 27 when the survey is laid along it. Neither this sheet nor 121 B (S272) shows the back road of the night march.'),
    {'source_id': 'S285', 'title': 'Plan of Princeton, 31 December 1776 (the spy\'s sketch sent by Colonel Cadwalader)', 'author': 'John Cadwalader, from a "very intelligent young gentleman"', 'date': '1776-12-31', 'type': 'Primary: manuscript sketch map', 'citation': 'Library of Congress, Geography and Map Division, G3814.P9S3 1776 .C3; read as plate 72 in Atkinson, The British Are Coming (S276), PDF page 768',
     'page verified?': 'yes (image)', 'url': 'https://lccn.loc.gov/gm71000925', 'rights': 'The sketch is of 1776. The reproduction read is in a book in copyright and was not copied.', 'kind': 'map', 'war': 'ARW', 'rights_status': 'public domain (the sketch)', 'may_host': 'not hosted', 'rights_checked': '2026-12-25', 'site': 'loc.gov', 'local_copy': 'Historical Info/Revolutionary War/',
     'notes': 'Not to scale. Shows a road joining the post road at the Stony Brook bridge and another from it to the back of Princeton, "which may be entered any where on this side". It cannot place either.'},
    {'source_id': 'S286', 'title': 'Nova Caesarea: a Cartographic Record of the Garden State, 1666-1888: Road Maps (with John Dalley\'s map of the road from Trenton to Amboy, 1762)', 'author': 'Princeton University Library, Historic Maps Collection', 'date': 'read 2026-12-25', 'type': 'Modern: library web page on period maps', 'citation': 'Princeton University Library, Historic Maps Collection, Nova Caesarea, background maps: road maps',
     'page verified?': 'yes', 'url': 'https://static-prod.lib.princeton.edu/njmaps/background/road_maps.html', 'rights': 'In copyright (The Trustees of Princeton University). Cited, not hosted.', 'kind': 'web', 'war': 'ARW', 'rights_status': 'in copyright', 'may_host': 'no: cite', 'rights_checked': '2026-12-25', 'site': 'princeton.edu',
     'notes': 'Says that Dalley\'s road of 1762 can be followed today by Route 206 from Trenton to Princeton, Route 27 to Brunswick, Woodbridge Avenue and Amboy Avenue. The map itself was not read at full size.'},
    {'source_id': 'S287', 'title': "Markers: Washington's Route from Princeton to Morristown (Daughters of the American Revolution), and Historic River Road and River Crossing (Montgomery Township)", 'author': 'Historical Marker Database', 'date': 'read 2026-12-25', 'type': 'Modern: marker pages', 'citation': 'HMDB 62287, 33184, 46166, 16700, 8899, 8896, 8898, 166024, 8902',
     'page verified?': 'yes, for the places and the wording', 'url': 'https://www.hmdb.org/m.asp?m=46166', 'rights': 'In copyright. Cited, not hosted.', 'kind': 'web', 'war': 'ARW', 'rights_status': 'in copyright', 'may_host': 'no: cite', 'rights_checked': '2026-12-25', 'site': 'hmdb.org',
     'notes': 'Princeton, Kingston, Griggstown (the canal road and the causeway), Somerville, Pluckemin, Bernardsville and Basking Ridge. A reading of the way made in the 20th century. Read as search extracts with each marker\'s coordinates.'}]

RECON = dict(recon_id=RID, title='New Jersey, winter 1776 to 1777: a WarMapper reconstruction', label='1776 (reconstructed)', file='data/recon/nj-1776.geojson', style='period-1899', made='2026-12-25', review_status='Needs review',
    about='This is a WarMapper reconstruction, not a period map. The map of the province that Faden printed in London in 1777 shows which towns and roads there were, but it is often some kilometres out, so no line here is drawn from it. '
          'Where the Continental Army\'s own surveyors measured a road between 1778 and 1781, today\'s road is drawn if it runs beside their line. Elsewhere the line is today\'s road between the places the map of 1777 joins, and it is rated low. '
          'The back road of the night march to Princeton is on no map of the time that was read: it follows stones put up in 1914. The coast and the rivers are today\'s, with the docks and canals left out but not the landfill. The ground is today\'s, much built over. Nothing here has been checked by a historian.',
    notes='Good to about 100 to 300 m: the post road from Trenton to Brunswick, the roads by Black Horse, Crosswicks and Allentown, and inside the Trenton map\'s sheet what that map says of itself. Good to about 500 m: the roads from Brunswick to Amboy, Newark, Bound Brook, Somerset Court House, Pluckemin and Morristown. '
          'Only that there was such a road is sure, and its line may be 3 km out: the roads from Trenton to Bordentown and Crosswicks, from Bordentown and Mount Holly to Burlington, from Allentown to Princeton, and all of those in Pennsylvania. '
          'Left off because no source read places them: the road from Newark to Paulus Hook and its ferries, the roads from Pennington and from Trenton to Princeton and Allentown that the map of 1777 draws, the last part of the back road into Princeton, woods and marshes.',
    credit='WarMapper reconstruction from the road surveys of Robert Erskine and his assistants, 1778 to 1781 (New-York Historical Society), and Faden, 1777 (Library of Congress); water and roads that keep their old lines from the U.S. Geological Survey')
E1, FA, HY = ('S282', NY + '137001-contraction-jerseys-1-mile-inch-no-106-s-dewitt-ab-robert-erskine-frs-geogr-us-and', 'Erskine 106 A (New-York Historical)'), ('S281', 'https://www.loc.gov/item/74692203/', 'Faden 1777 (Library of Congress)'), ('S274', 'https://basemap.nationalmap.gov/arcgis/rest/services/USGSHydroCached/MapServer', 'USGS hydrography')
LAYERS = (
    ('roads-army', 'Roads the army\'s surveyors measured', 'road', E1, 'traced', 'medium', 'Sheets 106 A, 87 G and 121 A of 1778 to 1781, laid on the ground by one shift, turn and scale each. Their lines run a median 40 to 320 m from roads of today, and today\'s roads are drawn. The post road is also Dalley\'s of 1762.'),
    ('roads-march', 'The night march, and the way to Morristown where no survey shows it', 'road', ('S280', 'https://www.hmdb.org/m.asp?m=4057', 'The stones of 1914'), 'interpolated', 'low', 'Today\'s roads through the markers of the 20th century. No map of the time that was read shows the back road; Stryker names the places on it.'),
    ('roads-trenton', 'Roads near Trenton, from the Trenton map', 'road', ('S271', NY + '137085-road-penny-town-slacks-ferry-and-do-trenton-and-howells-ferries-no-87-b-robert-erskine', 'Erskine 87 B (1779)'), 'traced', 'medium', 'The lines of the map of Trenton, December 1776, point for point; each keeps its own source and rating.'),
    ('roads-other', 'Other roads the map of 1777 shows', 'road', FA, 'traced', 'low', 'Faden shows that there was a road between these places. He cannot place it (a median 3.3 km off), so the line is that of today\'s road between them.'),
    ('rivers', 'Rivers and creeks', 'stream', HY, 'traced', 'medium', 'Today\'s lines of the rivers and creeks that the map of 1777, the army\'s surveys or Stryker draw or name. Under lakes made since, the line runs through the middle.'),
    ('coast', 'The sea, the harbour and the tidal rivers', 'shore', HY, 'traced', 'medium', 'Today\'s shore. Docks and basins are closed; landfill is not taken off.'),
    ('boundaries', 'Colony lines', 'boundary', ('S136', 'https://www.naturalearthdata.com/', 'Natural Earth'), 'interpolated', 'low', 'Today\'s state lines and the middle of the rivers between the colonies, as on the seaboard and Trenton maps.'))

TERRAIN = {'zoom': 9, 'extent': [-76.0, 39.45, -73.2, 41.4], 'open_m': 300, 'smooth_m': 300, 'relief': 4, 'spots_from': 10.6, 'doubt': False, 'steps': [[0, 100, 500], [9.2, 50, 250], [10.6, 20, 100], [12, 10, 50]],
           'about': 'In the United States these tiles come from the USGS\'s National Elevation Dataset, a survey of the bare ground with no buildings or trees in it. Bumps narrower than about 300 m are taken off and the rest smoothed. Heights are in metres. This is today\'s ground, not that of 1776: quarries, landfill, reservoirs and the cuts of the highways still show here and there in the shading.',
           'beyond': 'Beyond the dotted line only the main rivers, the coast, the colony lines and today\'s relief are drawn, so the map fills the window.'}
NAMES_FROM = 0.02          # the page setting zoom.labels: the smaller names (level 1; there are only levels 0 and 1) come on from here, about zoom 10.2
BASE = {'id': 'nj76', 'label': '1776 with terrain', 'short': '1776', 'recon': RID, 'terrain': json.dumps(TERRAIN), 'note': 'New Jersey in the winter of 1776 as WarMapper reconstructs it, with the lie of the land: the roads the army\'s surveyors measured, the post road, the coast and the rivers.'}

T0, T1, T2 = (('Trenton', 40.2203, -74.765), ('Princeton', 40.3487, -74.6593), ('Brunswick', 40.4962, -74.4449), ('Bordentown', 40.14622, -74.71183), ('Burlington', 40.0772, -74.8590), ('Bristol', 40.0995, -74.8535), ('Philadelphia', 39.9500, -75.1480), ('New York', 40.7075, -74.0113), ('Morristown', 40.7968, -74.4815), ('Amboy', 40.5060, -74.2690), ('Newark', 40.73566, -74.17237), ('Elizabethtown', 40.66399, -74.2107), ('Mount Holly', 39.9945, -74.7877)), \
    (('Maidenhead', 40.29733, -74.7296), ('Kingston', 40.37538, -74.61349), ('Pennington', 40.3286, -74.7905), ('Newtown', 40.22928, -74.93683), ('Crosswicks', 40.1543, -74.6480), ('Allentown', 40.1780, -74.5850), ('Black Horse', 40.0730, -74.7207), ('Somerset Court House', 40.4999, -74.5877), ('Pluckemin', 40.6465, -74.6402), ('Bound Brook', 40.5600, -74.5310), ('Vealtown', 40.7187, -74.5693), ('Springfield', 40.7095, -74.3080), ('Woodbridge', 40.5576, -74.28459)), \
    (('Bonhamtown', 40.5229, -74.3560), ('Chatham', 40.7400, -74.3790), ('Hackensack', 40.8859, -74.0435), ('Slabtown', 40.0495, -74.7605), ('Frankford', 40.0165, -75.0840), ('Quibbletown', 40.5800, -74.4500))
PLACES = (("McKonkey's Ferry", 40.29672, -74.86753, 1), ('Trenton Ferry', 40.2089, -74.7658, 1), ('Birmingham', 40.26672, -74.81906, 1), ('Rising Sun', 40.1165, -74.7075, 1), ('Quaker Bridge', 40.2705, -74.6715, 1), ('Stony Brook bridge', 40.3330, -74.6815, 1), ("Van Veghten's bridge", 40.5560, -74.5835, 1), ('the Landing', 40.5088, -74.4640, 1))
AREAS = (('NEW JERSEY', 40.415, -74.365), ('PENNSYLVANIA', 40.36, -75.22), ('NEW YORK', 41.13, -74.25), ('ATLANTIC OCEAN', 40.10, -73.62), ('DE', 39.62, -75.68), ('CT', 41.25, -73.36))
WATERS = (('DELAWARE', None, 'Delaware River', 0, ((40.36, -74.95), (40.035, -74.99), (40.66, -75.19))), ('RARITAN', .55, 'Raritan River', 1, None), ('MILLSTONE', .30, 'Millstone River', 1, None), ('STONY', .30, 'Stony Brook', 1, None), ('ASSUNPINK', .45, 'Assunpink Creek', 1, None), ('CROSSWICKS', .62, 'Crosswicks Creek', 1, None), ('RANCOCAS', .5, 'Ancocus Creek', 1, None),
          ('NESHAMINY', .5, 'Neshaminy Creek', 1, None), ('SCHUYLKILL', .45, 'Schuylkill River', 1, None), ('PASSAIC', .30, 'Passaic River', 1, None), ('HACKENSACK', .45, 'Hackensack River', 1, None), ('MIRY', .55, 'Miry Run', 1, None))
ROADS = (('POST-PRINCETON', .45, 'post road', 1), ('POST-BRUNSWICK', .62, 'post road', 1), ('NIGHT', .58, 'back road', 1), ('BRUNSWICK-AMBOY', .5, 'road to Amboy', 1), ('MORRISTOWN-ELIZABETHTOWN', .28, 'road to Morristown', 1), ('PHILADELPHIA', .45, 'High Road to New York', 1), ('BURLINGTON', .5, 'road to Burlington', 1), ('VEALTOWN', .72, 'road to Morristown', 1))


def labels():
    """The names, one to a place (SR-38): the period name only. A page that tracks a town draws the town itself and drops the name here (the player does it)."""
    import sys as _s; _s.path.insert(0, os.path.join(ROOT, 'pipeline', 'recon')); G = {f['properties']['id'][5:]: f['geometry']['coordinates'] for f in json.load(open(os.path.join(ROOT, 'data', 'recon', RID + '.geojson'), encoding='utf-8'))['features'] if f['geometry']['type'] == 'LineString'}; out = []
    def add(text, la, lo, level, kind, angle=None, rough=None): out.append(dict(text=text, lat=round(la, 6), lon=round(lo, 6), angle=angle, level=level, kind=kind, show='recon', approximate='yes' if rough else None, recon=RID))
    def on(c, share, text, level, kind):
        k = math.cos(math.radians(40.4)); P = [(x * k, y) for x, y in c]; d = [math.dist(a, b) for a, b in zip(P, P[1:])]; L = sum(d)
        def pt(s):
            for a, b, e in zip(P, P[1:], d):
                if s <= e and e: return a[0] + (b[0] - a[0]) * max(s, 0) / e, a[1] + (b[1] - a[1]) * max(s, 0) / e
                s -= e
            return P[-1]
        s = L * share; span = min(L * .1, .03); (x, y), a, b = pt(s), pt(s - span), pt(s + span); an = -math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])); an = an - 180 if an > 90 else an + 180 if an < -90 else an; add(text, y, x / k, level, kind, round(an))
    for lv, L in ((0, T0), (1, T1 + T2)): [add(t, la, lo, lv, 'town') for t, la, lo in L]
    for t, la, lo, lv in PLACES: add(t, la, lo, lv, 'place')
    for t, la, lo in AREAS: add(t, la, lo, 0, 'area', rough=True)
    for f, share, t, lv, at in WATERS:
        if at: [add(t, la, lo, lv, 'water', an) for (la, lo), an in zip(at, (48, -28, 72))]
        else: on(G[f], share, t, lv, 'water')
    add('Hudson River', 40.86, -73.945, 1, 'water', -62); add('Raritan Bay', 40.472, -74.165, 1, 'water', -8)
    for f, share, t, lv in ROADS: on(G['ROAD-' + f], share, t, lv, 'road')
    return out


def load(owner=OWNER, sources=True):
    import data_io
    P = data_io.table(RW, 'Playbacks')
    if not P.has(owner): sys.exit('No page %s on the Playbacks sheet yet: load the new pages first (Prompt 4). Nothing was changed.' % owner)
    if sources:
        S = data_io.table(SN, 'Sources'); U = data_io.table(RW, 'Source uses'); camp = P.get(owner, 'campaign_id')
        for r in SOURCES:
            assert not S.has(r['source_id']), r['source_id'] + ' is taken: give these the next free ids, here and in pipeline/recon/nj_1776.py and pipeline/recon/nj_1776_roads.py'
            S.add(dict(r, used_for=USED)); U.add(dict(source_id=r['source_id'], title=r['title'], campaign_id=camp, playback_id=owner, notes='The New Jersey regional map (25 Dec 2026)'))
    data_io.table(RW, 'Reconstructions').add(dict(RECON, playback_id=owner)); L = data_io.table(RW, 'Recon layers'); G = data_io.table(RW, 'Labels')
    for i, (lid, title, kind, src, meth, conf, how) in enumerate(LAYERS, 1): L.add(dict(recon_id=RID, layer_id=lid, order=i, title=title, kind=kind, source_id=src[0], link=src[1], link_label=src[2], method=meth, confidence=conf, how_read=how, review_status='Needs review', **{'from': D0, 'to': D1}))
    for r in labels(): G.add(dict(r, playback_id=owner))
    data_io.save(); print('loaded for', owner)


if __name__ == '__main__': load(); print('the base:'); [print('  bases.N.%s = %s' % kv) for kv in BASE.items()]; print('  zoom.labels = %s' % NAMES_FROM)
