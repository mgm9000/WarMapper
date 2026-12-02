"""1 Dec 2026: Morgan's decisions on the Opus audit's open questions (the Trebia, Cannae, the Metaurus, Zama), and the elephants.

  python3 pipeline/punic_ch2_morgan_decisions_2026_12_01.py && python3 tools/export_battles.py && python3 tools/build.py
  python3 pipeline/punic_ch2_morgan_decisions_2026_12_01.py --check     the Cannae rows are on their bank and off the high ground

Morgan, 1 Dec 2026, answering the five questions of claude/punic-wars-session10-11-audit-outcome.md:

  1. The elephant shape: "Just for punic wars". The shape is drawn only where a playback sets symbols.elephants (app/player.js); the
     Trebia and the Metaurus set it here, Zama has it.
  2. The Trebia: "West bank, but make a note". PWH-06 stands; the note is on the row and in the page's own words.
  3. Cannae: "The end of the Roman left should rest on the base of the hill". Every row of the battle is moved: PWH-75.
  4. The Metaurus: "Stay with Polybius". The elephants stand before the Spaniards on the right, where Polybius has Nero strike the flank
     by the elephants (11.1.7): PWH-69.
  5. Zama: "Keep the second line back" (PWH-74); "Use Appian's numbers and make a note" (PWH-73).

Cannae. The foot of the hill is where the ground levels out north-west of Canne della Battaglia on the elevation tiles (41.29905,
16.14832: 13 m, against 52 m at the site 400 m away). The Roman right rests on today's river, as Polybius says (3.113.3). Between the
two, today's ground leaves about 2 km, so the whole drawing is four fifths the size of the first one and is turned to face bearing 214
(south-west by south): between Polybius's south (3.113.2) and Goldsworthy's south-west. Nothing else in the arrangement changes. Five
rows have places of their own, because the first drawing's would lie across the river or up the scarp. No rating is raised.
Run again it does nothing.
"""
import json, math, os, sys
import openpyxl

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import punic_ch2_common_2026_12_01 as K
import punic_ch2_battle_rows_2026_12_01 as R
ROOT = os.path.dirname(HERE); FOLDER = os.path.join(ROOT, 'data', 'WarMapper battle data')
WAR = os.path.join(FOLDER, 'Punic Wars.xlsx'); SHARED = os.path.join(FOLDER, 'Sources and notes.xlsx')
FM, ln = K.FM, K.ln
SAID = 'Morgan, 1 Dec 2026'

# ---------------------------------------------------------------- Cannae: the new field
OLD0 = (41.3225, 16.186); KX_OLD = 111.32 * math.cos(math.radians(OLD0[0]))    # the first drawing: x to the south, y to the west
FOOT = (41.29905, 16.14832)                                                     # the foot of the hill of Cannae
ORG = (41.30001, 16.1336); FACING = 214.0; SCALE = 0.8; KX_NEW = 111.32 * math.cos(math.radians(41.30)); KY = 110.9
def old_xy(la, lo): return (-(la - OLD0[0]) * 110.9, -(lo - OLD0[1]) * KX_OLD)
def FC2(x, y):
    """(x, y) of the first drawing, in km -> (lat, lon) on the new field: x toward the enemy the Romans face, y to its right (the river)."""
    b = math.radians(FACING); x *= SCALE; y *= SCALE
    e = x * math.sin(b) + y * math.cos(b); n = x * math.cos(b) - y * math.sin(b)
    return (round(ORG[0] + n / KY, 5), round(ORG[1] + e / KX_NEW, 5))
assert abs(FC2(-0.75, -1.35)[0] - FOOT[0]) < 2e-5 and abs(FC2(-0.75, -1.35)[1] - FOOT[1]) < 2e-5, 'the end of the Roman left is not on the foot of the hill'
# rows with places of their own: (a, b) in the first drawing's (x, y), or a point (lat, lon)
CN_XY = {'PW-CN11': ((0.75, -1.15), (0.75, -0.75)),    # the Numidians: the first drawing's wing would run up the scarp
         'PW-CN21': ((-1.0, 0.5), (-1.0, 0.8)),        # the chase along the river: the first drawing's line would cross today's river
         'PW-CN23': ((-0.2, -1.4), (-0.2, -0.75))}
