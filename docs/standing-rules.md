# WarMapper standing rules (the register)

Started 24 Nov 2026 by session A of `claude/consistency-rules-prompt.md`. Master copy: this file, in the repo, versioned with the code.
Read-only mirror for chats outside the repo: `claude/standing-rules.md` in the WarMapper Project (refreshed at the end of every session).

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

**Answers of 24 Nov 2026.** Morgan answered the batch of questions on 24 Nov. His answers are in each rule's entry and listed under "Answers from Morgan" and "Follow-ups" at the end. Session A changed nothing in the player, the exporter or the workbooks. Session B (branch `presets-and-checks`, the same night) built the presets and the check and carried out F-2 and most of F-3; the matrix below is that branch.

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
| SR-56 Routes follow the ground; a straight line needs its reason (Punic Wars) | N | N | N | N | N | N | N | workbook (Routes `route_method`, `route_basis`); `pipeline/route_infer.py`; check (section 6, `route_ground_rules`) |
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

Since 25 Nov 2026 there is a seventh kind of playback, the **orientation** (clashes and places, no units), built for the HIST 340 South
Carolina chapter and tried so far only on made-up rows (`tests/orientation/make_demo.py`). No orientation is on the site yet, so it has no
column; the section "Orientations" below says which rules reach it.

