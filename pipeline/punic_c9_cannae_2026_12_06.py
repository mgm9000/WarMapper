"""C-9 of the Chapter 2 map review (claude/punic-wars-map-review-ch2-prompts.md): `cannae`, CN1 to CN5.
Safe to run any number of times: rows are found by id; new rows are added once; cells are set to the same values each time.

  python3 pipeline/punic_c9_cannae_2026_12_06.py
  python3 tools/export_battles.py && python3 tools/build.py

Read first, on Morgan's Mac (printed pages): Polybius 3.110-117 (Paton); Livy 22.44-52 (Penguin pp. 144-152); Lazenby, Hannibal's War,
pp. 77-86; Goldsworthy, The Punic Wars, pp. 197-213; O'Connell, The Ghosts of Cannae, pp. 149-157. The map book's Cannae (Battles Map by Map,
pp. 34-35) was looked at as a picture of what Morgan wants, not as a source.

CN2, the armies out of camp and into line. On the phase clock a row stands for its whole phase (SR-45), so the start of the old phase 1 is two
new phases before it:
  phase 1 (PH-PW-CN0A), sunrise: every body in its camp (the three camp labels, set from Polybius's distances, as the page says);
  phase 2 (PH-PW-CN0B), out and over the river: the Romans from the larger camp cross at the ford and form beside those from the smaller camp
      (Polybius 3.113.1-3); Hannibal's slingers and spearmen cross first and take their place in front (3.113.6); the rest come out in two
      columns to two fords (3.113.6: "crossed the stream in two places");
  phase 3 (the old phase 1, PH-PW-CN1), the lines formed: Hannibal's columns form opposite the Romans (3.113.7-9).
The old phases 2 to 7 are now 4 to 9. Which bodies were in which camp, and which took which ford, no source says: inferred, low; routes on record.

CN3, reported to Morgan first (6 Dec 2026). No source has the Roman light troops as a line behind the army in Hasdrubal's way, and none has him
break them: Polybius 3.115.4 (the heavy infantry took their place) and never again; Livy 22.47.1-3; Lazenby p. 83 (back through the gaps,
"played no further part"), p. 84 (Hasdrubal right round the Roman army); Goldsworthy p. 208 (back through the intervals of the hastati), p. 212;
O'Connell p. 157 (a mass at the rear of the maniples, where Hasdrubal's charges fell). Morgan: "(a) Merge into the foot". PW-CN-RLT merges into
PW-CN-RINF after the light troops' phase (now 5), with a box; the line behind the foot is gone from then on.

CN4, CN5: the allied horse retreat toward Venusia (a dashed line with its arrowhead and a box; Polybius 3.116.6, 3.116.13, 3.117.2; Livy 22.49.14);
the Numidians (already `stays` since D-74, so no longer vanishing) leave the field in pursuit, with a route and a box (Polybius 3.116.7,
3.116.12; Livy 22.48.5; Lazenby p. 84; Goldsworthy p. 212). The other end states checked: the camp guard of ten thousand, `stays`, were
taken (Polybius 3.117.10-11). Morgan: "Captured": `destroyed` on a new clash row PWC-81 whose `captured` column makes its box read "Captured"
(as F-1 at Mylae). The Roman foot stays (the ring; Livy has thousands escape to the camps and Canusium), the Roman horse stays broken (most
killed, the rest driven along the river: Polybius 3.115.3-4), the Carthaginian bodies stay.

Part B: CN1, the camera plan: 2 km centred on the field with the three camps and the river in view; an ease to 1 km as the armies form; out to
2 km from the cavalry's closing of the ring (phase 8) so the pursuit's start and the retreat line toward Venusia are in view.
No rating raised. Only `cannae` changes.
"""
import json, os, openpyxl
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W = os.path.join(ROOT, 'data', 'WarMapper battle data', 'Punic Wars.xlsx')
PB = 'cannae'
WHO = 'Added by Claude (Opus 5.5) in C-9, 6 Dec 2026'
WHY = "Morgan's map review of Chapter 2 (CN1 to CN5); C-9 (6 Dec 2026)"
TB = ("No hour of the day is in any source read; Polybius gives only sunrise for the army's leaving camp (3.113.1). The row is placed by phase, "
      "in the order Polybius and Livy tell it (SR-45).")
