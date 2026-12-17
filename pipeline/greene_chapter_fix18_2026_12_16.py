"""Fix 18 of the Greene chapter (16 Dec 2026): Morgan's notes of 16 Dec, 17:38 PT.

  python3 pipeline/greene_chapter_fix18_2026_12_16.py            # a dry run: prints Cornwallis's route
  python3 pipeline/greene_chapter_fix18_2026_12_16.py --write    # writes the rows; then the export, the build and the checks

  1. Cornwallis, Charlotte to Winnsboro, follows the road ("Yes follow road"): RT-GL-CW-02, a straight line until now. By the Nation Ford road and over
     the Catawba at Land's Ford on 21 Oct (Saberton, Journal of the American Revolution, 2019: new source S270). Inferred, low. View 2's text to match.
  2. Three notes on the standard campaign page no longer say that a route is straight and dashed ("Yes correct them"): GC-GR-06, GC-CW-08, GC-CW-13.
  3. The campaign from the chapter: Morgan's force is named Morgan, a corps, until 29 Jan, and Greene's army from 30 Jan, when he takes command
     (playback.symbols.split); the Cowpens clash carries its name on leg 1 (clash_names).
  4. The lead-up's View 4: the supply line is number 6, at Salisbury and at Oliphant's Mill. GRH40, which had kept it unnumbered, says so.
Safe to run any number of times.
"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(ROOT, 'tools'))
import data_io, route_infer_period as P
from route_infer_period import ri

TAG = 'Fix 18 (16 Dec 2026)'; REV = 'Revolutionary War'; SH = 'Sources and notes'
NOTES = {'GC-GR-06': [('; straight, dashed', '; the line follows the Trading Path and the road by the Quaker meeting houses (Fix 15; inferred, low)')],
         'GC-CW-08': [('straight, dashed (CGH08)', 'the line is an inferred road over the ground (Fix 15; low) (CGH08)')],
         'GC-CW-13': [("Route from Bruce's plantation straight and dashed (the roads of 13-14 Feb are not in a source read)",
                       "Route from Bruce's plantation: an inferred road over the ground (Fix 15; low); the roads of 13-14 Feb are not in a source read")]}
V2 = ('his route between them is inferred, a straight line.', "he took the road toward the Nation Ford and crossed the Catawba at Land's Ford on 21 Oct; the rest of the line is an inferred road.")


def route():
    b = json.load(open(os.path.join(ROOT, 'playbacks', 'greene-lead-up-1780', 'battle.json'), encoding='utf-8'))
    st = {s['id']: s for t in b['tracks'] for s in t['steps']}; a, c = st['GL-CW-04'], st['GL-CW-05']
    ri.RECON = os.path.join(ROOT, 'data', 'recon', 'sc-1775.geojson')
    return P.infer(P.Period(ri.RECON), ri.Recon(), {'from': 'GL-CW-04', 'to': 'GL-CW-05', 'a': a['at'][0], 'b': c['at'][0], 'prec_km': 1.5, 'unit': 'GL-CW', 'from_place': a['place'], 'to_place': c['place'],
                                                   'sets_out': a['show'][1][:10], 'arrives': c['show'][0][:10]})


def swap(text, pairs):
    for old, new in pairs:
        assert old in text or new in text, (old, text); text = text if new in text else text.replace(old, new)
    return text


def main(write):
    p = route(); print('%s  %.0f -> %.0f km (%d points)\n%s' % (p['method'], p['straight_km'], p['km'], len(p['line']), p['basis']))
    if not write: return
    S = data_io.table(SH, 'Sources')
    cells = dict(title='Cornwallis Quits Charlotte, Abandoning the Autumn Campaign of 1780', author='Ian Saberton', date='2019-08-19', type='Modern secondary: journal article',
                 citation='Journal of the American Revolution, 19 August 2019', url='https://allthingsliberty.com/2019/08/cornwallis-quits-charlotte-abandoning-the-autumn-campaign-of-1780/',
                 rights='In copyright. Cited and linked, not hosted.', used_for='greene-lead-up-1780', kind='article', war='ARW', rights_status='in copyright', may_host='no: link and cite', site='allthingsliberty.com',
                 notes="Read through a summarising tool, 16 Dec 2026. Charlotte left at sunset, 14 Oct, by the road to the old Nation Ford; astray near Park's Mill and together again about seven miles out at noon on the 15th (from Graham's "
                       "narrative); over the Catawba at Land's Ford, 21 Oct, and at Winnsboro on the 29th (these two sentences carry no footnote). Davie to Sumner, 16 Oct 1780 (Colonial and State Records of North Carolina, vol. 14, "
                       "pp. 789-790), agrees on the Nation Ford and on the river in flood")
    S.set('S270', **cells) if S.has('S270') else S.add(dict(cells, source_id='S270'))
    T = data_io.table(REV, 'Routes'); w = [h for h in T.head if h.startswith('waypoints')][0]
    T.set('RT-GL-CW-02', **{w: '; '.join('%r, %r' % (q[1], q[0]) for q in p['line']), 'source_ids': 'S244; S148; S144; S270', 'confidence': 'low', 'route_method': p['method'], 'route_basis': p['basis'],
          'notes': TAG + ': Charlotte to Winnsboro, 14 to 29 Oct, by the Nation Ford road and Land\'s Ford (S270); between them an inferred road. Inferred, low. Greene, 19 Nov (S244 p. 486): "the Enemy\'s first retreat of eleven miles from Charlotte".'})
    T = data_io.table(REV, 'Positions')
    for rid, pairs in NOTES.items(): T.set(rid, notes=swap(T.get(rid)['notes'], pairs))
    T = data_io.table(REV, 'Summaries'); k = ('greene-lead-up-1780', 'view', '1780-01-01', '1780-12-02'); r = T.get(k)
    said = " Fix 18 (Opus), 16 Dec 2026: the sentence on Cornwallis's route changed to match the line (S270)."
    T.set(k, **{'text': swap(r['text'], [V2]), 'how written': r['how written'] if said in r['how written'] else r['how written'] + said, 'source_ids': r['source_ids'] if 'S270' in r['source_ids'] else r['source_ids'] + '; S270'})
    T = data_io.table(REV, 'View lines'); key = [x for x in T.rows if x[T.head.index('playback_id')] == 'greene-lead-up-1780' and str(x[T.head.index('view')]) == '4' and 'Supply' in x[T.head.index('text')]]
    assert len(key) == 1; k = tuple(key[0][T.head.index(h)] for h in T.key); r = T.get(k)
    said = ' Number 6, at both places: Morgan, 15 and 16 Dec 2026 (Fix 18).'
    T.set(k, number='6', tie='place:GLP36; place:GLP37', **{'how written': r['how written'] if said in r['how written'] else r['how written'] + said})
    T = data_io.table(REV, 'Hypotheses'); r = T.get('GRH40'); said = ' Morgan, 15 and 16 Dec 2026: the line is number 6, shown at both places (Fix 18).'
    T.set('GRH40', adopted_reading=r['adopted_reading'] if said in r['adopted_reading'] else r['adopted_reading'] + '.' * (not r['adopted_reading'].endswith('.')) + said)
    T = data_io.table(SH, 'Chapter display'); C = ('hist-340-greene', 'greene-carolina-campaign')
    v = json.loads(T.get(C + ('views.each',))['value']); v[0]['clash_names'] = ['CGC01']; T.set(C + ('views.each',), value=json.dumps(v))
    k = C + ('playback.symbols.split',); cells = {'value': json.dumps({'GC-GR': {'until': 'GC-GR-03', 'id': 'GC-MO', 'label': 'Morgan', 'echelon': 'corps'}}),
        'why': 'Fix 18. Morgan, 16 Dec 2026: "The info box states that Morgan marches north east, but the unit symbol on the map shows Greene." Greene takes command at Sherrill\'s Ford on 30 Jan (GC-GR-04)'}
    T.set(k, **cells) if T.has(k) else T.add(dict(cells, chapter_id=C[0], playback_id=C[1], setting=k[2]))
    data_io.save(); print('written')


if __name__ == '__main__': main('--write' in sys.argv[1:])
