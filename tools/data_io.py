"""The battle data: the one way to read it, change it and check it.

Since D-124 (Morgan, 10 Dec 2026; SR-23) the master copy of the battle data is the CSV files in data/WarMapper battle data/csv/<book>/<sheet>.csv:
one folder per war and "Sources and notes", which every war shares; one file per sheet. What each column holds is written down in
data/WarMapper battle data/schema/: <Sheet>.csv (each column's type, whether it must be filled, its allowed values, and which sheet's ids it
points to), sheets.csv (each sheet's key and tab order) and settings.csv (the type of every playback setting). Nothing here guesses a type
from how a cell looks: "1899" is text where the schema says text, and a number where it says number.

Reading (the exporter, the checks and the tests all read through tools/export_battles.py load(), which reads through this):
    for sheet, head, rows in data_io.read('Punic Wars'): ...

Changing rows (a session's dated script):
    import data_io
    T = data_io.table('Punic Wars', 'Positions')
    T.set('M1a-HA-05', callout='...', source_ids='S196; S215')       # find the row by its key, set cells
    T.add({'pos_id': 'M1a-HA-06', 'campaign_id': 'PUN1-A', ...})      # a new row goes at the end; after='M1a-HA-05' puts it after that row
    T.add_column('faced_about', after='callout')                      # a new column, added to the sheet's schema file too
    data_io.table('Punic Wars', 'Playback settings').set(('mylae', 'rate'), value=3)   # a key of two columns is given as a pair
    data_io.save()                                                    # writes only the files that changed, and only the rows touched
A file is written with the same quoting and line ends as before, so a pull request shows only the rows that changed. Never open one of these
CSV files in Excel and save it: Excel turns "-0215-08-02" into a sum and "1899" into a number. For a workbook to read, run tools/make_workbook.py.

Checking:
    python3 tools/data_io.py            every file against its schema, every key once, every id a row names found; a plan or a hope
                                        (Positions `intent`, BP-50) names its letter or order and is never rated stated or high
`python3 tools/export_battles.py --check` runs the same check.
"""
import csv, io, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, 'data', 'WarMapper battle data')
SHARED = 'Sources and notes'                                     # the book every war shares
INT = re.compile(r'^-?\d+$')
NUM = re.compile(r'^[+-]?(\d+\.?\d*|\.\d+)([eE][+-]?\d+)?$')
DATE = re.compile(r'^-?\d{4,}-\d{2}(-\d{2})?([ T]\d{2}:\d{2}(:\d{2})?)?$')
SID = re.compile(r'(?<![A-Za-z0-9-])S\d{1,3}(?![0-9A-Za-z])')    # a source id inside text: "S180 pp. 340-347; S181 pp. 45-47"
TRUE, FALSE = ('true',), ('false',)
_schema = {}; _tables = {}


def use(folder):
    """Work on another copy of the data (the tests do): a folder that holds csv/ and schema/."""
    global DATA
    DATA = folder; _schema.clear(); _tables.clear()


def csv_dir(): return os.path.join(DATA, 'csv')
def schema_dir(): return os.path.join(DATA, 'schema')
def path(book, sheet): return os.path.join(csv_dir(), book, sheet + '.csv')


# ---- files

def read_text(text):
    return list(csv.reader(io.StringIO(text, newline='')))


def read_file(p):
    with open(p, encoding='utf-8', newline='') as f: return list(csv.reader(f))


def to_text(rows):
    """Rows as this project writes a CSV file: a comma between cells, quotes only where a cell needs them, a line feed after each row."""
    buf = io.StringIO(); csv.writer(buf, lineterminator='\n').writerows(rows); return buf.getvalue()


def write_file(p, rows):
    """Write the file if it would change. True if it was written."""
    text = to_text(rows)
    if os.path.exists(p):
        with open(p, encoding='utf-8', newline='') as f:
            if f.read() == text: return False
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, 'w', encoding='utf-8', newline='') as f: f.write(text)
    return True


def cell_text(v):
    """A value as a cell's text: empty for None, True/False, a whole number without a needless .0."""
    if v is None: return ''
    if isinstance(v, bool): return 'True' if v else 'False'
    if isinstance(v, float) and v.is_integer(): return str(int(v))
    return str(v)


def number(t):
    return int(t) if INT.match(t) else float(t)


# ---- the schema

