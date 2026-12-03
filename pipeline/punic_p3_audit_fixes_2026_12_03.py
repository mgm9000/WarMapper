"""3 Dec 2026, P-3 (Fable): the fixes from the Opus audit of the moved Ecnomus rows (register D-33; Morgan said yes to the audit).

The audit (an Opus subagent, report only) checked commit 444df4e: the 37 rows PW-EC01 to PW-EC82, the five chapter positions at the
battle point, the five routes, the markers and the texts. It found the move exact (every row keeps its place in the frame to a metre),
every row inferred, low, 3 km, and the order of battle true to Polybius 1.25.7 to 1.28.14. It found these faults, put right here:

  D1  RPW-T1e-RF-16 (the fleet from the battle round Cape Pachynus to Messana) cut across the south-east corner of Sicily between
      Punta Secca and Pozzallo. The leg is P-2's; two bends are added so that it keeps to the sea.
  B1  The compass words in place_description were wrong for 17 rows (rows due south of the hill were called "south-west", and so on).
      Each row's words now follow its bearing from the hill of Ecnomus (37.10587 N, 13.90747 E).
  B2  reviewer_notes said the distance from the shore was unchanged. That holds (to about 300 m) for the rear and the inshore rows only:
      west of 13.84 E the coast falls back to the north, so 15 forward rows lie 0.4 to 3.4 km further from the shore than they did off
      Heraclea. Each of those rows now says by how much. No position moves: none rests on a source.
  C1  Lazenby's embarkation at Ecnomus is on pp. 84-85, not p. 84 alone.
  C2  "Soon after the Romans put out" said more than Lazenby does. His point (p. 90) is one of place: the attack came nearer the
      embarkation point than the Romans expected. B2's sentence, the "about" paragraph, PWH-13 and the index note are reworded.
  E1  In the notes of B2 and B2-1e, Lazenby's "p. 87" stood after Rankov's page and read as his.
  C4  PWH-40's next_step still opened "None" and "Only Lazenby speaks"; its source ids lacked Goldsworthy and Walbank.
  D2  The five chapter positions at the battle point were `stated`. Under the Licata reading no ancient writer places the fight there
      (Polybius 1.25.8 names Ecnomus for the embarkation only); the place follows Goldsworthy's maps. They are now `inferred` (still low).
  E3  The "about" text now names Walbank's commentary among the books used.

One finding was not accepted (C3): the audit could not read the plan on Walbank I p. 84 and doubted that it is set off Licata. Looked
at by eye on 3 Dec 2026, the plan ("Based on Kromayer") draws the coast with Ecnomus and Licata named on it, the wedge due south of them,
the first squadron on the leg toward the land, and a bar of 2 km (1000 m and 1 km either side of 0). By that bar the wedge's course runs
about 6 km off the shore under Ecnomus, which is where it is drawn here. Goldsworthy's copy (p. 110) carries a bar of the same length
marked 1 km, so the same drawing reads half the size there. PWH-13 now says this.

Run after pipeline/punic_p3_ch1_realignment_2026_12_02.py (its values are the earlier ones). Safe to run again.
"""
import os

import openpyxl

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, 'data', 'WarMapper battle data')
PW = os.path.join(DATA, 'Punic Wars.xlsx')
SN = os.path.join(DATA, 'Sources and notes.xlsx')
WHO = 'Opus audit, 3 Dec 2026'
WP = 'waypoints (lat, lon; ...)'


class Sheet:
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
        v = str(self.get(k, c))
        if marker not in v:
            self.put(k, **{c: (v.strip() + sep if v.strip() else '') + text})

    def swap(self, k, c, old, new):
        v = str(self.get(k, c))
        if old in v:
            self.put(k, **{c: v.replace(old, new)})


def add_id(cell, sid):
    ids = [x.strip() for x in str(cell or '').split(';') if x.strip()]
    if sid not in ids:
        ids.append(sid)
    return '; '.join(ids)


