"""Retire the South Carolina orientation page (SC-20; Morgan, 19 Dec 2026: "Delete this map, its replaced by this one" and the lead-up's View 1).

Morgan's choice on 20 Dec 2026 (the question in the chat): (a) remove the page and every link to it, keep every data row, the sc-1775
reconstruction and the player's orientation code; a one-line pointer to the lead-up stands at the old address; Cowpens loses its Previous link
and its hand-off from the orientation (and nothing else).

Rows changed (through tools/data_io.py; the data of the retired page itself is not touched):
  Next links          N01 removed (sc-orientation -> cowpens). It made Cowpens' Previous link, and the orientation's Next link.
  Playback settings   cowpens handoff.from, .center, .zoom, .units, .hold_seconds, .fade_seconds, .settle_seconds removed (Cowpens opens
                      on its own wide view, as every page does that has no hand-off).
Every other row stays, the orientation's 47 tracks, 74 labels, 36 clashes, 18 control places, 8 summaries, 24 settings and so on included:
the preview chapter's Cowpens opening view still takes its two symbols from the orientation's battle file.

Run once from the repository root:  python3 pipeline/sc_orientation_retire_2026_12_20.py   then tools/export_battles.py and tools/build.py.
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'tools'))
import data_io

WAR = 'Revolutionary War'


def main():
    nl = data_io.table(WAR, 'Next links')
    if nl.has('N01'):
        nl.remove('N01')
    ps = data_io.table(WAR, 'Playback settings')
    for s in ('handoff.from', 'handoff.center', 'handoff.zoom', 'handoff.units', 'handoff.hold_seconds', 'handoff.fade_seconds', 'handoff.settle_seconds'):
        if ps.has(('cowpens', s)):
            ps.remove(('cowpens', s))
    data_io.save()


if __name__ == '__main__':
    main()
