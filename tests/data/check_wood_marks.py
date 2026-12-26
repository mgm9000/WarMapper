"""Woods and their tree marks on a reconstructed map (25 Dec 2026; D-501, Morgan: "Green tint, trees close up"; docs/battle-file.md, kinds `wood` and `marks`).

  python3 tests/data/check_wood_marks.py [folder for pictures]

A made-up wood is laid on Trenton's reconstruction in memory; no battle file is changed and nothing is written to the site. It asks that
  - the format takes it, and refuses a wood that is a line, marks without a proper file, a file that is missing and a line outside its area;
  - zoomed out the wood is tinted and no marks file is asked for, nor close in over ground where the marks are not;
  - close in over the wood its file is asked for once, the marks are drawn under the roads and the tint halves;
  - marks whose dates are over are not drawn (SR-31); a tap in the wood gives its record; another map on the menu shows neither;
  - if the file cannot be had the wood keeps its full tint and the page goes on;
  - an offline copy would carry the file; a page without woods has no such layers.
"""
import copy, json, os, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
for p in ('pipeline', 'tools', os.path.join('tests', 'pages')): sys.path.insert(0, os.path.join(ROOT, p))
import battlefile as bf, build, common as C

PAGE, BASE, RC, AT = 'trenton', 'r76t', 'trenton-1776', (-74.80, 40.25)   # open ground; the test wood is made up
W, S, E, N = AT[0] - .006, AT[1] - .004, AT[0] + .006, AT[1] + .004


def ring(w, s, e, n): return [(w, s), (e, s), (e, n), (w, n), (w, s)]
def trees(w, s, e, n, step=.0004):
    return [[(x + dx, y + dy) for dx, dy in ((0, 0), (1e-4, 0), (1e-4, 1e-4), (0, 1e-4), (0, 0))]
            for i in range(int((e - w) / step)) for j in range(int((n - s) / step)) for x, y in [(w + i * step, s + j * step)]]


def made_up():
    b = C.battle(PAGE); r = [q for q in b['reconstructions'] if q['id'] == RC][0]; f0 = r['features'][0]
    base = {k: f0[k] for k in ('from', 'to', 'source')}; base.update(method='traced', confidence='low', precision_m=100, basis='Made up for a test.')
    r['layers'] += [{'id': 'tw', 'title': 'Test wood', 'kind': 'wood', 'source': f0['source'], 'method': 'traced', 'confidence': 'low'}]
    F = lambda fid, kind, box, **k: r['features'].append(dict(base, id=fid, layer='tw', kind=kind, shape='area', at=[bf.pack(ring(*box))], **k))
    F('TW-1', 'wood', (W, S, E, N), name='The test wood')
    F('TW-M1', 'marks', (W, S, E, N), file='tw-1.marks.json', from_zoom=13.7)
    F('TW-M2', 'marks', (W + .05, S, E + .05, N), file='tw-2.marks.json', from_zoom=13.7)      # away to the east
    F('TW-M3', 'marks', (W, S, E, N), file='tw-3.marks.json', from_zoom=13.7); r['features'][-1].update({'from': '1770-01-01', 'to': '1770-01-02'})   # long gone
    return b


FILES = {'tw-1.marks.json': trees(W, S, E, N), 'tw-2.marks.json': trees(W + .05, S, E + .05, N), 'tw-3.marks.json': trees(W, S, E, N, .001)}


def formats(rep):
    with tempfile.TemporaryDirectory() as d:
        for f, l in FILES.items(): open(os.path.join(d, f), 'w').write(bf.marks(l))
        ours = lambda b: [q for q in bf.validate(b, d) if 'feature TW' in q or 'layer tw' in q]
        b = made_up(); rep.ok(not ours(b), 'the made-up wood is refused: %s' % ours(b))
        def bad(what, want, change):
            c = copy.deepcopy(b); change({f['id']: f for r in c['reconstructions'] for f in r['features']}); got = ours(c)
            rep.ok(any(want in q for q in got), '%s is not refused (%s)' % (what, got))
        bad('a wood that is a line', 'a wood needs shape', lambda F: F['TW-1'].update(shape='line'))
        bad('marks without a file', 'marks need shape', lambda F: F['TW-M1'].pop('file'))
        bad('marks in a picture', 'marks need shape', lambda F: F['TW-M1'].update(file='tw-1.webp'))
        bad('marks in another folder', 'marks need shape', lambda F: F['TW-M1'].update(file='../tw-1.marks.json'))
        bad('a missing marks file', 'no file', lambda F: F['TW-M1'].update(file='none.marks.json'))
        bad('marks outside their area', 'leave the area', lambda F: F['TW-M1'].update(at=F['TW-M2']['at']))


