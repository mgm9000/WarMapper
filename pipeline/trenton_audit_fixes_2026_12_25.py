"""Trenton in four views: the fixes of the Prompt 6 audit (claude/trenton-four-views-p6-outcome.md; D-490 to D-495).
Morgan, 25 Dec 2026, 20:34 PT: "1. FIx these issues  2. agree with the change."

Rows only, found by id; safe to run twice. No unit position moves. It touches the pages trenton-lead-up-1776, trenton-aftermath-1777 and, by his yes,
one sentence and one note of the Trenton battle page (TE09, TE17).

  python3 pipeline/trenton_audit_fixes_2026_12_25.py
"""
import json, math, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import data_io
RW = 'Revolutionary War'
T = lambda s: data_io.table(RW, s)
YES = 'Audited by Claude (Opus), Prompt 6, 25 Dec 2026 (%s). Morgan, 25 Dec 2026, on the audit\'s corrections: "FIx these issues"'

ROADS = {f['properties']['id']: f['geometry']['coordinates'] for f in json.load(open(os.path.join(ROOT, 'data/recon/nj-1776.geojson'), encoding='utf-8'))['features']
         if f['geometry']['type'] == 'LineString'}
KX, KY = 111320 * math.cos(math.radians(40.3)), 110950
dist = lambda a, b: math.hypot((a[0] - b[0]) * KX, (a[1] - b[1]) * KY)
R = lambda *a: ['NJ76-' + x for x in a]


def joined(ids, a, b):
    """The roads in order, each cut where the next leaves it, from the point nearest `a` to the point nearest `b` ([lon, lat])."""
    out, here = [], a
    for n, fid in enumerate(ids):
        L = ROADS[fid]
        if n + 1 < len(ids):
            M = ROADS[ids[n + 1]]; _, j = min((min(dist(p, q) for q in M), k) for k, p in enumerate(L))
        else: j = min(range(len(L)), key=lambda k: dist(L[k], b))
        i = min(range(len(L)), key=lambda k: dist(L[k], here))
        out += L[i:j + 1] if i <= j else L[j:i + 1][::-1]; here = out[-1]
    return out


def thin(L, tol):
    """Fewer points, none of the line more than `tol` metres off (Douglas-Peucker)"""
    if len(L) < 3: return L
    a, b = L[0], L[-1]; ax, ay, bx, by = a[0] * KX, a[1] * KY, b[0] * KX, b[1] * KY; n = math.hypot(bx - ax, by - ay) or 1
    d, k = max((abs((bx - ax) * (ay - p[1] * KY) - (ax - p[0] * KX) * (by - ay)) / n, i) for i, p in enumerate(L[1:-1], 1))
    return thin(L[:k + 1], tol)[:-1] + thin(L[k:], tol) if d > tol else [a, b]


text = lambda L: '; '.join('%s, %s' % (round(p[1], 5), round(p[0], 5)) for p in L)
at = lambda pid: [float(T('Positions').get(pid, 'lon')), float(T('Positions').get(pid, 'lat'))]

