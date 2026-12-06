"""F-1 of the Punic Wars open items (Morgan, 6 Dec 2026): fifteen of the sixteen unit fates D-74 left (register D-76).
Safe to run any number of times: rows are found by id; a clash or route row is added once; a track already set is set again to the same values.

  python3 pipeline/punic_f1_fates_2026_12_06.py
  python3 tools/export_battles.py && python3 tools/build.py

Morgan's answers at the start of F-1 (6 Dec 2026):
  (a) "(i) Add the rows": a Clashes row for each fight in which a force is lost, tied to the event that already tells it, so that `destroyed`
      can be used (the consistency check needs a clash of the same playback that the force's side lost). On a battle page a Clashes row draws
      nothing: the player reads clashes only on orientation pages; a battle's boxes come from its phase events. Mylae's box says "Captured"
      (the clash's `captured` column; app/player.js).
        mylae      PWC-76 on PWE-MY2: PW-MY-VAN and PW-MY-FLAG destroyed (captured). Polybius 1.23.4-7; Lazenby, The First Punic War, pp. 70-71;
                   Goldsworthy pp. 108-109.
        trasimene  PWC-77 on PWE-TS6 (the main body in the valley): PW-TS-RMAIN destroyed. Polybius 3.84.1-7; Lazenby, Hannibal's War, p. 64;
                   Goldsworthy p. 189.
                   PWC-78 on PWE-TS6 (the rear on the shore): PW-TS-RREAR destroyed. Polybius 3.84.8-10; Lazenby p. 65; Goldsworthy p. 189.
  (b) "Every body accounted for": merges where a book says where the force went (SC, LAE, FR), and by inference for the rest (RLT, RD, MOLE, SIDE,
      NA). The picked men at Nepheris (SN) won and took the town (Appian 126; Goldsworthy p. 351): `stays`, so the ambush party can merge into them.
  (c) "Fleet and small craft": PW-CA-CF retreats along its drawn withdrawal (RPW-CA8, now marked retreat); PW-CA-SB retreats along a new short
      line, RPW-CA9 (inferred, low). PW-CA-SW stays broken (Appian 124 has them swim back; Goldsworthy does not say).
Lazenby wrote nothing on the Third War, so every siege row rests on Goldsworthy and Appian (D-18). No position moved; no rating raised.
"""
import os, openpyxl
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WB = os.path.join(ROOT, 'data', 'WarMapper battle data', 'Punic Wars.xlsx')
WHO = 'Added by Claude (Opus 5.5) in F-1 at Morgan\'s word (D-76 a), 6 Dec 2026'
NOTE = ' Added by F-1 (Morgan, 6 Dec 2026, D-76 a) so that the force can end as destroyed; on a battle page the row draws nothing.'

CLASHES = [
    dict(clash_id='PWC-76', playback_id='mylae', event_id='PWE-MY2', kind='fight', won_by='ROM', result_method='stated',
         result='The boarding bridges hold the leading thirty Carthaginian ships, Hannibal\'s seven-banked flagship among them, and the Romans take them '
                'with their crews; Hannibal escapes in a small boat (Polybius 1.23.4-7).',
         captured='30 ships, with Hannibal\'s flagship', captured_by='ROM', place='Off Mylae, where the Carthaginian van closed with the Romans',
         ref='PW-MY11', coord_precision_m=3000,
         coordinate_basis='At the Carthaginian van\'s place in phase 2 (PW-MY11), itself inferred; no source gives the spot',
         source_ids='S196; S214; S199',
         notes='Pages: Polybius 1.23.4-7; Lazenby, The First Punic War, pp. 70-71; Goldsworthy pp. 108-109. Polybius gives 50 ships lost in all; the '
               'later writers 30 or 31 captured and 13 or 14 sunk.' + NOTE),
    dict(clash_id='PWC-77', playback_id='trasimene', event_id='PWE-TS6', kind='fight', won_by='CAR', result_method='stated',
         result='Caught in the valley, the main body of the column stands and fights for about three hours, and most are killed, the consul with them '
                '(Polybius 3.84.1-7).',
         place='In the valley, where the main body was caught', ref='PW-TS28', coord_precision_m=1500,
         coordinate_basis='At the main body\'s place in phase 6 (PW-TS28), itself inferred (PWH-05, PWH-110)',
         source_ids='S196; S226; S199; S227',
         notes='Pages: Polybius 3.84.1-7; Livy 22.6.1-4; Lazenby, Hannibal\'s War, p. 64; Goldsworthy p. 189. 6,000 of the van broke out (PW-TS-RVAN).' + NOTE),
    dict(clash_id='PWC-78', playback_id='trasimene', event_id='PWE-TS6', kind='fight', won_by='CAR', result_method='stated',
         result='Pinned against the shore, the rear of the column is driven into the lake: some drown, and others who wade out to surrender are cut '
                'down by the horsemen (Polybius 3.84.8-10).',
         place='On the lake shore, where the rear was caught', ref='PW-TS29', coord_precision_m=1500,
         coordinate_basis='At the rear\'s place in phase 6 (PW-TS29), itself inferred; today\'s shore is drawn (PWG-43)',
         source_ids='S196; S226; S199',
         notes='Pages: Polybius 3.84.8-10; Lazenby, Hannibal\'s War, p. 65; Goldsworthy p. 189.' + NOTE),
]

