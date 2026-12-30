"""tests/which_checks.py picks every check a change can affect (28 Dec 2026). No browser.

  python3 tests/data/check_selector.py

  - a page's folder, for each page in turn: every piece that looks at that page runs;
  - a check script, for each one in turn: every piece that starts it, or a script that uses it, runs; and the page it belongs to, in every group;
  - the player, the tools, the workflow, the shared code, and any file it does not know: everything runs;
  - the checks of the files run whatever changed; documentation alone runs nothing else;
  - no file in the repository makes it stop; what it leaves out has a reason and is not among what it runs.
"""
import os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, 'tests'))
import pieces as PC
import which_checks as W

P = PC.pieces(); FILES = {k for k, p in P.items() if p.group == 'files'}; DAY = {k for k, p in P.items() if p.group not in PC.NIGHT}; FRAMES = {k for k, p in P.items() if p.looks_at == {'app'}}
ALL = DAY - FRAMES
at = lambda *w: {k for k in ALL if P[k].looks_at & set(w)}
named = lambda *w: {k for k in ALL if any(x in k for x in w)}
CASES = [   # the changed files, and what must run beside the checks of the files: exactly this
    ('documentation', ['docs/testing.md', 'docs/rules/SR-01.md', 'README.md'], set()),
    ('a retired check', ['tests/retired/sc_legs.py'], set()),
    ('an exception to the byte-for-byte comparison', ['tests/preview/check_preview.py', 'tests/pages/data_guard.py'], set()),
    ('a dated pipeline script', ['pipeline/some_fix_2027_01_01.py'], set()),
    ('a change file', ['pipeline/changes/2027-01-01-some-fix.csv'], set()),
    ('one page', ['playbacks/zama/battle.json', 'playbacks/zama/index.html'], at('zama')),
    ('one page and its note', ['playbacks/zama/battle.json', 'docs/x.md'], at('zama')),
    ('two pages', ['playbacks/zama/battle.json', 'playbacks/ypres/index.html'], at('zama', 'ypres')),
    ('battle data and the page built from it', ['data/WarMapper battle data/csv/Punic Wars/Positions.csv', 'playbacks/zama/battle.json'], at('zama')),
    ('a shared setting and the page built from it', ['data/WarMapper battle data/csv/Sources and notes/Playback presets.csv', 'playbacks/zama/battle.json'], at('zama', 'made-up')),
    ('the lead-up\'s own questions', ['tests/pages/own/greene_lead_up_1780.py'], at('greene-lead-up-1780')),
    ('a chapter\'s own questions', ['tests/pages/own/trenton_campaign.py'], named('check_table.py: trenton-campaign')), ('a chapter\'s table', ['tests/pages/tables/chapters/greene-southern-campaign.csv'], named('check_table.py: greene-southern-campaign')),
    ('a table of no chapter', ['tests/pages/tables/chapters/nowhere.csv'], ALL), ('one kind of table', ['tests/pages/table_views.py'], named('pages/check_table.py')),
    ('a part of it', ['tests/pages/parts/lead_up_borders.py'], at('greene-lead-up-1780')),
    ('a page\'s check table', ['tests/pages/tables/cowpens.csv'], at('cowpens')), ('two tables', ['tests/pages/tables/cowpens.csv', 'tests/pages/tables/guilford-courthouse.csv'], at('cowpens', 'guilford-courthouse')),
    ('a table of no page', ['tests/pages/tables/nowhere.csv'], ALL), ('what reads the tables', ['tests/pages/check_table.py'], named('pages/check_table.py')),
    ("Gettysburg's own checks", ['tests/pages/own/gettysburg.py'], at('gettysburg')),
    ('the event buttons', ['tests/pages/event_buttons.py'], named('pages/check_table.py')),
    ('what is asked of every page', ['tests/pages/standard.py'], named('pages/standard.py')),
    ('the camera\'s judge', ['tests/orientation/pulse_check.py'], named('play_pages.py')),
    ("the forces' judge", ['tests/orientation/check_punic_lifecycle.py'], named('play_pages.py')),
    ('a Punic chapter\'s check', ['tests/orientation/check_punic_ch2.py'], named('check_punic_ch2.py')),
    ('the pages in views', ['chapters/trenton-campaign.json'], at('course', *PC.TRENTON)),
    ('the main page', ['index.html'], at('course')),
    ('a relief', ['assets/relief/zama-202-z9.avif'], at('zama')),
    ('a reconstruction', ['data/recon/gettysburg-1863.geojson'], at('gettysburg')),
    ('the player', ['app/player.js'], ALL | FRAMES), ('its style', ['app/core.css', 'docs/x.md'], ALL | FRAMES),
    ('the builder', ['tools/build.py'], ALL), ('the workflow', ['.github/workflows/full-checks.yml'], ALL), ('the runner', ['tests/run_full.py'], ALL), ('what the page checks share', ['tests/pages/common.py'], ALL),
    ('the code the exporter makes a battle file with', ['pipeline/battlefile.py'], ALL),
    ('the catalog, with nothing to compare it with', ['catalog.json'], ALL), ('the list of pages', ['docs/page-index.md'], set()), ('a file nobody knows', ['something/new.txt'], ALL), ('a page folder nobody knows', ['playbacks/new-page/battle.json'], ALL), ('a check nobody starts', ['tests/orientation/check_new_thing.py'], ALL),
    ('a check taken away', ['tests/orientation/check_gone.py'], ALL), ('an unknown picture', ['assets/new.png'], ALL), ('one page and a file nobody knows', ['playbacks/zama/battle.json', 'x'], ALL),
]


