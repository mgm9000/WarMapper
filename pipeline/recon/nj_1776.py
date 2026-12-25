"""New Jersey, December 1776 and January 1777: the reconstructed regional map's features, to data/recon/nj-1776.geojson (Prompt 3 of claude/trenton-four-views-prompts.md, 25 Dec 2026).

  python3 pipeline/recon/nj_1776.py        writes data/recon/nj-1776.geojson and prints what it wrote

What this is. A WarMapper reconstruction, not a period map: New York harbour to Philadelphia and north to Morristown, for the views before and after the battle of Trenton and under the battle itself. Nothing here
has been checked by a historian.

What the 1777 map can and cannot do. Faden's map of the province (S284, from Ratzer's survey of 1769) shows which towns, roads and rivers there were. It cannot place them: laid on 46 towns and tested by leaving out
each in turn, a town comes back a median 3.3 km off and 9.7 km at worst (pipeline/georef/nj_1776_fits.py). So no line here is his. He is the evidence that a road was there; where it ran comes from two other places:
  1. The Continental Army's own road surveys (Robert Erskine and assistants, 1778 to 1781; New-York Historical Society, read in its viewer, cited, not hosted). Sheet 106 A (S285), their one-inch map from Morristown
     to Brunswick, Amboy and Newark, holds 15 places to a median 370 m when each is left out. Sheet 121 A (S287) lies a median 40 m from the post road of today, 87 G (S286) 48 and 87 m from the roads by Black Horse,
     Crosswicks and Allentown. They were made two to four years after the campaign.
  2. Today's roads (USGS, S147), where they lie on those surveys or where a source says that they are the old ones: the post road (S289), the night march (S280), the march to Morristown (S290).
Elsewhere the line is today's road between the places Faden joins, rated low, with his own error for its precision. A road he draws that could not be tied to a road of today is left off and listed as a gap.

The joins. Inside the Trenton map's sheet the Delaware, the Assunpink, the Shabakunk and the main roads are that map's own lines, point for point (data/recon/trenton-1776.geojson, ids NJ76-T-...), so where the battlefield
fades in over this map nothing is drawn twice side by side; this map's roads start on the last point of the Trenton map's. The seaboard map (seaboard-1776) is never on screen with this one; its colony lines are used as they are.

The water is today's (pipeline/recon/nj_1776_water.py).
"""
import json, math, os, sys
from shapely.geometry import LineString, MultiLineString, Point, Polygon, MultiPolygon, box, mapping, shape
from shapely.ops import linemerge, substring, unary_union

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); sys.path.insert(0, os.path.join(ROOT, 'pipeline', 'georef'))
import nj_1776_fits as F

OUT = os.path.join(ROOT, 'data', 'recon', 'nj-1776.geojson'); SHEET = [-75.40, 39.85, -73.90, 41.00]; WIDE = (-76.0, 39.45, -73.2, 41.4); DAY = ('1776-11-01', '1777-01-31')
R = json.load(open(os.path.join(HERE, 'nj_1776_roads.json'))); W = json.load(open(os.path.join(HERE, 'nj_1776_water.json')))
TRE = {f['properties']['id']: f for f in json.load(open(os.path.join(ROOT, 'data', 'recon', 'trenton-1776.geojson'), encoding='utf-8'))['features']}
SB = {f['properties']['id']: f for f in json.load(open(os.path.join(ROOT, 'data', 'recon', 'seaboard-1776.geojson'), encoding='utf-8'))['features']}
FEATURES = []; LINES = {}


def unspur(c, near=1.2e-4, most=2500):
    """Take out the short ways out and back that a traced line makes where a guide point lies off the channel."""
    out = []
    for q in c:
        for j in range(len(out) - 2, -1, -1):
            if sum(math.dist(a, b) for a, b in zip(out[j:], out[j + 1:])) * 1e5 > most: break
            if math.dist(out[j], q) < near: del out[j + 1:]; break
        else: j = None
        if not out or math.dist(out[-1], q) > 1e-9: out.append(q)
    return out


def M(c): return [F.xy(p[1], p[0]) for p in c]                    # [lon, lat] -> metres
def back(c): return [[round(float(q[1]), 6), round(float(q[0]), 6)] for q in (F.ll(*p[:2]) for p in c)]
def tre(i): return TRE['TRE76-' + i]['geometry']['coordinates']


