r"""What only the lead-up "Greene takes command, 1780" is asked (tests/pages/tables/greene-lead-up-1780.csv holds the rest; 29 Dec 2026, prompt 4; until then tests/pages/lead_up.py).

  - D-235..D-250 (Lead-up Fix 7): View 2's two marches, each on its beat, each with its line, which grows and then fades (SR-67); the same places after Back;
  - D-325..D-332 (Fix 18): the supply line is number 6 at two places; Cornwallis's road from Charlotte to Winnsboro, by the Nation Ford road and Land's Ford;
  - D-275..D-282 (Fix 12): Greene's own track on View 4; Gate 0 off, its rows kept;
  - D-230..D-234 (Fix 6): "Americans win 13 of 18" is true of the clashes it names;
  - D-256, D-457, D-458, D-195, D-445, D-446: how sure the seaboard roads are, the spur to Richmond, the road no map read shows, the arrow toward Ninety Six, the dates of the audit rows;
  - D-426, D-258: the fitted 1776 map opens from the i button, on a desktop and a phone;
  - the walks of the fixes that built the page, each a piece of its own on GitHub (tests/pages/parts/lead_up_*.py): the colony lines and names, SOUTH CAROLINA, MD and DE, View 4.
"""
import json, math, os
import common as C, routes
from table_rows import sheets

PAGE = 'greene-lead-up-1780'
CHARLOTTE = [-80.84333, 35.22694]; WINNSBORO = [-81.08806, 34.37694]; HILLSBOROUGH = [-79.0956, 36.0736]; LAND = [-80.87861, 34.78861]
MORE = {'points': [CHARLOTTE, WINNSBORO, HILLSBOROUGH]}


def text_rows(rep):
    """24 Dec 2026 (D-445, D-446): the dates and the one rating of the audit rows, as built"""
    tr = {t['id']: t for t in C.battle(PAGE)['tracks']}; st = {s['id']: s for s in tr['GL-SA']['steps']}
    rep.ok(st['GL-SA-01']['end'] == ['1780-11-05'] * 2 and st['GL-SA-03']['start'] == ['1780-11-28'] * 2, 'D-445: GL-SA-01 ends %s, GL-SA-03 starts %s' % (st['GL-SA-01']['end'], st['GL-SA-03']['start']))
    rep.ok(st['GL-SA-01']['time_basis'].startswith('Both days are inferred'), 'D-446: GL-SA-01 does not say both its days are inferred')
    p2 = [i for t in tr.values() for i in t.get('intents', []) if i['id'] == 'GL-GR-P2']
    rep.ok(p2 and all(i['confidence'] == 'low' and i['location']['confidence'] == 'low' for i in p2), 'D-446: GL-GR-P2 is not rated low')
    rep.ok('(10 to 25 Nov)' not in json.dumps(C.battle(PAGE), ensure_ascii=False), "D-445: View 2's panel still dates Gates's march 10 to 25 Nov")


