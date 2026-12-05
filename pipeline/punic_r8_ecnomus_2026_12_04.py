"""R-8 of Morgan's map review of 4 Dec 2026: `ecnomus` (section 1d), issues E1 to E4. Safe to run any number of times: every row is found by
its id and written with the same values; the new route is added once.

    python3 pipeline/punic_r8_ecnomus_2026_12_04.py

What R-8 found first (Part A, reported to Morgan before the camera was set):
  E4  "Regulus's and the second squadron's lines cross as they move toward Hanno's right wing." Not in the sources: Polybius 1.28.7-9 has
      Regulus take the sound ships of his second squadron back to the triarii and fall on Hanno from the other side, and Lazenby p. 96 the
      same; neither has the flagship pass through its own squadron. It came from the rows: in phase 3 Regulus's ship (PW-EC07) stood at the
      north end of the second squadron's line, in phase 4 (PW-EC08) 350 m south of, behind, its new line, so his move and the squadron's
      crossed. It does not depend on D-32 (PWH-40): under every reading Regulus goes with the second squadron. Playing every move of the
      battle as the player does (moves at the start of their phase, lines that unfold) found one more crossing of the same kind: at the
      start of phase 5 Hanno's wing (PW-EC71 to EC72, south, out to sea) and the second squadron with Regulus (north, to the third squadron)
      passed through each other. Polybius tells Hanno's withdrawal before the third squadron is freed (1.28.8-9, then 1.28.10), so it
      belongs to phase 4, whose own basis is 1.28.6-9.
  E2  Phase 5 showed nothing because of the phase timing R-6 found (moves played at the end of the phase before); since R-6 its moves play
      in it, and every unit is on the screen at a 2 km bar. What was left: the result is said only by the phase's box.

This script writes (Punic Wars.xlsx):
  Positions  PW-EC08, PW-EC09: Regulus's ship at the head of the second squadron, on the side of the enemy it attacks (lat, lon, place words,
             basis, notes); PW-EC71 to phase 3 only; PW-EC72 from phase 4, out to sea east-south-east through the open end between the
             fourth and second squadrons (lat, lon, line end, place words, basis, notes). All stay inferred, low, 3 km.
  Routes     RPW-EC1 (new): Hanno's withdrawal, a retreat, toward the open sea (Polybius 1.28.9); straight; inferred, low.
  Tracks     PW-EC-HAN: end_state retreats, with its box text and sources.
  Events     PWE-EC4 gains PW-EC72; PWE-EC5 loses it.
  Playback settings (ecnomus): about.2, about.3, about.5; groups (0.004, so a phone keeps the squadrons at 5 km); the camera plan (Part B, E1, E3): phase 1 at 2 km on the whole fight, phase 5
             easing out to 5 km.
No rating changes; one new id (RPW-EC1, the first of Ecnomus's own series of routes).

Then: python3 tools/export_battles.py; python3 tools/build.py; python3 tools/export_battles.py --check; python3 tools/consistency_check.py."""
import os
import openpyxl

D = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'data', 'WarMapper battle data')
W = os.path.join(D, 'Punic Wars.xlsx')
NOTE = "R-8 (4 Dec 2026, Opus): Morgan's map review E4."
SITE = ("Drawn for the playback in the sea south and south-west of Ecnomus (modern Licata), the site Morgan adopted on 1 Dec 2026 (PWH-13 a: "
        "Goldsworthy's maps, S199 pp. 66 and 110; Lazenby, S214 pp. 84-85 and 90; the plan after Kromayer in Walbank, S225 p. 84). No source "
        "gives a place on the water. ")
HEAD = ('Drawn at the head of the second squadron, on the side of the enemy it attacks, as Regulus leads it from the wedge on (Polybius 1.28.7: '
        'he takes its sound ships; which side of the line his own ship kept is not said). R-8 moved it from behind the line, where his move '
        "and the squadron's crossed (Morgan, E4). ")

