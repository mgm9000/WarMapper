"""Checks of the battle data's own tools (D-124, SR-23): tools/data_io.py, make_workbook.py, import_workbook.py and merge_rows.py.

    python3 tests/data/check_data.py

1. The CSV files meet their schema.
2. Round trip: CSV files -> generated workbook -> CSV text gives the same files, character for character.
3. A change through data_io touches only its own line of the file.
4. The four mistakes the check exists for each fail it: a wrong type, a setting name that is not listed, a key used twice, an id that does
   not exist. (The five columns that only warned until 22 Dec 2026 are tried one by one.) And the two traps of a `value` cell hold: "False" in a true/false setting is false (TR-45); "1899" as a base's short label is text.
5. Two branches that change one CSV file merge row by row: different rows, rows next to each other, new rows from both; the same cell
   changed by both is left as a conflict. Tried on rows in memory and in a real git repository with the merge tool set up.
"""
import os, shutil, subprocess, sys, tempfile
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import data_io, make_workbook, import_workbook, merge_rows
REAL = data_io.DATA; bad = []
def ok(what, cond, more=''):
    print('  %s %s%s' % ('ok  ' if cond else 'FAIL', what, (': ' + more) if more and not cond else ''))
    if not cond: bad.append(what)

print('1. The schema')
fails, warns, n = data_io.check()
ok('%d files, %d rows, %d references meet the schema' % (n['files'], n['rows'], n['references']), not fails, '; '.join(fails[:3]))

print('2. Round trip')
tmp = tempfile.mkdtemp()
same = files = 0; differ = []
for book in data_io.books():
    f = make_workbook.make(book, tmp, '2026-01-01', '', False); b, sha, sheets = import_workbook.read_workbook(f)
    for s in sorted(x[:-4] for x in os.listdir(os.path.join(data_io.csv_dir(), book))):
        files += 1; have = open(data_io.path(book, s), encoding='utf-8', newline='').read()
        if s in sheets and data_io.to_text(sheets[s]) == have: same += 1
        else: differ.append('%s/%s' % (book, s))
ok('%d of %d CSV files come back identical from the generated workbooks' % (same, files), not differ, ', '.join(differ[:5]))

print('3. A change touches only its own line')
copy = os.path.join(tmp, 'data'); shutil.copytree(os.path.join(REAL, 'csv'), os.path.join(copy, 'csv')); shutil.copytree(os.path.join(REAL, 'schema'), os.path.join(copy, 'schema'))
data_io.use(copy)
p = data_io.path('Punic Wars', 'Units'); before = open(p, encoding='utf-8', newline='').read()
T = data_io.table('Punic Wars', 'Units'); uid = T.rows[5][0]; T.set(uid, notes='changed by the test'); first = dict(zip(T.head, T.rows[0]))
T.add(dict(first, unit_id='PW-TEST-UNIT')); wrote = data_io.save(); after = open(p, encoding='utf-8', newline='').read()
import difflib
d = [l for l in difflib.unified_diff(before.splitlines(), after.splitlines(), lineterm='', n=0) if l[:1] in '+-' and l[:3] not in ('+++', '---')]
ok('one cell set and one row added: the file differs by one line changed and one added at the end', len(wrote) == 1 and len([l for l in d if l[0] == '-']) == 1 and len([l for l in d if l[0] == '+']) == 2 and after.rstrip('\n').split('\n')[-1].startswith('PW-TEST-UNIT,'), str(d)[:200])
fails, _, _ = data_io.check(); ok('and the data still meets the schema', not fails, '; '.join(fails[:2]))
open(p, 'w', encoding='utf-8', newline='').write(before)

print('4. Mistakes the check must catch')
def broken(what, book, sheet, change, expect):
    data_io.use(copy); p = data_io.path(book, sheet); keep = open(p, encoding='utf-8', newline='').read()
    rows = data_io.read_file(p); change(rows[0], rows); data_io.write_file(p, rows)
    fails, _, _ = data_io.check(); open(p, 'w', encoding='utf-8', newline='').write(keep)
    ok(what, any(expect in f for f in fails), 'the check said: %s' % (fails[:2] or 'nothing'))
