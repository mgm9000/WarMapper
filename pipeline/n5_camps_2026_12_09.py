"""N-5, Morgan's answer to D-110 point 3 (9 Dec 2026): "They should get camp rings if they started in a camp."

The Trebia's camps were set as assembly areas by pipeline/n5_levels_2026_12_09.py (a ring of 450 m round the camp's drawn point). This script
does the same for the other battles whose bodies start the page in a camp:
  Cannae   the larger Roman camp (PW-CN37, 38, 39 and the camp guard PW-CN05) and Hannibal's camp (PW-CN41 to 46); the smaller Roman camp
           holds one body (PW-CN40), which stays on the camp's point;
  Zama     Scipio's camp (PW-ZA48 to 55) and Hannibal's camp (PW-ZA56 to 63);
  Metaurus the Roman camps by Sena (PW-ME01 to 05); Hasdrubal's army starts on the march, not in camp;
  Trasimene the Roman camp by the lake (PW-TS01 to 03); of Hannibal's army only the Libyans and Iberians are in camp (PW-TS04, a line across
           the way), and the rest are "halted below the camp", so no ring there.
Each body becomes a point on a ring of 450 m round the camp's label (at the Metaurus, Livy's camps by Sena, a `stated` named place with a
circle of 5 km: the ring stays inside it and the rows keep their method), the ring kept off water (lake, sea) and on the camp's own side of any
river or shore line the battle's map draws; where too little of the ring is clear, the ring shrinks. Every row stays inferred, low, and its
coordinate_basis says that no source gives where each body stood in the camp. Not changed: the siege of Carthage (its camp has no place of
its own on the map), the sea battles.

Safe to run again (rows found by pos_id). Then: export_battles.py; build.py; export_battles.py --check; consistency_check.py."""
import json, math, os, sys, openpyxl
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from n5_levels_2026_12_09 import D, ROOT, off
CAMPS = {
    'cannae': [('Larger Roman camp (possible site)', ['PW-CN37', 'PW-CN38', 'PW-CN39', 'PW-CN05']),
               ("Hannibal's camp (possible site)", ['PW-CN41', 'PW-CN42', 'PW-CN43', 'PW-CN44', 'PW-CN45', 'PW-CN46'])],
    'zama': [("Scipio's camp (illustration)", ['PW-ZA%d' % i for i in range(48, 56)]),
             ("Hannibal's camp (illustration)", ['PW-ZA%d' % i for i in range(56, 64)])],
    'metaurus': [('Roman camps by Sena (place not known)', ['PW-ME01', 'PW-ME02', 'PW-ME03', 'PW-ME04', 'PW-ME05'])],
    'trasimene': [('Roman camp (possible site)', ['PW-TS01', 'PW-TS02', 'PW-TS03'])],
}
TOP = {'trasimene': 250}   # the Tuoro plain is narrow between the lake and Monte Gualandro: the audit of 3 Dec moved these rows off its slope
BASIS = ('N-5 (9 Dec 2026, Morgan\'s answer to D-110: "They should get camp rings if they started in a camp"): drawn on a ring of {r} m '
         'round the camp\'s drawn point, the army\'s assembly area, kept off water and on the camp\'s side of the river. No source gives where '
         'each body stood in the camp; the ring\'s size is chosen for drawing. Zoomed out, the bodies fold into the army\'s mark (SR-69).')


def un(t):
    o = []; x = y = 0
    for i, q in enumerate(str(t).split(';')):
        a, c = map(float, q.split(','))
        if i: x += a; y += c
        else: x, y = a, c
        o.append((x / 1e5, y / 1e5))
    return o


def shapes(pb):
    b = json.load(open(os.path.join(ROOT, 'playbacks', pb, 'battle.json'), encoding='utf-8')); polys = []; lines = []
    for rc in b.get('reconstructions') or []:
        for f in rc.get('features') or []:
            ats = f['at'] if isinstance(f['at'], list) else [f['at']]
            ats = [a for a in ats if isinstance(a, str)] or [x for a in ats if isinstance(a, list) for x in a]
            for a in ats:
                g = un(a)
                if f['kind'] in ('sea', 'water'): polys.append(g)
                elif f['kind'] in ('stream', 'shore'): lines.append(g)
    return polys, lines, {l['text']: l['at'] for l in b['labels']}


