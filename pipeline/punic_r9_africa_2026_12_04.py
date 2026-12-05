"""R-9 of Morgan's map review of 4 Dec 2026: `pw1-africa` (section 1e), items A1 to A4. Safe to run any number of times: every row is found by
its id and written with the same values; nothing is added twice.

    python3 pipeline/punic_r9_africa_2026_12_04.py

A1 (naval rows on land). Nothing to change: R-1 (SR-53) gave every fleet row on this page a berth in open water, and `naval.strict` has been on
for the page since; `python3 tools/export_battles.py --check` names no naval row of 1e.

A2 (Regulus's army aboard the fleet, then landed). Four new rows for Regulus's army (PW-T1e-RR) put it on the ships from the opening day to Aspis,
where it lands on 10 Aug (the fleet's own date there). Where a source says it was aboard:
  - Polybius 1.26.5 (R-7 cites it): the best of the army went aboard the four squadrons at Ecnomus, so it is aboard when this page opens;
  - Polybius 1.29.1-3: after the battle the Romans put out for Libya, make land under the Hermaeum, gather the whole fleet and coast on to Aspis,
    "made the landing there" (ποιησάμενοι τὴν ἀπόβασιν, the Greek) and beach the ships behind a ditch and stockade;
  - Zonaras 8.12 (S216), as T1e-RF-16 already has it: the fleet sets out from Messana (inferred for the army too; Polybius names no port).
The army's rows stand where the fleet's do: Ecnomus, then the open water off Messana, off the Hermaeum and off Aspis. They are inferred and low:
no source gives the army's own position at sea, and the places off the ports are the berths the exporter works out for the fleet (about 8 km
offshore, SR-53), copied here so the two symbols sail together. The landing row (T1e-RR-08) is at Aspis on the day of the fleet's row there; the
existing row T1e-RR-01 (1 Sep, "Left at Aspis") follows it unchanged. Polybius 1.29.9 (the army left in Africa: 40 ships, 15,000 foot, 500
horse) is not drawn: the page keeps the whole fleet sailing home.
  Positions   T1e-RR-05 to T1e-RR-08 (new); callouts on RR-05 to RR-08 (SR-33: every move named).
  Routes      RPW-T1e-RR-06, -07, -08 (new; the fleet's own routes, ending at the army's berth).
  Tracks      T1e-RR rows: RR-05; RR-06; RR-07; RR-08; RR-01; RR-02; RR-03; RR-04.
  Events      PWP-10 (Aspis taken) gains T1e-RR-08.
  Assignments A360 (the army): valid_from -0255-07-01 (it is on the map from the opening day now).

A3, A4 (the camera). Playback settings of pw1-africa: camera.keyframes.1-4.
  1  at the opening, 100 km: the south coast of Sicily, Cape Bon and Carthage.
  2  from 12 Jul, 50 km, slowly (A4): the fleet puts out from Messana for Africa; Sicily's south coast, Messana and the Gulf of Tunis stay in view.
  3  from 1 Sep, back to 100 km, panned north (A3): the fleet sails for Rome and winters there; Carthage, Tunis and Sicily stay in view with it.
  4  back south when the fleet returns (255 BCE), 100 km.
No rating changes; four new position ids and three new route ids (RR-05 to RR-08; RPW-T1e-RR-06 to -08).

Then: python3 tools/export_battles.py; python3 tools/build.py; python3 tools/export_battles.py --check; python3 tools/consistency_check.py."""
import os
import openpyxl

D = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'data', 'WarMapper battle data')
W = os.path.join(D, 'Punic Wars.xlsx')
NOTE = "R-9 (4 Dec 2026, Sonnet): Morgan's map review A2."
PB = 'pw1-africa'
TB = ("The playback's ordering inside the year the sources give; never printed as a day (date_precision year).")
SRC = 'S196; S216; S214'
BERTH = ("Drawn with the fleet, at the open-water berth the exporter works out for the fleet's row (about 8 km offshore: SR-53), so the two "
         'symbols sail together. No source gives the army\'s place at sea. ')

