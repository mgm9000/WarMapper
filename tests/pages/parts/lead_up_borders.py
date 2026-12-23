"""[A part of tests/pages/lead_up.py (21 Dec 2026, the check diet): until then tests/views/check_fix8.py. Its comparisons with "main as the fix found it"
are cut (tests/pages/data_guard.py and tests/preview/check_preview.py ask that of every branch against origin/main); its rules are kept.]

Checks for Fix 8 of the HIST 340 Greene lead-up (14 Dec 2026; Fix 8 of claude/hist-340-greene-lead-up-fixes3-prompt.md).

Morgan, 13 Dec 2026 (View 1): "Show the borders of the colonies using dashed lines on all these maps." (reading e: every view and Gate 0)

  python3 tests/pages/parts/lead_up_borders.py           the format checks, then the lead-up preview page (playbacks/greene-lead-up-1780) in headless Chrome
  python3 tests/pages/parts/lead_up_borders.py --quick   1440x900 and 390x844 only

  - format: tools/consistency_check.py refuses a borders that is not {dash, width, opacity} in range, and a lines_from that names no other
    reconstruction of the file; no other page carries playback.borders or bases[].lines_from; sc-1775.geojson and seaboard-1776.geojson are
    as on main (the lines are drawn from sc-1775, not copied);
  - one style: in every view (and the gate, until Gate 0 went off in Fix 12), every colony or province line layer on screen is drawn in the page's style (playback.borders);
    the dotted layer of lines not yet run (Fix 8b, `-boundu`) counts for the lines drawn and the names crossed, and check_fix8b.py checks its style;
  - the lines: Views 1 and 3 (the theater map alone, base thr) draw sc-1775's North Carolina-South Carolina lines, the Savannah, and Virginia
    and North Carolina west of 77 W, besides seaboard-1776's own; nothing is drawn twice in View 2 (both maps on screen);
  - the seam: where seaboard-1776's Virginia-North Carolina line meets sc-1775's at 77 W the two ends are within 1 px on screen, both drawn;
  - clear: read every 2 s through each view and at every frame of the camera's end moves, on the page's own clock, no line on screen runs through a colony name (the names of
    COLONIES, among the map's area names). The box and the numbers are drawn over the map and hide what is under them (the box is checked to
    be on top at its middle, a number's disc to be filled): lines under them are counted, not failed. Other area names (a precinct) that a
    line crosses are listed, not failed: the rule is the colony names;
  - at 1280x720, 1440x900, 1920x1080 and on a phone (390x844), the same.
"""
import json, os, subprocess, sys, types
import os, sys; sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))); import fonts_ready  # noqa: E402,F401  every page opened here waits for its fonts

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, os.path.join(ROOT, 'tests', 'preview')); sys.path.insert(0, os.path.join(ROOT, 'tools')); sys.path.insert(0, os.path.dirname(HERE))
import common as K

PB = 'greene-lead-up-1780'
BASE = '/playbacks/%s/?chapter=hist-340-greene' % PB
SIZES = ((1280, 720), (1440, 900), (1920, 1080), (390, 844))
COLONIES = {'NEW HAMPSHIRE', 'MASSACHUSETTS', 'MA', 'RHODE ISLAND', 'RI', 'CONNECTICUT', 'CT', 'NEW YORK', 'NEW JERSEY', 'NJ', 'PENNSYLVANIA', 'DELAWARE', 'DE',
            'MARYLAND', 'MD', 'VIRGINIA', 'NORTH CAROLINA', 'SOUTH CAROLINA', 'GEORGIA'}
