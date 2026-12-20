r"""Checks for Fix 21b of the HIST 340 Greene chapter (19 Dec 2026): no historian's name in a sentence on the chapter's pages.

Morgan, 19 Dec 2026 (SC-08): "put historian names in info. In general for all screen sizes don't reference the historian in the info box. Build out a
reference section in the info button." Fix 21 built the i button's References ("Sources for this page"); Fix 21b takes the names out of the sentences.

  python3 tests/views/check_fix21b.py            all checks
  python3 tests/views/check_fix21b.py --format   the same (this check needs no browser: it reads the files)

What it asserts, against main as Fix 21b found it (FIX21B_BASE):
  - files: only the pipeline script, the eleven data CSVs, the chapter file and the three preview-only pages (battle.json and index.html) changed; every other
    page, course page and file under playbacks/, courses/ and index.html is byte for byte main's (the standard pages: sc-orientation, cowpens, guilford,
    the campaign, and all the others);
  - the CSVs: same rows in the same order; only text columns (notes, basis, summaries, box lines and so on) and source_ids columns changed; no id, latitude,
    longitude, method, confidence, precision_m, date or time cell changed; no source_wording cell changed;
  - nothing that is quoted changed: in every changed cell the text between quotation marks is main's, in the same order;
  - the page files: same keys, same numbers, same booleans; only strings changed, and none of an id, method, confidence or name key;
  - no historian's name in a sentence on the chapter's five pages (chapter file and the three preview-only battle files; the standard pages are
    not edited, they are counted by the outcome note), apart from the listed exceptions (EXCEPT);
  - every name that was taken out of a sentence has its source in that page's own rows (the References list), so the name is not lost;
  - no confidence went up: no cell of a confidence column changed at all.
quote_check.py (pipeline/checks) needs the source texts, which are not in the repository, and could not be run; the quoted-text test above stands in for it.
"""
import csv, io, json, os, re, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
BASE = os.environ.get('FIX21B_BASE', '0ad4b00')   # main as Fix 21b found it (pull request 221 merged)
DATA = 'data/WarMapper battle data/csv/'
PAGES = ('greene-lead-up-1780', 'cowpens', 'greene-carolina-campaign', 'guilford-courthouse', 'greene-sc-1781')
PREVIEW = ('greene-lead-up-1780', 'greene-operational-brief', 'greene-sc-1781')
CHF = 'chapters/hist-340-greene.json'
CSVS = [DATA + 'Revolutionary War/' + n + '.csv' for n in ('Clashes', 'Control places', 'Control', 'Events', 'Playback settings', 'Positions', 'Routes', 'Summaries')] + \
       [DATA + 'Sources and notes/' + n + '.csv' for n in ('Chapter boxes', 'Chapter gates', 'Chapter plans')]
SCRIPT = 'pipeline/greene_fix21b_historian_names_20261219.py'
# a historian's surname -> the source that holds the work (Sources sheet)
NAME_SRC = {'Johnson': ('S182',), 'McCrady': ('S132',), 'Coakley': ('S148',), 'Conn': ('S148',), 'Ward': ('S92',), 'Gordon': ('S254',), 'Moring': ('S255',),
            'Boatner': ('S124',), 'Davis': ('S150',), 'Hatch': ('S138',)}
HIST = re.compile(r"\b(Johnson|McCrady|Coakley|Conn|Ward|Gordon|Moring|Boatner|Burke Davis|Davis|Hatch|Babits|Joshua Howard|Bearss|Fleming|Skinner|Moncure|Lipscomb|Saberton|Stryker|Draper|Lumpkin|Wickwire|Bellesiles|Lossing)\b")
# works the sources sheet has no row for, named only inside a Wikipedia article's own citation or an editors' note (reported in the outcome note, not failed)
SECOND = re.compile(r"\b(Buchanan|Borick|Mattern|Piecuch|Dameron|Pancake|Edgar|Gibbes|Crawford|Maurer|O'Neall|Rankin|Higginbotham|Wilson 2005)\b")
# listed exceptions: (page, text that may keep a name)
EXCEPT = [
    ('greene-sc-1781', "Johnson's spelling; McCrady writes Stuart"),   # Units GS-ST: the record of a spelling (Fix 20's test reads it)
    ('greene-lead-up-1780', "Ward 1952; Wilson 2005"),                  # Wikipedia's own citation, named so by it; no Sources row for either work
]
bad = []


