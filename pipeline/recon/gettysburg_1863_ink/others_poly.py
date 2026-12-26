"""Rings to a polygon."""
from shapely.geometry import Polygon
def poly(parts):
    g=Polygon(parts[0]).buffer(0)
    for h in parts[1:]:
        if len(h)>3: q=Polygon(h).buffer(0); g=g.difference(q) if g.buffer(.5).contains(q.representative_point()) else g.union(q)
    return g
