"""HIST 340 Greene preview, Session 2 (10 Dec 2026, Opus): the seaboard reconstruction on Sayer & Bennett 1776 and the brief's page.

  python3 pipeline/greene_brief_s2_2026_12_10.py      (once; then python3 tools/export_battles.py and python3 tools/build.py)

What it writes:
  - Sources S241 (Sayer & Bennett, 1776; Mount Vernon), S242 (Bonne, 1781; Mount Vernon), S243 (Lattre's Carte des Etats-Unis, 1784; the
    American Revolution Institute's copy: rights not found, link only);
  - the campaign ARW-GR0 and the playback greene-operational-brief: for now only its maps (the forces, boxes, journey, concept and Gate 0
    come with Session 3, from the sources). It opens on the theater view of the reconstruction and eases to the regional window (L-7);
  - the reconstruction seaboard-1776 (data/recon/seaboard-1776.geojson, written by pipeline/recon/seaboard_1776_2026_12_10.py) and its layers;
  - the fitted Sayer & Bennett scan as a map in the map details (pipeline/georef/sb1776_fit_2026_12_10.py);
  - the towns drawn on it (Control places CBP01-), each at its site with its source, precision and confidence.
Nothing of any built page or battle file changes: every row here is the new playback's, or a new source.
"""
import json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import data_io

RW, SN, PB = 'Revolutionary War', 'Sources and notes', 'greene-operational-brief'
WHY = 'HIST 340 Greene preview, Session 2 (10 Dec 2026): Morgan, settled item 2 (the base map) and A3 (the camera plan on the new pages)'

