# How WarMapper is checked (21 Dec 2026, the check diet; 28 Dec 2026, what runs when)

Every standing rule is guarded by a check a program runs, or, where none can be, by a person's look; `docs/rule-check-map.md` says which, rule by rule. The checks run in two tiers.

## The quick tier: every fix session

```
python3 tests/run_quick.py --pages <the pages this fix touched>
python3 tests/run_quick.py --pages chapter                      # the five pages of the HIST 340 Greene chapter
python3 tests/run_quick.py --pages cowpens --frozen positions   # a fix of words, pace, camera or boxes: no place, time, route or rating may move
```

One command, one browser, one check at a time. It runs:

1. `tools/export_battles.py --check`: every battle file meets the format and every CSV file its schema (SR-23); every reconstructed map has its ready-made relief, no older than its settings and the relief code (`tools/make_relief.py --check`); every page has its status, and `catalog.json` and `docs/page-index.md` are what the data gives.
2. `tools/consistency_check.py --against origin/main`: every battle rebuilt from the CSV files; the shared rules a program can check; what changed since main.
3. `tests/preview/check_preview.py --against origin/main`: every page the fix did not touch is byte for byte main's, and nothing links to a preview.
4. `tests/pages/data_guard.py`: no quoted text and no source's wording changed; with `--frozen positions`, no place, time, route, method, confidence or precision moved.
5. The checks of the checks (`tests/data/`: nothing left out of the full tier, the selector picks what a change can affect, a change file with a wrong line writes nothing) and what every page check asks of the files alone (`tests/pages/formats.py`).
6. Each named page's regression check, quick tier (`tests/pages/<page>.py`): its rows and settings without a browser, the page played through once from the chapter at 1440x900 on the page's own clock, and opened on a phone (390x844). When any of the chapter's pages is named, the chapter's own rules and the chain's length too (`tests/pages/chapter.py`). A page outside the chapter is opened alone at 1440x900 and on a phone (`tests/pages/standard.py`).

Target: under 10 minutes for a fix's pages (measured 21 Dec 2026: all five chapter pages 6.9 minutes; one page about 2; `--pages none` about 1). The page's own clock: the checks step the page 80 ms a frame and read what it draws, so the seconds they report are the page's and not the machine's. A slow or busy machine takes longer to run them but measures the same page. With the map's own drawing switched off while the clock is stepped (the symbols, numbers, boxes and camera are the page's, frame for frame), a frame costs about a third.

| Page | Its check | Quick tier |
|---|---|---|
| `greene-lead-up-1780` | `tests/pages/lead_up.py` | beats 2 s apart in Views 2 and 4, nothing drawn while the camera eases, Greene's ride with no halt, nothing under the box, the page's length |
| `cowpens` | `tests/pages/cowpens.py` | the opening (five forces, seven posts), 2 s then a 3 s zoom, Tarleton at 06:48, the deployment, numbers in order, nothing under the box, the end; opened alone, no symbol hops as it is set aside (D-453) |
| `greene-carolina-campaign` | `tests/pages/campaign.py` | the routes (files), six legs, each number once and in order, the box 2 s then 0.5 s, no halt, nothing under the box |
| `guilford-courthouse` | `tests/pages/guilford.py` | the opening, the camera's three moves, no stop, px a frame, numbers 2 s apart (7 and 8: 1 s), Gate II at the end; opened alone, no symbol hops as it is set aside (D-453) |
| `greene-sc-1781` | `tests/pages/sc_1781.py` | the routes and the 31 numbers' places (files), eight legs, Gate III after leg 4 |
| the chapter | `tests/pages/chapter.py` | order, links, gates, unit sizes, side names, historians' names; the chain 600 s or less; Guilford within a quarter of Cowpens's speed |
| any other page | `tests/pages/standard.py` | opened alone and on a phone; the Options setting on every page |

## The full tier: on GitHub

```
python3 tests/run_full.py                  # every group, one after another
python3 tests/run_full.py --group chapter  # one group (python3 tests/run_full.py --list names them)
python3 tests/which_checks.py              # what this branch's pull request will run, and why
```

