"""The three sea battles of the First Punic War: the local reconstructed sheets (Session 6 of claude/punic-wars-prompt.md, 30 Nov 2026).

  python3 -I pipeline/recon/punic_ch1_seas_2026_11_30.py     writes data/recon/mylae-260.geojson, ecnomus-256.geojson, aegates-241.geojson

What these are. WarMapper reconstructions, not period maps: no chart of these waters in the third century BCE exists. Each sheet lies over the
Mediterranean base (med-ancient, Session 2) and adds what a battle at sea needs close in:

  coast   today's coast, finer than the regional map's (Natural Earth, about 300 m): the land is the ground above half a metre on the elevation
          tiles WarMapper already uses (Mapzen Terrain Tiles, S185) at tile zoom 12, about 30 m a cell. Strips narrower than about 120 m are
          taken off, which removes modern harbour moles and breakwaters; modern reclaimed ground stays (it cannot be told from old ground).
          The method Morgan approved for Carthage on 30 Nov 2026 ("finer elevation-derived coasts": Session 2, answer 7).
  depth   the 100 m and 200 m depth lines, from the same tiles at tile zoom 9, where the sea floor is NOAA's ETOPO1 grid (one minute of arc,
          about 1.8 km). Coarse: a line may lie 2 to 3 km from where a chart puts it. No finer open bathymetry could be reached from the
          workspace (EMODnet and GEBCO are blocked), so no 50 m line and no shoals are drawn: see NOT_DRAWN.
  finds   the Aegates only: the ground where the rams, helmets and amphoras of the battle were found on the sea floor (S204, S222, S223).

Nothing here is traced from a map, and nothing has been checked by a historian. Sea level in these years stood a little below today's
(decimetres: Delile, S187); on these rocky coasts that is below the sheet's scale.

Needs numpy, scipy, scikit-image, shapely, Pillow. Tiles are cached outside the repo (~/.cache/warmapper-tiles). Coordinates [lon, lat].

P-3, 2 Dec 2026: the sheet ecnomus-256 is now the sea off Ecnomus (modern Licata), not the sea off Heraclea Minoa (PWH-13 a, Morgan, 1 Dec
2026: align with Goldsworthy and Lazenby). Only its box, its title and the notes that name Heraclea changed; the other two sheets come out
byte for byte as before. The workbook rows that go with it are changed by pipeline/punic_p3_ch1_realignment_2026_12_02.py.
"""
import importlib, json, math, os, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
D = importlib.import_module('med_ancient_dem_2026_11_30')   # tile(), mosaic(), open_sea(), dp(): the same reading of the same tiles

REVIEW = 'Needs review'
S_DEM, S_TUSA, S_CAMPBELL, S_GRAVINA = 'S185', 'S204', 'S222', 'S223'
COAST_Z, DEPTH_Z = 12, 9
DEPTHS = (100, 200)

