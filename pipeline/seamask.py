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


# ---------------------------------------------------------------- SR-53 for every war (12 Dec 2026)
# Morgan, 12 Dec 2026 (the Greene lead-up review): "Naval units must either be in the ocean or a fresh body of water like a river or lake.
# To show a naval unit in a tightly contained space, have a line pointing to that location and the naval unit in the body of water."
# The Punic Wars keep the build of 4 Dec (the class Sea above, playback.naval.offshore). Every other war uses what follows: the water its own
# map draws (sea, lakes, wide rivers as areas; rivers as lines), a berth in the nearest water wide enough to hold the symbol, and a river
# unit on the river's own line.

RIVER_TOL = 40     # metres: a unit this near a river's line (or inside the river's drawn width) is on the river


def base_water(base):
    """Today's water in a battle's own cut of the ground (data/base/<name>.json): areas ['water', name, packed ring] and lines
    ['water', class, name, packed line]; base['widths'] gives a named river's width in metres."""
    polys = [[unpack(a[2])] for a in (base or {}).get('areas', []) if a and a[0] == 'water' and len(a) > 2]
    wide = (base or {}).get('widths') or {}
    lines = [(unpack(l[3]), float(wide.get(l[2]) or 0) / 2) for l in (base or {}).get('lines', []) if l and l[0] == 'water' and len(l) > 3]
    return polys, lines


def recon_water(rc):
    """The water a reconstruction draws: its sea, its lakes and wide rivers (kinds sea, water, river, as areas), and its rivers drawn as
    lines (kind stream), each with half its width on the ground."""
    polys = []; lines = []
    for f in rc.get('features', []):
        k, sh = f.get('kind'), f.get('shape')
        if k in ('sea', 'water', 'river') and sh in ('area', 'areas'):
            for a in (f['at'] if sh == 'areas' else [f['at']]):
                rings = a if isinstance(a, list) else [a]; polys.append([unpack(r) for r in rings])
        elif k == 'stream' and sh in ('line', 'lines'):
            for r in f['at']:
                pts = unpack(r)
                if len(pts) > 1: lines.append((pts, float(f.get('width_m') or 0) / 2))
    return polys, lines


def water_of(battle):
    """The water a battle's map draws, and what it was taken from (a list of words for the report). A battle with a reconstruction that
    draws water uses the reconstructions' (the map it opens on); one without uses its own cut of today's ground (the base file: Natural
    Earth or OpenStreetMap). None if the file holds no water at all."""
    polys = []; lines = []; used = []
    for rc in battle.get('reconstructions', []):
        p, l = recon_water(rc)
        if p or l: used.append('%s: %d areas, %d river lines' % (rc['id'], len(p), len(l)))
        polys += p; lines += l
    if not polys:
        p, l = base_water(battle.get('base'))
        if p or l: used.append('today\'s ground (%s): %d areas, %d river lines' % ((battle.get('base') or {}).get('credit') or 'base', len(p), len(l)))
        polys += p; lines = lines + l
    if not polys and not lines: return None, used
    return Water(polys, lines, battle['view']['origin'][1]), used


def river_craft(tr):
    """A naval track all of whose recorded routes are by river or lake (Routes kind river or lake) is a river flotilla: every step of it
    sits on the river's own line, and none of it is tested against the sea (the Army gunboats on the Pasig and the Rio Grande, 1899)."""
    kinds = [s.get('route_kind') for s in tr['steps'] if s.get('via') and len(s['via']) > 1]
    return bool(kinds) and all(k in ('river', 'lake') for k in kinds)


def ship_steps(battle):
    """Which steps are drawn with a ship mark: {track id: [step, ...]} and the set of naval tracks. A naval unit is a ship at every step.
    On an orientation a land force is drawn as a ship while it waits to sail (its next step is reached by a voyage) or stands aboard at sea
    (the player's afloat()); once landed it is its frame."""
    naval = {u['id'] for u in battle.get('units', []) if u.get('branch') == 'naval'}
    ori = (battle.get('playback') or {}).get('style') == 'orientation'
    out = {}; nav = set()
    for tr in battle.get('tracks', []):
        st = [s for s in tr['steps'] if s.get('at')]
        if tr['unit'] in naval: out[tr['id']] = st; nav.add(tr['id']); continue
        if not ori: continue
        sh = [s for i, s in enumerate(st) if s.get('aboard') or (i + 1 < len(st) and st[i + 1].get('via_basis') == 'voyage')]
        if sh or any(s.get('via_basis') == 'voyage' for s in st): out[tr['id']] = sh
    return out, nav


