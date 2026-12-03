"""The plan of Carthage for the siege of 147 to 146 BCE: the local reconstructed sheet `carthage-146` (Session 14 of claude/punic-wars-prompt.md, 2 Dec 2026).

  python3 -I pipeline/recon/punic_ch3_carthage_2026_12_02.py            writes data/recon/carthage-146.geojson
  python3 -I pipeline/recon/punic_ch3_carthage_2026_12_02.py --preview  also a picture of it (outside the repo) to look at

What this is. A WarMapper sketch, not a period map and not a survey: no plan of Carthage in 146 BCE exists. It is drawn from what Appian says
(Libyca 95-96, 117-131, read in full in Horace White's translation, S203) and from the facts Session 13 took from the archaeology
(claude/punic-wars-session13-events.md, section 6: Hurst and Stager 1978, S230; Yorke and Little 1975, S231; Hurst 2010, S232), on today's ground
from the elevation tiles WarMapper already uses (S185). Morgan chose this on 2 Dec 2026 ("Sketch + Falbe + Harvard"). EVERY LINE IS RATED LOW.
Nothing is traced from a copyrighted plan: Lancel's, Hurst's, Rakob's, Goldsworthy's and the Barrington Atlas's reconstructions were not used
to draw anything. Falbe's plan of 1833 and the French army map of 1897 (both public domain) are not fitted here: that is a separate task.

  coast     today's coast from the tiles at tile zoom 13 (about 15 m a cell): the land is the ground above 0.6 m after smoothing. Two changes,
            each its own record: (1) along the harbour front the land is carried about 55 m further out (Yorke and Little p. 94; Hurst and
            Stager p. 335: a drowned strip averaging 60 m); (2) the sandbar between the lake and the sea (Appian's taenia) is narrowed to about
            half a stade, as Appian gives it (95), and drawn unbroken: today's wide bar at La Goulette and its ship canal are modern (Hurst and
            Stager p. 334).
  water     the Lake of Tunis and the Sebkha er-Riana as the tiles give them: the Sebkha's low ground reads as water joined to the sea by a
            gap about 2.7 km wide in the bar north-west of Gammarth. Whether it was open sea or a lagoon in 147 is not known (PWG-33).
  A wall is written as two-point pieces: the page tints the inside of any closed wall as a town, and the inside of this circuit is not known.
  harbours  the round harbour with its island and the rectangular harbour, on the two lagoons that are their remains, with the shapes the
            regional map already draws (med-ancient, MED-COR-CARTH-..., from Pleiades points and the sizes usually given); the entrance at the
            south on the Bay of Kram (Hurst and Stager p. 334).
  walls     the wall round the city, set back from the coast; the triple wall across the isthmus where the isthmus is about 25 stades wide; a
            ring round the hill-top of Byrsa; the wall round the round harbour. None of these lines is known on the ground (PWH-79).
  city      the three streets from the forum to Byrsa (Appian 128), the quay by the old harbour mouth (PWH-87, Morgan's decision of 2 Dec 2026 after the audit: Goldsworthy's reading).
  works     what was built during the siege, each with the phase it comes on in, so that the map follows the clock (SR-31 on a phase clock):
            Scipio's quadrangle of ditches across the isthmus with its wall and tower (119: phase 3), the mole in ten lengths (121: phases 4
            and 5), the Carthaginians' new channel (121: phase 5), the brick wall on the quay (125: phase 7).

A feature that carries `phase_from` (and `phase_to`, `phase_share`) is drawn from that phase of the playback on (the exporter turns the phase
into the playback's own clock). Its `from` and `to` are the record: the span the sources give, to the season.

Needs numpy, scipy, scikit-image, shapely, Pillow. Tiles are cached outside the repo (~/.cache/warmapper-tiles). Coordinates [lon, lat].
"""
import importlib, json, math, os, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
D = importlib.import_module('med_ancient_dem_2026_11_30')   # tile(), mosaic(), dp(): the same reading of the same tiles

RID, PRE = 'carthage-146', 'CAR'
TITLE = 'Carthage and its isthmus, 147 to 146 BCE: a WarMapper sketch, not a period map'
SHEET = [10.12, 36.57, 10.46, 36.96]
SPAN = ('-0146-01-01', '-0145-12-31')        # 147 to 146 BCE: what stood through the siege
REVIEW = 'Needs review'
S_DEM, S_APP, S_HS, S_YL, S_HURST, S_PLEI = 'S185', 'S203', 'S230', 'S231', 'S232', 'S186'
Z = 13
KX = 111.32 * math.cos(math.radians(36.85)); KY = 110.9
PH = 'PH-PW-CA%d'

