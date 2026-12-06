"""C-6 of the Chapter 2 map review (claude/punic-wars-map-review-ch2-prompts.md): `pw2-to-trasimene` (2c-1), TT1 to TT7.
Safe to run any number of times: rows are found by id; cells are set to the same values each time.

  python3 pipeline/punic_c6_to_trasimene_2026_12_06.py
  ITINERE=<itinere_roads.geojson> python3 pipeline/route_infer.py --routes RPW-T2c1-FL-03,RPW-T2c1-FL-04,RPW-T2c1-HA-08 --write
  python3 tools/export_battles.py && python3 tools/build.py

TT4, reported to Morgan before anything changed (6 Dec 2026). Read first, on Morgan's Mac (printed pages) and in the Greek and Latin (Perseus):
  Polybius 3.82.1 (Hannibal leaves Faesulae and goes a little past the Roman camp), 3.82.7 (Flaminius breaks camp and follows), 3.82.9 (Hannibal
    with Cortona on his left and the lake on his right), 3.82.10 (he sees Flaminius drawing near), 3.83.6 (Flaminius follows close behind),
    3.83.7 (he camps by the lake very late the evening before). No distance.
  Livy 22.3.6 (Hannibal leaves the Roman camp on his left), 22.3.7-14 (Flaminius marches out of Arretium), 22.4.1 (the land between Cortona and
    the lake laid waste), 22.4.4 (Flaminius reaches the lake at sunset the day before); Penguin pp. 96-98. No distance.
  Goldsworthy pp. 185-187: Flaminius marched out of Arretium in pursuit; the Romans "no more than a day's march" behind as Hannibal passed
    Cortona; on 20 June both camped, the Romans by the shore late in the day.
  Lazenby pp. 62, 64: Hannibal marched past Flaminius at Arretium; Flaminius probably camped between Monte Gualandro and the Sanguineto. No distance.
The readings agree (no choice under D-08). T2c1-FL-03 had Hannibal's own point and the day after it (19 June), so the two were drawn side by
side (TT4). It now stands on the day Hannibal is below Cortona (18 June), about 10 km behind him on the way from Arretium, in the Val di Chiana
below modern Castiglion Fiorentino, on the line the relief path takes (Itiner-e draws no road from Arretium to Cortona): inferred, low.
Its two routes (from Arretium, and on to the camp by the lake) are redrawn by the route method (SR-56).

Part B: the camera plan (TT3): 100 km over the Apennines and Etruria from the opening; 50 km from Faesulae (Hannibal's rest, 30 May), following
him past Arretium; 20 km from 14 June (Hannibal past Arretium, Flaminius setting out) as the two armies close on the lake, both in view.
TT2: RPW-T2c1-HA-08, Hannibal's march along the shore to his camp, ran 14 km over the region map's lake (Natural Earth 1:10m): the route
method now treats the drawn lakes as a barrier (pipeline/route_infer.py, C-6) and HA-08 is redrawn along the north shore by it.
TT1, TT5 (C-3's SR-63), TT6 (SR-64) and TT7 (SR-60) are already built and were checked on the page: no data needed. At the end the ring (SR-39)
set Hannibal west of the lake and Flaminius east; app/player.js now gives each force the place nearest its own side (Morgan: "Every war").
No rating raised. Only `pw2-to-trasimene` changes.
"""
import os, openpyxl
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W = os.path.join(ROOT, 'data', 'WarMapper battle data', 'Punic Wars.xlsx')
PB = 'pw2-to-trasimene'
WHY = "Morgan's map review of Chapter 2 (TT1 to TT7); C-6 (6 Dec 2026)"
NOTE = ('C-6 (6 Dec 2026, TT4): moved off Hannibal\'s point (it had his place below Cortona and the day after him, so the two marched side by '
        'side) and dated the day Hannibal is below Cortona. Read on the page: Polybius 3.82.7, 3.83.6-7; Livy 22.3.7-14, 22.4.4 (Penguin pp. 97-98); '
        'Goldsworthy pp. 185-186; Lazenby pp. 62, 64. Written by Claude (Opus 5.5).')

