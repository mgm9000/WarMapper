"""N-8 of the second-round map review (claude/punic-wars-map-review-round2-prompts.md): one map and one timeline for the march to Lake
Trasimene and the battle. Safe to run any number of times: rows are found by id; new rows are added once; cells are set to the same values
each time; rows that go are deleted only if they are still there.

  python3 pipeline/punic_n8_trasimene_merge_2026_12_10.py
  python3 tools/export_battles.py                                                                     # the route tool reads the workbook's points
  ITINERE=<itinere_roads.geojson> python3 pipeline/route_infer.py --routes RPW-T2c1-FL-01 --write      # Flaminius, Rome to Ariminum
  ITINERE=<itinere_roads.geojson> python3 pipeline/route_infer.py --routes RPW-T2c1-HA-07,RPW-T2c1-HA-08 --write   # the audit's moved point
  python3 tools/export_battles.py && python3 tools/build.py

Morgan's words (N-8): "Start at 100 km with Hannibal's army visible." "Where is Flaminius coming from?" "Start with info boxes explaining the
situation." "Scale to 50 km, then 20 km, as Hannibal and Flaminius approach each other at the end of leg 1." "Combine pw2-to-trasimene and
trasimene into one map and timeline."
His Step 0 answers (10 Dec 2026): "One page, one timeline"; "Keep 'trasimene'; old page redirects"; "Boxes on the map".

How (no change to warmapper-battle/1 or to a column): the battle `trasimene` keeps its phase clock; the march becomes its first four phases,
each with the month or season the sources give (Phases columns start, end, date_precision, season, as the siege of Carthage's phases since
2 Dec 2026); the battle's seven phases follow as phases 5 to 11. The march's rows (campaign PUN2-C1) move to the battle's campaign PUN2 and
name their phases (phase_from, phase_to, and phase_from_share, phase_to_share where several rows share a phase, N-5's columns). The two march
forces (T2c1-HA, T2c1-FL) end by merging into the bodies the battle draws at the camps.

Flaminius from Rome (Morgan: "Where is Flaminius coming from?"): a new row T2c1-FL-00 at Rome and a route to Ariminum. Read for it:
Livy 21.63.1-15 (Penguin pp. 90-91): he slips out of Rome before taking office, takes office at Ariminum, takes over the legions and marches
over the Apennines into Etruria; Polybius 3.75.6, 3.77.1 (depots at Ariminum and in Etruria; Flaminius advances through Etruria to Arretium,
Servilius to Ariminum: Polybius does not put Flaminius at Ariminum); Lazenby, Hannibal's War, p. 61 and Goldsworthy pp. 182-183 both follow
Livy (D-08). The route is the route method's (the Via Flaminia's line where Itiner-e draws it); no source gives it.
"""
import os, json, openpyxl
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W = os.path.join(ROOT, 'data', 'WarMapper battle data', 'Punic Wars.xlsx')
PB, OLD, CAMP_OLD, CAMP, BATTLE = 'trasimene', 'pw2-to-trasimene', 'PUN2-C1', 'PUN2', 'TRASIMENE'
TITLE = 'Battle of Lake Trasimene, 217 BCE: the march and the ambush'
WHY = "N-8 (10 Dec 2026): Morgan, \"Combine pw2-to-trasimene and trasimene into one map and timeline\"; Step 0: \"One page, one timeline\""
BY = 'N-8 (10 Dec 2026): moved from the march page (pw2-to-trasimene, campaign PUN2-C1) to the merged page trasimene (campaign PUN2). Claude (Opus 5.5).'
S_POLY, S_LIVY_LOEB, S_LIVY_PEN, S_LAZ, S_GOLD = 'S196', 'S227', 'S202', 'S226', 'S199'