Everything else: every page check at 1440x900, 1920x1080 and 1280x720 with its walks (presenter mode, Back, reloads, Start over, the pane, a tap, the page alone), the parts in `tests/pages/parts/` (the walks of the fixes that built each page, their snapshots of the day cut out), every page's Options, small screens and room, frames against main when `app/` changed, `check_preview.py --browser`, the orientation and Punic Wars checks and every page played through. It runs by itself on GitHub (`.github/workflows/full-checks.yml`), dealt out to at most 18 machines. Run it in a session only when asked.

### What runs when (Morgan, 28 Dec 2026)

| When | What runs |
|---|---|
| A pull request | the checks its changed files can affect; the checks of the files always |
| A push to `main` (a merge) | the checks of the files |
| Every night, about 2 a.m. Pacific | everything, on `main`, and two reports on the Punic pages (info boxes, pace) |
| By hand: GitHub, Actions, "full checks", Run workflow | everything, on the branch chosen there |

This replaces the decision of 21 Dec 2026 (D-421, D-422), under which the whole full tier ran on every pull request and again after every merge. The cost: when two merges that are each fine alone clash, it shows the next morning, not within the hour. A pull request is checked as it would be merged into `main` at that moment, so a clash can only come from a merge made after its run.

**A nightly run that fails** shows red on GitHub under Actions. GitHub can email it, but only to the person it counts as the schedule's last editor and only if that person has turned on emails for Actions, so do not rely on it: Morgan's daily brief is the place to say it. GitHub also turns a schedule off after 60 days with no activity in a public repository.

### How a pull request's checks are chosen

`tests/which_checks.py` takes the changed files from git and gives each to the first rule that knows it:

| Changed | Runs, beside the checks of the files |
|---|---|
| Documentation (`docs/`, `README.md`), a retired check, a dated pipeline script | nothing more |
| A page's folder (`playbacks/<page>/`), or its own check script | that page, in every group |
| The catalog of pages (`catalog.json`) | the pages that came, went or changed status; the rest of it no page reads |
| A chapter file; the main page or a course page | the chapter's pages; what opens those pages |
| Battle data (the CSV files) | nothing more by itself (the shared settings: the made-up test pages too). The checks of the files rebuild every page from the data and fail if one was not rebuilt, so every page the data changed is itself among the changed files |
| A check script | every check that starts it or uses it |
| `app/`, `tools/`, the workflow, the code the checks share, **anything it does not know** | everything (and, for `app/`, the frames against main) |

The run's page on GitHub starts with this: each changed file and what it can affect, then what was left out and why. What was left out is never called passed. `tests/data/check_selector.py` holds the rules to their word on every run.

Three files that change in most fixes no longer send every page: `check_preview.py` and `data_guard.py` look at files only, and always run (the pages `check_preview.py --browser` opens are in `tests/preview/check_preview_browser.py`); and what `standard.py` asks of one page and not of another is in `tests/pages/standard_pages.json`, page by page, or in that page's own file, `tests/pages/own/<page>.py`. A change to `standard.py` itself still runs all of `standard`: put a page's own check in its own file.

### If the repository goes private

Nothing in the checks changes. GitHub then counts the minutes: a private repository gets a monthly allowance (about 2,000 Linux minutes on the Free plan, 3,000 on Pro) and pays per minute beyond it (about $0.006 a minute on Linux), and the full tier is several runner-hours a run. Change only when it runs, in `.github/workflows/full-checks.yml`: make the nightly `schedule:` weekly, or run it on Morgan's Mac as a self-hosted runner.

### What a red full tier means (23 Dec 2026)

A new fault. Every fault already on main is on the list `KNOWN` in `tests/run_full.py`, with its D id: the run reports it as "known" and stays green. The list takes a fault by its exact words, so the same step with any other failure beside it, or a worse one, still fails (`tests/data/check_full_tier.py`). Remove a line once its fault is fixed.

One thing is not a fault of the page: a machine whose graphics give out as a map is set up ("Could not compile fragment shader:", with no reason after it). A check that failed for that alone is run once more, and what it does the second time stands (since 28 Dec 2026 on every check; before, on the long runs only). The run says so.

