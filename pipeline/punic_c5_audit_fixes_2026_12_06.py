"""The Opus audit of C-5's Trebia rows (6 Dec 2026), its fixes applied at Morgan's word.
Safe to run any number of times (rows found by id; new rows added once; cells set to the same values).

  python3 pipeline/punic_c5_audit_fixes_2026_12_06.py
  python3 tools/export_battles.py && python3 tools/build.py

Morgan's answers (6 Dec 2026, after the audit's report): "Apply all" (the clear fixes); "Arrive with them in phase 7" (the Roman horse reach
Placentia with the ten thousand, Polybius 3.74.8); "With the ten thousand" (the left-wing horse follows the ten thousand's way, not the east
bank); "Keep stated, low" (the two rows at Placentia).

Clear fixes (each checked on the page on the Mac before applying):
- Goldsworthy's march of the ten thousand ("north, swinging round the Punic army and recrossing the Trebia opposite Placentia") is on p. 180,
  not p. 179: C-5 had changed a correct 180 to 179. Back to 180 on PW-TR68, RPW-TR1 and the RCEN box. The Numidians joining the wings are p. 178.
- The route opposite Placentia ran about 1 km down the drawn river's bed (RPW-TR1's last waypoint, 45.04984, 9.62914, stood 46 m from its line).
  Replaced by 45.04000, 9.59800 and 45.04000, 9.62500: one crossing at about 45.040 N, 9.609 E, where the river runs east and west for a short
  stretch; the leg to the town stays south and east of the river.
- The elephants (PW-TR66, TR67) were already about 720 m clear of the river at 9.5847 E; C-5's move put them on their own foot. Restored.
- The pursuit that stopped at the river is Polybius 3.74.9 (the section after the ten thousand's 3.74.7-8 and before the elephants' 3.74.11, as
  Lazenby p. 57 numbers them), not 3.74.10; Lazenby p. 57 does not say no one crossed, so he is not cited for it.
- The Numidians' recall is a modern reading: Polybius 3.72.10 is Sempronius recalling his own horse. Lazenby p. 57 puts the Numidians behind the
  heavier horse on one wing or the other; Goldsworthy p. 178 has them join both wings.
- Livy 21.56 has the garrison of Scipio's camp cross on rafts, not "survivors".

Morgan's two calls: the horse of both wings is driven off in phase 5 (a retreat, with its box then) and waits out of the fight; in phase 7 it
goes with the ten thousand to Placentia (a move, not a second retreat, so no further box: four boxes already come on at the start of phase 7).
New rows PW-TR71 (right wing, north of the field) and PW-TR72 (left wing, south of the field), inferred, low; PW-TR69, 70 (Placentia) now phase 7
only, still stated, low. Routes: RPW-TR2, 3 are now the phase-5 retreats; RPW-TR4, 5 (new) the phase-7 moves along the ten thousand's way.
"""
import os, openpyxl
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W = os.path.join(ROOT, 'data', 'WarMapper battle data', 'Punic Wars.xlsx')
PB = 'trebia'
AUDIT = ' The Opus audit of C-5 (6 Dec 2026), applied at Morgan\'s word.'
WEST_OLD_MARK = ' C-5 (6 Dec 2026, TB5): moved west'
WEST_NEW = (" C-5 (6 Dec 2026, TB5): moved west, clear of the drawn river (its line and its 220 m bed) at the 5 km view: no source has any "
            "Carthaginian body cross. Polybius 3.74.9 and Livy 21.56.7 have the pursuit stop at the river and the army go back to its camp.")
ELEPHANTS = {'PW-TR66': (44.98402, 9.58470, 44.98853, 9.58470), 'PW-TR67': (44.96147, 9.58470, 44.96598, 9.58470)}
TEN_K_TAIL = '45.02910, 9.58470; 45.04000, 9.59800; 45.04000, 9.62500'
BANK = ("Drawn for the playback on the west (left) bank of today's Trebbia, the bank Morgan adopted on 1 Dec 2026 (PWH-06), after Goldsworthy's map "
        "(S199 p. 174) and Lazenby (S226 p. 56), who says the exact place cannot be determined. No source gives a place on the ground: the order is "
        "Polybius's and Livy's, the place and the lengths are drawn.")
TB = ("No hour of the day is in any source read; Polybius gives only first light for the Numidians' ride (3.71.10). The row is placed by phase, "
      "in the order Polybius and Livy tell it (SR-45).")