# ---------------------------------------------------------------- the phases: four of the march, then the battle's seven
MARCH = [  # id, label, start, end, precision, season, text, basis, sources
    ('PH-PW-TSM1', 'Winter 218/217: two consuls bar the roads', '-0216-03-01', '-0216-03-15', 'month', None,
     "Hannibal has wintered among the Celts of the Po valley. Rome's new consuls are to bar the two roads south. Flaminius, fearing that the "
     "Senate will keep him in the city, slips out of Rome before taking office and takes up his consulship at Ariminum (Rimini), where the "
     "legions are to gather by the Ides of March.",
     "Polybius 3.75.6, 3.77.1-3; Livy 21.63.1-15 (Penguin pp. 90-91); Lazenby p. 61; Goldsworthy pp. 182-183. Polybius has Flaminius advance "
     "through Etruria to Arretium and names Ariminum only for Servilius; Livy has him take office at Ariminum and cross the Apennines from "
     "there. Both books follow Livy, and so does the map. Flaminius's place in Rome is the city itself; his date there is the playback's "
     "ordering, never printed.", 'S196; S227; S202; S226; S199'),
    ('PH-PW-TSM2', 'Spring: Flaminius over the Apennines to Arretium', '-0216-03-16', '-0216-05-10', 'season', 'spring',
     "Flaminius takes over the legions at Ariminum and leads them over the Apennines into Etruria, where he camps before Arretium (Arezzo). "
     "The other consul, Servilius, takes office in Rome and goes to Ariminum to watch the Adriatic road (he is not drawn).",
     "Livy 21.63.15, 22.1.4; Polybius 3.77.1-2, 3.80.1; Lazenby p. 61; Goldsworthy p. 182. No source gives Flaminius's way over the "
     "Apennines: the line is the route method's (inferred, low). Servilius stands at one place only and is not drawn (register D-55).",
     'S196; S227; S202; S226; S199'),
    ('PH-PW-TSM3', 'Late spring: over the Apennines and through the marshes', '-0216-05-11', '-0216-05-31', 'season', 'spring',
     "As the weather turns Hannibal leaves the Po valley, crosses the Apennines and takes the short way into Etruria, through the flooded "
     "marshes of the Arno: four days and three nights in water. He loses most of his pack animals and the sight of one eye, and rests his "
     "army near Faesulae (Fiesole).",
     "Polybius 3.78.6-79.12; Livy 22.2 (Penguin p. 96); Lazenby pp. 60-61; Goldsworthy p. 184. Which pass is not known: probably the "
     "Porretta (PWH-51). How long in the marshes: PWH-121. No source gives the month: Livy 22.1.1 has spring coming on, so the phase is "
     "printed as spring (the audit, 10 Dec 2026).", 'S196; S227; S202; S226; S199'),
    ('PH-PW-TSM4', 'June: past Arretium to the lake', '-0216-06-01', '-0216-06-20', 'month', None,
     "From near Faesulae Hannibal marches past the consul's camp at Arretium and burns the country to draw him on. Flaminius follows without "
     "waiting for Servilius, about a day behind. The road runs below Cortona and along the north shore of Lake Trasimene (Lago Trasimeno), "
     "where the hills come down to the water.",
     "Polybius 3.80.1-82.10, 3.83.6-7; Livy 22.3-4.1 (Penguin pp. 96-98); Lazenby pp. 62, 64; Goldsworthy pp. 185-187 (no more than a "
     "day's march behind). The two camps by the lake are the next phase's.", 'S196; S227; S202; S226; S199'),
]
BATTLE_PHASES = ['PH-PW-TS1', 'PH-PW-TS2', 'PH-PW-TS3', 'PH-PW-TS4', 'PH-PW-TS5', 'PH-PW-TS6', 'PH-PW-TS7']

# ---------------------------------------------------------------- the march rows on the phase clock: phase_from, phase_to, shares
ROWS = {
    'T2c1-HA-01': ('PH-PW-TSM1', 'PH-PW-TSM2', None, None),
    'T2c1-HA-02': ('PH-PW-TSM3', 'PH-PW-TSM3', None, 0.2),
    'T2c1-HA-03': ('PH-PW-TSM3', 'PH-PW-TSM3', 0.2, 0.45),
    'T2c1-HA-04': ('PH-PW-TSM3', 'PH-PW-TSM3', 0.45, 0.7),
    'T2c1-HA-05': ('PH-PW-TSM3', 'PH-PW-TSM4', 0.7, 0.2),
    'T2c1-HA-06': ('PH-PW-TSM4', 'PH-PW-TSM4', 0.2, 0.4),
    'T2c1-HA-07': ('PH-PW-TSM4', 'PH-PW-TSM4', 0.4, 0.6),
    'T2c1-HA-08': ('PH-PW-TSM4', 'PH-PW-TSM4', 0.6, None),
    'T2c1-FL-00': ('PH-PW-TSM1', 'PH-PW-TSM1', None, 0.4),
    'T2c1-FL-01': ('PH-PW-TSM1', 'PH-PW-TSM1', 0.4, None),
    'T2c1-FL-02': ('PH-PW-TSM2', 'PH-PW-TSM4', None, 0.45),
    'T2c1-FL-03': ('PH-PW-TSM4', 'PH-PW-TSM4', 0.45, 0.7),
    'T2c1-FL-04': ('PH-PW-TSM4', 'PH-PW-TSM4', 0.7, None),
    'T2c1-SE-01': (None, None, None, None),   # Servilius: not drawn (D-55); moves campaign with the rest
}
ROUTES = ['RPW-T2c1-HA-02', 'RPW-T2c1-HA-03', 'RPW-T2c1-HA-04', 'RPW-T2c1-HA-05', 'RPW-T2c1-HA-06', 'RPW-T2c1-HA-07', 'RPW-T2c1-HA-08',
          'RPW-T2c1-FL-02', 'RPW-T2c1-FL-03', 'RPW-T2c1-FL-04']

