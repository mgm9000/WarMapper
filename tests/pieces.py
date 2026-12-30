"""Every check of the full tier, one line a piece: what it runs, which group it is in, what it looks at, and about how long it takes (28 Dec 2026).

A piece is the least a machine on GitHub is given: one command. tests/which_checks.py picks the pieces a change can affect and deals them out to machines;
tests/run_full.py runs them; tests/data/check_full_tier.py fails if a page, a part or a check file is in no piece.

  python3 tests/pieces.py          the list

`looks_at` holds page names, and these words for what is no page:
  course    the main page, the course pages, the chapters' start pages
  chapter x the chapter x as a whole: its own table or its own questions
  made-up   the test pages built from made-up rows through the real exporter
  med       the Mediterranean base map's own preview
  app       only a change to the shared player asks for it (the frames against main)
"""
import collections, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); PY = 'python3'
sys.path.append(HERE)

import catalog_pages as CAT
TRENTON = CAT.chapter('trenton-campaign')
# the tables whose full check is cut into pieces, being long (check_table.py <table> --piece <name>); every other table is one piece. tests/data/check_full_tier.py holds this to the checks' own list
CUT = {'greene-lead-up-1780': ['1440x900', '1920x1080', '1280x720', 'walks', 'lead_up_clock_names', 'lead_up_borders', 'lead_up_borders_1780', 'lead_up_sc_name', 'lead_up_view4', 'lead_up_md_de'],
       'greene-southern-campaign': ['course page and length', 'walk', 'symbols', 'scorecards'], 'trenton-campaign': ['course page and length', 'walk']}
SEA = ['mylae', 'ecnomus', 'aegates']
LAND = ['trebia', 'trasimene', 'cannae', 'metaurus', 'zama']
LINES = ['gettysburg', 'trenton', 'ypres', 'manila', 'cowpens', 'guilford-courthouse'] + SEA + LAND + ['carthage-siege']   # the battles drawn with lines (side_check.py)

Piece = collections.namedtuple('Piece', 'group name cmd looks_at')
NIGHT = {'reports'}         # asked at night and by hand, not on a pull request (Morgan, 28 Dec 2026)
REPORT_ONLY = {'reports'}   # says what it measured, and fails nothing

# Seconds a piece took on GitHub's machines (28 Dec 2026). A piece not in the list counts as UNMEASURED[its group], a long one, so that a new page is dealt out by itself.
SECONDS = json.load(open(os.path.join(HERE, 'pieces_seconds.json'), encoding='utf-8'))
UNMEASURED = {'files': 20, 'standard': 200, 'lead-up': 700, 'chapter': 400, 'frames': 60, 'orientation': 200, 'play': 700, 'punic': 200, 'reports': 700}


def pages():
    """every page with a map: the folders with a battle file, but the retired ones, which are a pointer"""
    sys.path.insert(0, os.path.join(ROOT, 'tools'))
    from build import RETIRED
    return [p for p in folders() if p not in RETIRED]


def folders():
    d = os.path.join(ROOT, 'playbacks')
    return sorted(p for p in os.listdir(d) if os.path.exists(os.path.join(d, p, 'battle.json')) and not p.startswith('zz-'))   # zz-: what a check builds and takes away


is_punic = CAT.is_punic


def tables(*folder):
    """the pages whose checks stand in a table (tests/pages/tables/<page>.csv); tables('chapters'): the chapters"""
    return sorted(f[:-4] for f in os.listdir(os.path.join(HERE, 'pages', 'tables', *folder)) if f.endswith('.csv'))


def in_views(p): return bool(json.load(open(os.path.join(ROOT, 'playbacks', p, 'battle.json'), encoding='utf-8')).get('views'))