# ---- A1, B1, B2, C3, C6 (D-490): every march on the New Jersey map's roads
ROUTES = T('Routes')
RIVER = R('T-ROAD-FERRY', 'T-ROAD-RIVER-N', 'T-ROAD-RIVER-M', 'T-ROAD-RIVER-S')
LOW = " The road is drawn from the New Jersey map; that the force took it is inferred: low."
POST = 'The post road (S59 pp. 19-20, 55), as the New Jersey map draws it (Erskine).'
ALONG = {   # route: (roads for along_recon, confidence, note)
    'TL-DO-01-TL-DO-02': (R('ROAD-RISING-SUN', 'ROAD-BLACK-HORSE'), 'low', 'Bordentown to Black Horse.' + LOW),
    'TL-DO-02-TL-DO-03': (R('ROAD-BLACK-HORSE-2', 'ROAD-MOUNT-HOLLY'), 'low', 'Black Horse to Mount Holly.' + LOW),
    'TL-42-01-TL-42-02': (R('ROAD-BLACK-HORSE-2', 'ROAD-MOUNT-HOLLY'), 'low', 'With Donop, on 23 Dec.' + LOW),
    'TA-WA-01-TA-WA-02': (RIVER, 'medium', 'Back by the River road, nine miles, to where the boats lay (S21 p. 207). The bend by Bear Tavern to the ferry is the way they came.'),
    'TA-WA-02-TA-WA-03': (R('T-ROAD-NEWTOWN'), 'low', "McKonkey's Ferry to Newtown." + LOW),
    'TA-WA-03-TA-WA-04': (R('T-ROAD-NEWTOWN'), 'low', "Newtown to McKonkey's Ferry." + LOW),
    'TA-WA-04-TA-WA-05': (RIVER, 'low', 'By Bear Tavern and the River road, as on 26 Dec.' + LOW),
    'TA-WA-06-TA-WA-07': (R('ROAD-NIGHT'), 'low', "The back road: the Sandtown road, past Sandtown, over Miry Run, the Quaker Bridge road and the Quaker road to Stony Brook (S21 pp. 275-278; S59 pp. 62-64; "
                          "S273 PDF 383-389). It follows the New Jersey map's line, which rests on the markers of 1914 (S280): inferred, low (D-480). No map of the time that was read shows it."),
    'TA-CA-02-TA-CA-03': (R('ROAD-BURLINGTON'), 'low', "The River road by Crooked Billet and White Hill (S21 p. 242). The source names the road; its line on the New Jersey map is rated low."),
    'TA-CA-03-TA-CA-04': (R('ROAD-BORDENTOWN-CROSSWICKS'), 'low', 'Bordentown to Crosswicks.' + LOW),
    # the first road only leads the join in from Crosswicks: the cut starts at the town
    'TA-DO-01-TA-DO-02': (R('ROAD-BORDENTOWN-CROSSWICKS', 'ROAD-CHESTERFIELD', 'ROAD-BLACK-HORSE', 'ROAD-BLACK-HORSE-2', 'ROAD-MOUNT-HOLLY'), 'low', 'By Black Horse (S21 pp. 234, 399).' + LOW),
    'TA-DO-02-TA-DO-03': (R('ROAD-ALLENTOWN'), 'low', 'Crosswicks to Allentown.' + LOW),
    'TA-DO-03-TA-DO-04': (R('ROAD-ALLENTOWN-PRINCETON'), 'low', 'The direct road from Allentown to Princeton (S21 p. 236). Ewald went by Kingston (S275 p. 44): TAH02. The line on the New Jersey map is rated low.'),
    'TA-CO-01-TA-CO-02': (R('ROAD-POST-BRUNSWICK'), 'medium', POST), 'TA-CO-02-TA-CO-03': (R('ROAD-POST-PRINCETON'), 'medium', POST),
    'TA-CO-03-TA-CO-04': (R('T-ROAD-PRINCETON'), 'medium', POST), 'TA-CO-04-TA-CO-05': (R('T-ROAD-PRINCETON', 'ROAD-POST-PRINCETON'), 'medium', POST),
    'TA-CO-05-TA-CO-06': (R('ROAD-POST-BRUNSWICK'), 'medium', POST), 'TA-LS-01-TA-LS-02': (R('ROAD-POST-PRINCETON'), 'medium', POST),
    'TA-LS-02-TA-LS-03': (R('ROAD-POST-PRINCETON'), 'low', POST + ' How far he came back is not stated: low.'),
    'TA-MA-01-TA-MA-02': (R('ROAD-POST-PRINCETON'), 'low', 'Out by the post road towards Maidenhead (S21 p. 280), then into the field.'),
    'TA-MA-02-TA-MA-03': (R('ROAD-POST-PRINCETON'), 'low', 'By the post road to Maidenhead.' + LOW)}
