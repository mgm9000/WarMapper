r"""The regression check of the HIST 340 Greene chapter as a whole (`chapters/hist-340-greene.json` and its five pages), 21 Dec 2026, the check
diet: what check_fix10, check_fix13, check_fix20, check_fix21b, check_fix22 and check_fix23 asked of the chapter, without the snapshots.

  python3 tests/pages/chapter.py                the quick tier: the chapter file's rules (no browser); with the five recordings of a quick run, the chain
  python3 tests/pages/chapter.py --tier full    and the walk from the start page, Next and Back through the five pages; the scorecards in narrow panes

Rules and decisions held here:
  - D-260..D-264 (Fix 10): the five pages in order; Back opens the page before at its end, Next opens the next on its own view (SR-02, SR-04); the last
    leads back to the start page; "Open the full battle" once in the chapter, on the campaign, for Cowpens (D-171, 27 Dec 2026; none anywhere else, D-262), no clash drawn with its result; Gate I at the campaign's first moment, none on the lead-up
    (Gate 0 off, D-276) or Cowpens, Gate II at Guilford's last minute, Gates III and IV on the 1781 page; presenter mode offered on every page; the start
    page lists the five with their own titles;
  - D-291..D-300 (Fix 13): unit sizes for every Revolutionary War map (XXXX army, XXX corps, no dot, no two dots; militia with no mark or II;
    Morgan a brigade and Tarleton, Williams and Lee's Legion of 1781 regiments since 27 Dec 2026 (D-293, D-297); Greene and Cornwallis armies); GRH44 to
    GRH46 low;
  - D-429 (27 Dec 2026): no page of the chapter calls its own texts a draft, but the ten campaign rows Morgan has still to settle;
  - D-349..D-362 (Fix 20): no "Hessian and British" in the chapter (Trenton keeps its own); "Stewart" for Alexander Stewart, "Stuart" only for the
    other men;
  - D-377..D-383 (Fix 21b, SC-08): no historian's name in a sentence of the chapter file or its preview-only pages, but the listed exceptions;
  - D-397..D-405 (Fix 23, SC-13): the chain plays in 600 s or less at 1440x900 (gates' waits not counted); Guilford's battle moves within a quarter of
    Cowpens's speed (SC-14);
  - D-387..D-396 (Fix 22, SC-11): every gate's scorecard fits its pane, 200 to 420 px wide and on the real pages at six widths and two phones (full tier);
  - the promotion (22 Dec 2026, Session 7): the HIST 340 course page lists the chapter's five events in order, each opening in the chapter, its
    title opening the start page; no "preview" a visitor can read; the chapter's pages open to search engines; every link opens; Cowpens, the
    campaign and Guilford still open on their own without ?chapter=.
"""
import html as H, json, os, re, sys
import os, sys; sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); import fonts_ready  # noqa: E402,F401  every page opened here waits for its fonts
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C
import draft_mark   # common puts tools/ on the path

