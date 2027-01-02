"""Write every battle's battle file from the battle data, or check the ones already written.

The CSV files in data/WarMapper battle data/csv/ are the master copy of the battle data (SR-23; D-124, 10 Dec 2026): one folder per war (the
same sheets in each, holding only that war's rows) and "Sources and notes" (the change log, Sources, Source candidates, the presets and the
names index, which every war shares). This script reads them all as one set of tables, through tools/data_io.py and the column types in
data/WarMapper battle data/schema/, and writes one battle file per row of the Playbacks sheets (playbacks/<playback>/battle.json, in the
format docs/battle-file.md describes). No battle has a script of its own: a new battle is new rows in its war's CSV files.

  python3 tools/export_battles.py              write all battle files, then check them
  python3 tools/export_battles.py ypres        one battle only
  python3 tools/export_battles.py --check      check the files as they stand, without rewriting them, and the CSV files against their schema

A battle file that breaks the format is not written. Positions that would have a unit move implausibly fast are listed as warnings, and so
are places where one side's symbol is drawn on top of the other's (a unit overrun on the map without the data saying what became of it).
It also writes the catalog of pages, catalog.json, and docs/page-index.md, the same for a person to read (tools/page_catalog.py): the pages'
wars, campaigns, chapters and statuses. A Playbacks row with no status, or an unknown one, stops the export before anything is written.
After exporting, run tools/build.py to put the new data into the pages. For a workbook to read, run tools/make_workbook.py.
"""
import csv, datetime as dt, io, json, math, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'pipeline'))
import battlefile as bf
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import data_io, make_relief, page_catalog, reader_words

WORKBOOK = os.path.join(ROOT, 'data', 'WarMapper battle data')   # the folder of the battle data; its name is the record's "workbook"
SHARED = data_io.SHARED                                            # the book every war shares
BRANCH = {'horse artillery': 'artillery'}
ECHELON = {'regiment (part)': 'regiment'}
ARRIVAL_NOTE = "The approach is not recorded in the sources read. The unit is drawn coming up from %s the day before it is first placed."
VIRTUAL_NOTE = "Shown leaving its division's last recorded position. Where the unit itself was at this moment is not in the sources read."
# a row's own id, on the sheets whose ids must not repeat across the books (a war's rows sit in one book only)
IDS = {'Wars': 'war_id', 'Campaigns': 'campaign_id', 'Battles': 'battle_id', 'Phases': 'phase_id', 'Sides': 'side_id', 'Units': 'unit_id',
       'Assignments': 'assign_id', 'Positions': 'pos_id', 'Routes': 'route_id', 'Events': 'event_id', 'Hypotheses': 'hypothesis_id',
       'Gaps': 'gap_id', 'Places': 'place_id', 'Sources': 'source_id', 'Source candidates': 'candidate_id', 'Playbacks': 'playback_id',
       'Reconstructions': 'recon_id', 'Links': 'link_id', 'Next links': 'link_id', 'Clashes': 'clash_id', 'Control places': 'cplace_id', 'Control': 'control_id'}


def workbooks():
    """The books of the battle data (a folder of CSV files each; before D-124, a workbook each): the wars by name, then the shared one."""
    return data_io.books()


def load():
    """Every sheet as a list of rows, each a dict by column heading: a sheet that more than one book has is read as one, the rows of
    each book in turn. Each war's book holds one war: a row naming another war's campaign, side or playback stops the export, and so
    does an id used twice, or a war whose sheets differ from the others'."""
    out = {}; layout = {}; whose = {}
    for name in workbooks():
        book = data_io.read(name)
        if name != SHARED: layout[name] = [sheet for sheet, head, rows in book]
        for sheet, head, rows_ in book:
            if not head: continue
            rows = [bf.shift_tree(dict(zip(head, r))) for r in rows_ if r and r[0] not in (None, '')]   # BCE dates carried shifted (pipeline/battlefile.py, BCE_SHIFT)
            for r in rows: whose[id(r)] = name
            out.setdefault(sheet, []).extend(rows)
    first = next(iter(layout.values()), [])
    for name, sheets in layout.items():
        assert sheets == first, '%s: its sheets (%s) differ from the other wars\' (%s)' % (name, ', '.join(sheets), ', '.join(first))
    for sheet, key in IDS.items():
        seen = {}
        for r in out.get(sheet, []):
            k = r.get(key)
            if k in (None, ''): continue
            assert k not in seen, '%s: id %s is in both %s and %s (or twice in one)' % (sheet, k, seen[k], whose[id(r)])
            seen[k] = whose[id(r)]
    war_of = {}                                       # each war workbook's war, from its Wars sheet
    for r in out.get('Wars', []): war_of.setdefault(whose[id(r)], set()).add(r['war_id'])
    for name, w in war_of.items(): assert len(w) == 1, '%s: its Wars sheet must name one war, not %s' % (name, ', '.join(sorted(w)))
    war_of = {n: next(iter(w)) for n, w in war_of.items()}
    camp = {r['campaign_id']: r['war_id'] for r in out.get('Campaigns', [])}
    side = {r['side_id']: r['war_id'] for r in out.get('Sides', [])}
    pb = {r['playback_id']: camp.get(r['campaign_id']) for r in out.get('Playbacks', [])}
    test = {'Campaigns': lambda r: r['war_id'], 'Sides': lambda r: r['war_id'], 'Units': lambda r: side.get(r['side_id']),
            'Positions': lambda r: camp.get(r['campaign_id']), 'Routes': lambda r: camp.get(r['campaign_id']), 'Events': lambda r: camp.get(r['campaign_id']),
            'Playbacks': lambda r: camp.get(r['campaign_id'])}
    for s in ('Tracks', 'Playback settings', 'Labels', 'Maps', 'Summaries', 'Nations', 'Reconstructions', 'Clashes', 'Control places'): test[s] = lambda r: pb.get(r['playback_id'])
    cpl = {r['cplace_id']: pb.get(r['playback_id']) for r in out.get('Control places', [])}
    test['Control'] = lambda r: cpl.get(r['cplace_id'])
    test['Next links'] = lambda r: pb.get(r['from_playback'])
    for sheet, f in test.items():
        for r in out.get(sheet, []):
            name = whose[id(r)]
            if name == SHARED: continue
            assert f(r) == war_of.get(name), '%s, %s: the row %s belongs to %s, not to this workbook\'s war (%s)' % (
                name, sheet, next(iter(r.values())), f(r), war_of.get(name))
    title = {r['source_id']: r['title'] for r in out.get('Sources', [])}
    for r in out.get('Source uses', []):
        assert r['source_id'] in title, '%s, Source uses: %s is not on the Sources sheet' % (whose[id(r)], r['source_id'])
    return out


def yes(v): return v is True or str(v or '').strip().lower() in ('yes', 'y', 'true', '1')
def blank(v): return v is None or str(v).strip() == ''
def text(v): return None if blank(v) else (v.strip() if isinstance(v, str) else v)
def num(v): return int(v) if isinstance(v, float) and v.is_integer() else v
def when(v):
    """A time as the data writes it ('1863-07-01 08:00', a date, 'unknown') -> the battle file's form."""
    if isinstance(v, dt.datetime): v = v.strftime('%Y-%m-%d %H:%M:%S' if v.second else '%Y-%m-%d %H:%M') if (v.hour or v.minute or v.second) else v.strftime('%Y-%m-%d')
    elif isinstance(v, dt.date): v = v.isoformat()
    return bf.iso(v)
def points(s):
    """'lat, lon; lat, lon' -> [[lon, lat], ...]"""
    return [bf.ll(*[float(x) for x in q.split(',')]) for q in str(s).split(';') if q.strip()]


def sheet_positions(mp, fit, tracks):
    """Positions on an engraving shown as printed, from the same thin-plate spline that stretches it onto the ground (scan pixel <- place),
    in the pixels of the picture that comes with the page. Also a coarse table of the same (lookup) for the player to move between the two."""
    import numpy as np
    from scipy.interpolate import RBFInterpolator
    R = 6378137.0
    merc = lambda q: (R * math.radians(q[0]), R * math.log(math.tan(math.pi / 4 + math.radians(q[1]) / 2)))
    G = np.array([merc((p['lon'], p['lat'])) for p in fit['points']]); S = np.array([p['scan_px'] for p in fit['points']], float)
    f = RBFInterpolator(G, S, kernel='thin_plate_spline'); x0, y0 = fit['crop'][:2]; red = fit['sheet']['reduced']
    def px(pts):
        q = f(np.array([merc(p) for p in pts]))
        return [[round((a - x0) * red, 1), round((b - y0) * red, 1)] for a, b in q]
    for tr in tracks:
        for st in tr['steps']:
            if st.get('at') and not (st.get('on') or {}).get(mp['id']): st['on'] = dict(st.get('on') or {}, **{mp['id']: px(st['at'])})
            if st.get('via'): st['via_on'] = {mp['id']: px(st['via'])}
    P = fit['pieces']; w = min(c[0][0] for c in P); e = max(c[1][0] for c in P); s_ = min(c[2][1] for c in P); n = max(c[0][1] for c in P); N = 40
    grid = [(w + (e - w) * i / (N - 1), n - (n - s_) * j / (N - 1)) for j in range(N) for i in range(N)]
    mp['lookup'] = {'ext': [w, s_, e, n], 'n': [N, N], 'xy': [[round(a), round(b)] for a, b in px(grid)]}


def settings(rows):
    """The Playback settings sheet -> nested settings. 'bases.1.label' is the label of the first base; a value written [..] is a list."""
    root = {}
    for r in rows:
        v = r['value']
        if isinstance(v, str) and v.strip()[:1] in '[{': v = json.loads(v)
        path = str(r['setting']).split('.'); node = root
        for i, seg in enumerate(path):
            last = i == len(path) - 1; key = int(seg) - 1 if seg.isdigit() else seg
            nxt = None if last else ([] if path[i + 1].isdigit() else {})
            if isinstance(node, list):
                while len(node) <= key: node.append(None)
                if last: node[key] = num(v)
                else:
                    if node[key] is None: node[key] = nxt
                    node = node[key]
            else:
                if last: node[key] = num(v)
                else: node = node.setdefault(key, nxt)
    return root


EVERY = 'all'       # the preset every battle starts from, before the ones its based_on row names


def preset_table(W):
    """{preset: [rows]} from the Playback presets sheet of the shared workbook (columns preset, setting, value, what it does, why)."""
    out = {}
    for r in W.get('Playback presets', []):
        out.setdefault(str(r['preset']).strip(), []).append({'setting': r['setting'], 'value': r['value']})
    return out


def merge(into, over):
    """Lay `over` on `into`: names inside names are merged, anything else (a value, a list) replaces what was there."""
    for k, v in over.items():
        if isinstance(v, dict) and isinstance(into.get(k), dict): merge(into[k], v)
        else: into[k] = json.loads(json.dumps(v))
    return into


def chain(own):
    """The presets a battle is based on, in the order they are laid on: `all`, then those its based_on row names."""
    named = own.get('based_on') or []
    if isinstance(named, str): named = [n.strip() for n in named.split(',') if n.strip()]
    return [EVERY] + [n for n in named if n != EVERY]


def resolve(rows, W, battle=None):
    """A battle's playback settings: its presets laid on one another in turn (Playback presets sheet), then its own rows on top. The battle
    file gets the result, so it reads as if the battle had set everything itself: the format and the player are unchanged by presets.
    - based_on (the battle's own row) names its presets, e.g. ["tactical", "us-maps"]; `all` comes first for every battle.
    - A preset's base.<name>.* is a standard map for the Type of map menu; a battle's bases.N.use = <name> takes it, and the battle's own
      bases.N.* rows win over it.
    - Worked out from the battle itself (where the battle does not set the value): arrows.min_share (a share of the width of the battle's
      ground, view extent) gives arrows.min_km; arrows.reach_seconds (seconds of play at the opening speed) gives arrows.reach_minutes;
      trails.fade_seconds gives trails.fade_after and trails.fade_over. These three never reach the battle file themselves.
    - start_base, where the battle does not set it: its first reconstructed map on the Type of map menu, if it has one (SR-02); otherwise
      the player's own rule (a period map that covers the opening view, else the current map)."""
    own = settings(rows); P = preset_table(W); names = chain(own); out = {}
    for n in names:
        assert n in P, 'Playback settings: based_on names the preset %r, which is not on the Playback presets sheet' % n
        merge(out, settings(P[n]))
    own.pop('based_on', None)
    templates = out.pop('base', {}) or {}
    for b in own.get('bases') or []:
        if b and b.get('use'):
            t = templates.get(b['use']); assert t, 'Playback settings: bases use %r, which no preset of this battle defines (base.%s.*)' % (b['use'], b['use'])
            u = b.pop('use'); full = merge(json.loads(json.dumps(t)), b); b.clear(); b.update(full)
    out = merge(out, own)
    if battle is not None: derive(out, battle)
    return out


def derive(S, battle):
    """The values a preset asks to be worked out from the battle's size and time scale (see resolve)."""
    rate = S.get('rate') or (1 if battle['time_unit'] == 'day' else 5)
    A = S.get('arrows') or {}; share = A.pop('min_share', None); secs = A.pop('reach_seconds', None)
    if share is not None and 'min_km' not in A:
        w, s_, e, n = battle['extent']; width = (e - w) * 111.32 * math.cos(math.radians((s_ + n) / 2))
        A['min_km'] = round(share * width, 2 if share * width < 1 else 1)
    if secs is not None and 'reach_minutes' not in A: A['reach_minutes'] = num(round(secs * rate, 2))
    if 'start_base' not in S:   # SR-02: a battle with its own reconstructed map on the menu opens on it (Morgan, 24 Nov 2026)
        rc = [x for x in S.get('bases') or [] if x and x.get('recon') and not x.get('hidden')]
        if rc: S['start_base'] = rc[0]['id']
    T = S.get('trails') or {}; fs = T.pop('fade_seconds', None)
    if fs is not None:
        if 'fade_after' not in T: T['fade_after'] = num(round(fs * rate, 2))
        if 'fade_over' not in T: T['fade_over'] = num(round(fs * rate, 2))


def in_order(o):
    """The playback settings with every set of names in alphabetical order (lists keep theirs: bases, views, about). The player looks
    settings up by name, so the order means nothing to it; a fixed order keeps a battle file the same whichever rows, of the battle or of
    its presets, a setting comes from."""
    if isinstance(o, dict): return {k: in_order(o[k]) for k in sorted(o)}
    if isinstance(o, list): return [in_order(v) for v in o]
    return o


def reconstructions(name, W, shared=(), phases=(), under=()):
    """Reconstructed base maps of a playback (Reconstructions and Recon layers sheets, and the GeoJSON each names): maps WarMapper draws
    itself from traced lines. Every feature keeps its own source, method, confidence and dates; a layer row gives the layer its title and
    the link to the original map. `shared` (since 27 Nov 2026): ids of reconstructions another playback of the war owns that this one's
    bases name (a regional map under a battlefield): they come first, so the page draws them under the playback's own."""
    out = []
    rows = [r for r in W.get('Reconstructions', []) if r['recon_id'] in shared and r.get('playback_id') != name] + [r for r in W.get('Reconstructions', []) if r.get('playback_id') == name]
    if under: rows.sort(key=lambda r: 0 if r['recon_id'] in under else 1)   # 10 Dec 2026 (the Greene brief): a map that lies under another (a base's `region`) is drawn first, whoever owns it
    for r in rows:
        rid = r['recon_id']; G = json.load(open(os.path.join(ROOT, r['file']), encoding='utf-8'))
        rows = sorted([l for l in W.get('Recon layers', []) if l['recon_id'] == rid], key=lambda l: l.get('order') or 0)
        layers = [{'id': l['layer_id'], 'title': l['title'], 'kind': l['kind'], 'source': text(l.get('source_id')), 'link': text(l.get('link')), 'link_label': text(l.get('link_label')),
                   'method': text(l.get('method')), 'confidence': text(l.get('confidence')), 'from': when(l.get('from')), 'to': when(l.get('to')), 'how': text(l.get('how_read')),
                   'review': text(l.get('review_status')), 'notes': text(l.get('notes'))} for l in rows]
        known = {l['id']: l for l in layers}; feats = []
        for f in G['features']:
            p = f['properties']; g = f['geometry']; lay = p.get('layer')
            assert lay in known, 'Recon layers: %s has no row for layer %r (feature %s of %s)' % (rid, lay, p.get('id'), r['file'])
            c = g['coordinates']
            shape, at = {'Point': ('point', [c]), 'LineString': ('line', [c]), 'Polygon': ('area', c), 'MultiLineString': ('lines', c), 'MultiPolygon': ('areas', c)}[g['type']]
            whole = lambda q, n: q.count(';') >= n          # packing drops repeated points: a line needs two left, a ring three
            packed = (bf.ll(c[1], c[0]) if shape == 'point' else
                      [k for k in ([q for q in (bf.pack(ring) for ring in poly) if whole(q, 3)] for poly in at) if k] if shape == 'areas' else
                      [q for q in (bf.pack(ring) for ring in at) if whole(q, 1)])
            feats.append({'id': p['id'], 'layer': lay, 'kind': p['kind'], 'shape': shape, 'at': packed,
                          'name': p.get('name'), 'desc': p.get('desc'), 'class': p.get('class'), 'width_m': p.get('width_m'), 'min_px': p.get('min_px'), 'number': p.get('number'), 'side': p.get('side'), 'part': p.get('part'), 'file': p.get('file'), 'from_zoom': p.get('from_zoom'), 'files': p.get('files'), 'under': p.get('under'),
                          'from': bf.iso(bf.shift(p.get('from'))), 'to': bf.iso(bf.shift(p.get('to'))), 'side_colour': p.get('side_colour'), 'approximate': p.get('approximate'), 'source': p.get('source_id'), 'method': p.get('method'), 'confidence': p.get('confidence'),
                          'precision_m': p.get('precision_m'), 'basis': p.get('basis'), 'review': p.get('review')})
            if p.get('phase_from'):   # a work that comes on in a phase of a phase-clock playback (2 Dec 2026, the siege of Carthage; SR-31 on a phase clock): `show` is when the page draws it, on the playback's own clock
                at = {x['id']: x for x in phases}
                assert p['phase_from'] in at and (p.get('phase_to') or p['phase_from']) in at, 'Reconstruction %s, feature %s: phase %r or %r is not a phase of playback %s' % (rid, p['id'], p['phase_from'], p.get('phase_to'), name)
                a = bf.stamp(at[p['phase_from']]['from']) + dt.timedelta(minutes=round(60 * float(p.get('phase_share') or 0)))
                feats[-1]['show'] = [a.isoformat()[:16], at[p['phase_to']]['to'] if p.get('phase_to') else phases[-1]['to']]
                feats[-1]['phase'] = p['phase_from']
        for l in layers: l['features'] = sum(1 for f in feats if f['layer'] == l['id'])
        out.append({'id': rid, 'title': r['title'], 'label': text(r.get('label')), 'about': text(r.get('about')), 'note': text(r.get('notes')), 'credit': text(r.get('credit')), 'style': text(r.get('style')),
                    'made': when(r.get('made')), 'review': text(r.get('review_status')), 'file': r['file'], 'sheet': G.get('sheet'), 'layers': layers, 'features': feats})
    return out


