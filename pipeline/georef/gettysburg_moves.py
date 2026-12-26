"""Where the units read off Bachelder's Gettysburg sheets stand on the true ground (Prompt 5 of claude/gettysburg-recon-prompts.md, 26 Dec 2026). Changes no battle data.

  python3 pipeline/georef/gettysburg_moves.py             prints the list and writes gettysburg_moves.csv
  python3 pipeline/georef/gettysburg_moves.py --readings  first makes gettysburg_readings.csv again (only from Positions.csv as it stood before the move)

gettysburg_readings.csv is the record: for every position read off a Bachelder sheet, the pixels it was read at, in pixels of the first-day scan (7,814 x 9,310), and its old place. A pixel is carried to Warren's sheet
and to the ground by gettysburg_warren_fits.py; no average shift is used. If the fit is ever improved, this file is all that is needed to move the units again.

  read_px    the reading of November 2026. Taken from where it was written down (gettysburg_day1_picks.txt, gettysburg_day1_rows.py, the Georeference sheet, gettysburg_day2_fit.json); "from the row": worked back
             from the row's own coordinates, which were made with the old fit and nothing else (good to half a metre).
  again_px   the same bars read again on 26 Dec 2026 off the full scan, where the November reading misses them. All 110 readings were laid back over the scans and looked at; the 55 that looked off or were
             doubtful (AGAIN, AGAIN_2) were read again; of those, the rows whose reading lies more than 40 m from its bars (the mean of 21 places along the line; 40 m is what the rows claim) take the new one.
FOLLOW: rows that only repeat a row read off the map, and go where it goes.
"""
import csv, json, math, os, re, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); sys.path.insert(0, HERE)
import gettysburg_georef as OLD, gettysburg_warren_fits as W
ACW = os.path.join(ROOT, 'data', 'WarMapper battle data', 'csv', 'U.S. Civil War'); READINGS = os.path.join(HERE, 'gettysburg_readings.csv')
FOLLOW = {'P16': 'P15', 'P111': 'P20', 'P143': 'P38', 'P144': 'P38', 'P145': 'P79'}
SIDES = 'N NE E SE S SW W NW'.split(); LIMIT = 40
# read again 26 Dec 2026: first-day scan pixels, in the order of the row
AGAIN = {
    'P39': [(3764, 3729), (3730, 3870), (3705, 3975)], 'P40': [(5459, 3279)], 'P41': [(4095, 4139)], 'P45': [(3460, 2936), (3539, 2795), (3618, 2643)], 'P48': [(3688, 2682), (3805, 2653), (3779, 2814)],
    'P50': [(3868, 3421)], 'P54': [(3891, 2790), (3860, 2950), (3790, 3180)], 'P59': [(3305, 3261), (3132, 3732)], 'P63': [(4250, 2657), (4440, 2624), (4607, 2594)],
    'P64': [(4412, 2182), (4526, 2282), (4643, 2382), (4701, 2405)], 'P65': [(4450, 2925), (4761, 2950)], 'P67': [(4737, 2399), (4700, 2464), (4641, 2550)],
    'P69': [(5004, 2066), (5060, 2080), (5096, 2112), (5161, 2179)], 'P70': [(4754, 2364), (4815, 2282), (4902, 2230), (4988, 2261), (5032, 2318)], 'P71': [(5061, 2721), (5229, 2806)],
    'P74': [(4723, 4277), (4851, 4225), (4900, 4228)], 'P75': [(4861, 3029), (5004, 3157), (5064, 3246)], 'P77': [(4650, 4321), (4593, 4454), (4637, 4632)],
    'P79': [(2202, 3950), (2262, 3921), (2311, 3868), (2407, 3707)], 'P80': [(3142, 2877), (3212, 2800)], 'P82': [(3191, 3268), (3082, 3656)], 'P84': [(3196, 2936), (3070, 3311)], 'P85': [(1961, 2946), (2300, 2454)],
    'P86': [(3564, 3040), (3507, 3130), (3470, 3225), (3413, 3382)], 'P87': [(2188, 3382), (2239, 3206), (2275, 3090), (2351, 2854)], 'P88': [(3453, 3400), (3447, 3592), (3514, 3665), (3611, 3682)],
    'P89': [(2171, 3534), (2087, 3961)], 'P90': [(3582, 3774), (3554, 4001), (3543, 4136), (3506, 4257)], 'P91': [(2363, 2441), (2552, 2118)], 'P92': [(3157, 1545), (3586, 1540)],
    'P93': [(3814, 2236), (3735, 2358), (3663, 2525)], 'P94': [(3675, 1501), (4251, 1523)], 'P95': [(3873, 2202), (3992, 2215), (4141, 2315)], 'P96': [(4273, 1527), (4789, 1551)], 'P97': [(4354, 1973), (4823, 1995)],
    'P98': [(4636, 2216), (4731, 2177), (4907, 2106)], 'P99': [(4349, 2099), (4438, 2121), (4520, 2188), (4590, 2260), (4668, 2341)], 'P100': [(3200, 2116), (3300, 2148), (3500, 2176), (3607, 2171), (3707, 2152)],
    'P101': [(3246, 2686), (3511, 2854)], 'P102': [(3823, 2142), (4049, 2142)], 'P103': [(3786, 2407), (3689, 2650)], 'P104': [(5215, 1565), (5532, 1845)], 'P105': [(4893, 2007), (5054, 2024), (5143, 2061), (5243, 2107)],
    'P106': [(5480, 1550), (5779, 1780)], 'P107': [(4866, 2843), (4936, 2871), (5043, 2950), (5168, 3071)], 'P108': [(5782, 1786), (6013, 1939)], 'P109': [(5171, 3079), (5240, 3135), (5313, 3221)], 'P134': [(4116, 1336), (4195, 1354)]}