CHID = 'hist-340-greene'; ORDER = C.CHAPTER_PAGES
DRAGOONS = ('C-US-WASH', 'C-BR-17', 'C-BR-OGIL', 'C-BR-LEGC', 'G-US-WASH', 'G-US-LEEC', 'G-BR-TARL')   # SR-73 (D-452, 24 Dec 2026): the chapter's units the sources call dragoons; Lee's Legion of 1781 (GS-LE) stays cavalry, Morgan's word
SIZES = ((('GL-MO', 'C-US-MORGAN', 'GL-LE', 'G-BR-LES'), 'brigade'), (('C-BR-TARL', 'GC-WL', 'GS-LE'), 'regiment'))
DRAFT = re.compile(r'\bA draft\b|\bare drafts\b|^Draft\b|Morgan to review|Morgan has not read')
PREVIEW = ('greene-lead-up-1780', 'greene-sc-1781')   # the brief was retired on 23 Dec 2026: tools/consistency_check.py compares its page with the pointer the build writes
HIST = re.compile(r"\b(Johnson|McCrady|Coakley|Conn|Ward|Gordon|Moring|Boatner|Burke Davis|Davis|Hatch|Babits|Joshua Howard|Bearss|Fleming|Skinner|Moncure|Lipscomb|Saberton|Stryker|Draper|Lumpkin|Wickwire|Bellesiles|Lossing)\b")
EXCEPT = [('greene-sc-1781', "Johnson's spelling; McCrady writes Stuart"), ('greene-lead-up-1780', "Ward 1952; Wilson 2005")]
OTHERMEN = re.compile(r"James Stuart|Dugald Stuart|Lt\. Col\. Stuart|Stuart in |Stuart, Moffett|S143 Stuart|John Stuart|McCrady writes Stuart|Stuart's report|Stuart \(71st\)")
CHAIN = 600
FULL = [('greene-carolina-campaign', 'cowpens')]   # D-171 (Morgan, 27 Dec 2026: "Also provide a link to the battle."): the one "Open the full battle" of the chapter


def strings(o, path=''):
    if isinstance(o, dict):
        for k, v in o.items(): yield from strings(v, path + '.' + k)
    elif isinstance(o, list):
        for i, v in enumerate(o): yield from strings(v, '%s[%d]' % (path, i))
    elif isinstance(o, str): yield path, o


