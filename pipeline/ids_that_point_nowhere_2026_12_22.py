"""An id that points at nothing (22 Dec 2026, prompt 1C; code review of 22 Dec 2026, section 4 item 2; register W-29 (b) and (c)).

89 cells in five columns named something that is not on the sheet the schema points to, and tools/data_io.py only warned about them.
Morgan's answer on 22 Dec 2026 to the five remedies: "Yes, all five".

Rows changed here (through tools/data_io.py; no row removed, no order changed):
  1. Revolutionary War, Battles         GRNE added at the end: Greene's campaign, which 37 Events rows (CGE01 to CGE37) and the playback
                                        greene-carolina-campaign (record_battles) already named. Its campaign, name and first and last day are the
                                        playback's own row; no point is given. The id is printed in the battle file, so it is not renamed.
  3. Sources and notes, Gaps            SCG01 to SCG06: SCOR -> sc-orientation, the id the Hypotheses rows of that page use.
  4. Sources and notes, Gaps            G16, G17: "both" -> GETT; TREN, the two battles there were when they were written
                                        (pipeline/legacy/build_workbook.py counts "both" for Gettysburg and for Trenton).
  5. Punic Wars, Hypotheses             PWH-11 (Adys): alt_playback pw1-africa-and-sicily -> pw1-africa, the half of the split page that
                                        shows the fight at Adys (clash PWC-10).
Remedy 2 changes no row: SCH19 to SCH35 and CGH01 to CGH25 name playbacks, and the schema now lets that column.

The schema, by hand, in the same commit: "(warn)" is gone from Events.battle_id, Playbacks.record_battles, Hypotheses.battle_id,
Hypotheses.alt_playback and Gaps.battle_id, so --check fails on the next such cell; Hypotheses.battle_id and Gaps.battle_id may name a battle
or a playback. Chapters.order keeps "(warn)": a chapter may list a page before it is built.

No position, time, source, quotation or rating changes, and no battle file or page. Safe to run twice.
Run from the repository root:  python3 pipeline/ids_that_point_nowhere_2026_12_22.py   then tools/export_battles.py and tools/build.py.
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'tools'))
import data_io


def swap(T, key, column, old, new):
    """Set one id cell, only from the value this script was written for."""
    have = T.get(key, column)
    assert have in (old, new), '%s %s: %s is %r, not %r' % (T.sheet, key, column, have, old)
    T.set(key, {column: new})


def main():
    pb = data_io.table('Revolutionary War', 'Playbacks').get('greene-carolina-campaign')
    B = data_io.table('Revolutionary War', 'Battles')
    if not B.has('GRNE'):
        B.add({'battle_id': 'GRNE', 'campaign_id': pb['campaign_id'], 'name': pb['title'],
               'start_earliest': pb['time_start'], 'start_latest': pb['time_start'], 'end_earliest': pb['time_end'], 'end_latest': pb['time_end'],
               'notes': 'A campaign, not one battle: added 22 Dec 2026 so that the id the campaign page and its events (CGE01 to CGE37) already use has a row. '
                        'Name and dates are those of the playback greene-carolina-campaign; no point is given.'})
    G = data_io.table('Sources and notes', 'Gaps')
    for n in range(1, 7): swap(G, 'SCG%02d' % n, 'battle_id', 'SCOR', 'sc-orientation')
    for k in ('G16', 'G17'): swap(G, k, 'battle_id', 'both', 'GETT; TREN')
    swap(data_io.table('Punic Wars', 'Hypotheses'), 'PWH-11', 'alt_playback', 'pw1-africa-and-sicily', 'pw1-africa')
    for p in data_io.save(): print('written', os.path.relpath(p, data_io.ROOT))


if __name__ == '__main__':
    main()