FL00 = dict(
    pos_id='T2c1-FL-00', campaign_id=CAMP, unit_id='PW-T2c1-FL', unit_name="Flaminius's army", side='PUN-ROM',
    start_earliest='-0216-03-01', start_latest='-0216-03-01', end_earliest='-0216-03-05', end_latest='-0216-03-05',
    time_basis='Before the Ides of March, when he took office at Ariminum (Livy 21.63.1, 21.63.5); the day is the playback\'s ordering, never printed.',
    activity='Leaves Rome before taking office, to take up his command at Ariminum',
    place_description='Rome', geometry='point', lat=41.8925, lon=12.4853, coord_source='named_place', coord_precision_m=2000,
    coordinate_basis='The city of Rome (the names index point); Livy names the city he slipped out of, not a place in it.',
    coordinate_confidence='high', source_ids='S227; S202; S226; S199',
    source_wording='Livy 21.63.5-6: he pretended business in the country and slipped away, to enter office at Ariminum, not in Rome.',
    position_method='stated', overall_confidence='low',
    notes=("N-8 (10 Dec 2026): Morgan, \"Where is Flaminius coming from?\" Livy 21.63.1-15 (Penguin pp. 90-91): Flaminius, consul designate, "
           "orders Sempronius's legions to be at Ariminum by the Ides of March, slips out of Rome before taking office, and takes office at "
           "Ariminum. Lazenby p. 61 and Goldsworthy p. 183 follow Livy. Polybius (3.77.1) does not say where Flaminius took office: he has him "
           "advance through Etruria to Arretium. The symbol at Rome is the consul himself: the legions are at Placentia and Cremona until they "
           "gather at Ariminum (not drawn). Rated low: the date is the playback's ordering, and Polybius is silent."),
    review_status='Needs review', reviewer_notes='N-8 (10 Dec 2026): new row, Claude (Opus 5.5).',
    source_pages='Livy 21.63.1, 21.63.5-6, 21.63.15 (Penguin pp. 90-91); Lazenby p. 61; Goldsworthy p. 183', date_precision='month',
    callout=("Flaminius slips out of Rome before taking office and takes up his consulship at Ariminum, where the legions gather "
             "(Livy 21.63; Lazenby p. 61)."),
    phase_from='PH-PW-TSM1', phase_to='PH-PW-TSM1')
FL01_ROUTE = dict(
    route_id='RPW-T2c1-FL-01', campaign_id=CAMP, unit_id='PW-T2c1-FL', kind='land', from_pos_id='T2c1-FL-00', to_pos_id='T2c1-FL-01',
    confidence='low', playback='yes', source_ids='S227; S199',
    notes=("N-8 (10 Dec 2026): Flaminius from Rome to Ariminum, to take office there (Livy 21.63.5-6). No source gives his road. The route "
           "method's line (SR-56); the Via Flaminia, which Flaminius had built as censor, ran from Rome to Ariminum (Goldsworthy p. 183)."))

# ---------------------------------------------------------------- the events: one box or two a phase
EVENTS = {   # event id: (phase, name, label, text, pos ids, sources, notes)
    'PWE-158': ('PH-PW-TSM1', 'Hannibal winters in the Po valley', 'Winter',
                "Hannibal winters among the Celts of the Po valley. When the weather turns he will cross the Apennines into Etruria by the "
                "short way, through the marshes of the Arno (Polybius 3.77.3, 3.78.6).",
                'T2c1-HA-01', 'S196; S226', 'N-8 (10 Dec 2026): the opening box for Hannibal (Morgan: "Start with info boxes explaining the situation"). Sources with pages: Polybius 3.77.3, 3.78.6; Lazenby p. 60.'),
    'PWE-159': ('PH-PW-TSM1', 'Flaminius leaves Rome for Ariminum', 'Rome',
                "The consul Flaminius slips out of Rome before taking office, takes up his command at Ariminum (Rimini) on the Ides of March, "
                "and will lead the legions over the Apennines to Arretium (Arezzo) (Livy 21.63; Lazenby p. 61). Polybius says only that he "
                "advanced through Etruria (3.77.1).",
                'T2c1-FL-00; T2c1-FL-01', 'S227; S202; S196; S226; S199',
                'N-8 (10 Dec 2026): the opening box for Flaminius (Morgan: "Where is Flaminius coming from?"). Sources with pages: Livy 21.63.1-15 (Penguin pp. 90-91); Polybius 3.77.1; Lazenby p. 61; Goldsworthy pp. 182-183.'),
}
LABELS = {'PWE-64': 'Arretium', 'PWE-65': 'The marshes', 'PWE-66': 'Past Arretium'}   # short names for the time bar, where long ones crowd each other out
MOVED_EVENTS = {   # existing march events: phase, pos ids, a box text where the summary needs more
    'PWE-64': ('PH-PW-TSM2', 'T2c1-FL-02', None),
    'PWE-65': ('PH-PW-TSM3', 'T2c1-HA-02; T2c1-HA-03; T2c1-HA-04; T2c1-HA-05', None),
    'PWE-66': ('PH-PW-TSM4', 'T2c1-HA-06; T2c1-HA-07; T2c1-HA-08; T2c1-FL-03; T2c1-FL-04',
               "From near Faesulae Hannibal marches past the consul at Arretium and burns the country to draw him on. Flaminius follows "
               "without waiting for Servilius. Ahead the road runs below Cortona and along the north shore of Lake Trasimene, under the hills."),
}

# ---------------------------------------------------------------- the two march forces end in the battle's bodies
TRACK_END = {
    'T2c1-HA': ('PW-TS-LIB', "Hannibal halts at the far end of the narrow shore and camps on the hill there with his Spaniards and Africans "
                             "(Polybius 3.83.2). From here his army is drawn as its bodies.", 'S196; S226; S199'),
    'T2c1-FL': ('PW-TS-RMAIN', "Flaminius reaches the lake very late in the day and camps close to it (Polybius 3.83.7; Livy 22.4.4). From "
                               "here his army is drawn as its van, main body and rear.", 'S196; S227; S202'),
}

