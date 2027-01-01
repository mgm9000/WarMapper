"""The seaboard, 1776-1781: the reconstructed theater map for the HIST 340 Greene brief, to data/recon/seaboard-1776.geojson
(Session 2 of claude/hist-340-greene-brief-prompt.md, 10 Dec 2026, Opus).

  NE_DIR=natural-earth python3 -I pipeline/recon/seaboard_1776_2026_12_10.py

NE_DIR holds the GeoJSON files of github.com/nvkelso/natural-earth-vector (geojson/): ne_10m_coastline, ne_10m_land, ne_10m_minor_islands,
ne_10m_lakes, ne_10m_rivers_lake_centerlines, ne_10m_rivers_north_america, ne_10m_admin_1_states_provinces_lines (public domain, S136).
Needs shapely.

What this is. A WarMapper reconstruction, not a period map, made as sc-1775 was from Mouzon: the main lines of Sayer & Bennett's
"Theatre of War in North America" (London, 1776; S241) laid on today's ground and relief. That map is at about 1:7,500,000, so its own
coast and rivers are out by 10-70 km; they are drawn here on today's courses (Natural Earth, S136), as sc-1775's rivers are fitted to
them, for the rivers and the coast that Sayer & Bennett draw. The James, which Natural Earth lacks, is today's valley floor found from
the elevation tiles (S185; pipeline/recon/seaboard_1776_james.json: the least-cost path along the lowest ground between the river's
mouth, Richmond and Lynchburg). The roads are Sayer & Bennett's own but for the one from Newcastle to Petersburg (NOT_DRAWN, below;
D-458), picked on the scan (seaboard_1776_picks_2026_12_10.json), carried to the ground by the fit (pipeline/georef/sb1776_fit_2026_12_10.py) and joined to the towns they serve; they are good to the fit's
error: 15 km from New York to Philadelphia and York, 25 to 30 km on the roads south of them (ROAD_SURE, below; D-256, 27 Dec 2026). The colony lines are today's state lines where they follow
lines run before the war (Natural Earth, S136), as sc-1775's province lines are.

The seam with sc-1775 (Morgan's rule: in the Carolinas sc-1775's lines govern). Nothing of this map is drawn inside SEAM: the Carolinas
from the Savannah to the Virginia line and east to 77 W, and the sea off them that sc-1775 closes (to 31.95 N and 77 W). On the brief
page sc-1775 is drawn over this map at every zoom (bases[].region_lines "keep"), so the two meet along the seam. Rivers that sc-1775
also draws in southside Virginia (Fry and Jefferson's Staunton, Dan, Banister, Meherrin, Nottoway, Appomattox) are left to it inside its
sheet. A road that crosses the seam is cut there and joined to sc-1775's road at the seam (the road from Petersburg to Occaneechee
meets Mouzon's road from Hillsborough north towards the Dan).

Since 12 Dec 2026: run pipeline/recon/seaboard_1776_sea_gap_2026_12_12.py after this script. It adds the sliver of sea off Tybee that
lies between this map's seam and sc-1775's own closing line at the mouth of the Savannah, which neither map drew. Then the scripts that
add or change its lines, in the order of their dates: seaboard_1776_borders_2026_12_14.py, pipeline/richmond_spur_siege_phone_2026_12_24.py,
pipeline/seaboard_road_precision_2026_12_27.py and pipeline/road_newcastle_petersburg_2026_12_31.py.
"""
import json, math, os, sys
import numpy as np
from shapely.geometry import LineString, MultiLineString, Polygon, MultiPolygon, Point, box, shape, mapping
from shapely.ops import unary_union, nearest_points

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, 'pipeline', 'georef'))
import sb1776_fit_2026_12_10 as FIT
NE = os.environ.get('NE_DIR', 'natural-earth') + '/'
OUT = os.path.join(ROOT, 'data', 'recon', 'seaboard-1776.geojson')
SHEET = [-85.0, 30.8, -69.8, 42.6]   # the window (L-9): every place the brief draws, with a margin (see the PRD line of 10 Dec 2026)
SC = json.load(open(os.path.join(ROOT, 'data', 'recon', 'sc-1775.geojson')))
SCF = {f['properties']['id']: f for f in SC['features']}
D0, D1 = '1775-01-01', '1781-12-31'
SB = 'Sayer & Bennett, The Theatre of War in North America (1776), S241: Mount Vernon, Richard H. Brown collection, IIIF p16829coll42:2'
KX, KY = 111.32 * math.cos(math.radians(37)), 110.9
FEATURES = []


