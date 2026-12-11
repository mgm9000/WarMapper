"""Merge two branches' changes to a CSV file of the battle data row by row, where plain git merges line by line.

Plain git reports a conflict when two branches each add a row at the end of the same file, or change rows next to each other. This tool
knows that a row is found by its key (schema/sheets.csv), so it merges those cases and stops only when both branches changed the same cell
of the same row, or one changed a row the other took out. Run the checks afterwards: an id taken twice by two branches is theirs to catch.

    python3 tools/merge_rows.py --merge origin/main     merge that branch into this one, CSV files row by row (sets the tool up first)
    python3 tools/merge_rows.py --setup                 only tell this clone's git about the tool (.gitattributes names it for the CSV files)
    python3 tools/merge_rows.py BASE OURS THEIRS PATH   what git itself runs, once set up: the merged file is written over OURS

GitHub's Merge button does not use it. If GitHub reports a conflict in a CSV file, run the first command on the branch, run
tools/export_battles.py, tools/build.py and the checks, and push: the button then works.
"""
import os, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import data_io


def key_of(path_):
    """The key columns of the sheet a path names, or None for a page of notes or a sheet without a key. A schema file's key is its first column."""
    name = os.path.basename(path_)[:-4]
    if os.path.basename(os.path.dirname(path_)) == 'schema': return [0]
    try: S = data_io.sheets().get(name)
    except Exception: return None
    return S['key'] if S and S['kind'] == 'table' and S['key'] else None


def merge(base, ours, theirs, key):
    """Three versions of a file as rows of text (the first row the headings) -> (merged rows, [conflicts]). `key`: column names, or [0] for the
    first column. Ours' order of rows and columns is kept; their new rows go after the row they follow on their side, behind any new rows of ours there."""
    hb, ho, ht = base[0], ours[0], theirs[0]
    head = [c for c in ho if not (c in hb and c not in ht)]             # a column they took out goes
    for i, c in enumerate(ht):                                           # a column they added comes in after the column it follows there
        if c in hb or c in head: continue
        before = [x for x in ht[:i] if x in head]
        head.insert(head.index(before[-1]) + 1 if before else len(head), c)
    kc = [hb[0] if hb else ho[0]] if key == [0] else key
    def table(rows):
        h = rows[0]; out = {}
        for r in rows[1:]:
            d = dict(zip(h, r)); k = tuple(d.get(c, '') for c in kc)
            if k in out: raise ValueError('the key %s is there twice' % ' + '.join(k))
            out[k] = d
        return out
    B, O, T = table(base), table(ours), table(theirs)
    conflicts = []; rows = {}; name = lambda k: ' + '.join(k)
    order = [k for k in O]
    for k in list(order):
        o, b, t = O[k], B.get(k), T.get(k)
        if b is None and t is None: rows[k] = o                         # ours alone added it
        elif b is None:                                                 # both added it
            if all(o.get(c, '') == t.get(c, '') for c in head): rows[k] = o
            else: conflicts.append('%s: both branches added this row, differently' % name(k)); rows[k] = o
        elif t is None:                                                 # they took it out
            if all(o.get(c, '') == b.get(c, '') for c in head if c in hb): order.remove(k)
            else: conflicts.append('%s: one branch changed this row, the other took it out' % name(k)); rows[k] = o
        else:
            m = {}
            for c in head:
                bv, ov, tv = b.get(c, ''), o.get(c, ''), t.get(c, '')
                if ov == tv or tv == bv: m[c] = ov
                elif ov == bv: m[c] = tv
                else: conflicts.append('%s, %s: both branches changed this cell (%r and %r)' % (name(k), c, ov[:60], tv[:60])); m[c] = ov
            rows[k] = m
    for k in B:                                                         # ours took it out
        if k not in O and k in T and any(T[k].get(c, '') != B[k].get(c, '') for c in ht if c in hb):
            conflicts.append('%s: one branch changed this row, the other took it out' % name(k))
    prev = None
    for k in T:                                                         # their new rows
        if k in B or k in O:
            if k in rows and k in order: prev = k
            continue
        at = order.index(prev) + 1 if prev in order else 0
        while at < len(order) and order[at] not in B and order[at] not in T: at += 1
        order.insert(at, k); rows[k] = T[k]; prev = k
    return [head] + [[rows[k].get(c, '') for c in head] for k in order], conflicts


def driver(base_p, ours_p, theirs_p, path_):
    """What git calls for one file. 0 if merged (the result is in ours_p), 1 if a conflict is left for a person."""
    key = key_of(path_)
    if key:
        try:
            out, conflicts = merge(data_io.read_file(base_p), data_io.read_file(ours_p), data_io.read_file(theirs_p), key)
            if not conflicts:
                with open(ours_p, 'w', encoding='utf-8', newline='') as f: f.write(data_io.to_text(out))
                return 0
            sys.stderr.write('%s: %d conflict(s) the row merge cannot settle:\n  %s\n' % (path_, len(conflicts), '\n  '.join(conflicts[:20])))
            subprocess.call(['git', 'merge-file', '-L', 'ours', '-L', 'base', '-L', 'theirs', ours_p, base_p, theirs_p])   # leaves git's own conflict marks where the lines clash
            return 1
        except Exception as e:
            sys.stderr.write('%s: merged line by line (%s)\n' % (path_, e))
    # a page of notes, or a sheet with no key: both sides' lines are kept (each side's new rows stay whole)
    return 1 if subprocess.call(['git', 'merge-file', '--union', ours_p, base_p, theirs_p]) < 0 else 0


def setup():
    cmd = 'python3 tools/merge_rows.py %O %A %B %P'
    subprocess.check_call(['git', 'config', 'merge.wmrows.name', 'WarMapper battle data, row by row'], cwd=ROOT)
    subprocess.check_call(['git', 'config', 'merge.wmrows.driver', cmd], cwd=ROOT)


def main(argv):
    if argv[:1] == ['--setup']: setup(); print('git will merge the battle data row by row in this clone'); return 0
    if argv[:1] == ['--merge'] and len(argv) == 2:
        setup(); rc = subprocess.call(['git', 'merge', '--no-edit', argv[1]], cwd=ROOT)
        print('merged; now run tools/export_battles.py, tools/build.py and the checks' if rc == 0 else 'not merged: see the conflicts above')
        return rc
    if len(argv) == 4: return driver(*argv)
    print(__doc__); return 2


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
