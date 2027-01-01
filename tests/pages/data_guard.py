r"""What a fix changed in the battle data, against main (21 Dec 2026, the check diet). It replaces the part of each check_fixN that compared the
data with "main as the fix found it" (check_fix12, 13, 14, 15, 19, 20, 21b, 23): those failed on main once a later fix moved on. This one asks the
same of whatever branch it runs on, against origin/main, so it never goes out of date.

  python3 tests/pages/data_guard.py                              report what changed; fail on a quoted text or a source's wording changed
  python3 tests/pages/data_guard.py --frozen positions           and fail if a place, a time, a route, a method, a confidence or a precision moved
  python3 tests/pages/data_guard.py --against <branch>           compare with another branch than origin/main

Always (no fix may do these without Morgan's word, and the fix prompt then says so with --allow-quotes):
  - the text between quotation marks in a cell that changed is the same as before, in the same order (the quotations are checked against the
    sources by pipeline/checks/quote_check.py when the texts are at hand: Fix 20 and 21b, D-362, D-383);
  - no `source_wording` (or other `*wording*` / `*quote*`) cell changed;
  - no row was taken out of a sheet (a row only goes with Morgan's word: --allow-removed).
With --frozen positions (a fix of words, pace, camera or boxes, Fix 20, 21b, 23):
  - no cell of Positions but `label` and `time_basis`, and no cell of Tracks, Routes, Clashes or Units, changed; no Events date or time changed;
  - no cell of a `confidence`, `method` or `precision_m` column changed in any sheet (SR-20, SR-21: a rating moves only with a source and the audit).
"""
import csv, io, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C

DATA = 'data/WarMapper battle data/csv/'
# Morgan, 30 Dec 2026 ("there should be no reference to class dates or "Hist-340" or class schedules in public facing materials"; "yes make
# these fixes"): the course and chapter ids and the words that named the course were changed. The other side's text is read with the same changes,
# so a row under its new id is the same row. Once main has them, this changes nothing.
sys.path[:0] = [os.path.join(C.ROOT, 'pipeline'), os.path.join(C.ROOT, 'tools')]
from course_references_2026_12_30 import reword  # noqa: E402
QUOTE = re.compile(r'"[^"]*"|\u201c[^\u201d]*\u201d')


# Morgan, 25 Dec 2026 (the audit of the Trenton chapter, B4: "FIx these issues"): the routes to three plan arrows were stored as marches that never took place.
ORDERED_OUT = {('RT-TL-WA-02-TL-WA-P1',), ('RT-TL-EW-01-TL-EW-P1',), ('RT-TL-CA-01-TL-CA-P1',)}

# Morgan, 26 Dec 2026 ("A: the 1863 map", D-518): the rows that kept Gettysburg's new map on trial, and those that tied the page to the edges of the 1876 sheet.
ORDERED_OUT |= {('gettysburg', s) for s in ('bounds', 'bases.2.clip', 'bases.3.clip', 'bases.4.hidden', 'bases.4.note')}

# Morgan, 22 Dec 2026 (the promotion of greene-southern-campaign, Session 7: 'Remove "preview" wording a visitor can see ... "as a preview" in their text').
# This cell is a list of paragraphs, so the marks that wrap each paragraph read as quotation marks. Only this cell, and only these words taken out.
# Morgan, 24 Dec 2026 (D-141, the text residue: "per your recommendations"): the draft line comes off the same cell, and nothing else.
ORDERED = {('greene-sc-1781', 'about'): (', as a preview for HIST 340', 'A draft, placed on 11 Dec 2026 from the event list Morgan approved that day; he has not read its texts. ')}


def ordered(k, x, y): return any(x.replace(w, '') == y for w in ORDERED.get(k, ()))


# Morgan, 23 Dec 2026 ("MD" and "DE" on the lead-up). These four cells are lists of map names in JSON, so the marks round each name read as
# quotation marks; no quotation is in them. Only these cells, and only the change asked: the MD and DE places, "Delaware Bay" added.
LEAD_UP_NAMES = {('greene-lead-up-1780', 'stepper.%d.%s' % (n, s)) for n in (1, 3) for s in ('name_at', 'skip_names')}


