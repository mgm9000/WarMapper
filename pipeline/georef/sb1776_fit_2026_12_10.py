"""Sayer & Bennett, The Theatre of War in North America (London, 1776; S241) fitted to the ground (HIST 340 Greene preview, Session 2, 10 Dec 2026).

  python3 -I pipeline/georef/sb1776_fit_2026_12_10.py                 writes pipeline/georef/sb1776_fit.json and prints the error by region
  python3 -I pipeline/georef/sb1776_fit_2026_12_10.py --picture SCAN  also writes playbacks/greene-operational-brief/sayer-bennett-1776-fitted.webp

SCAN is the full scan from Mount Vernon's IIIF service: https://cdm16829.contentdm.oclc.org/iiif/2/p16829coll42:2/full/full/0/default.jpg
(7339 by 9779 px; Richard H. Brown Revolutionary War Map Collection; rights statement "No Known Copyright", rightsstatements.org NKC 1.0).

The map's projection. The graticule (pipeline/georef/sb1776_graticule.json) shows straight, evenly spaced parallels, 194.2 px to a degree
of latitude (about 0.57 km a pixel), and curved meridians whose spacing falls with the cosine of the latitude: 169 px to a degree of
longitude at 28 N, 156 at 35 N, 146 at 40 N. That is the sinusoidal (Sanson-Flamsteed) projection, much used for continents in the
18th century. Fitted to the four traced parallels (30, 35, 40, 45 N) and six meridian crossings, it holds the parallels to 4 px (sd) and
the crossings to 6 px (3.5 km); its central meridian is 79.5 W of London; east-west it is 2% narrower than north-south (the paper, or the
engraver's degree). So the projection is known, and is undone exactly first: every pixel gets the latitude and longitude the map itself
gives it.

The map's error. Laid on the ground by its own graticule, the controls fall a median 24 km from their sites (6 to 72 km): this is the
drawing's error, not the projection's, and it differs from region to region (New England 40 to 72 km out to the east, the Chesapeake 6
to 36 km, the Carolinas coast 6 to 24 km). A single transform cannot take it out.

The fit. A thin-plate spline with a plane (as for Mouzon, pipeline/georef/sc_mouzon_fit.py) moves the map's own coordinates onto the
ground at 29 controls: 20 towns (Natural Earth populated places, S136, or the workbook's own places) and 9 capes (Natural Earth coastline,
S136), each read by eye on 2.5x views of the scan. It is smoothed (each control may be missed by about a third of its uncertainty) so the
ground bends with the map's error at the scale of a region, not round each control. Left out in turn, a control is found again a median
16 km from its site (2 to 40 km). Where the map has no controls (the mountains, the Ohio country, Georgia south of Augusta) the fit falls
back on the graticule and the nearest controls; the scan is good there only to the map's own error, 25 to 70 km.

What the fit is for. (1) The fitted scan in the map details (the i button). (2) The roads of the reconstruction seaboard-1776, which are
traced on the scan and carried to the ground by this fit, then joined to the towns they serve (pipeline/recon/seaboard_1776_2026_12_10.py).
The coast and rivers of the reconstruction are today's courses, which Sayer & Bennett's lines cannot improve at this scale (about
1:7,500,000).
"""
import json, math, os, sys
import numpy as np
from scipy.interpolate import RBFInterpolator
from scipy.optimize import least_squares

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
GRAT = json.load(open(os.path.join(HERE, 'sb1776_graticule.json')))
OUT = os.path.join(HERE, 'sb1776_fit.json')
LAT0, LON0 = 37.0, -77.0
KX, KY = 111.32 * math.cos(math.radians(LAT0)), 110.9
SMOOTHING = 8.0

