"""14 Dec 2026, Fix 8b of the HIST 340 Greene lead-up (Opus): the colony lines of 1780 that seaboard-1776 did not draw.

Morgan, 14 Dec 2026, 13:58 PT: "Borders remain incomplete"; "Continue to draw dotted lines west"; on the Virginia-North Carolina line,
"Extend the line". Reading (Fix 8b, D-251): every line of the thirteen states as it stood in late 1780 is drawn as far as the lead-up's
views can show it: dashed where it had been run, or followed a river, by 1780; dotted where a charter, a proclamation, an order or an
agreement had set it but it had not been run. The page draws them so (playback.borders.unrun lists the dotted ones); this file only
records which is which (property `run`). Not drawn: Virginia's line on the Ohio (the Quebec Act's line of 1774, which the states did not
accept; Virginia held the Illinois country beyond it from 1778), Vermont's line with New York (Vermont was not a state the others
recognised; the order of 1764 made the Connecticut New York's line), and the Indian boundaries, which are not colony lines.

Geometry: today's state and national lines (Natural Earth 1:10m, ne_10m_admin_1_states_provinces_lines and
ne_10m_admin_0_boundary_lines_land, S136, public domain), which follow the old lines where these were run; where no line of today
lies on the old one, a straight line on its latitude or meridian. The Natural Earth pieces used are kept beside this script
(seaboard_1776_borders_ne.json), so a rebuild needs no download. All are rated low (method interpolated).
Run after seaboard_1776_2026_12_10.py and seaboard_1776_sea_gap_2026_12_12.py:
    python3 -I pipeline/recon/seaboard_1776_borders_2026_12_14.py
It replaces its own features (ids SB76-BND-X-...) if they are there, and touches nothing else. sc-1775.geojson is not touched.
"""
import json, os
from shapely.geometry import LineString, MultiLineString, box, mapping
from shapely.ops import linemerge, unary_union

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
OUT = os.path.join(ROOT, 'data', 'recon', 'seaboard-1776.geojson')
NE = json.load(open(os.path.join(HERE, 'seaboard_1776_borders_ne.json')))
W32 = 32 + 28 / 60.   # West Florida's line, 32 deg 28 min
D0, D1 = '1775-01-01', '1781-12-31'


def pieces(*keys, clip=None, keep=None):
    """The Natural Earth pieces of these pairs, optionally clipped to a box and filtered piece by piece, merged into lines."""
    ls = []
    for k in keys:
        for i, p in enumerate(NE[k]):
            if len(p) < 2 or (keep and not keep(k, i, p)): continue
            ls.append(LineString(p))
    g = unary_union(ls)
    if clip: g = g.intersection(box(*clip))
    g = linemerge(g) if g.geom_type == 'MultiLineString' else g
    return [g] if g.geom_type == 'LineString' else [x for x in getattr(g, 'geoms', []) if x.geom_type == 'LineString']


def cross(key, lat):
    """Where a pair's line crosses a latitude (the first crossing found)."""
    for p in NE[key]:
        for (x0, y0), (x1, y1) in zip(p, p[1:]):
            if (y0 - lat) * (y1 - lat) <= 0 and y0 != y1: return x0 + (x1 - x0) * (lat - y0) / (y1 - y0)
    raise ValueError(key)


def straight(a, b, n=40): return [LineString([[a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n] for i in range(n + 1)])]


TODAY = "Today's line (Natural Earth 1:10m, S136), which follows the old line where that was run. "   # a record cites the source for when its line was set and run (source_id), and S136 for where it is drawn (basis)
L = []   # id, name, run, from, sources, basis, geometry


def add(fid, name, run, src, basis, geoms, d0=D0, prec=3000):
    L.append((fid, name, run, d0, src, basis, geoms, prec))


