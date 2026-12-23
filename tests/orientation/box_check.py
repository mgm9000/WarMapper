"""The info boxes on the Punic Wars playbacks (9 Dec 2026, N-2 of claude/punic-wars-map-review-round2-prompts.md).

Morgan's rules for a box: it shows from the beginning to the end of its event or movement; boxes never overlap so that text is hidden; a box
never covers a unit, a movement line or an objective; it sits on the side of what it describes; with no fight at sea it goes over idle water;
every long movement gets one; and it stays up long enough to read.

Plays each page at 1440 by 900, as a reader sees it. At every drawn frame (at most about six a second) while a box is up it keeps: every box
on the map (the lifecycle boxes and a stop's bubbles: place, words, the span of what it tells), every unit's symbol, the movement lines the
page draws (routes taken, arrows ahead, a battle's formation lines, sampled every 6 px) and the objectives (clash marks; camps and fields by
name). Then, per page:

  - overlaps: pairs of boxes up at once whose rectangles share more than 5 per cent of the smaller one, counted where it lasts 0.5 s or
    more of play in all (a box gliding past another, or two boxes riding on moving forces, can touch for a moment: listed, not counted);
  - covers: boxes over a unit's symbol (more than 15 per cent of it), over a movement line (24 px of line or more inside it), or over an
    objective's mark, counted where it lasts 1 s or more in all (a force passing under a box is listed with --detail, not counted);
  - timing: boxes that tell of something with a span (a phase's event in a battle, a clash on an orientation, a move's callout, a retreat)
    and are not up for at least 90 per cent of that span on the clock;
  - reading: boxes up for less than their words at WPS words a second, or less than FLOOR seconds;
  - long moves with no box: a move longer than KM on the ground (an orientation) or longer than a phase (a battle) during which no box
    naming its force was up.

  python3 tests/orientation/box_check.py --record DIR [pages]      play and keep the samples (DIR/<page>.json); every Punic page if none named
  python3 tests/orientation/box_check.py --report DIR [--md OUT]   the counts, from samples already kept
  options: --wps 3 --floor 3 --km 100 --clock-boxes (box lifetimes follow the clock: count their seconds as the page counts them)
           --strict (exit 1 if any page has an overlap or a covered unit)
           --boxes full|short|off (N-2b, SR-68: open the page on &boxes=...; Full is the default). With --report it reads the samples as that mode:
           Headlines reads a box in the floor alone (--floor, 4 s), so no words-a-second test; Off must show no box at any sample, and the
           report says how many it found (0 is the rule)

Headless Chrome draws 6 to 16 frames a second and the page's clock moves at most 0.1 s a frame, so durations are counted as the page counts
them (each frame's step at most 100 ms), as in pace_report.py. A full run of the twenty pages takes about an hour; run it in the background.
"""
import argparse, json, os, sys, time
import os, sys; sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); import fonts_ready  # noqa: E402,F401  every page opened here waits for its fonts
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from check_page import serve, NET

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PUNIC = ['pw1-sicily', 'mylae', 'pw1-fleets', 'ecnomus', 'pw1-africa', 'pw1-lilybaeum', 'aegates',
         'pw2-hannibal-march', 'trebia', 'trasimene', 'pw2-spain-217', 'pw2-italy-217-216', 'cannae', 'pw2-spain-and-italy', 'metaurus',
         'pw2-the-long-war', 'pw2-africa', 'zama', 'pw3-war-declared', 'carthage-siege']

PROBE = r'''window.__S=[];window.__PT=0;window.__LW=null;window.__LS=0;window.__wmProbe=function(f){var w=window.__wm;if(!w||!w.boxInfo)return;
  var now=performance.now();if(window.__LW!=null)window.__PT+=Math.min(100,now-window.__LW);window.__LW=now;
  var bx=w.boxInfo(),rec={w:now,p:window.__PT,t:f.t};
  if(bx.length&&now-window.__LS>=150){window.__LS=now;rec.b=bx;
    rec.u=f.units.filter(function(u){return u.op>0.3}).map(function(u){return [u.id,Math.round(u.x),Math.round(u.y),u.side,u.nav]});
    var P=[],ov=document.getElementById('ov'),wr=document.getElementById('mapwrap').getBoundingClientRect(),orr=ov.getBoundingClientRect(),dx=orr.left-wr.left,dy=orr.top-wr.top;
    ov.querySelectorAll('g.trail path, g.ahead path').forEach(function(p){var st=(p.getAttribute('style')||'')+(p.getAttribute('stroke')||'');if(/halo/.test(st))return;
      var g=p.closest('g'),op=+(g&&g.getAttribute('opacity')||1)*+(p.getAttribute('opacity')||1);if(op<0.15)return;var L=0;try{L=p.getTotalLength()}catch(e){return}
      for(var s=0;s<=L;s+=6){var q=p.getPointAtLength(s);P.push([Math.round(q.x+dx),Math.round(q.y+dy)])}});
    f.units.forEach(function(u){if(!u.pts||u.op<=0.3)return;for(var i=1;i<u.pts.length;i++){var a=u.pts[i-1],b=u.pts[i],d=Math.hypot(b[0]-a[0],b[1]-a[1]);for(var s=0;s<=d;s+=6){var k=d?s/d:0;P.push([Math.round(a[0]+(b[0]-a[0])*k),Math.round(a[1]+(b[1]-a[1])*k)])}}});
    rec.l=P;rec.o=w.objectives()}
  window.__S.push(rec)}'''
