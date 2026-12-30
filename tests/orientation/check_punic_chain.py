"""The chain of the whole Punic Wars course, all three chapters (2 Dec 2026, Session 15 of claude/punic-wars-prompt.md).

  python3 tests/orientation/check_punic_chain.py                      the files only (no browser): fast
  python3 tests/orientation/check_punic_chain.py --browser --out DIR  also open every built section at the end, check the closing summary, the bridge and the
                                                                      buttons, and click Next to see where it goes (pictures into DIR, outside the repo)
  python3 tests/orientation/check_punic_chain.py --time --out DIR     also play every built section from start to end and time it, chapter by chapter
  python3 tests/orientation/check_punic_chain.py --strict             a slot that is not built is a failure too (default: reported, not failed)
  python3 tests/orientation/check_punic_chain.py --browser --boxes off   (N-2b, SR-68) open every page on &boxes=off (or short): the Next and Back links
                                                                      must carry boxes= to the page they open (Full is the desktop default, carried by nothing)

What it reads: courses/punic-wars/course.json (every slot of the three chapters, in reading order) and playbacks/<id>/battle.json.

For every built section:
  - it ends with a closing summary and a bridge ("What came next");
  - it has a Next link, and the bridge names where Next goes: the course page when the next slot is not built (then the bridge must say so), the
    next section when it is (then the bridge must not say "course page");
  - it has a way back to the section before when that is built, and that section's Next leads to it (the links agree both ways);
  - its dates do not run backwards: a section's end year is not after the next section's start year.
For every chapter: marked `gate` only if every slot is built (tools/build.py enforces the rest of the gate for a gate chapter).
A chapter's last section leads to the next chapter's first section when that is built, and to the course page when it is not.

A slot whose playback is not built yet (playback null) is a GAP: listed, not failed, unless --strict. A link that disagrees with the course is a
FAILURE. The point is that the chain is checked across the whole story as it stands, and shows exactly where it still has holes.
"""
import argparse, json, os, re, sys, time
import os, sys; sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); import fonts_ready  # noqa: E402,F401  every page opened here waits for its fonts
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
COURSE = os.path.join(ROOT, 'courses', 'punic-wars', 'course.json')
WEEKDAY = re.compile(r'\b(Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|Sunday)\b')



# 21 Dec 2026 (the check diet): since pull request 220 (19 Dec) every page opens with the text pane hidden (Morgan's rule for every view). These
# checks read the closing summary, the bridge and the links in the pane, so they open the page as a reader who keeps the text shown (the same
# setting the player remembers for that reader). The rule they check is unchanged.
KEEP_PANE = "Storage.prototype.getItem=(g=>function(k){return /\\.pane$/.test(k)?'1':g.call(this,k)})(Storage.prototype.getItem)"

def year(s):
    m = re.match(r'(-?\d{4})', s or ''); return int(m.group(1)) if m else None


def load():
    c = json.load(open(COURSE, encoding='utf-8')); sec = c['sections'][0]; own = {x['id']: x for x in sec['playbacks']}
    chapters = [(ch['id'], ch, [own[k] for k in ch['order']]) for ch in sec['chapters']]
    return c, chapters


def battle(pb): return json.load(open(os.path.join(ROOT, 'playbacks', pb, 'battle.json'), encoding='utf-8'))


def span(b):
    """(start year, end year) of a section in astronomical years: the calendar's first date (a battle's clock is a counting device), else the clock's
    start; the end is the end summary's date."""
    t = b['time']; first = (t.get('calendar') or {}).get('first')
    end = [x for x in b.get('summaries', []) if x.get('kind') == 'end']
    return year(first or t['start']), (year(end[0]['from']) if end else year(t['end']))


