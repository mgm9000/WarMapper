"""HIST 340 Greene lead-up, Fix 8b (Opus, 14 Dec 2026, afternoon): the audit's fixes to Fix 8, and Morgan's answers of 13:58 PT.

Morgan, 14 Dec 2026, 13:58 PT: "Do the fixes in 8b". On the audit's questions: "1. Continue to draw dotted lines west." (the lines not
run by 1780); "2. Keep as is." (the Old Line); "3. Extend the line" (Virginia and North Carolina to the Cumberland Gap). Further:
"Colonial borders: 1. Make lines thinner and less bold. 2. Borders remain incomplete. 3. Place South Carolnia on the left hand side to
the interior of the colony (east, or left of colony) with a line pointing into it."
Audit: claude/greene-lead-up-fix8-opus-audit.md. Decisions D-251 onward in claude/greene-chapter-decisions-update-lead-up-fixes-fix8b.md.
Run once from the repository root, after pipeline/recon/seaboard_1776_borders_2026_12_14.py (the new lines in seaboard-1776.geojson):
    python3 pipeline/greene_leadup_fixes_fix8b_2026_12_14.py
Safe to run again: each change sets a cell to its new value. sc-1775.geojson is not touched (seven pages carry its records).
"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import data_io

B = 'Revolutionary War'; PB = 'greene-lead-up-1780'
SAID = 'Morgan, 14 Dec 2026, 13:58 PT'

# The style (D-252). "Make lines thinner and less bold": Fix 8's A was 1.8 px at 0.9. Lines run by 1780 dashed; lines not run, dotted.
DASH = [6, 3]; WIDTH = 1.3; OPACITY = 0.8
DOT_DASH = [0, 2.2]; DOT_WIDTH = 1.7
UNRUN = ['SB76-BND-X-VA-NC-WEST', 'SB76-BND-X-NC-35N', 'SB76-BND-X-PA-VA-SOUTH', 'SB76-BND-X-PA-WEST', 'SB76-BND-X-MD-WEST',
         'SB76-BND-X-GA-EF-LINE', 'SB76-BND-X-GA-WF-3228', 'PROV-NC-SC-WEST', 'PROV-SC-GA-TUGALOO']


def setting(name, value, what=None, why=None):
    t = data_io.table(B, 'Playback settings'); cells = {'value': value}
    if what is not None: cells['what it does'] = what
    if why is not None: cells['why'] = why
    if t.has((PB, name)): t.set((PB, name), cells)
    else: t.add(dict({'playback_id': PB, 'setting': name, 'what it does': '', 'why': ''}, **cells))


def cell(table, key, col):
    return data_io.table(B, table).get(key, col)


# ---- 1. The style: thinner and lighter; dashed and dotted (D-252)
setting('borders.dash', str(DASH), 'Colony lines run by 1780 are dashed: dash and gap in line widths', SAID + ': "Make lines thinner and less bold." Fix 8b, D-252 (was [4, 2])')
setting('borders.width', WIDTH, 'The width of the colony lines at zoom 5, in pixels (1.45 times at zoom 9, 2.2 times at 13)', 'Fix 8b, D-252 (was 1.8; 1.1 lost the Savannah line in its banks, 14 Dec pictures)')
setting('borders.opacity', OPACITY, 'The strength of the colony lines, dashed and dotted', 'Fix 8b, D-252 (was 0.9)')
setting('borders.unrun', json.dumps(UNRUN), 'The lines a charter, proclamation, order or agreement had set but no one had run by late 1780: drawn dotted',
        SAID + ': "Continue to draw dotted lines west." Fix 8b, D-251. The two of sc-1775 the audit named (finding 2) and the new ones of seaboard-1776 that were not run')
setting('borders.dot_dash', str(DOT_DASH), 'The dotted lines: round dots, the gap in line widths', 'Fix 8b, D-252')
setting('borders.dot_width', DOT_WIDTH, 'The size of a dot at zoom 5, in pixels', 'Fix 8b, D-252: a dot a little wider than the dashed line, so it reads as a dot')

# ---- 2. The lines on every base (D-251). View 4 and the gate (r75t, sc-1775 alone) draw the theater map's lines as well.
setting('bases.4.lines_from', 'seaboard-1776',
        "This base also draws the colony lines of seaboard-1776 (beyond sc-1775's sheet: Georgia's, the 35th parallel, Virginia and North Carolina west of 83.45 W)",
        SAID + ': "Borders remain incomplete." Fix 8b, D-251')
setting('bases.2.lines_from', 'sc-1775',
        "This base also draws the colony lines of sc-1775 (the Carolinas and Georgia: Mouzon's where he draws them, elsewhere today's state lines), which seaboard-1776 leaves out", None)
setting('bases.2.note', "The theater map alone, without the regional map of the Carolinas over it; the sea and the coast off the Carolinas are the regional map's (Mouzon, "
        "1775), and so are the lines of the Carolinas and Georgia: Mouzon's where he draws them, elsewhere today's state lines.", None,
        'Fix 8, D-243; Fix 8b, D-253: half the length of those lines is today\'s state lines, not Mouzon\'s (the audit, finding 1)')
T = data_io.table(B, 'Playback settings')
for n, old, new in (
        (2, "only today's relief and sea are drawn, so the map fills the window",
         "only today's relief and sea are drawn, and the colony lines of 1780 on today's state lines, so the map fills the window"),
        (4, "only today's relief and sea are drawn, so the map fills the window.",
         "only today's relief and sea are drawn, and the colony lines of the theater map (seaboard-1776, today's state lines), so the map fills the window.")):
    v = cell('Playback settings', (PB, 'bases.%d.terrain' % n), 'value')
    if old in v: T.set((PB, 'bases.%d.terrain' % n), value=v.replace(old, new))
    else: assert new in v, 'bases.%d.terrain has changed' % n

# ---- 3. The map's about text and the layer's record (D-253: the audit's finding 1)
R = data_io.table(B, 'Reconstructions')
old = ("In the Carolinas the lines are the regional map's, from Mouzon's map of 1775, and so are the colony lines of the Carolinas and Georgia where a page draws "
       "them over this map (North Carolina with Virginia west of 77 W and with South Carolina, and South Carolina with Georgia on the Savannah and the Tugaloo).")
new = ("In the Carolinas the lines are the regional map's (sc-1775), and so are the colony lines of the Carolinas and Georgia where a page draws them over this map: "
       "Mouzon's (1775) where he draws them, North Carolina with Virginia and with South Carolina east of the mountains; elsewhere today's state lines (Natural Earth), "
       "the Savannah, the Tugaloo, and the lines west of the 1772 line and of 81.7 W. Beyond the Carolinas and beyond the traced window the colony lines of 1780 are "
       "today's state lines too, or a straight line on the latitude where none lies there today; on the Greene lead-up a line run by 1780 is dashed and one set but "
       "not yet run is dotted (pipeline/recon/seaboard_1776_borders_2026_12_14.py).")
cur = cell('Reconstructions', 'seaboard-1776', 'about')
if old in cur: R.set('seaboard-1776', about=cur.replace(old, new))
else: assert new in cur, 'the about text of seaboard-1776 has changed: look before editing it'
data_io.table(B, 'Recon layers').set(('seaboard-1776', 'boundaries'),
    title='The colony lines of 1780: run (dashed on the Greene lead-up) and set but not yet run (dotted)',
    how_read=("Today's state lines where they follow lines run before the war; Sayer & Bennett draw them dotted. Since 14 Dec 2026 also the lines of 1780 beyond the "
              "traced window and inside the seam where sc-1775 draws none (SB76-BND-X-...): today's state and national lines, or a straight line on the latitude, each "
              "with its own record of when it was set and run (S259-S269)."))

# ---- 4. Sources for when each line was set and run (D-251)
S = data_io.table('Sources and notes', 'Sources')
SRC = [
    ('S259', 'Boundaries of Georgia', 'New Georgia Encyclopedia', 'read 2026-12-14', 'encyclopedia article',
     'New Georgia Encyclopedia, "Boundaries of Georgia": the proclamation of 1763 (the St. Marys, and the line to the Flint and Chattahoochee, run 1800); the 35th parallel marked by Ellicott, 1811.',
     'https://www.georgiaencyclopedia.org/articles/history-archaeology/boundaries-of-georgia/'),
    ('S260', 'Proceedings of Commissioners to Settle the Pennsylvania-Virginia Boundary, 27-31 August 1779', 'Founders Online (Papers of Thomas Jefferson)', '1779-08-31', 'Primary: agreement',
     'Founders Online, The Papers of Thomas Jefferson 01-03-02-0087: the Baltimore agreement, Mason and Dixon\'s line extended five degrees of longitude from the Delaware, then a meridian.',
     'https://founders.archives.gov/documents/Jefferson/01-03-02-0087'),
    ('S261', "West Virginia's boundaries", 'West Virginia Archives and History', 'read 2026-12-14', 'archive page',
     'West Virginia Archives and History, "West Virginia\'s Boundaries": the commissioners\' reports of 18 Nov 1784 (the southern line completed) and 23 Aug 1785 (the western line).',
     'https://archive.wvculture.org/history/government/wvboundaries.html'),
    ('S262', 'Thomas Walker', 'Tennessee Encyclopedia', 'read 2026-12-14', 'encyclopedia article',
     'Tennessee Encyclopedia, "Thomas Walker": Walker and Smith, Virginia\'s commissioners, ran the North Carolina-Virginia western line in 1779-80.', 'https://tennesseeencyclopedia.net/entries/thomas-walker/'),
    ('S263', 'The New Hampshire and Massachusetts boundary, surveyed 1741', 'Colonial Society of Massachusetts', 'read 2026-12-14', 'society publication',
     'Colonial Society of Massachusetts (colonialsociety.org/node/349): the line was surveyed by New Hampshire in February and March 1741.', 'https://colonialsociety.org/node/349'),
    ('S264', 'New York State Law, section 5: Canada boundary line', 'State of New York', 'read 2026-12-14', 'statute',
     'N.Y. State Law sec. 5: the 45th parallel "as originally run by Valentine and Collins, 1771-1774".', 'https://www.nysenate.gov/legislation/laws/STL/5'),
    ('S265', 'Maryland v. West Virginia, 217 U.S. 1 (1910)', 'Supreme Court of the United States', '1910', 'court decision',
     'Maryland v. West Virginia, 217 U.S. 1 (1910): the Deakins line, run in 1788 from the Fairfax Stone (1746) north to Pennsylvania.', 'https://supreme.justia.com/us/217/1/case.html'),
    ('S266', "Historic Origins of Alabama's Boundaries", 'Encyclopedia of Alabama', 'read 2026-12-14', 'encyclopedia article',
     'Encyclopedia of Alabama, "Historic Origins of Alabama\'s Boundaries": in 1764 West Florida\'s northern line was moved to about 32 deg 28 min, due east from the mouth of the Yazoo to the Chattahoochee.',
     'https://www.encyclopediaofalabama.org/article/h-1602'),
    ('S267', 'Vermont v. New Hampshire, 289 U.S. 593 (1933)', 'Supreme Court of the United States', '1933', 'court decision',
     'Vermont v. New Hampshire, 289 U.S. 593 (1933): the Order in Council of 20 July 1764 declared the western banks of the Connecticut the line between New York and New Hampshire.',
     'https://supreme.justia.com/us/289/593/case.html'),
    ('S268', 'New Hampshire v. Maine, 434 U.S. 1 (1977)', 'Supreme Court of the United States', '1977', 'court decision',
     'New Hampshire v. Maine, 434 U.S. 1 (1977), quoting the decree of 1740: up the Piscataqua and the Salmon Falls to its head, then north two degrees west.',
     'https://www.law.cornell.edu/supremecourt/text/434/1'),
    ('S269', 'Treaty of Paris, 1763', 'Avalon Project, Yale Law School', '1763-02-10', 'Primary: treaty',
     'The definitive treaty of 10 Feb 1763 (Avalon Project): the Mississippi the line between the British colonies and Louisiana.', 'https://avalon.law.yale.edu/18th_century/paris763.asp'),
]
for sid, title, author, date, typ, cit, url in SRC:
    row = {'source_id': sid, 'title': title, 'author': author, 'date': date, 'type': typ, 'citation': cit, 'page verified?': 'read 14 Dec 2026 (search result)', 'url': url,
           'notes': 'Read as a search result on 14 Dec 2026 (Fix 8b of the Greene lead-up), for when a colony line was set and run.', 'used_for': 'greene-lead-up-1780; seaboard-1776',
           'war': 'ARW', 'kind': typ, 'site': url.split('/')[2]}
    if S.has(sid): S.set(sid, row)
    else: S.add(row)

# ---- 5. SOUTH CAROLINA on View 1, on the left (D-254). Morgan: "Place South Carolnia on the left hand side to the interior of the colony ... with a line
# pointing into it"; asked where it fits, "Left where it fits". A search of every spot 0.15 degrees apart at 1100x800, 1200x800, 1280x720, 1366x768,
# 1440x900, 1536x864 and 1920x1080 (the name, its line and the point clear of the box, the map's buttons and cards, forces, flags, clashes, numbers,
# names and the colony lines; the name wholly west of South Carolina's line) found room on the left only at 1280, 1366, 1536 and 1920. So a list,
# tried in order: in Georgia near the Savannah (1536 and wider), further west over the Creek country (1280, 1366), then at sea (1440: the line 6 px
# clear of the North Carolina line's end; 1100 and 1200: about 1 px, the most the coast there allows).
SC = [[-84.15, 33.6, -81.75, 33.8], [-85.5, 33.3, -81.35, 33.95], [-76.8, 33.2, -79.15, 33.95], [-75.2, 34.0, -79.2, 34.15]]
setting('stepper.1.name_leader', json.dumps({'SOUTH CAROLINA': SC}), 'SOUTH CAROLINA on View 1: the first of these places whose name and line are clear is used',
        'D-210 (Fix 4); Fix 7, D-240; Fix 8; ' + SAID + ': "Place South Carolnia on the left hand side ... with a line pointing into it"; "Left where it fits". Fix 8b, D-254')

# ---- 6. Colony names off the lines (D-255; the audit's findings 4 and 5, and the new test, tests/views/check_fix8b.py, which plays every view and
# counts a line inside a name's whole box, its half-width added). Fix 8b's Potomac line runs through MARYLAND, and no place inside Maryland holds a
# name 108 px wide clear of both the Potomac and Mason and Dixon's line at these zooms (a search of every spot 0.05 degrees apart found clear spots
# only in Virginia): Maryland gets the abbreviation MD, like MA, CT, NJ and DE (Morgan, row 13). MA on View 3 moves off the line with New York;
# the page's own SOUTH CAROLINA (drawn on a phone, where name_at is not used) moves east off the Savannah; DE's row (a phone's) east off the line
# with Maryland.
L = data_io.table(B, 'Labels')
for r in L.rows:
    if r[0] != PB or r[7] != 'area': continue
    if r[1] in ('MARYLAND', 'MD') and r[10] == 'seaboard-1776': r[1], r[3], r[4] = 'MD', '39.35', '-76.75'
    if r[1] == 'SOUTH CAROLINA' and r[10] == '': r[4] = '-80.6'
    if r[1] == 'DE' and r[10] == 'seaboard-1776': r[4] = '-75.36'
na = json.loads(cell('Playback settings', (PB, 'stepper.3.name_at'), 'value')); na['MA'] = [-72.95, 42.2]
setting('stepper.3.name_at', json.dumps(na, ensure_ascii=False), None, 'Fix 4, colony names; Fix 8, D-245 (DE); Fix 8b, D-255 (MA off the line with New York)')

data_io.save()
print('Fix 8b rows written')
