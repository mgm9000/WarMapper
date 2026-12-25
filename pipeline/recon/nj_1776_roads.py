"""Today's roads on the lines of the old ones, for the New Jersey 1776 reconstruction, to pipeline/recon/nj_1776_roads.json. Needs the network once; pipeline/recon/nj_1776.py reads the JSON.

  python3 pipeline/recon/nj_1776_roads.py [CACHE_FOLDER] [road ...]

Each road has a guide: the line of the army's survey laid on the ground by its fit (pipeline/georef/nj_1776_fits.py), or, where no survey of the time was read, points picked by eye along the road of today that
joins the places the 1777 map joins. From end to end the program then finds the way along the road lines of the US Geological Survey's topographic map (USGSTopo, as served in December 2026, S147)
that stays nearest the guide. Highways built as motorways are shut to it. The distance from the finished line back to the survey is the check of that survey (`off`: median, worst, in metres).
"""
import json, math, os, subprocess, sys
import concurrent.futures as cf
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); sys.path.insert(0, os.path.join(ROOT, 'pipeline', 'georef'))
import nj_1776_fits as F

OUT = os.path.join(HERE, 'nj_1776_roads.json'); CACHE = sys.argv[1] if len(sys.argv) > 1 else '/tmp/nj-tiles'
URL = 'https://basemap.nationalmap.gov/arcgis/rest/services/%s/MapServer/tile/%d/%d/%d'


def pix(lat, lon, z): n = 256 * 2 ** z; return (lon + 180) / 360 * n, (1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * n
def geo(x, y, z): n = 256 * 2 ** z; return round(math.degrees(math.atan(math.sinh(math.pi * (1 - 2 * y / n)))), 6), round(x / n * 360 - 180, 6)


def tile(svc, z, x, y):
    import cv2
    f = os.path.join(CACHE, '%s-%d-%d-%d' % (svc, z, x, y))
    for _ in range(4):
        if os.path.exists(f) and os.path.getsize(f) > 50: break
        subprocess.run(['curl', '-sf', '-m', '40', '-o', f, URL % (svc, z, y, x)])
    if not os.path.exists(f): print('no tile', svc, z, x, y); return None          # the service has no picture where nothing is drawn
    return cv2.imdecode(np.fromfile(f, np.uint8), cv2.IMREAD_UNCHANGED)


def mosaic(svc, z, want):
    """The tiles named, set side by side; the rest stays white."""
    xs, ys = [t[0] for t in want], [t[1] for t in want]; X0, Y0 = min(xs), min(ys); o = np.full(((max(ys) - Y0 + 1) * 256, (max(xs) - X0 + 1) * 256, 3), 255, np.uint8); os.makedirs(CACHE, exist_ok=True)
    with cf.ThreadPoolExecutor(12) as p:
        for (x, y), a in zip(want, p.map(lambda t: tile(svc, z, *t), want)): o[(y - Y0) * 256:(y - Y0 + 1) * 256, (x - X0) * 256:(x - X0 + 1) * 256] = a[:, :, :3] if a.ndim == 3 else a[:, :, None]
    return o, X0 * 256, Y0 * 256


def road_cost(a, line=False):
    """What it costs to cross a point of the topographic map: little along a road, much off it. `line`: today's county line counts as road (Route 27 is the line of Middlesex and Somerset, and the map draws the line over the road)."""
    B, G, R = (a[:, :, i].astype(np.int16) for i in range(3)); dark = 255 - (R + G + B) // 3; c = np.full(dark.shape, 14.0, np.float32)
    small = (dark > 28) & (dark <= 95) & (R - G >= 3) & (R - G <= 34) & (abs(G - B) <= 14); c[small] = 1.7
    main = (dark > 95) & (R - G >= 3) & (R - G <= 40) & (R >= B - 2); c[main] = 1.0
    red = (R - G > 40) & (R >= 190) & (G < 190); c[red] = 1.0; c[(R - G > 60) & (R < 190)] = 7.0          # US and state highways; motorways are shut
    if line: import cv2; y = ((R > 195) & (G > 180) & (R.astype(int) - B > 45)).astype(np.uint8); c[cv2.morphologyEx(y, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8)) > 0] = 1.0
    return c


