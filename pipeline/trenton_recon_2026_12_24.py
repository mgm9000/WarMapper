"""Trenton: the rows of the reconstructed 1776 map (24 Dec 2026). A test: the map is offered from the i button only; Trenton still opens on Faden.

Morgan's answers (24 Dec 2026, on a card): the Erskine sheets may be read (cited, not hosted); march roads may follow today's roads where a source names them as the old ones; from Yard's map the lanes,
the runs and the mill pond, all low; the New Jersey and Pennsylvania line down the middle of the Delaware, low, on the new map only.

No unit, position, route or event row is touched. The features themselves come from pipeline/recon/trenton_1776.py. Prompt: claude/trenton-recon-map-prompt.md.
Run once, from the repo root, after that script: python3 pipeline/trenton_recon_2026_12_24.py
"""
import json, math, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(ROOT, 'tools'))
import data_io

SN, RW, RID = 'Sources and notes', 'Revolutionary War', 'trenton-1776'
F = {f['properties']['id']: f for f in json.load(open(os.path.join(ROOT, 'data', 'recon', RID + '.geojson'), encoding='utf-8'))['features']}

# ---- sources
NYHS = 'The library: free for educational or scholarly use; commercial and other uses of the image need its written permission. Cited and linked, not hosted. The survey itself is of 1779 to 1781.'
S = data_io.table(SN, 'Sources'); U = data_io.table(RW, 'Source uses')
for r in (dict(source_id='S271', title="Road from Penny Town to Slack's Ferry and from do. to Trenton and Howell's Ferries. No 87, B", author='Robert Erskine, Geographer to the Army of the United States, and assistants', date='1779', type='Primary: army road survey (manuscript map)',
               citation='New-York Historical Society, Robert Erskine-Simeon DeWitt maps, 1778-1783, M30 87B (n000150m), pen and ink, 52 x 33 cm; image 5,379 x 8,256 pixels', url='https://digitalcollections.nyhistory.org/items/137085-road-penny-town-slacks-ferry-and-do-trenton-and-howells-ferries-no-87-b-robert-erskine',
               notes='Read on 24 Dec 2026 in the library\'s viewer. A measured traverse of the road from McKonkey\'s Ferry by the Bear Tavern, Jacobs Creek and Birmingham to Trenton, with the houses on it: one shift, turn and scale fits it to 32 m rms over 12 km (pipeline/georef/trenton_1776_fits.py). Roads in dashes were not surveyed. The river is drawn freehand between the ferries.'),
          dict(source_id='S272', title='From near Princeton to Trenton. No 121, B', author='Robert Erskine, Geographer to the Army of the United States, and assistants', date='1780-81', type='Primary: army road survey (manuscript map)',
               citation='New-York Historical Society, Robert Erskine-Simeon DeWitt maps, 1778-1783, No 121 B; image 6,420 x 7,674 pixels', url='https://digitalcollections.nyhistory.org/items/136980-near-princeton-trenton-no-121-b-robert-erskine-frs-geogr-us-and-assistants',
               notes='Read on 24 Dec 2026 in the library\'s viewer. The road from Trenton lies on today\'s Brunswick Avenue and Lawrenceville Road (34 m at the median), not on Princeton Avenue.')):
    S.add(dict(r, **{'page verified?': 'yes (image)', 'rights': NYHS, 'used_for': 'TREN', 'kind': 'map', 'war': 'ARW', 'rights_status': 'image: educational use only', 'may_host': 'no: link and cite', 'rights_checked': '2026-12-24', 'site': 'nyhistory.org'}))
S.add({'source_id': 'S273', 'title': "Washington's Crossing", 'author': 'David Hackett Fischer', 'date': '2004', 'type': 'Modern secondary: scholarly history', 'citation': 'New York: Oxford University Press, 2004. The march and its notes; the appendix on the distances and times of the march (pp. 403-404)', 'page verified?': 'no (read in a text copy without page numbers; pages from its index)',
       'rights': 'In copyright. Cited, not hosted.', 'notes': 'Read on 24 Dec 2026 for the roads of the march only. Says which roads of today are the old ones: Bear Tavern Road; the Howell\'s Ferry road (Upper Ferry Road); the River road (Grand Avenue and Sullivan Way); Greene\'s way (Upper Ferry Road, Parkway Avenue, Pennington Avenue). He walked and measured them. Not the Lt. Fischer of S38.',
       'used_for': 'TREN', 'kind': 'book', 'war': 'ARW', 'rights_status': 'in copyright', 'may_host': 'no: cite', 'rights_checked': '2026-12-24', 'local_copy': 'Historical Info/Revolutionary War/'})
