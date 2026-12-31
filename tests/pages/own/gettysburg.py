"""Gettysburg's own checks, beside those every page gets from tests/pages/standard.py (moved out of it on 28 Dec 2026, word for word, so that a fix to this page's checks
sends this page to be checked again and no other).

standard.py calls, where a page's file here has them: formats(rep), from the files alone, on every run; main_map(pg, rep, page), with the page open on its main map;
close_marks(pg, rep, page, base, recon, asked), for a page with files of fine marks.
"""
import json, os
import common as C

def close_marks(pg, rep, page, base, recon, asked):
    """Gettysburg's 1863 map: far out the woods are a tint and no marks file is asked for; close in, only the marks of the ground on the screen (D-501)"""
    # woods, fences and houses (Prompt 3; D-501): a tint far out and no marks file asked for; close in on McPherson Ridge the marks of that ground only
    see = "k => { const m = __wm.mv.map, l = m.getStyle().layers.map(x => x.id).filter(i => i.startsWith('rc-%s-' + k)); return l.length && m.queryRenderedFeatures(undefined, {layers: l}).length }" % recon
    rep.ok(pg.evaluate(see, 'wood') and not asked, '%s: on %s, far out, the woods are not tinted or a marks file is asked for (%s)' % (page, base, asked[:3]))
    pg.evaluate("()=>{__wm.setFollow(false);__wm.mv.map.jumpTo({center:[-77.2525,39.8355],zoom:15.4})}"); pg.wait_for_timeout(3500)
    every = [f for f in os.listdir(os.path.join(C.ROOT, 'playbacks', page)) if f.endswith('.marks.json')]
    rep.ok(all(any(('-%s-' % k) in a for a in asked) for k in ('trees', 'fences', 'houses')) and len(asked) < len(every) / 3 and pg.evaluate(see, 'marks'), '%s: on %s, close in, the page fetched %d of %d marks files (%s) or draws none' % (page, base, len(asked), len(every), asked[:4]))
    rep.ok('Herbst Woods' in pg.evaluate("document.getElementById('ov').textContent"), '%s: on %s Herbst Woods is not named close in' % (page, base))


FARMS_1863 = {'GET63-FARM-CULP': ("Wm. Culp's", 5, [-77.22413, 39.82912]), 'GET63-FARM-BUSHMAN': ("M. Bushman's", 2, [-77.25152, 39.78995])}   # the record's name, its buildings, a place on one of them

EDGE_1863 = ((-77.23146, 39.83679), (-77.23736, 39.83111), (-77.23656, 39.83101), (-77.23654, 39.83036), (-77.23656, 39.82956), (-77.22797, 39.83242), (-77.2333, 39.82352), (-77.23115, 39.82388), (-77.23141, 39.82347),
             (-77.23062, 39.82344), (-77.23121, 39.82314), (-77.23065, 39.82324), (-77.23036, 39.82326))   # a place inside each of the 13 single houses on the edge of the town (D-560)


def edge_houses(rep, page):
    """The 13 single houses on the edge of Gettysburg, lost between two readings of Warren's sheet, are in the files of houses (D-560, 28 Dec 2026: "yes add the 13 houses")"""
    L = []; d = os.path.join(C.ROOT, 'playbacks', page)
    for f in os.listdir(d):
        if not (f.startswith('g63-houses-') and f.endswith('.marks.json')): continue
        for s in json.load(open(os.path.join(d, f), encoding='utf-8'))['lines']:
            x = y = 0; P = []
            for q in s.split(';'): a, b = map(int, q.split(',')); x += a; y += b; P.append((x, y))
            L.append((min(p[0] for p in P), min(p[1] for p in P), max(p[0] for p in P), max(p[1] for p in P)))
    gone = [(lo, la) for lo, la in EDGE_1863 if not any(w <= lo * 1e5 <= e and s - 2 <= la * 1e5 <= n + 2 and e - w < 60 for w, s, e, n in L)]
    rep.ok(not gone, '%s: houses on the edge of the town are missing from the 1863 map (D-560): %s' % (page, gone))