def git(*a): return subprocess.run(['git'] + list(a), cwd=ROOT, capture_output=True).stdout


TEXT_COLS = {'notes', 'time_basis', 'coordinate_basis', 'other_reading', 'captured', 'basis', 'route_basis', 'text', 'verdict_why', 'value', 'source_ids', 'verdict_source_ids'}


def quotes(s):
    if s.startswith('['):   # a list of sentences held as JSON (the about-line)
        try: return [q for t in json.loads(s) for q in quotes(t)]
        except ValueError: pass
    return re.findall(r'["\u201c](.+?)["\u201d]', s)


def table(blob):
    return list(csv.reader(io.StringIO(blob.decode('utf-8-sig'), newline='')))


def files():
    changed = set(git('diff', '--name-only', BASE, '--').decode().split('\n')) - {''}
    changed |= set(git('ls-files', '--others', '--exclude-standard').decode().split('\n')) - {''}
    changed = {f for f in changed if not f.startswith('pipeline/punic_')}   # line-ending noise of a clean checkout, never staged
    allowed = set(CSVS) | {SCRIPT, CHF, 'tests/views/check_fix21b.py'} | {'playbacks/%s/%s' % (p, f) for p in PREVIEW for f in ('battle.json', 'index.html')}
    for f in sorted(changed - allowed):
        if not f.startswith(('claude/',)): bad.append('files: %s changed and Fix 21b may not change it' % f)
    return changed


def csvs():
    for f in CSVS:
        a = table(git('show', '%s:%s' % (BASE, f))); b = table(open(os.path.join(ROOT, f), 'rb').read())
        if len(a) != len(b) or a[0] != b[0]: bad.append('csv: %s: rows or header differ' % f); continue
        head = a[0]; ncell = 0
        for i, (r, s) in enumerate(zip(a, b)):
            if r == s: continue
            if len(r) != len(s): bad.append('csv: %s row %d: cell count' % (f, i)); continue
            for c, (x, y) in enumerate(zip(r, s)):
                if x == y: continue
                ncell += 1; col = head[c]; key = r[0]
                if col not in TEXT_COLS: bad.append('csv: %s %s: column %s changed' % (f, key, col))
                if f.endswith('Playback settings.csv') and key + ',' + r[1] != 'greene-sc-1781,about': bad.append('csv: %s %s: a setting other than the about-line changed' % (f, key))
                if col.endswith('source_ids') or col == 'source_ids':
                    if not set(x.replace(',', ';').split(';')) - {''} <= set(y.replace(',', ';').split(';')): bad.append('csv: %s %s: a source id was dropped' % (f, key))
                elif quotes(x) != quotes(y): bad.append('csv: %s %s %s: quoted text changed' % (f, key, col))
        print('  %s: %d cells changed' % (f.split('csv/')[1], ncell))


def strings(o, path=''):
    if isinstance(o, dict):
        for k, v in o.items(): yield from strings(v, path + '.' + str(k))
    elif isinstance(o, list):
        for i, v in enumerate(o): yield from strings(v, path + '[%d]' % i)
    else: yield path, o


def shape(a, b, path, page):
    if type(a) != type(b): bad.append('json: %s %s: type changed' % (page, path)); return
    if isinstance(a, dict):
        if list(a) != list(b): bad.append('json: %s %s: keys changed' % (page, path)); return
        for k in a: shape(a[k], b[k], path + '.' + k, page)
    elif isinstance(a, list):
        if len(a) != len(b) and not path.endswith(('source_ids', 'sources')): bad.append('json: %s %s: length changed' % (page, path)); return
        if len(a) == len(b):
            for i, (x, y) in enumerate(zip(a, b)): shape(x, y, path + '[%d]' % i, page)
    elif isinstance(a, str):
        if a != b and re.search(r'\.(id|method|confidence|kind|side|unit|place|page|t|cells?)$', path): bad.append('json: %s %s: an id, method or confidence changed' % (page, path))
        if a != b and quotes(a) != quotes(b): bad.append('json: %s %s: quoted text changed' % (page, path))
    elif a != b: bad.append('json: %s %s: %r became %r' % (page, path, a, b))