# Virginia and North Carolina
add('VA-NC-COAST', 'Virginia and North Carolina (the line of 1728), to the sea', True, 'S136',
    TODAY + 'The line of 1728 began on the sea shore at Currituck Inlet; the seaboard\'s own piece stopped short of the beach.',
    pieces('NC-VA', clip=(-76.035, 36.3, -75.7, 36.8)))
add('VA-NC-CUMBERLAND', 'Virginia and North Carolina, run in 1779 (to the Cumberland Gap)', True, 'S136; S262',
    TODAY + 'Run in the autumn of 1779 by the commissioners of both states from Steep Rock Creek west (S262); they ran two lines a mile or two apart, '
    'Walker\'s and Henderson\'s, and today\'s lies between them (the compromise of 1803).', pieces('TN-VA', clip=(-83.70, 36.4, -83.45, 36.8)))
add('VA-NC-WALKER', 'Virginia and North Carolina: Walker\'s line (1779-80)', True, 'S136; S262',
    TODAY + 'Thomas Walker ran Virginia\'s line west from the Cumberland Gap to the Tennessee River in the winter of 1779-80 (S262); it bent north '
    'of 36 deg 30 min, and today\'s line between Kentucky and Tennessee keeps it as far as the Tennessee.',
    pieces('KY-TN', keep=lambda k, i, p: min(x for x, y in p) > -88.068), d0='1780-03-01')
add('VA-NC-WEST', 'Virginia and North Carolina west of the Tennessee River: 36 deg 30 min, not run', False, 'S136; S262',
    TODAY + 'By the charters the line was 36 deg 30 min; west of the Tennessee River it was not run until 1819-21. Drawn on today\'s line, which keeps that latitude.',
    pieces('KY-TN', keep=lambda k, i, p: max(x for x, y in p) < -88.042 or (min(x for x, y in p) < -88.1 and abs(p[0][1] - 36.4986) < 0.01)), prec=5000)
# North Carolina's southern line west of the mountains
add('NC-35N', 'North Carolina\'s line on the 35th parallel, not run', False, 'S136; S259',
    TODAY + 'West of the Chattooga, North Carolina\'s line with the lands to the south was the 35th parallel; it was not run until 1811 (with Georgia) and '
    '1818-19 (S259). Drawn on today\'s lines of Georgia, Alabama and Mississippi with North Carolina and Tennessee.',
    pieces('GA-NC', 'GA-TN', 'AL-TN', 'MS-TN'), prec=5000)
# Pennsylvania and Virginia
pa = pieces('PA-WV', clip=(-80.53, 39.70, -79.47, 39.74))
add('PA-VA-1767', 'Pennsylvania and Virginia: Mason and Dixon\'s line west of Maryland (run 1767)', True, 'S136; S260',
    TODAY + 'Mason and Dixon ran their line 233 miles west of Maryland\'s north-east corner in 1767, to about 80.17 W near Dunkard Creek; Pennsylvania and '
    'Virginia agreed in 1779 that it was their line (S260), and both ratified that by September 1780.', pieces('PA-WV', clip=(-80.17, 39.70, -79.47, 39.74)), prec=5000)
add('PA-VA-SOUTH', 'Pennsylvania and Virginia: Mason and Dixon\'s line continued, agreed 1779-80, not run', False, 'S136; S260; S261',
    TODAY + 'The agreement of 31 August 1779 (S260) carried Mason and Dixon\'s line west to five degrees of longitude from the Delaware; that end was run in 1784 (S261).',
    pieces('PA-WV', clip=(-80.53, 39.70, -80.17, 39.74)), d0='1779-08-31', prec=5000)
y42 = NE['NY-PA'][2][1][1]
add('PA-WEST', 'Pennsylvania\'s western line: a meridian, agreed 1779-80, not run', False, 'S136; S260; S261',
    TODAY + 'The same agreement made a meridian from the south-west corner Pennsylvania\'s western line (S260); it was run in 1785 (S261). North of the Ohio it is '
    'today\'s line to the 42nd parallel; along that parallel a straight line to where the line with New York begins (the Erie Triangle was not Pennsylvania\'s until 1792).',
    pieces('PA-WV', 'OH-PA', clip=(-80.53, 39.74, -80.50, 42.0)) + straight([-80.5202, 42.0], [NE['NY-PA'][2][1][0], y42]), d0='1779-08-31', prec=5000)
