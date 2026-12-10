"""N-5 of Morgan's second map review of the Punic Wars (claude/punic-wars-map-review-round2-prompts.md), 9 Dec 2026: show the higher unit
zoomed out and its parts zoomed in; start the Trebia with the armies in column.

Morgan's words: "Start with high-level armies in column, then deploy slowly into small units. For all Punic Wars, echelon level-of-detail by
zoom: overlapping same-side units show as the higher unit when zoomed out and as deployed constituents when zoomed in."
Measured first (Part A, on main bed0d8e): nothing folded at any page's own scales; at the opening bar 15 of 17 marks at the Trebia, 16 of 16
at Zama, 10 of 11 at Cannae overlapped a mark of their own side and were pushed apart into stacks.
His answers (Step 0, 9 Dec 2026): "Overlap over a third"; all Punic battles first, and the other wars a decision to be made (D-111); and for
the Trebia: "If a set of units is starting in a 'camp' or defensive position, then the units should be in a circular position around and
centered on the location of the camp. The unit overlap rule still would apply. This is also called an 'assembly area'. From camp, use one
column mark and its units deploy over phase 3. IF the scale is such that units can each be seen discretely in the column show the units."

What this script does (safe to run again: it finds rows by preset and setting, and by pos_id; new rows are added once):
Sources and notes.xlsx, Playback presets (punic-wars):
  levels.overlap 0.33       SR-69: same-side marks overlapping by more than a third of a mark fold into their army's mark (battle pages)
  levels.swap_seconds 0.7   the slide between the parts and the army's mark
Punic Wars.xlsx, Positions (the Trebia only):
  two new optional columns, phase_from_share and phase_to_share (0 to 1 of a phase: a row that begins or ends part of the way through it);
  the camp rows: the Roman army's six bodies in phase 1 (PW-TR01 to 06) and Hannibal's nine in phases 1 and 2 (PW-TR09 to 17) set on a ring
    of 450 m round the camp's drawn point (its label), each a point;
  the Roman column: the phase 2 rows (PW-TR19 to 24) set in file along one line from the camp, over the river, to the west bank, horse at
    the head, then the javelin men, then the foot (the order Polybius 3.72.1-3 gives for their going out), 350 m apart;
  the Carthaginian column: nine new rows PW-TR73 to 81, the first 0.3 of phase 3, in file from the camp toward the place of the line, the
    light troops at the head (Polybius 3.72.8: thrown out to cover the advance), then the line's bodies from left to right, 200 m apart;
  the lines: the phase 3 rows of both armies (PW-TR25 to 39) begin at 0.85 of phase 3, so each body deploys from the column over the phase.
  Every row it writes is inferred, low; no source gives where a body stood in a camp, the order of either army's march, or how the columns
  were drawn up, and each row's coordinate_basis says so. No rating is raised; no other battle's data changes.

Then: python3 tools/export_battles.py; python3 tools/build.py; python3 tools/export_battles.py --check; python3 tools/consistency_check.py."""
import math, os, openpyxl
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = os.path.join(ROOT, 'data', 'WarMapper battle data')
WHY = ('Morgan, 9 Dec 2026 (N-5 of the second map review, levels by zoom; Step 0: "Overlap over a third", all Punic battles; the Trebia '
       'from camp in column, deploying over phase 3). Measured before: at the opening bar most marks of each side overlapped one of their own '
       'and were pushed apart into stacks; nothing folded at any page\'s own scales')
