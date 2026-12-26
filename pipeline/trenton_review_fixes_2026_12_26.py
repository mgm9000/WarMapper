"""Trenton in four views: the first round of fixes from Morgan's own review (Prompt 7; D-496, D-497). Rows only, found by id; safe to run twice.
No unit, place, time of an event, route or rating moves.

- D-496, his review list, row 3 ("Yes"): "Trenton" is written twice in View 2, once by the town and once by the battle ahead. The battle ahead
  now carries its name only where the town's finds no room, as at 1440 wide (stepper.2.skip_names takes a clash's id since today).
- D-497, his message of 26 Dec 2026: "View 4, event 4 info should be highlighted 2 seconds earlier". Line 4 and its number come on as Cornwallis sets
  out from Princeton, not as he reaches Maidenhead. `at` is when the line lights, not a time any source gives: the row TA-CO-03 keeps its hour.

  python3 pipeline/trenton_review_fixes_2026_12_26.py
"""
import json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'tools'))
import data_io
RW = 'Revolutionary War'

data_io.table(RW, 'Playback settings').set(('trenton-lead-up-1776', 'stepper.2.skip_names'), value=json.dumps(['Trenton', 'TLC03']))
V = data_io.table(RW, 'View lines')
V.set(('trenton-aftermath-1777', '1', '4'), at='1777-01-02 06:10',
      notes='Pages: S59 pp. 55-58; S21 pp. 257-262. `at`, 26 Dec 2026 (D-497): lit 2 seconds earlier in play, as he sets out; not a sourced hour.')
data_io.save()
