"""HIST 340: the Greene brief is retired and the lead-up gets the fitted 1776 map (23 Dec 2026).

Morgan, 23 Dec 2026 (D-426): "this map should be retired. and this map should be used:" (the lead-up, View 1).
The brief was the only page that opened Sayer & Bennett's 1776 map fitted to the ground, which the lead-up tells its reader is in the map details
(the audit of 14 Dec 2026, D-258; Morgan agreed to host the scan on 10 Dec, D-126).
  - Maps: the brief's row, copied to greene-lead-up-1780 under its own map_id;
  - Playback settings: the brief's seven bases.4.* rows, copied to the lead-up as bases.5.*, naming that map. Hidden, as on the brief.
No row of the brief's is changed or removed: the lead-up borrows its seaboard map and its names. No position, date, source, confidence, box text or
camera is touched. The picture is copied into the lead-up's folder by hand (it is not a row).
Run once from the repository root; safe to run again.
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import data_io

OLD, NEW = 'greene-operational-brief', 'greene-lead-up-1780'
OLD_MAP, NEW_MAP = 'sayer-bennett-1776-fitted', 'sayer-bennett-1776-lead-up'
WHY = ('Morgan, 23 Dec 2026 (D-426, the brief retired): copied from the brief, so the fitted 1776 map still opens from the i button '
       '(audit of 14 Dec 2026, D-258; D-126)')


def main():
    M = data_io.table('Revolutionary War', 'Maps')
    rows = {r[M.head.index('map_id')]: dict(zip(M.head, r)) for r in M.rows}
    if NEW_MAP not in rows:
        M.add(dict(rows[OLD_MAP], playback_id=NEW, map_id=NEW_MAP))
    S = data_io.table('Revolutionary War', 'Playback settings')
    rows = {(r[0], r[1]): dict(zip(S.head, r)) for r in S.rows}
    old = [r for (p, k), r in rows.items() if p == OLD and k.startswith('bases.4.')]
    assert len(old) == 7, 'the brief has %d bases.4 rows, 7 expected' % len(old)
    other = [k for (p, k), r in rows.items() if p == NEW and k.startswith('bases.5.') and rows.get((NEW, 'bases.5.map'), {}).get('value') != NEW_MAP]
    assert not other, 'bases.5 is already taken on the lead-up: %s' % other
    for r in old:
        key = r['setting'].replace('bases.4.', 'bases.5.')
        if (NEW, key) not in rows:
            S.add(dict(r, playback_id=NEW, setting=key, value=NEW_MAP if key == 'bases.5.map' else r['value'], why=WHY))
    data_io.save()


if __name__ == '__main__':
    main()
