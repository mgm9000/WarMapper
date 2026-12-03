"""2 Dec 2026, P-3 (Fable): the Chapter 1 realignment (W-01 of claude/punic-wars-open-items.md).

Morgan's decisions:
  PWH-13, 1 Dec 2026 ("Chapter 1: align with Goldsworthy and Lazenby"): the sea battle of Ecnomus is drawn off Ecnomus itself (modern
          Licata), not off Heraclea Minoa. Heraclea Minoa (Rankov, after Zonaras 8.12), about 65 km up the coast, becomes the dagger.
  PWH-35, D-03, 2 Dec 2026 (15:10 PT, confirmed in the P-3 chat at 20:46 PT): Hercte is Monte Pellegrino. The sheet already had it
          there (the 30 Nov decision), with Monte Castellaccio (Walbank, Lazenby) as the dagger, so only the record changes.

What this script changes (rows found by id; safe to run again):
  Ecnomus (1d)   the 37 position rows PW-EC01 to PW-EC82, re-placed in a frame fitted to the coast west of Licata. The order of the
                 squadrons, their lengths and their distances from one another and from the shore are the ones the Opus audit of 1 Dec
                 left: only the ground changes. Every row stays inferred, low, 3 km.
                 The battle row, the playback's origin, extent and views, the sheet's title and notes, the labels, the "about" text.
  1c and 1e      the positions at the battle point, the routes into and out of it (RPW-T1c-RF-09, RPW-T1c-RA-10, RPW-T1c-CF-09,
                 RPW-T1e-RF-16, RPW-T1e-CF-02), the markers B2 and B2-1e and their events.
  Names index    PN-B-ECNOMUS moved to the sea off Licata; notes on PN-ECNOMUS and PN-HERACLEA-MINOA.
  Hypotheses     PWH-13 and PWH-35 recorded; PWH-40 gets what Goldsworthy's map and Kromayer's plan show (it stays Proposed).

Run first:  python3 -I pipeline/recon/punic_ch1_seas_2026_11_30.py   (the sheet ecnomus-256, now the sea off Licata)
Then:       python3 pipeline/punic_p3_ch1_realignment_2026_12_02.py
Then:       python3 pipeline/punic_p3_audit_fixes_2026_12_03.py   (the Opus audit of 3 Dec corrected some texts, one route and five ratings set
            here; always run it after this script, because its values are the later ones)
Then:       python3 tools/export_battles.py and python3 tools/build.py

Books read on the page for this (Morgan's copies, cited by printed page, nothing stored): Lazenby, The First Punic War, pp. 81-97;
Goldsworthy, The Punic Wars, pp. 109-115 and the maps on pp. 66 and 110; Walbank, Commentary I, pp. 82-88 (the plan after Kromayer,
p. 84); Rankov in Hoyos, Companion, pp. 155-157.
"""
import math
import os
import re

import openpyxl

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, 'data', 'WarMapper battle data')
PW = os.path.join(DATA, 'Punic Wars.xlsx')
SN = os.path.join(DATA, 'Sources and notes.xlsx')
WHO = 'P-3 (Fable), 2 Dec 2026'
WP = 'waypoints (lat, lon; ...)'


class Sheet:
    """A sheet read by its header row. `key` is one column name, or a tuple of them for sheets with no id column."""
    def __init__(self, wb, name, key):
        self.ws = wb[name]
        self.col = {c.value: i + 1 for i, c in enumerate(self.ws[1]) if c.value}
        keys = key if isinstance(key, tuple) else (key,)
        self.rows = {}
        for r in range(2, self.ws.max_row + 1):
            k = tuple(self.ws.cell(r, self.col[c]).value for c in keys)
            if any(x is not None for x in k):
                self.rows.setdefault(k if isinstance(key, tuple) else k[0], r)

    def get(self, k, c):
        assert k in self.rows, 'no row %s' % (k,)
        return self.ws.cell(self.rows[k], self.col[c]).value or ''

    def put(self, k, **vals):
        assert k in self.rows, 'no row %s' % (k,)
        for c, v in vals.items():
            c = WP if c == 'waypoints' else c
            assert c in self.col, 'no column %s' % c
            self.ws.cell(self.rows[k], self.col[c]).value = v

    def note(self, k, text, marker, c='notes', sep=' '):
        """Append text to a cell once (marker is a phrase inside text)."""
        v = str(self.get(k, c))
        if marker not in v:
            self.put(k, **{c: (v.strip() + sep if v.strip() else '') + text})

    def swap(self, k, c, old, new):
        """Replace a phrase in a cell; nothing happens when it is already gone."""
        v = str(self.get(k, c))
        if old in v:
            self.put(k, **{c: v.replace(old, new)})


