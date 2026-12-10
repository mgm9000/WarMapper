"""N-7 of Morgan's map review (9 Dec 2026): camera values for seven Punic Wars pages. Safe to run any number of times: every row is found by its
id and written with the same values; nothing is added twice.

    python3 pipeline/n7_camera_2026_12_09.py

Then: python3 tools/export_battles.py; python3 tools/build.py; python3 tools/export_battles.py --check; python3 tools/consistency_check.py.

Only the Playback settings sheet carries the camera plans (camera.keyframes.N.at / .centre / .scale_km / .ease_seconds). The one exception is the
opening of pw1-sicily, where Morgan chose (9 Dec 2026) to open the page's second act on Carthage, which needs one new position row for Hanno's army.

PAGE 1, pw1-sicily (Morgan: "Carthage when Hanno sets out"). Why Africa is off screen now: keyframe 2 (2 Aug 264 BCE) holds eastern Sicily at 50 km to the
end of the page, so Carthage is about 344 km west of the centre, beyond the half-width of the view (about 300 km); and Hanno's track had no row at
Carthage (its first row, M1a-HA-01, is at Lilybaeum), so only the dashed "Comes in" line began off screen.
  Positions   M1a-HA-05 (new): Hanno's army at Carthage, 1 Sep 262 BCE (-0261-09-01, the first day of PWE-06's window): inferred, low. No source names the
              port: Polybius 1.18.8 has "the Carthaginian government" ship the troops and elephants to Sicily; Diodorus 23.8.1 has Hanno the Elder bring a
              large army over from Libya; Lazenby p. 57 has the forces shipped across "to Lilybaeum, Diodoros implies". The row is Carthage because it is
              the seat of the government that shipped them (the same place the fleets of 1c and 1f are raised at), not because a source says so.
  Routes      RPW-M1a-HA-01 (new): Carthage to Lilybaeum, the open-sea course 1c's fleet already uses (RPW-T1c-CF-07).
  Tracks      M1a-HA: rows M1a-HA-05; M1a-HA-01; ...; origin edge -> raised (the force starts on the page at Carthage, as 1f's fleet does), origin_at cleared.
  Assignments A349: valid_from -0261-09-01.
  Playback settings of pw1-sicily: camera.keyframes.3 (Carthage and Lilybaeum, 50 km, from 1 Sep 262) and .4 (back on Sicily at the landing, 15 Sep 262).
"""
import os
import openpyxl

D = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'data', 'WarMapper battle data')
W = os.path.join(D, 'Punic Wars.xlsx')
NOTE = "N-7 (9 Dec 2026, Sonnet): Morgan's map review N-7."


def heads(ws):
    return {c.value: i + 1 for i, c in enumerate(ws[1]) if c.value}


def find(ws, H, cond):
    return next((r for r in range(2, ws.max_row + 1) if cond(lambda k: ws.cell(r, H[k]).value)), None)


def put_settings(wb, pb, items):
    ws = wb['Playback settings']; H = heads(ws)
    for key, val, what, why in items:
        r = find(ws, H, lambda g: g('playback_id') == pb and g('setting') == key)
        if r is None:
            r = ws.max_row + 1; ws.cell(r, H['playback_id'], pb); ws.cell(r, H['setting'], key)
        ws.cell(r, H['value'], val)
        if what is not None: ws.cell(r, H['what it does'], what)
        if why is not None: ws.cell(r, H['why'], why)
    print('Playback settings (%s): %d cells' % (pb, len(items)))


