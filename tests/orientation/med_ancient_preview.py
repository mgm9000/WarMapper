"""A preview of the Mediterranean reconstruction (med-ancient) for Morgan to look at before Session 3 (Session 2 of
claude/punic-wars-prompt.md, 30 Nov 2026). Not a playback of the war: no forces, no events, only the base map over the whole period, so its
dated lines can be seen coming and going with the clock. Built in memory on the real workbooks by the same exporter every playback uses;
nothing is written to the workbooks. The load sessions put the same Reconstructions and Recon layers rows (pipeline/recon/med_ancient.py,
RECON_ROW and RECON_LAYERS) and the names (Session 3) into Punic Wars.xlsx.

  python3 tests/orientation/med_ancient_preview.py [--zoom 7]     write tests/orientation/med-ancient-preview/ (battle.json, index.html)
"""
import argparse, contextlib, io, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(ROOT, 'pipeline', 'recon'))
import make_demo as D
import med_ancient as M, med_ancient_names_seed_2026_11_30 as S
bf = D.bf

PB = 'med-ancient-preview'
REG = [[0, 250, 1000], [6.5, 100, 500], [8.6, 50, 250], [10.2, 20, 100]]


def rows(zoom):
    W = D.rows()
    W['Wars'].append({'war_id': 'PUN', 'name': 'The Punic Wars (preview of the base map)'})
    W['Campaigns'].append({'campaign_id': 'PUN-BASE', 'war_id': 'PUN', 'name': 'The Mediterranean base map (preview)'})
    W['Sides'] += [{'side_id': 'PUN-RM', 'war_id': 'PUN', 'name': 'Rome and its allies', 'frame': 'red', 'code': 'RM', 'short': 'Rome'},
                   {'side_id': 'PUN-CA', 'war_id': 'PUN', 'name': 'Carthage and its allies', 'frame': 'purple', 'code': 'CA', 'short': 'Carthage'}]
    W['Playbacks'].append({'playback_id': PB, 'battle_file_id': PB, 'campaign_id': 'PUN-BASE', 'record_battles': None,
                           'title': 'The Mediterranean, 264 to 146 BCE: the base map (preview)', 'subtitle': 'Session 2: the reconstruction alone, for review; no forces, no events',
                           'time_unit': 'day', 'time_zero': '-0263-01-01', 'time_start': '-0263-01-01', 'time_end': '-0145-12-31', 'focus_start': None, 'focus_end': None,
                           'calendar_first': '-0263-01-01', 'days_numbered': 'no', 'calendar_days': None, 'calendar_note': 'Years BCE; the map follows the clock',
                           'origin_lat': 39.75, 'origin_lon': 8.0, 'west': M.SHEET[0], 'south': M.SHEET[1], 'east': M.SHEET[2], 'north': M.SHEET[3],
                           'opening_label': 'The base map', 'opening_text': 'The reconstruction of the Mediterranean for the Punic Wars. Move the clock: roads, harbours and colonies come on when they were built.'})
    terr = json.dumps({'extent': M.SHEET, 'zoom': zoom, 'open_m': 300, 'smooth_m': 400, 'relief': 6, 'spots_from': 9.6, 'doubt': False, 'steps': REG,
                       'about': 'Today\'s ground, from the Mapzen Terrain Tiles (SRTM and GMTED2010 courtesy of the U.S. Geological Survey; EU-DEM, Copernicus; ETOPO1, NOAA), read at tile zoom %d and smoothed: '
                                'not a survey of the ancient ground.' % zoom})
    for k, v in [('based_on', '["orientation", "world-maps", "ancient", "punic-wars"]'), ('page_title', 'The Mediterranean, 264-146 BCE (base map preview)'), ('clock_title', 'Base map'),
                 ('bases.1.id', 'med'), ('bases.1.label', '264-146 BCE (reconstructed)'), ('bases.1.short', 'Reconstructed'), ('bases.1.recon', 'med-ancient'), ('bases.1.terrain', terr),
                 ('bases.2.use', 'current'), ('bases.2.id', 'mod'),
                 ('about', '["A preview of the base map alone, for review before the names index (Session 3). Every name on it is from the seed list and is to be checked."]')]:
        W['Playback settings'].append({'playback_id': PB, 'setting': k, 'value': v})
    W['Reconstructions'].append(dict(M.RECON_ROW, playback_id=PB))
    for lid, order, title, kind, src, link, link_label, method, conf, how in M.RECON_LAYERS:
        W['Recon layers'].append({'recon_id': 'med-ancient', 'layer_id': lid, 'order': order, 'title': title, 'kind': kind, 'source_id': src, 'link': link, 'link_label': link_label,
                                  'method': method, 'confidence': conf, 'from': M.FROM, 'to': M.TO, 'how_read': how, 'review_status': M.REVIEW, 'notes': None})
    recon = json.load(open(M.OUT))
    G, N, L = S.rows(recon, PB)
    W.setdefault('Gazetteer', []).extend(G); W.setdefault('Name forms', []).extend(N); W['Labels'] += L
    W['Summaries'].append({'playback_id': PB, 'kind': 'end', 'from': '-0145-12-31', 'to': '-0145-12-31', 'title': 'The base map at the end of the period',
                           'text': 'By 146 BCE the Via Aemilia runs from Ariminum to Placentia, Carthage\'s enclosed harbours have been built, and colonies such as Aquileia and Luna are on the map.',
                           'source_ids': 'S186', 'bridge': None})
    return bf.shift_tree(W)


def main(argv):
    ap = argparse.ArgumentParser(); ap.add_argument('--zoom', type=int, default=7); ap.add_argument('--out', default=os.path.join(HERE, 'med-ancient-preview'))
    a = ap.parse_args(argv)
    W = rows(a.zoom)
    with contextlib.redirect_stdout(io.StringIO()): b = D.write(W, PB, a.out)
    fail, warn = D.CC.rules(b, W)
    for w in warn: print('  warn', w)
    for f in fail: print('  FAIL', f)
    rc = b['reconstructions'][0]
    print('%s: %d features, %d labels, %d places in the names block; terrain at tile zoom %d; battle.json %d KB' % (
        PB, len(rc['features']), len(b['labels']), len((b.get('names') or {}).get('places', {})), a.zoom, os.path.getsize(os.path.join(a.out, 'battle.json')) // 1024))
    return 1 if fail else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
