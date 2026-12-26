"""What the park's own inventory of the first day's ground (S303) adds (26 Dec 2026): the stone wall on Oak Ridge, the thicket on Oak Hill, McLean's grove, and the edge of the seminary grove, where the rail breastwork stood.

  python3 12_park_inventory.py <figure 4 as a picture> <path of gettysburg_1863_ink.json>

Figure 4 (PDF page 42; `pdfimages -f 42 -l 42 -all`) is the park historian Kathy Georg Harrison's map of the ground in 1863. It is laid on Warren's scan by three places found by hand, then by matching its fences to those already
read off Warren, in blocks, and keeping the ones that agree. The picture itself is not hosted: only the lines below are read off it.
"""
import json, os, sys
from crop import *
from gettysburg_1863_cover import unpack
from woodmove import moved
from shapely.geometry import LineString, Polygon
import battlefile as bf
FIG, OUT = sys.argv[1:3]; I = json.load(open(OUT)); m = cv2.imread(FIG); ink = (m.max(2) < 150).astype(np.float32); off = np.array([2300, 1000]); sc = .5; sz = (1700, 1950)
H = np.array([(1257.7, 653.), (718.3, 1077.7), (1068., 1376.7)]); W = np.vstack([[4500, 2365], px((-1724, 670)), px((-1140, 130))]); M = np.linalg.solve(np.c_[H, np.ones(3)], W).T
R = np.zeros(sz[::-1], np.uint8)
for k, h, s in I['fences']: cv2.polylines(R, [np.int32((px(unpack(s)) - off) * sc * 8)], False, 255, 1, cv2.LINE_AA, 3)
R = cv2.GaussianBlur(R.astype(np.float32), (0, 0), 1.5)
for tol, B, S in ((30, 420, 70), (20, 320, 40), (14, 260, 24), (10, 220, 14)):
    N = M.copy(); N[:, 2] -= off; X = cv2.GaussianBlur(cv2.warpAffine(ink, N * sc, sz, flags=cv2.INTER_AREA), (0, 0), 1.5); c = []
    for y in range(S, sz[1] - B - S, B // 3):
        for x in range(S, sz[0] - B - S, B // 3):
            t = X[y:y + B, x:x + B]
            if (t > .15).mean() < .01: continue
            q = cv2.matchTemplate(R[y - S:y + B + S, x - S:x + B + S], t, cv2.TM_CCOEFF_NORMED); _, v, _, l = cv2.minMaxLoc(q); z = q.copy(); cv2.circle(z, l, 8, -1, -1)
            if v > .2 and v - z.max() > .03: c.append((x + B / 2, y + B / 2, l[0] - S, l[1] - S))
    c = np.array(c); a = c[:, :2] / sc + off; b = a + c[:, 2:] / sc; V = cv2.invertAffineTransform(M); h = (V[:, :2] @ a.T).T + V[:, 2]
    M, ok = cv2.estimateAffine2D(h.astype(np.float32), b.astype(np.float32), ransacReprojThreshold=tol); r = np.hypot(*((M[:, :2] @ h.T).T + M[:, 2] - b).T) * 1.21
print('figure 4 on Warren: %d blocks, %d agree, %.1f m at the median of those, %.1f of all' % (len(c), ok.sum(), np.median(r[ok[:, 0] > 0]), np.median(r)))


def gr(q): q = (M[:, :2] @ np.asarray(q, float).T).T + M[:, 2]; return F.xy(*F.warren_to_ground(q).T)
def pk(P): return bf.pack([(b, a) for a, b in F.latlon(np.asarray(P, float))])
# points read by eye on enlargements of the figure: (x, y of the enlargement's corner, times)
at = lambda x0, y0, k, *P: gr([(x0 + a / k, y0 + b / k) for a, b in P])
WALL_N = at(1080, 380, 6, (450, 330), (485, 420), (510, 520), (516, 600), (508, 720), (500, 850), (495, 985))
WALL_S = at(1100, 550, 6, (358, 85), (357, 230), (352, 370), (338, 520), (320, 745), (312, 900), (305, 1060), (300, 1180), (297, 1312), (255, 1345), (190, 1450))
GROVE = at(1100, 550, 6, (385, 430), (440, 425), (530, 445), (610, 520), (612, 610), (690, 655), (775, 655), (800, 735), (860, 745), (925, 900), (930, 1080), (880, 1150), (820, 1160), (755, 1100), (720, 1010), (600, 940), (480, 800), (375, 720), (400, 600), (380, 560), (385, 430))
EDGE = at(900, 1130, 3, (268, 548), (268, 735), (250, 800), (241, 930), (235, 1072))      # the inner of the two lines there: a lane runs outside it
PATCH = at(1080, 380, 6, (430, 325), (380, 370), (362, 450), (365, 560), (395, 640), (440, 660), (470, 760), (480, 830), (494, 830), (502, 700), (512, 600), (508, 520), (480, 410), (430, 325))      # brush on Forney's side of the wall; the park's layer has it (area 59), but 40 m out
T = {r['RECNO']: moved(r['RECNO'], p, False)[0] for r, p in layer('raw', 'cover63') if r['RECNO'] == 24}; T[59] = Polygon(PATCH).buffer(0)
rings = lambda g: [[pk(q.exterior.simplify(1.2).coords)] for q in getattr(g, 'geoms', [g]) if q.area > 25]
I.pop('oak_ridge_wall', None); I.update(oak_ridge_wall=[pk(WALL_N), pk(WALL_S)], grove=[[pk(GROVE)]], seminary_grove_edge=pk(EDGE), thicket=[[n, rings(g)] for n, g in sorted(T.items())])
json.dump(I, open(OUT, 'w'), separators=(',', ':'))
print('wall %.0f + %.0f m; grove %.2f ha; thicket %s ha; edge %.0f m' % (LineString(WALL_N).length, LineString(WALL_S).length, Polygon(GROVE).area / 1e4, [round(g.area / 1e4, 2) for g in T.values()], LineString(EDGE).length))
np.save('harr_M.npy', M)
