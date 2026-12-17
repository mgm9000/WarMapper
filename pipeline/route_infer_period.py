"""Routes that follow period roads (Fix 15 of Morgan's fifth review of the Greene chapter, 15 Dec 2026: "Routes follow straight lines instead
of inferred roads. Routes should follow inferred roads not straight lines whenever possible"). It is SR-56's method (pipeline/route_infer.py,
approved by Morgan for the Punic Wars on 4 Dec 2026) with the period map's own traced roads in place of Itiner-e's Roman ones.
Deterministic and safe to run any number of times. A dry run unless --write is given.

  python3 pipeline/route_infer_period.py --playback greene-carolina-campaign --out proposal.json            # every move of the page
  python3 pipeline/route_infer_period.py --playback greene-carolina-campaign --legs 1,3 --out sample.json   # the moves that set out in legs 1 and 3
  python3 pipeline/route_infer_period.py --playback greene-carolina-campaign --write                        # writes the Routes rows (only once Morgan
                                                                                                            # has approved the method on the sample)

THE METHOD, for a march between two rows of one symbol, in the order it is tried. Every route it draws is `inferred`, `low`; its basis is
written out in words. A place the rows name on the way (VIA below: a ford, a ferry, a town) stays a waypoint: the method is run between
waypoints, never in place of them.

  1. ROAD. Along the roads traced from the period map (the reconstruction's features of kind `road`: for the Carolinas, Mouzon's map of
     1775, S135), joined into one network where an end of one meets another within 1 km. Each place joins a road point within its own
     precision (at least 4 km, at most 8 km: the roads are themselves placed to 3-5 km), the one that makes the whole way shortest (ground
     off the road counting 1.3 times), so the line does not run past a place and come back. The shortest way through the network is
     used if it is no more than 1.45 times the straight line plus 8 km. A road is the likely line of a march, not a source for it.
  2. INFERRED ROAD. Else the lowest-cost path over today's ground (the Terrain Tiles the map's relief is shaded from; walking time by
     Tobler's rule taken both ways), with what the period map draws laid on it:
       - low ground costs more: a cell lying below the mean height of the ground 1.5 km around it (a creek bottom) costs up to four times
         as much, in step with how far below it lies (12 m: twice). The Carolina Piedmont is rolling ground with no passes to find, and its
         old roads kept to the ridges between the creeks and crossed a creek where its valley was narrow; without this rule the line over
         such ground is all but straight;
       - ground along a traced road is cheaper (x 0.5), so the line takes a road of the map where one lies on its way and leaves it where
         it does not;
       - a main river of the map (drawn 80 m wide or more: the Broad, Catawba, Yadkin, Dan, Haw, Deep and the like) costs about 6 km of
         marching to cross, except at the two ends of the leg, at a waypoint, and where a traced road crosses it (a ford or ferry of the
         map). So a march crosses a main river once, where it must, and does not wander from bank to bank;
       - a smaller traced stream costs three times its ground (SR-56);
       - today's reservoirs (ground with no slope on the elevation, in pieces of a square kilometre or more: Lake Norman, High Rock Lake
         and others, where the fords of 1781 lie drowned) cost 2.5 times, so the line does not run down a lake that was a valley;
       - a town the other side holds on the day the march sets out is kept clear of by 4 km (the page's Control rows), the leg's own
         places excepted (SR-56);
       - the sea is a barrier.
  3. STRAIGHT. Else, or where the leg is shorter than the two places' own precision, a straight line, with that reason recorded.

Added on 16 Dec 2026 (Fix 15b), when a dry run on greene-sc-1781 drew lines its own rows contradict. The 28 routes of the campaign come out
the same, to the last digit, with and without these:
  - a traced road is used only if more of the way lies on it than off it (else step 2);
  - the limit on a detour (1.45 times the straight line plus 8 km) holds for the inferred road too: past it, the road is drawn again with
    no discount for traced roads;
  - where a row or its source names a crossing, or the bank a force kept to, the river is a barrier everywhere else (RULES below).

Kept as they are: a move that already has a Routes row (a traced road named in `along_recon`, or waypoints on record).
"""
import argparse, json, math, os, re, sys

import networkx as nx
import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import route_infer as ri
from route_infer import km, kx, length, seg_dist_km, simplify, merc

TODAY = '15 Dec 2026'
TAG = 'Fix 15 (%s)' % TODAY

# the thresholds (the docstring says what each is)
ROAD_JOIN_KM = 1.0
ROAD_SNAP_KM = (4.0, 8.0)
ROAD_DETOUR = (1.45, 8.0)
ROAD_STEP_KM = 0.4            # the traced roads are given a point at least this often, so a place can join one between its vertices
ROAD_COST = 0.5
MAIN_RIVER_M = 80             # a stream the map draws this wide or wider is a main river
FORD_KM = 6.0                 # what crossing a main river away from a known crossing costs, in km of marching
FORD_FREE_KM = 2.5            # no such cost this close to an end of the leg or a waypoint
STREAM_FRICTION = 3.0
LAKE_COST = 2.5
AVOID_KM, AVOID_COST = 4.0, 25.0
VALLEY_KM, VALLEY_M, VALLEY_MAX = 1.5, 12.0, 3.0   # low ground: the radius it is judged over, the depth that doubles the cost, the most it adds