# ---- 1. pw1-sicily ---------------------------------------------------------------------------------------------------------------------------
def sicily(wb):
    ws = wb['Positions']; H = heads(ws)
    pid = 'M1a-HA-05'
    r = find(ws, H, lambda g: g('pos_id') == pid) or ws.max_row + 1
    vals = {
        'pos_id': pid, 'campaign_id': 'PUN1-A', 'unit_id': 'PW-M1a-HA',
        'unit_name': '=INDEX(Units!$B:$B,MATCH(D%d,Units!$A:$A,0))' % r, 'side': '=INDEX(Units!$D:$D,MATCH(D%d,Units!$A:$A,0))' % r,
        'start_earliest': '-0261-09-01', 'start_latest': '-0261-09-01', 'end_earliest': '-0261-09-01', 'end_latest': '-0261-09-01',
        'time_basis': "The playback's ordering inside the year the sources give; never printed as a day (date_precision year).",
        'activity': 'Fresh troops and elephants shipped from Carthage (inferred)',
        'place_description': 'Carthago (modern Carthage, near Tunis)', 'geometry': 'point', 'lat': 36.85306, 'lon': 10.32306,
        'coord_source': 'modern_map', 'coord_precision_m': 1000,
        'coordinate_basis': 'Names index PN-CARTHAGO (Carthage, near Tunis; Pleiades representative point (S186)). No source names the port: '
                            'Polybius 1.18.8 has the Carthaginian government ship the troops and elephants to Sicily, Diodorus 23.8.1 has Hanno bring '
                            'the army over from Libya; Carthage is drawn as the seat of the government that shipped them.',
        'coordinate_confidence': 'low', 'source_ids': 'S196; S215; S214; S186', 'position_method': 'inferred', 'overall_confidence': 'low',
        'notes': 'Inferred, low: the place of embarkation is not in any source read (Polybius 1.18.8; Diodorus 23.8.1; Lazenby pp. 57-58). '
                 'The date is the first day of PWE-06\'s window (1 Sep 262), the playback\'s ordering inside the year the sources give. '
                 'Goldsworthy (p. 79, S199) has the forces concentrated at Heraclea Minoa, not Lilybaeum: the existing row M1a-HA-01 follows Lazenby '
                 '(Lilybaeum) and the origin text keeps both readings. ' + NOTE,
        'review_status': "Proposed by Sonnet (N-7), 9 Dec 2026, for Morgan's map review: opening on Carthage",
        'reviewer_notes': NOTE,
        'map_link': '=IF(O%d="","",HYPERLINK("https://www.openstreetmap.org/?mlat="&O%d&"&mlon="&P%d&"#map=9/"&O%d&"/"&P%d,"Open map"))' % ((r,) * 5),
        'source_pages': 'S196 1.18.8; S215 23.8.1; S214 pp. 57-58 (the shipping; not the port)', 'date_precision': 'year',
        'callout': 'Carthage ships fresh troops and elephants across to Sicily, to join Hanno (Polybius 1.18.8; Diodorus 23.8.1).',
    }
    for k, v in vals.items():
        if k in H: ws.cell(r, H[k], v)
    print('Positions: M1a-HA-05 (new, inferred, low)')
    # the crossing needs a box that names it (SR-55): on the landing row, from the sources already cited on it
    r1 = find(ws, H, lambda g: g('pos_id') == 'M1a-HA-01'); assert r1
    ws.cell(r1, H['callout'], "The shipped army lands at Lilybaeum; Hanno marches out of it (Diodorus 23.8.1; Lazenby p. 57).")
    n1 = ws.cell(r1, H['notes']).value or ''
    if 'N-7' not in n1:
        ws.cell(r1, H['notes'], (n1 + ' ' if n1 else '') + 'N-7 (9 Dec 2026): callout added to name the crossing from Carthage (SR-55).')

    ws = wb['Routes']; H = heads(ws)
    src = find(ws, H, lambda g: g('route_id') == 'RPW-T1c-CF-07'); assert src
    wp = ws.cell(src, H['waypoints (lat, lon; ...)']).value
    # the fleet's course ends at its berth; Hanno's army is aboard ships of the same crossing, and ends at Lilybaeum's own point
    r = find(ws, H, lambda g: g('route_id') == 'RPW-M1a-HA-01') or ws.max_row + 1
    vals = {'route_id': 'RPW-M1a-HA-01', 'campaign_id': 'PUN1-A', 'unit_id': 'PW-M1a-HA', 'kind': 'sea',
            'from_pos_id': 'M1a-HA-05', 'to_pos_id': 'M1a-HA-01', 'waypoints (lat, lon; ...)': wp, 'source_ids': 'S196; S215; S214',
            'confidence': 'low',
            'source_wording': 'Polybius 1.18.8: the Carthaginian government shipped the troops they had collected, and their elephants, to Sicily.',
            'notes': "Not from a source: the course is the open-sea crossing 1c's fleet already uses between the same two places (RPW-T1c-CF-07); "
                     'it only keeps the voyage off the land. ' + NOTE,
            'playback': 'yes', 'route_method': 'keep',
            'route_basis': "the course of RPW-T1c-CF-07 (Carthage to Lilybaeum): no source gives the course of Hanno's crossing"}
    for k, v in vals.items():
        if k in H: ws.cell(r, H[k], v)
    print('Routes: RPW-M1a-HA-01')

    ws = wb['Tracks']; H = heads(ws)
    r = find(ws, H, lambda g: g('playback_id') == 'pw1-sicily' and g('track_id') == 'M1a-HA'); assert r
    ws.cell(r, H['rows'], 'M1a-HA-05; M1a-HA-01; M1a-HA-02; M1a-HA-03; M1a-HA-04')
    ws.cell(r, H['origin'], 'raised'); ws.cell(r, H['origin_at'], None)
    print('Tracks: M1a-HA rows, origin raised')

    ws = wb['Assignments']; H = heads(ws)
    r = find(ws, H, lambda g: g('assign_id') == 'A349'); assert r
    ws.cell(r, H['valid_from'], '-0261-09-01')
    n = ws.cell(r, H['notes']).value or ''
    if 'N-7' not in n: ws.cell(r, H['notes'], n + ' N-7 (9 Dec 2026): from 1 Sep 262 BCE, at Carthage.')
    print('Assignments: A349 valid_from')

    put_settings(wb, 'pw1-sicily', [
        ('camera.keyframes.3.at', '-0261-09-01', 'Hanno\'s army sets out from Carthage: the camera goes to Africa and Lilybaeum',
         "Morgan, N-7 (9 Dec 2026): 'Carthage when Hanno sets out'"),
        ('camera.keyframes.3.centre', '37.30, 11.40', 'Carthage, the Gulf of Tunis, Cape Bon and Lilybaeum all in the picture',
         "Morgan, N-7 (9 Dec 2026)"),
        ('camera.keyframes.3.scale_km', 50, 'The bar reads 50 km at 1440 by 900: the same scale as keyframe 2, so only the centre moves', 'Morgan, N-7 (9 Dec 2026)'),
        ('camera.keyframes.3.ease_seconds', 6, 'A steady pan west', 'Morgan, N-7 (9 Dec 2026)'),
        ('camera.keyframes.4.at', '-0261-09-15', 'The army lands at Lilybaeum (M1a-HA-01): the camera goes back to Sicily, where it stays to the end',
         "Morgan, N-7 (9 Dec 2026): 'then recentre on Sicily after Hanno lands'"),
        ('camera.keyframes.4.centre', '37.60, 14.20', 'Sicily, as keyframe 2 holds it', 'Morgan, N-7 (9 Dec 2026)'),
        ('camera.keyframes.4.scale_km', 50, 'The bar reads 50 km at 1440 by 900', 'Morgan, N-7 (9 Dec 2026)'),
        ('camera.keyframes.4.ease_seconds', 6, 'A steady pan back east', 'Morgan, N-7 (9 Dec 2026)'),
    ])


