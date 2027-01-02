"""What every page check shares (21 Dec 2026, the check diet): the local server, the browser, the page's own clock, and the recording of a
page played through from the chapter.

A page check plays its page on the test's own clock, 80 ms a frame, as Fixes 14, 16, 19 and 23 measured it, so the seconds it reports are the
page's and not the machine's: a slow machine takes longer to run the check but measures the same page. With `hide`, the map's own drawing (the
base map under the symbols) is switched off while the clock is stepped: the symbols, numbers, boxes and camera are the page's, frame for frame
(tried on Cowpens, the campaign and the lead-up, 21 Dec 2026: no frame differs beyond what two runs of the same page differ by), and a frame
costs about a third. What the base map itself draws is checked in the full tier (check_preview.py's sea, frames, the pictures).
"""
import fnmatch, functools, http.server, json, os, re, socketserver, statistics, subprocess, sys, threading
import os, sys; sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); import fonts_ready  # noqa: E402,F401  every page opened here waits for its fonts
import catalog_pages  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
for _p in ('tools', 'pipeline', os.path.join('tests', 'preview'), os.path.join('tests', 'pages')):
    if os.path.join(ROOT, _p) not in sys.path: sys.path.insert(0, os.path.join(ROOT, _p))

CH = '?chapter=greene-southern-campaign'
CHAPTER_PAGES = catalog_pages.chapter('greene-southern-campaign')
STEP = 80                     # ms of the page's clock a frame
QUICK_SIZES = ((1440, 900),)  # the quick tier plays at 1440x900; a phone (390x844) is opened, not played
PHONE = (390, 844)
FULL_SIZES = ((1440, 900), (1920, 1080), (1280, 720))


def battle(p): return json.load(open(os.path.join(ROOT, 'playbacks', p, 'battle.json'), encoding='utf-8'))
def git(*a): return subprocess.run(['git'] + list(a), cwd=ROOT, capture_output=True).stdout


class Report:
    """What a check found: failures (the check fails) and notes (reported only)."""
    def __init__(self, name): self.name = name; self.fails = []; self.notes = []
    def fail(self, x): self.fails.append(x)
    def note(self, x): self.notes.append(x)
    def ok(self, cond, x):
        if not cond: self.fail(x)
        return cond
    def extend(self, fails, notes=()): self.fails += list(fails); self.notes += list(notes)
    def show(self):
        for n in self.notes: print('    ' + n)
        for f in self.fails[:80]: print('  FAIL ' + f)
        print('%s: %s' % (self.name, 'all kept' if not self.fails else '%d failure(s)' % len(self.fails)), flush=True)
        return not self.fails


_SERVERS = {}
def serve(root=ROOT):
    """One quiet local server per folder, for the whole run."""
    if root not in _SERVERS:
        class Q(http.server.SimpleHTTPRequestHandler):
            def log_message(self, *a): pass
        s = socketserver.ThreadingTCPServer(('127.0.0.1', 0), functools.partial(Q, directory=root)); s.daemon_threads = True
        threading.Thread(target=s.serve_forever, daemon=True).start(); _SERVERS[root] = s
    return _SERVERS[root].server_address[1]


class Browser:
    """One headless Chrome for the whole run (the checks used to start one each)."""
    def __init__(self):
        from playwright.sync_api import sync_playwright
        self._pw = sync_playwright().start()
        self.b = self._pw.chromium.launch(executable_path=os.environ.get('CHROME_BIN') or None)
    def close(self):
        try: self.b.close()
        finally: self._pw.stop()


HIDE = "(()=>{const m=__wm.mv.map;for(const l of m.getStyle().layers){try{m.setLayoutProperty(l.id,'visibility','none')}catch(e){}}})()"