# Places the rows or their sources name on the way: {(from step, to step): [(name, [lon, lat], basis)]}. Each point is a place the page
# already holds (a Positions row's own point); none is placed here.
VIA = {
    ('GC-GR-02', 'GC-GR-03'): [("Ramsour's Mill", [-81.261, 35.4782],
        "Skinner's Map 4 (S144) draws Morgan east past Ramsour's Mill; NPS (S173) calls it the Lincoln road. The point is row GC-CW-02's")],
    ('GS-GR-01', 'GS-GR-02'): [("the head of Lynches Creek", None, "Johnson, S182 p. 44: about 130 miles by Anson County and the heads of Lynch's Creek. The point is the upper end of the creek as sc-1775 traces it")],
    ('GS-RW-06', 'GS-RW-07'): [("Orangeburg", [-80.87222, 33.50333], "McCrady, S132 p. 297: by Orangeburg and the Little Saluda. The point is row GS-RW-11's")],
    ('GL-CW-04', 'GL-CW-05'): [("the Nation Ford road", [-80.91339, 35.15324], "the army set out by the road to the old Nation Ford and drew together on it about seven miles from Charlotte (S270, from Graham). The point is seven miles down that road as sc-1775 traces it"),
                               ("Land's Ford", [-80.87861, 34.78861], "over the Catawba there on 21 Oct (S270). The point is row SC-M4-US-01's")],
}


# ---- what the period map draws ----------------------------------------------------------------------------------------------------------
class Period:
    def __init__(self, recon_file):
        d = json.load(open(recon_file)); self.roads, self.main, self.minor = [], [], []
        for f in d['features']:
            p, g = f['properties'], f['geometry']
            if not g or g['type'] not in ('LineString', 'MultiLineString'): continue
            lines = [g['coordinates']] if g['type'] == 'LineString' else g['coordinates']
            for l in lines:
                l = [[float(q[0]), float(q[1])] for q in l]
                if p.get('kind') == 'road': self.roads.append({'id': p['id'], 'name': p.get('name') or p['id'], 'source': p.get('source_id'), 'll': dense(l, ROAD_STEP_KM)})
                elif p.get('kind') == 'stream':
                    (self.main if float(p.get('width_m') or 0) >= MAIN_RIVER_M else self.minor).append({'id': p['id'], 'name': p.get('desc') or p['id'], 'll': l})
        self.G, self.V, self.owner = self._network()

    def _network(self):
        G = nx.Graph(); V = []; owner = []; ends = []
        for i, r in enumerate(self.roads):
            prev = None
            for k, q in enumerate(r['ll']):
                n = len(V); V.append(q); owner.append(i)
                if prev is not None: G.add_edge(prev, n, w=km(V[prev], q), s=i)
                if k in (0, len(r['ll']) - 1): ends.append(n)
                prev = n
        for n in ends:                                   # an end of a road meets the nearest point of another within ROAD_JOIN_KM
            best = min(((km(V[n], V[j]), j) for j in range(len(V)) if owner[j] != owner[n]), default=None)
            if best and best[0] <= ROAD_JOIN_KM: G.add_edge(n, best[1], w=best[0], s=None)
        return G, V, owner


def dense(line, step):
    out = [line[0]]
    for a, b in zip(line, line[1:]):
        n = max(1, int(math.ceil(km(a, b) / step)))
        out += [[a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n] for i in range(1, n + 1)]
    return out