PRESETS = [
    ('punic-wars', 'levels.overlap', 0.33,
     'SR-69, on a battle page (not an orientation): units of one side whose marks overlap by more than this share of a mark are drawn as the '
     'highest unit they share (the army), one mark with its name, "(n bodies)" when only some of its parts are in the group; their lines stay. '
     'Zooming in, or the parts moving apart, brings them out again. A part a box is about, and the part picked, stay out'),
    ('punic-wars', 'levels.swap_seconds', 0.7,
     'SR-69: seconds of the wall clock over which parts slide into their army\'s mark or out of it; the clock is never held for it'),
]
RCAMP = (44.91819, 9.61771)   # "Roman camp (possible site)", the Trebia's label
CCAMP = (44.98807, 9.54343)   # "Hannibal's camp (possible site)"
RING_M = 450
ROMAN_RING = ['PW-TR01', 'PW-TR06', 'PW-TR02', 'PW-TR03', 'PW-TR04', 'PW-TR05']   # horse (right), horse (left), javelin men, right, centre, left
CAR_RING = ['PW-TR15', 'PW-TR16', 'PW-TR09', 'PW-TR11', 'PW-TR10', 'PW-TR12', 'PW-TR13', 'PW-TR17', 'PW-TR14']
ROMAN_COL = ['PW-TR19', 'PW-TR20', 'PW-TR21', 'PW-TR22', 'PW-TR23', 'PW-TR24']   # head first: RCVR, RCVL, RLT, RRW, RCEN, RLW
CAR_COL = [('PW-TR73', 'PW-TR-CLTL'), ('PW-TR74', 'PW-TR-CLTR'), ('PW-TR75', 'PW-TR-CCVL'), ('PW-TR76', 'PW-TR-ELL'), ('PW-TR77', 'PW-TR-CINL'),
           ('PW-TR78', 'PW-TR-CCEN'), ('PW-TR79', 'PW-TR-CINR'), ('PW-TR80', 'PW-TR-ELR'), ('PW-TR81', 'PW-TR-CCVR')]   # head first
LINES = ['PW-TR%02d' % i for i in range(25, 40)]
RING_BASIS = ('N-5 (9 Dec 2026): drawn on a ring of 450 m round the camp\'s drawn point, the army\'s assembly area, as Morgan asked for '
              'a force that starts in camp ("in a circular position around and centered on the location of the camp"). No source gives '
              'where each body stood in the camp; the ring\'s size is chosen for drawing. Zoomed out, the bodies fold into the army\'s mark (SR-69).')
RCOL_BASIS = ('N-5 (9 Dec 2026): set in file along one line from the camp, over the river, to the west bank: the horse at the head, then '
              'the javelin men, then the foot, the order in which Polybius (3.72.1-3) has them go out. No source gives where they crossed or '
              'how the column was drawn up; the 350 m between bodies is chosen for drawing. Zoomed out, the column is one mark (SR-69).')
CCOL_BASIS = ('N-5 (9 Dec 2026): Polybius (3.72.8) has Hannibal lead out his whole army once the Romans had crossed, the spearmen and '
              'slingers thrown out ahead to cover the advance, and draw it up about eight stades from the camp. No source gives the order '
              'of march or how the column was drawn up: drawn in file along the straight line from the camp toward the middle of the line, '
              'the light troops at the head, then the line\'s bodies from its left to its right, 200 m apart (chosen for drawing). Zoomed out, '
              'the column is one mark (SR-69).')
LINE_NOTE = ('N-5 (9 Dec 2026): reached at 0.85 of phase 3 (phase_from_share), so the body deploys from the column over the phase, as Morgan '
             'asked ("its units deploy over phase 3"); the place is unchanged.')


def off(c, north_m, east_m):
    return (round(c[0] + north_m / 111132.0, 5), round(c[1] + east_m / (111320.0 * math.cos(math.radians(c[0]))), 5))


def ring(c, n, start_deg=315):
    """n points on the ring round c, clockwise from start_deg (degrees from north: 315 is north-west)."""
    out = []
    for i in range(n):
        a = math.radians(start_deg + 360.0 * i / n)
        out.append(off(c, RING_M * math.cos(a), RING_M * math.sin(a)))
    return out


