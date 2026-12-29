"""Play a playback in a browser and record what the camera does: every second of play, where the camera is centred, its zoom, what the
scale bar reads, which phase or date the clock is on, and how many of the drawn units are on the screen. The camera counterpart of
pace_check.py (written 4 Dec 2026, R-3 of claude/punic-wars-map-review-prompts.md, after Morgan's review of Chapter 1: three sea battles open
on the wrong place and then move; "scale" in his notes is what the scale bar reads at 1440 by 900).

  python3 tests/orientation/camera_check.py mylae                      one playback, from the opening to the end (a few minutes)
  python3 tests/orientation/camera_check.py mylae ecnomus aegates      several, one after another
  python3 tests/orientation/camera_check.py mylae --json out.json      keep every sample
  python3 tests/orientation/camera_check.py mylae --limit 120          stop after 120 s of play whatever the clock says
  python3 tests/orientation/camera_check.py pw2-hannibal-march --size 1200x800 --hash '#at=-0219-05-01&view=...'   at a window and a link

For each sample it prints: seconds since play was pressed; the clock (phase or date); the scale bar's reading; the camera's centre and its
distance from the place the playback is about (the `field` view if it has one, else the middle of its extent); how many drawn units stand
on the screen out of how many are drawn. It then says, for each phase or leg, the bar's readings seen, and the first second at which the
camera stood within 2 km... of the field (scaled to the bar).

Checks (exit 1 on a failure):
  - C-3 (5 Dec 2026, TR-25; Morgan's HM3, HM4: Hannibal under the Key): a unit whose symbol stands under the Key, the clock, the scale or the
    map's menus counts as off the screen (shown as id@box in the off column, and counted in a line of its own);
  - every unit drawn is on the screen for at least --on-screen (0.8) of the samples of each phase, after the opening ease has settled;
  - with a camera plan (playback.camera, SR-54 when built), the bar reads the plan's scale_km within one step at each keyframe once its ease is
    over, and the opening is at the plan's first keyframe with no travel from elsewhere.
Without a plan the checks are reported, not failed (--strict fails them too).
R-10 (4 Dec 2026, `pw1-lilybaeum`): with a plan, "off the field" is measured from the keyframe's own centre once its ease is over (a campaign's
plan moves about the region); on an orientation a year with nothing moving is a quiet year, reported, not an empty phase; --expect-off names a
year or phase where the plan follows one force and the others may leave the view (1f: "247 BCE", Hamilcar's raid, Morgan's L3).

Headless Chrome draws about 10 frames a second; the clock plays as it would for a reader. Needs playwright and a Chrome or Chromium.
"""
import argparse, json, math, os, sys, time
import os, sys; sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); import fonts_ready  # noqa: E402,F401  every page opened here waits for its fonts
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from check_page import serve, NET, graphics_lost

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
STEPS_KM = [0.01, 0.02, 0.05, 0.1, 0.2, 0.5, 1, 2, 5, 10, 20, 50, 100, 200]   # the scale bar's metric steps (WM.scaleBar), in km

PROBE = '''()=>{var w=window.__wm,m=w.mv.map,c=m.getCenter(),cv=m.getCanvas(),W=cv.clientWidth,H=cv.clientHeight,F=window.__F||[],f=F.length?F[F.length-1]:null;
  var sb=document.querySelector('#scale .sb span'),link=w.link(),at=(/at=([^&]*)/.exec(link)||[])[1]||'';
  var cr=m.getContainer().getBoundingClientRect(),BX=[];['orkey','when','scale','ctl'].forEach(function(id){var e=document.getElementById(id);if(!e||e.hidden)return;var r=e.getBoundingClientRect(),cs=getComputedStyle(e);
    if(r.width<2||r.height<2||cs.display==='none'||cs.visibility==='hidden'||+cs.opacity<0.05)return;BX.push([r.left-cr.left,r.top-cr.top,r.right-cr.left,r.bottom-cr.top,id])});
  var under=function(q){for(var j=0;j<BX.length;j++){var b=BX[j];if(q.x>b[0]-6&&q.x<b[2]+6&&q.y>b[1]-6&&q.y<b[3]+6)return b[4]}return ''};   // C-3 (TR-25): a unit under the Key, the clock, the scale or the map's menus is not on the screen
  var u=f?f.units:[],inn=function(q){return q.x>=0&&q.x<=W&&q.y>=0&&q.y<=H&&!under(q)},on=u.filter(inn).length;
  return {w:performance.now(),lng:c.lng,lat:c.lat,zoom:m.getZoom(),mpp:w.mv.mPerPx(),bar:sb?sb.textContent:'',clock:(document.getElementById('clock')||{}).textContent||'',
    title:(document.getElementById('clockdate')||{}).textContent||'',at:decodeURIComponent(at),t:f?f.t:null,drawn:u.length,on:on,
    off:u.filter(function(q){return !inn(q)}).map(function(q){var b=under(q);return b?q.id+'@'+b:q.id}),hid:u.filter(function(q){return q.x>=0&&q.x<=W&&q.y>=0&&q.y<=H&&under(q)}).map(function(q){return q.id+'@'+under(q)}),
    playing:document.documentElement.classList.contains('wm-playing'),
    landing:!!w.landing,pos:u.filter(inn).map(function(q){return [q.id,Math.round(q.x),Math.round(q.y)]}),
    boxes:w.boxes?w.boxes().length:0,cam:w.camera?w.camera():null,quiet:w.quiet?w.quiet().mul:1}}'''


