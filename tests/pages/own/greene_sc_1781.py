r"""What only South Carolina 1781 is asked (tests/pages/tables/greene-sc-1781.csv holds the rest; 29 Dec 2026, prompt 4; until then tests/pages/sc_1781.py, parts/sc_routes.py, parts/sc_numbers.py).

  - D-309..D-315 (Fix 15b), SR-56: what the sources say of the way: Greene's march on Camden passes the head of Lynches Creek; he crosses the Broad above the Tyger's mouth (S132 p. 301), the
    Congaree and not the Santee in July (GSE29), the Wateree at Camden in August (S182 p. 217); nothing after Motte's crosses the Santee, nor does Marion on his way to meet him; Lee does not
    cross the Congaree between Forts Motte and Granby; Laurens's and Burdell's lie on the south bank, 17 and 7 miles from Eutaw Springs along the line, still inferred and low;
  - D-349..D-362 (Fix 20): Coates is named in no line; Greene's label reads "Greene from Burdell's Tavern" while number 8.4 is lit, and on no other row;
  - D-141, D-447 to D-449: the words of the gates and credits that Morgan approved.
"""
import json
import common as C, routes
from table_rows import sheets

PAGE = 'greene-sc-1781'; LABELS = "[...document.querySelectorAll('#ov text.ulab')].map(e=>e.textContent)"


def text_rows(rep, table):
    """24 Dec 2026 (D-141, D-358, D-359, D-447..D-449): the words Morgan approved, as built"""
    e = table.e; text = json.dumps(table.b, ensure_ascii=False)
    rep.ok('he has not read its texts' not in text and 'Morgan has not read its texts' not in text, 'D-141: the draft line is back on the page')
    gates = {g['id']: g for g in e['gates']}
    rep.ok(any(x['why'].startswith('Marion, Sumter and Lee took Fort Watson') for x in gates['GRG3']['scorecard']), 'D-448: Gate III does not name Marion, Sumter and Lee')
    rep.ok([p['basis'] for p in gates['GRG4']['plans'] if 'Phase V' in p['text']] == ['One account (S148 p. 76)'], "D-447: Gate IV's Phase V line has no basis")
    rc = [r for r in table.b['reconstructions'] if r['id'] == 'sc-1775'][0]
    rep.ok("today's state lines" in rc['about'] and "today's state lines" in rc['credit'], "D-449: the colony lines' credit still gives every line to Mouzon")


def the_way(rep, table):
    """what the sources say of the way (D-309..D-315)"""
    riv = {f['properties']['id']: f['geometry']['coordinates'] for f in routes.ground('sc-1775') if f['properties'].get('kind') == 'stream'}; M = routes.moves(table.b); ok = rep.ok; km = routes.km
    G = lambda a, c: M['GS-%s to GS-%s' % (a, c)][2]; over = lambda l, r: routes.crossings(l, riv['SC75-RIV-' + r])
    ok(routes.near(max(riv['SC75-RIV-LYNCHES'], key=lambda q: q[1]), G('GR-01', 'GR-02')) < 0.2, "Greene's march on Camden does not pass the head of Lynches Creek")
    x = over(G('GR-05', 'GR-06'), 'BROAD'); ok(x and all(q[1] > 34.5 for q in x), "Ninety Six to Tim's Ordinary: not over the Broad above the Tyger's mouth")
    g = G('GR-07', 'GR-08'); ok(over(g, 'CONGAREE') and not over(g, 'SANTEE'), 'Orangeburg to the High Hills: not over the Congaree, or over the Santee')
    g = G('GR-09', 'GR-10'); x = over(g, 'WATEREE'); ok(x and all(km(q, g[0]) < 6.5 for q in x), 'the Wateree is not crossed at Camden')
    for a, c in (('GR-11', 'GR-11B'), ('GR-11B', 'GR-12'), ('GR-12', 'GR-13'), ('GR-13', 'GR-14'), ('MA-06', 'MA-07')): ok(not over(G(a, c), 'SANTEE'), '%s to %s crosses the Santee' % (a, c))
    g = G('LE-02', 'LE-03'); ok(all(km(q, g[-1]) < 3 for q in over(g, 'CONGAREE')), 'Lee crosses the Congaree between Forts Motte and Granby')
    P = {r['pos_id']: r for r in sheets()['Positions']}; last = routes.length(G('GR-12', 'GR-13')) / 1.609344; mi = last, routes.length(G('GR-11B', 'GR-12')) / 1.609344 + last
    ok(abs(mi[0] - 7) <= 0.5 and abs(mi[1] - 17) <= 0.5, "Burdell's is %.1f and Laurens's %.1f miles from Eutaw Springs along the line (7 and 17)" % mi)
    for i in ('GS-GR-11B', 'GS-GR-12', 'GS-GR-14', 'GS-MA-07'): ok(P[i]['position_method'] == 'inferred' and P[i]['overall_confidence'] == 'low' and P[i]['coordinate_confidence'] == 'low', '%s is not inferred and low' % i)
    at = lambda i: (P[i]['lat'], P[i]['lon']); ok(at('GS-GR-11B') == at('GS-MA-07') and at('GS-GR-12') == at('GS-GR-14'), 'one place stands at two points')


def files(rep, table):
    text_rows(rep, table); the_way(rep, table)
    rep.ok(not any('Coates' in l['text'] for v in table.V for l in v['lines']), 'format: a line of the page names Coates, who is not drawn')
    lab = {r['pos_id']: r.get('label') or '' for r in sheets()['Positions'] if r['pos_id'].startswith('GS-GR-')}; rep.ok({k: v for k, v in lab.items() if 'Burdell' in v} == {'GS-GR-13': "Greene from Burdell's Tavern"}, 'format: the Burdell label is on %s' % {k: v for k, v in lab.items() if 'Burdell' in v})


def full(br, rep, table):
    pg, errs = table.open(br, more='#vw=6'); C.tick(pg, 30); t = pg.evaluate("[...document.querySelectorAll('.vwl')].map(e=>e.textContent).join(' | ')"); rep.ok(t and 'Coates' not in t, 'the lines of leg 6 read %r' % t[:200]); pg.close()
    for w, h in ((1440, 900), (1920, 1080), C.PHONE):
        pg, errs = table.open(br, w, h, '#map=rgn&vw=8'); pg.evaluate("__wm.viewGo(7,'play')"); W = '%dx%d' % (w, h)
        for _ in range(2500):
            C.tick(pg)
            if pg.evaluate("(()=>{const v=__wm.views();return v.i===7&&v.phase==='play'&&v.marks.some(q=>+q.n===4)})()"): break
        C.tick(pg, 6); on = pg.evaluate("__wm.views().marks.some(q=>+q.n===4)"); lab = pg.evaluate(LABELS); rep.ok(on and any("from Burdell's Tavern" in t for t in lab), "%s: number 8.4 is lit (%s) and Greene's label reads %s" % (W, on, lab)); rep.ok(not errs, '%s: page errors: %s' % (W, errs[:2])); pg.close()