# What a page draws, taken as it is drawn (the player calls __wmProbe once a drawing), and one record a frame.
INIT = r"""()=>{window.U=null;window.R=[];window.__mvWas=false;
 window.__wmProbe=o=>{window.U={t:o.t,u:o.units.map(u=>[u.id,u.x,u.y,u.cx,u.cy,u.pts,u.op])}};
 const over=(a,b,p)=>a[0]<b[2]-p&&b[0]<a[2]-p&&a[1]<b[3]-p&&b[1]<a[3]-p;
 window.MORE=(m,v)=>{const x={fx:{},at:{},pt:[],nm:[]},b=document.getElementById('vwbox'),c=b&&!b.hidden?b.querySelector('.cur'):null,z=m.getContainer().getBoundingClientRect();   // what the walks of the lead-up and the legs read (23 Dec 2026)
  document.querySelectorAll('g.vwfix').forEach(g=>{x.fx[g.getAttribute('data-route')]=[+g.getAttribute('opacity'),Math.round(g.querySelector('path').getTotalLength())]});
  x.it=document.querySelectorAll('g.intent').length;x.cl=v.hits.filter(h=>/^C:/.test(h.id)).map(h=>h.id.slice(2));
  const A=__wm.arrows();x.na=A.length;const a=A.filter(q=>q.ahead)[0];x.ar=a?[a.px,a.want,a.step]:null;
  x.sh=[].map.call(document.querySelectorAll('g.vwahead'),g=>Math.round(g.querySelectorAll('path')[2].getTotalLength()));
  x.ld=!!document.querySelector('g.vwlead');x.st=b?b.scrollTop:0;x.cn=v.lines.map(l=>l.state).indexOf('cur');
  if(c){const p=b.getBoundingClientRect(),q=c.getBoundingClientRect();x.cur=[q.top-p.top,q.bottom-p.top,p.height]}
  (window.U?U.u:[]).forEach(u=>{x.at[u[0]]=[u[3],u[4]]});
  (window.__more.points||[]).forEach(q=>{const p=m.project(q);x.pt.push([p.x,p.y])});
  const W=window.__more.names||[];if(W.length)document.querySelectorAll('svg text').forEach(t=>{if(W.indexOf(t.textContent)>=0){const q=t.getBoundingClientRect();if(q.width)x.nm.push([t.textContent,[q.left-z.left,q.top-z.top,q.right-z.left,q.bottom-z.top]])}});
  return x};
 window.REC=()=>{const m=__wm.mv.map,c=m.getCenter(),k=__wm.keyBox(),v=__wm.views(),U=window.U;
  const r={c:[c.lng,c.lat,m.getZoom()],u:U?U.u.map(x=>[x[0],x[1],x[2],x[6]]):[],dt:U?U.t:null,bad:[]};
  if(k){r.kb=1;r.t=k.t;r.ph=k.phase;r.mv=k.moving;r.pl=k.playing;r.sec=k.sec;r.box=k.box;r.card=k.card;r.held=k.held;
   r.mk=k.marks.map(x=>String(x.n));r.ms=k.marks.map(x=>x.s);r.ln=k.lines.map(x=>x.state);r.lm=k.lines.map(x=>x.m);
   r.clock=document.getElementById('clock').textContent;r.next=!!(document.getElementById('nextb')&&!document.getElementById('nextb').hidden);
   r.road=!!document.querySelector('.kbroad');
   const on=U&&k.phase!=='open'&&k.phase!=='hold',units=on?U.u:[],bx=k.box,B=r.bad;
   if(bx){units.forEach(u=>{if(over([u[1]-13,u[2]-18,u[1]+13,u[2]+9],bx,1))B.push(u[0]+' is under the box');(u[5]||[]).forEach(p=>{if(bx[0]<p[0]&&p[0]<bx[2]-1&&bx[1]<p[1]&&p[1]<bx[3]-1)B.push(u[0]+"'s line runs under the box")})});
    k.forces.concat(k.posts).forEach(f=>{if(over(f.r,bx,1))B.push(f.id+' is under the box')});k.marks.forEach(q=>{if(over(q.r,bx,0))B.push('number '+q.n+' is under the box')})}
   if(!k.moving&&!window.__mvWas){k.marks.forEach((q,i)=>{if(q.gl)return;units.forEach(u=>{if(over(q.r,[u[1]-13,u[2]-18,u[1]+13,u[2]+9],1))B.push('number '+q.n+' lies on '+u[0]);
     const P=u[5]||[];for(let j=0;j+1<P.length;j++){let hit=false;for(let s=0;s<=20;s++){const x=P[j][0]+(P[j+1][0]-P[j][0])*s/20,y=P[j][1]+(P[j+1][1]-P[j][1])*s/20;if(q.r[0]+1<x&&x<q.r[2]-1&&q.r[1]+1<y&&y<q.r[3]-1){hit=true;break}}if(hit){B.push('number '+q.n+' lies on '+u[0]+"'s line");break}}});
    k.marks.slice(i+1).forEach(o=>{if(over(q.r,o.r,1))B.push('numbers '+q.n+' and '+o.n+' lie on each other')});k.ui.forEach(b=>{if(over(q.r,b,4))B.push('number '+q.n+' lies on a button or a card')})})}
   window.__mvWas=k.moving}
  else if(v){r.t=v.t;r.i=v.i;r.ph=v.phase;r.mv=m.isMoving()||v.phase==='ease';r.gate=v.gateId;r.op=v.op;r.box=v.box;r.held=v.held;
   r.mk=v.marks.map(x=>x.key);r.ms=v.marks.map(x=>x.s);r.ln=v.lines.map(x=>x.state);r.clock=v.clock;
   r.fd=v.fading;const nb=document.getElementById('vwnext');r.nx=nb?nb.textContent:'';
   if(window.__more)r.x=MORE(m,v);
   const bx=v.box,B=r.bad;if(bx&&v.op>0.05){const ov=q=>q[0]<bx[2]&&q[2]>bx[0]&&q[1]<bx[3]&&q[3]>bx[1];
    v.hits.forEach(h=>{if((/^(C|N):/.test(h.id)||h.id.indexOf(':')<0)&&ov(h.r))B.push(h.id+' is under the box')});
    (U?U.u:[]).forEach(u=>{if(ov([u[1]-12,u[2]-9,u[1]+12,u[2]+9]))B.push(u[0]+' is under the box')})}}
  else{r.t=U?U.t:null}
  window.R.push(r);return [r.t,r.ph,r.i,r.gate,r.mv,r.pl,r.held]}}"""


# What lies under the box of a page in views now (symbols, clashes, numbers, plan arrows, fixed lines, place names), the colony names drawn, and where
# Savannah is (Lead-up Fix 5). Run on a page that stands still.
CLEAR = """(function(){var v=__wm.views(),z=__wm.mv.map.getContainer().getBoundingClientRect(),bx=v.box,o=[];
 function ov(r){return bx&&r[0]<bx[2]&&r[2]>bx[0]&&r[1]<bx[3]&&r[3]>bx[1]}
 v.hits.forEach(function(h){if(ov(h.r))o.push(h.id)});
 document.querySelectorAll('g.intent, g.vwfix, text.lm, g.vwmk').forEach(function(g){var b=g.getBoundingClientRect(),r=[b.left-z.left,b.top-z.top,b.right-z.left,b.bottom-z.top];if(ov(r))o.push(g.tagName+' '+(g.getAttribute('class')||'')+' '+(g.textContent||'').slice(0,30))});
 var names={};document.querySelectorAll('text.al').forEach(function(t){names[t.textContent]=1});
 var s=__wm.mv.map.project([-81.0911,32.0806]),sav=[].some.call(document.querySelectorAll('text'),function(t){return t.textContent==='Savannah'});
 return {under:o,names:Object.keys(names),sav:[s.x,s.y],savName:sav,box:bx,w:z.width,h:z.height}})()"""