PH = {'A': 'PH-PW-CN0A', 'B': 'PH-PW-CN0B'}

LARGER, SMALLER, HCAMP = (41.32, 16.15), (41.305, 16.163), (41.305, 16.105)     # the three camp labels (approximate; set from Polybius)
RFORD = (41.3141, 16.1540)                       # the Roman ford: on today's river, west of the smaller camp (3.110.10: the smaller camp "to the east of the ford")
FLOW, FUP = (41.3036, 16.1180), (41.2950, 16.1043)   # Hannibal's two crossings, on today's river below and above his camp
CLOW, CUP = (41.3015, 16.1190), (41.2928, 16.1055)   # the columns just over the river, before they wheel into line

CAMPS = ("The camps are set from Polybius: two thirds of the Roman army by the Aufidus and a third across the river east of the ford, about ten "
         "stades off (3.110.8-10); Hannibal on the same side as the larger Roman camp (3.111.11). Lazenby (S226 p. 78) and Goldsworthy's map "
         "(S199 p. 201) put the larger camp and Hannibal's on the left bank and the smaller on the right. The smaller camp is set on the edge of the "
         "high ground north-east of Cannae, where Walbank (S225 p. 442) and Lazenby (S226 p. 79) look for it, the larger about ten stades from it "
         "across the river, and Hannibal's on the left bank south-west of the larger (Lazenby p. 78). No trace of any is known. ")
WHICH_R = ("Which bodies were in which Roman camp is not said: two thirds of the army were in the larger (Polybius 3.110.8), and Varro led those "
           "over the river and formed them beside the men of the smaller (3.113.2; Livy 22.45.5-6). ")
FORDS = ("Polybius 3.113.6: Hannibal crossed the stream in two places; Goldsworthy (p. 207) reads two columns and suggests the Libyans made the "
         "second, upstream; Lazenby (p. 80) two fords. Where the fords were, and which bodies took which, no source says: drawn on today's river "
         "below and above Hannibal's camp, the left of his line by the lower ford, the right by the upper. ")
WHO_R = 'Polybius 3.113.1-3: just after sunrise Varro moved the army out of both camps, crossed with the men of the larger and formed them beside those of the smaller, facing south. Livy 22.45.5-6.'
WHO_C = 'Polybius 3.113.6: Hannibal sent the slingers and spearmen over the river first and placed them in front; then he led the rest out of camp, crossed the stream in two places and drew them up opposite the enemy. Livy 22.46.1.'

# new positions: pos_id, unit, phase, lat, lon, prec, activity, place, basis, wording, pages
POS = [
    ('PW-CN37', 'PW-CN-RCAV', 'A', LARGER, 3000, 'In the larger camp at sunrise', 'The larger Roman camp, on the left bank of the Ofanto', CAMPS + WHICH_R, WHO_R, 'S196 3.110.8-10, 3.113.1-3; S227 22.45.5-6 (S202 p. 145); S226 pp. 78-79'),
    ('PW-CN38', 'PW-CN-RINF', 'A', LARGER, 3000, 'In the larger camp at sunrise', 'The larger Roman camp, on the left bank of the Ofanto', CAMPS + WHICH_R, WHO_R, 'S196 3.110.8-10, 3.113.1-3; S227 22.45.5-6 (S202 p. 145); S226 pp. 78-79'),
    ('PW-CN39', 'PW-CN-RLT', 'A', LARGER, 3000, 'In the larger camp at sunrise', 'The larger Roman camp, on the left bank of the Ofanto', CAMPS + WHICH_R, WHO_R, 'S196 3.110.8-10, 3.113.1-3; S227 22.45.5-6 (S202 p. 145); S226 pp. 78-79'),
    ('PW-CN40', 'PW-CN-ACAV', 'A', SMALLER, 3000, 'In the smaller camp at sunrise', 'The smaller Roman camp, on the right bank of the Ofanto, east of the ford', CAMPS + WHICH_R + 'Drawn in the smaller camp because its place in the line, the left wing, is the nearer to it.', WHO_R, 'S196 3.110.10, 3.113.1-4; S227 22.45.6-7 (S202 p. 145); S226 pp. 78-79'),
] + [(pid, u, 'A', HCAMP, 3000, 'In Hannibal\'s camp at sunrise', "Hannibal's camp, on the left bank of the Ofanto", CAMPS, WHO_C, 'S196 3.111.11, 3.113.6; S227 22.46.1 (S202 p. 145); S226 p. 78; S199 p. 207')
     for pid, u in (('PW-CN41', 'PW-CN-CLT'), ('PW-CN42', 'PW-CN-HCAV'), ('PW-CN43', 'PW-CN-LIBL'), ('PW-CN44', 'PW-CN-CEN'), ('PW-CN45', 'PW-CN-LIBR'), ('PW-CN46', 'PW-CN-NUM'))] + [
    (pid, u, 'B', at, 1500, act, place, FORDS + CAMPS, WHO_C, 'S196 3.113.6; S227 22.46.1 (S202 p. 145); S226 p. 80; S199 p. 207')
    for pid, u, at, act, place in (
        ('PW-CN47', 'PW-CN-HCAV', CLOW, 'Over the river by the lower ford, in column', 'Just over the Ofanto, below Hannibal\'s camp'),
        ('PW-CN48', 'PW-CN-LIBL', CLOW, 'Over the river by the lower ford, in column', 'Just over the Ofanto, below Hannibal\'s camp'),
        ('PW-CN49', 'PW-CN-CEN', CLOW, 'Over the river by the lower ford, in column', 'Just over the Ofanto, below Hannibal\'s camp'),
        ('PW-CN50', 'PW-CN-LIBR', CUP, 'Over the river by the upper ford, in column', 'Just over the Ofanto, above Hannibal\'s camp'),
        ('PW-CN51', 'PW-CN-NUM', CUP, 'Over the river by the upper ford, in column', 'Just over the Ofanto, above Hannibal\'s camp'))]

