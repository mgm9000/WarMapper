r"""One check for every battle that a chapter opens with a box of numbered events: what is asked of the page comes from its table, tests/pages/tables/<page>.csv, one
row a question (29 Dec 2026, item 3 of the efficiency review, prompt 3; Morgan chose the CSV). A new battle needs a table and no program: docs/testing.md, "A new battle's checks".

  python3 tests/pages/check_table.py cowpens                the quick tier: the rows and settings (no browser), the page played through at 1440x900, Back, a phone, the page alone
  python3 tests/pages/check_table.py cowpens --tier full    and two more sizes, presenter mode, reloads, Start over, jumps, a drag, +, the links

The columns: `check` (the question, a name from ROWS below), `item` (which one: a line's number, a force, a moment), `want` (the answer; parts are set apart by " | "),
`guards` (the rule or decision the row holds the page to) and `note` (plain words). A moment is the battle's clock, 06:48 or 06:59:12. Units are ids; G-BR-* is all that begin so.

Asked of every page with a table, with no row (the rule each holds to):
  - the box has its lines, numbered, sourced, each at its event's time and tied to it (SR-17); the page alone carries no box (SR-72);
  - the opening: every force stands on its row, rated as there, and one whose row ends before the battle says its date; every post is where its page has it; drawn, all are on the
    map, clear of the box, the buttons and each other (SR-66); the box is set in 16 to 20 px;
  - played: the opening stands 2 s and the zoom takes 3 s, and only then does the clock start (SR-04); the clock waits while the camera moves (SR-58) and never stops by itself (SR-63);
    every number comes on once, in order, at its line's time, that line alone lit, and grows; nothing lies under the box and no number on anything, at any frame (SR-66);
  - the end: the last line lit, Next on the map, the last camera; the same after Back, a reload and presenter mode, which holds once, on the opening;
  - Start over gives the opening again; a drag moves the map and the camera comes back; + brings the map closer;
  - a phone: no box, a card, every line in the pane, no source lines (SR-24, D-367..D-386);
  - alone: no box and no numbers (SR-72); no symbol hops as it is set aside (D-453, common.judge_aside).
What no other page could ask stays as code, in tests/pages/own/<page>.py: quick(br, rep, table) and full(br, rep, table), if it has them.
"""
import copy, csv, fnmatch, importlib, json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import common as C

TABLES = os.path.join(HERE, 'tables'); COLUMNS = ['check', 'item', 'want', 'guards', 'note']
ROWS = {   # the questions a table may ask: True where every table must
    'opened': True,            # the chapter that opens the page
    'line': True,              # item: its number; want: event | position row | its words, as Morgan approved them
    'opening force': True,     # item: its label; want: its row | its size mark
    'opening post': False,     # item: its name; want: flag, or no flag
    'opening window': True,    # want: "<page> view <n>", or "view last": the picture the page before leaves
    'opening rows': False,     # want: a page: every force of the opening stands at its last row there
    'opening zoom': True,      # want: "at most <z>": the map's zoom after Start over
    'camera moves': True,      # want: "zoom; <moment>; ...": every move of the camera, in order
    'length': True,            # want: "<a> to <b>": the page's seconds from the chapter
    'length alone': True,      # want: the page's seconds opened alone
    'number gap': False,       # item: "" (every pair of neighbours) or "7-8"; want: the least seconds between them
    'approach': False,         # item: a unit; want: "<from> to <to> | <a> to <b> s": it comes on at <from>, its road behind it, and takes so long
    'not before': False,       # item: a moment; want: units not drawn before it
    'gone by': False,          # item: a moment; want: units not drawn after it
    'deployment': False,       # item: "<from> to <to>"; want: "<a> to <b> s | units": they are all out at its first frame (or: | by the second frame)
    'px a frame': False,       # item: "<from> to <to>", or "the rest"; want: "<px>", then as needed "| at zoom <z>" (more on a closer map), "| only units", "| not units"
    'numbers at the end': False,  # want: how many stand on the map at the end
    'gate at the end': False,  # item: its name; want: "<words of it> | <n> rows"
    'gates': True,             # want: the ids of the page's gates, or none
    'routes after': False,     # want: "<n> parts": the routes drawn after the battle, all clear of the box
    'box': False,              # want: "at most <px> wide | set closer under <px> high | never scrolls"
    'setting': False,          # item: a setting of the page in the chapter file (event_view.glide; event_view.pace[from=...].rate); want: its value
    'map label': False,        # item: the words; want: "[lon, lat] | the map it is shown on"
    'jump': False,             # item: a moment; want: "the numbers on the map", or "a / b"; then as needed "| same zoom" (reached by playing into the same stretch)
    'link': False,             # item: what follows # in an address; want: opening
    'names alone': False,      # want: the names on the map, set apart by ";", or none
    'zoom alone': False,       # want: "at least <z>"
    'refuse': False,           # item: what is wrong; want: the edit that makes it so (path = value, path += value, path -), which the exporter must refuse
}
NEXT = "!!(document.getElementById('nextb')&&!document.getElementById('nextb').hidden)"
PANE = "(()=>{const p=document.getElementById('panel');return {text:p.textContent,rows:document.querySelectorAll('#panel .chsc tbody tr').length,next:!!document.querySelector('#panel .cbl.on [data-lnk]')}})()"
AFTER = "[...document.querySelectorAll('#ov .after path')].map(p=>{const r=p.getBoundingClientRect(),w=document.getElementById('ov').getBoundingClientRect();return [r.left-w.left,r.top-w.top,r.right-w.left,r.bottom-w.top]})"
ALONE = "({k:__wm.keyBox(),b:!!document.getElementById('vwbox'),l:[...document.querySelectorAll('#ov .ulab')].map(x=>x.textContent),z:__wm.mv.map.getZoom()})"


