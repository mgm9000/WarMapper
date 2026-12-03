"""2 Dec 2026, P-2 (Opus): placements and conflicts from the register (claude/punic-wars-open-items.md).

Part A, done in this script (Morgan's decisions; no book needed):
  W-16 (D-05, "as listed", 2 Dec 15:10): T1e-RA-01 and T1e-RA-04 to inferred, low; T1e-RR-01 to low; T1f-RH-02 moved 1 km off Hercte
       (Monte Pellegrino, already the index point) toward Panormus, as Polybius 1.56.10-11 has the Roman camp in front of the city about
       5 stades from Hamilcar; T1f-CF-01 and T1f-CH-01 stay stated, with a note.
  W-13 (D-05): T1e-RF-13, the fleet aground at Meninx, moved off the island (the Pleiades point is inland, mid-Djerba) to the sea off its
       north-west corner, where Lazenby (The First Punic War p. 117) puts the greatest tide. The shipwreck mark and its line wait on Morgan's
       choice of option (a new icon or field changes the format).
Part B, W-11: the Po crossing (T2a-HA-35) moved above the Ticinus (Polybius 3.66.5-6; Livy 21.47; Goldsworthy p. 171; Walbank I p. 400).
Part C, W-12: the ten Session 7 conflicts, read against Lazenby and Goldsworthy (D-08); 1, 2, 5, 6 (the symbol), 7, 8, 10 applied;
       3, 4, 6 (the route), 9 left for Morgan. Recorded as PWH-98 to PWH-107; the Po as PWH-108.
Part D, W-18: PWH-36 decided on both books (about 250 Carthaginian warships, A343). PWH-68 decided by Morgan (keep Lazenby); PWH-96 goes to Morgan unchanged.

Only rows found by id are touched. Safe to run again.
Run: python3 pipeline/punic_p2_placements_2026_12_02.py, then python3 tools/export_battles.py and python3 tools/build.py
"""
import os
import openpyxl

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, 'data', 'WarMapper battle data')
PW = os.path.join(DATA, 'Punic Wars.xlsx')
WHO = 'P-2 (Opus), 2 Dec 2026'


class Sheet:
    def __init__(self, wb, name, key):
        self.ws = wb[name]
        self.col = {c.value: i + 1 for i, c in enumerate(self.ws[1]) if c.value}
        self.rows = {self.ws.cell(r, self.col[key]).value: r for r in range(2, self.ws.max_row + 1)}

    def get(self, k, c):
        assert k in self.rows, 'no row %s' % k
        return self.ws.cell(self.rows[k], self.col[c]).value or ''

    def put(self, k, **vals):
        assert k in self.rows, 'no row %s' % k
        for c, v in vals.items():
            c = c.replace('__', ' ')
            assert c in self.col, 'no column %s' % c
            self.ws.cell(self.rows[k], self.col[c]).value = v

    def note(self, k, text, marker, c='notes'):
        """Append text to a cell once (marker is a phrase inside text)."""
        v = self.get(k, c)
        if marker not in v:
            self.put(k, **{c: (v.strip() + ' ' if v.strip() else '') + text})

    def drop_note(self, k, old, c='notes'):
        v = self.get(k, c)
        if old in v:
            self.put(k, **{c: v.replace(old, '').strip()})


wb = openpyxl.load_workbook(PW)
P = Sheet(wb, 'Positions', 'pos_id')
R = Sheet(wb, 'Routes', 'route_id')
WP = 'waypoints (lat, lon; ...)'


def set_route_end(rid, end, start=None, keep=None):
    """Rewrite a route's waypoints: start, the bends in keep (or the old ones), end."""
    pts = [p.strip() for p in R.get(rid, WP).split(';')]
    mids = keep if keep is not None else pts[1:-1]
    R.put(rid, **{WP.replace(' ', '__'): '; '.join([start or pts[0]] + mids + [end])})