def formats(rep):
    import data_io
    promoted(rep)
    ch = C.chapter(); by = {e['page']: e for e in ch['playbacks']}
    # Fix 10: order, links, gates, presenter, the start page
    rep.ok(ch['order'] == ORDER, 'format: the chapter lists %s, not the five pages in order' % ch['order'])
    for i, p in enumerate(ORDER):
        e = by.get(p)
        if not rep.ok(e, 'format: %s has no entry in the chapter file' % p): continue
        L = e['links']; kinds = [(x['kind'], x.get('playback') or 'course') for x in L]
        want = ([('previous', ORDER[i - 1])] if i else []) + [('next', ORDER[i + 1] if i + 1 < len(ORDER) else 'course')]
        want += [('battle', q) for pg, q in FULL if pg == p]
        rep.ok(kinds == want, 'format: %s offers %s, not %s' % (p, kinds, want))
        for x in L:
            rep.ok(bool(x.get('full')) == ((p, x.get('playback')) in FULL and x['kind'] == 'battle'), 'format: %s offers "Open the full battle" (%s): only the campaign may, for Cowpens' % (p, x.get('playback')))
            if x['kind'] == 'previous': rep.ok(x.get('at') == C.battle(ORDER[i - 1])['time']['end'], 'format: %s: Back opens %s at %s, not at its end' % (p, x['playback'], x.get('at')))
            if x['kind'] == 'next': rep.ok(not x.get('at'), 'format: %s: Next carries an `at` (%s): the next page opens on its own view (SR-02, SR-04)' % (p, x.get('at')))
        if i + 1 == len(ORDER): rep.ok(L[-1].get('url') == '../../chapters/%s/' % CHID, 'format: the last page does not lead back to the chapter start page')
        rep.ok(not (e.get('clashes') or {}).get('result'), 'format: %s draws a clash with its result' % p)
        rep.ok((e.get('playback') or {}).get('presenter', {}).get('offer'), 'format: %s does not offer presenter mode' % p)
    gates = {p: [(g['id'], g['at']) for g in by[p].get('gates', [])] for p in ORDER}
    want = {'greene-lead-up-1780': [], 'cowpens': [], 'greene-carolina-campaign': [('GRG1', C.battle('greene-carolina-campaign')['time']['start'])],
            'guilford-courthouse': [('GRG2', C.battle('guilford-courthouse')['time']['end'])]}
    for p, w in want.items(): rep.ok(gates[p] == w, 'format: gates on %s are %s, not %s' % (p, gates[p], w))
    rep.ok([g[0] for g in gates['greene-sc-1781']] == ['GRG3', 'GRG4'], 'format: the 1781 page keeps Gates III and IV, not %s' % gates['greene-sc-1781'])
    page = open(os.path.join(C.ROOT, 'chapters', CHID, 'index.html'), encoding='utf-8').read()
    items = re.findall(r'<li>\s*<a href="\.\./\.\./playbacks/([^/]+)/\?chapter=%s">(.*?)<span>(.*?)</span>' % CHID, page, re.S)
    rep.ok([i[0] for i in items] == ORDER, 'format: the start page lists %s' % [i[0] for i in items])
    for p, t, s in items:
        b = C.battle(p); rep.ok(H.unescape(t).strip() == b['title'] and H.unescape(s).strip() == b.get('subtitle', ''), "format: the start page's entry for %s is not the page's own title and subtitle" % p)
    # Fix 13: unit sizes on every page of the chapter
    for p in ORDER:
        b = C.battle(p); U = {u['id']: dict(u) for u in b['units']}; marks = ((by[p].get('playback') or {}).get('symbols') or {}).get('marks') or {}
        for u, m in marks.items():
            if rep.ok(u in U, '%s: marks names %s, not a unit' % (p, u)): U[u].update(m)
        for t in b['tracks']:
            u = U[t['unit']]; e = marks.get(t['unit'], {}).get('echelon') or t.get('echelon') or u['echelon']; tid = t['id']
            if u['branch'] == 'naval': continue
            rep.ok(e not in ('detachment', 'squadrons'), '%s: %s is drawn with %s (D-292)' % (p, tid, e))
            rep.ok(not (u['branch'] == 'militia' and e not in ('unstated', 'battalion')), '%s: militia %s has size %s (D-293)' % (p, tid, e))
            rep.ok((u['branch'] == 'dragoons') == (tid in DRAGOONS), '%s: %s is %s (SR-73, D-452)' % (p, tid, u['branch']))
            rep.ok(not (tid in ('GL-GR4', 'GL-CW', 'GC-GR', 'GC-CW', 'G-US-ARMY', 'G-BR-ARMY', 'GS-GR') and e != 'army'), '%s: %s is %s, not an army' % (p, tid, e))
            for ids, size in SIZES:   # Morgan, 27 Dec 2026 (D-293, D-297): his command a brigade, X (it was XXX); Tarleton, Williams and Lee's Legion regiments, III; Leslie X as before
                rep.ok(not (tid in ids and e != size), '%s: %s is %s, not %s' % (p, tid, e, size))
        P = b['playback']
        for x in (P.get('groups') or []) + ((P.get('handoff') or {}).get('units') or []): rep.ok(x.get('echelon') not in ('detachment', 'squadrons'), '%s: the symbol %s is drawn with %s' % (p, x['label'], x['echelon']))
        if p == 'cowpens': rep.ok([x['echelon'] for x in P['groups'] + (P.get('handoff') or {}).get('units', [])] == ['brigade', 'regiment'], "cowpens: the group symbols are not Morgan's brigade and Tarleton's regiment")
    Hy = data_io.table('Revolutionary War', 'Hypotheses')
    for h in ('GRH44', 'GRH45', 'GRH46'):
        if rep.ok(Hy.has(h), 'no hypothesis %s' % h): rep.ok(Hy.get(h)['confidence'] == 'low', '%s is rated %s (SR-21)' % (h, Hy.get(h)['confidence']))
    # Fix 20: side names and Stewart
    chtxt = open(os.path.join(C.ROOT, 'chapters', CHID + '.json'), encoding='utf-8').read()
    rep.ok('Hessian and British' not in chtxt, 'format: the chapter file has "Hessian and British" %d times (D-350)' % chtxt.count('Hessian and British'))
    for p in ORDER:
        for f in ('battle.json', 'index.html'): rep.ok('Hessian and British' not in open(os.path.join(C.ROOT, 'playbacks', p, f), encoding='utf-8').read(), 'format: %s/%s has "Hessian and British"' % (p, f))
    rep.ok('Hessian and British' in open(os.path.join(C.ROOT, 'playbacks', 'trenton', 'battle.json'), encoding='utf-8').read(), 'format: Trenton has lost its "Hessian and British"')
    for src, t in [('the chapter file', chtxt)] + [(p + ' battle file', open(os.path.join(C.ROOT, 'playbacks', p, 'battle.json'), encoding='utf-8').read()) for p in ORDER]:
        for m in re.finditer('Stuart', t):
            rep.ok(OTHERMEN.search(t[max(0, m.start() - 40):m.end() + 40]), 'format: "Stuart" in %s (D-351: Stewart): ...%s...' % (src, t[max(0, m.start() - 40):m.end() + 30]))
    # D-429 (Morgan, 27 Dec 2026, "I have read this and its good"): no page of the chapter calls its own texts a draft
    for p in ORDER:
        for path, s in strings(C.battle(p)):
            if not path.startswith('.sources'): rep.ok(not DRAFT.search(s), 'D-429: %s%s still says it is a draft: %s' % (p, path, s[:120]))
    # Fix 21b: no historian's name in a sentence
    for p in PREVIEW:
        for path, s in strings({k: v for k, v in C.battle(p).items() if k != 'sources'}):
            if path.startswith('.reconstructions'): continue
            for m in HIST.finditer(s):
                rep.ok(any(pg == p and t in s for pg, t in EXCEPT), 'names: %s%s names %s (D-378): %s' % (p, path, m.group(0), s[max(0, m.start() - 50):m.end() + 50]))
    for path, s in strings({k: v for k, v in ch.items() if k != 'sources'}):
        for m in HIST.finditer(s): rep.fail('names: chapter file %s names %s (D-378): %s' % (path, m.group(0), s[:120]))


