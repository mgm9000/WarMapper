r"""The regression check of the lead-up, "Greene takes command, 1780" (`greene-lead-up-1780`, a preview-only page in four views), from the HIST
340 Greene chapter (21 Dec 2026, the check diet: what check_fix4 to check_fix9, check_fix12 and check_fix18 asked of this page, without their
snapshots).

  python3 tests/pages/lead_up.py                the quick tier: the views' settings and the exporter's refusals (no browser), the four views played
                                                through at 1440x900, a phone
  python3 tests/pages/lead_up.py --tier full    and at 1920x1080 and 1280x720, Back through the views, and the walks of the lead-up fixes at their
                                                sizes (tests/pages/parts/lead_up_*.py)

Rules and decisions (Lead-up Fixes 1 to 9 and Chapter Fix 12, D-180..D-259, D-275..D-282):
  - D-222..D-229 (Lead-up Fix 5): View 2's numbers 1 to 4 and 6 come on 2 s apart, the eighteen raids with number 5; View 4's 1 to 6, 2 s apart, each
    plan arrow with its number; nothing drawn while the camera eases (Next and Back); the camera stands still through the beats, then moves for
    about 6 s to a map with Savannah and the three colony names; View 4 drags past the edge of the 1775 map;
  - D-230..D-234 (Fix 6): View 3 about 39 s, the slow move after it; View 2's box and its line 5; D-235..D-250 (Fix 7, 7b): Greene's ride steady, no
    halt, an arrow ahead; Cornwallis to Winnsboro on number 6's beat, then Gates to Charlotte, each with his line, which fades; the line that is
    lit is always in the visible part of the box; Back shows each view whole, at its own camera, with no line of a move;
    (until 23 Dec 2026 the walks lead_up_beats, lead_up_view3 and lead_up_moves asked these on the machine's clock: tests/retired/)
  - D-243..D-255 (Fix 8, 8b, SR-37): the colony lines of 1780, dashed and dotted, in one style, clear of the colony names;
  - D-256..D-259 (Fix 9): SOUTH CAROLINA inside its borders and under the symbols; Cornwallis's label clear of the events;
  - D-275..D-282 (Fix 12, 12b): Greene an army (XXXX, the cross and HQ) on View 4; Gate 0 off; View 4's first line plain (and, 26 Dec 2026, View 1's lines 1 and 2); D-325..D-332 (Fix 18):
    the supply line number 6 at two places;
  - SR-66: the box covers no force, flag, number or clash at any frame; the page from the chapter about 89 s (D-403);
  - SR-24 and D-367..D-386 (Fix 21): a phone has no box over the map, a card, no source lines;
  - 23 Dec 2026: "MD" and "DE" on Views 1 and 3 at every screen size, with a short line to the state on phones only (lead_up_md_de);
  - 23 Dec 2026 (D-426, D-258): the fitted 1776 map opens from the i button, at 1440x900 and on a phone; the brief that had it is retired.
"""
import json, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C

PAGE = 'greene-lead-up-1780'; LENGTH = (80, 98)
CHARLOTTE = [-80.84333, 35.22694]; WINNSBORO = [-81.08806, 34.37694]; HILLSBOROUGH = [-79.0956, 36.0736]
RAIDS = {'GLC-17', 'GLC-18', 'GLC-20', 'GLC-RM', 'GLC-21', 'GLC-22', 'GLC-23', 'GLC-24', 'GLC-26', 'GLC-27', 'GLC-28', 'GLC-29', 'GLC-30',
         'GLC-CH', 'GLC-31', 'GLC-33', 'GLC-34', 'GLC-35'}
LINE5 = 'Numerous raids and skirmishes throughout this period. Americans win 13 of 18.'   # Morgan's words (15 Dec 2026)
BOX_MAX = {(1280, 720): 144, (1440, 900): 14, (1920, 1080): 0}   # the most View 2's box may be too long, px (Lead-up Fix 6)
KEPT_NAMES = ('NORTH CAROLINA', 'MA', 'CT', 'NJ', 'DE')          # drawn before View 3's slow move, so drawn after it
# a view as it starts to play or as it stands at its end
STANDS = """(()=>{const c=%s,v=__wm.views(),b=document.getElementById('vwbox'),l=b&&b.querySelectorAll('.vwl')[4],m=__wm.mv.map,q=m.getCenter(),z=m.getContainer().getBoundingClientRect();
 const R=e=>{const r=e.getBoundingClientRect();return [r.left-z.left,r.top-z.top,r.right-z.left,r.bottom-z.top]};
 return {clear:c,i:v.i,gate:v.gate,next:(document.getElementById('vwnext')||{}).textContent||'',lines:v.lines.map(x=>x.state),cam:[q.lng,q.lat,m.getZoom()],
  over:b?b.scrollHeight-b.clientHeight:0,line5:l?l.textContent.replace(/^5/,'').trim():null,icons:l?l.querySelectorAll('svg.oic').length:0,
  marks:v.marks.map(x=>[x.n,x.r]),hits:v.hits.map(x=>[x.id,x.r]),names:[...document.querySelectorAll('svg text')].map(t=>[t.textContent,R(t)]).filter(x=>['Salisbury',"Oliphant's Mill"].includes(x[0])&&x[1][2]>x[1][0])}})()""" % C.CLEAR
