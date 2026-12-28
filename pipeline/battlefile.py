"""The common battle file: one format for every battle (docs/battle-file.md describes it in full).

tools/export_battles.py gathers each battle's record from the master workbook and hands it to write(), which checks it
against the format and saves playbacks/<battle>/battle.json. The playback pages read nothing else.
"""
import json, os, re

FORMAT = 'warmapper-battle/1'
ECHELONS = ['army', 'corps', 'division', 'brigade', 'regiment', 'battalion', 'squadrons', 'battery', 'company', 'section', 'detachment', 'headquarters', 'fleet', 'squadron', 'unstated']   # fleet, squadron (30 Nov 2026): ships, which carry no echelon mark; unstated (Fix 13, 16 Dec 2026): a militia body whose size no source states, no mark
BRANCHES = ['infantry', 'cavalry', 'artillery', 'naval', 'dragoons', 'elephants', 'militia']      # naval (ships: transports, gunboats) added 21 Nov 2026; elephants (1 Dec 2026, the land battles of the Second Punic War: war elephants, an arched back and trunk in the frame); dragoons (27 Nov 2026; since 24 Dec 2026, SR-73, a unit the sources call dragoons: the cavalry's one diagonal line and the word Dragoon in a wider frame); militia (the word Militia in a wider frame) Fix 13, 16 Dec 2026
METHODS = ['stated', 'inferred', 'interpolated']
LEVELS = ['high', 'medium', 'low']
LABEL_KINDS = ['road', 'water', 'area', 'town', 'place', 'wood', 'landmark', 'ridge', 'hill']
LINE_KINDS = ['road', 'rail', 'water', 'former-water']
AREA_KINDS = ['wood', 'water']
LABEL_SHOWS = ['current', 'period', 'both', 'recon', 'far']   # far: a place too far off to zoom out to, named at the edge of the map
# reconstructed base maps (21 Nov 2026): what a traced feature is, how it was read, and the shapes it can take
RECON_KINDS = ['sea', 'shore', 'river', 'stream', 'water', 'wall', 'road', 'rail', 'breakwater', 'blockhouse', 'detail', 'entrenchment', 'ink', 'boundary', 'region', 'lane', 'depth', 'wood', 'marks']   # wood, marks (25 Dec 2026, D-501): a wood, tinted, and the tree marks fetched close up; lane (30 Nov 2026, Session 2): a sea lane, drawn faint; region (30 Nov 2026): an approximate area shaded softly, never a hard line (SR-37 for a war with no period map)
RECON_METHODS = ['traced', 'AI-extracted', 'interpolated']
RECON_SHAPES = ['point', 'line', 'area', 'lines', 'areas']
# orientation playbacks (25 Nov 2026, HIST 340 South Carolina chapter): dated clashes drawn by who won, and who held which places
CLASH_KINDS = ['fight', 'capture', 'storm', 'aground']   # storm (1 Dec 2026, the Punic Wars only): a fleet lost at sea; no side won it
# aground (2 Dec 2026, the Punic Wars only; Morgan, D-21 option A): a fleet ran aground and got off; no side won it
NO_WINNER = ('storm', 'aground')
PLACE_KINDS = ['city', 'town', 'village', 'fort', 'port', 'post', 'settlement']
STYLES = ['tactical', 'operational', 'orientation']
SUMMARY_KINDS = ['day', 'week', 'year', 'end', 'leg']   # year and end: an orientation's year summaries and its closing one; leg (27 Nov 2026): a named stretch of a campaign orientation; end, since 27 Nov 2026, for any playback
VIA_BASES = ['road', 'straight', 'voyage']   # how a step's route was drawn (27 Nov 2026): cut from a traced road of a reconstruction, or a straight line between two places; voyage (29 Nov 2026): by sea, the force drawn as a ship
ISO = re.compile(r'^\d{4}-\d{2}-\d{2}(T\d{2}:\d{2}(:\d{2})?)?$')

# Years before 1 CE (30 Nov 2026, the Punic Wars). A battle file writes them with an astronomical year: 216 BCE is "-0215-08-02". Python's
# datetime stops at year 1 and text comparison puts "-0216" after "-0215", so inside the tools such a date is carried shifted 10,000 years
# forward ("9785-08-02"): 10,000 years is a whole number of 400-year Gregorian cycles, so every count of days comes out the same, and the
# shifted dates sort as the real ones do. The workbooks are shifted as they are read (export_battles.load), the battle file is checked
# shifted and written back unshifted (write). Years -9999 to -1 (10000 to 2 BCE) only; a real date in year 5000 or later is not expected.
BCE_SHIFT = 10000
_NEG = re.compile(r'^-(\d{4})(-\d\d-\d\d(?:[T ]\d\d:\d\d(?::\d\d)?)?)$')
_SHIFTED = re.compile(r'^([5-9]\d{3})(-\d\d-\d\d(?:[T ]\d\d:\d\d(?::\d\d)?)?)$')


def shift(s):
    """'-0215-08-02' -> '9785-08-02'; anything else as it is."""
    m = _NEG.match(s) if isinstance(s, str) else None
    return '%04d%s' % (BCE_SHIFT - int(m.group(1)), m.group(2)) if m else s


def unshift(s):
    """'9785-08-02' -> '-0215-08-02'; anything else as it is."""
    m = _SHIFTED.match(s) if isinstance(s, str) else None
    return '-%04d%s' % (BCE_SHIFT - int(m.group(1)), m.group(2)) if m else s


def shift_tree(o, f=shift):
    """Every string in a nest of dicts and lists passed through f (shift or unshift); dict keys too."""
    if isinstance(o, dict): return {shift_tree(k, f): shift_tree(v, f) for k, v in o.items()}
    if isinstance(o, list): return [shift_tree(v, f) for v in o]
    if isinstance(o, tuple): return tuple(shift_tree(v, f) for v in o)
    return f(o) if isinstance(o, str) else o


def stamp(s):
    """A date or time of the battle file (BCE or not, real or shifted) as a datetime, for day and minute counts."""
    import datetime as _dt
    s = shift(str(s)).replace(' ', 'T')
    return _dt.datetime.fromisoformat(s if len(s) > 10 else s + 'T00:00')


# ---------- helpers for the recipes ----------
def iso(s):
    """'1863-07-01 08:00' (the workbook's way of writing a time) -> '1863-07-01T08:00'; 'unknown' or nothing -> None."""
    s = str(s or '').strip()
    if not s or s == 'unknown': return None
    s = s.replace(' ', 'T')
    assert ISO.match(s), s
    return s


def at_minute(day, minutes):
    """A moment as minutes from midnight of `day` ('YYYY-MM-DD'); minutes may be negative, above 1440 or a fraction."""
    import datetime as dt
    t = dt.datetime.fromisoformat(day) + dt.timedelta(seconds=round(minutes * 60))
    return t.strftime('%Y-%m-%dT%H:%M:%S' if t.second else '%Y-%m-%dT%H:%M')