def pages():
    """the pages that have a table"""
    return sorted(f[:-4] for f in os.listdir(TABLES) if f.endswith('.csv')) if os.path.isdir(TABLES) else []


def parts(x): return [p.strip() for p in x.split(' | ')]
def names(x): return x.replace(';', ' ').split()
def isin(u, pats): return any(fnmatch.fnmatchcase(u, p) for p in pats)
def span(x): a, b = re.fullmatch(r'([\d.]+) to ([\d.]+)(?: s)?', x).groups(); return float(a), float(b)
def number(x): return float(re.search(r'[\d.]+', x).group(0))


def at_path(o, path):
    """event_view.pace[from=1781-03-15T12:44].rate, or None where there is no such thing"""
    for k, sel in re.findall(r'([^.\[\]]+)(?:\[([^\]]+)\])?', path):
        o = o.get(k) if isinstance(o, dict) else None
        if sel and o is not None: a, _, v = sel.partition('='); o = o[int(a)] if not _ else next((x for x in o if str(x.get(a)) == v), None)
    return o


def edit(o, how):
    """one edit of a copy of the page's settings or lines, as a `refuse` row writes it: "opening.fit = [1, 2, 3]", "close.with += "G-BR-33"", "close.minutes -" """
    m = re.fullmatch(r'(\S+) (=|\+=|-)(?: (.*))?', how); path, op, v = m.groups(); keys = [int(k) if k.isdigit() else k for k in re.findall(r'[^.\[\]]+', path)]
    for k in keys[:-1]: o = o[k]
    if op == '-': del o[keys[-1]]
    elif op == '+=': o[keys[-1]].append(json.loads(v))
    else: o[keys[-1]] = json.loads(v)


