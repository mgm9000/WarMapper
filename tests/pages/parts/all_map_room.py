r"""[A part of tests/pages/standard.py (21 Dec 2026, the check diet): until then tests/views/check_fix21c.py. Its comparisons with "main as the fix found it"
are cut (tests/pages/data_guard.py and tests/preview/check_preview.py ask that of every branch against origin/main); its rules are kept.]

Checks for Fix 21c (19 Dec 2026): the map fills its room when a page opens, and the box on the left covers no more of it with the text hidden.

Morgan, 19 Dec 2026: the left box keeps its old width with the text hidden, and the camera is aimed clear of it (D-376). Found on the way: since every page
opens with the text hidden (pull request 220) every map was drawn at the size it has with the text shown, with a blank strip beside it (under it on a phone),
and the cameras were aimed for the full size, so the ground stood too far left, under the box.

  python3 tests/pages/parts/all_map_room.py            every page, then the chapter's boxes (about 20 minutes)
  python3 tests/pages/parts/all_map_room.py --quick    the chapter's five pages only

  - every page, at 1440x900, 1024x768, 390x844 and 844x390: the map's canvas is the size of its room when the page has opened;
  - every page without the chapter, 1440x900, for a reader who chose to keep the text shown: what is drawn is main's, letter for letter (0ad4b00);
  - the chapter's pages with a box, at 1280x720, 1440x900 and 1920x1080, every view (or the battle's opening, middle and end): the box is as wide with the
    text hidden as with it shown; with the text hidden no force, clash or number lies under it; hiding and showing the text brings the same picture back;
    (a town's mark may lie there where the view's own ground, its fit, leaves the town out: Ninety Six and Augusta on the last views of South Carolina 1781);
  - a map the reader has moved stays where it was put when the text is shown; the text shown while the camera is on its way: it arrives at the right place.
"""
import functools, http.server, os, shutil, socketserver, subprocess, sys, tempfile, threading
import os, sys; sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))); import fonts_ready  # noqa: E402,F401  every page opened here waits for its fonts
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE))); sys.path.insert(0, os.path.join(ROOT, 'tools'))
CH = '?chapter=hist-340-greene'; PAGES = ('greene-lead-up-1780', 'cowpens', 'greene-carolina-campaign', 'guilford-courthouse', 'greene-sc-1781'); BASE = '0ad4b00'
SIZE = "(()=>{const m=document.getElementById('map'),c=document.querySelector('.maplibregl-canvas');return [m.clientWidth,m.clientHeight,c.clientWidth,c.clientHeight]})()"
CAM = "(()=>{const m=__wm.mv.map,c=m.getCenter(),b=document.getElementById('vwbox');return {x:c.lng,y:c.lat,z:m.getZoom(),box:b&&!b.hidden?b.offsetWidth:0}})()"
UNDER = "(()=>{const v=__wm.views();if(!v||!v.box)return [];const b=v.box,o=(r)=>r[0]<b[2]-1&&r[2]>b[0]+1&&r[1]<b[3]-1&&r[3]>b[1]+1;return v.hits.filter(h=>!/^P:/.test(h.id)&&o(h.r)).map(h=>h.id).concat([...document.querySelectorAll('g.vwmk')].filter(g=>{const r=g.getBoundingClientRect(),w=document.querySelector('.mapwrap').getBoundingClientRect();return o([r.left-w.left,r.top-w.top,r.right-w.left,r.bottom-w.top])}).map(g=>'number '+g.textContent))})()"
TOG = "document.getElementById('bpane').click()"


def near(a, b): return abs(a['z'] - b['z']) < 0.002 and abs(a['x'] - b['x']) * 512 * 2 ** a['z'] / 360 < 1.5 and abs(a['y'] - b['y']) * 512 * 2 ** a['z'] / 360 < 1.5


