# The chapter file (`warmapper-chapter/1`): a chapter preview

Since 10 Dec 2026 (the Greene preview; Session 1 of `claude/hist-340-greene-brief-prompt.md` in the Project). A chapter preview is a
reading order of pages that shows some of them differently from how they stand, **only when they are opened from the chapter**. Nothing in
any battle file, built page or course page changes, and nothing links to the preview: it is reached from its own start page,
`chapters/<id>/`, which asks search engines to leave it alone. Unlisted is not private: anyone with the address can open it.

A chapter is **promoted** when its `noindex` is false in the `Chapters` sheet: its start page then carries no `noindex`, links back to its course
page and drops the "preview" lines, and a course page may list it (`chapter_files` in `course.json`, see `courses/README.md`). `greene-southern-campaign`
was promoted on 22 Dec 2026.

## How a page knows

A page opened as `playbacks/<page>/?chapter=<id>` reads `chapters/<id>.json` before it starts (`WM.chapterId`, `WM.loadChapter`,
`WM.applyChapter` in `app/player.js`), finds its own entry (by `file`, its battle file's `id`) and applies it. It must be `?chapter=`
(the query), not `#chapter=`: the page rewrites the `#` part as it plays. Next and Back carry `?chapter=` on. Opened any other way, the
page never reads the file.

## Where it comes from

`tools/export_battles.py` writes `chapters/<id>.json` from eight sheets of `Sources and notes` (schema files in
`data/WarMapper battle data/schema/`):

| Sheet | What it holds |
|---|---|
| `Chapters` | the chapter: id, course, title, `order` (its pages, `;` between them; a page not yet built is skipped), `noindex` |
| `Chapter display` | how a page is shown from the chapter: `opens_at`, `clashes.from`, `clashes.result`, `battle_links`, and `playback.*` settings merged into the page's own (`playback.key.standard`, `playback.key.side_words`, `playback.presenter.offer`, `playback.boxes.read`, `playback.boxes.read_alone`, since 16 Dec 2026 `playback.symbols.marks` (Fix 13: `{unit id: {branch, echelon}}`, how a unit of a standard page is marked when the page is opened from the chapter: the Militia frame at Cowpens and Guilford), and since 12 Dec 2026 `playback.symbols.ship_scale`: the size of the ship mark on every page of the chapter, D-157) |
| `Chapter gates` | a gate (BP-47): the page and moment it stands at, its words, the verdict and its sources, the bridge |
| `Chapter display` `gates.off` | a page's gates that are switched off (Fix 12, 15 Dec 2026): a list of gate ids, e.g. `["GRG0"]`, set on the page's row. The chapter file leaves them out; their rows (`Chapter gates`, `Objective status`, `Chapter plans`) stay in the sheets. The exporter stops on an id that is not a gate of the page |
| `Objectives` | each side's objectives (BP-48), with where they are stated |
| `Objective status` | an objective's status at a gate: not yet tested, on track, at risk, met, failed; one line of why; its sources |
| `Chapter plans` | what each side intends after a gate: a plan, a hope or an intent, with the letter or order it rests on (BP-50) |
| `Chapter boxes` | opening boxes (BP-49): they wait for Next (Morgan, 10 Dec 2026) |
| `Chapter view lines` | the boxes of a page shown in views from the chapter only (Fix 11, 15 Dec 2026): as View lines, with the same kinds (`line`, `heading`, `rule`, `group` and, since 27 Dec 2026, `plain`: an unnumbered line with no dash and no indent, for the sentences that set the context); and, since 16 Dec 2026 (Fix 14), a battle's one box of key events, lines only |

Two settings of `Chapter display` added 25 Dec 2026 for the Trenton chapter (D-475). A chapter that uses neither has the file it had.

- `step`: one bar of steps across the chapter's pages (Morgan: "One 1 to 4 bar across the pages"). Set it on every page of the chapter or on none: `views`
  on a page in views (each of its views is a step, by its own title), or the title of the one step that any other page is ("The battle"). The file
  then carries `steps`: `[{n, page, view?, title}]`. A page in views numbers its bar, its pane and its phone card through the whole chapter; a step
  of another page opens that page at that view; Back from a page into a page in views opens its last view; the button on the last view is "Start
  again"; `#vw=4` opens the chapter's view 4 on the page that holds it; the start page lists the steps. A page not in views (a battle) keeps
  its time bar.
- `regional`: a regional map under a battle, from the chapter only (Morgan: "New Jersey map only from the chapter"): `{"page": "trenton-lead-up-1776",
  "base": "nj76", "under": "r76t"}`, with `zooms` (`[from, to]`, as `bases[].region_zooms`) and `skip` (names to leave off) if wanted. The base `base`
  of another page of the chapter goes under this page's base `under`, as `bases[].region` does in a battle's own file (SR-36), with its lines, names and
  sources. Only these words are in the chapter file: the page reads the map from the other page's `battle.json` (`WM.addRegional`), so there is one copy
  of it, and a battle whose region cannot be read opens on its own map alone. The heights of the field are named only once its relief has come up.

`playback.symbols.split` (Fix 18, 16 Dec 2026; Morgan: "The info box states that Morgan marches north east, but the unit symbol on the map shows Greene"): `{"GC-GR": {"until": "GC-GR-03", "id": "GC-MO", "label": "Morgan", "echelon": "brigade"}}`. One track of a standard page that stands for a force under two commanders is shown from the chapter as two symbols: its rows up to and with `until` under the new id, name and size, and the rest as before; the first gives way to the second when the second comes on. No position is changed, and the page opened without the chapter is as it was. The export refuses an unknown track, a row that is not in it or is its last, an id in use, and an unknown echelon.

`playback.skip`, `playback.groups` and `playback.formations.on` (25 Dec 2026, Morgan: "please add this improvement"; Trenton's View 3): each replaces the page's own setting of that name when the page is opened from the chapter, a list as a whole. `skip` is the page's skips, so keep the page's own entry if it should still happen; `groups` `[]` draws every unit of a side by itself at any distance; `formations.on` `True` draws brigades as their divisions when seen from far out. The page opened without the chapter is as it was.

`python3 tools/export_battles.py --check` fails a status, a plan or a verdict with no source, a plan or a hope with no letter or order, and an
id it cannot find. `python3 tools/build.py` writes each start page. `python3 tools/build.py --preview <id> <folder>` writes a copy to host
elsewhere (Morgan's WarMapperWebPage site): `app/`, the chapter file and start page, and each page it opens, in the same folders.

## The file

```json
{"format": "warmapper-chapter/1", "id": "greene-southern-campaign", "title": "...", "course": "us-military-history", "noindex": true,
 "order": ["sc-orientation", "greene-carolina-campaign"],
 "sources": {"S1": {"author": "...", "title": "...", "date": "...", "citation": "...", "url": "..."}},
 "playbacks": [{"page": "sc-orientation", "file": "sc-orientation-1775-1781",
   "opens_at": "1780-12-20", "clashes": {"from": "1780-01-01", "result": ["SCC39"]},
   "playback": {"key": {"standard": true, "side_words": true}, "presenter": {"offer": true}, "boxes": {"read": {}, "read_alone": true}},
   "links": [{"kind": "next", "playback": "...", "title": "...", "label": "...", "from": "...", "to": "...", "unit": "day"},
             {"kind": "battle", "full": true, "playback": "cowpens", "...": "..."}],
   "gates": [{"id": "G1", "at": "1781-01-17", "eyebrow": "...", "title": "...", "scorecard": [{"side": "US", "side_name": "...",
              "objective": "...", "status": "at risk", "why": "...", "sources": ["S1"]}], "verdict": "...", "verdict_sources": ["S1"],
              "plans": [{"side": "CR", "kind": "plan", "text": "...", "basis": "...", "sources": ["S1"]}], "bridge": "..."}],
   "opening_boxes": [{"order": "A", "title": "...", "text": "- a line\n- a line", "sources": ["S1"]}]}]}
```

## What the page does with it

- `opens_at`: it opens at that moment (unless the reader's link gives one). `clashes.from`: clashes and events before it are left off.
  `clashes.result`: those clashes are drawn with their result, not as "battle ahead" (SR-60), because Next does not go to that battle.
- `links` replace the page's own Next and Back; a `full` battle link offers "Open the full battle", which opens that page as it stands, in a
  new tab (Morgan, 10 Dec 2026), so the chapter keeps its place. In a page in views (27 Dec 2026, D-171; Morgan: "Also provide a link to the battle.")
  the offer stands on a line of its own at the end of the page's opening paragraph: the first line of its first view, kind `plain`, no number. The
  exporter refuses the link where there is no such paragraph. On a phone, which has no box, it is in the text under the map. While the reader is
  away at the battle the leg waits where it was. The Greene chapter has one such link, on the campaign, to Cowpens; Guilford stays "battle ahead" (D-262).
- A gate stops the clock at its moment and takes the pane: the scorecard, the verdict, the plans, the bridge, then Continue (a gate within the
  page) or Next and the full battle (a gate at its end).
  The side names in the scorecard and the plans (`side_name`) are the page's own: the `short` name its `sides.<code>.short` playback setting gives, else the
  war's Sides row (Fix 20, 19 Dec 2026). So a gate on Guilford says "British" and one on the campaign "British and Loyalist", as the key does; Trenton, which has no
  setting, keeps the war's "Hessian and British".
- Opening boxes: big boxes over most of the map when the page opens, each placed where it covers the fewest forces, then the map's own
  buttons and key, then clashes and places; they wait for Next (or Play), fade over about a second, and play begins. On a phone they are
  one card at a time, swiped. They stay in the pane, folded. In presenter mode they come up one at a time.
- `boxes.read` with `boxes.read_alone`: SR-66's reading and placing for a page's stop bubbles, without the Punic lifecycle.
- Presenter mode (`presenter.offer`, off until the reader turns it on in Battle options or with P): the clock holds at every event, phase,
  leg, day's end, gate and the end; timed stops wait too. Space, Right and Page Down go on; Left and Page Up go back to the hold before.
- The key (`key.standard` with `key.side_words`): SR-70's key in this war's words: the sides by name, militia, the two flags.

- A page shown in views from the chapter only (Fix 11, 15 Dec 2026: the campaign, `greene-carolina-campaign`): `views` in the page's entry,
  which the page takes in place of its own (it has none). Written from `Chapter display` rows `views.from` (`legs`: one view for each of the
  page's Summaries rows of kind leg, with its title, text, sources and dates), `views.all` (view settings for every view, JSON) and `views.each`
  (a JSON list, one object a view: its `fit`, its `clashes`), and the **Chapter view lines** sheet (as View lines, with `chapter_id`). The
  exporter checks them as it checks a battle file's views. The page's own battle file and page are unchanged, so opened any other way it
  plays its legs and stops as before.
- A battle with a wide opening and a box of key events (Fix 14, 16 Dec 2026: `cowpens`; Fix 19, 17 Dec 2026: `guilford-courthouse`): `event_view` in the page's entry. The battle keeps its own
  clock, time bar, pane and menus; its battle file and page are unchanged, so opened any other way it plays as before. Nothing is placed here:
  every force, post and number stands at a row that this page or another already has, and the exporter copies the position from it. Written by
  `chapter_event_view` (`tools/export_battles.py`) from these `Chapter display` rows, and drawn by the code under "a battle with a box of key events"
  in `app/player.js`:
  - `views.from`: `events`.
  - `views.all`: `{hold_seconds, zoom_seconds, move_seconds}`: how long the opening stands after Play (2), the one eased move in to the field (3), and
    any later camera move (2.5). The clock waits for each, so no unit moves while the camera does.
  - `views.each`: `[{from, fit: [west, south, east, north]}]`: the ground the camera shows from each moment, fitted beside the box. The first starts with
    the battle; the camera moves only where the next one starts.
  - `views.opening`: `{fit, forces: [{page, track, row, label, field, echelon}], posts: [{page, place, flag}]}`: the opening's window and what stands in
    it. `field`: a force of this battle, whose symbol gives way to its own units as the camera goes in. `echelon`: the size mark here, where the other
    page's differs. A force whose row ends before the battle's day must carry that row's last date in its label ("Greene (31 Dec)"); a low one is
    drawn dashed with a question mark, as everywhere. A post needs a control row of its page that covers the battle's day.
  - `views.approach` (optional): `{track, row, with, from, to, seconds, wait_seconds, deploy_until, deploy_seconds}`: the track, and those named in
    `with`, is not drawn before `from`; while playing, the clock then steps to `to`, and the track comes on where its own rows put it at that minute, with
    the road behind it drawn whole (the one exception to SR-67); it covers the rest of its way to `row` in `seconds`, stands there wait_seconds, and,
    where the two deploy settings are given, opens into its line by `deploy_until` in `deploy_seconds`: every unit that starts from `row` slides out of
    the column together, with no stop. Moving the clock by hand steps over nothing.
  - Fix 19 (17 Dec 2026, `guilford-courthouse`; D-336 to D-340) added these, each optional and off unless set. None changes where a force stands or when; they say
    how its symbol travels between the places its rows give, and how fast the clock passes. The exporter refuses a wrong value.
    - `views.pace`: `[{from, rate}]`: the clock's minutes a second from each moment, at the page's opening speed. One rate passes into the next over about a second
      of play: up after the moment, down before it. Takes the place of `lead.rate` and `pace.quiet`. Not with `views.approach`.
    - `views.deploy`: `[{track, row, with, from, until}]`: a column that opens into line. `from` lies in the column's row `row`. Every unit whose first row is `row`
      slides out from under the column's symbol, and those named in `with` (on the map already, with earlier rows) from where their symbols stand, all in one eased
      move that ends at `until`; their names come on at the end. The units of the column are not drawn before `from`. How long it takes is the pace's to say.
    - `views.close`: `{track, with, minutes}`: units that join a column. When a unit of `with` has no more rows and the column `track` is on the map, its symbol slides
      into the column's in one eased move of `minutes` of the clock. A unit that is not named fades where it stood. The clock stops for neither.
    - `views.all` `glide: true`: a symbol set aside to make room slides there and back instead of jumping, and units that part from a higher unit do so while the
      clock runs. `edge: true`: a force whose road runs behind the box fades out at the box's edge and comes on at the other side. `tight: true`: a little less room
      between the lines of the box, for a title of two rows; the type size is not changed.
    - Where the battle has `playback.after`, its routes grow once the camera stands still in the stretch it falls in; give that stretch in `views.each`.
  - Fix 23 (20 Dec 2026; Morgan, SC-14: "Have it play faster, same as Cowpens"; SC-13: "shorten it to no more than 10 minutes", and his choice "A. Cut
    waiting first"). Guilford's `views.pace` runs the battle from 12:44 at 4.5 minutes a second (was 2.4: its symbols now cross the screen at about
    Cowpens's speed; numbers 7 and 8 come 1.1 s apart, the one pair under 2 s, by his choice), and `playback.after.grow_seconds` 4. Cowpens takes
    `glide` in `views.all`, as Guilford: a symbol set aside slides there, and units that part from or join a higher unit do it while the clock runs (with
    `glide` a unit's merge into a higher unit no longer stops the clock either); and `playback.pace.quiet` `{factor: 6, min_seconds: 1, ramp_seconds: 0.5}`.
    The campaign and South Carolina 1781 take `pace_seconds` (docs/battle-file.md, views), `run_on_seconds` 2, `fade_out_seconds` 0.5 and `ease_seconds` 2.
    The two `playback.*` rows are new allowed values of the sheet's `setting`.
  - `Chapter view lines` (view 1, kind `line`): one row a key event, numbered 1, 2, 3 in order of time. `tie` is the event and one of that event's position
    rows; the number stands beside that row, in the nearest place clear of every symbol and line, with a thin line to its spot from further out.
  - Presenter mode holds once, on the opening. A link to the battle's first moment opens on the opening; one to a later moment opens there.
- A page in views (battle file `views`, since 12 Dec 2026): its end gate is a step of its own on the page's bar, after the last view, and
  shows only when the reader steps to it (a view never ends by itself); presenter mode holds once a view and at the gate.

## Checks

`python3 tests/preview/check_preview.py` (add `--browser` for the browser part, about three minutes): every battle file and page the same as
`main`, but for a preview's own pages (status `preview` on `Playbacks`; `PREVIEW_ONLY` in `tools/build.py`: reached only from the preview's start page, each with `noindex`), which
are the preview's work and which no existing page may link to; no existing page names a chapter; the chapter files' rules; and, on a made-up chapter laid on four real pages (an orientation, a
campaign in legs, a battle and a phase-clock battle), the opening boxes clear of every force at 1440 by 900 and 1920 by 1080, one card on
a phone, Next, the clash filter, both kinds of gate, presenter mode, and each page unchanged without `?chapter=`.
