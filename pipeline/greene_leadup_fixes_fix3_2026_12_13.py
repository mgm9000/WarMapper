"""HIST 340 Greene lead-up, Fix 3 (Sonnet, 13 Dec 2026): views 1, 2 and 3, the colony names, Gate 0 and View 4.

Prompt: Fix 3 of claude/hist-340-greene-lead-up-fixes-prompt.md in the WarMapper Project. Decisions D-198 onward are in
claude/greene-chapter-decisions-update-lead-up-fixes.md. Written against tools/data_io.py (SR-23). Run once from the repository root:
    python3 pipeline/greene_leadup_fixes_fix3_2026_12_13.py
It is safe to run again: each change sets a cell to its new value, and a row is added only if its key is free.
View 4's rows are those Morgan approved from Fix 2 ("as proposed", 13 Dec 2026); every quotation in them was checked against its page in
Fix 2 (claude/greene-lead-up-fixes-view4-research.md). Nothing here is from memory.
"""
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import data_io

B = 'Revolutionary War'; SH = 'Sources and notes'; PB = 'greene-lead-up-1780'
F3 = 'Fix 3 (Sonnet), 13 Dec 2026'
DRAFT = 'Draft: ' + F3 + '; Morgan has not read it on the page.'
V4 = 'Proposed by Claude (Fable), lead-up fixes, Fix 2, 12 Dec 2026; approved as proposed by Morgan, 13 Dec 2026 (D-188 to D-196); loaded in ' + F3 + '. A draft: Morgan has not read it on the page.'


def T(sheet, book=B): return data_io.table(book, sheet)


def add_if_free(t, row):
    try: t.add(row)
    except AssertionError as e:
        if 'already a row' not in str(e): raise


def setting(name, value, what='', why=''):
    t = T('Playback settings')
    if t.has((PB, name)): t.set((PB, name), value=value)
    else: t.add({'playback_id': PB, 'setting': name, 'value': value, 'what it does': what, 'why': why})


# ---- Tracks: "HQ" back in Greene's frame (Morgan, 12 Dec: "Add back the 'HQ' in the middle of the Greene symbol")
TR = T('Tracks')
for tid in ('GL-GR0', 'GL-GR'): TR.set((PB, tid), frame='')
TR.set((PB, 'GL-GR'), rows=TR.get((PB, 'GL-GR'), 'rows') if 'GL-GR-P2' in TR.get((PB, 'GL-GR'), 'rows') else TR.get((PB, 'GL-GR'), 'rows') + '; GL-GR-P2')
mo = TR.get((PB, 'GL-MO'), 'rows')
for r in ('GL-MO-P2', 'GL-MO-P3'):
    if r not in mo: mo += '; ' + r
TR.set((PB, 'GL-MO'), rows=mo)

# ---- Sources: the Davidson College page for Oliphant's Mill (a source of GLP37 before it is loaded)
add_if_free(T('Sources', SH), {
    'source_id': 'S258', 'title': 'John Oliphant\'s Grist Mill (Under Lake Norman)', 'author': 'Davidson College Archives and Special Collections',
    'date': 'read 2026-12-12', 'type': 'local history page',
    'citation': 'Davidson College Archives and Special Collections, "John Oliphant\'s Grist Mill (Under Lake Norman)": approximate location 35.620, -80.910, read 12 Dec 2026 (Fix 2); used for one place on the Greene lead-up, rated low (GRH41)',
    'rights': 'In copyright: coordinates as facts', 'used_for': "Approximate position of Oliphant's Mill (GLP37), now under Lake Norman", 'rights_status': 'in copyright', 'may_host': 'no: link and cite',
    'notes': 'Same site as S175. The page address was not recorded in Fix 2 (the research note names the page, not its address): to be added when the page is next opened. Page verified by Fix 2 only as to the coordinate. Added by Fix 3, 13 Dec 2026.'})
S258 = T('Sources', SH)
for k, v in (('rights', 'In copyright: coordinates as facts'), ('used_for', "Approximate position of Oliphant's Mill (GLP37), now under Lake Norman"), ('rights_status', 'in copyright'), ('may_host', 'no: link and cite')):
    if not S258.get('S258', k): S258.set('S258', **{k: v})

