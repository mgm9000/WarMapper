"""1 Dec 2026: the corrections from the Opus audit of the position rows of Mylae, Ecnomus and the Aegates (the project's review step;
Morgan: "Yes run the Opus Audit"). The audit's report is claude/punic-wars-session6-audit.md in the Project. It found the rows sound in
substance (every Polybius section says what is credited to it; the order of battle and of events follows him; nothing rated above low)
and listed 4 things that must be fixed, 15 that should be, and 11 notes. Each was checked again against the books and the Greek before
it was applied here. Run once, after pipeline/punic_ch1_battles_2026_11_30.py; run again it does nothing.

  python3 pipeline/punic_ch1_audit_2026_12_01.py && python3 tools/export_battles.py && python3 tools/build.py

What changes:
- citations: Lazenby p. 91, not 92, for the third and fourth squadrons left behind and for Hamilcar's signal; Goldsworthy p. 125, not Rankov
  p. 163, for Lutatius at Lilybaeum; a few fuller page lists; the books a row cross-checks against are now also in its source_ids;
- no implied ship numbers: a line's length is "about 30 m a ship" only where Polybius gives a number; the Roman line at Mylae and the
  Carthaginian line at the Aegates say they are not counts;
- the Aegates find ground: the rows say what each source was read for, and their location is rated low and "estimate" (no coordinates read);
- inference no longer stated as fact (Messana, the flight to seaward, the thin centre, masts left ashore, the legs of the wedge);
- PW-AE14 (the survivors at the Holy Isle) is `inferred`, not `stated`: Polybius has them making off toward it, not arriving;
- three positions moved so the map shows what the row says: PW-EC82 (the left wing caught, not escaped), PW-EC23 and PW-EC08 (the second
  squadron and Regulus behind Hanno, not at his flank); PW-MY11 and PW-MY16 drawn against the Roman line that holds them.
"""
import os, sys
import openpyxl

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, 'recon'))
import punic_ch1_battles_2026_11_30 as L

FE, FM = L.FE, L.FM
MARK = 'Opus audit, 1 Dec 2026'