# existing rows: new phase spans, places and texts
PHASES = {'PW-CN01': 'B', 'PW-CN02': 'B', 'PW-CN03': 'B', 'PW-CN04': 'B', 'PW-CN05': 'A', 'PW-CN06': 'B'}
FLIGHT = (41.2350, 16.1300)   # the allied horse on the way to Venusia (about 45 km south-west of the field)
CHASE = (41.2560, 16.1480)    # the Numidians behind them
MOVED = {
    'PW-CN29': dict(lat=FLIGHT[0], lon=FLIGHT[1], activity='Fleeing toward Venusia, the Numidians at their heels',
                    place_description='South of the field, on the way to Venusia (modern Venosa), about 45 km to the south-west',
                    add=(" C-9 (6 Dec 2026, CN4): moved from the plain north-east of the field (41.3085 N, 16.16 E) to a place on the way to Venusia, "
                         "about 7 km south of the field, so the retreat is drawn toward the town Varro reached (Polybius 3.116.13; Livy 22.49.14). "
                         "Which way they rode is not told: drawn east and south of the hill of Cannae, clear of the Carthaginian line.")),
    'PW-CN30': dict(lat=CHASE[0], lon=CHASE[1], activity='In pursuit of the allied horse, off the field',
                    place_description='South of the field, behind the fleeing allied horse',
                    add=(" C-9 (6 Dec 2026, CN5): moved from the plain north-east of the field (41.306 N, 16.156 E) to follow the allied horse toward "
                         "Venusia: Hasdrubal left the pursuit to them (Polybius 3.116.7; Lazenby p. 84; Goldsworthy p. 212). Drawn behind the "
                         "fugitives' line; no source gives the way.")),
}