def along(path, spacing, n):
    """n points along path (lat, lon), from its first point, spacing metres apart."""
    xy = [((p[1] - path[0][1]) * 111320.0 * math.cos(math.radians(path[0][0])), (p[0] - path[0][0]) * 111132.0) for p in path]
    out = []
    for i in range(n):
        want = spacing * i; acc = 0
        for j in range(1, len(xy)):
            d = math.hypot(xy[j][0] - xy[j - 1][0], xy[j][1] - xy[j - 1][1])
            if acc + d >= want or j == len(xy) - 1:
                f = min(1, (want - acc) / d) if d else 0
                x = xy[j - 1][0] + (xy[j][0] - xy[j - 1][0]) * f; y = xy[j - 1][1] + (xy[j][1] - xy[j - 1][1]) * f
                out.append(off(path[0], y, x)); break
            acc += d
    return out


def presets():
    P = os.path.join(D, 'Sources and notes.xlsx'); wb = openpyxl.load_workbook(P); ws = wb['Playback presets']; C = {c.value: i + 1 for i, c in enumerate(ws[1])}
    for preset, key, val, what in PRESETS:
        have = {(ws.cell(r, C['preset']).value, ws.cell(r, C['setting']).value): r for r in range(2, ws.max_row + 1)}
        r = have.get((preset, key))
        if r is None:
            mine = [x for (p, _), x in have.items() if p == preset]
            r = (max(mine) + 1) if mine else ws.max_row + 1; ws.insert_rows(r)
        for k, v in (('preset', preset), ('setting', key), ('value', val), ('what it does', what), ('why', WHY)): ws.cell(r, C[k], v)
        print('preset %s: %s = %s' % (preset, key, val))
    wb.save(P)


