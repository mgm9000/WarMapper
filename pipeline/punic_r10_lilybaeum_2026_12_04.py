"""R-10 of Morgan's map review of 4 Dec 2026: `pw1-lilybaeum` (section 1f), issues L1 to L6. Safe to run any number of times: every row is
found by its id and written with the same values; a new row is added once.

    python3 pipeline/punic_r10_lilybaeum_2026_12_04.py

L2 (decided by Morgan, 4 Dec 2026, X-66: "Junius should return by Sea. per the history"). Nothing changes in T1f-RJ-06 or its route
RPW-T1f-RJ-06 (by sea, kind sea; PWH-103 reading b). What R-10 adds is the box: a callout on T1f-RJ-06, shown as Junius arrives (the player's
new `boxes.callout`, Morgan's "Show as it arrives", 4 Dec 2026). Diodorus 24.1.9-10 saves two of his ships and has him go to the army at
Lilybaeum without saying how; Lazenby p. 140 reads it as by sea with those two ships. The box says so.

W-22 (b), TR-18: Junius's convoy (a fleet) marched inland to Eryx (T1f-RJ-07), so a galley stood on the mountain. The convoy was lost; Polybius
1.55.5-6 has Junius back in the camp at Lilybaeum, then take Eryx by surprise. So the Eryx row goes to a ground force of its own, PW-T1f-RE
("Junius at Eryx"), which comes out of the army before Lilybaeum (origin `continues`, T1f-RA) at a new first row in the camp (T1f-RE-01,
inferred, low) and marches on R-4's road to Eryx (RPW-T1f-RJ-07, kept). The convoy's track ends at Lilybaeum with its two ships (stays).

L4 and the lifecycle (SR-55, W-23): an origin for every force that comes on after the opening, each from its own sources: the two Carthaginian
fleets fitted out at Carthage (Hannibal in 250, Polybius 1.44.1-2; Hanno in 241, 1.60.1-3: `raised`, drawn at Carthage with the camera on it);
Hamilcar Barca `arrives` with a box only (Morgan, 4 Dec 2026: "Box only": no source says where he set out from); the Roman army, Junius,
the Romans at Panormus and Lutatius `arrives`. A callout on each of the eight moves no event, callout or box named (the coverage check).
`lifecycle.strict` on.

L1, L3 (the camera plan, SR-54): 20 km, as Morgan asks: the opening on the Roman fleet from Panormus to Lilybaeum, then Carthage, the Aegusae
and Lilybaeum in one 20 km view as Hannibal sails from Africa; one step wider (50 km) for Junius's convoy and Carthalo in 249, where Messana and
Lilybaeum are 280 km apart; Hamilcar's raid of 247 followed at 20 km, a keyframe every three days of his voyage, each centred on the stretch
he sails in them (his drawn place on those days, measured on the page); back to 20 km for Hercte, Eryx, Lutatius and Hanno's fleet from
Carthage in 241. L5: measured, no setting needed (see the outcome note). L6: the storm off Camarina (PWE-35) already has its engagement box
(R-2); the "about" text names its mark.

No rating is raised. New ids: unit PW-T1f-RE, assignment A548, position T1f-RE-01.

Then: python3 tools/export_battles.py; python3 tools/build.py; python3 tools/export_battles.py --check; python3 tools/consistency_check.py."""
import json
import os
import openpyxl

D = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'data', 'WarMapper battle data')
W = os.path.join(D, 'Punic Wars.xlsx')
PB = 'pw1-lilybaeum'
NOTE = "R-10 (4 Dec 2026): callout written for Morgan's map review (L2, L4; the coverage check), from the row's own event and sources."
TB = "The playback's ordering inside the year the sources give; never printed as a day (date_precision year)."