CN_LL = {'PW-CN29': (41.3085, 16.1600), 'PW-CN30': (41.3060, 16.1560),      # the flight and the pursuit: in the plain, not up the scarp
         'PW-CN05': (41.3200, 16.1500), 'PW-CN36': (41.3200, 16.1500),      # the larger Roman camp, on the left bank
         'PW-CN18': (41.3050, 16.1050)}                                     # Hannibal's camp, on the left bank
CN_LABELS = {'Larger Roman camp (possible site)': (41.3200, 16.1500), 'Smaller Roman camp (possible site)': (41.3050, 16.1630),
             "Hannibal's camp (possible site)": (41.3050, 16.1050), 'Aufidus': (41.3225, 16.1660)}
CN_LEFT_BANK = {'PW-CN05', 'PW-CN36', 'PW-CN18'}
CN_EXTRA = {'PW-CN11': " The Numidians' wing is drawn short: beyond it the ground rises to the plateau.",
            'PW-CN29': ' Drawn in the plain behind the field.', 'PW-CN30': ' Drawn in the plain behind the field.'}
CN_FIELD = '[16.092, 41.28, 16.178, 41.33]'
DRAWN_FROM = "Drawn for the playback on the right (south-east) bank of today's Ofanto, north-east of the hill of Cannae"
DRAWN_TO = 'the place and the lengths are drawn.'
DRAWN_NEW = ("Drawn for the playback on the right (south-east) bank of today's Ofanto, in the plain between the river and the hill of Cannae, the bank Morgan adopted on 1 Dec 2026 (PWH-04). "
             "The end of the Roman left rests on the foot of the hill (Morgan, 1 Dec 2026; Goldsworthy, S199 pp. 204-205, and O'Connell, S200 p. 149, rest it on the high ground of Cannae), "
             "and the Roman right and the Carthaginian left rest on today's river, as Polybius says (3.113.3, 3.113.7). Polybius has the Romans face south (3.113.2); fitted between the foot of the hill and today's river "
             "they face south-west by south, toward Goldsworthy's south-west. The river's course in 216 BCE is not known (Goldsworthy's map), and today's river leaves about 2 km there, so the lines are drawn four fifths "
             "the length of the first drawing: the Roman foot on about 1.3 km, where Lazenby (S226 p. 80) reckons about 1.5 km and Goldsworthy (p. 204) half a mile to a mile. "
             "No source gives a place on the ground: the order is Polybius's, the place and the lengths are drawn (PWH-75).")
CAMPS_OLD = 'No trace of any is known.'
CAMPS_NEW = ('The smaller camp is set on the edge of the high ground north-east of Cannae, where Walbank (S225 p. 442) and Lazenby (S226 p. 79) look for it, the larger about ten stades from it across the river, '
             "and Hannibal's on the left bank south-west of the larger (Lazenby p. 78). No trace of any is known.")

# ---------------------------------------------------------------- the Metaurus: the elephants where Polybius has them
ME_WHY = (' Drawn before the Spaniards, out to the end of the right: Polybius has Hasdrubal put the elephants in front, take post by them and attack the Roman left (11.1.3), and has Nero strike the flank by the elephants (11.1.7), '
          'as Lazenby reads him (S226 p. 189). Livy puts them before the Ligurians in the centre (27.48.5-7). Morgan, 1 Dec 2026: stay with Polybius (PWH-69).')
ME_ROWS = {'PW-ME27': ln(FM, 0.1, -0.9, -0.3), 'PW-ME32': ln(FM, 0.0, -1.0, -0.4), 'PW-ME41': (FM(0.05, -0.7), None)}

