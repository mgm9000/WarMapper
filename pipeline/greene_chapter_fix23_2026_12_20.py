"""HIST 340 Greene chapter, Fix 23 (Opus, 20 Dec 2026): Guilford's battle at Cowpens's speed, and the chain in 10 minutes.

Morgan, 19 Dec 2026: SC-14 "Have it play faster, same as Cowpens"; SC-13 "shorten it to no more than 10 minutes". On 20 Dec, asked how
(AskUserQuestion), he chose "A. Cut waiting first": the boxes of the campaign and South Carolina 1781 stay 2 s after their last number (was 3) and
fade over 0.5 s (was 1), the camera's move between legs takes 2 s (was 2.5), and the marches take about as long as when he approved them.

Measured before (main 2ef5112, 1440x900, the text pane hidden as every page now opens, presenter off, the page's own clock stepped 80 ms a
frame): lead-up 89 s, Cowpens 142, campaign 149, Guilford 173, South Carolina 1781 176: 727 s, 12.1 minutes. The campaign pages took a quarter
longer than on 17 Dec because the map is wider with the pane hidden and their marches cross it at a fixed 60 px a second.

Rows of Chapter display only (hist-340-greene). No position, route, event, method, confidence or precision_m is touched, and no battle file
or standard page changes: these rows reach the pages only when they are opened from the chapter.
  - greene-carolina-campaign, greene-sc-1781 views.all: pace_seconds (new, Fix 23: the page's marches take this long at every screen size, one
    speed from the first leg to the last), run_on_seconds 2, fade_out_seconds 0.5, ease_seconds 2;
  - guilford-courthouse views.pace: the battle from 12:44 at 4.5 minutes a second (was 2.4), the morning's empty stretches faster; the
    retreat as Fix 19 had it, so no symbol moves over 8 px a frame there; 16:05 on at 3;
  - guilford-courthouse playback.after.grow_seconds 4 (new row; the page's own is 6): the two routes after the battle grow in 4 s;
  - cowpens views.all glide true: as at Guilford (Fix 19), a symbol set aside slides there (it jumped up to 84 px in a frame) and units that
    part from or join a higher unit do it while the clock runs (four stops of 2.6 s);
  - cowpens playback.pace.quiet (new row): the empty stretches pass at 6 times the pace (was 4) and from 1 s of play (was 2).
Run once from the repository root; safe to run again.
"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import data_io

CH = 'hist-340-greene'
CAMPAIGN_SECONDS, SC_SECONDS = 74, 88
PACE = [('08:00', 12), ('08:22', 4), ('09:38', 12), ('10:12', 4), ('11:15', 15), ('11:48', 5.5), ('12:30', 2), ('12:44', 4.5),
        ('15:33', 2.4), ('15:50', 2), ('15:57', 1.5), ('16:05', 3)]


def put(T, page, setting, value, why):
    v = value if isinstance(value, str) else json.dumps(value)
    key = (CH, page, setting)
    if any(tuple(r[:3]) == key for r in T.rows): T.set(key, value=v, why=why)
    else: T.add({'chapter_id': CH, 'playback_id': page, 'setting': setting, 'value': v, 'why': why})


def main():
    T = data_io.table('Sources and notes', 'Chapter display')
    for page, sec, was in (('greene-carolina-campaign', CAMPAIGN_SECONDS, 'Fix 11 (D-267, D-268)'), ('greene-sc-1781', SC_SECONDS, 'Fix 16 (D-318), as Fix 11 (D-267, D-268)')):
        row = [r for r in T.rows if tuple(r[:3]) == (CH, page, 'views.all')][0]
        v = json.loads(row[3]); v.update(pace_seconds=sec, run_on_seconds=2, fade_out_seconds=0.5, ease_seconds=2)
        put(T, page, 'views.all', v, '%s: one steady pace, 2 s between numbers (D-222), the next leg by itself; the pane keeps the leg\'s events. '
            'Fix 23 (Morgan, 20 Dec 2026, "A. Cut waiting first"): the box 2 s after the last number (was 3), a 0.5 s fade (was 1), the camera\'s move 2 s '
            '(was 2.5), and the marches %d s in all at every screen size (pace_seconds)' % (was, sec))
    put(T, 'guilford-courthouse', 'views.pace', [{'from': '1781-03-15T' + a, 'rate': r} for a, r in PACE],
        'Fix 19 (D-336); Fix 23 (Morgan, 19 Dec 2026, SC-14: "Have it play faster, same as Cowpens"): the battle from 12:44 at 4.5 minutes a second (was 2.4), '
        'numbers 7 and 8 then 1.1 s apart (he chose this knowing they would be under 2 s); the morning\'s empty stretches faster; the retreat as Fix 19 had it (8 px a frame at most)')
    put(T, 'guilford-courthouse', 'playback.after.grow_seconds', 4, 'Fix 23 (SC-13, choice A): the two routes after the battle grow in 4 s (the page\'s own setting is 6)')
    row = [r for r in T.rows if tuple(r[:3]) == (CH, 'cowpens', 'views.all')][0]
    v = json.loads(row[3]); v['glide'] = True
    put(T, 'cowpens', 'views.all', v, 'Fix 14; Fix 23 (SC-13, choice A): glide, as at Guilford (Fix 19): a symbol set aside slides there instead of jumping, and units that part from or join a higher unit do it while the clock runs')
    put(T, 'cowpens', 'playback.pace.quiet', {'factor': 6, 'min_seconds': 1, 'ramp_seconds': 0.5},
        'Fix 23 (SC-13, choice A): stretches where nothing moves pass at 6 times the pace (the page\'s own: 4) and from 1 s of play (its own: 2)')
    data_io.save()


if __name__ == '__main__':
    main()
