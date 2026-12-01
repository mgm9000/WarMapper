"""The roads of the Mediterranean reconstruction (med-ancient) traced along Itiner-e (S198; de Soto, Pazout, Brughmans, Vahlstrup and
others, "A High-Resolution Dataset of Roads of the Roman Empire: Itiner-e static version 2024", Zenodo 17122148, CC BY 4.0), in place of
straight lines from station to station (Morgan, 30 Nov 2026: "I have added zenodo.org").

  ITINERE=<itinere_roads.geojson> python3 -I pipeline/recon/med_ancient_roads_itinere_2026_11_30.py     writes pipeline/recon/med_ancient_roads.json

How. Itiner-e's segments inside the window (World Mercator, EPSG:3395, turned into longitude and latitude) are joined into one network: a
segment's ends meet where they lie within 250 m. For each road of med_ancient.ROADS the way from each station to the next is the shortest
path through that network inside a corridor of 25 km either side of the straight line between them, a main road counting as shorter than a
secondary one (x 0.8). Where no path is found inside the corridor, that stretch stays straight and is listed. The result keeps, for each
road, how much of its length Itiner-e rates certain, hypothetical or conjectured. Itiner-e draws the road network of about 150 CE: it does
not date a road, so each keeps its building date from the ancient authors (med_ancient.ROADS).
"""
import json, math, os, sys
import networkx as nx
from pyproj import Transformer
from shapely.geometry import LineString, Point

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import med_ancient as M
SRC = os.environ.get('ITINERE', os.path.expanduser('~/dl/itinere/itinere_roads.geojson'))
OUT = os.path.join(HERE, 'med_ancient_roads.json')
W = M.SHEET
KX = lambda lat: 111.32 * math.cos(math.radians(lat))
def km(a, b): return math.hypot((a[0] - b[0]) * KX((a[1] + b[1]) / 2), (a[1] - b[1]) * 110.9)


def segments():
    T = Transformer.from_crs(3395, 4326, always_xy=True); out = []
    for f in json.load(open(SRC))['features']:
        g = f['geometry']
        if not g: continue
        for l in ([g['coordinates']] if g['type'] == 'LineString' else g['coordinates']):
            ll = [list(T.transform(p[0], p[1])) for p in l]
            if all(not (W[0] <= p[0] <= W[2] and W[1] <= p[1] <= W[3]) for p in ll): continue
            out.append((f['properties'], ll))
    return out


def network(segs):
    """Every vertex of every segment is a node; a segment's vertices are joined in order; a segment's end is joined to the nearest vertex of
    any other segment within 300 m (a road that meets another part-way along it)."""
    G = nx.Graph(); ends = []; seg_of = []; grid = {}
    for i, (p, ll) in enumerate(segs):
        f = 0.8 if p.get('Type') == 'Main Road' else 1.0; c = p.get('Segment_s') or 'unknown'; prev = None
        for q in ll:
            n = len(ends); ends.append(q); seg_of.append(i); grid.setdefault((int(q[0] / 0.005), int(q[1] / 0.005)), []).append(n)
            if prev is not None:
                L = km(ends[prev], q); G.add_edge(prev, n, w=L * f, L=L, c=c)
            prev = n
    for i, (p, ll) in enumerate(segs):
        pass
    starts = {}
    n = 0
    for i, (p, ll) in enumerate(segs):
        for k in (n, n + len(ll) - 1):
            q = ends[k]; gx, gy = int(q[0] / 0.005), int(q[1] / 0.005); best = None
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    for j in grid.get((gx + dx, gy + dy), []):
                        if seg_of[j] == i: continue
                        d = km(q, ends[j])
                        if d < 0.3 and (best is None or d < best[0]): best = (d, j)
            if best: G.add_edge(k, best[1], w=best[0], L=best[0], c='join')
        n += len(ll)
    return G, ends


def main():
    segs = segments(); G, ends = network(segs)
    print('%d Itiner-e segments in the window, %d junctions' % (len(segs), len(ends)))
    near = lambda p: min(range(len(ends)), key=lambda i: km(p, ends[i]))
    out = {}
    for rid, name, cls, frm, st, basis in M.ROADS:
        pts = [[M.PLACES[s]['lon'], M.PLACES[s]['lat']] for s in st]
        line, cert, straight = [], {}, []
        for a, b in zip(pts, pts[1:]):
            corr = LineString([a, b]).buffer(25 / 111)
            ok = [n for n in G.nodes if corr.contains(Point(ends[n]))]
            H = G.subgraph(ok); na, nb = near(a), near(b)
            try:
                if km(a, ends[na]) > 4 or km(b, ends[nb]) > 4: raise nx.NetworkXNoPath
                path = nx.shortest_path(H, na, nb, weight='w')
            except (nx.NetworkXNoPath, nx.NodeNotFound):
                line += [a, b] if not line else [b]; straight.append('%s to %s' % (M.PLACES[st[pts.index(a)]]['title'].split('/')[0], M.PLACES[st[pts.index(b)]]['title'].split('/')[0])); continue
            seg_line = [a]
            for u, v in zip(path, path[1:]):
                e = G[u][v]; seg_line.append(ends[v])
                if e['c'] != 'join': cert[e['c']] = cert.get(e['c'], 0) + e['L']
            seg_line.append(b)
            line += seg_line if not line else seg_line[1:]
        L = LineString(line).simplify(0.0008)   # about 80 m
        tot = sum(cert.values()) or 1
        out[rid] = {'line': [[round(x, 6), round(y, 6)] for x, y in L.coords], 'km': round(sum(km(p, q) for p, q in zip(L.coords, list(L.coords)[1:])), 1),
                    'certainty_km': {k: round(v, 1) for k, v in cert.items()}, 'straight': straight}
        print('%-9s %6.0f km traced; %s; straight: %s' % (rid, tot, ', '.join('%s %d%%' % (k, 100 * v / tot) for k, v in sorted(cert.items())), straight or 'none'))
    json.dump({'note': 'Written by pipeline/recon/med_ancient_roads_itinere_2026_11_30.py from Itiner-e (Zenodo 17122148, CC BY 4.0).', 'roads': out}, open(OUT, 'w'), indent=0)
    print(OUT)


if __name__ == '__main__':
    M.PLACES.update(json.load(open(os.path.join(HERE, 'med_ancient_places.json')))['places'])
    main()