# --- the eight unnamed moves, and Junius's return (L2) -----------------------------------------------------------------------------------
CALLOUT = {
    'T1f-CF-02': 'Sent from Carthage with 50 ships and 10,000 soldiers, Hannibal anchors at the Aegusae and waits for a wind to run into Lilybaeum (Polybius 1.44.1-2).',
    'T1f-CF-04': 'Hannibal slips out of Lilybaeum by night and joins Adherbal at Drepana (Polybius 1.46.1).',
    'T1f-CF-06': 'Carthalo, with 100 ships, falls on the Roman ships at anchor off Lilybaeum at dawn, burning some and towing others off (Polybius 1.53.2-4).',
    'T1f-RJ-02': 'Junius sails on from Messana to Syracuse to gather grain and ships, and sends the quaestors ahead with part of the convoy (Polybius 1.52.6-8).',
    'T1f-RJ-06': ('With the two ships the storm left him, Junius comes back to the camp before Lilybaeum by sea (Diodorus 24.1.9-10, '
                  'as Lazenby p. 140 reads him; Polybius 1.55.5).'),
    'T1f-HB-02': 'Hamilcar Barca sets out with the fleet to plunder Italy and lays waste the land of Locri and the Bruttians (Polybius 1.56.2-3).',
    'T1f-RL-02': "Lutatius takes the best of his soldiers aboard and crosses to Aegusa, across Hanno's way to Eryx (Polybius 1.60.3-4, 1.61.1).",
    'T1f-CH-02': 'Hanno, his ships laden with grain for the army at Eryx, puts in at the Holy Isle (Polybius 1.60.2-3).',
}
SOURCE_PAGES = {'T1f-RJ-02': 'S196 1.52.6-8', 'T1f-CF-02': 'S196 1.44.1-2', 'T1f-CF-04': 'S196 1.46.1', 'T1f-CF-06': 'S196 1.53.2-4',
                'T1f-HB-02': 'S196 1.56.2-3', 'T1f-RL-02': 'S196 1.60.3-4, 1.61.1', 'T1f-CH-02': 'S196 1.60.2-3'}

# The Opus audit of R-10's rows (5 Dec 2026; Morgan: "apply to PR143"): source_pages it corrected, set whatever the cell holds
AUDIT_PAGES = {'T1f-RL-02': 'S196 1.60.3-4, 1.61.1', 'T1f-RJ-06': 'S196 1.55.5; S215 24.1.9-10; S214 p. 140'}

# --- origins (L4; SR-55) --------------------------------------------------------------------------------------------------------------------
ORIGIN = {
    'T1f-RA': ('arrives', None, 'S196', 'The army meets the consuls and their 200 ships at Lilybaeum, and the siege begins by land and sea (Polybius 1.41.3-4).'),
    'T1f-CF': ('raised', None, 'S196', 'Fitted out at Carthage: 50 ships and 10,000 soldiers under Hannibal, sent to relieve Lilybaeum (Polybius 1.44.1-2).'),
    'T1f-RJ': ('arrives', None, 'S196', 'Sent from Rome with grain and supplies for the besiegers of Lilybaeum, escorted by 60 warships, Junius gathers more ships at Messana and comes on to Syracuse with 120 warships and about 800 transports (Polybius 1.52.5-6).'),
    'T1f-HB': ('arrives', None, 'S196; S216; S214',
               'Carthage appoints Hamilcar Barca to command and gives him the fleet (Polybius 1.56.1-2); he succeeds Carthalo and puts down mutinous mercenaries, '
               'in Sicily as Lazenby p. 145 reads Zonaras 8.16. '
               'No source says where he set out from.'),
    'T1f-RH': ('arrives', None, 'S196', 'The Romans camp in front of Panormus, about five stades from Hamilcar, and fight him on land for almost three years (Polybius 1.56.11).'),
    'T1f-RL': ('arrives', None, 'S196', 'Citizens pay for 200 quinqueremes; the consul Lutatius Catulus brings them to Sicily early in the summer (Polybius 1.59.6-9).'),
    'T1f-CH': ('raised', None, 'S196', 'Carthage fits out its ships, loads them with grain for the army at Eryx and puts Hanno in command (Polybius 1.60.1-3).'),
    'T1f-RE': ('continues', 'T1f-RA', 'S196; S215',
               'Back in the camp before Lilybaeum, Junius sets out from there by night and seizes Eryx by surprise, the town and the temple of Aphrodite '
               'on the summit (Polybius 1.55.5-8; Diodorus 24.1.10). No source says which men he took or how many.'),
}

