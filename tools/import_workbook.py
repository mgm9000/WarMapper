"""Bring edits made in Excel back into the CSV files (SR-23; D-124, 10 Dec 2026).

    python3 tools/import_workbook.py "Punic Wars (generated 2026-12-10 2badd52).xlsx"            list every change; write nothing
    python3 tools/import_workbook.py "Punic Wars (generated 2026-12-10 2badd52).xlsx" --apply    write them, after Morgan's yes

The workbook must be one that tools/make_workbook.py made (it says which book it is and which commit it came from). The changes are what
differs between the workbook and the CSV files at that commit, matched row by row on each sheet's key: cells changed, rows added, rows taken
out. If the CSV files have moved on since, the edits are laid on the files as they are now, as tools/merge_rows.py would merge two branches;
where the workbook and the repo changed the same cell, nothing is written and the clash is listed. The helper columns the workbook adds
(the schema's `generated` columns) are ignored. After --apply, run the export, the build and the checks as after any change.
"""
import datetime as dt, os, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import data_io, merge_rows
from make_workbook import STAMP


def cell(v):
    """A workbook cell as the CSV files write it (Excel may have turned a typed date into a date: it goes back as text)."""
    if isinstance(v, dt.datetime): return v.strftime('%Y-%m-%d %H:%M:%S' if v.second else '%Y-%m-%d %H:%M') if (v.hour or v.minute or v.second) else v.strftime('%Y-%m-%d')
    if isinstance(v, dt.date): return v.isoformat()
    return data_io.cell_text(v)


def sheet_rows(ws, sheet):
    """The sheet's rows as text, the generated columns left out, empty rows and columns at the end dropped."""
    rows = [[cell(v) for v in r] for r in ws.iter_rows(values_only=True)]
    while rows and not any(rows[-1]): rows.pop()
    width = max((max((i + 1 for i, v in enumerate(r) if v), default=0) for r in rows), default=0)
    rows = [(r + [''] * width)[:width] for r in rows]
    if data_io.sheets()[sheet]['kind'] == 'table' and rows:
        gen = {c['column'] for c in data_io.columns(sheet) if c['type'] == 'generated'}; keep = [i for i, h in enumerate(rows[0]) if h not in gen]
        rows = [[r[i] for i in keep] for r in rows]
    return rows


def read_workbook(path_):
    """(book, commit, {sheet: rows})"""
    import openpyxl
    wb = openpyxl.load_workbook(path_)                   # formulas as written, not their values
    assert STAMP in wb.sheetnames, 'this is not a workbook tools/make_workbook.py made (it has no %s sheet)' % STAMP
    info = {r[0]: r[1] for r in wb[STAMP].iter_rows(min_row=2, max_row=4, values_only=True)}
    book = info.get('Book'); sha = str(info.get('From commit') or '').split(' ')[0]
    assert book in data_io.books(), 'the workbook says it is %r, which is not a book of the battle data' % book
    S = data_io.sheets()
    return book, sha, {ws.title: sheet_rows(ws, ws.title) for ws in wb.worksheets if ws.title in S}


def at_commit(sha, book, sheet):
    """The CSV file as it was at a commit, or None."""
    if not sha: return None
    rel = os.path.relpath(data_io.path(book, sheet), ROOT).replace(os.sep, '/')
    try: return data_io.read_text(subprocess.check_output(['git', 'show', '%s:%s' % (sha, rel)], cwd=ROOT, stderr=subprocess.DEVNULL).decode('utf-8'))
    except Exception: return None


def changes(base, new, key):
    """What differs between two versions of a table, in words."""
    if not key:
        a, b = [tuple(r) for r in base], [tuple(r) for r in new]
        return ['row added: %s' % ' | '.join(x for x in r if x)[:160] for r in b if r not in a] + ['row taken out: %s' % ' | '.join(x for x in r if x)[:160] for r in a if r not in b]
    hb, hn = base[0], new[0]; out = []
    for c in hn:
        if c not in hb: out.append('column added: %s' % c)
    for c in hb:
        if c not in hn: out.append('column taken out: %s' % c)
    def table(rows): return {tuple(d.get(c, '') for c in key): d for d in (dict(zip(rows[0], r)) for r in rows[1:])}
    B, N = table(base), table(new)
    for k, d in N.items():
        if k not in B: out.append('row added: %s' % ' + '.join(k)); continue
        for c in hn:
            if c in hb and d.get(c, '') != B[k].get(c, ''): out.append('%s, %s: %r -> %r' % (' + '.join(k), c, B[k].get(c, '')[:70], d.get(c, '')[:70]))
    for k in B:
        if k not in N: out.append('row taken out: %s' % ' + '.join(k))
    return out


def main(argv):
    apply = '--apply' in argv; files = [a for a in argv if not a.startswith('--')]
    if len(files) != 1: print(__doc__); return 2
    book, sha, sheets = read_workbook(files[0]); S = data_io.sheets(); todo = []; clashes = 0; total = 0
    print('%s, made from commit %s' % (book, sha[:7] or '(unknown)'))
    for sheet, new in sheets.items():
        p = data_io.path(book, sheet)
        now = data_io.read_file(p) if os.path.exists(p) else [new[0]] if new else []
        base = at_commit(sha, book, sheet) or now
        key = S[sheet]['key'] if S[sheet]['kind'] == 'table' else None
        if data_io.to_text(new) == data_io.to_text(base): continue
        if key:
            diff = changes(base, new, key); merged, conflicts = merge_rows.merge(base, now, new, key)
        else:
            diff = changes(base, new, None); merged, conflicts = new, ([] if data_io.to_text(base) == data_io.to_text(now) else ['this sheet has no key and changed in the repo since the workbook was made: redo the edit on a fresh workbook'])
        total += len(diff); clashes += len(conflicts)
        print('\n%s: %d change(s)' % (sheet, len(diff)))
        for d in diff: print('  ' + d)
        for c in conflicts: print('  CLASH with the repo: ' + c)
        todo.append((p, merged))
    if not total: print('no changes: the workbook holds what the CSV files hold'); return 0
    if clashes: print('\n%d clash(es): nothing written.' % clashes); return 1
    if not apply: print('\n%d change(s) listed; nothing written. Run again with --apply to write them.' % total); return 0
    for p, rows in todo: data_io.write_file(p, rows)
    print('\n%d change(s) written to %d file(s).' % (total, len(todo)))
    return 1 if data_io.report() else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
