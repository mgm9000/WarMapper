r"""[A part of tests/pages/sc_1781.py (21 Dec 2026, the check diet): until then tests/views/check_fix15b.py. Its comparisons with "main as the fix found it"
are cut (tests/pages/data_guard.py and tests/preview/check_preview.py ask that of every branch against origin/main); its rules are kept.]

Checks for Fix 15b of the HIST 340 Greene chapter (16 Dec 2026): greene-sc-1781 and greene-lead-up-1780 follow period roads.

Morgan, 16 Dec 2026, 13:32 PT: "Yes" to loading the 34 routes of greene-sc-1781, to moving Laurens's plantation and Burdell's Tavern to the south bank of the
Santee, and to the lead-up's 15 routes afterwards.

  python3 tests/pages/parts/sc_routes.py             the rows and the two battle files (no browser)
  python3 tests/pages/parts/sc_routes.py --diff      also, for the pull request: nothing else differs from origin/main (not to be used once it is merged)
  python3 tests/pages/parts/sc_routes.py --browser   also the two pages from the chapter in headless Chrome at 1440x900

  - 49 Routes rows, each `low`, land, with a method and a basis, its ends on its two steps' own points; none of two points; none over 1.45 times the straight
    line plus 8 km;
  - no move of the two pages is drawn straight but the two recorded in STRAIGHT (Cornwallis to Winnsboro follows the road since Fix 18);
  - what the sources say of the way is kept: Greene's march on Camden is 200 to 225 km ("about 130 miles", S182 p. 44) and passes the head of Lynches Creek;
    he crosses the Broad above the Tyger's mouth (S132 p. 301), the Congaree and not the Santee in July (GSE29), the Wateree at Camden in August (S182 p. 217);
    nothing after Motte's crosses the Santee, nor does Marion on his way to meet him; Lee does not cross the Congaree between Forts Motte and Granby;
  - Laurens's and Burdell's lie on the south bank, 17 and 7 miles from Eutaw Springs along the line (within half a mile), still inferred and low;
  - no march over 40 km a day but those in FAST, each with its reason;
  - no text of the two pages says these lines are straight.
"""
import datetime as dt, json, os, subprocess, sys
import os, sys; sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))); import fonts_ready  # noqa: E402,F401  every page opened here waits for its fonts
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path[:0] = [HERE, os.path.join(ROOT, 'tools'), os.path.join(ROOT, 'tests', 'preview')]
from campaign_routes import km, length, seg_dist, cross, rows, REV

PAGES = {'greene-sc-1781': ('RT-GS-', 34), 'greene-lead-up-1780': ('RT-GL-', 15)}
STRAIGHT = {('GS-ST-03', 'GS-ST-04'): 'Stewart to Wantoot: a Routes row of its own',
            ('GL-LE-02', 'GL-LE-03'): 'Leslie from the bar to Charleston: by water'}
FAST = {'RT-GS-RW-07-GS-RW-08': 'the forced march the source describes (S132 pp. 301-302)', 'RT-GL-GR-01-GL-GR-02': 'Greene riding, 21 to 22 Oct',
        'RT-GL-SA-00C-GL-SA-01': 'the rout after Camden; the 20 Aug arrival is inferred, and no view draws it', 'RT-GL-LE-03-GL-LE-04': 'Leslie, 23 to 24 Dec; no view draws it'}
EUTAW = [-80.29917, 33.40833]