# ---- View 4's new places (D-192: plain named places, no flag) and plan arrows (D-191, D-195)
CP = T('Control places')
for cid, name, kind, lat, lon, prec, conf, basis, src, note in (
    ('GLP35', 'Cross Creek', 'town', 35.05313, -78.8799, 3000, 'medium',
     "The sc-1775 label Cross Creek (Labels, sc-orientation; from Mouzon, S135). Georeference holds the Market House, Fayetteville, at 35.052556, -78.878306",
     'S135; S137', 'Today Fayetteville, N.C. The head of the plan arrow GL-GR-P2 (View 4, line 2). The window is widened east to 78.6 W so that it shows.'),
    ('GLP36', 'Salisbury', 'town', 35.66845, -80.46886, 2000, 'medium',
     'The sc-1775 label Salisbury (Labels, sc-orientation; from Mouzon, S135)', 'S135; S244',
     'A principal magazine in the plan of 7 Dec, when the army lay at Charlotte (GRH40). S244 p. 548.'),
    ('GLP37', "Oliphant's Mill", 'village', 35.62, -80.91, 5000, 'low',
     'Davidson College Archives and Special Collections, "John Oliphant\'s Grist Mill (Under Lake Norman)": location (approximate) 35.620, -80.910; read 12 Dec 2026 (S258)',
     'S244; S258', '"Oliphant\'s Mill upon the Catawba" (Greene, 7 Dec; S244 pp. 548, 551 n. 3). The site is under Lake Norman. Schenck (1889) puts it "at the head-waters of the Catawba": GRH41.')):
    add_if_free(CP, {'cplace_id': cid, 'playback_id': PB, 'name': name, 'kind': kind, 'lat': lat, 'lon': lon, 'coord_source': 'derived',
                     'coord_precision_m': prec, 'coordinate_basis': basis, 'coordinate_confidence': conf, 'source_ids': src, 'notes': note + ' ' + V4})

P = T('Positions')
common = {'campaign_id': 'ARW-GL', 'time_basis': 'Dates as the sources cited give them', 'geometry': 'point', 'coord_source': 'derived',
          'start_earliest': '1780-12-26', 'start_latest': '1780-12-26', 'end_earliest': '1780-12-31', 'end_latest': '1780-12-31',
          'show_from': '1780-12-26', 'show_to': '1780-12-31', 'intent': 'plan', 'position_method': 'inferred', 'overall_confidence': 'low',
          'review_status': V4}
add_if_free(P, dict(common, pos_id='GL-GR-P2', unit_id='GL-GR', activity='cover Cross Creek', place_description='Cross Creek (today Fayetteville, N.C.)',
    lat=35.05313, lon=-78.8799, coord_precision_m=3000, coordinate_confidence='medium', position_method='inferred', overall_confidence='medium',
    coordinate_basis="The letter names the place; the arrow is a plan, so the row is inferred (BP-50) and the line of the arrow means nothing: the army was not to go there (GRH43)",
    source_ids='S137; S244; S135', source_pages='S137; S244 p. 588 (editors, paraphrased: a secondary reason)', intent_basis='Greene to Washington, 28 Dec 1780',
    source_wording='the position "would discourage the enemy from attempting to possess themselves of Cross creek" (Greene to Washington, 28 Dec; S137)',
    notes='View 4, line 2, number 2. A purpose, not a march. GRH43. Quotation checked against the page in Fix 2.'))
add_if_free(P, dict(common, pos_id='GL-MO-P2', unit_id='GL-MO', activity='threat', place_description='Toward Ninety Six and Augusta (schematic)',
    lat=34.36, lon=-81.93, coord_precision_m=40000, coordinate_confidence='low',
    coordinate_basis="Schematic: no letter names a place. The arrow stands for the threat Morgan's corps posed, which Cornwallis named himself (S166 p. 996). The orders of 16 Dec name no post and order no attack (GRH38)",
    source_ids='S137; S244; S148; S166; S254', source_pages='S137; S244 p. 588 (editors, printing the undated letter); S148 p. 74; S166 p. 996; S254 p. 126',
    intent_basis='Greene to Washington, 28 Dec 1780; Greene to an unnamed correspondent, after 26 Dec 1780',
    source_wording='Morgan "will streighten the enemy in their limit" (S137). The undated letter (S244 p. 588; S148 p. 74): Ninety Six and Augusta "would be exposed" if Cornwallis left Morgan behind',
    notes='View 4, line 3, number 3. GRH38; D-195 (Morgan kept the arrow, 13 Dec). Not a planned attack.'))
