"""Warren's survey map of the Gettysburg field laid on today's ground (25 Dec 2026), to gettysburg_warren_fits.json. No network, no pictures: every reading is written below.

  python3 pipeline/georef/gettysburg_warren_fits.py        writes the JSON and prints the errors

The sheet: G. K. Warren, "Battle field of Gettysburg", 1:12,000, Library of Congress 99448794 (cw0353500), 8,878 x 9,845 pixels. Surveyed 1868 to 1869, revised 1873.

1. POINTS. 34 road junctions, bridges and standing buildings, read off the scan (left) and off today's ground: the junctions and bridges from OpenStreetMap (S39's source; battle.json `base`), the buildings
   from the USDA aerial photograph (USGS National Map). Each is tested by leaving it out. One shift, turn and scale leaves about 20 m; the sheet needs a gentle bend as well (`warp`).
2. ROADS, the independent test (gettysburg_road_test.py; its figures are ROAD_TEST). The two lines Warren draws beside a road were looked for every 60 m along 27 roads that keep their names, square to the road.
3. PARK. The Park Service's 1863 layers are on the 1927 grid. park(lon, lat) takes them off it and then takes out what is left against today's roads (560 stations, 3.6 m at the median after it).
4. LINK. Bachelder's 1876 sheet is printed on the same engraving. bachelder_to_warren(x, y) carries a pixel of his scan to Warren's (2,532 matched details; 500 held out: 2.8 px median, 8 px at the 90th percentile).

Why the old fit of the 1876 map was stretched. Its two western control points were given to the nearest second of arc, and are not where the buildings stand: Schmucker Hall is 38 m, and Pennsylvania Hall 42 m,
north-east or east of the figures used (D-468).
"""
import json, math, os
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, 'gettysburg_warren_fits.json')
LAT0, LON0 = 39.8309, -77.2311                       # the Diamond, as in gettysburg_georef.py
_p = math.radians(LAT0); MLAT = 111132.92 - 559.82 * math.cos(2 * _p) + 1.175 * math.cos(4 * _p); MLON = 111412.84 * math.cos(_p) - 93.5 * math.cos(3 * _p)
SMOOTH = 1.0
# name, pixel x, pixel y on Warren's scan, latitude, longitude
POINTS = [
    ('Chambersburg Pike and Knoxlyn Road', 1013, 1600, 39.850920, -77.280780),
    ('Chambersburg Pike and Herrs Ridge Road, at Herr Tavern', 2661, 2496, 39.842480, -77.261890),
    ('Mummasburg Road and Herrs Ridge Road', 3308, 1145, 39.854570, -77.253960),
    ('Old Mill Road and Fairfield Road', 3354, 4268, 39.826480, -77.254240),
    ('Carlisle road (Biglerville Road) and Table Rock Road, by the Blocher farm', 5285, 1962, 39.847080, -77.231370),
    ('Harrisburg road and Shealer Road', 6664, 1097, 39.854770, -77.215070),
    ('Hunterstown Road and Shealer Road', 7342, 1482, 39.851190, -77.207110),
    ('York pike and Shealer Road', 7920, 2236, 39.844420, -77.200360),
    ('Baltimore Pike and Highland Avenue Road', 7873, 7165, 39.800030, -77.202140),
    ('Taneytown Road and Granite Schoolhouse Lane', 5470, 6679, 39.804680, -77.230070),
    ('Taneytown Road and Blacksmith Shop Road', 5409, 7800, 39.794380, -77.231120),
    ('Emmitsburg Road and Wheatfield Road, at the Peach Orchard', 3783, 7033, 39.801680, -77.250060),
    ('Emmitsburg Road and Ridge Road', 3049, 9281, 39.781530, -77.259200),
    ('York and Liberty Streets', 5688, 3735, 39.830950, -77.226785),
    ('The Diamond (Lincoln Square)', 5318, 3743, 39.830915, -77.231116),
    ('Schmucker Hall, Lutheran Seminary (standing)', 4193, 3623, 39.832160, -77.244382),
    ('Pennsylvania Hall, Pennsylvania College (standing)', 5032, 3293, 39.834962, -77.234236),
    ('Trostle barn (standing)', 4413, 6990, 39.802220, -77.242565),
    ('Rose house (standing)', 3845, 7553, 39.796953, -77.249165),
    ('Chambersburg Pike bridge, Willoughby Run', 3143, 2773, 39.839920, -77.256300),
    ('Railroad bridge, Willoughby Run', 3186, 2557, 39.841890, -77.255710),
    ('Fairfield road bridge, Marsh Creek', 812, 5259, 39.818420, -77.284420),
    ('Fairfield road at Willoughby Run', 2938, 4440, 39.825040, -77.259090),
    ('Hanover road bridge, Rock Creek', 6470, 3732, 39.830950, -77.217880),
    ('Harrisburg road bridge, Rock Creek', 6026, 2193, 39.844820, -77.222690),
    ('York pike bridge, Rock Creek', 6303, 3320, 39.834580, -77.219690),
    ('Baltimore Pike bridge, Rock Creek', 7085, 6622, 39.805000, -77.211260),
    ('Red Rock Road and the lane by Willoughby Run', 2051, 8093, 39.792682, -77.270880),
    ('Baltimore Pike bridge, White Run', 8288, 7600, 39.796020, -77.197170),
    ('Old Mill Road and Herrs Ridge Road', 2045, 3490, 39.833770, -77.269250),
    ('Old Mill Road at the creek west of Herr Ridge', 797, 2902, 39.839290, -77.283890),
    ('Emmitsburg Road and the Slyder farm lane', 3433, 8157, 39.791626, -77.254366),
    ('Bend of Red Rock Road, far south-west', 850, 9012, 39.784219, -77.284726),
    ('Black Horse Tavern (standing)', 868, 5195, 39.819049, -77.283887)]
