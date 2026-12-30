r"""The table of a page in views or in legs (29 Dec 2026, item 3 of the efficiency review, prompt 4): a lead-up, a campaign, an aftermath. Run by check_table.py:

  python3 tests/pages/check_table.py greene-carolina-campaign                the quick tier: the files (no browser), the page played through at 1440x900, a phone
  python3 tests/pages/check_table.py greene-carolina-campaign --tier full    and two more sizes, Back, presenter mode, the gates, the event buttons, the page alone

A page in views waits for Next at the end of each; a page in legs (a row `box after a leg`) runs on by itself. A line is named by its view and its number, 2.5, or by its place in the box,
"view 1, line 1". Moments are seconds from the start of a view. ROWS says what a table may ask.

Asked of every one, with no row (the rule each holds to):
  - the files: as many views as the table numbers; each view's lines numbered from 1, each with its sources and none named in the box; the format's own rules; views that a chapter gives are not
    in the page's own file (SR-72); an unnumbered line of kind plain only where a row says so;
  - played from the chapter: every view seen; every number once, in order, growing, its line lit, the last one to the end; nothing under the box, at any frame and at each view's end (SR-66); no force, number, plan arrow or line
    drawn while the camera eases; the clock still while the camera moves (SR-58), and no halt over 0.3 s while a force is on the move (SR-65); the lit line in the visible part of the box; no
    leader line on a wide screen; in a page that waits, the camera still while a view plays;
  - Back: each view as it was, whole, at its own camera; presenter mode waits for Right; the steps on the bar; a phone (SR-24): no box, a card, no source lines; the event buttons (D-498, SR-74);
    a page whose views come from its chapter has none alone (SR-72); no page error.
What no other page could ask stays as code, in tests/pages/own/<page>.py. The hooks: files(rep, table); played(R, L, rep, W, table), with the records and each view's; back(z, rep, W, table) after
each Back; quick and full(br, rep, table); and, for a page cut for GitHub's machines, PIECES = {name: f(br, rep, table)}.
"""
import copy, json, math, os, re
import common as C, event_buttons, routes
from table_rows import FILES, TABLES, Rows, edit, entries, names, number, parts, sheets, span

ROWS = dict(FILES, **routes.ROWS, **{   # True where every table must
    'opened': True,             # the chapter that opens the page
    'numbers': True,            # want: the numbers drawn on the map, view by view: "none; 1-4 6; 1-8"
    'length': True,             # want: "<a> to <b>": the page's seconds from the chapter
    'next at the end': True,    # want: what the bar offers at the end of the last view
    'gates': True,              # want: the ids of the page's gates, or none
    'line': False,              # item: a line; want, as needed: "words: <all of them> | has: <some of them> | plain | tie: <ids> | sources: <ids> | icons: <n>"
    'number place': False,      # item: a line; want: "<place> | [lon, lat] | <m> m | <its tie>", then as needed "| <m> m off" (the mark itself stands off the place) and "| clear" (of every name): SR-75
    'box after a leg': False,   # want: "2 s | fades over 0.5 s": a page in legs: how long a leg's box stays after its last number
    'view length': False,       # item: a view; want: "<a> to <b> s" that it plays
    'beats': False,             # item: a view; want: the seconds between its numbers, "2; 2; 2; 4"
    'number at': False,         # item: a line; want: the second at which its number comes on
    'number stands grown': False,  # item: a view; want: "<a> to <b> s | at least <n>": how long a number stands enlarged, and how many do
    'clashes together': False,  # item: a line; want: "<s> s after <number> | <s> s before <number> | <clashes>": they come on the map together, with no number
    'ride': False,              # item: a view; want: "<unit> | still at most <s> s | arrow ahead": a ride with no halt, the arrow ahead of it all the way
    'plan arrows': False,       # item: a view; want: how many are drawn as each number comes on, "0; 1; 2", then as needed "| at the end <ids>"
    'plans together': False,    # item: a line; want: plans that come on with its number and never one without the other
    'slow move': False,         # item: a view; want: "<a> to <b> s": after its last number the camera makes one move, so long
    'names at the end': False,  # item: a view; want: names drawn when it is over
    'names kept': False,        # item: a view; want: names that are still drawn at its end if they were at its start
    'place in view': False,     # item: a view; want: "<name> | [lon, lat]": named, and on the open map, when it is over
    'box': False,               # item: a view, or empty for all; want: "never scrolls", or "at most <px> px too long at <W>x<H>; ..."
    'loose edge': False,        # item: a view; want: a longitude its window must not be pinned to; the map drags east and west
    'gate': False,              # item: its id; want: "after <view> | <words of its box> | <words of the pane>"
    'pane event': False,        # item: an event's id; want: "<view> | <words>": pressed in the pane, it opens that view with its detail
    'tap': False,               # item: what is tapped on the map; want: "<view> | <words> / <or these>"
})
# a view as it starts to play, and as it stands at its end
STANDS = """(()=>{const c=%s,v=__wm.views(),b=document.getElementById('vwbox'),m=__wm.mv.map,z=m.getContainer().getBoundingClientRect(),S=(window.__more||{}).spots||{},at={};
 const R=e=>{const r=e.getBoundingClientRect();return [r.left-z.left,r.top-z.top,r.right-z.left,r.bottom-z.top]};for(const k in S){const p=m.project(S[k]);at[k]=[p.x,p.y]}
 return {under:c.under,box:c.box,w:c.w,h:c.h,i:v.i,gate:v.gate,next:(document.getElementById('vwnext')||{}).textContent||'',lines:v.lines.map(x=>x.state),n:v.lines.map(x=>x.n),
  over:b?b.scrollHeight-b.clientHeight:0,said:b?[...b.querySelectorAll('.vwl')].map(l=>[l.textContent.trim(),l.querySelectorAll('svg.oic').length]):[],
  marks:v.marks.map(x=>[x.n,x.r]),hits:v.hits.map(x=>[x.id,x.r]),plans:__wm.intents().map(x=>x.intent),at,names:[...document.querySelectorAll('svg text')].map(t=>[t.textContent,R(t)]).filter(x=>x[1][2]>x[1][0])}})()""" % C.CLEAR
