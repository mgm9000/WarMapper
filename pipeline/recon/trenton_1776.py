"""Trenton, 26 December 1776: the reconstructed base map's features, to data/recon/trenton-1776.geojson.

  python3 pipeline/recon/trenton_1776.py        writes data/recon/trenton-1776.geojson and prints what it wrote

What this is. A WarMapper reconstruction, not a period map. Nothing here has been checked by a historian.

The roads. The measure is a road survey the Continental Army's own surveyors made of this ground in 1779, Erskine's sheet 87 B (S271): laid down with one shift, turn and scale it meets nine places over
12 km to 32 m rms, and four more that took no part in the fit to 18-56 m (pipeline/georef/trenton_1776_fits.py). Where today's road lies on his line within about 100 m the feature follows today's road
(OpenStreetMap, S39, or the USGS map, S147); where it does not, his line is drawn. So: the ferry road (24 m at the median) and Bear Tavern Road to Birmingham (12-27 m) are today's; the River road is today's
Grand Avenue and Sullivan Way as far as West State Street, and from there Erskine's line, which comes into the town up to 250 m north of West State Street, at the bend by the barracks (Yard, S21, has it
there too, and Stryker, p. 91, says so in words). The roads he only sketched (dashes) are low. The road Greene's column took from Birmingham is on no map of the time that was read: it is today's Upper
Ferry Road and Parkway Avenue, as D. H. Fischer (S273) and the driving tour (S63) give it, rated low. Faden (S37) is out by 0.6 to 3.7 km when a point is left out, so nothing is placed by him; in
Pennsylvania, where he is the only map, he says which roads there were and the lines are today's.

The town. The five streets are on their lines of today. The houses are Wiederhold's (S36), who drew them by rows: each is put on its side of its street at the distance along it that his sketch gives. South
of the English Church his sketch fits to about 30 m; north of it the sketch is squeezed, so those are spread to the head of the streets. The lanes, Petty's Run above the town and the mill pond are
Yard's (S21, printed 1898: not a map of the time), all low, at Morgan's word (24 Dec 2026).

The water is today's (pipeline/recon/trenton_1776_water.py). Yard has the river's edge by the barracks about 200 m further in than today: the bank from there to Calhoun Street is later fill.
"""
import json, math, os, sys
import numpy as np
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import substring

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); sys.path.insert(0, os.path.join(ROOT, 'pipeline', 'georef'))
import trenton_1776_fits as T

OUT = os.path.join(ROOT, 'data', 'recon', 'trenton-1776.geojson'); SHEET = [-74.965, 40.195, -74.700, 40.335]; DAY = ('1776-12-25', '1776-12-26')
WATER = json.load(open(os.path.join(HERE, 'trenton_1776_water.json')))
PE, PY, PW, P121 = (T.solve(P) for P in (T.ERSKINE, T.YARD, T.WIEDERHOLD, T.E121))
FEATURES = []


def lonlat(x, y): la, lo = T.ll(x, y); return [round(float(lo), 6), round(float(la), 6)]
def px(p, pts): return [lonlat(*T.at(p, u, v)) for u, v in pts]
def E(pts): return px(PE, pts)
def Y(pts): return px(PY, pts)
def LL(pts): return [[lo, la] for la, lo in pts]
def M(c): return [T.xy(p[1], p[0]) for p in c]                   # [lon, lat] -> metres
def back(g): return [lonlat(*q) for q in g.coords]


def osm():
    out = {}
    for ln in open(os.path.join(ROOT, 'data', 'osm', 'trenton.txt'), encoding='utf-8'):
        c, n, body = ln.rstrip('\n').split('|', 2); la = lo = 0; pts = []
        for i, pr in enumerate(body.split(';')):
            a, b = pr.split(','); la, lo = (int(a), int(b)) if i == 0 else (la + int(a), lo + int(b)); pts.append([lo / 1e5, la / 1e5])
        out.setdefault(n, []).append(pts)
    return out


O = osm()


def street(name, near=None, turn=False):
    """The named line of today's street map; `near` (lat, lon) picks the one that comes nearest to a point, `turn` runs it the other way."""
    L = O[name]; c = L[0] if near is None else min(L, key=lambda q: LineString(M(q)).distance(Point(T.xy(*near)))); return c[::-1] if turn else c


def between(c, a, b):
    """The part of a line from the place nearest a to the place nearest b (lat, lon)."""
    g = LineString(M(c)); s, e = g.project(Point(T.xy(*a))), g.project(Point(T.xy(*b))); return back(substring(g, s, e))


def feat(fid, layer, kind, desc, coords, src, method, conf, prec, basis, clip=True, shape='LineString', **more):
    if clip and shape == 'LineString':
        g = LineString(coords).intersection(box(*SHEET)); parts = [g] if g.geom_type == 'LineString' else [q for q in g.geoms if q.geom_type == 'LineString']; runs = [[[round(x, 6), round(y, 6)] for x, y in q.coords] for q in parts if q.length > 1e-5]
    else: runs = [coords]
    for n, run in enumerate(runs):
        p = dict(id=fid + ('' if n == 0 else '-%d' % (n + 1)), layer=layer, kind=kind, desc=desc, source_id=src, method=method, confidence=conf, precision_m=prec, basis=basis, review='Needs review'); p['from'], p['to'] = DAY; p.update({k: v for k, v in more.items() if v is not None})
        FEATURES.append(dict(type='Feature', properties=p, geometry=dict(type=shape, coordinates=run)))


FIT = 'His sheet fits the ground to about 40 m (each of nine places left out in turn). '
KING = LL([(40.2261, -74.76491), (40.2203, -74.76589), (40.21938, -74.76606)]); QUEEN = LL([(40.2257, -74.76456), (40.22015, -74.76421), (40.21816, -74.76413)])


