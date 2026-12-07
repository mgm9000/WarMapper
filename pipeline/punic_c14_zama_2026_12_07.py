"""C-14 of the Chapter 2 map review (claude/punic-wars-map-review-ch2-prompts.md): `zama`, ZA1, and the armies out of their camps.
Safe to run any number of times: rows are found by id; new rows are added once; cells are set to the same values each time.

  python3 pipeline/punic_c14_zama_2026_12_07.py
  python3 tools/export_battles.py && python3 tools/build.py

Read first, on Morgan's Mac: Polybius 15.5-16 (Paton, the Complete Histories, which prints no section numbers; sections as Lazenby cites
them); Livy 30.29-35 (Penguin pp. 653-663, PDF = printed + 2); Lazenby, Hannibal's War, pp. 217-220 (PDF = printed + 30); Goldsworthy,
The Punic Wars, pp. 301-302 (PDF = printed + 4). Perseus for the chapter of the thirty stades (15.6).

What they say, for the opening:
  - Scipio camped by a town Polybius's manuscripts call Margaron and Livy Naraggara, in a good place with water within a javelin's throw
    (Polybius 15.5.14 as Lazenby p. 219 cites it; Livy 30.29; Goldsworthy p. 302).
  - Hannibal came up and camped on a hill not more than thirty stades away, convenient but short of water (Polybius 15.6.1-2; Livy 30.29:
    four miles; Goldsworthy p. 302: just under four miles; Lazenby p. 219: about five kilometres).
  - The generals met between the camps the next day (15.6.3); on the day after, at daybreak, both led their armies out (Polybius 15.9.2;
    Livy 30.32; Lazenby p. 220; Goldsworthy p. 302: "on the second day the armies marched out to fight", no days of skirmishing).
  - No source gives the order of march out of either camp, the way, or how long forming took.
  - Lazenby (p. 219) suggests Scipio's camp on the hill of Koudiat el Behaina, which has a spring, and Hannibal's on Koudiat Bougrine, about
    5.5 km SOUTH-EAST of it. The page's camps are labels about 5.5 km apart, Hannibal's a little north of east (PWH-01, PWG-28). Not changed:
    reported to Morgan (D-96).

Built, as at Cannae (C-9), with Morgan's opening convention for the land battles:
  phase 1 (PH-PW-ZA0A), daybreak: every body in its camp, at the camp labels;
  phase 2 (PH-PW-ZA0B), out of the camps: every body in column, part of the way from its camp to its place in the line;
  phase 3 (the old phase 1, PH-PW-ZA1), the lines formed. The old phases 2 to 7 are now 4 to 9.
All new rows inferred, low. No routes: the ground between the camps is open on the illustration.

ZA1, the camera plan. The prompt asked 5 km, easing to 2 km. Screenshots at 1440 by 900 showed the lines about 180 px across at 2 km, the
symbols on top of each other; the camps are 5.5 km apart, so both fit at 1 km (the map is about 12 by 8 km at a 1 km bar with the pane open).
Morgan (7 Dec 2026, one question card, with pictures of both): "B: 2 km, then 1 km". So: open at 2 km on both camps; ease in to 1 km as the
armies come out and form; at the pursuit (now phase 5) and the return (now phase 9) the view keeps the pursuers and the field together (1 km
holds them; the pursuit stands 3.6 km from the field, so no widening is needed). `groups` 0.004 as at the Trebia and the Metaurus, so a
phone shows bodies, not one symbol a side, at the 2 km opening. Morgan also kept the two new phases ("Two phases, as built").
No rating raised. Only `zama` changes (and the Next-link time on `pw2-africa`, which follows the page's clock).
"""
import os, openpyxl
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W = os.path.join(ROOT, 'data', 'WarMapper battle data', 'Punic Wars.xlsx')
PB, BID = 'zama', 'ZAMA'
WHO = 'Added by Claude (Opus 5.5) in C-14, 7 Dec 2026'
WHY = "Morgan's map review of Chapter 2 (ZA1) and his opening convention for the land battles; C-14 (7 Dec 2026)"
SRC = 'S196; S227; S226; S199'
TB = ("Polybius has both armies led out at daybreak (15.9.2), the day after the generals met. No other time of day is in any source read, "
      "so the row is placed by phase, in the order Polybius and Livy tell it (SR-45).")
PH = {'A': 'PH-PW-ZA0A', 'B': 'PH-PW-ZA0B'}
SCAMP, HCAMP = (36.13229, 8.64941), (36.13951, 8.71059)   # the page's two camp labels (illustration), about 5.5 km apart

