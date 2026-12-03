"""3 Dec 2026 (Opus, register D-42): Kromayer's plan of the battle of Lake Trasimene (1922) fitted to the ground for the playback
`trasimene` (map kromayer-1922, source S239).

Input: J. Kromayer and G. Veith, Schlachten-Atlas zur antiken Kriegsgeschichte, Römische Abteilung, Blatt 4 (Leipzig: Wagner & Debes,
1922), map 2, "Schlacht am Trasimenischen See 217 v. Chr.", 1:50,000. Universitätsbibliothek Heidelberg, kromayer1922lfg1, scan page
0027 (public domain work; the scan under the Public Domain Mark). The picture used is the library's scan at half size, taken from the PDF
Morgan downloaded (kromayer1922lfg1.pdf, page 28): 1582 x 2189 pixels, against the full scan's 3152 x 4361 served by IIIF. It is not kept
in the repo; pass its path, or set KROMAYER_BLATT04:

    python3 pipeline/georef/trasimene_kromayer_1922_2026_12_03.py /path/to/blatt04-half.jpg

Control points, none from a gazetteer (PWG-44): the two islands (the centre of each outline) and twelve summits where the plate prints a
spot height on a hill top, each matched to the summit of the same hill on the Mapzen Terrarium elevation tiles (S185) at tile zoom 13,
about 14 m a cell. Lake shores are kept back as checks: the plate draws the water at 259 m and today's tiles carry it lower, so its
headlands stand a little inland of today's. A best-fit turn, uniform scale and shift (least squares, in Web Mercator) is used; the affine
fit was tried and is no better (see the fit file). The scale comes out within 0.2 per cent of the plate's own scale bar.

The picture is cropped to map 2's frame. The inset in its top right corner (map 4, Fuchs's reading, at 1:100,000) is made transparent, as
the insets of Mouzon's map are (pipeline/georef/carolinas_mouzon_picture_2026_11_27.py). Writes playbacks/trasimene/kromayer-1922.webp
and pipeline/georef/trasimene_kromayer_1922_fit.json.
"""
import json
import math
import os
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
OUT = os.path.join(ROOT, 'playbacks', 'trasimene', 'kromayer-1922.webp')
FIT = os.path.join(HERE, 'trasimene_kromayer_1922_fit.json')
SIZE = (1582, 2189)                 # the half-size picture
SCAN = (3152, 4361)                 # the full scan, as the IIIF service describes it
IIIF = 'https://digi.ub.uni-heidelberg.de/iiif/2/kromayer1922lfg1%3ABlatt_04b.jpg'
CROP = (120, 1123, 1385, 1902)      # map 2's frame (its inner line), in half-size pixels
INSET = (961, 1123, 1385, 1386)     # map 4's box over map 2's top right corner, with its double frame line: made transparent
BAR_PX = (143, 224, 305, 386, 467)  # scale bar ticks: 1000 m left of 0, then 0, 1, 2 and 3 km (read on the pixel rows 1879 to 1884)
R = 6378137.0
LAT0 = 43.18

HOW_SPOT = ('spot height diamond read on a crop enlarged 3 times (grid every 20 px); matched to the highest cell of the same hill on the '
            'Terrarium tiles at zoom 13')
HOW_TRIG = ('spot height triangle read on a crop enlarged 3 to 5 times; matched to the highest cell of the same hill on the Terrarium '
            'tiles at zoom 13')
HOW_ISLAND = ("centre of the island's outline on the plate (the outline filled by machine from a crop and checked against a crop "
              "enlarged 5 times); centre of the island on the Terrarium tiles at zoom 13 (the dry cells inside the lake's flat)")
HOW_SHORE = ("tip of the headland's shore line on a crop enlarged 5 times; tip of today's shore on the Terrarium tiles at zoom 13 "
             "(edge of the lake's flat)")