def static(chapters, strict):
    bad, gaps, notes = [], [], []
    slots = [(cid, ch, s) for cid, ch, ss in chapters for s in ss]
    nxt_of = {slots[i][2]['id']: (slots[i + 1][2] if i + 1 < len(slots) else None) for i in range(len(slots))}
    prv_of = {slots[i][2]['id']: (slots[i - 1][2] if i else None) for i in range(len(slots))}
    files = {}
    for cid, ch, s in slots:
        if not s.get('playback'): gaps.append('%s (%s, chapter %s): not built' % (s['id'], s['dates'], cid)); continue
        files[s['id']] = battle(s['playback'])
    for cid, ch, s in slots:
        if s['id'] not in files: continue
        b = files[s['id']]; tag = s['playback']; end = [x for x in b.get('summaries', []) if x.get('kind') == 'end']
        if not end: bad.append('%s: no end summary' % tag)
        elif not end[0].get('bridge'): bad.append('%s: the end summary has no bridge' % tag)
        nx = [x for x in b.get('links', []) if x['kind'] == 'next']; pv = [x for x in b.get('links', []) if x['kind'] == 'previous']
        n = nxt_of[s['id']]; p = prv_of[s['id']]; bridge = (end[0].get('bridge') or '') if end else ''
        if not nx: bad.append('%s: no Next link' % tag)
        else:
            go = nx[0]
            if n is None or not n.get('playback'):   # the next slot is not built (or this is the last): Next returns to the course page
                if go.get('course') != 'punic-wars': bad.append('%s: the next slot (%s) is not built, so Next should return to the course page; it goes to %s' % (tag, n['id'] if n else 'none', go.get('playback') or go.get('course')))
                if 'course page' not in bridge.lower(): bad.append('%s: Next returns to the course page, but the bridge does not say so' % tag)
                if n is not None and not n.get('playback'): notes.append('%s -> %s: provisional (Next returns to the course page until %s is built)' % (tag, n['id'], n['id']))
            else:
                if go.get('playback') != n['playback']: bad.append('%s: Next goes to %s, the next slot is %s' % (tag, go.get('playback') or go.get('course'), n['playback']))
                if 'course page' in bridge.lower(): bad.append('%s: Next goes to %s but the bridge still says "course page"' % (tag, n['playback']))
                if not any(x['kind'] == 'previous' and x.get('playback') == tag for x in files[n['id']].get('links', [])): bad.append('%s does not lead back to %s' % (n['playback'], tag))
        if p is not None and p.get('playback'):
            if not pv: bad.append('%s: no way back to %s' % (tag, p['playback']))
            elif pv[0].get('playback') != p['playback']: bad.append('%s: the way back goes to %s, the slot before is %s' % (tag, pv[0].get('playback'), p['playback']))
        elif pv: bad.append('%s: has a way back (%s) though the slot before is not built' % (tag, pv[0].get('playback')))
        if 'Next:' not in bridge and bridge: bad.append('%s: the bridge does not end by naming Next' % tag)
        if n is not None and n.get('playback'):
            e0 = span(b)[1]; s1 = span(files[n['id']])[0]
            if e0 is not None and s1 is not None and e0 > s1: bad.append('%s ends in year %d (astronomical), %s starts in %d: the dates run backwards' % (tag, e0, n['playback'], s1))
    for cid, ch, ss in chapters:
        built = [bool(s.get('playback')) for s in ss]
        if ch.get('gate') and not all(built): bad.append('chapter %s is marked gate but %d of %d slots are not built' % (cid, built.count(False), len(built)))
        if not ch.get('gate') and all(built): notes.append('chapter %s is fully built but not marked gate: mark it' % cid)
    if strict: bad += ['GAP ' + g for g in gaps]
    return bad, gaps, notes, slots, files


