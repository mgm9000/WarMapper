"""[A part of tests/pages/sc_1781.py (21 Dec 2026, the check diet): until then tests/views/check_fix16.py. Its comparisons with "main as the fix found it"
are cut (tests/pages/data_guard.py and tests/preview/check_preview.py ask that of every branch against origin/main); its rules are kept.]

Checks for Fix 16 of the HIST 340 Greene chapter (16 Dec 2026): South Carolina 1781 gets the numbered box a leg, from the chapter only.

Morgan, 15 Dec 2026, 18:44 PT: "Build an info box for all the events on the left side of the map with numbers like previous maps." Reading f:
the major events of each leg, as Fix 11 did for the campaign. Morgan, 16 Dec 2026, 13:56 PT: "Yes, i approve the 31 event list"
(claude/greene-review5-fix16-proposal.md in the Project). The brief: keep Gates III and IV, the tap-a-symbol detail, the pane's list and
"All events: jump to one".

  python3 tests/pages/parts/sc_legs.py           format checks, then the page from the chapter in headless Chrome: played through at 1440x900,
                                               1920x1080 and 1280x720, presenter mode on at 1440x900, a phone at 390x844, and the page alone
  python3 tests/pages/parts/sc_legs.py --quick   1440x900 only
  FIX16_SHOTS=<folder>                         also save pictures of each leg's start, box complete and fade, and of each gate

  - format (no browser): the chapter gives greene-sc-1781 eight views, one a leg, with 3, 3, 5, 4, 6, 2, 2 and 6 numbered lines, each with a source
    and one tie drawn on the map, at Fix 11's settings; the page's own battle file has no views; Gates III and IV are the page's gates;
  - played through, presenter mode off (each size), as check_fix11: nothing drawn and nothing moving while the camera eases to a leg; no halt
    while a force moves; every number of the leg comes on once, in order, and its line lights; the box covers no force, number or clash; the box
    stays about 2 s (3 before Fix 23) after the last number and fades over about 0.5 s (1 before Fix 23);
  - Gate III: after leg 4's fade the page shows Gate III by itself (the box gives way to the gate's, the pane to its scorecard and Continue), and
    waits; Continue plays leg 5; the bar reads 1 2 3 4 Gate III 5 6 7 8 Gate IV on one row;
  - the last leg keeps its box; Next shows Gate IV, which offers the next page;
  - Back from Gate III shows leg 4 whole; Back from leg 5 shows Gate III; Back on leg 1 leads to Guilford Courthouse;
  - presenter mode: the page holds once a leg (legs 1 to 7), and Right goes on; the gate waits too;
  - an event in the pane opens its leg, whole, with its clash's detail; a tap on a clash symbol shows its detail;
  - phone (390x844): no box; the card names the leg ("Leg 1 of 8"), and the gate;
  - the campaign and the lead-up from the chapter have no gate inside them (their views are as before);
  - the page opened without ?chapter= is not in views and keeps its eight legs.
"""
import json, os, sys, time
import os, sys; sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))); import fonts_ready  # noqa: E402,F401  every page opened here waits for its fonts

# Fix 23 (20 Dec 2026; Morgan, SC-13, choice A "Cut waiting first"): the box stays 2 s after the last number (was 3) and fades over 0.5 s (was 1);
# the camera's move takes 2 s; the marches take PACE_S seconds in all at every size (pace_seconds). The rules are kept; only the figures follow the fix.
HOLD, FADE, PACE_S = 2, 0.5, 88
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, os.path.join(ROOT, 'tests', 'preview')); sys.path.insert(0, os.path.join(ROOT, 'tools')); sys.path.insert(0, os.path.join(ROOT, 'pipeline'))

PAGE = '/playbacks/greene-sc-1781/'
CHAP = PAGE + '?chapter=hist-340-greene'
NUMS = [3, 3, 5, 4, 6, 2, 2, 6]
N = len(NUMS); MID = 3   # Gate III follows leg 4
PROBE = ("window.__P=[];window.__U=[];window.__R=[];window.__wmProbe=function(o){var u=o.units.map(function(u){return [u.id,Math.round(u.x),Math.round(u.y)]});window.__P.push([Date.now(),u]);if(window.__P.length>40)window.__P.shift();window.__U.push([Date.now(),u])};"
         "(function loop(){try{if(window.__wm&&__wm.views){var v=__wm.views();if(v)window.__R.push([Date.now(),v.i,v.phase,v.t,v.op,v.endAt,v.fadeAt,v.easeAt,v.held?1:0,v.gateId])}}catch(e){}requestAnimationFrame(loop)})()")
