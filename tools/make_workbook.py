"""Make a workbook to read from the CSV files (SR-23; D-124, 10 Dec 2026).

    python3 tools/make_workbook.py                       every book, into out/workbooks/
    python3 tools/make_workbook.py "Punic Wars"          one book
    python3 tools/make_workbook.py --out ~/Desktop       somewhere else
    python3 tools/make_workbook.py --help                this text

Where Morgan's copies go (D-19, 14 Dec 2026): the workbooks for the Punic Wars and Rome (the book "Punic Wars", and "Sources and notes", which
holds the sources, places and name forms every war shares) are kept on his Mac in
    /Users/morganmann/Documents/Starfishient/WarMapper/Historical Info/Rome
Make them with --out set to that folder where the shell can write there (a session linked to the Mac through the desktop app), and otherwise
attach the files to the chat. A cloud session cannot write to the Mac without that link. The CSV files stay the master copy.

Each file is named "<book> (generated <date> <commit>).xlsx" and opens on a sheet that says so: GENERATED, do not edit. The workbook is
for reading, sorting and filtering in Excel. It is not kept in the repo (out/ is ignored by git): the CSV files are the master copy, and a
workbook in git would bring back the files that cannot be merged. To change the data, ask a session, or edit this workbook in Excel and
give it to tools/import_workbook.py, which lists every change row by row and writes none of them until told to.

What the workbook adds to the CSV files: the helper columns the schema calls `generated` (a unit's name and side beside its id on Positions,
a map link, the counts on Source uses), the dropdown lists of the schema's allowed values, a frozen heading row and filters. Cells keep
their types: text stays text ("1899", "-0215-08-02"), numbers are numbers, a true/false setting is true or false. The one exception: a number
that would come back written differently ("38.0" as "38") is put in as text, so the round trip gives the file back character for character.
"""
import datetime, os, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import data_io
STAMP = 'GENERATED'                                        # the first sheet: what this file is, and the commit it was made from
MAP = '=HYPERLINK("https://www.openstreetmap.org/?mlat=%s&mlon=%s#map=14/%s/%s","Open map")'


def commit():
    try:
        c = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True, stderr=subprocess.DEVNULL).strip()
        dirty = bool(subprocess.check_output(['git', 'status', '--porcelain', '--', 'data'], cwd=ROOT, text=True).strip())
        return c, dirty
    except Exception: return '', False


def generated(book, sheet, column, row, tables):
    """The value of a generated column for one row ({column: text})."""
    def table(s): return tables.get(s, ([], []))
    def cites(s, sid, **same):
        h, rows = table(s)
        return sum(1 for r in rows if sid in data_io.SID.findall(r.get('source_ids', '')) and all(not v or r.get(k) == v for k, v in same.items()))
    if sheet == 'Positions' and column in ('unit_name', 'side'):
        u = next((r for r in table('Units')[1] if r.get('unit_id') == row.get('unit_id')), None)
        return (u or {}).get('unit_name' if column == 'unit_name' else 'side_id', '') or None
    if column == 'map_link':
        la, lo = row.get('lat'), row.get('lon')
        return MAP % (la, lo, la, lo) if la and lo else None
    if sheet == 'Source uses':
        sid = row.get('source_id', '')
        n = {'positions': lambda: cites('Positions', sid, campaign_id=row.get('campaign_id')), 'events': lambda: cites('Events', sid, campaign_id=row.get('campaign_id')),
             'routes': lambda: cites('Routes', sid, campaign_id=row.get('campaign_id')), 'units': lambda: cites('Units', sid),
             'period_maps': lambda: sum(1 for r in table('Maps')[1] if r.get('source_id') == sid and r.get('playback_id') == row.get('playback_id'))}
        return sum(f() for f in n.values()) if column == 'total' else n[column]()
    return None


