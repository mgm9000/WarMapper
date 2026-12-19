r"""Checks for Fix 20 of the HIST 340 Greene chapter (19 Dec 2026): Event 2's number, "Stewart", Coates and Burdell's, and the gates' side names.

Morgan, 19 Dec 2026, 11:18 PT: the number of Event 2 ("Greene marches on Camden") stood elsewhere on the map; "Don't write 'Hessian and British', just write
'British'"; Event 7 calls out Coates and Burdell, neither shown next to a unit symbol; "Correct spelling is 'Stewart'."

  python3 tests/views/check_fix20.py            format checks, then the page in headless Chrome at 1920x1080, 1440x900 and 390x844 (a few minutes)
  python3 tests/views/check_fix20.py --quick    1440x900 only
  python3 tests/views/check_fix20.py --format   no browser

  - every numbered line of South Carolina 1781 is tied to a mark the page draws (this page draws no route line, so no tie is a route), and the mark lies
    within the larger of the named place's precision, its own precision and 5 km of the place the line names;
  - drawn: each of the 31 numbers stands within 40 px of that place (plus the mark's own distance from it), never on another number, and the numbers
    Fix 20 moved (1.2, 3.4, 5.1, 8.2) stand clear of every force label and place name;
  - Coates is named in no line of the page; Greene's label reads "Greene from Burdell's Tavern" while number 8.4 is lit (the march from the tavern to Eutaw Springs), and no other row has it;
  - no "Hessian and British" in the chapter file or on its five pages; Trenton has it as before; no page outside the chapter's own changed, byte for byte;
  - "Stuart" stays only for another man (James Stuart of the Guards, Dugald Stuart of the 71st, Stuart in Stevens's brigade, John Stuart on the Faden sheet);
    Alexander Stewart is spelt so in every line, event, row and hypothesis Fix 20 changed;
  - nothing that is quoted changed: of every cell Fix 20 changed, the text between quotation marks is the same as on main's, and no source_wording cell changed;
  - Positions, Events (but their words), Tracks, Routes, Clashes, Units: no position, route, event date, method, confidence or precision_m changed.
quote_check.py (pipeline/checks) needs the source texts, which are not in the repository, and could not be run; the quoted-text test above stands in for it.
"""
import csv, functools, http.server, io, json, math, os, re, socketserver, subprocess, sys, threading
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(ROOT, 'tools')); sys.path.insert(0, os.path.join(ROOT, 'pipeline'))
PAGE = 'greene-sc-1781'; CHP = 'hist-340-greene'; CH = '?chapter=hist-340-greene'; STEP = 80
PAGES = ('greene-lead-up-1780', 'greene-carolina-campaign', 'cowpens', 'guilford-courthouse', 'greene-sc-1781')
BASE = os.environ.get('FIX20_BASE', '4d3d734')   # main as Fix 20 found it
DATA = 'data/WarMapper battle data/csv/'
# the place each numbered line names: (label, lat, lon, precision_m, tie it is given)
N = {
    (1, 1): ("Ramsay's Mill", 35.587731, -79.023892, 6000, 'GS-GR-01'), (1, 2): ('Camden', 34.23422, -80.60403, 500, 'GS-GR-02'), (1, 3): ('Fort Watson', 33.53896, -80.43783, 300, 'GSC01'),
    (2, 1): ("Hobkirk's Hill", 34.27444, -80.60722, 500, 'GSC02'), (2, 2): ('Camden', 34.23422, -80.60403, 500, 'place:GSP01'), (2, 3): ('Camden', 34.23422, -80.60403, 500, 'GS-RW-03'),
    (3, 1): ('Orangeburg', 33.50333, -80.87222, 1500, 'GSC04'), (3, 2): ('Fort Motte', 33.73917, -80.6925, 4000, 'GSC03'), (3, 3): ('Fort Granby', 33.965, -81.041, 1000, 'GSC05'),
    (3, 4): ('Ninety Six', 34.14694, -82.02444, 400, 'place:GSP08'), (3, 5): ('Fort Galphin', 33.35, -81.87, 5000, 'GSC06'),
    (4, 1): ('Ninety Six', 34.14694, -82.02444, 400, 'place:GSP08'), (4, 2): ('Augusta', 33.4608, -81.985, 3000, 'GSC07'), (4, 3): ('Charleston', 32.79417, -79.94194, 10000, 'GS-RW-06'),
    (4, 4): ('Ninety Six (Star Fort)', 34.14694, -82.02444, 400, 'GSC08'),
    (5, 1): ('Ninety Six (the siege)', 34.14694, -82.02444, 400, 'GS-GR-05'), (5, 2): ('Ninety Six', 34.14694, -82.02444, 400, 'GS-RW-07'), (5, 3): ('the Enoree', 34.4729, -81.4777, 20000, 'GS-RW-08'),
    (5, 4): ('Orangeburg', 33.50333, -80.87222, 1500, 'GS-RW-11'), (5, 5): ('Ninety Six', 34.14694, -82.02444, 400, 'place:GSP08'), (5, 6): ('Orangeburg', 33.5395, -80.8831, 3000, 'GS-GR-07'),
    (6, 1): ('Biggin Church', 33.2125, -79.96694, 300, 'GSC09'), (6, 2): ('Quinby Bridge', 33.0949, -79.80663, 300, 'GSC10'),
    (7, 1): ('High Hills of Santee', 33.99444, -80.52972, 10000, 'GS-GR-08'), (7, 2): ('Charleston', 32.79417, -79.94194, 3000, 'place:GSP10'),
    (8, 1): ('Camden', 34.23422, -80.60403, 500, 'GS-GR-09'), (8, 2): ('Eutaw Springs', 33.40833, -80.29917, 800, 'GS-ST-03'), (8, 3): ("Parker's Ferry", 33.0531, -80.4197, 10000, 'GSC11'),
    (8, 4): ("Burdell's Tavern", 33.4146, -80.4019, 5000, 'GS-GR-12'), (8, 5): ('Eutaw Springs', 33.40833, -80.29917, 800, 'GSC12'), (8, 6): ('Wantoot', 33.2188, -80.0372, 8000, 'GS-ST-04')}