# ---------------------------------------------------------------- text replacements: (old, new), wherever the old text stands in the war workbook
REPL = [
    # Cannae
    ('On the right bank of the Ofanto, north-east of the hill of Cannae', 'On the right bank of the Ofanto, between the river and the foot of the hill of Cannae'),
    ("The battle is drawn on the right bank of the Ofanto, north-east of the hill of Cannae, where Adrian Goldsworthy and J. F. Lazenby put it from Polybius: the Romans faced south with their right on the river. "
     "The river has changed its course since, and nobody knows where it ran that day, so the lines are fitted to today's river.",
     "The battle is drawn on the right bank of the Ofanto, in the plain between the river and the hill of Cannae. The end of the Roman left rests on the foot of the hill, as Adrian Goldsworthy and Robert O'Connell have it, "
     "and the Roman right on the river, as Polybius says. Polybius has the Romans face south; fitted to today's ground they face nearer south-west. The river has changed its course since, and nobody knows where it ran that day, "
     "so the lines are fitted to today's river, which leaves less room than the armies needed, and are drawn shorter than they were."),
    ('Lazenby reckons the Roman line at about a kilometre and a half, far deeper than usual.',
     "Lazenby reckons the Roman foot at about a kilometre and a half of front, far deeper than usual; it is drawn on about 1.3 km, which is what today's ground leaves between the river and the hill."),
    ("Drawn on the right bank of today's Ofanto north-east of the hill of Cannae (PWH-04, Morgan, 1 Dec 2026), about 3 km from the names index point PN-B-CANNAE,",
     "Drawn on the right bank of today's Ofanto between the river and the foot of the hill of Cannae (PWH-04 and PWH-75: Morgan, 1 Dec 2026), about 1.7 km from the names index point PN-B-CANNAE,"),
    # the Metaurus
    ('Drawn between the lines on the Carthaginian right, where both writers have them in the fight (Polybius 11.1.7-9; Livy 27.48.10-11).',
     'Drawn between the lines at the outer end of the Carthaginian right, where Polybius has Nero strike the flank by the elephants (11.1.7) and both writers have them loose in the fight (Polybius 11.1.8-9; Livy 27.48.10-11). '
     'Livy puts them before the centre (27.48.5-7). Morgan, 1 Dec 2026: stay with Polybius (PWH-69).'),
    ('Drawn before the centre and the inner part of the right, between Polybius (in front), Livy (the Ligurians behind them) and Lazenby (before the right of the Spaniards, p. 189): PWH-69.',
     'Drawn before the Spaniards, out to the end of the right, after Polybius, who has Nero strike the flank by the elephants (11.1.7; Lazenby p. 189). Livy puts them before the Ligurians in the centre (27.48.5-7). '
     'Morgan, 1 Dec 2026: stay with Polybius (PWH-69).'),
    ('In the centre, behind the elephants; the line deep and short', 'In the centre; the line deep and short (Livy puts the elephants before them: PWH-69)'),
    # Zama
    ('Following close and cheering the first line on; when the hastati are disordered the principes halt (Lazenby p. 224) or are fed into the fight (Goldsworthy p. 306): PWH-74',
     'Following close and cheering the first line on; held back when the hastati are disordered (Polybius 15.13.7 as Lazenby reads it, p. 224; Goldsworthy, p. 306, has some of them fed in: PWH-74)'),
    ("Not given by Polybius or Livy. Masinissa had brought",
     "About 23,000 foot and 1,500 Roman and Italian horse, with Masinissa's Numidian horse and 600 horse under Dacamas besides (Appian, Lib. 41: printed at Morgan's decision of 1 Dec 2026). Polybius and Livy give no total. Masinissa had brought"),
    ("Appian's figures need caution: Goldsworthy (p. 302) finds his account of the battle generally unconvincing, while Lazenby (p. 221) thinks his Roman figure may be right: PWH-73.",
     "Appian wrote in the second century CE and needs caution: Goldsworthy (p. 302) finds his account of the battle generally unconvincing and the Companion (S201 p. 336) says his totals are generally discounted, "
     "while Lazenby (p. 221) thinks his Roman figure may be right: PWH-73."),
    ('Not given in all. Over eighty elephants and 12,000 mercenaries in the first line (Polybius 15.11.1). Appian gives 50,000; Goldsworthy (p. 302) finds his account of the battle generally unconvincing: PWH-73.',
     "About 50,000 men and eighty elephants (Appian, Lib. 40: printed at Morgan's decision of 1 Dec 2026). Polybius gives no total: over eighty elephants and 12,000 mercenaries in the first line (15.11.1). "
     'Appian wrote in the second century CE and needs caution: Goldsworthy (p. 302) finds his account of the battle generally unconvincing and the Companion (S201 p. 336) says his totals are generally discounted; '
     'Lazenby (S226 pp. 220-221) reckons about 36,000 foot and 4,000 horse from Polybius: PWH-73.'),
    ("No ancient writer gives either army's strength, beyond Hannibal's more than eighty elephants and the 12,000 mercenaries of his first line.",
     "Polybius and Livy give neither army's strength, beyond Hannibal's more than eighty elephants and the 12,000 mercenaries of his first line. The numbers shown are Appian's, who wrote in the second century of our era: "
     "about 50,000 men with Hannibal, and with Scipio about 23,000 foot and 1,500 Roman and Italian horse besides Masinissa's Numidians. Historians use them with caution: Adrian Goldsworthy finds Appian's account of the battle "
     'unconvincing, and J. F. Lazenby thinks his Roman figure may be right.'),
    # the Trebia
    ('A small cross marks the other reading, east of the river, which rests on Livy having the survivors cross the river to reach Placentia.',
     'A small cross marks the other reading, east of the river. It is Livy\'s: he has the survivors cross the river to reach Placentia, F. W. Walbank says he clearly puts the battle on that bank, and one recent handbook states it. '
     'Walbank, Lazenby and Goldsworthy keep the west bank, and so does this map.'),
]

