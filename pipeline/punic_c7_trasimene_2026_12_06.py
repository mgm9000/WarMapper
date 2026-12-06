"""C-7 (6 Dec 2026, Sonnet): `trasimene`, TS1 and TS2 of Morgan's review of Chapter 2 (claude/punic-wars-map-review-ch2-prompts.md).
Safe to run any number of times: rows are found by id; a setting is written where it stands or added once.

TS1, the camera plan. The page opened at a 1 km bar on the field, held there throughout, and the Roman camp stood at the edge of the screen.
Morgan: open centred on Lake Trasimene at 5 km with phase 1 (the evening before: both camps) as the opening state, not yet deployed; then each
phase shows its own deployment; and the convention of this review for the land battles: open at the plan's scale, ease in slowly while the
armies come out of camp and form. Two keyframes (SR-54): 5 km on the lake from the opening, so both camps stand in view; an ease of 22 s to
2 km on the ambush ground from the middle of phase 1, so the bar settles as the night's moves (phase 2) end and the column sets out (phase 3).
`groups` is 0.004 (was 0.012), as at the Trebia and Ecnomus, so that a phone at the 5 km opening still draws both sides.
Looked at in the data first (nothing to change): at phase 1 no body is in its ambush place. The Libyans and Iberians (PW-TS04) stand in their
camp across the way, in sight, which is their place in Polybius 3.83.2; the light troops (PW-TS05) halt on the plain at Torricella, 115 m from where
they come down in phase 4 (PW-TS20) but 2.3 km from the ridge where they lie in phase 2 (PW-TS09); the Celts and the cavalry (PW-TS06 to 08) halt
below the camp and are 3 to 4 km from the hills they hide on (PW-TS09 to 12).

TS2, the Romans' movement. The prompt said PW-TS13 to 15 have no route. They have: RPW-TS1 to 3 (from each camp row to the column's place, along the
shore track the rows were laid on), and the page plays them: in phase 3 the three bodies march 9.5 km in the first 25 minutes of the phase, about 7 s
of play. What has no route is phase 4: PW-TS16 to 18 are reached from PW-TS13 to 15 by a straight chord on the phase clock. Three routes added:
RPW-TS6 (PW-TS13 to PW-TS16, the van), RPW-TS7 (PW-TS14 to PW-TS17, the main body), RPW-TS8 (PW-TS15 to PW-TS18, the rear), each along the shore
track (the line P-6 laid the rows on: 250 m inland of today's shore, then up the little valley behind Torricella), between the two places' centres.
The reconstruction `trasimene-217` has no road (its layers are the lake and the streams) and the regional map's roads (Itiner-e) are not drawn here,
so the basis says the line is the shore. No position row moved. Routes of Routes `battle_id` TRASIMENE are hand-drawn courses (SR-56 leaves them to
the method's non-use); `route_method` relief and a basis are written on the new rows so the check has its reason, inferred, low.
"""
import json, math, os, openpyxl

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W = os.path.join(ROOT, 'data', 'WarMapper battle data', 'Punic Wars.xlsx')
PB = 'trasimene'
WHO = 'Added by Claude (Sonnet 5.5) in C-7, 6 Dec 2026'
WHY = "Morgan's map review of Chapter 2 (TS1, TS2); C-7 (6 Dec 2026)"

# the shore track P-6 laid the rows on (pipeline/punic_p6_trasimene_rows_2026_12_03.py): lat, lon from the west end of the Tuoro plain to Torricella, then up the valley
TRACK = [(43.18666, 12.03), (43.18547, 12.03313), (43.18812, 12.03867), (43.18911, 12.04453), (43.19215, 12.05259), (43.19237, 12.06851), (43.19109, 12.07173), (43.1891, 12.07447), (43.18983, 12.07519),
         (43.19249, 12.07517), (43.19534, 12.07674), (43.19653, 12.0792), (43.19654, 12.08409), (43.1939, 12.08815), (43.19482, 12.08934), (43.19562, 12.09277), (43.19492, 12.09616), (43.19506, 12.09978),
         (43.19341, 12.10783), (43.19191, 12.1101), (43.19175, 12.11307), (43.19074, 12.11575), (43.18944, 12.11734), (43.19152, 12.12045), (43.19185, 12.12774), (43.19085, 12.13111), (43.18771, 12.13345),
         (43.18516, 12.13829), (43.1859, 12.1405), (43.18588, 12.1453), (43.18423, 12.15084), (43.1844, 12.15503), (43.18389, 12.15799), (43.18282, 12.16067), (43.1804, 12.16331), (43.18112, 12.166),
         (43.18137, 12.17079), (43.18106, 12.17625), (43.17968, 12.17935), (43.17821, 12.18165), (43.17178, 12.18717), (43.16406, 12.19034),
         (43.1612, 12.1905), (43.1590, 12.1925), (43.1570, 12.1960), (43.1553, 12.1995), (43.1546, 12.2022)]
