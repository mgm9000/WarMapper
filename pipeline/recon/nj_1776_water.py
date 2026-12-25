"""Today's water for the New Jersey 1776 reconstruction, to pipeline/recon/nj_1776_water.json. Needs the network once; pipeline/recon/nj_1776.py reads the JSON.

  python3 pipeline/recon/nj_1776_water.py [CACHE_FOLDER]

Read from the picture tiles of the US Geological Survey's hydrography map (USGSHydroCached, S274): the sea, the bays, the Hudson and the Delaware at zoom 12 (29 m a pixel), the rivers and creeks as lines at zoom 13.
Wide water (about 320 m and more) is kept where it is joined to the ocean; narrower water only along the tidal rivers and sounds named in NARROW. So the slips and basins of today's harbour, the reservoirs, the
gravel pits beside the Delaware and the canals are left out; the shore itself is today's, with its landfill. A river or creek is the way along the blue between the points given in LINES; across a lake made since
(Carnegie Lake, 1906; the Mercer County lake; the Oradell reservoir) it runs through the middle.
Inside the Trenton map's own water (trenton_1776_water.json) the Delaware is that map's, point for point, so that the two maps' rivers are one line where they lie over each other.
"""
import json, math, os, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import nj_1776_roads as T

OUT = os.path.join(HERE, 'nj_1776_water.json')
if len(sys.argv) > 1: T.CACHE = sys.argv[1]
WIDE = (-76.0, 39.45, -73.2, 41.4)     # west, south, east, north: the ground the terrain covers
NARROW = {'sea': [([(40.500, -74.262), (40.507, -74.290), (40.480, -74.340), (40.492, -74.395), (40.485, -74.425), (40.500, -74.442), (40.5085, -74.4640)], 1900),        # the Raritan to the Landing
                  ([(40.500, -74.255), (40.550, -74.250), (40.565, -74.215), (40.600, -74.200), (40.640, -74.190), (40.648, -74.150), (40.645, -74.100), (40.650, -74.070)], 700),   # Arthur Kill and the Kill van Kull
                  ([(40.700, -74.120), (40.735, -74.120), (40.735, -74.150)], 900), ([(40.710, -74.115), (40.745, -74.090), (40.760, -74.095), (40.800, -74.075), (40.808, -74.040), (40.832, -74.033)], 1500),   # the Passaic below Newark, the Hackensack
                  ([(40.700, -74.010), (40.712, -73.980), (40.740, -73.970), (40.775, -73.940), (40.795, -73.920), (40.800, -73.880)], 700)],        # the East River
          'delaware': [([(39.45, -75.56), (39.60, -75.57), (39.80, -75.42), (39.87, -75.20), (39.95, -75.135)], 5000)]}
