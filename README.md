# WarMapper

WarMapper is a battlefield study guide on a map: pick a battle, then watch it unfold over maps drawn at the time and over today's ground.

This repository holds the proof-of-concept work: battle data for six pilot playbacks (five battles and one campaign) and a prototype of each.

**Status: prototype. None of the history here has been checked by a historian.** Every position cites a source and states how sure it is, but treat all of it as unreviewed.

## Website

The playbacks are served with GitHub Pages at https://mgm9000.github.io/WarMapper/ once Pages is switched on for this repository (Settings, Pages, deploy from the `main` branch, root folder). `index.html` at the top of the repository is the landing page. **This is the draft copy.** Every page a reader can open there carries a "Draft" ribbon and a no-index tag, written by the build (`tools/draft_mark.py`); the ribbon links to the same page on www.war-mapper.com. Readers use www.war-mapper.com, hosted on Cloudflare, with the finished maps under `/maps/`; it changes only when Publish is pressed (the website repository's README, "Publishing"). Visits are counted only there.

## What is here

| Folder | Contents |
| --- | --- |
| `index.html`, `assets/` | The landing page for the website and its preview images; `assets/relief/` is the ready-made relief of the reconstructed maps (`docs/testing.md`, "Ready-made relief"). |
| `catalog.json`, [`docs/page-index.md`](docs/page-index.md) | Every page with its war, chapter and status: the first for programs, the second to read, with links to the files that hold each page's words. Both are written by `tools/export_battles.py`; do not edit them. |
| `playbacks/` | One folder per battle: its battle file (`battle.json`), the script that writes it (`prep.py`), its period-map images, and the built page (`index.html`). |
| `app/` | The playback, the same for every battle: `page.html` (the page), `player.js` (the rules of a playback), `core.js` (reading a battle file, the map, the clock), `core.css`, and the map library in `app/vendor/`. |
| `for-students/`, `wars-and-campaigns/` | The built course pages, at their public addresses. |
| `courses/` | Course pages' data: `page.html` (the template), and one folder per set of maps with `course.json` (its readings, playback slots and `path`, the page's address); the pages at `courses/` addresses are forwarding pages. See `courses/README.md`. |
| `tools/` | `export_battles.py`, which writes every battle file from the battle data and checks it; `data_io.py`, the one way to read, change and check the data; `make_workbook.py` and `import_workbook.py`, for reading and editing it in Excel; `merge_rows.py`, which merges two branches' changes row by row; `make_relief.py`, which draws the relief of the reconstructed maps once, into `assets/relief/`; `build.py`, which builds the battle pages and the course pages; `consistency_check.py`, which checks every battle against the shared rules; and `screenshots.py`, which takes pictures of every playback to compare. |
| `docs/` | `battle-file.md`: the layout of a battle file. |
| `data/` | **`WarMapper battle data/`, the master copy of the battle data**: a folder of CSV files per war and `Sources and notes` under `csv/`, and what each column holds under `schema/` (see Changing the data); `legacy/`, the workbooks that were the master copy until 10 Dec 2026; `base/`, the current map under each battle; `recon/`, the lines of each reconstructed base map as GeoJSON (Manila 1899, Cowpens 1781); `osm/`, the OpenStreetMap extracts those were cut from (Natural Earth for Luzon 1899); `legacy/`, the two older workbooks. |
| `pipeline/` | `battlefile.py` (checks a battle file against the format), `basemaps.py` (cuts the current maps from the extracts), `pictures.py` (cuts the period-map pictures from the full scans), `georef/` (how the period maps were fitted to the ground), `recon/` (how a reconstructed base map's lines were read from period maps), and `legacy/` (retired scripts). |

The six pilots:

| Battle | Dates | Scale | Position rows |
| --- | --- | --- | --- |
| Gettysburg, first day | 1 July 1863 | Brigades by the minute, with regiments and batteries for the morning | 131 |
| First Battle of Trenton | 25 to 26 December 1776 | Regiments, by the minute | 61 |
| First Ypres | 18 October to 22 November 1914 | Corps and divisions, by the day | 215 |
| Manila (Philippine War), data pilot | 4 to 5 February 1899 | Brigades and regiments, by the hour; Filipino commands inferred | 38 |
| Luzon 1899 (Philippine War), data pilot | 4 February to 15 December 1899 | Columns and headquarters at the towns the reports name, by the day; the Filipino side from American reports | 82 |
| Battle of Cowpens | 17 January 1781 | Battalions, regiments and troops by the minute, 06:00 to 08:30; every unit placed by a distance the sources give along the Green River Road (no map of the time exists; the base is a reconstruction from Bearss's 1967 maps); clock times are the Army staff ride's reconstruction | 90 |
| Battle of Guilford Courthouse | 15 March 1781 | Brigades, regiments, companies and guns by the minute, 08:00 to 16:15, with the morning fights near New Garden; every unit on the battlefield read from the National Park Service's troop movement plans (Hatch, 1971) laid on the ground by the park boundary; the base is a reconstruction from those plans; clock times are the Marine Corps University Press staff ride's | 116 |

## A reconstructed base map (proof of concept, Manila)

The Manila playback has a third base, **1899 (reconstructed)**: the shore of 1899 (most of today's bay front was reclaimed later), the Pasig, the walls of Intramuros, the main roads, the railway and the blockhouses, read from two Army maps of February 1899 and drawn by the page in the manner of a map of the time. It is a reconstruction and says so first in the map details (the i button; since 22 Nov 2026 there is no banner on the map); every line records its source, how it was read and how sure it is, and can be tapped. Since the second pass of 21 November 2026 it also carries the engineer map's own street, block, dyke and field lines and its esteros, taken from the scan by program (`pipeline/recon/manila_1899_linework.py`, which needs `opencv-python` and `scikit-image` and the scan itself); those are marked AI-extracted and low confidence, and nobody has checked them line by line. `pipeline/recon/manila_1899_check_1898.md` records a check of the traced lines against a second map. From Malate south to Pasay, where the engineer map stops, the shore, Calle Real, blockhouses 13 and 14 and the ground's own lines come from the War Department's 1898 *Manila y sus arrabales* (Yale): `pipeline/georef/manila_arrabales_fit.py` fits that sheet and says how its hand-drawn southern strip is slid to today's streets, and `pipeline/recon/manila_1898_linework.py` takes its lines. The lines are in `data/recon/manila-1899.geojson`, the layers on the war's `Reconstructions` and `Recon layers` sheets, and `pipeline/recon/manila_1899.py` says how they were read. To rebuild the GeoJSON: `python3 pipeline/recon/manila_1899.py` (needs `numpy` and `scipy`).

Since 22 Nov 2026 Manila opens on its fourth base, **1899 with terrain**, and the Type of map menu offers only it and today's map: the Signal Corps map and the plain reconstruction are marked `hidden` and are offered, with a link to each original, in the map details (the i button). The terrain base is the same reconstruction made to show more the closer one looks, and to fill the window on a desktop, a tablet or a phone. The ground: the page reads elevation tiles once (zoom 12, over 40 km by 31 km, wider than the reconstruction's sheet), a worker cleans them (the tiles are a radar survey of 2000 that measured buildings as well as the ground: every bump narrower than about 230 m is taken off, the rest smoothed) and from that surface draws relief, contour lines for what is on screen (every 20 m zoomed right out, closing in to 10, 5, 2, 1 and half a metre, always sampled a few screen pixels apart so the lines stay smooth) and spot heights. Beyond the sheet's edge, marked by a dotted line, only that terrain and today's shore are drawn. It is today's ground and the map details say so. The city: from zoom 13.6 the ink of the War Department's 1898 plan of the city (Yale; 1.36 m a pixel, fitted to the engineer map to about 6 m) is laid over the reconstruction, with its blocks, public buildings, bridges and, closest in, street names; `pipeline/recon/manila_1898_ink.py` lifts the ink off the scan and writes the three pictures `playbacks/manila/manila-1898-ink*.webp`, and the engineer-map lines the plan also draws give way to it. The settings are `terrain` on the base and the `ink` feature of the reconstruction (see `docs/battle-file.md`); the code is in `app/player.js`, under "the terrain version of a reconstructed map" and "a period map's own ink".

## Cowpens (17 January 1781): how it was placed

Cowpens is the first battle built for the U.S. Military History page of maps (`for-students/american-revolution/`). No map made at the time shows the ground, and the accounts give distances, not places: the lines so many yards apart, the main line falling back "about 100 yards". The one line every account is tied to is the Green River Road, which still crosses the battlefield as a gravel trace. So every unit is placed by distance along that road as OpenStreetMap draws it, counted from the south-east end of the park's Battlefield Trail, where the Army's staff ride handbook and a National Park Service wayside put the head of Tarleton's column as it came onto the field (`pipeline/cowpens_geo.py`). The main line is fixed by the Washington Light Infantry monument of 1856, by which an Army War College study of 1928 says Howard's line ran. No position is rated above medium, and after the audit of 24 Nov 2026 only three are medium (Howard's line in its two positions and Washington's reserve); the rest are low. The clock (first shots about 07:00, the end about 07:50) is the staff ride's; eyewitnesses say only "about sunrise".

The rows were written by `pipeline/cowpens_2026_11_23.py`, which holds every row with its sources and can be read as the record of how the battle was built. The seventeen points where the sources disagree are on the `Hypotheses` sheet (CH01 to CH17) and the known gaps on `Gaps` (CG01 to CG08). On 24 Nov 2026 the rows were audited against their sources and checked against Bearss's troop movement maps (National Park Service, 1967; source S107): `pipeline/cowpens_audit_2026_11_24.py` made the changes, and says why. Fleming's handbook (S104) and the 1928 Army War College study (S103) print their page numbers at the foot of the page: count a page from the number below it, not above it. Since 24 Nov 2026 the playback opens on "1781 with terrain", a WarMapper reconstruction: the roads Bearss drew as the roads of the battle, fitted to the ground by the park's trace of the road (they agree to 4 m at the median) and checked against the USGS sheets of 1959 and 1975, and beyond his sheet the roads of 1959 on the lines Mills's map of 1825 gives, all on today's terrain (`pipeline/recon/cowpens_1781.py`). Nine other maps are fitted to the ground and offered from the map details: Bearss's four plates as one base that follows the clock phase by phase, the Army War College's two sketches of 1928, the USGS sheets of 1959 and 1975, Mills's map and the park map (`pipeline/georef/cowpens_bearss.py`, `cowpens_landers.py` and `cowpens_other_maps.py`; the rows by `pipeline/cowpens_period_maps_2026_11_24.py`). Once their scans are registered to each other, Bearss's four plates agree: the 30-70 m between them was the scans'.

## Guilford Courthouse (15 March 1781): how it was placed

Guilford Courthouse is the second battle built for the U.S. Military History page of maps. The best positional authority that can be hosted is Charles Hatch's study for the National Park Service, *The Battle of Guilford Courthouse* (1971, source S138), with its five troop movement plans on one base at one scale. The plans carry the park boundary of 1971, which is still the boundary on today's USGS map, so they were laid on the ground by five boundary corners (`pipeline/guilford_geo.py`: a turn, a scale and a shift, good to 4 to 23 m at the corners). Every unit on the battlefield was then read off the plan for its phase. Hatch's own creeks and road lie up to 70 m from today's survey, and he drew his lines from accounts that give the order of the lines and rough distances, so every position is rated low; none is rated higher. The morning fights between Lee and Tarleton are placed at the three road junctions the Marine Corps University Press staff ride names (Skinner, *A Game of Hare & Hounds*, 2021, source S144), on New Garden Road as the 1951 USGS sheets draw it. The clock is the staff ride's: the British advance about 13:00, the first line breaks about 13:15, the third line is fought from 14:45, the Continentals leave about 15:30.

The rows were written by `pipeline/guilford_2026_11_26.py`, which holds every row with its sources, and the reconstructed base by `pipeline/recon/guilford_1781.py`. The ten points where the sources disagree are on the `Hypotheses` sheet (GH01 to GH10): the hour the battle began, the hour and place of the morning fights, which North Carolina brigade stood north of the road (Hatch and the staff ride's own map say Eaton; the staff ride's text says Butler), where the third line stood (the playback follows the eastern placement that Hatch, the park's landscape report of 2003 and the staff ride agree on, not the one marked in the 1880s), how many guns the British had, and whether Cornwallis fired on his own Guards. The gaps are on `Gaps` (GG01 to GG09). The largest: Babits and Howard, *Long, Obstinate, and Bloody* (2009), the standard modern study, has not been read, and the British plan of 1787 has not been fitted. Every quotation in the rows was checked by program against the texts read, with its page (`pipeline/checks/quote_check.py`). Nothing here has been checked by a historian.

## What is not here yet

- **The full-resolution map scans.** The playbacks carry reduced copies of the period maps (see Credits). The original scans are too large for the repository; the scripts rebuild the reduced copies when a scan is placed under `maps/`.
- **The scripts that georeference those scans.** Only their results (the fitted parameters) are included.
- **The product requirements document.**

## Changing the data

The battle data is kept as CSV files, in the folder `data/WarMapper battle data/csv/`. They are the master copy (since 10 Dec 2026; before that, Excel workbooks were). There is one folder per war and one that every war shares, and in each folder one file per sheet (`Positions.csv`, `Units.csv`, `Playback settings.csv` and so on):

| Folder | What it holds |
| --- | --- |
| `Revolutionary War` | Trenton; Cowpens; Guilford Courthouse; the South Carolina orientation and campaign |
| `U.S. Civil War` | Gettysburg |
| `Philippine War` | Manila and Luzon 1899 |
| `World War I` | First Ypres |
| `Punic Wars` | The Punic Wars course |
| `Sources and notes` | The change log (`Read me`), `Sources` and `Source candidates`: one register of sources for every war, so a source id (S01, S02 ...) is never used twice. Also the playback presets, the names index and the two gaps that belong to no one war. |

Every war has the same sheets (a sheet with nothing for that war keeps its headings), and holds only that war's rows: the export stops if a row names another war's campaign, side or playback, or if an id is used in two wars. A new war is a new folder with the same sheets.

What each column holds is written down beside the data, in `data/WarMapper battle data/schema/`: one file per sheet (each column's type, its allowed values, and which sheet's ids it points to), `sheets.csv` (each sheet's key) and `settings.csv` (the type of every playback setting). The tools never guess a type from how a cell looks.

Change rows with a change file, which `tools/apply_changes.py` applies (`pipeline/changes/README.md`); for bulk or computed changes, use `tools/data_io.py` in a script (find a row by its id, set cells, add rows at the end; its first lines show how). Then:

```
# write the battle files from the CSV files (playbacks/<battle>/battle.json), checked against the format
python3 tools/export_battles.py

# build the pages, plus a single-file copy of each that opens from a folder with no web server
python3 tools/build.py --single out/
```

Python 3 (with `openpyxl` only for the workbook tools below, and `Pillow` and `numpy` for the two map scripts).

- A battle file that breaks the format is not written, and the script says which row is at fault: a track naming a row that does not exist, a source that is cited but not listed, a point far off the map.
- A coordinate that is wrong but still on the map cannot be caught that way. The script lists places where a unit would have to move implausibly fast between two rows; read those.
- It also lists every place where one side's symbol is drawn within 50 m of the other's, minute by minute ("contact"). Close fights show up there, and so does a unit overrun on the map without the data saying what became of it: that one needs a row that has it fall back, or `show_to` so it leaves the map.
- A new battle is new rows in its war's files: a row on `Playbacks` with its `status` (`final`, `draft`, `preview` or `retired`; `docs/battle-file.md`, "The pages, and their status"), its units, positions and sources, its symbols on `Tracks`, and a current map in `data/base/`. No code. Its sources go on `Sources` in `Sources and notes`, with the next free id.
- `python3 tools/export_battles.py --check` checks the battle files as they stand, and the CSV files against their schema: every cell's type, every key used once, every id a row names (a unit, a source, a position, a place) found in its sheet, every setting name known.
- Playback settings that battles share live in **presets** (`Playback presets` in `Sources and notes`); a battle's `based_on` row names its presets and it keeps a row only where it differs, with the reason in `why`. See `docs/presets.md`.
- `python3 tools/consistency_check.py --against main` rebuilds every battle, lists what each one changed since `main`, lists every difference from its presets and whether it has a reason, and checks the standing rules a program can check (`docs/standing-rules.md`). Run it before every pull request.
- `python3 tests/data/check_data.py` checks the data tools themselves.
- `python3 tools/screenshots.py` takes every playback at the same views on a phone and a desktop and makes a contact sheet, outside the repo, to compare maps after a change (needs Playwright; see the script).

### Reading the data in Excel, and editing it there

**Do not open one of the CSV files in Excel and save it.** Excel turns a date such as `-0215-08-02` into a sum and a label such as `1899` into a number, and saves the damage.

- **To read:** `python3 tools/make_workbook.py` writes one workbook per war (and `Sources and notes`) into `out/workbooks/`, each marked "GENERATED: do not edit" with the date and the commit it came from. They are not kept in the repo. The files have the unit's name beside each position, map links, filters and dropdown lists.
- **To edit in Excel:** edit a generated workbook, save it, and hand it back. `python3 tools/import_workbook.py "<file>.xlsx"` lists every change row by row and writes nothing; with `--apply` it writes them to the CSV files. If the data has moved on since the workbook was made, the edits are laid on the data as it is now, and a cell changed in both places is reported, not overwritten.
- **Two branches at once:** a CSV file is text, so git can merge two branches that changed the same sheet. Plain git still reports a conflict when both added rows at the end or changed rows next to each other; `python3 tools/merge_rows.py --merge origin/main` merges those row by row and stops only where both changed the same cell. Run the export, the build and the checks after it.
- The workbooks as they stood on 10 Dec 2026 are kept, frozen, in `data/legacy/workbooks-2026-12/`. Nothing reads them.

The Gettysburg playback covers the first day, 7:15 a.m. to 5:30 p.m. After 10:15 a.m. it rests on Bachelder's 1876 map alone: brigade positions and the times printed beside them. The reports for the afternoon have not been read, and the Union brigades' places on Cemetery Hill at the end of the day are estimates.

## How the playbacks are built

The map is drawn with [MapLibre GL JS](https://maplibre.org/), an open-source map library, kept in `app/vendor/` so the site has no outside dependency apart from web fonts. The site is static: no server, no database, no keys.

- **Each battle is one battle file**, `playbacks/<battle>/battle.json`, and every battle's file has the same layout: units, where the sources put them and when, events, sources, the period maps and the current map. Places are longitude and latitude; times are dates and clock times. [`docs/battle-file.md`](docs/battle-file.md) describes it. All of them are written from the workbook by one script.
- **`app/core.js`** reads the battle file and runs the map (base layers, period-map images, the camera, picking a unit), the clock (play, slider, scrolling over the timeline, arrow keys) and the date box.
- **`app/player.js`** is the playback itself, the same for every battle: where a unit is between two recorded positions, which units fold into their parent when zoomed out, how symbols and names are laid out, the base-map switch, the timeline and the side panel. What differs from battle to battle is data, in the battle file's `playback` section. No battle has code of its own: `tools/build.py` writes each battle file into the one page, `app/page.html`.
- **What a reader can do** in every playback: play, scrub or step through time (the step can be changed), jump between key events, read the current event on the map, switch base maps and turn the period map down to see today's map through it, choose what is drawn from the Layers menu (units, names, period-style symbols, one side's point of view), open the details of the map on screen, go full screen, and copy a link that reopens the same moment, place and unit.
- **Units and names** are drawn in an SVG layer on top of the map, so they stay sharp and can be laid out to avoid each other.
- **Coordinates.** For drawing, `core.js` lays each battle out on a flat grid in metres, east and south of a point the battle file names. Trenton's 1776 sketch is not to scale, so it is shown as a picture in its own right and units carry separate positions on it.

A browser will not let a page opened straight from a folder hand its images to the map, so `playbacks/*/index.html` must be served by a web server (GitHub Pages, or `python3 -m http.server` in this folder). The single-file copies carry their images inside the page and do not need one.

## How the data is organised

Positions are rows in linked tables: wars, campaigns, battles, units, assignments, positions, places, routes, events, sources, plus a table of hypotheses (one row per point where the sources disagree: the competing readings, the evidence for and against each with its source and page, the reading the playback follows, how sure it is, and who decided) and one of gaps in the sources. The tables of one war are in that war's folder of CSV files; sources are in the shared one. Times are ranges (earliest and latest), and every coordinate records how it was obtained and how precise it is. Six more sheets say how each battle is played back: `Playbacks`, `Playback settings`, `Tracks` (which position rows each symbol on the map follows), `Nations`, `Labels` and `Maps`. The `Read me` sheet of `Sources and notes.xlsx` explains each table and what changed in each version; each war's own `Read me` says what is in it and counts its rows. Its `Checks` sheet dates from when the data was generated by script and is no longer updated; the export script now does the checking.

## Credits and licence

Base-map lines and place names are derived from OpenStreetMap data, © OpenStreetMap contributors, available under the Open Database License. The drawing under the Luzon 1899 playback is made with Natural Earth, which is in the public domain. The historical sources for each battle are listed on the `Sources` sheet of `data/WarMapper battle data/Sources and notes.xlsx`.

The map library is MapLibre GL JS, © MapLibre contributors, under the BSD 3-Clause licence (`app/vendor/MAPLIBRE-LICENSE.txt`).

The period maps shown in the playbacks:

| Playback | Map | Scan from |
| --- | --- | --- |
| Gettysburg | John B. Bachelder, *Map of the battle field of Gettysburg: First day's battle*, 1876 | Boston Public Library, Norman B. Leventhal Map Center |
| Trenton | Lt. Andreas Wiederhold, *Sketch of the engagement at Trenton, given on the 26th of December 1776* | Library of Congress, Geography and Map Division |
| First Ypres | Sketch maps in J. E. Edmonds, *Military Operations, France and Belgium, 1914*, volume II (Macmillan, 1925) | Internet Archive |
| Manila | Sgt. J. H. Warking, Signal Corps, *Map of Manila and vicinity showing positions of troops prior to the battle of February 5th ...*, 1899 | Library of Congress, Geography and Map Division |
| Manila, "1899 (reconstructed)" | Not a period map: drawn by the playback from lines read off 1st Lieut. W. G. Haan, *Map of the City of Manila and vicinity showing operations of Second Division, 8th Army Corps, from February 4th to February 28th 1899* (no picture of it is in the repository), and off the Warking map | National Archives (identifier 109182890), from the copy on Wikimedia Commons |
| Luzon 1899 | Capt. W. L. Siebert, Corps of Engineers, *Map of central Luzon, showing a portion of the field of operations of the 8th Army Corps*, 1899; Lt. H. P. Howard, *Map of northern Luzon* prepared under Brig. Gen. S. B. M. Young, 1900; War Department, *Theatre of military operations in Luzon, 1899*, both sheets | Boston Public Library, Norman B. Leventhal Map Center (the first two); University of Minnesota Libraries, John R. Borchert Map Library (the third) |

The pictures in this repository are reduced copies. When a reader zooms in on the Gettysburg or Trenton map, the playback fetches the full scan in tiles straight from the holding library's own image service (IIIF): the Boston Public Library's for the Bachelder map, the Library of Congress's for the Wiederhold sketch. Faden's 1777 map of Trenton is warped to fit the ground, so it is shown only as the copy in this repository. If the library cannot be reached, the reduced copy stays on screen. The Luzon maps are fetched the same way, two from the Boston Public Library and one from the University of Minnesota's collection in the Minnesota Digital Library. The First Ypres sketches are pages of a scanned book and have no such service set up here.

The maps themselves are old enough to be in the public domain in the United States. The Boston Public Library marks its scans "no known copyright restrictions" and the Library of Congress its as free to use; NOTICE.md lists each one.

All rights reserved: see [LICENSE](LICENSE). The repository is public to be read, not reused. Material made by others (the map scans, OpenStreetMap data, the USGS and OpenTopoMap tiles, MapLibre) keeps its own terms, listed in [NOTICE.md](NOTICE.md).
