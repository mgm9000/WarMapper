r"""[A part of tests/pages/chapter.py (21 Dec 2026, the check diet): until then tests/views/check_fix13.py. Its comparisons with "main as the fix found it"
are cut (tests/pages/data_guard.py and tests/preview/check_preview.py ask that of every branch against origin/main); its rules are kept.]

Checks for Fix 13 of the HIST 340 Greene chapter (16 Dec 2026): unit sizes and the Militia mark.

Morgan: "XXXX = Army (Greene), XXX = Corps (Morgan), XX = Division, X = Brigade, II = Battalion (Marion). Militia and Partisans are not normal military units
and can either have no symbol or use 'II'. For all Revolutionary War maps use this hierarchy." Morgan and Tarleton at Cowpens: both XXX. "Put 'Militia' inside
the unit box."
27 Dec 2026 (D-293, D-297): "Make Morgan a Brigade", Tarleton, Williams and Lee "III", Leslie "X". The Militia mark on all militia in this chapter; the standard pages keep their marks.

  python3 tests/pages/parts/chapter_sizes.py            format checks, then the five pages in headless Chrome at 1440x900, 1920x1080 and 390x844
  python3 tests/pages/parts/chapter_sizes.py --quick    1440x900 only

  - format: no force on the five pages has a dot (detachment) or a cavalry body two dots (squadrons); every militia unit has no mark or II; Morgan's command is a brigade
    and Tarleton's force a regiment in the units, the groups and the hand-off; Williams and Lee's Legion of 1781 are regiments, Leslie a brigade; Greene and Cornwallis are armies on every page that draws them; the chapter's marks name units of
    their page; Positions is byte for byte as origin/main; GRH44 to GRH46 are there and none is rated above low;
  - browser: View 4 draws Morgan X, Greene and Cornwallis XXXX, Marion as Militia with II; Cowpens opens with Morgan X and Tarleton III; at 07:15 from the chapter the
    militia are in the Militia frame, each clear of its own line, and opened without the chapter none is; the same at Guilford; the key has the two new
    lines where a page draws a key; no text of the word runs out of its frame.
"""
import functools, http.server, json, os, socketserver, subprocess, sys, threading
import os, sys; sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))); import fonts_ready  # noqa: E402,F401  every page opened here waits for its fonts
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE))); sys.path.insert(0, os.path.join(ROOT, 'tools'))
import data_io
PAGES = ('greene-lead-up-1780', 'cowpens', 'greene-carolina-campaign', 'guilford-courthouse', 'greene-sc-1781'); CH = '?chapter=hist-340-greene'
DRAGOONS = ('C-US-WASH', 'C-BR-17', 'C-BR-OGIL', 'C-BR-LEGC', 'G-US-WASH', 'G-US-LEEC', 'G-BR-TARL')   # SR-73 (24 Dec 2026): the chapter's units the sources call dragoons; Lee's Legion of 1781 (GS-LE) stays cavalry, Morgan's word
SIZES = ((('GL-MO', 'C-US-MORGAN', 'GL-LE', 'G-BR-LES'), 'brigade'), (('C-BR-TARL', 'GC-WL', 'GS-LE'), 'regiment'))