KX, KY = 111.32 * math.cos(math.radians(43.17)), 110.9
XY = [((lo - 12.0) * KX, (la - 43.0) * KY) for la, lo in TRACK]
CUM = [0.0]
for a, b in zip(XY, XY[1:]): CUM.append(CUM[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))


def at(s):
    s = max(0.0, min(CUM[-1], s)); i = max(k for k in range(len(CUM) - 1) if CUM[k] <= s) if s < CUM[-1] else len(CUM) - 2
    a, b = XY[i], XY[i + 1]; t = (s - CUM[i]) / (CUM[i + 1] - CUM[i])
    return (round(43.0 + (a[1] + (b[1] - a[1]) * t) / KY, 5), round(12.0 + (a[0] + (b[0] - a[0]) * t) / KX, 5))


def project(lat, lon):
    """Distance along the track (km) of the track's nearest point to (lat, lon)."""
    x, y = (lon - 12.0) * KX, (lat - 43.0) * KY; best = (1e9, 0.0)
    for i in range(len(XY) - 1):
        (x0, y0), (x1, y1) = XY[i], XY[i + 1]; dx, dy = x1 - x0, y1 - y0; L2 = dx * dx + dy * dy
        t = max(0.0, min(1.0, ((x - x0) * dx + (y - y0) * dy) / L2)) if L2 else 0.0
        d = math.hypot(x - (x0 + t * dx), y - (y0 + t * dy))
        if d < best[0]: best = (d, CUM[i] + t * math.sqrt(L2))
    return best[1]


def centre_of(lat, lon, via, end):
    pts = [(lat, lon)] + [tuple(float(v) for v in q.split(',')) for q in str(via or '').split(';') if q.strip()] + ([end] if end else [])
    return sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)


ROUTES = [  # id, unit, from, to
    ('RPW-TS6', 'PW-TS-RVAN', 'PW-TS13', 'PW-TS16', 'the van, on up past Torricella and into the little valley'),
    ('RPW-TS7', 'PW-TS-RMAIN', 'PW-TS14', 'PW-TS17', 'the main body, on along the shore through the narrows to the plain at Torricella'),
    ('RPW-TS8', 'PW-TS-RREAR', 'PW-TS15', 'PW-TS18', 'the rear, on along the shore past Passignano into the narrows'),
]
WORDING = ('Polybius 3.84.1: the signal came when most of the column was inside the valley and the head of it was in contact with Hannibal. '
           '3.84.2-5: the Romans were attacked from the front, the rear and the flanks at once. Livy 22.4.5-7: the signal was given, and the attack came out of the mist everywhere.')
BASIS = ("Drawn by hand along the shore track the rows were laid on (the shore of the elevation tiles' lake, 250 m inland of it, then up the valley behind "
         "Torricella; P-6, 3 Dec 2026). The reconstruction trasimene-217 draws no road (its layers are the lake and the streams), so the line is the shore, not a road. "
         "No source gives the way; inferred, low.")
KF = [  # at, centre, scale_km, ease_seconds, what
    ('phase:1', '43.150, 12.125', 5, 3,
     'The page opens at 5 km on Lake Trasimene with both camps in view, the armies not yet out: phase 1, the evening before (TS1; Morgan\'s opening for the land battles)'),
    ('phase:1+30', '43.172, 12.130', 2, 22,
     'From the middle of phase 1 the camera eases in slowly to 2 km on the ambush ground, as the night\'s moves (phase 2) end and the column sets out (phase 3) (TS1)'),
]
GROUPS = [{'side': 'ROM', 'below': 0.004, 'label': 'Roman army', 'echelon': 'army'},
          {'side': 'CAR', 'below': 0.004, 'label': "Hannibal's army", 'echelon': 'army'}]


