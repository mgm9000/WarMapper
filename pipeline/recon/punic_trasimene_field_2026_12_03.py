"""Lake Trasimene, June 217 BCE: the local reconstructed sheet (P-6 of claude/punic-wars-next-session-prompts.md, 3 Dec 2026).

  python3 -I pipeline/recon/punic_trasimene_field_2026_12_03.py     writes data/recon/trasimene-217.geojson

What this is. A WarMapper reconstruction, not a period map: no map of this shore in the third century BCE exists. The sheet lies over the
Mediterranean base (med-ancient, Session 2), as the four land battles' sheets do (pipeline/recon/punic_ch2_fields_2026_12_01.py), and adds what
this battle needs close in:

  lake     today's lake and its three islands, read from the elevation tiles WarMapper already uses (Mapzen Terrain Tiles, S185): the tiles
           carry the lake as one flat, and the lake is the largest joined piece of ground at that height. The regional map's lake is Natural
           Earth's, good to about a kilometre; this one is good to about 60 m as the shore lies today.
  streams  today's valley floors, followed downhill on the same tiles with the lake as the place every stream ends (the basin has no natural
           outlet), drawn where more than a set area drains: the method of the four land battles' sheets, with a smaller area because the
           torrents of this shore are short. None is named in the sources of the battle; they are drawn so the lie of the ground can be read.

What it is not. The shore of 217 BCE is not known. The lake is shallow and closed, and its level has changed: Kromayer and Veith's plate of
1922 prints the surface at 259 m; Lazenby (S226 p. 62) reports the argument that the north shore then lay further north than now and doubts
it; Goldsworthy (S199 p. 187) says the third-century shore is uncertain and may have changed considerably. No study with a dated line was
read, so today's shore is drawn and rated low for the battle's day (PWG-43). No road, wood, reed bed, field or building of the time is
drawn, because none is known; the track along the shore that both armies followed is not drawn either.

Nothing here is traced from a map, and nothing has been checked by a historian.

Needs numpy, scipy, scikit-image, shapely, Pillow. Tiles are cached outside the repo (~/.cache/warmapper-tiles). Coordinates [lon, lat].
"""
import importlib, json, math, os, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
D = importlib.import_module('med_ancient_dem_2026_11_30')     # tile(), mosaic(), fill(), dp(): the same reading of the same tiles
F4 = importlib.import_module('punic_ch2_fields_2026_12_01')   # feat(), clip(), ring(), KX: the same features as the four land battles' sheets

RID = 'trasimene-217'
SHEET = [11.96, 43.05, 12.32, 43.27]
SPAN = ('-0216-06-01', '-0216-06-30')
PRE = 'TRA'
TITLE = 'Lake Trasimene, June 217 BCE: a WarMapper reconstruction'
Z = 12
STREAM_KM2 = 4.0      # a line is drawn where more than this much ground drains through a cell (the four field sheets use 45: these torrents are short)
ISLAND_HA = 3.0       # an island of this many hectares or more is kept (Isola Maggiore, Isola Minore, Isola Polvese)
S_DEM = 'S185'
NOT_DRAWN = [
    ('The shore of 217 BCE', 'Today\'s shore is drawn. The lake is shallow and has no natural outlet, so its level has moved; where the shore lay on the day is argued (Lazenby, S226 p. 62; Goldsworthy, S199 p. 187) '
     'and no study with a dated line was read (PWG-43).'),
    ('The track along the shore', 'Polybius (3.83.1) and Livy (22.4.2) speak of a narrow way between the hills and the water; no trace of it is known and none is drawn.'),
    ('Roads, woods, reed beds, fields and buildings of the time', 'None is known. The villages named on the map are today\'s, set as marks to read the ground by.'),
    ('The camps', 'Neither Hannibal\'s camp nor the Roman camp of the night before has been found. Where the playback marks one, it is a label set from the modern books and says so.'),
]


def lake_mask(M):
    """The lake: the tiles carry its surface as one flat. Its height is the commonest half-metre of the box; the lake is the largest joined
    piece of ground within a quarter of a metre of it."""
    from scipy import ndimage
    v, c = np.unique(np.round(M * 2) / 2, return_counts=True); level = float(v[int(np.argmax(c))])
    flat = np.abs(M - level) < 0.26; lab, n = ndimage.label(flat)
    size = ndimage.sum(flat, lab, range(1, n + 1)); L = lab == (1 + int(np.argmax(size)))
    L = ndimage.binary_closing(L, iterations=1) | L      # pin-holes in the flat
    return L, level