def water():
    R = WATER['river']
    feat('TRE76-DELAWARE', 'river', 'river', 'The Delaware River and its islands', R, 'S274', 'traced', 'low', 200,
         'Today\'s banks and islands (USGS hydrography), because no map of the time that was read places them: Faden (S37) is out by one to two kilometres here and Erskine (S271) draws the river freehand between the ferries he '
         'surveyed, which fall 39 and 36 m from today\'s landings. At Trenton today\'s New Jersey bank is later fill: by Yard\'s map (S21) the edge of 1776 ran about 200 m further in by the barracks, with mills on it. '
         'Which of the islands stood in 1776 is not known; Faden draws a few, not in the same places.', shape='Polygon', name='Delaware River')
    C = WATER['creeks']; today = 'Today\'s line (USGS hydrography); '
    for fid, k, nm, desc, src, conf, prec, w, why in (
            ('JACOBS', 'jacobs', 'Jacobs Creek', 'Jacobs Creek, crossed by the army about 05:10', 'S271', 'medium', 60, 10, 'Erskine (S271) and Faden (S37) both draw and name it. The road crosses it 31 m from where Erskine\'s survey has the crossing, in a steep ravine he hatches on both sides.'),
            ('JACOBS-BRANCH', 'jacobs-branch', None, 'A branch of Jacobs Creek at the crossing', 'S271', 'medium', 60, 5, 'Erskine draws it joining Jacobs Creek at the crossing, with the slopes beside it.'),
            ('GOLD', 'gold', None, 'The creek below John Yard\'s (Gold Run today)', 'S271', 'low', 100, 6, 'Erskine draws a creek here from John Yard\'s to the river, without a name; Faden has a "Heath Creek" in about this place.'),
            ('SHABAKUNK', 'shabakunk', 'Shabakunk Creek', 'Shabakunk Creek, on the road to Princeton', 'S272', 'medium', 100, 8, 'Erskine\'s sheet 121 B (S272) names "Shabbycunk brook" where the Princeton road crosses it.'),
            ('SHABAKUNK-W', 'shabakunk-west', None, 'The west branch of the Shabakunk', 'S274', 'low', 100, 5, 'Not on a map of the time that was read: today\'s creek, drawn as part of the ground (SR-14).'),
            ('SHABAKUNK-L', 'shabakunk-little', None, 'The Little Shabakunk, on the road to Princeton', 'S272', 'medium', 100, 6, 'Erskine\'s sheet 121 B (S272) draws a brook crossing the road here, without a name.'),
            ('ASSUNPINK', 'assunpink', 'Assunpink Creek', 'Assunpink Creek, south and east of the town', 'S36', 'medium', 60, 16, 'Wiederhold (S36), Fischer (S21, facing p. 128), Erskine ("Sampinck Creek", S271) and Faden all draw it, with the bridge at the foot of Queen Street. '
             'Stryker: "doubtless much larger then than now" (S21, p. 91). Wiederhold and Fischer give it two mouths with a marshy island between; only today\'s one is drawn. Today it runs under the streets in part.')):
        line = C[k]
        if k == 'assunpink': o = street('Assunpink Creek'); o = o if o[0][1] < o[-1][1] else o[::-1]; line = o + [q for q in C[k] if q[1] > o[-1][1] + .0004]          # the street map's line as far as it goes: the tiles break at the culverts
        g = LineString(line).difference(Polygon(R[0])); line = [list(q) for q in max(getattr(g, 'geoms', [g]), key=lambda q: q.length).coords]          # it stops at the river's bank
        feat('TRE76-' + fid, 'creeks', 'stream', desc, line, src, 'traced', conf, prec, today + why, name=nm, width_m=w, min_px=1.1)
    feat('TRE76-PETTYS-UP', 'creeks', 'stream', "Petty's Run through the town", Y([(905, 1795), (915, 1775), (935, 1738), (1000, 1700), (1050, 1680), (1085, 1645), (1102, 1618), (1140, 1626), (1200, 1612), (1245, 1594), (1300, 1590), (1345, 1572), (1420, 1545), (1500, 1518), (1600, 1530), (1700, 1560), (1757, 1596)]), 'S21', 'traced', 'low', 60,
         'Yard\'s map of the town as it was in 1776, printed by Stryker in 1898 (p. 93): not a map of the time. It fits the streets to 13 m at the median, 45 m at worst. The run is under the streets today.', name="Petty's Run", width_m=3, min_px=.8)
    low = LineString(M(Y([(905, 1795)]) + E([(4364, 6960), (4395, 7030), (4412, 7065), (4405, 7090), (4400, 7130)]))); cr = LineString(M(street('Assunpink Creek'))); q = low.intersection(cr); assert not q.is_empty, "Petty's Run misses the creek"
    q = q if q.geom_type == 'Point' else q.geoms[0]; feat('TRE76-PETTYS-LOW', 'creeks', 'stream', "Petty's Run from the barracks to the Assunpink", back(substring(low, 0, low.project(q))), 'S271', 'traced', 'low', 80,
         'Erskine\'s survey, 1779, has the run pass west of the barracks and join the Assunpink above its mouth. ' + FIT + 'Yard (S21) takes it into the river instead, with mills on it.', name="Petty's Run", width_m=4, min_px=.9)
    pond = Y([(1146, 1968), (1160, 1950), (1200, 1941), (1250, 1955), (1310, 1966), (1350, 2002), (1372, 2044), (1338, 2034), (1300, 2003), (1250, 1990), (1180, 1984)]); feat('TRE76-POND', 'creeks', 'water', 'The mill pond above the Queen Street bridge', [pond + [pond[0]]], 'S21', 'traced', 'low', 80,
         'Yard\'s map (S21, p. 93). Stryker speaks of "the mill-dam at the bridge" on 2 January 1777 and Erskine marks a mill at the bridge in 1779 (S271); Wiederhold draws no pond, only marsh. How far it reached is Yard\'s reading.', shape='Polygon', name='Mill pond')


