r"""The regression check of the standard pages: every page opened as anyone opens it today, without a chapter (21 Dec 2026, the check diet:
what check_fix17, check_fix21, check_fix21c and check_fix23 --frames asked of every page, without their snapshots).

  python3 tests/pages/standard.py [--pages a,b]          the quick tier: the Options setting on every page (no browser); each named page opened at
                                                         1440x900 and on a phone: no page error, the map the size of its room, no source line on a phone
  python3 tests/pages/standard.py --frames-main 3 [--pages a,b]   how much two runs of main itself differ, frame by frame (reported, nothing fails)
  python3 tests/pages/standard.py --tier full [--pages a,b]   every page, or those named: its fonts, pictures, relief, dragoons, key and main map, Options at five
                                                         sizes (all_options), small screens (all_small_screens), the map's room (all_map_room);
                                                         `course-pages`: the main page and the course pages
  python3 tests/pages/standard.py --frames [--pages a,b]  when app/ differs from origin/main, every drawn frame of every page (or those named) against
                                                         origin/main's (a change to the shared player must show the other pages unchanged)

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
  - SR-56 and D-314 (1 Jan 2027): on a new or rebuilt page each march has its Routes row, with how the line was drawn and why (routes.new_pages, from the files). A page is new
    unless standard_pages.json has it under _routes_older;
  - SR-27 and the standing rule that a change to the shared playback rules must show the other battles unchanged: tests/preview/check_preview.py
    (byte for byte, every run) and the frames here (full tier, when app/ changed).
"""
import json, os, re, shutil, subprocess, sys, tempfile, urllib.parse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C
import catalog_pages
import map_switch
import routes


def pages():
    import build
    return sorted(build.BATTLES)


# What is asked of one page and not of another is in standard_pages.json, page by page (28 Dec 2026; it was in tables here). A fix that changes one page's line there
# sends that page to be checked again, not every page (tests/which_checks.py). A page's own checks are in own/<page>.py (own/gettysburg.py), if it has any.
_T = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'standard_pages.json'), encoding='utf-8'))


def table(what): return {p: v[what] for p, v in _T.items() if p[0] != '_' and what in v}


def own(page):
    """the page's own checks (own/<page>.py), or None"""
    import importlib
    f = page.replace('-', '_')
    return importlib.import_module('own.' + f) if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'own', f + '.py')) else None


# D-452, SR-73: a moment and a view of each page that draws dragoons, and the names on the map of those it draws there, alone and (chapter) from the chapter
DRAGOONS = {p: [(C.CH if o == 'chapter' else '', d['at'], d['names']) for d in v for o in d.get('opened', ['alone'])] for p, v in table('dragoons').items()}
# D-114, D-111: a moment and a view at which the page's marks overlap (the fold), and one at which the two sides' lines face (the front line)
LEVELS_AT = table('levels_at'); FRONT_AT = table('front_at')
# the main map, its reconstruction, names on it, the map it replaced, that map's sheet as printed (None: it has no such sheet), the last layer that must be drawn
MAIN_MAP = {p: tuple(v[k] for k in ('base', 'recon', 'names', 'was', 'sheet', 'layer')) for p, v in table('main_map').items()}
# a reconstruction on trial, its id, names on it, the map the page still opens on. Gettysburg was here until 26 Dec 2026 (D-518)
TRIAL_MAP = {p: tuple(v[k] for k in ('base', 'recon', 'names', 'main')) for p, v in table('trial_map').items()}
# for the frames against main: pages whose length alone Morgan allowed to change, and pages whose rows he allowed to move; the reason is each page's own line
KEPT = table('kept_names')   # D-613
ALONE = table('alone')   # D-541, D-625
KNOWN_LENGTH = sorted(table('known_length')); ROWS_MOVED = sorted(table('rows_moved'))