# Each page's play time from the chapter at 1440x900, measured on main on 21 Dec 2026 (the check diet; Fix 23's table). A quick run plays only the
# pages a fix touched and takes these for the others: a fix to one page's rows changes only that page's time. When app/ changed, every page may
# have, so the quick run plays all five (and the full tier always does).
# 27 Dec 2026 (D-171): the campaign 111 s with its opening paragraph (106 before).
SECONDS = {'greene-lead-up-1780': 89, 'cowpens': 131, 'greene-carolina-campaign': 111, 'guilford-courthouse': 128, 'greene-sc-1781': 136}
SPEED = {'cowpens': 34.5, 'guilford-courthouse': 35.9}


def chain(br, rep, pages=None, w=1440, h=900):
    """the chain's length and the two battles' speeds: played for the pages named, the measured figures for the others"""
    if pages is None or C.git('diff', '--name-only', 'origin/main', '--', 'app').strip(): pages = ORDER
    tot = 0; spd = {}; how = []
    for p in ORDER:
        if p in pages:
            R, kb, gates, errs = C.recording(br, p, w, h); sec = C.seconds(R); how.append('%s %.0f s played' % (p, sec))
            if p == 'cowpens': spd['c'] = C.speed(R, 412, 9999)
            if p == 'guilford-courthouse': spd['g'] = C.speed(R, 764, 9999)
        elif p not in SECONDS: R = C.recording(br, p, w, h)[0]; sec = C.seconds(R); how.append('%s %.0f s played (no time on record)' % (p, sec))
        else: sec = SECONDS[p]; how.append('%s %d s as measured' % (p, sec))
        tot += sec
    spd.setdefault('c', SPEED['cowpens']); spd.setdefault('g', SPEED['guilford-courthouse'])
    rep.ok(tot <= CHAIN, '%dx%d: the chain takes %.0f s (600 or less wanted, D-401): %s' % (w, h, tot, '; '.join(how)))
    rep.ok(0.75 <= spd['g'] / max(1e-6, spd['c']) <= 1.25, "%dx%d: Guilford's battle moves at %.1f px/s, Cowpens's at %.1f (within a quarter, D-399)" % (w, h, spd['g'], spd['c']))
    rep.note('%dx%d: chain %.0f s (%.1f min); Guilford battle %.1f px/s, Cowpens battle %.1f px/s' % (w, h, tot, tot / 60, spd['g'], spd['c']))