def open_stepped(br, page, w, h, tail=CH, hide=True, errs=None, root=ROOT, drawn=True, rules=None):
    """A page on the test's own clock, its map not drawn (hide), the recorder in place, four frames on. `drawn` False: do not wait for symbols on the map (a page
    that shows none until play is pressed, Gettysburg and Trenton). `rules`: playback rules laid over the page's own as it loads."""
    pg = br.b.new_page(viewport={'width': w, 'height': h}); errs = errs if errs is not None else []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.route('**/elevation-tiles-prod/**', lambda r: r.abort())   # the relief takes most of a frame's time and decides nothing here
    if rules: pg.add_init_script('window.__wmRules=%s' % json.dumps(rules))
    pg.clock.install(); pg.goto('http://127.0.0.1:%d/playbacks/%s/%s' % (serve(root), page, tail))
    pg.wait_for_function('window.__wm&&' + ('document.getElementById("ov").innerHTML.length>50' if drawn else '__wm.mv&&document.getElementById("panel").innerHTML.length>50'), timeout=90000)
    pg.wait_for_timeout(1500)
    pg.clock.pause_at(pg.evaluate('Date.now()') + 1000)
    if hide: pg.evaluate(HIDE)
    pg.evaluate(INIT); pg.evaluate('__wm.mv.kick()'); tick(pg, 4)
    return pg, errs


def tick(pg, n=1):
    for _ in range(n): pg.clock.fast_forward(STEP)


def waits(page):
    """a page whose own views each wait for Next at their end (the lead-ups, an aftermath); a page in legs runs on by itself"""
    V = battle(page).get('views') or []; return bool(V) and not any(v.get('run_on') for v in V)


def play(pg, page, most=9000, presenter=False, at_end=None, stop_at=None):
    """Play the page from the chapter to its end, as a reader who clicks on at every gate and every view's end (a page whose views wait for Next), and return one
    record a frame. A gate's wait for a click is not counted: the click comes at once (fix 23's run). `at_end` (script): what such a page
    shows as each view starts to play and as it ends, its camera at rest: R[-1]['starts'] and R[-1]['ends'], by view. In presenter mode the legs hold once each: R[-1]['holds'],
    and whether each hold (1.2 s) and each gate (3 s) waited for Right: R[-1]['waited']. `stop_at`: play no further than this view."""
    kb = pg.evaluate('!!__wm.keyBox()'); vw = pg.evaluate('!!__wm.views()'); gates = []; starts = {}; ends = {}; holds = []; waited = []
    if presenter: pg.evaluate('__wm.presenter.set(true)')
    if kb or not vw: pg.evaluate("document.getElementById('play').click()")
    else: pg.evaluate("__wm.viewGo(0,'play')")
    n = pg.evaluate('__wm.views()?__wm.views().n:0'); lastgate = None; stops = waits(page)
    for i in range(most):
        tick(pg); t, ph, vi, gate, mv, pl, held = pg.evaluate('REC()')
        if stop_at is not None and vi == stop_at: break
        if at_end and ph == 'play' and vi not in starts: starts[vi] = pg.evaluate(at_end)
        if kb:
            if presenter and ph == 'hold' and i > 3: pg.keyboard.press('ArrowRight'); continue
            if i > 50 and not pl: break
        elif gate:
            if vi >= n - 1: break
            if gate != lastgate: gates.append(gate); lastgate = gate
            if presenter: tick(pg, 37); waited.append(pg.evaluate('__wm.views().gateId') == gate); pg.keyboard.press('ArrowRight')   # the gate waits for the presenter too
            else: pg.evaluate('__wm.viewNext()')
        elif presenter and held:
            holds.append(vi); tick(pg, 15); q = pg.evaluate('(()=>{const v=__wm.views();return [v.held,v.i]})()'); waited.append(q == [True, vi]); pg.keyboard.press('ArrowRight')
        elif ph == 'end':
            lastgate = None
            if stops:
                if not mv:
                    if at_end: ends[vi] = pg.evaluate(at_end)
                    if vi == n - 1: break
                    pg.evaluate('__wm.viewNext()')   # a view that waits for Next, once its camera stands
            elif vi == n - 1: break
    tick(pg, 6)
    if at_end and stops: ends[n - 1] = pg.evaluate(at_end)   # its last number may come on with the last frame
    pg.evaluate('REC()')   # the end as it settles (Next comes onto the map a few frames after the clock stops): judged, not counted
    R = pg.evaluate('window.R'); R[-1].update(tail=True, starts=starts, ends=ends, holds=holds, waited=waited)
    return R, kb, gates


def seconds(R): return sum(1 for r in R if not r.get('tail')) * STEP / 1000


def clock_while_camera(R):
    """frames in which the clock runs while the camera moves (the frame a move starts or ends on may be the clock's last or first step)"""
    return sum(1 for z, a, c, d in zip(R, R[1:], R[2:], R[3:]) if z.get('mv') and a.get('mv') and c.get('mv') and d.get('mv') and c['dt'] is not None and a['dt'] is not None and abs(c['dt'] - a['dt']) > 1e-9)