def two_farms(pg, rep, page):
    """Gettysburg's 1863 map draws Wm. Culp's and M. Bushman's farms, which it had lost (D-527, 28 Dec 2026): every building of each, rated medium and no better, Culp's
    named close in, and a tap opens each one's record"""
    F = {f['id']: f for f in C.battle(page)['reconstructions'][0]['features']}
    for k, (name, n, at) in FARMS_1863.items():
        f = F.get(k)
        if not rep.ok(f, '%s: %s farm is not on the 1863 map (D-527)' % (page, name)): continue
        rep.ok('%d drawn.' % n in f['desc'] and f['confidence'] == 'medium' and f['source'] == 'S300', '%s: %s farm should have %d buildings, from Warren (S300), medium: %s' % (page, name, n, (f['desc'], f['confidence'], f['source'])))
        pg.evaluate("p=>{__wm.setFollow(false);__wm.mv.map.jumpTo({center:p,zoom:16.6})}", at); pg.wait_for_timeout(1500)
        if k.endswith('CULP'): rep.ok(name in pg.evaluate("document.getElementById('ov').textContent"), '%s: %s is not named close in (D-527)' % (page, name))
        x, y = pg.evaluate("p=>{const m=__wm.mv.map,q=m.project(p),r=m.getContainer().getBoundingClientRect();return [q.x+r.x,q.y+r.y]}", at); pg.mouse.click(x, y); pg.wait_for_timeout(700)
        rep.ok(name in pg.evaluate("document.getElementById('panel').textContent"), '%s: a tap on %s farm does not open its record (D-527)' % (page, name))


def on_the_bars(rep, page):
    """Gettysburg (26 Dec 2026, D-503, D-515): every unit read off Bachelder's sheets stands where the true fit puts its reading (pipeline/georef/gettysburg_moves.csv), and on the 1876 map as the page lays it, on the
    bars it was read from: within 25 m. So neither the units nor that map can be moved without the other."""
    if page != 'gettysburg': return
    import csv, math
    g = lambda f: list(csv.DictReader(open(os.path.join(C.ROOT, 'pipeline', 'georef', f), encoding='utf-8'))); pts = lambda t: [tuple(map(float, q.split(','))) for q in t.split(';') if q.strip()]
    B = C.battle(page); at = {s['id']: s['at'] for t in B['tracks'] for s in t['steps'] if s.get('at')}; tl, tr, br, bl = [m for m in B['maps'] if m['id'] == 'bachelder-1876'][0]['images'][0]['corners']; x0, y0, x1, y1 = 650, 1178, 7300, 8120
    kx, ky = 111320 * math.cos(math.radians(39.83)), 111132
    for r in g('gettysburg_moves.csv'): rep.ok(at.get(r['pos_id']) == [[b, a] for a, b in pts(r['stands_at'])], '%s: row %s does not stand where gettysburg_moves.csv puts it' % (page, r['pos_id']))
    for r in g('gettysburg_readings.csv'):
        for (x, y), (lon, lat) in zip(pts(r['again_px'] or r['read_px']), at[r['pos_id']]):
            u, v = (x - x0) / (x1 - x0), (y - y0) / (y1 - y0); q = [tl[i] + u * (tr[i] - tl[i]) + v * (bl[i] - tl[i]) for i in (0, 1)]; d = math.hypot((q[0] - lon) * kx, (q[1] - lat) * ky)
            rep.ok(d < 25, '%s: row %s stands %.0f m from its bars on the 1876 map' % (page, r['pos_id'], d))


def formats(rep): on_the_bars(rep, 'gettysburg'); edge_houses(rep, 'gettysburg')


def two_names(pg, rep, page):
    """Both names of the knoll stand on the 1863 map (D-506, 31 Dec 2026: "Keep, add Barlow's Knoll"), the later one a line under the name of the time"""
    pg.evaluate("()=>{__wm.setFollow(false);__wm.mv.map.jumpTo({center:[-77.22599,39.84619],zoom:15})}"); pg.wait_for_timeout(1500)
    at = pg.evaluate("""[...document.querySelectorAll('#ov text.hl')].filter(e=>/^\\(?(Blocher|Barlow)'s Knoll\\)?$/.test(e.textContent)).map(e=>[e.textContent,+e.getAttribute('x'),+e.getAttribute('y')])""")
    rep.ok([a[0] for a in at] == ["Blocher's Knoll", "(Barlow's Knoll)"] and at[0][1] == at[1][1] and 0 < at[1][2] - at[0][2] < 20, "%s: the 1863 map does not name Blocher's Knoll with (Barlow's Knoll) under it (D-506): %s" % (page, at))


def main_map(pg, rep, page): two_names(pg, rep, page); two_farms(pg, rep, page)
