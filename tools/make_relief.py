r"""The relief of the reconstructed maps, drawn once (23 Dec 2026, code review 2, item 3; Morgan: "go ahead as proposed").

A reconstructed map's ground (shading, height tint, contours, spot heights) is worked out from public elevation tiles. It is the same for every
reader, so this tool works it out once, with the player's own code, and the files go in assets/relief/:

  <map>.avif          the relief picture, for every zoom (the page stretches it, as it stretches the one it works out itself)
  <map>.heights       the cleaned heights, from which the page still draws contours and spot heights live (heights() in app/player.js reads it). None for a
                      map that only lies under a battlefield, which shows no contours: a reader who opens it alone (the i button) gets them from the tiles
  <page>-shade-<n>.avif   the map library's own shading over the ground a page opens on, where a page opens with it showing (not for a preview-only page)
  relief.json         what each file was made from: the map's settings and a fingerprint of the code. The exporter names a picture in a battle
                      file only while the two still agree, and --check fails until it is made again: a stale picture cannot ship.

  python3 tools/make_relief.py                  make what is missing or out of date (needs the network, Chromium through playwright, Pillow and scipy)
  python3 tools/make_relief.py --pages a,b      only what these pages use
  python3 tools/make_relief.py --all            make everything again
  python3 tools/make_relief.py --check          no network, no browser: every map has its picture, and each is up to date (run by tools/export_battles.py --check)

After making pictures: python3 tools/export_battles.py, python3 tools/build.py.
"""
import base64, functools, glob, hashlib, http.server, io, json, os, re, socketserver, sys, threading

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIR = os.path.join(ROOT, 'assets', 'relief'); LIST = os.path.join(DIR, 'relief.json'); AT = '../../assets/relief/'   # as a page in playbacks/<battle>/ sees the folder
SETTINGS = ('extent', 'zoom', 'open_m', 'smooth_m', 'relief', 'tint', 'doubt')   # what of bases[].terrain shapes the relief
TILES = 'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{x}/{y}.png'
FULL_TO = 12e6        # points: up to here the picture has two to a cell of the heights, as the page's own; above it one, so that no side passes 4096 (what older phones hold)
QUALITY = 85          # AVIF, the relief
SHADE_QUALITY = 60    # AVIF, the shading round a field: it lies under the relief or fades out as the reader comes in
FINE, COARSE = 0.02, 0.25   # metres: the steps of the heights, for a battlefield and for a region or theatre
SIZES = ((390, 844), (820, 1180), (1280, 720), (1366, 768), (1440, 900), (1920, 1080), (2560, 1440))   # the windows whose opening views the shading pictures hold
MADE = 'v2 %d %d %s %s' % (FULL_TO, QUALITY, FINE, COARSE)


def sha(b): return hashlib.sha256(b if isinstance(b, bytes) else b.encode('utf-8')).hexdigest()[:16]
def player(): return open(os.path.join(ROOT, 'app', 'player.js'), encoding='utf-8').read()


def between(s, a, b):
    i = s.find(a); j = s.find(b, i + 1)
    assert i >= 0 and j > i, 'app/player.js: %r to %r not found; tools/make_relief.py reads the relief code by these words' % (a, b)
    return s[i:j]


def bare(js):   # the code without its comments and spacing, so that a reworded comment asks for no new picture
    return re.sub(r'\s+', ' ', re.sub(r'(^|\s)//\s.*', '', re.sub(r'/\*.*?\*/', '', js, flags=re.S)))


def relief_print():
    """The code a relief is made by: where the heights lie, what the worker is told, the tiles' reading, the cleaning and the painting. Not the contours."""
    s = player()
    return sha(MADE + bare(between(s, 'function trnGrid(', 'function loadTerrain(') + between(s, 'function terrainCore(post){', '/* lines of equal value through a grid') + between(s, 'function init(m){', 'function view(m){')))


def shade_print():
    s = player(); css = open(os.path.join(ROOT, 'app', 'core.css'), encoding='utf-8').read()
    return sha('v2 %d ' % SHADE_QUALITY + ''.join(re.findall(r"mv\.map\.addSource\('dem-rc'.*|if\(HS&&!mv\.map\.getLayer\('rc-hill'\)\).*", s)) + ''.join(re.findall(r'--rc-(?:shade|light):[^;]*;', css)))