# The five events as Morgan's promotion prompt names them (22 Dec 2026): the course page takes them from the chapter file, the check from his words.
NAMES = ['Greene takes command, 1780', 'Battle of Cowpens, 17 January 1781', "Greene's campaign in the Carolinas, 17 January to 15 March 1781",
         'Battle of Guilford Courthouse, 15 March 1781', 'Greene in South Carolina, 29 March to 9 September 1781']
TITLE = "Greene's southern campaign, 1780 to 1781"
COURSE = os.path.join('courses', 'hist-340', 'index.html')
ALONE = ('cowpens', 'greene-carolina-campaign', 'guilford-courthouse')   # opened without ?chapter= by the website's tiles


def read_text(rel): return open(os.path.join(C.ROOT, rel), encoding='utf-8').read()


def seen(page):
    """the words of a plain HTML page as a visitor reads them"""
    return H.unescape(re.sub(r'<[^>]+>', ' ', re.sub(r'(?s)<(style|script)[^>]*>.*?</\1>', ' ', page)))


def promoted(rep):
    page = read_text(COURSE); start = read_text(os.path.join('chapters', CHID, 'index.html'))
    sec = re.search(r'(?s)id="chapter-%s".*?</section>' % CHID, page).group(0)   # the Greene part: Trenton's sits above it in the same day (D-520)
    links = re.findall(r'href="([^"]+)"', sec)
    want = ['../../chapters/%s/' % CHID] + ['../../playbacks/%s/?chapter=%s' % (p, CHID) for p in ORDER]
    rep.ok(links == want, 'course page: the American Revolutionary War section links %s, not the chapter and its five events in order' % links)
    got = [H.unescape(x) for x in re.findall(r'<p class="st">(.*?)</p>', sec)]
    rep.ok([x.replace('\u2019', "'") for x in got] == NAMES, 'course page: the events are named %s' % got)
    rep.ok(H.unescape(re.search(r'<h4 class="ct"><a [^>]*>(.*?)</a>', sec).group(1)) == TITLE, 'course page: the chapter is not titled "%s"' % TITLE)
    read = {p: bool(re.search(r'id="slot-%s".*?Reading: American Military History' % p, sec.split('</li>')[i])) for i, p in enumerate(ORDER)}
    rep.ok([p for p in ORDER if read[p]] == list(ALONE), 'course page: reading lines on %s, not on events 2 to 4' % [p for p in ORDER if read[p]])
    for name, t in (('course page', page), ('chapter start page', start)):
        rep.ok('preview' not in seen(t).lower(), '%s: still says "preview"' % name)
    ch = C.chapter()
    for name, o in [('chapter file', ch)] + [(p, C.battle(p)) for p in ORDER]:
        for path, x in strings({k: v for k, v in o.items() if k != 'sources'}):
            if not path.endswith(('.review', '.based_on')): rep.ok('preview' not in x.lower(), '%s%s: still says "preview": %s' % (name, path, x[:80]))
    for rel in [os.path.join('chapters', CHID, 'index.html')] + [os.path.join('playbacks', p, 'index.html') for p in ORDER]:
        rep.ok('name="robots" content="noindex"' not in draft_mark.strip(read_text(rel))[:600], '%s: still carries noindex' % rel)
    for p in ORDER: rep.ok(os.path.exists(os.path.join(C.ROOT, 'playbacks', p, 'index.html')), 'course page: %s is not built' % p)


