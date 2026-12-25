"""Trenton in four views, Prompt 4 part 2 (25 Dec 2026): the rows Morgan approved for Views 1, 2 and 4 (claude/trenton-p2-*.csv; D-476, D-478).
View 3's lines and the battle's corrections are Prompt 5's and are not here. Run from the repo root:  python3 pipeline/trenton_campaign_rows_2026_12_25.py

Then: pipeline/nj_recon_rows_2026_12_25.py, pipeline/trenton_campaign_pages_2026_12_25.py, tools/make_relief.py, the export and the build.
"""
import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(ROOT, 'tools'))
import data_io

SN, RW = 'Sources and notes', 'Revolutionary War'
TLP, TAP = 'trenton-lead-up-1776', 'trenton-aftermath-1777'
BY = 'Proposed by Claude (Opus), Prompt 2, 24 Dec 2026: a draft; Morgan to review'
OK = 'Proposed by Claude (Opus), Prompt 2, 24 Dec 2026; approved by Morgan with his changes, 25 Dec 2026.'
PR = 'proposed by Claude (Opus), 24 Dec 2026'
YES = 'Proposed reading, for his yes'
WIKI, HF = 'Historical Info/Revolutionary War/', 'yes, for the pages cited'


def add(book, sheet, rows):
    T = data_io.table(book, sheet)
    for r in rows: T.add({k: v for k, v in r.items() if v not in (None, '')})


# ---- sources (S275 to S283; S284 to S290 are the New Jersey map's script)
def source(sid, title, author, date, typ, cite, used, kind, rights_status, may_host, notes='', local=WIKI, offset='', url=''):
    return dict(source_id=sid, title=title, author=author, date=date, type=typ, citation=cite, used_for=used, kind=kind, war='ARW', rights_status=rights_status, may_host=may_host,
                rights_checked='2026-12-24', local_copy=local, page_offset=offset, notes=notes, url=url, **{'page verified?': HF})


BOTH = TLP + '; ' + TAP
SOURCES = [
    source('S275', 'Diary of the American War: A Hessian Journal', 'Johann Ewald; tr. and ed. Joseph P. Tustin', '1979', "Primary: officer's diary, in translation", 'New Haven: Yale University Press, 1979, pp. 27-51', BOTH, 'book', 'in copyright', 'no: cite',
           'Second-hand on 26 Dec and Princeton', offset='printed page = PDF page less 36'),
    source('S276', 'The British Are Coming: The War for America, Lexington to Princeton, 1775-1777', 'Rick Atkinson', '2019', 'Modern secondary: scholarly history', 'New York: Henry Holt, 2019. Cited by PDF page: the copy has no printed pages', BOTH, 'book', 'in copyright', 'no: cite'),
    source('S277', 'The Papers of General Nathanael Greene, vol. I, December 1766 to December 1776', 'Nathanael Greene; ed. Richard K. Showman', '1976', "Primary: letters, with editors' notes", 'Chapel Hill: University of North Carolina Press, 1976, pp. 366-374', TLP, 'book',
           'notes in copyright; letters public domain', 'no: cite', offset='printed page = PDF page less 60'),
    source('S278', 'John Cadwalader to George Washington, 31 December 1776', 'John Cadwalader', '1776-12-31', 'Primary: letter', 'Papers of George Washington, Revolutionary War Series, vol. 7', TAP, 'letter', 'letter public domain; notes in copyright', 'the letter only',
           url='https://founders.archives.gov/documents/Washington/03-07-02-0386'),
    source('S279', 'GeoNames: populated places over 1,000', 'GeoNames', 'read 2026-12-24', 'Modern gazetteer', 'Town points, as carried in the reverse_geocoder data file', BOTH, 'dataset', 'CC BY 4.0', 'yes, with credit', local='', url='https://www.geonames.org/'),
    source('S280', "Markers: Route of Washington's March, nos. 1 to 12 (Sons of the American Revolution, 1914), and Dunk's Ferry", 'Historical Marker Database', 'read 2026-12-24', 'Modern: marker pages', 'HMDB 4057, 4074, 4251, 4252, 4253, 4256, 4258, 4260, 4262, 4263, 4264, 4265; 35872',
           TAP, 'web', 'in copyright', 'no: cite', 'No. 9 has clearly been moved, says the page. The 1914 line is a later reading of the route', local='', url='https://www.hmdb.org/m.asp?m=4057'),
    source('S281', 'Memoirs of Major General William Heath', 'William Heath; ed. William Abbatt', '1901 (first printed 1798)', 'Primary: memoir, day by day', 'New York: W. Abbatt, 1901, pp. 89-95', TLP, 'book', 'public domain', 'yes', 'He writes of himself as "our General"',
           local=WIKI + 'memoirsofmajorge00heatrich.pdf', offset='printed page = PDF page less 20', url='https://archive.org/details/memoirsofmajorge00heatrich'),
    source('S282', 'George Washington to Colonel John Cadwalader, 25 December 1776 (first letter)', 'George Washington', '1776-12-25', 'Primary: letter', 'Papers of George Washington, Revolutionary War Series, vol. 7, pp. 438-439', TLP, 'letter', 'letter public domain; notes in copyright', 'the letter only',
           url='https://founders.archives.gov/documents/Washington/03-07-02-0342'),
    source('S283', 'George Washington to Colonel John Cadwalader, 25 December 1776 (second letter, 6 p.m.)', 'George Washington', '1776-12-25', 'Primary: letter', 'Papers of George Washington, Revolutionary War Series, vol. 7, p. 439', TLP, 'letter', 'letter public domain; notes in copyright', 'the letter only',
           url='https://founders.archives.gov/documents/Washington/03-07-02-0343'),
]
# sources already on the sheet that the new pages cite: a Source uses row each, so the page lists them
CITED = {TLP: ['S20', 'S21', 'S59', 'S121', 'S136', 'S148', 'S273'], TAP: ['S20', 'S21', 'S59', 'S121', 'S148', 'S273']}
CAMP = {TLP: 'ARW-TL', TAP: 'ARW-TA'}

CAMPAIGNS = [
    dict(campaign_id='ARW-TL', war_id='ARW', name='From New York to the Delaware, 1776 (Trenton chapter, lead-up)', start_date='1776-09-15', end_date='1776-12-26', notes='Views 1 and 2 of the Trenton chapter. Kept apart from ARW-TP so that the battle page gains nothing.'),
    dict(campaign_id='ARW-TA', war_id='ARW', name='After Trenton: 26 December 1776 to 7 January 1777 (Trenton chapter)', start_date='1776-12-26', end_date='1777-01-07', notes='View 4 of the Trenton chapter.'),
]
T = 'The Trenton campaign, 1776 to 1777'
PLAYBACKS = [
    dict(playback_id=TLP, battle_file_id=TLP, campaign_id='ARW-TL', title=T, subtitle='The situation, and the two plans', time_unit='day', time_zero='1776-09-01', time_start='1776-09-01', time_end='1776-12-26', calendar_first='1776-09-01', days_numbered='no',
         origin_lat='40.2203', origin_lon='-74.765', west='-84.6', south='31.4', east='-70.2', north='42.6', opening_label='The situation', opening_text='Press Next to step through the campaign: the situation, the two plans, the battle, and what followed.'),
    dict(playback_id=TAP, battle_file_id=TAP, campaign_id='ARW-TA', title=T, subtitle='What followed', time_unit='minute', time_zero='1776-12-26 00:00', time_start='1776-12-26 12:00', time_end='1777-01-07 12:00', calendar_first='1776-12-26', days_numbered='no',
         origin_lat='40.2203', origin_lon='-74.765', west='-75.3', south='39.85', east='-73.9', north='41.0', opening_label='What followed', opening_text='From the return to Pennsylvania to winter quarters.',
         focus_start='1776-12-26 12:00', focus_end='1777-01-07 12:00'),
]

# ---- units: id, name, label, side, nation, branch, echelon, sources, notes
UNITS = [
    ('TL-WA', "Washington's army behind the Delaware", 'Washington', 'US', 'Infantry', 'Army', 'S59; S21', 'No strength on the map. S59 p. 28: 3,400 effectives on 1 Dec, after 2,600 enlistments ran out.'),
    ('TL-LE', "Lee's division (Sullivan's from 13 Dec)", 'Lee', 'US', 'Infantry', 'Division', 'S59; S276', '2,500 crossed the Hudson (S59 p. 28). The size mark is ours: the sources say "force" or "contingent".'),
    ('TL-HE', "Heath's division", 'Heath', 'US', 'Infantry', 'Division', 'S281; S59; S273', "3,000 men at Peekskill in November (S59 p. 25); 4,089 effectives (S273, PDF 187). Lee calls it a division (letter of 9 Dec, S281 p. 90). He took only part of it over the river: Parsons's brigade and two regiments."),
    ('TL-HO', "Howe's army: New York", 'Howe', 'CR', 'Infantry', 'Army', 'S59; S276', 'Headquarters in the city.'),
    ('TL-CO', "Cornwallis's field force in New Jersey", 'Cornwallis', 'CR', 'Infantry', 'Corps', 'S21; S59', 'The general orders of 14 Dec speak of his "Corps" (S21 p. 48).'),
    ('TL-CL', "Clinton's force at Newport", 'Clinton', 'CR', 'Infantry', 'Corps', 'S59; S276', '7,100 (S59 p. 29); 7,000 (S276, PDF 624). The size mark is ours.'),
    ('TL-PK', "Commodore Sir Peter Parker's squadron", 'British ships', 'CR', 'Naval', 'Squadron', 'S276', ''),
    ('TL-LH', "Admiral Lord Howe's fleet at New York", 'British ships', 'CR', 'Naval', 'Squadron', 'S276', 'Lord Howe aboard the Eagle (S276, PDF 625).'),
    ('TL-LS', "Leslie's brigade (2nd British brigade, with light infantry and dragoons)", 'Leslie', 'CR', 'Infantry', 'Brigade', 'S59; S21', ''),
    ('TL-RA', "Rall's brigade (regiments Rall, Lossberg and Knyphausen)", 'Rall', 'CR', 'Infantry', 'Brigade', 'S21; S59', '1,382 effectives (S59 p. 42); about 1,400 (S21 p. 40). Also 50 jägers, 20 dragoons, six 3-pounders (S21 p. 316).'),
    ('TL-DO', "Donop's brigade (Hessian grenadiers)", 'Donop', 'CR', 'Infantry', 'Brigade', 'S59; S21; S275', ''),
    ('TL-42', "42nd Foot and Block's grenadier battalion (Lt. Col. Stirling)", '42nd Foot', 'CR', 'Infantry', 'Battalion', 'S21; S275', 'Two battalions. The British officer is not the American Lord Stirling.'),
    ('TL-LB', "Linsing's grenadier battalion", 'Linsing', 'CR', 'Infantry', 'Battalion', 'S275', 'For the pane.'),
    ('TL-GR', "Grant's command at Brunswick", 'Grant', 'CR', 'Infantry', 'Brigade', 'S59; S21', 'For the pane: outside the frame of View 2.'),
    ('TL-EW', "Ewing's brigade (Pennsylvania militia)", 'Ewing', 'US', 'Militia', 'Detachment', 'S59; S20', '826 Pennsylvania Associators (S59 p. 37).'),
    ('TL-CA', "Cadwalader's force (Philadelphia Associators and Hitchcock's Continentals)", 'Cadwalader', 'US', 'Militia', 'Detachment', 'S59; S20', '1,500 Associators and 822 New England Continentals (S59 pp. 37-38): mostly militia, so the frame says Militia. See TLH11.'),
    ('TA-WA', "Washington's army", 'Washington', 'US', 'Infantry', 'Army', 'S59; S21', 'About 3,300 Continentals after 1 Jan (S59 p. 53); about 5,000 with the militia at Trenton on 2 Jan (S21 p. 460: Washington counts Cadwalader and Mifflin at 3,600).'),
    ('TA-CA', "Cadwalader's force", 'Cadwalader', 'US', 'Militia', 'Detachment', 'S59; S21', '1,800 (S59 p. 52).'),
    ('TA-DO', "Donop's Hessians", 'Donop', 'CR', 'Infantry', 'Brigade', 'S275; S21; S59', ''),
    ('TA-CO', "Cornwallis's force", 'Cornwallis', 'CR', 'Infantry', 'Corps', 'S59; S21', 'About 8,000 marched on Trenton: 10,000 in the whole force (S59 p. 55), 8,000 (S21 p. 248), 9,000 (S276, PDF 661). See TAH05.'),
    ('TA-LS', "Leslie's brigade", 'Leslie', 'CR', 'Infantry', 'Brigade', 'S59; S21', ''),
    ('TA-MA', "Mawhood's brigade (17th, 40th and 55th Foot)", 'Mawhood', 'CR', 'Infantry', 'Brigade', 'S59; S21', ''),
]
HESSIAN = {'TL-RA', 'TL-DO', 'TL-LB', 'TA-DO'}
NATION = lambda u, s: 'United States' if s == 'US' else 'Hesse-Cassel' if u in HESSIAN else 'Great Britain'

