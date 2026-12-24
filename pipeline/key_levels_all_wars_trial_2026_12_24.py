"""D-114 and D-111 for the other wars, the trial on one battle (Session F, 24 Dec 2026).

Morgan, 14 Dec 2026 (D-114): "Yes a standard key should be used for all wars. If unique or specific symbols are needed for a certain war then
add them for that war only". Morgan, 24 Dec 2026 (D-111): "Build out for all wars". Both briefs say: try it on one other battle first, show
Morgan, then roll out. This script is the trial: Gettysburg takes the standard key (SR-70), the worked-out front line and the levels that
follow the zoom (SR-69), as its own rows. The shared presets are not touched, so no other page changes. The roll-out, after Morgan has seen
it, moves these rows to the preset `all` and takes them off this battle.

1. schema/settings.csv: key.side_words (until now set only from a chapter) and the new levels.to.
2. U.S. Civil War, Playback settings, gettysburg: eight rows.
Safe to run again."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'tools'))
import data_io

p = os.path.join(data_io.schema_dir(), 'settings.csv'); rows = data_io.read_file(p); have = {r[0] for r in rows}
NEW = [('key.side_words', 'true/false', "SR-70: the key names each side in the war's own words (\"Union force\"), and the size marks as ranks of command", 'key.standard'),
       ('levels.to', 'text', 'SR-69: "nearest" folds overlapping marks into the nearest unit above them all (a war with corps, divisions and brigades); unset, into the highest (the Punic armies)', 'levels.swap_seconds')]
for name, typ, note, after in NEW:
    if name in have: continue
    at = next(k for k, r in enumerate(rows) if r[0] == after); rows.insert(at + 1, [name, typ, note]); have.add(name)
# the file is kept in order of name: levels.overlap, levels.swap_seconds, levels.to; key.side_words before key.standard
order = [r[0] for r in rows[1:]]
i, j = order.index('key.side_words'), order.index('key.standard')
if i > j: rows.insert(j + 1, rows.pop(i + 1))
data_io.write_file(p, rows)

WHY114 = ('D-114 (Morgan, 14 Dec 2026: "Yes a standard key should be used for all wars. If unique or specific symbols are needed for a certain war '
          'then add them for that war only"). The trial on one battle before the roll-out (Session F, 24 Dec 2026); at the roll-out this row moves to the preset `all`.')
WHY111 = ('D-111 (Morgan, 24 Dec 2026: "Build out for all wars"). The trial on one other war before the roll-out (Session F, 24 Dec 2026); at the '
          'roll-out this row moves to the preset `all`.')
ROWS = [('key.standard', True, 'SR-70: the standard key, in folding groups, on this battle followed by the clock (it had no key before)', WHY114),
        ('key.side_words', True, 'SR-70: the key says "Union force" and "Confederate force", and reads the size marks as ranks of command', WHY114),
        ('flot.on', True, "SR-70: a front line (FLOT) is drawn midway between the two sides' lines where they face each other; worked out from the drawn positions, not from a source", WHY114),
        ('flot.gap_m', 1200, 'SR-70: the most metres between the two facing edges for a front line to be drawn there (the Punic value)', WHY114),
        ('flot.strips', 14, 'SR-70: how many strips, across the way from one army to the other, the facing edges are taken in (the Punic value)', WHY114),
        ('levels.overlap', 0.33, "SR-69: units of one side whose marks overlap by more than this share of a mark are drawn as the unit above them; their lines stay. Zooming in, or the units moving apart, brings them out again", WHY111),
        ('levels.swap_seconds', 0.7, "SR-69: seconds of the wall clock over which marks slide into the higher unit's mark or out of it; the clock is never held for it", WHY111),
        ('levels.to', 'nearest', 'SR-69: marks fold into the nearest unit above them all (two brigades of one division into that division), and only within their corps or division', WHY111)]
S = data_io.table('U.S. Civil War', 'Playback settings')
for name, value, what, why in ROWS:
    key = ('gettysburg', name); cells = {'value': value, 'what it does': what, 'why': why}
    if S.has(key): S.set(key, **cells)
    else: S.add(dict(playback_id='gettysburg', setting=name, **cells))
print(data_io.save())