C.MORE[PAGE] = {'points': [CHARLOTTE, WINNSBORO, HILLSBOROUGH], 'at_end': STANDS}


def text_rows(rep):
    """24 Dec 2026 (D-445, D-446): the dates and the one rating of the audit rows, as built"""
    tr = {t['id']: t for t in C.battle(PAGE)['tracks']}; st = {s['id']: s for s in tr['GL-SA']['steps']}
    rep.ok(st['GL-SA-01']['end'] == ['1780-11-05'] * 2 and st['GL-SA-03']['start'] == ['1780-11-28'] * 2, 'D-445: GL-SA-01 ends %s, GL-SA-03 starts %s' % (st['GL-SA-01']['end'], st['GL-SA-03']['start']))
    rep.ok(st['GL-SA-01']['time_basis'].startswith('Both days are inferred'), 'D-446: GL-SA-01 does not say both its days are inferred')
    p2 = [i for t in tr.values() for i in t.get('intents', []) if i['id'] == 'GL-GR-P2']
    rep.ok(p2 and all(i['confidence'] == 'low' and i['location']['confidence'] == 'low' for i in p2), 'D-446: GL-GR-P2 is not rated low')
    rep.ok('(10 to 25 Nov)' not in json.dumps(C.battle(PAGE), ensure_ascii=False), "D-445: View 2's panel still dates Gates's march 10 to 25 Nov")


def spur(rep):
    """24 Dec 2026 (D-457): the spur to Richmond joins the Falmouth to Petersburg road, says it is inferred and low, and Greene's ride lies on it both ways"""
    G = {f['properties']['id']: f for f in json.load(open(os.path.join(C.ROOT, 'data', 'recon', 'seaboard-1776.geojson'), encoding='utf-8'))['features']}
    s = G.get('SB76-ROAD-RICHMOND-SPUR'); road = G['SB76-ROAD-FALMOUTH-PETERSBURG']['geometry']['coordinates']
    if not rep.ok(s, 'D-457: no spur to Richmond on seaboard-1776'): return
    p, (a, z) = s['properties'], s['geometry']['coordinates']
    rep.ok((p['method'], p['confidence']) == ('interpolated', 'low') and p['basis'].startswith('Inferred: ') and 'Method: ' in p['basis'], 'D-457: the spur does not say it is inferred, low, and how it was drawn')
    st = {k['id']: k for t in C.battle(PAGE)['tracks'] if t['id'] == 'GL-GR' for k in t['steps']}
    rep.ok(a in road and z == st['GL-GR-07']['at'][0], 'D-457: the spur does not run from the road to Richmond: %s to %s' % (a, z))
    rep.ok(st['GL-GR-07']['via'][-2:] == [a, z] and st['GL-GR-08']['via'][:2] == [z, a], "D-457: Greene's ride leaves the spur: %s, %s" % (st['GL-GR-07']['via'][-2:], st['GL-GR-08']['via'][:2]))


# how sure each main road of the seaboard is, in metres, and the towns whose left-out error its basis gives (names as in pipeline/georef/sb1776_fit.json)
SURE = {'NY-PHILADELPHIA': (15000, ()), 'PHILADELPHIA-YORK': (15000, ()), 'PHILADELPHIA-BALTIMORE': (30000, ('Philadelphia', 'Baltimore')),
        'BALTIMORE-ANNAPOLIS': (30000, ('Baltimore', 'Annapolis')), 'YORK-ALEXANDRIA': (25000, ('York', 'Alexandria')),
        'ANNAPOLIS-CROSS': (30000, ('Baltimore', 'Annapolis', 'Alexandria')), 'ALEXANDRIA-FALMOUTH': (25000, ('Alexandria', 'Falmouth')),
        'FALMOUTH-PETERSBURG': (25000, ('Falmouth', 'Westham', 'Petersburg')), 'RICHMOND-SPUR': (25000, ()), 'PETERSBURG-OCCANEECHEE': (30000, ('Petersburg', 'Hillsborough'))}