No part of the chapter's checks times the page on the machine's clock any more. The six old walks that did are in `tests/retired/`; what they asked is asked by the page checks, on the page's own clock. Some parts still open a page and wait a fixed time before they look; they measure places, not seconds.

### The groups

| Group | What it runs |
|---|---|
| `files` | always: the file checks, the data tools, what each page check asks of the files alone (`tests/pages/formats.py`), and the checks of the checks |
| `standard` | every page's Options, small screens, room, pictures and relief; woods and tree marks on a made-up wood (`tests/data/check_wood_marks.py`); the catalog of pages tried on a throwaway copy, when the tools change (`tests/data/check_catalog.py`); `check_preview.py --browser` |
| `lead-up`, `chapter` | the HIST 340 Greene chapter: its first page; its other four pages and the chapter itself; Trenton's three pages |
| `frames` | every page's drawn frames against main's (every view of a page in views), when `app/` changed |
| `orientation` | the orientation and Punic Wars page checks |
| `play` | every page played through once: the camera does not pulse, and the forces are on the screen (SR-58); on the Punic pages, forces enter and leave with a reason (SR-55) |
| `punic` | the sides of the lines' frames (reported), the sea battles' camera, the pace of the Carolinas campaign |
| `reports` | at night only: what the info boxes (SR-66) and the pace (SR-65) measure on the Punic pages; reported, never failed |

Every check is one line, a "piece", in `tests/pieces.py`: what it runs, what it looks at and, in `tests/pieces_seconds.json`, how long it took on GitHub. The pieces are dealt out so that no machine has more than about half an hour. A new page, part or screen size becomes a piece by itself or `tests/data/check_full_tier.py` fails; one not measured yet counts as a long one.

The `play` group plays the pages at a reader's speed, so it takes as long as the pages do. Until 28 Dec 2026 a Punic page was played twice, once for the camera (`pulse_check.py`) and once for the forces (`check_punic_lifecycle.py`); `tests/orientation/play_pages.py` now asks both judges of one play-through. Both still run alone.

### How much two runs of the same page differ

Not at all. On 23 Dec 2026 GitHub drew `pw2-hannibal-march` seven times and every page twice from the same code: 38 comparisons of 1,200 frames each, and no symbol, camera or clock differed by anything. So the comparison with main (`frames`) allows no differing frame, and half a pixel for a symbol's place. It names the frames that differ, the moment, and each symbol that moved with its distance. A page that differs is drawn a second time, both copies: a change to the player draws the same difference every time and fails; what comes once and not again is noted. A page in views is compared in every view, each until nothing more changes (since 28 Dec 2026: before, only its first view was, and the lead-up's first view is a still picture). To measure again: GitHub, Actions, "full checks", Run workflow, and give the number of runs (`tests/pages/standard.py --frames-main`).

## Ready-made relief (23 Dec 2026)

The ground of every reconstructed map (`assets/relief/`) is made once by `tools/make_relief.py`, with the player's own code. A check fails, and names the map, when a map has no picture or when its picture is older than what it was made from: the map's extent, sheet, tile zoom, cleaning or shading settings, or the relief code in `app/player.js`. Then:

```
python3 tools/export_battles.py      # the new map or settings into the battle files (without a picture for now)
python3 tools/make_relief.py         # makes only what is missing or out of date; needs the network, Chromium, Pillow and scipy
python3 tools/export_battles.py      # names the pictures in the battle files
python3 tools/build.py
```

`tests/pages/standard.py` opens the pages and fails one that asks for an elevation tile before the reader zooms. That is also what fails when a page's opening view has moved off its shading picture: run `python3 tools/make_relief.py --pages <page>`.

## Fonts (22 Dec 2026)

The five font families are in `app/vendor/fonts/`, so a session, GitHub's machines, readers and the offline copy draw the same letters. A check that opens a page imports `tests/fonts_ready.py`, which makes every `goto` and `reload` wait until the page's fonts have arrived; a new check file that opens pages needs that one line too. `tests/pages/standard.py` fails a page that asks Google for a font or has no Zilla Slab.

## When a fix adds a check

No `check_fixN.py` per fix any more. A fix adds its assertions to the page's regression check:

