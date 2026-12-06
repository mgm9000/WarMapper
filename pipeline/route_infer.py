"""Routes that follow the ground (R-4 of Morgan's map review of 4 Dec 2026; proposed rule SR-56, extending SR-06: an arrow follows "the
approximate route, not a straight line"). Deterministic and safe to run any number of times.

  ITINERE=<itinere_roads.geojson> python3 pipeline/route_infer.py --routes RPW-M1a-V263-02,...      # a dry run: prints and writes a proposal
  ITINERE=... python3 pipeline/route_infer.py --campaigns PUN1-A --kinds land,sea --out proposal.json
  ITINERE=... python3 pipeline/route_infer.py --campaigns PUN1-A,PUN1-F --write                     # writes the Routes rows (only once Morgan
                                                                                                    # has approved the method on the sample)

THE METHOD, in the order it is tried. Every route it draws stays `inferred`, `low` (the confidence column is never raised); its basis is written
on the row (Routes `route_method` and `route_basis`, and a line in `notes`).

A land leg (Routes kind `land`):
  1. ROAD. Along the roads Itiner-e draws (S198: de Soto and others, "Itiner-e static version 2024", Zenodo 17122148, CC BY 4.0; SR-51's roads
     note: no AWMC data). Itiner-e draws the network of about 150 CE and dates almost no road, so a road is the likely line of a march, never a
     source for it. Its segments near the straight line between the two places (a corridor of 25 km, or a third of the leg's length if more) are
     joined into one network (ends meeting within 300 m; a stretch that runs over open water, a ferry, is left out); each place is joined to the
     nearest road point within its own precision (at least 4 km, at most 8 km); the shortest way through the network wins, a main road counting
     as shorter than a secondary one (x 0.8), as pipeline/recon/med_ancient_roads_itinere_2026_11_30.py does for the map's own roads. It is used
     only if it is no more than 1.45 times the straight line plus 8 km (a longer way is a detour no army takes without a reason a source would
     give).
  2. RELIEF. Else the lowest-cost path over the ground the maps already draw: today's elevation (the Mapzen Terrain Tiles, Terrarium encoding,
     that WarMapper's relief is shaded from; cached in ~/.cache/warmapper-tiles/terrarium), walking time by Tobler's rule taken both ways
     (so a pass is cheaper than a ridge), the sea of the reconstruction `med-ancient` as a barrier, and its rivers as friction (a river cell
     costs three times its ground, so the path crosses where it must and does not walk along the channel). Since C-6 (6 Dec 2026) its
     drawn lakes (layer `lakes`) are a barrier too, except within 1.5 km of either end (a camp by a shore may stand inside a coarse lake);
     before that the march to Lake Trasimene (RPW-T2c1-HA-08) ran 14 km over the region map's lake.
  In both, a march keeps clear of a town the other side holds on the day it sets out (the playback's Control rows; the leg's own two
  places excepted, since a force may march to a town to besiege it): road points within 4 km of such a town are left out, and on the relief
  its cells cost 25 times as much. So a road through Drepana, a Carthaginian base, is not taken by a Roman force.
  3. STRAIGHT. Else, or where the leg is shorter than the two places' own precision (the line could not be drawn better than the dots are
     placed), a straight line, with that reason written on the row.

A sea leg (kind `sea`):
  1. COAST. Along the coast: the lowest-cost path over the reconstruction's sea, from berth to berth (the exporter's own berth, SR-53),
     the land a barrier, the two kilometres next to the traced coast four times dearer (the traced coast is good to a kilometre or two, and R-1
     keeps a fleet 2 km clear of it), and water more than 20 km out twice as dear (more than 60 km out, three times) (galleys kept to the coast and crossed open water where
     the crossing was much the shorter way), so it rounds capes and cuts across a bay or a strait of open sea only where that is shorter.
  2. OPEN SEA. Where that line runs more than 40 km from any land (a crossing, as Sicily to Africa), the route is marked an open-sea
     crossing: the crossing itself is the straight stretch the path takes over the water, and the row says how far out it goes.
  3. STRAIGHT, with the reason, if neither works.

Kept as they are, with the reason recorded: kind `strait`, `river`, `lake` (R-1's routes through the Strait of Messina and on the water's own
line); a route that follows a traced line (`along_recon`, or its notes say "Along the sea lane", Session 2's lanes from Polybius); a route whose
`route_method` is already `source` (a source gives the course).

Everything is measured on a flat projection about each route's own middle. Points out: lat, lon with five decimals, from the leg's first place
to its last (the exporter moves a fleet's ends to its berths).
"""
import argparse, datetime as dt, io, json, math, os, re, sys, urllib.request

