"""2 Dec 2026, P-2 (Opus): placements and conflicts from the register (claude/punic-wars-open-items.md).

Part A, done in this script (Morgan's decisions; no book needed):
  W-16 (D-05, "as listed", 2 Dec 15:10): T1e-RA-01 and T1e-RA-04 to inferred, low; T1e-RR-01 to low; T1f-RH-02 moved 1 km off Hercte
       (Monte Pellegrino, already the index point) toward Panormus, as Polybius 1.56.10-11 has the Roman camp in front of the city about
       5 stades from Hamilcar; T1f-CF-01 and T1f-CH-01 stay stated, with a note.
  W-13 (D-05): T1e-RF-13, the fleet aground at Meninx, moved off the island (the Pleiades point is inland, mid-Djerba) to the sea off its
       north-west corner, where Lazenby (The First Punic War p. 117) puts the greatest tide. The shipwreck mark and its line wait on Morgan's
       choice of option (a new icon or field changes the format).
Parts B to D (W-11 the Po crossing, W-12 the ten conflicts, W-18) are added once the books are read.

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

wb.save(PW)
print('Saved', PW)
