"""The fits behind the New Jersey 1776 reconstruction (25 Dec 2026), to pipeline/georef/nj_1776_fits.json. No network, no pictures: the points are written below.

  python3 -I pipeline/georef/nj_1776_fits.py        writes the JSON and prints the errors

Every fit is tested by leaving out each point in turn: the point is then found from the others, and the distance to its real place is the error.

1. The province map: Faden, "The Province of New Jersey, divided into East and West" (London, 1 Dec 1777), from Ratzer's survey of 1769 (S281). Pixels of the Library of Congress scan, 6,836 by 9,502.
   The town marks were read on the full scan; today's towns are GeoNames' points (S279), so a town that has moved its middle by a few hundred metres counts as an error of the map.
2. Erskine 106 A (S282): "Contraction in the Jerseys, 1 mile an inch", the army surveyors' own fair copy of their road surveys, Morristown to Brunswick, Amboy and Newark. In parts of its width and height, times 2,800 and 2,046.
3. Erskine 87 G (S283), 1779: Black Horse, Crosswicks, Allentown. Two drawings on one sheet, each fitted by itself. Pixels of the library's image, 6,962 by 5,159.
4. Erskine 121 A (S284), 1780 to 1781: Princeton to near Brunswick. In parts of its width and height, times 2,400 and 2,070.
The army's sheets were read in the New-York Historical's viewer and are cited, not hosted. A measured sheet gets one shift, turn and scale, with no stretching.
Sheets 3 and 4 have no towns to leave out: each survey is laid along today's road (`lay`), and how far each of its stations then lies from the road is the check. The roads are the ones traced in pipeline/recon/nj_1776_roads.json; each fit begins from two places the surveyors name.
"""
import json, math, os, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, 'nj_1776_fits.json')
RE = 6371008.8; LA0, LO0 = 40.40, -74.60; KY = math.pi / 180 * RE; KX = KY * math.cos(math.radians(LA0))


def xy(la, lo): return ((lo - LO0) * KX, (la - LA0) * KY)
def ll(x, y): return (LA0 + y / KY, LO0 + x / KX)


# name, x, y on the scan, today's latitude and longitude
FADEN = [('Trenton', 3277, 4289, 40.2203, -74.765), ('Princeton', 3573, 3918, 40.3487, -74.6593), ('Maidenhead', 3422, 4093, 40.29733, -74.7296), ('Kingston', 3677, 3833, 40.37538, -74.61349), ('Pennington', 3119, 3982, 40.32844, -74.79072), ('Cranbury', 3862, 4061, 40.31622, -74.51376),
         ('Allentown', 3644, 4305, 40.17789, -74.58349), ('Bound Brook (his Bridgewater)', 3850, 3253, 40.56844, -74.53849), ('Somerset Court House', 3720, 3396, 40.49987, -74.59553), ('Bedminster', 3627, 2983, 40.68066, -74.64544), ('Mendham', 3936, 2708, 40.77593, -74.60071),
         ('Black River (Chester)', 3383, 2783, 40.78427, -74.69683), ('Suckasunny', 3516, 2658, 40.86843, -74.64044), ('Morristown', 4308, 2602, 40.79677, -74.48154), ('Newark', 4877, 2790, 40.73566, -74.17237), ('Elizabethtown', 4712, 3043, 40.66399, -74.2107),
         ('Hackensack', 5047, 2571, 40.88593, -74.04347), ('Aquakinunk (Passaic)', 4927, 2514, 40.85677, -74.12848), ('Totowa (Paterson)', 4754, 2347, 40.91677, -74.17181), ('Springfield', 4442, 2983, 40.70491, -74.31723), ('Turkey (New Providence)', 4271, 2883, 40.69843, -74.40154),
         ('Westfield', 4521, 3092, 40.65899, -74.34737), ('Scotch Plains', 4331, 3058, 40.65538, -74.38987), ('Rahway', 4737, 3125, 40.60816, -74.27765), ('Parsippany', 4296, 2477, 40.85788, -74.42599), ('Rockaway', 4148, 2304, 40.90121, -74.51432), ('Horseneck (Caldwell)', 4552, 2461, 40.83982, -74.27654),
         ('Amboy', 4587, 3425, 40.50677, -74.26542), ('Brunswick', 4131, 3517, 40.4960, -74.4435), ('Woodbridge', 4571, 3306, 40.5576, -74.28459), ('Metuchen', 4237, 3329, 40.54316, -74.3632), ('Monmouth Court House (Freehold)', 4215, 4240, 40.26011, -74.27376), ('Shrewsbury', 5177, 3954, 40.32955, -74.06153),
         ('Tinton', 5202, 4133, 40.30428, -74.10042), ('Bristol', 3017, 4736, 40.10067, -74.85183), ('Burlington', 3048, 4802, 40.07122, -74.86489), ('Bordentown', 3438, 4552, 40.14622, -74.71183), ('Mount Holly', 3207, 5102, 39.99289, -74.78766), ('Middletown, Pennsylvania (Langhorne)', 2878, 4462, 40.17455, -74.92267),
         ('Philadelphia, at the ferries', 2233, 5171, 39.9499, -75.1426), ('Haddonfield', 2544, 5418, 39.8915, -75.03767), ('Gloucester', 2260, 5352, 39.89178, -75.11629), ('Derby', 1929, 5217, 39.91845, -75.25907), ('Woodbury', 2160, 5505, 39.83817, -75.15268), ('Newtown', 2840, 4283, 40.22928, -74.93683),
         ('Flemington', 2810, 3532, 40.51233, -74.85933)]