def spur(rep):
    """24 Dec 2026 (D-457): the spur to Richmond joins the road to Petersburg, says it is inferred and low, and Greene's ride lies on it both ways. 31 Dec 2026
    (D-458): that road is the second of two, end to end at Newcastle: traced to there, and from there inferred, low, on no map read; the ride lies on both"""
    G = {f['properties']['id']: f for f in json.load(open(os.path.join(C.ROOT, 'data', 'recon', 'seaboard-1776.geojson'), encoding='utf-8'))['features']}
    s = G.get('SB76-ROAD-RICHMOND-SPUR'); one = G['SB76-ROAD-FALMOUTH-PETERSBURG']; two = G.get('SB76-ROAD-NEWCASTLE-PETERSBURG')
    if not rep.ok(two, 'D-458: no road from Newcastle to Petersburg on seaboard-1776'): return
    first, road = one['geometry']['coordinates'], two['geometry']['coordinates']; q = two['properties']
    rep.ok(first[-1] == road[0] and math.hypot((road[0][0] + 77.0978) * 88.9, (road[0][1] - 37.65) * 110.9) < 5, 'D-458: the two roads do not meet at Newcastle: %s, %s' % (first[-1], road[0]))
    rep.ok(one['properties']['method'] == 'traced' and 'Petersburg' not in one['properties']['name'], 'D-458: the road from Falmouth is not a traced road that ends at Newcastle')
    rep.ok((q['method'], q['confidence']) == ('interpolated', 'low') and q['basis'].startswith('Inferred: not on any map read') and 'Method: ' in q['basis'] and '(inferred)' in q['name'],
           'D-458: the road from Newcastle to Petersburg does not say it is inferred, low, on no map read, and how it was drawn')
    if not rep.ok(s, 'D-457: no spur to Richmond on seaboard-1776'): return
    p, (a, z) = s['properties'], s['geometry']['coordinates']
    rep.ok((p['method'], p['confidence']) == ('interpolated', 'low') and p['basis'].startswith('Inferred: ') and 'Method: ' in p['basis'], 'D-457: the spur does not say it is inferred, low, and how it was drawn')
    st = {k['id']: k for t in C.battle(PAGE)['tracks'] if t['id'] == 'GL-GR' for k in t['steps']}
    rep.ok(a in road and a not in first and 'SB76-ROAD-NEWCASTLE-PETERSBURG' in p['basis'], 'D-458: the spur does not leave the second road, or does not name it')
    rep.ok(a in road and z == st['GL-GR-07']['at'][0], 'D-457: the spur does not run from the road to Richmond: %s to %s' % (a, z))
    rep.ok(st['GL-GR-07']['via'][-2:] == [a, z] and st['GL-GR-08']['via'][:2] == [z, a], "D-457: Greene's ride leaves the spur: %s, %s" % (st['GL-GR-07']['via'][-2:], st['GL-GR-08']['via'][:2]))
    whole = first + road[1:]; n = whole.index(a)   # the ride: down the road as far as the spur, and on from the spur to Petersburg
    rep.ok(st['GL-GR-07']['via'][-2 - n:-1] == whole[:n + 1] and st['GL-GR-08']['via'][1:1 + len(whole) - n] == whole[n:], "D-458: Greene's ride leaves the two roads, or misses a point of them")


# how sure each main road of the seaboard is, in metres, and the towns whose left-out error its basis gives (names as in pipeline/georef/sb1776_fit.json)
SURE = {'NY-PHILADELPHIA': (15000, ()), 'PHILADELPHIA-YORK': (15000, ()), 'PHILADELPHIA-BALTIMORE': (30000, ('Philadelphia', 'Baltimore')),
        'BALTIMORE-ANNAPOLIS': (30000, ('Baltimore', 'Annapolis')), 'YORK-ALEXANDRIA': (25000, ('York', 'Alexandria')),
        'ALEXANDRIA-FALMOUTH': (25000, ('Alexandria', 'Falmouth')),
        'FALMOUTH-PETERSBURG': (25000, ('Falmouth',)), 'NEWCASTLE-PETERSBURG': (25000, ('Westham', 'Petersburg')), 'RICHMOND-SPUR': (25000, ()), 'PETERSBURG-OCCANEECHEE': (30000, ('Petersburg', 'Hillsborough'))}


