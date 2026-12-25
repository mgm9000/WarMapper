r"""[A part of tests/pages/lead_up.py, files only, no browser (23 Dec 2026): what the walks of Lead-up Fixes 5, 6 and 7 asked of the files. The walks
themselves timed the page on the machine's clock; what they asked of the page is in tests/pages/lead_up.py, on the page's own clock, and the
walks are in tests/retired/ (lead_up_beats.py, lead_up_view3.py, lead_up_moves.py).]

  python3 tests/pages/parts/lead_up_files.py

  - Fix 5: the exporter refuses a beat, fade or end time that is not a number above 0, fade_routes with no beat_seconds or naming a line not in
    fixed_routes, fade_seconds longer than the beat, end_fit that is not [west, south, east, north], end_seconds with no end_fit, past_edge that is
    not true or false; no other page carries the options;
  - Fix 6: View 2's line 5 is Morgan's words, no "DRAFT FOR MORGAN" mark is left, and "13 of 18" is true of the 18 clashes tied to it; View 3 takes
    39 s, then a 6 s move; its places are the page's but Hillsborough;
  - Fix 7: the exporter refuses move_routes that is not a list, names a line not in fixed_routes, or comes without beat_seconds or still_at;
    grow_seconds out of 0.2 to 5 or with beat_seconds; ahead_seconds that is not a number above 0 or comes without steady; a name_leader that is
    not {area: [4 numbers]}, names no area label, or repeats a name of name_at; no other page carries any of the four.
"""
import glob, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))

PB = 'greene-lead-up-1780'
BEAT_OPTS = ('beat_seconds', 'fade_routes', 'fade_seconds', 'end_fit', 'end_seconds', 'past_edge')
MOVE_OPTS = ('move_routes', 'grow_seconds', 'ahead_seconds', 'name_leader')
LINE5 = 'Numerous raids and skirmishes throughout this period. Americans win 13 of 18.'   # Morgan's own edit of 15 Dec 2026 (his upload of View lines, commit 0cc7f9b); Fix 11 follows his words


def beats():
    """The exporter's checks of the new options, on a copy of View 2's own settings."""
    import export_battles as EB
    fails = []
    W = EB.load()
    pb = [r for r in W['Playbacks'] if r['playback_id'] == 'greene-lead-up-1780'][0]
    built = json.load(open(os.path.join(ROOT, 'playbacks', 'greene-lead-up-1780', 'battle.json'), encoding='utf-8'))['views']
    st = {str(v['n']): {k: v[k] for k in EB.VIEW_KEYS if k in v} for v in built}   # the views' settings as the exporter read them
    good = EB.views(pb, W, json.loads(json.dumps(st)))
    if not good or good[1].get('beat_seconds') != 2: fails.append('format: View 2 lost beat_seconds in the export')
    bad = [('beat_seconds', 0), ('beat_seconds', 'two'), ('fade_routes', ['GL-CW-04']), ('fade_seconds', 3), ('end_fit', [-78.6, 31.75, -83.3, 36.3]),
           ('end_fit', [-83.3, 31.75, -78.6]), ('past_edge', 'yes')]
    for k, val in bad:
        s2 = json.loads(json.dumps(st)); s2['2'][k] = val
        try: EB.views(pb, W, s2); fails.append('format: stepper.2.%s = %r was not refused' % (k, val))
        except AssertionError: pass
    s2 = json.loads(json.dumps(st)); del s2['2']['beat_seconds']
    try: EB.views(pb, W, s2); fails.append('format: fade_routes with no beat_seconds was not refused')
    except AssertionError: pass
    s2 = json.loads(json.dumps(st)); s2['4']['end_seconds'] = 6
    try: EB.views(pb, W, s2); fails.append('format: end_seconds with no end_fit was not refused')
    except AssertionError: pass
    others = []
    for f in glob.glob(os.path.join(ROOT, 'playbacks', '*', 'battle.json')):
        if 'greene-lead-up-1780' in f or 'trenton-lead-up-1776' in f or 'trenton-aftermath-1777' in f: continue   # built from this page's settings (Prompt 4, 25 Dec 2026)
        b = json.load(open(f, encoding='utf-8'))
        for v in b.get('views') or []:
            if isinstance(v, dict) and any(k in v for k in BEAT_OPTS): others.append(os.path.basename(os.path.dirname(f)))
    if others: fails.append('inert: other pages carry the new options: %s' % ', '.join(sorted(set(others))))
    return fails, ['format: %d bad values refused; no other page carries the options' % (len(bad) + 2)]