WAIT = [  # pos_id, unit, lat, lon, activity, place, basis tail, callout
    ('PW-TR71', 'PW-TR-RCVR', 45.00600, 9.58300, 'Driven off the field; falls back north down the west bank',
     'North of the field, on the west bank of the Trebbia',
     ' Polybius has the Roman horse give way to the Carthaginian charge (3.73.6-7) and most of it later join the ten thousand and reach '
     'Placentia with them (3.74.8). Where the horse of the right wing waited is not told: drawn north of the field, on the ten thousand\'s '
     'way (the audit of C-5; Morgan, 6 Dec 2026).',
     'Driven off by the Carthaginian horse, the Roman horse of the right wing falls back north, out of the fight.'),
    ('PW-TR72', 'PW-TR-RCVL', 44.93800, 9.57800, 'Driven off the field; falls back south on the west bank',
     'South of the field, on the west bank of the Trebbia',
     ' Polybius has the Roman horse give way to the Carthaginian charge (3.73.6-7) and most of it later join the ten thousand and reach '
     'Placentia with them (3.74.8). Where the horse of the left wing went is not told: drawn falling back south, out of the fight, and in '
     'phase 7 riding round behind the Carthaginian line, the way the ten thousand cut, to follow them (the audit of C-5; Morgan, 6 Dec 2026).',
     'Driven off by the Carthaginian horse, the Roman horse of the left wing falls back south, out of the fight.'),
]
CAV_SRC = ('Polybius 3.73.6-7: as the heavy infantry met, the Carthaginian horse charged on both wings and the Roman horse gave way. 3.74.8: of the '
           'rest, the few infantry who got away and most of the cavalry went off to join the ten thousand and got safely into Placentia with them.')
ROUTES = [  # route_id, unit, from, to, waypoints, retreat, method, basis, wording
    ('RPW-TR2', 'PW-TR-RCVR', 'PW-TR44', 'PW-TR71', '45.00130, 9.58580', 'yes', 'straight',
     'A short line (about 1.1 km) north along the west bank, away from the fight; no source gives the way.',
     'Polybius 3.73.7: the Roman horse gave way.'),
    ('RPW-TR3', 'PW-TR-RCVL', 'PW-TR45', 'PW-TR72', '44.94500, 9.58300', 'yes', 'straight',
     'A short line (about 1.9 km) south along the west bank, away from the fight; no source gives the way.',
     'Polybius 3.73.7: the Roman horse gave way.'),
    ('RPW-TR4', 'PW-TR-RCVR', 'PW-TR71', 'PW-TR69', TEN_K_TAIL, '', None,
     "The ten thousand's way (RPW-TR1): north, and over the Trebia opposite the town (Goldsworthy p. 180). Polybius 3.74.8 has most of the horse "
     "join that body; no source gives the horse's own way.",
     'Polybius 3.74.8: most of the cavalry joined the ten thousand and got safely into Placentia with them.'),
    ('RPW-TR5', 'PW-TR-RCVL', 'PW-TR72', 'PW-TR70',
     '44.95500, 9.56000; 44.97500, 9.55800; 44.99844, 9.56057; ' + TEN_K_TAIL, '', None,
     "Round behind the Carthaginian line, where the ten thousand cut their way out, then their way to the town (RPW-TR1: Lazenby p. 57, "
     "Goldsworthy p. 180). Polybius 3.74.8 has most of the horse join that body; no source gives the horse's own way.",
     'Polybius 3.74.8: most of the cavalry joined the ten thousand and got safely into Placentia with them.'),
]
ENDS = {
    'PW-TR-RCEN': ('Cut off from their camp by the river and the storm, and seeing both wings gone, the front ranks of the centre keep their order and '
                   'march to Placentia (modern Piacenza), not fewer than ten thousand; most of the Roman horse and a few foot join them and get there '
                   'with them (Polybius 3.74.3-8; Livy 21.56.2-3). No ancient writer gives the way: drawn round behind the place of Hannibal\'s left '
                   'wing (Lazenby p. 57) and over the Trebia opposite the town (Goldsworthy p. 180).'),
    'PW-TR-RCVR': ('Driven off by the Carthaginian horse, most of the Roman cavalry get away, join the ten thousand and reach Placentia with them '
                   '(Polybius 3.74.8; Lazenby p. 57). Which way the right wing rode is not told: drawn falling back north down the west bank, then '
                   'going with the ten thousand.'),
    'PW-TR-RCVL': ('Driven off by the Carthaginian horse, most of the Roman cavalry get away, join the ten thousand and reach Placentia with them '
                   '(Polybius 3.74.8; Lazenby p. 57). Which way the left wing rode is not told: drawn falling back south, out of the fight, then '
                   'riding round behind the Carthaginian line to follow the ten thousand.'),
    'PW-TR-NUM': ('Their work as the lure done, the Numidians take their place in the battle; later they fall on the Roman flanks with the spearmen '
                  '(Polybius 3.73.7). Where they stood is a modern reading: Lazenby (p. 57) puts them behind the heavier horse on one wing or the '
                  'other, Goldsworthy (p. 178) has them join both wings. Drawn joining the right-wing horse, the nearer.'),
}
END_SOURCES = {'PW-TR-RCEN': 'S196; S227; S226; S199', 'PW-TR-RCVR': 'S196; S226', 'PW-TR-RCVL': 'S196; S226', 'PW-TR-NUM': 'S196; S226; S199'}
TRACK_ROWS = {'PW-TR-RCVR': ['PW-TR71', 'PW-TR69'], 'PW-TR-RCVL': ['PW-TR72', 'PW-TR70']}