def feat(fid, layer, kind, desc, geometry, src, method, conf, prec, basis, **more):
    p = dict(id='NJ76-' + fid, layer=layer, kind=kind, desc=desc, source_id=src, method=method, confidence=conf, precision_m=prec, basis=basis, review='Needs review'); p['from'], p['to'] = DAY; p.update({k: v for k, v in more.items() if v is not None})
    FEATURES.append(dict(type='Feature', properties=p, geometry=geometry))


def line(c): return dict(type='LineString', coordinates=c)


# ---- the water
def clipped(g): return shape(g).buffer(0).intersection(box(*WIDE))
def flat(g): return json.loads(json.dumps(mapping(g)), parse_float=lambda v: round(float(v), 6))


def water():
    today = 'Today\'s shore (USGS hydrography, S274). The 1777 map (S284) draws the same waters but is out by kilometres. '
    sea = clipped(W['sea']); feat('SEA', 'coast', 'sea', 'The sea, New York harbour, the Hudson and the tidal rivers', flat(sea), 'S274', 'traced', 'medium', 300,
        today + 'The slips and basins cut in the last two centuries are closed; the landfill round Manhattan, Jersey City, Bayonne and Newark Bay is not taken off, so in places the water was wider in 1776. Narrow water is kept only along the Raritan, the Arthur Kill, the Kill van Kull, the Passaic and Hackensack and the East River.')
    edge = box(*WIDE).boundary.buffer(2e-4); n = 0; polys = list(getattr(sea, 'geoms', [sea]))
    for p in polys:
        for r in [p.exterior] + list(p.interiors):
            g = LineString(r.coords).difference(edge); g = linemerge(g) if g.geom_type == 'MultiLineString' else g
            for q in getattr(g, 'geoms', [g]):
                if q.length < .012: continue
                n += 1; feat('SHORE-%d' % n, 'coast', 'shore', 'The shore', line([[round(x, 6), round(y, 6)] for x, y in q.coords]), 'S274', 'traced', 'medium', 300, today + 'Landfill of later times is not taken off.')
    dl = clipped(W['delaware']); feat('DELAWARE', 'rivers', 'river', 'The Delaware River and its islands', flat(dl), 'S274', 'traced', 'low', 300,
        'Today\'s banks and islands (USGS hydrography). From 40.06 to 40.42 N it is the Trenton map\'s river, point for point. The 1777 map (S284) draws the river with its islands but cannot place its banks. Which islands stood in 1776 is not known; at Philadelphia the banks are built out.', name='Delaware River')
    wet = unary_union([sea, dl]); C = W['lines']; ty = 'Today\'s course (USGS hydrography); '
    def creek(fid, k, nm, desc, conf, prec, w, px, why, src='S284'):
        g = LineString(unspur(C[k])); i = g.intersection(wet)          # cut once, where the creek leaves the wide water for the last time; difference() would break a line that touches itself into pieces
        if not i.is_empty: g = substring(g, max(g.project(Point(q)) for h in getattr(i, 'geoms', [i]) for q in h.coords), g.length)
        feat(fid, 'rivers', 'stream', desc, line([[round(x, 6), round(y, 6)] for x, y in g.coords]), src, 'traced', conf, prec, ty + why, name=nm, width_m=w, min_px=px)
    n1 = 'the 1777 map (S284) draws and names it'
    creek('RARITAN', 'raritan', 'Raritan River', 'The Raritan River above the Landing at Brunswick', 'medium', 200, 90, 1.8, n1 + ', and the army\'s surveyors follow it from the bridge at the Landing to Van Veghten\'s (S285): their line lies on it to a few hundred metres.')
    creek('RARITAN-N', 'raritan-north', None, 'The North Branch of the Raritan', 'medium', 200, 35, 1.1, 'the 1777 map draws it, and the army\'s surveyors where their roads cross it (S285).')
    creek('RARITAN-S', 'raritan-south', None, 'The South Branch of the Raritan', 'low', 300, 45, 1.1, n1 + '.')
    creek('MILLSTONE', 'millstone', 'Millstone River', 'The Millstone River', 'medium', 200, 40, 1.4, n1 + '; the army\'s surveyors follow it from Somerset Court House to the Raritan (S285). Between Princeton and Kingston Carnegie Lake (1906) covers its bed: the line runs through the middle of the lake.')
    creek('STONY', 'stony', 'Stony Brook', 'Stony Brook, from Pennington to the Millstone', 'medium', 200, 18, 1.2, 'the army\'s surveyors draw and name it at the post road bridge (S272). The 1777 map draws a brook here without a name. Its last three kilometres lie under Carnegie Lake (1906): the line runs through the middle of the lake.', 'S272')
    creek('MIRY', 'miry', 'Miry Run', 'Miry Run, crossed on the night march', 'low', 300, 8, 1.0, 'Stryker names it on the way of the night march (S21, pp. 275-278). No map of the time that was read shows it.', 'S21')
    creek('CROSSWICKS', 'crosswicks', 'Crosswicks Creek', 'Crosswicks Creek', 'medium', 200, 25, 1.2, n1 + ' ("Crosswicks R"), and the army\'s survey of 1779 crosses it at Crosswicks (S286).')
    creek('RANCOCAS', 'rancocas', 'Ancocus Creek', 'Ancocus Creek (the Rancocas), by Mount Holly', 'medium', 300, 60, 1.2, n1 + ' "Ancocus Creek".')
    creek('NESHAMINY', 'neshaminy', 'Neshaminy Creek', 'Neshaminy Creek, below its forks', 'low', 300, 40, 1.1, n1 + '.')
    creek('SCHUYLKILL', 'schuylkill', 'Schuylkill River', 'The Schuylkill River', 'medium', 200, 110, 1.6, n1 + '.')
    creek('PASSAIC', 'passaic', 'Passaic River', 'The Passaic River above Newark', 'medium', 300, 50, 1.4, 'the 1777 map draws it with its falls, under other names ("Pequanock Falls", "Great Falls"); the army\'s surveyors name it (S285).', 'S285')
    creek('HACKENSACK', 'hackensack', 'Hackensack River', 'The Hackensack River above the tide', 'medium', 300, 40, 1.4, n1 + ' ("Hackinsack R"). Above 40.95 N the Oradell reservoir (20th century) covers its bed: the line runs through the middle.')
    creek('RAHWAY', 'rahway', None, 'The Rahway River', 'low', 300, 20, 1.0, 'the 1777 map draws it.')
    a, up = tre('ASSUNPINK'), C['assunpink']; g = LineString(M(up)); d = g.project(Point(M([a[-1]])[0])); assert g.distance(Point(M([a[-1]])[0])) < 60, 'the Assunpink does not meet the Trenton map\'s'
    b = 'On the Trenton map\'s line, point for point: ' + TRE['TRE76-ASSUNPINK']['properties']['basis']; feat('T-ASSUNPINK', 'rivers', 'stream', 'Assunpink Creek, south and east of Trenton', line(a), 'S36', 'traced', 'medium', 60, b, name='Assunpink Creek', width_m=16, min_px=1.1)
    feat('ASSUNPINK', 'rivers', 'stream', 'Assunpink Creek above the Trenton map', line([a[-1]] + back(substring(g, d, g.length).coords)[1:]), 'S284', 'traced', 'medium', 200, ty + n1 + ' ("Assampink Creek"). It starts on the last point of the Trenton map\'s line. The Mercer County lake (20th century) covers part of its bed.', name='Assunpink Creek', width_m=16, min_px=1.1)
    feat('T-SHABAKUNK', 'rivers', 'stream', 'Shabakunk Creek, on the road to Princeton', line(tre('SHABAKUNK')), 'S272', 'traced', 'medium', 100, 'On the Trenton map\'s line, point for point: ' + TRE['TRE76-SHABAKUNK']['properties']['basis'], name='Shabakunk Creek', width_m=8, min_px=1.1)
    return wet


