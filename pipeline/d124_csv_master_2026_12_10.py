"""D-124 (Morgan, 10 Dec 2026): the CSV files become the master copy of the battle data. This is the one-time script that made the switch.
It is kept as the record; it does not need to be run again.

    python3 pipeline/d124_csv_master_2026_12_10.py

What it did, from the six workbooks as they stood on `main` at 2badd52:
  1. wrote the schema files, data/WarMapper battle data/schema/: one <Sheet>.csv per sheet (each column's type, taken from what the workbooks
     stored: a column whose cells were all numbers is `number`, one whose cells were all dates written as text is `date`, the rest `text`),
     sheets.csv (each sheet's key and tab order) and settings.csv (the type of every playback setting, from the type its `value` cell had);
  2. took the ten formula helper columns out of the CSV files (Positions unit_name, side, map_link; Source uses positions, events, routes,
     units, period_maps, total; Places map_link). The workbooks held no calculated value for them, so the exporter always read them as empty;
     tools/make_workbook.py fills them in the workbook it generates.
The workbooks themselves were then moved to data/legacy/workbooks-2026-12/ (git mv), where this script now looks for them.
"""
import collections, csv, io, os, re
import openpyxl

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, 'data', 'WarMapper battle data')
OLD = os.path.join(ROOT, 'data', 'legacy', 'workbooks-2026-12')
BOOKS = OLD if os.path.isdir(OLD) else DATA
CSVD = os.path.join(DATA, 'csv'); SCHEMA = os.path.join(DATA, 'schema')
SHARED = 'Sources and notes'
NOTES = ('Read me', 'Georeference')                      # free-form pages, not tables
GENERATED = {('Positions', 'unit_name'): "the unit's name, looked up in Units by unit_id",
             ('Positions', 'side'): "the unit's side, looked up in Units by unit_id",
             ('Positions', 'map_link'): 'a link that opens the row\'s point on OpenStreetMap',
             ('Source uses', 'positions'): 'how many Positions rows of the campaign cite the source',
             ('Source uses', 'events'): 'how many Events rows of the campaign cite the source',
             ('Source uses', 'routes'): 'how many Routes rows of the campaign cite the source',
             ('Source uses', 'units'): 'how many Units rows of the war cite the source',
             ('Source uses', 'period_maps'): "how many Maps rows of the playback are this source's",
             ('Source uses', 'total'): 'the five counts added up',
             ('Places', 'map_link'): 'a link that opens the place on OpenStreetMap'}
KEYS = {'Wars': 'war_id', 'Campaigns': 'campaign_id', 'Battles': 'battle_id', 'Phases': 'phase_id', 'Sides': 'side_id', 'Units': 'unit_id',
        'Assignments': 'assign_id', 'Positions': 'pos_id', 'Routes': 'route_id', 'Events': 'event_id', 'Hypotheses': 'hypothesis_id', 'Gaps': 'gap_id',
        'Places': 'place_id', 'Sources': 'source_id', 'Source candidates': 'candidate_id', 'Playbacks': 'playback_id', 'Reconstructions': 'recon_id',
        'Links': 'link_id', 'Next links': 'link_id', 'Clashes': 'clash_id', 'Control places': 'cplace_id', 'Control': 'control_id', 'Gazetteer': 'place_id',
        'Playback settings': 'playback_id + setting', 'Playback presets': 'preset + setting', 'Tracks': 'playback_id + track_id',
        'Nations': 'playback_id + name', 'Recon layers': 'recon_id + layer_id', 'Summaries': 'playback_id + kind + from + to',
        'Source uses': 'source_id + campaign_id + playback_id', 'Name forms': 'place_id + name + language + kind', 'Maps': 'map_id + file',
        'Labels': 'playback_id + text + lat + lon + show + recon'}