STATE = """(()=>{const v=__wm.views(),c=document.getElementById('vwcard');return {i:v.i,phase:v.phase,gate:v.gate,gateId:v.gateId,op:v.op,lines:v.lines.map(x=>x.state),
 marks:[...new Set(v.marks.filter(q=>q.key.split(':')[0]===String(v.i)).map(q=>+q.n))].sort((a,b)=>a-b),card:c&&!c.hidden?c.textContent:null,box:(document.getElementById('vwbox')||{}).textContent||'',
 pane:document.getElementById('panel').textContent,next:(document.getElementById('vwnext')||{}).textContent||'',go:!!document.querySelector('#panel #gatego')}})()"""
STEPS = "[...document.querySelectorAll('#vwbar .vwsteps button')].map(q=>[q.getAttribute('data-vw')!=null?'v'+q.getAttribute('data-vw'):'g'+q.getAttribute('data-vg'),q.offsetTop])"
BACK = "document.getElementById('vwback').click()"
S = C.STEP / 1000


def counted(x):
    """"1-4 6" as [1, 2, 3, 4, 6]"""
    out = []
    for q in x.split(): a, _, b = q.partition('-'); out += [] if q == 'none' else range(int(a), int(b or a) + 1)
    return out


def chapter_steps(cid): return json.load(open(os.path.join(C.ROOT, 'chapters', cid + '.json'), encoding='utf-8')).get('steps') or []
def over(a, b): return a[0] < b[2] and a[2] > b[0] and a[1] < b[3] and a[3] > b[1]
def metres(a, b): return math.hypot((a[0] - b[0]) * 111320 * math.cos(math.radians((a[1] + b[1]) / 2)), (a[1] - b[1]) * 110900)


