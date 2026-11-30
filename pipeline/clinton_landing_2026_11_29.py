"""29 Nov 2026, Morgan: "show a ship icon arriving and an info box of his landing 11-12 Feb"; "He arrived from New York I think (confirm).
So show the smooth movement of the naval icon coming from the north".

Clinton's army (SC-M2-CR) comes by sea: the fleet sailed from New York on 26 Dec 1779 (S148 p. 119) and anchored off Tybee (S97 p. 4;
S131 pp. 430-431), then went up the coast to the North Edisto and landed at Simmons Point, 11-12 Feb (S160 pp. 25, 177-181).
- SC-M2-CR-00: a new waypoint at sea north-east of the map, where the fleet is drawn coming in from New York (inferred, low: not a recorded
  position, only where the map shows the voyage arriving).
- Routes RT-SCM2-1 (the approach to Tybee) and RT-SCM2-2 (Tybee to Simmons Island), kind "voyage", offshore: the force is drawn as a ship on
  them and while it waits aboard at Tybee, then as an army once landed. Inferred, low.
- Callouts at Tybee and at the landing. Safe to run again.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import openpyxl
FOLDER = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'data', 'WarMapper battle data')
P = os.path.join(FOLDER, 'Revolutionary War.xlsx'); wb = openpyxl.load_workbook(P)
def cols(ws): return {ws.cell(1, c).value: c for c in range(1, ws.max_column + 1) if ws.cell(1, c).value}
def find(ws, col, v):
    C = cols(ws); return [r for r in range(2, ws.max_row + 1) if ws.cell(r, C[col]).value == v]

ws = wb['Positions']; C = cols(ws)
src = find(ws, 'pos_id', 'SC-M2-CR-01')[0]
r = (find(ws, 'pos_id', 'SC-M2-CR-00') or [None])[0]
if r is None:
    ws.insert_rows(src); r = src; src += 1   # just before Tybee, so the rows read in order
    for c in range(1, ws.max_column + 1):
        v = ws.cell(src, c).value
        if isinstance(v, str) and v.startswith('='): v = v.replace(str(src), str(r))
        ws.cell(r, c).value = v
    # the rows below moved down one: their own-row formulas follow (openpyxl does not rewrite them)
    for rr in range(src, ws.max_row + 1):
        for c in range(1, ws.max_column + 1):
            v = ws.cell(rr, c).value
            if isinstance(v, str) and v.startswith('=') and ('$A:$A,0))' in v or 'HYPERLINK' in v):
                import re
                ws.cell(rr, c).value = re.sub(r'([A-Z])%d\b' % (rr - 1), lambda m: m.group(1) + str(rr), v)
NEW = {'pos_id': 'SC-M2-CR-00', 'start_earliest': '1780-01-27', 'start_latest': '1780-01-27', 'end_earliest': '1780-01-27', 'end_latest': '1780-01-27',
       'place_description': 'New York (the fleet at sea)', 'lat': 34.3, 'lon': -77.2, 'coord_source': 'S148', 'coord_precision_m': 100000,
       'coordinate_basis': 'Not a recorded position: where the map shows the fleet coming in from New York, offshore to the north-east',
       'coordinate_confidence': 'low', 'source_ids': 'S148; S97', 'position_method': 'inferred', 'overall_confidence': 'low',
       'source_pages': 'S148 p. 119 (sailed from New York 26 Dec 1779); S97 p. 4',
       'notes': 'The voyage from New York (Morgan, 29 Nov 2026). The fleet was at sea from 26 Dec; the date here is only when the map shows it coming in.',
       'review_status': 'Needs review', 'callout': None}
for k, v in NEW.items(): ws.cell(r, C[k]).value = v
for pid, co in {'SC-M2-CR-01': "Clinton's fleet from New York, which sailed on 26 Dec 1779, anchors off Tybee at the mouth of the Savannah.",
                'SC-M2-CR-02': "Clinton's army lands at Simmons Point on Simmons Island: the light infantry on the afternoon of 11 Feb, the rest on the 12th."}.items():
    ws.cell(find(ws, 'pos_id', pid)[0], C['callout']).value = co
rr = find(ws, 'pos_id', 'SC-M2-CR-01')[0]
ws.cell(rr, C['notes']).value = 'Waits aboard off Tybee; drawn as a ship until the landing (Morgan, 29 Nov 2026).'

rs = wb['Routes']; RC = cols(rs)
ROUTES = [('RT-SCM2-1', '1780-01-27', '1780-01-31', 'SC-M2-CR-00', 'SC-M2-CR-01', '34.3, -77.2; 33.7, -78.0; 33.0, -79.0; 32.45, -79.9; 32.1, -80.55; 32.00667, -80.84944'),
          ('RT-SCM2-2', '1780-02-10', '1780-02-11', 'SC-M2-CR-01', 'SC-M2-CR-02', '32.00667, -80.84944; 32.08, -80.7; 32.25, -80.5; 32.42, -80.3; 32.52, -80.17; 32.58222, -80.16333')]
for rid, a, b, f, t, w in ROUTES:
    row = (find(rs, 'route_id', rid) or [rs.max_row + 1])[0]
    for k, v in {'route_id': rid, 'campaign_id': 'ARW-SC', 'unit_id': 'SC-M2-CR', 'kind': 'voyage', 'start': a, 'end': b, 'from_pos_id': f, 'to_pos_id': t,
                 'waypoints (lat, lon; ...)': w, 'source_ids': 'S148; S97; S160', 'confidence': 'low', 'playback': 'yes',
                 'notes': 'By sea, offshore; the course is not recorded (inferred, low). Morgan, 29 Nov 2026.'}.items():
        rs.cell(row, RC[k]).value = v
wb.save(P); print('saved')

# the track lists its rows: put the voyage's first row in front
wb = openpyxl.load_workbook(P); ts = wb['Tracks']; TC = cols(ts)
r = find(ts, 'track_id', 'SC-M2-CR')[0]; v = ts.cell(r, TC['rows']).value
if 'SC-M2-CR-00' not in v: ts.cell(r, TC['rows']).value = 'SC-M2-CR-00; ' + v
wb.save(P); print('track rows:', ts.cell(r, TC['rows']).value)