# ---- 2. trebia ---------------------------------------------------------------------------------------------------------------------------
def trebia(wb):
    """Morgan chose 1.5 km (9 Dec 2026): the height of the action, phases 1+20 to 6+45, is held at 1.5 km instead of 2 km (every drawn unit of
    phases 1 to 6 still fits: the widest is 6.7 by 8.6 km, the window 17.8 by 12.3 km). The phase-6 retreat arrow is N-4's and is not touched.
    1.5 is not a scale-bar reading: tools/export_battles.py and tools/consistency_check.py now accept it (CAM_STEPS_KM), Punic Wars only."""
    put_settings(wb, 'trebia', [
        ('camera.keyframes.2.scale_km', 1.5, None, "Morgan's map review of Chapter 2 (TB1 to TB5); C-5 (6 Dec 2026); N-7 (9 Dec 2026): 1.5 km, Morgan's choice"),
    ])


C9_WHAT = ("CN1, CN4, CN5: from the cavalry's closing of the ring the camera eases out to 2 km, so the start of the pursuit and the retreat line "
           "toward Venusia stay in view (now keyframe 4: N-7 put the 500 m view before it)")
C9_WHY = "Morgan's map review of Chapter 2 (CN1 to CN5); C-9 (6 Dec 2026)"


# ---- 3. cannae ---------------------------------------------------------------------------------------------------------------------------
def cannae(wb):
    """1 km from phase 2+10 (C-9, kept), then 500 m from phase 4 to the end of phase 7 (the crescent, the light troops, the crescent gives way, the
    Libyans turn in), then out to 2 km at phase 8 as C-9 had it (the cavalry closes the ring and the retreat toward Venusia starts there; the
    retreating Numidian row is in phase 8, not 9). The keyframes after the 500 m one are numbered up: C-9's keyframe 3 (phase 8) becomes 4."""
    put_settings(wb, 'cannae', [
        ('camera.keyframes.3.at', 'phase:4', 'N-7: as the crescent forms and the fight is joined (phase 4) the camera eases in from 1 km to 500 m and holds for the fight',
         "Morgan, N-7 (9 Dec 2026): 'zoom to 1 km, then 500 m during the battle'"),
        ('camera.keyframes.3.centre', '41.303, 16.130', 'The ground of the fight: the windows of phases 4 to 7 (about 4 km across) all fit', 'Morgan, N-7 (9 Dec 2026)'),
        ('camera.keyframes.3.scale_km', 0.5, 'The bar reads 500 m at 1440 by 900', 'Morgan, N-7 (9 Dec 2026)'),
        ('camera.keyframes.3.ease_seconds', 10, 'Slowly', 'Morgan, N-7 (9 Dec 2026)'),
        ('camera.keyframes.4.at', 'phase:8', C9_WHAT, C9_WHY),
        ('camera.keyframes.4.centre', '41.302, 16.138; 41.235, 16.130', None, None),
        ('camera.keyframes.4.scale_km', 2, None, None),
        ('camera.keyframes.4.ease_seconds', 6, None, None),
    ])


