"""HIST 340 Greene preview: the fixes from the Session 6 audit of the force positions (11 Dec 2026, Fable).

Morgan, 11 Dec 2026: "Apply the audits fixes", after a review of the full set of sources in his two folders
(Historical Info/Revolutionary War/South Carolnia and .../Greene), "not just Greene's quotes or letters".

Run once, from the repo's root, on top of pipeline/greene_session5b_2026_12_11.py (branch claude/greene-session5b):
    python3 pipeline/greene_session6_fixes_2026_12_11.py
It changes the battle data only through tools/data_io.py (SR-23) and is the record of what changed and why. The audit report is
claude/hist-340-greene-session6-positions-audit.md in the Project. Every quotation the auditor gave was read again on its page
before a row was changed; the page is in the row. Every text written here is a DRAFT that Morgan has not read.

What it does:
  1. Two sources new to the Sources sheet, from Morgan's South Carolina folder: Gordon (S254) and Moring (S255). Both are in
     copyright: cited for facts, never quoted, never hosted.
  2. The brief (greene-operational-brief): the Southern Army leaves Hillsborough in early November and lies near Salisbury before
     Charlotte; Leslie drops down to Hampton Roads by 17 Nov; Greene's plan of 16 Dec is said to be for Haley's Ferry; Cornwallis
     comes on at Winnsboro in late October; pages, dates and ratings corrected on eleven more rows.
  3. greene-sc-1781: Greene at Saunders' Creek to 27 Apr, then Rugeley's Mill, then west of the Wateree; Ancrum's plantation;
     the ground before Orangeburg; Laurens's plantation on 5 to 6 Sep, where Marion joins; Rawdon leaves Ninety Six on the
     morning of 24 Jun and is at Fort Granby from about 1 Jul; Lee before Ninety Six from 8 Jun; the brigades before Biggin
     Church, not in it; Hobkirk's Hill's coordinate read again; pages and time notes corrected.

Coordinates are never from memory: (a) a row already in the data, (b) a gazetteer point read on 11 Dec 2026 (S121), or
(c) worked out from the traced lines of data/recon/sc-1775.geojson and a distance a cited source states; (c) is `inferred`, `low`.
"""
import json, math, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import data_io

RW, SN = 'Revolutionary War', 'Sources and notes'
REVIEW = 'Proposed by Claude (Fable), Session 5b; corrected after the Session 6 audit, 11 Dec 2026: a draft; Morgan to review'
NEW = 'Proposed by Claude (Fable) after the Session 6 audit, 11 Dec 2026: a draft; Morgan to review'
C0, C1 = 'ARW-GR0', 'ARW-GR1'
POS, TRK, RTE = data_io.table(RW, 'Positions'), data_io.table(RW, 'Tracks'), data_io.table(RW, 'Routes')
CLA, SUM, SRC = data_io.table(RW, 'Clashes'), data_io.table(RW, 'Summaries'), data_io.table(SN, 'Sources')

# ---------------------------------------------------------------- geometry (as the Session 5b script)
G = json.load(open(os.path.join(ROOT, 'data', 'recon', 'sc-1775.geojson'), encoding='utf-8'))
def line(fid):
    for f in G['features']:
        if f['properties']['id'] == fid:
            c = f['geometry']['coordinates']
            return [(q[1], q[0]) for q in (c if f['geometry']['type'] == 'LineString' else max(c, key=len))]
    raise KeyError(fid)
def km(a, b): return math.hypot((a[0] - b[0]) * 111.04, (a[1] - b[1]) * 111.32 * math.cos(math.radians((a[0] + b[0]) / 2)))
def toward(a, b, d):
    f = d / km(a, b); return (round(a[0] + (b[0] - a[0]) * f, 4), round(a[1] + (b[1] - a[1]) * f, 4))
def along_from(l, start, d):
    """The point d km along the traced line l from its point nearest `start`, going away from it toward the line's far end."""
    i = min(range(len(l)), key=lambda k: km(l[k], start)); rest = l[i:] if km(l[-1], start) > km(l[0], start) else l[i::-1]; acc = 0
    for a, b in zip(rest, rest[1:]):
        s = km(a, b)
        if acc + s >= d: return toward(a, b, d - acc)
        acc += s
    return (round(rest[-1][0], 4), round(rest[-1][1], 4))

ROAD_CC, ROAD_CO, WATEREE = line('SC75-ROAD-CHARLOTTE-CAMDEN'), line('SC75-ROAD-CONGAREES-ORANGEBURG'), line('SC75-RIV-WATEREE')
CAMDEN, ORANGEBURG, GRANBY = (34.23422, -80.60403), (33.50333, -80.87222), (33.965, -81.041)
EUTAW, MOTTE, SALISBURY = (33.40833, -80.29917), (33.73917, -80.6925), (35.66848, -80.46885)
HOBKIRK = (34.27444, -80.60722)            # Wikipedia, Battle of Hobkirk's Hill, read again 11 Dec 2026: 34 16 28 N, 80 36 26 W
HOBKIRK_BASIS = "Wikipedia's coordinate for the Battle of Hobkirk's Hill (34 16 28 N, 80 36 26 W), read again 11 Dec 2026 (S121) after the audit found the first reading about 430 m off; Coakley and Conn: just north of Camden (S148 p. 128)"
SAUNDERS = along_from(ROAD_CC, HOBKIRK, 6.4)
RUGELEY = along_from(ROAD_CC, HOBKIRK, 6.4 + 8.0)
BEFORE_OBG = along_from(ROAD_CO, ORANGEBURG, 6.4)
LAURENS = toward(EUTAW, MOTTE, 27.4)
BURDELL_BASIS = "Johnson: Burdell's Tavern, on the Congaree road, seven miles from the Eutaws (S182 p. 219). Drawn seven miles (11.3 km) from Eutaw Springs on the straight line toward Motte's; the tavern is not placed"
w = min(WATEREE, key=lambda q: km(q, CAMDEN))
WEST_WATEREE = (round(w[0], 4), round(w[1] - 8 / (111.32 * math.cos(math.radians(w[0]))), 4))
HAMPTON_ROADS = (36.95, -76.4)             # Wikipedia, Hampton Roads, read 11 Dec 2026: 36 57 N, 76 24 W (the infobox point)

