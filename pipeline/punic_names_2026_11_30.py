"""30 Nov 2026, Session 3 of claude/punic-wars-prompt.md (Opus): the names index of the Punic Wars, written into the workbooks.

  - Sources and notes.xlsx, Gazetteer: one row per place (212), with three new columns: ident_source_ids (the sources that make the
    identification; for a battle site, that place it), hypothesis_ids (the Hypotheses rows that argue it) and point_set_by (how the point
    was set). Name forms: one row per ancient name. Sources: S199 to S213. Read me: what changed.
  - Punic Wars.xlsx (new; the war's workbook, the same sheets as every war workbook, empty but for its Wars row and Hypotheses): the
    disputed identifications PWH-01 to PWH-17, each Open, with every reading and its sources and the reading proposed to Morgan.

Data: pipeline/punic_names_data_2026_11_30.py (places and forms), pipeline/punic_names_readings_2026_11_30.py (sources and readings),
pipeline/punic_names_pleiades_links.json (Pleiades points and links, from pipeline/punic_names_pleiades_links_2026_11_30.py).
Safe to run again: it rewrites the two sheets, the Sources rows S199-S213 and the Hypotheses rows PWH-.
Run: python3 pipeline/punic_names_2026_11_30.py, then python3 tools/export_battles.py (the CSV copies).
"""
import json, os, shutil, sys
import openpyxl

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path.insert(0, HERE)
import punic_names_data_2026_11_30 as D
import punic_names_readings_2026_11_30 as R

BOOKS = os.path.join(ROOT, 'data', 'WarMapper battle data')
SHARED = os.path.join(BOOKS, 'Sources and notes.xlsx')
WAR = os.path.join(BOOKS, 'Punic Wars.xlsx')
TEMPLATE = os.path.join(BOOKS, 'Philippine War.xlsx')
LINKS = json.load(open(os.path.join(HERE, 'punic_names_pleiades_links.json')))

IDENT = {'C': 'certain', 'P': 'probable', 'D': 'disputed', 'U': 'unknown', 'A': 'area'}
GAZ = ['place_id', 'kind', 'lat', 'lon', 'precision_m', 'ident_status', 'modern_name', 'modern_country', 'modern_admin', 'modern_note',
       'pleiades_id', 'wikidata_id', 'geonames_id', 'source_ids', 'review_status', 'notes', 'ident_source_ids', 'hypothesis_ids', 'point_set_by']
FORMS = ['place_id', 'name', 'language', 'kind', 'valid_from', 'valid_to', 'source_ids', 'notes']
HYP_EXTRA = ['alt_playback', 'alt_kind', 'alt_side', 'alt_readings', 'alt_from', 'alt_to']
WHEN = '2026-11-30'


def hyps_of(pid):
    return '; '.join(h[0] for h in R.HYPS if pid in [x.strip() for x in h[10].split(';')])


def point(where, ident):
    """(lat, lon, precision_m, pleiades_id, how)"""
    if where is None: return None, None, None, None, 'no site: not placed'
    if isinstance(where, str):
        p = LINKS[where]; prec = 1000 if ident in 'CP' else 3000
        if ident == 'A': prec = 50000
        return round(p['lat'], 5), round(p['lon'], 5), prec, where, 'Pleiades representative point (S186)'
    lat, lon, prec, how = where
    return lat, lon, prec, None, how


def review(ident, isrc):
    n = len([s for s in (isrc or '').split(';') if s.strip()])
    if ident == 'A': return 'area: label point'
    if ident in ('D', 'U'): return 'open: see Hypotheses' if ident == 'D' else 'unknown'
    return 'two sources' if n >= 2 else ('one source' if n == 1 else 'no identifying source')


