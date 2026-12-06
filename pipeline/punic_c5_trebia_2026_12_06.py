"""C-5 of the Chapter 2 map review (claude/punic-wars-map-review-ch2-prompts.md): `trebia`, TB1 to TB5 (TB6 was C-3's, SR-62).
Safe to run any number of times: rows are found by id; new rows are added once; cells are set to the same values each time.

  python3 pipeline/punic_c5_trebia_2026_12_06.py
  python3 tools/export_battles.py && python3 tools/build.py

Read first, on Morgan's Mac (printed pages): Polybius 3.71-74 (Paton); Livy 21.54-56 (Penguin pp. 80-83); Lazenby, Hannibal's War, pp. 54-57;
Goldsworthy, The Punic Wars, pp. 175-180.

TB5, reported to Morgan before anything changed (6 Dec 2026): no Carthaginian body crossed the river. Polybius 3.74.10: the Carthaginians pursued
as far as the river, could go no further for the storm and went back to their camp; Livy 21.56.7 (Penguin p. 83) the same; Lazenby p. 57: most
of the Romans were killed along the river by the elephants and the horse; Goldsworthy p. 179 is silent. So the cavalry of both wings (PW-TR57,
TR58) and the elephants (TR66, TR67) are drawn on the west bank, clear of the drawn river: inferred, low, as before.

TB2: the ten thousand to Placentia. RPW-TR1 (already on record) is marked a retreat (SR-55); the way is Lazenby's (p. 57: round behind the place
of Hannibal's left wing) and Goldsworthy's (p. 179: north, round the Punic army, over the Trebia opposite Placentia). PW-TR-RCEN `retreats`.
Goldsworthy's page was cited as 180 on TR68 and RPW-TR1: it is 179.

Morgan's answers (6 Dec 2026, after the readings):
  "Retreat to Placentia": the Roman horse of both wings (PW-TR-RCVR, RCVL) are driven off in phase 5 and go to Placentia (Polybius 3.74.8;
      Lazenby p. 57): two new rows at the town (PW-TR69, 70; stated, low, as TR68: Polybius names it) and two retreat routes (RPW-TR2, 3;
      no source gives the way). A first draft waited north of the field and went on in phase 7 with the ten thousand; its retreat boxes then
      came on with three others at the start of phase 7, one over another, so the move is one leg in phase 5.
  "Join the right-wing horse": the Numidians (PW-TR-NUM) merge into PW-TR-CCVR after the lure (Polybius 3.72.10, 3.73.7; Lazenby p. 57).
  "Say it in phase 7's text": the Carthaginian bodies stay where the pursuit stopped; phase 7's text says they went back to their camp.

Part B: the camera plan (TB1, TB3: 5 km on both camps, easing to 2 km as the Numidians cross and the lines form; out to 5 km with Placentia in
view from the end of phase 6) and a second label for the river beside the field (TB4), placed where no unit stands in any phase.
No rating raised. Only `trebia` changes.
"""
import json, os, openpyxl
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W = os.path.join(ROOT, 'data', 'WarMapper battle data', 'Punic Wars.xlsx')
PB = 'trebia'
WHO = 'Added by Claude (Opus 5.5) in C-5, 6 Dec 2026, at Morgan\'s word'
WHY = "Morgan's map review of Chapter 2 (TB1 to TB5); C-5 (6 Dec 2026)"
TB = ("No hour of the day is in any source read; Polybius gives only first light for the Numidians' ride (3.71.10). The row is placed by phase, "
      "in the order Polybius and Livy tell it (SR-45).")
BANK = ("Drawn for the playback on the west (left) bank of today's Trebbia, the bank Morgan adopted on 1 Dec 2026 (PWH-06), after Goldsworthy's map "
        "(S199 p. 174) and Lazenby (S226 p. 56), who says the exact place cannot be determined. No source gives a place on the ground: the order is "
        "Polybius's and Livy's, the place and the lengths are drawn.")
