"""Today's water for the Trenton 1776 reconstruction, to pipeline/recon/trenton_1776_water.json. Needs the network once; pipeline/recon/trenton_1776.py reads the JSON.

  python3 pipeline/recon/trenton_1776_water.py [CACHE_FOLDER]

The Delaware's banks and islands and the lines of the creeks, read from the picture tiles of the US Geological Survey's hydrography map (USGSHydroCached, S274): the river at zoom 14 (7 m a pixel),
the creeks at zoom 15 (3.6 m). The canals, lakes, gravel pits and docks are left off: only water at least about 90 m wide (at McKonkey's Ferry 35 m, for the channel behind the island) and joined to the river is kept as river, and a creek is a path
along the blue from its mouth to a point upstream (CREEKS). The river's course is today's, used because the maps of the time are too loose for its banks: Erskine draws them freehand between surveyed points."""
import json, math, os, subprocess, sys, io
import concurrent.futures as cf
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, 'trenton_1776_water.json'); CACHE = sys.argv[1] if len(sys.argv) > 1 else '/tmp/trenton-tiles'
URL = 'https://basemap.nationalmap.gov/arcgis/rest/services/USGSHydroCached/MapServer/tile/%d/%d/%d'
RIVER = (-75.04, 40.07, -74.59, 40.44); FIELD = (-74.98, 40.17, -74.69, 40.345)     # west, south, east, north
CREEKS = {'jacobs': [(40.2783, -74.8551), (40.2908, -74.8404), (40.3010, -74.8335), (40.3080, -74.8330), (40.3171, -74.8375), (40.3340, -74.8380)],
          'jacobs-branch': [(40.2908, -74.8404), (40.2893, -74.8320), (40.2880, -74.8225)],
          'gold': [(40.2432, -74.8223), (40.2500, -74.8137), (40.2575, -74.8080), (40.2645, -74.8050)],
          'shabakunk': [(40.2497, -74.7192), (40.2540, -74.7260), (40.2537, -74.7418), (40.2515, -74.7495), (40.2630, -74.7517), (40.2620, -74.7655), (40.2720, -74.7735)],
          'shabakunk-west': [(40.2515, -74.7495), (40.2434, -74.7640), (40.2500, -74.7790), (40.2640, -74.7930), (40.2745, -74.7990)],
          'shabakunk-little': [(40.2700, -74.7125), (40.2790, -74.7190), (40.2752, -74.7335), (40.2805, -74.7400)],
          'assunpink': [(40.2163, -74.7702), (40.2180, -74.7641), (40.2177, -74.7597), (40.2196, -74.7540), (40.2315, -74.7420), (40.2400, -74.7345), (40.2497, -74.7192), (40.2640, -74.7130)]}