CAMPS = ("Drawn for the playback. The camps are the page's two labels, set about 30 stades (some 5.5 km) apart on the illustrated field, as "
         "Polybius has them (15.6.2; Livy 30.29: four miles; Goldsworthy p. 302: just under four miles). No site of either is known (PWH-01, "
         "PWG-28). Lazenby (S226 p. 219) suggests the hill of Koudiat el Behaina, with a spring, for Scipio's camp and Koudiat Bougrine, about "
         "5.5 km south-east of it, for Hannibal's; the labels are not set there (D-96). The whole army is drawn in one camp a side: no source "
         "speaks of a second camp. ")
COLUMN = ("Drawn for the playback. No source gives the order of march out of either camp, the way, or how long the armies took to form: each "
          "body is drawn in column about three fifths of the way from its camp to its place in the line, on open ground. " )
WHO_R = ("Polybius 15.5.14 (as Lazenby p. 219 cites it): Scipio camped at a town called Margaron, in a good place with water within a javelin's "
         "throw. 15.9.2: the day after the meeting, at daybreak, both generals led their armies out. Livy 30.29 (Naraggara), 30.32.")
WHO_C = ("Polybius 15.6.1-2: Hannibal broke camp and came within not more than thirty stades of the Romans, camping on a hill that suited him "
         "but lay too far from water. 15.9.2: at daybreak both led their armies out. Livy 30.29 (a hill four miles off), 30.32.")
WHO_M = ("Polybius 15.9.2: at daybreak both generals led their armies out. Livy 30.32: the next day the two armies advanced to battle. "
         "Goldsworthy p. 302: on the second day the armies marched out to fight.")
PAGES_R = 'S196 15.5.14, 15.9.2; S227 30.29, 30.32 (S202 pp. 654, 658-659); S226 p. 219; S199 p. 302'
PAGES_C = 'S196 15.6.1-2, 15.9.2; S227 30.29, 30.32 (S202 pp. 654, 658-659); S226 p. 219; S199 p. 302'
PAGES_M = 'S196 15.9.2; S227 30.32 (S202 pp. 658-659); S226 p. 220; S199 p. 302'

ROM = ['PW-ZA-LAEL', 'PW-ZA-MAS', 'PW-ZA-VEL', 'PW-ZA-HAS', 'PW-ZA-PRL', 'PW-ZA-PRR', 'PW-ZA-TRL', 'PW-ZA-TRR']
CAR = ['PW-ZA-ELE', 'PW-ZA-ELL', 'PW-ZA-ELR', 'PW-ZA-MER', 'PW-ZA-LIBC', 'PW-ZA-VET', 'PW-ZA-CCAV', 'PW-ZA-NUM']
FIRST = {  # each body's row in the formed lines (the old phase 1)
    'PW-ZA-LAEL': 'PW-ZA01', 'PW-ZA-MAS': 'PW-ZA02', 'PW-ZA-VEL': 'PW-ZA03', 'PW-ZA-HAS': 'PW-ZA04', 'PW-ZA-PRL': 'PW-ZA05',
    'PW-ZA-PRR': 'PW-ZA06', 'PW-ZA-TRL': 'PW-ZA07', 'PW-ZA-TRR': 'PW-ZA08', 'PW-ZA-ELE': 'PW-ZA09', 'PW-ZA-MER': 'PW-ZA10',
    'PW-ZA-LIBC': 'PW-ZA11', 'PW-ZA-VET': 'PW-ZA12', 'PW-ZA-CCAV': 'PW-ZA13', 'PW-ZA-NUM': 'PW-ZA14', 'PW-ZA-ELL': 'PW-ZA43',
    'PW-ZA-ELR': 'PW-ZA45'}
F = 0.6   # how far along from camp to line the columns stand in phase 2

# ids: camps PW-ZA48 to 63, columns PW-ZA64 to 79 (Roman bodies first, then Carthaginian, in the order above)
CAMP_ID = {u: 'PW-ZA%02d' % (48 + i) for i, u in enumerate(ROM + CAR)}
COL_ID = {u: 'PW-ZA%02d' % (64 + i) for i, u in enumerate(ROM + CAR)}

NEW_PHASES = [  # phase_id, n, label, text, basis
    (PH['A'], 1, 'Daybreak: in the camps',
     "The day after the two generals met between the armies. Scipio's army is in its camp by a town Polybius calls Margaron and Livy "
     "Naraggara, with water close by; Masinissa and his Numidians have joined him. Hannibal's army is on a hill about thirty stades off, "
     "short of water. At daybreak both generals lead their armies out.",
     "Polybius 15.5.14, 15.6.1-3, 15.9.2; Livy 30.29, 30.32; Lazenby pp. 218-220; Goldsworthy p. 302. Where the camps were is not known: "
     "they are labels set about 30 stades apart on the illustrated field (PWH-01, PWG-28)."),
    (PH['B'], 2, 'Out of the camps',
     "Both armies march out of their camps toward each other, with no days of skirmishing first. No source gives the order of march: the "
     "bodies are drawn in column between their camps and the places where their lines will stand.",
     "Polybius 15.9.2; Livy 30.32; Goldsworthy p. 302. The order of march and the way are drawn for this playback."),
]
PH1_LABEL = 'The armies form'