WEST = (" C-5 (6 Dec 2026, TB5): moved west, clear of the drawn river (its line and its 220 m bed) at the 5 km view: no source has any "
        "Carthaginian body cross. Polybius 3.74.10 and Livy 21.56.7 have the pursuit stop at the river; Lazenby p. 57.")

# TB5: the pursuers on the west bank (line rows: lat, lon, end lat, end lon)
MOVE = {
    'PW-TR57': (44.99050, 9.58600, 44.99770, 9.58600),   # was 44.98943 to 44.99664 at 9.59041: about 100 m from the river's line; 120 m north, clear of the Roman right's line (PW-TR60)
    'PW-TR58': (44.95200, 9.58750, 44.95921, 9.58750),   # was 44.95336 to 44.96057 at 9.59041: the river runs at 9.593 to 9.595 here; 140 m south, clear of the Roman left's line (PW-TR61)
    'PW-TR66': (44.98402, 9.58350, 44.98853, 9.58350),   # was 9.58470
    'PW-TR67': (44.96147, 9.58350, 44.96598, 9.58350),   # was 9.58470
}
PLACENTIA = (45.0526, 9.6977)   # PN-PLACENTIA, as TR68

CAV_SRC = ('Polybius 3.73.6-7: as the heavy infantry met, the Carthaginian horse charged on both wings and the Roman horse gave way. 3.74.8: of the '
           'rest, the few infantry who got away and most of the cavalry went off to join the ten thousand and got safely into Placentia with them. '
           'Livy 21.55.5-7.')
POS = [  # pos_id, unit, phase_from, phase_to, lat, lon, prec, source, method, conf, activity, place, basis, pages, callout
    ('PW-TR69', 'PW-TR-RCVR', 'PH-PW-TR5', 'PH-PW-TR7', PLACENTIA[0], PLACENTIA[1], 1000, 'named_place', 'stated', 'low',
     'At Placentia: most of the Roman horse got there, with the ten thousand', 'Placentia (modern Piacenza)',
     BANK + ' The town is the names index point of Placentia (PN-PLACENTIA), which Polybius names (3.74.8). Which way the horse of the right '
     'wing went is not told: drawn north down the west bank and then the ten thousand\'s way over the Trebia (RPW-TR1). It is drawn reaching '
     'the town in phase 5, as it is driven off; Polybius has the horse join the ten thousand, so it may have come in with them (C-5, Morgan '
     '6 Dec 2026).', 'S196 3.73.6-7, 3.74.8; S227 21.55.5-7; S226 p. 57', 'Most of the Roman horse get away to Placentia.'),
    ('PW-TR70', 'PW-TR-RCVL', 'PH-PW-TR5', 'PH-PW-TR7', PLACENTIA[0], PLACENTIA[1], 1000, 'named_place', 'stated', 'low',
     'At Placentia: most of the Roman horse got there, with the ten thousand', 'Placentia (modern Piacenza)',
     BANK + ' The town is the names index point of Placentia (PN-PLACENTIA), which Polybius names (3.74.8). Which way the horse of the left '
     'wing went is not told: drawn back over the river, where Livy has a few men get across to the camp (21.56.5), and down the east bank, '
     'on which the town lies. It is drawn reaching the town in phase 5, as it is driven off (C-5, Morgan 6 Dec 2026).',
     'S196 3.73.6-7, 3.74.8; S227 21.55.5-7, 21.56.5; S226 p. 57', None),
]

ROUTES = [  # route_id, unit, from, to, waypoints, method, basis, wording
    ('RPW-TR2', 'PW-TR-RCVR', 'PW-TR44', 'PW-TR69', '45.00600, 9.58300; 45.02910, 9.58470; 45.04984, 9.62914', '',
     'North down the west bank, away from the fight, then the ten thousand\'s way over the Trebia opposite the town (RPW-TR1: Lazenby p. 57, '
     'Goldsworthy p. 179); no ancient source gives the way the horse went.',
     'Polybius 3.73.7: the Roman horse gave way. 3.74.8: most of the cavalry joined the ten thousand and got safely into Placentia with them.'),
    ('RPW-TR3', 'PW-TR-RCVL', 'PW-TR45', 'PW-TR70', '44.95270, 9.59830; 44.95200, 9.60800; 44.97500, 9.60700; 45.01000, 9.61200; 45.03500, 9.64000', '',
     'Back over the river from where the wing gave way, then down the east bank of today\'s Trebbia to the town, which lies on that side; no '
     'source gives the way.',
     'Polybius 3.73.7: the Roman horse gave way. 3.74.8: most of the cavalry got safely into Placentia. Livy 21.56.5: a few got across the river.'),
]

