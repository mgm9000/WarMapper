# WarMapper standing rules (the register)

Started 24 Nov 2026 by session A of `claude/consistency-rules-prompt.md`. Master copy: this file, in the repo, versioned with the code.
Read-only mirror for chats outside the repo: `claude/standing-rules.md` in the WarMapper Project (refreshed at the end of every session).

**Since 28 Dec 2026 this file is the index.** Each rule's full text is one file in [`docs/rules/`](rules/) (`SR-01.md` and so on). Read the rules your page uses (the table "Which rules a page uses" below) and any your change touches, not all of them. Dated answers, audits and per-war notes are in [`docs/rules/history/`](rules/history/); the "Follow-ups" named below are in [history/2026-11-24-follow-ups.md](rules/history/2026-11-24-follow-ups.md).

**What this is for.** Morgan makes decisions while reviewing one map. Some reach every battle by themselves (they live in the shared player,
`app/player.js`, or the exporter, `tools/export_battles.py`). Others are set battle by battle in the `Playback settings` sheet of the war's battle data (CSV files since 10 Dec 2026, SR-23)
(`claude/battle-file-format.md`) or were decided on one map and never carried to the next. This file lists every rule, where Morgan decided it,
where it is built in, how to check it, and whether each of the six playbacks follows it.

**How a rule is kept (since 24 Nov 2026, session B).** Each entry says what enforces it:
- **preset**: the value is in the Playback presets sheet (`Sources and notes`, `docs/presets.md`), so every battle based on that preset
  gets it and a battle that differs must give a reason in the `why` column;
- **exporter**: `tools/export_battles.py` works it out for every battle (start map, arrow limits, reach and fade times);
- **player**: the shared player (`app/player.js`) does it the same way for every battle;
- **check**: `python3 tools/consistency_check.py` fails (or warns) when a battle breaks it;
- **document only**: only this file and a person's review keep it (visual judgement, sources, data still to gather).
Run `python3 tools/consistency_check.py --against main` before every pull request; `tools/screenshots.py` gives pictures to compare.

**Sources.** Every entry cites where Morgan's decision was recorded: the Project memory file for WarMapper (`areas/military-map-explorer.md`, "memory"),
the PRD's dated progress notes ("PRD"), the tracker's Summary note ("tracker"), the Project prompts, and pull request descriptions ("PR n").
No rule was invented. Where no reason was recorded the entry says so.

