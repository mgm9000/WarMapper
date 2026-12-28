"""Checks for a page in views (12 Dec 2026, the HIST 340 Greene lead-up, Session 1 of claude/hist-340-greene-lead-up-prompt.md in the Project).

  python3 tests/views/check_views.py          build the made-up page (tests/views/make_views_demo.py), then check it in headless Chrome
                                              (about two minutes). tests/preview/check_preview.py --browser runs the same checks.

On the made-up page of four views and its end gate (a made-up chapter, chapters/zz-views-check.json, written for the test and removed after;
none of it is history):
  - the box covers no force, flag, place, number or clash, at 1440 by 900 and 1920 by 1080, at the end of each view and while views 2 and 3
    play; its type is the largest of 20 to 16 px that fits, and a view that does not fit at 16 px is reported (never smaller);
  - every numbered line has its number on the map, and every number on the map has its line; a line with no number has no mark;
  - a number grows and shrinks once as the clock reaches it, then stays at its size;
  - the camera does not move inside a view: it changes only on Next (and Back);
  - Next and Back step view by view, then to the gate; presenter mode holds once a view (Right, Space, Page Down), and Left goes back;
  - the clock card shows the view's words in views 1 and 2, and a day in views 3 and 4;
  - on a phone there is no box over the map: a one-line card names the view, and the list is in the pane without its sources, which are under the i
    button (Fix 21, 19 Dec 2026);
  - in a view not in beats a plan's arrow is drawn into place from its force over 1.2 s, and takes its word when it is whole (SR-67, D-482, 28 Dec 2026);
  - a page without views (greene-carolina-campaign opened without ?chapter=; the South Carolina orientation, retired on 20 Dec 2026, was this page before) shows none of it.
"""
import json, os, sys
import os, sys; sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); import fonts_ready  # noqa: E402,F401  every page opened here waits for its fonts

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(ROOT, 'tests', 'preview'))
import make_views_demo as MV


def over(a, b, pad=0):
    return a[0] < b[2] - pad and b[0] < a[2] - pad and a[1] < b[3] - pad and b[1] < a[3] - pad