wb = openpyxl.load_workbook(PW)
P = Sheet(wb, 'Positions', 'pos_id')
R = Sheet(wb, 'Routes', 'route_id')
EC = ['PW-EC%02d' % n for n in (1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 20, 21, 22, 23, 24, 30, 31, 32, 40, 41, 42, 50, 51, 52, 60, 61, 62, 63, 70, 71, 72, 80, 81, 82)]

# ------------------------------------------------------------------ B1: the compass words, by each row's bearing from the hill of Ecnomus
SOUTH = 'At sea south of Ecnomus (modern Licata)'                      # bearings 173 to 200 degrees
for n in (1, 5, 8, 10, 20, 23, 30, 31, 40, 41, 42, 50, 51, 52, 71):
    P.put('PW-EC%02d' % n, place_description=SOUTH)
P.put('PW-EC72', place_description='Out to sea, south of Ecnomus (modern Licata)')                      # 179 to 186
P.put('PW-EC80', place_description='Inshore, south-west of Ecnomus (modern Licata)')                    # 227 to 229
P.put('PW-EC63', place_description='At sea west-south-west of Ecnomus, off the coast below Palma di Montechiaro')   # 242 to 253, 8 km off the shore

# ------------------------------------------------------------------ B2: what the move did to the distance from the shore
OLD_CLAIM = 'the order, the lengths and the distance from the shore are unchanged.'
HELD = 'the order and the lengths are unchanged, and the distance from the shore holds to about 300 m.'
FURTHER = {2: 1.1, 3: 1.2, 6: 1.1, 7: 1.2, 11: 0.6, 12: 1.2, 21: 1.0, 22: 1.2, 23: 0.4, 60: 0.8, 61: 1.8, 62: 1.4, 63: 3.4, 70: 0.7, 71: 0.4}   # km, measured on the two sheets
for pid in EC:
    n = int(pid[-2:])
    if n in FURTHER:
        P.swap(pid, 'reviewer_notes', OLD_CLAIM, 'the order and the lengths are unchanged; the coast west of 13.84 E falls back to the north, so this row lies about '
               '%.1f km further from the shore than it did off Heraclea.' % FURTHER[n])
    else:
        P.swap(pid, 'reviewer_notes', OLD_CLAIM, HELD)
    P.swap(pid, 'reviewer_notes', 'Not audited since the move.', 'Audited at the new site by Opus on 3 Dec 2026: the move is exact; the place words and this note were corrected.')
    # C1: Lazenby's pages for the site
    P.swap(pid, 'coordinate_basis', 'Lazenby, S214 pp. 84 and 90;', 'Lazenby, S214 pp. 84-85 and 90;')

# ------------------------------------------------------------------ D2 and C1: the five chapter positions at the battle point
for pid in ('T1c-RF-09', 'T1c-RA-10', 'T1c-CF-09', 'T1e-RF-01', 'T1e-CF-01'):
    P.put(pid, position_method='inferred')
    P.swap(pid, 'notes', 'S214 pp. 84, 90).', 'S214 pp. 84-85, 90).')
    P.note(pid, '%s: inferred, not stated. No ancient writer places the fight off Ecnomus (Polybius 1.25.8 names it for the embarkation only); the place follows '
           'Goldsworthy\'s maps (S199 pp. 66, 110).' % WHO, 'inferred, not stated')

# ------------------------------------------------------------------ D1: the voyage to Messana keeps to the sea
R.put('RPW-T1e-RF-16', waypoints='37.04500, 13.86000; 37.00000, 13.95000; 36.74000, 14.45000; 36.66000, 14.80000; 36.62000, 15.00000; 36.62000, 15.20000; '
                                 '37.00000, 15.35000; 37.50000, 15.25000; 37.85000, 15.36000; 38.10000, 15.62000; 38.19225, 15.55663')
R.note('RPW-T1e-RF-16', '%s: two bends added off Punta Secca and Pozzallo, where the straight leg crossed the land.' % WHO, 'two bends added off Punta Secca')

# ------------------------------------------------------------------ C2 and E1: the marker's sentence and its pages
C = Sheet(wb, 'Clashes', 'clash_id')
E = Sheet(wb, 'Events', 'event_id')
B2_TEXT = ('The two fleets meet off Ecnomus (modern Licata), not far from where the Romans had embarked: perhaps the largest sea battle ever fought. '
           'Zonaras puts the fight off Heraclea.')