# ---- the roads
def raw(*keys):
    out = []
    for k in keys:
        l = [[lo, la] for la, lo in R[k.strip('<')]['line']]; out += l[::-1] if k.startswith('<') else l
    return M(out)


def tidy(P, tol=22):
    """Without the small hooks a trace leaves at its joins, and thinned to about 20 m."""
    P = [p for i, p in enumerate(P) if i == 0 or math.dist(p, P[i - 1]) > 1]; i = 1
    while i < len(P) - 1:
        a, b, c = P[i - 1], P[i], P[i + 1]; u, v = (b[0] - a[0], b[1] - a[1]), (c[0] - b[0], c[1] - b[1]); m = math.hypot(*u) * math.hypot(*v)
        if m and (u[0] * v[0] + u[1] * v[1]) / m < -.35: P.pop(i); i = max(1, i - 1); continue          # it turns back on itself
        i += 1
    for i in range(len(P) - 1):          # a loop: cut out
        pass
    return list(LineString(P).simplify(tol).coords)


def meet(P, end, to, reach=900):
    """The line's end carried to `to` (a point, or a road already drawn): cut back to where it comes nearest within `reach`, then joined."""
    P = P[::-1] if end == 0 else P; g = LineString(P); t = Point(F.xy(*to)) if isinstance(to, tuple) else LineString(M(LINES[to])); best = None; s = max(0, g.length - reach); step = 15
    for k in range(int((g.length - s) / step) + 1):
        q = g.interpolate(s + k * step); d = q.distance(t); best = min(best or (1e9, 0), (d + (g.length - s - k * step) * .02, s + k * step))
    q = g.interpolate(best[1]); d = q.distance(t); assert d < reach, 'an end is %.0f m from %s' % (d, to); z = t if t.geom_type == 'Point' else t.interpolate(t.project(q)); c = [p for p in substring(g, 0, best[1]).coords] + [(z.x, z.y)]
    return c[::-1] if end == 0 else c