DELAWARE = [(39.880, -75.195), (39.950, -75.137), (39.990, -75.060), (40.070, -74.930), (40.120, -74.815), (40.150, -74.725), (40.210, -74.772), (40.300, -74.870), (40.420, -75.060), (40.480, -75.070), (40.560, -75.080), (40.575, -75.190), (40.690, -75.204), (40.770, -75.185), (40.840, -75.080), (40.970, -75.120), (41.080, -74.990), (41.220, -74.870), (41.360, -74.700)]   # its channel, above the port of Philadelphia
LAND = [[(-74.170, 40.703), (-74.146, 40.703), (-74.124, 40.684), (-74.140, 40.664), (-74.170, 40.680)], [(-74.100, 40.690), (-74.074, 40.683), (-74.061, 40.664), (-74.066, 40.658), (-74.085, 40.655), (-74.100, 40.665)]]          # the container port at Newark and Elizabeth and the terminals at Bayonne: land of the 20th century, their basins with it
LINES = {'raritan': [(40.5090, -74.4650), (40.5110, -74.4810), (40.5290, -74.4950), (40.5450, -74.5150), (40.5590, -74.5250), (40.5490, -74.5500), (40.5440, -74.5650), (40.5530, -74.5840), (40.5590, -74.6050), (40.5650, -74.6350), (40.5500, -74.6780), (40.5450, -74.6980)],
         'raritan-north': [(40.5450, -74.6980), (40.5650, -74.6780), (40.6100, -74.6690), (40.6330, -74.6840), (40.6480, -74.6810), (40.6560, -74.6580), (40.6820, -74.6380), (40.7000, -74.6500), (40.7400, -74.6330)],
         'raritan-south': [(40.5450, -74.6980), (40.5290, -74.7050), (40.5200, -74.7290), (40.5030, -74.7450), (40.5070, -74.7800), (40.5200, -74.8030)],
         'millstone': [(40.5440, -74.5650), (40.5300, -74.5890), (40.5170, -74.5780), (40.5000, -74.5870), (40.4720, -74.5720), (40.4500, -74.6050), (40.4390, -74.6180), (40.4210, -74.6320), (40.4000, -74.6290), (40.3780, -74.6180), (40.3700, -74.6215), (40.3430, -74.6310), (40.3300, -74.6230),
                       (40.3230, -74.6150), (40.3050, -74.5770), (40.2920, -74.5400), (40.2940, -74.5290), (40.2800, -74.5000)],
         'stony': [(40.3430, -74.6310), (40.3430, -74.6450), (40.3300, -74.6550), (40.3150, -74.6730), (40.3070, -74.6830), (40.3230, -74.6850), (40.3335, -74.6830), (40.3480, -74.6900), (40.3560, -74.6930), (40.3530, -74.7100), (40.3390, -74.7330), (40.3330, -74.7600), (40.3310, -74.7750), (40.3500, -74.7840), (40.3770, -74.7950), (40.3830, -74.8110)],
         'assunpink': [(40.2640, -74.7130), (40.2690, -74.7070), (40.2700, -74.6800), (40.2660, -74.6550), (40.2630, -74.6300), (40.2350, -74.5800), (40.2180, -74.5600), (40.1980, -74.5400)],
         'miry': [(40.2490, -74.7200), (40.2490, -74.7000), (40.2460, -74.6700), (40.2420, -74.6500), (40.2280, -74.6250), (40.2170, -74.6100)],
         'crosswicks': [(40.1510, -74.7170), (40.1700, -74.7060), (40.1820, -74.7040), (40.1720, -74.6800), (40.1650, -74.6700), (40.1580, -74.6500), (40.1490, -74.6250)],
         'rancocas': [(40.0430, -74.9750), (40.0400, -74.9430), (40.0220, -74.9100), (40.0000, -74.8850), (40.0000, -74.8600), (39.9930, -74.7880), (39.9700, -74.6800)],
         'neshaminy': [(40.0750, -74.9100), (40.1000, -74.9150), (40.1250, -74.9040), (40.1530, -74.9400), (40.1650, -74.9530)],
         'schuylkill': [(39.8900, -75.1950), (39.9430, -75.1990), (39.9680, -75.1870), (40.0040, -75.1950), (40.0230, -75.2150), (40.0700, -75.2700), (40.1100, -75.3500), (40.1300, -75.4500)],
         'passaic': [(40.7360, -74.1550), (40.7400, -74.1640), (40.7700, -74.1560), (40.8200, -74.1400), (40.8550, -74.1230), (40.8650, -74.1100), (40.8830, -74.1270), (40.9300, -74.1350), (40.9400, -74.1500), (40.9130, -74.1820), (40.8900, -74.2150), (40.8870, -74.2400), (40.8990, -74.2750), (40.8900, -74.3380),
                     (40.8500, -74.3300), (40.7750, -74.3500), (40.7350, -74.3760), (40.7170, -74.4020), (40.6850, -74.4520), (40.6700, -74.4700), (40.6600, -74.4950), (40.6510, -74.5200), (40.6660, -74.5330), (40.6900, -74.5270), (40.7050, -74.5170), (40.7300, -74.5400)],
         'hackensack': [(40.8330, -74.0350), (40.8500, -74.0290), (40.8830, -74.0370), (40.9100, -74.0300), (40.9500, -74.0280), (40.9750, -74.0000), (41.0000, -73.9870)],
         'rahway': [(40.6000, -74.2060), (40.6030, -74.2700), (40.6080, -74.2990), (40.6450, -74.2960), (40.7000, -74.3100), (40.7300, -74.3000)]}