POS = {
    'PW-EC08': {'lat': 37.0040, 'lon': 13.9010, 'place_description': 'At sea south of Ecnomus (modern Licata)',
                'coordinate_basis': SITE + HEAD + "Hanno's wing has drawn off by the time the squadron is in place (PW-EC72)."},
    'PW-EC09': {'lat': 37.0627, 'lon': 13.9183, 'place_description': 'Inshore, south of Ecnomus (modern Licata)',
                'coordinate_basis': SITE + HEAD + 'Here the side toward the Carthaginian left, which has the third squadron shut in.'},
    'PW-EC71': {'phase_to': 'PH-PW-EC3'},
    'PW-EC72': {'phase_from': 'PH-PW-EC4', 'lat': 37.00168, 'lon': 13.94858, 'line_end_lat': 36.98831, 'line_end_lon': 13.96741,
                'place_description': 'Out to sea, south-south-east of Ecnomus (modern Licata)',
                'coordinate_basis': SITE + ('Drawn out to sea through the open end between the fourth squadron and the second, which attack '
                                            'it from in front and behind (Polybius 1.28.8-9): he names the open sea as the way it went, not '
                                            'the bearing or how far. In phase 4, the phase of 1.28.6-9, since R-8; before, in phase 5, its '
                                            "move crossed the second squadron's on the way to the third squadron (Morgan, E4).")},
}
ROUTE = {
    'route_id': 'RPW-EC1', 'campaign_id': 'PUN1', 'battle_id': 'ECNOMUS', 'unit_id': 'PW-EC-HAN', 'kind': 'sea',
    'from_pos_id': 'PW-EC71', 'to_pos_id': 'PW-EC72', 'waypoints (lat, lon; ...)': '37.01063, 13.90480; 36.99500, 13.95800',
    'source_ids': 'S196; S214',
    'source_wording': "Polybius 1.28.9: attacked in front and from behind, Hanno's ships gave way and withdrew toward the open sea.",
    'confidence': 'low', 'playback': 'yes', 'retreat': 'yes', 'route_method': 'straight',
    'route_basis': ("Open water: a straight line from the middle of Hanno's wing (PW-EC71) out through the open end between the fourth squadron "
                    'to the north and the second to the south, to where it is drawn standing off (PW-EC72). Polybius gives the open sea as '
                    'the direction (1.28.9), not the bearing'),
    'notes': 'Drawn for the playback. ' + NOTE,
}
TRACK = {
    'end_state': 'retreats',
    'end_text': ("Attacked from in front by the triarii and from behind by Regulus's squadron, Hanno's wing gives way and draws off toward the "
                 'open sea (Polybius 1.28.8-9; Lazenby p. 96).'),
    'end_sources': 'S196; S214',
}
EVENTS = {
    'PWE-EC4': 'PW-EC63; PW-EC03; PW-EC08; PW-EC23; PW-EC71; PW-EC72',
    'PWE-EC5': 'PW-EC04; PW-EC09; PW-EC13; PW-EC24; PW-EC32; PW-EC82',
}
SETTINGS = [
    ('about.2', 'No ancient writer gives an hour, so the clock counts phases: each phase is one stretch of the battle in the order Polybius tells '
                'it, and the pane says what each rests on. Each phase opens with a box saying what happens in it; then the ships move. Roman '
                'calendar: the summer of the consulship of Manlius and Regulus. No day is in the sources.', None),
    ('about.3', "The battle is drawn off the hill of Ecnomus (modern Licata), where the Roman army had embarked: Adrian Goldsworthy's maps draw "
                "it there and J. F. Lazenby has the Carthaginians attack nearer the Romans' embarkation point than they expected. Polybius "
                'names Ecnomus only as the place of embarkation. The one ancient writer who places the fight, Zonaras, puts it off Heraclea '
                'Minoa, about 65 km up the coast, and Boris Rankov argues the same from Polybius: that site is set out in the disputed points '
                'and marked with a dagger at its own place, which shows when the map is zoomed out; at the battle\'s scale its name stands at '
                'the edge of the map with its distance.', None),
    ('about.5', 'Rome is red and Carthage purple. A line is a body of ships drawn up side by side or in file; a ship symbol alone is a single '
                "flagship or a fleet too far off to show its line. A line is solid where it stands in its place for the phase and dashed while "
                "it moves; each consul's flagship is drawn at the head of his squadron. Hamilcar's centre leaves the map with a box when it "
                "breaks. Hanno's wing draws off along a dashed line with an arrowhead, a retreat, toward the open sea as Polybius says; the "
                'bearing and the distance are drawn. Of the left wing only the few ships that slipped away along the shore are left. The key '
                'on the map says the same.', None),
    ('groups', '[{"side": "ROM", "below": 0.004, "label": "Roman fleet", "echelon": "fleet", "branch": "nav"}, {"side": "CAR", "below": 0.004, '
               '"label": "Carthaginian fleet", "echelon": "fleet", "branch": "nav"}]',
     'Zoomed right out (below this many screen pixels to a metre) each side is one symbol. 0.004 since R-8 (0.008 before), so that on a phone '
     'the 5 km view of phase 5 still shows the squadrons, as on a desktop (SR-10: both sides on the map in every phase)'),
    ('camera.keyframes.1.at', 'phase:1', 'The page opens here, on the fleets in their formations (E1: no glide from the Mediterranean)'),
    ('camera.keyframes.1.centre', '37.035, 13.868', 'The middle of the whole fight: the wedge, the long line, the pursuit to the west and '
                                                    "Hanno's wing out to sea"),
    ('camera.keyframes.1.scale_km', 2, 'The bar reads 2 km at 1440 by 900, through phases 1 to 4 (E3)'),
    ('camera.keyframes.1.ease_seconds', 3, None),
    ('camera.keyframes.2.at', 'phase:5', 'At the start of phase 5 the camera eases out (E3)'),
    ('camera.keyframes.2.centre', '37.035, 13.880', 'The whole battle and the coast under Ecnomus, where the third squadron is shut in'),
    ('camera.keyframes.2.scale_km', 5, 'The bar reads 5 km at 1440 by 900 (E3)'),
    ('camera.keyframes.2.ease_seconds', 4, 'Over the phase box, before the ships move'),
]


