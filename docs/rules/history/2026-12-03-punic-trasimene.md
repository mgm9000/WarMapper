## The Punic Wars, Lake Trasimene (P-6, 3 Dec 2026)

`trasimene` (Chapter 2: Lake Trasimene, June 217 BCE) is a ninth battle playback, on the phase clock like the other eight (SR-45), built by
`pipeline/punic_p6_trasimene_2026_12_03.py`. Morgan's three answers of 3 Dec 2026: **cut 2c in two round the battle**; **the north-east shore
between Passignano and Torricella** (PWH-05 decided: Lazenby and Goldsworthy both put it there, by the rule of 2 Dec 2026); **print "June 217
BCE"**, the month and not a day.

| | Slots | Built | `gate` | Next from the last built section |
|---|---|---|---|---|
| Chapter 2 | 11 (was 9) | 6 (2a, the Trebia, Trasimene, Cannae, the Metaurus, Zama) | no | the Trebia, Trasimene, Cannae and the Metaurus lead to the course page until the campaigns between them are built |

- **The course has 20 slots** (7, 11 and 2), not the 19 of the prompt: one more for cutting 2c in two (`pw2-to-trasimene`, then
  `pw2-italy-217-216`), one more for the battle. The two campaign slots are in `course.json` with no playback; their rows are not loaded.
- **Ratings.** 32 position rows, all `inferred`, `low`: no ancient writer gives a place on the ground for any body, and the site is a choice
  among readings. The order is Polybius 3.83-84 and Livy 22.4-6; the places are drawn against today's shore.
- **The sheet `trasimene-217`** draws today's lake from the flat of the elevation tiles, and today's streams. The shore of 217 BCE is not known
  (PWG-43). It is the first battle sheet with a lake: `bases[].region_fade` also names `water` and `bank`, so the regional map's coarse lake
  gives way to the sheet's (no change to the player or the format).
- **Drawn by choice, and said so on the page:** the Roman column as three bodies end to end and the Celts as two (the sources divide neither);
  the Roman march from the camp and the night march of the cavalry and the western Celts as routes, so no body is shown crossing the lake.
- **Where 2c-1 must end** (for P-5 and P-7): the Roman army in camp by the lake at the east foot of Monte Gualandro (about 43.194, 12.061) and
  Hannibal on the rise behind Torricella (about 43.1555, 12.199), the evening before; the battle marker at PN-B-TRASIMENE (43.168, 12.187).
- **Decided by Morgan, 3 Dec 2026 (register D-39):** PWH-109 (which body stood across the head of the column: Lazenby and Polybius against
  Goldsworthy), PWH-110 (one column or three, and where its tail was) and PWH-111 (the ambush laid in the night, or on the way in) were
  waiting for him; he chose a) in all three, as drawn.
- **Morgan's three decisions and Hannibal's numbers (`pipeline/punic_trasimene_decisions_2026_12_03.py`).** PWH-109, 110 and 111 are now
  Decided, a) in each case: as drawn, so nothing moves. Hannibal's army is printed as "50,000+" (the Assignments row for PW-TS-CAR and the
  playback's `about.4`), with Kromayer's and Lazenby's figures kept beside it as the basis.
- **The Opus audit of 3 Dec 2026** (Morgan: "Yes, do an Opus Audit"; `pipeline/punic_p6_audit_fixes_2026_12_03.py`): rule 1 kept, the order of
  battle and of the phases right; twelve clear slips of wording and citation put right, the Roman camp rows moved about 400 m onto the flat by
  the lake, the label of Hannibal's camp moved onto the rise. No rating changed. The hidden bodies are no longer said to lie behind the crest:
  on today's bare ground most of them can be seen from the track, and Kromayer relies on folds and woods.