# ---------------------------------------------------------------- the places everything is set from
BYRSA = (10.32352, 36.85261)                 # Pleiades 560130183 (the names index, PN-BYRSA)
COTHON = (10.324804, 36.84565)               # the round harbour: the centre the regional map uses (Pleiades 836358555)
COTHON_R, ISLAND_R = 162.0, 55.0
RECT = [(10.323456, 36.839884), (10.325082, 36.839534), (10.326244, 36.843018), (10.324618, 36.843368)]   # the rectangular harbour, as the regional map draws it (150 by 400 m)
WALL_LON = 10.2640                           # the triple wall across the isthmus: where today's isthmus is about 25 stades (4.4 to 4.6 km) wide
LINE_FRONT, LINE_REAR = 10.2618, 10.2578     # Scipio's two long ditches: one a stone's throw from the wall, one facing the mainland
# the taenia: the sandbar between the lake and the sea, from the corner of the city south-west (today Le Kram, La Goulette, toward Rades)
# its line is today's sea shore on the tiles, set 50 m back; inside the zone nothing else is land (today's wide bar at Le Kram and La Goulette, its port and its canal are later)
TAENIA = [(10.3236, 36.8376), (10.3223, 36.8340), (10.3203, 36.8320), (10.3196, 36.8300), (10.3185, 36.8280), (10.3168, 36.8260), (10.3160, 36.8240), (10.3130, 36.8220), (10.3108, 36.8200), (10.3083, 36.8180),
          (10.3066, 36.8160), (10.3052, 36.8140), (10.3035, 36.8110), (10.3000, 36.8070), (10.2950, 36.8035), (10.2915, 36.8005), (10.2880, 36.7975), (10.2850, 36.7940), (10.2815, 36.7905), (10.2795, 36.7865),
          (10.2790, 36.7820), (10.2795, 36.7770), (10.2805, 36.7720)]
TAENIA_ZONE = [(10.2980, 36.8412), (10.3270, 36.8361), (10.3320, 36.8340), (10.3220, 36.8150), (10.3020, 36.7950), (10.2920, 36.7800), (10.2900, 36.7745), (10.2700, 36.7745), (10.2550, 36.7800), (10.2550, 36.8120), (10.2850, 36.8405)]
SEBKHA_MOUTH = [(10.2530, 36.9400), (10.2245, 36.9550)]   # where the Sebkha's water is parted from the sea's on the map: across the gap in today's bar, tip to tip
FRONT_ZONE = [(10.3195, 36.8368), (10.3320, 36.8368), (10.3400, 36.8560), (10.3330, 36.8585), (10.3255, 36.8420)]   # the harbour front, Bay of Kram to the Antonine Baths
# 2 Dec 2026, P-2 (Morgan, D-23 on PWH-96): the forum moved next to the merchant (rectangular) harbour, as Goldsworthy (S199 p. 352) has it;
# the three streets now climb from there, west of the round harbour, to the foot of Byrsa
STREETS = [[(10.32000, 36.84320), (10.32100, 36.84695), (10.32200, 36.85070)],
           [(10.32080, 36.84330), (10.32190, 36.84695), (10.32300, 36.85060)],
           [(10.32160, 36.84320), (10.32280, 36.84695), (10.32400, 36.85070)]]
FORUM = (10.32150, 36.84250)
QUAY_LATS = (36.83680, 36.83750, 36.83820, 36.83890, 36.83960)   # the sea front beside the old harbour mouth, where the mole comes in (PWH-87 a): the quay is set on the drawn shore at these latitudes
MOLE_FROM, MOLE_TO = (10.32135, 36.83300), (10.32565, 36.83615)   # from the taenia to the harbour mouth

NOT_DRAWN = [
    ('Falbe\'s plan of 1833 and the French army map of 1897', 'Both are public domain and Morgan approved both (2 Dec 2026). Fitting a map to the ground is a task the project keeps for an Opus session; nothing is traced from either here.'),
    ('The gates, the towers and the three lines of the triple wall', 'Appian gives their size (95) and no place. The wall is one line.'),
    ('A wall between Megara and the inner city', 'Appian says Megara lay next to the city wall (117) and gives no line. Megara is a name on the map, not an outline.'),
    ('Falbe\'s quadrilateral', 'The platform off the Point of Salammbo (about 150 by 500 m: Yorke and Little p. 85). Hurst finds only its north mole possibly Punic (2010 pp. 62-63), and no open plan of it was to hand, so its outline is not drawn. The quay is drawn on the shore beside where it lies (PWH-87).'),
    ('Streets, houses, temples, cisterns and cemeteries', 'Only the three streets Appian names are drawn, as three lines up the slope; the excavated quarter on Byrsa\'s south slope was not traced.'),
    ('The Roman camps of 149 and the camp of Hasdrubal and Bithya outside the wall in 147', 'Appian gives distances and no places (97, 114). The camp of 147 is a body of troops in the playback, not a line on the map.'),
    ('Where the lake met the sea', 'Hurst (2010 pp. 52-53) thinks its natural opening lay some way from the city, perhaps toward Rades. The bar is drawn unbroken inside the sheet (PWG-34).'),
    ('The Oued Miliane and the other streams; the Sebkhet Sejoumi', 'Not followed on the elevation here; none is named in the sources of the siege.'),
    ('The coast north of the harbour front as it stood then', 'The 50 to 60 m of loss is measured on the harbour front only; the cliffs of Sidi Bou Said and the north shore are drawn as today (PWG-32).'),
    ('Nepheris: the town, Diogenes\'s camp and the river', 'The town is a name at the names index point (Henchir Bou Beker, probable, PWH-12). No plan of either is known.'),
]