def listed():
    return json.load(open(LIST, encoding='utf-8')) if os.path.exists(LIST) else {'reliefs': {}, 'shades': {}}


def of_base(battle, base):
    """The settings a base's relief is made from, or None."""
    T = base.get('terrain')
    if not isinstance(T, dict) or not base.get('recon'): return None
    R = [r for r in battle.get('reconstructions') or [] if r['id'] == base['recon']]
    if not R or (battle.get('playback') or {}).get('hillshade') is False: return None
    out = {k: T[k] for k in SETTINGS if k in T}; out['sheet'] = R[0].get('sheet'); return json.loads(json.dumps(out))


def name_of(base, st):
    """cannae-216-z10. Two maps of one name with other settings get a tail of their own."""
    return '%s-z%s' % (base['recon'], st.get('zoom') or 12)


def alone(battle, page, base):
    """Does the page show this map in its own right (on the menu, or as the map of a view), and not only under another?"""
    if not base.get('hidden'): return True
    vs = list(battle.get('views') or [])
    for f in glob.glob(os.path.join(ROOT, 'chapters', '*.json')): vs += [v for e in json.load(open(f, encoding='utf-8'))['playbacks'] if e['page'] == page for v in e.get('views') or []]
    return any(isinstance(v, dict) and v.get('base') == base['id'] for v in vs)


def contoured():
    """The maps some page shows in its own right: {(name, settings as text)}"""
    return {(name_of(x, st), json.dumps(st, sort_keys=True)) for p, b in battles() for x in (b.get('playback') or {}).get('bases') or [] for st in [of_base(b, x)] if st and alone(b, p, x)}


def find(L, base, st):
    for n, e in L['reliefs'].items():
        if (n == name_of(base, st) or n.startswith(name_of(base, st) + '-')) and e['settings'] == st: return n, e
    return None, None


def attach(battle, page):
    """Name the pictures in a battle file (tools/export_battles.py calls this): bases[].terrain.picture and playback.shade_pictures, each only while it is up to date."""
    if not os.path.isdir(os.path.join(ROOT, 'playbacks', page)): return battle   # a made-up page of the tests, in a folder of its own
    L = listed(); P = battle.get('playback') or {}; pr = relief_print() if L['reliefs'] else None
    for b in P.get('bases') or []:
        st = of_base(battle, b) if b else None
        if not st: continue
        n, e = find(L, b, st)
        if e and e['code'] == pr: b['terrain'] = dict(sorted(dict(b['terrain'], picture=dict({'heights': AT + n + '.heights'} if n + '.heights' in e['files'] else {}, relief=AT + n + '.avif')).items()))
    sh = [x for x in L['shades'].get(page, []) if x['code'] == shade_print()]
    if sh: P['shade_pictures'] = [{'box': x['box'], 'file': AT + x['file'], 'level': x['level']} for x in sh]; battle['playback'] = dict(sorted(P.items()))
    return battle


def battles(pages=None):
    for f in sorted(glob.glob(os.path.join(ROOT, 'playbacks', '*', 'battle.json'))):
        p = os.path.basename(os.path.dirname(f))
        if pages is None or p in pages: yield p, json.load(open(f, encoding='utf-8'))


def wanted(pages=None):
    """{(name, settings as text): [pages]}"""
    out = {}
    for p, b in battles(pages):
        for x in (b.get('playback') or {}).get('bases') or []:
            st = of_base(b, x)
            if st: out.setdefault((name_of(x, st), json.dumps(st, sort_keys=True)), []).append(p)
    return out