def pieces():
    P = collections.OrderedDict(); every = pages(); punic = [p for p in every if is_punic(p)]

    def add(group, name, cmd, *looks_at):
        assert (group, name) not in P, name
        P['%s | %s' % (group, name)] = Piece(group, name, cmd if isinstance(cmd, list) else [PY] + cmd.split(), set(looks_at))
    T = 'tests/'; O = 'tests/orientation/'
    # files: always, on every run
    for name, cmd in (('export_battles.py --check', 'tools/export_battles.py --check'), ('consistency_check.py', 'tools/consistency_check.py --against origin/main'),
                      ('check_preview.py (files)', T + 'preview/check_preview.py --against origin/main'), ('data_guard.py', T + 'pages/data_guard.py'), ('pages/formats.py', T + 'pages/formats.py'),
                      ('check_data.py', T + 'data/check_data.py'), ('check_runner_reasons.py', T + 'data/check_runner_reasons.py'), ('check_full_tier.py', T + 'data/check_full_tier.py'),
                      ('check_selector.py', T + 'data/check_selector.py'), ('check_camera_judge.py', T + 'data/check_camera_judge.py'), ('check_chapter_refusal.py', T + 'data/check_chapter_refusal.py'),
                      ('check_apply_changes.py', T + 'data/check_apply_changes.py'), ('check_names_index_rules.py', O + 'check_names_index_rules.py'), ('check_punic_chain.py (files)', O + 'check_punic_chain.py'), ('make_views_demo.py', T + 'views/make_views_demo.py')):
        add('files', name, cmd)
    # standard: a page as anyone opens it
    for p in every: add('standard', 'pages/standard.py: ' + p, [PY, T + 'pages/standard.py', '--tier', 'full', '--pages', p], p)
    add('standard', 'pages/standard.py: course-pages', T + 'pages/standard.py --tier full --pages course-pages', 'course')
    add('standard', 'check_wood_marks.py', T + 'data/check_wood_marks.py', 'trenton')
    add('standard', 'check_catalog.py', T + 'data/check_catalog.py')   # looks at no page: it runs when the tools or the check itself change, and at night (29 Dec 2026). That the catalog is up to date, export_battles.py --check asks on every run
    for x, looks in (('chapter', ('sc-orientation', 'greene-carolina-campaign', 'cowpens', 'mylae')), ('views', ('made-up', 'trenton', 'greene-carolina-campaign')), ('sea', ('greene-lead-up-1780', 'greene-carolina-campaign', 'greene-sc-1781'))):
        add('standard', 'check_preview_browser.py: ' + x, T + 'preview/check_preview_browser.py --piece ' + x, *looks)
    # the chapters and their pages
    for p in tables() + tables('chapters'):   # every table is read: a page's, and a chapter's as a whole, which looks at all its pages (29 Dec 2026)
        looks = [p] if p in every else CAT.chapter(p) + ['course', 'chapter ' + p]
        for x in CUT.get(p, [None]): add('lead-up' if p == 'greene-lead-up-1780' else 'chapter', 'pages/check_table.py: ' + p + (': ' + x if x else ''), [PY, T + 'pages/check_table.py', p, '--tier', 'full'] + (['--piece', x] if x else []), *looks)
    # frames: every drawn frame against main's, when app/ changed
    for p in every: add('frames', 'pages/standard.py --frames: ' + p, [PY, T + 'pages/standard.py', '--frames', '--pages', p], 'app')
    # orientation: the made-up pages, and the Punic Wars pages opened and read
    S = '{shots}/'
    add('orientation', 'make_demo.py + check_page.py', ['sh', '-c', '%s %smake_demo.py && %s %scheck_page.py --out %sorient' % (PY, O, PY, O, S)], 'made-up')
    add('orientation', 'make_punic_demo.py + check_punic_page.py', ['sh', '-c', '%s %smake_punic_demo.py && %s %scheck_punic_page.py --out %spunic-page' % (PY, O, PY, O, S)], 'made-up')
    for p in SEA: add('orientation', 'check_punic_battles.py: ' + p, O + 'check_punic_battles.py --only %s --out %spb' % (p, S), p)
    for p in LAND: add('orientation', 'check_punic_ch2_battles.py: ' + p, O + 'check_punic_ch2_battles.py --only %s --out %spb2' % (p, S), p)
    add('orientation', 'check_punic_siege.py', O + 'check_punic_siege.py --out %ssiege' % S, 'carthage-siege')
    for k in (1, 2, 3):
        for p in CAT.chapter('punic-%d' % k): add('orientation', 'check_punic_ch%d.py: %s' % (k, p), O + 'check_punic_ch%d.py --only %s --out %sch%d' % (k, p, S, k), p)
    add('orientation', 'check_punic_chain.py --browser', O + 'check_punic_chain.py --browser --out %schain' % S, 'course', *punic)
    add('orientation', 'check_med_ancient.py', ['sh', '-c', '%s %smed_ancient_preview.py && %s %scheck_med_ancient.py --out %smed shots' % (PY, O, PY, O, S)], 'med')
    # play: every page played through at a reader's speed, once: the camera, and on the Punic pages the forces (tests/orientation/play_pages.py)
    for p in every:
        if not in_views(p): add('play', 'play_pages.py: ' + p, O + 'play_pages.py ' + p, p)
    # punic: the frames' sides, the sea battles' camera, the pace of the Carolinas campaign
    add('punic', 'pace_check.py (the Carolinas campaign)', O + 'pace_check.py', 'greene-carolina-campaign')
    for p in LINES: add('punic', 'side_check.py: ' + p, O + 'side_check.py ' + p, p)
    for p in SEA: add('punic', 'camera_check.py: ' + p, O + 'camera_check.py ' + p, p)
    # reports: what a Punic page measures (SR-65, SR-66). From 21 to 28 Dec 2026 they were started without --record, and measured nothing
    for p in punic:
        add('reports', 'box_check.py: ' + p, ['sh', '-c', '{py} {o}box_check.py --record {d} {p} && {py} {o}box_check.py --report {d} --floor 4 --clock-boxes {p}'.format(py=PY, o=O, d=S + 'boxes', p=p)], p)
        add('reports', 'pace_report.py: ' + p, ['sh', '-c', 'mkdir -p {d} && {py} {o}pace_report.py --record {d} {p} && {py} {o}pace_report.py --report {d} {p}'.format(py=PY, o=O, d=S + 'pace', p=p)], p)
    return P


