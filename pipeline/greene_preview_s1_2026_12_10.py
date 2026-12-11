"""HIST 340 Greene preview, Session 1 (10 Dec 2026, Opus): the chapter and how its two built pages are shown from it.

Morgan's decisions (10 Dec 2026; claude/hist-340-greene-session1-design.md): a separate preview chapter, hist-340-greene, unlisted and noindex;
the built pages change only when opened from it (?chapter=hist-340-greene); sc-orientation opens at 20 Dec 1780 with only the 1780 clashes;
Cowpens and Guilford are drawn with their result there, with "Open the full battle" (answer A2); the standard key in this war's words;
presenter mode offered, off by default. No row of history is written here: the gates, objectives, plans and boxes come with the sessions
that read the sources. The two pages not yet built (greene-operational-brief, greene-sc-1781) are in the order and skipped until they exist.

  python3 pipeline/greene_preview_s1_2026_12_10.py     (once; then python3 tools/export_battles.py)
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'tools'))
import data_io

SN = 'Sources and notes'
C = data_io.table(SN, 'Chapters')
if not C.has('hist-340-greene'):
    C.add({'chapter_id': 'hist-340-greene', 'course_id': 'hist-340', 'title': "Greene's southern campaign, 1780 to 1781 (preview)",
           'order': 'greene-operational-brief; sc-orientation; greene-carolina-campaign; greene-sc-1781', 'noindex': True,
           'notes': 'Preview chapter for HIST 340, class 2 (16 Jan). Unlisted: no link from the course page or any page. Promotion is Session 7 and Morgan\'s decision alone.'})
D = data_io.table(SN, 'Chapter display')
WHY_KEY = "Settled 10 Dec 2026 (item 4): the Punic key adapted, this war's symbols, no ancient marks"
rows = [
    ('sc-orientation', 'opens_at', '1780-12-20', 'Settled 10 Dec 2026 (item 8): the overview opens at 20 Dec 1780'),
    ('sc-orientation', 'clashes.from', '1780-01-01', 'Settled 10 Dec 2026 (item 8): only the 1780 clashes in the Carolinas, nothing earlier'),
    ('sc-orientation', 'clashes.result', '["SCC39"]', 'Morgan, 10 Dec 2026 (A2): Cowpens with its result, not "battle ahead"; Next goes to the campaign'),
    ('sc-orientation', 'battle_links', '["cowpens"]', 'Settled 10 Dec 2026 (item 10): "Open the full battle" (BP-34)'),
    ('greene-carolina-campaign', 'clashes.result', '["CGC09"]', 'Morgan, 10 Dec 2026 (A2): Guilford with its result'),
    ('greene-carolina-campaign', 'battle_links', '["guilford-courthouse"]', 'Settled 10 Dec 2026 (item 10)'),
]
for pb in ('sc-orientation', 'greene-carolina-campaign'):
    rows += [(pb, 'playback.key.standard', 'True', WHY_KEY), (pb, 'playback.key.side_words', 'True', WHY_KEY),
             (pb, 'playback.presenter.offer', 'True', 'Settled 10 Dec 2026 (item 7): presenter mode, off by default, on the preview\'s pages only until promotion'),
             (pb, 'playback.boxes.read', '{"words_second": 3, "floor_seconds": 4, "wait_seconds": 20}', 'Morgan, 10 Dec 2026: the opening boxes wait for Next; every other box follows SR-66 (read at 3 words a second, 4 s at least)'),
             (pb, 'playback.boxes.read_alone', 'True', 'SR-66 without the Punic lifecycle (SR-55 is not taken onto the built pages: A3)')]
for pb, s, v, why in rows:
    if not D.has(('hist-340-greene', pb, s)): D.add({'chapter_id': 'hist-340-greene', 'playback_id': pb, 'setting': s, 'value': v, 'why': why})
data_io.save()
print('done')
