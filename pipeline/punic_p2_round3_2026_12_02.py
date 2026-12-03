"""2 Dec 2026, P-2 (Opus), third round: Morgan's answers of 19:51 PT on the Opus audit's findings (D-27).

  D-30 "Small fixes: approved": the audit's fixes to Session 17's rows in section 2a (pages, a citation, source ids, one wording, the Rome
       waypoint of Sempronius's march moved from 9 km east of the city to its edge).
  D-29 "Sempronius: follow Walbank": the dates stay as Walbank gives them; PWH-50 no longer credits Lazenby with them, and Lazenby's later
       dates (Hannibal's War pp. 54-55) are written in beside them.

Only rows found by id are touched. Safe to run again.
Run after pipeline/punic_p2_round2_2026_12_02.py, then python3 tools/export_battles.py and python3 tools/build.py
"""
import os
import openpyxl

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PW = os.path.join(ROOT, 'data', 'WarMapper battle data', 'Punic Wars.xlsx')
WHO = 'P-2 (Opus), 2 Dec 2026'
WP = 'waypoints (lat, lon; ...)'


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
            c = {'WP': WP}.get(c, c)
            assert c in self.col, 'no column %s' % c
            self.ws.cell(self.rows[k], self.col[c]).value = v

    def sub(self, k, c, old, new):
        v = self.get(k, c)
        assert old in v or new in v, '%s %s: %r not found' % (k, c, old)
        self.put(k, **{c: v.replace(old, new)})

    def note(self, k, text, marker, c='notes'):
        v = self.get(k, c)
        if marker not in v:
            self.put(k, **{c: (v.strip() + ' ' if v.strip() else '') + text})


wb = openpyxl.load_workbook(PW)
P = Sheet(wb, 'Positions', 'pos_id')
R = Sheet(wb, 'Routes', 'route_id')
H = Sheet(wb, 'Hypotheses', 'hypothesis_id')

# ------------------------------------------------------------------ D-30: the audit's fixes to Session 17's rows
for pid in ('T2a-HA-24', 'T2a-AG-01'):
    P.sub(pid, 'coordinate_basis', 'Lazenby pp. 44, 276:', 'Lazenby pp. 44, 277:')
    P.put(pid, source_pages='S226 pp. 44, 277; S196 3.52.2-3')
P.sub('T2a-HA-08', 'coordinate_basis', 'Polybius 3.17.1-2: Hannibal marches', 'Polybius 3.17.1-4: Hannibal marches')
P.put('T2a-HA-08', source_pages='S196 3.17.1-4')
P.sub('T2a-HA-10', 'coordinate_basis', 'Polybius 3.33.5: the army winters at New Carthage.',
      'Polybius 3.33.5: Hannibal winters at New Carthage and sends his Iberian troops home.')
P.put('T2a-HA-10', source_pages='S196 3.33.5')
for pid, sids, pages in (('T2a-HA-01', 'S196; S186', 'S196 3.13.3-5'),
                         ('T2a-HA-16', 'S196; S202; S186', 'S196 3.39.7-8; S202 21.24'),
                         ('T2a-HD-02', 'S202; S186', 'S202 21.61.1'),
                         ('T2a-SE-02', 'S225; S186', 'S225 p. 396')):
    P.put(pid, source_ids=sids, source_pages=pages)
for pid in ('T2a-PS-11', 'T2a-PS-12', 'T2a-SE-04', 'T2a-SE-06', 'T2a-HA-37'):
    s = [x.strip() for x in P.get(pid, 'source_ids').split(';') if x.strip()]
    if 'S199' not in s:
        s.append('S199')
    P.put(pid, source_ids='; '.join(s))
for pid in ('T2a-PS-11', 'T2a-PS-12', 'T2a-SE-04', 'T2a-SE-06'):
    P.put(pid, source_pages='S199 p. 172')
for pid in ('T2a-HA-36', 'T2a-HA-37'):
    P.sub(pid, 'coordinate_basis', "(row PW-TR12; Goldsworthy's map by Campremoldo di Sopra)",
          "(row PW-TR12; Goldsworthy's map by Campremoldo di Sopra; Walbank p. 402 gives the same site, after Kromayer)")
    P.put(pid, source_pages='S225 p. 402')
s = [x.strip() for x in P.get('T2a-HA-37', 'source_ids').split(';') if x.strip()]
if 'S225' not in s:
    P.put('T2a-HA-37', source_ids='; '.join(s + ['S225']))
for pid in ('T2a-HA-01', 'T2a-HA-08', 'T2a-HA-10', 'T2a-HA-16', 'T2a-HD-02', 'T2a-SE-02', 'T2a-HA-24', 'T2a-AG-01', 'T2a-PS-11', 'T2a-PS-12',
            'T2a-SE-04', 'T2a-SE-06', 'T2a-HA-36', 'T2a-HA-37'):
    P.note(pid, '%s (D-30, Morgan: the Opus audit\'s small fixes).' % WHO, 'D-30')
# the Rome waypoint: at the city's edge, not 9 km east of it (Polybius 3.68.12; Goldsworthy p. 173: past the city, outside the sacred boundary)
R.sub('RPW-T2a-SE-03', WP, '41.89000, 12.60000', '41.90000, 12.51000')
R.sub('RPW-T2a-SE-03', 'notes', 'Only the passing of Rome is from the sources;', 'Only the passing of Rome is from the sources (the point at the city\'s edge, D-30);')

# ------------------------------------------------------------------ D-29: Sempronius's dates stay with Walbank
H.sub('PWH-50', 'reading_a', '(Walbank p. 396, after De Sanctis; Lazenby p. 55).',
      '(Walbank p. 396, after De Sanctis). Lazenby (Hannibal\'s War p. 55) also counts the forty days from Rhegium, but dates the orders to the '
      'last fortnight of October, the army at Ariminum early in December and the junction with Scipio about mid-December (pp. 54-55).')
H.note('PWH-50', '%s: D-29, Morgan: the dates stay with Walbank; the row no longer credits Lazenby with the mid-November arrival, and '
       'his later dates are written in beside it (found by the Opus audit, D-27).' % WHO, 'D-29, Morgan', c='history')
H.note('PWH-50', 'The dates: Walbank (p. 396), by Morgan\'s choice of 2 Dec 2026 (D-29), over Lazenby\'s later ones (pp. 54-55).', 'D-29', c='adopted_because')

wb.save(PW)
print('Saved', PW)