def recon_lines(W, ids):
    """{feature id: [[lon, lat], ...]}: the lines of the named reconstructions' GeoJSON, as traced (a route can follow one: Routes along_recon)."""
    out = {}
    for r in W.get('Reconstructions', []):
        if r['recon_id'] not in ids: continue
        for f in json.load(open(os.path.join(ROOT, r['file']), encoding='utf-8'))['features']:
            g = f['geometry']
            if g['type'] == 'LineString': out[f['properties']['id']] = g['coordinates']
            elif g['type'] == 'MultiLineString': out[f['properties']['id']] = max(g['coordinates'], key=len)
    return out


def along(lines, ids, a, b, route_id):
    """A route cut from traced roads (27 Nov 2026): the roads named, joined end to end in the order given, from the point nearest `a` to the
    point nearest `b`, with `a` and `b` themselves at its ends. Points are [lon, lat]."""
    path = []
    for fid in ids:
        assert fid in lines, 'Routes %s: along_recon names %r, which is not a line of the playback\'s reconstructions' % (route_id, fid)
        L = [list(map(float, q[:2])) for q in lines[fid]]
        if path:
            d = lambda q: (q[0] - path[-1][0]) ** 2 + (q[1] - path[-1][1]) ** 2
            if d(L[-1]) < d(L[0]): L = L[::-1]
        elif len(ids) == 1:
            d = lambda q: (q[0] - a[0]) ** 2 + (q[1] - a[1]) ** 2
            if d(L[-1]) < d(L[0]): L = L[::-1]
        path += L[1:] if path and L[0] == path[-1] else L
    near = lambda p: min(range(len(path)), key=lambda i: (path[i][0] - p[0]) ** 2 + (path[i][1] - p[1]) ** 2)
    i, j = near(a), near(b)
    cut = path[i:j + 1] if i <= j else path[j:i + 1][::-1]
    return [bf.ll(a[1], a[0])] + [bf.ll(q[1], q[0]) for q in cut] + [bf.ll(b[1], b[0])]


def links(pb, W):
    """BP-34: a campaign playback and the battle playbacks inside it link to each other (Links sheet: one row per pair, both of one war).
    The campaign's file lists its battles, each with the stretch of time the battle's playback covers; the battle's file names its campaign.
    Times come from the Playbacks rows, so they cannot drift apart. `at` is where the battle opens from the campaign (its start if empty)."""
    rows = {r['playback_id']: r for r in W['Playbacks']}; out = []
    camp_of = {r['playback_id']: r['campaign_id'] for r in W['Playbacks']}
    war = {c['campaign_id']: c['war_id'] for c in W['Campaigns']}
    for r in W.get('Links', []):
        c, b = text(r.get('campaign_playback')), text(r.get('battle_playback'))
        assert c in rows and b in rows, 'Links %s: %s and %s must both be rows on Playbacks' % (r['link_id'], c, b)
        assert war[camp_of[c]] == war[camp_of[b]], 'Links %s: %s and %s are not of the same war' % (r['link_id'], c, b)
        assert c != b, 'Links %s: a playback cannot link to itself' % r['link_id']
        if pb['playback_id'] == c:
            o = rows[b]
            out.append({'kind': 'battle', 'playback': b, 'title': o['title'], 'label': text(r.get('label')), 'from': when(o['time_start']), 'to': when(o['time_end']),
                        'at': when(r.get('opens_at')), 'unit': o['time_unit']})
        elif pb['playback_id'] == b:
            o = rows[c]
            out.append({'kind': 'campaign', 'playback': c, 'title': o['title'], 'label': text(r.get('campaign_label')), 'from': when(o['time_start']), 'to': when(o['time_end']),
                        'unit': o['time_unit']})
    # Next links (since 25 Nov 2026, the South Carolina chapter): playbacks that follow one another in a course chapter. The first
    # one's file names the next one (kind "next"), the next one's names the one before (kind "previous"). `at` is where the other one opens:
    # the next one on its own opening view when empty (no `at`), the one before at its end.
    for r in W.get('Next links', []):
        a, b = text(r.get('from_playback')), text(r.get('to_playback'))
        if b and b.startswith('course:'):   # the last of a chapter leads back to its course page (27 Nov 2026): to_playback "course:<course id>"
            assert a in rows, 'Next links %s: %s must be a row on Playbacks' % (r['link_id'], a)
            if pb['playback_id'] == a:
                cid = b.split(':', 1)[1]; cf = os.path.join(ROOT, 'courses', cid, 'course.json')
                assert os.path.exists(cf), 'Next links %s: no course %s (courses/%s/course.json)' % (r['link_id'], cid, cid)
                ch = text(r.get('chapter')); course = json.load(open(cf, encoding='utf-8'))
                out.append({'kind': 'next', 'course': cid, 'title': course.get('code') or cid, 'label': text(r.get('label')),
                            'url': '../../%s/index.html%s' % (course['path'], ('#chapter-' + ch) if ch else ''), 'chapter': ch})
            continue
        assert a in rows and b in rows, 'Next links %s: %s and %s must both be rows on Playbacks' % (r['link_id'], a, b)
        assert war[camp_of[a]] == war[camp_of[b]], 'Next links %s: %s and %s are not of the same war' % (r['link_id'], a, b)
        assert a != b, 'Next links %s: a playback cannot follow itself' % r['link_id']
        if pb['playback_id'] == a:
            o = rows[b]; x = {'kind': 'next', 'playback': b, 'title': o['title'], 'label': text(r.get('label')), 'from': when(o['time_start']),
                              'to': when(o['time_end']), 'unit': o['time_unit'], 'chapter': text(r.get('chapter'))}
            if not blank(r.get('opens_at')): x['at'] = when(r.get('opens_at'))
            out.append(x)
        elif pb['playback_id'] == b:
            o = rows[a]; out.append({'kind': 'previous', 'playback': a, 'title': o['title'], 'label': text(r.get('back_label')), 'from': when(o['time_start']),
                                     'to': when(o['time_end']), 'at': when(r.get('back_opens_at')) if not blank(r.get('back_opens_at')) else when(o['time_end']),
                                     'unit': o['time_unit'], 'chapter': text(r.get('chapter'))})
    out.sort(key=lambda x: (x['kind'], x.get('from') or ''))
    return out


def located(r):
    """How a clash or a place was put on the map, from the same columns the Positions sheet uses."""
    src = text(r.get('coord_source'))
    return {'source': None if src == 'none' else src, 'basis': text(r.get('coordinate_basis')), 'confidence': text(r.get('coordinate_confidence')),
            'precision_m': int(r['coord_precision_m']) if not blank(r.get('coord_precision_m')) else None}


def orientation(pb, W):
    """An orientation's clashes and places (since 25 Nov 2026): the Clashes sheet, one row per clash or capture, tied to its event; the
    Control places sheet, one row per town, village, fort or port; the Control sheet, one row each time a place changes hands."""
    name = pb['playback_id']
    clashes = []
    for r in [r for r in W.get('Clashes', []) if r.get('playback_id') == name]:
        other = {'won_by': text(r.get('other_won_by')), 'text': text(r.get('other_reading')), 'sources': bf.ids(r.get('other_source_ids'))} if yes(r.get('disputed')) else None
        clashes.append({'id': r['clash_id'], 'event': r['event_id'], 'kind': text(r.get('kind')) or 'fight', 'won_by': text(r.get('won_by')), 'at': bf.ll(r['lat'], r['lon']),
                        'place': text(r.get('place')), 'result': text(r.get('result')), 'captured': text(r.get('captured')), 'captured_by': text(r.get('captured_by')),
                        'ships': text(r.get('ships')), 'disputed': True if yes(r.get('disputed')) else None, 'other': other, 'hypothesis': text(r.get('hypothesis_id')),
                        'method': text(r.get('result_method')), 'confidence': text(r.get('overall_confidence')), 'location': located(r),
                        'sources': bf.ids(r.get('source_ids')), 'notes': text(r.get('notes')), 'review': text(r.get('review_status'))})
        if yes(r.get('ahead')): clashes[-1]['ahead'] = True   # SR-60 (C-2, 5 Dec 2026; every war): the next page's battle, drawn with no winner
        if not blank(r.get('line_to_lat')) and not blank(r.get('line_to_lon')):   # 2 Dec 2026 (Punic Wars P-2, D-21): a thin line from the mark to a point
            clashes[-1]['line_to'] = bf.ll(r['line_to_lat'], r['line_to_lon'])
    changes = {}
    for r in W.get('Control', []): changes.setdefault(r['cplace_id'], []).append(r)
    places = []
    for r in [r for r in W.get('Control places', []) if r.get('playback_id') == name]:
        ctl = [{'from': when(h['from']), 'held_by': text(h['held_by']), 'basis': text(h.get('basis')), 'event': text(h.get('event_id')), 'method': text(h.get('method')),
                'confidence': text(h.get('confidence')), 'sources': bf.ids(h.get('source_ids')), 'notes': text(h.get('notes')), 'review': text(h.get('review_status'))}
               for h in changes.get(r['cplace_id'], [])]
        ctl.sort(key=lambda h: h['from'] or '')
        places.append({'id': r['cplace_id'], 'name': r['name'], 'place': text(r.get('place_id')), 'kind': text(r.get('kind')), 'at': bf.ll(r['lat'], r['lon']), 'location': located(r),
                       'sources': bf.ids(r.get('source_ids')), 'notes': text(r.get('notes')), 'control': ctl})
    return clashes, places


END_STATES = ('stays', 'retreats', 'destroyed', 'merges', 'leaves', 'broken')
ORIGINS = ('start', 'continues', 'edge', 'arrives', 'raised')
def track_end(tr):
    """How a force leaves the record (R-2, 4 Dec 2026; the Punic Wars, SR-55): Tracks columns end_state, end_event, end_into, end_edge, end_text,
    end_sources, end_approved. Absent where the sheet has no end_state (every other war)."""
    st = str(text(tr.get('end_state')) or '').lower()
    if not st: return None
    assert st in END_STATES, 'Tracks %s: end_state %r is not one of %s' % (tr['track_id'], st, ', '.join(END_STATES))
    return {'state': st, 'event': text(tr.get('end_event')), 'into': text(tr.get('end_into')), 'edge': True if yes(tr.get('end_edge')) else None,
            'text': text(tr.get('end_text')), 'sources': bf.ids(tr.get('end_sources')), 'approved': text(tr.get('end_approved'))}
def track_origin(tr):
    """Where a force that comes on after the opening came from (R-2): Tracks columns origin, origin_track, origin_at (lat, lon: for `edge`),
    origin_text, origin_sources."""
    k = str(text(tr.get('origin')) or '').lower()
    if not k: return None
    assert k in ORIGINS, 'Tracks %s: origin %r is not one of %s' % (tr['track_id'], k, ', '.join(ORIGINS))
    at = None
    if not blank(tr.get('origin_at')):
        la, lo = [float(v) for v in str(tr['origin_at']).split(',')]; at = bf.ll(la, lo)
    return {'kind': k, 'track': text(tr.get('origin_track')), 'at': at, 'text': text(tr.get('origin_text')), 'sources': bf.ids(tr.get('origin_sources'))}

def trail_keep(tr, W):
    """SR-61 (C-2, 5 Dec 2026; Morgan, HM5; the Punic Wars): a force's march line kept at full strength from `from` until `until`, then faded as
    every line is. Tracks columns trail_keep_from (optional) and trail_keep_until: a date, or an event or clash id (its moment on the timeline)."""
    if blank(tr.get('trail_keep_until')): return None
    ev = {e['event_id']: e for e in W.get('Events', [])}
    def moment(v):
        v = text(v)
        if v in ev: return when(ev[v].get('playback_at')) or when(ev[v]['time_earliest'])
        return when(v)
    return {'from': moment(tr['trail_keep_from']) if not blank(tr.get('trail_keep_from')) else None, 'until': moment(tr['trail_keep_until'])}


