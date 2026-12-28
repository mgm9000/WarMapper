"""Gettysburg, July 1863: the reconstructed base map's features, part 2 (Prompt 3, 25 Dec 2026; the park's inventory, 26 Dec 2026): woods, orchards, single trees, wet ground, fences, houses, one field work. Run after gettysburg_1863.py, which writes part 1.

  python3 pipeline/recon/gettysburg_1863_cover.py

It reads gettysburg_1863_ink.json (everything read off Warren's scan, written by the scripts in gettysburg_1863_ink/), adds the features to data/recon/gettysburg-1863.geojson and writes the close-up marks to
playbacks/gettysburg/g63-*.marks.json. The marks are fetched by the page only when the reader comes close (docs/battle-file.md, kind `marks`; D-501).

Where things stand. The park's layers say what stood in 1863; its historians drew them by hand from Warren's sheet and old photographs, and they lie 20 m from his ink at the median, up to 180 m along the north edge. So each
of the park's fences was slid on to his line, and the woods, orchards and trees were moved with the fences round them. His sheet lies on today's ground to 6.5 m at the median (gettysburg_warren_fits.py).
"""
import glob, json, math, os, sys
from collections import Counter
import numpy as np
from shapely.geometry import LineString, MultiLineString, Point, Polygon, box
from shapely.ops import unary_union
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); sys.path[:0] = [HERE, os.path.join(ROOT, 'pipeline'), os.path.join(ROOT, 'pipeline', 'georef'), os.path.join(ROOT, 'tools')]
import battlefile as bf, data_io
import gettysburg_warren_fits as F
from gettysburg_1863_marks import woodmarks, orchmarks, ring, shade, zig, dashdot, dots

GEO = os.path.join(ROOT, 'data', 'recon', 'gettysburg-1863.geojson'); PAGE = os.path.join(ROOT, 'playbacks', 'gettysburg'); DAY = ('1863-07-01', '1863-07-03'); SQUARE = 2000.; FROM = 13.7
MINE = ('woods', 'orchards', 'wet', 'fences', 'houses', 'works'); OUT = []


def unpack(s):
    x = y = 0; o = []
    for q in s.split(';'): a, b = map(int, q.split(',')); x += a; y += b; o.append((x / 1e5, y / 1e5))
    o = np.array(o); return F.xy(o[:, 1], o[:, 0])
def LL(P): return [[round(float(b), 6), round(float(a), 6)] for a, b in F.latlon(np.asarray(P, float))]
def area(R): return unary_union([Polygon(unpack(r[0]), [unpack(h) for h in r[1:]]).buffer(0) for r in R])
def polys(g): return [q for q in getattr(g, 'geoms', [g]) if q.geom_type == 'Polygon' and q.area > 20]


def feat(fid, layer, kind, desc, geom, coords, src, method, conf, prec, basis, **more):
    p = dict(id='GET63-' + fid, layer=layer, kind=kind, desc=desc, source_id=src, method=method, confidence=conf, precision_m=prec, basis=basis, review='Needs review'); p['from'], p['to'] = DAY; p.update({k: v for k, v in more.items() if v is not None})
    OUT.append(dict(type='Feature', properties=p, geometry=dict(type=geom, coordinates=coords)))


def block(P):
    """A house as a solid block, for the page's fine lines: its outline, and strokes both ways as close as the file can hold them (about a metre)."""
    g = Polygon(P).buffer(0); o = [list(map(tuple, q.exterior.coords)) for q in polys(g)]; x0, y0, x1, y1 = g.bounds; sx, sy = 1e-5 * F.MLON, 1e-5 * F.MLAT
    for a, b, step, up in ((y0, y1, sy, 0), (x0, x1, sx, 1)):
        for v in np.arange((math.floor(a / step) + 1) * step, b, step):
            l = g.intersection(LineString([(x0 - 1, v), (x1 + 1, v)] if not up else [(v, y0 - 1), (v, y1 + 1)]))
            o += [list(q.coords) for q in getattr(l, 'geoms', [l]) if q.geom_type == 'LineString' and q.length > .8]
    return o