ROUTES = [  # route_id, unit, from, to, waypoints, method, basis, wording, retreat
    ('RPW-CN1', 'PW-CN-RCAV', 'PW-CN37', 'PW-CN01', [RFORD, (41.3110, 16.1500), (41.3050, 16.1370)], '',
     'From the larger camp over the river by the ford west of the smaller camp, then up the right bank to the place by the river; no source gives the way.', WHO_R, False),
    ('RPW-CN2', 'PW-CN-RINF', 'PW-CN38', 'PW-CN02', [RFORD, (41.3105, 16.1490)], '',
     'From the larger camp over the river by the ford west of the smaller camp, then into line between the river and the hill of Cannae; no source gives the way.', WHO_R, False),
    ('RPW-CN3', 'PW-CN-RLT', 'PW-CN39', 'PW-CN03', [RFORD, (41.3100, 16.1500)], '',
     'From the larger camp over the river by the ford, then out in front of the whole army; no source gives the way.', WHO_R + ' 3.113.4: the light troops in front of the whole force.', False),
    ('RPW-CN4', 'PW-CN-ACAV', 'PW-CN40', 'PW-CN04', [(41.3030, 16.1545)], 'straight',
     'A short line (about 1.8 km) from the smaller camp to the left wing, below the hill of Cannae; no source gives the way.', WHO_R, False),
    ('RPW-CN5', 'PW-CN-CLT', 'PW-CN41', 'PW-CN06', [FLOW], '',
     'From Hannibal\'s camp over the river by the lower ford and out in front of the place where the line will form; no source gives the way or the ford.', WHO_C, False),
] + [(rid, u, a, b, [ford], '', 'From Hannibal\'s camp to the %s ford and over the river; which bodies took which ford is not said.' % w, WHO_C, False)
     for rid, u, a, b, ford, w in (('RPW-CN6', 'PW-CN-HCAV', 'PW-CN42', 'PW-CN47', FLOW, 'lower'), ('RPW-CN7', 'PW-CN-LIBL', 'PW-CN43', 'PW-CN48', FLOW, 'lower'),
                                   ('RPW-CN8', 'PW-CN-CEN', 'PW-CN44', 'PW-CN49', FLOW, 'lower'), ('RPW-CN9', 'PW-CN-LIBR', 'PW-CN45', 'PW-CN50', FUP, 'upper'),
                                   ('RPW-CN10', 'PW-CN-NUM', 'PW-CN46', 'PW-CN51', FUP, 'upper'))] + [
    ('RPW-CN11', 'PW-CN-ACAV', 'PW-CN22', 'PW-CN29', [(41.3005, 16.1580), (41.2880, 16.1680), (41.2650, 16.1620), (41.2480, 16.1440)], '',
     'East, away from Hasdrubal\'s horse coming from the river, round the hill of Cannae and south-west toward Venusia, clear of the Carthaginian line; no source gives the way.',
     'Polybius 3.116.6: seeing Hasdrubal coming, the allied horse broke and fled. 3.116.12-13: the Numidians killed most and unhorsed others; a few escaped to Venusia, Varro among them. Livy 22.49.14: Varro reached Venusia with some seventy horsemen.', True),
    ('RPW-CN12', 'PW-CN-NUM', 'PW-CN23', 'PW-CN30', [(41.2905, 16.1520), (41.2780, 16.1600), (41.2640, 16.1560)], '',
     'After the fleeing allied horse, on the inside of their line; no source gives the way.',
     'Polybius 3.116.7: Hasdrubal left the Numidians to deal with the fleeing horse. 3.116.12: following them up, the Numidians killed most and unhorsed others. Livy 22.48.5.', False),
]

ENDS = {  # track: end_state, end_into, end_event, end_text, end_sources
    'PW-CN-RLT': ('merges', 'PW-CN-RINF', None,
        "Their skirmish done, the light troops go back through the gaps between the maniples into the mass of the foot, and no source mentions "
        "them again (Polybius 3.115.4; Lazenby p. 83; Goldsworthy p. 208). O'Connell (p. 157) thinks they crowded the rear of the army, where "
        "Hasdrubal's charges later fell on them.", 'S196; S226; S199'),
    'PW-CN-ACAV': ('retreats', None, None,
        "Seeing Hasdrubal's horse coming, the allied horse break and flee before the charge. The Numidians pursue, kill most and unhorse others. "
        "Varro reaches Venusia, about 45 km to the south-west, with seventy horse; about three hundred of the allies reach other towns "
        "(Polybius 3.116.6, 3.116.12-13, 3.117.2; Livy 22.49.14). Which way they rode is not told: drawn round the hill of Cannae toward Venusia.",
        'S196; S227; S226; S199'),
    'PW-CN-NUM': ('leaves', None, None,
        "Not beaten: Hasdrubal leaves the pursuit of the allied horse to the Numidians, who ride after them, killing most and unhorsing others "
        "(Polybius 3.116.7, 3.116.12; Livy 22.48.5; Lazenby p. 84; Goldsworthy p. 212). Later they bring in about two thousand fugitive horsemen "
        "from the strongholds round about (Polybius 3.117.12).", 'S196; S227; S226; S199'),
    'PW-CN-RGD': ('destroyed', None, 'PWC-81',
        "Hannibal, victorious everywhere, comes to the help of his camp's guard, drives the ten thousand back and shuts them in their own camp: "
        "two thousand killed, the rest taken (Polybius 3.117.10-11). Lazenby (p. 84) counts about 8,000 taken there. Livy has the camps surrender "
        "the next day (22.52.1-4), and Goldsworthy (p. 213) about 17,000 surrender in both camps.", 'S196; S227; S226; S199'),
}
TRACK_ROWS = {  # the new rows in each track's order
    'PW-CN-RCAV': ['PW-CN37', 'PW-CN01'], 'PW-CN-RINF': ['PW-CN38', 'PW-CN02'], 'PW-CN-RLT': ['PW-CN39', 'PW-CN03'], 'PW-CN-ACAV': ['PW-CN40', 'PW-CN04'],
    'PW-CN-CLT': ['PW-CN41', 'PW-CN06'], 'PW-CN-HCAV': ['PW-CN42', 'PW-CN47', 'PW-CN07'], 'PW-CN-LIBL': ['PW-CN43', 'PW-CN48', 'PW-CN08'],
    'PW-CN-CEN': ['PW-CN44', 'PW-CN49', 'PW-CN09'], 'PW-CN-LIBR': ['PW-CN45', 'PW-CN50', 'PW-CN10'], 'PW-CN-NUM': ['PW-CN46', 'PW-CN51', 'PW-CN11'],
}

