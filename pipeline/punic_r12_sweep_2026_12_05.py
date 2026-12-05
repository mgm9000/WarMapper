"""R-12 of Morgan's map review (5 Dec 2026): the sweep of the 13 slots that are not Chapter 1, so the Second and Third Wars start clean.
Safe to run any number of times (rows are found by id; a callout already there is never overwritten; a route's lines are recomputed the same).

  ITINERE=<itinere_roads.geojson> python3 pipeline/punic_r12_sweep_2026_12_05.py            # phase 1: routes and text lines
  python3 tools/export_battles.py && python3 tools/build.py                                 # rebuild the battle files
  python3 pipeline/punic_r12_sweep_2026_12_05.py --strict                                   # phase 2: naval.strict where the check now passes

What it does, and what it leaves for Morgan:
1. ROUTES (R-4's method, approved by Morgan on 4 Dec 2026 at 13:44 PT; SR-56; Punic Wars only). pipeline/route_infer.py is run on the seven
   orientation campaigns of Chapters 2 and 3 (PUN2-A, -C1, -C2, -E, -F, -H and PUN3-A; battle courses are left alone). Two things it does not
   leave to the method:
   - RPW-T2a-SE-03 is the one route of these campaigns a source shapes (Polybius 3.68.12 has the legions march through Rome; Goldsworthy p. 173:
     through, or more probably past): route_method `source`, so the method keeps it.
   - RPW-T2h-SC-12 and -13 (Scipio's fleet round the toe of Italy, P-5's computed paths): the method found "no way along the coast" (the traced
     sea shuts the Strait of Messina) and would have drawn a straight line over the toe of Calabria. They keep their line (`keep`).
   Hannibal's march in 2a is NOT marked `source`: its Routes rows say "Not from a source: it only keeps the march off the sea". Lazenby's route
   (X-07) is the sequence of places (the Positions rows, which do not move); the legs between them were never his.
2. TEXT LINES (SR-55, coverage). Every move over a symbol's width that no event or callout names (159 of them on the seven orientation pages)
   gets a callout that restates the row's own activity and place, with the track's label in front. It adds no claim and no source, changes
   no rating. A callout already on the row is never changed.
3. naval.strict (phase 2) on each orientation page whose naval check fails nothing.

Left alone, on purpose, and listed in claude/punic-wars-map-review-r12-outcome.md: every unit's end state and origin (they need a reading of
a source), the fleet tracks that march inland (a ground track of their own: C-4, C-8, C-13), every camera value (C-4 to C-14), the three
fleet positions and moves that only a split can fix.
"""
import json, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(ROOT, 'tools'))
import openpyxl

WB = os.path.join(ROOT, 'data', 'WarMapper battle data', 'Punic Wars.xlsx')
CAMPAIGNS = ['PUN2-A', 'PUN2-C1', 'PUN2-C2', 'PUN2-E', 'PUN2-F', 'PUN2-H', 'PUN3-A']
ORIENTATIONS = {'pw2-hannibal-march': 'PUN2-A', 'pw2-to-trasimene': 'PUN2-C1', 'pw2-italy-217-216': 'PUN2-C2', 'pw2-the-long-war': 'PUN2-E',
                'pw2-spain-and-italy': 'PUN2-F', 'pw2-africa': 'PUN2-H', 'pw3-war-declared': 'PUN3-A'}
WHEN = '5 Dec 2026'
SE03_BASIS = ('the course passes Rome: Polybius 3.68.12 has the legions march through the city and Goldsworthy p. 173 through, or more probably '
              'past, it; the line between the places is a computed path round the sea (P-2), not from a source')
KEEP_SEA = ('kept: P-5\'s computed path round the toe of Italy, which no book gives; the method found no water way between the two berths on '
            'the traced sea (the Strait of Messina is closed in it) and a straight line would cross Calabria')
NAVAL_WHAT = 'The naval check (SR-53) fails, rather than warns, when a fleet is drawn on land in this playback'
NAVAL_WHY = 'R-12 sweep of the map review of 4 Dec 2026 (5 Dec 2026): the playback\'s fleets stand and move over water'


def cols(ws): return {c.value: i + 1 for i, c in enumerate(ws[1]) if c.value}


def routes():
    """Phase 1a: SE-03 as a sourced route, then the method on the seven campaigns, with the two keeps."""
    wb = openpyxl.load_workbook(WB); ws = wb['Routes']; C = cols(ws)
    for col in ('route_method', 'route_basis'):
        if col not in C: C[col] = ws.max_column + 1; ws.cell(1, C[col], col)
    for i in range(2, ws.max_row + 1):
        if ws.cell(i, C['route_id']).value == 'RPW-T2a-SE-03':
            ws.cell(i, C['route_method'], 'source'); ws.cell(i, C['route_basis'], SE03_BASIS)
    wb.save(WB)
    import route_infer as ri
    ri.TODAY = WHEN; ri.TAG = 'R-4 (%s, run by R-12; SR-56 proposed)' % WHEN
    R, P, ctl = ri.load(); want = set(CAMPAIGNS)
    sel = [r for r in R if r.get('campaign_id') in want and (r.get('kind') or '') in ('land', 'sea', 'strait', 'river', 'lake') and not r.get('battle_id') and r.get('route_id') not in LEAVE]
    recon = ri.Recon(); segs = ri.itinere(); props = []
    for r in sel:
        p = ri.infer(r, P, recon, segs, ctl); p['line'] = [[round(q[0], 5), round(q[1], 5)] for q in p['line']]
        if p['method'] == 'straight' and p['kind'] == 'sea' and p['old_points'] > 2:      # a straight sea line over land: keep the old one
            p = dict(p, method='keep', basis=KEEP_SEA)
        props.append(p)
    n = ri.write(props)
    # the writer calls a keep `source` only when its basis says so; the two sea keeps are `keep`
    print('Routes: %d rows written (%s)' % (n, ', '.join('%s %d' % (m, sum(1 for p in props if p['method'] == m)) for m in sorted({p['method'] for p in props}))))
    return props


