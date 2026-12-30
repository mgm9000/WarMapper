r"""The regression check of the Trenton chapter's two new pages, `trenton-lead-up-1776` (Views 1 and 2) and `trenton-aftermath-1777` (View 4),
on the pattern of lead_up.py (25 Dec 2026, Trenton in four views, Prompt 4). View 3 is the battle page `trenton`, which standard.py checks.

  python3 tests/pages/trenton_campaign.py                the quick tier: the files, the three views played through at 1440x900, Next and Back
  python3 tests/pages/trenton_campaign.py --tier full    and at 1920x1080 and 1280x720

What it holds: the box covers no force, flag, number or clash and does not scroll; every number on the map has its line and every numbered line
its number; the camera is still while a view plays; Next and Back run the chapter in order; the two new pages' forces are on no other page.
The audit (25 Dec 2026): the marches on the map's roads, the flags of Princeton and Trenton through 3 January, and the plan's two columns together.
View 3 from the chapter (Prompt 5): about 130 s, nine numbers in order at least 2 s apart, the clock still while the camera moves, the box
fitting without a scroll, nothing under it at the opening, and the end line in the words approved for View 4.
Morgan's review of 26 Dec 2026: "Trenton" once on View 2 (D-496), View 4's number 4 as Cornwallis sets out (D-497), the event buttons (D-498).
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C, event_buttons as E
import draft_mark   # common puts tools/ on the path

import re
CHAPTER = 'trenton-campaign'; TAIL = '?chapter=' + CHAPTER
LU, AF = 'trenton-lead-up-1776', 'trenton-aftermath-1777'
VIEWS = ((LU, 0, 5), (LU, 1, 6), (AF, 0, 8))      # page, its view, the numbered lines of its box
LENGTH = {(LU, 0): (6, 16), (LU, 1): (3, 14), (AF, 0): (50, 75)}   # seconds a view plays
END_LINE = '26 Dec: Washington recrosses the Delaware with 900 prisoners.'   # View 3's last words: View 4's line 1, as approved (D-476)
# View 3: a symbol on the move passes under number 3 (1440x900) and number 5 (1920x1080) for a moment; and the page keeps the opening's list of towns after they have left the screen
KNOWN_V3 = ('number 3 lies on T-US-STIR', 'number 5 lies on T-HE-ARTR')
NOW = """(()=>{const v=__wm.views(),b=document.querySelector('.vwb[id]')&&document.getElementById('vwbox'),c=%s;
 return {under:c.under,over:b?b.scrollHeight-b.clientHeight:0,marks:v.marks.map(x=>+x.n),lines:v.lines.map(x=>x.n).filter(x=>x!=null).map(Number),next:document.getElementById('vwnext').textContent}})()""" % C.CLEAR


def formats(rep):
    ch = json.load(open(os.path.join(C.ROOT, 'chapters', CHAPTER + '.json'), encoding='utf-8'))
    rep.ok(ch['order'] == [LU, 'trenton', AF] and ch['noindex'] is False and ch['course'] == 'hist-340', 'files: the chapter runs %s, noindex %s' % (ch['order'], ch['noindex']))
    rep.ok([(s['n'], s['page']) for s in ch['steps']] == [(1, LU), (2, LU), (3, 'trenton'), (4, AF)], 'files: the bar reads %s' % [(s['n'], s['page']) for s in ch['steps']])
    page3 = C.battle('trenton')['playback']['skip']; mine = [x for x in ch['playbacks'] if x['page'] == 'trenton'][0]['playback']['skip']
    rep.ok(mine[0]['note'] == page3[0]['note'] and mine[1]['note'] == END_LINE, "files: View 3's two notes are %s" % [x['note'] for x in mine])
    ours = {t['unit'] for p in (LU, AF) for t in C.battle(p)['tracks']}
    for p in sorted(os.listdir(os.path.join(C.ROOT, 'playbacks'))):
        if p in (LU, AF) or not os.path.exists(os.path.join(C.ROOT, 'playbacks', p, 'battle.json')): continue
        got = sorted(u['id'] for u in C.battle(p)['units'] if u['id'] in ours and u['id'].startswith(('TL-', 'TA-')))
        rep.ok(not got, "files: %s carries the chapter's forces: %s" % (p, got[:4]))
    connection(rep); audit(rep); public(rep)


CARD = 'playbacks/%s/?chapter=%s#vw=1' % (LU, CHAPTER)


def public(rep):
    """Made public (Morgan, 26 Dec 2026: "Yes to all, publish now"; D-520, D-521): the course page lists the four views, the main page's card opens
    View 1, and no page of the chapter shows "preview", a draft note or noindex"""
    read = lambda *p: open(os.path.join(C.ROOT, *p), encoding='utf-8').read()
    sec = re.search(r'(?s)id="chapter-trenton-campaign".*?</section>', read('courses', 'hist-340', 'index.html'))
    want = ['../../chapters/%s/' % CHAPTER] + ['../../playbacks/%s/?chapter=%s%s' % (p, CHAPTER, at) for p, at in ((LU, '#vw=1'), (LU, '#vw=2'), ('trenton', ''), (AF, '#vw=1'))]
    got = re.findall(r'href="([^"]+)"', sec.group(0)) if sec else None
    rep.ok(got == want, 'public: the course page links %s' % got)
    rep.ok('href="%s"' % CARD in read('index.html'), 'public: the main page card does not open View 1')
    for rel in [('chapters', CHAPTER, 'index.html')] + [('playbacks', p, 'index.html') for p in (LU, 'trenton', AF)]:
        t = draft_mark.strip(read(*rel))
        rep.ok('name="robots" content="noindex"' not in t[:600] and 'PREVIEW' not in t and 'A preview for review' not in t, 'public: %s still reads as a preview' % '/'.join(rel))
    for p in (LU, 'trenton', AF):
        t = json.dumps(C.battle(p)); left = re.findall(r'Morgan to review|by Claude \(Opus\)|data pilot spreadsheet', t)
        rep.ok(not left, 'public: %s still shows %s' % (p, left[:3]))


def connection(rep):
    """The connection rule still bites (25 Dec 2026): a standing force needs no event on a page in views but must say why it stood
    there, a marching one needs its event, and a tie must meet its place"""
    sys.path.insert(0, os.path.join(C.ROOT, 'tools')); import consistency_check as CC
    def fails(b): f = []; CC.movement_rules(b, f, []); return f
    for p in (LU, AF): rep.ok(not fails(C.battle(p)), 'connection: %s fails as it stands: %s' % (p, fails(C.battle(p))[:2]))
    cut = lambda b, e: [x.update(steps=[]) for x in b['events'] if x['id'] == e]
    b = C.battle(LU); cut(b, 'TLE07'); rep.ok(any('TL-DO' in f for f in fails(b)), 'connection: Donop marches with no event and nothing fails')
    b = C.battle(LU); del b['views']; rep.ok(any('TL-HE' in f for f in fails(b)), 'connection: off a page in views, a standing force with no event passes')
    b = C.battle(LU); [s.update(at=[[q[0] + 0.5, q[1]] for q in s['at']]) for t in b['tracks'] for s in t['steps'] if s['id'] == 'TL-CL-01']
    rep.ok(any('TL-CL-01' in f for f in fails(b)), 'connection: Clinton stands 40 km from Newport and nothing fails')
    for what, change in (('no purpose', lambda s: s.update(notes='Marched there.')), ('a purpose with no source', lambda s: s.update(notes='Purpose: to guard the river.')),
                         ('a purpose from a source the row does not cite', lambda s: s.update(sources=['S1']))):
        b = C.battle(LU); [change(s) for t in b['tracks'] for s in t['steps'] if s['id'] == 'TL-HE-01']
        rep.ok(any('TL-HE' in f for f in fails(b)), 'connection: a standing force with %s passes' % what)
    rep.ok(CC.chapter_next(LU) == 'trenton' and CC.chapter_next('mylae') is None, 'connection: the lead-up leads to %s in its chapter' % CC.chapter_next(LU))


def audit(rep, lead=None, after=None):
    """The audit of the chapter's rows (Morgan, 25 Dec 2026: "FIx these issues", D-490 to D-492): the marches keep to the roads the map draws, no place
    flies a flag its army has left, and the plan for Trenton is two columns under number 4"""
    b, a = lead or C.battle(LU), after or C.battle(AF)
    for f, w in ((b, 'lead-up'), (a, 'aftermath')):
        road = [s for t in f['tracks'] for s in t['steps'] if s.get('via_basis') == 'road']
        rep.ok(all(len(s['via']) > 3 for s in road) and len(road) >= {'lead-up': 3, 'aftermath': 19}[w], 'audit: %s: %d marches follow the roads (%s)' % (w, len(road), [s['id'] for s in road if len(s['via']) <= 3]))
    def holder(p, when):
        c = [x for x in next(q for q in a['places'] if q['id'] == p)['control'] if x['from'] <= when]; return c[-1]['held_by'] if c else None
    for p, when, who in (('TAP02', '1777-01-02T12:00', 'CR'), ('TAP02', '1777-01-03T10:30', 'US'), ('TAP02', '1777-01-03T14:00', 'CR'), ('TAP02', '1777-01-03T18:00', 'US'),
                         ('TAP01', '1777-01-03T10:00', 'CR'), ('TAP01', '1777-01-03T12:00', 'US')):
        rep.ok(holder(p, when) == who, 'audit: %s is held by %s at %s (%s wanted)' % (p, holder(p, when), when, who))
    plans = [i for t in b['tracks'] if t['id'] == 'TL-WA2' for i in t.get('intents') or []]
    rep.ok([i['id'] for i in plans] == ['TL-WA-P1', 'TL-WA-P2'], "audit: Washington's plan is %s (two columns wanted)" % [i['id'] for i in plans])


def fourth(R, rep, W):
    """D-497 (Morgan, 26 Dec 2026: "View 4, event 4 info should be highlighted 2 seconds earlier"): 29.5 s, not 31.5; and the others where they were"""
    P = [r for r in R if r.get('ph') == 'play']; nums = [x.get('number') for x in C.battle(AF)['views'][0]['lines']]; first = {}
    for i, r in enumerate(P):
        for m in r['mk']: first.setdefault(nums[int(m.split(':')[1])], i * C.STEP / 1000)
    for n, s in ((1, 4.0), (2, 10.9), (3, 22.0), (4, 29.5), (5, 33.6), (6, 38.2), (7, 38.6)):
        rep.ok(n in first and abs(first[n] - s) <= 0.35, '%s: number %d comes on at %s s (%.1f wanted)' % (W, n, first.get(n), s))


def once(br, rep):
    """D-496 (Morgan's review list, 26 Dec 2026): View 2 writes "Trenton" once, at every size"""
    for w, h in ((1920, 1080), (1600, 900), (1440, 900), (1366, 768), (1280, 720), C.PHONE):
        pg, errs = C.open_stepped(br, LU, w, h, TAIL + '#vw=2'); C.tick(pg, 30)
        n = pg.evaluate("[].filter.call(document.querySelectorAll('#ov text'),t=>/^Trenton$/.test(t.textContent)).length")
        rep.ok(n == 1, 'View 2 at %dx%d writes "Trenton" %d times at its end' % (w, h, n)); pg.evaluate("__wm.viewGo(1,'play')"); most = 0
        for _ in range(48): C.tick(pg, 4); most = max(most, pg.evaluate("[].filter.call(document.querySelectorAll('#ov text'),t=>/^Trenton$/.test(t.textContent)).length"))
        rep.ok(most <= 1, 'View 2 at %dx%d writes "Trenton" %d times while it plays' % (w, h, most)); pg.close()


def plans(br, rep, w, h):
    """View 2: both columns of Washington's plan come on with number 4, neither before it"""
    pg, errs = C.open_stepped(br, LU, w, h, TAIL + '#vw=2'); pg.evaluate("__wm.viewGo(1,'play')"); seen = []
    for _ in range(int(16000 / C.STEP)):
        C.tick(pg); seen.append(pg.evaluate("[__wm.views().marks.some(m=>+m.n===4),__wm.intents().map(x=>x.intent)]"))
    P = {'TL-WA-P1', 'TL-WA-P2'}
    rep.ok(P <= set(seen[-1][1]), 'plans %dx%d: at the end the map shows %s' % (w, h, seen[-1][1]))
    odd = [i for i, (n, on) in enumerate(seen) if len(P & set(on)) == 1]; rep.ok(not odd, 'plans %dx%d: one column shows without the other in %d frames' % (w, h, len(odd)))
    rep.ok(not errs, 'plans %dx%d: page errors: %s' % (w, h, errs[:3])); pg.close()


def view(br, rep, page, k, lines, w, h):
    W = '%s view %d %dx%d' % (page, k + 1, w, h)
    pg, errs = C.open_stepped(br, page, w, h, TAIL + '#vw=%d' % (k + 1))
    pg.evaluate("__wm.viewGo(%d,'play')" % k); pg.evaluate('window.R=[]'); still = 0
    for _ in range(1400):
        C.tick(pg); s = pg.evaluate('REC()'); r = pg.evaluate('window.R[window.R.length-1]')
        still = still + 1 if r.get('ph') == 'end' and not r.get('mv') else 0
        if still > 40: break
    R = pg.evaluate('window.R'); P = [r for r in R if r.get('ph') == 'play']
    if rep.ok(still > 40 and P, '%s: the view did not play to its end' % W):
        rep.ok(all(max(abs(a - b) for a, b in zip(r['c'], P[0]['c'])) < 1e-6 for r in P), '%s: the camera moves while the view plays' % W)
        C.covered(R, rep, W, skip=lambda r: r.get('ph') == 'ease')
        e = pg.evaluate(NOW); lo, hi = LENGTH[(page, k)]; secs = sum(1 for r in R if r.get('ph') == 'play') * C.STEP / 1000
        rep.ok(e['lines'] == list(range(1, lines + 1)), '%s: the box numbers its lines %s (1 to %d wanted)' % (W, e['lines'], lines))
        rep.ok(sorted(set(e['marks'])) == e['lines'], '%s: numbers on the map %s, lines in the box %s' % (W, sorted(set(e['marks'])), e['lines']))
        rep.ok(not e['under'] and e['over'] <= 0, '%s: under the box %s; the box scrolls by %d px' % (W, e['under'][:5], e['over']))
        if page == AF: fourth(R, rep, W)
        rep.ok(lo <= secs <= hi, '%s: the view plays for %.0f s (%d to %d)' % (W, secs, lo, hi))
        rep.note('%s: %.0f s' % (W, secs))
    rep.ok(not errs, '%s: page errors: %s' % (W, errs[:3])); pg.close()


def battle(br, rep, w, h):
    """View 3, the battle page opened from the chapter (Prompt 5)"""
    W = 'view 3 %dx%d' % (w, h)
    R, kb, _, errs = C.recording(br, 'trenton', w, h, TAIL)
    first, pairs = C.numbers(R, kb); secs = C.seconds(R)
    rep.ok([n for _, n in sorted(first)] == list(range(1, 10)), '%s: numbers shown %s (1 to 9 wanted)' % (W, [n for _, n in sorted(first)]))
    rep.ok(all(g >= 2 for _, _, g in pairs), '%s: numbers closer than 2 s: %s' % (W, [g for _, _, g in pairs if g < 2]))
    rep.ok(120 <= secs <= 140, '%s: the battle plays for %.0f s (120 to 140)' % (W, secs))
    rep.ok(not C.clock_while_camera(R), '%s: the clock runs while the camera moves' % W)
    under = [b for r in R[:20] for b in r.get('bad') or [] if 'under the box' in b]
    rep.ok(not under, '%s: at the opening: %s' % (W, sorted(set(under))[:4]))
    bad = sorted({b for r in R for b in r.get('bad') or [] if not b.startswith('TLP') and b not in KNOWN_V3})
    rep.ok(not bad, '%s: %s' % (W, bad[:5]))
    rep.ok(not errs, '%s: page errors: %s' % (W, errs[:3])); rep.note('%s: %.0f s' % (W, secs))
    pg, _ = C.open_stepped(br, 'trenton', w, h, TAIL, drawn=False); pg.evaluate("document.getElementById('play').click()"); C.tick(pg, 30)
    over = pg.evaluate("(()=>{const b=document.getElementById('vwbox');return b?b.scrollHeight-b.clientHeight:null})()")
    rep.ok(over is not None and over <= 0, '%s: the box scrolls by %s px' % (W, over)); pg.close()


def walk(br, rep):
    """Next and Back through the chapter, as a reader"""
    pg = br.b.new_page(viewport={'width': 1440, 'height': 900}); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.route('**/elevation-tiles-prod/**', lambda r: r.abort())
    def ready(): pg.wait_for_function('window.__wm&&__wm.mv', timeout=90000); pg.wait_for_timeout(2500)
    def at(): return pg.url.split('/playbacks/')[-1]
    def link(word): pg.evaluate("w=>[...document.querySelectorAll('[data-lnk]')].filter(b=>b.textContent.indexOf(w)>=0)[0].click()", word)
    pg.goto('http://127.0.0.1:%d/playbacks/%s/%s' % (C.serve(), LU, TAIL)); ready()
    pg.click('#vwnext'); pg.wait_for_timeout(1500); rep.ok(pg.evaluate('__wm.views().i') == 1, 'walk: Next from View 1 does not open View 2')
    pg.click('#vwnext'); pg.wait_for_url('**/playbacks/trenton/**'); ready()
    pg.goto('about:blank'); pg.goto('http://127.0.0.1:%d/playbacks/trenton/%s#at=1776-12-26T12:00' % (C.serve(), TAIL)); ready()   # by a blank page: a reload could lose the moment to the address the page itself writes about 2 s after it opens
    pg.wait_for_function("[...document.querySelectorAll('[data-lnk]')].length>1", timeout=90000)
    link('Open it →'); pg.wait_for_url('**/%s/**' % AF); ready()
    rep.ok('Start again' in pg.evaluate("document.getElementById('vwnext').textContent"), 'walk: View 4 does not offer to start again')
    pg.click('#vwback'); pg.wait_for_url('**/playbacks/trenton/**'); ready(); link('where it ends'); pg.wait_for_url('**/%s/**' % LU); ready()
    rep.ok(pg.evaluate('__wm.views().i') == 1, 'walk: Back from the battle does not open View 2 (%s)' % at())
    pg.click('#vwback'); pg.wait_for_timeout(2500); rep.ok(pg.evaluate('__wm.views().i') == 0, 'walk: Back from View 2 does not open View 1')
    pg.goto('about:blank'); pg.goto('http://127.0.0.1:%d/playbacks/%s/%s#vw=4' % (C.serve(), AF, TAIL)); ready()
    pg.click('#vwnext'); pg.wait_for_url('**/chapters/%s/**' % CHAPTER)
    rep.ok(not errs, 'walk: page errors: %s' % errs[:3]); pg.close()


def quick(br, rep, sizes=C.QUICK_SIZES):
    for w, h in sizes:
        for page, k, lines in VIEWS: view(br, rep, page, k, lines, w, h)
        plans(br, rep, w, h); battle(br, rep, w, h)
    walk(br, rep); once(br, rep)
    E.views(br, rep, LU, TAIL); E.battle(br, rep, 'trenton', TAIL); E.views(br, rep, AF, TAIL); E.none(br, rep, 'trenton')
    for p in (LU, 'trenton', AF): E.phone(br, rep, p, TAIL)


def full(br, rep, argv):
    for w, h in C.FULL_SIZES[1:]:
        for page, k, lines in VIEWS: view(br, rep, page, k, lines, w, h)
        battle(br, rep, w, h)


if __name__ == '__main__':
    sys.exit(C.run(sys.modules[__name__], sys.argv[1:]))
