"""[A part of tests/pages/campaign.py, files only, no browser (23 Dec 2026): what Fix 11's walk asked of the files. The walk itself timed the page on the
machine's clock; what it asked of the page is in tests/pages/legs.py and tests/pages/campaign.py, on the page's own clock, and the walk is in
tests/retired/campaign_legs.py.]

  python3 tests/pages/parts/campaign_views.py

The chapter gives the campaign six views, one a leg, with 4, 4, 4, 5, 6 and 5 numbered lines, each with a source and one tie drawn on the map, at
Fix 23's settings; the campaign's own battle file has no views; the exporter refuses pace with seconds or without steady, space_seconds without
steady, run_on_seconds or fade_out_seconds without run_on, a word or dates that are not words, and a chapter's views.from that is not legs; a
place: tie with no `at` fails the battle format; no other battle file carries the options.
"""
import glob, json, os, sys

HOLD, FADE, PACE_S = 2, 0.5, 74   # Fix 23 (SC-13): the box stays 2 s after the last number and fades over 0.5 s; the marches take 74 s in all
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, os.path.join(ROOT, 'tools')); sys.path.insert(0, os.path.join(ROOT, 'pipeline'))
NUMS = [4, 4, 4, 5, 6, 5]
NEW = ('pace', 'space_seconds', 'run_on', 'run_on_seconds', 'fade_out_seconds', 'pane_events', 'word', 'dates')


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
                     ({'space_seconds': 0}, 'space_seconds of 0'), ({'pane_events': 2}, 'pane_events of 2'),
                     ({'read_first': 3}, 'read_first of 3'), ({'read_first': True}, 'read_first with no opening paragraph')):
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


def main():
    fails, notes = formats()
    for n in notes: print('    ' + n)
    for x in fails: print('FAIL ' + x)
    return 1 if fails else 0


if __name__ == '__main__':
    sys.exit(main())