# ---- 4. metaurus: nothing to change ----------------------------------------------------------------------------------------------------
# The sheet already holds the 1 km view from phase 4 (C-12's camera.keyframes.3: 2 km from phase 2, 1 km from phase 4); the N-7 prompt's "C-12
# deliberately left this out" does not match it. Not rebuilt (Morgan: "do not rebuild plans that already do what he asks").


# ---- 5. pw2-africa -----------------------------------------------------------------------------------------------------------------------
def africa(wb):
    """The 200 km view (centre 40.0, 6.0, the one C-13 uses for Scipio's voyage to Rome from 5 Nov 206) is set earlier, at the first of the units
    to move east out of the 100 km Spanish view: Scipio's seventy-day march from Ilipa to Tarraco (T2h-SC-03, 25 Apr, to T2h-SC-04, 4 Jul 206 BCE),
    which ends 7 km above the top of the 100 km window; then Hasdrubal son of Gisgo from Siga to Carthage (T2h-HG-09, 20 Jul, to T2h-HG-10,
    1 Sep 206), Mago's fleet from New Carthage to Minorca (T2h-MG-02, 20 Oct, to T2h-MG-04, 1 Dec 206) and Scipio to the Tiber (T2h-SC-09, 15 Dec 206).
    The keyframe is at the arrival at Tarraco, -0205-07-04. Keyframes are put in time order by the exporter, so it is numbered 13."""
    put_settings(wb, 'pw2-africa', [
        ('camera.keyframes.13.at', '-0205-07-04', "N-7: the camera goes out to 200 km as the first unit to go east leaves the Spanish view: Scipio's march to Tarraco ends here "
         '(T2h-SC-04); Hasdrubal, Mago and Scipio follow east in the same year', "Morgan, N-7 (9 Dec 2026): 'zoom out to 200 km earlier in 206 BCE as the units move east'"),
        ('camera.keyframes.13.centre', '40.00, 6.00', "The centre keyframe 2 uses (C-13); at 200 km the camera cannot move (TR-33)", 'Morgan, N-7 (9 Dec 2026)'),
        ('camera.keyframes.13.scale_km', 200, 'The bar reads 200 km at 1440 by 900', 'Morgan, N-7 (9 Dec 2026)'),
        ('camera.keyframes.13.ease_seconds', 8, 'Slowly, out from 100 km', 'Morgan, N-7 (9 Dec 2026)'),
    ])


# ---- 6. pw3-war-declared -----------------------------------------------------------------------------------------------------------------
def war_declared(wb):
    """The page had no camera plan. Opens on the whole stage (Lilybaeum, Utica and Carthage) at 50 km, then closes in to 20 km at the first clash at
    Carthage, PWC-62 'The first assaults' (20 May 148 BCE): the fight is local from there. The consuls' march on Carthage (PWE-112, 15 May) is five
    days earlier and is still in the 50 km view."""
    put_settings(wb, 'pw3-war-declared', [
        ('camera.keyframes.1.at', '-0148-01-01', 'The page opens on Lilybaeum, Utica and Carthage: the consuls sail from Sicily and land', "Morgan, N-7 (9 Dec 2026)"),
        ('camera.keyframes.1.centre', '37.30, 11.30', 'Lilybaeum, Utica and Carthage in view', 'Morgan, N-7 (9 Dec 2026)'),
        ('camera.keyframes.1.scale_km', 50, 'The bar reads 50 km at 1440 by 900', 'Morgan, N-7 (9 Dec 2026)'),
        ('camera.keyframes.1.ease_seconds', 3, None, None),
        ('camera.keyframes.2.at', 'clash:PWC-62', "The first assaults on Carthage's walls (20 May 148 BCE): from here the fighting is at Carthage, and the camera closes in",
         "Morgan, N-7 (9 Dec 2026): 'zoom to 20 km when the fighting is localized at Carthage'"),
        ('camera.keyframes.2.centre', '36.90, 10.40', 'Carthage, the isthmus, Utica, Nepheris and Aspis all inside the 20 km window', 'Morgan, N-7 (9 Dec 2026)'),
        ('camera.keyframes.2.scale_km', 20, 'The bar reads 20 km at 1440 by 900', 'Morgan, N-7 (9 Dec 2026)'),
        ('camera.keyframes.2.ease_seconds', 8, 'Slowly, in from 50 km', 'Morgan, N-7 (9 Dec 2026)'),
        ('camera.fit', False, "Off: the 20 km view is held as set, not widened to take in Gulussa at Cirta (Jan 147) or Scipio at Lilybaeum (Mar 146), who come "
         "in from far away and are off the screen only until they reach Carthage", "N-7 (9 Dec 2026): with it on, the 20 km view widened to 50 km and drifted 146 km southwest of Carthage "
         "(measured by camera_check.py)"),
    ])