def main(argv):
    bad = []; ok = lambda c, m: bad.append(m) if not c else None
    R = {r['route_id']: r for r in rows(open(os.path.join(ROOT, REV + 'Routes.csv'), 'rb').read())}
    recon = json.load(open(os.path.join(ROOT, 'data', 'recon', 'sc-1775.geojson')))
    riv = {f['properties']['id']: f['geometry']['coordinates'] for f in recon['features'] if f['properties'].get('kind') == 'stream'}
    def over(line, rid): return [x for u, v in zip(line, line[1:]) for a, b in zip(riv[rid], riv[rid][1:]) for x in [cross(u, v, a, b)] if x]
    L = {}; n = 0
    for page, (pre, want) in PAGES.items():
        b = json.load(open(os.path.join(ROOT, 'playbacks', page, 'battle.json'), encoding='utf-8')); mine = 0
        for tr in b['tracks']:
            for p, s in zip(tr['steps'], tr['steps'][1:]):
                if not s.get('via') or km(s['via'][0], s['via'][-1]) < 0.05: continue
                line = s['via']; rid = 'RT-%s-%s' % (p['id'], s['id']); r = R.get(rid)
                if (p['id'], s['id']) in STRAIGHT: continue
                ok(len(line) > 2 and s.get('via_basis') != 'straight', '%s: still a straight line' % rid)
                if r is None or not r.get('route_method'): continue                     # a traced road on record before this fix
                mine += 1; L[rid] = line; D = length(line); S = km(line[0], line[-1])
                ok(r['confidence'] == 'low' and r['kind'] == 'land' and r['playback'] == 'yes' and r['route_method'] in ('road', 'relief') and r['route_basis'].strip(), '%s: not low, land and drawn, with a method and a basis' % rid)
                at = lambda st: st['at'][0] if isinstance(st['at'][0], list) else st['at']
                ok(km(line[0], at(p)) < 0.001 and km(line[-1], at(s)) < 0.001, '%s: an end is not its step\'s own point' % rid)
                ok(D <= 1.45 * S + 8, '%s: %.0f km against %.0f straight' % (rid, D, S))
                days = max(1, (dt.date.fromisoformat(s['show'][0][:10]) - dt.date.fromisoformat(p['show'][1][:10])).days)
                ok(D / days <= 40 or rid in FAST, '%s: %.0f km in %d day(s)' % (rid, D, days))
        ok(mine == want and len([i for i in R if i.startswith(pre) and i != 'RT-GL-CW-02' and R[i].get('route_method')]) == want, '%s: %d routes of this fix, not %d' % (page, mine, want)); n += mine
        ok('a straight dashed line' not in json.dumps(b) and 'Both marches are drawn as straight' not in json.dumps(b) and 'their line is straight' not in json.dumps(b), '%s: a text still says the lines are straight' % page)
    G = lambda a, c: L.get('RT-%s-%s' % (a, c)) or [[0, 0], [0, 0]]
    g = G('GS-GR-01', 'GS-GR-02'); head = max(riv['SC75-RIV-LYNCHES'], key=lambda q: q[1])
    ok(200 <= length(g) <= 225 and min(seg_dist(head, u, v) for u, v in zip(g, g[1:])) < 0.2, "Greene's march on Camden: %.0f km, or not by the head of Lynches Creek" % length(g))
    x = over(G('GS-GR-05', 'GS-GR-06'), 'SC75-RIV-BROAD'); ok(x and all(q[1] > 34.5 for q in x), 'Ninety Six to Tim\'s Ordinary: not over the Broad above the Tyger\'s mouth')
    g = G('GS-GR-07', 'GS-GR-08'); ok(over(g, 'SC75-RIV-CONGAREE') and not over(g, 'SC75-RIV-SANTEE'), 'Orangeburg to the High Hills: not over the Congaree, or over the Santee')
    g = G('GS-GR-09', 'GS-GR-10'); x = over(g, 'SC75-RIV-WATEREE'); ok(x and all(km(q, g[0]) < 6.5 for q in x), 'the Wateree is not crossed at Camden')
    for a, c in (('GS-GR-11', 'GS-GR-11B'), ('GS-GR-11B', 'GS-GR-12'), ('GS-GR-12', 'GS-GR-13'), ('GS-GR-13', 'GS-GR-14'), ('GS-MA-06', 'GS-MA-07')): ok(not over(G(a, c), 'SC75-RIV-SANTEE'), '%s to %s crosses the Santee' % (a, c))
    g = G('GS-LE-02', 'GS-LE-03'); ok(all(km(q, g[-1]) < 3 for q in over(g, 'SC75-RIV-CONGAREE')), 'Lee crosses the Congaree between Forts Motte and Granby')
    P = {r['pos_id']: r for r in rows(open(os.path.join(ROOT, REV + 'Positions.csv'), 'rb').read())}; mi = length(G('GS-GR-12', 'GS-GR-13')) / 1.609344, (length(G('GS-GR-11B', 'GS-GR-12')) + length(G('GS-GR-12', 'GS-GR-13'))) / 1.609344
    ok(abs(mi[0] - 7) <= 0.5 and abs(mi[1] - 17) <= 0.5, 'Burdell\'s is %.1f and Laurens\'s %.1f miles from Eutaw Springs along the line (7 and 17)' % mi)
    for i in ('GS-GR-11B', 'GS-GR-12', 'GS-GR-14', 'GS-MA-07'): ok(P[i]['position_method'] == 'inferred' and P[i]['overall_confidence'] == 'low' and P[i]['coordinate_confidence'] == 'low', '%s is not inferred and low' % i)
    ok((P['GS-GR-11B']['lat'], P['GS-GR-11B']['lon']) == (P['GS-MA-07']['lat'], P['GS-MA-07']['lon']) and (P['GS-GR-12']['lat'], P['GS-GR-12']['lon']) == (P['GS-GR-14']['lat'], P['GS-GR-14']['lon']), 'one place stands at two points')
    if '--diff' in argv:
        show = lambda f: subprocess.run(['git', 'show', 'origin/main:' + f], cwd=ROOT, capture_output=True).stdout
        names = [x for x in subprocess.run(['git', 'diff', '--name-only', '-z', 'origin/main', '--', 'data', 'playbacks', 'chapters', 'courses', 'app', 'index.html'], cwd=ROOT, capture_output=True, text=True).stdout.split('\0') if x]
        may = {REV + s + '.csv' for s in ('Routes', 'Positions', 'Summaries', 'Playback settings')} | {'playbacks/%s/%s' % (p, f) for p in PAGES for f in ('battle.json', 'index.html')}
        ok(set(names) <= may, 'other files differ: %s' % sorted(set(names) - may)[:5])
        for sh, n_new, n_ch in (('Routes', 49, 0), ('Positions', 0, 4), ('Summaries', 0, 2), ('Playback settings', 0, 1)):
            a, c = rows(show(REV + sh + '.csv')), rows(open(os.path.join(ROOT, REV + sh + '.csv'), 'rb').read())
            ch = sum(1 for u, v in zip(a, c) if u != v); ok(len(c) - len(a) == n_new and ch == n_ch, '%s: %d new and %d changed rows, not %d and %d' % (sh, len(c) - len(a), ch, n_new, n_ch))
    print('format: %d routes, %.0f km; Burdell\'s %.1f and Laurens\'s %.1f miles from Eutaw Springs' % ((n, sum(length(v) for v in L.values())) + mi))
    if '--browser' in argv:
        import check_preview_browser as CP
        from playwright.sync_api import sync_playwright
        srv, port = CP.serve(); exe = next((p for p in ('/usr/bin/google-chrome', '/usr/bin/chromium') if os.path.exists(p)), None)
        try:
            with sync_playwright() as pw:
                br = pw.chromium.launch(executable_path=exe, args=['--use-gl=swiftshader', '--enable-webgl', '--ignore-gpu-blocklist']) if exe else pw.chromium.launch()
                for page, at in [('greene-sc-1781', d) for d in ('1781-04-22', '1781-05-09', '1781-05-21', '1781-06-18', '1781-07-13', '1781-07-17', '1781-08-21', '1781-09-08')] + [('greene-lead-up-1780', '1780-10-31')]:
                    pg = br.new_page(viewport={'width': 1440, 'height': 900}); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
                    pg.goto('http://127.0.0.1:%d/playbacks/%s/?chapter=hist-340-greene#at=%s' % (port, page, at)); pg.wait_for_timeout(4000)
                    ok(not errs and pg.evaluate("document.getElementById('ov').innerHTML.length>200"), '%s at %s: nothing drawn, or an error %s' % (page, at, errs[:1])); pg.close()
                br.close()
        finally: srv.shutdown()
        print('browser: the two pages opened from the chapter')
    for m in bad: print('  FAIL ' + m)
    print('check_fix15b: %s' % ('pass' if not bad else 'FAIL (%d)' % len(bad))); return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
