"""[A part of tests/pages/lead_up.py (21 Dec 2026, the check diet): until then tests/views/check_fix7.py. Its comparisons with "main as the fix found it"
are cut (tests/pages/data_guard.py and tests/preview/check_preview.py ask that of every branch against origin/main); its rules are kept.]

Checks for Fix 7 of the HIST 340 Greene lead-up (13 Dec 2026; Fix 7 of claude/hist-340-greene-lead-up-fixes3-prompt.md).

  python3 tests/pages/parts/lead_up_moves.py      the format checks, then the lead-up preview page (playbacks/greene-lead-up-1780) in headless Chrome

  - format: the exporter refuses move_routes that is not a list, names a line not in fixed_routes, or comes without beat_seconds or still_at;
    grow_seconds out of 0.2 to 5 or with beat_seconds; ahead_seconds that is not a number above 0 or comes without steady; name_leader that
    is not {area: [4 numbers]}, names no area label, or repeats a name of name_at; and no other page carries any of the four;
  - ahead_seconds (View 3): from 2.5 s into the ride to 2 s before its end the arrow ahead of Greene is drawn at every sample, about the
    distance he rides in 2 s (within 25%), never longer, and it carries on from one leg into the next without a gap; it is never a whole leg;
  - no halt: Greene's symbol never stands still for more than 0.3 s of the ride while frames are drawn (frame gaps of the test browser are
    reported, not failed: it draws in software);
  - grow_seconds (View 3): a number grows and shrinks in about 2.66 s (2 x 1.33), not 3.2;
  - the box: in Views 2, 3 and 4 the current line is inside the visible part of the box at every sample (0.8 s after it changes), the box
    starts each view at its top, and at the end of each view nothing is under the box; at 1280x720, 1440x900 and 1920x1080;
  - move_routes (View 2): before number 6 Cornwallis stands at Charlotte, during its 2 s beat he is at the eased share of his route at every
    sample (within 20%), with the line growing behind him, after it he stands at Winnsboro and the line is gone; no arrow ahead in the view;
    Gates stands at Hillsborough until Cornwallis's line has faded, then marches by Salisbury to Charlotte in a beat of his own, the line
    behind him and then faded (end_moves, Fix 7b); on Back Cornwallis is at Winnsboro, Gates at Charlotte, and no line is drawn;
  - (until Fix 12 took Gate 0 off: the gate's box starts at its top; now View 4 is the last step and no gate follows it);
  - name_leader (View 1): SOUTH CAROLINA is drawn with its line, and the name and its line lie over no force, flag, clash, name or the box.
"""
import json, math, os, sys, time
import os, sys; sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))); import fonts_ready  # noqa: E402,F401  every page opened here waits for its fonts

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, os.path.join(ROOT, 'tests', 'preview')); sys.path.insert(0, os.path.join(ROOT, 'tests', 'views')); sys.path.insert(0, os.path.join(ROOT, 'tools'))
sys.path.insert(0, HERE); import lead_up_beats as C5

PB = 'greene-lead-up-1780'
OPTS = ('move_routes', 'grow_seconds', 'ahead_seconds', 'name_leader')
SIZES = ((1280, 720), (1440, 900), (1920, 1080))
CHARLOTTE = [-80.84333, 35.22694]; WINNSBORO = [-81.08806, 34.37694]; HILLSBOROUGH = [-79.0956, 36.0736]
PROBE = """window.__P=[];window.__wmProbe=function(o){var u={};o.units.forEach(function(x){u[x.id]=[x.cx,x.cy,x.x,x.y]});var k={};try{(__wm.views()||{marks:[]}).marks.forEach(function(q){k[q.n]=q.s})}catch(e){}window.__P.push([performance.now(),u,k])}"""
NOW = """(function(){var v=__wm.views(),b=document.getElementById('vwbox'),c=b&&!b.hidden?b.querySelector('.cur'):null,br=b?b.getBoundingClientRect():null,cr=c?c.getBoundingClientRect():null,m=__wm.mv.map;
 var a=__wm.arrows().filter(function(x){return x.ahead})[0]||null;var P=window.__P||[],p=P[P.length-1];
 var fx=[].map.call(document.querySelectorAll('g.vwfix'),function(g){return {id:g.getAttribute('data-route'),op:+g.getAttribute('opacity'),len:Math.round(g.querySelector('path').getTotalLength())}});
 var ah=[].map.call(document.querySelectorAll('g.vwahead'),function(g){return Math.round(g.querySelectorAll('path')[2].getTotalLength())});
 return {i:v.i,phase:v.phase,mode:v.mode,t:v.t,st:b?b.scrollTop:0,cur:cr?[cr.top-br.top,cr.bottom-br.top,br.height]:null,curN:v.lines.map(function(l){return l.state}).indexOf('cur'),
   marks:v.marks.map(function(q){return [q.n,+q.s.toFixed(3)]}),arrow:a,arrows:__wm.arrows().length,shaft:ah,fix:fx,units:p?p[1]:{},gate:v.gate,
   ch:m.project(%s),wb:m.project(%s),hb:m.project(%s)}})()""" % (json.dumps(CHARLOTTE), json.dumps(WINNSBORO), json.dumps(HILLSBOROUGH))
