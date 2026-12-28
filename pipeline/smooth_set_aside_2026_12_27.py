"""Symbols that hop on Cowpens and Guilford Courthouse opened alone (D-453, D-540). Morgan, 27 Dec 2026: "Fix now and provide a stand along prompt for the
hopping"; his rule of 24 Nov 2026: symbols move smoothly, with no jumping.

Two rows and a line in schema/settings.csv: rules.set_aside "slide" on those two pages, so a symbol moved aside to make room slides there and back. No place,
time, route, pace or camera row is touched, and no other page has the setting. Safe to run any number of times.

  python3 pipeline/smooth_set_aside_2026_12_27.py --write
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'tools'))
import data_io

SETTING = 'rules.set_aside'
ROW = {'value': 'slide', 'what it does': 'A symbol moved aside to make room for its neighbours slides there and back, and keeps its side, when this page is opened without a chapter',
       'why': 'Morgan, 27 Dec 2026 (D-453): "Fix now and provide a stand along prompt for the hopping"; his rule of 24 Nov 2026: symbols move smoothly, with no jumping.'}
LINE = [SETTING, 'text', '"slide": on a battle opened alone, a symbol moved aside to make room slides there and back; unset, it is put there at once']


def main(write):
    T = data_io.table('Revolutionary War', 'Playback settings')
    p = os.path.join(data_io.schema_dir(), 'settings.csv'); rows = data_io.read_file(p); there = any(r[0] == SETTING for r in rows)
    print('schema/settings.csv', SETTING, 'is there' if there else 'to add')
    if write and not there: rows.insert(next(i for i, r in enumerate(rows) if i and r[0] > SETTING and not r[0].startswith('rules.pace')), LINE); data_io.write_file(p, rows)
    for page in ('cowpens', 'guilford-courthouse'):
        key = (page, SETTING); has = T.has(key); print('Playback settings', key, 'is there' if has else 'to add')
        if write: T.set(key, **ROW) if has else T.add(dict(ROW, playback_id=page, setting=SETTING))
    if write: data_io.save()


if __name__ == '__main__': main('--write' in sys.argv)
