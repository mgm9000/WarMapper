r"""[A part of tests/pages/lead_up.py (23 Dec 2026).] "MD" and "DE" on Views 1 and 3 of the lead-up, at every screen size.

Morgan, 23 Dec 2026: "on small screens i dont see "DE" or "MD" for those states. On big screens i dont see "Maryland" or "MD". These should be fixed."
and, of the line to the state on a phone: "yes short line is ok on phones".

  python3 tests/pages/parts/lead_up_md_de.py --format   files only, no browser
  python3 tests/pages/parts/lead_up_md_de.py --quick    a phone (390x844) and 1280x720
  python3 tests/pages/parts/lead_up_md_de.py            all twelve sizes

  - format: Views 1 and 3 give both names a place (`name_small`: `at` inside the state, `lead` as places at sea with the point inside the state);
    View 1's box says "receives"; no other page carries `name_small`; the exporter refuses a bad one;
  - at each size, on the page's own clock, as the view starts and as it ends: both names are drawn; neither touches another name, a number, a
    force, a flag, the box, a button or a border line, and neither runs off the map;
  - on a phone (under 768 wide, or under 600 high) each name has a thin line, its point inside its own state; wider, the name sits inside its
    state and no leader line is drawn (only MD and DE have one, only on phones).
"""
import glob, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, os.path.dirname(HERE)); sys.path.insert(0, os.path.join(ROOT, 'tools'))
import common as C

PB = 'greene-lead-up-1780'
VIEWS = (1, 3)
QUICK = ((390, 844), (1280, 720))
SIZES = ((360, 740), (390, 844), (430, 932), (915, 412), (768, 1024), (1024, 768), (1280, 720), (1366, 768), (1440, 900), (1536, 864), (1920, 1080), (2560, 1440))
# the two states, roughly, from seaboard-1776's own lines; Maryland takes in its bay
STATE = {'MD': [(-79.48, 39.72), (-75.79, 39.72), (-75.694, 38.455), (-75.05, 38.455), (-75.25, 38.02), (-75.65, 37.97), (-76.3, 38.0), (-77.0, 38.4), (-77.07, 38.9), (-78, 39.6), (-79.48, 39.2)],
         'DE': [(-75.75, 39.72), (-75.694, 38.455), (-75.05, 38.455), (-75.07, 38.7), (-75.1, 38.8), (-75.4, 39.2), (-75.55, 39.5), (-75.6, 39.83)]}