def ll(lat, lon):
    """A point as the file holds it: [longitude, latitude], to about 10 cm."""
    return [round(float(lon), 6), round(float(lat), 6)]


def marks(lines):
    """The text of a marks file (reconstruction kind `marks`): lines of [lon, lat] points, packed like a base map's, those too short to draw left out."""
    return json.dumps({'lines': [q for q in map(pack, lines) if ';' in q]}, separators=(',', ':'))


def marks_problems(text, at):
    """What is wrong with a marks file: `at` is the feature's area, which must hold every point (to about 10 m)."""
    try: lines = json.loads(text)['lines']
    except (ValueError, KeyError, TypeError): return ['not a marks file ({"lines": [...]})']
    if not lines or not all(isinstance(q, str) and re.match(r'^-?\d+,-?\d+(;-?\d+,-?\d+)+$', q) for q in lines): return ['its lines must be packed (lon,lat;dlon,dlat;...)']
    def points(s):
        x = y = 0
        for q in s.split(';'): a, b = map(int, q.split(',')); x += a; y += b; yield x, y
    P = list(points(at[0])); lo = [min(p[i] for p in P) - 10 for i in (0, 1)]; hi = [max(p[i] for p in P) + 10 for i in (0, 1)]
    out = sum(1 for l in lines if not all(lo[0] <= x <= hi[0] and lo[1] <= y <= hi[1] for x, y in points(l)))
    return ['%d of its %d lines leave the area the feature gives' % (out, len(lines))] if out else []


def ids(s):
    """'S02; S01' -> ['S02', 'S01']"""
    return [x.strip() for x in str(s or '').split(';') if x.strip()]


def pack(points):
    """A base-map line as text: the first point, then the step to each next point, in units of 0.00001 degree
    ('lon,lat;dlon,dlat;...'). About a third the size of plain numbers, and exact to a metre."""
    out = []; px = py = 0
    for i, (lon, lat) in enumerate(points):
        x, y = round(lon * 1e5), round(lat * 1e5)
        if i and x == px and y == py: continue
        out.append('%d,%d' % ((x, y) if not out else (x - px, y - py))); px, py = x, y
    return ';'.join(out)


def clean(o):
    """Drop empty values (None, '', [], {}), so a field that has nothing to say is simply absent from the file."""
    if isinstance(o, dict):
        return {k: v for k, v in ((k, clean(v)) for k, v in o.items()) if v not in (None, '', [], {})}
    if isinstance(o, list):
        return [clean(v) for v in o]
    return o


# ---------- the check ----------
END_STATES = ('stays', 'retreats', 'destroyed', 'merges', 'leaves', 'broken')   # R-2 (4 Dec 2026): a track's end.state
ORIGINS = ('start', 'continues', 'edge', 'arrives', 'raised')                    # and its origin.kind

