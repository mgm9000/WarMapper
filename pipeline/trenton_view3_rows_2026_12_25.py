"""Trenton in four views, Prompt 5 (25 Dec 2026): View 3, the battle as the chapter shows it (claude/trenton-four-views-prompts.md). Only the chapter's
own sheets are written (Chapter display, Chapter view lines), so Trenton opened on its own is untouched. The box lines are the ones Morgan approved
(claude/trenton-four-views-p2-wording.md, "Every line is approved", 25 Dec 2026). Run from the repo root:

  python3 pipeline/trenton_view3_rows_2026_12_25.py

HELD (25 Dec 2026): three settings below are not on the sheet's list of allowed settings (schema/Chapter display.csv), and adding to that list
is a change to the data layout, which waits for Morgan and Opus. They are written only with --held, to measure what they would do.
"""
import json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(ROOT, 'tools'))
import data_io

CH, PAGE, BOOK = 'trenton-campaign', 'trenton', 'Sources and notes'
DAY = '1776-12-26T'
LEAD = 'trenton-lead-up-1776'

SETTINGS = [
    ('views.from', 'events', 'View 3 (Prompt 5): from the chapter the battle has one box of numbered key events, as Cowpens; the clock, the time bar and the page opened alone are unchanged'),
    ('views.all', {'hold_seconds': 2, 'zoom_seconds': 3, 'move_seconds': 2, 'glide': True, 'edge': True, 'tight': True},
     'Prompt 5: the New Jersey map stands 2 s, one slow move goes in to the crossing, and each later camera move takes 2 s'),
    ('views.each', [{'from': '1776-12-25T18:00', 'fit': [-74.886, 40.215, -74.754, 40.308]},
                    {'from': DAY + '07:30', 'fit': [-74.786, 40.2145, -74.755, 40.2335]},
                    {'from': DAY + '09:30', 'fit': [-74.892, 40.14, -74.64, 40.355]}],
     'Prompt 5: camera positions, each still while units move: the crossing and the march; the town (a third, wider one for the escape waits on a held setting)'),
    ('views.opening', {'fit': [-75.09, 39.97, -74.56, 40.41],
                       'forces': [{'page': LEAD, 'track': 'TL-WA2', 'row': 'TL-WA-02', 'label': 'Washington', 'field': True},
                                  {'page': LEAD, 'track': 'TL-RA', 'row': 'TL-RA-01', 'label': 'Rall', 'field': True}],
                       'posts': [{'page': LEAD, 'place': p, 'flag': True} for p in ('TLP07', 'TLP09', 'TLP10', 'TLP12', 'TLP13')]},
     "Prompt 5: the opening is View 2's window, with Washington, Rall and the nearest posts (Princeton, Bordentown, Mount Holly, Bristol, Newtown)"),
    ('views.pace', [{'from': '1776-12-25T18:00', 'rate': 4.5}, {'from': DAY + '07:30', 'rate': 1.15}, {'from': DAY + '09:30', 'rate': 4.5}],
     'Prompt 5: the march, the town and the escape each at its own pace, so that the whole takes about 130 s and symbols cross the screen at about Cowpens\'s speed'),
    ('playback.skip', [{'from': '1776-12-25T18:00', 'to': DAY + '03:00', 'after_seconds': 8, 'note': 'The crossing takes all night: on to 03:00, with the army over the river.'},
                       {'from': DAY + '11:29', 'to': DAY + '11:30', 'after_seconds': 0, 'note': '26 Dec: Washington recrosses the Delaware with 900 prisoners.'}],
     'Prompt 5: the night is jumped as on the page alone, but only after the opening has stood and the camera has gone in (8 s, not 2); and as the clock ends, a short line on what came next, in the words approved for View 4\'s line 1'),
    ('playback.groups', [], 'Prompt 5: in the wide view of the escape the page\'s own one-symbol garrison would stand again after it had surrendered, and hide the men who get away'),
    ('playback.formations.on', True, 'Prompt 5: from far out, in the wide view of the escape, the brigades in the town are drawn as their divisions, so that they pile up less'),
    ('playback.presenter.offer', True, 'As the other pages of the chapter'),
]

LINES = [  # text, tie (event; the row its number stands beside), sources, the pages
    ('**The crossing.** Ice and sleet put 2,400 men three hours behind.', 'TE01; T01', 'S21; S59', 'S21 p. 217; S59 pp. 42-43'),
    ('**Birmingham**, 06:00. Greene takes the upper road, Sullivan the River road.', 'TE05; T04', 'S59; S21', 'S59 p. 44; S21 p. 217'),
    ('**First shots**, 08:00. Greene attacks. Sullivan follows three minutes later.', 'TE06; T19', 'S21', 'S21 p. 218'),
    ('**American guns open** down the two main streets.', 'TE08; T24', 'S21; S59', 'S21 pp. 161, 165; S59 p. 47'),
    ('**The Hessian guns are lost** on King Street.', 'TE09; T34', 'S21; S59', 'S21 pp. 162-166, 218; S59 p. 47'),
    ("**The Princeton road is closed** by Fermoy's and Stephen's men.", 'TE17; T29', 'S21; S59', 'S21 pp. 163, 218; S59 p. 48'),
    ('**Rall counterattacks** into the town and is mortally wounded.', 'TE11; T39', 'S21; S59', 'S21 pp. 172-175; S59 pp. 47-48'),
    ('**Two Hessian regiments surrender.**', 'TE12; T41', 'S21; S59', 'S21 pp. 176-177, 181-182; S59 p. 48'),
    ('**The last Hessian regiment surrenders** by the creek, cut off from the bridge.', 'TE13; T51', 'S21; S59', 'S21 pp. 178-180, 183-185; S59 pp. 48-49'),
]


HELD = ('playback.skip', 'playback.groups', 'playback.formations.on')


def without_held(setting, value):
    """Without the held settings the page's one-symbol garrison would stand again, after it had surrendered, in any view as wide as the third camera
    position. So until they are allowed the camera stays on the town for the end, and the men who get away leave the screen, as on the page alone (D-434)."""
    if setting == 'views.each': return value[:2]
    if setting == 'views.pace': return value[:2] + [dict(value[2], rate=3.0)]   # slower at the end, seen from the town
    return value


def main():
    T = data_io.table(BOOK, 'Chapter display')
    rows = [r for r in SETTINGS if '--held' in sys.argv or r[0] not in HELD]
    for setting, value, why in rows:
        if '--held' not in sys.argv: value = without_held(setting, value)
        v = value if isinstance(value, str) else ('True' if value is True else json.dumps(value))
        key = (CH, PAGE, setting)
        if T.has(key): T.set(key, value=v, why=why)
        else: T.add(dict(chapter_id=CH, playback_id=PAGE, setting=setting, value=v, why=why))
    L = data_io.table(BOOK, 'Chapter view lines')
    for n, (text, tie, src, pages) in enumerate(LINES, 1):
        row = dict(chapter_id=CH, playback_id=PAGE, view='1', order=str(n), number=str(n), kind='line', text=text, tie=tie, at='', source_ids=src,
                   **{'how written': 'Approved by Morgan, 25 Dec 2026 (claude/trenton-four-views-p2-wording.md)', 'notes': pages})
        key = (CH, PAGE, '1', str(n))
        if L.has(key):
            L.set(key, **{k: v for k, v in row.items() if k not in ('chapter_id', 'playback_id', 'view', 'order')})
        else: L.add(row)
    data_io.save()
    print('%d settings and %d lines' % (len(rows), len(LINES)))


if __name__ == '__main__':
    main()
