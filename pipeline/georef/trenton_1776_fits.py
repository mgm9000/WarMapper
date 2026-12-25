"""The fits behind the Trenton 1776 reconstruction (24 Dec 2026), to pipeline/georef/trenton_1776_fits.json. No network, no pictures: the points are written below.

  python3 pipeline/georef/trenton_1776_fits.py        writes the JSON and prints the errors

Every fit is tested by leaving out each point in turn: the point is then found from the others, and the distance to its real place is the error.

1. Erskine 87 B (S271): "Road from Penny Town to Slack's Ferry and from do. to Trenton and Howell's Ferries", 1779, a road survey by the Surveying Department of the Continental Army.
   One shift, turn and scale, with no stretching, lays it on the ground: 32 m rms on nine points over 12 km, 38 m at the median when a point is left out. Four places that took no part in the
   fit fall 35 to 60 m from where they are today (CHECKS). It is the measure of every road here.
2. Erskine 121 B (S272): "From near Princeton to Trenton", 1780 to 1781. Fitted at two points; the road between them then lies on today's Brunswick Avenue and Lawrenceville Road.
3. Yard's map "Trenton, New Jersey, in 1776", printed in Stryker (S21), p. 93: drawn in the 19th century from records, not a map of the time. Twelve street corners, 13 m at the median left out.
4. Wiederhold's sketch (S36): the six points of the Georeference sheet, unchanged.
5. Faden 1777 (S37): the twelve points of trenton_faden.py, each left out in turn. The recorded misfit of 0 only says that the picture was stretched to meet them.
"""
import csv, json, math, os, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); OUT = os.path.join(HERE, 'trenton_1776_fits.json')
RE = 6371008.8; LA0, LO0 = 40.26, -74.80; KY = math.pi / 180 * RE; KX = KY * math.cos(math.radians(LA0))


def xy(la, lo): return ((lo - LO0) * KX, (la - LA0) * KY)
def ll(x, y): return (LA0 + y / KY, LO0 + x / KX)


ERSKINE = [('Pennington crossroads', 3800, 1120, 40.3286, -74.7905), ('River road and the ferry road (Bear Tavern)', 1400, 1992, 40.30918, -74.84857), ('Jacobs Creek crossing', 1692, 3010, 40.29080, -74.84043),
           ("Everett's Tavern crossroads (Birmingham)", 2485, 4360, 40.26605, -74.81902), ("John Yard's (Sullivan Way and Lower Ferry Road)", 2702, 5250, 40.24886, -74.81219), ('King and Second Streets', 4480, 6885, 40.2203, -74.76589),
           ('Queen and Second Streets', 4545, 6895, 40.22015, -74.76421), ('Head of King Street', 4552, 6600, 40.2261, -74.76491), ('Queen Street bridge', 4548, 7010, 40.21816, -74.76413)]
CHECKS = [("Slack's alias McKonkey's Ferry, New Jersey landing", 600, 2640, 40.29672, -74.86753, 'the marker of the crossing (S27)'), ('Trenton Ferry, New Jersey landing', 4455, 7490, 40.2086, -74.7659, 'the foot of Ferry Street on the USGS map'),
          ('Bear Tavern Road and Pennington-Titusville Road', 1313, 1640, 40.3165, -74.8517, 'the USGS map'), ('Second Street, west end', 4395, 6880, 40.22052, -74.7681, 'State and Willow Streets (S39; S21, p. 91)')]
YARD = [('King and Second', 1070, 1796, 40.2203, -74.76589), ('Queen and Second', 1160, 1831, 40.22015, -74.76421), ('King and Third', 1092, 1758, 40.22104, -74.76577), ('Queen and Third', 1170, 1774, 40.22096, -74.76425),
        ('Head of the streets', 1207, 1425, 40.2257, -74.76456), ('Queen Street bridge', 1139, 1975, 40.21816, -74.76413), ('Second Street and the barracks lane', 965, 1752, 40.22052, -74.7681), ('Quaker Lane and Second', 1288, 1842, 40.22033, -74.76186),
        ("Pennington road and Beatty's Ferry road", 1068, 1190, 40.22906, -74.76852), ('Brunswick road and Quaker Lane', 1300, 1392, 40.22668, -74.76324), ('Bordentown road and Ferry Street', 1303, 2340, 40.2133, -74.75958), ("Friends' Meeting House", 1268, 1764, 40.22124, -74.76206)]