def km(a, b): return math.hypot((a[0] - b[0]) * KX, (a[1] - b[1]) * KY)


def seam():
    """sc-1775's ground: the Carolinas to the Virginia line and 77 W, and the sea it closes off them."""
    sav = SCF['SC75-RIV-SAVANNAH']['geometry']['coordinates'][::-1]   # mouth first
    tug = SCF['PROV-SC-GA-TUGALOO']['geometry']['coordinates']
    vaw = SCF['PROV-NC-VA-WEST']['geometry']['coordinates']; va = SCF['NC75-BND-VA']['geometry']['coordinates']
    ring = sav[:] if sav[0][1] < sav[-1][1] else sav[::-1]   # mouth to head
    ring = [list(p) for p in ring]
    if km(ring[-1], tug[0]) > km(ring[-1], tug[-1]): tug = tug[::-1]
    ring += tug + [[-83.45, tug[-1][1]], [-83.45, vaw[0][1]]] + vaw + va + [[-77.0, va[-1][1]], [-77.0, 31.95], [-80.75, 31.95]]
    return Polygon(ring).buffer(0)


SEAM = seam()
SCBOX = box(*SC['sheet'])
CLIP = box(*SHEET)


def lines_of(g):
    if g.is_empty: return []
    if g.geom_type == 'LineString': return [g]
    if g.geom_type in ('MultiLineString', 'GeometryCollection'): return [x for x in g.geoms if x.geom_type == 'LineString']
    return []


def polys_of(g):
    if g.is_empty: return []
    if g.geom_type == 'Polygon': return [g]
    return [x for x in getattr(g, 'geoms', []) if x.geom_type == 'Polygon']


def rnd(c): return [[round(x, 5), round(y, 5)] for x, y in c]


def add(fid, layer, kind, name, geom, **p):
    q = {'id': 'SB76-' + fid.upper(), 'layer': layer, 'kind': kind, 'name': name, 'desc': name, 'from': D0, 'to': D1, 'review': 'Needs review'}
    q.update(p)
    FEATURES.append({'type': 'Feature', 'properties': q, 'geometry': geom})


def ne_lines(f, filt=None):
    out = []
    for ft in json.load(open(NE + f + '.geojson'))['features']:
        g = ft['geometry']
        if not g: continue
        if filt and not filt(ft['properties']): continue
        s = shape(g).intersection(CLIP)
        out += [(ft['properties'], l) for l in lines_of(s)]
    return out


# ---------------------------------------------------------------- the sea, the coast and the lakes
def coast():
    land = []
    for f in ('ne_10m_land', 'ne_10m_minor_islands'):
        for ft in json.load(open(NE + f + '.geojson'))['features']:
            g = shape(ft['geometry'])
            if g.intersects(CLIP): land.append(g.intersection(CLIP))
    land = unary_union(land)
    sea = CLIP.difference(land).difference(SEAM).simplify(0.003, preserve_topology=True)
    sea = [p for p in polys_of(sea) if p.area > 0.0005]
    add('sea', 'coast', 'sea', 'The Atlantic, the bays and the sounds', mapping(MultiPolygon(sea)), source_id='S136', method='interpolated', confidence='medium', precision_m=1000,
        basis='Today\'s sea (Natural Earth 1:10m land, S136, inverted) inside the sheet, where Sayer & Bennett (S241) draw the same coast, bays and sounds at about 1:7,500,000. '
              'Left out off the Carolinas, where sc-1775 draws its own sea from Mouzon (to 31.95 N and 77 W). Inlets and barrier islands are today\'s, not those of 1776.')
    n = 0
    for p, l in ne_lines('ne_10m_coastline'):
        for x in lines_of(l.difference(SEAM).simplify(0.003)):
            if x.length < 0.05: continue
            n += 1
            add('shore-%d' % n, 'coast', 'shore', 'Sea coast', mapping(LineString(rnd(x.coords))), source_id='S136', method='interpolated', confidence='medium', precision_m=1000,
                basis='Today\'s coast (Natural Earth 1:10m, S136), drawn where Sayer & Bennett (S241) draw the coast; their own line is out by 6-70 km at this scale. '
                      'Inlets and barrier islands are today\'s. Off the Carolinas the coast is sc-1775\'s (Mouzon), which meets this one at the mouth of the Savannah and at 77 W.')
    for ft in json.load(open(NE + 'ne_10m_lakes.geojson'))['features']:
        if 'reservoir' in (ft['properties'].get('featurecla') or '').lower(): continue   # 20th-century lakes behind dams: not on any map of 1776
        g = shape(ft['geometry']).intersection(CLIP).difference(SEAM)
        if g.is_empty or g.area < 0.02: continue
        nm = ft['properties'].get('name') or 'Lake'
        add('lake-' + nm.lower().replace(' ', '-'), 'coast', 'water', nm, mapping(g.simplify(0.003)), source_id='S136', method='interpolated', confidence='medium', precision_m=1000,
            basis='Today\'s lake shore (Natural Earth 1:10m lakes, S136); Sayer & Bennett (S241) draw the lake.')


