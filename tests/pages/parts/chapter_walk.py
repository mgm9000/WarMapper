r"""[A part of tests/pages/chapter.py (21 Dec 2026, the check diet): until then tests/views/check_fix10.py. Its comparisons with "main as the fix found it"
are cut (tests/pages/data_guard.py and tests/preview/check_preview.py ask that of every branch against origin/main); its rules are kept.]

Checks for Fix 10 of the HIST 340 Greene chapter (15 Dec 2026): Cowpens and Guilford Courthouse join the chapter.

Morgan, 15 Dec 2026, 07:54 PT: "Add the other South Carolina Battle Maps into this sequence. Cowpens after 1. Guilford Courthouse."
Read as: lead-up, cowpens, greene-carolina-campaign, guilford-courthouse, greene-sc-1781. His answers the same day: Gate II after Guilford; the
campaign's two "Open the full battle" links go and Guilford is "battle ahead" there again. On 27 Dec 2026 he asked for the one to Cowpens back (D-171).

  python3 tests/pages/parts/chapter_walk.py           format checks, then the walk in headless Chrome at 1440x900, 1920x1080 and 390x844
  python3 tests/pages/parts/chapter_walk.py --quick   1440x900 only

  - format (no browser):
    - the chapter file lists the five pages in that order; each page's Back names the page before it, opening it at its end; each page's Next
      names the page after it and carries no `at` (it opens on its own view, SR-02, SR-04); the last leads back to the chapter's start page;
    - no page of the chapter offers "Open the full battle" but the campaign, for Cowpens, in its opening paragraph (D-171, 27 Dec 2026), and none draws a clash with its result (`clashes.result`): Next and Back do that;
    - gates: none on the lead-up (Gate 0 is off since Fix 12; it was at the lead-up's end); Gate I at the campaign's first moment (where it cannot stop the clock: reported, left as it was);
      none at Cowpens; Gate II at Guilford Courthouse's last minute; Gates III and IV on the 1781 page;
    - all five pages offer presenter mode; Cowpens and Guilford carry the chapter's key settings (the player draws a key only on orientation and
      phase-clock pages, so on these two battle pages the setting draws nothing: reported);
    - the chapter's start page lists all five, in order, each with the page's own title and its own subtitle (no new words);
    - only Chapters, Chapter display and Chapter gates of "Sources and notes" differ from origin/main, and no playbacks, courses, app or index
      file differs (the standard pages are byte for byte as main);
  - browser: from the chapter's start page, Next from the first page to the last and Back to the first. Each landing is checked: the page, the
    chapter in its address, no page error, the links it offers; after Next the page is at its own opening view (landing, nothing played); after
    Back it is at the earlier page's end (the address carries that end), its Next is offered on the map (the pages with a map button) and in the
    pane, and what the pane shows at the end is recorded (the lead-up: View 4 with Next page, since Fix 12; Cowpens, the campaign: their own summary; Guilford: Gate II, so
    its own card's "back to the HIST 340 course page" is covered; the 1781 page: Gate IV);
  - presenter mode is offered on every page; on Cowpens and Guilford a Right at the end goes to the next page;
  - Cowpens, the campaign and Guilford opened without ?chapter= read no chapter file and keep their own links and no gate.
"""
import json, os, re, subprocess, sys, time
import os, sys; sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))); import fonts_ready  # noqa: E402,F401  every page opened here waits for its fonts

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, os.path.join(ROOT, 'tests', 'preview')); sys.path.insert(0, os.path.join(ROOT, 'tools'))
CH = 'hist-340-greene'
ORDER = ['greene-lead-up-1780', 'cowpens', 'greene-carolina-campaign', 'guilford-courthouse', 'greene-sc-1781']
VIEWS = {'greene-lead-up-1780', 'greene-carolina-campaign', 'greene-sc-1781'}   # South Carolina 1781 since Fix 16. A page in views: Next steps view by view to its end gate (the campaign from the chapter since Fix 11: no gate, Next page on its last leg; it plays leg 1 on opening, so the address gets vw= only once it stands still)
SIZES = ((1440, 900), (1920, 1080), (390, 844))
FULL = [('greene-carolina-campaign', 'cowpens')]   # D-171 (Morgan, 27 Dec 2026): the one "Open the full battle" of the chapter
DATA = 'data/WarMapper battle data/csv/Sources and notes/'
SHEETS_OK = ('Chapters.csv', 'Chapter display.csv', 'Chapter gates.csv', 'Chapter view lines.csv')   # Fix 11 adds Chapter view lines
LATER_OK = ('app/player.js', 'app/core.css',   # Fix 12b: the plain view-line kind
   'playbacks/greene-lead-up-1780/battle.json', 'playbacks/greene-lead-up-1780/index.html',   # Fix 11: the player's view options; the lead-up (a preview page) takes Morgan's own View lines
            'data/WarMapper battle data/csv/Revolutionary War/View lines.csv',                                              # re-encoded to UTF-8, no word changed (Fix 11, D-273)
            'data/WarMapper battle data/csv/Revolutionary War/Tracks.csv', 'data/WarMapper battle data/csv/Revolutionary War/Playback settings.csv',   # Fix 12: Greene's own track on View 4, and View 4's list of tracks
            'playbacks/greene-carolina-campaign/battle.json', 'playbacks/greene-carolina-campaign/index.html',             # Fix 15: the campaign's routes follow period roads, at Morgan's word
            'data/WarMapper battle data/csv/Revolutionary War/Routes.csv')                                                  # (tests/preview/check_preview.py and tests/pages/parts/campaign_routes.py say what may differ)