def names_asked(k, col, x, y):
    if col != 'value' or k not in LEAD_UP_NAMES: return False
    a, b = json.loads(x), json.loads(y)
    if k[1].endswith('.skip_names'): return b == a + ['Delaware Bay']
    return {n: v for n, v in a.items() if n not in ('MD', 'DE')} == {n: v for n, v in b.items() if n not in ('MD', 'DE')}


# Morgan, 25 Dec 2026 ("please add this improvement"): Trenton's View 3 gets its third, wider camera position. The cell is a list of camera
# positions in JSON, so the marks round each word read as quotation marks; no quotation is in it. Only this cell, and only an entry added at its end.
def camera_added(k, col, x, y):
    if col != 'value' or k != ('trenton-campaign', 'trenton', 'views.each'): return False
    a, b = json.loads(x), json.loads(y)
    return len(b) == len(a) + 1 and b[:len(a)] == a


# Morgan's review of 26 Dec 2026 (D-496): View 2's list of names left off gains the battle ahead. A JSON list again; only this cell, only that entry.
def name_left_off(k, col, x, y):
    return col == 'value' and k == ('trenton-lead-up-1776', 'stepper.2.skip_names') and json.loads(y) == json.loads(x) + ['TLC03']


# Morgan, 26 Dec 2026 ("Yes, refit it"; D-503, D-504): Gettysburg's maps lie on the ground by a new fit. The free-form page that described the old one says the new one, in place of these seven lines; and the 1876
# map's `fit` is a small table in JSON, so the marks round its words read as quotation marks. No quotation is in either.
OLD_FIT = ('Four places that are on the 1876 map', 'Fit: 1.232 m per pixel', 'Control point', 'Buford memorial, Chambersburg Pike (S15)', 'First Shot marker, pike at Knoxlyn Road', 'Gamble brigade tablet, Reynolds Avenue', "Morgan's P19 point")


def refitted(sheet, k, col=None):
    if col is None: return sheet == 'U.S. Civil War/Georeference.csv' and k[0].startswith(OLD_FIT)
    return sheet == 'U.S. Civil War/Maps.csv' and k == ('gettysburg',) and col == 'fit'


# Morgan, 26 Dec 2026 ("Yes to all, publish now"; D-521): a Trenton row's note of who drafted or audited it may read "Needs review". Some of those notes
# quote him, so the quoted words go with them; they stay on record in the outcome notes. Only this column, only Trenton's campaigns, only this value.
def made_public(sheet, k, col, x, y):
    return col == 'review_status' and y == 'Needs review' and sheet.startswith('Revolutionary War/') and k[0].startswith(('TL', 'TA')) and ('by Claude' in x or 'Morgan to review' in x)


# Morgan, 27 Dec 2026 (D-293, D-297, D-429; pipeline/greene_corrections_2026_12_27.py). Five settings cells in JSON, so the marks round their words read
# as quotation marks; no quotation is in them. Four may differ only in a size mark, and only to the ones he named; the About list only by its sentence on drafts.
SIZE_CELLS = {('cowpens', 'groups'), ('greene-carolina-campaign', 'handoff.units'), ('greene-southern-campaign', 'cowpens', 'views.opening'), ('greene-southern-campaign', 'greene-carolina-campaign', 'playback.symbols.split')}
DRAFTS = 'The forces, the journey and the plans on this page are drafts placed in 12 Dec 2026; Morgan has not read their texts. '


def greene_27dec(k, col, x, y):
    if col != 'value': return False
    if k == ('greene-lead-up-1780', 'about'): return x.replace(DRAFTS, '') == y
    if k not in SIZE_CELLS: return False
    mark = re.compile(r'("echelon": )"(corps|battalion|brigade|regiment)"')
    new = [m.group(2) for m, n in zip(mark.finditer(y), mark.finditer(x)) if m.group(2) != n.group(2)]
    return mark.sub(r'\1""', x) == mark.sub(r'\1""', y) and set(new) <= {'brigade', 'regiment'}


# Morgan, 29 Dec 2026 (D-581, "Yes" to the campaigns' names as proposed; pipeline/campaigns_and_trenton_2026_12_29.py): First Ypres's campaign loses its
# working note, a common phrase in quotation marks and no quotation, which goes to `notes`. Only this name.
def campaign_named(k, col, x, y):
    return k == ('WW1-FL14',) and col == 'name' and x == y + ' (the end of the "Race to the Sea")'