def numbers(R, kb):
    """when each number first came on (page seconds), and the gaps between neighbours in a view"""
    first = {}
    for i, r in enumerate(R):
        for k in r.get('mk') or []:
            if kb: first.setdefault((0, int(k)), i * STEP / 1000)
            else:
                v, j = k.split(':')
                if r.get('i') == int(v) and not r.get('gate'): first.setdefault((int(v), int(j)), i * STEP / 1000)
    pairs = []; ks = sorted(first)
    for a, c in zip(ks, ks[1:]):
        if a[0] == c[0]: pairs.append((a, c, round(first[c] - first[a], 2)))
    return first, pairs


def speed(R, lo, hi, W=5, thr=5):
    """the typical speed of a moving symbol, px a second (fix 23)"""
    fr = []
    for i in range(len(R) - W):
        a, c = R[i], R[i + W]
        if not (lo <= (c['t'] or 0) <= hi) or any(r.get('mv') for r in R[i:i + W + 1]): continue
        A = {u[0]: u for u in a['u']}; q = [((u[1] - A[u[0]][1]) ** 2 + (u[2] - A[u[0]][2]) ** 2) ** .5 / (STEP / 1000 * W) for u in c['u'] if u[0] in A]
        q = [x for x in q if x > thr]
        if q: fr.append(statistics.median(q))
    return statistics.median(fr) if fr else 0


def covered(R, rep, tag, skip=lambda r: False, may=()):
    """everything the page found drawn under its box, or a number lying on something (fix 14's judge, run in the page), once each. `may`: what a page's
    table allows, once its opening is over (the first 1.6 s), a name with * standing for all that begin so"""
    seen = set()
    for i, r in enumerate(R):
        if skip(r): continue
        for b in r.get('bad') or []:
            if b not in seen and not (i >= 20 and any(fnmatch.fnmatchcase(b, m) for m in may)): seen.add(b); rep.fail('%s at %s: %s' % (tag, r.get('clock') or ('%.0f' % (r['t'] or 0)), b))


def eased_drawn(R, rep, tag):
    """views pages: no force drawn while the camera eases to a view (fix 5, 11, 16); the first 0.25 s is the fade of the last. Where the recording
    reads them (the lead-up), no number, plan arrow or fixed line either (Lead-up Fix 5)."""
    run = 0
    for r in R:
        if r.get('ph') == 'ease' and not r.get('gate'):
            run += 1
            if run * STEP / 1000 > 0.25 and any(u[3] is None or u[3] > 0.02 for u in r['u']):
                rep.fail('%s view %d: forces drawn while the camera eases' % (tag, (r.get('i') or 0) + 1)); return
            if run * STEP / 1000 > 0.25 and r.get('x') and (r.get('mk') or r['x']['it'] or r['x']['fx']):
                rep.fail('%s view %d: drawn while the camera eases: numbers %s, %d plan arrows, lines %s' % (tag, (r.get('i') or 0) + 1, r['mk'], r['x']['it'], sorted(r['x']['fx']))); return
        else: run = 0


def halts(R, rep, tag, most=0.3):
    """views pages: inside a view the clock never stands still over 0.3 s while a force is on the move (SR-65, no halt)"""
    k = 0; worst = (0, None)
    while k < len(R):
        if R[k].get('ph') != 'play' or R[k].get('gate'): k += 1; continue
        j = k
        while j + 1 < len(R) and R[j + 1].get('ph') == 'play' and R[j + 1]['t'] == R[k]['t']: j += 1
        dur = (j - k) * STEP / 1000
        if dur > most and 0 < k and j + 1 < len(R):
            A = {u[0]: u for u in R[k - 1]['u']}; P = {u[0]: u for u in R[k]['u']}; Q = {u[0]: u for u in R[j]['u']}; Z = {u[0]: u for u in R[j + 1]['u']}
            before = {i for i in A if i in P and abs(A[i][1] - P[i][1]) + abs(A[i][2] - P[i][2]) > 0.5}   # on the move as the clock stops
            after = {i for i in Z if i in Q and abs(Z[i][1] - Q[i][1]) + abs(Z[i][2] - Q[i][2]) > 0.5}    # and on the move again as it starts
            if before & after and dur > worst[0]: worst = (dur, R[k].get('i'))
        k = j + 1
    if worst[0]: rep.fail('%s: the clock stood %.1f s in view %d while a force was on the move (SR-65: no halt)' % (tag, worst[0], (worst[1] or 0) + 1))


def legs(R):
    """views pages: for each view, its frames (not a gate's)"""
    out = {}
    for r in R:
        if r.get('i') is not None and not r.get('gate'): out.setdefault(r['i'], []).append(r)
    return out


def box_after_last(R, rep, tag, hold=2.0, fade=0.5, skip_last=True):
    """views pages in legs (the campaign, South Carolina 1781): after a leg's last number the box stays `hold` s and fades over `fade` s, and is gone
    (Fix 11, Fix 23). `hold` None: not judged (presenter mode waits for Right)."""
    L = legs(R); ks = sorted(L)
    for i in ks[:-1] if skip_last else ks:
        F = L[i]; last = max((j for j, r in enumerate(F) if r.get('mk') and any(k.split(':')[0] == str(i) for k in r['mk'])), default=None)
        if last is None: continue
        full = [r for r in F if r.get('ph') == 'end' and (r.get('op') or 0) >= 0.99]
        fading = [r for r in F if r.get('ph') == 'end' and 0.01 < (r.get('op') or 0) < 0.99]
        h = len(full) * STEP / 1000; f = len(fading) * STEP / 1000
        if (hold is not None and not hold - 0.1 <= h <= hold + 0.3) or not fade - 0.1 <= f + STEP / 1000 <= fade + 0.35:   # the frame a fade begins or ends on is drawn whole or gone
            rep.fail('%s leg %d: the box stays %.2f s after the leg and fades over %.2f s (%s and %.1f wanted)' % (tag, i + 1, h, f, hold, fade))
        rep.ok(fading and min(r['op'] for r in fading) <= 0.2, '%s leg %d: the box never faded' % (tag, i + 1))


