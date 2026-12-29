r"""[A part of tests/pages/lead_up.py (21 Dec 2026, the check diet): until then tests/views/check_fix8b.py. Its comparisons with "main as the fix found it"
are cut (tests/pages/data_guard.py and tests/preview/check_preview.py ask that of every branch against origin/main); its rules are kept.]

Checks for Fix 8b of the HIST 340 Greene lead-up (14 Dec 2026): the colony lines of 1780, dashed and dotted, on every view; SOUTH CAROLINA
on View 1; the Opus audit of Fix 8 (claude/greene-lead-up-fix8-opus-audit.md, finding 6: the test it found too weak).

Morgan, 14 Dec 2026, 13:58 PT: "Make lines thinner and less bold." "Borders remain incomplete." "Continue to draw dotted lines west."
"Place South Carolnia on the left hand side ... with a line pointing into it"; asked where it fits: "Left where it fits".

  python3 tests/pages/parts/lead_up_borders_1780.py           format checks, then the lead-up preview page in headless Chrome at seven sizes
  python3 tests/pages/parts/lead_up_borders_1780.py --quick   1440x900 and 390x844 only

  - format: consistency_check.border_rules refuses bad values (booleans, a dash of 1e9, an unrun id that is no boundary, a lines_from that is
    the base's own region, a map with no boundary); every id in borders.unrun is a boundary of the page's reconstructions; sc-1775.geojson
    is as on main; seaboard-1776.geojson differs from main only by its SB76-BND-X lines (and its note), and in how sure eight roads are and why (SURER);
  - each view is played from its start (__wm.viewGo(i, 'play')) and sampled every 2 s to its end (the gate too, until Gate 0 went off in Fix 12):
    - one style: every colony line layer on screen has the page's dash, width and opacity; the dotted layer has round ends and dots;
    - run and not run: a line in borders.unrun is drawn only by a dotted layer, every other only by a dashed one, and none twice;
    - dates: no boundary whose dates end before the view's date is drawn (the Cherokee lines end in 1777);
    - the lines a view must draw are drawn (the sc-1775 lines and the new ones that lie in its window, at 1440x900);
    - the seam at 77 W, from the built file: seaboard-1776's and sc-1775's Virginia lines end within 1 px of each other on screen;
    - colony names: no point of a colony line (every 2 px, its own half-width added) lies in a colony name's whole box, any view, 1366 px and
      wider (the camera's opening ease left out); from 1100 to 1365 px, where a search of every spot 0.03-0.05 degrees apart found no clear
      place for DE, CT, NORTH CAROLINA (View 3) or GEORGIA (View 4), and on a phone, where the map places the names itself, they are listed;
    - the box and the numbers are drawn over the map (the box on top at its middle; a number's disc filled), so lines under them are counted
      only; other names a line crosses are listed only;
    - SOUTH CAROLINA on View 1 (1100 px and wider): its name and line over no force, flag, clash, number, name, the box or the map's cards;
      the name over no colony line; which of its places is used is reported; at sea, its line's least distance to a colony line is reported.
"""
import json, os, subprocess, sys
import os, sys; sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))); import fonts_ready  # noqa: E402,F401  every page opened here waits for its fonts

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, os.path.join(ROOT, 'tests', 'preview')); sys.path.insert(0, os.path.join(ROOT, 'tools'))
PB = 'greene-lead-up-1780'
BASE = '/playbacks/%s/?chapter=hist-340-greene' % PB
SIZES = ((1100, 800), (1280, 720), (1366, 768), (1440, 900), (1536, 864), (1920, 1080), (390, 844))
# the roads whose precision_m and basis may differ from main (D-256, 27 Dec 2026); their lines may not
SURER = {'SB76-ROAD-' + k for k in ('PHILADELPHIA-BALTIMORE', 'BALTIMORE-ANNAPOLIS', 'YORK-ALEXANDRIA', 'ANNAPOLIS-CROSS', 'ALEXANDRIA-FALMOUTH', 'FALMOUTH-PETERSBURG', 'RICHMOND-SPUR', 'PETERSBURG-OCCANEECHEE')}
COLONIES = {'NEW HAMPSHIRE', 'MASSACHUSETTS', 'MA', 'RHODE ISLAND', 'RI', 'CONNECTICUT', 'CT', 'NEW YORK', 'NEW JERSEY', 'NJ', 'PENNSYLVANIA', 'DELAWARE', 'DE',
            'MARYLAND', 'MD', 'VIRGINIA', 'NORTH CAROLINA', 'SOUTH CAROLINA', 'GEORGIA'}