def V(q, x, y):
    """A point of Erskine 106 A as read in one of the four views of the sheet (q: across, down) in the library's viewer, in parts of the sheet times 2,800 and 2,046."""
    return (round((x - 131.5) / 1193 * .52 * 2800 + (1344 if q[0] else 0), 1), round(y / 838.5 * 1023 + (1023 if q[1] else 0), 1))


NW, NE, SW, SE = (0, 0), (1, 0), (0, 1), (1, 1)
E106 = [('Morristown, the green', *V(NW, 1072, 58), 40.7968, -74.4815), ('Pluckemin', *V(NW, 388, 747), 40.6465, -74.6402), ('Somerset Court House (Millstone)', *V(SW, 548, 660), 40.4999, -74.5877), ('Raritan Landing bridge', *V(SW, 1014, 641), 40.5088, -74.4634), ('Brunswick, at the ferry', *V(SW, 1108, 722), 40.4977, -74.4410),
        ('Amboy, the town', *V(SE, 658, 702), 40.5030, -74.2670), ('Bonhamtown', *V(SE, 320, 636), 40.5229, -74.3560), ('Elizabethtown, the bridge', *V(NE, 912, 816), 40.6625, -74.2150), ('Newark, Broad and Market Streets', *V(NE, 1122, 458), 40.7357, -74.1724), ('Springfield', *V(NE, 566, 548), 40.7098, -74.3075),
        ('Chatham bridge', *V(NE, 366, 388), 40.7400, -74.3750), ('Bound Brook bridge', *V(SW, 792, 390), 40.5597, -74.5287), ('Quibbletown (New Market)', *V(SW, 1062, 322), 40.5800, -74.4500), ('Vealtown (Bernardsville)', *V(NW, 720, 410), 40.7190, -74.5680), ('Scotch Plains', *V(NE, 216, 800), 40.6555, -74.3990)]


def sheet(box, x0, wide, W, H):
    """A reader for one view of a sheet: `box` the part of the sheet shown (left, top, width, height), x0 and wide where it lay on the screen, W and H the sheet's units."""
    high = wide / (box[2] * W) * box[3] * H; return lambda s: [(round((box[0] + (float(p.split(',')[0]) - x0) / wide * box[2]) * W, 1), round((box[1] + float(p.split(',')[1]) / high * box[3]) * H, 1)) for p in s.split()]


# Erskine 87 G: the road stations, in pixels of the image. The first drawing runs from Slabtown by Black Horse to just south of Crosswicks, the second from there by Crosswicks to Allentown.
_a, _b, _c = sheet((0, 0, .55, .45), 36, 1384, 6962, 5159), sheet((0, .40, .55, .45), 36, 1384, 6962, 5159), sheet((.28, .33, .55, .45), 36, 1384, 6962, 5159)
E87_SLABTOWN = _b('78,660 125,635 157,585 162,545 152,455 149,432 200,408 194,360 268,393 337,408 352,368 377,352 382,330 417,310 436,290 422,195 435,185 448,137 515,123 578,128')
E87_BLACKHORSE = _b('578,128 597,90') + _a('597,835 625,765 650,670 662,640 673,614 717,606 746,577 735,538 755,465 747,410 742,388')
E87_CROSSWICKS = _a('742,388 768,395 798,381 855,310 893,287 967,284 997,275 1050,249 1060,240 1175,218 1217,205 1278,195 1304,172 1312,125 1320,50')
E87_ALLENTOWN = _b('830,592 822,575 814,545 811,528 835,520 892,492 964,478 1008,455 1213,463 1264,393 1312,363 1370,346') + _c('700,455')
# Erskine 121 A: the road stations from Princeton by Kingston to the fork short of Brunswick
_d, _e = sheet((0, .5, .6, .5), 153, 1150, 2400, 2102), sheet((.38, 0, .62, .55), 188, 1080, 2400, 2102)
E121A = _d('228,760 265,728 312,715 370,697 458,662 492,640 555,612 577,583 623,512 663,457 715,442 790,418 845,372 893,331 927,265 957,245 975,232 980,175 995,140 996,86 1007,20') + _e('297,715 373,671 432,668 446,643 510,592 565,590 637,555 725,523 738,505 795,460 830,418 858,380 908,365 918,340 923,322 930,305 1000,255 1030,230 1053,215 1075,192 1155,95 1190,65')