def books():
    """The books: the wars by name, then the shared one."""
    names = sorted(d for d in os.listdir(csv_dir()) if os.path.isdir(os.path.join(csv_dir(), d)))
    assert SHARED in names, 'no "%s" folder in %s' % (SHARED, csv_dir())
    return [n for n in names if n != SHARED] + [SHARED]


def sheets():
    """{sheet: {kind: table or notes, key: [columns], where, order}} from schema/sheets.csv, in the file's order."""
    if 'sheets' not in _schema:
        rows = read_file(os.path.join(schema_dir(), 'sheets.csv')); h = rows[0]; out = {}
        for r in rows[1:]:
            d = dict(zip(h, r))
            out[d['sheet']] = {'kind': d['kind'], 'key': [k.strip() for k in d['key'].split('+') if k.strip()], 'where': d['where'], 'order': int(d['tab order'] or 0)}
        _schema['sheets'] = out
    return _schema['sheets']


def columns(sheet):
    """The sheet's columns in order, each {column, type, required, allowed: [..], points: {to: [(sheet, column)], list, in_text, warn} or None, notes}."""
    if ('columns', sheet) not in _schema:
        rows = read_file(os.path.join(schema_dir(), sheet + '.csv')); h = rows[0]; out = []
        for r in rows[1:]:
            d = dict(zip(h, r)); p = d.get('points to', '').strip(); points = None
            if p:
                flags = re.findall(r'\(([^)]*)\)', p); to = re.sub(r'\([^)]*\)', '', p)
                points = {'to': [tuple(x.strip().rsplit('.', 1)) for x in to.split(' or ') if x.strip()], 'list': 'list' in flags, 'in_text': 'in text' in flags, 'warn': 'warn' in flags}
            out.append({'column': d['column'], 'type': d['type'], 'required': d.get('required', '').strip().lower() == 'yes',
                        'allowed': [x.strip() for x in d.get('allowed values', '').split(';') if x.strip()], 'points': points, 'notes': d.get('notes', '')})
        _schema[('columns', sheet)] = out
    return _schema[('columns', sheet)]


def setting_type(name):
    """The type schema/settings.csv gives a playback setting (number, true/false or text), or None if it does not list the setting.
    In the list a number inside a name is written N: bases.N.short is the short label of any base."""
    if 'settings' not in _schema:
        rows = read_file(os.path.join(schema_dir(), 'settings.csv'))
        _schema['settings'] = [(re.compile('^' + r'\.'.join(r'\d+' if seg == 'N' else re.escape(seg) for seg in r[0].split('.')) + '$'), r[1]) for r in rows[1:] if r and r[0]]
    for rx, t in _schema['settings']:
        if rx.match(name): return t
    return None


def typed(sheet, head, row):
    """A row of text as the values the exporter works with: None for an empty cell, a number where the schema says number, and a setting's
    value as its setting's type. Everything else stays the text it is."""
    types = {c['column']: c['type'] for c in columns(sheet)} if sheets().get(sheet, {}).get('kind') == 'table' else {}
    out = []
    for i, t in enumerate(row):
        ty = types.get(head[i]) if i < len(head) else None
        if t == '': v = None
        elif ty == 'number': v = number(t)
        elif ty == 'setting':
            st = setting_type(row[head.index('setting')])
            v = number(t) if st == 'number' else (t.strip().lower() in TRUE) if st == 'true/false' else t
        else: v = t
        out.append(v)
    return tuple(out)


def read(book):
    """[(sheet, head, rows)] for one book, in tab order: head is the column headings, each row a tuple of typed values."""
    S = sheets(); folder = os.path.join(csv_dir(), book); out = []
    files = sorted(f[:-4] for f in os.listdir(folder) if f.endswith('.csv'))
    for f in files: assert f in S, '%s/%s.csv: no such sheet in schema/sheets.csv' % (book, f)
    for sheet in sorted(files, key=lambda s: S[s]['order']):
        rows = read_file(path(book, sheet)); head = rows[0] if rows else []
        out.append((sheet, tuple(h if h != '' else None for h in head), [typed(sheet, head, r) for r in rows[1:]]))
    return out


# ---- changing rows

