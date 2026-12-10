"""N-9 of the second-round map review (claude/punic-wars-map-review-round2-prompts.md): split `pw2-italy-217-216` (2c-2) into two pages,
Spain and Italy. Safe to run any number of times: rows are found by id; new rows are added once; cells are set to the same values each time.

  python3 pipeline/punic_n9_spain_217_2026_12_10.py
  python3 tools/export_battles.py && python3 tools/build.py

Morgan (10 Dec 2026): "Separate into two maps: Spain and Italy." This reverses his C-8 answer ("(a) Short visit", 6 Dec 2026), which kept
Spain on 2c-2 with two camera visits. Everything C-8 built is kept: the fleet (T2c2-GS) and the army (T2c2-SA) apart, the rows, the routes,
the callouts, the origins and the September ordering dates; only the page they are drawn on changes.

Morgan's Step 0 answers (10 Dec 2026):
  (a) where: "Before Italy": Trasimene -> Spain 217 -> Italy 217-216 -> Cannae;
  (b) span: "Summer to autumn 217": the winter quarters as the opening state, the camp by Saguntum and Abelux at the end; 218 (Emporiae,
      Cissa), which Hannibal's march (2a) already draws, is one line of the opening text, no new rows;
  (c) the Italy page: "One line and a pointer" (its opening and its end summary);
  (d) the name: "2c-3: Spain, 217 BCE": playback pw2-spain-217, campaign PUN2-C3, title "Spain, 217 BCE: the Ebro and the road to Saguntum".

What moves to the new page (campaign PUN2-C2 -> PUN2-C3; playback pw2-italy-217-216 -> pw2-spain-217):
  Positions T2c2-GS-01 to 06, T2c2-SA-01 to 04, T2c2-HF-01, 02, T2c2-HD-01 to 03 (15); Routes RPW-T2c2-GS-02 to 06, RPW-T2c2-SA-02, 03,
  RPW-T2c2-HF-02, RPW-T2c2-HD-02, 03 (9); Events PWC-34, PWE-71, PWE-73, PWE-74; Clashes PWC-34; Tracks T2c2-GS, SA, HF, HD; the two Spain
  keyframes and the two boxes.callout settings. No position, route line, date, rating, source or result changes.
New rows: Campaigns PUN2-C3; Playbacks pw2-spain-217; Summaries (pw2-spain-217: two legs and the end); Next links NPW21 (Spain -> Italy);
the Spain page's Playback settings. Changed: Next links NPW15 (Trasimene now leads to Spain); the Trasimene bridge; the Italy page's subtitle,
opening text, third leg and end summary; its camera plan (the two visits out, renumbered 1 to 8); boxes.callout off on Italy.
"""
import os, json, openpyxl
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W = os.path.join(ROOT, 'data', 'WarMapper battle data', 'Punic Wars.xlsx')
IT, SP = 'pw2-italy-217-216', 'pw2-spain-217'
CAMP = 'PUN2-C3'
TITLE = 'Spain, 217 BCE: the Ebro and the road to Saguntum'
WHY = "N-9 (10 Dec 2026): Morgan, \"Separate into two maps: Spain and Italy\"; Step 0 answers"
BY = 'N-9 (10 Dec 2026): moved to the Spain page (pw2-spain-217, campaign PUN2-C3); nothing else changed. Claude (Opus 5.5).'

POS = ['T2c2-GS-01', 'T2c2-GS-02', 'T2c2-GS-03', 'T2c2-GS-04', 'T2c2-GS-05', 'T2c2-GS-06', 'T2c2-SA-01', 'T2c2-SA-02', 'T2c2-SA-03',
       'T2c2-SA-04', 'T2c2-HF-01', 'T2c2-HF-02', 'T2c2-HD-01', 'T2c2-HD-02', 'T2c2-HD-03']
ROUTES = ['RPW-T2c2-GS-02', 'RPW-T2c2-GS-03', 'RPW-T2c2-GS-04', 'RPW-T2c2-GS-05', 'RPW-T2c2-GS-06', 'RPW-T2c2-SA-02', 'RPW-T2c2-SA-03',
          'RPW-T2c2-HF-02', 'RPW-T2c2-HD-02', 'RPW-T2c2-HD-03']
