"""Build the playback pages.

Every battle's page is the same page (app/page.html) with that battle's battle file written into it (battle.json, in the one format
all battles share: docs/battle-file.md; tools/export_battles.py writes them). The pages share the app/ folder: the map library
(MapLibre GL JS), core.js (the map, the clock, reading a battle file), player.js (the playback) and core.css.

  python3 tools/build.py                     build playbacks/<battle>/index.html for the website (all battles), and the course pages
  python3 tools/build.py ypres               one battle only
  python3 tools/build.py courses             the course pages only: courses/<course>/index.html, from courses/<course>/course.json
                                             and the template courses/page.html (format: courses/README.md)
  python3 tools/build.py --bundle OUT        also write OUT/<battle>/ : the page with its own copy of app/ and its images, to host on its own
  python3 tools/build.py --single OUT        also write OUT/<battle>.html : one file with everything inside it, which opens from a folder with no web server
  python3 tools/build.py --preview ID OUT    a copy of the chapter preview ID (chapters/ID.json) to host elsewhere: app/, its pages and its start page
"""
import os, re, sys, json, html, base64, shutil

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import page_catalog
import reader_words
import draft_mark   # the "Draft" ribbon and the noindex tag every page on the draft site carries (29 Dec 2026)
# The pages, from the catalog (catalog.json, which tools/export_battles.py makes from the `status` column of the Playbacks sheets; since
# 29 Dec 2026, before that three lists typed here). To add, retire or hide a page, change its row and run the export: docs/battle-file.md.
#   BATTLES        every page that is built: final, draft and preview
#   PREVIEW_ONLY   the preview pages: built like the rest, but each asks search engines to leave it alone, however it is opened, and nothing
#                  links to it but the preview's start page
#   RETIRED        the retired pages: no longer built, a one-line pointer stands at the old address (the day, the address and the words), and
#                  every row of the data stays (tools/export_battles.py still writes its battle file: the Greene chapter's Cowpens opening view
#                  reads two symbols from the South Carolina orientation's)
BATTLES, PREVIEW_ONLY, RETIRED = page_catalog.lists(page_catalog.read())
FONT_DIR = 'vendor/fonts'   # the five font families (22 Dec 2026): fonts.css, its .woff2 files and their licences
APP_FILES = ['vendor/maplibre-gl.js', 'vendor/maplibre-gl.css', 'vendor/MAPLIBRE-LICENSE.txt', 'core.js', 'player.js', 'core.css'] + [
    FONT_DIR + '/' + f for f in sorted(os.listdir(os.path.join(ROOT, 'app', FONT_DIR)))]
# data-theme="dark": every map page is dark, like the website, whatever the reader's device is set to (Morgan, 31 Dec 2026: "All maps, every war")
HEAD = ('<!DOCTYPE html><html lang="en" data-theme="dark"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">%s'
        '<style>:root{color-scheme:light;padding:env(safe-area-inset-top,0px) 0 env(safe-area-inset-bottom,0px)}body{margin:0;font:14px system-ui}img{max-width:100%%}[hidden]{display:none!important}</style></head><body>\n')
MIME = {'.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.png': 'image/png', '.webp': 'image/webp'}


def read(path):
    return open(path, encoding='utf-8').read()


SITE = draft_mark.LIVE + 'maps/'   # an offline copy's way home, on www.war-mapper.com (29 Dec 2026). It ends in maps/ because the player
# also builds its links to chapters and other pages from this address; www.war-mapper.com/maps/ itself forwards to the home page


# The wars whose maps stand on the website's own page for the war and on no course page: {war id in the catalog: id in the website's data/wars-campaigns.json}
WAR_PAGES = {'WW1': 'world-war-1', 'PHW': 'philippine-war', 'ACW': 'us-civil-war'}


def way_back(battle):
    """The link at the top left of a map, as (address, from the repo's root or whole, words). 31 Dec 2026, Morgan: 'replace "WarMapper: all battles" with "Return
    to Campaign"', and the link goes to the campaign's page; on his picture of the link: it "should take a viewer to the higher level section of the set of
    pages the viewer is in". A map of a course page's chapter leads to that chapter there (the first chapter: to the top of the page); a map that stands on
    the website's page for its war, to that page (WAR_PAGES; Gettysburg to the Civil War's, which says "Coming soon" for now: Morgan's choice, the same
    day); any other to the main page, in the old words."""
    cat = page_catalog.read()
    for c in cat['courses']:
        if battle in c['pages']:
            ch = next(x['id'] for x in cat['chapters'] if x['id'] in c['chapters'] and battle in x['pages'])
            return c['path'] + ('' if ch == c['chapters'][0] else '#chapter-' + ch), 'Return to Campaign'
    war = next((p['war']['id'] for p in cat['pages'] if p['id'] == battle), None)
    if war in WAR_PAGES: return draft_mark.LIVE + 'war?id=' + WAR_PAGES[war], 'Return to Campaign'
    return '', 'WarMapper: all battles'


def map_strings(battle):
    """Every text a page may write over its map: the battle file's, and the chapter files' (their opening boxes are read at run time)."""
    docs, out = [battle], []
    chapters = os.path.join(ROOT, 'chapters')
    for f in sorted(os.listdir(chapters)):
        if f.endswith('.json'): docs += [p for p in json.loads(read(os.path.join(chapters, f))).get('playbacks', []) if p.get('page') == battle.get('id')]

    def walk(x):
        if isinstance(x, dict):
            for k, v in x.items():
                if k not in ('sources', 'record', 'quote', 'maps', 'base'): walk(v)
        elif isinstance(x, list):
            for v in x: walk(v)
        elif isinstance(x, str) and ' ' in x: out.append(x)
    for d in docs: walk(d)
    return out


