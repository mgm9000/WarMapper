"""Shared by the row files of Sessions 10 and 11 (1 Dec 2026): the frame of each field, and the builders of Units and Positions rows.
See pipeline/punic_ch2_battles_2026_12_01.py."""
import math

CAMP, TODAY, REV = 'PUN2', '2026-12-01', 'Needs review'
ROM, CAR = 'PUN-ROM', 'PUN-CAR'
POLY, SHUCK, GOLD, LIVY, LOEB, LAZ, DEM, HEND = 'S196', 'S217', 'S199', 'S202', 'S227', 'S226', 'S185', 'S206'
NOHOUR = 'No hour is in any source read: the row is placed by phase, in the order Polybius and Livy tell it (SR-45).'


def frame(lat0, lon0, bearing):
    """(x, y) in km -> (lat, lon): x along the bearing, y to its right."""
    b = math.radians(bearing); kx = 111.32 * math.cos(math.radians(lat0))
    def f(x, y):
        e = x * math.sin(b) + y * math.cos(b); n = x * math.cos(b) - y * math.sin(b)
        return (round(lat0 + n / 110.9, 5), round(lon0 + e / kx, 5))
    return f


FT = frame(44.975, 9.572, 270)    # the Trebia: x to the west (the Roman advance, toward Hannibal's camp), y to the north
FC = frame(41.3225, 16.186, 180)  # Cannae: x to the south (the Roman front), y to the west (toward the river)
FM = frame(43.770, 13.027, 270)   # the Metaurus: x to the west (the Roman pursuit, up the river), y to the north (toward the river)
FZ = frame(36.135, 8.680, 90)     # Zama: x to the east (the Roman front, toward Hannibal), y to the south

BATTLES = {
    'TREBIA': dict(pb='trebia', code='TR', ph='PH-PW-TR%d', first='-0217-12-01', last='-0217-12-31', precision='month', season=None, recon='trebia-218', at=FT(0, 0), index='PN-B-TREBIA', F=FT),
    'CANNAE': dict(pb='cannae', code='CN', ph='PH-PW-CN%d', first='-0215-08-02', last='-0215-08-02', precision='day', season=None, recon='cannae-216', at=FC(0, 0), index='PN-B-CANNAE', F=FC),
    'METAURUS': dict(pb='metaurus', code='ME', ph='PH-PW-ME%d', first='-0206-06-22', last='-0206-06-22', precision='day', season=None, recon='metaurus-207', at=FM(0, 0), index='PN-B-METAURUS', F=FM),
    'ZAMA': dict(pb='zama', code='ZA', ph='PH-PW-ZA%d', first='-0201-01-01', last='-0201-12-31', precision='year', season=None, recon='zama-202', at=FZ(0, 0), index='PN-B-ZAMA', F=FZ),
}

POS = []; UNITS = []; TRACKS = {}; WORD = {}; DRAWN = {}; ROUTES = []; _n = {}


def U(bid, key, name, label, side, branch, ech, notes, cmd, strength, src, wording, pages, cross, parent=None, hide=None, loose=None, draw=True):
    """One unit of a battle's order of battle, with the wording, pages and cross-check every one of its position rows carries."""
    uid = 'PW-%s-%s' % (BATTLES[bid]['code'], key)
    UNITS.append((uid, name, label, side, 'Rome' if side == ROM else 'Carthage', ech, src, notes, parent and 'PW-%s-%s' % (BATTLES[bid]['code'], parent), cmd, strength, src, bid, branch))
    WORD[uid] = (src, wording, pages, cross)
    if draw: TRACKS[uid] = (hide, loose)
    return uid


def P(bid, key, ph, activity, place, geom, extra='', method='inferred', conf='low', prec=1500, cconf='low', csrc='estimate', via=None, callout=None, notes=None, wording=None, pages=None):
    """One Positions row. `ph` is (first phase, last phase) or one phase; `geom` a (lat, lon) or a pair of them; `via` the bends of a line.
    The source wording, pages and cross-check are the unit's own (U), unless the row gives its own."""
    B = BATTLES[bid]; uid = 'PW-%s-%s' % (B['code'], key); src, w, pg, cross = WORD[uid]
    if isinstance(ph, int): ph = (ph, ph)
    line = isinstance(geom[0], tuple); a, b = (geom if line else (geom, None))
    _n[bid] = _n.get(bid, 0) + 1; pid = 'PW-%s%02d' % (B['code'], _n[bid])
    POS.append(dict(pos_id=pid, campaign_id=CAMP, battle_id=bid, unit_id=uid, start_earliest=None, start_latest=None, end_earliest=None, end_latest=None, time_basis=NOHOUR, activity=activity,
                    place_description=place, geometry='line' if line else 'point', lat=a[0], lon=a[1], line_end_lat=b[0] if b else None, line_end_lon=b[1] if b else None,
                    via='; '.join('%.5f, %.5f' % v for v in via) if via else None, coord_source=csrc, coord_precision_m=prec, coordinate_basis=(DRAWN[bid] + ' ' + extra).strip(), coordinate_confidence=cconf,
                    source_ids=src, source_wording=wording or w, position_method=method, overall_confidence=conf, notes=notes, review_status=REV, source_pages=pages or pg, cross_checked_by=cross,
                    phase_from=B['ph'] % ph[0], phase_to=B['ph'] % ph[1], date_precision=B['precision'], season=B['season'], callout=callout))
    return pid


def ln(F, x, y0, y1): return (F(x, y0), F(x, y1))          # a line across the front: at x, from y0 to y1
def along(F, y, x0, x1): return (F(x0, y), F(x1, y))       # a line along the direction of advance: at y, from x0 to x1


def events(bid, rows):
    """[(phase, name, summary, source ids, label)] -> the Events rows: each event names the position rows that begin in its phase."""
    B = BATTLES[bid]; out = []
    for ph, name, summary, src, label in rows:
        ids = [p['pos_id'] for p in POS if p['battle_id'] == bid and p['phase_from'] == B['ph'] % ph]
        out.append(('PWE-%s%d' % (B['code'], ph), bid, ph, name, summary, '; '.join(ids), src, label))
    return out


def RT(bid, key, n, a, b, pts, src, wording, notes):
    """One Routes row: the way a body is drawn going from position row `a` to row `b`, through `pts`."""
    B = BATTLES[bid]
    ROUTES.append({'route_id': 'RPW-%s%d' % (B['code'], n), 'campaign_id': CAMP, 'battle_id': bid, 'unit_id': 'PW-%s-%s' % (B['code'], key), 'kind': 'land', 'start': None, 'end': None, 'from_pos_id': a, 'to_pos_id': b,
                   'waypoints (lat, lon; ...)': '; '.join('%.5f, %.5f' % p for p in pts), 'source_ids': src, 'source_wording': wording, 'confidence': 'low', 'notes': notes, 'playback': 'yes'})
