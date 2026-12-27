"""D-282, the opening sentences of View 1 of the lead-up lose their dash (Morgan, 26 Dec 2026). Rows only, found by id; safe to run twice.

His words: the opening sentence of an info box that sets the context before the numbered events should not start with a dash; and yes, the second
line loses its dash too. Lines 1 and 2 of View 1 of greene-lead-up-1780 go from kind `line` to kind `plain` (no dash, no indent). Line 3, the
dated "14 Oct" line, stays as it is. No text, source, place or time changes.

  python3 pipeline/greene_view1_dash_2026_12_26.py
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'tools'))
import data_io

T = data_io.table('Revolutionary War', 'View lines')
for order in (1, 2):
    T.set(('greene-lead-up-1780', 1, order), kind='plain')
data_io.save()