# name, scan x, scan y, lat, lon, where the site comes from, uncertainty in km (the reading on the scan and the site together), region
CONTROLS = [
 ['Boston (the city mark)', 4284, 2683, 42.3319, -71.072, 'Natural Earth populated places (S136)', 8, 'New England'],
 ['Providence (the city mark)', 4230, 2754, 41.823, -71.4169, 'Natural Earth populated places (S136)', 6, 'New England'],
 ['Newport', 4264, 2840, 41.4904, -71.3134, 'Natural Earth populated places (S136)', 6, 'New England'],
 ['Hartford', 4082, 2766, 41.772, -72.6819, 'Natural Earth populated places (S136)', 6, 'New England'],
 ['Albany', 3905, 2593, 42.6537, -73.7576, 'Natural Earth populated places (S136)', 8, 'New York'],
 ['Cape Cod (Race Point)', 4452, 2706, 42.086062, -70.19222, 'Natural Earth coastline (S136): the hook\'s north point', 8, 'New England'],
 ['Montauk Point', 4186, 2906, 41.071723, -71.857411, 'Natural Earth coastline (S136): the east end of Long Island', 5, 'New York'],
 ['New York (the tip of Manhattan)', 3851, 2987, 40.7075, -74.0113, 'Natural Earth populated places (S136), at the 1776 town', 6, 'New York'],
 ['Philadelphia (the city mark)', 3668, 3127, 39.9459, -75.1798, 'Natural Earth populated places (S136)', 5, 'Pennsylvania and New Jersey'],
 ['Lancaster', 3522, 3136, 40.0378, -76.3058, 'Natural Earth populated places (S136)', 5, 'Pennsylvania and New Jersey'],
 ['York, Pennsylvania', 3467, 3144, 39.9629, -76.728, 'Natural Earth populated places (S136)', 5, 'Pennsylvania and New Jersey'],
 ['Cape May', 3718, 3336, 38.924384, -74.944244, 'Natural Earth coastline (S136): the south point of New Jersey', 5, 'Pennsylvania and New Jersey'],
 ['Cape Henlopen', 3700, 3400, 38.807592, -75.092475, 'Natural Earth coastline (S136)', 8, 'Chesapeake'],
 ['Baltimore', 3506, 3243, 39.2815, -76.6146, 'Natural Earth populated places (S136)', 8, 'Chesapeake'],
 ['Annapolis', 3467, 3335, 38.9783, -76.4925, 'Natural Earth populated places (S136)', 4, 'Chesapeake'],
 ['Alexandria', 3356, 3337, 38.8043, -77.0552, 'Natural Earth populated places (S136)', 4, 'Chesapeake'],
 ['Falmouth (Fredericksburg, across the river)', 3301, 3460, 38.3035, -77.4608, 'Natural Earth populated places (S136): Fredericksburg', 5, 'Chesapeake'],
 ['Cape Charles', 3576, 3650, 37.112222, -75.928602, 'Natural Earth coastline (S136): the south point of the Eastern Shore', 8, 'Chesapeake'],
 ['Cape Henry', 3554, 3716, 36.911959, -75.98893, 'Natural Earth coastline (S136)', 6, 'Chesapeake'],
 ['Westham (Richmond lies 9 km below it)', 3286, 3612, 37.53139, -77.41972, 'workbook Labels (sc-orientation: Richmond)', 10, 'Southside Virginia'],
 ['Petersburg', 3290, 3675, 37.22583, -77.38778, 'workbook Labels (sc-orientation: Petersburg)', 4, 'Southside Virginia'],
 ['Norfolk', 3494, 3730, 36.85, -76.28, 'Natural Earth populated places (S136)', 5, 'Southside Virginia'],
 ['Hillsborough (Occaneechee on the map)', 3078, 3920, 36.0736, -79.0956, 'workbook (greene-carolina-campaign CGP03; NRHP 73001363)', 6, 'The Carolinas'],
 ['Cape Hatteras', 3626, 4076, 35.260199, -75.515614, 'Natural Earth coastline (S136): the elbow of the Outer Banks', 5, 'The Carolinas'],
 ['Cape Lookout', 3460, 4206, 34.589057, -76.530629, 'Natural Earth coastline (S136)', 5, 'The Carolinas'],
 ['Cape Fear', 3283, 4327, 33.847968, -77.96996, 'Natural Earth coastline (S136)', 5, 'The Carolinas'],
 ['Camden (Fredericksburg Township on the map)', 2870, 4280, 34.23422, -80.60403, 'workbook (sc-orientation SCP15)', 6, 'The Carolinas'],
 ['Georgetown', 3142, 4443, 33.37444, -79.29389, 'workbook (sc-orientation SCP09)', 6, 'The Carolinas'],
 ['Augusta (with Fort Moore across the river)', 2712, 4462, 33.4608, -81.985, 'Natural Earth populated places (S136)', 6, 'Georgia'],
]