def check():
    """The problems, as lines: a map with no picture, a picture out of date, a file changed, missing or left over."""
    L = listed(); bad = []; pr, ps = relief_print(), shade_print(); used = set(); con = contoured()
    for (n, st), pages in wanted().items():
        k, e = find(L, {'recon': n.rsplit('-z', 1)[0]}, json.loads(st))
        if not e: bad.append('%s: no relief picture for these settings (%s)' % (n, ', '.join(sorted(set(pages))[:4])))
        elif e['code'] != pr: bad.append('%s: its relief picture is older than the code that draws relief (app/player.js)' % k); used.add(k)
        else:
            used.add(k)
            if ((n, st) in con) != (k + '.heights' in e['files']): bad.append('%s: %s' % (k, 'a page shows it in its own right, and it has no heights file for its contours' if (n, st) in con else 'no page shows it in its own right any more: its heights file is not needed'))
    bad += ['%s: no map uses this relief picture any more' % n for n in L['reliefs'] if n not in used]
    for p, xs in L['shades'].items(): bad += ['%s: its shading picture is older than the shading it copies' % x['file'] for x in xs if x['code'] != ps]
    files = {f: h for e in L['reliefs'].values() for f, h in e['files'].items()}; files.update({x['file']: x['sha'] for xs in L['shades'].values() for x in xs})
    for f, h in files.items():
        q = os.path.join(DIR, f)
        if not os.path.exists(q): bad.append('%s: the file is missing' % f)
        elif sha(open(q, 'rb').read()) != h: bad.append('%s: the file is not the one that was made' % f)
    bad += ['%s: a file that relief.json does not list' % f for f in (os.listdir(DIR) if os.path.isdir(DIR) else []) if f not in files and f != 'relief.json']
    for p, b in battles():   # and the battle files name what is here
        for x in (b.get('playback') or {}).get('bases') or []:
            st = of_base(b, x); pic = (x.get('terrain') or {}).get('picture') if st else None; n, e = find(L, x, st) if st else (None, None)
            if e and e['code'] == pr and (pic or {}).get('relief') != AT + n + '.avif': bad.append('%s: its battle file does not name the relief picture %s (run tools/export_battles.py and tools/build.py)' % (p, n))
    return bad + (['make them with: python3 tools/make_relief.py'] if bad else [])


# ---- making ----------------------------------------------------------------------------------------------------------------------------
PACK = r"""async a=>{ window.OffscreenCanvas=undefined;   // the worker's code then hands over its points as they are, not by way of a canvas
  const st=a.st,ext=st.extent||st.sheet,G=trnGrid(st,ext),g=await trnTiles(G,a.tiles,true),m=trnInit(st,st.sheet,ext,G); m.g=g;
  let hear; const next=()=>new Promise(r=>{hear=r}); const run=terrainCore(x=>hear(x));
  let w=next(); run(m); const pic=await w; await fetch('/put/pic',{method:'POST',body:pic.rgba});
  w=next(); run({t:'dump'}); const D=await w,W=G.W,H=G.H,N=W*H,b=new Uint8Array(16+3*N),v=new DataView(b.buffer),Q=new Int32Array(N);
  v.setUint32(0,0x574D4831,false); const at=Math.floor(D.S[0]<-200?-200:D.S[0]); v.setUint16(4,Math.round(a.step(W*H)*1000),true); v.setInt16(6,at,true); v.setUint32(8,W,true); v.setUint32(12,H,true);
  const q=a.step(W*H); let o=0,most=0;
  for(let y=0;y<H;y++)for(let x=0;x<W;x++,o++){ Q[o]=Math.round((Math.max(-200,D.S[o])-at)/q); const e=Q[o]-(x&&y?Q[o-1]+Q[o-W]-Q[o-W-1]:x?Q[o-1]:y?Q[o-W]:0),z=e>=0?2*e:-2*e-1; if(z>most)most=z;
    b[16+o]=z>>8; b[16+N+o]=z&255; b[16+2*N+o]=(D.M[o]>0.5?1:0)|(D.B[o]>3?2:0)|(Math.round(D.D[o]*9)<<2) }
  await fetch('/put/heights',{method:'POST',body:b}); return {w:pic.w,h:pic.h,most:most,W:W,H:H} }"""