add_if_free(P, dict(common, pos_id='GL-MO-P3', unit_id='GL-MO', activity='if Cornwallis moves', place_description='Between Winnsboro and the Pee Dee (schematic)',
    lat=34.38, lon=-80.33, via='34.97, -80.9', coord_precision_m=50000, coordinate_confidence='low',
    coordinate_basis='Schematic: no place is named. A conditional arrow from Morgan round the north of Winnsboro to the ground a British march on the Pee Dee would cross; one arrow stands for "join" and "flank or rear" (GRH42)',
    source_ids='S244; S95', source_pages='S244 p. 590; S95 p. 163', intent_basis='Greene to Morgan, 16 Dec 1780',
    source_wording='"Should the enemy move in force towards the Pedee ... join me if necessary, or to fall upon the flank or into the rear of the enemy" (orders, 16 Dec; S244 p. 590)',
    notes='View 4, line 4, number 4. Conditional: it happens only if Cornwallis marches east. GRH42.'))

H = T('Hypotheses')
HC = H.head
hyp = [
 ('GRH38', 'Was Morgan\'s corps meant to threaten Ninety Six and Augusta?',
  'Yes, as a threat that pins Cornwallis: the posts "would be exposed" if he left Morgan behind (Greene, undated letter after 26 Dec)',
  'Yes, as a move: Morgan was "to move in the direction of Ninety Six in order to threaten that place" (Gordon)',
  'No post was named: the orders of 16 Dec send him west of the Catawba to protect the country, annoy the enemy and gather provisions',
  'S244 p. 588 and S148 p. 74 print Greene\'s words; S137: Morgan "will streighten the enemy in their limit"; Cornwallis, 17 Mar 1781 (S166 p. 996): the corps "threatened our valuable district of Ninety Six"',
  'S244 pp. 589-590: the orders name neither post and order no attack; the undated letter is in vol. VII, not read; the editors (p. 589, paraphrased): only safe operations were meant',
  'Reading a: one dashed arrow toward Ninety Six, stopping half way, with the word "threat"; inferred, low, 40 km',
  'It is Greene\'s own account of what the division does, and Cornwallis confirms the effect; but no letter orders a march on a post, so it is not drawn as one',
  'low', 'GL-MO-P2; View 4 line 3', 'S244; S137; S148; S166; S254', 'Morgan kept the arrow (D-195, 13 Dec 2026). Read vol. VII when found'),
 ('GRH39', 'Where was Cornwallis at the end of December 1780?',
  'At Winnsboro: "continues in the same position" (Greene to Washington, 28 Dec)',
  'At Camden: "I am also informed that Lord Cornwallis has collected his troops at Camden" (Greene to Morgan, 29 Dec)', '',
  'S137; S244 p. 543; S166 p. 996 (he took the field about the middle of January, by the upper roads)',
  'S95 p. 163: a report Greene passed on the next day, not his own knowledge',
  'Reading a: Winnsboro (row GL-CW-05, unchanged)',
  'Cornwallis\'s own account has him start from the upper roads in January; the Camden report was false intelligence',
  'medium', 'GL-CW-05', 'S137; S244; S95; S166', 'None. A British letter of December would settle it (gap)'),
 ('GRH40', 'Do the magazines of 7 Dec belong to the plan as it stood at the end of December?',
  'Yes: the North Carolina board approved them on 3 Jan 1781 (the editors), so the request still stood',
  'No: they were sited "from the present position" of the army at Charlotte, before the division; from the Cheraws the rear lay elsewhere', '',
  'S244 p. 548 (Greene, 7 Dec); p. 551 nn. 3 and 6 (editors, paraphrased: approved 3 Jan, never carried out)',
  'S244 p. 548: "that the position of this army may cover them" was written of Charlotte; S137 speaks only of Morgan\'s small magazines',
  'Reading a, with care: one unnumbered line; Salisbury and Oliphant\'s Mill as plain named places; the date and the outcome in the pane',
  'It was the standing supply plan and the review of 12 Dec asked for the magazines to be shown; but no December letter restates the sites, so it carries no number',
  'low', 'GLP36; GLP37; View 4 line 7', 'S244; S137', 'Morgan approved the supply line (D-192, 13 Dec 2026)'),
 ('GRH41', 'Where was Oliphant\'s Mill?',
  'On the Catawba at about 35.620, -80.910, now under Lake Norman (Davidson College Archives, approximate)',
  '"At the head-waters of the Catawba" (Schenck, North Carolina 1780-81, 1889)', '',
  'Greene: "Oliphant\'s Mill upon the Catawba" (S244 p. 548); the Davidson page places John Oliphant\'s grist mill on the river from a 1755 purchase',
  'Schenck\'s phrase would put it far upstream; neither was checked against a period map',
  'Reading a, low, 5 km', 'It is the only place found with a coordinate, and it lies behind Charlotte toward Salisbury, as "in the rear" requires',
  'low', 'GLP37', 'S244; S258', 'Look for the mill on Mouzon or Price-Strother'),
 ('GRH42', 'If Cornwallis marched on the Pee Dee, what was Morgan to do?',
  'Join Greene, or fall on the British flank or rear, "as occasion may require" (orders, 16 Dec)',
  'Cross the river and join the army (Greene to Morgan, 29 Dec)', '',
  'S244 p. 590; Ward repeats the orders (S92 p. 752)', 'S95 p. 163: the later letter gives only the join',
  'Reading a in the box and on the map (one arrow for both); reading b in the pane',
  'The orders are the plan; the 29 Dec letter narrows it once Leslie was known to be marching',
  'medium', 'GL-MO-P3; View 4 line 4', 'S244; S95; S92', 'None'),
 ('GRH43', 'How much did covering Cross Creek weigh in choosing the Cheraws?',
  '"Another inducement": one reason among several (Greene to Washington, 28 Dec)',
  'A secondary reason: the force with Greene was not expected to be active (the editors)',
  'A main purpose: the position let him "support Marion or threaten Camden" and stand nearer Charleston (Ward)',
  'S137; S244 p. 588 (paraphrased)', 'S92 p. 752 says nothing of Cross Creek',
  'Reading a: its own short line and one arrow, worded as what the camp does, not as a march', 'Greene names it himself; the box does not rank it',
  'medium', 'GL-GR-P2; View 4 line 2', 'S137; S244; S92', 'None'),
]
for (hid, q, a, b, c, ef, ea, adopted, why, conf, rows, src, nxt) in hyp:
    add_if_free(H, {'hypothesis_id': hid, 'question': q, 'reading_a': a, 'reading_b': b, 'reading_c': c, 'evidence_for': ef, 'evidence_against': ea,
                    'adopted_reading': adopted, 'adopted_because': why, 'confidence': conf, 'status': V4, 'rows': rows, 'source_ids': src, 'next_step': nxt})