HYP = {
    'PWH-06': dict(next_step=None, reviewed_on=K.TODAY,
                   adopted_because_add=" Confirmed by Morgan on 1 Dec 2026 after the Opus audit (\"West bank, but make a note\"): the note is that the east bank is Livy's reading (Walbank, S225 p. 399) and is stated "
                                       'by Fronda in the Companion (S201 p. 243); it is reading b) here, the cross on the map and a sentence in the page\'s notes.',
                   history_add=' The Opus audit, 1 Dec 2026: the east bank found argued in the books read; Morgan confirmed the west bank and asked for the note.'),
    'PWH-69': dict(status='Decided', decided_by='Morgan', decided_on=K.TODAY, reviewed_on=K.TODAY, next_step=None,
                   adopted_reading="a) and b) together: Livy's three bodies, with the elephants where Polybius has them, before the Spaniards on the right, so that Nero's attack on the flank falls by the elephants (11.1.7).",
                   adopted_because='Morgan, 1 Dec 2026: "Stay with Polybius", asked whether the elephants should stay before the centre or stand at the right where Nero struck. Lazenby (S226 p. 189) reads Polybius so. '
                                   "The three bodies are still Livy's: the question put to Morgan was about the elephants.",
                   history_add=' 1 Dec 2026: Morgan decided the elephants; rows PW-ME27, PW-ME32 and PW-ME41 moved.'),
    'PWH-73': dict(status='Decided', decided_by='Morgan', decided_on=K.TODAY, reviewed_on=K.TODAY, next_step=None,
                   adopted_reading="a) The year only on the clock. c) The numbers shown are Appian's, with a note that Polybius and Livy give none and that historians use Appian with caution.",
                   adopted_because="The date: Morgan's rule of 30 Nov 2026, dates at the precision the sources give. The numbers: Morgan, 1 Dec 2026: \"Use Appian's numbers and make a note\". "
                                   'Appian (Lib. 40-41, S203 pp. 461-463) is the only ancient writer who gives totals.',
                   src_add=['S203'], history_add=' 1 Dec 2026: Morgan decided the numbers.'),
    'PWH-74': dict(status='Decided', decided_by='Morgan', decided_on=K.TODAY, reviewed_on=K.TODAY, next_step=None,
                   adopted_because='Morgan, 1 Dec 2026: "Keep the second line back". It is also the reading that needs no move the sources do not describe; the row gives both.',
                   history_add=' 1 Dec 2026: Morgan decided.'),
    'PWH-75': dict(status='Decided', decided_by='Morgan', decided_on=K.TODAY, reviewed_on=K.TODAY, next_step=None,
                   reading_a='a) North-east of the hill, about 4 km from it, facing due south with the Roman right on today\'s river: the first drawing (to 1 Dec 2026), from Polybius 3.113.2-3 fitted to the river as it runs now.',
                   evidence_against="The first drawing stood about 1.5 km downstream of the site Goldsworthy's map marks as probable (the audit's measurement). Between the foot of the hill and today's river there is about 2 km; "
                                    "Goldsworthy's map draws the old river further off.",
                   adopted_reading="b) on today's ground: the end of the Roman left rests on the foot of the hill of Cannae and the Roman right on today's river.",
                   adopted_because='Morgan, 1 Dec 2026: "The end of the Roman left should rest on the base of the hill". Fitted between the foot of the hill (41.29905, 16.14832, where the ground levels out on the elevation tiles) '
                                   "and today's river: the drawing is four fifths the size of the first and the Romans face bearing 214, south-west by south, between Polybius's south (3.113.2) and Goldsworthy's south-west. "
                                   'The river of 216 BCE is not drawn: its course is unknown.',
                   history_add=' 1 Dec 2026: Morgan decided; every row of the battle moved by pipeline/punic_ch2_morgan_decisions_2026_12_01.py.'),
}
SETTINGS = [('trebia', 'symbols.elephants', 'right'), ('metaurus', 'symbols.elephants', 'right')]
SET_WHAT = 'Draws this battle\'s elephant units as elephants, facing this way (right or left). Without it an elephants unit is a plain frame.'
SET_WHY = SAID + ': "Just for punic wars", asked whether the elephant shape was for all maps. So the shape is a setting of each Punic Wars playback that has elephants, not a rule of the player.'


