"""Trenton in four views, Prompt 4 part 2 (Opus, 25 Dec 2026): the audit's corrections (claude/trenton-p4-position-audit.md, D-485; Morgan, 25 Dec 2026: "Yes")
and why each standing force stood where it did (SR-33, D-484; Morgan: "Yes. But only if the stationary unit is at a location for some verfied operational
or tactical purpose."). Run after trenton_campaign_ties:  python3 pipeline/trenton_campaign_audit_2026_12_25.py   (safe to run again)
"""
import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(ROOT, 'tools'))
import data_io

RW = 'Revolutionary War'
P, H, T, R, E = (data_io.table(RW, s) for s in ('Positions', 'Hypotheses', 'Tracks', 'Routes', 'Events'))
DONE = 'Audited and corrected by Claude (Opus), 25 Dec 2026; Morgan, 25 Dec 2026, on applying the corrections: "Yes"'


def fix(pid, start=None, end=None, prec=None, **kw):
    if start: kw.update(start_earliest=start, start_latest=start)
    if end: kw.update(end_earliest=end, end_latest=end)
    if prec: kw['coord_precision_m'] = prec
    P.set(pid, review_status=DONE, **kw)


# ---- 1. the audit: rows whose place, dates or rating change
fix('TL-42-01', end='1776-12-23', source_pages='S21 pp. 44-47, 69-70, 319-320; S275 pp. 31, 38', notes='Meant for Burlington; the row galleys kept them out. On 23 Dec Donop took them to Mount Holly.')
row42 = {k: v for k, v in P.get('TL-42-01').items() if v not in (None, '')}
mh = P.get('TL-DO-03')
row42.update(pos_id='TL-42-02', start_earliest='1776-12-23', start_latest='1776-12-23', end_earliest='1776-12-26', end_latest='1776-12-26', place_description='Mount Holly',
             lat=mh['lat'], lon=mh['lon'], coord_source=mh['coord_source'], coordinate_basis=mh['coordinate_basis'], coordinate_confidence=mh['coordinate_confidence'],
             coord_precision_m=mh['coord_precision_m'], source_pages='S21 pp. 70, 398-399; S275 pp. 38-39, 42', position_method='stated', overall_confidence='medium',
             notes="Donop posted the 42nd and Block's battalion here to gather forage and stores. Fischer still has them at Black Horse on the 26th: TLH12.", review_status=DONE)
if P.has('TL-42-02'): P.set('TL-42-02', **{k: v for k, v in row42.items() if k != 'pos_id'})
else: P.add(row42)
T.set(('trenton-lead-up-1776', 'TL-42'), rows='TL-42-01; TL-42-02')
r = dict(route_id='RT-TL-42-01-TL-42-02', campaign_id='ARW-TL', unit_id='TL-42', kind='march', from_pos_id='TL-42-01', to_pos_id='TL-42-02',
         **{'waypoints (lat, lon; ...)': R.get('RT-TL-DO-02-TL-DO-03')['waypoints (lat, lon; ...)']}, source_ids='S21; S275', confidence='low',
         notes="With Donop, on 23 Dec. Straight between named places: inferred, low.", playback='yes')
if not R.has(r['route_id']): R.add(r)
E.set('TLE07', pos_ids='TL-DO-03; TL-42-02')
fix('TL-PK-01', prec=12000, position_method='inferred', coordinate_basis="Schematic: on the water beside Newport. The ships anchored in Weaver's Cove, six miles north of the town (S276 PDF 624)")
fix('TL-LH-01', position_method='inferred', source_pages='S276 PDF 625, 692')
fix('TL-LE-01', end='1776-12-13', source_pages='S276 PDF 618-619, 947; S21 pp. 55-56, 59', coordinate_confidence='medium',
    coordinate_basis="GeoNames town point (S279): today's Bernardsville, taken for Vealtown. S276 PDF 947: Vealtown was later named Bernardsville")
fix('TL-WA-02', prec=2000)
fix('TL-EW-01', source_ids='S20; S21; S59; S273', source_pages='S20; S21 p. 312; S59 pp. 36-37; S273 PDF 234',
    coordinate_basis="The Pennsylvania bank across from the Trenton Ferry of the battle page. His line ran from opposite Bordentown to within two miles of Yardley's Mill, with the main force near the fort above Hoop's Mill (S21 p. 312), which is not placed on the ground here")