cur = H.get('GRH09', 'next_step')
add = 'Fix 3 (13 Dec 2026): View 4 draws the corps where it stood from 25 Dec (Grindal Shoals, GL-MO-03); the schematic arrow GL-MO-P1 is no longer shown.'
if add not in cur: H.set('GRH09', next_step=(cur + ' ' + add).strip())

# ---- Playback settings: the views (new optional keys; every other page ignores them)
setting('stepper.1.no_trails', True, 'No route line is drawn or kept in this view', 'Morgan, 12 Dec 2026: "What are the 2 red lines near Cornwallis and Camden?"; Fix 3: nothing in View 1 moves or leaves a line')
setting('stepper.1.clash_at', json.dumps({'GLC03': 'GLP20'}), 'The Camden clash is drawn against Camden\'s own mark; its row keeps the battlefield point', 'Morgan, 12 Dec: "The Camden battle icon needs to be closer to Camden"')
setting('stepper.1.clash_names', json.dumps(['GLC01', 'GLC03', 'GLC04']), 'The three clash icons carry their names', 'Morgan, 12 Dec: "Why is there a blue battle icon next to Cowpens?" (it is Kings Mountain)')
setting('stepper.2.no_trails', True, '', 'Morgan, 12 Dec: "Show no unit movements on this page"')
setting('stepper.2.still_at', '1780-12-02', 'Gates and Cornwallis stand where they were on 2 Dec from the first frame to the last', 'Morgan, 12 Dec: "Show the location of Gates and Cornwallis on 2 December. Don\'t move them around."')
setting('stepper.2.fixed_routes', json.dumps(['GL-CW-05']), "Cornwallis's fall-back to Winnsboro is a fixed line with its number (reading c)", 'Fix 3, reading c')
setting('stepper.2.places', json.dumps(['GLP19', 'GLP22', 'GLP24', 'GLP20']), 'Camden joins, so that its clash stands against its mark', 'Fix 3 (reading: "same in View 2"): the Camden clash is drawn against Camden\'s own mark here too')
setting('stepper.2.clash_at', json.dumps({'GLC03': 'GLP20'}), 'As View 1', 'Fix 3: the same in View 2')
setting('stepper.3.solid', True, 'Every route line is drawn solid', 'Morgan, 12 Dec: "Greene\'s route should be a solid route the entire time, no dashed lines."')
setting('stepper.3.steady', True, 'Greene rides at one on-screen speed, with no wait at a stop', 'Morgan, 12 Dec: "Have Greene move at a steady pace. Don\'t pause his movement along his route."')
setting('stepper.3.seconds', 47, 'The ride takes about 47 seconds', 'Fix 3: keep the view near its present 47 seconds')
setting('stepper.3.clock', '21 Oct to 2 Dec 1780', 'The clock card names the span, not a day', 'Fix 3 proposal: a steady ride is not true day by day; the dates are on the list')
setting('stepper.3.clock_note', 'He rides at one steady pace; each stop carries its dates', '', 'Fix 3 proposal')
# View 4: Fix 2's settings, as approved
setting('stepper.4.clock', 'End of December 1780', 'A plan is not a day: the card says so in words', 'Fix 2, D-188')
setting('stepper.4.clock_note', 'The plan from his letters of 16 to 28 Dec; forces as on 31 Dec', '', 'Fix 2, D-188')
setting('stepper.4.fit', json.dumps([-82.5, 31.9, -78.6, 35.85]), 'Wider: east to Cross Creek, south to Savannah, north to Salisbury and Oliphant\'s Mill', 'Fix 2')
setting('stepper.4.tracks', json.dumps(['GL-GR', 'GL-MO', 'GL-MA', 'GL-CW']), 'No Leslie', 'Morgan, 12 Dec: "Don\'t show Leslie here."')
setting('stepper.4.places', json.dumps(['GLP19', 'GLP17', 'GLP23', 'GLP20', 'GLP21', 'GLP18', 'GLP22', 'GLP31', 'GLP35', 'GLP36', 'GLP37']), 'Charlotte off; Cross Creek, Salisbury and Oliphant\'s Mill on', 'Fix 2')
setting('stepper.4.flags', json.dumps(['GLP19', 'GLP17', 'GLP23']), 'The British ports; the inland posts stay red squares', 'Fix 2')
setting('stepper.4.progress', False, 'Nothing plays, so there is no progress to show', 'Fix 2')
setting('stepper.4.no_trails', True, 'The kept blue line of the ride and the routes-taken line must not show: no marches', 'Fix 2, for Fix 3')

