# Course pages

A course page is a short map packet for a course: a title, a one-line introduction, one section for each part of the course that has maps, and one Chicago-style bibliography at the bottom. Since 29 Nov 2026 it no longer lists class days, dates or readings (the syllabus data was removed from `course.json`; it is in the file's git history).

| File | What it is |
| --- | --- |
| `page.html` | The template, the same for every course. `tools/build.py` fills it in. |
| `<course>/course.json` | The data for one course (format `warmapper-course/2`). Edit this, not the page. |
| `<course>/index.html` | The built page. Do not edit by hand; run `python3 tools/build.py courses`. |

## What `course.json` holds

- `id`, `code`: the course id (the folder name) and its code ("HIST 340"). Each map's last "Next" button leads to the course page and is labelled with the code (`tools/export_battles.py`).
- `page`: the text of the page: `title`, `lead` (the one line under the title), `maps_heading` ("Maps"), `references_heading` ("Bibliography"), `footer_note`, and `references`, the bibliography: a list of `{text, url}` in alphabetical order. In `text`, `*Title*` is shown in italics; `url` is optional.
- `sections`: one per part of the course, in page order. Each has an `id`, a `title`, `playbacks` and, optionally, `chapters`.
- `playbacks` (on a section): the slots for battle maps. A slot with `"playback": null` shows "Not built yet". When `playbacks/<id>/index.html` exists, set `playback` to that folder name and the slot links to it. A slot of kind "campaign" lists its battles in `children`; each battle names its campaign in `parent`.
- `chapter_files` (on a section, since 22 Dec 2026): chapters read from `chapters/<id>.json` and listed with their own data, so nothing is typed twice. Each entry is `{id, readings, old_ids}`: the course page shows the chapter's title (linking to its start page) and its pages in order, each opening with `?chapter=<id>`, named as the chapter's own Next and Back buttons name them. `readings` (optional) puts a reading line under a page; `old_ids` (optional) keeps the anchors of a chapter this one replaced, so old links still land on it. The build stops if the chapter is for another course, is still hidden (`noindex`), names a page that is not built, or a reading names a page that is not in it.
- `chapters` (on a section): an ordered group of that section's slots read as one chapter, e.g. orientation, battle, campaign, battle (`id`, `title`, `about`, `order`: the slot ids in order, `gate`). The page shows the chapter as a numbered list, with the anchor `#chapter-<id>`; a map's last "Next" button can link to that anchor (the `chapter` column of the `Next links` sheet). Two built neighbours in a chapter must lead on to each other: a row on the war workbook's `Next links` sheet gives the first playback a "Next in this chapter" button at its end and the second a way back.

After changing a chapter's title, its order or its pages, run `python3 tools/export_battles.py` as well: the catalog of pages (`catalog.json`) lists them.

## What the build checks

Section ids and slot ids are unique; a slot that names a playback names one that is built; `children` and `parent` name slots. A chapter lists only that section's slots, puts no slot in two chapters, and two built neighbours in it link to each other. A chapter marked `"gate": true` also passes the storyline gate (every slot built; every map ends with a summary and a bridge; the last leads on to the course page). A failed check stops the build and names the entry.