# ---------------------------------------------------------------- rivers
# Natural Earth name(s) -> the name on the map, width on the ground, a main river (drawn 1.6 px at least)
RIVERS = {
    'Hudson': ('Hudson River', 600, True), 'Connecticut': ('Connecticut River', 300, True), 'Housatonic': ('Housatonic River', 80, False),
    'Delaware': ('Delaware River', 400, True), 'Schuylkill': ('Schuylkill River', 100, False), 'Lehigh': ('Lehigh River', 80, False),
    'Susquehanna': ('Susquehanna River', 500, True), 'W. Branch Susquehanna': ('West Branch of the Susquehanna', 200, False), 'Juniata': ('Juniata River', 100, False),
    'Potomac': ('Potomac River', 500, True), 'Shenandoah': ('Shenandoah River', 120, False), 'S.  Fk.  Shenandoah': ('Shenandoah River', 80, False),
    'Rappahannock': ('Rappahannock River', 300, True), 'York': ('York River', 600, False),
    'Roanoke': ('Roanoke River', 200, True), 'Chowan': ('Chowan River', 300, False), 'Tar': ('Tar River', 150, False), 'Neuse': ('Neuse River', 200, False),
    'Ohio': ('Ohio River', 600, True), 'Allegheny': ('Allegheny River', 300, True), 'Monongahela': ('Monongahela River', 250, False), 'Youghiogheny': ('Youghiogheny River', 80, False),
    'Kanawha': ('Great Kanawha River', 250, False), 'New': ('New River', 150, False), 'Holston': ('Holston River', 150, False), 'Tennessee': ('Tennessee River', 300, True),
    'Ogeechee': ('Ogeechee River', 100, False), 'Altamaha': ('Altamaha River', 300, True), 'Oconee': ('Oconee River', 120, False), 'Ocmulgee': ('Ocmulgee River', 120, False),
    'St. Marys': ('St Marys River', 100, False), 'Chattahoochee': ('Chattahoochee River', 200, False), 'Dan': ('Dan River', 120, False), 'Meherrin': ('Meherrin River', 60, False),
    'Nottoway': ('Nottoway River', 60, False), 'Cumberland': ('Cumberland River', 200, False),
}
SC_VA = {'Roanoke', 'Dan', 'Meherrin', 'Nottoway'}   # sc-1775 draws these in its sheet (Mouzon, and Fry and Jefferson north of 36.75 N)


