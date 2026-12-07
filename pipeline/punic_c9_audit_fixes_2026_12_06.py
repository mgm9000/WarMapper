"""The Opus audit of C-9's rows (`cannae`), its fixes applied at Morgan's word (6 Dec 2026): "Apply all nine"; Hannibal's camp "Move to San
Ferdinando"; the fords "Keep as drawn"; the allied horse "Keep the retreat".
Run after pipeline/punic_c9_cannae_2026_12_06.py (which it corrects). Safe to run any number of times: cells are set outright, or replaced only
where the old words still stand.

  python3 pipeline/punic_c9_cannae_2026_12_06.py && python3 pipeline/punic_c9_audit_fixes_2026_12_06.py
  python3 tools/export_battles.py && python3 tools/build.py

F1  phase 1 and PWE-CN0A: the ten thousand were left in camp by Aemilius Paullus (Polybius 3.117.8; Lazenby p. 79; Goldsworthy p. 206).
F2  phase 5 (PH-PW-CN3): Polybius's order (3.115.2-4; Lazenby p. 83): the heavy infantry take the light troops' place after the cavalry fight;
    Goldsworthy (p. 208) has the skirmishers pull back first: in the basis.
F3  the light troops' box: "Polybius says no more of them"; the gaps are Lazenby's and Goldsworthy's; O'Connell (S200) cited, and on PW-CN14.
F4  PW-CN29, PW-CN30: the basis rewritten for a place off the field (the formed-line paragraph and the stale sentence gone).
F5  PW-CN29, PW-CN30: S199 in source_ids (p. 212 was cited).
F6  the allied horse's box: Polybius first for the seventy; Lazenby p. 84 and Goldsworthy p. 212 by page.
F7  PW-CN41 to 46: Goldsworthy p. 203 for Hannibal's camp.
F8  PW-CN37 to 39: part of the foot and light troops came from the smaller camp; drawn from the larger to keep the playback simple.
F9  end_approved for the light troops and the camp guard.
Hannibal's camp: moved about 3 km west to the high ground of San Ferdinando di Puglia (Goldsworthy p. 203); Lazenby p. 78 says only south-west of
the larger Roman camp, which this also is. Both on the left bank. Inferred, low, 3 km. The same point is Hannibal's camp on 2c-2 and 2e ("as the
battle playback labels it"), so those rows and the route ends at it move with it, and 2c-2's marker for the battle ahead (B5-2c2), whose circle takes in the camps, widens from 5 to 8 km. Two waypoints keep the marches to the fords north of the river.
"""
import os, openpyxl
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W = os.path.join(ROOT, 'data', 'WarMapper battle data', 'Punic Wars.xlsx')
PB = 'cannae'
OLD, NEW = (41.305, 16.105), (41.3006, 16.0705)   # Hannibal's camp: the old label point; San Ferdinando di Puglia's hill (Goldsworthy p. 203)
OLD_S, NEW_S = '41.30500, 16.10500', '41.30060, 16.07050'
PRE_LOW, PRE_UP = (41.3050, 16.1150), (41.2990, 16.1000)   # on the left bank, before each ford: the march from the camp stays north of the river

CAMP_OLD = "and Hannibal's on the left bank south-west of the larger (Lazenby p. 78)."
CAMP_NEW = ("and Hannibal's on the left bank on the high ground where San Ferdinando di Puglia now stands, as Goldsworthy (S199 p. 203) puts it; "
            "Lazenby (p. 78) says only south-west of the larger Roman camp, which this also is (Morgan, 6 Dec 2026, after the audit of C-9).")
F8 = (" Part of the foot and of the light troops must have come from the smaller camp too, since it held a third of the army; the whole Roman foot "
      "and its light troops are drawn from the larger camp to keep the playback simple.")
TIES = ("Lazenby (S226 p. 79) and Goldsworthy (S199 p. 206) say Aemilius Paullus left the ten thousand there; Lazenby thinks some men were probably "
        "left in the smaller camp too (Appian gives 5,000), and Livy 22.49.13 has 7,000 fugitives reach it. ")

PH_A_OLD = "Ten thousand foot stay in the larger camp with orders to fall on"
PH_A_NEW = "Ten thousand foot, left there by Aemilius Paullus, stay in the larger camp with orders to fall on"
EV_A_OLD = "Ten thousand foot stay in the larger camp to fall on"
EV_A_NEW = "Ten thousand foot, left there by Aemilius Paullus, stay in the larger camp to fall on"
PH3_TEXT = ("The light troops skirmish on even terms. By the river the Iberian and Celtic horse meet the Roman cavalry in a space too narrow to wheel: "
            "the men dismount and fight hand to hand, and most of the Romans are killed. Then the heavy infantry take the light troops' place.")
