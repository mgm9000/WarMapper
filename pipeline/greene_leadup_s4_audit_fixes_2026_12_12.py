"""HIST 340 Greene lead-up, Session 4 (Opus, 12 Dec 2026): the audit fixes Morgan approved ("Make changes / approved").

The audit is claude/greene-lead-up-session4-audit.md in the WarMapper Project (items A1-A10, B1-B5, D1-D9). Decisions D-177 to D-179
are in claude/greene-chapter-decisions-update-lead-up-s4.md. Written against tools/data_io.py (SR-23). Run once from the repository root:
    python3 pipeline/greene_leadup_s4_audit_fixes_2026_12_12.py
It is safe to run again: each change sets a cell to its new value, and a new row is added only if its id is free.
Every page cited below was read in Session 4 (Greene Papers vol. VI by printed page; S137 from Founders Online; Moncure, Coakley and Conn,
Gordon, Davis and Ward in Morgan's folder; NCpedia, Washington to Huntington and Stevens to Jefferson on the web). Nothing is from memory.
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import data_io

B = 'Revolutionary War'; SH = 'Sources and notes'; PB = 'greene-lead-up-1780'
S4 = 'Session 4 audit (Opus), 12 Dec 2026'


def T(sheet, book=B): return data_io.table(book, sheet)


def addnote(sheet, key, text, col='notes', book=B):
    t = T(sheet, book); cur = t.get(key)[col] or ''
    if text not in cur: t.set(key, **{col: (cur + ' ' + text).strip()})


def add_if_free(sheet, keycol, row, book=B):
    t = T(sheet, book)
    try: t.get(row[keycol]); return
    except Exception: t.add(row)


P, E, V, C, CP, CL, H, S = (T('Positions'), T('Events'), T('View lines'), T('Clashes'), T('Control places'), T('Control'),
                            T('Hypotheses'), T('Summaries'))

# ---- sources (D3): two new rows
add_if_free('Sources', 'source_id', {
    'source_id': 'S256', 'title': 'Geographic Names Information System: historical feature points (Nelsons Ferry; Hicks Creek)',
    'author': 'U.S. Geological Survey', 'date': 'read 2026-12-12', 'type': 'gazetteer',
    'citation': 'GNIS feature points named in each row, read on TopoQuest (Nelsons Ferry, historical crossing, Eutawville quadrangle) and as a GNIS stream point (Hicks Creek, Marlboro County, S.C.)',
    'page verified?': 'read 12 Dec 2026', 'rights': 'U.S. government data: public domain (the reading site is not).',
    'notes': 'Coordinates only. A stream point marks one point on the stream, not the camp.', 'used_for': 'greene-lead-up-1780 places',
    'kind': 'gazetteer', 'war': 'ARW', 'rights_status': 'public domain', 'may_host': 'no', 'rights_checked': '2026-12-12'}, book=SH)
add_if_free('Sources', 'source_id', {
    'source_id': 'S257', 'title': 'Edward Stevens to Thomas Jefferson, 30 December 1780', 'author': 'Edward Stevens', 'date': '1780-12-30',
    'type': 'Primary: letter', 'citation': 'Stevens to Jefferson, "Camp Hicks Creek, So. Carolina, East side Pee Dee", 30 Dec 1780; Founders Online, The Papers of Thomas Jefferson 01-04-02-0317.',
    'url': 'https://founders.archives.gov/documents/Jefferson/01-04-02-0317',
    'rights': 'The letter is public domain; the editorial notes are cited, not copied.',
    'notes': 'Read 12 Dec 2026: the camp "on the East Side of the Pee Dee, about Two miles above the Cheraws".',
    'used_for': "Greene's camp on the Pee Dee, Dec 1780", 'kind': 'letter', 'war': 'ARW', 'rights_status': 'public domain',
    'may_host': 'no: link and cite', 'rights_checked': '2026-12-12', 'site': 'founders.archives.gov'}, book=SH)
addnote('Sources', 'S100', 'Rows that cite S100 pp. 292-293 give another printing\'s pages; in Moncure (S95) the same entries are Anderson p. 98 (Biggon Ferry 21-22 Dec, Pacolet 25 Dec) and Seymour p. 103 (Bizer\'s ferry; encamped at the Pacolet on the 25th). Noted in ' + S4 + ' (D8).', book=SH)

# ---- A1 West Point
E.set('GLE-WP', summary='Greene, in command at West Point from 8 Oct, learns on 15 Oct of Washington\'s letter of 14 Oct naming him to the southern command; he hands the post to Heath on 16 Oct and leaves the area on the morning of 21 Oct.')
addnote('Events', 'GLE-WP', 'A1 (' + S4 + '): learned 15 Oct and relinquished the post 16 Oct (editors, S244 p. 350 n. 11); 16-21 Oct he lodged at Mandeville\'s, on the east bank opposite (p. 414 n. 2); left 21 Oct (p. 413 n. 5).')
CL.set('GLF17', basis='Greene\'s post: in command from the evening of 8 Oct until he handed it to Heath on 16 Oct (he left the area on 21 Oct)')
addnote('Control', 'GLF17', 'A1 (' + S4 + '): S244 pp. 350 n. 11, 373, 413 n. 5.')
# ---- A2 View 1 line 3
V.set((PB, '1', '3'), text='**Greene**, at West Point since 8 Oct, learns on 15 Oct that he is to command in the South.')
addnote('View lines', (PB, '1', '3'), 'A2 (' + S4 + '): was "does not yet know he will go south", true only to 15 Oct; S244 p. 350 n. 11.')
# ---- A3, A4 Leslie in Virginia
E.set('GLE-LE', summary='Greene reports on 31 Oct that Leslie\'s 2,500 are landed at Portsmouth, Virginia. They leave the town by 17 Nov for Hampton Road and leave the bay about 22 Nov, for the Cape Fear and then Charleston.')
addnote('Events', 'GLE-LE', 'A3 (' + S4 + '): 31 Oct is the date of Greene\'s report, not of the landing (S244 p. 448); evacuated and in Hampton Road by the 17th (p. 486); left the bay 22 Nov (p. 490 n. 2; p. 450 n. 5 has instructions of 23 Nov), to the Cape Fear and Charleston (p. 450 n. 5).')
addnote('Positions', 'GL-LE-01', 'A4/B4 (' + S4 + '): the place is stated; the window is inferred. The end (16 Nov) is kept: by the 17th they had left the town for Hampton Road (p. 486). They left the bay about 22 Nov (p. 490 n. 2; p. 450 n. 5: after instructions of 23 Nov): not drawn.')
# ---- A5 Leslie at Charleston
P.set('GL-LE-02', source_pages='S137 ("arrived off Charlestown bar the 14th"); S148 p. 73. Other readings: S244 p. 450 n. 5 (editors: arrived at Charleston 16 Dec); S95 p. 26 (Moncure: landed 14 Dec)')
addnote('Positions', 'GL-LE-02', 'A5 (' + S4 + '): S244 p. 450 n. 5 and S95 p. 26 are other readings (GRH28, GRH37), not support for 14 Dec off the bar.')
H.set('GRH28', reading_c='16 Dec (editors, S244 p. 450 n. 5: "arriving on 16 December"); 14 Dec (Moncure, S95 p. 26: landed 14 Dec)',
      evidence_against='Williams to Morgan, 30 Dec, passing on Marion: landed the 20th (S95 p. 164). The editors give arrival on 16 Dec (S244 p. 450 n. 5); Moncure says landed 14 Dec (S95 p. 26), against Greene\'s "arrived off Charlestown bar the 14th" (S137)',
      source_ids='S137; S95; S244')
H.set('GRH37', evidence_against='Gordon (S254 p. 128): 1,500 arrived 8 Jan and marched inland at once. Greene to Morgan, 29 Dec (S95 p. 163): Leslie\'s force "about two thousand, perhaps something less". The editors: arrived at Charleston 16 Dec (S244 p. 450 n. 5)',
      source_ids='S137; S95; S148; S92; S254; S244')
addnote('Hypotheses', 'GRH37', 'Readings added in ' + S4 + ' (A5).', col='history')
addnote('Hypotheses', 'GRH28', 'Readings added in ' + S4 + ' (A5).', col='history')
# ---- A6, A9 View 4 lines 5 and 4
V.set((PB, '4', '5'), text='12 Dec, to Sumter: he had proposed attacking Cornwallis at Winnsboro; Smallwood and Morgan called it impracticable. The stripped country forces a new position.',
      source_ids='S244; S150; S137')
addnote('View lines', (PB, '4', '5'), 'A6 (' + S4 + '): the 12 Dec letter reports a proposal already made (p. 563). The last sentence: S137 (the country "too much exhausted") and S244 p. 588 (editors, paraphrased).')
V.set((PB, '4', '4'), text='7 Dec, Charlotte: the country is stripped, so "it must be by moving to the provisions". As little as possible is to be risked until he has a more permanent force.')
addnote('View lines', (PB, '4', '4'), 'A9 (' + S4 + '): to the N.C. Board of War, 7 Dec: "as little should be put to the hazard as possible ... untill we have a more permanent force" (p. 549).')
# ---- A10 View 3 line 7
V.set((PB, '3', '7'), text='**Salisbury**, 1 Dec: he orders the Yadkin surveyed for supply boats; Carrington is already on the Dan.')
addnote('View lines', (PB, '3', '7'), 'A10 (' + S4 + '): Carrington exploring the Dan (p. 512), ordered before Hillsborough (p. 487 n. 6).')
# ---- A7 Charlotte
C.set('GLC-CH', disputed='yes', other_won_by='indecisive', other_source_ids='S113',
      other_reading='NCpedia (S113): not decisive; the outnumbered Americans repelled several charges and withdrew in good order. Coakley and Conn (S148 p. 124): Cornwallis occupied the town "not until after some skirmishing".')
addnote('Clashes', 'GLC-CH', 'A7 (' + S4 + '): drawn for the British, who took the town; NCpedia\'s reading recorded as the other. Morgan approved the audit list 12 Dec 2026 (D-178).')
# ---- A8 GL-SA-03 note
t = P.get('GL-SA-03')['notes']
P.set('GL-SA-03', notes=t.replace('End 20 Dec: "The army marches for Haley\'s Ferry this morning" (p. 603, calendared).',
                                  'End 20 Dec: the editors\' calendar of Greene to Mazaret: the army marches for Haley\'s Ferry "this morning" (p. 603).'))
# ---- B1-B5 ratings
P.set('GL-GR-00', position_method='inferred')
addnote('Positions', 'GL-GR-00', 'B1 (' + S4 + '): inferred, a picture row (D-164). Stated only to 21 Oct; from 27 Oct he was in Philadelphia (p. 436).')
P.set('GL-MA-02', position_method='inferred')
addnote('Positions', 'GL-MA-02', 'B2 (' + S4 + '): inferred: Marion names neither the place nor the day (GRH30, low); the marker says "according to tradition".')
P.set('GL-LE-04', position_method='inferred')
addnote('Positions', 'GL-LE-04', 'B3 (' + S4 + '): stated for 24 Dec only (S137 PS); from 25 Dec inferred. Greene to Morgan, 29 Dec: "on his way to Camden" (S95 p. 163).')
P.set('GL-CL-01', source_pages='S148 p. 70 (Clinton returned to New York after Charleston); S244 p. 470')
addnote('Positions', 'GL-CL-01', 'B5 (' + S4 + '): S148 p. 77 (Virginia, 1781) replaced by p. 70.')
# ---- D1 Augusta
CL.set('GLF13', notes='S148 p. 74 (Greene: "his posts at Ninety-Six and Augusta"); S148 p. 70 (the line of posts up the Savannah River); S244 p. 543. D1 (' + S4 + '): pp. 70 and 543 do not name Augusta; p. 74 does.')
# ---- D2 Charlotte place
CP.set('GLP24', source_ids='S135; S244')
# ---- D3 coordinate sources
for pid in ('GL-SA-04', 'GL-SA-P1'):
    r = P.get(pid)
    P.set(pid, coord_source='S122', coordinate_basis=r['coordinate_basis'].replace('Not a source id of the data: a gazetteer point', 'HMdb is S122. A gazetteer point'))
CP.set('GLP31', coord_source='S256', source_ids='S256; S244')
P.set('GL-SA-05', coord_source='S256', source_ids='S137; S95; S257',
      source_pages='S137 (arrived the 26th; camp at the Cheraws, east side of the Pee Dee); S95 p. 164 (Williams, 30 Dec, dateline Camp Hicks\'s Creek); S257 (Stevens, 30 Dec: "about Two miles above the Cheraws")')
# ---- D4 stale notes
P.set('GL-SA-05', notes='Drawn at the GNIS point for Hicks Creek (S256), 3 km: the camp lay on the east side of the Pee Dee about two miles above the Cheraws (S257). Note rewritten in ' + S4 + ' (D4).')
t = P.get('GL-SA-04')['notes']
P.set('GL-SA-04', notes=t.replace('No coordinates in the data: take Haley\'s Ferry from a gazetteer (GNIS) when loading, never from memory. ', ''))
t = CL.get('GLF15')['notes']
CL.set('GLF15', notes=t.replace('Place: 33.5, -80.4 at 8 km, as clash SCC29.', 'Place: GLP31 (GNIS, S256).'))
t = C.get('GLC-38')['notes']
C.set('GLC-38', notes=t.replace('30 Dec 1780 kept:', 'SCC38 keeps 30 Dec 1780:'))
# ---- D5 pages on Morgan's rows
P.set('GL-MO-02', source_pages='S100 p. 292 ("Bizer\'s"; in S95: Anderson p. 98, Seymour p. 103); S95 p. 173 (Cornwallis to Tarleton, 26 Dec); S92 p. 752; S244 p. 593 n. 2 (Bigger\'s Ferry)')
P.set('GL-MO-03', source_pages='S100 pp. 292-293 (in S95: Anderson p. 98, Seymour p. 103); S95 pp. 24, 164-165 (Morgan, 31 Dec: arrived the 25th); S92 p. 752')
# ---- D6 Davis page in pane 4
k = (PB, 'view', '1780-12-02', '1780-12-31')
S.set(k, text=S.get(k)['text'].replace('(S150 p. 61)', '(S150 p. 60)'))
# ---- D7 control rows
CL.set('GLF18', **{'from': '1780-10-08'})
addnote('Control', 'GLF18', 'D7 (' + S4 + '): from 8 Oct, as its basis; Washington broke up the camp on 27 Nov (S247); the country stays American.')
add_if_free('Control', 'control_id', {'control_id': 'GLF20', 'cplace_id': 'GLP34', 'from': '1780-11-17', 'held_by': 'US',
    'basis': 'Leslie evacuated the town and lay in Hampton Road by the 17th (Greene, 19 Nov)', 'event_id': 'GLE-LE', 'method': 'inferred',
    'confidence': 'low', 'source_ids': 'S244', 'notes': 'S244 pp. 486, 490 n. 2. D7 (' + S4 + '): ends GLF19; not drawn.',
    'review_status': 'Draft: ' + S4 + '; Morgan approved the audit list'})
# ---- D9 Morgan's strength
H.set('GRH33', reading_a='320 light infantry, 200 Virginia militia, about 80 horse (editors); Ward: "from 60 to 100" dragoons (S92 p. 751)')
data_io.save()
print('done')
