"""The Punic Wars' unit lifecycle in a browser (4 Dec 2026, R-2 of Morgan's map review; SR-55, SR-16).

  python3 tests/orientation/check_punic_lifecycle.py                      the seven sections of Chapter 1, played from start to end
  python3 tests/orientation/check_punic_lifecycle.py --only pw1-sicily    one or more (comma-separated)
  python3 tests/orientation/check_punic_lifecycle.py --all                every built Punic playback (over two hours on GitHub)
  python3 tests/orientation/check_punic_lifecycle.py --all --part 2/4     the second of four shares of them (tests/orientation/shares.py)
  python3 tests/orientation/check_punic_lifecycle.py --boxes off          (N-2b, SR-68) open the page on &boxes=off (full, short or off)

Each page is played at its own speed, as a reader sees it, and sampled four times a second. It fails if:
  - a force drawn in one sample is gone in the next while the clock runs forward, unless a box about that force (an exit, a merge, a broken
    body) or an engagement box naming it showed in the 8 seconds before (SR-55: no force leaves the map without a reason shown);
  - a route line is still at full strength 10 seconds of play after its force stopped (SR-16: the line fades once its force stands; time
    the clock stands still while a box is read, N-2, SR-66, is not counted), unless its
    track keeps it until a set point (trail_keep, SR-61, C-2 of 5 Dec 2026).
  - where the page sets trails.gone_seconds (SR-67, N-4 of 9 Dec 2026: the Punic Wars), a route line is still drawn more than that and 3 s
    more seconds of play after its force stopped, unless its track keeps it (held time is not counted, as above: a force that stands at a
    waypoint while a box is read has not finished its march).
In Off (--boxes off) the first rule, that no force leaves the map without a box about it shown in the 8 seconds before, does not apply: Off shows
no box at all (a force that leaves fades out on its pre-N-2 timing, SR-68), and every other rule and every page error is still checked. In Full
and in Headlines the first rule holds as before.
It also reports, for each page, the most faded forces standing on screen at once (Morgan's question of crowding: R-12 proposes merges and exits
where it crowds) and how long the page took to play. Run it in the background: Chapter 1 takes about 20 minutes."""
import argparse, json, os, sys, time
import os, sys; sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); import fonts_ready  # noqa: E402,F401  every page opened here waits for its fonts
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from check_page import serve, NET, graphics_lost
from shares import share

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CH1 = ['pw1-sicily', 'mylae', 'pw1-fleets', 'ecnomus', 'pw1-africa', 'pw1-lilybaeum', 'aegates']
SAMPLE = """(()=>{const sc=__wm.scene(),tr=__wm.trails(),bx=__wm.boxes();
  return {t:__wm.link().split('&')[0].slice(4), drawn:sc.filter(s=>s.drawn&&s.c).map(s=>[s.id,s.kind]), trails:tr.map(r=>[r.id,r.step,r.op,!!r.kept]), boxes:bx,
          playing:document.documentElement.classList.contains('wm-playing')}})()"""


class Watch:
    """The judge of one page's play-through (split from play() on 28 Dec 2026, its rules unchanged, so that tests/orientation/play_pages.py can ask them of the same play-through
    as the camera's). sample(pg) looks at the page once and judges; it is called four times a second from the moment play is pressed until `ended`."""

    def __init__(self, pb, mode='full'):
        b = json.load(open(os.path.join(ROOT, 'playbacks', pb, 'battle.json'), encoding='utf-8')); self.pb = pb; self.mode = mode
        self.ends = {tr['id']: (tr.get('end') or {}).get('state', 'stays') for tr in b['tracks']}
        self.GS = float(((b.get('playback') or {}).get('trails') or {}).get('gone_seconds') or 0); self.drawn_since = {}; self.was_moving = set()   # SR-67 (N-4)
        self.t0 = time.time(); self.bad = []; self.last = None; self.seen_box = {}; self.full_since = {}; self.crowd = 0; self.prev_t = ''; self.lastw = None; self.ended = False; self.samples = 0

    def sample(self, pg):
        pb, GS, bad, seen_box, full_since, drawn_since, was_moving = self.pb, self.GS, self.bad, self.seen_box, self.full_since, self.drawn_since, self.was_moving
        s = pg.evaluate(SAMPLE); now = time.time(); self.samples += 1
        for m in s['boxes']:
            for i in (m['who'] or []) + ([m['track']] if m['track'] else []): seen_box[i] = now
        ids = {d[0] for d in s['drawn']}
        self.crowd = max(self.crowd, sum(1 for d in s['drawn'] if d[1] == 'after'))
        forward = s['t'] >= self.prev_t if not s['t'].startswith('-') else True   # BCE dates do not sort as text: the clock only runs forward here
        if self.last is not None and forward:
            for i in self.last - ids:
                if self.mode == 'off' or now - seen_box.get(i, -1e9) <= 8: continue   # Off: no box is ever shown (SR-68)
                bad.append('%s: %s vanished at %s with no box (its end state: %s)' % (pb, i, s['t'], self.ends.get(i)))
        moving = {d[0] for d in s['drawn'] if d[1] == 'moving'}
        if s['t'] == self.prev_t and self.lastw is not None:   # N-2 (SR-66): the clock held while a box is read is not play; the 10 s count waits too
            for k in full_since:
                if full_since[k] < 1e17: full_since[k] += now - self.lastw
            for k in drawn_since:
                if drawn_since[k] < 1e17: drawn_since[k] += now - self.lastw
        self.lastw = now
        was_moving |= moving
        if GS:   # SR-67 (N-4): once its force has stopped, a line is gone within gone_seconds (and 3 s for the sampling and the last frames)
            for tid, step, op, kept in s['trails']:
                k = (tid, step)
                if kept or op <= 0.05 or tid in moving or tid not in was_moving: drawn_since.pop(k, None); continue
                drawn_since.setdefault(k, now)
                if now - drawn_since[k] > GS + 3:
                    bad.append('%s: the route line of %s to %s is still drawn %.1f s after its force stopped (at %s; trails.gone_seconds %s)' % (pb, tid, step, now - drawn_since[k], s['t'], GS)); drawn_since[k] = 1e18
        for tid, step, op, kept in s['trails']:
            if kept: continue   # SR-61 (C-2): a line kept until a set point is meant to stand at full strength until then
            k = (tid, step)
            if op >= 0.99 and tid not in moving: full_since.setdefault(k, now)
            else: full_since.pop(k, None)
            if k in full_since and now - full_since[k] > 10:
                bad.append('%s: the route line of %s to %s is still at full strength %.0f s after its force stopped (at %s)' % (pb, tid, step, now - full_since[k], s['t'])); full_since[k] = 1e18
        self.last = ids; self.prev_t = s['t']
        if not s['playing'] and now - self.t0 > 3: self.ended = True
        self.took = now - self.t0
        return self.ended

    def verdict(self):
        """its failures, and that the page was not played to its end where that is so"""
        return self.bad + ([] if self.ended else ['%s: not played to its end in %.0f s (--limit): the clock stood at %s, and the rest was not judged' % (self.pb, self.took, self.prev_t)])