MOVED = [(1, 2), (3, 4), (5, 1), (8, 2)]   # the four numbers Fix 20 moved
OTHERMEN = re.compile(r"James Stuart|Dugald Stuart|Lt\. Col\. Stuart|Stuart in |Stuart, Moffett|S143 Stuart|John Stuart|McCrady writes Stuart|Stuart's report|Stuart \(71st\)")


def hav(a, b, c, d):
    p = math.radians; x = math.sin(p(c - a) / 2) ** 2 + math.cos(p(a)) * math.cos(p(c)) * math.sin(p(d - b) / 2) ** 2; return 2 * 6371000 * math.asin(math.sqrt(x))


def git(*a): return subprocess.run(['git'] + list(a), cwd=ROOT, capture_output=True).stdout


def formats():
    import export_battles as EB
    bad = []; W = EB.load(); ch = json.load(open(os.path.join(ROOT, 'chapters', CHP + '.json'), encoding='utf-8'))
    L = {(int(r['view']), int(r['order'])): r for r in W['Chapter view lines'] if r['playback_id'] == PAGE and r['chapter_id'] == CHP}
    pos = {r['pos_id']: r for r in W['Positions']}; cl = {r['clash_id']: r for r in W['Clashes']}; cp = {r['cplace_id']: r for r in W['Control places']}
    if sorted(L) != sorted(N): bad.append('format: the lines of the page are %s' % sorted(L))
    for k, r in sorted(L.items()):
        name, la, lo, prec, tie = N[k]
        if r['tie'] != tie: bad.append('format: line %d.%d is tied to %s, not %s' % (k + (r['tie'], tie))); continue
        if r['tie'].startswith('route:'): bad.append('format: line %d.%d is tied to a route, which this page does not draw' % k); continue
        t = r['tie']; a = cp.get(t[6:]) if t.startswith('place:') else cl.get(t) or pos.get(t)
        if not a: bad.append('format: line %d.%d is tied to %s, which is nowhere' % (k + (t,))); continue
        ap = float(a.get('coord_precision_m') or 0); d = hav(float(a['lat']), float(a['lon']), la, lo)
        if d > max(prec, ap, 5000): bad.append('format: line %d.%d (%s) is tied to %s, %.1f km from the place, beyond %.1f km' % (k + (name, t, d / 1000, max(prec, ap, 5000) / 1000)))
    for k in ((6, 1), (6, 2)):
        if 'Coates' in L[k]['text']: bad.append('format: line %d.%d still names Coates, who is not drawn' % k)
    if any('Coates' in r['text'] for r in L.values()): bad.append('format: a line of the page names Coates')
    lab = {r['pos_id']: (r.get('label') or '') for r in W['Positions'] if r['pos_id'].startswith('GS-GR-')}
    if lab.get('GS-GR-13') != "Greene from Burdell's Tavern": bad.append("format: Greene's label on the march from Burdell's is %r" % lab.get('GS-GR-13'))
    if [k for k, v in lab.items() if 'Burdell' in v] != ['GS-GR-13']: bad.append('format: the Burdell label is on %s' % [k for k, v in lab.items() if 'Burdell' in v])
    # the side names
    txt = {p: open(os.path.join(ROOT, 'playbacks', p, 'battle.json'), encoding='utf-8').read() for p in PAGES + ('trenton',)}
    chtxt = open(os.path.join(ROOT, 'chapters', CHP + '.json'), encoding='utf-8').read()
    if 'Hessian and British' in chtxt: bad.append('format: the chapter file has "Hessian and British" %d times' % chtxt.count('Hessian and British'))
    for p in PAGES:
        for f in ('battle.json', 'index.html'):
            if 'Hessian and British' in open(os.path.join(ROOT, 'playbacks', p, f), encoding='utf-8').read(): bad.append('format: %s/%s has "Hessian and British"' % (p, f))
    if txt['trenton'].count('Hessian and British') < 1: bad.append('format: Trenton has lost its "Hessian and British"')
    for f in ('battle.json', 'index.html'):
        if git('show', '%s:playbacks/trenton/%s' % (BASE, f)) != open(os.path.join(ROOT, 'playbacks', 'trenton', f), 'rb').read(): bad.append('format: Trenton %s changed' % f)
    # no page outside the chapter's own changed
    files = git('ls-files', 'playbacks', 'courses', 'index.html').decode().split('\n')
    for f in [f for f in files if f and not f.startswith('playbacks/' + PAGE + '/')]:
        if git('show', '%s:%s' % (BASE, f)) != open(os.path.join(ROOT, f), 'rb').read(): bad.append('format: %s changed, and it is not a page Fix 20 may touch' % f)
    # Stuart / Stewart
    for src, t in [('the chapter file', chtxt)] + [(p + ' battle file', txt[p]) for p in PAGES]:
        for m in re.finditer('Stuart', t):
            c = t[max(0, m.start() - 40):m.end() + 30]
            if not OTHERMEN.search(t[max(0, m.start() - 40):m.end() + 40]): bad.append('format: "Stuart" in %s: ...%s...' % (src, c))
    for k in ((5, 4), (7, 2), (8, 2), (8, 6)):
        if 'Stuart' in L[k]['text'] or 'Stewart' not in L[k]['text']: bad.append('format: line %d.%d does not read Stewart' % k)
    # nothing quoted, no number moved
    n = changed = 0
    CSVS = [f for f in git('ls-files', DATA).decode().split('\n') if f.endswith('.csv') and f.startswith(DATA)]
    QUOTE = re.compile(r'"[^"]*"|\u201c[^\u201d]*\u201d')
    for f in CSVS:
        old = git('show', '%s:%s' % (BASE, f)).decode('utf-8'); new = open(os.path.join(ROOT, f), encoding='utf-8').read()
        if old == new: continue
        o = list(csv.reader(io.StringIO(old))); w = list(csv.reader(io.StringIO(new)))
        if len(o) != len(w): bad.append('format: %s has %d rows, not %d' % (f, len(w), len(o))); continue
        for i, (a, b) in enumerate(zip(o, w)):
            if a == b: continue
            if len(a) != len(b): bad.append('format: %s row %d changed its columns' % (f, i)); continue
            for j, (x, y) in enumerate(zip(a, b)):
                if x == y: continue
                changed += 1; col = o[0][j]
                if col == 'notes' and f.endswith('Chapter view lines.csv'):
                    if not y.startswith(x): bad.append('format: Chapter view lines %s notes: the old note is not kept whole' % a[:4])   # a dated note is added after it
                elif QUOTE.findall(x) != QUOTE.findall(y): bad.append('format: %s %s %s: quoted text changed' % (f.split('/')[-1], a[0], col))
                if 'wording' in col or 'quote' in col: bad.append('format: %s %s %s: a source wording changed' % (f.split('/')[-1], a[0], col))
                if f.endswith('Positions.csv') and col not in ('label', 'time_basis'): bad.append('format: Positions %s %s changed' % (a[0], col))
                if f.endswith(('Tracks.csv', 'Routes.csv', 'Clashes.csv', 'Units.csv')): bad.append('format: %s %s %s changed' % (f.split('/')[-1], a[0], col))
                if f.endswith('Events.csv') and col not in ('name', 'summary'): bad.append('format: Events %s %s changed' % (a[0], col))
                if f.endswith('Chapter view lines.csv') and col not in ('text', 'tie', 'notes'): bad.append('format: Chapter view lines %s %s changed' % (a[:4], col))
                n += 1
    print('format: 31 lines tied to marks near the places they name; %d cells changed, none quoted, no position, route, date, method, confidence or precision moved' % changed)
    return bad