def export(pb, W):
    """One battle file, from the data's rows for the playback `pb` (a row of the Playbacks sheet)."""
    name, camp = pb['playback_id'], pb['campaign_id']
    mine = lambda rows: [r for r in rows if r.get('playback_id') == name]
    war = [c for c in W['Campaigns'] if c['campaign_id'] == camp][0]['war_id']
    P = {p['pos_id']: p for p in W['Positions'] if p['campaign_id'] == camp}
    routes = {r['route_id']: r for r in W['Routes'] if r['campaign_id'] == camp}
    way = lambda r: points(r['waypoints (lat, lon; ...)'])
    link = {(r['from_pos_id'], r['to_pos_id']): r for r in routes.values() if yes(r.get('playback'))}
    units = {u['unit_id']: u for u in W['Units']}

    def geometry(p):
        if blank(p['lat']): return None
        pts = [bf.ll(p['lat'], p['lon'])]
        if not blank(p.get('via')): pts += points(p['via'])
        if not blank(p['line_end_lat']): pts.append(bf.ll(p['line_end_lat'], p['line_end_lon']))
        return pts

    def step(pid, tr):
        assert pid in P, 'Tracks: track %s names row %s, which is not a Positions row of campaign %s' % (tr['track_id'], pid, camp)
        p = P[pid]; se, sl, ee, el = [when(p[k]) for k in ('start_earliest', 'start_latest', 'end_earliest', 'end_latest')]
        frm = when(p.get('show_from')) or sl or se; to = when(p.get('show_to')) or ee or el or frm
        at = None if text(tr.get('off_map')) else geometry(p)
        src = text(p['coord_source'])
        loc = {'source': None if src == 'none' else src, 'basis': text(p['coordinate_basis']), 'confidence': text(p['coordinate_confidence']),
               'precision_m': int(p['coord_precision_m']) if not blank(p['coord_precision_m']) else None}
        return {'id': pid, 'start': [se, sl], 'end': [ee, el], 'show': [frm, to], 'at': at,
                'on': {p['map_id']: [[float(v) for v in q.split(',')] for q in str(p['map_xy']).split(';')]} if not blank(p.get('map_xy')) else None,
                'along': True if yes(p.get('moves_along_line')) else None,
                'march': True if yes(p.get('arrive_at_pace')) else None,
                'activity': text(p['activity']), 'place': text(p['place_description']), 'quote': text(p['source_wording']), 'method': text(p['position_method']),
                'confidence': text(p['overall_confidence']), 'time_basis': text(p['time_basis']), 'location': loc, 'sources': bf.ids(p['source_ids']), 'notes': text(p['notes']),
                'review': text(p['review_status']), 'battle': text(p['battle_id']), 'shared': True if p['unit_id'] != tr['unit_id'] else None,
                'precision': text(p.get('date_precision')), 'season': text(p.get('season')),   # how closely the sources date it (30 Nov 2026): day, month, season, year
                'callout': text(p.get('callout')),   # one sentence for a bubble on the symbol at a stop (27 Nov 2026; Positions column callout, optional)
                'about': True if yes(p.get('faced_about')) else None,
                'label': text(p.get('label'))}   # 12 Dec 2026: the force's name on the map from this row on (Positions column label, optional: "Southern Army (Gates)")   # SR-62 (5 Dec 2026, C-3): the body faced about at this row, so its frame goes to the other side of its line (Positions column faced_about, optional)

    def intent(pid, tr):
        """BP-50 (11 Dec 2026, the Greene preview): a Positions row with `intent` (plan or hope) is not a step. It goes to the
        track's `intents`: the place the plan or hope points at (`to`), the points its arrow passes on the way from its force (`via`),
        the days it is shown, the letter or order that says so (`basis`) and its words for the box (`callout`). Nothing moves along it."""
        p = P[pid]; bad = data_io.intent_rules({k: ('' if v is None else str(v)) for k, v in p.items()})
        assert not bad, 'Positions %s: %s' % (pid, '; '.join(bad))
        se, sl, ee, el = [when(p[k]) for k in ('start_earliest', 'start_latest', 'end_earliest', 'end_latest')]
        frm = when(p.get('show_from')) or sl or se; to = when(p.get('show_to')) or ee or el or frm
        src = text(p['coord_source'])
        return {'id': pid, 'kind': text(p['intent']), 'basis': text(p['intent_basis']), 'show': [frm, to], 'to': bf.ll(p['lat'], p['lon']),
                'via': points(p['via']) if not blank(p.get('via')) else None, 'label': text(p['activity']), 'place': text(p['place_description']),
                'callout': text(p.get('callout')), 'quote': text(p['source_wording']), 'method': text(p['position_method']), 'confidence': text(p['overall_confidence']),
                'location': {'source': None if src == 'none' else src, 'basis': text(p['coordinate_basis']), 'confidence': text(p['coordinate_confidence']),
                             'precision_m': int(p['coord_precision_m']) if not blank(p['coord_precision_m']) else None},
                'sources': bf.ids(p['source_ids']), 'notes': text(p['notes']), 'review': text(p['review_status'])}

    S = resolve(mine(W['Playback settings']), W, {'time_unit': pb['time_unit'], 'extent': [float(pb[k]) for k in ('west', 'south', 'east', 'north')]})
    # the phase clock (30 Nov 2026, the Punic Wars): a battle whose sources give the order of events and no hours. Its phases are the Phases rows
    # of its battles, in the order of column n; each is an hour of the playback's own clock from time_zero, which is only how the player counts
    # (never shown). A Positions or Events row names its phase (phase_from, phase_to); its own times stay blank in the record.
    phases = []
    if S.get('clock') == 'phase':
        rows = sorted([r for r in W.get('Phases', []) if text(r.get('battle_id')) in bf.ids(pb.get('record_battles'))], key=lambda r: (num(r.get('n')) or 0, r['phase_id']))
        z0 = bf.stamp(when(pb['time_zero']))
        nominal = lambda i: (z0 + dt.timedelta(minutes=60 * i)).isoformat()[:16]
        nominal_f = lambda x: (z0 + dt.timedelta(minutes=round(60 * x))).isoformat()[:16]   # part of the way through a phase (SR-69)
        for i, r in enumerate(rows):
            phases.append({'n': i + 1, 'id': r['phase_id'], 'title': r['label'], 'text': text(r.get('text')), 'basis': text(r.get('basis')), 'sources': bf.ids(r.get('source_ids')),
                           'from': nominal(i), 'to': nominal(i + 1)})
            if not blank(r.get('start')):   # a phase with a date of its own (2 Dec 2026, the siege of Carthage: phases a year apart): the span the sources give and how closely (Phases start, end, date_precision, season)
                phases[-1]['date'] = {'first': when(r['start']), 'last': when(r.get('end')) or when(r['start']), 'precision': text(r.get('date_precision')), 'season': text(r.get('season'))}
        at = {x['id']: x for x in phases}
        P = {k: dict(v) for k, v in P.items()}
        for p in P.values():
            if text(p.get('phase_from')) in at:   # a row of another battle of the same campaign names that battle's phases: not this playback's (30 Nov 2026, three battles in one campaign)
                a = at[text(p['phase_from'])]; b = at[text(p.get('phase_to')) or a['id']]
                p['show_from'], p['show_to'] = a['from'], b['to']
                # SR-69 (N-5, 9 Dec 2026, the Trebia's opening): a row may begin or end part of the way through its phase (optional Positions
                # columns phase_from_share, phase_to_share: 0 to 1 of the phase), so an army can march out in column and then deploy within one phase
                sf, sx = num(p.get('phase_from_share')), num(p.get('phase_to_share'))
                if not blank(sf) and 0 < float(sf) < 1: p['show_from'] = nominal_f(a['n'] - 1 + float(sf))
                if not blank(sx) and 0 < float(sx) < 1: p['show_to'] = nominal_f(b['n'] - 1 + float(sx))
        S.pop('clock')
    own_rc = {r['recon_id'] for r in W.get('Reconstructions', []) if r.get('playback_id') == name}
    shared_rc = [x['recon'] for x in S.get('bases') or [] if x and x.get('recon') and x['recon'] not in own_rc]   # a regional map another playback owns
    lines = None; ori = S.get('style') == 'orientation'
    def centre(g): return [sum(q[0] for q in g) / len(g), sum(q[1] for q in g) / len(g)]
    ARR = S.get('arrival')   # units that come into the battle late are drawn coming up, not appearing
    code = {x['side_id']: x['code'] for x in W['Sides']}; T0 = when(pb['time_start'])
    def parent_of(uid, day):   # who the unit answered to on that day, by its assignment records
        rows = [a for a in W['Assignments'] if a['unit_id'] == uid and not blank(a.get('parent_unit_id'))]
        now = [a for a in rows if (when(a['valid_from']) or '')[:10] <= day <= ((when(a['valid_to']) or '9999')[:10])]
        return (now or rows[-1:] or [{}])[0].get('parent_unit_id')
    placed = {}   # track id -> its steps, for a unit that comes up out of its parent formation

    def arrive(tr, steps):
        first = steps[0]
        if not first['at'] or first['show'][0] <= T0 or first.get('virtual'): return
        day = bf.stamp(first['show'][0][:10]).date() - dt.timedelta(days=int(ARR.get('lead', 1)))
        at = day.isoformat()
        if at < T0: return
        pid = parent_of(tr['unit_id'], at); par = placed.get(pid)
        prev = [s for s in (par or []) if s['at'] and s['show'][0] <= at] if par else []
        if prev:   # its parent formation is on the map: the unit comes out of it
            g = prev[-1]['at']; c = [sum(p[0] for p in g) / len(g), sum(p[1] for p in g) / len(g)]; geo = [c]
            whence = units[pid]['map_label'] + "'s line"
        else:      # from behind its own side's lines
            side = ARR.get(code.get(units[tr['unit_id']]['side_id'], ''), {})
            g = first['at']; c = [sum(p[0] for p in g) / len(g), sum(p[1] for p in g) / len(g)]; km = float(ARR.get('km', 10))
            if 'lat' in side: dx, dy = (side['lon'] - c[0]) * math.cos(math.radians(c[1])), side['lat'] - c[1]
            else: b = math.radians(float(side.get('bearing', 90))); dx, dy = math.sin(b), math.cos(b)
            n = math.hypot(dx, dy) or 1; dlat = km / 111.32 * dy / n; dlon = km / (111.32 * math.cos(math.radians(c[1]))) * dx / n
            geo = [[round(p[0] + dlon, 5), round(p[1] + dlat, 5)] for p in g]; whence = 'behind its own lines'
        v = dict(first); v.update(id=first['id'], show=[at, at], start=[at, at], end=[at, at], at=geo, on=None, virtual=True, shared=None, along=None, march=None,
                                  activity='Coming up (approach not recorded)', place='Not recorded', quote=None, method='interpolated', confidence='low', notes=ARRIVAL_NOTE % whence)
        steps.insert(0, v)

    tracks = []
    for tr in mine(W['Tracks']):
        ids = bf.ids(tr.get('rows')) or [k for k, p in P.items() if p['unit_id'] == tr['unit_id']]
        for i in ids: assert i in P, 'Tracks: track %s names row %s, which is not a Positions row of campaign %s' % (tr['track_id'], i, camp)
        meant = [i for i in ids if not blank(P[i].get('intent'))]   # BP-50: plans and hopes are not steps (never drawn as if they happened)
        steps = [step(i, tr) for i in ids if i not in meant]
        if not blank(tr.get('starts_from_row')):   # the symbol sets off from a row of its division's: a stand-in first step
            v = step(tr['starts_from_row'], tr); at = when(tr['starts_at']); who = units[P[v['id']]['unit_id']]['map_label']
            v.update(show=[at, at], virtual=True, shared=None, activity="With %s's column" % who, method='interpolated', confidence='low', notes=VIRTUAL_NOTE)
            steps.insert(0, v)
        steps.sort(key=lambda s: (not s.get('virtual'), s['show'][0], s['show'][1]))   # a stand-in start comes first, whatever the rows after it say
        if steps and steps[0].get('virtual') and len(steps) > 1 and not blank(tr.get('start_move_minutes')):   # it takes this long to reach its first row (a crossing)
            t1 = (bf.stamp(steps[0]['show'][0]) + dt.timedelta(minutes=int(tr['start_move_minutes']))).isoformat()[:16]
            b = steps[1]
            if b['show'][0] < t1: b['show'] = [t1, max(t1, b['show'][1])]
        if ARR and blank(tr.get('starts_from_row')) and blank(tr.get('part_of_track')) and not text(tr.get('off_map')): arrive(tr, steps)
        for a, b in zip(steps, steps[1:]):
            if b['show'][0] < a['show'][1]: a['show'][1] = b['show'][0]          # two rows of one symbol cannot overlap: the earlier one gives way
            r = link.get((a['id'], b['id']))
            if r and a['at'] and b['at'] and not blank(r.get('along_recon')):     # the route follows traced roads of the reconstruction (27 Nov 2026)
                if lines is None: lines = recon_lines(W, own_rc | set(shared_rc))
                b['via'] = along(lines, bf.ids(r['along_recon']), centre(a['at']), centre(b['at']), r['route_id']); b['via_basis'] = 'road'
            elif r and a['at'] and b['at']:
                b['via'] = way(r)                                                   # the record gives the route between the two rows
                if text(r.get('kind')) in ('voyage', 'sea', 'strait', 'river', 'lake'): b['via_basis'] = 'voyage'      # by sea: the force is drawn as a ship on it (29 Nov 2026); sea: a lane near the coast, checked against the land (30 Nov 2026)
                if text(r.get('kind')) in ('sea', 'land', 'strait', 'river', 'lake') or yes(r.get('crossing')): b['route_kind'] = 'crossing' if yes(r.get('crossing')) else text(r['kind'])   # for the sea-and-land check; strait, river, lake: SR-53 (4 Dec 2026)
                if text(r.get('kind')) == 'escape': b['leaving'] = True   # Follow lets a unit getting away go off the screen
                if yes(r.get('retreat')): b['retreat'] = True   # a retreat (R-2, 4 Dec 2026, Punic Wars): drawn dashed with an arrowhead, a box opens it
            elif ((a.get('virtual') and not b.get('shared')) or (a.get('shared') and not b.get('shared'))) and not blank(tr.get('start_route')) and b['at']:   # from the stand-in start, or from the last row it shares   # one route, or several in order ("RT01; RT02"); the points cap the last
                names = bf.ids(tr['start_route']); via = []
                for i, n in enumerate(names):
                    w = way(routes[n])
                    if i == len(names) - 1 and not blank(tr.get('start_route_points')): w = w[:int(tr['start_route_points'])]
                    via += w[1:] if via and w and w[0] == via[-1] else w
                b['via'] = via + [b['at'][0]]
            elif ori and a['at'] and b['at'] and centre(a['at']) != centre(b['at']):   # an orientation's force with no route on record: a straight line, walked
                b['via'] = [centre(a['at']), centre(b['at'])]; b['via_basis'] = 'straight'   # steadily over the days between the two rows (drawn dashed: inferred, low)
        placed[tr['unit_id']] = steps
        tracks.append({'id': tr['track_id'], 'unit': tr['unit_id'], 'label': text(tr.get('label')), 'echelon': text(tr.get('echelon')), 'parent': text(tr.get('part_of_track')),
                       'hide_after': True if yes(tr.get('hide_after_last_row')) else None, 'hold_until': when(tr.get('hold_until')), 'loose': True if yes(tr.get('loose')) else None,
                       'off_map': text(tr.get('off_map')), 'nudge': [float(v) for v in str(tr['nudge']).split(',')] if not blank(tr.get('nudge')) else None,
                       'end': track_end(tr), 'origin': track_origin(tr), 'trail_keep': trail_keep(tr, W), 'steps': steps,
                       'frame': text(tr.get('frame')),   # 12 Dec 2026: empty, the frame drawn with nothing inside (Tracks column frame, optional)
                       'intents': [intent(i, tr) for i in meant] or None})
    used = {s['id'] for t in tracks for s in t['steps']}

    sides = [{'id': s['side_id'], 'code': s['code'], 'name': s['name'], 'short': s['short'], 'colour': s['frame']} for s in W['Sides'] if s['war_id'] == war]
    side_ids = {s['id'] for s in sides}; assign = {}
    for a in W['Assignments']: assign.setdefault(a['unit_id'], []).append(a)
    def needed(pid):      # the units a playback draws, and the formations above them
        out = set(); todo = [text(r['unit_id']) for r in W['Tracks'] if r['playback_id'] == pid]
        while todo:
            i = todo.pop()
            if not i or i in out: continue
            out.add(i); todo += [text(x['parent_unit_id']) for x in assign.get(i, [])]
        return out
    drawn = needed(pb['playback_id']); theirs = set().union(*[needed(o['playback_id']) for o in W['Playbacks'] if o['playback_id'] != pb['playback_id']] or [set()])
    # a war can hold several playbacks: a unit only another playback draws stays out of this one, and so does a unit nobody draws that sits under one
    keep = {u['unit_id'] for u in W['Units'] if u['unit_id'] in drawn or u['unit_id'] not in theirs}; shrinking = True
    while shrinking:
        gone = {i for i in keep - drawn if any(text(x['parent_unit_id']) and text(x['parent_unit_id']) not in keep for x in assign.get(i, []))}
        keep -= gone; shrinking = bool(gone)
    ulist = []
    for u in W['Units']:
        if u['side_id'] not in side_ids or u['unit_id'] not in keep: continue
        br = str(u['branch']).lower(); ech = str(u['echelon']).lower()
        ulist.append({'id': u['unit_id'], 'name': u['unit_name'], 'label': u['map_label'], 'side': u['side_id'], 'nation': text(u.get('nation')), 'branch': BRANCH.get(br, br), 'echelon': ECHELON.get(ech, ech),
                      'sources': bf.ids(u['source_ids']), 'notes': text(u['notes']),
                      'assignments': [{'from': when(a['valid_from']), 'to': when(a['valid_to']), 'parent': text(a['parent_unit_id']), 'commander': text(a['commander']),
                                       'strength': text(a['strength / equipment']), 'sources': bf.ids(a['source_ids']), 'notes': text(a['notes'])} for a in assign.get(u['unit_id'], [])]})
    events = []; battles_of = bf.ids(pb.get('record_battles'))
    for e in W['Events']:
        if e['campaign_id'] != camp or str(e.get('timeline') or 'name').lower() == 'off': continue
        if battles_of and text(e['battle_id']) and text(e['battle_id']) not in battles_of: continue      # a campaign can hold several playbacks: each takes the events of its own battles
        ph_at = (phases and text(e.get('phase_from')) and [x['from'] for x in phases if x['id'] == text(e['phase_from'])] or [None])[0]   # the phase clock: an event comes at its phase
        events.append({'id': e['event_id'], 'start': when(e['time_earliest']), 'end': when(e['time_latest']), 'at': ph_at or when(e.get('playback_at')) or when(e['time_earliest']), 'name': e['name'],
                       'precision': text(e.get('date_precision')), 'season': text(e.get('season')),
                       'label': text(e.get('playback_label')), 'text': text(e.get('playback_text')) or e['summary'], 'quiet': True if str(e.get('timeline')).lower() == 'dot' else None,
                       'steps': [s for s in bf.ids(e['pos_ids']) if s in used], 'sources': bf.ids(e['source_ids']), 'battle': text(e['battle_id']),
                       'box_side': text(e.get('box_side'))})   # SR-59 (C-2, 5 Dec 2026; the Punic Wars): the side a phase's box is about, where its rows are of both sides
    events.sort(key=lambda e: e['at'])
    # summaries of a day or a week, shown when the playback stops at the end of one (Summaries sheet; optional)
    summaries = [{'kind': r['kind'], 'from': when(r['from']), 'to': when(r['to']), 'title': r['title'], 'text': r['text'], 'bridge': text(r.get('bridge')), 'sources': bf.ids(r.get('source_ids'))}
                 for r in W.get('Summaries', []) if r['playback_id'] == pb['playback_id'] and r['kind'] != 'view']   # a view (kind view) is not a summary: see views()
    summaries.sort(key=lambda x: (x['from'], x['kind']))
    labels = [{'text': l['text'], 'alt': text(l.get('other_name')), 'at': bf.ll(l['lat'], l['lon']), 'angle': num(l['angle']) if not blank(l.get('angle')) else None,
               'level': num(l['level']) if not blank(l.get('level')) else None, 'kind': l['kind'], 'show': text(l.get('show')), 'approximate': True if yes(l.get('approximate')) else None,
               'recon': text(l.get('recon')), 'place': text(l.get('place_id'))}
              for l in [l for l in W['Labels'] if l.get('playback_id') != name and text(l.get('recon')) in shared_rc and l['text'] not in (S.get('regional_labels_skip') or [])] + mine(W['Labels'])]   # a regional map's names come with it (27 Nov 2026); regional_labels_skip (10 Dec 2026, the Greene brief): names this page draws itself, as places
    maps = {}
    for m in mine(W['Maps']):
        mp = maps.setdefault(m['map_id'], {'id': m['map_id'], 'title': m['title'], 'short': text(m.get('short')), 'label': text(m.get('label')), 'credit': m['credit'], 'source': text(m.get('source_id')),
              'georeferenced': False if str(m.get('fitted_to_ground')).lower() == 'no' else None, 'size': [int(v) for v in str(m['size_px']).split(',')] if not blank(m.get('size_px')) else None,
              'from': when(m.get('from')), 'to': when(m.get('to')), 'fit': json.loads(m['fit']) if not blank(m.get('fit')) else None, 'scale_note': text(m.get('scale_note')), 'note': text(m.get('note')),
              'approx_m_per_px': float(m['approx_m_per_px']) if not blank(m.get('approx_m_per_px')) else None,
              'off_note': {'until': when(m['off_note_until']), 'text': m['off_note_text']} if not blank(m.get('off_note_until')) else None, 'iiif': None, 'images': []})
        if not blank(m.get('iiif_service')) and not mp['iiif']:   # the holding library serves the full scan as zoomable tiles
            mp['iiif'] = {'service': str(m['iiif_service']).rstrip('/'), 'width': int(m['iiif_width']), 'height': int(m['iiif_height']), 'tile': int(m['iiif_tile']),
                          'scale_factors': json.loads(m['iiif_scale_factors']), 'region': [int(v) for v in str(m['iiif_region']).split(',')], 'reduced': float(m['iiif_reduced'])}
        mp['images'].append({'file': m['file'], 'detail': True if yes(m.get('detail')) else None, 'reduced': float(m['iiif_reduced']) if not blank(m.get('iiif_reduced')) else None,
                             'corners': None if blank(m.get('tl_lat')) else [bf.ll(m[c + '_lat'], m[c + '_lon']) for c in ('tl', 'tr', 'br', 'bl')]})
    for m in mine(W['Maps']):   # a picture not to scale whose pixel for each place comes from a fit (the unstretched Faden sheet): place every step on it
        if blank(m.get('xy_from')) or maps[m['map_id']].get('lookup'): continue
        sheet_positions(maps[m['map_id']], json.load(open(os.path.join(ROOT, m['xy_from']))), tracks)
    presets = S.pop('preset', None)
    for sd, fl in (((S.get('orientation') or {}).get('flags') or {}).get('sides') or {}).items():   # 25 Dec 2026: an unknown name was drawn as the Stars and Stripes
        assert fl in FLAGS or str(fl).startswith('pennant-'), 'Playback settings: %s orientation.flags.sides %s: %r is no flag the player draws (%s, pennant-<colour>)' % (name, sd, fl, ', '.join(FLAGS))
    stepper = S.pop('stepper', None)   # the views' maps, cameras and clock words (12 Dec 2026): they go to the file's `views`, not its playback
    own = S.pop('sides', None) or {}                  # a playback's own names for the sides (sides.<code>.short, sides.<code>.name): a war's sides are shared by its playbacks
    for sd in sides: sd.update({k: v for k, v in (own.get(sd['code']) or {}).items() if k in ('short', 'name')})
    if 'rear' in S: S['rear']['at'] = bf.ll(S['rear'].pop('lat'), S['rear'].pop('lon'))
    S = in_order(S)
    bp = os.path.join(ROOT, 'data', 'base', name + '.json')   # an orientation without its own cut of today's ground draws the modern map only
    base = json.load(open(bp, encoding='utf-8')) if os.path.exists(bp) else {'credit': '', 'lines': [], 'areas': []}
    battle = {'id': pb['battle_file_id'], 'title': pb['title'], 'subtitle': text(pb.get('subtitle')),
              'record': {'workbook': os.path.splitext(os.path.basename(WORKBOOK))[0], 'campaign': camp, 'battles': bf.ids(pb.get('record_battles'))},
              'time': {'unit': pb['time_unit'], 'zero': when(pb['time_zero']), 'start': when(pb['time_start']), 'end': when(pb['time_end']),
                       'focus': [when(pb['focus_start']), when(pb['focus_end'])] if not blank(pb.get('focus_start')) else None,
                       'calendar': {'first': when(pb['calendar_first']), 'numbered': yes(pb['days_numbered']), 'days': num(pb.get('calendar_days')), 'note': text(pb.get('calendar_note')),
                                    'precision': text(pb.get('date_precision')), 'season': text(pb.get('season'))},   # how closely the playback's own date is known (30 Nov 2026): day, month, season, year
                       'phases': phases or None},
              'view': {'origin': bf.ll(pb['origin_lat'], pb['origin_lon']), 'extent': [float(pb[k]) for k in ('west', 'south', 'east', 'north')], 'presets': presets},
              'opening': {'label': text(pb.get('opening_label')), 'text': text(pb.get('opening_text'))}, 'playback': S,
              'sides': sides, 'nations': [{k: n[k] for k in ('name', 'short', 'code', 'colour', 'dark', 'paper')} for n in mine(W.get('Nations', []))],
              'units': ulist, 'tracks': tracks, 'events': events, 'labels': labels, 'maps': list(maps.values()), 'base': base}
    if summaries: battle['summaries'] = summaries
    vw = views(pb, W, stepper)
    if vw: battle['views'] = vw
    cl, pl = orientation(pb, W)
    if cl: battle['clashes'] = cl
    if pl: battle['places'] = pl
    lk = links(pb, W)
    if lk: battle['links'] = lk
    _bb = {x.get('id'): x for x in S.get('bases') or [] if x}
    under_rc = {_bb[x['region']].get('recon') for x in _bb.values() if x.get('region') in _bb and _bb[x['region']].get('recon')}   # a region under a field, whoever owns either (12 Dec 2026: on the Greene lead-up both maps are another page's, and the field's sea was drawn under the region's relief)
    rc = reconstructions(name, W, shared_rc, phases, under_rc)
    if rc: battle['reconstructions'] = rc
    if rc and (S.get('naval') or {}).get('offshore'): offshore(battle)                # the Punic Wars' build of 4 Dec 2026 (SR-53, R-1)
    elif not (S.get('naval') or {}).get('offshore'): afloat_everywhere(battle)        # every other war (Morgan, 12 Dec 2026: "this must apply to ALL battle maps")
    nm = place_names(battle, W, S)
    if nm: battle['names'] = nm
    alt = alternatives(name, W)
    if alt: battle['alternatives'] = alt
    catalogue = {s['source_id']: {'title': s['title'], 'author': text(s.get('author')), 'date': str(s['date']) if not blank(s.get('date')) else None, 'citation': text(s['citation']),
                                  'type': text(s['type']), 'url': text(s['url']), 'rights': text(s.get('rights'))} for s in W['Sources']}
    battle['sources'] = bf.used_sources(bf.clean(battle), catalogue, [base['source']] if base.get('source') in catalogue else [])
    resolve_camera(battle, W)   # 4 Dec 2026 (SR-54): the camera plan's moments and places
    resolve_marks(battle, W)   # 5 Dec 2026 (R-11): the daggers shown for a few seconds
    resolve_handoff(battle)   # 29 Nov 2026: the last symbols of the playback before, read from its battle file
    make_relief.attach(battle, name)   # 23 Dec 2026: the ready-made relief pictures, while they are up to date
    return reader_words.clean_battle(battle)   # D-615: no working note reaches a reader; the CSV files keep every word