PAGES_OLD = 'S214 pp. 84, 86-96; S216 (Zonaras 8.12) and S201 p. 156 for Heraclea (p. 87: probably the greatest sea battle ever fought).'
PAGES_NEW = 'S214 pp. 84-96 (p. 87: probably the greatest sea battle ever fought); S216 (Zonaras 8.12) and S201 p. 156 for Heraclea.'
for cid in ('B2', 'B2-1e'):
    C.swap(cid, 'notes', PAGES_OLD, PAGES_NEW)
    E.swap(cid, 'notes', PAGES_OLD, PAGES_NEW)
C.put('B2', result=B2_TEXT)
E.put('B2', summary=B2_TEXT)

# ------------------------------------------------------------------ C2 and E3: the playback's "about" text
ST = Sheet(wb, 'Playback settings', ('playback_id', 'setting'))
ST.swap(('ecnomus', 'about.3'), 'value', 'J. F. Lazenby has the fleets meet soon after the Romans put out.',
        'J. F. Lazenby has the Carthaginians attack nearer the Romans\' embarkation point than they expected.')
ST.swap(('ecnomus', 'about.1'), 'value', 'Boris Rankov\'s chapter in A Companion to the Punic Wars (2011) and Adrian Goldsworthy\'s The Punic Wars (2000).',
        'Boris Rankov\'s chapter in A Companion to the Punic Wars (2011), Adrian Goldsworthy\'s The Punic Wars (2000) and F. W. Walbank\'s A Historical Commentary on Polybius, '
        'volume I (1957).')

# ------------------------------------------------------------------ Hypotheses
H = Sheet(wb, 'Hypotheses', 'hypothesis_id')
H.put('PWH-13',
      reading_a='a) Off Ecnomus (modern Licata): the conventional reading. Goldsworthy\'s maps (pp. 66 and 110) draw it there. Lazenby (pp. 84-85) has the Romans embark at Ecnomus '
                'and (p. 90) meet the enemy nearer their embarkation point than they expected; he does not name the place of the fight outright. Walbank (I p. 84) prints a plan '
                'after Kromayer with Ecnomus and Licata named on its coast and the wedge due south of them.')
H.swap('PWH-13', 'adopted_because', 'Both books draw or tell the fight off Ecnomus.', 'Both books draw or imply the fight off Ecnomus (Goldsworthy draws it; Lazenby implies it).')
H.note('PWH-13', '%s: Lazenby\'s pages and wording corrected (pp. 84-85, 90: he implies the site, he does not state it). The plan on Walbank I p. 84 looked at by eye: its bar is 2 km '
       '(1000 m and 1 km either side of 0), and by it the wedge\'s course runs about 6 km off the shore under Ecnomus, as drawn here. Goldsworthy\'s copy (p. 110) carries a bar of '
       'the same length marked 1 km, so his reads half the size.' % WHO, 'Lazenby\'s pages and wording corrected', c='history')
H.swap('PWH-40', 'next_step', 'None. W-15 (2 Dec 2026): Only Lazenby speaks (The First Punic War pp. 87 and 96); Goldsworthy p. 112', 'W-15 (2 Dec 2026): Lazenby pp. 87 and 96; Goldsworthy p. 112')
H.put('PWH-40', source_ids=add_id(add_id(H.get('PWH-40', 'source_ids'), 'S199'), 'S225'))
H.note('PWH-40', '%s: the map key, Goldsworthy p. 113, Lazenby p. 96 and Polybius 1.28.7 confirmed as the next step gives them; both plans looked at by eye (the first squadron is '
       'on the leg toward the land in each).' % WHO, 'the map key, Goldsworthy p. 113', c='history')

wb.save(PW)
print('Saved', PW)

sn = openpyxl.load_workbook(SN)
G = Sheet(sn, 'Gazetteer', 'place_id')
G.swap('PN-B-ECNOMUS', 'notes', 'which Goldsworthy draws and Lazenby tells', 'which Goldsworthy draws and Lazenby implies')
sn.save(SN)
print('Saved', SN)