# ---- Summaries: the side pane of each view
S = T('Summaries')
v2 = (PB, 'view', '1780-01-01', '1780-12-02'); t2 = S.get(v2, 'text')
t2 = t2.replace('The fifteen clashes grouped as raids and skirmishes are named in the list below with their dates and sources.',
                'The eighteen clashes grouped as raids and skirmishes (13 American wins and 5 British) are named in the list below with their dates and sources; they come on the map all together once Kings Mountain has appeared.')
t2 = t2.replace('Cornwallis is drawn from Camden in August, as on the South Carolina page; Charleston stands for the siege in which he served under Clinton.',
                'Nothing moves on this view: Gates and Cornwallis stand where they were on 2 Dec, and the line from Charlotte to Winnsboro is fixed. Charleston stands for the siege in which Cornwallis served under Clinton.')
hw = S.get(v2, 'how written')
S.set(v2, {'text': t2, 'how written': hw if F3 in hw else (hw + ' ' + F3 + ': eighteen clashes, nothing moves.').strip()})
v3 = (PB, 'view', '1780-10-08', '1780-12-02'); t3 = S.get(v3, 'text')
if 'steady pace' not in t3:
    t3 += (' He rides at one steady pace from West Point to Charlotte, so the clock card names the span, not a day: the dates are on the list. The line is drawn solid from end to end; '
           'the legs from West Point to Preakness and from Annapolis to Mount Vernon have no road on record, so their line is straight and inferred (low), a way of drawing the route and not a rating of it.')
    S.set(v3, text=t3)