NEW_PHASES = [  # phase_id, n, label, text, basis
    (PH['A'], 1, 'Sunrise: in the camps',
     "It is Varro's day of command. Just after sunrise he orders the army out of both Roman camps: two thirds of it are in the larger camp on "
     "the left bank, a third in the smaller, across the river east of the ford. Ten thousand foot stay in the larger camp with orders to fall on "
     "Hannibal's camp during the battle. Hannibal's army is in its camp on the left bank, south-west of the larger Roman camp.",
     "Polybius 3.110.8-11, 3.111.11, 3.113.1, 3.117.8; Livy 22.45.5. Where the camps were is not known: they are labels set from Polybius's "
     "distances (Lazenby pp. 78-79)."),
    (PH['B'], 2, 'Out of the camps and over the river',
     "Varro leads the men of the larger camp over the river and forms them beside the troops from the smaller camp, the whole army facing south, "
     "the light troops out in front. Hannibal sends his slingers and spearmen over the river first and places them in front, then leads the rest "
     "of his army out of camp and over the river at two places.",
     "Polybius 3.113.1-6; Livy 22.45.5-46.1. Where the fords were, and which bodies took which, is not said: they are drawn on today's river "
     "(Goldsworthy p. 207 reads two columns, the Libyans perhaps the second)."),
]
PH1 = ('The lines formed',
       "Hannibal's columns form opposite the Romans: the Iberian and Celtic horse by the river, half his Libyans, the Iberians and Celts, the other "
       "Libyans, and the Numidians on the right. Facing them, the Roman cavalry stands by the river on the right, the foot in deep, close maniples, "
       "and the allied cavalry on the left.",
       "Polybius 3.113.3-7, 3.114.5-8; Livy 22.45.6-46.9. The river's course that day is unknown (PWH-04).")
PH3_TEXT = ("The light troops skirmish on even terms, then go back through the gaps between the companies, and the heavy infantry take their "
            "place. By the river the Iberian and Celtic horse meet the Roman cavalry in a space too narrow to wheel: the men dismount and fight "
            "hand to hand, and most of the Romans are killed.")
PH3_BASIS = ("Polybius 3.115.1-4; Livy 22.47.1-3; Lazenby p. 83; Goldsworthy p. 208. The ten thousand Romans left in camp attack Hannibal's camp "
             "as the battle begins (3.117.10).")