class Table:
    """One sheet of one book, open for changes. Cells are text; a value you give is written as its text."""

    def __init__(self, book, sheet):
        S = sheets(); assert sheet in S and S[sheet]['kind'] == 'table', '%s is not a table sheet' % sheet
        self.book, self.sheet, self.path, self.key = book, sheet, path(book, sheet), S[sheet]['key']
        rows = read_file(self.path) if os.path.exists(self.path) else [[c['column'] for c in columns(sheet) if c['type'] != 'generated' and c['required']]]
        self.head = list(rows[0]); self.rows = [list(r) + [''] * (len(self.head) - len(r)) for r in rows[1:]]

    def _key(self, key):
        assert self.key, '%s has no key: its rows cannot be found by id' % self.sheet
        key = (key,) if not isinstance(key, (tuple, list)) else tuple(key)
        assert len(key) == len(self.key), '%s: the key is %s' % (self.sheet, ' + '.join(self.key))
        return tuple(cell_text(k) for k in key)

    def index(self, key):
        k = self._key(key); at = [self.head.index(c) for c in self.key]
        hits = [i for i, r in enumerate(self.rows) if tuple(r[a] for a in at) == k]
        if not hits: raise KeyError('%s/%s: no row %s' % (self.book, self.sheet, ' + '.join(k)))
        assert len(hits) == 1, '%s/%s: %d rows have the key %s' % (self.book, self.sheet, len(hits), ' + '.join(k))
        return hits[0]

    def has(self, key):
        try: self.index(key); return True
        except KeyError: return False

    def get(self, key, column=None):
        """The row as {column: text}, or one cell's text."""
        r = self.rows[self.index(key)]
        return r[self.head.index(column)] if column else dict(zip(self.head, r))

    def set(self, key, cells=None, **more):
        """Set cells of the row with this key. Columns whose names are not plain words go in a dict: T.set(id, {'strength / equipment': '...'})."""
        r = self.rows[self.index(key)]
        for c, v in dict(cells or {}, **more).items():
            assert c in self.head, '%s/%s has no column %r (add_column first)' % (self.book, self.sheet, c)
            r[self.head.index(c)] = cell_text(v)
        return self

    def add(self, row, after=None):
        """Add a row ({column: value}). It goes at the end, where the order of rows is kept; `after` (a key) puts it after that row instead."""
        for c in row: assert c in self.head, '%s/%s has no column %r (add_column first)' % (self.book, self.sheet, c)
        new = [cell_text(row.get(c)) for c in self.head]
        if self.key:
            k = tuple(new[self.head.index(c)] for c in self.key)
            assert all(k), '%s/%s: a new row needs its key (%s)' % (self.book, self.sheet, ' + '.join(self.key))
            assert not self.has(k), '%s/%s: there is already a row %s' % (self.book, self.sheet, ' + '.join(k))
        self.rows.insert(len(self.rows) if after is None else self.index(after) + 1, new)
        return self

    def remove(self, key):
        del self.rows[self.index(key)]; return self

    def add_column(self, name, after=None, type='text', allowed='', points_to='', notes='', required=''):
        """Add a column to this book's sheet, and to the sheet's schema file if it is new there. `after` names the column it follows."""
        if name not in self.head:
            at = len(self.head) if after is None else self.head.index(after) + 1
            self.head.insert(at, name)
            for r in self.rows: r.insert(at, '')
        p = os.path.join(schema_dir(), self.sheet + '.csv'); rows = read_file(p); names = [r[0] for r in rows]
        if name not in names:
            at = len(rows) if after is None or after not in names else names.index(after) + 1
            rows.insert(at, [name, type, required, allowed, points_to, notes]); write_file(p, rows); _schema.pop(('columns', self.sheet), None)
        return self

    def save(self):
        return write_file(self.path, [self.head] + self.rows)


def table(book, sheet):
    """The sheet, open for changes; the same object each time, so several changes are saved together by save()."""
    if (book, sheet) not in _tables: _tables[(book, sheet)] = Table(book, sheet)
    return _tables[(book, sheet)]


def save():
    """Write every table that was opened and changed. Returns the files written."""
    done = [T.path for T in _tables.values() if T.save()]
    _tables.clear(); return done


# ---- plans and hopes (BP-50)

INTENTS = ('plan', 'hope')