ENDS = {  # track: end_state, end_into, end_text, end_sources, hide_after (None = leave)
    'PW-TR-RCEN': ('retreats', None,
        'Cut off from their camp by the river and the storm, and seeing both wings gone, the front ranks of the centre keep their order and march '
        'to Placentia (modern Piacenza), not fewer than ten thousand; most of the Roman horse and a few foot join them there (Polybius 3.74.3-8; '
        'Livy 21.56.2-3). No ancient writer gives the way: drawn round behind the place of Hannibal\'s left wing and over the Trebia opposite '
        'the town, as Lazenby (p. 57) and Goldsworthy (p. 179) reconstruct it.', 'S196; S227; S226; S199'),
    'PW-TR-RCVR': ('retreats', None,
        'Driven off by the Carthaginian horse, most of the Roman cavalry get away and reach Placentia with the ten thousand (Polybius 3.74.8; '
        'Lazenby p. 57). Which way the right wing rode is not told: drawn north down the west bank and over the Trebia where the ten thousand '
        'cross later, and reaching the town ahead of them.', 'S196; S226'),
    'PW-TR-RCVL': ('retreats', None,
        'Driven off by the Carthaginian horse, most of the Roman cavalry get away and reach Placentia with the ten thousand (Polybius 3.74.8; '
        'Lazenby p. 57). Which way the left wing rode is not told: drawn back over the river and down the east bank to the town.',
        'S196; S227; S226'),
    'PW-TR-NUM': ('merges', 'PW-TR-CCVR',
        'Their work as the lure done, the Numidians are called in and take their place in the battle; later they fall on the Roman flanks with '
        'the spearmen (Polybius 3.72.10, 3.73.7). Lazenby (p. 57) supposes them behind the heavier horse on each wing. Which wing, and how many '
        'on each, is not told: drawn joining the right-wing horse, the nearer.', 'S196; S226'),
}
ROWS_ADD = {'PW-TR-RCVR': ['PW-TR69'], 'PW-TR-RCVL': ['PW-TR70']}
EVENT_ADD = {'PWE-TR5': ['PW-TR69', 'PW-TR70']}

PH7 = ("Cut off from their camp by the river and the storm, the ten thousand close their ranks and march to Placentia (modern Piacenza), and most "
       "of the Roman horse get there with them. Most of the rest are killed on the river bank. The storm stops the pursuit at the river and "
       "Hannibal's army goes back to its camp; the cold kills all the elephants but one.")

# Part B
KF = [  # at, centre, scale_km, ease_seconds, what
    ('phase:1', '44.953, 9.580', 5, 3,
     'The page opens on the field with both camps in view, the armies not yet out (TB1; Morgan\'s opening for the land battles)'),
    ('phase:1+20', '44.962, 9.582', 2, 34,
     'As the Numidians cross, the camera eases in slowly, over phases 1 to 3, while the Romans come out, cross and form (TB1)'),
    ('phase:6+45', '44.975, 9.575; 45.0526, 9.6977', 5, 8,
     'From the end of phase 6 the camera eases out with Placentia in view, so the ten thousand and the horse are seen going there (TB2, TB3)'),
]
GROUPS = [{'side': 'ROM', 'below': 0.004, 'label': 'Roman army', 'echelon': 'army'},
          {'side': 'CAR', 'below': 0.004, 'label': "Hannibal's army", 'echelon': 'army'}]
LABEL = dict(playback_id=PB, text='Trebia', other_name='Trebbia', lat=45.0220, lon=9.6080, level=0, kind='water', show='recon',
             recon='trebia-218', place_id='PN-TREBIA')