def validate(b, folder=None):
    """Return a list of problems (empty when the battle file is sound). `folder` is where its map pictures should be."""
    bad = []

    def need(o, keys, where):
        for k in keys:
            if k not in o: bad.append('%s: no "%s"' % (where, k))

    def time_ok(v, where, allow_none=False):
        if v is None and allow_none: return
        if not (isinstance(v, str) and ISO.match(v)): bad.append('%s: not a date or time: %r' % (where, v))

    # a regional map under a battlefield (27 Nov 2026): its lines and names lie inside the region's terrain extent, not the battle's
    BS = (b.get('playback') or {}).get('bases') or []
    # and an orientation's own regional map (1 Dec 2026, the Punic Wars: a section's view is part of the Mediterranean its map covers)
    ORI = (b.get('playback') or {}).get('style') == 'orientation'
    REG = {x.get('recon'): (x.get('terrain') or {}).get('extent') for x in BS if (ORI or any(y.get('region') == x.get('id') for y in BS)) and x.get('recon') and (x.get('terrain') or {}).get('extent')}

    def point_ok(p, where, box=None):
        if not (isinstance(p, list) and len(p) == 2 and all(isinstance(v, (int, float)) for v in p) and -180 <= p[0] <= 180 and -90 <= p[1] <= 90):
            bad.append('%s: not a [longitude, latitude] point: %r' % (where, p)); return
        w, s, e, n = box or b['view']['extent']; mx, my = ((e - w) * 2, (n - s) * 2) if not box else (0.5, 0.5)
        if not (w - mx <= p[0] <= e + mx and s - my <= p[1] <= n + my): bad.append('%s: point far outside the battle\'s extent (longitude and latitude swapped?): %r' % (where, p))

    need(b, ['format', 'id', 'title', 'time', 'view', 'sides', 'units', 'tracks', 'events', 'sources', 'labels', 'maps', 'base'], 'battle')
    if bad: return bad
    if b['format'] != FORMAT: bad.append('format is %r, expected %r' % (b['format'], FORMAT))
    T = b['time']; need(T, ['unit', 'zero', 'start', 'end', 'calendar'], 'time')
    for i, ph in enumerate(T.get('phases') or []):   # a phase with a date of its own (2 Dec 2026): the span the sources give, and how closely
        d = ph.get('date')
        if d is None: continue
        w = 'time.phases.%d.date' % (i + 1)
        time_ok(d.get('first'), w + '.first'); time_ok(d.get('last'), w + '.last')
        if d.get('precision') not in ('day', 'month', 'season', 'year'): bad.append(w + ': precision must be day, month, season or year')
        if d.get('precision') == 'season' and d.get('season') not in ('spring', 'summer', 'autumn', 'winter'): bad.append(w + ': a season needs its name')
        if isinstance(d.get('first'), str) and isinstance(d.get('last'), str) and d['first'] > d['last']: bad.append(w + ': last is before first')
    if T.get('unit') not in ('minute', 'day'): bad.append('time.unit must be "minute" or "day"')
    for k in ('zero', 'start', 'end'): time_ok(T.get(k), 'time.' + k)
    if T.get('start', '') > T.get('end', ''): bad.append('time.start is after time.end')
    need(T.get('calendar', {}), ['first', 'numbered'], 'time.calendar')
    V = b['view']; need(V, ['origin', 'extent'], 'view')
    if len(V.get('extent', [])) != 4 or not (V['extent'][0] < V['extent'][2] and V['extent'][1] < V['extent'][3]): bad.append('view.extent must be [west, south, east, north]'); return bad
    point_ok(V['origin'], 'view.origin')
    for name, box in V.get('presets', {}).items():
        if len(box) != 4 or not (box[0] < box[2] and box[1] < box[3]): bad.append('view.presets.%s must be [west, south, east, north]' % name)

    sides = {}
    for s in b['sides']:
        need(s, ['id', 'code', 'name', 'short', 'colour'], 'side'); sides[s.get('id')] = s
    units = {}
    for u in b['units']:
        w = 'unit %s' % u.get('id'); need(u, ['id', 'name', 'label', 'side', 'branch', 'echelon'], w)
        if u.get('id') in units: bad.append(w + ': listed twice')
        units[u.get('id')] = u
        if u.get('side') not in sides: bad.append(w + ': unknown side %r' % u.get('side'))
        if u.get('branch') not in BRANCHES: bad.append(w + ': unknown branch %r' % u.get('branch'))
        if u.get('echelon') not in ECHELONS: bad.append(w + ': unknown echelon %r' % u.get('echelon'))
        for a in u.get('assignments', []):
            for k in ('from', 'to'): time_ok(a.get(k), w + ' assignment.' + k, True)
    for u in b['units']:
        for a in u.get('assignments', []):
            if a.get('parent') and a['parent'] not in units: bad.append('unit %s: parent %r is not in units' % (u['id'], a['parent']))

    sources = b['sources']
    for sid, s in sources.items(): need(s, ['title'], 'source ' + sid)
    maps = {}
    for m in b['maps']:
        w = 'map %s' % m.get('id'); need(m, ['id', 'title', 'credit', 'images'], w); maps[m.get('id')] = m
        for k in ('from', 'to'):
            if k in m: time_ok(m[k], w + '.' + k)
        if m.get('georeferenced', True) is False:
            need(m, ['size'], w)
        if m.get('iiif'):
            I = m['iiif']; need(I, ['service', 'width', 'height', 'tile', 'scale_factors', 'region', 'reduced'], w + ' iiif')
            r = I.get('region', [])
            if len(r) != 4 or not (0 <= r[0] < r[2] <= I.get('width', 0) and 0 <= r[1] < r[3] <= I.get('height', 0)): bad.append(w + ': iiif region must be [left, top, right, bottom] inside the scan')
            if not str(I.get('service', '')).startswith('https://'): bad.append(w + ': iiif service must be an https address')
        for im in m.get('images', []):
            need(im, ['file'], w + ' image')
            if m.get('georeferenced', True):
                if len(im.get('corners', [])) != 4: bad.append(w + ': a placed picture needs four corners (top-left, top-right, bottom-right, bottom-left)')
                else:
                    for c in im['corners']: point_ok(c, w + ' corner')
            if folder and not os.path.exists(os.path.join(folder, im.get('file', ''))): bad.append(w + ': picture file not found: %s' % im.get('file'))

    step_ids = set(); tracks = {}
    for tr in b['tracks']:
        w = 'track %s' % tr.get('id'); need(tr, ['id', 'unit', 'steps'], w)
        if tr.get('id') in tracks: bad.append(w + ': listed twice')
        tracks[tr.get('id')] = tr
        if tr.get('unit') not in units: bad.append(w + ': unit %r is not in units' % tr.get('unit'))
        if tr.get('echelon') and tr['echelon'] not in ECHELONS: bad.append(w + ': unknown echelon %r' % tr['echelon'])
        if 'hold_until' in tr: time_ok(tr['hold_until'], w + '.hold_until')
        if not tr.get('steps'): bad.append(w + ': no steps')
        last = None
        for st in tr.get('steps', []):
            x = '%s step %s' % (w, st.get('id')); need(st, ['id', 'start', 'end', 'show', 'activity', 'method', 'confidence', 'sources'], x)
            step_ids.add(st.get('id'))
            for k in ('start', 'end'):
                r = st.get(k, [])
                if len(r) != 2: bad.append(x + ': %s must be [earliest, latest]' % k); continue
                for v in r: time_ok(v, x + '.' + k, True)
                if r[0] and r[1] and r[0][:10] > r[1][:10]: bad.append(x + ': %s earliest is after latest' % k)
            sh = st.get('show', [])
            if len(sh) != 2: bad.append(x + ': show must be [from, to]')
            else:
                for v in sh: time_ok(v, x + '.show')
                if all(isinstance(v, str) for v in sh):
                    if len(sh[0]) == len(sh[1]) and sh[0] > sh[1]: bad.append(x + ': shown from a time after it ends')
                    if last and len(last) == len(sh[0]) and sh[0] < last: bad.append(x + ': steps are not in time order')
                    last = sh[0]
            for p in st.get('at', []): point_ok(p, x + '.at')
            for p in st.get('via', []): point_ok(p, x + '.via')
            if st.get('via_basis') is not None and st['via_basis'] not in VIA_BASES: bad.append(x + ': via_basis must be one of %s' % ', '.join(VIA_BASES))
            if st.get('callout') is not None and not isinstance(st['callout'], str): bad.append(x + ': callout must be text')
            if st.get('about') is not None and st['about'] is not True: bad.append(x + ': about must be true or absent (SR-62: the body faced about at this row)')
            for mid in st.get('on', {}):
                if mid not in maps: bad.append(x + ': drawn on a map that is not in maps: %r' % mid)
            if st.get('method') not in METHODS: bad.append(x + ': unknown method %r' % st.get('method'))
            if st.get('confidence') not in LEVELS: bad.append(x + ': unknown confidence %r' % st.get('confidence'))
            for sid in st.get('sources', []):
                if sid not in sources: bad.append(x + ': source %r is not in sources' % sid)
    for tr in b['tracks']:   # BP-50 (11 Dec 2026): plans and hopes, drawn as arrows ahead only; never steps
        for it in tr.get('intents', []):
            x = 'track %s intent %s' % (tr.get('id'), it.get('id')); need(it, ['id', 'kind', 'basis', 'show', 'to', 'sources'], x)
            if it.get('id') in step_ids: bad.append(x + ': also a step (a plan or a hope is never a step)')
            if it.get('kind') not in ('plan', 'hope'): bad.append(x + ': kind must be plan or hope')
            if it.get('method') == 'stated' or it.get('confidence') == 'high' or (it.get('location') or {}).get('confidence') == 'high': bad.append(x + ': a plan or a hope is never stated or high')
            sh = it.get('show', [])
            if len(sh) != 2: bad.append(x + ': show must be [from, to]')
            else:
                for v in sh: time_ok(v, x + '.show')
                if all(isinstance(v, str) for v in sh) and len(sh[0]) == len(sh[1]) and sh[0] > sh[1]: bad.append(x + ': shown from a time after it ends')
            if it.get('to'): point_ok(it['to'], x + '.to')
            for q in it.get('via', []): point_ok(q, x + '.via')
            for sid in it.get('sources', []):
                if sid not in sources: bad.append(x + ': source %r is not in sources' % sid)
    for tr in b['tracks']:
        if tr.get('parent') and tr['parent'] not in tracks: bad.append('track %s: parent track %r not found' % (tr['id'], tr['parent']))
        en, og = tr.get('end'), tr.get('origin')   # R-2 (4 Dec 2026, the Punic Wars): how a force leaves the record and where it came from
        if en is not None:
            if en.get('state') not in END_STATES: bad.append('track %s: end.state must be one of %s' % (tr['id'], ', '.join(END_STATES)))
            if en.get('into') and en['into'] not in tracks: bad.append('track %s: end.into track %r not found' % (tr['id'], en['into']))
            for sid in en.get('sources', []):
                if sid not in sources: bad.append('track %s: end source %r is not in sources' % (tr['id'], sid))
        if og is not None:
            if og.get('kind') not in ORIGINS: bad.append('track %s: origin.kind must be one of %s' % (tr['id'], ', '.join(ORIGINS)))
            if og.get('track') and og['track'] not in tracks: bad.append('track %s: origin.track %r not found' % (tr['id'], og['track']))
            if og.get('at'): point_ok(og['at'], 'track %s origin.at' % tr['id'])
            for sid in og.get('sources', []):   # 12 Dec 2026: this loop sat under trail_keep, and failed on a kept line with no origin
                if sid not in sources: bad.append('track %s: origin source %r is not in sources' % (tr['id'], sid))
        kp = tr.get('trail_keep')   # SR-61 (C-2, 5 Dec 2026): a march line kept from..until
        if kp is not None:
            if not kp.get('until'): bad.append('track %s: trail_keep needs until' % tr['id'])
            for k in ('from', 'until'):
                if kp.get(k) is not None: time_ok(kp[k], 'track %s trail_keep.%s' % (tr['id'], k))
            if kp.get('from') and kp.get('until') and kp['from'] >= kp['until']: bad.append('track %s: trail_keep.from is not before trail_keep.until' % tr['id'])

    P = b.get('playback', {})
    for bs in P.get('bases', []):
        need(bs, ['id', 'label'], 'playback base')
        if bs.get('hidden') not in (None, True, False): bad.append('playback base %s: hidden must be true or false' % bs.get('id'))
        if bs.get('map') and bs['map'] not in maps: bad.append('playback base %s: map %r is not in maps' % (bs.get('id'), bs['map']))
        if bs.get('clip') and bs['clip'] not in maps: bad.append('playback base %s: clip map %r is not in maps' % (bs.get('id'), bs['clip']))
        im = bs.get('imagery')
        if im is not None:
            t = str(im.get('tiles', '')) if isinstance(im, dict) else ''
            if not (t.startswith('https://') and all(k in t for k in ('{z}', '{x}', '{y}'))):
                bad.append('playback base %s: imagery.tiles must be an https address with {z}, {x} and {y}' % bs.get('id'))
            if not (isinstance(im, dict) and im.get('credit')): bad.append('playback base %s: imagery needs a credit' % bs.get('id'))
        if not (bs.get('current') or bs.get('map') or bs.get('series') or im or bs.get('recon')): bad.append('playback base %s: needs "current", "map", "series", "imagery" or "recon"' % bs.get('id'))
        if bs.get('recon') and bs['recon'] not in [r.get('id') for r in b.get('reconstructions', [])]: bad.append('playback base %s: reconstruction %r is not in reconstructions' % (bs.get('id'), bs['recon']))
        if bs.get('region') is not None:   # a battlefield map with a regional map under it (27 Nov 2026): the region must be a terrain base that runs past its sheet
            rg = [x for x in P.get('bases', []) if x.get('id') == bs['region']]
            if not bs.get('recon'): bad.append('playback base %s: region needs a reconstruction ("recon") on this base' % bs.get('id'))
            if not rg or not rg[0].get('recon') or not (rg[0].get('terrain') or {}).get('extent'): bad.append('playback base %s: region %r must name a base with "recon" and terrain.extent' % (bs.get('id'), bs['region']))
        tr = bs.get('terrain')   # the terrain version of a reconstruction (22 Nov 2026): relief and contours worked out in the page
        if tr is not None:
            if not bs.get('recon'): bad.append('playback base %s: terrain needs a reconstruction ("recon")' % bs.get('id'))
            if not isinstance(tr, dict): bad.append('playback base %s: terrain must be an object' % bs.get('id'))
            else:
                for k in ('zoom', 'open_m', 'smooth_m', 'relief', 'spots_from'):
                    if k in tr and not (isinstance(tr[k], (int, float)) and tr[k] > 0): bad.append('playback base %s: terrain.%s must be a positive number' % (bs.get('id'), k))
                st = tr.get('steps', [])
                if not (isinstance(st, list) and all(isinstance(q, list) and len(q) in (2, 3) and all(isinstance(v, (int, float)) and v >= 0 for v in q) and q[1] > 0 for q in st)):
                    bad.append('playback base %s: terrain.steps must be [[zoom, metres, metres of the heavier lines], ...]' % bs.get('id'))
                elif [q[0] for q in st] != sorted(q[0] for q in st): bad.append('playback base %s: terrain.steps must go from the lowest zoom up' % bs.get('id'))
                db = tr.get('doubt')
                if db not in (None, False) and not (isinstance(db, dict) and all(k in ('below_m', 'rise_m', 'across_m') and isinstance(v, (int, float)) and v > 0 for k, v in db.items())):
                    bad.append('playback base %s: terrain.doubt must be false or {below_m, rise_m, across_m}' % bs.get('id'))
                ex = tr.get('extent')
                if ex is not None and not (isinstance(ex, list) and len(ex) == 4 and all(isinstance(v, (int, float)) for v in ex) and ex[0] < ex[2] and ex[1] < ex[3]):
                    bad.append('playback base %s: terrain.extent must be [west, south, east, north]' % bs.get('id'))
                pc = tr.get('picture')   # the relief ready made (23 Dec 2026, tools/make_relief.py)
                if pc is not None:
                    if not (isinstance(pc, dict) and 'relief' in pc and set(pc) <= {'relief', 'heights'} and all(isinstance(v, str) for v in pc.values())): bad.append('playback base %s: terrain.picture must be {relief, heights?}, files' % bs.get('id'))
                    elif folder: bad += ['playback base %s: terrain.picture: no file %s' % (bs.get('id'), v) for v in pc.values() if not os.path.exists(os.path.join(folder, v))]
    sp = P.get('shade_pictures')   # the shading an opening view shows, ready made (23 Dec 2026)
    if sp is not None:
        if not (isinstance(sp, list) and all(isinstance(q, dict) and set(q) == {'file', 'level', 'box'} and isinstance(q['level'], int) and isinstance(q['box'], list) and len(q['box']) == 4 and q['box'][0] < q['box'][2] and q['box'][1] < q['box'][3] for q in sp)):
            bad.append('playback.shade_pictures must be [{file, level, box: [west, south, east, north]}, ...]')
        elif folder: bad += ['playback.shade_pictures: no file %s' % q['file'] for q in sp if not os.path.exists(os.path.join(folder, q['file']))]
    if P.get('surround') is not None: bad.append("playback.surround is now called playback.modern")
    su = P.get('modern')
    if su is not None:
        t = str(su.get('tiles', '')) if isinstance(su, dict) else ''
        if not (t.startswith('https://') and all(k in t for k in ('{z}', '{x}', '{y}'))): bad.append('playback.modern.tiles must be an https address with {z}, {x} and {y}')
        if not (isinstance(su, dict) and su.get('credit')): bad.append('playback.modern needs a credit')
        if isinstance(su, dict) and su.get('reach') is not None and not (isinstance(su['reach'], (int, float)) and 1 < su['reach'] <= 40): bad.append('playback.modern.reach must be a number above 1 and up to 40')
    fm = P.get('formations')
    if fm is not None and not (isinstance(fm, dict) and isinstance(fm.get('below'), (int, float)) and fm['below'] > 0): bad.append('playback.formations needs a number `below`')
    if P.get('start_base') and P['start_base'] not in [b.get('id') for b in P.get('bases', [])]: bad.append('playback.start_base names no base')
    if P.get('bases') and all(b.get('hidden') or b.get('of') for b in P['bases']): bad.append('playback.bases: every base is hidden; one must be on the Type of map menu')
    if P.get('bounds') and P['bounds'] not in maps: bad.append('playback.bounds: map %r is not in maps' % P['bounds'])
    for v in P.get('views', []):
        if v.get('preset') not in V.get('presets', {}): bad.append('playback view: preset %r is not in view.presets' % v.get('preset'))
    if P.get('follow', {}).get('empty') and P['follow']['empty'] not in V.get('presets', {}): bad.append('playback.follow.empty: no such preset')
    for tid in P.get('follow', {}).get('exclude', []):
        if tid not in tracks: bad.append('playback.follow.exclude: track %r not found' % tid)
    for i, ph in enumerate((P.get('orientation') or {}).get('phases') or []):   # an orientation's event-by-event stretches (25 Nov 2026)
        time_ok(ph.get('until'), 'playback.orientation.phases.%d.until' % (i + 1)); time_ok(ph.get('from'), 'playback.orientation.phases.%d.from' % (i + 1), allow_none=True)
    if P.get('style') and P['style'] not in STYLES: bad.append('playback.style must be one of %s' % ', '.join(STYLES))
    codes = {s.get('code') for s in b['sides']}
    for g in P.get('groups', []):
        if g.get('side') not in codes: bad.append('playback group %r: unknown side code' % g.get('label'))
    for n in b.get('nations', []): need(n, ['name', 'short'], 'nation')
    last = None
    for x in b.get('summaries', []):   # optional: day and week summaries for the pauses
        w = 'summary %s %s' % (x.get('kind'), x.get('from')); need(x, ['kind', 'from', 'to', 'title', 'text'], w)
        if x.get('kind') not in SUMMARY_KINDS: bad.append(w + ': kind must be one of %s' % ', '.join(SUMMARY_KINDS))
        for sid in x.get('sources', []):
            if x.get('kind') in ('year', 'end', 'leg') and sid not in sources: bad.append(w + ': source %r is not in sources' % sid)
        for k in ('from', 'to'): time_ok(x.get(k), w + '.' + k)
        if isinstance(x.get('from'), str) and isinstance(x.get('to'), str) and x['to'] < x['from']: bad.append(w + ': ends before it starts')
        if x.get('bridge') is not None and not (isinstance(x['bridge'], str) and x['bridge'].strip()): bad.append(w + ': bridge must be text')
    for x in b.get('links', []):   # optional (BP-34): the campaign this battle is part of, or the battles inside this campaign
        if x.get('kind') == 'next' and x.get('course'):   # the last of a chapter leads back to its course page (27 Nov 2026)
            w = 'link to course %s' % x['course']; need(x, ['kind', 'course', 'title', 'url'], w)
            if x.get('playback'): bad.append(w + ': a link to a course names no playback')
            if not str(x.get('url', '')).startswith(('../', 'https://')): bad.append(w + ': url must be relative (../) or https')
            continue
        w = 'link to %s' % x.get('playback'); need(x, ['kind', 'playback', 'title', 'from', 'to'], w)
        if x.get('kind') not in ('battle', 'campaign', 'next', 'previous'): bad.append(w + ': kind must be "battle", "campaign", "next" or "previous"')
        for k in ('from', 'to'): time_ok(x.get(k), w + '.' + k)
        time_ok(x.get('at'), w + '.at', allow_none=True)
        if isinstance(x.get('from'), str) and isinstance(x.get('to'), str) and x['to'][:10] < x['from'][:10]: bad.append(w + ': ends before it starts')
        if x.get('kind') == 'battle' and isinstance(x.get('from'), str) and isinstance(b['time'].get('end'), str) and (
                x['from'][:10] > b['time']['end'][:10] or x['to'][:10] < b['time']['start'][:10]):
            bad.append(w + ': the battle falls outside this playback\'s time')
    for e in b['events']:
        w = 'event %s' % e.get('id'); need(e, ['id', 'start', 'end', 'at', 'name', 'text'], w)
        for k in ('start', 'end', 'at'): time_ok(e.get(k), w + '.' + k)
        if last and isinstance(e.get('at'), str) and len(last) == len(e['at']) and e['at'] < last: bad.append(w + ': events are not in time order')
        last = e.get('at')
        for sid in e.get('steps', []):
            if sid not in step_ids: bad.append(w + ': step %r is not on any track' % sid)
        for sid in e.get('sources', []):
            if sid not in sources: bad.append(w + ': source %r is not in sources' % sid)
        if e.get('box_side') is not None and e['box_side'] not in codes: bad.append(w + ': box_side must be a side code, not %r' % e['box_side'])   # SR-59
    # optional (25 Nov 2026): an orientation's clashes, each tied to an event and drawn in the colour and shape of the side that won it
    ev_ids = {e.get('id') for e in b['events']}; won = codes | {'indecisive'}
    def located(x, w):
        L = x.get('location') or {}
        if L.get('confidence') and L['confidence'] not in LEVELS: bad.append(w + ': location.confidence must be one of %s' % ', '.join(LEVELS))
        if x.get('confidence') and x['confidence'] not in LEVELS: bad.append(w + ': confidence must be one of %s' % ', '.join(LEVELS))
        if x.get('method') and x['method'] not in METHODS: bad.append(w + ': method must be one of %s' % ', '.join(METHODS))
        for sid in x.get('sources', []):
            if sid not in sources: bad.append(w + ': source %r is not in sources' % sid)
    seen = set()
    for c in b.get('clashes', []):
        storm = c.get('kind') in NO_WINNER
        w = 'clash %s' % c.get('id'); need(c, ['id', 'event', 'kind', 'at'] + ([] if storm else ['won_by']), w)
        if c.get('id') in seen: bad.append(w + ': listed twice')
        seen.add(c.get('id'))
        if c.get('event') not in ev_ids: bad.append(w + ': event %r is not in events' % c.get('event'))
        if c.get('kind') not in CLASH_KINDS: bad.append(w + ': kind must be one of %s' % ', '.join(CLASH_KINDS))
        if storm and c.get('won_by') is not None: bad.append(w + ': a %s is won by no side (no won_by)' % c.get('kind'))
        if not storm and c.get('won_by') not in won: bad.append(w + ': won_by must be a side code or "indecisive", not %r' % c.get('won_by'))
        if c.get('kind') == 'capture' and c.get('won_by') == 'indecisive': bad.append(w + ': a capture is won by the side that took the place')
        for k in ('captured_by', 'ships'):
            if c.get(k) and c[k] not in codes: bad.append(w + ': %s must be a side code, not %r' % (k, c[k]))
        if 'at' in c: point_ok(c['at'], w + '.at')
        if c.get('line_to') is not None: point_ok(c['line_to'], w + '.line_to')
        if c.get('ahead') not in (None, True): bad.append(w + ': ahead is true or absent')   # SR-60: the next page's battle, no winner drawn   # 2 Dec 2026: a thin line from the mark to this point
        if c.get('disputed'):
            o = c.get('other') or {}
            if not o.get('text'): bad.append(w + ': disputed, so it needs the other reading (other.text) and its sources')
            if o.get('won_by') and o['won_by'] not in won: bad.append(w + ': other.won_by must be a side code or "indecisive"')
            for sid in o.get('sources', []):
                if sid not in sources: bad.append(w + ': other reading cites %r, which is not in sources' % sid)
        located(c, w)
    # optional (25 Nov 2026): places whose holder changes over time (an orientation's control markers)
    seen = set()
    for p in b.get('places', []):
        w = 'place %s' % p.get('id'); need(p, ['id', 'name', 'kind', 'at'], w)
        if 'control' in p and not isinstance(p['control'], list): bad.append(w + ': control must be a list (left out or empty for a town with no holder on record yet: a plain town mark; 10 Dec 2026)')
        if p.get('id') in seen: bad.append(w + ': listed twice')
        seen.add(p.get('id'))
        if p.get('kind') not in PLACE_KINDS: bad.append(w + ': kind must be one of %s' % ', '.join(PLACE_KINDS))
        if 'at' in p: point_ok(p['at'], w + '.at')
        located(p, w); last = None
        for i, h in enumerate(p.get('control', [])):
            x = '%s control %d' % (w, i + 1); need(h, ['from', 'held_by'], x); time_ok(h.get('from'), x + '.from')
            if h.get('held_by') not in codes | {'contested', 'none'}: bad.append(x + ': held_by must be a side code, "contested" or "none" (no one: razed or left), not %r' % h.get('held_by'))
            if h.get('event') and h['event'] not in ev_ids: bad.append(x + ': event %r is not in events' % h['event'])
            if last and isinstance(h.get('from'), str) and h['from'] < last: bad.append(x + ': control changes are not in time order')
            last = h.get('from'); located(h, x)
    for l in b['labels']:
        need(l, ['text', 'at', 'kind'], 'label %r' % l.get('text'))
        if l.get('kind') not in LABEL_KINDS: bad.append('label %r: unknown kind %r' % (l.get('text'), l.get('kind')))
        box = REG.get(l.get('recon'))
        if box is None and l.get('show') == 'recon' and l.get('kind') == 'area' and not l.get('recon'):   # 27 Dec 2026: an area's name of this page alone, on a map under the
            box = next((g for g in REG.values() if 'at' in l and g[0] <= l['at'][0] <= g[2] and g[1] <= l['at'][1] <= g[3]), None)   # battlefield (Cowpens's SOUTH CAROLINA)
        if 'at' in l and l.get('show') != 'far': point_ok(l['at'], 'label %r' % l.get('text'), box)
        elif 'at' in l and not (isinstance(l['at'], list) and len(l['at']) == 2 and -180 <= l['at'][0] <= 180 and -90 <= l['at'][1] <= 90): bad.append('label %r: not a [longitude, latitude] point' % l.get('text'))
        if l.get('show') and l['show'] not in LABEL_SHOWS: bad.append('label %r: show must be one of %s' % (l.get('text'), ', '.join(LABEL_SHOWS)))
        if l.get('recon') and l['recon'] not in [r.get('id') for r in b.get('reconstructions', [])]: bad.append('label %r: reconstruction %r is not in reconstructions' % (l.get('text'), l['recon']))
    # reconstructed base maps: every feature says what it is, where it came from, how it was read and how sure it is
    packed = re.compile(r'^-?\d+,-?\d+(;-?\d+,-?\d+)+$')
    for r in b.get('reconstructions', []):
        w = 'reconstruction %s' % r.get('id'); need(r, ['id', 'title', 'label', 'about', 'layers', 'features'], w)
        if r.get('sheet') is not None and not (len(r['sheet']) == 4 and r['sheet'][0] < r['sheet'][2] and r['sheet'][1] < r['sheet'][3]): bad.append(w + ': sheet must be [west, south, east, north]')
        lay = {}
        for l in r.get('layers', []):
            x = '%s layer %s' % (w, l.get('id')); need(l, ['id', 'title', 'kind', 'source', 'method', 'confidence'], x); lay[l.get('id')] = l
            if l.get('kind') not in RECON_KINDS: bad.append(x + ': unknown kind %r' % l.get('kind'))
            if l.get('source') not in sources: bad.append(x + ': source %r is not in sources' % l.get('source'))
            if l.get('link') and not str(l['link']).startswith('https://'): bad.append(x + ': link must be an https address')
        seen = set()
        for f in r.get('features', []):
            x = '%s feature %s' % (w, f.get('id')); need(f, ['id', 'layer', 'kind', 'shape', 'at', 'from', 'to', 'source', 'method', 'confidence'], x)
            if f.get('id') in seen: bad.append(x + ': listed twice')
            seen.add(f.get('id'))
            if f.get('layer') not in lay: bad.append(x + ': layer %r is not in layers' % f.get('layer'))
            if f.get('kind') not in RECON_KINDS: bad.append(x + ': unknown kind %r' % f.get('kind'))
            if f.get('shape') not in RECON_SHAPES: bad.append(x + ': unknown shape %r' % f.get('shape'))
            if f.get('method') not in RECON_METHODS: bad.append(x + ': method must be one of %s' % ', '.join(RECON_METHODS))
            if f.get('confidence') not in LEVELS: bad.append(x + ': unknown confidence %r' % f.get('confidence'))
            if f.get('source') not in sources: bad.append(x + ': source %r is not in sources' % f.get('source'))
            for k in ('from', 'to'): time_ok(f.get(k), x + '.' + k)
            if f.get('show') is not None:   # a work that comes on in a phase (2 Dec 2026, the siege of Carthage): only on a phase clock, and it must begin before it ends
                if not (b['time'].get('phases')): bad.append(x + ': show is for a playback on the phase clock (time.phases)')
                if not (isinstance(f['show'], list) and len(f['show']) == 2): bad.append(x + ': show must be [from, to]')
                else:
                    for k, v in zip(('from', 'to'), f['show']): time_ok(v, x + '.show.' + k)
                    if all(isinstance(v, str) for v in f['show']) and not f['show'][0] < f['show'][1]: bad.append(x + ': show ends before it begins')
            if f.get('kind') == 'ink':           # a period map's own ink as a picture (22 Nov 2026): the area is the picture's four corners, from the top-left clockwise
                if f.get('shape') != 'area' or not f.get('file'): bad.append(x + ': an ink picture needs shape "area" (its four corners) and a file')
                elif isinstance(f.get('at'), list) and f['at'] and isinstance(f['at'][0], str) and f['at'][0].count(';') not in (3, 4): bad.append(x + ': the area of an ink picture is its four corners')
                if f.get('from_zoom') is not None and not isinstance(f['from_zoom'], (int, float)): bad.append(x + ': from_zoom must be a number')
                fl = f.get('files')
                if fl is not None and not (isinstance(fl, list) and fl and all(isinstance(q, list) and len(q) == 2 and isinstance(q[0], (int, float)) and isinstance(q[1], str) for q in fl) and [q[0] for q in fl] == sorted(q[0] for q in fl)):
                    bad.append(x + ': files must be [[zoom, file], ...], the smallest picture first')
            if f.get('kind') == 'wood' and f.get('shape') not in ('area', 'areas'): bad.append(x + ': a wood needs shape "area" or "areas"')
            if f.get('kind') == 'marks':         # fine lines in a file of their own, fetched close up (25 Dec 2026): the area is the box they lie in
                if f.get('shape') != 'area' or not re.fullmatch(r'[\w.-]+\.marks\.json', str(f.get('file') or '')): bad.append(x + ': marks need shape "area" (where they are) and a file named <name>.marks.json')
                if f.get('from_zoom') is not None and not isinstance(f['from_zoom'], (int, float)): bad.append(x + ': from_zoom must be a number')
                if folder and f.get('file'):
                    p = os.path.join(folder, f['file'])
                    bad += [x + ': ' + q for q in (marks_problems(open(p, encoding='utf-8').read(), f['at']) if os.path.exists(p) else ['no file %s' % f['file']])]
            if f.get('under') and f['under'] not in [g.get('id') for g in r.get('features', []) if g.get('kind') == 'ink']: bad.append(x + ': under %r names no ink picture' % f.get('under'))
            if f.get('shape') == 'point': point_ok(f.get('at'), x + '.at', REG.get(r.get('id')))
            elif f.get('shape') == 'areas':        # several areas: each a list of packed rings, the outline first
                if not (isinstance(f.get('at'), list) and f['at'] and all(isinstance(a, list) and a and all(isinstance(q, str) and packed.match(q) for q in a) for a in f['at'])): bad.append(x + ': at must be a list of areas, each a list of packed rings')
                else:
                    q = f['at'][0][0].split(';')[0].split(','); point_ok([int(q[0]) / 1e5, int(q[1]) / 1e5], x + '.at', REG.get(r.get('id')))
            elif not (isinstance(f.get('at'), list) and f['at'] and all(isinstance(q, str) and packed.match(q) for q in f['at'])): bad.append(x + ': at must be packed lines (lon,lat;dlon,dlat;...)')
            else:
                q = f['at'][0].split(';')[0].split(','); point_ok([int(q[0]) / 1e5, int(q[1]) / 1e5], x + '.at', REG.get(r.get('id')))
            if f.get('side') and f['side'] not in [sd.get('code') for sd in b.get('sides', [])]: bad.append(x + ': side %r is not a side code' % f.get('side'))
    bad.extend(views_problems(b))
    B = b['base']; need(B, ['credit', 'lines', 'areas'], 'base')
    for l in B.get('lines', []):
        if len(l) != 4 or l[0] not in LINE_KINDS or not re.match(r'^-?\d+,-?\d+(;-?\d+,-?\d+)+$', l[3]): bad.append('base line not understood: %r' % (l[:3],)); break
    for a in B.get('areas', []):
        if len(a) != 3 or a[0] not in AREA_KINDS or not re.match(r'^-?\d+,-?\d+(;-?\d+,-?\d+){2,}$', a[2]): bad.append('base area not understood: %r' % (a[:2],)); break
    return bad