# ------------------------------------------------------------------ W-16: the rest of D-05
AUDIT7 = 'Opus audit 1 Dec 2026'
for pid, why in (('T1e-RA-01', 'Polybius 1.38.6 names Messana for the fleet only; the army there is inferred'),
                 ('T1e-RA-04', 'Diodorus (Lazenby p. 116) and Rankov p. 158 have Solus come over; no source puts the army there')):
    P.put(pid, position_method='inferred', overall_confidence='low', coordinate_confidence='low')
    P.note(pid, '%s (D-05, Morgan): %s, so inferred, low.' % (WHO, why), 'D-05, Morgan')

P.put('T1e-RR-01', overall_confidence='low', coordinate_confidence='low')
P.drop_note('T1e-RR-01', 'Medium or low is for Morgan.')
P.note('T1e-RR-01', '%s (D-05, Morgan): low.' % WHO, 'D-05, Morgan')

for pid, ref in (('T1f-CF-01', '1.44.1'), ('T1f-CH-01', '1.60.1-2')):
    P.drop_note(pid, '%s: Polybius implies Carthage without naming it: whether this stays stated is for Morgan.' % AUDIT7)
    P.note(pid, 'Polybius (%s) implies Carthage as the start without naming it; kept stated (Morgan, D-05, 2 Dec 2026).' % ref, 'D-05, 2 Dec 2026')

# T1f-RH-02: Polybius 1.56.10-11, the Roman camp in front of Panormus, about 5 stades (some 900 m) from Hamilcar on Hercte.
# Hercte is Monte Pellegrino on the sheet (PN-HERCTE; PWH-35; Morgan D-03, 2 Dec). The camp is set 1 km due south of the Hercte point, toward
# the city, so it no longer sits on the post Carthage holds (PWP-22).
RH2 = '38.15710, 13.35380'
P.put('T1f-RH-02', lat=38.1571, lon=13.3538, coord_source='estimate', coord_precision_m=1000, coordinate_confidence='low',
      place_description='Before Panormus, below Hercte (Monte Pellegrino)',
      coordinate_basis='Set by hand 1 km south of the Hercte point (PN-HERCTE, Monte Pellegrino), toward Panormus: Polybius 1.56.10-11 has the '
                       'Romans camp in front of the city about 5 stades from Hamilcar (Lazenby p. 148); not placed closer')
P.put('T1f-RH-02', source_pages='S196 1.56.10-11; S214 p. 148')
P.note('T1f-RH-02', '%s (D-05, Morgan): moved 1 km off Hercte itself, which Carthage holds (PWP-22).' % WHO, 'D-05, Morgan')
set_route_end('RPW-T1f-RH-02', RH2)
pts = [p.strip() for p in R.get('RPW-T1f-RH-03', WP).split(';')]
R.put('RPW-T1f-RH-03', **{WP.replace(' ', '__'): '; '.join([RH2] + pts[1:])})

# ------------------------------------------------------------------ W-13: the fleet aground, off the island
RF13 = '33.90500, 10.72000'
P.put('T1e-RF-13', lat=33.905, lon=10.72, coord_source='estimate', coord_precision_m=10000, coordinate_confidence='low', overall_confidence='low',
      place_description='The shoals off Meninx (Djerba), north-west corner',
      coordinate_basis='Set by hand at sea about 3 km off the north-west corner of Djerba (Meninx, PN-MENINX), where Lazenby p. 117 puts the '
                       'greatest tide; Polybius 1.39.3 names the island and its shoals only. The Pleiades point for the island is inland',
      source_pages='S196 1.39.1-5; S214 p. 117; S201 p. 159')
P.note('T1e-RF-13', '%s (D-05, Morgan): moved offshore; the mark for the grounding is still to come.' % WHO, 'D-05, Morgan')
set_route_end('RPW-T1e-RF-13', RF13, keep=[p.strip() for p in R.get('RPW-T1e-RF-13', WP).split(';')][1:6])
pts = [p.strip() for p in R.get('RPW-T1e-RF-14', WP).split(';')]
if pts[0] != RF13:
    R.put('RPW-T1e-RF-14', **{WP.replace(' ', '__'): '; '.join([RF13] + pts[4:])})

# ------------------------------------------------------------------ helpers for new rows
import re