- something a program can read from the files (a row, a setting, the exporter refusing a bad value) goes in that page's `formats()`;
- something the page draws or does as it plays goes in its `quick()` if it reads from the one play-through (`common.recording()`), else in its `full()`;
- a rule for every page goes in `tests/pages/standard.py`, for the chapter in `tests/pages/chapter.py`;
- what is true of one page only goes in that page's own check, or, for a page without one, in its lines in `tests/pages/standard_pages.json` or in `tests/pages/own/<page>.py`. Then only that page is checked again.

Never compare with "main as this fix found it": that fails as soon as the next fix moves on. Ask the rule, or compare with `origin/main` (`check_preview.py`, `data_guard.py`), which moves with main.

## Working rules (every session)

Adopted 29 Dec 2026 (from the efficiency review of 28 Dec, section 1). They hold in **every** WarMapper session: fixes and builds, and also planning, research, mock-up and audit sessions that open no pull request.

- **A. A new rule is for every war unless Morgan says otherwise.** Build it once, as a preset setting that is on for every new page. Older pages stay byte for byte the same until he has looked. Ask only which older pages change now.
- **B. Pictures before rows.** A new kind of page or view gets a mock-up of each view and its numbered event list. Morgan approves them before any data is loaded.
- **C. Decide by precedent.** If the Decision Register already answers the question for another war or page, apply that answer, list it in the report under **"Applied by precedent"** with its D id, and carry on. Morgan can overrule it. Precedent never covers: merging; publishing or changing a page's status; deleting; changing a position, time, route or rating; or changing how an older page looks.
- **D. Questions at the start, work meanwhile.** Ask all the questions together in the first ten minutes, each with a recommended answer. Then do everything that does not depend on the answers.
- **E. A session reports by itself.** At the start: the steps and how long they should take. One line as each step ends. The final report opens with the live link at the exact moment to look at (where there is a page to see), the pull request link (where there is one), and what Morgan must do. When stopping for him, send a notification, where the chat can.
- **F. One pull request per page per review.** Small fixes to one page travel together.
- **G. Row changes are data, not a new program.** A fix lists its row changes in a change file in `pipeline/changes/` (war, sheet, row id, column, old value, new value, source, D id). `tools/apply_changes.py` applies it, and writes nothing if an old value does not match (`pipeline/changes/README.md`). Bulk or computed changes stay a dated script.

## Before every pull request (the block for fix prompts)

Paste this paragraph into every fix prompt, in place of the old list of checks:

> **Follow the working rules** (`docs/testing.md`, "Working rules (every session)").
>
> **Before every pull request.** Run `python3 tests/run_quick.py --pages <the pages this fix touched>` (add `--frozen positions` when the fix changes only words, pace, camera or boxes; `--pages chapter` for all five pages of the Greene chapter), one browser check at a time, and report its last line. Do not run the full tier: the part of it this change can affect runs by itself on the pull request (GitHub Actions, "full checks"), and Morgan sees its result there; all of it runs on `main` every night. Do not write a `check_fixN.py`: add this fix's assertions to the page's regression check in `tests/pages/` (see `docs/testing.md`). End the outcome note with a **Session timing** section: the kind of fix (text and rows, player code, or position data); start and end time (PT); minutes running checks; minutes waiting on an audit; number of check runs; whether the full tier ran.
>
> **Do not open the PRD or the feature tracker, and do not edit them or the Decision Register** (SR-52): the end-of-day close-out updates them. You may **read** the Decision Register, for working rule C and for the next D id. End the outcome note with a **For the close-out** section, filled in from the template below. Take the next free D id after the highest one in the register **and** in any outcome note written since the last close-out.

Template (write "none" where there is nothing; a planning or audit session that makes a decision leaves it too):

```
## For the close-out
- PRD line: <date> <what was done, feature numbers, pull request, open or merged>
- Tracker rows: <feature id>: What exists today: <change>; What is missing: <change>; Summary note: <change>
- D ids: <D-nnn> | <decision or issue> | <status> | Morgan's words: "<exact words>"
- Pull request: <PR number and link>
```

## Retired

`tests/retired/` keeps the checks that were retired on 21 and 23 Dec 2026, with a line each on what guards their rules now. No run starts them.
