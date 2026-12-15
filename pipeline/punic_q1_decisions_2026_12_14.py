"""Q-1 (Morgan's decisions of 14 Dec 2026), the battle-data part: PWH-108 (D-25), PWH-40 (D-32) and D-36, through tools/data_io.py (SR-23).
Safe to run any number of times: every cell is set to the same value each time (a sentence is added to a history or a note only if it is not
there already).

  python3 pipeline/punic_q1_decisions_2026_12_14.py
  python3 tools/export_battles.py && python3 tools/build.py
  python3 tools/export_battles.py --check && python3 tools/consistency_check.py --against main

Morgan's words: D-25 "as placed. It was a slip"; D-32 "Confirmed."; D-36 "Use the Licata reading and dates".

D-36 (a): the five chapter positions at the battle point (T1c-RF-09, T1c-RA-10, T1c-CF-09, T1e-RF-01, T1e-CF-01) stay `inferred` (low, 10 km).
Only a note is added to each row. No coordinate, rating or method changes.

D-36 (b): the 1c ordering dates (never printed; date_precision year) move to the Licata reading, which has the fleets meet 7 km from where the
Romans embarked: the fleet and the army at Ecnomus 20 June -> 28 June (T1c-RF-08, T1c-RA-09; event PWE-14), the fight 1 July -> 29 June
(T1c-RF-09, T1c-RA-10, T1c-CF-09; event B2). No source gives a day: Polybius 1.25.7-26.16 has the Roman fleet put in at Ecnomus, take the
army aboard in four squadrons and put out; the Carthaginians lie at Heraclea Minoa (1.25.9) and are on the sea when the Romans come out
(1.27.1-2). Lazenby pp. 84-85, 90: the fleets meet near the embarkation point. So the arrival day and the fight are one day apart, the
embarkation between them, and the fight falls in the last days of June, after the Carthaginian fleet's stop at Heraclea Minoa on 25 June
(T1c-CF-08, not moved). 1e's opening rows (T1e-RF-01, T1e-CF-01, event B2-1e) stay at 1 July: it is 1e's first day (Playbacks pw1-africa,
the army's valid_from, the camera plan), and moving them would put them before their own playback's start.
"""
import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import data_io

BOOK = 'Punic Wars'
WHEN = '14 Dec 2026'


def add(text, sentence):
    """The cell's text with the sentence added once."""
    return text if sentence in text else (text.rstrip() + ' ' + sentence).strip()


# ---------------------------------------------------------------- PWH-108 (D-25) and PWH-40 (D-32)
H = data_io.table(BOOK, 'Hypotheses')

r = H.get('PWH-108')
H.set('PWH-108', status='Decided', decided_by='Morgan', decided_on='2026-12-14', reviewed_on='2026-12-14',
      adopted_because=add(r['adopted_because'], 'Morgan, 14 Dec 2026 (D-25): as placed; Lazenby p. 53 "eastwards" is a slip.'),
      next_step='',
      history=add(r['history'], 'Q-1 (Sonnet), 14 Dec 2026: D-25, Morgan: "as placed. It was a slip". The Po crossing stands as placed; no position moves.'))

r = H.get('PWH-40')
H.set('PWH-40', status='Decided', decided_by='Morgan', decided_on='2026-12-14', reviewed_on='2026-12-14',
      adopted_because=add(r['adopted_because'], 'Morgan, 14 Dec 2026 (D-32): confirmed; the consuls as Lazenby and Polybius have them.'),
      next_step=r['next_step'].replace('For Morgan under D-08: confirm.', 'Confirmed by Morgan, 14 Dec 2026 (D-32).'),
      history=add(r['history'], 'Q-1 (Sonnet), 14 Dec 2026: D-32, Morgan: "Confirmed." Lazenby (p. 96) and Polybius 1.28.7 stand; no position moves.'))

# ---------------------------------------------------------------- D-36 (a): the five chapter positions stay inferred
P = data_io.table(BOOK, 'Positions')
NOTE_A = ('Q-1 (Sonnet), 14 Dec 2026: D-36 (a), Morgan: "Use the Licata reading and dates". The row stays inferred, low, 10 km: '
          'it is not made stated on Goldsworthy\'s maps.')
for pid in ('T1c-RF-09', 'T1c-RA-10', 'T1c-CF-09', 'T1e-RF-01', 'T1e-CF-01'):
    assert P.get(pid, 'position_method') == 'inferred', pid
    P.set(pid, notes=add(P.get(pid, 'notes'), NOTE_A))

# ---------------------------------------------------------------- D-36 (b): the 1c ordering dates
MOVES = {  # pos_id: (from, to)
    'T1c-RF-08': ('-0255-06-20', '-0255-06-28'), 'T1c-RA-09': ('-0255-06-20', '-0255-06-28'),
    'T1c-RF-09': ('-0255-07-01', '-0255-06-29'), 'T1c-RA-10': ('-0255-07-01', '-0255-06-29'), 'T1c-CF-09': ('-0255-07-01', '-0255-06-29')}
LABEL = {'-0255-06-20': '20 June', '-0255-07-01': '1 July', '-0255-06-28': '28 June', '-0255-06-29': '29 June'}
NOTE_B = ('Q-1 (Sonnet), 14 Dec 2026: D-36 (b), the Licata reading: ordering date moved from %s to %s (never printed; no source gives a day).')
for pid, (old, new) in MOVES.items():
    row = P.get(pid)
    for col in ('start_earliest', 'start_latest', 'end_earliest', 'end_latest'):
        assert row[col] in (old, new), (pid, col, row[col])
    P.set(pid, start_earliest=new, start_latest=new, end_earliest=new, end_latest=new,
          notes=add(row['notes'], NOTE_B % (LABEL[old], LABEL[new])))

E = data_io.table(BOOK, 'Events')
for eid, (old, new, label) in {'PWE-14': ('-0255-06-20', '-0255-06-28', ('20 June', '28 June')),
                               'B2': ('-0255-07-01', '-0255-06-29', ('1 July', '29 June'))}.items():
    assert E.get(eid, 'playback_at') in (old, new), eid
    E.set(eid, playback_at=new,
          notes=add(E.get(eid, 'notes'), 'Q-1 (Sonnet), 14 Dec 2026: D-36 (b), the Licata reading: playback_at moved from %s to %s (an ordering date, never printed).' % label))

print('written:', *[os.path.relpath(p, ROOT) for p in data_io.save()], sep='\n  ')