def march():
    ferry = between(street('Washington Crossing-Pennington Road'), (40.29684, -74.86653), (40.30918, -74.84857))
    feat('TRE76-ROAD-FERRY', 'road-march', 'road', "The road from McKonkey's Ferry to the Bear Tavern", LL([(40.29672, -74.86753)]) + ferry, 'S271', 'traced', 'medium', 50,
         'Erskine\'s survey, 1779 ("Slacks alias Macankys Ferry"). ' + FIT + 'Today\'s Washington Crossing-Pennington Road lies 24 m from his line at the median, so today\'s line is drawn. The driving tour (S63) names Continental Lane, 100-300 m north, for the first half mile; his line is nearer the road.', name='Ferry road', **{'class': 'main'})
    up = street('Bear Tavern Road', (40.31, -74.8486)); low = street('Bear Tavern Road', (40.27, -74.82)); a = between(up, (40.30918, -74.84857), (40.29175, -74.84041)); b = between(low, (40.28923, -74.84116), (40.26672, -74.81906))
    feat('TRE76-ROAD-RIVER-N', 'road-march', 'road', 'The River road from the Bear Tavern over Jacobs Creek to Birmingham', a + LL([(40.2908, -74.84043)]) + b, 'S271', 'traced', 'medium', 50,
         'Erskine\'s survey, 1779. ' + FIT + 'Today\'s Bear Tavern Road lies 12 m from his line at the median north of Jacobs Creek and 27 m south of it (116 m at worst), so today\'s line is drawn. S63 and D. H. Fischer (S273) name the same road.', name='River road', **{'class': 'main'})
    grand = LL([(40.26672, -74.81906), (40.26469, -74.81837), (40.26239, -74.81764), (40.2601, -74.81678), (40.25846, -74.81614)]); sul = street('Sullivan Way'); sul = sul if sul[0][1] > sul[-1][1] else sul[::-1]
    his = E([(3260, 6000), (3450, 6130), (3565, 6205), (3600, 6230), (3770, 6355), (3830, 6398), (3930, 6425), (3985, 6480), (4003, 6523), (4110, 6592), (4385, 6772), (4393, 6800)]); join = (40.2402, -74.80385); sul = between(sul, (40.25666, -74.81597), join)
    feat('TRE76-ROAD-RIVER-M', 'road-march', 'road', 'The River road from Birmingham past John Yard\'s (Sullivan\'s column)', grand + sul, 'S271', 'traced', 'medium', 80,
         'Erskine\'s survey, 1779. ' + FIT + 'Today\'s Grand Avenue and Sullivan Way, which D. H. Fischer (S273) and S63 give as the old road, lie about 40 m from his line at the median and 100 m at worst, so today\'s line is drawn.', name='River road', **{'class': 'main'})
    feat('TRE76-ROAD-RIVER-S', 'road-march', 'road', 'The River road into the town, by Colonel Cadwalader\'s to the bend by the barracks', [sul[-1]] + his + LL([(40.22052, -74.7681)]), 'S271', 'traced', 'medium', 60,
         'Erskine\'s survey, 1779, his own line. ' + FIT + 'Today\'s streets break off at 40.238 N; West State Street then runs 30 to 110 m south of his line as far as 40.226 N and up to 250 m south of it from there to the town. Stryker: Front Street "turned northward near the barracks into the River road at what is now Willow street" (S21, p. 91); Yard\'s map has the same bend.', name='River road', **{'class': 'main'})
    park = [(40.26672, -74.81906), (40.26805, -74.81454), (40.26791, -74.81343), (40.26751, -74.81094), (40.26705, -74.80907), (40.26591, -74.80617), (40.26453, -74.80359), (40.26319, -74.80132), (40.26207, -74.7995), (40.26061, -74.7975), (40.25905, -74.79596), (40.25646, -74.79357),
            (40.25156, -74.78907), (40.24705, -74.78487), (40.24505, -74.78369), (40.24318, -74.78171), (40.24209, -74.7796), (40.24063, -74.77627), (40.24032, -74.77561)]
    feat('TRE76-ROAD-GREENE', 'road-greene', 'road', 'The way of Greene\'s column from Birmingham to the Pennington road (the Scotch Road way)', LL(park), 'S273', 'traced', 'low', 300,
         'Today\'s Upper Ferry Road and Parkway Avenue (S39), which D. H. Fischer (S273) and the driving tour (S63) give for it. No map of the time that was read shows this road: Erskine (S271) draws no road south-east of Birmingham between the River road and the Pennington road, and Faden (S37) has Greene\'s column leave the ferry by a road of its own. Stryker says it went by "the Scotch road" (S21, pp. 142-144). It is the line the playback\'s route follows, so it is no check on that route.', name='Scotch road', **{'class': 'main'})
    penn = street('Pennington Road', (40.265, -74.785)); penn = penn if penn[0][1] > penn[-1][1] else penn[::-1]
    pa = street('Pennington Avenue', (40.236, -74.772)); pb = street('Pennington Avenue', (40.229, -74.768)); pa = pa if pa[0][1] > pa[-1][1] else pa[::-1]; pb = pb if pb[0][1] > pb[-1][1] else pb[::-1]
    feat('TRE76-ROAD-PENN-S', 'road-march', 'road', 'The Pennington road to the head of the town', between(penn, (40.28898, -74.78516), (40.24032, -74.77561)) + pa + pb, 'S21', 'traced', 'medium', 80,
         'Today\'s Pennington Road and Pennington Avenue (S39). Stryker: King and Queen Streets "diverged to Pennington and to Maidenhead" from the head of the town (S21, p. 90), and his picket posts are on it. Wiederhold and Fischer draw it. Erskine (S271) did not survey it: he sketches it in dashes 350 m from today\'s road at the median.', name='Pennington road', **{'class': 'main'})