PLAYBACK = dict(
    title=TITLE, subtitle='Over the Apennines and past Flaminius in the spring; the ambush on the shore in June',
    time_end='-0216-06-01 11:00', origin_lat=43.168, origin_lon=12.187, west=8.0, south=41.4, east=13.2, north=45.6,
    opening_label='Winter 218/217 BCE',
    opening_text=("Winter 218/217 BCE. After the Trebia Hannibal has wintered among the Celts of the Po valley (Polybius 3.77.3). Rome has new "
                  "consuls to bar the two roads south: Flaminius, who goes to Arretium (Arezzo) in Etruria by way of Ariminum (Rimini), and "
                  "Servilius, who goes to Ariminum on the Adriatic (Livy 21.63; Polybius 3.77.1-2). Press play: four phases follow the march, "
                  "from March to the evening the two armies camp by Lake Trasimene, and seven tell the battle. No source gives a place on the "
                  "ground at the lake, so every position there is drawn and marked doubtful."),
    calendar_note=("Roman calendar, not converted. The march's phases carry the month or season the sources give. Goldsworthy (p. 181) and "
                   "Lazenby (p. 60, from Ovid) put the battle about the 21st of June; the day is not shown."))

CAMERA = [  # at, centre, scale, ease, what
    ('phase:PH-PW-TSM1', '43.95, 11.10', 100, 3, "The opening at 100 km: Hannibal in the Po valley, Flaminius at Rome, Ariminum and Arretium "
                                                 "(Morgan: \"Start at 100 km with Hannibal's army visible\"). The map's north edge holds the "
                                                 "camera south of this centre (TR-33)"),
    ('phase:PH-PW-TSM3+12', '43.55, 11.60', 50, 6, "50 km as Hannibal crosses the Apennines toward Flaminius at Arretium, the old page's first leg (Morgan: \"Scale to "
                                                    "50 km, then 20 km, as Hannibal and Flaminius approach each other at the end of leg 1\")"),
    ('phase:PH-PW-TSM4+12', '43.27, 12.03', 20, 4, '20 km as Hannibal sets out past Arretium and the two armies close on the lake'),
    ('phase:PH-PW-TS1', '43.150, 12.125', 5, 5, "5 km on the lake as the battle's phases begin (C-7's opening view)"),
    ('phase:PH-PW-TS1+30', '43.172, 12.130', 2, 22, "2 km for the ambush (C-7)"),
]
ABOUT_2 = ("The clock counts phases. The first four follow the march from March to June 217, each printed with the month or season the sources "
           "give; the moves inside a phase are in the order the sources tell them, and their days are never printed. The ancient writers give "
           "the battle first light, about three hours of fighting and the mist lifting, and no other hour, so its seven phases are stretches of "
           "the battle in the order Polybius and Livy tell it; the pane says what each rests on. Roman calendar: June. Goldsworthy (p. 181) and "
           "Lazenby (p. 60, from Ovid) put the battle about the 21st of the month; the day is not shown.")
ABOUT_8 = ("This page joined the march page, 'Into Etruria, spring 217 BCE' (2c-1), on 10 Dec 2026 (N-8), so that the march and the battle are "
           "one map and one timeline. On the march each force is one symbol, labelled by its commander; its route follows the roads of the time "
           "or the lie of the ground, and no source gives it, so it is inferred and low. At the lake each army is drawn as its bodies.")
TEXTS_INFERRED = ("Worked out, not read in a source. On the march: a place between two that the sources name. At the lake: the order is from "
                  "Polybius and Livy (which side of the valley, who closed the entrance, who was in the narrows and who in the valley); no "
                  "source gives a place on the ground, a distance or a length, so the place and the size are drawn for this playback, against "
                  "today's shore.")
FOUND_ESTIMATE = 'drawn for this playback from the order Polybius and Livy give, or between two places they name; no source gives the place'
TERRAIN_7 = None

