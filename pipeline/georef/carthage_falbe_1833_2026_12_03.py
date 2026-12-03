"""3 Dec 2026, P-4 (Opus): Falbe's plan of Carthage (1833) fitted to the ground for the siege (map falbe-1833, source S238).

Input: Falbe, Plan du terrain et des ruines de Carthage, levé et dessiné en 1831 (Paris, 1833), 1:16,000; BnF Cartes et plans,
btv1b530984294; the public-domain scan on Wikimedia Commons, 7129 x 8870 pixels, 11,473,903 bytes, sha256 5f3764d7...a54. Not kept
in the repo (Morgan keeps it in WarMapper/maps-source); pass its path:

    python3 pipeline/georef/carthage_falbe_1833_2026_12_03.py /path/to/falbe.jpg

The plate is not drawn north up (turned about 34 degrees). Seven places drawn on both Falbe's plan and the 1897 survey (map
bordy-1897, fitted to 8-28 m), or with a precise modern point, give a best-fit turn, uniform scale and shift (least squares, in Web
Mercator). The scale comes out at 1.359 m a pixel on the ground, which is 1:16,000 at the scan's 300 dpi, so the plan is used at its own
scale. Sidi Bou Said is kept back as a check. The picture is cropped to the plan's frame, halved and placed by its four corners
(a parallelogram is drawn exactly). Writes falbe-1833.webp beside the siege's battle file and carthage_falbe_1833_fit.json.
"""
import json
import math
import os
import sys

import numpy as np
from PIL import Image
from pyproj import Transformer

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
OUT = os.path.join(ROOT, 'playbacks', 'carthage-siege', 'falbe-1833.webp')
CROP = (330, 350, 6870, 8470)   # the plan's frame, in scan pixels
SHA256 = '5f3764d7f4cc132e4911a7bc81fd439119ab1cc4cd6628108793473ba73efa54'
# (place, pixel on Falbe's plan, lat, lon, where the lat/lon comes from, used in the fit). The 1897 points are read off the fitted
# 1897 survey (its scan pixels are in the Georeference sheet); Falbe's own numbers: 63 amphitheatre, 64 circus, 58/62 the cisterns,
# 49 the island, 52 Byrsa.
POINTS = [('Amphitheatre (centre)', (3716, 5400), 36.856085, 10.315014, '1897 survey', True),
          ('Circus (centre of the track)', (3480, 5780), 36.850282, 10.315046, '1897 survey', True),
          ('Cisterns of La Malga (centre)', (4110, 5320), 36.859296, 10.319016, '1897 survey', True),
          ('Douar ech-Chott (village centre)', (3440, 6140), 36.846848, 10.317729, '1897 survey', True),
          ('Island of the round harbour (centre)', (3756, 6550), 36.845113, 10.325394, '1897 survey', True),
          ('Byrsa (the summit plateau)', (4040, 5900), 36.853544, 10.323737, '1897 survey', True),
          ('Borj el-Karraka, La Goulette', (1210, 7830), 36.81442, 10.303662, 'Wikidata Q42599356', True),
          ('Sidi Bou Said (village centre)', (6140, 5600), 36.871055, 10.347984, '1897 survey', False)]


def main(path):
    Image.MAX_IMAGE_PIXELS = None
    ll2m = Transformer.from_crs(4326, 3857, always_xy=True)
    m2ll = Transformer.from_crs(3857, 4326, always_xy=True)
    k = math.cos(math.radians(36.85))
    src = np.array([p[1] for p in POINTS], float)
    dst = np.array([ll2m.transform(p[3], p[2]) for p in POINTS])
    use = np.array([p[5] for p in POINTS])
    s, t = src[use] * np.array([1, -1]), dst[use]        # image y runs down
    n = len(s)
    A = np.zeros((2 * n, 4))
    b = np.zeros(2 * n)
    A[0::2] = np.c_[s[:, 0], -s[:, 1], np.ones(n), np.zeros(n)]
    A[1::2] = np.c_[s[:, 1], s[:, 0], np.zeros(n), np.ones(n)]
    b[0::2], b[1::2] = t[:, 0], t[:, 1]
    p = np.linalg.lstsq(A, b, rcond=None)[0]
    f = lambda x, y: (p[0] * x + p[1] * y + p[2], p[1] * x - p[0] * y + p[3])
    pts = []
    for (name, (x, y), la, lo, frm, used), (tx, ty) in zip(POINTS, dst):
        X, Y = f(x, y)
        pts.append({'name': name, 'falbe_px': [x, y], 'lat': la, 'lon': lo, 'from': frm, 'used': used,
                    'misfit_m': round(math.hypot(X - tx, Y - ty) * k)})
    L, T, R, B = CROP
    corners = []
    for x, y in ((L, T), (R, T), (R, B), (L, B)):
        lo, la = m2ll.transform(*f(x, y))
        corners.append([round(la, 6), round(lo, 6)])
    im = Image.open(path).crop(CROP)
    im = im.resize((im.width // 2, im.height // 2), Image.LANCZOS)
    im.save(OUT, quality=70, method=6)
    used = [q['misfit_m'] for q in pts if q['used']]
    out = {'corners': corners, 'size': list(im.size), 'crop': list(CROP), 'm_per_px_ground': round(math.hypot(p[0], p[1]) * k, 3),
           'turn_deg': round(math.degrees(math.atan2(p[1], p[0])), 1), 'rms_m': round(math.sqrt(sum(x * x for x in used) / len(used))),
           'points': pts,
           'cape': 'Cape Carthage checked by eye on an overlay of the two maps: within about 40 m'}
    json.dump(out, open(os.path.join(HERE, 'carthage_falbe_1833_fit.json'), 'w'), indent=1, ensure_ascii=False)
    print(json.dumps(out, ensure_ascii=False))


if __name__ == '__main__':
    main(sys.argv[1])
