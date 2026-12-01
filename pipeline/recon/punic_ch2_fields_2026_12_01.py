"""The four land battles of the Second Punic War: the local reconstructed sheets (Sessions 10 and 11 of claude/punic-wars-prompt.md, 1 Dec 2026).

  python3 -I pipeline/recon/punic_ch2_fields_2026_12_01.py     writes data/recon/trebia-218.geojson, cannae-216.geojson, metaurus-207.geojson, zama-202.geojson

What these are. WarMapper reconstructions, not period maps: no map of these fields in the third century BCE exists. Each sheet lies over the
Mediterranean base (med-ancient, Session 2) and adds what a battle on land needs close in:

  rivers  today's valley floors, followed downhill on the elevation tiles WarMapper already uses (Mapzen Terrain Tiles, S185): the tiles are
          filled so that every cell drains, every cell is given the ground that drains through it, and a line is drawn where more than a set
          area drains (the method of pipeline/recon/med_ancient_dem_2026_11_30.py, at tile zoom 12, about 28 m a cell; zoom 11 for Zama).
          The battle's own river is named; the other lines are today's larger tributaries, drawn so the lie of the ground can be read.
  coast   Cannae and the Metaurus only: today's coast, as on the sea sheets of Chapter 1 (the ground above half a metre).

What they are not. Every one of these rivers has moved since. The Trebbia is a braided gravel river a kilometre wide that shifts in every
flood; the Ofanto's course by Cannae in 216 BCE is unknown (Goldsworthy, S199 p. 201, as Session 3 read him); the Metauro has cut down and
wandered. The lines are today's, good to 200 or 300 m where the valley is cut in and to a kilometre on a flat, and are rated low for the
battle's day. The Po on a filled flat follows the lowest ground, not always the channel. No road, wood, marsh, field or building of the
time is drawn, because none is known. Zama's sheet is different again: no site of the battle is known, so the sheet is an illustration of
one possible field (the plain of Draa el Metnan, Morgan's choice of 1 Dec 2026, PWH-01) and says so in its title and its details.

Nothing here is traced from a map, and nothing has been checked by a historian.

Needs numpy, scipy, scikit-image, shapely, Pillow. Tiles are cached outside the repo (~/.cache/warmapper-tiles). Coordinates [lon, lat].
"""
import importlib, json, math, os, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
D = importlib.import_module('med_ancient_dem_2026_11_30')   # tile(), mosaic(), open_sea(), fill(), dp(): the same reading of the same tiles

REVIEW = 'Needs review'
S_DEM = 'S185'
KX = lambda lat: 111.32 * math.cos(math.radians(lat))

