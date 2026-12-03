"""2 Dec 2026, P-2 (Opus), second round: Morgan's answers of 18:44 PT on the register (claude/punic-wars-open-items.md).

  D-21 "Do A": the fleet aground at Meninx (PWE-26) becomes a clash of the new kind `aground` (Punic Wars only), drawn on the island the
       sources name, with a thin line (`line_to`, new Clashes columns line_to_lat and line_to_lon) to where the fleet is drawn, offshore.
  D-23 "move to Goldsworthy location": PWH-96, the forum next to the merchant (rectangular) harbour (Goldsworthy p. 352). The forum, the
       temple and the street rows of the siege move with it (the three streets themselves are in pipeline/recon/punic_ch3_carthage_2026_12_02.py).
  D-24 "Follow the one book" (Lazenby, where Goldsworthy is silent):
       (3) PWH-100 Hippana on the coast near Termini (Lazenby p. 75); Pleiades's inland site becomes the dagger.
       (4) PWH-101 the fleet sets out for Africa from Messana (Zonaras 8.12, Lazenby p. 97): a new step T1e-RF-16.
       (6) PWH-103 Junius to Lilybaeum by sea with his two ships (Diodorus 24.1.10; Lazenby p. 140).
       (9) PWH-106 Carthalo relieves Drepana with the army after burning Agrigentum (Lazenby p. 114): a new step T1e-CS-05; the fleet stays home.

Only rows found by id (or a label by its text) are touched. Safe to run again.
Run after pipeline/punic_p2_placements_2026_12_02.py, then python3 tools/export_battles.py and python3 tools/build.py
"""
import os, re
import openpyxl

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, 'data', 'WarMapper battle data')
PW = os.path.join(DATA, 'Punic Wars.xlsx')
SN = os.path.join(DATA, 'Sources and notes.xlsx')
WHO = 'P-2 (Opus), 2 Dec 2026'
TODAY = '2026-12-02'
WP = 'waypoints (lat, lon; ...)'


class Sheet:
    def __init__(self, wb, name, key):
        self.ws = wb[name]
        self.col = {c.value: i + 1 for i, c in enumerate(self.ws[1]) if c.value}
        self.key = key
        self.rows = {self.ws.cell(r, self.col[key]).value: r for r in range(2, self.ws.max_row + 1)}

    def add_col(self, name):
        if name not in self.col:
            c = self.ws.max_column + 1
            self.ws.cell(1, c).value = name
            self.col[name] = c

    def get(self, k, c):
        assert k in self.rows, 'no row %s' % k
        return self.ws.cell(self.rows[k], self.col[c]).value or ''

    def put(self, k, **vals):
        assert k in self.rows, 'no row %s' % k
        for c, v in vals.items():
            c = {'WP': WP}.get(c, c)
            assert c in self.col, 'no column %s' % c
            self.ws.cell(self.rows[k], self.col[c]).value = v

    def note(self, k, text, marker, c='notes'):
        v = self.get(k, c)
        if marker not in v:
            self.put(k, **{c: (v.strip() + ' ' if v.strip() else '') + text})

    def like(self, model, new, **vals):
        """Add a row copied from model (formulas re-pointed to the new row), once; then set vals."""
        if new not in self.rows:
            src = self.rows[model]; r = self.ws.max_row + 1
            for c in range(1, self.ws.max_column + 1):
                v = self.ws.cell(src, c).value
                if isinstance(v, str) and v.startswith('='):
                    v = re.sub(r'([A-Z]+)%d\b' % src, lambda m: '%s%d' % (m.group(1), r), v)
                self.ws.cell(r, c).value = v
            self.rows[new] = r
            self.ws.cell(r, self.col[self.key]).value = new
        self.put(new, **vals)


def pts(s):
    return '; '.join('%.5f, %.5f' % p for p in s)