def main():
    bad = []
    def ask(name, files, want, exact=True):
        run, out, T = W.select(files, None, P); got = set(run); want = want | FILES
        if want - got: bad.append('%s: not run: %s' % (name, sorted(want - got)[:6]))
        if exact and got - want: bad.append('%s: run for nothing: %s' % (name, sorted(got - want)[:6]))
        if got & set(out) or got | set(out) != set(P): bad.append('%s: %d pieces are run and left out, %d are neither' % (name, len(got & set(out)), len(set(P) - got - set(out))))
        if not all(out.values()): bad.append('%s: something is left out with no reason' % name)
    for c in CASES: ask(*c)
    for p in PC.pages(): ask('the page ' + p, ['playbacks/%s/battle.json' % p], at(p))
    R = {k: W.reach(W.scripts(P[k])) for k in ALL}; scripts = sorted({f for r in R.values() for f in r if f.startswith('tests/') and f.endswith('.py')})
    for f in scripts: ask(f, [f], {k for k in ALL if f in R[k]}, exact=False)
    # the page tables: a page's own line sends that page, a line of the file's own nobody, a page nobody knows everything
    import json
    old = json.load(open(os.path.join(ROOT, W.PAGE_TABLES), encoding='utf-8')); dump = json.dumps
    for name, new, want in (('a line of cowpens', dict(old, cowpens={}), {'cowpens'}), ('a new page\'s line', dict(old, zama={'dragoons': []}), {'zama'}), ('the words at the top', dict(old, _='x'), set()), ('a page nobody knows', dict(old, nowhere={}), None)):
        got = W.page_changes(dump(old), dump(new))
        if got != want: bad.append('the page tables, %s: %s, not %s' % (name, got, want))
    # the catalog of pages: a status that changed, a page that came or went sends that page; a title sends nobody (the page's own folder changes with it)
    cat = json.load(open(os.path.join(ROOT, W.CATALOG), encoding='utf-8')); P0 = cat['pages']; zama = next(p for p in P0 if p['id'] == 'zama'); rest = [p for p in P0 if p is not zama]
    for name, new, want in (('a status', dict(cat, pages=rest + [dict(zama, status='draft')]), {'zama'}), ('a title', dict(cat, pages=rest + [dict(zama, title='x')]), set()), ('a page gone', dict(cat, pages=rest), {'zama'}),
                            ('a new page', dict(cat, pages=P0 + [dict(zama, id='new')]), {'new'}), ('no pages', {}, None),
                            ('a page moved within its chapter', dict(cat, pages=rest + [dict(zama, chapter=dict(zama['chapter'], position=1))]), {'zama'})):
        got = W.catalog_changes(dump(cat), dump(new))
        if got != want: bad.append('the catalog, %s: %s, not %s' % (name, got, want))
    every = [f for f in subprocess.run(['git', 'ls-files', '-z'], cwd=ROOT, capture_output=True, text=True).stdout.split('\0') if f]; unknown = []
    for f in every:
        t = W.touch(f)
        if t.all and 'does not know' in t.why: unknown.append(f)
    for b in bad: print('  FAIL ' + b)
    print('the selector: %s' % ('%d changes, %d pages and %d scripts sent to the right checks; of %d files in the repository, %d are of no kind it knows and run everything%s' % (
        len(CASES), len(PC.pages()), len(scripts), len(every), len(unknown), ': ' + ', '.join(unknown[:8]) if unknown else '') if not bad else '%d failure(s)' % len(bad)))
    return 1 if bad else 0


if __name__ == '__main__': sys.exit(main())