def others():
    dash = 'Erskine (S271) draws this road in dashes: he knew of it but did not survey it. '
    feat('TRE76-ROAD-TO-PENN', 'roads-other', 'road', 'The road from the ferry to Pennington', E([(1400, 1992), (1313, 1645), (1820, 1610), (1890, 1505), (1930, 1415), (2555, 1380), (2625, 1262), (2830, 1257), (3160, 1175), (3800, 1130)]), 'S271', 'traced', 'medium', 60, 'Erskine\'s survey, 1779, his own line. ' + FIT + 'He has no road running straight east from the Bear Tavern, where County Road 546 goes today, so none is drawn.', name='road to Pennington', **{'class': 'main'})
    hunt = E([(3800, 1130), (3797, 1690), (3945, 1885), (3905, 2030)])
    feat('TRE76-ROAD-PENN-N', 'roads-other', 'road', 'The Pennington road from Pennington to Edward Hunt\'s', hunt, 'S271', 'traced', 'medium', 60, 'Erskine\'s survey, 1779, his own line. ' + FIT, name='Pennington road', **{'class': 'main'})
    feat('TRE76-ROAD-PENN-M', 'roads-other', 'road', 'The Pennington road below Edward Hunt\'s', [hunt[-1]] + LL([(40.3085, -74.7862), (40.30546, -74.78476)]) + street('Pennington Road', (40.30, -74.784)) + LL([(40.28898, -74.78516)]), 'S271', 'traced', 'low', 300, dash + 'The line is today\'s Pennington Road (S39).', name='Pennington road', **{'class': 'main'})
    w = street('West Upper Ferry Road'); w = w if w[0][1] > w[-1][1] else w[::-1]
    feat('TRE76-ROAD-HOWELL', 'roads-other', 'road', "The road from Birmingham down to Howell's Ferry", between(w, (40.26672, -74.81906), (40.25217, -74.84155)), 'S271', 'traced', 'low', 100, 'Erskine marks the turning "To Howells Ferry" at Everett\'s Tavern and draws its first 550 m, 34 m from today\'s West Upper Ferry Road at the median; D. H. Fischer (S273) gives today\'s road as the old one. The rest is today\'s line.', name="road to Howell's Ferry")
    feat('TRE76-ROAD-UPPER-NE', 'roads-other', 'road', 'The road from Birmingham north-east to the Pennington road', E([(2485, 4360), (2640, 4290), (2860, 4150), (2950, 4110), (3130, 4015), (3400, 3885), (3560, 3805), (3700, 3730), (3800, 3690), (3870, 3650), (3960, 3605)]) + LL([(40.28300, -74.77995)]), 'S271', 'traced', 'low', 300, dash + 'Today\'s Upper Ferry Road runs in the same direction, 300 m from it at the median; the airport has cut it.')
    feat('TRE76-ROAD-YARDLEY', 'roads-other', 'road', "The road from John Yard's down to Yardley's Ferry", E([(2702, 5250), (2610, 5345), (2410, 5470), (2310, 5500), (2215, 5475)]), 'S271', 'traced', 'medium', 60, 'Erskine\'s survey, 1779, his own line. ' + FIT + 'Today\'s Lower Ferry Road is on it.', name="road to Yardley's Ferry")
    feat('TRE76-ROAD-YARDLEY-NE', 'roads-other', 'road', "The road from John Yard's north-east to the Pennington road", E([(2702, 5250), (3000, 5080), (3080, 5030), (3290, 4920), (3400, 4860), (3530, 4790), (3760, 4680), (3870, 4640), (3990, 4590)]), 'S271', 'traced', 'low', 300, dash + 'Today\'s Lower Ferry Road runs about 190 m from it at the median.')
    dn = E([(2560, 1380), (2640, 1480), (2760, 1620), (2860, 1780), (2960, 1920), (3040, 2060), (3130, 2230), (3200, 2340), (3300, 2450), (3440, 2495), (3600, 2495), (3760, 2480), (3900, 2445), (3990, 2440)])
    feat('TRE76-ROAD-N-DASHED', 'roads-other', 'road', 'A road south-east from the road to Pennington', dn, 'S271', 'traced', 'low', 300, dash)
    une = LineString([M([q])[0] for q in [f for f in FEATURES if f['properties']['id'] == 'TRE76-ROAD-UPPER-NE'][0]['geometry']['coordinates']]); sc = street('Scotch Road'); g = LineString(M(sc)); cut = g.intersection(une); assert not cut.is_empty
    q = cut if cut.geom_type == 'Point' else list(cut.geoms)[0]; sc = back(substring(g, g.project(Point(T.xy(40.26378, -74.80231))), g.project(q)))
    feat('TRE76-ROAD-SCOTCH', 'road-greene', 'road', 'The Scotch Road', sc, 'S21', 'traced', 'low', 300, 'Today\'s Scotch Road (S39), on the strength of the name: Stryker has Greene\'s column take "the Scotch road" (S21, pp. 142-144). No map of the time that was read names a Scotch road or shows this line, so only the stretch between the two roads it must have joined is drawn. Its old course at the south end is lost (gap TG02).', name='Scotch Road')
    bruns = street('Brunswick Avenue', (40.23, -74.758)); b2 = street('Brunswick Avenue', (40.238, -74.75)); law = [(40.2452, -74.7425), (40.25, -74.7424), (40.254, -74.7421), (40.26, -74.7417), (40.265, -74.7405), (40.269, -74.74), (40.2715, -74.738), (40.2735, -74.7345), (40.2752, -74.733), (40.278, -74.7325), (40.285, -74.7313), (40.288, -74.7327), (40.292, -74.734), (40.295, -74.7318), (40.2995, -74.7277)]
    feat('TRE76-ROAD-PRINCETON', 'roads-other', 'road', 'The road to Maidenhead and Princeton', bruns + b2 + LL(law), 'S272', 'traced', 'medium', 60, 'Erskine\'s survey of 1780-81, sheet 121 B: laid down by its two ends it lies 34 m from today\'s Brunswick Avenue and Lawrenceville Road at the median, 124 m at worst, and 250 m from Princeton Avenue. Stryker: "the Maidenhead road, now Brunswick avenue" (S21, p. 102). Today\'s line is drawn, as far as Lawrenceville (Maidenhead).', name='road to Princeton', **{'class': 'main'})
    sb = sorted(O['South Broad Street'], key=lambda c: -max(q[1] for q in c)); bord = [p for c in sb for p in (c if c[0][1] > c[-1][1] else c[::-1])]
    feat('TRE76-ROAD-BORDENTOWN', 'roads-other', 'road', 'Queen Street south of the bridge and the road to Bordentown and Burlington', [p for p in bord if p[1] <= 40.21816], 'S271', 'traced', 'medium', 60, 'Erskine\'s survey, 1779, runs 8 m from today\'s streets at the median as far as the turning to the ferry. Beyond it he gives only the direction in dots; the line on is today\'s South Broad Street, where Yard (S21) writes "Road to Bordentown". Wiederhold and Fischer draw the road forking to Burlington, which is not placed.', name='road to Bordentown', **{'class': 'main'})
    feat('TRE76-ROAD-TRENTON-FERRY', 'roads-other', 'road', 'The road to the Trenton Ferry', E([(4718, 7272), (4455, 7490)]), 'S271', 'traced', 'medium', 60, 'Erskine\'s survey, 1779, his own line. ' + FIT + 'Yard (S21) has the same road as Ferry Street, 15 m from it.', name='ferry road')
    feat('TRE76-ROAD-BEATTY', 'roads-other', 'road', "The road to Beatty's Ferry, joining the Pennington road and the River road", LL([(40.22906, -74.76852)]) + between(street('Calhoun Street', (40.2255, -74.772)), (40.22906, -74.76852), (40.22303, -74.77434)) + Y([(558, 1610)]), 'S21', 'traced', 'low', 80, 'Stryker: "the road to Beatty\'s Ferry, now Calhoun street" (S21, p. 95); Yard\'s map has it. Wiederhold and Fischer both draw a road joining the two roads west of the town.', name="road to Beatty's Ferry")
    faden = 'Faden (S37) is the only map of the time read for this side of the river. He shows that there was such a road; left out of his fit, the nearest point moves %s, so he cannot place it. The line is today\'s %s.'
    nt = [(40.2944, -74.8691), (40.2938, -74.8705), (40.2905, -74.8775), (40.28666, -74.87946), (40.28497, -74.88081), (40.28152, -74.88534), (40.27841, -74.88986), (40.27497, -74.89303), (40.27255, -74.89548), (40.26634, -74.89575), (40.26462, -74.89801), (40.26414, -74.90163), (40.26276, -74.90932), (40.25876, -74.9143), (40.25221, -74.92154), (40.24566, -74.92968), (40.24255, -74.93376), (40.24014, -74.9362), (40.236, -74.93692), (40.23, -74.93738)]
    feat('TRE76-ROAD-NEWTOWN', 'roads-pa', 'road', "The road from Newtown to McKonkey's Ferry", LL(nt), 'S37', 'traced', 'low', 2200, faden % ('2.2 km', 'Washington Crossing Road'), name='road to Newtown', **{'class': 'main'})
    wr = [(40.2854, -74.8804), (40.2839, -74.88625), (40.28359, -74.89258), (40.28207, -74.90163), (40.28083, -74.91068), (40.28, -74.91792), (40.27841, -74.92787), (40.27497, -74.93964), (40.27566, -74.94688), (40.27324, -74.95593), (40.27241, -74.96)]
    feat('TRE76-ROAD-WRIGHTSTOWN', 'roads-pa', 'road', "The road from Wrightstown to McKonkey's Ferry", LL(wr), 'S37', 'traced', 'low', 2200, faden % ('2.2 km', 'Wrightstown Road'), name='road to Wrightstown')
    pr = street('River Road', (40.23, -74.80)); pr = pr if pr[0][1] > pr[-1][1] else pr[::-1]
    feat('TRE76-ROAD-PA-RIVER', 'roads-pa', 'road', "The road from Yardley's Ferry to the Trenton Ferry, Pennsylvania side", pr + LL([(40.2170, -74.7785), (40.2125, -74.7745), (40.2085, -74.7712)]), 'S37', 'traced', 'low', 900, faden % ('0.6 to 0.9 km', 'River Road'), name='road to the ferries')