for k, (ids, conf, note) in ALONG.items():
    ROUTES.set('RT-' + k, **{'along_recon': '; '.join(ids), 'waypoints (lat, lon; ...)': '', 'confidence': conf, 'notes': note, 'route_method': 'road'})
CUT = {     # one road leaves another between its ends: the exporter joins whole roads, so the way is cut here and written as points
    'TA-WA-07-TA-WA-08': (R('ROAD-POST-BRUNSWICK', 'ROAD-MARCH-MILLSTONE'), "By Princeton and the post road to Kingston, then along the Millstone River (S21 pp. 296, 300-301). The crossing, under Rocky Hill or at Griggstown: TAH12."),
    'TA-WA-08-TA-WA-09': (R('ROAD-SOMERSET-VANVEGHTEN', 'ROAD-RARITAN', 'ROAD-PLUCKEMIN'), "Somerset Court House, over the Raritan, to Pluckemin (S21 pp. 300-303)."),
    'TA-WA-09-TA-WA-10': (R('ROAD-BEDMINSTER', 'ROAD-VEALTOWN'), "By Bedminster and Vealtown, the road the New Jersey map draws. Ewald, second-hand, names Basking Ridge (S275 p. 50), about 2 km off this road."),
    'TA-CA-04-TA-CA-05': (R('ROAD-CROSSWICKS', 'ROAD-BORDENTOWN', 'T-ROAD-BORDENTOWN'), "The White Horse road, over Doctor's Creek (S21 p. 254)."),}
for k, (ids, note) in CUT.items():
    a, b = at(k[:8]), at(k[9:]); L = [a] + thin(joined(ids, a, b), 25) + [b]
    ROUTES.set('RT-' + k, **{'waypoints (lat, lon; ...)': text(L), 'confidence': 'low', 'route_method': 'road', 'notes': note + ' Points cut from the New Jersey map, roads %s: inferred, low.' % ', '.join(ids)})
ROUTES.set('RT-TA-WA-09-TA-WA-10', source_ids='S21; S59; S275')

# ---- B4: the three ways to the plan arrows are not marches; the arrows take their bends from Positions `via`
for k in ('TL-WA-02-TL-WA-P1', 'TL-EW-01-TL-EW-P1', 'TL-CA-01-TL-CA-P1'):
    if ROUTES.has('RT-' + k): ROUTES.remove('RT-' + k)

# ---- A3 (D-492): Washington's plan, one head on each road from Birmingham. TL-WA-P1 is the upper road (Greene's column, and Washington with it), TL-WA-P2 the River road (Sullivan's)
P = T('Positions')
START = R('T-ROAD-FERRY', 'T-ROAD-RIVER-N'); TOWN = at('TL-WA-P1'); FERRY = at('TL-WA-02')
upper = thin(joined(START + R('T-ROAD-GREENE', 'T-ROAD-PENN-S'), FERRY, TOWN), 120); lower = thin(joined(START + R('T-ROAD-RIVER-M', 'T-ROAD-RIVER-S'), FERRY, TOWN), 120)
FIRST = [-74.84043, 40.2908]   # the arrows keep their first bend as Morgan has seen it: tracing the hook of the road by Bear Tavern puts them across the name McKonkey's Ferry
upper, lower = ([FIRST] + [q for q in L if q[1] < FIRST[1] - 0.004] for L in (upper, lower))
SAY = "Washington's plan: 2,400 men over the river by midnight, then two columns from Birmingham, both at Trenton by 05:00, before light. %s (They were three hours late.)"
P.set('TL-WA-P1', via=text(upper), source_ids='S20; S21; S59', source_pages='S21 pp. 113-115, 217, 342; S59 p. 44', callout=SAY % 'He goes with Greene, by the upper road.', review_status=YES % 'D-492',
      notes="A plan, not a march. The upper column, by the Pennington road (orders of 25 Dec, S21 p. 114). Washington rode with it (S59 p. 44). Its road from Birmingham is rated low on the map. "
            "What happened stands in the callout's last sentence and on the next pages.")