S = data_io.table(SN, 'Sources')
SRC = [
 {'source_id': 'S241', 'title': 'The theatre of war in North America, with the roads and a table of the distances',
  'author': 'Robert Sayer and John Bennett (publishers); with Lewis Evans\'s polymetric table', 'date': '1776 (imprint 20 March 1776)',
  'type': 'Period map: printed map of eastern North America at about 1:7,500,000, hand coloured, with "A compendious account of the British colonies" in letterpress below (not used)',
  'citation': 'The Theatre of War in North America, with the Roads and a Table of the Distances. London: Rt. Sayer & Jno. Bennett, 1776. First edition, state 3. 1 map, 39 x 49 cm, on sheet 78 x 57 cm. '
              'George Washington\'s Mount Vernon, Fred W. Smith National Library, Richard H. Brown Revolutionary War Map Collection, 2024-SC-008-047 (formerly 2020-IL-001-147); digital item 06_01_008242, CONTENTdm p16829coll42 id 2.',
  'page verified?': 'n/a (a map)', 'url': 'https://catalog.mountvernon.org/digital/collection/p16829coll42/id/2',
  'rights': 'Catalogue record: rights statement "No Known Copyright" (http://rightsstatements.org/vocab/NKC/1.0/). The map is of 1776 and in the public domain. Mount Vernon\'s general photographs page asks credit to the Mount Vernon Ladies\' Association and permission for its own photographs; the catalogue marks this scan No Known Copyright, so it is hosted (fitted) with the credit "George Washington\'s Mount Vernon, Richard H. Brown Revolutionary War Map Collection". Morgan to confirm before promotion (Session 7).',
  'notes': 'Read 10 Dec 2026 at full size (7339 x 9779 px) from the IIIF image service https://cdm16829.contentdm.oclc.org/iiif/2/p16829coll42:2 (maxArea 100,000,000). Sinusoidal projection, central meridian 79.5 W of London, 194 px to a degree of latitude (pipeline/georef/sb1776_fit_2026_12_10.py). Roads drawn as single lines; relief drawn as pictures; colony lines dotted and hand coloured.',
  'used_for': 'greene-operational-brief (seaboard-1776: the fit, the roads; the fitted scan in the map details)', 'kind': 'map', 'war': 'ARW', 'rights_status': 'no known copyright',
  'may_host': 'yes, with credit (Morgan to confirm before promotion)', 'rights_checked': '2026-12-10', 'site': 'catalog.mountvernon.org'},
 {'source_id': 'S242', 'title': 'Théatre de la guerre en Amérique, avec les Isles Antilles: projetté et assujettie aux observations',
  'author': 'Rigobert Bonne; published by Jean Lattré', 'date': '1781',
  'type': 'Period map: printed map of North America and the West Indies at about 1:10,500,000, hand coloured; meridians from an unstated prime (Long Island at 305 E)',
  'citation': 'Bonne, Théatre de la guerre en Amérique, avec les Isles Antilles. Paris: Lattré, 1781. 1 map, 58 x 42 cm. George Washington\'s Mount Vernon, Richard H. Brown Revolutionary War Map Collection, 2024-SC-008-082 (formerly 2020-IL-001-049); digital item 06_01_008531, CONTENTdm p16829coll42 id 60.',
  'page verified?': 'n/a (a map)', 'url': 'https://catalog.mountvernon.org/digital/collection/p16829coll42/id/60',
  'rights': 'Catalogue record: "No Known Copyright" (http://rightsstatements.org/vocab/NKC/1.0/); the map is of 1781 and in the public domain.',
  'notes': 'Read 10 Dec 2026 at full size (4936 x 7104 px) from https://cdm16829.contentdm.oclc.org/iiif/2/p16829coll42:60. An alternate: offered as a link in the map details, not fitted. It shows the West Indies, which Sayer & Bennett do not.',
  'used_for': 'greene-operational-brief (an alternate map, linked)', 'kind': 'map', 'war': 'ARW', 'rights_status': 'no known copyright', 'may_host': 'yes (not hosted yet: linked)',
  'rights_checked': '2026-12-10', 'site': 'catalog.mountvernon.org'},
 {'source_id': 'S243', 'title': 'Carte des États-Unis de l\'Amérique suivant le Traité de Paix de 1783, dédiée et présentée à S. Excellence Mr. Benjamin Franklin',
  'author': 'Jean Lattré', 'date': '1784',
  'type': 'Period map: printed map of the United States after the peace, with side tables of the war\'s events by state; draws the borders of 1783, not 1780',
  'citation': 'Lattré, Carte des États-Unis de l\'Amérique suivant le Traité de Paix de 1783. Paris: Lattré, 1784. The American Revolution Institute of the Society of the Cincinnati, Robert Charles Lawrence Fergusson Collection (first state of the first issue); IIIF image 692c3f45-8016-4915-90aa-c2f80b052fa5.',
  'page verified?': 'n/a (a map)', 'url': 'https://www.americanrevolutioninstitute.org/?p=15995',
  'rights': 'Not found for the Institute\'s copy (10 Dec 2026). Link only until confirmed. Other copies are held by the Boston Public Library (Leventhal Map Center), the New York Public Library and Colonial Williamsburg; their terms are to be read before any hosting.',
  'notes': 'An alternate: a link in the map details only. Its borders are those of the peace (1783).', 'used_for': 'greene-operational-brief (an alternate map, linked)',
  'kind': 'map', 'war': 'ARW', 'rights_status': 'not found', 'may_host': 'no: link only until the rights are confirmed', 'rights_checked': '2026-12-10', 'site': 'americanrevolutioninstitute.org'},
]
for r in SRC:
    if S.has(r['source_id']): S.set(r['source_id'], **{k: v for k, v in r.items() if k != 'source_id'})
    else: S.add(r)
S.set('S136', used_for=(S.get('S136').get('used_for') or '') + '; seaboard-1776 (the coast, rivers and colony lines of the Greene brief, 10 Dec 2026)') if 'seaboard-1776' not in (S.get('S136').get('used_for') or '') else None
S.set('S185', used_for=(S.get('S185').get('used_for') or '') + '; seaboard-1776 (the James River, 10 Dec 2026)') if 'seaboard-1776' not in (S.get('S185').get('used_for') or '') else None