# (playback, track): end_state, end_event, end_into, end_text, end_sources
FATES = {
    ('mylae', 'PW-MY-VAN'): ('destroyed', 'PWC-76', None,
        'Held fast by the boarding bridges and taken with their crews: captured, not sunk (Polybius 1.23.7; Lazenby, The First Punic War, pp. 70-71; '
        'Goldsworthy pp. 108-109). Of the later writers\' 30 or 31 captured and 13 or 14 sunk, which were among these thirty is not known.',
        'S196; S214; S199'),
    ('mylae', 'PW-MY-FLAG'): ('destroyed', 'PWC-76', None,
        'The seven-banked flagship is taken with the rest; Hannibal leaves it and gets away in a small boat (Polybius 1.23.7; Lazenby, The First '
        'Punic War, p. 70; Goldsworthy p. 108).', 'S196; S214; S199'),
    ('trasimene', 'PW-TS-RMAIN'): ('destroyed', 'PWC-77', None,
        'The main body stands in its ranks and fights for about three hours; most are killed, and Flaminius falls here (Polybius 3.84.6; Livy '
        '22.6.1; Lazenby p. 64; Goldsworthy p. 189). How many of Polybius\'s 15,000 dead were theirs is not known.', 'S196; S227; S226; S199'),
    ('trasimene', 'PW-TS-RREAR'): ('destroyed', 'PWC-78', None,
        'Driven into the lake: some drown in their armour, others wade out to their necks and are cut down by the horsemen as they try to '
        'surrender (Polybius 3.84.8-10; Lazenby p. 65; Goldsworthy p. 189). How many got away is not known.', 'S196; S226; S199'),
    ('trebia', 'PW-TR-RLT'): ('merges', None, 'PW-TR-RCEN',
        'Worsted and out of javelins, the light troops fall back through the gaps between the companies of the line (Polybius 3.73.4; Lazenby '
        'p. 57). Which part of the line took them in is not recorded: drawn joining the centre, the one body of foot that kept its order.',
        'S196; S226'),
    ('carthage-siege', 'PW-CA-SC'): ('merges', None, 'PW-CA-ARMY',
        'Inside Megara in the dark, Scipio judges that he cannot hold the ground and takes his column back to his own camp (Appian 117; '
        'Goldsworthy p. 349).', 'S203; S199'),
    ('carthage-siege', 'PW-CA-RD'): ('merges', None, 'PW-CA-ARMY',
        'Not named again after the night attack on Megara (Appian 117; Goldsworthy pp. 348-349). Drawn rejoining the army: where it went is not '
        'recorded.', 'S203; S199'),
    ('carthage-siege', 'PW-CA-MOLE'): ('merges', None, 'PW-CA-ARMY',
        'The mole is finished and the Romans attack from it (Goldsworthy pp. 349, 351). Drawn rejoining the army they came from: an inference, '
        'since no source follows the working parties.', 'S203; S199'),
    ('carthage-siege', 'PW-CA-SIDE'): ('merges', None, 'PW-CA-FLEET',
        'Their way of fighting at anchor turns the battle at the quay, and the Roman ships copy it (Appian 123; Goldsworthy p. 350). Nothing more is '
        'said of the five ships: drawn joining the fleet, an inference.', 'S203; S199'),
    ('carthage-siege', 'PW-CA-LAE'): ('merges', None, 'PW-CA-AS',
        'Laelius slips into the round naval harbour by night and holds it; the next morning Scipio brings in 4,000 men to support him (Appian 127; '
        'Goldsworthy pp. 351-352). Drawn joining the assault force that pushes on to the forum.', 'S203; S199'),
    ('carthage-siege', 'PW-CA-FR'): ('merges', None, 'PW-CA-AS',
        'The 4,000 strip the gold from the temple of Apollo before they will fight, then go back to their duty (Appian 127; Goldsworthy p. 352): '
        'drawn joining the assault.', 'S203; S199'),
    ('carthage-siege', 'PW-CA-NA'): ('merges', None, 'PW-CA-SN',
        'The thousand go over the palisade at the rear of the camp while the picked men press the breach (Appian 126; Goldsworthy p. 351). Drawn '
        'joining the picked men: what they did next is not recorded.', 'S203; S199'),
    ('carthage-siege', 'PW-CA-SN'): ('stays', None, None,
        'The picked men storm Diogenes\'s camp, and the Romans go on to take Nepheris (Appian 126; Goldsworthy p. 351). Their return to Carthage is '
        'not told.', 'S203; S199'),
    ('carthage-siege', 'PW-CA-CF'): ('retreats', None, None,
        'At nightfall the few surviving ships make their way back into the harbour (Appian 123; Goldsworthy p. 350). Appian does not name this '
        'fleet again.', 'S203; S199'),
    ('carthage-siege', 'PW-CA-SB'): ('retreats', None, None,
        'The small craft are first back, collide in the new channel and block it, so the warships must fight at the quay; the way is clear again '
        'by nightfall (Appian 123; Goldsworthy p. 350). Where they went next is not told.', 'S203; S199'),
}