def town():
    s = ' On its line of today (S39). Wiederhold\'s sketch (S36) meets the crossings of the four streets to 10-23 m, and Erskine (S271) and Yard (S21) have them there.'; mk = dict(clip=False)
    feat('TRE76-ST-KING', 'streets', 'road', 'King Street (Warren Street today)', KING, 'S36', 'traced', 'medium', 30, 'King Street, from the head of the town to Front Street.' + s, name='King Street', **{'class': 'main'})
    feat('TRE76-ST-QUEEN', 'streets', 'road', 'Queen Street (Broad Street today), to the bridge', QUEEN, 'S36', 'traced', 'medium', 30, 'Queen Street, from the head of the town to the bridge.' + s, name='Queen Street', **{'class': 'main'})
    feat('TRE76-ST-HEAD', 'streets', 'road', 'The head of King and Queen Streets', LL([(40.2261, -74.76491), (40.2257, -74.76456)]), 'S36', 'traced', 'medium', 30, 'The two streets meet here at the Pennington and Princeton roads.' + s, **{'class': 'main'})
    feat('TRE76-ST-SECOND', 'streets', 'road', 'Second Street (State Street today)', LL([(40.22052, -74.7681), (40.2203, -74.76589), (40.22015, -74.76421), (40.22033, -74.76186)]), 'S36', 'traced', 'medium', 30, 'Second Street, from the bend by the barracks to Quaker Lane.' + s, name='Second Street')
    e = street('East State Street'); e = e if e[0][0] < e[-1][0] else e[::-1]
    feat('TRE76-ST-SECOND-E', 'streets', 'road', 'Second Street, east of the houses', between(e, (40.22033, -74.76186), (40.2209, -74.7566)), 'S21', 'traced', 'low', 60, 'Stryker: past the Presbyterian Church Second Street "dwindled into a country road leading through an apple orchard" to the iron works on the creek (S21, p. 91). Wiederhold draws it running on east; Yard gives its line. Today\'s East State Street.')
    feat('TRE76-ST-THIRD', 'streets', 'road', 'Third Street (Hanover Street today)', LL([(40.22104, -74.76577), (40.22096, -74.76425), (40.22124, -74.76206)]), 'S36', 'traced', 'medium', 30, 'Third Street, from King Street to the Friends\' Meeting House; Wiederhold draws only the part between King and Queen.' + s, name='Third Street')
    feat('TRE76-ST-FRONT', 'streets', 'road', 'Front Street', LL([(40.22052, -74.7681), (40.21985, -74.76822), (40.21938, -74.76606), (40.21898, -74.76418)]), 'S36', 'traced', 'medium', 40, 'Front Street, from the barracks to Queen Street. Wiederhold draws only the curve from King Street to Queen; Stryker (S21, p. 91) and Yard take it on to the barracks.' + s, name='Front Street')
    y = 'Yard\'s map of the town as it was in 1776, printed by Stryker in 1898 (S21, p. 93): not a map of the time. It fits the streets to 13 m at the median, 45 m at worst.'
    for fid, nm, desc, pts in (('QUAKER', 'Quaker Lane', 'Quaker Lane (Montgomery Street today)', [(1288, 1842), (1292, 1764), (1294, 1702), (1300, 1505), (1300, 1392)]), ('FOURTH', 'Fourth Street', 'Fourth Street (Academy Street today)', [(1186, 1708), (1294, 1702), (1460, 1695)]),
                               ('DARK', 'Dark Lane', 'Dark Lane', [(1300, 1500), (1500, 1422)]), ('BEAKES', "Beakes's lane", 'The lane to the Beakes farm (Princeton Avenue today)', [(1212, 1415), (1370, 1200), (1505, 1025)])):
        feat('TRE76-LANE-' + fid, 'lanes', 'road', desc, Y(pts), 'S21', 'traced', 'low', 60, y + (' Stryker names it too (p. 91).' if fid == 'BEAKES' else ''), name=nm, **{'class': 'minor'})