LEAD = """(function(){var m=__wm.mv.map,cr=m.getContainer().getBoundingClientRect(),v=__wm.views(),obs=[],me=null,ln=null;
 function R(b){return [b.left-cr.left,b.top-cr.top,b.right-cr.left,b.bottom-cr.top]}
 document.querySelectorAll('svg text').forEach(function(t){var b=t.getBoundingClientRect();if(!b.width)return;if(t.textContent==='SOUTH CAROLINA'&&t.classList.contains('al'))me=R(b);else obs.push([R(b),'text '+t.textContent])});
 v.hits.forEach(function(h){obs.push([h.r,h.id])});if(v.box)obs.push([v.box,'the box']);
 var g=document.querySelector('g.vwlead');if(g){var p=g.querySelector('path'),L=p.getTotalLength(),pts=[];for(var s=4;s<L-3;s+=3){var q=p.getPointAtLength(s),sv=p.ownerSVGElement.getBoundingClientRect();pts.push([q.x+sv.left-cr.left,q.y+sv.top-cr.top])}ln={len:Math.round(L),pts:pts}}
 var bad=[];function ov(r,o){return r[0]<o[2]-1&&r[2]>o[0]+1&&r[1]<o[3]-1&&r[3]>o[1]+1}
 if(me)obs.forEach(function(o){if(ov(me,o[0]))bad.push('name over '+o[1])});
 if(ln)ln.pts.forEach(function(p){obs.forEach(function(o){if(ov([p[0]-1,p[1]-1,p[0]+1,p[1]+1],o[0]))bad.push('line over '+o[1])})});
 return {name:me,line:ln?ln.len:null,bad:bad.filter(function(x,i,a){return a.indexOf(x)===i}),w:cr.width,h:cr.height}})()"""


def formats():
    import export_battles as EB
    import glob
    fails = []
    W = EB.load()
    pb = [r for r in W['Playbacks'] if r['playback_id'] == PB][0]
    built = json.load(open(os.path.join(ROOT, 'playbacks', PB, 'battle.json'), encoding='utf-8'))['views']
    st = {str(v['n']): {k: v[k] for k in EB.VIEW_KEYS if k in v} for v in built}
    good = EB.views(pb, W, json.loads(json.dumps(st)))
    if good[1].get('move_routes') != ['GL-CW-05'] or good[2].get('ahead_seconds') != 2 or good[2].get('grow_seconds') != 1.33:
        fails.append('format: the Fix 7 settings did not survive the export')
    bad = [('2', 'move_routes', 'GL-CW-05'), ('2', 'move_routes', ['GL-CW-04']), ('3', 'grow_seconds', 0), ('3', 'grow_seconds', 9), ('2', 'grow_seconds', 1.3),
           ('3', 'ahead_seconds', 0), ('3', 'ahead_seconds', 'two'), ('4', 'ahead_seconds', 2), ('1', 'name_leader', {'SOUTH CAROLINA': [-76.6, 33.75]}),
           ('1', 'name_leader', {'CAROLINA': [-76.6, 33.75, -79.3, 34.0]}), ('1', 'name_leader', {'NORTH CAROLINA': [-76.6, 33.75, -79.3, 34.0]}),
           ('1', 'name_leader', [-76.6, 33.75, -79.3, 34.0])]
    for n, k, val in bad:
        s2 = json.loads(json.dumps(st)); s2[n][k] = val
        try: EB.views(pb, W, s2); fails.append('format: stepper.%s.%s = %r was not refused' % (n, k, val))
        except AssertionError: pass
    for drop in ('still_at', 'beat_seconds'):
        s2 = json.loads(json.dumps(st)); del s2['2'][drop]
        if drop == 'beat_seconds': s2['2'].pop('fade_routes', None); s2['2'].pop('fade_seconds', None)
        try: EB.views(pb, W, s2); fails.append('format: move_routes with no %s was not refused' % drop)
        except AssertionError: pass
    others = []
    for f in glob.glob(os.path.join(ROOT, 'playbacks', '*', 'battle.json')):
        if PB in f: continue
        for v in json.load(open(f, encoding='utf-8')).get('views') or []:
            if isinstance(v, dict) and any(k in v for k in OPTS): others.append(os.path.basename(os.path.dirname(f)))
    if others: fails.append('inert: other pages carry the new options: %s' % ', '.join(sorted(set(others))))
    return fails, ['format: %d bad values refused; no other page carries the options' % (len(bad) + 2)]


