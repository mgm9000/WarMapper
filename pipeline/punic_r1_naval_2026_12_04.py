"""R-1 of Morgan's map review of 4 Dec 2026 (the naval rules; claude/punic-wars-map-review-prompts.md, issues G1, G2, F2, F3, F4, A1, A2, L6).

Morgan's answers the same morning: the rule is for the Punic Wars only; "you can have more than one ship icon, but tell me what each one is
for. I like the Trimene icon and the ship icon"; the berth of a fleet whose place is on land is worked out by the exporter ("Exporter works
it out"); no new mark for a ship lost ("No, the storm mark is enough").

This script sets the two values of the rule in the preset `punic-wars` (Sources and notes.xlsx, Playback presets), so every Punic Wars
playback takes them and no other war's battle changes:
  naval.offshore  True  the exporter gives a fleet standing on land a berth over the water (tools/export_battles.py, offshore), and the
                        check fails a naval symbol drawn on land (tools/consistency_check.py, naval_rules)
  naval.berth_km  BERTH how far off the coast the berth lies, in km, where the water allows (a narrow strait or bay gives less)

It also changes 14 Routes rows of Chapter 1 (Punic Wars.xlsx), the moves the new check found crossing land once the berths were in place:
  - six legs through the Strait of Messina become kind `strait` (a sea route that keeps SR-46's 1.5 km allowance all along, because no traced
    coast is finer than the strait is wide); their waypoints already round Capo Peloro and run down the channel, and are not changed;
  - eight sea legs get waypoints off the land they cut: round the north of Lipari (to and from Lipara), into the Gulf of Olbia past Capo
    Ceraso, round Cape Bon to Clupea, south of Cossyra (Pantelleria), past Favignana to Drepana. The ends stay the rows' own places (the
    exporter swaps them for the berths). Every route stays `low`; a note says what was added and why.

Safe to run again. Then: python3 tools/export_battles.py; python3 tools/build.py; python3 tools/export_battles.py --check;
python3 tools/consistency_check.py."""
import os, openpyxl
D = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'data', 'WarMapper battle data')
WHY = ('Morgan, map review of 4 Dec 2026 (G1, F2, A1): naval units never on land, offshore with a line to the shore. Answers of 4 Dec 2026: '
       'Punic Wars only; "Exporter works it out" (SR-53)')
BERTH = 8
VALUES = [
    ('naval.offshore', True, 'A fleet whose row places it on land (a port is a town\'s point) is drawn at a berth over the water, with a thin line and a dot '
                             'to its place; its routes start and end at the berth. The check fails a naval symbol drawn on land'),
    ('naval.berth_km', BERTH, 'How far off the coast a berth lies, in km, where the water allows: about a symbol\'s half-width at an orientation\'s view, '
                              'so the line to the port shows. A narrow strait or bay gives less'),
]
P = os.path.join(D, 'Sources and notes.xlsx'); wb = openpyxl.load_workbook(P); ws = wb['Playback presets']; C = {c.value: i + 1 for i, c in enumerate(ws[1])}
for key, val, what in VALUES:
    have = {(ws.cell(r, C['preset']).value, ws.cell(r, C['setting']).value): r for r in range(2, ws.max_row + 1)}
    r = have.get(('punic-wars', key))
    if r is None: r = max(x for (p, _), x in have.items() if p == 'punic-wars') + 1; ws.insert_rows(r)
    for k, v in (('preset', 'punic-wars'), ('setting', key), ('value', val), ('what it does', what), ('why', WHY)): ws.cell(r, C[k], v)
    print('preset punic-wars:', key, val)
wb.save(P)

