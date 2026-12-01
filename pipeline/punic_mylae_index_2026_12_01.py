"""1 Dec 2026: Morgan's answer to PWH-41 ("Yes move the point"). The names index point for the battle of Mylae (PN-B-MYLAE) moves from the
sea north-west of the cape of Milazzo into the gulf east of the peninsula, to the centre of the battle as the playback `mylae` draws it
(pipeline/punic_ch1_battles_2026_11_30.py, frame FM). PWH-41 is decided, PWG-13 closed, and the Ecnomus index row says its reading is the
one Morgan adopted (PWH-13 b, 30 Nov 2026). Run once; run again it does nothing.

  python3 pipeline/punic_mylae_index_2026_12_01.py && python3 tools/export_battles.py && python3 tools/build.py
"""
import os
import openpyxl

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FOLDER = os.path.join(ROOT, 'data', 'WarMapper battle data')
WAR = os.path.join(FOLDER, 'Punic Wars.xlsx'); SHARED = os.path.join(FOLDER, 'Sources and notes.xlsx')
NEW = (38.268, 15.310); OLD = (38.27, 15.2); TODAY = '2026-12-01'


def row_of(ws, key):
    h = [c.value for c in ws[1]]
    r = next(r for r in ws.iter_rows(min_row=2) if r[0].value == key)
    return h, r


def main():
    sh = openpyxl.load_workbook(SHARED); h, r = row_of(sh['Gazetteer'], 'PN-B-MYLAE')
    if (r[h.index('lat')].value, r[h.index('lon')].value) == NEW: print('PN-B-MYLAE is already in the gulf: nothing done'); return
    assert (r[h.index('lat')].value, r[h.index('lon')].value) == OLD
    def put(row, hd, **kw):
        for k, v in kw.items(): row[hd.index(k)].value = v
    put(r, h, lat=NEW[0], lon=NEW[1], source_ids='S196; S199; S201; S214', ident_source_ids='S196; S199; S201; S214', hypothesis_ids='PWH-41',
        notes='Polybius puts the fight off the land of Mylae (1.23.2-3); Goldsworthy pp. 107-108. The Roman fleet came from the east, presumably from Messana (Lazenby p. 70; Rankov pp. 153-154), '
              'so the point is in the gulf east of the Milazzo peninsula (PWH-41 a, Morgan, 1 Dec 2026). No source gives a place on the water. Until 1 Dec 2026 the point was north-west of the cape (38.270, 15.200).',
        point_set_by='set by hand in the gulf east of the Milazzo peninsula, at the centre of the battle as the playback mylae draws it (Morgan, 1 Dec 2026: PWH-41 a)')
    h2, r2 = row_of(sh['Gazetteer'], 'PN-B-ECNOMUS')
    put(r2, h2, point_set_by='set by hand at sea off Heraclea Minoa: the reading Morgan adopted on 30 Nov 2026 (PWH-13 b)', review_status='decided 30 Nov 2026: see Hypotheses (PWH-13)')
    rm = sh['Read me']; rm.insert_rows(1, 2)
    rm.cell(1, 1, 'What changed on 1 December 2026: the names index point for the battle of Mylae')
    rm.cell(2, 1, 'Gazetteer: PN-B-MYLAE moved from 38.270, 15.200 (north-west of the cape of Milazzo) to 38.268, 15.310 (the gulf east of the peninsula), Morgan\'s answer to PWH-41. '
                  'PN-B-ECNOMUS: its notes now say the reading is the one Morgan adopted (PWH-13 b). Written by pipeline/punic_mylae_index_2026_12_01.py.')
    wb = openpyxl.load_workbook(WAR)
    h, r = row_of(wb['Hypotheses'], 'PWH-41')
    put(r, h, status='Decided', decided_by='Morgan', decided_on=TODAY, reviewed_on=TODAY, adopted_reading='a) the gulf east of the peninsula, low',
        adopted_because='It follows from where each fleet came from; it is inference, not a source\'s placing. Decided by Morgan, 1 Dec 2026, who had the names index point moved to match.',
        reading_b='b) North-west of the cape, where the names index had set its point by hand until 1 Dec 2026.', next_step='None.',
        alt_readings='North-west of the cape (the names index point until 1 Dec 2026): 38.270, 15.200',
        history=(r[h.index('history')].value or '') + ' 1 Dec 2026: Morgan decided a and had PN-B-MYLAE moved into the gulf.')
    h, r = row_of(wb['Gaps'], 'PWG-13')
    put(r, h, **{'status in v2': 'Closed 1 Dec 2026: Morgan decided PWH-41 a and the names index point was moved to 38.268, 15.310 (pipeline/punic_mylae_index_2026_12_01.py).'})
    h, r = row_of(wb['Battles'], 'MYLAE')
    put(r, h, coord_source='Drawn in the gulf east of the Milazzo peninsula (PWH-41 a, Morgan, 1 Dec 2026); the names index point PN-B-MYLAE is at the same place since that day.')
    wb.save(WAR); sh.save(SHARED)
    print('PN-B-MYLAE moved to %.3f, %.3f; PWH-41 decided; PWG-13 closed' % NEW)


if __name__ == '__main__':
    main()
