"""Which checks a change needs (28 Dec 2026; Morgan, that day: a pull request runs only the checks its changed files can affect).

  python3 tests/which_checks.py                      what this branch needs, against its merge base with origin/main, and why
  python3 tests/which_checks.py --files a.py b/c     the same for files named here
  python3 tests/which_checks.py --all [--night]      everything (at night, by hand); --night adds the two reports on the Punic pages
  python3 tests/which_checks.py --files-only         the checks of the files alone (each push to main)
  python3 tests/which_checks.py ... --github         and, on GitHub: the machines and what each runs (`jobs`), and the run's summary with what was left out and why

How it decides. The changed files come from git, never from another check. Each is given to the first rule below that knows it, and the rule says what it touches: pages,
check scripts, or everything. A piece (tests/pieces.py) runs if it looks at a page that was touched, or if a script that changed is one it runs or reads. **A file no rule knows runs
everything**, and so does a change to the player (app/), the tools, the workflow or the code the checks share. The checks of the files run whatever changed: they rebuild every page from
the data, hold every page nobody meant to touch to main's, byte for byte, and ask each page check's questions of the files.

What was left out is listed with its reason and is never called passed. Its own check: tests/data/check_selector.py.
"""
import ast, json, os, re, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import pieces as PC
import catalog_pages as CAT

SHARED = ('tests/run_full.py', 'tests/run_quick.py', 'tests/pieces.py', 'tests/pieces_seconds.json', 'tests/which_checks.py', 'tests/fonts_ready.py', 'tests/catalog_pages.py', 'tests/pages/common.py', 'tests/orientation/shares.py',
          'tests/orientation/check_page.py')   # check_page.py: the runner asks it whether the machine's graphics gave out
OWN = {'tests/orientation/check_punic_siege.py': ['carthage-siege']}   # a page's own check script: that page, in every group that covers it
OWN_PARTS = {'lead_up_': ['greene-lead-up-1780']}   # tests/pages/parts/, by how the name begins
CHAPTERS = CAT.chapter_files()
PAGE_TABLES = 'tests/pages/standard_pages.json'
CATALOG = 'catalog.json'


def git(*a): return subprocess.run(['git'] + list(a), cwd=ROOT, capture_output=True, text=True, check=True).stdout
def read(rel): return open(os.path.join(ROOT, rel), encoding='utf-8').read()


# ---- what a script runs and reads -------------------------------------------------------------------------------------------------------------------------------------------------
DIRS = ('tests', 'tests/pages', 'tests/pages/parts', 'tests/pages/own', 'tests/orientation', 'tests/preview', 'tests/views', 'tests/data', 'tools', 'pipeline', 'pipeline/recon')
_USES = {}


def uses(rel):
    """the repo's own files that a script names: what it imports, at any depth of the file; the parts it runs (tests/pages/parts/, through C.part); and any .py, .json, .geojson or
    .csv file that is a string of its own in it (a path or a name; not a file spoken of in a message). A name that fits two files counts for both."""
    if rel in _USES: return _USES[rel]
    out = _USES[rel] = set(); tree = ast.parse(read(rel)); names = set(); strings = set(); parts = False
    for n in ast.walk(tree):
        if isinstance(n, ast.Import): names |= {a.name.split('.')[-1] for a in n.names}
        elif isinstance(n, ast.ImportFrom) and n.module: names |= {n.module.split('.')[-1]} | {a.name for a in n.names}
        elif isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id == '__import__' and n.args and isinstance(n.args[0], ast.Constant): names.add(n.args[0].value)
        elif isinstance(n, ast.Call) and getattr(n.func, 'attr', getattr(n.func, 'id', '')) == 'part': parts = True
        elif isinstance(n, ast.Constant) and isinstance(n.value, str) and not re.search(r'\s', n.value): strings.add(n.value)
    for d in DIRS:
        for n in names | (strings if parts and d == 'tests/pages/parts' else set()):
            if re.fullmatch(r'\w+', n) and os.path.exists(os.path.join(ROOT, d, n + '.py')): out.add('%s/%s.py' % (d, n))
    for s in strings:
        if re.search(r'\.(py|json|geojson|csv)$', s): out |= {f for f in tracked_by_name().get(os.path.basename(s), ()) if f.startswith(('tests/', 'pipeline/')) or f.endswith('.py')}
    out.discard(rel); return out


_NAMES = None
def tracked_by_name():
    global _NAMES
    if _NAMES is None:
        _NAMES = {}
        for f in git('ls-files', '-z').split('\0'): _NAMES.setdefault(os.path.basename(f), []).append(f)
    return _NAMES