# ---- whole-cell changes: row -> {column: value}
SET = {
    'PW-EC31': {'cross_checked_by': 'S214 p. 91; S199 p. 113'}, 'PW-EC41': {'cross_checked_by': 'S214 p. 91; S199 p. 113'}, 'PW-EC51': {'cross_checked_by': 'S214 p. 91; S199 p. 113'},
    'PW-EC03': {'cross_checked_by': 'S214 pp. 91-92, 96; S199 p. 113'}, 'PW-EC12': {'cross_checked_by': 'S214 pp. 91-92, 96; S199 p. 113'},
    'PW-EC07': {'cross_checked_by': 'S214 pp. 91-92; S199 p. 113'}, 'PW-EC22': {'cross_checked_by': 'S214 pp. 91-92; S199 p. 113'}, 'PW-EC62': {'cross_checked_by': 'S214 pp. 91-92; S199 p. 113'},
    'PW-EC71': {'cross_checked_by': 'S214 pp. 92-93; S199 p. 113'},
    'PW-EC10': {'activity': 'The right-hand leg of the wedge (drawn landward), in single file behind Manlius\'s six'},
    'PW-EC20': {'activity': 'The left-hand leg of the wedge (drawn to seaward), in single file behind Regulus\'s six'},
    'PW-EC60': {'activity': 'The centre of the long line, across the Roman course; the Romans see the line stretched thin (1.27.7)'},
    'PW-EC72': {'activity': 'Gone off to the open sea'},
    'PW-EC52': {'activity': 'Turned to seaward against Hanno, hard pressed until Regulus comes; then left in safety'},
    'PW-EC82': {'geometry': FE(-2.2, 4.0)},
    'PW-EC23': {'geometry': (FE(-1.6, -3.6), FE(-4.6, -3.2))},
    'PW-EC08': {'geometry': FE(-3.0, -3.8)},
    'PW-MY01': {'activity': 'Coming along the coast, presumably from Messana, on the news that the enemy is ravaging the land of Mylae'},
    'PW-MY02': {'activity': 'Grappling and boarding over the ravens; then turning the ravens on ships that come at the sides and sterns; then left in possession of the water as the Carthaginians flee'},
    'PW-MY10': {'source_pages': 'S196 1.23.3, 1.23.5-7'},
    'PW-MY11': {'geometry': (FM(-0.45, -0.5), FM(-0.45, 0.5))},
    'PW-MY16': {'geometry': FM(-0.45, 0.1)},
    'PW-MY15': {'cross_checked_by': 'S214 p. 71; S199 pp. 107-108'},
    'PW-MY23': {'activity': 'Breaking off and fleeing (drawn to seaward)', 'callout': 'The rest turn away. Polybius counts fifty Carthaginian ships lost, probably counting the first thirty (Lazenby).'},
    'PW-AE02': {'activity': 'Putting out into a head sea, stripped of all but what the fight needs, to bar the way to Eryx', 'cross_checked_by': 'S214 pp. 155-156; S199 pp. 124-125',
                'notes': 'That the Roman ships carried no masts is Goldsworthy\'s reading, which he calls probable (S199 p. 125); Polybius says only that they had put ashore everything but what the fight needed (1.61.3).'},
    'PW-AE03': {'activity': 'In a single line, prows to the enemy, across the Carthaginian course; then the fight: fifty sunk and seventy taken', 'coordinate_confidence': 'low', 'coord_source': 'estimate',
                'place_description': 'North-west of Phorbantia (modern Levanzo), on the drawn find ground', 'cross_checked_by': 'S214 p. 156; S199 pp. 124-125'},
    'PW-AE13': {'coordinate_confidence': 'low', 'coord_source': 'estimate', 'place_description': 'North-west of Phorbantia (modern Levanzo), on the drawn find ground', 'cross_checked_by': 'S214 p. 156; S199 p. 125'},
    'PW-AE04': {'cross_checked_by': 'S214 p. 157; S199 p. 125'},
    'PW-AE10': {'cross_checked_by': 'S214 p. 155; S201 p. 163; S199 p. 124'},
    'PW-AE14': {'position_method': 'inferred', 'activity': 'The survivors, masts raised again, make off toward the Holy Isle before a wind that has shifted',
                'source_wording': 'Polybius 1.61.7: the rest raised their masts and, the wind having by good luck gone round to help them, made off toward the Holy Isle.',
                'coordinate_basis': 'Drawn at the island Polybius names, at the point of the names index (PN-HIERA), off its east side. He has the survivors making off toward the Holy Isle (1.61.7), not arriving there; '
                                    'Lazenby (S214 pp. 156-157) reads him as implying that the fleet went back to Carthage. So the row is inferred, not stated.',
                'cross_checked_by': 'S214 pp. 156-157; S199 p. 125', 'source_pages': 'S196 1.61.7; S214 pp. 156-157'},
}
# ---- part-of-cell changes: (rows, column, old, new); every old text must be found exactly once in each row named
AE_OLD = ('The fight is drawn on the ground where the survey found the rams: the main concentration of wreckage, about 4 km2 at 70 to 90 m (S222), about 7 km north-west of Levanzo (S223). '
          'No coordinates were read: the point is set from that distance and bearing, good to about 3 km. The lie and the length of the line are drawn, about 30 m a ship. ')
AE_NEW = ('The fight is drawn on the find ground: S222 puts the main concentration of wreckage over about 4 km2 at 70 to 90 m between Marettimo and Levanzo; S223 has one ram raised about 7 km north-west of Levanzo at 75 to 95 m. '
          'No coordinates were read: the line is centred on a circle of that area drawn 7 km north-west of Levanzo, good to about 3 km, and runs beyond it at both ends. ')