EVENTS = ['PWC-34', 'PWE-71', 'PWE-73', 'PWE-74']
TRACKS = ['T2c2-GS', 'T2c2-SA', 'T2c2-HF', 'T2c2-HD']

PLAYBACK = dict(
    playback_id=SP, battle_file_id='pw2-spain-217-bce', campaign_id=CAMP, title=TITLE,
    subtitle="Gnaeus Scipio beats Hamilcar's fleet off the Ebro; the Scipios cross the river and camp by Saguntum",
    time_unit='day', time_zero='-0216-06-22', time_start='-0216-06-22', time_end='-0216-09-24', calendar_first='-0216-06-22',
    days_numbered='no', origin_lat=39.45, origin_lon=0.40, west=-2.5, south=36.9, east=3.6, north=42.4,
    opening_label='Spain, early summer 217 BCE',
    opening_text=("Early summer 217 BCE. In Spain Gnaeus Scipio, who landed at Emporiae in 218 and beat Hanno at Cissa (Polybius 3.76.1-7), has "
                  "wintered at Tarraco with his army and his fleet. Hasdrubal, Hannibal's brother, has wintered at New Carthage and manned forty "
                  "ships (Polybius 3.76.11-13, 3.95.2). In Italy Hannibal has just destroyed Flaminius's army at Lake Trasimene. Press play: the "
                  "map runs in two legs, slower while a force is on the move; each leg ends with a short stop."),
    calendar_note='Years, seasons and months as the sources give them; Roman calendar, not converted', date_precision='season')

LEGS = [
    ('-0216-06-22', '-0216-07-31', 'Summer 217: the fleets off the Ebro',
     "Hasdrubal comes up the coast with his army; off the Ebro Gnaeus Scipio's ships, manned by picked legionaries, beat Hamilcar's fleet."),
    ('-0216-08-01', '-0216-09-24', 'Autumn 217: over the Ebro to Saguntum',
     'Publius Scipio joins his brother; the first Roman army to cross the Ebro camps by Saguntum, the fleet beside it.'),
]
END_TEXT = ("In the summer of 217 Hasdrubal brought his army up the coast from New Carthage, with Hamilcar's forty ships beside it. Gnaeus Scipio "
            "would not meet him on land: he put the best of his soldiers aboard thirty-five ships as marines and attacked the fleet off the mouth "
            "of the Ebro. The Carthaginian crews ran their ships ashore and fled to the army; twenty-five of the forty were taken (Polybius "
            "3.95-96.6; Livy 22.19-20.2; Lazenby pp. 126-127). Livy alone tells of the Roman fleet's raids down the coast to New Carthage and "
            "Ebusus (Livy 22.20.3-21.8; Lazenby p. 127). In the autumn Publius Scipio came out with more ships and joined his brother at "
            "Tarraco. The brothers crossed the Ebro, which no Roman army had crossed before, and camped by the temple of Aphrodite about forty "
            "stades from Saguntum, the fleet coasting down beside them (Polybius 3.97; Livy 22.22.1-3). There a Spaniard, Abelux, talked the "
            "Carthaginian commander into handing over the hostages of the Spanish peoples, and gave them to the Scipios to send home (Polybius "
            "3.98-99; Livy 22.22.4-21).")
END_BRIDGE = ("Back in Italy, June 217. Three days after the news of the lake, word reaches Rome that Maharbal has destroyed four thousand "
              "cavalry that the other consul, Servilius, had sent ahead under Gaius Centenius, and Fabius Maximus is made dictator. Hannibal "
              "does not march on Rome: he crosses Umbria and Picenum and reaches the Adriatic on the tenth day (Polybius 3.85.7-86.9; Livy "
              "22.7.6-8.6). Next: Italy, 217 to 216 BCE: Fabius, the Falernian plain and the road to Cannae.")