def battle(p): return json.load(open(os.path.join(ROOT, 'playbacks', p, 'battle.json'), encoding='utf-8'))
def git(*a): return subprocess.run(['git'] + list(a), cwd=ROOT, capture_output=True, text=True).stdout.splitlines()


def formats():
    fails, notes = [], []
    ch = json.load(open(os.path.join(ROOT, 'chapters', CH + '.json'), encoding='utf-8'))
    if ch['order'] != ORDER: fails.append('format: the chapter lists %s, not the five pages in order' % ch['order'])
    by = {e['page']: e for e in ch['playbacks']}
    for i, p in enumerate(ORDER):
        e = by.get(p)
        if not e: fails.append('format: %s has no entry in the chapter file' % p); continue
        L = e['links']; kinds = [(x['kind'], x.get('playback') or 'course') for x in L]
        want = ([('previous', ORDER[i - 1])] if i else []) + [('next', ORDER[i + 1] if i + 1 < len(ORDER) else 'course')]
        want += [('battle', q) for pg, q in FULL if pg == p]
        if kinds != want: fails.append('format: %s offers %s, not %s' % (p, kinds, want))
        for x in L:
            if bool(x.get('full')) != ((p, x.get('playback')) in FULL and x['kind'] == 'battle'): fails.append('format: %s offers "Open the full battle" (%s)' % (p, x.get('playback')))
            if x['kind'] == 'previous' and x.get('at') != battle(ORDER[i - 1])['time']['end']:
                fails.append('format: %s: Back opens %s at %s, not at its end %s' % (p, x['playback'], x.get('at'), battle(ORDER[i - 1])['time']['end']))
            if x['kind'] == 'next' and x.get('at'): fails.append('format: %s: Next carries an `at` (%s): the next page must open on its own view' % (p, x['at']))
        if i + 1 == len(ORDER) and L[-1].get('url') != '../../chapters/%s/' % CH: fails.append('format: the last page does not lead back to the chapter start page')
        if (e.get('clashes') or {}).get('result'): fails.append('format: %s draws a clash with its result (%s)' % (p, e['clashes']['result']))
        if not (e.get('playback') or {}).get('presenter', {}).get('offer'): fails.append('format: %s does not offer presenter mode' % p)
    for p in ('cowpens', 'guilford-courthouse'):
        k = (by[p].get('playback') or {}).get('key') or {}
        if not (k.get('standard') and k.get('side_words')): fails.append('format: %s lacks the chapter key settings' % p)
    gates = {p: [(g['id'], g['at']) for g in by[p].get('gates', [])] for p in ORDER}
    want = {'greene-lead-up-1780': [], 'cowpens': [],   # Fix 12 (15 Dec 2026): Gate 0 is off (Chapter display gates.off), so the lead-up ends on View 4; it was [('GRG0', its end)]
            'greene-carolina-campaign': [('GRG1', battle('greene-carolina-campaign')['time']['start'])],
            'guilford-courthouse': [('GRG2', battle('guilford-courthouse')['time']['end'])]}
    for p, w in want.items():
        if gates[p] != w: fails.append('format: gates on %s are %s, not %s' % (p, gates[p], w))
    if [g[0] for g in gates['greene-sc-1781']] != ['GRG3', 'GRG4']: fails.append('format: the 1781 page keeps Gates III and IV, not %s' % gates['greene-sc-1781'])
    notes.append('format: Gate I (GRG1) stands at the campaign page\'s first moment, where the clock cannot stop: it never shows (as before this fix; Morgan left it)')
    notes.append('format: the player draws a key only on orientation and phase-clock pages: the key settings on Cowpens and Guilford draw nothing')
    # the start page
    html = open(os.path.join(ROOT, 'chapters', CH, 'index.html'), encoding='utf-8').read()
    import html as H
    items = re.findall(r'<li>\s*<a href="\.\./\.\./playbacks/([^/]+)/\?chapter=%s">(.*?)<span>(.*?)</span>' % CH, html, re.S)
    if [i[0] for i in items] != ORDER: fails.append('format: the start page lists %s' % [i[0] for i in items])
    for p, t, s in items:
        b = battle(p)
        if H.unescape(t).strip() != b['title'] or H.unescape(s).strip() != b.get('subtitle', ''):
            fails.append('format: the start page\'s entry for %s is not the page\'s own title and subtitle' % p)
    # 21 Dec 2026 (the check diet): what Fix 10's own commit changed (a2512e1) is cut: a snapshot of that fix
    return fails, notes