# Morgan, 27 Dec 2026 (D-256; pipeline/seaboard_road_precision_2026_12_27.py). The About text is a list in JSON, so the marks round its paragraphs read as
# quotation marks; no quotation is in the clause on the roads. Only the two pages' About cells, only that clause.
ROADS_SAID = ('good to 3 km in southside Virginia and to about 25 km about the Chesapeake.', 'good to about 15 km from New York to Philadelphia and York, and to 25 to 30 km south of there.')


def roads_said(k, col, x, y):
    return col == 'value' and k in (('greene-lead-up-1780', 'about'), ('greene-operational-brief', 'about')) and x.count(ROADS_SAID[0]) == 1 and x.replace(*ROADS_SAID) == y


# Morgan, 1 Jan 2027 (D-620: 'Write "Exact road locations are inferred"'; pipeline/changes/2027-01-01-road-wording.csv). The same two About cells, only this clause.
ROADS_INFERRED = ("; the roads are Sayer & Bennett's own, fitted to the ground and joined to the towns, good to about 15 km",
                  '. Exact road locations are inferred. They are good to about 15 km')


def roads_inferred(k, col, x, y):
    return col == 'value' and k in (('greene-lead-up-1780', 'about'), ('greene-operational-brief', 'about')) and x.count(ROADS_INFERRED[0]) == 1 and x.replace(*ROADS_INFERRED) == y


def reads_first(k, col, x, y):
    """Morgan, 27 Dec 2026 (D-171): leg 1 of the campaign waits until its opening paragraph has been read. The cell is JSON, whose quote marks read as quoted
    text; it may gain that one setting on its first leg and differ in nothing else."""
    if k != ('greene-southern-campaign', 'greene-carolina-campaign', 'views.each') or col != 'value': return False
    b = json.loads(y); return bool(b) and b[0].pop('read_first', None) is True and b == json.loads(x)


# Morgan, 29 Dec 2026 (D-589: he chose "A: battle tuning (Recommended)" and "D: map list (Recommended)"; pipeline/punic_presets_2026_12_29.py): settings the
# Punic Wars pages repeat go to two presets. A row may leave only for the preset its page now names, and only if that preset holds the value the row had.
# based_on is a list in JSON, so the marks round its names read as quotation marks; it may gain that one preset at its end and differ in nothing else.
PUNIC = 'Punic Wars/Playback settings.csv'
TO_PRESET = {'punic-battle': ('clock', 'opening_zoom_out', 'rules.blend', 'scale_bar', 'follow.margin'),
             'punic-orientation': tuple('bases.1.' + s for s in ('id', 'label', 'short', 'recon', 'terrain')) + ('bases.2.id', 'bases.2.use')}


def preset_named(sheet, k, col, x, y):
    return sheet == PUNIC and k[1:] == ('based_on',) and col == 'value' and any(json.loads(y) == json.loads(x) + [p] for p in TO_PRESET)


def moved_to_preset(sheet, k, was, now):
    """`was`: the row's old value; `now`: the sheet's rows as they are, by key, each {column: text}"""
    if sheet != PUNIC or len(k) != 2: return False
    named = json.loads(now.get((k[0], 'based_on'), {}).get('value') or '[]'); p = next((n for n in named if n in TO_PRESET), None)
    if p is None or k[1] not in TO_PRESET[p]: return False
    h, r = rows(open(os.path.join(C.ROOT, DATA, 'Sources and notes', 'Playback presets.csv'), encoding='utf-8').read())
    held = {x[h.index('setting')]: x[h.index('value')] for x in r if x[h.index('preset')] == p}
    if k[1] == 'bases.2.use': return was == 'current' and held.get('bases.2.current') == 'True'
    return held.get(k[1]) == was


def rows(text):
    r = list(csv.reader(io.StringIO(text)))
    return (r[0], r[1:]) if r else ([], [])


def key(head, row):
    """a row's identity: its id (the first column, where it is one), or the playback (or preset) and setting of a settings sheet, else its first cells"""
    if 'setting' in head: return tuple(row[head.index(c)] for c in head if c in ('preset', 'playback_id', 'chapter_id', 'view', 'setting') and head.index(c) < len(row))   # `preset` (24 Dec 2026): two presets may hold the same setting (all and punic-wars), and were taken for one row
    if head[:2] == ['recon_id', 'layer_id']: return tuple(row[:2])   # 25 Dec 2026: a reconstruction has many layers, and they were taken for one row
    if head and (head[0] == 'id' or head[0].endswith('_id')) and row and row[0]: return (row[0],)
    return tuple(row[:3])


