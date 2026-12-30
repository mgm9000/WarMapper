# The page checks, sorted (29 Dec 2026)

Every assertion in the programs under `tests/pages/` as `main` had them at 2a312be, for the move to check tables (`docs/testing.md`, "A new battle's checks"). Prompt 3 moved Cowpens and Guilford Courthouse, Prompt 4 the rest (29 Dec 2026): the programs named below are gone (they are in git, at 1283fca), and this is the record of what they asked. The list was made by a program that reads the code, so none is missing: 750 in all.

| Sorted as | Assertions |
|---|---|
| **any page**: any page could ask it, so it becomes a table row or is asked of every page | 483 |
| **its own**: one page's own, so it stays as code in `tests/pages/own/` | 207 |
| **drop**: a repeat, or out of date | 39 |
| starts one of the parts, or is a helper | 21 |

"Guards" gives a single decision only where the files name it; otherwise the range the program's own header gives.

## Where they went

| Program or part | Now |
|---|---|
| `cowpens.py`, `guilford.py` | `tables/cowpens.csv`, `tables/guilford-courthouse.csv` |
| `campaign.py`, `legs.py`, `parts/campaign_views`, `campaign_routes`, `campaign_commanders` | `tables/greene-carolina-campaign.csv`; `own/greene_carolina_campaign.py` (Morgan, then Greene; the opening paragraph and its link). The two route and number questions of `campaign_commanders` that are about the lead-up went to the lead-up |
| `sc_1781.py`, `parts/sc_views`, `sc_routes`, `sc_numbers` | `tables/greene-sc-1781.csv`; `own/greene_sc_1781.py` (what the sources say of the way; Coates and Burdell's; approved words) |
| `lead_up.py`, `parts/lead_up_files` | `tables/greene-lead-up-1780.csv`; `own/greene_lead_up_1780.py` (the two marches, the supply line, the fitted map, the audit's rows) |
| `parts/lead_up_borders`, `lead_up_borders_1780`, `lead_up_clock_names`, `lead_up_sc_name`, `lead_up_md_de`, `lead_up_view4` | still there, for what is measured on the drawn map; their questions of the files are rows |
| `trenton_campaign.py` | `tables/trenton.csv`, `trenton-lead-up-1776.csv`, `trenton-aftermath-1777.csv`, `chapters/trenton-campaign.csv`; `own/trenton_campaign.py` (the connection rule, the audit), `own/trenton_lead_up_1776.py` |
| `chapter.py`, `parts/chapter_walk`, `chapter_sizes`, `chapter_scorecards` | `tables/chapters/greene-southern-campaign.csv`; `own/greene_southern_campaign.py` (the scorecard's markup) |
| `event_buttons.py` | still there; every table's page is asked |

## To drop: approved

Morgan, 29 Dec 2026, on the exact list of 39: "Yes, in Prompt 4 (Recommended)". Each goes when its own page moves. No rule loses its guard.

| File | Line | What it asks | Why |
|---|---|---|---|
| `campaign.py` | 33 | leg settings | same settings asked by parts/campaign_views line 32 |
| `sc_1781.py` | 43 | leg settings | same settings asked by parts/sc_views line 30 |
| `parts/campaign_commanders.py` | 56 | the supply line is number 6 at two places | asked by parts/lead_up_view4 line 103, and as drawn by lead_up.py supply() |
| `parts/campaign_commanders.py` | 64 | what Fix 18 changed against main | --diff: only for the day of its pull request; nothing starts it |
| `parts/campaign_commanders.py` | 67 | what Fix 18 changed against main | --diff: only for the day of its pull request; nothing starts it |
| `parts/chapter_sizes.py` | 37 | unit sizes in the files | every one asked, with the same lists, by chapter.py formats() |
| `parts/chapter_sizes.py` | 42 | unit sizes in the files | every one asked, with the same lists, by chapter.py formats() |
| `parts/chapter_sizes.py` | 43 | unit sizes in the files | every one asked, with the same lists, by chapter.py formats() |
| `parts/chapter_sizes.py` | 44 | unit sizes in the files | every one asked, with the same lists, by chapter.py formats() |
| `parts/chapter_sizes.py` | 45 | unit sizes in the files | every one asked, with the same lists, by chapter.py formats() |
| `parts/chapter_sizes.py` | 47 | unit sizes in the files | every one asked, with the same lists, by chapter.py formats() |
| `parts/chapter_sizes.py` | 50 | unit sizes in the files | every one asked, with the same lists, by chapter.py formats() |
| `parts/chapter_sizes.py` | 51 | unit sizes in the files | every one asked, with the same lists, by chapter.py formats() |
| `parts/chapter_sizes.py` | 54 | unit sizes in the files | every one asked, with the same lists, by chapter.py formats() |
| `parts/chapter_sizes.py` | 55 | unit sizes in the files | every one asked, with the same lists, by chapter.py formats() |
| `parts/chapter_walk.py` | 60 | order, links, gates, presenter in the files | every one asked by chapter.py formats() |
| `parts/chapter_walk.py` | 64 | order, links, gates, presenter in the files | every one asked by chapter.py formats() |
| `parts/chapter_walk.py` | 68 | order, links, gates, presenter in the files | every one asked by chapter.py formats() |
| `parts/chapter_walk.py` | 70 | order, links, gates, presenter in the files | every one asked by chapter.py formats() |
| `parts/chapter_walk.py` | 72 | order, links, gates, presenter in the files | every one asked by chapter.py formats() |
| `parts/chapter_walk.py` | 73 | order, links, gates, presenter in the files | every one asked by chapter.py formats() |
| `parts/chapter_walk.py` | 74 | order, links, gates, presenter in the files | every one asked by chapter.py formats() |
| `parts/chapter_walk.py` | 75 | order, links, gates, presenter in the files | every one asked by chapter.py formats() |
| `parts/chapter_walk.py` | 76 | order, links, gates, presenter in the files | every one asked by chapter.py formats() |
| `parts/chapter_walk.py` | 85 | gates and start page in the files | every one asked by chapter.py formats() |
| `parts/chapter_walk.py` | 86 | gates and start page in the files | every one asked by chapter.py formats() |
| `parts/chapter_walk.py` | 93 | gates and start page in the files | every one asked by chapter.py formats() |
| `parts/chapter_walk.py` | 97 | gates and start page in the files | every one asked by chapter.py formats() |
| `parts/lead_up_borders.py` | 81 | sc-1775.geojson as on main | the same line is in parts/lead_up_borders_1780 (line 86); both run every time |
| `parts/lead_up_sc_name.py` | 51 | name_leader, label_side | never runs: it waits for the page to have no battle.json, and it has one; the name and the label are asked as drawn, below |
| `parts/lead_up_sc_name.py` | 52 | name_leader, label_side | never runs: it waits for the page to have no battle.json, and it has one; the name and the label are asked as drawn, below |
| `parts/lead_up_view4.py` | 82 | gates in the chapter file | asked by chapter.py formats() |
| `parts/lead_up_view4.py` | 85 | gates in the chapter file | asked by chapter.py formats() |
| `parts/sc_numbers.py` | 82 | side names and "Stuart" in the files | every one asked, with the same list of names, by chapter.py formats() |
| `parts/sc_numbers.py` | 85 | side names and "Stuart" in the files | every one asked, with the same list of names, by chapter.py formats() |
| `parts/sc_numbers.py` | 86 | side names and "Stuart" in the files | every one asked, with the same list of names, by chapter.py formats() |
| `parts/sc_numbers.py` | 93 | side names and "Stuart" in the files | every one asked, with the same list of names, by chapter.py formats() |
| `parts/sc_routes.py` | 78 | what Fix 15b changed against main | --diff: only for the day of its pull request; nothing starts it |
| `parts/sc_routes.py` | 81 | what Fix 15b changed against main | --diff: only for the day of its pull request; nothing starts it |

## Per file

| File | Any page | Its own | Drop | Starts a part |
|---|---|---|---|---|
| `lead_up.py` | 46 | 40 | 0 | 6 |
| `cowpens.py` (moved) | 65 | 0 | 0 | 0 |
| `campaign.py` | 7 | 20 | 1 | 4 |
| `guilford.py` (moved) | 58 | 0 | 0 | 0 |
| `sc_1781.py` | 23 | 5 | 1 | 5 |
| `trenton_campaign.py` | 29 | 14 | 0 | 0 |
| `chapter.py` | 42 | 8 | 0 | 3 |
| `legs.py` | 16 | 0 | 0 | 0 |
| `event_buttons.py` | 12 | 0 | 0 | 0 |
| `parts/all_map_room.py` | 12 | 0 | 0 | 0 |
| `parts/all_options.py` | 27 | 0 | 0 | 0 |
| `parts/all_small_screens.py` | 15 | 0 | 0 | 0 |
| `parts/campaign_commanders.py` | 0 | 10 | 3 | 1 |
| `parts/campaign_routes.py` | 10 | 5 | 0 | 1 |
| `parts/campaign_views.py` | 9 | 1 | 0 | 0 |
| `parts/chapter_scorecards.py` | 9 | 2 | 0 | 0 |
| `parts/chapter_sizes.py` | 11 | 0 | 10 | 0 |
| `parts/chapter_walk.py` | 27 | 0 | 13 | 0 |
| `parts/lead_up_borders.py` | 4 | 10 | 1 | 0 |
| `parts/lead_up_borders_1780.py` | 4 | 14 | 0 | 0 |
| `parts/lead_up_clock_names.py` | 7 | 8 | 0 | 0 |
| `parts/lead_up_files.py` | 11 | 6 | 0 | 0 |
| `parts/lead_up_md_de.py` | 2 | 11 | 0 | 0 |
| `parts/lead_up_sc_name.py` | 2 | 12 | 2 | 0 |
| `parts/lead_up_view4.py` | 11 | 22 | 2 | 0 |
| `parts/sc_numbers.py` | 10 | 8 | 4 | 0 |
| `parts/sc_routes.py` | 6 | 11 | 2 | 1 |
| `parts/sc_views.py` | 8 | 0 | 0 | 0 |

## Every one

Lines are those of 2a312be.

| File | Lines | How many | Sorted as | What it asks | Guards |
|---|---|---|---|---|---|
| `cowpens.py` | 43 | 1 | any page | has a box of events | SR-72 |
| `cowpens.py` | 46 | 1 | any page | map label | D-257 |
| `cowpens.py` | 48 | 1 | any page | approved lines | D-301 |
| `cowpens.py` | 50 | 1 | any page | lines tied and sourced | D-301, SR-17 |
| `cowpens.py` | 51 | 1 | any page | opening forces | D-302 |
| `cowpens.py` | 54-56 | 3 | any page | opening forces stand on their rows, rated and dated as there | D-302, SR-21 |
| `cowpens.py` | 57-59 | 2 | any page | opening posts | D-302 |
| `cowpens.py` | 60 | 1 | any page | opening window | D-302, SR-41 |
| `cowpens.py` | 61 | 1 | any page | settings | D-400 |
| `cowpens.py` | 62 | 1 | any page | page alone has no box | SR-72 |
| `cowpens.py` | 72-84 | 12 | any page | exporter refuses | Fix 14, SR-23 |
| `cowpens.py` | 91-93 | 3 | any page | opening as drawn | D-302 |
| `cowpens.py` | 96-99 | 4 | any page | opening clear of box, buttons, edges | SR-66 |
| `cowpens.py` | 100 | 1 | any page | box type size | Fix 14 |
| `cowpens.py` | 101 | 1 | any page | no page errors |  |
| `cowpens.py` | 110-112 | 3 | any page | opening 2 s, zoom 3 s | SR-04, D-301..D-308 |
| `cowpens.py` | 114-115 | 2 | any page | camera moves; clock waits | SR-58, D-303 |
| `cowpens.py` | 119-124 | 4 | any page | numbers on, in time, lit, growing | D-301..D-308 |
| `cowpens.py` | 128-132 | 4 | any page | approach | D-304 |
| `cowpens.py` | 135-144 | 4 | any page | deployment, px a frame | D-305, SR-11 |
| `cowpens.py` | 146 | 1 | any page | the end | D-301..D-308 |
| `cowpens.py` | 147 | 1 | any page | page length | D-403 |
| `cowpens.py` | 155 | 1 | any page | no page errors |  |
| `cowpens.py` | 168-175 | 3 | any page | presenter mode | Fix 14 |
| `cowpens.py` | 178 | 1 | any page | Back | D-301..D-308 |
| `cowpens.py` | 181 | 1 | any page | Start over | Fix 14 |
| `cowpens.py` | 184 | 1 | any page | a link opens on the opening | Fix 14 |
| `cowpens.py` | 190-193 | 4 | any page | jump, drag, + button | SR-58 |
| `cowpens.py` | 196 | 1 | any page | page alone | SR-72 |
| `guilford.py` | 41 | 1 | any page | has a box of events | SR-72 |
| `guilford.py` | 43 | 1 | any page | approved lines | D-333 |
| `guilford.py` | 45 | 1 | any page | lines tied and sourced | D-333, SR-17 |
| `guilford.py` | 46 | 1 | any page | opening window | D-334, SR-41 |
| `guilford.py` | 47-50 | 2 | any page | opening forces | D-334, SR-41 |
| `guilford.py` | 51 | 1 | any page | gates | SR-35 |
| `guilford.py` | 52-53 | 2 | any page | settings | D-398, D-402 |
| `guilford.py` | 54 | 1 | any page | page alone has no box | SR-72 |
| `guilford.py` | 63-79 | 16 | any page | exporter refuses | Fix 19, SR-23 |
| `guilford.py` | 85 | 1 | any page | the end; Back | D-333..D-341 |
| `guilford.py` | 87 | 1 | any page | gate at the end | SR-35 |
| `guilford.py` | 89-90 | 2 | any page | routes after the battle | SR-43, SR-66 |
| `guilford.py` | 96-97 | 2 | any page | opening 2 s, zoom 3 s | SR-04, D-335 |
| `guilford.py` | 99-100 | 2 | any page | camera moves; clock waits | SR-58, D-335 |
| `guilford.py` | 107 | 1 | any page | the clock never stops | SR-63 |
| `guilford.py` | 115 | 1 | any page | px a frame | SR-11, D-399 |
| `guilford.py` | 117-119 | 3 | any page | deployment | D-337 |
| `guilford.py` | 121 | 1 | any page | gone by | D-338 |
| `guilford.py` | 125-130 | 4 | any page | numbers on, in time, lit, growing | D-333..D-341 |
| `guilford.py` | 133 | 1 | any page | number gaps | D-404 |
| `guilford.py` | 134 | 1 | any page | page length | D-403 |
| `guilford.py` | 141 | 1 | any page | opening as drawn | D-334 |
| `guilford.py` | 142 | 1 | any page | box type size, fits | SR-66 |
| `guilford.py` | 144 | 1 | any page | box width | D-423 |
| `guilford.py` | 155 | 1 | any page | no page errors |  |
| `guilford.py` | 168-174 | 2 | any page | presenter mode | Fix 19 |
| `guilford.py` | 176-177 | 2 | any page | Start over | Fix 19 |
| `guilford.py` | 180 | 1 | any page | a link opens on the opening | Fix 19 |
| `guilford.py` | 182-184 | 2 | any page | jump, drag | SR-58 |
| `guilford.py` | 186 | 1 | any page | page alone | SR-72 |
| `legs.py` | 21-36 | 9 | any page | legs: numbers, lines, box, length | D-266..D-274, D-316..D-324, D-401, SR-58, SR-65 |
| `legs.py` | 58-68 | 7 | any page | legs: presenter, Back, pane, phone, alone | D-266..D-274 |
| `event_buttons.py` | all | 12 | any page | event buttons | D-498, SR-74 |
| `campaign.py` | 33 | 1 | drop | leg settings | D-401 |
| `campaign.py` | 35-36 | 2 | any page | approved lines (opening paragraph) | D-171 |
| `campaign.py` | 37-39 | 3 | starts a part | runs a part |  |
| `campaign.py` | 52 | 1 | its own | Morgan until 30 Jan, then Greene | D-325..D-332 |
| `campaign.py` | 54-55 | 2 | its own | "Cowpens" named, clear of the box | D-325..D-332 |
| `campaign.py` | 66-67 | 2 | any page | paragraph read before number 1 | D-171 |
| `campaign.py` | 82-111 | 15 | its own | the link to the full battle | D-171 |
| `campaign.py` | 115-125 | 3 | any page | no page errors |  |
| `campaign.py` | 132-134 | 2 | its own | Morgan until 30 Jan, then Greene | D-325..D-332 |
| `campaign.py` | 135 | 1 | starts a part | runs a part |  |
| `sc_1781.py` | 29-36 | 5 | its own | words Morgan approved | D-141, D-358, D-359, D-447..D-449 |
| `sc_1781.py` | 43 | 1 | drop | leg settings | D-401 |
| `sc_1781.py` | 44-46 | 3 | starts a part | runs a part |  |
| `sc_1781.py` | 52 | 2 | any page | steps of the bar | D-316 |
| `sc_1781.py` | 62-81 | 16 | any page | gates inside a page | D-316..D-324, SR-35 |
| `sc_1781.py` | 85-95 | 5 | any page | gates; no page errors | SR-35 |
| `sc_1781.py` | 98-99 | 2 | starts a part | runs a part |  |
| `lead_up.py` | 50-54 | 4 | its own | dates and rating of audit rows | D-445, D-446 |
| `lead_up.py` | 61-66 | 4 | its own | the spur to Richmond | D-457 |
| `lead_up.py` | 82-91 | 5 | its own | how sure the seaboard roads are | D-256 |
| `lead_up.py` | 97 | 1 | any page | approved lines (kind) | D-282 |
| `lead_up.py` | 105-106 | 2 | its own | the arrow at Ninety Six | D-195 |
| `lead_up.py` | 116-119 | 4 | starts a part | runs a part |  |
| `lead_up.py` | 120 | 1 | any page | gates | D-276 |
| `lead_up.py` | 130-135 | 2 | any page | the lit line is in view | D-235..D-250 |
| `lead_up.py` | 141-142 | 2 | any page | slow move after the last number | D-222..D-234 |
| `lead_up.py` | 154-159 | 4 | any page | numbers and raids on their beats | D-223 |
| `lead_up.py` | 164-177 | 8 | its own | Cornwallis's and Gates's marches in View 2 | D-235..D-250, SR-67 |
| `lead_up.py` | 178-185 | 4 | any page | arrow ahead | D-235..D-250, SR-06, SR-07 |
| `lead_up.py` | 190 | 1 | any page | plan arrows with their numbers | D-222..D-229 |
| `lead_up.py` | 193 | 1 | any page | leader lines | 23 Dec 2026 |
| `lead_up.py` | 200-211 | 11 | any page | each view at its end | D-222..D-234, SR-66 |
| `lead_up.py` | 218-226 | 6 | its own | the supply line, number 6 twice | D-325..D-332 |
| `lead_up.py` | 238-241 | 4 | any page | Back through the views | D-222..D-229, D-235..D-250 |
| `lead_up.py` | 243 | 1 | its own | Gates and Cornwallis after Back | D-235..D-250 |
| `lead_up.py` | 245-250 | 2 | any page | a drag moves the map | D-222..D-229 |
| `lead_up.py` | 251 | 1 | any page | no page errors |  |
| `lead_up.py` | 258-288 | 9 | any page | camera, beats, ride, length | D-223, D-231, D-236, D-237, D-403, SR-58 |
| `lead_up.py` | 299-329 | 10 | its own | the fitted 1776 map | D-258, D-426 |
| `lead_up.py` | 333 | 1 | any page | no page errors |  |
| `lead_up.py` | 337 | 1 | starts a part | runs a part |  |
| `lead_up.py` | 343-348 | 2 | any page | no page errors |  |
| `lead_up.py` | 359 | 1 | starts a part | runs a part |  |
| `trenton_campaign.py` | 33-36 | 3 | any page | chapter order and steps | D-476, SR-35 |
| `trenton_campaign.py` | 41 | 1 | its own | the chapter's forces are on no other page | SR-72 |
| `trenton_campaign.py` | 55-62 | 4 | any page | published: links, no preview | D-520, D-521 |
| `trenton_campaign.py` | 70-80 | 6 | its own | the connection rule still bites | SR-33 |
| `trenton_campaign.py` | 89-96 | 3 | its own | audit of rows | D-490..D-492 |
| `trenton_campaign.py` | 105 | 1 | any page | number times | D-497 |
| `trenton_campaign.py` | 113-115 | 2 | its own | "Trenton" written once | D-496 |
| `trenton_campaign.py` | 124-125 | 2 | its own | the plan in two columns | D-492 |
| `trenton_campaign.py` | 126 | 1 | any page | no page errors |  |
| `trenton_campaign.py` | 138-148 | 7 | any page | a view: camera, numbers, box, length | D-476, SR-58, SR-66 |
| `trenton_campaign.py` | 156-167 | 8 | any page | the battle: numbers, gaps, length, box | D-476, SR-58, SR-66 |
| `trenton_campaign.py` | 178-189 | 5 | any page | Next and Back through the chapter | SR-35 |
| `chapter.py` | 57-76 | 11 | any page | chapter: order, links, gates, presenter | D-260..D-264, D-171, SR-35 |
| `chapter.py` | 79-81 | 2 | any page | chapter start page | D-264 |
| `chapter.py` | 86-95 | 6 | any page | unit sizes | D-291..D-300, SR-73 |
| `chapter.py` | 97-98 | 2 | any page | unit sizes (group symbols) | D-292, D-293 |
| `chapter.py` | 101 | 2 | its own | GRH44 to GRH46 low | SR-21 |
| `chapter.py` | 104-110 | 4 | its own | side names and Stewart | D-349..D-362 |
| `chapter.py` | 114 | 1 | any page | no draft words | D-429 |
| `chapter.py` | 120-122 | 2 | any page | no historian's name in a sentence | D-377..D-383 |
| `chapter.py` | 146-147 | 2 | its own | the chain 600 s; two battles at one speed | D-399, D-401 |
| `chapter.py` | 172-186 | 8 | any page | published: course page, no preview | 22 Dec 2026 |
| `chapter.py` | 197-216 | 10 | any page | course page in the browser | 22 Dec 2026 |
| `chapter.py` | 231-233 | 3 | starts a part | runs a part |  |
| `parts/all_map_room.py` | all | 12 | any page | the map fills its room; the box and the text | D-376, D-423 |
| `parts/all_options.py` | all | 27 | any page | one Options button | D-342..D-348, D-430, SR-24 |
| `parts/all_small_screens.py` | all | 15 | any page | small screens and sources | D-367..D-386, SR-09, SR-24 |
| `parts/campaign_commanders.py` | 32-39 | 4 | its own | the exporter and format refuse a bad split or tie | D-325..D-332 |
| `parts/campaign_commanders.py` | 43 | 1 | starts a part | the helper itself |  |
| `parts/campaign_commanders.py` | 45-52 | 4 | its own | Cornwallis by the Nation Ford road | D-325..D-332, SR-56 |
| `parts/campaign_commanders.py` | 55 | 1 | its own | no note says "straight" | D-325..D-332 |
| `parts/campaign_commanders.py` | 56 | 1 | drop | the supply line is number 6 at two places | D-325..D-332 |
| `parts/campaign_commanders.py` | 57 | 1 | its own | the page alone does not carry the split | SR-72 |
| `parts/campaign_commanders.py` | 64-67 | 2 | drop | what Fix 18 changed against main |  |
| `parts/campaign_routes.py` | 68 | 1 | starts a part | the helper itself |  |
| `parts/campaign_routes.py` | 79-88 | 7 | any page | routes: low, with method and basis, ends on their rows | D-283..D-290, SR-56 |
| `parts/campaign_routes.py` | 90 | 1 | its own | route lengths as reported | D-283..D-290 |
| `parts/campaign_routes.py` | 92-100 | 2 | any page | no march over 40 km a day; rivers crossed at roads | SR-56 |
| `parts/campaign_routes.py` | 101-105 | 4 | its own | the 30 moves of the campaign | D-283..D-290 |
| `parts/campaign_routes.py` | 118 | 1 | any page | no page errors |  |
| `parts/campaign_views.py` | 27-32 | 3 | any page | legs: views, numbers, settings | D-266, D-401 |
| `parts/campaign_views.py` | 34 | 1 | any page | page alone has no views | SR-72 |
| `parts/campaign_views.py` | 35 | 1 | its own | no reading-time rule on the campaign | D-265..D-274 |
| `parts/campaign_views.py` | 37 | 1 | any page | views meet the format | SR-23 |
| `parts/campaign_views.py` | 39-50 | 3 | any page | exporter refuses | SR-23 |
| `parts/campaign_views.py` | 57 | 1 | any page | no other page carries the options | SR-72 |
| `parts/chapter_scorecards.py` | 54-56 | 2 | its own | the scorecard wrapper in the player | D-387..D-396 |
| `parts/chapter_scorecards.py` | 107-134 | 9 | any page | scorecards fit their pane | D-387..D-396 |
| `parts/chapter_sizes.py` | 37-55 | 10 | drop | unit sizes in the files | D-291..D-300 |
| `parts/chapter_sizes.py` | 78-82 | 2 | any page | no page errors; Militia fits its frame | D-291..D-300 |
| `parts/chapter_sizes.py` | 86-90 | 2 | any page | size marks as drawn | D-291..D-300 |
| `parts/chapter_sizes.py` | 99-103 | 4 | any page | Militia frames as drawn | D-291..D-300 |
| `parts/chapter_sizes.py` | 91 | 1 | any page | the key | D-114 |
| `parts/chapter_sizes.py` | 94 | 1 | any page | size marks as drawn | D-291..D-300 |
| `parts/chapter_sizes.py` | 106 | 1 | any page | the key | D-114 |
| `parts/chapter_walk.py` | 60-76 | 9 | drop | order, links, gates, presenter in the files | D-260..D-264 |
| `parts/chapter_walk.py` | 79 | 1 | any page | chapter key settings | D-114 |
| `parts/chapter_walk.py` | 85-97 | 4 | drop | gates and start page in the files | D-264, SR-35 |
| `parts/chapter_walk.py` | 144-220 | 26 | any page | Next and Back through the chapter | D-260..D-264, D-171, SR-02, SR-04, SR-35 |
| `parts/lead_up_borders.py` | 62-63 | 2 | its own | border style of the lead-up | D-243..D-255 |
| `parts/lead_up_borders.py` | 67-70 | 2 | any page | border rules refuse | SR-37 |
| `parts/lead_up_borders.py` | 78 | 1 | any page | no other page carries the options | SR-72 |
| `parts/lead_up_borders.py` | 81 | 1 | drop | sc-1775.geojson as on main | D-243..D-255 |
| `parts/lead_up_borders.py` | 108 | 1 | any page | no page errors |  |
| `parts/lead_up_borders.py` | 116-134 | 8 | its own | the colony lines, as drawn | D-243..D-255, SR-37 |
| `parts/lead_up_borders_1780.py` | 80-84 | 3 | any page | border rules refuse | SR-37 |
| `parts/lead_up_borders_1780.py` | 86-95 | 3 | its own | the map files keep their lines | D-243..D-255, D-256 |
| `parts/lead_up_borders_1780.py` | 122 | 1 | any page | no page errors |  |
| `parts/lead_up_borders_1780.py` | 130-155 | 9 | its own | the colony lines of 1780, as drawn | D-249..D-255, SR-37 |
| `parts/lead_up_borders_1780.py` | 194-196 | 2 | its own | the seam at 77 W | D-243..D-255 |
| `parts/lead_up_clock_names.py` | 58-66 | 7 | any page | the clock card | D-180..D-259 |
| `parts/lead_up_clock_names.py` | 80-103 | 8 | its own | colony names where the view puts them | D-222..D-229 |
| `parts/lead_up_files.py` | 35-46 | 4 | any page | exporter refuses | SR-23 |
| `parts/lead_up_files.py` | 54 | 1 | any page | no other page carries the options | SR-72 |
| `parts/lead_up_files.py` | 64-74 | 4 | its own | "13 of 18" is true, in Morgan's words | D-230..D-234 |
| `parts/lead_up_files.py` | 78-79 | 2 | any page | settings | D-231 |
| `parts/lead_up_files.py` | 83-85 | 2 | its own | places of View 3; Savannah | D-233, D-249 |
| `parts/lead_up_files.py` | 98 | 1 | any page | settings | D-235..D-250 |
| `parts/lead_up_files.py` | 105-110 | 2 | any page | exporter refuses | SR-23 |
| `parts/lead_up_files.py` | 117 | 1 | any page | no other page carries the options | SR-72 |
| `parts/lead_up_md_de.py` | 73-78 | 4 | its own | MD and DE placed; View 1 words | 23 Dec 2026 |
| `parts/lead_up_md_de.py` | 87 | 1 | any page | exporter refuses | SR-23 |
| `parts/lead_up_md_de.py` | 91 | 1 | any page | no other page carries the options | SR-72 |
| `parts/lead_up_md_de.py` | 97-125 | 7 | its own | MD and DE as drawn | 23 Dec 2026 |
| `parts/lead_up_sc_name.py` | 51-52 | 2 | drop | name_leader, label_side | D-256..D-259 |
| `parts/lead_up_sc_name.py` | 74 | 1 | any page | no page errors |  |
| `parts/lead_up_sc_name.py` | 77-87 | 7 | its own | SOUTH CAROLINA inside its borders | D-256..D-259 |
| `parts/lead_up_sc_name.py` | 102 | 1 | any page | no page errors |  |
| `parts/lead_up_sc_name.py` | 104-111 | 5 | its own | Cornwallis's label clear of events | D-259 |
| `parts/lead_up_view4.py` | 64-78 | 8 | its own | Greene's own track on View 4 | D-275..D-282 |
| `parts/lead_up_view4.py` | 82-85 | 2 | drop | gates in the chapter file | D-276 |
| `parts/lead_up_view4.py` | 87-90 | 2 | its own | Gate 0 stays in the sheets | D-276 |
| `parts/lead_up_view4.py` | 98 | 1 | any page | exporter refuses | SR-23 |
| `parts/lead_up_view4.py` | 102-103 | 2 | any page | approved lines | D-275..D-282, D-325..D-332 |
| `parts/lead_up_view4.py` | 105 | 1 | any page | approved lines (kind plain) | D-282 |
| `parts/lead_up_view4.py` | 133-151 | 11 | its own | View 4 as drawn | D-275..D-282, D-325..D-332 |
| `parts/lead_up_view4.py` | 152-156 | 4 | any page | steps, Next | D-276 |
| `parts/lead_up_view4.py` | 161 | 1 | its own | Greene HQ on Views 1 and 3 | D-275 |
| `parts/lead_up_view4.py` | 166-187 | 3 | any page | Next and presenter into the next page | SR-35 |
| `parts/sc_numbers.py` | 64-72 | 5 | any page | numbers tied near their places | D-349..D-362, SR-75 |
| `parts/sc_numbers.py` | 74-78 | 4 | its own | no Coates; Burdell's label | D-349..D-362 |
| `parts/sc_numbers.py` | 82-93 | 4 | drop | side names and "Stuart" in the files | D-350, D-351 |
| `parts/sc_numbers.py` | 95 | 1 | its own | four lines read Stewart | D-351 |
| `parts/sc_numbers.py` | 115 | 1 | any page | no page errors |  |
| `parts/sc_numbers.py` | 127-140 | 4 | any page | numbers drawn near their places | D-349..D-362, SR-75 |
| `parts/sc_numbers.py` | 149-154 | 3 | its own | Burdell's lit on 8.4; no Coates | D-349..D-362 |
| `parts/sc_routes.py` | 38 | 1 | starts a part | the helper itself |  |
| `parts/sc_routes.py` | 51-59 | 5 | any page | routes: low, with method and basis, ends on their rows | D-309..D-315, SR-56 |
| `parts/sc_routes.py` | 60-73 | 11 | its own | what the sources say of the way | D-309..D-315, SR-56 |
| `parts/sc_routes.py` | 78-81 | 2 | drop | what Fix 15b changed against main |  |
| `parts/sc_routes.py` | 93 | 1 | any page | no page errors |  |
| `parts/sc_views.py` | all | 8 | any page | legs: views, numbers, settings, gates | D-316..D-324, D-401, SR-72 |

## Found on the way

- `parts/campaign_commanders.py` line 39 asks two things with "or": it passes if the format refuses only one of them. When it moves, ask both.
- `parts/chapter_walk.py` line 168 has a half that can never be true (`... and False`).
- The old Cowpens program counted the camera's moves but not when they came: a camera moved from 07:57 to 07:30 passed it. The table names the moment.
- Cowpens's box is 123 px too long at 1280x720, so it scrolls. Only Guilford's program ever asked that (its table's `box` row does now); Cowpens has no such row until Morgan decides.