TRASIMENE_BRIDGE = ('At Rome the praetor tells the crowd, "We have been beaten in a great battle" (Livy 22.7.8). In Spain, meanwhile, '
                    "Gnaeus Scipio has wintered at Tarraco, and Hasdrubal has manned a fleet at New Carthage "
                    "(Polybius 3.76.11-13, 3.95.2). Next: Spain, 217 BCE: the Ebro and the road to Saguntum.")
SPAIN_SENTENCE_OLD = ("In Spain Gnaeus Scipio beat Hamilcar's fleet off the Ebro in the summer of 217, and in the autumn he and his brother Publius "
                      "crossed the river for the first time and camped near Saguntum (Polybius 3.95-96.6; Livy 22.19-20.2; Polybius 3.97; Livy "
                      "22.22.1-3).")
SPAIN_SENTENCE_NEW = ("In Spain the Scipios beat Hamilcar's fleet off the Ebro and crossed the river for the first time: that is the page before, "
                      "Spain, 217 BCE.")
IT_OPEN_OLD = 'Press play: the map runs in four legs'
IT_OPEN_ADD = ("In Spain the Scipios hold the coast north of the Ebro; their summer and autumn of 217 are the page before, Spain, 217 BCE. ")
IT_SUBTITLE = 'Fabius, the Falernian plain, Gerunium and Minucius; the depot at Cannae'
IT_LEG3 = ('Autumn 217 to spring 216: Gerunium', 'Hannibal winters at Gerunium in Apulia; Minucius is drawn into a fight and saved by Fabius.')

SP_ABOUT = [
    "The events, the forces and who held what come from the Punic Wars workbook: Polybius (Book 3, W. R. Paton's translation), Livy (Book 22, the "
    "Loeb text, with the Penguin translation's pages), J. F. Lazenby's Hannibal's War (1978) and Adrian Goldsworthy's The Punic Wars (2000). "
    "Each item in the pane names its sources.",
    "Dates are printed as closely as the sources give them: a year, a season or a month. Inside them the order of events is the playback's, "
    "never printed as a day. Roman calendar, not converted.",
    "Each force is one symbol, labelled by its commander. A fleet is the galley; the Scipios' army sailing with the fleet as marines is its frame "
    "with the small ship. Routes follow the coast and the roads of the time where they can; no source gives them, so they are inferred and low. "
    "A force stays on the map, faded, after its last record.",
    "Where the sources or the modern books disagree, a small cross (†) marks the item and the Hypotheses sheet gives each reading. Where no "
    "source places a force, it is drawn inferred and low, with a wide circle.",
    "This page was part of 'Italy, 217 to 216 BCE' until 10 Dec 2026, when Spain was given its own page (N-9).",
    "The map is a WarMapper reconstruction of the Mediterranean, not a period map. Names are the ancient ones, with today's beneath when "
    "zoomed in (Map options > Place names).",
]
SP_KF = [
    ('-0216-06-22', '39.45, 0.40', 100, 3, "The opening: the Spanish coast from New Carthage to Tarraco at 100 km (Hasdrubal and Hamilcar's fleet "
                                          "set out up the coast; the Scipios at Tarraco). C-8's Spain view"),
    ('-0216-07-06', '40.70, 0.75', 50, 4, "The fleets meet off the mouth of the Ebro (PWC-34), Hasdrubal's army on the shore, at 50 km"),
    ('-0216-07-14', '39.25, 0.50', 100, 5, "Back to 100 km: the fleet home with its prizes, Hasdrubal back to New Carthage, Publius at Tarraco, the "
                                          "crossing of the Ebro and the camp by Saguntum (C-8's second Spain view)"),
]
# the Italy plan: C-8's ten keyframes less the two visits to Spain (3 and 6); old -> new number
IT_KF = {1: 1, 2: 2, 4: 3, 5: 4, 7: 5, 8: 6, 9: 7, 10: 8}
IT_KF_WHAT = {4: 'Italy at 100 km: Hannibal down the Adriatic into Apulia, Fabius from Tibur',
              7: 'To Gerunium at 50 km before Minucius takes the hill (PWC-32) and is ambushed (PWC-33); then the winter'}