def add_id(cell, sid):
    ids = [x.strip() for x in str(cell or '').split(';') if x.strip()]
    if sid not in ids:
        ids.append(sid)
    return '; '.join(ids)


# ------------------------------------------------------------------ the ground: the frame for the fight off Licata
# The Session 6 frame was frame(37.302, 13.313, 305): the sea off Heraclea Minoa, x along the coast to the north-west. Here the coast west
# of Licata runs west-north-west (from 13.86 E, 37.11 N to 13.72 E, 37.165 N: bearing 295) and due west under the hill of Ecnomus itself
# (13.86 to 13.94 E at 37.10 N), so the Roman course is drawn on a bearing of 285. The origin is the apex of the wedge in phase 1. It is
# set so that the shore lies about 7 km to the right of the course from the rear of the wedge to the Carthaginian line (x from -3.5 to
# +3), which is what the Session 6 drawing had off Heraclea: the rear and the inshore rows keep their distance from the shore to within
# about 300 m (the third squadron, shut in against the land, is about 2 km off today's shore, as the Opus audit of 1 Dec left it). The
# forward rows (x of 2 km and more) lie 0.4 to 3.4 km further out than they did, because west of 13.84 E the coast falls back to the north
# (measured by the Opus audit of 3 Dec; each row's reviewer_notes gives its figure). The fight then lies
# south and south-west of the hill of Ecnomus (PN-ECNOMUS, 37.106 N 13.907 E): the rear of the wedge 7 km south of Licata, the third
# squadron driven in under the hill, the pursuit running west toward Palma di Montechiaro. Goldsworthy's map (S199 p. 110) and Kromayer's
# plan as Walbank prints it (S225 p. 84) draw the same shape off Licata. Walbank's plan has a bar of 2 km, and by it the wedge's course
# runs about 6 km off the shore under Ecnomus, as here; Goldsworthy's copy has a bar of the same length marked 1 km, so his reads half the size.
FRAME = (37.039, 13.877, 285.0)


def frame(lat0, lon0, bearing):
    """(x, y) in km -> (lat, lon): x along the bearing, y to its right (toward the land)."""
    b = math.radians(bearing); kx = 111.32 * math.cos(math.radians(lat0))

    def f(x, y):
        e = x * math.sin(b) + y * math.cos(b); n = x * math.cos(b) - y * math.sin(b)
        return (round(lat0 + n / 110.9, 5), round(lon0 + e / kx, 5))
    return f


FE = frame(*FRAME)
AT = FE(1.5, 0)                       # the battle row and the playback's origin: between the wedge and the long line
INDEX = (37.045, 13.86)               # PN-B-ECNOMUS, the point the chapter playbacks use (10 km): AT, rounded
OLD_INDEX = (37.33, 13.25)            # where it stood for the Heraclea reading: now the dagger