def hydro(z, box):
    import cv2, concurrent.futures as cf
    x0, y0 = T.pix(box[3], box[0], z); x1, y1 = T.pix(box[1], box[2], z); X0, Y0, X1, Y1 = (int(v // 256) for v in (x0, y0, x1, y1)); q = [(x, y) for x in range(X0, X1 + 1) for y in range(Y0, Y1 + 1)]; os.makedirs(T.CACHE, exist_ok=True)
    o = np.zeros(((Y1 - Y0 + 1) * 256, (X1 - X0 + 1) * 256), np.uint8)
    with cf.ThreadPoolExecutor(12) as p:
        for (x, y), a in zip(q, p.map(lambda t: T.tile('USGSHydroCached', z, *t), q)):
            if a is None: continue
            o[(y - Y0) * 256:(y - Y0 + 1) * 256, (x - X0) * 256:(x - X0 + 1) * 256] = a[:, :, 3] if a.ndim == 3 and a.shape[2] == 4 else 255
    return o, X0 * 256, Y0 * 256


def wide():
    import cv2
    from shapely.geometry import Polygon, box
    from shapely.ops import unary_union
    z = 12; a, X, Y = hydro(z, WIDE); m = (a > 128).astype(np.uint8); disc = lambda d: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (d, d)); P = lambda pts: np.int32([[T.pix(la, lo, z)[0] - X, T.pix(la, lo, z)[1] - Y] for la, lo in pts]).reshape(-1, 1, 2)
    for q in LAND: cv2.fillPoly(m, [P([(la, lo) for lo, la in q])], 0)
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, disc(3)); big = cv2.morphologyEx(m, cv2.MORPH_OPEN, disc(11)); out = {}
    for k, ways in NARROW.items():
        near = np.zeros_like(m)
        for pts, w in ways: cv2.polylines(near, [P(pts)], False, 1, int(2 * w / 29))
        if k == 'sea': s = cv2.morphologyEx(m & near, cv2.MORPH_OPEN, disc(4)) | big
        else:          # the Delaware: its channel first, then the water within 900 m of it
            from skimage.graph import route_through_array
            d = cv2.distanceTransform(m, cv2.DIST_L2, 3); cost = np.where(m > 0, 1 + 3 / np.maximum(d, .6), 40.0); way = []; own = np.zeros_like(m); Q = [P([q])[0, 0] for q in DELAWARE]
            for p, q in zip(Q, Q[1:]):
                r0, r1, c0, c1 = max(0, min(p[1], q[1]) - 200), max(p[1], q[1]) + 200, max(0, min(p[0], q[0]) - 200), max(p[0], q[0]) + 200; w_, _ = route_through_array(cost[r0:r1, c0:c1], (p[1] - r0, p[0] - c0), (q[1] - r0, q[0] - c0), fully_connected=True, geometric=True); way += [(x + c0, y + r0) for y, x in w_]
            cv2.polylines(own, [np.int32(way).reshape(-1, 1, 2)], False, 1, 62); s = cv2.morphologyEx(m & own, cv2.MORPH_OPEN, disc(3)) | (big & near)
            q = cv2.approxPolyDP(np.int32(way).reshape(-1, 1, 2), 2.0, False)[:, 0, :]; out['channel'] = [list(T.geo(float(x) + X + .5, float(y) + Y + .5, z)[::-1]) for x, y in q]; on = np.zeros_like(m); cv2.polylines(on, [np.int32(way).reshape(-1, 1, 2)], False, 1, 4); s |= on
        n, lab, st, _ = cv2.connectedComponentsWithStats(s)
        ids = {int(lab[y, x]) for x, y in ([P([(40.35, -73.6)])[0, 0]] if k == 'sea' else way)}
        s = np.isin(lab, [i for i in ids if i]).astype(np.uint8); s = (cv2.GaussianBlur(s.astype(np.float32), (0, 0), 1.6 if k == 'sea' else 1.2) > .5).astype(np.uint8); cs, h = cv2.findContours(s, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE); polys = []
        for i, c in enumerate(cs):
            if h[0][i][3] != -1 or cv2.contourArea(c) < 150: continue
            ring = lambda c: [T.geo(float(x) + X + .5, float(y) + Y + .5, z)[::-1] for x, y in cv2.approxPolyDP(c, 1.1, True)[:, 0, :]]
            r = ring(c); holes = [ring(cs[j]) for j in range(len(cs)) if h[0][j][3] == i and cv2.contourArea(cs[j]) > (90 if k == 'sea' else 14)]; holes = [q for q in holes if len(q) > 3]
            if len(r) > 3: polys.append(Polygon(r, holes).buffer(0))
        out[k] = unary_union(polys).intersection(box(*WIDE))
    t = json.load(open(os.path.join(HERE, 'trenton_1776_water.json')))['river']; tr = Polygon(t[0], t[1:]).buffer(0); b = tr.bounds
    d = out['delaware'].difference(box(*b)); out['delaware'] = unary_union([d.buffer(4e-6, join_style=2), tr]); print('the Trenton map\'s river: %.3f to %.3f N' % (b[1], b[3]))
    return out


