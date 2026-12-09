"""N-4 of Morgan's second map review of the Punic Wars (claude/punic-wars-map-review-round2-prompts.md), 9 Dec 2026: lines draw in and vanish.

Morgan's two cases: on pw1-lilybaeum the dashed arrow at the start should be drawn into position (grow from its tail to its head), not appear
whole; at the Trebia the retreating Roman arrow should be drawn smoothly and then vanish once the units have fully retreated. His general rule:
every movement or retreat line grows into place as its unit moves and is removed when the unit has finished, unless the page keeps it on
purpose. Measured first (claude/punic-wars-n4-lines-part-a.md): 151 arrows ahead put down whole on 17 pages; 28 route lines on the battles
standing about 40 clock minutes after their force finished, and those of a last phase never going. His answers (Step 0, 9 Dec):
"Keep it" (Hannibal's march, trail_keep, SR-61); "Fade over 1.5 s"; "Over the wait"; "Yes, mark as retreat" (the Trebia horse).

What this script does (safe to run again; it finds rows by preset and setting, and by route_id, and overwrites only what it owns):
Sources and notes.xlsx, Playback presets (punic-wars):
  arrows.grow "wait"       an arrow ahead grows from its force to its head over the time it is shown before the move, whole as the force is due
  trails.gone_seconds 1.5  once its force has finished, a route line fades over 1.5 s of play and is gone (battles and orientations)
Punic Wars.xlsx, Routes: RPW-TR4 and RPW-TR5 (the Roman horse of both wings to Placentia, phase 7 of the Trebia) `retreat` yes, as the
  ten thousand's RPW-TR1 (Polybius 3.74.8: most of the horse got away and reached Placentia with them; both tracks already end `retreats`).
No position, waypoint, rating, date or result changes.

Then: python3 tools/export_battles.py; python3 tools/build.py; python3 tools/export_battles.py --check; python3 tools/consistency_check.py."""
import os, openpyxl
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = os.path.join(ROOT, 'data', 'WarMapper battle data')
WHY = ('Morgan, 9 Dec 2026 (N-4 of the second map review, lines draw in and vanish; Step 0: "Keep it", "Fade over 1.5 s", "Over the wait", '
       '"Yes, mark as retreat"). Measured before (claude/punic-wars-n4-lines-part-a.md): arrows ahead put down whole; battle route lines '
       'standing 40 clock minutes after their force finished, and never going in a last phase')
ROWS = [
    ('punic-wars', 'arrows.grow', 'wait',
     'The arrow ahead of a move is drawn into place, growing from its force to its head over the time it is shown before the move '
     '(arrows.lead), and is whole as the force is due to set off ("speed": its head runs out at the pace the force will march)'),
    ('punic-wars', 'trails.gone_seconds', 1.5,
     'Once a force has finished its move or retreat (it has reached the end of its line, or of the lines it goes straight on along), the line '
     'fades over this many seconds of play and is gone, on a battle and on an orientation (there it replaces arrive_fade_seconds); counted '
     'on the wall clock while the page plays, so a held clock or the page\'s end does not keep it. A track\'s trail_keep (SR-61) still holds'),
]
RETREATS = {
    'RPW-TR4': 'Marked a retreat (N-4, Morgan, 9 Dec 2026: "Yes, mark as retreat"): the horse got away to Placentia with the ten thousand '
               '(Polybius 3.74.8), so the line is drawn as RPW-TR1 is, dashed with an arrowhead.',
    'RPW-TR5': 'Marked a retreat (N-4, Morgan, 9 Dec 2026: "Yes, mark as retreat"): the horse got away to Placentia with the ten thousand '
               '(Polybius 3.74.8), so the line is drawn as RPW-TR1 is, dashed with an arrowhead.',
}


def presets():
    P = os.path.join(D, 'Sources and notes.xlsx'); wb = openpyxl.load_workbook(P); ws = wb['Playback presets']; C = {c.value: i + 1 for i, c in enumerate(ws[1])}
    for preset, key, val, what in ROWS:
        have = {(ws.cell(r, C['preset']).value, ws.cell(r, C['setting']).value): r for r in range(2, ws.max_row + 1)}
        r = have.get((preset, key))
        if r is None:
            mine = [x for (p, _), x in have.items() if p == preset]
            r = (max(mine) + 1) if mine else ws.max_row + 1; ws.insert_rows(r)
        for k, v in (('preset', preset), ('setting', key), ('value', val), ('what it does', what), ('why', WHY)): ws.cell(r, C[k], v)
        print('preset %s: %s = %s' % (preset, key, val))
    wb.save(P)


def routes():
    P = os.path.join(D, 'Punic Wars.xlsx'); wb = openpyxl.load_workbook(P); ws = wb['Routes']; C = {c.value: i + 1 for i, c in enumerate(ws[1])}
    seen = set()
    for r in range(2, ws.max_row + 1):
        rid = ws.cell(r, C['route_id']).value
        if rid not in RETREATS: continue
        seen.add(rid); ws.cell(r, C['retreat'], 'yes')
        note = ws.cell(r, C['notes']).value or ''
        if 'N-4' not in note: ws.cell(r, C['notes'], (note + ' ' if note else '') + RETREATS[rid])
        print('route %s: retreat yes' % rid)
    assert seen == set(RETREATS), 'routes not found: %s' % (set(RETREATS) - seen)
    wb.save(P)


if __name__ == '__main__':
    presets(); routes()