def trace(guide, z, corridor, line=False):
    """The way along today's roads from the guide's first point to its last, near the guide (latitude, longitude)."""
    import cv2
    from skimage.graph import route_through_array
    P = np.array([pix(la, lo, z) for la, lo in guide]); mpp = 156543.03 * math.cos(math.radians(guide[0][0])) / 2 ** z; w = corridor / mpp; want = set()
    for a, b in zip(P, P[1:]):
        for t in np.linspace(0, 1, 2 + int(np.hypot(*(b - a)) / 100)): q = a + (b - a) * t; want |= {(int((q[0] + dx) // 256), int((q[1] + dy) // 256)) for dx in (-w, 0, w) for dy in (-w, 0, w)}
    im, X, Y = mosaic('USGSTopo', z, sorted(want)); L = np.int32(np.round(P - [X, Y])); m = np.full(im.shape[:2], 255, np.uint8); cv2.polylines(m, [L.reshape(-1, 1, 2)], False, 0, 1); d = cv2.distanceTransform(m, cv2.DIST_L2, 5) / w
    c = road_cost(im, line) * (1 + 1.2 * np.minimum(d, 1) ** 2); c[d > 1] = -1
    def near(q):
        r = int(260 / mpp); y0, x0 = max(0, q[1] - r), max(0, q[0] - r); s = c[y0:q[1] + r, x0:q[0] + r]; yy, xx = np.nonzero((s > 0) & (s < 3)); j = np.argmin((yy + y0 - q[1]) ** 2 + (xx + x0 - q[0]) ** 2); return int(yy[j] + y0), int(xx[j] + x0)
    way, cost = route_through_array(c, near(L[0]), near(L[-1]), fully_connected=True, geometric=True); way = np.array(way); on = np.mean([c[y, x] < 4 for y, x in way])
    q = cv2.approxPolyDP(way[:, ::-1].astype(np.int32).reshape(-1, 1, 2), 1.6, False)[:, 0, :]; return [geo(x + X + .5, y + Y + .5, z) for x, y in q], float(on)


def off(line, guide):
    """How far the guide's points lie from the line, in metres: median and worst."""
    from shapely.geometry import LineString, Point
    g = LineString([F.xy(*q) for q in line]); e = [g.distance(Point(F.xy(*q))) for q in guide]; return [round(float(np.median(e))), round(max(e))]


def survey(P, pts): p = F.solve(P); return [tuple(round(float(v), 6) for v in F.ll(*F.at(p, u, v_))) for u, v_ in pts]
def S(q, s): return [F.V(q, *map(float, t.split(','))) for t in s.split()]


NW, NE, SW, SE = F.NW, F.NE, F.SW, F.SE; A106 = lambda pts: survey(F.E106, pts)
GUIDES = {   # name: (guide, zoom of the tiles, half-width of the corridor in metres, what the guide is)
    'vealtown-morristown': (A106(S(NW, '668,425 720,410 760,372 800,346 845,290 870,250 893,232 932,197 976,150 1025,98 1072,58')), 14, 900, 'S285'),
    'bedminster-vealtown': (A106(S(NW, '400,571 432,535 481,517 500,519 560,460 606,455 668,425')), 14, 900, 'S285'),
    'pluckemin-raritan': (((40.6465, -74.6402), (40.6400, -74.6365), (40.6200, -74.6290), (40.6000, -74.6250), (40.5830, -74.6230), (40.5720, -74.6245), (40.5685, -74.6240)), 14, 350, 'S285'),
    'raritan-vanveghten': (A106(S(SW, '433,305 472,320 487,326 553,382')), 14, 900, 'S285'),
    'vanveghten-boundbrook': (A106(S(SW, '553,382 605,392 660,376 700,366 725,383 765,383 792,385')), 14, 900, 'S285'),
    'somerset-vanveghten': (A106(S(SW, '548,662 548,630 535,570 537,520 552,480 550,430 566,398')), 14, 900, 'S285'),
    'somerset-brunswick': (A106(S(SW, '570,650 583,652 660,680 728,690 790,705 835,745 945,770 1030,750 1100,722')), 14, 900, 'S285'),
    'boundbrook-brunswick': (A106(S(SW, '795,400 808,425 808,460 845,510 900,565 945,635 1010,655 1055,672 1100,722')), 14, 700, 'S285'),
    'brunswick-bonhamtown': (A106(S(SW, '1112,718 1180,707 1255,713') + S(SE, '165,712 180,705 203,670 205,640 235,628 270,636 320,636')), 14, 900, 'S285'),
    'bonhamtown-amboy': (A106(S(SE, '320,636 345,622 412,607 465,582 540,552 570,570 580,605 620,640 658,702')), 14, 1100, 'S285'),
    'amboy-woodbridge': (A106(S(SE, '620,640 630,590 652,550 620,480 608,445 612,407 582,378 583,340 600,265 625,268')), 14, 900, 'S285'),
    'rahway-elizabeth': (A106(S(SE, '625,268 660,235 670,180 675,145 690,110 738,50 780,38 830,20') + S(NE, '870,835 912,818')), 14, 900, 'S285'),
    'elizabeth-newark': (A106(S(NE, '912,818 920,780 925,720 925,640 975,600 1015,565 1045,520 1092,507 1122,455')), 14, 900, 'S285'),
    'morristown-springfield': (A106(S(NW, '1072,58 1130,75 1165,120 1205,185 1290,262') + S(NE, '225,325 255,350 310,378 366,390 432,432 490,505 565,548')), 14, 900, 'S285'),
    'springfield-elizabeth': (A106(S(NE, '565,548 610,570 685,628 685,652 712,685 748,697 800,672 835,690 880,750 912,816')), 14, 900, 'S285'),
    # the post road: the road Dalley surveyed in 1762, on today's Routes 206 and 27 (S289)
    'maidenhead-princeton': (((40.2995, -74.7277), (40.3100, -74.7110), (40.3240, -74.6930), (40.3345, -74.6810), (40.3380, -74.6765), (40.3487, -74.6625)), 14, 600, 'S289'),
    'princeton-kingston': (((40.3487, -74.6625), (40.3500, -74.6580), (40.3560, -74.6420), (40.3640, -74.6270), (40.3738, -74.6192), (40.3754, -74.6135)), 14, 300, 'S289'),
    'kingston-brunswick': (((40.3754, -74.6135), (40.3790, -74.6060), (40.3860, -74.5955), (40.3905, -74.5930), (40.4000, -74.5888), (40.4170, -74.5885), (40.4195, -74.5840), (40.4225, -74.5770), (40.4330, -74.5480), (40.4390, -74.5370), (40.4450, -74.5290), (40.4535, -74.5165), (40.4600, -74.5085), (40.4670, -74.4985), (40.4735, -74.4910), (40.4810, -74.4830), (40.4870, -74.4685), (40.4890, -74.4625), (40.4945, -74.4515), (40.4975, -74.4430)), 14, 260, 'S289', 'line'),
    # south of Trenton
    'trenton-whitehorse': (((40.1983, -74.7327), (40.1920, -74.7180), (40.1865, -74.7055)), 14, 500, 'S284'),
    'whitehorse-bordentown': (((40.1865, -74.7055), (40.1800, -74.7055), (40.1700, -74.7030), (40.1530, -74.7035), (40.1500, -74.7060), (40.1462, -74.7118)), 14, 500, 'S284'),
    'bordentown-burlington': (((40.1462, -74.7118), (40.1400, -74.7110), (40.1340, -74.7180), (40.1235, -74.7450), (40.1145, -74.7650), (40.1000, -74.7990), (40.0880, -74.8290), (40.0790, -74.8520)), 14, 900, 'S284'),
    'bordentown-risingsun': (((40.1462, -74.7118), (40.1400, -74.7060), (40.1270, -74.7062), (40.1165, -74.7075)), 14, 500, 'S284'),
    'risingsun-blackhorse': (((40.1165, -74.7075), (40.0960, -74.7130), (40.0733, -74.7207)), 14, 600, 'S286'),
    'blackhorse-slabtown': (((40.0733, -74.7207), (40.0720, -74.7350), (40.0560, -74.7370), (40.0485, -74.7450), (40.0500, -74.7600)), 14, 700, 'S286'),
    'slabtown-mountholly': (((40.0500, -74.7600), (40.0430, -74.7650), (40.0230, -74.7720), (40.0100, -74.7830), (39.9945, -74.7880)), 14, 900, 'S284'),
    'burlington-mountholly': (((40.0750, -74.8560), (40.0450, -74.8230), (40.0130, -74.7980), (39.9945, -74.7880)), 14, 1200, 'S284'),
    'risingsun-crosswicks': (((40.1165, -74.7075), (40.1260, -74.6900), (40.1300, -74.6740), (40.1360, -74.6500), (40.1500, -74.6485), (40.1537, -74.6480)), 14, 900, 'S286'),
    'crosswicks-allentown': (((40.1537, -74.6480), (40.1600, -74.6490), (40.1650, -74.6300), (40.1655, -74.6050), (40.1740, -74.5950), (40.1780, -74.5850)), 14, 900, 'S286'),
    'bordentown-crosswicks': (((40.1462, -74.7118), (40.1470, -74.7010), (40.1430, -74.6780), (40.1470, -74.6650), (40.1537, -74.6480)), 14, 700, 'S284'),
    'crosswicks-trenton': (((40.1537, -74.6480), (40.1590, -74.6500), (40.1650, -74.6580), (40.1760, -74.6640), (40.1810, -74.6720), (40.1865, -74.7055)), 14, 700, 'S284'),
    'allentown-princeton': (((40.1780, -74.5850), (40.2050, -74.6080), (40.2180, -74.6250), (40.2370, -74.6150), (40.2490, -74.6205), (40.2580, -74.6163), (40.2650, -74.6140), (40.2705, -74.6125), (40.2810, -74.6100), (40.2890, -74.6125), (40.2975, -74.6105), (40.3040, -74.6150), (40.3170, -74.6240), (40.3420, -74.6520), (40.3495, -74.6595)), 14, 400, 'S284'),
    # the night march: the ten stones of 1914 in their order
    'night-hamilton': (((40.21273, -74.75858), (40.2187, -74.7380), (40.2215, -74.7285), (40.2243, -74.7177), (40.2318, -74.7015), (40.2345, -74.6930), (40.2355, -74.6885)), 14, 170, 'S280'),
    'night-quakerbridge': (((40.2355, -74.6885), (40.25215, -74.68287), (40.26382, -74.6758), (40.26847, -74.67223), (40.2790, -74.6690), (40.2985, -74.6775), (40.3055, -74.6835), (40.3083, -74.67983), (40.32217, -74.68093), (40.3340, -74.6815)), 14, 400, 'S280'),
    # Princeton to Morristown by the markers of the Daughters of the American Revolution (S290)
    'kingston-griggstown': (((40.3754, -74.6135), (40.3870, -74.6200), (40.3990, -74.6270), (40.4150, -74.6270), (40.43015, -74.61723), (40.43913, -74.6170)), 14, 700, 'S290'),
    'griggstown-somerset': (((40.4394, -74.6190), (40.4480, -74.6120), (40.4640, -74.5870), (40.4730, -74.5740), (40.4850, -74.5780), (40.4999, -74.5877)), 14, 700, 'S290'),
    'pluckemin-bedminster': (((40.6465, -74.6402), (40.6600, -74.6455), (40.6805, -74.6455), (40.6850, -74.6330), (40.6950, -74.6230)), 14, 700, 'S290'),
    # Pennsylvania
    'philadelphia-frankford': (((39.9510, -75.1435), (39.9625, -75.1400), (39.9690, -75.1345), (39.9860, -75.1190), (40.0060, -75.0950), (40.0170, -75.0840)), 14, 900, 'S284'),
    'frankford-bristol': (((40.0170, -75.0840), (40.0270, -75.0620), (40.0410, -75.0300), (40.0520, -75.0110), (40.0655, -74.9805), (40.0820, -74.9500), (40.0935, -74.9150), (40.0985, -74.8850), (40.1000, -74.8560)), 14, 900, 'S284'),
    'bristol-tullytown': (((40.1000, -74.8560), (40.1130, -74.8450), (40.1270, -74.8300), (40.1395, -74.8150)), 14, 700, 'S284'),
    'tullytown-ferry': (((40.1395, -74.8150), (40.1500, -74.8110), (40.1700, -74.8100), (40.1830, -74.8080), (40.2000, -74.7900), (40.2085, -74.7760)), 14, 1300, 'S284'),
    'newtown-bristol': (((40.2293, -74.9368), (40.2050, -74.9350), (40.1745, -74.9225), (40.1500, -74.8970), (40.1250, -74.8720), (40.1020, -74.8580)), 14, 1300, 'S284'),
}


SURVEYED = {'pluckemin-raritan': A106(S(NW, '388,747') + S(SW, '430,45 450,107 460,123 437,160 427,200 443,260 433,305'))}          # where the guide is of today's road, the survey the line is held against


def main():
    done = json.load(open(OUT)) if os.path.exists(OUT) else {}; only = sys.argv[2:]
    for k, (guide, z, w, src, *line) in GUIDES.items():
        if (only and k not in only) or (not only and k in done and done[k].get('guide') == [list(q) for q in guide]): continue
        line, on = trace(guide, z, w, bool(line)); g = [guide[0]] + [q for q in guide[1:-1]] + [guide[-1]]
        done[k] = {'line': line, 'guide': guide, 'by': src, 'off': off(line, SURVEYED.get(k, g)), 'on_road': round(on, 3)}; print('%-24s %4d points, on a road %.0f%%, survey to road: median %d, worst %d m' % (k, len(line), on * 100, *done[k]['off']), flush=True)
    done = {k: done[k] for k in GUIDES if k in done}; json.dump(done, open(OUT, 'w'), separators=(',', ':'))


if __name__ == '__main__': main()
