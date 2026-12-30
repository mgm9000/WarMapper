# Which check guards which rule (21 Dec 2026, the check diet)

One line a standing rule (index `docs/standing-rules.md`, one file a rule in `docs/rules/`): the checks that hold it, quick tier first (`tests/run_quick.py`, every fix session) and then the full tier (`tests/run_full.py`, on GitHub: on a pull request the checks its changed files can affect, `tests/which_checks.py`; all of them on `main` every night, since 28 Dec 2026). Each rule's file carries its row from this map as its "Check" line (28 Dec 2026): change both together. **Person's look** means no program checks the rule: a person sees it, or the Opus audit does. Morgan's decisions (D ids) are named where a check holds one; the whole list is in `docs/testing.md`'s page table and each check's own header.

A page's own checks may stand in `tests/pages/standard_pages.json` or `tests/pages/own/<page>.py`; `pages/standard` below covers them. `check_preview.py --browser` runs `tests/preview/check_preview_browser.py`. `orientation/pulse_check` and `orientation/check_punic_lifecycle` are asked of one play-through on GitHub (`tests/orientation/play_pages.py`).

Shorthand: `consistency` = `tools/consistency_check.py` (quick); `export --check` = `tools/export_battles.py --check` (quick); `bytes` = `tests/preview/check_preview.py` files part (quick); `guard` = `tests/pages/data_guard.py` (quick); `pages/x` = `tests/pages/x.py`; `tables/x` = `tests/pages/tables/x.csv`, read by `tests/pages/check_table.py` (29 Dec 2026); `parts/x` = `tests/pages/parts/x.py` (full unless marked); `orientation/x` = `tests/orientation/x.py` (full).