PHONE_JS = r"""(()=>{const p=document.getElementById('panel'),o=[],c=document.getElementById('credit');
  p.querySelectorAll('.chsrc,.vwsrc,.opbs,.srcs').forEach(e=>o.push(e.className+': '+e.textContent.slice(0,60)));document.querySelectorAll('.opb .opbs').forEach(e=>o.push('box: '+e.textContent.slice(0,60)));
  p.querySelectorAll('h3,summary').forEach(e=>{if(/^Sources?\b/.test(e.textContent.trim()))o.push('heading: '+e.textContent)});
  p.querySelectorAll('p').forEach(e=>{if(/^(Sources?|Drawn from):/.test(e.textContent.trim()))o.push('line: '+e.textContent.slice(0,60))});
  const k=__wm.keyBox&&__wm.keyBox(),v=__wm.views&&__wm.views();
  return {lines:[...new Set(o)],box:(k&&k.box)||(v&&v.box)||null,card:(k&&k.card)||((document.getElementById('vwcard')&&!document.getElementById('vwcard').hidden)?document.getElementById('vwcard').textContent:null),
   recon:document.querySelector('.mapwrap').classList.contains('recon'),credit:getComputedStyle(c).display,paneLines:document.querySelectorAll('#panel .vwl').length,
   canvas:(()=>{const m=document.getElementById('map'),q=document.querySelector('.maplibregl-canvas');return [m.clientWidth,m.clientHeight,q.clientWidth,q.clientHeight]})()}})()"""


SIZE_JS = "(()=>{const m=document.getElementById('map'),q=document.querySelector('.maplibregl-canvas');return [m.clientWidth,m.clientHeight,q.clientWidth,q.clientHeight]})()"


def let_resize(pg, most=100):
    """Give the map time to take its room's new size. It does so only after the browser tells it the room has changed and the page's clock has then
    moved on; on a busy machine that word can come after the ticks already given (GitHub, 29 and 31 Dec 2026: a phone's map 390x630 still drawn
    at 390x726). Waits and ticks until the two agree, `most` tries of 0.1 s at most; the caller still judges the sizes, so a map that never takes
    its room's size still fails."""
    for _ in range(most):
        s = pg.evaluate(SIZE_JS)
        if s[:2] == s[2:]: return
        pg.wait_for_timeout(100); tick(pg)


def phone(br, page, rep, tail=CH, card=True, pane_lines=None, drawn=True):
    """A phone (390x844), opened, not played: no box over the map, the card (Fix 11, 14, 16, 19), the lines in the pane, no source line and no
    reconstruction box on the map (Fix 21, SC-06/07), the map the size of its room (Fix 21c)."""
    errs = []; pg, errs = open_stepped(br, page, PHONE[0], PHONE[1], tail, hide=True, errs=errs, drawn=drawn)
    if pg.evaluate("document.querySelector('.stage').classList.contains('nopane')"): pg.evaluate("document.getElementById('bpane').click()"); tick(pg, 5)
    let_resize(pg)
    s = pg.evaluate(PHONE_JS); W = '%s phone' % page
    rep.ok(not s['box'], '%s: a box is drawn over the map (%s)' % (W, s['box']))
    if card: rep.ok(bool(s['card']), '%s: no card names the step' % W)
    if pane_lines is not None: rep.ok(s['paneLines'] == pane_lines, '%s: the pane holds %d lines (%d wanted)' % (W, s['paneLines'], pane_lines))
    rep.ok(not s['lines'], '%s: source lines on a small screen: %s' % (W, s['lines'][:3]))
    rep.ok(not (s['recon'] and s['credit'] != 'none'), '%s: the reconstruction box is on the map' % W)
    rep.ok(s['canvas'][:2] == s['canvas'][2:], '%s: the map has %dx%d px and is drawn at %dx%d' % ((W,) + tuple(s['canvas'])))
    rep.ok(not errs, '%s: page errors: %s' % (W, errs[:2]))
    rep.note('%s: card %r' % (W, (s['card'] or '')[:50]))
    pg.close()


_RECORDINGS = {}
MORE = {}   # page: what its recording reads besides (points and names on the map, the script run at each view's start and end); set by the page's check
def recording(br, page, w=1440, h=900, tail=CH, presenter=False):
    """one play-through of the page from the chapter, shared by every check of the run that reads it"""
    key = (page, w, h, tail, presenter)
    if key not in _RECORDINGS:
        errs = []; pg, errs = open_stepped(br, page, w, h, tail, errs=errs); more = MORE.get(page) or {}
        if more: pg.evaluate('q=>{window.__more=q}', {k: more.get(k, d) for k, d in (('points', []), ('names', []), ('spots', {}))})
        R, kb, gates = play(pg, page, presenter=presenter, at_end=more.get('at_end')); pg.close(); _RECORDINGS[key] = (R, kb, gates, errs)
    return _RECORDINGS[key]



