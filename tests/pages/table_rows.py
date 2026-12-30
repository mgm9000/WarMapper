r"""What every check table shares (29 Dec 2026, item 3 of the efficiency review, prompt 4): how a table is read, that it is sound, and the questions that ask the files alone, whatever
kind of page it is of. The kinds: a battle with a box of numbered events (check_table.py), a page in views or legs (table_views.py), a chapter (table_chapter.py).
How to fill a table: docs/testing.md, "A new battle's checks".
"""
import copy, csv, datetime as dt, fnmatch, glob, importlib, json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import common as C

TABLES = os.path.join(HERE, 'tables'); COLUMNS = ['check', 'item', 'want', 'guards', 'note']
FILES = {   # questions of the files alone, which the table of any kind of page may ask
    'setting': False,       # item: a setting (event_view.glide; views[*].pace_seconds; page.playback.borders.dash: page. is the battle file's own); want: its value
    'only here': False,     # item: views, playback or bases; want: options that no other page carries, then "| but <pages that share them>"
    'refuse': False,        # item: what is wrong; want: the edit that makes it so, which the tools must refuse (Rows.refusals says the forms)
    'rated': False,         # item: "<war> <hypothesis>"; want: its confidence
}


def parts(x): return [p.strip() for p in x.split(' | ')]
def names(x): return x.replace(';', ' ').split()
def isin(u, pats): return any(fnmatch.fnmatchcase(u, p) for p in pats)
def span(x): a, b = re.fullmatch(r'([\d.]+) to ([\d.]+)(?: s)?', x).groups(); return float(a), float(b)
def number(x): return float(re.search(r'[\d.]+', x).group(0))
def same(v, w): return v == w or (isinstance(w, (int, float)) and not isinstance(w, bool) and isinstance(v, str) and re.fullmatch(r'-?[\d.]+', v) is not None and float(v) == w)
def rows_in(folder): return sorted(f[:-4] for f in os.listdir(folder) if f.endswith('.csv')) if os.path.isdir(folder) else []


def steps_of(path):
    """a path as its steps: views[n=2].lines[0].tie is views, (n, 2), lines, 0, tie"""
    out = []
    for k, sel in re.findall(r'([^.\[\]]+)|\[([^\]]+)\]', path): out.append(k if k else int(sel) if sel.isdigit() else sel if sel == '*' else tuple(sel.split('=', 1)))
    return out


def into(o, k):
    """one step into a list or a dict; None where there is no such thing"""
    if isinstance(k, tuple): return next((x for x in o or [] if str(x.get(k[0])) == k[1]), None)
    if isinstance(o, list): return o[int(k)] if int(k) < len(o) else None
    return o.get(str(k)) if isinstance(o, dict) else None


def at_path(o, path):
    """event_view.pace[from=1781-03-15T12:44].rate, or None where there is no such thing; with [*], the list of all of them"""
    S = steps_of(path)
    for i, k in enumerate(S):
        if k == '*': return [at(x, S[i + 1:]) for x in o or []]
        o = into(o, k)
    return o


def at(o, S):
    for k in S: o = into(o, k)
    return o


class NoSuch(Exception): """an edit of something that is not there: the row is wrong, and nothing was refused"""


def edit(o, how):
    """one edit of a copy, as a `refuse` row writes it: "opening.fit = [1, 2, 3]", "close.with += "G-BR-33"", "close.minutes -" """
    path, op, v = re.fullmatch(r'(\S+) (=|\+=|-)(?: (.*))?', how).groups(); S = steps_of(path); o = at(o, S[:-1]); k = S[-1]
    if o is None or (op != '=' and into(o, k) is None): raise NoSuch(path)
    if isinstance(o, list): k = o.index(into(o, k)) if isinstance(k, tuple) else int(k)
    if op == '-': del o[k]
    elif op == '+=': o[k].append(json.loads(v))
    else: o[k] = json.loads(v)


_W = []
def sheets():
    """the battle data as the exporter reads it, once a run"""
    if not _W: import export_battles as EB; _W.append(EB.load())
    return _W[0]


def entries(chapter):
    """{page: its entry} of a chapter's file"""
    f = os.path.join(C.ROOT, 'chapters', '%s.json' % chapter); return {e['page']: e for e in json.load(open(f, encoding='utf-8'))['playbacks']} if os.path.exists(f) else {}