PUNIC_ORIENTATIONS = {p['id'] for p in catalog_pages.built() if p['war']['id'] == 'PUN' and p['kind'] == 'orientation'}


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
        if p in PUNIC_ORIENTATIONS and gone is not None:
            want = 6 if p == 'pw2-spain-and-italy' else 1.5
            rep.ok(gone == want, '%s: route lines fade over %s s, not %s (D-99: only 2f is longer)' % (p, gone, want))


def way_back(rep):
    """31 Dec 2026, Morgan: "Return to Campaign". The link at a map's top left goes up one level: to its chapter on its course page, or to the website's page for
    its war. Every page is dark, whatever the reader's device is set to (SR-76). The player finds the site's folders by data-root, not by where the link goes."""
    cat = json.load(open(os.path.join(C.ROOT, 'catalog.json'), encoding='utf-8')); up = {p: c for c in cat['courses'] for p in c['pages']}
    for p in pages():
        t = open(os.path.join(C.ROOT, 'playbacks', p, 'index.html'), encoding='utf-8').read(); m = re.search(r'<a class="home" href="([^"]*)" data-root="([^"]*)">&larr; ([^<]*)</a>', t)
        rep.ok(t.count('<html lang="en" data-theme="dark">') == 1, '%s: the page is not set to the dark theme' % p)
        if not rep.ok(m, '%s: no link at its top left' % p): continue
        to, root, words = m.groups(); rep.ok(root == '../../', '%s: data-root is %s' % (p, root))
        if p in up:
            at, _, a = to.partition('#'); rep.ok(at == '../../' + up[p]['path'] and words == 'Return to Campaign', '%s: "%s" goes to %s, not its campaign page' % (p, words, to))
            q = os.path.join(C.ROOT, up[p]['path'], 'index.html'); rep.ok(not a or 'id="%s"' % a in open(q, encoding='utf-8').read(), '%s: its campaign page has no #%s' % (p, a))
        else: rep.ok(to.startswith('https://www.war-mapper.com/war?id=') and words == 'Return to Campaign', '%s: "%s" goes to %s, not its war\'s page' % (p, words, to))


def formats(rep):
    C.part(rep, 'all_options', '--format')
    rows_and_settings(rep)
    way_back(rep)
    routes.new_pages(rep, _T['_routes_older']['pages'])   # SR-56, D-314: a new page's routes say how they were drawn and why
    standard_key_rows(rep)
    for p in pages():
        if hasattr(own(p), 'formats'): own(p).formats(rep)


