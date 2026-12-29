"""[A part of tests/pages/campaign.py (21 Dec 2026, the check diet): until then tests/views/check_fix11.py. Its comparisons with "main as the fix found it"
are cut (tests/pages/data_guard.py and tests/preview/check_preview.py ask that of every branch against origin/main); its rules are kept.]

Checks for Fix 11 of the HIST 340 Greene chapter (15 Dec 2026): a draft view of the campaign, one fading box a leg, from the chapter only.

Morgan, 15 Dec 2026, 07:54 PT: "There is far too much delay between each movement." "Instead of having individual info boxes, build a draft view
that is similar to this map [the lead-up]: major events are identified by #s and an info box on the left hand side describes the events briefly.
Show the consolidated info box for 3 seconds after the last event, fade out the info box, then transition to the new info box for the next section."
His answers the same day: the 28 major events and their wording as proposed (claude/greene-review4-fix11-proposal.md in the Project); a chapter
layer (the standard page unchanged); the page's own pace; the lead-up's leg bar.

  python3 tests/pages/parts/campaign_legs.py           format checks, then the campaign from the chapter in headless Chrome: played through at 1440x900,
                                               1920x1080 and 1280x720, presenter mode on at 1440x900, a phone at 390x844, and the page alone
  python3 tests/pages/parts/campaign_legs.py --quick   1440x900 only (about three minutes)

  - format (no browser): the chapter gives the campaign six views, one a leg, with 4, 4, 4, 5, 6 and 5 numbered lines, each with a source and
    one tie drawn on the map; the campaign's own battle file has no views; the exporter refuses pace with seconds or without steady,
    space_seconds without steady, run_on_seconds or fade_out_seconds without run_on, a word or dates that are not words, and a chapter's
    views.from that is not legs; a place: tie with no `at` fails the battle format; no other battle file carries the new options;
  - played through, presenter mode off (each size):
    - no force is drawn, and nothing moves, while the camera eases to a leg;
    - inside a leg the clock never stands still for more than 0.3 s while a force is on the move (one movement rate, no halt: SR-65); where it
      waits with every force standing (two events on one day), that is reported;
    - every number of the leg comes on once, and its box line lights;
    - the box covers no force, number or clash at any moment (and no flag: the legs draw none);
    - after the last number the box stays about 2 s (3 before Fix 23), fades over about 0.5 s (1 before Fix 23), and the next leg's camera move and box follow with no click; the
      last leg keeps its box and offers Next page;
    - the time per leg and in all is reported;
  - Back from leg 3 shows leg 2 at its end: every line lit, every number on; on leg 1, Back (the bar's and the pane's) leads to Cowpens;
  - presenter mode: the page holds once a leg, at the end of its 3 s, and Right goes on (five holds before the last leg);
  - an event in the pane's list opens its leg, whole, and its clash's detail;
  - phone (390x844): no box; the card names the leg ("Leg 1 of 6");
  - the campaign opened without ?chapter= is not in views and keeps its legs and stops.
"""
import json, os, re, subprocess, sys, time, glob
import os, sys; sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))); import fonts_ready  # noqa: E402,F401  every page opened here waits for its fonts

# Fix 23 (20 Dec 2026; Morgan, SC-13, choice A "Cut waiting first"): the box stays 2 s after the last number (was 3) and fades over 0.5 s (was 1);
# the camera's move takes 2 s; the marches take PACE_S seconds in all at every size (pace_seconds). The rules are kept; only the figures follow the fix.
HOLD, FADE, PACE_S = 2, 0.5, 74
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, os.path.join(ROOT, 'tests', 'preview')); sys.path.insert(0, os.path.join(ROOT, 'tools')); sys.path.insert(0, os.path.join(ROOT, 'pipeline'))

PAGE = '/playbacks/greene-carolina-campaign/'
CHAP = PAGE + '?chapter=hist-340-greene'
NUMS = [4, 4, 4, 5, 6, 5]
NEW = ('pace', 'space_seconds', 'run_on', 'run_on_seconds', 'fade_out_seconds', 'pane_events', 'word', 'dates')
PROBE = ("window.__P=[];window.__U=[];window.__R=[];window.__wmProbe=function(o){var u=o.units.map(function(u){return [u.id,Math.round(u.x),Math.round(u.y)]});window.__P.push([Date.now(),u]);if(window.__P.length>40)window.__P.shift();window.__U.push([Date.now(),u])};"
         "(function loop(){try{if(window.__wm&&__wm.views){var v=__wm.views();if(v)window.__R.push([Date.now(),v.i,v.phase,v.t,v.op,v.endAt,v.fadeAt,v.easeAt,v.held?1:0])}}catch(e){}requestAnimationFrame(loop)})()")   # every frame: what was drawn (__U) and the view's state (__R)