class Shop:
    """A local server that takes files back from the page, and a browser."""
    def __enter__(self):
        got = self.got = {}
        class H(http.server.SimpleHTTPRequestHandler):
            def log_message(self, *a): pass
            def do_GET(self):
                if self.path != '/blank': return super().do_GET()
                self.send_response(200); self.send_header('Content-Type', 'text/html'); self.end_headers(); self.wfile.write(b'<!DOCTYPE html><title>relief</title><body></body>')
            def do_POST(self):
                got[self.path.rsplit('/', 1)[1]] = self.rfile.read(int(self.headers['Content-Length'])); self.send_response(204); self.end_headers()
        self.s = socketserver.ThreadingTCPServer(('127.0.0.1', 0), functools.partial(H, directory=ROOT)); self.s.daemon_threads = True
        threading.Thread(target=self.s.serve_forever, daemon=True).start(); self.url = 'http://127.0.0.1:%d/' % self.s.server_address[1]
        from playwright.sync_api import sync_playwright
        self.pw = sync_playwright().start(); self.b = self.pw.chromium.launch(executable_path=os.environ.get('CHROME_BIN') or None); return self
    def __exit__(self, *a): self.b.close(); self.pw.stop(); self.s.shutdown()


def half(im):
    """One point to a cell: the mean of four, each weighted by its strength."""
    import numpy as np
    a = np.asarray(im).astype(np.float32); h, w = a.shape[0] // 2 * 2, a.shape[1] // 2 * 2; a = a[:h, :w]; a[..., :3] *= a[..., 3:] / 255
    m = (a[0::2, 0::2] + a[1::2, 0::2] + a[0::2, 1::2] + a[1::2, 1::2]) / 4; m[..., :3] = np.clip(m[..., :3] * 255 / np.maximum(m[..., 3:], 1e-3), 0, 255)
    from PIL import Image
    return Image.fromarray(np.rint(m).astype(np.uint8), 'RGBA')


def avif(im, quality=QUALITY):
    b = io.BytesIO(); im.save(b, 'AVIF', quality=quality, speed=6 if quality < QUALITY else 4); return b.getvalue()


def keep(f, data):
    os.makedirs(DIR, exist_ok=True); open(os.path.join(DIR, f), 'wb').write(data); return sha(data)


def stale(L, k, pr, con):
    n, e = find(L, {'recon': k[0].rsplit('-z', 1)[0]}, json.loads(k[1]))
    return not e or e['code'] != pr or (k in con) != (n + '.heights' in e['files'])


def make_reliefs(shop, todo):
    import zlib
    from PIL import Image
    Image.MAX_IMAGE_PIXELS = None; s = player()
    code = between(s, 'function trnGrid(', 'function loadTerrain(') + between(s, 'function terrainCore(post){', '/* the heights written along the contour lines')
    con = contoured()
    for (n, txt), pages in todo.items():
        st = json.loads(txt); L = listed(); hts = (n, txt) in con
        for k in [k for k, e in L['reliefs'].items() if k == n and e['settings'] != st and any(json.loads(t) == e['settings'] for (m, t) in wanted() if m == n)]: n = '%s-%s' % (n, sha(txt)[:4])
        pg = shop.b.new_page(); pg.goto(shop.url + 'blank'); pg.add_script_tag(content=code); shop.got.clear()
        r = pg.evaluate('a=>{a.step=n=>(n<2e6&&(a.st.zoom||12)>=9)?a.fine:a.coarse;return (%s)(a)}' % PACK, {'st': st, 'tiles': TILES, 'fine': FINE, 'coarse': COARSE}); pg.close()
        assert r['most'] < 65536, '%s: a step in the heights too big for the file' % n
        im = Image.frombytes('RGBA', (r['w'], r['h']), shop.got['pic'])
        if r['w'] * r['h'] > FULL_TO: im = half(im)
        a, h = avif(im), zlib.compress(shop.got['heights'], 9) if hts else b''
        L['reliefs'][n] = {'settings': st, 'code': relief_print(), 'size': list(im.size), 'files': dict({n + '.avif': keep(n + '.avif', a)}, **({n + '.heights': keep(n + '.heights', h)} if hts else {}))}
        if not hts and os.path.exists(os.path.join(DIR, n + '.heights')): os.remove(os.path.join(DIR, n + '.heights'))
        save(L); print('%-22s picture %dx%d, %.2f MB; heights %.2f MB; %d page(s)' % (n, im.size[0], im.size[1], len(a) / 1e6, len(h) / 1e6, len(set(pages))), flush=True)


