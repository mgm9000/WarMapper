"""Checks of tools/apply_changes.py (working rule G, 29 Dec 2026), on made-up rows in a temporary folder. No browser.

    python3 tests/data/check_apply_changes.py

1. A good change file sets cells and adds rows, a key of two columns among them, and no other cell differs. A dry run writes nothing.
2. A wrong old value, a missing row or a taken id (in the same war or another) writes nothing, even beside good lines; every problem is named.
3. The other things a change file may not do are refused too.
"""
import csv, os, shutil, sys, tempfile
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import data_io, apply_changes
bad = []
def ok(what, cond, more=''):
    print('  %s %s%s' % ('ok  ' if cond else 'FAIL', what, (': ' + more) if more and not cond else ''))
    if not cond: bad.append(what)

tmp = tempfile.mkdtemp(); shutil.copytree(os.path.join(data_io.DATA, 'schema'), os.path.join(tmp, 'schema'))
os.makedirs(os.path.join(tmp, 'csv', data_io.SHARED))
MADE = {('War A', 'Units'): [['unit_id', 'name', 'notes'], ['A-1', 'First', 'x, "y"'], ['A-2', 'Second', '']],
        ('War A', 'Playback settings'): [['playback_id', 'setting', 'value'], ['p', 'rate', '3']],
        ('War B', 'Units'): [['unit_id', 'name', 'notes'], ['B-1', 'Other', '']]}
data_io.use(tmp)
for (war, sheet), rows in MADE.items(): data_io.write_file(data_io.path(war, sheet), rows)


def now():
    return {k: open(data_io.path(*k), encoding='utf-8', newline='').read() for k in MADE}


def run(lines, dry=False, head=apply_changes.COLUMNS):
    """(what the tool returned, what it said) for a change file of these lines; the data is put back first"""
    for (war, sheet), rows in MADE.items(): data_io.write_file(data_io.path(war, sheet), rows)
    p = os.path.join(tmp, 'change.csv')
    with open(p, 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f, lineterminator='\n'); w.writerow(head); w.writerows(lines)
    said = []; return apply_changes.apply(p, dry_run=dry, out=said.append), '\n'.join(said)


def line(action='set', war='War A', sheet='Units', row='A-1', column='name', old='First', new='Changed', source='test', d_id='D-0'):
    return [action, war, sheet, row, column, old, new, source, d_id]

add = lambda row, column='name', new='New', **kw: line('add', row=row, column=column, old='', new=new, **kw)
GOOD = [line(), line(column='notes', old='x, "y"', new='two\nlines'), line(sheet='Playback settings', row='p + rate', column='value', old='3', new='4'),
        add('A-3'), add('A-3', 'notes', 'n'), add('q + rate', 'value', '2', sheet='Playback settings')]

print('1. A good change file')
start = now(); code, said = run(GOOD, dry=True)
ok('a dry run lists what would change and writes nothing', code == 0 and now() == start and 'would be: 3 cell(s) set, 2 row(s) added, in 2 file(s)' in said, said)
code, said = run(GOOD)
want = {('War A', 'Units'): [['unit_id', 'name', 'notes'], ['A-1', 'Changed', 'two\nlines'], ['A-2', 'Second', ''], ['A-3', 'New', 'n']],
        ('War A', 'Playback settings'): [['playback_id', 'setting', 'value'], ['p', 'rate', '4'], ['q', 'rate', '2']],
        ('War B', 'Units'): MADE[('War B', 'Units')]}
got = {k: data_io.read_file(data_io.path(*k)) for k in MADE}
ok('it applies, and only the named cells and the new rows differ', code == 0 and got == want, said)

print('2. Nothing is written when a line is wrong')
for what, wrong, expect in (
        ('a wrong old value', line(row='A-2', old='Secnd'), 'the old value does not match'),
        ('a missing row', line(row='A-9'), 'is missing'),
        ('a row that is in another war', line(row='B-1', old='Other'), '(it is in War B)'),
        ('a missing two-column row', line(sheet='Playback settings', row='p + fade', column='value', old='1'), 'is missing'),
        ('a new id already taken', add('A-2'), 'already taken'),
        ('a new id taken in another war', add('B-1'), 'already taken (War B)'),
        ('a new two-column id already taken', add('p + rate', 'value', '2', sheet='Playback settings'), 'already taken')):
    code, said = run([line(), wrong])
    ok(what, code == 1 and now() == start and expect in said, said)
code, said = run([line(old='no'), line(row='A-9'), add('A-2')])
ok('every problem is named, not just the first', code == 1 and 'NOTHING WAS WRITTEN: 3 problem(s)' in said and all('line %d:' % n in said for n in (2, 3, 4)), said)

code, said = run([add('A-2'), add('A-2', 'notes', 'n')])
ok('a taken id is named once, however many cells the new row has', code == 1 and 'NOTHING WAS WRITTEN: 1 problem(s)' in said, said)

print('3. Also refused')
for what, lines, expect in (
        ('an unknown war', [line(war='War C')], 'there is no war'),
        ('an unknown sheet', [line(sheet='Unit')], 'there is no sheet'),
        ('a sheet with no row ids', [line(sheet='Checks')], 'has no row ids'),
        ('a sheet the war does not have', [line(sheet='Positions')], 'has no Positions sheet'),
        ('an unknown column', [line(column='colour')], 'has no column'),
        ('renaming an id', [line(column='unit_id', old='A-1', new='A-7')], 'is not renamed'),
        ('half a two-column key', [line(sheet='Playback settings', row='p', column='value', old='3')], 'is named by playback_id + setting'),
        ('one cell changed twice', [line(), line(new='Again')], 'already changed on line 2'),
        ('one new id in two wars', [add('X-1'), add('X-1', 'notes', war='War B')], 'this file adds it to War A too'),
        ('no source', [line(source='')], 'no source'),
        ('no D id', [line(d_id='')], 'no D id'),
        ('a comma out of place', [line() + ['extra']], 'cells, not 9'),
        ('an empty file', [], 'lists no change')):
    code, said = run(lines)
    ok(what, code == 1 and now() == start and expect in said, said)
code, said = run([line()], head=('action', 'war'))
ok('a wrong first line', code == 1 and now() == start and 'must name these columns' in said, said)

shutil.rmtree(tmp)
print('apply_changes: %s' % ('all held' if not bad else '%d failure(s)' % len(bad)))
sys.exit(1 if bad else 0)