def reach(starts):
    """every file those scripts run or read, and what these do in turn"""
    seen = set(); todo = list(starts)
    while todo:
        f = todo.pop()
        if f in seen: continue
        seen.add(f)
        if f.endswith('.py') and os.path.exists(os.path.join(ROOT, f)): todo += uses(f)
    return seen


def scripts(piece):
    """what a piece starts: the scripts of its command; and, for a table, the page's or the chapter's own questions (tests/pages/own/), which check_table.py opens by name"""
    m = [a for a, b in zip(piece.cmd[1:], piece.cmd) if b.endswith('pages/check_table.py')]; own = ['tests/pages/own/%s.py' % x.replace('-', '_') for x in m]
    return re.findall(r'(?:tests|tools)/[\w/]+\.py', ' '.join(piece.cmd)) + [f for f in own if os.path.exists(os.path.join(ROOT, f))]


# ---- what a changed file touches --------------------------------------------------------------------------------------------------------------------------------------------------
class Touch:
    """pages: names (and the words of pieces.looks_at); all: everything; script: the pieces that run or read this file; none: the checks of the files are enough. `why` is for the reader."""
    def __init__(self, why, pages=(), all=False, script=False): self.why = why; self.pages = set(pages); self.all = all; self.script = script


def page_changes(old, new):
    """the pages whose own lines changed in standard_pages.json, or None if a line that is no page's did"""
    a, b = json.loads(old or '{}'), json.loads(new or '{}'); k = {x for x in set(a) | set(b) if a.get(x) != b.get(x)}
    k = {x for x in k if not x.startswith('_')}
    return k if k <= set(PC.pages()) else None


def catalog_changes(old, new):
    """the pages that came, went or changed status in catalog.json (all that the builder takes from it, tools/page_catalog.py lists()), or moved to another war, chapter or
    place in a chapter (which the checks take from it, tests/catalog_pages.py). The rest of it no page reads, and the checks of the files hold it to the data. None if it cannot be compared"""
    def of(p): ch = p.get('chapter') or {}; return (p['status'], p['war']['id'], ch.get('id'), ch.get('position'))
    try: a, b = [{p['id']: of(p) for p in json.loads(x)['pages']} for x in (old, new)]
    except Exception: return None
    return {p for p in set(a) | set(b) if a.get(p) != b.get(p)}


def shows(what):
    """the pages whose battle file names this (a reconstruction's id, a relief file)"""
    return [p for p in PC.folders() if '"%s"' % what in read('playbacks/%s/battle.json' % p) or '/%s"' % what in read('playbacks/%s/battle.json' % p)]