def browser(slots, files, out, do_time, mode='full'):
    """Open every built section at its end: the closing summary, the bridge, the buttons; click Next and see where it lands. With do_time, play each from start to end."""
    import http.server, functools, threading
    from check_page import serve, NET
    from playwright.sync_api import sync_playwright
    root = serve(); bad = []; errs = []; times = {}; proxy = os.environ.get('HTTPS_PROXY') or os.environ.get('https_proxy')
    os.makedirs(out, exist_ok=True); nxt = {slots[i][2]['id']: (slots[i + 1][2] if i + 1 < len(slots) else None) for i in range(len(slots))}
    with sync_playwright() as pw:
        exe = next((p for p in ('/usr/bin/google-chrome', '/usr/bin/chromium', '/usr/bin/chromium-browser') if os.path.exists(p)), None)
        args = ['--use-gl=swiftshader', '--enable-unsafe-swiftshader', '--enable-webgl', '--ignore-gpu-blocklist'] + (['--proxy-server=' + proxy, '--proxy-bypass-list=127.0.0.1;localhost'] if proxy else [])
        br = pw.chromium.launch(executable_path=exe, args=args) if exe else pw.chromium.launch(args=args)
        for cid, ch, s in slots:
            if s['id'] not in files: continue
            pb = s['playback']; b = files[s['id']]; tag = pb
            pg = br.new_page(viewport={'width': 1440, 'height': 900})
            pg.on('console', lambda m, n=tag: errs.append('%s: %s' % (n, m.text)) if m.type == 'error' and not NET.search(m.text) else None)
            pg.on('pageerror', lambda e, n=tag: errs.append('%s: page error %s' % (n, e)))
            pg.add_init_script(KEEP_PANE); pg.goto(root + 'playbacks/%s/index.html#boxes=%s' % (pb, mode)); pg.wait_for_function('window.__wm', timeout=90000); pg.wait_for_timeout(3000)
            pg.evaluate('__wm.begin&&__wm.begin()'); pg.evaluate("__wm.setTime(__wm.battle.time('%s'))" % b['time']['end']); pg.wait_for_timeout(3500)
            body = pg.inner_text('body'); end = [x for x in b.get('summaries', []) if x['kind'] == 'end']
            if not end or end[0]['title'] not in body: bad.append('%s: the closing summary is not in the pane at the end' % tag)
            if 'What came next' not in body: bad.append('%s: no "What came next" at the end' % tag)
            if WEEKDAY.search(body): bad.append('%s: a weekday on the page' % tag)
            go = pg.query_selector_all('.cbl.on button[data-lnk]')
            if not go: bad.append('%s: no Next button at the end' % tag)
            back = pg.query_selector_all('.cbl:not(.on) button[data-lnk]'); idx = [x[2]['id'] for x in slots]; i = idx.index(s['id'])
            if i and slots[i - 1][2].get('playback') and not back: bad.append('%s: no way back to %s' % (tag, slots[i - 1][2]['playback']))
            pg.screenshot(path=os.path.join(out, '%s-end.png' % pb))
            if go:
                n = nxt[s['id']]; want = ('playbacks/%s/' % n['playback']) if n and n.get('playback') else 'wars-and-campaigns/punic-wars/'
                try:
                    with pg.expect_navigation(timeout=60000): pg.click('.cbl.on button[data-lnk]')   # by selector: the pane redraws a few seconds after the jump, so a held handle can go stale
                    if want not in pg.url: bad.append('%s: Next lands at %s, expected …%s' % (tag, pg.url.replace(root, ''), want))
                    elif mode != 'full' and 'playbacks/' in want and ('boxes=' + mode) not in pg.url: bad.append('%s: Next did not carry boxes=%s (landed at %s)' % (tag, mode, pg.url.replace(root, '')))
                    else: print('  %-20s Next -> %s' % (tag, pg.url.replace(root, '')), flush=True)
                except Exception as e: bad.append('%s: clicking Next did not navigate (%s)' % (tag, str(e)[:80]))
            pg.close()
            if mode != 'full' and back and i and slots[i - 1][2].get('playback'):   # SR-68: Back carries the choice too
                pg = br.new_page(viewport={'width': 1440, 'height': 900}); pg.add_init_script(KEEP_PANE); pg.goto(root + 'playbacks/%s/index.html#boxes=%s' % (pb, mode)); pg.wait_for_function('window.__wm', timeout=90000); pg.wait_for_timeout(3000)
                pg.evaluate('__wm.begin&&__wm.begin()'); pg.evaluate("__wm.setTime(__wm.battle.time('%s'))" % b['time']['end']); pg.wait_for_timeout(3500)
                bk = pg.query_selector_all('.cbl:not(.on) button[data-lnk]')
                try:
                    with pg.expect_navigation(timeout=60000): pg.click('.cbl:not(.on) button[data-lnk]')
                    if ('boxes=' + mode) not in pg.url: bad.append('%s: Back did not carry boxes=%s (landed at %s)' % (tag, mode, pg.url.replace(root, '')))
                except Exception as e: bad.append('%s: clicking Back did not navigate (%s)' % (tag, str(e)[:80]))
                pg.close()
            if do_time:
                for tries in (1, 2):
                    pg = br.new_page(viewport={'width': 1440, 'height': 900}); pg.add_init_script(KEEP_PANE); pg.goto(root + 'playbacks/%s/index.html' % pb)
                    try: pg.wait_for_function('window.__wm', timeout=90000); break
                    except Exception:
                        pg.close()
                        if tries == 2: raise
                pg.wait_for_timeout(5000)
                end_t = pg.evaluate("__wm.battle.time('%s')" % b['time']['end'])
                pg.evaluate('()=>{window.__T=[];window.__wmProbe=function(f){window.__T.push(f.t)}}')
                pg.click('#play'); t0 = time.time(); last = None
                while time.time() - t0 < 900:
                    pg.wait_for_timeout(1000)
                    st = pg.evaluate('()=>[window.__T.length?window.__T[window.__T.length-1]:0,document.documentElement.classList.contains("wm-playing")]')
                    if st[0] >= end_t - 0.2 and not st[1]: break
                    if not st[1] and last is not None and st[0] == last: bad.append('%s: playing stopped before the end, at %s' % (tag, st[0])); break
                    last = st[0]
                times[pb] = (cid, round(time.time() - t0)); print('  played %-20s %4d s' % (pb, times[pb][1]), flush=True)
                pg.close()
        br.close()
    return bad, errs, times