FL03 = {
    'start_earliest': '-0216-06-18', 'start_latest': '-0216-06-18', 'end_earliest': '-0216-06-18', 'end_latest': '-0216-06-18',
    'activity': 'Follows Hannibal from Arretium, close behind (Polybius 3.82.7, 3.83.6)',
    'place_description': 'On the way from Arretium to Cortona, in the Val di Chiana below modern Castiglion Fiorentino',
    'lat': 43.335, 'lon': 11.915, 'coord_source': 'estimate', 'coord_precision_m': 8000,
    'coordinate_basis': ('No source gives a place or a distance for Flaminius as Hannibal passed Cortona. Polybius has him break camp at Arretium '
                         'once Hannibal had gone past it (3.82.1, 3.82.7) and follow close behind (3.83.6); Livy has him march out of Arretium '
                         '(22.3.7-14); Goldsworthy (p. 186) has the Romans no more than a day\'s march behind as Hannibal passed Cortona. '
                         'Drawn on the day Hannibal is below Cortona (T2c1-HA-07), about 10 km behind him on the way from Arretium, on the '
                         'floor of the Val di Chiana below modern Castiglion Fiorentino, where the relief path from Arretium runs (Itiner-e '
                         'draws no road from Arretium to Cortona). Both armies reach the lake on the evening of 20 June (Polybius 3.83.7; Livy '
                         '22.4.4; Goldsworthy p. 187).'),
    'coordinate_confidence': 'low', 'source_ids': 'S196; S227; S202; S199; S226',
    'source_wording': ('Polybius 3.82.7: with these words he broke up the camp and advanced with his army. 3.83.6: Flaminius was following close '
                       'on his steps, impatient to overtake him. Livy 22.3.14: the column began to move. Goldsworthy p. 186: the Romans were '
                       'no more than a day\'s march behind.'),
    'position_method': 'inferred', 'overall_confidence': 'low',
    'source_pages': 'S196 3.82.1, 3.82.7, 3.83.6-7; S227 22.3.6-14, 22.4.4; S202 pp. 96-98; S199 pp. 185-187; S226 pp. 62, 64',
    'cross_checked_by': 'S199 p. 186',
    'callout': 'Flaminius: Breaks camp at Arretium and follows close behind Hannibal, no more than a day\'s march back (Polybius 3.83.6; Goldsworthy p. 186).',
    'notes': 'Tied to PWE-66.',
}

KF = [  # at, centre, scale_km, ease_seconds, what
    ('-0216-03-01', '43.95, 11.10', 100, 3,
     'TT3: the page opens over the Apennines and Etruria at 100 km: Hannibal in the Po valley, Flaminius at Ariminum and Arretium, the lake'),
    ('-0216-05-30', '43.55, 11.60', 50, 6,
     'TT3: from Faesulae (Hannibal\'s rest, T2c1-HA-05) the camera follows him at 50 km: Faesulae, Arretium and the lake in view'),
    ('-0216-06-14', '43.27, 12.03', 20, 4,
     'TT3: from 14 June (Hannibal past the Roman camp at Arretium, T2c1-HA-06; Flaminius sets out) at 20 km as the two armies close on the '
     'lake, both in view (Morgan: "from about 18 June"; tied to the row, not the month)'),
]


def main():
    wb = openpyxl.load_workbook(W)

    def heads(ws): return {c.value: i + 1 for i, c in enumerate(ws[1]) if c.value}

    ws = wb['Positions']; H = heads(ws)
    r = next(x for x in range(2, ws.max_row + 1) if ws.cell(x, H['pos_id']).value == 'T2c1-FL-03')
    for k, v in FL03.items(): ws.cell(r, H[k]).value = v
    rn = ws.cell(r, H['reviewer_notes']).value or ''
    if 'C-6 (6 Dec 2026' not in rn: ws.cell(r, H['reviewer_notes']).value = (rn + ' ' + NOTE).strip()
    print('Positions: T2c1-FL-03')

    # Routes: the ends only; route_infer.py draws them (SR-56). It takes a route's ends from its drawn line, so a line whose end is not at
    # FL-03's new point is set back to its two ends (a second run finds them matching and changes nothing).
    ws = wb['Routes']; H = heads(ws); WP = 'waypoints (lat, lon; ...)'
    pt = '%.5f, %.5f'
    ends = {'RPW-T2c1-FL-03': ((43.47127, 11.86305), (FL03['lat'], FL03['lon'])),
            'RPW-T2c1-FL-04': ((FL03['lat'], FL03['lon']), (43.194, 12.061))}
    for rid, (a, b) in ends.items():
        r = next(x for x in range(2, ws.max_row + 1) if ws.cell(x, H['route_id']).value == rid)
        wp = [tuple(float(v) for v in q.split(',')) for q in (ws.cell(r, H[WP]).value or '').split(';') if q.strip()]
        if not wp or abs(wp[0][0] - a[0]) > 1e-4 or abs(wp[0][1] - a[1]) > 1e-4 or abs(wp[-1][0] - b[0]) > 1e-4 or abs(wp[-1][1] - b[1]) > 1e-4:
            ws.cell(r, H[WP]).value = '; '.join([pt % a, pt % b])
            print('Routes: %s set to its new ends (route_infer.py draws it)' % rid)

    ws = wb['Playback settings']; H = heads(ws)

    def put(key, val, what=None, why=None):
        r = next((x for x in range(2, ws.max_row + 1) if ws.cell(x, H['playback_id']).value == PB and ws.cell(x, H['setting']).value == key), None)
        if r is None:
            r = max(x for x in range(2, ws.max_row + 1) if ws.cell(x, H['playback_id']).value == PB) + 1; ws.insert_rows(r)
            ws.cell(r, H['playback_id'], PB); ws.cell(r, H['setting'], key)
        ws.cell(r, H['value'], val)
        if what: ws.cell(r, H['what it does'], what)
        if why: ws.cell(r, H['why'], why)
    for i, (at, c, km, ease, what) in enumerate(KF, 1):
        put('camera.keyframes.%d.at' % i, at, what, WHY)
        put('camera.keyframes.%d.centre' % i, c)
        put('camera.keyframes.%d.scale_km' % i, km)
        put('camera.keyframes.%d.ease_seconds' % i, ease)
    print('Playback settings: %d keyframes' % len(KF))
    wb.save(W)


if __name__ == '__main__':
    main()