POINTS = {  # column -> what its ids must be; "(list)": several ids in one cell; "(warn)": listed, not failed (see the D-124 report, item 5)
 ('Campaigns', 'war_id'): 'Wars.war_id', ('Sides', 'war_id'): 'Wars.war_id', ('Battles', 'campaign_id'): 'Campaigns.campaign_id',
 ('Battles', 'parent_battle_id'): 'Battles.battle_id', ('Phases', 'battle_id'): 'Battles.battle_id', ('Units', 'side_id'): 'Sides.side_id',
 ('Assignments', 'unit_id'): 'Units.unit_id', ('Assignments', 'parent_unit_id'): 'Units.unit_id',
 ('Positions', 'campaign_id'): 'Campaigns.campaign_id', ('Positions', 'battle_id'): 'Battles.battle_id', ('Positions', 'unit_id'): 'Units.unit_id',
 ('Positions', 'phase_from'): 'Phases.phase_id', ('Positions', 'phase_to'): 'Phases.phase_id', ('Positions', 'map_id'): 'Maps.map_id',
 ('Positions', 'place_ids'): 'Gazetteer.place_id or Places.place_id (list)',
 ('Routes', 'campaign_id'): 'Campaigns.campaign_id', ('Routes', 'battle_id'): 'Battles.battle_id', ('Routes', 'unit_id'): 'Units.unit_id',
 ('Routes', 'from_pos_id'): 'Positions.pos_id', ('Routes', 'to_pos_id'): 'Positions.pos_id',
 ('Events', 'campaign_id'): 'Campaigns.campaign_id', ('Events', 'battle_id'): 'Battles.battle_id (warn)', ('Events', 'pos_ids'): 'Positions.pos_id (list)',
 ('Events', 'phase_from'): 'Phases.phase_id', ('Summaries', 'playback_id'): 'Playbacks.playback_id',
 ('Hypotheses', 'battle_id'): 'Battles.battle_id (list) (warn)', ('Hypotheses', 'alt_playback'): 'Playbacks.playback_id (list) (warn)',
 ('Gaps', 'battle_id'): 'Battles.battle_id (list) (warn)',
 ('Source uses', 'campaign_id'): 'Campaigns.campaign_id', ('Source uses', 'playback_id'): 'Playbacks.playback_id',
 ('Playback settings', 'playback_id'): 'Playbacks.playback_id', ('Playbacks', 'campaign_id'): 'Campaigns.campaign_id',
 ('Playbacks', 'record_battles'): 'Battles.battle_id (list) (warn)',
 ('Links', 'campaign_playback'): 'Playbacks.playback_id', ('Links', 'battle_playback'): 'Playbacks.playback_id',
 ('Next links', 'from_playback'): 'Playbacks.playback_id', ('Next links', 'to_playback'): 'Playbacks.playback_id',
 ('Tracks', 'playback_id'): 'Playbacks.playback_id', ('Tracks', 'unit_id'): 'Units.unit_id', ('Tracks', 'rows'): 'Positions.pos_id (list)',
 ('Tracks', 'part_of_track'): 'Tracks.track_id', ('Tracks', 'starts_from_row'): 'Positions.pos_id', ('Tracks', 'start_route'): 'Routes.route_id (list)',
 ('Tracks', 'end_event'): 'Events.event_id or Clashes.clash_id', ('Tracks', 'end_into'): 'Tracks.track_id', ('Tracks', 'origin_track'): 'Tracks.track_id',
 ('Nations', 'playback_id'): 'Playbacks.playback_id', ('Labels', 'playback_id'): 'Playbacks.playback_id', ('Labels', 'place_id'): 'Gazetteer.place_id',
 ('Labels', 'recon'): 'Reconstructions.recon_id', ('Maps', 'playback_id'): 'Playbacks.playback_id', ('Reconstructions', 'playback_id'): 'Playbacks.playback_id',
 ('Recon layers', 'recon_id'): 'Reconstructions.recon_id', ('Clashes', 'playback_id'): 'Playbacks.playback_id', ('Clashes', 'event_id'): 'Events.event_id',
 ('Clashes', 'hypothesis_id'): 'Hypotheses.hypothesis_id (list)', ('Control places', 'playback_id'): 'Playbacks.playback_id',
 ('Control places', 'place_id'): 'Gazetteer.place_id', ('Control', 'cplace_id'): 'Control places.cplace_id', ('Control', 'event_id'): 'Events.event_id',
 ('Gazetteer', 'hypothesis_ids'): 'Hypotheses.hypothesis_id (list)', ('Name forms', 'place_id'): 'Gazetteer.place_id'}
VOCAB = ('confidence', 'overall_confidence', 'coordinate_confidence', 'position_method', 'method', 'result_method', 'date_precision', 'season',
         'branch', 'echelon', 'timeline', 'time_unit', 'end_state', 'route_method', 'ident_status', 'geometry')   # columns whose values are a fixed list
BASE = {'season': 'spring summer autumn winter', 'date_precision': 'day month season year', 'confidence': 'high medium low', 'overall_confidence': 'high medium low',
        'coordinate_confidence': 'high medium low', 'position_method': 'stated inferred interpolated', 'result_method': 'stated inferred',
        'timeline': 'name dot off', 'time_unit': 'minute day', 'end_state': 'stays leaves merges retreats destroyed broken'}   # the format's own lists, used or not yet
SID = re.compile(r'(?<![A-Za-z0-9-])S\d{1,3}(?![0-9A-Za-z])')
DATE = re.compile(r'^-?\d{4,}-\d{2}(-\d{2})?([ T]\d{2}:\d{2}(:\d{2})?)?$')


def out(path, rows):
    buf = io.StringIO(); w = csv.writer(buf, lineterminator='\n'); w.writerows(rows)
    os.makedirs(os.path.dirname(path), exist_ok=True); open(path, 'w', encoding='utf-8', newline='').write(buf.getvalue())