# ---- positions: a place is (lat, lon, coord_source, precision_m, coordinate_basis, coordinate_confidence)
GN_WHY = "GeoNames town point (S279): today's town centre, taken for the place of 1776"
def GN(lat, lon, prec, conf='medium', more=''): return (lat, lon, 'S279', prec, GN_WHY + more, conf)
def TR(conf): return ('40.2203', '-74.765', 'derived', '300', 'The origin point of the Trenton battle page: the middle of the town of 1776', conf)
PRIN = ('40.3487', '-74.6593', 'derived', '500', 'As row T62 of the Trenton battle: the town centre (Nassau Hall)', 'medium')
XW = ('40.1543', '-74.6513', 'derived', '800', 'As the Trenton battle page places it', 'medium')
BH = ('40.0725', '-74.72083', 'S121', '1000', "Wikipedia's coordinate for Columbus, New Jersey (S121), read 24 Dec 2026; the page gives Black Horse as the village's first name", 'medium')
FERRY = ('40.2975', '-74.87639', 'S121', '1000', "Wikipedia's coordinate for Washington Crossing Historic Park, the Pennsylvania landing (S121), read 24 Dec 2026", 'medium')
MHOLLY = GN('39.99289', '-74.78766', '1000')
BORD = GN('40.14622', '-74.71183', '800')
BRUNS = GN('40.48622', '-74.45182', '1500')
BRIS = GN('40.10067', '-74.85183', '1000')
MAID = GN('40.29733', '-74.7296', '800', more=". Maidenhead is today's Lawrenceville")
SAME = 'Dates as the sources cited give them'
HOUR = 'The day is stated; the hour is for the picture unless the notes give it'


def pos(pid, unit, d0, d1, name, desc, place, src, method, conf, pages, notes='', callout='', intent='', basis=''):
    lat, lon, cs, prec, cb, cc = place; tl = pid.startswith('TL-')
    return dict(pos_id=pid, campaign_id='ARW-TL' if tl else 'ARW-TA', unit_id=unit, start_earliest=d0, start_latest=d0, end_earliest=d1, end_latest=d1, time_basis=SAME if tl else HOUR, activity=name, place_description=desc, geometry='point',
                lat=lat, lon=lon, coord_source=cs, coord_precision_m=prec, coordinate_basis=cb, coordinate_confidence=cc, source_ids=src, position_method=method, overall_confidence=conf, notes=notes, review_status=BY, source_pages=pages,
                callout=callout, intent=intent, intent_basis=basis)


P = pos
PLAN = 'A plan, not a march. What happened stands in the callout\'s last sentence and on the next pages.'
d = lambda n: '1776-12-%02d' % n
POSITIONS = [
    P('TL-WA-01', 'TL-WA', d(8), d(14), 'Washington', 'Behind the Delaware, Pennsylvania', ('40.2115', '-74.78794', 'S279', '6000', "Morrisville, opposite Trenton (GeoNames, S279): Washington's headquarters near Trenton Falls. His brigades were spread some 25 miles along the bank", 'medium'),
      'S21; S59; S273', 'stated', 'medium', 'S21 pp. 62, 312-313; S59 pp. 28-29; S273 PDF 233', 'Headquarters moved upriver on 14 Dec.'),
    P('TL-LE-01', 'TL-LE', d(12), d(14), 'Lee', 'Vealtown, eight miles south of Morristown', ('40.71871', '-74.56932', 'S279', '2000', GN_WHY + ". Vealtown is taken as today's Bernardsville: no source read says so in words, and it lies the stated eight miles from Morristown", 'low'),
      'S276; S21', 'stated', 'medium', 'S276 PDF 618-619; S21 pp. 55-56', 'Lee slept apart from his men and was taken on the 13th; Sullivan brought them to Washington by 20 Dec (S59 p. 30).'),
    P('TL-HE-01', 'TL-HE', d(12), d(14), 'Heath', 'Tappan, New York', GN('41.02204', '-73.94736', '2000'), 'S281; S59', 'stated', 'medium', 'S281 pp. 90-91; S59 p. 34',
      "He left Peekskill on 11 Dec on Washington's orders, reached Tappan by sunset on the 12th, scouted towards Hackensack on the 13th and marched there on the 14th. Back at Peekskill on the 23rd (S281 p. 95). See TLH01."),
    P('TL-HO-01', 'TL-HO', d(12), d(14), 'Howe', 'New York', ('40.7075', '-74.0113', 'S136', '2000', 'As GLP06 of the Greene lead-up: Natural Earth (S136)', 'medium'), 'S59; S276', 'inferred', 'medium', 'S59 p. 31; S276 PDF 624',
      "A picture of the season: his army's base and headquarters. Howe himself was at Trenton to 13 or 14 Dec. See TLH02."),
    P('TL-CO-01', 'TL-CO', d(9), d(14), 'Cornwallis', 'Pennington and Trenton', GN('40.32844', '-74.79072', '800'), 'S21', 'stated', 'medium', 'S21 pp. 327-328 (Howe to Germain, 20 Dec 1776)', 'Howe: his two divisions stayed at Pennington and Trenton until the 14th.'),
    P('TL-CL-01', 'TL-CL', d(8), d(26), 'Clinton', 'Newport', ('41.4904', '-71.3134', 'S136', '2000', 'As GLP03 of the Greene lead-up: Natural Earth (S136)', 'medium'), 'S276; S59; S277', 'stated', 'high', 'S276 PDF 624; S59 p. 29; S277 p. 366 n.',
      'Landed near Middletown on 8 Dec and marched into Newport the same day. S148 p. 104 has 26 Dec: wrong.'),
    P('TL-PK-01', 'TL-PK', d(7), d(26), 'Ships', 'Off Newport', ('41.48', '-71.33', 'derived', '5000', 'As the French and British ships of the Greene lead-up: on the water off Newport', 'low'), 'S276', 'stated', 'low', 'S276 PDF 624', "Anchored in Weaver's Cove on 7 Dec; drawn on the water beside the town."),
    P('TL-LH-01', 'TL-LH', d(1), d(26), 'Ships', 'New York harbour', ('40.66', '-74.05', 'none', '6000', 'Schematic: on the water of the upper bay. The sources say only that the flagship lay at New York', 'low'), 'S276', 'stated', 'low', 'S276 PDF 625'),
    P('TL-LS-01', 'TL-LS', d(14), d(26), 'Leslie', 'Princeton', PRIN, 'S59; S21', 'stated', 'medium', 'S59 pp. 30, 32; S21 pp. 46-49', 'Marched to Springfield and back on 17 and 18 Dec (S59 pp. 35-36): pane only.'),
    P('TL-RA-01', 'TL-RA', d(14), d(26), 'Rall', 'Trenton', TR('high'), 'S59; S21', 'stated', 'high', 'S59 p. 30; S21 pp. 40, 316-317; S273 PDF 231', 'No redoubts, though Donop sent engineers to choose the ground (S21 pp. 106-107, 332).'),
    P('TL-DO-01', 'TL-DO', d(14), d(22), 'Donop', 'Bordentown', BORD, 'S59; S21; S275', 'stated', 'high', 'S59 p. 30; S21 pp. 46-49; S275 p. 31'),
    P('TL-DO-02', 'TL-DO', d(22), d(23), 'Donop', 'Black Horse', BH, 'S21; S275; S59', 'stated', 'medium', 'S21 pp. 69-70; S275 p. 38; S59 p. 36'),
    P('TL-DO-03', 'TL-DO', d(23), d(26), 'Donop', 'Mount Holly', MHOLLY, 'S21; S275; S59', 'stated', 'high', 'S21 pp. 69-70; S275 p. 38; S59 pp. 36-37, 42', "Drawn there by Griffin's 500 or so militia. Eighteen miles from Trenton (S21 p. 75, quoting Galloway)."),
    P('TL-42-01', 'TL-42', d(15), d(26), '42nd Foot', 'Black Horse', BH, 'S21; S275', 'stated', 'medium', 'S21 pp. 44-47, 319-320; S275 p. 31', 'Meant for Burlington; the row galleys kept them out.'),
    P('TL-LB-01', 'TL-LB', d(15), d(22), 'Linsing', 'Mansfield Square', ('40.1', '-74.72', 'none', '6000', 'Schematic: between Bordentown and Black Horse. No source read places Mansfield Square on the ground', 'low'), 'S275', 'stated', 'low', 'S275 p. 31', 'For the pane, not drawn.'),
    P('TL-GR-01', 'TL-GR', d(14), d(26), 'Grant', 'Brunswick', BRUNS, 'S59; S21', 'stated', 'high', 'S59 pp. 31-32; S21 pp. 334-335', 'For the pane, not drawn: outside the frame.'),
    P('TL-WA-02', 'TL-WA', d(25), d(26), 'Washington', "Behind McKonkey's Ferry", FERRY, 'S20; S21', 'stated', 'high', 'S20; S21 pp. 113-115, 217', 'The troops were to parade a mile back of the ferry on the evening of 25 Dec (orders, S21 p. 113).'),
    P('TL-EW-01', 'TL-EW', d(14), d(26), 'Ewing', 'The Pennsylvania bank opposite Trenton', ('40.2045', '-74.774', 'derived', '1000', 'The Pennsylvania bank across from the Trenton Ferry of the battle page: his camp is not placed by any source read', 'low'), 'S20; S59; S273', 'inferred', 'low', 'S20; S59 pp. 36-37; S273 PDF 234'),
    P('TL-CA-01', 'TL-CA', d(14), d(26), 'Cadwalader', 'Bristol', BRIS, 'S59; S20; S21', 'stated', 'high', 'S59 p. 37; S21 pp. 103-104, 423'),
    P('TL-WA-P1', 'TL-WA', d(25), d(26), 'Washington', 'Trenton, by five in the morning', TR('medium'), 'S20; S21', 'inferred', 'low', 'S21 pp. 113-115, 217, 342', PLAN,
      "Washington's plan: 2,400 men over the river by midnight and at Trenton by 05:00, before light. (They were three hours late.)", 'plan', 'Washington to Reed, 23 Dec 1776; general orders, 25 Dec 1776; Washington to Hancock, 27 Dec 1776'),
    P('TL-EW-P1', 'TL-EW', d(25), d(26), 'Ewing', 'The bridge over the Assunpink', ('40.21806', '-74.76413', 'derived', '30', 'As row T56 of the Trenton battle: the Queen Street bridge over the Assunpink', 'medium'), 'S20; S21', 'inferred', 'low', 'S21 pp. 113, 218', PLAN,
      "Ewing's part: cross at Trenton Ferry before day and take the bridge out of town. (Ice stopped him.)", 'plan', 'Washington to Hancock, 27 Dec 1776'),
    P('TL-CA-P1', 'TL-CA', d(25), d(26), 'Cadwalader', 'Towards Donop at Mount Holly', ('40.032', '-74.826', 'none', '12000', 'Schematic: halfway from Burlington to Mount Holly. The sources name the posts he was to threaten, not a spot', 'low'), 'S282; S283; S21; S59', 'inferred', 'low', 'S282; S283; S21 pp. 113, 218-219; S59 p. 39', PLAN,
      "Cadwalader's part: cross below and keep Donop too busy to help. (Some 600 men got over at Dunk's Ferry; their guns could not follow, and they went back.)", 'plan', 'Washington to Cadwalader, 25 Dec 1776, two letters: a diversion, if nothing more could be done; Washington to Hancock, 27 Dec 1776'),
]


