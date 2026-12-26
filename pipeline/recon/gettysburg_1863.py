"""Gettysburg, July 1863: the reconstructed base map's features, to data/recon/gettysburg-1863.geojson. Part 1 (Prompt 2): roads, railroad, water, the town. Woods, fences and houses follow (Prompt 3).

  python3 pipeline/recon/gettysburg_1863.py <folder of the park's layers, unzipped> <osm-roads.json>

What this is. A WarMapper reconstruction, not a period map. Nothing here has been checked by a historian.

Roads. Which roads there were is Warren's to say (S300, surveyed 1868 to 1869, revised 1873) on his sheet, and Hopkins's (S301, 1858) beyond it. Where a road of today lies on Warren's line (6.5 m at the median over 620 places,
pipeline/georef/gettysburg_road_test.py) today's line is drawn (OpenStreetMap, S39): `along` walks it from place to place on the named roads. Where today's road has moved off his line, or is gone, his own line is drawn, read off his
sheet laid on the ground (`T`, metres east and north of the Diamond). Hopkins can say which roads there were but not where (67 m at the median, 228 m at worst), so beyond Warren every road is today's line, medium at best.
Left out on purpose: the park avenues, the National Cemetery's drives, US 15, the new streets, and the Springs road and horse railroad west of the town (the hotel they served was opened after the war).

Water. The Park Service's 1863 layers (S302), off their old grid: `stmpy63` where it draws both banks, else `stream63`. Where the two would draw a bank twice, once. North of them today's streams (S39).

Railroad. Track from the depot east: Warren's line, on which today's track still lies to about 15 m; the park's own line is up to 25 m from both. West of the depot the bed only: the park's layer has no track there. Warren
draws ties for another 400 m west, in 1868 to 1869.
"""
import heapq, json, math, os, sys
import numpy as np
from shapely.geometry import LineString, MultiLineString, Point, Polygon, box
from shapely.ops import linemerge, substring, unary_union

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); sys.path[:0] = [HERE, os.path.join(ROOT, 'pipeline', 'georef')]
import gettysburg_warren_fits as F
from gettysburg_unit_shift import layer as park_layer

OUT = os.path.join(ROOT, 'data', 'recon', 'gettysburg-1863.geojson'); SHEET = [-77.305, 39.780, -77.180, 39.900]; DAY = ('1863-07-01', '1863-07-03')
BX = box(*F.xy(SHEET[1], SHEET[0]), *F.xy(SHEET[3], SHEET[2])); WARREN = (-4990, -5640, 3250, 2915)          # his neat line on the ground, metres
FEATURES = []


def LL(P): return [[round(float(b), 6), round(float(a), 6)] for a, b in F.latlon(np.asarray(P, float))]
def lines(g): return [q for q in getattr(g, 'geoms', [g]) if q.geom_type == 'LineString' and q.length > 1]
def polys(g): return [q for q in getattr(g, 'geoms', [g]) if q.geom_type == 'Polygon']


def feat(fid, layer, kind, desc, geom, coords, src, method, conf, prec, basis, **more):
    p = dict(id=fid, layer=layer, kind=kind, desc=desc, source_id=src, method=method, confidence=conf, precision_m=prec, basis=basis, review='Needs review'); p['from'], p['to'] = DAY; p.update({k: v for k, v in more.items() if v is not None})
    FEATURES.append(dict(type='Feature', properties=p, geometry=dict(type=geom, coordinates=coords)))


