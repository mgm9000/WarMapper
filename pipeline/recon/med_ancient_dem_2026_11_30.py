"""Rivers and one lake for the Mediterranean reconstruction (med-ancient) that Natural Earth does not carry, read from today's elevation
(Session 2 of claude/punic-wars-prompt.md, 30 Nov 2026).

  python3 -I pipeline/recon/med_ancient_dem_2026_11_30.py     writes pipeline/recon/med_ancient_dem.json

Natural Earth (public domain, S-NE) has the Po, Rhône, Ebro, Tiber, Ofanto, Volturno, Durance and others, but not the Medjerda (Bagradas),
the Isère (Isara) and its Arc, the Trebbia, the Metauro or the Liri-Garigliano (Liris), all rivers of the war's ground. Each is found here
from the same elevation tiles WarMapper already shades its relief from (Mapzen Terrain Tiles on AWS Open Data, Terrarium encoding; SRTM and
GMTED courtesy of the U.S. Geological Survey, EU-DEM produced using Copernicus data, ETOPO1 from NOAA): the tiles are filled so that every
cell drains (priority flood, with a small rise on flats so they drain toward their outlet), and the river is followed downhill, cell by
cell, from a point on its upper course to the sea or to the river it joins. So it is today's valley floor at about 120-150 m a cell: the
course of today's river, good to a few hundred metres in a valley and to a kilometre or more on a delta, where a filled flat drains by the
shortest way and not by the channel. Not a course of 218 BCE: where a river is known to have moved (the Medjerda on its delta), the feature
says so.

The Fucine lake (Lacus Fucinus) was drained in 1875-78 and is not on any modern map: its bed is read from the same tiles as the ground below
661 m in the basin (the lake's surface as usually given), the connected low ground round the basin's centre. Its level rose and fell; the
Roman tunnel of Claudius (52 CE) came after these wars.

Tiles are cached outside the repo (~/.cache/warmapper-tiles). Coordinates out: [lon, lat], six decimals.
"""
import heapq, io, json, math, os, sys, urllib.request
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'med_ancient_dem.json')
CACHE = os.path.expanduser('~/.cache/warmapper-tiles/terrarium')
TILES = 'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{x}/{y}.png'

# name, start [lon, lat] on its upper course, zoom, box [w, s, e, n] to read, where it ends ('sea' or a river it joins, [lon, lat] near the join)
RIVERS = [
    ('medjerda', 'Medjerda (Bagradas)', [8.44, 36.46], 10, [8.3, 36.2, 10.4, 37.25], 'sea', None),
    ('isere', 'Isère (Isara)', [6.39, 45.67], 10, [4.7, 44.85, 6.9, 45.9], 'Rhône', [4.86, 44.98]),
    ('arc', 'Arc (Maurienne)', [6.80, 45.22], 10, [6.0, 45.1, 7.1, 45.65], 'Isère', None),
    ('trebbia', 'Trebbia (Trebia)', [9.37, 44.73], 11, [9.15, 44.55, 9.85, 45.12], 'Po', [9.66, 45.07]),
    ('metauro', 'Metauro (Metaurus)', [12.50, 43.66], 11, [12.3, 43.55, 13.15, 43.9], 'sea', None),
    ('liri', 'Liri-Garigliano (Liris)', [13.56, 41.76], 10, [13.3, 41.15, 14.0, 41.85], 'sea', None),
]
CARTHAGE = {'box': [10.12, 36.76, 10.40, 36.93], 'zoom': 13, 'seed': [10.38, 36.86], 'lagoon': [10.25, 36.80]}   # the coast round Carthage, finer than Natural Earth's (30 Nov 2026)
FUCINUS = {'box': [13.35, 41.88, 13.72, 42.10], 'zoom': 11, 'level': 661.0, 'centre': [13.55, 41.99]}


def tile(z, x, y):
    p = os.path.join(CACHE, str(z), str(x), '%d.png' % y)
    if not os.path.exists(p):
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with urllib.request.urlopen(TILES.format(z=z, x=x, y=y), timeout=60) as r: open(p, 'wb').write(r.read())
    from PIL import Image
    a = np.asarray(Image.open(p).convert('RGB'), dtype=np.float64)
    return a[:, :, 0] * 256 + a[:, :, 1] + a[:, :, 2] / 256 - 32768


def tx(lon, z): return (lon + 180) / 360 * 2 ** z * 256
def ty(lat, z): r = math.radians(lat); return (1 - math.log(math.tan(r) + 1 / math.cos(r)) / math.pi) / 2 * 2 ** z * 256
def lon_of(px, z): return px / (2 ** z * 256) * 360 - 180
def lat_of(py, z): n = math.pi - 2 * math.pi * py / (2 ** z * 256); return math.degrees(math.atan(math.sinh(n)))


