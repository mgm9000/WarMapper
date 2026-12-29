"""[A part of tests/pages/lead_up.py (21 Dec 2026, the check diet): until then tests/views/check_fix5.py. Its comparisons with "main as the fix found it"
are cut (tests/pages/data_guard.py and tests/preview/check_preview.py ask that of every branch against origin/main); its rules are kept.]

Checks for the view options of Fix 5 (13 Dec 2026, the HIST 340 Greene lead-up; Fix 5 of claude/hist-340-greene-lead-up-fixes2-prompt.md).

  python3 tests/pages/parts/lead_up_beats.py           the format checks, then the lead-up preview page (playbacks/greene-lead-up-1780) in headless Chrome
  python3 tests/pages/parts/lead_up_beats.py --times   also time every view and the whole page, presenter mode off and on (about four minutes more)

  - format: the exporter refuses a beat, fade or end time that is not a number above 0, fade_routes with no beat_seconds or naming a line
    not in fixed_routes, fade_seconds longer than the beat, end_fit that is not [west, south, east, north], end_seconds with no end_fit,
    past_edge that is not true or false;
  - beat_seconds: View 2's numbers 1 to 6 and View 4's 1 to 6 (6 since Fix 18) come on one at a time, 2 s apart (0.35 s either way), each grows and shrinks
    inside its beat; View 2's eighteen raids come on together with number 5, none before;
  - fade_routes: View 2's line to Winnsboro comes on with number 6, is drawn behind Cornwallis as he moves (Fix 7), then fades and is gone; on
    Back it is not drawn;
  - end_fit: View 2's camera stands still through the beats, then makes one move of about 6 s; at its end Savannah is on the map beside the
    box and named, NORTH CAROLINA, SOUTH CAROLINA and GEORGIA are drawn, and nothing is under the box; Back to View 2 shows its own camera;
  - past_edge: View 4's camera is the one it asks for (not pushed by the edge of the 1775 map), the map drags west and east, and the
    forces, the plan arrows, their words and the numbers clear the box, in View 4 (and at the gate, until Gate 0 went off in Fix 12);
  - in every view the forces, the plan arrows, the numbers and the fixed lines wait for the camera: none is drawn while it eases (Next and Back);
  - the options are inert elsewhere: no other page's battle file carries them (the made-up page of check_views.py is checked there).
"""
import glob, json, os, sys, time
import os, sys; sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))); import fonts_ready  # noqa: E402,F401  every page opened here waits for its fonts

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, os.path.join(ROOT, 'tests', 'preview')); sys.path.insert(0, os.path.join(ROOT, 'tools'))

BASE = '/playbacks/greene-lead-up-1780/?chapter=hist-340-greene'
OPTS = ('beat_seconds', 'fade_routes', 'fade_seconds', 'end_fit', 'end_seconds', 'past_edge')
SAVANNAH = [-81.0911, 32.0806]
NOW = """(function(){var v=__wm.views(),m=__wm.mv.map,c=m.getCenter(),z=m.getContainer().getBoundingClientRect(),P=window.__P||[],p=P[P.length-1];
 var fx=[].map.call(document.querySelectorAll('g.vwfix[data-route="GL-CW-05"]'),function(g){return +g.getAttribute('opacity')});   // Cornwallis's line alone (Fix 7b adds Gates's march)
 return {i:v.i,phase:v.phase,t:v.t,c:[c.lng,c.lat],z:m.getZoom(),marks:v.marks.map(function(q){return q.n}),scales:v.marks.map(function(q){return q.s}),
   clashes:v.hits.filter(function(h){return /^C:/.test(h.id)}).map(function(h){return h.id.slice(2)}),intents:document.querySelectorAll('g.intent').length,
   units:p&&Date.now()-p[0]<400?p[1]:-1,fix:fx,box:v.box,lines:v.lines.map(function(l){return l.state})}})()"""