NOW = r"""(function(){var m=__wm.mv.map,cr=m.getContainer().getBoundingClientRect(),v=__wm.views(),out={i:v.i,gate:v.gate,phase:v.phase,mode:v.mode,t:v.t};
 var ls=m.getStyle().layers.map(function(l){return l.id}).filter(function(id){return /^rc-.*-boundu?$/.test(id)&&m.getLayoutProperty(id,'visibility')==='visible'});
 out.style=ls.map(function(id){return [id,JSON.stringify(m.getPaintProperty(id,'line-dasharray')),JSON.stringify(m.getPaintProperty(id,'line-width')),m.getPaintProperty(id,'line-opacity'),m.getLayoutProperty(id,'line-cap')]});
 var feats={},pts=[],z=m.getZoom();ls.forEach(function(id){var we=m.getPaintProperty(id,'line-width'),hw=1;try{hw=(+we[4]||1.1)*Math.pow(1.45,(z-5)/4)/2}catch(e){}
   m.queryRenderedFeatures({layers:[id]}).forEach(function(f){var k=f.properties.id;(feats[k]=feats[k]||{})[id]=1;var g=f.geometry,cs=g.type==='LineString'?[g.coordinates]:g.type==='MultiLineString'?g.coordinates:[];
   cs.forEach(function(c){for(var i=1;i<c.length;i++){var a=m.project(c[i-1]),b=m.project(c[i]),L=Math.hypot(b.x-a.x,b.y-a.y),n=Math.max(1,Math.ceil(L/2));
     for(var j=0;j<=n;j++){var x=a.x+(b.x-a.x)*j/n,y=a.y+(b.y-a.y)*j/n;if(x>=0&&y>=0&&x<=cr.width&&y<=cr.height)pts.push([x,y,hw,k])}}})})});
 out.feats=feats;out.n=pts.length;
 function R(b){return [b.left-cr.left,b.top-cr.top,b.right-cr.left,b.bottom-cr.top]}
 var names=[],sc=null;document.querySelectorAll('svg text').forEach(function(t){var b=t.getBoundingClientRect();if(!b.width||+getComputedStyle(t).opacity===0)return;names.push([t.textContent,R(b),t.classList.contains('al')]);if(t.textContent==='SOUTH CAROLINA'&&t.classList.contains('al'))sc=R(b)});
 var hit={};pts.forEach(function(p){names.forEach(function(nm){var r=nm[1];if(p[0]>r[0]-p[2]&&p[0]<r[2]+p[2]&&p[1]>r[1]-p[2]&&p[1]<r[3]+p[2])hit[nm[0]+(nm[2]?'|al':'')+' x '+p[3]]=(hit[nm[0]+(nm[2]?'|al':'')+' x '+p[3]]||0)+1})});out.hit=hit;
 var bx=v.box,under=0;if(bx)pts.forEach(function(p){if(p[0]>bx[0]&&p[0]<bx[2]&&p[1]>bx[1]&&p[1]<bx[3])under++});out.under=under;
 out.boxTop=null;if(bx){var e=document.elementFromPoint(cr.left+(bx[0]+bx[2])/2,cr.top+(bx[1]+bx[3])/2);out.boxTop=!!(e&&e.closest('#vwbox'))}
 out.nums=(v.marks||[]).map(function(q){var c=0;pts.forEach(function(p){if(p[0]>q.r[0]&&p[0]<q.r[2]&&p[1]>q.r[1]&&p[1]<q.r[3])c++});return [q.n,c]}).filter(function(x){return x[1]});
 if(sc&&v.i===0&&!v.gate){var obs=[];names.forEach(function(nm){if(nm[0]!=='SOUTH CAROLINA')obs.push([nm[1],'name '+nm[0]])});v.hits.forEach(function(h){obs.push([h.r,h.id])});
   document.querySelectorAll('#vwbox,.bl,.ctl,.credit').forEach(function(e){var b=e.getBoundingClientRect();if(b.width>2)obs.push([R(b),'ui '+(e.id||e.className)])});
   function ov(r,o){return r[0]<o[2]-1&&r[2]>o[0]+1&&r[1]<o[3]-1&&r[3]>o[1]+1}
   var g=document.querySelector('g.vwlead'),lp=[];if(g){var p=g.querySelector('path'),L=p.getTotalLength(),sv=p.ownerSVGElement.getBoundingClientRect();for(var s=2;s<L-2;s+=2){var q=p.getPointAtLength(s);lp.push([q.x+sv.left-cr.left,q.y+sv.top-cr.top])}}
   var bad=[];obs.forEach(function(o){if(ov(sc,o[0]))bad.push('name over '+o[1])});lp.forEach(function(q){obs.forEach(function(o){if(ov([q[0]-1,q[1]-1,q[0]+1,q[1]+1],o[0]))bad.push('line over '+o[1])})});
   pts.forEach(function(p){if(p[0]>sc[0]&&p[0]<sc[2]&&p[1]>sc[1]&&p[1]<sc[3])bad.push('name over the colony line '+p[3])});
   var dmin=99;lp.forEach(function(q){pts.forEach(function(p){var d=Math.hypot(p[0]-q[0],p[1]-q[1])-p[2];if(d<dmin)dmin=d})});
   var c=m.unproject([(sc[0]+sc[2])/2,(sc[1]+sc[3])/2]);out.sc={at:[+c.lng.toFixed(2),+c.lat.toFixed(2)],line:lp.length*2,bad:bad.filter(function(x,i,a){return a.indexOf(x)===i}),dmin:dmin}}
 return out})()"""