# the evening line of Rodes and Early, read again off the second-day sheet: pixels of that scan (7,836 x 9,286)
AGAIN_2 = {'P112': [(4320, 3636), (4676, 3625)], 'P113': [(4220, 3641), (4310, 3637)], 'P114': [(3991, 3645), (4212, 3641)], 'P117': [(4781, 3852), (5215, 3818)], 'P118': [(5222, 3828), (5482, 3820)], 'P119': [(3597, 3790), (3523, 4042)],
           'P120': [(3682, 3718), (3623, 3925)]}


def back(lat, lon):
    """latitude and longitude made with the old fit, to the pixel of the first-day scan"""
    e, n = OLD.ll2m(lat, lon); e, n = e - OLD.tx, n - OLD.ty; k = OLD.a ** 2 + OLD.b ** 2
    return np.array([(OLD.a * e - OLD.b * n) / k, (-OLD.b * e - OLD.a * n) / k])


def ground(px):
    """pixels of the first-day scan to latitude and longitude, true fit"""
    return W.warren_to_ground(W.bachelder_to_warren(px))


def second_day(px):
    """pixels of the second-day scan to pixels of the first-day scan (the same engraving; gettysburg_day2_fit.json)"""
    H = np.array(json.load(open(os.path.join(HERE, 'gettysburg_day2_fit.json'), encoding='utf-8'))['H_scan_to_day1_map_wide']); q = np.c_[np.array(px, float), np.ones(len(px))] @ H.T
    return q[:, :2] / q[:, 2:] / .4 + [650, 1178]


def along(P, n=21):
    from shapely.geometry import LineString
    P = np.array(P, float)
    if len(P) == 1: return np.repeat(P, n, 0)
    g = LineString(P); return np.array([g.interpolate(t, normalized=True).coords[0] for t in np.linspace(0, 1, n)])


def en(ll): return W.xy(*np.array(ll, float).T)


def points(r):
    P = [(float(r['lat']), float(r['lon']))] + [tuple(map(float, q.split(','))) for q in (r['via'] or '').split(';') if q.strip()]
    return P + ([(float(r['line_end_lat']), float(r['line_end_lon']))] if r['line_end_lat'] else [])