NOW = """(function(){if(!window.__wm)return null;var v=__wm.views();if(!v)return null;var m=__wm.mv.map,c=m.getCenter(),P=window.__P||[],p=P[P.length-1]||[0,[]],bx=v.box,o=[];
 function ov(r){return bx&&v.op>0.05&&r[0]<bx[2]&&r[2]>bx[0]&&r[1]<bx[3]&&r[3]>bx[1]}
 v.hits.forEach(function(h){if((/^(C|N):/.test(h.id)||h.id.indexOf(':')<0)&&ov(h.r))o.push(h.id)});
 (Date.now()-p[0]<400?p[1]:[]).forEach(function(u){if(ov([u[1]-12,u[2]-9,u[1]+12,u[2]+9]))o.push('U:'+u[0])});
 var steps=Array.prototype.map.call(document.querySelectorAll('#vwbar .vwsteps button'),function(q){return [q.getAttribute('data-vw')!=null?'v'+q.getAttribute('data-vw'):'g'+q.getAttribute('data-vg'),q.textContent,q.offsetTop,q.classList.contains('on')]});
 return {i:v.i,gate:v.gate,gateId:v.gateId,mid:v.midGates,phase:v.phase,mode:v.mode,t:v.t,c:[c.lng,c.lat],z:m.getZoom(),moving:m.isMoving(),marks:v.marks.filter(function(q){return q.key.split(':')[0]===String(v.i)}).map(function(q){return q.n}),lines:v.lines.map(function(x){return x.state}),
   op:v.op,held:v.held,fading:v.fading,ending:v.ending,stands:v.stands,tight:v.tight,total:v.total,px:v.px,over:v.over,box:bx,steps:steps,
   units:(Date.now()-p[0]<400?p[1]:null),under:o,card:(document.getElementById('vwcard')||{}).textContent||'',cardOn:!!(document.getElementById('vwcard')&&!document.getElementById('vwcard').hidden),
   boxText:(document.getElementById('vwbox')||{}).textContent||'',pane:(document.getElementById('panel')||{}).textContent||'',go:!!document.querySelector('#panel #gatego'),
   next:(document.getElementById('vwnext')||{}).textContent||''}})()"""
OUTD = ''


def formats():
    import battlefile as bf
    fails = []; notes = []
    ch = json.load(open(os.path.join(ROOT, 'chapters', 'hist-340-greene.json'), encoding='utf-8'))
    e = [x for x in ch['playbacks'] if x['page'] == 'greene-sc-1781'][0]
    V = e.get('views') or []
    if len(V) != N: fails.append('format: the chapter gives greene-sc-1781 %d views (%d wanted, one a leg)' % (len(V), N))
    got = [len([l for l in v.get('lines', []) if l.get('number') is not None]) for v in V]
    if got != NUMS: fails.append('format: numbered lines by leg %s (%s wanted)' % (got, NUMS))
    for v in V:
        if not (v.get('run_on') and v.get('pace') and v.get('steady') and v.get('space_seconds') == 2 and v.get('run_on_seconds') == HOLD and v.get('fade_out_seconds') == FADE and v.get('ease_seconds') == 2 and v.get('pace_seconds') == PACE_S and v.get('word') == 'Leg'):
            fails.append('format: view %d is not at Fix 11\'s settings as Fix 23 left them' % v['n'])
        for l in v.get('lines', []):
            if not l.get('sources'): fails.append('format: leg %d line %s has no source' % (v['n'], l.get('number')))
            if '(S' in l['text'] or ' S1' in l['text'] or ' S2' in l['text']: fails.append('format: leg %d line %s names a source in the box' % (v['n'], l.get('number')))
    sc = json.load(open(os.path.join(ROOT, 'playbacks', 'greene-sc-1781', 'battle.json'), encoding='utf-8'))
    if sc.get('views'): fails.append('format: the page\'s own battle file has views (the standard page must not change)')
    p = bf.views_problems(dict(sc, views=V))
    if p: fails.append('format: the chapter\'s views break the format: %s' % '; '.join(p[:4]))
    gates = [(g['id'], g['at']) for g in e.get('gates', [])]
    if gates != [('GRG3', '1781-06-19'), ('GRG4', '1781-09-09')]: fails.append('format: the page\'s gates are %s (Gates III and IV wanted)' % gates)
    notes.append('format: %d views, numbers %s, gates %s' % (len(V), got, [g[0] for g in gates]))
    return fails, notes