def a(pid, unit, t0, t1, name, desc, place, src, method, conf, pages, notes=''): return P(pid, unit, t0, t1, name, desc, place, src, method, conf, pages, notes)


W = 'Washington'; CA = 'Cadwalader'; DO = 'Donop'; CO = 'Cornwallis'; LS = 'Leslie'; MA = 'Mawhood'
z = lambda x: ('1776-12-' + x) if int(x[:2]) > 20 else ('1777-01-' + x)
POSITIONS += [
    a('TA-WA-01', 'TA-WA', z('26 12:00'), z('26 13:00'), W, 'Trenton', TR('high'), 'S20; S59; S21', 'stated', 'medium', 'S59 pp. 49-50; S21 p. 219'),
    a('TA-WA-02', 'TA-WA', z('26 20:00'), z('27 04:00'), W, "McKonkey's Ferry", FERRY, 'S21; S59', 'stated', 'medium', 'S21 pp. 207, 219; S59 p. 50', 'Washington: back "the same evening" (S21 p. 219).'),
    a('TA-WA-03', 'TA-WA', z('27 09:00'), z('29 08:00'), W, 'Newtown', GN('40.2293', '-74.9368', '800'), 'S21; S59', 'stated', 'high', 'S21 p. 217; S59 pp. 50-53'),
    a('TA-WA-04', 'TA-WA', z('30 08:00'), z('30 12:00'), W, "McKonkey's Ferry", FERRY, 'S59; S273; S21', 'stated', 'medium', 'S59 p. 53; S273 PDF 326-327', "The army used every ferry it could; Greene's men crossed the ice at Yardley's Ferry on the 29th (S273). One symbol, one crossing. See TAH03."),
    a('TA-WA-05', 'TA-WA', z('30 18:00'), z('02 12:00'), W, 'Trenton', TR('high'), 'S59; S21', 'stated', 'high', 'S59 pp. 53-54; S21 pp. 245, 435', 'The guns and wagons were over on the 31st.'),
    a('TA-WA-06', 'TA-WA', z('02 15:00'), z('02 23:59'), W, 'South bank of the Assunpink', ('40.2155', '-74.7615', 'derived', '500', 'The rising ground south of the bridge, as the Trenton battle page draws it', 'medium'), 'S59; S21', 'stated', 'medium', 'S59 pp. 54, 58-61; S21 pp. 254, 264-268, 460-461'),
    a('TA-WA-07', 'TA-WA', z('03 08:00'), z('03 10:00'), W, 'Princeton', ('40.33', '-74.675', 'S121', '400', "Wikipedia's coordinate for the Battle of Princeton (S121), read 24 Dec 2026", 'medium'), 'S59; S21; S273', 'stated', 'high', 'S59 pp. 64-67; S21 pp. 278-290', 'The head of the column reached Stony Brook about sunrise.'),
    a('TA-WA-08', 'TA-WA', z('03 18:00'), z('04 06:00'), W, 'Somerset Court House', ('40.49987', '-74.59553', 'S121', '1000', "Wikipedia's coordinate for Millstone, New Jersey (S121), read 24 Dec 2026; the page gives Somerset Courthouse as the borough's first name", 'medium'), 'S21; S276', 'stated', 'high', 'S21 pp. 300-301; S276 PDF 676', 'The last of the army came in about 23:00 (S21).'),
    a('TA-WA-09', 'TA-WA', z('04 14:00'), z('06 08:00'), W, 'Pluckemin', ('40.64556', '-74.63917', 'S121', '1000', "Wikipedia's coordinate for Pluckemin, New Jersey (40 38 44 N, 74 38 21 W) (S121), read 24 Dec 2026", 'medium'), 'S59; S21', 'stated', 'high', 'S59 p. 70; S21 pp. 303, 442, 462', "Washington's report to Congress is dated Pluckemin, 5 Jan."),
    a('TA-WA-10', 'TA-WA', z('06 17:00'), z('07 12:00'), W, 'Morristown', GN('40.79677', '-74.48154', '1000'), 'S59; S21; S148; S276', 'stated', 'high', 'S59 p. 70; S21 pp. 303, 442; S148 p. 104; S276 PDF 680', 'Just before sunset (Rodney, S21 p. 442).'),
    a('TA-CA-01', 'TA-CA', z('26 12:00'), z('27 10:00'), CA, 'Bristol', BRIS, 'S21; S59', 'stated', 'high', 'S21 p. 423; S59 p. 51'),
    a('TA-CA-02', 'TA-CA', z('27 20:00'), z('28 08:00'), CA, 'Burlington', GN('40.07122', '-74.86489', '1000'), 'S59; S21', 'stated', 'high', 'S59 pp. 51-52; S21 pp. 239-241', 'In the town by 20:00 (S59), about 21:00 (S21).'),
    a('TA-CA-03', 'TA-CA', z('28 14:00'), z('29 14:00'), CA, 'Bordentown', BORD, 'S21', 'stated', 'medium', 'S21 pp. 242, 429', '28 or 29 Dec: see TAH04.'),
    a('TA-CA-04', 'TA-CA', z('29 17:00'), z('01 22:00'), CA, 'Crosswicks', XW, 'S21; S59; S278', 'stated', 'high', 'S21 p. 253; S59 p. 54; S278'),
    a('TA-CA-05', 'TA-CA', z('02 11:00'), z('02 23:59'), CA, 'With Washington behind the Assunpink', ('40.2135', '-74.758', 'derived', '800', "South of the Assunpink beside Washington's line; his place in the line is not drawn", 'low'), 'S21; S59', 'stated', 'medium', 'S21 pp. 254, 460; S59 p. 56', 'Ordered in on 1 Jan; the whole force was in by 11:00 on the 2nd (S21 p. 254). From here he marches with Washington.'),
    a('TA-DO-01', 'TA-DO', z('26 12:00'), z('26 16:00'), DO, 'Mount Holly', MHOLLY, 'S275; S21; S59', 'stated', 'high', 'S275 pp. 42-43; S21 pp. 234-235; S59 p. 52'),
    a('TA-DO-02', 'TA-DO', z('27 02:00'), z('27 14:00'), DO, 'Crosswicks', XW, 'S275; S21', 'stated', 'medium', 'S275 p. 43; S21 pp. 235-238'),
    a('TA-DO-03', 'TA-DO', z('27 20:00'), z('28 08:00'), DO, 'Allentown', GN('40.17789', '-74.58349', '800'), 'S21; S275', 'stated', 'medium', 'S21 p. 238'),
    a('TA-DO-04', 'TA-DO', z('28 14:00'), z('02 05:00'), DO, 'Princeton', PRIN, 'S21; S275', 'stated', 'medium', 'S21 pp. 238, 426; S275 p. 44', 'See TAH02. Marches with Cornwallis on 2 Jan.'),
    a('TA-CO-01', 'TA-CO', z('01 08:00'), z('01 12:00'), CO, 'Brunswick', BRUNS, 'S21; S59', 'inferred', 'low', 'S21 pp. 248, 293; S59 pp. 54-55', "Drawn from Brunswick, where Grant's troops set out on 1 Jan. Cornwallis himself rode from New York and reached Princeton that night."),
    a('TA-CO-02', 'TA-CO', z('01 20:00'), z('02 05:00'), CO, 'Princeton', PRIN, 'S21; S59', 'stated', 'high', 'S21 pp. 248, 293; S59 p. 55'),
    a('TA-CO-03', 'TA-CO', z('02 10:00'), z('02 11:00'), CO, 'Maidenhead', MAID, 'S59; S21', 'stated', 'medium', 'S59 pp. 55-57; S21 pp. 257-260', "Number 4 stands here. Hand's riflemen held the road below it into the afternoon."),
    a('TA-CO-04', 'TA-CO', z('02 16:00'), z('03 07:00'), CO, 'Trenton', TR('high'), 'S59; S21', 'stated', 'high', 'S59 pp. 58-62; S21 pp. 264-270, 461', 'The head of the column came in about four (Washington, S21 p. 461).'),
    a('TA-CO-05', 'TA-CO', z('03 11:00'), z('03 15:00'), CO, 'Princeton', PRIN, 'S59; S21', 'stated', 'medium', 'S59 p. 69; S21 p. 296 (Howe to Germain, 5 Jan 1777)'),
    a('TA-CO-06', 'TA-CO', z('04 06:00'), z('07 12:00'), CO, 'Brunswick', BRUNS, 'S59; S21; S276', 'stated', 'medium', 'S59 p. 70; S21 pp. 296, 303, 462; S276 PDF 679', '4 Jan: before day or late in the day, TAH07.'),
    a('TA-LS-01', 'TA-LS', z('26 12:00'), z('02 05:00'), LS, 'Princeton', PRIN, 'S59; S21', 'stated', 'medium', 'S59 pp. 30, 54-55'),
    a('TA-LS-02', 'TA-LS', z('02 09:00'), z('03 08:00'), LS, 'Maidenhead', MAID, 'S59; S21', 'stated', 'high', 'S59 pp. 55, 62; S21 pp. 271, 294'),
    a('TA-LS-03', 'TA-LS', z('03 11:00'), z('03 15:00'), LS, 'Princeton', PRIN, 'S21', 'inferred', 'low', 'S21 p. 296', 'He turned back towards the firing; where he halted is not stated.'),
    a('TA-MA-01', 'TA-MA', z('02 05:00'), z('03 05:00'), MA, 'Princeton', PRIN, 'S59; S21', 'stated', 'high', 'S59 p. 56; S21 pp. 280, 294'),
    a('TA-MA-02', 'TA-MA', z('03 08:00'), z('03 09:30'), MA, 'The field south of Princeton', ('40.3325', '-74.679', 'derived', '500', 'Beside the battlefield point (S121), on the Trenton side: he had passed Stony Brook when he turned to fight', 'low'), 'S59; S21', 'stated', 'medium', 'S59 pp. 64-67; S21 pp. 280-285'),
    a('TA-MA-03', 'TA-MA', z('03 14:00'), z('03 18:00'), MA, 'Maidenhead', MAID, 'S59; S21', 'stated', 'medium', 'S21 pp. 294-295; S59 p. 67', 'Howe: he pushed on with the 17th and joined Leslie. The 55th and 40th went back to Brunswick.'),
]
# a plan's arrow takes its bends from its own position row, not from the Routes row (Prompt 4 part 1, note 1): the middle points of the approved route
VIA = {'TL-WA-P1': '40.2908, -74.84043; 40.26605, -74.81902; 40.24251, -74.8073', 'TL-EW-P1': '40.2089, -74.7658', 'TL-CA-P1': '40.07122, -74.86489'}
for r in POSITIONS:
    if r['pos_id'] in VIA: r['via'] = VIA[r['pos_id']]