broken('a word where a number belongs (Positions lat)', 'Punic Wars', 'Positions', lambda h, R: R[3].__setitem__(h.index('lat'), 'north'), 'should be a number')
broken('a setting name that is not listed', 'Punic Wars', 'Playback settings', lambda h, R: R[3].__setitem__(h.index('setting'), 'camera.keyframs.1.at'), 'is not in schema/settings.csv')
broken('a key used twice (a Units row copied)', 'Punic Wars', 'Units', lambda h, R: R.append(list(R[2])), 'is already used')
broken('an id that does not exist (Positions unit_id)', 'Punic Wars', 'Positions', lambda h, R: R[3].__setitem__(h.index('unit_id'), 'NO-SUCH-UNIT'), 'which is not in Units.unit_id')
broken('a source id that does not exist, inside text', 'Punic Wars', 'Positions', lambda h, R: R[3].__setitem__(h.index('source_ids'), 'S196; S999 pp. 4-5'), 'names S999')
broken('a value not on its allowed list (Positions position_method)', 'Punic Wars', 'Positions', lambda h, R: R[3].__setitem__(h.index('position_method'), 'guessed'), 'allows')
for book, sheet, col in (('Revolutionary War', 'Events', 'battle_id'), ('Revolutionary War', 'Playbacks', 'record_battles'), ('Revolutionary War', 'Hypotheses', 'battle_id'),
                         ('Punic Wars', 'Hypotheses', 'alt_playback'), ('Sources and notes', 'Gaps', 'battle_id')):   # 22 Dec 2026: these five only warned
    broken('an id that does not exist (%s %s)' % (sheet, col), book, sheet, lambda h, R, col=col: R[3].__setitem__(h.index(col), 'NO-SUCH-ID'), '%s names NO-SUCH-ID' % col)
data_io.use(copy)
ok('"False" in a true/false setting is read as false (TR-45)', data_io.typed('Playback settings', ['playback_id', 'setting', 'value'], ['x', 'camera.fit', 'False'])[2] is False)
ok('"1899" as a base\'s short label is read as text, and 1899 as a zoom as a number', data_io.typed('Playback settings', ['playback_id', 'setting', 'value'], ['x', 'bases.2.short', '1899'])[2] == '1899'
   and data_io.typed('Playback settings', ['playback_id', 'setting', 'value'], ['x', 'zoom.max', '8'])[2] == 8)
data_io.use(REAL)

