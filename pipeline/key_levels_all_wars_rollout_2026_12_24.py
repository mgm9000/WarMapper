"""D-114 and D-111, the roll-out to every war (Session F, second part, 24 Dec 2026).

Morgan saw the trial on Gettysburg (pipeline/key_levels_all_wars_trial_2026_12_24.py, pull request 246) and answered, 24 Dec 2026, 15:12 PT:
"1. Yes, with these changes: instead of writing all the text explaning unit size, show: XXXX Army, XXX Corps, XX Division, X Brigade,
III Regiment, II Battalion, I Company / Battery. 2. Roll this out to the other 6 battles. 3. Roll them out all at once. 4. Change Greene to
Infantry and Cavalry."

1. schema/settings.csv: key.shut.
2. The preset `all` takes the standard key, the worked-out front line and the levels that follow the zoom, so every page has them.
3. The preset `punic-wars` keeps what is the Punic Wars' own: the key in its ancient words (key.side_words False) and marks that fold into
   their army's mark (levels.to "army"). No Punic page draws anything else than before.
4. Gettysburg's eight trial rows come off: the preset now gives them.
5. Cowpens starts with its key shut (key.shut): open, it would lie over units in a third of the page's frames.
6. Cowpens, Guilford Courthouse and Trenton take a front-line gap of their own (flot.gap_m): small fields.
Safe to run again."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'tools'))
import data_io

p = os.path.join(data_io.schema_dir(), 'settings.csv'); rows = data_io.read_file(p)
if not any(r[0] == 'key.shut' for r in rows):
    at = next(k for k, r in enumerate(rows) if r[0] == 'key.side_words'); rows.insert(at, ['key.shut', 'true/false', 'SR-70: the standard key starts shut on this page (open, it would lie over its units); the reader opens it with a tap'])
    data_io.write_file(p, rows)

SAID = ('Morgan, 14 Dec 2026 (D-114): "Yes a standard key should be used for all wars. If unique or specific symbols are needed for a certain war then add '
        'them for that war only"; 24 Dec 2026 (D-111): "Build out for all wars"; and, after the trial on Gettysburg, 24 Dec 2026: "Roll this out to the '
        'other 6 battles"; "Roll them out all at once".')
ALL = [('key.standard', True, 'SR-70: the standard key on every page, in folding groups, a small picture and a word for each thing the page draws, only the rows the page uses; closed on a phone and open on a desktop, remembered for the visit only'),
       ('key.side_words', True, "SR-70: the key names each side in the war's own words (\"Union force\"), the arms as Infantry, Cavalry and Artillery, and the size marks as a list from XXXX Army to I Company / Battery"),
       ('flot.on', True, "SR-70: on a battle, a front line (FLOT) is drawn midway between two sides' lines where they face each other; worked out from the drawn positions, not from a source"),
       ('flot.gap_m', 1200, 'SR-70: the most metres between the two facing edges for a front line to be drawn there'),
       ('flot.strips', 14, 'SR-70: how many strips, across the way from one army to the other, the facing edges are taken in'),
       ('levels.overlap', 0.33, 'SR-69, on a battle page (not an orientation): units of one side whose marks overlap by more than this share of a mark are drawn as the unit above them, one mark with its name; their lines stay. Zooming in, or the units moving apart, brings them out again'),
       ('levels.swap_seconds', 0.7, "SR-69: seconds of the wall clock over which marks slide into the higher unit's mark or out of it; the clock is never held for it"),
       ('levels.to', 'nearest', 'SR-69: marks fold into the nearest unit above them all (two brigades of one division into that division), and only within their highest unit')]
PUNIC = [('key.side_words', False, "SR-70, the Punic Wars' own: the key keeps its ancient words (\"Roman\", \"a people acting for itself\"; Foot, Horse; the army, a main body, a wing)",
          'Morgan, 14 Dec 2026 (D-114): "If unique or specific symbols are needed for a certain war then add them for that war only". As built on 9 Dec 2026 (N-1); set here so the preset `all` does not change it.'),
         ('levels.to', 'army', "SR-69, the Punic Wars' own: marks fold into their army's mark, the highest unit above them",
          'Morgan, 9 Dec 2026 (N-5): "Overlap over a third"; overlapping units of one side show as the higher unit, the army. As built; set here so the preset `all` does not change it.')]
T = data_io.table('Sources and notes', 'Playback presets')
for preset, items in (('all', [(n, v, w, SAID) for n, v, w in ALL]), ('punic-wars', PUNIC)):
    for name, value, what, why in items:
        key = (preset, name); cells = {'value': value, 'what it does': what, 'why': why}
        if T.has(key): T.set(key, **cells)
        else: T.add(dict(preset=preset, setting=name, **cells))

G = data_io.table('U.S. Civil War', 'Playback settings')
for name in ('key.standard', 'key.side_words', 'flot.on', 'flot.gap_m', 'flot.strips', 'levels.overlap', 'levels.swap_seconds', 'levels.to'):
    if G.has(('gettysburg', name)): G.remove(('gettysburg', name))

R = data_io.table('Revolutionary War', 'Playback settings'); key = ('cowpens', 'key.shut')
cells = {'value': True, 'what it does': 'The standard key starts shut on this page: open, it would lie over units (the 7th Foot and its gun, Ogilvie, Brandon, McDowell) in 671 of 1,955 frames at 1440 by 900, because the camera that follows the action does not know the key is there',
         'why': 'D-114, the roll-out (24 Dec 2026). Measured in Session F; told to Morgan with the trial, who answered "Roll this out to the other 6 battles".'}
if R.has(key): R.set(key, **cells)
else: R.add(dict(playback_id='cowpens', setting='key.shut', **cells))

# 6. The front line on a small field. The shared 1,200 m is the Punic armies' scale (lines about a kilometre long). On a field where a line is
#    about 100 m long it takes every line for a facing line and reads each line only at its two ends, so the front line it drew at Cowpens ran
#    across the British advance. A battle's own gap, about two and a half of its lines' median length.
GAPS = {'cowpens': (200, 85), 'guilford-courthouse': (200, 84), 'trenton': (300, 125)}
for page, (gap, median) in GAPS.items():
    key = (page, 'flot.gap_m'); cells = {'value': gap, 'what it does': "SR-70: the most metres between the two sides' facing edges for a front line to be drawn there; this battle's own (the shared value is 1,200 m)",
                                        'why': 'D-114, the roll-out (24 Dec 2026): a small field. The lines here are about %d m long (median); at 1,200 m every line counted as facing and each was read only at its ends, and the front line came out across the advance. Measured in Session F.' % median}
    if R.has(key): R.set(key, **cells)
    else: R.add(dict(playback_id=page, setting='flot.gap_m', **cells))
print(data_io.save())
