"""[A part of tests/pages/sc_1781.py, files only, no browser (23 Dec 2026): what Fix 16's walk asked of the files. The walk itself timed the page on the
machine's clock; what it asked of the page is in tests/pages/legs.py and tests/pages/sc_1781.py, on the page's own clock, and the walk is in
tests/retired/sc_legs.py.]

  python3 tests/pages/parts/sc_views.py

The chapter gives greene-sc-1781 eight views, one a leg, with 3, 3, 5, 4, 6, 2, 2 and 6 numbered lines, each with a source, none named in the box, at
Fix 23's settings; the page's own battle file has no views; Gates III and IV are the page's gates.
"""
import json, os, sys

HOLD, FADE, PACE_S = 2, 0.5, 88   # Fix 23 (SC-13): the box stays 2 s after the last number and fades over 0.5 s; the marches take 88 s in all
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, os.path.join(ROOT, 'tools')); sys.path.insert(0, os.path.join(ROOT, 'pipeline'))
NUMS = [3, 3, 5, 4, 6, 2, 2, 6]
N = len(NUMS)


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


def main():
    fails, notes = formats()
    for n in notes: print('    ' + n)
    for x in fails: print('FAIL ' + x)
    return 1 if fails else 0


if __name__ == '__main__':
    sys.exit(main())