def road(fid, nm, desc, keys, src, method, conf, prec, basis, start=None, end=None, cls='main', wet=None):
    P = raw(*keys)
    if start is not None: P = meet(P, 0, start)
    if end is not None: P = meet(P, 1, end)
    a, b = P[0], P[-1]; P = tidy(P); P[0], P[-1] = a, b; c = back(P); LINES[fid] = c
    g = LineString(c).difference(wet) if wet is not None else LineString(c); parts = [q for q in getattr(g, 'geoms', [g]) if q.length > .0016]          # a ferry is not a road: the water it crosses is left open
    for n, q in enumerate(parts): feat('ROAD-' + fid + ('' if n == 0 else '-%d' % (n + 1)), 'roads-' + {'S285': 'army', 'S286': 'army', 'S287': 'army', 'S289': 'army', 'S290': 'march', 'S280': 'march'}.get(src, 'other'), 'road', desc, line([[round(x, 6), round(y, 6)] for x, y in q.coords]), src, method, conf, prec, basis, name=nm, **{'class': cls})


def roads(wet):
    for i, nm in (('ROAD-FERRY', 'Ferry road'), ('ROAD-RIVER-N', 'River road'), ('ROAD-RIVER-M', 'River road'), ('ROAD-RIVER-S', 'River road'), ('ROAD-GREENE', 'Scotch road'), ('ROAD-PENN-S', 'Pennington road'), ('ROAD-TO-PENN', 'road to Pennington'), ('ROAD-PRINCETON', 'post road'), ('ROAD-BORDENTOWN', 'road to Bordentown'),
                  ('ROAD-TRENTON-FERRY', 'ferry road'), ('ROAD-NEWTOWN', 'road to Newtown'), ('ROAD-PA-RIVER', None), ('ST-KING', None), ('ST-QUEEN', None), ('ST-HEAD', None), ('ST-SECOND', None)):
        t = TRE['TRE76-' + i]; p = t['properties']; feat('T-' + i, 'roads-trenton', 'road', p['desc'], t['geometry'], p['source_id'], p['method'], p['confidence'], p['precision_m'], 'On the Trenton map\'s line, point for point. ' + p['basis'], name=nm, **({'class': p['class']} if p.get('class') else {})); LINES['T-' + i] = t['geometry']['coordinates']
    end = lambda i, k: (lambda q: (q[1], q[0]))(tre(i)[k]); K = dict(wet=wet)
    s106 = 'The army surveyors\' own one-inch map, sheet 106 A (S285), laid on the ground by 15 places (each left out in turn: a median 370 m off, 1.2 km at worst, at Amboy). Its line runs beside a road of today, %s from it, so today\'s road is drawn. The 1777 map (S284) has the road too.'
    off = lambda *k: 'a median %d m and at most %d m' % (max(R[x]['off'][0] for x in k), max(R[x]['off'][1] for x in k))
    dal = 'John Dalley surveyed this road from Trenton to Amboy in 1762; Princeton University\'s library, which has the copy, says it can be followed today by Route 206 to Princeton and Route 27 to Brunswick (S289). Today\'s road is drawn. '
    road('POST-PRINCETON', 'post road', 'The post road from Maidenhead by Stony Brook to Princeton', ['maidenhead-princeton'], 'S289', 'traced', 'medium', 100, dal + 'The army\'s sheet 121 B (S272) lies 34 m from the same road at the median between Trenton and Maidenhead, and draws it on to Stony Brook bridge.', start=end('ROAD-PRINCETON', -1), **K)
    road('POST-BRUNSWICK', 'post road', 'The post road from Princeton by Kingston to Brunswick', ['princeton-kingston', 'kingston-brunswick'], 'S287', 'traced', 'medium', 150, 'The army\'s survey of 1780 to 1781, sheet 121 A (S287): 43 stations from Princeton to near Brunswick, which lie a median 40 m and at most 290 m from today\'s Route 27 once the survey is laid along it. ' + dal, start=tuple(LINES['POST-PRINCETON'][-1][::-1]), **K)
    road('BRUNSWICK-AMBOY', 'road to Amboy', 'The road from Brunswick by Piscataway and Bonhamtown to Amboy', ['brunswick-bonhamtown', 'bonhamtown-amboy'], 'S285', 'traced', 'medium', 500, s106 % off('brunswick-bonhamtown', 'bonhamtown-amboy') + ' Dalley\'s road of 1762 is the same (Woodbridge Avenue and Amboy Avenue, S289).', **K)
    road('AMBOY-NEWARK', 'post road', 'The road from Amboy by Woodbridge, Spanktown and Elizabethtown to Newark', ['amboy-woodbridge', 'rahway-elizabeth', 'elizabeth-newark'], 'S285', 'traced', 'medium', 500, s106 % off('amboy-woodbridge', 'rahway-elizabeth', 'elizabeth-newark'), start='BRUNSWICK-AMBOY', **K)
    road('MORRISTOWN-ELIZABETHTOWN', 'road to Morristown', 'The road from Morristown by Chatham and Springfield to Elizabethtown', ['morristown-springfield', 'springfield-elizabeth'], 'S285', 'traced', 'medium', 500, s106 % off('morristown-springfield', 'springfield-elizabeth'), end='AMBOY-NEWARK', **K)
    dar = 'The markers the Daughters of the American Revolution set up along the way of Washington\'s army from Princeton to Morristown (S290) and today\'s road through them. A reading of the 20th century: '
    road('MARCH-MILLSTONE', None, 'The way down the Millstone from Kingston by Griggstown to Somerset Court House', ['kingston-griggstown', 'griggstown-somerset'], 'S290', 'interpolated', 'low', 1000, dar + 'they put the army on the east bank to Griggstown and on the west bank from there. Stryker has it cross under Rocky Hill, 4 km sooner (S21, pp. 296, 300-301). The 1777 map (S284) draws a road down each bank.', start='POST-BRUNSWICK', wet=wet)
    road('SOMERSET-VANVEGHTEN', None, 'The road from Somerset Court House to Van Veghten\'s bridge on the Raritan', ['somerset-vanveghten'], 'S285', 'traced', 'medium', 500, s106 % off('somerset-vanveghten'), start=tuple(LINES['MARCH-MILLSTONE'][-1][::-1]), **K)
    road('RARITAN', None, 'The road along the Raritan from Van Veghten\'s bridge to the turning for Pluckemin', ['raritan-vanveghten'], 'S285', 'traced', 'medium', 500, s106 % off('raritan-vanveghten'), end=tuple(LINES['SOMERSET-VANVEGHTEN'][-1][::-1]), **K)
    road('PLUCKEMIN', None, 'The road from the Raritan to Pluckemin', ['<pluckemin-raritan'], 'S285', 'traced', 'medium', 500, s106 % off('pluckemin-raritan'), start='RARITAN', **K)
    road('BEDMINSTER', None, 'The way from Pluckemin by Bedminster towards Vealtown', ['pluckemin-bedminster'], 'S290', 'interpolated', 'low', 1000, dar + 'they stand at Pluckemin and Vealtown, on today\'s Route 202. The army\'s surveys (S285) show no direct road between the two, only the road by the Cross Roads.', start=tuple(LINES['PLUCKEMIN'][-1][::-1]), **K)
    road('VEALTOWN', 'road to Morristown', 'The road by Vealtown and Kemble\'s to Morristown', ['bedminster-vealtown', 'vealtown-morristown'], 'S285', 'traced', 'medium', 500, s106 % off('bedminster-vealtown', 'vealtown-morristown') + ' Two of the markers of the march stand on it (S290).', start='BEDMINSTER', end=tuple(LINES['MORRISTOWN-ELIZABETHTOWN'][0][::-1]), **K)
    road('BOUNDBROOK', None, 'The road from Van Veghten\'s bridge by Bound Brook to Brunswick', ['vanveghten-boundbrook', 'boundbrook-brunswick'], 'S285', 'traced', 'medium', 500, s106 % off('vanveghten-boundbrook', 'boundbrook-brunswick'), start='RARITAN', end='POST-BRUNSWICK', cls=None, **K)
    road('SOMERSET-BRUNSWICK', None, 'The road from Somerset Court House to Brunswick', ['somerset-brunswick'], 'S285', 'traced', 'medium', 500, s106 % off('somerset-brunswick'), start=tuple(LINES['MARCH-MILLSTONE'][-1][::-1]), end='POST-BRUNSWICK', cls=None, **K)
    fa = 'The 1777 map (S284) joins these places by a road but cannot place it: a town left out of its fit comes back a median 3.3 km off. The line is today\'s road between them%s.'
    road('BORDENTOWN', 'road to Bordentown', 'The road from Trenton to Bordentown', ['trenton-whitehorse', 'whitehorse-bordentown'], 'S284', 'traced', 'low', 3300, fa % ' (South Broad Street and Route 206)' + ' Yard\'s map writes "Road to Bordentown" on its first part (S21).', start=end('ROAD-BORDENTOWN', -1), **K)
    road('BURLINGTON', 'road to Burlington', 'The road from Bordentown to Burlington', ['bordentown-burlington'], 'S284', 'traced', 'low', 3300, fa % ' (the Burlington Pike)', start=tuple(LINES['BORDENTOWN'][-1][::-1]), **K)
    road('RISING-SUN', None, 'The road from Bordentown to the Rising Sun', ['bordentown-risingsun'], 'S284', 'traced', 'low', 3300, fa % ' (Route 206)', start=tuple(LINES['BORDENTOWN'][-1][::-1]), **K)
    g87 = 'The army\'s survey of 1779, sheet 87 G (S286), laid along today\'s roads: %s. Today\'s road is drawn. '; g1 = 'its 41 stations from Slabtown by Black Horse to Crosswicks lie a median 87 m and at most 604 m from them'
    road('BLACK-HORSE', None, 'The road from the Rising Sun by Black Horse to Slabtown', ['risingsun-blackhorse', 'blackhorse-slabtown'], 'S286', 'traced', 'medium', 300, g87 % g1 + 'The surveyors\' "Rising Sun" stands at the fork.', start=tuple(LINES['RISING-SUN'][-1][::-1]), **K)
    road('CHESTERFIELD', None, 'The road from the Rising Sun to Crosswicks', ['risingsun-crosswicks'], 'S286', 'traced', 'medium', 300, g87 % g1, start=tuple(LINES['RISING-SUN'][-1][::-1]), **K)
    road('ALLENTOWN', None, 'The road from Crosswicks to Allentown', ['crosswicks-allentown'], 'S286', 'traced', 'medium', 200, g87 % 'its 13 stations here lie a median 48 m and at most 200 m from them' + 'It is still called the Old York Road.', start=tuple(LINES['CHESTERFIELD'][-1][::-1]), **K)
    road('MOUNT-HOLLY', None, 'The road from Slabtown to Mount Holly', ['slabtown-mountholly'], 'S286', 'traced', 'low', 1000, 'The army\'s sheets 87 F and 87 G (S286) carry a surveyed road from Mount Holly to Slabtown; only its north end was read (sheet 87 G), which lies 25 to 480 m from today\'s Jacksonville road. The rest is that road.', start=tuple(LINES['BLACK-HORSE'][-1][::-1]), **K)
    road('BURLINGTON-HOLLY', None, 'The road from Burlington to Mount Holly', ['burlington-mountholly'], 'S284', 'traced', 'low', 3300, fa % '', start='BURLINGTON', end=tuple(LINES['MOUNT-HOLLY'][-1][::-1]), cls=None, **K)
    road('BORDENTOWN-CROSSWICKS', None, 'The road from Bordentown to Crosswicks', ['bordentown-crosswicks'], 'S284', 'traced', 'low', 3300, fa % ' (the Bordentown and Crosswicks road)', start='RISING-SUN', end='CHESTERFIELD', **K)
    road('CROSSWICKS', None, 'The road from Crosswicks to Trenton', ['<crosswicks-trenton'], 'S284', 'traced', 'low', 3300, fa % ' (South Broad Street, which runs from Trenton to Crosswicks)', start='BORDENTOWN', end='ALLENTOWN', **K)
    road('ALLENTOWN-PRINCETON', None, 'The road from Allentown to Princeton', ['allentown-princeton'], 'S284', 'traced', 'low', 3300, fa % ', by Robbinsville, Edinburg and Dutch Neck', start=tuple(LINES['ALLENTOWN'][-1][::-1]), end='POST-BRUNSWICK', **K)
    nm = 'No map of the time that was read shows this road: not the 1777 map (S284), which draws none between the post road and the Allentown road, and not the army\'s sheets 121 A and B (S287, S272), which pass both ends and note only a road "To Allentown & Bordentown". Inferred. '
    road('NIGHT', 'back road', 'The back road of the night march, from Trenton by Sandtown and the Quaker Bridge to Stony Brook', ['night-hamilton', 'night-quakerbridge'], 'S280', 'interpolated', 'low', 500,
         nm + 'The line is today\'s Hamilton Avenue, Quakerbridge Road and Quaker Road, which the stones put up in 1914 follow (S280). Stryker names the Sandtown road, Miry Run and the Quaker Bridge (S21, pp. 275-278). A sketch by a spy of Colonel Cadwalader\'s, 31 Dec 1776 (S288), shows a road joining the post road at the Stony Brook bridge, without a scale. Part of the way was new-cut and may lie elsewhere.', start='T-ROAD-BORDENTOWN', end='POST-PRINCETON', wet=wet)
    q = LineString(M(LINES['NIGHT'])); a = q.interpolate(q.project(Point(F.xy(40.32217, -74.68093)))); c = back([(a.x, a.y), F.xy(40.32765, -74.67415)]); LINES['SAWMILL'] = c
    feat('ROAD-SAWMILL', 'roads-march', 'road', 'The way off the Quaker road to the field of Princeton', line(c), 'S288', 'interpolated', 'low', 500, 'The spy\'s sketch of 31 Dec 1776 (S288) has a road leave the Quaker road short of Stony Brook and run to the back of the town, open on that side. Its line is not known: this is straight between two of the stones of 1914 (S280). From there to the town nothing is drawn.', name='back road')
    road('PHILADELPHIA', 'High Road to New York', 'The road from Philadelphia by Frankford and Bristol to the Trenton Ferry', ['philadelphia-frankford', 'frankford-bristol', 'bristol-tullytown', 'tullytown-ferry'], 'S284', 'traced', 'low', 3300, fa % ' (Frankford Avenue and the Bristol Pike)' + ' The 1777 map writes "High Road to New York" on it. The army\'s sheets 87 C and 87 D survey it and were not read. Gravel pits have cut the ground above Tullytown.', end=end('ROAD-PA-RIVER', -1), **K)
    road('NEWTOWN-BRISTOL', None, 'The road from Newtown by Middletown to Bristol', ['newtown-bristol'], 'S284', 'traced', 'low', 3300, fa % '', start=end('ROAD-NEWTOWN', -1), end='PHILADELPHIA', cls=None, **K)


