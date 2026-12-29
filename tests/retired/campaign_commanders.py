r"""[A part of tests/pages/campaign.py (21 Dec 2026, the check diet): until then tests/views/check_fix18.py. Its comparisons with "main as the fix found it"
are cut (tests/pages/data_guard.py and tests/preview/check_preview.py ask that of every branch against origin/main); its rules are kept.]

Checks for Fix 18 of the HIST 340 Greene chapter (16 Dec 2026), Morgan's notes of 16 Dec, 17:38 PT.

  python3 tests/pages/parts/campaign_commanders.py             the rows, the files and the two format checks (no browser)
  python3 tests/pages/parts/campaign_commanders.py --diff      also, for the pull request: nothing else differs from origin/main (not to be used once it is merged)
  python3 tests/pages/parts/campaign_commanders.py --browser   also the pages in headless Chrome at 1440x900, 1920x1080 and 390x844

  - Cornwallis, Charlotte to Winnsboro: one inferred, low route, not straight, by the Nation Ford road, over the Catawba once and at Land's Ford; View 2's text says so;
  - the three notes of the campaign page no longer say "straight";
  - from the chapter the campaign shows Morgan (corps) until Greene takes command on 30 Jan, then Greene (army), never both and never neither; without the chapter
    it shows Greene throughout, as before; the Cowpens clash is named on leg 1, clear of the box;
  - the lead-up's View 4: "Supply" is number 6, drawn near Salisbury and near Oliphant's Mill, clear of each other, of the box and of the forces;
  - the exporter refuses a split that names an unknown track, row or size, or an id in use; the format check takes a number at several places and at nothing else.
"""
import copy, json, os, subprocess, sys
import os, sys; sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))); import fonts_ready  # noqa: E402,F401  every page opened here waits for its fonts
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path[:0] = [HERE, os.path.join(ROOT, 'tools'), os.path.join(ROOT, 'pipeline'), os.path.join(ROOT, 'tests', 'preview')]
from campaign_routes import km, length, seg_dist, cross, rows, REV
CH = 'data/WarMapper battle data/csv/Sources and notes/'; LU = 'greene-lead-up-1780'; CA = 'greene-carolina-campaign'
LAND = [-80.87861, 34.78861]
NOW = """(function(){var v=__wm.views(),cr=__wm.mv.map.getContainer().getBoundingClientRect(),R=function(b){return [b.left-cr.left,b.top-cr.top,b.right-cr.left,b.bottom-cr.top]};
 var T=[].map.call(document.querySelectorAll('svg text'),function(t){var b=t.getBoundingClientRect();return [t.textContent,R(b),b.width]}).filter(function(x){return x[2]>0});
 return {phase:v.phase,i:v.i,marks:v.marks.map(function(q){return [q.n,q.r]}),box:v.box,T:T,hits:v.hits,u:Object.keys((window.__P||{}))}})()"""
PROBE = "window.__P={};window.__wmProbe=function(o){var u={};o.units.forEach(function(x){u[x.id]=1});window.__P=u}"


def over(a, b): return a[0] < b[2] and a[2] > b[0] and a[1] < b[3] and a[3] > b[1]


def formats(ok):
    import export_battles as EB, battlefile as BF
    W = EB.load(); keep = copy.deepcopy(W['Chapter display'])
    good = {'until': 'GC-GR-03', 'id': 'GC-MO', 'label': 'Morgan', 'echelon': 'corps'}
    def problems(v):
        for r in W['Chapter display']:
            if r['setting'] == 'playback.symbols.split': r['value'] = json.dumps(v)
        bad = [x for cid, bd, doc in EB.chapters(W, write=False) for x in bd if 'symbols.split' in x]; W['Chapter display'][:] = copy.deepcopy(keep); return bad
    ok(not problems({'GC-GR': good}), 'format: the split on record is refused')
    for name, v in (('an unknown track', {'NOPE': good}), ('an unknown row', {'GC-GR': dict(good, until='NOPE')}), ('its last row', {'GC-GR': dict(good, until='GC-GR-13')}),
                    ('an id in use', {'GC-GR': dict(good, id='GC-CW')}), ('an unknown size', {'GC-GR': dict(good, echelon='horde')}), ('no label', {'GC-GR': {'until': 'GC-GR-03', 'id': 'GC-MO'}})):
        ok(problems(v), 'format: the exporter takes a split with %s' % name)
    b = json.load(open(os.path.join(ROOT, 'playbacks', LU, 'battle.json'), encoding='utf-8'))
    def ties(t): c = copy.deepcopy(b); c['views'][3]['lines'][-1]['tie'] = t; return [x for x in BF.views_problems(c) if 'exactly one tie' in x]
    ok(not ties(['place:GLP36', 'place:GLP37']), 'format: a number at two places is refused')
    ok(ties(['place:GLP36', 'GL-GR-06']) or ties([]), 'format: a number on a place and something else, or on nothing, is taken')