def touch(f, base=None):
    m = re.match(r'playbacks/([^/]+)/', f)
    if m: return Touch('the page itself', [m.group(1)]) if m.group(1) in PC.folders() else Touch('a page folder that is not one of the pages', all=True)
    if f.startswith('app/'): return Touch('the player every page shares', all=True)
    if f.startswith('.github/'): return Touch('how the checks are run', all=True)
    if f.startswith('tools/'): return Touch('the tools that make every page', all=True)
    if f in SHARED: return Touch('code the checks share', all=True)
    if f.startswith('docs/') or f in ('README.md', 'LICENSE', 'NOTICE.md'): return Touch('documentation: no check reads it')
    if f.startswith('tests/retired/'): return Touch('a retired check: no run starts it')
    if f == PAGE_TABLES:
        k = page_changes(git_show(base, f), read(f) if os.path.exists(os.path.join(ROOT, f)) else None) if base else None
        return Touch("standard.py's page tables: these pages' own lines", k) if k is not None else Touch("standard.py's page tables: a line that is no page's", script=True)
    if f == CATALOG:   # 29 Dec 2026
        k = catalog_changes(git_show(base, f), read(f) if os.path.exists(os.path.join(ROOT, f)) else None) if base else None
        return Touch('the catalog of pages: the pages whose status, war or chapter changed', k) if k is not None else Touch('the catalog of pages, with nothing to compare it with', all=True)
    m = re.match(r'tests/pages/own/(\w+)\.py$', f)
    if m:
        return owner(m.group(1).replace('_', '-'), 'own check script')
    m = re.match(r'tests/pages/tables/([\w-]+)\.csv$', f)   # 29 Dec 2026: one table a page (tests/pages/check_table.py)
    if m: return Touch("the page's own check table", [m.group(1)]) if m.group(1) in PC.folders() else Touch('a check table of no page', all=True)
    m = re.match(r'tests/pages/tables/chapters/([\w-]+)\.csv$', f)
    if m: return owner(m.group(1), 'own check table')
    if f in OWN: return Touch("the page's own check script", OWN[f], script=True)
    m = re.match(r'tests/pages/parts/(\w+)', f)
    if m:
        for k, p in OWN_PARTS.items():
            if m.group(1).startswith(k): return Touch("a part of the page's own check", p, script=True)
    if re.match(r'tests/(orientation/(demo|fixtures|punic-names-preview)|views/demo)', f): return Touch('a made-up test page', ['made-up'])
    if re.match(r'tests/orientation/(med-ancient-preview|proto-med)/', f): return Touch("the Mediterranean base map's preview", ['med'])
    if f.startswith('tests/') and f.endswith('.py'): return Touch('a check script', script=True)
    m = re.match(r'chapters/([\w-]+)(\.json$|/)', f)
    if m and m.group(1) in CHAPTERS: return Touch('the chapter its pages are read in', CHAPTERS[m.group(1)] + ['course'])
    if f.startswith(('courses/', 'for-students/', 'wars-and-campaigns/')) or f == 'index.html': return Touch('the main page or a course page', ['course'])
    m = re.match(r'assets/relief/([^/]+)$', f)
    if m and f != 'assets/relief/relief.json' and shows(m.group(1)): return Touch('the relief these pages open with', shows(m.group(1)))
    if f == 'assets/relief/relief.json': return Touch("the relief's own list: the files' checks read it")
    if re.match(r'assets/[\w-]+\.jpg$', f) and 'assets/' + os.path.basename(f) in read('index.html') + ''.join(read('%s/index.html' % c) for c in ('for-students/american-revolution', 'wars-and-campaigns/punic-wars')): return Touch('a picture on the main page or a course page', ['course'])
    if f.startswith('data/legacy/'): return Touch('the old workbooks: no check reads them')
    if re.match(r'data/WarMapper battle data/(schema/|csv/Sources and notes/)', f): return Touch("battle data every war shares: as a war's own; and the made-up pages, which take the shared settings", ['made-up'])
    if f.startswith('data/WarMapper battle data/csv/'): return Touch("a war's battle data: the files' checks rebuild every page from it and fail if one was not rebuilt; the pages it changed are in this list themselves")
    m = re.match(r'data/recon/([\w-]+)\.geojson$', f)
    if m: return Touch('a reconstructed map: the pages that show it', shows(m.group(1)) + (['med'] if m.group(1) == 'med-ancient' else []))
    m = re.match(r'data/base/([\w-]+)\.json$', f)
    if m and m.group(1) in PC.folders(): return Touch("the page's drawing of today's ground", [m.group(1)])
    if f.startswith('pipeline/georef/gettysburg'): return Touch("Gettysburg's own readings", ['gettysburg'])
    if f.startswith('pipeline/'):
        if f in tools_reach(): return Touch('code the tools make every page with', all=True)
        return Touch('a pipeline file: the checks that read it, if any', script=True)
    return Touch('a file this script does not know', all=True)


def owner(x, what):
    """what a page's or a chapter's own check file touches: that page in every group; or the pieces that read the chapter's own table"""
    if x in PC.folders(): return Touch("the page's " + what, [x])
    return Touch("the chapter's " + what, ['chapter ' + x]) if x in CHAPTERS else Touch('%s of no page' % what.replace('own', 'a'), all=True)


_TOOLS = None
def tools_reach():
    global _TOOLS
    if _TOOLS is None: _TOOLS = {f for f in reach(['tools/build.py', 'tools/export_battles.py']) if f.endswith('.py')}
    return _TOOLS


def git_show(rev, path):
    r = subprocess.run(['git', 'show', '%s:%s' % (rev, path)], cwd=ROOT, capture_output=True, text=True); return r.stdout if r.returncode == 0 else None


def changed(base): return [f for f in git('diff', '--name-only', '--no-renames', '-z', base, 'HEAD').split('\0') if f]   # a file moved is both its old name and its new one