ROUTE_NEW = dict(route_id='RPW-CA9', campaign_id='PUN3', battle_id='CARTHAGE', unit_id='PW-CA-SB', kind='sea', from_pos_id='PW-CA19',
                 to_pos_id='PW-CA23', **{'waypoints (lat, lon; ...)': '36.84440, 10.33170'}, source_ids='S203; S199', confidence='low', playback='yes', retreat='yes', route_method='straight',
                 source_wording='Appian 123 and Goldsworthy p. 350: the small craft went back first and, colliding, blocked the new entrance.',
                 route_basis='A few hundred metres of open water from where the small craft fought to the new entrance they blocked; no source '
                             'gives the course, so a straight line.',
                 notes='Drawn for the playback (F-1, Morgan 6 Dec 2026, D-76 c): the return is in the sources, the line is not. Inferred, low.')


def cols(ws): return {c.value: i + 1 for i, c in enumerate(ws[1]) if c.value}


def find(ws, C, key, val):
    for i in range(2, ws.max_row + 1):
        if ws.cell(i, C[key]).value == val: return i
    return None


wb = openpyxl.load_workbook(WB)
P = wb['Positions']; PC = cols(P)
pos = {P.cell(i, PC['pos_id']).value: (P.cell(i, PC['lat']).value, P.cell(i, PC['lon']).value) for i in range(2, P.max_row + 1)}

T = wb['Tracks']; TC = cols(T)
broken0 = sum(1 for i in range(2, T.max_row + 1) if T.cell(i, TC['end_state']).value == 'broken')

# (a) the clash rows
ws = wb['Clashes']; C = cols(ws); added = 0
for c in CLASHES:
    c = dict(c); ref = c.pop('ref'); lat, lon = pos[ref]
    c.update(lat=lat, lon=lon, coord_source='estimate', coordinate_confidence='low', overall_confidence='low', review_status=WHO)
    i = find(ws, C, 'clash_id', c['clash_id'])
    if i is None: i = ws.max_row + 1; added += 1
    for k, v in c.items(): ws.cell(i, C[k], v)
print('Clashes: %d added, %d in all of F-1' % (added, len(CLASHES)))

# (b), (c) the end states
n = 0
for i in range(2, T.max_row + 1):
    key = (T.cell(i, TC['playback_id']).value, T.cell(i, TC['track_id']).value)
    if key not in FATES: continue
    st, ev, into, txt, src = FATES[key]
    assert T.cell(i, TC['end_state']).value in ('broken', st), '%s: the end state has changed: look at it' % (key,)
    for k, v in (('end_state', st), ('end_event', ev), ('end_into', into), ('end_text', txt), ('end_sources', src)): T.cell(i, TC[k], v)
    n += 1
assert n == len(FATES), 'tracks not found: %d of %d' % (n, len(FATES))
broken1 = sum(1 for i in range(2, T.max_row + 1) if T.cell(i, TC['end_state']).value == 'broken')
print('Tracks: %d set; broken %d before, %d after' % (n, broken0, broken1))

# (c) the retreat routes
R = wb['Routes']; RC = cols(R)
i = find(R, RC, 'route_id', 'RPW-CA8'); assert i
R.cell(i, RC['retreat'], 'yes')
R.cell(i, RC['notes'], 'North along the sea front from the drawn quay and back by the drawn new channel (PWH-86, PWH-87). Appian does not say by which '
       'way they got in; Goldsworthy (p. 350) supposes the new entrance had been cleared. A retreat since F-1 (Morgan, 6 Dec 2026, D-76 c).')
i = find(R, RC, 'route_id', ROUTE_NEW['route_id'])
if i is None: i = R.max_row + 1; print('Routes: RPW-CA9 added')
for k, v in ROUTE_NEW.items(): R.cell(i, RC[k], v)
wb.save(WB)