GOOGLE = ('fonts.googleapis.com', 'fonts.gstatic.com')
COURSE_PAGES = ['', 'for-students/american-revolution/', 'wars-and-campaigns/punic-wars/']                                # the main page and the course pages
PLAIN_PAGES = ['wars-and-campaigns/punic-wars/names.html', 'chapters/greene-southern-campaign/']                   # these use no Zilla Slab 600: asked only about Google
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
def main_map(br, rep, page):
    """Trenton opens on its 1776 reconstruction (Morgan, 24 Dec 2026: "A", D-459; SR-02), which draws its own lines and names; Faden's plan is off the menu and
    in the map details (SR-15), with the way back; and his sheet as printed is still one press from it, and gives the way back to it. Gettysburg the same (26 Dec 2026,
    "A: the 1863 map", D-518), with Bachelder's 1876 map in the map details, and its woods, fences and houses fetched close in"""
    if page not in MAIN_MAP: return
    main, recon, names, old, sheet, last = MAIN_MAP[page]; pg = br.b.new_page(viewport={'width': 1440, 'height': 900}); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    asked = []; pg.on('request', lambda r: asked.append(r.url.split('/')[-1]) if r.url.endswith('.marks.json') else None)
    pg.route('**/elevation-tiles-prod/**', lambda r: r.abort()); pg.goto('http://127.0.0.1:%d/playbacks/%s/' % (C.serve(), page))

    def shows(want, why):
        try: pg.wait_for_function("id => window.__wm && (/[#&]map=([^&]*)/.exec(location.hash) || [])[1] === id", arg=want, timeout=30000); return True
        except Exception: rep.fail('%s: %s: %s' % (page, why, pg.evaluate('location.hash'))); return False

    def go():
        if not shows(main, 'it does not open on %s (SR-02)' % main): return
        rep.ok(pg.locator('#b-%s' % main).count() == 1 and pg.locator('#b-%s' % old).count() == 0, '%s: the Type of map menu should offer %s and not %s (SR-15)' % (page, main, old))
        lay = pg.evaluate("r => ['road', 'bank', 'stream', 'detail', '%s'].filter(k => { const m = __wm.mv.map, l = 'rc-' + r + '-' + k; return !(m.getLayer(l) && m.getLayoutProperty(l, 'visibility') !== 'none') })" % last, recon)   # Gettysburg's map stops short of the state line (SR-37)
        rep.ok(not lay, '%s: on %s these layers are not drawn: %s' % (page, main, lay))
        pg.wait_for_timeout(1200); ov = pg.evaluate("document.getElementById('ov').textContent"); rep.ok(all(n in ov for n in names), '%s: on %s the names %s are not all on the map' % (page, main, names))
        H = own(page)
        if any(f.endswith('.marks.json') for f in os.listdir(os.path.join(C.ROOT, 'playbacks', page))) and rep.ok(hasattr(H, 'close_marks'), '%s: it has files of fine marks and no close_marks() in tests/pages/own/' % page): H.close_marks(pg, rep, page, main, recon, asked)
        if hasattr(H, 'main_map'): H.main_map(pg, rep, page)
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
        if hasattr(own(page), 'close_marks'): own(page).close_marks(pg, rep, page, trial, recon, asked)
        pg.click('#panel [data-base="%s"]' % main, timeout=15000); shows(main, '%s gives no way back to %s' % (trial, main))
    try: go()
    except Exception as e: rep.fail('%s: trial map: %s' % (page, str(e).splitlines()[0]))
    rep.ok(not errs, '%s: page errors while the map was changed: %s' % (page, errs[:2])); pg.close()


# D-613 (1 Jan 2027, Morgan: "Keep them"): what the named texts lie over, of the units' symbols and names, and which of them are not drawn at all
KEPT_JS = """names => { const T = [...document.querySelectorAll('#ov text')], box = e => e.getBoundingClientRect(), gone = [], over = [];
  const units = T.filter(t => /ulab|ech/.test(t.getAttribute('class'))).concat([...document.querySelectorAll('#ov rect')]).map(e => [box(e), e.textContent || 'a symbol']).filter(u => u[0].width > 6);
  for (const n of names) { const t = T.find(t => t.textContent === n); if (!t) { gone.push(n); continue }
    const r = box(t); for (const u of units) if (r.left + 1 < u[0].right && u[0].left < r.right - 1 && r.top + 2 < u[0].bottom && u[0].top < r.bottom - 2) over.push(n + ' over ' + u[1]) }
  return [gone, over] }"""


def kept_names(br, rep, page):
    """the names a page keeps at every scale are on the map at the moments its line names, and none lies over a unit (D-613)"""
    want = KEPT.get(page)
    if not want: return
    for w, h in ((1440, 900), C.PHONE):
        pg = br.b.new_page(viewport={'width': w, 'height': h}); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.route('**/elevation-tiles-prod/**', lambda r: r.abort())
        for at in want['at']:
            pg.goto('about:blank'); pg.goto('http://127.0.0.1:%d/playbacks/%s/%s' % (C.serve(), page, at))
            pg.wait_for_function('window.__wm && document.getElementById("ov").innerHTML.length > 50', timeout=90000); pg.wait_for_timeout(1500)
            gone, over = pg.evaluate(KEPT_JS, want['names'])
            rep.ok(not gone, '%s %dx%d %s: these names are not on the map: %s' % (page, w, h, at, ', '.join(gone)))
            rep.ok(not over, '%s %dx%d %s: %s' % (page, w, h, at, '; '.join(sorted(set(over)))))
        rep.ok(not errs, '%s %dx%d: page errors: %s' % (page, w, h, errs[:2])); pg.close()