def m2lon(m): return m / (KX * 1000.0)
def m2lat(m): return m / (KY * 1000.0)
def r6(c): return [[round(x, 6), round(y, 6)] for x, y in c]
def circle(c, r, n=48): return [(c[0] + m2lon(r) * math.cos(2 * math.pi * i / n), c[1] + m2lat(r) * math.sin(2 * math.pi * i / n)) for i in range(n)] + [(c[0] + m2lon(r), c[1])]


def feat(fid, layer, kind, name, geom, src, method, conf, prec, basis, span=SPAN, **kw):
    p = {'id': fid, 'layer': layer, 'kind': kind, 'name': name, 'desc': name, 'from': span[0], 'to': span[1], 'source_id': src, 'method': method,
         'confidence': conf, 'precision_m': prec, 'basis': basis, 'review': REVIEW}
    p.update({k: v for k, v in kw.items() if v is not None})
    return {'type': 'Feature', 'properties': p, 'geometry': geom}


def strip(line, half_m):
    """A band of ground along a line, half_m metres to each side (worked in metres, so it is as wide north-south as east-west)."""
    from shapely.geometry import LineString
    from shapely import affinity
    l = affinity.scale(LineString(line), xfact=KX / KY, yfact=1.0, origin=(0, 0))
    return affinity.scale(l.buffer(m2lat(half_m), cap_style=2), xfact=KY / KX, yfact=1.0, origin=(0, 0))


def grow(g, m):
    """Buffer a shape by m metres (negative shrinks)."""
    from shapely import affinity
    a = affinity.scale(g, xfact=KX / KY, yfact=1.0, origin=(0, 0)).buffer(m2lat(m), join_style=1)
    return affinity.scale(a, xfact=KY / KX, yfact=1.0, origin=(0, 0))


def todays_land(box):
    """Today's land in the box as a shapely geometry: the ground above 0.6 m on the tiles, smoothed over about 30 m, specks under about 4 hectares dropped."""
    from scipy import ndimage
    from skimage import measure
    from shapely.geometry import Polygon, box as sbox
    pad = 0.02; wide = [box[0] - pad, box[1] - pad, box[2] + pad, box[3] + pad]
    M, ox, oy = D.mosaic(wide, Z)
    S = ndimage.gaussian_filter(M, 2.0)
    water = S <= 0.6
    water = ndimage.binary_opening(water, iterations=3)             # pools and specks under about 90 m across go
    water = ndimage.binary_closing(water, iterations=2)
    lab, n = ndimage.label(water); size = ndimage.sum(water, lab, range(1, n + 1))
    water = np.isin(lab, [i + 1 for i in range(n) if size[i] >= 180])   # about 4 hectares and more
    land = ~water
    padded = np.pad(land, 1, constant_values=False); polys = []
    for c in measure.find_contours(padded.astype(float), 0.5):
        r = [[D.lon_of(b - 1 + ox + 0.5, Z), D.lat_of(a - 1 + oy + 0.5, Z)] for a, b in c]
        r = D.dp(r, 20)
        if len(r) >= 4:
            p = Polygon(r if r[0] == r[-1] else r + [r[0]]).buffer(0)
            if not p.is_empty: polys.append(p)
    polys.sort(key=lambda p: -p.area); L = None
    for p in polys: L = p if L is None else L.symmetric_difference(p)
    L = L.buffer(0).intersection(sbox(*box))
    from shapely.ops import unary_union
    return unary_union([p for p in (L.geoms if hasattr(L, 'geoms') else [L]) if p.geom_type == 'Polygon' and p.area * KX * KY >= 0.6])   # islets and banks under 60 hectares are dropped: on these flats they are mostly noise in the tiles


def polys_of(g, min_km2=0.0):
    out = [p for p in (g.geoms if hasattr(g, 'geoms') else [g]) if p.geom_type == 'Polygon' and p.area * KX * KY >= min_km2]
    return sorted(out, key=lambda p: -p.area)


def poly_geom(p): return {'type': 'Polygon', 'coordinates': [r6(p.exterior.coords)] + [r6(h.coords) for h in p.interiors]}
def lines_of(g): return [l for l in ([g] if g.geom_type == 'LineString' else list(getattr(g, 'geoms', []))) if l.geom_type == 'LineString' and len(l.coords) > 1]


