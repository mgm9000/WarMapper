"""Trenton in four views, Prompt 4 part 2 (25 Dec 2026): the settings of the two new pages and the chapter `trenton-campaign`. Run after
pipeline/trenton_campaign_rows_2026_12_25.py and pipeline/nj_recon_rows_2026_12_25.py, from the repo root:

  python3 pipeline/trenton_campaign_pages_2026_12_25.py

The settings start from the Greene lead-up's (stepper.N.*, borders.*, symbols.ship_scale). Morgan, 25 Dec 2026: the 1776 flag at size B (1.65).
Run again, it sets the same rows to the values here.
"""
import csv, json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(ROOT, 'tools')); sys.path.insert(0, os.path.join(ROOT, 'pipeline'))
import data_io
import nj_recon_rows_2026_12_25 as NJ

SN, RW = 'Sources and notes', 'Revolutionary War'
LU, AF, CH = 'trenton-lead-up-1776', 'trenton-aftermath-1777', 'trenton-campaign'
G = {r[1]: r[2] for r in csv.reader(open(data_io.path(RW, 'Playback settings'), encoding='utf-8')) if r[0] == 'greene-lead-up-1780'}


def word(v): return v if isinstance(v, str) else json.dumps(v) if not isinstance(v, bool) else ('True' if v else 'False')


def put(sheet, key, row):
    T = data_io.table(*sheet)
    if T.has(key): T.set(key, **{k: v for k, v in row.items() if k not in ('playback_id', 'setting', 'chapter_id')})
    else: T.add(row)


def st(page, k, v, why=''): put((RW, 'Playback settings'), (page, k), dict(playback_id=page, setting=k, value=v if isinstance(v, str) else v, why=why))


def places(a, b, prefix='TLP'): return ['%s%02d' % (prefix, i) for i in range(a, b + 1)]


def common(page):
    st(page, 'based_on', json.dumps(['orientation', 'us-maps']))
    st(page, 'page_title', 'The Trenton campaign, 1776 to 1777'); st(page, 'clock_title', 'Trenton campaign 1776' if page == LU else 'Trenton campaign 1776-77')
    st(page, 'orientation.flags.sides', json.dumps({'CR': 'union-1606', 'US': 'grand-union-1776'}), 'Morgan, 24 Dec 2026: "For Trenton use the 1776 flag"')
    st(page, 'orientation.flags.scale', 1.65, 'Morgan, 25 Dec 2026: "B" (half as large again, D-481)')
    st(page, 'symbols.ship_scale', 1.45); st(page, 'trails.keep_allowed', True); st(page, 'zoom.labels', NJ.NAMES_FROM)
    for k in ('borders.dash', 'borders.width', 'borders.opacity', 'borders.dot_dash', 'borders.dot_width'):
        st(page, k, float(G[k]) if k in ('borders.width', 'borders.opacity', 'borders.dot_width') else G[k])


def base(page, n, pairs):
    for k, v in pairs: st(page, 'bases.%d.%s' % (n, k), v)


def pages():
    for p in (LU, AF): common(p)
    base(LU, 1, [('id', 'thr'), ('label', 'The seaboard, 1776 (reconstructed)'), ('recon', 'seaboard-1776'), ('terrain', G['bases.2.terrain']), ('note', 'The seaboard of 1776 as WarMapper reconstructs it, from Sayer & Bennett\'s map of that year, with the lie of the land.')])
    base(LU, 2, list(NJ.BASE.items()))
    base(LU, 3, [('use', 'current'), ('id', 'mod')])
    base(AF, 1, list(NJ.BASE.items()))
    base(AF, 2, [('use', 'current'), ('id', 'mod')])
    about = ['A flag on a town marks which side held it on that date. It is not the flag a regiment carried: the American one is the Grand Union flag of early 1776, which was little used after the Declaration of Independence.']
    st(LU, 'about', json.dumps(['The first view is a picture of mid-December 1776, not of one day. The second shows the two plans of late December: a dashed arrow marked "plan" is what a commander meant to do, not what happened.'] + about))
    st(AF, 'about', json.dumps(['One view of 26 December 1776 to 6 January 1777. The army\'s days are compressed: the numbers give the order. The back road of the night march is inferred: no map of the time that was read shows it.'] + about))
    # View 1: the situation
    for k, v in (('base', 'thr'), ('fit', [-76.9, 39.15, -70.75, 41.85]), ('clock', 'December 1776'), ('tracks', ['TL-WA', 'TL-LE', 'TL-HE', 'TL-HO', 'TL-CO', 'TL-CL', 'TL-PK', 'TL-LH']), ('clashes', ['TLC01', 'TLC02']),
                 ('places', places(1, 5)), ('flags', places(1, 5)), ('no_trails', True), ('beat_seconds', 2), ('still_at', '1776-12-13')):
        st(LU, 'stepper.1.' + k, v if isinstance(v, (str, bool, int)) else json.dumps(v))
    # View 2: the two plans
    for k, v in (('base', 'nj76'), ('fit', [-74.99, 39.97, -74.56, 40.41]), ('clock', 'Christmas 1776'), ('tracks', ['TL-LS', 'TL-RA', 'TL-DO', 'TL-42', 'TL-WA2', 'TL-EW', 'TL-CA']), ('clashes', ['TLC03']),
                 ('places', places(6, 18)), ('flags', ['TLP06', 'TLP07', 'TLP09', 'TLP10', 'TLP12', 'TLP13']), ('no_trails', True), ('beat_seconds', 2), ('still_at', '1776-12-26'), ('side_colours', True), ('plan_marks', True)):
        st(LU, 'stepper.2.' + k, v if isinstance(v, (str, bool, int)) else json.dumps(v))
    # View 4: what followed
    for k, v in (('base', 'nj76'), ('fit', [-75.10, 40.03, -74.13, 40.84]), ('tracks', ['TA-WA', 'TA-CA', 'TA-DO', 'TA-CO', 'TA-LS', 'TA-MA']), ('clashes', ['TAC00', 'TAC01', 'TAC02']),
                 ('places', places(1, 16, 'TAP')), ('flags', ['TAP01', 'TAP02', 'TAP03', 'TAP04', 'TAP05', 'TAP06', 'TAP07', 'TAP08', 'TAP09']), ('steady', True), ('seconds', 60)):
        st(AF, 'stepper.1.' + k, v if isinstance(v, (str, bool, int)) else json.dumps(v))