def append_like(sheet, model_key, new_key, **vals):
    """Add a row copied from model_key (formulas re-pointed to the new row), once."""
    if new_key in sheet.rows:
        r = sheet.rows[new_key]
    else:
        src = sheet.rows[model_key]; r = sheet.ws.max_row + 1
        for c in range(1, sheet.ws.max_column + 1):
            v = sheet.ws.cell(src, c).value
            if isinstance(v, str) and v.startswith('='):
                v = re.sub(r'([A-Z]+)%d\b' % src, lambda m: '%s%d' % (m.group(1), r), v)
            sheet.ws.cell(r, c).value = v
        sheet.rows[new_key] = r
        sheet.ws.cell(r, 1).value = new_key
    sheet.put(new_key, **vals)


def pts(s):
    return '; '.join('%.5f, %.5f' % p for p in s)


# ------------------------------------------------------------------ W-11 (F5): the Po crossing, T2a-HA-35
# Polybius 3.66.5-6: Hannibal turns and marches two days up the Po, then bridges it with boats. Livy 21.47.4-6: Coelius has him cross higher
# up; the better authorities two days to find the place. Goldsworthy p. 171: two days westwards along the Po. Walbank I p. 400: westward up
# the left bank; Kromayer's site just below the Tanaro confluence, "necessarily hypothetical". Lazenby, Hannibal's War p. 53, writes
# "eastwards up the Po" while citing Polybius 3.66.5-8: read here as a slip (reported to Morgan). The point is set on the Po as drawn, just
# below the Tanaro, with a 15 km circle.
PO = (45.040, 8.805)
P.put('T2a-HA-35', lat=PO[0], lon=PO[1], coord_source='estimate', coord_precision_m=15000, coordinate_confidence='low',
      position_method='inferred', overall_confidence='low',
      place_description="On the Po, two days' march above the Ticinus (not located)",
      coordinate_basis="Not located. Polybius 3.66.5-6 and Livy 21.47.4-6 have Hannibal go two days up the Po (west) to bridge it; Goldsworthy "
                       "p. 171 the same. Walbank I p. 400 reports Kromayer's site just below the Tanaro confluence and calls it hypothetical: "
                       "set there by hand, on the Po as drawn",
      source_ids='S196; S202; S199; S225; S226',
      source_pages='S196 3.66.5-8; S202 21.47.4-6; S199 p. 171; S225 p. 400; S226 p. 53')
P.note('T2a-HA-35', '%s (W-11, F5; PWH-108): moved from 20 km below the Ticinus to above it.' % WHO, 'W-11, F5')
R.put('RPW-T2a-HA-35', **{WP.replace(' ', '__'): pts([(45.185, 9.155), PO])})
R.put('RPW-T2a-HA-36', **{WP.replace(' ', '__'): pts([PO, (44.9885, 9.5498)])})

# ------------------------------------------------------------------ W-12: Session 7's ten conflicts
D = {}   # conflict number -> hypothesis id

# 1. Claudius after Messana, 264. Both books: a foray toward Syracuse, then back (Goldsworthy p. 74; Lazenby pp. 50-51). A step is added.
P.put('M1a-CL-04', activity='Against the Carthaginians')
append_like(P, 'M1a-CL-04', 'M1a-CL-05', start_earliest='-0263-10-01', start_latest='-0263-10-01', end_earliest='-0263-10-01',
            end_latest='-0263-10-01', activity='A foray toward Syracuse, raiding its land; then the symbol leaves',
            place_description='The territory of Syracuse (not located)', lat=37.20, lon=15.10, coord_source='estimate',
            coord_precision_m=25000, coordinate_confidence='low', position_method='inferred', overall_confidence='low',
            coordinate_basis='Not located: Polybius 1.12.4 has Claudius ravage the land of Syracuse; Goldsworthy p. 74 a demonstration toward '
                             'the city, Lazenby pp. 50-51 a tentative approach, then a withdrawal. Set by hand north-west of the city',
            source_ids='S196; S199; S214', source_pages='S196 1.12.4; S199 p. 74; S214 pp. 50-51',
            notes='%s (W-12, conflict 1; PWH-98).' % WHO, review_status='Proposed by Opus (P-2), 2 Dec 2026, on Morgan\'s rule D-08')
