"""D-99 (Morgan, 9 Dec 2026: "Agree": leave RPW-T2f-SC-06 and -07 as drawn; lengthen the fade of Roman lines on 2f only), 24 Dec 2026.

The brief named trails.arrive_fade_seconds (3 s from the orientation preset). Since N-4 the Punic Wars preset sets trails.gone_seconds (1.5),
which replaces arrive_fade_seconds on an orientation, so 2f's lines in fact fade in 1.5 s and the named setting would change nothing. This sets
gone_seconds for pw2-spain-and-italy only: 6 s. It applies to every route line on the page, the Carthaginians' too: the setting is the page's,
not a side's. Safe to run again."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'tools'))
import data_io

S = data_io.table('Punic Wars', 'Playback settings')
KEY = ('pw2-spain-and-italy', 'trails.gone_seconds')
cells = {'value': 6, 'what it does': 'Route lines on this page fade over 6 s of play once a force stands (the other Punic orientations: 1.5 s).',
         'why': "D-99 (Morgan, 9 Dec 2026: \"Agree\"): lengthen the fade of the lines on 2f only."}
if S.has(KEY):
    S.set(KEY, **cells)
else:
    S.add(dict(playback_id=KEY[0], setting=KEY[1], **cells))
print(data_io.save())