**Status codes.** A = applied. A* = the rule applies and Morgan has decided to bring the battle in line, but the work is not done yet (see Follow-ups at the end). E = exception (Morgan's reason given). N = not applicable. ? = ask Morgan. Columns: Gettysburg, Trenton, First Ypres, Manila, Luzon 1899, Cowpens and, since 26 Nov 2026, Guilford Courthouse.

## The rules

"Kept by" names what holds the rule today; the rule's own "Check" line has the file names.

| Rule | What it says | Scope | Kept by |
|---|---|---|---|
| [SR-01](rules/SR-01.md) | 24-hour time everywhere | every war | player; quick check |
| [SR-02](rules/SR-02.md) | What map a page opens on, with an empty field | every war | exporter, player; quick + full checks |
| [SR-03](rules/SR-03.md) | "Current map" is a modern topo map | every war | preset; quick check |
| [SR-04](rules/SR-04.md) | Open zoomed out, then ease in slowly | every war | player, preset; quick + full checks |
| [SR-05](rules/SR-05.md) | Day pauses and summaries | battles over two days | player; quick check |
| [SR-06](rules/SR-06.md) | Arrows ahead of long moves; a plan's arrow is straight unless the plan names a route | every war | preset, exporter; quick + full checks; person (plan arrows) |
| [SR-07](rules/SR-07.md) | Arrows run just ahead of their unit | every war | preset, exporter; quick + full checks |
| [SR-08](rules/SR-08.md) | Ships where a battle has them | battles | quick check (naval); person |
| [SR-09](rules/SR-09.md) | Map credits behind the i button | every war | player; quick + full checks |
| [SR-10](rules/SR-10.md) | Units visibly move; the enemy is shown | battles | quick + full checks; person |
| [SR-11](rules/SR-11.md) | Symbols clearly visible; moves smooth | battles | preset, player; quick + full checks |
| [SR-12](rules/SR-12.md) | Reconstructed maps carry detail at every zoom | reconstructed maps | person |
| [SR-13](rules/SR-13.md) | No reconstruction banner on the map | reconstructed maps | player; person |
| [SR-14](rules/SR-14.md) | Today's terrain is labelled as such | maps with terrain | player; person |
| [SR-15](rules/SR-15.md) | One main map on the Type of map menu | every war | quick check |
| [SR-16](rules/SR-16.md) | Routes taken fade | battles | preset, player; quick + full checks |
| [SR-17](rules/SR-17.md) | Events tied to units on the map | battles | player; quick check (warns) |
| [SR-18](rules/SR-18.md) | Follow camera: smooth, keeps up | battles on the clock | player; full check; person |
| [SR-19](rules/SR-19.md) | A scholarly history settles dates and names only where it cites the reports | every war | person (Opus audit) |
| [SR-20](rules/SR-20.md) | Every time and position cross-checked | every war | person (Opus audit); quick check (ratings frozen) |
| [SR-21](rules/SR-21.md) | No `stated` or `high` without a cited source | every war | quick checks; audit |
| [SR-22](rules/SR-22.md) | Only public-domain or openly licensed material | every war | quick check (warns); person |
| [SR-23](rules/SR-23.md) | The CSV files are the master copy of the data | every war | exporter; quick + full checks |
| [SR-24](rules/SR-24.md) | Controls and layout on phone, tablet, desktop | every war | player; quick + full checks |
| [SR-25](rules/SR-25.md) | No "Times are estimates" note | every war | quick check |
| [SR-26](rules/SR-26.md) | The current-map button reads "Modern" | every war | preset; quick check |
| [SR-27](rules/SR-27.md) | Tactical battles share settings unless a reason is recorded | tactical battles | preset; quick check |
| [SR-28](rules/SR-28.md) | Clashes drawn by who won, shape and colour, sourced | orientations | preset, player; quick + full checks |
| [SR-29](rules/SR-29.md) | Control of places, each change dated and sourced | orientations | player; quick + full checks |
| [SR-30](rules/SR-30.md) | Month by month, busy months slower, one stop at the end | orientations | preset, player; quick + full checks |
| [SR-31](rules/SR-31.md) | Reconstructed maps follow the clock | reconstructed maps | player; full checks |
| [SR-32](rules/SR-32.md) | Forces on the move, one symbol a side | orientations | preset, player; quick + full checks |
| [SR-33](rules/SR-33.md) | Every movement meets an event on the map | orientations | quick + full checks |
| [SR-34](rules/SR-34.md) | Campaigns play in legs | campaigns | player, preset; quick + full checks |
| [SR-35](rules/SR-35.md) | Every section ends with a summary, bridge and Next | course chapters | player, build; quick + full checks |
| [SR-36](rules/SR-36.md) | A regional map under a battle | battles in a chapter with one | player, exporter; full checks; person |
| [SR-37](rules/SR-37.md) | Boundaries of the time on zoomed-out maps | battles and orientations | reconstruction data, player; full checks |
| [SR-38](rules/SR-38.md) | One look for every town | every war | player; person |
| [SR-39](rules/SR-39.md) | Crowded symbols set out on a ring | orientations, hand-offs | player; quick check |
| [SR-40](rules/SR-40.md) | Units on one row fold into their higher unit | battles | player; person |
| [SR-41](rules/SR-41.md) | A chapter's map starts where the last ended | chapters | player, exporter; quick checks |
| [SR-42](rules/SR-42.md) | Far places pinned to the map edges | every war | player; person |
| [SR-43](rules/SR-43.md) | Dated routes after the battle | battles | player; quick check (Guilford) |
| [SR-44](rules/SR-44.md) | BCE dates at the sources' precision, never converted | every war before 1 CE | player, exporter; full checks |
| [SR-45](rules/SR-45.md) | The phase clock | Punic Wars | player, exporter; full checks |
| [SR-46](rules/SR-46.md) | Fleets on sea lanes, armies on land | playbacks with a reconstruction and sea moves | exporter; quick check |
| [SR-47](rules/SR-47.md) | Place names: Ancient, Modern, Both | playbacks with a names index | player, exporter; quick + full checks |
| [SR-48](rules/SR-48.md) | Disputed ground: one reading drawn, a dagger for each other | Punic Wars | player, exporter; full checks |
| [SR-49](rules/SR-49.md) | Boundaries and regions where no map of the time draws them | wars with no period map | reconstruction data; full check; person |
| [SR-50](rules/SR-50.md) | When a chapter opens on the last one's map | Punic Wars | settings; person |
| [SR-51](rules/SR-51.md) | The pace at each map's own scale | every orientation; Punic Wars | preset, player; full check |
| [SR-52](rules/SR-52.md) | PRD, tracker and register updated once a day | all work | the daily close-out |
| [SR-53](rules/SR-53.md) | Fleets never on land; one meaning per ship mark | Punic Wars; never on land: every war | exporter, player; quick + full checks |
| [SR-54](rules/SR-54.md) | The camera plan; quiet stretches speed up | Punic Wars; speed-up: every war | preset, player; quick + full checks |
| [SR-55](rules/SR-55.md) | Units enter and leave with a reason; boxes explain | Punic Wars | preset, exporter; quick + full checks |
| [SR-56](rules/SR-56.md) | Routes follow the ground: a march is traced where its way is known or can be inferred, else straight with its reason | Punic Wars; new and rebuilt pages of every war (1 Jan 2027) | data, pipeline; quick + full checks; person |
| [SR-57](rules/SR-57.md) | Lines keep their order between two rows | every war | player; person |
| [SR-58](rules/SR-58.md) | The calm camera: no pulsing | every war | player; quick + full checks |
| [SR-59](rules/SR-59.md) | A box sits on the side it is about | Punic Wars | preset, player; quick check |
| [SR-60](rules/SR-60.md) | The next battle shows as "battle ahead" | orientations, every war | player; quick + full checks |
| [SR-61](rules/SR-61.md) | A march may keep its line until a set point | Punic Wars | preset, player; quick + full checks |
| [SR-62](rules/SR-62.md) | A frame changes side only when its row says so | every war | preset, player; quick + full checks |
| [SR-63](rules/SR-63.md) | A march passes its rows without stopping | orientations, every war | preset, player; quick checks |
| [SR-64](rules/SR-64.md) | The closing stop before a battle | Punic Wars; orientations | preset, player; person |
| [SR-65](rules/SR-65.md) | One movement rate; quiet stretches faster | Punic Wars | preset, player; quick checks; full (reports only) |
| [SR-66](rules/SR-66.md) | Info boxes long enough to read, over nothing | Punic Wars | preset, player; quick checks; full (reports only) |
| [SR-67](rules/SR-67.md) | Lines grow and go | Punic Wars | preset, player; quick + full checks |
| [SR-68](rules/SR-68.md) | Boxes switch: Full / Headlines / Off | every war with boxes | preset, player; full checks |
| [SR-69](rules/SR-69.md) | Same-side marks that overlap fold into one | every war | preset, player; quick + full checks |
| [SR-70](rules/SR-70.md) | One key; the front line worked out | every war | preset, player; quick + full checks; person |
| [SR-71](rules/SR-71.md) | Sea battles open wide, then deploy | Punic Wars (three sea battles) | data; full check |
| [SR-72](rules/SR-72.md) | A preview page shows only when opened from its chapter | chapter previews | build, player; quick + full checks |
| [SR-73](rules/SR-73.md) | Cavalry and dragoons: one diagonal line, the word "Dragoon" | every war | player; quick + full checks |
| [SR-74](rules/SR-74.md) | Buttons to step through numbered events | every war with such a box | player; quick + full checks |
| [SR-75](rules/SR-75.md) | A number stands beside the mark its line names | pages with numbered events | player; quick + full checks (SC 1781); person |
| [SR-76](rules/SR-76.md) | The way back leads to the campaign; every map is dark | every war | build; quick check; person (colours) |
| [SR-77](rules/SR-77.md) | Small screens: no sources in the text; every source under the i button | every war | player; quick + full checks |

## Which rules a page uses

Numbers are SR ids. A rule's own Scope line decides if this table and the rule disagree. Every page also keeps the rules in the first row. SR-52 (record-keeping) applies to all work.

| Kind of page | Rules that reach it | Punic Wars pages also |
|---|---|---|
| **Every page** | [01](rules/SR-01.md), [02](rules/SR-02.md), [03](rules/SR-03.md), [04](rules/SR-04.md), [09](rules/SR-09.md), [15](rules/SR-15.md), [19](rules/SR-19.md), [20](rules/SR-20.md), [21](rules/SR-21.md), [22](rules/SR-22.md), [23](rules/SR-23.md), [24](rules/SR-24.md), [25](rules/SR-25.md), [26](rules/SR-26.md), [37](rules/SR-37.md), [38](rules/SR-38.md), [42](rules/SR-42.md), [58](rules/SR-58.md), [68](rules/SR-68.md), [70](rules/SR-70.md), [76](rules/SR-76.md), [77](rules/SR-77.md); with a reconstructed map: [12](rules/SR-12.md), [13](rules/SR-13.md), [14](rules/SR-14.md), [31](rules/SR-31.md); with numbered events: [74](rules/SR-74.md), [75](rules/SR-75.md) | [44](rules/SR-44.md), [47](rules/SR-47.md), [49](rules/SR-49.md) |
| **Tactical battle** (followed by the clock) | [05](rules/SR-05.md), [06](rules/SR-06.md), [07](rules/SR-07.md), [08](rules/SR-08.md), [10](rules/SR-10.md), [11](rules/SR-11.md), [16](rules/SR-16.md), [17](rules/SR-17.md), [18](rules/SR-18.md), [27](rules/SR-27.md), [40](rules/SR-40.md), [43](rules/SR-43.md), [54](rules/SR-54.md), [56](rules/SR-56.md) (new and rebuilt pages), [57](rules/SR-57.md), [62](rules/SR-62.md), [69](rules/SR-69.md), [73](rules/SR-73.md) | (see phase-clock battle) |
| **Phase-clock battle** | [06](rules/SR-06.md), [07](rules/SR-07.md), [08](rules/SR-08.md), [10](rules/SR-10.md), [11](rules/SR-11.md), [16](rules/SR-16.md), [17](rules/SR-17.md), [18](rules/SR-18.md), [27](rules/SR-27.md), [36](rules/SR-36.md), [46](rules/SR-46.md), [54](rules/SR-54.md), [56](rules/SR-56.md) (new and rebuilt pages), [57](rules/SR-57.md), [62](rules/SR-62.md), [69](rules/SR-69.md), [73](rules/SR-73.md) | [45](rules/SR-45.md), [48](rules/SR-48.md), [53](rules/SR-53.md), [55](rules/SR-55.md), [56](rules/SR-56.md), [59](rules/SR-59.md), [61](rules/SR-61.md), [65](rules/SR-65.md), [66](rules/SR-66.md), [67](rules/SR-67.md), [71](rules/SR-71.md) |
| **Orientation** (clashes and places; forces on the move) | [06](rules/SR-06.md), [07](rules/SR-07.md), [16](rules/SR-16.md), [28](rules/SR-28.md), [29](rules/SR-29.md), [30](rules/SR-30.md), [32](rules/SR-32.md), [33](rules/SR-33.md), [39](rules/SR-39.md), [46](rules/SR-46.md), [51](rules/SR-51.md), [56](rules/SR-56.md) (new and rebuilt pages), [57](rules/SR-57.md), [60](rules/SR-60.md), [62](rules/SR-62.md), [63](rules/SR-63.md), [64](rules/SR-64.md) | [45](rules/SR-45.md), [48](rules/SR-48.md), [53](rules/SR-53.md), [54](rules/SR-54.md), [55](rules/SR-55.md), [56](rules/SR-56.md), [59](rules/SR-59.md), [61](rules/SR-61.md), [65](rules/SR-65.md), [66](rules/SR-66.md), [67](rules/SR-67.md) |
| **Campaign** (an orientation in legs) | the orientation row, and [34](rules/SR-34.md) | the orientation row |
| **Any page in a course chapter** | also [35](rules/SR-35.md), [36](rules/SR-36.md), [41](rules/SR-41.md), [60](rules/SR-60.md) | also [50](rules/SR-50.md) |
| **Chapter preview page** | the rows for its kind, the chapter row, and [72](rules/SR-72.md) | — |

## Project-wide rules (no per-battle status)

- Wording: "battlefield study guide" or "military history map study guide"; audience "service members" (not "tour guide" or "military officers"). Memory, 13 to 15 Nov 2026.
- Licence: all rights reserved, copyright holder Starfishient LLC; public to read, not to reuse. Memory, 17 Nov 2026.
- Work on a branch, open a pull request, don't merge. Ask Morgan before stacking on an unmerged branch. Prompt of 24 Nov.
- Model rule: Sonnet default; Opus or Fable before changing the format, the workbook schema or shared playback rules, or setting a position from conflicting sources; after two failed fixes, move up a tier. Project instructions.
- Morgan's folder on the Mac is `Documents/Starfishient/WarMapper`; the battle data is in the repo under `data/WarMapper battle data/csv/` (CSV files, the master copy since 10 Dec 2026, SR-23); a workbook to read is made by `tools/make_workbook.py` and put in that folder on request.

## Adding or changing a rule

A new rule gets its own file `docs/rules/SR-NN.md`, one line in "The rules" above, a place in "Which rules a page uses" and a row in `docs/rule-check-map.md`. A dated change to a rule is written in that rule's file, under its date. Morgan's answers that change no rule go in a dated file in `docs/rules/history/`.

## Matrix (as of 24 Nov 2026, evening: `main` after pull request 72, then the session C audit; the Guilford Courthouse column added 26 Nov 2026 on branch `guilford-courthouse`)

| Rule | Gettysburg | Trenton | First Ypres | Manila | Luzon 1899 | Cowpens | Guilford CH | Enforced by |
|---|---|---|---|---|---|---|---|---|
| SR-01 24-hour time | A | A | A | A | A | A | A | player (clock); check (texts) |
| SR-02 Landing view | A | A | A | A | A | A | A | exporter (reconstruction first); player; check |
| SR-03 Current map is a modern topographic map | A | A | A | A | A | A | A | preset (us-maps, world-maps, all); check |
| SR-04 Open zoomed out, hold on the whole ground, ease in slowly | A | A | A | A | A | A | A | player; preset (tactical, operational); check |
| SR-05 Day pauses and summaries | N | N | A | N | A | N | N | player; check |
| SR-06 Arrows ahead of long moves (limit scales with the battle) | A | A | A | A | A | A | A | preset and exporter; check |
| SR-07 Arrows run ahead of their unit by a time-scale reach | A | A | A | A | A | A | A | preset and exporter; check |
| SR-08 Ships (boats at Trenton, naval gunfire at Ypres) | N | A* | A* | A | A | N | N | document only |
| SR-09 Map credits in the i button | A | A | A | A | A | A | A | player; check (every map has a credit) |
| SR-10 Units visibly move; the enemy is shown | A | A | A | A | A | A | A | check (both sides); document |
| SR-11 Symbols stay clearly visible (70%); moves and arrows smooth | A | A | A | A | A | A | A | preset (all); player; check |
| SR-12 Reconstructed maps carry detail at every zoom | N | N | N | A | N | A | A | document only (screenshots) |
| SR-13 No reconstruction banner on the map | N | N | N | A | N | A | A | player |
| SR-14 Elevation-derived terrain labelled, cleaned, never period | N | N | N | A | N | A | A | player; document |
| SR-15 One main map on the Type of map menu | A | A | A | A | A | A | A | check |
| SR-16 Routes taken: layer on every battle; routes fade | A | A | A* | A | A | A | A | preset (all) and exporter; player; check |
| SR-17 Events tied to units on the map | A | A | A* | A | A | A | A | player; check (warning) |
| SR-18 Follow camera: smooth, keeps up | A | A | N | A | N | A | A | player |
| SR-19 Scholarly history, where it cites the reports, settles dates and names; both readings kept | A* | A* | A* | A* | A | A* | A* | document only |
| SR-20 Every time and position cross-checked | A | A | A | A | A | A | A | document only (audit) |
| SR-21 Never `stated` or `high` without a cited source | A | A | A | A | A | A | A | check (a source is cited); audit |
| SR-22 Rights: host only public-domain or open material | A | A | A | A | A | A | A | check (warning); document |
| SR-23 The CSV files are master; a workbook is generated (since 10 Dec 2026) | A | A | A | A | A | A | A | exporter; check |
| SR-24 Controls and layout on phones, tablets and desktops | A | A | A | A | A | A | A | player; check (labels); screenshots |
| SR-25 No "Times are estimates" note under the clock | A | A | A | A | A | A | A | check |
| SR-26 Current-map button reads "Modern" | A | A | A | A | A | A | A | preset (all); check |
| SR-27 Tactical battles share their settings unless a reason is recorded | A | A | N | A | N | A | A | preset (tactical); check (reasons) |
| SR-28 Orientations: clashes by who won, shape and colour, sourced, both readings where disputed | N | N | N | N | N | N | N | preset (orientation); player; check |
| SR-29 Orientations: control of places, dated and sourced | N | N | N | N | N | N | N | player; check |
| SR-30 Orientations: month by month, busy months slower, one stop at the end | N | N | N | N | N | N | N | preset (orientation); player; check |
| SR-31 Reconstructed maps follow the clock (dated lines) | N | N | N | A | N | A | A | player |
| SR-36 A regional map under a battle in a chapter (option B) | N | N | N | N | N | A* | A* | player; exporter (format check) |
| SR-37 Boundaries of the time on every zoomed-out map that crosses them | N | A* | ? | N | N | A | A | reconstruction data; player draws `boundary` |
| SR-38 One look for every town | A | A | A | A | A | A | A | player |
| SR-39 Crowded symbols set out on a ring, with thin lines | N | N | N | N | N | N | N | player (orientations, hand-offs) |
| SR-40 Units on one row fold into their higher unit until they move apart | A | A | A | A | A | A | A | player |
| SR-41 A chapter's map starts where the one before ended (hand-off) | N | N | N | N | N | A | A | player; exporter |
| SR-42 Far places pinned to the edges of the map | A | A | A | A | A | A | A | player |
| SR-43 What came next: dated routes after the battle | N | N | N | N | N | N | A | player; settings `after` |
| SR-44 Dates before 1 CE: BCE, precision, never converted | N | N | N | N | N | N | N | player; exporter; check |
| SR-45 The phase clock (Punic Wars only) | N | N | N | N | N | N | N | player; exporter |
| SR-46 Fleets on sea lanes; armies on land | N | N | N | N | N | N | N | exporter; check (warns on older voyages) |
| SR-47 Place names: Ancient, Modern, Both | N | N | N | N | N | N | N | player; exporter; check; build (index page) |
| SR-48 Disputed ground: daggers and a table (Punic Wars) | N | N | N | N | N | N | N | player; exporter |
| SR-49 Boundaries and soft regions where no map of the time draws them | N | N | N | N | N | N | N | reconstruction data; player |
| SR-50 When a chapter opens on the last one's map (Punic Wars) | N | N | N | N | N | N | N | settings `handoff` |
| SR-51 Pace at each map's scale (every orientation); the middle zooms over a region (Punic Wars) | N | N | N | N | N | N | N | preset `punic-wars`; player |
| SR-53 Fleets never on land; one meaning for each ship mark; armies aboard shown (Punic Wars); ships never on land in every war (12 Dec 2026, wording accepted by Morgan) | N | N | N | A | A | N | N | preset `punic-wars`; exporter (`offshore`; every other war `afloat_everywhere`); player; check (`naval_rules`, `naval_rules_all`) |
| SR-54 The camera plan, by scale in km (Punic Wars); quiet stretches speed up smoothly (every war) | N | N | N | N | N | N | N | preset `all` (`pace.quiet`), preset `punic-wars` (`camera.allowed`); exporter (`resolve_camera`); player; check (`camera_rules`, `camera_check.py`) |
| SR-55 Units enter and leave with a reason; boxes explain; every move named (Punic Wars) | N | N | N | N | N | N | N | preset `punic-wars`; exporter (`end`, `origin`); player; check (`lifecycle_rules`, `check_punic_lifecycle.py`) |
| SR-56 Routes follow the ground; a straight line needs its reason (Punic Wars; since 1 Jan 2027 new and rebuilt pages of every war, so none of these seven as built) | N | N | N | N | N | N | N | workbook (Routes `route_method`, `route_basis`); `pipeline/route_infer.py`; check (section 6, `route_ground_rules`; `tests/pages/routes.py`, `new_pages`) |
| SR-57 Lines keep their order: a line unfolds, never folds or flips, between two rows (every war) | A | A | A | A | A | A | A | preset `all` (`rules.unfold`); player (`blendG`) |
| SR-58 The calm camera: no pulsing; open on the whole action; close in slowly; widen for a retreat (every war) | A | A | A (one view) | A | A (one view) | A | A | player (`calmView`, `camSpanView`); check (`tests/orientation/pulse_check.py`) |
| SR-59 A box sits on the side it is about (Punic Wars) | N | N | N | N | N | N | N | preset `punic-wars` (`boxes.side`); exporter (Events `box_side`); player (`bxHalf`); check (`c2_rules`) |
| SR-60 The next page's battle shows as "battle ahead", not its result (every war; orientations) | N | N | N | N | N | N | N | workbook (Clashes `ahead`); player (`oWin`); check (`c2_rules`, warns); South Carolina's two orientations apply it |
| SR-61 A march may keep its line until a set point (Punic Wars) | N | N | N | N | N | N | N | preset `punic-wars` (`trails.keep_allowed`); exporter (Tracks `trail_keep_*`); player (`trailsSvg`); check (`c2_rules`) |
| SR-62 A frame changes side only when its row says the body faced about (every war) | A | A | A | A | A | A | A | preset `all` (`rules.frame_side`); exporter (Positions `faced_about`, step `about`); player (`rowRear`, `rearOn`); check (`tests/orientation/side_check.py`) |
| SR-63 A march passes through its dated rows without stopping (every war; orientations) | N | N | N | N | N | N | N | preset `orientation` (`orientation.pass_days`); player (the legs' setting out); South Carolina's two orientations apply it |
| SR-64 The closing stop: lines finish fading, the forces at the battle ahead at full strength (Punic Wars; orientations) | N | N | N | N | N | N | N | preset `punic-wars` (`lifecycle.close_clear`); player (`oCloseF`) |
| SR-65 One movement rate on the screen; long quiet stretches crossed faster (Punic Wars) | N | N | N | N | N | N | N | preset `punic-wars` (`pace.move`); player (`pmBattle`, `pmUp`, `oPace`, `quietMark`); check (`camera_rules`); `tests/orientation/pace_report.py` |
| SR-66 Info boxes: up from the start to the end of what they tell and long enough to read; never over each other, a unit, a line or an objective; long moves get one (Punic Wars) | N | N | N | N | N | N | N | preset `punic-wars` (`boxes.read`, `boxes.long`); player (`bxSpan`, `bxCap`, `bxTick`, `bxEnv`, `bxPlace`, `lcSvg`, `oBubbles`); workbook (Positions `callout` on 84 long moves); measure (`tests/orientation/box_check.py`) |
| SR-67 Lines grow and go: an arrow ahead is drawn into place; a route line is gone once its force has finished (Punic Wars) | N | N | N | N | N | N | N | preset `punic-wars` (`arrows.grow`, `trails.gone_seconds`); player (`arrowsSvg`, `trailsSvg`; test API `arrows`, `trails`); workbook (Routes `retreat` on RPW-TR4, RPW-TR5) |
| SR-68 Info boxes: a reader's switch, Full / Headlines / Off (every war's pages that have boxes) | N | N | N | N | N | N | N | preset `all` (`boxes.switch`); player (`BXSW`, `BXM`, `bxN`, `setBoxes`; test API `setBoxes`, `boxMode`); measure (`tests/orientation/box_check.py --boxes`); check (`check_punic_lifecycle.py --boxes`). The seven columns have no boxes, so none shows the switch |
| SR-69 Levels follow the zoom: same-side marks that overlap by more than a third fold into their army's mark; a camp is an assembly area (every war since 24 Dec 2026, D-111: into the nearest unit above them; the Punic Wars into their army's) | A | A | A | A | A | A | A | preset `punic-wars` (`levels.overlap`, `levels.swap_seconds`); player (`levelFold`, `lvShare`, `lvBoxed`; the probe's `lv`); exporter (Positions `phase_from_share`, `phase_to_share`); check (`check_punic_battles.py` counts a side folded into its army's mark as drawn) |
| SR-70 One key in the shared player: every symbol and line the page draws, in groups; the front line (FLOT) worked out (every war since 24 Dec 2026, D-114; each war's own words and extras) | A | A | A | A | A | A | A | preset `punic-wars` (`key.standard`, `flot.on`, `flot.gap_m`, `flot.strips`); player (`stdKeyHtml`, `sideAdj`, `flotLines`, `flotSvg`; the test hook `flot()`); style (`.orkey.std`) |
| SR-71 A page that opens on a sea battle opens wide on where the fleets set out, brings them up in column and deploys them into the drawn lines as the camera eases in (Punic Wars: Ecnomus, Mylae, the Aegates) | N | N | N | N | N | N | N | data only: a first phase (or the day before), its rows `inferred`, `low`, `phase_from_share` and `phase_to_share` (SR-69), camera keyframes (SR-54); exporter, player and format unchanged |
| SR-73 All cavalry and dragoons are drawn with the cavalry's one diagonal line; a unit the sources call dragoons has the word "Dragoon" in its frame, militia the word "Militia"; no horseshoe on any map (every battle) | N | A | N | N | N | A | A | player (`unitSvg`, `drgWord`, `milWord`, `symHW`); Units `branch`; check (`branch_rules`) |
| SR-74 A page with a box of numbered events has buttons for the next event and the one before (every war) | N | N | N | N | N | N | N | player (`ffPlace`, `vwFf`, `kbFf`); check (`tests/pages/event_buttons.py`); so far the Greene chapter and the Trenton campaign, opened from their chapters |
| SR-75 A number stands beside the mark of the place or force its line names, never mid-route where no route is drawn; a name in a line shows beside a symbol or place (pages with numbered events) | N | N | N | N | N | N | N | player (line ties); check (`number place` rows, `tests/pages/table_views.py`; South Carolina 1781 only); person on the other pages. The seven columns have no box of numbered events; the Greene chapter and the Trenton campaign, opened from their chapters, do |
| SR-76 The top-left link reads "Return to Campaign" and goes one level up; every map page is dark (every war) | A | A | A | A | A | A | A | build (`way_back`, `HEAD`); check (`tests/pages/standard.py`, `way_back`) |
| SR-77 Small screens: no source tags or lists in the text; every source under the i button (every war) | A | A | A | A | A | A | A | player (`smallScreen`, `refsHtml`); check (`tests/pages/common.py` phone, `tests/pages/parts/all_small_screens.py`) |

Since 25 Nov 2026 there is a seventh kind of playback, the **orientation** (clashes and places, no units), built for the South
Carolina chapter and tried so far only on made-up rows (`tests/orientation/make_demo.py`). No orientation is on the site yet, so it has no
column; the section "Orientations" below says which rules reach it.

Notes on the matrix. Guilford Courthouse (26 Nov 2026): the carry-forward check before it was built found every rule that reaches a tactical battle already kept by the presets, the exporter or the player; SR-19 is A* because the standard modern study (Babits and Howard, 2009) has not been read, and SR-12 and SR-14 are met by a reconstruction whose lines are Hatch's (1971) on today's terrain. `python3 tools/consistency_check.py --against main` passes with it. SR-01: the eight a.m./p.m. texts were converted in the session C audit (24 Nov; Morgan's yes), so all six now pass; SR-16: First Ypres has the layer
but no route on record, so it draws nothing and the switch is not offered until routes are entered (F-7). SR-23: the out-of-date Philippine War
CSV was exported on this branch (Morgan's "Accepted" review marks). SR-07: the arrow lead time (how long before a unit sets off its arrow appears) is not scaled like the reach: see F-8.

## History

- [Answers from Morgan (24 Nov 2026)](rules/history/2026-11-24-answers.md)
- [Audit of 24 Nov 2026, evening (session C)](rules/history/2026-11-24-audit-session-c.md)
- [Follow-ups](rules/history/2026-11-24-follow-ups.md)
- [Answers from Morgan (25 Nov 2026): the South Carolina orientation](rules/history/2026-11-25-answers-sc-orientation.md)
- [Orientations: which rules reach them (carry-forward check of 25 Nov 2026)](rules/history/2026-11-25-orientations-which-rules.md)
- [Answers from Morgan (26 Nov 2026): Guilford Courthouse](rules/history/2026-11-26-answers-guilford.md)
- [Answers from Morgan (26 Nov 2026): corrections to the South Carolina map](rules/history/2026-11-26-answers-sc-corrections.md)
- [Answers from Morgan (27 Nov 2026): the South Carolina storyline](rules/history/2026-11-27-answers-sc-storyline.md)
- [Session 2 of the SC storyline (27 Nov 2026): the regional base map, for Morgan to look at](rules/history/2026-11-27-sc-storyline-session2.md)
- [Answers from Morgan (28 and 29 Nov 2026): the storyline loaded (Session 5)](rules/history/2026-11-28-answers-storyline-loaded.md)
- [Changes of 29 Nov 2026 to earlier rules](rules/history/2026-11-29-changes.md)
- [Answers from Morgan (30 Nov 2026): the Punic Wars, Session 1](rules/history/2026-11-30-answers-punic-session1.md)
- [Changes of 30 Nov 2026 to earlier rules](rules/history/2026-11-30-changes.md)
- [The sea battles of the First Punic War (Session 6, 30 Nov 2026)](rules/history/2026-11-30-punic-sea-battles.md)
- [The Punic Wars, Chapter 1 (Session 7, 1 Dec 2026)](rules/history/2026-12-01-punic-chapter1.md)
- [The land battles of the Second Punic War (Sessions 10 and 11, 1 Dec 2026)](rules/history/2026-12-01-punic-land-battles.md)
- [The Punic Wars, the chain of the whole story (Session 15, 2 Dec 2026)](rules/history/2026-12-02-punic-chain.md)
- [The Punic Wars, section 3a (Session 13 step 2, 2 Dec 2026)](rules/history/2026-12-02-punic-section-3a.md)
- [The Siege of Carthage (Session 14, 2 Dec 2026)](rules/history/2026-12-02-punic-siege.md)
- [The Punic Wars, Lake Trasimene (P-6, 3 Dec 2026)](rules/history/2026-12-03-punic-trasimene.md)
- [Answers from Morgan (10 Dec 2026): the Greene preview, Session 1](rules/history/2026-12-10-answers-greene-preview.md)
- [The Greene preview, Session 2 (10 Dec 2026, Opus): the seaboard reconstruction](rules/history/2026-12-10-greene-preview-session2.md)
- [The Greene preview, Session 5b (11 Dec 2026, Fable): plans and hopes, the brief's forces, the 1781 page](rules/history/2026-12-11-greene-preview-session5b.md)
