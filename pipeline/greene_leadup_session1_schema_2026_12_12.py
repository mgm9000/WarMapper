"""HIST 340 Greene lead-up, Session 1 (12 Dec 2026, Opus): the optional parts of a page in views, in the data's schema. No row is changed.

Already applied on branch claude/greene-lead-up-views; running it again changes nothing. What it adds (docs/battle-file.md, views):
  - schema/View lines.csv and its line in schema/sheets.csv (each war's book), and an empty View lines.csv (headings only) in each war's folder;
  - schema/settings.csv: stepper.N.* (each view's base, camera, clock words and what it shows) and symbols.ship_scale (D-157);
  - schema/Tracks.csv: frame (empty); schema/Positions.csv: label (the force's name from that row on);
  - schema/Chapter display.csv: playback.symbols.ship_scale among the settings a chapter may set.
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'tools'))
import data_io

S = data_io.schema_dir()
SETTINGS = [('stepper.N.base', 'text', 'a page in views (12 Dec 2026): the base view N opens on'),
            ('stepper.N.center', 'text', 'view N: the camera centre, [longitude, latitude] (with zoom)'),
            ('stepper.N.clashes', 'text', 'view N: the clashes it shows, a list of ids (with those its lines tie); blank: those of its stretch of time'),
            ('stepper.N.clock', 'text', 'view N: the words on the clock card in place of a date ("Fall 1780")'),
            ('stepper.N.clock_note', 'text', 'view N: the smaller line under the clock words ("January to 2 December")'),
            ('stepper.N.ease_seconds', 'number', 'view N: how long the camera takes to reach it on Next (2.5)'),
            ('stepper.N.fit', 'text', 'view N: the ground kept in view beside the box, [west, south, east, north]'),
            ('stepper.N.flags', 'text', 'view N: places drawn as held-town flags, a list of ids, or true for all'),
            ('stepper.N.hold_seconds', 'number', 'view N: how long the clock waits while a number grows and shrinks (3.2)'),
            ('stepper.N.places', 'text', 'view N: the places it shows, a list of ids; blank: all'),
            ('stepper.N.progress', 'true/false', 'view N: the thin progress line on the bar (default: on where the clock card shows dates)'),
            ('stepper.N.seconds', 'number', 'view N: seconds of play from its first moment to its last, holds aside (default: from the pace of its moves)'),
            ('stepper.N.tracks', 'text', 'view N: the forces it shows, a list of track ids; blank: all'),
            ('stepper.N.zoom', 'number', 'view N: the camera zoom (with center)'),
            ('symbols.ship_scale', 'number', "the size of a fleet's ship mark on the map (1.7 unless set; D-157, 12 Dec 2026: 1.45 on the Greene chapter)")]
VIEW_LINES = [['column', 'type', 'required', 'allowed values', 'points to', 'notes'],
              ['playback_id', 'text', 'yes', '', 'Playbacks.playback_id', ''],
              ['view', 'number', 'yes', '', '', 'the view: the Nth Summaries row of kind view of the playback, in sheet order'],
              ['order', 'number', 'yes', '', '', "the line's place in the box"],
              ['number', 'number', '', '', '', 'the number shown in the box and beside its mark on the map; blank: no number and no mark'],
              ['kind', 'text', 'yes', 'line; heading; rule; group', '', 'line: a line; heading: a heading over the lines after it; rule: a line between two rules, no number (the decision); group: one line for several clashes drawn on the map with no number'],
              ['text', 'text', 'yes', '', '', 'what the box says; **words** between two pairs of stars are bold'],
              ['tie', 'text', '', '', 'Clashes.clash_id or Events.event_id or Positions.pos_id (list)', 'what the number stands beside: a clash, an event with a clash, a position (a force at a stop, or the end of a move) or a plan; a group line names its clashes'],
              ['at', 'date', '', '', '', "when the line becomes the current one, where that is not its tie's moment"],
              ['source_ids', 'text', '', '', 'Sources.source_id (in text)', 'required but on a heading'],
              ['how written', 'text', '', '', '', ''],
              ['notes', 'text', '', '', '', '']]


def main():
    p = os.path.join(S, 'settings.csv'); rows = data_io.read_file(p); have = {r[0] for r in rows}
    rows += [list(a) for a in SETTINGS if a[0] not in have]; data_io.write_file(p, [rows[0]] + sorted(rows[1:], key=lambda r: r[0]))
    data_io.write_file(os.path.join(S, 'View lines.csv'), VIEW_LINES)
    p = os.path.join(S, 'sheets.csv'); rows = data_io.read_file(p)
    if not any(r[0] == 'View lines' for r in rows):
        rows.insert([r[0] for r in rows].index('Control') + 1, ['View lines', 'table', 'playback_id + view + order', 'each war', '32', "a page in views (12 Dec 2026): the lines of each view's box, tied to marks on the map"])
        data_io.write_file(p, rows)
    for book in data_io.books():
        f = data_io.path(book, 'View lines')
        if book != data_io.SHARED and not os.path.exists(f): data_io.write_file(f, [[r[0] for r in VIEW_LINES[1:]]])
    for sheet, col, after, allowed, note in [('Tracks', 'frame', None, 'empty', "empty: the force's frame is drawn with nothing inside it (no branch mark, no HQ): 12 Dec 2026, Greene at West Point"),
                                            ('Positions', 'label', 'callout', '', "the force's name on the map from this row on, where it differs from the track's (\"Southern Army (Gates)\": 12 Dec 2026)")]:
        p = os.path.join(S, sheet + '.csv'); rows = data_io.read_file(p); names = [r[0] for r in rows]
        if col not in names:
            rows.insert(len(rows) if after is None else names.index(after) + 1, [col, 'text', '', allowed, '', note]); data_io.write_file(p, rows)
    p = os.path.join(S, 'Chapter display.csv'); rows = data_io.read_file(p)
    for r in rows:
        if r[0] == 'setting' and 'playback.symbols.ship_scale' not in r[3]: r[3] += '; playback.symbols.ship_scale'
    data_io.write_file(p, rows)


if __name__ == '__main__':
    main()
