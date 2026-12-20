"""HIST 340 Greene chapter, Fix 22 (Sonnet, 20 Dec 2026): lead-up View 1's "DE" no longer sits under a boundary line on a phone.

check_fix8 failed at 390x844 on View 1: "lines through colony names: name DE x SB76-BND-26" (the Delaware boundary line passes through the two letters).
Narrower than 1100 px the player ignores a view's name_at (SR: the places were chosen at 1280 px and wider) and draws each colony name where the Labels
sheet puts it: DE at 39.05 N, 75.36 W on the seaboard map. At 1280, 1440 and 1920 wide the view's own place is used and the line stands clear. The Labels
row for DE on that map moves 0.06 degrees east, to 75.30 W. Probed at 390x844 and 861x700 (the widths that use the row): no boundary line crosses the
letters, and none at 75.33 or 75.27 W either, so the place is not on the edge of the clear ground. One cell of Labels (lon); no position, route, event,
method, confidence or precision_m is touched, and the desktop picture is as it was (the view's own name_at is unchanged).
Run once from the repository root; safe to run again.
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import data_io

REV = 'Revolutionary War'


def main():
    L = data_io.table(REV, 'Labels')   # no key: the row is found by what it holds
    h = L.head; at = {c: h.index(c) for c in ('playback_id', 'text', 'recon', 'lon')}
    hits = [r for r in L.rows if r[at['playback_id']] == 'greene-lead-up-1780' and r[at['text']] == 'DE' and r[at['recon']] == 'seaboard-1776']
    assert len(hits) == 1, 'expected one DE row on the seaboard map, found %d' % len(hits)
    hits[0][at['lon']] = '-75.3'
    data_io.save()


if __name__ == '__main__':
    main()