# D-453 (27 Dec 2026): each mark's box and the true place it stands for, taken as they are drawn
ASIDE_JS = r"""()=>{window.__as=null;window.A=[];window.__wmProbe=o=>{window.__as=o};
 window.AREC=()=>{const o=window.__as;if(!o)return [null,false];window.A.push({t:o.t,clock:document.getElementById('clock').textContent,u:o.units.map(u=>[u.id,u.x,u.y,u.cx,u.cy,u.sl,u.lv,u.op,u.hw,u.nm,u.no,u.tx,u.nav])});return [o.t,__wm.mv.map.getZoom()]}}"""


_ASIDES = {}
def aside(br, page, end, rules=None, most=6000):
    """the page opened alone at 1440x900 and played to its end, once a run: one record a frame of every mark's box and true place. `end` None: the page's own last moment.
    A long battle that asks first whether to stop each day is played straight through."""
    key = (page, json.dumps(rules))
    if key in _ASIDES: return _ASIDES[key]
    pg, errs = open_stepped(br, page, 1440, 900, '', drawn=False, rules=rules); pg.evaluate(ASIDE_JS); pg.evaluate("document.getElementById('play').click()"); still = 0
    pg.evaluate("(()=>{const e=document.getElementById('ask-off');if(e&&e.offsetParent!==null)e.click()})()")
    if end is None: end = pg.evaluate('__wm.battle.T1')
    for _ in range(most):
        tick(pg); t = pg.evaluate('AREC()')[0]
        still = still + 1 if t is not None and t >= end - 1e-6 else 0
        if still > 40: break   # the last slide is home
    _ASIDES[key] = (pg.evaluate('window.A'), errs); pg.close(); return _ASIDES[key]


def aside_hops(R):
    """how far each box's offset from its true place changes from one frame to the next: [(px, id, clock, mid-fold)], largest first. A mark that is folding into
    its group's mark, or coming out of a higher unit, slides by that (0.7 s and 2.5 s): it is told apart. A group's mark is named by its parts, so one that
    takes a new name is followed by the parts it shares."""
    out = []
    for a, c in zip(R, R[1:]):
        A = {u[0]: u for u in a['u']}; here = {u[0] for u in c['u']}
        for u in c['u']:
            v = A.get(u[0])
            if v is None and u[6]: v = next((x for x in a['u'] if x[6] and x[0] not in here and set(x[6]) & set(u[6])), None)
            if v is None: continue
            out.append((round(((u[1] - u[3] - v[1] + v[3]) ** 2 + (u[2] - u[4] - v[2] + v[4]) ** 2) ** .5, 1), u[0], c['clock'], bool(u[5] or v[5])))
    return sorted(out, reverse=True)


def aside_cover(r):
    """the share of the smaller of two boxes that the other covers, for each pair that touch in a frame (a mark mostly faded, or a part and its own group, is not asked)"""
    M = [u for u in r['u'] if u[7] is None or u[7] > 0.3]; o = {}
    for i, a in enumerate(M):
        for b in M[:i]:
            if a[0] in (b[6] or ()) or b[0] in (a[6] or ()): continue
            x = min(a[8] + b[8] - abs(a[1] - b[1]), 2 * min(a[8], b[8])); y = 21 - abs(a[2] - b[2])
            if x > 1 and y > 1: o[tuple(sorted((a[0], b[0])))] = x * y / (2 * min(a[8], b[8]) * 21)
    return o


def plays_for(R, end=None):
    """the seconds from play until the clock stands at the end"""
    end = R[-1]['t'] if end is None else end; return next((i for i, r in enumerate(R) if (r['t'] or 0) >= end - 1e-6), -1) * STEP / 1000


def not_allowed(found, may, key):
    """what was found and is not on the list `may` of a page's own line or row, each entry letting one pass"""
    may = list(may); out = []
    for x in found:
        if key(x) in may: may.remove(key(x))
        else: out.append(x)
    return out


def judge_aside(br, page, rep, end, length, full=False, may=(), cover=1.5):
    """D-453 (Morgan, 27 Dec 2026: "Fix now"; 24 Nov: symbols move smoothly, with no jumping): the battle opened alone. No box hops: none moves over 40 px against
    its unit's true place in a frame (80 ms), and none over 8 px but one folding into a group. The page is as long as it was before the slide. The full tier also plays it
    with the slide off: the same clock and the same true places in every frame, and no box covers a neighbour by a tenth of a box more than it does there for over `cover` s.
    `may`: hops the page's own line lets pass, "CS-MARYE 19:30" each."""
    R, errs = aside(br, page, end); W = '%s alone' % page; rep.ok(not errs, '%s: page errors: %s' % (W, errs[:2]))
    H = aside_hops(R); far = [h for h in H if h[0] > 40]; over = not_allowed([h for h in H if h[0] > 8 and not h[3]], may, lambda h: '%s %s' % (h[1], h[2]))
    rep.ok(bool(H), '%s: no symbol was drawn' % W)
    rep.ok(not far, '%s: %d hops over 40 px: %s' % (W, len(far), far[:4])); rep.ok(not over, '%s: %d hops over 8 px: %s' % (W, len(over), over[:4]))
    sec = plays_for(R, end)
    rep.ok(abs(sec - length) < 1, '%s: it plays for %.1f s, not %.1f' % (W, sec, length))
    rep.note('%s: %.1f s; the most a box moves against its place in a frame: %.1f px (%.1f px in a fold)' % (W, sec, max((h[0] for h in H if not h[3]), default=0), max((h[0] for h in H if h[3]), default=0)))
    if not full: return
    Z, _ = aside(br, page, end, rules={'set_aside': ''}); worst = (0, '', ''); run = {}
    rep.ok(any(h[0] > 40 for h in aside_hops(Z)), '%s: with the slide off nothing hops, so this check asks nothing' % W)
    rep.ok(len(R) == len(Z) and all(x['t'] == y['t'] and {u[0]: u[3:5] for u in x['u'] if not u[5]} == {u[0]: u[3:5] for u in y['u'] if not u[5]} for x, y in zip(R, Z)), '%s: the slide changes the clock or a true place' % W)
    for x, y in zip(R, Z):
        p, q = aside_cover(x), aside_cover(y); run = {k: run.get(k, 0) + 1 for k, v in p.items() if v > q.get(k, 0) + 0.1}
        for k, n in run.items(): worst = max(worst, (n * STEP / 1000, ' on '.join(k), x['clock']))
    rep.ok(worst[0] <= cover, '%s: sliding, %s for %.1f s at %s' % (W, worst[1], worst[0], worst[2])); rep.note('%s: the longest a box covers more of a neighbour than with the slide off: %.1f s (%s, %s)' % (W, worst[0], worst[1], worst[2]))