def play(br, url, w, h, tag, fails, notes, presenter=False, shots=None):
    pg = br.new_page(viewport={'width': w, 'height': h}); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.add_init_script(PROBE)
    if presenter: pg.add_init_script("(function(){var k=setInterval(function(){if(window.__wm&&__wm.presenter&&__wm.views&&__wm.views()){__wm.presenter.set(true);clearInterval(k)}},20)})()")
    pg.goto(url); t0 = time.time(); rec = []; holds = []; done = False; gate = {}
    def shot(name):
        if shots is not None and name not in shots: shots.add(name); pg.screenshot(path=os.path.join(OUTD, 'fix16-%dx%d-%s.png' % (w, h, name)))
    while time.time() - t0 < 480:
        s = pg.evaluate(NOW)
        if s:
            s['w'] = time.time() - t0; rec.append(s)
            if not s['gate']:
                if s['phase'] == 'end' and not s['fading']: shot('leg%d-complete' % (s['i'] + 1))
                if s['phase'] == 'play': shot('leg%d-start' % (s['i'] + 1))
                if s['fading'] and 0.35 < s['op'] < 0.65: shot('leg%d-fade' % (s['i'] + 1))
            if presenter and s['held'] and not s['gate']:
                holds.append(s['i']); pg.wait_for_timeout(1200); s2 = pg.evaluate(NOW)
                if not (s2['held'] and s2['i'] == s['i']): fails.append('%s presenter: the hold at leg %d did not wait for Right' % (tag, s['i'] + 1))
                pg.keyboard.press('ArrowRight')
            if s['gate'] and s['gateId'] == 'GRG3' and 'seen' not in gate:
                gate['seen'] = s['w']; pg.wait_for_timeout(700); shot('gate3'); g1 = pg.evaluate(NOW); pg.wait_for_timeout(2300); g2 = pg.evaluate(NOW)
                gate['state'] = g1
                if not (g2['gate'] and g2['gateId'] == 'GRG3'): fails.append('%s: Gate III did not wait for Continue' % tag)
                if 'Break the posts' not in g1['boxText']: fails.append('%s: the box did not give way to Gate III\'s (%r)' % (tag, g1['boxText'][:60]))
                if not g1['go'] or 'Favors Greene' not in g1['pane']: fails.append('%s: the pane does not show Gate III with Continue' % tag)
                if g1['i'] != MID or sorted(g1['marks']) != list(range(1, NUMS[MID] + 1)): fails.append('%s: Gate III does not keep leg 4\'s picture (leg %d, numbers %s)' % (tag, g1['i'] + 1, g1['marks']))
                if g1['under']: notes.append('%s Gate III: under the gate\'s box: %s' % (tag, ', '.join(sorted(set(g1['under']))[:6])))
                gate['wait'] = time.time() - t0 - gate['seen']
                if presenter: pg.keyboard.press('ArrowRight')
                else: pg.click('#panel #gatego')
                gate['go'] = time.time() - t0
            if s['i'] == N - 1 and s['phase'] == 'end' and not s['gate']:
                pg.wait_for_timeout(5000); s2 = pg.evaluate(NOW); s2['w'] = time.time() - t0; rec.append(s2)
                if s2['op'] < 0.99 or s2['gate']: fails.append('%s: the last leg\'s box did not stay' % tag)
                pg.click('#vwnext'); pg.wait_for_timeout(1500); s3 = pg.evaluate(NOW); shot('gate4')
                if not (s3['gate'] and s3['gateId'] == 'GRG4' and 'High Hills to Eutaw' in s3['boxText']): fails.append('%s: Next on leg 8 did not show Gate IV (%s)' % (tag, s3['gateId']))
                if 'Next in this chapter' not in s3['pane']: fails.append('%s: Gate IV does not offer the next page' % tag)
                if 'Next page' not in s3['next']: fails.append('%s: the bar on Gate IV does not offer Next page (%r)' % (tag, s3['next']))
                done = True; break
        pg.wait_for_timeout(60)
    if not done: fails.append('%s: the page did not reach the end of leg 8 in 8 minutes' % tag)
    if 'seen' not in gate: fails.append('%s: Gate III never came' % tag)
    rec = {'samples': rec, 'R': pg.evaluate('window.__R'), 'U': pg.evaluate('window.__U'), 'gate': gate}
    if errs: fails.append('%s: page errors: %s' % (tag, '; '.join(errs[:3])))
    return pg, rec, holds