# ---- 7. carthage-siege -------------------------------------------------------------------------------------------------------------------
def siege(wb):
    """The page had no camera plan (the preset's own field view). The action phase by phase, from the page's events (PWE-CA1 to CA13) and the
    rows they name:
      1, 2   the isthmus west of the city and Megara (camp 36.863, 10.235; Megara wall 36.877 to 36.887, 10.265 to 10.269)   centre 36.864, 10.290
      3, 4   the lines across the isthmus (36.8525, 10.2598) and the mole (36.8335, 10.3223)                                  centre 36.846, 10.310
      5, 6   the new channel and the sea battle off the harbour (36.837 to 36.845, 10.327 to 10.335)                          centre 36.841, 10.331
      7      the fight for the quay with Laelius's picked men in the lines (36.837 to 36.882, 10.260 to 10.340)              centre 36.855, 10.305
      8      Nepheris, 24 km south (36.617 to 36.837, 10.327 to 10.394)                                                       centre 36.727, 10.360 (5 km)
      9      the Cothon (36.837 to 36.847, 10.323 to 10.327); Laelius's men come back from Nepheris during it                centre 36.770, 10.330 (5 km)
      10-13  the forum, the three streets, Byrsa (36.842 to 36.853, 10.320 to 10.324)                                          centre 36.847, 10.323 (2 km)
    2 km (23.7 by 16.4 km) holds every drawn unit of phases 1 to 7 (the widest 12.0 by 4.1 km); phase 8 needs 5 km (21.7 by 28.9 km)."""
    pb = 'carthage-siege'
    plan = [
        (1, 'phase:1', '36.864, 10.290', 2, 3, 'The isthmus west of the city and Megara: the camp, the wall across the isthmus, the night attack'),
        (2, 'phase:3', '36.846, 10.310', 2, 8, 'The lines across the isthmus and the mole'),
        (3, 'phase:5', '36.841, 10.331', 2, 8, 'The new channel and the sea battle off the harbour'),
        (4, 'phase:7', '36.855, 10.305', 2, 8, 'The fight for the quay, with the picked men in the lines'),
        (5, 'phase:8', '36.727, 10.360', 5, 6, 'Nepheris, 24 km south of the city: the camp and the fords'),
        (6, 'phase:9', '36.770, 10.330', 5, 6, "The Cothon, while Laelius's picked men come back from Nepheris (5 km keeps both in view until they are in the city)"),
        (7, 'phase:10', '36.847, 10.323', 2, 6, 'The forum, the three streets and Byrsa (phases 10 to 13): every drawn unit is within 7.5 by 4.7 km'),
    ]
    items = []
    for n, at, centre, km, ease, what in plan:
        w = "N-7: " + what if n > 1 else "N-7: the page opens on the action. " + what
        items += [('camera.keyframes.%d.at' % n, at, w, "Morgan, N-7 (9 Dec 2026): 'centre the map on the action'"),
                  ('camera.keyframes.%d.centre' % n, centre, None, None), ('camera.keyframes.%d.scale_km' % n, km, None, None),
                  ('camera.keyframes.%d.ease_seconds' % n, ease, None, None)]
    items.append(('camera.fit', False, "Off: each keyframe shows its own ground. With it on, the view of phases 7 to 13 widened to 5 km and stood 10 km south of the action, "
                  "to take in the men at Nepheris", 'N-7 (9 Dec 2026), measured by camera_check.py'))
    put_settings(wb, pb, items)


def main():
    wb = openpyxl.load_workbook(W)
    sicily(wb)
    trebia(wb)
    cannae(wb)
    africa(wb)
    war_declared(wb)
    siege(wb)
    wb.save(W)


if __name__ == '__main__':
    main()