def road_sure(rep):
    """27 Dec 2026 (D-256): each seaboard road is as sure as the fit allows, gives the fit's own figures as its reason, and stays low; the page and its About text agree"""
    fit = {c['name'].split(' (')[0].split(',')[0]: c['left_out_km'] for c in json.load(open(os.path.join(C.ROOT, 'pipeline', 'georef', 'sb1776_fit.json'), encoding='utf-8'))['controls']}
    b = C.battle(PAGE); rec = next(r for r in b['reconstructions'] if r['id'] == 'seaboard-1776')
    file = {f['properties']['id']: f['properties'] for f in json.load(open(os.path.join(C.ROOT, 'data', 'recon', 'seaboard-1776.geojson'), encoding='utf-8'))['features']}
    page = {f['id']: f for f in rec['features'] if f['id'].startswith('SB76-ROAD-')}
    rep.ok(set(page) == {'SB76-ROAD-' + k for k in SURE}, 'D-256: a seaboard road with no figure set for it, or one gone: %s' % sorted(set(page) ^ {'SB76-ROAD-' + k for k in SURE}))
    for k, (m, towns) in SURE.items():
        for where, p in (('the file', file.get('SB76-ROAD-' + k)), ('the page', page.get('SB76-ROAD-' + k))):
            if not p: continue
            rep.ok(p['precision_m'] == m and p['confidence'] == 'low', 'D-256: %s in %s says %s m, %s (%d, low wanted)' % (k, where, p['precision_m'], p['confidence'], m))
            miss = [t for t in towns if '%.1f' % fit[t] not in p['basis'] or t not in p['basis']]
            rep.ok(not miss, "D-256: %s in %s does not give the fit's own error for %s" % (k, where, ', '.join(miss)))
            if m != 15000: rep.ok('good to about %d km' % (m / 1000) in p['basis'], 'D-256: the basis of %s in %s does not say %d km' % (k, where, m / 1000))
    said = 'good to about 15 km from New York to Philadelphia and York, and to 25 to 30 km south of there'
    rep.ok(said in ' '.join(b['playback']['about']) and said in next(l for l in rec['layers'] if l['id'] == 'roads')['how'], 'D-256: the About text or the road layer gives other figures for the roads')


def opening_lines(rep):
    """26 Dec 2026 (D-282): View 1's two opening sentences have no dash; 27 Dec 2026: nor has the dated line under them"""
    got = [x.get('kind') for x in C.battle(PAGE)['views'][0]['lines'][:3]]
    rep.ok(got == ['plain', 'plain', 'plain'], 'D-282: View 1 lines 1 to 3 are kind %s (plain, plain, plain wanted)' % got)


def arrow(rep):
    """27 Dec 2026 (D-195): the tip of the plan arrow toward Ninety Six stands just short of the town, inferred, low, 40 km"""
    b = C.battle(PAGE); a = [x for t in b['tracks'] if t['id'] == 'GL-MO' for x in t['intents'] if x['id'] == 'GL-MO-P2'][0]
    town = [p for p in b['places'] if p['id'] == 'GLP21'][0]['at']
    km = math.hypot((a['to'][0] - town[0]) * 111.32 * math.cos(math.radians(town[1])), (a['to'][1] - town[1]) * 110.9)
    rep.ok(3 < km < 12, "D-195: the arrow's tip is %.1f km from Ninety Six" % km)
    rep.ok((a['method'], a['confidence'], a['kind']) == ('inferred', 'low', 'plan') and 'threat' in json.dumps(a), 'D-195: the arrow toward Ninety Six is %s' % {k: a.get(k) for k in ('method', 'confidence', 'kind')})


def formats(rep):
    opening_lines(rep)
    arrow(rep)
    text_rows(rep)
    spur(rep)
    road_sure(rep)
    fitted_formats(rep)
    C.part(rep, 'lead_up_files')                   # Fixes 5, 6 and 7: the exporter refuses bad beats, fades, fits and moves; no other page carries them; View 2's line 5 is Morgan's words and true; View 3's seconds and end_fit
    C.part(rep, 'lead_up_borders', '--format')     # Fix 8: borders and lines_from
    C.part(rep, 'lead_up_borders_1780', '--format')  # Fix 8b: border_rules
    C.part(rep, 'lead_up_view4', '--format')       # Fix 12: Greene's own track on View 4, Gate 0 off, the gate rows kept
    rep.ok(not C.battle(PAGE).get('gates'), 'format: the lead-up has a gate of its own')


