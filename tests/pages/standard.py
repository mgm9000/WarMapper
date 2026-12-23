r"""The regression check of the standard pages: every page opened as anyone opens it today, without a chapter (21 Dec 2026, the check diet:
what check_fix17, check_fix21, check_fix21c and check_fix23 --frames asked of every page, without their snapshots).

  python3 tests/pages/standard.py [--pages a,b]          the quick tier: the Options setting on every page (no browser); each named page opened at
                                                         1440x900 and on a phone: no page error, the map the size of its room, no source line on a phone
  python3 tests/pages/standard.py --tier full            and every page: Options at five sizes (all_options), small screens (all_small_screens), the
                                                         map's room (all_map_room); and, when app/ differs from origin/main, every drawn frame of every
                                                         page against origin/main's (a change to the shared player must show the other pages unchanged)

Rules and decisions:
  - D-342..D-348 (Fix 17): one Options button on every map, first of the buttons on the right, opening the pane on the old controls;
  - SR-09, SR-24 and D-367..D-386 (Fix 21, SC-06/07/08): on a small screen (860 px or less, or a phone on its side) no reconstruction box on the map
    and no source lines; the i button holds both, and "Sources for this page";
  - D-376 (Fix 21c): the map fills its room when a page opens, at four sizes;
  - the fonts live in the repo (22 Dec 2026, app/vendor/fonts): no page asks Google for anything, and Zilla Slab is really there, so names and
    boxes are measured in the letters a reader sees. The quick tier opens the named pages, the main page and the course pages; the full tier
    every page;
  - SR-27 and the standing rule that a change to the shared playback rules must show the other battles unchanged: tests/preview/check_preview.py
    (byte for byte, every run) and the frames here (full tier, when app/ changed).
"""
import json, os, shutil, subprocess, sys, tempfile, urllib.parse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C


def pages():
    import build
    return sorted(build.BATTLES)


def formats(rep):
    C.part(rep, 'all_options', '--format')


GOOGLE = ('fonts.googleapis.com', 'fonts.gstatic.com')
COURSE_PAGES = ['', 'courses/hist-340/', 'courses/punic-wars/']                                # the main page and the course pages
PLAIN_PAGES = ['courses/punic-wars/names.html', 'chapters/hist-340-greene/']                   # these declare no Zilla Slab: asked only about Google
# check() alone is true for a family no page declares, so a face that has really loaded is asked for as well
ZILLA = ("() => [document.fonts.check('600 12px \"Zilla Slab\"'),"
         " Array.from(document.fonts).some(f => f.family.replace(/[\"']/g, '') === 'Zilla Slab' && f.weight === '600' && f.status === 'loaded')]")


def fonts(br, rep, path, zilla=True):
    """one page opened: it asks Google for no font, and (zilla) Zilla Slab 600 has arrived"""
    pg = br.b.new_page(); asked = []
    pg.on('request', lambda r: asked.append(r.url) if urllib.parse.urlsplit(r.url).hostname in GOOGLE else None)
    pg.route('**/elevation-tiles-prod/**', lambda r: r.abort())
    pg.goto('http://127.0.0.1:%d/%s' % (C.serve(), path))   # waits for the fonts (tests/fonts_ready.py)
    name = path or 'index.html'
    if zilla:
        ok, loaded = pg.evaluate(ZILLA)
        rep.ok(ok and loaded, '%s: Zilla Slab 600 is not loaded (document.fonts.check %s, a loaded face %s)' % (name, ok, loaded))
    pg.wait_for_timeout(300)
    rep.ok(not asked, '%s: asks Google for a font: %s' % (name, asked[:2]))
    pg.close()


def quick_page(br, rep, page):
    fonts(br, rep, 'playbacks/%s/' % page)
    errs = []; pg, errs = C.open_stepped(br, page, 1440, 900, '', errs=errs, drawn=False); C.tick(pg, 10)
    s = pg.evaluate("(()=>{const m=document.getElementById('map'),q=document.querySelector('.maplibregl-canvas');return [m.clientWidth,m.clientHeight,q.clientWidth,q.clientHeight,!!document.getElementById('bopts')]})()")
    rep.ok(s[:2] == s[2:4], '%s 1440x900: the map has %dx%d px and is drawn at %dx%d (D-376)' % ((page,) + tuple(s[:4])))
    rep.ok(not errs, '%s 1440x900: page errors: %s' % (page, errs[:2])); pg.close()
    C.phone(br, page, rep, tail='', card=False, drawn=False)


def quick(br, rep, only=None):
    for path in COURSE_PAGES: fonts(br, rep, path)
    for p in only or []: quick_page(br, rep, p)


def frames(br, rep, sizes=((1440, 900),), n=1200):
    """every drawn frame of every page alone (and the lead-up from the chapter) against origin/main's: each symbol's place, the camera and the clock"""
    if not C.git('diff', '--name-only', 'origin/main', '--', 'app').strip():
        rep.note('frames: app/ is as on origin/main, so every page draws as main draws it (byte for byte: check_preview.py); not played'); return
    other = tempfile.mkdtemp(prefix='wm-main-')
    subprocess.run('git archive origin/main app chapters playbacks courses index.html | tar -x -C %s' % other, shell=True, cwd=C.ROOT, check=True)
    def run(root, page, w, h, tail):
        pg, errs = C.open_stepped(br, page, w, h, tail, root=root, drawn=False)   # Gettysburg and Trenton show no symbol until play is pressed
        pg.evaluate("document.getElementById('play').click()") if not pg.evaluate('!!__wm.views()') else pg.evaluate("__wm.viewGo(0,'play')")
        for _ in range(n): C.tick(pg); pg.evaluate('REC()')
        R = pg.evaluate('window.R'); pg.close(); return R
    def same(x, y):
        if abs((x['t'] or 0) - (y['t'] or 0)) > 1e-6 or any(abs(a - b) > 1e-7 for a, b in zip(x['c'], y['c'])): return False
        A = {u[0]: u for u in x['u']}; B = {u[0]: u for u in y['u']}
        return set(A) == set(B) and all(abs(A[k][1] - B[k][1]) <= 8 and abs(A[k][2] - B[k][2]) <= 8 for k in A)   # two runs of one page differ by up to ~7 px (21 Dec 2026)
    jobs = [(p, '') for p in pages()] + [('greene-lead-up-1780', C.CH)]
    for p, tail in jobs:
        for w, h in sizes:
            A = run(C.ROOT, p, w, h, tail); Z = run(other, p, w, h, tail); d = sum(1 for x, y in zip(A, Z) if not same(x, y))
            rep.ok(not d and len(A) == len(Z), 'frames: %s%s at %dx%d: %d of %d frames differ from origin/main' % (p, ' (chapter)' if tail else '', w, h, d, len(A)))
    shutil.rmtree(other, ignore_errors=True)


def full(br, rep, argv):
    for p in pages(): fonts(br, rep, 'playbacks/%s/' % p)
    for path in PLAIN_PAGES: fonts(br, rep, path, zilla=False)
    frames(br, rep)
    C.part(rep, 'all_options')
    C.part(rep, 'all_small_screens')
    C.part(rep, 'all_map_room')


if __name__ == '__main__':
    a = sys.argv[1:]; tier = a[a.index('--tier') + 1] if '--tier' in a else 'quick'
    only = a[a.index('--pages') + 1].split(',') if '--pages' in a else []
    rep = C.Report('standard (%s)' % tier); formats(rep); br = C.Browser()
    try:
        quick(br, rep, only)
        if tier == 'full': full(br, rep, a)
    finally: br.close()
    sys.exit(0 if rep.show() else 1)