def bar_km(text):
    """The scale bar's reading in km ('2 km' -> 2, '500 m' -> 0.5)."""
    s = text.replace('about', '').strip().split()
    if len(s) < 2: return None
    v = float(s[0]); return v / 1000 if s[1] == 'm' else v


def steps_apart(a, b):
    if a is None or b is None: return 99
    ia = min(range(len(STEPS_KM)), key=lambda i: abs(math.log(STEPS_KM[i] / a)))
    ib = min(range(len(STEPS_KM)), key=lambda i: abs(math.log(STEPS_KM[i] / b)))
    return abs(ia - ib)


def dist_km(a, b):
    k = math.cos(math.radians((a[1] + b[1]) / 2))
    return math.hypot((a[0] - b[0]) * 111.32 * k, (a[1] - b[1]) * 110.57)


def place_of(battle):
    v = battle.get('view') or {}; pr = v.get('presets') or {}; bx = pr.get('field') or v.get('extent')
    return [(bx[0] + bx[2]) / 2, (bx[1] + bx[3]) / 2] if bx else None


def record(pb, limit, size, chrome, hsh=''):
    from playwright.sync_api import sync_playwright
    proxy = os.environ.get('HTTPS_PROXY') or os.environ.get('https_proxy'); errs = []; out = {}
    with sync_playwright() as pw:
        exe = chrome or next((p for p in ('/usr/bin/google-chrome', '/usr/bin/chromium', '/usr/bin/chromium-browser') if os.path.exists(p)), None)
        args = ['--use-gl=swiftshader', '--enable-unsafe-swiftshader', '--enable-webgl', '--ignore-gpu-blocklist'] + (['--proxy-server=' + proxy, '--proxy-bypass-list=127.0.0.1;localhost'] if proxy else [])
        br = pw.chromium.launch(executable_path=exe, args=args) if exe else pw.chromium.launch(args=args)
        pg = br.new_page(viewport={'width': size[0], 'height': size[1]})
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' and not NET.search(m.text) else None)
        pg.add_init_script('window.__F=[];window.__wmProbe=function(f){f.w=performance.now();window.__F.push(f);if(window.__F.length>40)window.__F.shift()}')
        pg.goto(serve() + 'playbacks/%s/index.html%s' % (pb, hsh))
        pg.wait_for_function('window.__wm&&window.__wm.mv', timeout=90000); pg.wait_for_timeout(6000)   # map.loaded() can stay false while far tiles are refused
        out['opening'] = pg.evaluate(PROBE)
        pg.click('#play'); t0 = time.time(); rows = []; idle = 0
        while time.time() - t0 < limit:
            pg.wait_for_timeout(1000)
            r = pg.evaluate(PROBE); r['s'] = round(time.time() - t0, 1); rows.append(r)
            idle = idle + 1 if not r['playing'] else 0
            if idle >= 4: break   # the clock has stopped (the end, or a stop waiting for a click): four quiet seconds
        out['rows'] = rows; br.close()
    return out, errs


