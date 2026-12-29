"""Apply a change file to the battle data (working rule G, 29 Dec 2026): a fix lists its row changes as data, and this one tool makes them.

    python3 tools/apply_changes.py pipeline/changes/2027-01-05-name-of-the-fix.csv --dry-run     list what would change; write nothing
    python3 tools/apply_changes.py pipeline/changes/2027-01-05-name-of-the-fix.csv               make the changes

A change file is a CSV file with these columns (pipeline/changes/README.md says how to write one):
    action   set (change one cell) or add (one cell of a new row)
    war      the war's folder, or Sources and notes
    sheet    the sheet's name, as its file is named
    row      the row's id; a key of several columns is written with " + " between its parts (mylae + rate)
    column   the column
    old      set: what the cell holds now, exactly. add: empty
    new      what it is to hold
    source   where the change comes from
    d_id     its D id in the Decision Register

It writes **nothing** if any line is wrong (an old value that does not match, a row that is not there, a new id that is taken, a column or
sheet that does not exist), and it names every problem. The files are written by tools/data_io.py. A change file applies once: run again, its
old values no longer match. It does not delete a row, rename an id, add a column or a sheet, or change the sheets that have no id (Checks,
Labels) or are free-form (Read me, Georeference): those stay with a dated script in pipeline/.
"""
import csv, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import data_io

COLUMNS = ('action', 'war', 'sheet', 'row', 'column', 'old', 'new', 'source', 'd_id')


def read_changes(path):
    """([(line number, {column: text})], problems). A line's number is the one an editor shows for where it starts."""
    with open(path, encoding='utf-8-sig', newline='') as f:
        reader = csv.reader(f); head = next(reader, []); lines = []; bad = []
        if sorted(h.strip() for h in head) != sorted(COLUMNS):
            return [], ['the first line must name these columns, each once: %s' % ','.join(COLUMNS)]
        head = [h.strip() for h in head]; at = reader.line_num + 1
        for r in reader:
            n, at = at, reader.line_num + 1
            if not any(c.strip() for c in r): continue
            if len(r) != len(head): bad.append('line %d: %d cells, not %d (is a comma or a quotation mark out of place?)' % (n, len(r), len(head))); continue
            d = dict(zip(head, r))
            for c in ('action', 'war', 'sheet', 'row', 'column', 'source', 'd_id'): d[c] = d[c].strip()
            lines.append((n, d))
    if not lines and not bad: bad.append('the file lists no change')
    return lines, bad