# ---------------------------------------------------------------- the Opus audit of 10 Dec 2026 (Morgan: "add the fixes to 182 now")
AUDIT = 'The audit (Opus, 10 Dec 2026), applied on Morgan\'s word ("add the fixes to 182 now"). Claude (Opus 5.5).'
POS_FIX = {
    'T2c1-HA-07': dict(lat=43.235, lon=12.005, coord_precision_m=5000,
                       place_description='Between Cortona and the lake, with the town and its hills on his left and the lake on his right '
                                         '(Polybius 3.82.9; Livy 22.4.1)',
                       coordinate_basis='Between Cortona and the lake, by Ossaia and Terontola: Polybius 3.82.9 has Cortona on his left and '
                                        'the lake on his right; Livy 22.4.1 has him lay waste the land between Cortona and the lake',
                       _note='Moved from 43.25, 11.95 (west of Cortona) to the gap between Cortona and the lake.'),
    'T2c1-FL-01': dict(activity='Takes over the army at Ariminum (Livy 21.63.15; Lazenby p. 61)',
                       source_pages='Livy 21.63.2, 21.63.13-15; Lazenby p. 61',
                       _note='Citation: Livy 21.63.15 and Lazenby p. 61, as the other rows (was 21.63.1 and p. 62).'),
    'T2c1-FL-02': dict(coord_precision_m=3000,
                       _note='Precision 3 km, not 1 km: Polybius 3.77.1 puts the camp before Arretium, not in the town.'),
}
PWH = dict(
    hypothesis_id='PWH-131', battle_id=BATTLE,
    question='By which way did Flaminius reach Arretium in the spring of 217?',
    reading_a='a) From Rome to Ariminum, where he took office and took over the legions, then over the Apennines into Etruria: Livy 21.63.2, '
              '21.63.5-6, 21.63.15, 22.2.1; Lazenby p. 61; Goldsworthy pp. 182-183.',
    reading_b='b) Polybius 3.77.1 says only that he advanced through Etruria and camped before Arretium; he names no starting place, and puts '
              'Servilius at Ariminum (3.77.2).',
    reading_c=None,
    evidence_for='Livy alone gives the starting place and the way; Polybius gives no other. The Senate\'s complaint that Flaminius took office '
                 'away from Rome (Livy 22.1.5-7) fits Livy\'s story. Polybius 3.75.6 names Ariminum as one of the two supply bases.',
    evidence_against='Polybius, the older writer, does not put Flaminius at Ariminum.',
    adopted_reading='a', adopted_because='D-08: Lazenby (p. 61) and Goldsworthy (pp. 182-183) follow Livy. No dagger: Polybius gives no other '
                                         'place to point at, so the reading is in this table and in the first phase\'s text only.',
    confidence='low', status='Decided', decided_by='Morgan', decided_on='2026-12-10', reviewed_on='2026-12-10',
    rows='T2c1-FL-00; T2c1-FL-01; T2c1-FL-02; RPW-T2c1-FL-01; RPW-T2c1-FL-02', source_ids='S196; S227; S202; S226; S199',
    history='New in N-8 (Opus 5.5, 10 Dec 2026), from the Opus audit; Morgan took the audit\'s fixes the same day (register D-123 (3)).')   # filled from the old page's region terrain (tile zoom 7), so the march keeps its relief

COURSE_SLOT = dict(title='Battle of Lake Trasimene: the march and the ambush', dates='spring to June 217 BCE (Roman calendar)',
                   amh='Polybius, Histories, Book 3, chapters 77 to 85; Livy, Book 21, chapter 63, and Book 22, chapters 1 to 7')
COURSE_ABOUT_OLD = ('Twelve sections, read in order: Hannibal\'s march, five land battles and the campaigns between them. All twelve are built: '
                    'the five battles (the Trebia, Lake Trasimene, Cannae, the Metaurus and Zama) and the seven campaigns, each ending with a '
                    'summary and a Next button. Spain in 217 has its own section, read before Italy 217-216 (10 Dec 2026).')
COURSE_ABOUT_NEW = ('Eleven sections, read in order: Hannibal\'s march, five land battles and the campaigns between them. All eleven are built: '
                    'the five battles (the Trebia, Lake Trasimene, Cannae, the Metaurus and Zama) and the six campaigns, each ending with a '
                    'summary and a Next button. Spain in 217 has its own section, read before Italy 217-216 (10 Dec 2026). The march to Lake '
                    'Trasimene and the battle are one section, one map and one timeline (10 Dec 2026).')