def main():
    names = sorted(f[:-5] for f in os.listdir(BOOKS) if f.endswith('.xlsx') and not f.startswith('~$'))
    names = [n for n in names if n != SHARED] + [SHARED]
    cols = collections.OrderedDict()    # sheet -> [column], the wars' columns laid together in their own order
    kinds = collections.defaultdict(collections.Counter); values = collections.defaultdict(collections.Counter)
    where = collections.defaultdict(set); order = {}; rows_of = collections.defaultdict(list); settings = {}
    for name in names:
        wb = openpyxl.load_workbook(os.path.join(BOOKS, name + '.xlsx'), read_only=True, data_only=True)
        for i, ws in enumerate(wb.worksheets):
            where[ws.title].add('shared' if name == SHARED else 'war'); order.setdefault(ws.title, (name == SHARED, i))
            it = ws.iter_rows(values_only=True); head = list(next(it, None) or [])
            while head and head[-1] in (None, ''): head.pop()
            have = cols.setdefault(ws.title, [])
            if ws.title in NOTES: continue
            at = 0
            for h in head:                              # keep each war's own order: a column a later war adds goes after the one before it there
                if h in have: at = have.index(h) + 1
                else: have.insert(at, h); at += 1
            for r in it:
                if not r or r[0] in (None, ''): continue
                d = dict(zip(head, r)); rows_of[ws.title].append(d)
                for h, v in d.items():
                    if v is None: continue
                    k = 'bool' if isinstance(v, bool) else 'number' if isinstance(v, (int, float)) else 'text'
                    kinds[(ws.title, h)][k] += 1
                    if k == 'text':
                        values[(ws.title, h)][v.strip()] += 1
                        if DATE.match(v.strip()): kinds[(ws.title, h)]['datelike'] += 1
                        if SID.search(v): kinds[(ws.title, h)]['sid'] += 1
                if ws.title in ('Playback settings', 'Playback presets'):
                    pat = re.sub(r'\.\d+(?=\.|$)', '.N', str(d['setting'])); v = d['value']
                    t = 'true/false' if isinstance(v, bool) else 'number' if isinstance(v, (int, float)) else 'text'
                    assert settings.setdefault(pat, t) == t, 'the setting %s holds two types' % pat
    # 1. the schema
    sheets = [['sheet', 'kind', 'key', 'where', 'tab order', 'notes']]
    for sheet in sorted(cols, key=lambda s: order[s]):
        notes = sheet in NOTES; key = '' if notes else KEYS.get(sheet, '')
        if key:                                         # a key must be unique today, or the sheet has none
            ks = [k.strip() for k in key.split('+')]; seen = collections.Counter(tuple(str(r.get(k)) for k in ks) for r in rows_of[sheet])
            if any(n > 1 for n in seen.values()): print('  %s: %s is not unique today (%s); no key' % (sheet, key, [k for k, n in seen.items() if n > 1][:2])); key = ''
        w = 'both' if len(where[sheet]) == 2 else ('Sources and notes' if 'shared' in where[sheet] else 'each war')
        sheets.append([sheet, 'notes' if notes else 'table', key, w, order[sheet][1] + 1,
                       'a free-form page, kept as written: no columns, no checks' if notes else ('' if key else 'no key: a row is known only by its whole text')])
        if notes: continue
        rows = [['column', 'type', 'required', 'allowed values', 'points to', 'notes']]
        keycols = [k.strip() for k in key.split('+')] if key else []
        for c in cols[sheet]:
            k = kinds[(sheet, c)]; allowed = ''; points = POINTS.get((sheet, c), ''); note = ''
            if (sheet, c) in GENERATED: t = 'generated'; note = 'Not in the CSV. In the generated workbook: ' + GENERATED[(sheet, c)]
            elif c == 'value' and sheet in ('Playback settings', 'Playback presets'): t = 'setting'; note = 'A number, true/false or text, as settings.csv says for the row\'s setting'
            elif k and not k['text'] and not k['bool']: t = 'number'
            elif k['text'] and k['datelike'] == k['text'] and not k['number']: t = 'date'
            else: t = 'text'
            if t == 'text' and c in VOCAB and (values[(sheet, c)] or BASE.get(c)) and len(values[(sheet, c)]) <= 25:
                allowed = '; '.join(sorted(set(values[(sheet, c)]) | set(BASE.get(c, '').split())))
            if t == 'text' and not points and k['sid'] and ('source' in c.lower() or c == 'cross_checked_by') and not (sheet == 'Sources' and c == 'source_id'):
                points = 'Sources.source_id (in text)'
            rows.append([c, t, 'yes' if c in keycols else '', allowed, points, note])
        out(os.path.join(SCHEMA, sheet + '.csv'), rows)
    out(os.path.join(SCHEMA, 'sheets.csv'), sheets)
    out(os.path.join(SCHEMA, 'settings.csv'), [['setting', 'type', 'notes']] + [[p, t, ''] for p, t in sorted(settings.items())])
    print('schema: %d sheets, %d settings' % (len(sheets) - 1, len(settings)))
    # 2. the helper columns leave the CSV files
    n = 0
    for name in names:
        for sheet in sorted({s for s, _ in GENERATED}):
            p = os.path.join(CSVD, name, sheet + '.csv')
            if not os.path.exists(p): continue
            rows = list(csv.reader(open(p, encoding='utf-8', newline='')))
            drop = [i for i, h in enumerate(rows[0]) if (sheet, h) in GENERATED]
            if not drop: continue
            out(p, [[v for i, v in enumerate(r) if i not in drop] for r in rows]); n += 1
    print('helper columns taken out of %d CSV files' % n)


if __name__ == '__main__':
    main()
