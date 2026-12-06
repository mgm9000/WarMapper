"""D-74 of the Punic Wars open items (Morgan, 5 Dec 2026): Paestum gets a point in the names index, and a Carthaginian march keeps clear of it.
Safe to run any number of times (the Gazetteer row and the two Name forms rows are found by id; the routes are recomputed the same).

  ITINERE=<itinere_roads.geojson> python3 pipeline/punic_d74_paestum_2026_12_05.py
  python3 tools/export_battles.py && python3 tools/build.py

Why. C-1 (5 Dec 2026) added ten Roman-held towns to the list a Carthaginian march keeps 4 km clear of, and reported that Paestum had no point in the
names index, so it could not be added. Morgan asked for the point to be looked up on the web. Pleiades has it: place 442733, "Poseidonia/Paestum",
representative point 40.4208483394 N, 15.0050786006 E (read from the place's own page on 5 Dec 2026; the Pleiades datasets file is not reachable from the
workspace, as on 30 Nov 2026). Paestum was a Latin colony of Rome from 273 BCE (Lazenby, Hannibal's War, p. 11, which lists it among the five Latin colonies
of the south; Goldsworthy, The Punic Wars, on the colonies of 273), brought gold dishes to Rome in 216 (Livy 22.36) and is among the eighteen colonies that
stayed loyal in 209 (Livy 27.10). So it joins the list for a Carthaginian force from the first year of the war.

What it does.
1. Sources and notes.xlsx: Gazetteer row PN-PAESTUM and Name forms rows (Paestum, Latin, main; Poseidonia, Greek, earlier). No form is dated, so the map shows
   the place all through the war (SR-31); no page is changed by the row alone (no label or Control row uses it).
2. Punic Wars.xlsx: the same route method as C-1 (R-4, SR-56), with Paestum added to the towns a Carthaginian leg keeps clear of. A leg whose line did not come
   within 4 km of Paestum is written the same as before.
"""
import csv, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(ROOT, 'tools'))
import openpyxl
import punic_c1_audit_fixes_2026_12_05 as c1
import punic_r12_sweep_2026_12_05 as sw
import route_infer as ri

SN = os.path.join(ROOT, 'data', 'WarMapper battle data', 'Sources and notes.xlsx')
WHEN = '5 Dec 2026'
PID = 'PN-PAESTUM'
ROW = {'place_id': PID, 'kind': 'town', 'lat': 40.4208483394, 'lon': 15.0050786006, 'precision_m': 1000, 'ident_status': 'certain',
       'modern_name': 'Paestum (ruins), Capaccio Paestum', 'modern_country': 'Italy', 'modern_admin': 'Campania',
       'modern_note': 'Pleiades place 442733: Poseidonia/Paestum', 'pleiades_id': '442733', 'wikidata_id': None, 'geonames_id': '3171709',
       'source_ids': 'S186; S202; S226', 'review_status': 'one source',
       'notes': ('Added %s (D-74, to the names index late: C-1 found no point for it). A Latin colony of Rome from 273 BCE (Lazenby p. 11); gold dishes '
                 'brought to Rome in 216 (Livy 22.36); among the colonies that stayed loyal in 209 (Livy 27.10). Not on any page as a label or Control row.' % WHEN),
       'ident_source_ids': 'S186', 'hypothesis_ids': None,
       'point_set_by': "Pleiades representative point (S186), read from the place's own page on %s (the datasets file was not reachable)" % WHEN}
FORMS = [{'place_id': PID, 'name': 'Paestum', 'language': 'Latin', 'kind': 'main', 'valid_from': None, 'valid_to': None, 'source_ids': 'S186; S202; S226',
          'notes': 'The Latin colony of 273 BCE.'},
         {'place_id': PID, 'name': 'Poseidonia', 'language': 'Greek', 'kind': 'earlier', 'valid_from': None, 'valid_to': None, 'source_ids': 'S186',
          'notes': 'The Greek city before the colony; Pleiades lists it as Poseidonia/Paestum.'}]


def names_index():
    wb = openpyxl.load_workbook(SN); added = 0
    for sheet, rows, keyf in (('Gazetteer', [ROW], lambda r: r['place_id']), ('Name forms', FORMS, lambda r: (r['place_id'], r['name'], r['language']))):
        ws = wb[sheet]; C = sw.cols(ws); have = set()
        for i in range(2, ws.max_row + 1):
            have.add(ws.cell(i, C['place_id']).value if sheet == 'Gazetteer' else
                     (ws.cell(i, C['place_id']).value, ws.cell(i, C['name']).value, ws.cell(i, C['language']).value))
        for r in rows:
            if keyf(r) in have: continue
            ws.append([r.get(h) for h in [c.value for c in ws[1]]]); added += 1
    wb.save(SN); print('Names index: %d rows added (Paestum)' % added)


if __name__ == '__main__':
    names_index()
    subprocess.check_call([sys.executable, os.path.join(ROOT, 'tools', 'export_battles.py')], cwd=ROOT)     # the Gazetteer CSV the route tool reads
    if ('PN-PAESTUM', 'Paestum', -9999) not in c1.HELD_BY_ROME: c1.HELD_BY_ROME.append(('PN-PAESTUM', 'Paestum', -9999))
    c1.mago_back_to_sea()
    ri.load = c1.load_with_towns
    sw.KEEP_SEA = c1.KEEP_SEA
    sw.STRAITS.pop('RPW-T2h-MG-04', None)
    sw.routes(); sw.straits()
    c1.mago_gibraltar()
    c1.callouts()