# Each row in the frame: (x, y) for a point, two pairs for a line. These are the Session 6 values as the Opus audit of 1 Dec corrected
# them (read back from the workbook through the old frame); none is changed here.
XY = {
    'PW-EC01': [(0.0, 0.2)], 'PW-EC02': [(4.6, 0.2)], 'PW-EC03': [(5.4, 0.6)], 'PW-EC04': [(-1.2, 2.8)],
    'PW-EC05': [(0.0, -0.2)], 'PW-EC06': [(4.6, -0.2)], 'PW-EC07': [(5.4, -0.6)], 'PW-EC08': [(-3.0, -3.8)], 'PW-EC09': [(-3.0, 3.0)],
    'PW-EC10': [(-0.3, 0.35), (-2.6, 1.4)], 'PW-EC11': [(4.3, 0.35), (2.3, 1.3)], 'PW-EC12': [(5.4, 0.2), (5.4, 2.2)], 'PW-EC13': [(-0.4, 3.0), (-2.0, 3.2)],
    'PW-EC20': [(-0.3, -0.35), (-2.6, -1.4)], 'PW-EC21': [(4.3, -0.35), (2.3, -1.3)], 'PW-EC22': [(5.4, -0.2), (5.4, -2.2)],
    'PW-EC23': [(-1.6, -3.6), (-4.6, -3.2)], 'PW-EC24': [(-2.2, 3.2), (-3.8, 3.4)],
    'PW-EC30': [(-2.9, 1.4), (-2.9, -1.4)], 'PW-EC31': [(-2.0, 1.4), (-2.0, -1.4)], 'PW-EC32': [(-1.2, 4.9), (-3.4, 5.1)],
    'PW-EC40': [(-3.4, 1.2), (-3.4, -1.2)], 'PW-EC41': [(-2.5, 1.2), (-2.5, -1.2)], 'PW-EC42': [(-3.3, 0.8), (-3.5, -0.4)],
    'PW-EC50': [(-3.9, 1.8), (-3.9, -1.8)], 'PW-EC51': [(-3.0, 1.8), (-3.0, -1.8)], 'PW-EC52': [(-1.8, -1.6), (-4.6, -1.2)],
    'PW-EC60': [(3.0, 2.0), (3.0, -2.5)], 'PW-EC61': [(6.5, 2.0), (6.5, -2.5)], 'PW-EC62': [(6.1, 2.2), (6.1, -2.4)], 'PW-EC63': [(9.5, 1.5), (9.5, -1.5)],
    'PW-EC70': [(3.0, -2.5), (3.0, -6.5)], 'PW-EC71': [(-1.6, -2.6), (-4.8, -2.2)], 'PW-EC72': [(-3.0, -6.5), (-5.0, -7.5)],
    'PW-EC80': [(3.0, 2.0), (1.6, 4.4)], 'PW-EC81': [(-0.8, 3.9), (-3.4, 4.1)], 'PW-EC82': [(-2.2, 4.0)],
}
PLACE = {   # the old place_description -> the new one
    'Off the coast south-east of Heraclea Minoa': 'At sea south-west of Ecnomus (modern Licata)',
    'Inshore, south-east of Heraclea Minoa': 'Inshore, south of Ecnomus (modern Licata)',
    'Close inshore, south-east of Heraclea Minoa': 'Close inshore, under the hill of Ecnomus (modern Licata)',
    'Out to sea, south-east of Heraclea Minoa': 'Out to sea, south-west of Ecnomus (modern Licata)',
    'Off Capo Bianco': 'Off the coast west of Ecnomus, toward Palma di Montechiaro',
}
OLD_DRAWN = ('Drawn for the playback off the coast south-east of Capo Bianco and Heraclea Minoa, the site Morgan adopted on 30 Nov 2026 '
             '(PWH-13 b: Rankov, S201 p. 156, after Zonaras 8.12). No source gives a place on the water. ')
EC_DRAWN = ('Drawn for the playback in the sea south and south-west of Ecnomus (modern Licata), the site Morgan adopted on 1 Dec 2026 '
            '(PWH-13 a: Goldsworthy\'s maps, S199 pp. 66 and 110; Lazenby, S214 pp. 84 and 90; the plan after Kromayer in Walbank, S225 '
            'p. 84). No source gives a place on the water. ')
REVIEWED = '%s: moved from the sea off Heraclea Minoa to the sea off Licata (PWH-13 a); the order, the lengths and the distance from the shore are unchanged. Not audited since the move.' % WHO

wb = openpyxl.load_workbook(PW)
P = Sheet(wb, 'Positions', 'pos_id')
R = Sheet(wb, 'Routes', 'route_id')