fix('TL-CA-01', source_pages='S59 p. 37; S21 pp. 75, 311, 423')
fix('TL-CA-P1', source_pages='S282; S283; S21 pp. 113, 218-219; S59 pp. 39, 49')
fix('TL-CL-01', source_ids='S276; S277; S281; S59', source_pages='S276 PDF 623-624; S277 pp. 365-366 n.; S281 p. 89; S59 p. 29 (sent there, no date)')
fix('TL-LB-01', prec=2000, lat=40.10936, lon=-74.71633, source_ids='S21; S275', source_pages='S21 pp. 48-49, 69, 398-399; S275 p. 31',
    coordinate_basis='The midpoint of Black Horse and Bordentown: "half way between" them (S21 p. 48)')
fix('TA-MA-03', start='1777-01-03 10:30', end='1777-01-03 11:30', overall_confidence='low', source_ids='S59; S21; S273; S276', source_pages='S21 pp. 294-295; S59 p. 67; S273 PDF 403; S276 PDF 674',
    notes='The 17th Foot, which pushed on and joined Leslie (Howe). Mawhood himself may have gone to Princeton: TAH10. The 55th and 40th went back to Brunswick. The hours are for the picture.')
fix('TA-DO-04', end='1777-01-01 14:00', source_ids='S21; S275; S278; S59', source_pages='S21 pp. 238, 426; S275 pp. 44, 48; S278 n. 5; S59 p. 55',
    notes='Arrival: see TAH02. On 1 Jan his grenadiers and jägers went forward from Princeton; on the 2nd he led the advance on Trenton: TAH11. The hour is for the picture.')
fix('TA-CO-03', start='1777-01-02 11:30', end='1777-01-02 12:30', source_ids='S59; S21; S275', source_pages='S59 pp. 55-57; S21 pp. 257-260; S275 p. 48',
    notes='"About noon" (Ewald, S275 p. 48). The first alarm gun on the road below was about 10:00 (S21 p. 259). Number 4 stands here. Hand\'s riflemen held the road into the afternoon.')
fix('TA-CO-05', start='1777-01-03 12:00', end='1777-01-03 16:30', source_ids='S59; S21; S276; S275', source_pages='S59 p. 69; S21 p. 296 (Howe to Germain, 5 Jan 1777); S276 PDF 676-678; S275 p. 50',
    notes='The first patrol came in an hour after Washington left at 11:00; the rear by 16:00; he left at dusk (S276).')
fix('TA-LS-03', start='1777-01-03 12:00', source_ids='S21; S273; S276', source_pages='S21 pp. 296, 461; S273 PDF 408; S276 PDF 677')
fix('TA-CA-05', prec=1600, source_ids='S21; S59; S273', source_pages='S21 pp. 254, 460; S59 pp. 56, 60; S273 PDF 365',
    notes='Ordered in on 1 Jan; the whole force was in by 11:00 on the 2nd (S21 p. 254). He stood on the right, about a mile from the town (S273 PDF 365; S59 p. 60): drawn closer in, beside Washington. From here he marches with Washington.')
# ---- citations and notes only
fix('TA-DO-02', source_pages='S275 pp. 43-44; S21 pp. 234, 399', notes="Ewald found the corps here at 10:00 on the 27th. Stryker and Donop's report name Black Horse, then Allentown.")
fix('TA-DO-03', source_pages='S275 p. 44; S21 pp. 234-236, 398-399')
fix('TA-LS-01', source_ids='S59; S21; S278', source_pages='S59 pp. 30, 54-55; S21 pp. 235, 248; S278 n. 5', notes='S59 p. 55 has him already forward at Maidenhead on 2 Jan.')
fix('TA-LS-02', source_pages='S59 pp. 55, 63; S21 pp. 248, 271, 294')
fix('TA-CO-01', source_ids='S21; S59; S278', source_pages='S21 pp. 248, 293; S59 pp. 54-55; S278 n. 5 (Robertson: marched at daybreak on 1 Jan)')
fix('TA-WA-03', source_pages='S21 pp. 217, 429; S59 pp. 50-53')
fix('TA-WA-04', source_pages='S59 p. 53; S273 PDF 326-327; S21 p. 435')
fix('TA-WA-09', notes="Washington's report to Congress is dated Pluckemin, 5 Jan. S59 p. 70 has the army there on the morning of the 4th.")
data_io.table('Sources and notes', 'Sources').set('S148', page_offset='PDF page = printed page + 14; + 16 at pp. 103-104 (p. 104 is PDF 120)')