def alone(br, rep, page, full=False):
    """a page whose line says so, played to its end: no symbol hops, no name jumps, and it is as long as it was (D-541, D-625)"""
    if page in ALONE: C.judge_alone(br, page, rep, ALONE[page], full)


def quick_page(br, rep, page):
    fonts(br, rep, 'playbacks/%s/' % page)
    errs = []; pg, errs = C.open_stepped(br, page, 1440, 900, '', errs=errs, drawn=False); C.tick(pg, 10)
    s = pg.evaluate("(()=>{const m=document.getElementById('map'),q=document.querySelector('.maplibregl-canvas');return [m.clientWidth,m.clientHeight,q.clientWidth,q.clientHeight,!!document.getElementById('bopts')]})()")
    rep.ok(s[:2] == s[2:4], '%s 1440x900: the map has %dx%d px and is drawn at %dx%d (D-376)' % ((page,) + tuple(s[:4])))
    rep.ok(not errs, '%s 1440x900: page errors: %s' % (page, errs[:2])); pg.close()
    C.phone(br, page, rep, tail='', card=False, drawn=False)
    pictures(br, rep, page)
    relief(br, rep, page)
    dragoons(br, rep, page)
    kept_names(br, rep, page)
    alone(br, rep, page)
    standard_key(br, rep, page)
    main_map(br, rep, page); trial_map(br, rep, page)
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
    tops = 'app chapters playbacks courses for-students wars-and-campaigns index.html'.split()   # git archive stops at a folder main does not have
    tops = subprocess.run(['git', '-C', C.ROOT, 'ls-tree', '--name-only', 'origin/main', '--'] + tops, capture_output=True, text=True, check=True).stdout.split()
    subprocess.run('git archive origin/main %s | tar -x -C %s' % (' '.join(tops), other), shell=True, cwd=C.ROOT, check=True)
    was, now = (os.path.join(other, 'chapters', n + '.json') for n in ('hist-340-greene', 'greene-southern-campaign'))
    if os.path.exists(was) and not os.path.exists(now): shutil.copy(was, now)   # 30 Dec 2026: the chapter's new name, so main's pages open with the same ?chapter=
    return other


def drawn_frames(br, root, page, w, h, tail, n=1200):
    """the page's first `n` frames as it plays; on a page in views, those of every view in turn, each until nothing has changed for STILL frames. (Until 28 Dec 2026 only the first view was
    played: the lead-up's is a still picture, so its Views 2 to 4 were never compared.)"""
    pg, errs = C.open_stepped(br, page, w, h, tail, root=root, drawn=False)   # Gettysburg and Trenton show no symbol until play is pressed
    views = pg.evaluate('(()=>{const v=__wm.views();return v?v.n:0})()')
    for i in range(views):
        pg.evaluate("i=>__wm.viewGo(i,'play')", i); at = pg.evaluate('window.R.length')
        for k in range(1, n + 1):
            C.tick(pg); pg.evaluate('REC()')
            if k % 100 == 0 and k > STILL and pg.evaluate(STILL_JS, [at, STILL]): break
    if not views:
        pg.evaluate("document.getElementById('play').click()"); C.tick(pg, 2)
        if pg.evaluate("(()=>{const e=document.getElementById('ask-off');return !!e&&e.offsetParent!==null})()"): pg.evaluate("document.getElementById('ask-off').click()")   # a long battle asks first whether to stop each day (First Ypres): until 28 Dec 2026 its frames were 1,200 of a page that never began to play
        for _ in range(n): C.tick(pg); pg.evaluate('REC()')
    R = pg.evaluate('window.R'); pg.close(); return R


STILL = 300   # frames (24 s of the page): the longest a view waits between two of its events is far less
STILL_JS = """([at,n])=>{const R=window.R.slice(Math.max(at,window.R.length-n)),f=r=>JSON.stringify([r.t,r.c,r.u,r.mk,r.ln]);return R.length>=n&&R.every(r=>f(r)===f(R[0]))}"""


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
    and without it, and that nothing hops, is asked by tests/pages/check_table.py or the page's line in standard_pages.json (common.judge_aside)."""
    rule = lambda r: ((json.load(open(os.path.join(r, 'playbacks', page, 'battle.json'), encoding='utf-8')).get('playback') or {}).get('rules') or {}).get('set_aside')
    return rule(C.ROOT) != rule(root)


