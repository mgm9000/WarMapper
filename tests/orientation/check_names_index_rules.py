"""The names-index rules (tools/export_battles.py, names_index_rules; 30 Nov 2026, Session 3 of the Punic Wars): the real index passes, and
each rule fails a made-up row that breaks it. No browser, no network. Run: python3 tests/orientation/check_names_index_rules.py"""
import copy, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, 'tools')); sys.path.insert(0, os.path.join(ROOT, 'pipeline'))
import export_battles as E

W = E.load()
fail, warn = E.names_index_rules(W)
for x in fail: print('  FAIL ' + x)
assert not fail, 'the real index breaks a rule'
print('real index: %d places, %d forms, all rules kept (%d warnings)' % (len(W['Gazetteer']), len(W['Name forms']), len(warn)))

good = {'place_id': 'PN-TEST', 'kind': 'town', 'lat': 41.0, 'lon': 12.0, 'precision_m': 1000, 'ident_status': 'probable', 'modern_name': 'Testa',
        'modern_country': 'Italy', 'source_ids': 'S186', 'ident_source_ids': 'S186'}
form = {'place_id': 'PN-TEST', 'name': 'Testum', 'language': 'Latin', 'kind': 'main', 'valid_from': None, 'valid_to': None, 'source_ids': 'S186'}


def run(g=None, f=None, extra_forms=()):
    w = {'Gazetteer': [dict(good, **(g or {}))], 'Name forms': [dict(form, **(f or {}))] + list(extra_forms), 'Sources': W['Sources'], 'Hypotheses': []}
    return E.names_index_rules(w)


assert run() == ([], []), run()
cases = [
    ('a place with no source', {'source_ids': None}, None, 'has no source'),
    ('a source not on the Sources sheet', {'source_ids': 'S9999'}, None, 'not on the Sources sheet'),
    ('certain with no identifying source', {'ident_status': 'certain', 'ident_source_ids': None}, None, 'certain with no identifying source'),
    ('a battle site placed with no source', {'kind': 'battle site', 'ident_status': 'probable', 'ident_source_ids': None}, None, 'no cited source places it'),
    ('a kind outside the list', {'kind': 'castle'}, None, 'has kind'),
    ('an ident_status outside the list', {'ident_status': 'likely'}, None, 'has ident_status'),
    ('no point, not unknown', {'lat': None}, None, 'no point'),
    ('no modern name', {'modern_name': None}, None, 'no modern name'),
    ('no ancient form', None, {'kind': 'alt'}, 'no ancient form'),
    ('a form with no source', None, {'source_ids': None}, 'has no source'),
    ('a form valid to before from', None, {'valid_from': '9900-01-01', 'valid_to': '9800-01-01'}, 'before it is valid from'),
]
for what, g, f, expect in cases:
    bad, _ = run(g, f)
    assert any(expect in x for x in bad), '%s: not caught (%s)' % (what, bad)
    print('caught: %s' % what)
# allowed: a battle site disputed or unknown with no placing source; an unknown place with no point
assert not run({'kind': 'battle site', 'ident_status': 'disputed', 'ident_source_ids': None})[0]
assert not run({'kind': 'battle site', 'ident_status': 'unknown', 'ident_source_ids': None, 'lat': None, 'lon': None})[0]
bad, _ = run(extra_forms=[dict(form, place_id='PN-NOWHERE')]); assert any('not in the Gazetteer' in x for x in bad)
_, w = run({'ident_status': 'disputed'}); assert any('no Hypotheses row' in x for x in w)
print('all %d cases caught; the allowed cases pass' % (len(cases) + 2))