def plan(path):
    """(problems, sets, adds, tables) for a change file, with nothing written. sets: [(line, table, key, column, old, new, d)];
    adds: {(war, sheet, key): {column: (line, value, d)}} in the file's order."""
    lines, bad = read_changes(path); sets = []; adds = {}; tables = {}; seen = {}
    S = data_io.sheets(); books = data_io.books(); taken = {}; refused = set()

    def table(war, sheet):
        if (war, sheet) not in tables: tables[(war, sheet)] = data_io.Table(war, sheet)
        return tables[(war, sheet)]

    def wars_with(sheet, key):
        """the wars whose sheet already has a row with this key: ids are one set across all of them"""
        if (sheet, key) not in taken:
            taken[(sheet, key)] = [b for b in books if os.path.exists(data_io.path(b, sheet)) and table(b, sheet).has(key)]
        return taken[(sheet, key)]

    for n, d in lines:
        def no(what): bad.append('line %d: %s' % (n, what))
        war, sheet, column = d['war'], d['sheet'], d['column']
        if d['action'] not in ('set', 'add'): no('the action is %r; it must be set or add' % d['action']); continue
        if not d['source']: no('no source')
        if not d['d_id']: no('no D id (d_id)')
        if war not in books: no('there is no war %r (they are: %s)' % (war, ', '.join(books))); continue
        if sheet not in S: no('there is no sheet %r' % sheet); continue
        if S[sheet]['kind'] != 'table' or not S[sheet]['key']: no('the sheet %s has no row ids, so a change file cannot change it: use a dated script' % sheet); continue
        if not os.path.exists(data_io.path(war, sheet)): no('%s has no %s sheet' % (war, sheet)); continue
        key_columns = S[sheet]['key']; key = tuple(p.strip() for p in d['row'].split(' + '))
        if len(key) != len(key_columns) or not all(key): no('a row of %s is named by %s; %r does not give that' % (sheet, ' + '.join(key_columns), d['row'])); continue
        T = table(war, sheet); name = '%s / %s / %s' % (war, sheet, ' + '.join(key))
        if column not in T.head: no('%s / %s has no column %r (a new column stays with a dated script)' % (war, sheet, column)); continue
        if column in key_columns: no('%s is part of the row\'s id: a new row takes it from `row`, and an id is not renamed by a change file' % column); continue
        cell = (sheet, key, column)
        if cell in seen: no('%s, %s is already changed on line %d' % (name, column, seen[cell])); continue
        seen[cell] = n
        if d['action'] == 'set':
            if not T.has(key):
                elsewhere = wars_with(sheet, key)
                no('the row %s is missing%s' % (name, ' (it is in %s)' % ', '.join(elsewhere) if elsewhere else '')); continue
            now = T.get(key, column)
            if now != d['old']: no('%s, %s: the old value does not match. The file says %r; the cell holds %r' % (name, column, d['old'], now)); continue
            if d['new'] == d['old']: no('%s, %s: old and new are the same' % (name, column)); continue
            sets.append((n, T, key, column, d['old'], d['new'], d))
        else:
            if d['old']: no('%s: an add line leaves `old` empty' % name)
            if (war, sheet, key) in refused: continue   # named once, on its first line
            if wars_with(sheet, key): no('the new id %s is already taken (%s)' % (name, ', '.join(wars_with(sheet, key)))); refused.add((war, sheet, key)); continue
            other = [w for (w, s, k) in adds if s == sheet and k == key and w != war]
            if other: no('the new id %s is already taken (this file adds it to %s too)' % (name, ', '.join(other))); refused.add((war, sheet, key)); continue
            adds.setdefault((war, sheet, key), {})[column] = (n, d['new'], d)
    return bad, sets, adds, tables


def why(d): return '(%s; %s)' % (d['source'], d['d_id'])


def apply(path, dry_run=False, out=print):
    """Apply the change file. Returns 0, or 1 if it has a problem: then nothing was written."""
    try: bad, sets, adds, tables = plan(path)
    except (OSError, UnicodeDecodeError, csv.Error) as e: out('cannot read %s: %s' % (path, e)); return 1
    if bad:
        out('NOTHING WAS WRITTEN: %d problem(s) in %s' % (len(bad), path))
        for b in bad: out('  ' + b)
        return 1
    for n, T, key, column, old, new, d in sets:
        out('set  %s / %s / %s / %s: %r -> %r %s' % (T.book, T.sheet, ' + '.join(key), column, old, new, why(d)))
        r = T.rows[T.index(key)]; r[T.head.index(column)] = new
    for (war, sheet, key), cells in adds.items():
        T = tables[(war, sheet)]; row = dict(zip(T.key, key)); row.update({c: v for c, (n, v, d) in cells.items()})
        out('add  %s / %s / %s' % (war, sheet, ' + '.join(key)))
        for c, (n, v, d) in cells.items(): out('       %s: %r %s' % (c, v, why(d)))
        T.add(row)
    changed = sorted({(T.book, T.sheet) for n, T, *rest in sets} | {(w, s) for w, s, k in adds})
    what = '%d cell(s) set, %d row(s) added, in %d file(s)' % (len(sets), len(adds), len(changed))
    if dry_run: out('dry run, nothing was written. It would be: %s' % what); return 0
    for k in changed: tables[k].save()
    out('written: %s' % what)
    out('Now run: tools/export_battles.py, tools/build.py, tools/export_battles.py --check, tools/consistency_check.py --against main')
    return 0


def main(argv):
    files = [a for a in argv if not a.startswith('--')]
    if len(files) != 1 or set(a for a in argv if a.startswith('--')) - {'--dry-run'}:
        print(__doc__); return 2
    return apply(files[0], dry_run='--dry-run' in argv)


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