wb = openpyxl.load_workbook(PW)
P = Sheet(wb, 'Positions', 'pos_id')
R = Sheet(wb, 'Routes', 'route_id')
E = Sheet(wb, 'Events', 'event_id')
C = Sheet(wb, 'Clashes', 'clash_id')
H = Sheet(wb, 'Hypotheses', 'hypothesis_id')
CP = Sheet(wb, 'Control places', 'cplace_id')


def decide(hid, adopted, because, hist, **more):
    H.put(hid, adopted_reading=adopted, adopted_because=because, status='Decided', decided_by='Morgan', decided_on=TODAY, reviewed_on=TODAY,
          next_step=None, **more)
    H.note(hid, '%s: %s' % (WHO, hist), hist[:24], c='history')


# ------------------------------------------------------------------ D-21: the fleet aground at Meninx
C.add_col('line_to_lat'); C.add_col('line_to_lon')
MENINX = (33.78283, 10.88569)          # PN-MENINX, the island the sources name
SHOAL = (33.905, 10.72)                # T1e-RF-13, where the fleet is drawn
C.like('PWE-27', 'PWE-26', playback_id='pw1-africa', event_id='PWE-26', kind='aground', won_by=None, result_method='stated',
       result='On the shoals by Meninx the tide goes out and leaves the Roman fleet aground; it gets off only when the tide returns and the heavy '
              'gear is thrown overboard (Polybius 1.39.3-4).',
       ships='ROM', disputed=None, other_won_by=None, other_reading=None, other_source_ids=None, hypothesis_id=None,
       place='Aground by Meninx', lat=MENINX[0], lon=MENINX[1], coord_source='modern_map', coord_precision_m=15000,
       coordinate_basis='Names index PN-MENINX (Djerba; Pleiades representative point (S186)): the island the sources name. The thin line runs to '
                        'where the fleet is drawn, off its north-west corner, where Lazenby p. 117 puts the greatest tide',
       coordinate_confidence='low', overall_confidence='low', source_ids='S196; S201; S214',
       notes='Sources with pages: S196 (1.39.1-5); S201 p. 159; S214 p. 117. Aground: no side won and no ship is recorded lost here (the losses '
             'came in the storm after Panormus, PWE-27). Morgan, 2 Dec 2026 (D-21, option A; "aground").',
       review_status='Proposed by Opus (P-2), 2 Dec 2026, on Morgan\'s choice of option A',
       line_to_lat=SHOAL[0], line_to_lon=SHOAL[1])

# ------------------------------------------------------------------ D-23: PWH-96, the forum by the merchant harbour (Goldsworthy p. 352)
BASE = ('Drawn on the WarMapper sketch of Carthage (carthage-146), where every line is rated low: the walls, the lines, the mole, the quay and '
        'the streets are drawn from Appian\'s description, not found on the ground. What the body did is Appian\'s; the place and every length '
        'are drawn. ')
GOLD = 'Goldsworthy (p. 352) puts the forum next to the merchant (rectangular) harbour (Morgan, D-23, 2 Dec 2026). '
P.put('PW-CA41', lat=36.8422, lon=10.3226,
      coordinate_basis=BASE + 'Appian names the forum next to the Cothon (127). ' + GOLD + 'Not found on the ground: drawn just west of that harbour.')
P.put('PW-CA42', lat=36.8427, lon=10.3233,
      coordinate_basis=BASE + 'Appian puts the temple where the forum was (127). Neither is found: drawn beside the drawn forum, by the merchant harbour.')
for pid, lat, w, e, where in (('PW-CA43', 36.84395, 10.3198, 10.3220, 'Across the lower end of the three drawn streets (illustrative lines).'),
                              ('PW-CA44', 36.84570, 10.3203, 10.3226, 'Across the three drawn streets (illustrative lines), a third of the way up.'),
                              ('PW-CA45', 36.84995, 10.3216, 10.3240, 'Across the upper end of the three drawn streets (illustrative lines).'),
                              ('PW-CA46', 36.85070, 10.3218, 10.3242, 'At the top of the three drawn streets, under the drawn ring of Byrsa.')):
    P.put(pid, lat=lat, lon=w, line_end_lat=lat, line_end_lon=e, coordinate_basis=BASE + where + ' The streets climb from the forum by the merchant '
          'harbour (Goldsworthy p. 352; D-23).')