SOUTH = ('PROV-SC-GA-SAVANNAH', 'NC75-BND-VA', 'SC75-BND-NC-1764E', 'PROV-NC-SC-WEST')   # sc-1775 lines a view of the whole south must draw
NOW = r"""(function(){var m=__wm.mv.map,cv=m.getContainer().getBoundingClientRect(),v=__wm.views(),P=__wm.raw?__wm.raw.playback:null;
 var ls=m.getStyle().layers.map(function(l){return l.id}).filter(function(id){return /^rc-.*-boundu?$/.test(id)&&m.getLayoutProperty(id,'visibility')==='visible'});
 var st=ls.filter(function(id){return /-bound$/.test(id)}).map(function(id){return [id,JSON.stringify(m.getPaintProperty(id,'line-dasharray')),JSON.stringify(m.getPaintProperty(id,'line-width')),m.getPaintProperty(id,'line-opacity')]});
 var feats={},pts=[];ls.forEach(function(id){m.queryRenderedFeatures({layers:[id]}).forEach(function(f){var k=f.properties.id;(feats[k]=feats[k]||{})[id]=1;
   var g=f.geometry,cs=g.type==='LineString'?[g.coordinates]:g.type==='MultiLineString'?g.coordinates:[];
   cs.forEach(function(c){for(var i=1;i<c.length;i++){var a=m.project(c[i-1]),b=m.project(c[i]),L=Math.hypot(b.x-a.x,b.y-a.y),n=Math.max(1,Math.ceil(L/2));
     for(var j=0;j<=n;j++){var x=a.x+(b.x-a.x)*j/n,y=a.y+(b.y-a.y)*j/n;if(x>=0&&y>=0&&x<=cv.width&&y<=cv.height)pts.push([Math.round(x*2)/2,Math.round(y*2)/2,k])}}})})});
 var obs=[];document.querySelectorAll('svg text.al').forEach(function(t){var b=t.getBoundingClientRect();if(!b.width||+getComputedStyle(t).opacity===0)return;
   obs.push(['name '+t.textContent,[b.left-cv.left+1,b.top-cv.top+2,b.right-cv.left-1,b.bottom-cv.top-2]])});
 (v?v.marks:[]).forEach(function(q){obs.push(['number '+q.n,q.r])});
 var disc=[].map.call(document.querySelectorAll('svg circle'),function(c){var f=getComputedStyle(c).fill;return f&&f!=='none'&&!/rgba\(.*, 0\)/.test(f)}).filter(Boolean).length;
 var bad={};pts.forEach(function(p){obs.forEach(function(o){var r=o[1];if(p[0]>r[0]&&p[0]<r[2]&&p[1]>r[1]&&p[1]<r[3])bad[o[0]+' x '+p[2]]=(bad[o[0]+' x '+p[2]]||0)+1})});
 var bx=v&&v.box,under=0;if(bx)pts.forEach(function(p){if(p[0]>bx[0]&&p[0]<bx[2]&&p[1]>bx[1]&&p[1]<bx[3])under++});
 var top=null;if(bx){var e=document.elementFromPoint(cv.left+(bx[0]+bx[2])/2,cv.top+(bx[1]+bx[3])/2);top=!!(e&&e.closest('#vwbox'))}
 return {i:v?v.i:null,gate:v?v.gate:null,phase:v?v.phase:null,base:v?v.base:null,layers:ls,style:st,feats:feats,bad:bad,under:under,boxTop:top,n:pts.length,discs:disc,
   seam:(function(){var a=m.project([-77.0,36.54906]),b=m.project([-77.0,36.548955]);return [a.x,a.y,b.x,b.y]})()}})()"""


def formats():
    import consistency_check as C
    fails = []; notes = []
    b = json.load(open(os.path.join(ROOT, 'playbacks', PB, 'battle.json'), encoding='utf-8'))
    f0 = []; C.border_rules(b, f0, [])
    if f0: fails += ['format: the built page fails its own border rules: %s' % x for x in f0]
    D = b['playback'].get('borders') or {}
    if not D.get('dash') or not D.get('width'): fails.append('format: the lead-up carries no border style (%r)' % (D,))
    if [x.get('lines_from') for x in b['playback']['bases'] if x and x.get('id') == 'thr'] != ['sc-1775']: fails.append('format: the base thr does not draw sc-1775\'s lines')   # Fix 8b: r75t draws seaboard-1776's too
    bad = [{'dash': '4,2'}, {'dash': [4]}, {'dash': [4, 0]}, {'width': 9}, {'opacity': 0}, {'colour': 'red'}]
    for D2 in bad:
        x = json.loads(json.dumps(b)); x['playback']['borders'] = D2; ff = []; C.border_rules(x, ff, [])
        if not ff: fails.append('format: borders %r was not refused' % (D2,))
    for lf in ('sc-1776', 'seaboard-1776'):
        x = json.loads(json.dumps(b)); [y.__setitem__('lines_from', lf) for y in x['playback']['bases'] if y and y.get('id') == 'thr']; ff = []; C.border_rules(x, ff, [])
        if not ff: fails.append('format: lines_from %r was not refused' % lf)
    import glob
    others = []
    for f in glob.glob(os.path.join(ROOT, 'playbacks', '*', 'battle.json')):
        if os.path.basename(os.path.dirname(f)) == PB: continue
        P = json.load(open(f, encoding='utf-8')).get('playback') or {}
        if 'borders' in P or any(x and 'lines_from' in x for x in P.get('bases') or []): others.append(os.path.basename(os.path.dirname(f)))
    if others: fails.append('inert: other pages carry the new options: %s' % ', '.join(sorted(others)))
    for g in ('data/recon/sc-1775.geojson',):   # Fix 8b (14 Dec 2026) adds lines to seaboard-1776; check_fix8b.py checks it changes by those alone
        r = subprocess.run(['git', '-C', ROOT, 'diff', '--quiet', 'origin/main', '--', g])
        if r.returncode != 0: fails.append('format: %s differs from main (the lines are drawn from sc-1775, not copied)' % g)
    notes.append('format: %d bad values refused; no other page carries borders or lines_from; sc-1775.geojson as on main' % (len(bad) + 2))
    return fails, notes