if '--places' in sys.argv:
    for n, p in (('saunders', SAUNDERS), ('rugeley', RUGELEY), ('before_orangeburg', BEFORE_OBG), ('laurens', LAURENS), ('west_wateree', WEST_WATEREE)):
        print('%-18s %9.5f %10.5f   %.1f km from Camden, %.1f km from Eutaw' % (n, p[0], p[1], km(p, CAMDEN), km(p, EUTAW)))
    sys.exit()

def fix(pid, **cells):
    cells.setdefault('review_status', REVIEW); POS.set(pid, cells)
def new(pid, after, camp, unit, where, pt, prec, basis, d0, d1, activity, src_ids, pages, tb, callout, method='inferred', conf='low', cc='low', cs='derived', notes='', **more):
    row = {'pos_id': pid, 'campaign_id': camp, 'unit_id': unit, 'start_earliest': d0, 'start_latest': d0, 'end_earliest': d1, 'end_latest': d1, 'time_basis': tb,
           'activity': activity, 'place_description': where, 'geometry': 'point', 'lat': pt[0], 'lon': pt[1], 'coord_source': cs, 'coord_precision_m': prec,
           'coordinate_basis': basis, 'coordinate_confidence': cc, 'source_ids': src_ids, 'position_method': method, 'overall_confidence': conf, 'notes': notes,
           'review_status': NEW, 'source_pages': pages, 'callout': callout}
    row.update(more); POS.add(row, after=after)
def rows_of(track, pb, rows): TRK.set((pb, track), rows='; '.join(rows))
def note(pid, more):
    old = POS.get(pid, 'notes'); POS.set(pid, notes=(old + '. ' if old and not old.rstrip().endswith('.') else old + ' ' if old else '') + more)

# ---------------------------------------------------------------- 1. two sources from Morgan's South Carolina folder
BASE = {'page verified?': 'yes (read 11 Dec 2026)', 'kind': 'book', 'war': 'ARW', 'rights_status': 'in copyright', 'may_host': 'no: link and cite', 'rights_checked': '2026-12-11'}
SRC.add(dict(BASE, source_id='S254', title='South Carolina and the American Revolution: A Battlefield History', author='John W. Gordon', date='2003',
             type='Modern scholarly secondary: a battle-by-battle history, with notes',
             citation='John W. Gordon, South Carolina and the American Revolution: A Battlefield History (Columbia: University of South Carolina Press, 2003). Printed page numbers.',
             rights="In copyright: cite by page, facts only; never quoted at length, never hosted. Morgan's copy came from a shadow library: never in the repository or the Project",
             notes='Read 11 Dec 2026 for the Session 6 fixes: pp. 117-118 (Tearcoat Swamp, 25 Oct 1780), 123-128 (Long Canes, Halfway Swamp, Greene takes command, Leslie), 141-167 (1781: the posts, Ninety Six, Quinby Bridge, Parker\'s Ferry, Eutaw Springs). The printed page is in the running head: the PDF page is the printed page + 23 to + 33 (plates). Its dates differ from the other sources read in three places, each recorded on the row: Leslie reaches Charleston on 8 Jan 1781 (p. 128); Parker\'s Ferry on 13 Aug 1781 (p. 163); Greene marches in the second week of August (p. 163)',
             used_for='Cross-checks for the Greene preview: the clashes of late 1780 and of 1781; the Americans camped near Biggin Church, not in it (p. 160); Fort Granby also called the Congarees (p. 152)',
             local_copy="Historical Info/Revolutionary War/South Carolnia (Morgan's Mac), not in the repository"))
SRC.add(dict(BASE, source_id='S255', title='Nathanael Greene in South Carolina: Hero of the American Revolution', author='Leigh M. Moring', date='2016',
             type='Modern popular secondary, with notes to the Greene Papers',
             citation='Leigh M. Moring, Nathanael Greene in South Carolina: Hero of the American Revolution (Charleston: The History Press, 2016). The e-book has no page numbers: cited by chapter.',
             rights="In copyright: cite by chapter, facts only; never quoted at length, never hosted. Morgan's copy came from a shadow library: never in the repository or the Project",
             notes="Read 11 Dec 2026 for the Session 6 fixes: chapters 2 to 4. A narrative that settles nothing alone (SR-20), and it slips in places (Cowpens on 16 Jan; Greene falling back to Charlotte after Ninety Six). Useful because it prints passages of Greene's 1781 letters, which Morgan's Greene Papers volume does not reach: Greene to the President of Congress on the pursuit after Ninety Six (he had written on 22 Jun from Little River; the enemy followed two days) and Greene to Marion, 5 Sep 1781 (he had meant to attack the enemy at Thomson's). Its dates differ on three rows, each recorded there: Fort Motte from 6 May, Lee back at Ninety Six on 6 Jun, Howell's Ferry on 30 Aug",
             used_for='Cross-checks for greene-sc-1781',
             local_copy="Historical Info/Revolutionary War/South Carolnia (Morgan's Mac), not in the repository"))