SPEC = "()=>{const y=__wm.mv.map.getStyle();return {src:y.sources['dem-rc'],lay:y.layers.find(l=>l.id==='rc-hill')}}"
ALONE = r"""async a=>{ const m=new maplibregl.Map({container:'m',style:{version:8,sources:{'dem-rc':a.src},layers:[a.lay]},center:[0,0],zoom:1,attributionControl:false,fadeDuration:0,interactive:false,canvasContextAttributes:{preserveDrawingBuffer:true,antialias:false},preserveDrawingBuffer:true});
  await new Promise(r=>m.on('load',r)); m.jumpTo({center:a.c,zoom:a.z}); await new Promise(r=>m.once('idle',r)); const b=m.getBounds();
  const u=await new Promise(r=>m.getCanvas().toBlob(r,'image/png')); await fetch('/put/shade',{method:'POST',body:u}); return [b.getWest(),b.getSouth(),b.getEast(),b.getNorth()] }"""


def openings(shop, page):
    """{level of the elevation tiles: the box of every opening view that shows the live shading at it}"""
    import tempfile, build
    from PIL import Image
    d = tempfile.mkdtemp(prefix='wm-relief-'); b = attach(json.load(open(os.path.join(ROOT, 'playbacks', page, 'battle.json'), encoding='utf-8')), page); b['playback'].pop('shade_pictures', None)
    json.dump(b, open(os.path.join(d, 'battle.json'), 'w', encoding='utf-8'), ensure_ascii=False); html = build.page(page, '../../app', folder=d)   # the page as it will be, but for its shading pictures
    flat = io.BytesIO(); Image.new('RGB', (256, 256), (128, 0, 0)).save(flat, 'PNG'); flat = flat.getvalue()                                      # the views are asked for here, not the ground
    out = {}; spec = None
    for w, h in SIZES:
        pg = shop.b.new_page(viewport={'width': w, 'height': h}); pg.route('**/elevation-tiles-prod/**', lambda r: r.fulfill(body=flat, content_type='image/png', headers={'Access-Control-Allow-Origin': '*'}))
        pg.route('**/playbacks/%s/' % page, lambda r: r.fulfill(body=html, content_type='text/html; charset=utf-8'))
        pg.goto(shop.url + 'playbacks/%s/' % page); pg.wait_for_function("window.__wm&&__wm.relief&&(q=>!q.some(x=>x.state==='loading')&&(q.length||__wm.relief().shading))(Object.values(__wm.relief().maps))", timeout=90000); pg.wait_for_timeout(1500)
        r = pg.evaluate('__wm.relief()'); spec = spec or pg.evaluate(SPEC); pg.close()
        if r['shading']:
            lv = min(r['level'], spec['src'].get('maxzoom', 11)); b = out.get(lv); x = r['box']
            out[lv] = [min(b[0], x[0]), min(b[1], x[1]), max(b[2], x[2]), max(b[3], x[3])] if b else x
    return out, spec