def sinusoidal():
    """The map's projection, fitted to its graticule: x = x0 + kx (l0 - lon_W) cos(lat), y = y0 - ky lat, turned by rot."""
    par = {int(k): np.array(v, float) for k, v in GRAT['parallels'].items()}; mer = {(a, b): (x, y) for a, b, x, y in GRAT['meridian_points']}
    def fwd(p, lat, lonw):
        x0, y0, kx, ky, l0, rot = p; u = kx * (l0 - lonw) * np.cos(np.radians(lat)); v = -ky * lat; c, s = np.cos(rot), np.sin(rot)
        return x0 + c * u - s * v, y0 + s * u + c * v
    def res(p):
        x0, y0, kx, ky, l0, rot = p; c, s = np.cos(rot), np.sin(rot); out = []
        for lat, P in par.items(): out += list(-s * (P[:, 0] - x0) + c * (P[:, 1] - y0) + ky * lat)
        for (lat, lonw), (x, y) in mer.items(): mx, my = fwd(p, lat, lonw); out += [(mx - x) * 3, (my - y) * 3]
        return np.array(out)
    p = least_squares(res, [2974, 4114 + 189 * 35, 189, 189, 80, 0]).x
    r = res(p); n = sum(len(v) for v in par.values())
    return p, {'parallels_sd_px': round(float(r[:n].std()), 1), 'crossings_px': [round(float(np.hypot(r[n + 2 * i], r[n + 2 * i + 1]) / 3), 1) for i in range(len(mer))]}


P, GSTAT = sinusoidal()


def map_ll(x, y):
    """The latitude and longitude (east positive) that the map's own graticule gives a pixel."""
    x0, y0, kx, ky, l0, rot = P; c, s = np.cos(rot), np.sin(rot)
    dx, dy = np.asarray(x, float) - x0, np.asarray(y, float) - y0
    u = c * dx + s * dy; v = -s * dx + c * dy; lat = -v / ky
    return lat, -(l0 - u / (kx * np.cos(np.radians(lat))))


def km(lat, lon): return np.c_[(np.asarray(lon, float) - LON0) * KX, (np.asarray(lat, float) - LAT0) * KY]
def ll(k): k = np.atleast_2d(k); return k[:, 1] / KY + LAT0, k[:, 0] / KX + LON0


def correction(idx=None):
    C = CONTROLS if idx is None else [CONTROLS[i] for i in idx]
    M = km(*map_ll([c[1] for c in C], [c[2] for c in C])); T = km([c[3] for c in C], [c[4] for c in C]); SD = np.array([c[6] for c in C], float)
    return RBFInterpolator(M, T - M, kernel='thin_plate_spline', smoothing=SD ** 2 * SMOOTHING, degree=1)


COR = correction()


def to_ground(pts):
    """Scan pixels [[x, y], ...] to [[lon, lat], ...] on the ground."""
    pts = np.asarray(pts, float); M = km(*map_ll(pts[:, 0], pts[:, 1])); la, lo = ll(M + COR(M))
    return [[round(float(a), 6), round(float(b), 6)] for a, b in zip(lo, la)]


def report():
    out = []; M = km(*map_ll([c[1] for c in CONTROLS], [c[2] for c in CONTROLS])); T = km([c[3] for c in CONTROLS], [c[4] for c in CONTROLS])
    held = np.hypot(*(M + COR(M) - T).T)
    for i, c in enumerate(CONTROLS):
        f = correction([j for j in range(len(CONTROLS)) if j != i]); lo = float(np.hypot(*(M[i] + f(M[i:i + 1])[0] - T[i])))
        out.append({'name': c[0], 'scan': [c[1], c[2]], 'site': [c[4], c[3]], 'site_from': c[5], 'sd_km': c[6], 'region': c[7],
                    'graticule_km': round(float(np.hypot(*(M[i] - T[i]))), 1), 'held_km': round(float(held[i]), 1), 'left_out_km': round(lo, 1)})
    reg = {}
    for r in out: reg.setdefault(r['region'], []).append(r)
    by = {k: {'controls': len(v), 'graticule_km': [min(x['graticule_km'] for x in v), max(x['graticule_km'] for x in v)],
              'left_out_km': [min(x['left_out_km'] for x in v), max(x['left_out_km'] for x in v)],
              'left_out_median_km': round(float(np.median([x['left_out_km'] for x in v])), 1)} for k, v in reg.items()}
    return out, by