def rivers():
    seen = {}
    for f in ('ne_10m_rivers_lake_centerlines', 'ne_10m_rivers_north_america'):
        for p, l in ne_lines(f, lambda p: (p.get('name') or '') in RIVERS):
            nm = p['name']; g = l.difference(SEAM)
            if nm in SC_VA: g = g.difference(SCBOX)
            for x in lines_of(g.simplify(0.004)):
                if x.length < 0.08: continue
                seen.setdefault(nm, []).append(x)
    for nm, ls in seen.items():
        title, w, main = RIVERS[nm]; merged = unary_union(ls)
        try:
            from shapely.ops import linemerge
            merged = linemerge(merged)
        except Exception: pass
        for i, x in enumerate(lines_of(merged)):
            add('riv-%s-%d' % (nm.lower().replace('.', '').replace(' ', '-'), i + 1), 'rivers', 'stream', title, mapping(LineString(rnd(x.coords))), source_id='S136', method='interpolated',
                confidence='medium', precision_m=1500, width_m=w, min_px=1.6 if main else 1.0,
                basis='Today\'s course (Natural Earth 1:10m, S136; reservoirs of the 20th century included where Natural Earth draws the river through them), drawn because Sayer & Bennett (S241) '
                      'draw and name this river; their own line is out by 10-70 km at this scale (pipeline/georef/sb1776_fit.json).' +
                      (' Inside sc-1775\'s sheet the river is that map\'s (Mouzon, or Fry and Jefferson).' if nm in SC_VA else ''))
    J = json.load(open(os.path.join(HERE, 'seaboard_1776_james.json')))
    x = LineString(J).simplify(0.004).difference(SEAM)
    for i, y in enumerate(lines_of(x)):
        add('riv-james-%d' % (i + 1), 'rivers', 'stream', 'James River', mapping(LineString(rnd(y.coords))), source_id='S185', method='interpolated', confidence='low', precision_m=1500,
            width_m=600, min_px=1.6,
            basis='Today\'s valley floor, found from the elevation tiles (Terrain Tiles on AWS, Terrarium, zoom 10, S185): the lowest path between the river\'s mouth in Hampton Roads, '
                  'Richmond and Lynchburg (pipeline/recon/seaboard_1776_james.json). Natural Earth has no James. Sayer & Bennett (S241) draw and name it, from the capes to the Blue Ridge.')


# ---------------------------------------------------------------- colony lines
LINES = [  # Natural Earth pair -> name, what it follows
    ({'Pennsylvania', 'Maryland'}, 'Pennsylvania and Maryland (the line run in 1763-67)'),
    ({'Delaware', 'Maryland'}, 'The lower counties (Delaware) and Maryland'),
    ({'Delaware', 'Pennsylvania'}, 'The lower counties (Delaware) and Pennsylvania (the twelve-mile circle)'),
    ({'New York', 'New Jersey'}, 'New York and New Jersey'),
    ({'Connecticut', 'New York'}, 'Connecticut and New York'),
    ({'Massachusetts', 'Connecticut'}, 'Massachusetts and Connecticut'),
    ({'Massachusetts', 'Rhode Island'}, 'Massachusetts and Rhode Island'),
    ({'Rhode Island', 'Connecticut'}, 'Rhode Island and Connecticut'),
    ({'Massachusetts', 'New York'}, 'Massachusetts and New York'),
    ({'Pennsylvania', 'New York'}, 'Pennsylvania and New York (the 42nd parallel)'),
    ({'North Carolina', 'Virginia'}, 'Virginia and North Carolina (the line of 1728)'),
    ({'Maryland', 'Virginia'}, 'Maryland and Virginia (on the Eastern Shore)'),
]


def colony_lines():
    n = 0
    for p, l in ne_lines('ne_10m_admin_1_states_provinces_lines', lambda p: p.get('ADM0_A3') == 'USA'):
        pair = {p.get('NAME_L'), p.get('NAME_R')}; hit = [nm for s, nm in LINES if s == pair]
        if not hit: continue
        g = l.difference(SEAM).difference(SCBOX) if pair == {'North Carolina', 'Virginia'} else l.difference(SEAM)
        if pair == {'Pennsylvania', 'New York'}: g = g.intersection(box(-79.77, 41.9, -75.3, 42.05))   # the 42nd parallel only: the Erie triangle was not Pennsylvania's until 1792
        if pair == {'Maryland', 'Virginia'}: g = g.intersection(box(-76.3, 37.5, -75.0, 38.1))   # the Eastern Shore only: elsewhere the line is the Potomac, drawn as the river
        for x in lines_of(g.simplify(0.003)):
            if x.length < 0.05: continue
            n += 1
            add('bnd-%d' % n, 'boundaries', 'boundary', hit[0], mapping(LineString(rnd(x.coords))), source_id='S136', method='interpolated', confidence='low', precision_m=3000,
                basis='Today\'s state line (Natural Earth 1:10m, S136), which follows the colonial line where that had been run before the war; Sayer & Bennett (S241) draw the line, dotted, '
                      'at about 1:7,500,000. Lines not run or still disputed in 1776-81 are not drawn (Pennsylvania\'s west, Virginia\'s claims beyond the mountains, Vermont, the Floridas).')