# ---- 2. the conflicts, on record
H.set('TLH03', evidence_for='S276 PDF 624; S277 pp. 365-366 n.; S281 p. 89', adopted_because='Three sources against one, and the ships had anchored on the 7th')
H.set('TAH04', evidence_against='S21 p. 242: the light troops reached Bordentown at 14:00 on the 29th; p. 253')
BY = dict(decided_by='proposed by Claude (Opus), 25 Dec 2026')
for h in (dict(hypothesis_id='TLH12', question='Where were the 42nd Foot and Block\'s battalion on 25 Dec 1776?', reading_a='Mount Holly', reading_b='Black Horse',
               evidence_for="S21 p. 70; Donop's report of 27 Dec, S21 p. 399; S275 pp. 38, 42: Scots at Mount Holly on the 26th", evidence_against="S273 PDF 299: \"Stirling's Highlanders at Blackhorse\"",
               adopted_reading='A', adopted_because="Donop's own report and an officer who was there", confidence='high', status='Decided', decided_by='Morgan', decided_on='2026-12-25', rows='TL-42-01; TL-42-02', source_ids='S21; S275; S273'),
          dict(hypothesis_id='TAH10', question='Where did Mawhood go after Princeton?', reading_a='To Leslie at Maidenhead, with the 17th Foot', reading_b='Towards Princeton, while the 17th got away to Maidenhead',
               evidence_for='S21 p. 295: Howe to Germain', evidence_against='S59 p. 67; S273 PDF 403; S276 PDF 674', adopted_reading='The symbol follows the 17th Foot; the row is rated low',
               adopted_because='All agree that men of the 17th reached or made for Maidenhead', confidence='low', status='Proposed reading, for his yes', rows='TA-MA-03', source_ids='S21; S59; S273; S276', **BY),
          dict(hypothesis_id='TAH11', question="Where did Donop's corps start on 2 Jan 1777?", reading_a='At Maidenhead, where it had gone on the 1st', reading_b='At Princeton, at the head of the column',
               evidence_for='S275 p. 48: Ewald found him there before noon; S278 n. 5: forward of Princeton on the 1st', evidence_against='S59 p. 55', adopted_reading='A',
               adopted_because='Ewald served under him', confidence='medium', status='Proposed reading, for his yes', rows='TA-DO-04', source_ids='S275; S278; S59', **BY)):
    if not H.has(h['hypothesis_id']): H.add(h)

# ---- 3. why each standing force stood there: the note opens with it, with its source
PURPOSE = {
    'TL-WA-01': 'to guard the Delaware crossings against the British (S21 pp. 310-313)',
    'TL-LE-01': "a night's halt on the march to join Washington (S276 PDF 618-619)",
    'TL-HE-01': 'sent into New Jersey by Washington to protect the country and support the cause there (S281 p. 90)',
    'TL-HO-01': "the army's base, and Howe's headquarters for the winter (S59 p. 31)",
    'TL-CO-01': 'the advance halted at the Delaware for want of boats, until winter quarters were settled (S21 pp. 327-328)',
    'TL-CL-01': 'sent to seize Newport for its ice-free harbour (S276 PDF 623-624)',
    'TL-PK-01': "brought Clinton's troops to seize the harbour (S276 PDF 623-624)",
    'TL-LH-01': "the admiral's flagship and naval command; most of the navy's ships were tied to supporting the army (S276 PDF 625, 692)",
    'TL-LS-01': "winter garrison, in Howe's chain of posts (S59 p. 30)",
    'TL-RA-01': "winter garrison, in Howe's chain of posts (S59 pp. 30-31)",
    'TL-GR-01': 'headquarters of the British command in New Jersey (S59 p. 31)',
    'TL-LB-01': 'an outpost, to be near Bordentown (S21 pp. 48, 399)',
    'TL-WA-02': 'assembled to cross and attack Trenton (S21 p. 114)',
    'TL-EW-01': 'to guard the river opposite Trenton and Bordentown (S21 p. 312)',
    'TL-CA-01': 'posted to oppose any landing near Bristol (S21 p. 311)'}
NOTES = {   # the rest of the note, where the audit corrects it
    'TL-CL-01': 'The sources differ on the landing, 7 or 8 Dec; he marched into Newport on the 8th. S148 p. 104 has 26 Dec: wrong.',
    'TL-WA-02': 'The troops were to parade a mile back of the ferry on the evening of 25 Dec.',
    'TL-LB-01': 'For the pane, not drawn. Went with Donop to Mount Holly on 23 Dec, then back here (S21 p. 399).',
    'TL-LS-01': 'Marched to Springfield and back on 17 and 18 Dec (S59 pp. 35-36): pane only.'}
for pid, why in PURPOSE.items():
    rest = NOTES.get(pid) or (P.get(pid)['notes'] or '')
    if rest.startswith('Purpose: '): rest = rest.split(').', 1)[1].strip()
    P.set(pid, notes=('Purpose: %s. %s' % (why, rest)).strip())
data_io.table(RW, 'Control places').set('TLP16', notes='A plain dot. The 42nd lay here to 23 Dec.')
data_io.save(); print('audit and purposes written')
