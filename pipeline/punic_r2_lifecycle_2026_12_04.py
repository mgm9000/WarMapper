"""R-2 of Morgan's map review of 4 Dec 2026: units that stay, boxes that explain (claude/punic-wars-map-review-r2-design.md; issues G3, S3,
S4, S6, S7, S8, S9, S12, F1, AE3).

Morgan's answers the same morning: the lifecycle is for the Punic Wars only; SR-32's rule of 27 Nov ("the symbol leaves when its movement
reaches its fight") is replaced for the Punic Wars by an end state on every track, the routed bodies of the battles becoming "broken" with a
box; the route-line fade is fixed on every orientation. Then (10:04 PT): the design approved; forces that stay at 70 per cent; the engagement
box holds the clock 4 seconds; "build as designed" (no cap on faded forces).

What this script does (safe to run again; it finds rows by id and never overwrites a value already set):
1. Sources and notes.xlsx, Playback presets:
   - preset `punic-wars`: lifecycle.on, lifecycle.stay_dim 0.7, and how long each kind of box shows (boxes.<kind>.seconds) and whether the
     clock waits for it (boxes.<kind>.hold: the engagement box only);
   - preset `orientation`: trails.arrive_fade_seconds 3 (a route line fades within about 3 s of play of its force's arrival, every orientation).
2. Punic Wars.xlsx: new columns on Tracks (end_state, end_event, end_into, end_edge, end_text, end_sources, end_approved, origin,
   origin_track, origin_at, origin_text, origin_sources) and on Routes (retreat).
3. The default end state (the prompt's step 4): `stays` on every Punic track with none, except the bodies a battle took off the map with
   `hide_after_last_row` (routed, or their part done), which become `broken` (Morgan's answer 2). No position, route, rating or text changes.

Then: python3 tools/export_battles.py; python3 tools/build.py; python3 tools/export_battles.py --check; python3 tools/consistency_check.py."""
import os, openpyxl
D = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'data', 'WarMapper battle data')
WHY = ('Morgan, map review of 4 Dec 2026 (S7, S12: "a unit must not disappear unless I approve"); R-2 design approved 4 Dec 2026, 10:04 PT: '
       'Punic Wars only; stays at 70 per cent; the engagement box holds 4 s (SR-55)')
PUNIC = [
    ('lifecycle.on', True, 'Every force has an end state (stays, retreats, destroyed, merges, leaves, broken) and, if it comes on after the opening, '
                           'an origin; no symbol leaves the map without a reason, and a force stands at its place between its own rows'),
    ('lifecycle.stay_dim', 0.7, 'How strongly a force that stays after its last row is drawn (SR-11\'s 70 per cent)'),
    ('boxes.engagement.seconds', 4, 'An engagement box (who fought, the result) shows this long when its clash comes on'),
    ('boxes.engagement.hold', True, 'The clock waits for the engagement box, so a retreat starts after it (S4)'),
    ('boxes.retreat.seconds', 3, 'A retreat box opens a retreat line'),
    ('boxes.origin.seconds', 3, 'A box says where a force that comes on came from'),
    ('boxes.merge.seconds', 3, 'A box says a force joins another'),
    ('boxes.leave.seconds', 3, 'A box says why a force leaves (destroyed, or an exit Morgan approved)'),
    ('boxes.broken.seconds', 3, 'In a battle, a box gives a routed body\'s last row as it leaves the field'),
    ('boxes.circle.seconds', 2, 'A circle with nothing else to say (AE3) shows this long'),
]
ORIENT = [('trails.arrive_fade_seconds', 3, 'On an orientation, a route line starts fading when its force arrives and stands, and is gone about this many '
                                     'seconds of play later, whatever the page\'s speed (SR-16, fixed for every orientation)')]
WHY_O = 'Morgan, 4 Dec 2026 (R-2, S9): fix the route-line fade on every orientation; "2 days then 5" was 0.08 s on a campaign in legs and months on 1a'

P = os.path.join(D, 'Sources and notes.xlsx'); wb = openpyxl.load_workbook(P); ws = wb['Playback presets']; C = {c.value: i + 1 for i, c in enumerate(ws[1])}
for preset, rows, why in (('punic-wars', PUNIC, WHY), ('orientation', ORIENT, WHY_O)):
    for key, val, what in rows:
        have = {(ws.cell(r, C['preset']).value, ws.cell(r, C['setting']).value): r for r in range(2, ws.max_row + 1)}
        r = have.get((preset, key))
        if r is None: r = max(x for (p, _), x in have.items() if p == preset) + 1; ws.insert_rows(r)
        for k, v in (('preset', preset), ('setting', key), ('value', val), ('what it does', what), ('why', why)): ws.cell(r, C[k], v)
        print('preset %s: %s = %s' % (preset, key, val))
wb.save(P)

TRACK_COLS = ['end_state', 'end_event', 'end_into', 'end_edge', 'end_text', 'end_sources', 'end_approved',
              'origin', 'origin_track', 'origin_at', 'origin_text', 'origin_sources']
W = os.path.join(D, 'Punic Wars.xlsx'); wb = openpyxl.load_workbook(W)
def cols(ws, names):
    H = {c.value: i + 1 for i, c in enumerate(ws[1]) if c.value}
    for n in names:
        if n not in H: H[n] = ws.max_column + 1; ws.cell(1, H[n], n); print('%s: column %s added' % (ws.title, n))
    return H
T = wb['Tracks']; H = cols(T, TRACK_COLS); cols(wb['Routes'], ['retreat'])
PH = {c.value: i for i, c in enumerate(wb['Playbacks'][1])}
unit = {r[PH['playback_id']].value: str(r[PH['time_unit']].value or '') for r in wb['Playbacks'].iter_rows(min_row=2) if r[PH['playback_id']].value}
n = {'stays': 0, 'broken': 0, 'kept': 0}
for r in range(2, T.max_row + 1):
    tid = T.cell(r, H['track_id']).value
    if not tid: continue
    if str(T.cell(r, H['end_state']).value or '').strip(): n['kept'] += 1; continue   # a decision already on the row stands
    battle = unit.get(T.cell(r, H['playback_id']).value) != 'day'
    hid = str(T.cell(r, H['hide_after_last_row']).value or '').strip().lower() in ('yes', 'y', 'true', '1')
    st = 'broken' if battle and hid else 'stays'
    T.cell(r, H['end_state'], st); n[st] += 1
wb.save(W)
print('Tracks: end_state set: %(stays)d stays, %(broken)d broken; %(kept)d already decided' % n)