# ---------------------------------------------------------------- 2. the brief
fix('GB-GR-01', source_pages='S244 pp. 385, 388, 412-414, 418-419',
    notes="He had commanded at West Point since early Oct; the page opens on 20 Oct. Washington's letter of 14 Oct is at S244 p. 385. On 20 and 21 Oct he lodged at John Mandeville's, on the east bank opposite West Point (p. 414 n. 2, the editors; his letters of 21 Oct are dated from Mr. Mandeville's, pp. 418-419); the 2,000 m precision takes that in. Left on the morning of 21 Oct (p. 413 n. 5; p. 419, Greene to Hughes)")
fix('GB-GR-02', end_earliest='1780-10-22', end_latest='1780-10-23',
    time_basis="At Preakness on 22 Oct (S244 pp. 421-426). On 23 Oct he wrote from Mr Lott's at Beverwyck, N.J. (p. 426), so he had left by then: shown to 22 Oct")
fix('GB-GR-03', source_pages='S244 pp. 436-437, 448-449, 462',
    notes='By 27 Oct (dateline); left 3 Nov ("this moment setting out", p. 462). That Congress had no money and the Board of War no clothing is from his letter to Washington of 31 Oct (p. 448); the editors of the Washington Papers date the resolution approving him to 30 Oct (Greene to Washington, 3 Nov 1780, n. 2, Founders Online, read in Morgan\'s Greene folder)')
fix('GB-GR-05', start_earliest='1780-11-07', start_latest='1780-11-07', source_pages='S244 pp. 468, 472-473, 479; S92 p. 749',
    time_basis='A letter to the Board of War is dated Annapolis, 7 Nov (S244 p. 468); the letters on Maryland are of 10 Nov (pp. 472-473, 479)',
    callout='Annapolis, 7 to 10 Nov: Maryland promises help but has "neither money or credit".')
fix('GB-GR-07', source_pages='S244 pp. 484-485, 500-501, 543',
    notes='Arrived the evening of 16 Nov (GRH04). By Fredericksburg before Richmond; by Petersburg after it (a letter dated Petersburg, 22 Nov, S244 p. 501; "As I passed through Petersburg", p. 543). Neither is drawn (Morgan, 10 Dec 2026)')
fix('GB-GR-08', notes="Arrived the evening of 26 Nov (GRH06). The army had gone: he found only Col. Thackston and sixteen soldiers at Hillsborough (S244 p. 507 n. 1, the editors). Ward has him at Hillsborough on 27 Nov (S92 p. 749)",
    source_pages='S244 pp. 506-507; S92 p. 749')

fix('GB-SA-01', end_earliest='1780-11-01', end_latest='1780-11-10', show_to='1780-11-05', source_pages='S244 pp. 506-507, 543, 545; S148 pp. 73-74',
    time_basis='Gates sent the troops from Hillsborough toward the fords of the Yadkin in early November (S244 p. 545 n. 2, the editors, after Rankin). The day they marched is not in the sources read: shown to 5 Nov (inferred). The first draft had them here until 20 Nov, which the audit found wrong')
new('GB-SA-01B', 'GB-SA-01', C0, 'GB-SA', 'Near Salisbury and the fords of the Yadkin, N.C.', SALISBURY, 15000,
    'As CBP25 (the brief): Rowan County Courthouse marker, HMDB 34278 (S122). The editors name the Yadkin fords and the country around Salisbury, not a camp: drawn at the town with a wide precision',
    '1780-11-12', '1780-11-22', 'The Southern Army under Gates', 'S244', 'S244 p. 545',
    'Toward the fords of the Yadkin in early November; the country around Salisbury was soon stripped, and on 15 Nov a council of Gates\'s officers chose Charlotte for winter quarters (S244 p. 545 n. 2, the editors). The days it came and left are not in the sources read: drawn 12 to 22 Nov (inferred)',
    'Gates moves the army toward the Yadkin in early November. On 15 Nov his officers choose Charlotte for winter quarters.', cs='S122')
fix('GB-SA-02', source_ids='S87; S148; S180; S244', source_pages='S244 pp. 542-543; S148 pp. 73-74, 125; S87 p. 96; S180 p. 284',
    time_basis='At Charlotte when Greene arrived on 2 Dec (S244 p. 542); Gates had arrived first (p. 543). Graham, who served there: Gates came to Charlotte with the remains of his army "towards the end of November" (S180 p. 284). Drawn arriving 28 Nov (inferred)')