PH3_BASIS = ("Polybius 3.115.1-4; Livy 22.47.1-3; Lazenby p. 83 (the skirmishers gone by the time the Roman horse is beaten). Goldsworthy (p. 208) "
             "has the skirmishers pull back before the cavalry fight. The ten thousand Romans left in camp attack Hannibal's camp as the battle "
             "begins (3.117.10).")

BASIS = {
    'PW-CN29': ("Drawn for the playback. Which way the allied horse fled is not told: Polybius 3.116.6 has them flee as Hasdrubal comes up, and a few, "
                "Varro among them, reach Venusia (modern Venosa), about 45 km to the south-west (3.116.13; Livy 22.49.14); Lazenby p. 84 and "
                "Goldsworthy p. 212 tell the flight. C-9 (6 Dec 2026, CN4): drawn about 7 km south of the field, east and south of the hill of "
                "Cannae and clear of the Carthaginian line, so the retreat line points toward Venusia. The place is the playback's, not a source's, "
                "and lies about 5 km east of the straight line to the town."),
    'PW-CN30': ("Drawn for the playback. Hasdrubal left the pursuit of the allied horse to the Numidians, who killed most and unhorsed others "
                "(Polybius 3.116.7, 3.116.12; Lazenby p. 84; Goldsworthy p. 212). C-9 (6 Dec 2026, CN5): drawn behind the fugitives' line, about 5 km "
                "south of the field; no source gives the way or the place."),
}
END = {
    'PW-CN-RLT': dict(end_text=("Their skirmish done, the light troops go back into the mass of the foot, and Polybius says no more of them (3.115.4). "
                                "Lazenby (p. 83) and Goldsworthy (p. 208) have them withdraw through the gaps between the maniples; O'Connell (p. 157) "
                                "thinks they crowded the rear of the army, where Hasdrubal's charges later fell on them."),
                      end_sources='S196; S226; S199; S200',
                      end_approved='Morgan, 6 Dec 2026 (C-9, CN3: "(a) Merge into the foot")'),
    'PW-CN-ACAV': dict(end_text=("Seeing Hasdrubal's horse coming, the allied horse break and flee before the charge (Polybius 3.116.6). The Numidians "
                                 "pursue, kill most and unhorse others (3.116.12). Varro reaches Venusia, about 45 km to the south-west, with seventy "
                                 "horse (Polybius 3.116.13, 3.117.2; Livy 22.49.14); about three hundred of the allies reach other towns (3.117.2). "
                                 "Lazenby (p. 84) and Goldsworthy (p. 212) tell the flight. Which way they rode is not told: drawn round the hill of "
                                 "Cannae toward Venusia."),
                       end_sources='S196; S227; S226; S199'),
    'PW-CN-RGD': dict(end_approved='Morgan, 6 Dec 2026 (C-9: "Captured")'),
}
WHO = "C-9's audit (Opus), 6 Dec 2026, at Morgan's word"