def main():
    wb = openpyxl.load_workbook(W)

    def heads(ws): return {c.value: i + 1 for i, c in enumerate(ws[1]) if c.value}

    def find(ws, H, key, val):
        return next((r for r in range(2, ws.max_row + 1) if ws.cell(r, H[key]).value == val), None)

    def put(ws, H, r, vals):
        for k, v in vals.items():
            if k in H: ws.cell(r, H[k]).value = v

    def fix(ws, H, r, col, a, b):
        v = ws.cell(r, H[col]).value
        if v and a in v: ws.cell(r, H[col]).value = v.replace(a, b)

    # Positions
    ws = wb['Positions']; H = heads(ws)
    for pid in ('PW-TR57', 'PW-TR58', 'PW-TR66', 'PW-TR67'):
        r = find(ws, H, 'pos_id', pid); b = ws.cell(r, H['coordinate_basis']).value
        if WEST_OLD_MARK in b: b = b[:b.index(WEST_OLD_MARK)]
        ws.cell(r, H['coordinate_basis']).value = b + (WEST_NEW if pid in ('PW-TR57', 'PW-TR58') else '')
    for pid, (la, lo, la2, lo2) in ELEPHANTS.items():
        put(ws, H, find(ws, H, 'pos_id', pid), {'lat': la, 'lon': lo, 'line_end_lat': la2, 'line_end_lon': lo2})
    fix(ws, H, find(ws, H, 'pos_id', 'PW-TR68'), 'coordinate_basis', 'Goldsworthy (p. 179)', 'Goldsworthy (p. 180)')
    for pid in ('PW-TR69', 'PW-TR70'):
        r = find(ws, H, 'pos_id', pid)
        put(ws, H, r, {'phase_from': 'PH-PW-TR7', 'phase_to': 'PH-PW-TR7', 'callout': None if pid == 'PW-TR70' else
                       'Most of the Roman horse reach Placentia with the ten thousand.'})
        for col in ('coordinate_basis',):
            v = ws.cell(r, H[col]).value
            i = v.find(' Which way'); v = v[:i] if i >= 0 else v
            i = v.find(' The way there'); v = v[:i] if i >= 0 else v
            ws.cell(r, H[col]).value = v + (' The horse comes in with the ten thousand, as Polybius 3.74.8 has it (the audit of C-5; Morgan, '
                                             '6 Dec 2026).')
    for pid, unit, lat, lon, act, place, tail, co in WAIT:
        r = find(ws, H, 'pos_id', pid) or ws.max_row + 1
        vals = {'pos_id': pid, 'campaign_id': 'PUN2', 'battle_id': 'TREBIA', 'unit_id': unit, 'time_basis': TB, 'activity': act,
                'place_description': place, 'geometry': 'point', 'lat': lat, 'lon': lon, 'coord_source': 'estimate', 'coord_precision_m': 1500,
                'coordinate_basis': BANK + tail, 'coordinate_confidence': 'low', 'source_ids': 'S196; S226', 'source_wording': CAV_SRC,
                'position_method': 'inferred', 'overall_confidence': 'low', 'review_status': 'Needs review',
                'reviewer_notes': 'Added in the audit of C-5, 6 Dec 2026, at Morgan\'s word ("Arrive with them in phase 7").',
                'source_pages': 'S196 3.73.6-7, 3.74.8; S226 p. 57', 'cross_checked_by': 'S226 p. 57', 'phase_from': 'PH-PW-TR5',
                'phase_to': 'PH-PW-TR6', 'date_precision': 'month', 'callout': co}
        vals['unit_name'] = '=INDEX(Units!$B:$B,MATCH(D%d,Units!$A:$A,0))' % r
        vals['side'] = '=INDEX(Units!$D:$D,MATCH(D%d,Units!$A:$A,0))' % r
        vals['map_link'] = '=IF(O%d="","",HYPERLINK("https://www.openstreetmap.org/?mlat="&O%d&"&mlon="&P%d&"#map=13/"&O%d&"/"&P%d,"Open map"))' % ((r,) * 5)
        put(ws, H, r, vals)

    # Routes
    ws = wb['Routes']; H = heads(ws)
    r = find(ws, H, 'route_id', 'RPW-TR1')
    put(ws, H, r, {'waypoints (lat, lon; ...)': '44.99844, 9.56057; ' + TEN_K_TAIL})
    fix(ws, H, r, 'notes', 'Goldsworthy (p. 179)', 'Goldsworthy (p. 180)')
    fix(ws, H, r, 'route_basis', 'Goldsworthy p. 179', 'Goldsworthy p. 180')
    v = ws.cell(r, H['notes']).value
    if 'one crossing' not in v:
        ws.cell(r, H['notes']).value = v + (' The audit of C-5 (6 Dec 2026): the last waypoint stood in the drawn river and the line ran about 1 km down '
                                            'its bed; now one crossing at about 45.040 N, 9.609 E.')
    for rid, unit, a, b, wp, ret, meth, basis, wording in ROUTES:
        r = find(ws, H, 'route_id', rid) or ws.max_row + 1
        put(ws, H, r, {'route_id': rid, 'campaign_id': 'PUN2', 'battle_id': 'TREBIA', 'unit_id': unit, 'kind': 'land', 'from_pos_id': a,
                       'to_pos_id': b, 'waypoints (lat, lon; ...)': wp, 'source_ids': 'S196; S226; S199' if rid in ('RPW-TR4', 'RPW-TR5') else 'S196',
                       'source_wording': wording, 'confidence': 'low', 'playback': 'yes', 'retreat': ret or None, 'route_method': meth,
                       'route_basis': basis, 'notes': 'Drawn for the playback (the audit of C-5, 6 Dec 2026; Morgan: "Arrive with them in phase 7", '
                       '"With the ten thousand"). Inferred, low.'})

    # Tracks
    ws = wb['Tracks']; H = heads(ws)
    for tid, txt in ENDS.items():
        r = next(x for x in range(2, ws.max_row + 1) if ws.cell(x, H['playback_id']).value == PB and ws.cell(x, H['track_id']).value == tid)
        put(ws, H, r, {'end_text': txt, 'end_sources': END_SOURCES[tid]})
        if tid in TRACK_ROWS:
            rows = [x.strip() for x in ws.cell(r, H['rows']).value.split(';') if x.strip() not in ('PW-TR69', 'PW-TR70', 'PW-TR71', 'PW-TR72')]
            ws.cell(r, H['rows']).value = '; '.join(rows + TRACK_ROWS[tid])

    # Events: the waiting rows in phase 5, the town in phase 7
    ws = wb['Events']; H = heads(ws)
    for ev, drop, add in (('PWE-TR5', ['PW-TR69', 'PW-TR70'], ['PW-TR71', 'PW-TR72']), ('PWE-TR7', [], ['PW-TR69', 'PW-TR70'])):
        r = find(ws, H, 'event_id', ev); ids = [x.strip() for x in ws.cell(r, H['pos_ids']).value.split(';') if x.strip() not in drop]
        for p in add:
            if p not in ids: ids.append(p)
        ws.cell(r, H['pos_ids']).value = '; '.join(ids)

    # Phase 7's basis
    ws = wb['Phases']; H = heads(ws)
    fix(ws, H, find(ws, H, 'phase_id', 'PH-PW-TR7'), 'basis', "Livy has the camp's survivors cross the river on rafts",
        "Livy has the garrison of Scipio's camp cross the river on rafts")
    wb.save(W)
    print('done: Positions TR57, 58, 66, 67, 68, 69, 70, 71 (new), 72 (new); Routes RPW-TR1 to 5; Tracks RCEN, RCVR, RCVL, NUM; '
          'Events PWE-TR5, PWE-TR7; Phases PH-PW-TR7')


if __name__ == '__main__':
    main()