fix('GB-SA-P1', place_description="The Pee Dee: Haley's Ferry was meant; the Cheraws were chosen on 24 Dec", coord_precision_m=45000,
    coordinate_basis="As SCP17 (sc-orientation): Wikipedia's coordinate for Cheraw (S121), near which the army camped from 26 Dec. From 16 to 20 Dec Greene meant to camp at Haley's Ferry, N.C. (S244 pp. 590 n. 3, 594, 602-603); on reaching it on 24 Dec he chose the Cheraws, some twenty-five miles further south on the Pee Dee (p. 602 n. 1, the editors). The ferry is not placed, so the arrow keeps the Cheraws point and the precision is wide enough to take the ferry in",
    source_pages='S244 pp. 590, 594, 602-603; S137; S148 p. 74; S92 pp. 750, 752',
    notes="The march itself (20 to 26 Dec) belongs to Phase I, on sc-orientation: here only the arrow ahead. The camp of repose and the cover it gave Cross Creek are Greene's words of 28 Dec for the Cheraws position (S137). Ward has Kosciuszko report for Cheraw Hill and Greene decide on it before the march (S92 pp. 750, 752); the letters of 18 to 20 Dec name Haley's Ferry, and they are followed",
    callout="Greene's plan, 16 Dec: the main army to a camp of repose on the Pee Dee, where it can be fed. He means Haley's Ferry; on 24 Dec he chooses the Cheraws, 25 miles further south.",
    intent_basis='Greene to Morgan, 16 Dec 1780; Greene to Hyrne, 18 Dec 1780; Greene to Washington, 28 Dec 1780')
fix('GB-SA-P2', source_pages='S244 pp. 589-590; S137; S148 p. 74; S87 p. 96; S92 p. 752')

fix('GB-WA-02', time_basis="Washington to Huntington, Morristown, 28 Nov: he broke up the camp near Passaic Falls on 27 Nov and sent the troops to their cantonments, and meant to go on to New Windsor for the winter (S247, read on Founders Online 11 Dec 2026). The day the army was in its quarters is not stated: drawn from 1 Dec",
    coordinate_basis="The cantonments ran from Morristown (the Pennsylvania line) and Pompton (the Jersey line) to the Highlands east of the Hudson (the Connecticut, New Hampshire and Rhode Island lines) and West Point (the Massachusetts line), with headquarters to be at New Windsor (S247). Drawn at West Point (Wikipedia's coordinate, S121) with a wide precision; the cantonments and New Windsor are not placed")
fix('GB-FR-01', notes='At Newport since 10 Jul 1780 (S148 p. 121)')

fix('GB-LE-01', end_earliest='1780-11-16', end_latest='1780-11-16', source_pages='S244 pp. 448, 486; S148 p. 73',
    time_basis='Greene, 31 Oct: landed at Portsmouth (S244 p. 448). Greene, 19 Nov: they had evacuated the town, embarked and "fell down to Hampton Road", where they lay when the last accounts came away on the 17th (p. 486). The days they landed and embarked are not in the sources read: shown 31 Oct to 16 Nov')
new('GB-LE-01B', 'GB-LE-01', C0, 'GB-LE', 'Hampton Roads, Va.', HAMPTON_ROADS, 10000,
    "Wikipedia's coordinate for Hampton Roads (36 57 N, 76 24 W), read 11 Dec 2026 (S121): the page's one point for the roadstead and its region. Where the transports lay is not in the sources read, so the precision is wide",
    '1780-11-17', '1780-11-22', "Leslie's expedition: 2,500, embarked", 'S244', 'S244 pp. 486, 490, 506',
    'In Hampton Roads on 17 Nov (Greene, 19 Nov, S244 p. 486). The fleet left Chesapeake Bay on 22 Nov (p. 490 n. 2, the editors), on the night of the 22nd by Jefferson\'s letter of 26 Nov (p. 506). The editors also say Leslie\'s orders came on 23 Nov (p. 450 n. 5): the 22nd is followed',
    "Leslie's troops leave Portsmouth and lie in Hampton Roads by 17 Nov. On the night of 22 Nov the fleet leaves the bay.", method='stated', cs='S121')
RTE.set('RT-GB-LE-01', {'from_pos_id': 'GB-LE-01B', 'waypoints (lat, lon; ...)': '36.95, -76.4; 36.95, -75.8; 35.0, -75.0; 33.6, -77.4; 32.7, -79.75'})
fix('GB-LE-02', source_ids='S95; S137; S148; S244; S254', source_pages='S137; S244 p. 450; S95 p. 26; S254 p. 128; S148 p. 73',
    time_basis='Greene to Washington, 28 Dec: Leslie "arrived off Charlestown bar the 14th" and, by a postscript, landed on the 21st (S137). The day differs in the other sources read: the editors of the Greene Papers have him reach Charleston on 16 Dec (S244 p. 450 n. 5), the Cowpens staff ride has him land there on 14 Dec (S95 p. 26), and Gordon has the troops arrive on 8 Jan 1781 (S254 p. 128). Shown from 14 Dec, Greene\'s day',
    notes='Landed 21 Dec and was at Monck\'s Corner on the 24th (S137), after this page ends. GRH03. The course text gives this expedition to Arnold; the chapter follows Leslie (GRH02)',
    callout="Leslie's 2,500 leave the Chesapeake on 22 Nov. Greene hears that they were off Charleston bar on 14 Dec, to join Cornwallis.")