def main():
    wb = openpyxl.load_workbook(W)
    def heads(ws):
        return {c.value: i + 1 for i, c in enumerate(ws[1]) if c.value}
    def find(ws, H, cond):
        return next((r for r in range(2, ws.max_row + 1) if cond(lambda k: ws.cell(r, H[k]).value)), None)

    ws = wb['Positions']; H = heads(ws)
    for pid, vals in POS.items():
        r = find(ws, H, lambda g: g('pos_id') == pid); assert r, pid
        for k, v in vals.items(): ws.cell(r, H[k], v)
        rn = ws.cell(r, H['reviewer_notes']).value or ''
        if NOTE not in rn: ws.cell(r, H['reviewer_notes'], (rn + ' ' if rn else '') + NOTE)
    print('Positions: PW-EC08, PW-EC09, PW-EC71, PW-EC72')

    ws = wb['Routes']; H = heads(ws)
    r = find(ws, H, lambda g: g('route_id') == ROUTE['route_id']) or ws.max_row + 1
    for k, v in ROUTE.items(): ws.cell(r, H[k], v)
    print('Routes: RPW-EC1 (Hanno draws off, a retreat)')

    ws = wb['Tracks']; H = heads(ws)
    r = find(ws, H, lambda g: g('playback_id') == 'ecnomus' and g('track_id') == 'PW-EC-HAN'); assert r
    for k, v in TRACK.items(): ws.cell(r, H[k], v)
    print('Tracks: PW-EC-HAN end_state retreats')

    ws = wb['Events']; H = heads(ws)
    for eid, pos in EVENTS.items():
        r = find(ws, H, lambda g: g('event_id') == eid); assert r, eid
        ws.cell(r, H['pos_ids'], pos)
    print('Events: PWE-EC4, PWE-EC5 (pos_ids)')

    ws = wb['Playback settings']; H = heads(ws)
    for key, val, what in SETTINGS:
        r = find(ws, H, lambda g: g('playback_id') == 'ecnomus' and g('setting') == key)
        if r is None:
            r = ws.max_row + 1; ws.cell(r, H['playback_id'], 'ecnomus'); ws.cell(r, H['setting'], key)
        ws.cell(r, H['value'], val)
        if what: ws.cell(r, H['what it does'], what)
    print('Playback settings (ecnomus): about.2, about.3, about.5, the camera plan (2 keyframes: 2 km, then 5 km at phase 5)')
    wb.save(W)


if __name__ == '__main__':
    main()