# (name, plate pixel (half size), lat, lon, how read, used in the fit, plate height m, tiles height m)
POINTS = [
    ('Isola Maggiore (centre)', (568.9, 1602.9), 43.17580, 12.09146, HOW_ISLAND, True, None, None),
    ('Isola Minore (centre)', (642.4, 1569.2), 43.17957, 12.10268, HOW_ISLAND, True, None, None),
    ('Spot height 487, hill north-east of Terontola', (208.0, 1168.0), 43.22325, 12.03595, HOW_SPOT, True, 487, 477),
    ('Spot height 488, hill east of Terontola', (199.3, 1264.0), 43.21237, 12.03492, HOW_SPOT, True, 488, 478),
    ('Spot height 439, Monte Gualandro', (222.6, 1335.4), 43.20524, 12.03853, HOW_TRIG, True, 439, 437),
    ('Spot height 362, hill by C. Dogana', (266.7, 1411.0), 43.19623, 12.04608, HOW_SPOT, True, 362, 380),
    ('Spot height 635, Poggio Bandito', (919.3, 1229.3), 43.21762, 12.14427, HOW_TRIG, True, 635, 631),
    ('Spot height 331, the Montigeto hill', (768.7, 1413.3), 43.19648, 12.12178, HOW_SPOT, True, 331, 324),
    ('Spot height 575, by C. Pierla', (981.7, 1387.3), 43.20098, 12.15371, HOW_SPOT, True, 575, 567),
    ('Spot height 536, north of Monte Ruffiano', (1154.3, 1402.7), 43.19961, 12.18032, HOW_SPOT, True, 536, 532),
    ('Spot height 566', (1222.5, 1437.3), 43.19523, 12.19010, HOW_SPOT, True, 566, 561),
    ('Spot height 565', (1254.3, 1460.0), 43.19235, 12.19594, HOW_SPOT, True, 565, 563),
    ('Spot height 436, above S. Vito', (1269.3, 1593.3), 43.17783, 12.19834, HOW_SPOT, True, 436, 427),
    ('Spot height 451, above Torricella', (1333.0, 1769.0), 43.15830, 12.20744, HOW_SPOT, True, 451, 437),
    ("Passignano's point (shore)", (875.0, 1541.0), 43.18259, 12.13766, HOW_SHORE, False, None, None),
    ('Point at Monte del Lago (shore)', (1017.0, 1886.0), 43.14490, 12.15920, HOW_SHORE, False, None, None),
]
NOT_USED = ("Kept back as checks: the two rocky headlands, because the plate's water stands at 259 m, above today's, so its shore lies "
            "inland of today's (both fall inland of today's tip, by the figures below); fitting to them would pull the plan that way. "
            "Not used at all: the point at Torricella (today's shore there is a straight beach on the tiles, with no point to match), the "
            "flat shores at Tuoro and Borghetto (the brief's warning: the shore has moved), spot heights that are not on a hill top (424, "
            "441, 541, 561, 485, 518, 382, 370, 373 and others: no summit on the tiles within 300 m), and Monte Ruffiano 434 (a triangle on "
            "a slope: the nearest summit on the tiles is 491 m).")


def merc(lat, lon):
    return np.array([math.radians(lon) * R, R * math.log(math.tan(math.pi / 4 + math.radians(lat) / 2))])


def unmerc(X, Y):
    return math.degrees(2 * math.atan(math.exp(Y / R)) - math.pi / 2), math.degrees(X / R)


def similarity(src, dst):
    n = len(src)
    A = np.zeros((2 * n, 4))
    b = np.zeros(2 * n)
    A[0::2] = np.c_[src[:, 0], src[:, 1], np.ones(n), np.zeros(n)]      # X = a x + b y + c, Y = b x - a y + d (image y runs down)
    A[1::2] = np.c_[-src[:, 1], src[:, 0], np.zeros(n), np.ones(n)]
    b[0::2], b[1::2] = dst[:, 0], dst[:, 1]
    p = np.linalg.lstsq(A, b, rcond=None)[0]
    return p, (lambda x, y: np.array([p[0] * x + p[1] * y + p[2], p[1] * x - p[0] * y + p[3]]))


def affine(src, dst):
    P = np.linalg.lstsq(np.c_[src, np.ones(len(src))], dst, rcond=None)[0]
    return P, (lambda x, y: np.array([x, y, 1.0]) @ P)


def fit_report(kind, src, dst, k):
    solve = similarity if kind == 'sim' else affine
    P, f = solve(src, dst)
    mis = [float(np.hypot(*(f(*s) - d)) * k) for s, d in zip(src, dst)]
    loo = []
    for i in range(len(src)):
        keep = [j for j in range(len(src)) if j != i]
        _, g = solve(src[keep], dst[keep])
        loo.append(float(np.hypot(*(g(*src[i]) - dst[i])) * k))
    return P, f, mis, loo