def select(files, base=None, P=None, app=None):
    """(the pieces to run, {piece left out: why}, [(file, Touch)]) for a list of changed files"""
    P = P or PC.pieces(); T = [(f, touch(f, base)) for f in files]; run = {}; app = any(f.startswith('app/') for f in files) if app is None else app
    R = {k: reach(scripts(p)) for k, p in P.items()}; reached = set().union(*R.values())
    for i, (f, t) in enumerate(T):
        if t.script and not t.pages and f.startswith('tests/') and (f not in reached or not os.path.exists(os.path.join(ROOT, f))): T[i] = (f, Touch('a check script that no check runs, or one taken away', all=True))
    everything = [f for f, t in T if t.all]
    for k, p in P.items():
        if p.group in PC.NIGHT: continue
        if p.group == 'files': run[k] = 'always'; continue
        if p.looks_at == {'app'}:
            if app: run[k] = 'app/ changed'
            continue
        if everything: run[k] = 'everything: ' + everything[0]; continue
        for f, t in T:
            if p.looks_at & t.pages: run[k] = f; break
            if t.script and f in R[k]: run[k] = f; break
    out = {}
    for k, p in P.items():
        if k in run: continue
        out[k] = ('a report: it runs at night and by hand' if p.group in PC.NIGHT else 'app/ did not change, so every page draws as main draws it' if p.looks_at == {'app'}
                  else 'no changed file touches %s' % ('it' if len(p.looks_at) != 1 else {'course': 'the main page or a course page', 'made-up': 'the made-up pages', 'med': "the Mediterranean base map's preview"}.get(*p.looks_at, *p.looks_at)))
    return run, out, T


def summary(run, out, T, jobs, P, what):
    n = {}
    for k in run: n.setdefault(P[k].group, []).append(k)
    L = ['## What this run checks', '', what, '', '**Runs: %d of %d checks, on %d machines.** The longest is expected to take about %.0f minutes.' % (len(run), len(P), len(jobs), max(j[2] for j in jobs) / 60), '']
    if T:
        L += ['| Changed file | What it can affect |', '|---|---|']
        for f, t in T[:60]: L.append('| `%s` | %s%s |' % (f, t.why, ' (**everything**)' if t.all else ': ' + ', '.join(sorted(t.pages)[:6]) + (' and %d more' % (len(t.pages) - 6) if len(t.pages) > 6 else '') if t.pages else ''))
        if len(T) > 60: L.append('| and %d more | |' % (len(T) - 60))
        L.append('')
    L += ['### Left out: %d checks, **not run and not passed**' % len(out), '']
    if out:
        by = {}
        for k, why in out.items(): by.setdefault((P[k].group, why if P[k].group in ('reports', 'frames') else 'no changed file touches it'), []).append(P[k].name)
        L += ['| Group | Why | Checks |', '|---|---|---|'] + ['| %s | %s | %s |' % (g, why, short(v)) for (g, why), v in by.items()] + ['', 'All of them run on `main` every night, but the frames, which compare a branch with `main`.']
    else: L.append('Nothing.')
    return '\n'.join(L) + '\n'


def short(names):
    """['a.py: x', 'a.py: y', 'b.py'] as 'a.py: x, y; b.py'"""
    by = {}
    for n in names: a, _, b = n.partition(': '); by.setdefault(a, []).append(b)
    return '; '.join(a + (': ' + ', '.join(b) if b != [''] else '') for a, b in by.items())


def main(argv):
    P = PC.pieces(); base = None; T = []
    if '--all' in argv:
        run = {k: 'everything' for k, p in P.items() if (p.group not in PC.NIGHT or '--night' in argv) and p.looks_at != {'app'}}
        out = {k: 'this is main: there is nothing to compare its frames with' if p.looks_at == {'app'} else 'a report: only when asked for' for k, p in P.items() if k not in run}; what = 'Everything, on this copy as it stands.'
    elif '--files-only' in argv:
        run = {k: 'always' for k, p in P.items() if p.group == 'files'}; out = {k: 'runs tonight' for k in P if k not in run}; what = "A push to `main`: the checks of the files. The rest runs tonight at about 2 a.m. Pacific time."
    else:
        if '--files' in argv: files = [a for a in argv[argv.index('--files') + 1:] if not a.startswith('--')]
        else: base = argv[argv.index('--base') + 1] if '--base' in argv else git('merge-base', 'origin/main', 'HEAD').strip(); files = changed(base)
        run, out, T = select(files, base, P); what = 'A change of %d file%s%s.' % (len(files), '' if len(files) == 1 else 's', ' since main (%s)' % base[:7] if base else '')
    jobs = PC.deal({k: P[k] for k in P if k in run}) if run else []
    text = summary(run, out, T, jobs, P, what); print(text)
    for name, keys, sec in jobs: print('%-22s about %2.0f min: %s' % (name, sec / 60, short([P[k].name for k in keys])))
    if '--github' in argv:
        with open(os.environ['GITHUB_STEP_SUMMARY'], 'a', encoding='utf-8') as f: f.write(text)
        with open(os.environ['GITHUB_OUTPUT'], 'a', encoding='utf-8') as f: f.write('jobs=%s\n' % json.dumps([{'name': n, 'run': json.dumps(keys)} for n, keys, _ in jobs]))
    return 0


if __name__ == '__main__': sys.exit(main(sys.argv[1:]))