def main():
    wb = openpyxl.load_workbook(W)

    def heads(ws): return {c.value: i + 1 for i, c in enumerate(ws[1]) if c.value}

    def find(ws, H, cond): return next((r for r in range(2, ws.max_row + 1) if cond(lambda k: ws.cell(r, H[k]).value)), None)

    def note(ws, H, r, col, add):
        n = str(ws.cell(r, H[col]).value or '')
        if add not in n: ws.cell(r, H[col]).value = (n + ' ' + add).strip()

    def append_copy(ws, src):
        r = ws.max_row + 1
        for c in range(1, ws.max_column + 1): ws.cell(r, c).value = ws.cell(src, c).value
        return r

    # Campaigns
    ws = wb['Campaigns']; H = heads(ws)
    r = find(ws, H, lambda g: g('campaign_id') == CAMP) or append_copy(ws, find(ws, H, lambda g: g('campaign_id') == 'PUN2-C2'))
    for k, v in (('campaign_id', CAMP), ('name', 'Second Punic War, 2c-3: ' + TITLE), ('start_date', '-0216-06-22'), ('end_date', '-0216-09-24'),
                 ('notes', 'Part of PUN2 (the Second Punic War). N-9 (10 Dec 2026): the Spanish rows of 2c-2 (PUN2-C2), given their own page at '
                           "Morgan's word (\"Separate into two maps: Spain and Italy\"); read before Italy 217-216.")):
        ws.cell(r, H[k]).value = v

    # Playbacks
    ws = wb['Playbacks']; H = heads(ws)
    r = find(ws, H, lambda g: g('playback_id') == SP) or append_copy(ws, find(ws, H, lambda g: g('playback_id') == IT))
    for k in H:
        if k != 'playback_id': ws.cell(r, H[k]).value = None
    for k, v in PLAYBACK.items(): ws.cell(r, H[k]).value = v
    r = find(ws, H, lambda g: g('playback_id') == IT); assert r
    ws.cell(r, H['subtitle']).value = IT_SUBTITLE
    t = str(ws.cell(r, H['opening_text']).value)
    if IT_OPEN_ADD not in t:
        assert IT_OPEN_OLD in t; ws.cell(r, H['opening_text']).value = t.replace(IT_OPEN_OLD, IT_OPEN_ADD + IT_OPEN_OLD)
    print('Campaigns %s; Playbacks %s (new), %s (subtitle, opening)' % (CAMP, SP, IT))

    # Positions, Routes, Events: the campaign
    for sh, key, ids, col in (('Positions', 'pos_id', POS, 'reviewer_notes'), ('Routes', 'route_id', ROUTES, 'notes'), ('Events', 'event_id', EVENTS, 'notes')):
        ws = wb[sh]; H = heads(ws)
        for i in ids:
            r = find(ws, H, lambda g: g(key) == i); assert r, i
            assert ws.cell(r, H['campaign_id']).value in ('PUN2-C2', CAMP), i
            ws.cell(r, H['campaign_id']).value = CAMP; note(ws, H, r, col, BY)
        print('%s: %d to %s' % (sh, len(ids), CAMP))

    # Clashes and Tracks: the playback
    ws = wb['Clashes']; H = heads(ws)
    r = find(ws, H, lambda g: g('clash_id') == 'PWC-34'); assert r
    ws.cell(r, H['playback_id']).value = SP; note(ws, H, r, 'notes', BY)
    ws = wb['Tracks']; H = heads(ws)
    for t in TRACKS:
        r = find(ws, H, lambda g: g('track_id') == t and g('playback_id') in (IT, SP)); assert r, t
        ws.cell(r, H['playback_id']).value = SP
    print('Clashes PWC-34; Tracks %s to %s' % (', '.join(TRACKS), SP))

    # Summaries: the Spain page's legs and end; the Italy page's third leg and end; the Trasimene bridge
    ws = wb['Summaries']; H = heads(ws)
    src = find(ws, H, lambda g: g('playback_id') == IT and g('kind') == 'leg'); assert src
    HOW = 'Written by Claude (Opus 5.5) from the loaded rows, 10 Dec 2026 (N-9); not yet reviewed by Morgan'
    for a, b, title, text in LEGS:
        r = find(ws, H, lambda g: g('playback_id') == SP and g('kind') == 'leg' and g('from') == a) or append_copy(ws, src)
        for k, v in (('playback_id', SP), ('kind', 'leg'), ('from', a), ('to', b), ('title', title), ('text', text), ('source_ids', None),
                     ('how written', HOW), ('bridge', None)):
            ws.cell(r, H[k]).value = v
    r = find(ws, H, lambda g: g('playback_id') == SP and g('kind') == 'end') or append_copy(ws, src)
    for k, v in (('playback_id', SP), ('kind', 'end'), ('from', '-0216-09-24'), ('to', '-0216-09-24'), ('title', 'Rome over the Ebro'),
                 ('text', END_TEXT), ('source_ids', 'S196; S227; S202; S226'), ('how written', HOW), ('bridge', END_BRIDGE)):
        ws.cell(r, H[k]).value = v
    r = find(ws, H, lambda g: g('playback_id') == IT and g('kind') == 'leg' and g('from') == '-0216-09-06'); assert r
    ws.cell(r, H['title']).value, ws.cell(r, H['text']).value = IT_LEG3
    r = find(ws, H, lambda g: g('playback_id') == IT and g('kind') == 'end'); assert r
    t = str(ws.cell(r, H['text']).value)
    if SPAIN_SENTENCE_NEW not in t:
        assert SPAIN_SENTENCE_OLD in t; ws.cell(r, H['text']).value = t.replace(SPAIN_SENTENCE_OLD, SPAIN_SENTENCE_NEW)
    r = find(ws, H, lambda g: g('playback_id') == 'trasimene' and g('kind') == 'end'); assert r
    ws.cell(r, H['bridge']).value = TRASIMENE_BRIDGE
    print('Summaries: %s legs and end; %s leg 3 and end; trasimene bridge' % (SP, IT))

    # Next links: Trasimene -> Spain (NPW15), Spain -> Italy (NPW21, new)
    ws = wb['Next links']; H = heads(ws)
    r = find(ws, H, lambda g: g('link_id') == 'NPW15'); assert r
    ws.cell(r, H['to_playback']).value = SP; ws.cell(r, H['label']).value = TITLE
    note(ws, H, r, 'notes', 'N-9 (10 Dec 2026): Trasimene now leads on to the Spain page, read before Italy 217-216.')
    r = find(ws, H, lambda g: g('link_id') == 'NPW21') or append_copy(ws, find(ws, H, lambda g: g('link_id') == 'NPW17'))
    for k, v in (('link_id', 'NPW21'), ('from_playback', SP), ('to_playback', IT),
                 ('label', 'Italy, 217 to 216 BCE: Fabius, the Falernian plain and the road to Cannae'), ('back_label', TITLE),
                 ('opens_at', None), ('back_opens_at', None), ('chapter', 'punic-2'),
                 ('notes', 'N-9 (10 Dec 2026): the Spain page leads on to Italy 217-216, which opens after the lake.')):
        ws.cell(r, H[k]).value = v
    # Nations: the page's two nations, as the Italy page has them (the key names a side's victory by its nation)
    ws = wb['Nations']; H = heads(ws)
    for n in ('Rome', 'Carthage'):
        src = find(ws, H, lambda g: g('playback_id') == IT and g('name') == n); assert src, n
        r = find(ws, H, lambda g: g('playback_id') == SP and g('name') == n) or append_copy(ws, src)
        ws.cell(r, H['playback_id']).value = SP
    print('Nations: Rome, Carthage on %s' % SP)
    print('Next links: NPW15 to %s; NPW21 (new) %s to %s' % (SP, SP, IT))

    # Playback settings
    ws = wb['Playback settings']; H = heads(ws)
    rows = lambda pb: [x for x in range(2, ws.max_row + 1) if ws.cell(x, H['playback_id']).value == pb]
    # the Italy plan: read C-8's keyframes, drop the two visits to Spain, renumber
    old = {}
    for x in rows(IT):
        k = str(ws.cell(x, H['setting']).value)
        if k.startswith('camera.keyframes.'):
            _, _, n, f = k.split('.', 3)
            old.setdefault(int(n), {})[f] = (ws.cell(x, H['value']).value, ws.cell(x, H['what it does']).value, ws.cell(x, H['why']).value)
    if len(old) == 10:   # first run: C-8's ten keyframes are still there
        for x in reversed(rows(IT)):
            k = str(ws.cell(x, H['setting']).value)
            if k.startswith('camera.keyframes.') or k in ('boxes.callout.seconds', 'boxes.callout.tracks'): ws.delete_rows(x)
        at = max(rows(IT)) + 1
        for o, n in sorted(IT_KF.items(), key=lambda p: p[1]):
            for f in ('at', 'centre', 'scale_km', 'ease_seconds'):
                v, what, why = old[o][f]
                if f == 'at':
                    what = IT_KF_WHAT.get(o, what); why = (why or '') + '; N-9 (10 Dec 2026): the two visits to Spain moved to pw2-spain-217'
                ws.insert_rows(at)
                for c, val in (('playback_id', IT), ('setting', 'camera.keyframes.%d.%s' % (n, f)), ('value', v), ('what it does', what), ('why', why)):
                    ws.cell(at, H[c]).value = val
                at += 1
    else:
        assert len(old) == len(IT_KF), old.keys()

    def put(key, val, what=None, why=None):
        r = next((x for x in rows(SP) if ws.cell(x, H['setting']).value == key), None)
        if r is None:
            r = ws.max_row + 1; ws.cell(r, H['playback_id']).value = SP; ws.cell(r, H['setting']).value = key
        ws.cell(r, H['value']).value = val; ws.cell(r, H['what it does']).value = what; ws.cell(r, H['why']).value = why
    BASE = ('based_on', 'clock_title', 'bases.1.id', 'bases.1.label', 'bases.1.short', 'bases.1.recon', 'bases.1.terrain', 'bases.2.use',
            'bases.2.id', 'orientation.flags.sides', 'orientation.legs.day_seconds', 'naval.strict')
    for x in rows(IT):
        k = ws.cell(x, H['setting']).value
        if k in BASE:
            v, what, why = ws.cell(x, H['value']).value, ws.cell(x, H['what it does']).value, ws.cell(x, H['why']).value
            put(k, v, what, why)
    put('page_title', TITLE)
    put('about', json.dumps(SP_ABOUT, ensure_ascii=False))
    for i, (at, c, km, ease, what) in enumerate(SP_KF, 1):
        put('camera.keyframes.%d.at' % i, at, what, WHY)
        put('camera.keyframes.%d.centre' % i, c)
        put('camera.keyframes.%d.scale_km' % i, km)
        put('camera.keyframes.%d.ease_seconds' % i, ease)
    put('camera.fit', False, 'Off: each keyframe shows its own ground', WHY)
    put('boxes.callout.seconds', 3, "A move's box (its waypoint's callout) shows for this long as its force arrives, as well as at the leg's end",
        'C-8 (6 Dec 2026), Morgan\'s IT1 (a): "a box each" for the Spanish moves; kept on the Spain page by N-9 (10 Dec 2026)')
    put('boxes.callout.tracks', json.dumps(['T2c2-GS', 'T2c2-SA']), "Only these forces' moves show their box as they arrive (the Romans)",
        "C-8 (6 Dec 2026); kept on the Spain page by N-9 (10 Dec 2026)")
    print('Playback settings: %s plan of %d keyframes, boxes.callout off; %s: %d rows' % (IT, len(IT_KF), SP, len(rows(SP))))
    wb.save(W)


if __name__ == '__main__':
    main()