# ---------------------------------------------------------------- today's map
class Today:
    def __init__(self, path):
        self.G = {}; self.at = {}; self.water = []; self.rail = []
        for e in json.load(open(path, encoding='utf-8'))['elements']:
            t = e['tags']; g = np.array([(p['lat'], p['lon']) for p in e['geometry']]); P = F.xy(g[:, 0], g[:, 1])
            if t.get('waterway') in ('stream', 'river'): self.water.append((t.get('name'), LineString(P)))
            elif t.get('railway') == 'rail': self.rail.append((t.get('name'), P, g))
            elif 'highway' in t:
                K = [tuple(np.round(q, 6)) for q in g]
                for k, p in zip(K, P): self.at[k] = p
                for a, b, p, q in zip(K, K[1:], P, P[1:]):
                    d = float(np.hypot(*(p - q)))
                    for u, v in ((a, b), (b, a)): self.G.setdefault(u, []).append((v, d, t.get('name') or ''))

    def along(self, names, *way):
        """The line of today's roads of these names from place to place (metres). A step on another road costs forty times as much, so it is taken only across a junction."""
        names = set(names.split('|')); near = [k for k, L in self.G.items() if any(n in names for _, _, n in L)]; X = np.array([self.at[k] for k in near]); out = []; self.off = 0
        stops = [near[int(np.hypot(*(X - w).T).argmin())] for w in np.array(way, float)]
        for a, b in zip(stops, stops[1:]):
            D = {a: 0}; back = {}; Q = [(0, a)]
            while Q:
                d, u = heapq.heappop(Q)
                if u == b: break
                if d > D[u]: continue
                for v, w, n in self.G[u]:
                    e = d + w * (1 if n in names else 40)
                    if e < D.get(v, 1e18): D[v] = e; back[v] = (u, n, w); heapq.heappush(Q, (e, v))
            path = [b]; u = b
            while u != a: v, n, w = back[u]; self.off += 0 if n in names else w; path.append(v); u = v
            out += [self.at[k] for k in path[::-1]][1 if out else 0:]
        return [tuple(p) for p in out]


ON = 'On Warren\'s sheet (S300). Today\'s road lies on his line, 6.5 m from it at the median over 620 places on 27 roads and 16 m at the 90th percentile, so today\'s line is drawn (S39).'
HIS = 'Warren\'s own line (S300), read off his sheet laid on the ground. '
SW = ' This corner of his sheet is the worst fitted: up to 70 m.'
HOP = 'Hopkins (S301) shows this road in 1858. He cannot place it (67 m at the median, 228 m at worst), so today\'s road is drawn (S39).'
DONE = {}


def road(fid, layer, desc, P, src, method, conf, prec, basis, name=None, main=False):
    """One road. Its line is cut at Warren's edge: beyond it the source is Hopkins, whatever the road is on the sheet."""
    g = LineString(P).simplify(.8).intersection(BX); W = box(*WARREN); n = 0; DONE[fid] = LineString(P)
    for part, inside in ((g.intersection(W), True), (g.difference(W), False)):
        for q in lines(part):
            if q.length < 25: continue
            n += 1; a = (src, method, conf, prec, basis) if inside else ('S301', 'traced', 'medium', 100, HOP)
            feat('GET63-' + fid + ('' if n == 1 else '-%d' % n), layer, 'road', desc, 'LineString', LL(q.coords), *a, name=name, **{'class': 'main' if main else 'minor'})