append_like(R, 'RPW-M1a-CL-02', 'RPW-M1a-CL-05', kind='land', from_pos_id='M1a-CL-04', to_pos_id='M1a-CL-05',
            notes='land, drawn inland of Catania (inferred, low) (P-2). Not from a source: it only keeps the march off the sea.',
            **{WP.replace(' ', '__'): pts([(38.19225, 15.55663), (37.95, 15.30), (37.62, 14.95), (37.20, 15.10)])})
D[1] = 'PWH-98'

# 2. Who Hamilcar beat near Thermae, 259: Polybius (the allies, camped apart). Goldsworthy p. 83 follows him; Lazenby p. 73 gives both.
P.put('T1c-RA-03', position_method='inferred', overall_confidence='low')
P.note('T1c-RA-03', "%s (W-12, conflict 2; PWH-99): the symbol stands for Rome's Sicilian allies, who camped apart from the Romans "
       "(Polybius 1.24.3-4; Goldsworthy p. 83); Diodorus has the Romans themselves (Lazenby p. 73). Inferred." % WHO, 'conflict 2')
D[2] = 'PWH-99'

# 3. Where Hippana was: Lazenby p. 75 perhaps on the coast near Termini; Goldsworthy silent; the sheet has Pleiades' inland site. For Morgan.
P.put('T1c-RA-05', coordinate_confidence='low')
P.note('T1c-RA-05', '%s (W-12, conflict 3; PWH-100): Lazenby p. 75 puts Hippana perhaps on the coast near Termini; Goldsworthy does '
       'not name it. Coordinates low until Morgan decides.' % WHO, 'conflict 3')
D[3] = 'PWH-100'

# 4. Where the fleet set out for Africa, 256: route only; for Morgan (and redrawn by P-3 when Ecnomus moves).
D[4] = 'PWH-101'

# 5. Manlius takes the fleet to Rome (Polybius 1.29.10; Lazenby p. 98 "to Italy"). Drawn at the mouth of the Tiber, off the 1e map.
TIBER = (41.74, 12.25)
P.put('T1e-RF-04', lat=TIBER[0], lon=TIBER[1], coord_source='estimate', coord_precision_m=27000, coordinate_confidence='low',
      position_method='stated', overall_confidence='low', activity='Manlius takes the fleet home along Sicily to Rome (P 1.29.10)',
      place_description='Rome: the fleet at the mouth of the Tiber',
      coordinate_basis='Polybius 1.29.10 has Manlius reach Rome (Lazenby p. 98: back to Italy). Set by hand at the mouth of the Tiber, '
                       'with a circle that takes in the city (PN-ROMA); beyond the edge of the 1e map')
P.drop_note('T1e-RF-04', 'Opus audit 1 Dec 2026: Polybius has Manlius reach Rome; whether to end the track at Rome or off the map is for Morgan.')
P.note('T1e-RF-04', '%s (W-12, conflict 5; PWH-102): ends at Rome, as Polybius has it.' % WHO, 'conflict 5')
R.put('RPW-T1e-RF-04', notes='sea, along the north coast of Sicily, through the strait and up the coast of Italy (inferred, low; not from '
      'a source) (P-2). Not from a source: it only keeps the voyage off the land.',
      **{WP.replace(' ', '__'): pts([(36.83851, 11.11579), (37.96, 12.42), (38.04, 12.50), (38.20, 12.72), (38.24, 13.48), (38.32, 15.62),
                                     (38.60, 15.75), (39.50, 15.70), (40.00, 15.30), (40.40, 14.70), (40.55, 13.80), (41.10, 13.20),
                                     (41.35, 12.75), (41.62, 12.35), TIBER])})
R.put('RPW-T1e-RF-05', notes='sea, from the Tiber west of Sicily (inferred, low; not from a source) (P-2). Not from a source: it only '
      'keeps the voyage off the land.',
      **{WP.replace(' ', '__'): pts([TIBER, (41.72, 12.22), (41.00, 12.60), (38.30, 12.70), (38.02, 12.48), (36.83146, 11.94504)])})
D[5] = 'PWH-102'