def positions():
    P = os.path.join(D, 'Punic Wars.xlsx'); wb = openpyxl.load_workbook(P); ws = wb['Positions']
    C = {c.value: i + 1 for i, c in enumerate(ws[1])}
    for col in ('phase_from_share', 'phase_to_share'):
        if col not in C:
            ws.cell(1, ws.max_column + 1, col); C[col] = ws.max_column
    R = {ws.cell(r, 1).value: r for r in range(2, ws.max_row + 1) if ws.cell(r, 1).value}
    def put(pid, lat, lon, basis, activity=None):
        r = R[pid]
        ws.cell(r, C['geometry'], 'point'); ws.cell(r, C['lat'], lat); ws.cell(r, C['lon'], lon)
        ws.cell(r, C['line_end_lat']).value = None; ws.cell(r, C['line_end_lon']).value = None   # (cell(r, c, None) would leave the old value)
        b = ws.cell(r, C['coordinate_basis']).value or ''
        if 'N-5 (9 Dec 2026)' in b: b = b[:b.index('N-5 (9 Dec 2026)')].rstrip()
        ws.cell(r, C['coordinate_basis'], (b + ' ' if b else '') + basis)
        if activity: ws.cell(r, C['activity'], activity)
        for k in ('position_method', 'overall_confidence', 'coordinate_confidence'):
            assert ws.cell(r, C[k]).value in ('inferred', 'low'), (pid, k, ws.cell(r, C[k]).value)
        print('%s: %.5f, %.5f' % (pid, lat, lon))
    for pid, (la, lo) in zip(ROMAN_RING, ring(RCAMP, len(ROMAN_RING))): put(pid, la, lo, RING_BASIS)
    for pid, (la, lo) in zip(CAR_RING, ring(CCAMP, len(CAR_RING), 90)): put(pid, la, lo, RING_BASIS)
    # the Roman column, head first: from the west bank back over the river (crossed at about 44.952 N on the drawn Trebia) to the camp
    rpath = [(44.958, 9.5885), (44.952, 9.594), off(RCAMP, RING_M * math.cos(math.radians(315)), RING_M * math.sin(math.radians(315)))]
    for pid, (la, lo) in zip(ROMAN_COL, along(rpath, 350, len(ROMAN_COL))): put(pid, la, lo, RCOL_BASIS, 'In column, crossing the Trebia')
    # the Carthaginian column, head first: 2 km from the camp toward the middle of the line (PW-TR34), back to the camp's ring
    tgt = (44.96959, 9.56565); dn = (tgt[0] - CCAMP[0]) * 111132.0; de = (tgt[1] - CCAMP[1]) * 111320.0 * math.cos(math.radians(CCAMP[0])); L = math.hypot(dn, de)
    head = off(CCAMP, dn / L * 2000, de / L * 2000); tail = off(CCAMP, dn / L * RING_M, de / L * RING_M)
    cpts = along([head, tail], 200, len(CAR_COL))
    tmpl = R['PW-TR78'] if 'PW-TR78' in R else R['PW-TR34']   # the phase 3 row of the centre, for the columns this script does not set
    for (pid, unit), (la, lo) in zip(CAR_COL, cpts):
        if pid not in R:
            r = ws.max_row + 1; R[pid] = r
            for c in range(1, ws.max_column + 1):
                v = ws.cell(tmpl, c).value
                if isinstance(v, str) and v.startswith('='): v = v.replace(str(tmpl), str(r))
                ws.cell(r, c, v)
            ws.cell(r, 1, pid); ws.cell(r, C['unit_id'], unit)
            for k in [k for k in C if k.startswith('changed in') or k.startswith('check:') or k in ('your_review_v1',)]: ws.cell(r, C[k]).value = None
        r = R[pid]
        vals = {'activity': 'Marching out of camp in column', 'place_description': "Between Hannibal's camp and the place where his line formed",
                'time_basis': 'No hour is in any source read. Placed by phase (SR-45): the first part of phase 3, after the Romans had crossed '
                              '(Polybius 3.72.8), before the line forms.',
                'phase_from': 'PH-PW-TR3', 'phase_to': 'PH-PW-TR3', 'phase_from_share': None, 'phase_to_share': 0.3,
                'coord_source': 'estimate', 'coord_precision_m': 3000, 'coordinate_confidence': 'low', 'position_method': 'inferred',
                'overall_confidence': 'low', 'source_ids': 'S196', 'source_pages': 'S196 3.72.8',
                'source_wording': 'Polybius 3.72.8: once the Romans had crossed, Hannibal threw out his spearmen and slingers to cover the '
                                  'advance and led out his whole army, drawing it up about eight stades from the camp.',
                'cross_checked_by': None, 'notes': 'New in N-5 (9 Dec 2026): the army in column between its camp and its line.',
                'review_status': 'Needs review', 'reviewer_notes': None, 'callout': None, 'via': None, 'moves_along_line': None,
                'show_from': None, 'show_to': None, 'date_precision': 'month', 'season': None}
        for k, v in vals.items():
            if k in C: ws.cell(r, C[k]).value = v
        put(pid, la, lo, CCOL_BASIS)
    for pid in LINES:
        r = R[pid]; ws.cell(r, C['phase_from_share'], 0.85)
        n = ws.cell(r, C['notes']).value or ''
        if 'N-5 (9 Dec 2026)' not in n: ws.cell(r, C['notes'], (n + ' ' if n else '') + LINE_NOTE)
    print('lines PW-TR25 to 39: phase_from_share 0.85')
    # each new column row goes into its track's rows, after the camp row and before the line
    wt = wb['Tracks']; T = {c.value: i + 1 for i, c in enumerate(wt[1])}
    for pid, unit in CAR_COL:
        for r in range(2, wt.max_row + 1):
            if wt.cell(r, T['playback_id']).value == 'trebia' and wt.cell(r, T['track_id']).value == unit:
                rows = [x.strip() for x in str(wt.cell(r, T['rows']).value).split(';')]
                if pid not in rows:
                    camp = [x for x in rows if x in CAR_RING][0]; rows.insert(rows.index(camp) + 1, pid)
                    wt.cell(r, T['rows'], '; '.join(rows))
                print('track %s: %s' % (unit, wt.cell(r, T['rows']).value))
    wb.save(P)


if __name__ == '__main__':
    presets(); positions()