S.add({'source_id': 'S274', 'title': 'USGS hydrography map (The National Map, USGSHydroCached), as served in December 2026', 'author': 'U.S. Geological Survey', 'date': '2026', 'type': "Modern map: today's water", 'citation': 'U.S. Geological Survey, The National Map, hydrography tile service, zoom 14 and 15, read 24 December 2026.', 'page verified?': 'not applicable (map)',
       'url': 'https://basemap.nationalmap.gov/arcgis/rest/services/USGSHydroCached/MapServer', 'rights': 'Public domain (U.S. government work).', 'notes': 'The Delaware\'s banks and the creeks of the Trenton reconstruction (pipeline/recon/trenton_1776_water.py).', 'used_for': 'TREN', 'kind': 'map', 'war': 'ARW', 'rights_status': 'public domain', 'may_host': 'yes, with credit', 'rights_checked': '2026-12-24', 'site': 'usgs.gov'})
for sid, t in (('S271', "Road from Penny Town to Slack's Ferry and from do. to Trenton and Howell's Ferries. No 87, B"), ('S272', 'From near Princeton to Trenton. No 121, B'), ('S273', "Washington's Crossing"), ('S274', 'USGS hydrography map (The National Map, USGSHydroCached), as served in December 2026')):
    U.add(dict(source_id=sid, title=t, campaign_id='ARW-TP', playback_id='trenton', notes='The reconstructed 1776 map only (24 Dec 2026)'))
S.set('S38', notes='Printed in Stryker (S21), facing p. 128, as "Lieutenant Fischer\'s Map", and read there on 24 Dec 2026 (public domain); the copy at this address was not opened. Like Wiederhold\'s it is a sketch, not a survey. It agrees with him on the streets, the two mouths of the Assunpink, the road joining the River road and the Pennington road, and the Burlington road. Not traced.')

# ---- the reconstruction and its layers
data_io.table(RW, 'Reconstructions').add(dict(playback_id='trenton', recon_id=RID, title='Trenton, December 1776: a WarMapper reconstruction', label='1776 (reconstructed)', file='data/recon/trenton-1776.geojson', style='period-1899', made='2026-12-24', review_status='Needs review',
    about='This is a WarMapper reconstruction, not a period map. The roads of the march are those the Continental Army\'s own surveyors measured in 1779 (Robert Erskine\'s sheet of the road from McKonkey\'s Ferry to Trenton), which fits today\'s ground to about 40 m; where today\'s road is still on their line, today\'s road is drawn. '
          'The way Greene\'s column took from Birmingham is on no map of the time that was read: it follows the roads modern historians give, and may be some hundreds of metres out. The streets of Trenton are on their lines of today, and the houses are those Lt. Wiederhold drew, put along the streets. The lanes, Petty\'s Run and the mill pond come from a map drawn in the 19th century. '
          'The rivers and creeks are today\'s: at Trenton the New Jersey bank has since been filled out by about 200 m. The ground is today\'s, much built over. Nothing here has been checked by a historian.',
    notes='Good to about 50 m: the ferry road, the River road by the Bear Tavern, Birmingham and Colonel Cadwalader\'s into the town, the four main streets, the Princeton road. Good to some hundreds of metres: Greene\'s way, the roads Erskine only sketched in dashes. In Pennsylvania only Faden\'s map of 1777 shows the roads, and he is out by up to 2 km there. '
          'Left off because no source read places them: woods and fields, the picket houses on the Pennington and Princeton roads, the Doctor\'s house, the Methodist church, the marsh along the Assunpink and its second mouth, the road to Burlington, the falls.',
    credit='WarMapper reconstruction from Erskine, 1779 to 1781 (New-York Historical Society), Wiederhold, 1776 (Library of Congress), and Yard, in Stryker, 1898; water from the U.S. Geological Survey; roads and streets that keep their old lines from OpenStreetMap contributors'))