fix('GB-CW-01', activity="Cornwallis's field army", start_earliest='1780-10-25', start_latest='1780-10-31', show_from='1780-10-28', source_ids='S87; S132; S144; S148; S244',
    source_pages='S244 p. 543; S148 p. 73; S144 p. 21; S132 p. 93; S87 p. 95',
    time_basis='The retreat from Charlotte began on 14 Oct (S148 p. 73) and took two weeks, reaching Winnsboro in late October (S144 p. 21); Greene reports him there on 7 Dec (S244 p. 543). The day he arrived is not in the sources read: drawn from 28 Oct (inferred). The first draft showed him here from 20 Oct',
    notes="The first draft said Rawdon commanded during Cornwallis's illness: that was not found on any page read and is taken out. McCrady has Rawdon writing to Clinton on 29 Oct, during the illness of Cornwallis (S132 p. 93 n.)")
TRK.set(('greene-operational-brief', 'GB-CW'), origin='arrives', origin_text="Cornwallis's army, falling back from Charlotte since 14 Oct, reaches Winnsboro in late October.", origin_sources='S148; S144')
fix('GB-CW-P1', coordinate_confidence='low', coord_precision_m=40000, source_ids='S87; S97; S148; S166', source_pages='S166 p. 996; S97 p. 210; S148 p. 74; S87 p. 96',
    coordinate_basis='Schematic: the plan names North Carolina, not a place. Drawn at Salisbury (CBP25: Rowan County Courthouse marker, HMDB 34278), on the road north from Charlotte, with a wide precision',
    notes="Rawdon to hold South Carolina; destroy or drive off Morgan; get between Greene and Virginia. Tarleton: once Leslie joined, 3,500 fighting men could advance into North Carolina and still leave a large force on the frontier (S97 p. 210, Morgan's page image)")

fix('GB-SU-01', source_pages='S148 p. 125')
fix('GB-MA-01', end_latest='1780-10-26', source_ids='S148; S254', source_pages='S148 p. 124; S254 pp. 117-118',
    time_basis='The night of 25 to 26 Oct, as clash SCC33 settled: Coakley and Conn enter it under 26 Oct (S148 p. 124); Gordon has Marion at the camp before midnight on 25 Oct (S254 pp. 117-118)')
fix('GB-MA-02', source_ids='S116; S118; S132; S148; S244; S254', source_pages='S148 p. 125; S254 pp. 124-125; S244 p. 605; S116; S118; S132 pp. 101-102',
    time_basis='12 Dec: Coakley and Conn give 12 to 13 Dec (S148 p. 125) and Gordon 12 Dec (S254 pp. 124-125); Marion told Greene on 22 Dec of his skirmish with McLeroth (S244 p. 605). McCrady, cited here for the place and for McLeroth, puts it about the middle of February 1781 (S132 pp. 101-102): not followed, as clash SCC37 records')

# ---------------------------------------------------------------- 3. greene-sc-1781
for pid in ('GS-GR-02', 'GS-RW-02'): fix(pid, lat=HOBKIRK[0], lon=HOBKIRK[1], coordinate_basis=HOBKIRK_BASIS)
CLA.set('GSC02', lat=HOBKIRK[0], lon=HOBKIRK[1], coordinate_basis=HOBKIRK_BASIS)

fix('GS-GR-03', end_earliest='1781-04-27', end_latest='1781-04-27', lat=SAUNDERS[0], lon=SAUNDERS[1], source_pages='S182 p. 84',
    time_basis='Johnson: he stayed the whole of the 26th and until the afternoon of the 27th (S182 p. 84). The first draft kept him here to 9 May, which the audit found wrong',
    notes='After the battle. Johnson\'s way to Rugeley\'s Mill is up the main road (S182 p. 74), which bears out the direction')
new('GS-GR-03B', 'GS-GR-03', C1, 'GS-GR', "Rugeley's Mill, five miles beyond Saunders' Creek", RUGELEY, 5000,
    "Johnson: five miles further than Saunders' Creek, at Rugeley's Mill, the depot of his baggage and stores (S182 p. 84). Drawn nine miles (14.4 km) from Hobkirk's Hill up the traced road toward Charlotte (sc-1775); the mill is not placed",
    '1781-04-27', '1781-05-03', "Greene's army", 'S182', 'S182 pp. 84, 98',
    "Fell back to Rugeley's Mill on the afternoon of 27 Apr (S182 p. 84); a court martial sat there on 30 Apr (p. 98). After 3 May he moved west of the Wateree (GSE08)",
    "Greene falls back five miles more on 27 Apr, to Rugeley's Mill, where his baggage and stores are.")
new('GS-GR-03C', 'GS-GR-03B', C1, 'GS-GR', 'West of the Wateree: Twenty-five Mile Creek, then behind Colonel\'s Creek', WEST_WATEREE, 12000,
    "Schematic. Johnson: encamped at Twenty-five Mile Creek, on the west side of the Wateree, then behind Colonel's Creek, nine miles to the rear (S182 pp. 111-112). Neither creek is traced or placed: drawn 8 km west of the traced Wateree (sc-1775) abreast of Camden",
    '1781-05-04', '1781-05-09', "Greene's army", 'S182', 'S182 pp. 111-112',
    "Moved west of the Wateree after 3 May and lay at Twenty-five Mile Creek on the day Watson reached Camden; fell back behind Sawney's Creek and, next day, Colonel's Creek, where Rawdon looked at his line and drew off (S182 pp. 111-112; GSE08 dates this 8 May). How long he stayed there is not in the sources read: drawn to 9 May",
    "Greene moves west of the Wateree. On 8 May Rawdon comes out against him, finds him posted behind Colonel's Creek and goes back to Camden.", cs='none')
