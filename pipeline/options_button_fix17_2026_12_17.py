"""Fix 17 of the Greene chapter (17 Dec 2026): one Options button on every map.

  python3 pipeline/options_button_fix17_2026_12_17.py            # a dry run
  python3 pipeline/options_button_fix17_2026_12_17.py --write    # writes the rows; then the export, the build and the checks

Morgan, 15 Dec 2026, 18:44 PT: "Move 'Type of Map', 'Follow the Action', 'Map Option' and 'Battle Options' all under a small button under the hide the text
button on the right side of the map. Label the button 'Options'. When it is clicked open up the full range of options on the right side reading pane."
17 Dec, on the mock: "put the option button at the top of the stack of buttons on the right hand side"; scope: "Every page now".

One row: the preset `all` gets controls.options, so every playback page has the button; and its line in schema/settings.csv. No battle row is touched.
Safe to run any number of times.
"""
import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(ROOT, 'tools'))
import data_io

KEY = ('all', 'controls.options')
ROW = {'value': True,
       'what it does': 'One Options button, at the top of the buttons on the right of the map, in place of the row of menus over the map. It opens the text pane on Type of map, Follow the action, Map options and Battle options, all at once. Off: the row of menus, as before',
       'why': 'Morgan, 15 Dec 2026 ("All maps ... Label the button \'Options\'"); 17 Dec 2026 ("at the top of the stack of buttons on the right hand side"; "Every page now"). Fix 17, D-342 to D-348; SR-24.'}
LINE = ['controls.options', 'true/false', 'one Options button in place of the row of menus over the map (Fix 17)']


def main(write):
    T = data_io.table('Sources and notes', 'Playback presets'); has = T.has(KEY); print('Playback presets', KEY, 'is there' if has else 'to add')
    p = os.path.join(data_io.schema_dir(), 'settings.csv'); rows = data_io.read_file(p); there = any(r[0] == LINE[0] for r in rows); print('schema/settings.csv', LINE[0], 'is there' if there else 'to add')
    if not write: return
    T.set(KEY, **ROW) if has else T.add(dict(ROW, preset=KEY[0], setting=KEY[1])); data_io.save()
    if not there:
        at = next(i for i, r in enumerate(rows) if i and r[0] > LINE[0]); rows.insert(at, LINE); data_io.write_file(p, rows)


if __name__ == '__main__': main('--write' in sys.argv)