def main():
    wb = openpyxl.load_workbook(W)

    def heads(ws): return {c.value: i + 1 for i, c in enumerate(ws[1]) if c.value}

    def find(ws, H, key, val):
        return next((r for r in range(2, ws.max_row + 1) if ws.cell(r, H[key]).value == val), None)

    def put_row(ws, H, r, vals):
        for k, v in vals.items():
            if k in H: ws.cell(r, H[k]).value = v

    # Positions: TB5, and Goldsworthy's page on TR68
    ws = wb['Positions']; H = heads(ws)
    for pid, (la, lo, la2, lo2) in MOVE.items():
        r = find(ws, H, 'pos_id', pid); assert r, pid
        put_row(ws, H, r, {'lat': la, 'lon': lo, 'line_end_lat': la2, 'line_end_lon': lo2})
        b = ws.cell(r, H['coordinate_basis']).value or ''
        if 'C-5 (6 Dec 2026, TB5)' not in b: ws.cell(r, H['coordinate_basis']).value = b + WEST
    r = find(ws, H, 'pos_id', 'PW-TR68')
    ws.cell(r, H['coordinate_basis']).value = ws.cell(r, H['coordinate_basis']).value.replace('Goldsworthy (p. 180)', 'Goldsworthy (p. 179)')
    for (pid, unit, p0, p1, lat, lon, prec, csrc, meth, conf, act, place, basis, pages, callout) in POS:
        r = find(ws, H, 'pos_id', pid) or ws.max_row + 1
        vals = {'pos_id': pid, 'campaign_id': 'PUN2', 'battle_id': 'TREBIA', 'unit_id': unit, 'time_basis': TB, 'activity': act,
                'place_description': place, 'geometry': 'point', 'lat': lat, 'lon': lon, 'coord_source': csrc, 'coord_precision_m': prec,
                'coordinate_basis': basis, 'coordinate_confidence': 'low', 'source_ids': 'S196; S227; S226', 'source_wording': CAV_SRC,
                'position_method': meth, 'overall_confidence': conf, 'review_status': 'Needs review',
                'reviewer_notes': WHO + ' (C-5: "Retreat to Placentia"); written from the pages read on the Mac.', 'source_pages': pages,
                'cross_checked_by': 'S226 p. 57', 'phase_from': p0, 'phase_to': p1, 'date_precision': 'month', 'callout': callout}
        vals['unit_name'] = '=INDEX(Units!$B:$B,MATCH(D%d,Units!$A:$A,0))' % r
        vals['side'] = '=INDEX(Units!$D:$D,MATCH(D%d,Units!$A:$A,0))' % r
        vals['map_link'] = '=IF(O%d="","",HYPERLINK("https://www.openstreetmap.org/?mlat="&O%d&"&mlon="&P%d&"#map=13/"&O%d&"/"&P%d,"Open map"))' % ((r,) * 5)
        put_row(ws, H, r, vals)
    print('Positions: 4 moved (TR57, TR58, TR66, TR67), 2 added (TR69, TR70), TR68 page')

    # Routes
    ws = wb['Routes']; H = heads(ws)
    r = find(ws, H, 'route_id', 'RPW-TR1'); assert r
    put_row(ws, H, r, {'retreat': 'yes',
        'notes': ws.cell(r, H['notes']).value.replace('Goldsworthy (p. 180)', 'Goldsworthy (p. 179)'),
        'route_basis': 'Round behind the place of Hannibal\'s left wing (Lazenby p. 57), north and over the Trebia opposite Placentia (Goldsworthy '
                       'p. 179); no ancient source gives the way. A retreat since C-5 (6 Dec 2026, TB2).'})
    for rid, unit, a, b, wp, meth, basis, wording in ROUTES:
        r = find(ws, H, 'route_id', rid) or ws.max_row + 1
        put_row(ws, H, r, {'route_id': rid, 'campaign_id': 'PUN2', 'battle_id': 'TREBIA', 'unit_id': unit, 'kind': 'land', 'from_pos_id': a,
                           'to_pos_id': b, 'waypoints (lat, lon; ...)': wp or None, 'source_ids': 'S196; S226; S199' if rid == 'RPW-TR2' else 'S196; S227; S226',
                           'source_wording': wording, 'confidence': 'low', 'playback': 'yes', 'retreat': 'yes', 'route_method': meth or None,
                           'route_basis': basis, 'notes': 'Drawn for the playback (C-5, 6 Dec 2026; Morgan: "Retreat to Placentia"). Inferred, low.'})
    print('Routes: RPW-TR1 a retreat; RPW-TR2, RPW-TR3')

    # Tracks
    ws = wb['Tracks']; H = heads(ws)
    for tid, (st, into, txt, src) in ENDS.items():
        r = next(x for x in range(2, ws.max_row + 1) if ws.cell(x, H['playback_id']).value == PB and ws.cell(x, H['track_id']).value == tid)
        put_row(ws, H, r, {'end_state': st, 'end_into': into, 'end_text': txt, 'end_sources': src})
        if tid in ROWS_ADD:
            rows = [x.strip() for x in ws.cell(r, H['rows']).value.split(';')]
            for p in ROWS_ADD[tid]:
                if p not in rows: rows.append(p)
            ws.cell(r, H['rows']).value = '; '.join(rows)
    print('Tracks: RCEN, RCVR, RCVL retreat; NUM merges into CCVR')

    # Events and the phase text
    ws = wb['Events']; H = heads(ws)
    for ev, add in EVENT_ADD.items():
        r = find(ws, H, 'event_id', ev); ids = [x.strip() for x in ws.cell(r, H['pos_ids']).value.split(';')]
        for p in add:
            if p not in ids: ids.append(p)
        ws.cell(r, H['pos_ids']).value = '; '.join(ids)
    r = find(ws, H, 'event_id', 'PWE-TR7')
    ws.cell(r, H['summary']).value = ("The ten thousand march in good order to Placentia (modern Piacenza), and most of the Roman horse get there with "
        "them. The rest are cut down by the river or scattered. The Carthaginians pursue as far as the river and go back to their camp. Polybius "
        "says few Iberians and Libyans fell and most of Hannibal's dead were Celts; all his elephants but one died of the cold.")
    ws = wb['Phases']; H = heads(ws)
    r = find(ws, H, 'phase_id', 'PH-PW-TR7'); ws.cell(r, H['text']).value = PH7
    ws.cell(r, H['basis']).value = ("Polybius 3.74.5-11; Livy 21.56.3-9. Livy has the camp's survivors cross the river on rafts that night, which is the "
                                    "difficulty of the west-bank reading (PWH-63).")
    print('Events PWE-TR5, PWE-TR7; Phases PH-PW-TR7')

    # Labels: a second label for the river beside the field (TB4)
    ws = wb['Labels']; H = heads(ws)
    r = next((x for x in range(2, ws.max_row + 1) if ws.cell(x, H['playback_id']).value == PB and ws.cell(x, H['text']).value == 'Trebia'
              and float(ws.cell(x, H['lat']).value) > 45.0), None)
    if r is None:
        last = max(x for x in range(2, ws.max_row + 1) if ws.cell(x, H['playback_id']).value == PB); r = last + 1; ws.insert_rows(r)
    put_row(ws, H, r, LABEL)
    print('Labels: the Trebia beside the field')

    # Playback settings: the camera plan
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
    put('groups', json.dumps(GROUPS), 'Zoomed right out (below this many screen pixels to a metre) each side is one symbol; a body named in except '
        'keeps its own symbol', WHY + ': at the plan\'s 5 km views (about 70 m to a pixel) Hannibal\'s bodies are one symbol, so none is drawn '
        'over the river at the end (TB5); the Numidians and Mago keep their own, to be seen at the lure and the ambush. Was 0.012 for both sides '
        '(Sessions 10 and 11).')
    print('Playback settings: %d keyframes, groups' % len(KF))
    wb.save(W)


if __name__ == '__main__':
    main()