# ---------------------------------------------------------------- roads
TOWNS = {c[0].split(' (')[0].split(',')[0]: [c[4], c[3]] for c in FIT.CONTROLS}
TOWNS['Fredericksburg'] = TOWNS.pop('Falmouth'); TOWNS['Richmond'] = TOWNS.pop('Westham')


# How sure each road is, in metres, and why (Morgan, 27 Dec 2026, D-256 (audit): "Move forward with recommendation"; every road said 15000 before).
# Read from pipeline/georef/sb1776_fit.json, `left_out_km`: how far off a town is found again when the fit is made without it. A road takes the
# worst figure of the towns it runs between, in steps of 5 km: not under 25 (the median about the Chesapeake is 24.3) and not over 30, the range
# Morgan approved. A road not named here keeps 15000. pipeline/seaboard_road_precision_2026_12_27.py puts the same figures into the built file.
SURE = ' How sure: good to about %d km. Left out of the fit in turn, %s'
ROAD_SURE = {
    'road-philadelphia-baltimore': (30000, SURE % (30, 'Baltimore is found again 32.1 km off and Philadelphia 10.7, so the road is least sure towards Baltimore.')),
    'road-baltimore-annapolis': (30000, SURE % (30, 'Baltimore is found again 32.1 km off and Annapolis 26.0.')),
    'road-york-alexandria': (25000, SURE % (25, 'Alexandria is found again 22.0 km off and York 4.3; the median about the Chesapeake, which the road runs down into, is 24.3.')),
    'road-alexandria-falmouth': (25000, SURE % (25, 'Alexandria is found again 22.0 km off and Falmouth 16.5; the median about the Chesapeake is 24.3.')),
    'road-falmouth-petersburg': (25000, SURE % (25, 'Falmouth is found again 16.5 km off. Newcastle is not one of the fit\'s points; the median about the Chesapeake is 24.3. So it is given the '
                                                    'figure of the road it carries on, from Alexandria.')),
    'road-newcastle-petersburg': (25000, SURE % (25, 'Westham is found again 3.3 km off and Petersburg 2.7. The two small figures flatter the road: the two towns are 34 km apart, so each holds '
                                                     'the other in place, and the map\'s Westham is tied to Richmond, 9 km below it. So it is given the figure of the traced road it carries on, '
                                                     'and no better. That is how far off the line may lie; that no map read shows it is said by its method, and by its low confidence.')),
    'road-petersburg-occaneechee': (30000, SURE % (30, 'Hillsborough (Occaneechee on the map) is found again 31.0 km off and Petersburg 2.7, so the road is less sure the further it runs from Petersburg.')),
}