VIEW_LINE_KINDS = ('line', 'heading', 'rule', 'group', 'plain')


def view_ties(b):
    """What a view line's `tie` may name, and what each draws beside: {id: kind}. A clash ('clash'), an event with a clash ('event') or
    without one ('event-bare': nothing on the map to stand beside), a step ('step'), the move into a step that has a route ('route', written
    route:<step id>: the number sits on the route), a plan or a hope ('intent') or, since Fix 11 (15 Dec 2026), a place ('place', written
    place:<place id>: the number stands beside the place's mark; the line needs `at`)."""
    k = {}
    ev_clash = {c.get('event') for c in b.get('clashes', [])}
    for e in b.get('events', []): k[e['id']] = 'event' if e['id'] in ev_clash else 'event-bare'
    for tr in b.get('tracks', []):
        for st in tr.get('steps', []):
            k[st['id']] = 'step'
            if st.get('via'): k['route:' + st['id']] = 'route'   # the move into that row: its number on the route
        for it in tr.get('intents') or []: k[it['id']] = 'intent'
    for c in b.get('clashes', []): k[c['id']] = 'clash'
    for p in b.get('places', []): k['place:' + p['id']] = 'place'   # Fix 11 (15 Dec 2026): beside a place's mark, where no force of the page stands (Cheraw)
    return k