NEW_EVENTS = [  # event_id, phase, name, label, summary, pos_ids
    ('PWE-CN0A', 'A', 'In the camps at sunrise', 'The camps',
     "Varro, in command for the day, orders the army out of both Roman camps just after sunrise. Ten thousand foot stay in the larger camp to fall "
     "on Hannibal's camp. Hannibal's army is in its camp on the same bank as the larger Roman camp.",
     ['PW-CN37', 'PW-CN38', 'PW-CN39', 'PW-CN40', 'PW-CN05', 'PW-CN41', 'PW-CN42', 'PW-CN43', 'PW-CN44', 'PW-CN45', 'PW-CN46']),
    ('PWE-CN0B', 'B', 'Over the river', 'Over the river',
     "The Romans of the larger camp cross the Aufidus and form beside those of the smaller camp, facing south, the light troops in front. Hannibal "
     "sends his slingers and spearmen over first, then brings the rest out and over the river at two places.",
     ['PW-CN01', 'PW-CN02', 'PW-CN03', 'PW-CN04', 'PW-CN06', 'PW-CN47', 'PW-CN48', 'PW-CN49', 'PW-CN50', 'PW-CN51']),
]
EV1 = ('The lines formed', "Hannibal's columns form facing north, opposite the Romans, with about 10,000 horse and a little over 40,000 foot "
       "against some 80,000 foot and 6,000 horse.", ['PW-CN07', 'PW-CN08', 'PW-CN09', 'PW-CN10', 'PW-CN11'])

CLASH = dict(clash_id='PWC-81', playback_id=PB, event_id='PWE-CN7', kind='fight', won_by='CAR', result_method='stated',
             result=("Hannibal, victorious in every part of the field, comes to the help of the guard of his camp, routs the ten thousand who attacked "
                     "it and shuts them in their own camp; he kills two thousand and takes the rest (Polybius 3.117.10-11)."),
             captured='About 8,000 men (Polybius 3.117.11, as Lazenby p. 84 counts)', captured_by='CAR',
             place='The larger Roman camp, on the left bank', lat=LARGER[0], lon=LARGER[1], coord_source='estimate', coord_precision_m=3000,
             coordinate_basis="At the camp guard's place in the last phase (PW-CN36), the camp's label, set from Polybius's distances; the site is not known",
             coordinate_confidence='low', overall_confidence='low', source_ids='S196; S226; S227; S199',
             notes=("Pages: Polybius 3.117.7-11; Lazenby, Hannibal's War, pp. 79, 84; Livy 22.52.1-4 (Penguin p. 152: the camps surrendered the next "
                    "day); Goldsworthy p. 213. Added by C-9 (Morgan, 6 Dec 2026: \"Captured\") so that the camp guard can end as destroyed, its box "
                    "reading \"Captured\"; on a battle page the row draws nothing."),
             review_status="Added by Claude (Opus 5.5) in C-9 at Morgan's word (\"Captured\"), 6 Dec 2026")

KF = [  # at, centre, scale_km, ease_seconds, what
    ('phase:1', '41.305, 16.134', 2, 3,
     "CN1: the page opens centred on the field at 2 km, with the three camps and the river in view, the armies still in camp (Morgan's opening for the land battles)"),
    ('phase:2+10', '41.303, 16.134', 1, 28,
     'CN1: as the armies come out of the camps, cross and form (phases 2 and 3), the camera eases in slowly to 1 km and holds through the battle'),
    ('phase:8', '41.302, 16.138; 41.235, 16.130', 2, 6,
     'CN1, CN4, CN5: from the cavalry\'s closing of the ring the camera eases out to 2 km, so the start of the pursuit and the retreat line toward Venusia stay in view'),
]