# ------------------------------------------------------------------ 1d: the 37 position rows of the battle
for pid, xy in XY.items():
    a = FE(*xy[0]); b = FE(*xy[1]) if len(xy) > 1 else (None, None)
    P.put(pid, lat=a[0], lon=a[1], line_end_lat=b[0], line_end_lon=b[1])
    old = P.get(pid, 'place_description')
    if old in PLACE:
        P.put(pid, place_description=PLACE[old])
    P.swap(pid, 'coordinate_basis', OLD_DRAWN, EC_DRAWN)
    P.put(pid, source_ids=add_id(add_id(P.get(pid, 'source_ids'), 'S199'), 'S225'))
    P.note(pid, REVIEWED, 'moved from the sea off Heraclea Minoa', c='reviewer_notes', sep='; ')
for pid in ('PW-EC01', 'PW-EC05', 'PW-EC10', 'PW-EC20'):   # the wedge: which leg is toward the land (PWH-40)
    P.swap(pid, 'coordinate_basis', 'on a north-west course along this coast the right is the landward side, so the first squadron is drawn landward (PWH-40).',
           'on a westward course along this coast the right is the landward side, so the first squadron is drawn landward; Goldsworthy\'s map (S199 p. 110) and the '
           'plan after Kromayer (S225 p. 84) draw the first squadron on the landward leg too (PWH-40).')
P.swap('PW-EC63', 'coordinate_basis', 'Drawn to the north-west, the way it had come', 'Drawn to the west-north-west, the way it had come')
for pid in ('PW-EC01', 'PW-EC05', 'PW-EC10', 'PW-EC20', 'PW-EC30', 'PW-EC40', 'PW-EC50', 'PW-EC60', 'PW-EC70', 'PW-EC80'):   # phase 1: the plan shows this order
    P.note(pid, 'S225 pp. 84 (the plan after Kromayer), 85-87', 'S225 pp. 84', c='cross_checked_by', sep='; ')

# ------------------------------------------------------------------ the battle row, the playback, the sheet
B = Sheet(wb, 'Battles', 'battle_id')
B.put('ECNOMUS', lat=AT[0], lon=AT[1],
      coord_source='Drawn in the sea south-west of Ecnomus (modern Licata), the site Morgan adopted on 1 Dec 2026 (PWH-13 a); the names index point '
                   'PN-B-ECNOMUS is the same point, rounded.')
B.swap('ECNOMUS', 'notes', 'The battle keeps the name of the cape where the Roman army embarked.',
       'It is named for the hill where the Roman army embarked, and is drawn off it (PWH-13 a); Zonaras 8.12 and Rankov put the fight off Heraclea Minoa.')

SHEET = [13.50, 36.86, 14.20, 37.34]          # the same size as the Heraclea sheet (0.70 by 0.48 degrees), set on the new ground
FIELD = [13.725, 36.975, 13.97, 37.125]      # the fight: every squadron but the far end of Hanno's wing as it leaves, with the shore under Ecnomus (the old window was the same size)
PB = Sheet(wb, 'Playbacks', 'playback_id')
PB.put('ecnomus', origin_lat=AT[0], origin_lon=AT[1], west=SHEET[0], south=SHEET[1], east=SHEET[2], north=SHEET[3])

ST = Sheet(wb, 'Playback settings', ('playback_id', 'setting'))
ST.put(('ecnomus', 'preset.field'), value=str(FIELD))
ST.put(('ecnomus', 'preset.sea'), value=str(SHEET))
ST.swap(('ecnomus', 'bases.1.terrain'), 'value', '"extent": [12.92, 37.0, 13.82, 37.64]', '"extent": [13.4, 36.78, 14.3, 37.42]')
ST.put(('ecnomus', 'about.3'), value=(
    'The battle is drawn off the hill of Ecnomus (modern Licata), where the Roman army had embarked: Adrian Goldsworthy\'s maps draw it there and '
    'J. F. Lazenby has the fleets meet soon after the Romans put out. Polybius names Ecnomus only as the place of embarkation. The one ancient writer '
    'who places the fight, Zonaras, puts it off Heraclea Minoa, about 65 km up the coast, and Boris Rankov argues the same from Polybius: that site is '
    'marked with a dagger at the edge of the map and set out in the disputed points.'))

