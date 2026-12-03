"""3 Dec 2026, P-4 (Opus): the four pictures of the 1897 survey of Carthage for the siege (map bordy-1897, source S234).

Input: Harvard's GeoTIFF of the Carte archéologique et topographique des ruines de Carthage (layer harvard-g8254-c3-1895-c3),
https://hgl.harvard.edu/data/public/G8254_C3_1895_C3.tif, 17,285,183 bytes. It is not kept in the repo; pass its path:

    python3 pipeline/georef/carthage_bordy_1897_2026_12_03.py /path/to/G8254_C3_1895_C3.tif

The GeoTIFF is in Web Mercator (EPSG:3857) at 0.6 m a pixel, north up, so each picture's corners are its bounds turned into lon/lat.
Nothing is re-warped. Crop: the sheet's frame (scan pixels 520-10040 across, 820-12300 down). Halved (Lanczos) to 1.2 m a pixel and cut
2 by 2 so no picture is wider than 4096 pixels. Writes the four WebP pictures beside the siege's battle file and
carthage_bordy_1897_pieces.json (file, size, corners) for the workbook script. carthage_bordy_1897_checks.json holds the four check
points (Wikidata coordinates; the pixel where the place is drawn on the sheet, found by eye on 600-pixel crops; the misfit in metres).
Needs rasterio, pyproj and Pillow.
"""
import json
import math
import os
import sys

import numpy as np
import rasterio
from PIL import Image
from pyproj import Transformer
from rasterio.enums import Resampling
from rasterio.windows import Window

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
OUT = os.path.join(ROOT, 'playbacks', 'carthage-siege')
CROP = (520, 820, 10040, 12300)   # left, top, right, bottom in scan pixels
SHRINK = 2
SHA256 = 'd7ea48868fd8fbe1782c84310cf6b8f07ec8d43d4b6ad1f4653ae6e36f4f8422'
# (name, Wikidata item, lat, lon, offset in scan pixels from the Wikidata point to the place as drawn on the sheet)
CHECKS = [('Amphitheatre (centre of the arena)', 'Q2844404', 36.85612, 10.315078, (-15, 15)),
          ('Basilica of Damous el-Karita (centre of the nave)', 'Q2887146', 36.861613, 10.331193, (-30, 20)),
          ('Roman theatre (centre of the cavea)', 'Q18008299', 36.857737, 10.329436, (-5, 15)),
          ('Island of the round harbour (centre)', 'Q2743152', 36.8452, 10.3251, (55, 20))]


def main(path):
    d = rasterio.open(path)
    assert str(d.crs) == 'EPSG:3857', d.crs
    T = d.transform
    to_ll = Transformer.from_crs(3857, 4326, always_xy=True)
    L, Tp, R, B = CROP
    w, h = (R - L) // SHRINK, (B - Tp) // SHRINK
    a = np.moveaxis(d.read(window=Window(L, Tp, R - L, B - Tp), out_shape=(3, h, w), resampling=Resampling.lanczos), 0, -1)
    xs, ys = [0, w // 2, w], [0, h // 2, h]
    pieces = []
    for r in range(2):
        for c in range(2):
            x0, x1, y0, y1 = xs[c], xs[c + 1], ys[r], ys[r + 1]
            fn = 'bordy-1897-%d%d.webp' % (r, c)
            Image.fromarray(a[y0:y1, x0:x1]).save(os.path.join(OUT, fn), quality=72, method=6)
            X0, X1 = T.c + (L + x0 * SHRINK) * T.a, T.c + (L + x1 * SHRINK) * T.a
            Y0, Y1 = T.f + (Tp + y0 * SHRINK) * T.e, T.f + (Tp + y1 * SHRINK) * T.e
            cs = [to_ll.transform(X, Y) for X, Y in ((X0, Y0), (X1, Y0), (X1, Y1), (X0, Y1))]
            pieces.append({'file': fn, 'size': [x1 - x0, y1 - y0], 'corners': [[round(la, 6), round(lo, 6)] for lo, la in cs]})
    json.dump(pieces, open(os.path.join(HERE, 'carthage_bordy_1897_pieces.json'), 'w'), indent=1)
    to_m = Transformer.from_crs(4326, 3857, always_xy=True)
    checks = []
    for name, q, la, lo, (dx, dy) in CHECKS:
        X, Y = to_m.transform(lo, la)
        col, row = ~T * (X, Y)
        checks.append({'name': name, 'wikidata': q, 'lat': la, 'lon': lo, 'scan_px': [round(col + dx), round(row + dy)],
                       'misfit_m': round(math.hypot(dx, dy) * abs(T.a) * math.cos(math.radians(la)))})
    json.dump(checks, open(os.path.join(HERE, 'carthage_bordy_1897_checks.json'), 'w'), indent=1)
    print(json.dumps(pieces), json.dumps(checks))


if __name__ == '__main__':
    main(sys.argv[1])
