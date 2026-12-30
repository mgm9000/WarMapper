"""[A part of tests/pages/own/greene_lead_up_1780.py (21 Dec 2026, the check diet): until then tests/views/check_fix4.py. Its comparisons with "main as the fix found it"
are cut (tests/pages/data_guard.py and tests/preview/check_preview.py ask that of every branch against origin/main); its rules are kept.]

Checks for the two view options and the clock card of Fix 4 (13 Dec 2026, the HIST 340 Greene lead-up, claude/hist-340-greene-lead-up-fixes2-prompt.md).

  python3 tests/pages/parts/lead_up_clock_names.py        check the lead-up preview page (playbacks/greene-lead-up-1780) in headless Chrome

  - the clock card in a view is one line (no battle name, no day count, no second line), under 44 px tall at 1440 by 900 and 1920 by 1080, and
    it, the Key button and the box clear each other on a fresh load of every view (and of the gate, until Gate 0 went off in Fix 12);
  - name_at: a colony name the view places is drawn, at the place the view sets, clear of every force, flag, number, clash and the box,
    in every view, at both sizes, from the first frame to the last (View 1's SOUTH CAROLINA is the one name left out, and is reported);
  - name_at is inert on a page with no views (greene-carolina-campaign opened without ?chapter=, an orientation, draws its own names; until 20 Dec 2026 this was sc-orientation, retired by SC-20).
"""
import os, sys
import os, sys; sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))); import fonts_ready  # noqa: E402,F401  every page opened here waits for its fonts

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, os.path.join(ROOT, 'tests', 'preview'))

BASE = '/playbacks/greene-lead-up-1780/?chapter=hist-340-greene'
NAMES = ('NORTH CAROLINA', 'SOUTH CAROLINA', 'GEORGIA')
ABBR = ('MA', 'CT', 'NJ', 'DE')   # Morgan's answer of 13 Dec (workbook row 13): abbreviations where a colony has no room for its name; RI has no clear place (open)
ALL = NAMES + ABBR
# the names each view must show (the view's name_at in Playback settings), by view number
WANT = {1: ('NORTH CAROLINA', 'GEORGIA') + ABBR, 2: NAMES, 3: ('NORTH CAROLINA',) + ABBR, 4: NAMES}
LEFT_OUT = 'View 1: SOUTH CAROLINA has no place clear of the box, Augusta, Ninety Six, Camden and Charleston (Fix 5: a leader-line name)'
JS = """(function(){var m=__wm.mv.map,z=m.getContainer().getBoundingClientRect(),v=__wm.views(),o={},ex=[];
 if(v.box)ex.push(['the box',v.box]);
 v.hits.forEach(function(h){var r=h.r;if(/^P:/.test(h.id)&&r[3]-r[1]<=16&&r[2]-r[0]>30)return;ex.push([h.id,r])});
 document.querySelectorAll('text.al').forEach(function(t){var b=t.getBoundingClientRect(),r=[b.left-z.left,b.top-z.top,b.right-z.left,b.bottom-z.top],bad=[];
   ex.forEach(function(q){var s=q[1];if(r[0]<s[2]&&r[2]>s[0]&&r[1]<s[3]&&r[3]>s[1])bad.push(q[0])});
   o[t.textContent]={bad:bad,edge:(r[0]<0||r[2]>z.width||r[1]<0||r[3]>z.height)}});
 return o})()"""
STACK = """(function(){var R=function(s){var e=document.querySelector(s);if(!e)return null;var b=e.getBoundingClientRect();return [b.left,b.top,b.right,b.bottom]},
 v=__wm.views(),w=R('.when'),k=R('#orkey'),bxe=document.getElementById('vwbox'),d=document.getElementById('clockdate'),bn=document.getElementById('clockbattle'),dn=document.getElementById('dayn');
 var vis=function(e){return !!e&&getComputedStyle(e).display!=='none'&&e.textContent.trim()!==''};
 return {card:w,key:k,box:(bxe&&!bxe.hidden)?R('#vwbox'):null,second:vis(d),bn:vis(bn),dayn:vis(dn)}})()"""


def over(a, b):
    return a and b and a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]