def report(pb, data, a):
    battle = json.load(open(os.path.join(ROOT, 'playbacks', pb, 'battle.json'), encoding='utf-8'))
    P = battle.get('playback', {}); plan = P.get('camera'); field = place_of(battle); bad = []; notes = []
    o = data['opening']; rows = data['rows']
    print('\n== %s (%s) ==' % (pb, battle.get('title', '')))
    print('opening: bar %s, centre %.3f, %.3f, %.0f km from the field%s' % (o['bar'], o['lng'], o['lat'], dist_km([o['lng'], o['lat']], field) if field else -1,
                                                                         '' if not plan else '; plan opens at %s' % json.dumps(plan.get('keyframes', [{}])[0])[:120]))
    print('%6s %-14s %-28s %8s %16s %7s %s' % ('s', 'clock', 'title', 'bar', 'centre', 'off km', 'units on screen'))
    for r in rows:
        d = dist_km([r['lng'], r['lat']], field) if field else -1
        print('%6.1f %-14s %-28s %8s %7.3f,%7.3f %7.1f %d/%d%s' % (r['s'], r['clock'][:14], (r['title'] or r['at'])[:28], r['bar'], r['lng'], r['lat'], d, r['on'], r['drawn'],
                                                                 (' off: ' + ','.join(r['off'][:6])) if r['off'] else ''))
    # by phase (or by clock text): the bar's readings and how much of what is drawn is on the screen, once the opening ease is over
    by = {}
    for r in rows:
        if r['drawn']: by.setdefault(r['clock'], []).append(r)
    settle = a.settle
    print('\n%-16s %6s %-22s %s' % ('phase', 'secs', 'bar readings', 'share of drawn units on screen (after the first %g s)' % settle))
    for k, rs in by.items():
        bars = sorted({x['bar'] for x in rs}, key=lambda s: bar_km(s) or 0)
        late = [x for x in rs if x['s'] > settle]
        share = (sum(x['on'] for x in late) / max(1, sum(x['drawn'] for x in late))) if late else None
        if a.theatre and late:
            ts = [v for v in (theatre_share(x, a.theatre) for x in late) if v is not None]
            share = sum(ts) / len(ts) if ts else None
        print('%-16s %6d %-22s %s' % (k[:16], len(rs), ', '.join(bars), '-' if share is None else '%.0f%%' % (100 * share)))
        if share is not None and share < a.on_screen:
            if k in a.expect_off:   # R-10: a stretch where the plan follows one force and others are meant to leave the view (Morgan's L3)
                notes.append('%s, %s: only %.0f%% of the drawn units are on the screen (expected: --expect-off)' % (pb, k, 100 * share)); continue
            (bad if (plan or a.strict) else notes).append('%s, %s: only %.0f%% of the drawn units are on the screen' % (pb, k, 100 * share))
    if field:
        near = next((r for r in rows if r['drawn'] and dist_km([r['lng'], r['lat']], field) <= max(2.0, 30 * (bar_km(r['bar']) or 1))), None)
        print('first second the camera is over the field (within 30 bar-lengths of it) with units drawn: %s' % (near['s'] if near else 'never'))
        travel = [r for r in rows if r['drawn'] and dist_km([r['lng'], r['lat']], field) > 3 * max(1.0, bar_km(r['bar']) or 1)]
        if plan and any((r.get('cam') or {}).get('c') for r in rows):   # R-10: with a plan, off its own keyframe's centre (a campaign's plan moves about the region by design), once that keyframe's ease is over
            first = {}
            for r in rows:
                c = r.get('cam')
                if c: first.setdefault(c['at'], r['s'])
            travel = [r for r in rows if r['drawn'] and r.get('cam') and r['s'] - first[r['cam']['at']] > (r['cam'].get('ease') or 3) + 2
                      and dist_km([r['lng'], r['lat']], r['cam']['c']) > 3 * max(1.0, bar_km(r['bar']) or 1)]
        if travel: (bad if (plan or a.strict) else notes).append('%s: for %d s with units drawn the camera stands more than 3 bar-lengths off the field (with a plan: off the centre of its keyframe) (first at %.0f s: %.1f km off, bar %s)'
                                                                % (pb, len(travel), travel[0]['s'], dist_km([travel[0]['lng'], travel[0]['lat']], field), travel[0]['bar']))
    if plan and plan.get('keyframes'):   # SR-54: the opening is the first keyframe; each keyframe's scale within one bar step once its ease is over
        k0 = plan['keyframes'][0]
        if steps_apart(bar_km(o['bar']), k0['scale_km']) > 1: bad.append('%s: opens with the bar at %s, the plan says %g km' % (pb, o['bar'], k0['scale_km']))
        if dist_km([o['lng'], o['lat']], k0['center']) > 3 * k0['scale_km'] and not k0.get('keep'): bad.append('%s: opens %.0f km from the plan\'s first centre' % (pb, dist_km([o['lng'], o['lat']], k0['center'])))
        start = {}
        for r in rows:
            c = r.get('cam')
            if not c: continue
            start.setdefault(c['at'], r['s'])
            kf = next((k for k in plan['keyframes'] if abs(k['scale_km'] - c['km']) < 1e-9), None); ease = (kf or {}).get('ease_seconds', 3)
            if r['s'] - start[c['at']] > ease + 2 and steps_apart(bar_km(r['bar']), c['km']) > 1:
                bad.append('%s at %.0f s: the bar reads %s, the plan %g km' % (pb, r['s'], r['bar'], c['km'])); break
        print('the plan: %d keyframes; keyframes reached at %s s' % (len(plan['keyframes']), ', '.join('%.0f' % v for v in sorted(start.values()))))
    # no empty phase (E2): in every phase or leg, after the opening ease, something moves on the screen, or a box says what is happening
    for k, rs in by.items():
        late = [x for x in rs if x['s'] > settle]
        if len(late) < 3: continue
        moved = 0.0
        for a_, b_ in zip(late, late[1:]):
            A = {q[0]: q for q in a_['pos']}
            for q in b_['pos']:
                if q[0] in A: moved = max(moved, math.hypot(q[1] - A[q[0]][1], q[2] - A[q[0]][2]))
        boxed = sum(1 for x in late if x['boxes'])
        if moved < a.still_px and not boxed and P.get('style') == 'orientation':   # R-10: on an orientation a "phase" is a calendar year, and a quiet year is not an empty phase (the speed-up crosses it)
            notes.append('%s, %s: a quiet year: nothing moves on the screen and no box is shown, for %d s' % (pb, k, len(late))); continue
        if moved < a.still_px and not boxed:
            (bad if (plan or a.strict) else notes).append('%s, %s: nothing moves on the screen (at most %.0f px a second) and no box is shown, for %d s' % (pb, k, moved, len(late)))
    hid = {}
    for r in rows:
        for x in r.get('hid') or []: hid[x] = hid.get(x, 0) + 1
    if hid: print('under a box (Key, clock, scale or menus), samples: ' + ', '.join('%s %d' % kv for kv in sorted(hid.items(), key=lambda kv: -kv[1])))
    quick = [r for r in rows if (r.get('quiet') or 1) > 1.05]
    if quick: print('quiet-time speed-up: on for %d of %d samples (up to %.1f times)' % (len(quick), len(rows), max(r['quiet'] for r in quick)))
    print('played in %.0f s' % (rows[-1]['s'] if rows else 0))
    return bad, notes