def main(argv):
    bad = []; ok = lambda c, m: bad.append(m) if not c else None
    R = {r['route_id']: r for r in rows(open(os.path.join(ROOT, REV + 'Routes.csv'), 'rb').read())}; r = R['RT-GL-CW-02']
    ok(r['confidence'] == 'low' and r['route_method'] in ('road', 'relief') and r['route_basis'] and 'S270' in r['source_ids'] and 'straight line between' not in r['notes'], 'RT-GL-CW-02: not an inferred, low route with its basis')
    lu = json.load(open(os.path.join(ROOT, 'playbacks', LU, 'battle.json'), encoding='utf-8')); ca = json.load(open(os.path.join(ROOT, 'playbacks', CA, 'battle.json'), encoding='utf-8'))
    line = next(s['via'] for t in lu['tracks'] for s in t['steps'] if s['id'] == 'GL-CW-05'); near = lambda q: min(seg_dist(q, u, v) for u, v in zip(line, line[1:]))
    riv = [f['geometry']['coordinates'] for f in json.load(open(os.path.join(ROOT, 'data', 'recon', 'sc-1775.geojson')))['features'] if f['properties'].get('id') == 'SC75-RIV-CATAWBA-1'][0]
    x = [c for u, v in zip(line, line[1:]) for a, b in zip(riv, riv[1:]) for c in [cross(u, v, a, b)] if c]
    ok(len(line) > 20 and 97 < length(line) < 130 and near(LAND) < 0.2 and near([-80.889795, 35.167481]) < 1, 'Cornwallis: %.0f km, %d points; not by the Nation Ford road and Land\'s Ford' % (length(line), len(line)))
    ok(x and all(km(c, LAND) <= 3 for c in x), 'Cornwallis crosses the Catawba elsewhere than at Land\'s Ford: %s' % x)
    ok("Land's Ford on 21 Oct" in json.dumps(lu) and 'a straight line' not in lu['views'][1].get('text', ''), "View 2's text still calls his route straight")
    for t in ca['tracks']:
        for s in t['steps']:
            if s['id'] in ('GC-GR-06', 'GC-CW-08', 'GC-CW-13'): ok('straight' not in s['notes'] and 'inferred' in s['notes'], '%s: the note still says straight' % s['id'])
    L = lu['views'][3]['lines'][-1]; ok(L.get('number') == 6 and L['tie'] == ['place:GLP36', 'place:GLP37'] and 'Supply' in L['text'], 'View 4: the supply line is not number 6 at the two places')
    ok([t['id'] for t in ca['tracks']] == ['GC-GR', 'GC-CW', 'GC-WL'] and 'GC-MO' not in json.dumps(ca), 'the standard campaign page carries the split')
    formats(ok)
    if '--diff' in argv:
        show = lambda f: subprocess.run(['git', 'show', 'origin/main:' + f], cwd=ROOT, capture_output=True).stdout
        names = [q for q in subprocess.run(['git', 'diff', '--name-only', '-z', 'origin/main', '--', 'data', 'playbacks', 'chapters', 'courses', 'index.html'], cwd=ROOT, capture_output=True, text=True).stdout.split('\0') if q and 'punic_' not in q]
        N = {REV + 'Routes': (0, 1), REV + 'Positions': (0, 3), REV + 'Summaries': (0, 1), REV + 'View lines': (0, 1), REV + 'Hypotheses': (0, 1), CH + 'Chapter display': (1, 1), CH + 'Sources': (1, 0)}
        may = {k + '.csv' for k in N} | {'data/WarMapper battle data/schema/Chapter display.csv', 'chapters/hist-340-greene.json'} | {'playbacks/%s/%s' % (p, f) for p in (LU, CA) for f in ('battle.json', 'index.html')}
        ok(set(names) <= may, 'other files differ: %s' % sorted(set(names) - may)[:5])
        for k, (n, c) in N.items():
            a, z = rows(show(k + '.csv')), rows(open(os.path.join(ROOT, k + '.csv'), 'rb').read()); ch = sum(1 for u, v in zip(a, z) if u != v)
            ok(len(z) - len(a) == n and ch == c, '%s: %d new and %d changed rows, not %d and %d' % (k, len(z) - len(a), ch, n, c))
    print('format: Cornwallis %.0f km, over the Catawba %.1f km from Land\'s Ford' % (length(line), max([km(c, LAND) for c in x] or [99])))
    if '--browser' in argv:
        import check_preview_browser as CP
        from playwright.sync_api import sync_playwright
        srv, port = CP.serve(); exe = next((p for p in ('/usr/bin/google-chrome', '/usr/bin/chromium') if os.path.exists(p)), None)
        try:
            with sync_playwright() as pw:
                br = pw.chromium.launch(executable_path=exe, args=['--use-gl=swiftshader', '--enable-webgl', '--ignore-gpu-blocklist']) if exe else pw.chromium.launch()
                def open_(w, h, url):
                    pg = br.new_page(viewport={'width': w, 'height': h}); pg.add_init_script(PROBE); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
                    pg.goto('http://127.0.0.1:%d/playbacks/%s' % (port, url)); pg.wait_for_timeout(4500); return pg, errs
                for w, h in ((1440, 900), (1920, 1080), (390, 844)):
                    tag = '%dx%d' % (w, h)
                    # leg 1, then leg 2, played: who is on the map at every moment
                    pg, errs = open_(w, h, '%s/?chapter=hist-340-greene' % CA)   # a page opened at its start plays; one opened by a link to a leg shows the leg's end
                    for vw, want in ((1, [{'GC-MO'}]), (2, [{'GC-MO'}, {'GC-GR'}])):
                        seen = []; named = False
                        if vw == 2: pg.click('#vwnext'); pg.wait_for_timeout(4000)
                        for k in range(260):
                            s = pg.evaluate(NOW)
                            if s['i'] != vw - 1 or s['phase'] == 'end' and k > 8: break
                            g = set(s['u']) & {'GC-MO', 'GC-GR'}
                            if s['u'] and (not seen or seen[-1] != g): seen.append(g)
                            if vw == 1 and s['phase'] == 'play':
                                N = [q for q in s['T'] if q[0] == 'Cowpens']; named = named or bool(N)
                                if N and s['box'] and over(N[0][1], s['box']): ok(False, '%s leg 1: "Cowpens" is under the box' % tag)
                            pg.wait_for_timeout(300)
                        ok(seen == want, '%s leg %d: the Americans shown are %s, not %s' % (tag, vw, seen, want)); ok(not errs, '%s leg %d: %s' % (tag, vw, errs[:1]))
                        if vw == 1: ok(named, '%s leg 1: the clash is not named "Cowpens"' % tag)
                        if '--shots' in argv: pg.screenshot(path='/tmp/fix18_leg%d_%d.png' % (vw, w))
                    pg.close()
                    pg, errs = open_(w, h, '%s/?chapter=hist-340-greene#vw=4' % LU); pg.wait_for_timeout(24000); s = pg.evaluate(NOW); six = [m[1] for m in s['marks'] if m[0] == 6]
                    ok(s['phase'] == 'end' and len(six) == 2, '%s View 4: number 6 is drawn %d times' % (tag, len(six)))
                    for k, nm in enumerate(('Salisbury', "Oliphant's Mill")):
                        q = [t for t in s['T'] if t[0] == nm]; ok(q, '%s View 4: %s is not named' % (tag, nm))
                        if q and len(six) == 2:
                            d = min(max(abs((m[0] + m[2]) / 2 - max(q[0][1][0], min((m[0] + m[2]) / 2, q[0][1][2]))), abs((m[1] + m[3]) / 2 - (q[0][1][1] + q[0][1][3]) / 2)) for m in six); ok(d < 60, '%s View 4: no number 6 by %s (%.0f px)' % (tag, nm, d))
                    for m in six:
                        if s['box']: ok(not over(m, s['box']), '%s View 4: a number 6 is under the box' % tag)
                        for n, o in s['marks']:
                            if o != m: ok(not over([m[0] + 1, m[1] + 1, m[2] - 1, m[3] - 1], o), '%s View 4: number 6 lies on number %d' % (tag, n))
                        for q in s['hits']:
                            if not q['id'].startswith('N:'): ok(not over([m[0] + 1, m[1] + 1, m[2] - 1, m[3] - 1], q['r']), '%s View 4: number 6 lies on %s' % (tag, q['id']))
                    ok(not errs, '%s View 4: %s' % (tag, errs[:1])); pg.close()
                for vw, who in ((1, 'GC-MO'), (2, 'GC-GR'), (3, 'GC-GR'), (6, 'GC-GR')):   # a link to a leg; then the standard page at four dates
                    pg, errs = open_(1440, 900, '%s/?chapter=hist-340-greene#vw=%d' % (CA, vw)); g = set(pg.evaluate(NOW)['u']) & {'GC-MO', 'GC-GR'}; ok(g == {who} and not errs, 'a link to leg %d: the Americans shown are %s, not %s %s' % (vw, g, who, errs[:1])); pg.close()
                for day in ('1781-01-18', '1781-01-28', '1781-01-30', '1781-02-02'):
                    pg, errs = open_(1440, 900, '%s/#at=%s' % (CA, day)); u = set(pg.evaluate('Object.keys(window.__P||{})')); ok('GC-GR' in u and 'GC-MO' not in u and not errs, '%s without the chapter: %s %s' % (day, u, errs[:1])); pg.close()
                br.close()
        finally: srv.shutdown()
        print('browser: the campaign\'s legs 1 and 2 and the lead-up\'s View 4 at three sizes, links to four legs, and the standard page at four dates')
    for m in bad: print('  FAIL ' + m)
    print('check_fix18: %s' % ('pass' if not bad else 'FAIL (%d)' % len(bad))); return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