# ---- the colony lines (SR-37)
def boundaries():
    m = tre('BND-NJ-PA'); b = 'No source read says where in the water the line ran in 1776. '; ch = W['channel']; m = m if m[0][1] > m[-1][1] else m[::-1]; g = LineString(M(ch)); g = g if ch[0][1] > ch[-1][1] else LineString(M(ch[::-1]))
    d0, d1 = (g.project(Point(M([q])[0])) for q in (m[0], m[-1])); north, south = back(substring(g, 0, d0).coords), back(substring(g, d1, g.length).coords); nj = [[-74.6947, 41.3574]] + [q for q in north if q[1] < 41.355] + m + south
    low = [[-75.4100, 39.8010], [-75.4650, 39.7750], [-75.5200, 39.7000], [-75.5600, 39.6200], [-75.5550, 39.5300], [-75.5350, 39.4500]]
    feat('BND-NJ-PA', 'boundaries', 'boundary', 'New Jersey and Pennsylvania, along the Delaware', line(nj), 'S39', 'interpolated', 'low', 300, 'The middle of today\'s river. From 40.07 to 40.38 N it is the Trenton map\'s line, point for point. ' + b)
    feat('BND-NJ-DE', 'boundaries', 'boundary', 'New Jersey and the Lower Counties (Delaware), along the river', line([south[-1]] + low), 'S274', 'interpolated', 'low', 2000, 'The middle of today\'s river, by eye. ' + b)
    ny = [(-73.9020, 40.9970), (-73.9130, 40.9500), (-73.9330, 40.9000), (-73.9570, 40.8500), (-73.9850, 40.8000), (-74.0110, 40.7600), (-74.0230, 40.7100), (-74.0300, 40.6900), (-74.0480, 40.6620), (-74.0600, 40.6515), (-74.0900, 40.6480), (-74.1200, 40.6440), (-74.1450, 40.6420), (-74.1700, 40.6460),
          (-74.1870, 40.6420), (-74.2010, 40.6300), (-74.2020, 40.6130), (-74.2060, 40.5930), (-74.2120, 40.5720), (-74.2180, 40.5590), (-74.2420, 40.5540), (-74.2490, 40.5440), (-74.2450, 40.5190), (-74.2570, 40.5040), (-74.2560, 40.4880), (-74.2300, 40.4780), (-74.0600, 40.5050), (-73.9500, 40.5230)]
    line34 = SB['SB76-BND-34']['geometry']['coordinates']; line34 = line34 if line34[0][0] < line34[-1][0] else line34[::-1]
    feat('BND-NJ-NY', 'boundaries', 'boundary', 'New Jersey and New York, from the Delaware to the Hudson', line([list(q) for q in line34]), 'S284', 'traced', 'medium', 1000, 'The seaboard map\'s line (today\'s state line, Natural Earth, S136), which the 1777 map draws and says how it was fixed: from Mahackamack Fork to a rock on the Hudson marked by the surveyors of the commission of 1769.')
    feat('BND-NJ-NY-WATER', 'boundaries', 'boundary', 'New Jersey and New York, down the Hudson and round Staten Island', line([list(line34[-1])] + [list(q) for q in ny]), 'S147', 'interpolated', 'low', 1000, 'Today\'s state line in the water, by eye from the USGS map. The 1777 map gives Staten Island New York\'s colour and draws no line in the water. ' + b)
    for i, n, t in (('SB76-BND-2', 'PA-DE', 'Pennsylvania and the Lower Counties (Delaware): the arc round New Castle'), ('SB76-BND-3', 'PA-DE-2', 'Pennsylvania and the Lower Counties (Delaware): the arc round New Castle'), ('SB76-BND-33', 'NY-CT', 'New York and Connecticut'),
                    ('SB76-BND-24', 'PA-MD', 'Pennsylvania and Maryland'), ('SB76-BND-25', 'PA-MD-2', 'Pennsylvania and Maryland'), ('SB76-BND-26', 'DE-MD', 'The Lower Counties (Delaware) and Maryland')):
        q = SB[i]; g = LineString(q['geometry']['coordinates']).intersection(box(*WIDE)); assert g.geom_type == 'LineString', i; p = q['properties']; feat('BND-' + n, 'boundaries', 'boundary', t, line([[round(x, 6), round(y, 6)] for x, y in g.coords]), p['source_id'], p['method'], p['confidence'], p['precision_m'], 'The seaboard map\'s line. ' + p['basis'])