fix('GS-GR-04', start_earliest='1781-05-15', start_latest='1781-05-15', place_description="Ancrum's plantation, on the Congaree opposite Fort Granby", coord_precision_m=5000, coordinate_confidence='low',
    source_pages='S132 pp. 240, 265, 277; S148 p. 129',
    time_basis="McCrady: on 15 May, as Fort Granby fell, the army was within a few miles of Friday's Ferry and marched on to Ancrum's plantation near it (S132 p. 240); from that camp, on the east side of the ferry, Greene wrote to Sumter on 17 May (p. 277; GSE14)",
    coordinate_basis="McCrady: Ancrum's plantation, on the east side of Friday's Ferry, opposite the fort (S132 pp. 240, 277). The plantation is not placed: drawn at Fort Granby (SCP13: S121; S134), which stood at the ferry on the west bank")
fix('GS-GR-06', source_pages='S132 pp. 299, 301, 308; S148 p. 129; S167 pp. 262-263',
    time_basis="Halted at Tim's Ordinary on 25 Jun (S132 p. 301). On the evening of 1 Jul Greene learned that Rawdon had marched; the army was put in motion and had got no farther than Winnsboro by 3 Jul (p. 308): drawn here to 1 Jul",
    coordinate_basis="McCrady: Tim's Ordinary, eleven miles beyond Lyle's Ford on Broad River, in what is now Fairfield County, near Winnsboro (S132 p. 301); Williams, 16 Jul: the cross-roads above Winnsborough (S167 pp. 262-263, a note). Neither the ordinary nor the ford is placed: drawn east of the Broad, about 16 km beyond the Tyger's mouth as sc-1775 traces it, which is 22 km from Winnsboro",
    notes="From Bush River, where the army lay until the morning of 23 Jun (S132 p. 301). Greene had written to Congress on 22 Jun from Little River, near Ninety Six, and said the enemy followed two days (his letter, as Moring prints it, S255 ch. 3)")
fix('GS-GR-07', lat=BEFORE_OBG[0], lon=BEFORE_OBG[1], coord_precision_m=3000,
    coordinate_basis="Johnson: the ground he chose is on the north side of the creek that crosses the old Orangeburgh road to Granby, four miles from Orangeburgh (S182 p. 165). Drawn four miles (6.4 km) from the town up the traced road toward the Congarees (sc-1775, SC75-ROAD-CONGAREES-ORANGEBURG); the creek is not traced")
fix('GS-GR-08', source_pages='S182 pp. 178, 216; S132 pp. 411-412, 434; S167 pp. 262-263',
    time_basis="Recrossed the Congaree on the night of 13 Jul (GSE29). A letter of Williams is dated from the camp at the High Hills on 16 Jul (S167 pp. 262-263, a note) and one of Greene's on 18 Jul (S132 p. 412 n.). The day the army came in is not in the sources read: drawn from 16 Jul. Broke camp on 22 Aug (S182 p. 216)")
fix('GS-GR-09', notes="Johnson: the detachments were to meet at Friday's Ferry (S182 p. 216). Gordon has Greene march in the second week of August (S254 p. 163); Johnson's 22 Aug is followed")
fix('GS-GR-10', source_ids='S132; S182; S255', source_pages='S132 pp. 437-438; S182 p. 217; S255 ch. 4',
    time_basis="At Howell's Ferry on 28 Aug (S182 p. 217; S132 p. 437); Moring gives 30 Aug (S255 ch. 4). He crossed and moved slowly down the south bank; the day he left is not in the sources read: drawn to 2 Sep (inferred)")
fix('GS-GR-11', end_earliest='1781-09-04', end_latest='1781-09-04', source_pages='S182 pp. 217-219; S132 pp. 438, 440',
    time_basis="Moved slowly down the south bank, meaning to take post at Motte's, where the baggage was left (S182 pp. 217, 219). The order to Marion is dated 4 Sep and the army halted at Laurens's on the 5th (pp. 218-219). The day he reached Motte's is not in the sources read: drawn on 4 Sep",
    callout="Greene moves slowly down to Motte's, where the baggage is left.")
new('GS-GR-11B', 'GS-GR-11', C1, 'GS-GR', "Laurens's plantation, seventeen miles above the Eutaws", LAURENS, 8000,
    "Johnson and McCrady: Henry Laurens's plantation, seventeen miles above the enemy (S182 p. 218; S132 p. 440). Drawn seventeen miles (27.4 km) from Eutaw Springs on the straight line toward Motte's, the way Greene came; the plantation is not placed",
    '1781-09-05', '1781-09-06', "Greene's army, joined by Marion", 'S132; S182', 'S182 pp. 218-219; S132 pp. 440-441',
    "Johnson: on the 5th the army halted at Laurens's place, where Marion was waiting; the 6th was given to rest; on the afternoon of the 7th it marched to Burdell's (S182 pp. 218-219; S132 pp. 440-441)",
    "Greene halts at Laurens's plantation on 5 Sep, where Marion is waiting, and rests the army on the 6th.",
    notes='The audit found this stop missing from the first draft')
fix('GS-GR-12', source_pages='S182 p. 219; S132 pp. 440-442; S148 p. 132', coordinate_basis=BURDELL_BASIS,
    time_basis='Marched to Burdell\'s on the afternoon of 7 Sep (S182 p. 219)')