SAMPLE = '''(()=>{var S=window.__S;window.__S=[];return {S:S,playing:document.documentElement.classList.contains('wm-playing')}})()'''


def launch(pw):
    proxy = os.environ.get('HTTPS_PROXY') or os.environ.get('https_proxy')
    exe = next((p for p in ('/usr/bin/google-chrome', '/usr/bin/chromium', '/usr/bin/chromium-browser') if os.path.exists(p)), None)
    args = ['--use-gl=swiftshader', '--enable-unsafe-swiftshader', '--enable-webgl', '--ignore-gpu-blocklist'] + (['--proxy-server=' + proxy, '--proxy-bypass-list=127.0.0.1;localhost'] if proxy else [])
    return pw.chromium.launch(executable_path=exe, args=args) if exe else pw.chromium.launch(args=args)


def record_page(br, root, pb, limit, shots=None, mode='full'):
    errs = []
    pg = br.new_page(viewport={'width': 1440, 'height': 900})
    pg.on('pageerror', lambda e: errs.append('page error %s' % e))
    pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' and not NET.search(m.text) else None)
    pg.add_init_script(PROBE)
    pg.goto(root + 'playbacks/%s/index.html#boxes=%s' % (pb, mode)); pg.wait_for_function('window.__wm&&window.__wm.mv&&window.__wm.boxInfo', timeout=90000); pg.wait_for_timeout(5000)
    moves = pg.evaluate('__wm.moves()')
    got = pg.evaluate('__wm.boxMode&&__wm.boxMode()')
    if got != mode: errs.append('the page is on boxes=%s, not %s' % (got, mode))
    pg.evaluate('()=>{window.__S=[]}')
    pg.click('#play'); t0 = time.time(); S = []; idle = 0; shot_n = 0
    while time.time() - t0 < limit:
        pg.wait_for_timeout(250)
        s = pg.evaluate(SAMPLE); S += s['S']
        if shots and shot_n < 4:
            for r in s['S']:
                bx = [x for x in (r.get('b') or []) if x['op'] >= 0.5]
                why = ('overlap' if any(_ov(a['r'], c['r']) > 0.05 for i, a in enumerate(bx) for c in bx[i + 1:]) else
                       'unit' if any(_inter(a['r'], [u[1] - 13, u[2] - 9, u[1] + 13, u[2] + 9]) > 0.15 * 468 for a in bx for u in r.get('u') or []) else None)
                if why:
                    shot_n += 1; pg.screenshot(path=os.path.join(shots, '%s-%s-%d.png' % (pb, why, shot_n))); break
        up = any(r.get('b') for r in s['S'][-3:]) if s['S'] else False
        idle = idle + 1 if not s['playing'] and not up else 0   # the end: stopped, and no box left up to be read
        if idle >= 12: break
    took = time.time() - t0; pg.close()
    return {'page': pb, 'mode': mode, 'samples': S, 'moves': moves, 'took': took, 'errors': errs}


def _ov(a, c):
    w = min(a[2], c[2]) - max(a[0], c[0]); h = min(a[3], c[3]) - max(a[1], c[1])
    if w <= 0 or h <= 0: return 0.0
    ar = min((a[2] - a[0]) * (a[3] - a[1]), (c[2] - c[0]) * (c[3] - c[1])) or 1
    return w * h / ar


def _inter(a, c):
    w = min(a[2], c[2]) - max(a[0], c[0]); h = min(a[3], c[3]) - max(a[1], c[1])
    return w * h if w > 0 and h > 0 else 0.0