# not used in the fit
CHECKS = [('McPherson barn (standing)', 3572, 3105, 39.836966, -77.251355)]
# Coefficients of a third-degree surface: Bachelder's full scan pixels (7,814 x 9,310) to Warren's
LINK = [[4614.7368, 5180.331], [4227.0641, 9.1387], [-4.0455, 4313.037], [-0.4255, 12.1052], [-13.5973, 7.4558], [-7.0576, -1.0992], [-3.002, -0.5292], [8.6545, 13.643], [-9.6865, 4.2761], [-8.4579, -15.4644]]
# The 1927 grid about Gettysburg (NADCON conus table): thousandths of a second of arc / 1000, west and north shifts at the nodes 39.75 and 40.00 N by 77.50, 77.25 and 77.00 W
GRID = np.array([[[-1035257, 337546], [-1052398, 351024], [-1066131, 362424]], [[-1049274, 326918], [-1061000, 332000], [-1079000, 344000]]], float) * 1e-6 / 3600
# What is left of the park's data after that: metres east and north of the true place, constant and per 3 km east and north of (-900, -1400) m
PARK_LEFT = [[-16.5, -8.3, -2.3], [0.0, -0.9, 19.4]]
# What the road test found: how far, square to the road, Warren's road lies from today's once his sheet is laid down (820 places looked at, 620 where his two lines were clear)
ROAD_TEST = {'all': {'stations': 620, 'median_m': 6.5, 'p90_m': 16.0}, 'north': {'stations': 280, 'median_m': 5.0, 'p90_m': 11.5}, 'south': {'stations': 173, 'median_m': 8.0, 'p90_m': 17.0}, 'west': {'stations': 182, 'median_m': 6.8, 'p90_m': 28.9}, 'east': {'stations': 149, 'median_m': 5.5, 'p90_m': 13.0}, 'sample': {'stations': 122, 'median_m': 5.0, 'p90_m': 10.0}}


def xy(lat, lon): return np.stack([(np.asarray(lon, float) - LON0) * MLON, (np.asarray(lat, float) - LAT0) * MLAT], -1)
def latlon(P): P = np.asarray(P, float); return np.stack([LAT0 + P[..., 1] / MLAT, LON0 + P[..., 0] / MLON], -1)


def similarity(U, T, V):
    M = np.vstack([np.c_[U[:, 0], U[:, 1], np.ones(len(U)), np.zeros(len(U))], np.c_[-U[:, 1], U[:, 0], np.zeros(len(U)), np.ones(len(U))]]); p = np.linalg.lstsq(M, np.r_[T[:, 0], T[:, 1]], rcond=None)[0]
    return np.c_[p[0] * V[:, 0] + p[1] * V[:, 1] + p[2], -p[0] * V[:, 1] + p[1] * V[:, 0] + p[3]]


def warp(U, T, V, s=SMOOTH):
    """The similarity, and on it a smooth bend (a thin-plate spline that need not pass through every point: s sets how stiff it is)."""
    from scipy.interpolate import RBFInterpolator
    return similarity(U, T, V) + RBFInterpolator(U / 1000, T - similarity(U, T, U), kernel='thin_plate_spline', smoothing=s, degree=1)(V / 1000)