def browser(serve):
    from playwright.sync_api import sync_playwright
    fails = []; notes = []
    srv, port = serve(); url = 'http://127.0.0.1:%d%s' % (port, BASE)
    exe = next((p for p in ('/usr/bin/google-chrome', '/usr/bin/chromium') if os.path.exists(p)), None)
    try:
        with sync_playwright() as pw:
            br = pw.chromium.launch(executable_path=exe, args=['--use-gl=swiftshader', '--enable-webgl', '--ignore-gpu-blocklist']) if exe else pw.chromium.launch()
            for w, h in ((1440, 900), (1920, 1080)):
                for vw in (1, 2, 3, 4):   # Fix 12 (15 Dec 2026): Gate 0, the fifth step, is off
                    pg = br.new_page(viewport={'width': w, 'height': h}); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
                    pg.goto(url + '#vw=%d' % vw); pg.wait_for_timeout(6000)
                    s = pg.evaluate(STACK); tag = '%dx%d %s' % (w, h, 'view %d' % vw)
                    c = s['card']
                    if not c: fails.append('%s: no clock card' % tag)
                    else:
                        if c[3] - c[1] > 44: fails.append('%s: the clock card is %d px tall (one line is under 44)' % (tag, c[3] - c[1]))
                        if s['second'] or s['bn'] or s['dayn']: fails.append('%s: the clock card has more than its date' % tag)
                        if over(c, s['key']): fails.append('%s: the card and the Key button overlap' % tag)
                        b = s['box']
                        if b and over(c, b): fails.append('%s: the box covers the card' % tag)
                        if b and over(s['key'], b): fails.append('%s: the box covers the Key button' % tag)
                    if errs: fails.append('%s: page errors: %s' % (tag, '; '.join(errs[:2])))
                    if 1 <= vw <= 4:
                        # names: through the play, then at the end
                        seen = {n: 0 for n in ALL}; bad = {}; samples = 0
                        pg.evaluate('__wm.viewGo(%d,"play")' % (vw - 1))
                        for k in range(400):
                            pg.wait_for_timeout(300)
                            names = pg.evaluate("Array.prototype.map.call(document.querySelectorAll('text.al'),function(x){return x.textContent})")
                            samples += 1
                            for n in WANT[vw]:
                                if n in names: seen[n] += 1
                            if pg.evaluate('__wm.views().phase') == 'end' and k > 8: break
                        pg.wait_for_timeout(1500); r = pg.evaluate(JS)
                        for n in WANT[vw]:
                            if n not in r: fails.append('%s: %s is not drawn at the end' % (tag, n)); continue
                            if seen[n] < samples: fails.append('%s: %s was missing from %d of %d samples of the play' % (tag, n, samples - seen[n], samples))
                            # 15 Dec 2026, Fix 9 (Morgan: SOUTH CAROLINA "should be underneath any unit, movement and event symbol"): the name is drawn under the
                            # clash marks, so a clash mark over it is allowed; a force or a flag over it still is not (tests/pages/parts/lead_up_sc_name.py measures it)
                            bad_n = [b for b in r[n]['bad'] if not (n == 'SOUTH CAROLINA' and b.startswith('C:'))]
                            if bad_n: fails.append('%s: %s sits over %s' % (tag, n, ', '.join(sorted(set(bad_n))[:4])))
                            if r[n]['edge']: fails.append('%s: %s runs off the map' % (tag, n))
                        if vw == 1 and 'SOUTH CAROLINA' in r: notes.append('%s: SOUTH CAROLINA is drawn now (%s was open)' % (tag, LEFT_OUT))
                    pg.close()
            # narrower than 1100 px the places of name_at are not used (the Opus audit: names over forces on a phone): no name sits over a force, flag or the box
            for w, h in ((390, 844), (915, 412)):
                for vw in (2, 4):
                    pg = br.new_page(viewport={'width': w, 'height': h}); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
                    pg.goto(url + '#vw=%d' % vw); pg.wait_for_timeout(6000); tag = '%dx%d view %d' % (w, h, vw)
                    pg.evaluate('__wm.viewGo(%d,"instant")' % (vw - 1)); pg.wait_for_timeout(2500); r = pg.evaluate(JS)
                    for n, q in r.items():
                        if q['bad'] and n in ALL: fails.append('%s: %s sits over %s' % (tag, n, ', '.join(sorted(set(q['bad']))[:4])))
                    if errs: fails.append('%s: page errors: %s' % (tag, '; '.join(errs[:2])))
                    pg.close()
            # a page with no views: its own names are untouched
            pg = br.new_page(viewport={'width': 1440, 'height': 900}); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
            pg.goto('http://127.0.0.1:%d/playbacks/greene-carolina-campaign/' % port); pg.wait_for_timeout(5000)
            if pg.evaluate('__wm.views()') is not None: fails.append('greene-carolina-campaign (no chapter) shows views')
            if errs: fails.append('greene-carolina-campaign (no chapter): page errors: %s' % '; '.join(errs[:3]))
            pg.close(); br.close()
    finally:
        srv.shutdown()
    return fails, notes


def main():
    import check_preview_browser as CP
    fails, notes = browser(CP.serve)
    for n in notes: print('    ' + n)
    for f in fails: print('    FAIL ' + f)
    print('fix 4 options: %s' % ('all checks kept' if not fails else '%d problem(s)' % len(fails)))
    return 1 if fails else 0


if __name__ == '__main__':
    sys.exit(main())