L = data_io.table(RW, 'Recon layers'); E = ('S271', S.get('S271', 'url'), 'Erskine 87 B (1779)'); W = ('S36', S.get('S36', 'url'), 'Wiederhold (1776)'); Y = ('S21', S.get('S21', 'url'), 'Stryker (1898)')
for i, (lid, title, kind, src, meth, conf, how) in enumerate((
        ('road-march', 'The roads of the march, from the ferry to the town', 'road', E, 'traced', 'medium', 'Erskine\'s measured road of 1779, laid on the ground by nine places (32 m rms); today\'s road where it lies on his line, his own line where it does not. The Pennington road into the town is today\'s, which Stryker names.'),
        ('road-greene', 'The way of Greene\'s column from Birmingham', 'road', ('S273', None, None), 'traced', 'low', 'Today\'s Upper Ferry Road and Parkway Avenue, as two modern accounts give it. No map of the time that was read shows it.'),
        ('roads-other', 'Other roads in New Jersey', 'road', E, 'traced', 'low', 'Erskine\'s sheets: the roads he measured are his lines or today\'s on them, medium; those he drew in dashes are low.'),
        ('roads-pa', 'Roads in Pennsylvania', 'road', ('S37', S.get('S37', 'url'), 'Faden (1777)'), 'traced', 'low', 'Faden shows which roads there were; he is out by 0.6 to 2.2 km, so the lines are those of today\'s roads.'),
        ('streets', 'The streets of Trenton', 'road', W, 'traced', 'medium', 'Today\'s street lines, which Wiederhold\'s crossings meet to 10-23 m.'),
        ('lanes', 'Lanes about the town', 'road', Y, 'traced', 'low', 'William Yard\'s map of the town "in 1776", printed in 1898, fitted by twelve corners (13 m at the median when each is left out).'),
        ('houses', 'The houses', 'detail', W, 'traced', 'low', 'One small rectangle for each house Wiederhold draws, on its side of its street; north of the English Church, where he squeezes the town, spread to its true length.'),
        ('buildings', 'The barracks, the churches, Rall\'s headquarters and other places', 'detail', W, 'traced', 'medium', 'At the standing building or its marker where there is one.'),
        ('farms', 'Houses on the roads, as Erskine marks them', 'detail', E, 'traced', 'medium', 'His marks of 1779, by the fit of his sheet.'),
        ('orchard', 'The orchard', 'detail', W, 'traced', 'low', 'The trees Wiederhold draws, by the fit of his sketch.'),
        ('creeks', 'Creeks, runs and the mill pond', 'stream', ('S274', S.get('S274', 'url'), 'USGS hydrography'), 'traced', 'low', 'Today\'s lines of the creeks the maps of the time name or draw; Petty\'s Run and the mill pond from Yard and Erskine.'),
        ('river', 'The Delaware', 'river', ('S274', S.get('S274', 'url'), 'USGS hydrography'), 'traced', 'low', 'Today\'s banks and islands: no map of the time that was read places them.'),
        ('boundary', 'New Jersey and Pennsylvania', 'boundary', ('S39', S.get('S39', 'url'), 'OpenStreetMap'), 'interpolated', 'low', 'The middle of today\'s river.')), 1):
    L.add(dict(recon_id=RID, layer_id=lid, order=i, title=title, kind=kind, source_id=src[0], link=src[1], link_label=src[2], method=meth, confidence=conf, how_read=how, review_status='Needs review', **{'from': '1776-12-25', 'to': '1776-12-26'}))

# ---- names: the period name only, one to a place (SR-38), on this map only
G = data_io.table(RW, 'Labels')
def add(text, lat, lon, level, kind, angle=None, rough=None): G.add(dict(playback_id='trenton', text=text, lat=round(lat, 6), lon=round(lon, 6), angle=angle, level=level, kind=kind, show='recon', approximate='yes' if rough else None, recon=RID))
def on(fid, share, text, level, kind='road'):
    """A name laid along a line, at a share of its length, turned as the line runs there."""
    c = F[fid]['geometry']['coordinates']; k = math.cos(math.radians(40.25)); P = [(x * k, y) for x, y in c]; d = [math.dist(a, b) for a, b in zip(P, P[1:])]; want = sum(d) * share; i = 0
    while want > d[i] and i < len(d) - 1: want -= d[i]; i += 1
    t = want / d[i]; x, y = P[i][0] + (P[i + 1][0] - P[i][0]) * t, P[i][1] + (P[i + 1][1] - P[i][1]) * t
    span = sum(d) * .06; at = sum(d[:i]) + want
    def pt(s):
        for a, b, e in zip(P, P[1:], d):
            if s <= e: return a[0] + (b[0] - a[0]) * max(s, 0) / e, a[1] + (b[1] - a[1]) * max(s, 0) / e
            s -= e
        return P[-1]
    a, b = pt(at - span), pt(at + span); an = -math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])); an = an - 180 if an > 90 else an + 180 if an < -90 else an
    add(text, y, x / k, level, kind, round(an))