NEW_EVENTS = [  # event_id, phase, name, label, summary
    ('PWE-ZA0A', 'A', 'In the camps at daybreak', 'The camps',
     "Scipio's camp has water close by; Hannibal's, on a hill about thirty stades off, is short of it. At daybreak, the day after the "
     "generals' meeting, both lead their armies out."),
    ('PWE-ZA0B', 'B', 'Out of the camps', 'Out of camp',
     "Both armies march out toward each other. No source says in what order: the bodies are drawn in column on the way to their places."),
]

KF = [  # at, centre, scale_km, ease_seconds, what
    ('phase:1', '36.13229, 8.64941; 36.13951, 8.71059', 2, 3,
     "ZA1: the page opens on the field at 2 km with both camps in view, the armies still in camp (Morgan's opening for the land battles)"),
    ('phase:2+10', '36.135, 8.686', 1, 28,
     'ZA1: as the armies come out of the camps and form (phases 2 and 3), the camera eases in slowly to 1 km and holds on the field'),
    ('phase:5', '36.135, 8.676; 36.135, 8.720', 1, 6,
     "ZA1: as the elephants are driven down the lanes and both Roman wings ride off in pursuit, the view keeps the field and the pursuit "
     "together (at 1 km it holds both: the camera widens only if they do not fit)"),
    ('phase:9', '36.135, 8.676; 36.135, 8.720', 1, 4,
     "ZA1: as Laelius and Masinissa come back from the pursuit onto the veterans' rear, the view keeps the field and the way they come back"),
]