def gazetteer_rows():
    G, N = [], []
    for pid, kind, where, ident, modern, country, admin, forms, src, isrc, note in D.PLACES:
        lat, lon, prec, pl, how = point(where, ident)
        link = LINKS.get(pl or '', {}) if pl else {}
        if isinstance(where, tuple) and 'Pleiades point of' in where[3]:   # a hand point that borrows a Pleiades point keeps its link
            pass
        mnote = ('Barrington Atlas directory (through Pleiades): %s' % link['batlas_note']) if link.get('batlas_note') else None
        G.append({'place_id': pid, 'kind': kind, 'lat': lat, 'lon': lon, 'precision_m': prec, 'ident_status': IDENT[ident], 'modern_name': modern,
                  'modern_country': country, 'modern_admin': admin, 'modern_note': mnote, 'pleiades_id': pl, 'wikidata_id': link.get('wikidata'),
                  'geonames_id': link.get('geonames'), 'source_ids': src, 'review_status': review(ident, isrc), 'notes': note,
                  'ident_source_ids': isrc or None, 'hypothesis_ids': hyps_of(pid) or None, 'point_set_by': how})
        for name, lang, fk, vf, vt, fnote in forms:
            N.append({'place_id': pid, 'name': name, 'language': lang, 'kind': fk, 'valid_from': vf, 'valid_to': vt, 'source_ids': src, 'notes': fnote})
    for pid, kind, where, modern, country, forms, src, note in D.AREAS:
        lat, lon, prec, pl, how = point(where, 'A')
        link = LINKS.get(pl or '', {}) if pl else {}
        G.append({'place_id': pid, 'kind': kind, 'lat': lat, 'lon': lon, 'precision_m': prec if pl else where[2], 'ident_status': 'area', 'modern_name': modern,
                  'modern_country': country, 'modern_admin': None, 'modern_note': 'An area: a label point, no boundary drawn (SR-49).', 'pleiades_id': pl,
                  'wikidata_id': link.get('wikidata'), 'geonames_id': link.get('geonames'), 'source_ids': src, 'review_status': 'area: label point', 'notes': note,
                  'ident_source_ids': src, 'hypothesis_ids': None, 'point_set_by': how})
        for name, lang, fk, vf, vt, fnote in forms:
            N.append({'place_id': pid, 'name': name, 'language': lang, 'kind': fk, 'valid_from': vf, 'valid_to': vt, 'source_ids': src, 'notes': fnote})
    return G, N


def write_sheet(ws, head, rows):
    if ws.max_row > 1: ws.delete_rows(2, ws.max_row)
    for i, h in enumerate(head): ws.cell(1, i + 1, h)
    for r, row in enumerate(rows, 2):
        for i, h in enumerate(head): ws.cell(r, i + 1, row.get(h))


def shared():
    wb = openpyxl.load_workbook(SHARED)
    G, N = gazetteer_rows()
    write_sheet(wb['Gazetteer'], GAZ, G); write_sheet(wb['Name forms'], FORMS, N)
    ws = wb['Sources']; head = [c.value for c in ws[1]]; col = {h: i + 1 for i, h in enumerate(head)}
    at = {ws.cell(r, 1).value: r for r in range(2, ws.max_row + 1)}
    for sid, title, author, date, typ, cit, url, rights, notes, used, kind, rs, host, site in R.SOURCES:
        r = at.get(sid) or ws.max_row + 1; at[sid] = r
        vals = {'source_id': sid, 'title': title, 'author': author, 'date': date, 'type': typ, 'citation': cit, 'page verified?': 'n/a', 'url': url, 'rights': rights,
                'notes': notes, 'used_for': used, 'kind': kind, 'war': 'PUN', 'rights_status': rs, 'may_host': host, 'rights_checked': WHEN, 'site': site}
        for k, v in vals.items(): ws.cell(r, col[k], v)
    rm = wb['Read me']; title = 'What changed on 30 November 2026: the names index (Punic Wars, Session 3)'
    if rm.cell(1, 1).value != title:
        rm.insert_rows(1, 3)
        rm.cell(1, 1, title)
        rm.cell(2, 1, 'Gazetteer and Name forms: the Punic Wars names index, %d places and %d name forms (pipeline/punic_names_2026_11_30.py). Gazetteer gains three columns: '
                'ident_source_ids (the sources that make the identification; for a battle site, that place it), hypothesis_ids (the rows of Punic Wars.xlsx, Hypotheses, that argue it) '
                'and point_set_by. Sources S199 to S213. tools/export_battles.py --check and tools/consistency_check.py now check the index: a place with no source, a certain '
                'identification with no identifying source, or a battle site neither disputed nor unknown with no source that places it, fails.' % (len(G), len(N)))
    wb.save(SHARED)
    return G, N