# the map's own drawing is off while the clock is stepped, and on again to be read (the border lines are read from what is rendered)
HIDE = "(()=>{const m=__wm.mv.map;window.__vis=m.getStyle().layers.map(l=>[l.id,m.getLayoutProperty(l.id,'visibility')||'visible']);for(const [i] of __vis)m.setLayoutProperty(i,'visibility','none')})()"
SHOW = "(()=>{const m=__wm.mv.map;for(const [i,v] of __vis)m.setLayoutProperty(i,'visibility',v);__wm.mv.kick()})()"
LOOK = r"""(()=>{const m=__wm.mv.map,box=m.getContainer(),z=box.getBoundingClientRect(),v=__wm.views();
 const R=e=>{const r=e.getBoundingClientRect();return [r.left-z.left,r.top-z.top,r.right-z.left,r.bottom-z.top]};
 const ov=(a,b)=>a[0]<b[2]&&b[0]<a[2]&&a[1]<b[3]&&b[1]<a[3];
 // a name letter by letter, so that a slanted river name is not taken for the whole box around it
 const glyphs=e=>{const M=e.getScreenCTM(),out=[];for(let i=0;i<e.getNumberOfChars();i++){const b=e.getExtentOfChar(i),c=[[0,.18],[1,.18],[0,.85],[1,.85]].map(f=>{const x=b.x+b.width*f[0],y=b.y+b.height*f[1];return [M.a*x+M.c*y+M.e-z.left,M.b*x+M.d*y+M.f-z.top]});
   out.push([Math.min(...c.map(p=>p[0])),Math.min(...c.map(p=>p[1])),Math.max(...c.map(p=>p[0])),Math.max(...c.map(p=>p[1]))])}return out};
 const lines=[];m.getStyle().layers.filter(l=>/^rc-.*-boundu?$/.test(l.id)&&m.getLayoutProperty(l.id,'visibility')!=='none').forEach(l=>m.queryRenderedFeatures({layers:[l.id]}).forEach(f=>{const g=f.geometry,cs=g.type==='LineString'?[g.coordinates]:g.type==='MultiLineString'?g.coordinates:[];
   cs.forEach(c=>{for(let i=1;i<c.length;i++){const a=m.project(c[i-1]),b=m.project(c[i]),n=Math.max(1,Math.ceil(Math.hypot(b.x-a.x,b.y-a.y)/1.5));for(let j=0;j<=n;j++)lines.push([a.x+(b.x-a.x)*j/n,a.y+(b.y-a.y)*j/n,f.properties.id])}})}));
 const texts=[...document.querySelectorAll('svg text')].filter(t=>t.getBoundingClientRect().width>0);
 const flags=[...document.querySelectorAll('svg circle[r="2.2"]')].map(c=>R(c.parentNode));
 const out={};for(const n of ['MD','DE']){const me=texts.filter(t=>t.textContent===n&&t.classList.contains('al'));out[n]={n:me.length,hit:[]};if(me.length!==1)continue;
  const r=R(me[0]),q=[r[0]+1,r[1]+2,r[2]-1,r[3]-2],hit=out[n].hit;
  texts.forEach(t=>{if(t!==me[0]&&ov(q,R(t))&&glyphs(t).some(g=>ov(q,g)))hit.push('the name '+t.textContent)});
  v.marks.forEach(o=>{if(ov(q,o.r))hit.push('number '+o.n)});
  (window.U?U.u:[]).forEach(u=>{if(ov(q,[u[1]-13,u[2]-18,u[1]+13,u[2]+9]))hit.push('force '+u[0])});
  flags.forEach(f=>{if(ov(q,f))hit.push('a flag')});
  if(v.box&&v.op>0.05&&ov(q,v.box))hit.push('the box');
  document.querySelectorAll('#vwbox,.bl,.ctl,.credit,.split,.optb').forEach(e=>{if(e.hidden||getComputedStyle(e).display==='none'||e.classList.contains('gone'))return;const b=R(e);if(b[2]-b[0]>2&&ov(q,b))hit.push('a button or card ('+(e.id||e.className)+')')});
  const on=lines.filter(p=>p[0]>q[0]&&p[0]<q[2]&&p[1]>q[1]&&p[1]<q[3]);if(on.length)hit.push('border '+[...new Set(on.map(p=>p[2]))].join(', '));
  if(r[0]<0||r[1]<0||r[2]>z.width||r[3]>z.height)hit.push('the edge of the map');
  const c=m.unproject([(r[0]+r[2])/2,(r[1]+r[3])/2]);out[n].at=[c.lng,c.lat]}
 const ends=[...document.querySelectorAll('g.vwlead circle')].map(c=>{const p=m.unproject([+c.getAttribute('cx'),+c.getAttribute('cy')]);return [p.lng,p.lat]});
 return {out,ends,lines:lines.length,flags:flags.length}})()"""


def inside(p, poly):
    hit = False
    for (x1, y1), (x2, y2) in zip(poly, poly[1:] + poly[:1]):
        if (y1 > p[1]) != (y2 > p[1]) and p[0] < x1 + (p[1] - y1) * (x2 - x1) / (y2 - y1): hit = not hit
    return hit