# A road picked as one line that Sayer & Bennett draw only in part (D-458; Morgan, 31 Dec 2026: "Do (a)"). The full scan was read again on 31 Dec 2026.
# Their road from Falmouth reaches the York across from Newcastle (scan 3335, 3568). From Newcastle's mark (3345, 3584) it goes on toward
# Williamsburg. They mark Westham and Petersburg and draw no road from Newcastle to either. So the line is cut in two at its bend nearest Newcastle,
# after the smoothing, and no point moves: the first part keeps the id and `traced`, the second takes an id of its own and `interpolated`, the
# format's word for "not on any map".
NOT_DRAWN = {'road-falmouth-petersburg': {
    'at': [3345, 3584], 'name': 'Road from Falmouth by Fredericksburg to Newcastle',
    'ends': (' Its first end is moved 2.0 km to Fredericksburg. It stops at this line\'s bend nearest Newcastle\'s mark on their map (scan 3345, 3584; by the fit 37.6500 N, 77.0978 W), %.1f km from it, because '
             'the smoothing cuts the corner there. Their road is engraved as far as the river, across from that mark. From Newcastle it goes on toward Williamsburg, which is not drawn here.'),
    'id': 'road-newcastle-petersburg', 'then': 'Road from Newcastle by Westham to Petersburg (inferred)',
    'desc': 'The way on to Petersburg, where Sayer & Bennett mark the towns and draw no road', 'source_id': 'S244',
    'basis': ('Inferred: not on any map read. Sayer & Bennett (S241) mark Newcastle, Westham and Petersburg, but draw no road from Newcastle to Westham or from Westham to Petersburg; from Newcastle '
              'their road goes toward Williamsburg. Method: a line set by hand on the scan through their marks for the three towns, with one bend between each two, carried to the ground by the fit '
              '(pipeline/georef/sb1776_fit_2026_12_10.py) and smoothed; its last end is moved 0.1 km to Petersburg. Fry and Jefferson\'s map of Virginia (S152) has been read here only for rivers and the Great Wagon Road, '
              'not for this road. Why it stays: Greene stopped at Richmond from 16 to 21 Nov 1780 on his way south '
              'and went on by Petersburg (S244 pp. 484-485, 500-501, 543), so he crossed this ground. No source read names the road he took.')}}


# A line picked as a road that is a river on their map (D-619; Morgan, 1 Jan 2027: "Remove it."). The head of the river that comes into the bay between
# Joppa and Annapolis (the Patapsco, by its place). Its picks stay in the picks file as the record; no road is made of them.
NOT_A_ROAD = ('road-annapolis-cross',)

# Roads that Sayer & Bennett draw only in part, with no line of their own to cut them at (D-619, 1 Jan 2027). The line, method and figures stand; the
# basis says so. pipeline/road_cross_removed_2027_01_01.py puts the same words into the built file.
IN_PART = {'road-ny-philadelphia': ' Their map draws this road in part: from the head of Newark Bay to Philadelphia. Nothing is drawn from New York to there, about 29 km.',
           'road-philadelphia-baltimore': ' Their map draws this road in part: there is a gap of about 15 km at the Susquehanna, and a short stub leads from Baltimore\'s mark to the west bank.'}


def chaikin(c, n=2):
    for _ in range(n):
        out = [c[0]]
        for a, b in zip(c, c[1:]): out += [[0.75 * a[0] + 0.25 * b[0], 0.75 * a[1] + 0.25 * b[1]], [0.25 * a[0] + 0.75 * b[0], 0.25 * a[1] + 0.75 * b[1]]]
        c = out + [c[-1]]
    return c