Notes on the matrix. Guilford Courthouse (26 Nov 2026): the carry-forward check before it was built found every rule that reaches a tactical battle already kept by the presets, the exporter or the player; SR-19 is A* because the standard modern study (Babits and Howard, 2009) has not been read, and SR-12 and SR-14 are met by a reconstruction whose lines are Hatch's (1971) on today's terrain. `python3 tools/consistency_check.py --against main` passes with it. SR-01: the eight a.m./p.m. texts were converted in the session C audit (24 Nov; Morgan's yes), so all six now pass; SR-16: First Ypres has the layer
but no route on record, so it draws nothing and the switch is not offered until routes are entered (F-7). SR-23: the out-of-date Philippine War
CSV was exported on this branch (Morgan's "Accepted" review marks). SR-07: the arrow lead time (how long before a unit sets off its arrow appears) is not scaled like the reach: see F-8.


---

## SR-01 24-hour time everywhere

- **Decided:** 18 Nov 2026 (memory; PRD "Trenton corrections and a 24-hour clock", PR 28).
- **Rule:** the clock, the timeline and the panel show times as 24-hour (07:45), never a.m. or p.m.
- **Why:** not recorded beyond Morgan's wish.
- **Scope:** all battles.
- **Built in:** shared player (clock, timeline, panel); exporter times. Event and summary text is typed by hand in each war's workbook (manual).
- **Check:** `grep -rn "a\.m\.\|p\.m\." "data/WarMapper battle data/csv/<war>/Events.csv" "…/Summaries.csv"`.
- **Enforced by:** player shows the clock and timeline in 24-hour time; `consistency_check.py` fails on a.m. or p.m. in an event, summary, opening, About or unit-panel text (a source's own wording, quoted in a row, is left as written).
- **Status:** all six applied. **Session C audit (24 Nov, evening):** the check found eight texts still on a.m./p.m. (Gettysburg GE04 playback text, GE07, GE12, GE13, GE19; Trenton TE03; First Ypres YE09 and the summary of 31 Oct). Morgan said yes to converting them as proposed; done in the three workbooks, re-exported, check clean. Manila had passed since session B.

## SR-02 Landing view

- **Decided:** 17 Nov 2026 (memory; PRD "Landing view and the current map", PR 20). Manila exception 22 Nov (PRD, PR 50 and 57). Cowpens: "at Morgan's choice" 24 Nov (PRD, PR 63).
- **Rule (updated 24 Nov 2026, Morgan's answer):** a battle opens on its own reconstructed map if it has one; otherwise on its period map if one covers the opening view; otherwise on a modern topographic map. It opens on the whole map with no units or lines; they appear when play starts. (Morgan first typed the order "reconstructed, modern topo, period map", then chose "reconstruction first, then the 17 Nov rule", so Gettysburg and Trenton keep their period maps.)
- **Why:** not recorded beyond Morgan's decision.
- **Scope:** all battles. Manila (22 Nov) and Cowpens (24 Nov) were exceptions; with the updated rule they simply follow it.
- **Built in:** shared player `startBase()`; per-battle setting `start_base` (Manila `r99t`, Cowpens `r81t`).
- **Check:** open each playback fresh: the first map and an empty field. `Playback settings.csv`: `start_base`.
- **Enforced by:** exporter: a battle with a reconstructed map on the menu opens on it unless it sets `start_base` (Manila's and Cowpens's rows are gone); player: otherwise its period map over the opening view, else the current map; check: fails if a battle with a reconstruction opens elsewhere, or if it would open on a map kept off the menu.
- **Status:** all applied. Gettysburg and Trenton open on their period maps, First Ypres and Luzon on the modern map, Manila and Cowpens on their reconstructions. The player's default `startBase()` still reads "period map, else modern" and Manila and Cowpens set `start_base` by hand; a new battle with a reconstruction needs the shared default to prefer it (Follow-up F-2). **Session B (24 Nov, branch `presets-and-checks`):** all six open as the rule says; the default now prefers the reconstruction (exporter).
- **24 Dec 2026, Trenton (D-459; pull request 245):** opens on its own reconstruction ("1776 with terrain"), no longer on Faden 1777. Shown both side by side and asked whether the new map should be the default, Morgan answered "A". Set by the exporter's rule, not by hand.
- **26 Dec 2026, Gettysburg (D-518):** opens on its own reconstruction ("1863 with terrain"), no longer on Bachelder's 1876 map. Shown both side by side,
  Morgan chose "A: the 1863 map". Set by the exporter's rule, not by hand. The units still rest on the 1876 map, and the page says so.
- **Since PR 66 (24 Nov):** where a battle opens on a period map it now fills about the middle quarter of the screen, with today's map around it.

## SR-03 "Current map" is a modern topographic map, readable under the units

- **Decided:** 17 Nov 2026 (memory; PRD, PR 20). Muting, terrain shading, scale bar: PRD 16 and 18 Nov, PR 18 and 32.
- **Rule:** the Current map is a modern topographic map for every battle (USGS Topo for US battles, OpenTopoMap elsewhere). The modern map is muted, with a terrain shading layer and a scale bar on every map. The battle's own drawing of today's roads is only the fall-back when the service cannot be reached.
- **Scope:** all battles. **Built in:** shared player; per-battle `modern.*` settings.
- **Check:** `Playback settings.csv`: `modern.tiles` is set for every playback; open the Current map and look.
- **Enforced by:** preset: `us-maps` (USGS topographic map) or `world-maps` (OpenTopoMap) gives `modern.*`; `all` gives the standard Current map (`bases.N.use = current`); check: fails without a modern map or a current base.
- **Status:** all applied. OpenTopoMap is "to revisit before a product" (PRD 17 Nov).

## SR-04 Open zoomed out, then ease in slowly

- **Decided:** 24 Nov 2026 (memory: "start zoomed out so the viewer gets the context of the surrounding terrain, then zoom in slowly"; PRD, PR 66).
- **Rule:** every playback opens one zoom level wider than its first view (twice as wide); pressing play eases the camera in. A link to a moment or view opens there; Start over returns to the wide opening.
- **Scope:** all battles. **Built in:** shared player (`playback.opening_zoom_out`, default 1; Follow `glide_seconds`, default 6 s).
- **Check:** open each playback, press play, watch the first 10 seconds.
- **Enforced by:** player (opening one zoom level wide); preset `tactical`: Follow eases in over 14 s at 0.006 a frame; preset `operational`: `opening_ease` 0.006 (new setting, the battles without Follow); a battle whose first units come later holds with `follow.hold_until` (Cowpens 06:12); check: fails if Follow eases in faster than 10 s or a battle without Follow has no `opening_ease`.
- **Added 24 Nov 2026 (Morgan's answer):** every battle holds on the whole ground until its first units are on the map, then eases in slowly (Cowpens: `follow.hold_until` 06:12, `follow.glide_rate` 0.006, on `main` since pull request 70).
- **Status:** the wide opening is applied everywhere (PR 66 table: opening zooms 10.95, 10.26, 9.18, 10.74, 5.40, 12.49). The hold-then-ease is built for Cowpens only (on `main` since pull request 70): Cowpens applied, A* for the other five (Follow-up F-2; First Ypres and Luzon have no Follow and need the same idea in their own ease). **Session B (24 Nov, branch `presets-and-checks`):** done for all six (presets `tactical` and `operational`).

- **Since 5 Dec 2026 (SR-58, Morgan, every map):** a battle with Follow and no camera plan opens on its whole action (every unit, wherever it
  stands at any time), holds two to three seconds once play is pressed, then closes in slowly. The opening one zoom level wide and the glide
  now reach only the playbacks without Follow (First Ypres, Luzon 1899, the orientations and campaigns with no plan).

## SR-05 Day pauses and summaries

- **Decided:** 19 Nov 2026 (memory; PRD "Menus, day pauses and summaries", PR 37).
- **Rule:** a battle longer than two days stops at the end of each day (or week) with a summary and a Continue button. Two to seven days: pause by default. Over 14 days: ask the viewer first (daily and weekly summaries).
- **Scope:** all battles longer than two days. **Built in:** shared player `day_pause`; `Summaries` sheet.
- **Check:** `battle.json`: `time` length; `summaries` present where over two days.
- **Enforced by:** player (`day_pause`); check: fails if a playback over two days has pauses turned off, warns if it has no summaries.
- **Status:** First Ypres (36 days, 41 summaries) and Luzon 1899 (about 10 months, 45 summaries): applied, "ask" by default. Gettysburg (Day 1), Trenton, Manila and Cowpens run two days or less: not applicable.

## SR-06 Arrows ahead of long moves

- **Decided:** 21 Nov 2026 (memory; PRD, PR 44). Manila trial limit 21 Nov (memory, PR 48).
- **Rule:** a move over 20 km is prefaced with an arrow from the unit's place to its next one along the approximate route, not a straight line. **Updated 24 Nov 2026 (Morgan's answer):** the shortest move that earns an arrow scales with the battle, instead of being 20 km everywhere: Manila's 700 m and Cowpens's 250 m become the pattern for a small field, 20 km stays for campaigns. The values for Gettysburg and Trenton are to be chosen with Morgan.
- **Scope:** all battles; limit per battle. **Built in:** shared player `arrows` (`on`, `min_km`, `lead`).
- **Check:** `Playback settings.csv`: `arrows.*`; play a long move.
- **Enforced by:** preset and exporter: on a battlefield (`tactical`, `arrows.min_share` 0.06) the limit is 6% of the width of the battle's ground: Gettysburg 0.5 km, Trenton 1.3 km; on a campaign (`operational`) 20 km. Manila 0.7 km and Cowpens 0.25 km keep their own, with reasons. Check: fails if a battle has no limit.
- **Status:** First Ypres and Luzon: applied at 20 km (campaign scale). Gettysburg and Trenton run on the 20 km default, so they get no arrows on moves of a few kilometres: A* (F-2). Manila 0.7 km and Cowpens 0.25 km: A* (the trial and the PR 61 value become the pattern). **Session B (24 Nov, branch `presets-and-checks`):** done for all six (Gettysburg 0.5 km, Trenton 1.3 km by the 6% rule).

## SR-07 Arrows run just ahead of their unit

- **Decided:** 24 Nov 2026 (PRD, PR 65, "at Morgan's request": Ogilvie's arrows were standing at the field while he was 3 km off).
- **Rule:** an arrow reaches only a short way ahead of its unit, not to the end of a long road. **Morgan, 24 Nov (his own words): "Arrows will run ahead depending on the time scale being used."** So the reach is not a fixed 6 minutes everywhere: it follows the battle's time scale (minutes at a field battle, days at a campaign).
- **Scope:** all battles. **Built in:** shared player `arrows.reach_minutes` (Cowpens 6).
- **Check:** `Playback settings.csv`: `arrows.reach_minutes`; watch a long move.
- **Enforced by:** preset and exporter: `all`, `arrows.reach_seconds` 6: an arrow runs 6 seconds of play ahead of its unit, worked out at the opening speed (Gettysburg and Trenton 18 min, Manila 60 min, Cowpens 6 min, First Ypres 3 days, Luzon 6 days). Check: fails without a reach. C-12 (6 Dec 2026; Morgan, ME2): on a phase clock the reach is measured against the move's blend (25 minutes), not the gap between rows; only `metaurus` sets a shorter reach (2 s), so its arrow runs a little ahead of Nero's cohorts while their route draws in behind them.
- **Status:** Cowpens applied (6 minutes). Every other battle: A*, once the shared player takes the reach from the time scale (F-2). **Session B (24 Nov, branch `presets-and-checks`):** done for all six (6 seconds of play).

## SR-08 Ships

- **Decided:** 21 Nov 2026 (memory; PRD, PR 45).
- **Rule:** draw ships whenever they are part of the battle, deliver units or give gunfire support to a battle on land. Show the ship with the ground unit's symbol beside it, then the unit landing; the ship fades unless it stays in the battle.
- **Scope:** all battles. **Built in:** `branch` naval units in the workbook (only the Philippine War workbook has any: 11).
- **Check:** `Units.csv` for `Naval`; look for ship symbols in play.
- **Enforced by:** document only (it needs units and sources; F-5).
- **Status:** Manila and Luzon: applied. Gettysburg and Cowpens: no ships: N. Trenton (the army crosses the Delaware in boats) and First Ypres (British naval gunfire off the Belgian coast): **Morgan, 24 Nov: show them where the sources support them.** A* for both (F-5). The notes do not say whether either was considered before.

## SR-09 Map credits behind the info button

- **Decided:** 21 Nov 2026 (memory; PRD, PR 46). Phones 18 Nov (PR 33), touch screens 19 Nov (PR 35).
- **Rule:** credits sit in the i button on every map and every screen size.
- **Scope:** all battles. **Built in:** shared player.
- **Check:** open each playback at phone, tablet and desktop width; no credit line outside the i panel.
- **Enforced by:** player (credits in the i panel, shown for five seconds as a map opens); check: fails if a map, imagery, reconstruction or the modern map has no credit.
- **Status:** all applied (shared player; not re-tested in this session).

## SR-10 Units visibly move; the enemy is shown too

- **Decided:** 21 Nov 2026 (memory, on the Manila playback; PRD, PR 48). The memory entry says "every playback's units".
- **Rule:** units move so a viewer can see it; the enemy side is on the map, not only US forces.
- **Scope:** all battles. **Built in:** data (Positions and Tracks) plus the shared player.
- **Check:** `battle.json`: tracks per side. Today: Gettysburg 27 and 26; Trenton 20 and 16; First Ypres 24 and 26; Manila 22 and 7; Luzon 34 and 9; Cowpens 14 and 11.
- **Enforced by:** check: fails if only one side has units on the map; how well they move stays a person's review.
- **Status:** all applied. The Filipino side at Manila and Luzon is thin, and at Manila mostly inferred and low confidence (PRD, PR 48).

## SR-11 Symbols stay clearly visible; movements and arrows are smooth

- **Decided:** 24 Nov 2026 (memory; PRD, PR 65, "Morgan found four faults").
- **Rule:** unit symbols stay clearly visible (not faint), and movements and arrows are smooth, with nothing popping in and out or jumping. **Updated 24 Nov 2026 (Morgan's answer):** units outside the current event keep 70% strength on every battle (default `event_dim` 0.7).
- **Scope:** all battles. **Built in:** the player fixes for jumps are shared (PR 65: they also removed jumps at Trenton, Gettysburg and Manila). Symbol strength outside the current event is `playback.event_dim`: 0.32 by default, 0.7 at Cowpens only.
- **Check:** `Playback settings.csv`: `event_dim`; `__wm.scene()` samples (PR 65).
- **Enforced by:** preset `all`: `event_dim` 0.7 on every battle; player: smooth moves; check: fails below 0.7.
- **Status:** Cowpens applied. Gettysburg, Trenton, Manila, Luzon: smooth moves applied, symbol strength still at 0.32: A* (F-2: change the shared default to 0.7). First Ypres: its events name no rows, so nothing dims yet; once F-4 gives them rows it needs 0.7: A*. **Session B (24 Nov, branch `presets-and-checks`):** done for all six (preset `all`).

## SR-12 Reconstructed maps carry terrain and city detail, and zooming in gives commensurate detail across the whole window

- **Decided:** 21 and 22 Nov 2026 (memory; PRD, PR 48 and 56).
- **Rule:** a reconstructed period-style map carries terrain and city detail; zooming in gives more detail everywhere on screen, with no empty margin on any screen shape.
- **Scope:** every battle that has a reconstructed map. **Built in:** `Reconstructions` and `Recon layers` sheets, `bases[].terrain`.
- **Check:** zoom in at the opening view and at the edge of the sheet; no blank margin.
- **Enforced by:** document only: look at the screenshots (`tools/screenshots.py`, close view).
- **Woods (25 Dec 2026, D-501; Morgan, shown both: "Green tint, trees close up"):** a wood is an even green tint when zoomed out; its tree marks come
  in from about zoom 13.7, are fetched only then, and the tint falls to half. For any reconstruction with woods (kinds `wood` and `marks`,
  `docs/battle-file.md`). Enforced by the player and `tests/data/check_wood_marks.py`. Gettysburg 1863 is the first map to use it, for its fences and houses too.
- **Status:** Manila and Cowpens: applied (Cowpens not re-checked visually here). The other four have no reconstructed map: N.

## SR-13 No reconstruction banner on the map itself

- **Decided:** 22 Nov 2026 (memory; PRD, PR 55). **Rule:** the "reconstruction" label sits in the i panel, not on the map. The sheet's own title still calls it a reconstruction.
- **Scope:** every reconstructed map. **Built in:** shared player. **Check:** open the reconstructed base.
- **Status:** Manila and Cowpens: applied; others N.
- **Enforced by:** player (no banner on any reconstructed map).

## SR-14 Terrain from today's elevation data is labelled, cleaned, never drawn as a period feature

- **Decided:** 22 Nov 2026 (PRD, PR 53; "the rule this sets for other battles"; memory).
- **Rule:** terrain from today's elevation data is labelled as such, cleaned of buildings where a city stands, and never drawn as a period feature. The relief panel says what a battle's heights are.
- **Scope:** all battles with a terrain base. **Built in:** `bases[].terrain`; map-details panel.
- **Check:** open the map details (i) of the terrain base.
- **Enforced by:** player (labels and the relief panel); document.
- **Status:** Manila and Cowpens: applied. Others N (their terrain shading is on today's map and labelled "Terrain shading on today's map").

## SR-15 One main map on the Type of map menu

- **Decided:** 22 Nov 2026 (memory; PRD "Manila opens on the terrain map", PR 57: "the pattern for other battles").
- **Rule:** one main map on the menu; supporting maps are offered from the map details (base keys `hidden` and `note`).
- **Scope:** all battles. **Built in:** `Playback settings`: `bases.N.hidden`, `bases.N.note`.
- **Check:** `Playback settings.csv`: count bases without `hidden` or `of` that are period or reconstructed maps.
- **Enforced by:** check: fails unless exactly one map besides the current map and the aerial photography is on the Type of map menu. Main maps chosen 24 Nov (session B): Trenton Faden 1777, First Ypres the sketch of the day, Luzon Siebert 1899; the others are in the map details.
- **Status:** Gettysburg (one period map), Manila and Cowpens: applied. Trenton (two), First Ypres (two) and Luzon (three): **Morgan, 24 Nov: do the same.** A* (F-3). **Session B (24 Nov, branch `presets-and-checks`):** done for Trenton, First Ypres and Luzon. **24 Dec 2026 (D-459):** Trenton's main map is the 1776 reconstruction; Faden 1777 is in the map details with a note, his sheet as printed one press from it (the 1:1 button).
  **26 Dec 2026 (D-518):** Gettysburg's main map is the 1863 reconstruction; Bachelder's 1876 map is in the map details with a note.

## SR-16 Routes taken fade

- **Decided:** 19 Nov 2026 at Trenton (memory; PRD, PR 36). Made shared 24 Nov (PR 68, on `main` since pull request 70): a route also fades once its unit moves on without one.
- **Rule:** once a unit has stood still, the routes it took to get there fade out. **Updated 24 Nov 2026 (Morgan's answer): every battle has the routes-taken layer.**
- **Scope:** all battles. **Built in:** `trails.*` settings; shared player.
- **Check:** `Playback settings.csv`: `trails.on`.
- **Enforced by:** preset `all`: routes on, opacity 0.55, fading after 4 seconds of play over 4 more, worked out by the exporter (Gettysburg 12 min, First Ypres 2 days, Luzon 4 days); Trenton (10 min, 19 Nov), Manila (120 and 60) and Cowpens (6 and 6, opacity 0.5) keep theirs with reasons; player: the switch is offered only where a battle has a route; check: fails without the layer.
- **Status:** Trenton, Manila, Cowpens: applied. Gettysburg, First Ypres, Luzon have no routes layer: A* (F-3; fade times to be set for each battle's scale). **Session B (24 Nov, branch `presets-and-checks`):** done for Gettysburg and Luzon; First Ypres has the layer but no routes yet (F-7).

- **4 Dec 2026 (R-2, Morgan: S9; every orientation):** on an orientation a force stands from its arrival at a row until it sets out for the next
  row that has a route, however its rows are cut; once it stands, its line fades over about `trails.arrive_fade_seconds` (3) seconds of play,
  whatever the page's speed (preset `orientation`). Before, standing was measured by each row's own length, and the Punic rows are a day each.

## SR-17 Events tied to units on the map

- **Decided:** 23 Nov 2026 (PRD and tracker, PR 59, BP-32).
- **Rule:** a current event highlights its units and arrows and dims the rest; picking an event frames its rows.
- **Scope:** all battles. **Built in:** events `steps`; shared player.
- **Check:** `battle.json`: events with `steps`.
- **Enforced by:** player (BP-32); check: warns on events that name no rows (First Ypres, 15 of 15).
- **Status:** Gettysburg 19 of 19 events, Trenton 14 of 14, Manila 8 of 8, Luzon 28 of 28, Cowpens 14 of 14: applied. First Ypres 0 of 15: **Morgan, 24 Nov: give them their rows** (the known BP-32 gap). A* (F-4).

## SR-18 Follow camera

- **Decided:** 17 and 18 Nov 2026 (PRD, PR 23, 28, 31). **Rule:** Follow keeps the units in view, does not pulse, pauses when the reader moves the map, and eases by time.
- **Scope:** battles followed by the clock. **Built in:** shared player; `follow.*`.
- **Check:** play with Follow on; the zoom does not change direction repeatedly.
- **Enforced by:** player.
- **Status:** Gettysburg, Trenton, Manila, Cowpens: applied. First Ypres and Luzon have no Follow (followed by the day): N.

## SR-19 A scholarly history read against the reports settles dates and names; the reports stay on record where they disagree

- **Decided:** 22 Nov 2026, Luzon 1899: "Linn wins" (PRD, PR 52). Scope settled 24 Nov 2026 by Morgan ("only if it cites the reports").
- **Rule:** read a scholarly history against the primary reports. Where the history cites the reports or maps it relied on, its reading settles the date or name and is the playback's; the other readings stay in the `Hypotheses` sheet. Where it does not cite them, the playback keeps the better-sourced reading.
- **Scope:** all battles.
- **Built in:** manual (data and the `Hypotheses` sheet, 59 disputed points at 23 Nov).
- **Check:** `Hypotheses.csv`: the adopted reading and who decided.
- **Enforced by:** document only (F-6).
- **Status:** Luzon applied. Elsewhere the notes keep the other reading: Gettysburg keeps Bachelder's times over Reardon and Vossler (C03, C13, 17 Nov); Trenton keeps the 1929 History of Trenton and Stryker over Elliott (TC14, TC15). A* for Gettysburg, Trenton, First Ypres, Manila and Cowpens: each battle's disputed points are to be re-read against this rule (F-6). Gettysburg C03 and C13 and Trenton TC14 and TC15 are the first to look at.

## SR-20 Every time and position is cross-checked against at least one other authoritative source

- **Decided:** 23 Nov 2026 (HIST 340 build prompt, standing rules). Earlier checks: Gettysburg against Reardon and Vossler and the Official Records (17 Nov, PR 21); Trenton against Elliott (17 Nov, PR 26); Luzon against Linn (22 Nov, PR 52); Cowpens audit and Bearss (24 Nov, PR 62).
- **Scope:** all battles. **Built in:** `source_pages` and `cross_checked_by` columns on Positions (manual).
- **Check:** empty `cross_checked_by` on a Positions row; the audit step (Opus subagent) of the Project instructions.
- **Enforced by:** document only (the audit step).
- **Status:** applied for all six according to the PRD notes. First Ypres had the German account added to its Hypotheses sheet (23 Nov, PR 59); no full row-by-row pass is recorded.

## SR-21 Never rate a position `stated` or `high` without a cited source

- **Decided:** standing since the project began (Project instructions; PRD MS-2; Manila prompt 21 Nov).
- **Rule:** a position is `stated` or `high` only if a cited source says so; if unsure, `inferred` or `low`. A reconstructed feature is `high` only when a cited source supports it and a person has checked it.
- **Scope:** all battles. **Built in:** `confidence` and `method` columns; manual review.
- **Check:** a quick check is that no `high` row lacks a source: today none (high rows: Gettysburg 2, Trenton 1, Manila 2, Luzon 24, Cowpens 0, First Ypres 0). It does not show that the source says it; the Opus audit does.
- **Enforced by:** check: fails if a row is `stated` or `high` with no source cited; that the source says so stays the audit's job.
- **Status:** all applied. Luzon's 24 `high` rows have not had an audit recorded.

## SR-22 Rights: host only public-domain or openly licensed material

- **Decided:** PRD (link-and-stream, no scans hosted; undated, in the first week); NOTICE.md; licence 17 Nov (memory, PR 24); restated 23 Nov (HIST 340 prompt).
- **Rule:** host only public-domain or openly licensed material; everything else is linked and cited, never copied. Imagery is streamed, not hosted.
- **Scope:** all battles. **Built in:** `Sources.csv` `rights` column; `maps[].credit`.
- **Check:** every source and map in each `battle.json` has `rights`, `credit` and `source` (true today for all six).
- **Enforced by:** check: warns on a cited source with no rights recorded; document.
- **Status:** all applied.

## SR-23 The CSV files are master; the battle files and a generated workbook come from them

- **Decided:** 10 Dec 2026 (Morgan, D-124: "Yes", then the design approved the same day). Replaces the rule of 15 Nov 2026 (the workbook is master; split by war 23 Nov, PR 59).
- **Rule:** the battle data is the CSV files in `data/WarMapper battle data/csv/<war>/<sheet>.csv`, one file per sheet, with each column's type in `data/WarMapper battle data/schema/`. Change them through `tools/data_io.py`; never open a CSV in Excel and save it. The exporter writes every `battle.json` from them. A workbook for reading is made on demand by `tools/make_workbook.py`, marked "GENERATED: do not edit", and is not kept in the repo. An edit Morgan makes in Excel comes back through `tools/import_workbook.py`, which lists each changed row and writes only after his yes.
- **Why:** Claude makes almost all the edits; workbooks cannot be merged in git (TR-17); rows of text can. Not a database yet: the layout still changes every few days, and a new column is one line in a schema file.
- **Scope:** all wars. **Built in:** `tools/data_io.py`, `tools/export_battles.py`.
- **Check:** `python3 tools/export_battles.py --check`: every battle file meets the format, and every CSV file its schema (each cell's type, required cells, allowed values, no key twice, every id a row names found in its sheet, every setting name listed in `schema/settings.csv`). `python3 tools/consistency_check.py`: every battle file and page is what the CSV files give. `python3 tests/data/check_data.py`: the data tools themselves (the round trip through a generated workbook, the row merge).
- **Enforced by:** exporter; check.
- **Rows keep their order; new rows go at the end.** In 13 sheets the order of the rows reaches a battle file (Sides, Units, Assignments, Events, Hypotheses, Playback settings, Tracks, Nations, Labels, Maps, Clashes, Control places, Name forms: tested 10 Dec 2026 by reversing each sheet).
- **A playback setting's `value`** is a number, true/false or text as `schema/settings.csv` says for its setting, never as it looks: `bases.N.short` is text ("1899"), and "False" in a true/false setting is false (TR-45). A new setting needs a line there; the check fails on a name it does not know.
- **Two branches, one sheet:** git merges changes to different rows. Where both branches added rows at the end, or changed rows next to each other, plain git reports a conflict: `python3 tools/merge_rows.py --merge origin/main` merges the CSV files row by row and stops only where both changed the same cell. Then the export, the build and the checks; `--check` catches an id two branches both took.
- **The helper columns** a reader wants in Excel (a unit's name and side beside its id on Positions, the map links, the counts on Source uses) are `generated` in the schema: not in the CSV files, filled in by `tools/make_workbook.py`.
- **Not a database (D-124 (1)):** revisit after the Atlanta campaign is built, or sooner if someone other than Morgan and Claude edits battle data, Morgan wants a web screen for editing, two sessions on the same war keep needing to run at once, or a broken reference reaches the site past `--check`.
- **Status:** applied to every war (10 Dec 2026). All 29 battle files and pages are byte-identical to those the workbooks gave. The six workbooks as they stood are kept, frozen, in `data/legacy/workbooks-2026-12/` (Morgan: keep them in the legacy directory); nothing reads them. The dated session scripts in `pipeline/` written before this date edit those workbooks and are kept as the record of what each session did; they are not to be run again. A session's script written since uses `tools/data_io.py`.
- **Before 10 Dec 2026** the rule read: "edit the workbook; the exporter writes every `battle.json`; each sheet has a CSV copy that reads line by line in git" (decided 15 Nov 2026; the out-of-date Philippine War CSV of 24 Nov was the one time the copies fell behind). Where an older entry of this register says "the workbook" or names an `.xlsx` file, read the war's CSV files.

## SR-24 Controls and layout on phones, tablets and desktops

- **Decided:** 18 to 22 Nov 2026 (PRD, PR 29, 33, 34, 35, 37, 51); the Rule reworded 19 Dec 2026 (Morgan's yes, SC-16, for the Options pane built in Fix 17). **Rule:** a Start over button; one Options button, the first of the buttons on the right of the map, which opens Type of map, Follow the action, Map options and Battle options together in the text pane; nothing but the key, the clock, the scale and a page's own box or card stands over the left of the map; a text sheet on phones; a fold-away narrower pane on tablets; a draggable pane on desktops. A new button never makes the stack taller.
- **Scope:** all battles. **Built in:** shared player. **Check:** open each at three widths.
- **Status:** all applied (shared; not re-tested in this session).
- **Enforced by:** player; check: fails if a unit on the map has no name or label; screenshots at phone and desktop widths.

---

## SR-25 No "Times are estimates" note under the clock

- **Decided:** 24 Nov 2026 (Morgan's answer, in his words: "Dont show 'times are estimates' under the clock on all maps").
- **Rule:** the clock carries no "Times are estimates" note on any map.
- **Scope:** all battles. **Built in:** `Playback settings`: `time_note.from`, `time_note.text`.
- **Check:** `Playback settings.csv`: no `time_note.*` row.
- **Enforced by:** check: fails if a battle shows a note under the clock. Trenton's and Cowpens's rows were removed (session B).
- **Status:** Trenton and Cowpens set the note: A* (F-3: remove). The others never had it: N. How sure a time is stays in the details of each row. **Session B (24 Nov, branch `presets-and-checks`):** done (Trenton, Cowpens).

## SR-26 The current-map button reads "Modern"

- **Decided:** 24 Nov 2026 (Morgan's answer: he chose a third word, "Modern", over "Today" and "Now").
- **Rule:** the short word for the Current map button is "Modern" on all battles. The long label stays "Current map" (SR-03).
- **Scope:** all battles. **Built in:** `Playback settings`: `bases.N.short` of the current map.
- **Check:** `Playback settings.csv`: the base with `current` true has `short` "Modern".
- **Enforced by:** preset `all`: `base.current.short` "Modern"; check: fails on any other word.
- **Status:** Gettysburg, Trenton, Cowpens say "Today"; First Ypres, Manila, Luzon say "Now": A* for all six (F-3). **Session B (24 Nov, branch `presets-and-checks`):** done for all six (preset `all`).

## SR-27 Tactical battles share their settings unless a reason is recorded

- **Decided:** 24 Nov 2026 (Morgan's answer: "Align battlefield settings").
- **Rule:** the battles followed by the clock (Gettysburg, Trenton, Manila, Cowpens) use one value for deepest zoom, Follow's deepest zoom, blend minutes and the question-mark meaning, and each has the division view where it has divisions. A difference needs a recorded reason (scale, or the ground).
- **Scope:** tactical battles. **Built in:** `Playback settings`: `zoom.max`, `zoom.follow_max`, `rules.blend`, `question_mark`, `formations.*`.
- **Check:** the inventory table in `docs/playback-settings-inventory.md`.
- **Enforced by:** preset `tactical`: deepest zoom 8, Follow's deepest 2.2, blend 4 minutes, question mark = overall (Morgan's values, 24 Nov); Manila has the division view; check: lists every row where a battle differs from its presets and whether it gives a reason. Cowpens keeps Follow 2.4 (a small field). Gettysburg's `zoom.min_factor` was 0.96 (preset 0.9) with no recorded reason; Morgan chose to align it on 24 Nov (session C).
- **Status:** today Gettysburg 1.95 against Trenton and Cowpens 8 (Manila 1.6); Trenton blend 3 against 4; Gettysburg question mark `location` against `overall`; Manila has no division view. A* for the four; First Ypres and Luzon are operational: N. The values are to be chosen in the follow-up session, and Morgan is asked before they change (F-3). **Session B (24 Nov, branch `presets-and-checks`):** done (Morgan's values); one difference without a reason, Gettysburg `zoom.min_factor`. **Session C audit (24 Nov, evening): Morgan said align; the 0.96 row was deleted, so Gettysburg now takes the preset 0.9.**

## SR-28 Orientations: clashes drawn by who won, by shape as well as colour, from cited sources

- **Decided:** 25 Nov 2026 (Morgan's answers, Session 1 of `claude/sc-orientation-prompt.md`; approved the design the same day).
- **Rule:** an orientation shows no unit detail. Each clash is a crossed-swords symbol in the colour of the side that won: red British
  (a Loyalist win counts as British; the pane says Loyalist), blue American, black Cherokee (the legend word is "Cherokee", not "Indian").
  Colour is never the only cue: square British, circle American, triangle Cherokee, and a grey diamond where no side won. A post or stores
  taken with no fight recorded is a small flag in the taker's colour. Where the sources disagree the symbol carries a dagger; the result
  drawn is the one the sources settle on (SR-19) and the pane gives both readings with their sources; grey is only for a result that stays
  indecisive. A clash stands out (with a ring; larger until 26 Nov 2026) in its own month, then stays on the map **at full strength** (Morgan chose this over
  70% or fading), so the end shows the whole record. Where a fleet fought (Sullivan's Island 1776, Charleston 1780), a small ship mark in
  that side's colour stands beside the symbol (Morgan, 25 Nov 2026: orientations only; SR-08 is unchanged for battles).
- **Scope:** every orientation (Morgan, 25 Nov 2026: "Every orientation"). A later one that differs gives a reason, as with presets.
- **Built in:** shared player (`ORI` block in `app/player.js`); battle file `clashes` (docs/battle-file.md); workbook sheet `Clashes`.
- **Enforced by:** check (`orientation_rules` in `tools/consistency_check.py`): every result cites a source, a `stated` or `high` result
  has one (SR-21), and a disputed one cites the other reading's sources; the format check refuses a `won_by` that is not a side.
- **Status:** built and tested on made-up rows (pull request of 25 Nov 2026). South Carolina data comes in Sessions 2 and 3.
- **Corrections of 26 Nov 2026 (Morgan, after his first look at the live map):** the key no longer lists the ship mark or the dagger; ships
  and daggers stay on the map, and the side pane explains the dagger. Later the same morning the key also lost "Ring: this month" and
  "Town, no side on record yet" (Morgan); the ring and the town mark stay on the map. Month by month, a clash no longer swells and shrinks: it fades in at its
  own size and a plain ring marks its month ("the symbols 'pulse' ... that doesn't look good"). Found the same day: on a reconstructed map
  a style rule for its town dots painted every circle of the orientation dark brown, so American circles looked black and the month's ring
  was a dark disc; the orientation's circles are now exempt (class `os`). **Scope:** every orientation (Morgan, 26 Nov 2026, asked "all
  future orientations or only South Carolina?": "yes", all). Built in the shared orientation style.

## SR-29 Orientations: control of places, each change dated and sourced

- **Decided:** 25 Nov 2026 (Morgan's request: "showing the current state of which side controls which towns and villages").
- **Rule:** towns, villages, forts and ports each carry a small marker of the holder's shape and colour; contested (no side firmly holds it)
  is a hollow grey diamond. In South Carolina, Cherokee towns are a fourth state (black triangle) until the cession of 20 May 1777
  (Morgan, 25 Nov 2026). Each change of hands is a dated row with its basis, method, confidence and sources. The markers show throughout
  play (Battle options can hide them) and the closing pane lists who held what.
- **Scope:** every orientation. **Built in:** shared player; battle file `places`; sheets `Control places` and `Control`.
- **Enforced by:** check: every change of control cites a source; `stated` or `high` needs one (SR-21).
- **Correction of 26 Nov 2026 (Morgan: "Show towns on map from the beginning"):** towns, villages, ports and settlements show from the
  opening view, with their names, as a plain town mark (no side) until a change of control is on record; a fort or post shows once it is on
  record. This is an exception to SR-02's empty opening field: the towns are part of the map, the clashes still wait for play. A place's
  marker no longer swells when it changes hands. **Scope:** every orientation (Morgan, 26 Nov 2026: "yes", all future orientations); built in
  the shared orientation style.

## SR-30 Orientations: month by month, busy months slower, one stop at the end

- **Decided:** 25 Nov 2026. Morgan first asked for "a pause at each year"; asked again, he chose **one stop at the end only** (confirmed
  the same day). Busy months play slower (his yes): about a second a month plus half a second for each event in the month, at speeds of 2,
  1 and ½ seconds a month. Gaps in the list (South Carolina 1777 and 1778) are not filled from other lists: they are flagged on the timeline,
  on the map and in the year's summary (Morgan, 25 Nov 2026).
- **Rule:** the clock shows the month; the forward and back buttons move a month. Each year has a summary, shown in the pane while that
  year plays; the stop at the end shows the closing summary, the wins by side and year, and who held what. It opens on its own base map,
  zoomed out and with no symbols, and eases in when play is pressed (SR-02, SR-04); the camera stays on the whole state (no Follow, SR-18 N).
- **Correction of 25 Nov 2026 (afternoon), South Carolina only (Morgan: "South Carolina only"):** 1775 to 1777 plays event by event, each event half a second after the one before; the playback stops at the end of 1777 with a recap of 1775 to 1777 (the year summaries, the gap, who held which places); Continue runs it month by month from 1778. Set in South Carolina's own Playback settings rows (`orientation.phases`, until 1777-12-31), not in the preset, so other orientations stay month by month with one stop at the end.
- **Correction of 26 Nov 2026, South Carolina (Morgan):** the event-by-event stretch is replaced by a **year reveal for 1775 to 1779**: all of
  a year's clashes come on together, grow slowly into a large symbol and ring, the map stops while a bubble beside each gives the date and
  what happened (3 seconds, between half-second fades), the bubbles fade and the symbols shrink to their standard size; then the next year.
  1777 and 1778, with no clash drawn, hold for the same time on their gap notes. The recap stop moves to the end of 1779; from 1780 the map
  runs month by month. The forward and back buttons move a year until 1780. Set in South Carolina's own Playback settings
  (`orientation.reveal`; `orientation.phases` removed). On a phone the bubbles give the date, the name and who won only.
- **Second correction of 26 Nov 2026, South Carolina (Morgan):** "At the end of 1776, move steadily over 2 secs to 1779": 1777 and 1778 (no
  clash drawn) get no reveal of their own and are crossed together in 2 seconds (`empty_seconds` 2). "Eliminate the 'continue' button":
  no recap stop at the end of 1779 (`stop` false); 1780 runs month by month straight on. 1779 is revealed like the years before it.
- **Third correction of 26 Nov 2026, South Carolina (Morgan):** month by month from 1780, each month with a clash stops at its end with a
  bubble on each of its clashes, as the years before (`months` true; the symbols keep their size, so nothing pulses). A stop with three or
  more bubbles lasts 5 seconds, otherwise 3 (`many` 3, `hold_many_seconds` 5; years and months). 1777-1778: one box on the map, "Relative
  calm and little military activity on land in South Carolina in 1777-1778", for 3 seconds, then the 2-second crossing to 1779
  (`empty_text`, `empty_hold_seconds` 3); the map's gap notes give way to it there, the pane keeps them. The main roads are named on the
  map like the rivers (Labels, kind `road`; short forms of the traced roads' names, approximate), the name set just above its road.
- **Scope:** every orientation. **Built in:** preset `orientation` (`day_pause` false, `orientation.month_seconds` 1,
  `orientation.event_seconds` 0.5, `orientation.speeds` [2, 1, 0.5], `opening_ease` 0.006); shared player.
- **Enforced by:** check: an orientation that pauses during play fails; a year without a summary, or no closing summary, is a warning.

## SR-31 Reconstructed maps follow the clock

- **Decided:** 25 Nov 2026 (Morgan's answer, Session 4 of `claude/sc-orientation-prompt.md`: "Yes, every reconstruction (Recommended)").
- **Rule:** a line of a reconstructed map is drawn only on the days its `from` and `to` cover, compared by the day: a fort comes on when it was
  built, a boundary goes when the land was ceded, siege lines show only in their year.
- **Scope:** every reconstruction. Manila's and Cowpens's lines cover their battles' days, so they look as before (screenshots, 25 Nov).
- **Built in:** shared player (`rcDateTick` in `app/player.js`: the date is added to every layer's filter of a reconstruction).
- **Check:** open the South Carolina orientation in 1776 and in 1778: the Cherokee boundary shows, then is gone.
- **Enforced by:** player.
- **Also (30 Nov 2026, Session 2 of the Punic Wars; Morgan: "Every map with a names index"):** a place founded in
  the period (a colony, a camp) is named on the map only from its founding: its first name form carries the date (`valid_from`), and the label
  waits for it. The Mediterranean reconstruction (`med-ancient`) dates its roads (Via Flaminia from 220 BCE, Via Aemilia from 187) and
  Carthage's enclosed harbours (from about 200 BCE).
- **Also (2 Dec 2026, Session 14 of the Punic Wars, the siege of Carthage): on a phase clock.** A battle on the phase clock has one date for
  the whole playback, so its reconstruction could not change as it played. A feature may now name the phase it comes on in (`phase_from`,
  `phase_share` in the GeoJSON; `show` in the battle file): Scipio's ditches across the isthmus come on through phase 3, the mole in ten lengths
  through phases 4 and 5, the Carthaginians' new channel in phase 5 and the brick wall on the quay at the end of phase 7. **The rate at which a
  work grows is the playback's, not a source's** (Appian gives twenty days for the lines and no rate for the mole): each feature's record says so.
  **Check:** `tests/orientation/check_punic_siege.py` (which works are on the map at the end of phases 2, 3, 4, 6 and 8).
- **Also decided in Session 4 (South Carolina only):** the Cherokee boundary as Mouzon draws it, to the cession of 20 May 1777, and no inferred
  settlement line; the close-up ink of a Charleston siege plan, like Manila's 1898 plan, to be added after Morgan has judged the look of the pilot.

## SR-32 Orientations: forces on the move, one symbol a side

- **Decided:** 26 and 27 Nov 2026 (Morgan, 26 Nov: "I don't need to see subordinate units for these movements. Just one unit symbol per side
  for each of the movements/engagements"; 27 Nov, Session 1 of `claude/sc-storyline-prompt.md`, the design approved the same day).
- **Rule:** a movement in an orientation is one symbol per side, the force as the sources name it, its commander as the label: the battles'
  unit frame in the side's colour with its branch mark and an army or detachment mark, so it is never taken for a clash. Mounted riflemen who
  fought on foot are **Militia** (28 Nov 2026), shown since 24 Dec 2026 by the word "Militia" in the frame (SR-73; the horseshoe of 27 Nov 2026 is dropped). While a force moves the clock runs a day at a time (0.3 s a day) and the date shows; months again once no force moves (five more
  days first, so the route can fade). All forces on the move are drawn **at full strength** (not the battles' 70%, SR-11). The route follows
  Mouzon's road where a source names the road, otherwise a straight dashed line; both `inferred` and `low` unless a source describes the
  road. When a movement reaches its fight in 1a the symbol leaves, the route fades and the clash stays; in a campaign (1c) the armies stay on
  the map. A force beyond the screen shows at its edge with its name and where it set out from; no new events are added for its start.
  A reveal year with a force on the move plays its months, and a clash a force marches to comes on as it is reached; the year's reveal follows.
- **Scope:** every orientation (Morgan, 27 Nov 2026: "Every orientation" for the symbol, Dragoons, routes, full strength and the edge).
  The choice of movements for South Carolina (M1 to M8, M3 Waxhaws only with a route, M7 as standing pairs) is this chapter's.
- **Built in:** shared player; preset `orientation` (`event_dim` 1, `orientation.move_day_seconds` 0.3, `move_tail_days` 5, `trails.fade_after`
  2 and `fade_over` 5 days); exporter (`via_basis`, Routes `along_recon`, a straight route for a force with none on record); format (`dragoons`).
- **Status:** built and tested on made-up rows (`tests/orientation/make_demo.py`). South Carolina's movements come in Sessions 3 and 5.
- **Carry-forward:** SR-06, SR-07 and SR-16 (arrows ahead of long moves, their reach, routes taken) now reach orientations through the forces
  on the move, at campaign scale (arrows only for moves over 20 km); SR-11's 70% is replaced in orientations by full strength.

- **4 Dec 2026 (R-2): replaced for the Punic Wars by SR-55.** "When a movement reaches its fight in 1a the symbol leaves", and the evening rule
  of 29 Nov that an orientation's force fades out after its last row, no longer apply to a Punic playback: every force has an end state. South
  Carolina, Cowpens and Guilford Courthouse keep this rule.

## SR-33 The connection rule: every movement meets an event on the map

- **Decided:** 26 Nov 2026 (Morgan: "Each movement should connect in timing and location with the actions/events currently on the map");
  made a check 27 Nov 2026.
- **Rule:** every force on the move is tied to at least one event: an event names one of its waypoints (Events `pos_ids`); that waypoint is
  at the event's clash, or at the place whose change of hands the event is, within the larger of the two `precision_m`; and its dates overlap
  the event's. Waypoints are steps, not new events. Where a waypoint reaches a place with a Control row held then by the other side and no event
  ties them, the arrival must not contradict the row: shown to Morgan, neither changed quietly.
- **Scope:** every orientation. **Enforced by:** check (`movement_rules` in `tools/consistency_check.py`: fails; the control case warns). The
  made-up test moves a waypoint 48 km off its fight and the check catches it.
- **30 Nov 2026 (Morgan, Punic Wars Session 5: "Yes just Punic Wars"):** for the Punic Wars only, a loss at sea is a third kind of event a
  movement may end at: a storm, drawn with a storm icon where the ships were approximately lost (clash `kind` `storm`, built 1 Dec 2026 in
  Session 7). South Carolina and the other maps are unchanged.
- **2 Dec 2026 (Morgan, Punic Wars P-2, D-21: "Do A"; "Aground is ok"):** for the Punic Wars only, a fleet that ran aground and got off is a
  clash of `kind` `aground` (a ship heeled over on a shoal line, won by no side, left out of the wins). A clash may carry `line_to`, a thin line
  from its mark to the inferred place: Meninx, 252, the mark on the island and the line to the shoal where the fleet is drawn.
- **1 Dec 2026, Session 7:** the sea-and-land check (`sea_land_rules`) no longer tests a leg of kind sea or land within 3 km of either end, or
  the end's own precision up to 10 km: a port the sources name is a town's point, often a little inland (the rule Session 5's rows were made to).
  The older `voyage` routes (South Carolina) are unchanged.
- **25 Dec 2026 (pages in views; Morgan, asked whether a force that never moves may go without an event there: "Yes. But only if the stationary unit is at a
  location for some verfied operational or tactical purpose."):** on a page in views, a force with one waypoint, which never moves, needs no event, but
  its note must open with why it stood there and the source and page: "Purpose: winter garrison, in Howe's chain of posts (S59 p. 30)." The source must be
  one the row cites. The check can see that a purpose and a source are given; whether the page bears it out is for whoever writes the row to verify. A
  force whose purpose cannot be verified is not drawn, or is shown to Morgan. A force that marches still needs its event, a tie is still held to its
  place and dates, and pages without views are unchanged. **Enforced by:** `movement_rules`; tested in `tests/pages/trenton_campaign.py`.

## SR-34 Campaign orientations play in legs

- **Decided:** 27 Nov 2026 (Morgan: "for 1c use text callouts and symbols like you used for 1a"; the six legs of 1c; the design approved
  with 0.5 s a day).
- **Rule:** a campaign orientation plays in named stretches of days (Summaries kind `leg`), 0.5 s a day, each ending in a stop with a bubble on
  each of its clashes and on each force whose waypoint carries a callout (3 s, 5 s with three or more), then runs on by itself (SR-30: no
  Continue). The pane shows the leg's summary and its events; back and forward move a leg. At its end the clashes fade and the places fly
  their flags (SR-28), then the closing summary, the bridge and Next.
- **Scope:** every orientation that has legs. **Built in:** player; preset `orientation.legs.day_seconds`; format (`leg`, step `callout`).
- **Status:** built and tested on made-up rows; 1c's legs come in Sessions 4 and 5.

## SR-35 The storyline gate: a summary, a bridge and Next at the end of every section

- **Decided:** 27 Nov 2026 (Morgan: "At the end of 1a to 1d, there should be a summary and have the user click 'next' to move to the next
  section of the campaign"; Next "on the map and in the pane").
- **Rule:** every playback in a chapter, battles included, ends with an end summary whose last paragraph (the bridge, "What came next")
  leads on to the next section; a Next button shows on the map and in the pane once the clock reaches the end; the next playback's opening
  picks up the thread. The last of a chapter leads back to its course page. The transitions are these, not extra screens.
- **Scope:** every course chapter. **Enforced by:** player; `tools/build.py` for a chapter marked `"gate": true` (every playback built, an
  end summary with a bridge, linked both ways, the last to the course page); the South Carolina chapter is marked (29 Nov 2026, Session 5).

## SR-36 A regional map under a battle (option B)

- **Decided:** 27 Nov 2026 (Morgan: "Maps should be able to zoom out so the viewer can see a large scale. For this work it should include South
  Carolina, North Carolina and Southern Virginia"; he chose option B after seeing the prototype on Cowpens; the window 84.9° W to 75.5° W,
  30.9° N to 37.6° N).
- **Rule:** a battle in a chapter with a regional map keeps its own reconstructed battlefield; under it lies the regional map, to which the
  reader can zoom out. The battlefield fades in as the reader closes on the field, and each side is one symbol when zoomed out. Arriving from
  Next, the battle opens on the region and eases in (SR-02, SR-04).
- **Scope:** battles in a chapter that has a regional map (Cowpens and Guilford Courthouse: A*, the data comes with the regional map in
  Session 2). **Built in:** player (`bases[].region`); exporter (a reconstruction another playback owns, and its names); format check.
- **Data (Session 2, 27 Nov 2026):** the regional map is `sc-1775`, extended to North Carolina (to 77° W and the Dan). Cowpens and Guilford
  Courthouse: `bases.1.region` = `rgn`, a hidden base `rgn` (recon `sc-1775`, terrain over the window at tile zoom 8), `groups` one symbol a
  side ("Morgan's detachment" and "Tarleton's detachment"; "Greene's army" and "Cornwallis's army"), `opening_zoom_out` 4. 1a's terrain covers
  the same window at zoom 9. Measured on an emulated phone: 1a 30.8 s and 17 MB to the relief (main: 22.5 s, 12 MB); Cowpens 15.4 s, 10 MB.

- **Since 25 Dec 2026 (D-475; Morgan: "New Jersey map only from the chapter"):** a chapter may hand a battle its regional map (`regional`,
  docs/chapter-file.md). The battle's own file is not changed, so a reader who opens the battle by itself does not see it. For the Trenton chapter;
  Cowpens and Guilford Courthouse keep the region in their own files.
- **Since 5 Dec 2026 (SR-58):** arriving from Next the battle still opens on the last map's view (the hand-off, SR-41), then goes to its whole
  action and closes in from there; it no longer glides in from the region. The regional map is still under the battle for a reader who zooms out.

## SR-37 Boundaries of the time on every zoomed-out map that crosses them

- **Decided:** 29 Nov 2026 (Morgan, on the South Carolina orientation: "The dotted line border should continue along the colonial borders of
  the time" and "Colonial borders should be shown for all zoomed out battle maps the cover multiple colonies. Add this to the rules"; asked,
  he chose one rule for every war: colonies, states and provinces).
- **Rule:** a map zoomed out far enough to cross a boundary of the time (a colony, a state, a province, a country) draws that boundary as the
  dash-dot line, dated by `from` and `to` (SR-31). Where a map of the time draws it, it is traced from that map; where it does not, or the line
  was not yet run, it follows today's line (Natural Earth, S136), method `interpolated`, confidence `low` unless a source fixes the line
  (Georgia's charter of 1732 makes the Savannah the line: medium).
- **Scope:** every battle and orientation. **Built in:** the reconstruction's `boundary` features, drawn by the player on every map that
  carries the reconstruction (the orientation, the campaign, and the regional map under Cowpens and Guilford Courthouse).
- **Status:** the South Carolina chapter: done (layer `province-lines` of `sc-1775`, `pipeline/recon/province_lines_2026_11_29.py`: South
  Carolina and Georgia along the Savannah, Tugaloo and Chattooga; North Carolina and South Carolina to the Georgia corner; Virginia and North
  Carolina west of Fry and Jefferson's line). Trenton (New Jersey and Pennsylvania): done 24 Dec 2026, down the middle of the Delaware, `low`
  (layer of `trenton-1776`; Morgan: "Yes"; D-459). Gettysburg (Pennsylvania and Maryland):
  none on day 1 (Morgan, 26 Dec 2026, D-524: "Yes" to leaving it off). The 1863 map cannot be zoomed out past 39.745 N, and the line is at about
  39.72 N, so no reader could see it; today's map prints it. A map of the march north or the retreat crosses it and is to draw it. First Ypres (Belgium and France): ? ask Morgan whether its widest view needs the frontier.

## SR-38 One look for every town

- **Decided:** 29 Nov 2026 (Morgan asked why the towns were in different type and why some had circles; asked, he chose one style for every
  town).
- **Rule:** every town, village or courthouse on every map is a small round mark with its name in the one type the orientations use for
  places (`.opl`). A town whose holder an orientation tracks keeps its holder's mark and colour; the others get the plain mark. Off the map, its
  pointer uses the same type. The period capitals stay for regions, precincts, the sea and the like.
- **Scope:** every map. **Built in:** player (`townMark`, `mapNames`, `farName`).
- **Also 29 Nov 2026:** a place carries one name, not a second in brackets ("Charleston", not "Charleston (Charles Town)"; the other name
  stays in the row's notes); Cowpens and Guilford Courthouse are named on the regional map.

## SR-39 Crowded symbols set out on a ring, with thin lines

- **Decided:** 29 Nov 2026 (Morgan: "At Charleston and other cities where there are a number of units in the same area, offset the unit
  symbols and point to the location with a thin line"; "Units should be shown on top of, not behind town and city locations").
- **Rule:** on an orientation, forces whose symbols would touch, or sit on a town or a clash, are set out on a ring round the spot, each with a
  thin line and a dot at where it is. **Each force takes the free place on the ring nearest its own side of the spot** (amended 6 Dec 2026,
  below); a force at the ring's own centre takes the places from above left, clockwise. Forces are drawn over places and clashes.
- **Amended 6 Dec 2026 (C-6, Morgan: "Every war"):** at the end of `pw2-to-trasimene` Hannibal's camp lies on the battle-ahead mark (SR-60), so
  the two forces were set out on a ring, filled from above left clockwise: Hannibal was drawn west of the lake and Flaminius east, their thin
  lines crossing, the wrong way round. Now the places are tried nearest each force's own bearing from the ring's centre first, and a place kept
  from before (SR-39's note below) is given up if it lies more than a right angle from that bearing. Seen on the page: Flaminius west, Hannibal
  east, the lines not crossing. Changes where a ring forms on any orientation or hand-off, South Carolina's included; no data and no battle file.
- **Scope:** every orientation and every hand-off (SR-41). **Built in:** player (`oriSpread`).

## SR-40 Units on one row fold into their higher unit until they move apart

- **Decided:** 29 Nov 2026 (Morgan, Guilford: "At approximately 1015 Greene's unit expands to a number of his smaller units all at once.
  This should be done smoothly like other battles").
- **Rule:** two or more units standing on, or setting out from, the same position row, within a symbol's width of one another, are drawn as
  the higher unit they share, one symbol, until each moves away; each then comes out of it as it marches off.
- **Scope:** every battle (nothing changes where no two units share a row). **Built in:** player (`stackFold`).

## SR-41 A chapter's map starts where the one before ended (the hand-off)

- **Decided:** 29 Nov 2026 (Morgan: Cowpens "should start zoomed out from the previous map showing Cowpens centered in the view"; the
  campaign "Start with Cowpens in view ... Fade these units out. Fade in Greene and Cornwallis"; Guilford "Start the map from where the
  previous one left off with Greene and Cornwallis symbols on the map and the appropriate zoom").
- **Rule:** a map of a chapter opens at the place and zoom where the one before ended, showing the symbols it ended on (an exception to SR-02's
  empty opening). Play holds them 2.5 s, fades them over 1.5 s, then this map's own symbols fade in over 2 s while the camera goes to its own
  view. The exporter places the symbols where the named tracks of the playback before last stand, with those rows' sources.
- **Scope:** every chapter. **Built in:** player (`handoff`); exporter (`resolve_handoff`); settings `handoff.*` (Cowpens from the
  orientation, the campaign from Cowpens, Guilford Courthouse from the campaign). The campaign's regional terrain is read at tile zoom 9, as
  the orientation's, so the close view at Cowpens is sharp.

## SR-42 Far places pinned to the edges of the map

- **Decided:** 29 Nov 2026 (Morgan: "The floating text and arrows showing the name, distance and direction of nearby towns move as the map
  moves. Can they be fixed at the edges of the map so they don't distract the viewer").
- **Rule:** a place off the map shows at the edge with an arrow and its distance, both taken from the battle's own centre (`view.origin`), so
  the pointer stays put while the map pans; zooming or resizing keeps it at the edge. Right of the clock's box it sits at the bottom edge.
- **Scope:** every map. **Built in:** player (`farName`).

## SR-43 What came next: dated routes after the battle

- **Decided:** 29 Nov 2026 (Morgan, Guilford: "At the 1605 continue to show Greene's route of retreat going off the map. Zoom out to Speedwell
  Iron Works ... And show Cornwallis retreating back towards Wilmington"; asked, he chose a dated arrow for Cornwallis, who held the field
  until 18 March).
- **Rule:** from a set moment near the end, a battle can draw the moves that followed it as dashed, dated routes in the side's colour, growing
  over a few seconds, with the camera widening to show them. Each route carries its basis and sources; a road not traced is a straight line,
  `inferred` and `low`.
- **Built in:** player; settings `after.*` (Guilford Courthouse: Greene to the iron works on Troublesome Creek, S140; Cornwallis by Bell's
  Mill and Cross Creek to Wilmington, 18 Mar to 7 Apr, S183, S184). The iron works (Speedwell) are on Troublesome Creek; Greene's road
  crossed Reedy Fork about three miles from the field.

## Changes of 29 Nov 2026 to earlier rules

- **SR-28 (the key):** no shape words ("American", not "American (circle)"); the "Small: who holds a place" row and the held-town flag rows
  are gone from the key; the marks and flags stay on the map (Morgan).
- **SR-32 (forces on the move):** a force between two places on record waits at the first (drawn as its last position on record) and sets out
  in time to arrive at the second at 25 km a day (`orientation.march_km_day`), instead of creeping across the whole gap (Morgan: "Unit
  movements should be smoother"; Lincoln's line of May 1779, which crossed a month, no longer lingers). A force on the map for a day or two
  plays a day at a time too (0.3 s a day), so it no longer flashes past (Morgan: "In November and December 1780 ... units flash very quickly").
- **SR-35 (the course page):** the chapter's heading no longer says "Chapter" and its introduction is gone; the orientation is titled
  "South Carolina, 1775 to the Battle of Cowpens January 1781" on the page, the map and the back button.
- **SR-32 (evening of 29 Nov 2026):** a force's box (its callout) comes when it reaches the waypoint that carries it, as a short stop then and
  there, on an orientation without legs (Morgan: "May 1779 Moultrie and Prevost. There are no info boxes"; "On 31 May 1780 units move around
  Camden. Why is there no info box for that movement?"). 1a's movements carry 20 callouts, one per force per month, drafted from each row's own
  text, for Morgan's review. A force fades in over the day before it is placed, and after its last row it stays for a stop within 10 days
  (fading with its boxes) or else fades off over 5 days played a day at a time (Morgan: "In Oct and Nov there are still units that flash
  briefly").
- **SR-32 (29 Nov 2026, later):** an orientation's force moves along one line through all its waypoints, its distance along it a smooth curve
  through the moments it reaches and leaves each one (monotone cubic: it rests where the record has it rest, eases in and out of each stop,
  never runs back); its route line keeps pace with it. A force set aside from a town or another force slides aside and back, and a unit's
  name keeps its side while it can (every battle). Morgan: "show Prevost and Moultrie movements more smoothly, not jerky".
- **SR-41 (evening of 29 Nov 2026):** Next opens the next map of the chapter on its hand-off, never at a moment (`opens_at` empty on N02 and
  N03), so it starts the same as opening it directly (Morgan: "it starts wrong and different than when going directly").
- **Cowpens (evening of 29 Nov 2026):** framed closer in the fight (Follow 4 minutes ahead, 40 m margin, smallest box 420 by 320 m;
  Washington's waiting cavalry left out of the frame until 07:30), Morgan: "The map is zoomed too far out during the actual engagements".
- **Guilford (zoom):** Greene's camp is left out of the Follow frame until 10:45 (`follow.wait`), so the morning fights near New Garden are
  framed at about 500 yards to the inch (Morgan: "approximately 500 yards per inch instead of 1000 yards").

- **SR-32, by sea (29 Nov 2026, Morgan: "show a ship icon arriving and an info box of his landing"; "show the smooth movement of the naval icon
  coming from the north"):** a route of kind `voyage` (Routes sheet) draws its force as a ship in the side's colour while it sails and while it
  waits aboard at a place it will leave by sea; once landed it is the force's own symbol. The course at sea is not recorded: drawn offshore,
  dashed, inferred and low. First use: Clinton's fleet from New York (sailed 26 Dec 1779, S148) coming in from the north-east to Tybee, then
  up the coast to Simmons Island, with boxes at Tybee and at the landing (11-12 Feb, S160).

- **SR-28/SR-32, boxes (29 Nov 2026, Morgan: "make sure info boxes do not overlap units or towns. Put Prevost, Moultrie and Clinton info
  boxes over the ocean"):** an orientation's boxes keep off unit symbols and their names and off towns and their names; a force's box goes out
  over the sea where the sea is within reach of its symbol (every orientation). South Carolina's forces on the move play 0.375 s a day
  (Morgan: "Slow them down about 20%"; the preset's 0.3).

## SR-44 Dates before 1 CE: BCE, at the sources' precision, never converted

- **Decided:** 30 Nov 2026 (Morgan, Session 1 of `claude/punic-wars-prompt.md`: "Conventional, BCE"; asked all maps or one, he ticked it for
  every war before 1 CE).
- **Rule:** a date is printed as the best modern history prints the conventional date ("2 Aug 216 BCE"), never converted from the Roman
  calendar, with whose date it is and "Roman calendar, not converted" in the details; at the precision the sources give ("summer 256 BCE",
  "Oct 218 BCE", "256 BCE"); never with a weekday. The other readings of a date go in Hypotheses (SR-19). No elapsed time is stated from two
  conventional dates.
- **Scope:** every war before 1 CE. **Built in:** player (`WM.ymd`, `WM.yr`, every date through them); exporter and checks (`BCE_SHIFT`);
  columns `date_precision`, `season`, `calendar_note`. **Check:** the tools refuse a date they cannot read; `make_punic_demo.py` round-trips
  `-0255` and `-0215` dates, a season and a year; `check_punic_page.py` fails on a weekday or a missing "BCE".
- **30 Nov 2026, Session 6:** a playback says how closely its own date is known (Playbacks `date_precision`, `season`; `time.calendar.precision`,
  `season`): Mylae prints "260 BCE", Ecnomus "summer 256 BCE", the Aegates "10 Mar 241 BCE" with "Roman calendar" in the note. Never a day
  the sources do not give.
- **1 Dec 2026, Session 7:** an orientation or campaign dated only by years (`time.calendar.precision` `year`: Chapter 1's 1a, 1c, 1e, 1f)
  shows the year alone on its clock, in its legs' spans, in its force bubbles and in who held what, and a link to a section before 1 CE gives
  its years only ("250 to 241 BCE"). The order of events inside a year is the playback's, never printed as a day.
- **2 Dec 2026, Session 12:** a campaign dated by months (`time.calendar.precision` `month`: Chapter 2's 2a, Hannibal's march) shows the month
  alone on its clock ("Oct 218 BCE"), in its legs' spans and in its force bubbles and who held what; each event keeps its own precision in the pane
  (a year, a season, a month). The order inside a month follows Lazenby's diary of the march, never printed as a day.

## SR-45 The phase clock

- **Decided:** 30 Nov 2026 (Morgan: "Phase clock"). **Scope: the Punic Wars only** (Morgan, the same afternoon: "for now, use only for Punic
  Wars").
- **Rule:** a battle whose sources give the order of events and no hours plays phase by phase: the clock reads "Phase 3 of 7" with the phase's
  title, the timeline is numbered by phase, the pane says what each phase rests on, and no hour is shown anywhere. The record's times stay null.
  SR-25 holds (no note that times are estimates); SR-01's 24-hour clock does not apply (there is no hour to show).
- **Built in:** player (`PHS`); exporter (Playback settings `clock` = `phase`, Phases rows, `phase_from`, `phase_to`).
- **30 Nov 2026, Session 6 (the first real battles on it: `mylae`, `ecnomus`, `aegates`):** the pane now carries a block for the phase on the clock
  (its number and title, the playback's date at its precision, what the phase is, what it rests on, its sources, and the calendar note); the
  events list, the unit panel and the closing summary print "Phase n" where a timed battle prints an hour; the clock's tooltip gives the date
  at its precision. A campaign can hold several phase-clock battles (each playback takes only its own battles' phases). **Check:**
  `tests/orientation/check_punic_battles.py` opens the three pages and fails on any hour on the page.

- **2 Dec 2026, Session 14 (the siege of Carthage):** a phase may carry a date of its own (Phases `start`, `end`, `date_precision`, `season`;
  `time.phases[].date`), for a playback whose phases are seasons apart. The phase block and the clock's tooltip print that phase's date at its
  precision: "spring 147 BCE", "147 BCE" (where no source read gives a season), "summer 147 BCE", "winter 147/146 BCE", "spring 146 BCE".
  The other phase-clock battles have one date and are unchanged.

- **4 Dec 2026, R-6 (Morgan's map review of Mylae, M4; Ecnomus E2): moves play in their own phase.** Before, the player moved a unit into a
  phase's row in the last `rules.blend` minutes (25) of the phase before, so each phase's movement played under the title of the one before
  and the last phase had nothing left to show (Mylae phase 4, "The Carthaginians break off"; Ecnomus phase 5). Now, with `rules.phase_moves`
  "start" (preset `punic-wars`; Morgan: all nine phase-clock battles), the move into a phase's row plays in the first `rules.blend` minutes of
  that phase, after its box; a route on record is drawn out as the force goes (a retreat dashed with its arrowhead, SR-55), and a line moving
  to a line keeps its shape (SR-57) with its route drawn beside it. The quiet-time speed-up (SR-54) marks the same minutes busy. In a battle a
  retreat draws no arrow ahead (SR-06) besides its own line. A **key to the lines** stands on every phase-clock battle (TR-07): solid, a line in
  its place this phase; dashed, on the move or after its last record; dotted, strung out in no order (a `loose` track); the arrow ahead; a
  retreat; a fleet. **Built in:** player (`PSTART`, `phaseIn`, `bKeyHtml`). Pages without a phase clock are unchanged.

## SR-46 Fleets on sea lanes; armies on land

- **Decided:** 30 Nov 2026 (the design approved; SR-08 carried to whole sea battles). **Scope:** every playback with a reconstruction that
  draws the sea.
- **Rule:** a fleet is a ship in its side's colour moving along a sea lane traced near the coast (`inferred`, `low` unless a source gives the
  course); naval battles show squadrons, not ships. A sea route that crosses land fails the check; with `checks.sea_land` (preset `ancient`) a
  land route that crosses open sea fails too, unless it is a named crossing. A stretch within 1.5 km of the traced coast is allowed. Fleets drawn
  before this rule (route kind `voyage`) are warned, not failed: South Carolina's Clinton course crosses Tybee by more than that (two warnings).
- **Built in:** exporter (`route_kind`); check (`sea_land_rules`); echelons `fleet`, `squadron`.

## SR-47 Place names: Ancient, Modern, Both

- **Decided:** 30 Nov 2026 (Morgan: "Both + defaults"; asked all maps or one, he ticked it for every playback that has a names index).
- **Rule:** Map options > Place names: Ancient (the form valid on the clock's date, the Latin leading), Modern, Both (the ancient name, the modern
  beneath it when zoomed in); default Both. Summaries are fixed text with the modern name in brackets at first mention. Every place the index
  names has a form for each setting. A course with a names index has a page listing every place, searchable and filterable, with a CSV copy.
- **Built in:** player (`NMS`); exporter (`names`, from the sheets Gazetteer and Name forms in `Sources and notes.xlsx`); check (fails on a place
  with no modern name or no ancient form); `tools/build.py` `names_index`.
- **The index itself (30 Nov 2026, Session 3):** identification is a judgement from the sources, never `certain` without a cited source
  (`ident_source_ids`), and a battle site is `disputed` or `unknown` unless a cited source places it. Every other reading of a disputed place is
  a Hypotheses row (SR-19), listed in the place's `hypothesis_ids`; the reading is proposed to Morgan, and adopted only when he decides (SR-48).
  **Check:** `export_battles.names_index_rules`, run by `export_battles.py --check` and by `consistency_check.py` (section 5), over the whole
  index whether or not a playback uses a place yet; `tests/orientation/check_names_index_rules.py`.

## SR-48 Disputed ground: the adopted reading drawn, the others listed, a dagger for each

- **Decided:** 30 Nov 2026. Morgan first chose "Adopted + thin others"; the same afternoon he changed it: "Do not draw alternate routes on the map.
  Reference alternate routes on the table. Can use small cross on map like in other instances to represent other options." **Scope: the Punic
  Wars, where it is built** (not asked for South Carolina's disputed points).
- **Rule:** the adopted reading is drawn as usual. No line is drawn for another reading: each other option is a small dagger (†, the mark a
  disputed clash already carries) at its key point (a site's place; a route's marked point, such as its pass, else its middle), named; Map options
  > Disputed ground turns the daggers off. The side pane lists every reading in a table (the adopted one "Drawn", the others "† only"), with the
  sources. Which reading is adopted is Morgan's choice once a research session has laid them out; not Claude's, and not decided by popularity.
- **Built in:** player (`altSvg`, `altHtml`); exporter (`alternatives`, from Hypotheses `alt_*`; `@ lat, lon` in `alt_readings` marks where
  the dagger goes). **Check:** `check_punic_page.py` fails if a line is drawn for another reading or the pane has no table.

## SR-49 Boundaries and regions where no map of the time draws them (SR-37 for the ancient world)

- **Decided:** 30 Nov 2026 (Morgan: "Sourced lines + regions shaded"; he ticked it for every war with no period map).
- **Rule:** only a boundary a source gives is drawn, dated; approximate regions (Carthaginian Africa, Roman Italy and the like) are shaded softly in
  the side's colour with no hard edge, marked approximate; today's line never stands in for one of the time (today's borders only in an optional
  layer). SR-37's fall-back to today's line does not apply to such a war.
- **Built in:** reconstruction feature kind `region` (`side_colour`, `approximate`); player (soft fill and blurred edge).

## SR-50 Chapters of a course: when a chapter opens on the last one's map

- **Decided:** 30 Nov 2026 (Morgan, in his words: "If a chapter ends with a unit movement to the next chapter, or if the start of the next
  chapter has the same unit dispositions with the previous do #2 [the hand-off across chapters]; otherwise do 1 [open wide, nothing carried]").
  **Scope:** the Punic Wars (not ticked for every course). With the sections as planned, neither 1f to 2a nor 2h to 3a qualifies.
- **Built in:** SR-41's hand-off, set per chapter's first section only where the rule is met (`handoff.*`).

## SR-51 The pace on the screen at each map's own scale; the middle zooms of a battle over a region

- **Relief of the Mediterranean map (Morgan, 30 Nov 2026, Session 2: "Per your recommendation"; the Punic Wars):** the orientations and
  campaigns read the regional relief at tile zoom 7 (16.5-17.5 s and 9.2 MB on an emulated phone); the hidden regional map under each battle
  at zoom 6 (7.5-7.9 s, 5.0 MB), with the battle's own finer ring. Sea lanes are not drawn; fleets' routes are dotted (preset `ancient`).
  Also decided the same evening: no AWMC data (share-alike); roads traced along Itiner-e (CC BY 4.0); no Alpine approach lines on the base map
  (the valleys show in the rivers and relief; Hannibal's adopted route is the playback's, the other passes daggers, SR-48); a finer coast from
  the elevation tiles only where a battle zooms in close, and always with a sourced correction where the ancient coast differed.

- **Decided:** 30 Nov 2026 (Morgan: "Same on-screen pace"; for the prototype's gap, "1 and 2": a ring of finer relief and a faster ease).
  **Scope of the pace: every orientation** (Morgan, the same afternoon: "Movement Speed: make them match"): the rows are in the preset
  `orientation`. The middle-zoom settings stay in `punic-wars`.
- **Measured after the change** (`tests/orientation/pace_check.py`, 1440 by 900): South Carolina's orientation comes to 32.4 km a second (was
  35), April 1779 to the end in 374 s (was 370), every force as set. The campaign map comes to 25 km a second at its closer view (was 35) and plays
  in 106 to 116 s (was 107); its forces' usual speed is under the pace, but Greene's and Cornwallis's fastest moments run up to about 23% over it,
  past the test's 20% margin (before: about 12%). Not fixed: a wider look-ahead in the pace cap did not change it.
- **Rule:** the fastest force crosses no more than about 60 px a second at the playback's own view as the camera frames it (85 at sea), worked
  out once so the clock does not change speed with the zoom. A battle over a regional map draws finer relief from zoom 8 until the field has faded in, and the camera eases
  through that band four times faster.
- **Built in:** player (`march_px_second`, `region_relief`, `opening_ease_gap`).

## SR-52 The PRD, the tracker and the Decision Register are brought up to date once a day

- **Decided:** 22 Dec 2026 (Morgan, to the proposed wording: "Yes, plus one sentence"). Replaces the rule of 3 Dec 2026 (every session).
  Why: every fix session updated all three before it ended, about 7% of its tool calls and a lot of reading (`claude/workflow-speedup-plan.md`, Step 3).
- **Where they are (keep these links current; if one moves, fix it here, in `claude/standing-rules.md` and in the close-out prompt):**
  - PRD (Claude Doc): https://claude.ai/artifact/ALMPKBAXnQPPTKcf9Vutfk
  - Feature tracker (Claude Sheet "WarMapper feature status"): https://claude.ai/artifact/NDCxxvHedLiNM2LKrV8VVo
  - WarMapper Decision Register (Claude Sheet): https://claude.ai/artifact/RGZUMpJPcZHYh7CTys6eGm
- **Rule:** the PRD, the feature tracker and the WarMapper Decision Register are brought up to date once a day, by an end-of-day close-out
  session, from that day's outcome notes and merged pull requests (`claude/daily-closeout-prompt.md`, Part B). A fix session does not open them.
  Instead its outcome note ends with a **For the close-out** section: the PRD line drafted; each tracker row and what changed in it; each D id
  added or changed, with its status and Morgan's words; the pull request. A day with no close-out is covered by the next one. Any other session
  that makes a decision (planning, audit) leaves the same section in its note.
- **D ids:** a fix session takes the next free D id after the highest one in the register **and** in any outcome note written since the last
  close-out, so two fixes on one day never take the same id.
- **Kept from before:** the close-out does not edit requirement text; a status changes only when "What is missing" no longer lists anything for
  that feature (SR-21's habit: never above the evidence). Morgan edits the PRD in Word with tracked changes: each line goes in its own clearly
  dated paragraph and keeps his edits.
- **Check:** the daily brief (section 5) compares the date of the last PRD line with the date of the last merged pull request and flags a gap.
- **Scope:** all work on all battles and courses. **Built in:** manual (the block in `docs/testing.md`; the close-out prompt).
- **Enforced by:** document only; the daily brief's check is the backstop.
- **Before 22 Dec 2026** the rule read: "every session that adds, changes or finishes a feature, battle, chapter, rule or decision does three
  things before it reports done: opens the PRD and the tracker (if it cannot, it stops and asks Morgan, and never finishes in silence); adds one
  dated line to the PRD's progress notes and updates the tracker's "What exists today" and "What is missing" cells and the Summary note; and
  lists in its report every PRD line and tracker row it changed" (decided 3 Dec 2026; why: these are Claude documents that no commit touches, and
  Sessions 8 to 13 had been logged late in one batch, 19 to 21 not at all).

## SR-53 Fleets never on land; one meaning for each ship mark; a land force aboard is shown with its ship

- **Decided:** 4 Dec 2026 (Morgan's map review of Chapter 1: G1 "naval units never on land; offshore with a line to the shore; rivers and
  straits traced", F2, A1, G2, F4, F3, A2; R-1 of `claude/punic-wars-map-review-prompts.md`). His answers the same morning: **the Punic Wars
  only**; "you can have more than one ship icon, but tell me what each one is for. I like the Trimene icon and the ship icon"; the berth is
  worked out by the exporter ("Exporter works it out"); no new mark for a ship lost ("No, the storm mark is enough").
- **Rule:**
  1. A naval unit is never drawn on land. Where its row places it on land (a port is a town's point, often a little inland), it is drawn at a
     **berth**: open water about 8 km off the nearest coast (less where a strait or bay is narrower), as near the place as that allows, with a
     thin line and a dot to the place. Its routes start and end at the berth. Set out on a ring (SR-39), it takes a place over the water.
  2. **Exceptions:** a route of kind `river` or `lake` follows the water's own line and is not tested against the sea; a route of kind `strait`
     (the Strait of Messina first) runs down the channel and keeps SR-46's 1.5 km allowance all along, because no traced coast is finer than
     the strait is wide.
  3. **Two ship marks, one meaning each:** the **galley** is a fleet, always (in port, under way, fighting); the **small sailing ship** under a
     unit's frame is a land force aboard ship, at sea or waiting to sail. Once landed the force is its frame alone (SR-08). The key names both.
     A force is aboard when its own track has a leg by sea (Routes `kind` sea or strait): no new column. The sailing ship is a map symbol for
     "carried by sea", not a claim about the ships that carried them.
     **Added 4 Dec 2026 (R-7, Morgan: "Keep the ship mark"):** a land force that stands at a place out at sea, reached by sea, is still
     aboard there (the step's `aboard`, set by the exporter): the army on board off Ecnomus at the end of `pw1-fleets` keeps its ship and,
     on a ring, a place over the water, where before it was drawn as a frame alone and pushed onto the land near Licata.
  4. A fleet's track that marches inland (a leg of kind `land`) or stands more than 15 km from the sea gets no berth: the check warns that a
     ground track is wanted (Junius at Eryx in 1f; Mago in 2h; the Rhône in 2a). That is a modelling gap, not a fleet afloat on land.
- **Check:** `naval_rules` in `tools/consistency_check.py`: each naval unit's drawn point at every step (its berth, else its place) must be at sea,
  with no allowance; every move is sampled at every 1 per cent and fails on land, except within 3 km of either end and 1.5 km of the coast
  (SR-46's allowance, kept for the ends) or all along a strait. **Fails** where the playback sets `naval.strict` (the seven Chapter 1 playbacks),
  **warns** elsewhere until R-12 sweeps them. Before R-1 it found 108 failures in 10 of the 20 slots (71 positions, 37 moves; Chapter 1: 74);
  after the berths, 25; after R-1's 14 route fixes in Chapter 1, none in Chapter 1 and 5 warned in Chapters 2 and 3.
- **Scope:** the Punic Wars (preset `punic-wars`: `naval.offshore`, `naval.berth_km`). Every other battle is byte-identical; South Carolina's
  Clinton is still drawn as the sailing ship at sea. **Built in:** exporter (`offshore`, `pipeline/seamask.py`); player (`core.js` step `port`,
  `portLine`, `wetXY` in `oriSpread`, the `aboard` mark, the key); check (`naval_rules`); workbook (`pipeline/punic_r1_naval_2026_12_04.py`).
- **Carried to every war, 12 Dec 2026 (Morgan's review of the Greene lead-up: "Leslie's ships must be in the ocean. Per the Punic Wars,
  this must apply to ALL battle maps. Naval units must either be in the ocean or a fresh body of water like a river or lake. To show a
  naval unit in a tightly contained space, have a line pointing to that location and the naval unit in the body of water"; Fix 1 of
  `claude/hist-340-greene-lead-up-fixes-prompt.md`, decisions D-180 to D-187 and D-197).** The rule's text above is not changed here: the wording
  below was proposed to Morgan (SR-52), **accepted by him on 12 Dec 2026 ("Ok.")**, and is what was built.
  1. *Scope: every battle map in every war.* A naval unit, and any force drawn with a ship mark, is drawn on water the map itself draws:
     the sea, a lake, or a river. Never on land.
  2. *Rivers and lakes are water.* A ship on a river sits on the river's own line, not beside it. A route of kind `river` or `lake`
     follows that line; a naval unit all of whose routes are such is a river flotilla.
  3. *Tight spaces* (a port, a harbour, a river mouth, a narrow bay): the ship is drawn on the nearest water wide enough to hold its
     symbol, with a thin line and a dot to its place. The row's place and ratings do not change.
  4. *A landing:* a land force coming in by sea is a ship while it is over the water and its own frame from the shore to its place.
  5. *Each war keeps its own ship mark* (the galley is the Punic Wars' only), and each mark keeps the one meaning item 3 above gives it.
  6. *The check fails* on any ship drawn on land, in every war, with the exceptions item 2 above already has (`river`, `lake`, `strait`).
  **Built in:** exporter (`afloat_everywhere`: no setting; the Punic Wars keep `offshore`), `pipeline/seamask.py` (`Water`, `water_of`,
  `ship_steps`), player (`seaPolys`, `ashore`, the ring, the names), check (`naval_rules_all`), `pipeline/naval_every_war_2026_12_12.py`.
  **The water used for each map:** South Carolina, the Greene chapter: the reconstructions' own sea and rivers (`sc-1775` from Mouzon;
  `seaboard-1776` from Natural Earth). Manila: `manila-1899`'s bay, river and esteros. Luzon 1899: its cut of today's ground (Natural
  Earth: the sea, Laguna de Bay, the Cagayan) and, since Morgan's "Go ahead and do that" of 12 Dec, the Pasig, the Pampanga, the Guagua
  and the Pasac from OpenStreetMap, so that the Army gunboats, whose six routes are now of kind `river`, sit on their rivers and follow them. Trenton, First Ypres, Gettysburg, Cowpens, Guilford: no ship in the data
  (Trenton's boats and Ypres's ships are still SR-08's F-5); their rivers are in their files for when there is.
  **Found before the build** (the rows' own places, every war but the Punic Wars): 32 ship steps on 5 pages, 11 on land; 12 moves with
  506 of their sampled points on land (Luzon 1899: 8 steps, 8 moves, 501 points; the Greene lead-up: 2, 1, 1; South Carolina: 1, 2, 3;
  the Greene brief: 0, 1, 1; Manila: none). **After:** none on land and none warned (the 7 gunboat stops were warned until the rivers were traced).
  **Standard pages that changed:** `sc-orientation` (Clinton's ship off Tybee stands at a berth about 10 km to seaward with its line, and his
  two courses start and end there; coming ashore at Simmons Island he is his frame from the shore) and `luzon1899` (the warships of the
  Cavite expedition stand in Manila Bay with a line to Bacoor Bay; the gunboats stand on the Pasig, the Guagua and the Pampanga and
  their six routes, of kind `river`, follow those rivers; four rivers added to the file's own drawing of today's ground; one waypoint
  of Wheaton's convoy moved 6 km west, off the coast of La Union). **On the lead-up page** the British ships' schematic point off
  Newport moved 100 km to seaward (Morgan, 12 Dec: "Show the French ships closer to land than the english ships"). `tests/preview/check_preview.py` allows exactly this and nothing else (`naval_only`).
- **The storm and the aground marks (L6), unchanged:** a storm (clash `kind` `storm`, SR-33, 1 Dec 2026) is drawn where a fleet was lost, from the
  moment of its event: off Camarina in 255 BCE (PWE-24, `pw1-africa`), off Cape Palinurus in 253 (PWE-27, `pw1-africa`) and off Camarina again in
  249, Junius's fleet (PWE-35, `pw1-lilybaeum`: the storm of L6). The aground mark
  (`aground`, D-21) is ships that grounded and got off (Meninx, PWE-26), with a line to where they probably grounded. No third mark.

## SR-54 The camera plan: where the camera is, at what scale; quiet stretches speed up smoothly

- **Decided:** 4 Dec 2026 (Morgan's map review of Chapter 1: S1, S10, M1, M5, E1, E2, E3, A3, A4, L1, L3, AE1, AE2 on the camera, S11 and L5 on the
  pace; R-3 of `claude/punic-wars-map-review-prompts.md`). His answers the same day: **the camera plan for the Punic Wars only; the speed-up for
  every war** (S11: "this is the case for all battles"); **"scale" is what the scale bar reads at a 1440 by 900 window** (D-58), the same ground on
  a phone; the plan and the speed-up approved as designed.
- **What was wrong (measured, `tests/orientation/camera_check.py`):** the three sea battles open over the whole Mediterranean (a 200 km bar, centred
  west of Sardinia, 260 to 440 km from the fight), hold there until the first units come on (`follow.hold_until`, about 8 s), then glide in. The
  glide closes in and pans at the same share of the way each frame, and closing in shrinks the view far faster than the pan covers the distance,
  so for 9 to 23 s the camera showed close-up open sea 30 to 190 km off, with every fleet off the screen (M1, E1, AE1). Mylae then settles at a
  1 km bar (M5 asks 2 km). The orientations hold one view throughout (1a reads 20 km; 1c and 1e 100 km; 1f 50 km): nothing follows the action.
- **Rule:**
  1. **Scale is named in kilometres: what the scale bar reads at a 1440 by 900 window** (the bar shows the largest of 1, 2, 5, 10, 20, 50, 100,
     200 km that fits in 130 px). At that window the map is 1068 by 740 px beside the pane; a plan sets the bar about 90 px long, so "2 km"
     shows about 24 km of ground across the map (16 to 41 km keep the bar at 2 km) and "100 km" about 1,200 km (Rome at the top, Carthage near
     the bottom). A narrower window keeps the same ground in view, so a phone's bar reads less. A check allows one bar step either way.
  2. **A playback may carry a camera plan** (Playback settings `camera.keyframes.N.at`, `.centre`, `.scale_km`, `.ease_seconds`): at a phase, a
     leg, an event or clash, or a date, the camera is centred on a place (a names-index place, a control place, or "lat, lon"), or between two or
     more kept in view, at a scale in km. **The page opens on the first keyframe**, with no glide from a wider view (on such a page this replaces
     SR-04's wide opening and SR-36's opening over the region). From one keyframe to the next it eases over `ease_seconds` (3), **panning before
     it closes in**, so the place it is going to is never off the screen.
  3. **Auto-fit:** between keyframes, when what is happening at the same time does not fit (every unit drawn, in a battle; the forces on the move
     and the clashes coming on, on an orientation), the camera widens slowly (one bar step in `camera.fit_seconds`, 4), **at most one bar step**
     past the keyframe's scale, and never closer than the keyframe. What still does not fit is for the plan's values to answer (the check names it).
     **Changed 5 Dec 2026 (SR-58):** the fit is worked out once for each keyframe's whole stretch, so between two keyframes the camera stands
     still, on the keyframe's ground with the screen's margins round it (the view it showed before whenever a force was moving).
  4. A playback with no plan plays exactly as before.
  5. **Quiet stretches speed up, smoothly (every war):** the page marks every stretch of the clock in which nothing moves, nothing fights and no
     event, stop, phase or leg begins (with a second or two of play's room either side), and leaves alone a stretch shorter than 2 s of play.
     Playing through one, the clock gathers speed over about 1 s to 4 times its pace, and slows so that it is back at its pace as the stretch
     ends: never a jump. Never while a box, a stop, a hand-off or a summary is on, nor inside an orientation's year reveal or its event-by-event
     stretches, nor in a skip (those keep their own pace). Moving the clock by hand is not affected. (The page marks the stretches rather than the
     exporter, because only the page knows when an orientation's force sets out.)
  6. **No empty phase:** in every phase or leg, something moves on the screen or a box says what is happening.
- **Default scales** (Morgan's own numbers, 4 Dec 2026; the per-playback values are set in R-5 to R-11, one playback at a time): an orientation
  **100 km**; a campaign leg **20 to 50 km**; a battle **2 to 5 km**.
- **Check:** `camera_rules` in `tools/consistency_check.py` (fails): a plan only where the preset allows it (`camera.allowed`: the Punic Wars);
  each keyframe inside the playback, in order, centred on its ground, with a `scale_km` the bar can read and an ease of at least 0.5 s;
  `pace.quiet` with a factor above 1 and a ramp of at least 0.25 s. `tests/orientation/camera_check.py` plays a page and records the camera every
  second (centre, zoom, the bar's reading, the clock, the units on screen, the boxes, the speed-up): with a plan it **fails** if the page does not
  open on the first keyframe, if the bar is more than one step off a keyframe's scale once its ease is over, if fewer than 80 per cent of the
  drawn units are on the screen in a phase, or if a phase shows nothing moving and no box; without a plan it reports them.
- **Added 5 Dec 2026 (C-3 of the Chapter 2 review; Morgan's HM3, HM4: Hannibal hidden under the Key at New Carthage and at the map's edge at
  Saguntum; TR-25):** (7) **clear of the boxes:** a plan's view keeps every force drawn in its stretch (moving or standing) and every clash
  coming on clear of the Key, the clock, the scale and the map's menus: it pans just far enough, or widens a quarter of a zoom level at a time,
  no further than the one bar step it already allows (`camera.clear_boxes`, preset `punic-wars`; player `camClear`). `camera_check.py` counts a
  unit under one of those boxes as off the screen, and takes `--hash` (a reader's link) and `--size`. (8) **No burst of speed (the Punic Wars):**
  the preset `punic-wars` sets `pace.quiet.min_seconds` 6, long enough for the clock to reach full speed and slow again, so a short gap is left
  at its pace (in June 217 on `pw2-to-trasimene` the clock reached 1.7 times in a ten-day rest and braked at once). Morgan: "Punic Wars only".
- **Added 6 Dec 2026 (C-4, `pw2-hannibal-march`; Morgan's HM6 to HM8):** (9) **the edge of the map's world.** A map's world (the
  reconstruction's ground: for the Mediterranean 7.5 W to 23.5 E, 33 to 46.5 N) stops the camera at its edge. A keyframe whose ground lies past
  that edge at the scale the camera stands at (2a's straits and Gades, seen from 100 km) left the camera waiting there for good, since it pans
  before it closes in and could pan no further. Now, held at the edge for a few frames, it closes in, and the edge loosens as it does (player
  `camStep`, `camHeld`; every plan, so the Punic Wars). (10) **A plan's own ground** (`camera.fit` false, set per page): each keyframe shows its
  own ground with C-3's margin, not widened to the whole stretch's action; 2a sets it, so that the plain of the Po stays at 50 km and the Trebia
  camps at 20 km while Hasdrubal and Gnaeus Scipio move and fight in Spain (Morgan's HM8). (11) **A prologue on the time bar:** where a page
  squeezes the years before its focus into a share of the bar (`lead.share`; 2a's prologue, 237 to 221, in 12 per cent), a year is named on the
  bar only where its name has room.
- **Added 9 Dec 2026 (N-7, Morgan's camera values for seven pages):** (12) **`scale_km` may be 1.5** (the Trebia's high ground, Morgan's choice: "1.5 km"). It is not one of the bar's
  own steps, so the bar still reads "2 km" at that view, drawn a little longer than 90 px; the player reads any number. `CAM_STEPS_KM` in
  `tools/export_battles.py` and `tools/consistency_check.py` gained 1.5 (the plan is for the Punic Wars only, so no other page is touched);
  `camera_check.py` still counts the bar's own steps, so 1.5 passes as a bar of 2 km (one step either way). (13) **`camera.fit` must be a
  real false** in the workbook cell: typed as the text "False" it exports as the string "False", which the player reads as on. On a page whose
  rows come in from far away and then stay (3a's Gulussa from Cirta and Scipio from Lilybaeum; the siege's picked men and Gulussa left at
  Nepheris), the fit widened the view to cover them and the plan never held: `pw3-war-declared` and `carthage-siege` set it false.
- **Scope:** the camera plan: the Punic Wars (preset `punic-wars`, `camera.allowed`); no playback has a plan yet. The speed-up: every battle,
  orientation and campaign of every war (preset `all`: `pace.quiet.factor` 4, `ramp_seconds` 1, `min_seconds` 2). **Built in:** player (`CAM`,
  `camOf`, `camTarget`, `camStep`; `quietMark`, `quietMul`); exporter (`resolve_camera`); check (`camera_rules`); `camera_check.py`; workbook
  (`pipeline/punic_r3_camera_2026_12_04.py`).

## SR-55 Units enter and leave with a reason; boxes explain what happens; every movement is named

- **Decided:** 4 Dec 2026 (Morgan's map review of Chapter 1: G3, S3, S4, S6, S7, S8, S9, S12, F1, AE3; R-2 of
  `claude/punic-wars-map-review-prompts.md`; the design `claude/punic-wars-map-review-r2-design.md`). His answers that morning: **the Punic Wars
  only**; **SR-32's rule of 27 Nov ("when a movement reaches its fight the symbol leaves") is replaced for the Punic Wars** by an end state on
  every track, the routed bodies of the battles becoming "broken" with a box (Cowpens and Guilford keep the old rule); the route-line fade fixed
  on **every orientation**. Then (10:04 PT): the design approved; forces that stay at 70 per cent; the engagement box holds the clock 4 seconds;
  "build as designed" (no cap on faded forces).
- **What R-2 found (why):** the player read `hide_after` only in the battles. On every orientation a force left the map after its last row (a
  stop within 10 days, else 5 days of fading: SR-32's evening rule of 29 Nov) and **between two of its own rows** whenever the next had no route
  (`rules.linger`, 2 days): 77 of the 102 Punic campaign forces left after their last row, and 48 times a force vanished between its rows (the
  armies of 262 for seven months at Agrigentum). SR-16's fade measured standing still by each row's own length, so a chain of one-day rows
  looked like a force on the move: Postumius and Mamilius's line stayed at full strength 220 days after they reached Agrigentum (S9).
- **Rule:**
  1. **Every track has an end state** (Tracks `end_state`): **stays** (the default: after its last row it stands where that row puts it, at 70
     per cent, `lifecycle.stay_dim`, to the page's end); **retreats** (its last move is on a route marked `retreat`: drawn dashed with an
     arrowhead and named in the key, opened by a retreat box; then it stays, or with `end_edge` goes off the edge with its box); **destroyed**
     (`end_event` names a clash its side lost; it fades out with the box); **merges** (`end_into`: it slides into that force's symbol, with a
     box); **leaves** (only with `end_approved`, Morgan's word and date); **broken** (a battle only: a routed body leaves with a box giving its
     last row's own words). Box texts come from `end_text`, from a cited source, paraphrased.
  2. **A force stands where its row put it until it sets out for the next row**: no force vanishes between its own rows.
  3. **Every force that comes on after the opening day has an origin** (Tracks `origin`): `start`, `continues` (`origin_track`: it comes out of
     that force's symbol), `edge` (`origin_at`: it comes in along a dashed line from there), `arrives` or `raised` (a box from `origin_text`).
     Where the sources do not say, the box says so; no route is drawn unless a source gives one.
  4. **Boxes** (`boxes.<kind>.seconds`, `.hold`): an **engagement box** at each clash's own moment (on an orientation, from the clash row: who
     won, the result; in a phase-clock battle, from each event that names its rows), 4 s, **holding the clock**, with a ring that goes with it;
     a stop at a leg's end no longer repeats the clash. Retreat, origin, merge, leave and broken boxes, 3 s, the clock running on. Boxes are set
     off the units, their names and the towns, out to sea where they can be (SR-32's placer). Passed over without playing (a jump, a link), a
     box is not shown and a force that leaves is simply gone.
  4a. **A mark** (R-11, 5 Dec 2026; Morgan's answer on the Aegates circle): a dagger and a label for 3 seconds at a stated moment and place
     (`playback.marks`), in place of a drawn circle or area that only pointed at one thing. Optional; only the Aegates page sets one.
  5. **Every movement is named**: a move longer than a symbol's width at the opening view is named by an event, a callout or a retreat box.
- **Check:** `lifecycle_rules` in `tools/consistency_check.py`: a bad end state always **fails**; a missing origin and an unnamed move **fail**
  where the playback sets `lifecycle.strict` (Chapter 1 once R-5 to R-11 have written their data), **warn** elsewhere, one line a playback (at
  R-2: 87 forces with no origin, 200 of 329 moves unnamed). `tests/orientation/check_punic_lifecycle.py` plays the pages and fails if a drawn
  force vanishes with no box in the 8 s before, or a route line is at full strength 10 s after its force stopped.
- **Scope:** the Punic Wars (preset `punic-wars`: `lifecycle.on`, `lifecycle.stay_dim`, `boxes.*`); the route-line fade (SR-16's
  `trails.arrive_fade_seconds` 3, preset `orientation`) on every orientation, South Carolina's two pages included. Every other battle file is
  byte-identical. **Built in:** exporter (`track_end`, `track_origin`, Routes `retreat`); format check (`end`, `origin`); player (`lcAdjust`,
  `lcCross`, `lcSvg`, the stand between rows, `trailsSvg`); workbook (`pipeline/punic_r2_lifecycle_2026_12_04.py`: the new columns, the preset
  rows, `stays` on 164 tracks and `broken` on the battles' 41).
- **Data still to write (later prompts):** 1a's eleven end states and Hanno's origin (R-5); the origins, retreats and named moves of 1c, 1e and
  1f (R-7, R-9, R-10); Chapters 2 and 3, the siege's 20 bodies among them (R-12).
- **4 Dec 2026 (R-10; Morgan: "Show as it arrives"; TR-30): a move's box on a campaign in legs.** On a campaign played in legs a waypoint's
  callout showed only at its leg's end, and only the latest of each force, so most named moves were never seen on the map (Junius's return by
  sea in 1f among them). Where a page sets `boxes.callout` (`seconds`, 3), each callout also shows as a box as its force arrives at that
  waypoint, the clock running on; the leg's end is unchanged. Punic Wars only, page by page: on `pw1-lilybaeum` since R-10; the other campaign
  pages in legs (1c, 1e, Chapter 2) opt in with the row when their prompts look at them.
- **6 Dec 2026 (C-8; Morgan's IT1 on `pw2-italy-217-216`: "(a) Short visit", a box each for Spain): `boxes.callout.tracks`.** An optional
  list of track ids with `boxes.callout`: only those forces' callouts show as they arrive; every other callout shows at its leg's end as
  before. Without it every force's does (1f). Set on 2c-2 for the two Roman forces in Spain (T2c2-GS, T2c2-SA); since N-9 (10 Dec 2026)
  on `pw2-spain-217`, which those forces moved to.
- **6 Dec 2026 (F-1; Morgan: "(i) Add the rows"): a battle's clash rows, for `destroyed`.** `destroyed` needs a clash of the same playback that
  the force's side lost. A battle on the phase clock may now carry Clashes rows for that alone: the player draws nothing from them on a battle
  page (no mark, no ring, no box; a battle's boxes still come from its phase events), and SR-60's "battle ahead" warning is for orientations
  only. Where the clash names what was `captured`, the exit box reads **Captured**, not Destroyed (Mylae's thirty ships and flagship, PWC-76).
  Trasimene's main body and rear are destroyed on PWC-77 and PWC-78. Punic Wars only, as the lifecycle is.
- **6 Dec 2026 (C-4; Morgan's HM1, "Short prologue"): a command handed over.** Where one force merges into another and that other comes on as
  continuing from it (Hasdrubal's army becoming Hannibal's in 221 on `pw2-hannibal-march`), the reader gets one box, the merge's ("Joins ...",
  with its text), not a second "Sent off" box at the same moment. The origin stays in the record and in the pane. Only 2a has such a pair.

## SR-56 Routes follow the ground; a straight line needs a recorded reason

- **Decided:** 4 Dec 2026 (Morgan's map review of Chapter 1: G4, S5, part of L3; R-4 of `claude/punic-wars-map-review-prompts.md`). The method
  was shown on a sample (1a's routes and 1f's land routes) and approved at 13:44 PT: "I approve the method"; the two Routes columns approved;
  S5 "per your recommendation". It extends SR-06 (21 Nov 2026: an arrow follows "the approximate route, not a straight line").
- **Why:** 326 of the 468 Punic routes had two points (70 per cent), 287 of the 359 land routes; the `pw1-fleets` page said routes were drawn
  straight "unless a straight line would cross land or sea".
- **Rule (the method, `pipeline/route_infer.py`, deterministic):**
  1. **A land leg** follows the roads Itiner-e draws (S198, CC BY 4.0; SR-51's roads note), within a corridor of 25 km or a third of the leg,
     ends joined within 4 to 8 km, used only if no longer than 1.45 times the straight line plus 8 km. Else the lowest-cost path over today's
     relief (Tobler's walking time both ways; the reconstruction's rivers three times their ground; the sea a barrier; since C-6, 6 Dec 2026,
     the reconstruction's drawn lakes a barrier too, except within 1.5 km of either end). Else a straight line,
     with its reason. A march keeps 4 km clear of a town the other side holds on the day it sets out (the Control rows; its own two places
     excepted).
  2. **A sea leg** runs along the coast from berth to berth (SR-53's berth), the 2 km next to the traced coast four times dearer, water more than
     20 km out twice, more than 60 km out three times; a route that goes more than 40 km from land is marked an open-sea crossing.
  3. **Kept:** kinds `strait`, `river`, `lake`; a route along a traced line; a route whose `route_method` is `source` (a source gives the course).
  4. **Every route the method draws is `inferred`, `low`**; Itiner-e draws the roads of about 150 CE and dates almost none, so the basis says
     the road is the likely line, not a source's. The Routes columns `route_method` (road, relief, coast, open-sea, straight, source, keep) and
     `route_basis` record it; the exporter does not read them (no change to the battle file format).
  5. **Disputed ways** follow SR-48: the adopted way is drawn, another is a dagger (S5: the Alcantara valley, PWH-123).
- **Check:** `tools/consistency_check.py` section (6), `route_ground_rules`: a Punic land or sea route with a `route_method` and no
  `route_basis`, or a method the rule does not know, **fails**; a straight route drawn before R-4 is **warned**, counted by campaign.
- **Scope:** the Punic Wars (Morgan was not asked about other wars; the trends register recommends "All" for TR-02). Battles' squadron
  courses (Routes with a `battle_id`) are hand-drawn and left alone. **Built in:** workbook (`pipeline/punic_r4_routes_2026_12_04.py`).
- **Status:** Chapter 1 done (104 routes: 27 road, 11 relief, 30 coast, 15 open-sea, 5 straight, 16 kept). Chapters 2 and 3 (274 straight
  routes warned): R-12 or a later session.
- **C-6 (6 Dec 2026): lakes.** The march to Lake Trasimene (RPW-T2c1-HA-08, drawn by R-12's run) went 14 km over the region map's lake, which
  is Natural Earth's 1:10m outline, its north shore about 1 to 2 km south of today's; the method did not see lakes. It now treats the
  reconstruction's `lakes` layer as a barrier (a camp by a shore may stand inside the coarse outline, so not within 1.5 km of either end).
  Every Punic land route was tested against the 23 drawn lakes: only RPW-T2c1-HA-08 (13.9 km) and RPW-T2c1-FL-04 (0.5 km, at its end, the
  Roman camp by the lake, which stands 0.4 km inside the outline) crossed one; HA-08 was redrawn along the north shore, FL-04 is unchanged.

## SR-57 Lines keep their order: a line unfolds, never folds or flips, between two rows

- **Decided:** 4 Dec 2026 (Morgan's map review of Chapter 1: M2, Mylae, "show the straight line, then the smooth extension of the Carthaginian
  line on the Roman flanks, as already drawn at its end"; E4, Ecnomus; TR-12; R-6 of `claude/punic-wars-map-review-prompts.md`). Shown three
  ways on Mylae's own rows (padded as before; resampled; unfolded); Morgan chose **"C: unfold"**, for **every war**.
- **Why:** between two rows a line changed shape point by point, the shorter padded with copies of its last point. A line of 2 points becoming
  one of 5 folded (Mylae phase 2 to 3: through the Roman line); a line whose next row runs the other way flipped through itself (Ecnomus has four:
  EC13, EC23, EC52, EC81; Metaurus ME35; the Trebia TR56; Trenton T42). Counted on 4 Dec 2026: 15 such changes in the Punic battles, one
  elsewhere (Trenton).
- **Rule:** two lines with the same points in the same order blend point by point, as before. Otherwise both are spaced evenly along their length
  with their ends matched, and the line **unfolds**: its middle settles onto the next line's middle while its wings run out along the line drawn
  for the next row; a line that grows shorter draws its wings in the same way. Positions are unchanged: this is how the page moves between them.
  Two friendly lines do not cross unless a source says they did (to check by eye at R-8 for Ecnomus).
- **Built in:** player (`blendG`: the battle clock's shift between rows and its moves with no route); preset `all`, `rules.unfold`. The orientations
  already resampled their lines (`morph`) and are unchanged.
- **Status:** built; Mylae checked by eye. The other battles change only where their lines did not pair up (the list above).

## SR-58 The calm camera: no pulsing; open on the whole action; close in slowly; widen for a retreat

- **Decided:** 5 Dec 2026 (Morgan, for **every map**: "Maps should not pulse in and out over short periods of time. These small zoom changes
  are distracting. In general, maps should start centered on where the events and actions will occur zoomed out far enough to see all the units,
  where units might be coming from during the action, and where units might retreat to at the conclusion of the time covered for the specific
  map." His example of a map pulsing: 1a, `pw1-sicily`, May 262 BCE). He went on: "Before actions begin and before units deploy into formations
  to fight, the map should slowly zoom in on the area. The current speed used is generally good. The scale will depend on the size of the battle
  and if other events are happening elsewhere on the map. In general 2km-5km scale for naval engagements and 1km scale for ground. However, its
  more important to see other units moving or retreating as part of the battle then to zoom in too close. When there are battles happening
  across a large area: for instance Spain and Italy during the 2nd Punic Wars, then keep zoomed out to show both for 2-3 seconds and zoom in on
  the more important / bigger battle. The map can zoom back out from a battle to show a longer line of retreat, to show reinforcements
  approaching and so on. If multiple events are happening in something like the size of Italy, its ok to keep the map zoomed out far enough to
  see them all. I may provide specific instructions on certain maps to change zooms."
- **What was wrong (measured, `tests/orientation/pulse_check.py`, the camera recorded five times a second):**
  1. **A plan's fit pulsed.** With a camera plan (SR-54) the fit between keyframes was worked out afresh every frame from what was happening in
     the next three seconds of play. It fitted the keyframe's own ground together with the action, with the screen's margins round both, so
     the camera sat a third of a zoom level wider than the keyframe whenever any force was on the move, and came back to the keyframe's exact
     scale whenever none was: on 1a, **38 changes of scale in 262 s of play**, 30 of them a reversal within 12 s; on 1e 26 (12); on 1f 38 (28).
  2. **A plan dipped out and back between keyframes.** Going from one keyframe to another the camera first widened until its goal was within the
     middle of the screen, then closed in again, even between two keyframes of the same scale (1f, following Hamilcar: out 0.66 of a zoom level
     and back within two seconds).
  3. **Follow battles opened far out.** The Punic land battles and the siege opened over the whole Mediterranean (seven zoom levels out) and
     glided in for 70 s or more; Cowpens and Guilford Courthouse opened over the region. None of them pulsed in the sense of 1, but none opened
     on its action, and several closed in on the first units and drew back as the rest came on (Trenton: in 3.6 levels, out 1.1, in 0.9).
  4. **Guilford Courthouse dived at its end.** The view for "what came next" (SR-43) was read as metres, not as west, south, east, north, so at
     16:05 the camera went to its closest zoom (a 10-yard bar) on the frame's corner instead of widening to the two retreat routes.
  5. **After a hand-off the camera stayed one and a half zoom levels wide.** On Cowpens and Guilford Courthouse the hand-off's wait (SR-41) was
     taken for the reader's hand on the map, so Follow kept "the reader's zoom" for the whole battle: the fight at Cowpens was shown at a
     250-yard bar with the symbols on top of each other, where Follow's own frame is a 100-yard bar.
- **Rule:**
  1. **No pulse.** A change of scale is made once and stands. The camera never widens and closes in again (or the reverse) within a short time,
     and it makes no small changes of scale. Checked: two changes of scale in opposite directions must begin at least 12 s apart, and a change
     of less than 0.15 of a zoom level that stands alone fails.
  2. **Open on the whole action.** A battle opens centred on where the fighting will be, wide enough to hold every unit wherever it stands at
     any time in the playback: where it comes from and where it retreats to. (Before this: one zoom level wider than the battle's first view,
     SR-04, or the region, SR-36. A hand-off, SR-41, still opens on the last map's view and then goes to the whole action.)
  3. **Hold, then close in slowly, before the fight.** Once play is pressed the camera holds the opening two to three seconds, then closes in
     slowly, as far as holds everything that happens in the next stretch of play, so it closes in as the forces come together and is in place
     as they form up. It closes in no further than a view that keeps every unit that is moving, arriving or retreating on the screen.
  4. **Then it stands still.** It moves again only when a unit would leave the screen: for a retreat, or for reinforcements coming up. It then
     frames what comes next, by a pan alone where the same scale still holds everything, otherwise wider, in one move.
  5. **Scales, in general** (what the scale bar reads at a 1440 by 900 window, D-58): a naval engagement **2 to 5 km**; a battle on land
     **1 km**; but seeing the units that move or retreat as part of the battle comes before closing in. Where several things happen at once in
     a space the size of Italy, the map stays wide enough to show them all.
  6. **Battles far apart at the same time** (Spain and Italy in the Second Punic War): show both for two to three seconds, then close in on the
     bigger or more important one. This is set in a page's camera plan (two keyframes: both places kept in view, then the battle); which battle
     is the bigger one is Morgan's or the page's review notes' to say.
  7. **A camera plan changes scale only at a keyframe.** Between two keyframes the camera stands still: each keyframe's view is worked out once,
     for its whole stretch. It is the keyframe's ground with the screen's margins round it, which is the view the page showed before whenever
     a force was moving (the bar reads the plan's scale; what stands at the edge of the keyframe's ground is clear of the buttons and boxes),
     widened further only if the stretch's action reaches beyond it (at most one bar step, as before). Going to a keyframe the camera never
     widens on the way to a view no wider than its own.
  8. Morgan may give a map its own zooms; a plan's keyframes or `camera.calm` rows carry them, with the reason in `why`.
- **Scope:** every map, every war. **Built in:** the shared player, so no battle file changes:
  - **the calm camera** (`calmView`, `calmStep`, `envGrid`): every battle with Follow and no camera plan (Gettysburg, Trenton, Manila, Cowpens,
    Guilford Courthouse, the Trebia, Trasimene, Cannae, the Metaurus, Zama, the siege of Carthage). Defaults, which a battle may change in
    `playback.camera.calm`: `open_seconds` 2.5; `hold_seconds` 25 (the stretch of play a view must hold); `ahead_seconds` 5 (how soon a unit
    leaving the screen moves the camera); `band` 0.4 (it closes in only by at least this much of a zoom level); `step` 0.3 (it widens by at
    least this much); `dwell_seconds` 15 (no closing in this soon after widening); `in_seconds` 9, `out_seconds` 4, `pan_seconds` 3 (the
    eases, with a smooth start and stop). It does not close in at the end of a playback (its last 15 per cent, or its last few seconds of play). `on: false` gives a battle the old Follow camera back. `follow.hold_until`, `follow.wait`,
    `follow.side_from`, `follow.exclude`, `follow.min` and `follow.margin` keep their meaning. A link to a moment opens on that moment's view.
  - **the camera plan** (`camSpanView`, `camStep`): rule 7, on every page with a plan (1a, 1e, 1f, Mylae, Ecnomus, the Aegates).
  - Pages with neither Follow nor a plan (the other campaign pages and orientations, First Ypres, Luzon 1899) hold one view after their
    opening ease, as before.
- **Check:** `python3 tests/orientation/pulse_check.py <playback>` (or `--all`, about an hour) plays the page, records the camera five times a
  second and fails on a pulse or a small change of scale; it lists every change of scale, the bar's readings and the share of drawn units on
  the screen. `camera_check.py` (SR-54) still checks a plan's opening, scales and empty phases.
- **Measured, 5 Dec 2026** (1440 by 900, headless Chrome; "changes" are changes of scale of at least 0.05 of a zoom level during play, with reversals inside 12 s in brackets; "before" is `main` at
  pull request 144, where a long glide that pauses counts as more than one change. On the 17 playbacks with a plan or Follow: **170 changes
  and 72 pulses before, 25 changes and one pulse after** (1e, by its plan's own keyframes: see below). The 12 without either were measured after only (their code is unchanged): their one
  change is the opening ease.):

| Playback | Camera | Changes of scale before (pulses) | After (pulses) | Opened at zoom, before | Opens at, after | Scale bar during play, after | Drawn units on screen, after |
|---|---|---|---|---|---|---|---|
| `pw1-sicily` | plan (2 keyframes) | 38 (30) | 1 (0) | 5.8 | 5.4 (100 km) | 100 km > 50 km | 100% |
| `pw1-fleets` | one view (no Follow, no plan) | not measured: unchanged code path | 1 (0) | same | 4.9 (200 km) | 200 km > 100 km | 100% |
| `ecnomus` | plan (2 keyframes) | 2 (0) | 1 (0) | 11.5 | 11.1 (2 km) | 2 km > 5 km | 100% |
| `mylae` | plan (1 keyframes) | 1 (0) | 0 (0) | 11.4 | 11.1 (2 km) | 2 km | 100% |
| `pw1-africa` | plan (4 keyframes) | 26 (12) | 2 (1) | 5.7 | 5.5 (100 km) | 100 km > 50 km > 100 km | 100% |
| `pw1-lilybaeum` | plan (22 keyframes) | 38 (28) | 2 (0) | 8.0 | 7.8 (20 km) | 20 km > 50 km > 20 km | 84% |
| `aegates` | plan (1 keyframes) | 1 (0) | 0 (0) | 10.1 | 9.8 (5 km) | 5 km | 100% |
| `pw2-hannibal-march` | one view (no Follow, no plan) | not measured: unchanged code path | 1 (0) | same | 4.9 (200 km) | 200 km | 97% |
| `trebia` | calm | 6 (0) | 2 (0) | 4.9 | 11.0 (2 km) | 2 km | 100% |
| `trasimene` | plan (5 keyframes: N-8, the march and the battle on one page; C-7's two kept) | not measured | not measured (N-8 ran `camera_check.py`: camera as set) | same | 5.3 (100 km) | 100 km > 50 km > 20 km > 5 km > 2 km | 100% |
| `pw2-spain-217` | plan (3 keyframes, N-9; `camera.fit` off) | not measured | not measured (N-9 ran `camera_check.py`) | same | 5.5 (100 km) | 100 km > 50 km (the Ebro) > 100 km | 100% |
| `pw2-italy-217-216` | plan (8 keyframes, C-8, the two Spain visits moved to `pw2-spain-217` by N-9; `camera.fit` off) | not measured: unchanged code path | not measured | same | 6.7 (50 km) | 50 km > 100 km > 50 km > 20 km | 100% |
| `cannae` | calm | 3 (0) | 0 (0) | 5.8 | 13.2 (500 m) | 500 m | 100% |
| `pw2-the-long-war` | one view (no Follow, no plan) | not measured: unchanged code path | 0 (0) | same | 4.9 (200 km) | 200 km | 100% |
| `pw2-spain-and-italy` | one view (no Follow, no plan) | not measured: unchanged code path | 0 (0) | same | 4.9 (200 km) | 200 km | 100% |
| `metaurus` | calm | 4 (0) | 1 (0) | 4.9 | 11.5 (2 km) | 2 km > 1 km > 500 m | 100% |
| `pw2-africa` | one view (no Follow, no plan) | not measured: unchanged code path | 0 (0) | same | 4.9 (200 km) | 200 km | 100% |
| `zama` | calm | 4 (0) | 0 (0) | 5.5 | 12.7 (1 km) | 1 km | 100% |
| `pw3-war-declared` | one view (no Follow, no plan) | not measured: unchanged code path | 1 (0) | same | 5.8 (100 km) | 100 km > 50 km | 100% |
| `carthage-siege` | calm | 9 (0) | 3 (0) | 5.5 | 10.2 (5 km) | 5 km > 2 km > 1 km > 2 km > 5 km > 2 km > 1 km > 500 m ... | 95% |
| `sc-orientation` | one view (no Follow, no plan) | not measured: unchanged code path | 1 (0) | same | 6.3 (100 km) | 100 km > 50 km | 94% |
| `cowpens` | calm | 10 (1) | 4 (0) | 7.0 | 7.0 (20 miles) | 20 miles > 10 miles > 5 miles > 2 miles > 1 mile > 1000 yards > 500 yards > 250 yards ... | 96% |
| `greene-carolina-campaign` | one view (no Follow, no plan) | not measured: unchanged code path | 1 (0) | same | 10.6 (5 km) | 5 km > 10 km > 20 km > 50 km | 98% |
| `guilford-courthouse` | calm | 9 (0) | 3 (0) | 7.0 | 7.0 (20 miles) | 20 miles > 10 miles > 5 miles > 2 miles > 1 mile > 1000 yards > 500 yards > 250 yards ... | 100% |
| `gettysburg` | calm | 7 (0) | 3 (0) | 11.3 | 12.0 (1 mile) | 1 mile > 1000 yards > 500 yards > 1000 yards | 99% |
| `trenton` | calm | 9 (1) | 3 (0) | 10.7 | 11.7 (1 mile) | 1 mile > 1000 yards > 1 mile > 1000 yards > 500 yards > 250 yards | 77% |
| `manila` | calm | 2 (0) | 0 (0) | 11.1 | 11.7 (1 mile) | 1 mile | 100% |
| `ypres` | one view (no Follow, no plan) | not measured: unchanged code path | 1 (0) | same | 9.4 (5 km) | 5 km > 2 km | 85% |
| `luzon1899` | one view (no Follow, no plan) | not measured: unchanged code path | 1 (0) | same | 5.6 (100 km) | 100 km > 50 km | 100% |

- **Left to Morgan's eye or word:**
  1. **Cowpens and Guilford Courthouse are framed closer than Morgan has seen them since 29 Nov 2026.** With the hand-off's wait no longer
     taken for the reader's zoom, the fight at Cowpens plays at a 100-yard bar (every unit and line apart and readable) where it played at a
     250-yard bar with the symbols on top of each other; Guilford's lines at a 250-yard bar. If he wants them wider: `follow.min` for each
     battle, one row.
  2. **1e still fails the check, by its plan.** It closes in to 50 km for the crossing to Africa and is back at 100 km about 12 s later
     (11.8 s on the last run; the check asks 12). Those are R-9's keyframes (Morgan's A3), not a fit. One keyframe fewer, or a later return
     to 100 km, makes it one change: his to say.
  3. **The Chapter 2 and 3 campaign pages and 1c have no plan**: each holds one view (a 200 km bar for 2a, 2c-2, 2e, 2f and 2h, for three to
     fourteen minutes of play; 100 km then 50 km for 2c-1 and 3a after the opening ease). They do not pulse, and they do not close in on
     anything. Rule 6 (both theatres for two to three seconds, then the bigger battle) needs a plan for each, with Morgan's word on which
     battle: the queued C prompts (`claude/punic-wars-map-review-ch2-prompts.md`) set them.
  4. **Where a battle settles against rule 5's scales:** the Trebia 2 km, Trasimene 1 km, Zama 1 km and the siege 5 km to 200 m are at or wider
     than the general 1 km; Cannae (500 m) and the Metaurus (2 km, then 500 m as the lines form) are closer, because their whole action is
     that small. Mylae 2 km, Ecnomus 2 km then 5 km, the Aegates 5 km are inside 2 to 5 km. A battle's own row can set a floor if he wants one.
  5. **A plan is still for the Punic Wars only** (`camera.allowed`, Morgan, 4 Dec 2026). `camera.calm` rows work for any war. If he gives a
     non-Punic map its own zooms by keyframe, `camera.allowed` goes on that war's preset first: his to say.
  6. **Units under the Key or the date box** (TR-25) count as on the screen here too; not addressed.
  7. **Not looked at on a phone or a tablet.** The camera's rules are the same there; the margins are the narrow-screen ones Follow already used.
- **Supersedes:** SR-04's opening one zoom level wide and its glide, and SR-36's opening over the region, on every battle with Follow (the
  regional map is still under the battle for a reader who zooms out, and the hand-off, SR-41, still opens on the last map's view); SR-54's
  auto-fit "between keyframes it widens slowly" (now: one view for each keyframe's stretch) and its "pans before it closes in" where the
  next view is no closer.
- **Changing the map keeps the view (26 Dec 2026, D-519; Morgan, shown the jump on Gettysburg and Trenton: "Yes make the change"; every war).** Going from a
  terrain map to today's map, the photographs or a period map, or back, used to throw a reader who had zoomed in out to the whole action. Now the view stays,
  as near as the new map's own limits let it; while Follow or a camera plan steers, the camera goes on from where it is. A page left alone still goes to its own
  view of the new map. A map that is not to scale (Wiederhold's sketch, Faden's sheet as printed) still opens on its own whole sheet. Built in: player
  (`keepView`, `setBase`); no setting. Checked by `tests/pages/map_switch.py`, from `standard.py`.

## SR-59 A box sits on the side it is about

- **Decided:** 5 Dec 2026 (Morgan's map review of Chapter 2, ME5: on the Metaurus "Hasdrubal falls" stood over the Romans; C-2 of
  `claude/punic-wars-map-review-ch2-prompts.md`). Shown as a picture of the page now and as proposed; Morgan: **"Yes, Punic Wars"**.
- **Rule:** a box about one side is set on that side's side of the line between the two sides' forces near the place it points at (within
  420 px), and still off the units, their names, the towns and the map's own boxes (SR-55's placer). **Which side:** a force's own boxes
  (retreats, leaves or is destroyed, breaks, joins another, arrives, its callout) are its side's; a phase's box (the phase clock) is the side of
  the rows its event names when they are all one side's, else the event's `box_side` (Events column; a side code); an engagement box at a clash
  is about both sides and is placed as before. Where no force of the other side is near, or none of its own, the box is placed as before.
- **Built in:** player (`bxSideOf`, `bxHalf`, in `lcSvg`); exporter (Events `box_side`); format check (`box_side` a side code); consistency
  check (`c2_rules`: `box_side` only where `boxes.side` is on). Preset `punic-wars`: `boxes.side` on. **Data:** PWE-ME6 (CAR). Other phases whose
  rows are of both sides and whose words are about one (a commander falls, a wing breaks) get `box_side` in their battle's C prompt.

## SR-60 The next page's battle shows as "battle ahead", not its result

- **Decided:** 5 Dec 2026 (Morgan's review of Chapter 2, TT7: "Why is a Carthaginian battle shown already?"; C-2). Shown as a picture;
  Morgan: **"Yes, every war"**.
- **Why:** an orientation that leads into a battle drew that battle's mark at its end in the winner's colour and shape, with the winner in the
  key, before the reader had seen it fought. Counted on 5 Dec 2026: 11 marks, 9 in the Punic course (B1 Mylae in 1a, B2 Ecnomus in 1c, B3 the
  Aegates in 1f, B4-2a the Trebia, B9-2c1 Trasimene, B5-2c2 Cannae, B6-2f the Metaurus, B7-2h Zama, B8-3a the Siege) and 2 in South Carolina
  (SCC39 Cowpens at the end of `sc-orientation`, CGC09 Guilford Court House at the end of `greene-carolina-campaign`). The marks of a battle
  told on the page before (B1-1c, B2-1e, CGC01) keep their result.
- **Rule:** such a mark is drawn as **battle ahead**: grey crossed swords in a dashed ring, the battle's name beside it, no side's colour or
  shape; the key says "Battle ahead: the next page"; it is not counted in the wins by side and year; its box comes at the page's last stop
  (with the forces' boxes there) and, like its pane, says "Battle ahead" and "Next:" with the Next link's title. The result stays on record
  (`won_by`); the next page shows it.
- **Built in:** Clashes column `ahead` (yes); battle file `ahead` on a clash (`docs/battle-file.md`); player (`oWin`, `oMark`, the key, the box
  and the pane; a clash at the page's very end comes on with the last stop, and a page without legs makes that stop for it); consistency
  check (`c2_rules`: warns on a fight at an orientation's end, on a page whose Next is a battle, drawn with its winner). Every war.
- **Found while building:** before this, a clash at the very end of an orientation never showed its box at all (the clock reaches that moment
  only after the last stop, when it is no longer playing). Now a battle ahead's box shows at that stop. Other clashes at a page's very end, if
  any, are unchanged.
- **25 Dec 2026 (Trenton chapter):** the check looks for a page's Next in its chapter's file too (`chapters/<id>.json`), where a chapter page's Next now
  stands. The rule is unchanged.

## SR-61 A march may keep its line until a set point

- **Decided:** 5 Dec 2026 (Morgan's review of Chapter 2, HM5: keep Hannibal's march line on the map from the Ebro until he is in Italy and
  fighting; C-2). The new optional field shown as a picture; Morgan: **"Approve, Punic Wars"**, set on Hannibal in C-4.
- **Rule:** R-2's fade (SR-55, TR-05: a route line fades about 3 s of play after its force stands) stays the default. A track may keep its line:
  the legs that set out at or after `trail_keep_from` and before `trail_keep_until` stand at full strength until `trail_keep_until`, then fade
  as usual. Each is a date, or an event or clash id read as that event's moment on the timeline.
- **Built in:** Tracks columns `trail_keep_from`, `trail_keep_until`; battle file `trail_keep` on a track; player (`trailsSvg`, honoured only
  where `trails.keep_allowed`, on the preset `punic-wars`); format check (until set; from before until); consistency check (`c2_rules`: only
  where allowed; both inside the playback); `check_punic_lifecycle.py` does not count a kept line as one left at full strength.
- **Data:** none yet. **C-4** sets T2a-HA: from PWE-47 (the Ebro crossed, July 218) to PWC-25 (the Ticinus, November 218). Tried on a scratch
  copy for the picture: the line from the Ebro over the Pyrenees, along the coast, up the Rhone and over the Alps to the Po stood until the
  Ticinus and was gone by 20 Dec 218.

## SR-62 A frame changes side only when its row says the body faced about

- **Decided:** 5 Dec 2026 (Morgan's map review of Chapter 2, TB6: "Why do the Carthaginian symbols flip sides in phase 7?"; C-3 of
  `claude/punic-wars-map-review-ch2-prompts.md`). The cause was reported first; Morgan: **"Every war"**.
- **Why:** a unit drawn as a line has its frame on one side of the line, its rear. The player worked the side out afresh in every frame, away
  from the nearest enemy then on the map. So a frame jumped to the other side whenever the enemy moved, broke or left: at the Trebia at 06:00 the
  broken Roman wings leave the map and six Carthaginian frames (both foot wings, Mago, both elephant groups, the right-hand Celts) turned to their
  front. Counted on 5 Dec 2026 with `tests/orientation/side_check.py` (160 moments across each battle): **169 flips in 13 of 15 battles**:
  Gettysburg 35, the Trebia 30, First Ypres 24, Zama 19, Manila 12, Ecnomus 11, the Metaurus 10, Cannae 9, the siege of Carthage 7, Trasimene
  5, Mylae 3, Trenton 2, the Aegates 2; Cowpens and Guilford Courthouse none.
- **Rule:** the side is set once for each row: at the unit's first row drawn as a line, away from the nearest enemy at that row's own time (else
  the battle's rear, else the east, as before); at each later row, the side nearest the rear it had at the row before, so the frame turns with the
  line; where a row turns the line through about a right angle (no side is nearer), the nearest enemy at that row's time decides again. A row
  that says the body faced about (Positions column `faced_about`, step `about`) puts the frame on the other side. Between two rows whose rears
  differ, the frame goes round from one rear to the other as the body moves, never across the line. Never because the enemy moved.
- **Built in:** player (`rowRear`, `rearOn`, in `layout`); exporter (Positions `faced_about`, optional: added to a war's sheet when the first row
  needs it; no row sets it yet); format check (`about` true or absent); preset `all`: `rules.frame_side` "row". **Check:**
  `tests/orientation/side_check.py` (`--all`; `--strict` fails a flip no row explains). After the rule: 0 flips in all 15 battles.

## SR-63 A march passes through its dated rows without stopping

- **Decided:** 5 Dec 2026 (Morgan's review of Chapter 2, TT1 "jerky movements" and TT5 "pauses in June" on `pw2-to-trasimene`; C-3). The cause
  was measured second by second and reported first; Morgan: **"Every war"** (every orientation and campaign page).
- **Why:** under the march at a pace (29 Nov 2026), a force stood at each row of its march and set out again only in time to reach the next at
  25 km a day. Where rows were two to four days apart that was a stop, a slow start and a slow arrival at each: Hannibal stood 1.3 s of play past
  Arretium (14 June 217) and 0.6 s at Cortona (18 June), and his symbol went from full strength moving to 80 per cent standing and back.
- **Rule:** where a force reached a row by a route and goes on by a route, and would stand there less than `orientation.pass_days` (5, the length
  of a move's tail), it passes through without stopping: it sets out again as it arrives, so the march is one move through the row's place on
  the row's day, slower over the next stretch rather than stopping. A row of more than a day, a row tied to a clash, and a longer stand (a rest,
  a winter, a siege: Hannibal's fortnight near Faesulae) keep their stop. No date and no place changes. Counted on 5 Dec 2026 (the page's own count,
  `__wm.orientation.passes()`): **117 rows on 12 pages** pass through: 2a 19, 2c-2 18, 2h 10, 2e 8, 2f 7, 3a 7, 2c-1 5, 1c 3, 1e 3, 1f 3 (1a
  none; 83 in the Punic course), `sc-orientation` 22 and `greene-carolina-campaign` 12.
- **Built in:** player (where each leg of an orientation's force sets out, `_ls`); preset `orientation`: `orientation.pass_days` 5.

## SR-64 The closing stop of a page that leads to a battle

- **Decided:** 5 Dec 2026 (Morgan's review of Chapter 2, TT6: "Symbols disappear at the end and the lines stay"; C-3). Nothing was taken off the
  map: at the end both forces stood at 70 per cent with the dashed frame of a last recorded place, small at an orientation's scale, while the
  lines they had just marched stayed at full strength (a line fades over 3 s of play after its force arrives, and the clock stops at the end).
  Morgan: **"Fade lines, keep forces"** (the Punic Wars).
- **Rule:** from the page's last stop (the first stop on its last day), every route line finishes fading over `orientation.flags.fade_seconds`
  (2 s), and the forces whose last row is one of the battle ahead's rows (SR-60) come up to full strength, with the frame their row's confidence
  gives. Other forces keep SR-55's 70 per cent.
- **Built in:** player (`oCloseF`, in `trailsSvg` and the force's state after its last row); preset `punic-wars`: `lifecycle.close_clear`.

## SR-65 One movement rate on the screen; long quiet stretches crossed faster

- **Decided:** 8 Dec 2026 (N-3 of Morgan's second map review of the Punic Wars). Morgan: **"Long inactivity is accelerated. Unit movement rate
  at a given playback speed is the same across all events."** Measured first (`claude/punic-wars-n3-pace-part-a.md`), then asked which "same"
  he meant: **(a), the same on the screen** (not the same km of ground a second, nor the same days a second), **as an optional setting**.
  Scope: the Punic Wars (preset `punic-wars`), as every new rule unless he says every war.
- **What was wrong (measured at 1440 by 900, `tests/orientation/pace_report.py`):** on the phase-clock battles every move took `rules.blend`
  (25 clock minutes, about 5 s of play) whatever its length, so the fastest body crossed the screen at 12 to 78 px/s (median) and up to 199 px/s; on
  the orientations the 60 px/s of SR-51 was set once at the page's own extent while the camera plan showed other scales, so marches ran 28 to
  72 px/s; and quiet stretches of 8 to 15 s remained on 1a, 1e and 1f, the speed-up reaching 1.2 times instead of 4 (below).
- **Rule:**
  1. While bodies move, the clock runs so the fastest of them crosses **60 px a second on land and 85 at sea** (`pace.move.land_px_second`,
     `ship_px_second`; SR-51's own numbers), at the opening speed, measured at the scale the camera shows: the camera plan's view for the
     stretch (SR-54), else the calm camera's (SR-58), else the page's own view. Never the reader's own zoom, so zooming by hand does not change
     the clock. A narrower window keeps the same share of the screen. The speed the reader picks scales it.
  2. A faster move slows the clock; a slower one is brought up to the rate, the clock running at most **2.5 times** its pace (`pace.move.most`)
     so a short shift still takes a moment to see, gathering speed over half a second, and never while a box, a stop, a hand-off or a summary
     is up (it may only slow then). A row that jumps in one frame is not a march and does not slow the clock.
  3. On a phase clock this replaces the fixed pace of a move; the order and the phase of every move are unchanged. On an orientation the pace on
     the screen (SR-51) is now measured at the camera plan's scale and brings a slow march up as well as capping a fast one.
  4. **Quiet stretches:** an orientation's events no longer count as action (what they put on the map is marked on its own: a clash, a force
     on the move, a stop); a march's tail (its line fading, no force moving) is quiet, not busy; and the speed-up keeps its speed when the map
     steps the clock twice in a frame (the fault that held it at 1.2 times) or after a slow frame. In a battle an event keeps half a second
     of play either side (its box holds the clock while it is read), not 1 s before and 2 s after, and with a camera plan the Follow camera's
     hold (`follow.hold_until`, which moves nothing there) is not marked: phase 1 of Cannae stood 7 s with nothing moving, now 5 s.
     `pace.quiet` itself is unchanged (4 times, 1 s ramps, 6 s threshold: C-3, "Punic Wars only").
  5. No date, no place, no order of moves and no box changes: only how long the clock takes to pass them.
- **Measured after:** see `claude/punic-wars-n3-pace-outcome.md` (the before and after table).
- **D-103 (9 Dec 2026).** Morgan: **"Empty years should take 4 seconds."** Preset `punic-wars`: `pace.quiet.most_seconds` 4. An empty gap
  (a quiet stretch and the run-in and run-out of the marks on either side) that would take longer at `factor` gets a factor of its own, and
  each mark keeps at most half a second of play empty on either side of its moment. Asked how to close the last second, Morgan chose
  **"Shorter ramps"**: `pace.quiet.ramp_seconds` 0.5 for the Punic Wars (`all` keeps 1 s). Measured at 1440 by 900: 1f's 247 to 244 BCE from
  8.2 to about 5.4 s, its 244 to 242 BCE from 6.2 to 4.8 s, 1a's Jan 261 to Mar 260 BCE from 6.3 to 5.3 s. The slow-down into the next event
  takes about a second, more than the rule allows for, so the gaps land a second over 4 s (`claude/punic-wars-d103-outcome.md`).
- **Not changed (other wars):** the speed-up fault of point 4 is in SR-54's speed-up on every page; fixed here only where `pace.move` is set.
  Register D-102 asks Morgan whether to fix it for every war.
- **Built in:** player (`PM`, `pmView`, `pmMpp`, `pmUp`, `pmGrid`, `pmNeed`, `pmBattle`; `oPace`; `quietMark`, `quietMul`); preset `punic-wars`
  (`pace.move.*`, `pipeline/n3_pace_move_2026_12_08.py`); check (`camera_rules`: values above 0, `most` at least 1); measure
  (`tests/orientation/pace_report.py`, which counts time as the page counts it: its clock moves at most 0.1 s a frame).

## SR-66 Info boxes: up for what they tell and long enough to read; clear of each other and of what they point at

- **Decided:** 9 Dec 2026 (N-2 of Morgan's second map review of the Punic Wars). His rules: **"A box shows from the beginning to the end of its
  event or movement. Boxes never overlap each other so that text is blocked. A box never covers a unit symbol, a movement line or an objective.
  A box sits on the side of the unit or movement it describes. When there is no naval engagement, put the box over water where nothing is
  happening on that water. Any long movement, in distance or in time, gets a box. A box stays up long enough to read."** Measured first
  (`tests/orientation/box_check.py`; `claude/punic-wars-map-review-n2-outcome.md`), then his answers (Step 0): **"3 words/s, 4 s floor"**,
  **"Side by side; queue if no room"**, **"Slow the clock"**, **"Over 1 phase or 100 km"**. Scope: the Punic Wars (preset `punic-wars`), as
  every new rule unless he says every war.
- **What was wrong (measured on `main` at 1440 by 900):** every box was up a fixed 3 or 4 s of the wall clock (`boxes.<kind>.seconds`), whatever
  its words (most hold 15 to 50) and whatever it told, so almost every box came down before it could be read, and a phase's box came down as its
  moves began (Mylae's "ravens", N-10); the boxes that explain (`#lcbox`) and a stop's bubbles (`#obub`) were placed by two placers that did not
  see each other, so they overlapped; the placer kept off symbols and names but not off movement lines, objectives or other boxes (a soft cost);
  and 84 moves over 100 km on the orientations had no words of their own, so no box.
- **Rule:**
  1. **Life.** A box comes up when what it tells begins and stays until it is over: a phase's event in a battle, to the next event in the phase
     or the phase's end; a move's callout, from the moment the force sets out to its arrival; a retreat, the same; a clash on an orientation, an
     arrival, a merge or an exit, at its moment (an orientation event's dates are the sources' precision, often the whole year, not how long it
     lasted). It also stays until it has been read: its words at `boxes.read.words_second` (3), never under `floor_seconds` (4). Then it fades.
  2. **The clock waits for the reader.** While a box is up and not yet read, the clock runs no faster than lets what it tells end as the reader
     finishes ("Slow the clock"); a moment with no span holds the clock until it is read (the old engagement hold, now as long as the words need).
     This replaces `boxes.<kind>.seconds` and `.hold` on these pages (the settings stay for other wars). A stop's bubbles hold the stop until
     all of them can be read.
  3. **Room.** A box goes where it covers, in this order of cost: another box (never, unless nothing on the screen is free), the map's own
     buttons and panels, a unit's symbol, an objective (a clash's mark; a camp or field by name; a town's mark), the side it is not about (SR-59), a
     movement line (routes taken, arrows ahead, a battle's formation lines), names (a town's name above a unit's); then, unless a fleet is fighting, over the drawn sea
     (`-sea` layers, nine points); then as near its subject as it can (a leader line runs to it). It looks round its subject and over the whole
     map. Both placers (the boxes and a stop's bubbles) use these rules and see each other.
  4. **Two at once.** A box with no free room beside a box already up waits: the clock holds at its start, so it never comes up after its event
     began; a box that has been read gives way to one waiting ("Side by side; queue if no room"). After `boxes.read.wait_seconds` (20) a waiting
     box comes up where it can.
  5. **A box that moves with its subject** (a march's callout) is looked at again every 0.35 s; if it has come to lie over a unit, an objective,
     a line, a button or a box, it glides (0.5 s) to a better place, at most once every 0.9 s.
  6. **Long moves.** A move over `boxes.long.km` (100) on the ground on an orientation, or longer than `boxes.long.phases` (1) in a battle, shows
     its callout as a box from setting out to arriving; the leg's-end bubble does not repeat it. The 84 long moves with no callout were given one
     that restates the row's own activity and place, no claim added (`pipeline/n2_boxes_2026_12_09.py`; each row's `reviewer_notes` says so).
     No battle move spans more than one phase.
- **Measured after:** `claude/punic-wars-map-review-n2-outcome.md` (the before and after table). Pages play longer: the boxes are read.
- **Not changed:** what a box says (but the 84 new callouts); its side rule (SR-59); the marks (`playback.marks`); other wars' boxes.
- **Built in:** player (`BXR`, `BXL`, `bxSpan`, `bxNeed`, `bxCap` in the clock's rate, `bxTick`, `bxEnv`, `bxScore`, `bxPlace`, `bxLong`,
  `lcSvg`, `oBubbles`; test API `boxInfo`, `boxMoments`, `moves`, `objectives`); preset `punic-wars` (`boxes.read.*`, `boxes.long.*`); mylae's
  stop-gap rows of N-10 (`boxes.engagement.seconds` 11, `.hold` false) removed; check (`camera_rules`: values above 0); measure
  (`tests/orientation/box_check.py`).

## SR-67 Lines grow and go: an arrow ahead is drawn into place; a route line is gone once its force has finished

- **Decided:** 9 Dec 2026 (N-4 of Morgan's second map review of the Punic Wars). Morgan: on `pw1-lilybaeum` **"the dashed arrow at the start
  should be drawn into position (grow from its tail to its head), not appear whole"**; at the Trebia, phase 6, **"draw the retreating Roman
  arrow smoothly, then make it vanish completely once the units have fully retreated"**; in general, **every movement or retreat line grows into
  place as its unit moves, and is removed when the unit has finished (unless the page keeps it on purpose)**. Measured first
  (`claude/punic-wars-n4-lines-part-a.md`), then asked. His answers: **"Keep it"** (Hannibal's march, SR-61), **"Fade over 1.5 s"**,
  **"Over the wait"**, and, for the Trebia, **"Yes, mark as retreat"**. Scope: the Punic Wars (preset `punic-wars`), as every new rule unless
  he says every war.
- **What was wrong:** an arrow ahead (SR-06) was put down whole, dashed, `arrows.lead` before its force was due to go (151 on 17 Punic pages,
  among them Lilybaeum's opening and the Trebia horse's ride to Placentia, put down at 05:15 in phase 6). A route line already grew with its
  force; but on a battle it stood `trails.fade_after` (20 clock minutes) after its force stopped and faded over `fade_over` (20 more), into the
  next phase (28 lines), and a line of the last phase never went: the clock stops at the page's end with it at 25 per cent (Mylae, the Aegates,
  the Trebia). On an orientation a line already went about 3 s of play after its force stood (R-2).
- **Rule:**
  1. **An arrow ahead grows** from its force to its head (`arrows.grow` "wait"): over the time it is shown before the force sets off (from
     `arrows.lead` before its row ends; on an orientation to the march's setting out), whole as the force goes. Its reach (SR-07) and its dashes
     are as before; once the force moves it is solid and shrinks ahead of it, as before. (`"speed"`, not chosen: its head runs out at the pace
     the force will march.) A growing arrow is drawn from 24 px if it will be long enough to draw (46 px).
  2. **A route line is gone once its force has finished** (`trails.gone_seconds` 1.5): when the force reaches the end of the line, or of the lines
     it goes straight on along, the line fades over 1.5 s of play and is gone, on a battle and on an orientation (there it replaces
     `arrive_fade_seconds`). It is counted on the clock at the opening pace and on the wall clock while the page plays, whichever is first, so a
     line does not stand while a box holds the clock (SR-66) or after the page's last moment. It still grows as its force moves (unchanged).
  3. **A line kept on purpose stays** (SR-61: Hannibal's march, T2a-HA, to 25 Nov 218 BCE), then goes as in 2.
  4. **The Trebia:** the Roman horse's ride to Placentia (RPW-TR4, RPW-TR5) is a retreat, as the ten thousand's (RPW-TR1): dashed, with an
     arrowhead, drawn in behind the force, and no arrow ahead (in a battle a retreat has none, R-6); each wing's box is its track's end text.
- **Measured after** (`claude/punic-wars-map-review-n4-outcome.md`): arrows put down whole 151 to 0; route lines up 20 clock minutes after their
  force finished 28 to 0; lines left at the page's end 5 to 0. Nothing removed is the only mark of where a force went: the force stands at the
  line's end.
- **Not changed:** no position, waypoint, date, rating or box text (but the Trebia's two routes marked as retreats); the arrows' reach and the
  phase clock's moves; other wars' lines.
- **Built in:** player (`ARW_GROW` in `arrowsSvg`; `GS` in `trailsSvg`; test API `arrows`, and `f` and `ret` in `trails`); preset `punic-wars`
  (`arrows.grow`, `trails.gone_seconds`; `pipeline/n4_lines_2026_12_09.py`); workbook (Routes `retreat` on RPW-TR4, RPW-TR5); check
  (`tools/consistency_check.py`: `arrows.grow` is "wait" or "speed", `trails.gone_seconds` above 0).

## SR-68 Info boxes: a reader's switch, Full / Headlines / Off

- **Decided:** 9 Dec 2026 (N-2b of Morgan's second map review of the Punic Wars; D-107). Since N-2 (SR-66) every box stays up until it has been
  read and the clock waits for it, so the twenty Punic pages play 44 per cent longer (3,468 s to 5,007 s). Morgan: **"let the reader choose"**.
  His answers (Step 0): the switch on **every war's pages** (the preset `all`); the choice **carried to the next page** by the Next and Back
  links; the default **Full on a desktop, Headlines on a phone**; the label **"Info boxes: Full / Headlines / Off"**.
- **Rule:**
  1. **Where it shows.** In Battle options, on a page that sets `playback.boxes.switch` (the preset `all`) and has boxes to switch: a lifecycle
     (the Punic Wars; any page that sets `lifecycle.on`) or an orientation's stops. A page with neither has no switch and is unchanged.
  2. **Full** is the page as SR-66 built it (on a page without SR-66's `boxes.read`, its boxes as before). **Headlines** shows each box in its
     short form, the words a phone has always shown (the date, who, and the result or what happens), and a box is read in the floor alone
     (`boxes.read.floor_seconds`, 4 s): a moment holds the clock about 4 s, as before N-2. A box with a span still stays up for its span;
     placement, queueing and gliding are unchanged. **Off** shows no box and no stop bubble, and the clock never waits for one (no limit from a
     box; no engagement hold; a stop is not lengthened for its bubbles). The text pane is unchanged, so every event is still told there. The
     daggers (`playback.marks`) and the clash marks and their reveal stay. A force that leaves the map fades out on its pre-N-2 timing
     (`boxes.<kind>.seconds`), not waiting for a box.
  3. **Taking effect.** Read once at load from the page's link (`boxes=full|short|off`), else the default. A change while the page plays takes
     effect at once: boxes up are drawn again in the new form or fade out; a box waiting for room is let go; a stop's extra time for its bubbles is
     given back; from Off, what is over stays over and an event still going comes up. No browser storage.
  4. **The link.** The page's link (`linkHash`, "Copy a link to this view") carries `boxes=` when the choice is not the default, and so do the
     Next and Back links (and a campaign's links), so the choice goes with the reader down the chain. A phone's default is Headlines (under 560 px
     wide at load), so a link that carries nothing opens on Headlines on a phone and Full on a desktop.
  5. **South Carolina's orientation** (the only page with a "calm" box, `reveal.empty_text`, 1777 to 1778) has the switch for its older boxes
     too (no `boxes.read` there: Full and Headlines keep their old timings; Off draws none). In Off the calm box is not drawn and the map's
     own gap note for each of those years (`orientation.gaps`) is shown in its place, as it is outside the reveal.
- **Measured:** `claude/punic-wars-map-review-n2b-outcome.md` (seconds each page plays in each mode).
- **Not changed:** what a box says, where it goes, SR-66's reading rate in Full, the pane, other settings; every non-Punic page's play.
- **Built in:** player (`BXSW`, `BXM`, `bxN`, `bxOff`, `bxShortOf`, `bxNeedOf`, `setBoxes`, and the guards in `bxCap`, `bxTick`, `lcCross`, `lcAdjust`,
  `lcSvg`, `oBubbles`, `oCalm`, `oNote`, `quietBlocked`, `linkHash`, `openLink`; test API `setBoxes`, `boxMode`); preset `all` (`boxes.switch`;
  `pipeline/n2b_box_switch_2026_12_09.py`); measure (`tests/orientation/box_check.py --boxes`); check (`check_punic_lifecycle.py --boxes`).

## Answers from Morgan (30 Nov 2026): the Punic Wars, Session 1

`claude/punic-wars-session1-design.md` in the Project holds the full table. In short: the Next chain of sixteen sections in three chapters
(Trasimene a clash on 2c); dates as SR-44; the phase clock (SR-45); Rome red square, Carthage **purple circle**, a third side black triangle,
allies labelled by people; plain pennants at the closing stop; every clash of the starting tables and the Spain leg on the map, small sea fights
as clashes with a ship mark; disputed ground as SR-48; names as SR-47; the pace as SR-51; boundaries as SR-49; chapters as SR-50; the window
7.5° W to 23.5° E, 33° N to 46.5° N; all nine new requirements P1; the design approved ("Approve, build on Opus").
- **The four battle choices, now every new battle** (asked again as the Cowpens note said; Morgan ticked all four and "every new battle"):
  positions low and `inferred` unless a cited source places the unit; broken units off the map; a column is one symbol until it deploys; other maps
  in the i button.
- **Settled the same afternoon:** the phase clock, Punic Wars only; disputed readings, no lines, a dagger for each other option and a table in the
  pane; the pixel pace for every orientation ("make them match").

## Changes of 30 Nov 2026 to earlier rules

Morgan, 30 Nov 2026, on the South Carolina orientation: "Units in May, June and July 1780 are flashing on screen too quickly. Units flashing
on screen too quicky in November and December of 1780. Moultaire, Prevost and Lincoln units are still moving to quick and jerky in 1779. Make
unit movements slower and less jerky on the screen. Clinton is also moving too fast." This was the third round on the same faults (two fixes
on 29 Nov), so by the model rule the work moved up a tier (Fable), and it began by measuring: `tests/orientation/pace_check.py` plays the map
in a browser and times what is drawn.

- **What the measuring found (before).** A day's march was drawn in about 0.4 s: the place a force stands for crossed a desktop screen at up
  to 240 px a second (Moultrie), 200 (Prevost), 310 (Lincoln), 620 (Tarleton to the Waxhaws) and 850 (Clinton's fleet); a comfortable glide is
  about 60. The pairs standing at one fight for a day (Monck's Corner, Lenud's Ferry, Alexander's Old Field, Huck's Defeat, Fish Dam Ford,
  Blackstock's, Rugeley's, Halfway Swamp) were on the map 2.1 to 2.8 s and at full strength 0.3 to 0.7 s: the months Morgan named. A symbol set
  out on a ring (SR-39) jumped up to 70 px in a third of a second when another force came near, and a column swerved out and back at every
  town on its road. Moultrie drifted from Black Swamp towards Coosawhatchie through the week of 23 to 30 Apr 1779 while his row said he
  stood at Black Swamp, and Morgan from Grindal Shoals towards Burr's Mill for three weeks: where two rows met on the same day, the smooth
  curve of 29 Nov spread the march over the whole stay.
- **SR-32, the pace on the screen.** While forces move, the clock slows so the fastest of them crosses no more than a set distance of ground
  in a second of play (`orientation.march_km_second`; `voyage_km_second` at sea), taking `march_ramp_seconds` to gather speed and to slow. A
  force on record only for a stand of under 3 days is on the map, placed, for at least `stand_seconds`. A force comes on over 0.8 s whatever
  the clock is doing (`force_fade_seconds`). No date or place changes: only how long the clock takes to pass them. `move_day_seconds` still
  sets the days when nothing moves.
  **The values:** 35 km a second on land (62 px a second on a desktop at South Carolina's state view), 50 by sea, 0.6 s to gather speed, 3 s
  for a stand. **Scope: every orientation** (Morgan, 30 Nov 2026, asked whether the campaign and every later orientation should take it:
  "Yes. make the same pace"). In the preset `orientation` (`pipeline/orientation_pace_2026_11_30.py`); a campaign's legs keep to it as well as
  the days a force is on the move. South Carolina keeps only its own 0.375 s a day for the days when nothing moves.
- **After (measured the same way).** Fastest on land 63 to 68 px a second, Clinton by sea 98; every standing pair on the map 5.0 to 5.3 s and
  at full strength 2.6 to 3.0 s. April 1779 to the end plays in 370 s where it took 252 s.
  The campaign (1c): Greene's fastest 459 px a second before, 91 after (its view is closer: the pace is 81 px there); Cornwallis 332 and 86;
  Williams's light corps 303 and 64. It plays in 107 s where it took 65 s.
- **SR-32, rows that meet on one day (every orientation).** Where a force's next row begins the day its last one ends, the march takes the
  last day of the first row's time, and the force stands where its row says until then; a row that begins the day the force reached the row
  before is reached later that day. Changes on the map, all inside a day or so of such rows: South Carolina's Moultrie (23 to 30 Apr 1779),
  Prevost (3 May 1779), Tarleton (28 to 29 May and 17 Aug 1780) and Morgan (25 Dec 1780 to 14 Jan 1781); the campaign's Cornwallis (17 to 19
  Jan 1781, at most 7.5 km). Every row is still drawn at its own place on its own dates.
- **SR-39, the ring.** A force keeps its place on the ring while it can, and the ring stands round the forces at rest, so one marching up
  does not shift them. A force on the march passes towns and clashes without stepping aside; within 40 px of where it will halt it makes for
  its place there. A force whose symbol would lie on one already set out joins that ring. The slide to and from a place on the ring is a
  damped spring held to 50 px a second (25 while the force itself is marching). Every orientation and hand-off.
- **Enforced by:** `python3 tests/orientation/pace_check.py` (fails if a force is at full strength for under 2 s or crosses the screen more
  than a fifth faster than its playback's pace). It takes about 6 minutes for South Carolina, so it is not part of `consistency_check.py`.
- **Not done:** a force's name still changes sides now and then where the map is crowded (Sumter in August 1780, 7 times in 53 s; Greene
  on the campaign, 10 times in 107 s).

## Orientations: which rules reach them (carry-forward check of 25 Nov 2026)

Checked at the start of Session 1 of `claude/sc-orientation-prompt.md`, and shown to Morgan before his answers.

- **Apply as written:** SR-01 (dates written "21 Apr 1775"), SR-02, SR-03 and SR-26, SR-04, SR-09, SR-12 to SR-14 (for the reconstructed
  base map of Session 4), SR-15, SR-19 to SR-25.
- **Session 4 (25 Nov 2026, branch `sc-orientation-base-map`):** the reconstructed base map is built as a pilot: it is the main map on the menu and the
  page opens on it (SR-02, SR-15), with terrain from today's elevation labelled as today's ground (SR-14), no banner (SR-13), credits in the i
  button (SR-09) and Mouzon's own map, fitted, in the map details. SR-12 (detail at every zoom) is not yet met: only the main lines are traced.
- **Carried over in a new form:** SR-05 day pauses became SR-30 (one stop at the end); SR-11 (70% strength) became SR-28's full strength for
  past clashes, at Morgan's choice; SR-17 (events tied to units) became events tied to their clash or place (BP-35); SR-08 ships became the
  ship mark of SR-28.
- **Not applicable (no units):** SR-06, SR-07, SR-10, SR-16, SR-18, SR-27, F-8.
- **Still open from before, not touched:** the main maps of Trenton, First Ypres and Luzon, and the satellite view (both "decide later").

## Project-wide rules (no per-battle status)

- Wording: "battlefield study guide" or "military history map study guide"; audience "service members" (not "tour guide" or "military officers"). Memory, 13 to 15 Nov 2026.
- Licence: all rights reserved, copyright holder Starfishient LLC; public to read, not to reuse. Memory, 17 Nov 2026.
- Work on a branch, open a pull request, don't merge. Ask Morgan before stacking on an unmerged branch. Prompt of 24 Nov.
- Model rule: Sonnet default; Opus or Fable before changing the format, the workbook schema or shared playback rules, or setting a position from conflicting sources; after two failed fixes, move up a tier. Project instructions.
- Morgan's folder on the Mac is `Documents/Starfishient/WarMapper`; the battle data is in the repo under `data/WarMapper battle data/csv/` (CSV files, the master copy since 10 Dec 2026, SR-23); a workbook to read is made by `tools/make_workbook.py` and put in that folder on request.

## Answers from Morgan (27 Nov 2026): the South Carolina storyline

Session 1 of `claude/sc-storyline-prompt.md` (branch `sc-storyline-design`). Four batches, the prototype of the regional map, then the design
(`claude/sc-storyline-session1-design.md` in the Project), approved: "Approve, build it".

- The storyline: four sections (1a the orientation to 17 Jan 1781, 1b Cowpens, 1c Greene and Cornwallis to Guilford, 1d Guilford
  Courthouse); the transitions are the bridge, Next and the next page's opening. Scope: this chapter.
- 1a's movements: M1, M2, M4, M5, M6 and M8 moving; M3 Waxhaws with a route if the sources give one; M7 as standing pairs. Scope: this chapter.
- Pacing: a day at a time inside a movement, 0.3 s a day. When it ends: the symbol leaves, the route fades, the clash stays. The symbol:
  the unit frame with an army or detachment mark. The Overmountain Men: "Dragoons", the infantry cross with a horseshoe inside (replaced: militia 28 Nov 2026, no horseshoe 24 Dec 2026, SR-73). Routes:
  along Mouzon's road where named. Overlaps: all at full strength. Entering: from the edge, with where they came from. Scope: every
  orientation ("Every orientation", asked for these together) (SR-32).
- 1c: Greene's army (Morgan's detachment until 30 Jan) and Cornwallis's army; Williams's light corps a second symbol, 8 to 14 Feb; the six
  legs; Cowpens and Guilford as markers on 1c; control places Cheraw, Salisbury, Hillsborough, Charlotte and Halifax. Scope: 1c.
- Next: on the map and in the pane; Guilford's returns to the course page. Scope: every chapter (SR-35).
- The zoom-out: option B, the regional map under the battles; the window 84.9° W to 75.5° W, 30.9° N to 37.6° N (SR-36).
- Flags at the end: every orientation, at its closing stop (the open question of 26 Nov, closed).
- Guilford Courthouse: all three choices confirmed (every position low; the retreating Continentals one symbol; the empty margin south of
  New Garden). The four Cowpens choices "ask again": far places at the edge (now SR-32's edge), other maps in the i button (apply), broken units
  off the map (not applicable), a column as one symbol (now one symbol per side).
- Priority of the five new requirements (movement symbols, the connection rule, legs, the storyline gate, the regional base): all P1.
- Not asked, stated in the design: SR-05's day pauses do not reach orientations (the legs stop by themselves; SR-30).

## Session 2 of the SC storyline (27 Nov 2026): the regional base map, for Morgan to look at

Branch `sc-storyline-regional-base`. No new rule and no answer yet; what was built, and what is asked.

- `sc-1775` now holds North Carolina: 23 new features (ids NC75-), the rivers Catawba, Broad, Yadkin to the Pee Dee, Haw, Reedy Fork,
  Troublesome Creek, Deep, Cape Fear, Dan and Roanoke; the coast to 77° W; the Virginia line; ten roads of the 1781 campaign's ground. Sheet
  83.45° W to 77° W, 31.95° N to 36.75° N. Every feature `traced`, `low` or `medium`, with its basis; nothing `high`.
- South Carolina did not move: the fit is extended with every reviewed South Carolina vertex held where it was (largest move 20 m).
- Mouzon's neatline (36° 37′) is about 10 km south of the lower Dan ferries; he draws the Dan and Roanoke on into the margin, which is traced.
- Morgan's answers (27 Nov 2026, evening), scope this chapter's regional map:
  - **The Catawba fold: "fix it".** Done: the 26 Nov fit had matched Mouzon's Catawba below the 1772 line to the river above today's state
    line. Refitted with a control where today's state line reaches the Catawba. The Catawba and the road from the Catawba Nation to Charlotte
    move up to 18.6 km, the Cherokee path's east end 11 km, the 1772 and 1764 lines up to 12 km, and the Broad above the Pacolet 6.8 km.
    Everywhere else South Carolina moves at most 20 m.
  - **A Virginia map above Mouzon's edge: "add it".** Done from Fry and Jefferson (S152, drawn 1751; LoC printing of 1755): the Staunton,
    Banister, Meherrin, Nottoway and Appomattox and the Great Wagon Road, 36.75° N to 37.6° N, fitted on Richmond, Petersburg, City Point,
    two ties to Mouzon and the rivers matched to today's. Fry and Jefferson draw almost no roads in the southside, and nothing at the Dan
    ferries of 1781.
  - **PRD and tracker: "add them".**

## Answers from Morgan (26 Nov 2026): Guilford Courthouse

Session 4 of `claude/hist-340-build-prompt.md` (branch `guilford-courthouse`). Asked before building, as the carry-forward check requires.

- Main map: the reconstructed 1781 map, as at Cowpens (SR-02, SR-15). Scope: Guilford Courthouse; the rule itself is every battle's.
- Where it starts: with the morning fights near New Garden (Lee against Tarleton), not at the cannonade. Scope: Guilford Courthouse only.
- The four choices made for Cowpens were each asked again, and all four apply: places far off the map are shown at its edge with an arrow and a
  distance; the other maps are offered in the map details (the i button), not on the menu; units that break are taken off the map; a column
  on the march is one symbol until it deploys. Scope: Cowpens and Guilford Courthouse. Ask again for the next battle.
- The chapter: Cowpens leads on to Guilford Courthouse for now (`Next links` row N02). Morgan also asked for a map of Greene's and the British
  movements between the two battles: that is the campaign playback, to be built in Session 5 "as planned", when N02 is replaced by two rows.
- The "pilot report" on Cowpens could not be found (repo, Project, Morgan's folder). Morgan approved a list of its improvements rebuilt from the
  Cowpens follow-up work, to be used for every battle built for HIST 340 from now on:
  1. read the National Park Service's troop movement study first, and take positions from its plans where it has them;
  2. rate cautiously, and audit the ratings and the page citations before the pull request, not after;
  3. check where each source prints its page numbers (a scan that prints them at the foot shifts every citation by one);
  4. build the reconstructed map, the other maps, the opening hold and the column settings in the same session as the positions.
- Sources: Morgan downloaded the copies himself (`Historical Info/History 340/Guilford Courthouse`); Babits and Howard (2009) and Baker
  (1981) could not be had and were not read.

Decisions the session made, confirmed by Morgan on 27 Nov 2026 (Session 1 of `claude/sc-storyline-prompt.md`):
- Every Guilford position is rated low (the plans are good to about 75 m on today's ground, and none of the accounts fixes a place closer).
- The retreating Continentals are shown as one symbol on the Reedy Fork road ("a column on the march is one symbol", carried to the retreat).
- The reconstructed sheet has an empty margin south of New Garden, so its title does not lie on the morning fights.

Notes for whoever builds the next battle:
- Ids are shared by all the war workbooks: a new battle's phase, event and route ids must not repeat another war's (Gettysburg already uses
  `PH-G`, `GE` and `RG`; Guilford Courthouse uses `PH-GC`, `GCE` and `RGC`). The exporter stops and says so.
- `python3 pipeline/checks/quote_check.py` checks every quotation in a battle's script against the texts read, with its page (item 2 above).

## Answers from Morgan (25 Nov 2026): the South Carolina orientation

Two batches and a design approval, Session 1 of `claude/sc-orientation-prompt.md`.

- Where it ends: at Cowpens, 17 Jan 1781, with control as it stood that day. Rows T40 to T50 go into the data as a later second stage.
- Black is labelled "Cherokee"; Cherokee towns are a control state of their own until May 1777.
- Disputed results: settled by the sources (SR-19), grey only where indecisive; a capture with no fight is a flag.
- Loyalist wins count as British. The 1777 and 1778 gap is flagged, not filled from the SC Archives list.
- Past clashes stay at full strength. Pause only at the end (replaces "a pause at each year"); busy months slower.
- Ships: a small ship mark at Sullivan's Island and Charleston.
- The design approved ("Approve, build it"). Scope of all of the above: every orientation.
- Correction, the same afternoon: South Carolina plays 1775 to 1777 event by event (half a second each), stops at the end of 1777 with a recap of those years and who held what, then runs month by month. Scope: South Carolina only.

## Answers from Morgan (26 Nov 2026): corrections to the South Carolina map

After his first look at the live orientation.
1. Towns show from the beginning (SR-29).
2. Asked what the black solid and dashed lines are: the solid lines are the main roads of 1775 traced from Mouzon; the dash-dot lines are
   the boundaries (the Cherokee line of 1766-67, gone after the cession of May 1777, and the lines with North Carolina of 1764 and 1772).
3. and 4. 1775 to 1779: each year's events at once, growing into a large circle, a 3-second stop with dated bubbles, then shrinking (SR-30).
5. The key loses the ship and the dagger; the dagger is explained in the side pane (SR-28).
6. The 1780 symbols "pulse": the month's clashes swelled and shrank each month, and on the reconstructed map their rings were drawn as dark
   discs (SR-28). Fixed.
Scope: the year reveal is South Carolina's own setting. Towns from the start, the shorter key and the steady month-by-month symbols apply to
every orientation (Morgan's answer the same morning: "yes" to all future orientations).

Later the same morning (26 Nov 2026):
- 1777 and 1778 crossed steadily in 2 seconds; no Continue stop at the end of 1779; 1779 revealed like the years before; 1780 month by month (SR-30).
- The key loses "Ring: this month" and "Town, no side on record yet" (SR-28; all orientations, as his earlier answer).
- Asked whether clicking a battle showing nothing in the pane was by design: no, a bug. On the reconstructed map the click was taken over
  by the traced river or road under the symbol, and where a battle sat on a town the town won. Fixed for every orientation: a battle is
  picked first, then a place, and a traced line only when neither is under the click.

Afternoon (26 Nov 2026): the 1775 base map re-traced and refitted (Morgan: "yes do that job"; run on Opus, project rule 2).
- Asked why some roads took odd angles (above the Catawba Nation): the tracing was right; Session 4's fit of Mouzon's map folded the ground
  over on itself there (303 points along the traced lines, 26 on roads). The refit (`pipeline/georef/sc_mouzon_refit_2026_11_26.py`) drops
  the pairs on 20th-century reservoirs and on the Pee Dee, Little Pee Dee, Waccamaw and Black, stiffens the fit, and adds seven towns as
  controls and two ties across the eastern gap of the scan. No road turns back on itself now.
- The trade: every control is held within 0.5 km (Georgetown and Winyah Bay a few km), but left out in turn a control is found again a
  median 5 km off (Session 4: 1.1 km, folds and all). Roads are now given as good to about 1 km at the towns and 3-5 km between them
  (`precision_m` 4000, confidence low); the Pee Dee, Little Pee Dee and Waccamaw drop to low.
- All 13 roads snapped to Mouzon's double lines from end to end (two had followed a river or a creek); road ends joined to the town or road
  they meet; each river one line across the scan's mounted sections (Lynches Creek was in three pieces).
- Still open: the Congarees. Mouzon's "Old Fort" lies north-west of the Broad and Saluda's meeting as traced, Fort Granby south of it on the
  ground; the meeting or the fort is misread, so the Congarees is not a control and the roads there end some 9 km from the workbook's Granby.

Midday (26 Nov 2026), after pull request 84 was merged: "At end of 1780. Fade out all the actions to the default fade %. Show which towns
are controlled by British with a small Union Jack wavy flag, or the Americans with the original American wavy flag."
- Built as `playback.orientation.flags` (South Carolina's own row, from 1780-12-31). At the end of 1780, after December's bubbles, the map
  stops: the clashes so far fade to the standard 70% (SR-11's `event_dim`), and each place held by one side takes its flag. The British flag
  is the Union flag as it was in 1780 (no St Patrick's cross until 1801); the American is the Stars and Stripes of 14 June 1777, 13 stars in a
  ring. Contested places keep the grey diamond. Forts and posts take flags too, like the towns. Clashes of January 1781 come on at full strength.
- Later the same day: "Fade the action symbol more. Make the flags 10% bigger." The clashes now fade to 40% (`dim` 0.4, South Carolina's
  own value, not the battles' 70%) and the flags are drawn 10% larger (`scale` 1.1).
- Scope: South Carolina only for now (Morgan: "for now do this just for South Carolina but keep it as an open question").
- **Open question:** should every orientation fade its clashes and fly flags at the end of its last full year? **Answered 27 Nov 2026:
  every orientation, at its closing stop** (South Carolina keeps its stop at the end of 1780). Built in the preset `orientation` (clashes to
  40%, flags 10% larger); a playback names its sides' flags.

## Answers from Morgan (24 Nov 2026)

Batch 1 (four questions) and a follow-up (three questions), both answered the same evening.

**Cowpens-only fixes: make them the same everywhere?**
- Symbols at 70% strength: yes, every battle (SR-11).
- Slow hold, then ease in: yes, every battle (SR-04).
- Routes-taken lines on Gettysburg, First Ypres and Luzon: yes (SR-16).
- Arrows run just ahead of the unit: not ticked; Morgan wrote "Arrows will run ahead depending on the time scale being used" (SR-07).

**Maps and menus**
- One main map on the Type of map menu for every battle: yes (SR-15).
- Open on the reconstruction: yes; of his order "reconstructed, modern topo, period map" he then chose "reconstruction first, then the 17 Nov rule" (SR-02).
- Current-map button word: "Modern" (SR-26; typed in Other).
- Satellite view for First Ypres, Manila and Luzon: not ticked. **Open: decide later** (needs a non-US imagery provider and a rights check; PRD already lists Ypres imagery as unresolved).

**Sources and wording**
- Boats at Trenton and ships at Ypres where sources support them: yes (SR-08).
- Convert the nine a.m./p.m. texts: yes (SR-01).
- "Times are estimates" note: not on any map (SR-25). Morgan did not tick it as a thing to add; he wrote that it should not show.
- Scholarly history wins: after the explanation, "only if it cites the reports" (SR-19).

**Technical**
- Align battlefield settings: yes (SR-27). Scale the arrow limit with the battle: yes (SR-06). Name First Ypres's event rows: yes (SR-17).
- Open a pull request for the stuck pull requests 67 and 68: yes (F-1). Done the same evening: pull request 70, merged.

## Answers from Morgan (28 and 29 Nov 2026): the storyline loaded (Session 5)

- **All militia are labelled as such on every map** (28 Nov 2026, "all maps"). The word "Dragoons" becomes "Militia"; the horseshoe on the infantry cross stays.
  (**The horseshoe is dropped, 24 Dec 2026: SR-73.** Militia is the word "Militia" in the frame, branch `militia`; the branch `dragoons` is for dragoons only.)
  The player prints no branch word, so the word lives in the unit names (Sumter's brigade (mostly militia), Overmountain Men (militia), the M7 pairs);
  the branch value `dragoons` stays in the data because it draws the horseshoe. **Proposed by Claude in Session 5, not yet confirmed by Morgan:** the two
  names above and which M7 units get the horseshoe.
- **Fort Johnson (SCP02-3) held by the Crown from 24 Feb 1780** (28 Nov 2026; inferred, medium; S160 pp. 191-193, 373). The 7 Apr date is dropped. A note
  on SCP02-2: Prevost held James Island 16-29 May 1779 and took the party sent to spike the guns (Moultrie pp. 444-446). Camden (SCP15-2) stays at 1 Jun 1780,
  with a note on the M3 step that the column passes through on 28-29 May.
- **Plain events carry no ties** (29 Nov 2026, found in Session 5). The connection rule (SR-33) lets an event name a step only if the event is a clash or a
  change of hands on the map. Fourteen of 1c's plain events (a force leaving a camp, say) have no tie; each track is still tied through another event. Two
  Control rows (CGP02-3 Salisbury, CGP03-3 Hillsborough) have their event link cleared because the event is at a different place from the town.
- **The 1c storyline rows are loaded as proposed** (Morgan approved 29 of 34 steps, Greene's recrossing, and 14 of 37 events on 29 Nov 2026). Left open for
  Morgan: five low Cornwallis steps, 23 disputed events (CGE33-CGE37 keep their TRIAL flag), the legs and callouts ("not yet reviewed"), and the REVIEW flags
  on Pyle's date, CGE25 and CGH13.
- **Open for Opus or Morgan** (not changed in Session 5): the speed button in a day-based campaign reads "1 s a month"; the force label at the edge of the
  screen reads "from <first waypoint's place>" where Session 3 wrote "from New York"; the one callout (L4, Cornwallis, 15 Feb) a later waypoint hides.

## Follow-ups

Model per the project rules in brackets. Each is a separate session or pull request; the register's A* entries point here.

- **F-1 (done, 24 Nov):** pull request 70 carried pull requests 67 and 68 (Cowpens far-town labels, Cowpens second review, the shared rule that a route fades once its unit moves on) from `cowpens-orientation-towns` onto `main`; Morgan merged it with pull request 69.
- **F-2 (done on branch `presets-and-checks`, session B, 24 Nov; Opus):** shared player and exporter: default symbol strength 0.7 (SR-11); hold-then-ease opening for every battle, including those without Follow (SR-04); arrow limit and arrow reach that scale with the battle's size and time scale, with values for Gettysburg and Trenton agreed with Morgan (SR-06, SR-07); a default start map that prefers the battle's reconstruction (SR-02).
- **F-3 (done: on branch `presets-and-checks`, and the a.m./p.m. texts in the session C audit; values for SR-27 chosen by Morgan, 24 Nov):** routes layer for Gettysburg, First Ypres, Luzon (SR-16); hide the extra period maps for Trenton, First Ypres, Luzon (SR-15); button word "Modern" on all six (SR-26); remove `time_note` from Trenton and Cowpens (SR-25); align battlefield settings (SR-27); convert the a.m./p.m. texts (SR-01: done in the session C audit, 24 Nov); run the export so `csv/Philippine War/Positions.csv` is current (SR-23).
- **F-4 (Opus; ties events to position rows):** name the position rows behind First Ypres's 15 events (SR-17). Then SR-11's 70% applies there too.
- **F-5 (Fable or Opus; needs sources):** Delaware boats at Trenton and naval gunfire at First Ypres, with units, sources and confidence (SR-08).
- **F-6 (Opus; conflicting sources):** re-read every battle's Hypotheses rows against SR-19; Gettysburg C03, C13 and Trenton TC14, TC15 first.
- **F-7 (Sonnet or Opus; needs sources):** routes for First Ypres's moves (Routes sheet, `playback` yes), so its routes-taken layer draws something (SR-16).
- **F-8 (Opus; changes the shared rules; asked 24 Nov, session C, Morgan: scale it with the battle):** make the arrow lead time scale with the battle like the reach (SR-07) by a preset. Today Gettysburg and Trenton use the player's default of 45 minutes, First Ypres 3 days (default), Manila 30 minutes, Cowpens 3 minutes, Luzon 1899 4 days; the three explicit values have no reason written. Propose values to Morgan before building; the check should then compare the lead with the preset.
- **F-9 (Sonnet for the data, Opus to fit; SR-37; Trenton done 24 Dec 2026, with its 1776 map; Gettysburg day 1 closed 26 Dec 2026, its map stops short of the line, D-524):** boundaries of the time on Trenton (New Jersey and Pennsylvania along the Delaware) and Gettysburg (Pennsylvania and Maryland, the Mason-Dixon line); ask Morgan about First Ypres.
- **Answered, 24 Nov (session C): Gettysburg's `zoom.min_factor` 0.96 against the tactical 0.9: align.** Done.
- **Ask Morgan (asked again 24 Nov, session C; Morgan: decide later):** the main map chosen for Trenton (Faden 1777), First Ypres (the sketch of the day) and Luzon (Siebert 1899) on 24 Nov (session B); to change one, move the `hidden` row to the other base.
- **Open, decide later (asked again 24 Nov, session C; Morgan: keep deferred):** satellite view for First Ypres, Manila and Luzon. Needs a non-US imagery source and a rights check; the three battles stay recorded as without it.

## Audit of 24 Nov 2026, evening (session C)

Run on `main` after pull request 72. Rebuild from the workbooks: all six current. Before the edits the check reported eight failures, all SR-01. Warnings left: opposing symbols within 50 m (Trenton 17, Gettysburg 11, Cowpens 63: where the lines meet in the fighting); implausibly fast moves (Luzon 9, Gettysburg 1: the Luzon ones are ship, transport and long-column moves, which the check does not yet allow for); SR-17 First Ypres 15 of 15 events without rows (F-4). A gap the check could not see: per-battle settings that no preset covers (arrow lead) have no reason written, so they are not listed as differences; F-8 closes it for the arrow lead.

Morgan's answers: Gettysburg zoom-out limit, align to 0.9 (done). Arrow lead, scale with the battle (F-8). Main maps for Trenton, First Ypres and Luzon, decide later. Eight a.m./p.m. texts, yes as proposed (done). Satellite view, keep deferred. First follow-up to run: F-8.

## The sea battles of the First Punic War (Session 6, 30 Nov 2026)

`mylae`, `ecnomus` and `aegates` are not yet columns of the table above (Session 7 adds the Punic Wars columns with the chapter's playbacks).
They are tactical battles and keep the rules every tactical battle keeps (`tools/consistency_check.py`: all kept), with these besides: SR-36
(the Mediterranean map under each), SR-44, SR-45, SR-46 (every position and every move at sea: the loader refuses a row on land), SR-47
(labels carry `place_id`), SR-48 (Ecnomus off Heraclea Minoa and the Aegates' older site as daggers; since P-3, 2 Dec 2026, Ecnomus is drawn
off Licata, PWH-13 a, and the Heraclea reading is the dagger). Ships are drawn as galleys (preset `ancient`,
`symbols.ship`). The scale bar is in kilometres and a move takes 25 minutes of a phase (`rules.blend`), each with its why on the battle's row.

## The Punic Wars, Chapter 1 (Session 7, 1 Dec 2026)

Chapter 1 is seven playbacks read in order (course `punic-wars`, chapter `punic-1`, marked `gate`): 1a `pw1-sicily` (orientation), 1b `mylae`,
1c `pw1-fleets`, 1d `ecnomus`, 1e `pw1-africa`, 1f `pw1-lilybaeum` (campaigns in legs), 1g `aegates`. The battles keep the rules of the
section above. For the four orientation pages, `tools/consistency_check.py` and `tests/orientation/check_punic_ch1.py` give:

| Rule | 1a | 1c | 1e | 1f | Enforced by |
|---|---|---|---|---|---|
| SR-02, SR-04 Open on the regional map, nothing drawn before play | A | A | A | A | check; browser test |
| SR-09 Credits in the i button | A | A | A | A | check |
| SR-15 One main map (the Mediterranean reconstruction) | A | A | A | A | check |
| SR-22 Rights recorded for every source | A | A | A | A | check (warning) |
| SR-25 No note under the clock | A | A | A | A | check |
| SR-28 Clashes by who won, sourced; disputed ones with the other reading | A | A | A | A | check |
| SR-29 Control of places, each change dated and sourced | A | A | A | A | check |
| SR-30 One stop at the end; legs run on by themselves | A | A | A | A | preset; browser test (no stop waits for a click) |
| SR-32 One symbol a side for each force on the move | A | A | A | A | data (Session 5) |
| SR-33 The connection rule (a storm may end a movement, Punic Wars only) | A | A | A | A | check (fails); the control case warns |
| SR-34 Campaigns in legs (a season a second) | N | A | A | A | Summaries kind `leg`; setting `orientation.legs.day_seconds` 0.011 |
| SR-35 The storyline gate (summary, bridge, Next, way back) | A | A | A | A | build (`chapter_gate`); browser test |
| SR-44 Years only, as the sources give them | A | A | A | A | player; browser test (no weekday, no hour) |
| SR-46 Fleets at sea, armies on land | A | A | A | A | check (`sea_land_rules`) |
| SR-47 Place names Ancient / Modern / Both | A | A | A | A | browser test (all three settings on one view) |
| SR-48 Other readings as daggers (Hercte in 1f) | N | N | N | A | player |

The control warnings left (Messana 264, Agrigentum 262, Panormus 258, Lilybaeum 249, Drepana 242) are forces besieging or camped beside a
place the other side holds, as Session 5 found (`claude/punic-wars-session5-research.md`, section 3): shown to Morgan, nothing changed.

## The land battles of the Second Punic War (Sessions 10 and 11, 1 Dec 2026)

`trebia`, `cannae`, `metaurus` and `zama` are not yet columns of the table above (Session 12 adds them with the chapter's other playbacks).
They are tactical battles on the phase clock and keep the rules every tactical battle keeps (`tools/consistency_check.py`: all kept), with
these besides: SR-36 (the Mediterranean map under each), SR-44 (the date at the precision the sources give: "Dec 218 BCE", "2 Aug 216 BCE",
"22 Jun 207 BCE", "202 BCE": no source read gives Zama a day or a season), SR-45 (phases, no hours), SR-47 (labels carry `place_id`) and
SR-48 (the other bank at the Trebia and at Cannae, three other sites of the Metaurus and two of Zama as daggers). Every position in a fight
is `inferred` and `low`; six rows at a town an ancient writer names are `stated` and `low`; nothing is `high` (Morgan, 30 Nov 2026).

New here, each gated so that no earlier battle changes (all are byte-identical):
- A branch of unit, `elephants`, drawn as an elephant with no frame (the first mark, an arch in the usual frame, could not be found on the map:
  Morgan, 1 Dec 2026, "Where are the elephants?"). `symbols.elephants` = `left` turns them to face west (Zama). At Zama they are three groups.
- The Opus audit of 1 Dec 2026 (`claude/punic-wars-session10-11-audit.md`): its clear findings are made by
  `pipeline/punic_ch2_audit_fixes_2026_12_01.py`; no rating was raised.
- **The elephant shape is for the Punic Wars only** (Morgan, 1 Dec 2026: "Just for punic wars", asked "all maps or just this one?").
  It is the setting `symbols.elephants` (`right` or `left`) on each Punic Wars playback that has elephants. A later Punic Wars battle
  with elephants must set it; a battle of another war gets the plain frame until Morgan says otherwise.
- **Morgan's decisions on the audit's open questions** (1 Dec 2026; `pipeline/punic_ch2_morgan_decisions_2026_12_01.py`):
  - The Trebia: "West bank, but make a note" (PWH-06). The note is on the row and in the page's notes.
  - Cannae: "The end of the Roman left should rest on the base of the hill" (PWH-75). The foot of the hill is taken from the elevation
    tiles; the Roman right stays on today's river; the drawing is four fifths the first one's size and faces south-west by south.
  - The Metaurus: "Stay with Polybius" (PWH-69). The elephants stand before the Spaniards on the right, where Nero strikes.
  - Zama: "Keep the second line back" (PWH-74). "Use Appian's numbers and make a note" (PWH-73).
- `bases[].region_fade`: the regional map's rivers fade out as a field's own sheet fades in, so one river is not drawn twice.
- The loader refuses a row that lies across the river from the adopted bank (`pipeline/punic_ch2_battles_2026_12_01.py --check`), as the
  sea battles' loader refused a row on land.
- Zama's sheet is an illustration of a possible field and says so in its title, its details, its opening text and a label on the map.
- The scale bar is in kilometres and a move takes 25 minutes of a phase, as in the sea battles.

**2 Dec 2026, Session 12 (Chapter 2, section 2a, Hannibal's march):**
- A third side for **peoples acting for themselves** (`PUN-IND`, black triangle; Morgan, 2 Dec 2026), each force labelled by its people: the
  Volcae, the Allobroges, the tribes of the gorge, the Vaccaei, the Carpetani, the peoples north of the Ebro. Gauls or Spaniards serving in an army
  are drawn with that army. A unit on a black side is drawn in black (before, it fell back to blue: Hiero's army in 1a changes colour).
- The storyline gate (SR-35) lets a chapter's last section lead on to the next chapter's first section once that is built, instead of the
  course page: the Aegates now leads on to Hannibal's march (`tools/build.py`, `chapter_gate`).
- The route over the Alps is Lazenby's (Morgan, 1 Dec 2026); every other reading is a dagger at its point with a short name (SR-48). The
  decisions and the scholarship behind them: `claude/punic-wars-session12-decisions-2a.md`.

## The Siege of Carthage (Session 14, 2 Dec 2026)

`carthage-siege` (Chapter 3, section 3b) is not yet a column of the table above (Chapter 3's columns wait for section 3a: Session 15 chained what is built, see the next section). It is a
tactical playback on the phase clock and keeps the rules every tactical battle keeps (`tools/consistency_check.py`: all kept), with these
besides: SR-31 (the works of the siege come on in their phases), SR-36 (the Mediterranean map under it), SR-44 (each phase's date at the
precision the sources give; no day of the siege is in any source read), SR-45 (thirteen phases, no hours), SR-46 (ships on water, men on land:
the loader refuses a row that is not), SR-47 (labels carry `place_id`; Megara, the taenia and the lake are new in the index) and SR-48 (Hurst's
seafront as the dagger for the quay, PWH-87).

- **The plan of the city is a WarMapper sketch, every line low** (Morgan, 2 Dec 2026: "Sketch + Falbe + Harvard"): `carthage-146`, written by
  `pipeline/recon/punic_ch3_carthage_2026_12_02.py`. Only the two harbours and the hill of Byrsa are known on the ground. Falbe's plan of 1833
  and the French army map of 1897 are not fitted yet (PWG-36: an Opus task, project rule 2).
- **Every position is low.** 9 of 51 rows are `stated` (Appian names the place the body was at: the lines, the mole, the quay, the round
  harbour, the forum, the temple on Byrsa, Nepheris); the rest are `inferred`. Four rows have their place rated `medium`, all at the round
  harbour or on Byrsa. Nothing is `high`.
- **New in the shared code, each gated so that no earlier playback changes** (all are unchanged against `main`): a phase's own date; a
  reconstruction feature that comes on in its phase; `follow.wait[].from`. See `docs/battle-file.md`, "The ancient world".
- **Where the books disagreed with the drawing, and what Morgan decided (2 Dec 2026, after the audit).** Goldsworthy's sketch map (p. 342)
  puts the triple wall, and so the Roman lines and Megara's wall, about 3 km nearer the city than the drawing, which sets it where today's
  isthmus is 25 stades wide: Morgan keeps the drawing as it is (PWH-79). Goldsworthy has the quay attacked from the mole (p. 351): Morgan
  moved the quay from the seafront (Hurst), his first choice, to the sea front beside the old harbour mouth, and the seafront is now the
  dagger (PWH-87).
- **The position rows were audited by Opus the same day** (the project's review step; Morgan said yes). Nothing was rated too high and no
  body moved. A `stated` row now covers only the phase in which Appian names the place: the army in its lines after phase 3 and the 4,000 on
  the brick wall after phase 8 are separate `inferred` rows (PW-CA49, PW-CA50), and the fleet has a row from phase 1 (PW-CA51). The quay
  force's label lost its "(4,000)", which is the number on the wall, not of the attack. Cross-checks no longer cite Polybius 38.20-21 for
  the harbour, the forum or the streets, which those fragments do not reach, nor any book for Laelius's march, which is in Appian alone.
- **Zonaras, the Periochae and Polybius 38 were read on the page** in the copies Morgan attached the same day: Zonaras 9.29-30 (Loeb Dio II
  pp. 391-397), Livy's *Periochae* 51 (Lendering's translation; new source S229) and Polybius 38 (Loeb VI pp. 403-409, 433-439). Zonaras
  and the *Periochae* are cross-checks only: no row is placed or rated from them. PWG-30 stays open for Florus, Orosius and Diodorus. Both ancient accounts have the Megara
  attack by land at night (PWH-84); both say the old harbour mouth was closed, where Appian says only that Scipio meant to close it; Zonaras
  has Laelius against a fortress held by Bithias and names no Nepheris, and has the Carthaginians give up all but the Cothon and Byrsa
  straight after the night attack, where Appian has Scipio withdraw. The Loeb's chapter numbers for Polybius 38 are as cited.
- **Settings Claude set, each with its why on the row:** the scale bar in kilometres; a move taking 25 minutes of a phase; `follow.wait` for
  the army, the garrison, the fleet and the two columns for Nepheris; terrain at tile zoom 12 with buildings cleaned off, as Manila.
- **Check:** `tests/orientation/check_punic_siege.py` opens the page at phone and desktop widths, checks each phase's date, that no hour or day
  is shown, that both sides are drawn in every phase and that the works come on in their phases.

## The Punic Wars, the chain of the whole story (Session 15, 2 Dec 2026)

**What the session could and could not do.** Session 15 was meant to load, write, assemble and check Chapter 3. Section 3a (`pw3-war-declared`, the
consuls' war of 149 to spring 147) has **no rows**: Session 13's list of 59 events was never approved, and the step that places 3a's forces
(Opus, project rule 1) was not run. Morgan chose "Settled part now; 3a waits for Opus" (2 Dec 2026). So this session did only what is settled
(PWG-40 records the rest). Chapter 2's four campaigns 2c, 2e (two sections) and 2g are also not built. **The course has 18 slots, not the 16 of
the prompt** (Chapter 1 has 7, Chapter 2 has 9 because 2e is two orientations, Chapter 3 has 2); 13 play.

| | Slots | Built | `gate` | Next from the last built section |
|---|---|---|---|---|
| Chapter 1 | 7 | 7 | yes (SR-35 enforced by `tools/build.py`) | to Hannibal's march (2a) |
| Chapter 2 | 9 | 5 (2a, the four battles) | no | Trebia, Cannae, Metaurus and Zama each return to the course page until the campaign after them is built |
| Chapter 3 | 2 | 1 (the siege) | no | the siege returns to the course page (NPW13): the story's last section |

- **The siege's closing summary and bridge** (Summaries kind `end`): the fall and the plunder, then what came next: the ten commissioners, the
  site, Utica's land, the tribute, the yearly praetor, the province of Africa, the triumph and the name Africanus. From Appian 130-135 (White,
  read on the page), Goldsworthy pp. 353-354 and Le Bohec in Hoyos pp. 442-443. The curse on the site is told as each author tells it (PWH-93:
  Appian says the ground was not declared accursed; Le Bohec, after Macrobius, has it consecrated to the gods below); **no salt** (both books call it
  a later invention). Zama's bridge no longer says the Third Punic War "is not built yet".
- **The chain check** (`tests/orientation/check_punic_chain.py`, new): reads the course and every playback file across all three chapters. A built
  section needs a closing summary with a bridge, a Next link whose target agrees with the bridge (the course page while the next slot is not built,
  the next section once it is), a way back that the section before agrees with, and dates that do not run backwards; a chapter is `gate` only if every
  slot is built. A slot not built is a **gap**, listed and not failed (`--strict` fails it). `--browser` opens every built section at its end, checks
  the pane, and clicks Next to see where it lands; `--time` plays each section from start to end and totals the time chapter by chapter.
- **Not changed:** no shared code, no format, no other playback (every other battle file and page is byte-identical to `main`).
- **When 3a is built:** its Next goes to the siege (a Next links row, with the siege's `previous`), the siege's opening text picks up 3a's bridge, 3a
  ends at Scipio's camp before Carthage (36.8625, 10.2350; the Carthaginian camp five stades out at 36.8640, 10.2540), and Chapter 3 is marked `gate`.


## The Punic Wars, section 3a (Session 13 step 2, 2 Dec 2026)

`pw3-war-declared` (Chapter 3, section 3a: the consuls' war, early 149 to spring 147 BCE) is built from Session 13's list, which Morgan approved
"as written" on 2 Dec 2026 (`claude/punic-wars-session13-approval.md`). It is a campaign like 2a and keeps the rules every orientation keeps
(`tools/consistency_check.py`: all kept): SR-32 (one symbol a side, labelled by its commander), SR-33 (every force tied to the events it meets;
each ends at a clash, a change of hands, or the siege marker B8-3a, except Manilius, Censorinus, Phameas and Piso, whose symbols leave the map at
an event after their last clash), SR-44 (the clock prints the year; the pane prints each event's season or year; no day is in any source), SR-46
(ships on water, men on land: 57 routes, none crossing the other element) and SR-48 (La Marsa as the dagger for Mancinus's way in, PWH-83).

| | Slots | Built | `gate` | Next from the last built section |
|---|---|---|---|---|
| Chapter 3 | 2 | 2 (3a, the siege) | not yet (a Sonnet follow-up) | Zama now leads to 3a (NPW11), 3a to the siege (NPW14), the siege to the course page (NPW13) |

- **Ratings.** 82 position rows: 4 `stated`, `medium` (where Appian or Zonaras puts that force at that named town: Manilius and Piso at Utica,
  Piso at Aspis, Scipio at Utica); 78 `inferred`, `low`. Nothing is `high`. Every camp, assault point and march is drawn from Appian's
  description; Hippagreta is drawn at Bizerte, low (PWH-81, Morgan); Nepheris has a 5 km circle (PWH-12).
- **3a ends where the siege begins:** Scipio's camp (36.8625, 10.2350) and the Carthaginian camp five stades out (36.8640, 10.2540), spring 147.
- **Two named views** (as at Mylae and the Aegates): the whole sheet from Lilybaeum to Acholla, which the page opens on, and Carthage and its
  country, because nearly everything happens within 60 km of the city.
- **Read on the page for 3a** (public domain): Appian 74-117; Zonaras 9.26-29; Florus 1.31 and Orosius 4.22-23 (new sources S235, S236; PWG-30 now
  open for Diodorus only); the *Periochae* 49-51 in Latin (S237). Not drawn, and recorded in PWG-41: Orosius's Tezaga, the towns Manilius took in
  148 (*Periochae* 50), Aegimurus (Zonaras), Piso's town in the interior.
- **Still to do (Sonnet):** the siege's opening text picks up 3a's bridge, and Chapter 3 is marked `gate`.
- **Check:** `tests/orientation/check_punic_ch3.py` (a copy of the Chapter 2 check for Chapter 3): the end summary, bridge and Next, the daggers,
  no hour or weekday, at phone and desktop widths; 3a plays in about 196 s at 1440 by 900 (headless).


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

## SR-69 Levels follow the zoom: same-side marks that overlap fold into their army's mark

- **D-111, every war (24 Dec 2026, Session F; Morgan, 24 Dec 2026: "Build out for all wars"; after the trial on Gettysburg: "Roll them out
  all at once"; `pipeline/key_levels_all_wars_trial_2026_12_24.py`, then `pipeline/key_levels_all_wars_rollout_2026_12_24.py`).** Measured
  first: the Punic armies are one level deep (an army and its bodies; the siege of Carthage has two tracks a level lower), so "their army's
  mark" was also the nearest unit above them. The other wars are two or three deep (Gettysburg: brigade, division, corps), and folding two
  brigades into the mark of the highest unit would name the wrong thing. So a new optional setting, `levels.to` "nearest": marks fold into
  **the nearest unit above them all** (two brigades of one division into that division; brigades of two divisions of one corps into the
  corps), only marks that share their highest unit fold together, and a unit counts as under itself (a brigade's own mark takes in its
  regiments' and keeps its name). A mark folded this way still counts as on the map for SR-40's breakouts and merges (rule 2 says they ignore
  the fold; with higher units that have marks of their own, each fold was taken for units ending their records and held the clock 2.5 s).
  **The preset `all` gives every page** `levels.overlap` 0.33, `levels.swap_seconds` 0.7 and `levels.to` "nearest"; the preset `punic-wars`
  sets `levels.to` "army", so the Punic pages fold as built. **Not on a battle with the box of key events** (Cowpens and Guilford opened from
  the Greene chapter): such a page sets out its own column, deployment and close, and the fold fought with them at Guilford (four checks
  failed); opened alone, both pages fold. Played through at 1440 by 900, each page alone: Gettysburg, Manila, First Ypres and Luzon keep
  their clock and camera frame for frame; marks standing against a neighbour of their side fall (Gettysburg 7.0 a frame to 4.7, Manila 11.7
  to 3.5, Luzon 4.1 to 2.6, First Ypres 2.2 to 1.8). **Trenton, Cowpens and Guilford opened alone play for another length** (Trenton about 3 s
  longer, Cowpens 5 s and Guilford 3 s shorter), because a fold hides a break-out the page waited 2.5 s for, or adds one; Morgan was told
  before he said "all at once". One zoom step closer than a page plays at, marks overlap by less than a third and stand as a block, as before.
- **N-8 (10 Dec 2026, Morgan: "Combine pw2-to-trasimene and trasimene into one map and timeline"; `pipeline/punic_n8_trasimene_merge_2026_12_10.py`):
  the march to the lake and the battle are one page, `trasimene`, on one phase clock.** Morgan's Step 0: "One page, one timeline"; "Keep
  'trasimene'; old page redirects"; "Boxes on the map". No change to `warmapper-battle/1` or to a column: the march is the first four phases,
  each dated as the siege of Carthage's phases are (Phases `start`, `end`, `date_precision`, `season`): winter (Hannibal in the Po valley,
  Flaminius from Rome to Ariminum), spring (Flaminius to Arretium), May (the Apennines and the marshes), June (past Arretium to the lake);
  the battle's seven phases follow as 5 to 11. The march rows (campaign PUN2-C1) moved to PUN2 and name their phases, with N-5's shares
  where several share one. The two march forces merge into the bodies the battle draws at the camps (T2c1-HA into PW-TS-LIB, T2c1-FL into
  PW-TS-RMAIN). Flaminius now starts at Rome (new row T2c1-FL-00, `stated`, `low`; Livy 21.63.5-6; Lazenby p. 61; Goldsworthy p. 183;
  Polybius 3.77.1 does not put him at Ariminum), with a route to Ariminum by the route method (the Via Flaminia's line in Itiner-e). Two
  boxes open the page (PWE-158 Hannibal, PWE-159 Flaminius); the lake's box is phase 4's (an event's box points at its forces, and no
  force stands at the lake at the opening). Camera: 100 km, 50 km at Faesulae, 20 km past Arretium, then C-7's 5 km and 2 km. `arrows.min_km`
  is set to the battle's 1.8 (the preset's share of the wider extent would be 25 km). `groups` leaves the two march forces out, so they keep
  their names zoomed out. PWH-05's dagger shows from phase 5. The old address `playbacks/pw2-to-trasimene/` forwards to `trasimene`; the
  chapter has eleven sections. Only `trasimene`, `trebia` (its Next) and `pw2-spain-217` (its Back label) change.
- **Decided:** 9 Dec 2026 (N-5 of Morgan's second map review of the Punic Wars). His words: "Start with high-level armies in column, then
  deploy slowly into small units. For all Punic Wars, echelon level-of-detail by zoom: overlapping same-side units show as the higher unit when
  zoomed out and as deployed constituents when zoomed in." Measured first (on `main` bed0d8e, at each page's opening bar): nothing folded at any
  page's own scales (a battle folded only by `groups`, a whole side below a fixed zoom of about a 20 km bar, 6 km at Cannae, and by SR-40, parts
  on one row, which no Punic battle has); 15 of 17 marks at the Trebia, 16 of 16 at Zama, 10 of 11 at Cannae overlapped a mark of their own
  side and were pushed apart into stacks. **His answers (Step 0):** "Overlap over a third"; **all Punic battle pages** (the other wars are a
  decision still to make, D-111); for the Trebia, a force that starts in a camp or a defensive position stands round the camp ("in a circular
  position around and centered on the location of the camp ... This is also called an 'assembly area'"), the overlap rule still applying;
  "From camp, use one column mark and its units deploy over phase 3"; and where the scale lets the units in the column be seen one by one,
  show them.
- **Rule:**
  1. **The fold.** On a battle page (not an orientation) with `playback.levels.overlap` set, units of one side whose marks overlap by more than
     that share of a mark (0.33; the mark's footprint is the spread test's, 28 by 21 px) are drawn as the highest unit above them both by their
     assignments, the army: one mark at the middle of theirs, its frame of the army's echelon, and the army's name when all its parts on the
     map are in it; a group of only some of them is named by its parts, in the battle file's order, each name once, the first two and "and n
     more" past three ("Libyans, Iberians (right), Elephants"; Morgan, 9 Dec 2026, D-110: "Name each group by its parts"). Their lines stay drawn, as the army's front; their own marks and names go. (N-6, 9 Dec 2026: the player had faded a folded part's line with its mark, so a line vanished once folded; at Ecnomus the Roman wedge's base, transports and rear were hidden at 2 km after the wider opening had folded them. The line now stays, as this rule says; only the mark and the name go.) Grouping goes on until no two
     marks of one army overlap by the share; a folded mark also takes in any mark of its own army it touches, and two folded marks of one army
     within about a mark of each other become one (two marks of one army side by side read as two armies).
  2. **Unfolding.** Zooming in, or the parts moving apart (a deployment, a breakout), brings them out. A pair that was folded comes apart only
     below half the share, so a mark at the edge does not flicker. The swap slides the parts into the mark, or out of it, over
     `levels.swap_seconds` (0.7) of the wall clock; it never holds the clock, and SR-40's breakouts and merges ignore it.
  3. **Exceptions.** The part picked, and a part a box is about while that box shows (its own box: a retreat, a merge, an exit, a callout), stay
     out. A phase's box, about several rows, points at their places, folded or not. A fleet at its berth (SR-53) is not folded.
  4. **Tapping** the army's mark zooms in on it, a step and a half, until its parts come out.
  5. **A camp is an assembly area** (the Trebia's data, N-5; then, at Morgan's D-110, "They should get camp rings if they started in a camp":
     Cannae's larger Roman camp and Hannibal's, both camps at Zama, the Roman camps by Sena at the Metaurus and the Roman camp at Trasimene,
     by `pipeline/n5_camps_2026_12_09.py`, each ring kept off water and on the camp's side of the river, shrunk to 250 m where the ground is
     tight): the bodies of an army in camp stand on a ring round the camp's drawn point, so
     zoomed out they are the army's mark and zoomed in they are seen round the camp. An army marching out stands in file along its way (a
     column), so it too is one mark until the scale lets each body be seen. A row may begin or end part of the way through its phase
     (Positions `phase_from_share`, `phase_to_share`, 0 to 1), so an army can march out in column and deploy within one phase.
- **Scope:** the Punic Wars' battle pages, by the preset `punic-wars` (an orientation is untouched; SR-39 sets its crowded forces on a ring).
  Every other war's battle file is unchanged (D-111). `groups` still folds a whole side below its own zoom.
- **Built in:** player (`levelFold`, `lvShare`, `lvBoxed`, `lvEvOp`; `select` for a mark's tap; the test probe gives a mark's parts as `lv`);
  exporter (`phase_from_share`, `phase_to_share`); `tests/orientation/check_punic_battles.py` (a side folded into its army's mark counts as
  drawn). Outcome: `claude/punic-wars-map-review-n5-outcome.md`.

## SR-70 One key in the shared player; the front line worked out

- **D-114, every war (24 Dec 2026, Session F; Morgan, 14 Dec 2026: "Yes a standard key should be used for all wars. If unique or specific
  symbols are needed for a certain war then add them for that war only"; after the trial on Gettysburg, 24 Dec 2026: "Yes, with these
  changes: instead of writing all the text explaning unit size, show: XXXX Army, XXX Corps, XX Division, X Brigade, III Regiment, II
  Battalion, I Company / Battery"; "Roll this out to the other 6 battles"; "Change Greene to Infantry and Cavalry";
  `pipeline/key_levels_all_wars_trial_2026_12_24.py`, then `pipeline/key_levels_all_wars_rollout_2026_12_24.py`).** Measured first: a
  battle followed by the clock (Gettysburg, Trenton, Manila, Cowpens, Guilford Courthouse, First Ypres, Luzon 1899) had no key at all; only
  the chapter maps and the phase-clock battles did. **The preset `all` now gives every page** `key.standard`, `key.side_words`, `flot.on`,
  `flot.gap_m` 1200 and `flot.strips` 14. **What a war adds for itself:** the preset `punic-wars` sets `key.side_words` false, so the Punic
  pages keep their ancient words (Foot, Horse, the army, a main body, a wing; war elephants, war galleys, the storm), word for word as built;
  First Ypres's key names its nations by colour; Guilford's names the routes after the battle; Manila's and Luzon's the line from a ship to
  the place it stands off. **The key of every other war:** each side by name; Infantry, Cavalry, Dragoons, Militia, Artillery,
  Headquarters, Ships (the Greene chapter's maps said "Foot (light troops too)" and "Horse" until now); the dashed frame; several units drawn
  as the unit above them; Faded, not in the event being told; a group **Unit sizes**, the list Morgan gave, whole on every page, with
  Section and Detachment under it only where the page draws those marks; a unit's line and the dashed line; the routes; the arrow; the front
  line, where two sides have lines. **The front line** is drawn on a battle followed by the clock too. There the lines move all the time, so it comes in once it has held
  for half a second, stays through a break of under 0.6 s, and fades in over 0.4 s and out over 1.2 s (it blinked: 19 stretches in one
  play-through of Gettysburg, 15 under a second; now 2). The shared gap of 1,200 m is the Punic armies' scale; a small field takes its own
  (`flot.gap_m`: Cowpens 200, Guilford 200, Trenton 300, about two and a half of their lines' median length), because at 1,200 m a line of
  100 m was read only at its ends and the front line at Cowpens ran across the British advance. **Where the key starts shut:** on a
  phone; on a page in views; on a battle with the box of key events (Cowpens and Guilford from the chapter), whose box stands in the key's
  corner; and on a page that sets `key.shut` (Cowpens: open, the key would lie over units in 671 of 1,955 frames at 1440 by 900). The 1781
  South Carolina page opened without the chapter now reads "American force" (it read "Independent force": its preset set the key and only
  the chapter its words). **Not named by the key:** what only an Options switch draws (the Divisions marks, the diamond frames of the other
  side, the day's first and last places), and the thin line from a mark pushed off its place.
- **Decided:** 9 Dec 2026 (N-1 of Morgan's second map review of the Punic Wars). His list ("WarMapper Wide" and pw1-sicily): a standard
  legend, expandable and collapsible; NATO-standard unit symbols; battle icons by side; icons for occupied cities; advance and retreat lines; a
  forward line of troops (FLOT); the exceptions that are not NATO symbols (galleys, elephants, ships lost in a storm); "A fleet" renamed,
  "Aboard ship, at sea" to "Armies aboard ship", "A retreat" to "Retreat"; "Don't worry about Battle Ahead". Measured first
  (`claude/punic-wars-n1-key-part-a.md`, on `main` a9fca87): a collapsible key already stood on all 20 Punic pages, but it named few of the
  things drawn (not the unit frames, the size marks, the dashed frame, the folded mark, the elephants, the three route lines or the "Comes in"
  line); the battle icons, the third side and the town holders were drawn already. **His answers (Step 0):** Punic pages first; the simpler
  NATO set (side frame, type glyph, size mark); "War galleys"; keep the black triangle for the third side; town holders back in the key
  (reversing the SR-28 change of 29 Nov 2026); the FLOT worked out, not drawn by hand; the "Comes in" line kept and named; unit marks, route
  lines, the exceptions, the dagger and the boxes all keyed.
- **Rule:**
  1. **One key** (`playback.key.standard`): the chapter maps and the phase-clock battles take the same key, in five groups, each row a small
     picture and a few words, only the rows the page uses: **Battles** (Roman victory, Carthaginian victory, a people acting for itself; indecisive;
     a post taken; a fleet fought there; ships lost in a storm; aground), **Towns** (held by each side; contested; razed or left; the pennant
     at the end), **Forces** (each side's frame; foot, light troops too; horse; the size marks, read as rank in the order of battle, not
     headcount; the dashed frame, a place inferred or uncertain; several bodies drawn as one, SR-69; war elephants; war galleys; armies aboard
     ship), **Lines** (a body in its place, on the move, strung out; a route by the ground or a road, straight with no road on record, a voyage
     by sea; where it goes next; retreat; came from, not the route; the front line) and **Other** (the dagger; a box). "Battle ahead" is not
     keyed. The key is closed on a phone and open on a desktop; each group folds, with one open at first (Battles on a chapter map,
     Lines on a battle), so the open key is about as tall as the old one and does not stand over the action in its corner (the whole key open
     at once hid Masinissa, Hasdrubal and Syphax by Utica on pw2-africa); open or shut, key and groups, is remembered for the visit only (no
     browser storage). It scrolls where it is long (at most a third of the window's height, 290 px).
  2. **The front line** (`flot.on`, `flot.gap_m` 1200, `flot.strips` 14): on a battle on the phase clock, where two sides' lines face each other
     within `gap_m`, a line is drawn midway between the edges that face, cut into `strips` across the way from one army to the other; runs
     of three strips or more are drawn, smoothed, a little past each flank, in the two sides' colours alternating, over the bodies' lines and
     under their frames. It is worked out from the drawn positions (most inferred), not from a source; the key says so.
- **Scope:** the Punic Wars, by the preset `punic-wars` (Morgan: "Punic pages first"). Every other war's battle file is unchanged and keeps
  `oKeyHtml` or `bKeyHtml`.
- **Built in:** player (`stdKeyHtml`, `sideAdj`, `flotLines`, `flotSvg`; `api.flot()` for tests), style (`.orkey.std`), preset rows by
  `pipeline/n1_key_2026_12_09.py`. Outcome: `claude/punic-wars-map-review-n1-outcome.md`.

## SR-71 Sea battles open wide, the fleets come up in column, then deploy into their lines

- **Decided:** 9 Dec 2026 (N-6 of Morgan's second map review of the Punic Wars). His words: "Zoom in slowly to the current scale. Show naval
  units arriving at approximate starting positions in column. Then deploy them into the drawn battle lines." The pages that open on a sea
  battle are `ecnomus`, `mylae` and `aegates` (no orientation page opens on one). Measured first: Ecnomus and Mylae opened at a 2 km bar and
  the Aegates at 5 km, each with the fleets already in their battle order. **His answers (Step 0):** at Ecnomus the Carthaginians come in
  columns, Lazenby's reading (p. 90), with Goldsworthy's line abreast (p. 112) as the dagger (PWH-129); the fleets start from the anchorages
  the sources name; "10 km to 2 km, ~15 s"; all three pages in one session. At Mylae the Carthaginians come out in no order, as Polybius
  says (1.23.4), not in column, with Lazenby's line abreast (p. 71) as the dagger (PWH-130); the Romans from Messana, round Cape Pelorus
  (Lazenby p. 70: "presumably"). At the Aegates the fleets come up in column the day before, Lutatius from Drepana (Lazenby p. 152); the
  zoom as at Ecnomus.
- **Rule:**
  1. **The opening.** The page opens wide enough to show where each fleet sets out (a 10 km bar at 1440 by 900) and eases in, over about 15
     seconds, to the scale the fight was drawn at (Ecnomus and Mylae 2 km, the Aegates 5 km), by the time the lines have formed: a keyframe
     at the first phase, one part way through it at 5 km where the fight is drawn closer, one at the phase where the lines form (SR-54).
  2. **In column.** A fleet whose order of sailing no source gives is drawn as a column line ahead (about 3 to 4 km of line, chosen for
     drawing), coming from the place a source names or presumes, on water all the way (SR-53), its rows `inferred`, `low`. A fleet a source
     says came in its battle order keeps it (the Roman wedge at Ecnomus, Polybius 1.26.10-16); a fleet a source says came in no order keeps
     that (the Carthaginians at Mylae); where the books disagree the other reading is a dagger and a row in the pane (SR-48), shown only while
     the approach plays.
  3. **Then the lines.** The rows of the drawn battle lines are kept as they were; they are reached part way through their phase
     (`phase_from_share`, SR-69), so each column swings into its line over the phase.
  4. **The phases.** A new first phase (Ecnomus, Mylae) takes the next number before the old ones; its id ends in 0 (`PH-PW-EC0`,
     `PH-PW-MY0`) so no id changes, and camera keyframes name phases by id from now on. The Aegates already began the day before.
- **Scope:** the Punic Wars' three sea battles. No exporter, player or format change; the battle-file `alternatives` take `kind`
  `formation` for a disputed order of sailing (the player does not read `kind`).
- **Built in:** `pipeline/n6_naval_openings_2026_12_09.py`. Outcome: `claude/punic-wars-map-review-n6-outcome.md`.

## SR-72 A chapter preview: a page shown a chapter's way only when opened from it

- **Decided:** 10 Dec 2026 (Morgan, the HIST 340 Greene preview, `claude/hist-340-greene-brief-prompt.md`: "this stays separate until it is ready to
  merge"; the design `claude/hist-340-greene-session1-design.md`, approved with his three answers the same evening).
- **Rule:** a chapter preview is a sheet row (`Chapters`) and a file the exporter writes, `chapters/<id>.json` (`docs/chapter-file.md`). A page opened
  with `?chapter=<id>` reads it and is shown that chapter's way: its opening date, the clashes it leaves off or draws with their result, its own Next
  and Back, "Open the full battle" (a new tab), gates, opening boxes, the standard key and presenter mode. **Opened any other way, the page is exactly as
  before**, and every battle file and built page stays byte-identical to `main` (`tests/preview/check_preview.py`). Nothing links to a preview; its
  start page asks search engines to leave it alone. Promotion to the standard is Morgan's decision alone.
- **Opening boxes (BP-49; Morgan, 10 Dec 2026: "For each opening the boxes should stay on the screen until 'next' is clicked. For all others your rule
  applies"):** a page's opening boxes wait for Next; every other box follows SR-66 (`boxes.read`, with `boxes.read_alone` where the page has no Punic
  lifecycle).
- **Gates (BP-47), objectives (BP-48), plans and hopes (BP-50):** every status, verdict and plan has a source; a plan or a hope names its letter or order
  (`export_battles.py --check` fails it otherwise).
- **Presenter mode (BP-51):** off by default; until promotion, offered only on pages opened from a preview (settled 10 Dec 2026, item 7).
- **Scope:** every chapter preview (the format is general); used first by `hist-340-greene`. **Built in:** player (`WM.applyChapter`, `chStopAt`,
  `gateHtml`, `opb*`, `pr*`); exporter (`chapters`); build (`build_chapters`, `--preview`); sheets `Chapters`, `Chapter display`, `Chapter gates`,
  `Objectives`, `Objective status`, `Chapter plans`, `Chapter boxes`. **Check:** `tests/preview/check_preview.py [--browser]`.

## Answers from Morgan (10 Dec 2026): the HIST 340 Greene preview, Session 1

Asked before the design (the eleven points settled in the prompt were not asked again):
- **Sharing before merge:** a copy on his own Pages site, mgm9000/WarMapperWebPage, in a folder `/preview/hist-340-greene/`, unlinked and noindex
  (public to anyone with the address). Scope: this preview.
- **Cowpens and Guilford at the ends of Phases I and II:** drawn with their result, with "Open the full battle", only when opened from the preview.
  SR-60 stands everywhere else. Scope: this chapter.
- **The preview's new pages (the brief, the 1781 page) take the Punic-only rules** SR-54 (camera plan), SR-55 (end states), SR-65 (one movement rate)
  and SR-67 (lines grow and go). The built pages take only the boxes, the key, the filter, the gates and presenter mode. Scope: this chapter's new pages.
- **Phases III and IV: one page** (`greene-sc-1781`), Gate III a stop inside it. Scope: this chapter.
- **Priorities:** BP-46 to BP-51, L-9 and B-12 all P1.

Asked with the design (answered the same evening):
- **The French at Newport:** an allied force in the American blue frame, labelled "French", with its own key row; no new colour ("Agreed"). Scope: this
  chapter.
- **The opening boxes wait for Next on every page of the chapter; every other box follows SR-66** (his words above). Scope: this chapter.
- **"Open the full battle" opens in a new tab** ("ok"). Scope: this chapter.

## The HIST 340 Greene preview, Session 2 (10 Dec 2026, Opus): the seaboard reconstruction

Built on branch `hist-340-greene-seaboard`; Morgan looks before Session 3. Choices made in this session, proposed by Opus for Morgan's review
(none is a standing rule until he says so):
- **The base map is a reconstruction of Sayer & Bennett 1776 (settled item 2), `seaboard-1776`.** Its coast, bays, lakes and main rivers are today's
  courses (Natural Earth, S136; the James, which Natural Earth lacks, from the elevation tiles, S185), because the map's own lines are out by 10 to 70 km
  at about 1:7,500,000; its roads are Sayer & Bennett's own, fitted and joined to the towns; its colony lines are today's state lines where they follow
  lines run before the war. Method of the fit: the map's graticule (a sinusoidal projection, central meridian 79.5 W of London) undone first, then a
  smoothed thin-plate spline on 29 controls (`pipeline/georef/sb1776_fit_2026_12_10.py`). Scope: this chapter.
- **The seam with `sc-1775` (Morgan's rule: in the Carolinas sc-1775's lines govern).** Nothing of `seaboard-1776` is drawn inside the Carolinas (the
  Savannah to the Virginia line and 77 W, and the sea sc-1775 closes off them); rivers sc-1775 draws in southside Virginia are left to it in its sheet;
  the road from Petersburg is followed into North Carolina only until it meets Mouzon's road from Hillsborough to Halifax (35 km). **Built in:**
  `bases[].region_lines: "keep"` (both maps' lines at every zoom), one relief (the seaboard's, zoom 7) under both, `bases[].region_zooms` (where the
  regional names come in), the region's names giving way only over the field's own sheet, and the map details describing both maps. Scope: any page
  that sets `region_lines` (only the brief); no other page changes.
- **The window (L-9): 85 W to 69.8 W, 30.8 N to 42.6 N**, from the places the brief draws (Savannah, Augusta and the Cherokee frontier to Boston and
  Newport) with about a degree of margin. Cut off: New England north of Boston, Canada (Quebec, Halifax), the Floridas (St. Augustine, Pensacola), the
  West Indies, the Ohio country west of 85 W. Relief and sea run on beyond it to 93 W to 61.5 W, 27 N to 46.5 N so the view fills any window.
- **Towns of the brief** (`Control places` CBP01-27): at their sites, Natural Earth or the chapter's own rows, each with its source, precision and
  confidence; a town may have no holder yet (`control` empty: a plain town mark; `battlefile.py` relaxed to allow it).
- **Other maps:** the fitted Sayer & Bennett scan is in the map details; Bonne 1781 and Lattré 1784 are linked there, not hosted (`other_maps`). (Since 23 Dec 2026 the scan is in the lead-up's map details; the brief is retired.)
- **The brief page** (`greene-operational-brief`) exists for now with its maps only, a camera plan from the theater (200 km bar, Savannah and Newport
  in view) to the regional window (100 km, Savannah to Petersburg; a placeholder moment, 22 Nov 1780, for Session 3 to set), `noindex` always
  (`tools/build.py PREVIEW_ONLY`), and no link from any existing page. (Retired on 23 Dec 2026, replaced by the lead-up, `greene-lead-up-1780`, View 1; D-426.)

Morgan's answers to Session 2 (10 Dec 2026, evening):
- **Host the fitted Sayer & Bennett scan** ("Yes. comfortable hosting"), with the credit to Mount Vernon's Richard H. Brown collection (S241
  `may_host` updated). Scope: this map.
- **A names index for the brief** ("Yes. names index"), so the Period / Modern / Both place-names switch shows there; the switch reads
  "Period" for this war, not "Ancient". To be built in Session 3 with the journey's places. Scope: this chapter's new pages. (Retired on 23 Dec 2026, replaced by the lead-up, `greene-lead-up-1780`, View 1; D-426.)

## The HIST 340 Greene preview, Session 5b (11 Dec 2026, Fable): plans and hopes, the brief's forces, the 1781 page

Built on branch `claude/greene-session5b`, on top of Session 5's rows (pull request 188). Choices made in this session, proposed for Morgan's
review (none is a standing rule until he says so):
- **Plans and hopes (BP-50) are never steps.** A Positions row with `intent` (`plan` or `hope`) and `intent_basis` (its letter or order) goes to
  its track's `intents` in the battle file, not to its steps: no force moves along it, no route line is left, and no check of marches sees it.
  The page draws the standard dashed arrow ahead from the force to the place, with "plan" or "hope" at its head and a box headed "A plan, not
  a move" (`docs/battle-file.md`). `tools/data_io.py` and the format check fail one with no basis, no source, or a `stated` or `high` rating.
  Scope: any playback; used first on `greene-operational-brief` (retired on 23 Dec 2026, replaced by the lead-up). Every battle file without such rows is unchanged.
- **The preview's two new pages share a preset, `greene-preview`:** the camera plan, end states, lines that grow and go, one movement rate and
  the reading boxes (SR-54, SR-55, SR-65, SR-66, SR-67; Morgan, 10 Dec 2026, A3), without the Punic Wars' naval and ancient parts.
- **A preview's own pages are not held byte for byte to `main`** (`tools/build.py`, `PREVIEW_ONLY`; `tests/preview/check_preview.py`): building
  them is the preview's work. Every other battle file and page still is, and no existing page may link to a preview-only page.
- **The brief opens on 20 Oct 1780** (Greene at West Point, the day before he left), not 22 Oct, so that his first stop is on the map. (Retired on 23 Dec 2026, replaced by the lead-up, `greene-lead-up-1780`, View 1; D-426.)
- **Static forces on the brief are tied to the map as SR-33 asks** by a record of who held the place they stand at (Clinton at New York, the
  French at Newport, Cornwallis at Winnsboro, the Southern Army at Charlotte), and the partisans by four clashes of those weeks copied from
  `sc-orientation` with their sources (Tearcoat Swamp, Fish Dam Ford, Blackstock's, Halfway Swamp). (Retired on 23 Dec 2026, replaced by the lead-up, `greene-lead-up-1780`, View 1; D-426.)
- **On `greene-sc-1781` a camp, ferry or tavern the sources name but do not place** is drawn from a stated distance or from the traced rivers
  and roads of `sc-1775`, always `inferred` and `low` with a wide `precision_m`; no march has a named road, so each is a straight dashed line.
  Watson's column, Cruger's garrison, Pickens and Clarke are told in boxes and clashes, not drawn as symbols (one symbol a force, SR-32).
- **Three opening boxes of real length** did not fit side by side at 1440 by 900: the placer now tries narrower, taller boxes before it lets
  one lie on another. They still cover most of the forces until Next (in presenter mode they come up one at a time).
- **Morgan's answers, 11 Dec 2026 (after the first look):** Sumter leaves the map after Quinby Bridge with a box, since no source read places him
  afterwards (D-130: "Agreed Go with B"); Gate IV's verdict paraphrases Johnson and quotes no one, so the gates quote only Greene (D-132: "Use the
  paraphrase"); Orangeburg's flag stays British at the page's end, as the record has it (D-131); the three opening boxes are kept as they are for
  now (D-133); "Stewart", Johnson's spelling (D-134). On the roads ("there are no historical roads that can be used?"): eight of the 1781 marches
  follow roads traced from Mouzon 1775, each inferred and low; the rest stay straight lines until more of Mouzon's roads are traced.

## SR-73 Cavalry and dragoons: one diagonal line, and the word "Dragoon" where the sources say so

- **Decided:** 24 Dec 2026 (D-452, settling D-300). Morgan first wrote: "Drop standing rule that a horseshoe indicated militia. Make a rule that a horseshoe
  inside a cross line infantry unit symbol represents a dragoon. Apply to all battles when dragoons were a military unit." Asked which units those are, he
  changed the mark: "Use the calvary symbol (one diagonal line) for all cavalry and dragoons. If the unit is specified as Dragoon in the sources put "Dragoon"
  inside the unit box." Lee's Legion on `greene-sc-1781`, horse and foot in one symbol: "Stay cavalry".
- **Rule:**
  1. Every body of cavalry or dragoons is drawn with the cavalry's one diagonal line, never the infantry cross.
  2. A unit that a cited source calls dragoons (by its name, or in the words on its own rows) is branch `dragoons`: the same line, with the word "Dragoon"
     in a wider frame. A unit no source on its rows calls dragoons stays `cavalry`. A symbol that covers horse and foot together stays as its row has it.
  3. Militia is branch `militia`, the word "Militia" in the frame (Fix 13, 16 Dec 2026), never `dragoons`.
  4. **No horseshoe on any map.** This replaces the horseshoe of 27 and 28 Nov 2026 (SR-32).
- **Scope:** every battle of every war. Units so marked on 24 Dec 2026: Trenton, the 16th Light Dragoons; Cowpens, Washington, the 17th Light Dragoons,
  Ogilvie and the Legion cavalry; Guilford Courthouse, Washington, Lee's cavalry and Tarleton; Washington again among the symbols
  `greene-carolina-campaign` opens on. Headquarters keep "HQ". Each unit's source is in `pipeline/dragoon_rule_2026_12_24.py`. No unit of the Civil War,
  First Ypres, the Philippine War or the Punic Wars is called dragoons in its rows.
- **Built in:** player (`unitSvg`, `drgWord`, `symHW`; the key's row "Dragoons"); a march at the cavalry's pace (`paceOf`, `tools/export_battles.py`).
  The battle file format is unchanged (`dragoons` has been a branch since 27 Nov 2026; what it draws has changed).
- **Checked by:** `tools/consistency_check.py` (`branch_rules`), `tests/pages/standard.py` (`dragoons`: drawn on the map, the word inside its frame).

## SR-74 The event buttons: a reader can go through the numbered events quickly

- **Decided:** 26 Dec 2026 (D-498). Morgan, reviewing the Trenton views: "There needs to be an ability to fast forward through each of the events if a viewer
  wants to review them quickly." Asked how and where, he chose "Next event button" and "Every map with numbered events".
- **Rule:** every page with a box of numbered events (a page in views, or a battle's key events) has two buttons:
  1. **Next event** runs the page's own play quickly, in about a second, to the next numbered event, and play goes on from there at its own pace. No force
     is skipped over its road. After the last event it runs to the end of the view or battle; at the end it does what Next does.
  2. **Back one event** goes to the event before (or to the start of this one, once it has played 1.5 s), and plays on from there.
  3. SR-04's and SR-58's camera rule stands: the run waits while the camera moves.
  4. They stand beside Next, or beside a battle's own buttons; on a phone, on the map at the end of the one-line card. `]` and `[` do the same on a page in views.
- **Scope:** every war, present and future. It needs no setting: a page with no such box has no buttons.
- **Built in:** player ("the event buttons"). **Checked by:** `tests/pages/event_buttons.py`, from `trenton_campaign.py` (quick) and `chapter.py` (full).