SEAM = """(function(a){var m=__wm.mv.map,p=m.project(a[0]),q=m.project(a[1]);return Math.hypot(p.x-q.x,p.y-q.y)})"""


def built():
    return json.load(open(os.path.join(ROOT, 'playbacks', PB, 'battle.json'), encoding='utf-8'))


def formats():
    import consistency_check as C
    fails, notes = [], []
    b = built(); P = b['playback']; f0 = []; C.border_rules(b, f0, [])
    fails += ['format: the built page fails its own border rules: %s' % x for x in f0]
    bad = [{'dash': [True, True]}, {'dash': [1e9, 2]}, {'dot_dash': [0, 0]}, {'dot_width': 9}, {'unrun': ['NO-SUCH-LINE']}, {'unrun': 'PROV-NC-SC-WEST'}, {'colour': 'red'}]
    for D2 in bad:
        x = json.loads(json.dumps(b)); x['playback']['borders'] = dict(P['borders'], **D2); ff = []; C.border_rules(x, ff, [])
        if not ff: fails.append('format: borders %r was not refused' % (D2,))
    x = json.loads(json.dumps(b)); [y.__setitem__('lines_from', 'seaboard-1776') for y in x['playback']['bases'] if y.get('id') == 'rgn']; ff = []; C.border_rules(x, ff, [])
    if not ff: fails.append('format: lines_from naming the base\'s own region was not refused')
    x = json.loads(json.dumps(b)); [r.__setitem__('features', [f for f in r['features'] if f.get('kind') != 'boundary']) for r in x['reconstructions'] if r['id'] == 'seaboard-1776']; ff = []; C.border_rules(x, ff, [])
    if not ff: fails.append('format: lines_from naming a map with no boundary was not refused')
    r = subprocess.run(['git', '-C', ROOT, 'diff', '--quiet', 'origin/main', '--', 'data/recon/sc-1775.geojson'])
    if r.returncode: fails.append('format: data/recon/sc-1775.geojson differs from main')
    try:
        old = json.loads(subprocess.run(['git', '-C', ROOT, 'show', 'origin/main:data/recon/seaboard-1776.geojson'], capture_output=True, text=True, check=True).stdout)
        new = json.load(open(os.path.join(ROOT, 'data', 'recon', 'seaboard-1776.geojson'), encoding='utf-8'))
        O = {f['properties']['id']: f for f in old['features']}; N = {f['properties']['id']: f for f in new['features']}
        def line(f, k): return dict(f, properties={a: b for a, b in f['properties'].items() if not (k in SURER and a in ('precision_m', 'basis'))}) if f else None
        changed = [k for k in O if line(O[k], k) != line(N.get(k), k)]; added = [k for k in N if k not in O]
        if changed: fails.append('format: seaboard-1776 lines changed that are not Fix 8b\'s: %s' % changed[:5])
        other = [k for k in added if not k.startswith('SB76-BND-X-') and k != 'SB76-ROAD-RICHMOND-SPUR']   # the spur: D-457, 24 Dec 2026
        if other: fails.append('format: seaboard-1776 gained features that are not SB76-BND-X: %s' % other)
        notes.append('format: seaboard-1776 keeps its %d features and adds %d lines (%d not run)' % (len(O), len(added), sum(1 for k in added if N[k]['properties'].get('run') == 'no')))
    except subprocess.CalledProcessError: notes.append('format: origin/main not reachable; the seaboard-1776 comparison was skipped')
    return fails, notes