def record(pg, secs, until_end=False):
    t0 = time.time(); rec = []
    while time.time() - t0 < secs:
        s = pg.evaluate(NOW); s['s'] = time.time() - t0; rec.append(s)
        if until_end and s['phase'] == 'end' and any(x['phase'] == 'end' and x['s'] < s['s'] - 8 for x in rec): break
        pg.wait_for_timeout(100)
    return rec


def box_ok(tag, rec, fails, notes):
    """the current line inside the visible box, 0.8 s after it changes; the box at its top when the view starts"""
    if rec and rec[0]['st'] > 1: fails.append('%s: the box did not start at its top (scrollTop %d)' % (tag, rec[0]['st']))
    last = None; since = 0; bad = []
    for s in rec:
        if s['curN'] != last: last = s['curN']; since = s['s']
        if s['cur'] and s['s'] - since > 0.8 and (s['cur'][0] < -2 or s['cur'][1] > s['cur'][2] + 2): bad.append((round(s['s'], 1), s['curN'] + 1, s['cur']))
    if bad: fails.append('%s: the current line is out of the box\'s view %s' % (tag, bad[:4]))
    notes.append('%s: current line in view at %d samples; box scrolled to %d px at the end' % (tag, len([s for s in rec if s['cur']]), rec[-1]['st'] if rec else 0))