def road_path(P, a, b, prec_km, avoid=()):
    """The shortest way along the traced roads between a and b, or (None, reason)."""
    L = km(a, b); bad = {n for n in P.G.nodes if any(km(P.V[n], t) < AVOID_KM for t, _ in avoid)}
    G = P.G.subgraph([n for n in P.G.nodes if n not in bad]) if bad else P.G
    snap = min(ROAD_SNAP_KM[1], max(ROAD_SNAP_KM[0], prec_km * 1.5))
    OFF = 1.3                                             # ground off the traced road counts this much longer than road, so a march keeps to the road while it can
    ja = [(km(a, P.V[n]), n) for n in G.nodes if km(a, P.V[n]) <= snap]; jb = [(km(b, P.V[n]), n) for n in G.nodes if km(b, P.V[n]) <= snap]
    if not ja or not jb:
        q = a if not ja else b; far = min((km(q, P.V[n]) for n in G.nodes), default=1e9)
        return None, 'the nearest traced road is %.1f km from %s (more than %.0f km)' % (far, 'the start' if not ja else 'the end', snap)
    H = nx.Graph(G); H.add_weighted_edges_from([('a', n, d * OFF) for d, n in ja] + [('b', n, d * OFF) for d, n in jb], weight='w')   # each place joins the road where the whole way is shortest
    try: path = nx.shortest_path(H, 'a', 'b', weight='w')[1:-1]
    except nx.NetworkXNoPath: return None, 'the traced roads near the two places do not join up'
    da, db = km(a, P.V[path[0]]), km(b, P.V[path[-1]])
    used = []; kmr = 0.0
    for u, v in zip(path, path[1:]):
        e = G[u][v]; kmr += e['w']
        if e['s'] is not None:
            if not used or used[-1][0] != e['s']: used.append([e['s'], 0.0])
            used[-1][1] += e['w']
    total = kmr + da + db
    if kmr < 1.0: return None, 'the two places join the traced road at the same point'
    if da + db > kmr: return None, 'more of the way lies off the traced road (%.0f km) than on it (%.0f km)' % (da + db, kmr)
    if total > ROAD_DETOUR[0] * L + ROAD_DETOUR[1]: return None, 'the traced road is %.0f km against %.0f km straight (a detour)' % (total, L)
    line = [a] + simplify([P.V[n] for n in path], 0.15) + [b]
    return {'line': line, 'km': total, 'roads': [(P.roads[i]['id'], P.roads[i]['name'], round(k, 1)) for i, k in used if k >= 1.0], 'stubs_km': (round(da, 1), round(db, 1))}, None


# ---- the inferred road: the ground, with the period map's roads and rivers on it ------------------------------------------------------
class Ground:
    """Elevation and the period map's lines on a grid of Web-Mercator pixels covering box [w, s, e, n]."""
    def __init__(self, box, recon, P):
        self.g = g = ri.Grid(box, recon); H, W = g.shape; self.res = g.res_km
        px = lambda line: [tuple(np.subtract(merc(p[0], p[1], g.z), (g.x0, g.y0))) for p in line]
        def raster(lines, width):
            img = Image.new('L', (W, H), 0); dr = ImageDraw.Draw(img)
            for l in lines:
                if any(box[0] <= p[0] <= box[2] and box[1] <= p[1] <= box[3] for p in l['ll']): dr.line(px(l['ll']), fill=1, width=width)
            return np.asarray(img, dtype=bool)
        self.road = raster(P.roads, 3); self.main = raster(P.main, 4); self.minor = raster(P.minor, 3)
        self.lake = standing_water(box, recon, g) & ~g.sea

    def cost(self, free, avoid, road_cost=None):
        g = self.g; gy, gx = np.gradient(g.dem, self.res * 1000); s = np.hypot(gx, gy)
        c = ri.tobler(0) / ((ri.tobler(s) + ri.tobler(-s)) / 2); c[s > 0.6] *= 20
        from scipy import ndimage
        below = ndimage.uniform_filter(g.dem, size=2 * int(VALLEY_KM / self.res) + 1, mode='nearest') - g.dem      # how far a cell lies below the ground around it
        c *= 1 + np.clip(below / VALLEY_M, 0, VALLEY_MAX)
        c[self.lake] *= LAKE_COST
        c[self.minor & ~self.road] *= STREAM_FRICTION
        ford = np.zeros(g.shape, bool); H, W = g.shape; rad = int(FORD_FREE_KM / self.res) + 1
        for p in free:
            r0, c0 = g.cell(p); yy, xx = np.ogrid[max(0, r0 - rad):min(H, r0 + rad + 1), max(0, c0 - rad):min(W, c0 + rad + 1)]
            if yy.size and xx.size: ford[max(0, r0 - rad):min(H, r0 + rad + 1), max(0, c0 - rad):min(W, c0 + rad + 1)] |= (yy - r0) ** 2 + (xx - c0) ** 2 <= rad * rad
        self.paid = self.main & ~self.road & ~ford              # a main river away from a known crossing
        c[self.paid] *= FORD_KM / (4 * self.res)
        c[self.road] *= ROAD_COST if road_cost is None else road_cost
        for t, _ in avoid:
            r0, c0 = g.cell(t); rad = int(AVOID_KM / self.res) + 1
            yy, xx = np.ogrid[max(0, r0 - rad):min(H, r0 + rad + 1), max(0, c0 - rad):min(W, c0 + rad + 1)]
            if yy.size and xx.size: c[max(0, r0 - rad):min(H, r0 + rad + 1), max(0, c0 - rad):min(W, c0 + rad + 1)][(yy - r0) ** 2 + (xx - c0) ** 2 <= rad * rad] *= AVOID_COST
        c[g.sea] = 1e9
        return c


