"""What only the Trenton lead-up is asked (tests/pages/tables/trenton-lead-up-1776.csv holds the rest)."""
import common as C


def quick(br, rep, table):
    """D-496 (Morgan's review list, 26 Dec 2026): View 2 writes "Trenton" once, at every size"""
    for w, h in ((1920, 1080), (1600, 900), (1440, 900), (1366, 768), (1280, 720), C.PHONE):
        pg, errs = table.open(br, w, h, '#vw=2'); C.tick(pg, 30)
        n = pg.evaluate("[].filter.call(document.querySelectorAll('#ov text'),t=>/^Trenton$/.test(t.textContent)).length")
        rep.ok(n == 1, 'View 2 at %dx%d writes "Trenton" %d times at its end' % (w, h, n)); pg.evaluate("__wm.viewGo(1,'play')"); most = 0
        for _ in range(48): C.tick(pg, 4); most = max(most, pg.evaluate("[].filter.call(document.querySelectorAll('#ov text'),t=>/^Trenton$/.test(t.textContent)).length"))
        rep.ok(most <= 1, 'View 2 at %dx%d writes "Trenton" %d times while it plays' % (w, h, most)); pg.close()