# id, sheet [w, s, e, n], the dates its lines are drawn for (the battle's own year or day), title
SEAS = [
    ('mylae-260', [14.90, 38.08, 15.72, 38.56], ('-0259-01-01', '-0259-12-31'), 'MYL',
     'The sea off Mylae, 260 BCE: a WarMapper reconstruction'),
    ('ecnomus-256', [13.50, 36.86, 14.20, 37.34], ('-0255-06-01', '-0255-08-31'), 'ECN',     # until P-3: [13.02, 37.08, 13.72, 37.56], off Heraclea Minoa
     'The sea off Ecnomus (Licata), summer 256 BCE: a WarMapper reconstruction'),
    ('aegates-241', [11.93, 37.74, 12.72, 38.22], ('-0240-03-09', '-0240-03-10'), 'AEG',
     'The Aegates Islands, 10 March 241 BCE: a WarMapper reconstruction'),
]
# The Aegates find ground. "About 7 km north-west of the island of Levanzo", between 75 and 95 m (Gravina and others 2021, S223, after Tusa
# 2020); "the main concentration of the battle spread over 4 km2 at a depth of 70-90 m" in a survey of 270 km2 (Tusa, Campbell and others
# 2021, S222). No coordinates are published in what was read. The point is 7 km from Levanzo's north-west shore on a bearing of 315 degrees;
# the circle has the published area (4 km2). The names index (PN-B-AEGATES, Session 3) has the same point to within 600 m.
FINDS = {'centre': [12.270, 38.055], 'area_km2': 4.0, 'precision_m': 3000}
NOT_DRAWN = [
    ('Shoals and the 10, 20 and 50 m depth lines', 'The only sea floor that could be reached is ETOPO1 through the elevation tiles: one value every 1.8 km. At the Aegates find ground it reads about '
     '45 m where the survey measured 70 to 95 m, so lines shallower than 100 m would mislead. EMODnet (about 115 m cells, CC BY) and the nautical charts could not be reached from the workspace.'),
    ('The Salso (Himera) at Licata, and the streams of the Milazzo plain', 'Not on the regional map; not followed on the elevation here. The hill of Ecnomus stands on the right bank of the Himera, by its mouth.'),
    ('The coast as it stood then where it has changed', 'Milazzo: only uplift studies were found (Session 2). Licata: the quays and the ground built up behind the modern harbour stay on the sheet as land (only its narrow moles are taken off); '
     'no study of the shore under Ecnomus with a dated line was read. Trapani and Marsala: the salt pans and the Stagnone are drawn as the tiles give them (ground below half a metre joined to the sea).'),
    ('Harbours, moles and beaches of the time', 'No plan of Mylae\'s or Drepana\'s harbour, or of the roadstead of Phintias under Ecnomus (Polybius 1.53.10), in these years was read.'),
]

KX = lambda lat: 111.32 * math.cos(math.radians(lat))


def feat(fid, layer, kind, name, geom, src, method, conf, prec, basis, span, **kw):
    p = {'id': fid, 'layer': layer, 'kind': kind, 'name': name, 'desc': name, 'from': span[0], 'to': span[1], 'source_id': src, 'method': method,
         'confidence': conf, 'precision_m': prec, 'basis': basis, 'review': REVIEW}
    p.update({k: v for k, v in kw.items() if v is not None})
    return {'type': 'Feature', 'properties': p, 'geometry': geom}


def coast(box):
    """(land as a shapely geometry, clipped to the box). Read a little wider than the box so the opening does not eat the land at its edge."""
    from scipy import ndimage
    from skimage import measure
    from shapely.geometry import Polygon, box as sbox
    from shapely.ops import unary_union
    z = COAST_Z; pad = 0.03; wide = [box[0] - pad, box[1] - pad, box[2] + pad, box[3] + pad]
    M, ox, oy = D.mosaic(wide, z)
    sea = D.open_sea(M)
    land = ndimage.binary_opening(~sea, iterations=2)          # strips under about 120 m go: moles and breakwaters
    land = ndimage.binary_closing(land, iterations=1) | land    # and pin-holes
    padded = np.pad(land, 1, constant_values=False); polys = []
    for c in measure.find_contours(padded.astype(float), 0.5):
        r = [[D.lon_of(b - 1 + ox + 0.5, z), D.lat_of(a - 1 + oy + 0.5, z)] for a, b in c]
        r = D.dp(r, 35)
        if len(r) >= 4:
            p = Polygon(r if r[0] == r[-1] else r + [r[0]]).buffer(0)
            if not p.is_empty: polys.append(p)
    # find_contours gives outer rings and holes alike: build the land by even-odd from the largest down
    polys.sort(key=lambda p: -p.area); L = None
    for p in polys: L = p if L is None else L.symmetric_difference(p)
    L = L.buffer(0).intersection(sbox(*box))
    parts = [p for p in (L.geoms if hasattr(L, 'geoms') else [L]) if p.geom_type == 'Polygon' and p.area * KX(p.centroid.y) * 110.9 >= 0.05]   # islets of 5 hectares and more
    return unary_union(parts)