if not P.has('TL-WA-P2'): P.add({**P.get('TL-WA-P1'), 'pos_id': 'TL-WA-P2'})
P.set('TL-WA-P2', via=text(lower), source_ids='S20; S21', source_pages='S21 pp. 113-115, 217, 342', callout=SAY % 'Sullivan goes by the River road.', review_status=YES % 'D-492',
      notes='A plan, not a march. The lower column, by the River road (orders of 25 Dec, S21 p. 114).')
T('Tracks').set(('trenton-lead-up-1776', 'TL-WA2'), rows='TL-WA-02; TL-WA-P1; TL-WA-P2')
V = T('View lines')
def line(page, view, order, **c): V.set((page, view, order), **c)
line('trenton-lead-up-1776', '2', '6', tie='TL-WA-P1')   # one line, one tie: the player brings the force's other plan on with it

# ---- A2, B3, B6, C2, C4, C5, C7, C8 (D-491, D-494): who held each place
C = T('Control')
C.set('TAF05', **{'from': '1777-01-03 10:00', 'basis': 'Taken after the battle, about ten; Washington left about eleven', 'source_ids': 'S59; S276', 'notes': 'S59 pp. 67-69; S276 PDF 676', 'review_status': YES % 'D-491'})
for i, frm, by, basis, src, notes in (
    ('TAF14', '1777-01-03 12:00', 'CR', "Cornwallis's army came in behind Washington and stood in the town until dusk", 'S276; S275', 'S276 PDF 677-678; S275 p. 50. The hours are inferred from TA-CO-05'),
    ('TAF15', '1777-01-03 17:00', 'US', 'Cornwallis marched for Brunswick at dusk and no British garrison was left', 'S276; S21; S59', 'S276 PDF 678; S21 p. 462 (Washington, 5 Jan: he hears that no men are left at Trenton or Princeton); S59 p. 70')):
    row = {**C.get('TAF05'), 'control_id': i, 'from': frm, 'held_by': by, 'basis': basis, 'source_ids': src, 'notes': notes, 'method': 'inferred', 'confidence': 'medium'}
    C.set(i, **{k: v for k, v in row.items() if k != 'control_id'}) if C.has(i) else C.add(row)
C.set('TAF03', **{'from': '1777-01-03 12:00', 'basis': 'Cornwallis marched out that morning, back to Princeton, and the British did not return', 'source_ids': 'S21; S59; S148', 'notes': 'S21 pp. 287-288, 296, 462; S59 p. 70; S148 p. 104. The hour is inferred', 'review_status': YES % 'D-491'})
def hold(i, **c): C.set(i, review_status=YES % 'D-494', **c)
hold('TAF01', notes='S20 (S21 pp. 217-219); S59 pp. 49-53')
hold('TAF04', event_id='TAE09', notes="S59 p. 30. Leslie's from 14 Dec (TLF07 is the first British hold, 7 Dec). The tie to TAE09, of 28 Dec, is only what the connection rule asks for: it did not make the town British")
hold('TAF07', notes='S21 pp. 241-242, 429; S59 pp. 51-52; TAH04')
hold('TAF11', basis='American throughout: militia, with Continental regiments in December', confidence='medium')
hold('TAF12', confidence='medium'); hold('TAF13', confidence='medium')
hold('TLF02', source_ids='S276; S277; S281', notes='S276 PDF 624; S277 pp. 365-366 n.; S281 p. 89; TLH03')
hold('TLF08', source_ids='S59; S21', notes='S59 pp. 28-29; S21 p. 327')