def main():
    wb = openpyxl.load_workbook(W)

    def heads(ws): return {c.value: i + 1 for i, c in enumerate(ws[1]) if c.value}

    def find(ws, H, key, val):
        return next((r for r in range(2, ws.max_row + 1) if ws.cell(r, H[key]).value == val), None)

    def put_row(ws, H, r, vals):
        for k, v in vals.items():
            if k in H: ws.cell(r, H[k]).value = v

    def note(ws, H, r, col, add):
        v = ws.cell(r, H[col]).value or ''
        if add.strip() not in v: ws.cell(r, H[col]).value = (v + ' ' + add.strip()).strip()

    # Phases: two new ones before the old phase 1; renumber
    ws = wb['Phases']; H = heads(ws)
    for pid, n, label, txt, basis in NEW_PHASES:
        r = find(ws, H, 'phase_id', pid)
        if r is None:
            r = max(x for x in range(2, ws.max_row + 1) if ws.cell(x, H['battle_id']).value == 'CANNAE') + 1; ws.insert_rows(r)
        put_row(ws, H, r, {'phase_id': pid, 'battle_id': 'CANNAE', 'label': label, 'text': txt, 'basis': basis, 'n': n,
                           'source_ids': 'S196; S227; S226; S199', 'notes': WHO + ' (CN2: the armies out of camp and into line).'})
    for i in range(1, 8):
        r = find(ws, H, 'phase_id', 'PH-PW-CN%d' % i); ws.cell(r, H['n']).value = i + 2
    r = find(ws, H, 'phase_id', 'PH-PW-CN1'); put_row(ws, H, r, {'label': PH1[0], 'text': PH1[1], 'basis': PH1[2]})
    r = find(ws, H, 'phase_id', 'PH-PW-CN3'); put_row(ws, H, r, {'text': PH3_TEXT, 'basis': PH3_BASIS})
    print('Phases: PH-PW-CN0A, CN0B added; CN1 to CN7 renumbered 3 to 9; CN1 and CN3 texts')

    # Positions
    ws = wb['Positions']; H = heads(ws)
    for (pid, unit, ph, (lat, lon), prec, act, place, basis, wording, pages) in POS:
        r = find(ws, H, 'pos_id', pid) or ws.max_row + 1
        vals = {'pos_id': pid, 'campaign_id': 'PUN2', 'battle_id': 'CANNAE', 'unit_id': unit, 'time_basis': TB, 'activity': act,
                'place_description': place, 'geometry': 'point', 'lat': lat, 'lon': lon, 'coord_source': 'estimate', 'coord_precision_m': prec,
                'coordinate_basis': 'Drawn for the playback. ' + basis, 'coordinate_confidence': 'low', 'source_ids': 'S196; S227; S226; S199',
                'source_wording': wording, 'position_method': 'inferred', 'overall_confidence': 'low', 'review_status': 'Needs review',
                'reviewer_notes': WHO + ' (CN2); written from the pages read on the Mac.', 'source_pages': pages,
                'cross_checked_by': 'S226 pp. 78-80; S199 pp. 204-207', 'phase_from': PH[ph], 'phase_to': PH[ph], 'date_precision': 'day'}
        vals['unit_name'] = '=INDEX(Units!$B:$B,MATCH(D%d,Units!$A:$A,0))' % r
        vals['side'] = '=INDEX(Units!$D:$D,MATCH(D%d,Units!$A:$A,0))' % r
        vals['map_link'] = '=IF(O%d="","",HYPERLINK("https://www.openstreetmap.org/?mlat="&O%d&"&mlon="&P%d&"#map=13/"&O%d&"/"&P%d,"Open map"))' % ((r,) * 5)
        put_row(ws, H, r, vals)
    for pid, ph in PHASES.items():
        r = find(ws, H, 'pos_id', pid); ws.cell(r, H['phase_from']).value = PH[ph]
        note(ws, H, r, 'reviewer_notes', 'C-9 (6 Dec 2026, CN2): from phase %s, the armies out of camp and into line.' % ('1' if ph == 'A' else '2'))
    r = find(ws, H, 'pos_id', 'PW-CN14'); ws.cell(r, H['phase_to']).value = 'PH-PW-CN3'
    note(ws, H, r, 'reviewer_notes', 'C-9 (6 Dec 2026, CN3; Morgan: "(a) Merge into the foot"): the last row of the light troops, who merge into the foot after this phase.')
    for pid, v in MOVED.items():
        r = find(ws, H, 'pos_id', pid)
        put_row(ws, H, r, {k: v[k] for k in ('lat', 'lon', 'activity', 'place_description')})
        note(ws, H, r, 'coordinate_basis', v['add'])
        note(ws, H, r, 'reviewer_notes', 'C-9 (6 Dec 2026): moved; see the basis.')
    r = find(ws, H, 'pos_id', 'PW-CN29')
    ws.cell(r, H['source_pages']).value = 'S196 3.113.4, 3.116.5-6, 3.116.12-13, 3.117.2; S227 22.45.7, 22.48.1-5, 22.49.14 (S202 p. 149); S226 p. 84; S199 p. 212'
    r = find(ws, H, 'pos_id', 'PW-CN30')
    ws.cell(r, H['source_pages']).value = 'S196 3.116.7, 3.116.12, 3.117.12; S227 22.48.5 (S202 p. 148); S226 p. 84; S199 p. 212'
    print('Positions: 15 added (PW-CN37 to 51); 6 to new phases; CN14 to phase 5; CN29, CN30 moved')

    # Routes
    ws = wb['Routes']; H = heads(ws)
    for rid, unit, a, b, wp, meth, basis, wording, ret in ROUTES:
        r = find(ws, H, 'route_id', rid) or ws.max_row + 1
        put_row(ws, H, r, {'route_id': rid, 'campaign_id': 'PUN2', 'battle_id': 'CANNAE', 'unit_id': unit, 'kind': 'land', 'from_pos_id': a,
                           'to_pos_id': b, 'waypoints (lat, lon; ...)': '; '.join('%.4f, %.4f' % p for p in wp),
                           'source_ids': 'S196; S227; S226; S199', 'source_wording': wording, 'confidence': 'low', 'playback': 'yes',
                           'retreat': 'yes' if ret else None, 'route_method': meth or None, 'route_basis': basis,
                           'notes': 'Drawn for the playback (C-9, 6 Dec 2026; CN2, CN4, CN5) on today\'s river and ground. Inferred, low.'})
    print('Routes: RPW-CN1 to RPW-CN12')

    # Tracks
    ws = wb['Tracks']; H = heads(ws)
    def trow(tid): return next(x for x in range(2, ws.max_row + 1) if ws.cell(x, H['playback_id']).value == PB and ws.cell(x, H['track_id']).value == tid)
    for tid, first in TRACK_ROWS.items():
        r = trow(tid); rows = [x.strip() for x in ws.cell(r, H['rows']).value.split(';')]
        rows = first + [x for x in rows if x not in first]
        ws.cell(r, H['rows']).value = '; '.join(rows)
    for tid, (st, into, ev, txt, src) in ENDS.items():
        r = trow(tid); put_row(ws, H, r, {'end_state': st, 'end_into': into, 'end_event': ev, 'end_text': txt, 'end_sources': src})
        if st == 'leaves': ws.cell(r, H['end_approved']).value = 'Morgan, 6 Dec 2026 (C-9, CN5: the Numidians "leaves, in pursuit")'
    print('Tracks: rows of 10 tracks; RLT merges, ACAV retreats, NUM leaves, RGD destroyed (captured)')

    # Events
    ws = wb['Events']; H = heads(ws)
    for eid, ph, name, label, summ, ids in NEW_EVENTS:
        r = find(ws, H, 'event_id', eid)
        if r is None:
            r = find(ws, H, 'event_id', 'PWE-CN1'); ws.insert_rows(r)
        put_row(ws, H, r, {'event_id': eid, 'campaign_id': 'PUN2', 'battle_id': 'CANNAE', 'time_earliest': '-0215-08-02', 'time_latest': '-0215-08-02',
                           'name': name, 'summary': summ, 'pos_ids': '; '.join(ids), 'source_ids': 'S196; S227; S226; S199', 'timeline': 'name',
                           'playback_label': label, 'phase_from': PH[ph], 'date_precision': 'day', 'notes': WHO + ' (CN2).'})
    r = find(ws, H, 'event_id', 'PWE-CN1')
    put_row(ws, H, r, {'name': EV1[0], 'summary': EV1[1], 'pos_ids': '; '.join(EV1[2])})
    print('Events: PWE-CN0A, PWE-CN0B added; PWE-CN1')

    # Clashes
    ws = wb['Clashes']; H = heads(ws)
    r = find(ws, H, 'clash_id', 'PWC-81') or ws.max_row + 1
    put_row(ws, H, r, CLASH)
    print('Clashes: PWC-81')

    # Playbacks: two more phases on the clock; the opening text
    ws = wb['Playbacks']; H = heads(ws)
    r = find(ws, H, 'playback_id', PB)
    ws.cell(r, H['time_end']).value = '-0215-08-02 09:00'
    ws.cell(r, H['opening_text']).value = ws.cell(r, H['opening_text']).value.replace('told in seven phases', 'told in nine phases, from the camps at sunrise')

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
    for x in range(ws.max_row, 1, -1):   # a fourth keyframe tried on the branch (back in to 1 km at phase 9) is not kept: it was reached only as the page ended
        if ws.cell(x, H['playback_id']).value == PB and str(ws.cell(x, H['setting']).value or '').startswith('camera.keyframes.4.'): ws.delete_rows(x)
    print('Playback settings: %d keyframes; Playbacks: time_end, opening text' % len(KF))
    wb.save(W)


if __name__ == '__main__':
    main()