C = data_io.table(RW, 'Campaigns')
if not C.has('ARW-GR0'):
    C.add({'campaign_id': 'ARW-GR0', 'war_id': 'ARW', 'name': 'Greene takes command of the Southern Department, 22 October to 19 December 1780 (HIST 340 Greene preview)',
           'start_date': '1780-10-22', 'end_date': '1780-12-19', 'notes': 'Phase 0 of the HIST 340 Greene preview chapter (claude/hist-340-greene-brief-prompt.md). Its rows come with Session 3.'})

P = data_io.table(RW, 'Playbacks')
row = {'playback_id': PB, 'battle_file_id': 'greene-operational-brief-1780', 'campaign_id': 'ARW-GR0', 'title': 'Greene takes command, 22 October to 19 December 1780',
       'subtitle': 'The seaboard in the autumn of 1780, why Greene was sent south, and his plan (preview)', 'time_unit': 'day', 'time_zero': '1780-10-22', 'time_start': '1780-10-22',
       'time_end': '1780-12-19', 'calendar_first': '1780-10-22', 'days_numbered': 'no', 'origin_lat': '36.7', 'origin_lon': '-77.4',
       'west': '-84.6', 'south': '31.4', 'east': '-70.2', 'north': '42.2', 'opening_label': 'The seaboard, autumn 1780',
       'opening_text': 'A preview: for now this page shows only its maps. The forces, the three opening boxes, Greene\'s journey south and his plan come with the next session, from the sources.'}
if P.has(PB): P.set(PB, **{k: v for k, v in row.items() if k != 'playback_id'})
else: P.add(row)

THEATER_TERRAIN = {'zoom': 7, 'extent': [-93.0, 27.0, -61.5, 46.5], 'open_m': 800, 'smooth_m': 900, 'relief': 7, 'spots_from': 99, 'doubt': False,
                   'steps': [[0, 200, 1000], [7.2, 100, 500], [8.6, 50, 250]],
                   'about': 'The relief is today\'s ground from the elevation tiles (S185), read at about 1 km a pixel over the whole seaboard, the Carolinas too, and smoothed, so it shows the mountains, '
                            'the fall line and the coastal plain, not the hills. Today\'s large reservoirs show as flat ground. One relief lies under both maps, so nothing marks where they meet.',
                   'beyond': 'Beyond the dotted line (85 W to 69.8 W, 30.8 N to 42.6 N: the window of the theater) only today\'s relief and sea are drawn, so the map fills the window: '
                             'New England north of Boston, Canada, the Floridas and the West Indies are not traced.'}
ABOUT = ['This page opens on a WarMapper reconstruction of the seaboard: the main lines of Sayer & Bennett\'s Theatre of War in North America (London, 1776) laid on today\'s ground. '
         'At that map\'s scale (about 1:7,500,000) its own coast and rivers are out by 10 to 70 km, so they are drawn on today\'s courses; the roads are Sayer & Bennett\'s own, '
         'fitted to the ground and joined to the towns, good to 3 km in southside Virginia and to about 25 km about the Chesapeake. In the Carolinas the lines are those of the '
         'regional map, from Mouzon\'s map of 1775, which takes over as you zoom in.',
         'Other maps of this ground: Sayer & Bennett\'s map itself, fitted to the ground (in the map details); Bonne\'s Théatre de la guerre en Amérique (Paris, 1781), which also shows the '
         'West Indies (https://catalog.mountvernon.org/digital/collection/p16829coll42/id/60); Lattré\'s Carte des États-Unis (Paris, 1784), which draws the borders of the peace '
         '(https://www.americanrevolutioninstitute.org/?p=15995). Both are linked, not hosted.']
