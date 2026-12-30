# Playback presets

Since 24 Nov 2026 (session B of `claude/consistency-rules-prompt.md`). The rules every battle shares live in one place, and a battle
says only where it differs, and why.

## How it works, in plain words

- The sheet **Playback presets** of `Sources and notes` (`data/WarMapper battle data/csv/Sources and notes/Playback presets.csv`) holds named sets of playback settings (columns: preset, setting, value, what it
  does, why). The settings are the same ones a battle's **Playback settings** sheet uses (`claude/battle-file-format.md`, section playback).
- Each battle has one row `based_on` in its war's **Playback settings**: the presets it takes, e.g. `["tactical", "us-maps"]`.
  The preset **all** comes first for every battle without being named. Then each named preset is laid on in turn (a later one wins), then
  the battle's own rows (the battle wins).
- A battle keeps a row only where it differs from its presets. The **why** column says why. `python3 tools/consistency_check.py` lists
  every such row and says which have no reason.
- Standard maps for the Type of map menu: a preset's `base.<name>.*` rows describe one (`base.current`: the Current map;
  `base.satellite`: the USGS aerial photography). A battle's `bases.N.use = <name>` takes it, with its own `bases.N.*` rows for what differs
  (its `id`, a `clip`).
- Some values are worked out from the battle itself, so they scale with it without anyone choosing a number: see "Worked out from the
  battle" below.
- `tools/export_battles.py` does all of this when it writes the battle file. The battle file reads as if the battle had set everything
  itself: the format (`warmapper-battle/1`) and the player are not changed by presets.

## The presets