def lake_polygon(L, ox, oy, box):
    """The lake as a shapely polygon with its islands as holes, clipped to the box."""
    from skimage import measure
    from shapely.geometry import Polygon, box as sbox
    padded = np.pad(L, 1, constant_values=False); polys = []
    for c in measure.find_contours(padded.astype(float), 0.5):
        r = [[D.lon_of(b - 1 + ox + 0.5, Z), D.lat_of(a - 1 + oy + 0.5, Z)] for a, b in c]
        r = D.dp(r, 25)
        if len(r) >= 4:
            p = Polygon(r if r[0] == r[-1] else r + [r[0]]).buffer(0)
            if not p.is_empty: polys.append(p)
    polys.sort(key=lambda p: -p.area); water = polys[0]
    ha = lambda p: p.area * F4.KX(p.centroid.y) * 110.9 * 100
    for p in polys[1:]:
        if water.contains(p.representative_point()) and ha(p) >= ISLAND_HA: water = water.difference(p)
    return water.buffer(0).intersection(sbox(*box))


def drainage(box, lake_of):
    """Every valley line in the box where more than STREAM_KM2 drains, ending at the lake: [(km2 at its lower end, [[lon, lat], ...])].
    As punic_ch2_fields_2026_12_01.drainage, with the lake in place of the sea."""
    pad = 0.12; wide = [box[0] - pad, box[1] - pad, box[2] + pad, box[3] + pad]
    M, ox, oy = D.mosaic(wide, Z); sink, _ = lake_of(M)
    Fm = D.fill(M, sink)
    H, W = Fm.shape; n = H * W
    best = np.zeros((H, W)); recv = np.full((H, W), -1, dtype=np.int64); idx = np.arange(n).reshape(H, W)
    P = np.pad(Fm, 1, constant_values=np.inf); PI = np.pad(idx, 1, constant_values=-1)
    for di in (-1, 0, 1):
        for dj in (-1, 0, 1):
            if not (di or dj): continue
            nb = P[1 + di:H + 1 + di, 1 + dj:W + 1 + dj]; drop = (Fm - nb) / (1.4142 if di and dj else 1.0)
            take = drop > best; best[take] = drop[take]; recv[take] = PI[1 + di:H + 1 + di, 1 + dj:W + 1 + dj][take]
    recv[sink] = -1
    order = np.argsort(Fm.ravel())[::-1].tolist(); rv = recv.ravel().tolist(); acc = [1.0] * n
    for i in order:
        r = rv[i]
        if r >= 0: acc[r] += acc[i]
    lat0 = (box[1] + box[3]) / 2; cell = 40075.017 * math.cos(math.radians(lat0)) / (2 ** Z * 256); km2 = cell * cell
    A = np.array(acc).reshape(H, W) * km2
    chan = (A >= STREAM_KM2) & ~sink
    cells = np.argwhere(chan); cells = cells[np.argsort(A[chan])[::-1]]
    up = {}
    for a, b in cells.tolist():
        r = rv[a * W + b]
        if r >= 0 and chan[r // W, r % W]: up.setdefault(r, []).append(a * W + b)
    seen = set(); lines = []
    def ll(i): return [round(D.lon_of(i % W + ox + 0.5, Z), 6), round(D.lat_of(i // W + oy + 0.5, Z), 6)]
    for a, b in cells.tolist():
        i = a * W + b
        if i in seen: continue
        path = [i]; seen.add(i)
        r = rv[i]
        if r >= 0 and (chan[r // W, r % W] or sink[r // W, r % W]): path.insert(0, r)    # join the river it runs into, or reach the lake
        while True:
            ups = [u for u in up.get(path[-1], []) if u not in seen]
            if not ups: break
            u = max(ups, key=lambda k: acc[k]); seen.add(u); path.append(u)
        if len(path) > 8: lines.append((A[a, b], [ll(k) for k in reversed(path)]))
    return lines


def build():
    from shapely.geometry import LineString
    M, ox, oy = D.mosaic(SHEET, Z); L, level = lake_mask(M)
    water = lake_polygon(L, ox, oy, SHEET)
    parts = sorted([p for p in (water.geoms if hasattr(water, 'geoms') else [water]) if p.geom_type == 'Polygon'], key=lambda p: -p.area)
    lake = parts[0]; km2 = lake.area * F4.KX(lake.centroid.y) * 110.9
    basis = ('Today\'s lake, read from the elevation tiles (Mapzen Terrain Tiles, S185) at tile zoom 12, about 28 m a cell: the tiles carry the surface as one flat, and the lake is the largest joined piece of ground at '
             'that height; islands of %d hectares and more are kept. Good to about 60 m as the shore lies today. Not the shore of 217 BCE: the lake is shallow and closed and its level has moved '
             '(Kromayer and Veith\'s plate of 1922 prints the surface at 259 m). Lazenby (S226 p. 62) reports the argument that the north shore lay further north in 217 and doubts it; Goldsworthy (S199 p. 187) '
             'says the third-century shore is uncertain. No study with a dated line was read, so the shore is not corrected (PWG-43).' % ISLAND_HA)
    FE = [F4.feat('%s-LAKE' % PRE, 'lake', 'water', 'Lacus Trasumennus (Lago Trasimeno)', {'type': 'Polygon', 'coordinates': [F4.ring(lake.exterior.coords)] + [F4.ring(h.coords) for h in lake.interiors]},
                  S_DEM, 'interpolated', 'low', 300, basis, SPAN)]
    print('  %s-LAKE: %.1f km2 in the sheet, %d islands, the flat at %.1f m on the tiles' % (PRE, km2, len(lake.interiors), level))
    lines = drainage(SHEET, lake_mask); tol = 40; keep = []
    off = lake.buffer(0.0002)
    for a, l in lines:
        for part in F4.clip(D.dp(l, tol), SHEET):
            g = LineString(part).difference(off)                                      # a stream ends at the shore
            for s in ([g] if g.geom_type == 'LineString' else list(getattr(g, 'geoms', []))):
                if s.geom_type == 'LineString' and len(s.coords) > 1:
                    pts = [[round(x, 6), round(y, 6)] for x, y in s.coords]
                    km = sum(math.hypot((p[0] - q[0]) * F4.KX(p[1]), (p[1] - q[1]) * 110.9) for p, q in zip(pts, pts[1:]))
                    if km > 1.2: keep.append(pts)
    basis_r = ('Today\'s valley floors, followed downhill on the elevation tiles (Mapzen Terrain Tiles, S185) at tile zoom 12, about 28 m a cell, after filling so that every cell drains to the lake or the edge of the '
               'box: a line is drawn where more than %d km2 drains. Good to 200 or 300 m where the valley is cut in and to a kilometre on a flat. Today\'s torrents, not those of the battle\'s day; none is named in '
               'the sources of the battle. Drawn so the lie of the ground can be read.' % STREAM_KM2)
    FE.append(F4.feat('%s-STREAMS' % PRE, 'rivers', 'stream', 'Streams and torrents of today\'s ground', {'type': 'MultiLineString', 'coordinates': keep}, S_DEM, 'interpolated', 'low', 1000, basis_r, SPAN, width_m=10, min_px=1.1))
    G = {'type': 'FeatureCollection', 'name': RID, 'title': TITLE, 'note': 'A WarMapper reconstruction, not a period map. See pipeline/recon/punic_trasimene_field_2026_12_03.py. [longitude, latitude].',
         'sheet': SHEET, 'features': FE}
    out = os.path.join(ROOT, 'data', 'recon', RID + '.geojson'); json.dump(G, open(out, 'w'), separators=(',', ':'))
    print('%s: %d KB, %d features, %d stream lines' % (RID, os.path.getsize(out) // 1024, len(FE), len(keep)))


# the Recon layers rows (the loader pipeline/punic_p6_trasimene_2026_12_03.py puts them in the workbook)
def layers():
    link, label = 'https://registry.opendata.aws/terrain-tiles/', 'Terrain Tiles on AWS'
    return [('lake', 1, 'The lake and its islands: today\'s shore', 'water', S_DEM, link, label, 'interpolated', 'low',
             'The largest joined flat of the Mapzen Terrain Tiles at tile zoom 12 (about 28 m a cell). Today\'s shore: the shore of 217 BCE is argued and is not corrected.'),
            ('rivers', 2, 'Streams and torrents: today\'s valley floors', 'stream', S_DEM, link, label, 'interpolated', 'low',
             'Followed downhill on the Mapzen Terrain Tiles at tile zoom 12 after filling, with the lake as the place every stream ends; a line where more than %d km2 drains. Today\'s torrents; none is named in the sources.' % STREAM_KM2)]


if __name__ == '__main__':
    build()