import networkx as nx
import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import seamask

WB = os.path.join(ROOT, 'data', 'WarMapper battle data', 'Punic Wars.xlsx')
RECON = os.path.join(ROOT, 'data', 'recon', 'med-ancient.geojson')
ITINERE = os.environ.get('ITINERE', os.path.expanduser('~/dl/itinere/itinere_roads.geojson'))
CACHE = os.path.expanduser('~/.cache/warmapper-itinere'); TILES_CACHE = os.path.expanduser('~/.cache/warmapper-tiles/terrarium')
TILES = 'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{x}/{y}.png'
WINDOW = (-10.0, 30.0, 25.0, 47.0)          # the Punic Wars' ground: lon w, lat s, lon e, lat n
TODAY = '4 Dec 2026'
TAG = 'R-4 (%s, SR-56 proposed)' % TODAY

# the thresholds of the method (kept here, so a change is one line and the docstring above says what each is)
ROAD_CORRIDOR_KM, ROAD_CORRIDOR_SHARE = 25.0, 1 / 3
ROAD_JOIN_KM = 0.3
ROAD_SNAP_KM = (4.0, 8.0)
ROAD_DETOUR = (1.45, 8.0)
MAIN_ROAD = 0.8
RIVER_FRICTION = 3.0
OPEN_SEA_KM = 40.0
COAST_CLEAR_KM, COAST_CLEAR_COST = 2.0, 4.0
FAR_OUT_KM, FAR_OUT_COST = 20.0, 2.0
DEEP_OUT_KM, DEEP_OUT_COST = 60.0, 3.0
BERTH_KM = 8.0
MAX_GRID = 1400
AVOID_KM, AVOID_COST = 4.0, 25.0


# ---- geometry -------------------------------------------------------------------------------------------------------------------------
def kx(lat): return 111.32 * math.cos(math.radians(lat))
def km(a, b): return math.hypot((a[0] - b[0]) * kx((a[1] + b[1]) / 2), (a[1] - b[1]) * 110.9)
def length(pts): return sum(km(a, b) for a, b in zip(pts, pts[1:]))


def seg_dist_km(p, a, b):
    """Distance from p to the segment a-b, km ([lon, lat] points)."""
    lat = (a[1] + b[1]) / 2; X = lambda q: ((q[0] - a[0]) * kx(lat), (q[1] - a[1]) * 110.9)
    (px, py), (bx, by) = X(p), X(b); L = bx * bx + by * by
    f = 0 if L == 0 else max(0, min(1, (px * bx + py * by) / L))
    return math.hypot(px - f * bx, py - f * by)


def simplify(pts, tol_km):
    """Douglas-Peucker, deterministic."""
    if len(pts) < 3: return list(pts)
    keep = [False] * len(pts); keep[0] = keep[-1] = True; stack = [(0, len(pts) - 1)]
    while stack:
        i, j = stack.pop(); best, k = 0, None
        for m in range(i + 1, j):
            d = seg_dist_km(pts[m], pts[i], pts[j])
            if d > best: best, k = d, m
        if k is not None and best > tol_km: keep[k] = True; stack += [(i, k), (k, j)]
    return [p for p, f in zip(pts, keep) if f]


def samples(pts, step_km=0.5):
    for a, b in zip(pts, pts[1:]):
        n = max(1, int(km(a, b) / step_km))
        for i in range(n + 1): yield [a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n]


# ---- the reconstruction: sea and rivers -----------------------------------------------------------------------------------------------
class Recon:
    def __init__(self):
        d = json.load(open(RECON)); self.polys, self.rivers, self.lakes = [], [], []
        for f in d['features']:
            k, g = f['properties'].get('kind'), f['geometry']
            if k == 'sea':
                self.polys += [g['coordinates']] if g['type'] == 'Polygon' else g['coordinates']
            elif f['properties'].get('layer') == 'lakes' and g and g['type'] in ('Polygon', 'MultiPolygon'):   # C-6 (6 Dec 2026): the drawn lakes
                self.lakes += [g['coordinates']] if g['type'] == 'Polygon' else g['coordinates']
            elif k == 'stream':
                self.rivers += [g['coordinates']] if g['type'] == 'LineString' else g['coordinates']
        self._sea = {}

    def sea(self, lat0):
        k = round(lat0, 1)
        if k not in self._sea: self._sea[k] = seamask.Sea(self.polys, k)
        return self._sea[k]