def main():
    wb = openpyxl.load_workbook(W)

    def heads(ws): return {c.value: i + 1 for i, c in enumerate(ws[1]) if c.value}

    def find(ws, H, key, val):
        return next((r for r in range(2, ws.max_row + 1) if ws.cell(r, H[key]).value == val), None)

    def swap(ws, H, r, col, old, new):
        v = ws.cell(r, H[col]).value or ''
        if old in v: ws.cell(r, H[col]).value = v.replace(old, new)

    def add(ws, H, r, col, more):
        v = ws.cell(r, H[col]).value or ''
        if more.strip() not in v: ws.cell(r, H[col]).value = (v + ' ' + more.strip()).strip()

    ws = wb['Phases']; H = heads(ws)
    r = find(ws, H, 'phase_id', 'PH-PW-CN0A'); swap(ws, H, r, 'text', PH_A_OLD, PH_A_NEW)
    r = find(ws, H, 'phase_id', 'PH-PW-CN3'); ws.cell(r, H['text']).value = PH3_TEXT; ws.cell(r, H['basis']).value = PH3_BASIS
    ws = wb['Events']; H = heads(ws)
    r = find(ws, H, 'event_id', 'PWE-CN0A'); swap(ws, H, r, 'summary', EV_A_OLD, EV_A_NEW)
    print('F1, F2: phases CN0A, CN3; event CN0A')

    ws = wb['Positions']; H = heads(ws)
    for r in range(2, ws.max_row + 1):
        pid = ws.cell(r, H['pos_id']).value or ''
        if ws.cell(r, H['battle_id']).value == 'CANNAE':
            swap(ws, H, r, 'coordinate_basis', CAMP_OLD, CAMP_NEW)
        if pid in ('PW-CN37', 'PW-CN38', 'PW-CN39'):
            add(ws, H, r, 'coordinate_basis', F8)
        if pid in ('PW-CN05', 'PW-CN37', 'PW-CN38', 'PW-CN39', 'PW-CN40'):
            swap(ws, H, r, 'coordinate_basis', 'No trace of any is known.', TIES + 'No trace of any is known.')
        if pid in ('PW-CN41', 'PW-CN42', 'PW-CN43', 'PW-CN44', 'PW-CN45', 'PW-CN46', 'PW-CN18'):
            if pid != 'PW-CN18':
                swap(ws, H, r, 'source_pages', 'S199 p. 207', 'S199 pp. 203, 207')
            ws.cell(r, H['lat']).value, ws.cell(r, H['lon']).value = NEW
            add(ws, H, r, 'reviewer_notes', WHO + ': Hannibal\'s camp moved about 3 km west, to San Ferdinando di Puglia (Goldsworthy p. 203).')
        if pid in BASIS:
            ws.cell(r, H['coordinate_basis']).value = BASIS[pid]
            ws.cell(r, H['source_ids']).value = 'S196; S227; S226; S199'
            add(ws, H, r, 'reviewer_notes', WHO + ': basis rewritten for a place off the field; S199 added.')
        if pid == 'PW-CN14':
            ws.cell(r, H['source_ids']).value = 'S196; S227; S226; S200'
            add(ws, H, r, 'source_pages', "S200 p. 157")
        if pid in ('T2c2-HA-22', 'T2c2-HA-24', 'T2c2-HA-25', 'T2e-HA-01'):
            if (round(float(ws.cell(r, H['lat']).value), 4), round(float(ws.cell(r, H['lon']).value), 4)) in (OLD, NEW):
                ws.cell(r, H['lat']).value, ws.cell(r, H['lon']).value = NEW
                add(ws, H, r, 'reviewer_notes', WHO + ": moved with the battle playback's label of Hannibal's camp, to San Ferdinando di Puglia (Goldsworthy p. 203).")
    print('F4, F5, F7, F8; Hannibal\'s camp on CN18, CN41 to 46, T2c2-HA-22, 24, 25, T2e-HA-01')

    ws = wb['Routes']; H = heads(ws)
    WP = 'waypoints (lat, lon; ...)'
    for r in range(2, ws.max_row + 1):
        rid = ws.cell(r, H['route_id']).value or ''
        if rid in ('RPW-T2c2-HA-22', 'RPW-T2c2-HA-23', 'RPW-T2c2-HA-24', 'RPW-T2e-HA-02'):
            swap(ws, H, r, WP, OLD_S, NEW_S)
            add(ws, H, r, 'notes', WHO + ": the end at Hannibal's camp moved to San Ferdinando di Puglia with the battle's label.")
        if rid in ('RPW-CN5', 'RPW-CN6', 'RPW-CN7', 'RPW-CN8'):
            ws.cell(r, H[WP]).value = '%.4f, %.4f; 41.3036, 16.1180' % PRE_LOW
        if rid in ('RPW-CN9', 'RPW-CN10'):
            ws.cell(r, H[WP]).value = '%.4f, %.4f; 41.2950, 16.1043' % PRE_UP
    print('Routes: the four orientation route ends; RPW-CN5 to 10 a waypoint before each ford')

    ws = wb['Labels']; H = heads(ws)
    for r in range(2, ws.max_row + 1):
        if ws.cell(r, H['playback_id']).value == PB and ws.cell(r, H['text']).value == "Hannibal's camp (possible site)":
            ws.cell(r, H['lat']).value, ws.cell(r, H['lon']).value = NEW
    print('Labels: Hannibal\'s camp')

    ws = wb['Tracks']; H = heads(ws)
    for tid, vals in END.items():
        r = next(x for x in range(2, ws.max_row + 1) if ws.cell(x, H['playback_id']).value == PB and ws.cell(x, H['track_id']).value == tid)
        for k, v in vals.items(): ws.cell(r, H[k]).value = v
    print('F3, F6, F9: tracks RLT, ACAV, RGD')

    ws = wb['Clashes']; H = heads(ws)   # 2c-2's marker for the battle ahead: its circle takes in the camps (P-5), so it widens with the moved camp
    r = find(ws, H, 'clash_id', 'B5-2c2'); ws.cell(r, H['coord_precision_m']).value = 8000
    add(ws, H, r, 'notes', WHO + ": the circle widened from 5 to 8 km, so that it still takes in Hannibal's camp, moved to San Ferdinando di Puglia (6.8 km from the point).")
    print('Clashes: B5-2c2 circle 8 km')

    ws = wb['Playback settings']; H = heads(ws)   # the 1 km view centred a little west, so the moved camp stands clear of the map's edge
    for r in range(2, ws.max_row + 1):
        if ws.cell(r, H['playback_id']).value == PB and ws.cell(r, H['setting']).value == 'camera.keyframes.2.centre':
            ws.cell(r, H['value']).value = '41.303, 16.118'
    wb.save(W)


if __name__ == '__main__':
    main()