# 6. The convoy of 249. Both books follow Polybius: the symbol off Phintias is the quaestors' advance half. How Junius reached Lilybaeum
#    (by sea with two ships, Lazenby p. 140; Goldsworthy silent; the route is drawn by land) is for Morgan.
P.note('T1f-RJ-03', "%s (W-12, conflict 6; PWH-103): the symbol stands for the advance half under the quaestors; Junius was still at "
       "Syracuse (Polybius 1.52.7-8, 1.53.7-13; Lazenby pp. 139-140; Goldsworthy pp. 121-122)." % WHO, 'conflict 6')
P.put('T1f-RJ-03', source_pages='S196 1.52.7-8, 1.53.7-13; S215 24.1.7; S214 pp. 139-140; S199 pp. 121-122')
D[6] = 'PWH-103'

# 7. Hamilcar Barca begins in Sicily, not at Carthage: Zonaras 8.16 (Lazenby p. 145) and Goldsworthy p. 95. Drepana is a guess.
DR = (38.01713, 12.51782)
P.put('T1f-HB-01', lat=DR[0], lon=DR[1], coord_source='estimate', coord_precision_m=3000, coordinate_confidence='low',
      position_method='inferred', overall_confidence='low', activity='Arrives in Sicily, probably at Drepana (inferred start)',
      place_description='Drepana (modern Trapani), the Carthaginian fleet base (inferred)',
      coordinate_basis='Not located: Zonaras 8.16 (Lazenby p. 145) has Hamilcar arrive in Sicily and deal first with mutinous mercenaries; '
                       'Goldsworthy p. 95 has him land in Sicily in 247. Drepana, the fleet base, is a guess',
      source_ids='S216; S214; S199', source_pages='S214 pp. 145-146; S199 p. 95')
P.drop_note('T1f-HB-01', "Its sources are those of the movement's first tied event: the step names no source of its own.")
P.note('T1f-HB-01', '%s (W-12, conflict 7; PWH-104): starts in Sicily, not at Carthage.' % WHO, 'conflict 7')
R.put('RPW-T1f-HB-02', **{WP.replace(' ', '__'): pts([DR, (38.02, 12.48), (38.20, 12.72), (38.24, 13.48), (38.32, 15.62), (38.28, 15.66),
                                                     (38.26, 15.66), (38.22, 15.62), (38.00, 15.62), (37.92, 15.70), (37.90, 15.80),
                                                     (37.90, 16.06), (37.96, 16.12), (38.22630, 16.24434)])})
D[7] = 'PWH-104'

# 8. The Romans at Eryx from 244: the posts were Junius's garrisons of 249; the army's move west is inferred (the audit's first option).
P.put('T1f-RH-03', position_method='inferred', overall_confidence='low', coordinate_confidence='low',
      source_pages='S196 1.55.10, 1.58.2; S214 p. 148; S199 p. 95')
P.note('T1f-RH-03', '%s (W-12, conflict 8; PWH-105): the posts on the summit and at the foot were the garrisons of 249 (Polybius '
       '1.55.10, 1.58.2); no source moves this army there (Lazenby p. 148; Goldsworthy p. 95 calls the force at the foot the main Roman '
       'forces). Inferred.' % WHO, 'conflict 8')
D[8] = 'PWH-105'

# 9. Carthalo in 254: one book speaks (Lazenby p. 114: Agrigentum burned, then Drepana relieved); sea or land not said. For Morgan.
D[9] = 'PWH-106'

# 10. Panormus as the start of the siege of 250: Diodorus 24.1.1 has the fleet put in at Panormus on its way (LacusCurtius, Walton). Kept.
P.put('T1f-RF-01', activity='Panormus, on the way to Lilybaeum (Diod 24.1.1)', source_pages='S215 24.1.1',
      coordinate_basis='Names index PN-PANORMUS (Palermo; Pleiades representative point (S186)): Diodorus 24.1.1 has the fleet put in at '
                       'Panormus on its way to Lilybaeum; Polybius 1.41.4 does not name it')
P.note('T1f-RF-01', '%s (W-12, conflict 10; PWH-107): Diodorus names Panormus, so the row stays stated.' % WHO, 'conflict 10')
D[10] = 'PWH-107'