# ---- Itiner-e ---------------------------------------------------------------------------------------------------------------------------
def itinere():
    """Itiner-e's segments inside WINDOW as [{'p': properties, 'll': [[lon, lat], ...]}], from the published GeoJSON (World Mercator,
    EPSG:3395), cached once outside the repo."""
    os.makedirs(CACHE, exist_ok=True); out = os.path.join(CACHE, 'window.json')
    if os.path.exists(out): return json.load(open(out))
    from pyproj import Transformer
    T = Transformer.from_crs(3395, 4326, always_xy=True); segs = []
    for f in json.load(open(ITINERE))['features']:
        g = f['geometry']
        if not g: continue
        for l in ([g['coordinates']] if g['type'] == 'LineString' else g['coordinates']):
            lo, la = T.transform([p[0] for p in l], [p[1] for p in l]); ll = [[round(a, 5), round(b, 5)] for a, b in zip(lo, la)]
            if any(WINDOW[0] <= p[0] <= WINDOW[2] and WINDOW[1] <= p[1] <= WINDOW[3] for p in ll):
                segs.append({'p': {k: f['properties'].get(k) for k in ('Name', 'Type', 'Segment_s', 'Bibliograp')}, 'll': ll})
    json.dump(segs, open(out, 'w')); return segs