VIEW_LINE_KINDS = ('line', 'heading', 'rule', 'group', 'plain')
VIEW_KEYS = ('base', 'fit', 'center', 'zoom', 'ease_seconds', 'clock', 'clock_note', 'seconds', 'tracks', 'clashes', 'places', 'flags', 'progress', 'hold_seconds', 'no_trails', 'still_at', 'fixed_routes', 'solid', 'steady', 'clash_at', 'clash_names', 'skip_names', 'name_at', 'beat_seconds', 'fade_routes', 'fade_seconds', 'end_fit', 'end_seconds', 'past_edge', 'move_routes', 'grow_seconds', 'ahead_seconds', 'name_leader', 'name_small', 'end_moves', 'label_side',
             'pace', 'space_seconds', 'run_on', 'run_on_seconds', 'fade_out_seconds', 'pane_events', 'word', 'dates',   # Fix 11 (15 Dec 2026): the campaign's legs as views, from the chapter
             'pace_seconds',   # Fix 23 (20 Dec 2026): the marches of all the page's views in this many seconds, at every screen size
             'read_first',   # 27 Dec 2026 (D-171): the map waits until the opening paragraph has been read
             'side_colours', 'plan_marks')   # 25 Dec 2026 (the Trenton chapter, D-475): two plans told apart by their sides' colours; a plan's number beside its force and the word on its arrow
FLAGS = ('union-1606', 'stars-stripes-1777', 'grand-union-1776')   # the flags the player can draw (oFlag), beside a plain pennant-<colour>


def views(pb, W, stepper, rows=None, lines=None):
    """A page in views (12 Dec 2026, the Greene lead-up; claude/greene-lead-up-session1-design.md in the Project): Next steps the
    reader from one view to the next, each with its own map, fixed camera, stretch of time and box. The views are the playback's Summaries
    rows of kind `view`, in the sheet's order (from, to, title, text, source_ids); the Nth is view N. Playback settings stepper.N.* give
    each its map and camera, its clock words and what it shows (docs/battle-file.md, views). The View lines sheet gives its box: one row a
    line, in `order`, with its `number` (blank: none), `kind` (line, heading, rule, group or plain), `text`, `tie` (the clash, event, position or
    plan its number stands beside; a group line names several clashes), `at` (when it becomes the current line, if not its tie's moment)
    and its sources. A playback with no view rows has no `views`, and its file is unchanged."""
    name = pb['playback_id']
    if rows is None: rows = [r for r in W.get('Summaries', []) if r['playback_id'] == name and r['kind'] == 'view']   # Fix 11: a chapter passes its own views (the page's legs) and lines
    cfg = stepper or {}
    if lines is None: lines = [r for r in W.get('View lines', []) if r.get('playback_id') == name]
    if not rows:
        assert not lines, 'View lines: %s has lines but no views (Summaries rows of kind view)' % name
        assert not cfg, 'Playback settings: %s sets stepper.* but has no views (Summaries rows of kind view)' % name
        return None
    out = []
    for i, r in enumerate(rows):
        n = i + 1; c = cfg.get(str(n)) if isinstance(cfg, dict) else (cfg[i] if i < len(cfg) else None)
        c = c or {}
        bad = [k for k in c if k not in VIEW_KEYS]
        assert not bad, 'Playback settings: stepper.%d.%s is not a view setting (%s)' % (n, bad[0], ', '.join(VIEW_KEYS))
        # 13 Dec 2026 (Fix 4; the Opus audit found no view option was format-checked): name_at is {area name: [lon, lat]} and skip_names a list, and each name is an area label of the war's Labels sheet
        sk = c.get('skip_names')
        assert sk is None or (isinstance(sk, list) and all(isinstance(x, str) for x in sk)), 'Playback settings: stepper.%d.skip_names is a list of area names, not %r' % (n, sk)
        na = c.get('name_at')
        if na is not None:
            areas = {x['text'] for x in W.get('Labels', []) if x.get('kind') == 'area'}
            assert isinstance(na, dict), 'Playback settings: stepper.%d.name_at is {area name: [lon, lat]}, not %r' % (n, na)
            for k, q in na.items():
                assert k in areas, 'Playback settings: stepper.%d.name_at names %r, which is no area label of the Labels sheet' % (n, k)
                assert isinstance(q, list) and len(q) == 2 and all(isinstance(z, (int, float)) for z in q) and -180 <= q[0] <= 180 and -90 <= q[1] <= 90, 'Playback settings: stepper.%d.name_at %r is [lon, lat] (lon first), not %r' % (n, k, q)
        # 13 Dec 2026 (Fix 5): the four new options' formats. A fade needs beats and a fixed line to fade; a slow end move needs its ground
        num_ok = lambda q: isinstance(q, (int, float)) and not isinstance(q, bool)
        for k in ('beat_seconds', 'fade_seconds', 'end_seconds'):
            assert c.get(k) is None or (num_ok(c[k]) and 0 < c[k] <= 30), 'Playback settings: stepper.%d.%s is a number of seconds above 0, not %r' % (n, k, c[k])
        fr = c.get('fade_routes')
        if fr is not None:
            assert isinstance(fr, list) and fr and all(isinstance(x, str) for x in fr), 'Playback settings: stepper.%d.fade_routes is a list of position ids, not %r' % (n, fr)
            assert c.get('beat_seconds'), 'Playback settings: stepper.%d.fade_routes needs beat_seconds (a line fades within its beat)' % n
            bad = [x for x in fr if x not in (c.get('fixed_routes') or []) and not any(x in (ch or []) for ch in (c.get('end_moves') or []))]   # a fixed line, or a route of end_moves (Fix 7b)
            assert not bad, 'Playback settings: stepper.%d.fade_routes names %s, which is not in its fixed_routes' % (n, bad[0])
        if c.get('fade_seconds') is not None:
            assert fr, 'Playback settings: stepper.%d.fade_seconds is set with no fade_routes' % n
            assert c['fade_seconds'] <= c['beat_seconds'], 'Playback settings: stepper.%d.fade_seconds is longer than its beat' % n
        ef = c.get('end_fit')
        if ef is not None:
            assert isinstance(ef, list) and len(ef) == 4 and all(num_ok(z) for z in ef) and -180 <= ef[0] < ef[2] <= 180 and -90 <= ef[1] < ef[3] <= 90, 'Playback settings: stepper.%d.end_fit is [west, south, east, north], not %r' % (n, ef)
        assert c.get('end_seconds') is None or ef is not None, 'Playback settings: stepper.%d.end_seconds is set with no end_fit' % n
        assert c.get('past_edge') in (None, True, False), 'Playback settings: stepper.%d.past_edge is true or false, not %r' % (n, c.get('past_edge'))
        # 13 Dec 2026 (Fix 7): the four new options' formats. A force moves along a route only in a still view in beats, and the route is a fixed line;
        # the grow time is for a view not in beats; the arrow ahead is for a steady view; a leader label names an area label of the war's Labels sheet
        mr = c.get('move_routes')
        if mr is not None:
            assert isinstance(mr, list) and mr and all(isinstance(x, str) for x in mr), 'Playback settings: stepper.%d.move_routes is a list of position ids, not %r' % (n, mr)
            assert c.get('beat_seconds') and c.get('still_at'), 'Playback settings: stepper.%d.move_routes needs beat_seconds and still_at (a force moves in its beat while the others stand still)' % n
            bad = [x for x in mr if x not in (c.get('fixed_routes') or [])]
            assert not bad, 'Playback settings: stepper.%d.move_routes names %s, which is not in its fixed_routes' % (n, bad[0])
            # audit of 13 Dec 2026: one move a force, never its first row, and each with a numbered line of the view tied to it
            pos = [x for x in W.get('Positions', []) if x.get('pos_id')]
            unit = {x['pos_id']: x.get('unit_id') for x in pos}
            us = [unit.get(x) for x in mr]
            assert len(set(us)) == len(us), 'Playback settings: stepper.%d.move_routes gives one force two moves' % n
            for x in mr:
                earlier = [y for y in pos[:[q['pos_id'] for q in pos].index(x)] if y.get('unit_id') == unit.get(x)] if x in unit else []
                assert earlier, 'Playback settings: stepper.%d.move_routes names %s, which is no position or is its force\'s first row (a move needs a row to set out from)' % (n, x)
                tied = [y for y in lines if int(y['view']) == n and not blank(y.get('number')) and ('route:' + x) in bf.ids(y.get('tie'))]
                assert tied, 'Playback settings: stepper.%d.move_routes names %s, but no numbered line of view %d ties route:%s' % (n, x, n, x)
        em = c.get('end_moves')
        if em is not None:
            # 14 Dec 2026 (Fix 7b; Morgan: "Show Gates HQ in the appropriate location prior to late November, and then show him move to Charlotte."):
            # each chain is a force's rows in their order, none its first, played after the numbered beats; one move a force in the view
            assert isinstance(em, list) and em and all(isinstance(ch, list) and ch and all(isinstance(x, str) for x in ch) for ch in em), 'Playback settings: stepper.%d.end_moves is a list of lists of position ids, not %r' % (n, em)
            assert c.get('beat_seconds') and c.get('still_at'), 'Playback settings: stepper.%d.end_moves needs beat_seconds and still_at (a force moves in a beat of its own while the others stand still)' % n
            pos = [x for x in W.get('Positions', []) if x.get('pos_id')]
            order = {}
            for x in sorted(pos, key=lambda r: (str(r.get('start_earliest') or ''), str(r.get('start_latest') or ''))): order.setdefault(x.get('unit_id'), []).append(x['pos_id'])   # a track's rows go by date
            unit = {x['pos_id']: x.get('unit_id') for x in pos}
            movers = [unit.get(x) for x in (c.get('move_routes') or [])]
            for ch in em:
                assert all(x in unit for x in ch), 'Playback settings: stepper.%d.end_moves names %s, which is no position' % (n, [x for x in ch if x not in unit][0])
                u = unit[ch[0]]; seq = order[u]
                assert all(unit[x] == u for x in ch), 'Playback settings: stepper.%d.end_moves mixes forces in one chain %s' % (n, ch)
                k0 = seq.index(ch[0])
                assert k0 > 0, 'Playback settings: stepper.%d.end_moves starts with %s, its force\'s first row (a move needs a row to set out from)' % (n, ch[0])
                assert seq[k0:k0 + len(ch)] == ch, 'Playback settings: stepper.%d.end_moves chain %s is not its force\'s rows in their order' % (n, ch)
                assert u not in movers, 'Playback settings: stepper.%d.end_moves moves %s, which move_routes already moves' % (n, u)
                movers.append(u)
        gs = c.get('grow_seconds')
        if gs is not None:
            assert num_ok(gs) and 0.2 <= gs <= 5, 'Playback settings: stepper.%d.grow_seconds is a number of seconds from 0.2 to 5, not %r' % (n, gs)
            assert not c.get('beat_seconds'), 'Playback settings: stepper.%d.grow_seconds is set with beat_seconds (the beat sets the grow time)' % n
        ah = c.get('ahead_seconds')
        if ah is not None:
            assert num_ok(ah) and 0 < ah <= 10, 'Playback settings: stepper.%d.ahead_seconds is a number of seconds above 0 and at most 10, not %r' % (n, ah)
            assert c.get('steady') and (c.get('seconds') or c.get('pace')), 'Playback settings: stepper.%d.ahead_seconds needs steady and seconds or pace (the arrow is that much of the one steady ride)' % n
            assert not c.get('beat_seconds'), 'Playback settings: stepper.%d.ahead_seconds is set with beat_seconds (a view in beats has no steady ride)' % n
        nl = c.get('name_leader')
        if nl is not None:
            areas = {x['text'] for x in W.get('Labels', []) if x.get('kind') == 'area'}
            assert isinstance(nl, dict) and nl, 'Playback settings: stepper.%d.name_leader is {area name: [label lon, lat, point lon, lat]}, not %r' % (n, nl)
            for k, q in nl.items():
                assert k in areas, 'Playback settings: stepper.%d.name_leader names %r, which is no area label of the Labels sheet' % (n, k)
                one = lambda q: isinstance(q, list) and len(q) == 4 and all(num_ok(z) for z in q) and all(-180 <= q[i] <= 180 and -90 <= q[i + 1] <= 90 for i in (0, 2))
                # Fix 8b (14 Dec 2026): a list of such places, 2 to 8, tried in order (the first clear one is used, else the last)
                assert one(q) or (isinstance(q, list) and 2 <= len(q) <= 8 and all(one(x) for x in q)), 'Playback settings: stepper.%d.name_leader %r is [label lon, lat, point lon, lat], or a list of 2 to 8 of those, not %r' % (n, k, q)
                assert k not in (c.get('name_at') or {}), 'Playback settings: stepper.%d sets %r in both name_at and name_leader' % (n, k)
                assert k not in (c.get('skip_names') or []), 'Playback settings: stepper.%d leaves %r off (skip_names) and names it with name_leader' % (n, k)
        # 23 Dec 2026 (MD and DE): name_small gives a name its place on small screens: `at` [lon, lat] (a tablet), `lead` places with a line (a phone)
        ns = c.get('name_small')
        if ns is not None:
            areas = {x['text'] for x in W.get('Labels', []) if x.get('kind') == 'area'}
            assert isinstance(ns, dict) and ns, 'Playback settings: stepper.%d.name_small is {area name: {"at": [lon, lat], "lead": [[label lon, lat, point lon, lat], ...]}}, not %r' % (n, ns)
            ll = lambda q, i: num_ok(q[i]) and num_ok(q[i + 1]) and -180 <= q[i] <= 180 and -90 <= q[i + 1] <= 90
            for k, q in ns.items():
                assert k in areas, 'Playback settings: stepper.%d.name_small names %r, which is no area label of the Labels sheet' % (n, k)
                assert isinstance(q, dict) and q and set(q) <= {'at', 'lead'}, 'Playback settings: stepper.%d.name_small %r is {"at": [lon, lat], "lead": [...]} (either or both), not %r' % (n, k, q)
                at, ld = q.get('at'), q.get('lead')
                assert at is None or (isinstance(at, list) and len(at) == 2 and ll(at, 0)), 'Playback settings: stepper.%d.name_small %r "at" is [lon, lat] (lon first), not %r' % (n, k, at)
                assert ld is None or (isinstance(ld, list) and 1 <= len(ld) <= 8 and all(isinstance(x, list) and len(x) == 4 and ll(x, 0) and ll(x, 2) for x in ld)), 'Playback settings: stepper.%d.name_small %r "lead" is a list of 1 to 8 of [label lon, lat, point lon, lat], not %r' % (n, k, ld)
                assert k not in (c.get('skip_names') or []), 'Playback settings: stepper.%d leaves %r off (skip_names) and names it with name_small' % (n, k)
                assert k not in (c.get('name_leader') or {}), 'Playback settings: stepper.%d sets %r in both name_leader and name_small' % (n, k)
        ls = c.get('label_side')
        if ls is not None:   # Fix 9 (15 Dec 2026): the side of its symbol a force's name is tried on first in this view
            tids = {text(x['track_id']) for x in W.get('Tracks', []) if x.get('playback_id') == name}
            assert isinstance(ls, dict) and ls, 'Playback settings: stepper.%d.label_side is {track id: "right", "left", "below" or "above"}, not %r' % (n, ls)
            for k, s in ls.items():
                assert k in tids, 'Playback settings: stepper.%d.label_side names %r, which is no track of the Tracks sheet for %s' % (n, k, name)
                side, off = (s[0], s[1:]) if isinstance(s, list) and s else (s, [])
                assert side in ('right', 'left', 'below', 'above'), 'Playback settings: stepper.%d.label_side %r is "right", "left", "below" or "above" (or that and an offset [side, dx, dy]), not %r' % (n, k, s)
                assert len(off) in (0, 2) and all(num_ok(z) and abs(z) <= 60 for z in off), 'Playback settings: stepper.%d.label_side %r: the offset is [dx, dy] in pixels, each within 60, not %r' % (n, k, off)
        # Fix 11 (15 Dec 2026; Morgan: "far too much delay between each movement", one box a leg that stays 3 s and fades): the new options' formats
        if c.get('pace') is not None:
            assert c['pace'] in (True, False), 'Playback settings: stepper.%d.pace is true or false, not %r' % (n, c['pace'])
            assert not c['pace'] or (c.get('steady') and not c.get('seconds')), 'Playback settings: stepper.%d.pace needs steady and no seconds (the ride is at the page\'s own speed)' % n
        ps = c.get('pace_seconds')
        if ps is not None:   # Fix 23 (20 Dec 2026; Morgan, SC-13: the chain in 10 minutes): one speed on the screen for the whole page, worked out from the map's size
            assert num_ok(ps) and 10 <= ps <= 600, 'Playback settings: stepper.%d.pace_seconds is a number of seconds from 10 to 600, not %r' % (n, ps)
            assert c.get('pace') is True and c.get('steady'), 'Playback settings: stepper.%d.pace_seconds needs pace and steady (it sets the speed of the one steady ride)' % n
            allc = [(cfg.get(str(j + 1)) if isinstance(cfg, dict) else (cfg[j] if j < len(cfg) else None)) or {} for j in range(len(rows))]
            others = {x.get('pace_seconds') for x in allc}
            assert len(others) == 1, 'Playback settings: pace_seconds is one number set on every view of %s (the page has one speed), not %s' % (name, sorted(others, key=str))
        sp = c.get('space_seconds')
        if sp is not None:
            assert num_ok(sp) and 0 < sp <= 10, 'Playback settings: stepper.%d.space_seconds is a number of seconds above 0 and at most 10, not %r' % (n, sp)
            assert c.get('steady'), 'Playback settings: stepper.%d.space_seconds needs steady (the numbers are spaced along the one steady ride)' % n
        assert c.get('run_on') in (None, True, False), 'Playback settings: stepper.%d.run_on is true or false, not %r' % (n, c.get('run_on'))
        for k in ('run_on_seconds', 'fade_out_seconds'):
            if c.get(k) is not None:
                assert num_ok(c[k]) and 0 <= c[k] <= 10, 'Playback settings: stepper.%d.%s is a number of seconds from 0 to 10, not %r' % (n, k, c[k])
                assert c.get('run_on'), 'Playback settings: stepper.%d.%s is set with no run_on' % (n, k)
        for k in ('side_colours', 'plan_marks'):   # 25 Dec 2026 (the Trenton chapter, D-475)
            assert c.get(k) in (None, True, False), 'Playback settings: stepper.%d.%s is true or false, not %r' % (n, k, c.get(k))
        assert c.get('read_first') in (None, True, False), 'Playback settings: stepper.%d.read_first is true or false, not %r' % (n, c.get('read_first'))
        if c.get('read_first'):   # 27 Dec 2026 (D-171): there must be an opening paragraph to read
            top = sorted([x for x in lines if int(x['view']) == n], key=lambda x: float(x['order']))[:1]
            assert top and text(top[0].get('kind')) == 'plain' and blank(top[0].get('number')), 'Playback settings: stepper.%d.read_first needs the view to open on an unnumbered line of kind plain' % n
        here = [x for x in lines if int(x['view']) == n and not blank(x.get('number'))]
        if c.get('side_colours'):   # a number takes its force's side: a line tied to a clash or a place has none
            rows_ = {x['pos_id'] for x in W.get('Positions', []) if x.get('pos_id')}
            for x in here:
                assert any(re.sub('^route:', '', q) in rows_ for q in bf.ids(x.get('tie'))), 'Playback settings: stepper.%d.side_colours: number %s is tied to no force (a position, a move or a plan), so it has no side' % (n, x['number'])
        if c.get('plan_marks'):
            plans = {x['pos_id'] for x in W.get('Positions', []) if x.get('pos_id') and not blank(x.get('intent'))}
            assert any(q in plans for x in here for q in bf.ids(x.get('tie'))), 'Playback settings: stepper.%d.plan_marks is set, but no numbered line of the view is tied to a plan or a hope' % n
        pe = c.get('pane_events')
        assert pe is None or pe is True or pe is False or (isinstance(pe, str) and pe.strip()), 'Playback settings: stepper.%d.pane_events is true or the heading of the list, not %r' % (n, pe)
        for k in ('word', 'dates'):
            assert c.get(k) is None or (isinstance(c[k], str) and c[k].strip()), 'Playback settings: stepper.%d.%s is words, not %r' % (n, k, c[k])
        v = {'n': n, 'title': r['title'], 'text': text(r.get('text')), 'from': when(r['from']), 'to': when(r['to']), 'sources': bf.ids(r.get('source_ids'))}
        for k in VIEW_KEYS:
            if k in c and c[k] is not None: v[k] = c[k]
        L = sorted([x for x in lines if int(x['view']) == n], key=lambda x: float(x['order']))
        v['lines'] = [{'order': num(x['order']), 'number': num(x['number']) if not blank(x.get('number')) else None, 'kind': text(x.get('kind')) or 'line',
                       'text': x['text'], 'tie': bf.ids(x.get('tie')), 'at': when(x.get('at')) if not blank(x.get('at')) else None,
                       'sources': bf.ids(x.get('source_ids'))} for x in L]
        out.append(v)
    for x in lines:
        assert 1 <= int(x['view']) <= len(rows), 'View lines: %s view %s: the playback has %d views' % (name, x['view'], len(rows))
    return out


