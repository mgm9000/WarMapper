"""Hopkins, "Map of Adams Co., Pennsylvania", 1858, north and west of Warren's sheet, laid on today's ground (25 Dec 2026), to gettysburg_hopkins_fit.json. No network, no pictures.

  python3 pipeline/georef/gettysburg_hopkins_fit.py

The scan: Library of Congress, g3823a.la000697 (item 2004629149), 16,639 x 11,740 pixels. The pixels below are of a window of it whose top left corner is (5600, 5400). Its scale is about 1 to 50,000, so a pixel is
about 4.3 m and a road drawn as a double line is about 35 m across. Seventeen crossroads and bridges; each is left out in turn. The places come from OpenStreetMap (S39) or, north of 39.857 N, from the USGS topographic map.
"""
import json, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import gettysburg_warren_fits as W

WINDOW = (5600, 5400)
POINTS = [('Chambersburg Pike and Herr Ridge road', 1368, 2192, 39.84248, -77.26189), ('Old Mill road and Herr Ridge road', 1212, 2417, 39.83377, -77.26925), ('Old Mill road and Fairfield road', 1517, 2612, 39.82648, -77.25424),
          ('Herr Ridge road and Fairfield road', 1010, 2806, 39.82002, -77.27912), ('Black Horse Tavern crossroads', 922, 2835, 39.81850, -77.28402), ('Chambersburg Pike and Knoxlyn Road', 978, 1977, 39.85092, -77.28078), ('Chambersburg Pike at Marsh Creek', 838, 1898, 39.85406, -77.28789),
          ('Mummasburg road and Herrs Ridge Road', 1512, 1890, 39.85457, -77.25396), ('Carlisle road and Table Rock road', 1970, 2068, 39.84708, -77.23137), ('Harrisburg road and Shealer Road', 2285, 1870, 39.85477, -77.21507), ('Hunterstown road and Shealer Road', 2457, 1968, 39.85119, -77.20711),
          ('York pike and Hunterstown road', 2307, 2312, 39.83650, -77.21584), ('Carlisle road and Goldenville Road', 1670, 930, 39.8921, -77.2461), ('Table Rock road and Goldenville Road', 2030, 885, 39.8942, -77.2276), ('Harrisburg road at Shrivers Corners', 2728, 903, 39.8925, -77.18975),
          ('Hunterstown, the crossroads', 3345, 1165, 39.88238, -77.16056), ('Mummasburg, the fork in the village', 812, 1100, 39.8855, -77.2900)]
U = np.array([p[1:3] for p in POINTS], float); T = W.xy([p[3] for p in POINTS], [p[4] for p in POINTS])


def left_out(f): return np.array([np.hypot(*(f(np.delete(U, i, 0), np.delete(T, i, 0), U[i:i + 1])[0] - T[i])) for i in range(len(U))])


def to_ground(px, stiff=5.0): return W.latlon(W.warp(U, T, np.atleast_2d(np.asarray(px, float)), stiff))


def main():
    S = left_out(W.similarity); B = left_out(lambda a, b, c: W.warp(a, b, c, 5.0)); y = T[:, 1]; x = T[:, 0]; side = {'north of Warren\'s sheet': y > 2900, 'west (beyond 77.265 W)': x < -2900, 'on Warren\'s sheet': y <= 2900}
    part = lambda e: dict(median_m=round(float(np.median(e))), worst_m=round(float(e.max())), **{k: dict(points=int(m.sum()), median_m=round(float(np.median(e[m]))), worst_m=round(float(e[m].max()))) for k, m in side.items()})
    fs = np.hypot(*(W.similarity(U, T, U) - T).T); q = W.similarity(U, T, np.array([[0, 0], [1000, 0]], float))
    R = {'note': 'Written by pipeline/georef/gettysburg_hopkins_fit.py. Pixels are of the window whose corner is %s of the Library of Congress scan.' % (WINDOW,), 'metres_per_pixel': round(float(np.hypot(*(q[1] - q[0])) / 1000), 3), 'one_shift_turn_scale': dict(fit_rms_m=round(float(np.sqrt((fs ** 2).mean()))), left_out=part(S)), 'with_a_bend': dict(stiffness=5.0, left_out=part(B)),
         'points': [dict(name=p[0], px=[p[1], p[2]], lat=p[3], lon=p[4], fit_m=round(float(a)), left_out_m=round(float(b)), left_out_with_bend_m=round(float(c))) for p, a, b, c in zip(POINTS, fs, S, B)]}
    json.dump(R, open(os.path.join(HERE, 'gettysburg_hopkins_fit.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False); print(json.dumps({k: v for k, v in R.items() if k != 'points'}, indent=1)); print('\n'.join('%-42s fit %3d left out %3d bend %3d' % (p['name'], p['fit_m'], p['left_out_m'], p['left_out_with_bend_m']) for p in R['points']))


if __name__ == '__main__': main()