def cited(b, ch, page):
    S = set(b.get('sources', {})) | set((ch or {}).get('sources', {})); out = set()
    def walk(o):
        if isinstance(o, list): [walk(x) for x in o]
        elif isinstance(o, dict):
            for k, v in o.items():
                if k in ('sources', 'verdict_sources') and isinstance(v, list): out.update(x for x in v if isinstance(x, str))
                elif k == 'source' and isinstance(v, str): out.update(x for x in re.split(r';\s*', v) if x in S)
                else: walk(v)
    walk({k: v for k, v in b.items() if k != 'sources'})
    if ch: walk([e for e in ch['playbacks'] if e['page'] == page])
    return out


def pages():
    ch0 = json.loads(git('show', '%s:%s' % (BASE, CHF))); ch1 = json.load(open(os.path.join(ROOT, CHF), encoding='utf-8')); removed = {}; left = 0; second = set()
    for page in PREVIEW:
        a = json.loads(git('show', '%s:playbacks/%s/battle.json' % (BASE, page))); b = json.load(open(os.path.join(ROOT, 'playbacks', page, 'battle.json'), encoding='utf-8'))
        sa, sb = a.pop('sources'), b.pop('sources')
        if set(sa) - set(sb): bad.append('json: %s lost the sources %s' % (page, sorted(set(sa) - set(sb))))
        shape(a, b, '', page)
        da, db = dict(strings(a)), dict(strings(b))
        for p, s in db.items():
            if not isinstance(s, str): continue
            for m in HIST.finditer(s):
                if any(pg == page and t in s for pg, t in EXCEPT): continue
                if p.startswith('.reconstructions'): continue   # the map's own credit, a reconstruction's features: not a sentence of the chapter
                bad.append('names: %s%s still names %s: %s' % (page, p, m.group(0), s[max(0, m.start() - 50):m.end() + 50])); left += 1
            if SECOND.search(s) and not p.startswith('.reconstructions'): second.add((page, p))
        for p, s in da.items():
            if isinstance(s, str) and db.get(p) != s:
                for n in NAME_SRC:
                    if re.search(r'\b%s\b' % n, s) and not re.search(r'\b%s\b' % n, db[p]): removed.setdefault(page, set()).add(n)
        c = cited(b, ch1, page)
        for n in sorted(removed.get(page, ())):
            if not set(NAME_SRC[n]) <= c: bad.append('references: %s: %s was taken out of a sentence, and %s is not among the page\'s sources' % (page, n, NAME_SRC[n]))
    # the chapter file: its own rows (boxes, gates, plans, display)
    sa, sb = ch0.pop('sources'), ch1.pop('sources')
    if set(sa) - set(sb): bad.append('json: the chapter file lost sources')
    shape(ch0, ch1, '', 'chapter')
    for p, s in strings({k: v for k, v in ch1.items()}):
        if isinstance(s, str):
            for m in HIST.finditer(s): bad.append('names: chapter file %s still names %s: %s' % (p, m.group(0), s[:120]))
    # the chapter's other pages: unchanged (standard pages), the i button's list reads their rows
    for page in PAGES:
        if page in PREVIEW: continue
    print('  second-hand names left (no Sources row; listed in the outcome note): %d cells' % len(second))
    return removed, left


def standard():
    out = git('diff', '--name-only', BASE, '--', 'playbacks', 'courses', 'index.html', 'app').decode().split('\n')
    for f in out:
        if f and not any(f.startswith('playbacks/%s/' % p) for p in PREVIEW): bad.append('standard: %s changed' % f)
    pre = {'greene-operational-brief', 'greene-lead-up-1780', 'greene-sc-1781'}; n = 0
    for f in git('ls-tree', '-r', '--name-only', BASE, 'playbacks').decode().split('\n'):
        if f and f.split('/')[1] not in pre: n += 1
    print('  standard pages: %d files under playbacks/ untouched' % n)


if __name__ == '__main__':
    print('Fix 21b'); files(); csvs(); r, left = pages(); standard()
    for p, ns in sorted(r.items()): print('  %s: names taken out: %s' % (p, ', '.join(sorted(ns))))
    for b in bad[:60]: print('FAIL', b)
    print('%d failed' % len(bad) if bad else 'Nothing failed.'); sys.exit(1 if bad else 0)