class Table:
    """a page and its table; it stands where a page's own program stood (common.run: formats, quick, full)"""
    def __init__(self, page):
        self.page = page; self.__name__ = 'table of ' + page; self.file = os.path.join(TABLES, page + '.csv')
        with open(self.file, encoding='utf-8', newline='') as f: r = csv.DictReader(f); self.rows = list(r); self.columns = r.fieldnames
        f = page.replace('-', '_'); self.own = importlib.import_module('own.' + f) if os.path.exists(os.path.join(HERE, 'own', f + '.py')) else None
        self.b = C.battle(page); self.T0, self.T1 = self.minute(self.b['time']['start']), self.minute(self.b['time']['end'])
        self.chapter = self.want('opened'); self.tail = '?chapter=%s' % self.chapter; f = os.path.join(C.ROOT, 'chapters', '%s.json' % self.chapter)
        self.entries = {e['page']: e for e in json.load(open(f, encoding='utf-8'))['playbacks']} if os.path.exists(f) else {}
        self.e = self.entries.get(page) or {}; self.V = self.e.get('event_view'); self.n = len(self.all('line')); self.last = [''] * (self.n - 1) + ['cur']

    def all(self, check): return [r for r in self.rows if r['check'] == check]
    def want(self, check): return next((r['want'] for r in self.rows if r['check'] == check), None)

    def minute(self, x):
        """a moment as the page's clock has it, in minutes from the first day's midnight: 06:48, 06:59:12 or 1781-01-17T06:48"""
        day, _, hm = x.rpartition('T'); h = [float(q) for q in hm.split(':')]; import datetime as dt
        d = (dt.date.fromisoformat(day) - dt.date.fromisoformat(self.b['time']['zero'][:10])).days if day else 0
        return d * 1440 + h[0] * 60 + h[1] + (h[2] / 60 if len(h) > 2 else 0)

    def between(self, x): a, b = x.split(' to '); return self.minute(a), self.minute(b)
    def window(self):
        page, _, v = self.want('opening window').partition(' view '); V = (self.entries.get(page) or {}).get('views') or C.battle(page).get('views')
        return V[-1 if v == 'last' else int(v) - 1]['fit']

    # ---- the files ----------------------------------------------------------------------------------------------------------------------------------------------------------------
    def sound(self, rep):
        """the table itself: its columns, its questions, none it must ask left out, and a rule or decision on every row"""
        ok = rep.ok(self.columns == COLUMNS, 'table: its columns are %s, not %s' % (self.columns, COLUMNS)); seen = set()
        for i, r in enumerate(self.rows):
            ok &= rep.ok(r['check'] in ROWS, 'table: row %d asks %r, which is no question of check_table.py' % (i + 2, r['check'])); ok &= rep.ok(bool(r['want']) and bool(r['guards']), 'table: row %d (%s %s) has no answer, or names no rule or decision' % (i + 2, r['check'], r['item']))
            ok &= rep.ok((r['check'], r['item']) not in seen, 'table: %s %s stands twice' % (r['check'], r['item'])); seen.add((r['check'], r['item']))
        for k, must in ROWS.items(): ok &= rep.ok(not must or bool(self.all(k)), 'table: no row for %r, which every table has' % k)
        return ok

    def formats(self, rep):
        """the rows and settings (no browser)"""
        if not self.sound(rep): return
        import export_battles as EB
        b, V = self.b, self.V
        if not rep.ok(V, 'format: the chapter %s gives %s no event_view' % (self.chapter, self.page)): return
        ev = {e['id']: e for e in b['events']}; O = V['opening']; day = b['time']['start'][:10]
        got = [(x['event'], x['row'], x['text']) for x in V['lines']]; want = [tuple(parts(r['want'])) for r in self.all('line')]
        rep.ok(got == want and [r['item'] for r in self.all('line')] == [str(i + 1) for i in range(self.n)], 'format: the lines are not the approved ones: %s' % ([g for g, a in zip(got, want) if g != a] or 'there are %d, not %d' % (len(got), len(want))))
        for i, x in enumerate(V['lines']): rep.ok(x['number'] == i + 1 and x['sources'] and x['at'] == ev[x['event']]['at'] and x['row'] in ev[x['event']]['steps'], 'format: line %d is not numbered, sourced and tied to its event' % (i + 1))
        got = [(f['label'], f['row'], f['echelon']) for f in O['forces']]; rep.ok(got == [(r['item'],) + tuple(parts(r['want'])) for r in self.all('opening force')], 'format: the opening has %s' % got)
        for f in O['forces']:
            k = [s for t in C.battle(f['page'])['tracks'] if t['id'] == f['id'] for s in t['steps'] if s['id'] == f['row']]
            if not k or len(k[0]['at']) != 1 or max(abs(k[0]['at'][0][i] - f['at'][i]) for i in (0, 1)) > 1e-6: rep.fail('format: %s does not stand on its row %s' % (f['label'], f['row']))
            elif (k[0]['method'], k[0]['confidence']) != (f['method'], f['confidence']): rep.fail('format: %s is rated otherwise than its row' % f['label'])
            rep.ok(f['to'] >= day or '(%d %s)' % (int(f['to'][8:10]), 'Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split()[int(f['to'][5:7]) - 1]) in f['label'], 'format: %s does not say its date' % f['label'])
            for r in self.all('opening rows'): rep.ok(f['page'] == r['want'] and [t for t in C.battle(r['want'])['tracks'] if t['id'] == f['id']][0]['steps'][-1]['id'] == f['row'], 'format: %s is not at its last row on %s' % (f['label'], r['want']))
        rep.ok({p['name']: bool(p.get('flag')) for p in O['posts']} == {r['item']: r['want'] == 'flag' for r in self.all('opening post')}, 'format: the posts are %s' % O['posts'])
        for p in O['posts']: rep.ok([q['at'] for q in C.battle(p['page'])['places'] if q['id'] == p['id']] == [p['at']], 'format: %s is not where its page has it' % p['name'])
        rep.ok(O['fit'] == self.window(), "format: the opening's window is not that of %s" % self.want('opening window'))
        got = [g['id'] for g in self.e.get('gates') or []]; rep.ok(got == [x for x in names(self.want('gates')) if x != 'none'], 'format: the gates are %s, not %s' % (got, self.want('gates')))
        for r in self.all('setting'):
            v, w = at_path(self.e, r['item']), json.loads(r['want']); same = v == w or (isinstance(w, (int, float)) and not isinstance(w, bool) and isinstance(v, str) and float(v) == w); rep.ok(same, 'format: %s is %s, not %s (%s)' % (r['item'], json.dumps(v), r['want'], r['guards']))
        for r in self.all('map label'):
            at, recon = parts(r['want']); got = [(x['at'], x.get('show'), x.get('recon')) for x in b['labels'] if x['text'] == r['item']]; rep.ok(got == [(json.loads(at), recon, None)], 'format: the label %s is %s (%s)' % (r['item'], got, r['guards']))
        rep.ok(not b.get('views') and not b.get('event_view'), "format: the standard page carries the chapter's view (SR-72)")
        n = self.refusals(rep, EB); rep.note('format: %d lines, %d forces, %d posts; %d bad values refused' % (self.n, len(O['forces']), len(O['posts']), n))

    def refusals(self, rep, EB):
        """the exporter refuses each bad value, and takes the page's own"""
        R = self.all('refuse')
        if not R: return 0
        W = EB.load(); mine = lambda r: r['playback_id'] == self.page and r.get('chapter_id', self.chapter) == self.chapter; n = 0
        VC = {r['setting'][6:]: (json.loads(r['value']) if r['value'][:1] in '[{' else r['value']) for r in W['Chapter display'] if mine(r) and r['setting'].startswith('views.')}; L = [r for r in W['Chapter view lines'] if mine(r)]
        EB.chapter_event_view(self.page, self.b, copy.deepcopy(VC), copy.deepcopy(L), C.battle)
        for r in R:
            o = dict(copy.deepcopy(VC), lines=copy.deepcopy(L)); edit(o, r['want']); l = o.pop('lines')
            try: EB.chapter_event_view(self.page, self.b, o, l, C.battle)
            except (AssertionError, KeyError): n += 1; continue
            rep.fail('format: %s was not refused' % r['item'])
        return n

    # ---- the page -----------------------------------------------------------------------------------------------------------------------------------------------------------------
    def open(self, br, w=1440, h=900, more=''): return C.open_stepped(br, self.page, w, h, self.tail + more)
    def begun(self, pg, more=''): pg.evaluate("document.getElementById('play').click()" + more)

    def opening(self, br, rep, w, h):
        """the opening at a size: its forces and posts, on the map, clear of the box, the buttons and each other; the box"""
        pg, errs = self.open(br, w, h); k = pg.evaluate('__wm.keyBox()'); bw, snug = pg.evaluate("(()=>{const b=document.getElementById('vwbox');return [b.offsetWidth,b.classList.contains('snug')]})()"); pg.close(); W = '%dx%d' % (w, h)
        rep.ok(k['phase'] == 'open', '%s: opens in phase %s' % (W, k['phase']))
        rep.ok(sorted(f['label'].replace(' ?', '') for f in k['forces']) == sorted(r['item'] for r in self.all('opening force')), '%s: the opening draws %s' % (W, [f['label'] for f in k['forces']]))
        rep.ok(sorted(q['name'] for q in k['posts']) == sorted(r['item'] for r in self.all('opening post')), '%s: the opening draws the posts %s' % (W, [q['name'] for q in k['posts']]))
        z = k['size']; A = k['forces'] + k['posts']; bx = k['box']; ov = lambda a, b, p: a[0] < b[2] - p and b[0] < a[2] - p and a[1] < b[3] - p and b[1] < a[3] - p
        for i, f in enumerate(A):
            rep.ok(not (f['r'][0] < 0 or f['r'][1] < 0 or f['r'][2] > z['w'] or f['r'][3] > z['h']), '%s: %s is off the opening map' % (W, f['id']))
            rep.ok(not (bx and ov(f['r'], bx, 1)), '%s: %s is under the box on the opening map' % (W, f['id']))
            for u in k['ui']: rep.ok(not ov(f['r'], u, 4), '%s: %s lies under a button on the opening map' % (W, f['id']))
            for g in A[i + 1:]: rep.ok(not ov(f['r'], g['r'], 1), '%s: %s and %s lie on each other on the opening map' % (W, f['id'], g['id']))
        rep.ok(16 <= k['px'] <= 20, '%s: the box is set in %s px' % (W, k['px']))
        for r in self.all('box'):
            p = parts(r['want']); rep.ok(bw <= number(p[0]) and snug == (h < number(p[1])), '%s: the box is %s px wide, set closer: %s (%s)' % (W, bw, snug, r['guards'])); rep.ok('never scrolls' not in p or not k['over'], '%s: the box is %s px too long' % (W, k['over']))
        rep.ok(not errs, '%s: page errors: %s' % (W, errs[:2]))

    def judge(self, R, rep, W, size):
        """one play-through from the chapter (the records of common.play), judged"""
        S = C.STEP / 1000; C.covered(R, rep, W); ph = [x['ph'] for x in R]; hold = ph.count('hold') * S; zoom = ph.count('zoom') * S
        rep.ok(1.8 <= hold <= 2.3, '%s: the opening stands %.1f s (2 wanted)' % (W, hold)); rep.ok(2.8 <= zoom <= 3.3, '%s: the zoom takes %.1f s (3 wanted)' % (W, zoom))
        rep.ok('run' in ph and R[ph.index('run')]['t'] <= self.T0 + 0.5, '%s: the clock started before the zoom ended' % W)
        mv = [x['clock'] for a, x in zip(R, R[1:]) if x['mv'] and not a['mv']]; want = self.want('camera moves').split('; ')
        rep.ok(len(mv) == len(want) and mv[1:] == want[1:], '%s: the camera moved at %s (%s wanted)' % (W, mv, '; '.join(want)))
        rc = C.clock_while_camera(R); rep.ok(not rc, '%s: the clock runs while the camera moves (%d frames)' % (W, rc))
        said = self.stops(R, rep, W) + self.numbers(R, rep, W) + self.approaches(R, rep, W) + self.deployments(R, rep, W) + self.steps(R, rep, W, size)
        for r in self.all('not before'):
            m = self.minute(r['item']); early = [x for x in R if (x['dt'] or 0) < m - 1e-6 and any(isin(u[0], names(r['want'])) for u in x['u'])]; rep.ok(not early, '%s: before %s one of %s is on the map, at %s' % (W, r['item'], r['want'], early and early[0]['clock']))
        for r in self.all('gone by'):
            m = self.minute(r['item']); late = [x for x in R if (x['dt'] or 0) > m and any(isin(u[0], names(r['want'])) for u in x['u'])]; rep.ok(not late, '%s: after %s one of %s is still on the map, at %s' % (W, r['item'], r['want'], late and late[0]['clock']))
        e = R[-1]; rep.ok(e['ln'] == self.last and e['next'], '%s: at the end the box reads %s, Next %s' % (W, e['ln'], e['next'])); self.standing(rep, W, len(e['mk']))
        sec = C.seconds(R); lo, hi = span(self.want('length')); rep.ok(lo <= sec <= hi, '%s: the page takes %.0f s (%d to %d wanted)' % (W, sec, lo, hi))
        rep.note('%s: page %.0f s; opening %.1f s, zoom %.1f s; camera at %s; %s' % (W, sec, hold, zoom, mv, '; '.join(said)))

    def stops(self, R, rep, W):
        """SR-63: the clock never stands still by itself, but for the moment a force of `approach` comes on"""
        still = 0; may = [self.between(parts(r['want'])[0])[0] for r in self.all('approach')]
        for a, c in zip(R, R[1:]):
            still = still + 1 if c['ph'] == 'run' and c['t'] - a['t'] < 1e-9 and not (a['mv'] or c['mv']) and c['pl'] else 0
            if still == 5 and not any(abs(c['t'] - m) < 1 for m in may): rep.fail('%s: the clock stops at %s' % (W, c['clock']))
        return []

    def numbers(self, R, rep, W):
        first = {}; big = {}; n = self.n
        for x in R:
            for q, s in zip(x['mk'], x['ms']): first.setdefault(int(q), x); big[int(q)] = max(big.get(int(q), 1), s)
        rep.ok(sorted(first) == list(range(1, n + 1)), '%s: numbers that came on: %s (1 to %d wanted)' % (W, sorted(first), n)); at = {q: R.index(x) for q, x in first.items()}
        order = sorted(at, key=lambda q: (at[q], q)); rep.ok(order == sorted(at), '%s: the numbers came on out of order: %s' % (W, order))
        for q, x in sorted(first.items()):
            st = x['ln']; rep.ok(st[q - 1] == 'cur' and 'cur' not in st[:q - 1] + st[q:] and 'pale' not in st[:q - 1], '%s: at number %d the box reads %s' % (W, q, st))
            rep.ok(abs(x['t'] - x['lm'][q - 1]) <= 1, '%s: number %d came on at %.1f, not %.1f' % (W, q, x['t'], x['lm'][q - 1]))
        rep.ok(all(v >= 1.8 for v in big.values()), '%s: a number did not grow as it came on: %s' % (W, big))
        gap = {'%d-%d' % (q, q + 1): round((at[q + 1] - at[q]) * C.STEP / 1000, 2) for q in range(1, n) if q in at and q + 1 in at}; rows = {r['item']: r for r in self.all('number gap')}
        for k, g in gap.items():
            r = rows.get(k) or rows.get(''); rep.ok(not r or g >= number(r['want']), '%s: numbers %s come on %.2f s apart (%s wanted, %s)' % (W, k, g, r and r['want'], r and r['guards']))
        return ['number gaps %s' % list(gap.values())]

    def approaches(self, R, rep, W):
        said = []
        for r in self.all('approach'):
            when, sec = parts(r['want'])[:2]; a, b = self.between(when); T = [x for x in R if any(u[0] == r['item'] and (u[3] or 0) > 0.02 for u in x['u'])]
            if not T or abs(T[0]['dt'] - a) > 0.6: rep.fail('%s: %s comes on at %s, not %s' % (W, r['item'], T and T[0]['clock'], when[:5]))
            else: rep.ok(T[0]['road'] or (len(T) > 1 and T[1]['road']), '%s: no road is drawn behind %s' % (W, r['item']))
            s = sum(1 for x in T if a + 1e-6 < x['dt'] < b) * C.STEP / 1000; lo, hi = span(sec); rep.ok(lo <= s <= hi, '%s: the approach takes %.1f s (%s wanted)' % (W, s, sec)); said.append('approach %.1f s' % s)
        return said

    def deployments(self, R, rep, W):
        said = []
        for r in self.all('deployment'):
            a, b = self.between(r['item']); sec, units = parts(r['want'])[:2]; k = 1 if 'by the second frame' in r['want'] else 0; D = [x for x in R if a - 1e-6 <= (x['dt'] or 0) < b]
            if rep.ok(len(D) > 1, '%s: no frame of the deployment of %s' % (W, r['item'])): gone = set(names(units)) - {u[0] for u in D[k]['u']}; rep.ok(not gone, '%s: at %s these have not come out of the column: %s' % (W, D[k]['clock'], sorted(gone)))
            s = len(D) * C.STEP / 1000; lo, hi = span(sec); rep.ok(lo <= s <= hi, '%s: the deployment of %s takes %.1f s (%s wanted)' % (W, r['item'], s, sec)); said.append('deployment %.1f s' % s)
        return said

    def steps(self, R, rep, W, size):
        """how far a symbol on the map moves in one frame (80 ms) while the camera stands: the most in each stretch the table names, against its limit"""
        rows = []
        for r in self.all('px a frame'):
            p = parts(r['want']); f = {q.split(' ')[0]: q for q in p[1:]}
            rows.append({'item': r['item'], 'px': float(p[0]), 'zoom': number(f['at']) if 'at' in f else None, 'only': f.get('only', '').split()[1:], 'not': f.get('not', '').split()[1:], 'when': None if r['item'] == 'the rest' else self.between(r['item']), 'most': (0,)})
        if not rows: return []
        w, h = size; run = [x for x in R if x['ph'] == 'run']; z = max((x['c'][2] for x in run), default=0)
        for a, c in zip(R, R[1:]):
            if c['ph'] != 'run' or a['mv'] or c['mv'] or c['dt'] is None: continue
            q = next((q for q in rows if q['when'] and q['when'][0] - 1e-6 <= c['dt'] <= q['when'][1]), None) or next((q for q in rows if not q['when']), None)
            if not q: continue
            A = {u[0]: u for u in a['u']}
            for u in c['u']:
                if u[0] not in A or not (-13 < u[1] < w + 13 and -10 < u[2] < h + 19) or (q['only'] and not isin(u[0], q['only'])) or isin(u[0], q['not']): continue
                q['most'] = max(q['most'], (((u[1] - A[u[0]][1]) ** 2 + (u[2] - A[u[0]][2]) ** 2) ** .5, u[0], c['clock']))
        for q in rows:
            lim = q['px'] * (max(1, 2 ** (z - q['zoom'])) if q['zoom'] else 1); rep.ok(len(q['most']) > 1, '%s: no symbol was drawn in %s' % (W, q['item']))
            rep.ok(q['most'][0] <= lim, '%s: %s moves %.1f px in a frame at %s (%s, %.0f allowed)' % ((W,) + (q['most'][1:2] or ('?',)) + q['most'][:1] + (q['most'][2:] or ('?',)) + (q['item'], lim)))
        return ['most px a frame: %s' % ', '.join('%s %.1f' % (q['item'], q['most'][0]) for q in rows)]

    def at_end(self, pg, rep, W, reloaded=False):
        """the page standing at its end, however it was reached: a reload keeps the reader's own view, so it is at no camera of the page's (sec -1)"""
        k = pg.evaluate('__wm.keyBox()'); st = [l['state'] for l in k['lines']]; sec = -1 if reloaded else len(self.V['cameras']) - 1; nx = pg.evaluate(NEXT)
        rep.ok(k['phase'] == 'run' and st == self.last and nx and k['sec'] == sec, '%s: at the end the page is in phase %s, the box reads %s, Next %s, camera %s (%d wanted)' % (W, k['phase'], st, nx, k['sec'], sec))
        self.standing(rep, W, len(k['marks'])); g = pg.evaluate(PANE)
        for r in self.all('gate at the end'): words, n = parts(r['want']); rep.ok(r['item'].lower() in g['text'].lower() and words in g['text'] and g['rows'] == number(n) and g['next'], '%s: %s at the end: %d rows, Next %s' % (W, r['item'], g['rows'], g['next']))
        if not self.all('gate at the end'): rep.ok(not g['rows'], '%s: a gate shows at the end' % W)
        for r in self.all('routes after'):
            Q = pg.evaluate(AFTER); bx = k['box']; ov = lambda a, b: a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]
            rep.ok(len(Q) == number(r['want']), '%s: the ending draws %d parts of its routes (%s wanted)' % (W, len(Q), r['want'])); rep.ok(not (bx and any(ov(q, bx) for q in Q)), '%s: a route of the ending runs under the box' % W)

    def standing(self, rep, W, n):
        for r in self.all('numbers at the end'): rep.ok(n == number(r['want']), '%s: %d numbers on the map at the end (%s wanted)' % (W, n, r['want']))

    def back(self, br, rep):
        pg, _ = self.open(br, more='#at=' + self.b['time']['end']); C.tick(pg, 10); self.at_end(pg, rep, 'Back'); pg.close()

    def play(self, br, rep, w, h):
        self.opening(br, rep, w, h); R, _, _, errs = C.recording(br, self.page, w, h, tail=self.tail); W = '%dx%d' % (w, h); rep.ok(not errs, '%s: page errors: %s' % (W, errs[:2])); self.judge(R, rep, W, (w, h))

    def quick(self, br, rep):
        self.play(br, rep, 1440, 900); self.back(br, rep); C.phone(br, self.page, rep, tail=self.tail, pane_lines=self.n)
        C.judge_aside(br, self.page, rep, self.T1, float(self.want('length alone')))
        if hasattr(self.own, 'quick'): self.own.quick(br, rep, self)

    def full(self, br, rep, argv):
        C.judge_aside(br, self.page, rep, self.T1, float(self.want('length alone')), full=True)
        for w, h in C.FULL_SIZES[1:]: self.play(br, rep, w, h)
        self.presenter(br, rep); self.again(br, rep); self.reader(br, rep); self.alone(br, rep)
        if hasattr(self.own, 'full'): self.own.full(br, rep, self)

    def presenter(self, br, rep):
        """it holds once, on the opening; Right goes in; then the battle plays to its end with no stop; and the page left there, as a reader leaves it"""
        pg, _ = self.open(br); pg.evaluate('__wm.presenter.set(true)'); self.begun(pg); C.tick(pg, 60); k = pg.evaluate('__wm.keyBox()')
        rep.ok(k['phase'] == 'hold' and k['held'], 'presenter: the opening does not hold (%s)' % k['phase']); pg.keyboard.press('ArrowRight'); C.tick(pg, 8); rep.ok(pg.evaluate('__wm.keyBox().phase') == 'zoom', 'presenter: Right on the opening does not go in')
        for _ in range(3000):
            C.tick(pg); pg.evaluate('REC()'); q = pg.evaluate('(()=>{const k=__wm.keyBox();return [k.t,k.playing]})()')
            if q[0] >= self.T1 - 1e-6 and not q[1]: break
        R = pg.evaluate('window.R'); stops = [x['clock'] for a, x in zip(R, R[1:]) if a['pl'] and not x['pl'] and x['t'] < self.T1 - 1e-6]
        rep.ok(not stops, 'presenter: the battle stopped at %s' % stops); C.tick(pg, 90); self.at_end(pg, rep, 'presenter'); pg.close()
        pg, _ = self.open(br); C.play(pg, self.page); C.tick(pg, 90); self.at_end(pg, rep, 'played to its end'); pg.close()

    def again(self, br, rep):
        """from the end, Start over; a reload of the end; the links of the table (Back itself: the quick tier, which the full tier runs first)"""
        pg, _ = self.open(br, more='#at=' + self.b['time']['end']); pg.evaluate("document.getElementById('restart').click()"); C.tick(pg, 6); k = pg.evaluate('__wm.keyBox()')
        rep.ok(k['phase'] == 'open' and len(k['forces']) == len(self.all('opening force')) and not k['marks'] and k['zoom'] <= number(self.want('opening zoom')), 'Start over: phase %s, zoom %.1f, %d forces' % (k['phase'], k['zoom'], len(k['forces'])))
        rep.ok(not pg.evaluate(PANE)['rows'], 'Start over: a gate is still in the pane')
        pg.evaluate('t=>{__wm.begin();__wm.setTime(t)}', self.T1); C.tick(pg, 60); pg.wait_for_timeout(700); C.tick(pg, 10); hs = pg.evaluate('location.hash'); pg.close()
        pg, _ = self.open(br, more=hs); C.tick(pg, 10); self.at_end(pg, rep, 'a reload of the end', reloaded=True); pg.close()
        for r in self.all('link'):
            pg, _ = self.open(br, more='#' + r['item']); k = pg.evaluate('__wm.keyBox()'); pg.close(); rep.ok(k['phase'] == 'open' and len(k['forces']) == len(self.all('opening force')), 'the link %s opens in phase %s with %d forces' % (r['item'], k['phase'], len(k['forces'])))

    def reader(self, br, rep):
        """a jump, a drag, the + button"""
        for r in self.all('jump') or [None]:
            pg, _ = self.open(br); t = self.minute(r['item']) if r else (self.T0 + self.T1) / 2; same = r and 'same zoom' in r['want']
            if same:   # play into the stretch the moment lies in
                self.begun(pg); on = max(self.minute(c['from']) for c in self.V['cameras'] if self.minute(c['from']) <= t) + 1
                for _ in range(3000):
                    C.tick(pg)
                    if pg.evaluate('(()=>{const k=__wm.keyBox();return k.t>=%f&&!k.moving})()' % on): break
            else: pg.evaluate('__wm.begin()')
            z0 = pg.evaluate('__wm.mv.map.getZoom()'); pg.evaluate('t=>__wm.setTime(t)', t); C.tick(pg, 45 if same else 60); k = pg.evaluate('__wm.keyBox()'); got = [m['n'] for m in k['marks']]
            if r: rep.ok(got in [[int(x) for x in q.split()] for q in parts(r['want'])[0].split(' / ')] and (not same or abs(k['zoom'] - z0) <= 0.02), 'a jump to %s shows numbers %s, zoom %.2f from %.2f' % (r['item'], got, k['zoom'], z0))
            pg.mouse.move(700, 600); pg.mouse.down(); pg.mouse.move(600, 560, steps=4); pg.mouse.up(); C.tick(pg, 3); c1 = pg.evaluate('__wm.keyBox().center'); C.tick(pg, 120); c2 = pg.evaluate('__wm.keyBox().center')
            rep.ok(abs(c1[0] - k['center'][0]) >= 1e-5, 'a drag did not move the map'); rep.ok(abs(c2[0] - k['center'][0]) <= 2e-5, 'after a drag the camera did not come back')
            pg.evaluate("document.getElementById('zin').click()"); C.tick(pg, 120); rep.ok(pg.evaluate('__wm.mv.map.getZoom()') >= k['zoom'] + 0.3, '+ does not bring the map closer'); pg.close()

    def alone(self, br, rep):
        """the page opened without the chapter"""
        pg, errs = C.open_stepped(br, self.page, 1440, 900, ''); k = pg.evaluate(ALONE); pg.close(); nm = self.want('names alone'); z = self.want('zoom alone')
        rep.ok(not k['k'] and not k['b'], 'opened without the chapter it has a box'); rep.ok(not errs, 'opened without the chapter: page errors: %s' % errs[:2])
        rep.ok(nm is None or sorted(k['l']) == sorted(x for x in nm.split('; ') if x != 'none'), 'opened without the chapter: the names on the map are %s, not %s' % (k['l'], nm)); rep.ok(z is None or k['z'] >= number(z), 'opened without the chapter: zoom %.1f (%s wanted)' % (k['z'], z))


def formats(rep):
    """every table, for tests/pages/formats.py: the files alone"""
    for p in pages(): r = C.Report(p); Table(p).formats(r); rep.extend(['%s: %s' % (p, x) for x in r.fails], ['%s: %s' % (p, x) for x in r.notes])


if __name__ == '__main__':
    a = sys.argv[1:]
    if not a or a[0] not in pages(): sys.exit('which page? The tables are: %s' % ', '.join(pages()))
    sys.exit(C.run(Table(a[0]), a[1:]))