def depth_lines(box, land):
    """{metres: [lines]} the depth lines inside the box, from the tiles at zoom 9 (ETOPO1 under the sea), smoothed over about 1.5 km, kept
    clear of the land (the grid's own coast is a kilometre or two out)."""
    from scipy import ndimage
    from skimage import measure
    from shapely.geometry import LineString, box as sbox
    z = DEPTH_Z; pad = 0.15; wide = [box[0] - pad, box[1] - pad, box[2] + pad, box[3] + pad]
    M, ox, oy = D.mosaic(wide, z)
    k = 4; U = ndimage.zoom(M, k, order=1)                      # finer cells, so the lines are smooth curves
    U = ndimage.gaussian_filter(U, 6)
    out = {}; B = sbox(*box); off = land.buffer(0.012)          # 1 km and more off the fine coast
    for d in DEPTHS:
        lines = []
        for c in measure.find_contours(U, -float(d)):
            pts = [[D.lon_of((b + 0.5) / k + ox, z), D.lat_of((a + 0.5) / k + oy, z)] for a, b in c]
            pts = D.dp(pts, 120)
            if len(pts) < 2: continue
            g = LineString(pts).intersection(B).difference(off)
            for l in ([g] if g.geom_type == 'LineString' else [x for x in getattr(g, 'geoms', []) if x.geom_type == 'LineString']):
                if l.length * 100 > 4: lines.append([[round(x, 5), round(y, 5)] for x, y in l.coords])
        out[d] = lines
    return out


def ring(c): return [[round(x, 6), round(y, 6)] for x, y in c]
def poly_geom(p): return {'type': 'Polygon', 'coordinates': [ring(p.exterior.coords)] + [ring(h.coords) for h in p.interiors]}