def theatre_share(r, groups):
    """C-8 (6 Dec 2026, `pw2-italy-217-216`, Morgan's IT1 (a): short visits to Spain): a page with two theatres. Each --theatre names the
    tracks of one (comma-separated); every track not named is the main theatre. A sample is judged on the theatre the camera is over (the one
    with the largest share of its drawn units on the screen): the forces of the other theatre standing off the screen are meant to be."""
    cam = r.get('cam') or {}
    if cam.get('c') and dist_km([r['lng'], r['lat']], cam['c']) > 2 * (bar_km(r['bar']) or 1): return None   # mid-pan between the theatres
    on = {p[0] for p in r.get('pos', [])}; drawn = on | set(r.get('off', []))
    named = [set(g.split(',')) for g in groups]; rest = drawn - set().union(*named)
    best = 0.0
    for g in named + [rest]:
        d = drawn & g
        if d: best = max(best, len(d & on) / len(d))
    return best


def main(argv):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('playbacks', nargs='+'); ap.add_argument('--json', default=None); ap.add_argument('--limit', type=float, default=600)
    ap.add_argument('--settle', type=float, default=20, help='seconds after play is pressed before the frame is judged (the opening ease)')
    ap.add_argument('--expect-off', action='append', default=[], help='a phase or year (as the clock writes it) where the plan follows one force and the others may leave the view: reported, not failed (pw1-lilybaeum: "247 BCE", Morgan\'s L3)')
    ap.add_argument('--theatre', action='append', default=[], help='C-8: the track ids of a second theatre, comma-separated (repeatable); each sample is judged on the theatre the camera is over (pw2-italy-217-216: the four Spanish forces)')
    ap.add_argument('--on-screen', type=float, default=0.8); ap.add_argument('--strict', action='store_true'); ap.add_argument('--chrome', default=None)
    ap.add_argument('--hash', default='', help='open the page at a link (C-3: Morgan\'s view, e.g. "#at=-0220-01-01&map=rgn&view=7.97853,40.86317,5.26")')
    ap.add_argument('--size', default='1440x900'); ap.add_argument('--still-px', type=float, default=6, help='a phase where no symbol moves more than this in a second, and no box shows, is empty')
    a = ap.parse_args(argv); size = tuple(int(x) for x in a.size.split('x')); keep = {}; bad = []; notes = []
    for pb in a.playbacks:
        data, errs = record(pb, a.limit, size, a.chrome, a.hash)
        if graphics_lost(errs): print('%s: the machine\'s graphics gave out (%s): played once more' % (pb, errs[0].strip()), flush=True); data, errs = record(pb, a.limit, size, a.chrome, a.hash)   # 28 Dec 2026, as the long runs do
        keep[pb] = data
        b, n = report(pb, data, a); bad += b; notes += n
        bad += ['%s: page error %s' % (pb, e) for e in errs]
    if a.json: json.dump(keep, open(a.json, 'w'))
    if notes: print('\n'.join(['', 'REPORTED, not failed (no camera plan yet, or a quiet year, or --expect-off):'] + ['  ' + x for x in notes]))
    print('\n'.join(['', 'NOT AS SET:'] + ['  FAIL ' + x for x in bad]) if bad else '\ncamera as set')
    return 1 if bad else 0


if __name__ == '__main__': sys.exit(main(sys.argv[1:]))
