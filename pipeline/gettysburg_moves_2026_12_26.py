"""Gettysburg: the units read off Bachelder's sheets moved to the true ground (26 Dec 2026; claude/gettysburg-recon-prompts.md, Prompt 5; D-503, D-504).

What moves, and to where: pipeline/georef/gettysburg_moves.py (its list: gettysburg_moves.csv). Rows found by a marker, a tablet or an estimate stay, and so does every rating and precision.
Run once, from the repo root: python3 pipeline/gettysburg_moves_2026_12_26.py
"""
import json, os, sys
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0] = [os.path.join(ROOT, 'tools'), os.path.join(ROOT, 'pipeline', 'georef')]
import data_io, gettysburg_moves as M
import csv
CW, PB = 'U.S. Civil War', 'gettysburg'
P = data_io.table(CW, 'Positions'); B = M.places(); again = {r['pos_id'] for r in csv.DictReader(open(M.READINGS, encoding='utf-8')) if r['again_px']}
deg = lambda v: ('%.5f' % v).rstrip('0').rstrip('.')
at = lambda px: tuple(deg(v) for v in M.ground([px])[0])
OLD, NEW = 'georeferenced; ', 'laid on today\'s ground through 34 fixed points (26 Dec 2026); '

# 1. the rows
for i, q in B.items():
    c = dict(lat=deg(q[0][0]), lon=deg(q[0][1])); line = P.get(i, 'geometry') == 'line'; assert line == (len(q) > 1), i
    if line: c.update(line_end_lat=deg(q[-1][0]), line_end_lon=deg(q[-1][1]), via='; '.join('%s, %s' % (deg(a), deg(b)) for a, b in q[1:-1]))
    b = P.get(i, 'coordinate_basis')
    if i not in M.FOLLOW:
        if 'S53' in b: b = b.rstrip() + ' Laid on today\'s ground through 34 fixed points (26 Dec 2026).'
        else: assert b.count(OLD) == 1, i; b = b.replace(OLD, NEW)
        if i in again: b = b.rstrip() + ' The bars were read again on 26 Dec 2026: the first reading, of November, missed them.'
    if i == 'P08': assert 'The line bends at 39.84354, -77.23251.' in b; b = b.replace('39.84354, -77.23251', '%s, %s' % (deg(q[1][0]), deg(q[1][1])))
    P.set(i, c, coordinate_basis=b)


def note(i, a, b, col='notes'): t = P.get(i, col); assert t.count(a) == 1, (i, a); P.set(i, {col: t.replace(a, b)})


# what the notes measure on the ground, or give in coordinates of the old fit
far = lambda a, b: int(round(float(np.hypot(*(M.en([a]) - M.en([b]))[0])) / 5) * 5)
note('P24', '39.83978, -77.25663 to 39.8411, -77.25538', '%s, %s to %s, %s' % (at((2905, 2755)) + at((2990, 2635))))
note('P37', '39.83986, -77.2503 to 39.84058, -77.24966', '%s, %s to %s, %s' % (at((3345, 2740)) + at((3388, 2675))))
note('P38', 'about 90 m from the east end', 'about %d m from the east end' % far((39.838, -77.2483), B['P38'][1]))
from shapely.geometry import LineString, Point
note('P06', 'about 140 m west of the map line', 'about %d m west of the map line' % (round(LineString(M.en(B['P06'])).distance(Point(M.en([(39.84512, -77.2467)])[0])) / 5) * 5))
note('P64', "Doles's 3.30 line (row dol3) lies about 75 m from it.", "Doles's 3.30 line (row P99) lies about %d m from it at its nearest." % (round(LineString(M.en(B['P64'])).distance(LineString(M.en(B['P99']))) / 5) * 5))

