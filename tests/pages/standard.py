r"""The regression check of the standard pages: every page opened as anyone opens it today, without a chapter (21 Dec 2026, the check diet:
what check_fix17, check_fix21, check_fix21c and check_fix23 --frames asked of every page, without their snapshots).

  python3 tests/pages/standard.py [--pages a,b]          the quick tier: the Options setting on every page (no browser); each named page opened at
                                                         1440x900 and on a phone: no page error, the map the size of its room, no source line on a phone
  python3 tests/pages/standard.py --frames-main 3 [--pages a,b]   how much two runs of main itself differ, frame by frame (reported, nothing fails)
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


# How far two runs of the same code may differ in one drawn frame before it counts (tests/pages/standard.py --frames-main measures it).
# On 23 Dec 2026 on GitHub: pw2-hannibal-march drawn seven times and every page twice, 38 comparisons of 1,200 frames, not one of which differed by anything at
# all. So no frame may differ; half a pixel is left for a symbol, less than anyone sees.
PX = 0.5      # px: a symbol's place (it was 8)
CAM = 1e-7    # the camera's centre (degrees) and zoom
CLOCK = 1e-6  # the page's clock (its own unit)
FEW = 0       # frames of a page's 1200 that may differ


def differs(x, y):
    """what is not the same in one frame drawn twice: {'clock': by, 'camera': by, 'gone': ids, 'came': ids, 'moved': {id: px}}, or None. `worst` is always there."""
    A = {u[0]: u for u in x['u']}; B = {u[0]: u for u in y['u']}
    px = {k: max(abs(A[k][1] - B[k][1]), abs(A[k][2] - B[k][2])) for k in A if k in B}
    d = {'clock': abs((x['t'] or 0) - (y['t'] or 0)), 'camera': max(abs(a - b) for a, b in zip(x['c'], y['c'])), 'gone': sorted(set(B) - set(A)), 'came': sorted(set(A) - set(B)),
         'moved': {k: v for k, v in px.items() if v > PX}, 'worst': max(px.values(), default=0)}
    d['same'] = d['clock'] <= CLOCK and d['camera'] <= CAM and not (d['gone'] or d['came'] or d['moved'])
    return d


def runs_of(ix):
    """[3, 4, 5, 9] as '3-5, 9'"""
    out = []
    for i in ix:
        if out and out[-1][1] == i - 1: out[-1][1] = i
        else: out.append([i, i])
    return ', '.join('%d' % a if a == b else '%d-%d' % (a, b) for a, b in out[:6]) + (' and %d more stretches' % (len(out) - 6) if len(out) > 6 else '')


def told_apart(page, D, R, a='this branch', b='origin/main'):
    """which frames differ, at what moment of the page, and what moved: each symbol by its id and its name on the map, and by how many pixels"""
    bt = C.battle(page); U = {u['id']: u for u in bt['units']}; T = {t['id']: U.get(t['unit'], {}) for t in bt['tracks']}
    name = lambda k: '%s (%s)' % (k, T.get(k, {}).get('label') or T.get(k, {}).get('name') or '?')
    ix = [i for i, d in enumerate(D) if not d['same']]; says = []
    says.append('frames %s, %.1f to %.1f s into the page, its clock at %s' % (runs_of(ix), ix[0] * C.STEP / 1000, ix[-1] * C.STEP / 1000, ' to '.join(dict.fromkeys(str(R[i].get('clock') or round(R[i]['t'] or 0, 3)) for i in (ix[0], ix[-1])))))
    mv = {}
    for i in ix:
        for k, v in D[i]['moved'].items(): mv[k] = max(mv.get(k, 0), v)
    if mv: says.append('moved: ' + ', '.join('%s by %.0f px' % (name(k), v) for k, v in sorted(mv.items(), key=lambda q: -q[1])[:6]) + (' and %d more symbols' % (len(mv) - 6) if len(mv) > 6 else ''))
    for key, words in (('came', 'only in ' + a), ('gone', 'only in ' + b)):
        ids = sorted({k for i in ix for k in D[i][key]})
        if ids: says.append('%s: %s' % (words, ', '.join('%s (%d frames)' % (name(k), sum(1 for i in ix if k in D[i][key])) for k in ids[:6])))
    cam = max(D[i]['camera'] for i in ix); clk = max(D[i]['clock'] for i in ix)
    if cam > CAM: says.append('the camera by up to %.6f (degrees or zoom)' % cam)
    if clk > CLOCK: says.append('the clock by up to %.6f %ss' % (clk, bt['time']['unit']))
    return '; '.join(says)


def main_copy():
    """origin/main's pages in a folder of their own"""
    other = tempfile.mkdtemp(prefix='wm-main-')
    subprocess.run('git archive origin/main app chapters playbacks courses index.html | tar -x -C %s' % other, shell=True, cwd=C.ROOT, check=True)
    return other


