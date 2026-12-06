"""C-1 of Morgan's Chapter 2 review (5 Dec 2026): the clear fixes from the Opus audit of R-12's routes and callouts (claude/punic-wars-map-review-r12-audit.md).
Safe to run any number of times (rows are found by id; a route's lines are recomputed the same; a callout already clean is left).

  ITINERE=<itinere_roads.geojson> python3 pipeline/punic_c1_audit_fixes_2026_12_05.py
  python3 tools/export_battles.py && python3 tools/build.py

What it does:
1. ROUTES (R-4's method, SR-56, Punic Wars only; the method is the one Morgan approved on 4 Dec 2026 at 13:44 PT, and only the list of towns changes).
   The method keeps a march 4 km clear of a town the other side holds, but it read only the playback's Control rows, which list the contested
   places. Rome, Venusia, Beneventum, Luceria, Placentia, Nola, Neapolis, Cumae, Rhegium and Ariminum were never there, so Hannibal's legs passed
   through them (the audit: 21 legs within 4 km of a Roman town; RPW-T2e-HA-29 and HA-31 through Rome). For a Carthaginian force these ten
   towns, from the points the names index holds for them, are now added to the list for the day the leg sets out (Rome and the colonies of Italy
   held by Rome in these years; Placentia from its colony of 218). Nothing is written to the Control sheets: no mark is added to any page.
   RPW-T2h-MG-04 (Mago, Gades to Minorca, 1,189 km) goes back to kind `sea`: R-12 had set `strait`, which lets the whole leg lie 1.5 km over
   land (the audit); the Gibraltar near-miss is left to the method and, if the naval check still finds it, to a waypoint at mid-strait.
2. BASIS TEXT. RPW-T2h-SC-12 and -13's `keep` said the Strait of Messina is closed in the traced sea; what the method found is only that the two
   berths (Messana and Locri) are not joined by water there. The road legs' "keeps 4 km clear" now says what the line does (route_infer.py).
3. CALLOUTS (R-12's own, 11 of the 158): three with a broken bracket from a place name, five that showed a workbook id or note, two too long
   to be a callout. Each is rewritten from the row's own words; no claim, number or source is added or taken away except a workbook id.
Left alone, on purpose: the audit's doubtful legs (a fleet along an enemy coast; long coast detours; the Baecula leg; the Rhone mouth), the unit
fates, the origins, the camera plans. They are listed in claude/punic-wars-map-review-c1-outcome.md.
"""
import csv, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(ROOT, 'tools'))
import openpyxl
import route_infer as ri
import punic_r12_sweep_2026_12_05 as sw

GAZ = os.path.join(ROOT, 'data', 'WarMapper battle data', 'csv', 'Sources and notes', 'Gazetteer.csv')
WHEN = '5 Dec 2026'
# (names index id, name, first astronomical year the town is Rome's: -217 is 218 BCE)
HELD_BY_ROME = [('PN-ROMA', 'Rome', -9999), ('PN-VENUSIA', 'Venusia', -9999), ('PN-BENEVENTUM', 'Beneventum', -9999),
                ('PN-LUCERIA', 'Luceria', -9999), ('PN-PLACENTIA', 'Placentia', -217), ('PN-NOLA', 'Nola', -9999),
                ('PN-NEAPOLIS', 'Neapolis', -9999), ('PN-CUMAE', 'Cumae', -9999), ('PN-RHEGIUM', 'Rhegium', -9999),
                ('PN-ARIMINUM', 'Ariminum', -9999)]
LEAVE_ROUTES = set(sw.LEAVE)
KEEP_SEA = ('kept: P-5\'s computed path round the toe of Italy, which no book gives; the method could not join the two berths (Messana and '
            'Locri) by water on the traced sea, though other legs here do pass the strait, and a straight line would cross Calabria')

_load = ri.load


def load_with_towns():
    R, P, ctl = _load()
    gaz = {r['place_id']: r for r in csv.DictReader(open(GAZ, encoding='utf-8'))}
    wb = openpyxl.load_workbook(sw.WB, read_only=True)
    it = wb['Units'].iter_rows(values_only=True); H = next(it)
    side = {r[0]: re.sub(r'^PUN-', '', r[H.index('side_id')] or '') for r in it if r and r[0]}
    wb.close()
    towns = [(pid, name, frm, [float(gaz[pid]['lon']), float(gaz[pid]['lat'])]) for pid, name, frm in HELD_BY_ROME]

    def ctl2(r, fa):
        out = list(ctl(r, fa)); day = ri.ymd(fa.get('start_earliest'))
        if side.get(r.get('unit_id')) == 'CAR' and day:
            have = {n for _, n in out}
            out += [(xy, n) for _, n, frm, xy in towns if day[0] >= frm and n not in have]
        return out
    return R, P, ctl2


