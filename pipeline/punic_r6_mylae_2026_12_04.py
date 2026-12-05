"""R-6 of Morgan's map review of 4 Dec 2026: `mylae` (section 1b), issues M1 to M5. Safe to run any number of times: every row is found by its
id and written with the same values; new rows are added once.

    python3 pipeline/punic_r6_mylae_2026_12_04.py

What R-6 found first (reported to Morgan before anything changed):
  M4  On the phase clock the player moved a unit into a phase's row in the last `rules.blend` minutes (25) of the phase before, so the sail-round
      played in phase 2, the flight in phase 3, and phase 4 ("The Carthaginians break off") had nothing left to show. Ecnomus's phase 5 the same (E2).
  M2  Between two rows a line changed shape point by point, the shorter padded with its last point: phase 2's straight line (2 points) folded
      through the Roman line on its way to phase 3's curve round the Roman flanks (5 points).
  M3  The line ahead of the flight started at the middle of the curve, which lies on the Roman line.
Morgan's answers (4 Dec 2026, R-6): "C: unfold"; for every war (TR-12); moves at the start of their phase on all nine phase-clock battles.
The retreat's style was already his (R-2, approved design: a dashed line with an arrowhead, the same for every retreat, in the key).

This script writes:
  Sources and notes.xlsx, Playback presets: `rules.unfold` on `all` (SR-57, every war); `rules.phase_moves` "start" on `punic-wars`.
  Punic Wars.xlsx:
    Routes   RPW-MY1 (new): the flight, a retreat, from the west side of the ring round the Romans (where the Carthaginian ships are as they
             break off) out to the flight line; straight across open water; Polybius gives no direction (1.23.10). inferred, low.
    Tracks   PW-MY-MAIN: end_state retreats, with its box text and sources.
    Playback settings (mylae): about.2 and about.5 (when the ships move; what the solid, dashed and dotted lines are); the camera plan
             (Part B, M1, M5): one keyframe at phase 1, a 2 km bar on the whole fight.
No position row moves; no rating changes; one new id (RPW-MY1, in Mylae's own series of routes).

Then: python3 tools/export_battles.py; python3 tools/build.py; python3 tools/export_battles.py --check; python3 tools/consistency_check.py."""
import os
import openpyxl

D = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'data', 'WarMapper battle data')
W = os.path.join(D, 'Punic Wars.xlsx')
SN = os.path.join(D, 'Sources and notes.xlsx')
NOTE = 'R-6 (4 Dec 2026, Opus): Morgan\'s map review M2-M5.'

WHY_UNFOLD = ('Morgan, map review of 4 Dec 2026 (M2, Mylae: "show the straight line, then the smooth extension of the Carthaginian line on the '
              'Roman flanks"; E4, Ecnomus); R-6, 4 Dec 2026: option C, "unfold", for every war (SR-57, TR-12)')
WHY_PHASE = ('Morgan, map review of 4 Dec 2026 (M4: Mylae phase 4 "shows nothing"; E2: Ecnomus phase 5); R-6, 4 Dec 2026: all nine battles '
             'on the phase clock (SR-45, the Punic Wars)')
PRESETS = [
    ('all', 'rules.unfold', True,
     'Between two rows a line changes shape without folding or flipping. Where the two lines have a different number of points, or the next '
     'runs the other way, both are spaced evenly along their length with their ends matched, and the line unfolds: its middle settles while '
     'its wings run out along the line drawn for the next row (or draw in). Lines that pair up point by point blend as before', WHY_UNFOLD),
    ('punic-wars', 'rules.phase_moves', 'start',
     "On the phase clock a unit moves into a phase's row in the first rules.blend minutes of that phase, after the phase's box, not in the "
     'last minutes of the phase before; a route on record is drawn out as it goes', WHY_PHASE),
]