def inside(p, poly):
    x, y = p; c = False
    for i in range(len(poly)):
        x1, y1 = poly[i]; x2, y2 = poly[i - 1]
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1: c = not c
    return c


def crosses(a, b, line):
    def ccw(p, q, r): return (r[1] - p[1]) * (q[0] - p[0]) > (q[1] - p[1]) * (r[0] - p[0])
    for i in range(1, len(line)):
        c, d = line[i - 1], line[i]
        if ccw(a, c, d) != ccw(b, c, d) and ccw(a, b, c) != ccw(a, b, d): return True
    return False


def ring(centre_lonlat, n, polys, lines, top=450):
    c = (centre_lonlat[1], centre_lonlat[0])
    for r in [x for x in (450, 350, 250) if x <= top]:
        ok = []
        for deg in range(0, 360, 5):
            la, lo = off(c, r * math.cos(math.radians(deg)), r * math.sin(math.radians(deg))); p = (lo, la)
            if any(inside(p, g) for g in polys): continue
            if any(crosses((c[1], c[0]), p, l) for l in lines): continue
            ok.append(deg)
        if len(ok) >= 36:   # at least half the ring clear
            break
    if len(ok) == 72: picks = [ok[int(round(i * 72 / n)) % 72] for i in range(n)]   # the whole ring: evenly round it, from the north
    else:   # an arc: evenly along the clear angles
        start = next((ok[i] for i in range(len(ok)) if (ok[i] - 5) % 360 not in ok), ok[0])
        arc = sorted(ok, key=lambda d: (d - start) % 360)
        picks = [arc[int(round(i * (len(arc) - 1) / max(1, n - 1)))] for i in range(n)]
    return r, [off(c, r * math.cos(math.radians(d)), r * math.sin(math.radians(d))) for d in picks]


def main():
    P = os.path.join(D, 'Punic Wars.xlsx'); wb = openpyxl.load_workbook(P); ws = wb['Positions']; C = {c.value: i + 1 for i, c in enumerate(ws[1])}
    R = {ws.cell(r, 1).value: r for r in range(2, ws.max_row + 1) if ws.cell(r, 1).value}
    for pb, camps in CAMPS.items():
        polys, lines, labels = shapes(pb)
        for lab, ids in camps:
            r, pts = ring(labels[lab], len(ids), polys, lines, TOP.get(pb, 450))
            for pid, (la, lo) in zip(ids, pts):
                row = R[pid]
                for k in ('overall_confidence', 'coordinate_confidence'):
                    assert ws.cell(row, C[k]).value == 'low', (pid, k, ws.cell(row, C[k]).value)
                # a row `stated` by a named place (the Metaurus: Livy 27.46.4, the camps by Sena) keeps its method: the ring stays well inside the
                # place's circle (5 km), so the drawn point moves within what the source says, and no rating changes
                m = ws.cell(row, C['position_method']).value
                assert m == 'inferred' or (m == 'stated' and ws.cell(row, C['coord_source']).value == 'named_place'
                                           and float(ws.cell(row, C['coord_precision_m']).value) >= 2000), (pid, m)
                assert ws.cell(row, C['geometry']).value == 'point' and not ws.cell(row, C['line_end_lat']).value, pid
                ws.cell(row, C['lat']).value = la; ws.cell(row, C['lon']).value = lo
                b = ws.cell(row, C['coordinate_basis']).value or ''
                if 'N-5 (9 Dec 2026' in b: b = b[:b.index('N-5 (9 Dec 2026')].rstrip()
                ws.cell(row, C['coordinate_basis']).value = (b + ' ' if b else '') + BASIS.format(r=r)
                print('%s %s: %.5f, %.5f (ring %d m round %s)' % (pb, pid, la, lo, r, lab))
    wb.save(P)


if __name__ == '__main__':
    main()