TREBIA_NEXT_OLD = 'Next: Into Etruria, spring 217 BCE: the Apennines to Lake Trasimene.'
TREBIA_NEXT_NEW = 'Next: ' + TITLE + '.'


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

    def drop(ws, H, cond, what):
        n = 0
        for r in reversed(range(2, ws.max_row + 1)):
            if cond(lambda k: ws.cell(r, H[k]).value): ws.delete_rows(r); n += 1
        print('%s: %d row(s) removed (%s)' % (ws.title, n, what))

    # Phases: the march's four, then the battle's seven renumbered
    ws = wb['Phases']; H = heads(ws)
    src = find(ws, H, lambda g: g('phase_id') == 'PH-PW-TS1'); assert src
    for i, (pid, label, a, b, prec, season, text, basis, srcs) in enumerate(MARCH, 1):
        r = find(ws, H, lambda g: g('phase_id') == pid) or append_copy(ws, src)
        for k, v in (('phase_id', pid), ('battle_id', BATTLE), ('label', label), ('start', a), ('end', b), ('source_ids', srcs),
                     ('notes', 'N-8 (10 Dec 2026): a march phase of the merged page, from the rows of the old page pw2-to-trasimene (2c-1); '
                               'dated as the siege of Carthage\'s phases are. Written by Claude (Opus 5.5); not yet reviewed by Morgan.'),
                     ('n', i), ('text', text), ('basis', basis), ('date_precision', prec), ('season', season)):
            ws.cell(r, H[k]).value = v
    for j, pid in enumerate(BATTLE_PHASES, len(MARCH) + 1):
        r = find(ws, H, lambda g: g('phase_id') == pid); assert r, pid
        ws.cell(r, H['n']).value = j
    print('Phases: PH-PW-TSM1 to 4 (new), the battle\'s seven renumbered 5 to 11')

    # Positions: the new row at Rome; the march rows to campaign PUN2 and their phases
    ws = wb['Positions']; H = heads(ws)
    r = find(ws, H, lambda g: g('pos_id') == 'T2c1-FL-00')
    if not r:
        r = append_copy(ws, find(ws, H, lambda g: g('pos_id') == 'T2c1-FL-01'))
        for k in H:
            if k != 'pos_id': ws.cell(r, H[k]).value = None
    for k, v in FL00.items(): ws.cell(r, H[k]).value = v
    for pid, (pf, pt, sf, st) in ROWS.items():
        r = find(ws, H, lambda g: g('pos_id') == pid); assert r, pid
        assert ws.cell(r, H['campaign_id']).value in (CAMP_OLD, CAMP), pid
        ws.cell(r, H['campaign_id']).value = CAMP
        ws.cell(r, H['phase_from']).value = pf; ws.cell(r, H['phase_to']).value = pt
        ws.cell(r, H['phase_from_share']).value = sf; ws.cell(r, H['phase_to_share']).value = st
        if pid != 'T2c1-FL-00': note(ws, H, r, 'reviewer_notes', BY)
    for pid, fx in POS_FIX.items():
        r = find(ws, H, lambda g: g('pos_id') == pid); assert r, pid
        for k, v in fx.items():
            if k != '_note': ws.cell(r, H[k]).value = v
        note(ws, H, r, 'reviewer_notes', fx['_note'] + ' ' + AUDIT)
    print('Positions: T2c1-FL-00 (new); %d march rows to %s with their phases; the audit\'s fixes to %s' % (len(ROWS) - 1, CAMP, ', '.join(POS_FIX)))

    # Routes: to campaign PUN2; the new Rome to Ariminum leg (its line is drawn by route_infer.py)
    ws = wb['Routes']; H = heads(ws)
    for rid in ROUTES:
        r = find(ws, H, lambda g: g('route_id') == rid); assert r, rid
        ws.cell(r, H['campaign_id']).value = CAMP; note(ws, H, r, 'notes', BY)
    r = find(ws, H, lambda g: g('route_id') == 'RPW-T2c1-FL-01')
    if not r:
        r = append_copy(ws, find(ws, H, lambda g: g('route_id') == 'RPW-T2c1-FL-02'))
        for k in H:
            if k != 'route_id': ws.cell(r, H[k]).value = None
        ws.cell(r, H['waypoints (lat, lon; ...)']).value = '41.89250, 12.48530; 44.05896, 12.56319'   # straight until route_infer.py draws it
        ws.cell(r, H['route_method']).value = 'straight'
        ws.cell(r, H['route_basis']).value = 'straight until the route method is run (N-8)'
    for k, v in FL01_ROUTE.items(): ws.cell(r, H[k]).value = v
    # the audit moved T2c1-HA-07: the two legs that meet it start again from straight lines to its new point, for route_infer.py to redraw
    hp = POS_FIX['T2c1-HA-07']; mid = '%.5f, %.5f' % (hp['lat'], hp['lon'])
    for rid, ends in (('RPW-T2c1-HA-07', ('43.40000, 11.80000', mid)), ('RPW-T2c1-HA-08', (mid, '43.15550, 12.19900'))):
        r = find(ws, H, lambda g: g('route_id') == rid); assert r, rid
        w = [x.strip() for x in str(ws.cell(r, H['waypoints (lat, lon; ...)']).value).split(';')]
        if mid not in (w[0], w[-1]):
            ws.cell(r, H['waypoints (lat, lon; ...)']).value = '; '.join(ends)
            ws.cell(r, H['route_method']).value = 'straight'; ws.cell(r, H['route_basis']).value = 'straight until the route method is run (the audit, N-8)'
            note(ws, H, r, 'notes', 'The audit (10 Dec 2026): redrawn to the moved point T2c1-HA-07.')
    print('Routes: %d to %s; RPW-T2c1-FL-01 (new)' % (len(ROUTES), CAMP))

    # Events: the march's to the battle (campaign, battle, phase, rows); two new opening boxes; the battle-ahead mark goes
    ws = wb['Events']; H = heads(ws)
    for eid, (ph, rows, txt) in MOVED_EVENTS.items():
        r = find(ws, H, lambda g: g('event_id') == eid); assert r, eid
        ws.cell(r, H['campaign_id']).value = CAMP; ws.cell(r, H['battle_id']).value = BATTLE; ws.cell(r, H['phase_from']).value = ph
        ws.cell(r, H['pos_ids']).value = rows; ws.cell(r, H['playback_at']).value = None
        if txt: ws.cell(r, H['playback_text']).value = txt
        ws.cell(r, H['playback_label']).value = LABELS[eid]
        note(ws, H, r, 'notes', 'N-8 (10 Dec 2026): a phase of the merged page trasimene; its rows named, so its box stands beside them.')
    src = find(ws, H, lambda g: g('event_id') == 'PWE-64')
    for eid, (ph, name, label, txt, rows, srcs, nt) in EVENTS.items():
        r = find(ws, H, lambda g: g('event_id') == eid) or append_copy(ws, src)
        for k in H:
            if k != 'event_id': ws.cell(r, H[k]).value = None
        for k, v in (('event_id', eid), ('campaign_id', CAMP), ('battle_id', BATTLE), ('time_earliest', '-0216-03-01'), ('time_latest', '-0216-03-15'),
                     ('name', name), ('summary', txt), ('pos_ids', rows), ('source_ids', srcs), ('timeline', 'name'), ('playback_label', label),
                     ('phase_from', ph), ('date_precision', 'month'), ('notes', nt)):
            ws.cell(r, H[k]).value = v
    drop(ws, H, lambda g: g('event_id') == 'B9-2c1', "the old page's battle-ahead mark: the battle is now on the same page")
    print('Events: PWE-64, 65, 66 to the battle; PWE-158, PWE-159 (new)')

    ws = wb['Clashes']; H = heads(ws)
    drop(ws, H, lambda g: g('clash_id') == 'B9-2c1', "the old page's battle-ahead mark")

    # Hypotheses: the dagger for the other site of the battle (PWH-05) shows from the battle's first phase, not over the march at 100 km
    ws = wb['Hypotheses']; H = heads(ws)
    r = find(ws, H, lambda g: g('hypothesis_id') == 'PWH-05'); assert r
    ws.cell(r, H['alt_from']).value = '-0216-06-01 04:00'
    note(ws, H, r, 'history', 'N-8 (10 Dec 2026): the dagger shows from the battle\'s first phase (phase 5 of the merged page), not over the march.')
    r = find(ws, H, lambda g: g('hypothesis_id') == PWH['hypothesis_id']) or append_copy(ws, find(ws, H, lambda g: g('hypothesis_id') == 'PWH-05'))
    for k in H: ws.cell(r, H[k]).value = PWH.get(k)
    print('Hypotheses: PWH-05 alt_from the battle\'s first phase; PWH-131 (new, Flaminius\'s way: no dagger)')

    # Tracks: the march forces on the merged page, ending in the battle's bodies
    ws = wb['Tracks']; H = heads(ws)
    for tid, (into, txt, srcs) in TRACK_END.items():
        r = find(ws, H, lambda g: g('track_id') == tid); assert r, tid
        ws.cell(r, H['playback_id']).value = PB
        for k, v in (('end_state', 'merges'), ('end_into', into), ('end_text', txt), ('end_sources', srcs), ('end_event', None)):
            ws.cell(r, H[k]).value = v
        if tid == 'T2c1-FL':
            rows = [x.strip() for x in str(ws.cell(r, H['rows']).value).split(';')]
            if 'T2c1-FL-00' not in rows: ws.cell(r, H['rows']).value = '; '.join(['T2c1-FL-00'] + rows)
    print('Tracks: T2c1-HA, T2c1-FL to %s, ending in merges' % PB)

    # Assignments: Flaminius's from the start of the page (he is consul designate in Rome before the Ides)
    ws = wb['Assignments']; H = heads(ws)
    r = find(ws, H, lambda g: g('assign_id') == 'A496'); assert r
    if r:
        ws.cell(r, H['valid_from']).value = '-0216-03-01'
        note(ws, H, r, 'notes', 'N-8 (10 Dec 2026): from 1 Mar 217 (the row at Rome, T2c1-FL-00): consul designate until the Ides of March.')
        print('Assignments: A496 from -0216-03-01')

    # Playbacks: the merged page; the old row goes
    ws = wb['Playbacks']; H = heads(ws)
    r = find(ws, H, lambda g: g('playback_id') == PB); assert r
    for k, v in PLAYBACK.items(): ws.cell(r, H[k]).value = v
    drop(ws, H, lambda g: g('playback_id') == OLD, 'the old march page, merged into trasimene')

    # Campaigns: PUN2-C1 holds no rows now
    ws = wb['Campaigns']; H = heads(ws)
    r = find(ws, H, lambda g: g('campaign_id') == CAMP_OLD)
    if r: note(ws, H, r, 'notes', 'N-8 (10 Dec 2026): merged into the battle trasimene (campaign PUN2); no rows are left in this campaign.')

    # Summaries: the old page's legs and end go (the phase texts carry them); the Trebia's bridge names the merged page
    ws = wb['Summaries']; H = heads(ws)
    drop(ws, H, lambda g: g('playback_id') == OLD, "the old page's two legs and end; the merged page's phases and end summary tell it")
    r = find(ws, H, lambda g: g('playback_id') == 'trebia' and g('kind') == 'end'); assert r
    b = str(ws.cell(r, H['bridge']).value)
    if TREBIA_NEXT_NEW not in b:
        assert TREBIA_NEXT_OLD in b; ws.cell(r, H['bridge']).value = b.replace(TREBIA_NEXT_OLD, TREBIA_NEXT_NEW)
    print('Summaries: the Trebia bridge leads to %s' % PB)

    ws = wb['Nations']; H = heads(ws)
    drop(ws, H, lambda g: g('playback_id') == OLD, "the old page's nations")

    # Next links: Trebia -> the merged page; the old page's link goes; Trasimene's back label
    ws = wb['Next links']; H = heads(ws)
    r = find(ws, H, lambda g: g('link_id') == 'NPW08'); assert r
    ws.cell(r, H['to_playback']).value = PB; ws.cell(r, H['label']).value = TITLE
    note(ws, H, r, 'notes', 'N-8 (10 Dec 2026): the Trebia leads straight to the merged page trasimene (the march and the battle).')
    r = find(ws, H, lambda g: g('link_id') == 'NPW15'); assert r
    ws.cell(r, H['back_label']).value = TITLE
    drop(ws, H, lambda g: g('link_id') == 'NPW16', 'pw2-to-trasimene -> trasimene: one page now')

    # Playback settings: the old page's go; the merged page's camera, groups, texts, about, a view of the march, the region's relief
    ws = wb['Playback settings']; H = heads(ws)
    rows_of = lambda pb: [x for x in range(2, ws.max_row + 1) if ws.cell(x, H['playback_id']).value == pb]
    old = {ws.cell(x, H['setting']).value: ws.cell(x, H['value']).value for x in rows_of(OLD)}
    terrain7 = old.get('bases.1.terrain')
    drop(ws, H, lambda g: g('playback_id') == OLD, 'the old march page')

    def put(key, val, what=None, why=WHY):
        r = next((x for x in rows_of(PB) if ws.cell(x, H['setting']).value == key), None)
        if r is None:
            r = max(rows_of(PB)) + 1; ws.insert_rows(r)
            ws.cell(r, H['playback_id']).value = PB; ws.cell(r, H['setting']).value = key
        ws.cell(r, H['value']).value = val
        if what is not None: ws.cell(r, H['what it does']).value = what
        ws.cell(r, H['why']).value = why
    for x in reversed(rows_of(PB)):
        if str(ws.cell(x, H['setting']).value).startswith('camera.keyframes.'): ws.delete_rows(x)
    for i, (at, c, km, ease, what) in enumerate(CAMERA, 1):
        put('camera.keyframes.%d.at' % i, at, what)
        put('camera.keyframes.%d.centre' % i, c, '', None)
        put('camera.keyframes.%d.scale_km' % i, km, '', None)
        put('camera.keyframes.%d.ease_seconds' % i, ease, '', None)
    put('page_title', 'Battle of Lake Trasimene (217 BCE): the march and the ambush', None, None)
    r = next(x for x in rows_of(PB) if ws.cell(x, H['setting']).value == 'groups')
    G = json.loads(ws.cell(r, H['value']).value)
    for g in G: g['except'] = ['T2c1-FL'] if g['side'] == 'ROM' else ['T2c1-HA']
    put('groups', json.dumps(G), None, (ws.cell(r, H['why']).value or '').split('; N-8')[0] +
        '; N-8 (10 Dec 2026): the two march forces keep their own names (Hannibal, Flaminius) when zoomed out')
    put('texts.inferred', TEXTS_INFERRED, None, WHY + ': the march rows share the page')
    put('found.estimate', FOUND_ESTIMATE, None, WHY + ': the march rows share the page')
    put('about.2', ABOUT_2, None, WHY)
    put('about.8', ABOUT_8, None, WHY)
    put('preset.march', '[8.3, 41.5, 13.0, 45.4]', 'The march: the Po valley, the Apennines, Etruria and Rome', WHY)
    put('arrows.min_km', 1.8, 'The shortest move that earns an arrow ahead', WHY + ': the battle\'s own value (the preset works it out as a share of '
        'the extent, and the extent now takes in the march, which would have made it 25 km and left the battle\'s moves of 1 to 10 km without arrows)')
    put('views.3.preset', 'march', None, WHY); put('views.3.label', 'The march', None, None); put('views.3.short', 'March', None, None)
    if terrain7: put('bases.3.terrain', terrain7, 'The regional map under the field', 'N-8 (10 Dec 2026): tile zoom 7, as the march page had '
                                                                                        '(Morgan, 30 Nov 2026: relief at zoom 7 under orientations and campaigns), now that the page opens on the region at 100 km')
    print('Playback settings: %s removed; %s camera (5 keyframes), groups, texts, about, the march view' % (OLD, PB))

    wb.save(W)
    print('saved', W)

    # the course page: the 2c-1 slot goes, the Trasimene slot says what it now holds
    cp = os.path.join(ROOT, 'courses', 'punic-wars', 'course.json')
    C = json.load(open(cp, encoding='utf-8')); changed = False
    def walk(o):
        nonlocal changed
        if isinstance(o, dict):
            for k, v in list(o.items()):
                if isinstance(v, list):
                    keep = [x for x in v if not (isinstance(x, dict) and x.get('id') == OLD) and x != OLD]
                    if len(keep) != len(v): o[k] = keep; changed = True
                walk(o[k])
            if o.get('id') == PB and o.get('playback') == PB:
                for k, v in COURSE_SLOT.items():
                    if o.get(k) != v: o[k] = v; changed = True
            if o.get('about') == COURSE_ABOUT_OLD: o['about'] = COURSE_ABOUT_NEW; changed = True
        elif isinstance(o, list):
            for x in o: walk(x)
    walk(C)
    if changed:
        json.dump(C, open(cp, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('course.json: %s' % ('2c-1 slot removed, Trasimene slot updated' if changed else 'already done'))


if __name__ == '__main__':
    main()