# Maryland and Virginia
add('MD-VA-POTOMAC', 'Maryland and Virginia: the Potomac and its North Branch', True, 'S136; S265',
    TODAY + 'By Maryland\'s charter (1632) the line was the Potomac\'s further (Virginia) bank, to the first fountain of the river, where the Fairfax Stone was set in 1746 (S265). Below Washington the line is the Virginia shore of the tidal river, which the map draws as water.',
    pieces('MD-VA', clip=(-77.75, 37.8, -76.3, 39.4)) + pieces('DC-VA') + pieces('MD-WV', keep=lambda k, i, p: i != 0))
add('MD-WEST', 'Maryland\'s western line: the meridian of the Fairfax Stone, not run', False, 'S136; S265',
    TODAY + 'From the first fountain of the Potomac due north to Pennsylvania; first run by Francis Deakins in 1788 (S265).', pieces('MD-WV', keep=lambda k, i, p: i == 0), prec=5000)
# New England and New York
add('MA-NH', 'Massachusetts and New Hampshire (the line of 1741)', True, 'S136; S263',
    TODAY + 'Fixed by the King in Council in 1740 and run by New Hampshire\'s surveyors in February and March 1741 (S263), west to New York\'s line.', pieces('MA-NH', 'MA-VT'))
add('MA-NY-NORTH', 'Massachusetts and New York (the line of 1773), north of the theater map\'s edge', True, 'S136',
    TODAY + 'The rest of the line the seaboard draws, to the line of 1741.', pieces('MA-NY', clip=(-73.6, 42.59, -73.2, 42.8)))
add('NH-ME', 'New Hampshire and Massachusetts\' Maine (the line of 1740)', True, 'S136; S268',
    TODAY + 'The decree of 1740: up the middle of the Piscataqua and the Salmon Falls River to its head, then north two degrees west (S268); run in 1741 and carried on in 1768.', pieces('ME-NH'))
add('NH-NY-CONNECTICUT', 'New Hampshire and New York: the Connecticut River (1764)', True, 'S136; S267',
    TODAY + 'The order of the King in Council of 20 July 1764 made the western bank of the Connecticut, up to the 45th parallel, the line between New Hampshire and New '
    'York (S267). The country west of it was the New Hampshire Grants, which had declared themselves Vermont in 1777; no other state recognised that.', pieces('NH-VT'))
add('QUEBEC-45N', 'New York and Quebec: the 45th parallel (run 1771-74)', True, 'S136; S264',
    'Today\'s line with Canada (Natural Earth 1:10m, admin-0, S136), which is the line Valentine and Collins ran in 1771-74 (S264), from the St. Lawrence to the Connecticut.',
    pieces('US-QC-45N'))
add('PA-NJ-DELAWARE', 'Pennsylvania with New Jersey and New York: the Delaware River', True, 'S136',
    TODAY + 'By Pennsylvania\'s charter its eastern line is the Delaware, up to the 42nd parallel.',
    pieces('NJ-PA') + pieces('NY-PA', keep=lambda k, i, p: i >= 3))   # pieces 0-2 are the 42nd parallel and the Erie Triangle
# Georgia and the Floridas, and the Mississippi
fg = lambda which: (lambda k, i, p: (which == 'ch') == (i in (0, 12)) if which == 'ch' else (i == 11) if which == 'line' else (i not in (0, 11, 12)))
add('GA-EF-STMARYS', 'Georgia and East Florida: the St. Marys River (1763)', True, 'S136; S259',
    TODAY + 'The proclamation of 1763 made the St. Marys, from the sea to its head, Georgia\'s line with East Florida (S259).', pieces('FL-GA', keep=fg('river')))