# --- W-22 (b): Junius at Eryx, a ground force of its own ------------------------------------------------------------------------------------
UNIT = {'unit_id': 'PW-T1f-RE', 'unit_name': 'Junius at Eryx', 'map_label': 'Junius (Eryx)', 'side_id': 'PUN-ROM', 'nation': 'Rome',
        'branch': 'Infantry', 'echelon': 'Army', 'source_ids': 'S196; S215; S214', 'sourced?': 'yes',
        'notes': ("R-10 (4 Dec 2026; W-22 b): the men Junius took from the camp before Lilybaeum to seize Eryx (Polybius 1.55.5-6; Diodorus "
                  "24.1.10). Before, the Eryx row stood on the convoy's track, so a fleet marched inland. Size: no figure for the force at Eryx; "
                  "Diodorus 24.1.10 has him leave 800 men to hold Aegithallus (the audit of R-10, 5 Dec 2026).")}
ASSIGN = {'assign_id': 'A548', 'unit_id': 'PW-T1f-RE', 'commander': 'L. Junius Pullus (249; captured by Carthalo, Zonaras 8.15); later commanders not named',
          'strength / equipment': 'no figure for the force at Eryx; 800 left at Aegithallus (Diodorus 24.1.10)',
          'valid_from': '-0248-08-15', 'valid_to': '-0240-03-10', 'source_ids': 'S196; S215; S214; S216',
          'notes': 'R-10 row (track T1f-RE): the force that seized Eryx in 249, out of the army before Lilybaeum.'}
RE01 = {
    'pos_id': 'T1f-RE-01', 'campaign_id': 'PUN1-F', 'unit_id': 'PW-T1f-RE',
    'start_earliest': '-0248-08-15', 'start_latest': '-0248-08-15', 'end_earliest': '-0248-08-15', 'end_latest': '-0248-08-15', 'time_basis': TB,
    'activity': 'Junius sets out from the camp before Lilybaeum', 'place_description': 'Lilybaeum (modern Marsala), the Roman camp',
    'geometry': 'point', 'lat': 37.80273, 'lon': 12.42966, 'coord_source': 'modern_map', 'coord_precision_m': 2000,
    'coordinate_basis': 'Lilybaeum (PN-LILYBAEUM): the siege lines, Polybius 1.41 to 48; the camp Junius came back to (Polybius 1.55.5)',
    'coordinate_confidence': 'low', 'source_ids': 'S196; S215; S214', 'position_method': 'inferred', 'overall_confidence': 'low',
    'notes': ("R-10 (4 Dec 2026; W-22 b): the first row of the force Junius took to Eryx, in the camp he had come back to; the day is the "
              "playback's ordering between his return (1 Aug) and Eryx (1 Sep). Inferred, low: no source says how many men or when they set out."),
    'review_status': "Proposed by Opus (R-10), 4 Dec 2026, for Morgan's map review (W-22 b)", 'reviewer_notes': NOTE,
    'source_pages': 'S196 1.55.5-6; S215 24.1.10; S214 p. 140', 'date_precision': 'year',
}