def same_rows(rep, other):
    for p in ROWS_MOVED:
        mine, main = os.path.join(C.ROOT, 'playbacks', p), os.path.join(other, 'playbacks', p)
        if open(os.path.join(mine, 'battle.json'), 'rb').read() == open(os.path.join(main, 'battle.json'), 'rb').read(): continue
        shutil.rmtree(main); shutil.copytree(mine, main); rep.note("frames: %s: its rows changed with Morgan's word (D-490); both players draw this branch's rows" % p)


def jobs(): return [(p, '') for p in pages()] + [('greene-lead-up-1780', C.CH)]


def frames(br, rep, sizes=((1440, 900),), only=None):
    """every drawn frame of every page alone (and the lead-up from the chapter) against origin/main's: each symbol's place, the camera and the clock"""
    if not C.git('diff', '--name-only', 'origin/main', '--', 'app').strip():
        rep.note('frames: app/ is as on origin/main, so every page draws as main draws it (byte for byte: check_preview.py); not played'); return
    other = main_copy(); same_rows(rep, other)
    for p, tail in jobs():
        if only and p not in only: continue
        for w, h in sizes:
            once = ''; asked = ''; wide = widened(other, p); fold = refolded(other, p); slide = slides(other, p) and not tail
            for _ in range(2):   # a change to the player draws the same difference every time; what comes once and not again is the machine's, and is noted
                A = drawn_frames(br, C.ROOT, p, w, h, tail); Z = drawn_frames(br, other, p, w, h, tail)
                if not rep.ok(any(r['t'] != A[0]['t'] for r in A) and any(r['u'] for r in A), 'frames: %s%s: the clock never moved or no symbol was drawn, so nothing was compared' % (p, ' (chapter)' if tail else '')): break
                D = [differs(x, y) for x, y in zip(A, Z)]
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
                if len(A) != len(Z): once = once or 'frames: %s%s: %d frames here, %d on origin/main' % (p, ' (chapter)' if tail else '', len(A), len(Z)); says = once; continue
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


def course_pages(br, rep):
    """the main page, the course pages and the chapter's start page: their fonts"""
    for path in COURSE_PAGES: fonts(br, rep, path)
    for path in PLAIN_PAGES: fonts(br, rep, path, zilla=False)


def full_page(br, rep, p):
    """everything the full tier asks of one page"""
    fonts(br, rep, 'playbacks/%s/' % p)
    pictures(br, rep, p); relief(br, rep, p); dragoons(br, rep, p); kept_names(br, rep, p); alone(br, rep, p, True); standard_key(br, rep, p); main_map(br, rep, p); trial_map(br, rep, p); map_switch.main(br, rep, p)
    for name in ('all_options', 'all_small_screens', 'all_map_room'): C.part(rep, name, '--pages', p)


def full(br, rep, only):
    """--tier full: every page, or the pages named; `course-pages` stands for the pages that are no battle's"""
    for p in only or pages() + ['course-pages']:
        if p == 'course-pages': course_pages(br, rep)
        else: full_page(br, rep, p)


if __name__ == '__main__':
    a = sys.argv[1:]; tier = a[a.index('--tier') + 1] if '--tier' in a else 'quick'
    only = a[a.index('--pages') + 1].split(',') if '--pages' in a else []
    rep = C.Report('standard (%s)' % tier); formats(rep); br = C.Browser()
    try:
        if '--frames' in a: frames(br, rep, only=only)
        elif '--frames-main' in a: frames_main(br, rep, only, int(a[a.index('--frames-main') + 1]))
        else:
            if tier == 'full': full(br, rep, only)
            else: quick(br, rep, only)
    finally: br.close()
    sys.exit(0 if rep.show() else 1)