def main():
    wet = water(); roads(wet); boundaries()
    ids = [f['properties']['id'] for f in FEATURES]; assert len(ids) == len(set(ids)), 'an id twice'; assert not [f for f in FEATURES if f['properties']['confidence'] == 'high']
    for f in FEATURES:          # the joins: where this map carries the Trenton map's line it is that line
        i = f['properties']['id']
        if i.startswith('NJ76-T-'): assert f['geometry']['coordinates'] == TRE['TRE76-' + i[7:]]['geometry']['coordinates'], i
    for a, b, k in (('POST-PRINCETON', 'ROAD-PRINCETON', -1), ('BORDENTOWN', 'ROAD-BORDENTOWN', -1), ('NEWTOWN-BRISTOL', 'ROAD-NEWTOWN', -1)): assert math.dist(LINES[a][0], tre(b)[k]) < 2e-6, a
    json.dump(dict(type='FeatureCollection', name='nj-1776', title='New Jersey, winter 1776 to 1777: a WarMapper reconstruction', note='Written by pipeline/recon/nj_1776.py. Every feature carries its source, method, confidence and dates.', sheet=SHEET, features=FEATURES), open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    n = {}
    for f in FEATURES: p = f['properties']; n.setdefault(p['layer'], []).append(p['confidence'])
    print('wrote', OUT, len(FEATURES), 'features,', os.path.getsize(OUT), 'bytes'); [print('  %-14s %2d  %s' % (k, len(v), {c: v.count(c) for c in sorted(set(v))})) for k, v in n.items()]


if __name__ == '__main__': main()