def mosaic(box, z):
    x0, x1 = int(tx(box[0], z) // 256), int(tx(box[2], z) // 256); y0, y1 = int(ty(box[3], z) // 256), int(ty(box[1], z) // 256)
    M = np.zeros(((y1 - y0 + 1) * 256, (x1 - x0 + 1) * 256))
    for x in range(x0, x1 + 1):
        for y in range(y0, y1 + 1): M[(y - y0) * 256:(y - y0 + 1) * 256, (x - x0) * 256:(x - x0 + 1) * 256] = tile(z, x, y)
    return M, x0 * 256, y0 * 256


def open_sea(M):
    """The sea: ground at or below half a metre that is joined to the edge of the box read (an inland salt flat below sea level is not sea)."""
    from scipy import ndimage
    low = M <= 0.5; lab, n = ndimage.label(low)
    edge = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    return np.isin(lab, list(edge))


def fill(M, sea):
    """Priority flood (Barnes et al. 2014, with epsilon): every cell drains to the edge or the sea; flats get a small rise toward their outlet."""
    H, W = M.shape; F = M.copy(); done = np.zeros(M.shape, bool); q = []
    for i in range(H):
        for j in range(W):
            if i in (0, H - 1) or j in (0, W - 1) or sea[i, j]: heapq.heappush(q, (F[i, j], i, j)); done[i, j] = True
    eps = 1e-3
    while q:
        h, i, j = heapq.heappop(q)
        for di in (-1, 0, 1):
            for dj in (-1, 0, 1):
                a, b = i + di, j + dj
                if (di or dj) and 0 <= a < H and 0 <= b < W and not done[a, b]:
                    done[a, b] = True; F[a, b] = max(F[a, b], h + eps); heapq.heappush(q, (F[a, b], a, b))
    return F


def down(F, sea, i, j, stop):
    """Follow the steepest way down from cell (i, j) until the sea, the edge, or stop(i, j)."""
    H, W = F.shape; path = [(i, j)]; seen = {(i, j)}
    while True:
        if sea[i, j] or i in (0, H - 1) or j in (0, W - 1) or stop(i, j): return path
        best = None
        for di in (-1, 0, 1):
            for dj in (-1, 0, 1):
                if not (di or dj): continue
                a, b = i + di, j + dj; d = (F[i, j] - F[a, b]) / (1.4142 if di and dj else 1.0)
                if d > 0 and (best is None or d > best[0]): best = (d, a, b)
        if best is None or (best[1], best[2]) in seen: return path
        i, j = best[1], best[2]; seen.add((i, j)); path.append((i, j))


def dp(pts, tol):
    """Douglas-Peucker on [lon, lat] points, tolerance in metres."""
    if len(pts) < 3: return pts
    k = 111320 * math.cos(math.radians(pts[0][1]))
    def d(p, a, b):
        ax, ay, bx, by, px, py = a[0] * k, a[1] * 110900, b[0] * k, b[1] * 110900, p[0] * k, p[1] * 110900
        dx, dy = bx - ax, by - ay; L = dx * dx + dy * dy
        u = 0 if L == 0 else max(0, min(1, ((px - ax) * dx + (py - ay) * dy) / L)); return math.hypot(px - ax - u * dx, py - ay - u * dy)
    keep = [False] * len(pts); keep[0] = keep[-1] = True; st = [(0, len(pts) - 1)]
    while st:
        a, b = st.pop(); best, bi = 0, None
        for i in range(a + 1, b):
            v = d(pts[i], pts[a], pts[b])
            if v > best: best, bi = v, i
        if bi is not None and best > tol: keep[bi] = True; st += [(a, bi), (bi, b)]
    return [p for p, k2 in zip(pts, keep) if k2]


def river(rid, name, start, z, box, ends, join, done_lines):
    M, ox, oy = mosaic(box, z)
    sea = open_sea(M)
    F = fill(M, sea)
    i, j = int(ty(start[1], z) - oy), int(tx(start[0], z) - ox)
    # start on the valley floor: the lowest cell within about 1 km
    r = 6; win = F[i - r:i + r + 1, j - r:j + r + 1]; a, b = np.unravel_index(np.argmin(win), win.shape); i, j = i - r + a, j - r + b
    jx = (int(ty(join[1], z) - oy), int(tx(join[0], z) - ox)) if join else None
    other = done_lines.get(ends)
    def stop(a, b):
        if jx and abs(a - jx[0]) <= 3 and abs(b - jx[1]) <= 3: return True
        if other:   # a tributary ends where it reaches the river it joins (within about 300 m)
            lon, lat = lon_of(b + ox + 0.5, z), lat_of(a + oy + 0.5, z)
            return min(math.hypot((lon - p[0]) * 111320 * math.cos(math.radians(lat)), (lat - p[1]) * 110900) for p in other) < 300
        return False
    path = down(F, sea, i, j, stop)
    ll = [[round(lon_of(b + ox + 0.5, z), 6), round(lat_of(a + oy + 0.5, z), 6)] for a, b in path]
    if jx: ll.append([round(join[0], 6), round(join[1], 6)])
    ll = dp(ll, 120 if z >= 11 else 180)
    km = sum(math.hypot((p[0] - q[0]) * 111320 * math.cos(math.radians(p[1])), (p[1] - q[1]) * 110900) for p, q in zip(ll, ll[1:])) / 1000
    end = 'the sea' if sea[path[-1]] else ends
    print('%-10s zoom %d: %d cells, %d points after thinning, %.0f km, ends at %s (%.4f, %.4f)' % (rid, z, len(path), len(ll), km, end, ll[-1][0], ll[-1][1]))
    return {'id': rid, 'name': name, 'zoom': z, 'start': start, 'ends': end, 'km': round(km, 1), 'line': ll}


def fucinus():
    P = FUCINUS; z = P['zoom']; M, ox, oy = mosaic(P['box'], z)
    low = M < P['level']
    from scipy import ndimage
    lab, n = ndimage.label(low)
    ci, cj = int(ty(P['centre'][1], z) - oy), int(tx(P['centre'][0], z) - ox)
    part = lab == lab[ci, cj]
    part = ndimage.binary_closing(ndimage.binary_opening(part, iterations=2), iterations=2)
    part = ndimage.binary_fill_holes(part)
    # area, on the ground
    lat = P['centre'][1]; m = 40075016.7 * math.cos(math.radians(lat)) / (2 ** z * 256); area = part.sum() * m * m / 1e6
    # the outline: walk the boundary with a marching-squares contour of the mask
    from skimage import measure
    cs = measure.find_contours(part.astype(float), 0.5)
    c = max(cs, key=len)
    ring = [[round(lon_of(b + ox + 0.5, z), 6), round(lat_of(a + oy + 0.5, z), 6)] for a, b in c]
    ring = dp(ring, 80)
    if ring[0] != ring[-1]: ring.append(ring[0])
    print('fucinus: below %.0f m, %.0f km2, %d points' % (P['level'], area, len(ring)))
    return {'id': 'fucinus', 'name': 'Lacus Fucinus (Lago Fucino, drained 1875-78)', 'zoom': z, 'level_m': P['level'], 'area_km2': round(area, 1), 'ring': ring}


def carthage():
    """Today's coast round Carthage and the Lake of Tunis from the elevation tiles at zoom 13 (about 15 m a cell): the sea is the ground at or
    below half a metre joined to the gulf; the land is the rest. Natural Earth's coast is some hundreds of metres out here, which puts the
    harbours of Carthage in the sea; this patch replaces it inside the box."""
    P = CARTHAGE; z = P['zoom']; M, ox, oy = mosaic(P['box'], z)
    from scipy import ndimage
    from skimage import measure
    low = M <= 0.5; lab, n = ndimage.label(low)
    si, sj = int(ty(P['seed'][1], z) - oy), int(tx(P['seed'][0], z) - ox)
    sea = lab == lab[si, sj]
    li, lj = int(ty(P['lagoon'][1], z) - oy), int(tx(P['lagoon'][0], z) - ox)
    if lab[li, lj]: sea |= lab == lab[li, lj]   # the Lake of Tunis, open to the sea by a channel too narrow for the tiles
    land = ndimage.binary_opening(~sea, iterations=3)   # takes off strips under about 90 m: the modern causeway and canal banks across the Lake of Tunis
    i0, i1 = int(ty(P['box'][3], z) - oy), int(ty(P['box'][1], z) - oy); j0, j1 = int(tx(P['box'][0], z) - ox), int(tx(P['box'][2], z) - ox)
    land = land[i0:i1, j0:j1]
    pad = np.pad(land, 1, constant_values=False)
    rings = []
    for c in measure.find_contours(pad.astype(float), 0.5):
        r = [[round(lon_of(b - 1 + j0 + ox + 0.5, z), 6), round(lat_of(a - 1 + i0 + oy + 0.5, z), 6)] for a, b in c]
        r = dp(r, 25)
        if len(r) >= 4: rings.append(r if r[0] == r[-1] else r + [r[0]])
    print('carthage: %d rings, %d points (land at zoom %d inside %s)' % (len(rings), sum(len(r) for r in rings), z, P['box']))
    return {'id': 'carthage-coast', 'box': P['box'], 'zoom': z, 'rings': rings}


def main():
    out = {'note': 'Written by pipeline/recon/med_ancient_dem_2026_11_30.py: rivers followed downhill on today\'s elevation (Mapzen Terrain Tiles), and the Fucine lake bed below 661 m.', 'rivers': [], 'lakes': [], 'coast_patches': []}
    done = {}
    for rid, name, start, z, box, ends, join in RIVERS:
        r = river(rid, name, start, z, box, ends, join, {'Isère': done.get('isere')} if ends == 'Isère' else {})
        out['rivers'].append(r); done[rid] = r['line']
    out['lakes'].append(fucinus())
    out['coast_patches'] = [carthage()]
    json.dump(out, open(OUT, 'w'), indent=0)
    print(OUT)


if __name__ == '__main__':
    main()