def roads(T):
    A = T.along
    def on(fid, desc, names, *way, layer='roads', name=None, main=False, conf='medium', prec=20, basis=ON):
        P = A(names, *way)
        for i in (0, -1):          # the four streets are carried to the middle of the Diamond (today a traffic circle)
            if math.hypot(*P[i]) < 60: P = [(0.0, 0.0)] + P if i == 0 else P + [(0.0, 0.0)]
        road(fid, layer, desc, P, 'S300', 'traced', conf, prec, basis, name, main)
        if T.off > 60: print('  %s: %.0f m on roads of other names' % (fid, T.off))
    def his(fid, desc, P, layer='roads', name=None, main=False, conf='medium', prec=20, why=''): road(fid, layer, desc, P, 'S300', 'traced', conf, prec, HIS + why, name, main)
    M = dict(layer='pikes', main=True); W, E, N, S = -6500, 4500, 7800, -5800
    # the ten roads that met at the town
    on('RD-CHAMBERSBURG', 'The Chambersburg Pike', 'Chambersburg Road|Buford Avenue|Chambersburg Street', (W, 3600), (-5000, 2650), (-2700, 1290), (-1180, 410), (-480, 0), (0, 0), name='Chambersburg Pike', **M)
    fw = [(-4488, -1363), (-4407, -1312), (-4321, -1273), (-4214, -1227), (-4113, -1197), (-4000, -1159), (-3850, -1123), (-3679, -1071), (-3539, -1018), (-3421, -980), (-3314, -948), (-3196, -913), (-3100, -881)]
    west = A('Fairfield Road', (W, -1100), (-4540, -1372)); east = A('Fairfield Road|West Middle Street', (-2900, -795), (-1170, -120), (-190, -130), (0, -130))
    road('RD-FAIRFIELD', 'pikes', 'The Fairfield road ("Hagerstown road" on Warren)', west + fw + east, 'S300', 'traced', 'medium', 20, ON + ' From the Black Horse Tavern for 1.6 km east today\'s road has been moved up to 40 m south, and Warren\'s own line is drawn.', 'Fairfield road', True)
    on('RD-BALTIMORE', 'The Baltimore Pike', 'Baltimore Street|Baltimore Pike', (0, -30), (0, -600), (330, -1010), (1130, -2130), (2500, -3480), (E, -5200), name='Baltimore Pike', **M)
    on('RD-YORK', 'The York pike', 'York Street|York Road', (30, 0), (370, 5), (980, 410), (2630, 1500), (E, 2300), name='York pike', **M)
    on('RD-HANOVER', 'The Hanover road', 'Hanover Street|Hanover Road|York Street', (372, 5), (560, 5), (1190, -10), (1600, -170), (3160, -830), (E, -1500), name='Hanover road', **M)
    on('RD-CARLISLE', 'The Carlisle road', 'Carlisle Street|Biglerville Road', (0, 30), (0, 1000), (-20, 1800), (-400, 2900), (-1280, 6800), (-1700, N), name='Carlisle road', **M)
    hb = A('Old Harrisburg Road', (310, 800), (725, 1545), (1370, 2650), (3540, 6850), (4300, N)); road('RD-HARRISBURG', 'pikes', 'The Harrisburg road', [(5, 248), (161, 532), (236, 670), (300, 790)] + hb[1:], 'S300', 'traced', 'medium', 20, ON + ' In the town, where the streets were laid out anew, Warren\'s own line.', 'Harrisburg road', True)
    mb = A('Mummasburg Road', (-420, 905), (-880, 1475), (-1955, 2630), (-5040, 6070)); road('RD-MUMMASBURG', 'pikes', 'The Mummasburg road', [(-11, 222), (-171, 462), (-198, 485), (-300, 655), (-396, 811)] + mb[1:], 'S300', 'traced', 'medium', 20, ON + ' In the town, where the streets were laid out anew, Warren\'s own line.', 'Mummasburg road', True)
    on('RD-EMMITSBURG', 'The Emmitsburg road', 'Steinwehr Avenue|Emmitsburg Road', (0, -750), (-170, -1060), (-520, -1700), (-1620, -3240), (-2700, S), name='Emmitsburg road', **M)
    on('RD-TANEYTOWN', 'The Taneytown road', 'Taneytown Road|South Washington Street|Steinwehr Avenue', (-187, -1000), (-155, -1130), (100, -2900), (0, -4060), (110, S), name='Taneytown road', **M)
    # the cross roads
    on('RD-HERR-S', 'The road along Herr Ridge, south of the pike', 'Herrs Ridge Road', (-2640, 1290), (-3200, 370), (-4110, -1200))
    on('RD-HERR-N', 'The road along Herr Ridge, north of the pike', 'Herrs Ridge Road', (-2620, 1270), (-2390, 1480), (-1955, 2640), (-1780, 3300), (-1150, 6400))
    on('RD-OLD-MILL', 'The road over Herr Ridge and Willoughby Run by the Harman farm (Old Mill Road today)', 'Old Mill Road', (-5020, 1290), (-3260, 330), (-2270, -30), (-2000, -480))
    on('RD-KNOXLYN', 'The road south-west from the pike by Louis Hoppy\'s (Knoxlyn Road today)', 'Knoxlyn Road', (-4250, 2210), (-4760, 1460), (-5020, 1290), (W, 700))
    his('RD-BELMONT', 'The road north from the pike by J. Goodermuth\'s', [(-4260, 2214), (-4228, 2250), (-4184, 2310), (-4136, 2354), (-4092, 2402), (-4048, 2478), (-3976, 2570), (-3928, 2650), (-3817, 2786), (-3650, 2965)], why='Today\'s Belmont Road leaves his line for its last 500 m and crosses the railroad further east.')
    on('RD-TABLE-ROCK', 'The Table Rock road', 'Table Rock Road', (-15, 1805), (100, 2300), (205, 2900), (300, 7030), (500, N), name='Table Rock road')
    on('RD-SHEALER', 'The road joining the Table Rock, Harrisburg, Hunterstown and York roads (Boyds School Road and Shealer Road today)', 'Boyds School Road|Shealer Road', (205, 2915), (1370, 2650), (2055, 2260), (2630, 1500))
    on('RD-HUNTERSTOWN', 'The Hunterstown road', 'Hunterstown Road', (1310, 630), (2055, 2260), (2500, 2930), (E, 5000), name='Hunterstown road')
    his('RD-FAIRVIEW', 'The road east from the Hunterstown road beyond the school house', [(2520, 2932), (2600, 2872), (2690, 2822), (2800, 2768), (2880, 2728), (2960, 2692), (3030, 2650), (3090, 2625), (3150, 2620), (3195, 2655)], why='Today\'s Fairview Road and Smith Road are on it in part.')
    on('RD-GOLDENVILLE', 'The road from the Carlisle road to Shrivers Corners (Goldenville Road and Shrivers Corner Road today)', 'Goldenville Road|Shrivers Corner Road', (-1280, 6800), (300, 7030), (3540, 6850))
    on('RD-MARSH-CREEK', 'The road up Marsh Creek from the Black Horse Tavern', 'Blackhorse Tavern Road', (-4540, -1372), (-4850, -760), (-5400, 100), prec=30)
    on('RD-BLACK-HORSE', 'The road from the Black Horse Tavern to Willoughby Run', 'Black Horse Tavern Road|Pumping Station Road', (-4490, -1390), (-4380, -1700), (-3000, -2930), (-2990, -3330), prec=30)
    on('RD-DURBORAW', 'The road to the mill and down Marsh Creek', 'Plank Road', (-4380, -1700), (-4915, -2230), (-4590, -3040), prec=30, basis=ON + SW)
    his('RD-WILLOUGHBY', 'The road from the Fairfield road down Willoughby Run', [(-2676, -752)] + A('Willoughby Run Road', (-2650, -990), (-2900, -1300), (-3570, -2240)), prec=30, why='Today\'s Willoughby Run Road is on it but for its first 250 m.')
    on('RD-MILLERSTOWN', 'The road from Willoughby Run by the Peach Orchard to Little Round Top (Millerstown Road and Wheatfield Road today)', 'Millerstown Road|Wheatfield Road|Pumping Station Road', (-2990, -3330), (-1620, -3240), (-250, -3990), (0, -4060), prec=30)
    his('RD-SAUCKS', 'The road along Marsh Creek, over the covered bridge at John Socks\'s, to Willoughby Run', [(-4600, -3351), (-4483, -3389), (-4291, -3440), (-4131, -3554), (-3992, -3650), (-3864, -3725), (-3845, -3682), (-3789, -3703), (-3720, -3719), (-3672, -3703), (-3560, -3567), (-3448, -3586), (-3331, -3613), (-3228, -3602)], prec=30, why='Today\'s Waterworks Road is on it in part.' + SW)
    on('RD-RED-ROCK', 'The road down the east side of Willoughby Run', 'Red Rock Road', (-3170, -3590), (-3400, -4250), (-3570, -5000), prec=70, basis=ON + SW)
    on('RD-TROSTLE', 'The Trostle farm lane', 'United States Avenue', (-1445, -2960), (-900, -3270), (-400, -3200), layer='lanes', name='Trostle lane', prec=30)
    on('RD-BLACKSMITH', 'The road from the Taneytown road to Granite Schoolhouse', 'Blacksmith Shop Road', (0, -4060), (400, -4000), (1120, -3560), prec=30)
    on('RD-GRANITE', 'Granite Schoolhouse lane', 'Granite Schoolhouse Lane', (90, -2905), (1120, -2900), (1230, -2650), name='Granite Schoolhouse lane', prec=30)
    his('RD-HOSPITAL', 'The road south from Granite Schoolhouse by George Bushman\'s', A('Blacksmith Shop Road|Granite Schoolhouse Lane', (1120, -2900), (1120, -3560)) + A('Hospital Road', (1120, -3560), (1340, -4150), (1376, -4430))[1:] + [(1415, -4673), (1454, -4828), (1541, -5137)], prec=30, why='Today\'s Hospital Road is on it as far as George Bushman\'s and then turns off to the west.')
    on('RD-SACHS', 'The road from the Taneytown road to Rock Creek', 'Sachs Road|Goulden Road', (20, -4300), (860, -4750), (1541, -5137), (2130, -5380), (2660, -5320), prec=30)
    on('RD-HOWE', 'The road east from Lewis Plank\'s', 'Howe Avenue|Wright Avenue', (-400, -4970), (100, -5200), (480, -5310), prec=30)
    his('RD-HIGHLAND', 'The road from the Hanover road round Wolf Hill to the Baltimore Pike', A('Montclair Road', (3060, -780), (2920, -990), (2990, -1200)) + [(2890, -1410)] + A('Highland Avenue Road', (2870, -1440), (2540, -1950), (2930, -2200), (2480, -3410))[1:], prec=30, why='Today\'s Montclair Road and Highland Avenue Road are on it but for 200 m between them.')
    on('RD-RIDGE', 'The road south-east from the Emmitsburg road by M. Curran\'s', 'Ridge Road', (-2400, -5480), (-2050, -5650), prec=30)
    # lanes
    L = dict(layer='lanes')
    on('LN-SEMINARY', 'The lane along Seminary Ridge, by the Lutheran Seminary', 'Seminary Ridge Avenue', (-1180, 410), (-1140, 0), (-1110, -125), name='Seminary lane', **L)
    his('LN-LONG', 'Long Lane', [(-287, -320), (-337, -437), (-405, -560), (-474, -633), (-612, -908), (-730, -1180), (-888, -1340)], name='Long Lane', why='His line is dotted at the south end.', **L)
    for fid, desc, P in (('MCPHERSON', 'The lane to McPherson\'s barn', [(-1664, 693), (-1690, 640), (-1739, 588)]),
                         ('MCLEAN', 'The lane past McLean\'s, at the foot of Oak Ridge', [(-766, 1842), (-764, 1700), (-761, 1598), (-761, 1550), (-766, 1486), (-800, 1400)]),
                         ('MCLEAN-E', 'The lane from McLean\'s to the Carlisle road', [(-761, 1598), (-643, 1536), (-579, 1523), (-546, 1496), (-409, 1373), (-220, 1282), (-11, 1143)]),
                         ('ALMSHOUSE', 'The lane from the Carlisle road to the almshouse', [(-8, 1301), (353, 1095)]),
                         ('COBEAN', 'The lane to S. Cobean\'s', [(-380, 2784), (-745, 2723), (-766, 2596), (-798, 2500)]),
                         ('HOFFMAN', 'The lane by N. Hoffman\'s to the woods on Oak Hill', [(-1562, 2211), (-1541, 2234), (-1129, 2241)]),
                         ('BENDER', 'The lane from the Herr Ridge road to I. Bender\'s', [(-2339, 1621), (-2211, 1613), (-2007, 1504), (-1921, 1427)]),
                         ('BLOCHER', 'The lane to David Blocher\'s', [(37, 1895), (171, 1846)]),
                         ('PLANK', 'The lane to A. Plank\'s', [(-3856, 692), (-3732, 859)]),
                         ('SLYDER', 'The Slyder farm lane', [(-1989, -4358), (-1772, -4397), (-1556, -4476), (-1320, -4663)]),
                         ('CONOVER', 'The lane from the Baltimore Pike to W. Conover\'s', [(2247, -3194), (2101, -3455), (2082, -3629)])):
        his('LN-' + fid, desc, P, prec=20 if P[0][1] > -2500 else 30, **L)