SET = [
 ('based_on', '["orientation", "us-maps"]', '', WHY),
 ('page_title', 'Greene takes command, 1780 (preview)', '', WHY),
 ('clock_title', 'Greene takes command 1780', '', WHY),
 ('about', json.dumps(ABOUT), '', WHY),
 ('bases.1.id', 'rgn', 'The regional map: sc-1775 (the Carolinas), with the seaboard round it', WHY),
 ('bases.1.label', '1776 (reconstructed)', '', WHY),
 ('bases.1.short', '1776', '', WHY),
 ('bases.1.recon', 'sc-1775', '', WHY),
 ('bases.1.region', 'thr', 'The seaboard (seaboard-1776) lies round the Carolinas and under them', WHY),
 ('bases.1.region_lines', 'keep', 'The two maps meet at the seam: the Carolinas\' lines are drawn at every zoom; one relief (the seaboard\'s) lies under both, so nothing marks the seam', WHY),
 ('bases.1.region_zooms', '[-2.2, -1.7]', 'The regional map\'s names (rivers, roads, precincts, the lesser towns) come in between the theater view and the regional window (L-7)', WHY),
 ('regional_labels_skip', '["Augusta", "Savannah", "Charlotte", "Salisbury", "Hillsborough", "Wilmington", "Richmond", "Petersburg"]', 'These towns are this page\'s own places (they will carry the held-town flags); the regional map\'s names for them would be drawn twice', WHY),
 ('bases.2.id', 'thr', 'The theater: seaboard-1776', WHY),
 ('bases.2.label', 'The seaboard, 1776 (reconstructed)', '', WHY),
 ('bases.2.recon', 'seaboard-1776', '', WHY),
 ('bases.2.terrain', json.dumps(THEATER_TERRAIN), 'Coarse relief over the whole theater: light to load on a phone', WHY),
 ('bases.2.hidden', 'True', 'Drawn under the regional map; not on the Type of map menu', WHY),
 ('bases.2.note', 'The theater map alone, without the regional map of the Carolinas over it.', '', WHY),
 ('bases.3.use', 'current', '', WHY),
 ('bases.3.id', 'mod', '"Modern": today\'s topographic map (SR-02)', WHY),
 ('bases.4.id', 'sb76', '', WHY),
 ('bases.4.label', 'Sayer & Bennett 1776, fitted', '', WHY),
 ('bases.4.short', 'Sayer & Bennett', '', WHY),
 ('bases.4.map', 'sayer-bennett-1776-fitted', '', WHY),
 ('bases.4.backdrop', 'current', '', WHY),
 ('bases.4.hidden', 'True', '', WHY),
 ('bases.4.note', 'Sayer & Bennett\'s Theatre of War in North America (London, 1776), which the seaboard is traced from, resampled onto the ground. It is out by a median 16 km where the fit holds it, and by up to 70 km in the mountains and the Ohio country.', '', WHY),
 ('other_maps', json.dumps([
     {'label': 'Bonne, Théatre de la guerre en Amérique (Paris, 1781)', 'note': 'An alternate: the whole theater with the West Indies, at about 1:10,500,000. No Known Copyright; linked, not fitted (S242).',
      'link': 'https://catalog.mountvernon.org/digital/collection/p16829coll42/id/60', 'link_label': 'Mount Vernon'},
     {'label': 'Lattré, Carte des États-Unis (Paris, 1784)', 'note': 'An alternate: the borders of the peace of 1783, with tables of the war\'s events by state. Its rights are not yet confirmed: linked only (S243).',
      'link': 'https://www.americanrevolutioninstitute.org/?p=15995', 'link_label': 'The American Revolution Institute'}]), 'The alternates, linked in the map details (settled item 2)', WHY),
 ('sides.CR.short', 'British and Loyalist', '', 'As greene-carolina-campaign'),
 ('sides.CR.name', 'British Crown forces (British regulars and Loyalist militia)', '', 'As greene-carolina-campaign'),
 ('camera.allowed', 'True', 'The Punic camera plan on this chapter\'s new pages (Morgan, 10 Dec 2026, A3)', WHY),
 ('camera.fit', 'False', 'The plan\'s views as set: the page has no forces yet to fit', WHY),
 ('camera.keyframes.1.at', '1780-10-22', 'The page opens on the theater: West Point to Savannah, Newport and the Chesapeake in view', WHY),
 ('camera.keyframes.1.centre', '32.08, -81.09; 41.49, -71.31', 'Savannah and Newport both in view', WHY),
 ('camera.keyframes.1.scale_km', '200', 'The bar reads 200 km at 1440 by 900, or wider to keep Savannah and Newport in view', WHY),
 ('camera.keyframes.1.ease_seconds', '3', '', WHY),
 ('camera.keyframes.2.at', '1780-11-22', 'A placeholder moment for the hand-off to the regional window: Session 3 sets it from Greene\'s journey', WHY),
 ('camera.keyframes.2.centre', '32.08, -81.09; 37.23, -77.39', 'The regional window (L-7): Savannah to Petersburg, the Carolinas whole', WHY),
 ('camera.keyframes.2.scale_km', '100', 'The bar reads 100 km at 1440 by 900', WHY),
 ('camera.keyframes.2.ease_seconds', '6', 'A slow, single zoom with no pulse (SR-04, SR-54, SR-58)', WHY),
]
T = data_io.table(RW, 'Playback settings')
for k, v, what, why in SET:
    if T.has((PB, k)): T.set((PB, k), value=v, **{'what it does': what, 'why': why})
    else: T.add({'playback_id': PB, 'setting': k, 'value': v, 'what it does': what, 'why': why})