def judge(rec, tag, fails, notes, presenter=False):
    S, R, U = rec['samples'], rec['R'], rec['U']
    by = {}
    for s in S:
        if not s['gate']: by.setdefault(s['i'], []).append(s)
    if sorted(by) != list(range(N)): fails.append('%s: legs seen %s (1 to %d wanted)' % (tag, [k + 1 for k in sorted(by)], N)); return
    fr = {}; gfr = [x for x in R if x[9] == 'GRG3']
    for x in R:
        if not x[9]: fr.setdefault(x[1], []).append(x)   # [now, i, phase, t, op, endAt, fadeAt, easeAt, held, gate]
    def drawn(a, b): return [u for u in U if a <= u[0] <= b]
    def moving_units(a, b):
        fs = drawn(a, b)
        if len(fs) < 2: return set()
        p0 = {q[0]: q[1:] for q in fs[0][1]}; p1 = {q[0]: q[1:] for q in fs[-1][1]}
        return {k for k in p0 if k in p1 and abs(p0[k][0] - p1[k][0]) + abs(p0[k][1] - p1[k][1]) > 1}
    lens = []
    st0 = [s for s in S[0]['steps']]
    want = ['v%d' % i for i in range(4)] + ['gGRG3'] + ['v%d' % i for i in range(4, 8)] + ['v8']
    if [x[0] for x in st0] != want: fails.append('%s: the bar\'s steps are %s' % (tag, [x[1] for x in st0]))
    elif len({x[2] for x in st0}) != 1: fails.append('%s: the bar\'s steps take two rows' % tag)
    notes.append('%s: bar %s' % (tag, ' '.join(x[1] for x in st0)))
    for i in range(N):
        F = [x for x in fr.get(i, []) if not (i == MID and gfr and x[0] > gfr[0][0])]; Smp = by[i]; tg = '%s leg %d' % (tag, i + 1)
        ease = [x for x in F if x[2] == 'ease']
        if ease:
            bad = [u for u in drawn(ease[0][0] + 200, ease[-1][0]) if u[1]]
            if bad: fails.append('%s: %d force(s) drawn while the camera eases' % (tg, len(bad[0][1])))
        play = [x for x in F if x[2] == 'play']; worst = 0; stood = 0; k = 0
        while k < len(play):
            j = k
            while j + 1 < len(play) and abs(play[j + 1][3] - play[k][3]) < 1e-9: j += 1
            dur = (play[j][0] - play[k][0]) / 1000.0
            if dur > 0.3:
                halted = moving_units(play[k][0] - 250, play[k][0]) & moving_units(play[j][0], play[j][0] + 250)
                if halted: worst = max(worst, dur)
                else: stood = max(stood, dur)
            k = j + 1
        if worst > 0.3: fails.append('%s: the clock stood %.1f s while a force was on the move (SR-65: no halt)' % (tg, worst))
        if stood > 0.3: notes.append('%s: the clock waits %.1f s once, with every force standing' % (tg, stood))
        first = {}
        for s in Smp:
            for q in s['marks']: first.setdefault(q, s['w'])
        if sorted(first) != list(range(1, NUMS[i] + 1)): fails.append('%s: numbers %s came on (1 to %d wanted)' % (tg, sorted(first), NUMS[i]))
        elif sorted(first, key=lambda q: (round(first[q], 1), q)) != sorted(first): fails.append('%s: the numbers came on out of order: %s' % (tg, sorted(first, key=lambda q: first[q])))
        lit = {j_ for s in Smp for j_, st in enumerate(s['lines']) if st == 'cur'}
        same = len([x for x in (Smp[-1]['tight'] or []) if x['gap'] < 0.05])   # two events on one day while a force moves: one number, both on at once (reported)
        if len(lit) < NUMS[i] - same: fails.append('%s: %d of %d lines lit' % (tg, len(lit), NUMS[i]))
        elif len(lit) < NUMS[i]: notes.append('%s: %d of %d lines lit as the current line: %d pair(s) on one day while a force moves come on together' % (tg, len(lit), NUMS[i], same))
        under = sorted({u for s in Smp for u in s['under']})
        if under: fails.append('%s: under the box: %s' % (tg, ', '.join(under[:6])))
        endAt = next((x[5] for x in reversed(F) if x[5]), None); fadeAt = next((x[6] for x in reversed(F) if x[6]), None)
        if i < N - 1:
            if i == MID: nxtAt = gfr[0][0] if gfr else None
            else: nxtAt = next((x[7] for x in fr.get(i + 1, []) if x[7]), None)
            if not (endAt and fadeAt and nxtAt): fails.append('%s: the box did not hold, fade and give way (end %s, fade %s, next %s)' % (tg, endAt, fadeAt, nxtAt))
            else:
                hold = (fadeAt - endAt) / 1000.0; fade = (nxtAt - fadeAt) / 1000.0
                if not presenter and not HOLD - 0.1 < hold < HOLD + 0.3: fails.append('%s: the box stayed %.2f s after the last number (%s wanted)' % (tg, hold, HOLD))
                if not FADE - 0.1 < fade < FADE + (0.65 if i == MID else 0.35): fails.append('%s: the fade took %.2f s (%s wanted)' % (tg, fade, FADE))   # Fix 23: into Gate III the test sees the gate when its pane is first drawn, about 0.4 s late in software Chrome; on the page's own stepped clock that fade takes 0.56 s, as every other (check_fix23 measures it)
            lens.append(((nxtAt or F[-1][0]) - F[0][0]) / 1000.0)
        else:
            lens.append(((endAt or F[-1][0]) - F[0][0]) / 1000.0)
        if Smp[-1]['tight']: notes.append('%s: numbers closer than 2 s while a force moves: %s' % (tg, ', '.join('%.1f s' % x['gap'] for x in Smp[-1]['tight'])))
        if Smp[0]['over']: notes.append('%s: the box is %d px too long at 16 px (scrolls)' % (tg, Smp[0]['over']))
        notes.append('%s: type %s px' % (tg, Smp[0]['px'])) if i == 0 else None
    g = rec['gate']
    notes.append('%s: legs %s s (the last to its last number); %.0f s in all, with presenter %s; Gate III shown after leg 4 and waited %.1f s for the test\'s click' %
                 (tag, ', '.join('%.1f' % x for x in lens), sum(lens), 'on' if presenter else 'off', g.get('wait', -1)))
    return lens