def squares(name, layer, items, desc, src, conf, prec, basis, size=SQUARE):
    """Marks files, a square of ground each: `items` are (middle, [lines]); a mark goes to the square its middle is in."""
    by = {}
    for (x, y), m in items: by.setdefault((int(x // size), int(y // size)), []).extend(m)
    total = 0
    for n, k in enumerate(sorted(by), 1):
        L = [LL(q) for q in by[k]]; f = 'g63-%s-%d.marks.json' % (name, n); t = bf.marks(L); open(os.path.join(PAGE, f), 'w').write(t); total += len(t); a = np.vstack([np.array(q) for q in L]); (w, s), (e, nn) = a.min(0), a.max(0)
        feat('%s-MARKS-%d' % (name.upper(), n), layer, 'marks', desc, 'Polygon', [[[w, s], [e, s], [e, nn], [w, nn], [w, s]]], src, 'AI-extracted', conf, prec, basis, file=f, from_zoom=FROM)
    print('%s: %d files, %d lines, %d KB' % (name, len(by), sum(map(len, by.values())), total // 1024))


PK = 'The Park Service\'s 1863 layer of ground cover, drawn by its historians from old photographs and Warren\'s maps (S302). '
MOVED = 'Its outlines lie about 20 m from Warren\'s ink in the middle case and more at the north edge, so they were moved on to it with the fences round them.'
HERBST = (-1870, 440)
INV = 'the Park Service\'s inventory of the first day\'s ground (S303'
FARMS = (   # name, place, reach in metres, what Warren's letters say, still standing, the source's word on it since, and how good the place is in metres if not 20
    ('MCPHERSON', 'McPherson\'s', (-1700, 625), 62, 'McPherson\'s farm. Warren marks the southernmost of its four buildings stone and the others wood.', True, 'The stone barn still stands, 12 m from Warren\'s northernmost building, so that is most likely the barn, though he marks it wood. The Park Service\'s inventory (S303, p. 56) says the house, built before 1790 and gone in 1896, and the wagon shed stood here too in 1863.'),
    ('HERR', 'Herr Tavern', (-2627, 1255), 85, 'Herr Tavern and the buildings round it. Warren marks the large one south of the pike stone; north of it, one of brick and one of wood.', False, ''),
    ('HARMAN', 'Harman\'s', (-2430, -45), 75, 'E. Harman\'s farm. Warren marks one building brick and two wood.', False, 'The Park Service\'s layer of damage (S302) marks three buildings here as burned in the battle, without a day or an hour. Warren surveyed five years later, so these may be what was rebuilt.'),
    ('HERBST', 'Herbst\'s', (-2115, -235), 75, 'J. Herbst\'s farm. Warren marks its buildings wood.', False, 'The Park Service\'s layer of damage (S302) marks one building here as burned in the battle, without a day or an hour.'),
    ('THOMPSON', 'Thompson\'s', (-1150, 440), 75, 'Mrs. Thompson\'s and her neighbours, on both sides of the pike. Warren marks some stone, some brick and some wood.', False, ''),
    ('SEMINARY', 'Lutheran Seminary', (-1140, 140), 40, 'The Lutheran Seminary. Warren marks it brick.', True, 'It still stands: Warren\'s block lies on it to within the error of his sheet, for it is one of the 34 places his sheet was fitted by.'),
    ('SCHMUCKER', 'S. S. Schmucker\'s', (-1085, -45), 62, 'The houses south of the seminary. Warren marks one brick and the others wood.', False, ''),
    ('GRIMES', 'J. Grimes\'s', (-1165, 265), 45, 'The brick building north of the seminary.', False, ''),
    ('FORNEY', 'Forney\'s', (-1250, 1770), 62, 'J. Forney\'s farm. Warren marks its two buildings wood.', False, ''),
    ('MCLEAN', 'McLean\'s', (-795, 1640), 70, 'M. McLean\'s farm, at the foot of Oak Ridge. Warren marks its buildings wood.', True, 'The house and the barn still stand, by the Park Service\'s layer of historic buildings (S302).'),
    ('HAGY', 'Hagy\'s', (-640, 1145), 95, 'Hagy\'s, on the Mummasburg road. Warren marks the buildings wood.', False, ''),
    ('HOFFMAN', 'N. Hoffman\'s', (-1475, 2085), 80, 'N. Hoffman\'s, on the Mummasburg road.', False, ''),
    ('COBEAN', 'Cobean\'s', (-760, 2545), 80, 'S. Cobean\'s farm.', True, 'The house and the barn still stand, by the Park Service\'s layer of historic buildings (S302).'),
    ('BLOCHER', 'Blocher\'s', (95, 1850), 130, 'David and John Blocher\'s, by the forks of the Carlisle and Table Rock roads. Warren marks one building brick, others stone and wood.', True, 'One house still stands, by the Park Service\'s layer of historic buildings (S302).'),
    ('BENNER', 'Benner\'s', (840, 1790), 95, 'Josiah Benner\'s farm, on the Harrisburg road. Warren marks one building brick, one stone and two wood.', False, ''),
    ('SCOTT', 'T. Scott\'s', (640, 1365), 60, 'Thomas Scott\'s, on the Harrisburg road.', False, ''),
    ('ALMSHOUSE', 'almshouse', (365, 1015), 100, 'The county almshouse. Warren marks three buildings brick, one stone and the rest wood.', False, ''),
    ('CRAWFORD', 'J. Crawford\'s', (230, 775), 75, 'J. Crawford\'s. Warren marks one building brick and one wood.', False, ''),
    ('KITSMAN', 'Kitsman\'s', (-350, 835), 70, 'Kitsman\'s, on the Mummasburg road.', False, ''),
    ('COLLEGE', 'Pennsylvania College', (-355, 545), 90, 'Pennsylvania College. Warren marks its buildings brick.', True, 'The main building still stands: it is one of the 34 places his sheet was fitted by.'),
    ('BENDER', 'I. Bender\'s', (-1930, 1415), 60, 'I. Bender\'s farm, east of Willoughby Run.', False, ''),
    ('CULP', 'Wm. Culp\'s', (621, -194), 60, 'William Culp\'s farm, at the south-east edge of the town. Warren marks one of its buildings stone and the others wood.', True,
     'The house, the barn and three small buildings that were here in 1863 still stood in 1993, by the Park Service\'s layer of historic buildings (S302). Its barn lies about 18 m from Warren\'s northernmost building, and its house about 26 m from the one he marks stone. Which of the small ones is which has not been settled.'),
    ('BUSHMAN', 'M. Bushman\'s', (-1752, -4580), 60, 'M. Bushman\'s farm, well south of the first day\'s field. Warren marks the northern building stone and the southern one wood.', True,
     'The house and the barn were here in 1863 and still stood in 1993, by the Park Service\'s layer of historic buildings (S302). Both lie 30 to 40 m south of Warren\'s blocks, which are drawn where his sheet puts them: it fits the ground less well here than on the first day\'s field.', 40))
INK_KEEP = {1171, 1182, 1191, 1211, 1214,      # numbers in the ink file: Wm. Culp's (D-527) and 13 houses on the edge of the town (D-560), inside the rectangle below but not among the town's own blocks
            809, 956, 1036, 1043, 1104, 1172, 1414, 1422, 1423, 1425, 1432, 1433, 1435}


def main():
    I = json.load(open(os.path.join(HERE, 'gettysburg_1863_ink.json'), encoding='utf-8')); rng = np.random.default_rng(1863); G = json.load(open(GEO, encoding='utf-8')); G['features'] = [f for f in G['features'] if f['properties']['layer'] not in MINE]
    for f in glob.glob(os.path.join(PAGE, 'g63-*.marks.json')): os.remove(f)
    # ground kept clear of trees: a road, a run, and the names that lie on a wood (about their size where trees come in)
    roads = []; runs = []
    for f in G['features']:
        g = f['geometry']; k = f['properties']['kind']; C = [g['coordinates']] if g['type'] == 'LineString' else g['coordinates'] if g['type'] in ('MultiLineString', 'Polygon') else []
        for c in C:
            c = np.array(c); P = F.xy(c[:, 1], c[:, 0])
            if k in ('road', 'rail'): roads.append(LineString(P).buffer(5))
            elif k == 'water' and len(P) > 3: runs.append(Polygon(P).buffer(1))
            elif k == 'stream': runs.append(LineString(P).buffer(max(2, (f['properties'].get('width_m') or 2) / 2 + 1)))
    names = []; T = data_io.table('U.S. Civil War', 'Labels')
    for r in (dict(zip(T.head, r)) for r in T.rows):
        if r['playback_id'] == 'gettysburg' and r['show'] == 'recon' and r['kind'] in ('hill', 'landmark', 'area'):          # a landmark's name runs on from its dot, the others lie about it
            x, y = F.xy(float(r['lat']), float(r['lon'])); w = 5 * len(r['text']); names.append(box(x - 6, y - 8, x + 2 * w, y + 24) if r['kind'] == 'landmark' else box(x - w, y - 17, x + w, y + 13))
    clear = unary_union(roads + runs + names); bare = unary_union(roads + runs); C = Counter()

    # ---- woods: the tint, and the trees
    trees = []; groups = {}; grove = area(I['grove'])
    for n, conf, R in I['woods']:
        g = area(R); groups.setdefault('HERBST' if g.contains(Point(HERBST)) else conf, []).append(g); C['ha'] += g.area / 1e4
        for q in polys(g.difference(clear)): m, k = woodmarks(q, rng); C['trees'] += k; trees += mids(m)
    for n, R in I['woods_traced']:
        g = area(R); groups.setdefault('sw' if n[0] == 'W' and int(n[2:]) > 8 else 'edge', []).append(g); C['ha, traced'] += g.area / 1e4
        for q in polys(g.difference(clear)): m, k = woodmarks(q, rng); C['trees'] += k; trees += mids(m)
    kept = ' Where Warren and the park differ the park\'s outline is kept, as the nearer to 1863: on Oak Hill, for one, he draws trees where the park had a thicket.'
    byeye = 'Read by eye off Warren\'s sheet, in the strips along its west and east edges that the park\'s layer leaves out. They are the woods of 1868 to 1869: nothing here says how they stood in 1863.'
    for key, fid, desc, src, meth, conf, prec, basis, name in (
            ('HERBST', 'WOOD-HERBST', 'The wood on McPherson Ridge between the farm and Willoughby Run; many reports call it McPherson\'s Woods', 'S302', 'AI-extracted', 'medium', 15, PK + MOVED + ' Its north side lies along the fence Warren draws, to about 5 m, and its south side to about 10 m.', 'Herbst Woods'),
            ('medium', 'WOODS', 'Woods', 'S302', 'AI-extracted', 'medium', 20, PK + MOVED + kept, None),
            ('low', 'WOODS-UNSURE', 'A wood whose place is unsure', 'S302', 'AI-extracted', 'low', 60, PK + MOVED + ' Warren shows no wood just here.', None),
            ('edge', 'WOODS-EDGE', 'Woods at the edge of Warren\'s sheet', 'S300', 'traced', 'low', 30, byeye, None), ('sw', 'WOODS-SW', 'Woods at the edge of Warren\'s sheet', 'S300', 'traced', 'low', 70, byeye + ' This corner of his sheet is the worst fitted.', None)):
        feat(fid, 'woods', 'wood', desc, 'MultiPolygon', [[LL(q.exterior.coords)] + [LL(h.coords) for h in q.interiors] for g in groups[key] for q in polys(g.difference(grove))], src, meth, conf, prec, basis, name=name)
    feat('WOOD-MCLEAN', 'woods', 'wood', 'A grove on the east slope of Oak Ridge, behind the stone wall', 'MultiPolygon', [[LL(q.exterior.coords)] for q in polys(grove)], 'S303', 'traced', 'medium', 15,
         'Read off the park historian Kathy Georg Harrison\'s map of the ground in 1863, in ' + INV + ', p. 40), laid on Warren\'s sheet to about 4 m. The inventory says the grove has been replanted to its limits at the battle (p. 76). Warren, five years later, draws only scattered trees here.', name='McLean\'s Grove')
    # ---- orchards and single trees (marks), wet ground (marks)
    for n, R in I['orchards']:
        g = area(R)
        for q in polys(g.difference(bare)): m, k = orchmarks(q, rng); C['orchard trees'] += k; trees += mids(m)
        C['orchards ha'] += g.area / 1e4
    for a, b in I['trees']:
        x, y = F.xy(b / 1e5, a / 1e5)
        if not bare.contains(Point(x, y)): trees.append(((x, y), [ring(x, y, 3.0)] + shade(x, y, 3.0, 2)[:1])); C['single trees'] += 1
    trees = [t for t in trees if not grove.buffer(4).contains(Point(t[0]))]; own = np.random.default_rng(1864)      # its own dice, so that no other tree moves
    for q in polys(grove.difference(clear)): m, k = woodmarks(q, own); C['trees'] += k; trees += mids(m)
    brush = []
    for n, R in I['thicket']:
        g = area([R[0]]) if len(R) == 1 else area(R); x0, y0, x1, y1 = g.bounds; inn = g.difference(clear).difference(unary_union([area(r) for _, _, r in I['woods']])).buffer(-2); C['thicket ha'] += g.area / 1e4
        for y in np.arange(y0, y1, 10):
            for x in np.arange(x0, x1, 10):
                a, b = x + own.uniform(-3.5, 3.5), y + own.uniform(-3.5, 3.5)
                if inn.contains(Point(a, b)): brush.append(((a, b), [ring(a, b, own.uniform(1.3, 2.1), 4)])); C['brush'] += 1
    squares('thicket', 'woods', brush, 'Thicket', 'S302', 'medium', 25, 'The Park Service\'s 1863 layer calls this area only "other" (S302). Its inventory of the ground says what it was: the west half of McLean\'s field, on the summit and east side of Oak Hill, was a thicket in 1863 and the east half open; it grew into woods later (S303, p. 59). The small patch by the wall is read off the map in the inventory (p. 40). Each mark stands for brush, not for a bush that was counted.', 9000.)
    squares('trees', 'woods', trees, 'Trees of the woods, orchards and fields', 'S302', 'medium', 20, PK + MOVED + ' Each tree of a wood or an orchard is a mark, as on Warren\'s sheet, not a tree that was counted; the single trees are the park\'s own points.')
    wet = []
    for n, R in I['wet']:
        for q in polys(area(R)):
            x0, y0, x1, y1 = q.bounds; inn = q.buffer(-2)
            for j, y in enumerate(np.arange(y0 + 5, y1, 13)):
                for x in np.arange(x0 + 6 + (j % 2) * 9, x1, 18):
                    if inn.contains(Point(x, y)) and not roads_at(roads, x, y): wet.append(((x, y), [[(x - 5.5, y), (x + 5.5, y)], [(x - 2.5, y), (x - 4.2, y + 3)], [(x, y), (x, y + 4)], [(x + 2.5, y), (x + 4.2, y + 3)]])); C['tufts'] += 1
    squares('wet', 'wet', wet, 'Wet ground', 'S302', 'medium', 25, 'The Park Service\'s layer calls 62 areas only "other". Laid on Warren\'s sheet they turn out to be of several kinds: 22 are the wet ground he marks with tufts of grass, and those are drawn. The rest are brush, or open and rocky ground beside a wood, and are left blank.', 9000.)

    # ---- fences
    items = []; km = Counter(); long = {'w': 'Worm fence', 'p': 'Post and rail fence', 's': 'Stone wall', '?': 'Fence, kind not read'}; stone = []
    wall = [LineString(unpack(s)) for s in I['oak_ridge_wall']]; by = unary_union([w.buffer(11) for w in wall]); FN = []
    for k, how, s in I['fences']:      # a fence read along the stone wall is the wall: it isn't drawn twice
        l = LineString(unpack(s)); d = l.difference(by) if l.intersection(by).length > 40 else l; C['fence m, now the wall'] += l.length - d.length; FN += [(k, q) for q in getattr(d, 'geoms', [d]) if q.length > 5]
    for k, l in FN:
        km[k] += l.length / 1000
        for i in range(max(1, round(l.length / 400))):
            n = max(1, round(l.length / 400)); from shapely.ops import substring; q = substring(l, i / n, (i + 1) / n, normalized=True)
            if q.length < 5: continue
            m = [zig(q)] if k == 'w' else dashdot(q) if k == 'p' else dots(q) if k == 's' else [list(q.coords)]
            if k == 'p' and not m: m = [list(q.coords)]
            c = q.interpolate(.5, normalized=True); items.append(((c.x, c.y), [x for x in m if len(x) > 1]))
    squares('fences', 'fences', items, 'Fences: worm (a zigzag), post and rail (dash and dot), stone wall (close dots); a plain thin line where the kind could not be read', 'S302', 'medium', 10,
            'Which fences there were is the Park Service\'s to say (its 1863 layer, S302). Where they ran and of what kind is read off Warren\'s sheet (S300) by program, with 14 more by eye on the field of the first day. On 130 pieces taken at random and judged by eye afterwards, the kind was right on 85 of the 93 where a fence can be seen, wrong on none, and left blank on 8. Pieces of the park\'s fences that no line of Warren\'s answers to are left off.')
    feat('WALL-OAK-RIDGE', 'fences', 'detail', 'Stone wall along the crest of Oak Ridge, the line between Forney\'s farm and McLean\'s. Baxter\'s brigade stood behind it, south of the Mummasburg road', 'MultiLineString', [LL(q) for w in wall for q in dots(w, 3.6)], 'S303', 'traced', 'medium', 15,
         'In ' + INV + '), a stone wall marked the edge of Forney\'s farm on Oak Ridge and helped to hide the Union line (p. 30); north of the road it lined the west side of McLean\'s field (pp. 58 and 59). Its line is read off the map of 1863 printed there (p. 40), laid on Warren\'s sheet to about 4 m; north of the road it falls on the boundary Warren draws. How far it reached at each end is the map\'s word alone. Reardon and Vossler (S55, p. 24) put Baxter\'s brigade behind it.', name='Stone wall on Oak Ridge')

    # ---- the one field work with a date and a line
    # ink, not the kind `entrenchment`: the page draws that as a red dashed line, which here would read as a Confederate brigade on the move
    e = np.array(LineString(unpack(I['seminary_grove_edge'])).segmentize(9).coords); t = np.gradient(e, axis=0); t /= np.hypot(*t.T)[:, None]; out = np.c_[t[:, 1], -t[:, 0]]; out *= np.where(out[:, :1] > 0, -1, 1)      # teeth towards the west, where the attack came from
    feat('WORK-SEMINARY', 'works', 'detail', 'Breastwork of stacked rails along the west edge of the seminary grove, where the First Corps made its last stand', 'MultiLineString', [LL(e), LL(e + out * 1.3)] + [LL([a, a + o * 5]) for a, o in zip(e, out)], 'S303', 'interpolated', 'low', 30,
         'In ' + INV + ', p. 35), Union troops stacked rails into breastworks along the west edge of the grove. The page\'s own account of 16:00 on 1 July (S18, S49, S55) has the last line behind a rail barricade here. The grove\'s edge is read off the map of 1863 printed there (p. 40), which does not show the breastwork itself, so where it began and ended is not known. No hour is given for its building: the map can only show the day. It is not drawn after 1 July, for Lee\'s men built or rebuilt works here on the 4th.', name='Rail breastwork at the seminary', **{'from': '1863-07-01', 'to': '1863-07-01'})

    # ---- houses: those of the farms in the fight carry a name; the rest are marks
    H = [(n in INK_KEEP, unpack(s)) for n, s in I['houses']]; TB = [unpack(s) for s in I['town']]; inside = lambda c: -545 < c[0] < 745 and -880 < c[1] < 745
    mid = lambda P: (P.min(0) + P.max(0)) / 2; H = [p for keep, p in H if keep or not inside(mid(p))]; allh = H + TB; used = set()
    for fid, name, (x, y), reach, desc, stands, more, *good in FARMS:
        got = [i for i, p in enumerate(allh) if i not in used and np.hypot(*(mid(p) - (x, y))) < reach]; used |= set(got)
        if not got: print('  no building read at', fid); continue
        feat('FARM-' + fid, 'houses', 'detail', desc + ' %d drawn.' % len(got), 'MultiLineString', [LL(q) for i in got for q in block(allh[i])], 'S300', 'AI-extracted', 'medium' if stands else 'low', good[0] if good else 20,
             'Black blocks lifted off Warren\'s sheet by program and checked by eye. He surveyed in 1868 and 1869. %sHis first drawing, which marks what was not there in 1863, could not be opened.' % (more + ' ' if more else 'Nothing read so far shows that each stood in July 1863. '), name=name[0].upper() + name[1:]); C['farm buildings'] += len(got)
    rest = [p for i, p in enumerate(allh) if i not in used]; C['other buildings'] = len(rest)
    squares('houses', 'houses', [(tuple(mid(p)), block(p)) for p in rest], 'Houses, barns and the blocks of the town', 'S300', 'low', 20, 'Black blocks lifted off Warren\'s sheet by program and checked by eye outside the town. Rated low: he surveyed in 1868 and 1869, and his first drawing, which marks what was not there in 1863, could not be opened.', 4000.)

    order = {'wood': 0, 'marks': 1}; OUT.sort(key=lambda f: order.get(f['properties']['kind'], 2)); ids = [f['properties']['id'] for f in G['features'] + OUT]; assert len(ids) == len(set(ids)), [i for i in ids if ids.count(i) > 1]
    G['features'] += OUT; json.dump(G, open(GEO, 'w', encoding='utf-8'), separators=(',', ':'), ensure_ascii=False)
    print({k: round(v) for k, v in C.items()}); print('fences km', {long[k]: round(v, 1) for k, v in km.items()}); print(len(OUT), 'features added;', os.path.getsize(GEO) // 1024, 'KB')


def mids(m):
    """The strokes of woodmarks() and orchmarks() as marks: a tree and its shade go together."""
    o = []
    for q in m:
        if len(q) > 2: a = np.array(q); o.append((tuple((a.min(0) + a.max(0)) / 2), [q]))
        else: o[-1][1].append(q)
    return o
def roads_at(R, x, y): p = Point(x, y); return any(r.contains(p) for r in R)


if __name__ == '__main__': main()