# id, sheet [w, s, e, n], the dates its lines are drawn for, prefix, title, tile zoom, has a coast,
# named rivers: (feature id, name, a point on the river [lon, lat], confidence, precision_m, note)
FIELDS = [
    ('trebia-218', [9.40, 44.86, 9.80, 45.13], ('-0217-12-01', '-0217-12-31'), 'TRE', 'The Trebia, December 218 BCE: a WarMapper reconstruction', 12, False,
     [('TRE-RIV-TREBIA', 'Trebia (Trebbia)', [9.596, 44.930], 'low', 500,
       'The Trebbia here is a braided gravel river whose channels shift in every flood inside a bed up to a kilometre wide: the line is the lowest ground of today\'s bed.'),
      ('TRE-RIV-PADUS', 'Padus (Po)', [9.560, 45.105], 'low', 1000,
       'The Po has wandered across its plain since antiquity; the line is today\'s lowest ground, which on a flat is not always the channel.')]),
    ('cannae-216', [15.95, 41.15, 16.36, 41.42], ('-0215-07-25', '-0215-08-03'), 'CAN', 'Cannae, 2 August 216 BCE: a WarMapper reconstruction', 12, True,
     [('CAN-RIV-AUFIDUS', 'Aufidus (Ofanto)', [16.120, 41.300], 'low', 1000,
       'The Ofanto\'s course in 216 BCE is not known: it has changed since (Goldsworthy, S199 p. 201, as Session 3 read him), and on which side of the battle it ran is the question of PWH-04. '
       'The line is today\'s valley floor.')]),
    ('metaurus-207', [12.76, 43.62, 13.28, 43.90], ('-0206-06-01', '-0206-06-30'), 'MET', 'The Metaurus, June 207 BCE: a WarMapper reconstruction', 12, True,
     [('MET-RIV-METAURUS', 'Metaurus (Metauro)', [12.960, 43.770], 'low', 500,
       'Today\'s valley floor. Livy (27.47.10-11) says the river wound in bends and that its banks grew higher the further Hasdrubal went from the sea; how it ran then is not known.'),
      ('MET-RIV-CESANO', 'Cesano (ancient Suasanus, not named in the sources of the battle)', [13.100, 43.715], 'low', 500, 'Today\'s valley floor.'),
      ('MET-RIV-MISA', 'Misa (the river of Sena; ancient Sena or Misus)', [13.170, 43.680], 'low', 500, 'Today\'s valley floor.')]),
    ('zama-202', [8.26, 35.98, 9.02, 36.40], ('-0201-09-01', '-0201-11-30'), 'ZAM', 'A possible field of Zama, autumn 202 BCE: an illustration, not a located battlefield', 11, False,
     [('ZAM-RIV-MELLEGUE', 'Oued Mellègue (ancient Muthul, as usually identified: not named in the sources of the battle)', [8.567, 36.185], 'low', 1000, 'Today\'s valley floor.')]),
]
STREAM_KM2 = {12: 45.0, 11: 150.0}   # a line is drawn where more than this much ground drains through a cell
WIDTH = {'TRE-RIV-TREBIA': 220, 'TRE-RIV-PADUS': 260, 'CAN-RIV-AUFIDUS': 45, 'MET-RIV-METAURUS': 45, 'MET-RIV-CESANO': 22, 'MET-RIV-MISA': 22, 'ZAM-RIV-MELLEGUE': 45}   # drawn width on the ground, metres: the Trebbia's gravel bed and the Po are wide, the others narrow   # a line is drawn where more than this much ground drains through a cell
NOT_DRAWN = [
    ('The rivers as they ran on the day', 'No study with a dated line for the Trebbia, the Ofanto or the Metauro in the third century BCE was read. The Ofanto is known to have changed course by Cannae; '
     'the Trebbia\'s gravel bed shifts within about a kilometre.'),
    ('The watercourse of Mago\'s ambush at the Trebia', 'Polybius (3.71.1) and Livy (21.54.1) describe a stream with steep overgrown banks between the camps; no source names it and it cannot be told from today\'s ground.'),
    ('Roads, woods, marshes, fields and buildings of the time', 'None is known for any of the four fields. The Via Flaminia (220 BCE) is on the regional map, not traced on the Metaurus sheet.'),
    ('The camps', 'No camp at any of the four battles has been found on the ground. Where a playback marks one, it is a label set from the distances the ancient writers give, and says so.'),
    ('The field of Zama', 'No site is known. The sheet shows today\'s ground in the plain of Draa el Metnan, west of El Kef, as one possible field (PWH-01).'),
]


def feat(fid, layer, kind, name, geom, src, method, conf, prec, basis, span, **kw):
    p = {'id': fid, 'layer': layer, 'kind': kind, 'name': name, 'desc': name, 'from': span[0], 'to': span[1], 'source_id': src, 'method': method,
         'confidence': conf, 'precision_m': prec, 'basis': basis, 'review': REVIEW}
    p.update({k: v for k, v in kw.items() if v is not None})
    return {'type': 'Feature', 'properties': p, 'geometry': geom}