RC = Sheet(wb, 'Reconstructions', 'recon_id')
RC.put('ecnomus-256', title='The sea off Ecnomus (Licata), summer 256 BCE: a WarMapper reconstruction')
OLD_NOT = 'the Platani (Halycus) at Heraclea Minoa, and the streams of the Milazzo plain'
NEW_NOT = 'the Salso (Himera) at Licata, and the streams of the Milazzo plain'
for rid in ('mylae-260', 'ecnomus-256', 'aegates-241'):   # one note stands on all three sea sheets (NOT_DRAWN in the script that draws them)
    RC.swap(rid, 'notes', OLD_NOT, NEW_NOT)

# the labels of the battle's own sheet: Ecnomus is now on it, Heraclea Minoa is the place too far off to show
LB = Sheet(wb, 'Labels', ('playback_id', 'text', 'show'))
ECN, HER = (37.10587, 13.90747), (37.39476, 13.2803)       # PN-ECNOMUS and PN-HERACLEA-MINOA, from the names index
for show in ('recon', 'current'):
    k = ('ecnomus', 'Heraclea Minoa', show)
    if k in LB.rows:
        LB.put(k, text='Ecnomus', other_name='Licata', lat=ECN[0], lon=ECN[1], kind='hill', place_id='PN-ECNOMUS')
k = ('ecnomus', 'Ecnomus, where the Roman army embarked', 'far')
if k in LB.rows:
    LB.put(k, text='Heraclea Minoa, where the Carthaginian fleet lay', other_name='Eraclea Minoa', lat=HER[0], lon=HER[1], kind='town', place_id='PN-HERACLEA-MINOA')

# ------------------------------------------------------------------ 1c and 1e: the battle point, the routes, the markers
PT = '%.5f, %.5f' % INDEX
MODERN = 'at sea off southern Sicily (off Licata, or off Eraclea Minoa)'
SET_BY = 'set by hand in the sea south-west of Licata: the reading Morgan adopted on 1 Dec 2026 (PWH-13 a)'
BASIS = 'Names index PN-B-ECNOMUS (%s; %s)' % (MODERN, SET_BY)
for pid in ('T1c-RF-09', 'T1c-RA-10', 'T1c-CF-09', 'T1e-RF-01', 'T1e-CF-01'):
    P.put(pid, lat=INDEX[0], lon=INDEX[1], place_description='Ecnomus (%s)' % MODERN, coordinate_basis=BASIS,
          source_ids=add_id(P.get(pid, 'source_ids'), 'S199'))
    P.note(pid, '%s: moved with the battle to the sea off Licata (PWH-13 a: S199 pp. 66, 110; S214 pp. 84, 90).' % WHO, 'moved with the battle')
P.put('T1e-RF-01', activity='Opens off Ecnomus (Licata), where 1d ends')

R.put('RPW-T1c-RF-09', waypoints='37.10587, 13.90747; 37.06375, 13.89062; ' + PT,
      notes='sea, out from the roadstead under Ecnomus to the battle (inferred, low; not from a source) (P-3). Not from a source: it only keeps the voyage off the land.')
R.put('RPW-T1c-RA-10', waypoints='37.10587, 13.90747; ' + PT)
R.put('RPW-T1c-CF-09', waypoints='37.39476, 13.28030; 37.36573, 13.26705; 37.35000, 13.30000; 37.23500, 13.52000; 37.14000, 13.70000; ' + PT, source_ids='S196; S214',
      notes='Down the coast from Heraclea Minoa (Polybius 1.25.9, 1.27.1-3; Lazenby p. 90: south-eastwards down the coast), along the sea lane MED-LANE-PACHYNUS-LILYBAEUM of the '
            'Mediterranean map, cut between the two places (P-3).')
R.put('RPW-T1e-RF-16', waypoints=PT + '; 37.00000, 13.95000; 36.62000, 15.00000; 36.62000, 15.20000; 37.00000, 15.35000; 37.50000, 15.25000; 37.85000, 15.36000; 38.10000, 15.62000; 38.19225, 15.55663')
R.put('RPW-T1e-CF-02', waypoints=PT + '; 37.11000, 11.05000; 37.06000, 10.56000; 36.85306, 10.32306',
      notes='sea, computed path round the land (2 bends, the first north of the Hermaeum; inferred, low; not from a source) (Session 5; P-3). Not from a source: it only keeps the voyage off the land.')