# ---- tracks: page, track, rows, label, echelon
TRACKS = [(TLP, i, u, r, l, e) for i, u, r, l, e in (
    ('TL-WA', 'TL-WA', 'TL-WA-01', 'Washington', 'army'), ('TL-LE', 'TL-LE', 'TL-LE-01', 'Lee', 'division'), ('TL-HE', 'TL-HE', 'TL-HE-01', 'Heath', 'division'), ('TL-HO', 'TL-HO', 'TL-HO-01', 'Howe', 'army'),
    ('TL-CO', 'TL-CO', 'TL-CO-01', 'Cornwallis', 'corps'), ('TL-CL', 'TL-CL', 'TL-CL-01', 'Clinton', 'corps'), ('TL-PK', 'TL-PK', 'TL-PK-01', 'British ships', 'squadron'), ('TL-LH', 'TL-LH', 'TL-LH-01', 'British ships', 'squadron'),
    ('TL-WA2', 'TL-WA', 'TL-WA-02; TL-WA-P1', 'Washington', 'army'), ('TL-EW', 'TL-EW', 'TL-EW-01; TL-EW-P1', 'Ewing', 'detachment'), ('TL-CA', 'TL-CA', 'TL-CA-01; TL-CA-P1', 'Cadwalader', 'detachment'), ('TL-LS', 'TL-LS', 'TL-LS-01', 'Leslie', 'brigade'),
    ('TL-RA', 'TL-RA', 'TL-RA-01', 'Rall', 'brigade'), ('TL-DO', 'TL-DO', 'TL-DO-01; TL-DO-02; TL-DO-03', 'Donop', 'brigade'), ('TL-42', 'TL-42', 'TL-42-01', '42nd Foot', 'battalion'),
    # no view shows these two (the pane only): the track keeps them off the other pages, which carry every unit that no page draws
    ('TL-LB', 'TL-LB', 'TL-LB-01', 'Linsing', 'battalion'), ('TL-GR', 'TL-GR', 'TL-GR-01', 'Grant', 'brigade'))]
TRACKS += [(TAP, i, i, '; '.join('%s-%02d' % (i, n) for n in range(1, last + 1)), l, e) for i, last, l, e in (
    ('TA-WA', 10, 'Washington', 'army'), ('TA-CA', 5, 'Cadwalader', 'detachment'), ('TA-DO', 4, 'Donop', 'brigade'), ('TA-CO', 6, 'Cornwallis', 'corps'), ('TA-LS', 3, 'Leslie', 'brigade'), ('TA-MA', 3, 'Mawhood', 'brigade'))]

# ---- routes: from, to, kind, waypoints, sources, confidence, notes
NJ3 = "Straight between named places until the New Jersey map of Prompt 3 gives the road: inferred, low."
POST = "The post road (S59 p. 19). " + NJ3
ROUTES = [
    ('TL-DO-01', 'TL-DO-02', 'march', '40.14622, -74.71183; 40.0725, -74.72083', 'S21; S275', 'low', NJ3),
    ('TL-DO-02', 'TL-DO-03', 'march', '40.0725, -74.72083; 39.99289, -74.78766', 'S21; S275', 'low', NJ3),
    ('TL-WA-02', 'TL-WA-P1', 'march', '40.2975, -74.87639; 40.2908, -74.84043; 40.26605, -74.81902; 40.24251, -74.8073; 40.2203, -74.765', 'S21; S59', 'medium', "The way ordered on 25 Dec: over the ferry, by Bear Tavern to Birmingham, then the two roads. One arrow, by the River road. Prompt 3's map and trenton-1776 carry both roads."),
    ('TL-EW-01', 'TL-EW-P1', 'march', '40.2045, -74.774; 40.2089, -74.7658; 40.21806, -74.76413', 'S20; S21', 'low', 'Over Trenton Ferry and up the road to the bridge'),
    ('TL-CA-01', 'TL-CA-P1', 'march', '40.10067, -74.85183; 40.07122, -74.86489; 40.032, -74.826', 'S21; S59', 'low', 'Over the river just above Bristol, where he first meant to cross (S21 p. 423), by Burlington'),
    ('TA-WA-01', 'TA-WA-02', 'march', '40.2203, -74.765; 40.24251, -74.8073; 40.26605, -74.81902; 40.2908, -74.84043; 40.29672, -74.86753; 40.2975, -74.87639', 'S59; S21', 'low', 'Back by the River road and Bear Tavern to the ferry: the road is the one they came by; no source read names it for the return'),
    ('TA-WA-02', 'TA-WA-03', 'march', '40.2975, -74.87639; 40.2293, -74.9368', 'S21; S59', 'low', NJ3),
    ('TA-WA-03', 'TA-WA-04', 'march', '40.2293, -74.9368; 40.2975, -74.87639', 'S59; S273', 'low', NJ3),
    ('TA-WA-04', 'TA-WA-05', 'march', '40.2975, -74.87639; 40.29672, -74.86753; 40.2908, -74.84043; 40.26605, -74.81902; 40.24251, -74.8073; 40.2203, -74.765', 'S59; S273', 'low', 'By Bear Tavern and the River road, as on 26 Dec: inferred'),
    ('TA-WA-05', 'TA-WA-06', 'march', '40.2203, -74.765; 40.21806, -74.76413; 40.2155, -74.7615', 'S59; S21', 'medium', 'Over the Queen Street bridge'),
    ('TA-WA-06', 'TA-WA-07', 'march', '40.2155, -74.7615; 40.21273, -74.75858; 40.21575, -74.74857; 40.228, -74.71865; 40.23042, -74.70877; 40.2345, -74.70473; 40.25215, -74.68287; 40.26382, -74.6758; 40.26847, -74.67223; 40.3083, -74.67983; 40.32217, -74.68093; 40.32765, -74.67415',
     'S21; S59; S273; S280', 'medium', "The back road: Sandtown road (now Hamilton Avenue), round Sandtown, over Miry Run, the Quaker Bridge road and Quaker Road to Stony Brook (S21 pp. 275-278; S59 pp. 62-64; S273 PDF 383-389). Points: ten of the twelve markers the Sons of the Revolution put along the way in 1914 (S280); no. 9 is left out, as it has been moved. The road was partly new-cut and no map read shows it"),
    ('TA-WA-07', 'TA-WA-08', 'march', '40.33, -74.675; 40.3487, -74.6593; 40.37538, -74.61349; 40.49987, -74.59553', 'S21; S273', 'low', 'By Princeton and the post road to Kingston, then left along the Millstone River by Rocky Hill (S21 pp. 296, 300-301). ' + NJ3),
    ('TA-WA-08', 'TA-WA-09', 'march', '40.49987, -74.59553; 40.64556, -74.63917', 'S21; S59', 'low', NJ3),
    ('TA-WA-09', 'TA-WA-10', 'march', '40.64556, -74.63917; 40.7062, -74.5493; 40.79677, -74.48154', 'S21; S59', 'low', 'By Basking Ridge: inferred. ' + NJ3),
    ('TA-CA-01', 'TA-CA-02', 'march', '40.10067, -74.85183; 40.07122, -74.86489', 'S21; S59', 'low', "Over the river about a mile above Bristol, at Minnick's Ferry (S21 p. 239), whose place is not sourced"),
    ('TA-CA-02', 'TA-CA-03', 'march', '40.07122, -74.86489; 40.14622, -74.71183', 'S21', 'low', NJ3),
    ('TA-CA-03', 'TA-CA-04', 'march', '40.14622, -74.71183; 40.1543, -74.6513', 'S21', 'low', NJ3),
    ('TA-CA-04', 'TA-CA-05', 'march', '40.1543, -74.6513; 40.2135, -74.758', 'S21; S59', 'low', NJ3),
    ('TA-DO-01', 'TA-DO-02', 'retreat', '39.99289, -74.78766; 40.0725, -74.72083; 40.1543, -74.6513', 'S275; S21', 'low', 'By Black Horse. ' + NJ3),
    ('TA-DO-02', 'TA-DO-03', 'retreat', '40.1543, -74.6513; 40.17789, -74.58349', 'S21; S275', 'low', NJ3),
    ('TA-DO-03', 'TA-DO-04', 'retreat', '40.17789, -74.58349; 40.3487, -74.6593', 'S21; S275', 'low', NJ3),
    ('TA-CO-01', 'TA-CO-02', 'march', '40.48622, -74.45182; 40.37538, -74.61349; 40.3487, -74.6593', 'S59; S21', 'medium', POST),
    ('TA-CO-02', 'TA-CO-03', 'march', '40.3487, -74.6593; 40.29733, -74.7296', 'S59; S21', 'medium', POST),
    ('TA-CO-03', 'TA-CO-04', 'march', '40.29733, -74.7296; 40.25368, -74.7421; 40.2203, -74.765', 'S59; S21', 'medium', POST),
    ('TA-CO-04', 'TA-CO-05', 'march', '40.2203, -74.765; 40.29733, -74.7296; 40.3487, -74.6593', 'S59; S21', 'medium', POST),
    ('TA-CO-05', 'TA-CO-06', 'march', '40.3487, -74.6593; 40.37538, -74.61349; 40.48622, -74.45182', 'S59; S21', 'medium', POST),
    ('TA-LS-01', 'TA-LS-02', 'march', '40.3487, -74.6593; 40.29733, -74.7296', 'S59', 'medium', POST),
    ('TA-LS-02', 'TA-LS-03', 'march', '40.29733, -74.7296; 40.3487, -74.6593', 'S21', 'low', POST),
    ('TA-MA-01', 'TA-MA-02', 'march', '40.3487, -74.6593; 40.3325, -74.679', 'S59; S21', 'low', 'Out by the post road towards Maidenhead'),
    ('TA-MA-02', 'TA-MA-03', 'retreat', '40.3325, -74.679; 40.29733, -74.7296', 'S59; S21', 'low', 'By the post road'),
]