PROBE = "window.__P=[];window.__wmProbe=function(o){window.__P.push([Date.now(),o.units.length])}"
CLEAR = """(function(){var v=__wm.views(),z=__wm.mv.map.getContainer().getBoundingClientRect(),bx=v.box,o=[];
 function ov(r){return bx&&r[0]<bx[2]&&r[2]>bx[0]&&r[1]<bx[3]&&r[3]>bx[1]}
 v.hits.forEach(function(h){if(ov(h.r))o.push(h.id)});
 document.querySelectorAll('g.intent, g.vwfix, text.lm, g.vwmk').forEach(function(g){var b=g.getBoundingClientRect(),r=[b.left-z.left,b.top-z.top,b.right-z.left,b.bottom-z.top];if(ov(r))o.push(g.tagName+' '+(g.getAttribute('class')||'')+' '+(g.textContent||'').slice(0,30))});
 var names={};document.querySelectorAll('text.al').forEach(function(t){names[t.textContent]=1});
 var s=__wm.mv.map.project(%s),sav=[].some.call(document.querySelectorAll('text'),function(t){return t.textContent==='Savannah'});
 return {under:o,names:Object.keys(names),sav:[s.x,s.y],savName:sav,box:bx,w:z.width,h:z.height}})()""" % json.dumps(SAVANNAH)
RAIDS = ('GLC-17', 'GLC-18', 'GLC-20', 'GLC-RM', 'GLC-21', 'GLC-22', 'GLC-23', 'GLC-24', 'GLC-26', 'GLC-27', 'GLC-28', 'GLC-29', 'GLC-30',
         'GLC-CH', 'GLC-31', 'GLC-33', 'GLC-34', 'GLC-35')


def formats():
    """The exporter's checks of the new options, on a copy of View 2's own settings."""
    import export_battles as EB
    fails = []
    W = EB.load()
    pb = [r for r in W['Playbacks'] if r['playback_id'] == 'greene-lead-up-1780'][0]
    built = json.load(open(os.path.join(ROOT, 'playbacks', 'greene-lead-up-1780', 'battle.json'), encoding='utf-8'))['views']
    st = {str(v['n']): {k: v[k] for k in EB.VIEW_KEYS if k in v} for v in built}   # the views' settings as the exporter read them
    good = EB.views(pb, W, json.loads(json.dumps(st)))
    if not good or good[1].get('beat_seconds') != 2: fails.append('format: View 2 lost beat_seconds in the export')
    bad = [('beat_seconds', 0), ('beat_seconds', 'two'), ('fade_routes', ['GL-CW-04']), ('fade_seconds', 3), ('end_fit', [-78.6, 31.75, -83.3, 36.3]),
           ('end_fit', [-83.3, 31.75, -78.6]), ('past_edge', 'yes')]
    for k, val in bad:
        s2 = json.loads(json.dumps(st)); s2['2'][k] = val
        try: EB.views(pb, W, s2); fails.append('format: stepper.2.%s = %r was not refused' % (k, val))
        except AssertionError: pass
    s2 = json.loads(json.dumps(st)); del s2['2']['beat_seconds']
    try: EB.views(pb, W, s2); fails.append('format: fade_routes with no beat_seconds was not refused')
    except AssertionError: pass
    s2 = json.loads(json.dumps(st)); s2['4']['end_seconds'] = 6
    try: EB.views(pb, W, s2); fails.append('format: end_seconds with no end_fit was not refused')
    except AssertionError: pass
    others = []
    for f in glob.glob(os.path.join(ROOT, 'playbacks', '*', 'battle.json')):
        if 'greene-lead-up-1780' in f: continue
        b = json.load(open(f, encoding='utf-8'))
        for v in b.get('views') or []:
            if isinstance(v, dict) and any(k in v for k in OPTS): others.append(os.path.basename(os.path.dirname(f)))
    if others: fails.append('inert: other pages carry the new options: %s' % ', '.join(sorted(set(others))))
    return fails, ['format: %d bad values refused; no other page carries the options' % (len(bad) + 2)]