def name_sides(R):
    """the names of a recording (aside()), followed from frame to frame, a group's mark by the parts it shares: how often one changes the side of its symbol it stands on (right,
    left, under, over), also over a time it is not drawn; the jumps, each with whether it is a ship's name (it moves over 8 px against its symbol, comes or goes, in one frame, at over 0.4 of its strength); and for how many
    seconds each is not drawn while its symbol is on the map, a mark folding into its group's, or coming out of it, not counted"""
    def side(u):
        n = u[9]
        return None if not n or u[10] <= 0.02 else 'under' if n[1] >= u[2] + 5 else 'over' if n[3] <= u[2] - 15 else 'right' if n[0] > u[1] else 'left'
    last = {}; changes = []; jumps = []; off = {}; prev = []
    for r in R:
        A = {u[0]: u for u in prev}; here = {u[0] for u in r['u']}; now = {}
        for u in r['u']:
            v = A.get(u[0])
            if v is None and u[6]: v = next((x for x in prev if x[6] and x[0] not in here and set(x[6]) & set(u[6])), None)
            s = side(u); was = last.get(v[0]) if v is not None else None; now[u[0]] = s or was
            if s and was and s != was: changes.append((r['clock'], u[11], '%s to %s' % (was, s)))
            if not s and not u[5]: off[u[0]] = off.get(u[0], 0) + STEP / 1000
            if v is None or u[5] or v[5]: continue
            p, q = (u[10] if s else 0), (v[10] if side(v) else 0)
            far = ((u[9][4] - u[1] - v[9][4] + v[1]) ** 2 + (u[9][5] - u[2] - v[9][5] + v[2]) ** 2) ** .5 if p and q else 0
            if (far > 8 and max(p, q) > 0.4) or abs(p - q) > 0.4: jumps.append((r['clock'], u[11], '%.0f px' % far if far > 8 else 'comes' if p > q else 'goes', bool(u[12])))
        last = now; prev = r['u']
    return changes, jumps, off


def judge_names(br, page, rep, end, most, full=False, may=(), longer=0.1, fewer=2):
    """D-542 (Morgan, 31 Dec 2026: "Fix it"; 24 Nov: nothing pops or jumps): the battle opened alone, in the recording judge_aside reads. No name jumps: it changes the side of its
    symbol only in a fade; and the names change sides `most` times at the most. The full tier also plays it without the rule (rules.name_side): there they change at least twice as
    often; no name is off the map for longer here (a tenth of a second is one frame); and the clock, every symbol, every line's place and the mark's strength are the same in every frame.
    Ships' names keep the old rule: their jumps are counted and not judged. `may`: jumps the page's own row or line lets pass, "Stark 11:30" each; `longer`: for how many seconds one name may be
    off the map longer than without the rule; `fewer`: how many times fewer the changes must be (Morgan saw both and said yes to the pages, 1 Jan 2027, D-625)."""
    R, _ = aside(br, page, end); W = '%s alone' % page; ch, ju, off = name_sides(R); ships = sum(1 for j in ju if j[3]); ju = not_allowed([j for j in ju if not j[3]], may, lambda j: '%s %s' % (j[1], j[0]))
    rep.ok(any(u[9] for r in R for u in r['u']), '%s: no name was drawn' % W)
    rep.ok(not ju, '%s: %d names jump: %s' % (W, len(ju), ju[:4])); rep.ok(len(ch) <= most, '%s: names change sides %d times, not %d at the most' % (W, len(ch), most))
    rep.note('%s: names change sides %d times, in a fade; names off the map for %.0f s in all%s' % (W, len(ch), sum(off.values()), '; %d jumps of ships\' names, which keep the old rule' % ships if ships else ''))
    if not full: return
    Z, _ = aside(br, page, end, rules={'name_side': ''}); zc, zj, zo = name_sides(Z)
    rep.ok(zj, '%s: without the rule no name jumps, so this check asks nothing' % W); rep.ok(len(ch) < len(zc) and fewer * len(ch) <= len(zc), '%s: names change sides %d times with the rule and %d without: not %g times fewer' % (W, len(ch), len(zc), fewer))
    worse = sorted(((round(s - zo.get(k, 0), 2), k) for k, s in off.items() if s > zo.get(k, 0) + longer + 1e-6), reverse=True); rep.ok(sum(off.values()) <= sum(zo.values()), '%s: all names together are off the map for longer with the rule' % W); rep.ok(not worse, '%s: off the map for longer than without the rule: %s' % (W, worse[:5]))
    rep.ok(len(R) == len(Z) and all(x['t'] == y['t'] and [u[:9] for u in x['u']] == [u[:9] for u in y['u']] for x, y in zip(R, Z)), '%s: the rule for names changes the clock or a symbol' % W)
    rep.note('%s: without the rule names change sides %d times, %d jumps, and are off the map for %.0f s' % (W, len(zc), len(zj), sum(zo.values())))