# ---- clashes
CL = lambda **k: dict(k, review_status=BY)
CLASHES = [
    CL(clash_id='TLC01', playback_id=TLP, event_id='TLE01', kind='fight', won_by='CR', result_method='stated', result='The garrison surrenders', place='Fort Washington', lat='40.85278', lon='-73.93806', coord_source='S121', coord_precision_m='300',
       coordinate_basis="Wikipedia's coordinate for Fort Washington, Manhattan (S121), read 24 Dec 2026", coordinate_confidence='high', overall_confidence='high', source_ids='S148; S276; S59', notes='S148 p. 103; S276 PDF 567', captured='More than 2,800 men (S148); 2,830 (S276)', captured_by='CR'),
    CL(clash_id='TLC02', playback_id=TLP, event_id='TLE05', kind='capture', won_by='CR', result_method='stated', result='General Lee taken with no fight to speak of', place='Basking Ridge', lat='40.7062', lon='-74.5493', coord_source='S121', coord_precision_m='1500',
       coordinate_basis="Wikipedia's coordinate for Basking Ridge, New Jersey (S121), read 24 Dec 2026; White's Tavern stood in or near the village", coordinate_confidence='medium', overall_confidence='medium', source_ids='S59; S21; S276',
       notes='S59 p. 30; S21 pp. 55-56. The hour: about ten (S276) or eleven (S21).', captured='Maj. Gen. Charles Lee', captured_by='CR'),
    CL(clash_id='TLC03', playback_id=TLP, event_id='TLE06', kind='fight', won_by='US', result_method='stated', result='(the next page)', place='Trenton', lat='40.2203', lon='-74.765', coord_source='derived', coord_precision_m='300',
       coordinate_basis='The origin point of the Trenton battle page: the middle of the town of 1776', coordinate_confidence='high', overall_confidence='high', source_ids='S20', notes='The battle ahead at the end of View 2', ahead='yes'),
    CL(clash_id='TAC00', playback_id=TAP, event_id='TAE00', kind='fight', won_by='US', result_method='stated', result="Rall's brigade taken", place='Trenton, 26 Dec', lat='40.2203', lon='-74.765', coord_source='derived', coord_precision_m='300',
       coordinate_basis='The origin point of the Trenton battle page: the middle of the town of 1776', coordinate_confidence='high', overall_confidence='high', source_ids='S20; S59', notes='The battle of the page before. It shares its place with Second Trenton: draw it only until number 5.', captured='About 900 men', captured_by='US'),
    CL(clash_id='TAC01', playback_id=TAP, event_id='TAE05', kind='fight', won_by='US', result_method='stated', result='The British do not get over the creek', place='Second Trenton', lat='40.21806', lon='-74.76413', coord_source='derived', coord_precision_m='30',
       coordinate_basis='As row T56 of the Trenton battle: the Queen Street bridge over the Assunpink', coordinate_confidence='high', overall_confidence='medium', source_ids='S59; S21; S273', notes='S59 pp. 60-61; S21 pp. 264-268; S273 PDF 363-371',
       disputed='yes', other_won_by='US', other_reading='How hard the bridge was tried: Washington wrote only that the enemy halted on finding the fords guarded (S21 p. 461)', other_source_ids='S21', hypothesis_id='TAH01'),
    CL(clash_id='TAC02', playback_id=TAP, event_id='TAE07', kind='fight', won_by='US', result_method='stated', result="Mawhood's brigade beaten; the town taken", place='Princeton', lat='40.33', lon='-74.675', coord_source='S121', coord_precision_m='400',
       coordinate_basis="Wikipedia's coordinate for the Battle of Princeton (S121), read 24 Dec 2026", coordinate_confidence='medium', overall_confidence='high', source_ids='S59; S21; S273; S148', notes='S59 pp. 64-69. British losses run from about 275 (S148) to 450 (S273): TAH06',
       captured='Two brass 6-pounders, and 194 men in Nassau Hall (S21 p. 290)', captured_by='US', disputed='yes', other_won_by='US', other_reading='British losses: about 275 (S148 p. 104), 400 (S59 p. 69), 450 (S273, appendix), 500 (Washington, S21 p. 462)', other_source_ids='S148; S59; S273; S21', hypothesis_id='TAH06'),
]

# ---- places that change hands, and who held them
def cp(cid, page, name, kind, place, src, notes=''):
    lat, lon, cs, prec, cb, cc = place
    return dict(cplace_id=cid, playback_id=page, name=name, kind=kind, lat=lat, lon=lon, coord_source=cs, coord_precision_m=prec, coordinate_basis=cb, coordinate_confidence=cc, source_ids=src, notes=notes)


def NE(lat, lon, prec, why): return (lat, lon, 'S136', prec, why, 'medium')


