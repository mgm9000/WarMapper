"""Settings the Punic Wars pages repeat move into two shared presets (item 3, prompt 2; D-589). Morgan, 29 Dec 2026, on the report
claude/presets-report.md: he chose "A: battle tuning (Recommended)" and "D: map list (Recommended)"; groups B and C stay as they are.

- punic-battle (group A), on the 9 battles: the phase clock, the opening zoom, the move time, the kilometre scale bar and the follow margin of 120
  (6 battles; the 3 sea battles keep their own 140). 42 rows leave the Punic Wars sheet, the preset gains 5.
- punic-orientation (group D), on the 11 orientation pages: their list of background maps, the same on all of them. 77 rows leave, the preset gains 9.
  A preset cannot say bases.2.use = current (the shortcut works on a page's own rows only), so it writes the Current map out.

Each preset is named last in its pages' based_on, so it wins over `tactical` (4 minutes, yards) as the pages' own rows did. No page's settings change:
every battle file and page stays byte for byte the same. A row leaves only if it holds the preset's value; anything unexpected stops the script before
it writes. Removing rows is why this is a script and not a change file. Safe to run any number of times.

  python3 pipeline/punic_presets_2026_12_29.py            list what would change
  python3 pipeline/punic_presets_2026_12_29.py --write
"""
import json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'tools'))
import data_io

MOVED = 'Moved from the pages\' own rows, 29 Dec 2026 (D-589).'
BATTLE, ORIENT = 'punic-battle', 'punic-orientation'
LIST = 'The list of background maps of a Punic Wars orientation page. A page with any bases row of its own replaces the whole list'
REGION = 'The same on all 11 orientation pages. ' + MOVED
CURRENT = 'The Current map, written out: a preset cannot use bases.N.use. Keep it the same as base.current in the preset "all" (SR-03, SR-26). ' + MOVED
TERRAIN = ('{"extent": [-7.5, 33.0, 23.5, 46.5], "zoom": 7, "open_m": 300, "smooth_m": 400, "relief": 6, "spots_from": 9.6, "doubt": false, '
           '"steps": [[0, 250, 1000], [6.5, 100, 500], [8.6, 50, 250], [10.2, 20, 100]], "about": "Today\'s ground, from the Mapzen Terrain Tiles, '
           'read at tile zoom 7 and smoothed: not a survey of the ancient ground."}')

# (preset, setting, value, what it does, why): the whys are the pages' own, joined where the pages worded them differently
PRESETS = [
    (BATTLE, 'clock', 'phase', 'The clock counts phases, not hours: the sources give the order of events and no times (SR-45)',
     'Morgan, 30 Nov 2026 (Session 1): a phase clock for the Punic Wars. Carthage (Session 13, 2 Dec 2026): the siege by phases, because days are known only for '
     'the last week; Appian gives the order of the siege and its seasons, and each phase has its own date. ' + MOVED),
    (BATTLE, 'opening_zoom_out', 7, "The page opens this many zoom levels wider than the battle's first view, on the Mediterranean map, and eases in",
     'Morgan, 30 Nov 2026 (Session 1): option B, the regional map under each battle. ' + MOVED),
    (BATTLE, 'rules.blend', 25, "Minutes of a phase (each is an hour of the playback's own counting) over which a unit moves to its next place",
     "Session 6, 30 Nov 2026 (Claude; Morgan to confirm): on a phase clock a move should take a good part of the phase to be seen; the preset tactical's 4 minutes "
     'would make the fleets jump. The land battles, the siege and Trasimene took the same value. ' + MOVED),
    (BATTLE, 'scale_bar', 'km', "The scale bar's unit",
     "Claude; Morgan to confirm: the preset tactical's yards suit a field of a mile or two. Session 6, 30 Nov 2026: a sea battle is tens of kilometres across. "
     'Sessions 10 and 11, 1 Dec 2026: the land fields are several kilometres across. Session 14, 2 Dec 2026: the siege is over an isthmus 4 km wide, with a march of '
     '25 km. P-6, 3 Dec 2026: the ambush at Trasimene runs along more than seven kilometres of shore. ' + MOVED),
    (BATTLE, 'follow.margin', 120, 'The space the Follow camera keeps around the units',
     'The value the four land battles, the siege and Trasimene were built with (1 to 3 Dec 2026); no reason was recorded. The three sea battles keep their own 140. ' + MOVED),
    (ORIENT, 'bases.1.id', 'rgn', LIST, REGION),
    (ORIENT, 'bases.1.label', 'The Mediterranean, 264-146 BCE', LIST, REGION),
    (ORIENT, 'bases.1.short', 'Region', LIST, REGION),
    (ORIENT, 'bases.1.recon', 'med-ancient', LIST, REGION),
    (ORIENT, 'bases.1.terrain', TERRAIN, LIST, 'Relief at tile zoom 7 under orientations and campaigns (Morgan, 30 Nov 2026, Session 2). ' + MOVED),
    (ORIENT, 'bases.2.id', 'mod', LIST, CURRENT),
    (ORIENT, 'bases.2.label', 'Current map', LIST, CURRENT),
    (ORIENT, 'bases.2.short', 'Modern', LIST, CURRENT),
    (ORIENT, 'bases.2.current', True, LIST, CURRENT),
]
ON_PAGE = {'bases.2.use': 'current'}                       # what a page says in place of the Current map's rows
NOT_ON_PAGE = ('bases.2.label', 'bases.2.short', 'bases.2.current')
OWN_MARGIN = ('140', 'The value the three sea battles were built with (Session 6, 30 Nov 2026); no reason was recorded. Kept as it was when 120 became the preset '
              'punic-battle (29 Dec 2026, D-589)')