lab = wb['Labels']; lc = {c.value: i + 1 for i, c in enumerate(lab[1]) if c.value}
for r in range(2, lab.max_row + 1):
    if lab.cell(r, lc['playback_id']).value == 'carthage-siege' and str(lab.cell(r, lc['text']).value or '').startswith('Forum'):
        lab.cell(r, lc['lat']).value = 36.8418; lab.cell(r, lc['lon']).value = 10.3215; lab.cell(r, lc['text']).value = 'Forum (by the merchant harbour)'
decide('PWH-96', "c) The forum next to the merchant (rectangular) harbour, as Goldsworthy has it (p. 352): drawn just west of it, with the three "
       "streets climbing past the round harbour to Byrsa; all low. The earlier drawing, just north of the round harbour, is the dagger.",
       "Morgan, 2 Dec 2026 (D-23): Goldsworthy's place. Lazenby wrote nothing on the Third War.", 'D-23, Morgan: Goldsworthy\'s place.',
       reading_c='c) Goldsworthy (S199 p. 352): the Agora adjacent to the civil (rectangular) harbour.',
       alt_playback='carthage-siege', alt_kind='site', alt_readings='North of the round harbour (as first drawn): 36.84815, 10.32432')

# ------------------------------------------------------------------ D-24 (3): PWH-100, Hippana on the coast near Termini
HIP = (37.985, 13.660)
P.put('T1c-RA-05', lat=HIP[0], lon=HIP[1], coord_source='estimate', coord_precision_m=8000, coordinate_confidence='low',
      position_method='inferred', overall_confidence='low', place_description='Hippana (on the coast near Termini, as Lazenby reads it)',
      coordinate_basis='Lazenby p. 75 (n. 25): Hippana may have been on the coast near Termini; set by hand west of Thermae. Pleiades puts it '
                       'inland at Monte dei Cavalli, Prizzi (the dagger; PWH-100)', source_pages='S196 1.24.10; S214 p. 75')
P.note('T1c-RA-05', '%s (D-24, Morgan: follow the one book): moved to the coast near Termini.' % WHO, 'D-24, Morgan')
CP.put('PWP-1c-HIPPANA', lat=HIP[0], lon=HIP[1], coord_source='estimate', coord_precision_m=8000, coordinate_confidence='low',
       coordinate_basis='On the coast near Termini, as Lazenby p. 75 reads it (PWH-100; Morgan, D-24); Pleiades\'s inland site is the dagger')
R.put('RPW-T1c-RA-05', WP=pts([(38.11123, 13.35244), (38.06, 13.45), HIP]))
R.put('RPW-T1c-RA-06', WP=pts([HIP, (37.60426, 13.93402)]))
decide('PWH-100', 'b) On the coast near Termini (Lazenby p. 75), inferred, low; Pleiades\'s inland site is the dagger.',
       'Morgan, 2 Dec 2026 (D-24): follow the one book that speaks (Goldsworthy does not name it).', 'D-24, Morgan: follow the one book.',
       rows='T1c-RA-05; PWP-07; PWP-1c-HIPPANA; PN-HIPPANA', alt_playback='pw1-fleets', alt_kind='site', alt_readings='Monte dei Cavalli, Prizzi (Pleiades 462247): 37.70185, 13.43578')