def standing_water(box, recon, g):
    """Today's standing water on grid g: ground with no slope to speak of (under 0.5 %) in pieces of a square kilometre or more, read on the
    finest tiles the method uses (zoom 11, about 60 m: a coarser tile rounds heights to the metre and loses a reservoir's narrow arms)."""
    from scipy import ndimage
    Z = 11; f = 2 ** (Z - g.z)
    if f == 1: h = g
    else:
        keep = ri.MAX_GRID; ri.MAX_GRID = 10 ** 6
        try: h = ri.Grid(box, recon)
        finally: ri.MAX_GRID = keep
    gy, gx = np.gradient(h.dem, h.res_km * 1000); flat = ndimage.binary_opening(np.hypot(gx, gy) < 0.005, iterations=1)
    lab, n = ndimage.label(flat)
    if not n: return np.zeros(g.shape, bool)
    size = ndimage.sum(flat, lab, range(1, n + 1)); ok = np.zeros(n + 1, bool); ok[1:] = size * h.res_km ** 2 >= 1.0
    m = ndimage.binary_dilation(ok[lab], iterations=1)
    if f == 1: return m
    H, W = g.shape; out = np.zeros((H, W), bool); rr, cc = np.indices((H, W))
    for i in range(f):
        for j in range(f):
            r = (rr + g.y0) * f + i - h.y0; c = (cc + g.x0) * f + j - h.x0; ok2 = (r >= 0) & (r < h.shape[0]) & (c >= 0) & (c < h.shape[1])
            out[ok2] |= m[r[ok2], c[ok2]]
    return out


# What a source says of the way, for a move whose line would otherwise contradict it. `cross`: (river id, where it may be crossed), the river
# being a barrier everywhere else: None = nowhere; ('start', km) = within so far of the place set out from; ('north of', lat) = above that line;
# ('at', point, km) = within so far of a place.
SOUTH = {'why': 'Johnson: down the south bank (S182 p. 217), so the line does not cross the Santee', 'cross': [('SC75-RIV-SANTEE', None)]}
RULES = {
    ('GS-GR-11', 'GS-GR-11B'): SOUTH, ('GS-GR-11B', 'GS-GR-12'): SOUTH, ('GS-GR-12', 'GS-GR-13'): SOUTH, ('GS-GR-13', 'GS-GR-14'): SOUTH, ('GS-MA-06', 'GS-MA-07'): SOUTH,
    ('GL-CW-04', 'GL-CW-05'): {'why': "Over the Catawba at Land's Ford (S270), so nowhere else", 'cross': [('SC75-RIV-CATAWBA-1', ('at', [-80.87861, 34.78861], 3.0))]},
    ('GS-GR-07', 'GS-GR-08'): {'why': 'GSE29: he recrossed the Congaree on the night of 13 Jul (S132), so not the Santee', 'cross': [('SC75-RIV-SANTEE', None)]},
    ('GS-GR-09', 'GS-GR-10'): {'why': 'S182 pp. 216-217: up the Wateree to cross at Camden, the swamps below being flooded', 'cross': [('SC75-RIV-WATEREE', ('start', 6.0)), ('SC75-RIV-SANTEE', None)]},
    ('GS-LE-02', 'GS-LE-03'): {'why': 'Fort Motte and Fort Granby both stood on the south and west bank of the Congaree (rows GS-LE-02, GS-GR-04), so the line does not cross it', 'cross': [('SC75-RIV-CONGAREE', ('end', 2.5))]},
    ('GS-GR-01', 'GS-GR-02'): {'why': 'The march was about 130 miles (S182 p. 44), so no way round by a traced road is taken', 'cross': [('NC75-RIV-YADKIN', None)], 'road_cost': 1.0},
    ('GS-GR-05', 'GS-GR-06'): {'why': 'GSE23, S132 p. 301: over the Saluda, the Enoree, the Tyger and then the Broad', 'cross': [('SC75-RIV-BROAD', ('north of', 34.515))]},
}


def bar(T, P, cost, rules, a, b):
    g = T.g; H, W = g.shape; rr, cc = np.indices((H, W))
    for rid, where in rules:
        img = Image.new('L', (W, H), 0); dr = ImageDraw.Draw(img)
        for l in P.main + P.minor:
            if l['id'] == rid: dr.line([tuple(np.subtract(merc(p[0], p[1], g.z), (g.x0, g.y0))) for p in l['ll']], fill=1, width=4)
        m = np.asarray(img, bool)
        if where and where[0] == 'start': r0, c0 = g.cell(a); m = m & ((rr - r0) ** 2 + (cc - c0) ** 2 > (where[1] / T.res) ** 2)
        if where and where[0] == 'end': r0, c0 = g.cell(b); m = m & ((rr - r0) ** 2 + (cc - c0) ** 2 > (where[1] / T.res) ** 2)
        if where and where[0] == 'at': r0, c0 = g.cell(where[1]); m = m & ((rr - r0) ** 2 + (cc - c0) ** 2 > (where[2] / T.res) ** 2)
        if where and where[0] == 'north of': m = m & (rr > g.cell([a[0], where[1]])[0])
        cost[m] = 1e9