# --- the camera plan (L1, L3; SR-54) --------------------------------------------------------------------------------------------------------
KF = [   # at, centre (lat, lon), scale_km, ease_seconds, why. Dates when a fleet sets out or a force sails were measured on the page as it plays
    ('-0249-07-01', '37.96, 12.89', 20, 3, 'L1: the opening at 20 km: the Roman fleet comes from Panormus to Lilybaeum (Polybius 1.41; Diodorus 24.1.1)'),
    ('-0249-07-18', '37.10, 10.85', 20, 6, "L1, L4: Carthage at 20 km, clear of the key, as Hannibal's fleet is fitted out there and sails (it sets out about 6 Aug)"),
    ('-0249-08-09', '37.60, 11.85', 20, 4, 'Cape Bon to the Aegusae, Lilybaeum and Drepana: Hannibal runs into Lilybaeum (the plan widens one step if the fleet needs it)'),
    ('-0249-09-08', '37.93, 12.55', 20, 5, 'Lilybaeum and Drepana: the winter and the battle of Drepana (249)'),
    ('-0248-05-15', '37.45, 14.00', 50, 6, 'One step wider (50 km): Junius at Messana and Carthalo at Lilybaeum at the same time, 280 km apart (L1: widen slowly)'),
    ('-0248-08-05', '37.95, 12.60', 20, 6, 'Back to 20 km: Junius at Lilybaeum and on to Eryx'),
    ('-0246-04-20', '38.03, 12.70', 20, 4, 'L3: Hamilcar Barca in Sicily (247)'),
    ('-0246-05-13', '38.10, 12.60', 20, 1, 'L3: the camera follows Hamilcar at 20 km; Africa leaves the view. Centre: the stretch he sails in the next three days, as the page plays it'),
    ('-0246-05-17', '38.21, 13.20', 20, 1, 'L3: following Hamilcar (round Cape San Vito, along the north coast)'),
    ('-0246-05-20', '38.20, 14.20', 20, 1, 'L3: following Hamilcar (the north coast)'),
    ('-0246-05-23', '38.24, 15.17', 20, 1, 'L3: following Hamilcar (towards the Strait of Messina)'),
    ('-0246-05-26', '38.07, 15.92', 20, 1, 'L3: following Hamilcar (through the strait and round the toe of Italy)'),
    ('-0246-05-29', '38.20, 16.22', 20, 1, 'L3: Hamilcar at Locri: the raid on Locri and the Bruttians'),
    ('-0246-06-17', '38.06, 16.08', 20, 1, 'L3: following Hamilcar (leaving Locri)'),
    ('-0246-06-21', '38.11, 15.55', 20, 1, 'L3: following Hamilcar (back through the strait)'),
    ('-0246-06-24', '38.26, 14.67', 20, 1, 'L3: following Hamilcar (the north coast of Sicily)'),
    ('-0246-06-27', '38.19, 13.74', 20, 1, 'L3: following Hamilcar (towards Panormus)'),
    ('-0246-06-30', '38.12, 13.30', 20, 1.5, 'Hercte and Panormus: Hamilcar on Hercte, the Romans camped before Panormus (247 to 244)'),
    ('-0243-05-01', '38.10, 12.97', 20, 5, 'Hercte to Eryx: Hamilcar by sea at night, the Romans on the summit and at the foot (244)'),
    ('-0241-05-15', '37.95, 12.45', 20, 5, 'Lutatius takes the harbour of Drepana and the roads of Lilybaeum (242)'),
    ('-0240-02-05', '37.10, 10.85', 20, 6, "L4: Carthage at 20 km as Hanno's fleet is fitted out there and sails (it sets out about 1 Mar 241)"),
    ('-0240-03-03', '37.60, 11.85', 20, 4, 'Cape Bon, the Holy Isle, the Aegusae, Drepana and Eryx: the last approach to the battle'),
]