# ------------------------------------------------------------------ D-24 (4): PWH-101, the fleet sets out from Messana
MESSANA = (38.19225, 15.55663)
P.like('T1e-RF-01', 'T1e-RF-16', start_earliest='-0255-07-12', start_latest='-0255-07-12', end_earliest='-0255-07-12', end_latest='-0255-07-12',
       activity='Refitted at Messana, then out for Africa (Zonaras 8.12)', place_description='Messana (modern Messina)', lat=MESSANA[0], lon=MESSANA[1],
       coord_source='modern_map', coord_precision_m=3000, coordinate_basis='Names index PN-MESSANA (Messina; Pleiades representative point (S186)): '
       'Zonaras 8.12 has the fleet set out from Messana; Lazenby p. 97 thinks it possible, the main Roman fleet base. Polybius 1.29.1 names no port',
       coordinate_confidence='low', source_ids='S216; S214; S196', source_wording=None, position_method='inferred', overall_confidence='low',
       notes='%s (D-24, Morgan: follow the one book; PWH-101).' % WHO, source_pages='S216 8.12; S214 p. 97; S196 1.29.1',
       review_status='Proposed by Opus (P-2), 2 Dec 2026, on Morgan\'s rule D-24')
R.like('RPW-T1e-RF-02', 'RPW-T1e-RF-16', from_pos_id='T1e-RF-01', to_pos_id='T1e-RF-16', kind='sea',
       notes='sea, round Pachynus and up the east coast (inferred, low; not from a source) (P-2). Not from a source: it only keeps the voyage off the land.',
       WP=pts([(37.33, 13.25), (37.00, 13.95), (36.62, 15.00), (36.62, 15.20), (37.00, 15.35), (37.50, 15.25), (37.85, 15.36), (38.10, 15.62), MESSANA]))
R.put('RPW-T1e-RF-02', from_pos_id='T1e-RF-16',
      notes='sea, through the strait and west along the north coast of Sicily to the Hermaeum (inferred, low; not from a source) (P-2). Not from a source: it only keeps the voyage off the land.',
      WP=pts([MESSANA, (38.26, 15.66), (38.28, 15.66), (38.30, 15.64), (38.32, 15.50), (38.22, 12.70), (38.02, 12.48), (37.08362, 11.04166)]))
P.put('T1e-RF-02', activity='Across from Messana to the Hermaeum (PWE-17); Rankov has the crossing from near Selinus (PWH-101)')
decide('PWH-101', 'b) From Messana (Zonaras 8.12; Lazenby p. 97): a step at Messana, inferred, low, then the crossing to the Hermaeum.',
       'Morgan, 2 Dec 2026 (D-24): follow the one book that speaks (Goldsworthy gives no port).', 'D-24, Morgan: follow the one book.',
       rows='T1e-RF-16; RPW-T1e-RF-16; RPW-T1e-RF-02; T1e-RF-02')

# ------------------------------------------------------------------ D-24 (6): PWH-103, Junius to Lilybaeum by sea
R.put('RPW-T1f-RJ-06', kind='sea',
      notes='sea, west along the south coast with his two surviving ships (Diodorus 24.1.10; Lazenby p. 140) (inferred, low) (P-2). The line '
            'only keeps the voyage off the land.',
      WP=pts([(36.87188, 14.44832), (36.80, 14.40), (36.98, 13.80), (37.20, 13.20), (37.55, 12.55), (37.80273, 12.42966)]))
P.put('T1f-RJ-06', source_ids='S196; S215; S214; S186', source_pages='S196 1.55.5; S215 24.1.10; S214 p. 140')
P.note('T1f-RJ-06', '%s (D-24, Morgan: follow the one book; PWH-103): by sea with his two ships, as Lazenby p. 140 reads Diodorus.' % WHO, 'PWH-103')
decide('PWH-103', 'a) for the symbol at Phintias (the advance half); b) for the way back: by sea, west, with the two surviving ships '
       '(Diodorus 24.1.10; Lazenby p. 140).', 'Morgan, 2 Dec 2026 (D-24): follow the one book that speaks on the route.', 'D-24, Morgan: follow the one book.')