def road_path(a, b, prec_km, segs, sea, avoid=()):
    """The shortest way along Itiner-e between a and b ([lon, lat]), or (None, reason)."""
    L = km(a, b); corr = max(ROAD_CORRIDOR_KM, L * ROAD_CORRIDOR_SHARE)
    near = [s for s in segs if any(seg_dist_km(q, a, b) <= corr for q in s['ll'][::max(1, len(s['ll']) // 12)] + [s['ll'][-1]])]
    if not near: return None, 'no road of Itiner-e within %d km of the straight line' % corr
    G = nx.Graph(); V = []; owner = []; grid = {}
    for i, s in enumerate(near):
        f = MAIN_ROAD if s['p'].get('Type') == 'Main Road' else 1.0; prev = None
        for q in s['ll']:
            n = len(V); V.append(q); owner.append(i); grid.setdefault((int(q[0] / 0.01), int(q[1] / 0.01)), []).append(n)
            if any(km(q, t) < AVOID_KM for t, _ in avoid): prev = None; continue   # a town the other side holds: no way through it
            if prev is not None:
                d = km(V[prev], q); mid = [(V[prev][0] + q[0]) / 2, (V[prev][1] + q[1]) / 2]
                if not (sea.at_sea(mid) and sea.to_coast(mid, within=3000) > 1500):   # a stretch over open water (a ferry) is left out
                    G.add_edge(prev, n, w=d * f, L=d, s=i)
            prev = n
    start = 0
    for i, s in enumerate(near):                     # an end of a segment meets the nearest point of another within ROAD_JOIN_KM
        for k in (start, start + len(s['ll']) - 1):
            q = V[k]; gx, gy = int(q[0] / 0.01), int(q[1] / 0.01); best = None
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    for j in grid.get((gx + dx, gy + dy), []):
                        if owner[j] == i: continue
                        d = km(q, V[j])
                        if d < ROAD_JOIN_KM and (best is None or d < best[0]): best = (d, j)
            if best and k in G and best[1] in G: G.add_edge(k, best[1], w=best[0], L=best[0], s=None)
        start += len(s['ll'])
    snap = min(ROAD_SNAP_KM[1], max(ROAD_SNAP_KM[0], prec_km * 1.5))
    def nearest(p):
        c = [(km(p, V[n]), n) for n in G.nodes]
        return min(c) if c else (1e9, None)
    (da, na), (db, nb) = nearest(a), nearest(b)
    if da > snap or db > snap: return None, 'the nearest road of Itiner-e is %.1f km from %s (more than %.0f km)' % (max(da, db), 'the start' if da > db else 'the end', snap)
    try:
        path = nx.shortest_path(G, na, nb, weight='w')
    except nx.NetworkXNoPath:
        return None, 'the roads near the line do not join up'
    used, cert, kmr = [], {}, 0.0
    for u, v in zip(path, path[1:]):
        e = G[u][v]; kmr += e['L']
        if e['s'] is not None:
            p = near[e['s']]['p']; nm = p.get('Name') or 'unnamed road'
            if not used or used[-1][0] != nm: used.append([nm, p.get('Type'), p.get('Bibliograp'), 0.0])
            used[-1][3] += e['L']
            cert[p.get('Segment_s') or 'unknown'] = cert.get(p.get('Segment_s') or 'unknown', 0) + e['L']
    total = kmr + da + db
    if total > ROAD_DETOUR[0] * L + ROAD_DETOUR[1]: return None, 'the road is %.0f km against %.0f km straight (a detour)' % (total, L)
    line = [a] + simplify([V[n] for n in path], 0.25) + [b]
    used = [u[:3] for u in used if u[3] >= 2.0]
    return {'line': line, 'km': total, 'roads': used, 'certainty_km': {k: round(v, 1) for k, v in cert.items()}}, None


# ---- elevation and the cost grid --------------------------------------------------------------------------------------------------------
def tile(z, x, y):
    p = os.path.join(TILES_CACHE, str(z), str(x), '%d.png' % y)
    if not os.path.exists(p):
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with urllib.request.urlopen(TILES.format(z=z, x=x, y=y), timeout=60) as r: open(p, 'wb').write(r.read())
    a = np.asarray(Image.open(p).convert('RGB'), dtype=np.float64)
    return a[..., 0] * 256 + a[..., 1] + a[..., 2] / 256 - 32768


def merc(lon, lat, z):
    n = 256 * 2 ** z; s = math.sin(math.radians(lat))
    return (lon + 180) / 360 * n, (0.5 - math.log((1 + s) / (1 - s)) / (4 * math.pi)) * n


def unmerc(x, y, z):
    n = 256 * 2 ** z
    return [x / n * 360 - 180, math.degrees(math.atan(math.sinh(math.pi * (1 - 2 * y / n))))]


class Grid:
    """Elevation, sea and rivers on a grid of Web-Mercator pixels at zoom z, covering box [w, s, e, n]."""
    def __init__(self, box, recon, need_dem=True):
        w, s, e, n = box; lat = (s + n) / 2
        for z in range(11, 5, -1):
            x0, y0 = merc(w, n, z); x1, y1 = merc(e, s, z)
            if max(x1 - x0, y1 - y0) <= MAX_GRID: break
        self.z = z; self.x0, self.y0 = int(x0), int(y0); W, H = int(x1) - self.x0 + 1, int(y1) - self.y0 + 1
        self.res_km = 40075.016686 * math.cos(math.radians(lat)) / (256 * 2 ** z)
        if need_dem:
            dem = np.zeros((H, W))
            for ty in range(self.y0 // 256, (self.y0 + H - 1) // 256 + 1):
                for tx in range(self.x0 // 256, (self.x0 + W - 1) // 256 + 1):
                    t = tile(z, tx, ty); ox, oy = tx * 256 - self.x0, ty * 256 - self.y0
                    sx0, sy0 = max(0, -ox), max(0, -oy); sx1, sy1 = min(256, W - ox), min(256, H - oy)
                    dem[oy + sy0:oy + sy1, ox + sx0:ox + sx1] = t[sy0:sy1, sx0:sx1]
            self.dem = dem
        img = Image.new('L', (W, H), 0); dr = ImageDraw.Draw(img)
        px = lambda ring: [tuple(np.subtract(merc(p[0], p[1], z), (self.x0, self.y0))) for p in ring]
        for poly in recon.polys:
            xs = [p[0] for p in poly[0]]; ys = [p[1] for p in poly[0]]
            if max(xs) < w or min(xs) > e or max(ys) < s or min(ys) > n: continue
            dr.polygon(px(poly[0]), fill=1)
            for h in poly[1:]: dr.polygon(px(h), fill=0)
        self.sea = np.asarray(img, dtype=bool)
        limg = Image.new('L', (W, H), 0); ld = ImageDraw.Draw(limg)
        for poly in getattr(recon, 'lakes', []):
            xs = [p[0] for p in poly[0]]; ys = [p[1] for p in poly[0]]
            if max(xs) < w or min(xs) > e or max(ys) < s or min(ys) > n: continue
            ld.polygon(px(poly[0]), fill=1)
            for h in poly[1:]: ld.polygon(px(h), fill=0)
        self.lake = np.asarray(limg, dtype=bool)
        rimg = Image.new('L', (W, H), 0); rd = ImageDraw.Draw(rimg)
        for line in recon.rivers:
            if all(not (w <= p[0] <= e and s <= p[1] <= n) for p in line): continue
            rd.line(px(line), fill=1, width=1)
        self.river = np.asarray(rimg, dtype=bool)
        self.shape = (H, W)

    def cell(self, p):
        x, y = merc(p[0], p[1], self.z); return int(round(y - self.y0)), int(round(x - self.x0))

    def ll(self, rc): return unmerc(rc[1] + self.x0 + 0.5, rc[0] + self.y0 + 0.5, self.z)

    def nearest(self, rc, want_sea):
        """The nearest cell of the wanted kind (land or sea) to rc, searching outward."""
        r, c = rc; H, W = self.shape; m = self.sea if want_sea else ~self.sea
        for d in range(0, 60):
            best = None
            for i in range(max(0, r - d), min(H, r + d + 1)):
                for j in range(max(0, c - d), min(W, c + d + 1)):
                    if max(abs(i - r), abs(j - c)) == d and m[i, j]:
                        q = (i - r) ** 2 + (j - c) ** 2
                        if best is None or q < best[0]: best = (q, (i, j))
            if best: return best[1]
        return None


def tobler(s): return 6 * np.exp(-3.5 * np.abs(s + 0.05))


def least_cost(G, cost, a_rc, b_rc):
    from skimage.graph import MCP_Geometric
    m = MCP_Geometric(cost, fully_connected=True); costs, _ = m.find_costs([a_rc], [b_rc])
    if not np.isfinite(costs[b_rc]) or costs[b_rc] >= 1e8: return None
    return m.traceback(b_rc)


def relief_path(a, b, recon, sea, avoid=()):
    L = km(a, b); m = max(20.0, 0.3 * L); lat = (a[1] + b[1]) / 2
    box = [min(a[0], b[0]) - m / kx(lat), min(a[1], b[1]) - m / 110.9, max(a[0], b[0]) + m / kx(lat), max(a[1], b[1]) + m / 110.9]
    G = Grid(box, recon)
    gy, gx = np.gradient(G.dem, G.res_km * 1000)
    s = np.hypot(gx, gy); v = (tobler(s) + tobler(-s)) / 2; cost = tobler(0) / v
    cost[s > 0.6] *= 20                                   # cliffs
    cost[G.river] *= RIVER_FRICTION
    for t, _ in avoid:                                    # a town the other side holds
        r0, c0 = G.cell(t); rad = int(AVOID_KM / G.res_km) + 1; H, W = G.shape
        yy, xx = np.ogrid[max(0, r0 - rad):min(H, r0 + rad + 1), max(0, c0 - rad):min(W, c0 + rad + 1)]
        if yy.size and xx.size:
            m = (yy - r0) ** 2 + (xx - c0) ** 2 <= rad * rad; cost[max(0, r0 - rad):min(H, r0 + rad + 1), max(0, c0 - rad):min(W, c0 + rad + 1)][m] *= AVOID_COST
    cost[G.sea] = 1e9                                     # the sea: a barrier
    ar, br = G.cell(a), G.cell(b)
    ar = ar if not G.sea[ar] else G.nearest(ar, False); br = br if not G.sea[br] else G.nearest(br, False)
    # C-6 (6 Dec 2026): a drawn lake is a barrier too (the march to Lake Trasimene, RPW-T2c1-HA-08, ran 14 km over the region map's lake),
    # but not within 1.5 km of an end: a camp by the shore stands inside a coarse lake (Natural Earth 1:10m) and must be reached
    if ar is not None and br is not None:
        lk = G.lake.copy(); near = int(1.5 / G.res_km) + 1; H, W = G.shape
        for r0, c0 in (ar, br):
            lk[max(0, r0 - near):min(H, r0 + near + 1), max(0, c0 - near):min(W, c0 + near + 1)] = False
        cost[lk] = 1e9
    if ar is None or br is None: return None, 'no land cell near an end'
    for rc in (ar, br): cost[rc] = min(cost[rc], 1.0)
    tr = least_cost(G, cost, ar, br)
    if tr is None: return None, 'no path over land between the two places'
    raw = [G.ll(rc) for rc in tr]
    for tol in (G.res_km * 1.5, G.res_km * 0.75, G.res_km * 0.3):
        line = [a] + simplify(raw, tol)[1:-1] + [b]
        if not crosses(line, sea, want_sea=False, ends_km=3): break
    rivers = sum(1 for i in range(1, len(tr)) if G.river[tr[i]] and not G.river[tr[i - 1]])
    climb = float(np.sum(np.clip(np.diff([G.dem[rc] for rc in tr]), 0, None)))
    return {'line': line, 'km': length(line), 'zoom': G.z, 'cell_km': round(G.res_km, 2), 'rivers_crossed': rivers, 'climb_m': round(climb)}, None


def sea_path(a, b, recon, sea):
    """From berth to berth along the coast over the reconstruction's sea."""
    ba = a if sea.at_sea(a) else sea.berth(a, BERTH_KM * 1000); bb = b if sea.at_sea(b) else sea.berth(b, BERTH_KM * 1000)
    if ba is None or bb is None: return None, 'no berth over the water near an end'
    L = km(ba, bb); m = max(25.0, 0.4 * L); lat = (a[1] + b[1]) / 2
    box = [min(ba[0], bb[0]) - m / kx(lat), min(ba[1], bb[1]) - m / 110.9, max(ba[0], bb[0]) + m / kx(lat), max(ba[1], bb[1]) + m / 110.9]
    G = Grid(box, recon, need_dem=False)
    from scipy.ndimage import distance_transform_edt
    off = distance_transform_edt(G.sea) * G.res_km         # km from the nearest land cell
    cost = np.ones(G.shape); cost[off < COAST_CLEAR_KM] = COAST_CLEAR_COST; cost[off > FAR_OUT_KM] = FAR_OUT_COST; cost[off > DEEP_OUT_KM] = DEEP_OUT_COST; cost[~G.sea] = 1e9
    ar, br = G.cell(ba), G.cell(bb)
    ar = ar if G.sea[ar] else G.nearest(ar, True); br = br if G.sea[br] else G.nearest(br, True)
    if ar is None or br is None: return None, 'no sea cell near a berth'
    tr = least_cost(G, cost, ar, br)
    if tr is None: return None, 'the two berths are not joined by water'
    raw = [ba] + [G.ll(rc) for rc in tr][1:-1] + [bb]
    for tol in (max(1.0, G.res_km * 2), G.res_km, G.res_km * 0.4):
        mid = simplify(raw, tol)
        line = ([a] if km(a, ba) > 0.1 else []) + mid + ([b] if km(b, bb) > 0.1 else [])
        if not crosses(mid, sea, want_sea=True, ends_km=0, tol_km=1.5): break
    return {'line': line, 'km': length(mid), 'cell_km': round(G.res_km, 2), 'zoom': G.z, 'berths': [ba, bb]}, None


def crosses(line, sea, want_sea, ends_km=3.0, tol_km=1.5):
    """The first sample of the line on the wrong element more than tol_km from the coast (and, if ends_km, more than ends_km from both ends)."""
    for q in samples(line, 0.5):
        if ends_km and min(km(q, line[0]), km(q, line[-1])) <= ends_km: continue
        if sea.at_sea(q) != want_sea and sea.to_coast(q, within=tol_km * 2000) > tol_km * 1000: return q
    return None


def max_offshore(line, sea):
    return max((sea.to_coast(q, within=200000) / 1000 for q in samples(line, 4.0) if sea.at_sea(q)), default=0.0)


# ---- one route ---------------------------------------------------------------------------------------------------------------------------
def pts(s):
    out = []
    for q in str(s or '').split(';'):
        q = q.strip()
        if q: la, lo = [float(v) for v in q.split(',')]; out.append([lo, la])
    return out


def fmt(line): return '; '.join('%.5f, %.5f' % (p[1], p[0]) for p in line)


def infer(r, P, recon, segs, ctl=None):
    """The proposal for one Routes row r (a dict), from its Positions P."""
    rid, kind = r['route_id'], (r.get('kind') or '').strip()
    fa, fb = P.get(r['from_pos_id']), P.get(r['to_pos_id'])
    old = pts(r.get('waypoints (lat, lon; ...)'))
    base = {'route_id': rid, 'kind': kind, 'old_points': len(old), 'old_km': round(length(old), 1) if len(old) > 1 else None}
    if not fa or not fb or fa.get('lat') is None or fb.get('lat') is None:
        return dict(base, method='keep', basis='a place of the leg has no point', line=old)
    a, b = [float(fa['lon']), float(fa['lat'])], [float(fb['lon']), float(fb['lat'])]
    if old and len(old) >= 2: a, b = old[0], old[-1]               # the row's own ends, as drawn
    sea = recon.sea((a[1] + b[1]) / 2); L = km(a, b)
    prec = max(float(fa.get('coord_precision_m') or 0), float(fb.get('coord_precision_m') or 0)) / 1000
    notes = r.get('notes') or ''
    if kind in ('strait', 'river', 'lake'):
        return dict(base, method='keep', basis='kind %s: on the water\'s own line (R-1, SR-53)' % kind, line=old)
    if r.get('along_recon') or notes.startswith('Along the sea lane'):
        return dict(base, method='keep', basis='follows a traced line of the map (Session 2\'s sea lanes, from Polybius)', line=old)
    if (r.get('route_method') or '') == 'source':
        return dict(base, method='keep', basis=r.get('route_basis') or 'a source gives the course', line=old)
    if L < max(1.0, prec):
        return dict(base, method='straight', basis='straight: the leg (%.1f km) is shorter than the places\' own precision (%.0f km)' % (L, prec), line=[a, b], km=round(L, 1))
    if kind == 'land':
        corr = max(ROAD_CORRIDOR_KM, L * ROAD_CORRIDOR_SHARE)
        avoid = [t for t in (ctl(r, fa) if ctl else []) if km(t[0], a) > AVOID_KM and km(t[0], b) > AVOID_KM and seg_dist_km(t[0], a, b) <= corr]
        def clear(line):   # the towns of the other side the drawn line passes within 15 km of, and so had to keep clear of
            dist = {}
            for t, n in avoid:
                d = min(seg_dist_km(t, p, q) for p, q in zip(line, line[1:]))
                if d < 15: dist[n] = min(d, dist.get(n, 1e9))
            if not dist: return ''
            if min(dist.values()) >= AVOID_KM - 0.05:
                return '; keeps %d km clear of %s, held by the other side then' % (AVOID_KM, ', '.join(sorted(dist)))
            # R-12's audit: the road's own points are tested but the join from a leg's end to the road is not, so say what the line really does
            return '; passes %s, held by the other side then (the %d km limit is on the road, not on the join to the leg\'s ends)' % (
                ', '.join('%s at %.1f km' % (n, d) for n, d in sorted(dist.items(), key=lambda x: x[1])), AVOID_KM)
        rp, why_r = road_path(a, b, prec, segs, sea, avoid)
        if rp:
            names = '; '.join('%s (%s, %s)' % (n, (t or '').replace(' Road', '').lower(), bib) for n, t, bib in rp['roads'])
            cert = ', '.join('%s %.0f km' % (k.lower(), v) for k, v in sorted(rp['certainty_km'].items()))
            return dict(base, method='road', line=rp['line'], km=round(rp['km'], 1), roads=rp['roads'], certainty_km=rp['certainty_km'],
                        basis='along the roads Itiner-e draws for about 150 CE (S198): %s; %s. No road of these years is dated: the likely line, not a source\'s%s' % (names, cert, clear(rp['line'])))
        cp, why_c = relief_path(a, b, recon, sea, avoid)
        if cp:
            return dict(base, method='relief', line=cp['line'], km=round(cp['km'], 1), detail={k: cp[k] for k in ('zoom', 'cell_km', 'rivers_crossed', 'climb_m')},
                        basis='lowest-cost path over today\'s relief (walking time by slope, rivers as friction, the sea and the drawn lakes barriers; %.2f km cells): no road known (%s)%s' % (cp['cell_km'], why_r, clear(cp['line'])))
        return dict(base, method='straight', line=[a, b], km=round(L, 1), basis='straight: no road (%s) and no path over the relief (%s)' % (why_r, why_c))
    if kind == 'sea':
        sp, why = sea_path(a, b, recon, sea)
        if sp:
            far = max_offshore(sp['line'], sea)
            if far > OPEN_SEA_KM:
                return dict(base, method='open-sea', line=sp['line'], km=round(sp['km'], 1), detail={'cell_km': sp['cell_km'], 'offshore_km': round(far)},
                            basis='an open-sea crossing: along the coast where it can, then straight over open water (up to %.0f km from land) where that is much the shorter way (%.2f km cells); no source gives the course' % (far, sp['cell_km']))
            return dict(base, method='coast', line=sp['line'], km=round(sp['km'], 1), detail={'cell_km': sp['cell_km'], 'zoom': sp['zoom']},
                        basis='along the coast from berth to berth over the reconstruction\'s sea, round the capes (%.2f km cells); no source gives the course' % sp['cell_km'])
        if crosses([a, b], sea, want_sea=True, ends_km=3.0) is None:
            return dict(base, method='open-sea', line=[a, b], km=round(L, 1), basis='straight over open water (no way along the coast: %s); no source gives the course' % why)
        return dict(base, method='straight', line=[a, b], km=round(L, 1), basis='straight: no way along the coast (%s)' % why)
    return dict(base, method='keep', basis='kind %r is not one the method handles' % kind, line=old)


# ---- the workbook ----------------------------------------------------------------------------------------------------------------------
def load():
    import openpyxl
    wb = openpyxl.load_workbook(WB, read_only=True)
    def rows(name):
        it = wb[name].iter_rows(values_only=True); H = next(it)
        return [dict(zip(H, r)) for r in it if r and r[0]]
    return rows('Routes'), {p['pos_id']: p for p in rows('Positions')}, control(rows)


def ymd(t):
    m = re.match(r'(-?\d+)-(\d+)-(\d+)', str(t or '')); return tuple(int(v) for v in m.groups()) if m else None


def control(rows):
    """A function: for a Routes row and its first Positions row, the towns ([lon, lat], name) that a side other than the force's own holds on
    the day the leg sets out, from the Control rows of the playback the route's campaign plays in."""
    side = {u['unit_id']: re.sub(r'^PUN-', '', u.get('side_id') or '') for u in rows('Units')}   # Units say PUN-ROM, Control says ROM
    pbs = {}
    for p in rows('Playbacks'): pbs.setdefault(p.get('campaign_id'), set()).add(p['playback_id'])
    places = {c['cplace_id']: c for c in rows('Control places')}
    hist = {}
    for c in rows('Control'):
        pl = places.get(c['cplace_id'])
        if pl and pl.get('lat') is not None and ymd(c['from']): hist.setdefault(c['cplace_id'], []).append((ymd(c['from']), c['held_by']))
    def ctl(r, fa):
        me, day, out = side.get(r.get('unit_id')), ymd(fa.get('start_earliest')), []
        if not me or not day: return out
        for cid, h in hist.items():
            pl = places[cid]
            if pl['playback_id'] not in pbs.get(r.get('campaign_id'), ()): continue
            now = [who for d, who in sorted(h) if d <= day]
            if now and now[-1] not in (me, 'none', None): out.append(([float(pl['lon']), float(pl['lat'])], pl['name']))
        return out
    return ctl


def write(props):
    """Writes each proposal's waypoints, route_method and route_basis on its Routes row (the two columns are added at the end if missing),
    and one line in notes (an earlier R-4 line is replaced, so a second run changes nothing)."""
    import openpyxl
    wb = openpyxl.load_workbook(WB); ws = wb['Routes']; C = {c.value: i + 1 for i, c in enumerate(ws[1])}
    for col in ('route_method', 'route_basis'):
        if col not in C: C[col] = ws.max_column + 1; ws.cell(1, C[col], col)
    at = {ws.cell(i, 1).value: i for i in range(2, ws.max_row + 1)}; n = 0
    for p in props:
        i = at[p['route_id']]
        if p['method'] != 'keep': ws.cell(i, C['waypoints (lat, lon; ...)'], fmt(p['line']))
        ws.cell(i, C['route_method'], 'source' if p['method'] == 'keep' and 'source' in p['basis'] else p['method'])
        ws.cell(i, C['route_basis'], p['basis'])
        note = re.sub(r'\s*R-4 \([^)]*\): .*$', '', ws.cell(i, C['notes']).value or '')
        ws.cell(i, C['notes'], (note + ' ' if note else '') + '%s: %s (%s).' % (TAG, p['method'], p['basis']))
        ws.cell(i, C['confidence'], 'low') if p['method'] != 'keep' else None
        n += 1
    wb.save(WB); return n


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--routes', default=''); ap.add_argument('--campaigns', default=''); ap.add_argument('--kinds', default='land,sea,strait,river,lake')
    ap.add_argument('--out', default=''); ap.add_argument('--write', action='store_true')
    ap.add_argument('--skip-battles', action='store_true', help='leave rows of a battle (battle_id set) alone: hand-drawn squadron courses')
    o = ap.parse_args()
    R, P, ctl = load(); want_r = set(filter(None, o.routes.split(','))); want_c = set(filter(None, o.campaigns.split(','))); kinds = set(o.kinds.split(','))
    sel = [r for r in R if (r['route_id'] in want_r or r.get('campaign_id') in want_c) and (r.get('kind') or '') in kinds
           and not (o.skip_battles and r.get('battle_id'))]
    recon = Recon(); segs = itinere(); props = []
    for r in sel:
        p = infer(r, P, recon, segs, ctl); p['line'] = [[round(q[0], 5), round(q[1], 5)] for q in p['line']]; props.append(p)
        print('%-22s %-6s %-9s %3s -> %3s pts  %6s -> %6s km  %s' % (p['route_id'], p['kind'], p['method'], p['old_points'], len(p['line']), p['old_km'], p.get('km'), p['basis'][:150]))
    if o.out: json.dump({'written': TODAY, 'method': 'pipeline/route_infer.py', 'routes': props}, open(o.out, 'w'), indent=1)
    if o.write: print('wrote %d Routes rows' % write(props))


if __name__ == '__main__':
    main()