LINE = ['bases.N.current', 'true/false', 'this base is the Current map. A page takes it with bases.N.use = current; only a preset that holds a whole list of maps writes it out (29 Dec 2026)']
EXPECT = {BATTLE: (9, 42), ORIENT: (11, 77)}


def main(write):
    P = data_io.table(data_io.SHARED, 'Playback presets'); S = data_io.table('Punic Wars', 'Playback settings')
    pages = {}
    for r in S.rows:
        if r[1] == 'based_on':
            names = json.loads(r[2])
            if 'punic-wars' in names: pages[r[0]] = names
    # the standard Current map must be what this script writes out
    for k in ('label', 'short', 'current'):
        want = next(data_io.cell_text(v) for p, s, v, _, _ in PRESETS if p == ORIENT and s == 'bases.2.' + k); have = P.get(('all', 'base.current.' + k), 'value')
        assert want.lower() == have.lower(), 'base.current.%s is %r, not %r' % (k, have, want)
    extra = [r[1] for r in P.rows if r[0] == 'all' and r[1].startswith('base.current.') and r[1].split('.')[-1] not in ('label', 'short', 'current')]
    assert not extra, 'base.current has more rows than this script writes out: %s' % extra

    for preset, kind in ((BATTLE, 'tactical'), (ORIENT, 'orientation')):
        mine = [p for p, names in pages.items() if kind in names]; todo = [p for p in mine if preset not in pages[p]]
        rows = {s: data_io.cell_text(v) for p, s, v, _, _ in PRESETS if p == preset and s not in NOT_ON_PAGE}
        if preset == ORIENT: rows.update(ON_PAGE)
        if not todo: print('%s: done already, on %d pages' % (preset, len(mine))); continue
        assert len(todo) == len(mine) == EXPECT[preset][0], '%s: %d of %d pages to do, not %d' % (preset, len(todo), len(mine), EXPECT[preset][0])
        gone = []
        for p in todo:
            if preset == ORIENT:
                own = {r[1] for r in S.rows if r[0] == p and r[1].startswith('bases.')}
                assert own == set(rows), '%s has another list of maps: %s' % (p, sorted(own ^ set(rows)))
            for s, v in rows.items():
                have = S.get((p, s), 'value')
                if have == v: gone.append((p, s))
                elif s == 'follow.margin' and have == OWN_MARGIN[0]: S.set((p, s), {'what it does': 'The space the Follow camera keeps around the units', 'why': OWN_MARGIN[1]})
                else: raise SystemExit('%s %s is %r, not the preset\'s %r: nothing written' % (p, s, have, v))
            S.set((p, 'based_on'), value=json.dumps(pages[p] + [preset]))
        assert len(gone) == EXPECT[preset][1], '%s: %d rows would leave, not %d' % (preset, len(gone), EXPECT[preset][1])
        for k in gone: S.remove(k)
        new = [x for x in PRESETS if x[0] == preset]
        for p, s, v, what, why in new: P.add({'preset': p, 'setting': s, 'value': v, 'what it does': what, 'why': why})
        print('%s: on %d pages (%s); %d rows leave the Punic Wars sheet, %d preset rows added' % (preset, len(mine), ', '.join(mine), len(gone), len(new)))
    f = os.path.join(data_io.schema_dir(), 'settings.csv'); lines = data_io.read_file(f)
    if not any(r[0] == LINE[0] for r in lines):
        lines.insert(next(i for i, r in enumerate(lines) if r[0] == 'bases.N.fade'), LINE); print('schema/settings.csv: %s added' % LINE[0])
        if write: data_io.write_file(f, lines)
    if write: data_io.save(); print('written')


if __name__ == '__main__': main('--write' in sys.argv)