def main():
    wb = openpyxl.load_workbook(W)

    def heads(ws): return {c.value: i + 1 for i, c in enumerate(ws[1]) if c.value}

    def find(ws, H, key, val):
        return next((r for r in range(2, ws.max_row + 1) if ws.cell(r, H[key]).value == val), None)

    def put_row(ws, H, r, vals):
        for k, v in vals.items():
            if k in H: ws.cell(r, H[k]).value = v

    ws = wb['Positions']; HP = heads(ws); cen = {}
    for pid in ('PW-TS13', 'PW-TS14', 'PW-TS15', 'PW-TS16', 'PW-TS17', 'PW-TS18'):
        r = find(ws, HP, 'pos_id', pid); assert r, pid
        end = (ws.cell(r, HP['line_end_lat']).value, ws.cell(r, HP['line_end_lon']).value)
        cen[pid] = centre_of(float(ws.cell(r, HP['lat']).value), float(ws.cell(r, HP['lon']).value), ws.cell(r, HP['via']).value,
                             (float(end[0]), float(end[1])) if end[0] not in (None, '') else None)
    ws = wb['Routes']; H = heads(ws)
    for rid, unit, a, b, what in ROUTES:
        sa, sb = project(*cen[a]), project(*cen[b]); n = max(1, int(round((sb - sa) / 0.45)))
        pts = [at(sa + (sb - sa) * k / n) for k in range(n + 1)]
        r = find(ws, H, 'route_id', rid) or ws.max_row + 1
        put_row(ws, H, r, {'route_id': rid, 'campaign_id': 'PUN2', 'battle_id': 'TRASIMENE', 'unit_id': unit, 'kind': 'land', 'from_pos_id': a, 'to_pos_id': b,
                           'waypoints (lat, lon; ...)': '; '.join('%.5f, %.5f' % p for p in pts), 'source_ids': 'S196; S227; S226', 'source_wording': WORDING,
                           'confidence': 'low', 'playback': 'yes', 'route_method': 'relief', 'route_basis': BASIS,
                           'notes': 'The move of ' + what + ', from the column\'s place in phase 3 to its place in phase 4 (%.1f km along the track). %s (TS2, "give each a route along the shore"). The speed is the phase clock\'s, not a march pace.' % (sb - sa, WHO)})
        print('Routes %s: %s to %s, %d points, %.1f km along the track (s %.1f to %.1f)' % (rid, a, b, len(pts), sb - sa, sa, sb))

    ws = wb['Playback settings']; H = heads(ws)

    def put(key, val, what=None, why=None):
        r = next((x for x in range(2, ws.max_row + 1) if ws.cell(x, H['playback_id']).value == PB and ws.cell(x, H['setting']).value == key), None)
        if r is None:
            r = max(x for x in range(2, ws.max_row + 1) if ws.cell(x, H['playback_id']).value == PB) + 1; ws.insert_rows(r)
            ws.cell(r, H['playback_id'], PB); ws.cell(r, H['setting'], key)
        ws.cell(r, H['value'], val)
        if what: ws.cell(r, H['what it does'], what)
        if why: ws.cell(r, H['why'], why)
    for i, (when_, c, km, ease, what) in enumerate(KF, 1):
        put('camera.keyframes.%d.at' % i, when_, what, WHY)
        put('camera.keyframes.%d.centre' % i, c)
        put('camera.keyframes.%d.scale_km' % i, km)
        put('camera.keyframes.%d.ease_seconds' % i, ease)
    put('groups', json.dumps(GROUPS), 'Zoomed right out (below this many screen pixels to a metre) each side is one symbol; a body named in except keeps its own symbol',
        WHY + ': at the plan\'s 5 km opening a phone shows the same ground in fewer pixels, so each side is kept as its own bodies (was 0.012 for both sides, Session 22).')
    print('Playback settings: %d keyframes, groups' % len(KF))
    wb.save(W)


if __name__ == '__main__':
    main()