def main(path):
    im = Image.open(path)
    assert im.size == SIZE, 'expected the half-size picture of Blatt 4, %s pixels; got %s' % (SIZE, im.size)
    k = math.cos(math.radians(LAT0))      # Web Mercator metres to ground metres here
    used = [p for p in POINTS if p[5]]
    src = np.array([p[1] for p in used], float)
    dst = np.array([merc(p[2], p[3]) for p in used])
    P, f, mis, loo = fit_report('sim', src, dst, k)
    A, g, mis_a, loo_a = fit_report('aff', src, dst, k)
    m_px = math.hypot(P[0], P[1]) * k
    turn = math.degrees(math.atan2(P[1], P[0]))
    ax, ay = np.hypot(*A[0]) * k, np.hypot(*A[1]) * k
    shear = 90 - math.degrees(math.acos(abs(np.dot(A[0], A[1])) / (np.hypot(*A[0]) * np.hypot(*A[1]))))
    pts, i = [], 0
    for name, (x, y), la, lo, how, use, hp, ht in POINTS:
        d = (f(x, y) - merc(la, lo)) * k
        q = {'name': name, 'plate_px': [x, y], 'lat': la, 'lon': lo, 'how_read': how, 'used': use,
             'misfit_m': round(float(np.hypot(*d))), 'misfit_east_north_m': [round(float(d[0])), round(float(d[1]))]}
        if hp:
            q['height_plate_m'], q['height_tiles_m'] = hp, ht
        if use:
            q['left_out_m'] = round(loo[i])
            q['affine_misfit_m'], q['affine_left_out_m'] = round(mis_a[i]), round(loo_a[i])
            i += 1
        pts.append(q)
    rms = math.sqrt(np.mean(np.square(mis)))
    worst = max(zip(mis, [p[0] for p in used]))
    bar = (BAR_PX[4] - BAR_PX[1]) / 3.0       # pixels a kilometre on the plate's own scale bar
    L, T, Rr, B = CROP
    corners = []
    for x, y in ((L, T), (Rr, T), (Rr, B), (L, B)):
        la, lo = unmerc(*f(x, y))
        corners.append([round(la, 6), round(lo, 6)])
    sx, sy = SCAN[0] / SIZE[0], SCAN[1] / SIZE[1]
    region = [round(L * sx), round(T * sy), round(Rr * sx), round(B * sy)]
    a = np.asarray(im.convert('RGB').crop(CROP))
    alpha = np.full(a.shape[:2], 255, np.uint8)
    alpha[INSET[1] - T:INSET[3] - T + 1, INSET[0] - L:INSET[2] - L] = 0
    out = Image.fromarray(np.dstack([a, alpha]), 'RGBA')
    out.save(OUT, quality=80, method=6)
    res = {
        'map': 'kromayer-1922', 'source': 'S239',
        'picture': {'file': os.path.relpath(OUT, ROOT), 'size': list(out.size), 'bytes': os.path.getsize(OUT),
                    'from': 'half-size scan of Blatt 4 (1582 x 2189 px; full scan 3152 x 4361 px)'},
        'crop': list(CROP), 'inset_masked': list(INSET),
        'corners': corners, 'corners_order': 'top-left, top-right, bottom-right, bottom-left; [lat, lon]',
        'method': ('turn, uniform scale and shift (similarity) by least squares in Web Mercator on %d points: the two islands and %d '
                   'summits with a printed spot height, matched to the Mapzen Terrarium tiles (S185) at zoom 13. No gazetteer '
                   'point (PWG-44).' % (len(used), len(used) - 2)),
        'rms_m': round(rms), 'worst': {'name': worst[1], 'misfit_m': round(worst[0])},
        'm_per_px_ground': round(m_px, 3), 'turn_deg': round(turn, 2),
        'scale_bar': {'px_per_km': round(bar, 2), 'm_per_px': round(1000 / bar, 3),
                      'fit_against_bar_pct': round((m_px / (1000 / bar) - 1) * 100, 2),
                      'how': 'ticks at 0, 1, 2 and 3 km read on the pixel rows of the bar; the fit uses no part of it'},
        'left_out': {'max_m': round(max(loo)), 'mean_m': round(float(np.mean(loo)))},
        'affine': {'rms_m': round(math.sqrt(np.mean(np.square(mis_a)))), 'left_out_max_m': round(max(loo_a)),
                   'm_per_px_x': round(float(ax), 3), 'm_per_px_y': round(float(ay), 3), 'shear_deg': round(shear, 2),
                   'verdict': ('not used: only a little better than the similarity (RMS %d against %d m, worst left-out %d against %d m) '
                               'for two more unknowns; its two scales differ by %.1f per cent and its axes by %.1f degrees from square, '
                               'within what reading summits on 14 m tiles can tell, so no stretch of the paper or of the projection is '
                               'shown and the simpler fit is kept'
                               % (round(math.sqrt(np.mean(np.square(mis_a)))), round(rms), round(max(loo_a)), round(max(loo)),
                                  abs(ay / ax - 1) * 100, shear))},
        'checks': NOT_USED,
        'iiif': {'service': IIIF, 'width': SCAN[0], 'height': SCAN[1], 'tile': 256, 'scale_factors': [1, 2, 4, 8, 16, 32],
                 'region': region, 'reduced': round(SIZE[0] / SCAN[0], 5)},
        'points': pts,
    }
    json.dump(res, open(FIT, 'w'), indent=1, ensure_ascii=False)
    print(json.dumps({x: res[x] for x in ('rms_m', 'worst', 'm_per_px_ground', 'turn_deg', 'scale_bar', 'left_out', 'affine', 'corners')},
                     ensure_ascii=False, indent=1))


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else os.environ['KROMAYER_BLATT04'])