# ------------------------------------------------------------------ D-24 (9): PWH-106, Carthalo carried by the army
DREP = (38.01713, 12.51782)
P.like('T1e-CS-02', 'T1e-CS-05', start_earliest='-0253-05-20', start_latest='-0253-05-20', end_earliest='-0253-05-20', end_latest='-0253-05-20',
       activity='Carthalo relieves Drepana', place_description='Drepana (modern Trapani)', lat=DREP[0], lon=DREP[1], coord_source='modern_map',
       coord_precision_m=3000, coordinate_basis='Drepana (PN-DREPANA): Diodorus 23.18.3 (Lazenby p. 114) has Carthalo, after burning Agrigentum, beat '
       'off the attack on Drepana; whether by land or sea is not said. Not placed closer', coordinate_confidence='low',
       source_ids='S215; S214; S201', position_method='inferred', overall_confidence='low', source_pages='S215 23.18.2-3; S214 p. 114; S201 p. 159',
       notes='Tied to PWC-13. %s (D-24, Morgan: follow the one book; PWH-106).' % WHO,
       review_status='Proposed by Opus (P-2), 2 Dec 2026, on Morgan\'s rule D-24')
R.like('RPW-T1e-CS-03', 'RPW-T1e-CS-05', from_pos_id='T1e-CS-02', to_pos_id='T1e-CS-05', kind='land',
       notes='land, across western Sicily (inferred, low; not from a source) (P-2). Not from a source: it only keeps the march off the sea.',
       WP=pts([(37.29059, 13.58548), (37.55, 13.00), (37.85, 12.75), DREP]))
R.put('RPW-T1e-CS-03', from_pos_id='T1e-CS-05', WP=pts([DREP, (37.90, 12.52), (37.80273, 12.42966)]))
# the fleet no longer carries Carthalo: it stays home (inferred)
P.put('T1e-CF-05', activity='Stays home (inferred); Carthalo\'s relief of Drepana is drawn with the army (PWH-106)',
      place_description='Carthago (modern Carthage, near Tunis)', lat=36.85306, lon=10.32306, coord_precision_m=1000,
      coordinate_basis='Names index PN-CARTHAGO (Carthage, near Tunis; Pleiades representative point (S186)): not in a source', coordinate_confidence='low',
      source_ids='S214', position_method='inferred', overall_confidence='low', source_pages='S214 p. 114',
      notes='%s (D-24; PWH-106): no longer tied to PWC-13.' % WHO)
R.put('RPW-T1e-CF-05', playback='no', notes='Not drawn since 2 Dec 2026 (P-2, PWH-106): the fleet stays at Carthage.')
E.put('PWC-13', pos_ids='T1e-RF-11; T1e-CS-05')
C.put('PWC-13', ships='ROM')
C.note('PWC-13', 'P-2, 2 Dec 2026 (PWH-106): Carthalo came with the army; the ship mark is now the Roman fleet that attacked.', 'PWH-106')
decide('PWH-106', 'b) The army carries Carthalo from Agrigentum, burned, to Drepana (inferred, low; Lazenby p. 114); the fleet stays home.',
       'Morgan, 2 Dec 2026 (D-24): follow the one book that speaks (Goldsworthy does not mention it).', 'D-24, Morgan: follow the one book.',
       rows='T1e-CS-05; RPW-T1e-CS-05; RPW-T1e-CS-03; T1e-CF-05; RPW-T1e-CF-05; PWC-13')

