"""Which side of its line a unit's frame sits on, through a whole battle: report every time a frame jumps to the other side of its line.
Written 5 Dec 2026 (C-3 of claude/punic-wars-map-review-ch2-prompts.md, Morgan's TB6: "Why do the Carthaginian symbols flip sides in phase 7?").

  python3 tests/orientation/side_check.py trebia                 one battle
  python3 tests/orientation/side_check.py --all                  every battle drawn with lines (every war)
  python3 tests/orientation/side_check.py trebia --samples 400   more samples (default 240 across the battle)

A unit drawn as a line has its frame on one side of the line (layout() in app/player.js). The check moves the clock across the battle in
even steps (no play: the frame's side does not depend on the pace), reads the side each drawn line unit's frame is on (the probe's `sn`, the
unit normal it sits along, on the screen), and counts a flip when it turns by more than 120 degrees between two samples. For each flip it
says whether the unit's own row changed there (a new row: the line may have been redrawn) and whether the row says the body faced about
(`about`, SR-62), and which enemy units left or came onto the map in that step.

Exit 1 when a frame flips with no row of its own saying the body faced about (with --strict; the default only reports).
Needs playwright and a Chrome or Chromium.
"""
import argparse, json, math, os, sys
import os, sys; sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); import fonts_ready  # noqa: E402,F401  every page opened here waits for its fonts
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from check_page import serve, NET

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
LINE_BATTLES = ['gettysburg', 'trenton', 'ypres', 'manila', 'cowpens', 'guilford-courthouse', 'mylae', 'ecnomus', 'aegates', 'trebia',
                'trasimene', 'cannae', 'metaurus', 'zama', 'carthage-siege']

PROBE = '''()=>{var F=window.__F||[],f=F.length?F[F.length-1]:null;if(!f)return null;var sc=window.__wm.scene(),row={},side={};
  sc.forEach(function(o){row[o.id]=o.row});
  return {t:f.t,u:f.units.filter(function(q){return q.sn}).map(function(q){return [q.id,q.sn[0],q.sn[1],row[q.id]||'',q.about||0]}),ids:sc.filter(function(o){return o.drawn}).map(function(o){return o.id})}}'''


def sides(pb, samples, size=(1440, 900), chrome=None, rules=None):
    from playwright.sync_api import sync_playwright
    battle = json.load(open(os.path.join(ROOT, 'playbacks', pb, 'battle.json'), encoding='utf-8'))
    side_of = {tr['id']: (battle.get('units') or {}).get(tr.get('unit'), {}).get('side') if isinstance(battle.get('units'), dict) else None for tr in battle['tracks']}
    proxy = os.environ.get('HTTPS_PROXY') or os.environ.get('https_proxy'); errs = []; rows = []
    with sync_playwright() as pw:
        exe = chrome or next((p for p in ('/usr/bin/google-chrome', '/usr/bin/chromium', '/usr/bin/chromium-browser') if os.path.exists(p)), None)
        args = ['--use-gl=swiftshader', '--enable-unsafe-swiftshader', '--enable-webgl', '--ignore-gpu-blocklist'] + (['--proxy-server=' + proxy, '--proxy-bypass-list=127.0.0.1;localhost'] if proxy else [])
        br = pw.chromium.launch(executable_path=exe, args=args) if exe else pw.chromium.launch(args=args)
        pg = br.new_page(viewport={'width': size[0], 'height': size[1]})
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.add_init_script('window.__F=[];window.__wmProbe=function(f){window.__F.push(f);if(window.__F.length>8)window.__F.shift()}' + (';window.__wmRules=%s' % json.dumps(rules) if rules else ''))
        pg.goto(serve() + 'playbacks/%s/index.html' % pb)
        pg.wait_for_function('window.__wm&&window.__wm.mv', timeout=90000); pg.wait_for_timeout(3000)
        rng = pg.evaluate('(()=>{var b=__wm.battle;return [b.T0!=null?b.T0:b.t0,b.T1!=null?b.T1:b.t1]})()')
        if rng[0] is None or rng[1] is None:
            rng = pg.evaluate("(()=>{var r=document.getElementById('time');return [0,0]})()")
        pg.evaluate('__wm.begin()'); pg.evaluate('__wm.setFollow&&__wm.setFollow(false)')
        T0, T1 = rng
        for i in range(samples + 1):
            v = T0 + (T1 - T0) * i / samples
            pg.evaluate('__wm.setTime(%r)' % v); pg.wait_for_timeout(90)
            r = pg.evaluate(PROBE)
            if r: r['v'] = v; rows.append(r)
        br.close()
    return rows, errs


def flips(rows):
    out = []; prev = {}; prev_ids = set()
    for r in rows:
        ids = set(r['ids'])
        for uid, x, y, row, about in r['u']:
            if uid in prev:
                px, py, prow = prev[uid]
                if x * px + y * py < -0.5:
                    out.append({'t': r['t'], 'unit': uid, 'row': row, 'new_row': row != prow, 'about': bool(about),
                                'left': sorted(prev_ids - ids), 'came': sorted(ids - prev_ids)})
            prev[uid] = (x, y, row)
        prev_ids = ids
    return out


def main(argv):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('playbacks', nargs='*'); ap.add_argument('--all', action='store_true'); ap.add_argument('--samples', type=int, default=240)
    ap.add_argument('--rules', default=None, help='a JSON object of rules to try on the pages before their presets set them, e.g. {"frame_side": "row"}')
    ap.add_argument('--strict', action='store_true'); ap.add_argument('--chrome', default=None); ap.add_argument('--json', default=None)
    a = ap.parse_args(argv); pbs = LINE_BATTLES if a.all else a.playbacks; bad = []; keep = {}
    for pb in pbs:
        rows, errs = sides(pb, a.samples, chrome=a.chrome, rules=json.loads(a.rules) if a.rules else None)
        fl = flips(rows); keep[pb] = fl
        units = sorted({f['unit'] for f in fl})
        print('== %s: %d flips of %d units%s' % (pb, len(fl), len(units), (' (' + ', '.join(units) + ')') if units else ''))
        for f in fl:
            why = 'its row says it faced about' if f['about'] else ('at a new row of its own' if f['new_row'] else 'between its rows')
            print('   t=%-8.2f %-14s %-10s %s%s%s' % (f['t'], f['unit'], f['row'], why,
                                                  ('; left the map: ' + ', '.join(f['left'][:6])) if f['left'] else '',
                                                  ('; came on: ' + ', '.join(f['came'][:6])) if f['came'] else ''))
            if not f['about']: bad.append('%s: %s at t=%.2f' % (pb, f['unit'], f['t']))
        bad += ['%s: page error %s' % (pb, e) for e in errs if not NET.search(e)]
    if a.json: json.dump(keep, open(a.json, 'w'))
    print('\n%d flips with no row saying the body faced about' % len(bad) if bad else '\nno frame changes side unless its row says the body faced about')
    return 1 if (bad and a.strict) else 0


if __name__ == '__main__': sys.exit(main(sys.argv[1:]))