def views_problems(b):
    """A page in views (12 Dec 2026, the HIST 340 Greene lead-up): every numbered line has its mark on the map and every mark its line (a mark
    is made only from a numbered line, so a numbered line must name a tie that can be drawn); a line with no number has no mark; numbers run
    1, 2, 3 ... in each view in the order of its lines; a group line names clashes only; every line but a heading has a source; a view's
    tracks, clashes and places name ones the file has."""
    V = b.get('views')
    if V is None: return []
    bad = []; ties = view_ties(b); tracks = {t['id'] for t in b.get('tracks', [])}; clashes = {c['id'] for c in b.get('clashes', [])}
    places = {p['id'] for p in b.get('places', [])}; bases = {x.get('id') for x in (b.get('playback') or {}).get('bases') or [] if x}
    if not isinstance(V, list) or not V: return ['views: a list of one view or more']
    for i, v in enumerate(V):
        x = 'view %d' % (i + 1)
        for k in ('title', 'from', 'to'):   # a view with no lines (a box of text) has no `lines`
            if k not in v: bad.append('%s: no "%s"' % (x, k))
        for k in ('from', 'to'):
            if not (isinstance(v.get(k), str) and ISO.match(v[k])): bad.append('%s.%s: not a date or time: %r' % (x, k, v.get(k)))
        if isinstance(v.get('from'), str) and isinstance(v.get('to'), str) and len(v['from']) == len(v['to']) and v['from'] > v['to']: bad.append(x + ': it ends before it begins')
        if v.get('base') and v['base'] not in bases: bad.append('%s: base %r is not one of the playback\'s bases' % (x, v['base']))
        if v.get('fit') is not None and not (isinstance(v['fit'], list) and len(v['fit']) == 4 and all(isinstance(q, (int, float)) for q in v['fit'])): bad.append(x + ': fit must be [west, south, east, north]')
        if v.get('center') is not None and not (isinstance(v['center'], list) and len(v['center']) == 2): bad.append(x + ': center must be [longitude, latitude]')
        if v.get('center') is not None and v.get('zoom') is None: bad.append(x + ': a center needs a zoom')
        for k, have in (('tracks', tracks), ('clashes', clashes), ('places', places)):
            for q in v.get(k) or []:
                if q not in have: bad.append('%s: %s names %r, which the file does not have' % (x, k, q))
        fl = v.get('flags')
        if isinstance(fl, list):
            for q in fl:
                if q not in places: bad.append('%s: flags names %r, which is not a place of the file' % (x, q))
        for s_ in v.get('sources', []):
            if s_ not in b.get('sources', {}): bad.append('%s: source %r is not in sources' % (x, s_))
        want = 1
        for L in v.get('lines') or []:
            y = '%s line %s' % (x, L.get('order')); kind = L.get('kind'); num = L.get('number')
            if kind not in VIEW_LINE_KINDS: bad.append('%s: kind %r (line, heading, rule, group or plain)' % (y, kind)); continue
            if not L.get('text'): bad.append(y + ': no text')
            if kind != 'heading' and not L.get('sources'): bad.append(y + ': a line without a source')
            for s_ in L.get('sources', []):
                if s_ not in b.get('sources', {}): bad.append('%s: source %r is not in sources' % (y, s_))
            for q in L.get('tie') or []:
                if q not in ties: bad.append('%s: tie %r is not a clash, event, position or plan of this page' % (y, q))
            if L.get('at') is not None and not (isinstance(L['at'], str) and ISO.match(L['at'])): bad.append('%s.at: not a date or time: %r' % (y, L['at']))
            if num is not None:
                if kind not in ('line', 'group'): bad.append('%s: a number on a %s line (only a plain line or a group line carries a number)' % (y, kind))
                if num != want: bad.append('%s: number %r where %d comes next (numbers run 1, 2, 3 ... in the order of the lines)' % (y, num, want))
                want = (num if isinstance(num, int) else want) + 1
                drawn = [q for q in L.get('tie') or [] if ties.get(q) in ('clash', 'event', 'step', 'route', 'intent', 'place')]
                if kind == 'group':   # 13 Dec 2026 (Greene lead-up Fix 3): a numbered group line is tied to its icons, all of which come on together at its `at`
                    if not drawn: bad.append('%s: a numbered group line is tied to its icons: it names the clashes it stands for (tie)' % y)
                    if L.get('at') is None: bad.append('%s: a numbered group line needs `at`, the moment its icons come on together' % y)
                elif len(drawn) > 1 and all(ties.get(q) == 'place' for q in L['tie']): pass   # Fix 18 (16 Dec 2026): one number at each of several places (the supply line: Salisbury and Oliphant's Mill)
                elif len(drawn) != 1: bad.append('%s: a numbered line needs exactly one tie that is drawn on the map (a clash, an event with a clash, a position, a move or a plan), not %d: its number would have no mark' % (y, len(drawn)))
            if kind == 'group':
                if not L.get('tie'): bad.append(y + ': a group line names the clashes it stands for (tie)')
                for q in L.get('tie') or []:
                    if ties.get(q) not in ('clash', 'event'): bad.append('%s: a group line names clashes only, not %r' % (y, q))
            if kind == 'heading' and L.get('tie'): bad.append(y + ': a heading is tied to nothing')
            if L.get('at') is None and not L.get('tie') and kind == 'line': bad.append(y + ': a line with no tie needs `at` (when it becomes the current line)')
            if L.get('at') is None and any(ties.get(q) == 'place' for q in L.get('tie') or []): bad.append(y + ': a line tied to a place needs `at` (a place has no moment of its own)')
    return bad