LEAVE = {'RPW-T2f-HB-02', 'RPW-T2f-HB-03', 'RPW-T2f-HB-04'}     # Hasdrubal Barca's legs of 208 to 207: C-11's (C-1 says leave them alone); HB-03 and HB-04 are stored NOT DRAWN (PWH-58)
LEAVE_POS = {'T2f-HB-02', 'T2f-HB-03', 'T2f-HB-04'}

STRAITS = {   # a leg whose line the traced coast (Natural Earth 1:10m) cuts by less than a few hundred metres: R-1's kind `strait` (SR-53)
    'RPW-T3a-FL-04': 'into the Lake of Tunis past the Goletta channel; the traced coast lies within 0.13 km of the line',
    'RPW-T3a-FL-06': 'out of the Lake of Tunis past the Goletta channel; the traced coast lies within 0.13 km of the line',
    'RPW-T2h-MG-04': 'through the Strait of Gibraltar, 14 km wide; the traced coast lies within 0.3 km of the line',
}


def straits():
    """Phase 1a2: the three legs the naval check still found on land by a coast's width, set to kind `strait`, as R-1 did for the Strait of
    Messina; the method's own line and basis stay."""
    wb = openpyxl.load_workbook(WB); ws = wb['Routes']; C = cols(ws); n = 0
    for i in range(2, ws.max_row + 1):
        rid = ws.cell(i, C['route_id']).value
        if rid in STRAITS:
            ws.cell(i, C['kind'], 'strait'); b = ws.cell(i, C['route_basis']).value or ''
            tail = ' Kind strait (R-12, %s): %s.' % (WHEN, STRAITS[rid])
            if tail not in b: ws.cell(i, C['route_basis'], b + tail)
            n += 1
    wb.save(WB); print('Routes: %d legs set to kind strait' % n)


def short(place):
    return re.sub(r'\s*\(modern [^)]*\)', '', place or '').strip()


def callout_text(label, activity, place):
    a = re.sub(r'\s+', ' ', (activity or '').strip()).rstrip('.')
    p = short(place)
    first = re.sub(r'[^\w ]', '', p.split(' ')[0]).lower() if p else ''
    if p and len(a) < 28 and first and first not in a.lower():
        a = '%s (%s)' % (a, re.sub(r'\s*\((not located)\)', ', not located', p))
    return '%s: %s.' % (label, a)


def callouts():
    """Phase 1b: a callout for each move no event or callout names, from the row's own activity and place."""
    import consistency_check as cc
    todo = {}
    for pb in ORIENTATIONS:
        b = json.load(open(os.path.join(ROOT, 'playbacks', pb, 'battle.json'), encoding='utf-8'))
        warn = []; cc.lifecycle_rules(b, [], warn)
        ids = []
        for w in warn:
            if 'named by no event' in w: ids = w.split(': ')[-1].split(', ')
        lab = {t['id']: t['label'] for t in b['tracks']}
        for t in b['tracks']:
            for s in t['steps']:
                if s['id'] in ids: todo[s['id']] = (pb, lab[t['id']], s.get('activity'), s.get('place'))
    wb = openpyxl.load_workbook(WB); ws = wb['Positions']; C = cols(ws); n = 0
    for i in range(2, ws.max_row + 1):
        pid = ws.cell(i, C['pos_id']).value
        if pid in todo and pid not in LEAVE_POS and not ws.cell(i, C['callout']).value:
            pb, label, act, place = todo[pid]
            ws.cell(i, C['callout'], callout_text(label, act, place))
            note = ws.cell(i, C['reviewer_notes']).value or ''
            tag = 'R-12 (%s): the callout restates the row\'s own activity and place; no claim or source added.' % WHEN
            if tag not in note: ws.cell(i, C['reviewer_notes'], (note + ' ' if note else '') + tag)
            n += 1
    wb.save(WB); print('Positions: %d callouts written (of %d moves unnamed)' % (n, len(todo)))


def strict():
    """Phase 2: naval.strict on each orientation page whose fleets now fail nothing (the battle files are rebuilt first)."""
    import consistency_check as cc
    wb = openpyxl.load_workbook(WB); ws = wb['Playback settings']; C = cols(ws)
    have = {(ws.cell(i, C['playback_id']).value, ws.cell(i, C['setting']).value) for i in range(2, ws.max_row + 1)}; put = []; held = []
    for pb in ORIENTATIONS:
        b = json.load(open(os.path.join(ROOT, 'playbacks', pb, 'battle.json'), encoding='utf-8'))
        bad = cc.naval_rules(b, [], [], force=True)
        if bad: held.append((pb, len(bad))); continue
        if (pb, 'naval.strict') in have: continue
        r = ws.max_row + 1
        for k, v in (('playback_id', pb), ('setting', 'naval.strict'), ('value', True), ('what it does', NAVAL_WHAT), ('why', NAVAL_WHY)): ws.cell(r, C[k], v)
        put.append(pb)
    wb.save(WB); print('Playback settings: naval.strict set on %s; held (still failing): %s' % (', '.join(put) or 'none new', held or 'none'))


if __name__ == '__main__':
    if '--strict' in sys.argv: strict()
    else: routes(); straits(); callouts()