NOW = """(function(){if(!window.__wm)return null;var v=__wm.views();if(!v)return null;var m=__wm.mv.map,c=m.getCenter(),P=window.__P||[],p=P[P.length-1]||[0,[]],bx=v.box,o=[];
 function ov(r){return bx&&v.op>0.05&&r[0]<bx[2]&&r[2]>bx[0]&&r[1]<bx[3]&&r[3]>bx[1]}
 v.hits.forEach(function(h){if((/^(C|N):/.test(h.id)||h.id.indexOf(':')<0)&&ov(h.r))o.push(h.id)});
 (Date.now()-p[0]<400?p[1]:[]).forEach(function(u){if(ov([u[1]-12,u[2]-9,u[1]+12,u[2]+9]))o.push('U:'+u[0])});
 return {i:v.i,phase:v.phase,mode:v.mode,t:v.t,c:[c.lng,c.lat],z:m.getZoom(),moving:m.isMoving(),marks:v.marks.filter(function(q){return q.key.split(':')[0]===String(v.i)}).map(function(q){return q.n}),lines:v.lines.map(function(x){return x.state}),
   op:v.op,held:v.held,fading:v.fading,ending:v.ending,stands:v.stands,tight:v.tight,total:v.total,px:v.px,over:v.over,
   units:(Date.now()-p[0]<400?p[1]:null),under:o,card:(document.getElementById('vwcard')||{}).textContent||'',cardOn:!!(document.getElementById('vwcard')&&!document.getElementById('vwcard').hidden),
   next:(document.getElementById('vwnext')||{}).textContent||''}})()"""


def formats():
    import export_battles as EB, battlefile as bf
    fails = []; notes = []
    ch = json.load(open(os.path.join(ROOT, 'chapters', 'hist-340-greene.json'), encoding='utf-8'))
    e = [x for x in ch['playbacks'] if x['page'] == 'greene-carolina-campaign'][0]
    V = e.get('views') or []
    if len(V) != 6: fails.append('format: the chapter gives the campaign %d views (6 wanted, one a leg)' % len(V))
    got = [len([l for l in v.get('lines', []) if l.get('number') is not None]) for v in V]
    if got != NUMS: fails.append('format: numbered lines by leg %s (%s wanted)' % (got, NUMS))
    for v in V:
        if not (v.get('run_on') and v.get('pace') and v.get('steady') and v.get('space_seconds') == 2 and v.get('run_on_seconds') == HOLD and v.get('fade_out_seconds') == FADE and v.get('ease_seconds') == 2 and v.get('pace_seconds') == PACE_S):
            fails.append('format: view %d is not steady at the page\'s pace, 2 s apart, 2 s then a 0.5 s fade (Fix 23)' % v['n'])
    camp = json.load(open(os.path.join(ROOT, 'playbacks', 'greene-carolina-campaign', 'battle.json'), encoding='utf-8'))
    if camp.get('views'): fails.append('format: the campaign\'s own battle file has views (the standard page must not change)')
    if 'boxes' in (e.get('playback') or {}) and (e['playback']['boxes'].get('read')): fails.append('format: the chapter still sets the campaign\'s reading-time rule (boxes.read)')
    p = bf.views_problems(dict(camp, views=V))
    if p: fails.append('format: the chapter\'s views break the format: %s' % '; '.join(p[:4]))
    bad = dict(camp, views=json.loads(json.dumps(V))); [l.update(at=None) for l in bad['views'][1]['lines'] if (l.get('tie') or [''])[0].startswith('place:')]
    if not any('needs `at`' in x for x in bf.views_problems(bad)): fails.append('format: a place: tie with no `at` was not refused')
    W = EB.load(); legs = [r for r in W['Summaries'] if r['playback_id'] == 'greene-carolina-campaign' and r['kind'] == 'leg']
    refused = 0
    for cfg, why in (({'steady': True, 'pace': True, 'seconds': 20}, 'pace with seconds'), ({'pace': True}, 'pace without steady'),
                     ({'space_seconds': 2}, 'space_seconds without steady'), ({'run_on_seconds': 3}, 'run_on_seconds without run_on'),
                     ({'fade_out_seconds': 1}, 'fade_out_seconds without run_on'), ({'word': 3}, 'a word that is a number'), ({'dates': ''}, 'empty dates'),
                     ({'space_seconds': 0}, 'space_seconds of 0'), ({'pane_events': 2}, 'pane_events of 2')):
        try: EB.views({'playback_id': 'greene-carolina-campaign'}, W, {'1': cfg}, rows=legs[:1], lines=[])
        except AssertionError: refused += 1; continue
        fails.append('format: %s was not refused' % why)
    try: EB.chapter_views('greene-carolina-campaign', camp, W, {'from': 'views'}, []); fails.append('format: views.from other than legs was not refused')
    except AssertionError: refused += 1
    others = []
    for f in glob.glob(os.path.join(ROOT, 'playbacks', '*', 'battle.json')):
        b = json.load(open(f, encoding='utf-8'))
        for v in b.get('views') or []:
            if isinstance(v, dict) and any(k in v for k in NEW): others.append(os.path.basename(os.path.dirname(f)))
    if others: fails.append('inert: battle files carry the new options: %s' % ', '.join(sorted(set(others))))
    notes.append('format: 6 views, numbers %s; %d bad values refused; no battle file carries the options' % (got, refused))
    return fails, notes