def offshore(battle):
    """SR-53 (4 Dec 2026, R-1 of Morgan's map review; Morgan chose \"the exporter works it out\"): a naval unit is never drawn on land. Where a
    fleet's row places it on land (a port is a town's point, often a little inland), the step gets a `berth`: open water about
    playback.naval.berth_km off the nearest coast of the reconstruction's sea, as near the place as that allows (seamask.Sea.berth). The row's
    own place (`at`) is unchanged: the player draws the fleet at the berth with a thin line and a dot to it. A route that starts or ends at such
    a step starts or ends at the berth instead. Only where the playback asks (playback.naval.offshore: the preset punic-wars)."""
    import seamask
    N = battle['playback'].get('naval') or {}; off = float(N.get('berth_km') or 2) * 1000; reach = max(15000, 2 * off)   # a port or shore place lies within reach of the sea
    polys = [p for rc in battle.get('reconstructions', []) for p in seamask.sea_polys(rc.get('features', []))]
    if not polys: return
    sea = seamask.Sea(polys, battle['view']['origin'][1])
    naval = {u['id'] for u in battle['units'] if u.get('branch') == 'naval'}
    centre = lambda g: [sum(q[0] for q in g) / len(g), sum(q[1] for q in g) / len(g)]
    for tr in battle['tracks']:
        if tr['unit'] not in naval:
            # R-7 (4 Dec 2026; Morgan: "Keep the ship mark"): a land force whose own place is out at sea is aboard ship there (the army of 256
            # BCE on board for Ecnomus, Polybius 1.26.5). The step gets `aboard`; the player keeps the small ship under its frame and keeps it
            # over the water on a ring, as it does while the force sails. Once a later step puts it on land it is its frame alone.
            for s in tr['steps']:
                if s.get('at') and s.get('route_kind') in ('sea', 'strait') and sea.at_sea(centre(s['at'])): s['aboard'] = True   # reached by sea (not a mole, not a first row)
            continue
        for s in tr['steps']:
            if not s.get('at'): continue
            c = centre(s['at']); landed = s.get('route_kind') == 'land'
            if landed or sea.at_sea(c): continue      # a fleet's men marching on land are not given a berth: the check names the row (a ground track is wanted)
            if sea.to_coast(c, within=reach) >= reach: continue   # a place well inland is no port: the check names it
            b = sea.berth(c, off)
            if b: s['berth'] = b
        st = [s for s in tr['steps'] if s.get('at')]
        for a, c in zip(st, st[1:]):
            V = c.get('via')
            if not V or len(V) < 2 or c.get('route_kind') == 'land': continue   # a march on land starts and ends at the places themselves
            V = [list(p) for p in V]
            if a.get('berth'):
                if sea.metres(V[0], centre(a['at'])) < 100: V[0] = a['berth']
                else: V.insert(0, a['berth'])
            if c.get('berth'):
                if sea.metres(V[-1], centre(c['at'])) < 100: V[-1] = c['berth']
                else: V.append(c['berth'])
            c['via'] = V


def afloat_everywhere(battle):
    """SR-53 for every war (12 Dec 2026, Morgan's review of the Greene lead-up: "Naval units must either be in the ocean or a fresh body of
    water like a river or lake. To show a naval unit in a tightly contained space, have a line pointing to that location and the naval unit
    in the body of water"). It needs no setting: a battle with no ship is untouched, and the Punic Wars keep offshore() above.

    The water is what the battle's own map draws (seamask.water_of): a reconstruction's sea, lakes and rivers where it has them, else the
    battle's cut of today's ground. A ship is a naval unit at every step, and on an orientation a land force while it waits to sail
    (seamask.ship_steps: what the player draws with a ship mark).

    - A ship whose place is on the water stays there. One on a river's line stays there.
    - A ship whose place is on land (a port is a town's point; a harbour, a river mouth or a narrow bay is narrower than the traced coast
      can show) gets a `berth`: the nearest water wide enough to hold its symbol. "Wide enough" is half a symbol's width of water all
      round with the whole playback in view (12 px where its extent just fits a map pane of 1000 by 640 px; playback.naval.clear_km
      overrides), looked for within six times that, at least 15 km (playback.naval.reach_km). The player draws the ship there with a thin line and a dot to its place.
    - A ship at the end of a route of kind river or lake, or nearer a river's line than the sea, sits on the river's line (the nearest
      point of it), not beside it. A naval unit all of whose routes are by river or lake is a river flotilla: every step of it does.
    - A route by water that starts or ends at a berth starts or ends there, and the waypoints that lay nearer the port than the berth
      are dropped, so the ship does not sail back in to the port and out again.
    The row's own place (`at`) and ratings are unchanged."""
    import seamask
    ships, nav = seamask.ship_steps(battle)
    if not ships: return
    W, _ = seamask.water_of(battle)
    if not W: return
    N = battle['playback'].get('naval') or {}
    w, s_, e, n = battle['view']['extent']; width = (e - w) * 111320 * math.cos(math.radians((s_ + n) / 2)); height = (n - s_) * 111040
    clear = float(N['clear_km']) * 1000 if N.get('clear_km') else 12 * max(width / 1000, height / 640)   # 12 px (half a symbol) where the whole extent just fits a map pane of 1000 by 640 px (a 1440 by 900 window)
    reach = float(N['reach_km']) * 1000 if N.get('reach_km') else max(15000.0, 6 * clear)
    centre = lambda g: [sum(q[0] for q in g) / len(g), sum(q[1] for q in g) / len(g)]
    # where every ship stands, and when: a berth keeps a symbol's width from any other ship drawn at the same time (twice `clear`), so two
    # squadrons off one port are not set down on one another. On an orientation, where symbols that touch are set out on a ring (SR-39),
    # it also keeps clear (1.8 times `clear`) of every land force standing at the same time, so the ship is not drawn into the ring round
    # its own port (the French army and the French ships at Newport).
    ori = battle['playback'].get('style') == 'orientation'; shipped = {s['id'] for ss in ships.values() for s in ss}
    stands = [(tid, s['show'][0], s['show'][1], centre(s['at']), 2.0 * clear) for tid, ss in ships.items() for s in ss if s.get('show') and W.wet(centre(s['at']))]
    if ori: stands += [(tr['id'], s['show'][0], s['show'][1], centre(s['at']), 1.8 * clear) for tr in battle['tracks'] for s in tr['steps'] if s.get('at') and s.get('show') and s['id'] not in shipped]
    others = lambda tid, s: [(q, g) for (o, t0, t1, q, g) in stands if o != tid and s.get('show') and t0 <= s['show'][1] and t1 >= s['show'][0]]
    for tr in battle['tracks']:
        if tr['id'] not in ships: continue
        drawn = {s['id'] for s in ships[tr['id']]}; st = [s for s in tr['steps'] if s.get('at')]
        flotilla = tr['id'] in nav and seamask.river_craft(tr)   # every route by river or lake: the whole track sits on the rivers' lines
        for i, s in enumerate(st):
            if s['id'] not in drawn: continue
            c = centre(s['at'])
            if W.wet(c): continue
            river = flotilla or s.get('route_kind') in ('river', 'lake') or (i + 1 < len(st) and st[i + 1].get('route_kind') in ('river', 'lake'))
            ln = W.to_line(c, within=reach)
            if river:
                if ln and ln[0] <= 3000: s['berth'] = ln[1]   # on the river's own line, where the map traces it within 3 km; a river it does not trace is named by the check
                continue
            if ln and ln[0] <= 1500 and ln[0] < W.to_coast(c, within=reach): s['berth'] = ln[1]; continue   # a river port: the river is its water
            b = W.berth_room(c, clear, reach, avoid=others(tr['id'], s))
            if b: s['berth'] = b[0]
            elif ln: s['berth'] = ln[1]
            if b and s.get('show'): stands.append((tr['id'], s['show'][0], s['show'][1], b[0], 2.0 * clear))
        point = lambda s: s.get('berth') or centre(s['at'])
        for a, c in zip(st, st[1:]):
            if tr['id'] in nav and (flotilla or c.get('route_kind') in ('river', 'lake')):
                # By river or lake: the route follows the water's own line (SR-53). Where both ends stand on rivers that join, the whole way
                # is the rivers' line. Where one end is on a river and the recorded course crosses open water (a bay, a lake), the river
                # is followed from that end to its mouth and the recorded course is kept across the open water. What the map does not
                # trace stays as recorded.
                A, B = point(a), point(c); rec = [list(p) for p in (c.get('via') or [])]; V = None
                if W.on_river(A) and W.on_river(B): V = W.river_path(A, B)
                if not V and len(rec) > 2:
                    wet = [i for i in range(1, len(rec) - 1) if W.at_sea(rec[i])]
                    if wet:
                        head = W.river_to(A, rec[wet[0]]) if W.on_river(A) else None
                        tail = W.river_to(B, rec[wet[-1]]) if W.on_river(B) else None
                        if head or tail: V = (head or [A] + rec[1:wet[0]]) + rec[wet[0]:wet[-1] + 1] + (tail[::-1] if tail else rec[wet[-1] + 1:-1] + [B])
                    else:   # the recorded course runs outside the water this file traces (the head of Manila Bay): keep it as far as the river's mouth
                        mids = rec[1:-1]; head = W.river_to(A, B) if W.on_river(A) else None; tail = W.river_to(B, A) if W.on_river(B) else None
                        near = lambda q: min(range(len(mids)), key=lambda i: W.metres(mids[i], q))
                        stand_in = lambda i, q: W.metres(mids[i], q) <= 5000      # a recorded point that stood for the mouth itself gives way to it
                        if head and tail: V = head + tail[::-1]
                        elif tail: j = near(tail[-1]); V = [A] + mids[:j if stand_in(j, tail[-1]) else j + 1] + tail[::-1]
                        elif head: j = near(head[-1]); V = head + mids[j + 1 if stand_in(j, head[-1]) else j:] + [B]
                if not V and len(rec) > 1: V = [A] + rec[1:-1] + [B]
                if V: c['via'] = [[round(p[0], 5), round(p[1], 5)] for p in V]
                continue
            V = c.get('via')
            if not V or len(V) < 2 or c.get('route_kind') == 'land': continue
            if tr['id'] not in nav and c.get('via_basis') != 'voyage': continue   # a land force's march
            V = [list(p) for p in V]
            if a.get('berth'):
                pa = centre(a['at']); far = W.metres(a['berth'], pa)
                k = next((j for j, q in enumerate(V[:-1]) if W.metres(q, pa) > far and W.wet(q)), len(V) - 1)
                V = [a['berth']] + V[k:]
            if c.get('berth'):
                pc = centre(c['at']); far = W.metres(c['berth'], pc)
                k = next((j for j in range(len(V) - 1, 0, -1) if W.metres(V[j], pc) > far and W.wet(V[j])), 0)
                V = V[:k + 1] + [c['berth']]
            c['via'] = V


def place_names(battle, W, S):
    """The place-names index for this playback (30 Nov 2026, the Punic Wars): the Gazetteer and Name forms rows (Sources and notes) of the
    places its labels and control places name (column place_id). Each place: its modern name, country and how sure its identification is, and
    its ancient forms [name, language, kind, valid from, valid to]. The player shows Ancient, Modern or Both (playback.names.default)."""
    want = {l['place'] for l in battle.get('labels', []) if l.get('place')} | {p['place'] for p in battle.get('places', []) if p.get('place')}
    if not want: return None
    gz = {r['place_id']: r for r in W.get('Gazetteer', [])}; forms = {}
    for r in W.get('Name forms', []): forms.setdefault(r['place_id'], []).append(r)
    missing = sorted(want - set(gz))
    assert not missing, 'Gazetteer: no row for %s (named by a label or control place of this playback)' % ', '.join(missing)
    out = {}
    for pid in sorted(want):
        g = gz[pid]
        out[pid] = {'modern': text(g.get('modern_name')), 'country': text(g.get('modern_country')), 'ident': text(g.get('ident_status')), 'note': text(g.get('modern_note')),
                    'forms': [[f['name'], text(f.get('language')), text(f.get('kind')) or 'main', when(f.get('valid_from')), when(f.get('valid_to'))] for f in forms.get(pid, [])]}
    N = (S.get('names') or {}) if isinstance(S.get('names'), dict) else {}
    return {'default': N.get('default', 'both'), 'lead': N.get('lead', 'Latin'), 'places': out}


NAME_KINDS = {'city', 'town', 'port', 'fort', 'camp', 'gate', 'district', 'river', 'lake', 'island', 'archipelago', 'strait', 'sea', 'cape', 'mountain',
              'plain', 'pass', 'region', 'state', 'people', 'battle site'}
IDENT = {'certain', 'probable', 'disputed', 'unknown', 'area'}