def drawn_frames(br, root, page, w, h, tail, n=1200):
    pg, errs = C.open_stepped(br, page, w, h, tail, root=root, drawn=False)   # Gettysburg and Trenton show no symbol until play is pressed
    pg.evaluate("document.getElementById('play').click()") if not pg.evaluate('!!__wm.views()') else pg.evaluate("__wm.viewGo(0,'play')")
    for _ in range(n): C.tick(pg); pg.evaluate('REC()')
    R = pg.evaluate('window.R'); pg.close(); return R


def jobs(): return [(p, '') for p in pages()] + [('greene-lead-up-1780', C.CH)]


def frames(br, rep, sizes=((1440, 900),)):
    """every drawn frame of every page alone (and the lead-up from the chapter) against origin/main's: each symbol's place, the camera and the clock"""
    if not C.git('diff', '--name-only', 'origin/main', '--', 'app').strip():
        rep.note('frames: app/ is as on origin/main, so every page draws as main draws it (byte for byte: check_preview.py); not played'); return
    other = main_copy()
    for p, tail in jobs():
        for w, h in sizes:
            once = ''
            for _ in range(2):   # a change to the player draws the same difference every time; what comes once and not again is the machine's, and is noted
                A = drawn_frames(br, C.ROOT, p, w, h, tail); Z = drawn_frames(br, other, p, w, h, tail); D = [differs(x, y) for x, y in zip(A, Z)]; d = sum(1 for q in D if not q['same'])
                says = 'frames: %s%s at %dx%d: %d of %d frames differ from origin/main%s' % (p, ' (chapter)' if tail else '', w, h, d, len(A), ': ' + told_apart(p, D, A) if d else '')
                if d <= FEW and len(A) == len(Z): break
                once = once or says
            else: rep.fail(says); continue
            if once: rep.note('%s; drawn again, no frame differs' % once)
    shutil.rmtree(other, ignore_errors=True)


def frames_main(br, rep, only=None, times=1):
    """origin/main's pages against themselves, `times` pairs of runs each: how much two runs of the same code differ on this machine. Reported, never failed;
    PX, CAM, CLOCK and FEW are set from it."""
    other = main_copy()
    for p, tail in jobs():
        if only and p not in only: continue
        first = None
        for k in range(times + 1):
            R = drawn_frames(br, other, p, 1440, 900, tail)
            if first is None: first = R; continue
            D = [differs(x, y) for x, y in zip(first, R)]; d = sum(1 for q in D if not q['same'])
            print('main against main, %s%s, run %d: %d of %d frames differ; at most: a symbol %.2f px, the camera %.7f, the clock %.7f%s' % (
                p, ' (chapter)' if tail else '', k + 1, d, len(D), max(q['worst'] for q in D), max(q['camera'] for q in D), max(q['clock'] for q in D), ('\n      ' + told_apart(p, D, R, 'run %d' % (k + 1), 'run 1')) if d else ''), flush=True)
    shutil.rmtree(other, ignore_errors=True)


def full(br, rep, argv):
    for p in pages(): fonts(br, rep, 'playbacks/%s/' % p)
    for path in PLAIN_PAGES: fonts(br, rep, path, zilla=False)
    C.part(rep, 'all_options')
    C.part(rep, 'all_small_screens')
    C.part(rep, 'all_map_room')


if __name__ == '__main__':
    a = sys.argv[1:]; tier = a[a.index('--tier') + 1] if '--tier' in a else 'quick'
    only = a[a.index('--pages') + 1].split(',') if '--pages' in a else []
    rep = C.Report('standard (%s)' % tier); formats(rep); br = C.Browser()
    try:
        if '--frames' in a: frames(br, rep)
        elif '--frames-main' in a: frames_main(br, rep, only, int(a[a.index('--frames-main') + 1]))
        else:
            quick(br, rep, only)
            if tier == 'full': full(br, rep, a)
    finally: br.close()
    sys.exit(0 if rep.show() else 1)