v4 = (PB, 'view', '1780-12-02', '1780-12-31') if S.has((PB, 'view', '1780-12-02', '1780-12-31')) else (PB, 'view', '1780-12-31', '1780-12-31'); r4 = S.rows[S.index(v4)]; H4 = S.head
r4[H4.index('from')] = '1780-12-31'; r4[H4.index('to')] = '1780-12-31'
r4[H4.index('title')] = "Greene's plan, December 1780"
r4[H4.index('text')] = (
 "The map is one picture, dated 31 Dec 1780. Greene and the main army are in camp on Hicks's Creek, on the east side of the Pee Dee by the Cheraws, where they arrived on 26 Dec. Morgan's light corps is on the Pacolet, west of the Catawba and the Broad, where it arrived on 25 Dec. Marion is on the Black River and Cornwallis at Winnsboro. The dashed arrows are plans, each from a letter. They are not marches, and none of them happened as drawn.\n"
 "The plan in Greene's words. To the North Carolina Board of War, 7 Dec: \"as little should be put to the hazard as possible\", with army and country used \"in the partizan way untill we have a more permanent force\". To the same board, 18 Dec: \"the Army is taking an entire new Position, one Part upon the Pedee, the other upon the West Side of Catabaw.\" His orders to Morgan of 16 Dec send the light corps west of the Catawba to act \"either offensively or defensively\", to protect the country and \"spirit up the people\", to annoy the enemy and to gather provisions into small magazines behind him. If the enemy moved in force toward the Pee Dee, Morgan was to join Greene or \"fall upon the flank or into the rear of the enemy\". On 29 Dec Greene told him again to cross the river and join the army if the British moved that way in force. To Washington, 28 Dec, he gave his reasons for the camp: the country round Charlotte was exhausted, the Pee Dee offered a healthy camp and provisions, the position might keep the British from Cross Creek, and \"It is also a camp of repose, and no Army ever wanted one more\". Morgan's corps, he wrote, would \"streighten the enemy in their limit\". To Marion, 4 Dec: \"we must endeavour to keep up a Partizan War\"; he asked him to stay where he was and to report any troops reaching or leaving Charleston, and asked again on 24 Dec.\n"
 "How his thinking changed. In Philadelphia (31 Oct) Greene wrote to Washington of a flying army of horse and foot and \"a kind of partizan war untill we can levy and equip a larger force\". He hoped for a French landing in Virginia (3 Nov); Washington answered on 8 Nov that the blockade at Newport prevented it. On the road the problem became supply: Virginia had no wagons, and he had the Dan, the Yadkin and the Catawba explored for boats. At Charlotte he found the troops \"starving with Cold and Hunger\" (to Jefferson, 6 Dec) and told Washington on 7 Dec that \"it must be by moving to the provisions\". The same day he asked the Board of War for magazines in the rear, at Salisbury, at Oliphant's Mill on the Catawba and north of the Pee Dee, and wrote that the provision must come to the army: the two letters pull opposite ways (GRH31), and the board approved the magazines on 3 Jan but they were not built (the editors). On 8 Dec he sent Kosciuszko to find a camp on the Pee Dee. On 12 Dec he told Sumter he had proposed an attack on Cornwallis and that Smallwood and Morgan thought it impracticable, adding \"I am not altogether of their opinion\"; how seriously he meant it is not settled (GRH32). On 15 Dec he called the detachment west of the Catawba \"part of a plan I have had in contemplation ever since I came to this ground\". The camp first named was Haley's Ferry (18 Dec); on 24 Dec he chose the Cheraws.\n"
 "What the division was meant to do to Cornwallis. In a letter written after 26 Dec to a correspondent who is not named, Greene wrote: \"It makes the most of my inferior force, for it compels my adversary to divide his\". Cornwallis could not go for Greene and leave Morgan behind without exposing Ninety Six and Augusta, nor chase Morgan far while Greene stood before an open country. The letter is in volume VII of the Greene Papers, which was not read: the words are as the editors of volume VI (p. 588) and Coakley and Conn (p. 74) print them. It is not the letter to Washington of 28 Dec (GRH36). Cornwallis, telling it afterwards (17 Mar 1781), wrote that Morgan's corps \"threatened our valuable district of Ninety Six\". The arrow toward Ninety Six stands for that threat. Greene's orders to Morgan name no post, and the arrow is not a planned attack (GRH38).\n"
 "Historians read the division in their own words, named here and not Greene's. Coakley and Conn: he would not engage Cornwallis until he had built up his strength, and dividing the army was \"an intentional violation of the principle of mass\" (S148 p. 74). Ward: he could neither offer battle nor seem to retreat, so he divided, and each part could live on the country and stand on a British flank (S92 pp. 750-751). Davis: his first and perhaps most important strategic decision (S150 p. 60). Gordon: he needed time to build a regular force and had to keep Cornwallis both spread out and unsure (S254 p. 126). The editors of the Greene Papers: the Cheraws camp was chosen first for food and rest, Cross Creek second; Greene did not foresee a pitched battle such as Cowpens (S244 pp. 588-589, paraphrased).\n"
 "Not drawn. Leslie's reinforcement, on its way from Charleston to Cornwallis. Sumter, wounded at Blackstock's: Greene told him on 15 Dec to be ready to take the field when healed. Lee's Legion, still in Virginia in December and sent to Marion in January (the editors). The magazines Morgan was to form, for which no place is named, and the small ones north of the Pee Dee. Oliphant's Mill is placed from a local history page and is rated low. The December clashes (Rugeley's Mill, 4 Dec; Halfway Swamp, 12 to 13 Dec; Hammond's Store, 28 Dec) are left to the next page.\n"
 "Gaps. Greene's letters from 26 Dec (Papers vol. VII), Johnson's first volume and the British letters of December 1780 were not available. Cornwallis's plan is known here only as he told it in March 1781.")
if V4 not in r4[H4.index('how written')]: r4[H4.index('how written')] = (r4[H4.index('how written')] + ' ' + V4).strip()