def build(rid, box, span, pre, title):
    from shapely.geometry import box as sbox, Point
    land = coast(box); W = sbox(*box); FE = []
    sea = W.difference(land).buffer(0)
    seas = sorted([p for p in (sea.geoms if hasattr(sea, 'geoms') else [sea]) if p.geom_type == 'Polygon' and p.area * 111 * 88 > 0.3], key=lambda p: -p.area)
    basis_c = ('Today\'s coast from the elevation tiles (Mapzen Terrain Tiles, S185) at tile zoom %d, about 30 m a cell: the land is the ground above half a metre, the sea the rest where it joins '
               'the edge of the sheet. Strips narrower than about 120 m (modern moles and breakwaters) are taken off. Not a coast of the third century BCE: on these rocky shores the two agree at '
               'this scale, but modern reclaimed ground and cut-back cliffs are not corrected.' % COAST_Z)
    for i, p in enumerate(seas):
        FE.append(feat('%s-SEA-%d' % (pre, i + 1), 'coast', 'sea', 'The sea', poly_geom(p), S_DEM, 'interpolated', 'medium', 150, 'The sheet less the land. ' + basis_c, span))
    shore = land.boundary.difference(W.exterior.buffer(1e-6))
    lines = [l for l in ([shore] if shore.geom_type == 'LineString' else list(getattr(shore, 'geoms', []))) if l.geom_type == 'LineString' and len(l.coords) > 1]
    FE.append(feat('%s-COAST' % pre, 'coast', 'shore', 'Today\'s coast', {'type': 'MultiLineString', 'coordinates': [ring(l.coords) for l in lines]}, S_DEM, 'interpolated', 'medium', 150, basis_c, span))
    basis_d = ('The %%d m depth line from the elevation tiles at tile zoom %d, where the sea floor is NOAA\'s ETOPO1 grid (S185): one value about every 1.8 km, smoothed. Today\'s sea floor, coarse: the '
               'line may lie 2 to 3 km from where a chart draws it. Drawn to show where the shelf ends, not to sound the ground.' % DEPTH_Z)
    for d, ls in depth_lines(box, land).items():
        if ls: FE.append(feat('%s-DEPTH-%d' % (pre, d), 'depth', 'depth', '%d m depth line' % d, {'type': 'MultiLineString', 'coordinates': ls}, S_DEM, 'interpolated', 'low', 2500, basis_d % d, span, number=d))
    if rid == 'aegates-241':
        c = FINDS['centre']; r = math.sqrt(FINDS['area_km2'] / math.pi)
        circ = [[round(c[0] + r / KX(c[1]) * math.cos(2 * math.pi * i / 40), 6), round(c[1] + r / 110.9 * math.sin(2 * math.pi * i / 40), 6)] for i in range(40)]
        FE.append(feat('AEG-FINDS', 'finds', 'region', 'Where the rams were found on the sea floor', {'type': 'Polygon', 'coordinates': [circ + [circ[0]]]}, S_CAMPBELL, 'interpolated', 'low', FINDS['precision_m'],
                       'The sea floor where bronze rams, helmets and amphoras of the battle have been found since 2005 by the Soprintendenza del Mare of Sicily and the RPM Nautical Foundation: the main '
                       'concentration spreads over 4 km2 at 70 to 90 m in a survey of 270 km2 between Marettimo and Levanzo (Tusa, Campbell and others 2021, S222); ram 13 was raised from 75 to 95 m about 7 km '
                       'north-west of Levanzo (Gravina and others 2021, S223). No coordinates are published in what was read: the circle has the published area and is set 7 km north-west of Levanzo\'s shore, '
                       'good to about 3 km. Tusa and Royal 2012 (S204), which has the site plan, was not read (gap PWG-11).', span, approximate=True))
        # the same circle as a dash-dot line, so the ground can be seen on a close view (the region's soft fill is made for whole territories)
        FE.append(feat('AEG-FINDS-EDGE', 'finds', 'boundary', 'The edge of the ground where the rams were found (approximate)', {'type': 'LineString', 'coordinates': circ + [circ[0]]}, S_CAMPBELL, 'interpolated', 'low', FINDS['precision_m'],
                       'The edge of the circle AEG-FINDS: the published area (4 km2), set from the published distance and bearing. Not a surveyed limit.', span, approximate=True))
        d = Point(c).distance(land) * 100
        print('  finds: centre %s, %.1f km from the nearest land' % (c, d))
    G = {'type': 'FeatureCollection', 'name': rid, 'title': title, 'note': 'A WarMapper reconstruction, not a period map. See pipeline/recon/punic_ch1_seas_2026_11_30.py. [longitude, latitude].',
         'sheet': box, 'features': FE}
    out = os.path.join(ROOT, 'data', 'recon', rid + '.geojson'); json.dump(G, open(out, 'w'), separators=(',', ':'))
    a = land.area * KX((box[1] + box[3]) / 2) * 110.9
    print('%s: %d KB, %d features, land %.0f km2 in %d pieces, %d depth lines' % (rid, os.path.getsize(out) // 1024, len(FE), a, len(getattr(land, 'geoms', [land])), sum(len(f['geometry']['coordinates']) for f in FE if f['properties']['kind'] == 'depth')))
    return land


# the Recon layers rows (the loader pipeline/punic_ch1_battles_2026_11_30.py puts them in the workbook)
def layers(rid):
    L = [('coast', 1, 'Today\'s coast and the sea, from the elevation tiles', 'shore', S_DEM, 'https://registry.opendata.aws/terrain-tiles/', 'Terrain Tiles on AWS', 'interpolated', 'medium',
          'The ground above half a metre on the Mapzen Terrain Tiles at tile zoom 12 (about 30 m a cell); strips under about 120 m (moles, breakwaters) taken off. Today\'s coast, not corrected for change.'),
         ('depth', 2, 'Depth lines at 100 and 200 m (today\'s sea floor, coarse)', 'depth', S_DEM, 'https://registry.opendata.aws/terrain-tiles/', 'Terrain Tiles on AWS', 'interpolated', 'low',
          'From the same tiles at tile zoom 9, where the sea floor is NOAA\'s ETOPO1 grid (a value about every 1.8 km), smoothed. A line may lie 2 to 3 km from where a chart draws it.')]
    if rid == 'aegates-241':
        L.append(('finds', 3, 'Where the rams were found on the sea floor', 'region', S_CAMPBELL, 'https://doi.org/10.3389/fmars.2021.772499', 'Gravina and others (2021)', 'interpolated', 'low',
                  'A circle of the published area (4 km2), set from the published distance and bearing (about 7 km north-west of Levanzo): S222, S223. No coordinates were read.'))
    return L


def main():
    for rid, box, span, pre, title in SEAS: build(rid, box, span, pre, title)


if __name__ == '__main__':
    main()