# 2. the three routes of the first morning that run between map readings (kept for the record; the page does not draw them)
R = data_io.table(CW, 'Routes'); mid = lambda q: '%.5f, %.5f' % tuple(np.mean([q[0], q[-1]], 0)); pt = lambda q: '%.5f, %.5f' % q[0]; W = 'waypoints (lat, lon; ...)'
R.set('RG01', {W: '39.85350, -77.28800; 39.85096, -77.28073; ' + pt(B['P16'])}); R.set('RG02', {W: mid(B['P17']) + '; 39.83500, -77.25700'}); R.set('RG03', {W: '; '.join((mid(B['P20']), pt(B['P24']), mid(B['P37'])))})

# 3. the 1876 map itself, laid by the same fit, so that the units still stand on their own bars
F = M.map_fit(); T = data_io.table(CW, 'Maps')
for f, box in (('map_wide.jpg', (650, 1178, 7300, 8120)), ('map.jpg', (650, 1380, 5160, 4100))):
    k = tuple(dict(playback_id=PB, map_id='bachelder-1876', file=f)[c] for c in T.key); x0, y0, x1, y1 = box; c = {}
    for n, p in (('tl', (x0, y0)), ('tr', (x1, y0)), ('br', (x1, y1)), ('bl', (x0, y1))): la, lo = F.at(p); c[n + '_lat'], c[n + '_lon'] = '%.6f' % la, '%.6f' % lo
    T.set(k, c, fit=json.dumps(F.words))
# 4. the six names read off the old fit
L = data_io.table(CW, 'Labels'); h = L.head; n = 0
for r in L.rows:
    if r[h.index('playback_id')] == PB and r[h.index('kind')] == 'landmark' and r[h.index('show')] in ('both', 'period'):
        la, lo = M.ground([M.back(float(r[h.index('lat')]), float(r[h.index('lon')]))])[0]; r[h.index('lat')], r[h.index('lon')] = deg(la), deg(lo); n += 1
assert n == 6, n

# 5. the Georeference sheet: a free-form page, written whole
G = data_io.path(CW, 'Georeference'); rows = data_io.read_file(G); w = len(rows[0]); row = lambda *v: [str(x) for x in v] + [''] * (w - len(v)); find = lambda t: [i for i, r in enumerate(rows) if r[0].startswith(t)][0]
fit = json.load(open(os.path.join(ROOT, 'pipeline', 'georef', 'gettysburg_warren_fits.json'), encoding='utf-8')); lo = fit['with_a_smooth_bend']['left_out']; picks = []
for r in rows[find('Position read from the map') + 1:]:
    r = list(r)
    if r[1].isdigit():
        r[5], r[6] = at((int(r[1]), int(r[2])))
        if r[3].isdigit(): r[7], r[8] = at((int(r[3]), int(r[4])))
    picks.append(r)
CP = [('Schmucker Hall, Lutheran Seminary', 3745, 3433, 39.83216, -77.244382), ('Pennsylvania Hall, Pennsylvania College', 4444, 3168, 39.834962, -77.234236), ('Lincoln Square (the Diamond), centre', 4680, 3530, 39.830915, -77.231116), ('Big Round Top, summit', 4203, 7560, 39.78625, -77.23919)]
top = [rows[0], rows[1],
       row("Since 26 Dec 2026: Bachelder printed his troops on G. K. Warren's survey of the field. Every pixel read off Bachelder's sheets is carried to the same spot on Warren's sheet (the same engraving, matched by computer at 2,532 details), and from there to today's ground through 34 fixed points: road junctions, bridges and buildings that still stand."),
       row("Fit: a gentle bend on top of shift, turn and scale. A fixed point left out of the fit lands %g m from its place in the middle case, %g m at worst (the far south-west corner). Pixel positions are in the full-resolution scan (7,814 x 9,310). Scripts: pipeline/georef/gettysburg_warren_fits.py and gettysburg_moves.py." % (lo['median_m'], lo['worst_m'])),
       row("The first fit, of November, rested on the four places below, all within 1.2 km of each other from east to west. Two of them had coordinates 38 and 42 m from where the buildings stand, and the map came out 1.8% too wide (D-468, D-504). The coordinates below are corrected."),
       row("The picture of the 1876 map on the page can be shifted, turned and stretched evenly, but not bent. It is laid to follow the fit most closely on the first day's field: %d m off there in the middle case, %d m on the rest of the sheet." % (F.words['off_the_true_fit_m']['first_day_field']['median'], F.words['off_the_true_fit_m']['rest_of_the_sheet']['median'])),
       row(''), row('Place on the 1876 map', 'pixel x', 'pixel y', 'lat', 'lon', 'misfit (m)')]