def main():
    wb = openpyxl.load_workbook(W)

    def heads(ws): return {c.value: i + 1 for i, c in enumerate(ws[1]) if c.value}

    def find(ws, H, key, val):
        return next((r for r in range(2, ws.max_row + 1) if ws.cell(r, H[key]).value == val), None)

    def put_row(ws, H, r, vals):
        for k, v in vals.items():
            if k in H: ws.cell(r, H[k]).value = v

    # Phases: two new ones before the old phase 1; renumber
    ws = wb['Phases']; H = heads(ws)
    for pid, n, label, txt, basis in NEW_PHASES:
        r = find(ws, H, 'phase_id', pid)
        if r is None:
            r = max(x for x in range(2, ws.max_row + 1) if ws.cell(x, H['battle_id']).value == BID) + 1; ws.insert_rows(r)
        put_row(ws, H, r, {'phase_id': pid, 'battle_id': BID, 'label': label, 'text': txt, 'basis': basis, 'n': n, 'source_ids': SRC,
                           'notes': WHO + ' (the armies out of their camps; Morgan\'s opening convention).'})
    for i in range(1, 8):
        r = find(ws, H, 'phase_id', 'PH-PW-ZA%d' % i); ws.cell(r, H['n']).value = i + 2
    r = find(ws, H, 'phase_id', 'PH-PW-ZA1'); ws.cell(r, H['label']).value = PH1_LABEL
    print('Phases: PH-PW-ZA0A, ZA0B added; ZA1 to ZA7 renumbered 3 to 9; ZA1 label')

    # Positions: where each body's line is in the old phase 1, for the columns
    ws = wb['Positions']; H = heads(ws)
    line = {}
    for u, pid in FIRST.items():
        r = find(ws, H, 'pos_id', pid)
        la, lo = ws.cell(r, H['lat']).value, ws.cell(r, H['lon']).value
        la2, lo2 = ws.cell(r, H['line_end_lat']).value, ws.cell(r, H['line_end_lon']).value
        line[u] = ((la + (la2 if la2 is not None else la)) / 2, (lo + (lo2 if lo2 is not None else lo)) / 2)

    def add(pid, unit, ph, lat, lon, prec, act, place, basis, wording, pages):
        r = find(ws, H, 'pos_id', pid) or ws.max_row + 1
        vals = {'pos_id': pid, 'campaign_id': 'PUN2', 'battle_id': BID, 'unit_id': unit, 'time_basis': TB, 'activity': act,
                'place_description': place, 'geometry': 'point', 'lat': round(lat, 5), 'lon': round(lon, 5), 'line_end_lat': None,
                'line_end_lon': None, 'coord_source': 'estimate', 'coord_precision_m': prec, 'coordinate_basis': basis,
                'coordinate_confidence': 'low', 'source_ids': SRC, 'source_wording': wording, 'position_method': 'inferred',
                'overall_confidence': 'low', 'review_status': 'Needs review',
                'reviewer_notes': WHO + ' (the armies out of their camps); written from the pages read on the Mac.', 'source_pages': pages,
                'cross_checked_by': 'S226 pp. 218-220; S199 p. 302', 'phase_from': PH[ph], 'phase_to': PH[ph], 'date_precision': 'year'}
        vals['unit_name'] = '=INDEX(Units!$B:$B,MATCH(D%d,Units!$A:$A,0))' % r
        vals['side'] = '=INDEX(Units!$D:$D,MATCH(D%d,Units!$A:$A,0))' % r
        vals['map_link'] = '=IF(O%d="","",HYPERLINK("https://www.openstreetmap.org/?mlat="&O%d&"&mlon="&P%d&"#map=13/"&O%d&"/"&P%d,"Open map"))' % ((r,) * 5)
        put_row(ws, H, r, vals)

    for u in ROM + CAR:
        rom = u in ROM
        c = SCAMP if rom else HCAMP
        add(CAMP_ID[u], u, 'A', c[0], c[1], 3000,
            "In Scipio's camp at daybreak" if rom else "In Hannibal's camp at daybreak",
            ("Scipio's camp, by the town Polybius calls Margaron and Livy Naraggara (an illustration: the site is not known)" if rom else
             "Hannibal's camp, on a hill about thirty stades from Scipio's (an illustration: the site is not known)"),
            CAMPS, WHO_R if rom else WHO_C, PAGES_R if rom else PAGES_C)
        t = line[u]
        add(COL_ID[u], u, 'B', c[0] + F * (t[0] - c[0]), c[1] + F * (t[1] - c[1]), 1500, 'Marching out of camp, in column',
            ("Between Scipio's camp and the field (an illustration)" if rom else "Between Hannibal's camp and the field (an illustration)"),
            COLUMN + CAMPS, WHO_M, PAGES_M)
    print('Positions: 32 added (PW-ZA48 to 79)')

    # Tracks: the new rows first
    ws = wb['Tracks']; H = heads(ws)
    for u in ROM + CAR:
        r = next(x for x in range(2, ws.max_row + 1) if ws.cell(x, H['playback_id']).value == PB and ws.cell(x, H['track_id']).value == u)
        rows = [x.strip() for x in ws.cell(r, H['rows']).value.split(';')]
        first = [CAMP_ID[u], COL_ID[u]]
        ws.cell(r, H['rows']).value = '; '.join(first + [x for x in rows if x not in first])
    print('Tracks: rows of 16 tracks')

    # Events
    ws = wb['Events']; H = heads(ws)
    for eid, ph, name, label, summ in NEW_EVENTS:
        r = find(ws, H, 'event_id', eid)
        if r is None:
            r = find(ws, H, 'event_id', 'PWE-ZA1'); ws.insert_rows(r)
        ids = [(CAMP_ID if ph == 'A' else COL_ID)[u] for u in ROM + CAR]
        put_row(ws, H, r, {'event_id': eid, 'campaign_id': 'PUN2', 'battle_id': BID, 'time_earliest': '-0201-01-01',
                           'time_latest': '-0201-12-31', 'name': name, 'summary': summ, 'pos_ids': '; '.join(ids), 'source_ids': SRC,
                           'timeline': 'name', 'playback_label': label, 'phase_from': PH[ph], 'date_precision': 'year',
                           'notes': WHO + ' (the armies out of their camps).'})
    print('Events: PWE-ZA0A, PWE-ZA0B')

    # Playbacks: two more phases on the clock; the opening text
    ws = wb['Playbacks']; H = heads(ws)
    r = find(ws, H, 'playback_id', PB)
    ws.cell(r, H['time_end']).value = '-0201-01-01 09:00'
    ws.cell(r, H['opening_text']).value = ws.cell(r, H['opening_text']).value.replace(
        'the battle is told in seven phases', 'the battle is told in nine phases, from the camps at daybreak')

    # Playback settings: the camera plan; groups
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
    put('groups', '[{"side": "ROM", "below": 0.004, "label": "Scipio\'s army", "echelon": "army"}, '
                  '{"side": "CAR", "below": 0.004, "label": "Hannibal\'s army", "echelon": "army"}]',
        None, "C-14 (7 Dec 2026): 0.004 (was 0.012), as at the Trebia and the Metaurus, so a phone shows the bodies at the 2 km opening")
    print('Playback settings: %d keyframes, groups; Playbacks: time_end, opening text' % len(KF))
    wb.save(W)


if __name__ == '__main__':
    main()