# ------------------------------------------------------------------ W-18: PWH-36, the Carthaginian fleet at the Aegates
A = Sheet(wb, 'Assignments', 'assign_id')
A.put('A343', **{'strength / equipment': 'About 250 warships (Diodorus 24.11.1; accepted by Lazenby p. 155 and Goldsworthy p. 124). '
                 'Polybius gives no total; later Roman writers 400 ships. PWH-36.'})

# ------------------------------------------------------------------ Hypotheses
H = Sheet(wb, 'Hypotheses', 'hypothesis_id')
H.put('PWH-36', adopted_reading="a) Polybius for the losses; b) Diodorus's total of about 250 Carthaginian warships, which both books "
      "accept (Lazenby p. 155; Goldsworthy p. 124); the day printed as 10 Mar 241 BCE with the words Roman calendar beside it (SR-44).",
      status='Decided', decided_by='Morgan', decided_on='2026-12-02', reviewed_on='2026-12-02')
H.note('PWH-36', '%s: D-08: Lazenby and Goldsworthy (both accept 250); A343 now leads with it.' % WHO, 'A343 now leads', c='history')

TODAY = '2026-12-02'
HIST = '%s, W-12 (Session 7 conflict %%d): readings from the Session 7 audit, checked against Lazenby and Goldsworthy (D-08).' % WHO
rows = [
    # id, n, question, a, b, c, adopted, because, status, rows, sids, next
    ('PWH-98', 1, 'Claudius after Messana, 264: what did he do next?',
     'a) Polybius 1.12.4: he ravaged the land of Syracuse and besieged the city.',
     'b) Philinus (Polybius 1.15) and Diodorus 23.3 (Lazenby p. 50): he besieged Echetla and fell back to Messana.',
     'c) Goldsworthy p. 74 and Lazenby pp. 50-51: a foray toward Syracuse, no real siege, then a withdrawal.',
     'c) A foray into the territory of Syracuse (inferred, low), then the symbol leaves.',
     'Both books read it so (D-08); the audit gave no single reading.', 'Decided', 'M1a-CL-04; M1a-CL-05', 'S196; S215; S214; S199', ''),
    ('PWH-99', 2, 'Near Thermae, 259: whom did Hamilcar beat?',
     "a) Polybius 1.24.3-4: Rome's Sicilian allies, camped apart from the Romans; about 4,000 killed.",
     'b) Diodorus 23.9.4 (Lazenby p. 73): the Romans; 6,000.', '',
     "a) The allies: the Roman army symbol stands for them (inferred, low).",
     'Goldsworthy p. 83 follows Polybius; Lazenby p. 73 gives both. The audit\'s reading.', 'Decided', 'T1c-RA-03; PWC-06',
     'S196; S215; S214; S199', ''),
    ('PWH-100', 3, 'Where was Hippana (258)?',
     'a) Monte dei Cavalli near Prizzi, inland (Pleiades 462247, Barrington).',
     'b) Lazenby p. 75 (n. 25): perhaps on the coast near Termini.', '',
     'a) Pleiades, with the coordinates rated low.',
     'Goldsworthy does not name it; Lazenby differs from the sheet, so it is for Morgan (D-08).', 'Proposed', 'T1c-RA-05; PWP-07',
     'S196; S214; S186', 'For Morgan: keep Pleiades (a) or move to the coast near Termini (b).'),
    ('PWH-101', 4, 'From where did the fleet cross to Africa in 256?',
     'a) Rankov (Hoyos p. 157): from near Selinus.', 'b) Zonaras 8.12 (Lazenby p. 97, "not impossible"): from Messana.',
     'c) The route drawn now: straight from the Ecnomus point.',
     'c) As drawn, until Morgan decides; P-3 redraws it when Ecnomus moves off Licata.',
     'Goldsworthy p. 84 gives no port; Lazenby leans to Messana. For Morgan (D-08).', 'Proposed', 'RPW-T1e-RF-02',
     'S196; S216; S201; S214; S199', 'For Morgan: a), b) or c). Only the route changes.'),
    ('PWH-102', 5, 'Where did Manlius take the fleet in 256?',
     'a) Polybius 1.29.10: to Rome.', 'b) Lazenby p. 98: back to Italy.', 'c) The sheet had Messana, from no source.',
     'a) Rome: the point at the mouth of the Tiber, its circle taking in the city; off the 1e map.',
     'Polybius names Rome and Lazenby agrees; Goldsworthy is silent. The audit\'s reading.', 'Decided', 'T1e-RF-04; RPW-T1e-RF-04; RPW-T1e-RF-05',
     'S196; S214', ''),
    ('PWH-103', 6, 'The convoy of 249: what stands at Phintias, and how did Junius reach Lilybaeum?',
     'a) Polybius 1.52-55: the quaestors\' advance half shelters at an unnamed town while Junius is at Syracuse; Junius rejoins the army, '
     'by a way not given.',
     'b) Diodorus 24.1.7-10 (Lazenby p. 139): most of the fleet fights at Phintias; Junius, wrecked near Camarina with two ships, makes his '
     'way to Lilybaeum (Lazenby p. 140: by sea, westward).', '',
     'a) for the symbol at Phintias (a note says it is the advance half). The route to Lilybaeum stays by land until Morgan decides.',
     'Both books follow Polybius for the convoy (Lazenby pp. 139-140; Goldsworthy pp. 121-122). On the route only Lazenby speaks (by sea), '
     'which differs from the sheet: for Morgan.', 'Proposed', 'T1f-RJ-03; T1f-RJ-06; RPW-T1f-RJ-06', 'S196; S215; S214; S199',
     'For Morgan: draw RPW-T1f-RJ-06 by sea (Lazenby) or keep it by land.'),
    ('PWH-104', 7, 'When and where did Hamilcar Barca begin, 247?',
     'a) Polybius 1.56.1-3: he took command in the eighteenth year and raided Locri and Bruttium first; no start given.',
     'b) Zonaras 8.16 (Lazenby pp. 145-146): he arrived in Sicily under the consuls of 248/7, dealt with mutinous mercenaries, perhaps '
     'fought for Pelias, then raided Italy. Goldsworthy p. 95: landed in Sicily in 247.', 'c) The sheet had Carthage, from no source.',
     'b) Starts in Sicily, probably at Drepana (inferred, low); then the raid on Italy.',
     'Both books start him in Sicily (D-08); the place is a guess.', 'Decided', 'T1f-HB-01; RPW-T1f-HB-02', 'S196; S216; S214; S199', ''),
    ('PWH-105', 8, 'Who stood at Eryx for Rome from 244?',
     'a) The garrisons Junius placed in 249 (Polybius 1.55.10, 1.58.2).', 'b) The army from before Panormus, moved west (no source).', '',
     'b) kept as drawn, but inferred, low, with a note that the posts were the garrisons of 249.',
     "The audit's first option. Neither book moves the army (Lazenby p. 148); Goldsworthy p. 95 calls the force at the foot the main Roman "
     'forces, which does not contradict it.', 'Decided', 'T1f-RH-03', 'S196; S214; S199', ''),
    ('PWH-106', 9, 'Carthalo in 254: by sea or by land, and where does the army go after Agrigentum?',
     'a) As drawn: the fleet relieves Drepana; the army stays at Agrigentum (which the record makes Roman from 254).',
     'b) Lazenby p. 114 (Diodorus 23.18.2-3): Carthalo burned Agrigentum, then beat off the attack on Drepana: the army carries him on to '
     'Drepana (inferred).', '',
     'a) As drawn, until Morgan decides.', 'Goldsworthy does not mention it; Lazenby\'s order differs from the sheet: for Morgan (D-08).',
     'Proposed', 'T1e-CF-05; T1e-CS-02; PWC-13', 'S215; S214; S201',
     'For Morgan. Recommended b): a step for the army at Drepana in 254 (inferred, low) tied to PWC-13, the fleet step untied.'),
    ('PWH-107', 10, 'Where did the Roman fleet start the siege of Lilybaeum in 250?',
     'a) Diodorus 24.1.1: it put in at Panormus, then went on to Lilybaeum.', 'b) Polybius 1.41.4: it sailed for Sicily and anchored off '
     'Lilybaeum, with no stop named.', '',
     'a) Panormus, stated, citing Diodorus 24.1.1.',
     "The audit's test: Diodorus does name Panormus (read on LacusCurtius, Walton's translation). Neither book mentions the stop.",
     'Decided', 'T1f-RF-01', 'S215; S196', ''),
]
model = 'PWH-97'
for hid, n, q, a, b, c, adopted, because, status, rws, sids, nxt in rows:
    append_like(H, model, hid, battle_id=None, question=q, reading_a=a, reading_b=b, reading_c=c or None, evidence_for=None,
                evidence_against=None, adopted_reading=adopted, adopted_because=because, confidence='low', status=status,
                decided_by='Morgan' if status == 'Decided' else 'Claude (P-2); Morgan to decide',
                decided_on=TODAY, reviewed_on=TODAY, rows=rws, source_ids=sids, next_step=nxt or None, history=HIST % n,
                alt_playback=None, alt_kind=None, alt_side=None, alt_readings=None, alt_from=None, alt_to=None)