def town(T):
    A = T.along; B = 'Warren draws this street (S300) and the park\'s layer of the streets within the borough line of 1863 (S302) has it. Today\'s line is drawn (S39): the park\'s two sides lie evenly about it.'
    def st(fid, name, names, *way): road('ST-' + fid, 'streets', name, A(names, *way), 'S300', 'traced', 'medium', 15, B, name)
    st('WASHINGTON', 'Washington Street', 'North Washington Street|South Washington Street', (-190, 470), (-190, -130), (-190, -850), (-155, -1130)); st('STRATTON', 'Stratton Street', 'North Stratton Street|South Stratton Street', (185, 560), (185, 0), (190, -270))
    road('ST-STEVENS', 'streets', 'The street across the head of the town', [(-190, 468), (-60, 468), (125, 468)], 'S300', 'traced', 'medium', 15, HIS + 'The park\'s layer has it too (S302).')
    st('MIDDLE', 'Middle Street', 'East Middle Street', (0, -130), (380, -130)); st('HIGH', 'High Street', 'West High Street|East High Street', (-490, -262), (0, -260), (190, -262)); st('WEST', 'West Street', 'West Street', (-475, 0), (-475, -255))
    st('FRANKLIN', 'Franklin Street', 'North Franklin Street|South Franklin Street', (-335, 110), (-333, -262)); st('LIBERTY', 'Liberty Street', 'Liberty Street', (370, 5), (373, -128)); st('BRECKENRIDGE', 'Breckenridge Street', 'Breckenridge Street', (-333, -455), (0, -452)); st('SOUTH', 'South Street', 'South Street', (-190, -580), (0, -575))