def names_index_rules(W):
    """The names index itself (30 Nov 2026, Session 3 of the Punic Wars): the Gazetteer and Name forms sheets of Sources and notes,
    checked whole, whether or not a playback uses the place yet. Fails: a place with no source, or a source not on the Sources sheet; a
    certain identification with no identifying source (ident_source_ids); a battle site whose ident_status is neither disputed nor
    unknown with no source that places it (ident_source_ids); a place id twice; a kind or ident_status outside the lists; no point for a
    place that is not unknown; a name form for a place not in the Gazetteer, or with no source; a place with no modern name, or no
    ancient form of kind main, earlier or later; a form valid to before it is valid from. Warns: a disputed place no Hypotheses row argues."""
    fail, warn = [], []
    gz = W.get('Gazetteer', []); src = {r['source_id'] for r in W.get('Sources', [])}
    ids = lambda v: [s.strip() for s in str(v or '').replace(',', ';').split(';') if s.strip()]
    forms = {}
    for f in W.get('Name forms', []): forms.setdefault(f['place_id'], []).append(f)
    hyp = {}
    for h in W.get('Hypotheses', []):
        for pid in ids(h.get('rows')): hyp.setdefault(pid, []).append(h['hypothesis_id'])
    seen = set()
    for g in gz:
        pid = g['place_id']; st = text(g.get('ident_status')); kind = text(g.get('kind'))
        if pid in seen: fail.append('Names index: %s is in the Gazetteer twice' % pid)
        seen.add(pid)
        if kind not in NAME_KINDS: fail.append('Names index: %s has kind "%s" (one of: %s)' % (pid, kind, ', '.join(sorted(NAME_KINDS))))
        if st not in IDENT: fail.append('Names index: %s has ident_status "%s" (one of: %s)' % (pid, st, ', '.join(sorted(IDENT))))
        s = ids(g.get('source_ids')); isrc = ids(g.get('ident_source_ids'))
        if not s: fail.append('Names index: %s has no source (source_ids)' % pid)
        for x in s + isrc:
            if x not in src: fail.append('Names index: %s cites %s, which is not on the Sources sheet' % (pid, x))
        if st == 'certain' and not isrc: fail.append('Names index: %s is certain with no identifying source (ident_source_ids)' % pid)
        if kind == 'battle site' and st not in ('disputed', 'unknown') and not isrc:
            fail.append('Names index: battle site %s is %s, but no cited source places it (ident_source_ids): disputed or unknown, or cite the source' % (pid, st))
        if st != 'unknown' and (blank(g.get('lat')) or blank(g.get('lon'))): fail.append('Names index: %s has no point and is not unknown' % pid)
        if blank(g.get('modern_name')): fail.append('Names index: %s has no modern name (the Modern and Both settings would show nothing)' % pid)
        if not [f for f in forms.get(pid, []) if (text(f.get('kind')) or 'main') in ('main', 'earlier', 'later')]:
            fail.append('Names index: %s has no ancient form of kind main, earlier or later (Name forms)' % pid)
        if st == 'disputed' and not hyp.get(pid): warn.append('Names index: %s is disputed and no Hypotheses row lists it (rows)' % pid)
    for pid, fs in forms.items():
        if pid not in seen: fail.append('Names index: Name forms has %s, which is not in the Gazetteer' % pid)
        for f in fs:
            if not ids(f.get('source_ids')): fail.append('Names index: the form %s of %s has no source' % (f.get('name'), pid))
            a, b = when(f.get('valid_from')), when(f.get('valid_to'))
            if a and b and bf.stamp(b) < bf.stamp(a): fail.append('Names index: the form %s of %s is valid to %s, before it is valid from %s' % (f.get('name'), pid, b, a))
    return fail, warn


def alternatives(name, W):
    """Disputed ground (30 Nov 2026): Hypotheses rows of this playback (column alt_playback) that carry other readings: alt_kind (route or site),
    alt_side (a side code, or blank), alt_readings ('label: lat, lon; lat, lon @ lat, lon | label: lat, lon'; after @ the point where the map
    puts the reading's dagger), alt_from and alt_to (when they show; blank: all the time). The adopted reading is the track or clash itself; the
    map draws no line for the others, only a dagger, and the side pane lists them all (Morgan, 30 Nov 2026)."""
    out = []
    for h in W.get('Hypotheses', []):
        if text(h.get('alt_playback')) != name or blank(h.get('alt_readings')): continue
        rd = []
        for part in str(h['alt_readings']).split('|'):
            lab, _, pts = part.partition(':') if ':' in part else ('', '', part)
            pts, _, mark = pts.partition('@')   # "@ lat, lon": the point where the map puts its dagger (a route's pass, say); else its middle
            rd.append({'label': lab.strip() or None, 'at': points(pts) if pts.strip() else None, 'mark': points(mark)[0] if mark.strip() else None})
        ad = text(h.get('adopted_reading')); ad = text(h.get('reading_' + ad.lower())) or ad if ad and len(ad) == 1 else ad   # "a" names the reading_a column
        out.append({'id': h['hypothesis_id'], 'question': text(h.get('question')), 'kind': text(h.get('alt_kind')) or 'route', 'side': text(h.get('alt_side')),
                    'adopted': ad, 'from': when(h.get('alt_from')), 'to': when(h.get('alt_to')), 'readings': rd, 'sources': bf.ids(h.get('source_ids'))})
    return out


def pace(battle):
    """Warnings: places where a symbol would have to move implausibly fast between two rows. A wrong coordinate that is still on the map shows up here."""
    day = battle['time']['unit'] == 'day'; limit = 50000 if day else 250      # metres per day, or per minute
    stamp = bf.stamp
    def mid(pts): return [sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)]
    out = []
    for tr in battle['tracks']:
        st = [s for s in tr['steps'] if s.get('at')]
        for a, b in zip(st, st[1:]):
            pa, pc = mid(a['at']), mid(b['at']); d = math.hypot((pa[0] - pc[0]) * 111320 * math.cos(math.radians(pa[1])), (pa[1] - pc[1]) * 111040)
            gap = (stamp(b['show'][0]) - stamp(a['show'][1])).total_seconds() / (86400 if day else 60)
            gap = max(gap, 1 if day else 3)
            if d / gap > limit: out.append('%s: from row %s to row %s is %.1f km in %s' % (tr['id'], a['id'], b['id'], d / 1000, ('%g days' % gap) if day else ('%g minutes' % gap)))
    return out


def _seg_d(a, b, c, d):
    """Distance between segments ab and cd (0 where they cross)."""
    def cross(o, p, q): return (p[0] - o[0]) * (q[1] - o[1]) - (p[1] - o[1]) * (q[0] - o[0])
    if a != b and c != d:
        d1, d2, d3, d4 = cross(c, d, a), cross(c, d, b), cross(a, b, c), cross(a, b, d)
        if ((d1 > 0) != (d2 > 0)) and ((d3 > 0) != (d4 > 0)): return 0.0
    def pt(p, s, e):
        vx, vy = e[0] - s[0], e[1] - s[1]; L = vx * vx + vy * vy
        f = 0 if not L else max(0, min(1, ((p[0] - s[0]) * vx + (p[1] - s[1]) * vy) / L))
        return math.hypot(p[0] - s[0] - f * vx, p[1] - s[1] - f * vy)
    return min(pt(a, c, d), pt(b, c, d), pt(c, a, b), pt(d, a, b))


def _gd(g, h):
    """Distance between two positions (points or lines)."""
    G = list(zip(g, g[1:])) or [(g[0], g[0])]; H = list(zip(h, h[1:])) or [(h[0], h[0])]
    return min(_seg_d(a, b, c, d) for a, b in G for c, d in H)


def _lerp(a, b, f):
    n = max(len(a), len(b)); a = a + [a[-1]] * (n - len(a)); b = b + [b[-1]] * (n - len(b))
    return [(p[0] + (q[0] - p[0]) * f, p[1] + (q[1] - p[1]) * f) for p, q in zip(a, b)]