def formats():
    bad = []; ch = {e['page']: e for e in json.load(open(os.path.join(ROOT, 'chapters', 'hist-340-greene.json'), encoding='utf-8'))['playbacks']}
    for p in PAGES:
        b = json.load(open(os.path.join(ROOT, 'playbacks', p, 'battle.json'), encoding='utf-8')); U = {u['id']: dict(u) for u in b['units']}
        marks = ((ch[p].get('playback') or {}).get('symbols') or {}).get('marks') or {}
        for u, m in marks.items():
            if u not in U: bad.append('%s: marks names %s, not a unit' % (p, u)); continue
            U[u].update(m)
        drawn = [(t['id'], U[t['unit']], marks.get(t['unit'], {}).get('echelon') or t.get('echelon') or U[t['unit']]['echelon']) for t in b['tracks']]
        for tid, u, e in drawn:
            if u['branch'] == 'naval': continue
            if e in ('detachment', 'squadrons'): bad.append('%s: %s is drawn with %s' % (p, tid, e))
            if u['branch'] == 'militia' and e not in ('unstated', 'battalion'): bad.append('%s: militia %s has size %s' % (p, tid, e))
            if (u['branch'] == 'dragoons') != (tid in DRAGOONS): bad.append('%s: %s is %s (SR-73)' % (p, tid, u['branch']))
            if tid in ('GL-GR4', 'GL-CW', 'GC-GR', 'GC-CW', 'G-US-ARMY', 'G-BR-ARMY', 'GS-GR') and e != 'army': bad.append('%s: %s is %s, not an army' % (p, tid, e))
            for ids, size in (SIZES):
                if tid in ids and e != size: bad.append('%s: %s is %s, not %s' % (p, tid, e, size))
        P = b['playback']
        for x in (P.get('groups') or []) + ((P.get('handoff') or {}).get('units') or []):
            if x.get('echelon') in ('detachment', 'squadrons'): bad.append('%s: the symbol %s is drawn with %s' % (p, x['label'], x['echelon']))
        if p == 'cowpens' and [x['echelon'] for x in P['groups'] + (P.get('handoff') or {}).get('units', [])] != ['brigade', 'regiment']: bad.append("cowpens: the group symbols are not Morgan's brigade and Tarleton's regiment")   # 20 Dec 2026 (SC-20): Cowpens's hand-off from the orientation is gone, so its two hand-off symbols are too; the two groups remain
    H = data_io.table('Revolutionary War', 'Hypotheses')
    for h in ('GRH44', 'GRH45', 'GRH46'):
        if not H.has(h): bad.append('no hypothesis %s' % h)
        elif H.get(h)['confidence'] != 'low': bad.append('%s is rated %s' % (h, H.get(h)['confidence']))
    return bad


SYM = """(function(){var o=[];document.querySelectorAll('text.ech:not(.in)').forEach(function(t){var g=t.parentNode,w=g.querySelector('.milw'),r=g.querySelectorAll('rect'),L=g.parentNode.querySelector('.ulab');
  r=r.length?r[r.length-1].getBoundingClientRect():null;var q=w?w.getBoundingClientRect():null;
  o.push({m:t.textContent,mil:!!w,lab:L?L.textContent:'',fits:!q||!r||(q.left>=r.left+1&&q.right<=r.right-1)})});return o})()"""
LINES = """(function(){var bad=[];document.querySelectorAll('.milw').forEach(function(w){var r=w.parentNode.querySelector('rect').getBoundingClientRect();
  document.querySelectorAll('#ov path').forEach(function(p){if(p.getAttribute('fill')==='none'||p.parentNode.getAttribute('fill')==='none'){var W=+p.getAttribute('stroke-width');if(!(W>=4&&W<=6.5)||p.getAttribute('stroke')!==w.style.fill)return;
    var n=p.getTotalLength(),m=p.getScreenCTM();for(var i=0;i<=40;i++){var a=p.getPointAtLength(n*i/40).matrixTransform(m);if(a.x>r.left+4&&a.x<r.right-4&&a.y>r.top+4&&a.y<r.bottom-4){bad.push(i);return}}}})});return bad.length})()"""
KEY = "(function(){var b=document.getElementById('okb');if(!b)return null;var k=document.querySelector('.okl');return k?k.textContent:''})()"