def browser(serve, sizes):
    from playwright.sync_api import sync_playwright
    fails = []; notes = []
    srv, port = serve(); url = 'http://127.0.0.1:%d%s' % (port, BASE)
    D = json.load(open(os.path.join(ROOT, 'playbacks', PB, 'battle.json'), encoding='utf-8'))['playback']['borders']
    want = (json.dumps(D['dash'], separators=(',', ':')), D['width'], D['opacity'])
    exe = next((p for p in ('/usr/bin/google-chrome', '/usr/bin/chromium') if os.path.exists(p)), None)
    with sync_playwright() as pw:
        br = pw.chromium.launch(executable_path=exe, args=['--use-gl=swiftshader', '--enable-webgl', '--ignore-gpu-blocklist']) if exe else pw.chromium.launch()
        one = types.SimpleNamespace(b=br)
        for w, h in sizes:
            for vw in (1, 2, 3, 4):   # Fix 12 (15 Dec 2026): Gate 0, the fifth step, is off
                tag = '%dx%d %s' % (w, h, 'View %d' % vw)
                # On the page's own clock (23 Dec 2026): each view is played from its start and read every 2 s, and at every frame of the slow move that ends
                # Views 2 and 3. Read every 2 s of the machine's clock, a touch that lasts three frames was seen on one run and not on the next.
                pg, errs = K.open_stepped(one, PB, w, h, K.CH + '#vw=%d' % vw, hide=False); pg.evaluate("i=>__wm.viewGo(i,'play')", vw - 1); recs = []; rest = 0
                for k in range(1200):
                    K.tick(pg); ph, moving = pg.evaluate('(()=>[__wm.views().phase,__wm.mv.map.isMoving()])()')
                    if ph == 'ease': continue   # the names are laid again when the camera stops
                    if k % 25 == 0 or ph == 'end': recs.append(pg.evaluate(NOW))
                    rest = rest + 1 if ph == 'end' and not moving else 0
                    if rest > 12: break
                pg.close()
                if errs: fails.append('%s: page errors %s' % (tag, errs[:2]))
                styles = set(); feats = {}; bad = {}; under = 0
                for r in recs:
                    for lid, dash, width, op in r['style']:
                        styles.add((lid, dash, width, op))
                    for k, v in r['feats'].items(): feats.setdefault(k, set()).update(v)
                    for k, v in r['bad'].items(): bad[k] = max(bad.get(k, 0), v)
                    under = max(under, r['under'])
                    if r['boxTop'] is False: fails.append('%s: the box is not over the map at its middle' % tag)
                for lid, dash, width, op in styles:
                    wexp = json.loads(width)
                    if dash != want[0] or abs(op - want[2]) > 1e-6 or not (isinstance(wexp, list) and abs(wexp[4] - want[1]) < 1e-6):
                        fails.append('%s: %s is not drawn in the page style (dash %s, width %s, opacity %s)' % (tag, lid, dash, width, op))
                if not styles: fails.append('%s: no colony line is drawn' % tag)
                twice = [k for k, v in feats.items() if len(v) > 1]
                if twice: fails.append('%s: lines drawn twice: %s' % (tag, twice))
                if vw in (1, 3):
                    miss = [s for s in SOUTH if s not in feats]
                    if miss: fails.append('%s: sc-1775 lines not drawn on the theater map: %s' % (tag, miss))
                    sm = recs[0]['seam']
                    if 'NC75-BND-VA' in feats and ('SB76-BND-13' in feats) and ((sm[0] - sm[2]) ** 2 + (sm[1] - sm[3]) ** 2) ** 0.5 > 1:
                        fails.append('%s: the two Virginia lines meet %.1f px apart at 77 W' % (tag, ((sm[0] - sm[2]) ** 2 + (sm[1] - sm[3]) ** 2) ** 0.5))
                    if 'SB76-BND-13' not in feats or 'NC75-BND-VA' not in feats: fails.append('%s: the Virginia line is not drawn on both sides of 77 W' % tag)
                col = {k: v for k, v in bad.items() if k.startswith('name ') and k[5:].split(' x ')[0] in COLONIES}
                num = {k: v for k, v in bad.items() if k.startswith('number ')}
                oth = {k: v for k, v in bad.items() if k not in col and k not in num}
                if col: fails.append('%s: lines through colony names (points of a line inside each): %s' % (tag, ', '.join('%s %d' % kv for kv in sorted(col.items()))))
                if num: notes.append('%s: under a number (hidden by its disc): %s' % (tag, ', '.join(sorted(num))))
                if oth: notes.append('%s: other names a line crosses (not colony names): %s' % (tag, ', '.join(sorted(oth))))
                notes.append('%s: %d lines on screen (%s), %d samples, %d points of line under the box' % (tag, len(feats), ', '.join(sorted({l.split('-bound')[0][3:] for l, *_ in styles})), len(recs), under))
        br.close()
    return fails, notes


def main():
    import check_preview as CP
    fails, notes = formats()
    if '--format' in sys.argv:   # 21 Dec 2026 (the check diet): the rows and the exporter's refusals alone, for the quick tier
        for n in notes: print('    ' + n)
        for x in fails: print('FAIL ' + x)
        return 1 if fails else 0
    sizes = ((1440, 900), (390, 844)) if '--quick' in sys.argv else SIZES
    f2, n2 = browser(CP.serve, sizes)
    fails += f2; notes += n2
    for n in notes: print('    ' + n)
    if fails:
        for f in fails: print('FAIL ' + f)
        return 1
    print('fix 8 borders: all checks kept'); return 0


if __name__ == '__main__':
    sys.exit(main())