def contacts(battle, near=50):
    """Warnings: where a symbol of one side sits on, or passes over, a symbol of the other (within `near` metres), as the playback
    draws them minute by minute. Units that met in battle are close, but one side's symbol drawn over the other's means a unit has been
    overrun on the map without the data saying so: it should fall back, be shown taken, or leave the map. Battles followed by the clock only."""
    if battle['time']['unit'] != 'minute': return []
    stamp = bf.stamp
    zero = stamp(battle['time']['zero']); T = lambda s: (stamp(s) - zero).total_seconds() / 60
    lat0 = battle['view']['origin'][1]; kx = 111320 * math.cos(math.radians(lat0)); ky = 111040
    xy = lambda p: (p[0] * kx, p[1] * ky)
    rules = (battle.get('playback') or {}).get('rules') or {}; pace = rules.get('pace'); near_m = rules.get('near', 15)
    units = {u['id']: u for u in battle['units']}; tracks = []
    for tr in battle['tracks']:
        if tr.get('off_map'): continue
        u = units[tr['unit']]; p = (pace if isinstance(pace, (int, float)) else pace.get('cavalry' if u['branch'] == 'dragoons' else u['branch']) or pace.get('infantry')) if pace else 0
        ks = [{'id': s['id'], 't0': T(s['show'][0]), 't1': T(s['show'][1]), 'g': [xy(q) for q in s['at']] if s.get('at') else None, 'virtual': s.get('virtual'), 'via': bool(s.get('via')), 'march': s.get('march')} for s in tr['steps']]
        tracks.append({'id': tr['id'], 'side': u['side'], 'ks': ks, 'hide': tr.get('hide_after'), 'hold': T(tr['hold_until']) if tr.get('hold_until') else 0, 'pace': p or 0})
    def at(tr, t):
        ks = tr['ks']; n = len(ks)
        if t < ks[0]['t0']: return None
        for i, k in enumerate(ks):
            nx = ks[i + 1] if i + 1 < n else None; end = max(k['t1'], tr['hold']) if i == n - 1 else k['t1']
            if k['t0'] <= t <= end: return None if k['virtual'] else (k['g'], k['id'])
            if nx and end < t < nx['t0']:
                if not (k['g'] and nx['g']): return (k['g'], k['id']) if k['g'] else None
                ca, cb = [sum(c) / len(c) for c in zip(*k['g'])], [sum(c) / len(c) for c in zip(*nx['g'])]; d = math.hypot(ca[0] - cb[0], ca[1] - cb[1])
                if not nx['via'] and d < near_m: return (nx['g'], nx['id'])
                arr = nx['t0']
                if tr['pace'] and nx['march'] and not nx['via'] and end + max(3, d / tr['pace']) < arr:
                    arr = end + max(3, d / tr['pace'])
                    if t >= arr: return (nx['g'], nx['id'])
                return (_lerp(k['g'], nx['g'], (t - end) / (arr - end)), k['id'] + '>' + nx['id'])
        if tr['hide']: return None
        return (ks[-1]['g'], ks[-1]['id']) if ks[-1]['g'] else None
    t0, t1 = T(battle['time']['start']), T(battle['time']['end']); hits = {}
    t = t0
    while t <= t1:
        here = [(tr, at(tr, t)) for tr in tracks]; here = [(tr, a) for tr, a in here if a and a[0]]
        for i, (a, pa) in enumerate(here):
            for b, pb in here[i + 1:]:
                if a['side'] == b['side']: continue
                d = _gd(pa[0], pb[0])
                if d < near: hits.setdefault((a['id'], b['id']), []).append((t, pa[1], pb[1], d))
        t += 1
    out = []
    clock = lambda m: '%d:%02d' % (int(m // 60) % 24, int(m % 60))
    for (a, b), ts in sorted(hits.items(), key=lambda kv: kv[1][0][0]):
        runs = [[ts[0]]]
        for x in ts[1:]:
            if x[0] - runs[-1][-1][0] > 1: runs.append([x])
            else: runs[-1].append(x)
        for r in runs:
            d = min(x[3] for x in r)
            out.append('%s and %s %s %s to %s (rows %s / %s)' % (a, b, 'drawn crossing' if d < 5 else 'within %d m' % max(5, round(d)), clock(r[0][0]), clock(r[-1][0]), r[0][1], r[0][2]))
    return out


CHAPTER_STATUS = ('not yet tested', 'on track', 'at risk', 'met', 'failed')


def chapters(W, write=True):
    """The chapter previews (10 Dec 2026, the Greene preview; docs/chapter-file.md): for each row of Chapters, chapters/<id>.json,
    which a page reads only when it is opened with ?chapter=<id> (app/player.js, WM.applyChapter). Its pages in order (those built), and for
    each: its Next and Back within the chapter (the last back to the chapter's start page), how it is shown (Chapter display), its gates
    (Chapter gates with Objective status and Chapter plans), its opening boxes (Chapter boxes) and the sources they cite. No battle file
    changes. Returns [(chapter id, problems)]: a status, a plan or a box line with no source; an id it names that is not there."""
    out = []
    pbs = {r['playback_id']: r for r in W.get('Playbacks', [])}
    sides = {r['side_id']: r for r in W.get('Sides', [])}
    srcs = {r['source_id']: r for r in W.get('Sources', [])}
    objs = {r['objective_id']: r for r in W.get('Objectives', [])}
    def ids(v): return [x.strip() for x in str(v or '').replace(',', ';').split(';') if x.strip()]
    def val(v):
        t = str(v).strip()
        if t[:1] in '[{':
            return json.loads(t)
        if t.lower() in ('true', 'yes'): return True
        if t.lower() in ('false', 'no'): return False
        return t
    for ch in W.get('Chapters', []):
        cid = ch['chapter_id']; bad = []; used = set()
        built = [p for p in ids(ch['order']) if p in pbs and os.path.exists(os.path.join(ROOT, 'playbacks', p, 'battle.json'))]
        def battle_of(p): return json.load(open(os.path.join(ROOT, 'playbacks', p, 'battle.json'), encoding='utf-8'))
        def link(kind, p, at=None):
            b = battle_of(p); x = {'kind': kind, 'playback': p, 'title': b['title'], 'label': pbs[p].get('title') or b['title'],
                                   'from': b['time']['start'], 'to': b['time']['end'], 'unit': b['time']['unit']}
            if at: x['at'] = at
            return x
        def sd(side_id, mine=None):
            s = sides.get(side_id)
            if not s: bad.append('side %s is not on Sides' % side_id); return side_id, side_id
            # Fix 20 (19 Dec 2026; Morgan: "Don't write 'Hessian and British', just write 'British'"): a gate's scorecard and plans name a side as the page does
            # (the page's own sides.<code>.short, as its key, legend and pane do), not as the war's default Sides row, which Trenton alone still uses
            m = (mine or {}).get(side_id) or {}
            return s.get('code') or side_id, m.get('short') or s.get('short') or s.get('name')
        entries = []; STEP = {}
        for i, p in enumerate(built):
            b = battle_of(p); e = {'page': p, 'file': b['id']}
            pside = {x['id']: x for x in b.get('sides') or []}   # the page's own side names (Fix 20)
            L = []; VC = {}
            if i: L.append(link('previous', built[i - 1], at=battle_of(built[i - 1])['time']['end']))
            if i + 1 < len(built): L.append(link('next', built[i + 1]))
            else: L.append({'kind': 'next', 'course': cid, 'url': '../../chapters/%s/' % cid, 'label': 'Back to the start of the chapter', 'title': ch['title']})
            for r in W.get('Chapter display', []):
                if r['chapter_id'] != cid or r['playback_id'] != p: continue
                s, v = r['setting'], val(r['value'])
                if s == 'opens_at': e['opens_at'] = when(v)
                elif s == 'clashes.from': e.setdefault('clashes', {})['from'] = str(v)
                elif s == 'clashes.result':
                    have = {c['id'] for c in b.get('clashes', [])}
                    for c in v:
                        if c not in have: bad.append('%s: clashes.result names %s, not a clash of the page' % (p, c))
                    e.setdefault('clashes', {})['result'] = v
                elif s == 'battle_links':
                    for q in v:
                        if q in pbs and os.path.exists(os.path.join(ROOT, 'playbacks', q, 'battle.json')): x = link('battle', q); x['full'] = True; L.append(x)
                        else: bad.append('%s: battle_links names %s, which is not built' % (p, q))
                elif s in ('views.from', 'views.all', 'views.each', 'views.opening', 'views.approach', 'views.deploy', 'views.close', 'views.pace'): VC[s[6:]] = v   # Fix 11: the page in views from the chapter (chapter_views); Fix 14: or a battle with a box of key events (chapter_event_view)
                elif s == 'step': STEP[p] = str(v)   # 25 Dec 2026 (D-475): one bar of steps across the chapter's pages: "views", or the page's title as one step
                elif s == 'regional':   # 25 Dec 2026 (D-475): the regional map under a battle, from the chapter only; read from the page that has it
                    try: e['regional'] = chapter_regional(p, b, v, built, battle_of)
                    except AssertionError as x: bad.append('%s: regional: %s' % (p, x))
                elif s == 'playback.symbols.marks':   # Fix 13 (16 Dec 2026): how units of a standard page are marked from the chapter ({unit id: {branch, echelon}})
                    us = {u['id'] for u in b['units']}
                    for u, m in (v.items() if isinstance(v, dict) else [('(the value)', None)]):
                        if not isinstance(m, dict) or set(m) - {'branch', 'echelon'}: bad.append('%s: symbols.marks: %s wants branch and echelon' % (p, u)); continue
                        if u not in us: bad.append('%s: symbols.marks names %s, not a unit of the page' % (p, u))
                        if m.get('branch', 'infantry') not in bf.BRANCHES: bad.append('%s: symbols.marks %s: unknown branch %r' % (p, u, m['branch']))
                        if m.get('echelon', 'army') not in bf.ECHELONS: bad.append('%s: symbols.marks %s: unknown echelon %r' % (p, u, m['echelon']))
                    e.setdefault('playback', {}).setdefault('symbols', {})['marks'] = v
                elif s == 'playback.symbols.split':   # Fix 18 (16 Dec 2026): one track under two commanders, shown as two symbols from the chapter ({track id: {until, id, label, echelon}})
                    ts = {t['id']: [q['id'] for q in t['steps']] for t in b['tracks']}
                    for k, m in (v.items() if isinstance(v, dict) else [('(the value)', None)]):
                        if not isinstance(m, dict) or not {'until', 'id', 'label'} <= set(m) <= {'until', 'id', 'label', 'echelon'}: bad.append('%s: symbols.split: %s wants until, id, label and an echelon' % (p, k)); continue
                        if k not in ts: bad.append('%s: symbols.split names %s, not a track of the page' % (p, k)); continue
                        if m['until'] not in ts[k][:-1]: bad.append('%s: symbols.split %s: until %r is not a row of the track before its last' % (p, k, m['until']))
                        if m['id'] in ts: bad.append('%s: symbols.split %s: %s is already a track of the page' % (p, k, m['id']))
                        if m.get('echelon', 'army') not in bf.ECHELONS: bad.append('%s: symbols.split %s: unknown echelon %r' % (p, k, m['echelon']))
                    e.setdefault('playback', {}).setdefault('symbols', {})['split'] = v
                elif s.startswith('playback.'):
                    d = e.setdefault('playback', {}); ks = s.split('.')[1:]
                    for k in ks[:-1]: d = d.setdefault(k, {})
                    d[ks[-1]] = v
            e['links'] = L
            used.update(x for x in re.findall(r'"(S\d+)"', json.dumps(b.get('playback') or {})) if x not in (b.get('sources') or {}))   # a source only the page's settings cite (Guilford's routes after the battle) has no record in its battle file (Fix 21)
            if VC.get('from') == 'events':   # Fix 14 (16 Dec 2026): a battle on its own clock, with a wide opening and a box of its key events
                try:
                    e['event_view'] = chapter_event_view(p, b, VC, [r for r in W.get('Chapter view lines', []) if r['chapter_id'] == cid and r['playback_id'] == p], battle_of)
                    used.update(x for q in e['event_view']['lines'] + e['event_view']['opening']['forces'] + e['event_view']['opening']['posts'] for x in q['sources'])
                except AssertionError as x: bad.append('%s: views: %s' % (p, x)); e.pop('event_view', None)
            elif VC or any(r['chapter_id'] == cid and r['playback_id'] == p for r in W.get('Chapter view lines', [])):
                try: e['views'] = chapter_views(p, b, W, VC, [r for r in W.get('Chapter view lines', []) if r['chapter_id'] == cid and r['playback_id'] == p])
                except AssertionError as x: bad.append('%s: views: %s' % (p, x)); e.pop('views', None)
            if e.get('views') and any(x.get('full') for x in L):   # 27 Dec 2026 (D-171): a page in views shows a full battle's link at the end of its opening paragraph, and nowhere else
                top = (e['views'][0].get('lines') or [{}])[0]
                if top.get('kind') != 'plain' or top.get('number') is not None: bad.append('%s: battle_links: a page in views needs an opening paragraph to carry the link (the first line of its first view, kind plain, no number)' % p)
            G = []
            off = set()   # Fix 12 (15 Dec 2026, Morgan: "Remove the Gate 0 - 31 Dec 1780 view"): Chapter display gates.off, a JSON list of gate ids this page leaves out of the chapter file; the rows stay in the sheets
            for r in W.get('Chapter display', []):
                if r['chapter_id'] == cid and r['playback_id'] == p and r['setting'] == 'gates.off':
                    off = set(val(r['value']))
                    for gid in sorted(off):
                        if not any(g['gate_id'] == gid and g['chapter_id'] == cid and g['playback_id'] == p for g in W.get('Chapter gates', [])):
                            bad.append('%s: gates.off names %s, which is not a gate of the page' % (p, gid))
            for g in W.get('Chapter gates', []):
                if g['chapter_id'] != cid or g['playback_id'] != p: continue
                if g['gate_id'] in off: continue
                x = {'id': g['gate_id'], 'at': when(g['at'])}
                for k in ('eyebrow', 'title', 'text', 'verdict', 'verdict_why', 'plans_title', 'bridge'):
                    if not blank(g.get(k)): x[k] = g[k]
                if not blank(g.get('verdict')):
                    x['verdict_sources'] = ids(g.get('verdict_source_ids')); used.update(x['verdict_sources'])
                    if not x['verdict_sources']: bad.append('gate %s: the verdict has no source' % g['gate_id'])
                sc = []
                for st in W.get('Objective status', []):
                    if st['gate_id'] != g['gate_id']: continue
                    o = objs.get(st['objective_id'])
                    if not o: bad.append('%s: objective %s is not on Objectives' % (st['status_id'], st['objective_id'])); continue
                    code, name = sd(o['side_id'], pside); S = ids(st.get('source_ids')); used.update(S)
                    if not S: bad.append('%s: a status with no source' % st['status_id'])
                    if st['status'] not in CHAPTER_STATUS: bad.append('%s: status %r' % (st['status_id'], st['status']))
                    sc.append({'side': code, 'side_name': name, 'objective': o['text'], 'status': st['status'], 'why': st['why'], 'sources': S})
                if sc: x['scorecard'] = sc
                pl = []
                for r in W.get('Chapter plans', []):
                    if r['gate_id'] != g['gate_id']: continue
                    code, name = sd(r['side_id'], pside); S = ids(r.get('source_ids')); used.update(S)
                    if not S: bad.append('%s: a plan with no source' % r['plan_id'])
                    if r['kind'] in ('plan', 'hope') and blank(r.get('basis')): bad.append('%s: a %s names no letter or order (basis)' % (r['plan_id'], r['kind']))
                    pl.append({'side': code, 'side_name': name, 'kind': r['kind'], 'text': r['text'], 'basis': r.get('basis') or '', 'sources': S})
                if pl: x['plans'] = pl
                G.append(x)
            if G: e['gates'] = G
            OB = []
            for r in W.get('Chapter boxes', []):
                if r['chapter_id'] != cid or r['playback_id'] != p: continue
                S = ids(r.get('source_ids')); used.update(S)
                OB.append({'order': r['order'], 'title': r['title'], 'text': r['text'], 'sources': S})
            if OB: e['opening_boxes'] = OB
            if ch.get('noindex') is not None and not yes(ch.get('noindex')): e['noindex'] = False
            entries.append(e)
        steps = []
        if STEP:   # every page has its step, or none has
            for e in entries:
                V = e.get('views') or battle_of(e['page']).get('views') or []; w = STEP.get(e['page'])
                if w is None: bad.append('%s: no step, but %s has one: the bar counts every page of the chapter' % (e['page'], ', '.join(sorted(STEP))))
                elif w == 'views' and not V: bad.append('%s: step is "views", but the page has none: give the step a title' % e['page'])
                elif w != 'views' and V: bad.append('%s: step is %r, but the page is in views: "views" counts each of them' % (e['page'], w))
                for k in (range(1, len(V) + 1) if V else [0]): steps.append(dict({'n': len(steps) + 1, 'page': e['page']}, **({'view': k, 'title': V[k - 1]['title']} if k else {'title': w or ''})))
        for s in sorted(used):
            if s not in srcs: bad.append('source %s is not on Sources' % s)
        doc = {'format': 'warmapper-chapter/1', 'id': cid, 'title': ch['title'], 'course': ch.get('course_id') or '', 'noindex': yes(ch.get('noindex')),
               'order': built, **({'steps': steps} if steps else {}), 'playbacks': entries,
               'sources': {s: {k: text(srcs[s][k]) for k in ('author', 'title', 'date', 'citation', 'url') if not blank(srcs[s].get(k))} for s in sorted(used) if s in srcs}}   # date, citation, url: for "Sources for this page" under the i button (Fix 21, 19 Dec 2026)
        doc = reader_words.clean_battle(doc)   # D-615, as the battle files
        if write:
            os.makedirs(os.path.join(ROOT, 'chapters'), exist_ok=True)
            p = os.path.join(ROOT, 'chapters', cid + '.json'); txt = json.dumps(doc, ensure_ascii=False, indent=1) + '\n'
            if not os.path.exists(p) or open(p, encoding='utf-8').read() != txt: open(p, 'w', encoding='utf-8').write(txt)
        out.append((cid, bad, doc))
    return out


SHORT_MONTHS = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']


def span_words(a, b):
    """'17 to 25 Jan', '25 Jan to 1 Feb': a stretch of days in the words of the lead-up's boxes (Fix 11)."""
    ya, ma, da = (int(x) for x in str(a)[:10].split('-')); yb, mb, db = (int(x) for x in str(b)[:10].split('-'))
    if (ya, ma) == (yb, mb): return '%d to %d %s' % (da, db, SHORT_MONTHS[ma - 1]) if da != db else '%d %s' % (da, SHORT_MONTHS[ma - 1])
    return '%d %s to %d %s' % (da, SHORT_MONTHS[ma - 1], db, SHORT_MONTHS[mb - 1])


def chapter_regional(p, b, v, built, battle_of):
    """A battle's regional map, handed to it by the chapter (25 Dec 2026, the Trenton chapter, D-475; Morgan: "New Jersey map only from the chapter").
    Until now a regional map lay in the battle's own file (bases[].region, SR-36), so a reader who opened the battle alone could zoom out to it too.
    Chapter display `regional`: {page, base, under, zooms?, skip?}: the base `base` of another page of the chapter goes under this page's base `under`.
    Only these words go into the chapter file; the player reads the map from that page's battle file (WM.addRegional)."""
    assert isinstance(v, dict) and {'page', 'base', 'under'} <= set(v) <= {'page', 'base', 'under', 'zooms', 'skip'}, 'it is {page, base, under, zooms, skip}, the last two if wanted, not %r' % (v,)
    assert v['page'] in built and v['page'] != p, '%r is not another built page of the chapter' % v['page']
    o = battle_of(v['page']); by = lambda d: {x['id']: x for x in d['playback'].get('bases') or []}
    m = by(o).get(v['base']); u = by(b).get(v['under']); rc = {r['id'] for r in o.get('reconstructions') or []}
    assert m and m.get('recon') in rc and (m.get('terrain') or {}).get('extent'), '%s has no base %r with a reconstructed map and its terrain' % (v['page'], v['base'])
    assert u and u.get('recon'), 'the page has no base %r with a reconstructed map to lay it under' % v['under']
    assert not u.get('region'), 'base %r has a region of its own already (%s)' % (v['under'], u['region'])
    assert m['recon'] not in {r['id'] for r in b.get('reconstructions') or []}, 'the page has the map %s in its own file already' % m['recon']
    z = v.get('zooms'); assert z is None or (isinstance(z, list) and len(z) == 2 and all(isinstance(q, (int, float)) and not isinstance(q, bool) for q in z) and z[0] < z[1]), 'zooms is [from, to], not %r' % (z,)
    names = {l['text'] for l in o.get('labels') or [] if l.get('recon') == m['recon']}
    for q in v.get('skip') or []: assert q in names, 'skip names %r, which is no name of the map %s' % (q, m['recon'])
    return v


def chapter_views(p, battle, W, VC, lines):
    """A page shown in views from a chapter only (Fix 11, 15 Dec 2026; Morgan: "Instead of having individual info boxes, build a draft view that
    is similar to this map [the lead-up]: major events are identified by #s and an info box on the left hand side describes the events briefly").
    Chapter display rows: views.from (legs: one view for each of the page's Summaries rows of kind leg, in their order, with its title, text,
    dates and sources), views.all (view settings for every view, as stepper.N.* takes them) and views.each (a list, one object a view, which wins
    over views.all). The Chapter view lines sheet gives each view's box, as View lines does. The page's own battle file is not changed: the
    views go into the chapter file, and the page reads them only when it is opened from the chapter (WM.applyChapter)."""
    assert VC.get('from') == 'legs', 'Chapter display: views.from is "legs" (a page in views) or "events" (a battle with a box of key events), not %r' % VC.get('from')
    for k in ('opening', 'approach', 'deploy', 'close', 'pace'): assert k not in VC, 'Chapter display: views.%s is for views.from events' % k
    rows = [r for r in W.get('Summaries', []) if r['playback_id'] == p and r['kind'] == 'leg']
    assert rows, 'Chapter display: views.from is legs, but %s has no Summaries rows of kind leg' % p
    each = VC.get('each') or []; base = VC.get('all') or {}
    assert isinstance(base, dict), 'Chapter display: views.all is an object of view settings, not %r' % base
    assert isinstance(each, list) and len(each) <= len(rows) and all(isinstance(x, dict) for x in each), 'Chapter display: views.each is a list of at most %d objects, one a view' % len(rows)
    cfg = {}
    for i, r in enumerate(rows):
        c = dict(base); c.update(each[i] if i < len(each) else {}); c.setdefault('dates', span_words(when(r['from']), when(r['to']))); cfg[str(i + 1)] = c
    out = views({'playback_id': p}, W, cfg, rows=rows, lines=lines)
    probs = bf.views_problems(dict(battle, views=out))
    assert not probs, '; '.join(probs[:6])
    return out


def chapter_event_view(p, b, VC, lines, battle_of):
    """A battle opened from a chapter with one box of its key events (Fix 14, 16 Dec 2026; Morgan: "Start the battle of Cowpens zoomed out like the
    previous map, with the other units on the map. Then zoom in quickly to Cowpens and begin the sequence." "Build info box on left hand side with
    key events."). The battle keeps its own clock, time bar and pane; nothing is placed here: every force, post and number stands at a row another
    page or this one already has. Chapter display rows:
      views.from      events
      views.all       {hold_seconds, zoom_seconds, move_seconds}: how long the wide opening stands, the zoom's one eased move, and a later camera move;
                      and, each off unless true (Fix 19): glide, edge, tight (docs/chapter-file.md)
      views.each      [{from, fit}]: the ground the camera shows from each moment; it moves only there, and the clock waits while it does
      views.opening   {fit, forces: [{page, track, row, label, field?, echelon?}], posts: [{page, place, flag?}]}: the window, and what stands in it. field: a
                      force of this battle, whose mark gives way to its own units; echelon: the size mark here, where the other page's differs. A force whose row ends before the battle's day must carry that
                      row's last date in its label
      views.approach  {track, row, with?, from, to, seconds, wait_seconds?, deploy_until?, deploy_seconds?}: the track (and those with it) is not
                      drawn before `from`; there the clock steps to `to`, and it comes on where its rows put it, its road drawn behind it; it covers
                      the rest of its way to `row` in `seconds`, waits there wait_seconds, and to deploy_until opens into its line in deploy_seconds
                      without the stop each unit's coming out of the column makes
      views.deploy    [{track, row, with?, from, until}] (Fix 19): the column `track` opens into line in one eased move, from its row `row`
      views.close     {track, with, minutes} (Fix 19): units whose rows are over slide into the column `track`, each in one eased move
      views.pace      [{from, rate}] (Fix 19): the clock's minutes a second from each moment
    Chapter view lines (view 1): the box, one row a key event, tied to the event and to the position row its number stands beside."""
    num_ok = lambda q: isinstance(q, (int, float)) and not isinstance(q, bool)
    fit_ok = lambda f: isinstance(f, list) and len(f) == 4 and all(num_ok(z) for z in f) and -180 <= f[0] < f[2] <= 180 and -90 <= f[1] < f[3] <= 90
    T = b['time']; day = T['start'][:10]
    assert T['unit'] == 'minute' and not b.get('views') and not T.get('phases'), 'views.from events is for a battle on a minute clock'
    A = VC.get('all') or {}; flags = ('glide', 'edge', 'tight'); bad = [k for k in A if k not in ('hold_seconds', 'zoom_seconds', 'move_seconds') + flags]
    assert not bad, 'views.all: %s is not a setting of a box of key events' % bad[0]
    for k, v in A.items():
        if k in flags: assert v is True, 'views.all: %s is true, or left out, not %r' % (k, v)
        else: assert num_ok(v) and 0 < v <= 30, 'views.all: %s is a number of seconds above 0, not %r' % (k, v)
    E = VC.get('each') or []
    assert isinstance(E, list) and E and all(isinstance(x, dict) and set(x) == {'from', 'fit'} and fit_ok(x['fit']) for x in E), 'views.each is a list of {from, fit: [west, south, east, north]}'
    at = [when(x['from']) for x in E]
    assert at == sorted(set(at)) and at[0] == T['start'] and at[-1] < T['end'], 'views.each: the first stretch starts with the battle (%s), and each after the one before' % T['start']
    out = {'title': b['title'], 'hold_seconds': A.get('hold_seconds', 2), 'zoom_seconds': A.get('zoom_seconds', 3), 'move_seconds': A.get('move_seconds', 2.5),
           'cameras': [{'from': a, 'fit': x['fit']} for a, x in zip(at, E)]}
    out.update({k: True for k in flags if k in A})
    # the opening: each force at its row, each post as its page holds it on the battle's day
    O = VC.get('opening'); assert isinstance(O, dict) and fit_ok(O.get('fit')) and O.get('forces') and set(O) <= {'fit', 'forces', 'posts'}, 'views.opening is {fit, forces, posts}'
    codes = {s['id']: s['code'] for s in b['sides']}; pages = {}; F = []
    def page(q):
        if q not in pages:
            assert os.path.exists(os.path.join(ROOT, 'playbacks', q, 'battle.json')), 'views.opening names %s, which is not built' % q
            pages[q] = battle_of(q)
        return pages[q]
    for x in O['forces']:
        assert {'page', 'track', 'row', 'label'} <= set(x) <= {'page', 'track', 'row', 'label', 'field', 'echelon'}, 'views.opening: a force is {page, track, row, label, field, echelon}, not %r' % x
        assert x.get('echelon', 'army') in bf.ECHELONS, 'views.opening: %s: unknown echelon %r' % (x['track'], x['echelon'])
        o = page(x['page']); tr = next((t for t in o['tracks'] if t['id'] == x['track']), None); assert tr, 'views.opening: %s has no track %s' % (x['page'], x['track'])
        k = next((s for s in tr['steps'] if s['id'] == x['row']), None); assert k and k.get('at'), 'views.opening: %s has no placed row %s' % (x['track'], x['row'])
        u = next(q for q in o['units'] if q['id'] == tr['unit']); a, z = str(k['start'][0])[:10], str(k['end'][1] or k['end'][0])[:10]
        assert a <= day, 'views.opening: %s starts after the battle (%s)' % (x['row'], a)
        if z < day:
            d = '%d %s' % (int(z[8:]), SHORT_MONTHS[int(z[5:7]) - 1])
            assert '(%s)' % d in x['label'], 'views.opening: %s ends on %s, before the battle: its label must say "(%s)"' % (x['row'], d, d)
        side = {s['id']: s['code'] for s in o['sides']}[u['side']]; assert side in codes.values(), 'views.opening: %s is on a side this battle does not have' % x['track']
        g = k['at']; loc = k.get('location') or {}
        F.append({'id': x['track'], 'label': x['label'], 'name': u['name'], 'side': side, 'nation': u.get('nation') or '', 'branch': u.get('branch'), 'echelon': x.get('echelon') or tr.get('echelon') or u.get('echelon'),
                  'frame': tr.get('frame') or '', 'field': bool(x.get('field')), 'at': [round(sum(q[0] for q in g) / len(g), 6), round(sum(q[1] for q in g) / len(g), 6)],
                  'page': x['page'], 'row': x['row'], 'from': a, 'to': z, 'place': k.get('place') or '', 'method': k.get('method'), 'confidence': k.get('confidence'), 'precision_m': loc.get('precision_m'),
                  'sources': k.get('sources') or []})
    P = []
    for x in O.get('posts') or []:
        assert {'page', 'place'} <= set(x) <= {'page', 'place', 'flag'}, 'views.opening: a post is {page, place, flag}, not %r' % x
        o = page(x['page']); pl = next((q for q in o.get('places') or [] if q['id'] == x['place']), None); assert pl, 'views.opening: %s has no place %s' % (x['page'], x['place'])
        held = [c for c in pl.get('control') or [] if str(c['from'])[:10] <= day and (not c.get('to') or str(c['to'])[:10] >= day)]
        assert held, 'views.opening: no row says who held %s on %s' % (pl['name'], day)
        c = held[-1]; y = {'id': pl['id'], 'name': pl['name'], 'at': pl['at'], 'side': c['held_by'], 'page': x['page'], 'from': str(c['from'])[:10], 'basis': c.get('basis') or '', 'confidence': c.get('confidence'), 'sources': c.get('sources') or pl.get('sources') or []}
        if x.get('flag'):
            fl = ((o['playback'].get('orientation') or {}).get('flags') or {}); assert c['held_by'] in (fl.get('sides') or {}), 'views.opening: %s has no flag for the side that held %s' % (x['page'], pl['name'])
            y['flag'] = fl['sides'][c['held_by']]; y['flag_scale'] = fl.get('scale', 1)
        P.append(y)
    out['opening'] = {'fit': O['fit'], 'forces': F, 'posts': P}
    tracks = {t['id']: t for t in b['tracks']}
    S = VC.get('approach')
    if S is not None:
        ok = {'track', 'row', 'with', 'from', 'to', 'seconds', 'wait_seconds', 'deploy_until', 'deploy_seconds'}
        assert isinstance(S, dict) and {'track', 'row', 'from', 'to', 'seconds'} <= set(S) <= ok, 'views.approach is {track, row, with, from, to, seconds, wait_seconds, deploy_until, deploy_seconds}'
        for t in [S['track']] + (S.get('with') or []): assert t in tracks, 'views.approach names %s, not a track of the page' % t
        ks = tracks[S['track']]['steps']; i = next((j for j, k in enumerate(ks) if k['id'] == S['row']), 0); assert i > 0 and ks[i].get('via'), 'views.approach: %s is not a row %s reaches by a route' % (S['row'], S['track'])
        a, z = when(S['from']), when(S['to']); assert T['start'] < a < z < ks[i]['show'][0] and z >= ks[i - 1]['show'][1], 'views.approach: from and to are in order, on the march to %s' % S['row']
        for k in ('seconds', 'wait_seconds', 'deploy_seconds'): assert k not in S or (num_ok(S[k]) and 0 < S[k] <= 30), 'views.approach: %s is a number of seconds above 0' % k
        assert ('deploy_until' in S) == ('deploy_seconds' in S), 'views.approach: deploy_until and deploy_seconds go together'
        out['approach'] = dict(S, **{'from': a, 'to': z})
        if 'deploy_until' in S:
            out['approach']['deploy_until'] = when(S['deploy_until']); assert out['approach']['deploy_until'] > ks[i]['show'][0], 'views.approach: deploy_until is after row %s begins' % S['row']
    # Fix 19: a column that opens into line, units that close into one, and the clock's pace
    DP = VC.get('deploy')
    if DP is not None:
        assert isinstance(DP, list) and DP, 'views.deploy is a list of {track, row, with, from, until}'; out['deploy'] = []; seen = None
        for x in DP:
            assert isinstance(x, dict) and {'track', 'row', 'from', 'until'} <= set(x) <= {'track', 'row', 'with', 'from', 'until'}, 'views.deploy: a deployment is {track, row, with, from, until}, not %r' % x
            assert x['track'] in tracks, 'views.deploy names %s, not a track of the page' % x['track']
            k = next((s for s in tracks[x['track']]['steps'] if s['id'] == x['row']), None); assert k and k.get('at'), 'views.deploy: %s has no placed row %s' % (x['track'], x['row'])
            a, z = when(x['from']), when(x['until']); assert T['start'] <= a < z <= T['end'] and k['show'][0] <= a <= k['show'][1], 'views.deploy: from lies in row %s, and until after it' % x['row']
            assert seen is None or a >= seen, 'views.deploy: each deployment starts after the one before it ends'
            seen = z; come = [t for t in tracks if t != x['track'] and tracks[t]['steps'][0]['id'] == x['row']]; assert come, 'views.deploy: no unit comes out of row %s' % x['row']
            for t in x.get('with') or []:
                assert t in tracks and t != x['track'], 'views.deploy names %s, not another track of the page' % t
                assert t not in come and tracks[t]['steps'][0]['show'][0] < a <= tracks[t]['steps'][-1]['show'][1], 'views.deploy: %s is not on the map when the deployment starts, or comes out of the column already' % t
            out['deploy'].append(dict(x, **{'from': a, 'until': z}))
    CL = VC.get('close')
    if CL is not None:
        assert isinstance(CL, dict) and set(CL) == {'track', 'with', 'minutes'} and isinstance(CL['with'], list) and CL['with'], 'views.close is {track, with, minutes}'
        assert num_ok(CL['minutes']) and 0 < CL['minutes'] <= 60, 'views.close: minutes is a number of minutes of the clock above 0'
        for t in [CL['track']] + CL['with']: assert t in tracks, 'views.close names %s, not a track of the page' % t
        col = tracks[CL['track']]['steps']
        for t in CL['with']:
            assert t != CL['track'] and tracks[t].get('hide_after') and tracks[t]['steps'][-1].get('at'), 'views.close: %s does not leave the map at its last row' % t
            assert tracks[t]['steps'][-1]['show'][1] < col[-1]['show'][1], 'views.close: %s ends after the column %s' % (t, CL['track'])
        out['close'] = CL
    PC = VC.get('pace')
    if PC is not None:
        assert isinstance(PC, list) and PC and all(isinstance(x, dict) and set(x) == {'from', 'rate'} and num_ok(x['rate']) and 0 < x['rate'] <= 60 for x in PC), 'views.pace is a list of {from, rate: minutes of the clock a second}'
        pt = [when(x['from']) for x in PC]; assert pt == sorted(set(pt)) and pt[0] == T['start'] and pt[-1] < T['end'], 'views.pace: the first rate starts with the battle, and each after the one before'
        assert S is None, 'views.pace and views.approach do not go together (the approach sets its own pace)'
        out['pace'] = [{'from': a, 'rate': x['rate']} for a, x in zip(pt, PC)]
    # the box
    ev = {e['id']: e for e in b['events']}; rows = {s['id'] for t in b['tracks'] for s in t['steps'] if s.get('at')}; L = []
    for r in sorted(lines, key=lambda r: int(r['order'])):
        what = 'Chapter view lines %s %s' % (r['view'], r['order']); tie = bf.ids(r.get('tie'))
        assert int(r['view']) == 1 and r['kind'] == 'line' and not blank(r.get('text')), '%s: a box of key events has one view, and lines only' % what
        assert len(tie) == 2 and tie[0] in ev and tie[1] in rows, '%s: tie is an event and a placed row of the page, not %r' % (what, r.get('tie'))
        assert tie[1] in ev[tie[0]]['steps'], '%s: %s is not a row of %s' % (what, tie[1], tie[0])
        src = bf.ids(r.get('source_ids')); assert src, '%s: no source' % what
        assert not blank(r.get('number')) and int(r['number']) == len(L) + 1, '%s: the numbers run 1, 2, 3 in order' % what
        t = when(r['at']) if not blank(r.get('at')) else ev[tie[0]]['at']; assert not L or t > L[-1]['at'], '%s: not after the line before it' % what
        L.append({'number': len(L) + 1, 'kind': 'line', 'text': r['text'], 'event': tie[0], 'row': tie[1], 'at': t, 'sources': src})
    assert L, 'Chapter display: views.from is events, but %s has no Chapter view lines' % p
    out['lines'] = L
    return out


def main(argv):
    args = list(argv); check_only = '--check' in args
    if check_only: args.remove('--check')
    failed = 0
    if check_only:
        for b in (args or sorted(d for d in os.listdir(os.path.join(ROOT, 'playbacks')) if os.path.exists(os.path.join(ROOT, 'playbacks', d, 'battle.json')))):
            folder = os.path.join(ROOT, 'playbacks', b); bad = bf.validate(bf.shift_tree(json.load(open(os.path.join(folder, 'battle.json'), encoding='utf-8'))), folder)
            print('%s: %s' % (b, 'meets the format' if not bad else '%d problem(s)\n  %s' % (len(bad), '\n  '.join(bad[:40])))); failed += bool(bad)
        if not args:
            W = load()                                   # the data itself: one war a book, no id twice
            nfail, nwarn = names_index_rules(W)          # 30 Nov 2026: the names index, whole
            print('names index: %d places, %s' % (len(W.get('Gazetteer', [])), 'all checked rules kept' if not nfail else '%d rule(s) broken' % len(nfail)))
            for f in nfail: print('  FAIL ' + f)
            for w in nwarn: print('  warn ' + w)
            failed += bool(nfail)
            failed += bool(data_io.report())           # the CSV files against their schema; every key once; every id a row names found (D-124)
            for cid, bad, doc in chapters(W, write=False):   # the chapter previews (10 Dec 2026): every line sourced, every id found
                print('chapter %s: %s' % (cid, 'its pages, gates and boxes check' if not bad else '%d problem(s)\n  %s' % (len(bad), '\n  '.join(bad))))
                failed += bool(bad)
            failed += bool(page_catalog.check(W))      # 29 Dec 2026: every page has its status, and the catalog is what the data gives
            words = reader_words.problems(ROOT)      # D-615, D-382: no working note reaches a reader; no historian's name on a map box or label
            print('reader words: %s' % ('no working note on any page, no historian on a map box or label' if not words else '%d problem(s)\n  %s' % (len(words), '\n  '.join(words[:60]))))
            failed += bool(words)
            failed += make_relief.main(['--check'])   # 23 Dec 2026: every relief picture is there and no older than what it was made from
        return 1 if failed else 0
    W = load()
    bad = page_catalog.problems(W)   # 29 Dec 2026: a page with no status stops the export before anything is written
    if bad: print('%d problem(s) with the pages\' status:\n  %s\nnothing written' % (len(bad), '\n  '.join(bad))); return 1
    for pb in W['Playbacks']:
        if args and pb['playback_id'] not in args: continue
        folder = os.path.join(ROOT, 'playbacks', pb['playback_id']); os.makedirs(folder, exist_ok=True)
        battle = bf.write(export(pb, W), os.path.join(folder, 'battle.json'))
        for w in pace(battle): print('  check this:', w)
        bare = [e['id'] for e in battle['events'] if not e.get('steps')]
        if bare: print('  events with no position rows (BP-32 cannot tie them to units on the map): %s' % ', '.join(bare))
        for w in contacts(battle): print('  contact:', w)
    for pb in W['Playbacks']:   # hand-offs again, once every battle file is written: the one before may have been written after (29 Nov 2026)
        if args and pb['playback_id'] not in args: continue
        f = os.path.join(ROOT, 'playbacks', pb['playback_id'], 'battle.json')
        if os.path.exists(f) and (json.load(open(f, encoding='utf-8')).get('playback') or {}).get('handoff'):
            import contextlib, io
            with contextlib.redirect_stdout(io.StringIO()): bf.write(export(pb, W), f)
    if not args:
        # the chapter previews, from the battle files just written (10 Dec 2026). Every chapter is checked before any is written (22 Dec 2026):
        # one problem, and no chapter file is touched and the exporter fails
        broken = [(cid, bad) for cid, bad, doc in chapters(W, write=False) if bad]
        if broken:
            for cid, bad in broken: print('chapter %s: %d problem(s)\n  %s' % (cid, len(bad), '\n  '.join(bad)))
            print('no chapter file written')
            return 1
        for cid, bad, doc in chapters(W):
            print('chapter %s: %d page(s)' % (cid, len(doc['order'])))
    return page_catalog.write(W)   # also after one battle alone: its title may have changed


CAM_STEPS_KM = (0.01, 0.02, 0.05, 0.1, 0.2, 0.5, 1, 1.5, 2, 5, 10, 20, 50, 100, 200, 500, 1000, 2000)   # what the scale bar can read (WM.scaleBar), and 1.5 (N-7, 9 Dec 2026: Morgan chose a 1.5 km view for the Trebia; the player reads any number)


def moment_and_place(battle, W, what):
    """The two readers the camera plan and the marks share: a moment on the playback's clock and a place, as the Playback settings write them."""
    phases = battle['time'].get('phases') or []; legs = [x for x in battle.get('summaries', []) if x['kind'] == 'leg']
    ev = {e['id']: e['at'] for e in battle.get('events', [])}; gz = {r['place_id']: r for r in W.get('Gazetteer', [])}
    cp = {p['id']: p['at'] for p in battle.get('places', [])}
    def moment(a):
        a = str(a).strip()
        m_ = re.match(r'^((?:phase|leg|event|clash):[^+]+)\+(\d+)$', a)
        if m_:   # R-11: 'phase:3+25' is 25 minutes after the start of phase 3 (a phase-clock playback, whose unit is the minute)
            base = moment(m_.group(1)); mt = re.match(r'^(.*T)(\d{2}):(\d{2})$', base); assert mt, '%s: %r has no time of day to add minutes to in %s' % (what, a, battle['id'])
            tot = int(mt.group(2)) * 60 + int(mt.group(3)) + int(m_.group(2)); assert tot < 1440, '%s: %r runs past the end of the day in %s' % (what, a, battle['id'])
            return '%s%02d:%02d' % (mt.group(1), tot // 60, tot % 60)
        k, _, v = a.partition(':')
        if k == 'phase' and v:
            m = [p for p in phases if p['id'] == v or str(p['n']) == v]; assert m, '%s: no phase %r in %s' % (what, v, battle['id']); return m[0]['from']
        if k == 'leg' and v:
            assert v.isdigit() and 1 <= int(v) <= len(legs), '%s: no leg %r in %s (it has %d)' % (what, v, battle['id'], len(legs)); return legs[int(v) - 1]['from']
        if k in ('event', 'clash') and v:
            assert v in ev, '%s: no event or clash %r on %s' % (what, v, battle['id']); return ev[v]
        return when(a)
    def place(q):
        q = q.strip()
        if re.match(r'^-?\d+(\.\d+)?\s*,\s*-?\d+(\.\d+)?$', q): la, lo = [float(x) for x in q.split(',')]; return [round(lo, 6), round(la, 6)]
        if q in cp: return cp[q]
        assert q in gz and not blank(gz[q].get('lat')), '%s: %r is not a names-index place, a control place of %s, or "lat, lon"' % (what, q, battle['id'])
        return [round(float(gz[q]['lon']), 6), round(float(gz[q]['lat']), 6)]
    return moment, place


def resolve_marks(battle, W):
    """Marks (R-11, 5 Dec 2026, Morgan on the Aegates; the Punic Wars). Playback settings rows marks.N.at, .centre, .label and .seconds become
    playback.marks [{at, center, label, seconds, at_ref, centre_ref}]: a small dagger (U+2020) with a short name at a place, shown for `seconds` (3)
    of play when the clock passes `at` (a phase, a leg, an event or clash, or a time, as in the camera plan); `centre` is a names-index place, a
    control place of this playback, or "lat, lon". A playback without the rows has none."""
    M = (battle.get('playback') or {}).get('marks')
    if not M: return
    moment, place = moment_and_place(battle, W, 'marks')
    out = []
    for k in M:
        if not k: continue
        ref = str(k.get('centre') or k.get('center') or '').strip(); assert ref, 'marks: a mark of %s has no centre' % battle['id']
        out.append({'at': moment(k['at']), 'center': place(ref), 'label': text(k.get('label')) or '',
                    'seconds': num(float(k['seconds'])) if not blank(k.get('seconds')) else 3, 'at_ref': str(k['at']), 'centre_ref': ref})
    out.sort(key=lambda x: bf.stamp(x['at']))
    battle['playback']['marks'] = out


def resolve_camera(battle, W):
    """The camera plan (SR-54; 4 Dec 2026, R-3 of Morgan's map review; the Punic Wars). Playback settings rows camera.keyframes.N.at,
    .centre, .scale_km and .ease_seconds become playback.camera.keyframes [{at, center, keep?, scale_km, ease_seconds, at_ref, centre_ref}]:
    - at: `phase:N` or `phase:<phase id>` (the phase's start), `leg:N` (the start of the Nth leg summary), `event:<id>` or `clash:<id>` (its
      moment on this playback's clock), or a date or time as the data writes them;
    - centre: a names-index place (Gazetteer), a control place of this playback, or "lat, lon"; two or more joined by ";" are all kept in view,
      centred between them;
    - scale_km: what the scale bar reads at a 1440 by 900 window (Morgan, 4 Dec 2026); one of the bar's own steps.
    The keyframes are put in time order. Nothing else changes: a playback without the rows has no plan."""
    C = (battle.get('playback') or {}).get('camera')
    if not C or not C.get('keyframes'): return
    moment, place = moment_and_place(battle, W, 'camera')
    out = []
    for k in C['keyframes']:
        if not k: continue
        ref = str(k.get('centre') or k.get('center') or '').strip(); pts = [place(x) for x in ref.split(';') if x.strip()]
        assert pts, 'camera: a keyframe of %s has no centre' % battle['id']
        km = float(k['scale_km']); assert any(abs(km - s) < 1e-9 for s in CAM_STEPS_KM), 'camera: scale_km %g on %s is not a reading of the scale bar %s' % (km, battle['id'], CAM_STEPS_KM)
        x = {'at': moment(k['at']), 'center': [round(sum(p[0] for p in pts) / len(pts), 6), round(sum(p[1] for p in pts) / len(pts), 6)], 'scale_km': num(km),
             'ease_seconds': num(float(k['ease_seconds'])) if not blank(k.get('ease_seconds')) else 3, 'at_ref': str(k['at']), 'centre_ref': ref}
        if len(pts) > 1: x['keep'] = pts
        out.append(x)
    out.sort(key=lambda x: bf.stamp(x['at']))
    C['keyframes'] = out


def resolve_handoff(b):
    """A playback that picks up where the one before it in a chapter ended (Morgan, 29 Nov 2026: "Start with Cowpens in view. Show the high
    level unit that remains at Cowpens and ... Washington and Tarleton units at the end of the pursuit ... Fade these units out. Fade in Greene
    and Cornwallis"). playback.handoff names the other playback (from) and some of its tracks; the symbols are drawn where each of those
    tracks last stands, with that row's id, method, confidence and sources, so nothing is placed here that the other playback does not place."""
    H = (b.get('playback') or {}).get('handoff')
    if not H or not H.get('from'): return
    f = os.path.join(ROOT, 'playbacks', H['from'], 'battle.json')
    if not os.path.exists(f): return
    other = bf.shift_tree(json.load(open(f, encoding='utf-8')))   # BCE dates carried shifted (BCE_SHIFT)
    T = {t['id']: t for t in other['tracks']}; U = {u['id']: u for u in other['units']}; out = []
    for x in H.get('units', []):
        tr = T[x['track']]; k = tr['steps'][-1]; u = U[tr['unit']]; g = k['at']
        out.append({'track': x['track'], 'label': x.get('label') or u.get('label'), 'name': u.get('name'), 'side': u['side'], 'nation': u.get('nation'),
                    'branch': u.get('branch'), 'echelon': x.get('echelon') or u.get('echelon'),
                    'at': [round(sum(q[0] for q in g) / len(g), 6), round(sum(q[1] for q in g) / len(g), 6)],
                    'row': k.get('id'), 'when': k.get('end', [None])[0], 'method': k.get('method'), 'confidence': k.get('confidence'),
                    'sources': sorted(x for x in set((k.get('location') or {}).get('source', '').split('; ') + list(u.get('sources') or [])) if x[:1] == 'S' and x[1:].isdigit())})
    H['units'] = out
    for sid in sorted({s for x in out for s in x["sources"]}, key=lambda q: int(q[1:])):
        if sid in other.get('sources', {}) and sid not in b.get('sources', {}): b.setdefault('sources', {})[sid] = other['sources'][sid]


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