def pack(P, f='%.1f,%.1f'): return '; '.join(f % tuple(p) for p in P)
def unpack(s): return [tuple(map(float, q.split(','))) for q in s.split(';') if q.strip()]


def written_down():
    R = []
    for name in ('gettysburg_day1_picks.txt', 'gettysburg_day1_rows.py'):
        for x, y in re.findall(r'\((\d{4}), ?(\d{4})\)', open(os.path.join(HERE, name), encoding='utf-8').read()): R.append((int(x), int(y), name))
    for r in csv.reader(open(os.path.join(ACW, 'Georeference.csv'), encoding='utf-8')):
        if len(r) > 9 and r[1].isdigit():
            R.append((int(r[1]), int(r[2]), 'Georeference sheet'))
            if r[3].isdigit(): R.append((int(r[3]), int(r[4]), 'Georeference sheet'))
    for ps in json.load(open(os.path.join(HERE, 'gettysburg_day2_fit.json'), encoding='utf-8'))['union_evening_reads_scan_px'].values(): R += [(x, y, 'gettysburg_day2_fit.json') for x, y in second_day(ps)]
    return R


def readings():
    R = written_down(); A = np.array([q[:2] for q in R], float); out = []
    for r in csv.DictReader(open(os.path.join(ACW, 'Positions.csv'), encoding='utf-8')):
        i = r['pos_id']
        if r['campaign_id'] != 'ACW-GETT' or r['coord_source'] != 'map_read': continue
        assert "aid on today's ground through" not in r['coordinate_basis'], 'Positions.csv has been moved already'
        px = []; how = []
        for p in points(r):
            b = back(*p); d = np.hypot(*(A - b).T); k = int(d.argmin())
            if d[k] <= 1.0: px.append(A[k]); how.append(R[k][2])
            else: px.append(b); how.append('from the row')
        two = i in AGAIN_2; new = AGAIN_2.get(i) or AGAIN.get(i); off = ''; keep = ''
        if new:
            n1 = second_day(new) if two else np.array(new, float); d = float(np.hypot(*(en(ground(along(n1))) - en(ground(along(px)))).T).mean()); off = round(d); keep = pack(n1) if d > LIMIT else ''
        out.append(dict(pos_id=i, unit_id=r['unit_id'], sheet='second day (S53)' if 'S53' in r['coordinate_basis'] else 'first day (S18)', old_place=pack(points(r), '%s,%s'), read_px=pack(px), read_from='; '.join(dict.fromkeys(how)), misses_its_bars_by_m=off, again_px=keep))
    with open(READINGS, 'w', newline='', encoding='utf-8') as f: w = csv.DictWriter(f, out[0].keys(), lineterminator='\n'); w.writeheader(); w.writerows(out)


def places(again=True):
    """{pos_id: [(lat, lon), ...]} on the true ground, for every row read off a sheet and those that follow one. again=False: the November readings carried as they are."""
    P = {r['pos_id']: ground(np.array(unpack(r['again_px'] if again and r['again_px'] else r['read_px']))) for r in csv.DictReader(open(READINGS, encoding='utf-8'))}
    for i, j in FOLLOW.items(): P[i] = P[j]
    a, b = P['P38']; m = (a + b) / 2; P['P143'], P['P144'] = np.array([a, m]), np.array([m, b])      # P38 split in two at its middle
    return {i: [(round(float(q[0]), 5), round(float(q[1]), 5)) for q in v] for i, v in P.items()}