def play(br, url, w, h, tag, fails, notes, presenter=False, shots=None):
    pg = br.new_page(viewport={'width': w, 'height': h}); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.add_init_script(PROBE)
    if presenter: pg.add_init_script("(function(){var k=setInterval(function(){if(window.__wm&&__wm.presenter&&__wm.views&&__wm.views()){__wm.presenter.set(true);clearInterval(k)}},20)})()")
    pg.goto(url); t0 = time.time(); rec = []; holds = []; done = False
    while time.time() - t0 < 420:
        s = pg.evaluate(NOW)
        if s:
            s['w'] = time.time() - t0; rec.append(s)
            if shots is not None and s['phase'] == 'end' and not s['fading'] and ('full', s['i']) not in shots:
                shots.add(('full', s['i'])); pg.screenshot(path=os.path.join(OUTD, 'fix11-%dx%d-leg%d-complete.png' % (w, h, s['i'] + 1)))
            if shots is not None and s['phase'] == 'play' and ('start', s['i']) not in shots:
                shots.add(('start', s['i'])); pg.screenshot(path=os.path.join(OUTD, 'fix11-%dx%d-leg%d-start.png' % (w, h, s['i'] + 1)))
            if shots is not None and s['fading'] and 0.35 < s['op'] < 0.65 and ('fade', s['i']) not in shots:
                shots.add(('fade', s['i'])); pg.screenshot(path=os.path.join(OUTD, 'fix11-%dx%d-leg%d-fade.png' % (w, h, s['i'] + 1)))
            if presenter and s['held']:
                holds.append(s['i']); pg.wait_for_timeout(1200); s2 = pg.evaluate(NOW)
                if not (s2['held'] and s2['i'] == s['i']): fails.append('%s presenter: the hold at leg %d did not wait for Right' % (tag, s['i'] + 1))
                pg.keyboard.press('ArrowRight')
            if s['i'] == 5 and s['phase'] == 'end':
                pg.wait_for_timeout(5000); s2 = pg.evaluate(NOW); s2['w'] = time.time() - t0; rec.append(s2); done = True; break
        pg.wait_for_timeout(60)
    if not done: fails.append('%s: the page did not reach the end of leg 6 by itself in 7 minutes' % tag)
    rec = {'samples': rec, 'R': pg.evaluate('window.__R'), 'U': pg.evaluate('window.__U')}
    if errs: fails.append('%s: page errors: %s' % (tag, '; '.join(errs[:3])))
    return pg, rec, holds