GLN = 'As %s of the Greene lead-up: Natural Earth (S136)'
KING = GN('40.37538', '-74.61349', '800'); PLUCK = ('40.64556', '-74.63917', 'S121', '1000', "Wikipedia's coordinate for Pluckemin, New Jersey (40 38 44 N, 74 38 21 W) (S121), read 24 Dec 2026", 'medium')
SOM = ('40.49987', '-74.59553', 'S121', '1000', "Wikipedia's coordinate for Millstone, New Jersey (S121), read 24 Dec 2026; the page gives Somerset Courthouse as the borough's first name", 'medium')
BURL = GN('40.07122', '-74.86489', '1000'); NEWT = GN('40.2293', '-74.9368', '800'); MORR = GN('40.79677', '-74.48154', '1000')
PLACES = [
    cp('TLP01', TLP, 'New York', 'city', NE('40.7075', '-74.0113', '2000', GLN % 'GLP06'), 'S148'),
    cp('TLP02', TLP, 'Newport', 'town', NE('41.4904', '-71.3134', '2000', GLN % 'GLP03'), 'S276; S59'),
    cp('TLP03', TLP, 'Philadelphia', 'city', NE('39.9459', '-75.1798', '2000', GLN % 'GLP07'), 'S59'),
    cp('TLP04', TLP, 'Boston', 'city', NE('42.3319', '-71.072', '3000', GLN % 'GLP01'), 'S148'),
    cp('TLP05', TLP, 'Baltimore', 'city', NE('39.2815', '-76.6146', '2000', 'As the Greene lead-up: Natural Earth (S136)'), 'S148'),
    cp('TLP06', TLP, 'Trenton', 'town', TR('high'), 'S59; S21'), cp('TLP07', TLP, 'Princeton', 'town', PRIN, 'S59; S21'), cp('TLP08', TLP, 'Brunswick', 'town', BRUNS, 'S59'),
    cp('TLP09', TLP, 'Bordentown', 'town', BORD, 'S21; S59'), cp('TLP10', TLP, 'Mount Holly', 'town', MHOLLY, 'S59; S275'),
    cp('TLP11', TLP, 'Burlington', 'town', BURL, 'S21', 'Meant to be a post, never held: the Pennsylvania row galleys commanded it (S21 pp. 44-47, 319-320). A plain dot, no flag.'),
    cp('TLP12', TLP, 'Bristol', 'town', BRIS, 'S59'), cp('TLP13', TLP, 'Newtown', 'town', NEWT, 'S21'), cp('TLP14', TLP, "McKonkey's Ferry", 'settlement', FERRY, 'S20; S21'),
    cp('TLP15', TLP, 'Trenton Ferry', 'settlement', ('40.2089', '-74.7658', 'derived', '300', 'As the Trenton battle page places it (the New Jersey landing)', 'medium'), 'S20; S21'),
    cp('TLP16', TLP, 'Black Horse', 'village', BH, 'S21; S275', 'A plain dot with the 42nd beside it.'),
    cp('TLP17', TLP, 'Tappan', 'village', GN('41.02204', '-73.94736', '2000'), 'S281', 'Heath on 12 to 14 Dec.'),
    cp('TLP18', TLP, 'Maidenhead', 'village', MAID, 'S21'),
    cp('TAP01', TAP, 'Trenton', 'town', TR('high'), 'S59; S21'), cp('TAP02', TAP, 'Princeton', 'town', PRIN, 'S59; S21'), cp('TAP03', TAP, 'Bordentown', 'town', BORD, 'S59; S21'), cp('TAP04', TAP, 'Burlington', 'town', BURL, 'S59; S21'),
    cp('TAP05', TAP, 'Brunswick', 'town', BRUNS, 'S59; S21'), cp('TAP06', TAP, 'Perth Amboy', 'town', GN('40.50677', '-74.26542', '1500'), 'S59; S21'), cp('TAP07', TAP, 'Morristown', 'town', MORR, 'S59; S21'), cp('TAP08', TAP, 'Newtown', 'town', NEWT, 'S59; S21'),
    cp('TAP09', TAP, 'Bristol', 'town', BRIS, 'S59; S21'), cp('TAP10', TAP, 'Maidenhead', 'village', MAID, 'S59; S21'), cp('TAP11', TAP, 'Kingston', 'village', KING, 'S59; S21'), cp('TAP12', TAP, 'Somerset Court House', 'village', SOM, 'S59; S21'),
    cp('TAP13', TAP, 'Pluckemin', 'village', PLUCK, 'S59; S21'), cp('TAP14', TAP, 'Crosswicks', 'village', XW, 'S59; S21'), cp('TAP15', TAP, 'Allentown', 'village', GN('40.17789', '-74.58349', '800'), 'S59; S21'), cp('TAP16', TAP, 'Mount Holly', 'town', MHOLLY, 'S59; S21'),
]
CONTROL = [  # id, place, from, held by, basis, method, confidence, sources, notes
    ('TLF01', 'TLP01', '1776-09-15', 'CR', 'The British took the city on 15 Sep 1776', 'stated', 'high', 'S148', 'S148 p. 101'),
    ('TLF02', 'TLP02', '1776-12-08', 'CR', 'Clinton entered the town on 8 Dec 1776', 'stated', 'high', 'S276; S59', 'S276 PDF 624; S59 p. 29; TLH03'),
    ('TLF03', 'TLP03', '1776-09-01', 'US', "American throughout; the date is the page's first day", 'stated', 'medium', 'S59', 'S59 pp. 29-30'),
    ('TLF04', 'TLP04', '1776-03-17', 'US', 'The British evacuated Boston on 17 Mar 1776', 'stated', 'high', 'S148', 'S148 p. 98; as GLF01'),
    ('TLF05', 'TLP05', '1776-09-01', 'US', 'American throughout; Congress met there from 20 Dec', 'stated', 'medium', 'S148', 'S148 p. 104'),
    ('TLF06', 'TLP06', '1776-12-08', 'CR', 'The British entered on 8 Dec 1776', 'stated', 'high', 'S59; S21', 'S59 p. 29; S21 p. 327'),
    ('TLF07', 'TLP07', '1776-12-07', 'CR', 'The British reached Princeton on 7 Dec 1776', 'stated', 'high', 'S59; S21', 'S59 p. 29; S21 p. 327'),
    ('TLF08', 'TLP08', '1776-12-01', 'CR', 'Washington left it on 1 Dec as Cornwallis came up', 'stated', 'medium', 'S59', 'S59 pp. 28-29'),
    ('TLF09', 'TLP09', '1776-12-14', 'CR', "Donop's Hessians, by the orders of 13 and 14 Dec", 'stated', 'medium', 'S21; S59', 'S21 pp. 316-317; S59 p. 30'),
    ('TLF10', 'TLP10', '1776-12-23', 'CR', "Donop drove Griffin's militia out on 23 Dec", 'stated', 'medium', 'S59; S275', 'S59 p. 36; S275 p. 38'),
    ('TLF11', 'TLP12', '1776-09-01', 'US', "American throughout; Cadwalader's post", 'stated', 'medium', 'S59', 'S59 p. 37'),
    ('TLF12', 'TLP13', '1776-09-01', 'US', 'American throughout', 'stated', 'medium', 'S21', "S21 p. 217: Washington's letter of 27 Dec is dated there"),
    ('TAF01', 'TAP01', '1776-12-26 12:00', 'US', 'Taken that morning; left empty from the evening until 29 and 30 Dec', 'stated', 'high', 'S20; S59', 'S59 pp. 49-53'),
    ('TAF02', 'TAP01', '1777-01-02 16:00', 'CR', "Cornwallis's men took the town north of the creek at dusk", 'stated', 'high', 'S59; S21', 'S59 p. 58; S21 p. 264'),
    ('TAF03', 'TAP01', '1777-01-04 00:00', 'US', 'The British did not come back: they kept only Brunswick and Amboy', 'inferred', 'medium', 'S59; S148', 'S59 p. 70'),
    ('TAF04', 'TAP02', '1776-12-26 12:00', 'CR', "Leslie's post", 'stated', 'high', 'S59', 'S59 p. 30'),
    ('TAF05', 'TAP02', '1777-01-03 09:30', 'US', 'Taken after the battle; Washington moved on by noon and Cornwallis passed through', 'inferred', 'medium', 'S59; S21', 'S59 pp. 67-70'),
    ('TAF06', 'TAP03', '1776-12-26 12:00', 'CR', "Donop's post", 'stated', 'medium', 'S59', 'S59 p. 30'),
    ('TAF07', 'TAP03', '1776-12-28 14:00', 'US', 'Left by the Hessians on 27 Dec; Cadwalader came in', 'stated', 'medium', 'S21; S59', 'S21 pp. 242, 429; TAH04'),
    ('TAF08', 'TAP04', '1776-12-27 20:00', 'US', 'Cadwalader came in on the evening of 27 Dec', 'stated', 'high', 'S59', 'S59 p. 52'),
    ('TAF09', 'TAP05', '1776-12-26 12:00', 'CR', 'Held throughout', 'stated', 'high', 'S59; S148', 'S59 p. 70; S148 p. 104'),
    ('TAF10', 'TAP06', '1776-12-26 12:00', 'CR', 'Held throughout', 'stated', 'high', 'S59; S148', 'S59 pp. 31, 70; S148 p. 104'),
    ('TAF11', 'TAP07', '1776-12-26 12:00', 'US', 'American militia held it all winter', 'stated', 'high', 'S59', 'S59 pp. 35, 52'),
    ('TAF12', 'TAP08', '1776-12-26 12:00', 'US', 'American throughout', 'stated', 'high', 'S21', 'S21 p. 217'),
    ('TAF13', 'TAP09', '1776-12-26 12:00', 'US', 'American throughout', 'stated', 'high', 'S59', 'S59 p. 37'),
]


def ev(eid, t0, t1, name, summary, src, notes, pids='', at=''):
    return dict(event_id=eid, campaign_id='ARW-TL' if eid.startswith('TL') else 'ARW-TA', time_earliest=t0, time_latest=t1, name=name, summary=summary, source_ids=src, timeline='name', notes=notes, pos_ids=pids, playback_at=at)


EVENTS = [
    ev('TLE01', '1776-11-16', '1776-11-16', 'Fort Washington falls', 'The British storm the last American post on Manhattan. More than 2,800 Continentals surrender.', 'S148; S276; S59', 'S148 p. 103; S276 PDF 567 (2,830 taken); S59 pp. 24-25. S148 p. 47 has 3,000.'),
    ev('TLE02', '1776-11-21', '1776-12-07', 'Retreat across New Jersey', 'Washington falls back by Newark, Brunswick and Princeton to Trenton, and crosses to Pennsylvania with every boat he can find.', 'S148; S59; S21', 'S148 p. 103; S59 pp. 26-29; S21 p. 310 (order for the boats, 1 Dec)', 'TL-WA-01'),
    ev('TLE03', '1776-12-08', '1776-12-08', 'The British take Newport', "Clinton's 7,000 men land from Parker's ships and enter the town without a battle.", 'S276; S59; S273; S277', 'S276 PDF 624; S59 p. 29; S273 PDF 176', 'TL-CL-01; TL-PK-01'),
    ev('TLE04', '1776-12-12', '1776-12-12', 'Congress leaves Philadelphia', 'Congress adjourns to Baltimore, where it meets on 20 Dec.', 'S59; S276; S277; S148', 'S59 pp. 29-30; S276 PDF 616; S277 p. 374 n. 2; S148 p. 104'),
    ev('TLE05', '1776-12-13', '1776-12-13', 'General Lee captured', 'British dragoons take Charles Lee, second only to Washington, at a tavern near Basking Ridge.', 'S59; S21; S276; S148', 'S59 p. 30; S21 pp. 55-56; S276 PDF 619-621; S148 p. 104', 'TL-LE-01'),
    ev('TLE06', '1776-12-26', '1776-12-26', 'Trenton', 'The battle ahead: the next page.', 'S20', ''),
    ev('TAE01', '1776-12-26 12:00', '1776-12-27 04:00', 'Back to Pennsylvania', 'Washington takes his prisoners and the captured guns back over the river.', 'S20; S59; S21', 'S59 pp. 49-50 (896 prisoners); S21 p. 218 (23 officers and 886 men), p. 428 (919)', 'TA-WA-01; TA-WA-02', '1776-12-26 20:00'),
    ev('TAE02', '1776-12-27 10:00', '1776-12-27 21:00', 'Cadwalader crosses', 'Cadwalader gets 1,800 men and their guns into New Jersey and finds the Hessian posts below Trenton abandoned.', 'S59; S21', 'S59 pp. 51-52; S21 pp. 239-241', 'TA-CA-02', '1776-12-27 20:00'),
    ev('TAE03', '1776-12-29 08:00', '1776-12-31 18:00', 'Washington returns', 'The army crosses again, by several ferries and over the ice. Most of the men whose time was up stay for a bounty of ten dollars.', 'S59; S273; S21', 'S59 pp. 53-54; S21 p. 435', 'TA-WA-05', '1776-12-30 18:00'),
    ev('TAE04', '1777-01-02 05:00', '1777-01-02 16:00', 'Cornwallis marches on Trenton', 'Riflemen and guns under Colonel Hand fight a day-long delaying action on the road from Princeton.', 'S59; S21; S273', 'S59 pp. 55-58; S21 pp. 257-262', 'TA-CO-03', '1777-01-02 10:00'),
    ev('TAE05', '1777-01-02 16:00', '1777-01-02 18:00', 'Second Battle of Trenton', 'The British and Hessians try the bridge and a ford over the Assunpink until dark, and fail.', 'S59; S21; S273', 'S59 pp. 60-61; S21 pp. 264-268. Washington himself wrote only that they halted (S21 p. 461): TAH01', 'TA-WA-06; TA-CO-04', '1777-01-02 17:00'),
    ev('TAE06', '1777-01-02 23:30', '1777-01-03 07:30', 'The night march', 'Washington leaves his fires burning and slips round the British flank by back roads.', 'S59; S21; S273', 'S59 pp. 61-64; S21 pp. 273-278, 461', 'TA-WA-06; TA-WA-07', '1777-01-03 01:00'),
    ev('TAE07', '1777-01-03 08:00', '1777-01-03 10:00', 'Battle of Princeton', "Mawhood breaks Mercer's brigade; Washington rallies the militia, brings up more men and drives the British off.", 'S59; S21; S273; S148', 'S59 pp. 64-69; S21 pp. 280-291; S148 p. 104', 'TA-WA-07; TA-MA-02', '1777-01-03 08:30'),
    ev('TAE08', '1777-01-06 08:00', '1777-01-06 17:00', 'Winter quarters at Morristown', 'The army goes into quarters in the hills. The British draw in to Brunswick and Amboy.', 'S59; S21; S148', 'S59 p. 70; S21 pp. 303-304; S148 p. 104', 'TA-WA-10', '1777-01-06 17:00'),
    ev('TAE00', '1776-12-26 08:00', '1776-12-26 10:30', 'First Battle of Trenton', 'The battle of the page before.', 'S20; S59', '', '', '1776-12-26 12:00'),
]