def nearest_name(lines, p):
    best = (1e9, None)
    for l in lines:
        d = min(seg_dist_km(p, u, v) for u, v in zip(l['ll'], l['ll'][1:]))
        if d < best[0]: best = (d, l)
    return best


def ground_path(P, recon, a, b, avoid=(), rule=None, road_cost=None):
    L = km(a, b); m = max(20.0, 0.3 * L); lat = (a[1] + b[1]) / 2
    box = [min(a[0], b[0]) - m / kx(lat), min(a[1], b[1]) - m / 110.9, max(a[0], b[0]) + m / kx(lat), max(a[1], b[1]) + m / 110.9]
    T = Ground(box, recon, P); g = T.g; cost = T.cost([a, b], avoid, road_cost)
    if rule: bar(T, P, cost, rule.get('cross', []), a, b)
    ar, br = g.cell(a), g.cell(b)
    ar = ar if not g.sea[ar] else g.nearest(ar, False); br = br if not g.sea[br] else g.nearest(br, False)
    if ar is None or br is None: return None, 'no land cell near an end'
    for rc in (ar, br): cost[rc] = min(cost[rc], 1.0)
    tr = least_cost(cost, ar, br)
    if tr is None: return None, 'no path over land between the two places'
    tr = fill(tr); raw = [g.ll(rc) for rc in tr]
    line = [a] + smooth(simplify(raw, max(0.2, T.res * 1.6)))[1:-1] + [b]
    on = np.array([T.road[rc] for rc in tr]); road_km = 0.0; roads = {}
    for i in range(1, len(tr)):
        if on[i] and on[i - 1]:
            d = km(raw[i - 1], raw[i]); road_km += d; r = nearest_name(P.roads, raw[i])[1]; roads[r['id']] = roads.get(r['id'], 0) + d
    cross = []                                              # where it crosses a main river
    for i in range(1, len(tr)):
        if T.main[tr[i]] and not T.main[tr[i - 1]]:
            nm = nearest_name(P.main, raw[i])[1]['name']; where = 'at the start' if km(raw[i], a) <= FORD_FREE_KM else 'at the end' if km(raw[i], b) <= FORD_FREE_KM else \
                'on a traced road' if T.road[tr[i]] else 'not at a known crossing'
            if not cross or cross[-1][0] != nm or km(cross[-1][1], raw[i]) > 3: cross.append((nm, [round(raw[i][0], 3), round(raw[i][1], 3)], where))
    lake_km = sum(km(raw[i - 1], raw[i]) for i in range(1, len(tr)) if T.lake[tr[i]])
    climb = float(np.sum(np.clip(np.diff([g.dem[rc] for rc in tr]), 0, None)))
    name = {r['id']: r['name'] for r in P.roads}
    return {'line': line, 'km': length(line), 'cell_km': round(T.res, 2), 'zoom': g.z, 'road_km': round(road_km, 1),
            'roads': [(i, name[i], round(k, 1)) for i, k in sorted(roads.items(), key=lambda x: -x[1]) if k >= 2.0],
            'crossings': cross, 'lake_km': round(lake_km, 1), 'climb_m': round(climb)}, None


