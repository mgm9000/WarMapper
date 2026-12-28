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
  - pictures on first use (23 Dec 2026, code review 2): a page asks only for the pictures of the map it opens on; every other map draws when chosen, at
    its place among the layers; a link to a period map draws it; while a picture is on its way the map stays, and if it cannot be had the menu says so; a
    head start when a list of maps is opened; a picture hidden for a minute is let go and drawn again when wanted. Both tiers, at 1440x900 and on a phone.
    The quick tier asks it of every named page (run_quick.py), the full tier of every page;
  - the relief drawn once (23 Dec 2026, code review 2): a page with a ready-made relief opens, alone and from the chapter, on a desktop and a phone, with
    its relief and contours there and no elevation tile asked for before the reader zooms;
    the tiles' credit still shows; it comes even where the browser takes the page's graphics away for a moment as it opens (a phone short of memory); and with the files out of reach it works the relief out from the tiles as before. Both tiers;
  - the fonts live in the repo (22 Dec 2026, app/vendor/fonts): no page asks Google for anything, and Zilla Slab is really there, so names and
    boxes are measured in the letters a reader sees. The quick tier opens the named pages, the main page and the course pages; the full tier
    every page;
  - D-114 and D-111 on a battle followed by the clock (24 Dec 2026, Session F; tried on Gettysburg, then every war by the preset `all`): such a
    page shows the standard key (SR-70), open on a desktop and shut on a phone (and where key.shut is set), naming its sides, its arms and its
    lines in this war's words and nothing the page has not got, with the size marks as the list Morgan gave (XXXX Army to I Company / Battery); where it sets levels.overlap, marks that overlap fold into the nearest unit above them all (SR-69,
    levels.to "nearest"), never into a unit further up; where it sets flot.on, a front line is drawn where the two sides' lines face. Both tiers;
  - SR-27 and the standing rule that a change to the shared playback rules must show the other battles unchanged: tests/preview/check_preview.py
    (byte for byte, every run) and the frames here (full tier, when app/ changed).