class Water(Sea):
    """The water a map draws: areas (Sea's polygons: sea, lakes, wide rivers) and rivers drawn as lines."""

    def __init__(self, polys, lines, lat0):
        Sea.__init__(self, polys, lat0)
        self.lines = lines; self.lcells = {}
        for pts, hw in lines:
            for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
                for cx in range(int(math.floor(min(x1, x2) / self.CELL)), int(math.floor(max(x1, x2) / self.CELL)) + 1):
                    for cy in range(int(math.floor(min(y1, y2) / self.CELL)), int(math.floor(max(y1, y2) / self.CELL)) + 1):
                        self.lcells.setdefault((cx, cy), []).append((x1, y1, x2, y2, hw))

    def to_line(self, pt, within=20000):
        """The nearest point on a river's line: (metres, [lon, lat], half the river's width), or None if none lies within `within`."""
        X, Y = pt[0] * self.kx, pt[1] * self.ky; best = within * within; out = None
        cx0, cy0 = int(math.floor(pt[0] / self.CELL)), int(math.floor(pt[1] / self.CELL)); side = self.CELL * min(self.kx, self.ky)
        for r in range(int(math.ceil(within / side)) + 2):
            if r and (r - 1) * side > best ** 0.5: break
            for cx in range(cx0 - r, cx0 + r + 1):
                for cy in (range(cy0 - r, cy0 + r + 1) if cx in (cx0 - r, cx0 + r) else (cy0 - r, cy0 + r)):
                    for (x1, y1, x2, y2, hw) in self.lcells.get((cx, cy), ()):
                        ax, ay, bx, by = x1 * self.kx, y1 * self.ky, x2 * self.kx, y2 * self.ky; dx, dy = bx - ax, by - ay; L = dx * dx + dy * dy
                        f = 0 if L == 0 else max(0, min(1, ((X - ax) * dx + (Y - ay) * dy) / L)); px, py = ax + f * dx, ay + f * dy; d = (X - px) ** 2 + (Y - py) ** 2
                        if d < best: best = d; out = (0, [round(px / self.kx, 5), round(py / self.ky, 5)], hw)
        return (best ** 0.5, out[1], out[2]) if out else None

    def seg_at(self, pt, within=20000):
        """The nearest stretch of a river's line: (metres, the nearest point on it, its two ends), or None."""
        X, Y = pt[0] * self.kx, pt[1] * self.ky; best = within * within; out = None
        cx0, cy0 = int(math.floor(pt[0] / self.CELL)), int(math.floor(pt[1] / self.CELL)); side = self.CELL * min(self.kx, self.ky)
        for r in range(int(math.ceil(within / side)) + 2):
            if r and (r - 1) * side > best ** 0.5: break
            for cx in range(cx0 - r, cx0 + r + 1):
                for cy in (range(cy0 - r, cy0 + r + 1) if cx in (cx0 - r, cx0 + r) else (cy0 - r, cy0 + r)):
                    for (x1, y1, x2, y2, hw) in self.lcells.get((cx, cy), ()):
                        ax, ay, bx, by = x1 * self.kx, y1 * self.ky, x2 * self.kx, y2 * self.ky; dx, dy = bx - ax, by - ay; L = dx * dx + dy * dy
                        f = 0 if L == 0 else max(0, min(1, ((X - ax) * dx + (Y - ay) * dy) / L)); px, py = ax + f * dx, ay + f * dy; d = (X - px) ** 2 + (Y - py) ** 2
                        if d < best: best = d; out = ([round(px / self.kx, 5), round(py / self.ky, 5)], (round(x1, 5), round(y1, 5)), (round(x2, 5), round(y2, 5)))
        return (best ** 0.5,) + out if out else None

    def _graph(self):
        """The rivers' lines as a net: every point of a line is joined to the next; lines that share a point are joined there."""
        if getattr(self, '_g', None) is None:
            G = {}
            for pts, _ in self.lines:
                for a, b in zip(pts, pts[1:]):
                    ka, kb = (round(a[0], 5), round(a[1], 5)), (round(b[0], 5), round(b[1], 5))
                    if ka == kb: continue
                    d = self.metres(a, b); G.setdefault(ka, {})[kb] = d; G.setdefault(kb, {})[ka] = d
            self._g = G
        return self._g

    def _reach(self, pt):
        """From a point on a river: how far it is along the rivers' lines to every point joined to it, and the way back ({node: (metres, node before)})."""
        import heapq
        s = self.seg_at(pt, within=3000)
        if not s: return None, None
        G = self._graph(); P = tuple(s[1]); dist = {}; heap = []; k = 0
        for end in (s[2], s[3]):
            if end in G: heapq.heappush(heap, (self.metres(P, end), k, end, None)); k += 1
        while heap:
            d, _, n, prev = heapq.heappop(heap)
            if n in dist: continue
            dist[n] = (d, prev)
            for m, w in sorted(G[n].items()):
                if m not in dist: heapq.heappush(heap, (d + w, k, m, n)); k += 1
        return list(P), dist

    def _back(self, dist, n):
        out = []
        while n is not None: out.append(list(n)); n = dist[n][1]
        return out[::-1]

    def river_path(self, a, b):
        """The way along the rivers' lines from a to b, both on a river (SR-53: on a river the route follows the water's own line).
        None where the two are not on rivers that join."""
        pa, dist = self._reach(a); sb = self.seg_at(b, within=3000)
        if not dist or not sb: return None
        pb = list(sb[1]); sa = self.seg_at(a, within=3000)
        if {sa[2], sa[3]} == {sb[2], sb[3]}: return [pa, pb]      # on the same stretch
        ends = [(dist[e][0] + self.metres(pb, e), e) for e in (sb[2], sb[3]) if e in dist]
        if not ends: return None
        return [pa] + self._back(dist, min(ends)[1]) + [pb]

    def river_to(self, a, target, mouth=3000):
        """From a, on a river, down or up its line to where it meets open water (a point of the line within `mouth` metres of a water
        area: the sea, a lake) nearest `target`. None where a's river reaches no such water in this file."""
        pa, dist = self._reach(a)
        if not dist: return None
        G = self._graph(); by = lambda n: self.at_sea(list(n)) or self.to_coast(list(n), within=mouth * 2) <= mouth
        outs = [n for n in dist if len(G[n]) == 1 and by(n)] or [n for n in dist if by(n)]   # the ends of the lines that reach the water; failing those, any point beside it
        if not outs: return None
        return [pa] + self._back(dist, min(outs, key=lambda n: self.metres(list(n), target)))

    def on_river(self, pt):
        q = self.to_line(pt, within=2000)
        return bool(q and q[0] <= max(q[2], RIVER_TOL))

    def wet(self, pt):
        """On the water the map draws: inside a water area, or on a river's line."""
        return self.at_sea(pt) or self.on_river(pt)

    def open_water(self, c, need):
        """Water all round c out to `need` metres (the room a symbol takes). Asked of the areas themselves, so where two maps' seas meet
        along a seam, or a lake lies behind a bar, the join is not taken for a coast."""
        if not self.at_sea(c): return False
        for frac, n in ((1.0, 16), (0.5, 8)):
            for i in range(n):
                a = 2 * math.pi * i / n; r = need * frac
                if not self.at_sea([c[0] + math.sin(a) * r / self.kx, c[1] + math.cos(a) * r / self.ky]): return False
        return True

    def berth_room(self, pt, clear, reach, avoid=()):
        """Where a ship whose place `pt` is on land is drawn (a port, a harbour, a river mouth, a narrow bay): the nearest water wide enough
        to hold its symbol, that is with `clear` metres of water all round, searched outward from the place ring by ring. Water near the
        port comes before wider water far from it: first within three times `clear` (the full room, then half of it), then out to `reach`
        (the same), and only then a quarter of the room. `avoid`: pairs ([lon, lat], metres), where other symbols are drawn at the same
        time and how far the berth keeps from each, so that two ships off one port, or a ship and the army in that port, are not drawn on
        top of one another (in proportion less, with less room). Deterministic. Returns ([lon, lat], the room found) or None."""
        step = max(150.0, clear / 4); near = min(reach, 3 * clear)
        for lim, need in ((near, clear), (near, clear * 0.5), (reach, clear), (reach, clear * 0.5), (near, clear * 0.25), (reach, clear * 0.25)):
            r = step; k = need / clear if clear else 0
            while r <= lim + 1e-6:
                n = max(36, int(2 * math.pi * r / step)); best = None
                for i in range(n):
                    a = 2 * math.pi * i / n
                    c = [pt[0] + math.sin(a) * r / self.kx, pt[1] + math.cos(a) * r / self.ky]
                    if any(self.metres(c, q) < g * k for q, g in avoid): continue
                    if not self.open_water(c, need): continue
                    d = self.to_coast(c, within=need * 3)
                    if best is None or d > best[0] + 1: best = (d, c)
                if best: return [round(best[1][0], 5), round(best[1][1], 5)], need
                r += step
        return None