append_like(H, model, 'PWH-108', battle_id=None, question='Where did Hannibal bridge the Po after the Ticinus, 218?',
            reading_a="a) Two days' march up the Po (west) from the Ticinus (Polybius 3.66.5-6; Livy 21.47.4-6; Goldsworthy p. 171); "
                      "Kromayer's site just below the Tanaro confluence (Walbank I p. 400, 'necessarily hypothetical').",
            reading_b='b) Lazenby, Hannibal\'s War p. 53, writes "eastwards up the Po", citing Polybius 3.66.5-8: read as a slip.',
            reading_c='c) The point drawn before (Session 12): about 20 km below the Ticinus, from no source.',
            evidence_for=None, evidence_against=None,
            adopted_reading='a) On the Po just below the Tanaro, inferred, low, 15 km circle.',
            adopted_because='Both ancient authors and Goldsworthy go west; Lazenby\'s "up the Po" agrees and his "eastwards" does not match his '
                            'own citation. Morgan approved moving it west (D-01, F5).',
            confidence='low', status='Decided', decided_by='Morgan', decided_on=TODAY, reviewed_on=TODAY,
            rows='T2a-HA-35; RPW-T2a-HA-35; RPW-T2a-HA-36', source_ids='S196; S202; S199; S225; S226',
            next_step='Morgan to confirm that Lazenby\'s "eastwards" is a slip.', history='%s, W-11 (Session 16 F5).' % WHO,
            alt_playback=None, alt_kind=None, alt_side=None, alt_readings=None, alt_from=None, alt_to=None)