# the routes (Punic Wars.xlsx, Routes): the middle waypoints (lat, lon), the ends kept from the row; None keeps the waypoints as they are
NOTE = ' R-1 (4 Dec 2026, SR-53): %s; inferred, low.'
ROUTES = {
    'RPW-M1a-SC-02': ('strait', None),
    'RPW-M1a-RF-03': ('strait', None),
    'RPW-M1a-RF-04': ('strait', None),
    'RPW-T1c-RF-06': ('strait', None),
    'RPW-T1e-RF-02': ('strait', None),
    'RPW-T1e-RF-11': ('strait', None),
    'RPW-M1a-BO-02': ('sea', '38.5449, 14.9105; 38.5350, 14.9800'),
    'RPW-M1a-HN-02': ('sea', '38.5449, 14.9105'),
    'RPW-T1c-RF-03': ('sea', '41.0000, 9.6800; 40.9550, 9.6650; 40.9350, 9.6000'),
    'RPW-T1c-CF-06': ('sea', '38.5446, 14.9710; 38.0800, 11.5800'),
    'RPW-T1e-RF-03': ('sea', '37.1003, 11.0536; 37.0600, 11.1100; 36.9500, 11.1500; 36.8683, 11.1685; 36.8450, 11.1300'),
    'RPW-T1e-RF-07': ('sea', '37.0850, 11.0750; 37.0600, 11.1100; 36.9500, 11.1500; 36.8683, 11.1685; 36.8450, 11.1300'),
    'RPW-T1e-RF-08': ('sea', '36.7464, 11.9436; 36.7210, 11.9900'),
    'RPW-T1f-CF-02': ('sea', '37.9594, 12.2554'),
}
WHAT = {'strait': 'kind strait: the leg runs through the Strait of Messina, so the traced coast\'s 1.5 km allowance holds all along',
        'sea': 'waypoints added so the fleet does not cross land (Lipari, the Gulf of Olbia, Cape Bon, Cossyra or Favignana)'}
P = os.path.join(D, 'Punic Wars.xlsx'); wb = openpyxl.load_workbook(P); ws = wb['Routes']; C = {c.value: i + 1 for i, c in enumerate(ws[1])}
WP = 'waypoints (lat, lon; ...)'; seen = set()
for r in range(2, ws.max_row + 1):
    rid = ws.cell(r, C['route_id']).value
    if rid not in ROUTES: continue
    kind, mid = ROUTES[rid]; seen.add(rid)
    ws.cell(r, C['kind'], kind)
    if mid is not None:
        pts = [q.strip() for q in str(ws.cell(r, C[WP]).value).split(';') if q.strip()]
        want = '; '.join([pts[0]] + [q.strip() for q in mid.split(';')] + [pts[-1]])
        if ws.cell(r, C[WP]).value != want: ws.cell(r, C[WP], want)
    note = ws.cell(r, C['notes']).value or ''; add = NOTE % WHAT[kind]
    if 'R-1 (4 Dec 2026' not in note: ws.cell(r, C['notes'], (note + add).strip())
    print('route', rid, kind, 'waypoints set' if mid else 'kind only')
assert seen == set(ROUTES), 'Routes not found: %s' % (set(ROUTES) - seen)
wb.save(P)

# the check fails (not only warns) on the seven Chapter 1 playbacks, which R-1 swept; R-12 sweeps the other thirteen and moves this to the preset
CH1 = ['pw1-sicily', 'mylae', 'pw1-fleets', 'ecnomus', 'pw1-africa', 'pw1-lilybaeum', 'aegates']
ws = wb['Playback settings']; C = {c.value: i + 1 for i, c in enumerate(ws[1])}
for pid in CH1:
    have = [r for r in range(2, ws.max_row + 1) if ws.cell(r, C['playback_id']).value == pid]
    r = next((x for x in have if ws.cell(x, C['setting']).value == 'naval.strict'), None)
    if r is None: r = max(have) + 1; ws.insert_rows(r)
    for k, v in (('playback_id', pid), ('setting', 'naval.strict'), ('value', True),
                 ('what it does', 'The naval check (SR-53) fails, rather than warns, when a fleet is drawn on land in this playback'),
                 ('why', 'R-1 of the map review of 4 Dec 2026 fixed Chapter 1; the other chapters are warned until R-12 sweeps them')): ws.cell(r, C[k], v)
    print('setting', pid, 'naval.strict True')
wb.save(P)