# the flight: from the west side of the ring (between PW-MY22's two western points) to the middle of PW-MY23's line
FROM = (38.27505, 15.29944)
TO = (38.29056, 15.24480)
ROUTE = {
    'route_id': 'RPW-MY1', 'campaign_id': 'PUN1', 'battle_id': 'MYLAE', 'unit_id': 'PW-MY-MAIN', 'kind': 'sea',
    'from_pos_id': 'PW-MY22', 'to_pos_id': 'PW-MY23', 'waypoints (lat, lon; ...)': '%.5f, %.5f; %.5f, %.5f' % (FROM + TO),
    'source_ids': 'S196; S214', 'source_wording': 'Polybius 1.23.10: they turned and fled, having lost fifty ships. He gives no direction.',
    'confidence': 'low', 'playback': 'yes', 'retreat': 'yes', 'route_method': 'straight',
    'route_basis': ('Open water in the gulf east of the Milazzo peninsula: a straight line from the west side of the ring round the Roman line, '
                    'where the Carthaginian ships are when they break off (PW-MY22), to the flight line (PW-MY23). Polybius gives no direction '
                    '(1.23.10); drawn to seaward, clear of the Roman line'),
    'notes': ('Drawn for the playback, not from a source. It starts on the Carthaginian ships, not at the middle of their ring, which lies on '
              'the Roman line (Morgan, M3). ' + NOTE),
}
TRACK = {
    'end_state': 'retreats',
    'end_text': ('The rest of the Carthaginian fleet turns and flees, fifty ships lost in all, the first thirty probably among them (Polybius '
                 '1.23.10; Lazenby pp. 71-72). No source says which way: drawn making off to seaward.'),
    'end_sources': 'S196; S214',
}
SETTINGS = [
    ('about.2', "No ancient writer gives an hour, so the clock counts phases: each phase is one stretch of the battle in the order Polybius tells "
                "it, and the pane says what each rests on. Each phase opens with a box saying what happens in it; then the ships move. Roman "
                "calendar: the year of Duilius's consulship. No season or day is in the sources.", None),
    ('about.5', 'Rome is red and Carthage purple. A line is a body of ships drawn up side by side or in file; a ship symbol alone is a single '
                'flagship or a fleet too far off to show its line. A line is solid where it stands in its place for the phase, dashed while it '
                'moves, and dotted where the ships come on in no order (the leading thirty and the rest of the Carthaginian fleet). The leading '
                'thirty and Hannibal\'s flagship leave the map with a box when they are taken; the rest of the Carthaginian fleet is drawn '
                'fleeing along a dashed line with an arrowhead, a retreat, whose direction no source gives. The key on the map says the same.', None),
    ('camera.keyframes.1.at', 'phase:1', 'The page opens here, on the fight (M1: no glide from the Mediterranean)'),
    ('camera.keyframes.1.centre', '38.269, 15.304', 'The middle of the whole fight: the Romans coming from the east, the Carthaginians from the '
                                                    'land of Mylae, the ring and the flight'),
    ('camera.keyframes.1.scale_km', 2, 'The bar reads 2 km at 1440 by 900, throughout (M5)'),
    ('camera.keyframes.1.ease_seconds', 3, None),
]


def main():
    # --- the presets --------------------------------------------------------------------------------------------------------------------
    sb = openpyxl.load_workbook(SN); ws = sb['Playback presets']
    H = {c.value: i + 1 for i, c in enumerate(ws[1]) if c.value}
    for pre, key, val, what, why in PRESETS:
        r = next((r for r in range(2, ws.max_row + 1) if ws.cell(r, H['preset']).value == pre and ws.cell(r, H['setting']).value == key), None)
        if r is None: r = ws.max_row + 1
        for k, v in (('preset', pre), ('setting', key), ('value', val), ('what it does', what), ('why', why)): ws.cell(r, H[k], v)
    sb.save(SN); print('Playback presets: rules.unfold (all), rules.phase_moves (punic-wars)')

    wb = openpyxl.load_workbook(W)
    def heads(ws, need=()):
        H = {c.value: i + 1 for i, c in enumerate(ws[1]) if c.value}
        for n in need:
            if n not in H: H[n] = ws.max_column + 1; ws.cell(1, H[n], n)
        return H
    def find(ws, H, cond):
        return next((r for r in range(2, ws.max_row + 1) if cond(lambda k: ws.cell(r, H[k]).value)), None)

    # --- Routes: the flight, a retreat ---------------------------------------------------------------------------------------------------
    ws = wb['Routes']; H = heads(ws)
    r = find(ws, H, lambda g: g('route_id') == ROUTE['route_id']) or ws.max_row + 1
    for k, v in ROUTE.items(): ws.cell(r, H[k], v)
    print('Routes: RPW-MY1 (the flight, a retreat)')

    # --- Tracks: PW-MY-MAIN retreats ---------------------------------------------------------------------------------------------------
    ws = wb['Tracks']; H = heads(ws)
    r = find(ws, H, lambda g: g('playback_id') == 'mylae' and g('track_id') == 'PW-MY-MAIN'); assert r
    for k, v in TRACK.items(): ws.cell(r, H[k], v)
    print('Tracks: PW-MY-MAIN end_state retreats')

    # --- Playback settings ---------------------------------------------------------------------------------------------------------------
    ws = wb['Playback settings']; H = heads(ws)
    for key, val, what in SETTINGS:
        r = find(ws, H, lambda g: g('playback_id') == 'mylae' and g('setting') == key)
        if r is None:
            r = ws.max_row + 1; ws.cell(r, H['playback_id'], 'mylae'); ws.cell(r, H['setting'], key)
        ws.cell(r, H['value'], val)
        if what: ws.cell(r, H['what it does'], what)
    print('Playback settings (mylae): about.2, about.5, the camera plan (1 keyframe, 2 km)')
    wb.save(W)


if __name__ == '__main__':
    main()