# ---- View lines: view 2 (the order of Fix 3) and view 4 (Fix 2's seven lines)
VL = T('View lines')
for k in [(PB, '2', str(i)) for i in range(1, 10)] + [(PB, '4', str(i)) for i in range(1, 9)]:
    if VL.has(k): VL.remove(k)
raid = 'GLC-17; GLC-18; GLC-20; GLC-RM; GLC-21; GLC-22; GLC-23; GLC-24; GLC-26; GLC-27; GLC-28; GLC-29; GLC-30; GLC-CH; GLC-31; GLC-33; GLC-34; GLC-35'
W2 = dict(playback_id=PB, view='2')
rows2 = [
 ('1', '1', 'line', '**Charleston falls**, 12 May: Lincoln surrenders the Southern Army, about 5,500 men.', 'GLC01', '', 'S148; S131', 'Pages: S148 p. 120 (chronology); S131 pp. 454-504. Tie: the siege clash, copied to the page as GLC01.'),
 ('2', '2', 'line', '**Waxhaws**, 29 May: Tarleton destroys Buford\'s Virginians, the last organized American force in South Carolina.', 'GLC02', '', 'S148; S116', 'Pages: S148 p. 121. Copied as GLC02.'),
 ('3', '3', 'line', 'Camden, 16 Aug: Cornwallis defeats Gates; only about 700 of 4,000 rally at Hillsborough.', 'GLC03', '', 'S148', 'Pages: S148 p. 123. Copied as GLC03. Fix 3, reading a: "routs" is reworded ("routs" means puts to flight, "routes" means roads), at Morgan\'s request that the word not read as "routes".'),
 ('4', '4', 'line', '**Kings Mountain**, 7 Oct: frontier militia destroy Ferguson\'s Loyalists, guarding Cornwallis\'s left.', 'GLC04', '', 'S148; S244', 'Pages: S148 pp. 73, 124; S244 p. 408 (editors: Ferguson as the left wing of the invasion, paraphrased). Copied as GLC04.'),
 ('5', '5', 'group', '**Raids and skirmishes**: throughout this period numerous raids and skirmishes take place. Thirteen are American wins and five are British.', raid, '1780-10-08', 'S148; S116; S118',
  'DRAFT FOR MORGAN (Fix 3, 13 Dec 2026): the first words are Morgan\'s own ("throughout this period numerous raids and skirmishes take place…"), the rest is completed from the rows (13 American wins, 5 British: Monck\'s Corner, Lenud\'s Ferry, Rocky Mount, Fishing Creek and Charlotte). One line replaces both "Raids and skirmishes" group lines (D-158). All eighteen come on the map together at this line (reading b: raids and skirmishes are number 5 and Cornwallis\'s move number 6). The pane names each with its date and sources. GLC-RM = Ramsour\'s Mill, GLC-CH = Charlotte (new on this page only). Tearcoat Swamp 25 Oct, Fish Dam Ford 9 Nov and Blackstock\'s 20 Nov are in the group (S148 pp. 124-125).'),
 ('6', '', 'heading', 'While Greene rode south', '', '1780-10-14', '', ''),
 ('7', '6', 'line', '**Cornwallis falls back to Winnsboro**, 14 to 29 Oct.', 'route:GL-CW-05', '', 'S148; S244', 'Pages: S148 p. 73; S244 pp. 410-411 (editors citing Wickwire, paraphrased). GRH27 on the date. Fix 3, reading c: a fixed line from Charlotte to Winnsboro, nothing slides; "some 60 miles in the rain" is cut (Morgan, 12 Dec).'),
]
for order, number, kind, text, tie, at, src, notes in rows2:
    VL.add({'playback_id': PB, 'view': '2', 'order': order, 'number': number, 'kind': kind, 'text': text, 'tie': tie, 'at': at, 'source_ids': src,
            'how written': DRAFT if order != '5' else 'DRAFT FOR MORGAN: ' + DRAFT, 'notes': notes})