def main():
    wb = openpyxl.load_workbook(W)
    def heads(ws):
        return {c.value: i + 1 for i, c in enumerate(ws[1]) if c.value}
    def find(ws, H, cond):
        return next((r for r in range(2, ws.max_row + 1) if cond(lambda k: ws.cell(r, H[k]).value)), None)

    # Positions: callouts; the new first row of Junius at Eryx; the Eryx row moves to that force
    ws = wb['Positions']; H = heads(ws)
    for pid, text in CALLOUT.items():
        r = find(ws, H, lambda g: g('pos_id') == pid); assert r, pid
        ws.cell(r, H['callout'], text)
        if pid in SOURCE_PAGES and not ws.cell(r, H['source_pages']).value: ws.cell(r, H['source_pages'], SOURCE_PAGES[pid])
        if pid in AUDIT_PAGES: ws.cell(r, H['source_pages'], AUDIT_PAGES[pid])
        n = str(ws.cell(r, H['notes']).value or '')
        if NOTE not in n: ws.cell(r, H['notes'], (n + ' ' + NOTE).strip())
    r = find(ws, H, lambda g: g('pos_id') == 'T1f-RJ-07'); assert r
    ws.cell(r, H['unit_id'], 'PW-T1f-RE')
    n = str(ws.cell(r, H['notes']).value or ''); add = "R-10 (4 Dec 2026; W-22 b): now the row of Junius's force at Eryx (PW-T1f-RE), not of the lost convoy."
    if add not in n: ws.cell(r, H['notes'], (n + ' ' + add).strip())
    r = find(ws, H, lambda g: g('pos_id') == 'T1f-RE-01')
    if r is None: r = ws.max_row + 1   # appended, so no row's own-row formulas shift
    vals = dict(RE01)
    vals['unit_name'] = '=INDEX(Units!$B:$B,MATCH(D%d,Units!$A:$A,0))' % r
    vals['side'] = '=INDEX(Units!$D:$D,MATCH(D%d,Units!$A:$A,0))' % r
    vals['map_link'] = '=IF(O%d="","",HYPERLINK("https://www.openstreetmap.org/?mlat="&O%d&"&mlon="&P%d&"#map=9/"&O%d&"/"&P%d,"Open map"))' % ((r,) * 5)
    for k, v in vals.items():
        if k in H: ws.cell(r, H[k], v)
    print('Positions: %d callouts; T1f-RE-01 (new); T1f-RJ-07 to PW-T1f-RE' % len(CALLOUT))

    # Routes: the march to Eryx belongs to the new force and starts at its first row
    ws = wb['Routes']; H = heads(ws)
    r = find(ws, H, lambda g: g('route_id') == 'RPW-T1f-RJ-07'); assert r
    ws.cell(r, H['unit_id'], 'PW-T1f-RE'); ws.cell(r, H['from_pos_id'], 'T1f-RE-01')
    n = str(ws.cell(r, H['notes']).value or ''); add = 'R-10 (4 Dec 2026; W-22 b): the march of Junius\'s force from the camp (T1f-RE-01); the line is R-4\'s, unchanged.'
    if add not in n: ws.cell(r, H['notes'], (n + ' ' + add).strip())
    print('Routes: RPW-T1f-RJ-07 to PW-T1f-RE, from T1f-RE-01')

    # Units and Assignments
    ws = wb['Units']; H = heads(ws)
    r = find(ws, H, lambda g: g('unit_id') == 'PW-T1f-RE')
    if r is None:
        rr = find(ws, H, lambda g: g('unit_id') == 'PW-T1f-CH'); ws.insert_rows(rr + 1); r = rr + 1
    for k, v in UNIT.items(): ws.cell(r, H[k], v)
    ws = wb['Assignments']; H = heads(ws)
    r = find(ws, H, lambda g: g('assign_id') == 'A548') or ws.max_row + 1
    for k, v in ASSIGN.items(): ws.cell(r, H[k], v)
    r = find(ws, H, lambda g: g('assign_id') == 'A367'); assert r
    ws.cell(r, H['valid_to'], '-0248-08-01')
    n = str(ws.cell(r, H['notes']).value or '')
    if 'R-10' not in n: ws.cell(r, H['notes'], n + ' R-10 (4 Dec 2026): ends at Lilybaeum; the force at Eryx is PW-T1f-RE (A548).')
    print('Units: PW-T1f-RE; Assignments: A548 (new), A367 valid_to')

    # Tracks: the convoy ends at Lilybaeum; the new track; the origins
    ws = wb['Tracks']; H = heads(ws)
    r = find(ws, H, lambda g: g('playback_id') == PB and g('track_id') == 'T1f-RJ'); assert r
    ws.cell(r, H['rows'], 'T1f-RJ-01; T1f-RJ-02; T1f-RJ-03; T1f-RJ-04; T1f-RJ-05; T1f-RJ-06')
    r = find(ws, H, lambda g: g('playback_id') == PB and g('track_id') == 'T1f-RE')
    if r is None:
        rr = find(ws, H, lambda g: g('playback_id') == PB and g('track_id') == 'T1f-CH'); ws.insert_rows(rr + 1); r = rr + 1
    for k, v in (('playback_id', PB), ('track_id', 'T1f-RE'), ('unit_id', 'PW-T1f-RE'), ('rows', 'T1f-RE-01; T1f-RJ-07'),
                 ('label', 'Junius (Eryx)'), ('echelon', 'army'), ('end_state', 'stays')): ws.cell(r, H[k], v)
    for tid, (kind, otr, src, text) in ORIGIN.items():
        r = find(ws, H, lambda g: g('playback_id') == PB and g('track_id') == tid); assert r, tid
        ws.cell(r, H['origin'], kind); ws.cell(r, H['origin_track'], otr); ws.cell(r, H['origin_at'], None)
        ws.cell(r, H['origin_text'], text); ws.cell(r, H['origin_sources'], src)
        assert ws.cell(r, H['end_state']).value == 'stays', tid
    print('Tracks: T1f-RJ rows; T1f-RE (new); origins for %d forces' % len(ORIGIN))

    # Events: Eryx seized names the new force's row (unchanged id)
    ws = wb['Events']; H = heads(ws)
    r = find(ws, H, lambda g: g('event_id') == 'PWP-20'); assert r
    assert 'T1f-RJ-07' in str(ws.cell(r, H['pos_ids']).value)

    # Playback settings: the camera plan, the move boxes, lifecycle.strict, the about text
    ws = wb['Playback settings']; H = heads(ws)
    def put(key, val, what=None, why=None):
        r = find(ws, H, lambda g: g('playback_id') == PB and g('setting') == key)
        if r is None:
            r = max(x for x in range(2, ws.max_row + 1) if ws.cell(x, H['playback_id']).value == PB) + 1; ws.insert_rows(r)
            ws.cell(r, H['playback_id'], PB); ws.cell(r, H['setting'], key)
        ws.cell(r, H['value'], val)
        if what: ws.cell(r, H['what it does'], what)
        if why: ws.cell(r, H['why'], why)
    WHY = "Morgan, map review of 4 Dec 2026 (L1 to L4); R-10 (4 Dec 2026)"
    for r in reversed(range(2, ws.max_row + 1)):   # a keyframe numbered past the plan (an earlier draft of it) goes
        k = str(ws.cell(r, H['setting']).value or '')
        if ws.cell(r, H['playback_id']).value == PB and k.startswith('camera.keyframes.') and int(k.split('.')[2]) > len(KF): ws.delete_rows(r)
    for i, (at, c, km, ease, what) in enumerate(KF, 1):
        put('camera.keyframes.%d.at' % i, at, what, WHY)
        put('camera.keyframes.%d.centre' % i, c)
        put('camera.keyframes.%d.scale_km' % i, km)
        put('camera.keyframes.%d.ease_seconds' % i, ease)
    put('boxes.callout.seconds', 3, "On this campaign in legs a move's box (its waypoint's callout) shows for this long as its force arrives, as well as at the leg's end",
        'Morgan, 4 Dec 2026 (R-10, L2: "Show as it arrives"); TR-30')
    put('lifecycle.strict', True, 'The lifecycle check (SR-55) fails, rather than warns, on a force with no origin or a move with no name', WHY)
    r = find(ws, H, lambda g: g('playback_id') == PB and g('setting') == 'about'); assert r
    about = json.loads(ws.cell(r, H['value']).value)
    about[2] = ("Each force is one symbol, labelled by its commander or by what the sources call it. Marches follow the roads and the ground, "
                "voyages keep to the coasts except where a crossing of open sea is much the shorter way (Africa to Sicily); no source gives these "
                "routes, so they are inferred and low. "
                "A galley is a fleet; a small sailing ship under a force's frame means it is aboard.")
    about[3] = ("A storm cloud marks where a fleet was lost in a storm, at about the place the sources name (off Camarina, 249: Junius's convoy), "
                "with a box as it comes on. A dagger (†) means the sources disagree; the Hypotheses sheet gives each reading.")
    ws.cell(r, H['value'], json.dumps(about, ensure_ascii=False))
    print('Playback settings (pw1-lilybaeum): camera plan (%d keyframes), boxes.callout.seconds, lifecycle.strict, about.3 and about.4' % len(KF))
    wb.save(W)


if __name__ == '__main__':
    main()