for fid, share, text, level in (('TRE76-ROAD-RIVER-N', .72, 'River road', 0), ('TRE76-ROAD-RIVER-M', .36, 'River road', 0), ('TRE76-ROAD-RIVER-S', .3, 'River road', 0), ('TRE76-ROAD-RIVER-S', .78, 'River road', 1), ('TRE76-ROAD-PENN-S', .3, 'Pennington road', 0), ('TRE76-ROAD-PENN-S', .86, 'Pennington road', 0),
                                ('TRE76-ROAD-GREENE', .62, 'Scotch road', 0), ('TRE76-ROAD-PRINCETON', .3, 'road to Princeton', 0), ('TRE76-ROAD-PRINCETON', .06, 'road to Princeton', 1), ('TRE76-ROAD-BORDENTOWN', .7, 'road to Bordentown', 0), ('TRE76-ROAD-BORDENTOWN', .1, 'Queen Street', 1), ('TRE76-ROAD-TO-PENN', .62, 'road to Pennington', 0),
                                ('TRE76-ROAD-HOWELL', .5, "road to Howell's Ferry", 1), ('TRE76-ROAD-YARDLEY', .45, "road to Yardley's Ferry", 1), ('TRE76-ROAD-NEWTOWN', .55, 'road to Newtown', 0), ('TRE76-ROAD-WRIGHTSTOWN', .6, 'road to Wrightstown', 0), ('TRE76-ROAD-BEATTY', .4, "road to Beatty's Ferry", 1), ('TRE76-ROAD-TRENTON-FERRY', .5, 'ferry road', 1),
                                ('TRE76-ST-KING', .24, 'King Street', 1), ('TRE76-ST-KING', .68, 'King Street', 1), ('TRE76-ST-QUEEN', .3, 'Queen Street', 1), ('TRE76-ST-QUEEN', .74, 'Queen Street', 1), ('TRE76-ST-SECOND', .5, 'Second Street', 1), ('TRE76-ST-THIRD', .72, 'Third Street', 1), ('TRE76-ST-FRONT', .55, 'Front Street', 1), ('TRE76-LANE-QUAKER', .7, 'Quaker Lane', 1), ('TRE76-LANE-BEAKES', .5, "Beakes's lane", 1)):
    on(fid, share, text, level)
for fid, share, text, level in (('TRE76-JACOBS', .13, 'Jacobs Creek', 0), ('TRE76-JACOBS', .62, 'Jacobs Creek', 0), ('TRE76-ASSUNPINK', .45, 'Assunpink Creek', 0), ('TRE76-ASSUNPINK', .035, 'Assunpink Creek', 1), ('TRE76-SHABAKUNK', .3, 'Shabakunk Creek', 0), ('TRE76-PETTYS-UP', .6, "Petty's Run", 1), ('TRE76-BND-NJ-PA', .36, 'Delaware River', 0), ('TRE76-BND-NJ-PA', .53, 'Delaware River', 0), ('TRE76-BND-NJ-PA', .625, 'Delaware River', 1)): on(fid, share, text, level, 'water')
for text, la, lo in (('Trenton', 40.2203, -74.765), ('Pennington', 40.3286, -74.7905), ('Newtown', 40.2293, -74.9368), ('Maidenhead', 40.297, -74.7295)): add(text, la, lo, 0, 'town')
for text, la, lo, lv in (("McKonkey's Ferry", 40.29672, -74.86753, 0), ('Bear Tavern', 40.30918, -74.84857, 0), ('Birmingham', 40.26672, -74.81906, 0), ('Trenton Ferry', 40.2089, -74.7658, 0), ("Yardley's Ferry", 40.2447, -74.8236, 0), ("Howell's Ferry", 40.25217, -74.84155, 0), ("Beatty's Ferry", 40.22161, -74.77645, 1)): add(text, la, lo, lv, 'place')
def mid(fid): r = F[fid]['geometry']['coordinates'][0]; return (max(p[1] for p in r) + min(p[1] for p in r)) / 2, (max(p[0] for p in r) + min(p[0] for p in r)) / 2
for fid, text in (('RALLHQ', "Rall's headquarters"), ('CHURCH', 'English Church'), ('BARRACKS', 'barracks'), ('MEETING', "Friends' Meeting House"), ('HERMITAGE', 'The Hermitage'), ('MILL', 'mill'), ('E-MOORE', "Benjamin Moore's"), ('E-EVERETT', "Everett's Tavern"), ('E-YARD', "John Yard's"), ('E-CADWALADER', "Colonel Cadwalader's"), ('E-HUNT', "Edward Hunt's")): add(text, *mid('TRE76-' + fid), 1, 'landmark')
add('mill pond', 40.21822, -74.7625, 1, 'water', 8, True); add('bridge', 40.21806, -74.76413, 1, 'landmark'); add('orchard', 40.2217, -74.7624, 1, 'area', rough=True); add('NEW JERSEY', 40.287, -74.806, 0, 'area', rough=True); add('PENNSYLVANIA', 40.247, -74.868, 0, 'area', rough=True)