def intent_rules(p):
    """BP-50 (11 Dec 2026, the HIST 340 Greene preview): a Positions row whose `intent` is plan or hope is something a commander meant or
    hoped for, not something that happened. It is drawn only as an arrow ahead, never as a move. Problems with such a row, as text: no
    letter or order (intent_basis); no source; rated `stated` or `high` (nothing states where a force was that never went there). `p` is
    the row as {column: text}. A row with no intent has none."""
    g = lambda k: str(p.get(k) or '').strip()
    k = g('intent'); out = []
    if not k:
        if g('intent_basis'): out.append('intent_basis is filled but intent is empty (plan or hope)')
        return out
    if k not in INTENTS: out.append('intent is %r; it must be plan or hope' % k); return out
    if not g('intent_basis'): out.append('a %s names no letter or order (intent_basis)' % k)
    if not g('source_ids'): out.append('a %s has no source (source_ids)' % k)
    if g('position_method') == 'stated': out.append('a %s is rated position_method "stated": it did not happen, so no source states the force was there (use inferred)' % k)
    for c in ('overall_confidence', 'coordinate_confidence'):
        if g(c) == 'high': out.append('a %s is rated %s "high" (medium or low: it is where a letter points, not where a force stood)' % (k, c))
    if not g('lat') or not g('lon'): out.append('a %s has no place to point at (lat, lon)' % k)
    return out


# ---- the pages' status (29 Dec 2026)

RETIRED_CELLS = ('retired_on', 'retired_to', 'retired_to_name')


def statuses():
    """The statuses a page may have, as schema/Playbacks.csv lists them."""
    return next(c['allowed'] for c in columns('Playbacks') if c['column'] == 'status')


def page_rules(p):
    """What is wrong with a Playbacks row's status, as text. Every page has a status the schema allows; a retired one says when it was retired,
    where its pointer leads and what to call that; no other page has those three cells. `p` is the row as {column: value}."""
    g = lambda k: str(p.get(k) or '').strip()
    s = g('status'); have = [c for c in RETIRED_CELLS if g(c)]
    if not s: return ['its status is empty (%s)' % ', '.join(statuses())]
    if s not in statuses(): return ['its status is %r; it must be one of %s' % (s, ', '.join(statuses()))]
    if s == 'retired': return ['it is retired, but %s is empty' % c for c in RETIRED_CELLS if c not in have]
    return ['it is %s, but %s is filled (for retired pages only)' % (s, c) for c in have]


# ---- checking