def browser(serve, sizes):
    from playwright.sync_api import sync_playwright
    fails, notes = [], []
    b = built(); P = b['playback']; D = P['borders']; un = set(D.get('unrun') or [])
    bnd = {f['id']: f for r in b['reconstructions'] for f in r['features'] if f.get('kind') == 'boundary'}
    srv, port = serve(); url = 'http://127.0.0.1:%d%s' % (port, BASE)
    exe = next((p for p in ('/usr/bin/google-chrome', '/usr/bin/chromium') if os.path.exists(p)), None)
    views = b['views']; dates = {v['n']: v['to'] for v in views}
    with sync_playwright() as pw:
        br = pw.chromium.launch(executable_path=exe, args=['--use-gl=swiftshader', '--enable-webgl', '--ignore-gpu-blocklist']) if exe else pw.chromium.launch()
        for w, h in sizes:
            for vw in (1, 2, 3, 4):   # Fix 12 (15 Dec 2026): Gate 0, the fifth step, is off
                tag = '%dx%d %s' % (w, h, 'View %d' % vw)
                pg = br.new_page(viewport={'width': w, 'height': h}); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
                pg.goto(url + '#vw=%d' % vw); pg.wait_for_timeout(2500)
                pg.evaluate('__wm.viewGo(%d,"play")' % (vw - 1))
                recs = []
                for k in range(40):
                    pg.wait_for_timeout(2000); r = pg.evaluate(NOW); recs.append(r)
                    if r['mode'] == 'complete' or r['phase'] == 'end' or (vw == 1 and k >= 3): break
                pg.close()
                if errs: fails.append('%s: page errors %s' % (tag, errs[:2]))
                styles, feats, hit, nums, under, scs = set(), {}, {}, set(), 0, []
                for r in recs:
                    if r['phase'] == 'ease': continue   # the camera's opening ease: names are laid again when it stops
                    styles |= {tuple(s) for s in r['style']}
                    for kk, vv in r['feats'].items(): feats.setdefault(kk, set()).update(vv)
                    for kk, vv in r['hit'].items(): hit[kk] = max(hit.get(kk, 0), vv)
                    nums |= {n for n, c in r['nums']}; under = max(under, r['under'])
                    if r['boxTop'] is False: fails.append('%s: the box is not over the map at its middle' % tag)
                    if r.get('sc'): scs.append(r['sc'])
                for lid, dash, width, op, cap in styles:
                    wx = json.loads(width); dotted = lid.endswith('-boundu')
                    want_w = D.get('dot_width') if dotted else D['width']
                    if abs(op - D['opacity']) > 1e-6 or not (isinstance(wx, list) and abs(wx[4] - want_w) < 1e-6) or json.loads(dash) != (D.get('dot_dash') if dotted else D['dash']) or cap != ('round' if dotted else 'butt'):
                        fails.append('%s: %s is not in the page\'s %s style (%s %s %s %s)' % (tag, lid, 'dotted' if dotted else 'dashed', dash, width, op, cap))
                for fid, layers in feats.items():
                    kinds = {('dotted' if l.endswith('-boundu') else 'dashed') for l in layers}
                    if len(layers) > 1: fails.append('%s: %s drawn by two layers %s' % (tag, fid, sorted(layers)))
                    if (fid in un) != (kinds == {'dotted'}): fails.append('%s: %s drawn %s, but it was %s by 1780' % (tag, fid, '/'.join(sorted(kinds)), 'not run' if fid in un else 'run'))
                    f = bnd.get(fid); day = dates.get(vw, views[-1]['to'])
                    if f and f.get('to') and f['to'] < day[:10]: fails.append('%s: %s is drawn though it ended %s' % (tag, fid, f['to']))
                col = {kk: vv for kk, vv in hit.items() if '|al' in kk and kk.split('|al')[0] in COLONIES}
                oth = sorted({kk.split(' x ')[0].replace('|al', '') for kk in hit if kk not in col})
                if col and w >= 1366: fails.append('%s: colony lines through colony names: %s' % (tag, ', '.join('%s (%d)' % kv for kv in sorted(col.items()))))
                elif col: notes.append('%s: %s, colony lines touch: %s' % (tag, 'on a phone, where the map places the names itself (name_at is off under 1100 px)' if w < 1100 else
                    'under 1366 px wide, where a search of every spot found none clear for this name (Fix 8b, D-255)', ', '.join('%s (%d)' % kv for kv in sorted(col.items()))))
                if vw in (1, 3) and w == 1440:
                    for need in ('NC75-BND-VA', 'SC75-BND-NC-1764E', 'PROV-SC-GA-SAVANNAH', 'PROV-NC-SC-WEST', 'SB76-BND-X-VA-NC-CUMBERLAND', 'SB76-BND-X-PA-WEST', 'SB76-BND-X-MD-VA-POTOMAC'):
                        if need not in feats: fails.append('%s: %s is not drawn' % (tag, need))
                if vw == 4 and w == 1440:
                    for need in ('SB76-BND-X-NC-35N', 'PROV-SC-GA-SAVANNAH', 'PROV-SC-GA-TUGALOO'):
                        if need not in feats: fails.append('%s: %s is not drawn' % (tag, need))
                for s in scs:
                    if s['bad']: fails.append('%s: SOUTH CAROLINA: %s' % (tag, '; '.join(s['bad'][:4])))
                sctxt = (' SOUTH CAROLINA at %s, line %d px, %.1f px from a colony line;' % (tuple(scs[-1]['at']), scs[-1]['line'], scs[-1]['dmin'])) if scs else ''
                notes.append('%s: %d samples, %d lines (%d dotted),%s %d points of line under the box; under numbers %s; other names crossed: %s' % (
                    tag, len(recs), len(feats), sum(1 for k in feats if k in un), sctxt, under, sorted(nums) or 'none', ', '.join(oth) or 'none'))
        br.close()
    return fails, notes