def war():
    if not os.path.exists(WAR):
        shutil.copyfile(TEMPLATE, WAR)
        wb = openpyxl.load_workbook(WAR)
        for ws in wb.worksheets:
            if ws.title != 'Read me' and ws.max_row > 1: ws.delete_rows(2, ws.max_row)
        rm = wb['Read me']
        if rm.max_row > 3: rm.delete_rows(4, rm.max_row)
        rm.cell(1, 1, 'WarMapper battle data: Punic Wars')
        rm.cell(4, 1, 'What is here so far (30 Nov 2026)')
        rm.cell(4, 2, 'The Wars row and the Hypotheses rows PWH-01 to PWH-17 (the disputed identifications of the names index, Session 3). The campaigns, battles, units and '
                'positions come with the load sessions (claude/punic-wars-prompt.md). The names index itself (Gazetteer, Name forms) is in "Sources and notes.xlsx", shared by every war.')
        wb['Wars'].append(['PUN', 'Punic Wars', -264, -146, None, None,
                           'The three wars between Rome and Carthage, 264-241, 218-201 and 149-146 BCE (claude/punic-wars-prompt.md). start_year and end_year are years BCE written as '
                           'negative numbers (not astronomical years, which the dates of the other sheets use). Wikidata id not checked.'])
        wb.save(WAR)
    wb = openpyxl.load_workbook(WAR); ws = wb['Hypotheses']
    head = [c.value for c in ws[1]]
    for h in HYP_EXTRA:
        if h not in head: ws.cell(1, len(head) + 1, h); head.append(h)
    col = {h: i + 1 for i, h in enumerate(head)}
    keep = [r for r in range(2, ws.max_row + 1) if not str(ws.cell(r, 1).value or '').startswith('PWH-')]
    rows = [[ws.cell(r, c).value for c in range(1, len(head) + 1)] for r in keep]
    if ws.max_row > 1: ws.delete_rows(2, ws.max_row)
    for row in rows: ws.append(row)
    for hid, q, a, b, c, ev_for, ev_against, prop, because, conf, rws, src, nxt, pb, kind, alt in R.HYPS:
        r = ws.max_row + 1
        vals = {'hypothesis_id': hid, 'battle_id': None, 'question': q, 'reading_a': a, 'reading_b': b, 'reading_c': c, 'evidence_for': ev_for,
                'evidence_against': ev_against, 'adopted_reading': prop, 'adopted_because': because, 'confidence': conf, 'status': 'Open', 'decided_by': None,
                'decided_on': None, 'reviewed_on': WHEN, 'rows': rws, 'source_ids': src, 'next_step': nxt,
                'history': 'Session 3 (Opus), 30 Nov 2026: readings laid out for Morgan; the proposed reading is not adopted until he decides (SR-48).',
                'alt_playback': pb, 'alt_kind': kind, 'alt_side': None, 'alt_readings': alt, 'alt_from': None, 'alt_to': None}
        for k, v in vals.items(): ws.cell(r, col[k], v)
    wb.save(WAR)


if __name__ == '__main__':
    G, N = shared(); war()
    print('Gazetteer %d rows, Name forms %d rows, Sources S199-S213, Hypotheses %d rows' % (len(G), len(N), len(R.HYPS)))
