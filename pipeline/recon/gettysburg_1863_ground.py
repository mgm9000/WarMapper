"""The Gettysburg 1863 map against today's ground (25 Dec 2026). Changes nothing; needs the network once (elevation tiles, zoom 14, about 7 m a pixel).

  python3 pipeline/recon/gettysburg_1863_ground.py [CACHE_FOLDER]

1. RUNS. Every 20 m along each run: how high the drawn line stands above the lowest ground within 40 m either side of it. A run in its valley is at or near the bottom. Stretches of 100 m or more standing over 2 m up are listed.
2. HEIGHTS. Warren prints a height at some summits. His zero is not sea level as we know it, so the same number of feet lies between his and today's everywhere; what counts is how far each place strays from that.
"""
import json, math, os, subprocess, sys
import numpy as np
from shapely.geometry import LineString
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); sys.path.insert(0, os.path.join(ROOT, 'pipeline', 'georef'))
import gettysburg_warren_fits as F
CACHE = sys.argv[1] if len(sys.argv) > 1 else '/tmp/gettysburg-dem'; Z = 14; URL = 'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/%d/%d/%d.png'
# the number printed, and where (metres east and north of the Diamond), read off his sheet laid on the ground
WARREN = [(456, -1158, 1301, 'Oak Ridge'), (448, -1632, 912, 'McPherson Ridge, north of the bed'), (400, -313, 2055, 'the plain north of the town'), (496, -3278, 589, 'Herr Ridge'), (480, -3120, 363, 'Herr Ridge, the south knoll'), (425, -3964, 1207, 'west of Herr Ridge'), (484, -4423, 1852, 'above Knoxlyn'),
          (432, -763, -822, 'south-west of the town'), (424, 366, -480, 'east of Baltimore Street'), (408, 918, -466, 'by Rock Creek'), (444, 1740, -2173, 'McAllister\'s woods'), (444, 1666, -50, 'east of Rock Creek'), (424, 516, -3036, 'Granite Schoolhouse'), (364, 2130, -3266, 'by the Baltimore Pike'), (344, 2527, -5263, 'the south-east')]


def dem(P):
    from PIL import Image
    ll = F.latlon(np.asarray(P, float)); n = 256 * 2 ** Z; x = (ll[:, 1] + 180) / 360 * n - .5; y = (1 - np.arcsinh(np.tan(np.radians(ll[:, 0]))) / math.pi) / 2 * n - .5
    def tile(a, b):
        if (a, b) not in T:
            f = os.path.join(CACHE, '%d-%d.png' % (a, b)); os.makedirs(CACHE, exist_ok=True)
            if not os.path.exists(f): subprocess.run(['curl', '-sf', '-m', '60', '-o', f, URL % (Z, a, b)], check=True)
            q = np.asarray(Image.open(f).convert('RGB')).astype(float); T[a, b] = q[..., 0] * 256 + q[..., 1] + q[..., 2] / 256 - 32768
        return T[a, b]
    out = np.zeros(len(x)); xi, yi = np.floor(x).astype(int), np.floor(y).astype(int); fx, fy = x - xi, y - yi
    for dx in (0, 1):
        for dy in (0, 1):
            w = (fx if dx else 1 - fx) * (fy if dy else 1 - fy); X, Y = xi + dx, yi + dy
            for a, b in set(zip(X // 256, Y // 256)): m = (X // 256 == a) & (Y // 256 == b); out[m] += w[m] * tile(a, b)[Y[m] % 256, X[m] % 256]
    return out


T = {}


def runs():
    rows = []; over = []; step = 20
    for f in json.load(open(os.path.join(ROOT, 'data', 'recon', 'gettysburg-1863.geojson'), encoding='utf-8'))['features']:
        p = f['properties']
        if p['kind'] != 'stream': continue
        for c in f['geometry']['coordinates'] if f['geometry']['type'] == 'MultiLineString' else [f['geometry']['coordinates']]:
            c = np.array(c); l = LineString(F.xy(c[:, 1], c[:, 0])); s = np.arange(10, l.length - 10, step)
            if len(s) < 3: continue
            A = np.array([l.interpolate(q).coords[0] for q in s]); B = np.array([l.interpolate(min(q + 8, l.length)).coords[0] for q in s]) - np.array([l.interpolate(max(q - 8, 0)).coords[0] for q in s]); B /= np.hypot(*B.T)[:, None] + 1e-9; N = np.c_[-B[:, 1], B[:, 0]]
            off = np.arange(-40, 41, 5); H = dem((A[:, None] + off[None, :, None] * N[:, None]).reshape(-1, 2)).reshape(len(s), -1); up = H[:, 8] - H.min(1); over += list(up); hi = up > 2; i = 0
            while i < len(s):
                if hi[i]:
                    j = i
                    while j + 1 < len(s) and hi[j + 1]: j += 1
                    if (j - i + 1) * step >= 100: m = A[(i + j) // 2]; ll = F.latlon([m])[0]; rows.append((p.get('name') or p['desc'], p['source_id'], (j - i + 1) * step, up[i:j + 1].max(), ll[0], ll[1], m))
                    i = j
                i += 1
    over = np.array(over); print('runs: %d places; above the lowest ground within 40 m: median %.1f m, 90th percentile %.1f m; more than 2 m up at %.0f%%' % (len(over), np.median(over), np.percentile(over, 90), 100 * (over > 2).mean()))
    for r in sorted(rows, key=lambda r: -r[2]): print('  %-16s %s  %4d m long, up to %.1f m up, near %.4f, %.4f  (%d, %d)' % (*r[:6], *r[6]))


def heights():
    P = np.array([w[1:3] for w in WARREN], float); g = np.arange(-60, 61, 10); top = np.array([dem([(x + a, y + b) for a in g for b in g if a * a + b * b <= 3600]).max() for x, y in P]) / .3048; feet = np.array([w[0] for w in WARREN], float); d = top - feet; m = np.median(d)
    print('heights: today\'s less his: %.0f ft at the median; each place against that: median %.0f ft, worst %.0f ft' % (m, np.median(abs(d - m)), abs(d - m).max()))
    for w, t, q in zip(WARREN, top, d - m): print('  %-34s his %d, today %.0f ft; %+.0f' % (w[3], w[0], t, q))


if __name__ == '__main__': runs(); heights()
