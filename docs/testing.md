# How WarMapper is checked (21 Dec 2026, the check diet)

Every standing rule is guarded by a check a program runs, or, where none can be, by a person's look; `docs/rule-check-map.md` says which, rule by rule. The checks run in two tiers.

## The quick tier: every fix session

```
python3 tests/run_quick.py --pages <the pages this fix touched>
python3 tests/run_quick.py --pages chapter                      # the five pages of the HIST 340 Greene chapter
python3 tests/run_quick.py --pages cowpens --frozen positions   # a fix of words, pace, camera or boxes: no place, time, route or rating may move
```

One command, one browser, one check at a time. It runs:

1. `tools/export_battles.py --check`: every battle file meets the format and every CSV file its schema (SR-23); every reconstructed map has its ready-made relief, no older than its settings and the relief code (`tools/make_relief.py --check`).
2. `tools/consistency_check.py --against origin/main`: every battle rebuilt from the CSV files; the shared rules a program can check; what changed since main.
3. `tests/preview/check_preview.py --against origin/main`: every page the fix did not touch is byte for byte main's, and nothing links to a preview.
4. `tests/pages/data_guard.py`: no quoted text and no source's wording changed; with `--frozen positions`, no place, time, route, method, confidence or precision moved.
5. Each named page's regression check, quick tier (`tests/pages/<page>.py`): its rows and settings without a browser, the page played through once from the chapter at 1440x900 on the page's own clock, and opened on a phone (390x844). When any of the chapter's pages is named, the chapter's own rules and the chain's length too (`tests/pages/chapter.py`). A page outside the chapter is opened alone at 1440x900 and on a phone (`tests/pages/standard.py`).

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

## The full tier: on the pull request

```
python3 tests/run_full.py                  # every group, one after another
python3 tests/run_full.py --group chapter  # one group (python3 tests/run_full.py --list names them)
```

Everything else: every page check at 1440x900, 1920x1080 and 1280x720 with its walks (presenter mode, Back, reloads, Start over, the pane, a tap, the page alone), the parts in `tests/pages/parts/` (the walks of the fixes that built each page, their snapshots of the day cut out), every page's Options, small screens and room, frames against main when `app/` changed, `check_preview.py --browser`, the orientation and Punic Wars checks and the long runs that play every page. It runs by itself on GitHub for every pull request and for main (`.github/workflows/full-checks.yml`), each group on a machine of its own, and its results show on the pull request. Run it in a session only when asked.

### If the repository goes private

Nothing in the checks changes. GitHub then counts the minutes: a private repository gets a monthly allowance (about 2,000 Linux minutes on the Free plan, 3,000 on Pro) and pays per minute beyond it (about $0.006 a minute on Linux), and the full tier is several runner-hours a run. Change only when it runs, in `.github/workflows/full-checks.yml`: drop `pull_request:` and keep `push: branches: [main]` (after each merge), or add a nightly `schedule:`, or run it on Morgan's Mac as a self-hosted runner.

### What a red full tier means (23 Dec 2026)

A new fault. Every fault already on main is on the list `KNOWN` in `tests/run_full.py`, with its D id: the run reports it as "known" and stays green. The list takes a fault by its exact words, so the same step with any other failure beside it, or a worse one, still fails (`tests/data/check_full_tier.py`). Remove a line once its fault is fixed.

No part of the chapter's checks times the page on the machine's clock any more. The six old walks that did are in `tests/retired/`; what they asked is asked by the page checks, on the page's own clock. Some parts still open a page and wait a fixed time before they look; they measure places, not seconds.

### The groups

| Group | What it runs |
|---|---|
| `files` | the file checks and the data tools |
| `lead-up`, `chapter` | the HIST 340 Greene chapter: its first page; its other four pages and the chapter itself |
| `standard` | every page's Options, small screens and room; woods and tree marks on a made-up wood (`tests/data/check_wood_marks.py`); `check_preview.py --browser` |
| `frames` | every page's drawn frames against main's, when `app/` changed |
| `orientation` | the orientation and Punic Wars page checks |
| `lifecycle-1` to `-4` | every Punic page played through: forces enter and leave with a reason (SR-55) |
| `camera-1` to `-5` | every page played through: the camera does not pulse, and the forces are on the screen (SR-58) |
| `punic` | the sides of the lines' frames, the sea battles' camera, the pace of the Carolinas campaign, two reports |

The `lifecycle` and `camera` groups play the pages at a reader's speed, so they take as long as the pages do; `tests/orientation/shares.py` deals the pages out. A new page is dealt out by itself.

### How much two runs of the same page differ

Not at all. On 23 Dec 2026 GitHub drew `pw2-hannibal-march` seven times and every page twice from the same code: 38 comparisons of 1,200 frames each, and no symbol, camera or clock differed by anything. So the comparison with main (`frames`) allows no differing frame, and half a pixel for a symbol's place. It names the frames that differ, the moment, and each symbol that moved with its distance. A page that differs is drawn a second time, both copies: a change to the player draws the same difference every time and fails; what comes once and not again is noted. To measure again: GitHub, Actions, "full checks", Run workflow, and give the number of runs (`tests/pages/standard.py --frames-main`).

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
- a rule for every page goes in `tests/pages/standard.py`, for the chapter in `tests/pages/chapter.py`.

Never compare with "main as this fix found it": that fails as soon as the next fix moves on. Ask the rule, or compare with `origin/main` (`check_preview.py`, `data_guard.py`), which moves with main.

## Before every pull request (the block for fix prompts)

Paste this paragraph into every fix prompt, in place of the old list of checks:

> **Before every pull request.** Run `python3 tests/run_quick.py --pages <the pages this fix touched>` (add `--frozen positions` when the fix changes only words, pace, camera or boxes; `--pages chapter` for all five pages of the Greene chapter), one browser check at a time, and report its last line. Do not run the full tier: it runs by itself on the pull request (GitHub Actions, "full checks"), and Morgan sees its result there. Do not write a `check_fixN.py`: add this fix's assertions to the page's regression check in `tests/pages/` (see `docs/testing.md`). End the outcome note with a **Session timing** section: the kind of fix (text and rows, player code, or position data); start and end time (PT); minutes running checks; minutes waiting on an audit; number of check runs; whether the full tier ran.
>
> **Do not open the PRD, the feature tracker or the Decision Register** (SR-52): the end-of-day close-out updates them. End the outcome note with a **For the close-out** section, filled in from the template below. Take the next free D id after the highest one in the register **and** in any outcome note written since the last close-out (reading the register for that is allowed; do not edit it).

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