AE_ROM = 'The lie and the length of the line are drawn, about 30 m a ship for the 200 ships Polybius gives (1.59.8). '
AE_CAR = 'The lie and the length of the line are drawn and are not a count of ships: Polybius gives no Carthaginian number (Diodorus 250, as Lazenby cites him, S214 pp. 153-155; PWH-36). '
MY = ['PW-MY01', 'PW-MY02', 'PW-MY10', 'PW-MY11', 'PW-MY15', 'PW-MY16', 'PW-MY20', 'PW-MY21', 'PW-MY22']
PART = [
    (MY, 'coordinate_basis', 'Polybius places the fight only off the land of Mylae (1.23.2), and the Romans came from the east, from Messana (presumably Messana:',
     'Polybius says only that Duilius sailed on hearing that the enemy was plundering the land of Mylae (1.23.2); that the fight was off Mylae is Lazenby\'s reading (S214 p. 70). The Romans came from the east (presumably from Messana:'),
    (['PW-MY01', 'PW-MY02'], 'coordinate_basis', 'The length of the line is drawn so it can be read, about 30 m a ship; Polybius gives the Romans no number and no formation (PWH-21, PWH-42). ',
     'The length of the line is drawn so that it can be read and is not a count of ships: Polybius gives the Romans no number and no formation (PWH-21, PWH-42). '),
    (['PW-MY15'], 'coordinate_basis', 'Placed with the leading ships because it was taken with them (1.23.7); where it sailed in the fleet is not said.',
     'Placed with the leading ships because it was taken with them (1.23.7); Goldsworthy (S199 p. 107) puts it in the van, which Polybius does not say.'),
    (['PW-MY11', 'PW-MY16'], 'coordinate_basis', 'No source gives a place on the water. ', 'No source gives a place on the water. Drawn against the Roman line, whose ravens hold it (1.23.6). '),
    (['PW-EC01', 'PW-EC05', 'PW-EC10', 'PW-EC20'], 'coordinate_basis',
     'The first squadron is drawn on the landward leg under Manlius and the second on the seaward leg under Regulus: Lazenby\'s reading (S214 p. 87: probably), not Polybius\'s words (PWH-40). ',
     'That Regulus led the second squadron follows from Polybius 1.28.7 (he takes its undamaged ships to the triarii); Lazenby (S214 p. 96) gives Manlius the first. Manlius on the right and Regulus on the left is Lazenby\'s reading, '
     'which he calls probable (p. 87); on a north-west course along this coast the right is the landward side, so the first squadron is drawn landward (PWH-40). '),
    (['PW-EC82'], 'coordinate_basis', 'The few that got away, drawn up the coast toward Heraclea: Polybius says along the shore (1.28.12), not which way.',
     'Drawn between the third squadron and the consuls, where Polybius has it surrounded (1.28.12). The few ships that slipped away along the shore are not drawn.'),
    (['PW-EC23'], 'coordinate_basis', 'Drawn on the far side of Hanno\'s wing from the triarii: Polybius has Hanno caught between the two (1.28.8-9).',
     'Drawn to seaward of Hanno\'s wing, behind it as it faces the triarii: Polybius has Hanno attacked in front and from behind (1.28.8-9).'),
    (['PW-EC32'], 'coordinate_basis', 'Drawn about a kilometre off today\'s shore: Polybius says against the land (1.28.10), not where.',
     'Drawn about 2 km off today\'s shore: Polybius says against the land (1.28.10), not where, and not how it came there (Lazenby, S214 p. 96, offers two guesses: forced back by the Carthaginian left, or making for the shore itself).'),
    (['PW-EC13', 'PW-EC24'], 'coordinate_basis', 'from which side the consuls came is not said.', 'from which side the consuls came is not said by Polybius (Goldsworthy, S199 p. 114, has them come from two directions).'),
    (['PW-AE03'], 'coordinate_basis', AE_OLD, AE_NEW + AE_ROM), (['PW-AE12', 'PW-AE13'], 'coordinate_basis', AE_OLD, AE_NEW + AE_CAR),
]
# ---- rows outside Positions that say the same things
OTHER = [
    ('Phases', 'phase_id', 'PH-PW-AE5', 'text', 'raise their masts and run back to the Holy Isle', 'raise their masts and make off toward the Holy Isle'),
    ('Events', 'event_id', 'PWE-AE5', 'summary', 'the surviving Carthaginian ships run back to the Holy Isle', 'the surviving Carthaginian ships make off toward the Holy Isle'),
    ('Hypotheses', 'hypothesis_id', 'PWH-21', 'reading_a', 'Losses: fifty Carthaginian ships, the first thirty among them (1.23.7, 1.23.10).', 'Losses: fifty Carthaginian ships (1.23.10), probably counting the first thirty (Lazenby p. 71).'),
    ('Assignments', 'unit_id', 'PW-MY-VAN', 'strength / equipment', 'Thirty ships (Polybius 1.23.7).', 'Thirty ships (Polybius 1.23.7), the flagship one of them as Lazenby (p. 71) and Goldsworthy (p. 108) read him.'),
    ('Assignments', 'unit_id', 'PW-MY-FLAG', 'strength / equipment', 'One ship.', 'One ship, counted among the first thirty (Lazenby p. 71; Goldsworthy p. 108): the fleet is 130, not 131.'),
    ('Gaps', 'gap_id', 'PWG-15', 'status in v2', 'Open (new on 30 Nov 2026, Session 6).', 'Closed 1 Dec 2026: the Opus audit was run and its corrections applied (pipeline/punic_ch1_audit_2026_12_01.py; claude/punic-wars-session6-audit.md).'),
]
ABOUT4 = ('and the lines are drawn long enough to read, at about 30 metres of line for each ship.',
          'and the lines are drawn long enough to read: about 30 metres of line for each ship where Polybius gives a number of ships, and no count is meant where he gives none.')