# ---- A4, C8: the clashes
K = T('Clashes')
def clash(i, **c): K.set(i, review_status=YES % 'D-494', **c)
clash('TLC02', result='General Lee is taken after a short fight; two of his guard are killed', source_ids='S59; S21; S276; S148', notes='S59 p. 30; S21 pp. 55-56, 328; S276 PDF 619-621 (at least two dead); S148 p. 104 (two killed, two wounded). The hour: about ten (S276) or eleven (S21).')
clash('TLC01', notes='S148 p. 103; S276 PDF 567; S59 p. 25')
clash('TLC03', notes='The battle ahead at the end of View 2. S20 (S21 pp. 217-219)')
clash('TAC00', notes='S20 (S21 p. 218); S59 p. 49. The battle of the page before. It shares its place with Second Trenton: draw it only until number 5.')

# ---- A7, B5, C2, C8: the events
E = T('Events')
E.set('TLE03', source_ids='S276; S273; S277; S281', notes='S276 PDF 624; S273 PDF 176; S277 pp. 365-366 n.; S281 p. 89')
E.set('TLE06', notes='S20 (S21 pp. 217-219)'); E.set('TAE00', notes='S20 (S21 pp. 217-219); S59 pp. 45-49')
E.set('TAE01', notes='S59 pp. 49-50 (896 prisoners); S20 (S21 pp. 218-219: 23 officers and 886 men); S21 p. 428 (919)')
E.set('TAE03', summary='The army crosses again, by several ferries and over the ice. Half or more of the men whose time was up stay for a bounty of ten dollars.',
      notes='S59 pp. 53-54; S273 PDF 326-327; S21 p. 435 (Washington: "half or a greater proportion")')
E.set('TAE04', notes='S59 pp. 55-58; S21 pp. 257-262; S273 PDF 357-361')
E.set('TAE05', notes='S59 pp. 60-61; S21 pp. 264-268; S273 PDF 363-371. Washington himself wrote only that they halted (S21 p. 461): TAH01')
E.set('TAE06', time_earliest='1777-01-03 00:00', notes='S59 pp. 61-64; S21 pp. 273-278, 461; S273 PDF 383-389')
E.set('TAE07', notes='S59 pp. 64-69; S21 pp. 280-291; S273 PDF 391-407; S148 p. 104')
# the Trenton battle page itself, by his yes (A5 and C1)
E.set('TE09', source_ids='S21; S36; S59; S273', summary="The Rall regiment's two guns are lost on King Street, just north of the headquarters. Some accounts have the Hessians win the guns back for a moment, then lose them again.",
      notes='D-478, D-493. Once: S21 p. 164. Lost, won back and lost again: S59 p. 47; S273 PDF 304-305. TC20')
E.set('TE17', notes='D-474 (Morgan, 24 Dec 2026: "Yes, add it"). Washington\'s letter of 27 Dec, as sent, speaks of one body of troops and names no unit (S20; printed in S21, p. 218). The two units are named in a passage struck out of its draft (S20, editors\' note 7; '
      'S273 PDF 303, 719) and in S59 p. 48. S21 p. 163: both brigades were sent up the road from the start (TC19). Time inferred from the order of events: after the regiments form east of the town (TE10), before the counterattack (TE11).')

# ---- C8: positions
P.set('TL-CA-01', source_pages='S59 p. 37; S20 (S21 p. 218); S21 pp. 75, 311, 423')
P.set('TA-WA-01', source_pages='S59 pp. 49-50; S20 (S21 pp. 218-219)')
P.set('TA-WA-07', source_pages='S59 pp. 64-67; S21 pp. 278-290; S273 PDF 391-407')
P.set('TL-RA-01', source_ids='S59; S21; S273')

# ---- A6: the pane of View 2; D-495: View 1's opening line; C2: its line 3
S = T('Summaries')
OLD = 'If it went well he meant to push on; he named the posts below Trenton, and Princeton and Brunswick were spoken of.'
NEW = 'If it went well, he wrote, they might push on. Stryker gives Princeton and Brunswick as the next aims.'
key = ('trenton-lead-up-1776', 'view', '1776-12-14', '1776-12-26'); now = S.get(key, 'text')
assert OLD in now or NEW in now, 'the pane text of View 2 is not as the audit read it'
S.set(key, text=now.replace(OLD, NEW))
line('trenton-lead-up-1776', '1', '1', text='The British have taken New York and a chain of towns across New Jersey.', source_ids='S148; S59; S273', notes='Pages: S148 p. 103; S59 pp. 24-31, 34 (a "narrow corridor"); S273 PDF 230. D-495',
     **{'how written': 'Changed after the Prompt 6 audit; Morgan, 25 Dec 2026, 20:34 PT: "agree with the change."'})
