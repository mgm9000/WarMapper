"""The independent test of Warren's fit: where his roads fall against today's, square to the road (25 Dec 2026). Prints the figures kept as ROAD_TEST in gettysburg_warren_fits.py.

  python3 pipeline/georef/gettysburg_road_test.py <warren.jpg> [<folder of the park's layers>]

<warren.jpg> is the full scan, 8,878 x 9,845 pixels (tile.loc.gov, service:gmd:gmd382:g3824:g3824g:cw0353500). Along 27 roads that keep their names, every 60 m, the two lines he draws beside a road (or the park's two fences) are
looked for up to 70 m either way. None of these places took part in the fit. A place counts only where the pair of lines stands out clearly (about three in four do).
"""
import json, os, sys
import cv2, numpy as np
from scipy.ndimage import map_coordinates
from shapely.geometry import LineString
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); sys.path.insert(0, HERE)
import gettysburg_warren_fits as F, gettysburg_unit_shift as S

HIST=['Chambersburg Road', 'Mummasburg Road', 'Biglerville Road', 'Old Harrisburg Road', 'Hunterstown Road', 'York Road', 'Hanover Road', 'Baltimore Pike', 'Taneytown Road', 'Emmitsburg Road', 'Fairfield Road', 'Herrs Ridge Road', 'Old Mill Road', 'Table Rock Road', 'Knoxlyn Road', 'Wheatfield Road', 'Millerstown Road', 'Granite Schoolhouse Lane', 'Blacksmith Shop Road', 'Highland Avenue Road', 'Black Horse Tavern Road', 'Shealer Road', 'Goulden Road', 'Sachs Road', 'Willoughby Run Road', 'Pumping Station Road', 'Red Rock Road']
X0, Y0, X1, Y1, MPP = -5150, -5750, 3150, 3050, 1.5          # the ground looked at, in metres about the Diamond, and the size of a cell


def roads():
    for k, c, n, s in json.load(open(os.path.join(ROOT, 'playbacks', 'gettysburg', 'battle.json'), encoding='utf-8'))['base']['lines']:
        if k == 'road' and n in HIST: p = S.unpack(s); yield n, LineString(F.xy(p[:, 1], p[:, 0]))


def ink(scan):
    """Warren's sheet laid on the ground, dark lines bright."""
    st = 60; gx, gy = np.arange(X0, X1 + st, st), np.arange(Y1, Y0 - st, -st); GX, GY = np.meshgrid(gx, gy); ll = F.latlon(np.c_[GX.ravel(), GY.ravel()]); V = F.ground_to_warren(ll[:, 0], ll[:, 1]).reshape(GX.shape + (2,)).astype(np.float32)
    w, h = int((X1 - X0) / MPP), int((Y1 - Y0) / MPP); MX, MY = np.meshgrid(((np.arange(w) + .5) * MPP / st).astype(np.float32), ((np.arange(h) + .5) * MPP / st).astype(np.float32)); M = cv2.remap(V, MX, MY, cv2.INTER_LINEAR)
    g = cv2.remap(scan, M[..., 0], M[..., 1], cv2.INTER_LINEAR, borderValue=255); return np.clip((cv2.medianBlur(g, 51).astype(int) - g) * 2, 0, 255).astype(np.uint8)


def fences(folder):
    im = np.zeros((int((Y1 - Y0) / MPP), int((X1 - X0) / MPP)), np.uint8)
    for r, parts in S.layer(folder, 'fenall63'):
        for p in parts: cv2.polylines(im, [np.int32((p - [X0, Y1]) / [MPP, -MPP] * 16)], False, 255, 2, cv2.LINE_AA, 4)
    return im


def stations(I, seg=160, step=60, D=70):
    out = []; ds = np.arange(-D, D + .1, 1.5); J = cv2.GaussianBlur(I, (0, 0), 1.0).astype(np.float32)
    for n, g in roads():
        L = g.length
        for s in np.arange(seg / 2, L - seg / 2 + 1e-6, step) if L >= seg else ([L / 2] if L > 90 else []):
            h = min(seg, L) / 2; a, b, m = g.interpolate(s - h), g.interpolate(s + h), g.interpolate(s); v = np.array([b.x - a.x, b.y - a.y]); l = np.hypot(*v); v /= l; c = np.array([a.x + b.x, a.y + b.y]) / 2
            if np.hypot(c[0] - m.x, c[1] - m.y) > 4 or l < .97 * 2 * h: continue          # straight stretches only
            nn = np.array([-v[1], v[0]]); t = np.arange(-h, h + .1, 3); P = c + t[:, None, None] * v + ds[None, :, None] * nn
            if not ((P[..., 0] > X0) & (P[..., 0] < X1) & (P[..., 1] > Y0) & (P[..., 1] < Y1)).all(): continue
            q = map_coordinates(J, [(Y1 - P[..., 1]) / MPP, (P[..., 0] - X0) / MPP], order=1).mean(0) / 255; i = np.arange(len(ds)); z = np.max([np.minimum(np.interp(i - k / 1.5, i, q, left=0), np.interp(i + k / 1.5, i, q, right=0)) - .5 * q for k in (6, 7.5, 9, 10.5, 12)], 0)
            j = int(z.argmax()); w = z.copy(); w[max(0, j - 6):j + 7] = -1
            if z[j] > .22 and z[j] - w.max() > .06: out.append((*c, *nn, ds[j]))
    return np.array(out)


def table(o):
    x, y, d = o[:, 0], o[:, 1], np.abs(o[:, 4]); side = {'all': d == d, 'north': y > 200, 'south': y < -2500, 'west': x < -2500, 'east': x > 800, 'sample': (x > -3760) & (x < -350) & (y > -660) & (y < 2120)}
    return {k: dict(stations=int(m.sum()), median_m=round(float(np.median(d[m])), 1), p90_m=round(float(np.percentile(d[m], 90)), 1)) for k, m in side.items()}


if __name__ == '__main__':
    im = cv2.imread(sys.argv[1], 0); assert im is not None and im.shape == (9845, 8878), 'needs the 8,878 x 9,845 scan'
    print('Warren', table(stations(ink(im))))
    if len(sys.argv) > 2: print("the park's fences, corrected", table(stations(fences(sys.argv[2]))))