# ---- the base: in the i button, not on the menu; Faden stays the opening map
B = data_io.table(RW, 'Playback settings'); why = 'A test (Morgan, 24 Dec 2026, claude/trenton-recon-map-prompt.md): offered from the i button until he decides whether it becomes the default (SR-02, SR-15).'
for k, v in (('id', 'r76t'), ('label', '1776 with terrain'), ('short', '1776'), ('recon', RID), ('hidden', True), ('note', 'The ground in 1776 as WarMapper reconstructs it, with the lie of the land: the march roads from the army\'s own survey of 1779, the streets and houses of the town, the ferries and creeks.'),
             ('terrain', json.dumps({'zoom': 13, 'extent': [-75.03, 40.075, -74.60, 40.435], 'open_m': 60, 'smooth_m': 50, 'relief': 3, 'spots_from': 13.6, 'doubt': False,
                                     'about': 'In the United States these tiles come from the USGS\'s National Elevation Dataset, a survey of the bare ground with no buildings or trees in it. Bumps narrower than about 60 m are taken off and the rest smoothed over about 50 m. Heights are in metres, good to a metre or two. This is today\'s ground, not that of 1776: Trenton is built over, '
                                              'the river bank there is filled out, and the airport, the quarries, the wide cuts of the highways and the two canals still show here and there in the shading.',
                                     'beyond': 'Beyond the dotted line the roads of 1776 stop: only the river and today\'s relief and contours are drawn there, so the map fills the window.'}))):
    B.add(dict(playback_id='trenton', setting='bases.6.' + k, value=v, **{'why': why if k == 'hidden' else None, 'what it does': 'Kept off the Type of map menu: the map details offer it, with the note' if k == 'hidden' else None}))

# ---- the gaps this closes or moves on
P = data_io.table(RW, 'Gaps')
def gap(k, t): P.set(k, {'v9 update': ((P.get(k, 'v9 update') or '') + ' 24 Dec 2026: ' + t).strip()})
gap('TG01', 'a survey of the time has now been read: Erskine\'s sheet 87 B of 1779 (S271), good to about 40 m along the whole march. Lt. Fischer\'s plan (S38) and Piel\'s were read as Stryker prints them; both are sketches. Each point of Faden\'s fit left out in turn comes back a median 1.9 km off (0.6 to 3.7 km). No row was changed.')
gap('TG02', 'Erskine (S271) shows no Scotch road and no road from Birmingham south-east to the Pennington road, so Greene\'s way still rests on modern accounts (S63, S273). He puts the River road\'s last kilometre and a half into Trenton up to 250 m north of West State Street, which routes RT04, RT07 and RT11 follow. No row was changed.')
gap('TG12', 'looked at. Elliott\'s Map 4 (S59, p. 46) is marked "Not to Scale" and is a redrawing of the Hessian sketches: it cannot place a brigade more closely than they do.')
data_io.save(); print('done:', len(G.rows) if hasattr(G, 'rows') else '')