def main():
    import check_preview_browser as CP
    from playwright.sync_api import sync_playwright
    fails, notes = formats()
    if '--format' in sys.argv:   # 21 Dec 2026 (the check diet): the rows and the exporter's refusals alone, for the quick tier
        for n in notes: print('    ' + n)
        for x in fails: print('FAIL ' + x)
        return 1 if fails else 0
    quick = '--quick' in sys.argv
    srv, port = CP.serve(); base = 'http://127.0.0.1:%d' % port
    exe = next((p for p in ('/usr/bin/google-chrome', '/usr/bin/chromium') if os.path.exists(p)), None)
    global OUTD; OUTD = os.environ.get('FIX16_SHOTS') or ''
    with sync_playwright() as pw:
        br = pw.chromium.launch(executable_path=exe, args=['--use-gl=swiftshader', '--enable-webgl', '--ignore-gpu-blocklist']) if exe else pw.chromium.launch()
        for (w, h) in ((1440, 900),) + (() if quick else ((1920, 1080), (1280, 720))):
            tag = '%dx%d' % (w, h)
            pg, rec, _ = play(br, base + CHAP, w, h, tag, fails, notes, shots=set() if OUTD else None)
            judge(rec, tag, fails, notes)
            if (w, h) == (1440, 900):
                pg.evaluate('__wm.viewGo(4,"complete")'); pg.wait_for_timeout(3500); pg.click('#vwback'); pg.wait_for_timeout(1500)
                s = pg.evaluate(NOW)
                if not (s['gate'] and s['gateId'] == 'GRG3'): fails.append('%s: Back from leg 5 did not show Gate III (%s, leg %d)' % (tag, s['gateId'], s['i'] + 1))
                pg.click('#vwback'); pg.wait_for_timeout(3500); s = pg.evaluate(NOW)
                if not (not s['gate'] and s['i'] == MID and s['phase'] == 'end' and sorted(s['marks']) == [1, 2, 3, 4] and 'pale' not in s['lines'] and s['op'] > 0.99):
                    fails.append('%s: Back from Gate III is not leg 4 whole (gate %s, leg %d, %s, numbers %s)' % (tag, s['gateId'], s['i'] + 1, s['phase'], s['marks']))
                pg.evaluate('__wm.viewGo(0,"complete")'); pg.wait_for_timeout(3500)
                bk = pg.evaluate("[!document.getElementById('vwback').disabled, !!document.querySelector('#panel [data-lnk=\"guilford-courthouse\"]')]")
                if bk != [True, True]: fails.append('%s leg 1: Back to Guilford Courthouse is not offered (bar %s, pane %s)' % (tag, bk[0], bk[1]))
                # an event in the pane: its leg, whole, and its clash
                pg.evaluate("(function(){var d=document.querySelector('#panel details.evs');if(d)d.open=true;var b=document.querySelector('#panel button[data-orev=\"GSE31\"]');if(b)b.click()})()"); pg.wait_for_timeout(3500)
                s = pg.evaluate(NOW)
                if not (s['i'] == 5 and s['phase'] == 'end') or 'Shubrick' not in s['pane']: fails.append('%s: Quinby Bridge in the pane did not open leg 6 with its detail (leg %d, %s)' % (tag, s['i'] + 1, s['phase']))
                # a tap on a clash symbol: its detail in the pane
                pg.evaluate('__wm.viewGo(1,"complete")'); pg.wait_for_timeout(3500)
                r = pg.evaluate("(function(){var h=__wm.views().hits.filter(function(x){return x.id==='C:GSC02'})[0];if(!h)return null;var w=document.querySelector('.wrap')||document.body,b=w.getBoundingClientRect();return [b.left+(h.r[0]+h.r[2])/2,b.top+(h.r[1]+h.r[3])/2]})()")
                if not r: fails.append('%s: no clash symbol for Hobkirk\'s Hill on leg 2' % tag)
                else:
                    pg.mouse.click(r[0], r[1]); pg.wait_for_timeout(1200); pane = pg.evaluate("document.getElementById('panel').textContent")
                    if 'Saunders' not in pane and 'gives way' not in pane: fails.append('%s: a tap on Hobkirk\'s Hill did not show its detail' % tag)
                # the campaign and the lead-up have no gate inside them
                for other in ('greene-carolina-campaign', 'greene-lead-up-1780'):
                    q = br.new_page(viewport={'width': 1440, 'height': 900}); q.goto(base + '/playbacks/%s/?chapter=hist-340-greene' % other); q.wait_for_timeout(5000)
                    mg = q.evaluate("(function(){var v=__wm.views();return v?v.midGates:null})()")
                    if mg != []: fails.append('%s from the chapter: gates inside it %r ([] wanted)' % (other, mg))
                    q.close()
            pg.close()
        pg, rec, holds = play(br, base + CHAP, 1440, 900, '1440x900 presenter', fails, notes, presenter=True)
        judge(rec, '1440x900 presenter', fails, notes, presenter=True)
        if holds != list(range(N - 1)): fails.append('presenter: held at legs %s (once a leg, 1 to %d, wanted)' % ([x + 1 for x in holds], N - 1))
        pg.close()
        if not quick:
            pg = br.new_page(viewport={'width': 390, 'height': 844}); pg.add_init_script(PROBE); pg.goto(base + CHAP); pg.wait_for_timeout(6000)
            s = pg.evaluate(NOW)
            if not s['cardOn'] or 'Leg 1 of 8' not in s['card']: fails.append('390x844: the card does not name the leg (%r)' % s['card'])
            if OUTD: pg.screenshot(path=os.path.join(OUTD, 'fix16-390x844-leg1.png'))
            pg.evaluate("__wm.viewGo(3,'complete')"); pg.wait_for_timeout(3500); pg.evaluate("__wm.viewNext()"); pg.wait_for_timeout(1500); s = pg.evaluate(NOW)
            if not (s['gate'] and 'Gate III' in s['card']): fails.append('390x844: the card does not name Gate III (%r)' % s['card'])
            if OUTD: pg.screenshot(path=os.path.join(OUTD, 'fix16-390x844-gate3.png'))
            notes.append('390x844: %s; bar %s' % (s['card'], ' '.join(x[1] for x in s['steps']))); pg.close()
        pg = br.new_page(viewport={'width': 1440, 'height': 900}); pg.goto(base + PAGE); pg.wait_for_timeout(5000)
        alone = pg.evaluate("[__wm.views(),__wm.orientation.legs()]")
        if alone[0] is not None or alone[1] != N: fails.append('the page alone: views %r, legs %r (no views and its eight legs wanted)' % alone)
        pg.close(); br.close()
    for n in notes: print('    ' + n)
    if fails:
        for f in fails: print('FAIL ' + f)
        return 1
    print('fix 16 South Carolina 1781 in views: all checks kept'); return 0


if __name__ == '__main__':
    sys.exit(main())