add('GA-EF-LINE', 'Georgia and East Florida: from the St. Marys to the Flint and Chattahoochee, not run', False, 'S136; S259',
    TODAY + 'The proclamation of 1763 drew a straight line from the head of the St. Marys to where the Flint meets the Chattahoochee; it was not run until 1800 (S259).',
    pieces('FL-GA', keep=fg('line')), prec=5000)
add('GA-WF-CHATTAHOOCHEE', 'Georgia and West Florida: the Chattahoochee', True, 'S136; S266',
    TODAY + 'West Florida ran east to the Chattahoochee and the Apalachicola; above the Flint the river divided it from Georgia, up to West Florida\'s northern line at 32 deg 28 min (S266).',
    pieces('FL-GA', keep=fg('ch')) + pieces('AL-GA', clip=(-85.2, 30.9, -84.8, W32)))
xw, xe = cross('LA-MS', W32), cross('AL-GA', W32)
add('GA-WF-3228', 'Georgia and West Florida: 32 deg 28 min, not run', False, 'S266',
    'West Florida\'s northern line from 1764: due east from the mouth of the Yazoo on the Mississippi to the Chattahoochee (S266). A straight line on the latitude; never run.',
    straight([xw, W32], [xe, W32]), prec=10000)
add('MISSISSIPPI', 'The Mississippi: the line with Spanish Louisiana (1763)', True, 'S136; S269',
    TODAY + 'The treaty of 1763 made the middle of the Mississippi the line between the British colonies and Louisiana (S269), Spanish since 1762. Drawn from West Florida\'s '
    'line north to the Ohio. Today\'s state lines keep the river\'s courses of the 19th century.',
    pieces('LA-MS', 'AR-MS', 'AR-TN', 'MO-TN', 'KY-MO', clip=(-92, W32, -88.9, 36.985)))


def main():
    G = json.load(open(OUT))
    G['features'] = [f for f in G['features'] if not f['properties']['id'].startswith('SB76-BND-X-')]
    n = 0
    for fid, name, run, d0, src, basis, geoms, prec in L:
        geoms = [g.simplify(0.002) for g in geoms if g.length > 0.01]
        assert geoms, fid
        geom = mapping(geoms[0] if len(geoms) == 1 else MultiLineString(geoms))
        geom['coordinates'] = [[round(x, 5), round(y, 5)] for x, y in geom['coordinates']] if geom['type'] == 'LineString' else \
            [[[round(x, 5), round(y, 5)] for x, y in c] for c in geom['coordinates']]
        q = {'id': 'SB76-BND-X-' + fid, 'layer': 'boundaries', 'kind': 'boundary', 'name': name, 'desc': name, 'from': d0, 'to': D1, 'review': 'Needs review',
             'source_id': ([x for x in src.split('; ') if x != 'S136'] or ['S136'])[0], 'method': 'interpolated', 'confidence': 'low', 'precision_m': prec, 'run': 'yes' if run else 'no',
             'basis': basis + (' Run by 1780: drawn dashed on the Greene lead-up.' if run else ' Not run by 1780: drawn dotted on the Greene lead-up.')}
        G['features'].append({'type': 'Feature', 'properties': q, 'geometry': geom}); n += 1
    s = G['note']; add_note = ' Since 14 Dec 2026 (pipeline/recon/seaboard_1776_borders_2026_12_14.py): the colony lines of 1780 beyond the traced window and inside the seam where sc-1775 draws none (SB76-BND-X-...), today\'s lines, each marked run or not run.'
    if 'SB76-BND-X' not in s: G['note'] = s + add_note
    json.dump(G, open(OUT, 'w'), separators=(',', ':'))   # as the two scripts before it write it
    print(n, 'lines written to', OUT)
    for fid, name, run, *_ in L: print('  ', 'dashed' if run else 'dotted', fid)


if __name__ == '__main__':
    main()