def browser(serve, times=False):
    from playwright.sync_api import sync_playwright
    fails = []; notes = []
    srv, port = serve(); url = 'http://127.0.0.1:%d%s' % (port, BASE)
    exe = next((p for p in ('/usr/bin/google-chrome', '/usr/bin/chromium') if os.path.exists(p)), None)
    with sync_playwright() as pw:
        br = pw.chromium.launch(executable_path=exe, args=['--use-gl=swiftshader', '--enable-webgl', '--ignore-gpu-blocklist']) if exe else pw.chromium.launch()

        def open_(w, h, vw):
            pg = br.new_page(viewport={'width': w, 'height': h}); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
            pg.add_init_script(PROBE); pg.goto(url + '#vw=%d' % vw); pg.wait_for_timeout(6000); return pg, errs

        def watch(pg, secs, step=0.1):
            out = []; t0 = time.time()
            while time.time() - t0 < secs:
                s = pg.evaluate(NOW); s['s'] = time.time() - t0; out.append(s); pg.wait_for_timeout(int(step * 1000))
            return out

        def eased(tag, rec):
            """nothing drawn while the camera eases"""
            for s in rec:
                if s['phase'] == 'ease' and s['s'] > 0.25 and (s['units'] > 0 or s['intents'] or s['marks'] or s['fix']):
                    fails.append('%s: drawn while the camera eases (forces %s, arrows %d, numbers %s, lines %s) at %.1f s' % (tag, s['units'], s['intents'], s['marks'], s['fix'], s['s'])); return
            if not any(s['phase'] == 'ease' for s in rec): notes.append('%s: no ease sampled' % tag)

        for w, h in ((1440, 900), (1920, 1080)):
            tag = '%dx%d' % (w, h)
            # View 2 from View 1: the camera, the beats, the raids, the fade, the slow move
            pg, errs = open_(w, h, 1); pg.click('#vwnext'); rec = watch(pg, 24)
            eased(tag + ' Next to View 2', rec)
            play = [s for s in rec if s['phase'] in ('play', 'end')]
            first = {}
            for s in play:
                for n in s['marks']:
                    first.setdefault(n, s['s'])
                if any(c in RAIDS for c in s['clashes']): first.setdefault('raids', s['s'])
            want = [1, 2, 3, 4, 'raids', 6]
            if any(k not in first for k in want): fails.append('%s View 2: not every beat came on (%s)' % (tag, sorted(first, key=str)))
            else:
                gaps = [first[want[k + 1]] - first[want[k]] for k in range(5)]
                if any(abs(g - 2.0) > 0.35 for g in gaps): fails.append('%s View 2: beats %s s apart (2 s wanted)' % (tag, ', '.join('%.2f' % g for g in gaps)))
                at5 = [s for s in play if s['s'] >= first['raids'] and s['s'] < first['raids'] + 0.5]
                if at5 and len([c for c in at5[-1]['clashes'] if c in RAIDS]) < 18: fails.append('%s View 2: %d of 18 raids at number 5' % (tag, len([c for c in at5[-1]['clashes'] if c in RAIDS])))
                notes.append('%s View 2: beats %s s apart' % (tag, ', '.join('%.2f' % g for g in gaps)))
                # Fix 7 (move_routes, Morgan's workbook row 3): Cornwallis moves to Winnsboro during number 6's 2-second beat with the line drawn behind
                # him at full strength, then the line fades over 1 s, so number 6's beat is 3 s (tests/pages/parts/lead_up_moves.py checks the move itself)
                f6 = [s for s in play if first[6] <= s['s'] < first[6] + 3.6]
                ops = [(round(s['s'] - first[6], 1), s['fix'][0] if s['fix'] else 0) for s in f6]
                whole = [o for d, o in ops if 0.3 < d < 1.4]; mid = [o for d, o in ops if 2.0 < d < 2.6]; gone = [o for d, o in ops if d > 3.2]   # number 6 is seen up to a sample (~0.4 s at 1920x1080) late
                if not whole or min(whole) < 0.8: fails.append('%s View 2: the line to Winnsboro is not drawn at full strength while Cornwallis moves (%s)' % (tag, ops[:8]))
                if not mid or not all(0 < o < 0.8 for o in mid): fails.append('%s View 2: the line to Winnsboro does not fade in the second after he arrives (%s)' % (tag, ops))
                if not gone or any(gone): fails.append('%s View 2: the line to Winnsboro is still drawn after its beat' % tag)
                peak = max([max(s['scales']) for s in play if s['marks']] or [1])
                if peak < 1.8: fails.append('%s View 2: the numbers do not grow (peak %.2f)' % (tag, peak))
                cams = [(s['s'], s['c'], s['z']) for s in play]
                beat_end = first[6] + 3.0 + 3.0 - 0.8   # number 6's beat: 2 s to move, 1 s to fade (Fix 7); then Gates's march, 2 + 1 s (end_moves, Fix 7b); number 6 is seen up to ~0.8 s late at 1920x1080
                still = [x for x in cams if x[0] < beat_end - 0.1]
                if still and max(abs(x[1][0] - still[0][1][0]) + abs(x[1][1] - still[0][1][1]) + abs(x[2] - still[0][2]) for x in still) > 1e-3:
                    fails.append('%s View 2: the camera moved during the beats' % tag)
                moving = [x[0] for x in cams if x[0] > beat_end and abs(x[1][0] - cams[-1][1][0]) + abs(x[1][1] - cams[-1][1][1]) > 1e-4]
                if not moving: fails.append('%s View 2: no slow move after the last beat' % tag)
                else:
                    d = moving[-1] - beat_end
                    if not 4.8 < d < 7.0: fails.append('%s View 2: the slow move took %.1f s (6 wanted)' % (tag, d))
                    notes.append('%s View 2: the slow move took about %.1f s' % (tag, d))
            c = pg.evaluate(CLEAR)
            if c['under']: fails.append('%s View 2 after the move: under the box: %s' % (tag, c['under'][:5]))
            if not (c['box'][2] + 10 < c['sav'][0] < c['w'] - 60 and 20 < c['sav'][1] < c['h'] - 20) or not c['savName']: fails.append('%s View 2 after the move: Savannah not in view and named (%s)' % (tag, c['sav']))
            miss = [n for n in ('NORTH CAROLINA', 'SOUTH CAROLINA', 'GEORGIA') if n not in c['names']]
            if miss: fails.append('%s View 2 after the move: %s not drawn' % (tag, ', '.join(miss)))
            own = pg.evaluate('(function(){var a=__wm.views();return [a.center,a.zoom]})()')
            # Back from View 3 to View 2: its own camera, no fixed line, nothing drawn while it eases
            pg.click('#vwnext'); pg.wait_for_timeout(4000); pg.click('#vwback'); rec = watch(pg, 4)
            eased(tag + ' Back to View 2', rec)
            if rec[-1]['fix']: fails.append('%s Back to View 2: the faded line is drawn' % tag)
            if abs(rec[-1]['c'][0] - own[0][0]) < 0.05 and abs(rec[-1]['z'] - own[1]) < 0.02: fails.append('%s Back to View 2: the camera is at the end of the slow move, not the view\'s own' % tag)
            if errs: fails.append('%s View 2: page errors: %s' % (tag, '; '.join(errs[:3])))
            pg.close()
            # View 4 from View 3: the camera waits, beats, the arrows one by one, clear of the box, past the edge
            pg, errs = open_(w, h, 3); pg.click('#vwnext'); rec = watch(pg, 15)
            eased(tag + ' Next to View 4', rec)
            first = {}
            for s in rec:
                if s['phase'] == 'ease': continue
                for n in s['marks']: first.setdefault(n, (s['s'], s['intents']))
            if sorted(first) != [1, 2, 3, 4, 5, 6]: fails.append('%s View 4: numbers %s (1 to 6 wanted)' % (tag, sorted(first)))
            else:
                gaps = [first[k + 1][0] - first[k][0] for k in range(1, 6)]
                if any(abs(g - 2.0) > 0.35 for g in gaps): fails.append('%s View 4: beats %s s apart (2 s wanted)' % (tag, ', '.join('%.2f' % g for g in gaps)))
                arrows = [first[k][1] for k in range(1, 7)]
                if arrows != [0, 1, 2, 3, 3, 3]: fails.append('%s View 4: plan arrows by beat %s (0, 1, 2, 3, 3, 3 wanted: each with its number)' % (tag, arrows))
                notes.append('%s View 4: beats %s s apart; arrows by beat %s' % (tag, ', '.join('%.2f' % g for g in gaps), arrows))
            if any(x for x in rec[-1]['lines'] if x == 'pale'): fails.append('%s View 4: lines still pale at the end' % tag)
            c = pg.evaluate(CLEAR)
            if c['under']: fails.append('%s View 4: under the box: %s' % (tag, c['under'][:5]))
            cam = pg.evaluate('(function(){var m=__wm.mv.map,b=m.getBounds();return [b.getWest(),m.getCenter().lng]})()')
            if abs(cam[0] + 84.9) < 0.01: fails.append('%s View 4: the window is pinned at the 1775 map\'s west edge (84.9 W)' % tag)
            moved = []
            for dx in (-250, 400):
                a = pg.evaluate('__wm.mv.map.getCenter().lng'); pg.mouse.move(w // 2, h // 2); pg.mouse.down()
                for k in range(1, 9): pg.mouse.move(w // 2 + dx * k / 8, h // 2); pg.wait_for_timeout(25)
                pg.mouse.up(); pg.wait_for_timeout(700); moved.append(pg.evaluate('__wm.mv.map.getCenter().lng') - a)
            if not (moved[0] > 0.5 and moved[1] < -0.8): fails.append('%s View 4: the map does not drag east and west (%s degrees)' % (tag, ['%.2f' % m for m in moved]))
            notes.append('%s View 4: dragged %s degrees of longitude' % (tag, ', '.join('%+.2f' % m for m in moved)))
            pg.evaluate('__wm.viewGo(3,"complete")'); pg.wait_for_timeout(3500)
            pg.wait_for_timeout(1500)   # Fix 12 (15 Dec 2026): Gate 0 is off, so View 4 is the last step: nothing under its box at its end, no gate, and Next reads "Next page" (it was: Next from View 4 reached the gate)
            c = pg.evaluate(CLEAR); g = pg.evaluate('__wm.views()')
            if g['gate']: fails.append('%s: View 4 is followed by a gate (Gate 0 is off)' % tag)
            if 'Next page' not in pg.evaluate("(document.getElementById('vwnext')||{}).textContent||''"): fails.append('%s: the bar at View 4 does not read Next page' % tag)
            if c['under']: fails.append('%s View 4 at its end: under the box: %s' % (tag, c['under'][:5]))
            if errs: fails.append('%s View 4: page errors: %s' % (tag, '; '.join(errs[:3])))
            pg.close()
            # Back from View 4 to View 3: nothing while the camera eases; View 3 keeps its own timing (no beats)
            pg, errs = open_(w, h, 4); pg.click('#vwback'); rec = watch(pg, 4)
            eased(tag + ' Back to View 3', rec); pg.close()

        if times:
            for pres in (False, True):
                pg, errs = open_(1440, 900, 1)
                if pres: pg.evaluate('__wm.presenter.set(true)')
                each = []
                for i in range(3):   # Fix 12: View 2, View 3, View 4 (Gate 0 is off: View 4 is the last step)
                    t0 = time.time()
                    if pres: pg.keyboard.press('ArrowRight')
                    else: pg.click('#vwnext')
                    while True:
                        s = pg.evaluate('(function(){var v=__wm.views(),m=__wm.mv.map;return [v.phase,v.gate,m.isMoving()]})()')
                        if (s[0] == 'end' or s[1]) and not s[2] and time.time() - t0 > 1: break
                        if time.time() - t0 > 120: fails.append('timing: step %d never ended' % (i + 2)); break
                        pg.wait_for_timeout(100)
                    each.append(time.time() - t0)
                if pres and pg.evaluate('(function(){var v=__wm.views();return v.i===3&&v.phase==="end"&&!v.gate})()') is not True: fails.append('presenter: Right did not step view by view to the end of View 4')
                notes.append('timing (1440x900, presenter %s): View 2 %.1f s, View 3 %.1f s, View 4 %.1f s; from View 1 to the end of View 4 %.1f s'
                             % ('on' if pres else 'off', each[0], each[1], each[2], sum(each)))
                pg.close()
        br.close()
    return fails, notes


def main():
    import check_preview_browser as CP
    fails, notes = formats()
    if '--format' in sys.argv:   # 21 Dec 2026 (the check diet): the rows and the exporter's refusals alone, for the quick tier
        for n in notes: print('    ' + n)
        for x in fails: print('FAIL ' + x)
        return 1 if fails else 0
    f2, n2 = browser(CP.serve, '--times' in sys.argv)
    fails += f2; notes += n2
    for n in notes: print('    ' + n)
    if fails:
        for f in fails: print('FAIL ' + f)
        return 1
    print('fix 5 view options: all checks kept'); return 0


if __name__ == '__main__':
    sys.exit(main())
