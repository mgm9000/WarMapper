"""HIST 340 Greene preview, Session 5b (11 Dec 2026, Fable; the prompt is claude/hist-340-greene-session5b-prompt.md in the Project).

Run once, from the repo's root, on top of Session 5's rows (pull request 188): python3 pipeline/greene_session5b_2026_12_11.py
It changes the battle data only through tools/data_io.py (SR-23) and is the record of this session's rows. Every text it writes is a
DRAFT that Morgan has not read. What it does:

  1. Positions gets two optional columns, `intent` (plan or hope) and `intent_basis` (the letter or order), BP-50. The Revolutionary War
     Tracks and Routes sheets take the end-state, origin and retreat columns the Punic Wars already have (SR-55), which the preview's new
     pages use (Morgan, 10 Dec 2026, A3).
  2. A preset, greene-preview, for the chapter's two new pages: the camera plan, end states, lines that grow and go, one movement rate and
     the reading boxes (SR-54, SR-55, SR-65, SR-66, SR-67), without the Punic Wars' ancient and naval parts.
  3. The brief, greene-operational-brief (Phase 0): the forces of Nov 1780, Greene's journey, the concept (plans and a hope as arrows
     ahead), four partisan clashes of those weeks, who held the posts, two legs and a closing summary.
  4. A new page, greene-sc-1781 (Phases III and IV, 29 Mar to 9 Sep 1781): its Playbacks row, six forces, their positions, twelve clashes,
     ten posts and who held them, eight legs and a closing summary, from events GSE01 to GSE40 (approved by Morgan, D-128).
  5. Gates III and IV with their plans and status rows; the quotation in Gate IV corrected against Johnson's page.

Coordinates are never from memory. Each is (a) a row already in this data, (b) a gazetteer point read on 11 Dec 2026 (Wikipedia's
coordinate for the place or its National Register site, S121; a Historical Marker Database page, S122), or (c) worked out here from the
traced rivers and roads of data/recon/sc-1775.geojson and a distance a cited source states; (c) is always `inferred` and `low`.
"""
import csv, json, math, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import data_io

RW, SN = 'Revolutionary War', 'Sources and notes'
REVIEW = 'Proposed by Claude (Fable), Session 5b, 11 Dec 2026: a draft; Morgan to review'
DRAFT = 'Draft, Session 5b (Fable), 11 Dec 2026, from the rows and their cited sources; Morgan has not read it.'
BRIEF, PAGE = 'greene-operational-brief', 'greene-sc-1781'
C0, C1 = 'ARW-GR0', 'ARW-GR1'


# ---------------------------------------------------------------- columns
def add_col(T, name):
    """Add a column the sheet's schema file already lists, in the schema's order (the check wants that order)."""
    if name in T.head: return
    order = [c['column'] for c in data_io.columns(T.sheet)]; assert name in order, '%s is not in schema/%s.csv' % (name, T.sheet)
    before = [c for c in order[:order.index(name)] if c in T.head]
    at = T.head.index(before[-1]) + 1 if before else 0
    T.head.insert(at, name)
    for r in T.rows: r.insert(at, '')

POS = data_io.table(RW, 'Positions')
POS.add_column('intent', after='callout', allowed='plan; hope',
               notes='BP-50 (11 Dec 2026): empty for something that happened. plan or hope: what a commander meant or hoped for. Such a row is never a step: it is drawn only as an arrow ahead from its force to lat, lon (by the points in via), for the days show_from to show_to, with its callout in a box')
POS.add_column('intent_basis', after='intent', notes='BP-50: the letter or order that states the plan or hope, with its date. Required when intent is filled; the check fails without it')
TRK = data_io.table(RW, 'Tracks')
for c in ('end_state', 'end_event', 'end_into', 'end_edge', 'end_text', 'end_sources', 'end_approved', 'origin', 'origin_track', 'origin_at', 'origin_text', 'origin_sources'): add_col(TRK, c)
RTE = data_io.table(RW, 'Routes')
add_col(RTE, 'retreat')
UNI, EVT, CLA = data_io.table(RW, 'Units'), data_io.table(RW, 'Events'), data_io.table(RW, 'Clashes')
CPL, CTL, SUM = data_io.table(RW, 'Control places'), data_io.table(RW, 'Control'), data_io.table(RW, 'Summaries')
SET, PBS = data_io.table(RW, 'Playback settings'), data_io.table(RW, 'Playbacks')


# ---------------------------------------------------------------- geometry worked out from the traced lines
G = json.load(open(os.path.join(ROOT, 'data', 'recon', 'sc-1775.geojson'), encoding='utf-8'))
def line(fid):
    for f in G['features']:
        if f['properties']['id'] == fid:
            c = f['geometry']['coordinates']
            return [(q[1], q[0]) for q in (c if f['geometry']['type'] == 'LineString' else max(c, key=len))]
    raise KeyError(fid)
def km(a, b): return math.hypot((a[0] - b[0]) * 111.04, (a[1] - b[1]) * 111.32 * math.cos(math.radians((a[0] + b[0]) / 2)))
def toward(a, b, d):
    """The point d km from a on the straight line to b."""
    f = d / km(a, b); return (round(a[0] + (b[0] - a[0]) * f, 4), round(a[1] + (b[1] - a[1]) * f, 4))
def crossing(l1, l2):
    """Where two traced lines come nearest (their crossing)."""
    best = None
    for p in l1:
        for q in l2:
            d = km(p, q)
            if best is None or d < best[0]: best = (d, ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2))
    return (round(best[1][0], 4), round(best[1][1], 4))
def along_from(l, start, d):
    """The point d km along the traced line l from its point nearest `start`, going away from it toward the line's far end."""
    i = min(range(len(l)), key=lambda k: km(l[k], start)); rest = l[i:] if km(l[-1], start) > km(l[0], start) else l[i::-1]; acc = 0
    for a, b in zip(rest, rest[1:]):
        s = km(a, b)
        if acc + s >= d: return toward(a, b, d - acc)
        acc += s
    return (round(rest[-1][0], 4), round(rest[-1][1], 4))
def nearest_at(l, centre, d):
    """The point of the traced line l whose distance from `centre` is nearest d km."""
    p = min(l, key=lambda q: abs(km(q, centre) - d)); return (round(p[0], 4), round(p[1], 4))

SANTEE, EDISTO, CONG, DEEP = line('SC75-RIV-SANTEE'), line('SC75-RIV-EDISTO'), line('SC75-RIV-CONGAREE'), line('NC75-RIV-DEEP')
ROAD_NEL, ROAD_CC, TYGER, ENOREE = line('SC75-ROAD-CAMDEN-NELSONS'), line('SC75-ROAD-CHARLOTTE-CAMDEN'), line('SC75-RIV-TYGER'), line('SC75-RIV-ENOREE')