def vl(page, view, order, kind, text, src, notes, number='', tie='', at=''):
    return {'playback_id': page, 'view': view, 'order': order, 'number': number, 'kind': kind, 'text': text, 'tie': tie, 'at': at, 'source_ids': src, 'how written': OK, 'notes': notes}


RET = ('Morgan, 25 Dec 2026: "Washington crosses the Delaware and retreats across New Jersey, 21 Nov to 7 Dec." Turned round here, because the retreat came first and the crossing ended it. Morgan, 25 Dec 2026, 08:37 PT: "Agreed".')
LINES = [
    vl(TLP, 1, 1, 'plain', 'The British have taken New York and most of New Jersey.', 'S148; S59', 'Pages: S148 p. 103; S59 pp. 24-30', at='1776-12-13'),
    vl(TLP, 1, 2, 'line', '**Fort Washington falls**, 16 Nov. The British capture over 2,800 men.', 'S148; S276', 'Pages: S148 p. 103; S276 PDF 567', 1, 'TLC01'),
    dict(vl(TLP, 1, 3, 'line', '**Washington retreats** across New Jersey and crosses the Delaware, 21 Nov to 7 Dec.', 'S148; S59; S21', 'Pages: S148 p. 103; S59 pp. 26-29; S21 p. 310', 2, 'TL-WA-01'), **{'how written': RET}),
    vl(TLP, 1, 4, 'line', '**Clinton takes Newport**, 8 Dec.', 'S276; S59', 'Pages: S276 PDF 624; S59 p. 29', 3, 'TL-CL-01'),
    vl(TLP, 1, 5, 'line', '**Congress leaves Philadelphia**, 12 Dec.', 'S59; S276', 'Pages: S59 pp. 29-30; S276 PDF 616', 4, 'place:TLP03', '1776-12-12'),
    vl(TLP, 1, 6, 'line', '**Gen. Charles Lee is captured**, 13 Dec.', 'S59; S21', 'Pages: S59 p. 30; S21 pp. 55-56', 5, 'TLC02'),
    vl(TLP, 2, 1, 'heading', 'The British plan: stop for the winter', '', ''),
    vl(TLP, 2, 2, 'line', '**Howe** strings winter posts across New Jersey. Leslie holds Princeton.', 'S21; S59', 'Pages: S21 pp. 48, 327-328; S59 pp. 30-31', 1, 'TL-LS-01'),
    vl(TLP, 2, 3, 'line', '**Rall** holds Trenton.', 'S21; S59', 'Pages: S59 p. 30; S21 pp. 106-107, 332', 2, 'TL-RA-01'),
    vl(TLP, 2, 4, 'line', '**Donop** chases militia to Mount Holly, too far off to help.', 'S59; S21; S275', 'Pages: S59 pp. 36-37, 42; S21 pp. 69-70; S275 p. 38', 3, 'TL-DO-03'),
    vl(TLP, 2, 5, 'heading', "Washington's plan: strike first", '', ''),
    vl(TLP, 2, 6, 'line', '**Washington** is to cross on Christmas night and attack before dawn.', 'S21; S20', 'Pages: S21 pp. 113-115, 217, 342', 4, 'TL-WA-P1'),
    vl(TLP, 2, 7, 'line', '**Ewing** is to cross and hold the bridge at Trenton.', 'S20; S21', 'Pages: S21 pp. 113, 218', 5, 'TL-EW-P1'),
    vl(TLP, 2, 8, 'line', '**Cadwalader** is to cross below and keep Donop busy.', 'S282; S283; S21; S59', 'Pages: S282; S283; S21 pp. 113, 218-219; S59 p. 39', 6, 'TL-CA-P1'),
    vl(TAP, 1, 1, 'line', '**26 Dec:** Washington recrosses the Delaware with 900 prisoners.', 'S59; S20; S21', 'Pages: S59 pp. 49-50; S21 pp. 218-219, 428', 1, 'TA-WA-02'),
    vl(TAP, 1, 2, 'line', '**27 Dec:** Cadwalader crosses. The Hessians have fled.', 'S59; S21', 'Pages: S59 pp. 51-52; S21 pp. 239-241', 2, 'TA-CA-02'),
    vl(TAP, 1, 3, 'line', '**29 to 31 Dec:** Washington returns to Trenton.', 'S59; S21', 'Pages: S59 pp. 53-54; S21 p. 435', 3, 'TA-WA-05'),
    vl(TAP, 1, 4, 'line', '**2 Jan:** Cornwallis advances.', 'S59; S21', 'Pages: S59 pp. 55-58; S21 pp. 257-262', 4, 'TA-CO-03'),
    vl(TAP, 1, 5, 'line', '**Second Trenton:** the British fail to cross the creek.', 'S59; S21', 'Pages: S59 pp. 60-61; S21 pp. 264-268', 5, 'TAC01'),
    vl(TAP, 1, 6, 'line', '**After midnight** Washington slips away by a back road.', 'S59; S21; S273', 'Pages: S59 pp. 61-64; S21 pp. 273-278, 461', 6, 'route:TA-WA-07'),
    vl(TAP, 1, 7, 'line', '**3 Jan:** he wins at Princeton.', 'S59; S21; S148', 'Pages: S59 pp. 64-69; S21 pp. 280-291; S148 p. 104', 7, 'TAC02'),
    vl(TAP, 1, 8, 'line', '**6 Jan:** winter at Morristown. In New Jersey the British keep only Brunswick and Amboy.', 'S59; S21; S148', 'Pages: S59 p. 70; S21 pp. 303-304, 442; S148 p. 104', 8, 'TA-WA-10'),
]


def summ(page, f, t, title, text, src, pages):
    return {'playback_id': page, 'kind': 'view', 'from': f, 'to': t, 'title': title, 'text': text, 'source_ids': src, 'how written': 'Proposed by Claude (Opus), Prompt 2, 24 Dec 2026: a draft for the pane. Pages: ' + pages}


SUMMARIES = [
    summ(TLP, '1776-12-12', '1776-12-14', 'The situation',
         'A picture of mid-December, not of one day. Howe took the city of New York on 15 Sep. After Fort Washington fell on 16 Nov, the British crossed the Hudson, took Fort Lee on 20 Nov and followed Washington across New Jersey. He lost 2,600 men on 1 Dec, when their enlistments ran out, and had 3,400 fit for duty. The British reached Trenton on 8 Dec and found no boats. On 18 Dec Washington wrote that "the game is pretty nearly up" unless a new army could be raised. Most of his Continentals were enlisted only to 31 Dec.',
         'S148; S59; S21', 'S148 pp. 101, 103-104; S59 pp. 24-30, 38, 51; S21 p. 65'),
    summ(TLP, '1776-12-14', '1776-12-26', 'The two plans',
         'Howe\'s orders of 14 Dec sent his army into winter quarters: "The Approach of Winter putting a Stop to any further Progress." His posts were to shelter the troops, feed them, and protect the Loyalists who were coming in. He owned that the chain was "rather too extensive". Cornwallis later said he had advised it. Some of his Hessian officers expected to take Philadelphia once the river froze. Rall had three Hessian regiments at Trenton. He was told to build redoubts and did not; he asked for more men and was refused. On 24 Dec Grant warned of a possible attack but did not believe it would come. Washington had named the time by 23 Dec: Christmas night, one hour before day. Orders set the head of each column at Trenton at five. At six that evening he wrote to Cadwalader: "If you can do nothing real, at least create as great a diversion as possible." If it went well he meant to push on; he named the posts below Trenton, and Princeton and Brunswick were spoken of.',
         'S21; S59; S273; S275; S283', 'S21 pp. 48, 106-107, 113-116, 219, 224, 328, 332, 334-335, 342; S59 pp. 30-39; S273 PDF 231; S275 pp. 27-34'),
    summ(TAP, '1776-12-26 12:00', '1777-01-07 12:00', 'What followed',
         "Washington went back because the two other crossings had failed and the enemy below him was stronger. The Hessians along the river fled that night and the next day by Crosswicks and Allentown to Princeton. That opened the way for a second campaign. On 31 Dec Washington asked his men to stay six weeks for ten dollars, and some 1,400 did. Colonel Hand's riflemen held the road from Princeton for most of 2 Jan. Behind the Assunpink that night, Washington could not safely go back over the river or stay. The roads froze, his fires were kept burning, and the army marched round by Sandtown and the Quaker Bridge to Princeton. He hoped to go on to Brunswick, but his men had not slept for two nights. He turned north to the hills.",
         'S59; S21; S273; S275', 'S59 pp. 50-70; S21 pp. 219, 235-242, 253-262, 273-278, 300-303, 461-462; S273 PDF 383-389; S275 pp. 42-44'),
]

# ---- the conflicts (TC19 and TC20 are the battle's: Prompt 5)
def hy(hid, q, ra, rb, fr, ag, adopted, why, conf, status, rows, src, by=PR, on=''):
    return dict(hypothesis_id=hid, question=q, reading_a=ra, reading_b=rb, evidence_for=fr, evidence_against=ag, adopted_reading=adopted, adopted_because=why, confidence=conf, status=status, decided_by=by, rows=rows, source_ids=src, decided_on=on)