| Rule | Quick tier | Full tier | Person's look |
|---|---|---|---|
| SR-01 24-hour time | consistency | | |
| SR-02 Landing view | consistency; pages/chapter (Next opens a page on its own view) | orientation/check_page, check_punic_ch1; parts/chapter_walk | |
| SR-03 Current map is a modern topo map | consistency | | that it reads well under the units |
| SR-04 Open wide, ease in slowly | consistency (Follow's ease); pages/chapter; tables/cowpens, tables/guilford-courthouse (2 s, then a 3 s zoom) | parts/chapter_walk | the first 10 s of the other battles |
| SR-05 Day pauses and summaries | consistency | | |
| SR-06 Arrows ahead of long moves | consistency; pages/lead_up (the arrow ahead of Greene) | the same at three sizes | |
| SR-07 Arrows just ahead of their unit | consistency; pages/lead_up (its length, no gap between legs) | the same at three sizes | |
| SR-08 Ships | consistency (naval) | | which ships a battle needs |
| SR-09 Credits behind the i button | consistency (every map credited); phone opened on each named page (no reconstruction box) | parts/all_small_screens (the i button ends with the credits) | |
| SR-10 Units move; the enemy shown | consistency (both sides on the map) | orientation/check_punic_battles, check_punic_siege | how well they move |
| SR-11 Symbols visible; moves smooth | consistency (70% strength); tables/cowpens and tables/guilford-courthouse (no jump over 8 px a frame in the deployments) | the same at three sizes | the other battles |
| SR-12 Reconstructed maps carry detail | | | yes (`tools/screenshots.py`) |
| SR-13 No reconstruction banner | | | yes (the player has none) |
| SR-14 Today's terrain labelled | | | yes (open the i panel) |
| SR-15 One main map on the menu | consistency | | |
| SR-16 Routes taken fade | consistency | orientation/check_punic_lifecycle | |
| SR-17 Events tied to units | consistency (warns) | | |
| SR-18 Follow camera | | orientation/pulse_check (no pulsing, SR-58) | that the zoom does not swing |
| SR-19 A scholarly history settles dates | | | yes, and the Opus audit |
| SR-20 Every time and place cross-checked | guard --frozen (no rating moves) | | yes: the Opus audit |
| SR-21 No `stated` or `high` without a source | consistency; pages/chapter (GRH44-46 low); guard --frozen | | that the source says so: the audit |
| SR-22 Rights | consistency (warns) | | the document |
| SR-23 The CSV files are master | export --check; consistency (rebuild) | tests/data/check_data.py (fails on main: Labels round trip, see the report) | |
| SR-24 Controls on phones, tablets, desktops | consistency (labels); phone opened on each named page (no box, a card, the map's room) | pages/standard (parts/all_options, all_small_screens, all_map_room) | |
| SR-25 No "Times are estimates" | consistency | | |
| SR-26 "Modern" | consistency | | |
| SR-27 Tactical battles share settings | consistency (presets) | | |
| SR-28 Orientation clashes by winner | consistency (orientation_rules) | orientation/check_page | |
| SR-29 Control of places, dated, sourced | consistency | orientation/check_page | |
| SR-30 Month by month, one stop | consistency | orientation/check_punic_ch1 | |
| SR-31 Reconstructed maps follow the clock | | orientation/check_punic_siege, check_med_ancient | |
| SR-32 Forces on the move, one symbol a side | consistency (movement_rules) | orientation/make_demo + check_page | |
| SR-33 Every movement meets an event | consistency (movement_rules, sea_land_rules) | orientation/check_page | |
| SR-34 Campaigns play in legs | pages/campaign, pages/sc_1781 (legs) | orientation/check_page (made-up campaign) | |
| SR-35 A gate at the end of every section | pages/chapter (gates, Next) | orientation/check_punic_ch1/ch2/ch3, check_punic_chain; parts/chapter_walk | |
| SR-36 A regional map under a battle | | tests/preview/check_preview.py --browser (the sea on the regional base) | the hand-off from region to field |
| SR-37 Boundaries of the time | lead-up formats (border_rules refusals) | parts/lead_up_borders, lead_up_borders_1780 | |
| SR-38 One look for every town | | | yes |
| SR-39 Crowded symbols on a ring | export --check (ring rules) | | |
| SR-40 Units fold into their higher unit | | | yes |
| SR-41 The hand-off between pages | tables/cowpens (the opening is the lead-up's View 4), tables/guilford-courthouse (the campaign's last view) | | the other battles |
| SR-42 Far places pinned to the edges | | | yes |
| SR-43 Dated routes after the battle | tables/guilford-courthouse (two routes, six parts, clear of the box; grow in 4 s) | | |
| SR-44 BCE at the sources' precision | | orientation/check_punic_page, check_punic_battles, check_punic_ch2_battles, check_punic_siege | |
| SR-45 The phase clock | | the same four | |
| SR-46 Fleets on sea lanes | consistency (sea_land_rules) | | |
| SR-47 Place names Ancient/Modern/Both | consistency (names index) | orientation/check_names_index_rules, check_med_ancient | |
| SR-48 Disputed ground, a dagger each | | orientation/check_punic_ch2, check_punic_ch3, check_punic_page | |
| SR-49 Ancient boundaries and regions | | orientation/check_med_ancient | that no line of today is drawn |
| SR-50 A chapter opens on the last one's map | | | yes |
| SR-51 The pace at each map's own scale | | orientation/pace_check | |
| SR-52 PRD and tracker kept current | | | the daily brief (not a program) |
| SR-53 Fleets never on land | consistency (naval_rules); bytes (naval_only) | check_preview.py --browser (the sea off the Carolinas, pixel by pixel) | |
| SR-54 The camera plan | consistency (camera_rules) | orientation/camera_check (sea battles) | |
| SR-55 Units enter and leave with a reason | consistency (lifecycle_rules) | orientation/check_punic_lifecycle --all | |
| SR-56 Routes follow the ground | consistency (route_ground_rules); campaign and sc_1781 formats (parts/campaign_routes, sc_routes, campaign_commanders: files) | parts/campaign_routes --browser, sc_routes --browser | |
| SR-57 Lines keep their order | | | yes (by eye, as the rule says) |
| SR-58 The calm camera | tables/cowpens, tables/guilford-courthouse (the camera moves only where planned; the clock stands while it moves), lead-up, campaign, sc_1781 (the clock stands while it moves); pages/map_switch (changing the map keeps a reader's view) | orientation/pulse_check --all; pages/map_switch on every page | |
| SR-59 A box on the side it is about | consistency | | |
| SR-60 "Battle ahead", not its result | consistency; pages/chapter (no clash drawn with its result) | parts/chapter_walk | |
| SR-61 A march keeps its line until a set point | consistency | orientation/check_punic_lifecycle | |
| SR-62 A frame changes side only when it faced about | export --check | orientation/side_check (reported only: started without --strict, it lists the flips and fails nothing) | |
| SR-63 A march passes its rows without stopping | lead-up, campaign, sc_1781 (no halt over 0.3 s while a force moves); guilford (no stop) | | the other pages |
| SR-64 The closing stop before a battle | | | yes |
| SR-65 One movement rate; quiet stretches faster | the five chapter pages (no halt, lengths); pages/chapter (Guilford within a quarter of Cowpens) | orientation/pace_report (reported only, every night) | the Punic pages' pace (pace_report only reports) |
| SR-66 Info boxes clear of what they point at | the five chapter pages (nothing under the box, no number on anything, every frame) | orientation/box_check (Punic pages: reported only, every night) | the Punic pages' boxes (box_check only reports) |
| SR-67 Lines grow and go | consistency; tables/guilford-courthouse (grow 4 s); pages/lead_up (Cornwallis's and Gates's lines grow, then fade in 1 s) | the same at three sizes; orientation/check_punic_lifecycle | |
| SR-68 Boxes: Full / Headlines / Off | | orientation/check_punic_chain --browser, check_punic_lifecycle | |
| SR-69 Levels follow the zoom | export --check; pages/standard (`standard_key_rows`: `levels.to` on a battle followed by the clock) | orientation/check_punic_battles, check_punic_siege; pages/standard (`standard_key`: the fold is into the nearest unit above, D-111) | |
| SR-70 One key; the front line | pages/standard (`standard_key_rows`) | pages/standard (`standard_key`: the key, its rows and the front line on a battle followed by the clock, D-114) | yes |
| SR-71 Sea battles open wide, then deploy | | orientation/camera_check (sea battles) | |
| SR-72 A chapter preview only from the chapter | bytes (every standard page as main; nothing links a preview); each chapter page's formats (the standard page has no views) | the five page checks opened alone; check_preview.py --browser | |
| SR-73 Cavalry and dragoons: one diagonal line; the word "Dragoon" where the sources say so; no horseshoe | consistency (branch_rules); chapter formats | pages/standard (dragoons), parts/chapter_sizes | which units the sources call dragoons |
| SR-74 The event buttons | pages/trenton_campaign (event_buttons: every numbered line lit in order, a press about a second, Back, a phone) | pages/chapter (event_buttons on the five Greene pages) | |
| SR-75 A number stands beside what its line names | pages/sc_1781 (parts/sc_numbers, format: each numbered line of South Carolina 1781 is tied to a mark near the place it names, none to a route) | parts/sc_numbers (the 31 numbers drawn within 40 px of their places, at three sizes) | every other page with numbered events; a name shown beside a symbol or place |

## Morgan's decisions held by the Greene chapter's checks

| Decisions | Fix | Held by |
|---|---|---|
| D-180..D-259 | Lead-up Fixes 1 to 9 | pages/lead_up (quick: beats, raids, marches, ease, ride, arrow, slow moves, box, length; full: three sizes, Back, parts/lead_up_*), parts/lead_up_files (files, quick), bytes (naval_only) |
| D-260..D-264 | Chapter Fix 10 | pages/chapter (formats), parts/chapter_walk |
| D-265..D-274 | Fix 11 | pages/campaign and pages/legs (quick; legs.walk, full), parts/campaign_views (files, quick) |
| D-275..D-282 | Fix 12, 12b | lead-up formats (parts/lead_up_view4 --format), parts/lead_up_view4 |
| D-283..D-290 | Fix 15 | parts/campaign_routes (files, quick) |
| D-291..D-300 | Fix 13 | pages/chapter (formats), parts/chapter_sizes |
| D-301..D-308 | Fix 14 | tables/cowpens |
| D-309..D-315 | Fix 15b | parts/sc_routes (files, quick) |
| D-316..D-324 | Fix 16 | pages/sc_1781 and pages/legs (quick; legs.walk and gates_walk, full), parts/sc_views (files, quick) |
| D-325..D-332 | Fix 18 | pages/campaign who() (Morgan, then Greene), pages/lead_up supply() (the two numbers 6), parts/campaign_commanders (files, quick) |
| D-333..D-341 | Fix 19 | tables/guilford-courthouse |
| D-342..D-348 | Fix 17 | pages/standard (formats, quick; parts/all_options, full) |
| D-349..D-362 | Fix 20 | parts/sc_numbers (quick and full), pages/chapter (side names, Stewart), guard (quoted text) |
| D-367..D-386 | Fix 21 | phone() in every quick run; parts/all_small_screens (full) |
| D-377..D-383 | Fix 21b | pages/chapter (historians' names), guard (quoted text) |
| D-376 | Fix 21c | phone() (the map's room); parts/all_map_room (full) |
| D-387..D-396 | Fix 22 | parts/chapter_scorecards (full) |
| D-397..D-405 | Fix 23 | the five page checks (lengths, gaps, the clock and the camera), pages/chapter (chain, speeds) |