def rect(x, y, w, d, a):
    """A house, w along the street and d deep, turned with the street, centred on x, y (metres)."""
    ca, sa = math.cos(a), math.sin(a); c = [(-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2)]; r = [lonlat(x + u * ca - v * sa, y + u * sa + v * ca) for u, v in c]; return r + [r[0]]


def hatched(x, y, w, d, a, cross=False):
    """A named building: its outline and slanting strokes in it, as Wiederhold draws his houses; a church has a cross instead, as on his sketch."""
    ca, sa = math.cos(a), math.sin(a); f = lambda u, v: lonlat(x + u * w / 2 * ca - v * d / 2 * sa, y + u * w / 2 * sa + v * d / 2 * ca)
    if cross: return [rect(x, y, w, d, a), [f(-1, 0), f(1, 0)], [f(0, -1), f(0, 1)]]
    return [rect(x, y, w, d, a)] + [[f(t - .25, -1), f(t + .25, 1)] for t in (-.6, -.2, .2, .6)]


def beside(line, s, side, w=9, d=8, gap=11):
    g = LineString(M(line)); p, q = g.interpolate(max(0, s - 1)), g.interpolate(min(g.length, s + 1)); a = math.atan2(q.y - p.y, q.x - p.x); m = g.interpolate(s); k = 1 if side == 'L' else -1
    return rect(m.x - math.sin(a) * k * (gap + d / 2), m.y + math.cos(a) * k * (gap + d / 2), w, d, a)