def lay(pts, line, start):
    """Shift, turn and scale a survey so that its stations lie as near as they can to a road of today (latitude, longitude). `start`: two of its stations and the places they are, to begin from. Gives the fit and
    how far each station then lies from the road: what is left is the survey's shape against the road's, not a proof of the place."""
    from shapely.geometry import LineString, Point
    g = LineString([xy(*q) for q in line]); p = solve([('', *pts[i], *where) for i, where in start])
    for _ in range(80):
        Q = [g.interpolate(g.project(Point(*at(p, u, v)))) for u, v in pts]; p = solve([('', u, v, *ll(q.x, q.y)) for (u, v), q in zip(pts, Q)])
    return p, [g.distance(Point(*at(p, u, v))) for u, v in pts]


def solve(P):
    """[a, b, c, d]: x = a u + b v + c, y = b u - a v + d (the sheet's v runs down, the ground's y up)."""
    A, r = [], []
    for _, u, v, la, lo in P: x, y = xy(la, lo); A += [[u, v, 1, 0], [-v, u, 0, 1]]; r += [x, y]
    return np.linalg.lstsq(np.array(A, float), np.array(r, float), rcond=None)[0]


def at(p, u, v): a, b, c, d = p; return a * u + b * v + c, b * u - a * v + d


def tps(P, smooth=0.0):
    """A thin-plate spline with a plane, in thousands of pixels and km."""
    from scipy.interpolate import RBFInterpolator
    return RBFInterpolator(np.array([[p[1], p[2]] for p in P], float) / 1000, np.array([xy(p[3], p[4]) for p in P]), kernel='thin_plate_spline', smoothing=smooth, degree=1)


def left_out(P, how):
    out = []
    for i, p in enumerate(P):
        Q = P[:i] + P[i + 1:]; x, y = how(Q)(p[1], p[2]); X, Y = xy(p[3], p[4]); out.append(math.hypot(x - X, y - Y))
    return out


def stretch(smooth):
    def how(Q): f = tps(Q, smooth); return lambda u, v: f([[u / 1000, v / 1000]])[0]
    return how


def rigid(Q): p = solve(Q); return lambda u, v: at(p, u, v)


def affine(Q):
    A = np.array([[p[1], p[2], 1] for p in Q], float); s = np.linalg.lstsq(A, np.array([xy(p[3], p[4]) for p in Q]), rcond=None)[0]; return lambda u, v: np.array([u, v, 1.0]) @ s


def main():
    res = {}
    for nm, P, hows in (('faden', FADEN, {'one scale': rigid, 'plane': affine, 'spline 0': stretch(0), 'spline .01': stretch(.01), 'spline .05': stretch(.05), 'spline .2': stretch(.2)}), ('erskine 106 A', E106, {'one scale': rigid, 'plane': affine})):
        for k, h in hows.items():
            e = left_out(P, h); res['%s, %s' % (nm, k)] = [round(x) for x in e]; print('%-28s %2d points  left out: median %5.0f  75%% %5.0f  worst %5.0f m (%s)' % (nm + ', ' + k, len(P), np.median(e), np.percentile(e, 75), max(e), P[int(np.argmax(e))][0]))
    return res


def surveys():
    R = json.load(open(os.path.join(os.path.dirname(HERE), 'recon', 'nj_1776_roads.json'), encoding='utf-8')); road = lambda k, back=False: [tuple(q) for q in R[k]['line']][::-1 if back else 1]; out = {}
    one = E87_SLABTOWN[5:] + E87_BLACKHORSE[1:] + E87_CROSSWICKS[1:]          # the first five stations are on the road to Mount Holly, south of Slabtown
    for nm, pts, ln, start in (('erskine 121 A, Princeton to near Brunswick', E121A, road('princeton-kingston') + road('kingston-brunswick'), ((0, (40.3475, -74.6655)), (-1, (40.4808, -74.4839)))),
                               ('erskine 87 G, Slabtown to near Crosswicks', one, road('blackhorse-slabtown', True) + road('risingsun-blackhorse', True) + road('risingsun-crosswicks'), ((0, (40.0500, -74.7600)), (-1, (40.1510, -74.6480)))),
                               ('erskine 87 G, Crosswicks to Allentown', E87_ALLENTOWN, road('crosswicks-allentown'), ((0, (40.1523, -74.6463)), (-1, (40.1760, -74.5864))))):
        p, e = lay(pts, ln, start); out[nm] = {'stations': len(pts), 'median_m': round(float(np.median(e))), 'ninety_percent_m': round(float(np.percentile(e, 90))), 'worst_m': round(max(e)), 'metres_to_a_unit': round(math.hypot(p[0], p[1]), 3)}; print('%-44s' % nm, out[nm])
    return out


if __name__ == '__main__':
    r = main(); names = lambda k: [p[0] for p in (FADEN if 'faden' in k else E106)]
    J = {k: {'points': len(e), 'median_m': round(float(np.median(e))), 'three_quarters_m': round(float(np.percentile(e, 75))), 'worst_m': max(e), 'left_out_m': dict(zip(names(k), e))} for k, e in r.items()}
    J['along the roads'] = surveys(); json.dump(J, open(OUT, 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