C = Sheet(wb, 'Clashes', 'clash_id')
E = Sheet(wb, 'Events', 'event_id')
B2_TEXT = ('The two fleets meet off Ecnomus (modern Licata), soon after the Romans put out: perhaps the largest sea battle ever fought. '
           'Zonaras puts the fight off Heraclea.')
PAGES_OLD = 'S196 (1.26-28); S216 (Zonaras 8.12); S201 p. 156; S214 pp. 86-96'
PAGES_NEW = 'S196 (1.25.7-8, 1.26-28); S199 pp. 66 and 110 (maps), 110-114; S214 pp. 84, 86-96; S216 (Zonaras 8.12) and S201 p. 156 for Heraclea'
for cid in ('B2', 'B2-1e'):
    C.put(cid, lat=INDEX[0], lon=INDEX[1], coordinate_basis=BASIS, source_ids=add_id(C.get(cid, 'source_ids'), 'S199'),
          other_source_ids=add_id(C.get(cid, 'other_source_ids'), 'S199'))
    C.swap(cid, 'notes', PAGES_OLD, PAGES_NEW)
    E.put(cid, source_ids=add_id(E.get(cid, 'source_ids'), 'S199'))
    E.swap(cid, 'notes', PAGES_OLD, PAGES_NEW)
C.put('B2', result=B2_TEXT)
E.put('B2', summary=B2_TEXT)

# ------------------------------------------------------------------ Hypotheses
H = Sheet(wb, 'Hypotheses', 'hypothesis_id')
H.put('PWH-13',
      reading_a='a) Off Ecnomus (modern Licata): the conventional reading. Goldsworthy\'s maps (pp. 66 and 110) draw it there; Lazenby (pp. 84, 90) has the Romans '
                'embark at Ecnomus and meet the enemy soon after, nearer their embarkation point than they expected; Walbank (I p. 84) prints Kromayer\'s plan off Licata.',
      adopted_reading='a) off Ecnomus (Licata), low',
      adopted_because='Morgan, 1 Dec 2026: "Chapter 1: align with Goldsworthy and Lazenby" (now the standing rule D-08). Both books draw or tell the fight off Ecnomus. '
                      'This reverses the decision of 30 Nov 2026 for b. The other reading, off Heraclea Minoa (Zonaras 8.12; Rankov), about 65 km up the coast, is the dagger.',
      confidence='low', status='Decided', decided_by='Morgan', decided_on='2026-12-01', reviewed_on='2026-12-02',
      source_ids=add_id(H.get('PWH-13', 'source_ids'), 'S225'),
      next_step='Read Zonaras 8.12 itself for the Heraclea reading (S216). Kromayer and Veith, Schlachtenatlas, for the plan itself (not supplied).',
      alt_readings='Off Heraclea Minoa (Rankov, after Zonaras 8.12): %.3f, %.3f' % OLD_INDEX)
H.note('PWH-13', 'Morgan, 1 Dec 2026: reversed to a (align with Goldsworthy and Lazenby). %s: the battle, the sheet ecnomus-256, the markers and the routes of 1c and 1e '
       'redrawn in the sea off Licata; Heraclea Minoa is now the dagger.' % WHO, 'reversed to a', c='history')

H.put('PWH-35',
      reading_b='b) Monte Castellaccio above Sferracavallo, about 10 km north-west of Palermo: Walbank (I pp. 119-121, after Kromayer), Lazenby (1996 p. 147); ToposText marks '
                'Sferracavallo, low (38.196, 13.269).',
      adopted_because='Morgan, 2 Dec 2026 (D-03, 15:10 PT; confirmed in the P-3 chat at 20:46 PT): Monte Pellegrino, on the more recent work (the Villa Belmonte excavation, '
                      'CaSteR 2019; Vacanti 2020, who answers Kromayer, Walbank and Lazenby on the perimeter and the harbour). This sets aside "align with Goldsworthy and Lazenby" '
                      'for this one site by Morgan\'s choice: Lazenby has Castellaccio and Goldsworthy (p. 95) names no hill. First agreed as b, changed to a on 30 Nov 2026 ("Ok").',
      decided_by='Morgan', decided_on='2026-12-02', reviewed_on='2026-12-02', source_ids=add_id(H.get('PWH-35', 'source_ids'), 'S225'),
      next_step='None for the decision. The CaSteR 2019 article and Vacanti 2020 were read in summary on 1 Dec 2026 (claude/punic-wars-ch1-realignment.md): read both in full when the chapter is revised.')
