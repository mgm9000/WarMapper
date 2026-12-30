r"""The table of a chapter as a whole, tests/pages/tables/chapters/<chapter>.csv (29 Dec 2026, item 3 of the efficiency review, prompt 4): its pages in order, its gates, its course page, the
sizes and words that hold on all its pages. Run by check_table.py:

  python3 tests/pages/check_table.py greene-southern-campaign                the quick tier: the files, the course page, the length of the chain
  python3 tests/pages/check_table.py greene-southern-campaign --tier full    and the walk through its pages, the symbols drawn, the gates' scorecards

Asked of every chapter, with no row:
  - each page's Back names the page before, opened at its end, and its Next the page after, on its own view (SR-02, SR-04); the last leads to the start page; no clash drawn with its result;
    "Open the full battle" only where a row says so; presenter mode offered on every page; the start page lists the pages by their own titles;
  - the course page lists the chapter's pages, or its steps, in order, and every link opens (desktop and phone), each page in its chapter; no page says "preview" or shuts out search engines;
  - the walk, at three sizes: from the start page Next to the last page and Back to the first, each at its own opening, or at its end; Right at a battle's end opens the next page;
  - each gate's scorecard fits a pane of 200 to 420 px, with every word, and the pane of the real page at eight sizes (SR-35, D-387..D-396).
What no other chapter could be asked stays as code, in tests/pages/own/<chapter>.py: files(rep, table), quick and full(br, rep, table).
"""
import html as H, json, os, re
import catalog_pages, common as C
from table_rows import FILES, TABLES, Rows, names, number, parts, rows_in

FOLDER = os.path.join(TABLES, 'chapters')
ROWS = dict(FILES, **{   # True where every table must
    'title': True,             # want: the chapter's title on the course page
    'page': True,              # item: its place, 1, 2, 3; want: "<page>", then as needed "| named <words on the course page>", "| reading" (its reading line), "| alone too" (it opens without the chapter)
    'step': False,             # item: its place on the bar; want: "<page>", or "<page> view <n>"
    'gates': True,             # item: a page; want: "none", or its gates' ids, then as needed "at its start" or "at its end"
    'full battle': False,      # item: a page; want: the battle it offers to open in full
    'card': False,             # want: the address the main page's card opens
    'length': False,           # want: "at most <s> s": the pages played one after another
    'seconds': False,          # item: a page; want: its seconds as last measured: the quick tier plays only the pages a fix touched, and takes these for the others
    'one speed': False,        # item: a battle; want: "from <moment> | <px> px/s": each battle's symbols move, from there on, within a quarter of the first one's speed (the last measured: as `seconds`)
    'size': False,             # item: a size; want: the tracks that have it
    'never drawn as': False,   # want: sizes no force has
    'militia': False,          # want: the sizes militia may have
    'dragoons': False,         # want: the tracks whose sources say dragoons: these and no others (SR-73)
    'group sizes': False,      # item: a page; want: the sizes of its group symbols
    'never says': False,       # item: what; want: "<pattern> | <files, battle files, or texts: chapter, pages or page names>", then as needed "| not in <keys>" and "| but <pattern>"
    'still says': False,       # item: a page; want: words of its battle file
    'drawn': False,            # item: "<page> <address>"; want: "<name> <mark>; <name> <mark> militia": the size marks as drawn
    'marks': False,            # item: "<page> <address>"; want: every size mark on the map
    'militia frames': False,   # item: "<page> <address>"; want: "<n>", then as needed "| <n> on its own line": how many Militia frames the chapter draws; the page alone draws none
    'key': False,              # item: "<page> <address>"; want: "has: <words> | not: <words>"
    'not at the end': False,   # item: a page; want: words its pane must not show at its end
    'alone': False,            # item: a page; want: the links it offers without the chapter
})
SIZES = ((1440, 900), (1920, 1080), (390, 844))
PANES = ((1024, 768), (1280, 720), (1366, 768), (1440, 900), (1536, 864), (1920, 1080), (390, 844), (844, 390))
STATE = """(function(){var c=__wm.chapter(),nb=document.getElementById('nextb'),pn=document.getElementById('panel'),v=null;try{v=__wm.views()}catch(e){}
 return {path:location.pathname,search:location.search,hash:location.hash,link:__wm.link(),chapter:c.id,links:c.links.map(function(x){return x.kind+':'+x.id+(x.full?':full':'')}),gates:c.gates.map(function(x){return x.id}),gate:c.gate,presenter:c.presenter,
  nextb:nb?(nb.hidden?'hidden':nb.textContent):null,playing:document.documentElement.classList.contains('wm-playing'),views:v?{gate:!!v.gate,phase:v.phase,i:v.i}:null,vwnext:(document.getElementById('vwnext')||{}).textContent||'',pane:pn?pn.innerText.slice(0,2400):''}})()"""