def make_shades(shop, pages):
    import math, numpy as np
    from PIL import Image
    from scipy.ndimage import gaussian_filter
    for p in pages:
        ops, spec = openings(shop, p); L = listed(); old = L['shades'].pop(p, []); xs = []
        for lv, b in sorted(ops.items()):
            mx, my = (b[2] - b[0]) * 0.03, (b[3] - b[1]) * 0.03; b = [b[0] - mx, b[1] - my, b[2] + mx, b[3] + my]
            n = 256 * 2 ** lv; Y = lambda a: (1 - math.log(math.tan(math.radians(a)) + 1 / math.cos(math.radians(a))) / math.pi) / 2; y0, y1 = Y(b[3]), Y(b[1])
            w, h = math.ceil((b[2] - b[0]) / 360 * n), math.ceil((y1 - y0) * n); assert w <= 4096 and h <= 4096, '%s: a shading picture of %dx%d is too big' % (p, w, h)
            lat = math.degrees(math.atan(math.sinh(math.pi * (1 - (y0 + y1)))))
            pg = shop.b.new_page(viewport={'width': w, 'height': h}); pg.goto(shop.url + 'blank'); pg.set_content('<body style="margin:0"><div id="m" style="width:%dpx;height:%dpx"></div>' % (w, h)); pg.add_script_tag(path=os.path.join(ROOT, 'app', 'vendor', 'maplibre-gl.js'))
            lay = dict(spec['lay'], layout={'visibility': 'visible'}); lay.pop('minzoom', None); lay.pop('maxzoom', None)
            box = pg.evaluate(ALONE, {'src': spec['src'], 'lay': lay, 'c': [(b[0] + b[2]) / 2, lat], 'z': lv - 1}); pg.close()
            im = Image.open(io.BytesIO(shop.got['shade'])).convert('RGBA'); assert im.size == (w, h), (im.size, w, h)
            a = np.asarray(im).astype(np.float32); s = a[..., 3:]; assert s.max() > 0, '%s: the shading came out empty' % p   # a clean colour under faint points, which a reader cannot see and a picture file pays for
            c = np.dstack([gaussian_filter(a[..., i] * s[..., 0], 2) for i in range(3)]) / np.maximum(gaussian_filter(s[..., 0], 2)[..., None], 1e-3); k = np.clip(s / 24, 0, 1)
            a[..., :3] = a[..., :3] * k + c * (1 - k); d = avif(Image.fromarray(np.rint(np.clip(a, 0, 255)).astype(np.uint8), 'RGBA'), SHADE_QUALITY); f = '%s-shade-%d.avif' % (p, lv)
            xs.append({'file': f, 'level': lv, 'box': [round(v, 6) for v in box], 'size': [w, h], 'code': shade_print(), 'sha': keep(f, d)}); print('%-28s %dx%d, %.2f MB' % (f, w, h, len(d) / 1e6), flush=True)
        for x in old:
            if x['file'] not in [y['file'] for y in xs] and os.path.exists(os.path.join(DIR, x['file'])): os.remove(os.path.join(DIR, x['file']))
        if xs: L['shades'][p] = xs
        save(L)


def save(L):
    os.makedirs(DIR, exist_ok=True)
    json.dump({k: dict(sorted(L[k].items())) for k in ('reliefs', 'shades')}, open(LIST, 'w', encoding='utf-8'), indent=1); open(LIST, 'a').write('\n')


def main(argv):
    if '--check' in argv:
        bad = check(); print('relief pictures: %s' % ('every map has its picture, and each is up to date' if not bad else '%d problem(s)' % (len(bad) - 1)))
        for b in bad: print('  FAIL ' + b)
        return 1 if bad else 0
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import build
    pages = argv[argv.index('--pages') + 1].split(',') if '--pages' in argv else None; again = '--all' in argv; L = listed(); pr, ps = relief_print(), shade_print(); every = wanted(); con = contoured()
    if not pages:   # a picture no map uses any more goes
        gone = [n for n, e in L['reliefs'].items() if not any(json.loads(t) == e['settings'] and n.startswith(m) for m, t in every)]
        for n in gone:
            for f in L['reliefs'].pop(n)['files']: os.path.exists(os.path.join(DIR, f)) and os.remove(os.path.join(DIR, f))
        if gone: save(L); print('no longer used, removed:', ', '.join(gone))
    todo = {k: v for k, v in every.items() if (not pages or set(v) & set(pages)) and (again or stale(L, k, pr, con))}
    maps = [p for p, b in battles(pages) if p in build.BATTLES and p not in build.PREVIEW_ONLY and b.get('reconstructions')   # a page nobody is sent to keeps the live shading
            and any(alone(b, p, x) for x in (b.get('playback') or {}).get('bases') or [] if x and x.get('recon'))]   # nor one whose reconstructions are all kept for the i button (Trenton, 24 Dec 2026): it opens on another map, so no shading shows
    with Shop() as shop:
        make_reliefs(shop, todo)
        make_shades(shop, [p for p in maps if again or pages or p not in L['shades'] or any(x['code'] != ps for x in L['shades'][p])])
    print('then: python3 tools/export_battles.py; python3 tools/build.py'); return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