R = data_io.table(RW, 'Reconstructions')
rec = {'playback_id': PB, 'recon_id': 'seaboard-1776', 'title': 'The seaboard, 1776 to 1781: a WarMapper reconstruction', 'label': '1776 (reconstructed)',
       'about': 'This is a WarMapper reconstruction, not a period map. It is Sayer & Bennett\'s Theatre of War in North America (London, 1776) laid on today\'s ground: the coast, the bays and '
                'the main rivers that map draws, on today\'s courses (its own are out by 10 to 70 km at its scale), the colony lines where they had been run, and the map\'s own main roads, fitted to '
                'the ground and joined to the towns they serve. In the Carolinas the lines are the regional map\'s, from Mouzon\'s map of 1775. Nothing here has been checked by a historian.',
       'file': 'data/recon/seaboard-1776.geojson', 'style': 'period-1899', 'made': '2026-12-10', 'review_status': 'Needs review',
       'notes': 'The fit of Sayer & Bennett (pipeline/georef/sb1776_fit.json): left out in turn, a control is found again a median 16 km off: 3 km in southside Virginia, 9-11 km about New York and '
                'Philadelphia, 24 km about the Chesapeake, 19 km in New England and the Carolinas. Roads traced: New York to Philadelphia; Philadelphia to Baltimore, to Lancaster and York; Baltimore to Annapolis; '
                'York to Alexandria; Alexandria to Fredericksburg, Richmond and Petersburg; Petersburg to Mouzon\'s road from Hillsborough to Halifax. Not traced yet: the roads of New England and New York, '
                'the coast road by Williamsburg, Edenton and New Bern, the roads west of the Blue Ridge and in Georgia.',
       'credit': 'WarMapper reconstruction from Sayer & Bennett, 1776 (George Washington\'s Mount Vernon, Richard H. Brown Revolutionary War Map Collection), on Natural Earth and the Terrain Tiles; the Carolinas from Mouzon, 1775 (Library of Congress)'}