# ------------------------------------------------------------------ the tracks list their rows: the new steps go in, in order
# (M1a-CL-05 was added in the first round but not listed on its track, so it was not drawn; put right here)
T = Sheet(wb, 'Tracks', 'track_id')
P.put('M1a-CL-05', coord_precision_m=15000)   # a 15 km circle: the land of Syracuse, not the city Hiero held
for tid, after, new in (('M1a-CL', 'M1a-CL-04', 'M1a-CL-05'), ('T1e-RF', 'T1e-RF-01', 'T1e-RF-16'), ('T1e-CS', 'T1e-CS-02', 'T1e-CS-05')):
    ids = [x.strip() for x in T.get(tid, 'rows').split(';') if x.strip()]
    if new not in ids:
        ids.insert(ids.index(after) + 1, new)
        T.put(tid, rows='; '.join(ids))

# ------------------------------------------------------------------ the Opus audit (D-27): P-2's own rows put right
# (Session 17's rows and the Sempronius dates are reported to Morgan, not changed here)
R.put('RPW-T1e-RF-04', WP=pts([(36.83851, 11.11579), (37.96, 12.42), (38.04, 12.50), (38.20, 12.72), (38.24, 13.48), (38.32, 15.62), (38.60, 15.75),
                                (39.50, 15.70), (40.00, 15.30), (40.15, 14.85), (40.40, 14.70), (40.55, 13.80), (41.10, 13.20), (41.35, 12.75),
                                (41.62, 12.35), (41.74, 12.25)]))          # round Punta Licosa
P.put('T1f-RH-02', coord_precision_m=1500)   # 1,002 m from Hercte's point with two 1,000 m circles; Polybius's 5 stades are about 900 m
R.put('RPW-T2a-HA-35', WP=pts([(45.185, 9.155), (45.07, 8.82), (45.040, 8.805)]))   # up the north bank, not over the Po before the crossing
P.put('T2a-HA-35', coordinate_basis="Not located. Polybius 3.66.5-6 has Hannibal turn back up the Po (west) for two days to bridge it, and "
      "Goldsworthy p. 171 the same; Livy 21.47.4-6 gives the two days but no direction (Coelius's 'higher up' is the version he rejects). "
      "Walbank I p. 400 reports Kromayer's site just below the Tanaro confluence and calls it hypothetical: set there by hand, on the Po as drawn")
P.put('T1c-RA-03', source_ids='S196; S215; S201; S214; S199; S186')
P.note('T1c-RA-03', 'Goldsworthy p. 83 dates it 260; Lazenby pp. 72-73 early 259 (PWH-99).', 'Goldsworthy p. 83 dates')
Asg = Sheet(wb, 'Assignments', 'assign_id')
Asg.put('A343', source_ids='S196; S215; S214; S199')
Asg.put('A404', source_ids='S196; S227; S226; S199')
H.put('PWH-98', reading_b='b) Philinus (Polybius 1.15): Claudius besieges Syracuse and Echetla; Diodorus 23.3 (Lazenby p. 50) has him besiege '
      'Echetla and fall back to Messana.')
H.note('PWH-99', 'Goldsworthy p. 83 puts it in 260, Lazenby pp. 72-73 early in 259; the event spans both.', 'Goldsworthy p. 83 puts', c='evidence_against')

wb.save(PW)

# ------------------------------------------------------------------ the names index: Hippana
sn = openpyxl.load_workbook(SN)
G = Sheet(sn, 'Gazetteer', 'place_id')
G.put('PN-HIPPANA', lat=HIP[0], lon=HIP[1], precision_m=8000, ident_status='disputed',
      modern_name='on the coast near Termini Imerese (Lazenby); or Monte dei Cavalli, Prizzi (Pleiades)', hypothesis_ids='PWH-100',
      point_set_by='by hand: Lazenby p. 75, the reading Morgan adopted on 2 Dec 2026 (PWH-100)')
G.note('PN-HIPPANA', 'P-2, 2 Dec 2026 (D-24): the point moved from Pleiades\'s Monte dei Cavalli to the coast near Termini (Lazenby p. 75, n. 25).', 'P-2, 2 Dec 2026')
sn.save(SN)
print('Saved', PW, 'and', SN)