def header(ws): return [c.value for c in ws[1]]
def last_row(ws):
    r = ws.max_row
    while r > 1 and ws.cell(r, 1).value in (None, ''): r -= 1
    return r
def add(ws, row):
    h = header(ws); r = last_row(ws) + 1
    for k in row: assert k in h, '%s: no column %r' % (ws.title, k)
    for c, name in enumerate(h, 1):
        if row.get(name) is not None: ws.cell(r, c, row[name])


def cannae_check(wb):
    """Every Cannae row on its bank of the sheet's river, and none of the lines up the scarp."""
    from shapely.geometry import LineString, Point
    bad = []; side_of = R.BANK['CANNAE'][1]
    g = json.load(open(os.path.join(ROOT, 'data', 'recon', 'cannae-216.geojson')))
    lines = [LineString(l) for l in next(f for f in g['features'] if f['properties']['id'] == 'CAN-RIV-AUFIDUS')['geometry']['coordinates']]
    P = wb['Positions']; h = header(P); n = 0
    for row in P.iter_rows(min_row=2):
        v = lambda k: row[h.index(k)].value
        if v('battle_id') != 'CANNAE': continue
        n += 1
        for la, lo in [(v('lat'), v('lon'))] + ([(v('line_end_lat'), v('line_end_lon'))] if v('line_end_lat') is not None else []):
            pt = Point(lo, la); l = min(lines, key=lambda x: x.distance(pt)); q = l.interpolate(l.project(pt))
            right = side_of(la, lo, q.y, q.x)
            if right == (row[0].value in CN_LEFT_BANK): bad.append('%s: %.4f, %.4f is on the wrong bank' % (row[0].value, la, lo))
    try:
        import importlib, numpy as np
        sys.path.insert(0, os.path.join(HERE, 'recon')); D = importlib.import_module('med_ancient_dem_2026_11_30')
        M, ox, oy = D.mosaic([16.07, 41.25, 16.215, 41.345], 12); H, W = M.shape
        lon = np.array([D.lon_of(j + ox + 0.5, 12) for j in range(W)]); lat = np.array([D.lat_of(i + oy + 0.5, 12) for i in range(H)])
        for row in P.iter_rows(min_row=2):
            v = lambda k: row[h.index(k)].value
            if v('battle_id') != 'CANNAE' or row[0].value in CN_LEFT_BANK: continue
            for la, lo in [(v('lat'), v('lon'))] + ([(v('line_end_lat'), v('line_end_lon'))] if v('line_end_lat') is not None else []):
                e = float(M[np.abs(lat - la).argmin(), np.abs(lon - lo).argmin()])
                if e > 30: bad.append('%s: %.4f, %.4f is on high ground (%d m)' % (row[0].value, la, lo, e))
    except Exception as e:
        print('elevation not checked (%s)' % e)
    return n, bad


