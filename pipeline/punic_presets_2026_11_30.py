"""30 Nov 2026, Session 1 of claude/punic-wars-prompt.md: two new presets and the two sheets of the place-names index, from Morgan's answers
of the same day (claude/punic-wars-session1-design.md).

  - ancient: any war before 1 CE (Morgan: BCE dates and their precision for "every war before 1 CE"; the place-names mode for "every playback
    that has a names index"): the names mode opens on Both, the Latin form leads; fleets keep to the sea and armies to the land (the check).
  - punic-wars: the Punic Wars only: the on-screen pace Morgan approved (about 60 px a second at each map's own view; his scope for every
    orientation is still open), the middle zooms of a battle over the Mediterranean (finer relief, a faster ease through the gap).
  - Sources and notes.xlsx gains the sheets Gazetteer and Name forms (headings only; the rows come in Sessions 3 and 4).
Safe to run again. Run: python3 pipeline/punic_presets_2026_11_30.py, then tools/export_battles.py.
"""
import os
import openpyxl
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BOOK = os.path.join(ROOT, 'data', 'WarMapper battle data', 'Sources and notes.xlsx')
WHY = "Morgan, 30 Nov 2026 (Session 1 of claude/punic-wars-prompt.md)"
ROWS = [
    ('ancient', 'names.default', 'both', 'The place-names mode a playback opens on: ancient, modern or both (Map options > Place names)', WHY + ': "Both", every playback with a names index.'),
    ('ancient', 'names.lead', 'Latin', 'The language whose form leads where a place has several ancient names (the others in the pane)', WHY + ': Latin leads, Greek and Punic in the pane.'),
    ('ancient', 'checks.sea_land', True, 'The check fails a land route that crosses open sea (unless a named crossing), as well as a sea route that crosses land', WHY + ': fleets on sea lanes, the build check refuses both.'),
    ('punic-wars', 'orientation.march_px_second', 60, 'The pace on the screen: the fastest force crosses no more than this many pixels a second at the playback\'s own view (in place of march_km_second)',
     WHY + ': "Same on-screen pace" (the glide approved on 30 Nov at South Carolina\'s scale; whether every orientation takes it is still open).'),
    ('punic-wars', 'orientation.voyage_px_second', 85, 'The same for a fleet at sea', WHY + ': South Carolina\'s ratio of sea to land pace (50 to 35 km a second).'),
    ('punic-wars', 'region_relief.from_zoom', 8, 'A battle over the Mediterranean map: from this zoom until the field has faded in, the relief is drawn from finer elevation tiles', WHY + ': "a ring of finer relief round each battle" (the gap in the prototype).'),
    ('punic-wars', 'opening_ease_gap.factor', 4, 'The camera eases through the middle zooms (between the regional relief and the field) this many times faster', WHY + ': "and the camera hurrying through the middle zooms".'),
]
SHEETS = {
    'Gazetteer': ['place_id', 'kind', 'lat', 'lon', 'precision_m', 'ident_status', 'modern_name', 'modern_country', 'modern_admin', 'modern_note',
                  'pleiades_id', 'wikidata_id', 'geonames_id', 'source_ids', 'review_status', 'notes'],
    'Name forms': ['place_id', 'name', 'language', 'kind', 'valid_from', 'valid_to', 'source_ids', 'notes'],
}
wb = openpyxl.load_workbook(BOOK); ws = wb['Playback presets']; head = [c.value for c in ws[1]]
col = {h: i + 1 for i, h in enumerate(head)}
have = {(ws.cell(r, col['preset']).value, ws.cell(r, col['setting']).value): r for r in range(2, ws.max_row + 1)}
for preset, setting, value, what, why in ROWS:
    r = have.get((preset, setting)) or ws.max_row + 1; have[(preset, setting)] = r
    for k, v in (('preset', preset), ('setting', setting), ('value', value), ('what it does', what), ('why', why)): ws.cell(r, col[k], v)
for name, cols in SHEETS.items():
    if name not in wb.sheetnames:
        s = wb.create_sheet(name)
        for i, h in enumerate(cols): s.cell(1, i + 1, h)
wb.save(BOOK); print('done: %d preset rows, sheets %s' % (len(ROWS), ', '.join(SHEETS)))