HYPOTHESES = [
    hy('TLH01', 'Where was Heath on 13 Dec 1776?', 'Peekskill and the Hudson Highlands', 'Tappan, on the way to Hackensack', 'S59 pp. 25, 27: his command and post; S273 PDF 187', "S281 pp. 90-91: Heath's own memoir, day by day: left Peekskill on the 11th, Tappan on the 12th and 13th, Hackensack on the 14th. S59 p. 34 puts him at Hackensack on the 15th",
       'B: Tappan', 'He was there. The memoir (1798) was written later, but it runs day by day. For Hackensack his 14 Dec is taken over the 15th of S59', 'high', 'Settled by the source Morgan added on 25 Dec 2026', 'TL-HE-01', 'S281; S59; S273'),
    hy('TLH02', 'When did Howe and Cornwallis leave Trenton?', '13 Dec', '14 Dec, after a breakfast with his officers', 'S21 p. 48; S277 p. 369 n. 4 (the decision was on the 13th)', 'S273 PDF 226, 229, 233: orders drafted on the 13th, given out over breakfast on the 14th; S21 p. 328: Howe has the troops march on the 14th',
       'B; the box gives no day', "Howe's own letter and the general orders both give the 14th for the move", 'medium', YES, 'TL-HO-01; TL-CO-01', 'S21; S273; S277'),
    hy('TLH03', 'When was Newport taken?', '8 Dec 1776', '26 Dec 1776', 'S276 PDF 624; S59 p. 29; S277 p. 366 n.; S281 p. 89', 'S148 p. 104', 'A', 'Four sources against one, and the ships had anchored on the 7th', 'high', 'Settled by the prompt', 'TL-CL-01; TLF02', 'S276; S59; S277; S281; S148'),
    hy('TLH04', 'Was the British plan to stop for the winter, or to cross on the ice?', 'Stop: the campaign was over', 'Wait for the river to freeze, then take Philadelphia', 'S21 p. 48: the general orders of 14 Dec, "The Approach of Winter putting a Stop to any further Progress"; S21 pp. 327-328, Howe to Germain; S59 pp. 30-31',
       'S275 pp. 27-30; S273 PDF 231: Rall told his officers they would soon be in Philadelphia "across the ice"; S21 p. 304; Washington feared it too (S21 p. 342)', 'A in the box; B in the pane', "A is Howe's own order and report. B is what his Hessian officers hoped and Washington feared", 'high', 'Decided', 'View 2, British heading', 'S21; S59; S273; S275', 'Morgan', '2026-12-25'),
    hy('TLH05', 'Whose idea was the chain of posts?', "Howe's own", "Cornwallis's, or others' advice", 'S273 PDF 228-229; S21 pp. 327-328: Howe explains the chain as his choice', 'S21 p. 224: Cornwallis later said he had advised it; Howe to Clinton: "I have been prevailed upon to run a chain"',
       'A: the box names Howe', 'He gave the order and answered for it. The pane says Cornwallis advised it', 'medium', 'Open: Morgan to choose', 'View 2 line 1', 'S21; S273'),
    hy('TLH06', 'Who commanded on the Delaware: Donop or Rall?', 'Donop, with Rall under him', 'Rall over the southern wing', 'S21 pp. 46, 316-317', 'S59 p. 30: a southern wing under Rall', 'A; the box gives each his own town', 'The orders of 13 Dec went to Donop', 'high', YES, 'TL-DO-01; TL-RA-01', 'S21; S59'),
    hy('TLH07', 'Was Burlington held?', 'No: the row galleys kept the troops out', 'Yes, by two battalions', 'S21 pp. 44-47, 319-320; S275 p. 31', 'S59 p. 30 lists two battalions there (p. 36: the garrison was reduced)', 'A: a dot with no flag; the 42nd at Black Horse', 'The men who were to hold it say so', 'medium', YES, 'TLP11; TL-42-01', 'S21; S275; S59'),
    hy('TLH08', 'When was the attack on Trenton decided?', '22 Dec, details on the 24th', '24 Dec in the evening', 'S59 p. 39; S273 PDF 251; S21 p. 342: on 23 Dec Washington already gives the day and hour', 'S21 p. 112', 'A; no date in the box', 'The letter of 23 Dec settles it', 'high', YES, 'TL-WA-P1', 'S59; S273; S21'),
    hy('TLH09', "When did Lee's captors reach the tavern?", 'About 10:00', 'About 11:00', 'S276 PDF 619-621', 'S21 p. 55', 'No hour is given', 'It does not matter to the story', 'low', YES, 'TLC02', 'S276; S21'),
    hy('TLH10', 'Were Maidenhead and Kingston British posts?', 'Yes: light infantry lay there', 'No: Howe did not want a post at Maidenhead', 'S275 p. 31; S21 p. 238 (by 28 Dec)', 'S21 p. 335: Grant to Rall, 21 Dec', 'Not drawn in View 2; in the pane', 'They add nothing to the box and crowd the map', 'low', YES, 'TL-LS-01', 'S275; S21'),
    hy('TLH11', "What mark goes on Cadwalader's force?", '"Militia" in the frame', 'A brigade mark, Continentals and militia together', 'S59 pp. 37-38: 1,500 Associators to 822 Continentals', 'The Continentals were a third of it', 'A', 'Two men in three were militia', 'medium', 'Open: Morgan to choose', 'TL-CA; TA-CA', 'S59'),
    hy('TAH01', 'How hard was the bridge tried on 2 Jan?', 'Three rushes at the bridge and one at a ford, all beaten', 'The enemy tried to pass, found the fords guarded, and halted', 'S59 pp. 60-61; S21 pp. 264-268; S273 PDF 363-371', 'S21 p. 461: Washington, 5 Jan', 'The box says only that they could not get over the creek', 'True on either reading', 'medium', 'Decided', 'TAC01', 'S59; S21; S273', 'Morgan', '2026-12-25'),
    hy('TAH02', 'When did Donop reach Princeton?', '28 Dec, 14:00', '30 Dec, after two nights at Kingston', 'S21 p. 238; p. 426: his letter from Princeton, 29 Dec', 'S275 p. 44: Ewald, who marched with him', 'A', "Donop's own dated letter; Ewald's company lay at Kingston", 'medium', YES, 'TA-DO-04', 'S21; S275'),
    hy('TAH03', 'Where did Greene cross on 29 Dec?', "Yardley's Ferry, over the ice", 'Trenton Ferry', 'S273 PDF 326-327', 'S21 p. 245: 300 men by the Trenton Ferry', 'The box names no ferry; the pane gives both', 'The army used every ferry it could', 'low', YES, 'TA-WA-04', 'S273; S21'),
    hy('TAH04', 'When did Cadwalader reach Bordentown?', '28 Dec', '29 Dec, 14:00', 'S21 p. 429: Washington on the 29th has him there the day before', 'S21 p. 253: he left Bordentown at 14:00 on the 29th', 'A', 'The two fit if he came in on the 28th and left on the 29th', 'medium', YES, 'TA-CA-03; TAF05', 'S21'),
    hy('TAH05', 'How many men did Cornwallis bring?', 'About 8,000', '10,000', 'S21 p. 248; S276 PDF 661 (9,000)', 'S59 p. 55: some 10,000 gathered at Princeton', 'No number in the box', 'The figures count different things: those gathered and those who marched', 'low', YES, 'TA-CO', 'S21; S59; S276'),
    hy('TAH06', 'What were the British losses at Princeton?', 'About 275 to 450', '500 or more', 'S148 p. 104 (275); S59 p. 69 (400); S273 appendix (450); Howe: 17 killed, nearly 200 wounded and missing (S21 p. 295)', 'Washington: 500 (S21 p. 462)', 'No number in the box; the range in the pane', 'No two agree', 'low', YES, 'TAC02', 'S148; S59; S273; S21'),
    hy('TAH07', 'When did Cornwallis get back to Brunswick?', 'Before day on 4 Jan', 'Late on 4 Jan', 'S21 p. 303 (about 06:00), p. 462 (Washington: before day); S276 PDF 679', 'S59 p. 70; S275 p. 50 (the wagons)', '4 Jan, no hour', 'The head and the tail of a long column', 'medium', YES, 'TA-CO-06', 'S21; S59; S275; S276'),
    hy('TAH08', 'When did the army reach Morristown?', '6 Jan', '7 Jan', 'S148 p. 104; S59 p. 70; S276 PDF 680; Rodney, S21 p. 442', 'S21 p. 303: headquarters set up on the 7th', 'A', 'The army came in on the 6th; headquarters opened the next day', 'high', YES, 'TA-WA-10; TAE08', 'S148; S59; S276; S21'),
    hy('TAH09', 'When did the night march start?', 'Midnight', '01:00 to 02:00', 'Washington: "at twelve o\'clock" (S21 p. 461)', 'S21 p. 275 (01:00), p. 450 (Knox); p. 438 (Rodney, 02:00)', '"After midnight" in the box', 'True on every reading but the first by a minute; the column took hours to file out', 'medium', 'Open: Morgan to choose', 'TA-WA-06; TAE06', 'S21'),
]


def load():
    S = data_io.table(SN, 'Sources'); U = data_io.table(RW, 'Source uses')
    for r in SOURCES:
        assert not S.has(r['source_id']), r['source_id'] + ' is taken'
    add(SN, 'Sources', SOURCES); add(RW, 'Campaigns', CAMPAIGNS); add(RW, 'Playbacks', PLAYBACKS)
    for page, ids in CITED.items():
        new = [r['source_id'] for r in SOURCES if page in r['used_for']]
        for sid in ids + new:
            title = next((r['title'] for r in SOURCES if r['source_id'] == sid), None) or S.get(sid, 'title')
            U.add(dict(source_id=sid, title=title, campaign_id=CAMP[page], playback_id=page, notes='Trenton in four views (25 Dec 2026)'))
    add(RW, 'Units', [dict(unit_id=u, unit_name=n, map_label=l, side_id='ARW-' + s, nation=NATION(u, s), branch=b, echelon=e, source_ids=src, notes=nt, **{'sourced?': 'yes'}) for u, n, l, s, b, e, src, nt in UNITS])
    add(RW, 'Positions', POSITIONS)
    add(RW, 'Tracks', [dict(playback_id=p, track_id=i, unit_id=u, rows=r, label=l, echelon=e) for p, i, u, r, l, e in TRACKS])
    add(RW, 'Routes', [{'route_id': 'RT-%s-%s' % (f, t), 'campaign_id': 'ARW-TL' if f.startswith('TL') else 'ARW-TA', 'unit_id': f.rsplit('-', 1)[0], 'kind': k, 'from_pos_id': f, 'to_pos_id': t, 'waypoints (lat, lon; ...)': w, 'source_ids': s, 'confidence': c, 'notes': n, 'playback': 'yes'} for f, t, k, w, s, c, n in ROUTES])
    add(RW, 'Events', EVENTS); add(RW, 'Hypotheses', HYPOTHESES); add(RW, 'Clashes', CLASHES); add(RW, 'Control places', PLACES)
    add(RW, 'Control', [dict(control_id=i, cplace_id=c, held_by=h, basis=b, method=m, confidence=cf, source_ids=s, notes=n, review_status=BY, **{'from': f}) for i, c, f, h, b, m, cf, s, n in CONTROL])
    add(RW, 'Summaries', SUMMARIES); add(RW, 'View lines', LINES)
    data_io.save()
    print('loaded:', len(SOURCES), 'sources,', len(UNITS), 'units,', len(POSITIONS), 'positions,', len(TRACKS), 'tracks,', len(ROUTES), 'routes,', len(CLASHES), 'clashes,', len(PLACES), 'places,', len(CONTROL), 'holdings,', len(EVENTS), 'events,', len(HYPOTHESES), 'conflicts,', len(LINES), 'box lines')


if __name__ == '__main__': load()