def analyse(data, wps=3.0, floor=3.0, km=100.0, clock_boxes=False, mode=None):
    mode = mode or data.get('mode') or 'full'
    if mode == 'short': wps = 1e9   # Headlines: a box is read in the floor alone
    pb = data['page']; b = json.load(open(os.path.join(ROOT, 'playbacks', pb, 'battle.json'), encoding='utf-8'))
    S = data['samples']; ORI = b['time'].get('unit') == 'day'
    ph = b['time'].get('phases') or []
    boxes = {}; pairs = {}; covers = {'unit': {}, 'line': {}, 'objective': {}}; secs = {}; prev_p = None
    for r in S:
        bx = [x for x in (r.get('b') or []) if x['op'] >= 0.5]
        for x in r.get('b') or []:
            B = boxes.setdefault(x['id'], {'kind': x['kind'], 'words': x['words'], 'span': x.get('span'), 'text': x.get('text', ''),
                                            'track': x.get('track'), 'first': None, 'last': None, 'w0': None, 'w1': None, 'p0': None, 'p1': None})
            if x['op'] < 0.5: continue
            if B['first'] is None: B['first'], B['w0'], B['p0'] = r['t'], r['w'], r['p']
            B['last'], B['w1'], B['p1'] = r['t'], r['w'], r['p']
        if 'u' not in r: continue
        dt = 0.15 if prev_p is None else min(1.0, (r['p'] - prev_p) / 1000.0); prev_p = r['p']
        for i, a in enumerate(bx):
            for c in bx[i + 1:]:
                if _ov(a['r'], c['r']) > 0.05:
                    k = tuple(sorted((a['id'], c['id']))); pairs.setdefault(k, [r['t'], 0]); pairs[k][1] += dt
            R = a['r']
            for u in r['u']:
                sym = [u[1] - 13, u[2] - 9, u[1] + 13, u[2] + 9]
                if _inter(R, sym) > 0.15 * 26 * 18: covers['unit'].setdefault(a['id'], set()).add(u[0]); secs[(a['id'], 'unit')] = secs.get((a['id'], 'unit'), 0) + dt
            n = sum(1 for q in r.get('l') or [] if R[0] + 2 < q[0] < R[2] - 2 and R[1] + 2 < q[1] < R[3] - 2)
            if n >= 4: covers['line'].setdefault(a['id'], set()).add(n); secs[(a['id'], 'line')] = secs.get((a['id'], 'line'), 0) + dt
            for o in r.get('o') or []:
                rr = o['r'] * 0.5
                if R[0] - rr < o['x'] < R[2] + rr and R[1] - rr < o['y'] < R[3] + rr: covers['objective'].setdefault(a['id'], set()).add(o['id']); secs[(a['id'], 'objective')] = secs.get((a['id'], 'objective'), 0) + dt
    # timing and reading
    late = []; short = []
    for i, B in boxes.items():
        if B['first'] is None: continue
        sec = (B['w1'] - B['w0']) / 1000.0   # a box's reading time runs on the wall clock (Date.now) in both versions
        need = max(floor, B['words'] / wps)
        if sec + 0.35 < need: short.append((i, round(sec, 1), round(need, 1), B['words']))
        sp = B['span']
        if ORI and B['kind'] == 'engagement': sp = None   # a clash on an orientation happens at one moment (its event's dates are the sources' precision)
        if sp and sp[1] - sp[0] > 1e-6:
            a, c = sp; got = max(0.0, min(c, B['last']) - max(a, B['first'])) / (c - a)
            if got < 0.9: late.append((i, round(got * 100), B['kind'], B['text'][:60]))
    # long moves with no box naming their force while they moved
    seen = {}
    for r in S:
        for x in r.get('b') or []:
            if x['op'] < 0.5: continue
            for tid in set([x.get('track')] + list(x.get('who') or [])):
                if tid: seen.setdefault(tid, []).append(r['t'])
    phase_len = None
    if ph and not ORI:
        def tm(s):
            hh, mm = s[11:13], s[14:16]; return int(hh) * 60 + int(mm)
        try: phase_len = min(tm(p['to']) - tm(p['from']) for p in ph)
        except Exception: phase_len = None
    longm = []; bare = []
    for m in data.get('moves') or []:
        is_long = (m['m'] / 1000.0 > km) if ORI else (phase_len and (m['arr'] - m['dep']) > phase_len + 1e-6)
        if not is_long: continue
        longm.append(m)
        ts = seen.get(m['track'], [])
        if not any(m['dep'] - 1e-6 <= t <= m['arr'] + (2 if ORI else 5) for t in ts): bare.append(m)
    L = (S[-1]['p'] - S[0]['p']) / 1000.0 if S else 0
    return {'page': pb, 'took': data['took'], 'len': L, 'boxes': len([B for B in boxes.values() if B['first'] is not None]),
            'pairs': pairs, 'covers': {k: sorted((b, round(secs.get((b, k), 0), 1)) for b in v) for k, v in covers.items()},
            'cover_n': {k: sum(1 for b in v if secs.get((b, k), 0) >= 1.0) for k, v in covers.items()},
            'late': late, 'short': short, 'long': len(longm), 'bare': bare, 'errors': data['errors'],
            'kinds': sorted(set(B['kind'] for B in boxes.values())), 'mode': mode, 'drawn': sum(1 for r in S if r.get('b'))}