top += [row(n, x, y, la, lo_, far1) for n, x, y, la, lo_ in CP for far1 in [round(float(np.hypot(*(M.en([M.ground([(x, y)])[0]]) - M.en([(la, lo_)]))[0])))]]
guns = M.ground([(3250, 2940)])[0]
top += [row(''), row('Independent check', 'result'),
        row('Buford memorial, Chambersburg Pike (S15)', "The map's symbol for Calef's guns lands on the pike, %d m from the memorial." % far((39.83795, -77.25165), guns)),
        row('The railroad cut', "The map's bars for Davis at the cut (P38) land within 5 m of the railroad's bed. On the first fit they lay about 30 m south-west of it."),
        row('Willoughby Run between the pike and the railroad (P24)', 'Lands 4 m from the run as the Park Service draws it. On the first fit, 60 m.'),
        row('Roads', "Along 27 roads that keep their old line, Warren's lie 6.5 m from today's in the middle case (620 places)."),
        row('Readings of November', "All 110 readings were laid back over the full scans on 26 Dec 2026, and the 55 that looked off or were doubtful were read again. 29 missed their bars by more than 40 m and were replaced; both readings are in pipeline/georef/gettysburg_readings.csv, with the pixels of every other row."),
        row('')]
data_io.write_file(G, top + [rows[find('Position read from the map')]] + picks)

# 6. the words that describe the fit
Q = data_io.table(CW, 'Gaps')
Q.set('G13', {'gap': 'The map was tied to modern coordinates by only four control points', 'effect on the data': 'Until 26 Dec 2026 positions were good to about 20 m near the town and seminary, about 40 m on Herr Ridge and about 70 m at the west edge of the sheet.',
              'v9 update': '26 Dec 2026: closed. The map is tied through Warren\'s survey by 34 points, and the 110 positions read off it were moved: 35 m in the middle case by the fit, up to 75 m. 29 of them had also been misread and were read again (see Georeference).'})
S = data_io.table(CW, 'Playback settings'); t = S.get((PB, 'about.4'), 'value'); a = 'At the three buildings used to fit the sheet the two maps differ by 15 to 18 metres.'; assert a in t
off = [float(np.hypot(*(M.en([F.at((x, y))]) - M.en([(la, lo_)]))[0])) for _, x, y, la, lo_ in CP[:3]]
S.set((PB, 'about.4'), value=t.replace(a, 'The 1876 sheet is laid on today\'s ground through 34 fixed points; on the first day\'s field the two maps differ by about %d metres in the middle case and %d at most.' % (F.words['off_the_true_fit_m']['first_day_field']['median'], F.words['off_the_true_fit_m']['first_day_field']['worst'])))
RC = data_io.table(CW, 'Reconstructions'); k = tuple(dict(playback_id=PB, recon_id='gettysburg-1863')[c] for c in RC.key); t = RC.get(k, 'notes')
a = "The units on this map were read off Bachelder's 1876 map and have not been moved: some stand up to about 75 m from their true ground."; assert a in t
RC.set(k, notes=t.replace(a, "Most units were read off Bachelder's 1876 map, and those were set on this same ground on 26 December 2026; they are good to about 40 m."))
for i, x, y in (('P79', 'Read near the edge of a crop of the scan, so less exact than the other rows.', 'First read near the edge of a crop of the scan, so rated less exact than the other rows.'), ('P89', 'The south end is read near the edge of a crop of the scan.', 'The south end was first read near the edge of a crop of the scan.')): note(i, x, y, 'coordinate_basis')
print(data_io.save())
