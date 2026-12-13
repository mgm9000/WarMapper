"""seaboard-1776: the sliver of sea off Tybee that neither map drew (12 Dec 2026, Fix 1 of Morgan's review of the Greene lead-up).

  NE_DIR=natural-earth python3 -I pipeline/recon/seaboard_1776_sea_gap_2026_12_12.py

NE_DIR holds ne_10m_land.geojson and ne_10m_minor_islands.geojson of github.com/nvkelso/natural-earth-vector (geojson/; public domain, S136).
Needs shapely. It changes data/recon/seaboard-1776.geojson in place and is safe to run again (it does nothing once the feature
SB76-SHORE-TYBEE-1 is there). It does not run pipeline/recon/seaboard_1776_2026_12_10.py again: every other feature is left byte for byte.

Why. seaboard-1776 draws nothing inside its seam with sc-1775 (the Carolinas and the sea sc-1775 closes off them). At the mouth of the
Savannah the two edges do not meet: the seam runs from 31.95 N 80.75 W to the river's mouth, and sc-1775's sea is closed from the same
corner to the end of Mouzon's coast north of the mouth (32.086 N 80.880 W). Between the two lines lie Tybee Island and about 45 square km
of open sea, which neither map drew: on the seaboard a wedge of land colour ran 12 km out to sea from Tybee, the same kind of fault as the
block of land Morgan saw off the Carolinas ("a large amount of land jutting out into the Atlantic ocean that isn't real").

What it adds. To the feature SB76-SEA, one more area: today's sea (Natural Earth land, inverted) between those two lines. And the coast
that bounds it (Tybee's ocean shore and the river's mouth) as shore lines SB76-SHORE-TYBEE-n, drawn as the seaboard's other coasts are.
sc-1775 is not touched: on the pages that draw it alone the ground at the Savannah's mouth is as it was.
"""
import json, os, sys
from shapely.geometry import shape, box, mapping, LineString
from shapely.ops import unary_union

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
NE = os.environ.get('NE_DIR', 'natural-earth') + '/'
OUT = os.path.join(ROOT, 'data', 'recon', 'seaboard-1776.geojson')
BOX = box(-81.0, 31.9, -80.6, 32.1)        # the mouth of the Savannah
INSIDE = (-80.84, 32.02)                   # a point of the sea that was not drawn: off Tybee's ocean shore


def rnd(c): return [[round(x, 5), round(y, 5)] for x, y in c]


def main():
    G = json.load(open(OUT)); SC = json.load(open(os.path.join(ROOT, 'data', 'recon', 'sc-1775.geojson')))
    if any(f['properties']['id'] == 'SB76-SHORE-TYBEE-1' for f in G['features']): print('already done'); return
    sea = next(f for f in G['features'] if f['properties']['id'] == 'SB76-SEA'); assert sea['geometry']['type'] == 'MultiPolygon'
    sc = shape(next(f for f in SC['features'] if f['properties']['id'] == 'SC75-SEA')['geometry']).buffer(0); sb = shape(sea['geometry']).buffer(0)
    land = unary_union([shape(f['geometry']).intersection(BOX) for n in ('ne_10m_land', 'ne_10m_minor_islands')
                        for f in json.load(open(NE + n + '.geojson'))['features'] if shape(f['geometry']).intersects(BOX)])
    gap = BOX.difference(land).intersection(shape(G['seam']).buffer(0)).difference(sb).difference(sc)   # inside the seam only: outside it the sea is this map's already
    from shapely.geometry import Point
    parts = [p for p in (gap.geoms if gap.geom_type == 'MultiPolygon' else [gap]) if p.contains(Point(INSIDE))]
    assert len(parts) == 1, len(parts)
    g = parts[0].simplify(0.0015, preserve_topology=True)
    sea['geometry']['coordinates'].append([rnd(r.coords) for r in [g.exterior] + list(g.interiors)])
    sea['properties']['basis'] += (' Since 12 Dec 2026 also the sea off Tybee, between the seam with sc-1775 and that map\'s own closing line at the mouth of the Savannah, '
                                   'which neither map drew (pipeline/recon/seaboard_1776_sea_gap_2026_12_12.py).')
    # its coast: the edge of the new area, less the two closing lines it shares with the seas beside it
    shore = g.boundary.difference(sb.boundary.buffer(0.0008)).difference(sc.boundary.buffer(0.0008))
    lines = [l for l in (shore.geoms if hasattr(shore, 'geoms') else [shore]) if l.geom_type == 'LineString' and l.length >= 0.01]
    like = next(f for f in G['features'] if f['properties']['id'] == 'SB76-SHORE-1')['properties']; at = max(i for i, f in enumerate(G['features']) if f['properties'].get('kind') == 'shore') + 1
    for n, l in enumerate(sorted(lines, key=lambda l: -l.length), 1):
        p = dict(like, id='SB76-SHORE-TYBEE-%d' % n,
                 basis='Today\'s coast (Natural Earth 1:10m, S136) at the mouth of the Savannah: Tybee Island\'s ocean shore and the river\'s mouth, where the sea is this map\'s '
                       'and not sc-1775\'s (12 Dec 2026). Inlets and islands are today\'s.')
        G['features'].insert(at + n - 1, {'type': 'Feature', 'properties': p, 'geometry': mapping(LineString(rnd(l.coords)))})
    json.dump(G, open(OUT, 'w'), separators=(',', ':'))
    print('added %.1f sq km of sea (%d points) and %d shore line(s): %s' % (g.area * 111.32 * 0.848 * 110.9, len(g.exterior.coords), len(lines), [round(l.length * 100, 1) for l in lines]))


if __name__ == '__main__':
    main()