class map_fit:
    """The 1876 picture's four corners. A picture can be shifted, turned and stretched evenly, not bent, so it can't follow the fit everywhere: the first day's field counts ten times as much as the rest of the sheet.
    at(pixel) gives latitude and longitude. words: the figures, for the Maps sheet."""
    def __init__(self):
        x, y = np.meshgrid(np.linspace(650, 7300, 60), np.linspace(1178, 8120, 64)); P = np.c_[x.ravel(), y.ravel()]; T = en(ground(P)); f = (P[:, 0] > 1950) & (P[:, 0] < 6100) & (P[:, 1] > 1300) & (P[:, 1] < 4700)
        w = np.sqrt(np.where(f, 10., 1.)); self.A = np.linalg.lstsq(np.c_[P, np.ones(len(P))] * w[:, None], T * w[:, None], rcond=None)[0]
        e = np.hypot(*(np.c_[P, np.ones(len(P))] @ self.A - T).T); a, b = self.A[0], self.A[1]
        self.words = {'method': 'shift, turn and even stretch, to the fit of Warren\'s survey (34 fixed points; pipeline/georef/gettysburg_moves.py)', 'metres_per_pixel_across': round(float(np.hypot(*a)), 4), 'metres_per_pixel_down': round(float(np.hypot(*b)), 4),
                      'turn_degrees': round(float(-np.degrees(np.arctan2(a[1], a[0]))), 2), 'off_the_true_fit_m': {'first_day_field': {'median': round(float(np.median(e[f]))), 'worst': round(float(e[f].max()))}, 'rest_of_the_sheet': {'median': round(float(np.median(e[~f]))), 'worst': round(float(e[~f].max()))}}}
    def at(self, p): q = W.latlon(np.array([p[0], p[1], 1.]) @ self.A); return float(q[0]), float(q[1])


def main():
    if '--readings' in sys.argv: readings()
    R = {r['pos_id']: r for r in csv.DictReader(open(READINGS, encoding='utf-8'))}; units = {u['unit_id']: u for u in csv.DictReader(open(os.path.join(ACW, 'Units.csv'), encoding='utf-8'))}
    rows = {r['pos_id']: r for r in csv.DictReader(open(os.path.join(ACW, 'Positions.csv'), encoding='utf-8'))}; C, B = places(False), places(); out = []
    old = {i: unpack(r['old_place']) for i, r in R.items()}
    for i, j in FOLLOW.items(): old[i] = old[j]
    a, b = np.array(old['P38']); old['P143'], old['P144'] = [a, (a + b) / 2], [(a + b) / 2, b]
    for i in B:
        o = en(along(old[i])); r = rows[i]; v = {}
        for k, P in (('carried', C), ('final', B)):
            d = en(along(P[i])) - o; m = d.mean(0); v[k] = (round(float(np.hypot(*d.T).mean())), SIDES[int(((math.degrees(math.atan2(m[0], m[1])) + 22.5) % 360) // 45)])
        src = R.get(i, {})
        out.append(dict(pos_id=i, unit=units[r['unit_id']]['map_label'], unit_id=r['unit_id'], shown_from=(r['show_from'] or r['start_earliest'])[-5:], shown_to=(r['show_to'] or r['end_latest'])[-5:], moves_m=v['final'][0], toward=v['final'][1], by_the_fit_alone_m=v['carried'][0],
                        fit_toward=v['carried'][1], november_reading_off_by_m=src.get('misses_its_bars_by_m', ''), read_again='yes' if src.get('again_px') else '', follows=FOLLOW.get(i, ''), stands_at='; '.join('%.5f, %.5f' % q for q in B[i]), place=r['place_description']))
    out.sort(key=lambda q: (bool(q['follows']), not q['read_again'], -q['moves_m'], q['pos_id']))
    with open(os.path.join(HERE, 'gettysburg_moves.csv'), 'w', newline='', encoding='utf-8') as f: w = csv.DictWriter(f, out[0].keys(), lineterminator='\n'); w.writeheader(); w.writerows(out)
    s = np.array([q['by_the_fit_alone_m'] for q in out if not q['follows']]); a = [q for q in out if q['read_again']]
    print('%d rows read off the sheets. By the fit alone: median %d m, worst %d m, %d over 25 m, %d over 50 m.' % (len(s), np.median(s), s.max(), (s > 25).sum(), (s > 50).sum()))
    print('%d of them read again (November reading more than %d m from its bars): those move %d m at the median, %d m at worst. %d rows follow another.' % (len(a), LIMIT, np.median([q['moves_m'] for q in a]), max(q['moves_m'] for q in a), sum(bool(q['follows']) for q in out)))
    return out


if __name__ == '__main__': main()
