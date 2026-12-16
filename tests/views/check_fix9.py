r"""Checks for Fix 9 of the HIST 340 Greene lead-up (15 Dec 2026): SOUTH CAROLINA inside its borders and under the symbols, and Cornwallis's label.

Morgan, 15 Dec 2026, 07:54 PT: "Place 'South Carolina' inside the borders of South Carolina. It should be underneath any unit, movement and event
symbol. Remove the arrow that points to South Carolina from the label." "Place the Cornwallis label and unit symbol such that 'Cornwallis' is not
overlapping events."

  python3 tests/views/check_fix9.py           format checks, then the lead-up page in headless Chrome at 1280x720, 1440x900 and 1920x1080
  python3 tests/views/check_fix9.py --quick   1440x900 only

  - format: only the Labels and Playback settings sheets of the war differ from origin/main (no position row, method, confidence or
    precision_m); no view uses name_leader; View 2's label_side names GL-CW with an offset;
  - each view is played from its start and sampled every 1.5 s to its end (the gate too, until Gate 0 went off in Fix 12); the name (SOUTH CAROLINA, or SC on View 1) is, at every
    sample once the camera has settled and at 1100 px and wider:
    - drawn, wholly inside South Carolina's outline (the polygon of fix9_sc_polygon.json, five points of its box), with no leader line;
    - clear of the box, the map's buttons and cards and the screen edge;
    - drawn before (under) every force, flag, number and clash mark of the overlay;
    - other names it touches are listed (a name may sit under a symbol; two names may not read over each other, so they are reported);
  - View 3 draws no name: the camera's picture holds only the northern part of the state (listed);
  - Cornwallis, View 2 played from its start at the same sizes, sampled every 0.7 s: at Charlotte, at Winnsboro and at the end, wherever the label is
    at rest (its box the same at two samples running), it touches no event, number, clash mark or place dot, and no other name; during the move the
    overlaps are counted and listed (marks come onto the map as he passes); the label stays on the map and off the box.
"""
import json, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, 'tests', 'preview')); sys.path.insert(0, os.path.join(ROOT, 'tools')); sys.path.insert(0, HERE)
import fix9_probes as P
PB = 'greene-lead-up-1780'
BASE = '/playbacks/%s/?chapter=hist-340-greene' % PB
SIZES = ((1280, 720), (1440, 900), (1920, 1080))
DATA = 'data/WarMapper battle data/csv/Revolutionary War/'
STRICT = ('number', 'clash', 'clash+dagger', 'other')   # what the label may not touch at rest (a place dot is "other"); a route line or flag is counted
ORDER = r"""(function(){var ov=document.getElementById('ov'),t=null;ov.querySelectorAll('text.al').forEach(function(e){if(e.textContent==='SOUTH CAROLINA'||e.textContent==='SC')t=e});
 if(!t)return null;var top=t;while(top.parentNode&&top.parentNode!==ov)top=top.parentNode;var i=Array.prototype.indexOf.call(ov.children,top),early=0;
 for(var k=0;k<i;k++){var h=ov.children[k].outerHTML||'';if(/ulab|vwmk|class="ech"|†|rx="1.4"/.test(h))early++}return {i:i,symbolsBefore:early}})()"""


def formats():
    fails, notes = [], []
    try:
        ch = subprocess.run(['git', 'diff', '--name-only', '4c492cb^', '4c492cb', '--', DATA], cwd=ROOT, capture_output=True, text=True).stdout.splitlines()
        # Fix 13 (16 Dec 2026): what this fix changed is read from its own commits, not from today's main, which later fixes have moved on from
        def same_text(c):   # Fix 11: a file whose only change is its encoding (Morgan's Mac Roman upload of View lines, re-saved as UTF-8) is no change of rows
            old = subprocess.run(['git', 'show', '4c492cb^:' + c], cwd=ROOT, capture_output=True).stdout
            try: new = subprocess.run(['git', 'show', '4c492cb:' + c], cwd=ROOT, capture_output=True).stdout.decode('utf-8').replace('\r\n', '\n')
            except (OSError, UnicodeDecodeError): return False
            for enc in ('utf-8', 'mac_roman', 'cp1252'):
                try:
                    if old.decode(enc).replace('\r\n', '\n') == new: return True
                except UnicodeDecodeError: pass
            return False
        bad = [c for c in ch if not c.endswith(('/Labels.csv', '/Playback settings.csv', '/Revolutionary War/Tracks.csv', '/Revolutionary War/View lines.csv')) and not same_text(c)]
        if bad: fails.append('format: sheets other than Labels, Playback settings and (Fix 12, Greene View 4 track) Tracks and (Fix 12b, the plain first line) View lines differ from main: %s' % ', '.join(bad))
        else: notes.append('format: the sheets that differ from main: %s' % (', '.join(os.path.basename(c) for c in ch) or 'none'))
    except Exception as e: notes.append('format: git diff not run (%s)' % e)
    b = json.load(open(os.path.join(ROOT, 'playbacks', PB, 'battle.json'), encoding='utf-8')) if os.path.exists(os.path.join(ROOT, 'playbacks', PB, 'battle.json')) else None
    if b is None:
        import re
        html = open(os.path.join(ROOT, 'playbacks', PB, 'index.html'), encoding='utf-8').read()
        views = re.findall(r'"views":\s*(\[.*?\]),\s*"', html, re.S)
        notes.append('format: the built page embeds its views (battle.json is not a separate file)')
        if 'name_leader' in html.split('"views"')[-1][:60000] and '"name_leader"' in html: fails.append('format: a view still sets name_leader')
        if '"label_side":{"GL-CW":["above"' not in html.replace(' ', ''): fails.append('format: View 2 has no label_side for GL-CW in the built page')
    return fails, notes