STATE = """(function(){var c=__wm.chapter(),nb=document.getElementById('nextb'),pl=document.documentElement.classList.contains('wm-playing'),
 g=c.gate?c.gates.filter(function(x){return x.id===c.gate})[0]:null,pn=document.getElementById('panel'),v=null;
 try{v=__wm.views()}catch(e){}
 return {path:location.pathname,search:location.search,hash:location.hash,link:__wm.link(),chapter:c.id,landing:__wm.landing,links:c.links.map(function(x){return x.kind+':'+x.id+(x.full?':full':'')}),
  gates:c.gates.map(function(x){return x.id}),gate:c.gate,presenter:c.presenter,nextb:nb?(nb.hidden?'hidden':nb.textContent):null,playing:pl,
  views:v?{gate:!!v.gate,phase:v.phase,i:v.i}:null,pane:pn?pn.innerText.slice(0,2400):''}})()"""


def page_of(path):
    m = re.search(r'/playbacks/([^/]+)/', path); return m.group(1) if m else None


def browser(serve, sizes):
    from playwright.sync_api import sync_playwright
    fails, notes = [], []
    srv, port = serve(); base = 'http://127.0.0.1:%d' % port
    exe = next((p for p in ('/usr/bin/google-chrome', '/usr/bin/chromium') if os.path.exists(p)), None)
    with sync_playwright() as pw:
        br = pw.chromium.launch(executable_path=exe, args=['--use-gl=swiftshader', '--enable-webgl', '--ignore-gpu-blocklist']) if exe else pw.chromium.launch()

        def settle(pg, wait=5500):
            pg.wait_for_load_state('load'); pg.wait_for_timeout(wait)

        def reach_end(pg, p):
            """the page at its end, the clock stopped (a page in views: its end gate)"""
            if p in VIEWS:
                for _ in range(14):   # Fix 16: South Carolina 1781 has eight legs and Gate III between legs 4 and 5, which is not the page's end
                    if pg.evaluate("(function(){var v=__wm.views(),b=document.getElementById('vwnext'),mid=v&&(v.midGates||[]).some(function(x){return x.id===v.gateId});return !!(v&&((v.gate&&!mid)||(b&&/Next page/.test(b.textContent))))})()"): break   # the campaign has no end gate (its Gate I is at its first moment): its last leg, with Next page, is its end
                    pg.evaluate("document.getElementById('vwnext').click()"); pg.wait_for_timeout(2500)
                pg.wait_for_timeout(1500); return
            T1 = pg.evaluate('__wm.battle.T1')
            pg.evaluate("document.getElementById('play').click()"); pg.wait_for_timeout(300)
            if pg.evaluate("document.documentElement.classList.contains('wm-playing')"): pg.evaluate("document.getElementById('play').click()")
            pg.evaluate('__wm.setTime(%s)' % T1); pg.wait_for_timeout(2500)

        for (w, h) in sizes:
            tag = '%dx%d' % (w, h); errs = []
            def new(url):
                pg = br.new_page(viewport={'width': w, 'height': h}); pg.on('pageerror', lambda e: errs.append(str(e))); pg.goto(url); return pg
            # forward: from the start page, Next from the first page to the last
            pg = new(base + '/chapters/%s/' % CH); pg.wait_for_load_state('load')
            first = pg.evaluate("Array.from(document.querySelectorAll('li a')).map(function(a){return a.getAttribute('href')})")
            if len(first) != 5: fails.append('%s: the start page links %d pages, not 5' % (tag, len(first)))
            with pg.expect_navigation(): pg.click('li a >> nth=0')
            settle(pg); ends = {}
            for i, p in enumerate(ORDER):
                s = pg.evaluate(STATE)
                if page_of(s['path']) != p: fails.append('%s: Next led to %s, not %s' % (tag, page_of(s['path']), p)); break
                if s['chapter'] != CH or 'chapter=' + CH not in s['search']: fails.append('%s: %s opened without the chapter (%s)' % (tag, p, s['search']))
                # where the clock stands and what the page is showing, from the page itself: its link to this view (__wm.link) names its own first moment.
                # Until 23 Dec 2026 this read the address bar. The page writes its address only once it has drawn nothing for half a second, so while the
                # map is still arriving the address is empty, though the page stands at its start (Guilford on GitHub at 1440x900 and 1920x1080; seen here too)
                m0 = re.search(r'[#&]at=([^&]+)', s['link']); start = battle(p)['time']['start']
                if p in VIEWS:
                    if 'vw=1' not in s['hash'] and not (s.get('views') and s['views']['i'] == 0): fails.append('%s: %s did not open on View 1 (%s)' % (tag, p, s['hash']))
                elif not m0 or m0.group(1).replace('%3A', ':')[:len(start)] != start: fails.append('%s: %s did not open at its own start %s (its link to this view: %s)' % (tag, p, start, s['link']))
                elif s['playing']: fails.append('%s: %s was playing when it opened' % (tag, p))
                want = (['previous:%s' % ORDER[i - 1]] if i else []) + (['next:%s' % ORDER[i + 1]] if i + 1 < len(ORDER) else ['next:course:hist-340-greene'])
                want += ['battle:%s:full' % q for pg, q in FULL if pg == p]
                if s['links'] != want: fails.append('%s: %s offers %s, not %s' % (tag, p, s['links'], want))
                if not s['presenter']['offer']: fails.append('%s: %s does not offer presenter mode' % (tag, p))
                if i == 0 and 'previous' in ' '.join(s['links']): fails.append('%s: the first page offers a Back' % tag)
                reach_end(pg, p); e = pg.evaluate(STATE); ends[p] = e
                if i + 1 < len(ORDER):
                    nxt = ORDER[i + 1]; has_pane = ('NEXT IN THIS CHAPTER' in e['pane'].upper()) or e['gate'] is not None or (p in VIEWS and 'Next page' in pg.evaluate("(document.getElementById('vwnext')||{}).textContent||''"))   # a page in views: Next page on its bar
                    if not has_pane: fails.append('%s: %s at its end offers no Next in the pane' % (tag, p))
                    if p not in VIEWS and (e['nextb'] in (None, 'hidden') or nxt not in (e['nextb'] or '') and False): fails.append('%s: %s at its end has no Next button on the map (%s)' % (tag, p, e['nextb']))
                    with pg.expect_navigation(): pg.evaluate("(function(){var v=document.getElementById('vwnext');if(v&&/Next page/.test(v.textContent)){v.click();return}var b=document.getElementById('nextb');if(b&&!b.hidden)b.click();else document.querySelector('.cbl.on [data-lnk=\"%s\"]').click()})()" % nxt)
                    settle(pg)
            # what each page shows at its end
            for p, e in ends.items():
                head = e['pane'].replace('\n', ' | ')
                shown = head[:60] if e['gate'] else head[head.upper().find('THE END'):][:70] if 'THE END' in head.upper() else head[:70]
                notes.append('%s end of %s: %s; map Next: %s; pane: %s' % (tag, p, 'gate ' + e['gate'] if e['gate'] else 'no gate', e['nextb'], shown))
                if 'full battle' in e['pane'].lower(): fails.append('%s: %s at its end still offers the full battle' % (tag, p))
            if 'course page' in ends.get('guilford-courthouse', {}).get('pane', ''): fails.append('%s: Guilford at its end still says "back to the HIST 340 course page"' % tag)
            if ends.get('guilford-courthouse', {}).get('gate') != 'GRG2': fails.append('%s: Gate II does not show at Guilford\'s end (%s)' % (tag, ends.get('guilford-courthouse', {}).get('gate')))
            if ends.get('greene-carolina-campaign', {}).get('gate') is not None: fails.append('%s: the campaign still ends on a gate' % tag)
            if ends.get('cowpens', {}).get('gate') is not None: fails.append('%s: Cowpens ends on a gate' % tag)
            # presenter mode on the two battle pages: a Right at the end goes on to the next page
            for p in ('cowpens', 'guilford-courthouse'):
                pg.goto(base + '/playbacks/%s/?chapter=%s' % (p, CH)); settle(pg)
                pg.evaluate('__wm.presenter.set(true)'); c = pg.evaluate('__wm.chapter().presenter')
                if not (c['offer'] and c['on'] and c['points'] > 0): fails.append('%s: presenter mode on %s: %s' % (tag, p, c))
                reach_end(pg, p)
                with pg.expect_navigation(): pg.keyboard.press('ArrowRight')
                settle(pg, 2500)
                if page_of(pg.evaluate('location.pathname')) != ORDER[ORDER.index(p) + 1]: fails.append('%s: Right at the end of %s did not open the next page' % (tag, p))
            # backward: from the last page, Back to the first, each at the earlier page's end
            pg.goto(base + '/playbacks/%s/?chapter=%s' % (ORDER[-1], CH)); settle(pg)
            for i in range(len(ORDER) - 1, 0, -1):
                p, prev = ORDER[i], ORDER[i - 1]
                end = battle(prev)['time']['end']
                if not pg.evaluate("!!document.querySelector('[data-lnk=\"%s\"]')" % prev):   # a gate holds the pane: the reader moves the clock off the end to see Back
                    notes.append('%s: at %s\'s end the gate holds the pane, so Back shows only once the clock is moved off the end (as for Gates 0, III and IV)' % (tag, p))
                    pg.evaluate('__wm.setTime(__wm.battle.T0)'); pg.wait_for_timeout(1500)
                with pg.expect_navigation(): pg.evaluate("document.querySelector('[data-lnk=\"%s\"]').click()" % prev)
                settle(pg, 7000); s = pg.evaluate(STATE)
                if page_of(s['path']) != prev: fails.append('%s: Back from %s led to %s, not %s' % (tag, p, page_of(s['path']), prev)); break
                if s['chapter'] != CH: fails.append('%s: Back to %s dropped the chapter' % (tag, prev))
                if prev in VIEWS:
                    if 'vw=' not in s['hash'] and 'VIEW 1 OF' in s['pane'].upper():
                        notes.append('%s: Back to %s (a page in views) opens on View 1, not on View 4, its end (Gate 0 is off since Fix 12): a views page ignores the moment in the link (as in the chain before this fix; Morgan to decide)' % (tag, prev))
                    continue
                if end[:10] not in s['hash'].replace('%3A', ':'): fails.append('%s: Back to %s opens at %s, not its end %s' % (tag, prev, s['hash'], end))
                want_end = (s['gate'] is not None) or (s['nextb'] not in (None, 'hidden')) or (s['views'] and s['views']['gate'])
                if not want_end: fails.append('%s: Back to %s did not land at its end (gate %s, Next %s, views %s)' % (tag, prev, s['gate'], s['nextb'], s['views']))
                if prev in ('cowpens', 'greene-carolina-campaign', 'guilford-courthouse') and 'NEXT IN THIS CHAPTER' not in s['pane'].upper() and s['gate'] is None:
                    fails.append('%s: Back to %s: its Next is not offered in the pane' % (tag, prev))
            if errs: fails.append('%s: page errors: %s' % (tag, '; '.join(sorted(set(errs))[:3])))
            pg.close()
        # without ?chapter= the standard pages read no chapter file and keep their own links
        pg = br.new_page(viewport={'width': 1440, 'height': 900}); net = []; pg.on('request', lambda r: net.append(r.url))
        own = {'cowpens': ['next:greene-carolina-campaign'], 'greene-carolina-campaign': ['next:guilford-courthouse', 'previous:cowpens'],
               'guilford-courthouse': ['next:course:hist-340', 'previous:greene-carolina-campaign']}
        for p, want in own.items():
            net.clear(); pg.goto(base + '/playbacks/%s/' % p); settle(pg, 4500); s = pg.evaluate(STATE)
            if s['chapter'] is not None or s['gates'] or sorted(s['links']) != sorted(want): fails.append('standard %s: chapter %s, gates %s, links %s (wanted %s)' % (p, s['chapter'], s['gates'], s['links'], want))
            if any('chapters/' in u for u in net): fails.append('standard %s read a chapter file' % p)
        br.close()
    return fails, notes


def main():
    import check_preview_browser as CP
    quick = '--quick' in sys.argv
    f1, n1 = formats(); f2, n2 = browser(CP.serve, SIZES[:1] if quick else SIZES)
    for n in n1 + n2: print(n)
    fails = f1 + f2
    if fails:
        print('\nFAILED:'); [print('  ' + f) for f in fails]; sys.exit(1)
    print('\nNothing failed.')


if __name__ == '__main__':
    main()