class Views(Rows):
    ROWS = ROWS

    def __init__(self, page):
        super().__init__(page); self.page = page; self.b = C.battle(page); self.chapter = self.want('opened'); self.tail = '?chapter=%s' % self.chapter
        self.e = entries(self.chapter).get(page) or {}; self.V = self.e.get('views') or self.b.get('views') or []; self.given = bool(self.e.get('views')); self.legs = bool(self.all('box after a leg'))
        self.drawn = [counted(x) for x in (self.want('numbers') or '').split(';')]; self.n = len(self.drawn); self.word = 'leg' if self.legs else 'View'
        self.num = [[l.get('number') for l in v['lines']] for v in self.V]; self.of_view = lambda check: [(int(r['item']) - 1, r) for r in self.all(check)]
        more = dict(getattr(self.own, 'MORE', {}), at_end=STANDS); more['spots'] = {q[0]: json.loads(q[1]) for r in self.all('place in view') for q in [parts(r['want'])]}; C.MORE[page] = more
        if hasattr(self.own, 'PIECES'): self.pieces = self.cut

    def root(self): return dict(self.e, views=self.V, page=self.b)
    def line(self, item):
        """the view's place and the line's, of "2.5" or "view 1, line 1" """
        m = re.fullmatch(r'view (\d+), line (\d+)', item)
        if m: return int(m.group(1)) - 1, int(m.group(2)) - 1
        v, n = (int(x) for x in item.split('.')); return v - 1, self.num[v - 1].index(n)

    # ---- the files ----------------------------------------------------------------------------------------------------------------------------------------------------------------
    def formats(self, rep):
        import battlefile
        if not self.sound(rep): return
        V = self.V
        if not rep.ok(len(V) == self.n, 'format: %d views (%d wanted)' % (len(V), self.n)): return
        for i, v in enumerate(V):
            N = [x for x in self.num[i] if x is not None]; rep.ok(N == list(range(1, len(N) + 1)) and set(self.drawn[i]) <= set(N), 'format: view %d numbers its lines %s, and the map draws %s' % (i + 1, N, self.drawn[i]))
            for k, l in enumerate(v['lines']):
                w = 'view %d, line %d' % (i + 1, k + 1); rep.ok(bool(l.get('sources')) or l.get('number') is None, 'format: %s has no source' % w); rep.ok(not re.search(r'\(S\d| S\d', l['text']), 'format: %s names a source in the box' % w)
                rep.ok(l['kind'] != 'plain' or any(self.line(r['item']) == (i, k) and 'plain' in parts(r['want']) for r in self.all('line')), 'format: %s is of kind plain, and no row of the table says so' % w)
        bad = battlefile.views_problems(dict(self.b, views=V)); rep.ok(not bad, 'format: the views break the format: %s' % '; '.join(bad[:4]))
        rep.ok(not self.given or not self.b.get('views'), "format: the page's own file carries the views its chapter gives it (SR-72)")
        got = [g['id'] for g in self.e.get('gates') or []]; rep.ok(got == [x for x in names(self.want('gates')) if x != 'none'] and not self.b.get('gates'), 'format: the gates are %s, not %s' % (got, self.want('gates')))
        for r in self.all('line'): self.a_line(r, rep)
        for r in self.all('number place'): self.a_place(r, rep)
        n = self.of_files(rep); said = routes.check(self, rep); self.mine('files', rep); rep.note('format: %d views, numbers %s; %d bad values refused%s' % (len(V), self.want('numbers'), n, said))

    def a_line(self, r, rep):
        try: i, k = self.line(r['item']); l = self.V[i]['lines'][k]
        except (IndexError, ValueError): rep.fail('format: there is no line %s' % r['item']); return
        for q in parts(r['want']):
            what, _, x = q.partition(': '); bare = l['text'].replace('**', '')
            ok = {'words': lambda: l['text'] == x or bare == x, 'has': lambda: x in l['text'] or x in bare, 'plain': lambda: l['kind'] == 'plain' and l.get('number') is None, 'tie': lambda: l['tie'] == [y.strip() for y in x.split(';')],
                  'sources': lambda: set(l['sources']) == set(names(x)), 'icons': lambda: True}[what]()
            rep.ok(ok, 'format: line %s is %s, not %s (%s)' % (r['item'], json.dumps({a: l.get(a) for a in ('kind', 'number', 'text', 'tie', 'sources')}, ensure_ascii=False), q, r['guards']))

    def place(self, r): q = parts(r['want']); return q[0], json.loads(q[1]), number(q[2]), q[3], next((number(x) for x in q[4:] if x.endswith(' off')), 0), 'clear' in q[4:]
    def a_place(self, r, rep):
        """SR-75: the number is tied to a mark the page draws, near the place its line names"""
        name, at, m, tie, _, _ = self.place(r); i, k = self.line(r['item']); l = self.V[i]['lines'][k]
        if not rep.ok(l['tie'] == [tie], 'format: line %s is tied to %s, not %s' % (r['item'], '; '.join(l['tie']), tie)) or not rep.ok(not tie.startswith('route:'), 'format: line %s is tied to a route' % r['item']): return
        W = sheets(); id_ = tie.replace('place:', ''); got = [q for sheet, key in (('Control places', 'cplace_id'), ('Clashes', 'clash_id'), ('Positions', 'pos_id')) for q in W[sheet] if q[key] == id_ and (sheet == 'Control places') == tie.startswith('place:')]
        if not rep.ok(got, 'format: line %s is tied to %s, which is nowhere' % (r['item'], tie)): return
        d = metres(at, (float(got[0]['lon']), float(got[0]['lat']))); most = max(m, float(got[0].get('coord_precision_m') or 0), 5000); rep.ok(d <= most, 'format: line %s (%s) is tied to %s, %.1f km from the place, beyond %.1f' % (r['item'], name, tie, d / 1000, most / 1000))

    def try_views(self, E):
        """the page's views with their settings edited: "2.beat_seconds = 0", through the exporter"""
        import export_battles as EB
        W = sheets(); st = json.loads(json.dumps({str(v['n']): {k: v[k] for k in EB.VIEW_KEYS if k in v} for v in self.V}))
        if self.given: st = {'from': 'legs'}; [edit(st, x) for x in E]; EB.chapter_views(self.page, self.b, W, st, []) if E else None; return
        [edit(st, x) for x in E]; EB.views(next(r for r in W['Playbacks'] if r['playback_id'] == self.page), W, st)

    def try_leg(self, E):
        import export_battles as EB
        W = sheets(); legs = [r for r in W['Summaries'] if r['playback_id'] == self.page and r['kind'] == 'leg']
        if E: EB.views({'playback_id': self.page}, W, {'1': json.loads(' ; '.join(E))}, rows=legs[:1], lines=[])

    # ---- the page, played -----------------------------------------------------------------------------------------------------------------------------------------------------------
    def open(self, br, w=1440, h=900, more='', **k): return C.open_stepped(br, self.page, w, h, self.tail + more, **k)

    def judge(self, R, rep, W, size, presenter=False):
        """one play-through from the chapter (the records of common.play), judged"""
        C.covered(R, rep, W, skip=lambda r: r.get('gate') is not None); C.eased_drawn(R, rep, W); C.halts(R, rep, W)
        rc = C.clock_while_camera(R); rep.ok(not rc, '%s: the clock runs while the camera moves (%d frames)' % (W, rc)); L = C.legs(R); last = R[-1]
        rep.ok(sorted(L) == list(range(self.n)), '%s: views seen %s (1 to %d wanted)' % (W, [k + 1 for k in sorted(L)], self.n)); on = self.numbers(R, L, rep, W)
        rep.ok(not any(r['x']['ld'] for r in R if r.get('x')), '%s: a leader line is drawn on a wide screen' % W)
        for v in L: self.lit_line(L[v], rep, '%s %s %d' % (W, self.word, v + 1))
        rep.ok(self.want('next at the end') in (last.get('nx') or ''), '%s: at the end the bar reads %r, not %s' % (W, last.get('nx'), self.want('next at the end')))
        if self.legs:
            stay, fade = parts(self.want('box after a leg')); C.box_after_last(R, rep, W, hold=None if presenter else number(stay), fade=number(fade))
            rep.ok((last.get('op') or 0) >= 0.99 and last.get('i') == self.n - 1, '%s: the last leg does not keep its box (leg %s, %s)' % (W, (last.get('i') or 0) + 1, last.get('op')))
        else: self.still(L, rep, W); self.ends(R, rep, W, size)
        for r in self.all('gate'): self.gate_seen(r, R, rep, W)
        if presenter: rep.ok(last['holds'] == list(range(self.n - 1)) and all(last['waited']), '%s: held at legs %s (once a leg but the last), waited for Right: %s' % (W, [k + 1 for k in last['holds']], last['waited'])); return
        said = self.timed(R, L, on, rep, W); self.mine('played', R, L, rep, W)
        sec = C.seconds(R); lo, hi = span(self.want('length')); rep.ok(lo <= sec <= hi, '%s: the page takes %.0f s (%d to %d wanted)' % (W, sec, lo, hi)); rep.note('%s: page %.0f s; %s' % (W, sec, said))

    def numbers(self, R, L, rep, W):
        """every number the table names comes on once, in order, and its line is lit; when each came on, in seconds of its view: [{number: s}]"""
        on = []
        for v in range(self.n):
            F = [r for r in L.get(v, []) if r.get('ph') != 'ease']; t = {}; lit = set(); T = '%s %s %d' % (W, self.word, v + 1)
            for i, r in enumerate(F):
                for q in r.get('mk') or []:
                    a, j = q.split(':')
                    if int(a) == v: t.setdefault(self.num[v][int(j)], round(i * S, 2))
                lit |= {self.num[v][j] for j, s in enumerate(r.get('ln') or []) if s == 'cur'}
            rep.ok(sorted(t) == self.drawn[v], '%s: numbers %s came on (%s wanted)' % (T, sorted(t), self.drawn[v])); order = sorted(t, key=lambda n: (t[n], n)); rep.ok(order == sorted(t), '%s: the numbers came on out of order: %s' % (T, order))
            two = sum(1 for a, b in zip(order, order[1:]) if t[b] - t[a] < 0.05); rep.ok(len(lit & set(t)) >= len(t) - two, '%s: %d of %d lines lit' % (T, len(lit & set(t)), len(t))); on.append(t)
            big = max((s for r in F for s in r.get('ms') or []), default=0); rep.ok(not t or big >= 1.8, '%s: the numbers do not grow as they come on (%.2f)' % (T, big))
        return on

    def lit_line(self, F, rep, T):
        """the line that is lit is inside the visible part of the box, 0.8 s after it changes; the box starts at its top (D-235..D-250)"""
        F = [r for r in F if r.get('x') and r.get('box')]
        if not F: return
        rep.ok(F[0]['x']['st'] <= 1, '%s: the box did not start at its top (%d px down)' % (T, F[0]['x']['st'])); last = None; since = 0
        for k, r in enumerate(F):
            x = r['x']; q = x.get('cur')
            if x['cn'] != last: last = x['cn']; since = k
            if q and (k - since) * S > 0.8 and (q[0] < -2 or q[1] > q[2] + 2): rep.fail("%s: line %d is lit and out of the box's view (%s)" % (T, x['cn'] + 1, [round(z) for z in q])); return

    def still(self, L, rep, W):
        for v in L:
            P = [r['c'] for r in L[v] if r.get('ph') == 'play']; rep.ok(not any(sum(abs(a - b) for a, b in zip(c, P[0])) > 1e-3 for c in P), '%s View %d: the camera moved while the view played' % (W, v + 1))

    def timed(self, R, L, on, rep, W):
        """what the table says of moments and lengths; what was measured"""
        said = []; near = lambda a, b: len(a) == len(b) and all(abs(x - y) <= 0.35 for x, y in zip(a, b)); frames = lambda v: [r for r in L.get(v, []) if r.get('ph') in ('play', 'end')]
        for v in range(self.n): t = sorted(on[v].values()); said.append('%d: %s' % (v + 1, [round(b - a, 1) for a, b in zip(t, t[1:])]))
        for v, r in self.of_view('view length'):
            s = sum(1 for x in L.get(v, []) if x.get('ph') == 'play') * S; lo, hi = span(r['want']); rep.ok(lo <= s <= hi, '%s View %d plays for %.0f s (%s wanted, %s)' % (W, v + 1, s, r['want'], r['guards'])); said.append('view %d plays %.0f s' % (v + 1, s))
        for v, r in self.of_view('beats'):
            t = sorted(on[v].values()); g = [round(b - a, 2) for a, b in zip(t, t[1:])]; rep.ok(near(g, [float(x) for x in r['want'].split(';')]), '%s View %d: numbers %s s apart (%s wanted, %s)' % (W, v + 1, g, r['want'], r['guards']))
        for r in self.all('number at'):
            v, k = self.line(r['item']); s = on[v].get(self.num[v][k]); rep.ok(s is not None and abs(s - number(r['want'])) <= 0.35, '%s: number %s comes on at %s s (%s wanted, %s)' % (W, r['item'], s, r['want'], r['guards']))
        for v, r in self.of_view('number stands grown'):
            G = {}; sec, least = parts(r['want']); lo, hi = span(sec)
            for i, x in enumerate(L.get(v, [])):
                for q, s in zip(x.get('mk') or [], x.get('ms') or []):
                    if s > 1.02: G.setdefault(q, []).append(i)
            for q, fr in sorted(G.items()): d = (fr[-1] - fr[0] + 1) * S; rep.ok(lo <= d <= hi, '%s View %d: number %s stands enlarged for %.2f s (%s wanted, %s)' % (W, v + 1, q, d, sec, r['guards']))
            rep.ok(len(G) >= number(least), '%s View %d: only %d numbers grew as they came on' % (W, v + 1, len(G)))
        for v, r in self.of_view('slow move'):
            E = [x for x in L.get(v, []) if x.get('ph') == 'end']; mv = [k for k, (a, c) in enumerate(zip(E, E[1:])) if max(abs(p - q) for p, q in zip(a['c'], c['c'])) > 1e-6]; lo, hi = span(r['want'])
            if rep.ok(mv, '%s View %d: no slow move after the last number' % (W, v + 1)): d = (mv[-1] - mv[0] + 1) * S; rep.ok(lo <= d <= hi and mv[-1] - mv[0] + 1 - len(mv) <= 2, '%s View %d: the slow move took %.1f s (one of %s wanted, %s)' % (W, v + 1, d, r['want'], r['guards'])); said.append('view %d moves %.1f s' % (v + 1, d))
        for r in self.all('clashes together'): self.together(r, frames, on, rep, W)
        for v, r in self.of_view('ride'): self.ride(v, r, L, rep, W)
        for v, r in self.of_view('plan arrows'):
            F = frames(v); q = parts(r['want']); got = [next(x['x']['it'] for x in F if any(m.split(':') == [str(v), str(self.num[v].index(n))] for m in x['mk'])) for n in sorted(on[v])]
            rep.ok(got == [int(x) for x in q[0].split(';')], '%s View %d: plan arrows by number %s (%s wanted, %s)' % (W, v + 1, got, q[0], r['guards']))
            if len(q) > 1: E = set(R[-1]['ends'].get(v, {}).get('plans', [])); rep.ok(E == set(names(q[1])[3:]), '%s View %d: the plan arrows at its end are %s, not %s' % (W, v + 1, sorted(E), q[1]))
        return '; '.join(said)

    def together(self, r, frames, on, rep, W):
        """clashes that come on together between two numbers, their line numbered in the box and not on the map"""
        v, _ = self.line(r['item']); after, before, ids = parts(r['want']); ids = set(names(ids)); F = frames(v); k = next((i for i, x in enumerate(F) if ids & set(x['x']['cl'])), None); T = '%s View %d' % (W, v + 1)
        if not rep.ok(k is not None, '%s: none of the clashes of line %s came on' % (T, r['item'])): return
        for q, sign in ((after, 1), (before, -1)):
            s, n = re.match(r'([\d.]+) s \w+ (\d+)', q).groups(); got = sign * (k * S - on[v].get(int(n), -99)); rep.ok(abs(got - float(s)) <= 0.35, '%s: the clashes of line %s come on %.2f s %s number %s (%s wanted, %s)' % (T, r['item'], got, q.split()[2], n, s, r['guards']))
        rep.ok(set(F[k + 1]['x']['cl']) >= ids, '%s: %d of the %d clashes of line %s come on together' % (T, len(ids & set(F[k + 1]['x']['cl'])), len(ids), r['item']))

    def ride(self, v, r, L, rep, W):
        """one unit's march through a view: it never stands still, and the arrow ahead of it is always there, about as long as its way in 2 s (SR-06, SR-07)"""
        unit, most = parts(r['want'])[:2]; F = [x for x in L.get(v, []) if x.get('ph') == 'play']; still = worst = 0; T = '%s View %d' % (W, v + 1)
        for a, c in zip(F, F[1:]):
            A = {u[0]: u for u in a['u']}; g = [u for u in c['u'] if u[0].startswith(unit) and u[0] in A]
            still = still + 1 if g and all(abs(u[1] - A[u[0]][1]) + abs(u[2] - A[u[0]][2]) < 0.05 for u in g) else 0; worst = max(worst, still)
        rep.ok(F and worst * S <= number(most) + 1e-9, '%s: %s stands still %.1f s on the way (%s, %s)' % (T, unit, worst * S, most, r['guards']))
        if 'arrow ahead' not in r['want']: return
        mid = [x['x'] for x in F][int(2.5 / S):-int(2 / S)]; miss = [round(k * S + 2.5, 1) for k, x in enumerate(mid) if not x['ar'] or x['ar'][0] < 12]
        if rep.ok(mid and not miss, '%s: no arrow ahead of %s at %s s' % (T, unit, miss[:6])):
            px = [x['ar'][0] for x in mid]; want = mid[0]['ar'][1]; sh = [q for x in mid for q in x['sh']]
            rep.ok(0.75 * want <= min(px) and max(px) <= want + 2, '%s: the arrow ahead is %d to %d px (about %d wanted)' % (T, min(px), max(px), want)); rep.ok(sh and 8 <= min(sh) and max(sh) <= want, '%s: the arrow drawn on the page is %s px (%d the whole of it)' % (T, sh and (min(sh), max(sh)), want))

    def ends(self, R, rep, W, size):
        """each view of a page that waits, as it stands at its end"""
        E, Z = R[-1]['ends'], R[-1]['starts']
        if not rep.ok(sorted(E) == list(range(self.n)), '%s: views that came to rest: %s' % (W, [k + 1 for k in sorted(E)])): return
        have = lambda e: {n for n, _ in e['names']}
        for v, e in E.items():
            T = '%s View %d at its end' % (W, v + 1); rep.ok(not e['under'], '%s: under the box: %s' % (T, e['under'][:5])); rep.ok('pale' not in [s for s, n in zip(e['lines'], e['n']) if n is not None], '%s: lines still pale' % T)
            rep.ok(sorted({int(n) for n, _ in e['marks']}) == self.drawn[v], '%s: the numbers on the map are %s' % (T, sorted({int(n) for n, _ in e['marks']}))); rep.ok(not e['gate'], '%s: a gate shows' % T)
            rep.ok(not self.drawn[v] or e['lines'][self.num[v].index(max(x for x in self.num[v] if x is not None))] == 'cur', '%s: its last line is not lit (%s)' % (T, e['lines']))
            for n, q in e['marks']: rep.ok(q[0] >= 0 and q[1] >= 0 and q[2] <= e['w'] and q[3] <= e['h'], '%s: number %s is not on the map' % (T, n))
        for v, r in self.of_view('names at the end'): miss = [n for n in r['want'].split('; ') if n not in have(E[v])]; rep.ok(not miss, '%s View %d at its end: %s not drawn (%s)' % (W, v + 1, ', '.join(miss), r['guards']))
        for v, r in self.of_view('names kept'): lost = [n for n in r['want'].split('; ') if n in have(Z[v]) and n not in have(E[v])]; rep.ok(not lost, '%s View %d at its end: %s no longer drawn (%s)' % (W, v + 1, ', '.join(lost), r['guards']))
        for v, r in self.of_view('place in view'):
            e = E[v]; n = parts(r['want'])[0]; x, y = e['at'][n]; rep.ok(n in have(e) and (not e['box'] or e['box'][2] + 10 < x) and 0 < x < e['w'] - 60 and 20 < y < e['h'] - 20, '%s View %d at its end: %s is not named on the open map (%d, %d; %s)' % (W, v + 1, n, x, y, r['guards']))
        for r in self.all('box'):
            for v in [int(r['item']) - 1] if r['item'] else E:
                lim = dict(reversed(re.search(r'(\d+) px too long at (\S+)', q).groups()) for q in r['want'].split(';')) if 'too long' in r['want'] else {}; most = float(lim.get(W, 0)); rep.ok(E[v]['over'] <= most, '%s View %d: the box is %d px too long (%d at most, %s)' % (W, v + 1, E[v]['over'], most, r['guards']))
        for r in self.all('line'):
            i, k = self.line(r['item'])
            for q in parts(r['want']):
                if q.startswith('icons: '): rep.ok(E[i]['said'][k][1] == number(q), '%s: line %s has %d icons (%s)' % (W, r['item'], E[i]['said'][k][1], q))
                if q.startswith('words: '): rep.ok(q[7:].replace('**', '') in E[i]['said'][k][0], '%s: line %s reads %r in the box' % (W, r['item'], E[i]['said'][k][0]))

    def gate_seen(self, r, R, rep, W):
        after = int(re.match(r'after (\d+)', r['want']).group(1)) - 1; g = [x for x in R if x.get('gate') == r['item']]
        if after < self.n - 1: rep.ok(g and g[0].get('i') == after, '%s: %s came %s, not after leg %d (%s)' % (W, r['item'], 'after leg %d' % ((g[0].get('i') or 0) + 1) if g else 'never', after + 1, r['guards']))

    def play(self, br, rep, w, h, presenter=False):
        R, _, _, errs = C.recording(br, self.page, w, h, tail=self.tail, presenter=presenter); W = '%dx%d%s' % (w, h, ' presenter' if presenter else ''); rep.ok(not errs, '%s: page errors: %s' % (W, errs[:2])); self.judge(R, rep, W, (w, h), presenter)

    # ---- the tiers ----------------------------------------------------------------------------------------------------------------------------------------------------------------
    def quick(self, br, rep):
        self.play(br, rep, 1440, 900); C.phone(br, self.page, rep, tail=self.tail)
        for r in self.all('plans together'): self.plans(br, rep, r)
        self.mine('quick', br, rep)

    def size(self, br, rep, w, h):
        if (w, h) != C.FULL_SIZES[0]: self.play(br, rep, w, h)
        if not self.legs and self.n > 1: self.back(br, rep, w, h)

    def walks(self, br, rep):
        """once, at 1440x900: the bar, Back and presenter mode, the gates, the pane, the numbers beside their places, the event buttons, a phone, the page alone"""
        self.legs_walk(br, rep) if self.legs else self.right(br, rep); self.gates(br, rep)
        if self.all('number place'): [self.places(br, rep, w, h) for w, h in ((1440, 900), (1920, 1080), C.PHONE)]
        event_buttons.views(br, rep, self.page, self.tail); event_buttons.phone(br, rep, self.page, self.tail)
        for i, v in enumerate(self.V):   # a link that names a day and a view (leg 1 plays as it opens, so on a slow machine it may have moved on)
            pg, errs = self.open(br, more='#at=%s&vw=%d' % (v['from'], i + 1)); s = self.state(pg, 45); drawn = pg.evaluate("document.getElementById('ov').innerHTML.length>200"); rep.ok((s['i'] == i or (self.legs and not i)) and drawn and not errs, 'a link to %s %d opens view %d, draws %s %s' % (self.word, i + 1, s['i'] + 1, drawn, errs[:1])); pg.close()
        if self.given:
            pg, errs = C.open_stepped(br, self.page, 1440, 900, ''); a = pg.evaluate('[__wm.views(),__wm.orientation.legs()]'); rep.ok(a == [None, self.n] and not errs, 'the page alone: views %r, legs %r (no views and its %d legs wanted) %s' % (a[0], a[1], self.n, errs[:1])); pg.close()

    def full(self, br, rep, argv=()):
        for w, h in C.FULL_SIZES: self.size(br, rep, w, h)
        self.walks(br, rep); self.mine('full', br, rep)

    def cut(self):
        """the full tier of a long page, cut so that no machine has all of it: each size, the walks, then the page's own pieces"""
        P = {'%dx%d' % C.FULL_SIZES[0]: lambda br, rep: (self.quick(br, rep), self.size(br, rep, *C.FULL_SIZES[0])), 'walks': lambda br, rep: (self.walks(br, rep), self.mine('full', br, rep))}
        for s in C.FULL_SIZES[1:]: P['%dx%d' % s] = lambda br, rep, s=s: self.size(br, rep, *s)
        for k, f in self.own.PIECES.items(): P[k] = lambda br, rep, f=f: f(br, rep, self)
        return P

    # ---- the walks ----------------------------------------------------------------------------------------------------------------------------------------------------------------
    def state(self, pg, frames=0): C.tick(pg, frames); return pg.evaluate(STATE)
    def whole(self, s, i): return s['i'] == i and s['phase'] == 'end' and not s['gate'] and s['marks'] == self.drawn[i] and 'pale' not in s['lines'] and s['op'] > 0.99
    def bar(self, pg, rep):
        """the steps of the bar: the views, and each gate after its view, on one row"""
        G = {int(re.match(r'after (\d+)', r['want']).group(1)): r['item'] for r in self.all('gate')}; want = [x for i in range(self.n) for x in ['v%d' % i] + (['g' + G[i + 1]] if i + 1 in G and i + 1 < self.n else [])] + (['v%d' % self.n] if self.n in G else [])
        got = pg.evaluate(STEPS); away = sum(1 for x in chapter_steps(self.chapter) if x['page'] != self.page); rep.ok(sum(1 for x in got if x[0] == 'gnull') == away, "the bar leads to %d steps on other pages, not %d" % (sum(1 for x in got if x[0] == 'gnull'), away)); got = [x for x in got if x[0] != 'gnull']; rep.ok([x[0] for x in got] == want or not got, "the bar's steps are %s, not %s" % ([x[0] for x in got], want)); rep.ok(len({x[1] for x in got}) <= 1, "the bar's steps take two rows"); return got

    def back(self, br, rep, w, h):
        """Back from the last view to the first: nothing drawn while the camera eases, each view whole at its own camera; and a drag moves the map past the edge of its sheet"""
        W = '%dx%d' % (w, h); L = C.legs(C.recording(br, self.page, w, h, tail=self.tail)[0]); own = {v: next((r['c'] for r in L[v] if r['ph'] == 'play'), L[v][-1]['c']) for v in L}
        pg, errs = self.open(br, w, h, '#vw=%d' % self.n); C.tick(pg, 30); pg.evaluate('q=>{window.__more=q}', dict({'points': [], 'names': []}, **{k: v for k, v in C.MORE[self.page].items() if k != 'at_end'}))
        for v in range(self.n - 2, -1, -1):
            pg.evaluate('window.R=[]'); pg.evaluate(BACK)
            for _ in range(63): C.tick(pg); pg.evaluate('REC()')
            B = pg.evaluate('window.R'); z = B[-1]; T = '%s Back to View %d' % (W, v + 1)
            if not rep.ok(z['i'] == v and not z['mv'], '%s: view %d, moving %s' % (T, z['i'] + 1, z['mv'])): break
            rep.ok(any(r['ph'] == 'ease' for r in B), '%s: the camera did not ease' % T); C.eased_drawn(B, rep, T); self.lit_line(B, rep, T); rep.ok(max(abs(a - b) for a, b in zip(z['c'], own[v])) < 0.02, "%s: the camera is not the view's own (%s, own %s)" % (T, z['c'], own[v]))
            rep.ok(not z['x']['fx'], '%s: a line of a move is drawn (%s)' % (T, sorted(z['x']['fx']))); rep.ok(sorted({self.num[v][int(q.split(':')[1])] for q in z['mk'] if q.startswith('%d:' % v)}) == self.drawn[v], '%s: the numbers are %s' % (T, z['mk'])); self.mine('back', z, rep, T)
        for v, r in self.of_view('loose edge'):
            pg.evaluate("i=>__wm.viewGo(i,'complete')", v); C.tick(pg, 45); west = pg.evaluate('__wm.mv.map.getBounds().getWest()'); rep.ok(abs(west - float(r['want'])) >= 0.01, '%s View %d: the window is pinned at %s (%s)' % (W, v + 1, r['want'], r['guards'])); went = []
            for dx in (-250, 400):
                a = pg.evaluate('__wm.mv.map.getCenter().lng'); pg.mouse.move(w // 2, h // 2); pg.mouse.down()
                for k in range(1, 9): pg.mouse.move(w // 2 + dx * k / 8, h // 2); C.tick(pg)
                pg.mouse.up(); C.tick(pg, 9); went.append(pg.evaluate('__wm.mv.map.getCenter().lng') - a)
            rep.ok(went[0] > 0.5 and went[1] < -0.8, '%s View %d: the map does not drag east and west (%s degrees)' % (W, v + 1, ['%.2f' % x for x in went]))
        rep.ok(not errs, '%s Back: page errors: %s' % (W, errs[:2])); pg.close()

    def right(self, br, rep):
        """presenter mode on a page that waits: Right goes view by view to the end of the last, with no gate, and then to the next page (SR-35)"""
        pg, errs = self.open(br); self.bar(pg, rep); pg.evaluate("__wm.presenter.set(true);__wm.viewGo(0,'play')")
        for v in range(self.n):
            for _ in range(1500):
                C.tick(pg); s = pg.evaluate('(()=>{const v=__wm.views();return [v.i,v.phase,v.gate,__wm.mv.map.isMoving()]})()')
                if s[0] == v and s[1] == 'end' and not s[3]: break
            if not rep.ok(s[0] == v and s[1] == 'end' and not s[2], 'presenter: %d Rights lead to view %d, %s, gate %s' % (v, s[0] + 1, s[1], s[2])): break
            if v < self.n - 1: pg.keyboard.press('ArrowRight')
        else:
            nxt = next((x.get('playback') for x in self.e['links'] if x['kind'] == 'next'), None)
            if nxt:   # and one Right more opens the next page
                with pg.expect_navigation(): pg.keyboard.press('ArrowRight')
                rep.ok('/playbacks/%s/' % nxt in pg.url and self.tail in pg.url, 'presenter: Right at the end of the last view opened %s, not %s in the chapter' % (pg.url, nxt))
        rep.ok(not errs, 'presenter: page errors: %s' % errs[:2]); pg.close()

    def legs_walk(self, br, rep):
        """presenter mode played through; Back; Back to the page before; an event of the pane; the card of a phone"""
        self.play(br, rep, 1440, 900, presenter=True)
        pg, errs = self.open(br); self.bar(pg, rep); pg.evaluate("__wm.viewGo(2,'complete')"); C.tick(pg, 45); pg.evaluate(BACK); s = self.state(pg, 45)
        rep.ok(self.whole(s, 1), 'Back from leg 3: not leg 2 whole (leg %d, %s, numbers %s, lines %s, box %.2f)' % (s['i'] + 1, s['phase'], s['marks'], s['lines'], s['op']))
        before = next((x.get('playback') for x in self.e['links'] if x['kind'] == 'previous'), None); pg.evaluate("__wm.viewGo(0,'complete')"); C.tick(pg, 45)
        bk = pg.evaluate("p=>[!document.getElementById('vwback').disabled,!!document.querySelector('#panel [data-lnk=\"'+p+'\"]')]", before); rep.ok(bk == [bool(before)] * 2, 'leg 1: Back to %s is not offered (bar %s, pane %s)' % (before, bk[0], bk[1]))
        for r in self.all('pane event'):
            v, words = parts(r['want']); pg.evaluate("e=>{const d=document.querySelector('#panel details.evs');if(d)d.open=true;const b=document.querySelector('#panel button[data-orev=\"'+e+'\"]');if(b)b.click()}", r['item']); s = self.state(pg, 45)
            rep.ok(s['i'] == int(v) - 1 and s['phase'] == 'end' and words in s['pane'], 'the pane: %s did not open leg %s with its detail (leg %d, %s)' % (r['item'], v, s['i'] + 1, s['phase']))
        for r in self.all('tap'):
            v, words = parts(r['want']); pg.evaluate("i=>__wm.viewGo(i,'complete')", int(v) - 1); C.tick(pg, 45)
            q = pg.evaluate("k=>{const h=__wm.views().hits.filter(x=>x.id===k)[0];if(!h)return null;const b=(document.querySelector('.wrap')||document.body).getBoundingClientRect();return [b.left+(h.r[0]+h.r[2])/2,b.top+(h.r[1]+h.r[3])/2]}", r['item'])
            if rep.ok(q, 'a tap: no %s on leg %s' % (r['item'], v)): pg.mouse.click(q[0], q[1]); s = self.state(pg, 15); rep.ok(any(x.strip() in s['pane'] for x in words.split(' / ')), 'a tap on %s did not show its detail' % r['item'])
        rep.ok(not errs, 'Back and the pane: page errors: %s' % errs[:2]); pg.close()
        pg, errs = self.open(br, *C.PHONE); pg.evaluate("__wm.viewGo(0,'play')"); s = self.state(pg, 10); rep.ok('Leg 1 of %d' % self.n in (s['card'] or ''), '390x844: the card does not name the leg (%r)' % s['card']); pg.close()

    def gates(self, br, rep):
        """a gate inside the page comes by itself after its leg, waits for Continue and keeps the leg's picture; the one at the end comes with Next; Back goes through it (SR-35)"""
        G = {int(re.match(r'after (\d+)', r['want']).group(1)) - 1: r for r in self.all('gate')}
        if not G:
            pg, errs = self.open(br); mg = pg.evaluate('__wm.views().midGates'); rep.ok(not mg, 'a gate inside the page that no row names: %s' % mg); pg.close(); return
        pg, errs = self.open(br)
        for v, r in sorted(G.items()):
            _, box, pane = parts(r['want']); g = r['item']
            if v < self.n - 1:
                pg.evaluate("i=>__wm.viewGo(i,'play')", v)
                for _ in range(800):
                    C.tick(pg)
                    if pg.evaluate('__wm.views().gateId'): break
                s = self.state(pg, 9)
                if not rep.ok(s['gateId'] == g, '%s never came after leg %d (%s)' % (g, v + 1, s['gateId'])): continue
                rep.ok(box in s['box'], "the box did not give way to %s's (%r)" % (g, s['box'][:60])); rep.ok(s['go'] and pane in s['pane'], 'the pane does not show %s with Continue' % g); rep.ok(s['i'] == v and s['marks'] == self.drawn[v], "%s does not keep leg %d's picture (leg %d, numbers %s)" % (g, v + 1, s['i'] + 1, s['marks']))
                rep.ok(self.state(pg, 29)['gateId'] == g, '%s did not wait for Continue' % g); pg.evaluate("document.querySelector('#panel #gatego').click()"); s = self.state(pg, 45); rep.ok(s['i'] == v + 1 and not s['gate'] and s['phase'] == 'play', 'Continue on %s did not play leg %d (leg %d, %s)' % (g, v + 2, s['i'] + 1, s['phase']))
                pg.evaluate("i=>__wm.viewGo(i,'complete')", v + 1); C.tick(pg, 45); pg.evaluate(BACK); s = self.state(pg, 19); rep.ok(s['gateId'] == g, 'Back from leg %d did not show %s (%s, leg %d)' % (v + 2, g, s['gateId'], s['i'] + 1))
                pg.evaluate(BACK); s = self.state(pg, 45); rep.ok(self.whole(s, v), 'Back from %s is not leg %d whole (gate %s, leg %d, %s, numbers %s)' % (g, v + 1, s['gateId'], s['i'] + 1, s['phase'], s['marks']))
                ph, _ = self.open(br, *C.PHONE); ph.evaluate("i=>__wm.viewGo(i,'complete')", v); C.tick(ph, 45); ph.evaluate('__wm.viewNext()'); s = self.state(ph, 19); title = next((x['title'] for x in self.e['gates'] if x['id'] == g), '?'); rep.ok(s['gate'] and title.split(':')[0].split(',')[0] in (s['card'] or ''), '390x844: the card does not name %s (%r)' % (g, s['card'])); ph.close()
            else:
                pg.evaluate("i=>__wm.viewGo(i,'complete')", v); s = self.state(pg, 63); rep.ok(self.whole(s, v), "the last leg's box did not stay (gate %s, box %.2f)" % (s['gateId'], s['op'])); pg.evaluate("document.getElementById('vwnext').click()"); s = self.state(pg, 19)
                rep.ok(s['gateId'] == g and box in s['box'], 'Next on the last leg did not show %s (%s)' % (g, s['gateId'])); rep.ok(pane in s['pane'] and 'Next page' in s['next'], '%s does not offer the next page (%r)' % (g, s['next']))
        rep.ok(not errs, 'the gates: page errors: %s' % errs[:2]); pg.close()

    def plans(self, br, rep, r):
        """plans that come on with one number, never one without the other"""
        v, k = self.line(r['item']); P = set(names(r['want'])); n = self.num[v][k]; pg, errs = self.open(br, more='#vw=%d' % (v + 1)); pg.evaluate("i=>__wm.viewGo(i,'play')", v); seen = []
        for _ in range(int(16 / S)): C.tick(pg); seen.append(pg.evaluate("n=>[__wm.views().marks.some(m=>+m.n===n),__wm.intents().map(x=>x.intent)]", n))
        rep.ok(P <= set(seen[-1][1]), 'plans: at the end of View %d the map shows %s' % (v + 1, seen[-1][1])); odd = [i for i, (m, on) in enumerate(seen) if len(P & set(on)) not in (0, len(P))]; rep.ok(not odd, 'plans: one shows without the other in %d frames (%s)' % (len(odd), r['guards']))
        first = next((i for i, (m, on) in enumerate(seen) if P & set(on)), None); rep.ok(first is not None and seen[min(first + 2, len(seen) - 1)][0], 'plans: they come on before number %s (%s)' % (r['item'], r['guards'])); rep.ok(not errs, 'plans: page errors: %s' % errs[:3]); pg.close()

    def places(self, br, rep, w, h):
        """SR-75, drawn: each number within 40 px of the place its line names, and those marked clear on no other number and no name"""
        W = '%dx%d' % (w, h); P = {self.line(r['item']): self.place(r) for r in self.all('number place')}; worst = 0; small = w < 600
        GET = """(()=>{const v=__wm.views(),m=__wm.mv.map,R=e=>{const r=e.getBoundingClientRect(),z=m.getContainer().getBoundingClientRect();return [r.left-z.left,r.top-z.top,r.right-z.left,r.bottom-z.top]};return {i:v.i,ph:v.phase,mv:m.isMoving(),
          m:v.marks.map(q=>[+q.key.split(':')[0],+q.key.split(':')[1],q.r]),names:[...document.querySelectorAll('#ov text.ulab, #ov text.opl')].map(e=>[e.textContent,R(e)])}})()"""
        pg, errs = self.open(br, w, h, '#map=rgn', hide=False)
        for v in range(self.n):
            pg.evaluate("i=>__wm.viewGo(i,'complete')", v); C.tick(pg, 60); s = pg.evaluate(GET); mine = [(k, q) for i, k, q in s['m'] if i == v]; rep.ok(s['i'] == v and len({k for k, _ in mine}) == len(self.drawn[v]), '%s: leg %d shows %d numbers of %d' % (W, v + 1, len(mine), len(self.drawn[v])))
            for k, q in mine:
                name, at, _, _, off, clear = P[(v, k)]; n = '%d.%s' % (v + 1, self.num[v][k]); x, y, m = pg.evaluate("a=>{const M=__wm.mv.map,p=M.project(a),q=M.unproject([p.x+100,p.y]);return [p.x,p.y,q.lng]}", at); px = math.hypot((q[0] + q[2]) / 2 - x, (q[1] + q[3]) / 2 - y); off = off / (metres(at, (m, at[1])) / 100); worst = max(worst, px - off)
                rep.ok(px <= (45 if small else 40) + off, '%s: number %s stands %.0f px from %s (SR-75)' % (W, n, px, name))
                if clear and not small: rep.ok(not any(over(q, o) for j, o in mine if j != k), '%s: number %s lies on another number' % (W, n)); on = [t for t, o in s['names'] if over(q, o)]; rep.ok(not on, '%s: number %s lies on the name %s' % (W, n, on))
        rep.ok(not errs, '%s: page errors: %s' % (W, errs[:2])); rep.note('%s: %d numbers beside the places they name (worst %.0f px)' % (W, len(P), worst)); pg.close()