def roads():
    P = json.load(open(os.path.join(HERE, 'seaboard_1776_picks_2026_12_10.json')))['roads']; built = {}; notes = {}
    for rid, r in P.items():
        if rid in NOT_A_ROAD: continue
        g = FIT.to_ground(r['line'])
        ends = r.get('towns', [])
        for end, t in ((0, ends[0] if ends else None), (-1, ends[-1] if len(ends) > 1 else None)):
            if t and t in TOWNS:
                d = km(g[end], TOWNS[t]); notes.setdefault(rid, []).append('%s end moved %.1f km to %s' % ('first' if end == 0 else 'last', d, t)); g[end] = TOWNS[t]
        built[rid] = g
    for rid, g in built.items():
        line = LineString(chaikin(g)); parts = lines_of(line.difference(SEAM))
        basis = ('Sayer & Bennett\'s road (%s), picked by hand on the scan at every bend and every 17-29 km, carried to the ground by the fit (pipeline/georef/sb1776_fit_2026_12_10.py: '
                 'found again 3 km off in southside Virginia, 9-11 km about New York and Philadelphia, 24 km about the Chesapeake, median 16 km) and smoothed. Its ends are moved to the towns it serves '
                 '(%s). Which way an army went on it is for the playbacks to show, from their sources.') % (SB, '; '.join(notes.get(rid, [])) or 'none')
        if rid == 'road-petersburg-occaneechee':
            # inside North Carolina the roads are Mouzon's (sc-1775): Sayer & Bennett's road is followed from Petersburg only until it meets one
            # of them, and ends on it there; the stretch past the seam is no more than that join
            c = [list(p) for p in line.coords]
            if km(c[0], TOWNS['Petersburg']) > km(c[-1], TOWNS['Petersburg']): c = c[::-1]
            MR = {k: LineString(v['geometry']['coordinates']) for k, v in SCF.items() if v['properties']['layer'] == 'roads' and k.startswith(('NC75', 'SC75'))}
            cut = None
            for i, p in enumerate(c):
                if not SEAM.contains(Point(p)): continue
                k, q = min(((k, nearest_points(l, Point(p))[0]) for k, l in MR.items()), key=lambda kq: km(p, [kq[1].x, kq[1].y]))
                if km(p, [q.x, q.y]) < 4.0: cut = (i, k, [q.x, q.y]); break
            assert cut, 'the road from Petersburg meets no Mouzon road'
            i, k, q = cut; inside = sum(km(a, b) for a, b in zip(c, c[1:]) if SEAM.contains(Point(b)) and c.index(b) <= i)
            c = c[:i] + [q]; parts = [LineString(c)]
            basis += (' In North Carolina the roads are Mouzon\'s (sc-1775): this road is followed past the Virginia line only until it meets his %s (%s), %.0f km on, '
                      'and ends on it there; from there Mouzon\'s road carries it on. Sayer & Bennett draw it on to Occaneechee (Hillsborough).' % (SCF[k]['properties']['name'], k, inside))
            notes.setdefault(rid, []).append('meets %s %.0f km past the Virginia line' % (k, inside))
        basis += IN_PART.get(rid, '')
        sure, why = ROAD_SURE.get(rid, (15000, '')); basis += why
        cut = NOT_DRAWN.get(rid)
        if cut:
            c = rnd(parts[0].coords); at = FIT.to_ground([cut['at']])[0]; i = min(range(len(c)), key=lambda j: km(c[j], at)); assert len(parts) == 1
            basis = basis[:basis.index(' Its ends are moved')] + cut['ends'] % km(c[i], at) + ' Which way an army went on it is for the playbacks to show, from their sources.' + why
            add(rid, 'roads', 'road', cut['name'], mapping(LineString(c[:i + 1])), source_id='S241', method='traced', confidence='low', precision_m=sure, basis=basis, **{'class': 'main'})
            sure, why = ROAD_SURE[cut['id']]
            add(cut['id'], 'roads', 'road', cut['then'], mapping(LineString(c[i:])), desc=cut['desc'], source_id=cut['source_id'], method='interpolated', confidence='low', precision_m=sure,
                basis=cut['basis'] + why, **{'class': 'main'})
            continue
        for i, x in enumerate(parts):
            add(rid + ('-%d' % (i + 1) if len(parts) > 1 else ''), 'roads', 'road', P[rid]['name'], mapping(LineString(rnd(x.coords))), source_id='S241', method='traced', confidence='low',
                precision_m=sure, basis=basis, **{'class': 'main'})
    return notes


def main():
    coast(); rivers(); colony_lines(); notes = roads()
    G = {'type': 'FeatureCollection', 'name': 'seaboard-1776', 'title': 'The seaboard, 1776-1781: reconstructed theater map (WarMapper)',
         'note': 'A WarMapper reconstruction, not a period map: Sayer & Bennett\'s Theatre of War (1776) laid on today\'s ground; the coast and rivers on today\'s courses, '
                 'the roads Sayer & Bennett\'s, fitted. Nothing is drawn inside the seam with sc-1775 (the Carolinas). See pipeline/recon/seaboard_1776_2026_12_10.py. [longitude, latitude], WGS 84.',
         'sheet': SHEET, 'seam': mapping(SEAM.simplify(0.002)), 'features': FEATURES}
    json.dump(G, open(OUT, 'w'), separators=(',', ':'))
    from collections import Counter
    print(OUT, len(FEATURES), dict(Counter(f['properties']['layer'] for f in FEATURES)), os.path.getsize(OUT))
    for k, v in notes.items(): print(' ', k, '; '.join(v))


if __name__ == '__main__':
    main()