def view3():
    import data_io
    fails = []; notes = []
    sheet = {s: [dict(zip(h, r)) for r in rows] for s, h, rows in data_io.read('Revolutionary War')}
    L = {(str(r['view']), str(r['order'])): r for r in sheet['View lines'] if r['playback_id'] == PB}
    five = L[('2', '5')]
    if five['text'] != LINE5: fails.append('data: View 2 line 5 reads %r' % five['text'])
    for r in L.values():
        for k in ('how written', 'notes'):
            if 'DRAFT FOR MORGAN' in (r.get(k) or ''): fails.append('data: "DRAFT FOR MORGAN" still on view %s line %s' % (r['view'], r['order']))
    clashes = {r['clash_id']: r for r in sheet['Clashes']}
    ties = [t.strip() for t in five['tie'].split(';')]
    won = {'US': 0, 'CR': 0}
    for t in ties:
        if t not in clashes: fails.append('data: line 5 names %s, not a clash' % t)
        else: won[clashes[t]['won_by']] = won.get(clashes[t]['won_by'], 0) + 1
    if len(ties) != 18 or won['US'] != 13 or won['CR'] != 5: fails.append('data: "13 of 18" does not hold: %d clashes, %s' % (len(ties), won))
    notes.append('data: line 5 ties %d clashes, won_by US %d, CR %d' % (len(ties), won['US'], won['CR']))
    built = json.load(open(os.path.join(ROOT, 'playbacks', PB, 'battle.json'), encoding='utf-8'))['views']
    v3 = [v for v in built if v['n'] == 3][0]
    if v3.get('seconds') != 39: fails.append('built: View 3 seconds is %r (39 wanted)' % v3.get('seconds'))
    if v3.get('end_seconds') != 6 or not v3.get('end_fit') or len(v3['end_fit']) != 4: fails.append('built: View 3 end_fit / end_seconds %r / %r' % (v3.get('end_fit'), v3.get('end_seconds')))
    # D-233 kept View 3 on every place of the page; Fix 7b (D-249) writes that list out, every place but View 2's Hillsborough (GLP38)
    allp = [p['id'] for p in json.load(open(os.path.join(ROOT, 'playbacks', PB, 'battle.json'), encoding='utf-8'))['places']]
    want3 = [x for x in allp if x != 'GLP38']
    if (v3.get('places') or allp) != want3: fails.append('built: View 3 places %r (every page place but GLP38 is wanted)' % v3.get('places'))
    pl = [r for r in sheet['Control places'] if 'GLP17' in [str(x) for x in r.values()]]
    if not pl or 'Savannah' not in [str(x) for x in pl[0].values()]: fails.append('data: GLP17 is not Savannah')
    return fails, notes


def moves():
    import export_battles as EB
    fails = []
    W = EB.load()
    pb = [r for r in W['Playbacks'] if r['playback_id'] == PB][0]
    built = json.load(open(os.path.join(ROOT, 'playbacks', PB, 'battle.json'), encoding='utf-8'))['views']
    st = {str(v['n']): {k: v[k] for k in EB.VIEW_KEYS if k in v} for v in built}
    good = EB.views(pb, W, json.loads(json.dumps(st)))
    if good[1].get('move_routes') != ['GL-CW-05'] or good[2].get('ahead_seconds') != 2 or good[2].get('grow_seconds') != 1.33:
        fails.append('format: the Fix 7 settings did not survive the export')
    bad = [('2', 'move_routes', 'GL-CW-05'), ('2', 'move_routes', ['GL-CW-04']), ('3', 'grow_seconds', 0), ('3', 'grow_seconds', 9), ('2', 'grow_seconds', 1.3),
           ('3', 'ahead_seconds', 0), ('3', 'ahead_seconds', 'two'), ('4', 'ahead_seconds', 2), ('1', 'name_leader', {'SOUTH CAROLINA': [-76.6, 33.75]}),
           ('1', 'name_leader', {'CAROLINA': [-76.6, 33.75, -79.3, 34.0]}), ('1', 'name_leader', {'NORTH CAROLINA': [-76.6, 33.75, -79.3, 34.0]}),
           ('1', 'name_leader', [-76.6, 33.75, -79.3, 34.0])]
    for n, k, val in bad:
        s2 = json.loads(json.dumps(st)); s2[n][k] = val
        try: EB.views(pb, W, s2); fails.append('format: stepper.%s.%s = %r was not refused' % (n, k, val))
        except AssertionError: pass
    for drop in ('still_at', 'beat_seconds'):
        s2 = json.loads(json.dumps(st)); del s2['2'][drop]
        if drop == 'beat_seconds': s2['2'].pop('fade_routes', None); s2['2'].pop('fade_seconds', None)
        try: EB.views(pb, W, s2); fails.append('format: move_routes with no %s was not refused' % drop)
        except AssertionError: pass
    others = []
    for f in glob.glob(os.path.join(ROOT, 'playbacks', '*', 'battle.json')):
        if PB in f or 'trenton-lead-up-1776' in f or 'trenton-aftermath-1777' in f: continue   # built from this page's settings (Prompt 4, 25 Dec 2026)
        for v in json.load(open(f, encoding='utf-8')).get('views') or []:
            if isinstance(v, dict) and any(k in v for k in MOVE_OPTS): others.append(os.path.basename(os.path.dirname(f)))
    if others: fails.append('inert: other pages carry the new options: %s' % ', '.join(sorted(set(others))))
    return fails, ['format: %d bad values refused; no other page carries the options' % (len(bad) + 2)]


def main():
    fails = []
    for f in (beats, view3, moves):
        x, n = f(); fails += x
        for q in n: print('    ' + q)
    for x in fails: print('FAIL ' + x)
    return 1 if fails else 0


if __name__ == '__main__':
    sys.exit(main())