def write(battle, path):
    """Check the battle and save it. Refuses to write a file that does not meet the format."""
    battle = clean(dict(battle, format=FORMAT))
    # the lists the format always has, even when a battle has nothing to put in them
    for k in ('units', 'tracks', 'events', 'labels', 'maps'): battle.setdefault(k, [])   # an orientation has no units or tracks
    battle['base'] = dict({'lines': [], 'areas': []}, **battle.get('base', {}))
    battle['base'].setdefault('credit', '')   # an orientation may have no cut of today's ground
    battle = shift_tree(battle, shift)   # a file of BCE dates is checked as the tools carry them (see BCE_SHIFT)
    bad = validate(battle, os.path.dirname(path))
    if bad:
        raise SystemExit('battle file not written, %d problem(s):\n  ' % len(bad) + '\n  '.join(bad[:40]))
    order = ['format', 'id', 'title', 'subtitle', 'record', 'time', 'view', 'playback', 'opening', 'sides', 'nations', 'units', 'tracks', 'events', 'sources', 'labels', 'maps', 'base']
    battle = {k: battle[k] for k in order if k in battle} | {k: v for k, v in battle.items() if k not in order}
    battle = shift_tree(battle, unshift)
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(battle, f, ensure_ascii=False, separators=(',', ':'))
    n = sum(len(t['steps']) for t in battle['tracks'])
    print('%s: %d units, %d tracks, %d steps, %d events, %d maps, %d KB' % (battle['id'], len(battle['units']), len(battle['tracks']), n, len(battle['events']), len(battle['maps']), os.path.getsize(path) // 1024))
    return battle


def used_sources(battle, catalogue, extra=()):
    """The sources a battle file needs: every source its steps, events, units and maps cite, taken from `catalogue`
    ({id: {title, citation, type, url}}), plus any listed in `extra`."""
    want = set(extra)
    for tr in battle.get('tracks', []):
        for st in tr['steps']: want.update(st.get('sources', []))
        for it in tr.get('intents') or []: want.update(it.get('sources', []))
    for e in battle.get('events', []): want.update(e.get('sources', []))
    for u in battle.get('units', []):
        want.update(u.get('sources', []))
        for a in u.get('assignments', []): want.update(a.get('sources', []))
    for m in battle.get('maps', []):
        if m.get('source'): want.add(m['source'])
    for r in battle.get('reconstructions', []):
        want.update(l['source'] for l in r['layers'] if l.get('source')); want.update(f['source'] for f in r['features'] if f.get('source'))
    for c in battle.get('clashes', []):   # an orientation's clashes and places, and its year and closing summaries
        want.update(c.get('sources', [])); want.update((c.get('other') or {}).get('sources', []))
    for p in battle.get('places', []):
        want.update(p.get('sources', []))
        for h in p.get('control', []): want.update(h.get('sources', []))
    for x in battle.get('summaries', []):
        if x.get('kind') in ('year', 'end', 'leg'): want.update(x.get('sources', []))
    for v in battle.get('views') or []:   # a page in views (12 Dec 2026): each view's sources and its lines'
        want.update(v.get('sources', []))
        for L in v.get('lines') or []: want.update(L.get('sources', []))
    missing = sorted(want - set(catalogue))
    assert not missing, 'cited but not in the source list: %s' % missing
    return {k: catalogue[k] for k in sorted(want)}
