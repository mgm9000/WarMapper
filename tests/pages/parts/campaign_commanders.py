r"""[A part of tests/pages/campaign.py (21 Dec 2026, the check diet): until then tests/views/check_fix18.py. Its comparisons with "main as the fix found it"
are cut (tests/pages/data_guard.py and tests/preview/check_preview.py ask that of every branch against origin/main); its rules are kept. What its
browser walk asked (Morgan, then Greene; "Cowpens" named; the two numbers 6 on View 4) is in tests/pages/campaign.py and tests/pages/lead_up.py, on the page's own
clock, since 23 Dec 2026; the walk is in tests/retired/campaign_commanders.py.]

Checks for Fix 18 of the HIST 340 Greene chapter (16 Dec 2026), Morgan's notes of 16 Dec, 17:38 PT.

  python3 tests/pages/parts/campaign_commanders.py             the rows, the files and the two format checks (no browser)
  python3 tests/pages/parts/campaign_commanders.py --diff      also, for the pull request: nothing else differs from origin/main (not to be used once it is merged)

  - Cornwallis, Charlotte to Winnsboro: one inferred, low route, not straight, by the Nation Ford road, over the Catawba once and at Land's Ford; View 2's text says so;
  - the three notes of the campaign page no longer say "straight";
  - the lead-up's View 4: "Supply" is number 6, at the two places;
  - the exporter refuses a split that names an unknown track, row or size, or an id in use; the format check takes a number at several places and at nothing else.
"""
import copy, json, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path[:0] = [HERE, os.path.join(ROOT, 'tools'), os.path.join(ROOT, 'pipeline')]
from campaign_routes import km, length, seg_dist, cross, rows, REV
CH = 'data/WarMapper battle data/csv/Sources and notes/'; LU = 'greene-lead-up-1780'; CA = 'greene-carolina-campaign'
LAND = [-80.87861, 34.78861]


def formats(ok):
    import export_battles as EB, battlefile as BF
    W = EB.load(); keep = copy.deepcopy(W['Chapter display'])
    good = {'until': 'GC-GR-03', 'id': 'GC-MO', 'label': 'Morgan', 'echelon': 'brigade'}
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
    for m in bad: print('  FAIL ' + m)
    print('check_fix18: %s' % ('pass' if not bad else 'FAIL (%d)' % len(bad))); return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