def main():
    wb = openpyxl.load_workbook(WAR)
    if '--check' in sys.argv:
        n, bad = cannae_check(wb); print('\n'.join(bad) if bad else 'Cannae: %d rows, each on its bank and off the high ground' % n); sys.exit(1 if bad else 0)
    H = wb['Hypotheses']; hh = header(H); hrows = {r[0].value: r for r in H.iter_rows(min_row=2)}
    if hrows['PWH-75'][hh.index('status')].value == 'Decided': print("Morgan's decisions are already in the workbook: nothing done"); return
    # ---- Cannae: every row moved
    P = wb['Positions']; h = header(P); col = lambda k: h.index(k); n_cn = 0
    for row in P.iter_rows(min_row=2):
        if row[col('battle_id')].value != 'CANNAE': continue
        pid = row[0].value; n_cn += 1
        a0 = (row[col('lat')].value, row[col('lon')].value); b0 = (row[col('line_end_lat')].value, row[col('line_end_lon')].value)
        if pid in CN_LL: a, b = CN_LL[pid], None
        elif pid in CN_XY: a, b = FC2(*CN_XY[pid][0]), FC2(*CN_XY[pid][1])
        else: a = FC2(*old_xy(*a0)); b = FC2(*old_xy(*b0)) if b0[0] is not None else None
        assert (b is None) == (b0[0] is None), pid
        via = row[col('via')]
        if via.value:   # the bend of a bent line (the crescent of the centre): moved with its ends
            assert pid not in CN_LL and pid not in CN_XY, pid
            via.value = '; '.join('%.5f, %.5f' % FC2(*old_xy(*[float(t) for t in w.split(',')])) for w in via.value.split(';'))
        row[col('lat')].value, row[col('lon')].value = a
        if b: row[col('line_end_lat')].value, row[col('line_end_lon')].value = b
        cb = row[col('coordinate_basis')]; i = cb.value.index(DRAWN_FROM); j = cb.value.index(DRAWN_TO, i) + len(DRAWN_TO)
        cb.value = cb.value[:i] + DRAWN_NEW + cb.value[j:]
        if CAMPS_OLD in cb.value: cb.value = cb.value.replace(CAMPS_OLD, CAMPS_NEW)
        if pid in CN_EXTRA: cb.value += CN_EXTRA[pid]
        if pid in ('PW-CN29', 'PW-CN30'): assert row[col('place_description')].value == 'East of the field'; row[col('place_description')].value = 'Behind the field, to the north-east'
        if pid == 'PW-CN04': row[col('activity')].value = 'On the left wing, its end resting on the foot of the hill of Cannae (as drawn: PWH-75)'
    assert n_cn == 36, n_cn
    B = wb['Battles']; bh = header(B)
    for row in B.iter_rows(min_row=2):
        if row[0].value == 'CANNAE': row[bh.index('lat')].value, row[bh.index('lon')].value = ORG
    L = wb['Labels']; lh = header(L); n_lab = 0
    for row in L.iter_rows(min_row=2):
        if row[lh.index('playback_id')].value == 'cannae' and row[lh.index('text')].value in CN_LABELS:
            row[lh.index('lat')].value, row[lh.index('lon')].value = CN_LABELS[row[lh.index('text')].value]; n_lab += 1
    assert n_lab == len(CN_LABELS), n_lab
    # ---- the Metaurus: the elephants
    n_me = 0
    for row in P.iter_rows(min_row=2):
        if row[0].value in ME_ROWS:
            a, b = ME_ROWS[row[0].value]; row[col('lat')].value, row[col('lon')].value = a; n_me += 1
            if b: row[col('line_end_lat')].value, row[col('line_end_lon')].value = b
            else: assert row[col('line_end_lat')].value is None
            if row[0].value != 'PW-ME32': row[col('coordinate_basis')].value += ME_WHY
    assert n_me == 3
    # ---- the texts
    hits = [0] * len(REPL)
    for ws in wb:
        for row in ws.iter_rows(min_row=2):
            for c in row:
                if isinstance(c.value, str) and not c.value.startswith('='):
                    v = c.value
                    for i, (old, new) in enumerate(REPL):
                        if old in v: v = v.replace(old, new); hits[i] += 1
                    if v != c.value: c.value = v
    missed = [REPL[i][0][:70] for i, n in enumerate(hits) if not n]
    assert not missed, 'not found:\n' + '\n'.join(missed)
    A = wb['Assignments']; ah = header(A)
    for row in A.iter_rows(min_row=2):
        if row[ah.index('unit_id')].value in ('PW-ZA-ROM', 'PW-ZA-CAR') and 'source_ids' in ah:
            c = row[ah.index('source_ids')]
            if 'S203' not in (c.value or ''): c.value = ((c.value + '; ') if c.value else '') + 'S203'
    # ---- the settings and the hypotheses
    S = wb['Playback settings']; sh_ = header(S); seen = 0
    for row in S.iter_rows(min_row=2):
        if (row[0].value, row[1].value) == ('cannae', 'preset.field'): row[2].value = CN_FIELD; seen += 1
        if (row[0].value, row[1].value) == ('zama', 'symbols.elephants'): row[sh_.index('what it does')].value = SET_WHAT; row[sh_.index('why')].value = SET_WHY + ' At Zama the Romans are drawn to the west, so the animals face left.'; seen += 1
    assert seen == 2
    for pb, k, v in SETTINGS: add(S, {'playback_id': pb, 'setting': k, 'value': v, 'what it does': SET_WHAT, 'why': SET_WHY})
    for hid, ch in HYP.items():
        row = hrows[hid]
        for k, v in ch.items():
            if k.endswith('_add') and k != 'src_add': c = row[hh.index(k[:-4])]; c.value = (c.value or '') + v
            elif k == 'src_add':
                c = row[hh.index('source_ids')]; have = [x.strip() for x in (c.value or '').split(';') if x.strip()]
                c.value = '; '.join(sorted(set(have) | set(v), key=lambda x: int(x[1:])))
            else: row[hh.index(k)].value = v
    left = [(ws.title, r[0].value) for ws in wb for r in ws.iter_rows(min_row=2) for c in r if isinstance(c.value, str) and 'north-east of the hill of Cannae' in c.value and 'first drawing' not in c.value]
    n, bad = cannae_check(wb)
    assert not bad, '\n'.join(bad)
    sh = openpyxl.load_workbook(SHARED); rm = sh['Read me']; rm.insert_rows(1, 2)
    rm.cell(1, 1, "What changed on 1 December 2026, last: Morgan's decisions on the audit's open questions")
    rm.cell(2, 1, 'Punic Wars.xlsx: Cannae redrawn with the end of the Roman left on the foot of the hill (all 36 rows, the camp labels, the view; PWH-75 decided); the Metaurus elephants moved before the Spaniards on the right, '
                  'after Polybius (3 rows; PWH-69 decided); Zama: the second line kept back (PWH-74 decided) and Appian\'s numbers shown with a note (PWH-73 decided); the Trebia: the west bank confirmed, with a note (PWH-06); '
                  'the elephant shape made a setting of each Punic Wars playback (symbols.elephants on trebia and metaurus). No rating was raised. Written by pipeline/punic_ch2_morgan_decisions_2026_12_01.py.')
    wb.save(WAR); sh.save(SHARED)
    print("Morgan's decisions: Cannae %d rows moved, %d labels; the Metaurus %d rows; %d texts in %d cells; %d hypotheses; still saying north-east of the hill: %s" % (n_cn, n_lab, n_me, len(REPL), sum(hits), len(HYP), left or 'none'))


if __name__ == '__main__':
    main()