print('5. Two branches, one file')
H = ['id', 'name', 'note']; base = [H, ['A1', 'alpha', 'one, two'], ['A2', 'beta', 'x'], ['A3', 'gamma', 'y'], ['A4', 'delta', 'z']]
def ed(rows, **cells): return [H] + [[cells.get(r[0] + '.' + c, v) for c, v in zip(H, r)] for r in rows[1:]]
m, c = merge_rows.merge(base, ed(base, **{'A2.note': 'OURS'}), ed(base, **{'A4.note': 'THEIRS'}), ['id']); ok('different rows', not c and m[2][2] == 'OURS' and m[4][2] == 'THEIRS')
m, c = merge_rows.merge(base, ed(base, **{'A2.note': 'OURS'}), ed(base, **{'A3.note': 'THEIRS'}), ['id']); ok('rows next to each other', not c and m[2][2] == 'OURS' and m[3][2] == 'THEIRS')
m, c = merge_rows.merge(base, base + [['A5', 'eps', 'a']], base + [['A6', 'zeta', 'b']], ['id']); ok('a new row from each, ours first', not c and [r[0] for r in m[1:]] == ['A1', 'A2', 'A3', 'A4', 'A5', 'A6'])
m, c = merge_rows.merge(base, base + [['A5', 'eps', 'a']], ed(base, **{'A4.note': 'THEIRS'}), ['id']); ok('one adds a row, the other changes the last row', not c and m[4][2] == 'THEIRS' and m[5][0] == 'A5')
m, c = merge_rows.merge(base, ed(base, **{'A2.name': 'OURS'}), ed(base, **{'A2.note': 'THEIRS'}), ['id']); ok('two cells of one row', not c and m[2] == ['A2', 'OURS', 'THEIRS'])
m, c = merge_rows.merge(base, [H + ['extra']] + [r + [''] for r in base[1:]], base + [['A5', 'eps', 'a']], ['id']); ok('one adds a column, the other a row', not c and m[0] == H + ['extra'] and m[5] == ['A5', 'eps', 'a', ''])
m, c = merge_rows.merge(base, ed(base, **{'A2.note': 'OURS'}), ed(base, **{'A2.note': 'THEIRS'}), ['id']); ok('the same cell changed by both is a conflict', len(c) == 1)
m, c = merge_rows.merge(base, ed(base, **{'A2.note': 'OURS'}), [r for r in base if r[0] != 'A2'], ['id']); ok('a row changed by one and taken out by the other is a conflict', len(c) == 1)
m, c = merge_rows.merge(base, base + [['A5', 'eps', 'a']], base + [['A5', 'other', 'b']], ['id']); ok('the same new id taken by both is a conflict', len(c) == 1)
# in a real repository: this repo's tools and schema, one small sheet
repo = os.path.join(tmp, 'repo'); d = os.path.join(repo, 'data', 'WarMapper battle data')
os.makedirs(os.path.join(repo, 'tools')); os.makedirs(os.path.join(d, 'csv', 'Punic Wars')); os.makedirs(os.path.join(d, 'schema'))
for f in ('data_io.py', 'merge_rows.py'): shutil.copy(os.path.join(ROOT, 'tools', f), os.path.join(repo, 'tools', f))
shutil.copy(os.path.join(ROOT, '.gitattributes'), repo); shutil.copy(os.path.join(REAL, 'schema', 'sheets.csv'), os.path.join(d, 'schema')); shutil.copy(os.path.join(REAL, 'schema', 'Units.csv'), os.path.join(d, 'schema'))
u = os.path.join(d, 'csv', 'Punic Wars', 'Units.csv'); rows = data_io.read_file(data_io.path('Punic Wars', 'Units')); data_io.write_file(u, rows)
def git(*a, check=True): return subprocess.run(['git'] + list(a), cwd=repo, capture_output=True, text=True, check=check)
def branch(name, change):
    git('checkout', '-q', 'main'); git('checkout', '-q', '-b', name); R = data_io.read_file(u); change(R); data_io.write_file(u, R); git('commit', '-qam', name)
git('init', '-q', '-b', 'main'); git('config', 'user.email', 'test@example.com'); git('config', 'user.name', 'test'); git('add', '.'); git('commit', '-qm', 'base')
h = rows[0]; new = lambda i: [i] + list(rows[-1][1:])
branch('a', lambda R: (R[10].__setitem__(h.index('notes'), 'changed on a'), R.append(new('PW-NEW-A'))))
branch('b', lambda R: (R[11].__setitem__(h.index('notes'), 'changed on b'), R.append(new('PW-NEW-B'))))
plain = git('merge', '--no-edit', 'a', check=False); git('merge', '--abort', check=False)
ok('plain git: a conflict (rows next to each other, and a new row from each)', plain.returncode != 0)
subprocess.run([sys.executable, 'tools/merge_rows.py', '--setup'], cwd=repo, capture_output=True)
tool = git('merge', '--no-edit', 'a', check=False); R = data_io.read_file(u)
ok('git with the row merge set up: merged', tool.returncode == 0 and R[10][h.index('notes')] == 'changed on a' and R[11][h.index('notes')] == 'changed on b' and [r[0] for r in R[-2:]] == ['PW-NEW-B', 'PW-NEW-A'], (tool.stdout + tool.stderr)[-300:])
ok('and nothing else in the file changed', [r for r in R if r[0] not in ('PW-NEW-A', 'PW-NEW-B')][:10] == rows[:10] and len(R) == len(rows) + 2)
branch('c', lambda R: R[20].__setitem__(h.index('notes'), 'changed on c')); branch('e', lambda R: R[20].__setitem__(h.index('notes'), 'changed on e'))
clash = git('merge', '--no-edit', 'c', check=False)
ok('the same cell changed on both branches: left as a conflict for a person', clash.returncode != 0 and 'both branches changed this cell' in clash.stderr + clash.stdout, (clash.stdout + clash.stderr)[-300:])
shutil.rmtree(tmp)
print('\n%s' % ('All kept.' if not bad else '%d FAILED: %s' % (len(bad), '; '.join(bad))))
sys.exit(1 if bad else 0)