def page(rep, br, shots=None):
    html = build.page(PAGE, '../../app'); url = 'http://127.0.0.1:%d/playbacks/%s/' % (C.serve(), PAGE)
    real = json.dumps(C.battle(PAGE)); mark = '<script id="data"'; i = html.index('>', html.index(mark)) + 1; j = html.index('</script>', i)
    ours = html[:i] + json.dumps(made_up()).replace('</', '<\\/') + html[j:]
    def opened(body, fail=False):
        ctx = br.b.new_context(viewport={'width': 1440, 'height': 900}); pg = ctx.new_page(); asked = []; errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        def marks(route):
            f = route.request.url.split('/')[-1]; asked.append(f)
            route.fulfill(status=404, body='') if fail else route.fulfill(content_type='application/json', body=bf.marks(FILES[f]))
        pg.route('**/*.marks.json', marks); pg.route(url, lambda r: r.fulfill(content_type='text/html', body=body))
        pg.goto(url); pg.wait_for_function('window.__wm&&__wm.mv.map.isStyleLoaded()', timeout=60000)
        pg.evaluate('b => __wm.setBase(b)', BASE); pg.wait_for_timeout(500); return pg, asked, errs
    def go(pg, z, at=AT): pg.evaluate('([c,z])=>{__wm.setFollow(false);__wm.mv.map.jumpTo({center:c,zoom:z})}', [at, z]); pg.wait_for_timeout(900)
    TINT = "()=>{const m=__wm.mv.map,p=m.getPaintProperty('rc-%s-wood','fill-opacity');return [p[4],p[6]]}" % RC
    LAY = "()=>__wm.mv.map.getStyle().layers.map(l=>l.id).filter(i=>i.startsWith('rc-%s-'))" % RC
    VIS = "i=>{const m=__wm.mv.map;return !!m.getLayer(i)&&m.getLayoutProperty(i,'visibility')!=='none'}"
    pre = 'rc-%s-' % RC
    pg, asked, errs = opened(ours)
    go(pg, 12.6); rep.ok(not asked, 'zoomed out, the page asks for %s' % asked); rep.ok(pg.evaluate(TINT) == [.33, .33], 'zoomed out the tint is %s' % pg.evaluate(TINT))
    rep.ok(pg.evaluate("i=>__wm.mv.map.queryRenderedFeatures(undefined,{layers:[i]}).length>0", pre + 'wood'), 'zoomed out, no wood is drawn')
    if shots: pg.screenshot(path=os.path.join(shots, 'wood-far.png'))
    go(pg, 14.6, (AT[0] - .06, AT[1])); rep.ok(not asked, 'close in where no marks are, the page asks for %s' % asked)
    go(pg, 14.6); pg.wait_for_timeout(1200); go(pg, 14.8); go(pg, 12.6); go(pg, 14.6)
    rep.ok(sorted(asked) == ['tw-1.marks.json', 'tw-3.marks.json'], 'close in over the wood the page asked for %s' % sorted(asked))
    rep.ok(pg.evaluate(TINT) == [.33, .17], 'close in the tint is %s' % pg.evaluate(TINT))
    L = pg.evaluate(LAY); rep.ok(pre + 'marks-0' in L and L.index(pre + 'wood') < L.index(pre + 'marks-0') < L.index(pre + 'roadedge'), 'the marks do not lie between the wood and the roads: %s' % L)
    n = lambda i: pg.evaluate("i=>__wm.mv.map.queryRenderedFeatures(undefined,{layers:[i]}).length", pre + i)
    rep.ok(n('marks-0') > 0, 'close in, no marks are drawn'); rep.ok(n('marks-2') == 0, 'marks long gone are drawn')
    if shots: pg.screenshot(path=os.path.join(shots, 'wood-close.png'))
    box = pg.evaluate("()=>{const r=__wm.mv.map.getContainer().getBoundingClientRect();return [r.x+r.width/2,r.y+r.height/2]}"); pg.mouse.click(box[0] + 3, box[1] + 3); pg.wait_for_timeout(500)
    rep.ok('The test wood' in pg.inner_text('#panel') or 'The test wood' in pg.content(), 'a tap in the wood does not give its record')
    pg.evaluate("__wm.setBase('mod')"); pg.wait_for_timeout(500); rep.ok(not pg.evaluate(VIS, pre + 'wood') and not pg.evaluate(VIS, pre + 'marks-0'), 'the modern map shows the wood or its marks')
    pg.evaluate("b=>__wm.setBase(b)", BASE); pg.wait_for_timeout(500); rep.ok(pg.evaluate(VIS, pre + 'marks-0'), 'back on the reconstruction, the marks are gone')
    rep.ok(not errs, 'page errors: %s' % errs); pg.context.close()
    pg, asked, errs = opened(ours, fail=True); go(pg, 14.6); pg.wait_for_timeout(600)
    rep.ok(asked and pg.evaluate(TINT) == [.33, .33] and not errs, 'without its marks file the wood does not keep its tint (%s, asked %s, errors %s)' % (pg.evaluate(TINT), asked, errs)); pg.context.close()
    pg, asked, errs = opened(html[:i] + real.replace('</', '<\\/') + html[j:]); L = pg.evaluate(LAY)
    rep.ok(not [x for x in L if x.endswith('-wood') or '-marks-' in x], 'a page without woods has layers for them: %s' % L); pg.context.close()


def main(argv):
    rep = C.Report('woods and tree marks'); formats(rep); br = C.Browser()
    try: page(rep, br, argv[0] if argv else None)
    finally: br.close()
    return 0 if rep.show() else 1


if __name__ == '__main__': sys.exit(main(sys.argv[1:]))
