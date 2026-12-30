# Retired checks (21 Dec 2026, the check diet)

Kept so that nothing is lost. No run starts them (`tests/run_quick.py` and `tests/run_full.py` do not look in this folder), and they are not kept up to date: several compare the files with "main as the fix found it" and fail on today's `main` for that reason alone. Each line says what the check guarded and what guards it now (`docs/rule-check-map.md` has the whole map).

- `check_fix14.py` (Cowpens opens wide, zooms in, a box of key events; D-301..D-308): merged into `tests/pages/cowpens.py` whole, its walk included; its comparison with Fix 14's start (`154fb03`) is dropped.
- `check_fix19.py` (Guilford plays like Cowpens; D-333..D-341, D-404): merged into `tests/pages/guilford.py` whole; its comparison with Fix 19's start (`ef4d4d7`) is dropped.
- `check_fix20.py` (failed on main: it counted the rows of Chapter display as Fix 20 left them). Its rules are kept: the 31 numbers tied near their places, Coates, Burdell's (`tests/pages/parts/sc_numbers.py`, run by `tests/pages/sc_1781.py`); "Hessian and British" and "Stewart" (`tests/pages/chapter.py`); quoted text unchanged (`tests/pages/data_guard.py`, against origin/main).
- `check_fix21.py` (failed on main: stopped by its 40-minute limit, and it compared every page's text letter for letter with Fix 21's start, `7eb4870`). Its rules are kept: no source lines and no reconstruction box on a small screen, the i button's "Sources for this page", where a small screen begins (`tests/pages/parts/all_small_screens.py`, full tier; a phone opened on each page in the quick tier, `tests/pages/common.py` phone()).
- `check_fix21b.py` (failed on main: every file compared with Fix 21b's start, `0ad4b00`). Its rule is kept: no historian's name in a sentence of the chapter (`tests/pages/chapter.py`); quoted text unchanged (`tests/pages/data_guard.py`).
- `check_fix21c.py` (failed on main for the same reason: pages drawn as `0ad4b00` drew them). Its rules are kept: the map fills its room at four sizes, the box as wide with the text hidden, nothing under it (`tests/pages/parts/all_map_room.py`, full tier; the room on a phone in every quick run).
- `check_fix22.py` (failed on main: it asked that the lead-up's file differ from main's in exactly one number). Its rules are kept: every scorecard fits its pane (`tests/pages/parts/chapter_scorecards.py`, full tier).
- `check_fix23.py` (the chain in 10 minutes, Guilford at Cowpens's speed; D-397..D-405): merged into `tests/pages/chapter.py` (the chain, the speeds) and the five page checks (their lengths, number gaps, the clock and the camera); its frame-by-frame comparison with main is `tests/pages/standard.py` frames(), full tier, run when `app/` changed.

## Where the page programs named below went (29 Dec 2026)

`tests/pages/lead_up.py`, `campaign.py`, `sc_1781.py`, `trenton_campaign.py`, `chapter.py`, `legs.py`, and the parts `lead_up_files`, `campaign_*`, `sc_*` and `chapter_*`, are gone: what they asked is in the check tables (`tests/pages/tables/`) and in `tests/pages/own/` (`docs/testing.md`, "A new battle's checks"). They are in git, at 1283fca.

## Retired 23 Dec 2026: six walks that timed the page on the machine's clock

They read short timings (a 2 s beat, a 0.5 s fade) off the clock on the wall, so on GitHub's machines they failed on `main`, on other legs and beats from run to run. What each asked is asked now on the page's own clock, 80 ms a frame; what each asked of the files is a part of its own, run in the quick tier. They were written for `tests/pages/parts/` and look for their neighbours there.

- `lead_up_beats.py` (Lead-up Fix 5; D-222..D-229): `tests/pages/lead_up.py`, `judge()` (beats, camera), `moves()` (raids, the line to Winnsboro, plan arrows, slow moves), `ends()` (nothing under the box, Savannah, the colony names, no gate), `back()` (Back; View 4 dragged); files: `parts/lead_up_files.py`.
- `lead_up_view3.py` (Lead-up Fix 6; D-230..D-234): `tests/pages/lead_up.py`, `judge()` (the ride), `moves()` (the slow move), `ends()` (View 2's box and line 5, number 8, the names kept), `back()`; files: `parts/lead_up_files.py`.
- `lead_up_moves.py` (Lead-up Fixes 7, 7b; D-235..D-250): `tests/pages/lead_up.py`, `moves()` (Cornwallis's and Gates's marches and lines, the arrow ahead of Greene, the lit line in view), `judge()` (no halt, the numbers' size), `back()`; files: `parts/lead_up_files.py`.
- `campaign_legs.py` (Fix 11; D-265..D-274): `tests/pages/legs.py`, `judge()` and `walk()`; files: `parts/campaign_views.py`.
- `sc_legs.py` (Fix 16; D-316..D-324): `tests/pages/legs.py`, `judge()` and `walk()`; `tests/pages/sc_1781.py`, `gates_walk()` and `bar()`; files: `parts/sc_views.py`.
- `campaign_commanders.py`, its browser walk (Fix 18; D-325..D-332): `tests/pages/campaign.py`, `who()` and `full()`; `tests/pages/lead_up.py`, `supply()`; its file checks stay in `parts/campaign_commanders.py`.
