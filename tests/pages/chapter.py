r"""The regression check of the HIST 340 Greene chapter as a whole (`chapters/hist-340-greene.json` and its five pages), 21 Dec 2026, the check
diet: what check_fix10, check_fix13, check_fix20, check_fix21b, check_fix22 and check_fix23 asked of the chapter, without the snapshots.

  python3 tests/pages/chapter.py                the quick tier: the chapter file's rules (no browser); with the five recordings of a quick run, the chain
  python3 tests/pages/chapter.py --tier full    and the walk from the start page, Next and Back through the five pages; the scorecards in narrow panes

Rules and decisions held here:
  - D-260..D-264 (Fix 10): the five pages in order; Back opens the page before at its end, Next opens the next on its own view (SR-02, SR-04); the last
    leads back to the start page; no "Open the full battle", no clash drawn with its result; Gate I at the campaign's first moment, none on the lead-up
    (Gate 0 off, D-276) or Cowpens, Gate II at Guilford's last minute, Gates III and IV on the 1781 page; presenter mode offered on every page; the start
    page lists the five with their own titles;
  - D-291..D-300 (Fix 13): unit sizes for every Revolutionary War map (XXXX army, XXX corps, no dot, no two dots; militia with no mark or II;
    Morgan and Tarleton corps; Greene and Cornwallis armies); GRH44 to GRH46 low;
  - D-349..D-362 (Fix 20): no "Hessian and British" in the chapter (Trenton keeps its own); "Stewart" for Alexander Stewart, "Stuart" only for the
    other men;
  - D-377..D-383 (Fix 21b, SC-08): no historian's name in a sentence of the chapter file or its preview-only pages, but the listed exceptions;
  - D-397..D-405 (Fix 23, SC-13): the chain plays in 600 s or less at 1440x900 (gates' waits not counted); Guilford's battle moves within a quarter of
    Cowpens's speed (SC-14);
  - D-387..D-396 (Fix 22, SC-11): every gate's scorecard fits its pane, 200 to 420 px wide and on the real pages at six widths and two phones (full tier).
"""
import html as H, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C

CHID = 'hist-340-greene'; ORDER = C.CHAPTER_PAGES
PREVIEW = ('greene-lead-up-1780', 'greene-operational-brief', 'greene-sc-1781')
HIST = re.compile(r"\b(Johnson|McCrady|Coakley|Conn|Ward|Gordon|Moring|Boatner|Burke Davis|Davis|Hatch|Babits|Joshua Howard|Bearss|Fleming|Skinner|Moncure|Lipscomb|Saberton|Stryker|Draper|Lumpkin|Wickwire|Bellesiles|Lossing)\b")
EXCEPT = [('greene-sc-1781', "Johnson's spelling; McCrady writes Stuart"), ('greene-lead-up-1780', "Ward 1952; Wilson 2005")]
OTHERMEN = re.compile(r"James Stuart|Dugald Stuart|Lt\. Col\. Stuart|Stuart in |Stuart, Moffett|S143 Stuart|John Stuart|McCrady writes Stuart|Stuart's report|Stuart \(71st\)")
CHAIN = 600


def strings(o, path=''):
    if isinstance(o, dict):
        for k, v in o.items(): yield from strings(v, path + '.' + k)
    elif isinstance(o, list):
        for i, v in enumerate(o): yield from strings(v, '%s[%d]' % (path, i))
    elif isinstance(o, str): yield path, o


