"""HIST 340 Greene lead-up: "MD" and "DE" on Views 1 and 3 at every screen size (23 Dec 2026).

Morgan, 23 Dec 2026, 09:52 PT: "on small screens i dont see "DE" or "MD" for those states. On big screens i dont see "Maryland" or "MD". These
should be fixed." He also agreed to fix D-431 (the Delaware and Maryland border runs into "DE"), and, on the thin line on phones: "yes short
line is ok on phones".

MD's label row sits under Baltimore, so the crowding rule dropped it at every size; DE ran into "Delaware Bay" and its west border.
  - name_at (1100 px wide and up): MD and DE get a place inside their state on Views 1 and 3;
  - name_small (new view setting): `at` is the same place for tablets (768 px wide and up and at least 600 px high), and `lead` is a list of
    places at sea, each with a thin line to a point inside the state, for phones;
  - skip_names: Views 1 and 3 leave off "Delaware Bay" (the row itself stays: greene-operational-brief owns it);
  - View lines, View 1 line 3: "recieves" is spelled "receives". No other word changes.
No label row, position, route, event, method, confidence or precision_m is touched.
Run once from the repository root; safe to run again.
"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import data_io

PAGE = 'greene-lead-up-1780'
AT = {'MD': [-76.45, 38.65], 'DE': [-75.34, 38.74]}
LEAD = {'MD': [[-74.6, 37.9, -75.4, 38.3], [-73.9, 37.5, -75.4, 38.3], [-73.3, 37.8, -75.4, 38.3], [-72.0, 38.4, -75.4, 38.3]],
        'DE': [[-74.0, 38.5, -75.3, 38.75], [-73.3, 38.4, -75.3, 38.75], [-73.3, 38.4, -75.4, 38.65], [-71.8, 38.6, -75.3, 38.75]]}
ASKED = 'Morgan, 23 Dec 2026: "on small screens i dont see "DE" or "MD" for those states. On big screens i dont see "Maryland" or "MD". These should be fixed."'


def main():
    S = data_io.table('Revolutionary War', 'Playback settings')
    rows = {(r[0], r[1]): r for r in S.rows}
    for n in (1, 3):
        key = (PAGE, 'stepper.%d.name_at' % n); r = rows[key]
        na = json.loads(r[2]); na.update(AT)
        why = r[4] if 'MD and DE, 23 Dec' in r[4] else r[4] + '; MD and DE, 23 Dec 2026: inside their states, clear of the borders (D-431)'
        S.set(key, value=json.dumps(na), why=why)
        key = (PAGE, 'stepper.%d.skip_names' % n); r = rows[key]
        sk = json.loads(r[2]); sk += [] if 'Delaware Bay' in sk else ['Delaware Bay']
        why = r[4] if 'Delaware Bay off' in r[4] else r[4] + '; Delaware Bay off, 23 Dec 2026: DE has no clear spot beside it'
        S.set(key, value=json.dumps(sk), why=why)
        key = (PAGE, 'stepper.%d.name_small' % n)
        value = json.dumps({k: {'at': AT[k], 'lead': LEAD[k]} for k in ('MD', 'DE')})
        what = 'Where MD and DE go on small screens: inside the state on a tablet, at sea with a thin line on a phone (name_small)'
        if key in rows: S.set(key, value=value)
        else: S.add({'playback_id': PAGE, 'setting': key[1], 'value': value, 'what it does': what, 'why': ASKED + ' On the line: "yes short line is ok on phones".'})
    V = data_io.table('Revolutionary War', 'View lines')
    col = V.head.index('text')
    r = [r for r in V.rows if r[0] == PAGE and str(r[1]) == '1' and str(r[2]) == '3'][0]
    if 'recieves' in r[col]: V.set((PAGE, r[1], r[2]), text=r[col].replace('recieves a letter from Washington', 'receives a letter from Washington'))
    data_io.save()


if __name__ == '__main__':
    main()