def make(book, folder, when, sha, dirty):
    import openpyxl
    from openpyxl.styles import Font, Alignment
    from openpyxl.utils import get_column_letter
    from openpyxl.worksheet.datavalidation import DataValidation
    S = data_io.sheets(); wb = openpyxl.Workbook(); ws = wb.active; ws.title = STAMP
    for r in (['GENERATED: do not edit. This workbook is a copy for reading.'], ['Book', book], ['Made on', when], ['From commit', sha + (' (with changes not yet committed)' if dirty else '')],
              [], ['The master copy of the battle data is the CSV files in the WarMapper repo, data/WarMapper battle data/csv/.'],
              ['To change the data, ask a Claude session. If you edit this workbook in Excel, give the file to a session: tools/import_workbook.py lists every change row by row and writes none of them until you say yes.'],
              ['Do not open the CSV files themselves in Excel and save them: Excel turns "-0215-08-02" into a sum and "1899" into a number.']):
        ws.append(r)
    ws['A1'].font = Font(bold=True, size=14); ws.column_dimensions['A'].width = 16; ws.column_dimensions['B'].width = 60
    raw = {}
    for f in sorted(os.listdir(os.path.join(data_io.csv_dir(), book))):
        rows = data_io.read_file(data_io.path(book, f[:-4])); raw[f[:-4]] = rows
    tables = {s: (rows[0], [dict(zip(rows[0], r)) for r in rows[1:]]) for s, rows in raw.items() if rows}
    for sheet in sorted(raw, key=lambda s: S[s]['order']):
        rows = raw[sheet]; ws = wb.create_sheet(sheet)
        if S[sheet]['kind'] != 'table':                  # a page of notes, as written (a line that begins with = is a formula there, as it was)
            for r in rows: ws.append([v if v != '' else None for v in r])
            ws.column_dimensions['A'].width = 40; continue
        head = rows[0]; C = data_io.columns(sheet)
        cols = [c for c in C if c['column'] in head or (c['type'] == 'generated' and len(head) > 1)]
        ws.append([c['column'] for c in cols])
        for r in rows[1:]:
            d = dict(zip(head, r)); t = dict(zip(head, data_io.typed(sheet, head, r)))
            for k, v in t.items():                       # a number written another way than Excel would give it back ("38.0") goes in as its text (D-423)
                if type(v) in (int, float) and data_io.cell_text(v) != d[k]: t[k] = d[k]
            ws.append([generated(book, sheet, c['column'], d, tables) if c['type'] == 'generated' else t.get(c['column']) for c in cols])
        for i, c in enumerate(cols, 1):
            L = get_column_letter(i); cell = ws.cell(1, i); cell.font = Font(bold=True, italic=c['type'] == 'generated'); cell.alignment = Alignment(vertical='top')
            longest = max([len(c['column'])] + [len(str(ws.cell(j, i).value or '').split('\n')[0]) for j in range(2, min(ws.max_row, 200) + 1)])
            ws.column_dimensions[L].width = max(8, min(longest + 2, 50))
            if c['type'] != 'generated':
                for j in range(2, ws.max_row + 1):       # text stays text, whatever it looks like (no formula from a cell that begins with =)
                    x = ws.cell(j, i)
                    if isinstance(x.value, str): x.data_type = 's'
            allowed = ','.join(c['allowed'])
            if c['allowed'] and len(allowed) < 250 and ',' not in ''.join(c['allowed']) and ws.max_row > 1:
                dv = DataValidation(type='list', formula1='"%s"' % allowed, allow_blank=True, showErrorMessage=False); ws.add_data_validation(dv); dv.add('%s2:%s%d' % (L, L, ws.max_row + 200))
        ws.freeze_panes = 'A2'
        if ws.max_row > 1: ws.auto_filter.ref = 'A1:%s%d' % (get_column_letter(len(cols)), ws.max_row)
    wb.properties.title = book; wb.properties.description = 'Generated from the WarMapper CSV files at commit %s on %s. Do not edit.' % (sha, when)
    os.makedirs(folder, exist_ok=True)
    out = os.path.join(folder, '%s (generated %s%s).xlsx' % (book, when, ' ' + sha[:7] if sha else ''))
    wb.save(out); return out


def main(argv):
    folder = os.path.join(ROOT, 'out', 'workbooks')
    if '--out' in argv: i = argv.index('--out'); folder = os.path.expanduser(argv[i + 1]); argv = argv[:i] + argv[i + 2:]
    if '-h' in argv or '--help' in argv: print(__doc__); return 0
    sha, dirty = commit(); when = datetime.date.today().isoformat()
    for book in argv or data_io.books():
        assert book in data_io.books(), 'no book %r (there are: %s)' % (book, ', '.join(data_io.books()))
        print(make(book, folder, when, sha, dirty))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