fix('GS-GR-14', source_pages='S182 p. 231', coordinate_basis=BURDELL_BASIS)

fix('GS-RW-05', source_pages='S132 pp. 250-251, 253-254')
fix('GS-RW-06', time_basis="Marched on 7 Jun and was joined on the way by Doyle from Monck's Corner (GSE21), so he set out from below it; the regiments from Cork had landed at Charleston by 5 Jun (GSE19). McCrady does not say where Rawdon was between 24 May and 7 Jun: Charleston, and the 3 Jun start, are inferred")
fix('GS-RW-07', end_earliest='1781-06-24', end_latest='1781-06-24',
    time_basis='Entered Ninety Six on 21 Jun at 14:00 and did not move until the morning of 24 Jun (S132 p. 301). The first draft had him leave on 22 Jun, which the audit found wrong',
    callout='Rawdon enters Ninety Six on 21 Jun at 14:00. On the morning of 24 Jun he goes after Greene.')
fix('GS-RW-08', start_earliest='1781-06-24', start_latest='1781-06-25', show_from='1781-06-25', end_earliest='1781-06-25', end_latest='1781-06-25', source_pages='S132 pp. 301-302',
    time_basis='Left Ninety Six on the morning of 24 Jun with about 2,000 men without their knapsacks, and did not go beyond the Enoree: thirty-seven miles in a day and a half (S132 pp. 301-302); Greene wrote that the enemy followed two days (S255 ch. 3). So he reached the river on 25 Jun, a day McCrady does not name. The exporter flags the pace (62 km to the drawn point): it is the forced march the source describes',
    coordinate_basis='McCrady: Rawdon did not extend his pursuit beyond the Enoree (S132 pp. 301-302). Where on the river is not stated: drawn at the middle of the traced Enoree (sc-1775)',
    callout='Rawdon follows Greene as far as the Enoree and turns back.')
fix('GS-RW-10', start_earliest='1781-07-01', start_latest='1781-07-01', end_earliest='1781-07-03', end_latest='1781-07-03', place_description='Fort Granby, at the Congarees',
    lat=GRANBY[0], lon=GRANBY[1], coord_precision_m=2000, coordinate_confidence='medium', position_method='stated', overall_confidence='low',
    source_ids='S132; S254; S255', source_pages='S132 pp. 306-310; S254 p. 152; S255 ch. 3',
    time_basis='McCrady: he hastened to Granby and reached it two days before the day appointed, 3 Jul, so about 1 Jul; soon after daylight on 3 Jul his foragers were taken, and he pressed on at once for Orangeburg (S132 pp. 309-310; GSE26). The day he arrived is worked out, not stated. The first draft drew him 10 km away on 3 to 5 Jul',
    coordinate_basis='As SCP13 (sc-orientation): Fort Granby (S121; S134). McCrady names Granby (S132 p. 309); Gordon: the fort was also called the Congarees (S254 p. 152)',
    callout='Rawdon reaches Granby about 1 Jul with 800 foot and 60 horse, two days before Stewart was to meet him. On 3 Jul he presses on for Orangeburg.')
fix('GS-RW-11', notes='From Granby by Congaree Creek, where Lee broke the bridge (S132 p. 310)')
RTE.set('RT-GS-RW-09-10', notes='Along the traced road SC75-ROAD-NINETYSIX-CONGAREES (Mouzon 1775). McCrady: marched from Ninety Six and hastened to Granby (S132 pp. 306-309). The sources name where the force went, not its road: inferred, low (SR-21)')
RTE.set('RT-GS-RW-10-11', notes='Along the traced road SC75-ROAD-CONGAREES-ORANGEBURG (Mouzon 1775). From Granby to Orangeburg, by Congaree Creek (S132 p. 310). The sources name where the force went, not its road: inferred, low (SR-21)')

fix('GS-ST-02', source_ids='S132; S182; S255', source_pages='S132 pp. 424, 435; S182 p. 217; S255 ch. 4',
    time_basis="McCrady: Stuart moved up from Orangeburg toward McCord's Ferry and camped in the hills near the meeting of the Congaree and the Wateree, the two armies almost in sight across two rivers (S132 pp. 424, 435); he fell back from 28 Aug (GSE33, GSE36). The day he came is not in the sources read: drawn from 10 Aug",
    coordinate_basis="McCrady: camp in the hills near the confluence of the Congaree and the Wateree, near McCord's Ferry (S132 pp. 424, 435); Greene to Marion, 5 Sep, calls the enemy's ground Thomson's (S255 ch. 4). Neither the ferry nor Thomson's is placed: drawn 8 km south-west of the traced confluence (sc-1775)")

fix('GS-LE-02', source_ids='S118; S132; S148; S182; S254; S255', source_pages='S148 p. 129; S118; S132 pp. 231-232; S182 p. 110; S254 p. 151; S255 ch. 3',
    notes='From 8 May (McCrady; Coakley and Conn; Gordon). Moring has Marion and Lee arrive on 6 May (S255 ch. 3)')
fix('GS-MA-02', source_ids='S118; S132; S148; S254; S255', source_pages='S148 p. 129; S118; S132 pp. 231-232; S254 p. 151; S255 ch. 3',
    notes='From 8 May (McCrady; Coakley and Conn; Gordon). Moring has Marion and Lee arrive on 6 May (S255 ch. 3)')