class Rows:
    """a table and what it is of. A kind of page adds its questions (ROWS) and stands where a page's own program stood (common.run: formats, quick, full)"""
    ROWS = FILES; folder = TABLES

    def __init__(self, name):
        self.name = name; self.__name__ = 'table of ' + name; self.file = os.path.join(self.folder, name + '.csv')
        with open(self.file, encoding='utf-8', newline='') as f: r = csv.DictReader(f); self.rows = list(r); self.columns = r.fieldnames
        f = name.replace('-', '_'); self.own = importlib.import_module('own.' + f) if os.path.exists(os.path.join(HERE, 'own', f + '.py')) else None

    def all(self, check): return [r for r in self.rows if r['check'] == check]
    def want(self, check, item=None): return next((r['want'] for r in self.rows if r['check'] == check and item in (None, r['item'])), None)
    def mine(self, hook, *a):
        """the page's own question of that name (tests/pages/own/<page>.py), if it has one"""
        if hasattr(self.own, hook): return getattr(self.own, hook)(*a, self)

    def sound(self, rep):
        """the table itself: its columns, its questions, none it must ask left out, and a rule or decision on every row"""
        ok = rep.ok(self.columns == COLUMNS, 'table: its columns are %s, not %s' % (self.columns, COLUMNS)); seen = set()
        for i, r in enumerate(self.rows):
            ok &= rep.ok(r['check'] in self.ROWS, 'table: row %d asks %r, which is no question of this kind of page' % (i + 2, r['check'])); ok &= rep.ok(bool(r['want']) and bool(r['guards']), 'table: row %d (%s %s) has no answer, or names no rule or decision' % (i + 2, r['check'], r['item']))
            ok &= rep.ok((r['check'], r['item']) not in seen, 'table: %s %s stands twice' % (r['check'], r['item'])); seen.add((r['check'], r['item']))
        for k, must in self.ROWS.items(): ok &= rep.ok(not must or bool(self.all(k)), 'table: no row for %r, which every table of this kind has' % k)
        return ok

    # ---- the files ----------------------------------------------------------------------------------------------------------------------------------------------------------------
    def root(self): return {}
    def of_files(self, rep):
        """the questions of FILES; how many bad values were refused"""
        for r in self.all('setting'):
            v, w = at_path(self.root(), r['item']), json.loads(r['want']); ok = bool(v) and all(same(x, w) for x in v) if '[*]' in r['item'] else same(v, w)
            rep.ok(ok, 'format: %s is %s, not %s (%s)' % (r['item'], json.dumps(v)[:200], r['want'], r['guards']))
        for r in self.all('only here'):
            q = parts(r['want']); keys = set(names(q[0])); may = {self.name} | set(names(q[1])[1:] if len(q) > 1 else ()); others = []
            for f in glob.glob(os.path.join(C.ROOT, 'playbacks', '*', 'battle.json')):
                p = os.path.basename(os.path.dirname(f))
                if p in may: continue
                b = C.battle(p); P = b.get('playback') or {}; look = [v for v in (b.get('views') or []) if isinstance(v, dict)] if r['item'] == 'views' else [P] if r['item'] == 'playback' else [x for x in P.get('bases') or [] if x]
                if any(keys & set(x) for x in look): others.append(p)
            rep.ok(not others, 'format: other pages carry this page\'s options (%s %s): %s (%s)' % (r['item'], q[0], sorted(others), r['guards']))
        for r in self.all('rated'):
            import data_io
            war, _, h = r['item'].rpartition(' '); t = data_io.table(war, 'Hypotheses')
            if rep.ok(t.has(h), 'format: no hypothesis %s' % h): rep.ok(t.get(h)['confidence'] == r['want'], 'format: %s is rated %s, not %s (%s)' % (h, t.get(h)['confidence'], r['want'], r['guards']))
        return self.refusals(rep)

    def refusals(self, rep):
        """the tools refuse each bad value, and take the page's own. The forms of `want`: a plain edit is of the page's own lines and settings (the exporter); "views: 2.beat_seconds = 0" of the
        settings of its views (the exporter), "leg: {...}" the whole of a leg's settings, "file: ..." of the built page (the format), "map lines: ..." of the built page (the border rules),
        "sheet: <setting> = ..." of a row of the sheet Chapter display (the exporter). Several edits are set apart by " ; "."""
        n = 0; good = {}
        for r in self.all('refuse'):
            m = re.match(r'(views|leg|file|map lines|sheet): (.*)', r['want'], re.S); kind, how = m.groups() if m else ('page', r['want'])
            if kind not in good: good[kind] = self.refused(kind, None); rep.ok(not good[kind], "format: the page's own values are refused (%s): %s" % (kind, good[kind]))
            try: got = self.refused(kind, how)
            except NoSuch as e: rep.fail('table: refuse %s: there is no %s to edit' % (r['item'], e)); continue
            if got and got != good[kind]: n += 1
            else: rep.fail('format: %s was not refused (%s)' % (r['item'], r['guards']))
        return n

    def refused(self, kind, how):
        """why the tools refuse the page so edited, or nothing"""
        try: return getattr(self, 'try_' + kind.replace(' ', '_'))(how.split(' ; ') if how else [])
        except (AssertionError, KeyError) as e: return repr(e)

    def try_file(self, E):
        import battlefile
        b = dict(self.b, views=copy.deepcopy(self.V)); [edit(b, x) for x in E]; return battlefile.views_problems(b)

    def try_map_lines(self, E):
        import consistency_check as CC
        b = json.loads(json.dumps(self.b)); [edit(b, x) for x in E]; bad = []; CC.border_rules(b, bad, []); return bad

    def try_sheet(self, E):
        import export_battles as EB
        W = sheets(); keep = W['Chapter display']; W['Chapter display'] = copy.deepcopy(keep)
        try:
            for x in E:
                k, v = x.split(' = ', 1); hit = [r for r in W['Chapter display'] if r['playback_id'] == self.name and r['setting'] == k]; assert hit, 'no row %s' % k
                hit[0]['value'] = v
            return [x for _, bad, _ in EB.chapters(W, write=False) for x in bad]
        finally: W['Chapter display'] = keep