def formats(rep):
    import data_io
    ch = C.chapter(); by = {e['page']: e for e in ch['playbacks']}
    # Fix 10: order, links, gates, presenter, the start page
    rep.ok(ch['order'] == ORDER, 'format: the chapter lists %s, not the five pages in order' % ch['order'])
    for i, p in enumerate(ORDER):
        e = by.get(p)
        if not rep.ok(e, 'format: %s has no entry in the chapter file' % p): continue
        L = e['links']; kinds = [(x['kind'], x.get('playback') or 'course') for x in L]
        want = ([('previous', ORDER[i - 1])] if i else []) + [('next', ORDER[i + 1] if i + 1 < len(ORDER) else 'course')]
        rep.ok(kinds == want, 'format: %s offers %s, not %s' % (p, kinds, want))
        for x in L:
            rep.ok(not x.get('full'), 'format: %s offers "Open the full battle" (%s)' % (p, x.get('playback')))
            if x['kind'] == 'previous': rep.ok(x.get('at') == C.battle(ORDER[i - 1])['time']['end'], 'format: %s: Back opens %s at %s, not at its end' % (p, x['playback'], x.get('at')))
            if x['kind'] == 'next': rep.ok(not x.get('at'), 'format: %s: Next carries an `at` (%s): the next page opens on its own view (SR-02, SR-04)' % (p, x.get('at')))
        if i + 1 == len(ORDER): rep.ok(L[-1].get('url') == '../../chapters/%s/' % CHID, 'format: the last page does not lead back to the chapter start page')
        rep.ok(not (e.get('clashes') or {}).get('result'), 'format: %s draws a clash with its result' % p)
        rep.ok((e.get('playback') or {}).get('presenter', {}).get('offer'), 'format: %s does not offer presenter mode' % p)
    gates = {p: [(g['id'], g['at']) for g in by[p].get('gates', [])] for p in ORDER}
    want = {'greene-lead-up-1780': [], 'cowpens': [], 'greene-carolina-campaign': [('GRG1', C.battle('greene-carolina-campaign')['time']['start'])],
            'guilford-courthouse': [('GRG2', C.battle('guilford-courthouse')['time']['end'])]}
    for p, w in want.items(): rep.ok(gates[p] == w, 'format: gates on %s are %s, not %s' % (p, gates[p], w))
    rep.ok([g[0] for g in gates['greene-sc-1781']] == ['GRG3', 'GRG4'], 'format: the 1781 page keeps Gates III and IV, not %s' % gates['greene-sc-1781'])
    page = open(os.path.join(C.ROOT, 'chapters', CHID, 'index.html'), encoding='utf-8').read()
    items = re.findall(r'<li>\s*<a href="\.\./\.\./playbacks/([^/]+)/\?chapter=%s">(.*?)<span>(.*?)</span>' % CHID, page, re.S)
    rep.ok([i[0] for i in items] == ORDER, 'format: the start page lists %s' % [i[0] for i in items])
    for p, t, s in items:
        b = C.battle(p); rep.ok(H.unescape(t).strip() == b['title'] and H.unescape(s).strip() == b.get('subtitle', ''), "format: the start page's entry for %s is not the page's own title and subtitle" % p)
    # Fix 13: unit sizes on every page of the chapter
    for p in ORDER:
        b = C.battle(p); U = {u['id']: dict(u) for u in b['units']}; marks = ((by[p].get('playback') or {}).get('symbols') or {}).get('marks') or {}
        for u, m in marks.items():
            if rep.ok(u in U, '%s: marks names %s, not a unit' % (p, u)): U[u].update(m)
        for t in b['tracks']:
            u = U[t['unit']]; e = marks.get(t['unit'], {}).get('echelon') or t.get('echelon') or u['echelon']; tid = t['id']
            if u['branch'] == 'naval': continue
            rep.ok(e not in ('detachment', 'squadrons'), '%s: %s is drawn with %s (D-292)' % (p, tid, e))
            rep.ok(not (u['branch'] == 'militia' and e not in ('unstated', 'battalion')), '%s: militia %s has size %s (D-293)' % (p, tid, e))
            rep.ok(u['branch'] != 'dragoons', '%s: %s still has the horseshoe' % (p, tid))
            rep.ok(not (tid in ('GL-GR4', 'GL-CW', 'GC-GR', 'GC-CW', 'G-US-ARMY', 'G-BR-ARMY', 'GS-GR') and e != 'army'), '%s: %s is %s, not an army' % (p, tid, e))
            rep.ok(not (tid in ('GL-MO', 'C-US-MORGAN', 'C-BR-TARL') and e != 'corps'), '%s: %s is %s, not a corps' % (p, tid, e))
        P = b['playback']
        for x in (P.get('groups') or []) + ((P.get('handoff') or {}).get('units') or []): rep.ok(x.get('echelon') not in ('detachment', 'squadrons'), '%s: the symbol %s is drawn with %s' % (p, x['label'], x['echelon']))
        if p == 'cowpens': rep.ok([x['echelon'] for x in P['groups'] + (P.get('handoff') or {}).get('units', [])] == ['corps'] * 2, 'cowpens: a group symbol is not a corps')
    Hy = data_io.table('Revolutionary War', 'Hypotheses')
    for h in ('GRH44', 'GRH45', 'GRH46'):
        if rep.ok(Hy.has(h), 'no hypothesis %s' % h): rep.ok(Hy.get(h)['confidence'] == 'low', '%s is rated %s (SR-21)' % (h, Hy.get(h)['confidence']))
    # Fix 20: side names and Stewart
    chtxt = open(os.path.join(C.ROOT, 'chapters', CHID + '.json'), encoding='utf-8').read()
    rep.ok('Hessian and British' not in chtxt, 'format: the chapter file has "Hessian and British" %d times (D-350)' % chtxt.count('Hessian and British'))
    for p in ORDER:
        for f in ('battle.json', 'index.html'): rep.ok('Hessian and British' not in open(os.path.join(C.ROOT, 'playbacks', p, f), encoding='utf-8').read(), 'format: %s/%s has "Hessian and British"' % (p, f))
    rep.ok('Hessian and British' in open(os.path.join(C.ROOT, 'playbacks', 'trenton', 'battle.json'), encoding='utf-8').read(), 'format: Trenton has lost its "Hessian and British"')
    for src, t in [('the chapter file', chtxt)] + [(p + ' battle file', open(os.path.join(C.ROOT, 'playbacks', p, 'battle.json'), encoding='utf-8').read()) for p in ORDER]:
        for m in re.finditer('Stuart', t):
            rep.ok(OTHERMEN.search(t[max(0, m.start() - 40):m.end() + 40]), 'format: "Stuart" in %s (D-351: Stewart): ...%s...' % (src, t[max(0, m.start() - 40):m.end() + 30]))
    # Fix 21b: no historian's name in a sentence
    for p in PREVIEW:
        for path, s in strings({k: v for k, v in C.battle(p).items() if k != 'sources'}):
            if path.startswith('.reconstructions'): continue
            for m in HIST.finditer(s):
                rep.ok(any(pg == p and t in s for pg, t in EXCEPT), 'names: %s%s names %s (D-378): %s' % (p, path, m.group(0), s[max(0, m.start() - 50):m.end() + 50]))
    for path, s in strings({k: v for k, v in ch.items() if k != 'sources'}):
        for m in HIST.finditer(s): rep.fail('names: chapter file %s names %s (D-378): %s' % (path, m.group(0), s[:120]))