line('trenton-lead-up-1776', '1', '4', source_ids='S276; S277; S281', notes='Pages: S276 PDF 624; S277 pp. 365-366 n.; S281 p. 89')

# ---- A5, C4 and the two conflicts not on record
H = T('Hypotheses')
HEAD = ('hypothesis_id', 'battle_id', 'question', 'reading_a', 'reading_b', 'evidence_for', 'evidence_against', 'adopted_reading', 'adopted_because', 'confidence', 'status', 'decided_by', 'decided_on', 'rows', 'source_ids')
P6 = 'proposed by Claude (Opus), 25 Dec 2026'
for row in (
    ('TC19', 'TREN', 'When was the road to Princeton closed?', 'From the start: two brigades were sent up it as the fight began', "When the Hessians made for it, and Hand's and Haussegger's men were thrown across",
     'S21 pp. 114, 163', 'S21 p. 218 (Washington, 27 Dec); S59 p. 48; S273 PDF 303, 719', 'Both: T28 and T29 stand as they are; the event TE17 is at B', 'Washington says what he saw and did. The rows already show the brigades there early', 'medium',
     'Proposed reading, for his yes', 'proposed by Claude (Opus), 24 Dec 2026', '', 'TE17; T28; T29', 'S20; S21; S59; S273'),
    ('TC20', 'TREN', 'Were the Hessian guns on King Street taken once or twice?', 'Once: Capt. Washington and Lt. Monroe rushed them', "Twice: lost, won back in Rall's counterattack, lost again",
     'S21 p. 164; S20: they already had the artillery before the Hessians made for the Princeton road', 'S273 PDF 304-305 and notes; S59 p. 47: briefly recovered', 'A is drawn; B in the pane',
     "The approved order (guns lost before the move east) is A's, and B agrees with it for the first loss", 'medium', 'Decided', 'Morgan', '2026-12-25', 'T34; T35; TE09', 'S20; S21; S59; S273'),
    ('TLH13', '', 'Where was Ewing to cross?', 'At Trenton Ferry', "At Bond's Ferry, two miles below", 'S20 (S21 p. 218); S59 p. 39', "S21 pp. 231-232: Stryker's argument from the ground", 'A: Trenton Ferry', 'Washington names it the next day',
     'medium', 'Proposed reading, for his yes', P6, '', 'TL-EW-P1; TL-EW-01', 'S20; S59; S21'),
    ('TAH12', '', 'Where did the army cross the Millstone after Princeton?', 'At Griggstown', 'At the bridge under Rocky Hill', 'S276 PDF 676; the markers of the 20th century (S290)', "S21 p. 296: Howe's report", 'A: the New Jersey map follows it',
     'The road along the river is the same but for 4 km; the map had to take one', 'low', 'Proposed reading, for his yes', P6, '', 'RT-TA-WA-07-TA-WA-08', 'S276; S290; S21')):
    d = dict(zip(HEAD, row)); k = d.pop('hypothesis_id')
    H.set(k, **{a: b for a, b in d.items() if b}) if H.has(k) else H.add({'hypothesis_id': k, **{a: b for a, b in d.items() if b}})
H.set('TAH04', rows='TA-CA-03; TAF07', evidence_for='S21 p. 429: Washington on the 29th has him there the day before; S21 p. 241: Cadwalader, 27 Dec, will march for Bordentown at four the next morning')
data_io.save()
print('saved; upper plan %d points, lower %d' % (len(upper), len(lower)))