def browser(serve):
    from playwright.sync_api import sync_playwright
    fails = []; notes = []
    tp = os.path.join(ROOT, 'chapters', MV.CHAPTER_ID + '.json'); os.makedirs(os.path.dirname(tp), exist_ok=True)
    json.dump(MV.chapter(), open(tp, 'w', encoding='utf-8'))
    srv, port = serve(); url = 'http://127.0.0.1:%d/tests/views/demo/?chapter=%s' % (port, MV.CHAPTER_ID)
    exe = next((p for p in ('/usr/bin/google-chrome', '/usr/bin/chromium') if os.path.exists(p)), None)
    try:
        with sync_playwright() as pw:
            br = pw.chromium.launch(executable_path=exe, args=['--use-gl=swiftshader', '--enable-webgl', '--ignore-gpu-blocklist']) if exe else pw.chromium.launch()
            def open_(w, h, hash_=''):
                pg = br.new_page(viewport={'width': w, 'height': h}); errs = []
                pg.on('pageerror', lambda e: errs.append(str(e)))
                pg.goto(url + hash_); pg.wait_for_timeout(5000); return pg, errs
            V = lambda pg: pg.evaluate('__wm.views()')
            def clear(pg, tag):
                v = V(pg)
                if not v['box']: return v
                hit = [h['id'] for h in v['hits'] if over(v['box'], h['r'], 1)]
                if hit: fails.append('%s: the box covers %s' % (tag, ', '.join(sorted(set(hit))[:6])))
                return v
            def to_end(pg, limit=90):
                for _ in range(limit * 2):
                    v = V(pg)
                    if v['phase'] == 'end': return v
                    pg.wait_for_timeout(500)
                return V(pg)
            for w, h in ((1440, 900), (1920, 1080)):
                pg, errs = open_(w, h); sizes = []
                for i in range(4):
                    if i: pg.click('#vwnext')
                    pg.wait_for_timeout(3000)   # the camera's ease
                    v = V(pg); cams = []; peak = 0; seen = 0
                    while v['phase'] != 'end' and seen < 180:
                        cams.append((round(v['center'][0], 6), round(v['center'][1], 6), round(v['zoom'], 4)))
                        peak = max([peak] + [max(m['s'], m['peak']) for m in v['marks']])
                        if i in (1, 2) and seen % 6 == 3: clear(pg, '%dx%d view %d while it plays' % (w, h, i + 1))
                        pg.wait_for_timeout(250); seen += 1; v = V(pg)
                    if len(set(cams)) > 1: fails.append('%dx%d view %d: the camera moved inside the view (%d positions)' % (w, h, i + 1, len(set(cams))))
                    pg.wait_for_timeout(3500); v = clear(pg, '%dx%d view %d at its end' % (w, h, i + 1))
                    if v['i'] != i: fails.append('%dx%d: Next went to view %d, not %d' % (w, h, v['i'] + 1, i + 1))
                    want = sorted(L['n'] for L in v['lines'] if L['n'] is not None)
                    got = sorted({m['n'] for m in v['marks']})   # a set: a line tied to two places has its number at both (Fix 18)
                    if want != got: fails.append('%dx%d view %d: numbered lines %s but numbers on the map %s' % (w, h, i + 1, want, got))
                    if any(abs(m['s'] - 1) > 0.01 for m in v['marks']): fails.append('%dx%d view %d: a number still large at the end of the view' % (w, h, i + 1))
                    peak = max([peak] + [m['peak'] for m in v['marks']])   # the largest each number was drawn: a slow test browser may miss the moment
                    if want and i in (1, 2) and peak < 1.5: fails.append('%dx%d view %d: no number grew as the clock reached it (largest %.2f)' % (w, h, i + 1, peak))
                    if v['over']: notes.append('%dx%d view %d: the box is %d px too long at 16 px: Morgan to cut (rule 2)' % (w, h, i + 1, v['over']))
                    sizes.append('%d px' % v['px'])
                    clocks = {0: ('Fall 1804', ''), 1: ('1804', 'January to 30 November')}
                    if i in clocks and (v['clock'], v['clockNote']) != clocks[i]: fails.append('%dx%d view %d: the clock card reads %r %r' % (w, h, i + 1, v['clock'], v['clockNote']))
                    if i in (2, 3) and not v['clock'][:1].isdigit(): fails.append('%dx%d view %d: the clock card shows no day (%r)' % (w, h, i + 1, v['clock']))
                    if i in (2, 3) and not v['prog']: fails.append('%dx%d view %d: no progress line' % (w, h, i + 1))
                    if i in (0, 1) and v['prog']: fails.append('%dx%d view %d: a progress line on a view with clock words' % (w, h, i + 1))
                    if w == 1440: pg.screenshot(path=os.path.join(HERE, 'shot-view%d-%d.png' % (i + 1, w)))
                notes.append('%dx%d: box type %s for views 1 to 4' % (w, h, ', '.join(sizes)))
                if w == 1440:   # the check itself: move the map by hand so the forces lie under the box, and it must see them
                    pg.evaluate("(function(){var v=__wm.views(),m=__wm.mv.map,b=v.box,p=m.project(m.getCenter());m.jumpTo({center:m.unproject([p.x+(b[2]-b[0])*0.8,p.y]),zoom:m.getZoom()})})()")
                    pg.wait_for_timeout(1500); v = V(pg)
                    if not [h for h in v['hits'] if over(v['box'], h['r'], 1)]: fails.append('the box check did not see the forces moved under the box')
                    pg.evaluate('__wm.viewGo(3,"complete")'); pg.wait_for_timeout(3500)
                pg.click('#vwnext'); pg.wait_for_timeout(1200)
                c = pg.evaluate('__wm.chapter()'); v = V(pg)
                if not v['gate'] or c['gate'] != 'VG0': fails.append('%dx%d: Next after view 4 did not open the end gate (%s)' % (w, h, c['gate']))
                if 'next in this chapter' not in pg.inner_text('#panel').lower(): fails.append('%dx%d: the gate offers no Next' % (w, h))
                pg.click('#vwback'); pg.wait_for_timeout(3500); v = V(pg)
                if v['i'] != 3 or v['phase'] != 'end' or len(v['marks']) != 1: fails.append('%dx%d: Back from the gate did not show view 4 whole (%s %s, %d numbers)' % (w, h, v['i'] + 1, v['phase'], len(v['marks'])))
                if errs: fails.append('%dx%d: page errors: %s' % (w, h, '; '.join(errs[:3])))
                pg.close()
            # presenter mode: one hold a view
            pg, errs = open_(1440, 900)
            pg.evaluate('__wm.presenter.set(true)'); steps = []
            for k in ('ArrowRight', ' ', 'PageDown', 'ArrowRight'):
                pg.keyboard.press(k); pg.wait_for_timeout(600); steps.append(V(pg)['i'])
            if steps != [1, 2, 3, 4]: fails.append('presenter: Right, Space, Page Down did not step view by view to the gate (%s)' % steps)
            pg.keyboard.press('ArrowLeft'); pg.wait_for_timeout(600)
            if V(pg)['i'] != 3: fails.append('presenter: Left did not go back a view')
            pg.evaluate('__wm.viewGo(1,"play")'); v = to_end(pg)
            if v['phase'] != 'end' or pg.evaluate('__wm.chapter().presenter.held'): fails.append('presenter: view 2 did not play through to its one hold')
            notes.append('presenter: steps %s; view 2 played to its end with no hold inside it' % steps)
            if errs: fails.append('presenter: page errors: %s' % '; '.join(errs[:3]))
            pg.close()
            # a phone
            pg, errs = open_(390, 844, '#vw=2'); v = V(pg)
            card = pg.evaluate("(function(){var c=document.getElementById('vwcard');return c&&!c.hidden?c.textContent:''})()")
            if v['box'] is not None: fails.append('phone: a box over the map')
            if 'View 2 of 4' not in card: fails.append('phone: no card naming the view (%r)' % card)
            txt = pg.inner_text('#panel')
            if 'Echo Fort' not in txt or 'Made-up source' in txt: fails.append('phone: the list is not in the pane, or its sources are')
            pg.screenshot(path=os.path.join(HERE, 'shot-phone.png'))
            pg.evaluate("document.getElementById('binfo').click()"); pg.wait_for_timeout(400)
            if 'Made-up source' not in pg.evaluate("(document.querySelector('#panel .refs')||{}).textContent||''"): fails.append('phone: the sources are not under the i button')
            if errs: fails.append('phone: page errors: %s' % '; '.join(errs[:3]))
            pg.close()
            # 25 Dec 2026 (D-475): a plan's number beside its force in its side's colour, the word on its arrow, and the 1776 flag
            pg, errs = open_(1440, 900, '#vw=4'); pg.wait_for_timeout(3000)   # no drawing is asked for here: the arrow draws itself into place and then takes its word (D-482; before, only a drawing asked for by hand gave it one)
            q = pg.evaluate("""(()=>{const v=__wm.views(),r=v.marks[0]&&v.marks[0].r,u=v.hits.filter(h=>h.id==='VU-HQ')[0],c=s=>getComputedStyle(document.querySelector(s));
              const w=[...document.querySelectorAll('text.vwplan')].map(t=>t.textContent),old=[...document.querySelectorAll('svg text')].filter(t=>/: plan$/.test(t.textContent)).length;
              const n=v.hits.filter(h=>/^N:/.test(h.id))[0].r,m=a=>[(a[0]+a[2])/2,(a[1]+a[3])/2],a=m(n),b=m(u.r);
              return {w,old,d:Math.hypot(a[0]-b[0],a[1]-b[1]),box:c('.vwbox .vwn:not(.dash)').backgroundColor,map:c('g.vwmk circle:nth-of-type(2)').fill,blue:getComputedStyle(document.documentElement).getPropertyValue('--m-blue')}})()""")
            if q['w'] != ['plan'] or q['old']: fails.append('plan_marks: the arrow carries %r, and %d old words at its head' % (q['w'], q['old']))
            if q['d'] > 50: fails.append("plan_marks: the plan's number stands %.0f px from its force" % q['d'])
            if q['box'] != 'rgb(18, 79, 147)' or q['map'] != 'rgb(18, 79, 147)': fails.append('side_colours: the number is %s in the box and %s on the map, not the blue of its side' % (q['box'], q['map']))
            pg.evaluate('__wm.viewGo(0,"complete")'); pg.wait_for_timeout(3500)
            if not pg.evaluate("[...document.querySelectorAll('#ov g')].some(g=>{const f=[...g.children].map(x=>x.getAttribute&&x.getAttribute('fill'));return f.includes('#b22234')&&f.includes('#012169')&&f.includes('#c8102e')})"): fails.append('the 1776 flag is not drawn (thirteen stripes with the Union in the corner)')
            if errs: fails.append('the plan view: page errors: %s' % '; '.join(errs[:3]))
            pg.close()
            # SR-67, D-482 (28 Dec 2026): in a view not in beats a plan's arrow is drawn into place, from its force to its head, over 1.2 s, and takes its word when it is whole; on the page's own clock
            pg = br.new_page(viewport={'width': 1440, 'height': 900}); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
            pg.clock.install(); pg.goto(url); pg.wait_for_function("window.__wm&&document.getElementById('ov').innerHTML.length>50", timeout=90000); pg.wait_for_timeout(1500)
            pg.clock.pause_at(pg.evaluate('Date.now()') + 1000); pg.evaluate("__wm.viewGo(3,'play')"); A = []
            for _ in range(600):
                pg.clock.fast_forward(80)
                q = pg.evaluate("""(()=>{const g=document.querySelector('g.intent'),I=__wm.intents()[0];if(!g||!I)return null;const p=g.querySelectorAll('path')[2],s=p.getPointAtLength(0),e=p.getPointAtLength(p.getTotalLength());
                  return {grow:I.grow,len:p.getTotalLength(),from:[s.x,s.y],head:[e.x,e.y],word:document.querySelectorAll('text.vwplan').length}})()""")
                if q: A.append(q)
                if len(A) >= 30: break
            if len(A) < 30: fails.append("the plan's arrow: seen in %d frames, not 30" % len(A))
            else:
                full = A[-1]['len']; whole = next((i for i, q in enumerate(A) if q['grow'] >= 1), None)
                if A[0]['len'] > full * 0.5: fails.append("the plan's arrow comes on %.0f px long of %.0f: it is not drawn into place from its force (SR-67, D-482)" % (A[0]['len'], full))
                if any(b['len'] < a['len'] - 0.5 for a, b in zip(A, A[1:])): fails.append("the plan's arrow shortens while it is drawn into place")
                if max(b['len'] - a['len'] for a, b in zip(A, A[1:])) > full * 0.12: fails.append("the plan's arrow jumps by %.0f px of %.0f in one frame" % (max(b['len'] - a['len'] for a, b in zip(A, A[1:])), full))
                if whole is None or not 10 <= whole <= 16: fails.append("the plan's arrow is whole after %s frames of 80 ms, not about 1.2 s" % whole)
                if max(abs(q['from'][k] - A[-1]['from'][k]) for q in A[2:] for k in (0, 1)) > 1.5: fails.append("the plan's arrow does not start at its force while it is drawn")
                if any(q['word'] for q in A if q['grow'] < 1) or not A[-1]['word']: fails.append("the plan's word is not held until its arrow is whole")
                notes.append("the plan's arrow: %.0f px in its first frame seen, whole (%.0f px) after %s frames of 80 ms" % (A[0]['len'], full, whole))
            if errs: fails.append("the plan's arrow: page errors: %s" % '; '.join(errs[:3]))
            pg.close()
            # one bar of steps across two pages, and a battle's regional map from the chapter only
            tq = os.path.join(ROOT, 'chapters', MV.STEPS_ID + '.json'); json.dump(MV.steps_chapter(), open(tq, 'w', encoding='utf-8'))
            try:
                pg = br.new_page(viewport={'width': 1440, 'height': 900}); errs = []; pg.on('pageerror', lambda e: errs.append(str(e))); at = 'http://127.0.0.1:%d/' % port; ch = '?chapter=' + MV.STEPS_ID
                bar = lambda: pg.evaluate("[...document.querySelectorAll('.vwsteps button')].map(b=>(b.classList.contains('on')?'*':'')+parseInt(b.textContent))")
                lay = lambda: pg.evaluate("__wm.mv.map.getStyle().layers.filter(l=>/seaboard-1776/.test(l.id)).length")
                pg.goto(at + 'tests/views/demo/' + ch + '#vw=5'); pg.wait_for_timeout(5000); v = V(pg)   # step 5 is this page's view 4
                if v['i'] != 3 or bar() != [1, 2, 3, 4, '*5'] and bar() != ['1', '2', '3', '4', '*5']: fails.append('steps: #vw=5 opened view %d with the bar %s' % (v['i'] + 1, bar()))
                if 'VIEW 5 OF 5' not in pg.evaluate("document.getElementById('panel').textContent").upper(): fails.append('steps: the pane does not call it View 5 of 5')
                if 'Start again' not in pg.evaluate("document.getElementById('vwnext').textContent"): fails.append('steps: the last view offers no way back to the start')
                pg.click('.vwsteps button[data-vw="1"]'); pg.wait_for_timeout(600)
                if V(pg)['i'] != 1: fails.append('steps: step 3 did not go to view 2 of the page')
                with pg.expect_navigation(): pg.click('.vwsteps button[data-vs="0"]')
                pg.wait_for_timeout(5000)
                if '/playbacks/trenton/' + ch not in pg.url: fails.append('steps: step 1 opened %s' % pg.url)
                if not lay(): fails.append('regional: Trenton from the chapter has no regional map under it')
                if not pg.evaluate("[...document.querySelectorAll('[data-lnk]')].length"): fails.append('steps: no way back in the pane')
                pg.goto(at + 'playbacks/trenton/'); pg.wait_for_timeout(5000)
                if lay(): fails.append('regional: Trenton opened by itself draws the regional map of the chapter')
                if errs: fails.append('steps: page errors: %s' % '; '.join(errs[:3]))
                pg.close()
            finally:
                os.remove(tq)
            # a page without views
            pg = br.new_page(viewport={'width': 1440, 'height': 900}); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
            pg.goto('http://127.0.0.1:%d/playbacks/greene-carolina-campaign/' % port); pg.wait_for_timeout(5000)
            if pg.evaluate('__wm.views()') is not None or pg.evaluate("!!document.getElementById('vwbar')||!!document.getElementById('vwbox')"): fails.append('greene-carolina-campaign (no chapter) shows views')
            if errs: fails.append('greene-carolina-campaign (no chapter): page errors: %s' % '; '.join(errs[:3]))
            pg.close(); br.close()
    finally:
        srv.shutdown(); os.remove(tp)
    return fails, notes


def main():
    import check_preview as CP
    if MV.main(): print('FAIL: the made-up page or its format checks'); return 1
    fails, notes = browser(CP.serve)
    for n in notes: print('    ' + n)
    for f in fails: print('    FAIL ' + f)
    print('views: %s' % ('all checks kept' if not fails else '%d problem(s)' % len(fails)))
    return 1 if fails else 0


if __name__ == '__main__':
    sys.exit(main())