def seam_check(serve):
    """The 77 W seam on screen at View 1 and View 3 (1440x900), from the built file's own ends of the two Virginia lines."""
    from playwright.sync_api import sync_playwright
    from consistency_check import unpack
    b = built(); fs = {f['id']: f for r in b['reconstructions'] for f in r['features']}
    def pts(f):
        at = f['at']; rings = [unpack(q) for q in at] if isinstance(at, list) else [unpack(at)]
        return [p for ring in rings for p in ring]
    a, c = pts(fs['SB76-BND-13']), pts(fs['NC75-BND-VA'])
    ea = min(a, key=lambda p: p[0]); ec = max(c, key=lambda p: p[0])
    srv, port = serve(); url = 'http://127.0.0.1:%d%s' % (port, BASE); out = []
    with sync_playwright() as pw:
        br = pw.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--use-gl=swiftshader', '--enable-webgl', '--ignore-gpu-blocklist'])
        for vw in (1, 3):
            pg = br.new_page(viewport={'width': 1440, 'height': 900}); pg.goto(url + '#vw=%d' % vw); pg.wait_for_timeout(5000)
            out.append((vw, pg.evaluate(SEAM, [ea, ec]))); pg.close()
        br.close()
    return out, ea, ec


def main():
    import check_preview_browser as CP
    fails, notes = formats()
    if '--format' in sys.argv:   # 21 Dec 2026 (the check diet): the rows and the exporter's refusals alone, for the quick tier
        for n in notes: print('    ' + n)
        for x in fails: print('FAIL ' + x)
        return 1 if fails else 0
    sizes = ((1440, 900), (390, 844)) if '--quick' in sys.argv else SIZES
    try:
        sm, ea, ec = seam_check(CP.serve)
        for vw, d in sm:
            if d > 1: fails.append('View %d 1440x900: the two Virginia lines end %.1f px apart at 77 W' % (vw, d))
        notes.append('seam: seaboard-1776 ends at %s, sc-1775 at %s; on screen %s px apart' % (ea, ec, ', '.join('%.2f' % d for vw, d in sm)))
    except Exception as e: fails.append('seam: could not be measured (%s)' % e)
    f2, n2 = browser(CP.serve, sizes); fails += f2; notes += n2
    for n in notes: print('    ' + n)
    if fails:
        for f in fails: print('FAIL ' + f)
        return 1
    print('fix 8b borders: all checks kept'); return 0


if __name__ == '__main__':
    sys.exit(main())