def picture(scan, sheet, width=3000):
    """The scan resampled onto the ground (Web Mercator) over `sheet`, for the map details."""
    from PIL import Image
    from scipy.ndimage import map_coordinates
    from scipy.interpolate import RBFInterpolator as R
    Image.MAX_IMAGE_PIXELS = None
    W, S, E, N = sheet
    # the inverse, ground to scan: from a grid of scan pixels carried to the ground
    gx, gy = np.meshgrid(np.arange(1500, 6200, 60), np.arange(1300, 5500, 60)); G = np.c_[gx.ravel(), gy.ravel()]
    g = np.array(to_ground(G)); ok = (g[:, 0] > W - 3) & (g[:, 0] < E + 3) & (g[:, 1] > S - 3) & (g[:, 1] < N + 3)
    inv = R(km(g[ok, 1], g[ok, 0]), G[ok].astype(float), kernel='thin_plate_spline', smoothing=1.0, degree=1, neighbors=200)
    my = lambda lat: math.log(math.tan(math.pi / 4 + math.radians(lat) / 2))
    w = width; h = int(round(w * (my(N) - my(S)) / math.radians(E - W)))
    step = 12; cx = np.arange(0, w + step, step); cy = np.arange(0, h + step, step)
    lon = W + (E - W) * cx / w; lat = np.degrees(2 * np.arctan(np.exp(my(N) - (my(N) - my(S)) * cy / h)) - math.pi / 2)
    LO, LA = np.meshgrid(lon, lat); Q = inv(km(LA.ravel(), LO.ravel())); QX = Q[:, 0].reshape(LO.shape); QY = Q[:, 1].reshape(LO.shape)
    from scipy.interpolate import RegularGridInterpolator as RGI
    fx = RGI((cy, cx), QX); fy = RGI((cy, cx), QY)
    src = np.asarray(Image.open(scan).convert('RGB')); out = np.zeros((h, w, 4), np.uint8)
    for r0 in range(0, h, 400):
        yy, xx = np.mgrid[r0:min(h, r0 + 400), 0:w]; pts = np.c_[yy.ravel(), xx.ravel()]
        X = fx(pts).reshape(yy.shape); Y = fy(pts).reshape(yy.shape)
        for k in range(3): out[r0:r0 + yy.shape[0], :, k] = map_coordinates(src[..., k], [Y, X], order=1, cval=255)
        # the map's own frame: the neatline (x 560 to 6645, y 470 to 5440), less Evans's table of distances in the sea, south-east of its
        # diagonal edge (scan 3665,4905 to 5400,3420), whose numbers would read as the sea's
        table = (X > 3640) & (Y > 4905 - (X - 3665) * 0.856 - 8)
        out[r0:r0 + yy.shape[0], :, 3] = np.where((X > 565) & (X < 6640) & (Y > 475) & (Y < 5435) & ~table, 255, 0)
    os.makedirs(os.path.join(ROOT, 'playbacks', 'greene-operational-brief'), exist_ok=True)
    f = os.path.join(ROOT, 'playbacks', 'greene-operational-brief', 'sayer-bennett-1776-fitted.webp')
    Image.fromarray(out, 'RGBA').save(f, quality=72, method=6)
    return {'file': os.path.relpath(f, ROOT), 'corners': [[W, N], [E, N], [E, S], [W, S]], 'size': [w, h], 'bytes': os.path.getsize(f)}


if __name__ == '__main__':
    rows, by = report()
    res = {'made': '2026-12-10', 'scan': 'https://cdm16829.contentdm.oclc.org/iiif/2/p16829coll42:2 (7339 x 9779)', 'source_id': 'S241',
           'projection': {'kind': 'sinusoidal', 'x0': round(P[0], 2), 'y0': round(P[1], 2), 'px_per_deg_lon_at_equator': round(P[2], 3),
                          'px_per_deg_lat': round(P[3], 3), 'central_meridian_W': round(P[4], 3), 'rotation_rad': round(P[5], 5), **GSTAT},
           'fit': {'method': 'the graticule (sinusoidal), then a thin-plate spline with a plane on the controls, in km about 37 N 77 W',
                   'smoothing': SMOOTHING, 'note': 'smoothing is applied as sd_km**2 * smoothing'},
           'by_region': by, 'controls': rows}
    for i, a in enumerate(sys.argv):
        if a == '--picture':
            sheet = json.load(open(os.path.join(ROOT, 'data', 'recon', 'seaboard-1776.geojson')))['sheet'] if os.path.exists(os.path.join(ROOT, 'data', 'recon', 'seaboard-1776.geojson')) else [-85.0, 30.8, -69.8, 42.6]
            res['picture'] = picture(sys.argv[i + 1], sheet)
    json.dump(res, open(OUT, 'w'), indent=1)
    print(json.dumps(GSTAT)); print(json.dumps(by, indent=1)); print('median left out %.1f km' % np.median([r['left_out_km'] for r in rows]))
    if 'picture' in res: print(res['picture'])