H.note('PWH-35', 'Morgan, 1 Dec 2026: "align with Goldsworthy and Lazenby" would have made it b; nothing was changed in the repo. Morgan, 2 Dec 2026 (D-03): Monte Pellegrino stands. '
       '%s: recorded; no position, label or text needed to move (the index point, PWP-22, PWP-23b and the 1f rows were already at Monte Pellegrino).' % WHO, 'D-03', c='history')

H.note('PWH-40', '%s: the wedge now sails west off Licata and the land is still on its right, so the sides do not change. Goldsworthy\'s map (p. 110) and Kromayer\'s plan '
       '(Walbank I p. 84) both draw the first squadron on the landward leg and the second to seaward, as here. On the consuls the books part: Goldsworthy\'s map key gives the first '
       'squadron to Regulus and the second to Manlius, against Lazenby (p. 96) and against Polybius 1.28.7, where Marcus (Regulus) takes the sound ships of the second squadron back '
       'to the triarii; Goldsworthy\'s own text (p. 113) has Regulus lead that return. The sheet keeps Lazenby and Polybius. For Morgan under D-08: confirm.' % WHO,
       'the wedge now sails west off Licata', c='next_step')
H.note('PWH-40', '%s: checked against the new ground; Goldsworthy\'s map and Kromayer\'s plan read (see next_step).' % WHO, 'checked against the new ground', c='history')

wb.save(PW)
print('Saved', PW)

# ------------------------------------------------------------------ Sources and notes.xlsx: the names index and the books read
sn = openpyxl.load_workbook(SN)
G = Sheet(sn, 'Gazetteer', 'place_id')
G.put('PN-B-ECNOMUS', lat=INDEX[0], lon=INDEX[1], modern_name=MODERN, point_set_by=SET_BY, review_status='decided 1 Dec 2026: see Hypotheses (PWH-13)',
      source_ids=add_id(add_id(G.get('PN-B-ECNOMUS', 'source_ids'), 'S214'), 'S225'),
      notes='Off Ecnomus (Licata), the conventional reading, which Goldsworthy draws and Lazenby tells (adopted 1 Dec 2026), or off Heraclea Minoa (Rankov, after Zonaras 8.12), '
            'about 65 km up the coast: PWH-13.')
G.swap('PN-ECNOMUS', 'notes', 'not a located battlefield (Rankov, Hoyos p. 156).', 'and the hill the sea battle is named for and drawn off (PWH-13 a); Rankov (Hoyos p. 156) denies the fight was here.')
G.swap('PN-HERACLEA-MINOA', 'notes', "Rankov's candidate for the sea battle (Hoyos p. 156).", "Rankov's site for the sea battle, after Zonaras 8.12 (Hoyos p. 156): the reading not adopted (PWH-13 b).")
S = Sheet(sn, 'Sources', 'source_id')
for sid, text in (('S214', 'pp. 81-97 read again for the move of Ecnomus to the sea off Licata (pp. 84 and 90 for the site).'),
                  ('S199', 'pp. 109-115 read again and the maps on pp. 66 and 110 looked at for the site of Ecnomus (PDF pages 70 and 114).'),
                  ('S201', 'Rankov pp. 155-157 read again for the Heraclea reading of Ecnomus, now the dagger.'),
                  ('S225', 'pp. 82-88 read for Ecnomus (the notes on Polybius 1.25.7 to 1.29.1; the plan "based on Kromayer" is on p. 84; printed page = PDF page - 20 at these pages).')):
    S.note(sid, '%s: %s' % (WHO, text), WHO)
S.put('S225', used_for=add_id(S.get('S225', 'used_for'), 'Ecnomus (P-3)'))
sn.save(SN)
print('Saved', SN)