def road_sure(rep):
    """27 Dec 2026 (D-256): each seaboard road is as sure as the fit allows, gives the fit's own figures as its reason, and stays low; the page and its About text agree"""
    fit = {c['name'].split(' (')[0].split(',')[0]: c['left_out_km'] for c in json.load(open(os.path.join(C.ROOT, 'pipeline', 'georef', 'sb1776_fit.json'), encoding='utf-8'))['controls']}
    b = C.battle(PAGE); rec = next(r for r in b['reconstructions'] if r['id'] == 'seaboard-1776')
    file = {f['properties']['id']: f['properties'] for f in json.load(open(os.path.join(C.ROOT, 'data', 'recon', 'seaboard-1776.geojson'), encoding='utf-8'))['features']}
    page = {f['id']: f for f in rec['features'] if f['id'].startswith('SB76-ROAD-')}
    rep.ok(set(page) == {'SB76-ROAD-' + k for k in SURE}, 'D-256: a seaboard road with no figure set for it, or one gone: %s' % sorted(set(page) ^ {'SB76-ROAD-' + k for k in SURE}))
    rep.ok('SB76-ROAD-ANNAPOLIS-CROSS' not in file and 'SB76-ROAD-ANNAPOLIS-CROSS' not in page, 'D-619: this road is not drawn (the Annapolis cross-road is a river on their map)')
    for k, (m, towns) in SURE.items():
        for where, p in (('the file', file.get('SB76-ROAD-' + k)), ('the page', page.get('SB76-ROAD-' + k))):
            if not p: continue
            rep.ok(p['precision_m'] == m and p['confidence'] == 'low', 'D-256: %s in %s says %s m, %s (%d, low wanted)' % (k, where, p['precision_m'], p['confidence'], m))
            miss = [t for t in towns if '%.1f' % fit[t] not in p['basis'] or t not in p['basis']]
            rep.ok(not miss, "D-256: %s in %s does not give the fit's own error for %s" % (k, where, ', '.join(miss)))
            if m != 15000: rep.ok('good to about %d km' % (m / 1000) in p['basis'], 'D-256: the basis of %s in %s does not say %d km' % (k, where, m / 1000))
    said = 'good to about 15 km from New York to Philadelphia and York, and to 25 to 30 km south of there'
    rep.ok(said in ' '.join(b['playback']['about']) and said in next(l for l in rec['layers'] if l['id'] == 'roads')['how'], 'D-256: the About text or the road layer gives other figures for the roads')
    title = next(l for l in rec['layers'] if l['id'] == 'roads')['title']
    rep.ok('Exact road locations are inferred' in ' '.join(b['playback']['about']) and 'Exact road locations are inferred' in title and "Sayer & Bennett's own, fitted" not in json.dumps(b),
           'D-620: the About text or the road layer still says every road is Sayer & Bennett\'s, or does not say the locations are inferred')


def arrow(rep):
    """27 Dec 2026 (D-195): the tip of the plan arrow toward Ninety Six stands just short of the town, inferred, low, 40 km"""
    b = C.battle(PAGE); a = [x for t in b['tracks'] if t['id'] == 'GL-MO' for x in t['intents'] if x['id'] == 'GL-MO-P2'][0]
    town = [p for p in b['places'] if p['id'] == 'GLP21'][0]['at']
    km = math.hypot((a['to'][0] - town[0]) * 111.32 * math.cos(math.radians(town[1])), (a['to'][1] - town[1]) * 110.9)
    rep.ok(3 < km < 12, "D-195: the arrow's tip is %.1f km from Ninety Six" % km)
    rep.ok((a['method'], a['confidence'], a['kind']) == ('inferred', 'low', 'plan') and 'threat' in json.dumps(a), 'D-195: the arrow toward Ninety Six is %s' % {k: a.get(k) for k in ('method', 'confidence', 'kind')})