ABOUT3_AE = ('The fight is drawn on the ground where survey ships and divers have found bronze rams and helmets on the sea floor since 2005: between Marettimo and Levanzo at 70 to 90 m, with one ram published as raised about 7 km '
             'north-west of Levanzo. That ground is shaded on the map. Its exact spot is good to about 3 km: no coordinates were read.')


def main():
    war = openpyxl.load_workbook(L.WAR); ws = war['Positions']; h = [c.value for c in ws[1]]; col = lambda k: h.index(k)
    rows = {r[0].value: r for r in ws.iter_rows(min_row=2) if r[0].value}
    if MARK in (rows['PW-AE14'][col('reviewer_notes')].value or ''): print('the audit corrections are already in the workbook: nothing done'); return
    for pid, kv in SET.items():
        r = rows[pid]
        for k, v in kv.items():
            if k == 'geometry':
                line = isinstance(v[0], tuple); a, b = v if line else (v, None)
                assert (r[col('geometry')].value == 'line') == line, pid
                r[col('lat')].value, r[col('lon')].value = a
                if line: r[col('line_end_lat')].value, r[col('line_end_lon')].value = b
            else: r[col(k)].value = v
    for ids, k, old, new in PART:
        for pid in ids:
            c = rows[pid][col(k)]; assert (c.value or '').count(old) == 1, (pid, k, old[:60]); c.value = c.value.replace(old, new)
    for pid, r in rows.items():
        if not pid.startswith(('PW-MY', 'PW-EC', 'PW-AE')): continue
        # a book a row is cross-checked against is one of its sources: list it (the audit's note on the convention)
        have = [s.strip() for s in r[col('source_ids')].value.split(';')]
        cited = [s for s in ('S199', 'S201', 'S214', 'S222', 'S223') if s in (r[col('cross_checked_by')].value or '') + ' ' + (r[col('source_pages')].value or '')]
        r[col('source_ids')].value = '; '.join(sorted(set(have) | set(cited), key=lambda s: int(s[1:])))
        r[col('reviewer_notes')].value = MARK + (': corrected' if pid in SET or any(pid in p[0] for p in PART) else ': no change')
    for sheet, key, kid, k, old, new in OTHER:
        w = war[sheet]; hh = [c.value for c in w[1]]; r = next(r for r in w.iter_rows(min_row=2) if r[hh.index(key)].value == kid); c = r[hh.index(k)]
        assert (c.value or '').count(old) == 1, (sheet, kid, old[:50]); c.value = c.value.replace(old, new)
    w = war['Playback settings']; n = 0
    for r in w.iter_rows(min_row=2):
        if r[0].value in ('mylae', 'ecnomus', 'aegates') and r[1].value == 'about.4': assert r[2].value.count(ABOUT4[0]) == 1; r[2].value = r[2].value.replace(*ABOUT4); n += 1
        if r[0].value == 'aegates' and r[1].value == 'about.3': r[2].value = ABOUT3_AE; n += 1
    assert n == 4, n
    war.save(L.WAR)
    # the rows as they now stand must still be at sea, and so must every move between them
    L.POS[:] = []
    w2 = openpyxl.load_workbook(L.WAR, read_only=True)['Positions']; it = w2.iter_rows(values_only=True); hh = next(it)
    for r in it:
        d = dict(zip(hh, r))
        if d['pos_id'] and str(d['pos_id']).startswith(('PW-MY', 'PW-EC', 'PW-AE')): L.POS.append(d)
    bad = L.sea_check(); assert not bad, bad
    print('audit corrections applied: %d rows changed, %d checked with no change; every row and move still at sea' % (
        sum(1 for p in rows if p in SET or any(p in q[0] for q in PART)), sum(1 for p in rows if p.startswith(('PW-MY', 'PW-EC', 'PW-AE')) and not (p in SET or any(p in q[0] for q in PART)))))


if __name__ == '__main__':
    main()