def alleys(folder):
    """The park draws both sides of every street. The sides of the streets drawn above are left out; what is left is the alleys and the Diamond, drawn as fine lines."""
    have = unary_union([DONE[k].buffer(21 if k.startswith('RD') else 13) for k in DONE]); m = []; near = box(-500, -640, 400, 130)
    for r, parts in park_layer(folder, 'street63'):
        for p in parts:
            if len(p) > 1: m += [q for q in lines(LineString(p).simplify(.5).intersection(near).difference(have)) if q.length > 30]
    feat('GET63-ALLEYS', 'streets', 'detail', 'Alleys and the sides of the Diamond', 'MultiLineString', [LL(q.coords) for q in m], 'S302', 'AI-extracted', 'medium', 15, 'The Park Service\'s streets within the borough line of 1863, compiled by its historians, off their old grid. Both sides of each alley.')
    q = [p for r, parts in park_layer(folder, 'street63') for p in parts if len(p) > 2 and np.abs(p).max() < 75]; assert q, 'no Diamond'
    c = np.vstack(q); x0, y0 = c.min(0); x1, y1 = c.max(0); feat('GET63-DIAMOND', 'streets', 'detail', 'The Diamond, the square at the middle of the town', 'LineString', LL([(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0)]), 'S302', 'AI-extracted', 'medium', 15, 'The Park Service\'s streets within the borough line of 1863. Warren (S300) draws the same open square; today\'s traffic circle is in it.', name='The Diamond'); print('Diamond', c.min(0), c.max(0))
    print('alleys', len(m), 'lines')