# (pos_id, date, lat, lon, activity, place, basis, pages, callout, kind of route to it, source of its waypoints)
ROWS = [
    ('T1e-RR-05', '-0255-07-01', 37.045, 13.86, 'Aboard the fleet off Ecnomus',
     'Ecnomus (at sea off southern Sicily (off Licata, or off Eraclea Minoa))',
     "Where the fleet's own row opens the page (T1e-RF-01): the army that fought aboard the four squadrons is still on the ships "
     '(Polybius 1.26.5, 1.29.1-3).',
     'S196 1.26.5, 1.29.1-3',
     'The army that fought aboard the fleet stays on the ships for the voyage to Africa (Polybius 1.26.5, 1.29.1-3).',
     None),
    ('T1e-RR-06', '-0255-07-12', 38.17424, 15.59554, 'Aboard the fleet, out of Messana for Africa',
     'Open water off Messana (modern Messina)',
     BERTH + "Zonaras 8.12 has the fleet set out from Messana (T1e-RF-16: inferred; Lazenby p. 97 thinks it possible, S214); Polybius 1.29.1 "
             'names no port.',
     'S216 8.12; S214 p. 97; S196 1.29.1',
     'The fleet refits and puts out for Africa, the army aboard (Polybius 1.29.1; Zonaras 8.12 has it set out from Messana).',
     'RPW-T1e-RF-16'),
    ('T1e-RR-07', '-0255-07-25', 37.1483, 11.08246, 'Aboard the fleet, off the Hermaeum',
     'Open water off the Hermaeum (modern Cape Bon)',
     BERTH + 'Polybius 1.29.2: the leading ships make land under the Hermaeum and wait there for the rest.',
     'S196 1.29.1-3; S214 p. 98',
     'The leading ships make land under the Hermaeum and wait there for the rest; the army is still aboard (Polybius 1.29.2).',
     'RPW-T1e-RF-02'),
    ('T1e-RR-08', '-0255-08-10', 36.83851, 11.11579, 'Lands at Aspis',
     'Clupea (modern Kelibia)',
     'Names index PN-ASPIS (Kelibia; Pleiades representative point (S186)). Polybius 1.29.3: at Aspis the Romans made the landing, beached '
     'the ships behind a ditch and stockade, and began the siege (the same day as the fleet\'s row, T1e-RF-03).',
     'S196 1.29.1-3; S214 p. 98',
     'The army lands at Aspis, the ships are beached behind a ditch and stockade, and the siege begins (Polybius 1.29.3).',
     'RPW-T1e-RF-03'),
]
# routes: id -> (from, to, copy the waypoints of, first point, last point or None to keep)
ROUTES = {
    'RPW-T1e-RR-06': ('T1e-RR-05', 'T1e-RR-06', 'RPW-T1e-RF-16', None, '38.17424, 15.59554'),
    'RPW-T1e-RR-07': ('T1e-RR-06', 'T1e-RR-07', 'RPW-T1e-RF-02', '38.17424, 15.59554', '37.14830, 11.08246'),
    'RPW-T1e-RR-08': ('T1e-RR-07', 'T1e-RR-08', 'RPW-T1e-RF-03', '37.14830, 11.08246', None),
}
TRACK_ROWS = 'T1e-RR-05; T1e-RR-06; T1e-RR-07; T1e-RR-08; T1e-RR-01; T1e-RR-02; T1e-RR-03; T1e-RR-04'
SETTINGS = [
    ('camera.keyframes.1.at', '-0255-07-01', 'The page opens here: no glide from the Mediterranean (R-3, SR-54)'),
    ('camera.keyframes.1.centre', '37.6, 12.7', 'The south coast of Sicily, Cape Bon and Carthage: the fleet at Ecnomus and the two shores it will cross between'),
    ('camera.keyframes.1.scale_km', 100, 'The bar reads 100 km at 1440 by 900 (the scale the page has always been read at)'),
    ('camera.keyframes.1.ease_seconds', 3, None),
    ('camera.keyframes.2.at', '-0255-07-12', 'When the fleet puts out from Messana for Africa the camera closes in, slowly (R-9, A4)'),
    ('camera.keyframes.2.centre', '37.2, 12.3', 'Keeps Messana, the south coast of Sicily, Cape Bon, Aspis and Carthage in the picture'),
    ('camera.keyframes.2.scale_km', 50, 'The bar reads 50 km: one step in from 100 km, no closer, so Sicily stays in view (A4)'),
    ('camera.keyframes.2.ease_seconds', 10, 'Slowly, over the crossing'),
    ('camera.keyframes.3.at', '-0255-09-01', 'The consul takes the fleet home to Rome (Polybius 1.29.9-10): the camera goes north with it (A3)'),
    ('camera.keyframes.3.centre', '39.2, 12.1', 'Rome and the Tiber at the north edge, Carthage, Tunis and the south coast of Sicily still in view'),
    ('camera.keyframes.3.scale_km', 100, 'Back out to 100 km; no wider: Rome, Carthage and Sicily fit, and Regulus\'s war at Adys and Tunis with them'),
    ('camera.keyframes.3.ease_seconds', 10, 'Slowly, over the voyage north'),
    ('camera.keyframes.4.at', '-0254-05-15', 'The fleet sails south again from Rome in the spring of 255 BCE (no day is in the sources)'),
    ('camera.keyframes.4.centre', '37.3, 12.7', 'The south coast of Sicily and the Gulf of Tunis, where the page stays to the end'),
    ('camera.keyframes.4.scale_km', 100, None),
    ('camera.keyframes.4.ease_seconds', 8, 'Slowly, as the fleet comes down'),
]