def play(br, root, pb, limit, mode='full'):
    pg = br.new_page(viewport={'width': 1440, 'height': 900}); errs = []
    pg.on('pageerror', lambda e: errs.append('page error %s' % e))
    pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' and not NET.search(m.text) else None)
    pg.goto(root + 'playbacks/%s/index.html#boxes=%s' % (pb, mode)); pg.wait_for_function('window.__wm', timeout=60000); pg.wait_for_timeout(2500)
    pg.click('#play'); w = Watch(pb, mode)
    while time.time() - w.t0 < limit:
        if w.sample(pg): break
        time.sleep(0.25)
    pg.close()
    return w.verdict(), errs, w.took, w.crowd


def punic(pb):
    """whether a page's folder is one of the Punic Wars', which these rules are for"""
    return pb.startswith(('pw', 'mylae', 'ecnomus', 'aegates', 'trebia', 'trasimene', 'cannae', 'metaurus', 'zama', 'carthage'))


def main(argv):
    ap = argparse.ArgumentParser(); ap.add_argument('--only'); ap.add_argument('--all', action='store_true'); ap.add_argument('--part', help='with --all: 2/4 plays the second of four shares of the pages (tests/orientation/shares.py)'); ap.add_argument('--limit', type=float, default=2400); ap.add_argument('--boxes', default='full', choices=['full', 'short', 'off'])
    a = ap.parse_args(argv)
    if a.only: pages = a.only.split(',')
    elif a.all:
        pages = sorted(d for d in os.listdir(os.path.join(ROOT, 'playbacks')) if punic(d) and not d.startswith('_') and os.path.exists(os.path.join(ROOT, 'playbacks', d, 'battle.json')))   # N-8: a folder kept only to forward an old address has no battle file
    else: pages = CH1
    if a.part: pages = share(pages, a.part, 'lifecycle')
    from playwright.sync_api import sync_playwright
    root = serve(); proxy = os.environ.get('HTTPS_PROXY') or os.environ.get('https_proxy'); bad = []; errs = []
    args = ['--use-gl=swiftshader', '--enable-unsafe-swiftshader', '--enable-webgl', '--ignore-gpu-blocklist'] + (['--proxy-server=' + proxy, '--proxy-bypass-list=127.0.0.1;localhost'] if proxy else [])
    with sync_playwright() as pw:
        exe = next((p for p in ('/usr/bin/google-chrome', '/usr/bin/chromium', '/usr/bin/chromium-browser') if os.path.exists(p)), None)
        br = pw.chromium.launch(executable_path=exe, args=args) if exe else pw.chromium.launch(args=args)
        for pb in pages:
            b, e, took, crowd = play(br, root, pb, a.limit, a.boxes)
            if graphics_lost(e): print('%-22s the machine\'s graphics gave out (%s): played once more' % (pb, e[0].strip()), flush=True); b, e, took, crowd = play(br, root, pb, a.limit, a.boxes)
            print('%-22s played in %4.0f s; at most %2d faded forces on screen at once; %d problem(s)' % (pb, took, crowd, len(b)), flush=True)
            bad += b; errs += ['%s: %s' % (pb, x) for x in e]
        br.close()
    for x in bad + errs: print('  FAIL ' + x)
    print('all kept' if not bad and not errs else '%d failure(s)' % (len(bad) + len(errs)))
    return 1 if bad or errs else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