def view_4(rep, table):
    """Greene an army of his own track on View 4, a headquarters before (D-275..D-282); Gate 0 is off, its rows kept (D-276)"""
    T = {t['id']: t for t in table.b['tracks']}; V = table.V; g = T['GL-GR4']; own = {s['id'] for s in T['GL-GR']['steps']}
    rep.ok((g['unit'], g['echelon'], g['frame']) == ('GL-GR', 'army', 'hq-cross') and g['steps'] and {s['id'] for s in g['steps']} <= own, "format: GL-GR4 is %s, or stands on rows that are not Greene's own" % {k: g.get(k) for k in ('unit', 'echelon', 'frame')})
    for t in ('GL-GR', 'GL-GR0'): rep.ok(T[t]['echelon'] == 'headquarters' and not T[t].get('frame'), 'format: %s is no longer a plain headquarters track' % t)
    rep.ok(['GL-GR4' in v['tracks'] for v in V] == [False, False, False, True] and 'GL-GR' in V[2]['tracks'] and 'GL-GR' not in V[3]['tracks'], "format: Greene's View 4 track is not on View 4 alone")
    W = sheets(); n = [sum(1 for r in W[s] if 'GRG0' in r.values()) for s in ('Chapter gates', 'Objective status', 'Chapter plans')]; rep.ok(all(n), 'format: Gate 0 is gone from the sheets (its gate, scorecard and plans: %s rows)' % n)


def thirteen(rep, table):
    """"Americans win 13 of 18" (D-230..D-234): the 18 clashes tied to View 2's line 5, by who won them; no draft mark is left on a line"""
    W = sheets(); won = {r['clash_id']: r['won_by'] for r in W['Clashes']}; L = [r for r in W['View lines'] if r['playback_id'] == PAGE]; five = next(r for r in L if (str(r['view']), str(r['order'])) == ('2', '5')); got = [won.get(t.strip()) for t in five['tie'].split(';')]
    rep.ok((len(got), got.count('US'), got.count('CR')) == (18, 13, 5), 'data: "13 of 18" does not hold: %s' % got); rep.ok(not any('DRAFT FOR MORGAN' in (r.get(k) or '') for r in L for k in ('how written', 'notes')), 'data: "DRAFT FOR MORGAN" is still on a line')
    names = [p['id'] for p in table.b['places']]; rep.ok((table.V[2].get('places') or names) == [p for p in names if p != 'GLP38'], 'format: View 3 does not list every place of the page but Hillsborough (D-233, D-249)'); rep.ok(next(p['name'] for p in table.b['places'] if p['id'] == 'GLP17') == 'Savannah', 'data: GLP17 is not Savannah')


def lands_ford(rep, table):
    """Cornwallis from Charlotte to Winnsboro (Fix 18, D-325..D-332): over the Catawba once and at Land's Ford; the words say so"""
    line = next(s['via'] for t in table.b['tracks'] for s in t['steps'] if s['id'] == 'GL-CW-05'); riv = next(f['geometry']['coordinates'] for f in routes.ground('sc-1775') if f['properties'].get('id') == 'SC75-RIV-CATAWBA-1'); x = routes.crossings(line, riv)
    rep.ok(len(line) > 20 and x and all(routes.km(c, LAND) <= 3 for c in x), "Cornwallis crosses the Catawba elsewhere than at Land's Ford: %s" % x); r = next(r for r in sheets()['Routes'] if r['route_id'] == 'RT-GL-CW-02')
    rep.ok('S270' in r['source_ids'] and 'straight line between' not in r['notes'], 'RT-GL-CW-02: not an inferred route with its source'); t = json.dumps(table.b); rep.ok("Land's Ford on 21 Oct" in t and 'a straight line' not in table.V[1]['text'], "View 2's text still calls his route straight")
    for w in ('a straight dashed line', 'Both marches are drawn as straight', 'their line is straight'): rep.ok(w not in t, 'format: a text still says the lines are straight')


def files(rep, table):
    arrow(rep); text_rows(rep); spur(rep); road_sure(rep); fitted_files(rep); view_4(rep, table); thirteen(rep, table); lands_ford(rep, table)
    C.part(rep, 'lead_up_borders_1780', '--format'); C.part(rep, 'lead_up_md_de', '--format')