def main(argv):
    ap = argparse.ArgumentParser(); ap.add_argument('--browser', action='store_true'); ap.add_argument('--time', action='store_true'); ap.add_argument('--strict', action='store_true'); ap.add_argument('--boxes', default='full', choices=['full', 'short', 'off'])
    ap.add_argument('--out', default=os.path.expanduser('~/punic-chain-shots')); a = ap.parse_args(argv)
    c, chapters = load(); bad, gaps, notes, slots, files = static(chapters, a.strict)
    print('The chain: %d slots in %d chapters, %d built.' % (len(slots), len(chapters), len(files)))
    for cid, ch, ss in chapters:
        print('  chapter %-8s %d slots, %d built%s' % (cid, len(ss), sum(1 for s in ss if s.get('playback')), ', gate' if ch.get('gate') else ''))
    for g in gaps: print('  GAP  ', g)
    for n in notes: print('  note ', n)
    errs = []; times = {}
    if a.browser or a.time:
        b2, errs, times = browser(slots, files, a.out, a.time, a.boxes); bad += b2
    for e in errs: print('  FAIL page error', e)
    for x in bad: print('  FAIL', x)
    if times:
        tot = 0
        for cid, ch, ss in chapters:
            mine = [(s['playback'], times[s['playback']][1]) for s in ss if s.get('playback') in times]
            if mine:
                t = sum(v for _, v in mine); tot += t
                print('  %s: %d of %d sections timed, %d s (%.1f min)' % (cid, len(mine), len(ss), t, t / 60))
                for k, v in mine: print('      %-20s %4d s' % (k, v))
        print('  all built sections: %d s (%.1f min)' % (tot, tot / 60))
        json.dump({k: v[1] for k, v in times.items()}, open(os.path.join(a.out, 'times.json'), 'w'), indent=1)
    ok = not bad and not errs
    print('The chain of the Punic Wars: %s%s' % ('all kept' if ok else '%d failed' % (len(bad) + len(errs)), '; %d slots still to build' % len(gaps) if gaps else ''))
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