def buildings():
    def along(line, stops, v): g = LineString(M(line)); d = [g.project(Point(T.xy(*q))) for _, q in stops]; return float(np.interp(v, [a for a, _ in stops], d))
    # how far down his sheet (pixels) each place on the two streets is: head, church, Third, Second, then the curve of King Street round to Queen
    KS = KING + LL([(40.21898, -74.76418)]); ks = [(650, (40.2257, -74.76498)), (850, (40.2222, -74.76557)), (990, (40.22104, -74.76577)), (1125, (40.2203, -74.76589)), (1240, (40.21938, -74.76606)), (1400, (40.21898, -74.76418))]
    qs = [(650, (40.2257, -74.76456)), (850, (40.2222, -74.76434)), (990, (40.22096, -74.76425)), (1125, (40.22015, -74.76421)), (1341, (40.21898, -74.76418)), (1490, (40.21816, -74.76413))]
    H = {('KING-W', 'King Street, west side', 'R'): (KS, ks, [718, 751, 784, 813, 855, 888, 920, 955, 992, 1022, 1060, 1098, 1158, 1188, 1222, 1262, 1290, 1322, 1352]), ('KING-E', 'King Street, east side', 'L'): (KS, ks, [690, 742, 780, 812, 878, 933, 962, 1005, 1035, 1063, 1095, 1150, 1180, 1218, 1272, 1312, 1350]),
         ('QUEEN-W', 'Queen Street, west side', 'R'): (QUEEN, qs, [808, 833, 883, 1075, 1100, 1150, 1205, 1250, 1475]), ('QUEEN-E', 'Queen Street, east side', 'L'): (QUEEN, qs, [743, 800, 843, 880, 925, 992, 1035, 1090, 1148, 1173, 1205, 1230, 1258, 1275, 1305])}
    for (k, d, side), (line, st, ys) in H.items():
        for part, north, conf in (('N', True, 120), ('S', False, 50)):
            rs = [beside(line, along(line, st, v), side) for v in ys if (v < 850) == north]
            feat('TRE76-HOUSES-%s-%s' % (k, part), 'houses', 'detail', 'Houses on ' + d + (', north of the English Church' if north else ''), rs, 'S36', 'interpolated' if north else 'traced', 'low', conf,
                 'The houses Wiederhold draws on this side of the street, one for one: the side and the order are his, and the distance along the street is measured on his sketch' + (', stretched to reach the head of the town because he squeezes this part to about half its length' if north else '') + '. Each is drawn as a small rectangle, not to its size.', shape='MultiLineString')
    sb = [p for c in sorted(O['South Broad Street'], key=lambda c: -max(q[1] for q in c)) for p in (c if c[0][1] > c[-1][1] else c[::-1]) if p[1] <= 40.21816]
    rs = [beside(sb, m, s) for s, L in (('L', [30, 105, 128, 160, 190, 222, 255]), ('R', [122, 165, 200, 232, 262, 295, 325])) for m in L]
    feat('TRE76-HOUSES-SOUTH', 'houses', 'detail', 'Houses south of the bridge', rs, 'S36', 'interpolated', 'low', 120, 'The houses Wiederhold draws on both sides of the street south of the creek. His street curves where the real one is straight, so only their order and their rough distance from the bridge are his. Stryker counts "scarcely thirty houses below the creek" (S21, p. 90).', shape='MultiLineString')
    rs = [px(PW, [(a - 13, b - 8), (a + 13, b - 8), (a + 13, b + 8), (a - 13, b + 8), (a - 13, b - 8)]) for a, b in ((2150, 1096), (2190, 1096), (2180, 1152), (2032, 1348), (2085, 1348), (2195, 765), (2205, 955), (2200, 1020))]
    feat('TRE76-HOUSES-OTHER', 'houses', 'detail', 'Houses on Second Street, by the barracks and between the streets', rs, 'S36', 'traced', 'low', 60, 'Traced from Wiederhold\'s sketch by its fit on six points of the town (Georeference sheet).', shape='MultiLineString')
    u = LL([(40.21948, -74.7685)])[0]; x, y = T.xy(u[1], u[0]); a = math.radians(-14); f = lambda p, q: lonlat(x + p * math.cos(a) - q * math.sin(a), y + p * math.sin(a) + q * math.cos(a))
    bar = [f(*q) for q in ((20, 20), (-18, 20), (-18, -20), (20, -20), (20, -13), (-11, -13), (-11, 13), (20, 13), (20, 20))]
    bar = [bar] + [[f(-18, v), f(-11, v + 4)] for v in range(-19, 15, 5)] + [[f(u, v), f(u + 4, v + 7)] for u in range(-10, 16, 5) for v in (-20, 13)]
    feat('TRE76-BARRACKS', 'buildings', 'detail', 'The barracks', bar, 'S36', 'traced', 'medium', 40, 'On the standing building (marker, Georeference sheet). Wiederhold draws the U open to the east, as here, but 60 m or so nearer the creek. The size is roughly the building\'s; Erskine (S271) marks it by a sign only.', shape='MultiLineString', name='The barracks')
    def house(fid, nm, desc, la, lo, src, conf, prec, basis, s=12, layer='buildings'): X, Y0 = T.xy(la, lo); feat('TRE76-' + fid, layer, 'detail', desc, hatched(X, Y0, s, s * .8, math.radians(-10), 'CHURCH' in fid), src, 'traced', conf, prec, basis, shape='MultiLineString', name=nm)
    house('CHURCH', 'English Church', 'The English Church (St. Michael\'s)', 40.2222, -74.76535, 'S36', 'medium', 30, 'Wiederhold marks it with a cross, 28 m from the standing church, where it is drawn.', 18)
    house('RALLHQ', "Rall's headquarters", "Colonel Rall's headquarters, the house of Stacy Potts", 40.22248, -74.76587 - .0002, 'S21', 'medium', 40, 'Stryker: "a large frame house on the west side of King street, nearly opposite the English Church" (S21, p. 92). At the marker, moved to the west side of the street. Wiederhold does not letter it.', 15)
    house('MEETING', "Friends' Meeting House", "The Friends' Meeting House, quarters of the British dragoons", 40.22124 + .00012, -74.76206, 'S21', 'medium', 30, 'Stryker: on Third Street, "still stands" (S21, p. 96). Not on Wiederhold\'s sketch.', 14)
    c = px(PW, [(2320, 1062)])[0]; house('CHURCH2', None, 'The second church Wiederhold marks, east of Queen Street', c[1], c[0], 'S36', 'low', 60, 'A cross on Wiederhold\'s sketch between Second and Third Streets, not lettered: likely the Presbyterian church, which Stryker puts on Second Street (S21, p. 91).', 15)
    house('HERMITAGE', 'The Hermitage', "The Hermitage, General Dickinson's house: the jäger picket", 40.2277, -74.7834, 'S21', 'medium', 60, 'Stryker: "a part of this house still stands" (S21, p. 97). Erskine\'s line of the River road passes %d m from it.' % LineString(M([f for f in FEATURES if f['properties']['id'] == 'TRE76-ROAD-RIVER-S'][0]['geometry']['coordinates'])).distance(Point(T.xy(40.2277, -74.7834))) + '', 18)
    for fid, nm, desc, q in (('MOORE', "Benjamin Moore's", "Benjamin Moore's house", (2067, 3712)), ('EVERETT', "Everett's Tavern", "Everett's Tavern, at the Birmingham crossroads", (2497, 4366)), ('YARD', "John Yard's", "John Yard's house", (2697, 5252)), ('CADWALADER', "Colonel Cadwalader's", "Colonel Cadwalader's house", (3565, 6188)),
                             ('SCHOOL', 'school house', 'The school house at the Bear Tavern crossroads', (1398, 1995)), ('H1', None, 'A house on the River road', (1418, 2375)), ('H2', None, 'A house on the River road', (1462, 2642)), ('H3', None, 'A house on the River road', (1895, 3480)), ('H4', None, 'A house on the River road', (2923, 5663)), ('H5', None, 'A house on the River road', (3077, 5787)), ('H6', None, 'A house on the River road', (3460, 6148)), ('H7', None, 'A house on the River road', (3970, 6487)), ('HUNT', "Edward Hunt's", "Edward Hunt's house, on the Pennington road", (3893, 2030))):
        c = px(PE, [q])[0]; house('E-' + fid, nm, desc, c[1], c[0], 'S271', 'medium', 60, 'Erskine marks it in 1779, two and a half years after the battle. ' + FIT + (' Stryker has Washington stop at Benjamin Moore\'s "at Birmingham" (S21, p. 141); Erskine puts that house 1.6 km up the road from the crossroads.' if fid == 'MOORE' else ''), 16, 'farms')
    bx, by = T.xy(40.21806, -74.76413); br = [[lonlat(bx + s * 6, by - 15), lonlat(bx + s * 6, by + 15)] for s in (-1, 1)] + [[lonlat(bx + s * 6, by + e * 15), lonlat(bx + s * 10, by + e * 20)] for s in (-1, 1) for e in (-1, 1)]
    feat('TRE76-BRIDGE', 'buildings', 'detail', 'The bridge over the Assunpink at the foot of Queen Street', br, 'S36', 'traced', 'medium', 30, 'Where Broad Street crosses the creek today. Wiederhold, Fischer, Erskine and Faden all have the bridge here; Stryker: "a stone bridge spanned the creek" (S21, p. 91).', shape='MultiLineString', name='bridge')
    h = (40.21816 - .00012, -74.76413 + .00022); house('MILL', 'mill', 'The mill at the Queen Street bridge', h[0], h[1], 'S271', 'medium', 60, 'Erskine draws the sign of a mill beside the bridge, on its east side; Yard (S21) puts it at the south end and Wiederhold draws a building there.', 13)


