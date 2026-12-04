"""Where the sea is, on a reconstruction that traces it (features of kind `sea`), fast enough to ask thousands of times.

Used by the exporter (tools/export_battles.py: a fleet whose place is on land is drawn at a berth over the water, SR-53, 4 Dec 2026) and by
the check (tools/consistency_check.py: no naval symbol on land). Pure Python, as the rest of the tools: the edges of the sea's rings are
put in horizontal bands (for the ray-casting test, is a point at sea?) and in square cells (for the distance to the nearest coast).

Points are [lon, lat]. Distances are metres on a flat projection about the battle's own centre (lat0), as sea_land_rules measures them.
"""
import math


def unpack(t):
    """The battle file's packed points ('lon,lat;dlon,dlat;...' in 0.00001 degree) as [[lon, lat], ...]."""
    out = []; x = y = 0
    for i, q in enumerate(str(t).split(';')):
        a, c = (int(v) for v in q.split(',')); x, y = (a, c) if i == 0 else (x + a, y + c); out.append([x / 1e5, y / 1e5])
    return out


def sea_polys(features, packed=True):
    """The sea's polygons from reconstruction features: a list of polygons, each a list of rings (the first the outline, the rest holes)."""
    out = []
    for f in features:
        if f.get('kind') != 'sea': continue
        for a in (f['at'] if f.get('shape') == 'areas' else [f['at']]):
            rings = a if isinstance(a, list) else [a]
            out.append([unpack(r) if packed else r for r in rings])
    return out