def chapter():
    put((SN, 'Chapters'), CH, dict(chapter_id=CH, title='The Trenton campaign, 1776 to 1777', order='%s; trenton; %s' % (LU, AF), noindex='True',
                                   notes='Trenton in four views (Prompt 4, 25 Dec 2026). Unlisted: no link from any page. Making it public is Prompt 8 and Morgan\'s decision alone.'))
    def cd(p, k, v, why): put((SN, 'Chapter display'), (CH, p, k), dict(chapter_id=CH, playback_id=p, setting=k, value=v, why=why))
    cd(LU, 'step', 'views', 'One 1 to 4 bar across the pages (D-475)'); cd(AF, 'step', 'views', 'One 1 to 4 bar across the pages (D-475)'); cd('trenton', 'step', 'The battle', 'One 1 to 4 bar across the pages (D-475)')
    cd('trenton', 'regional', json.dumps({'page': LU, 'base': 'nj76', 'under': 'r76t'}), 'The New Jersey map under the battle, from the chapter only (D-475)')
    for p in (LU, AF):
        for k in ('playback.presenter.offer', 'playback.key.standard', 'playback.key.side_words'):
            cd(p, k, 'True', 'As the Greene chapter\'s lead-up')


if __name__ == '__main__': pages(); chapter(); data_io.save(); print('pages and chapter written')

# Seen on screen, 25 Dec 2026: Washington stood clear of Cornwallis in View 1 (pixels right, down of his place), and names are drawn on the
# side of their symbol that is away from a town's flag
T = data_io.table('Revolutionary War', 'Tracks'); T.set(('trenton-lead-up-1776', 'TL-WA'), nudge='-38,20')
for key, val in (('stepper.1.label_side', {'TL-HO': 'left', 'TL-CL': 'left'}), ('stepper.2.skip_names', ['Trenton']), ('stepper.1.skip_names', ['Amboy', 'NJ']), ('stepper.2.places', [p for p in places(6, 18) if p != 'TLP15']),
                 ('stepper.2.label_side', {'TL-LS': 'left', 'TL-RA': 'left', 'TL-EW': 'below', 'TL-DO': 'left', 'TL-CA': 'left'})):
    put((RW, 'Playback settings'), ('trenton-lead-up-1776', key), dict(playback_id='trenton-lead-up-1776', setting=key, value=json.dumps(val), why=''))
data_io.save()
put((RW, 'Playback settings'), ('trenton-aftermath-1777', 'stepper.1.label_side'),
    dict(playback_id='trenton-aftermath-1777', setting='stepper.1.label_side', why='',
         value=json.dumps({'TA-WA': 'left', 'TA-CA': 'left', 'TA-LS': 'left', 'TA-CO': 'left'})))
data_io.save()
# The project's standing rules, as the Greene lead-up: one main map on the Type of map menu (View 1's map is set by the view), and the sea off
# the Carolinas from the map of the Carolinas
st_ = dict(playback_id='trenton-lead-up-1776', why='')
for k, v in (('bases.1.hidden', True), ('bases.1.coast_from', 'sc-1775'), ('bases.1.lines_from', 'sc-1775')):
    put((RW, 'Playback settings'), ('trenton-lead-up-1776', k), dict(st_, setting=k, value=v))
data_io.save()
# The sea rule needs the map of the Carolinas in the file: a hidden map, never on the menu
base(LU, 4, [('id', 'sc'), ('label', 'The Carolinas, 1775 (for the sea only)'), ('short', '1775'), ('recon', 'sc-1775'), ('hidden', True)])
# At the end of View 4 a force that has left the map leaves its symbol too
T = data_io.table(RW, 'Tracks')
for u in ('TA-CA', 'TA-DO', 'TA-LS', 'TA-MA'):
    T.set(('trenton-aftermath-1777', u), hide_after_last_row='yes')
data_io.save()