| Preset | For | What it holds |
|---|---|---|
| `all` | every battle | The Current map's place on the menu and its button word "Modern" (SR-03, SR-26); symbols outside the current event at 70% (SR-11); the routes-taken layer, fading after 4 seconds of play (SR-16); arrows on, running 6 seconds of play ahead (SR-06, SR-07); since 4 Dec 2026, quiet stretches played up to 4 times faster, gathering speed and slowing over 1 s, none under 2 s of play (`pace.quiet`, SR-54); since 9 Dec 2026, the reader's switch for the info boxes, Full / Headlines / Off, on every page that has boxes (`boxes.switch`, SR-68); since 17 Dec 2026, one Options button at the top of the buttons on the right, in place of the row of menus over the map (`controls.options`, Fix 17, SR-24); since 24 Dec 2026 (D-114, D-111; Morgan: "a standard key should be used for all wars", "Build out for all wars", "Roll them out all at once"), the standard key with each side in the war's own words (`key.standard`, `key.side_words`), the worked-out front line on battles (`flot.*`) and marks that fold into the nearest unit above them as the reader zooms out (`levels.*`, `levels.to` "nearest"; SR-69, SR-70) |
| `tactical` | battles followed by the clock: Gettysburg, Trenton, Manila, Cowpens | Style, yards scale bar, question mark = overall, deepest zoom 8, Follow's deepest 2.2, zoom-out limit 0.9, blend 4 minutes (SR-27); the slow ease in, 14 s at 0.006 (SR-04); arrow limit 6% of the battle's width (SR-06). It turns Follow on: a battle followed by the clock has it |
| `operational` | battles followed by the day: First Ypres, Luzon 1899 | Style, km scale bar, question mark, zoom-out limit 0.85; the slow ease in without Follow, `opening_ease` 0.006 (SR-04); arrow limit 20 km (SR-06) |
| `us-maps` | ground in the United States: Gettysburg, Trenton, Cowpens | The USGS topographic map (the modern map) and the USGS aerial photography (`base.satellite`) |
| `world-maps` | ground elsewhere: First Ypres, Manila, Luzon 1899 | OpenTopoMap as the modern map |
| `civil-war` | Gettysburg (and the next Civil War battle) | March pace by branch |
| `orientation` | orientation playbacks (since 25 Nov 2026; the first is the HIST 340 South Carolina chapter's opening, to come) | Style `orientation`, km scale bar; no pause during play, one stop at the end (Morgan, 25 Nov 2026); the slow ease in, `opening_ease` 0.006 (SR-04); zoom-out limit 0.85 and closest zoom 0.3; about a month a second, plus half a second for each event in the month, at speeds of 2, 1 and ½ seconds a month (Morgan, 25 Nov 2026); since 27 Nov 2026 (Morgan, every orientation): all symbols at full strength (`event_dim` 1), a day at a time while a force moves (0.3 s a day, 5 more days for its route to fade, routes fading 2 days after over 5), legs at 0.5 s a day, and flags at the closing stop (clashes to 40%, flags 10% larger); since 30 Nov 2026 (Morgan, every orientation: "make the same pace"): the pace on the screen, no force crossing more than 35 km of ground in a second of play (50 at sea), 0.6 s to gather speed and to slow, and a force on record only for a short stand on the map at least 3 s; later the same day (Morgan: "make them match") the pace is set on the screen, `orientation.march_px_second` 60 and `voyage_px_second` 85 at the playback's own view, the km values kept as the fall-back |
| `ancient` | any war before 1 CE (since 30 Nov 2026; the first is the Punic Wars) | The place-names mode opens on Both, the Latin form leads (Morgan: every playback with a names index); the check fails a land route over open sea as well as a sea route over land. BCE dates and their precision need no setting: a year of 0 or less is printed BCE everywhere. Since Session 6 (30 Nov 2026; Claude, Morgan to confirm): `symbols.ship` = `galley`, so a naval unit in a battle is an oared galley, not the steamer |
| `punic-wars` | the Punic Wars (since 30 Nov 2026) | A battle over the Mediterranean map: finer relief from zoom 8 (`region_relief`), the camera four times faster through the middle zooms (`opening_ease_gap`); since 4 Dec 2026, a playback may carry a camera plan (`camera.allowed`, SR-54); since 5 Dec 2026 (C-2), a box about one side sits on that side (`boxes.side`, SR-59) and a track may keep its march line until a set point (`trails.keep_allowed`, SR-61); since 8 Dec 2026 (N-3, Morgan: "Same on screen"), one movement rate on the screen, 60 px a second on land and 85 at sea at the scale the camera shows, a slow move brought up to it at most 2.5 times the clock's pace (`pace.move`, SR-65); since 9 Dec 2026 (D-103, Morgan: "Empty years should take 4 seconds"; "Shorter ramps"), an empty gap takes about 4 s (`pace.quiet.most_seconds` 4) and the speed-up ramps over half a second (`pace.quiet.ramp_seconds` 0.5); since 9 Dec 2026 (N-2), info boxes up from the start to the end of what they tell and until read at 3 words a second (4 s at least), the clock slowed for them, placed clear of each other, the units, lines and objectives, and a box on every move over 100 km or a phase (`boxes.read`, `boxes.long`, SR-66); since 9 Dec 2026 (N-4, Morgan: "Over the wait", "Fade over 1.5 s"), an arrow ahead grows into place over the wait before its move (`arrows.grow` "wait") and a route line fades over 1.5 s of play once its force has finished, on battles as on orientations (`trails.gone_seconds` 1.5, SR-67); since 9 Dec 2026 (N-5, Morgan: "Overlap over a third"), on a battle page, marks of one side that overlap by more than a third of a mark fold into their army's mark and come out as the reader zooms in or they move apart, sliding over 0.7 s (`levels.overlap`, `levels.swap_seconds`, SR-69); since 9 Dec 2026 (N-1, Morgan: "Punic pages first", the simpler NATO set, "War galleys", the FLOT worked out), one standard key on every page, in groups, remembered for the visit only (`key.standard`), and a front line midway between two sides' facing lines on the battles (`flot.on`, `flot.gap_m` 1200, `flot.strips` 14, SR-70); since 24 Dec 2026 the preset `all` gives every war these, and this preset keeps what is the Punic Wars' own: the key's ancient words (`key.side_words` false) and marks that fold into their army's mark (`levels.to` "army") |

| `punic-battle` | Punic Wars battle pages (since 29 Dec 2026, D-589; the nine of them) | The phase clock (`clock`), the opening on the Mediterranean map 7 zoom levels wider (`opening_zoom_out`), 25 minutes of a phase for a move (`rules.blend`), the scale bar in km (`scale_bar`) and Follow's margin of 120 (`follow.margin`; the three sea battles keep their own 140). Named after `tactical`, whose 4 minutes and yards it replaces. The 25 minutes and the km are Claude's values: "Morgan to confirm" still stands |
| `punic-orientation` | Punic Wars orientation pages (since 29 Dec 2026, D-589; the eleven of them) | Their whole list of background maps (`bases`): the Mediterranean, 264-146 BCE, with its relief, and the Current map |
| `greene-preview` | The 1781 South Carolina page of the Greene chapter, `greene-sc-1781` (since 10 Dec 2026; also the retired `greene-operational-brief`) | What those pages took over from the Punic Wars: end states for forces, the reading boxes, the camera plan, one movement rate, arrows that grow and route lines that go, and the standard key (Morgan, 10 Dec 2026, A3) |

**A preset that holds a list.** `bases`, `views`, `about` and `camera.keyframes` are lists. A page with any row of its own in a list replaces the
preset's whole list, so a Punic orientation page that needs one more map sets all of its maps itself. `bases.N.use` works only on a page's own
rows, so `punic-orientation` writes the Current map out (`bases.2.label`, `.short`, `.current`): if `base.current` in `all` changes, change those
three rows too.

There is no preset yet for the Revolutionary War as a whole, the Philippine War or the First World War: their battles share nothing beyond the presets
above. The next battle of a war is the time to start one (Guilford Courthouse for the Revolutionary War, say), with what it shares with the
battle before it.

## Where a battle differs, and why (24 Nov 2026)

| Battle | Differs in | Why |
|---|---|---|
| Trenton | routes fade after 10 minutes, over 10 | Morgan's decision when the fade was made (19 Nov) |
| Manila | arrow limit 0.7 km; routes fade 120 and 60 minutes | The 21 Nov trial; kept as set while reviewing Manila (Morgan, 24 Nov) |
| Cowpens | arrow limit 0.25 km; Follow's deepest 2.4; routes 6 and 6 minutes, opacity 0.5; the modern map's and the aerial photograph's About text | A field half a mile long; a small field; kept as set while reviewing Cowpens (Morgan, 24 Nov); the text says what is particular to this ground |
| Luzon 1899 | the modern map's About text | Says "campaign" for "battle" |
| Cowpens | since 24 Dec 2026: the key starts shut (`key.shut`) | Open, it would lie over units in a third of the page's frames: the camera that follows the action does not know the key is there |
| Mylae, Ecnomus, the Aegates | Follow's margin of 140 (`follow.margin`; `punic-battle`: 120) | The value they were built with (30 Nov 2026); no reason was recorded, and it was kept when 120 became the preset (29 Dec 2026) |
| Cowpens, Guilford Courthouse, Trenton | since 24 Dec 2026: the front line's gap, 200, 200 and 300 m (`flot.gap_m`; shared: 1,200) | Small fields: their lines are about 100 m long, and the shared gap is the Punic armies' scale |

`python3 tools/consistency_check.py` prints this list from the data as it stands. A new setting, in a preset or on a battle, also needs a line in `data/WarMapper battle data/schema/settings.csv` giving its type (number, true/false or text): the check fails on a setting name it does not know, so a misspelt one is caught.

The full list of values is the sheet itself (and its CSV copy, `data/WarMapper battle data/csv/Sources and notes/Playback presets.csv`).

## Worked out from the battle

A preset may give one of these; the battle file gets the value worked out, never the preset's number itself. A battle that sets the value
itself keeps its own.

| Preset setting | Gives | How |
|---|---|---|
| `arrows.min_share` | `arrows.min_km` | That share of the width of the battle's ground (the east-west size of `view.extent`) |
| `arrows.reach_seconds` | `arrows.reach_minutes` | That many seconds of play at the opening speed (`rate`), in the battle's time unit |
| `trails.fade_seconds` | `trails.fade_after`, `trails.fade_over` | That many seconds of play at the opening speed |

## Adding a battle

Give it a `based_on` row (one of `tactical`, `operational` or `orientation`, and one of `us-maps` or `world-maps`, and its war's preset if there is one),
its Current map as `bases.N.use = current`, and only the rows its data needs (titles, texts, views, Follow box, label zooms, maps).
Anything else it sets is a difference from the presets and needs a `why`.

**What a new page must still set** (29 Dec 2026, after D-589; the rows of the pages there are, `based_on` not counted)

| New page | `based_on` | Still sets | About how many rows |
|---|---|---|---|
| Punic Wars battle | `["tactical", "world-maps", "ancient", "punic-wars", "punic-battle"]` | `page_title`, `clock_title`, `about`, the stock sentences (`texts`, `found`), its maps (`bases`), camera moves (`camera.keyframes`), view buttons and what they show (`views`, `preset`), `follow.min`, `follow.hold_until`, `groups`; `naval.strict` for a sea battle | 60 (the nine have 56 to 90) |
| Punic Wars orientation | `["orientation", "world-maps", "ancient", "punic-wars", "punic-orientation"]` | `page_title`, `clock_title`, `about`, side flags (`orientation.flags.sides`), camera moves; `naval.strict` and the length of a day (`orientation.legs.day_seconds`) where wanted | 40 (7 to 96, nearly all camera moves) |
| Revolutionary War battle | `["tactical", "us-maps"]` | titles, texts, maps, views, `rate`, the lead-in (`lead`), the Follow box and margin, label zooms, `sides.CR` names, the front line's gap | 75 to 125 |
| Revolutionary War orientation or view-by-view page | `["orientation", "us-maps"]` | titles, texts, maps, `sides.CR` names, side flags; its views (`stepper`) and borders where it has them | 20 to 110 |
| Civil War battle | `["tactical", "us-maps", "civil-war"]` | titles, texts, maps, `rate`, the Follow box and margin, zooms, formations | 45 (Gettysburg) |
| First World War or Philippine War | `operational` or `tactical`, and `world-maps` | titles, texts, maps, views, `rate`, zooms | 60 |

The presets reach a page only through its `based_on` row: a new Punic page that leaves out `punic-battle` gets an hour clock and yards.

An orientation (another state, another war) is data only (since 27 Nov 2026 also its forces on the move: Units, Tracks, Positions, Routes and the Events `pos_ids` that tie each to its event; a campaign's legs on the Summaries sheet; its sides' flags in `orientation.flags.sides`): its Playbacks row (time unit `day`), `based_on` ["orientation", "us-maps"] (or
`world-maps`), its Current map, its events, and rows on the Clashes, Control places, Control and Summaries sheets (docs/battle-file.md:
clashes, places). `tests/orientation/make_demo.py` builds one from made-up rows, as a worked example.