def drainage(box, z):
    """(lines, grid): every valley line in the box where more than STREAM_KM2 drains, as [(km2 at its lower end, [[lon, lat], ...])], longest
    drainage first. Read a quarter of a degree wider than the box so that a river coming in from outside has gathered most of its water."""
    pad = 0.25; wide = [box[0] - pad, box[1] - pad, box[2] + pad, box[3] + pad]
    M, ox, oy = D.mosaic(wide, z)
    sea = D.open_sea(M)
    F = D.fill(M, sea)
    H, W = F.shape; n = H * W
    # the cell each cell drains to: the steepest way down among its eight neighbours
    best = np.zeros((H, W)); recv = np.full((H, W), -1, dtype=np.int64); idx = np.arange(n).reshape(H, W)
    P = np.pad(F, 1, constant_values=np.inf); PI = np.pad(idx, 1, constant_values=-1)
    for di in (-1, 0, 1):
        for dj in (-1, 0, 1):
            if not (di or dj): continue
            nb = P[1 + di:H + 1 + di, 1 + dj:W + 1 + dj]; drop = (F - nb) / (1.4142 if di and dj else 1.0)
            take = drop > best; best[take] = drop[take]; recv[take] = PI[1 + di:H + 1 + di, 1 + dj:W + 1 + dj][take]
    recv[sea] = -1
    order = np.argsort(F.ravel())[::-1].tolist(); rv = recv.ravel().tolist(); acc = [1.0] * n
    for i in order:
        r = rv[i]
        if r >= 0: acc[r] += acc[i]
    lat0 = (box[1] + box[3]) / 2; cell = 40075.017 * math.cos(math.radians(lat0)) / (2 ** z * 256); km2 = cell * cell
    A = np.array(acc).reshape(H, W) * km2
    chan = (A >= STREAM_KM2[z]) & ~sea
    cells = np.argwhere(chan); cells = cells[np.argsort(A[chan])[::-1]]          # the largest drainage first: follow each river up from its mouth
    # every channel cell's upstream channel neighbours
    up = {}
    for a, b in cells.tolist():
        r = rv[a * W + b]
        if r >= 0 and chan[r // W, r % W]: up.setdefault(r, []).append(a * W + b)
    seen = set(); lines = []
    def ll(i): return [round(D.lon_of(i % W + ox + 0.5, z), 6), round(D.lat_of(i // W + oy + 0.5, z), 6)]
    for a, b in cells.tolist():
        i = a * W + b
        if i in seen: continue
        # walk upstream from here along the branch that drains most
        path = [i]; seen.add(i)
        r = rv[i]
        if r >= 0 and chan[r // W, r % W]: path.insert(0, r)                     # join the river it runs into
        while True:
            ups = [u for u in up.get(path[-1], []) if u not in seen]
            if not ups: break
            u = max(ups, key=lambda k: acc[k]); seen.add(u); path.append(u)
        if len(path) > 8: lines.append((A[a, b], [ll(k) for k in reversed(path)]))   # written downstream
    return lines


def clip(line, box):
    from shapely.geometry import LineString, box as sbox
    g = LineString(line).intersection(sbox(*box))
    return [[[round(x, 6), round(y, 6)] for x, y in l.coords] for l in ([g] if g.geom_type == 'LineString' else list(getattr(g, 'geoms', []))) if l.geom_type == 'LineString' and len(l.coords) > 1]


def near(line, pt):
    k = KX(pt[1]); return min(math.hypot((p[0] - pt[0]) * k, (p[1] - pt[1]) * 110.9) for p in line)


def coast(box, z=12):
    """Today's land in the box, as on the sea sheets of Chapter 1 (punic_ch1_seas_2026_11_30.coast)."""
    S = importlib.import_module('punic_ch1_seas_2026_11_30')
    return S.coast(box)


def ring(c): return [[round(x, 6), round(y, 6)] for x, y in c]


def build(rid, box, span, pre, title, z, has_coast, named):
    from shapely.geometry import box as sbox
    FE = []; W = sbox(*box)
    if has_coast:
        land = coast(box); sea = W.difference(land).buffer(0)
        basis_c = ('Today\'s coast from the elevation tiles (Mapzen Terrain Tiles, S185) at tile zoom 12, about 30 m a cell: the land is the ground above half a metre. Not the coast of the third century BCE: '
                   'this is a low sandy shore that rivers have built out since, and no study with a dated line was read, so it is not corrected.')
        for i, p in enumerate(sorted([p for p in (sea.geoms if hasattr(sea, 'geoms') else [sea]) if p.geom_type == 'Polygon' and p.area * 111 * 83 > 0.3], key=lambda p: -p.area)):
            FE.append(feat('%s-SEA-%d' % (pre, i + 1), 'coast', 'sea', 'The Adriatic Sea', {'type': 'Polygon', 'coordinates': [ring(p.exterior.coords)] + [ring(h.coords) for h in p.interiors]},
                           S_DEM, 'interpolated', 'low', 500, 'The sheet less the land. ' + basis_c, span))
        shore = land.boundary.difference(W.exterior.buffer(1e-6))
        ls = [l for l in ([shore] if shore.geom_type == 'LineString' else list(getattr(shore, 'geoms', []))) if l.geom_type == 'LineString' and len(l.coords) > 1]
        FE.append(feat('%s-COAST' % pre, 'coast', 'shore', 'Today\'s coast', {'type': 'MultiLineString', 'coordinates': [ring(l.coords) for l in ls]}, S_DEM, 'interpolated', 'low', 500, basis_c, span))
    lines = drainage(box, z); tol = 45 if z >= 12 else 90
    basis_r = ('Today\'s valley floor, followed downhill on the elevation tiles (Mapzen Terrain Tiles, S185) at tile zoom %d, about %d m a cell, after filling so that every cell drains: the line is drawn '
               'where more than %d km2 drains. Good to 200 or 300 m where the valley is cut in and to a kilometre on a flat. Today\'s river, not the river of the battle\'s day. ' % (z, 28 if z >= 12 else 60, STREAM_KM2[z]))
    used = set(); n_named = 0
    for fid, name, pt, conf, prec, note in named:
        # the named river: every drawn line that passes the point, and the lines it runs on into downstream are left to their own names
        hits = sorted([(near(l, pt), k) for k, (a, l) in enumerate(lines)])
        if not hits or hits[0][0] > 1.5: print('  !! %s: no line within 1.5 km of %s (nearest %.1f km)' % (fid, pt, hits[0][0] if hits else -1)); continue
        k = hits[0][1]; used.add(k); parts = clip(D.dp(lines[k][1], tol), box)
        if not parts: continue
        km = sum(math.hypot((p[0] - q[0]) * KX(p[1]), (p[1] - q[1]) * 110.9) for part in parts for p, q in zip(part, part[1:]))
        FE.append(feat(fid, 'rivers', 'stream', name, {'type': 'MultiLineString', 'coordinates': parts}, S_DEM, 'interpolated', conf, prec, basis_r + note, span, width_m=WIDTH.get(fid, 40), min_px=2.4)); n_named += 1
        print('  %-18s %5.1f km in the sheet, %.2f km from its anchor point' % (fid, km, hits[0][0]))
    others = []
    for k, (a, l) in enumerate(lines):
        if k in used: continue
        others += clip(D.dp(l, tol), box)
    others = [p for p in others if sum(math.hypot((a[0] - b[0]) * KX(a[1]), (a[1] - b[1]) * 110.9) for a, b in zip(p, p[1:])) > 1.5]
    if others:
        FE.append(feat('%s-STREAMS' % pre, 'rivers', 'stream', 'Other rivers and larger streams of today\'s ground', {'type': 'MultiLineString', 'coordinates': others}, S_DEM, 'interpolated', 'low', 1000,
                       basis_r + 'Drawn so the lie of the ground can be read; none is named in the sources of the battle.', span, width_m=12, min_px=1.1))
    G = {'type': 'FeatureCollection', 'name': rid, 'title': title, 'note': 'A WarMapper reconstruction, not a period map. See pipeline/recon/punic_ch2_fields_2026_12_01.py. [longitude, latitude].',
         'sheet': box, 'features': FE}
    out = os.path.join(ROOT, 'data', 'recon', rid + '.geojson'); json.dump(G, open(out, 'w'), separators=(',', ':'))
    print('%s: %d KB, %d features, %d named rivers, %d other lines' % (rid, os.path.getsize(out) // 1024, len(FE), n_named, len(others)))


# the Recon layers rows (the loader pipeline/punic_ch2_battles_2026_12_01.py puts them in the workbook)
def layers(rid):
    f = next(x for x in FIELDS if x[0] == rid); z = f[5]
    L = [('rivers', 2, 'Rivers and larger streams: today\'s valley floors', 'stream', S_DEM, 'https://registry.opendata.aws/terrain-tiles/', 'Terrain Tiles on AWS', 'interpolated', 'low',
          'Followed downhill on the Mapzen Terrain Tiles at tile zoom %d after filling; a line where more than %d km2 drains. Today\'s rivers: every one has moved since, and none is corrected.' % (z, STREAM_KM2[z]))]
    if f[6]:
        L.insert(0, ('coast', 1, 'Today\'s coast and the sea, from the elevation tiles', 'shore', S_DEM, 'https://registry.opendata.aws/terrain-tiles/', 'Terrain Tiles on AWS', 'interpolated', 'low',
                     'The ground above half a metre on the Mapzen Terrain Tiles at tile zoom 12 (about 30 m a cell). Today\'s coast: a low shore built out since antiquity, not corrected.'))
    return L


def main():
    only = sys.argv[1:]
    for f in FIELDS:
        if not only or f[0] in only: build(*f)


if __name__ == '__main__':
    main()
