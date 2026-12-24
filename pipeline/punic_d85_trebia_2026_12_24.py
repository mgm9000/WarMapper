"""D-85 (Morgan, 14 Dec 2026: "Draw it clearer with units falling back"), 24 Dec 2026: the Trebia, phase 7.

The Carthaginian bodies stood by the river to the end of the page. Polybius 3.74.9 has them follow as far as the river, stopped there by the
storm, and go back to their camp. A new row for each body, inferred and low, starts half way through phase 7 (after the ten thousand
and the horse have left for Placentia) and takes it back to the spot it holds in the camp in phases 1 and 2. Safe to run again.

The river rows are left as they are (the player ends each one when its new row starts). Half way is the earliest round share that leaves
Mago's line its rear: the player takes a line's rear from the nearest enemy in the middle of the row's own time, and with the row ending at
0.4 Mago's symbol changed sides in phases 5 to 7 and the Carthaginian symbols stayed apart as six marks instead of two.

The new rows are not added to the phase 7 event's pos_ids (PWE-TR7): tried, and the phase's box then moved to the river and held the
Carthaginian bodies apart as six marks instead of two."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'tools'))
import data_io

P = data_io.table('Punic Wars', 'Positions')
TR = data_io.table('Punic Wars', 'Tracks')
SHARE = '0.5'
# unit, its row by the river, its new row, its spot in the camp (from its phase 1 row; Mago's, who started in the watercourse, is chosen)
BODIES = [('PW-TR-CCVL', 'PW-TR57', 'PW-TR82', 'PW-TR09'), ('PW-TR-CCVR', 'PW-TR58', 'PW-TR83', 'PW-TR14'),
          ('PW-TR-MAGO', 'PW-TR59', 'PW-TR84', None), ('PW-TR-CINL', 'PW-TR63', 'PW-TR85', 'PW-TR10'),
          ('PW-TR-CINR', 'PW-TR64', 'PW-TR86', 'PW-TR13'), ('PW-TR-CCEN', 'PW-TR65', 'PW-TR87', 'PW-TR12'),
          ('PW-TR-ELL', 'PW-TR66', 'PW-TR88', 'PW-TR11'), ('PW-TR-ELR', 'PW-TR67', 'PW-TR89', 'PW-TR17'),
          ('PW-TR-CLTL', 'PW-TR55', 'PW-TR90', 'PW-TR15'), ('PW-TR-CLTR', 'PW-TR56', 'PW-TR91', 'PW-TR16')]
MAGO_SPOT = ('44.98807', '9.5435')

BASIS = ("Drawn for the playback on the west (left) bank of today's Trebbia, the bank Morgan adopted on 1 Dec 2026 (PWH-06). No source gives a place "
         "on the ground: the order is Polybius's, the place is drawn. Polybius 3.74.9 has the army follow as far as the river, unable to go further "
         "because of the storm, and go back to its camp. %s D-85 (Morgan, 14 Dec 2026: the bodies are drawn falling back).")
WORDS = 'Polybius 3.74.9: the Carthaginians pursued as far as the river, could not go further because of the storm, and went back to their camp.'

for unit, river, new, spot in BODIES:
    old = P.get(river)
    assert old['unit_id'] == unit, (river, old['unit_id'])
    if spot:
        s = P.get(spot); assert s['unit_id'] == unit, (spot, s['unit_id'])
        lat, lon = s['lat'], s['lon']; how = 'Drawn at the spot this body holds in the camp in phases 1 and 2 (%s).' % spot
    else:
        lat, lon = MAGO_SPOT; how = "Mago's detachment began the day in the watercourse; it is drawn with the rest in the camp."
    cells = {'pos_id': new, 'campaign_id': 'PUN2', 'battle_id': 'TREBIA', 'unit_id': unit, 'time_basis': old['time_basis'],
             'activity': 'Back to camp: the storm stopped the pursuit at the river', 'place_description': "Hannibal's camp", 'geometry': 'point',
             'lat': lat, 'lon': lon, 'coord_source': 'estimate', 'coord_precision_m': '1500', 'coordinate_basis': BASIS % how,
             'coordinate_confidence': 'low', 'source_ids': 'S196', 'source_wording': WORDS, 'position_method': 'inferred',
             'overall_confidence': 'low', 'review_status': 'Needs review', 'source_pages': 'S196 3.74.9', 'phase_from': 'PH-PW-TR7',
             'phase_to': 'PH-PW-TR7', 'date_precision': 'month', 'phase_from_share': SHARE}
    if P.has(new): P.set(new, **{k: v for k, v in cells.items() if k != 'pos_id'})
    else: P.add(cells)
    t = TR.get(('trebia', unit))
    have = [x.strip() for x in t['rows'].split(';')]
    if new not in have: TR.set(('trebia', unit), rows='; '.join(have + [new]))

print(data_io.save())