"""
import json, os, shutil, subprocess, sys, tempfile, urllib.parse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C
import map_switch


def pages():
    import build
    return sorted(build.BATTLES)


def rows_and_settings(rep):
    """D-85 and D-99 (24 Dec 2026), from the built files"""
    camp = {k['id']: k for t in C.battle('trebia')['tracks'] for k in t['steps'] if 'PW-TR82' <= k['id'] <= 'PW-TR91'}
    rep.ok(len(camp) == 10, 'trebia: %d of the 10 rows that take the Carthaginians back to camp (D-85)' % len(camp))
    for i, k in sorted(camp.items()):
        rep.ok((k['method'], k['confidence']) == ('inferred', 'low') and k['quote'].startswith('Polybius 3.74.9') and k['show'][0].endswith('T06:30'),
               'trebia %s: must be inferred, low, cite Polybius 3.74.9 and start at 06:30: %s %s %s' % (i, k['method'], k['confidence'], k['show']))
    below = {g['side']: g['below'] for g in C.battle('carthage-siege')['playback']['groups']}   # D-423 (c): a phone at 5 km draws the bodies, not one mark a side
    rep.ok(below == {'ROM': 0.004, 'CAR': 0.004}, 'carthage-siege: a side is one mark below %s pixels a metre, not 0.004 (D-423)' % below)
    import build
    for p in sorted(build.BATTLES):
        gone = ((C.battle(p).get('playback') or {}).get('trails') or {}).get('gone_seconds')
        if p.startswith(('pw1-', 'pw2-', 'pw3-')) and gone is not None:
            want = 6 if p == 'pw2-spain-and-italy' else 1.5
            rep.ok(gone == want, '%s: route lines fade over %s s, not %s (D-99: only 2f is longer)' % (p, gone, want))


def formats(rep):
    C.part(rep, 'all_options', '--format')
    rows_and_settings(rep)
    standard_key_rows(rep)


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


# what is on the map of each picture layer: is it there, shown, and just under its slot (the slot holds its place among the layers)
PIC_JS = """ids => { const m = __wm.mv.map, L = m.getStyle().layers.map(l => l.id);
  return ids.map(i => [i, !!m.getLayer(i) && m.getLayoutProperty(i, 'visibility') !== 'none', L.indexOf(i) >= 0 && L.indexOf(i) + 1 === L.indexOf(i + '-slot')]) }"""
SHOWN = "ids => ids.every(i => __wm.mv.map.getLayer(i) && __wm.mv.map.getLayoutProperty(i, 'visibility') !== 'none')"
ON_MAP = "() => (/[#&]map=([^&]*)/.exec(__wm.link()) || [])[1]"   # the player's own word: a page that draws without pause never writes its address


def picture_bases(page):
    """{base id: (its pictures' layer ids, its files)} for every base of the page that has pictures, and the files of the dated series"""
    bt = C.battle(page); maps = {m['id']: m for m in bt.get('maps') or []}; out = {}
    series = [m['images'][0]['file'] for m in bt.get('maps') or [] if m.get('from') is not None]
    for b in (bt.get('playback') or {}).get('bases') or []:
        if b.get('series') and series: out[b['id']] = (['pic-series'], series)
        elif b.get('map') in maps: f = [im['file'] for im in maps[b['map']]['images']]; out[b['id']] = (['pic-%s-%d' % (b['id'], i) for i in range(len(f))], f)
    return out


def pictures(br, rep, page):
    """period-map pictures are fetched on first use, on a desktop and a phone"""
    import build
    B = picture_bases(page)
    if not B or page in build.RETIRED: return   # a retired page is a notice and a link, with no map
    every = {f for _, fs in B.values() for f in fs}; url = 'http://127.0.0.1:%d/playbacks/%s/' % (C.serve(), page)
    bases = (C.battle(page)['playback'] or {})['bases']; info = {b['id']: b for b in bases}

    def opened(tag, kw, tail='', hold=None, fail=()):
        pg = br.b.new_page(**kw); asked = []; errs = []; held = []
        pg.on('request', lambda r: asked.append(r.url.split('/')[-1]) if r.url.split('/')[-1] in every else None)
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.route('**/elevation-tiles-prod/**', lambda r: r.abort())
        for f in fail: pg.route('**/' + f, lambda r: r.abort())
        for f in hold or (): pg.route('**/' + f, lambda r: held.append(r))
        pg.clock.install(); pg.goto(url + tail)
        pg.wait_for_function('window.__wm && __wm.mv.map.getLayer("iiif-slot")', timeout=90000)
        pg.wait_for_timeout(1500)
        return pg, asked, errs, held

    def drawn(pg, tag, b):
        ids = B[b][0]
        try: pg.wait_for_function(SHOWN, arg=ids, timeout=30000)
        except Exception: pass
        for i, up, placed in pg.evaluate(PIC_JS, ids):
            rep.ok(up, '%s: map %s, picture %s is not drawn' % (tag, b, i)); rep.ok(placed, '%s: map %s, picture %s is not at its slot among the layers' % (tag, b, i))

    def only(asked, b, tag, when):
        fs = B[b][1] if b in B else []
        extra = sorted(set(asked) - set(fs)); rep.ok(not extra, '%s: %s asks for pictures of other maps: %s' % (tag, when, extra[:4]))
        if b in B and B[b][0] == ['pic-series']: rep.ok(len(set(asked)) <= 2, '%s: %s asks for %d days of the dated series (the day and the next only)' % (tag, when, len(set(asked))))

    sizes = (('desktop', {'viewport': {'width': 1440, 'height': 900}}), ('phone', {'viewport': {'width': C.PHONE[0], 'height': C.PHONE[1]}, 'is_mobile': True, 'has_touch': True}))
    for size, kw in sizes:
        tag = '%s %s' % (page, size)
        pg, asked, errs, _ = opened(tag, kw); first = pg.evaluate(ON_MAP); only(asked, first, tag, 'on open, before any click,')
        if first in B: drawn(pg, tag, first)
        others = [b for b in B if b != first]
        for b in others:
            pg.evaluate('b => __wm.setBase(b)', b); drawn(pg, tag, b)
        rep.ok(not errs, '%s: page errors: %s' % (tag, errs[:2])); pg.close()
        for b in others:   # a link that names a period map
            pg, asked, errs, _ = opened(tag, kw, '#map=' + b)
            if C.battle(page).get('views'):   # a page in views puts each view on its own map, whatever a link names (the shared player; first met on 23 Dec 2026, when the lead-up got a period map)
                rep.ok(pg.evaluate(ON_MAP) == first, '%s: a link to %s takes the first view off its own map %s' % (tag, b, first))
            else: drawn(pg, tag + ' from a link', b)
            only(asked, b, tag, 'a link to %s' % b)
            rep.ok(not errs, '%s from a link to %s: page errors: %s' % (tag, b, errs[:2])); pg.close()

    # the rest is one behaviour of the shared player, asked on a desktop
    tag = page; desk = sizes[0][1]
    for d in [b for b in B if B[b][0] == ['pic-series']]:   # the map of the day, stepped through its days: the day on screen and the next one due
        days = [m for m in C.battle(page)['maps'] if m.get('from') is not None]
        pg, asked, errs, _ = opened(tag, desk, '#map=' + d)
        for k, m in enumerate(days):
            pg.evaluate('s => __wm.setTime(__wm.battle.time(s))', m['from']); pg.wait_for_timeout(700)
            on = next(j for j, q in enumerate(days) if pg.evaluate('a => { const t = __wm.battle.time(a[0]); return t <= __wm.battle.time(a[1]) }', [m['from'], q['to']]))
            drawn(pg, '%s day %d' % (tag, k + 1), d)
            want = {q['images'][0]['file'] for q in days[on:on + 2]}
            rep.ok(want <= set(asked), '%s: day %d of the dated series: %s not fetched' % (tag, k + 1, sorted(want - set(asked))))
            early = set(asked) - {q['images'][0]['file'] for q in days[:on + 2]}
            rep.ok(not early, '%s: day %d of the dated series: later days are fetched early: %s' % (tag, k + 1, sorted(early)[:3]))
        rep.ok(not errs, '%s: page errors: %s' % (tag, errs[:2])); pg.close()
    pg, asked, errs, _ = opened(tag, desk); first = pg.evaluate(ON_MAP); pg.close()
    others = [b for b in B if b != first and not info[b].get('of')]
    if not others: return
    menu = [b for b in others if not info[b].get('hidden')]; under_i = [b for b in others if info[b].get('hidden')]
    b = (menu or under_i)[0]; files = B[b][1][:1] if B[b][0] == ['pic-series'] else B[b][1]
    # while the picture is on its way, the map on screen stays
    pg, asked, errs, held = opened(tag, desk, hold=B[b][1]); pg.evaluate('b => __wm.setBase(b)', b); pg.wait_for_timeout(1200)
    rep.ok(pg.evaluate(ON_MAP) == first and held, '%s: map %s came on before its picture arrived' % (tag, b))
    for r in held: r.continue_()
    pg.unroute_all(behavior='ignoreErrors'); drawn(pg, tag, b); pg.close()
    # a picture that cannot be had: the reader stays, and the menu (or the i list) says so
    pg, asked, errs, _ = opened(tag, desk, fail=B[b][1]); pg.evaluate('b => __wm.setBase(b)', b); pg.wait_for_timeout(1500)
    said = pg.evaluate("(()=>{const n=document.getElementById('picnote')||document.querySelector('.picnote');return n&&!n.hidden&&n.offsetParent?n.textContent:''})()")
    rep.ok(pg.evaluate(ON_MAP) == first, '%s: map %s cannot be loaded, yet the page left the map it was on' % (tag, b))
    rep.ok('Could not load' in said, '%s: map %s cannot be loaded and nothing on screen says so' % (tag, b))
    rep.ok(not errs, '%s: page errors with a missing picture: %s' % (tag, errs[:2])); pg.close()
    # the head start: opening the list fetches what it offers, and draws nothing; choosing then asks for nothing more
    for offered, button in ((menu, 'bopt'), (under_i, 'binfo')):
        if not offered: continue
        pg, asked, errs, _ = opened(tag, desk); pg.evaluate("i => document.getElementById(i).click()", button); pg.wait_for_timeout(1500)
        c = offered[0]; want = set(B[c][1][:1] if B[c][0] == ['pic-series'] else B[c][1])
        rep.ok(want <= set(asked), '%s: opening %s does not fetch %s ahead of a choice' % (tag, button, sorted(want - set(asked))[:3]))
        rep.ok(not pg.evaluate('ids => ids.some(i => __wm.mv.map.getLayer(i))', B[c][0]), '%s: %s draws a picture before it is chosen' % (tag, button))
        n = len(asked); pg.evaluate("s => document.querySelector(s).click()", '#b-%s' % c if button == 'bopt' else '[data-base="%s"]' % c); drawn(pg, tag + ' chosen from ' + button, c)
        rep.ok(not (set(asked[n:]) & want), '%s: %s is fetched a second time when chosen' % (tag, c)); pg.close()
    # a picture hidden for a minute is let go, and drawn again when wanted
    pg, asked, errs, _ = opened(tag, desk); pg.evaluate('b => __wm.setBase(b)', b); drawn(pg, tag, b)
    pg.evaluate('b => __wm.setBase(b)', first); pg.clock.fast_forward(61000); pg.wait_for_timeout(300)
    rep.ok(not pg.evaluate('ids => ids.some(i => __wm.mv.map.getLayer(i))', B[b][0]), '%s: map %s, hidden for a minute, still holds its picture' % (tag, b))
    pg.evaluate('b => __wm.setBase(b)', b); drawn(pg, tag + ' chosen again', b)
    rep.ok(not errs, '%s: page errors: %s' % (tag, errs[:2])); pg.close()


def relief(br, rep, page):
    """a page whose relief is ready made opens with it, and asks for no elevation tile"""
    import build
    P = C.battle(page)['playback'] or {}; info = {b['id']: b for b in P.get('bases') or []}
    if page in TRIAL_MAP: return   # its one relief belongs to a map the page does not open on; a map off the menu works its ground out from the tiles (tools/make_relief.py)
    if page in build.RETIRED or page in build.PREVIEW_ONLY or not any((b.get('terrain') or {}).get('picture') for b in info.values()): return
    url = 'http://127.0.0.1:%d/playbacks/%s/' % (C.serve(), page)
    READY = "()=>{if(!window.__wm||!__wm.relief)return false;const v=Object.values(__wm.relief().maps);return v.length>0&&v.every(x=>x.state==='ready')}"

    def opened(kw, tail='', block=None, wait=READY):
        pg = br.b.new_page(**kw); tiles = []; errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.route('**/elevation-tiles-prod/**', lambda r: (tiles.append(r.request.url), r.abort()))
        if block: pg.route(block, lambda r: r.abort())
        pg.goto(url + tail)
        try: pg.wait_for_function(wait, timeout=60000)
        except Exception: pass
        pg.wait_for_timeout(1500); return pg, tiles, errs

    desk = {'viewport': {'width': 1440, 'height': 900}}; phone = {'viewport': {'width': C.PHONE[0], 'height': C.PHONE[1]}, 'is_mobile': True, 'has_touch': True}
    for tail in [''] + ([C.CH] if page in C.CHAPTER_PAGES else []):
        for size, kw in (('desktop', desk), ('phone', phone)):
            tag = '%s %s%s' % (page, size, ' (chapter)' if tail else ''); pg, tiles, errs = opened(kw, tail); on = pg.evaluate(ON_MAP); own = (((info.get(on) or {}).get('terrain') or {}).get('picture') or {}).get('heights')
            if own:   # the contours come a moment after the picture
                try: pg.wait_for_function("k => (__wm.relief().maps[k] || {}).contours", arg=info[on]['recon'], timeout=30000)
                except Exception: pass
            r = pg.evaluate('__wm.relief()')
            rep.ok(r['maps'] and all(m['state'] == 'ready' and m['picture'] for m in r['maps'].values()), '%s: the relief is not the ready-made picture: %s' % (tag, r['maps']))
            if own: rep.ok((r['maps'].get(info[on]['recon']) or {}).get('contours'), '%s: no contours drawn from the heights file: %s' % (tag, r['maps']))
            rep.ok(not tiles, '%s: %d elevation tiles asked for before the reader zooms: %s' % (tag, len(tiles), tiles[:2]))
            rep.ok(size == 'phone' or 'Terrain Tiles' in pg.evaluate("document.getElementById('credit').textContent"), '%s: the credit does not name the elevation tiles' % tag)
            rep.ok(not errs, '%s: page errors: %s' % (tag, errs[:2])); pg.close()
    # the page's graphics taken away as it opens and given back a moment later: the relief is there all the same, and nothing breaks
    pg = br.b.new_page(**desk); errs = []; pg.on('pageerror', lambda e: errs.append(str(e))); pg.route('**/elevation-tiles-prod/**', lambda r: r.abort())
    pg.add_init_script("(()=>{const q=()=>{if(window.__wm&&__wm.relief&&Object.keys(__wm.relief().maps).length){const c=__wm.mv.map.getCanvas(),x=(c.getContext('webgl2')||c.getContext('webgl')).getExtension('WEBGL_lose_context');x.loseContext();setTimeout(()=>x.restoreContext(),1500)}else requestAnimationFrame(q)};q()})()")
    pg.goto(url); want = "()=>{const m=window.__wm&&__wm.mv.map;if(!m||!m.style)return false;const v=Object.entries(__wm.relief().maps);return v.length>0&&v.every(([k,x])=>x.state==='ready'&&!!m.getLayer('rt-'+k+'-relief'))}"
    pg.wait_for_timeout(2500)
    try: pg.wait_for_function(want, timeout=30000)
    except Exception: rep.fail('%s: the graphics taken away and given back as the page opens: the relief never comes: %s' % (page, pg.evaluate('__wm.relief().maps')))
    rep.ok(not errs, '%s: page errors when the graphics are taken away and given back: %s' % (page, errs[:2])); pg.close()
    # the files out of reach: the tiles are asked for, as without a picture
    for what, block in (('the relief', '**/assets/relief/**'), ('the heights', '**/assets/relief/*.heights')):
        pg, tiles, errs = opened(desk, '', block, "()=>window.__wm&&__wm.mv.map.getLayer('iiif-slot')"); own = (info.get(pg.evaluate(ON_MAP)) or {}).get('terrain')
        rep.ok(tiles or (what == 'the heights' and not own), '%s: with %s out of reach the page does not turn to the elevation tiles' % (page, what))
        rep.ok(not errs, '%s: page errors with %s out of reach: %s' % (page, what, errs[:2])); pg.close()


# SR-73 (D-452, 24 Dec 2026): a moment and a view of each page that draws dragoons, and the names on the map of those it draws there
DRAGOONS = {'trenton': [('', '#at=1776-12-26T08:00&view=-74.7665,40.2195,15.3', ['16 LD'])],
            'cowpens': [(t, '#at=1781-01-17T07:05&view=-81.8125,35.1345,15.6', ['17th Light Dragoons', 'Legion cavalry', 'Ogilvie', 'Washington']) for t in ('', C.CH)],
            'guilford-courthouse': [(t, '#at=1781-03-15T13:10&view=-79.846,36.1325,14.9', ['Lee (cavalry)', 'Tarleton', 'Washington']) for t in ('', C.CH)],
            'greene-carolina-campaign': [('', '', ['Washington'])]}   # the symbols the page opens on, from Cowpens
DRG = r"""()=>[].map.call(document.querySelectorAll('.drgw'),w=>{const g=w.parentNode,r=g.querySelectorAll('rect'),f=r[r.length-1].getBoundingClientRect(),q=w.getBoundingClientRect(),L=g.parentNode.querySelector('.ulab'),
 p=[].map.call(g.querySelectorAll(':scope > path'),x=>x.getAttribute('d'));
 let on=0;document.querySelectorAll('#ov path').forEach(x=>{const W=+x.getAttribute('stroke-width');if(on||x.getAttribute('stroke')!==w.style.fill||!(W>=4&&W<=6.5)||x.parentNode.getAttribute('fill')!=='none')return;
  const n=x.getTotalLength(),m=x.getScreenCTM();for(let i=0;i<=40;i++){const a=x.getPointAtLength(n*i/40).matrixTransform(m);if(a.x>f.left+4&&a.x<f.right-4&&a.y>f.top+4&&a.y<f.bottom-4){on=1;return}}});
 return {name:L?L.textContent.replace(/ \?$/,''):'',word:w.textContent,fits:q.left>=f.left+1&&q.right<=f.right-1,lines:p.length===1&&(p[0].match(/M/g)||[]).length===1&&(p[0].match(/L/g)||[]).length===1,on:on}})"""


def dragoons(br, rep, page):
    """SR-73: the dragoons of a page are drawn with the cavalry's one diagonal line and the word Dragoon inside their frame, each clear of its own line"""
    for tail, hash_, want in DRAGOONS.get(page, []):
        tag = '%s%s' % (page, ' (chapter)' if tail else ''); pg = br.b.new_page(viewport={'width': 1440, 'height': 900})
        pg.goto('http://127.0.0.1:%d/playbacks/%s/%s%s' % (C.serve(), page, tail, hash_))
        try: pg.wait_for_function("n => document.querySelectorAll('.drgw').length >= n", arg=len(want), timeout=30000)
        except Exception: pass
        got = pg.evaluate(DRG); pg.close()
        rep.ok(sorted(x['name'] for x in got) == want, '%s: the dragoons drawn are %s, not %s (SR-73)' % (tag, sorted(x['name'] for x in got), want))
        for x in got:
            rep.ok(x['word'] == 'Dragoon' and x['fits'], '%s: %s: the word %r does not fit its frame (SR-73)' % (tag, x['name'], x['word']))
            rep.ok(x['lines'], '%s: %s is not drawn with one diagonal line (SR-73)' % (tag, x['name']))
            rep.ok(not x['on'], '%s: the frame of %s lies on its own line (SR-73)' % (tag, x['name']))


# D-114, D-111: a moment and a view at which the page's marks overlap (the fold), and one at which the two sides' lines face (the front line);
# the views are the page's own camera at those moments when it is played at 1440x900
LEVELS_AT = {'gettysburg': '#at=1863-07-01T19:30&view=-77.24242,39.83077,12.765'}   # the evening line: brigades of one division fold into that division, not into their corps
FRONT_AT = {'gettysburg': '#at=1863-07-01T14:34&view=-77.2396,39.84107,12.685'}
KEY_JS = r"""()=>{const k=document.getElementById('orkey');if(!k)return null;document.querySelectorAll('#orkey details').forEach(d=>{d.open=true});
 return {std:k.classList.contains('std'),shut:k.classList.contains('shut'),rows:[].map.call(k.querySelectorAll('.okg span'),x=>x.textContent),opt:!!document.getElementById('cKey')}}"""
MARKS_JS = r"""()=>new Promise(done=>{window.__wmProbe=o=>{window.__wmProbe=null;done({marks:o.units.filter(u=>u.lv).map(u=>({id:u.id,kids:u.lv})),front:__wm.flot()})};__wm.mv.kick()})"""


def clock_battle(b): return (b.get('playback') or {}).get('style') != 'orientation' and not (b.get('time') or {}).get('phases')


def chains(b):
    """each track's unit and the units above it, nearest first (the last assignment, as the page reads it when no date rules one out)"""
    U = {u['id']: u for u in b['units']}; out = {}
    for t in b['tracks']:
        c = [t['unit']]
        while len(c) < 8:
            a = (U.get(c[-1]) or {}).get('assignments') or []
            if not a or not a[-1].get('parent'): break
            c.append(a[-1]['parent'])
        out[t['id']] = c
    return out


def standard_key_rows(rep):
    """D-114, D-111, from the built files: a battle followed by the clock that takes the standard key names its sides in words; one that folds its
    marks and whose order of battle is more than one level deep folds them into the nearest unit above them"""
    import build
    for p in sorted(build.BATTLES):
        b = C.battle(p); P = b.get('playback') or {}
        if not clock_battle(b): continue
        if (P.get('key') or {}).get('standard'):
            rep.ok(bool(P['key'].get('side_words')), '%s: the standard key on a battle followed by the clock needs key.side_words, or its sides read "Independent force" (D-114)' % p)
        if (P.get('levels') or {}).get('overlap') and max(len(c) for c in chains(b).values()) > 2:
            rep.ok(P['levels'].get('to') == 'nearest', '%s: units stand more than one level under their highest unit, so levels.to must be "nearest" (D-111): %s' % (p, P['levels']))


THIN = 'Thin line: to a mark\u2019s true place'
DAY_ROWS = ['Dashed ring or line: where a unit began the day', 'Thin square or line: where it ended the day']
ROWS_JS = "[...document.querySelectorAll('#orkey .okg span')].map(x=>x.textContent)"


def key_marks(br, rep, page):
    """D-465 (28 Dec 2026): the key names the thin line from a mark to its true place on every page in this key's words (key.side_words: every war but the Punic
    Wars, whose key keeps its own); and what only a switch under Options draws (the divisions' marks, the other side's diamond frames, where units began and
    ended the day) while that switch is on, and not before or after. A group the reader opened stays open, and the key stays shut if it was shut."""
    b = C.battle(page); P = b.get('playback') or {}
    if not (P.get('key') or {}).get('standard'): return
    pg = br.b.new_page(viewport={'width': 1440, 'height': 900}); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto('http://127.0.0.1:%d/playbacks/%s/' % (C.serve(), page)); pg.wait_for_function('window.__wm&&__wm.mv&&document.getElementById("panel").innerHTML.length>50', timeout=60000); pg.wait_for_timeout(300)
    was = pg.evaluate(ROWS_JS); words = bool(P['key'].get('side_words')); extra = lambda: [x for x in pg.evaluate(ROWS_JS) if x not in was]
    rep.ok((THIN in was) == (words and len(b['tracks']) > 1), '%s: the key %s the thin line to a mark\u2019s true place (D-465)' % (page, 'names' if THIN in was else 'does not name'))
    rep.ok(not any(x.startswith('Diamond') or x.endswith('one mark each when zoomed out') or x in DAY_ROWS for x in was), '%s: the key names a mark whose switch under Options is off (D-465): %s' % (page, was))
    if clock_battle(b):
        shut = pg.evaluate("document.getElementById('orkey').classList.contains('shut')")
        pg.evaluate("document.querySelector('#orkey details[data-g=\"Forces\"]').open=true"); pg.wait_for_timeout(100)
        click = lambda i: (pg.evaluate("i=>document.getElementById(i).click()", i), pg.wait_for_timeout(100))
        for sd in b['sides']:
            click('fr-' + (sd.get('code') or sd['id'])); rep.ok(extra() == (['Diamond frame: the other side, seen from the %s side' % sd['short']] if words else []), '%s: seen from %s, the key adds %s (D-465)' % (page, sd['short'], extra()))
        click('fr-none'); rep.ok(pg.evaluate(ROWS_JS) == was, '%s: the key keeps the diamond after the switch is back at Neutral (D-465)' % page)
        FM = P.get('formations')
        for sw, want in (('cForm', ['%s: one mark each when zoomed out' % (FM.get('label') or 'Divisions')] if FM else None), ('cDayEnds', DAY_ROWS)):
            if not pg.evaluate("i=>!!document.getElementById(i)", sw): rep.ok(sw != 'cForm' or not FM, '%s: no Divisions switch' % page); continue
            if pg.evaluate("i=>document.getElementById(i).checked", sw): rep.fail('%s: the switch %s starts on' % (page, sw)); continue
            click(sw); rep.ok(extra() == (want if words else []), '%s: with %s on, the key adds %s, not %s (D-465)' % (page, sw, extra(), want))
            if sw == 'cDayEnds' and words:   # a switch remembered from an earlier visit
                pg.reload(); pg.wait_for_function('window.__wm&&__wm.mv&&document.getElementById("panel").innerHTML.length>50', timeout=60000); pg.wait_for_timeout(300)
                rep.ok(extra() == want, '%s: with %s remembered from the last visit, the key adds %s (D-465)' % (page, sw, extra()))
            click(sw); rep.ok(pg.evaluate(ROWS_JS) == was, '%s: the key keeps the marks of %s after it is off (D-465)' % (page, sw))
        rep.ok(pg.evaluate("document.getElementById('orkey').classList.contains('shut')") == shut, '%s: a switch opened or shut the key (D-465)' % page)
    rep.ok(not errs, '%s: page errors as the key changes: %s' % (page, errs[:2])); pg.close()


def standard_key(br, rep, page):
    """D-114, D-111: the standard key, the fold and the front line on a battle followed by the clock that sets them"""
    b = C.battle(page); P = b.get('playback') or {}
    if not clock_battle(b) or not (P.get('key') or {}).get('standard'): return
    U = {u['id']: u for u in b['units']}; tracks = [t for t in b['tracks']]; sides = {s['id'] if 'id' in s else s['code']: s for s in b['sides']}
    arms = {U[t['unit']].get('branch') for t in tracks}; shorts = sorted({s['short'] for s in b['sides'] if any(U[t['unit']].get('side') in (s.get('id'), s.get('code')) for t in tracks)})
    for (w, h), want_shut in (((1440, 900), False), (C.PHONE, True)):
        tag = '%s %dx%d' % (page, w, h); pg = br.b.new_page(viewport={'width': w, 'height': h}); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.goto('http://127.0.0.1:%d/playbacks/%s/' % (C.serve(), page)); pg.wait_for_function('window.__wm&&__wm.mv&&document.getElementById("panel").innerHTML.length>50', timeout=60000)
        k = pg.evaluate(KEY_JS); pg.close()
        if not rep.ok(bool(k) and k['std'] and k['opt'], '%s: no standard key on the map, or no Key switch under Options (D-114)' % tag): continue
        want_shut = want_shut or bool(P['key'].get('shut'))   # key.shut: a page whose open key would lie over its units
        rep.ok(k['shut'] == want_shut, '%s: the key is %s; it opens shut on a phone (and where key.shut is set) and open on a desktop (SR-70)' % (tag, 'shut' if k['shut'] else 'open'))
        rows = k['rows']; text = ' | '.join(rows)
        for sh in shorts: rep.ok('%s force' % sh in rows, '%s: the key does not name the %s side (D-114): %s' % (tag, sh, rows[:3]))
        for arm, word in (('infantry', 'Infantry'), ('cavalry', 'Cavalry'), ('artillery', 'Artillery')):
            rep.ok((word in rows) == (arm in arms), '%s: the key %s %r but the page has %s such unit (D-114)' % (tag, 'names' if word in rows else 'does not name', word, 'a' if arm in arms else 'no'))
        rep.ok(not any(x in text for x in ('Foot (light', 'Horse', 'this phase', 'Independent force', 'galleys', 'elephants')), '%s: the key speaks of another war or of phases (D-114): %s' % (tag, text[:200]))
        rep.ok(rows[rows.index('Army'):][:7] == ['Army', 'Corps', 'Division', 'Brigade', 'Regiment', 'Battalion', 'Company / Battery'] if 'Army' in rows else False, '%s: the size marks are not the list from XXXX Army to I Company / Battery (Morgan, 24 Dec 2026): %s' % (tag, text[:300]))
        rep.ok('head-count' not in text, '%s: the key still explains the size marks in a sentence (Morgan, 24 Dec 2026)' % tag)
        lined = {U[t['unit']].get('side') for t in tracks if not t.get('loose') and any(len(k.get('at') or []) > 1 for k in t['steps'])}   # the sides with a line to draw it between
        rep.ok(('Front line' in text) == (bool((P.get('flot') or {}).get('on')) and len(lined) > 1), '%s: the key names a front line only where flot.on is set and two sides have lines (D-114): %s sides with lines' % (tag, len(lined)))
        rep.ok(not errs, '%s: page errors: %s' % (tag, errs[:2]))
    ch = chains(b)
    for name, where in (('fold', LEVELS_AT.get(page)), ('front', FRONT_AT.get(page))):
        if not where or not (P.get('levels') if name == 'fold' else (P.get('flot') or {}).get('on')): continue
        pg = br.b.new_page(viewport={'width': 1440, 'height': 900}); pg.goto('http://127.0.0.1:%d/playbacks/%s/%s' % (C.serve(), page, where))
        pg.wait_for_function('window.__wm&&document.getElementById("ov").innerHTML.length>50', timeout=60000); pg.wait_for_timeout(600); got = pg.evaluate(MARKS_JS); pg.close()
        if name == 'front':
            rep.ok(len(got['front']) > 0 and all(len(set(f['sides'])) == 2 for f in got['front']), '%s %s: no front line between the two sides is drawn (D-114): %s' % (page, where, got['front']))
            continue
        rep.ok(len(got['marks']) > 0, '%s %s: no marks are folded into a higher unit (D-111)' % (page, where))
        for m in got['marks']:
            top = m['id'].split(':')[1]; cs = [ch.get(k, []) for k in m['kids']]
            if not rep.ok(len(m['kids']) > 1 and all(top in c for c in cs), '%s: %s holds a unit that is not under %s (D-111): %s' % (page, m['id'], top, m['kids'])): continue
            near = next(x for x in cs[0] if all(x in c for c in cs))
            rep.ok(near == top, '%s: %s are drawn as %s, but the nearest unit above them all is %s (D-111)' % (page, m['kids'], U.get(top, {}).get('label', top), U.get(near, {}).get('label', near)))
def close_marks(pg, rep, page, base, recon, asked):
    """Gettysburg's 1863 map: far out the woods are a tint and no marks file is asked for; close in, only the marks of the ground on the screen (D-501)"""
    # woods, fences and houses (Prompt 3; D-501): a tint far out and no marks file asked for; close in on McPherson Ridge the marks of that ground only
    see = "k => { const m = __wm.mv.map, l = m.getStyle().layers.map(x => x.id).filter(i => i.startsWith('rc-%s-' + k)); return l.length && m.queryRenderedFeatures(undefined, {layers: l}).length }" % recon
    rep.ok(pg.evaluate(see, 'wood') and not asked, '%s: on %s, far out, the woods are not tinted or a marks file is asked for (%s)' % (page, base, asked[:3]))
    pg.evaluate("()=>{__wm.setFollow(false);__wm.mv.map.jumpTo({center:[-77.2525,39.8355],zoom:15.4})}"); pg.wait_for_timeout(3500)
    every = [f for f in os.listdir(os.path.join(C.ROOT, 'playbacks', page)) if f.endswith('.marks.json')]
    rep.ok(all(any(('-%s-' % k) in a for a in asked) for k in ('trees', 'fences', 'houses')) and len(asked) < len(every) / 3 and pg.evaluate(see, 'marks'), '%s: on %s, close in, the page fetched %d of %d marks files (%s) or draws none' % (page, base, len(asked), len(every), asked[:4]))
    rep.ok('Herbst Woods' in pg.evaluate("document.getElementById('ov').textContent"), '%s: on %s Herbst Woods is not named close in' % (page, base))


MAIN_MAP = {'trenton': ('r76t', 'trenton-1776', ('Birmingham', 'Bear Tavern'), 'fd', 'fs'),
            'gettysburg': ('r63t', 'gettysburg-1863', ('Willoughby Run', 'Chambersburg Pike'), 'old', None)}   # the main map, its reconstruction, names on it, the map it replaced, that map's sheet as printed (None: it has no such sheet)


def main_map(br, rep, page):
    """Trenton opens on its 1776 reconstruction (Morgan, 24 Dec 2026: "A", D-459; SR-02), which draws its own lines and names; Faden's plan is off the menu and
    in the map details (SR-15), with the way back; and his sheet as printed is still one press from it, and gives the way back to it. Gettysburg the same (26 Dec 2026,
    "A: the 1863 map", D-518), with Bachelder's 1876 map in the map details, and its woods, fences and houses fetched close in"""
    if page not in MAIN_MAP: return
    main, recon, names, old, sheet = MAIN_MAP[page]; pg = br.b.new_page(viewport={'width': 1440, 'height': 900}); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    asked = []; pg.on('request', lambda r: asked.append(r.url.split('/')[-1]) if r.url.endswith('.marks.json') else None)
    pg.route('**/elevation-tiles-prod/**', lambda r: r.abort()); pg.goto('http://127.0.0.1:%d/playbacks/%s/' % (C.serve(), page))

    def shows(want, why):
        try: pg.wait_for_function("id => window.__wm && (/[#&]map=([^&]*)/.exec(location.hash) || [])[1] === id", arg=want, timeout=30000); return True
        except Exception: rep.fail('%s: %s: %s' % (page, why, pg.evaluate('location.hash'))); return False

    def go():
        if not shows(main, 'it does not open on %s (SR-02)' % main): return
        rep.ok(pg.locator('#b-%s' % main).count() == 1 and pg.locator('#b-%s' % old).count() == 0, '%s: the Type of map menu should offer %s and not %s (SR-15)' % (page, main, old))
        lay = pg.evaluate("r => ['road', 'bank', 'stream', 'detail', '%s'].filter(k => { const m = __wm.mv.map, l = 'rc-' + r + '-' + k; return !(m.getLayer(l) && m.getLayoutProperty(l, 'visibility') !== 'none') })" % ('bound' if page == 'trenton' else 'rail'), recon)   # Gettysburg's map stops short of the state line (SR-37)
        rep.ok(not lay, '%s: on %s these layers are not drawn: %s' % (page, main, lay))
        pg.wait_for_timeout(1200); ov = pg.evaluate("document.getElementById('ov').textContent"); rep.ok(all(n in ov for n in names), '%s: on %s the names %s are not all on the map' % (page, main, names))
        if any(f.endswith('.marks.json') for f in os.listdir(os.path.join(C.ROOT, 'playbacks', page))): close_marks(pg, rep, page, main, recon, asked)
        pg.click('#binfo'); pg.click('#panel [data-base="%s"]' % old, timeout=15000)
        if not shows(old, 'the i button does not open %s (SR-15)' % old): return
        rep.ok(pg.locator('#panel [data-base="%s"]' % main).count() == 1, '%s: %s gives no way back to %s' % (page, old, main))
        if sheet is None: pg.click('#panel [data-base="%s"]' % main, timeout=15000); shows(main, '%s does not lead back to %s' % (old, main)); return
        pg.click('#z11')
        if not shows(sheet, 'the 1:1 button on %s does not open the sheet as printed' % old): return
        if not pg.locator('#panel [data-base="%s"]' % old).count(): pg.click('#binfo')
        pg.click('#panel [data-base="%s"]' % old, timeout=15000)
        if not shows(old, 'the sheet as printed gives no way back to %s' % old): return
        pg.click('#panel [data-base="%s"]' % main, timeout=15000); shows(main, '%s does not lead back to %s' % (old, main))
    try: go()
    except Exception as e: rep.fail('%s: main map: %s' % (page, str(e).splitlines()[0]))
    rep.ok(not errs, '%s: page errors while the map was changed: %s' % (page, errs[:2])); pg.close()


TRIAL_MAP = {}   # page: (a reconstruction on trial, its id, names on it, the map the page still opens on). Gettysburg was here until 26 Dec 2026 (D-518)


def trial_map(br, rep, page):
    """A page with a reconstruction on trial still opens where it did: the new map is off the menu and in the map details, draws its own lines and names, and gives
    the way back. When Morgan chooses the new map the page moves to MAIN_MAP (Gettysburg, 26 Dec 2026)."""
    if page not in TRIAL_MAP: return
    trial, recon, names, main = TRIAL_MAP[page]; pg = br.b.new_page(viewport={'width': 1440, 'height': 900}); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    asked = []; pg.on('request', lambda r: asked.append(r.url.split('/')[-1]) if r.url.endswith('.marks.json') else None)
    pg.route('**/elevation-tiles-prod/**', lambda r: r.abort()); pg.goto('http://127.0.0.1:%d/playbacks/%s/' % (C.serve(), page))

    def shows(want, why):
        try: pg.wait_for_function("id => window.__wm && (/[#&]map=([^&]*)/.exec(location.hash) || [])[1] === id", arg=want, timeout=30000); return True
        except Exception: rep.fail('%s: %s: %s' % (page, why, pg.evaluate('location.hash'))); return False

    def go():
        if not shows(main, 'it no longer opens on %s' % main): return
        rep.ok(pg.locator('#b-%s' % main).count() == 1 and pg.locator('#b-%s' % trial).count() == 0, '%s: the Type of map menu should offer %s and not %s, which is on trial (SR-15)' % (page, main, trial))
        pg.click('#binfo'); pg.click('#panel [data-base="%s"]' % trial, timeout=15000)
        if not shows(trial, 'the i button does not open %s' % trial): return
        lay = pg.evaluate("r => ['road', 'rail', 'bank', 'stream', 'detail'].filter(k => { const m = __wm.mv.map, l = 'rc-' + r + '-' + k; return !(m.getLayer(l) && m.getLayoutProperty(l, 'visibility') !== 'none') })", recon)
        rep.ok(not lay, '%s: on %s these layers are not drawn: %s' % (page, trial, lay))
        pg.wait_for_timeout(1200); ov = pg.evaluate("document.getElementById('ov').textContent"); rep.ok(all(n in ov for n in names), '%s: on %s the names %s are not all on the map' % (page, trial, names))
        close_marks(pg, rep, page, trial, recon, asked)
        pg.click('#panel [data-base="%s"]' % main, timeout=15000); shows(main, '%s gives no way back to %s' % (trial, main))
    try: go()
    except Exception as e: rep.fail('%s: trial map: %s' % (page, str(e).splitlines()[0]))
    rep.ok(not errs, '%s: page errors while the map was changed: %s' % (page, errs[:2])); pg.close()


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


def quick_page(br, rep, page):
    on_the_bars(rep, page)
    fonts(br, rep, 'playbacks/%s/' % page)
    errs = []; pg, errs = C.open_stepped(br, page, 1440, 900, '', errs=errs, drawn=False); C.tick(pg, 10)
    s = pg.evaluate("(()=>{const m=document.getElementById('map'),q=document.querySelector('.maplibregl-canvas');return [m.clientWidth,m.clientHeight,q.clientWidth,q.clientHeight,!!document.getElementById('bopts')]})()")
    rep.ok(s[:2] == s[2:4], '%s 1440x900: the map has %dx%d px and is drawn at %dx%d (D-376)' % ((page,) + tuple(s[:4])))
    rep.ok(not errs, '%s 1440x900: page errors: %s' % (page, errs[:2])); pg.close()
    C.phone(br, page, rep, tail='', card=False, drawn=False)
    pictures(br, rep, page)
    relief(br, rep, page)
    dragoons(br, rep, page)
    standard_key(br, rep, page)
    main_map(br, rep, page); trial_map(br, rep, page)
    key_marks(br, rep, page)
    map_switch.main(br, rep, page)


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


def widened(root, page):
    """the units of a page whose mark has a wider or a narrower frame here than on main (`branch` to or from militia or dragoons: SR-73, D-452). Such a frame
    stands further from its line and pushes its neighbours aside, so the page's symbols may lie elsewhere; the clock, the camera and who is drawn may not change."""
    U = [{u['id']: u['branch'] for u in json.load(open(os.path.join(r, 'playbacks', page, 'battle.json'), encoding='utf-8'))['units']} for r in (C.ROOT, root)]
    wide = lambda b: b if b in ('militia', 'dragoons') else ''
    return sorted(k for k in U[0] if k in U[1] and wide(U[0][k]) != wide(U[1][k]))


def refolded(root, page):
    """whether the page folds its marks by another rule here than on main (playback.levels: SR-69, D-111). Then marks go into the unit above them and
    come out of it, so which symbols are drawn and where may differ; the clock and the camera are still compared (a page whose length the fold
    changes fails here, and is named in KNOWN_LENGTH below with Morgan's word). An orientation folds nothing; no `to` is the highest unit ("army")."""
    def rule(r):
        b = json.load(open(os.path.join(r, 'playbacks', page, 'battle.json'), encoding='utf-8')); L = (b.get('playback') or {}).get('levels') or {}
        return (L.get('overlap'), L.get('to') or 'army') if clock_battle(b) or (b.get('time') or {}).get('phases') else None
    return rule(C.ROOT) != rule(root)


def slides(root, page):
    """whether the page's symbols slide as they are set aside here and not on main, or the other way about (rules.set_aside: D-453). Then a symbol moved aside
    may lie elsewhere for a moment; the clock, the camera and which symbols are drawn are still compared. That the pages' true places are the same with the slide
    and without it, and that nothing hops, is asked by tests/pages/cowpens.py and guilford.py (common.judge_aside)."""
    rule = lambda r: ((json.load(open(os.path.join(r, 'playbacks', page, 'battle.json'), encoding='utf-8')).get('playback') or {}).get('rules') or {}).get('set_aside')
    return rule(C.ROOT) != rule(root)


# Morgan, 24 Dec 2026 ("Roll them out all at once"), told beforehand that the fold changes how long these three play when opened alone: a fold
# hides a break-out the page used to wait 2.5 s for, or adds one (Trenton about 3 s longer, Cowpens 5 s and Guilford 3 s shorter). Their clock and
# camera are not compared with main's while main has no fold; the entry comes out once the roll-out is on main.
KNOWN_LENGTH = ('trenton', 'cowpens', 'guilford-courthouse')


# Morgan, 25 Dec 2026 ("FIx these issues", D-490): these pages' marches were moved onto the map's roads, so their symbols cannot lie where main has them. What
# these frames ask is whether the PLAYER draws anything differently, so both players are given this branch's rows for them, and no frame may differ. The rows
# themselves are held to the approved list by check_preview.py (trenton_audit_only()). Once the rows are on main this does nothing, and the entry can come out.
ROWS_MOVED = ('trenton-aftermath-1777',)


def same_rows(rep, other):
    for p in ROWS_MOVED:
        mine, main = os.path.join(C.ROOT, 'playbacks', p), os.path.join(other, 'playbacks', p)
        if open(os.path.join(mine, 'battle.json'), 'rb').read() == open(os.path.join(main, 'battle.json'), 'rb').read(): continue
        shutil.rmtree(main); shutil.copytree(mine, main); rep.note("frames: %s: its rows changed with Morgan's word (D-490); both players draw this branch's rows" % p)


def jobs(): return [(p, '') for p in pages()] + [('greene-lead-up-1780', C.CH)]


def frames(br, rep, sizes=((1440, 900),)):
    """every drawn frame of every page alone (and the lead-up from the chapter) against origin/main's: each symbol's place, the camera and the clock"""
    if not C.git('diff', '--name-only', 'origin/main', '--', 'app').strip():
        rep.note('frames: app/ is as on origin/main, so every page draws as main draws it (byte for byte: check_preview.py); not played'); return
    other = main_copy(); same_rows(rep, other)
    for p, tail in jobs():
        for w, h in sizes:
            once = ''; asked = ''; wide = widened(other, p); fold = refolded(other, p); slide = slides(other, p) and not tail
            for _ in range(2):   # a change to the player draws the same difference every time; what comes once and not again is the machine's, and is noted
                A = drawn_frames(br, C.ROOT, p, w, h, tail); Z = drawn_frames(br, other, p, w, h, tail); D = [differs(x, y) for x, y in zip(A, Z)]
                if wide:
                    mv = {k: max(q['moved'].get(k, 0) for q in D) for k in sorted({k for q in D for k in q['moved']})}; asked = 'frames: %s: the marks of %s have another width here (SR-73); symbols set aside by it: %s' % (p, ', '.join(wide), ', '.join('%s %.0f px' % x for x in mv.items()) or 'none')
                    for q in D: q['moved'] = {}; q['same'] = q['clock'] <= CLOCK and q['camera'] <= CAM and not (q['gone'] or q['came'])
                if fold:
                    n = sum(1 for q in D if q['gone'] or q['came'] or q['moved']); asked = 'frames: %s: its marks fold by another rule here (playback.levels, D-111); frames whose symbols differ for it: %d of %d; the clock and the camera are compared as ever' % (p, n, len(D))
                    for q in D: q['moved'] = {}; q['same'] = (p in KNOWN_LENGTH and not tail) or (q['clock'] <= CLOCK and q['camera'] <= CAM)
                if slide:
                    n = sum(1 for q in D if q['moved']); asked = 'frames: %s: a symbol set aside slides here and jumps on main (rules.set_aside, D-453); frames in which one lies elsewhere for it: %d of %d; the clock, the camera and which symbols are drawn are compared as ever' % (p, n, len(D))
                    for q in D: q['moved'] = {}; q['same'] = q['clock'] <= CLOCK and q['camera'] <= CAM and not (q['gone'] or q['came'])
                d = sum(1 for q in D if not q['same'])
                says = 'frames: %s%s at %dx%d: %d of %d frames differ from origin/main%s' % (p, ' (chapter)' if tail else '', w, h, d, len(A), ': ' + told_apart(p, D, A) if d else '')
                if d <= FEW and len(A) == len(Z): break
                once = once or says
            else: rep.fail(says); continue
            if asked: rep.note(asked)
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


def full(br, rep, only):
    for p in pages(): fonts(br, rep, 'playbacks/%s/' % p)
    for path in PLAIN_PAGES: fonts(br, rep, path, zilla=False)
    for p in pages():
        if p not in (only or []): pictures(br, rep, p); relief(br, rep, p); dragoons(br, rep, p); standard_key(br, rep, p); key_marks(br, rep, p); main_map(br, rep, p); trial_map(br, rep, p)   # the named ones were asked by quick()
    for p in pages():
        if p not in (only or []): map_switch.main(br, rep, p)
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
            if tier == 'full': full(br, rep, only)
    finally: br.close()
    sys.exit(0 if rep.show() else 1)
