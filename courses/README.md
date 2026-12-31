# Course pages

A page here is a short set of maps on one subject: a title, a one-line introduction, one section for each part that has maps, and one Chicago-style bibliography at the bottom. It names no course, class date or class schedule.

| File | What it is |
| --- | --- |
| `page.html` | The template, the same for every course. `tools/build.py` fills it in. |
| `<course>/course.json` | The data for one course (format `warmapper-course/2`). Edit this, not the page. |
| `../<path>/index.html` | The built page, at the address `course.json` names in `path` (under `for-students/` or `wars-and-campaigns/`). Do not edit by hand; run `python3 tools/build.py courses`. |
| `us-civil-war/later.json` | The Civil War section and its bibliography, kept for the page to be made; nothing reads it. |

## What `course.json` holds

- `path`: where the page stands, two folders deep, e.g. `for-students/american-revolution`. A page that has moved keeps a short forwarding page at its old address (`MOVED` in `tools/build.py`).
- `id`, `code`: the set's id (the folder name) and a short public name ("U.S. Military History"). Each map's last "Next" button leads to this page and is labelled with that name (`tools/export_battles.py`). Neither holds a course number.
- `page`: the text of the page: `title`, `lead` (the one line under the title), `maps_heading` ("Maps"), `references_heading` ("Bibliography"), `footer_note`, `open_text` (optional: the words of the link that opens a map, "Goto map" unless set), `code_line` (optional, true: a last line that links to the code; off unless set), and `references`, the bibliography: a list of `{text, url}` in alphabetical order. In `text`, `*Title*` is shown in italics; `url` is optional.
- `sections`: one per part of the set, in page order. Each has an `id`, a `title`, `playbacks` and, optionally, `chapters`.
- `playbacks` (on a section): the slots for battle maps. A slot with `"playback": null` shows "Not built yet". When `playbacks/<id>/index.html` exists, set `playback` to that folder name and the slot links to it. A slot of kind "campaign" lists its battles in `children`; each battle names its campaign in `parent`.
- `chapter_files` (on a section, since 22 Dec 2026): chapters read from `chapters/<id>.json` and listed with their own data, so nothing is typed twice. Each entry is `{id, bylines, readings, old_ids}`: the course page shows the chapter's title (linking to its start page) and its pages in order, each opening with `?chapter=<id>`, named as the chapter's own Next and Back buttons name them. `bylines` puts one line under each entry saying what the view shows: one for every page, or for each view as `<page>-view-<n>`, and the build stops if one is missing. `readings` (optional) puts a reading line under a page; `old_ids` (optional) keeps the anchors of a chapter this one replaced, so old links still land on it. The build stops if the chapter is for another course, is still hidden (`noindex`), names a page that is not built, or a reading names a page that is not in it.
- `chapters` (on a section): an ordered group of that section's slots read as one chapter, e.g. orientation, battle, campaign, battle (`id`, `title`, `about`, `order`: the slot ids in order, `gate`). The page shows the chapter as a numbered list, with the anchor `#chapter-<id>`; a map's last "Next" button can link to that anchor (the `chapter` column of the `Next links` sheet). Two built neighbours in a chapter must lead on to each other: a row on the war workbook's `Next links` sheet gives the first playback a "Next in this chapter" button at its end and the second a way back.

After changing a chapter's title, its order or its pages, run `python3 tools/export_battles.py` as well: the catalog of pages (`catalog.json`) lists them.

## What the build checks

Section ids and slot ids are unique; a slot that names a playback names one that is built; `children` and `parent` name slots. A chapter lists only that section's slots, puts no slot in two chapters, and two built neighbours in it link to each other. A chapter marked `"gate": true` also passes the storyline gate (every slot built; every map ends with a summary and a bridge; the last leads on to the course page). A failed check stops the build and names the entry.

## The way back from a map

The link at a map's top left reads "Return to Campaign" and goes up one level (Morgan, 31 Dec 2026): to the map's chapter on the page here that lists it, or, for a map on no page here, to the website's page for its war (`WAR_PAGES` in `tools/build.py`). A map with neither keeps "WarMapper: all battles".