def main(argv):
    ap = argparse.ArgumentParser(); ap.add_argument('pages', nargs='*'); ap.add_argument('--record'); ap.add_argument('--report'); ap.add_argument('--md')
    ap.add_argument('--limit', type=float, default=1500); ap.add_argument('--shots'); ap.add_argument('--wps', type=float, default=3.0)
    ap.add_argument('--floor', type=float, default=3.0); ap.add_argument('--km', type=float, default=100.0); ap.add_argument('--clock-boxes', action='store_true')
    ap.add_argument('--strict', action='store_true'); ap.add_argument('--detail', action='store_true'); ap.add_argument('--boxes', default='full', choices=['full', 'short', 'off'])
    a = ap.parse_args(argv); pages = a.pages or PUNIC
    if a.record:
        os.makedirs(a.record, exist_ok=True)
        if a.shots: os.makedirs(a.shots, exist_ok=True)
        from playwright.sync_api import sync_playwright
        root = serve()
        with sync_playwright() as pw:
            br = launch(pw)
            for pb in pages:
                d = record_page(br, root, pb, a.limit, a.shots, a.boxes)
                json.dump(d, open(os.path.join(a.record, pb + '.json'), 'w'))
                print('%-22s recorded in %4.0f s, %d samples, %d page error(s)' % (pb, d['took'], len(d['samples']), len(d['errors'])), flush=True)
            br.close()
        return 0
    if a.report:
        rows = []; worst = 0
        for pb in pages:
            f = os.path.join(a.report, pb + '.json')
            if not os.path.exists(f): continue
            r = analyse(json.load(open(f)), a.wps, a.floor, a.km, a.clock_boxes, a.boxes if '--boxes' in argv else None); rows.append(r)
            if r['mode'] == 'off': print('%-22s Off: %d sample(s) with a box drawn (the rule: 0)' % (pb, r['drawn']))
            worst += sum(1 for p in r['pairs'].values() if p[1] >= 0.5) + r['cover_n']['unit']
        out = ['| Page | Seconds | Boxes | Overlapping pairs (0.5 s or more) | Over a unit (1 s or more) | Over a line (1 s or more) | Over an objective (1 s or more) | Not up for their event | Too short to read | Long moves | Long moves with no box |',
               '|---|---|---|---|---|---|---|---|---|---|---|']
        T = [0] * 10
        for r in rows:
            v = [round(r['len']), r['boxes'], sum(1 for p in r['pairs'].values() if p[1] >= 0.5), r['cover_n']['unit'], r['cover_n']['line'], r['cover_n']['objective'], len(r['late']), len(r['short']), r['long'], len(r['bare'])]
            T = [x + y for x, y in zip(T, v)]
            out.append('| %s | %s |' % (r['page'], ' | '.join(str(x) for x in v)))
        out.append('| **All** | %s |' % ' | '.join('**%d**' % x for x in T))
        txt = '\n'.join(out); print(txt)
        if a.detail:
            for r in rows:
                print('\n## %s (kinds: %s)' % (r['page'], ', '.join(r['kinds'])))
                for k, v in r['pairs'].items(): print('  overlap: %s  /  %s (first at clock %s) for %.1f s%s' % (k[0], k[1], v[0], v[1], '' if v[1] >= 0.5 else ' (passing; not counted)'))
                for k in ('unit', 'line', 'objective'):
                    for bid, sc in r['covers'][k]: print('  over a %s: %s for %.1f s%s' % (k, bid, sc, '' if sc >= 1 else ' (passing; not counted)'))
                for x in r['late']: print('  not up for its event (%s%%): %s [%s] %s' % (x[1], x[0], x[2], x[3]))
                for x in r['short']: print('  too short: %s up %.1f s, needs %.1f s (%d words)' % x)
                for m in r['bare']: print('  long move, no box: %s %s (%.0f km, clock %.2f to %.2f)' % (m['track'], m['step'], m['m'] / 1000, m['dep'], m['arr']))
                for e in r['errors']: print('  page error: %s' % e)
        if a.md: open(a.md, 'w').write(txt + '\n')
        return 1 if a.strict and worst else 0
    ap.print_help(); return 2


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