def mago_back_to_sea():
    wb = openpyxl.load_workbook(sw.WB); ws = wb['Routes']; C = sw.cols(ws); n = 0
    for i in range(2, ws.max_row + 1):
        if ws.cell(i, C['route_id']).value == 'RPW-T2h-MG-04' and ws.cell(i, C['kind']).value != 'sea':
            ws.cell(i, C['kind'], 'sea'); n += 1
    wb.save(sw.WB); print('Routes: %d leg set back to kind sea (RPW-T2h-MG-04)' % n)


GIBRALTAR_FROM, GIBRALTAR_VIA = '36.16449, -5.92163', '35.99000, -5.80000'
GIBRALTAR_NOTE = (' C-1 (%s): one waypoint added in mid-strait (35.990, -5.800): the 1.9 km grid of the method cut the corner of Cape Camarinal by 0.3 km '
                  'in the 14 km wide Strait of Gibraltar; kind stays sea.' % WHEN)


def mago_gibraltar():
    """The method's line for RPW-T2h-MG-04 nicks the Spanish shore at Cape Camarinal; one waypoint in the middle of the strait keeps it on the water."""
    wb = openpyxl.load_workbook(sw.WB); ws = wb['Routes']; C = sw.cols(ws); k = 'waypoints (lat, lon; ...)'; n = 0
    for i in range(2, ws.max_row + 1):
        if ws.cell(i, C['route_id']).value == 'RPW-T2h-MG-04':
            w = ws.cell(i, C[k]).value
            if GIBRALTAR_VIA not in w:
                assert GIBRALTAR_FROM in w, 'the line has changed: look at it'
                ws.cell(i, C[k], w.replace(GIBRALTAR_FROM, GIBRALTAR_FROM + '; ' + GIBRALTAR_VIA)); n += 1
            b = ws.cell(i, C['route_basis']).value or ''
            if GIBRALTAR_NOTE not in b: ws.cell(i, C['route_basis'], b + GIBRALTAR_NOTE)
    wb.save(sw.WB); print('Routes: %d waypoint added at Gibraltar (RPW-T2h-MG-04)' % n)


# callouts: the row's own words, minus the workbook ids and notes, with the bracket put right
CALLOUTS = {
    'T2c1-FL-03': 'Flaminius: Follows a day behind, below Cortona, with the town and its hills on his left and the lake on his right (Polybius 3.82.9).',
    'T2f-NP-05': 'Nero\'s column: Into Livius\'s camp by night, by Sena (Livy 27.46.4).',
    'T2h-SC-09': 'Scipio: To Rome with ten ships, to the mouth of the Tiber (Livy 28.38.1).',
    'T2c2-RO-02': 'Roman army: On the Flaminian Way, marching to join Flaminius, when the news of the lake reaches him; he falls back (Lazenby p. 65; Goldsworthy pp. 190-191).',
    'T2h-SC-05': 'Scipio: By forced marches to New Carthage; from there to Syphax with two ships, and back (Livy 28.17.11-18.12).',
    'T2h-SC-07': 'Scipio: New Carthage: his illness, and the mutineers from the Sucro.',
    'T2h-SC-27': 'Scipio: Joined by Masinissa at a camp no source places, he moves to the town Livy calls Naraggara and camps with water within a javelin\'s throw (Polybius 15.5.12-14; Livy 30.29.4, 30.29.9).',
    'T3a-PI-06': 'Piso: Scipio takes over Piso\'s army (Appian 115; Zonaras 9.29). Piso had been besieging a town in the interior (Appian 113), not located.',
    'T2c2-RO-09': 'Roman army: In the land of Larinum, at Calena, facing Gerunium: Polybius has Minucius bring the army here, Fabius having gone to Rome; Livy has Fabius still with it (Polybius 3.94.8-10; Livy 22.18.8).',
}
NOTE_TAG = 'R-12 (5 Dec 2026): the callout restates'


def callouts():
    wb = openpyxl.load_workbook(sw.WB); ws = wb['Positions']; C = sw.cols(ws); n = 0
    for i in range(2, ws.max_row + 1):
        pid = ws.cell(i, C['pos_id']).value
        if pid in CALLOUTS and ws.cell(i, C['callout']).value != CALLOUTS[pid]:
            if NOTE_TAG not in (ws.cell(i, C['reviewer_notes']).value or ''):
                raise SystemExit('%s: the callout is not R-12\'s; not changed' % pid)
            ws.cell(i, C['callout'], CALLOUTS[pid])
            note = ws.cell(i, C['reviewer_notes']).value or ''
            tag = 'C-1 (%s): the callout cleaned of workbook ids and notes (the audit of R-12); wording from the row itself.' % WHEN
            if tag not in note: ws.cell(i, C['reviewer_notes'], note + ' ' + tag)
            n += 1
    wb.save(sw.WB); print('Positions: %d callouts cleaned' % n)


if __name__ == '__main__':
    mago_back_to_sea()
    ri.load = load_with_towns
    sw.KEEP_SEA = KEEP_SEA
    sw.STRAITS.pop('RPW-T2h-MG-04', None)
    sw.routes(); sw.straits()
    mago_gibraltar()
    callouts()