def judge_alone(br, page, rep, line, full=False):
    """D-541 and D-625 (Morgan, 1 Jan 2027): a page without a table, opened alone, asked what its own line in standard_pages.json says ("alone"): `seconds`, how long it plays; with `slide`, that no
    symbol hops as it is set aside (judge_aside); with `name_sides`, that no name jumps and the names change sides so often at the most (judge_names). What a line lets pass it names:
    `hops`, `jumps`, `cover`, `longer`."""
    rules = (battle(page).get('playback') or {}).get('rules') or {}; W = '%s alone' % page
    rep.ok((rules.get('set_aside') == 'slide') == bool(line.get('slide')), '%s: rules.set_aside is %r' % (W, rules.get('set_aside'))); rep.ok((rules.get('name_side') == 'hold') == ('name_sides' in line), '%s: rules.name_side is %r' % (W, rules.get('name_side')))
    R, errs = aside(br, page, None); rep.ok(not errs, '%s: page errors: %s' % (W, errs[:2])); end = R[-1]['t']
    if line.get('slide'): judge_aside(br, page, rep, end, line['seconds'], full, may=line.get('hops', ()), cover=line.get('cover', 1.5))
    else: sec = plays_for(R); rep.ok(abs(sec - line['seconds']) < 1, '%s: it plays for %.1f s, not %.1f' % (W, sec, line['seconds']))
    if 'name_sides' in line: judge_names(br, page, rep, end, line['name_sides'], full, may=line.get('jumps', ()), longer=line.get('longer', 0.1), fewer=1)


def run(module, argv):
    """The command line of a page check: python3 tests/pages/check_table.py <page> [--tier quick|full] [--piece "<name>"]. A long check has pieces() (28 Dec 2026): its full tier cut by
    screen size, page or part, each by its name, so that GitHub can give them to machines of their own (tests/pieces.py). --tier full runs all of them, one after
    another; --piece one of them, without the checks of the files, which the `files` group asks on every run (tests/pages/formats.py)."""
    tier = argv[argv.index('--tier') + 1] if '--tier' in argv else 'quick'; one = argv[argv.index('--piece') + 1] if '--piece' in argv else None
    rep = Report(module.__name__.split('.')[-1] + (' (%s)' % tier if not one else ': ' + one)); P = module.pieces() if hasattr(module, 'pieces') else None
    if one and one not in (P or {}): sys.exit('no piece %r; there are: %s' % (one, ', '.join(P or ['none'])))
    if not one: module.formats(rep)
    br = Browser()
    try:
        if one: P[one](br, rep)
        elif tier == 'full' and P: [f(br, rep) for f in P.values()]
        else:
            module.quick(br, rep)   # a chapter's table alone: the whole chain, every page played
            if tier == 'full': module.full(br, rep, argv)
    finally: br.close()
    return 0 if rep.show() else 1


def reasons(out):
    """The lines of a check's output that say why it failed (22 Dec 2026; tests/data/check_runner_reasons.py). In order:
    every line after a heading that is only FAIL or FAILED:; else every line with FAIL, Traceback or Error in it and the indented
    lines under a line ending "N problem(s)" (export_battles.py --check); else the last six lines. A check prints FAIL on each failure.
    The local web server's request lines are never reasons."""
    out = [l for l in out if l.strip() and not l.startswith('127.0.0.1 - - [')]
    s = [l.strip() for l in out]
    for i, l in enumerate(s):
        if l in ('FAIL', 'FAILED:') and s[i + 1:]: return s[i + 1:]
    got = []; under = False
    for raw, l in zip(out, s):
        under = under and raw[:1].isspace()
        if under or 'FAIL' in l or 'Traceback' in l or 'Error' in l: got.append(l)
        if re.search(r'\d+ problem\(s\)$', l): under = True
    return got or s[-6:]


def told(why, most=8, room=1500):
    """The reasons on one line, saying how many are left out."""
    return ' | '.join(why[:most])[:room] + (' | and %d more' % (len(why) - most) if len(why) > most else '')


def part(rep, name, *args, quiet=False):
    """Run one of the page's parts (tests/pages/parts/<name>.py: a fix's own walk, its snapshot of the day cut out) and keep its verdict. No part times
    the page on the machine's clock: the six that did are in tests/retired/ (23 Dec 2026), and none gets a second run."""
    import time
    t0 = time.time(); r = subprocess.run([sys.executable, os.path.join(HERE, 'parts', name + '.py')] + list(args), cwd=ROOT, capture_output=True, text=True); dt = time.time() - t0
    out = [l for l in (r.stdout + r.stderr).split('\n') if l.strip() and not l.startswith('[pid=') and 'agent-proxy' not in l]
    tag = 'part %s%s' % (name, (' ' + ' '.join(args)) if args else '')
    if r.returncode: rep.fail('%s: failed (%.0f s): %s' % (tag, dt, told(reasons(out))))
    else: rep.note('%s: kept (%.0f s)' % (tag, dt))
    return r.returncode == 0