def pix(lat, lon, z): n = 256 * 2 ** z; return (lon + 180) / 360 * n, (1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * n
def geo(x, y, z): n = 256 * 2 ** z; return [round(x / n * 360 - 180, 6), round(math.degrees(math.atan(math.sinh(math.pi * (1 - 2 * y / n)))), 6)]


def mosaic(z, box):
    x0, y0 = pix(box[3], box[0], z); x1, y1 = pix(box[1], box[2], z); X0, Y0, X1, Y1 = (int(v // 256) for v in (x0, y0, x1, y1)); os.makedirs(CACHE, exist_ok=True)
    def get(q):
        f = os.path.join(CACHE, 'hydro-%d-%d-%d.png' % (z, *q))
        for _ in range(4):
            if os.path.exists(f) and os.path.getsize(f) > 100: break
            subprocess.run(['curl', '-sf', '-m', '40', '-o', f, URL % (z, q[1], q[0])])
        return q, Image.open(f).convert('RGBA')
    o = Image.new('RGBA', ((X1 - X0 + 1) * 256, (Y1 - Y0 + 1) * 256))
    with cf.ThreadPoolExecutor(8) as p:
        for (x, y), im in p.map(get, [(x, y) for x in range(X0, X1 + 1) for y in range(Y0, Y1 + 1)]): o.paste(im, ((x - X0) * 256, (y - Y0) * 256))
    return np.asarray(o), X0 * 256, Y0 * 256


def river():
    import cv2
    z = 14; a, X, Y = mosaic(z, RIVER); m = (a[:, :, 3] > 128).astype(np.uint8); disc = lambda d: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (d, d))
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, disc(5)); fine = cv2.morphologyEx(m, cv2.MORPH_OPEN, disc(5)); m = cv2.morphologyEx(m, cv2.MORPH_OPEN, disc(13))
    (x0, y0), (x1, y1) = pix(40.3035, -74.884, z), pix(40.2935, -74.8716, z); q = np.s_[int(y0 - Y):int(y1 - Y), int(x0 - X):int(x1 - X)]; m[q] |= fine[q]          # off the Pennsylvania bank at McKonkey's Ferry the narrow channel behind the island counts too
    n, lab, st, _ = cv2.connectedComponentsWithStats(m)
    m = (lab == 1 + int(np.argmax(st[1:, 4]))).astype(np.uint8)
    m = (cv2.GaussianBlur(m.astype(np.float32), (0, 0), 2.2) > .5).astype(np.uint8); cs, h = cv2.findContours(m, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
    big = max(range(len(cs)), key=lambda i: cv2.contourArea(cs[i])); keep = [big] + [i for i in range(len(cs)) if h[0][i][3] == big and cv2.contourArea(cs[i]) > 60]      # the river, and its islands of about 3,000 square metres and more
    out = []
    for i in keep:
        q = cv2.approxPolyDP(cs[i], .8, True)[:, 0, :]; r = [geo(float(x) + X + .5, float(y) + Y + .5, z) for x, y in q]
        if len(r) > 3: out.append(r + [r[0]])
    return out


def creeks():
    from skimage.graph import route_through_array
    import cv2
    z = 15; a, X, Y = mosaic(z, FIELD); blue = (a[:, :, 3] > 70).astype(np.uint8); d = cv2.distanceTransform(blue, cv2.DIST_L2, 3); cost = np.where(blue > 0, 1 + 1.5 / np.maximum(d, .6), 45.0); out = {}
    for k, pts in CREEKS.items():
        P = []
        for i, (la, lo) in enumerate(pts):          # each point is moved to the nearest blue within 60 pixels
            x, y = pix(la, lo, z); x -= X; y -= Y; x, y = int(x), int(y); w = 60; s = blue[max(0, y - w):y + w, max(0, x - w):x + w]; yy, xx = np.nonzero(s)
            if len(yy): j = np.argmin((yy - min(w, y)) ** 2 + (xx - min(w, x)) ** 2); y, x = max(0, y - w) + yy[j], max(0, x - w) + xx[j]
            P.append((int(y), int(x)))
        way = []
        for a0, b0 in zip(P, P[1:]):
            r0, r1 = max(0, min(a0[0], b0[0]) - 150), max(a0[0], b0[0]) + 150; c0, c1 = max(0, min(a0[1], b0[1]) - 150), max(a0[1], b0[1]) + 150
            q, _ = route_through_array(cost[r0:r1, c0:c1], (a0[0] - r0, a0[1] - c0), (b0[0] - r0, b0[1] - c0), fully_connected=True, geometric=True); way += [(x + c0, y + r0) for y, x in q][(1 if way else 0):]
        q = cv2.approxPolyDP(np.array(way, np.int32).reshape(-1, 1, 2), 1.3, False)[:, 0, :]; dry = np.mean([blue[y, x] == 0 for x, y in way]); out[k] = [geo(float(x) + X + .5, float(y) + Y + .5, z) for x, y in q]
        print('creek', k, len(q), 'points; off the blue (roads, names, culverts): %.0f%%' % (100 * dry))
    return out


if __name__ == '__main__':
    R = river(); C = creeks(); json.dump({'note': 'Written by pipeline/recon/trenton_1776_water.py from the USGS hydrography tiles (S274).', 'river': R, 'creeks': C}, open(OUT, 'w'), separators=(',', ':'))
    print('river', len(R[0]), 'points,', len(R) - 1, 'islands;', os.path.getsize(OUT), 'bytes')
