"""Punic Wars Chapter 1: the clear fixes from the Opus audit of the Session 7 position rows (1 Dec 2026).

The audit is claude/punic-wars-session7-position-audit.md in the Project. Morgan said yes to applying the fixes that need no judgement:
citations added where Polybius or Lazenby places the force, ratings the rule forces down (no source names the place), the Camarina
citation, wrong pages and passages, and stale "Tied to" notes. The ten conflicts and the two implied-Carthage ratings (T1f-CF-01,
T1f-CH-01: citation added, rating left for Morgan) are not decided here. Run once; it asserts each old value before changing it.
"""
import openpyxl

WB = 'data/WarMapper battle data/Punic Wars.xlsx'
AUDIT = 'Opus audit 1 Dec 2026'
CB_OLD = '(Polybius 1.37, 1.54; Diodorus 23.18.1, 24.1.9)'
CB_NEW = '(Polybius 1.37; Diodorus 23.18.1, 24.1.9, reported by Lazenby p. 139)'

# pos_id: {column: new value}; '+notes' appends a sentence to notes; ('replace', old, new) edits text in place
FIX = {
    'M1a-CL-01': {'source_ids': 'S214; S186', 'source_pages': 'S214 p. 48'},
    'M1a-HI-01': {'source_ids': 'S196; S186', 'source_pages': 'S196 1.11.7'},
    'M1a-HI-02': {'coord_precision_m': 5000, 'coordinate_confidence': 'low', 'source_pages': 'S196 1.11.8; S214 p. 48',
                  '+notes': 'The Chalcidian mount has no located site: precision widened to 5 km.'},
    'M1a-V263-01': {'source_ids': 'S196; S214; S186', 'source_pages': 'S196 1.16.2; S214 pp. 51-52', 'position_method': 'inferred',
                    'overall_confidence': 'low', 'coordinate_confidence': 'low',
                    '+notes': 'No source names where the consuls of 263 landed: inferred, low.'},
    'M1a-SC-01': {'source_ids': 'S196; S214; S186', 'source_pages': 'S196 1.21.4; S214 p. 66'},
    'M1a-HN-01': {'source_ids': 'S196; S214; S186', 'source_pages': 'S196 1.21.6; S214 p. 66'},
    'M1a-HN-02': {'coordinate_confidence': 'low', 'overall_confidence': 'low', 'source_pages': 'S196 1.21.11; S214 p. 67',
                  '+notes': 'Capo Vaticano is Lazenby\'s "perhaps"; PWH-22 decided low.'},
    'M1a-RF-01': {'coordinate_confidence': 'low', 'overall_confidence': 'low', 'source_pages': 'S196 1.21.9-11',
                  '+notes': 'Capo Vaticano as PWH-22 decided: low.'},
    'M1a-RF-02': {'coordinate_confidence': 'low', 'overall_confidence': 'low', 'source_pages': 'S196 1.21.11; S214 p. 67',
                  '+notes': 'Capo Vaticano as PWH-22 decided: low.'},
    'M1a-RF-03': {'position_method': 'inferred', 'overall_confidence': 'low', 'source_pages': 'S196 1.22.1; S214 pp. 67, 70',
                  '+notes': 'Polybius has the fleet reach the coast of Sicily; Messana is Lazenby\'s presumption.'},
    'M1a-HF-01': {'source_ids': 'S196; S214; S186', 'source_pages': 'S196 1.21.6-8; S214 p. 66'},
    'T1c-RF-07': {'source_ids': 'S196; S214; S186', 'source_pages': 'S196 1.25.8; S214 p. 84'},
    'T1e-RF-04': {'source_ids': 'S196; S214', 'source_pages': 'S196 1.29.10; S214 p. 98', 'position_method': 'inferred',
                  'overall_confidence': 'low', 'coordinate_confidence': 'low',
                  'activity': ('replace', 'Manlius takes the fleet home (route and harbour not in a source)',
                               'Manlius takes the fleet home: along Sicily to Rome (P 1.29.10); the point at Messana is not in a source'),
                  '+notes': 'Polybius has Manlius reach Rome; whether to end the track at Rome or off the map is for Morgan.'},
    'T1e-RF-08': {'coordinate_basis': ('replace', CB_OLD, CB_NEW)},
    'T1f-RJ-04': {'coordinate_basis': ('replace', CB_OLD, CB_NEW)},
    'T1e-RF-14': {'source_ids': 'S196; S214; S186', 'source_pages': 'S196 1.39.6; S214 pp. 117-118'},
    'T1e-RR-01': {'source_ids': 'S196; S214; S201', 'source_pages': 'S196 1.29.3-10; S214 p. 98; S201 p. 157', 'position_method': 'inferred',
                  '+notes': 'Polybius leaves Regulus in Africa and garrisons Aspis but does not name Aspis as his post: inferred. Medium or low is for Morgan.'},
    'T1e-CS-03': {'source_ids': 'S196; S214; S186', 'source_pages': 'S196 1.38.3, 1.40.1; S214 p. 120'},
    'T1f-CF-01': {'source_ids': 'S196; S186', 'source_pages': 'S196 1.44.1',
                  '+notes': 'Polybius implies Carthage without naming it: whether this stays stated is for Morgan.'},
    'T1f-RH-01': {'source_ids': 'S196; S214; S186', 'source_pages': 'S196 1.56.10-11; S214 p. 148'},
    'T1f-CH-01': {'source_ids': 'S196; S214; S186', 'source_pages': 'S196 1.60.1-2; S214 p. 152',
                  '+notes': 'Polybius implies Carthage without naming it: whether this stays stated is for Morgan.'},
    # page and passage corrections, and added reporters (the audit's notes)
    'M1a-HA-01': {'activity': ('replace', 'Lazenby p. 58', 'Lazenby pp. 57-58'), 'source_pages': 'S214 pp. 57-58'},
    'M1a-V263-03': {'source_ids': 'S215; S214; S186', 'source_pages': 'S214 p. 52'},
    'M1a-P262-01': {'source_ids': 'S196', 'source_pages': 'S196 1.17.6'},
    'T1c-CF-04': {'activity': ('replace', '(P 1.27.5)', '(P 1.25.1-4; the commander P 1.27.5)'), 'source_pages': 'S196 1.25.1-4, 1.27.5; S214 p. 78'},
    'T1e-CF-02': {'activity': ('replace', '(P 1.29.8)', '(P 1.29.4-5)'), 'source_pages': 'S196 1.29.4-5; S214 p. 98'},
    'T1e-RF-05': {'source_ids': 'S196; S216; S214; S201; S186', 'source_pages': 'S214 pp. 107-109; S201 pp. 157-158'},
    'T1f-RJ-05': {'source_ids': 'S215; S214; S186', 'source_pages': 'S214 p. 139'},
    'T1c-RF-01': {'notes': ('replace', 'Tied to B1.', 'Tied to B1-1c.')},
    'T1c-CF-01': {'notes': ('replace', 'Tied to B1.', 'Tied to B1-1c.')},
    'T1e-RF-01': {'notes': ('replace', 'Tied to B2.', 'Tied to B2-1e.')},
    'T1e-CF-01': {'notes': ('replace', 'Tied to B2.', 'Tied to B2-1e.')},
}

wb = openpyxl.load_workbook(WB); ws = wb['Positions']
head = {c.value: i for i, c in enumerate(ws[1]) if c.value}
seen = set(); log = []
for row in ws.iter_rows(min_row=2):
    pid = row[head['pos_id']].value
    if pid not in FIX: continue
    seen.add(pid)
    for col, val in FIX[pid].items():
        if col == '+notes':
            c = row[head['notes']]; old = c.value or ''
            assert AUDIT not in old, 'already run: ' + pid
            c.value = (old.rstrip() + ' ' if old.strip() else '') + '%s: %s' % (AUDIT, val); log.append((pid, 'notes', '+'))
            continue
        c = row[head[col]]
        if isinstance(val, tuple):
            _, a, b = val; assert a in (c.value or ''), (pid, col, c.value); c.value = c.value.replace(a, b)
        else:
            c.value = val
        log.append((pid, col, c.value))
assert seen == set(FIX), set(FIX) - seen
wb.save(WB)
for x in log: print(*x, sep=' | ')
print(len(seen), 'rows,', len(log), 'cells')