class Sea:
    BAND = 0.02      # degrees of latitude per band (ray casting)
    CELL = 0.05      # degrees per cell (the distance to the coast)

    def __init__(self, polys, lat0):
        self.polys = polys; self.kx = 111320 * math.cos(math.radians(lat0)); self.ky = 111040
        self.rings = []      # (polygon index, ring index, edges)
        self.bands = {}      # band -> [(x1, y1, x2, y2, polygon, ring)]
        self.cells = {}      # (cx, cy) -> [(x1, y1, x2, y2)]
        for pi, poly in enumerate(polys):
            for ri, ring in enumerate(poly):
                n = len(ring)
                for k in range(n):
                    (x1, y1), (x2, y2) = ring[k], ring[(k + 1) % n]
                    for bnd in range(int(math.floor(min(y1, y2) / self.BAND)), int(math.floor(max(y1, y2) / self.BAND)) + 1):
                        self.bands.setdefault(bnd, []).append((x1, y1, x2, y2, pi, ri))
                    for cx in range(int(math.floor(min(x1, x2) / self.CELL)), int(math.floor(max(x1, x2) / self.CELL)) + 1):
                        for cy in range(int(math.floor(min(y1, y2) / self.CELL)), int(math.floor(max(y1, y2) / self.CELL)) + 1):
                            self.cells.setdefault((cx, cy), []).append((x1, y1, x2, y2))

    def at_sea(self, pt):
        """Inside a polygon's outline and none of its holes (the same answer as sea_land_rules' ray casting)."""
        x, y = pt; par = {}
        for (x1, y1, x2, y2, pi, ri) in self.bands.get(int(math.floor(y / self.BAND)), ()):
            if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1: par[(pi, ri)] = not par.get((pi, ri), False)
        for pi, poly in enumerate(self.polys):
            if par.get((pi, 0)) and not any(par.get((pi, ri)) for ri in range(1, len(poly))): return True
        return False

    def to_coast(self, pt, within=60000):
        """Metres to the nearest edge of the sea (a coast), searched out to `within` metres (beyond it: `within`)."""
        X, Y = pt[0] * self.kx, pt[1] * self.ky; best = within * within
        cx0, cy0 = int(math.floor(pt[0] / self.CELL)), int(math.floor(pt[1] / self.CELL))
        reach = int(math.ceil(within / (self.CELL * min(self.kx, self.ky)))) + 1
        for r in range(reach + 1):
            if r and (r - 1) * self.CELL * min(self.kx, self.ky) > best ** 0.5: break   # nothing nearer can lie further out
            for cx in range(cx0 - r, cx0 + r + 1):
                for cy in (range(cy0 - r, cy0 + r + 1) if cx in (cx0 - r, cx0 + r) else (cy0 - r, cy0 + r)):
                    for (x1, y1, x2, y2) in self.cells.get((cx, cy), ()):
                        ax, ay, bx, by = x1 * self.kx, y1 * self.ky, x2 * self.kx, y2 * self.ky; dx, dy = bx - ax, by - ay; L = dx * dx + dy * dy
                        f = 0 if L == 0 else max(0, min(1, ((X - ax) * dx + (Y - ay) * dy) / L)); d = (X - ax - f * dx) ** 2 + (Y - ay - f * dy) ** 2
                        if d < best: best = d
        return best ** 0.5

    def nearest_coast(self, pt, within=80000):
        """The nearest point on the sea's edge to pt, [lon, lat], or None if none lies within `within` metres."""
        X, Y = pt[0] * self.kx, pt[1] * self.ky; best = within * within; out = None
        cx0, cy0 = int(math.floor(pt[0] / self.CELL)), int(math.floor(pt[1] / self.CELL))
        reach = int(math.ceil(within / (self.CELL * min(self.kx, self.ky)))) + 1
        for r in range(reach + 1):
            if r and (r - 1) * self.CELL * min(self.kx, self.ky) > best ** 0.5: break
            for cx in range(cx0 - r, cx0 + r + 1):
                for cy in (range(cy0 - r, cy0 + r + 1) if cx in (cx0 - r, cx0 + r) else (cy0 - r, cy0 + r)):
                    for (x1, y1, x2, y2) in self.cells.get((cx, cy), ()):
                        ax, ay, bx, by = x1 * self.kx, y1 * self.ky, x2 * self.kx, y2 * self.ky; dx, dy = bx - ax, by - ay; L = dx * dx + dy * dy
                        f = 0 if L == 0 else max(0, min(1, ((X - ax) * dx + (Y - ay) * dy) / L)); px, py = ax + f * dx, ay + f * dy; d = (X - px) ** 2 + (Y - py) ** 2
                        if d < best: best = d; out = [px / self.kx, py / self.ky]
        return out

    def metres(self, p, q): return math.hypot((p[0] - q[0]) * self.kx, (p[1] - q[1]) * self.ky)

    def berth(self, pt, off):
        """Where a fleet whose place `pt` is on land is drawn (SR-53): open water about `off` metres off the nearest coast, as near the place as
        that allows. Deterministic. Tries straight out from the nearest coast first, then a ring of bearings round that coast point; where the
        water there is too narrow (a gulf, a lagoon, a strait), the nearest water round the place with a clear margin of up to 2 km; then
        shorter distances. None if no sea lies within 80 km."""
        q = self.nearest_coast(pt)
        if q is None: return None
        dx, dy = (q[0] - pt[0]) * self.kx, (q[1] - pt[1]) * self.ky; n = math.hypot(dx, dy)
        found = self._berth_out(pt, q, n, dx, dy, off, off * 0.6)
        if found: return found
        # no full berth off the nearest coast (a gulf, a lagoon): the nearest water round the place itself with a clear margin (2 km, or a
        # quarter of `off`), because the traced coast is coarser than the relief drawn under it and a berth hard by it can look ashore
        clear = min(2000, max(off * 0.25, 1200))
        for r in range(1000, int(max(30000, 3 * off)) + 1, 1000):
            best = None
            for a in range(0, 360, 10):
                c = [pt[0] + math.sin(math.radians(a)) * r / self.kx, pt[1] + math.cos(math.radians(a)) * r / self.ky]
                if not self.at_sea(c): continue
                d = self.to_coast(c, within=clear * 2)
                if d >= clear and (best is None or d > best[0]): best = (d, c)
            if best: return [round(best[1][0], 5), round(best[1][1], 5)]
        for want in (off * 0.5, off * 0.3, min(off, 1500) * 0.5):
            found = self._berth_out(pt, q, n, dx, dy, want, want * 0.6)
            if found: return found
        return None

    def _berth_out(self, pt, q, n, dx, dy, want, need):
        """Open water `want` metres out from the coast point q (straight out first, then a ring of bearings), at least `need` metres from any coast."""
        for want in (want,):
            tries = []
            if n > 1: tries.append((dx / n, dy / n))   # straight on, from the place across the coast
            tries += [(math.sin(math.radians(a)), math.cos(math.radians(a))) for a in range(0, 360, 10)]
            best = None
            for ux, uy in tries:
                c = [q[0] + ux * want / self.kx, q[1] + uy * want / self.ky]
                if not self.at_sea(c): continue
                d = self.to_coast(c, within=want * 2)
                if d < need: continue
                score = self.metres(c, pt)
                if best is None or score < best[0] - 1: best = (score, c)
                if (ux, uy) == tries[0] and n > 1: break   # straight out works: take it
            if best: return [round(best[1][0], 5), round(best[1][1], 5)]
        return None