def course(br, rep):
    """In the browser, desktop and phone: the course page reads without "preview" and every link of the section opens; and the three built pages
    still open on their own, with the Next and Back they had."""
    base = 'http://127.0.0.1:%d/' % C.serve()
    for w, h in ((1440, 900), C.PHONE):
        pg = br.b.new_page(viewport={'width': w, 'height': h}); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.goto(base + 'courses/hist-340/index.html')
        rep.ok('preview' not in pg.inner_text('body').lower(), 'course page %d: "preview" is visible' % w)
        rep.ok(pg.evaluate('document.documentElement.scrollWidth<=window.innerWidth'), 'course page %d: wider than the window' % w)
        hrefs = pg.eval_on_selector_all('#chapter-%s a[href]' % CHID, 'a=>a.map(x=>x.href)')
        rep.ok(len(hrefs) == 6, 'course page %d: %d links in the section, not 6' % (w, len(hrefs)))
        for url in hrefs:
            r = pg.goto(url); short = url.split(base)[1]
            if not rep.ok(r is None or r.ok, '%d: %s does not open' % (w, short)): continue
            if '/playbacks/' in url:
                pg.wait_for_function('window.__wm&&__wm.chapter&&document.getElementById("panel").innerHTML.length>50', timeout=90000)
                rep.ok(pg.evaluate('__wm.chapter().id') == CHID, '%d: %s did not open in the chapter' % (w, short))
                rep.ok('preview' not in (pg.title() + pg.inner_text('body')).lower(), '%d: %s: "preview" is visible' % (w, short))
            else: rep.ok('preview' not in pg.inner_text('body').lower(), '%d: %s: "preview" is visible' % (w, short))
        for p in ALONE:
            pg.goto(base + 'playbacks/%s/' % p)
            pg.wait_for_function('window.__wm&&__wm.chapter&&document.getElementById("panel").innerHTML.length>50', timeout=90000)
            rep.ok(not pg.evaluate('__wm.chapter().id'), '%d: %s without ?chapter= opened in a chapter' % (w, p))
            for x in C.battle(p).get('links', []):   # its own Next and Back lead somewhere that is there
                rel = x['url'].split('#')[0][6:] if x.get('url') else 'playbacks/%s/index.html' % x['playback']
                rep.ok(os.path.exists(os.path.join(C.ROOT, rel)), '%s on its own: its %s link leads nowhere (%s)' % (p, x['kind'], rel))
        rep.ok(not errs, 'course page and its links at %d: page errors: %s' % (w, errs[:3])); pg.close()
    rep.note('course page: 6 links open at 1440x900 and 390x844; %s open on their own' % ', '.join(ALONE))


def quick(br, rep, pages=None):
    course(br, rep)
    chain(br, rep, pages)


def pieces():
    """the full tier, cut so that no machine has all of it (28 Dec 2026)"""
    import event_buttons as E             # D-498 (26 Dec 2026): the event buttons on the five pages
    def buttons(br, rep, p): (E.battle if p in ('cowpens', 'guilford-courthouse') else E.views)(br, rep, p, C.CH); E.phone(br, rep, p, C.CH)
    P = {'course page and chain': quick}
    for p in C.CHAPTER_PAGES: P['event buttons ' + p] = lambda br, rep, p=p: buttons(br, rep, p)
    P['chapter_walk'] = lambda br, rep: C.part(rep, 'chapter_walk')                # Fix 10's walk: from the start page, Next and Back through the five pages, at three sizes
    P['chapter_sizes'] = lambda br, rep: C.part(rep, 'chapter_sizes')              # Fix 13's walk: the size marks and the Militia mark drawn on the five pages
    P['chapter_scorecards'] = lambda br, rep: C.part(rep, 'chapter_scorecards')    # Fix 22's walk: every gate's scorecard in narrow panes and on the real pages
    return P


if __name__ == '__main__':
    sys.exit(C.run(sys.modules[__name__], sys.argv[1:]))