def check():
    """(fails, warns, counts): every file against its schema, every key once across the books, every id a row names found in its sheet."""
    S = sheets(); fails = []; warns = []; n = {'files': 0, 'rows': 0, 'references': 0}
    data = {}                                           # sheet -> [(book, head, row, line)]
    for book in books():
        folder = os.path.join(csv_dir(), book)
        for f in sorted(os.listdir(folder)):
            if not f.endswith('.csv'): fails.append('%s/%s: not a CSV file' % (book, f)); continue
            sheet = f[:-4]; what = '%s/%s' % (book, sheet); n['files'] += 1
            if sheet not in S: fails.append('%s: no such sheet in schema/sheets.csv' % what); continue
            if S[sheet]['where'] != 'both' and (S[sheet]['where'] == SHARED) != (book == SHARED): fails.append('%s: this sheet belongs in %s' % (what, S[sheet]['where']))
            if S[sheet]['kind'] != 'table': continue
            rows = read_file(os.path.join(folder, f))
            if not rows: fails.append('%s: the file is empty (it needs its heading row)' % what); continue
            head = rows[0]; C = {c['column']: c for c in columns(sheet)}; order = [c['column'] for c in columns(sheet)]
            bad = [h for h in head if h not in C]
            if bad: fails.append('%s: column(s) not in schema/%s.csv: %s' % (what, sheet, ', '.join(repr(b) for b in bad))); continue
            if len(set(head)) != len(head): fails.append('%s: a column heading is there twice' % what); continue
            if [h for h in order if h in head] != head: fails.append('%s: its columns are not in the order schema/%s.csv gives' % (what, sheet))
            for h in head:
                if C[h]['type'] == 'generated': fails.append('%s: %s is a generated column and does not belong in the CSV' % (what, h))
            for k in S[sheet]['key']:
                if k not in head: fails.append('%s: its key column %s is missing' % (what, k))
            for i, r in enumerate(rows[1:], 2):
                n['rows'] += 1; rid = r[0] if r else ''
                if len(r) != len(head): fails.append('%s line %d (%s): %d cells where the heading has %d' % (what, i, rid, len(r), len(head))); continue
                if not any(r): fails.append('%s line %d: an empty row' % (what, i)); continue
                for h, t in zip(head, r):
                    c = C[h]
                    if t == '':
                        if c['required']: fails.append('%s line %d (%s): %s is empty' % (what, i, rid, h))
                        continue
                    if c['type'] == 'number' and not NUM.match(t): fails.append('%s line %d (%s): %s should be a number, not %r' % (what, i, rid, h, t[:40]))
                    elif c['type'] == 'date' and not DATE.match(t.strip()): fails.append('%s line %d (%s): %s should be a date such as 1863-07-01, 1863-07-01 08:00 or -0215-08-02, not %r' % (what, i, rid, h, t[:40]))
                    elif c['type'] == 'setting':
                        name = r[head.index('setting')]; st = setting_type(name)
                        if st is None: fails.append('%s line %d: the setting %r is not in schema/settings.csv (a new setting needs a line there; a misspelt one is ignored by the player)' % (what, i, name))
                        elif st == 'number' and not NUM.match(t): fails.append('%s line %d: %s should be a number, not %r' % (what, i, name, t[:40]))
                        elif st == 'true/false' and t.strip().lower() not in TRUE + FALSE: fails.append('%s line %d: %s should be True or False, not %r' % (what, i, name, t[:40]))
                    if c['allowed'] and t.strip() not in c['allowed']: fails.append('%s line %d (%s): %s is %r; schema/%s.csv allows %s' % (what, i, rid, h, t[:40], sheet, '; '.join(c['allowed'])))
                if sheet == 'Positions' and 'intent' in head:   # BP-50: a plan or a hope names its letter or order, and is never stated or high
                    for m in intent_rules(dict(zip(head, r))): fails.append('%s line %d (%s): %s' % (what, i, rid, m))
                if sheet == 'Playbacks':                        # 29 Dec 2026: every page has a status, and a retired one its pointer
                    p = dict(zip(head, r))
                    if p.get('status', '') not in statuses() and 'status' in head: continue   # already named above, by the schema
                    for m in page_rules(p): fails.append('%s line %d (%s): %s' % (what, i, rid, m))
                data.setdefault(sheet, []).append((book, head, r, i))
    for sheet, rows in data.items():                    # every key once, across the books (the exporter reads a sheet of all the wars as one)
        key = S[sheet]['key']; seen = {}
        if not key: continue
        for book, head, r, i in rows:
            if any(k not in head for k in key): continue
            k = tuple(r[head.index(c)] for c in key)
            if k in seen: fails.append('%s/%s line %d: the key %s is already used (%s)' % (book, sheet, i, ' + '.join(k), seen[k]))
            seen[k] = '%s line %d' % (book, i)
    ids = {}
    def have(target):
        if target not in ids: ids[target] = {r[head.index(target[1])].strip() for book, head, r, i in data.get(target[0], []) if target[1] in head} - {''}
        return ids[target]
    loose = {}
    for sheet, rows in data.items():                    # every id a row names exists
        for c in columns(sheet):
            p = c['points']
            if not p: continue
            known = set().union(*[have(t) for t in p['to']])
            for book, head, r, i in rows:
                if c['column'] not in head: continue
                t = r[head.index(c['column'])].strip()
                if not t: continue
                found = SID.findall(t) if p['in_text'] else [x for x in re.split(r'[;,\s]+', t) if x] if p['list'] else [t]
                for x in found:
                    n['references'] += 1
                    if x in known or x.startswith('course:') or (x.startswith('route:') and x[6:] in known): continue   # route:<pos id>: the move into that row (View lines tie, 12 Dec 2026)
                    if x.startswith('place:') and x[6:] in have(('Control places', 'cplace_id')): continue   # place:<place id>: beside a place's mark (Chapter view lines tie, Fix 11, 15 Dec 2026)
                    if p['warn']: loose.setdefault((sheet, c['column']), []).append('%s in %s' % (x, r[0]))
                    else: fails.append('%s/%s line %d (%s): %s names %s, which is not in %s' % (book, sheet, i, r[0], c['column'], x, ' or '.join('%s.%s' % t_ for t_ in p['to'])))
    for (sheet, col), xs in sorted(loose.items()):
        warns.append('%s.%s: %d cell(s) name something that is not in the sheet the schema points to (%s%s)' % (sheet, col, len(xs), '; '.join(xs[:3]), '; ...' if len(xs) > 3 else ''))
    return fails, warns, n


def report(out=print):
    """Run the check and print it. Returns the number of failures."""
    fails, warns, n = check()
    out('battle data: %d CSV files, %d rows, %d references: %s' % (n['files'], n['rows'], n['references'], 'all checked rules kept' if not fails else '%d problem(s)' % len(fails)))
    for f in fails[:60]: out('  FAIL ' + f)
    if len(fails) > 60: out('  ... and %d more' % (len(fails) - 60))
    for w in warns: out('  warn ' + w)
    return len(fails)


if __name__ == '__main__':
    sys.exit(1 if report() else 0)