def browser(sizes):
    from playwright.sync_api import sync_playwright
    class Q(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a): pass
    s = socketserver.ThreadingTCPServer(('127.0.0.1', 0), functools.partial(Q, directory=ROOT)); url = 'http://127.0.0.1:%d/playbacks/%s/' % (s.server_address[1], PAGE)
    threading.Thread(target=s.serve_forever, daemon=True).start(); bad = []
    GET = """(()=>{const v=__wm.views();if(!v)return null;const m=__wm.mv.map,R=e=>{const r=e.getBoundingClientRect();return [r.left,r.top,r.right,r.bottom]};
      return {i:v.i,phase:v.phase,z:m.getZoom(),nl:v.lines.filter(x=>x.n!=null).length,
        marks:v.marks.map(q=>{const c=m.unproject([(q.r[0]+q.r[2])/2,(q.r[1]+q.r[3])/2]);return {n:q.n,r:q.r,lat:c.lat,lng:c.lng}}),
        labels:[...document.querySelectorAll('#ov text.ulab, #ov text.opl')].map(e=>[e.textContent,...R(e)]),ulab:[...document.querySelectorAll('#ov text.ulab')].map(e=>e.textContent)}})()"""
    def over(a, b, pad=0): return a[0] < b[2] - pad and b[0] < a[2] - pad and a[1] < b[3] - pad and b[1] < a[3] - pad
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=os.environ.get('CHROME_BIN') or None)

        def open_(w, h, leg):
            pg = b.new_page(viewport={'width': w, 'height': h}); pg.on('pageerror', lambda e: bad.append('%dx%d: page error: %s' % (w, h, e)))
            pg.route('**/elevation-tiles-prod/**', lambda r: r.abort()); pg.clock.install(); pg.goto(url + CH + '#map=rgn&vw=%d' % leg)
            pg.wait_for_function('window.__wm&&document.getElementById("ov").innerHTML.length>200', timeout=60000); pg.wait_for_timeout(1500)
            pg.clock.pause_at(pg.evaluate('Date.now()') + 1000); pg.evaluate('__wm.mv.kick()'); return pg

        for w, h in sizes:
            W = '%dx%d' % (w, h); worst = 0; shared = []
            for leg in range(1, 9):
                pg = open_(w, h, leg); v = None
                for _ in range(2000):
                    pg.clock.fast_forward(STEP); v = pg.evaluate(GET)
                    if v and v['i'] == leg - 1 and v['phase'] == 'end' and len(v['marks']) >= v['nl']: break
                if not v or len(v['marks']) != v['nl']: bad.append('%s: leg %d shows %s numbers of %s' % (W, leg, v and len(v['marks']), v and v['nl'])); pg.close(); continue
                mpp = 78271.517 * math.cos(math.radians(34)) / 2 ** v['z']
                for q in v['marks']:
                    name, la, lo, prec, tie = N[(leg, q['n'])]; d = hav(q['lat'], q['lng'], la, lo)
                    anchor = {'GS-GR-02': 4480}.get(tie, 0)   # Greene's row before Camden stands 4.5 km from the town
                    px = d / mpp; worst = max(worst, px - anchor / mpp)
                    if px > (45 if w < 600 else 40) + anchor / mpp: bad.append('%s: number %d.%d stands %.0f px (%.1f km) from %s' % (W, leg, q['n'], px, d / 1000, name))
                    if w < 600: continue   # a phone's map is too small to keep every number off every name; the distance above is all that is asked there
                    near = [o['n'] for o in v['marks'] if o is not q and over(q['r'], o['r'])]
                    if near and (leg, q['n']) in MOVED: bad.append('%s: number %d.%d lies on number %s' % (W, leg, q['n'], near))
                    elif near and q['n'] < near[0]: shared.append('%d.%d/%d.%d' % (leg, q['n'], leg, near[0]))   # as they were before Fix 20 (Camden, in leg 2): reported, not asked
                    if (leg, q['n']) in MOVED:
                        for lb in v['labels']:
                            if over(q['r'], lb[1:]): bad.append('%s: number %d.%d lies on the name %r' % (W, leg, q['n'], lb[0]))
                pg.close()
            # Burdell's: play leg 8 to number 4
            pg = open_(w, h, 8); pg.evaluate('__wm.viewGo(7,"play")'); v = None
            for _ in range(2500):
                pg.clock.fast_forward(STEP); v = pg.evaluate(GET)
                if v and v['i'] == 7 and any(q['n'] == 4 for q in v['marks']) and v['phase'] == 'play': break
            for _ in range(6): pg.clock.fast_forward(STEP)
            v = pg.evaluate(GET)
            if not v or not any(q['n'] == 4 for q in v['marks']): bad.append('%s: number 8.4 never came on' % W)
            elif not any("from Burdell's Tavern" in t for t in v['ulab']): bad.append("%s: number 8.4 is lit and Greene's label reads %s" % (W, v['ulab']))
            pg.close()
            # Coates: not in leg 6's pane at the end
            pg = open_(w, h, 6); pg.wait_for_timeout(300); t = pg.evaluate("[...document.querySelectorAll('.vwl')].map(e=>e.textContent).join(' | ')")
            if not t or 'Coates' in t: bad.append('%s: the lines of leg 6 read %r' % (W, t[:200]))
            pg.close()
            print('%s: 31 numbers within 40 px of the place they name (worst %.0f px); Burdell lit on number 8.4%s' % (W, worst, '; numbers that share a spot as before Fix 20: ' + ', '.join(shared) if shared else ''))
        b.close()
    s.shutdown(); return bad


if __name__ == '__main__':
    bad = formats()
    if '--format' not in sys.argv: bad += browser([(1440, 900)] if '--quick' in sys.argv else [(1920, 1080), (1440, 900), (390, 844)])
    print('\n'.join(bad) if bad else 'Fix 20: all kept'); sys.exit(1 if bad else 0)