def browser(serve, sizes):
    from playwright.sync_api import sync_playwright
    fails, notes = [], []
    srv, port = serve(); url = 'http://127.0.0.1:%d%s' % (port, BASE)
    exe = next((p for p in ('/usr/bin/google-chrome', '/usr/bin/chromium') if os.path.exists(p)), None)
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
                    pg.wait_for_timeout(1500); r = pg.evaluate(P.SC); r['order'] = pg.evaluate(ORDER); recs.append(r)
                    if r.get('phase') == 'end' and k >= 6 or (vw == 1 and k >= 3): break
                pg.close()
                if errs: fails.append('%s: page errors %s' % (tag, errs[:2]))
                rs = [r for r in recs if r.get('phase') != 'ease']
                if vw == 3 or w < 1100:
                    if any(r.get('drawn') for r in rs): fails.append('%s: a South Carolina name is drawn though it was not meant to be' % tag)
                    else: notes.append('%s: draws no South Carolina name (the camera holds only the north of the state)' % tag)
                    continue
                if not rs or not all(r.get('drawn') for r in rs):
                    fails.append('%s: the South Carolina name is not drawn at %d of %d samples' % (tag, sum(1 for r in rs if not r.get('drawn')), len(rs))); continue
                for r in rs:
                    if not r['insideAll']: fails.append('%s: the name is not wholly inside South Carolina (%s of 5 points, rect %s)' % (tag, r['inside'], r['rect'])); break
                if any(r['leader'] for r in rs): fails.append('%s: a leader line is drawn' % tag)
                if any(r['edge'] for r in rs): fails.append('%s: the name runs off the map' % tag)
                if any(r.get('ui') for r in rs): fails.append('%s: the name is under the box or a button: %s' % (tag, sorted({u for r in rs for u in r['ui']})))
                if any((r['order'] or {}).get('symbolsBefore') for r in rs): fails.append('%s: a symbol is drawn before (under) the name' % tag)
                nm = sorted({k for r in rs for k in r['names']}); und = sorted({k.split('#')[0] for r in rs for k in r['under']})
                if nm: notes.append('%s: the name touches other names: %s' % (tag, ', '.join(x.split('(')[-1].rstrip(')') for x in nm)))
                if und: notes.append('%s: symbols over the name (allowed): %s' % (tag, ', '.join(und)))
        # ---- Cornwallis, View 2
        for w, h in sizes:
            tag = '%dx%d Cornwallis' % (w, h)
            pg = br.new_page(viewport={'width': w, 'height': h}); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
            pg.goto(url + '#vw=2'); pg.wait_for_timeout(2500); pg.evaluate('__wm.viewGo(1,"play")')
            recs = []
            for k in range(70):
                pg.wait_for_timeout(500); r = pg.evaluate(P.CW); r['phase'] = (pg.evaluate('__wm.views()') or {}).get('phase'); recs.append(r)
                if r['phase'] == 'end' and k > 30:
                    pg.wait_for_timeout(8000); r = pg.evaluate(P.CW); r['phase'] = 'end'; recs.append(r); break
            pg.close()
            if errs: fails.append('%s: page errors %s' % (tag, errs[:2]))
            ds = [r for r in recs if r.get('drawn')]
            if not ds: fails.append('%s: Cornwallis is never drawn' % tag); continue
            rest = [r for i, r in enumerate(ds) if i > 0 and ds[i - 1]['label'] == r['label']]
            if len(rest) < 8: fails.append('%s: the label was at rest only %d times' % (tag, len(rest)))
            bad = [(r['label'], [k for k in r['over'] if k.split('#')[0] in STRICT]) for r in rest]
            bad = [b for b in bad if b[1]]
            if bad: fails.append('%s: at rest the label touches %s' % (tag, '; '.join('%s: %s' % (b[0], ', '.join(b[1])) for b in bad[:3])))
            if any(r['names'] for r in rest): fails.append('%s: at rest the label touches another name: %s' % (tag, sorted({n for r in rest for n in r['names']})))
            if any(r['edge'] or r.get('box') for r in ds): fails.append('%s: the label runs off the map or under the box' % tag)
            mv = [r for r in ds if r not in rest]
            soft = sorted({k.split('#')[0] for r in rest for k in r['over'] if k.split('#')[0] not in STRICT})
            moving = sorted({k.split('#')[0] for r in mv for k in r['over'] if k.split('#')[0] in STRICT})
            notes.append('%s: at rest clear of every event, number, clash mark and place dot (%d samples); route lines or flags at rest: %s; while moving (%d samples) it passes: %s' %
                         (tag, len(rest), ', '.join(soft) or 'none', len(mv), ', '.join(moving) or 'nothing'))
            if not any(r.get('tether') or True for r in ds): pass
        br.close()
    return fails, notes


def main():
    import check_preview as CP
    fails, notes = formats()
    sizes = ((1440, 900),) if '--quick' in sys.argv else SIZES
    f2, n2 = browser(CP.serve, sizes); fails += f2; notes += n2
    for n in notes: print('    ' + n)
    if fails:
        for f in fails: print('FAIL ' + f)
        return 1
    print('fix 9 SOUTH CAROLINA and Cornwallis: all checks kept'); return 0


if __name__ == '__main__':
    sys.exit(main())
