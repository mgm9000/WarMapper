"""A reader who has zoomed in keeps the view when the map under the units is changed (26 Dec 2026, D-519; Morgan: "Yes make the change"; SR-58).

Asked of a page with a terrain map and another map on its Type of map menu:
  - left alone, the page still goes to its own view of the new map, and back to where it opened;
  - zoomed in by hand (a mouse wheel over the map, as a reader does it), the view stays on the change and on the way back, as near as the new map's own limits let it.
Run from standard.py: quick (the page named) and full (every page).
"""
import common as C

VIEW = "()=>{const m=__wm.mv.map,c=m.getCenter();return [m.getZoom(),c.lng,c.lat,m.getMinZoom()]}"


def terrain_and_other(page):
    """The page's own terrain map and another map, both on the menu: (id, id), or None."""
    P = C.battle(page)['playback']; B = [b for b in P.get('bases') or [] if b and not b.get('hidden') and not b.get('of')]
    a = [b['id'] for b in B if b.get('recon') and (b.get('terrain') or {}).get('extent')]; o = [b['id'] for b in B if b.get('current')]
    return (a[0], o[0]) if a and o and P.get('start_base') == a[0] else None


def apart(a, b): return abs(a[0] - b[0]) > 0.03 or abs(a[1] - b[1]) * 2 ** a[0] > 6 or abs(a[2] - b[2]) * 2 ** a[0] > 6   # a few pixels


def main(br, rep, page):
    two = terrain_and_other(page)
    if not two: return
    main_, other = two; pg = br.b.new_page(viewport={'width': 1440, 'height': 900}); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.route('**/*', lambda r: r.continue_() if '127.0.0.1' in r.request.url or not r.request.url.startswith('http') else r.abort())

    def to(k): pg.evaluate("k=>document.getElementById('b-'+k).click()", k); pg.wait_for_function("k=>document.getElementById('b-'+k).getAttribute('aria-pressed')==='true'", arg=k, timeout=20000); pg.wait_for_timeout(400); return pg.evaluate(VIEW)
    try:
        pg.goto('http://127.0.0.1:%d/playbacks/%s/' % (C.serve(), page)); pg.wait_for_function('window.__wm&&__wm.mv', timeout=30000); pg.wait_for_timeout(2000)
        if not pg.locator('#b-' + other).count(): return
        opened = pg.evaluate("k=>document.getElementById('b-'+k).getAttribute('aria-pressed')==='true'", main_)   # not so on trenton-lead-up-1776, whose View 1 opens on a wider map that is off the menu
        a = pg.evaluate(VIEW); to(other); b = to(main_)
        rep.ok(not opened or not apart(a, b), '%s: left alone, changing the map and back does not come back to the view it opened on: %s, then %s (D-519)' % (page, a, b))
        pg.mouse.move(700, 420)
        for _ in range(5): pg.mouse.wheel(0, -240); pg.wait_for_timeout(60)
        pg.wait_for_timeout(700); a = pg.evaluate(VIEW)
        rep.ok(a[0] > b[0] + 0.8, '%s: the wheel did not zoom the map in (%.2f to %.2f)' % (page, b[0], a[0]))
        for k in (other, main_):
            q = to(k)
            if q[0] > a[0] and abs(q[0] - q[3]) < 0.03: a = q; continue      # this map cannot be zoomed out so far: as near as it lets
            rep.ok(not apart(a, q), '%s: zoomed in by hand, the view is lost on changing to %s: %s, then %s (D-519)' % (page, k, a, q))
    except Exception as e: rep.fail('%s: changing the map: %s' % (page, str(e).splitlines()[0]))
    rep.ok(not errs, '%s: page errors while the map was changed: %s' % (page, errs[:2])); pg.close()