def main():
    wb = openpyxl.load_workbook(W)
    def heads(ws):
        return {c.value: i + 1 for i, c in enumerate(ws[1]) if c.value}
    def find(ws, H, cond):
        return next((r for r in range(2, ws.max_row + 1) if cond(lambda k: ws.cell(r, H[k]).value)), None)

    ws = wb['Positions']; H = heads(ws)
    for pid, date, lat, lon, act, place, basis, pages, callout, _route in ROWS:
        r = find(ws, H, lambda g: g('pos_id') == pid) or ws.max_row + 1
        vals = {
            'pos_id': pid, 'campaign_id': 'PUN1-E', 'unit_id': 'PW-T1e-RR',
            'unit_name': '=INDEX(Units!$B:$B,MATCH(D%d,Units!$A:$A,0))' % r, 'side': '=INDEX(Units!$D:$D,MATCH(D%d,Units!$A:$A,0))' % r,
            'start_earliest': date, 'start_latest': date, 'end_earliest': date, 'end_latest': date, 'time_basis': TB,
            'activity': act, 'place_description': place, 'geometry': 'point', 'lat': lat, 'lon': lon,
            'coord_source': 'estimate', 'coord_precision_m': 10000 if pid != 'T1e-RR-08' else 1000, 'coordinate_basis': basis,
            'coordinate_confidence': 'low', 'source_ids': SRC if pid != 'T1e-RR-05' else SRC + '; S201',
            'position_method': 'inferred', 'overall_confidence': 'low',
            'notes': "Regulus's army aboard the fleet (R-9): inferred, low. The ratings are not raised: no source places the army itself at these points.",
            'review_status': "Proposed by Sonnet (R-9), 4 Dec 2026, for Morgan's map review item A2", 'reviewer_notes': NOTE,
            'map_link': '=IF(O%d="","",HYPERLINK("https://www.openstreetmap.org/?mlat="&O%d&"&mlon="&P%d&"#map=9/"&O%d&"/"&P%d,"Open map"))' % ((r,) * 5),
            'source_pages': pages, 'date_precision': 'year', 'callout': callout,
        }
        if pid == 'T1e-RR-08': vals['coord_source'] = 'modern_map'; vals['coord_precision_m'] = 1000; vals['coordinate_confidence'] = 'low'
        for k, v in vals.items():
            if k in H: ws.cell(r, H[k], v)
    print('Positions: T1e-RR-05 to T1e-RR-08 (new, inferred, low)')

    ws = wb['Routes']; H = heads(ws)
    def wps(rid):
        r = find(ws, H, lambda g: g('route_id') == rid); assert r, rid
        return [p.strip() for p in str(ws.cell(r, H['waypoints (lat, lon; ...)']).value).split(';') if p.strip()]
    for rid, (fr, to, copy, first, last) in ROUTES.items():
        P = wps(copy)
        if first: P[0] = first
        if last: P[-1] = last
        r = find(ws, H, lambda g: g('route_id') == rid) or ws.max_row + 1
        kind = 'strait' if copy == 'RPW-T1e-RF-02' else 'sea'
        vals = {'route_id': rid, 'campaign_id': 'PUN1-E', 'unit_id': 'PW-T1e-RR', 'kind': kind, 'from_pos_id': fr, 'to_pos_id': to,
                'waypoints (lat, lon; ...)': '; '.join(P), 'source_ids': SRC, 'confidence': 'low',
                'source_wording': 'Polybius 1.29.1-3: the Romans put out for Libya, make land under the Hermaeum, gather the whole fleet and coast on to Aspis.',
                'notes': ("Aboard: the army sails with the fleet, on the fleet's own route (%s), from the open water off the port it starts from to the one "
                          "it ends at. Not from a source: it only keeps the voyage off the land. " % copy) + NOTE,
                'playback': 'yes', 'route_method': 'keep',
                'route_basis': "the fleet's own route (%s): the army is aboard, and sails with it; no source gives the course" % copy}
        for k, v in vals.items():
            if k in H: ws.cell(r, H[k], v)
    print('Routes: RPW-T1e-RR-06, -07, -08')

    ws = wb['Tracks']; H = heads(ws)
    r = find(ws, H, lambda g: g('playback_id') == PB and g('track_id') == 'T1e-RR'); assert r
    ws.cell(r, H['rows'], TRACK_ROWS)
    print('Tracks: T1e-RR rows')

    ws = wb['Events']; H = heads(ws)
    r = find(ws, H, lambda g: g('event_id') == 'PWP-10'); assert r
    ws.cell(r, H['pos_ids'], 'T1e-RF-03; T1e-RR-08')
    print('Events: PWP-10 pos_ids')

    ws = wb['Assignments']; H = heads(ws)
    r = find(ws, H, lambda g: g('assign_id') == 'A360'); assert r
    ws.cell(r, H['valid_from'], '-0255-07-01')
    n = ws.cell(r, H['notes']).value or ''
    if 'R-9' not in n: ws.cell(r, H['notes'], n + " R-9 (4 Dec 2026): from the opening day, aboard the fleet.")
    print('Assignments: A360 valid_from')

    ws = wb['Playback settings']; H = heads(ws)
    for key, val, what in SETTINGS:
        r = find(ws, H, lambda g: g('playback_id') == PB and g('setting') == key)
        if r is None:
            r = ws.max_row + 1; ws.cell(r, H['playback_id'], PB); ws.cell(r, H['setting'], key)
        ws.cell(r, H['value'], val)
        if what: ws.cell(r, H['what it does'], what)
    print('Playback settings (pw1-africa): the camera plan, 4 keyframes')
    wb.save(W)


if __name__ == '__main__':
    main()