def guard(rev='origin/main', frozen=(), allow_quotes=False, allow_removed=False, rep=None):
    rep = rep or C.Report('data guard')
    files = [f for f in C.git('ls-files', DATA).decode().split('\n') if f.endswith('.csv')]
    files += [f for f in C.git('ls-tree', '-r', '--name-only', rev, DATA).decode().split('\n') if f.endswith('.csv') and f not in files]
    changed = 0; sheets = []
    for f in files:
        old = reword(C.git('show', '%s:%s' % (rev, f)).decode('utf-8')); p = os.path.join(C.ROOT, f)
        new = open(p, encoding='utf-8').read() if os.path.exists(p) else ''
        if old == new: continue
        sheet = f[len(DATA):]; sheets.append(sheet); ho, ro = rows(old); hn, rn = rows(new)
        O = {key(ho, r): r for r in ro}; N = {key(hn, r): r for r in rn}
        gone = [k for k in O if k not in N and k not in ORDERED_OUT and not refitted(sheet, k) and not moved_to_preset(sheet, k, dict(zip(ho, O[k])).get('value'), {n: dict(zip(hn, r)) for n, r in N.items() if n[-1] == 'based_on'})]
        if gone and not allow_removed: rep.fail('%s: %d row(s) taken out (%s)' % (sheet, len(gone), ', '.join('/'.join(k) for k in gone[:4])))
        for k, b in N.items():
            a = O.get(k)
            if a is None: continue
            for col in hn:
                y = b[hn.index(col)] if hn.index(col) < len(b) else ''
                x = a[ho.index(col)] if col in ho and ho.index(col) < len(a) else ''
                if x == y: continue
                changed += 1; at = '%s %s %s' % (sheet, '/'.join(k), col)
                if 'wording' in col or 'quote' in col: rep.fail('%s: a source\'s wording changed' % at)
                elif not allow_quotes and not ordered(k, x, y) and not names_asked(k, col, x, y) and not camera_added(k, col, x, y) and not name_left_off(k, col, x, y) and not refitted(sheet, k, col) and not made_public(sheet, k, col, x, y) and not greene_27dec(k, col, x, y) and not campaign_named(k, col, x, y) and not roads_said(k, col, x, y) and not roads_inferred(k, col, x, y) and not reads_first(k, col, x, y) and not preset_named(sheet, k, col, x, y) and QUOTE.findall(x) and not (col == 'notes' and y.startswith(x)) and QUOTE.findall(x) != QUOTE.findall(y): rep.fail('%s: quoted text changed' % at)
                if 'positions' in frozen:
                    if col in ('confidence', 'method', 'precision_m', 'coord_precision_m') or col.endswith('_confidence'): rep.fail('%s: changed (a rating moves only with a source and the audit)' % at)
                    elif sheet.endswith('/Positions.csv') and col not in ('label', 'time_basis', 'notes', 'source_ids'): rep.fail('%s: changed (positions are frozen for this fix)' % at)
                    elif sheet.endswith(('/Tracks.csv', '/Routes.csv', '/Clashes.csv', '/Units.csv')) and col not in ('notes', 'label', 'name', 'source_ids', 'route_basis'): rep.fail('%s: changed (positions are frozen for this fix)' % at)
                    elif sheet.endswith('/Events.csv') and col in ('at', 'start', 'end', 'date', 'time', 'from', 'to'): rep.fail('%s: an event\'s time changed' % at)
    rep.note('data against %s: %s' % (rev, ('%d cells changed in %s' % (changed, ', '.join(sheets))) if sheets else 'no CSV file changed'))
    return rep


if __name__ == '__main__':
    a = sys.argv[1:]
    rev = a[a.index('--against') + 1] if '--against' in a else 'origin/main'
    frozen = a[a.index('--frozen') + 1].split(',') if '--frozen' in a else ()
    sys.exit(0 if guard(rev, frozen, '--allow-quotes' in a, '--allow-removed' in a).show() else 1)