WIEDERHOLD = [('Queen and Second', 2290, 1125, 40.22015, -74.76421), ('King and Second', 2095, 1125, 40.2203, -74.76589), ('Queen and Third', 2290, 990, 40.22096, -74.76425), ('King and Third', 2095, 990, 40.22104, -74.76577),
              ('English Church', 2190, 850, 40.2222, -74.76535), ('Queen Street bridge', 2265, 1490, 40.21816, -74.76413)]
E121 = [('Head of the streets', 2790, 5360, 40.2257, -74.7647), ('Little Shabakunk brook', 3915, 3255, 40.2752, -74.7330)]


def solve(P):
    """The least-squares shift, turn and scale from pixels (y down) to metres east and north of (LA0, LO0): x = a u + b v + c, y = -a v + b u + d."""
    A, B = [], []
    for _, u, v, la, lo in P:
        x, y = xy(la, lo); A += [[u, v, 1, 0], [-v, u, 0, 1]]; B += [x, y]
    return np.linalg.lstsq(np.array(A, float), np.array(B, float), rcond=None)[0]


def at(p, u, v): return (p[0] * u + p[1] * v + p[2], -p[0] * v + p[1] * u + p[3])
def off(p, c): x, y = at(p, c[1], c[2]); X, Y = xy(c[3], c[4]); return math.hypot(x - X, y - Y)


def fit(P):
    p = solve(P); L = [off(solve(P[:i] + P[i + 1:]), c) for i, c in enumerate(P)] if len(P) > 2 else []
    r = {'method': 'one shift, turn and scale (least squares)', 'a_b_c_d': [round(float(v), 6) for v in p], 'm_per_px': round(math.hypot(p[0], p[1]), 4), 'turn_deg': round(math.degrees(math.atan2(p[1], p[0])), 2),
         'points': [dict(name=c[0], px=[c[1], c[2]], lat=c[3], lon=c[4], fit_m=round(off(p, c)), **({'left_out_m': round(L[i])} if L else {})) for i, c in enumerate(P)], 'rms_m': round(float(np.sqrt(np.mean([off(p, c) ** 2 for c in P]))))}
    if L: r.update(left_out_median_m=round(float(np.median(L))), left_out_worst_m=round(max(L)))
    return r


def faden():
    from skimage.transform import ThinPlateSplineTransform as TPS
    sys.path.insert(0, HERE); import trenton_faden as T
    G = np.array([T.merc(p[4], p[3]) for p in T.POINTS]); S = np.array([[p[1], p[2]] for p in T.POINTS], float); k = math.cos(math.radians(40.25)); L = []
    for i in range(len(S)):
        m = np.arange(len(S)) != i; L.append(float(np.hypot(*(TPS.from_estimate(S[m], G[m])(S[i:i + 1])[0] - G[i])) * k))
    return {'method': 'rubber sheet (trenton_faden.py), each point left out in turn', 'points': [{'name': p[0], 'left_out_m': round(e)} for p, e in zip(T.POINTS, L)], 'left_out_median_m': round(float(np.median(L))), 'left_out_worst_m': round(max(L))}


def main():
    F = {'note': 'Written by pipeline/georef/trenton_1776_fits.py. a_b_c_d: x = a u + b v + c, y = -a v + b u + d, metres east and north of lat %s, lon %s.' % (LA0, LO0), 'erskine_87b': fit(ERSKINE), 'erskine_121b': fit(E121), 'yard': fit(YARD), 'wiederhold': fit(WIEDERHOLD), 'faden': faden()}
    p = solve(ERSKINE); F['erskine_87b']['checks'] = [{'name': c[0], 'px': [c[1], c[2]], 'lat': c[3], 'lon': c[4], 'place_from': c[5], 'off_m': round(off(p, c))} for c in CHECKS]
    json.dump(F, open(OUT, 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    for k in ('erskine_87b', 'yard', 'wiederhold', 'faden'): print(k, 'rms', F[k].get('rms_m'), 'left out: median', F[k]['left_out_median_m'], 'worst', F[k]['left_out_worst_m'], 'm')
    print('checks of Erskine 87 B:', [(c['name'], c['off_m']) for c in F['erskine_87b']['checks']])


if __name__ == '__main__': main()