# name: (lat, lon, coord_source, precision_m, coordinate_basis, coordinate_confidence)
P = {
 # (a) rows already in the data
 'camden': (34.23422, -80.60403, 'marker', 500, 'As SCP15 (sc-orientation): HMdb 23390, on the British fortifications of 1780 (S122)', 'medium'),
 'ninetysix': (34.14694, -82.02444, 'marker', 400, 'As SCP05 (sc-orientation): the coordinate of Ninety Six National Historic Site (S121; HMdb 30623, S122)', 'medium'),
 'orangeburg': (33.50333, -80.87222, 'derived', 1500, "As SCP12 (sc-orientation): Wikipedia's coordinate for the town (S121)", 'medium'),
 'granby': (33.965, -81.041, 'derived', 1000, 'As SCP13 (sc-orientation): Fort Granby (S121; S134)', 'medium'),
 'galphin': (33.35, -81.87, 'derived', 5000, 'As SCP14 (sc-orientation): Fort Galphin (S134), placed low there; Coakley and Conn: on the Savannah about 12 miles below Augusta (S148 p. 129)', 'low'),
 'augusta': (33.4608, -81.985, 'S136', 3000, "As CBP18 (the brief): Natural Earth populated places (S136), today's city point", 'medium'),
 'georgetown': (33.37444, -79.29389, 'derived', 1500, "As SCP09 (sc-orientation): Wikipedia's coordinate for the town (S121)", 'medium'),
 'moncks': (33.19667, -80.00667, 'derived', 800, 'As SCP11 (sc-orientation): Monck\'s Corner (S121; S131)', 'medium'),
 'charleston': (32.79417, -79.94194, 'derived', 3000, 'As SCP01 (sc-orientation): the Neck and the 1780 lines (S121)', 'low'),
 'winnsboro': (34.37694, -81.08806, 'derived', 1500, "As SCP16 (sc-orientation): Wikipedia's coordinate for the town (S121)", 'medium'),
 'cheraw': (34.69389, -79.89111, 'derived', 15000, "As SCP17 (sc-orientation): Wikipedia's coordinate for Cheraw (S121). The camp Kosciuszko chose on the Pee Dee is not placed (the concept file: place to confirm), so the precision is wide", 'low'),
 'charlotte': (35.22694, -80.84333, 'Labels (cowpens)', 1500, 'As CBP24 (the brief): the court house crossroads', 'medium'),
 'salisbury': (35.66848, -80.46885, 'S122', 1500, 'As CBP25 (the brief): Rowan County Courthouse marker, HMDB 34278', 'medium'),
 'hillsborough': (36.0736, -79.0956, 'S121', 1500, 'As CBP26 (the brief): Hillsborough Historic District (NRHP 73001363)', 'medium'),
 'richmond': (37.53139, -77.41972, 'S136', 2000, 'As CBP14 (the brief)', 'medium'),
 'annapolis': (38.9783, -76.4925, 'S136', 2000, 'As CBP11 (the brief): Natural Earth populated places (S136)', 'medium'),
 'philadelphia': (39.9459, -75.1798, 'S136', 2000, 'As CBP07 (the brief): Natural Earth populated places (S136)', 'medium'),
 'newyork': (40.7075, -74.0113, 'S136', 5000, 'As CBP06 (the brief): the tip of Manhattan, where the town of 1780 stood. The army lay in the city and its dependencies, so the precision is wide', 'medium'),
 'newport': (41.4904, -71.3134, 'S136', 2000, 'As CBP03 (the brief): Natural Earth populated places (S136)', 'medium'),
 'fishdam': (34.5951, -81.4196, 'SCC34', 400, 'As clash SCC34 (sc-orientation): Fish Dam Ford, Broad River', 'medium'),
 'blackstock': (34.689, -81.818, 'SCC35', 1500, "As clash SCC35 (sc-orientation): Blackstock's Plantation, Tyger River", 'medium'),
 'tearcoat': (33.81423, -80.1426, 'SCC33', 4000, 'As clash SCC33 (sc-orientation): Tearcoat Swamp, near Gable', 'low'),
 'halfway': (33.65502, -80.4954, 'SCC37', 3000, 'As clash SCC37 (sc-orientation): Halfway Swamp, near Rimini', 'low'),
 # (b) gazetteer points read 11 Dec 2026
 'westpoint': (41.395, -73.955, 'S121', 2000, "Wikipedia's coordinate for West Point, New York (41 23 42 N, 73 57 18 W), read 11 Dec 2026 (S121); the fortress of 1780 stood on the point there", 'medium'),
 'preakness': (40.91556, -74.23333, 'S121', 1500, "Wikipedia's coordinate for the Dey Mansion, Wayne, N.J. (40 54 56 N, 74 14 00 W), read 11 Dec 2026 (S121): Washington's headquarters at Preakness, 8 Oct to 27 Nov 1780. The army's camp lay about it and is not placed", 'medium'),
 'headofelk': (39.6078, -75.8297, 'S121', 2000, "Wikipedia's coordinate for Elkton, Maryland (39 36 28 N, 75 49 47 W), read 11 Dec 2026 (S121); the page gives Head of Elk as the town's former name", 'medium'),
 'mountvernon': (38.708, -77.0861, 'S121', 500, "Wikipedia's coordinate for the Mount Vernon estate (38 42 29 N, 77 05 10 W), read 11 Dec 2026 (S121)", 'medium'),
 'portsmouth': (36.83444, -76.34167, 'S121', 8000, "Wikipedia's coordinate for Portsmouth, Virginia (36 50 04 N, 76 20 30 W), read 11 Dec 2026 (S121). Where in and about the town Leslie's troops lay is not in the sources read, so the precision is wide", 'low'),
 'watson': (33.53896, -80.43783, 'S121', 300, "Wikipedia's coordinate for the National Register site Santee Indian Mound and Fort Watson (33 32 20 N, 80 26 16 W), read 11 Dec 2026 (S121); Coakley and Conn: on the Santee, the site now at Lake Marion (S148 p. 128)", 'medium'),
 'hobkirk': (34.27133, -80.60433, 'S121', 500, "Wikipedia's coordinate for the Battle of Hobkirk's Hill (34 16 16.8 N, 80 36 15.6 W), read 11 Dec 2026 (S121); Coakley and Conn: just north of Camden (S148 p. 128)", 'medium'),
 'motte': (33.73917, -80.6925, 'S121', 4000, "Wikipedia's coordinate for the Fort Motte Battle Site (33 44 21 N, 80 41 33 W), read 11 Dec 2026 (S121). The National Register withholds the site's address and this point is the village's; the state survey puts the site about 2.3 miles north-east of it, so the precision is wide", 'low'),
 'eutaw': (33.40833, -80.29917, 'S121', 800, "Wikipedia's coordinate for Eutaw Springs Battleground Park (33 24 30 N, 80 17 57 W; National Register 70000593), read 11 Dec 2026 (S121). Part of the field is under Lake Marion", 'medium'),
 'quinby': (33.0949, -79.80663, 'S122', 300, 'Historical Marker Database 41914, "Quenby Bridge", at the bridge over Quinby Creek, Huger (33 05.694 N, 79 48.398 W), read 11 Dec 2026 (S122)', 'medium'),
 'biggin': (33.2125, -79.96694, 'S121', 300, "Wikipedia's coordinate for the Biggin Church Ruins (33 12 45 N, 79 58 01 W), about 2 miles north-east of Moncks Corner, read 11 Dec 2026 (S121)", 'medium'),
 'highhills': (33.99444, -80.52972, 'S121', 10000, "Wikipedia's coordinate for Stateburg (33 59 40 N, 80 31 47 W), read 11 Dec 2026 (S121): a town of the High Hills of Santee, which lie east of the Wateree and north of the Santee. The camp ground itself is not placed", 'low'),
}
# (c) worked out from the traced lines and a stated distance: always inferred and low
P['ramsay'] = DEEP[-1][0], DEEP[-1][1], 'derived', 6000, "Johnson: Ramsay's Mill on the Deep River, near its confluence with the Haw (S182 p. 27). Drawn at the lower end of the traced Deep River (sc-1775, NC75-RIV-DEEP); the mill itself is not placed", 'low'
p = crossing(ROAD_NEL, SANTEE); P['nelson'] = p[0], p[1], 'derived', 6000, "Where the traced road from Camden to Nelson's Ferry and Charleston meets the traced Santee (sc-1775, after Mouzon 1775); the ferry itself is not placed", 'low'
p = along_from(ROAD_CC, P['hobkirk'][:2], 6.4); P['saunders'] = p[0], p[1], 'derived', 4000, "Johnson: Saunders' Creek, about four miles from the field (S182 p. 84). Drawn four miles (6.4 km) from Hobkirk's Hill up the traced road toward Charlotte (sc-1775); the direction is inferred", 'low'
p = toward(P['eutaw'][:2], P['motte'][:2], 11.3); P['burdell'] = p[0], p[1], 'derived', 5000, "Johnson: Burdell's Tavern, on the Congaree road, seven miles from the Eutaws (S182 p. 218). Drawn seven miles (11.3 km) from Eutaw Springs on the straight line toward Motte's; the tavern is not placed", 'low'
p = toward(P['eutaw'][:2], P['moncks'][:2], 32.2); P['wantoot'] = p[0], p[1], 'derived', 8000, "McCrady: Wantoot, Daniel Ravenel's plantation, twenty miles from Eutaw (S132 p. 463). Drawn twenty miles (32.2 km) from Eutaw Springs on the straight line toward Monck's Corner, the way Stewart fell back; the plantation is not placed", 'low'
p = nearest_at(EDISTO, P['charleston'][:2], 53.1); P['parkers'] = p[0], p[1], 'derived', 10000, "American Battlefield Trust: Parker's Ferry crossed the Pon Pon (Edisto) about 33 miles west of Charleston (S120). Drawn at the point of the traced Edisto (sc-1775) 33 miles (53.1 km) from Charleston; no coordinate for the causeway was found", 'low'
p = CONG[len(CONG) // 2]; P['howell'] = round(p[0], 4), round(p[1], 4), 'derived', 20000, "McCrady: Howell's Ferry on the Congaree (S132 p. 437). Which reach of the river is not in the sources read: drawn at the middle of the traced Congaree (sc-1775)", 'low'
P['congarees'] = 34.048, -81.081, 'derived', 6000, 'The Congarees, as the traced roads of sc-1775 (after Mouzon 1775) end there (SC75-ROAD-NINETYSIX-CONGAREES); where Rawdon halted is not in the sources read', 'low'
p = toward(SANTEE[0], P['orangeburg'][:2], 8); P['congmouth'] = p[0], p[1], 'derived', 10000, 'McCrady: camp in the hills near the mouth of the Congaree (S132 pp. 424, 435). Drawn 8 km south-west of the traced confluence of the Congaree and the Wateree (sc-1775); the camp is not placed', 'low'
p = (round(TYGER[-1][0] + 0.02, 4), round(TYGER[-1][1] + 0.18, 4)); P['tims'] = p[0], p[1], 'none', 25000, "McCrady: over the Enoree, the Tyger and the Broad to Tim's Ordinary (S132 p. 301). The ordinary is not placed in any source read: drawn east of the Broad, about 16 km beyond the Tyger's mouth as sc-1775 traces it", 'low'
p = ENOREE[len(ENOREE) // 2]; P['enoree'] = round(p[0], 4), round(p[1], 4), 'derived', 20000, 'McCrady and Lee: Rawdon pursued as far as the Enoree (S132 p. 301; S167 p. 268). Where on the river is not stated: drawn at the middle of the traced Enoree (sc-1775)', 'low'
p = toward(P['orangeburg'][:2], P['congarees'][:2], 5); P['before_orangeburg'] = p[0], p[1], 'derived', 4000, 'Before Orangeburg: drawn 5 km from the town on the straight line toward the Congarees, the way Greene came; his ground is not placed in the sources read', 'low'
P['catawba_west'] = 34.95, -81.2, 'none', 40000, 'Schematic. The orders say "the West side of the Catawba"; the letter of 28 Dec says the south side of the Catawba, near the fork of Broad River (GRH09). No place is named: drawn between the two rivers as sc-1775 traces them', 'low'
P['off_newport'] = 41.25, -71.2, 'none', 40000, 'Schematic. Washington, 8 Nov: Arbuthnot\'s fleet "still blocks" the French at Newport (S244 p. 470); the blockading station is not given. Drawn at sea off the mouth of Narragansett Bay', 'low'
P['highlands'] = 41.395, -73.955, 'S121', 20000, "Winter quarters in the Hudson Highlands, headquarters at New Windsor (S247). Drawn at West Point, the Highlands' main post (Wikipedia's coordinate, S121); the cantonments and New Windsor are not placed", 'low'
P['charleston_bar'] = 32.7, -79.75, 'none', 15000, 'Schematic: at sea off Charleston bar', 'low'

if '--places' in sys.argv:
    for k, v in sorted(P.items()): print('%-18s %9.4f %10.4f  %6d m  %s' % (k, v[0], v[1], v[3], v[5]))
    sys.exit(0)


def pos(pid, camp, unit, place, d0, d1, activity, src, pages, method='stated', conf='medium', callout='', where=None, notes='', basis='Dates as the sources cited give them', **more):
    lat, lon, cs, prec, cb, cc = P[place]
    if method == 'stated' and cc == 'low': conf = 'low'
    row = {'pos_id': pid, 'campaign_id': camp, 'unit_id': unit, 'start_earliest': d0, 'start_latest': d0, 'end_earliest': d1, 'end_latest': d1, 'time_basis': basis,
           'activity': activity, 'place_description': where or place, 'geometry': 'point', 'lat': lat, 'lon': lon, 'coord_source': cs, 'coord_precision_m': prec,
           'coordinate_basis': cb, 'coordinate_confidence': cc, 'source_ids': '; '.join(sorted({s.split()[0] for s in src.split('; ')}, key=lambda s: int(s[1:]))), 'position_method': method,
           'overall_confidence': conf, 'notes': notes, 'review_status': REVIEW, 'source_pages': src if not pages else pages, 'callout': callout}
    row.update(more); POS.add(row); return pid

def unit(uid, name, label, side, nation, branch, ech, src, notes=''):
    UNI.add({'unit_id': uid, 'unit_name': name, 'map_label': label, 'side_id': side, 'nation': nation, 'branch': branch, 'echelon': ech, 'source_ids': src, 'sourced?': 'yes', 'notes': notes})

def track(pb, tid, rows, label, ech, **more):
    TRK.add(dict({'playback_id': pb, 'track_id': tid, 'unit_id': tid, 'rows': '; '.join(rows), 'label': label, 'echelon': ech}, **more))

def setting(pb, name, value, what='', why='HIST 340 Greene preview, Session 5b (11 Dec 2026)'):
    v = json.dumps(value) if isinstance(value, (list, dict)) else value
    if SET.has((pb, name)): SET.set((pb, name), value=v)
    else: SET.add({'playback_id': pb, 'setting': name, 'value': v, 'what it does': what, 'why': why})

def place(cid, pb, name, kind, key, src, notes=''):
    lat, lon, cs, prec, cb, cc = P[key]
    CPL.add({'cplace_id': cid, 'playback_id': pb, 'name': name, 'kind': kind, 'lat': lat, 'lon': lon, 'coord_source': cs, 'coord_precision_m': prec, 'coordinate_basis': cb, 'coordinate_confidence': cc, 'source_ids': src, 'notes': notes})

def held(cid, n, frm, by, basis, src, event='', method='stated', conf='medium', notes=''):
    CTL.add({'control_id': '%s-%d' % (cid, n), 'cplace_id': cid, 'from': frm, 'held_by': by, 'basis': basis, 'event_id': event, 'method': method, 'confidence': conf, 'source_ids': src, 'notes': notes, 'review_status': REVIEW})

def clash(cid, pb, ev, won, result, key, src, kind='fight', captured='', by='', disputed='', other_won='', other='', other_src='', hyp='', where='', conf='medium', notes=''):
    lat, lon, cs, prec, cb, cc = P[key]
    CLA.add({'clash_id': cid, 'playback_id': pb, 'event_id': ev, 'kind': kind, 'won_by': won, 'result_method': 'stated', 'result': result, 'captured': captured, 'captured_by': by, 'disputed': disputed,
             'other_won_by': other_won, 'other_reading': other, 'other_source_ids': other_src, 'hypothesis_id': hyp, 'place': where, 'lat': lat, 'lon': lon, 'coord_source': cs, 'coord_precision_m': prec,
             'coordinate_basis': cb, 'coordinate_confidence': cc, 'overall_confidence': 'low' if cc == 'low' else conf, 'source_ids': src, 'notes': notes, 'review_status': REVIEW})

def leg(pb, kind, a, b, title, text, src, bridge=''):
    SUM.add({'playback_id': pb, 'kind': kind, 'from': a, 'to': b, 'title': title, 'text': text, 'source_ids': src, 'how written': DRAFT, 'bridge': bridge})


# ---------------------------------------------------------------- 2. the preset for the chapter's new pages
PRE = data_io.table(SN, 'Playback presets')
WHY = 'HIST 340 Greene preview: the two new pages take the Punic camera plan, end states, lines that grow and go, and one movement rate (Morgan, 10 Dec 2026, A3), and the reading boxes and key adapted (settled items 3 and 4)'
for name, v, what in [
    ('lifecycle.on', True, 'SR-55: every force has an end state and, if it comes on after the opening, an origin; a force stands where its row put it until it sets out again'),
    ('lifecycle.stay_dim', 0.7, 'How strongly a force that stays after its last row is drawn'),
    ('boxes.engagement.seconds', 4, 'An engagement box (who fought, the result) shows this long when its clash comes on'),
    ('boxes.engagement.hold', True, 'The clock waits for the engagement box'),
    ('boxes.retreat.seconds', 3, 'A retreat box opens a retreat line'), ('boxes.origin.seconds', 3, 'A box says where a force that comes on came from'),
    ('boxes.merge.seconds', 3, 'A box says a force joins another'), ('boxes.leave.seconds', 3, 'A box says why a force leaves'),
    ('boxes.callout.seconds', 3, "A waypoint's callout shows as a box as its force arrives (R-10)"),
    ('boxes.side', True, 'A box about one side is set on that side of the line between the two (SR-59)'),
    ('boxes.read.words_second', 3, 'SR-66: a box stays up until it has been read at this many words a second'), ('boxes.read.floor_seconds', 4, 'The shortest a box stays up'),
    ('boxes.read.wait_seconds', 20, 'A box with no room waits this long at most'), ('boxes.long.km', 100, 'A move longer than this shows its own words in a box from setting out to arriving'),
    ('camera.allowed', True, 'SR-54: the page may carry a camera plan'), ('camera.clear_boxes', True, "A camera plan's view keeps forces and clashes clear of the key, the clock and the menus"),
    ('pace.move.land_px_second', 60, 'SR-65: while forces move, the fastest crosses this many screen pixels a second'), ('pace.move.ship_px_second', 85, 'The same for a force at sea'),
    ('pace.move.most', 2.5, 'A slow move is brought up to the rate by running the clock at most this many times its pace'),
    ('pace.quiet.min_seconds', 6, 'A quiet stretch shorter than this is left alone'), ('pace.quiet.most_seconds', 4, 'A quiet stretch takes at most this many seconds of play'), ('pace.quiet.ramp_seconds', 0.5, 'The speed-up gathers and sheds its speed over this long'),
    ('arrows.grow', 'wait', 'SR-67: an arrow ahead is drawn into place'), ('trails.gone_seconds', 1.5, 'SR-67: a route line is gone this long after its force has finished its move'),
    ('key.standard', True, 'SR-70: the standard key, in folding groups')]:
    PRE.add({'preset': 'greene-preview', 'setting': name, 'value': v, 'what it does': what, 'why': WHY})
CHD = data_io.table(SN, 'Chapter display')
for pb in (BRIEF, PAGE):
    CHD.add({'chapter_id': 'hist-340-greene', 'playback_id': pb, 'setting': 'playback.key.side_words', 'value': True, 'why': "Settled 10 Dec 2026 (item 4): the key names the sides in this war's words"})
    CHD.add({'chapter_id': 'hist-340-greene', 'playback_id': pb, 'setting': 'playback.presenter.offer', 'value': True, 'why': 'Settled 10 Dec 2026 (item 7): presenter mode, off by default, on the preview\'s pages only until promotion'})


# ================================================================ 3. the brief (Phase 0)
PBS.set(BRIEF, time_zero='1780-10-20', time_start='1780-10-20', calendar_first='1780-10-20',
        opening_text="20 Oct 1780. Washington has named Nathanael Greene to command in the South. Read the three boxes, then press Next: the map follows Greene from West Point to Charlotte, and then shows what each commander meant to do. A plan or a hope is drawn as a dashed arrow and named in its box; nothing moves along it.")
setting(BRIEF, 'based_on', ['orientation', 'us-maps', 'greene-preview'])
ab = json.loads(SET.get((BRIEF, 'about'), 'value'))
setting(BRIEF, 'about', ab + ['The forces, the journey and the plans on this page are drafts placed on 11 Dec 2026; Morgan has not read their texts. A dashed arrow with the word plan or hope is something a commander meant or hoped for, from the letter its box names: it did not happen as drawn.'])
setting(BRIEF, 'camera.fit', False, 'The plan\'s views as set')
setting(BRIEF, 'camera.keyframes.1.at', '1780-10-20', 'The page opens on the theater: West Point to Savannah, Newport and the Chesapeake in view')
setting(BRIEF, 'camera.keyframes.2.at', '1780-11-16', 'Step 1 of 2 (Morgan, 10 Dec 2026): part way in, after the Richmond box')
setting(BRIEF, 'camera.keyframes.2.centre', '32.08, -81.09; 39.95, -75.18', 'Savannah and Philadelphia both in view')
setting(BRIEF, 'camera.keyframes.2.scale_km', 100, 'The bar reads 100 km at 1440 by 900, or wider to keep both in view')
setting(BRIEF, 'camera.keyframes.2.ease_seconds', 5)
setting(BRIEF, 'camera.keyframes.3.at', '1780-11-26', 'Step 2 of 2: on to the regional window at Hillsborough (Morgan, 10 Dec 2026)')
setting(BRIEF, 'camera.keyframes.3.centre', '32.08, -81.09; 37.23, -77.39', 'The regional window (L-7): Savannah to Petersburg, the Carolinas whole')
setting(BRIEF, 'camera.keyframes.3.scale_km', 100, 'The bar reads 100 km at 1440 by 900')
setting(BRIEF, 'camera.keyframes.3.ease_seconds', 6, 'A slow, single zoom with no pulse (SR-04, SR-54, SR-58)')
setting(BRIEF, 'orientation.flags.sides', {'CR': 'union-1606', 'US': 'stars-stripes-1777'})

US, CR = 'ARW-US', 'ARW-CR'
unit('GB-GR', 'Greene and his staff, riding south to his command', 'Greene', US, 'United States', 'Infantry', 'Headquarters', 'S244; S148', 'Not an army: the general and his aides on the road, 21 Oct to 2 Dec 1780. He takes command of the Southern Army at Charlotte on 3 Dec')
unit('GB-SA', 'The Southern Army (Gates, then Greene from 3 Dec 1780)', 'Southern Army', US, 'United States', 'Infantry', 'Army', 'S148; S87; S92; S244', 'About 1,500 fit for duty, 949 of them Continentals (S148 pp. 73-74; S87 p. 96)')
unit('GB-WA', "Washington's main army", 'Washington', US, 'United States', 'Infantry', 'Army', 'S244; S247', 'No strength found in the sources read')
unit('GB-FR', "The French army at Newport (Rochambeau), with Ternay's squadron", 'French', US, 'France', 'Infantry', 'Army', 'S148; S244; S250', 'An ally, drawn in the American frame and labelled French (Morgan, 10 Dec 2026, A6). Strength: 4,000 or about 5,500 (GRH01)')
unit('GB-CL', "Clinton's army at New York", 'Clinton', CR, 'Great Britain', 'Infantry', 'Army', 'S148; S244; S246', 'No number is shown until a British return is read (Morgan, 10 Dec 2026; GRH14)')
unit('GB-AR', "Arbuthnot's squadron, blockading Newport", 'Arbuthnot', CR, 'Great Britain', 'Naval', 'Squadron', 'S244', 'Strength not stated in the sources read')
unit('GB-LE', "Leslie's expedition", 'Leslie', CR, 'Great Britain', 'Infantry', 'Detachment', 'S148; S244; S137; S92', '2,500 (S148 p. 73; S92 p. 753)')
unit('GB-CW', "Cornwallis's field army", 'Cornwallis', CR, 'Great Britain', 'Infantry', 'Army', 'S244; S148; S87', 'No number is shown until a British return is read (Morgan, 10 Dec 2026; GRH08)')
unit('GB-SU', "Sumter's brigade (militia)", 'Sumter (militia)', US, 'United States', 'Dragoons', 'Detachment', 'S148', 'About 300 at Fish Dam Ford, upward of 1,000 at Blackstock\'s (S148 pp. 124-125)')
unit('GB-MA', "Marion's men (militia)", 'Marion (militia)', US, 'United States', 'Dragoons', 'Detachment', 'S148; S244', 'About 50 at Black Mingo in September (S148 p. 124)')

J = 'Greene riding south'
g = [
 pos('GB-GR-01', C0, 'GB-GR', 'westpoint', '1780-10-20', '1780-10-21', 'Greene, commanding at West Point', 'S244 pp. 388, 412-414', '', where='West Point, N.Y.', callout="West Point: Washington's letter of 14 Oct names Greene for the South. He leaves on the morning of 21 Oct.", notes='He had commanded at West Point since early Oct; the page opens on 20 Oct. Left on the morning of 21 Oct (S244 p. 413 n. 5, the editors; p. 414, Greene to Hughes, 20 Oct)'),
 pos('GB-GR-02', C0, 'GB-GR', 'preakness', '1780-10-22', '1780-10-23', J, 'S244 pp. 421-426', '', where="Preakness, N.J. (Washington's headquarters)", callout="Preakness, 22 Oct: Washington gives Greene his orders for the southern command."),
 pos('GB-GR-03', C0, 'GB-GR', 'philadelphia', '1780-10-27', '1780-11-03', J, 'S244 pp. 436-437, 462', '', where='Philadelphia', callout='Philadelphia, 27 Oct to 3 Nov: Congress approves him on 30 Oct, but has no money or clothing to give.', notes='By 27 Oct (dateline); left 3 Nov ("this moment setting out", p. 462)'),
 pos('GB-GR-04', C0, 'GB-GR', 'headofelk', '1780-11-05', '1780-11-05', J, 'S244 p. 463', '', where='Head of Elk, Md.', notes='One dateline, 5 Nov; no second source'),
 pos('GB-GR-05', C0, 'GB-GR', 'annapolis', '1780-11-10', '1780-11-10', J, 'S244 pp. 472-473, 479; S92 p. 749', '', where='Annapolis, Md.', callout='Annapolis, 10 Nov: Maryland promises help but has "neither money or credit".'),
 pos('GB-GR-06', C0, 'GB-GR', 'mountvernon', '1780-11-12', '1780-11-13', J, 'S244 p. 478', '', where='Mount Vernon, Va.', notes='Arrived about noon on 12 Nov, left before dawn on 13 Nov (GRH05)'),
 pos('GB-GR-07', C0, 'GB-GR', 'richmond', '1780-11-16', '1780-11-21', J, 'S244 pp. 484-485, 500', '', where='Richmond, Va.', callout='Richmond, 16 to 21 Nov: Virginia has no clothing or wagons to give. Steuben is left to command there and send the troops on.', notes='Arrived the evening of 16 Nov (GRH04). By Fredericksburg and Petersburg, which are not drawn (Morgan, 10 Dec 2026)'),
 pos('GB-GR-08', C0, 'GB-GR', 'hillsborough', '1780-11-26', '1780-11-27', J, 'S244 p. 506; S92 p. 749', '', where='Hillsborough, N.C.', notes='Arrived the evening of 26 Nov (GRH06); the army had already marched for Salisbury and Charlotte'),
 pos('GB-GR-09', C0, 'GB-GR', 'salisbury', '1780-12-01', '1780-12-01', J, 'S244 pp. 512-513', '', where='Salisbury, N.C.', callout='Salisbury, 1 Dec: Greene orders the Yadkin surveyed for boats that "draw little more Water than a common Canoe".'),
 pos('GB-GR-10', C0, 'GB-GR', 'charlotte', '1780-12-02', '1780-12-03', J, 'S244 pp. 542-543; S148 p. 125; S92 p. 749', '', where='Charlotte, N.C.', callout='Charlotte, 2 Dec: Greene reaches the army. He takes command on 3 Dec.'),
]
track(BRIEF, 'GB-GR', g, 'Greene', 'headquarters', end_state='merges', end_into='GB-SA', end_text='Greene takes command of the Southern Army at Charlotte on 3 Dec 1780.', end_sources='S148; S244')
for i, (a, b, roads) in enumerate([('GB-GR-02', 'GB-GR-03', 'SB76-ROAD-NY-PHILADELPHIA'), ('GB-GR-03', 'GB-GR-04', 'SB76-ROAD-PHILADELPHIA-BALTIMORE'),
                                   ('GB-GR-04', 'GB-GR-05', 'SB76-ROAD-PHILADELPHIA-BALTIMORE; SB76-ROAD-BALTIMORE-ANNAPOLIS'), ('GB-GR-06', 'GB-GR-07', 'SB76-ROAD-ALEXANDRIA-FALMOUTH; SB76-ROAD-FALMOUTH-PETERSBURG'),
                                   ('GB-GR-07', 'GB-GR-08', 'SB76-ROAD-FALMOUTH-PETERSBURG; SB76-ROAD-PETERSBURG-OCCANEECHEE'), ('GB-GR-08', 'GB-GR-09', 'NC75-ROAD-TRADING-PATH-NE'), ('GB-GR-09', 'GB-GR-10', 'NC75-ROAD-CHARLOTTE-SALISBURY')], 1):
    RTE.add({'route_id': 'RT-GB-GR-%02d' % i, 'campaign_id': C0, 'unit_id': 'GB-GR', 'from_pos_id': a, 'to_pos_id': b, 'confidence': 'low', 'playback': 'yes', 'along_recon': roads,
             'notes': "Along roads traced from Sayer & Bennett 1776 and Mouzon 1775. Greene's letters name his stops, not his roads: inferred, low (SR-21). Whether he passed through Baltimore is not stated"})

sa = [pos('GB-SA-01', C0, 'GB-SA', 'hillsborough', '1780-10-20', '1780-11-26', 'The Southern Army under Gates', 'S244 pp. 506, 543, 545; S148 pp. 73-74', '', where='Hillsborough, N.C.', show_to='1780-11-20',
          basis='The army had left Hillsborough for Salisbury and Charlotte before Greene arrived on 26 Nov (S244 p. 506). The day it marched is not in the sources read: the march is drawn from 20 Nov', notes='Smallwood\'s advance lay toward the Waxhaws (S244 p. 543); not drawn'),
      pos('GB-SA-02', C0, 'GB-SA', 'charlotte', '1780-12-02', '1780-12-19', 'The Southern Army: about 1,500 fit for duty', 'S244 pp. 542-543; S148 pp. 73-74, 125; S87 p. 96', '', where='Charlotte, N.C.', show_from='1780-11-28',
          basis='At Charlotte when Greene arrived on 2 Dec (S244 p. 542); Gates had arrived first (p. 543). When it came in is not in the sources read: drawn arriving 28 Nov', callout='The Southern Army at Charlotte: about 1,500 fit for duty, 949 of them Continentals.'),
      # the concept: plans, never steps (BP-50)
      pos('GB-SA-P1', C0, 'GB-SA', 'cheraw', '1780-12-16', '1780-12-19', 'Main army', 'S244 p. 590; S137; S148 p. 74; S92 p. 750', '', method='inferred', conf='low', where='The Cheraws, on the Pee Dee',
          intent='plan', intent_basis='Greene to Morgan, 16 Dec 1780; Greene to Washington, 28 Dec 1780', callout="Greene's plan, 16 Dec: the main army to a camp of repose on the Pee Dee, where it can be fed and cover Cross Creek.",
          notes='The march itself (20 to 26 Dec) belongs to Phase I, on sc-orientation: here only the arrow ahead'),
      pos('GB-SA-P2', C0, 'GB-SA', 'catawba_west', '1780-12-16', '1780-12-19', 'Morgan', 'S244 pp. 589-590; S137; S148 p. 74; S87 p. 96', '', method='inferred', conf='low', where='West of the Catawba',
          intent='plan', intent_basis='Greene to Morgan, 16 Dec 1780', callout='Greene\'s plan, 16 Dec: Morgan to act west of the Catawba "either offensively or defensively," protect the country, "spirit up the people" and gather magazines.',
          notes='Morgan had 320 light infantry, 200 Virginia militia and about 80 cavalry (S244 p. 590 n. 2, the editors; S92 p. 755). The destination differs between the two letters (GRH09)')]
track(BRIEF, 'GB-SA', sa, 'Southern Army', 'army', end_state='stays')
track(BRIEF, 'GB-WA', [
    pos('GB-WA-01', C0, 'GB-WA', 'preakness', '1780-10-20', '1780-11-27', "Washington's main army, in camp", 'S244 pp. 469-470; S247', '', where='Camp near Passaic Falls and Preakness, N.J.', notes='Headquarters Passaic Falls, 8 Nov (dateline); broke camp 27 Nov (S247). GRH13'),
    pos('GB-WA-02', C0, 'GB-WA', 'highlands', '1780-12-01', '1780-12-19', "Washington's main army, in winter quarters", 'S247', '', method='inferred', conf='low', where='Winter quarters in the Hudson Highlands (headquarters New Windsor, N.Y.)',
        basis='Broke camp on 27 Nov for winter quarters (S247). The day the army was in its quarters is not in the sources read: drawn from 1 Dec')], 'Washington', 'army', end_state='stays')
track(BRIEF, 'GB-FR', [
    pos('GB-FR-01', C0, 'GB-FR', 'newport', '1780-10-20', '1780-12-19', 'The French army and squadron, blockaded', 'S148 pp. 72, 121; S244 p. 470; S250', '', where='Newport, R.I.', notes='At Newport since 11 Jul 1780 (S148 p. 121)'),
    pos('GB-FR-H1', C0, 'GB-FR', 'portsmouth', '1780-11-03', '1780-11-08', 'French', 'S244 pp. 462, 470', '', method='inferred', conf='low', where='The lower Chesapeake, Virginia', via='40.6, -71.5; 38.0, -74.2; 36.95, -75.8',
        intent='hope', intent_basis='Greene to Washington, 3 Nov 1780; Washington to Greene, 8 Nov 1780', callout='Greene hoped, 3 Nov, that Rochambeau and Ternay would land in Virginia. Washington answered, 8 Nov: the British fleet still blockades Newport.',
        basis='Shown from the day Greene wrote (3 Nov) to the day Washington answered (8 Nov)', notes='Greene himself wrote that it would be thought too hazardous. He also hoped for Lauzun\'s legion; Washington said it could not be spared (text only)')], 'French', 'army', end_state='stays')
track(BRIEF, 'GB-CL', [pos('GB-CL-01', C0, 'GB-CL', 'newyork', '1780-10-20', '1780-12-19', "Clinton's army", 'S148 p. 77; S244 p. 470', '', where='New York')], 'Clinton', 'army', end_state='stays')
track(BRIEF, 'GB-AR', [pos('GB-AR-01', C0, 'GB-AR', 'off_newport', '1780-10-20', '1780-12-19', "Arbuthnot's squadron, blockading the French", 'S244 p. 470', '', method='inferred', conf='low', where='Off Newport, R.I.', notes='A second source is wanted')], 'Arbuthnot', 'squadron', end_state='stays')
le = [pos('GB-LE-01', C0, 'GB-LE', 'portsmouth', '1780-10-31', '1780-11-22', "Leslie's expedition: 2,500", 'S244 pp. 448, 486, 490; S148 p. 73', '', where='Portsmouth, Va.',
          basis='Greene, 31 Oct: landed at Portsmouth (S244 p. 448); 19 Nov: Portsmouth evacuated (p. 486); left the bay 22 Nov (p. 490 n. 2, the editors). The day it landed is not in the sources read: shown from 31 Oct'),
      pos('GB-LE-02', C0, 'GB-LE', 'charleston_bar', '1780-12-14', '1780-12-19', "Leslie's expedition, off Charleston", 'S137; S148 p. 73', '', method='inferred', conf='low', where='Off Charleston bar',
          callout="Leslie's 2,500 leave Virginia on 22 Nov and are off Charleston bar on 14 Dec, to join Cornwallis.", notes='Landed 21 Dec (S137), after this page ends. GRH03. The course text gives this expedition to Arnold; the chapter follows Leslie (GRH02)')]
track(BRIEF, 'GB-LE', le, 'Leslie', 'detachment', end_state='stays', origin='arrives', origin_text='Sent from New York by Clinton. Greene heard on 31 Oct that it had landed at Portsmouth.', origin_sources='S244; S148')
RTE.add({'route_id': 'RT-GB-LE-01', 'campaign_id': C0, 'unit_id': 'GB-LE', 'kind': 'voyage', 'from_pos_id': 'GB-LE-01', 'to_pos_id': 'GB-LE-02', 'waypoints (lat, lon; ...)': '36.83444, -76.34167; 36.95, -75.8; 35.0, -75.0; 33.6, -77.4; 32.7, -79.75',
         'confidence': 'low', 'playback': 'yes', 'notes': 'Schematic: by sea round Cape Hatteras. The track of the convoy is not in the sources read (S244 p. 450 n. 5 has it by the Cape Fear)'})
track(BRIEF, 'GB-CW', [
    pos('GB-CW-01', C0, 'GB-CW', 'winnsboro', '1780-10-20', '1780-12-19', "Cornwallis's field army (Rawdon commanding in his illness)", 'S244 p. 543; S148 p. 73; S87 p. 95', '', where='Winnsboro, S.C.', basis='At Winnsboro from late Oct 1780 (S148 p. 73); the page opens with it there'),
    pos('GB-CW-P1', C0, 'GB-CW', 'salisbury', '1780-12-08', '1780-12-14', 'Cornwallis', 'S166 p. 996; S148 p. 74; S87 p. 96', '', method='inferred', conf='low', where='Into North Carolina, toward Salisbury (schematic)',
        intent='plan', intent_basis='Cornwallis to Germain, 17 Mar 1781 (his plan for the winter\'s campaign, told after the event)',
        callout='Cornwallis\'s plan, told to Germain 17 Mar 1781: with Leslie, invade North Carolina, "leaving South Carolina in security".',
        basis='Dec 1780, as he later described it. No letter of Dec 1780 stating the plan was read. Shown 8 to 14 Dec so that it does not lie over Greene\'s plan of 16 Dec', notes='Rawdon to hold South Carolina; destroy or drive off Morgan; get between Greene and Virginia')], 'Cornwallis', 'army', end_state='stays')
track(BRIEF, 'GB-SU', [
    pos('GB-SU-01', C0, 'GB-SU', 'fishdam', '1780-11-09', '1780-11-09', "Sumter's brigade: about 300", 'S148 p. 124', '', where='Fish Dam Ford, Broad River'),
    pos('GB-SU-02', C0, 'GB-SU', 'blackstock', '1780-11-20', '1780-11-20', "Sumter's brigade: upward of 1,000", 'S148 p. 125', '', where="Blackstock's, Tyger River", notes='Sumter was wounded here')], 'Sumter (militia)', 'detachment', end_state='stays', origin='arrives', origin_text='Sumter\'s militia, in the field on the Broad and the Tyger.', origin_sources='S148')
track(BRIEF, 'GB-MA', [
    pos('GB-MA-01', C0, 'GB-MA', 'tearcoat', '1780-10-25', '1780-10-25', "Marion's men", 'S148 p. 124; S244 p. 519', '', where='Tearcoat Swamp'),
    pos('GB-MA-02', C0, 'GB-MA', 'halfway', '1780-12-12', '1780-12-12', "Marion's men", 'S116; S118; S132', '', where='Halfway Swamp')], 'Marion (militia)', 'detachment', end_state='stays', origin='arrives', origin_text='Marion\'s militia, between the Santee and the Black River.', origin_sources='S148; S244')

# the brief's places and who held them
place('GBP01', BRIEF, 'Preakness', 'post', 'preakness', 'S121; S244')
place('GBP02', BRIEF, 'Portsmouth', 'town', 'portsmouth', 'S121; S244')
HB = [('CBP06', 'CR', 'Clinton\'s army holds New York', 'S148 p. 77; S244 p. 470', 'GBE09'), ('CBP03', 'US', 'The French army and squadron, at Newport since 11 Jul 1780', 'S148 pp. 72, 121', 'GBE10'),
      ('CBP22', 'CR', 'Cornwallis\'s army in winter quarters', 'S244 p. 543; S148 p. 73', 'GBE11'), ('CBP24', 'US', 'The Southern Army\'s post; Greene took command here on 3 Dec', 'S244 p. 542; S148 p. 125', 'GBE07'),
      ('CBP07', 'US', 'The seat of Congress', 'S244 p. 436', 'GBE03'), ('GBP01', 'US', 'Washington\'s headquarters, 8 Oct to 27 Nov 1780', 'S244 pp. 421-424; S247', 'GBE02')]
for cid, by, basis, src, ev in HB: held(cid, 1, '1780-10-20', by, basis, src, ev)
for cid in ('CBP17', 'CBP18', 'CBP19', 'CBP20', 'CBP21', 'CBP23'):
    held(cid, 1, '1780-10-20', 'CR', 'A British post: Coakley and Conn name the ports and the chain of interior posts; Greene, 7 Dec, describes Camden and Ninety Six as fortified', 'S148 p. 70; S244 p. 543')
held('GBP02', 1, '1780-10-31', 'CR', 'Leslie\'s expedition landed (Greene, 31 Oct)', 'S244 p. 448', 'GBE06')
held('GBP02', 2, '1780-11-22', 'US', 'Leslie evacuated Portsmouth and left the bay on 22 Nov', 'S244 pp. 486, 490', 'GBE06')

def event(eid, camp, d0, d1, name, summary, src, pos_ids='', timeline='name', notes=''):
    EVT.add({'event_id': eid, 'campaign_id': camp, 'time_earliest': d0, 'time_latest': d1, 'name': name, 'summary': summary, 'pos_ids': pos_ids, 'source_ids': src, 'timeline': timeline, 'notes': (notes + ' ' if notes else '') + DRAFT})
event('GBE01', C0, '1780-10-20', '1780-10-21', 'Greene leaves West Point', "Washington's letter of 14 Oct tells Greene he is to command in the South. He gives up a visit home and leaves West Point on the morning of 21 Oct.", 'S244 pp. 388, 412-414')
event('GBE02', C0, '1780-10-22', '1780-10-22', "Washington's orders at Preakness", "At his headquarters at Preakness, Washington gives Greene his orders for the southern command.", 'S244 pp. 421-424', 'GB-GR-02; GB-WA-01')
event('GBE03', C0, '1780-10-27', '1780-11-03', 'Philadelphia: Congress approves Greene', 'Congress approves the appointment on 30 Oct and adds Maryland and Delaware to his department. It has no money or clothing to give. Greene writes his estimate to Washington on 31 Oct.', 'S244 pp. 436-437, 448, 462', 'GB-GR-03')
event('GBE04', C0, '1780-11-10', '1780-11-10', 'Annapolis', 'Maryland promises help but has "neither money or credit"; Gist is left to forward recruits.', 'S244 pp. 472-473, 479; S92 p. 749')
event('GBE05', C0, '1780-11-16', '1780-11-21', 'Richmond: Steuben left in Virginia', 'Virginia has no clothing or wagons to give. Greene leaves Steuben to command there and forward the Virginia troops, and orders the rivers surveyed.', 'S244 pp. 485-487, 500')
event('GBE06', C0, '1780-10-31', '1780-11-22', 'Leslie in the Chesapeake', "Leslie's 2,500 land at Portsmouth; on 22 Nov they leave the bay for Charleston, to join Cornwallis.", 'S244 pp. 448, 486, 490; S148 p. 73', 'GB-LE-01')
event('GBE07', C0, '1780-12-02', '1780-12-03', 'Greene takes command at Charlotte', 'Greene reaches the Southern Army at Charlotte on 2 Dec and takes command on 3 Dec: about 1,500 men fit for duty, 949 of them Continentals.', 'S244 pp. 542-544; S148 pp. 73-74, 125', 'GB-GR-10; GB-SA-02')
event('GBE08', C0, '1780-12-16', '1780-12-16', "Greene's orders to Morgan", "Greene divides the army: his orders of 16 Dec send Morgan west of the Catawba, and the main army is to move to a camp on the Pee Dee. A plan on this page; the marches begin on 20 Dec.", 'S244 pp. 589-590; S137')
event('GBE09', C0, '1780-10-20', '1780-12-19', 'Clinton holds New York', "Clinton's army holds New York.", 'S148 p. 77; S244 p. 470', 'GB-CL-01', 'dot')
event('GBE10', C0, '1780-10-20', '1780-12-19', 'The French at Newport, blockaded', "Rochambeau's army and Ternay's squadron lie at Newport, blockaded by Arbuthnot's fleet.", 'S148 pp. 72, 121; S244 p. 470', 'GB-FR-01; GB-AR-01', 'dot')
event('GBE11', C0, '1780-10-20', '1780-12-19', 'Cornwallis at Winnsboro', "Cornwallis's army lies at Winnsboro, half way between Camden and Ninety Six, waiting for Leslie.", 'S244 p. 543; S148 p. 73', 'GB-CW-01', 'dot')
OLD = {r['event_id']: r for r in csv.DictReader(open(data_io.path(RW, 'Events'), encoding='utf-8', newline=''))}
OLDC = {r['clash_id']: r for r in csv.DictReader(open(data_io.path(RW, 'Clashes'), encoding='utf-8', newline=''))}
for n, (sce, scc, key, pid) in enumerate([('SCE33', 'SCC33', 'tearcoat', 'GB-MA-01'), ('SCE34', 'SCC34', 'fishdam', 'GB-SU-01'), ('SCE35', 'SCC35', 'blackstock', 'GB-SU-02'), ('SCE37', 'SCC37', 'halfway', 'GB-MA-02')], 1):
    e, c = OLD[sce], OLDC[scc]
    event('GBE%d' % (11 + n), C0, e['time_earliest'], e['time_latest'] or e['time_earliest'], e['name'], e['summary'], e['source_ids'], pid, notes='As %s of sc-orientation, shown here because it fell while Greene rode south.' % sce)
    clash('GBC%02d' % n, BRIEF, 'GBE%d' % (11 + n), c['won_by'], c['result'], key, c['source_ids'], kind=c['kind'] or 'fight', where=c['place'], notes='As %s (sc-orientation), with its sources.' % scc)

leg(BRIEF, 'leg', '1780-10-20', '1780-12-03', "Greene's journey south", "Greene leaves West Point on 21 Oct, takes Washington's orders at Preakness on 22 Oct, and rides south by Philadelphia, Annapolis, Richmond, Hillsborough and Salisbury, asking each state for men, clothing and wagons and getting promises. Leslie's 2,500 leave Virginia for Charleston on 22 Nov. Greene reaches the army at Charlotte on 2 Dec and takes command on 3 Dec.",
    'S244 pp. 413-414, 421-426, 436-437, 462-463, 472-473, 478, 485-487, 490, 506, 512-513, 542-543; S148 pp. 73, 125; S92 p. 749')
leg(BRIEF, 'leg', '1780-12-03', '1780-12-19', "What each commander means to do", "The dashed arrows are plans, not moves. Cornwallis, by his own later account, means to invade North Carolina once Leslie joins him. Greene must move to where his army can be fed: on 16 Dec he orders Morgan west of the Catawba and prepares to take the main army to a camp on the Pee Dee. Coakley and Conn read the division as a deliberate gamble: Greene broke the principle of mass to gain maneuver, and would not fight until he was stronger.",
    'S244 pp. 543-544, 589-590; S137; S166 p. 996; S148 p. 74; S87 p. 96')
leg(BRIEF, 'end', '1780-12-19', '1780-12-19', 'Where things stood on 19 December 1780', "Greene holds Charlotte with about 1,500 men fit for duty. Cornwallis waits at Winnsboro for Leslie, who is off Charleston bar. The British hold every post from Savannah to Camden.",
    'S244 pp. 542-544; S148 pp. 70, 73-74; S137', bridge='On 20 Dec the main army marches for the Pee Dee and Morgan sets out for the country west of the Catawba.')


# ================================================================ 4. greene-sc-1781 (Phases III and IV)
PBS.add({'playback_id': PAGE, 'battle_file_id': 'greene-sc-1781', 'campaign_id': C1, 'title': 'Greene in South Carolina, 29 March to 9 September 1781',
         'subtitle': "Greene turns south, the British posts fall one by one, and the armies meet at Eutaw Springs (preview)", 'time_unit': 'day', 'time_zero': '1781-03-29', 'time_start': '1781-03-29', 'time_end': '1781-09-09',
         'calendar_first': '1781-03-29', 'days_numbered': 'no', 'origin_lat': 33.9, 'origin_lon': -80.7, 'west': -82.7, 'south': 32.4, 'east': -78.6, 'north': 35.9, 'opening_label': 'The end of March 1781',
         'opening_text': "29 Mar 1781. Greene's army is at Ramsay's Mill on the Deep River in North Carolina; Cornwallis is marching for Wilmington. In South Carolina Rawdon holds Camden and a chain of posts. Press play: the map runs a day at a time, in eight legs. A draft: Morgan has not read its texts."})
CAR = {r['setting']: r['value'] for r in csv.DictReader(open(data_io.path(RW, 'Playback settings'), encoding='utf-8', newline='')) if r['playback_id'] == 'greene-carolina-campaign'}
setting(PAGE, 'based_on', ['orientation', 'us-maps', 'greene-preview'])
setting(PAGE, 'page_title', 'Greene in South Carolina, 1781 (preview)'); setting(PAGE, 'clock_title', 'Greene in South Carolina 1781')
for k in ('bases.1.id', 'bases.1.label', 'bases.1.short', 'bases.1.recon', 'bases.1.terrain', 'bases.2.use', 'bases.2.id', 'sides.CR.short', 'sides.CR.name', 'orientation.flags.sides'):
    setting(PAGE, k, CAR[k], why='As greene-carolina-campaign: the same regional map of the Carolinas (sc-1775) and the same words for the sides')
setting(PAGE, 'about', ["Greene's campaign in South Carolina from his turn south at Ramsay's Mill to the battle of Eutaw Springs, 29 March to 9 September 1781, as a preview for HIST 340. Hobkirk's Hill, Ninety Six and Eutaw Springs are clashes on this map, not full battles.",
                        "Each force is one symbol. A town is placed from a gazetteer; a camp, a ferry or a tavern the sources name but do not place is drawn from a stated distance and marked inferred and low. Where no source names a road, a march is a straight dashed line.",
                        "A draft, placed on 11 Dec 2026 from the event list Morgan approved that day; he has not read its texts. Greene's letters after March 1781 (Greene Papers, vols. VII to IX) were not at hand: the dates rest on Johnson (1822), McCrady (1902), Lee's Memoirs, and Coakley and Conn's chronology."])
for i, (at, centre, km_, ease, what) in enumerate([('1781-03-29', '35.588, -79.024; 33.4608, -81.985; 32.79417, -79.94194', 100, 3, "The page opens wide: Ramsay's Mill, Augusta and Charleston all in view"),
                                                   ('1781-04-17', '34.14694, -82.02444; 33.37444, -79.29389; 34.27133, -80.60433; 32.79417, -79.94194', 50, 6, 'As Greene nears Camden the camera eases in to South Carolina: Ninety Six, Georgetown, Camden and Charleston in view'),
                                                   ('1781-08-22', '33.99444, -80.52972; 33.965, -81.041; 33.19667, -80.00667', 20, 6, 'The last leg: the High Hills, the Congaree and Monck\'s Corner in view, Eutaw Springs between them')], 1):
    setting(PAGE, 'camera.keyframes.%d.at' % i, at, what); setting(PAGE, 'camera.keyframes.%d.centre' % i, centre); setting(PAGE, 'camera.keyframes.%d.scale_km' % i, km_, 'What the scale bar reads at 1440 by 900, or wider to keep the places named in view'); setting(PAGE, 'camera.keyframes.%d.ease_seconds' % i, ease)

unit('GS-GR', "Greene's army", 'Greene', US, 'United States', 'Infantry', 'Army', 'S148; S182; S132', 'About 1,550 at Hobkirk\'s Hill; about 1,000 Continentals before Ninety Six; 2,200 at Eutaw Springs (S148 pp. 128-129, 132)')
unit('GS-LE', "Lee's Legion", 'Lee', US, 'United States', 'Cavalry', 'Detachment', 'S182; S167; S148; S132', 'Horse and foot. Detached to Marion on 6 Apr; back with the army before Ninety Six')
unit('GS-MA', "Marion's brigade (militia)", 'Marion (militia)', US, 'United States', 'Dragoons', 'Detachment', 'S182; S148; S132', '')
unit('GS-SU', "Sumter's brigade (militia and state troops)", 'Sumter (militia)', US, 'United States', 'Dragoons', 'Detachment', 'S148; S132; S182', '')
unit('GS-RW', "Rawdon's field force", 'Rawdon', CR, 'Great Britain', 'Infantry', 'Army', 'S148; S182; S132', 'About 900 at Hobkirk\'s Hill; about 1,700 foot and 150 horse on the march to Ninety Six (S132 p. 292)')
unit('GS-ST', "Stewart's field force", 'Stewart', CR, 'Great Britain', 'Infantry', 'Army', 'S148; S182; S132', 'Lt. Col. Alexander Stewart (Johnson\'s spelling; McCrady writes Stuart). About 2,000 at Eutaw Springs (S148 p. 132)')

gr = [
 pos('GS-GR-01', C1, 'GS-GR', 'ramsay', '1781-03-29', '1781-04-06', "Greene's army", 'S182 pp. 27, 37-38, 44', '', where="Ramsay's Mill, Deep River, N.C.", basis='At Ramsay\'s Mill on 29 Mar (his letter, GSE01); the march on Camden is dated 7 to 19 Apr (GSE03)'),
 pos('GS-GR-02', C1, 'GS-GR', 'hobkirk', '1781-04-19', '1781-04-25', "Greene's army: about 1,550", 'S182 pp. 44-45, 73-74; S148 p. 128', '', where="Hobkirk's Hill, before Camden", callout="Greene before Camden, 19 Apr, after a march of about 130 miles. He takes post on Hobkirk's Hill.", notes="Shifted to the south-east of Camden beyond Pine Tree Creek on 21 to 23 Apr and came back on the 24th (GSE05): not drawn"),
 pos('GS-GR-03', C1, 'GS-GR', 'saunders', '1781-04-25', '1781-05-09', "Greene's army", 'S182 pp. 84, 111-112', '', method='inferred', conf='low', where="Saunders' Creek, north of Camden", notes="After the battle. On 3 May he moved west of the Wateree, and on 8 May fell back behind Colonel's Creek before Rawdon (GSE08, left off the main path): not drawn"),
 pos('GS-GR-04', C1, 'GS-GR', 'granby', '1781-05-16', '1781-05-17', "Greene's army, on the Congaree", 'S132 pp. 265, 277; S148 p. 129', '', method='inferred', conf='low', where='The Congaree, by Fort Granby', coord_precision_m=15000,
     basis='On 17 May Greene wrote to Sumter, ordered the posts levelled and marched west (GSE14); where on the Congaree he lay is not in the sources read. Drawn at Fort Granby, which fell on 15 May'),
 pos('GS-GR-05', C1, 'GS-GR', 'ninetysix', '1781-05-22', '1781-06-19', "Greene's army: about 1,000 Continentals", 'S148 p. 129; S118; S128; S132 pp. 279, 298-299', '', where='Before Ninety Six', callout="Greene opens the siege of Ninety Six, 22 May: about 1,000 Continentals against Cruger's 550 Loyalists."),
 pos('GS-GR-06', C1, 'GS-GR', 'tims', '1781-06-25', '1781-07-01', "Greene's army", 'S132 pp. 299, 301; S148 p. 129', '', method='inferred', conf='low', where="Tim's Ordinary, east of the Broad", callout="Greene lifts the siege on the night of 19 Jun and falls back over the Saluda, the Enoree, the Tyger and the Broad.",
     basis="At Tim's Ordinary on 25 Jun (McCrady). How long he lay there is not in the sources read: drawn to 1 Jul"),
 pos('GS-GR-07', C1, 'GS-GR', 'before_orangeburg', '1781-07-10', '1781-07-13', "Greene's army with Sumter and Marion: about 2,000", 'S132 pp. 316, 411; S182 p. 165; S167 p. 263', '', method='inferred', conf='low', where='Before Orangeburg',
     callout="Greene, joined by Sumter and Marion, offers battle before Orangeburg, 10 to 13 Jul, and finds the post too strong.", notes='The day differs: 10 Jul (Johnson) or 12 Jul (Lee, from Greene\'s letter). GRH26'),
 pos('GS-GR-08', C1, 'GS-GR', 'highhills', '1781-07-16', '1781-08-22', "Greene's army, in a camp of repose", 'S182 p. 178; S132 pp. 411, 434', '', where='The High Hills of Santee', callout='The camp of repose on the High Hills of Santee, 16 Jul to 22 Aug.'),
 pos('GS-GR-09', C1, 'GS-GR', 'camden', '1781-08-24', '1781-08-25', "Greene's army", 'S182 pp. 216-217; S132 p. 437', '', method='inferred', conf='low', where='Camden (the Wateree crossing)',
     basis='Broke camp on 22 Aug and went up the Wateree to cross at Camden, the swamps being flooded; at Howell\'s Ferry on 28 Aug. The day he crossed is not in the sources read: drawn 24 to 25 Aug'),
 pos('GS-GR-10', C1, 'GS-GR', 'howell', '1781-08-28', '1781-09-02', "Greene's army", 'S132 pp. 437-438; S182 p. 217', '', method='inferred', conf='low', where="Howell's Ferry, on the Congaree", callout="Greene at Howell's Ferry on the Congaree, 28 Aug, by way of Camden: the swamps of the Wateree are flooded."),
 pos('GS-GR-11', C1, 'GS-GR', 'motte', '1781-09-04', '1781-09-05', "Greene's army", 'S182 pp. 217-218; S132 pp. 438, 440', '', method='inferred', conf='low', where="Motte's", basis="Moved slowly down to Motte's, where the baggage was left; marched on 5 Sep (GSE36, GSE38). The day he reached Motte's is not in the sources read: drawn from 4 Sep"),
 pos('GS-GR-12', C1, 'GS-GR', 'burdell', '1781-09-07', '1781-09-07', "Greene's army: 2,200", 'S182 p. 218; S132 pp. 440-442; S148 p. 132', '', method='inferred', conf='low', where="Burdell's Tavern, seven miles from the Eutaws"),
 pos('GS-GR-13', C1, 'GS-GR', 'eutaw', '1781-09-08', '1781-09-08', "Greene's army: 2,200", 'S148 p. 132; S132 pp. 446-463; S182 pp. 219-232', '', where='Eutaw Springs'),
 pos('GS-GR-14', C1, 'GS-GR', 'burdell', '1781-09-08', '1781-09-09', "Greene's army", 'S182 p. 232', '', method='inferred', conf='low', where="Burdell's Tavern", show_from='1781-09-09', notes='Johnson: he withdrew to Burdell\'s, seven miles off, the nearest water'),
]
track(PAGE, 'GS-GR', gr, 'Greene', 'army', end_state='stays')
rw = [
 pos('GS-RW-01', C1, 'GS-RW', 'camden', '1781-03-29', '1781-04-25', "Rawdon's garrison of Camden", 'S148 p. 128; S182 pp. 45, 75', '', where='Camden'),
 pos('GS-RW-02', C1, 'GS-RW', 'hobkirk', '1781-04-25', '1781-04-25', "Rawdon's force: about 900", 'S148 p. 128; S182 pp. 75-84', '', where="Hobkirk's Hill"),
 pos('GS-RW-03', C1, 'GS-RW', 'camden', '1781-04-25', '1781-05-10', "Rawdon's force", 'S148 p. 128; S182 pp. 110, 118; S132 pp. 215, 228; S167 p. 228', '', where='Camden', show_from='1781-04-26',
     callout="Watson's column joins Rawdon in Camden on 7 May. On the night of 9 to 10 May he burns his stores and leaves the town.", notes='Watson reached Camden on 7 May (Lee; McCrady, from Rawdon\'s letter) or 6 May (Johnson): GRH17. Watson\'s column is not drawn'),
 pos('GS-RW-04', C1, 'GS-RW', 'nelson', '1781-05-13', '1781-05-15', "Rawdon's force", 'S132 pp. 253-254', '', method='inferred', conf='low', where="Nelson's Ferry, Santee River", callout="Rawdon crosses the Santee at Nelson's Ferry, 13 to 14 May, too late to save Fort Motte or Fort Granby."),
 pos('GS-RW-05', C1, 'GS-RW', 'moncks', '1781-05-24', '1781-06-01', "Rawdon's force", 'S132 pp. 253-254', '', where="Monck's Corner", basis="There by 24 May (McCrady, from Rawdon's letter to Cornwallis of that day). How long he stayed is not in the sources read: drawn to 1 Jun"),
 pos('GS-RW-06', C1, 'GS-RW', 'charleston', '1781-06-03', '1781-06-07', "Rawdon's force: about 1,700 foot and 150 horse", 'S132 pp. 287-289, 292; S182 p. 146', '', method='inferred', conf='low', where='Charleston', coord_precision_m=10000,
     basis="Marched on 7 Jun and was joined on the way by Doyle from Monck's Corner (GSE21), so he set out from below it; the regiments from Cork had landed at Charleston by 5 Jun (GSE19). Where he formed the column is not in the sources read",
     callout='Three regiments from Cork land at Charleston by 5 Jun. On 7 Jun Rawdon marches to relieve Ninety Six.'),
 pos('GS-RW-07', C1, 'GS-RW', 'ninetysix', '1781-06-21', '1781-06-22', "Rawdon's force: about 2,000", 'S132 p. 301', '', where='Ninety Six', callout='Rawdon enters Ninety Six on 21 Jun at 14:00.',
     basis='Entered Ninety Six on 21 Jun at 14:00 (McCrady); the pursuit to the Enoree is dated 24 to 25 Jun (GSE24). The day he set out is not in the sources read: drawn leaving on 22 Jun'),
 pos('GS-RW-08', C1, 'GS-RW', 'enoree', '1781-06-24', '1781-06-25', "Rawdon's force: about 2,000", 'S132 p. 301; S167 p. 268', '', method='inferred', conf='low', where='The Enoree'),
 pos('GS-RW-09', C1, 'GS-RW', 'ninetysix', '1781-06-27', '1781-06-29', "Rawdon's force", 'S132 pp. 306-308', '', where='Ninety Six', basis='Back at Ninety Six, where he left Cruger to bring off the garrison, and marched on 29 Jun (McCrady). The day he was back is not in the sources read: drawn from 27 Jun'),
 pos('GS-RW-10', C1, 'GS-RW', 'congarees', '1781-07-03', '1781-07-05', "Rawdon's force: 800 foot and 60 horse", 'S132 pp. 306-308', '', method='inferred', conf='low', where='The Congarees', basis='Marched for the Congarees, where Stewart was to meet him on 3 Jul (McCrady); the days there are inferred'),
 pos('GS-RW-11', C1, 'GS-RW', 'orangeburg', '1781-07-08', '1781-07-20', "Rawdon's force, joined by Stewart", 'S132 pp. 313, 316; S182 pp. 162-165', '', where='Orangeburg', callout='Rawdon and Stewart join at Orangeburg on 8 Jul and hold the brick courthouse.',
     basis='Joined Stewart at Orangeburg on 8 Jul (GSE27). Rawdon then went down to Charleston; the day is not in the sources read: drawn to 20 Jul'),
]
track(PAGE, 'GS-RW', rw, 'Rawdon', 'army', end_state='merges', end_into='GS-ST', end_text='Rawdon goes down to Charleston and sails for England on 21 Aug. Stewart commands in the field.', end_sources='S132; S182')
st = [
 pos('GS-ST-01', C1, 'GS-ST', 'orangeburg', '1781-07-20', '1781-08-05', "Stewart's field force", 'S132 pp. 424, 435; S182 p. 217', '', where='Orangeburg', basis='Stewart commanded in the field after Rawdon left; when he moved from Orangeburg is not in the sources read (GSE33): drawn to 5 Aug', method='inferred', conf='low'),
 pos('GS-ST-02', C1, 'GS-ST', 'congmouth', '1781-08-10', '1781-08-28', "Stewart's field force", 'S132 pp. 424, 435; S182 p. 217', '', method='inferred', conf='low', where='Camp near the mouth of the Congaree', basis='In camp in the hills near the mouth of the Congaree in August; fell back from 28 Aug (GSE33, GSE36). The day he came is not in the sources read: drawn from 10 Aug'),
 pos('GS-ST-03', C1, 'GS-ST', 'eutaw', '1781-09-04', '1781-09-08', "Stewart's field force: about 2,000", 'S182 p. 217; S132 p. 438; S148 p. 132', '', where='Eutaw Springs', callout='Stewart falls back about 40 miles to Eutaw Springs to meet his convoys.', basis='Fell back by forced marches between 28 Aug and 4 Sep (GSE36); the day he camped is not in the sources read'),
 pos('GS-ST-04', C1, 'GS-ST', 'wantoot', '1781-09-09', '1781-09-09', "Stewart's field force", 'S132 pp. 462-464; S148 p. 132', '', method='inferred', conf='low', where='Wantoot, twenty miles from Eutaw'),   # no callout: the retreat box says it (two boxes carried the same sentence)
]
track(PAGE, 'GS-ST', st, 'Stewart', 'army', end_state='retreats', end_text='Stewart retreats toward Fair Lawn on 9 Sep, joins McArthur and halts at Wantoot.', end_sources='S132; S148', origin='continues', origin_track='GS-RW', origin_text='Stewart, who joined Rawdon at Orangeburg on 8 Jul with the 3rd Regiment, now commands the field force.', origin_sources='S132; S182')
RTE.add({'route_id': 'RT-GS-ST-01', 'campaign_id': C1, 'unit_id': 'GS-ST', 'kind': 'retreat', 'from_pos_id': 'GS-ST-03', 'to_pos_id': 'GS-ST-04', 'waypoints (lat, lon; ...)': '%s, %s; %s, %s' % (P['eutaw'][0], P['eutaw'][1], P['wantoot'][0], P['wantoot'][1]),
         'source_ids': 'S132; S148', 'confidence': 'low', 'playback': 'yes', 'retreat': 'yes', 'notes': 'A straight line toward Monck\'s Corner: his road is not named in the sources read'})
le = [
 pos('GS-LE-01', C1, 'GS-LE', 'watson', '1781-04-15', '1781-04-23', "Lee's Legion, with Marion", 'S182 pp. 69-71, 103; S148 p. 128; S118', '', where='Fort Watson', callout='Lee joins Marion on 14 Apr; from 15 Apr they besiege Fort Watson.'),
 pos('GS-LE-02', C1, 'GS-LE', 'motte', '1781-05-08', '1781-05-12', "Lee's Legion, with Marion", 'S148 p. 129; S118; S132 p. 232; S182 p. 110', '', where='Fort Motte'),
 pos('GS-LE-03', C1, 'GS-LE', 'granby', '1781-05-15', '1781-05-15', "Lee's Legion", 'S148 p. 129; S118; S132 pp. 238-239', '', where='Fort Granby'),
 pos('GS-LE-04', C1, 'GS-LE', 'galphin', '1781-05-21', '1781-05-21', "Rudulph's party of Lee's Legion", 'S182 pp. 131-133; S167 p. 237; S148 p. 129; S132 p. 266', '', where='Fort Galphin', callout='Lee rides for Augusta, 75 miles in three days; his men take Fort Galphin on the way, 21 May.'),
 pos('GS-LE-05', C1, 'GS-LE', 'augusta', '1781-05-23', '1781-06-05', "Lee's Legion, with Pickens and Clarke", 'S148 p. 128; S182 pp. 133-134; S118; S132 p. 277', '', where='Augusta', basis='Lee reached Pickens before Augusta on 19 May (Pickens to Greene, 25 May, S182 pp. 131-133); Fort Grierson fell on 24 May (GSE17). Drawn at Augusta from 23 May'),
 pos('GS-LE-06', C1, 'GS-LE', 'ninetysix', '1781-06-18', '1781-06-19', "Lee's Legion", 'S148 p. 129; S132 pp. 298-299', '', where='Before Ninety Six', show_from='1781-06-12', basis='With the army by the assault of 18 Jun, when he took the stockade fort. The day he came from Augusta is not in the sources read: drawn from 12 Jun'),
]
track(PAGE, 'GS-LE', le, 'Lee', 'detachment', end_state='merges', end_into='GS-GR', end_text="Lee's Legion marches on with the army.", end_sources='S132',
      origin='continues', origin_track='GS-GR', origin_text="Lee's Legion, sent ahead from the army on 6 Apr to join Marion across the Pee Dee.", origin_sources='S182; S132')
ma = [
 pos('GS-MA-01', C1, 'GS-MA', 'watson', '1781-04-15', '1781-04-23', "Marion's brigade, with Lee", 'S182 pp. 69-71, 103; S148 p. 128', '', where='Fort Watson'),
 pos('GS-MA-02', C1, 'GS-MA', 'motte', '1781-05-08', '1781-05-12', "Marion's brigade, with Lee", 'S148 p. 129; S118; S132 p. 232', '', where='Fort Motte'),
 pos('GS-MA-03', C1, 'GS-MA', 'georgetown', '1781-06-05', '1781-06-06', "Marion's brigade", 'S132 pp. 286-287', '', where='Georgetown', callout='Marion appears before Georgetown on 5 Jun; that night the garrison leaves by sea.'),
 pos('GS-MA-04', C1, 'GS-MA', 'biggin', '1781-07-16', '1781-07-16', "Marion's brigade, with Sumter", 'S118; S132 pp. 325-331', '', where='Biggin Church'),
 pos('GS-MA-05', C1, 'GS-MA', 'quinby', '1781-07-17', '1781-07-17', "Marion's brigade, with Sumter and Lee", 'S148 p. 130; S118; S132 pp. 333-343', '', where='Quinby Bridge'),
 pos('GS-MA-06', C1, 'GS-MA', 'parkers', '1781-08-30', '1781-08-31', "Marion's brigade: about 200, with Harden", 'S148 p. 131; S132 p. 439', '', where="Parker's Ferry", notes='30 Aug (Coakley and Conn) or 31 Aug (McCrady): GRH20'),
 pos('GS-MA-07', C1, 'GS-MA', 'burdell', '1781-09-07', '1781-09-07', "Marion's brigade", 'S182 pp. 218-219; S132 pp. 440-442', '', method='inferred', conf='low', where="With the army at Burdell's Tavern", basis="Marion was waiting at Laurens's on 5 Sep and marched with the army (GSE38); drawn joining it at Burdell's on 7 Sep"),
]
track(PAGE, 'GS-MA', ma, 'Marion (militia)', 'detachment', end_state='merges', end_into='GS-GR', end_text="Marion's brigade joins Greene's army for the battle.", end_sources='S182; S132',
      origin='arrives', origin_text="Marion's brigade, from across the Pee Dee, joined by Lee's Legion on 14 Apr.", origin_sources='S182')
su = [
 pos('GS-SU-01', C1, 'GS-SU', 'orangeburg', '1781-05-11', '1781-05-11', "Sumter's brigade", 'S148 p. 129; S118; S132', '', where='Orangeburg'),
 pos('GS-SU-02', C1, 'GS-SU', 'granby', '1781-05-17', '1781-06-20', "Sumter's brigade, left on the Congaree", 'S132 pp. 265, 277', '', method='inferred', conf='low', where='On the Congaree', coord_precision_m=15000,
     basis='Greene left Sumter on the Congaree on 17 May (GSE14). Where, and until when, is not in the sources read: drawn at Fort Granby to 20 Jun'),
 pos('GS-SU-03', C1, 'GS-SU', 'biggin', '1781-07-16', '1781-07-16', "Sumter's brigade, with Marion and Lee", 'S118; S132 pp. 325-331', '', where='Biggin Church', callout="Sumter's raid toward Charleston, with Marion and Lee, 13 to 17 Jul."),
 pos('GS-SU-04', C1, 'GS-SU', 'quinby', '1781-07-17', '1781-07-17', "Sumter's brigade, with Marion and Lee", 'S148 p. 130; S118; S132 pp. 333-343', '', where='Quinby Bridge'),
 pos('GS-SU-05', C1, 'GS-SU', 'nelson', '1781-07-22', '1781-07-22', "Sumter's brigade", 'S182 p. 177', '', method='inferred', conf='low', where='Across the Santee (the place is not given)', coord_precision_m=30000,
     basis='Johnson: after the raid Sumter retired across the Santee. Neither the day nor the crossing is given: drawn at Nelson\'s Ferry on 22 Jul'),
]
track(PAGE, 'GS-SU', su, 'Sumter (militia)', 'detachment', end_state='retreats', end_text='After the raid Sumter retires across the Santee.', end_sources='S182',
      origin='arrives', origin_text="Sumter's brigade, from the Broad and the Congaree, where his men had hemmed in Fort Granby since early May.", origin_sources='S182; S132')
RTE.add({'route_id': 'RT-GS-SU-01', 'campaign_id': C1, 'unit_id': 'GS-SU', 'kind': 'retreat', 'from_pos_id': 'GS-SU-04', 'to_pos_id': 'GS-SU-05', 'waypoints (lat, lon; ...)': '%s, %s; %s, %s' % (P['quinby'][0], P['quinby'][1], P['nelson'][0], P['nelson'][1]),
         'source_ids': 'S182', 'confidence': 'low', 'playback': 'yes', 'retreat': 'yes', 'notes': 'A straight line: his road is not named in the sources read'})

# the posts and who held them. Each fall or evacuation is an event Morgan approved (D-128).
POSTS = [('GSP01', 'Camden', 'town', 'camden', 'S122; S148'), ('GSP02', 'Fort Watson', 'fort', 'watson', 'S121; S148'), ('GSP03', 'Fort Motte', 'fort', 'motte', 'S121; S148'), ('GSP04', 'Orangeburg', 'village', 'orangeburg', 'S121; S148'),
         ('GSP05', 'Fort Granby', 'fort', 'granby', 'S121; S134; S148'), ('GSP06', 'Fort Galphin', 'fort', 'galphin', 'S134; S148'), ('GSP07', 'Augusta', 'town', 'augusta', 'S136; S148'), ('GSP08', 'Ninety Six', 'village', 'ninetysix', 'S121; S122; S128'),
         ('GSP09', 'Georgetown', 'port', 'georgetown', 'S121; S132'), ('GSP10', 'Charleston', 'city', 'charleston', 'S121; S148')]
for cid, name, kind, key, src in POSTS:
    place(cid, PAGE, name, kind, key, src)
    held(cid, 1, '1781-03-29', 'CR', 'A British post when Greene turned south: one of the chain of interior posts, or a port (Coakley and Conn)', 'S148 pp. 70, 128-129')
for cid, frm, by, basis, src, ev in [
    ('GSP02', '1781-04-23', 'US', 'Lt. McKay surrenders to Marion and Lee', 'S182 pp. 70, 103; S148 p. 128', 'GSE04'), ('GSP01', '1781-05-10', 'US', 'Rawdon abandons Camden; the works are razed', 'S148 p. 128; S182 p. 118; S132 p. 228', 'GSE10'),
    ('GSP04', '1781-05-11', 'US', 'Sumter takes the post', 'S148 p. 129; S118', 'GSE11'), ('GSP03', '1781-05-12', 'US', 'Lt. McPherson surrenders to Marion and Lee', 'S148 p. 129; S118', 'GSE09'),
    ('GSP05', '1781-05-15', 'US', 'Maj. Maxwell capitulates to Lee', 'S148 p. 129; S118; S132 pp. 238-239', 'GSE13'), ('GSP06', '1781-05-21', 'US', "Taken by Rudulph of Lee's Legion with Hammond's and Harden's militia", 'S182 pp. 131-133; S167 p. 237; S148 p. 129', 'GSE15'),
    ('GSP07', '1781-06-05', 'US', 'Browne capitulates', 'S148 p. 128; S182 p. 134; S118', 'GSE18'), ('GSP09', '1781-06-05', 'US', 'The garrison leaves by sea; Marion levels the works', 'S132 pp. 286-287', 'GSE20'),
    ('GSP04', '1781-07-08', 'CR', 'Rawdon and Stewart join at Orangeburg and hold the courthouse', 'S132 pp. 313, 316; S182 pp. 162-165', 'GSE27'), ('GSP08', '1781-07-08', 'US', 'Cruger evacuates Ninety Six (Johnson is the only source read for the day: GRH19)', 'S182 p. 163; S132 pp. 314-315', 'GSE28')]:
    n = 2 + sum(1 for r in CTL.rows if r[CTL.head.index('cplace_id')] == cid and r[CTL.head.index('control_id')] != cid + '-1')
    held(cid, n, frm, by, basis, src, ev, conf='low' if cid in ('GSP08', 'GSP09') else 'medium')

clash('GSC01', PAGE, 'GSE04', 'US', "Marion and Lee take the stockade from a log tower (Maham's); its garrison of about 120 surrenders.", 'watson', 'S182 pp. 70, 103; S148 p. 128; S118', kind='capture', captured='Fort Watson', by='US', where='Fort Watson, on the Santee')
clash('GSC02', PAGE, 'GSE06', 'CR', "Rawdon attacks with about 900; Greene's line gives way and he withdraws. The British hold the field and go back to Camden.", 'hobkirk', 'S148 p. 128; S182 pp. 75-84; S118', where="Hobkirk's Hill, north of Camden",
      notes='Casualties: British 258, American 260 (S148). The strengths are disputed (GRH22). Greene, 27 Apr: "By mistake we got a slight repulse" (S182 p. 102)')
clash('GSC03', PAGE, 'GSE09', 'US', 'The fortified house is set on fire and Lt. McPherson surrenders to Marion and Lee: about 150 taken.', 'motte', 'S148 p. 129; S118; S132 p. 232; S182 p. 110', kind='capture', captured='Fort Motte', by='US', where='Fort Motte')
clash('GSC04', PAGE, 'GSE11', 'US', 'Sumter takes the post: 15 regulars and 70 Loyalist militia.', 'orangeburg', 'S148 p. 129; S118; S132', kind='capture', captured='Orangeburg', by='US', where='Orangeburg')
clash('GSC05', PAGE, 'GSE13', 'US', "Lee's guns open and Maj. Maxwell capitulates: 340 men are paroled, 60 of them regulars.", 'granby', 'S148 p. 129; S118; S132 pp. 238-239', kind='capture', captured='Fort Granby', by='US', where='Fort Granby')
clash('GSC06', PAGE, 'GSE15', 'US', "Rudulph of Lee's Legion, with Hammond's and Harden's militia, takes the stockade: 126 prisoners and the Indian presents.", 'galphin', 'S182 pp. 131-133; S167 p. 237; S148 p. 129; S132 p. 266', kind='capture', captured='Fort Galphin', by='US',
      disputed='yes', other_won='US', other='The day: the Park Service timeline gives 19 May, the Saturday Lee reached Pickens; four sources give Monday 21 May', other_src='S118', hyp='GRH15', where='Fort Galphin, on the Savannah')
clash('GSC07', PAGE, 'GSE18', 'US', 'Under fire from a Maham tower Browne capitulates to Pickens, Clarke and Lee: 334 Loyalists captured.', 'augusta', 'S148 p. 128; S182 p. 134; S118; S132 p. 277', kind='capture', captured='Augusta', by='US', where='Augusta (Fort Cornwallis)', notes='Clarke had invested the town since 16 Apr. GRH24')
clash('GSC08', PAGE, 'GSE22', 'CR', "Greene assaults at noon on 18 Jun: the attack on the Star Fort fails at the ditch, Lee takes the stockade fort, and Greene calls it off. Cruger's garrison holds.", 'ninetysix', 'S148 p. 129; S132 pp. 298-299; S118', where='Ninety Six',
      notes='Siege losses: Americans about 150 killed and wounded, British 85 (S148). GRH23')
clash('GSC09', PAGE, 'GSE30', 'US', "Coates's sortie is beaten back; he burns his stores and leaves Monck's Corner by night.", 'biggin', 'S118; S132 pp. 325-331', where='Biggin Church')
clash('GSC10', PAGE, 'GSE31', 'CR', "Lee and Maham take Coates's rear guard and baggage, but the attack on him at Shubrick's house fails for want of ammunition and the Americans draw off.", 'quinby', 'S148 p. 130; S118; S132 pp. 333-343', where='Quinby Bridge',
      notes='About 150 British prisoners and the baggage taken; losses: Americans about 50, British about 70 (S148)')
clash('GSC11', PAGE, 'GSE37', 'US', "Marion ambushes Maj. Fraser's dragoons on the causeway, then draws off for want of ammunition as British infantry come up.", 'parkers', 'S148 p. 131; S132 p. 439', disputed='yes', other_won='US',
      other='The day: 31 Aug (McCrady); 30 Aug (Coakley and Conn)', other_src='S132', hyp='GRH20', where="Parker's Ferry")
clash('GSC12', PAGE, 'GSE39', 'CR', "Greene attacks at dawn and drives the British through their camp; his men break ranks among the tents and are stopped at the brick house. The British hold the field: a British tactical victory.", 'eutaw',
      'S148 p. 132; S132 pp. 446-463; S118; S182 pp. 219-232', disputed='yes', other_won='US', other='Greene claimed the victory. Johnson: "Both parties claimed, on this occasion, a complete victory" (p. 232). Coakley and Conn: Greene "was bested", but the British were left too weak to stay in the field', other_src='S182; S148', hyp='GRH21', where='Eutaw Springs',
      notes='Americans more than 500 killed and wounded; British 700 to 850 killed, wounded and missing (S148). Morgan, 11 Dec 2026 (D-128 (1)): a British tactical victory, with Greene\'s claim in the box')

TIES = {'GSE04': 'GS-LE-01; GS-MA-01', 'GSE06': 'GS-GR-02; GS-RW-02', 'GSE09': 'GS-LE-02; GS-MA-02', 'GSE10': 'GS-RW-03', 'GSE11': 'GS-SU-01', 'GSE13': 'GS-LE-03', 'GSE15': 'GS-LE-04', 'GSE18': 'GS-LE-05',
        'GSE20': 'GS-MA-03', 'GSE22': 'GS-GR-05; GS-LE-06', 'GSE27': 'GS-RW-11', 'GSE30': 'GS-MA-04; GS-SU-03', 'GSE31': 'GS-MA-05; GS-SU-04', 'GSE37': 'GS-MA-06', 'GSE39': 'GS-GR-13; GS-ST-03'}
for e, p_ in TIES.items(): EVT.set(e, pos_ids=p_)
for e in ('GSE08', 'GSE17', 'GSE26', 'GSE34'): EVT.set(e, timeline='off')   # the four minor rows left off the main path (Morgan, 11 Dec 2026, D-128 (2)): kept in the data, not played
EVT.set('GSE28', time_latest='1781-07-08')   # the day Cruger began his march (Johnson); the arrival at Orangeburg is not dated in any source read (see the row's note)

L = [
 ('1781-03-29', '1781-04-25', 'Greene turns south; Fort Watson', 'On 29 Mar Greene resolved to "carry the war immediately into South Carolina". He sent Lee\'s Legion ahead to join Marion and marched about 130 miles by Anson County to Camden, held four days at the Pee Dee for boats. On 19 Apr he was before the town, which Rawdon held. Lee and Marion besieged Fort Watson, a stockade on an Indian mound, until a log tower (Maham\'s) commanded it; its garrison of about 120 surrendered on 23 Apr.',
  'S182 pp. 37-38, 44, 69-71, 103; S148 p. 128; S118; S132'),
 ('1781-04-25', '1781-05-10', "Hobkirk's Hill; Camden given up", "On 25 Apr Rawdon came out of Camden with about 900 and attacked Greene on Hobkirk's Hill. Greene's line gave way and he withdrew to Saunders' Creek; the British held the field and went back to Camden. The strengths are disputed. Watson's column of 500 to 600 got past Marion and reached Camden on 7 May (Johnson says 6 May). On the night of 9 to 10 May Rawdon left Camden, burning his stores, the jail and the courthouse, and marched for Nelson's Ferry.",
  'S148 p. 128; S182 pp. 71, 75-84, 103, 105, 110, 118; S167 p. 228; S132 pp. 215, 228'),
 ('1781-05-10', '1781-05-22', 'The small posts fall', "Sumter took Orangeburg on 11 May. On 12 May the fortified house at Fort Motte was set on fire and its garrison of about 150 surrendered to Marion and Lee. Rawdon crossed the Santee at Nelson's Ferry and marched a day toward Fort Granby, but turned back on news of its fall: on 15 May Maj. Maxwell capitulated to Lee, and 340 men were paroled. On the evening of 21 May Lee's men took Fort Galphin with 126 prisoners (one source gives 19 May). Rawdon fell back by the Eutaws to Monck's Corner; Greene marched for Ninety Six.",
  'S148 p. 129; S118; S132 pp. 232, 238-239, 253-254, 265-266, 277; S182 pp. 110, 131-133; S167 p. 237'),
 ('1781-05-22', '1781-06-19', 'Ninety Six and Augusta', "On 22 May Greene, with about 1,000 Continentals, began the siege of Ninety Six, held by Cruger's 550 Loyalists. At Augusta, which Clarke had invested since mid-April, Browne capitulated on 5 Jun under fire from a Maham tower, and 334 Loyalists were taken. The same night the British left Georgetown by sea. On 7 Jun Rawdon, reinforced from Ireland, marched to relieve Ninety Six with about 1,700 foot and 150 horse. On 18 Jun Greene assaulted: the attack on the Star Fort failed at the ditch, Lee took the stockade fort, and Greene called it off. He lifted the siege on the night of 19 Jun.",
  'S148 pp. 128-129; S118; S128; S132 pp. 277, 279, 286-289, 292, 298-299, 301; S182 pp. 133-134, 146'),
 ('1781-06-19', '1781-07-14', 'Rawdon relieves Ninety Six; the British draw in', "Rawdon entered Ninety Six on 21 Jun at 14:00. Greene fell back over the Saluda, the Enoree, the Tyger and the Broad, to Tim's Ordinary by 25 Jun; Rawdon followed as far as the Enoree and turned back. He left Cruger to bring off the garrison of Ninety Six, which marched on 8 Jul (Johnson is the only source read for the day), and went to the Congarees and then Orangeburg, where Stewart joined him on 8 Jul. Greene, with Sumter and Marion, offered battle before the town, judged the courthouse too strong, and recrossed the Congaree on the night of 13 Jul.",
  'S132 pp. 299, 301, 306-308, 313-316; S148 p. 129; S167 pp. 263, 268; S182 pp. 162-165'),
 ('1781-07-14', '1781-07-18', 'The raid to the lowcountry; Quinby Bridge', "Sumter, with Marion and Lee, rode down toward Charleston. Lee found Dorchester unresisting and Wade Hampton struck the Quarter House on 15 Jul. At Biggin Church on 16 Jul Coates's sortie was beaten back; he burned his stores and left Monck's Corner by night. On 17 Jul Lee and Maham took his rear guard and baggage short of Quinby Bridge, but the attack on Coates at Shubrick's house failed for want of ammunition, and the Americans drew off.",
  'S118; S132 pp. 325-331, 333-343; S148 p. 130'),
 ('1781-07-18', '1781-08-22', 'The High Hills of Santee', "Greene rested his army in a camp of repose on the High Hills of Santee, east of the Wateree, while detachments under Washington, Lee and Marion worked on the British communications. Rawdon went to Charleston and sailed for England on 21 Aug. Stewart, now commanding in the field, moved from Orangeburg to a camp near the mouth of the Congaree.",
  'S182 pp. 178, 217; S132 pp. 384, 411, 424, 434-435'),
 ('1781-08-22', '1781-09-09', 'To Eutaw Springs', "Greene broke camp on 22 Aug. The swamps being flooded, he went up the Wateree to cross at Camden and reached Howell's Ferry on the Congaree on 28 Aug. Stewart fell back about 40 miles to Eutaw Springs to meet his convoys. At Parker's Ferry on 30 Aug (31 Aug in one source) Marion ambushed Maj. Fraser's dragoons. Greene marched on 5 Sep and camped at Burdell's Tavern, seven miles from the Eutaws, on 7 Sep. On 8 Sep he attacked at dawn with 2,200 men. The British were driven through their camp, but the Americans broke ranks among the tents and were stopped at the brick house. The British held the field, and both sides claimed the victory. On 9 Sep Stewart retreated toward Fair Lawn and halted at Wantoot.",
  'S148 pp. 131-132; S132 pp. 437-442, 446-464; S182 pp. 216-219, 232; S118')]
for a, b, title, text, src in L: leg(PAGE, 'leg', a, b, title, text, src)
leg(PAGE, 'end', '1781-09-09', '1781-09-09', 'Where things stood on 9 September 1781', "Stewart held the field at Eutaw Springs and lost 700 to 850 men; on 9 Sep he fell back toward Charleston. Coakley and Conn: the British had to withdraw to the neighbourhood of Charleston, \"leaving most of South Carolina under patriot control\"; Greene \"had lost battles, but won a campaign\".",
    'S148 pp. 76, 132; S132 pp. 462-464', bridge='Cornwallis surrenders at Yorktown on 19 Oct 1781. The British evacuate Charleston on 14 Dec 1782.')


# ================================================================ 5. Gates III and IV (held by Session 5), with the corrections the note asks for
HELD = os.path.join(ROOT, 'pipeline', 'greene_session5_rows')
import re
_SID = re.compile(r'(?<![A-Za-z0-9-])S\d{1,3}(?![0-9A-Za-z])')
def held_rows(f): return list(csv.DictReader(open(os.path.join(HELD, f), encoding='utf-8', newline='')))
def load(sheet, rows, key, fix=None):
    T = data_io.table(SN, sheet)
    for r in rows:
        if fix: fix(r)
        r['how written'] = 'Proposed in Session 3 (Opus), 10 Dec 2026; checked and loaded in Session 5b (Fable), 11 Dec 2026. A draft: Morgan has not read it.' + (' ' + r.pop('_note') if r.get('_note') else '')
        for c in ('verdict_source_ids', 'source_ids'):   # bare ids in the cell, the pages in "how written" (as Session 5 loaded Gates 0 to II)
            if r.get(c) and r[c] != '; '.join(dict.fromkeys(_SID.findall(r[c]))): r['how written'] += ' Pages: %s.' % r[c]; r[c] = '; '.join(dict.fromkeys(_SID.findall(r[c])))
        T.add({k: v for k, v in r.items() if k in T.head})
def fix_gate(r):
    if r['gate_id'] == 'GRG4':
        # "completely prostrated" is not in Johnson. His words, of Greene at Eutaw (vol. II, p. 424): "But although obliged to retire from the field, he, in this affair, prostrated the power of the enemy in the south"
        r['verdict_why'] = 'The British are left only the country near Charleston. Johnson\'s reading: though he left the field, Greene at Eutaw "prostrated the power of the enemy in the south".'
        r['verdict_source_ids'] = 'S148 p. 132; S182 p. 424'
        r['_note'] = 'Session 5b: the quotation "completely prostrated" was not in Johnson; replaced with his words on p. 424 (read in Morgan\'s copy; the PDF page is the printed page plus 20 there).'
load('Chapter gates', [r for r in held_rows('s3-chapter-gates.csv') if r['gate_id'] in ('GRG3', 'GRG4')], 'gate_id', fix_gate)
load('Chapter plans', [r for r in held_rows('s3-chapter-plans.csv') if r['gate_id'] in ('GRG3', 'GRG4')], 'plan_id')
def fix_status(r):
    if r['status_id'] == 'GOS-3-US1': r['_note'] = 'Session 5b: the quotation is Greene\'s, to Washington, 1 May 1781 (S245), checked on Founders Online on 11 Dec 2026.' if CHECKED_S245 else 'Session 5b: the quotation could not be checked on Founders Online from this session; it is replaced by a paraphrase until it is.'
    if r['status_id'] == 'GOS-3-US1' and not CHECKED_S245: r['why'] = "Beaten at Hobkirk's Hill and Ninety Six, the army is still intact and fights on."
    # Johnson p. 232 is the withdrawal to Burdell's and "Both parties claimed ... a complete victory"; it does not carry these three lines
    if r['status_id'] == 'GOS-4-US1': r['source_ids'] = 'S148 p. 132; S132 pp. 462-464'; r['_note'] = 'Session 5b: the return to the High Hills is McCrady pp. 462-464; Johnson p. 232 does not say it.'
    if r['status_id'] == 'GOS-4-CR3': r['source_ids'] = 'S148 p. 132'
    if r['status_id'] == 'GOS-4-US5': r['source_ids'] = 'S148 p. 132; S182 p. 163'
CHECKED_S245 = '--s245-checked' in sys.argv
load('Objective status', [r for r in held_rows('s3-objective-status.csv') if r['gate_id'] in ('GRG3', 'GRG4')], 'status_id', fix_status)

# ================================================================ 7. every long move named (SR-55): callouts for the moves the check listed, each from its event row
CALLOUTS = {
 'GB-WA-02': "Washington's army breaks camp on 27 Nov and goes into winter quarters in the Hudson Highlands.",
 'GS-GR-04': 'Greene on the Congaree, 17 May: he orders the captured posts levelled, leaves Sumter there and marches for Ninety Six.',
 'GS-GR-09': 'Greene goes up the Wateree to cross at Camden: the swamps below are flooded.',
 'GS-GR-11': "Greene moves slowly down to Motte's, where the baggage is left. He marches on 5 Sep.",
 'GS-GR-12': "Burdell's Tavern, 7 Sep: seven miles from the Eutaws.",
 'GS-GR-14': "Greene withdraws to Burdell's, seven miles off, the nearest water.",
 'GS-RW-05': "Rawdon turns back on news that Fort Granby has fallen, and falls back by the Eutaws to Monck's Corner, there by 24 May.",
 'GS-RW-08': 'Rawdon follows Greene as far as the Enoree, 24 to 25 Jun, and turns back.',
 'GS-RW-09': 'Rawdon leaves Cruger to bring off the garrison of Ninety Six and marches on 29 Jun.',
 'GS-RW-10': 'Rawdon marches for the Congarees with 800 foot and 60 horse, to meet Stewart.',
 'GS-ST-02': 'Stewart moves from Orangeburg to a camp near the mouth of the Congaree.',
 'GS-MA-07': 'Marion joins Greene for the battle.',
 'GS-SU-02': 'Sumter is left on the Congaree, 17 May.'}
for k, v in CALLOUTS.items(): POS.set(k, callout=v)


# ================================================================ 8. after a first look in the browser
# A capture is drawn on the day the post fell, not on the first day of its siege (Events playback_at).
for e, d in (('GSE04', '1781-04-23'), ('GSE09', '1781-05-12'), ('GSE18', '1781-06-05'), ('GSE30', '1781-07-16')): EVT.set(e, playback_at=d)
setting(PAGE, 'regional_labels_skip', ['Augusta'], "This page draws Augusta itself, as a post; the regional map's name for it would be drawn twice")
CLA.set('GSC12', result="Greene attacks at dawn and drives the British through their camp; his men break ranks among the tents and are stopped at the brick house. The British hold the field: a British tactical victory. Greene, too, claimed the victory.")


# ================================================================ 9. the period roads under the 1781 marches (Morgan, 11 Dec 2026: "there are no historical roads that can be used?")
# Where a road traced from Mouzon 1775 (sc-1775) runs the way a force went, its march follows that road instead of a straight line. The
# sources name where each force went, not every mile of its road, so each is inferred and low (SR-21), as on greene-carolina-campaign.
ROADS = [   # Hobkirk's Hill to Saunders' Creek (four miles) stays a straight line: the traced road's points are too far apart there to follow
 ('GS-GR', 'GS-GR-04', 'GS-GR-05', 'SC75-ROAD-NINETYSIX-CONGAREES', 'From the Congaree to Ninety Six; Mouzon draws one road between them'),
 ('GS-GR', 'GS-GR-08', 'GS-GR-09', 'SC75-ROAD-CAMDEN-NELSONS', 'Johnson: up the Wateree to cross at Camden; the road from the Santee to Camden runs up the east side of the Wateree through the High Hills'),
 ('GS-RW', 'GS-RW-03', 'GS-RW-04', 'SC75-ROAD-CAMDEN-NELSONS', "Rawdon marched from Camden for Nelson's Ferry: Mouzon's road from Camden to Nelson's Ferry and Charleston"),
 ('GS-RW', 'GS-RW-04', 'GS-RW-05', 'SC75-ROAD-CAMDEN-NELSONS', "McCrady: fell back by the Eutaws to Monck's Corner; the same road, on toward Charleston"),
 ('GS-RW', 'GS-RW-05', 'GS-RW-06', 'SC75-ROAD-CAMDEN-NELSONS', "From Monck's Corner to Charleston by the same road"),
 ('GS-RW', 'GS-RW-09', 'GS-RW-10', 'SC75-ROAD-NINETYSIX-CONGAREES', 'McCrady: marched from Ninety Six for the Congarees'),
 ('GS-RW', 'GS-RW-10', 'GS-RW-11', 'SC75-ROAD-CONGAREES-ORANGEBURG', 'From the Congarees to Orangeburg'),
 ('GS-SU', 'GS-SU-01', 'GS-SU-02', 'SC75-ROAD-CONGAREES-ORANGEBURG', 'From Orangeburg to the Congaree')]
for u, a, b, road, why in ROADS:
    RTE.add({'route_id': 'RT-%s-%s' % (a, b[-2:]), 'campaign_id': C1, 'unit_id': u, 'from_pos_id': a, 'to_pos_id': b, 'confidence': 'low', 'playback': 'yes', 'along_recon': road,
             'notes': 'Along the traced road %s (Mouzon 1775). %s. The sources name where the force went, not its road mile by mile: inferred, low (SR-21)' % (road, why)})


# ================================================================ 6. source ids as the battle file reads them
def bare_sources():
    """The battle file takes a row's source_ids as bare ids ("S148; S182"). Session 5's events (GSE01 to GSE40) and this session's rows
    were written with their pages in that cell ("S148 p. 128; S182 pp. 75-84"). The pages move to the row's notes, as the Carolina
    campaign's rows keep them ("Sources with pages: ..."), and source_ids keeps the ids. Summaries has no notes column: its pages go to
    `how written`. Only rows of the Greene preview are touched."""
    import re
    SID = re.compile(r'(?<![A-Za-z0-9-])S\d{1,3}(?![0-9A-Za-z])')
    def mine(sheet, r):
        k = r[0]
        if sheet == 'Events': return k.startswith(('GSE', 'GBE'))
        if sheet == 'Clashes': return k.startswith(('GSC', 'GBC'))
        if sheet == 'Control': return k.startswith(('GSP', 'GBP', 'CBP'))
        if sheet == 'Control places': return k.startswith(('GSP', 'GBP'))
        if sheet == 'Summaries': return k in (BRIEF, PAGE)
    n = 0
    for sheet in ('Events', 'Clashes', 'Control', 'Control places', 'Summaries'):
        T = data_io.table(RW, sheet); note = 'how written' if sheet == 'Summaries' else 'notes'
        for col in ('source_ids', 'other_source_ids'):
            if col not in T.head: continue
            i, j = T.head.index(col), T.head.index(note)
            for r in T.rows:
                if not mine(sheet, r) or not r[i] or r[i] == '; '.join(dict.fromkeys(SID.findall(r[i]))): continue
                r[j] = ('Sources with pages: %s. ' % r[i].rstrip('.')) + r[j]; r[i] = '; '.join(dict.fromkeys(SID.findall(r[i]))); n += 1
    return n
print('source cells made bare:', bare_sources())

print('written:', *[os.path.relpath(p, ROOT) for p in data_io.save()], sep='\n  ')