def least_cost(cost, a_rc, b_rc, slack=1.10):
    """The lowest-cost path with sixteen directions of step. A grid path with eight directions runs along the grid's own rows, columns and
    diagonals over even ground (a long diagonal, then a long level stretch), which is the grid's line and not the ground's. So: the cost
    from each end with eight directions (skimage) marks the corridor every near-best path lies in (cells whose two costs add to no more
    than `slack` times the best); inside it the path is found again (scipy) with the eight knight's moves added, each costing its length
    times the mean of the four cells it passes, so it cannot step over a river's line."""
    from skimage.graph import MCP_Geometric
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import dijkstra
    ca, _ = MCP_Geometric(cost, fully_connected=True).find_costs([a_rc]); cb, _ = MCP_Geometric(cost, fully_connected=True).find_costs([b_rc])
    best = ca[b_rc]
    if not np.isfinite(best) or best >= 1e8: return None
    mask = (ca + cb) <= best * slack + 1e-9; H, W = cost.shape; n = int(mask.sum()); idx = np.full((H, W), -1, dtype=np.int64); idx[mask] = np.arange(n)
    rows, cols, wts = [], [], []
    def sl(d, n_): return (slice(max(0, -d), n_ - max(0, d)), slice(max(0, d), n_ - max(0, -d)))          # source and target slices for a shift d
    for di, dj in ((0, 1), (1, 0), (1, 1), (1, -1), (1, 2), (2, 1), (1, -2), (2, -1)):
        (si, ti), (sj, tj) = sl(di, H), sl(dj, W)
        ok = mask[si, sj] & mask[ti, tj]; d = math.hypot(di, dj); c = cost[si, sj] + cost[ti, tj]
        if max(abs(di), abs(dj)) == 2:                     # a knight's move: the two cells it passes between count too
            m1 = (di // 2 if abs(di) == 2 else 0, dj // 2 if abs(dj) == 2 else 0); m2 = (di - m1[0], dj - m1[1])
            for mi, mj in (m1, m2):
                (s2, t2), (s3, t3) = sl(mi, H), sl(mj, W); part = np.full(cost.shape, 1e9); part[s2, s3] = cost[t2, t3]; c = c + part[si, sj]
            c = c / 4
        else: c = c / 2
        rows.append(idx[si, sj][ok]); cols.append(idx[ti, tj][ok]); wts.append((c * d)[ok])
    g = coo_matrix((np.concatenate(wts), (np.concatenate(rows), np.concatenate(cols))), shape=(n, n)).tocsr()
    dist, pred = dijkstra(g, directed=False, indices=int(idx[a_rc]), return_predecessors=True)
    k = int(idx[b_rc])
    if not np.isfinite(dist[k]): return None
    cells = np.argwhere(mask); out = []
    while k >= 0: out.append(tuple(int(v) for v in cells[k])); k = int(pred[k])
    return out[::-1]


def fill(tr):
    """The cells of a path, with the cell a knight's move passes put in, so that what the path crosses can be counted."""
    out = [tr[0]]
    for (r0, c0), (r1, c1) in zip(tr, tr[1:]):
        if max(abs(r1 - r0), abs(c1 - c0)) == 2: out.append((r0 + (r1 - r0) // 2 if abs(r1 - r0) == 2 else r0, c0 + (c1 - c0) // 2 if abs(c1 - c0) == 2 else c0))
        out.append((r1, c1))
    return out


def smooth(pts, rounds=1):
    """Chaikin's corner cutting, once: the grid's staircase becomes a line a road could follow. The ends stay."""
    for _ in range(rounds):
        out = [pts[0]]
        for a, b in zip(pts, pts[1:]):
            out += [[a[0] * 0.75 + b[0] * 0.25, a[1] * 0.75 + b[1] * 0.25], [a[0] * 0.25 + b[0] * 0.75, a[1] * 0.25 + b[1] * 0.75]]
        pts = out + [pts[-1]]
    return pts


def one(P, recon, a, b, prec, avoid, rule=None):
    """One stretch between two waypoints: (method, line, km, words, detail)."""
    L = km(a, b)
    if L < max(1.0, prec):
        return 'straight', [a, b], L, 'straight: the stretch (%.1f km) is shorter than the places\' own precision (%.0f km)' % (L, prec), {}
    rp, why_r = road_path(P, a, b, prec, avoid) if not (rule and rule.get('cross')) else (None, 'a source names the crossing')
    if rp:
        names = '; '.join('%s (%.0f km)' % (n, k) for _, n, k in rp['roads'])
        return 'road', rp['line'], rp['km'], 'along the period map\'s traced road: %s' % names, {'roads': rp['roads'], 'stubs_km': rp['stubs_km']}
    gp, why_g = ground_path(P, recon, a, b, avoid, rule, (rule or {}).get('road_cost'))
    capped = None
    if gp and gp['km'] > ROAD_DETOUR[0] * L + ROAD_DETOUR[1]:
        capped = gp['km']; gp, why_g = ground_path(P, recon, a, b, avoid, rule, road_cost=1.0)
    if gp:
        w = 'the inferred road: the lowest-cost way over today\'s ground'
        if gp['roads']: w += ', %s of it along the period map\'s traced road (%s)' % ('%.0f km' % gp['road_km'], '; '.join('%s, %.0f km' % (n, k) for _, n, k in gp['roads']))
        else: w += '; no road of the period map lies on its way'
        cr = [c for c in gp['crossings'] if c[2] == 'not at a known crossing']
        if capped: w += ' (the way by the traced roads, %.0f km, is a detour)' % capped
        if cr: w += '; crosses the %s where the ground puts it (%s; the ford is not in a row)' % (' and '.join(sorted({c[0] for c in cr})), '; '.join('%.2f N, %.2f W' % (c[1][1], -c[1][0]) for c in cr))
        return 'relief', gp['line'], gp['km'], w, {k: gp[k] for k in ('cell_km', 'zoom', 'road_km', 'roads', 'crossings', 'lake_km', 'climb_m')}
    return 'straight', [a, b], L, 'straight: no traced road (%s) and no path over the ground (%s)' % (why_r, why_g), {}


def HEAD(P): return max((q for l in P.minor + P.main if l['id'] == 'SC75-RIV-LYNCHES' for q in l['ll']), key=lambda q: q[1])


def infer(P, recon, mv, avoid=()):
    """The proposal for one move mv = {'from', 'to', 'a', 'b', 'prec_km', ...}."""
    a, b = mv['a'], mv['b']; vias = [(n, pt or HEAD(P), w) for n, pt, w in VIA.get((mv['from'], mv['to']), [])]; rule = RULES.get((mv['from'], mv['to']))
    stops = [a] + [v[1] for v in vias] + [b]; line = []; parts = []; total = 0.0; methods = []
    for p, q in zip(stops, stops[1:]):
        m, l, k, w, d = one(P, recon, p, q, mv['prec_km'], [t for t in avoid if km(t[0], p) > AVOID_KM and km(t[0], q) > AVOID_KM], rule)
        line += l[1:] if line else l; parts.append({'method': m, 'km': round(k, 1), 'words': w, 'detail': d}); total += k; methods.append(m)
    method = 'straight' if set(methods) == {'straight'} else 'road' if set(methods) <= {'road', 'straight'} and 'road' in methods else 'relief'
    basis = '; then '.join(p['words'] for p in parts) if len(parts) > 1 else parts[0]['words']
    if vias: basis = 'by %s (%s): ' % (', '.join(v[0] for v in vias), '; '.join(v[2] for v in vias)) + basis
    near = sorted({n for t, n in avoid if min(seg_dist_km(t, u, v) for u, v in zip(line, line[1:])) < 15})
    if near and method != 'straight': basis += '; keeps %d km clear of %s, held by the other side then' % (AVOID_KM, ', '.join(near))
    if rule: basis += '. ' + rule['why']
    if method != 'straight': basis += '. The likely line of the march, not a source\'s'
    return {'route_id': 'RT-%s-%s' % (mv['from'], mv['to']), 'unit': mv['unit'], 'from': mv['from'], 'to': mv['to'], 'from_place': mv['from_place'], 'to_place': mv['to_place'],
            'sets_out': mv['sets_out'], 'arrives': mv['arrives'], 'method': method, 'basis': basis, 'straight_km': round(km(a, b), 1), 'km': round(total, 1),
            'line': [a] + [[round(q[0], 5), round(q[1], 5)] for q in line[1:-1]] + [b], 'parts': parts, 'via': [v[0] for v in vias]}      # the two ends are the steps' own points, to the digit


# ---- the page's moves, as the exporter draws them -----------------------------------------------------------------------------------------
def moves(playback, book='Revolutionary War'):
    """The page's moves between steps, as the exporter draws them. `drawn` says what stands there now: 'straight' (no Routes row), 'ours' (a
    Routes row this method wrote: its `route_method` is road, relief or straight; it is drawn again, so a second run gives the same rows), or
    the basis of any other route on record (kept)."""
    import data_io
    b = json.load(open(os.path.join(ROOT, 'playbacks', playback, 'battle.json'))); out = []
    R = next(([dict(zip(head, r)) for r in rows if r and r[0]] for sheet, head, rows in data_io.read(book) if sheet == 'Routes'), [])
    ours = {(r.get('from_pos_id'), r.get('to_pos_id')) for r in R if (r.get('route_method') or '') in ('road', 'relief', 'straight')}
    legs = [(s['from'], s['to']) for s in b.get('summaries', []) if s['kind'] == 'leg']
    for tr in b['tracks']:
        for p, s in zip(tr['steps'], tr['steps'][1:]):
            if not s.get('via') or not p.get('at') or not s.get('at'): continue
            pt = lambda st: st['at'][0] if isinstance(st['at'][0], list) else st['at']
            a, c = pt(p), pt(s)                                    # the two steps' own points: the ends of the line, to the digit
            if km(a, c) < 0.05: continue
            day = p['show'][1][:10]; leg = next((i + 1 for i, (f, t) in enumerate(legs) if f <= day < t), len(legs) if legs else None)
            out.append({'unit': tr['unit'], 'side': None, 'from': p['id'], 'to': s['id'], 'from_place': p.get('place'), 'to_place': s.get('place'), 'a': a, 'b': c,
                        'prec_km': max(float(p['location'].get('precision_m') or 0), float(s['location'].get('precision_m') or 0)) / 1000,
                        'sets_out': day, 'arrives': s['show'][0][:10], 'leg': leg, 'drawn': 'ours' if (p['id'], s['id']) in ours else s.get('via_basis') or 'route', 'old_line': s['via']})
    return b, out


def held_by_other(book, playback):
    """For a move: the towns ([lon, lat], name) a side other than the force's own holds on the day it sets out (the page's Control rows)."""
    import data_io
    S = {sheet: [dict(zip(head, r)) for r in rows if r and r[0]] for sheet, head, rows in data_io.read(book)}
    side = {u['unit_id']: re.sub(r'^.*-', '', u.get('side_id') or '') for u in S.get('Units', [])}
    places = {c['cplace_id']: c for c in S.get('Control places', []) if c.get('playback_id') == playback}; hist = {}
    for c in S.get('Control', []):
        if c['cplace_id'] in places and ri.ymd(c['from']): hist.setdefault(c['cplace_id'], []).append((ri.ymd(c['from']), c['held_by']))
    def f(mv):
        me, day, out = side.get(mv['unit']), ri.ymd(mv['sets_out']), []
        for cid, h in hist.items():
            now = [who for d, who in sorted(h) if d <= day]; pl = places[cid]
            if now and now[-1] not in (me, 'none', None, ''): out.append(([float(pl['lon']), float(pl['lat'])], pl['name']))
        return out
    return f


def write(book, props, campaign, tag=None):
    """One Routes row for each proposal (a new row at the end of the sheet, or the same row again on a second run): its waypoints, `low`,
    how it was drawn (`route_method`) and why (`route_basis`). The two columns are in the Routes schema already (SR-56); a book whose sheet
    has not had them gets them at the end. A kept move is left alone."""
    import data_io
    T = data_io.table(book, 'Routes'); n = 0
    for col in ('route_method', 'route_basis'):
        if col not in T.head: T.add_column(col)
    for p in props:
        if p['method'] == 'keep': continue
        cells = {'campaign_id': campaign, 'unit_id': p['unit'], 'kind': 'land', 'from_pos_id': p['from'], 'to_pos_id': p['to'], 'waypoints (lat, lon; ...)': '; '.join('%r, %r' % (q[1], q[0]) for q in p['line']),
                 'confidence': 'low', 'playback': 'yes', 'route_method': p['method'], 'route_basis': p['basis'],
                 'notes': '%s: %s. Inferred, low: no source read gives the road%s.' % (tag or TAG, {'road': 'along the period map\'s traced road', 'relief': 'an inferred road over the ground', 'straight': 'straight'}[p['method']], ' beyond the waypoint named' if p.get('via') else '')}
        if T.has(p['route_id']): T.set(p['route_id'], cells)
        else: T.add(dict(cells, route_id=p['route_id']))
        n += 1
    data_io.save(); return n


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('--playback', required=True); ap.add_argument('--book', default='Revolutionary War'); ap.add_argument('--recon', default='sc-1775')
    ap.add_argument('--legs', default=''); ap.add_argument('--out', default=''); ap.add_argument('--write', action='store_true')
    ap.add_argument('--tag', default='', help='what the rows\' notes say wrote them'); ap.add_argument('--only', default='', help='only these moves: FROM:TO,...'); ap.add_argument('--skip', default='', help='all but these moves')
    o = ap.parse_args(argv)
    ri.RECON = os.path.join(ROOT, 'data', 'recon', o.recon + '.geojson'); recon = ri.Recon(); P = Period(ri.RECON)
    b, M = moves(o.playback, o.book); ctl = held_by_other(o.book, o.playback); want = {int(v) for v in o.legs.split(',') if v}; props = []
    only, skip = ({tuple(v.split(':')) for v in x.split(',') if v} for x in (o.only, o.skip))
    for mv in M:
        if (only and (mv['from'], mv['to']) not in only) or (mv['from'], mv['to']) in skip: continue
        if want and mv['leg'] not in want: continue
        if mv['drawn'] not in ('straight', 'ours'):
            props.append({'route_id': 'RT-%s-%s' % (mv['from'], mv['to']), 'unit': mv['unit'], 'from': mv['from'], 'to': mv['to'], 'from_place': mv['from_place'], 'to_place': mv['to_place'],
                          'leg': mv['leg'], 'sets_out': mv['sets_out'], 'arrives': mv['arrives'], 'method': 'keep', 'basis': 'kept: the move already has a route on record (%s)' % mv['drawn'],
                          'straight_km': round(km(mv['a'], mv['b']), 1), 'km': round(length(mv['old_line']), 1), 'line': mv['old_line'], 'old_line': mv['old_line']})
        else:
            a_ends = [mv['a'], mv['b']]; avoid = [t for t in ctl(mv) if all(km(t[0], e) > AVOID_KM for e in a_ends)]
            p = infer(P, recon, mv, avoid); p['leg'] = mv['leg']; p['old_line'] = mv['old_line']; props.append(p)
        p = props[-1]; days = max(1, (ri.dt.date(*ri.ymd(p['arrives'])) - ri.dt.date(*ri.ymd(p['sets_out']))).days); p['km_a_day'] = round(p['km'] / days, 1)
        print('leg %s  %-22s %-12s -> %-12s %-8s %5.1f -> %5.1f km (%2d pts, %4.1f km a day)  %s' % (p['leg'], p['route_id'], p['from_place'], p['to_place'], p['method'], p['straight_km'], p['km'], len(p['line']), p['km_a_day'], p['basis'][:230]))
    if o.write: print('wrote %d Routes rows' % write(o.book, props, b['record']['campaign'], o.tag))
    if o.out: json.dump({'written': TODAY, 'method': 'pipeline/route_infer_period.py', 'playback': o.playback, 'routes': props}, open(o.out, 'w'), indent=1)
    return props


if __name__ == '__main__':
    main()