def browser(sizes):
    from playwright.sync_api import sync_playwright
    class Q(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a): pass
    s = socketserver.ThreadingTCPServer(('127.0.0.1', 0), functools.partial(Q, directory=ROOT)); port = s.server_address[1]
    threading.Thread(target=s.serve_forever, daemon=True).start(); bad = []
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=os.environ.get('CHROME_BIN') or None)
        for w, h in sizes:
            def at(path, wait=4500):
                pg = b.new_page(viewport={'width': w, 'height': h}); pg.on('pageerror', lambda e: bad.append('%dx%d %s: %s' % (w, h, path, e)))
                pg.goto('http://127.0.0.1:%d/playbacks/%s' % (port, path)); pg.wait_for_timeout(wait)
                S = pg.evaluate(SYM); over = pg.evaluate(LINES); key = pg.evaluate(KEY); pg.close()
                for x in S:
                    if not x['fits']: bad.append('%dx%d %s: the word Militia runs out of its frame (%s)' % (w, h, path, x['lab']))
                return S, over, key
            def want(S, lab, m, mil, where):
                hit = [x for x in S if x['lab'].startswith(lab)]
                if not hit: bad.append('%s: no symbol named %s' % (where, lab))
                elif any(x['m'] != m or x['mil'] != mil for x in hit): bad.append('%s: %s is %s' % (where, lab, hit))
            W = '%dx%d ' % (w, h)
            S, o, key = at('greene-lead-up-1780/%s#at=1780-12-31&map=r75t&vw=4' % CH)
            for lab, m, mil in (('Greene', 'XXXX', False), ('Cornwallis', 'XXXX', False), ('Morgan', 'X', False), ('Marion', 'II', True)): want(S, lab, m, mil, W + 'View 4')
            if key is None or 'XXXXArmyXXXCorpsXXDivisionXBrigadeIIIRegimentIIBattalionICompany / Battery' not in key or 'Militia: no size mark unless one is known' not in key or 'horseshoe' in key or 'head-count' in key: bad.append(W + 'View 4: the key reads %r' % key)   # the size marks as a list (Morgan, 24 Dec 2026)
            S, o, key = at('cowpens/' + CH)
            if sorted(x['m'] for x in S) != ['II', 'III', 'X', 'XXXX', 'XXXX']:   # Fix 14 (16 Dec 2026): the opening draws Cornwallis, Greene and Marion too
                bad.append(W + 'Cowpens opens with %s' % S)
            want(S, 'Morgan', 'X', False, W + 'Cowpens opening'); want(S, 'Tarleton', 'III', False, W + 'Cowpens opening')
            S, o, key = at('cowpens/%s#at=1781-01-17T06:00&map=r81t&view=-81.41733,35.13450,7.00' % CH); want(S, 'Morgan', 'X', False, W + 'Cowpens 06:00'); want(S, 'Tarleton', 'III', False, W + 'Cowpens 06:00')
            for page, hash_, n, where in (('cowpens', '#at=1781-01-17T07:15&view=-81.8145,35.1352,16', 5, 'Cowpens 07:15'), ('guilford-courthouse', '#at=1781-03-15T13:10&view=-79.850,36.1325,15.2', 4, 'Guilford 13:10')):   # Fix 19 (17 Dec 2026): the view stands a little further west, clear of the page's new box
                S, o, key = at('%s/%s%s' % (page, CH, hash_)); m = [x for x in S if x['mil']]
                if w > 1000 and len(m) < n: bad.append(W + '%s from the chapter: %d militia symbols, not %d' % (where, len(m), n))
                if [x for x in m if x['m'] not in ('', 'II')]: bad.append(W + '%s: a militia symbol with a size other than II: %s' % (where, m))
                if o > (page == 'cowpens'): bad.append(W + '%s: %d militia frames lie on their own line' % (where, o))   # one at Cowpens: Hays, set aside by Morgan's headquarters beside him, as on the standard page
                S, o, key = at('%s/%s' % (page, hash_))
                if any(x['mil'] for x in S): bad.append(W + '%s without the chapter: a Militia frame is drawn' % where)
            for lab, vw in (('Marion', 6), ('Sumter', 3)):   # Fix 16 (16 Dec 2026): from the chapter the page is in views and a link names its leg, shown at its end; Sumter leaves the map after 17 Jul (D-130), so he is looked for on leg 3
                S, o, key = at('greene-sc-1781/%s#vw=%d' % (CH, vw)); want(S, lab, 'II', True, W + 'South Carolina 1781, leg %d' % vw)
            if key is None or 'XXXXArmyXXXCorps' not in key or 'Infantry' not in key or 'Foot (light' in key: bad.append(W + 'South Carolina 1781: the key reads %r' % key)   # the list, and Infantry for Foot (Morgan, 24 Dec 2026)
        b.close()
    s.shutdown(); return bad


if __name__ == '__main__':
    bad = formats(); print('format: %s' % ('all kept' if not bad else '%d failed' % len(bad)))
    bad += browser(((1440, 900),) if '--quick' in sys.argv else ((1440, 900), (1920, 1080), (390, 844)))
    for x in bad: print('FAIL:', x)
    print('check_fix13: %s' % ('all kept' if not bad else '%d failure(s)' % len(bad))); sys.exit(bool(bad))