def formats():
    import export_battles as EB
    fails = []
    built = json.load(open(os.path.join(ROOT, 'playbacks', PB, 'battle.json'), encoding='utf-8'))['views']
    V = {v['n']: v for v in built}
    for n in VIEWS:
        k = V[n].get('name_small') or {}
        for name in ('MD', 'DE'):
            s = k.get(name) or {}
            if not (s.get('at') and s.get('lead')): fails.append('built: View %d gives %s no small-screen place' % (n, name)); continue
            if not inside(s['at'], STATE[name]): fails.append('built: View %d %s "at" %s is not inside the state' % (n, name, s['at']))
            for a in s['lead']:
                if not inside(a[2:], STATE[name]): fails.append('built: View %d %s line ends at %s, not inside the state' % (n, name, a[2:]))
    words = json.dumps(V[1])
    if 'receives a letter from Washington' not in words or 'recieves' in words: fails.append('built: View 1\'s box does not say "receives a letter from Washington"')
    W = EB.load(); pb = [r for r in W['Playbacks'] if r['playback_id'] == PB][0]
    st = {str(v['n']): {k: v[k] for k in EB.VIEW_KEYS if k in v} for v in built}
    good = {'at': [-76.45, 38.65]}
    bad = [{'Nowhere': good}, {'MD': {'at': [-76.45]}}, {'MD': {'there': [-76.45, 38.65]}}, {'MD': {'lead': [[-74, 38, -75, 38]] * 9}},
           {'MD': {'lead': [[-74, 38]]}}, {'Delaware Bay': good}, {'SOUTH CAROLINA': good}]
    for val in bad:
        s2 = json.loads(json.dumps(st)); s2['1']['name_small'] = val
        if val == {'SOUTH CAROLINA': good}: s2['1']['name_leader'] = {'SOUTH CAROLINA': [-78.5, 33.0, -80.5, 34.0]}
        try: EB.views(pb, W, s2); fails.append('format: name_small = %s was not refused' % json.dumps(val)[:80])
        except AssertionError: pass
    others = [os.path.basename(os.path.dirname(f)) for f in glob.glob(os.path.join(ROOT, 'playbacks', '*', 'battle.json'))
              if PB not in f and any(isinstance(v, dict) and 'name_small' in v for v in json.load(open(f, encoding='utf-8')).get('views') or [])]
    if others: fails.append('inert: other pages carry name_small: %s' % ', '.join(sorted(set(others))))
    return fails


def judge(r, w, h, tag):
    fails = []; phone = w < 768 or h < 600
    if not r['lines']: fails.append('%s: no border line was read, so none was checked' % tag)
    for name in ('MD', 'DE'):
        o = r['out'][name]
        if o['n'] != 1: fails.append('%s: "%s" is drawn %d times' % (tag, name, o['n'])); continue
        if o['hit']: fails.append('%s: "%s" touches %s' % (tag, name, '; '.join(sorted(set(o['hit'])))))
        if phone:
            if not any(inside(p, STATE[name]) for p in r['ends']): fails.append('%s: no line ends inside the state of "%s" (%s)' % (tag, name, [[round(x, 2) for x in p] for p in r['ends']]))
        elif not inside(o['at'], STATE[name]): fails.append('%s: "%s" is not on its state (%.2f, %.2f)' % (tag, name, o['at'][0], o['at'][1]))
    want = 2 if phone else 0
    if len(r['ends']) != want: fails.append('%s: %d leader lines (%d wanted: only MD and DE, only on phones)' % (tag, len(r['ends']), want))
    return fails


def look(pg):
    pg.evaluate(SHOW)
    for _ in range(6): C.tick(pg); pg.wait_for_timeout(120)
    r = pg.evaluate(LOOK); pg.evaluate(HIDE); return r


def play(br, w, h, view):
    errs = []
    pg, errs = C.open_stepped(br, PB, w, h, C.CH + '#vw=%d' % view, hide=False, errs=errs)
    pg.evaluate(HIDE); pg.evaluate("i=>__wm.viewGo(i,'play')", view - 1); C.tick(pg, 8)
    tag = '%dx%d View %d' % (w, h, view); fails = judge(look(pg), w, h, tag + ' as it starts'); rest = 0
    for _ in range(1500):
        C.tick(pg); ph, mv = pg.evaluate('(()=>[__wm.views().phase,__wm.mv.map.isMoving()])()')
        rest = rest + 1 if ph == 'end' and not mv else 0
        if rest > 12: break
    if rest <= 12: fails.append('%s: the view did not come to its end' % tag)
    fails += judge(look(pg), w, h, tag + ' as it ends')
    pg.close()
    return fails + ['%s: %s' % (tag, e) for e in errs[:3]]


def main(argv):
    fails = formats()
    if '--format' not in argv:
        br = C.Browser()
        try:
            for w, h in (QUICK if '--quick' in argv else SIZES):
                for view in VIEWS: fails += play(br, w, h, view)
        finally: br.close()
    for f in fails[:80]: print('  FAIL ' + f)
    print('lead_up_md_de: %s' % ('all kept' if not fails else '%d failure(s)' % len(fails)))
    return 1 if fails else 0


if __name__ == '__main__': sys.exit(main(sys.argv[1:]))