fix('GS-LE-06', start_earliest='1781-06-08', start_latest='1781-06-08', show_from='', source_ids='S132; S148; S255', source_pages='S148 p. 129; S132 pp. 290, 298-299; S255 ch. 3',
    time_basis='McCrady: Lee, with the cavalry of his Legion, reached Ninety Six from Augusta on 8 Jun (S132 p. 290); on 18 Jun he took the stockade fort (pp. 298-299). Moring has the march back on 6 Jun (S255 ch. 3). The first draft showed him from 12 Jun',
    notes="The Legion's cavalry was sent off with Washington's to meet Rawdon's advance (S132 p. 290); only the stop before Ninety Six is drawn")
for pid, who in (('GS-MA-04', "Marion's brigade, with Sumter"), ('GS-SU-03', "Sumter's brigade, with Marion and Lee")):
    fix(pid, place_description='Before Biggin Church', coord_precision_m=3000, coordinate_confidence='low', overall_confidence='low', source_ids='S118; S132; S254',
        source_pages='S118; S132 pp. 330-332; S254 p. 160',
        coordinate_basis="Wikipedia's coordinate for the Biggin Church Ruins (33 12 45 N, 79 58 01 W), about 2 miles north-east of Moncks Corner, read 11 Dec 2026 (S121). The church was Coates's fortified post; the brigades lay near it, and on the 16th Sumter drew back behind a defile (S132 pp. 330-332; S254 p. 160). Where they stood is not placed, so the point is the church's and the precision is wide")
fix('GS-MA-06', source_ids='S132; S148; S254', source_pages='S148 p. 131; S132 p. 439; S254 p. 163',
    notes='30 Aug (Coakley and Conn) or 31 Aug (McCrady): GRH20. Gordon gives 13 Aug (S254 p. 163), a third day')
fix('GS-MA-07', start_earliest='1781-09-05', start_latest='1781-09-05', end_earliest='1781-09-05', end_latest='1781-09-05',
    place_description="Laurens's plantation, seventeen miles above the Eutaws", lat=LAURENS[0], lon=LAURENS[1], coord_precision_m=8000,
    coordinate_basis="Johnson and McCrady: Henry Laurens's plantation, seventeen miles above the enemy (S182 p. 218; S132 p. 440). Drawn seventeen miles (27.4 km) from Eutaw Springs on the straight line toward Motte's, the way Greene came; the plantation is not placed",
    source_pages='S182 pp. 218-219; S132 pp. 440-441',
    time_basis="The order to Marion is dated 4 Sep; on the 5th he was waiting for the army at Laurens's plantation, and Greene found him there (S182 pp. 218-219; S132 pp. 440-441). The first draft had him join at Burdell's on 7 Sep, which the audit found wrong",
    callout="Marion, back from Parker's Ferry, waits for Greene at Laurens's plantation on 5 Sep and joins him there.")
TRK.set(('greene-sc-1781', 'GS-MA'), end_text="Marion's brigade joins Greene's army at Laurens's plantation on 5 Sep and marches with it to the battle.")
fix('GS-SU-01', source_pages='S148 p. 129; S118; S132 p. 229; S254 p. 152')
POS.set('GS-SU-01', source_ids='S118; S132; S148; S254')

rows_of('GB-SA', 'greene-operational-brief', ['GB-SA-01', 'GB-SA-01B', 'GB-SA-02', 'GB-SA-P1', 'GB-SA-P2'])
rows_of('GB-LE', 'greene-operational-brief', ['GB-LE-01', 'GB-LE-01B', 'GB-LE-02'])
rows_of('GS-GR', 'greene-sc-1781', ['GS-GR-%02d' % i for i in (1, 2, 3)] + ['GS-GR-03B', 'GS-GR-03C'] + ['GS-GR-%02d' % i for i in range(4, 12)] + ['GS-GR-11B', 'GS-GR-12', 'GS-GR-13', 'GS-GR-14'])

# ---------------------------------------------------------------- the leg texts that named a corrected fact
def reword(pb, frm, old, new_):
    k = [i for i, r in enumerate(SUM.rows) if r[SUM.head.index('playback_id')] == pb and r[SUM.head.index('from')] == frm and r[SUM.head.index('kind')] == 'leg']
    assert len(k) == 1, (pb, frm, k); c = SUM.head.index('text'); assert old in SUM.rows[k[0]][c], old; SUM.rows[k[0]][c] = SUM.rows[k[0]][c].replace(old, new_)
reword('greene-sc-1781', '1781-04-25', "he withdrew to Saunders' Creek; the British held the field and went back to Camden.",
       "he withdrew to Saunders' Creek and, on 27 Apr, to Rugeley's Mill; the British held the field and went back to Camden.")
reword('greene-sc-1781', '1781-08-22', '(31 Aug in one source)', '(31 Aug in one source, 13 Aug in another)')
reword('greene-sc-1781', '1781-08-22', "Greene marched on 5 Sep and camped at Burdell's Tavern, seven miles from the Eutaws, on 7 Sep.",
       "On 5 Sep Greene met Marion at Laurens's plantation, seventeen miles above the Eutaws, and on 7 Sep he camped at Burdell's Tavern, seven miles from them.")

data_io.save()
print('Session 6 fixes written. Now: python3 tools/data_io.py; python3 tools/export_battles.py; python3 tools/build.py; the checks.')