# Each page's play time from the chapter at 1440x900, measured on main on 21 Dec 2026 (the check diet; Fix 23's table). A quick run plays only the
# pages a fix touched and takes these for the others: a fix to one page's rows changes only that page's time. When app/ changed, every page may
# have, so the quick run plays all five (and the full tier always does).
SECONDS = {'greene-lead-up-1780': 89, 'cowpens': 131, 'greene-carolina-campaign': 106, 'guilford-courthouse': 128, 'greene-sc-1781': 136}
SPEED = {'cowpens': 34.5, 'guilford-courthouse': 35.9}


def chain(br, rep, pages=None, w=1440, h=900):
    """the chain's length and the two battles' speeds: played for the pages named, the measured figures for the others"""
    if pages is None or C.git('diff', '--name-only', 'origin/main', '--', 'app').strip(): pages = ORDER
    tot = 0; spd = {}; how = []
    for p in ORDER:
        if p in pages:
            R, kb, gates, errs = C.recording(br, p, w, h); sec = C.seconds(R); how.append('%s %.0f s played' % (p, sec))
            if p == 'cowpens': spd['c'] = C.speed(R, 412, 9999)
            if p == 'guilford-courthouse': spd['g'] = C.speed(R, 764, 9999)
        else: sec = SECONDS[p]; how.append('%s %d s as measured' % (p, sec))
        tot += sec
    spd.setdefault('c', SPEED['cowpens']); spd.setdefault('g', SPEED['guilford-courthouse'])
    rep.ok(tot <= CHAIN, '%dx%d: the chain takes %.0f s (600 or less wanted, D-401): %s' % (w, h, tot, '; '.join(how)))
    rep.ok(0.75 <= spd['g'] / max(1e-6, spd['c']) <= 1.25, "%dx%d: Guilford's battle moves at %.1f px/s, Cowpens's at %.1f (within a quarter, D-399)" % (w, h, spd['g'], spd['c']))
    rep.note('%dx%d: chain %.0f s (%.1f min); Guilford battle %.1f px/s, Cowpens battle %.1f px/s' % (w, h, tot, tot / 60, spd['g'], spd['c']))


def quick(br, rep, pages=None):
    chain(br, rep, pages)


def full(br, rep, argv):
    C.part(rep, 'chapter_walk')          # Fix 10's walk: from the start page, Next and Back through the five pages, at three sizes
    C.part(rep, 'chapter_sizes')         # Fix 13's walk: the size marks and the Militia mark drawn on the five pages
    C.part(rep, 'chapter_scorecards')    # Fix 22's walk: every gate's scorecard in narrow panes and on the real pages


if __name__ == '__main__':
    sys.exit(C.run(sys.modules[__name__], sys.argv[1:]))