if R.has('seaboard-1776'): R.set('seaboard-1776', **{k: v for k, v in rec.items() if k != 'recon_id'})
else: R.add(rec)
L = data_io.table(RW, 'Recon layers')
LAY = [
 ('coast', 1, 'The sea, the bays and the sounds, and the sea coast, on today\'s lines', 'shore', 'S136', 'https://www.naturalearthdata.com/', 'Natural Earth', 'interpolated', 'medium',
  'Today\'s coast and sea (Natural Earth 1:10m), drawn where Sayer & Bennett draw the coast; left out off the Carolinas, where sc-1775 draws its own.'),
 ('rivers', 2, 'The main rivers Sayer & Bennett draw, on today\'s courses', 'stream', 'S136', 'https://catalog.mountvernon.org/digital/collection/p16829coll42/id/2', 'Sayer & Bennett 1776 (Mount Vernon)', 'interpolated', 'medium',
  'Today\'s courses (Natural Earth 1:10m) for the rivers Sayer & Bennett draw and name; the James, which Natural Earth lacks, is today\'s valley floor from the elevation tiles (S185), rated low.'),
 ('boundaries', 3, 'The colony lines that had been run before the war', 'boundary', 'S136', 'https://www.naturalearthdata.com/', 'Natural Earth (state lines)', 'interpolated', 'low',
  'Today\'s state lines where they follow lines run before the war; Sayer & Bennett draw them dotted.'),
 ('roads', 4, 'The main roads, as Sayer & Bennett draw them', 'road', 'S241', 'https://catalog.mountvernon.org/digital/collection/p16829coll42/id/2', 'Sayer & Bennett 1776 (Mount Vernon)', 'traced', 'low',
  'Picked by hand on the full scan at every bend and every 17-29 km; carried to the ground by the fit (pipeline/georef/sb1776_fit_2026_12_10.py) and joined to the towns; good to about 3 km in southside Virginia and 25 km about the Chesapeake.'),
]
for lid, order, title, kind, src, link, ll, method, conf, how in LAY:
    key = ('seaboard-1776', lid)
    rowl = {'recon_id': 'seaboard-1776', 'layer_id': lid, 'order': order, 'title': title, 'kind': kind, 'source_id': src, 'link': link, 'link_label': ll, 'method': method,
            'confidence': conf, 'from': '1775-01-01', 'to': '1781-12-31', 'how_read': how, 'review_status': 'Needs review'}
    if L.has(key): L.set(key, **{k: v for k, v in rowl.items() if k not in ('recon_id', 'layer_id')})
    else: L.add(rowl)