# ------------------------------------------------------------------ PWH-68, Cannae's commanders: Morgan, 2 Dec 2026 18:26 PT, "Keep Lazenby"
# Lazenby (Hannibal's War pp. 80, 82, 85) keeps Polybius's commanders: Servilius with "Marcus" in the centre (probably Minucius, not Atilius),
# Hasdrubal left, Hanno with the Numidians on the right (p. 82). The sheet already draws this; the row is decided and A404 cites him.
H.put('PWH-68', adopted_reading="a) Polybius's commanders as Lazenby keeps them (Hannibal's War pp. 80, 82, 85): Paullus right, Varro left, "
      "Servilius in the centre with a Marcus who was probably Minucius (c); Hasdrubal left, Hanno with the Numidians right; the foot drawn "
      "as one body. Goldsworthy (pp. 205, 207: Servilius alone; Livy's Maharbal) beside it.",
      adopted_because="Morgan, 2 Dec 2026: keep Lazenby (D-22), the books having disagreed (D-08).",
      status='Decided', decided_by='Morgan', decided_on='2026-12-02', reviewed_on='2026-12-02')
H.note('PWH-68', '%s: D-22, Morgan: keep Lazenby.' % WHO, 'D-22, Morgan', c='history')
A.put('A404', commander='Hanno (Polybius 3.114.7; Lazenby p. 82); Maharbal in Livy (22.46.7) and Goldsworthy p. 207')

wb.save(PW)
print('Saved', PW)