_U = np.array([p[1:3] for p in POINTS], float); _T = xy([p[3] for p in POINTS], [p[4] for p in POINTS])


def warren_to_ground(px):
    """Pixels of Warren's scan to latitude and longitude."""
    return latlon(warp(_U, _T, np.atleast_2d(np.asarray(px, float))))


def ground_to_warren(lat, lon):
    Q = np.atleast_2d(xy(lat, lon)); A = np.linalg.lstsq(np.c_[_U, np.ones(len(_U))], _T, rcond=None)[0].T; iA = np.linalg.inv(A[:, :2]); V = (Q - A[:, 2]) @ iA.T
    for _ in range(12): V = V - (warp(_U, _T, V) - Q) @ iA.T
    return V


def bachelder_to_warren(px):
    x, y = ((np.atleast_2d(np.asarray(px, float)) - [4100, 4700]) / 3500).T
    return np.stack([np.ones_like(x), x, y, x * x, x * y, y * y, x ** 3, x * x * y, x * y * y, y ** 3], 1) @ np.array(LINK)


def park(lonlat, left=True):
    """The park's layers (longitude, latitude on the 1927 grid) to today's grid and, with `left`, onto today's roads. Longitude, latitude."""
    P = np.asarray(lonlat, float); fx, fy = (P[:, 0] + 77.5) / .25, (P[:, 1] - 39.75) / .25; i = np.clip(np.floor(fx).astype(int), 0, 1); a, b = (fx - i)[:, None], fy[:, None]
    g = (1 - a) * (1 - b) * GRID[0, i] + a * (1 - b) * GRID[0, i + 1] + (1 - a) * b * GRID[1, i] + a * b * GRID[1, i + 1]; lo, la = P[:, 0] - g[:, 0], P[:, 1] + g[:, 1]
    if left:
        q = xy(la, lo); u = (q - [-900, -1400]) / 3000; q = q - np.c_[np.ones(len(u)), u] @ np.array(PARK_LEFT).T; ll = latlon(q); la, lo = ll[:, 0], ll[:, 1]
    return np.c_[lo, la]


def left_out(f):
    return np.array([np.hypot(*(f(np.delete(_U, i, 0), np.delete(_T, i, 0), _U[i:i + 1])[0] - _T[i])) for i in range(len(_U))])


def main():
    S, W = left_out(similarity), left_out(warp); fs, fw = (np.hypot(*(f(_U, _T, _U) - _T).T) for f in (similarity, warp)); x, y = _T.T
    side = {'north': y > 0, 'south': y < -2500, 'east': x > 800, 'west': x < -2500}
    part = lambda e: dict(median_m=round(float(np.median(e)), 1), worst_m=round(float(e.max()), 1), **{k: dict(points=int(m.sum()), median_m=round(float(np.median(e[m])), 1), worst_m=round(float(e[m].max()), 1)) for k, m in side.items()})
    M = np.linalg.lstsq(np.c_[_U, np.ones(len(_U))], _T, rcond=None)[0].T; c = warp(_U, _T, np.array([q[1:3] for q in CHECKS], float)); t = xy([q[3] for q in CHECKS], [q[4] for q in CHECKS])
    R = {'note': 'Written by pipeline/georef/gettysburg_warren_fits.py.', 'one_shift_turn_scale': dict(fit_rms_m=round(float(np.sqrt((fs ** 2).mean())), 1), left_out=part(S)), 'with_a_smooth_bend': dict(smoothing=SMOOTH, fit_rms_m=round(float(np.sqrt((fw ** 2).mean())), 1), left_out=part(W)),
         'metres_per_pixel': dict(across=round(float(np.hypot(*M[:, 0])), 4), down=round(float(np.hypot(*M[:, 1])), 4)), 'road_test': ROAD_TEST, 'checks': [dict(name=q[0], off_m=round(float(np.hypot(*(a - b))), 1)) for q, a, b in zip(CHECKS, c, t)],
         'points': [dict(name=p[0], px=[p[1], p[2]], lat=p[3], lon=p[4], fit_m=round(float(a), 1), left_out_m=round(float(b), 1), left_out_no_bend_m=round(float(d), 1)) for p, a, b, d in zip(POINTS, fw, W, S)]}
    json.dump(R, open(OUT, 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    for k in ('one_shift_turn_scale', 'with_a_smooth_bend'): print(k, R[k])
    print(R['metres_per_pixel'], R['checks'])


if __name__ == '__main__': main()