FIT = json.load(open(os.path.join(ROOT, 'pipeline', 'georef', 'sb1776_fit.json')))
M = data_io.table(RW, 'Maps')
pic = FIT['picture']; (W_, N_), (E_, _), (_, S_), _ = pic['corners']
mrow = {'playback_id': PB, 'map_id': 'sayer-bennett-1776-fitted', 'title': 'Sayer & Bennett, The Theatre of War in North America (1776), fitted to the ground', 'short': 'Sayer & Bennett 1776',
        'label': 'Sayer & Bennett 1776, fitted', 'credit': 'Sayer & Bennett, 1776 · George Washington\'s Mount Vernon, Richard H. Brown Revolutionary War Map Collection', 'source_id': 'S241',
        'fitted_to_ground': 'yes', 'size_px': '%d,%d' % tuple(pic['size']), 'file': 'sayer-bennett-1776-fitted.webp',
        'tl_lat': N_, 'tl_lon': W_, 'tr_lat': N_, 'tr_lon': E_, 'br_lat': S_, 'br_lon': E_, 'bl_lat': S_, 'bl_lon': W_,
        'fit': json.dumps({'method': FIT['fit']['method'], 'projection': 'sinusoidal, central meridian %.1f W of London' % FIT['projection']['central_meridian_W'],
                           'controls': len(FIT['controls']), 'left_out_km_median': sorted(c['left_out_km'] for c in FIT['controls'])[len(FIT['controls']) // 2],
                           'by_region_left_out_median_km': {k: v['left_out_median_km'] for k, v in FIT['by_region'].items()}}),
        'note': 'The full scan from Mount Vernon\'s IIIF service, resampled onto the ground (Web Mercator) by pipeline/georef/sb1776_fit_2026_12_10.py. Evans\'s table of distances, in the sea on the sheet, is left out.'}
if M.has(('sayer-bennett-1776-fitted', 'sayer-bennett-1776-fitted.webp')): M.set(('sayer-bennett-1776-fitted', 'sayer-bennett-1776-fitted.webp'), **{k: v for k, v in mrow.items() if k not in ('map_id', 'file')})
else: M.add(mrow)

# the towns (Control places): each at its site, from Natural Earth (S136) or as the chapter's other pages place it
CP = data_io.table(RW, 'Control places')
old = {d['cplace_id']: d for d in (dict(zip(CP.head, r)) for r in CP.rows)}
NEB = 'Natural Earth populated places (S136): today\'s city point, within a few km of the town of 1780 at this scale.'
TOWNS = [
 ('Boston', 'city', 42.3319, -71.072, 'S136', 3000, NEB, 'medium'), ('Providence', 'town', 41.823, -71.4169, 'S136', 3000, NEB, 'medium'),
 ('Newport', 'town', 41.4904, -71.3134, 'S136', 2000, NEB, 'medium'), ('Hartford', 'town', 41.772, -72.6819, 'S136', 3000, NEB, 'medium'),
 ('Albany', 'town', 42.6537, -73.7576, 'S136', 3000, NEB, 'medium'),
 ('New York', 'city', 40.7075, -74.0113, 'S136', 2000, 'Natural Earth populated places (S136), moved to the tip of Manhattan, where the town of 1780 stood.', 'medium'),
 ('Philadelphia', 'city', 39.9459, -75.1798, 'S136', 2000, NEB, 'medium'), ('Lancaster', 'town', 40.0378, -76.3058, 'S136', 2000, NEB, 'medium'),
 ('York', 'town', 39.9629, -76.728, 'S136', 2000, NEB, 'medium'), ('Baltimore', 'town', 39.2815, -76.6146, 'S136', 3000, NEB, 'medium'),
 ('Annapolis', 'town', 38.9783, -76.4925, 'S136', 2000, NEB, 'medium'), ('Alexandria', 'town', 38.8043, -77.0552, 'S136', 2000, NEB, 'medium'),
 ('Fredericksburg', 'town', 38.3035, -77.4608, 'S136', 2000, NEB, 'medium'),
 ('Richmond', 'town', 37.53139, -77.41972, 'S136', 2000, 'As the sc-1775 regional map places it (workbook Labels, sc-orientation).', 'medium'),
 ('Petersburg', 'town', 37.22583, -77.38778, 'S136', 2000, 'As the sc-1775 regional map places it (workbook Labels, sc-orientation).', 'medium'),
 ('Norfolk', 'town', 36.85, -76.28, 'S136', 3000, NEB + ' The town was burned in January 1776.', 'medium'),
 ('Savannah', 'town', 32.0806, -81.0911, 'S136', 3000, 'Natural Earth populated places (S136), moved 6 km north to the bluff where the town of 1780 stood.', 'low'),
 ('Augusta', 'town', 33.4608, -81.985, 'S136', 3000, NEB, 'medium'),
]
COPY = {'Charleston': 'SCP01', 'Camden': 'SCP15', 'Ninety Six': 'SCP05', 'Winnsboro': 'SCP16', 'Georgetown': 'SCP09',
        'Charlotte': 'CGP01', 'Salisbury': 'CGP02', 'Hillsborough': 'CGP03', 'Wilmington': 'CGP05'}
n = 0
for nm, kind, la, lo, src, prec, basis, conf in TOWNS:
    n += 1; cid = 'CBP%02d' % n
    r = {'cplace_id': cid, 'playback_id': PB, 'name': nm, 'kind': kind, 'lat': la, 'lon': lo, 'coord_source': src, 'coord_precision_m': prec, 'coordinate_basis': basis,
         'coordinate_confidence': conf, 'source_ids': 'S136; S241', 'notes': 'On Sayer & Bennett\'s map (S241).'}
    if CP.has(cid): CP.set(cid, **{k: v for k, v in r.items() if k != 'cplace_id'})
    else: CP.add(r)
for nm, ref in COPY.items():
    n += 1; cid = 'CBP%02d' % n; o = old[ref]
    r = {'cplace_id': cid, 'playback_id': PB, 'name': nm, 'kind': o['kind'], 'lat': o['lat'], 'lon': o['lon'], 'coord_source': o['coord_source'], 'coord_precision_m': o['coord_precision_m'],
         'coordinate_basis': 'As %s (%s): %s' % (ref, o['playback_id'], o['coordinate_basis']), 'coordinate_confidence': o['coordinate_confidence'], 'source_ids': o['source_ids'],
         'notes': o.get('notes') or ''}
    if CP.has(cid): CP.set(cid, **{k: v for k, v in r.items() if k != 'cplace_id'})
    else: CP.add(r)

# names on the seaboard map (shown on it only; the regional map brings its own): rivers named where they run, at the angle they run
import math
G = json.load(open(os.path.join(ROOT, 'data', 'recon', 'seaboard-1776.geojson')))
def merc(la): return math.degrees(math.log(math.tan(math.pi / 4 + math.radians(la) / 2)))
def along(name, key, val):
    best = None
    for ft in G['features']:
        if ft['properties']['name'] != name or ft['geometry']['type'] != 'LineString': continue
        c = ft['geometry']['coordinates']
        for a, b in zip(c, c[1:]):
            lo, hi = sorted((a[key], b[key]))
            if lo <= val <= hi and hi > lo:
                u = (val - a[key]) / (b[key] - a[key]); p = [a[0] + u * (b[0] - a[0]), a[1] + u * (b[1] - a[1])]
                i = c.index(a); q0, q1 = c[max(0, i - 3)], c[min(len(c) - 1, i + 4)]
                g = math.degrees(math.atan2(-(merc(q1[1]) - merc(q0[1])), q1[0] - q0[0]))
                g = g - 180 if g > 90 else (g + 180 if g < -90 else g)
                best = (p, round(g)); break
        if best: break
    assert best, (name, key, val)
    return best
LBL = data_io.table(RW, 'Labels')
NAMES = [('Hudson River', 'stream', 1, 41.55), ('Connecticut River', 'stream', 1, 42.25), ('Delaware River', 'stream', 1, 40.75), ('Susquehanna River', 'stream', 1, 40.55),
         ('Potomac River', 'stream', 0, -77.2), ('Rappahannock River', 'stream', 0, -77.35), ('James River', 'stream', 0, -78.3), ('Ohio River', 'stream', 1, -81.3),
         ('Roanoke River', 'stream', 0, -76.95)]
rows = []
for nm, k, axis, v in NAMES:
    p, g = along(nm, 1 if abs(v) < 60 and v > 0 else 0, v)
    rows.append({'text': nm, 'lat': round(p[1], 5), 'lon': round(p[0], 5), 'angle': g, 'level': 1, 'kind': 'water'})
rows += [{'text': 'ATLANTIC OCEAN', 'lat': 35.6, 'lon': -72.6, 'angle': '', 'level': 0, 'kind': 'area'},
         {'text': 'Chesapeake Bay', 'lat': 37.75, 'lon': -76.12, 'angle': -80, 'level': 1, 'kind': 'water'},
         {'text': 'Delaware Bay', 'lat': 39.05, 'lon': -75.17, 'angle': -55, 'level': 1, 'kind': 'water'},
         {'text': 'Long Island Sound', 'lat': 41.13, 'lon': -72.95, 'angle': -8, 'level': 1, 'kind': 'water'},
         {'text': 'Albemarle Sound', 'lat': 36.05, 'lon': -76.25, 'angle': 0, 'level': 1, 'kind': 'water'},
         {'text': 'Pamlico Sound', 'lat': 35.3, 'lon': -75.85, 'angle': -35, 'level': 1, 'kind': 'water'},
         {'text': 'Lake Erie', 'lat': 42.15, 'lon': -81.3, 'angle': -22, 'level': 1, 'kind': 'water'}]
have = [i for i, r in enumerate(LBL.rows) if r[LBL.head.index('playback_id')] == PB and r[LBL.head.index('recon')] == 'seaboard-1776']
for i in sorted(have, reverse=True): del LBL.rows[i]
for r in rows:
    LBL.add(dict(r, playback_id=PB, other_name='', show='recon', approximate='yes', recon='seaboard-1776'))
data_io.save()
print('done', n, 'towns')