def away(p, q): return ((p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2) ** .5


def lit_line(F, rep, W):
    """the line that is lit is inside the visible part of the box, 0.8 s after it changes; the box starts at its top (Lead-up Fix 7)"""
    F = [r for r in F if r.get('x')]
    if not F: return
    rep.ok(F[0]['x']['st'] <= 1, '%s: the box did not start at its top (%d px down)' % (W, F[0]['x']['st'])); last = None; since = 0
    for k, r in enumerate(F):
        x = r['x']
        if x['cn'] != last: last = x['cn']; since = k
        q = x.get('cur')
        if q and (k - since) * C.STEP / 1000 > 0.8 and (q[0] < -2 or q[1] > q[2] + 2): rep.fail('%s: line %d is lit and out of the box\'s view (%s)' % (W, x['cn'] + 1, [round(z) for z in q])); return


def slow_move(F, rep, W):
    """after a view's last number the camera makes one move of about 6 s (end_fit, end_seconds)"""
    E = [r for r in F if r.get('ph') == 'end']; mv = [k for k, (a, c) in enumerate(zip(E, E[1:])) if max(abs(p - q) for p, q in zip(a['c'], c['c'])) > 1e-6]
    if rep.ok(mv, '%s: no slow move after the last number' % W):
        d = (mv[-1] - mv[0] + 1) * C.STEP / 1000; rep.ok(5.5 <= d <= 6.5 and mv[-1] - mv[0] + 1 - len(mv) <= 2, '%s: the slow move took %.1f s (one move of 6 wanted)' % (W, d)); return d


def moves(R, L, rep, W):
    """View 2's beats, raids and marches; View 3's arrow ahead; View 4's plan arrows (Lead-up Fixes 5, 7, 7b)"""
    s = C.STEP / 1000
    # View 2: the raids with number 5, two seconds after number 4
    F = [r for r in L.get(1, []) if r.get('ph') in ('play', 'end')]; on = {}
    for k, r in enumerate(F):
        for q in r['mk']: on.setdefault(int(q.split(':')[1]), k)
        if RAIDS & set(r['x']['cl']): on.setdefault('raids', k)
    nums = sorted(k for k in on if k != 'raids')
    if rep.ok('raids' in on and len(nums) == 5, '%s View 2: not every beat came on (%s)' % (W, sorted(on, key=str))):
        four, six = on[nums[3]], on[nums[4]]
        g = [round((on['raids'] - four) * s, 2), round((six - on['raids']) * s, 2)]
        rep.ok(all(abs(x - 2) <= 0.35 for x in g), '%s View 2: the raids come on %s s after number 4 and before number 6 (2 and 2 wanted)' % (W, g))
        rep.ok(set(F[on['raids'] + 1]['x']['cl']) >= RAIDS, '%s View 2: %d of 18 raids at number 5' % (W, len(RAIDS & set(F[on['raids'] + 1]['x']['cl']))))
        rep.ok(max(max(r['ms'] or [1]) for r in F) >= 1.8, '%s View 2: the numbers do not grow' % W)
        T = [((k - six) * s, r['x']) for k, r in enumerate(F)]   # seconds from number 6
        cw = [(t, away(x['at']['GL-CW'], x['pt'][0]), away(x['at']['GL-CW'], x['pt'][1])) for t, x in T if 'GL-CW' in x['at']]
        ga = [(t, away(x['at']['GL-SA'], x['pt'][2]), away(x['at']['GL-SA'], x['pt'][0])) for t, x in T if 'GL-SA' in x['at']]
        for who, A, b0, froms, to in (('Cornwallis', cw, 0, 'Charlotte', 'Winnsboro'), ('Gates', ga, 3, 'Hillsborough', 'Charlotte')):   # each moves through a 2 s beat of his own; Gates once Cornwallis's line has faded
            before = [q[1] for q in A if q[0] < b0 - 0.1]; rep.ok(before and max(before) <= 3, '%s View 2: before his march %s is not at %s (%s px)' % (W, who, froms, before and round(max(before))))
            after = [q[2] for q in A if q[0] > b0 + 2.2]; rep.ok(after and max(after) <= 6, '%s View 2: after his march %s is not at %s (%s px)' % (W, who, to, after and round(max(after))))
            mid = [(t - b0, d) for t, _, d in A if b0 <= t <= b0 + 2]
            if not rep.ok(len(mid) > 20, '%s View 2: %s is drawn in %d frames of his march' % (W, who, len(mid))): continue
            far = mid[0][1]; inner = [q for q in mid if 0.1 * far < q[1] < 0.9 * far]
            rep.ok(len(inner) >= 10 and inner[-1][0] - inner[0][0] >= 0.8 and (who == 'Gates' or not any(b[1] > a[1] + 2 for a, b in zip(mid, mid[1:]))),
                   '%s View 2: %s does not move through the beat (s, px from %s: %s)' % (W, who, to, [(round(t, 1), round(d)) for t, d in mid][::4]))
            rows = ('GL-CW-05',) if who == 'Cornwallis' else ('GL-SA-02', 'GL-SA-03')
            ln = [(t - b0, max([x['fx'].get(r, [0, 0])[0] for r in rows]), sum(x['fx'].get(r, [0, 0])[1] for r in rows)) for t, x in T]
            grow = [q for q in ln if 0.3 < q[0] < 1.8]
            rep.ok(all(q[2] > 0 for q in grow) and not any(b[2] < a[2] - 1 for a, b in zip(grow, grow[1:])) and grow[-1][2] > 2 * grow[0][2], '%s View 2: the line does not grow behind %s through the beat (%s)' % (W, who, [(round(q[0], 1), q[2]) for q in grow][::4]))
            rep.ok(all(q[1] >= 0.8 for q in ln if 0.3 < q[0] < 1.9), '%s View 2: the line behind %s is not at full strength while he moves' % (W, who))
            fade = [q[1] for q in ln if 2.2 < q[0] < 2.8]; rep.ok(fade and all(0 < x < 0.8 for x in fade) and fade == sorted(fade, reverse=True), '%s View 2: the line of %s does not fade in the second after he arrives (%s)' % (W, who, fade))
            rep.ok(not any(q[1] or q[2] for q in ln if q[0] > 3.1 or q[0] < -0.1), '%s View 2: the line of %s is drawn before or after his beat' % (W, who))
        rep.ok(not any(r['x']['na'] for r in F if r['ph'] == 'play'), '%s View 2: an arrow ahead is drawn in the still view' % W)
    # View 3: the arrow ahead of Greene, about the way he rides in 2 s, never a whole leg, from one leg into the next with no gap
    ride = [r['x'] for r in L.get(2, []) if r.get('ph') == 'play']; mid = ride[int(2.5 / s):-int(2 / s)]
    miss = [round(k * s + 2.5, 1) for k, x in enumerate(mid) if not x['ar'] or x['ar'][0] < 12]
    if rep.ok(mid and not miss, '%s View 3: no arrow ahead of Greene at %s s' % (W, miss[:6])):
        px = [x['ar'][0] for x in mid]; want = mid[0]['ar'][1]; sh = [q for x in mid for q in x['sh']]
        rep.ok(0.75 * want <= min(px) and max(px) <= want + 2, '%s View 3: the arrow is %d to %d px (about %d wanted)' % (W, min(px), max(px), want))
        rep.ok(sh and 8 <= min(sh) and max(sh) <= want, '%s View 3: the arrow drawn on the page is %s px (%d the whole arrow)' % (W, sh and (min(sh), max(sh)), want))
    # View 4: each plan arrow with its number
    F = [r for r in L.get(3, []) if r.get('ph') in ('play', 'end')]; got = {}
    for r in F:
        for q in r['mk']: got.setdefault(q.split(':')[1], r['x']['it'])
    got = [got[k] for k in sorted(got, key=int)]; rep.ok(got == [0, 1, 2, 3, 3, 3], '%s View 4: plan arrows by beat %s (0, 1, 2, 3, 3, 3 wanted: each with its number)' % (W, got))
    d = [slow_move(L.get(v, []), rep, '%s View %d' % (W, v + 1)) for v in (1, 2)]
    for v in (1, 2, 3): lit_line(L.get(v, []), rep, '%s View %d' % (W, v + 1))
    rep.ok(not any(r['x']['ld'] for r in R if r.get('x')), '%s: a leader line is drawn on a wide screen (only MD and DE have one, only on phones: 23 Dec 2026)' % W)
    rep.note('%s: raids and number 6 at %s s; slow moves %s s; plan arrows %s' % (W, on.get('raids') and [round((on[k] - on[nums[0]]) * s, 2) for k in ('raids', nums[-1])], d, got))


def ends(R, L, rep, W, w, h):
    """each view as it stands at its end: nothing under the box, Savannah and the colony names, the box's own lines, no gate"""
    E, S = R[-1]['ends'], R[-1]['starts']
    if not rep.ok(sorted(E) == [0, 1, 2, 3], '%s: views that came to rest: %s' % (W, [k + 1 for k in sorted(E)])): return
    for v in (1, 2, 3): rep.ok(not E[v]['clear']['under'], '%s View %d at its end: under the box: %s' % (W, v + 1, E[v]['clear']['under'][:5]))
    for v in (1, 2):
        c = E[v]['clear']; rep.ok(c['savName'] and c['box'][2] + 10 < c['sav'][0] < c['w'] - 60 and 20 < c['sav'][1] < c['h'] - 20, '%s View %d after the move: Savannah not in view and named (%s)' % (W, v + 1, c['sav']))
    miss = [n for n in ('NORTH CAROLINA', 'SOUTH CAROLINA', 'GEORGIA') if n not in E[1]['clear']['names']]; rep.ok(not miss, '%s View 2 after the move: %s not drawn' % (W, ', '.join(miss)))
    lost = [n for n in KEPT_NAMES if n in S[2]['clear']['names'] and n not in E[2]['clear']['names']]; rep.ok(not lost, '%s View 3 after the move: %s no longer drawn' % (W, ', '.join(lost)))
    rep.ok(E[1]['line5'] == LINE5 and E[1]['icons'] == 2, '%s View 2 line 5 reads %r with %d icons (2 wanted)' % (W, E[1]['line5'], E[1]['icons']))
    rep.ok(E[1]['over'] <= BOX_MAX[(w, h)], '%s View 2: the box is %d px too long (%d at most)' % (W, E[1]['over'], BOX_MAX[(w, h)]))
    e8 = [r for n, r in E[2]['marks'] if n == 8]; rep.ok(e8 and 0 <= e8[0][0] and e8[0][2] <= E[2]['clear']['w'] and 0 <= e8[0][1] and e8[0][3] <= E[2]['clear']['h'], '%s View 3 after the move: number 8 is not on the map (%s)' % (W, e8))
    rep.ok(E[2]['lines'][-1] == 'cur', '%s View 3: line 8 (Charlotte) is not lit at the end (%s)' % (W, E[2]['lines']))
    rep.ok('pale' not in E[3]['lines'], '%s View 4: lines still pale at the end' % W)
    rep.ok(not E[3]['gate'] and 'Next page' in E[3]['next'], '%s View 4: gate %s, the bar reads %r (no gate, Next page)' % (W, E[3]['gate'], E[3]['next']))
    supply(E[3], rep, '%s View 4' % W)


def supply(e, rep, W):
    """Fix 18 (D-325..D-332): the supply line is number 6, near Salisbury and near Oliphant's Mill, clear of the box, the other numbers and the forces"""
    six = [r for n, r in e['marks'] if n == 6]; at = dict((n, r) for n, r in e['names']); over = lambda a, b: a[0] < b[2] and a[2] > b[0] and a[1] < b[3] and a[3] > b[1]
    if not rep.ok(len(six) == 2, '%s: number 6 is drawn %d times' % (W, len(six))): return
    for nm in ('Salisbury', "Oliphant's Mill"):
        if not rep.ok(nm in at, '%s: %s is not named' % (W, nm)): continue
        q = at[nm]; d = min(max(abs((m[0] + m[2]) / 2 - max(q[0], min((m[0] + m[2]) / 2, q[2]))), abs((m[1] + m[3]) / 2 - (q[1] + q[3]) / 2)) for m in six); rep.ok(d < 60, '%s: no number 6 by %s (%.0f px)' % (W, nm, d))
    for m in six:
        i = [m[0] + 1, m[1] + 1, m[2] - 1, m[3] - 1]
        if e['clear']['box']: rep.ok(not over(m, e['clear']['box']), '%s: a number 6 is under the box' % W)
        for n, o in e['marks']: rep.ok(o == m or not over(i, o), '%s: number 6 lies on number %s' % (W, n))
        for n, o in e['hits']: rep.ok(n.startswith('N:') or not over(i, o), '%s: number 6 lies on %s' % (W, n))


def back(br, rep, w, h, R):
    """Back from View 4 to 3 and from 3 to 2: nothing drawn while the camera eases, each view whole at its own camera, no line of a move (Lead-up Fixes
    5, 6, 7); and View 4 drags east and west, past the edge of the 1775 map"""
    W = '%dx%d' % (w, h); own = {v: F[0]['c'] for v in (1, 2) for F in [[r for r in C.legs(R)[v] if r['ph'] == 'play']]}
    pg, errs = C.open_stepped(br, PAGE, w, h, C.CH + '#vw=4'); C.tick(pg, 30); pg.evaluate('q=>{window.__more=q}', {'points': C.MORE[PAGE]['points']})
    for v, name in ((2, 'Back to View 3'), (1, 'Back to View 2')):
        pg.evaluate('window.R=[]'); pg.evaluate("document.getElementById('vwback').click()")
        for _ in range(63): C.tick(pg); pg.evaluate('REC()')
        B = pg.evaluate('window.R'); z = B[-1]; T = '%s %s' % (W, name)
        if not rep.ok(z['i'] == v and not z['mv'], '%s: view %d, moving %s' % (T, z['i'] + 1, z['mv'])): break
        rep.ok(any(r['ph'] == 'ease' for r in B), '%s: the camera did not ease' % T); C.eased_drawn(B, rep, T); lit_line(B, rep, T)
        rep.ok(max(abs(a - b) for a, b in zip(z['c'], own[v])) < 0.02, "%s: the camera is not the view's own (%s, own %s)" % (T, z['c'], own[v]))
        rep.ok(not z['x']['fx'], '%s: a line of a move is drawn (%s)' % (T, sorted(z['x']['fx'])))
        if v == 1:
            for u, p, nm in (('GL-SA', 0, 'Gates is not at Charlotte'), ('GL-CW', 1, 'Cornwallis is not at Winnsboro')): rep.ok(u in z['x']['at'] and away(z['x']['at'][u], z['x']['pt'][p]) <= 6, '%s: %s' % (T, nm))
    pg.evaluate("__wm.viewGo(3,'complete')"); C.tick(pg, 45)
    west = pg.evaluate('__wm.mv.map.getBounds().getWest()'); rep.ok(abs(west + 84.9) >= 0.01, "%s View 4: the window is pinned at the 1775 map's west edge (84.9 W)" % W); went = []
    for dx in (-250, 400):
        a = pg.evaluate('__wm.mv.map.getCenter().lng'); pg.mouse.move(w // 2, h // 2); pg.mouse.down()
        for k in range(1, 9): pg.mouse.move(w // 2 + dx * k / 8, h // 2); C.tick(pg)
        pg.mouse.up(); C.tick(pg, 9); went.append(pg.evaluate('__wm.mv.map.getCenter().lng') - a)
    rep.ok(went[0] > 0.5 and went[1] < -0.8, '%s View 4: the map does not drag east and west (%s degrees)' % (W, ['%.2f' % x for x in went]))
    rep.ok(not errs, '%s Back: page errors: %s' % (W, errs[:2])); pg.close()


def judge(R, rep, W):
    w, h = (int(x) for x in W.split('x'))
    C.covered(R, rep, W, skip=lambda r: r.get('gate') is not None)
    C.eased_drawn(R, rep, W)
    rc = C.clock_while_camera(R); rep.ok(not rc, '%s: the clock runs while the camera moves (%d frames)' % (W, rc))
    first, pairs = C.numbers(R, False)
    by = {}
    for (v, j), s in sorted(first.items(), key=lambda q: q[1]): by.setdefault(v, []).append(s)
    for v, want in ((1, [2, 2, 2, 4]), (3, [2, 2, 2, 2, 2])):
        g = [round(b - a, 2) for a, b in zip(by.get(v, []), by.get(v, [])[1:])]
        rep.ok(len(g) == len(want) and all(abs(x - y) <= 0.35 for x, y in zip(g, want)), '%s View %d: numbers %s s apart (%s wanted, D-223)' % (W, v + 1, g, want))
    L = C.legs(R)
    rep.ok(sorted(L) == [0, 1, 2, 3], '%s: views seen %s (1 to 4 wanted)' % (W, [k + 1 for k in sorted(L)]))
    for v in (1, 2, 3):   # the camera stands still through the beats and the ride (Views 2 and 3 until their slow move, View 4 throughout)
        play = [r for r in L.get(v, []) if r.get('ph') == 'play']
        if play:
            c0 = play[0]['c']; moved = [r for r in play if abs(r['c'][0] - c0[0]) + abs(r['c'][1] - c0[1]) + abs(r['c'][2] - c0[2]) > 1e-3]
            rep.ok(not moved, '%s View %d: the camera moved during the %s' % (W, v + 1, 'ride' if v == 2 else 'beats'))
    ride = [r for r in L.get(2, []) if r.get('ph') == 'play']; rs = len(ride) * C.STEP / 1000
    rep.ok(36 <= rs <= 42, '%s View 3: Greene\'s ride takes %.0f s (about 39 wanted, D-231)' % (W, rs))
    still = 0; worst = 0
    for a, c in zip(ride, ride[1:]):
        A = {u[0]: u for u in a['u']}; g = [u for u in c['u'] if u[0].startswith('GL-GR') and u[0] in A]
        still = still + 1 if g and all(abs(u[1] - A[u[0]][1]) + abs(u[2] - A[u[0]][2]) < 0.05 for u in g) else 0; worst = max(worst, still)
    rep.ok(worst * C.STEP / 1000 <= 0.3 + 1e-9, '%s View 3: Greene stands still %.1f s during his ride (no halt, D-236)' % (W, worst * C.STEP / 1000))
    # grow_seconds (Lead-up Fix 7, D-237): in View 3 a number grows and shrinks over 2 x 1.33 s, so it stands above 1.02 of its size for about 2.47 s
    grown = {}
    for i, r in enumerate(L.get(2, [])):
        for k, sc in zip(r.get('mk') or [], r.get('ms') or []):
            if sc > 1.02: grown.setdefault(k, []).append(i)
    for k, fr in sorted(grown.items()):
        dur = (fr[-1] - fr[0] + 1) * C.STEP / 1000
        rep.ok(2.1 <= dur <= 2.75, '%s View 3: number %s stands enlarged for %.2f s (about 2.47 wanted, D-237)' % (W, k, dur))
    rep.ok(len(grown) >= 6, '%s View 3: only %d numbers grew as they came on' % (W, len(grown)))
    sec = C.seconds(R); rep.ok(LENGTH[0] <= sec <= LENGTH[1], '%s: the page takes %.0f s (%d to %d wanted)' % (W, sec, LENGTH[0], LENGTH[1]))
    moves(R, L, rep, W); ends(R, L, rep, W, w, h)
    rep.note('%s: page %.0f s; View 2 and 4 beats %s; ride %.0f s' % (W, sec, {v + 1: [round(b - a, 2) for a, b in zip(by.get(v, []), by.get(v, [])[1:])] for v in (1, 3)}, rs))


FITTED = 'sayer-bennett-1776-fitted.webp'; OPENS_ON = ['thr', 'rgn', 'thr', 'r75t']   # the four views' maps, as before the fitted map came


def fitted_formats(rep):
    """D-426, D-258 (audit), 23 Dec 2026: the fitted 1776 map is on the lead-up, off the Type of map menu, and no view opens on it"""
    b = C.battle(PAGE); q = [x for x in b['playback']['bases'] if x.get('id') == 'sb76']; m = [x for x in b.get('maps') or [] if x['id'] == 'sayer-bennett-1776-lead-up']
    rep.ok(len(q) == 1 and q[0].get('hidden') is True and q[0].get('map') == 'sayer-bennett-1776-lead-up', 'format: the fitted 1776 map is not one hidden map of the lead-up (%s)' % q)
    rep.ok(len(m) == 1 and [i['file'] for i in m[0]['images']] == [FITTED] and os.path.exists(os.path.join(C.ROOT, 'playbacks', PAGE, FITTED)), 'format: the fitted 1776 map has no picture in the page\'s folder')
    got = [v.get('base') for v in b.get('views') or []]; rep.ok(got == OPENS_ON, 'format: the four views open on %s (%s wanted)' % (got, OPENS_ON))


def fitted_map(br, rep, w, h):
    """from the i button: the picture is not asked for until then, the map comes on with its picture, and the page leads back to 1776 (reconstructed)"""
    W = '%dx%d the fitted 1776 map' % (w, h); phone = w < 500
    pg = br.b.new_page(viewport={'width': w, 'height': h}, is_mobile=phone, has_touch=phone); asked = []; errs = []
    pg.on('request', lambda r: asked.append(r.url) if r.url.endswith(FITTED) else None)
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.route('**/elevation-tiles-prod/**', lambda r: r.abort())
    on = lambda: pg.evaluate("(/[#&]map=([^&]*)/.exec(__wm.link())||[])[1]")
    pg.goto('http://127.0.0.1:%d/playbacks/%s/%s' % (C.serve(), PAGE, C.CH))
    pg.wait_for_function('window.__wm&&__wm.views()&&__wm.mv.map.getLayer("iiif-slot")', timeout=90000); pg.wait_for_timeout(1500)
    seen = []
    for i in range(4):
        pg.evaluate("i=>__wm.viewGo(i,'complete')", i); pg.wait_for_timeout(1500); seen.append(on())
    rep.ok(seen == OPENS_ON, '%s: the views are on %s (%s wanted)' % (W, seen, OPENS_ON))
    rep.ok(not asked, '%s: the picture is downloaded before the reader asks for it' % W)
    pg.evaluate("__wm.viewGo(0,'complete')"); pg.wait_for_timeout(1500)
    pg.click('#binfo'); pg.click('#panel [data-base="sb76"]', timeout=15000)
    try: pg.wait_for_function("()=>{const m=__wm.mv.map;return !!m.getLayer('pic-sb76-0')&&m.getLayoutProperty('pic-sb76-0','visibility')!=='none'&&m.isSourceLoaded('pic-sb76-0')}", timeout=30000)
    except Exception: rep.fail('%s: chosen from the i button, its picture is not drawn' % W)
    rep.ok(on() == 'sb76' and asked, '%s: the page is on %s and asked for the picture %d times' % (W, on(), len(asked)))
    if os.environ.get('WM_SHOTS'):
        pg.wait_for_timeout(2500); pg.screenshot(path=os.path.join(os.environ['WM_SHOTS'], 'fitted-%dx%d.png' % (w, h)))
    back = pg.locator('#panel .othermaps button[data-base="rgn"]')
    if rep.ok(back.count() == 1 and '1776 (reconstructed)' in back.inner_text(), '%s: no way back to 1776 (reconstructed)' % W):
        back.click(); pg.wait_for_timeout(1500); rep.ok(on() == 'rgn', '%s: Back leaves the page on %s' % (W, on()))
    rep.ok(not errs, '%s: page errors: %s' % (W, errs[:2])); pg.close()


def quick(br, rep):
    R, kb, gates, errs = C.recording(br, PAGE); rep.ok(not errs, '1440x900: page errors: %s' % errs[:2])
    judge(R, rep, '1440x900')
    C.phone(br, PAGE, rep)
    for w, h in ((1440, 900), C.PHONE): fitted_map(br, rep, w, h)
    C.part(rep, 'lead_up_md_de', '--quick')        # 23 Dec 2026: MD and DE on Views 1 and 3, a phone and 1280x720, as each view starts and ends


def size(br, rep, w, h):
    """the page played through at one size, and Back through its views"""
    R, kb, gates, errs = C.recording(br, PAGE, w, h)
    if (w, h) != C.FULL_SIZES[0]: rep.ok(not errs, '%dx%d: page errors: %s' % (w, h, errs[:2])); judge(R, rep, '%dx%d' % (w, h))   # 1440x900: judged by quick()
    back(br, rep, w, h, R)


def supply_phone(br, rep):
    pg, errs = C.open_stepped(br, PAGE, C.PHONE[0], C.PHONE[1], C.CH + '#vw=4'); C.tick(pg, 45); supply(pg.evaluate(STANDS), rep, '390x844 View 4'); rep.ok(not errs, '390x844: page errors: %s' % errs[:2]); pg.close()


PARTS = ('lead_up_clock_names', 'lead_up_borders', 'lead_up_borders_1780', 'lead_up_sc_name', 'lead_up_view4', 'lead_up_md_de')


def pieces():
    """the full tier, cut so that no machine has all of it (28 Dec 2026): each size, then each fix's walk"""
    def first(br, rep): quick(br, rep); size(br, rep, *C.FULL_SIZES[0]); supply_phone(br, rep)
    P = {'%dx%d' % C.FULL_SIZES[0]: first}
    for s in C.FULL_SIZES[1:]: P['%dx%d' % s] = lambda br, rep, s=s: size(br, rep, *s)
    for name in PARTS: P[name] = lambda br, rep, name=name: C.part(rep, name)
    return P


if __name__ == '__main__':
    sys.exit(C.run(sys.modules[__name__], sys.argv[1:]))