# ---------------------------------------------------------------- water and the railroad
PK = 'The Park Service\'s 1863 layer, made from photographs and Warren\'s maps, off its old grid and corrected onto today\'s roads (3.5 m at the median, 17 m at the 90th percentile).'
NAMED = {'Willoughby Run', 'Rock Creek', 'Marsh Creek', 'Stevens Run', 'Plum Run', 'Pitzer Run', 'White Run', "Blocher's Run", 'Winebrenner Run', 'Benner Run', 'Rose Run'}


def water(folder, T):
    wide = []
    for r, parts in park_layer(folder, 'stmpy63'):
        g = Polygon(parts[0]).buffer(0)
        for h in parts[1:]:          # a ring inside is an island, one outside another piece of the creek
            q = Polygon(h).buffer(0) if len(h) > 3 else None
            if q is None or q.is_empty: continue
            g = g.difference(q) if g.contains(q.representative_point()) else g.union(q)
        wide += [p for p in polys(g.intersection(BX)) if p.area > 60]
    for i, p in enumerate(sorted(wide, key=lambda p: -p.area), 1):
        x, y = p.centroid.coords[0]; nm = 'Rock Creek' if x > 300 and p.area > 3000 else 'Willoughby Run' if -3200 < x < -1900 else None
        feat('GET63-CREEK-%d' % i, 'water', 'water', nm or 'A run', 'Polygon', [LL(p.simplify(.6).exterior.coords)] + [LL(h.simplify(.6).coords) if hasattr(h, 'simplify') else LL(h.coords) for h in p.interiors if Polygon(h).area > 60], 'S302', 'AI-extracted', 'medium', 20, PK + ' Both banks.', name=nm)
    W = unary_union(wide); kept = []; near = lambda g: W.union(unary_union([k for k, _, _ in kept])) if kept else W
    def add(g, tag, gap, least):
        """What of a line is not yet drawn within `gap` metres; an end left short of the water it runs into is carried to it."""
        have = near(None); rest = g.difference(have.buffer(gap)) if not have.is_empty else g
        for q in lines(linemerge(rest) if rest.geom_type == 'MultiLineString' else rest):
            if q.length < least: continue
            c = list(q.coords)
            for end in (0, -1):
                e = Point(c[end]); d = have.distance(e)
                if .5 < d < gap + 6: z = _near(have, e); c = [z] + c if end == 0 else c + [z]
            kept.append((LineString(c), tag, q.length))
    park = [LineString(p).intersection(BX) for r, parts in park_layer(folder, 'stream63') for p in parts if len(p) > 1]; m = linemerge(unary_union([q for g in park for q in lines(g)]))
    for q in sorted(lines(m), key=lambda q: -q.length): add(q, 'park', 13, 120)
    north = [(n, g.intersection(BX).difference(box(-9999, -9999, 9999, 2915))) for n, g in T.water]; west = [(n, g.intersection(BX).difference(box(-9999, 2915, 9999, 9999))) for n, g in T.water if n == 'Marsh Creek']
    byname = {}
    for n, g in north + west: byname.setdefault(n, []).extend(lines(g))
    for n in sorted(byname, key=lambda n: (n is None, -sum(q.length for q in byname[n]))):
        g = linemerge(byname[n]) if len(byname[n]) > 1 else (byname[n] or [None])[0]
        if g is None: continue
        for q in sorted(lines(g), key=lambda q: -q.length): add(q, 'today', 45, 250)
    fork = LineString([(-4374, 2666), (-4417, 2688), (-4476, 2766), (-4554, 2796), (-4643, 2727), (-4731, 2658), (-4830, 2580)]); d = near(None).distance(Point(fork.coords[-1])); c = list(fork.coords) + ([_near(near(None), Point(fork.coords[-1]))] if d < 120 else [])
    feat('GET63-RUN-FORK', 'water', 'stream', 'The run in the woods north of the pike, to Marsh Creek', 'LineString', LL(c), 'S300', 'traced', 'medium', 40, HIS + 'The park\'s layer (S302) has its upper part.', width_m=7, min_px=.9)
    # a name from today's map where it runs beside
    today = {n: unary_union([g for m, g in T.water if m == n]).buffer(28) for n in NAMED if any(m == n for m, _ in T.water)}; num = {'park': 0, 'today': 0}
    by = {}
    for g, tag, L in kept:
        nm = next((n for n, b in today.items() if g.intersection(b).length > .6 * g.length), None); num[tag] += 1; by.setdefault((tag, nm), []).append(LL(g.simplify(1.2).coords))
    for (tag, nm), m in sorted(by.items(), key=lambda q: (q[0][0], q[0][1] or '')):          # one record to a run; the small runs without a name share one
        big = nm in ('Willoughby Run', 'Rock Creek', 'Marsh Creek')
        a = ('S302', 'AI-extracted', 'medium', 20, PK) if tag == 'park' else ('S39', 'traced', 'low', 100, 'Beyond the park\'s layer and Warren\'s sheet: today\'s stream (S39). Hopkins (S301) draws the larger ones, but cannot place them.')
        feat('GET63-RUN-%s%s' % ((nm or 'small').upper().replace(' ', '-').replace("'", ''), '' if tag == 'park' else '-N'), 'water', 'stream', nm or 'Small runs', 'MultiLineString', m, *a, name=nm, width_m=9 if big else 4 if nm else 2, min_px=1.4 if big else .9 if nm else .5)
    print('water: %d pieces with both banks, %s single lines' % (len(wide), num))