def seconds(key, piece): return SECONDS.get(key, UNMEASURED[piece.group])


TOGETHER = {'punic': 'orientation', 'lead-up': 'chapter'}   # groups that share their machines, so that these come out even
SETUP, MOST = 60, 18   # seconds a machine takes to be ready; the most machines in a run (GitHub's Free plan runs 20 jobs at once)


def deal(P, aim=None):
    """the pieces dealt out to machines: [(name, [keys], seconds)], no more than MOST of them. A group's pieces go to as few machines as keep each under `aim` seconds, the longest piece first, each to
    the machine with least so far. Without `aim`: the least that needs no more than MOST machines, from a quarter of an hour up (a small run is then over soon and leaves machines for the next one, a full one takes what it must)."""
    if aim is None:
        for aim in range(900, 7200, 30):
            got = deal(P, aim)
            if len(got) <= MOST: return got
    out = []; groups = collections.OrderedDict()
    for k, p in P.items(): groups.setdefault(TOGETHER.get(p.group, p.group), []).append(k)
    for g, keys in groups.items():
        T = {k: seconds(k, P[k]) for k in keys}; n = min(len(keys), max(1, -(-sum(T.values()) // max(1, aim - SETUP))))
        while True:
            box = [[0, []] for _ in range(n)]
            for k in sorted(keys, key=lambda k: (-T[k], k)): b = min(box, key=lambda b: b[0]); b[0] += T[k]; b[1].append(k)
            if n >= len(keys) or max(b[0] for b in box) + SETUP <= aim: break
            n += 1
        g = ' and '.join(dict.fromkeys(P[k].group for k in keys))
        out += [('%s%s' % (g, ' %d of %d' % (i + 1, n) if n > 1 else ''), sorted(b[1], key=keys.index), b[0] + SETUP) for i, b in enumerate(box)]
    return out


if __name__ == '__main__':
    P = pieces()
    for k, p in P.items(): print('%-75s %5d s  %s' % (k, seconds(k, p), ', '.join(sorted(p.looks_at)) if len(p.looks_at) < 6 else '%d pages' % len(p.looks_at)))