def main():
    from playwright.sync_api import sync_playwright
    import build
    quick = '--quick' in sys.argv; bad = []; notes = []

    class Q(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a): pass

    def serve(d):
        s = socketserver.ThreadingTCPServer(('127.0.0.1', 0), functools.partial(Q, directory=d)); s.daemon_threads = True; threading.Thread(target=s.serve_forever, daemon=True).start()
        return 'http://127.0.0.1:%d/playbacks/' % s.server_address[1]
    only = sys.argv[sys.argv.index('--pages') + 1].split(',') if '--pages' in sys.argv else None; mine = [p for p in PAGES if not only or p in only]
    NEW = serve(ROOT); jobs = [(p, CH) for p in mine] + ([] if quick else [(p, '') for p in sorted(build.BATTLES) if not only or p in only])
    with sync_playwright() as pw:
        br = pw.chromium.launch(executable_path=os.environ.get('CHROME_BIN') or None)

        def open_(base, page, tail, w, h, keep=False, still=False):
            pg = br.new_page(viewport={'width': w, 'height': h}); pg.on('pageerror', lambda e: bad.append('%s%s %dx%d: page error: %s' % (page, tail, w, h, e)))
            pg.route('**/*', lambda r: r.continue_() if '127.0.0.1' in r.request.url or r.request.url[:5] in ('data:', 'blob:') else r.abort())
            if keep: pg.add_init_script("Storage.prototype.getItem=(g=>function(k){return /\\.pane$/.test(k)?'1':g.call(this,k)})(Storage.prototype.getItem)")
            if still: pg.clock.install(time=1797700000000)
            pg.goto(base + page + '/' + tail); pg.wait_for_function('window.__wm&&__wm.mv&&document.getElementById("panel").innerHTML.length>50', timeout=60000); pg.wait_for_timeout(700)
            if still: pg.clock.pause_at(1797700060000); pg.clock.run_for(400); pg.evaluate('__wm.mv.kick()'); pg.clock.run_for(200)
            return pg
        for page, tail in jobs:
            W = page + (' (chapter)' if tail else '')
            for w, h in ((1440, 900), (1024, 768), (390, 844), (844, 390)):
                pg = open_(NEW, page, tail, w, h); s = pg.evaluate(SIZE); pg.close()
                if s[:2] != s[2:]: bad.append('%s %dx%d: the map has %dx%d px and is drawn at %dx%d' % ((W, w, h) + tuple(s)))
            # 21 Dec 2026 (the check diet): "drawn as main 0ad4b00 drew it, with the text shown" is cut: a snapshot of Fix 21c's day
            print('  %s: looked at' % W, flush=True)
        boxes = 0
        for page in mine:
            for w, h in ((1280, 720), (1440, 900), (1920, 1080)):
                pg = open_(NEW, page, CH, w, h); n = pg.evaluate('(()=>{const v=__wm.views&&__wm.views();return v?v.n:0})()'); W = '%s %dx%d' % (page, w, h)
                if not n:
                    pg.wait_for_timeout(1500)
                    a = pg.evaluate(CAM); pg.evaluate(TOG); pg.wait_for_timeout(900); b = pg.evaluate(CAM); pg.evaluate(TOG); pg.wait_for_timeout(900); c = pg.evaluate(CAM)
                    if a['box']:
                        boxes += 1
                        if abs(a['box'] - b['box']) > 1: bad.append('%s: the box is %d px wide with the text hidden, %d with it shown' % (W, a['box'], b['box']))
                        if not near(a, c): bad.append('%s: hiding the text again does not bring the opening back' % W)
                    pg.close(); continue
                for i in range(n):
                    pg.evaluate("__wm.viewGo(%d,'complete')" % i); pg.wait_for_timeout(3400); a = pg.evaluate(CAM); u = pg.evaluate(UNDER); boxes += 1
                    if u: bad.append('%s view %d: under the box: %s' % (W, i + 1, u))
                    if not pg.evaluate("document.querySelector('.stage').classList.contains('nopane')"): bad.append('%s view %d: the text is shown' % (W, i + 1)); continue
                    pg.evaluate(TOG); pg.wait_for_timeout(700); b = pg.evaluate(CAM); ub = pg.evaluate(UNDER); pg.evaluate(TOG); pg.wait_for_timeout(700); c = pg.evaluate(CAM)
                    if abs(a['box'] - b['box']) > 1: bad.append('%s view %d: the box is %d px wide with the text hidden, %d with it shown' % (W, i + 1, a['box'], b['box']))
                    if ub: notes.append('%s view %d, the text shown: under the box: %s' % (W, i + 1, ub))
                    if not near(a, c): bad.append('%s view %d: hiding the text again does not bring the picture back' % (W, i + 1))
                if w == 1440:
                    pg.mouse.move(900, 700); pg.mouse.down(); pg.mouse.move(860, 690, steps=4); pg.mouse.move(820, 680, steps=4); pg.mouse.up(); pg.wait_for_timeout(900)
                    a = pg.evaluate(CAM); pg.evaluate(TOG); pg.wait_for_timeout(700); b = pg.evaluate(CAM)
                    if near(a, c): bad.append('%s: the map did not move with the mouse (the check itself)' % W)
                    if not near(a, b): bad.append('%s: a map the reader moved was moved back when the text was shown' % W)
                    pg.evaluate("__wm.viewGo(0,'complete')"); pg.wait_for_timeout(3400); good = pg.evaluate(CAM); pg.evaluate("__wm.viewGo(1,'complete')"); pg.wait_for_timeout(3400)
                    pg.evaluate(TOG); pg.wait_for_timeout(700); pg.evaluate("__wm.viewGo(0,'complete')"); pg.wait_for_timeout(500); pg.evaluate(TOG); pg.wait_for_timeout(3600)
                    if not near(good, pg.evaluate(CAM)): bad.append('%s: the text shown while the camera moves: it does not arrive where it should' % W)
                pg.close()
            print('  %s: its boxes looked at' % page, flush=True)
        br.close()
    if mine and not boxes: bad.append('no box was looked at')
    for x in notes: print('    ' + x)
    for x in bad: print('    FAIL ' + x)
    print('Fix 21c: %s (%d page openings at four sizes, %d boxes)' % ('all checks kept' if not bad else '%d problem(s)' % len(bad), len(jobs), boxes)); return 1 if bad else 0


if __name__ == '__main__': sys.exit(main())