def orchard():
    rows = [(x, y) for y in (718, 748, 773, 803, 830, 857, 880) for x in (2462, 2490, 2512)]; east = [(2545, 1003), (2572, 1042), (2590, 1025), (2592, 1065), (2618, 1055), (2525, 1085), (2620, 1100), (2655, 1097), (2533, 1127), (2565, 1138)]
    def tree(q): x, y = T.at(PW, *q); return [lonlat(x + 3.2 * math.cos(t), y + 3.2 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 9)]
    feat('TRE76-ORCHARD', 'orchard', 'detail', 'The orchard east of Queen Street', [tree(q) for q in rows], 'S36', 'traced', 'low', 80, 'The three rows of trees Wiederhold draws in front of the Lossberg regiment, traced by the fit of his sketch on the town. Stryker and the 1929 history (S22) call it an apple orchard.', shape='MultiLineString', name='orchard')
    feat('TRE76-ORCHARD-S', 'orchard', 'detail', 'Trees north of Second Street', [tree(q) for q in east], 'S36', 'traced', 'low', 80, 'The scattered trees Wiederhold draws by the Knyphausen regiment.', shape='MultiLineString')


def boundary():
    mid = max(O['Delaware River'], key=len)
    feat('TRE76-BND-NJ-PA', 'boundary', 'boundary', 'New Jersey and Pennsylvania, along the Delaware', mid, 'S39', 'interpolated', 'low', 300, 'The middle of today\'s river (OpenStreetMap), at Morgan\'s word (24 Dec 2026; SR-37). The river parted the two; no source read says where in the river the line ran in 1776.', clip=False)


def main():
    for f in (water, others, march, town, orchard, buildings, boundary): f()
    ids = [f['properties']['id'] for f in FEATURES]; assert len(ids) == len(set(ids)), 'an id twice'; assert not [i for i in FEATURES if i['properties']['confidence'] == 'high']
    json.dump(dict(type='FeatureCollection', name='trenton-1776', title='Trenton, December 1776: a WarMapper reconstruction', note='Written by pipeline/recon/trenton_1776.py. Every feature carries its source, method, confidence and dates.', sheet=SHEET, features=FEATURES), open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    n = {}
    for f in FEATURES: p = f['properties']; n.setdefault(p['layer'], []).append(p['confidence'])
    print('wrote', OUT, len(FEATURES), 'features,', os.path.getsize(OUT), 'bytes'); [print('  %-12s %2d  %s' % (k, len(v), {c: v.count(c) for c in set(v)})) for k, v in n.items()]


if __name__ == '__main__': main()