def build(preview=False):
    from shapely.geometry import LineString, Point, Polygon, box as sbox
    from shapely.ops import unary_union
    W = sbox(*SHEET); FE = []
    land0 = todays_land(SHEET)
    # (2) the taenia: inside its zone only a band of about half a stade is land
    tz = Polygon(TAENIA_ZONE); bar = strip(TAENIA, 48).intersection(tz.buffer(0.002))
    land = land0.difference(tz).union(bar)
    # (1) the harbour front carried out about 55 m
    fz = Polygon(FRONT_ZONE)
    land = land.union(grow(land.intersection(fz), 55).intersection(grow(fz, 80)))
    land = land.buffer(0).intersection(W)
    # the harbours, cut out of the land
    cothon = Polygon(circle(COTHON, COTHON_R)); island = Polygon(circle(COTHON, ISLAND_R)); rect = Polygon(RECT)
    link = strip([(10.32455, 36.84290), (10.32468, 36.84425)], 14)              # the way between the two harbours (Appian 96: they communicated)
    mouth_line = [(10.32427, 36.83985), (10.32500, 36.83800), (10.32560, 36.83640), (10.32600, 36.83540)]
    mouth = strip(mouth_line, 14)                                               # the common entrance, 70 feet wide (Appian 96), drawn 28 m
    newcut = strip([(10.32640, 36.84570), (10.32800, 36.84545), (10.33050, 36.84505)], 15)   # the new channel of 147 (PWH-86)
    harbour = unary_union([cothon.difference(island), rect, link])
    land_siege = land.difference(harbour).difference(mouth)
    water = W.difference(land_siege).buffer(0)
    parts = polys_of(water, 0.02)
    from shapely.ops import split
    open_water = next(p for p in parts if p.contains(Point(10.42, 36.85)))
    lake = next(p for p in parts if p.contains(Point(10.25, 36.81)))
    assert open_water.contains(Point(10.24, 36.91)), 'the Sebkha is no longer joined to the sea on the tiles: draw it as its own piece'
    two = sorted([g for g in split(open_water, LineString(SEBKHA_MOUTH)).geoms if g.geom_type == 'Polygon'], key=lambda g: -g.area)
    sea = next(g for g in two if g.contains(Point(10.42, 36.85))); sebkha = next(g for g in two if g.contains(Point(10.24, 36.91)))
    parts = [sea, sebkha] + [p for p in parts if p is not open_water]
    hw = next(p for p in parts if p.contains(Point(10.3262, 36.84565)))        # the harbours: their own piece only if the mouth does not join them to the sea
    joined = hw.equals(sea)
    b_coast = ('Today\'s coast from the elevation tiles (Mapzen Terrain Tiles, S185) at tile zoom %d, about 15 m a cell: the land is the ground above 0.6 m after smoothing over about 30 m; pools under about 4 hectares are dropped. '
               'Not the coast of 146 BCE except where a record says what was changed: along the harbour front the land is carried about 55 m further out, because the ancient shore lay 50 to 60 m beyond today\'s there and the sea stood about a metre lower '
               '(Yorke and Little 1975, S231, p. 94; Hurst and Stager 1978, S230, pp. 334-335, as Session 13 read them); north of the Antonine Baths the coast is today\'s (PWG-32).' % Z)
    FE.append(feat('CAR-SEA', 'coast', 'sea', 'The sea (the Gulf of Tunis)', poly_geom(sea), S_DEM, 'interpolated', 'low', 200, 'The sheet less the land, the lake and the Sebkha. ' + b_coast))
    wet = [sea, sebkha]
    FE.append(feat('CAR-LAKE', 'coast', 'water', 'The lake (the Lake of Tunis)', poly_geom(lake), S_DEM, 'interpolated', 'low', 500,
                   'Appian\'s lake, between which and the sea the tongue of land ran (95, 121). Today\'s outline from the elevation tiles, with the modern ship canal and the harbour works at La Goulette left out (Hurst and Stager 1978, S230, p. 334: the canal is modern). '
                   'About 40 square km today; its shore of 147 BCE is not known, and where it met the sea is not known (Hurst 2010, S232, pp. 52-53; PWG-34).'))
    FE.append(feat('CAR-SEBKHA', 'coast', 'water', 'The Sebkha er-Riana (open sea or lagoon in 147 BCE: not known)', poly_geom(sebkha), S_DEM, 'interpolated', 'low', 1000,
                   'The low ground north of the isthmus, as the elevation tiles give it: ground at or below 0.6 m, which the tiles join to the sea through a gap about 2.7 km wide in today\'s bar north-west of Gammarth. '
                   'It bounds the isthmus on the north: Appian has Scipio dig "from sea to sea" (119). Whether it was open sea or a lagoon behind a bar in 147 BCE is not known; no study with a dated line was found (PWG-33). '
                   'It is parted from the sea on the map by a straight line across that gap, only so that it has a record of its own.'))
    shore = land_siege.boundary.difference(W.exterior.buffer(1e-6))
    tzb = tz.buffer(0.0015); cut = grow(unary_union([cothon, rect, link, mouth]), 25)
    plain = [l for l in lines_of(shore.difference(tzb).difference(cut)) if l.length * 100 > 0.08]
    FE.append(feat('CAR-COAST', 'coast', 'shore', 'The coast and the shores of the lake and the Sebkha (today\'s, with the harbour front carried out)', {'type': 'MultiLineString', 'coordinates': [r6(l.coords) for l in plain]},
                   S_DEM, 'interpolated', 'low', 200, b_coast))
    FE.append(feat('CAR-TAENIA', 'coast', 'shore', 'The taenia: the tongue of land between the lake and the sea', {'type': 'MultiLineString', 'coordinates': [r6(l.coords) for l in lines_of(shore.intersection(tzb)) if l.length * 100 > 0.05]},
                   S_APP, 'interpolated', 'low', 500,
                   'Appian 95: from the isthmus a narrow, longish tongue of land about half a stade wide (White: "about 300 feet") ran west between a lake and the sea; 121: the mole began on it. It is the sandbar of Le Kram and La Goulette '
                   '(Hurst 2010, S232, p. 53, as Session 13 read him). Drawn along today\'s bar on the tiles, narrowed to about 95 m, and unbroken: today\'s bar is far wider at La Goulette and is cut by a modern canal. Its line then is not known.'))
    # ---- the harbours
    b_h = ('The two lagoons at Salammbo are the remains of the harbours: together about 1 km north to south and 300 m east to west (Hurst and Stager 1978, S230, p. 334). Appian 96: two harbours joined, one entrance 70 feet wide closed by chains; '
           'the first for merchant ships, the second round, with an island, the admiral\'s house on it, and sheds for 220 ships. 127: one part of the Cothon was a quadrangle and the other a circle. '
           'Drawn on the Pleiades points (S186) to the sizes usually given, about 325 m across and about 150 by 400 m: the shapes the regional map uses, not traced from any plan.')
    FE.append(feat('CAR-HARB-ROUND', 'harbours', 'water', 'The round harbour (the naval harbour), with its island', {'type': 'Polygon', 'coordinates': [r6(circle(COTHON, COTHON_R)), r6(circle(COTHON, ISLAND_R))]}, S_HS, 'interpolated', 'low', 150, b_h))
    FE.append(feat('CAR-HARB-RECT', 'harbours', 'water', 'The rectangular harbour (the merchant harbour)', {'type': 'Polygon', 'coordinates': [r6(RECT + [RECT[0]])]}, S_HS, 'interpolated', 'low', 200, b_h))
    FE.append(feat('CAR-HARB-LINK', 'harbours', 'water', 'The way between the two harbours', poly_geom(link), S_APP, 'interpolated', 'low', 200, 'Appian 96: the harbours communicated with each other. Where and how is drawn, not read.'))
    FE.append(feat('CAR-HARB-MOUTH', 'harbours', 'water', 'The harbour mouth, on the Bay of Kram', poly_geom(mouth.intersection(land.buffer(0.0003))), S_HS, 'interpolated', 'low', 300,
                   'Appian 96: one entrance from the sea, 70 feet wide; 121: on the west side, not far from the shore. The archaeology puts the entrance at the south, opening on the sheltered Bay of Kram (Hurst and Stager 1978, S230, p. 334; '
                   'Yorke and Little 1975, S231, p. 94), and Hurst counts Appian\'s "west" among his simplifications (2010, S232, p. 64 n. 38): all as Session 13 read them. Drawn 28 m wide so it can be seen; its line is not known.'))
    # ---- the walls
    b_w = 'Appian 95: a single wall on the sea side; toward the south and the mainland, where Byrsa stood on the isthmus, a triple wall, each 45 feet high, with towers every 200 feet. '
    city = land.intersection(sbox(WALL_LON, 36.80, SHEET[2], SHEET[3])).difference(tz.buffer(0.0002)).difference(sbox(10.20, 36.905, 10.2885, 37.0))   # not the taenia, and not the bar north of the Sebkha
    city = max(polys_of(city), key=lambda p: p.area)
    inner = grow(city, -110); inner = max(polys_of(inner), key=lambda p: p.area)
    ringl = LineString(D.dp([list(q) for q in inner.exterior.coords], 60))
    west = sbox(WALL_LON - 0.001, 36.80, WALL_LON + m2lon(150), 36.95)
    seawall = lines_of(ringl.difference(west))
    def pieces(ls): return [r6([a, b]) for l in ls for a, b in zip(list(l.coords), list(l.coords)[1:])]   # two-point pieces: a closed wall would be tinted inside as a town
    FE.append(feat('CAR-WALL-SEA', 'walls', 'wall', 'The city wall along the sea, the lake and the Sebkha (line not known)', {'type': 'MultiLineString', 'coordinates': pieces(seawall)}, S_APP, 'interpolated', 'low', 600,
                   b_w + '120: the sea broke on the rocks under the walls. 113: one stretch stood above continuous cliffs. The line is not known: it is drawn about 110 m inside today\'s shore all the way round, which is a drawing, not a finding. '
                   'A circuit of about 34 km is given by Livy\'s Periochae 51 as Session 13 read it; this line is about %d km round.' % round(ringl.length * 100)))
    lw = lines_of(LineString([(WALL_LON, 36.80), (WALL_LON, 36.95)]).intersection(city))
    lw = max(lw, key=lambda l: l.length); km = lw.length * KY
    FE.append(feat('CAR-WALL-LAND', 'walls', 'wall', 'The triple wall across the isthmus (line not known)', {'type': 'LineString', 'coordinates': r6(lw.coords)}, S_APP, 'interpolated', 'low', 1500,
                   b_w + 'The isthmus was 25 stades wide (95, 119: about 4.4 to 4.6 km). The line of the wall is not known (PWH-79; Lancel\'s studies of it were not read, PWG-31). It is drawn as one straight line where today\'s isthmus, '
                   'between the lake and the Sebkha, is about that wide: %.1f km on this drawing. The three lines of the wall are not drawn apart.' % km, **{'class': 'main'}))
    FE.append(feat('CAR-WALL-BYRSA', 'walls', 'wall', 'The wall of Byrsa, the citadel (line not known)', {'type': 'MultiLineString', 'coordinates': pieces([LineString(circle(BYRSA, 230, 36))])}, S_APP, 'interpolated', 'low', 300,
                   'Appian 128: Byrsa was the strongest part of the city; 130: a narrow gate in its wall was opened for those who came out. The hill is Pleiades\'s Byrsa (S186), the hill-top of Saint-Louis on today\'s elevation. '
                   'The line of its wall is not known: a ring 230 m from the summit point.'))
    FE.append(feat('CAR-WALL-COTHON', 'walls', 'wall', 'The wall round the round harbour (line not known)', {'type': 'MultiLineString', 'coordinates': pieces([LineString(circle(COTHON, COTHON_R + 38, 40))])}, S_APP, 'interpolated', 'low', 200,
                   'Appian 96: a double wall hid the naval docks; 127: "the wall around Cothon being taken". Drawn as one ring 38 m outside the water.'))
    # ---- the city
    b_s = ('Appian 128: three streets climbed from the forum to Byrsa between houses six storeys high. 127: the forum lay next to the Cothon. Streets about 7 m wide at a slope of about 1 in 7 have been dug on Byrsa\'s slope '
           '(Goldsworthy, S199, p. 352, after Lancel, as Session 13 read him). Which streets Appian means is not known. Goldsworthy (S199 p. 352) puts the forum next to the merchant (rectangular) harbour (Morgan, D-23, 2 Dec 2026): three lines are drawn from just west of it, past the round harbour, up to the wall of Byrsa.')
    FE.append(feat('CAR-STREETS', 'city', 'road', 'The three streets from the forum up to Byrsa (illustrative)', {'type': 'MultiLineString', 'coordinates': [r6(s) for s in STREETS]}, S_APP, 'interpolated', 'low', 400, b_s, **{'class': 'minor'}))
    QUAY = []
    for la in QUAY_LATS:
        g = LineString([(10.30, la), (10.36, la)]).intersection(land); QUAY.append((max(l.bounds[2] for l in lines_of(g)) - m2lon(14), la))
    FE.append(feat('CAR-QUAY', 'city', 'breakwater', 'The quay (choma) against the city wall, by the old harbour mouth', {'type': 'LineString', 'coordinates': r6(QUAY)}, 'S199', 'interpolated', 'low', 500,
                   'Appian 123: a wide quay built against the city wall for unloading merchant ships, with a small parapet added in this war. Where it was is argued (PWH-87). Goldsworthy (S199, p. 351) has the Romans attack it from the new mole, and Le Bohec (S201, p. 441) puts the Roman foothold on Falbe\'s quadrilateral at the entry to the ports: '
                   'Morgan chose this reading on 2 Dec 2026, after the audit. The seafront further north (Hurst 2010, S232, pp. 62-63, as Session 13 read him), his first choice, is the dagger. '
                   'Drawn as the stretch of the drawn sea front east of the old harbour mouth, about 160 m from the end of the drawn mole; its length and exact place are not known.'))
    # ---- the works of the siege: each comes on in its phase
    works = []
    def clipped(lon):
        g = LineString([(lon, 36.80), (lon, 36.95)]).intersection(land)
        return max(lines_of(g), key=lambda l: l.length)
    front, rear = clipped(LINE_FRONT), clipped(LINE_REAR)
    fa, fb = list(front.coords)[0], list(front.coords)[-1]; ra, rb = list(rear.coords)[0], list(rear.coords)[-1]
    b_l = ('Appian 119: master of the whole isthmus, Scipio dug a ditch across it from sea to sea, not more than a stone\'s throw from the enemy, 25 stades long; then another of the same length facing the mainland; then two across, '
           'making a quadrangle, with a palisade round the whole; along the ditch facing Carthage a wall 12 feet high with towers, the tallest in the middle with a wooden tower of four storeys on it; done in twenty days and nights, and the whole army '
           'brought inside. Zonaras has only a palisade and walls (Session 13). Where on the isthmus is not known: drawn about 190 m outside the drawn line of the wall, the two long ditches about 350 m apart. ')
    span2 = ('-0146-03-01', '-0145-12-31')
    for fid, name, coords, share in (('CAR-LINE-FRONT', 'Scipio\'s lines: the ditch facing Carthage', list(front.coords), 0.15),
                                     ('CAR-LINE-REAR', 'Scipio\'s lines: the ditch facing the mainland', list(rear.coords), 0.45),
                                     ('CAR-LINE-SOUTH', 'Scipio\'s lines: the cross ditch by the lake', [min(fa, fb, key=lambda q: q[1]), min(ra, rb, key=lambda q: q[1])], 0.62),
                                     ('CAR-LINE-NORTH', 'Scipio\'s lines: the cross ditch by the Sebkha', [max(fa, fb, key=lambda q: q[1]), max(ra, rb, key=lambda q: q[1])], 0.62)):
        works.append(feat(fid, 'works', 'entrenchment', name, {'type': 'LineString', 'coordinates': r6(coords)}, S_APP, 'interpolated', 'low', 1500, b_l + 'It comes on during phase 3.', span2,
                          side='ROM', phase_from=PH % 3, phase_share=share))
    mid = front.interpolate(0.5, normalized=True)
    works.append(feat('CAR-LINE-TOWER', 'works', 'blockhouse', 'The tall tower in the middle of Scipio\'s wall', {'type': 'Point', 'coordinates': [round(mid.x + m2lon(25), 6), round(mid.y, 6)]}, S_APP, 'interpolated', 'low', 1500,
                      b_l + 'The tower is at the middle of the drawn line. It comes on at the end of phase 3.', span2, side='ROM', phase_from=PH % 3, phase_share=0.85))
    b_m = ('Appian 121: to close the harbour mouth Scipio carried a mole into the sea from the tongue of land between the lake and the sea, straight for the mouth: 24 feet wide at the top and four times that at the base, of heavy stones, '
           'the whole army working day and night. Where it ran is not known (Yorke and Little 1975, S231, p. 86, as Session 13 read them; PWH-85). Drawn from the drawn taenia to the drawn harbour mouth, about %d m, in ten lengths that come on '
           'one after another through phases 4 and 5. The rate of the work is not in any source.')
    mole = LineString([MOLE_FROM, MOLE_TO]); n = 10; b_m = b_m % round(math.hypot((MOLE_TO[0] - MOLE_FROM[0]) * KX, (MOLE_TO[1] - MOLE_FROM[1]) * KY) * 1000)
    for i in range(n):
        a = mole.interpolate(i / n, normalized=True); b = mole.interpolate((i + 1) / n, normalized=True)
        k = i / (n - 1) * 1.25 + 0.1                      # from early in phase 4 to a third of the way through phase 5
        works.append(feat('CAR-MOLE-%02d' % (i + 1), 'works', 'breakwater', 'Scipio\'s mole, length %d of %d' % (i + 1, n), {'type': 'LineString', 'coordinates': r6([(a.x, a.y), (b.x, b.y)])}, S_APP, 'interpolated', 'low', 500, b_m,
                          ('-0146-06-01', '-0145-12-31'), side='ROM', phase_from=PH % (4 + int(k)), phase_share=round(k - int(k), 2)))
    works.append(feat('CAR-NEWCUT', 'works', 'water', 'The new channel the Carthaginians cut to the open sea', poly_geom(newcut.intersection(land.buffer(0.0002))), S_APP, 'interpolated', 'low', 500,
                      'Appian 121: as the mole advanced the Carthaginians dug another entrance from inside, at another part of the harbour, toward the open sea where no mole could be carried for the depth and the wind, women and children helping, '
                      'and opened it at dawn. 123: its mouth was narrow enough for the small boats to jam it. Le Bohec (S201, p. 440, as Session 13 read him) has it due east. Its place is not known (PWH-86): drawn as a cut from the round harbour east to the sea. '
                      'It comes on when it is opened, part of the way through phase 5.', ('-0146-06-01', '-0145-12-31'), phase_from=PH % 5, phase_share=0.4))
    works.append(feat('CAR-BRICKWALL', 'works', 'entrenchment', 'The brick wall Scipio built on the quay', {'type': 'LineString', 'coordinates': r6([(x - m2lon(20), y) for x, y in QUAY])}, S_APP, 'interpolated', 'low', 500,
                      'Appian 125: master of the whole quay, Scipio fortified it and built a brick wall as high as the wall of Carthage and at no great distance from it, and put 4,000 men on it; then the summer ended. Drawn along the drawn quay (PWH-87). '
                      'It comes on at the end of phase 7.', ('-0146-08-01', '-0145-12-31'), side='ROM', phase_from=PH % 7, phase_share=0.8))
    FE += works
    G = {'type': 'FeatureCollection', 'name': RID, 'title': TITLE, 'note': 'A WarMapper sketch, not a period map: every line is rated low. See pipeline/recon/punic_ch3_carthage_2026_12_02.py. [longitude, latitude].',
         'sheet': SHEET, 'features': FE}
    out = os.path.join(ROOT, 'data', 'recon', RID + '.geojson'); json.dump(G, open(out, 'w'), separators=(',', ':'))
    print('%s: %d KB, %d features; land wall %.2f km; sea wall %.1f km; front ditch %.2f km; harbours %s the sea piece' % (
        RID, os.path.getsize(out) // 1024, len(FE), km, sum(l.length for l in seawall) * 100, front.length * KY, 'joined to' if joined else 'apart from'))
    if preview: picture(G, land_siege)
    return G, land_siege


def picture(G, land):
    """A picture of the sheet to look at (written outside the repo)."""
    from PIL import Image, ImageDraw
    views = {'whole': (SHEET, 2600), 'peninsula': ([10.235, 36.80, 10.365, 36.935], 13500), 'city': ([10.306, 36.829, 10.342, 36.858], 62000)}
    col = {'sea': (150, 185, 225), 'water': (150, 185, 225)}
    for name, (b, s) in views.items():
        Wd, Ht = int((b[2] - b[0]) * s), int((b[3] - b[1]) * s * KY / KX)
        X = lambda lon: (lon - b[0]) * s; Y = lambda lat: (b[3] - lat) * s * KY / KX
        im = Image.new('RGB', (Wd, Ht), (240, 232, 205)); d = ImageDraw.Draw(im)
        for f in G['features']:
            p = f['properties']; g = f['geometry']; k = p['kind']
            if g['type'] == 'Polygon' and k in ('sea', 'water'):
                d.polygon([(X(x), Y(y)) for x, y in g['coordinates'][0]], fill=col[k])
                for h in g['coordinates'][1:]: d.polygon([(X(x), Y(y)) for x, y in h], fill=(240, 232, 205))
        for f in G['features']:
            p = f['properties']; g = f['geometry']; k = p['kind']
            ls = [g['coordinates']] if g['type'] == 'LineString' else g['coordinates'] if g['type'] == 'MultiLineString' else []
            c, w = {'shore': ((60, 60, 60), 1), 'wall': ((120, 40, 30), 3), 'entrenchment': ((200, 30, 30), 2), 'breakwater': ((0, 0, 0), 3), 'road': ((120, 90, 40), 2)}.get(k, ((0, 0, 0), 1))
            for l in ls: d.line([(X(x), Y(y)) for x, y in l], fill=c, width=w)
            if g['type'] == 'Point': x, y = g['coordinates']; d.rectangle([X(x) - 4, Y(y) - 4, X(x) + 4, Y(y) + 4], outline=(200, 30, 30), width=2)
        step = 0.05 if name == 'whole' else 0.02 if name == 'peninsula' else 0.005
        v = math.ceil(b[0] / step) * step
        while v < b[2]: d.line([(X(v), 0), (X(v), Ht)], fill=(170, 170, 170)); d.text((X(v) + 2, 2), '%.3f' % v, fill=(0, 0, 0)); v += step
        v = math.ceil(b[1] / step) * step
        while v < b[3]: d.line([(0, Y(v)), (Wd, Y(v))], fill=(170, 170, 170)); d.text((2, Y(v) + 2), '%.3f' % v, fill=(0, 0, 0)); v += step
        out = os.path.join(os.environ.get('WM_PREVIEW') or __import__('tempfile').gettempdir(), 'carthage_%s.png' % name); im.save(out); print('  picture', out, im.size)


# the Recon layers rows (the loader pipeline/punic_ch3_siege_2026_12_02.py puts them in the workbook)
def layers():
    TT = ('https://registry.opendata.aws/terrain-tiles/', 'Terrain Tiles on AWS')
    AP = ('https://www.livius.org/sources/content/appian/appian-the-punic-wars/', 'Appian, The Punic Wars (White\'s translation, on Livius.org)')
    return [
        ('coast', 1, 'The coast, the lake, the Sebkha and the taenia: today\'s ground, changed in two places', 'shore', S_DEM, TT[0], TT[1], 'interpolated', 'low',
         'The ground above 0.6 m on the Mapzen Terrain Tiles at tile zoom 13 (about 15 m a cell), smoothed. Changed from today in two places, each on its own record: the harbour front carried about 55 m out; '
         'the sandbar between lake and sea narrowed to about half a stade and drawn unbroken. Everything else is today\'s coast, and the Sebkha is the low ground the tiles give.'),
        ('harbours', 2, 'The two harbours and their mouth', 'water', S_HS, None, None, 'interpolated', 'low',
         'On the two lagoons that are their remains, at the Pleiades points, to the sizes usually given; the mouth at the south on the Bay of Kram. The shapes the regional map uses. Not traced from any plan.'),
        ('walls', 3, 'The walls of the city, of Byrsa and of the round harbour (lines not known)', 'wall', S_APP, AP[0], AP[1], 'interpolated', 'low',
         'From Appian\'s description (95, 96, 113, 120, 127, 130): what walls there were. No line is known on the ground: the sea wall is drawn about 110 m inside today\'s shore, the triple wall as one straight line where the isthmus is about 25 stades wide, '
         'the others as rings.'),
        ('city', 4, 'The three streets and the quay (illustrative)', 'road', S_APP, AP[0], AP[1], 'interpolated', 'low',
         'Appian 123, 127 and 128. Three lines from just north of the round harbour to the wall of Byrsa; the quay on the sea front beside the old harbour mouth (PWH-87, Morgan\'s choice of 2 Dec 2026).'),
        ('works', 5, 'The works of the siege: Scipio\'s lines, the mole, the new channel, the brick wall', 'entrenchment', S_APP, AP[0], AP[1], 'interpolated', 'low',
         'Appian 119, 121 and 125. Each comes on in the phase of the playback in which Appian has it made, the mole in ten lengths. What was built is Appian\'s; where it ran is drawn.'),
    ]


if __name__ == '__main__':
    build(preview='--preview' in sys.argv)