SYM = """(function(){var o=[];document.querySelectorAll('text.ech:not(.in)').forEach(function(t){var g=t.parentNode,w=g.querySelector('.milw'),r=g.querySelectorAll('rect'),L=g.parentNode.querySelector('.ulab');
  r=r.length?r[r.length-1].getBoundingClientRect():null;var q=w?w.getBoundingClientRect():null;o.push({m:t.textContent,mil:!!w,lab:L?L.textContent:'',fits:!q||!r||(q.left>=r.left+1&&q.right<=r.right-1)})});return o})()"""
LINES = """(function(){var bad=[];document.querySelectorAll('.milw').forEach(function(w){var r=w.parentNode.querySelector('rect').getBoundingClientRect();
  document.querySelectorAll('#ov path').forEach(function(p){if(p.getAttribute('fill')==='none'||p.parentNode.getAttribute('fill')==='none'){var W=+p.getAttribute('stroke-width');if(!(W>=4&&W<=6.5)||p.getAttribute('stroke')!==w.style.fill)return;
    var n=p.getTotalLength(),m=p.getScreenCTM();for(var i=0;i<=40;i++){var a=p.getPointAtLength(n*i/40).matrixTransform(m);if(a.x>r.left+4&&a.x<r.right-4&&a.y>r.top+4&&a.y<r.bottom-4){bad.push(i);return}}}})});return bad.length})()"""
KEY = "(function(){var b=document.getElementById('okb');if(!b)return null;var k=document.querySelector('.okl');return k?k.textContent:''})()"
# a gate the page never shows (one at its first moment, where the clock cannot stop) is drawn from the chapter's own rows with the player's own markup
GATE = r"""(async a=>{const ch=await (await fetch('/chapters/'+a[0]+'.json')).json();const g=ch.playbacks.find(p=>p.page===a[1]).gates.find(g=>g.id===a[2]);
 const S=ch.sources,SD={US:'American',CR:'British'};const esc=x=>String(x==null?'':x).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
 const src=ids=>'<span class="chsrc">'+(ids||[]).map(id=>{const s=S[id];return esc(s?((s.author?String(s.author).split(',')[0]+', ':'')+(s.short||s.title||id)):id)}).join('; ')+'</span>';
 let h='<div class="chscw"><table class="chsc"><thead><tr><th>Side</th><th>Objective</th><th>Status</th><th>Why</th></tr></thead><tbody>';
 g.scorecard.forEach(r=>{h+='<tr><td class="chsd">'+esc(SD[r.side]||r.side)+'</td><td>'+esc(r.objective)+'</td><td><span class="chst">'+esc(r.status)+'</span></td><td>'+esc(r.why)+' '+src(r.sources)+'</td></tr>'});
 document.getElementById('panel').innerHTML='<h2>'+esc(g.title)+'</h2>'+h+'</tbody></table></div>';return g.scorecard.length})"""
SWEEP = r"""(W=>{const c=document.querySelector('#panel .chscw'),p=document.getElementById('panel');p.style.width=(W+30)+'px';p.style.maxWidth='none';c.style.width=W+'px';const t=c.querySelector('table'),cr=c.getBoundingClientRect();let worst=0;
 c.querySelectorAll('*').forEach(e=>{const r=e.getBoundingClientRect();worst=Math.max(worst,r.right-cr.right)});return {over:worst,sw:c.scrollWidth-c.clientWidth,rows:[...t.querySelectorAll('tbody tr')].map(r=>[...r.children].map(x=>x.textContent.trim().length))}})"""
REAL = r"""(()=>{const p=document.getElementById('panel'),t=document.querySelector('#panel table.chsc');if(!t)return null;const pr=p.getBoundingClientRect(),cs=getComputedStyle(p),tr=t.getBoundingClientRect();
 return {over:Math.round(tr.right-(pr.right-parseFloat(cs.paddingRight)-(p.offsetWidth-p.clientWidth))),scroll:p.scrollWidth-p.clientWidth}})()"""
READY = 'window.__wm&&__wm.chapter&&document.getElementById("panel").innerHTML.length>50'


def chapters(): return rows_in(FOLDER)
def read(*rel): return open(os.path.join(C.ROOT, *rel), encoding='utf-8').read()
def page_of(path): m = re.search(r'/playbacks/([^/]+)/', path); return m.group(1) if m else None


def strings(o, path=''):
    if isinstance(o, dict):
        for k, v in o.items(): yield from strings(v, path + '.' + k)
    elif isinstance(o, list):
        for i, v in enumerate(o): yield from strings(v, '%s[%d]' % (path, i))
    elif isinstance(o, str): yield path, o


def seen(page):
    """the words of a plain HTML page as a visitor reads them"""
    return H.unescape(re.sub(r'<[^>]+>', ' ', re.sub(r'(?s)<(style|script)[^>]*>.*?</\1>', ' ', page)))