rows4 = [
 ('1', '', 'line', 'Risk no "great misfortune" until there is "a more permanent force". Until then, divide the army:', '', '1780-12-31', 'S244', 'Pages: S244 p. 555 (to Peabody, 8 Dec: "to avoid a great misfortune"); p. 549 (to the N.C. Board of War, 7 Dec); p. 599 (to the Board, 18 Dec: the army divided). Every quotation checked word for word against the page in Fix 2.'),
 ('2', '1', 'line', '**Main army, the Cheraws:** "a camp of repose": food, rest and discipline.', 'GL-SA-05', '', 'S137; S244', 'Pages: S137 (to Washington, 28 Dec); S244 p. 554 (to Kosciuszko, 8 Dec), p. 588 (editors, paraphrased).'),
 ('3', '2', 'line', '**Cross Creek:** the camp keeps the British from the provisions of the lower country.', 'GL-GR-P2', '', 'S137', 'Pages: S137 (to Washington, 28 Dec). GRH43.'),
 ('4', '3', 'line', '**Morgan, west of the Catawba:** "spirit up the people", annoy the enemy, threaten the British posts.', 'GL-MO-P2', '', 'S244; S137; S148', 'Pages: S244 pp. 589-590 (orders to Morgan, 16 Dec), p. 586 (to Few, 16 Dec), p. 588 (editors, printing the undated letter: Ninety Six and Augusta exposed); S137; S148 p. 74. GRH38.'),
 ('5', '4', 'line', '**If Cornwallis marches on the Pee Dee:** Morgan joins Greene or strikes the British flank or rear.', 'GL-MO-P3', '', 'S244; S95', 'Pages: S244 p. 590 (orders to Morgan, 16 Dec); S95 p. 163 (to Morgan, 29 Dec). GRH42.'),
 ('6', '5', 'line', '**Marion, in the low country:** "keep up a Partizan War"; report British moves from Charleston.', 'GL-MA-03', '', 'S244', 'Pages: S244 pp. 519-520 (to Marion, 4 Dec), p. 607 (to Marion, 24 Dec).'),
 ('7', '', 'line', '**Supply:** magazines in the rear (Salisbury, Oliphant\'s Mill); Morgan forms small ones.', '', '1780-12-31', 'S244', 'Pages: S244 pp. 548-550 (to the N.C. Board of War, 7 Dec), p. 589 (orders to Morgan, 16 Dec); S137. GRH40.'),
]
for order, number, kind, text, tie, at, src, notes in rows4:
    VL.add({'playback_id': PB, 'view': '4', 'order': order, 'number': number, 'kind': kind, 'text': text, 'tie': tie, 'at': at, 'source_ids': src, 'how written': V4, 'notes': notes})

# ---- Colony names, in GEORGIA's style (the area label of sc-1775, level 0): the lead-up's own rows (Morgan, 12 Dec: "Show the names of the
# colonies in the same style and font as Georgia for all of this campaign"). A row of this page's own is drawn only on this page.
L = T('Labels')
NAMES = {'MASSACHUSETTS', 'RHODE ISLAND', 'CONNECTICUT', 'NEW YORK', 'NEW JERSEY', 'PENNSYLVANIA', 'DELAWARE', 'MARYLAND', 'VIRGINIA', 'NORTH CAROLINA', 'SOUTH CAROLINA', 'GEORGIA'}
L.rows[:] = [r for r in L.rows if not (r[0] in (PB, 'greene-sc-1781') and r[1] in NAMES and r[7] == 'area')]   # safe to run again: this page's colony rows are replaced
def label(pb, text, lat, lon, recon=''):
    L.rows.append([pb, text, '', str(lat), str(lon), '', '0', 'area', 'recon', '', recon])
# Positions were found by asking the page itself where a name is drawn clear of the forces, flags, numbers, clashes, the box and the buttons, at 1440x900 and 1920x1080
# (work/place.py, Fix 3). A name is drawn only where it fits, so a colony with no clear room inside it has no row: see the outcome note.
for name, lat, lon in (('NEW YORK', 42.1, -76.1), ('PENNSYLVANIA', 41.3, -77.6), ('MARYLAND', 39.6, -77.85)): label(PB, name, lat, lon, 'seaboard-1776')
# the southern names are this page's own, on every map of it (the lead-up's views skip the sc-1775 NORTH CAROLINA and GEORGIA, which sit under the box or
# under Southern Army, so that a colony is named once): Georgia west of the Savannah River, South Carolina below Orangeburg, Virginia above Staunton River
for name, lat, lon in (('VIRGINIA', 38.0, -78.95), ('NORTH CAROLINA', 35.8, -81.7), ('SOUTH CAROLINA', 33.3, -80.95), ('GEORGIA', 32.6, -82.0)): label(PB, name, lat, lon)
label('greene-sc-1781', 'SOUTH CAROLINA', 33.3, -80.95)
for v in '1234': setting('stepper.%s.skip_names' % v, json.dumps(['NORTH CAROLINA|sc-1775', 'GEORGIA|sc-1775']), "Base-map names this view leaves off: the sc-1775 NORTH CAROLINA and GEORGIA (the page's own names stand in their place)", 'Fix 3, colony names')

print('files written:', *[os.path.relpath(p, ROOT) for p in data_io.save()], sep='\n  ')