def lines():
    import cv2
    from skimage.graph import route_through_array
    z = 13; out = {}
    for k, pts in LINES.items():
        la, lo = [p[0] for p in pts], [p[1] for p in pts]; a, X, Y = hydro(z, (min(lo) - .02, min(la) - .015, max(lo) + .02, max(la) + .015)); blue = (a > 70).astype(np.uint8); d = cv2.distanceTransform(blue, cv2.DIST_L2, 3); cost = np.where(blue > 0, 1 + 1.5 / np.maximum(d, .6), 30.0); P = []
        for q in pts:
            x, y = T.pix(*q, z); x, y = int(x - X), int(y - Y); w = 45; y0, x0 = max(0, y - w), max(0, x - w); yy, xx = np.nonzero(blue[y0:y + w, x0:x + w])
            if len(yy): j = np.argmin((yy + y0 - y) ** 2 + (xx + x0 - x) ** 2); y, x = y0 + yy[j], x0 + xx[j]
            P.append((int(y), int(x)))
        way = []
        for p, q in zip(P, P[1:]):
            r0, r1, c0, c1 = max(0, min(p[0], q[0]) - 170), max(p[0], q[0]) + 170, max(0, min(p[1], q[1]) - 170), max(p[1], q[1]) + 170
            s, _ = route_through_array(cost[r0:r1, c0:c1], (p[0] - r0, p[1] - c0), (q[0] - r0, q[1] - c0), fully_connected=True, geometric=True); way += [(x + c0, y + r0) for y, x in s][(1 if way else 0):]
        q = cv2.approxPolyDP(np.array(way, np.int32).reshape(-1, 1, 2), 1.4, False)[:, 0, :]; out[k] = [list(T.geo(float(x) + X + .5, float(y) + Y + .5, z)[::-1]) for x, y in q]; print('%-14s %4d points; off the blue %.0f%%' % (k, len(q), 100 * np.mean([blue[y, x] == 0 for x, y in way])), flush=True)
    return out


if __name__ == '__main__':
    from shapely.geometry import mapping
    W = wide(); r = lambda g: json.loads(json.dumps(mapping(g)), parse_float=lambda v: round(float(v), 6))
    json.dump({'note': 'Written by pipeline/recon/nj_1776_water.py from the USGS hydrography tiles (S274).', 'sea': r(W['sea']), 'delaware': r(W['delaware']), 'channel': W['channel'], 'lines': lines()}, open(OUT, 'w'), separators=(',', ':'))
    print(os.path.getsize(OUT), 'bytes')