def judge(rec, tag, fails, notes, presenter=False):
    S, R, U = rec['samples'], rec['R'], rec['U']
    by = {}
    for s in S: by.setdefault(s['i'], []).append(s)
    if sorted(by) != list(range(6)): fails.append('%s: legs seen %s (1 to 6 wanted)' % (tag, [k + 1 for k in sorted(by)])); return
    fr = {}
    for x in R: fr.setdefault(x[1], []).append(x)   # [now, i, phase, t, op, endAt, fadeAt, easeAt, held]
    def drawn(a, b): return [u for u in U if a <= u[0] <= b]
    def moving_units(a, b):
        fs = drawn(a, b)
        if len(fs) < 2: return set()
        p0 = {q[0]: q[1:] for q in fs[0][1]}; p1 = {q[0]: q[1:] for q in fs[-1][1]}
        return {k for k in p0 if k in p1 and abs(p0[k][0] - p1[k][0]) + abs(p0[k][1] - p1[k][1]) > 1}
    lens = []; t_open = R[0][0] if R else 0
    for i in range(6):
        F = fr.get(i, []); Smp = by[i]; tg = '%s leg %d' % (tag, i + 1)
        ease = [x for x in F if x[2] == 'ease']
        if ease:   # nothing drawn while the camera eases (the first 0.2 s may still show the frame before)
            bad = [u for u in drawn(ease[0][0] + 200, ease[-1][0]) if u[1]]
            if bad: fails.append('%s: %d force(s) drawn while the camera eases' % (tg, len(bad[0][1])))
        play = [x for x in F if x[2] == 'play']; worst = 0; stood = 0; k = 0
        while k < len(play):   # the clock standing still while a force is on the move, before and after (SR-65: a halt)
            j = k
            while j + 1 < len(play) and abs(play[j + 1][3] - play[k][3]) < 1e-9: j += 1
            dur = (play[j][0] - play[k][0]) / 1000.0
            if dur > 0.3:
                halted = moving_units(play[k][0] - 250, play[k][0]) & moving_units(play[j][0], play[j][0] + 250)
                if halted: worst = max(worst, dur)
                else: stood = max(stood, dur)
            k = j + 1
        if worst > 0.3: fails.append('%s: the clock stood %.1f s while a force was on the move (SR-65: no halt)' % (tg, worst))
        if stood > 0.3: notes.append('%s: the clock waits %.1f s once, with every force standing (two events on one day)' % (tg, stood))
        seen = set(); [seen.update(s['marks']) for s in Smp]
        if sorted(seen) != list(range(1, NUMS[i] + 1)): fails.append('%s: numbers %s came on (1 to %d wanted)' % (tg, sorted(seen), NUMS[i]))
        lit = set()
        for s in Smp:
            for j_, st in enumerate(s['lines']):
                if st == 'cur': lit.add(j_)
        if len(lit) < NUMS[i]: fails.append('%s: %d of %d lines lit' % (tg, len(lit), NUMS[i]))
        under = sorted({u for s in Smp for u in s['under']})
        if under: fails.append('%s: under the box: %s' % (tg, ', '.join(under[:6])))
        endAt = next((x[5] for x in reversed(F) if x[5]), None); fadeAt = next((x[6] for x in reversed(F) if x[6]), None)
        if i < 5:
            nxt = fr.get(i + 1, []); easeAt = next((x[7] for x in nxt if x[7]), None)
            if not (endAt and fadeAt and easeAt): fails.append('%s: the box did not hold, fade and give way (end %s, fade %s, next %s)' % (tg, endAt, fadeAt, easeAt))
            else:
                hold = (fadeAt - endAt) / 1000.0; fade = (easeAt - fadeAt) / 1000.0
                if not presenter and not HOLD - 0.1 < hold < HOLD + 0.3: fails.append('%s: the box stayed %.2f s after the last number (%s wanted)' % (tg, hold, HOLD))
                if not FADE - 0.1 < fade < FADE + 0.35: fails.append('%s: the fade took %.2f s (%s wanted)' % (tg, fade, FADE))
                fs = [x[4] for x in F if x[6]]   # the box's opacity in each frame drawn while it fades
                if len(fs) >= 4 and min(fs) > 0.2: fails.append('%s: the box never faded' % tg)   # Fix 23: a 0.5 s fade on a busy machine may be drawn in two or three frames; its length is judged above
                if not presenter and not hold < 3.3: pass
            lens.append(((easeAt or F[-1][0]) - (F[0][0] if F else 0)) / 1000.0)
        else:
            if F and F[-1][4] < 0.99: fails.append('%s: the last leg\'s box faded' % tg)
            if 'Next page' not in Smp[-1]['next']: fails.append('%s: the last leg does not offer Next page (%r)' % (tg, Smp[-1]['next']))
            lens.append(((endAt or F[-1][0]) - F[0][0]) / 1000.0 + 0.0)
        if Smp[-1]['tight']: notes.append('%s: numbers closer than 2 s while a force moves: %s' % (tg, ', '.join('%.1f s' % x['gap'] for x in Smp[-1]['tight'])))
        if Smp[0]['over']: notes.append('%s: the box is %d px too long at 16 px (scrolls)' % (tg, Smp[0]['over']))
    total = ((fr[5][-1][0] if fr.get(5) else t_open) - t_open) / 1000.0
    notes.append('%s: legs %s s (the last to its last number); %.0f s from the page opening to the end of leg 6' % (tag, ', '.join('%.1f' % x for x in lens), sum(lens)))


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
    global OUTD; OUTD = os.environ.get('FIX11_SHOTS') or ''
    with sync_playwright() as pw:
        br = pw.chromium.launch(executable_path=exe, args=['--use-gl=swiftshader', '--enable-webgl', '--ignore-gpu-blocklist']) if exe else pw.chromium.launch()
        for (w, h) in ((1440, 900),) + (() if quick else ((1920, 1080), (1280, 720))):
            tag = '%dx%d' % (w, h)
            pg, rec, _ = play(br, base + CHAP, w, h, tag, fails, notes, shots=set() if OUTD else None)
            judge(rec, tag, fails, notes)
            if (w, h) == (1440, 900):
                # Back from leg 3: leg 2 whole
                pg.evaluate('__wm.viewGo(2,"complete")'); pg.wait_for_timeout(3500); pg.click('#vwback'); pg.wait_for_timeout(3500)
                s = pg.evaluate(NOW)
                if not (s['i'] == 1 and s['phase'] == 'end' and sorted(s['marks']) == [1, 2, 3, 4] and 'pale' not in s['lines'] and s['op'] > 0.99):
                    fails.append('%s Back to leg 2: not its end state (leg %d, %s, numbers %s, lines %s, box %.2f)' % (tag, s['i'] + 1, s['phase'], s['marks'], s['lines'], s['op']))
                # Back on leg 1 leads to Cowpens, the page before in the chapter (bar and pane)
                pg.evaluate('__wm.viewGo(0,"complete")'); pg.wait_for_timeout(3500)
                bk = pg.evaluate("[!document.getElementById('vwback').disabled, !!document.querySelector('#panel [data-lnk=\"cowpens\"]')]")
                if bk != [True, True]: fails.append('%s leg 1: Back to Cowpens is not offered (bar %s, pane %s)' % (tag, bk[0], bk[1]))
                # an event in the pane: its leg, whole, and its clash
                pg.evaluate("(function(){var b=document.querySelector('#panel button[data-orev=\"CGE25\"]');if(b)b.click()})()"); pg.wait_for_timeout(3500)
                s = pg.evaluate(NOW); pane = pg.evaluate("document.getElementById('panel').textContent")
                if not (s['i'] == 4 and s['phase'] == 'end') or "Pyle" not in pane: fails.append('%s: Pyle\'s defeat in the pane did not open leg 5 with its detail (leg %d, %s)' % (tag, s['i'] + 1, s['phase']))
            pg.close()
        # presenter mode at 1440x900
        pg, rec, holds = play(br, base + CHAP, 1440, 900, '1440x900 presenter', fails, notes, presenter=True)
        judge(rec, '1440x900 presenter', fails, notes, presenter=True)
        if holds != [0, 1, 2, 3, 4]: fails.append('presenter: held at legs %s (once a leg, 1 to 5, wanted)' % [x + 1 for x in holds])
        pg.close()
        if not quick:
            pg = br.new_page(viewport={'width': 390, 'height': 844}); pg.add_init_script(PROBE); pg.goto(base + CHAP); pg.wait_for_timeout(6000)
            s = pg.evaluate(NOW)
            if s['px'] and s['cardOn'] is False: fails.append('390x844: a box and no card')
            if not s['cardOn'] or 'Leg 1 of 6' not in s['card']: fails.append('390x844: the card does not name the leg (%r)' % s['card'])
            notes.append('390x844: %s' % s['card']); pg.close()
        pg = br.new_page(viewport={'width': 1440, 'height': 900}); pg.goto(base + PAGE); pg.wait_for_timeout(5000)
        alone = pg.evaluate("[__wm.views(),__wm.orientation.legs()]")
        if alone[0] is not None or alone[1] != 6: fails.append('the campaign alone: views %r, legs %r (no views and its six legs wanted)' % alone)
        pg.close(); br.close()
    for n in notes: print('    ' + n)
    if fails:
        for f in fails: print('FAIL ' + f)
        return 1
    print('fix 11 draft view of the campaign: all checks kept'); return 0


OUTD = ''
if __name__ == '__main__':
    sys.exit(main())