def away(p, q): return ((p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2) ** .5


def marches(L, rep, W, table):
    """View 2 (D-235..D-250, SR-67): Cornwallis to Winnsboro on number 6's beat, then Gates to Charlotte, each with his line, which grows behind him and fades in a second"""
    s = C.STEP / 1000; F = [r for r in L.get(1, []) if r.get('ph') in ('play', 'end')]; key = '1:%d' % table.num[1].index(6); six = next((k for k, r in enumerate(F) if key in r['mk']), None)
    if rep.ok(six is not None, '%s View 2: number 6 never came on' % W):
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


def supply(e, rep, W):
    """Fix 18 (D-325..D-332): the supply line is number 6, near Salisbury and near Oliphant's Mill, clear of the box, the other numbers and the forces"""
    six = [r for n, r in e['marks'] if n == 6]; at = dict((n, r) for n, r in e['names']); over = lambda a, b: a[0] < b[2] and a[2] > b[0] and a[1] < b[3] and a[3] > b[1]
    if not rep.ok(len(six) == 2, '%s: number 6 is drawn %d times' % (W, len(six))): return
    for nm in ('Salisbury', "Oliphant's Mill"):
        if not rep.ok(nm in at, '%s: %s is not named' % (W, nm)): continue
        q = at[nm]; d = min(max(abs((m[0] + m[2]) / 2 - max(q[0], min((m[0] + m[2]) / 2, q[2]))), abs((m[1] + m[3]) / 2 - (q[1] + q[3]) / 2)) for m in six); rep.ok(d < 60, '%s: no number 6 by %s (%.0f px)' % (W, nm, d))
    for m in six:
        i = [m[0] + 1, m[1] + 1, m[2] - 1, m[3] - 1]
        if e['box']: rep.ok(not over(m, e['box']), '%s: a number 6 is under the box' % W)
        for n, o in e['marks']: rep.ok(o == m or not over(i, o), '%s: number 6 lies on number %s' % (W, n))
        for n, o in e['hits']: rep.ok(n.startswith('N:') or not over(i, o), '%s: number 6 lies on %s' % (W, n))


def played(R, L, rep, W, table):
    marches(L, rep, W, table); e = R[-1]['ends'].get(3)
    if e: supply(e, rep, '%s View 4' % W)


def back(z, rep, T, table):
    if z['i'] == 1:
        for u, p, nm in (('GL-SA', 0, 'Gates is not at Charlotte'), ('GL-CW', 1, 'Cornwallis is not at Winnsboro')): rep.ok(u in z['x']['at'] and away(z['x']['at'][u], z['x']['pt'][p]) <= 6, '%s: %s' % (T, nm))


FITTED = 'sayer-bennett-1776-fitted.webp'; OPENS_ON = ['thr', 'rgn', 'thr', 'r75t']   # the four views' maps, as before the fitted map came


def fitted_files(rep):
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


def quick(br, rep, table):
    for w, h in ((1440, 900), C.PHONE): fitted_map(br, rep, w, h)
    C.part(rep, 'lead_up_md_de', '--quick')        # 23 Dec 2026: MD and DE on Views 1 and 3, a phone and 1280x720, as each view starts and ends


def full(br, rep, table):
    import table_views
    pg, errs = table.open(br, *C.PHONE, more='#vw=4'); C.tick(pg, 45); supply(pg.evaluate(table_views.STANDS), rep, '390x844 View 4'); rep.ok(not errs, '390x844: page errors: %s' % errs[:2]); pg.close()


# the walks of the fixes that built the page, a piece each: the names are written out so that tests/which_checks.py sees which part each one starts
PIECES = {'lead_up_clock_names': lambda br, rep, t: C.part(rep, 'lead_up_clock_names'), 'lead_up_borders': lambda br, rep, t: C.part(rep, 'lead_up_borders'), 'lead_up_borders_1780': lambda br, rep, t: C.part(rep, 'lead_up_borders_1780'),
          'lead_up_sc_name': lambda br, rep, t: C.part(rep, 'lead_up_sc_name'), 'lead_up_view4': lambda br, rep, t: C.part(rep, 'lead_up_view4'), 'lead_up_md_de': lambda br, rep, t: C.part(rep, 'lead_up_md_de')}