def page(battle, app, home='../../', folder=None):
    """The page as one HTML document, with the shared files referenced under the path `app` and a link back to the main page at `home`.
    `folder` is where the battle file is, if not playbacks/<battle> (the orientation test, tests/orientation/demo)."""
    d = folder or os.path.join(ROOT, 'playbacks', battle)
    src = read(os.path.join(ROOT, 'app', 'page.html'))
    data = read(os.path.join(d, 'battle.json'))
    b = json.loads(data)
    assert src.count('__DATA__') == 1, battle
    for mark, text in (('__PAGETITLE__', b.get('playback', {}).get('page_title') or b['title']), ('__HEADING__', b['title']), ('__TAGLINE__', b.get('subtitle', ''))):
        src = src.replace(mark, html.escape(text, quote=False))
    out = src.replace('__DATA__', data.replace('</', '<\\/')).replace('__APP__', app)
    words = reader_words.box_pairs(map_strings(b))   # D-382: what the player changes in the text it writes over the map
    if any(words):
        mark = '<script id="data"'
        assert out.count(mark) == 1, battle
        out = out.replace(mark, '<script>window.WM_BOX=' + json.dumps(words, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/') + ';</script>\n' + mark)
    back, words = ('', 'WarMapper: all battles') if folder else way_back(battle)   # before __HOME__: the data is in already and holds none of these marks
    for mark, text in (('__BACK__', back if back.startswith('https:') else home + back), ('__BACKLABEL__', words), ('__HOME__', home)): out = out.replace(mark, text)
    title = re.search(r'<title>.*?</title>', out).group(0)
    head = HEAD.replace('<meta charset="utf-8">', '<meta charset="utf-8"><meta name="robots" content="noindex">', 1) if battle in PREVIEW_ONLY and not folder else HEAD
    return head % title + out.replace(title, '', 1) + '\n</body></html>\n'


def site_page(name):
    """playbacks/<name>/index.html as the draft site serves it: the page, its noindex tag and its Draft ribbon."""
    return draft_mark.add(page(name, '../../app'), draft_mark.address('playbacks/%s/index.html' % name))


def retired_page(name):
    """The pointer that stands where a retired page was (RETIRED): one line and a link, kept out of search results."""
    r = RETIRED[name]
    return ('<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex">'
            '<title>%s (retired)</title><style>body{margin:0;font:16px/1.5 system-ui;padding:2rem;max-width:40rem}</style></head><body>\n'
            '<p>This map (%s) was retired on %s. See <a href="%s">%s</a>.</p>\n</body></html>\n'
            % (esc(r['was']), esc(r['was']), esc(r['on']), esc(r['to']), esc(r['to_name'])))


# Pages that moved (30 Dec 2026; Morgan: no course number or class date in anything public). A short page stands at each old address and sends
# the reader on, so a link already shared still works: {old page: (new address, seen from the old one; old anchors renamed)}. OLD_CHAPTER_FILES:
# {old chapter id: new id}; the chapter file is copied to the old name too, for a map opened with the old ?chapter= in its address.
MOVED = {'courses/hist-340/index.html': ('../../for-students/american-revolution/', {'#chapter-hist-340-sc': '#chapter-greene-southern-campaign',
                                                                                    '#chapter-hist-340-greene': '#chapter-greene-southern-campaign',
                                                                                    '#c04': '#american-revolution'}),
         'courses/us-military-history/index.html': ('../../for-students/american-revolution/', {}),
         'courses/punic-wars/index.html': ('../../wars-and-campaigns/punic-wars/', {}),
         'courses/punic-wars/names.html': ('../../wars-and-campaigns/punic-wars/names.html', {}),
         'chapters/hist-340-greene/index.html': ('../greene-southern-campaign/', {})}
OLD_CHAPTER_FILES = {'hist-340-greene': 'greene-southern-campaign'}


def moved_page(to, anchors):
    """The short page at an old address: it goes to `to`, keeping the question part and the anchor (an old anchor takes its new name)."""
    return ('<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex">'
            '<title>This page has moved</title><script>(function(){var a=%s,h=location.hash;location.replace(%s+location.search+(a[h]||h))})()</script>'
            '<noscript><meta http-equiv="refresh" content="0; url=%s"></noscript>'
            '<style>body{margin:0;font:16px/1.5 system-ui;padding:2rem;max-width:40rem}</style></head><body>\n'
            '<p>This page has moved. <a href="%s">Go to its new address</a>.</p>\n</body></html>\n' % (json.dumps(anchors, sort_keys=True), json.dumps(to), to, to))


def build_moved():
    for path, (to, anchors) in MOVED.items():
        os.makedirs(os.path.dirname(os.path.join(ROOT, path)), exist_ok=True)
        open(os.path.join(ROOT, path), 'w', encoding='utf-8').write(draft_mark.add(moved_page(to, anchors), draft_mark.address(path)))
    for old, new in OLD_CHAPTER_FILES.items():
        shutil.copyfile(os.path.join(ROOT, 'chapters', new + '.json'), os.path.join(ROOT, 'chapters', old + '.json'))
    print('moved: %d old addresses' % (len(MOVED) + len(OLD_CHAPTER_FILES)))


MARKS = '.marks.json'   # the fine marks of a reconstructed map, fetched close up (25 Dec 2026, docs/battle-file.md, kind `marks`)


def images(battle):
    """The files beside a battle's page that it may ask for: its pictures and its marks files."""
    d = os.path.join(ROOT, 'playbacks', battle)
    return sorted(f for f in os.listdir(d) if os.path.splitext(f)[1].lower() in MIME or f.endswith(MARKS))


RELIEF_AT = '../../assets/relief/'   # where a page finds the ready-made relief (tools/make_relief.py), which several pages share
MIME_RELIEF = {'.avif': 'image/avif', '.heights': 'application/octet-stream'}


def relief_files(battle):
    """The ready-made relief files a battle's page names (23 Dec 2026), without their folder."""
    P = json.loads(read(os.path.join(ROOT, 'playbacks', battle, 'battle.json'))).get('playback') or {}
    out = [f for b in P.get('bases') or [] for f in ((b.get('terrain') or {}).get('picture') or {}).values()] + [q['file'] for q in P.get('shade_pictures') or []]
    assert all(f.startswith(RELIEF_AT) for f in out), battle
    return sorted({f[len(RELIEF_AT):] for f in out})


def fonts_inline():
    """app/vendor/fonts/fonts.css with every font file written into it as data, so an offline copy draws the same letters as the site. The
    licences go in too, as a comment: the fonts are copied with the page (OFL-1.1)."""
    d = os.path.join(ROOT, 'app', FONT_DIR)
    css, n = re.subn(r'url\(([\w.-]+\.woff2)\)', lambda m: 'url(data:font/woff2;base64,%s)' % base64.b64encode(open(os.path.join(d, m.group(1)), 'rb').read()).decode('ascii'),
                     read(os.path.join(d, 'fonts.css')))
    assert n == len([f for f in os.listdir(d) if f.endswith('.woff2')]), 'fonts.css and the files beside it differ'
    notices = '\n\n'.join(read(os.path.join(d, f)) for f in sorted(os.listdir(d)) if f.startswith('LICENSE'))
    assert '*/' not in notices and '</style' not in notices + css
    return css + '/*\n' + notices + '\n*/\n'


def single(battle):
    """One self-contained file: the shared styles, fonts and scripts are written into the page and the images become data URIs."""
    out = page(battle, '__APP__', SITE).replace('<a class="home" href="', '<a class="home" target="_blank" rel="noopener" href="', 1)   # from an offline copy or an artifact, the site opens in a new tab
    app = os.path.join(ROOT, 'app')
    tag = '<link rel="stylesheet" href="__APP__/%s/fonts.css">' % FONT_DIR
    assert tag in out, 'fonts.css'
    out = out.replace(tag, '<style>\n' + fonts_inline() + '</style>')
    for name in ('vendor/maplibre-gl.css', 'core.css'):
        tag = '<link rel="stylesheet" href="__APP__/%s">' % name
        assert tag in out, name
        out = out.replace(tag, '<style>\n' + read(os.path.join(app, name)) + '\n</style>')
    for name in ('vendor/maplibre-gl.js', 'core.js', 'player.js'):
        tag = '<script src="__APP__/%s"></script>' % name
        js = read(os.path.join(app, name))
        assert tag in out and '</script' not in js, name
        out = out.replace(tag, '<script>\n' + js + '\n</script>')
    d = os.path.join(ROOT, 'playbacks', battle)
    assets = []
    for f in images(battle):
        b = base64.b64encode(open(os.path.join(d, f), 'rb').read()).decode('ascii')
        assets.append('"%s":"data:%s;base64,%s"' % (f, 'application/json' if f.endswith(MARKS) else MIME[os.path.splitext(f)[1].lower()], b))
    for f in relief_files(battle):   # an offline copy has its relief without the internet
        assets.append('"%s":"data:%s;base64,%s"' % (RELIEF_AT + f, MIME_RELIEF[os.path.splitext(f)[1]], base64.b64encode(open(os.path.join(ROOT, 'assets', 'relief', f), 'rb').read()).decode('ascii')))
    marker = '<script id="data"'
    assert out.count(marker) == 1
    return out.replace(marker, '<script>window.WM_ASSETS={' + ','.join(assets) + '};</script>\n' + marker)


# ---- course pages: courses/<course>/course.json + courses/page.html -> courses/<course>/index.html ----------------------------------
# The course page is a short map packet (since 29 Nov 2026): a title, one line, then one section per entry of "sections" with its maps,
# and one Chicago-style bibliography at the bottom. The syllabus (class days, dates, readings) is no longer kept (format warmapper-course/2).


def esc(t):
    return html.escape(str(t), quote=True)


def course_path(cid):
    """Where a course's page stands, from the repo's root and under maps/ on the site: `path` in its course.json (30 Dec 2026, Morgan: "Must fix
    the web page directory hierarchy"), e.g. for-students/american-revolution. The course file itself stays in courses/<course>/."""
    path = json.load(open(os.path.join(ROOT, 'courses', cid, 'course.json'), encoding='utf-8'))['path']
    # two folders deep, so that the page's own links ('../../playbacks/...') hold
    assert path.split('/')[0] in draft_mark.COURSE_FOLDERS and len(path.split('/')) == 2, 'course %s: path %r is not <%s>/<name>' % (cid, path, '|'.join(draft_mark.COURSE_FOLDERS))
    return path


def validate_course(c, cdir):
    """The rules the course file has to keep (README of the courses folder): stop the build, saying which entry is at fault."""
    ids = [e['id'] for e in c['sections']]
    assert len(ids) == len(set(ids)), 'duplicate section ids in %s' % cdir
    slot_ids = [x['id'] for e in c['sections'] for x in e.get('playbacks', [])]
    assert len(slot_ids) == len(set(slot_ids)), 'duplicate playback slot ids'
    for e in c['sections']:
        for slot in e.get('playbacks', []):
            if slot.get('playback'):
                assert os.path.exists(os.path.join(ROOT, 'playbacks', slot['playback'], 'index.html')), '%s: playback %r is not built' % (slot['id'], slot['playback'])
            for k in slot.get('children', []) + ([slot['parent']] if slot.get('parent') else []):
                assert k in slot_ids, '%s: %s is not a slot' % (slot['id'], k)
    # chapter files listed on the page (since 22 Dec 2026): the chapter is this course's, open to search engines, every page built, and
    # every reading names one of its pages
    for e in c['sections']:
        for cf in e.get('chapter_files', []):
            ch, pages = chapter_listing(cf['id'])
            assert ch.get('course') == c['id'], '%s: chapter %s belongs to course %r' % (e['id'], cf['id'], ch.get('course'))
            assert not ch.get('noindex'), '%s: chapter %s is still a preview (noindex); a course page lists promoted chapters only' % (e['id'], cf['id'])
            for p, _, _ in pages:
                assert os.path.exists(os.path.join(ROOT, 'playbacks', p, 'index.html')), 'chapter %s: playback %r is not built' % (cf['id'], p)
            lines = cf.get('bylines') or {}; want = {slot_id(p, at) for p, _, at in pages}
            assert set(lines) == want and all(str(x).strip() for x in lines.values()), 'chapter %s: one byline for each map or view it lists; missing or unknown: %s' % (cf['id'], sorted(want ^ set(lines)))
            extra = set(cf.get('readings') or {}) - {p for p, _, _ in pages}
            assert not extra, 'chapter %s: readings for pages it does not have: %s' % (cf['id'], sorted(extra))
    # chapters (since 25 Nov 2026): an ordered group of a section's slots, e.g. orientation, battle, campaign, battle
    seen = set()
    for e in c['sections']:
        own = {x['id']: x for x in e.get('playbacks', [])}
        for ch in e.get('chapters', []):
            assert ch['id'] not in seen, 'duplicate chapter id %s' % ch['id']; seen.add(ch['id'])
            for k in ch['order']:
                assert k in own, '%s, chapter %s: %s is not a slot of this section' % (e['id'], ch['id'], k)
            for a, b in zip(ch['order'], ch['order'][1:]):   # two built neighbours must link to each other (Next links sheet)
                pa, pb = own[a].get('playback'), own[b].get('playback')
                if pa and pb:
                    la = json.load(open(os.path.join(ROOT, 'playbacks', pa, 'battle.json'), encoding='utf-8')).get('links', [])
                    lb = json.load(open(os.path.join(ROOT, 'playbacks', pb, 'battle.json'), encoding='utf-8')).get('links', [])
                    assert any(x['kind'] == 'next' and x['playback'] == pb for x in la), 'chapter %s: %s does not lead on to %s (add a row on the Next links sheet)' % (ch['id'], pa, pb)
                    assert any(x['kind'] == 'previous' and x['playback'] == pa for x in lb), 'chapter %s: %s does not lead back to %s' % (ch['id'], pb, pa)
        ins = [k for ch in e.get('chapters', []) for k in ch['order']]
        assert len(ins) == len(set(ins)), '%s: a slot is in two chapters' % e['id']
        chs = e.get('chapters', [])
        for i, ch in enumerate(chs):   # a chapter marked "gate": the storyline gate (27 Nov 2026)
            if ch.get('gate'):
                nxt = own.get(chs[i + 1]['order'][0], {}).get('playback') if i + 1 < len(chs) and chs[i + 1].get('order') else None
                bad = chapter_gate(ch, own, lambda pb: json.load(open(os.path.join(ROOT, 'playbacks', pb, 'battle.json'), encoding='utf-8')), c['id'], nxt)
                assert not bad, 'chapter %s, the storyline gate:\n  %s' % (ch['id'], '\n  '.join(bad))


def chapter_gate(ch, own, load, course, next_first=None):
    """The storyline gate (27 Nov 2026, the South Carolina storyline: Morgan, "at the end of 1a to 1d, there should be a summary and have the
    user click 'next' to move to the next section"). For a chapter marked "gate": true in course.json, every slot has its playback built;
    every playback ends with an end summary (Summaries kind end) and a bridge (its column bridge); each leads on to the next by a Next link
    and the next leads back; the last leads on to the course page, or, once the next chapter's first section is built, on to it (2 Dec 2026,
    the Punic Wars: the Aegates leads on to Hannibal's march). Returns the problems found, as a list of lines."""
    bad = []; order = ch['order']; pbs = [own[k].get('playback') for k in order]
    for k, pb in zip(order, pbs):
        if not pb: bad.append('%s: no playback built yet' % k)
    if bad: return bad
    files = {pb: load(pb) for pb in pbs}
    for pb in pbs:
        end = [x for x in files[pb].get('summaries', []) if x.get('kind') == 'end']
        if not end: bad.append('%s: no end summary (Summaries, kind end)' % pb)
        elif not end[0].get('bridge'): bad.append('%s: its end summary has no bridge (Summaries, column bridge)' % pb)
    for a, b in zip(pbs, pbs[1:]):
        if not any(x['kind'] == 'next' and x.get('playback') == b for x in files[a].get('links', [])): bad.append('%s does not lead on to %s (Next links)' % (a, b))
        if not any(x['kind'] == 'previous' and x.get('playback') == a for x in files[b].get('links', [])): bad.append('%s does not lead back to %s (Next links)' % (b, a))
    if not any(x['kind'] == 'next' and (x.get('course') == course or (next_first and x.get('playback') == next_first)) for x in files[pbs[-1]].get('links', [])):
        bad.append('%s, the last of the chapter, does not lead on to the course page (Next links: to_playback course:%s)' % (pbs[-1], course))
    return bad


def chapter_listing(cid):
    """A chapter file (chapters/<id>.json) as a course page lists it (22 Dec 2026, the Greene chapter's promotion): the file, and its pages in
    order, each with the name the chapter itself gives it (the label of the Next or Back that opens it). Nothing is typed a second time."""
    ch = json.load(open(os.path.join(ROOT, 'chapters', cid + '.json'), encoding='utf-8'))
    if ch.get('steps'):   # 26 Dec 2026 (D-520): a chapter in views lists its views, as its start page does; two pages of Trenton's share a title
        return ch, [(x['page'], x['title'], '#vw=%d' % x['view'] if x.get('view') else '') for x in ch['steps']]
    name = {x['playback']: x['label'] for e in ch['playbacks'] for x in e.get('links', []) if x.get('playback')}
    return ch, [(p, name[p], '') for p in ch['order']]


def slot_id(p, at):
    """The id of a chapter's entry on the course page: a page with two views is listed twice, under two ids."""
    return p + at.replace('#vw=', '-view-')


OPEN_WORDS = 'Goto map'   # the link that opens a map from a course page (Morgan, 31 Dec 2026)


def render_chapter_file(cf):
    """A chapter file on the course page: its title, which opens its start page, and its pages in order, each opening in the chapter."""
    ch, pages = chapter_listing(cf['id']); cid = esc(ch['id']); readings = cf.get('readings') or {}
    out = ['<a id="chapter-%s"></a>' % esc(k) for k in cf.get('old_ids', [])]   # an address that led to what this replaced still lands here
    out.append('<section class="chapter" id="chapter-%s"><h4 class="ct"><a href="../../chapters/%s/">%s</a></h4><ol class="chain">' % (cid, cid, esc(ch['title'])))
    for p, name, at in pages:
        sid = esc(slot_id(p, at))
        out.append('<li><div class="slot built" id="slot-%s" data-slot="%s"><p class="st">%s</p><p class="by">%s</p>' % (sid, sid, esc(name), esc(cf['bylines'][slot_id(p, at)])))
        if readings.get(p): out.append('<p class="sd">Reading: %s.</p>' % esc(readings[p]))
        out.append('<p class="state"><a href="../../playbacks/%s/?chapter=%s%s">%s</a></p></div></li>' % (esc(p), cid, at, OPEN_WORDS))
    out.append('</ol></section>')
    return ''.join(out)


def render_slot(slot, titles):
    built = bool(slot.get('playback'))
    out = ['<div class="slot%s" id="slot-%s" data-slot="%s" data-kind="%s">' % (' built' if built else '', esc(slot['id']), esc(slot['id']), esc(slot['kind']))]
    out.append('<p class="kind">%s</p><p class="st">%s</p><p class="sd">%s. Reading: %s.</p>' % (esc(slot['kind'].capitalize()), esc(slot['title']), esc(slot['dates']), esc(slot['amh'])))
    if slot.get('children'):
        out.append('<p class="sub">Battles in this campaign: %s</p>' % ', '.join('<a href="#slot-%s">%s</a>' % (esc(k), esc(titles[k])) for k in slot['children']))
    if built:
        out.append('<p class="state"><a href="../../playbacks/%s/">%s</a></p>' % (esc(slot['playback']), OPEN_WORDS))
    else:
        out.append('<p class="state">Not built yet</p>')
    out.append('</div>')
    return ''.join(out)


def render_chapter(ch, e, titles):
    """A chapter: an ordered group of the section's playbacks (orientation, battle, campaign, battle)."""
    own = {x['id']: x for x in e['playbacks']}
    out = ['<section class="chapter" id="chapter-%s"><h4 class="ct">%s</h4>' % (esc(ch['id']), esc(ch['title']))]
    if ch.get('about'):
        out.append('<p class="ca">%s</p>' % esc(ch['about']))
    out.append('<ol class="chain">' + ''.join('<li>%s</li>' % render_slot(own[k], titles) for k in ch['order']) + '</ol></section>')
    return ''.join(out)


def italics(text):
    """Chicago-style titles are kept in course.json between asterisks: *Title* becomes italic."""
    return re.sub(r'\*(.+?)\*', r'<em>\1</em>', esc(text))


def render_section(e, titles, pg):
    """One section of the packet: its title and its maps (the chapters first, then any slots in no chapter)."""
    out = ['<article class="day" id="%s">' % esc(e['id']), '<h3>%s</h3>' % esc(e['title'])]
    if e.get('playbacks') or e.get('chapter_files'):
        out.append('<h4>%s</h4>' % esc(pg['maps_heading']))
        out += [render_chapter_file(cf) for cf in e.get('chapter_files', [])]
        for ch in e.get('chapters', []):
            out.append(render_chapter(ch, e, titles))
        inch = {k for ch in e.get('chapters', []) for k in ch['order']}
        rest = [s for s in e.get('playbacks', []) if s['id'] not in inch]
        if rest:
            out.append('<div class="slots">' + ''.join(render_slot(s, titles) for s in rest) + '</div>')
    out.append('</article>')
    return ''.join(out)


def course_page(cdir):
    """<path>/index.html (course_path): the map packet, written from courses/<course>/course.json and the template courses/page.html."""
    c = json.load(open(os.path.join(cdir, 'course.json'), encoding='utf-8'))
    assert c['format'] == 'warmapper-course/2', c['format']
    validate_course(c, cdir)
    pg = c['page']
    tpl = read(os.path.join(ROOT, 'courses', 'page.html'))
    titles = {x['id']: x['title'] for e in c['sections'] for x in e.get('playbacks', [])}
    header = ['    <h1>%s</h1>' % esc(pg['title']), '    <p class="lead">%s</p>' % esc(pg['lead'])]
    if c.get('names_index'):   # since 2 Dec 2026 (W-08): a course with a names index links to it under the lead
        header.append('    <p class="lead"><a href="names.html">%s</a></p>' % esc(c['names_index']['link_text']))
    body = ['    ' + render_section(e, titles, pg) for e in c['sections']]
    if pg.get('references'):   # one bibliography for the whole packet, at the bottom of the page, in Chicago style, in alphabetical order
        body.append('    <section class="bibliography" aria-labelledby="bibliography"><h2 id="bibliography">%s</h2><ul class="bib">' % esc(pg['references_heading'])
                    + ''.join('<li>%s%s</li>' % (italics(r['text']), (' <a href="%s" target="_blank" rel="noopener">%s</a>' % (esc(r['url']), esc(r['url']))) if r.get('url') else '') for r in pg['references'])
                    + '</ul></section>')
    footer = ['    <p>%s</p>' % esc(pg['footer_note'])]
    out = tpl
    for mark, text in (('__PAGETITLE__', esc(pg['title'])), ('__DESCRIPTION__', esc(pg['lead'])), ('__HOME__', '../../')):
        out = out.replace(mark, text)
    return draft_mark.add(out.replace('__HEADER__', '\n'.join(header)).replace('__BODY__', '\n'.join(body)).replace('__FOOTER__', '\n'.join(footer)), draft_mark.address('%s/index.html' % course_path(c['id'])))


def names_index(gaz, forms, title, home='../../', maps=None):
    """The place-names index of a course (30 Nov 2026, the Punic Wars; Morgan: "searchable, filterable, a CSV"): one page listing every place of
    the Gazetteer with its ancient forms, its modern name and country, its kind and how sure the identification is, searchable by any name and
    filterable by kind, country and certainty; `maps` (place id -> playback page and view) gives each a "map" link. Returns (html, csv)."""
    import csv, io
    by = {}
    for f in forms: by.setdefault(f['place_id'], []).append(f)
    rows = []
    for g in sorted(gaz, key=lambda g: (str((by.get(g['place_id']) or [{'name': g.get('modern_name') or ''}])[0]['name']).lower())):
        fs = by.get(g['place_id'], []); main = [f for f in fs if (f.get('kind') or 'main') == 'main'] or fs
        rows.append({'id': g['place_id'], 'ancient': str(main[0]['name']) if main else '', 'forms': '; '.join('%s (%s%s)' % (f['name'], f.get('language') or '?', ', ' + f['kind'] if f.get('kind') and f['kind'] != 'main' else '') for f in fs),
                     'modern': g.get('modern_name') or '', 'country': g.get('modern_country') or '', 'kind': g.get('kind') or '', 'ident': g.get('ident_status') or '', 'note': reader_words.clean(g.get('modern_note') or ''),
                     'map': (maps or {}).get(g['place_id'])})
    buf = io.StringIO(); w = csv.writer(buf, lineterminator='\n'); w.writerow(['ancient', 'forms', 'modern', 'country', 'kind', 'certainty', 'note'])
    for r in rows: w.writerow([r['ancient'], r['forms'], r['modern'], r['country'], r['kind'], r['ident'], r['note']])
    opts = lambda k: ''.join('<option>%s</option>' % esc(v) for v in sorted({r[k] for r in rows if r[k]}))
    tr = ''.join('<tr data-k="%s" data-c="%s" data-i="%s"><td><b>%s</b><div class="f">%s</div></td><td>%s</td><td>%s</td><td>%s</td><td class="i-%s">%s</td><td>%s</td></tr>' % (
        esc(r['kind']), esc(r['country']), esc(r['ident']), esc(r['ancient']), esc(r['forms']), esc(r['modern']), esc(r['country']), esc(r['kind']), esc(r['ident']), esc(r['ident']),
        ('<a href="%s">map</a>' % esc(r['map'])) if r['map'] else '') for r in rows)
    html = ('<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>%s</title><link rel="stylesheet" href="%sapp/vendor/fonts/fonts.css"><style>'
            ':root{color-scheme:dark}body{font:15px/1.45 Inter,system-ui,Arial,sans-serif;margin:0;color:#e9e4d6;background:#080b10}a{color:#f0c874}main{max-width:1100px;margin:0 auto;padding:18px}'
            'h1{font:700 clamp(28px,5vw,40px)/1.1 "Zilla Slab",Georgia,serif}.bar{display:flex;gap:8px;flex-wrap:wrap;margin:10px 0}.bar input,.bar select{font:inherit;padding:6px 8px;border:1px solid #243246;border-radius:6px;background:#111924;color:#e9e4d6}'
            'table{border-collapse:collapse;width:100%%}th,td{text-align:left;padding:6px;border-bottom:1px solid #243246;vertical-align:top}th{font-size:12px;color:#9aa6b6}.f{font-size:12px;color:#9aa6b6}'
            '.i-certain{color:#8fcf9a}.i-probable{color:#f0c874}.i-disputed,.i-unknown{color:#e07a6b}tr[hidden]{display:none}@media (max-width:640px){td:nth-child(4),th:nth-child(4){display:none}}</style></head><body><main>'
            '<p><a href="%s">&larr; WarMapper</a></p><h1>%s</h1><p>Every place on these maps, by its ancient and its modern name. An identification marked probable, disputed or unknown is a judgement from the sources; the map draws the adopted one and the side pane gives the others.</p>'
            '<div class="bar"><input id="q" type="search" placeholder="Search an ancient or modern name" aria-label="Search"><select id="k"><option value="">Kind: all</option>%s</select>'
            '<select id="c"><option value="">Modern country: all</option>%s</select><select id="i"><option value="">Certainty: all</option>%s</select><a href="names.csv" download>Download CSV</a></div>'
            '<table><thead><tr><th>Ancient (forms)</th><th>Modern</th><th>Country</th><th>Kind</th><th>Certainty</th><th></th></tr></thead><tbody id="t">%s</tbody></table><p id="n"></p></main>'
            '<script>(function(){var q=document.getElementById("q"),k=document.getElementById("k"),c=document.getElementById("c"),i=document.getElementById("i"),R=[].slice.call(document.querySelectorAll("#t tr"));'
            'function f(){var s=q.value.trim().toLowerCase(),n=0;R.forEach(function(r){var ok=(!s||r.textContent.toLowerCase().indexOf(s)>=0)&&(!k.value||r.dataset.k===k.value)&&(!c.value||r.dataset.c===c.value)&&(!i.value||r.dataset.i===i.value);r.hidden=!ok;n+=ok});'
            'document.getElementById("n").textContent=n+" of "+R.length+" places"}[q,k,c,i].forEach(function(e){e.addEventListener("input",f)});f()})()</script></body></html>') % (
        esc(title), home, home, esc(title), opts('kind'), opts('country'), opts('ident'), tr)
    return html, buf.getvalue()


def build_courses():
    root = os.path.join(ROOT, 'courses')
    for name in sorted(os.listdir(root)):
        cdir = os.path.join(root, name)
        if os.path.exists(os.path.join(cdir, 'course.json')):
            out = course_page(cdir)
            path = course_path(name); pdir = os.path.join(ROOT, path); os.makedirs(pdir, exist_ok=True)
            open(os.path.join(pdir, 'index.html'), 'w', encoding='utf-8').write(out)
            print(path, 'index.html', len(out.encode('utf-8')))
            ni = json.load(open(os.path.join(cdir, 'course.json'), encoding='utf-8')).get('names_index')
            if ni:   # the place-names index (SR-47), from the Gazetteer and Name forms sheets: names.html and names.csv beside the course page
                import export_battles as E
                W = E.load()
                html_, csv_ = names_index(W['Gazetteer'], W['Name forms'], ni['title'], home='../../')
                html_ = draft_mark.add(html_, draft_mark.address('%s/names.html' % path))
                open(os.path.join(pdir, 'names.html'), 'w', encoding='utf-8').write(html_)
                open(os.path.join(pdir, 'names.csv'), 'w', encoding='utf-8').write(csv_)
                print(path, 'names.html', len(html_.encode('utf-8')), 'and names.csv (%d places)' % len(W['Gazetteer']))


CHAPTER_PAGE = '''<!DOCTYPE html><html lang="en" data-theme="dark"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
%(robots)s<title>%(title)s</title><link rel="stylesheet" href="../../app/vendor/fonts/fonts.css"><link rel="stylesheet" href="../../app/core.css">
<style>body{margin:0;background:var(--bg);color:var(--fg);font:16px/1.5 var(--body)}main{max-width:760px;margin:0 auto;padding:32px 20px}
h1{font:700 30px/1.2 var(--display);margin:6px 0 10px}.eyebrow{font:500 12px var(--mono);color:var(--muted);letter-spacing:.05em}
ol{padding-left:0;list-style:none;counter-reset:s}li{counter-increment:s;margin:0 0 12px}li a{display:block;padding:14px 16px;border:1px solid var(--line);border-radius:8px;background:var(--surface);text-decoration:none;color:var(--fg)}
li a:before{content:counter(s) ". ";color:var(--accent);font-weight:700}li a span{display:block;font-size:13px;color:var(--muted)}.note{font-size:13px;color:var(--muted)}</style></head>
<body><main><div class="eyebrow">%(eyebrow)s</div><h1>%(title)s</h1>
<p>%(how)s</p>
<ol>%(items)s</ol>%(note)s</main></body></html>
'''


def chapter_head(ch):
    """What differs between a preview's start page and a promoted chapter's (the chapter file's noindex). A preview asks search engines to leave
    it alone and says what it is; a promoted chapter links back to its course page (22 Dec 2026)."""
    if ch.get('noindex'):
        return {'robots': '<meta name="robots" content="noindex">', 'eyebrow': 'PREVIEW &middot; NOT YET LISTED',
                'note': '<p class="note">A preview for review: the pages are WarMapper&rsquo;s own, shown this chapter&rsquo;s way. Opened from anywhere else they are as before.</p>'}
    cid = ch['course']; code = json.load(open(os.path.join(ROOT, 'courses', cid, 'course.json'), encoding='utf-8')).get('code') or cid
    return {'robots': '', 'eyebrow': '<a href="../../%s/">&larr; %s maps</a>' % (html.escape(course_path(cid)), html.escape(code)), 'note': ''}


def build_chapters():
    """The start page of each chapter: chapters/<id>/index.html, from chapters/<id>.json (tools/export_battles.py writes it). Each entry opens
    the page with ?chapter=<id> (10 Dec 2026, Greene preview). A preview (noindex) is linked from nowhere; see chapter_head."""
    d = os.path.join(ROOT, 'chapters')
    if not os.path.isdir(d): return
    for f in sorted(os.listdir(d)):
        if not f.endswith('.json'): continue
        ch = json.load(open(os.path.join(d, f), encoding='utf-8')); cid = ch['id']
        if f[:-5] in OLD_CHAPTER_FILES: continue   # an old name's copy: its start page is the moved page
        items = ''; how = 'Read the pages in order. Where a page closes a phase it ends with a scorecard and the next phase&rsquo;s plans; every page ends with Next. Presenter mode is in Options (key P).'
        if ch.get('steps'):   # 25 Dec 2026 (D-475): a chapter whose bar counts its views across the pages lists those views, not the pages
            how = 'Press Next to go from one view to the next. Presenter mode is in Options (key P).'
            for x in ch['steps']: items += '<li><a href="../../playbacks/%s/?chapter=%s%s">%s</a></li>' % (x['page'], cid, '#vw=%d' % x['view'] if x.get('view') else '', html.escape(x['title']))
        for p in ([] if ch.get('steps') else ch['order']):
            b = json.load(open(os.path.join(ROOT, 'playbacks', p, 'battle.json'), encoding='utf-8'))
            items += '<li><a href="../../playbacks/%s/?chapter=%s">%s<span>%s</span></a></li>' % (p, cid, html.escape(b['title']), html.escape(b.get('subtitle', '')))
        out = CHAPTER_PAGE % dict(chapter_head(ch), title=html.escape(ch['title']), items=items, how=how)
        out = draft_mark.add(out, '' if ch.get('noindex') else draft_mark.address('chapters/%s/index.html' % cid))
        os.makedirs(os.path.join(d, cid), exist_ok=True)
        open(os.path.join(d, cid, 'index.html'), 'w', encoding='utf-8').write(out)
        print('chapters/%s' % cid, 'index.html', len(out.encode('utf-8')))


def preview_copy(cid, out):
    """A copy of one chapter preview to host on another site (Morgan, 10 Dec 2026: on his WarMapperWebPage site, in a folder of its own): the
    shared app/, the chapter file and start page, and each page it opens (its own pages and the full battles it links to), in the same folders,
    so every link inside works. Nothing else of the site is copied."""
    ch = json.load(open(os.path.join(ROOT, 'chapters', cid + '.json'), encoding='utf-8'))
    pages = list(ch['order'])
    for e in ch['playbacks']:
        for x in e.get('links', []):
            if x.get('full') and x['playback'] not in pages: pages.append(x['playback'])
    for f in APP_FILES:
        os.makedirs(os.path.dirname(os.path.join(out, 'app', f)), exist_ok=True); shutil.copyfile(os.path.join(ROOT, 'app', f), os.path.join(out, 'app', f))
    os.makedirs(os.path.join(out, 'chapters', cid), exist_ok=True)
    shutil.copyfile(os.path.join(ROOT, 'chapters', cid + '.json'), os.path.join(out, 'chapters', cid + '.json'))
    shutil.copyfile(os.path.join(ROOT, 'chapters', cid, 'index.html'), os.path.join(out, 'chapters', cid, 'index.html'))
    for p in pages:
        od = os.path.join(out, 'playbacks', p); os.makedirs(od, exist_ok=True)
        shutil.copyfile(os.path.join(ROOT, 'playbacks', p, 'index.html'), os.path.join(od, 'index.html'))
        for f in images(p): shutil.copyfile(os.path.join(ROOT, 'playbacks', p, f), os.path.join(od, f))
        if any((e.get('regional') or {}).get('page') == p for e in ch['playbacks']): shutil.copyfile(os.path.join(ROOT, 'playbacks', p, 'battle.json'), os.path.join(od, 'battle.json'))   # a battle of the chapter reads its regional map from here (D-475)
        for f in relief_files(p): os.makedirs(os.path.join(out, 'assets', 'relief'), exist_ok=True); shutil.copyfile(os.path.join(ROOT, 'assets', 'relief', f), os.path.join(out, 'assets', 'relief', f))
    open(os.path.join(out, 'index.html'), 'w', encoding='utf-8').write('<!DOCTYPE html><meta charset="utf-8"><meta name="robots" content="noindex"><meta http-equiv="refresh" content="0; url=chapters/%s/"><a href="chapters/%s/">%s</a>\n' % (cid, cid, html.escape(ch['title'])))
    print('preview copy of %s in %s: %d pages' % (cid, out, len(pages)))


def main(argv):
    args = list(argv); bundle = single_dir = None
    if '--preview' in args: i = args.index('--preview'); preview_copy(args[i + 1], args[i + 2]); return
    if '--bundle' in args: i = args.index('--bundle'); bundle = args[i + 1]; del args[i:i + 2]
    if '--single' in args: i = args.index('--single'); single_dir = args[i + 1]; del args[i:i + 2]
    only_courses = 'courses' in args
    if only_courses: args.remove('courses')
    battles = args or ([] if only_courses else BATTLES)
    for b in battles:
        assert b in BATTLES, b
        html = site_page(b)
        open(os.path.join(ROOT, 'playbacks', b, 'index.html'), 'w', encoding='utf-8').write(html)
        print(b, 'index.html', len(html.encode('utf-8')))
        if bundle:
            out = os.path.join(bundle, b)
            for f in APP_FILES:
                os.makedirs(os.path.dirname(os.path.join(out, 'app', f)), exist_ok=True)
                shutil.copyfile(os.path.join(ROOT, 'app', f), os.path.join(out, 'app', f))
            for f in images(b): shutil.copyfile(os.path.join(ROOT, 'playbacks', b, f), os.path.join(out, f))
            for f in relief_files(b): os.makedirs(os.path.join(out, 'relief'), exist_ok=True); shutil.copyfile(os.path.join(ROOT, 'assets', 'relief', f), os.path.join(out, 'relief', f))
            open(os.path.join(out, 'index.html'), 'w', encoding='utf-8').write(page(b, 'app', SITE).replace('"' + RELIEF_AT, '"relief/'))
        if single_dir:
            os.makedirs(single_dir, exist_ok=True)
            html = single(b)
            open(os.path.join(single_dir, b + '.html'), 'w', encoding='utf-8').write(html)
            print(b, 'single file', len(html.encode('utf-8')))
    if only_courses or not argv:
        for name in RETIRED: open(os.path.join(ROOT, 'playbacks', name, 'index.html'), 'w', encoding='utf-8').write(retired_page(name))
        build_courses()
        build_chapters()
        build_moved()


if __name__ == '__main__':
    main(sys.argv[1:])