- **Kromayer's plan as another map (register D-42, 3 Dec 2026; `pipeline/punic_trasimene_kromayer_map_2026_12_03.py`).** Map `kromayer-1922` (S239: Kromayer and Veith, Schlachten-Atlas, 1922, Röm. Abt. Blatt 4, map 2, 1:50,000) is fitted by `pipeline/georef/trasimene_kromayer_1922_2026_12_03.py`: a turn, one scale and a shift on the two islands and twelve summits with a printed spot height, matched to the elevation tiles (no gazetteer, PWG-44). RMS 50 m, worst 86 m, no point more than 97 m off when left out; 12.32 m a pixel against 12.35 by the plate's own scale bar; turned 0.8 degrees. The inset (map 4) is masked. It is base `bases.4` (`k22`), `hidden`, so the map details offer it under Other maps of this ground (SR-15). Rights read 3 Dec 2026: the work is public domain and Heidelberg's scan carries the Public Domain Mark; the picture is kept beside the battle file, credited to Universitätsbibliothek Heidelberg, and the full scan is offered as IIIF tiles.
- **Check:** `tests/orientation/check_punic_ch2_battles.py` now opens five pages (Trasimene: "Jun 217 BCE"); the chain check counts 20 slots.
- **C-7 (6 Dec 2026, Morgan's review of Chapter 2, TS1 and TS2; `pipeline/punic_c7_trasimene_2026_12_06.py`).** *Camera (TS1):* the page held a 1 km bar on the
  field from the first second, so the opening showed the Roman camp at the edge of the screen. It now opens at 5 km on the lake (centre 43.150, 12.125,
  keyframe 1 at `phase:1`) with phase 1, the evening before, as the opening state: both camps in view, no body in its ambush place (checked: the
  Libyans and Iberians stand in their camp across the way, in sight, Polybius 3.83.2; the light troops halt on the plain at Torricella; the Celts and
  the horse halt below the camp, 3 to 4 km from the hills they hide on). Keyframe 2 at `phase:1+30` eases over 22 s to 2 km (centre 43.172, 12.130), so the bar
  is 2 km by the time phase 2 ends and the column sets out; each phase then shows its own deployment (phase 2 the ambush laid, phase 3 the column in the
  narrows). `groups` 0.004 for both sides (was 0.012), as at the Trebia, so a phone at 5 km still draws both sides. `camera_check.py trasimene`: "camera as set",
  100% of drawn units on screen after the first 20 s, none under the Key, clock or scale box. This is the convention for the land battles of Chapter 2: open at
  the plan's scale, ease in slowly while the armies form. *Routes (TS2):* the prompt said PW-TS13 to 15 and PW-TS16 to 18 have no route and the column
  jumps from camp to the narrows. PW-TS13 to 15 already had routes (RPW-TS1 to 3, along the shore track, played in the first 25 minutes of phase 3);
  at the 1 km bar the 9.5 km march looked like a jump. What had no route was phase 4: PW-TS16 to 18 were reached from PW-TS13 to 15 by a straight chord.
  Added RPW-TS6 (van), RPW-TS7 (main body), RPW-TS8 (rear), 2.0 to 2.5 km each along the same shore track, `route_method` relief, `inferred`, `low`.
  The reconstruction `trasimene-217` draws no road (its layers are the lake and the streams), so the line is the shore, not a road, and the basis says so.
  No position row moved; no source conflicted.
- **C-8 (6 Dec 2026, Morgan's review of Chapter 2, IT1 and IT2; `pipeline/punic_c8_italy_2026_12_06.py`; `pw2-italy-217-216`, section 2c-2).**
  *IT1, Morgan: "(a) Short visit".* The Spanish moves stay on the page; the camera goes to Spain twice at 100 km (the battle of the Ebro in
  July 217; the Scipios' advance to the camp by Saguntum in the autumn), each with its boxes (the Ebro's clash box; the Roman forces' arrival
  boxes, `boxes.callout.tracks`), then back to Italy. *The split (TR-18, W-22 b):* T2c2-GS is now Gnaeus Scipio's fleet alone (Tarraco, the
  Ebro, back to Tarraco, then down the coast beside the army to the camp: Polybius 3.97.6), and a new ground force PW-T2c2-SA, the Scipios'
  army (winter quarters at Tarraco, Polybius 3.76.13; its picked men aboard as marines at the Ebro, Polybius 3.95.5, which ties it to the
  clash under SR-33; back at Tarraco; Publius joins, Livy 22.22.2; over the Ebro and to the camp, Polybius 3.97.5-6). No galley walks inland.
  The autumn rows are ordered in Italy's quiet month (6 Sep to 10 Oct, Hannibal at Gerunium), as Polybius tells the Scipios' advance (3.97-99)
  before Gerunium (3.100); the days are ordering, never printed (a callout box does print its row's day: a known defect, every legs page).
  End states: Centenius destroyed (PWC-30), Maharbal merges into Hannibal, Minucius into the Roman army (Polybius 3.86.4-5, 3.105.10);
  origins `start` for the four Spanish forces, `continues` for Minucius. *IT2:* 50 km after the lake; 100 km for the march to the Adriatic;
  50 km for Apulia, Samnium, the Falernian plain and Gerunium; from Gerunium 50 km on the march to Cannae, moving with the armies; 20 km on
  the camps by the Aufidus. `camera.fit` off. `camera_check.py pw2-italy-217-216 --theatre T2c2-GS,T2c2-SA,T2c2-HF,T2c2-HD --settle 4`:
  "camera as set" (the new `--theatre` judges each sample on the theatre the camera is over). No rating raised; only this page changes.
- **N-9 (10 Dec 2026, Morgan: "Separate into two maps: Spain and Italy"; `pipeline/punic_n9_spain_217_2026_12_10.py`): Spain in 217 has
  its own page, `pw2-spain-217` (2c-3, campaign PUN2-C3), read between Trasimene and Italy 217-216.** This reverses C-8's "(a) Short visit";
  everything C-8 built is kept (the fleet and the army apart, the callouts, the origins, the September ordering dates), only the page changes.
  Morgan's Step 0: before Italy; summer to autumn 217 (Spain's 218 stays on 2a, one line of the opening); one line and a pointer on the Italy
  page; the name "Spain, 217 BCE: the Ebro and the road to Saguntum". Moved by id: 15 positions, 10 routes, four events (PWC-34, PWE-71,
  73, 74), the clash PWC-34, the four tracks, `boxes.callout` and its track list. The Italy page keeps eight of C-8's ten keyframes. Camera
  on the Spain page: 100 km on the coast from New Carthage to Tarraco, 50 km on the Ebro from 6 Jul, 100 km from 14 Jul (camera as set,
  every unit on screen). No position, route line, date or rating changed; no format or column change.