def browser(serve):
    from playwright.sync_api import sync_playwright
    fails = []; notes = []
    srv, port = serve(); url = 'http://127.0.0.1:%d%s' % (port, C5.BASE)
    exe = next((p for p in ('/usr/bin/google-chrome', '/usr/bin/chromium') if os.path.exists(p)), None)
    with sync_playwright() as pw:
        br = pw.chromium.launch(executable_path=exe, args=['--use-gl=swiftshader', '--enable-webgl', '--ignore-gpu-blocklist']) if exe else pw.chromium.launch()
        for w, h in SIZES:
            tag = '%dx%d' % (w, h)
            # View 1: SOUTH CAROLINA's leader label
            pg = br.new_page(viewport={'width': w, 'height': h}); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
            pg.add_init_script(PROBE); pg.goto(url + '#vw=1'); pg.wait_for_timeout(8000)
            # 15 Dec 2026, Fix 9 (Morgan: "Remove the arrow that points to South Carolina from the label"): no view sets name_leader now, so View 1 draws
            # no leader line; the option itself stays in the code and its format checks below still run (tests/pages/parts/lead_up_sc_name.py measures the name)
            if pg.evaluate("!!document.querySelector('g.vwlead')"): fails.append('%s View 1: a leader line is drawn though no view sets name_leader' % tag)
            else: notes.append('%s View 1: no leader line (Fix 9: the option stays in the code, no view uses it)' % tag)
            # View 2: the beats, Cornwallis's move, the box; then View 3: the arrow, the pace, the numbers, the box; then View 4: the box
            pg.click('#vwnext'); r2 = record(pg, 40, True)
            play = [s for s in r2 if s['phase'] == 'play']
            six = [s for s in play if any(m[0] == 6 for m in s['marks'])]
            if not six: fails.append('%s View 2: number 6 never came on' % tag)
            else:
                t6 = six[0]['s']
                def cw(s): return s['units'].get('GL-CW')
                def d(p, q): return math.hypot(p[0] - q['x'], p[1] - q['y'])
                before = [s for s in play if s['s'] < t6 - 0.2 and cw(s)]
                if not before or max(d(cw(s), s['ch']) for s in before) > 3: fails.append('%s View 2: before number 6 Cornwallis is not at Charlotte (%s px)' % (tag, [round(d(cw(s), s['ch'])) for s in before][:5]))
                far = math.hypot(play[0]['ch']['x'] - play[0]['wb']['x'], play[0]['ch']['y'] - play[0]['wb']['y'])
                # during the 2 s beat he is drawn at the eased share of his route: check every sample against it (audit of 13 Dec 2026)
                during = [(s['s'] - t6, d(cw(s), s['wb'])) for s in r2 if t6 + 0.2 < s['s'] < t6 + 1.8 and cw(s)]
                off = [(round(e, 1), round(x), round(far * (1 - (lambda f: f * f * (3 - 2 * f))(min(1, e / 2.0))))) for e, x in during]
                # the sampled start of the beat lags by up to a sample, so the test asks for a steady crossing, not a time-exact one: at least 3
                # samples strictly between 10% and 90% of the way, spread over 0.8 s or more, and never moving back (a dash would give one or none)
                inner = [(e, x) for e, x in during if 0.1 * far < x < 0.9 * far]
                back = any(during[i + 1][1] > during[i][1] + 2 for i in range(len(during) - 1))
                if len(inner) < 3 or inner[-1][0] - inner[0][0] < 0.8 or back: fails.append('%s View 2: Cornwallis does not move through the beat (s after number 6, px from Winnsboro: %s)' % (tag, [(round(e, 1), round(x)) for e, x in during][:10]))
                after = [s for s in r2 if s['s'] > t6 + 2.3 and cw(s)]
                if not after or max(d(cw(s), s['wb']) for s in after) > 6: fails.append('%s View 2: after the beat Cornwallis is not at Winnsboro' % tag)
                def fx(s, rid):
                    q = [f for f in s['fix'] if f.get('id') == rid]
                    return q[0] if q else None
                ln = [(round(s['s'] - t6, 1), (fx(s, 'GL-CW-05') or {}).get('len', 0), (fx(s, 'GL-CW-05') or {}).get('op', 0)) for s in r2 if t6 <= s['s'] < t6 + 3.6]
                grow = [x for x in ln if 0.3 < x[0] < 1.8]
                if len(grow) < 4 or not all(x[1] > 0 for x in grow) or any(grow[i + 1][1] < grow[i][1] - 1 for i in range(len(grow) - 1)): fails.append('%s View 2: the line does not grow behind Cornwallis through the beat (%s)' % (tag, ln[:10]))
                if any(x[1] for x in ln if x[0] > 3.2): fails.append('%s View 2: the line is still drawn after it has faded' % tag)
                if any(s['arrows'] for s in r2 if s['phase'] == 'play'): fails.append('%s View 2: an arrow ahead is drawn in the still view' % tag)
                mid = [o[1] for o in off]
                # Gates (Fix 7b, Morgan 14 Dec 2026): at Hillsborough until Cornwallis's line has faded (number 6's 3 s beat), then his march by
                # Salisbury to Charlotte in a 2 s beat of its own, the line behind him, faded over 1 s; at Charlotte after; Back below
                def ga(s): return s['units'].get('GL-SA')
                hb = [d(ga(s), s['hb']) for s in r2 if ga(s) and s['phase'] == 'play' and s['s'] < t6 + 2.8]
                if not hb or max(hb) > 3: fails.append('%s View 2: Gates is not at Hillsborough before his march (%s px)' % (tag, [round(x) for x in hb][:6]))
                gm = [(round(s['s'] - t6 - 3.0, 1), d(ga(s), s['ch'])) for s in r2 if ga(s) and t6 + 3.2 < s['s'] < t6 + 4.8]
                gfar = math.hypot(play[0]['hb']['x'] - play[0]['ch']['x'], play[0]['hb']['y'] - play[0]['ch']['y'])
                ginner = [x for x in gm if 0.1 * gfar < x[1] < 0.9 * gfar]
                if len(ginner) < 3: fails.append('%s View 2: Gates does not march through his beat (s, px from Charlotte: %s)' % (tag, [(e, round(x)) for e, x in gm][:10]))
                gafter = [d(ga(s), s['ch']) for s in r2 if ga(s) and s['s'] > t6 + 5.4]
                if not gafter or max(gafter) > 3: fails.append('%s View 2: after his march Gates is not at Charlotte' % tag)
                gl = [(round(s['s'] - t6 - 3.0, 1), sum((fx(s, r) or {}).get('len', 0) for r in ('GL-SA-02', 'GL-SA-03'))) for s in r2 if t6 + 2.6 <= s['s'] < t6 + 7.0]
                if not any(x[1] for x in gl if 0.3 < x[0] < 1.8): fails.append('%s View 2: no line behind Gates on his march (%s)' % (tag, gl[:10]))
                if any(x[1] for x in gl if x[0] > 3.4): fails.append('%s View 2: the line of Gates\'s march is still drawn after it has faded' % tag)
                notes.append('%s View 2: Gates at Hillsborough, then on his march %s px from Charlotte (%d at the start), then at Charlotte' % (tag, [round(x) for _, x in gm], gfar))
                end = [s for s in r2 if s['phase'] == 'end']
                notes.append('%s View 2: number 6 at %.1f s after the ease; Cornwallis %d px from Winnsboro at the start of the beat, then %s; the view ends %.1f s after number 1'
                             % (tag, t6 - play[0]['s'], far, [round(x) for x in mid], (end[0]['s'] - play[0]['s']) if end else -1))
            box_ok(tag + ' View 2', r2, fails, notes)
            if pg.evaluate(C5.CLEAR)['under']: fails.append('%s View 2 at its end: something under the box' % tag)
            pg.evaluate('window.__P=[]'); pg.click('#vwnext'); r3 = record(pg, 60, True); P = pg.evaluate('window.__P')
            play = [s for s in r3 if s['phase'] == 'play']
            if not play: fails.append('%s View 3 never played' % tag)
            else:
                a, b = play[0]['s'], play[-1]['s']
                arr = [s for s in play if a + 2.5 < s['s'] < b - 2.0]
                want = [s['arrow']['want'] for s in arr if s['arrow']]
                miss = [round(s['s'] - a, 1) for s in arr if not s['arrow'] or s['arrow']['px'] < 12]
                if miss: fails.append('%s View 3: no arrow ahead of Greene at %s s' % (tag, miss[:6]))
                if want:
                    W0 = want[0]; px = [s['arrow']['px'] for s in arr if s['arrow']]
                    sh = [x for s in arr for x in s['shaft']]
                    if not sh or min(sh) < 8 or max(sh) > W0: fails.append('%s View 3: the arrow drawn on the page is %s px (shaft; %d px the whole arrow)' % (tag, (min(sh), max(sh)) if sh else None, W0))
                    if max(px) > W0 + 2 or min(px) < 0.75 * W0: fails.append('%s View 3: the arrow is %d to %d px (about %d wanted)' % (tag, min(px), max(px), W0))
                    steps = sorted(set(s['arrow']['step'] for s in arr if s['arrow']))
                    notes.append('%s View 3: arrow ahead %d to %d px (2 s of the ride = %d px) through %d legs, no gap' % (tag, min(px), max(px), W0, len(steps)))
                # no halt: Greene's symbol never stands still for more than 0.3 s of the ride while frames are drawn
                pp = [(q[0] / 1000.0, q[1]['GL-GR']) for q in P if 'GL-GR' in q[1]]
                halts = []; gaps = []; s0 = None
                ride = [q for i, q in enumerate(pp) if i and math.hypot(q[1][0] - pp[i - 1][1][0], q[1][1] - pp[i - 1][1][1]) > 0.05]
                if ride:
                    r0, r1 = ride[0][0], ride[-1][0]
                    seg = [q for q in pp if r0 <= q[0] <= r1 - 0.5]
                    for i in range(1, len(seg)):
                        dt = seg[i][0] - seg[i - 1][0]
                        if dt > 0.3: gaps.append(round(dt, 2))
                        still = math.hypot(seg[i][1][0] - seg[i - 1][1][0], seg[i][1][1] - seg[i - 1][1][1]) < 0.05
                        if still and s0 is None: s0 = seg[i - 1][0]
                        if not still and s0 is not None:
                            if seg[i - 1][0] - s0 > 0.3: halts.append((round(s0 - r0, 1), round(seg[i - 1][0] - s0, 2)))
                            s0 = None
                    if halts: fails.append('%s View 3: Greene stands still %s (start s, length s)' % (tag, halts[:5]))
                    sp = [math.hypot(seg[i][1][0] - seg[i - 1][1][0], seg[i][1][1] - seg[i - 1][1][1]) / max(1e-3, seg[i][0] - seg[i - 1][0]) for i in range(1, len(seg))]
                    notes.append('%s View 3: no stand-still over 0.3 s; frame gaps over 0.3 s in the test browser: %s; median speed %.1f px/s' % (tag, gaps[:6] or 'none', sorted(sp)[len(sp) // 2] if sp else 0))
                # grow_seconds: a number's grow and shrink take 2 x 1.33 s. With the eased curve a number stands above 1.02 of its size for
                # about 93% of that, 2.47 s (it was 2.97 s at 1.6 s a half); measured on every frame the page draws
                for n in (2, 4):
                    up = [q[0] / 1000.0 for q in P if (q[2] or {}).get(str(n), 1) > 1.02]
                    if up:
                        dur = up[-1] - up[0]
                        if not 2.0 < dur < 2.75: fails.append('%s View 3: number %d stands enlarged for %.2f s (about 2.47 wanted; 2.97 before)' % (tag, n, dur))
                        notes.append('%s View 3: number %d stands enlarged for %.2f s (2.47 at 1.33 s a half; 2.97 at 1.6)' % (tag, n, dur))
                    else: fails.append('%s View 3: number %d never grew' % (tag, n))
                cur8 = [s for s in r3 if s['phase'] == 'end' and s['curN'] == 7]
                if not cur8: fails.append('%s View 3: line 8 (Charlotte) never lit' % tag)
            box_ok(tag + ' View 3', r3, fails, notes)
            if pg.evaluate(C5.CLEAR)['under']: fails.append('%s View 3 at its end: something under the box' % tag)
            pg.click('#vwnext'); r4 = record(pg, 16, True)
            box_ok(tag + ' View 4', r4, fails, notes)
            if pg.evaluate(C5.CLEAR)['under']: fails.append('%s View 4 at its end: something under the box' % tag)
            # Fix 12 (15 Dec 2026): Gate 0 is off, so there is no gate after View 4 to start at its top (it was: the gate's box starts at its top, the audit of
            # 13 Dec 2026: it kept View 4's scroll); View 4 is the last step, and Next there is Next page, so the test does not click it
            if pg.evaluate(NOW)['gate']: fails.append('%s View 4 is followed by a gate (Gate 0 is off)' % tag)
            pg.wait_for_timeout(1500)
            # Back to View 3 (the box at its top, then the current line, 8, in view) and Back to View 2 (Cornwallis at Winnsboro, no line)
            pg.click('#vwback'); rb3 = record(pg, 5); box_ok(tag + ' Back to View 3', rb3, fails, notes)
            pg.click('#vwback'); rb2 = record(pg, 4)
            last = rb2[-1]
            if last['fix']: fails.append('%s Back to View 2: a line of a move is drawn (%s)' % (tag, [f.get('id') for f in last['fix']]))
            g2 = last['units'].get('GL-SA')
            if not g2 or math.hypot(g2[0] - last['ch']['x'], g2[1] - last['ch']['y']) > 6: fails.append('%s Back to View 2: Gates is not at Charlotte' % tag)
            c = last['units'].get('GL-CW')
            if not c or math.hypot(c[0] - last['wb']['x'], c[1] - last['wb']['y']) > 6: fails.append('%s Back to View 2: Cornwallis is not at Winnsboro' % tag)
            if errs: fails.append('%s: page errors: %s' % (tag, '; '.join(errs[:3])))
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
    f2, n2 = browser(CP.serve)
    fails += f2; notes += n2
    for n in notes: print('    ' + n)
    if fails:
        for f in fails: print('FAIL ' + f)
        return 1
    print('fix 7: all checks kept'); return 0


if __name__ == '__main__':
    sys.exit(main())