def _near(g, e):
    from shapely.ops import nearest_points
    return tuple(nearest_points(g, e)[0].coords[0])


def railroad(T, folder):
    G = {}; at = {}
    for n, P, g in T.rail:
        K = [tuple(np.round(q, 6)) for q in g]
        for k, p in zip(K, P): at[k] = p
        for a, b, p, q in zip(K, K[1:], P, P[1:]):
            d = float(np.hypot(*(p - q))) * (1 if n == 'Hanover Subdivision' else 3)
            for u, v in ((a, b), (b, a)): G.setdefault(u, []).append((v, d, 'r'))
    R = Today.__new__(Today); R.G, R.at = G, at; w = float(BX.bounds[0]); line = LineString(R.along('r', (w - 200, 3900), (-2140, 1230), (0, 130), (3300, 2340), (4500, 2500))); depot = max(p[:, 0].min() for _, q in park_layer(folder, 'rail1863') for p in q if p[:, 0].min() < 100)
    s = next(s for s in np.arange(0, line.length, 5) if line.interpolate(s).x > depot); track = substring(line, s, line.length).intersection(BX); bed = substring(line, 0, s).intersection(BX)
    for i, q in enumerate(lines(track), 1): feat('GET63-RAIL' + ('' if i == 1 else '-%d' % i), 'railroad', 'rail', 'The railroad from Gettysburg to Hanover', 'LineString', LL(q.simplify(.6).coords), 'S300', 'traced', 'medium', 20, 'Warren draws the track ("Gettysburg and Hanover Rail Road"). Today\'s line lies within about 15 m of his, so it is drawn (S39). It starts at the depot, where the Park Service\'s 1863 layer (S302) starts it; that layer\'s own line is up to 25 m from Warren\'s.', name='Hanover railroad')
    for i, b in enumerate(lines(bed), 1):
        m = [LL(q.coords) for d in (4.2, -4.2) for q in lines(b.simplify(.6).offset_curve(d))]
        feat('GET63-BED' + ('' if i == 1 else '-%d' % i), 'railroad', 'detail', 'The unfinished railroad bed, with its cuts: no track in July 1863', 'MultiLineString', m, 'S300', 'traced', 'medium', 20, 'Warren draws the graded bed west to his edge, and Hopkins (S301) dots the line in 1858. Today\'s railroad was laid on it, and its line is drawn (S39). The Park Service\'s 1863 layer (S302) has no track west of the depot; Warren, in 1868 to 1869, draws ties for another 400 m west of it.', name='railroad bed')
    print('railroad: track %.1f km, bed %.1f km; the depot at %.0f m' % (track.length / 1000, bed.length / 1000, depot))


def main(folder, osm):
    T = Today(osm); roads(T); town(T); alleys(folder); railroad(T, folder); water(folder, T)
    ids = [f['properties']['id'] for f in FEATURES]; assert len(ids) == len(set(ids)), [i for i in ids if ids.count(i) > 1]
    json.dump(dict(type='FeatureCollection', name='gettysburg-1863', title='Gettysburg, July 1863: a WarMapper reconstruction', note='Written by pipeline/recon/gettysburg_1863.py. Every feature carries its source, method, confidence and dates.', sheet=SHEET, features=FEATURES), open(OUT, 'w', encoding='utf-8'), separators=(',', ':'), ensure_ascii=False)
    from collections import Counter
    print(Counter((f['properties']['layer'], f['properties']['kind']) for f in FEATURES)); print(len(FEATURES), 'features,', os.path.getsize(OUT) // 1024, 'KB')


if __name__ == '__main__': main(*sys.argv[1:3])