class Chapter(Rows):
    ROWS = ROWS; folder = FOLDER

    def __init__(self, cid):
        super().__init__(cid); self.id = cid; self.doc = json.loads(read('chapters', cid + '.json')); self.by = {e['page']: e for e in self.doc['playbacks']}; self.tail = '?chapter=' + cid
        self.order = [parts(r['want'])[0] for r in self.all('page')]; self.flag = lambda w: [parts(r['want'])[0] for r in self.all('page') if w in parts(r['want'])[1:]]
        self.ends_on = {r['item']: None if r['want'] == 'none' or r['want'].endswith(' at its start') else names(r['want'].partition(' at its ')[0])[-1] for r in self.all('gates')}   # the gate each page ends on
        self.in_views = {p for p in self.order if p in self.by and (self.by[p].get('views') or C.battle(p).get('views'))}; self.course = os.path.join(*json.loads(read('courses', self.doc['course'], 'course.json'))['path'].split('/'), 'index.html')
        # the course page's links to the chapter's pages: its steps on the bar, or its pages
        self.stops = [('../../playbacks/%s/%s%s' % (s['page'], self.tail, '#vw=%d' % s['view'] if 'view' in s else '')) for s in self.doc.get('steps') or [{'page': p} for p in self.order]]

    # ---- the files ----------------------------------------------------------------------------------------------------------------------------------------------------------------
    def formats(self, rep):
        if not self.sound(rep) or not rep.ok(self.doc['order'] == self.order == catalog_pages.chapter(self.id), 'format: the chapter lists %s, the catalog %s, not the pages of the table in order' % (self.doc['order'], catalog_pages.chapter(self.id))): return
        full = {r['item']: r['want'] for r in self.all('full battle')}; last = self.order[-1]
        for i, p in enumerate(self.order):
            e = self.by[p]; L = e['links']; kinds = [(x['kind'], x.get('playback') or 'course') for x in L]; nxt = self.order[i + 1] if p != last else 'course'
            want = ([('previous', self.order[i - 1])] if i else []) + [('next', nxt)] + ([('battle', full[p])] if p in full else []); rep.ok(kinds == want, 'format: %s offers %s, not %s' % (p, kinds, want))
            for x in L:
                rep.ok(bool(x.get('full')) == (x['kind'] == 'battle' and p in full), 'format: %s offers "Open the full battle" (%s)' % (p, x.get('playback')))
                if x['kind'] == 'previous': end = C.battle(self.order[i - 1])['time']['end']; rep.ok(end.startswith(x.get('at') or '-'), 'format: %s: Back opens %s at %s, not at its end %s' % (p, x['playback'], x.get('at'), end))
                if x['kind'] == 'next': rep.ok(not x.get('at'), 'format: %s: Next carries an `at` (%s): the next page opens on its own view (SR-02, SR-04)' % (p, x.get('at')))
            rep.ok(p != last or L[[k for k, _ in kinds].index('next')].get('url') == '../../chapters/%s/' % self.id, 'format: the last page does not lead back to the chapter start page')
            rep.ok(not (e.get('clashes') or {}).get('result'), 'format: %s draws a clash with its result (SR-60)' % p); rep.ok((e.get('playback') or {}).get('presenter', {}).get('offer'), 'format: %s does not offer presenter mode' % p)
        rep.ok({r['item'] for r in self.all('gates')} == set(self.order), 'table: a row of gates for each page and no other')
        for r in self.all('gates'):
            if r['item'] not in self.by: continue
            ids, _, when = r['want'].partition(' at its '); t = C.battle(r['item'])['time']; got = [(g['id'], g['at']) for g in self.by[r['item']].get('gates') or []]
            rep.ok([g[0] for g in got] == [x for x in names(ids) if x != 'none'] and (not when or got[-1][1] == t[when]), 'format: the gates on %s are %s, not %s' % (r['item'], got, r['want']))
        self.start_page(rep); self.course_page(rep); self.published(rep); self.sizes(rep); self.words(rep); self.of_files(rep); self.mine('files', rep)
        got = ['%s%s' % (s['page'], ' view %d' % s['view'] if 'view' in s else '') for s in self.doc.get('steps') or []]; rep.ok(got == [r['want'] for r in self.all('step')], 'format: the bar reads %s' % got)
        for r in self.all('card'): rep.ok('href="%s"' % r['want'] in read('index.html'), "format: the main page's card does not open %s (%s)" % (r['want'], r['guards']))
        rep.note('format: %d pages; %d rows' % (len(self.order), len(self.rows)))

    def start_page(self, rep):
        page = read('chapters', self.id, 'index.html'); link = r'<li>\s*<a href="\.\./\.\./playbacks/([^/]+)/\?chapter=%s' % self.id
        if self.doc.get('steps'):   # its steps, each by its own title
            got = re.findall(link + r'(?:#vw=(\d+))?">(.*?)</a>', page); want = [(s['page'], str(s.get('view', '')), s['title']) for s in self.doc['steps']]; rep.ok([(p, v, H.unescape(t)) for p, v, t in got] == want, 'format: the start page lists %s' % got); return
        items = re.findall(link + r'">(.*?)<span>(.*?)</span>', page, re.S)
        rep.ok([i[0] for i in items] == self.order, 'format: the start page lists %s' % [i[0] for i in items])
        for p, t, s in items: b = C.battle(p); rep.ok(H.unescape(t).strip() == b['title'] and H.unescape(s).strip() == b.get('subtitle', ''), "format: the start page's entry for %s is not the page's own title and subtitle" % p)

    def section(self): m = re.search(r'(?s)id="chapter-%s".*?</section>' % self.id, read(self.course)); return m.group(0) if m else ''
    def course_page(self, rep):
        sec = self.section(); got = re.findall(r'href="([^"]+)"', sec); rep.ok(got == ['../../chapters/%s/' % self.id] + self.stops, 'course page: the section links %s, not the chapter and its pages in order' % got)
        t = re.search(r'<h4 class="ct"><a [^>]*>(.*?)</a>', sec); rep.ok(t and H.unescape(t.group(1)).replace('\u2019', "'") == self.want('title'), 'course page: the chapter is titled %r' % (t and t.group(1)))
        named = [x[6:] for r in self.all('page') for x in parts(r['want']) if x.startswith('named ')]
        if named: got = [H.unescape(x).replace('\u2019', "'") for x in re.findall(r'<p class="st">(.*?)</p>', sec)]; rep.ok(got == named, 'course page: the events are named %s' % got)
        if self.flag('reading'): got = [p for i, p in enumerate(self.order) if re.search(r'id="slot-%s".*?Reading: ' % p, sec.split('</li>')[i])]; rep.ok(got == self.flag('reading'), 'course page: reading lines on %s' % got)

    def published(self, rep):
        """no "preview" a visitor can read, no draft mark, open to search engines"""
        import draft_mark
        rep.ok(self.doc['noindex'] is False, 'published: the chapter file says noindex')
        for name, t in (('course page', read(self.course)), ('chapter start page', read('chapters', self.id, 'index.html'))): rep.ok('preview' not in seen(t).lower(), 'published: the %s still says "preview"' % name)
        for name, o in [('chapter file', self.doc)] + [(p, C.battle(p)) for p in self.order]:
            for path, x in strings({k: v for k, v in o.items() if k != 'sources'}): rep.ok(path.endswith(('.review', '.based_on')) or 'preview' not in x.lower(), 'published: %s%s still says "preview": %s' % (name, path, x[:80]))
        for rel in [('chapters', self.id, 'index.html')] + [('playbacks', p, 'index.html') for p in self.order]:
            t = draft_mark.strip(read(*rel)); rep.ok('name="robots" content="noindex"' not in t[:600] and 'PREVIEW' not in t and 'A preview for review' not in t, 'published: %s still reads as a preview' % '/'.join(rel))

    def sizes(self, rep):
        """D-291..D-300, SR-73: the size marks and arms of every force on the chapter's pages, with the chapter's own marks laid over them"""
        want = {t: r['item'] for r in self.all('size') for t in names(r['want'])}; no = names(self.want('never drawn as') or ''); mil = self.want('militia'); dr = self.want('dragoons')
        for p in self.order:
            b = C.battle(p); U = {u['id']: dict(u) for u in b['units']}; marks = ((self.by[p].get('playback') or {}).get('symbols') or {}).get('marks') or {}
            for u, m in marks.items():
                if rep.ok(u in U, 'format: %s: marks names %s, not a unit' % (p, u)): U[u].update(m)
            for t in b['tracks']:
                u = U[t['unit']]; e = marks.get(t['unit'], {}).get('echelon') or t.get('echelon') or u['echelon']; i = t['id']
                if u['branch'] == 'naval': continue
                rep.ok(e not in no, 'format: %s: %s is drawn with %s (D-292)' % (p, i, e)); rep.ok(i not in want or e == want[i], 'format: %s: %s is %s, not %s' % (p, i, e, want.get(i)))
                rep.ok(not mil or u['branch'] != 'militia' or e in names(mil), 'format: %s: militia %s has size %s (D-293)' % (p, i, e)); rep.ok(not dr or (u['branch'] == 'dragoons') == (i in names(dr)), 'format: %s: %s is %s (SR-73, D-452)' % (p, i, u['branch']))
            P = b['playback']; G = (P.get('groups') or []) + ((P.get('handoff') or {}).get('units') or [])
            for x in G: rep.ok(x.get('echelon') not in no, 'format: %s: the symbol %s is drawn with %s' % (p, x['label'], x.get('echelon')))
            for r in self.all('group sizes'): rep.ok(r['item'] != p or [x['echelon'] for x in G] == names(r['want']), 'format: %s: the group symbols are %s, not %s (%s)' % (p, [x['echelon'] for x in G], r['want'], r['guards']))

    def words(self, rep):
        for r in self.all('never says'):
            q = parts(r['want']); rx = re.compile(q[0]); where = q[1]; skip = next((names(x[7:]) for x in q[2:] if x.startswith('not in ')), ['sources']); but = next((re.compile(x[4:]) for x in q[2:] if x.startswith('but ')), None)
            if where in ('files', 'battle files'):   # as they are built: an exception stands within 40 letters
                for rel in [('chapters', self.id + '.json')] + [('playbacks', p, f) for p in self.order for f in (('battle.json', 'index.html') if where == 'files' else ('battle.json',))]:
                    t = read(*rel)
                    for m in rx.finditer(t): w = t[max(0, m.start() - 40):m.end() + 40]; rep.ok(but and but.search(w), 'words: %s says %s (%s): ...%s...' % ('/'.join(rel), r['item'], r['guards'], w))
                continue
            what = names(where.replace('texts: ', '').replace(',', ' ')); what = [p for w in what for p in (self.order if w == 'pages' else [w])]
            for p in what:
                for path, s in strings({k: v for k, v in (self.doc if p == 'chapter' else C.battle(p)).items() if k not in skip}): m = rx.search(s); rep.ok(not m or (but and but.search(s)), 'words: %s%s says %s (%s): %s' % (p, path, r['item'], r['guards'], m and s[max(0, m.start() - 50):m.end() + 50]))
        for r in self.all('still says'): rep.ok(r['want'] in read('playbacks', r['item'], 'battle.json'), 'words: %s has lost its %r (%s)' % (r['item'], r['want'], r['guards']))

    # ---- in the browser -----------------------------------------------------------------------------------------------------------------------------------------------------------
    def url(self, page, more='', chapter=True): return 'http://127.0.0.1:%d/playbacks/%s/%s%s' % (C.serve(), page, self.tail if chapter else '', more)

    def links_open(self, br, rep):
        """the course page on a desktop and a phone: every link of the section opens, each page in its chapter; and the pages that open without it still do"""
        base = 'http://127.0.0.1:%d/' % C.serve(); says = lambda pg: 'preview' in (pg.title() + pg.inner_text('body')).lower()
        for w, h in ((1440, 900), C.PHONE):
            pg = br.b.new_page(viewport={'width': w, 'height': h}); errs = []; pg.on('pageerror', lambda e: errs.append(str(e))); pg.goto(base + self.course.replace(os.sep, '/'))
            rep.ok(not says(pg), 'course page %d: "preview" is visible' % w); rep.ok(pg.evaluate('document.documentElement.scrollWidth<=window.innerWidth'), 'course page %d: wider than the window' % w)
            L = pg.eval_on_selector_all('#chapter-%s a[href]' % self.id, 'a=>a.map(x=>x.href)'); rep.ok(len(L) == 1 + len(self.stops), 'course page %d: %d links in the section, not %d' % (w, len(L), 1 + len(self.stops)))
            for url in L:
                pg.goto('about:blank'); r = pg.goto(url); short = url.split(base)[1]
                if not rep.ok(r is None or r.ok, '%d: %s does not open' % (w, short)): continue
                if '/playbacks/' in url: pg.wait_for_function(READY, timeout=90000); rep.ok(pg.evaluate('__wm.chapter().id') == self.id, '%d: %s did not open in the chapter' % (w, short))
                rep.ok(not says(pg), '%d: %s: "preview" is visible' % (w, short))
            for p in self.flag('alone too'):
                pg.goto(self.url(p, chapter=False)); pg.wait_for_function(READY, timeout=90000); rep.ok(not pg.evaluate('__wm.chapter().id'), '%d: %s without ?chapter= opened in a chapter' % (w, p))
                for x in C.battle(p).get('links', []): rel = x['url'].split('#')[0][6:] if x.get('url') else 'playbacks/%s/index.html' % x['playback']; rep.ok(os.path.exists(os.path.join(C.ROOT, rel)), '%s on its own: its %s link leads nowhere (%s)' % (p, x['kind'], rel))
            rep.ok(not errs, 'course page and its links at %d: page errors: %s' % (w, errs[:3])); pg.close()

    def chain(self, br, rep, pages=None):
        """how long the pages take one after another, and that the battles go at one speed: the pages named are played, the others as last measured. A change of app/ plays them all"""
        if not self.want('length'): return
        if pages is None or C.git('diff', '--name-only', 'origin/main', '--', 'app').strip(): pages = self.order
        import check_table
        tot = 0; how = []; speed = []; from_ = {r['item']: parts(r['want']) for r in self.all('one speed')}; old = {r['item']: number(r['want']) for r in self.all('seconds')}
        for p in self.order:
            play = p in pages or p not in old; R = C.recording(br, p, tail=self.tail)[0] if play else None; s = C.seconds(R) if play else old[p]; tot += s; how.append('%s %.0f s%s' % (p, s, '' if play else ' as measured'))
            if p in from_: speed.append((p, C.speed(R, check_table.of(p).minute(from_[p][0].replace('from ', '')), 1e9) if play else number(from_[p][1])))
        most = number(self.want('length')); rep.ok(tot <= most, 'the chain takes %.0f s (%.0f at the most): %s' % (tot, most, '; '.join(how)))
        for p, v in speed[1:]: rep.ok(0.75 <= v / max(1e-6, speed[0][1]) <= 1.25, "%s's battle moves at %.1f px/s, %s's at %.1f (within a quarter wanted, SC-14)" % (p, v, speed[0][0], speed[0][1]))
        rep.note('the chain %.0f s: %s; %s' % (tot, '; '.join(how), ', '.join('%s %.1f px/s' % x for x in speed)))

    def quick(self, br, rep, pages=None): self.links_open(br, rep); self.chain(br, rep, pages); self.mine('quick', br, rep)
    def pieces(self):
        """the full tier, cut so that no machine has all of it"""
        P = {'course page and length': lambda br, rep: (self.quick(br, rep), self.mine('full', br, rep)), 'walk': self.walk}
        if any(self.all(k) for k in ('drawn', 'marks', 'militia frames', 'key')): P['symbols'] = self.symbols
        if any(r['want'] != 'none' for r in self.all('gates')): P['scorecards'] = self.scorecards
        return P

    def to_end(self, pg, p):
        """the page at its end, its clock stopped (a page in views: step by step to its last view, or to the gate after it)"""
        if p in self.in_views:
            n = len(self.by[p].get('views') or C.battle(p)['views']); at = lambda: pg.evaluate('(()=>{const v=__wm.views();return [v.i,v.gateId]})()')
            for _ in range(2 * n + 2):   # a gate between two legs is not the end
                i, g = at()
                if (g == self.ends_on[p]) if self.ends_on[p] else (i == n - 1 and not g): break
                pg.evaluate("document.getElementById('vwnext').click()"); pg.wait_for_timeout(2500)
            if not self.ends_on[p]: pg.evaluate("i=>__wm.viewGo(i,'complete')", n - 1)
            pg.wait_for_timeout(1500); return
        pg.evaluate("document.getElementById('play').click()"); pg.wait_for_timeout(300)
        if pg.evaluate("document.documentElement.classList.contains('wm-playing')"): pg.evaluate("document.getElementById('play').click()")
        pg.evaluate('__wm.setTime(__wm.battle.T1)'); pg.wait_for_timeout(2500)

    def walk(self, br, rep):
        O, V, last = self.order, self.in_views, self.order[-1]; full = {r['item']: r['want'] for r in self.all('full battle')}; ends_on = self.ends_on
        def settle(pg, wait=5500): pg.wait_for_load_state('load'); pg.wait_for_timeout(wait)
        for w, h in SIZES:
            T = '%dx%d' % (w, h); errs = []; pg = br.b.new_page(viewport={'width': w, 'height': h}); pg.on('pageerror', lambda e: errs.append(str(e)))
            pg.goto('http://127.0.0.1:%d/chapters/%s/' % (C.serve(), self.id)); pg.wait_for_load_state('load'); n = len(pg.query_selector_all('li a')); rep.ok(n == len(self.stops), '%s: the start page links %d pages, not %d' % (T, n, len(self.stops)))
            with pg.expect_navigation(): pg.click('li a >> nth=0')
            settle(pg)
            for i, p in enumerate(O):   # forward
                s = pg.evaluate(STATE)
                if not rep.ok(page_of(s['path']) == p, '%s: Next led to %s, not %s' % (T, page_of(s['path']), p)): break
                rep.ok(s['chapter'] == self.id and self.tail[1:] in s['search'], '%s: %s opened without the chapter (%s)' % (T, p, s['search'])); at = re.search(r'[#&]at=([^&]+)', s['link']); start = C.battle(p)['time']['start']
                if p in V: rep.ok('vw=1' in s['hash'] or (s['views'] and s['views']['i'] == 0), '%s: %s did not open on View 1 (%s)' % (T, p, s['hash']))
                else: rep.ok(at and at.group(1).replace('%3A', ':').startswith(start), '%s: %s did not open at its own start %s (%s)' % (T, p, start, s['link'])); rep.ok(not s['playing'], '%s: %s was playing when it opened' % (T, p))
                want = (['previous:' + O[i - 1]] if i else []) + ['next:' + (O[i + 1] if p != last else 'course:' + self.id)] + (['battle:%s:full' % full[p]] if p in full else []); rep.ok(s['links'] == want, '%s: %s offers %s, not %s' % (T, p, s['links'], want)); rep.ok(s['presenter']['offer'], '%s: %s does not offer presenter mode' % (T, p))
                self.to_end(pg, p); e = pg.evaluate(STATE); rep.ok(e['gate'] == ends_on[p], '%s: %s ends on the gate %s (%s wanted)' % (T, p, e['gate'], ends_on[p])); rep.ok('full battle' not in e['pane'].lower(), '%s: %s at its end still offers the full battle' % (T, p))
                for r in self.all('not at the end'): rep.ok(r['item'] != p or r['want'] not in e['pane'], '%s: %s at its end still says %r (%s)' % (T, p, r['want'], r['guards']))
                if p == last:   # and from the last page to the start page
                    with pg.expect_navigation(): pg.evaluate("()=>{const v=document.getElementById('vwnext'),b=document.getElementById('nextb');(v||b).click()}")
                    rep.ok('/chapters/%s/' % self.id in pg.url, '%s: Next at the end of %s opened %s, not the start page' % (T, p, pg.url)); break
                rep.ok('NEXT IN THIS CHAPTER' in e['pane'].upper() or e['gate'] is not None or (p in V and 'Next' in e['vwnext']), '%s: %s at its end offers no Next in the pane' % (T, p)); rep.ok(p in V or e['nextb'] not in (None, 'hidden'), '%s: %s at its end has no Next button on the map (%s)' % (T, p, e['nextb']))
                with pg.expect_navigation(): pg.evaluate("n=>{const v=document.getElementById('vwnext');if(v){v.click();return}const b=document.getElementById('nextb');if(b&&!b.hidden)b.click();else document.querySelector('.cbl.on [data-lnk=\"'+n+'\"]').click()}", O[i + 1])
                settle(pg)
            for p in [p for p in O if p not in V and p != last]:   # presenter mode: Right at a battle's end goes on
                pg.goto(self.url(p)); settle(pg); pg.evaluate('__wm.presenter.set(true)'); c = pg.evaluate('__wm.chapter().presenter'); rep.ok(c['offer'] and c['on'] and c['points'] > 0, '%s: presenter mode on %s: %s' % (T, p, c)); self.to_end(pg, p)
                with pg.expect_navigation(): pg.keyboard.press('ArrowRight')
                settle(pg, 2500); got = page_of(pg.evaluate('location.pathname')); rep.ok(got == O[O.index(p) + 1], '%s: Right at the end of %s opened %s' % (T, p, got))
            pg.goto(self.url(last)); settle(pg)
            for i in range(len(O) - 1, 0, -1):   # Back, each at the earlier page's end
                p, prev = O[i], O[i - 1]; end = C.battle(prev)['time']['end']; there = "p=>!!document.querySelector('[data-lnk=\"'+p+'\"]')"
                if not pg.evaluate(there, prev): pg.evaluate('__wm.setTime(__wm.battle.T0)'); pg.wait_for_timeout(1500)   # a gate holds the pane: the reader moves the clock off the end to see Back
                if not rep.ok(pg.evaluate(there, prev), '%s: %s offers no Back to %s' % (T, p, prev)): break
                with pg.expect_navigation(): pg.evaluate("p=>document.querySelector('[data-lnk=\"'+p+'\"]').click()", prev)
                settle(pg, 7000); s = pg.evaluate(STATE)
                if not rep.ok(page_of(s['path']) == prev, '%s: Back from %s led to %s, not %s' % (T, p, page_of(s['path']), prev)): break
                rep.ok(s['chapter'] == self.id, '%s: Back to %s dropped the chapter' % (T, prev))
                if prev in V:   # a page in views opens on a view, whatever moment the link names: its last where the bar holds the chapter's steps, else its first
                    if self.doc.get('steps'): n = len(self.by[prev].get('views') or C.battle(prev)['views']); rep.ok(s['views'] and s['views']['i'] == n - 1, '%s: Back to %s does not open its last view' % (T, prev))
                    continue
                rep.ok(end[:10] in s['hash'].replace('%3A', ':'), '%s: Back to %s opens at %s, not its end %s' % (T, prev, s['hash'], end)); rep.ok(s['gate'] is not None or s['nextb'] not in (None, 'hidden'), '%s: Back to %s did not land at its end (gate %s, Next %s)' % (T, prev, s['gate'], s['nextb']))
                rep.ok(s['gate'] is not None or 'NEXT IN THIS CHAPTER' in s['pane'].upper(), '%s: Back to %s: its Next is not offered in the pane' % (T, prev))
            rep.ok(not errs, '%s: page errors: %s' % (T, sorted(set(errs))[:3])); pg.close()
        pg = br.b.new_page(viewport={'width': 1440, 'height': 900}); net = []; pg.on('request', lambda r: net.append(r.url))
        for r in self.all('alone'):   # without ?chapter= a page reads no chapter file and keeps its own links and no gate
            net.clear(); pg.goto(self.url(r['item'], chapter=False)); settle(pg, 4500); s = pg.evaluate(STATE); rep.ok(s['chapter'] is None and not s['gates'] and sorted(s['links']) == sorted(names(r['want'])), '%s alone: chapter %s, gates %s, links %s (%s wanted)' % (r['item'], s['chapter'], s['gates'], s['links'], r['want']))
            rep.ok(not any('chapters/' in u for u in net), '%s alone read a chapter file' % r['item'])
        pg.close()

    def symbols(self, br, rep):
        """the size marks, the Militia frames and the key as they are drawn"""
        shown = {}
        def look(w, h, item, chapter=True):
            k = (w, item, chapter)
            if k not in shown:
                page, _, at = item.partition(' '); errs = []; pg = br.b.new_page(viewport={'width': w, 'height': h}); pg.on('pageerror', lambda e: errs.append(str(e))); pg.goto(self.url(page, at, chapter)); pg.wait_for_timeout(4500); T = '%dx%d %s%s' % (w, h, item, '' if chapter else ' alone')
                shown[k] = (T, pg.evaluate(SYM), pg.evaluate(LINES), pg.evaluate(KEY)); pg.close(); rep.ok(not errs, '%s: page errors: %s' % (T, errs[:2]))
                for x in shown[k][1]: rep.ok(x['fits'], '%s: the word Militia runs out of its frame (%s)' % (T, x['lab']))
            return shown[k]
        for w, h in SIZES:
            for r in self.all('drawn'):
                T, S, _, _ = look(w, h, r['item'])
                for q in r['want'].split(';'):
                    lab, m, mil = re.fullmatch(r'\s*(.+?) ([XI]+)( militia)?\s*', q).groups(); hit = [x for x in S if x['lab'].startswith(lab)]; rep.ok(hit and all(x['m'] == m and x['mil'] == bool(mil) for x in hit), '%s: %s is %s, not %s%s (%s)' % (T, lab, hit or 'not there', m, mil or '', r['guards']))
            for r in self.all('marks'): T, S, _, _ = look(w, h, r['item']); got = sorted(x['m'] for x in S); rep.ok(got == sorted(names(r['want'])), '%s: the size marks are %s, not %s' % (T, got, r['want']))
            for r in self.all('militia frames'):
                T, S, o, _ = look(w, h, r['item']); m = [x for x in S if x['mil']]; q = parts(r['want']); rep.ok(w <= 1000 or len(m) >= number(q[0]), '%s: %d militia symbols, not %s' % (T, len(m), q[0])); rep.ok(not [x for x in m if x['m'] not in ('', 'II')], '%s: a militia symbol with a size other than II: %s' % (T, m))
                rep.ok(o <= (number(q[1]) if len(q) > 1 else 0), '%s: %d militia frames lie on their own line' % (T, o)); T, S, _, _ = look(w, h, r['item'], False); rep.ok(not any(x['mil'] for x in S), '%s: a Militia frame is drawn' % T)
            for r in self.all('key'):
                T, _, _, k = look(w, h, r['item'])
                for q in parts(r['want']): has, x = q.split(': ', 1); rep.ok(k is not None and (x in k) == (has == 'has'), '%s: the key reads %r (%s: %s; %s)' % (T, k, has, x, r['guards']))

    def scorecards(self, br, rep):
        """every gate's scorecard, in panes of 200 to 420 px and on the real page; a page opened alone has none"""
        def opened(page, w, h):
            pg = br.b.new_page(viewport={'width': w, 'height': h}); errs = []; pg.on('pageerror', lambda e: errs.append(str(e))); pg.route('**/*', lambda r: r.continue_() if '127.0.0.1' in r.request.url or r.request.url[:5] in ('data:', 'blob:') else r.abort())
            pg.clock.install(time=1797700000000); pg.goto(self.url(page)); pg.wait_for_function('window.__wm&&__wm.mv&&document.getElementById("panel").innerHTML.length>50', timeout=60000); pg.wait_for_timeout(700); pg.clock.pause_at(1797700060000); pg.clock.run_for(400); pg.evaluate('__wm.mv.kick()'); pg.clock.run_for(200)
            if pg.evaluate("document.querySelector('.stage').classList.contains('nopane')"): pg.evaluate("document.getElementById('bpane').click()"); pg.clock.run_for(400)
            return pg, errs
        def reach(pg, page, g):
            if page not in self.in_views: pg.evaluate('__wm.setTime(1e12)')
            else:
                a = pg.evaluate("g=>{const v=__wm.views(),m=(v.midGates||[]).find(x=>x.id===g);return m?m.after:-v.n}", g); pg.evaluate("i=>__wm.viewGo(i,'complete')", abs(a))
                if a >= 0: pg.evaluate('__wm.viewNext()')
            pg.evaluate('__wm.mv.kick()'); pg.clock.run_for(300)
        for r in self.all('gates'):
            ids, _, when = r['want'].partition(' at its '); page = r['item']
            for g in [x for x in names(ids) if x != 'none']:
                pg, errs = opened(page, 1600, 1000); pg.evaluate(GATE, [self.id, page, g]) if when == 'start' else reach(pg, page, g); first = None
                if rep.ok(pg.evaluate("!!document.querySelector('#panel .chscw table.chsc')"), '%s: the scorecard is not a table inside .chscw' % g):
                    for W in range(200, 421, 10):
                        q = pg.evaluate(SWEEP, W); first = first or q['rows']; rep.ok(q['rows'] == first, '%s at %d px: the text of a cell changed' % (g, W)); rep.ok(q['over'] <= 1 and q['sw'] <= 0, '%s at %d px: it reaches %.0f px past the right edge, wrapper scrolls %d px' % (g, W, max(q['over'], 0), q['sw']))
                rep.ok(not errs, '%s: page errors %s' % (g, errs[:2])); pg.close()
                for w, h in PANES if when != 'start' else ():
                    pg, errs = opened(page, w, h); reach(pg, page, g); m = pg.evaluate(REAL)
                    if rep.ok(m, '%dx%d %s: no scorecard on the page' % (w, h, g)): rep.ok(m['over'] <= 1 and m['scroll'] <= 0, '%dx%d %s: the table reaches %d px past the pane, the pane scrolls %d px' % (w, h, g, m['over'], m['scroll']))
                    rep.ok(not errs, '%dx%d %s: page errors %s' % (w, h, g, errs[:2])); pg.close()
        for p in self.flag('alone too'): pg = br.b.new_page(viewport={'width': 1440, 'height': 900}); pg.goto(self.url(p, chapter=False)); pg.wait_for_function(READY, timeout=90000); pg.wait_for_timeout(1500); rep.ok(not pg.evaluate("!!document.querySelector('table.chsc,.chscw')"), '%s alone has a scorecard' % p); pg.close()
