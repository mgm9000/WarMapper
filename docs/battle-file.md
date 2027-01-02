# The battle file

Every battle in WarMapper is one file, `playbacks/<battle>/battle.json`, and every battle's file has the same layout.
The playback pages read nothing else: units, where the sources put them and when, events, sources, the period maps
and the current map all come from it.

- Format name: `warmapper-battle/1` (the file says so in its first field; a page refuses a file with another name).
- Written by: `python3 tools/export_battles.py`, from the battle data: the CSV files in `data/WarMapper battle data/csv/` (a folder per war, read as one set of tables, and `Sources and notes`, which holds the sources every war shares), the master copy since 10 Dec 2026 (SR-23; before that, workbooks with the same sheets). Where this document says "the workbook", a "sheet" or a "workbook column", read the war's CSV files: a sheet is a file, a column is a column. Each column's type is in `data/WarMapper battle data/schema/`. The last section says which sheet each part comes from.
- Checked by: `pipeline/battlefile.py`. A file that breaks a rule below is not written, and
  `python3 tools/export_battles.py --check` checks the files as they stand.
- Read by: `WM.battle()` in `app/core.js`, and played by `WM.play()` in `app/player.js`. No battle has code of its own.

## Two rules that hold everywhere

**Places are longitude and latitude**, in that order, as `[longitude, latitude]` (WGS 84, the system GPS uses), to six
decimal places (about 10 cm). The one exception is a map that is not to scale, described under Maps.

**Times are dates and clock times**, written `1863-07-01T08:00` (or `1863-07-01T08:02:30`), or a date alone,
`1914-10-25`, when the record gives only the day. They are local time at the battle. A time the record does not
give is `null`.

## Layout

| Field | What it holds |
|---|---|
| `format` | `warmapper-battle/1` |
| `id`, `title`, `subtitle` | The battle's short id and its name as shown |
| `record` | Where the data came from: the folder of the battle data (`WarMapper battle data`; the field is still named `workbook`), and the campaign and battle ids |
| `time` | The stretch of time the playback covers and how time is counted |
| `view` | Where on the earth the battle is |
| `playback` | How this battle is played back: the settings the shared player reads |
| `opening` | The text shown before the first event |
| `sides` | The sides (two, or more in an orientation: the Cherokee as a third side in South Carolina) |
| `nations` | Optional: the nations within the sides, where they need their own name or colour |
| `units` | Every unit in the battle's order of battle, whether or not it is placed (in an orientation, since 27 Nov 2026, the forces on the move: one per side per movement) |
| `tracks` | One per symbol on the map: a unit and its recorded positions in time order |
| `events` | The named moments on the timeline |
| `links` | Optional. The campaign this battle is part of, or the battles inside this campaign (BP-34); the playback before or after this one in a course chapter (since 25 Nov 2026) |
| `clashes` | Optional. An orientation's clashes and captures, each tied to an event and drawn by who won it (since 25 Nov 2026) |
| `places` | Optional. Towns, villages, forts and ports, and who held each one when (an orientation's control markers, since 25 Nov 2026) |
| `sources` | Every source the file cites |
| `labels` | Names written on the map |
| `maps` | Period maps |
| `reconstructions` | Optional. Reconstructed base maps: maps WarMapper draws itself, from lines read off period maps |
| `base` | The current map's roads, water, railways and woods |

### time

```json
"time": {"unit": "minute", "zero": "1863-07-01T00:00", "start": "1863-07-01T07:15", "end": "1863-07-01T10:30",
         "focus": ["1863-07-01T07:30", "1863-07-01T10:15"],
         "calendar": {"first": "1863-07-01", "numbered": true, "days": 3}}
```

- `unit` is `minute` for a battle followed by the clock, or `day` for one followed day by day (First Ypres).
- `start` and `end` are the ends of the timeline. `focus`, if given, is the part the data covers best.
- `calendar.numbered` says whether the battle has agreed, numbered days ("Day 1"); `days` is how many.
  Where the start and end dates are disputed it is `false` and no day number is shown.

### view

`origin` is a point near the middle of the action. `extent` is `[west, south, east, north]`. `presets` are named
boxes of the same form that the playback can jump to.

### sides and units

```json
"sides": [{"id": "ACW-US", "code": "US", "name": "United States (Union)", "short": "Union", "colour": "blue"}]

"units": [{"id": "US-B1", "name": "1st Brigade, 1st Cavalry Division", "label": "Gamble", "side": "ACW-US",
           "nation": "United States", "branch": "cavalry", "echelon": "brigade", "sources": ["S02"],
           "assignments": [{"from": "1863-07-01", "to": "1863-07-01", "parent": "US-CAV1",
                            "commander": "Col. William Gamble", "strength": "About 1,600 strong"}]}]
```

- `branch` is `infantry`, `cavalry`, `artillery` or `naval`. A naval unit (transports, gunboats) is drawn as a ship, without a frame or Also `dragoons` (since 27 Nov 2026; redefined by Morgan on 24 Dec 2026, SR-73): a unit a cited source calls dragoons, drawn with the cavalry's one diagonal line and the word "Dragoon" in a wider frame. Until then it was used for mounted militia and drawn as the infantry cross with a horseshoe, which no map draws any more. Since 1 Dec 2026 also `elephants` (the land battles of the Second Punic War): war elephants. In a playback that sets `symbols.elephants` (the Punic Wars) they are drawn as an elephant in the side's colour with no frame and no echelon mark, as a ship is; elsewhere as the usual frame with no mark inside (the first mark, an arch inside the usual frame, could not be found on the map: Morgan, 1 Dec 2026).
  an echelon mark; its `echelon` is still required and means nothing.
  Since 16 Dec 2026 (Fix 13) also `militia` (Morgan: "Put 'Militia' inside the unit box, with no unit size symbol above unless it's known"): the side's
  frame, wider than the others, with the word Militia in it.
- `echelon` is one of `army`, `corps`, `division`, `brigade`, `regiment`, `battalion`, `squadrons`, `battery`,
  `company`, `section`, `detachment`, `headquarters`, or `unstated` (16 Dec 2026, Fix 13: a militia body whose size no source states; no mark is drawn).
  On the Revolutionary War maps the marks are ranks of command, not head-counts (Morgan, 16 Dec 2026): `army` XXXX, `corps` XXX, `division` XX,
  `brigade` X, `battalion` II; militia and partisans have no mark, or II. `detachment` (one dot) and `squadrons` (two dots) are not in that list.
- `assignments` say who the unit answered to, who commanded it and how strong it was. A unit that changed hands
  during the battle has one entry per period, with `from` and `to`.

### tracks and steps

A track is one symbol on the map. Most units have one track; a unit can have more (Gamble's brigade and its
skirmish line are two).

```json
{"id": "US-B1", "unit": "US-B1", "steps": [ ... ]}
```

A track may add: `label` and `echelon` (if the symbol's differ from the unit's), `parent` (the track this one is a
part of: a regiment inside its brigade), `hide_after` (take the symbol off the map after its last step; during play, a unit whose higher unit is still on the map slides into that unit's symbol over 2.5 seconds instead of vanishing, and one with no higher unit fades out over the battle's `rules.linger`, 2 minutes by default),
`hold_until` (keep it on until this time), `loose` (a scattered line: skirmishers), `off_map` (text saying where
the unit is when that is off the map), `nudge` (shift the symbol by this many screen pixels so it does not sit on
another).
**Since 4 Dec 2026 (R-2, the Punic Wars, SR-55)**, read only where `playback.lifecycle.on`: `end` (how the force leaves the record:
`{state, event?, into?, edge?, text?, sources?, approved?}`; `state` one of `stays` (the default), `retreats`, `destroyed` (with `event`, a
clash its side lost), `merges` (with `into`, a track), `leaves` (with `approved`, Morgan's word and date), `broken` (a battle's routed body);
`text` is the box's sentence) and `origin` (where a force that comes on after the opening came from: `{kind, track?, at?, text?, sources?}`;
`kind` one of `start`, `continues` (with `track`), `edge` (with `at`, [lon, lat]), `arrives`, `raised`). A step reached by a retreat carries
`retreat` (true). Settings: `lifecycle` (`on`, `stay_dim` 0.7, `strict`), `boxes.<kind>` (`seconds`, `hold`; kinds `engagement`, `retreat`,
`origin`, `merge`, `leave`, `broken`, `circle`, and since 4 Dec 2026 (R-10) `callout`: on a campaign in legs, set per page, a waypoint's
`callout` also shows as a box when its force arrives there, not only at the leg's end; since 6 Dec 2026 (C-8) `boxes.callout.tracks`, a
list of track ids, limits that to those forces) and, on an orientation, `trails.arrive_fade_seconds`.
**Since 5 Dec 2026 (C-3, every war, SR-62; Morgan, TB6):** a step may carry `about` (true; Positions column `faced_about`, optional: add it to a
war's Positions sheet when the first row needs it): the body faced about at this row, so a unit drawn as a line has its frame on the other side
of its line from the row before. No row sets it yet. With `rules.frame_side` "row" (the preset `all`) it is the only thing that moves a frame to
the other side of its line.
**Since 5 Dec 2026 (C-2, the Punic Wars, SR-61; Morgan, HM5):** `trail_keep` (optional): `{from?, until}`, two moments (from the Tracks
columns `trail_keep_from` and `trail_keep_until`, each a date or an event or clash id, read as that event's moment). On an orientation the

**Since 11 Dec 2026 (BP-50, the Greene preview, Session 5b; Morgan, 10 Dec: plans and hopes in the standard symbols, never drawn
as if they happened):** `intents` (optional, on a track): the plans and hopes of the force's commander, from the Positions rows whose
`intent` is `plan` or `hope`. Each: `{id, kind (plan or hope), basis (the letter or order that says so, with its date), show [from, to],
to [lon, lat] (the place it points at), via? (points its arrow passes, from the force toward `to`), label, place, callout, method,
confidence, location, sources, notes, review}`. **An intent is never a step:** no force moves along it, no route line is left, and the
checks of marches, pace and the connection rule do not see it. While the clock is within `show`, the page draws the standard arrow
ahead (dashed, in the side's colour) from the force's symbol to `to`, with a short word at its head ("Morgan: plan"), and, on a page
with the boxes of SR-55, a box headed "A plan, not a move" or "A hope, not a move" with the `callout` and the `basis`. The format check
fails an intent with no `basis` or no source, one rated `stated` or `high`, and one whose id is also a step. A file without the key is
unchanged: the format name stays `warmapper-battle/1`. Sheet: Positions columns `intent` and `intent_basis`; `tools/data_io.py`
(`intent_rules`) fails the same faults in the CSV files.
route lines of the track's legs that set out at or after `from` and before `until` stand at full strength until `until`, then fade as every
line does (`trails.arrive_fade_seconds`). Honoured only where `playback.trails.keep_allowed` (the preset `punic-wars`). No playback sets one
yet: C-4 sets Hannibal's march (T2a-HA), from the Ebro crossing (PWE-47) to the Ticinus (PWC-25). **Set by C-4 (6 Dec 2026)** on T2a-HA,
the first and so far only track that keeps its line.
**Since 5 Dec 2026 (C-2, the Punic Wars, SR-59; Morgan, ME5):** with `playback.boxes.side` on (the preset `punic-wars`), a box about one side
is set on that side's side of the line between the two sides' forces near it (within 420 px of what it points at): a force's own boxes
(retreat, leave, broken, merge, origin, callout) are its side's; a phase's box is the side of the rows its event names when they are all one
side's, else the event's `box_side`; a clash's engagement box is about both and placed as before.

A step is one row of the record: one unit, at one place, for one stretch of time.

```json
{"id": "P04",
 "start": ["1863-07-01T08:00", "1863-07-01T08:00"], "end": ["1863-07-01T10:15", "1863-07-01T10:15"],
 "show": ["1863-07-01T08:00", "1863-07-01T10:15"],
 "at": [[-77.24664, 39.83926], [-77.25122, 39.83078]],
 "activity": "Line of battle (dismounted)", "place": "McPherson Ridge: right resting on the railroad bed ...",
 "quote": "S02: \"placed in line of battle about 1 mile in front of the seminary\" ...",
 "method": "stated", "confidence": "medium", "time_basis": "Start: source states. End: inferred",
 "location": {"source": "map_read", "basis": "Read from the Bachelder 1876 first-day map ...",
              "confidence": "medium", "precision_m": 40},
 "sources": ["S02", "S01", "S09", "S18"], "notes": "...", "review": "Needs review", "battle": "GETT-D1-AM"}
```

- `id` is the row's id in the workbook, so anything on screen can be traced back to its row.
- `start` and `end` are what the record says, each as `[earliest, latest]`. `null` means unknown.
- `show` is `[from, to]`: when the playback draws the step. This is the playback's reading of the record
  (the middle of a range, say), kept apart from the record itself.
- `at` is the position: one point, or the points of a line from one flank to the other. A step with no `at` is a
  record with no known position.
- `via` is the road or route the unit took to reach this step, as a list of points. In a battle followed by the day, a step with a
- `via_basis` (since 27 Nov 2026), on a step with a `via`: `road`, the route was cut from a traced road of the playback's reconstruction
  (Routes column `along_recon`, the road's feature id or ids in order: the exporter takes the road from the point nearest the step before
  to the point nearest this one); or `straight`, a straight line between the two places because no source describes the road (an
  orientation's force with no route on record gets one, so it walks steadily over the days between). A `straight` route is drawn dashed.
  Either is `inferred` and `low` unless a cited source describes the road.
- `callout` (since 27 Nov 2026): one sentence, from the Positions row (column `callout`), shown in a bubble on the symbol when an
  orientation stops (at the end of a leg, a month or a year) after this step, and in the step's pane.
  `via` is reached by moving along it over the whole time since the step before; without one the move is a straight line on the
  last day.
- `on` holds the position on a map that is not to scale, by map id, in that picture's own pixels.
- `leaving` (true) marks a step reached by a route of kind `escape`: Follow lets the unit go off the screen from when it sets off.
- `via_on` holds the route (`via`) on such a picture, by map id, where the exporter works it out (see `xy_from` below).
- `method` is `stated` (a source puts the unit here), `inferred` (worked out from other facts) or `interpolated`.
- `confidence` is `high`, `medium` or `low`.
- `location` says how the position was found: `source` (`marker`, `map_read`, `sketch_read`, `modern_map`,
  `derived`, `estimate`), `basis` in words, `confidence` and `precision_m`.
- `virtual` marks a step that is not a record of this unit: a stand-in so the symbol has somewhere to start from.
  `shared` marks a step that is a record of the unit's parent.

Steps on a track are in time order.

### events

```json
{"id": "GE04", "start": "1863-07-01T09:00", "end": "1863-07-01T09:30", "at": "1863-07-01T09:30",
 "name": "Heth deploys", "text": "Archer forms south of the pike and Davis north of it. ...",
 "steps": ["P17", "P20"], "sources": ["S04", "S05", "S18"]}
```

`start` and `end` are the range the record gives; `at` is where the timeline marks it. `label` is a shorter name
for the timeline, `quiet` marks an event shown as a dot without its name, `steps` are the rows it rests on. `box_side` (optional, since
5 Dec 2026, C-2, SR-59: Events column `box_side`, a side code): the side a phase's box is about when the rows it names are of both sides
(the Metaurus's "Hasdrubal falls": CAR); read only where `playback.boxes.side` is on.

Since 23 Nov 2026 (BP-32) the player uses `steps` to tie an event to the map: the event's units are the tracks that carry those rows,
with the formations above them and the parts below them. While the event is current (until the next one begins, and no longer than its
record's end or 45 minutes, or two days in a battle followed by the day, after its mark), its units and their arrows stand out and the
other symbols are dimmed (Battle options: Highlight the units in the current event). How far is `playback.event_dim`: their strength, 0.32 unless set (Cowpens 0.7, since 24 Nov 2026); since then a unit eases between the two over about half a second instead of switching. Picking an event in the side pane moves the clock to
it and frames its rows; a unit's details list the events that name it. An event with no `steps` is shown as before, and the export lists
it (First Ypres: none of its 15 events names its rows yet). An event about a place with no unit (a bridge blown, a town taken empty)
cannot be tied to the map this way: that would need a place on the event, which the format does not have.

### summaries

Optional. A summary of a day or a week, shown when the playback stops at the end of one (see `day_pause`).

```json
{"kind": "day", "from": "1914-10-19", "to": "1914-10-19", "title": "The encounter",
 "text": "Four new German reserve corps strike the Allied cavalry screen. ...", "sources": ["S40", "S41"]}
```

`kind` is `day` or `week`; `from` and `to` are the dates it covers (the same date for a day). Where a day has no summary
the pause shows that day's events, and the units whose record changes that day, instead.

Since 27 Nov 2026 any playback may have an `end` summary: a battle shows it at the top of the pane once the clock reaches its end. A
summary may carry `bridge`, its last paragraph, shown under "What came next" and leading on to the Next button (the storyline gate,
below). A `leg` (since 27 Nov 2026) is a named stretch of days of a campaign orientation (`from`, `to`, `title`, `text`): the rows
define the legs, and the pane shows the leg's summary while it plays (see `playback.orientation.legs`).

An orientation (since 25 Nov 2026) has two more kinds. `year` covers a year (`from` its first day, `to` its last): the side pane shows it
while that year plays. `end` (one, `from` and `to` the playback's last day) is the closing summary, shown when the playback reaches its end.
Their `sources` are listed in the file's `sources`.

### clashes

Optional (since 25 Nov 2026). An **orientation** is a playback with no unit detail: a chapter's opening map of the key events of a
state or a theatre over years (the South Carolina chapter, 1775 to Cowpens). Its clashes are its symbols.

```json
{"id": "C25", "event": "T25", "kind": "fight", "won_by": "CR", "at": [-80.5432, 34.3285], "place": "Camden",
 "result": "Gates badly defeated by Cornwallis", "captured": "...", "captured_by": "CR", "ships": null,
 "disputed": true, "other": {"won_by": "US", "text": "...", "sources": ["S91"]}, "hypothesis": "SCH04",
 "method": "stated", "confidence": "medium", "location": {"source": "marker", "basis": "...", "confidence": "high", "precision_m": 300},
 "sources": ["S90", "S92"], "notes": "...", "review": "Needs review"}
```

- `event` is the event (in `events`) the clash belongs to: its dates, name and words come from there, and it comes onto the map at the
  event's `at`. An event with no clash is listed in the pane and on the timeline but draws nothing on the map.
- `kind` is `fight` (a clash of arms: crossed swords) or `capture` (a post, arms or stores taken with no fight recorded: a small flag), or
  `storm` (since 1 Dec 2026, the Punic Wars only: a fleet lost at sea in a storm, drawn as a dark cloud with a bolt at about the place the
  sources name; it has no `won_by`, `ships` is the side whose ships were lost, and it is left out of the wins by side and year; a movement may
  end at one, SR-33), or `aground` (since 2 Dec 2026, the Punic Wars only; Morgan, D-21 option A: a fleet ran aground and got off,
  drawn as a ship heeled over on a shoal line; like a storm it has no `won_by`, `ships` is the side whose ships ran aground, and it is left
  out of the wins by side and year).
- `line_to` (optional, since 2 Dec 2026): `[lon, lat]`. A thin dashed line is drawn from the clash's true place to this point, with a dot
  at its end: where the sources name a place but the event is set elsewhere (the Punic Wars' fleet aground at Meninx: the mark on the island
  the sources name, the line to the shoal where the fleet is drawn). From the Clashes columns `line_to_lat` and `line_to_lon`.
- `ahead` (optional, since 5 Dec 2026, C-2, SR-60; every war; Morgan, TT7): `true` on the mark of the battle the next page tells, drawn at
  the end of an orientation. It is drawn as "battle ahead": grey crossed swords in a dashed ring, its name beside it, no winner's colour or
  shape; "Battle ahead: the next page" in the key; left out of the wins by side and year; its box (shown at the page's last stop) and its pane
  say "Battle ahead" and "Next: " with the Next link's title. `won_by` stays on record (the next page shows it). From the Clashes column
  `ahead` (yes). The consistency check warns on a fight at an orientation's end, on a page whose Next is a battle, drawn with its winner.
- `won_by` is the code of the side that won (for a capture, the side that took it), or `indecisive` (a grey diamond).
- `ships`, a side's code: that side's ships fought there; a small ship is drawn beside the symbol (Morgan, 25 Nov 2026: orientations only).
- `disputed` (true): the sources disagree on the date or the result. The symbol carries a dagger. `won_by` is the reading the sources
  settle on (SR-19); `other` is the other reading, with its sources, and `hypothesis` the Hypotheses row that records it.
- `method` (`stated` or `inferred`) and `confidence` are how sure the result is; `location` how the place was found, as on a step.

How the player draws them. Each side has a shape as well as a colour, so colour is never the only cue: from the side's colour, red is a
square, blue a circle, black a triangle (`playback.orientation.shapes` can name others by side code), and a diamond in grey is no side.
A clash comes on at its event's mark (growing in over a moment while playing), stands out through its calendar month (larger, with a ring),
then stays on the map at full strength (Morgan, 25 Nov 2026), so the end shows the whole record. Symbols that would sit on one another are
set a little apart, with a thin line to the true place.

### places

Optional (since 25 Nov 2026). The towns, villages, forts and ports an orientation follows, and who held each one when.

```json
{"id": "CP01", "name": "Charleston", "kind": "port", "at": [-79.9311, 32.7765], "location": {...}, "sources": ["S90"],
 "control": [{"from": "1775-04-21", "held_by": "US", "basis": "Patriot committee in control", "method": "stated", "confidence": "medium", "sources": ["S90"]},
             {"from": "1780-05-12", "held_by": "CR", "basis": "The city surrendered", "event": "T16", "method": "stated", "confidence": "high", "sources": ["S90", "S92"]}]}
```

- `kind` is `city`, `town`, `village`, `fort`, `port`, `post` or `settlement`.
- `control` is in time order. `held_by` is a side's code, `contested` (no side firmly holds it) or `none` (since 1 Dec 2026: no one holds
  it, razed or left, as Selinus in 250 BCE; drawn as a plain town mark, "Held by no one (razed or left)" in its pane). Before the first row a fort or a
  post is not drawn; a town, village, city, port or settlement is drawn from the start, as a plain town mark (26 Nov 2026). Since 10 Dec 2026 (the
  Greene brief, whose towns come before their holders are read) `control` may be an empty list: the place is a plain town mark throughout. Each row carries its own `method`, `confidence` and `sources`, and `event` where an event changed it.
- The player draws a small marker of the side's shape and colour beside the place's name (a hollow grey diamond when contested); it grows
  for a moment when the place changes hands. Tapping it shows who held it when, with the sources. The closing pane lists who held what.

### links

Optional (since 23 Nov 2026, BP-34). A campaign followed by the day and the battles inside it, each followed by the minute, link to each
other: the campaign's file lists its battles, and each battle's file names its campaign.

```json
"links": [{"kind": "battle", "playback": "manila", "title": "Manila, 4-5 February 1899", "label": "Manila",
           "from": "1899-02-04T18:00", "to": "1899-02-05T20:00", "at": "1899-02-04T20:00", "unit": "minute"}]
```

- `kind` is `battle` (a battle inside this campaign) or `campaign` (the campaign this battle is part of). `playback` is the other
  playback's folder under `playbacks/`; `title` its title, and `label` the shorter name to show, if there is one.
- `from` and `to` are the other playback's own start and end (`time.start` and `time.end` of its file); `unit` its time unit.
- `at`, on a battle link, is where the battle opens from the campaign; left out, at its start, or at the campaign's date if that is later.
- The player shows a battle link on the campaign's timeline as a band over the battle's dates, lists the battles in the side pane, and
  while the clock is on a battle's dates offers to open it there (`#at=` in the address, as a copied link). A campaign link is offered at
  the top of the battle's side pane, and opens the campaign at the date on the battle's clock. A file with no `links` shows none of this.
- Since 25 Nov 2026 (the South Carolina chapter: the orientation, then Cowpens) two more kinds link playbacks that follow one
  another in a course chapter, from the `Next links` sheet. `next`, in the first one's file, names the playback that comes next: the
  player offers it at the top of the pane once the clock reaches the end ("Next in this chapter"), and it opens on its own opening view
  (wide, nothing drawn until play: SR-02, SR-04) unless the link gives an `at`. `previous`, in the next one's file, names the one before:
  offered at the top of the pane throughout ("Before this, in the chapter"), opening at its `at`, which the exporter sets to that
  playback's end unless the sheet gives another. Both carry `chapter`, the course chapter's id (`courses/<course>/course.json`).

Since 27 Nov 2026 the last playback of a chapter may lead back to its course page: a `next` link with `course` (the course id), `url`
(relative to the playback's page) and `title`, and no `playback` (Next links: `to_playback` `course:<course id>`). Next is offered on the
map as well as in the pane once the clock reaches the end (Morgan, 27 Nov 2026: "on the map and in the pane").

**The storyline gate** (27 Nov 2026). A chapter in `courses/<course>/course.json` marked `"gate": true` is checked by `tools/build.py`:
every slot has its playback built, every playback has an `end` summary with a `bridge`, each leads on to the next and back, and the last
leads on to the course page.

```json
"links": [{"kind": "next", "playback": "cowpens", "title": "Battle of Cowpens, 17 January 1781", "label": "Battle of Cowpens",
           "from": "1781-01-17T06:00", "to": "1781-01-17T08:30", "unit": "minute", "chapter": "greene-southern-campaign"}]
```

### sources

`"S02": {"title": "...", "author": "...", "date": "1863", "citation": "...", "type": "Primary: official report", "url": "...", "rights": "..."}`.
A period map's details panel is made from the source its `source` names.
Only sources the file cites are included, and every id cited anywhere in the file must be here.

Where a reader sees them (Fix 21, 19 Dec 2026; Morgan: "Build out a reference section in the info button"): the i button's panel holds "Sources for
this page" at every screen size: every source the page's rows cite, grouped by what it stands behind (events and results; positions, moves and
who held what; summaries and scorecards; units and commanders; other readings; the maps), with its author, title, date and the pages its
citation gives. An id with no entry here is listed by its number alone. On a small screen (860 px wide or less, or a phone on its side) that
is the only place: the pane and the text sheet draw no source tags and no lists of sources, on any page. No row loses a source id. On a small screen
the credit of a reconstructed map is not shown over the map either; its words open the i button's panel, above the sources.

### labels

`{"text": "Chambersburg Road", "alt": "Chambersburg Pike", "at": [-77.279316, 39.850271], "angle": 29, "level": 0, "kind": "road"}`

`recon` (since 27 Nov 2026): the reconstruction a name belongs to. Over a battlefield with a regional map under it (`bases[].region`),
the region's names show while the region is drawn and the field's once the field has faded in. A regional map's names come with it into
every playback whose base names it.

`kind` is `road`, `water`, `area`, `town`, `place`, `wood`, `landmark`, `ridge` or `hill`. A `ridge` is named along its crest
(give its `angle`), a `hill` with a summit mark; both are drawn in the brown of relief, ahead of road names, and a level-0 ridge or hill is
named even where units cover it (beneath them). `alt` is the other name: the period's
name where `text` is today's. `level` 0 shows first; higher levels appear as the reader zooms in. `angle` turns a
name to lie along its road or stream. `approximate` marks a place put down only roughly.

### maps

A period map that has been fitted to the ground gives each picture's four corners, in the order top-left,
top-right, bottom-right, bottom-left:

```json
{"id": "bachelder-1876", "title": "...", "credit": "Bachelder, 1876 · Boston Public Library", "source": "S18",
 "images": [{"file": "map_wide.jpg", "corners": [[-77.288689, 39.857702], [-77.193011, 39.856441],
                                                 [-77.194719, 39.779435], [-77.290397, 39.780696]]}]}
```

- A second picture marked `"detail": true` is a sharper picture of part of the same map.
- `from` and `to` give the dates a map belongs to (the official history's sketch for 22 and 23 October), or the times (Bearss's four phase maps at Cowpens, 06:00 to 07:11 and so on): a base with `series` shows the one for the moment on the clock.
- `fit` records how well the map was fitted.
- A map that is not to scale has `"georeferenced": false` and its picture's `size` in pixels in place of corners.
  It is shown as a picture in its own right, and steps carry their positions on it under `on`.
  A map fitted to the ground may come in several pieces side by side (`images`, none marked `detail`), so no piece is wider than a phone can show (4096 pixels); the player treats them as one sheet.
  In the workbook a picture not to scale can take its positions from a fit instead of from readings (Maps column `xy_from`, a fit file with the control points and crop): the exporter places every step and route on it.

- `iiif` says where the holding library serves the full scan as zoomable tiles (the IIIF image service), so the
  playback can show full detail when the reader zooms in: `service` (its address), `width`, `height`, `tile` and
  `scale_factors` (from the service's own description), `region` (the part of the scan the first picture shows, as
  `[left, top, right, bottom]` in scan pixels) and `reduced` (how large that picture is against the scan). A picture
  may carry its own `reduced`; tiles are fetched only once the reader zooms past what the pictures on screen can show.

Picture files sit beside the battle file.

### reconstructions

Optional. A reconstructed base map is not a picture. It is a set of lines read off period maps, which the page draws live in the manner
of a map of the time (toned paper, water in a wash with lines along the shore, double-line roads, a railway with its ties, period
lettering, relief shaded from elevation tiles). It stays sharp at any zoom and lies on the same ground as the units. It is always
labelled a reconstruction: the map-details panel (the i button) opens by saying so, and lists every layer with its source. Since
22 Nov 2026 no banner sits on the map itself (Morgan's choice); the sheet's own title, drawn on it when zoomed out, also calls it a
reconstruction. Tapping a line shows that line's own record.

```json
"reconstructions": [{"id": "manila-1899", "title": "Manila and vicinity, February 1899: a WarMapper reconstruction",
  "label": "1899 (reconstructed)", "about": "This is a WarMapper reconstruction, not a period map. ...", "credit": "...",
  "made": "2026-11-21", "review": "Needs review", "file": "data/recon/manila-1899.geojson", "sheet": [120.93, 14.52, 121.057, 14.681],
  "layers": [{"id": "shore", "title": "The 1899 shore, Vitas canal to Malate", "kind": "shore", "source": "S78", "link": "https://...",
              "link_label": "The engineer map (scan)", "method": "traced", "confidence": "medium", "from": "1899-02-04", "to": "1899-02-28",
              "how": "Read point by point from gridded crops of the scan.", "features": 2}],
  "features": [{"id": "MNL99-SHORE-1", "layer": "shore", "kind": "shore", "shape": "line", "at": ["12096364,1462496;13,-1;..."],
                "from": "1899-02-04", "to": "1899-02-28", "source": "S78", "method": "traced", "confidence": "medium", "precision_m": 30,
                "basis": "Read from gridded crops of the engineer map ...", "review": "Needs review"}]}]
```

- Every feature carries what a unit position carries (MS-2): its shape, the dates it holds for (`from`, `to`), its `source`, how it was
  read (`method`) and how sure it is (`confidence`, with `precision_m` and `basis` in words).
- `method` is `traced` (read point by point from the map), `AI-extracted` (separated from the scan by a program, then checked by eye)
  or `interpolated` (not on any map: a closing edge, a join).
- `confidence` is `high`, `medium` or `low`. A feature is `high` only when a cited source supports it and a person has checked it;
  if unsure it is `low`. Low-confidence shore lines are drawn dashed.
- `kind` is `sea`, `shore`, `river`, `stream`, `water`, `wall`, `road`, `rail`, `breakwater`, `blockhouse`, `boundary`, `detail` (the period map's
  own fine lines: street and block edges, dykes, field lines, hachures; drawn thin, from the zoom at which they can be read),
  `entrenchment` (field works; `side` is the code of the side that dug them, and they are drawn in a dashed red-brown line), `ink`, `wood` or `marks`.
- A `wood` (since 25 Dec 2026, Gettysburg 1863; Morgan, D-501: "Green tint, trees close up") is an `area` or `areas`, drawn as an even green
  tint, about a third strong. A tap in it shows its record. A map without woods has no layer for them and draws as before.
- A `marks` feature is a great many short lines, such as the trees of the woods, kept out of the battle file because there are too many to load
  with the page. Its `shape` is `area` and its `at` the box the lines lie in. `file`, beside the battle file, is named `<name>.marks.json` and
  holds `{"lines": ["lon,lat;dlon,dlat;...", ...]}`, packed as in `base` (`battlefile.marks()` writes it). The page asks for it the first time
  the reader comes within half a zoom of `from_zoom` (13.7 if none is given) with some of that box on the screen, and draws the lines like
  `detail`, under the roads, fading in over 0.6 of a zoom. The woods' tint then falls to half. If the file can't be had, the woods keep their
  full tint and the page asks again after 15 seconds. Give a large field several `marks` features, a square each, so a reader fetches only the
  squares looked at. A single-file page carries the marks files inside it. The check fails if a file is missing or a line leaves its box.
- An `ink` feature is a picture, not a line: every dark mark of a period map, kept as printed, with the paper made clear, laid over the
  reconstruction for the closest zooms, where the traced lines run out of detail (Manila: the War Department's 1898 plan of the city,
  with its blocks, public buildings and street names). Its `shape` is `area` and its `at` the picture's four corners, from the top-left
  clockwise. `file` is the picture, beside the battle file; `from_zoom` the map zoom it comes in at; `files`, optional, the same picture
  at several sizes as `[[zoom, file], ...]`, smallest first, each fetched only when the reader comes that close. It carries a source,
  method and confidence like any feature, and a tap on it shows them. A traced feature with `under` (the id of an ink picture) is the
  same thing drawn more coarsely: it fades out as that picture comes in, so nothing is drawn twice. A single-file page does not carry
  the ink pictures; it simply shows none.
  `shape` is `point` (`at` is one `[longitude, latitude]`), `line` or `area` (`at` is a list of packed lines, as in `base`: an area's
  first is its outline and the rest are holes), `lines` (several lines under one record: `at` is the list of them) or `areas` (several
  areas under one record: `at` is a list of areas, each a list of packed rings). `lines` and `areas` are for what a program takes
  from a scan by the thousand: one record, with its source, method and confidence, covers a district's worth, and `part` names the
  district. A `stream` may give `width_m`, its width on the ground, and `min_px`, the fewest screen pixels it is drawn across however far out the
  reader is (since 25 Nov 2026: a state's rivers stay visible on a map of the whole state); a `road` a `class` (`main` or `minor`).
- `boundary` (since 25 Nov 2026): a province line or an Indian boundary, drawn as a dash and dot in the map's ink (South Carolina: the Cherokee
  boundary as Mouzon draws it, and the lines with North Carolina of 1735-72).
- **A reconstructed map follows the clock** (Morgan, 25 Nov 2026: every reconstruction). A feature is drawn only on the days its `from` and `to`
  cover, compared by the day: a fort comes on when it was built, a boundary goes when the land was ceded (South Carolina: the Cherokee boundary
  until 19 May 1777, the day before the cession at DeWitt's Corner). Manila's and Cowpens's features cover their battles' days, so they
  look as before.
- Relief on a reconstructed map is shaded from elevation tiles of zoom 11 at most (`relief_zoom` on the reconstruction changes that),
  enlarged smoothly: finer tiles show today's buildings as bumps on flat ground. A base with `terrain` (see `bases[].terrain`) reads
  finer tiles instead and cleans the buildings out first, then draws its own relief and contour lines.
- A layer groups features of one kind from one source. Its `link` opens the original map the layer was read from.
- `sheet` is the edge of the reconstruction, `[west, south, east, north]`: nothing is drawn beyond it, and a border is drawn on it.
- A base shows it with `"recon": id` (see `bases`). Names for it are labels with `show: "recon"`.

### base

The current map, cut down to what the battle needs, from OpenStreetMap.

```json
"base": {"credit": "© OpenStreetMap contributors",
         "lines": [["road", "m", "Chambersburg Road", "-7724475,3983460;-1150,530"]],
         "areas": [["wood", "Biesecker Woods", "..."]]}
```

- A line is `[kind, class, name, points]`. `kind` is `road`, `rail`, `water` or `former-water`. For a road the
  class is its importance, from `m` (main) down through `p`, `s`, `t`, `u`, `r` to `v` (track). For water it is
  `river`, `stream` or `canal`.
- An area is `[kind, name, points]`; `kind` is `wood` or `water`.
- Points are packed to keep the file small: the first point, then the step to each next point, as
  `longitude,latitude` in units of 0.00001 degree (about a metre).

### views

Optional (since 12 Dec 2026, the Greene lead-up: `claude/greene-lead-up-session1-design.md` in the Project, decisions D-143 to
D-163). Morgan, 12 Dec 2026: "The reader will click 'next' to see each step in the slides." A file with `views` is a page in views: the bar
under the map holds Back, one step for each view (then the chapter's end gate, if the page has one) and Next, in place of the timeline.

```json
"views": [{"n": 2, "title": "Why Greene is sent south", "text": "...", "from": "1780-01-01", "to": "1780-12-02", "sources": ["S116"],
           "base": "rgn", "fit": [-82.2, 33.5, -79.5, 36.0], "clock": "1780", "clock_note": "January to 2 December",
           "tracks": ["GL-CW", "GL-SA"], "clashes": ["SCC16"], "flags": ["CP01"],
           "lines": [{"order": 1, "number": 1, "kind": "line", "text": "**Charleston**, 29 Mar to 12 May: ...", "tie": ["SCC16"], "sources": ["S116"]},
                     {"order": 4, "kind": "group", "text": "**Raids and skirmishes**", "tie": ["SCC17", "SCC18"], "sources": ["S116"]},
                     {"order": 5, "kind": "rule", "text": "...", "at": "1780-10-05", "sources": ["S116"]},
                     {"order": 6, "kind": "heading", "text": "While Greene rode south"},
                     {"order": 7, "number": 5, "kind": "line", "text": "...", "tie": ["route:GL-CW-03"], "sources": ["S116"]}]}]
```

- A view is its stretch of time (`from`, `to`; the same moment for a picture), its base (`base`, one of `playback.bases`), its camera (`fit`,
  the ground `[west, south, east, north]` kept in view beside the box; or `center` and `zoom`) and what it shows: `tracks` (blank: all),
  `clashes` (with those its lines tie; with neither, those of its stretch), `places` (blank: all) and `flags` (places drawn as held-town
  flags, or `true` for all; the others keep their squares and circles). `clock` and `clock_note` put words on the clock card in place of a
  date (Views 1 and 2: "Fall 1780", "1780"); without them it shows the day. `progress` (default: on where the clock card shows the day) is
  the thin line on the bar. `seconds` sets how long it plays, holds aside; `hold_seconds` how long the clock waits at a number (3.2);
  `ease_seconds` how long the camera takes to reach it on Next (2.5). Options added 13 Dec 2026 (the Greene lead-up, Fix 3), each off unless
  a view asks for it, so no other page changes: `no_trails` (true: no route line is drawn or kept), `solid` (true: no dashed route lines),
  `still_at` (a date: the forces stand where they were on it, from the first frame to the last; nothing moves), `fixed_routes` (a list of
  position ids: the move into each, tied by a `route:` line, is drawn as a fixed line from its number on), `steady` (true, with `seconds`:
  the force crosses the screen at one speed from its first move to its last, so the ride takes `seconds`; a wait takes no time and nothing
  holds), `clash_at` (a map `{"clash id": "place id"}`: the clash is drawn against that place's mark, within a symbol's width, and its row
  keeps the battlefield point), `clash_names` (clash ids drawn with their names) and `skip_names` (base-map names left off: `text`, or
  `text|reconstruction id` for one reconstruction's name; since 26 Dec 2026 also a clash's id: that battle ahead carries its name
  only where a place of the same name finds no room for its own, D-496), and `name_at` (Fix 4, 13 Dec 2026: a map `{"NORTH CAROLINA": [lon, lat]}`; the view draws that
  base-map area name at that place and keeps it over the map's crowding rule, so the place is chosen clear of every force, flag, number and
  clash; a view with no `name_at` is unchanged). In a view the clock card is one line, the date: its battle name, day count and second line
  are not drawn (`clock_note` still sets a second line where a view asks for one).
  Options added 13 Dec 2026 (Fix 5; Morgan: "Cycle through 1 to 6 at 2 seconds each", "Fade out the red movement line", "At the end of the
  sequence slowly move the map so that Savannah is in view", "The map doesn't move east or west"), each off unless a view asks for it:
  `beat_seconds` (a number: each numbered line has a beat of that many seconds, in place of the clock's pace and of `hold_seconds`: its
  number comes on, grows and shrinks once inside the beat, its box line lights, then the next; the clock steps to each line's moment; a
  picture's numbers play their beats too; a heading lights with the next numbered line and any other line with the one before it; a plan
  arrow whose line has a number comes on whole with its beat; the view ends one beat after the last number), `fade_routes` (position ids from
  `fixed_routes`, with `beat_seconds`: the fixed line comes on with its number and fades over the last `fade_seconds` of its beat, 1 unless
  set, so it is gone before the next number, and is not drawn on Back), `end_fit` (`[west, south, east, north]`: after the last beat of a
  view played through, the camera moves once, slowly, to show that ground beside the box, over `end_seconds`, 6 unless set, eased; Back
  shows the view at its own camera; the one exception to "nothing moves the map inside a view", for View 2 of the Greene lead-up) and
  `past_edge` (true: the map may go past the edge of its period map, which otherwise stops the camera, and the reader's drag, there; a
  view whose ground lies near that edge, with the box over the left of the screen, needs it).
  Options added 13 Dec 2026 (Fix 7; Morgan: "Greene's movement arrow ... should consistently be appearing ahead of his movement", "Speed up
  Greene's movement and info highlights by 20%", "Show Cornwallis move to Winnsboro, then fade out the movement line", and SOUTH CAROLINA on
  View 1), each off unless a view asks for it: `ahead_seconds` (with `steady`: the arrow ahead of a moving force runs the ground it covers in
  that many seconds of its ride, 40 px at the least, along its route and on across each stop into the next leg; it grows out from the force
  over those first seconds, SR-67, and shortens only into the last stop; never a whole leg; View 3: 2), `grow_seconds` (not with `beat_seconds`: each number
  grows for that long and shrinks for that long, in place of the page's own grow time, 1.6 on most pages; View 3: 1.33), `move_routes` (position ids from `fixed_routes`, with
  `beat_seconds` and `still_at`: that route's force stands where it set out (its last row's end) until its number's beat, is drawn along the
  route through the whole beat, at the eased share of it, and stands at the route's end after it (one move a force, never its first row,
  and a numbered line of the view ties `route:` to it); everyone else keeps `still_at`; with the route in `fade_routes` its line is drawn behind the force
  and fades over `fade_seconds` once it has arrived, the beat that much longer (without `fade_routes` the line stays whole, as a fixed line
  does); on Back the force is at the route's end and that line is not drawn; a still view draws no arrows ahead;
  View 2: Cornwallis to Winnsboro) and `name_leader` (`{"SOUTH CAROLINA": [label lon, lat, point lon, lat]}`: the area name is drawn at the
  first place and a thin line in the map's border ink runs from its edge to a dot at the second, inside the area; off under 1100 px wide, as
  `name_at`; View 1. Since Fix 8b, 14 Dec 2026, the value may be a list of 2 to 8 such places, tried in order: the first whose name and line
  are clear of the box, the map's buttons and cards, the forces, flags, clashes and numbers, the other names and the colony lines is used,
  else the last; View 1 lists two places west of South Carolina, then two at sea). `end_moves` (14 Dec 2026, Fix 7b; Morgan: "Show Gates HQ in the appropriate location prior to late November, and
  then show him move to Charlotte."; with `beat_seconds` and `still_at`): a list of chains, each a force's rows in their order, none its
  first; the force stands where the chain sets out (its row before) until the numbered beats are done, then each chain plays as a beat of
  its own, in order, the force drawn along the joined route at the eased share of it, the line behind it, faded over `fade_seconds` when the
  chain's rows are in `fade_routes`; the box keeps its last line lit; one move a force in the view (View 2: Gates, Hillsborough by Salisbury
  to Charlotte). `label_side` (15 Dec 2026, Fix 9; Morgan: "Place the Cornwallis label and unit symbol such that 'Cornwallis' is not overlapping events."): `{"GL-CW": "left"}` or `{"GL-CW": ["above", -20, -24]}`, a track id and the side of its symbol its name is drawn on in this view (`right`, `left`, `below` or `above`, taken even if another force is there, unless it would run off the map), with, if wanted, how far it is moved from there in pixels (dx, dy, each within 60: a thin tie then joins the name to its symbol); a page that is not in views never reads it (View 2: Cornwallis, above and 20 px left, 24 px up). **In every view, since Fix 7:** a box too long for its room at 16 px scrolls gently (0.6 s, eased) so that its current
  line stays in view, and starts each step at its top, the gate's box too; a box that fits never scrolls.
  Option added 23 Dec 2026 (Morgan: "on small screens i dont see "DE" or "MD" for those states"), off unless a view asks for it: `name_small`
  (`{"MD": {"at": [lon, lat], "lead": [[label lon, lat, point lon, lat], ...]}}`, either key or both, 1 to 8 places in `lead`) gives one area
  name its place on small screens. On a phone (under 768 px wide, or under 600 px high) `lead` is used: the name at the first clear place of the
  list, with a thin line to a point inside its area, as `name_leader`. On a screen 768 px wide and up and under 1100 (and at least 600 px high)
  `at` is used, as `name_at`. From 1100 px wide up `name_at` rules as before, so a name that needs a place there is listed in both. A name the
  setting does not list, and a view without the setting, are drawn as before. Views 1 and 3 of the Greene lead-up set it for MD and DE.
  Options added 25 Dec 2026 (D-475, for the Trenton chapter), each off unless a view asks for it: `side_colours` (true; Morgan: "The two plans in red
  and blue"): each number, in the box and on the map, takes the colour of the side of the force its line is tied to, and a heading that of the first
  numbered line under it. Every numbered line of the view must be tied to a force (a position, a move or a plan). `plan_marks` (true; Morgan: "Plan
  numbers beside the force"): the number of a line tied to a plan or a hope stands beside its force's symbol, not halfway along its arrow, and the
  arrow carries the one word "plan" (or "hope") on its line, with no name at its head. An arrow too short for the word has it beside the line; a
  word keeps its place once it is drawn. In a view in beats, tie the line to the plan and not to the force's position: the arrow then comes on with its number.
  A force may have two plans at once (D-492, Washington's two columns): tie the line to one, and the other, tied to no line, comes on with it;
  with `plan_marks` the two carry the word once.
  The bends of a plan's arrow are the `via` column of its Positions row; a Routes row is not read for a plan.
  Options added 15 Dec 2026 (Fix 11, the campaign's legs as views from the chapter; Morgan: "There is far too much delay between each movement",
  "Show the consolidated info box for 3 seconds after the last event, fade out the info box, then transition to the new info box for the next
  section"), each off unless a view asks for it: `pace` (true, with `steady` and no `seconds`: the ride is at the page's own speed,
  `orientation.march_px_second`, SR-65, so its length comes from the ground, not from a number of seconds), `space_seconds` (with `steady`:
  each numbered line comes on at least that long after the one before; the time comes from the waits between them, the clock running
  through them while the forces stand; where two fall on one moment with every force standing the clock waits that long; where a force is on
  the move between them it is never halted and the number comes on when the clock reaches it, sooner: the plan reports these as `tight`;
  Fix 11: 2), `run_on` (true: after its last number the box stays `run_on_seconds`, 3 unless set, fades over `fade_out_seconds`, 1 unless set,
  and the next view's camera move begins by itself, its box fading in while the camera eases; never past the last view, so the gate or the
  next page waits for Next; a Next in those seconds starts the fade; presenter mode holds there, once a view, until Right; a run-on first
  view opens with the camera's ease from the page's opening view), `pane_events` (true, or the list's heading, "In this leg": the pane lists
  every event of the view's stretch and, folded, every event of the page, each a button that opens its view at its end with its clash's
  detail), `read_first` (27 Dec 2026, D-171; true, in a view that opens on an unnumbered `plain` line: the map waits, no force moving and no number on, until
  the plain lines before the first number have been read, at 3 words a second and never under 4 s, from the moment the camera stops; a link under them does
  not count, Next event runs over the wait, and a phone with its text closed does not wait), `word` (what a step is called in the pane, the phone's card and presenter mode: "Leg"; View unless set) and `dates` (words after
  the box's heading: "17 to 25 Jan"). `pace_seconds` (Fix 23, 20 Dec 2026; Morgan, SC-13: the Greene chapter in no more than 10 minutes; with
  `pace` and `steady`, one number set on every view of the page): the marches of all the page's views together take this many seconds, at one
  speed on the screen from the first view to the last. The speed is worked out once for each size of the map, from every view's marches
  measured at that view's own camera, so the page takes as long on a wide screen as on a narrow one (at `pace` alone it took a quarter longer
  with the text pane hidden, and half as long on a phone). The campaign: 74; South Carolina 1781: 88. A line's `tie` may also be `place:<place id>` (the number stands beside that place's mark; the line
  needs `at`): Cheraw, where no force of the campaign stands. **In every view, since Fix 11:** where the steps' titles would take two rows of
  the bar, the steps show their numbers alone, the title on hover. The box is drawn after the clock's last step, so a view's
  last line lights when the view ends.
  **In every view, since Fix 5:** the forces, their plan arrows, the numbers and the fixed lines are not drawn while the camera eases to
  the view (on Next and on Back); they come on once it stops, and the clock starts then.
- **How a view plays.** On Next the camera eases once to the view, then the clock runs from `from` to `to` and holds. Nothing moves the
  map inside a view (SR-58; one exception, a view's `end_fit`), and a view never ends by itself. The clock runs so the fastest force on the move crosses the screen at the
  page's pace (`orientation.march_px_second`, SR-65), and a stretch with no move at a month a second (`orientation.month_seconds`). Back
  shows the view before whole, at its end.
- **Lines.** `kind` is `line`, `heading`, `rule` (between two rules, no number: Congress's decision), `plain` (Fix 12b, 15 Dec 2026: an unnumbered line drawn with no dash and no indent) or `group` (one line for several
  clashes drawn on the map: "Raids and skirmishes"; with a `number` and an `at`, its clashes come on together at `at`, none before, and grow and shrink once with
  its number, which has no mark of its own). `**words**` are bold. A line with a `number` is one mark with the number
  on the map: it stands beside its `tie` (a clash, an event with a clash, a force's position, the move into a position written
  `route:<position id>`, on the route, or a plan, on its arrow). When the clock reaches the line its number comes on, grows and shrinks once
  while the clock waits (the year reveal's timing), and stays. A line is current from `at`, or from its tie's moment; lines to come are pale.
- **The box** sits on the left under the map's own buttons and above the key (folded to one line), at the largest of 20 to 16 px that
  fits; a view that does not fit at 16 px is not made smaller (it scrolls, and the check reports it for Morgan to cut). One exception (D-423, 24 Dec
  2026): a `tight` box (Guilford) that would scroll is first set closer and made only as much wider as it needs, never past 470 px. Sources are never in
  the box: the pane gives the view's text, each line with its sources, the clashes of a group line with their dates and sources, and all the
  view's sources. On a phone (860 px wide or less) there is no box: a one-line card names the view and the list is in the pane, without its sources
  (Fix 21: see `sources`).
- **Presenter mode** holds once a view (and at the gate). Right, Space and Page Down go on; Left and Page Up go back, with presenter mode
  on or off. A link to a view carries `vw=N`.
- **A number at several places** (Fix 18, 16 Dec 2026; Morgan: "Make 'Supply' number 6 and show number 6 on the map near Oliphant's Mill and Salisbury"). A numbered line whose ties are all `place:` ties, two or more, has its number at each of them, coming on together at its `at`. Any other numbered line still has exactly one tie that is drawn.
- The format check fails a numbered line with no tie that can be drawn, a number on a heading or rule line, a numbered group line with no `at` or no clash to tie, numbers out of order
  (1, 2, 3 ... in each view), a tie to an id the file does not have, a group line that names anything but clashes, a line without a source
  (but a heading), and a view naming a base, track, clash or place the file does not have.
- From the data: the playback's Summaries rows of kind `view`, in sheet order (the Nth is view N); Playback settings `stepper.N.*` for
  each view's base, camera, clock words and what it shows; the **View lines** sheet (each war's book) for its lines. A playback with no view
  rows has no `views`, and nothing of this runs on its page.

**Also since 12 Dec 2026:** a track may carry `frame` (`empty`: the frame drawn with nothing inside it, no branch mark and no HQ: Greene at
West Point; Tracks column `frame`), and a step `label` (the force's name on the map from that row on: "Southern Army (Gates)"; Positions
column `label`). `playback.symbols.ship_scale` (D-157; 1.7 unless set) is the size of a fleet's sailing-ship mark; on an orientation that
sets it, a naval force is drawn as that ship in its side's colour ("French ships", "British ships").

## playback

The rules of a playback are the same for every battle and live in `app/player.js`: where a unit is between two
steps, how symbols and names are laid out, the side panel, the timeline. What differs from battle to battle is
set here. Everything is optional; a battle file with no `playback` section plays on the current map with the
defaults.

```json
"playback": {
  "page_title": "Trenton 1776 Playback", "style": "tactical", "scale_bar": "yards", "rate": 3,
  "lead": {"share": 0.30, "rate": 18, "step": 5},
  "follow": {"min": [700, 520], "margin": 90, "exclude": ["T-HE-PKFER"], "empty": "march"},
  "bases": [{"id": "mod", "label": "Current map", "short": "Today", "current": true},
            {"id": "sk", "label": "1776 sketch", "short": "1776", "map": "wiederhold-1776"}],
  "zoom": {"max": 8, "follow_max": 2.2, "labels": 0.12, "towns_until": 0.09},
  "about": ["..."]
}
```

| Setting | What it does |
|---|---|
| `style` | `orientation` for an orientation (clashes and places, no units: see `clashes`; since 25 Nov 2026), `tactical` for a battlefield (larger symbols, a question mark on a loose position) or `operational` for a front (smaller symbols, thinner roads). Defaults from `time.unit`. |
| `borders` | Optional (since 14 Dec 2026, Fix 8 of Morgan's review of the Greene lead-up). One page's own style for the colony and province lines of every reconstruction it draws: `dash` (dash and gap in line widths, e.g. `[4, 2]`), `width` (pixels at zoom 5; 1.45 times at zoom 9 and 2.2 times at 13) and `opacity`. Without it a page draws the dot-dash `[5, 2, 1, 2]`, 1.1 px at zoom 5, at 0.85. Since Fix 8b (14 Dec 2026; Morgan: "Continue to draw dotted lines west"): `unrun`, a list of boundary feature ids drawn dotted (a line a charter, proclamation, order or agreement had set but no one had run by the page's time), in round dots of `dot_width` px (1.3 times `width` unless set) spaced by `dot_dash` (default `[0, 2.4]`, in line widths); the rest stay dashed. The format check refuses an id that is no boundary of the file's reconstructions. Only the Greene lead-up sets it, so no other page changes. |
| `scale_bar` | `yards` or `km`: the measure the scale bar writes first. The other follows under it, and both change as the reader zooms. |
| `question_mark` | What marks a unit as doubtful (a question mark, a dashed symbol): `location`, how sure the place is, or `overall` (the default). |
| `clock_title` | The battle's name in the date box on the map. Defaults to `title`. |
| `rate` | The play speed the page opens at: it opens on the time step nearest this many time units a second. The step button then sets both how far the back and forward buttons and arrow keys move and how fast it plays (one step a second). A battle followed by the day may set a rate below 1: with the 1-day step it then plays that many days a second (Ypres: 0.5). |
| `lead` | Squeezes the stretch before `time.focus` (a night march before a fight) into a `share` of the timeline, played at its own `rate`, with arrow keys moving `step` units. `until` (a time) ends the faster play earlier, so a march that matters plays at the normal rate; the timeline keeps its `share`. On an orientation only the `share` acts (the clock keeps the orientation's own pace); since 6 Dec 2026 (C-4) a year is named on the bar there only where its name has room: `pw2-hannibal-march` puts its prologue, 237 to 221, in 0.12 of the bar. |
| `time_note` | A line under the clock from a given time on (`from`, `text`). |
| `follow` | Shows the Follow button: the camera keeps the units in view. `min` is the smallest box it frames, in metres; `margin` the space around the units; `exclude` tracks it ignores; `empty` the preset shown while no unit is placed. With Follow on, + and - tighten or widen the camera; zoomed in, it centres on where the action is: where opposing units are within `contact` metres of each other (800 by default on a battlefield, 5,000 on a front), otherwise where units are moving. | It frames every unit on the map now and every unit due on it within `lookahead` minutes (30 by default; not used for battles counted in days), so a column still far off is in view before it arrives and the camera closes in as the forces meet. `ease` is how quickly the camera catches up (0.1 of the way each frame by default). When play is first pressed from the opening view, the camera glides in slowly from the whole map over `glide_seconds` (6 by default), at `glide_rate` (the share of the way it closes each frame, 0.03 by default). `hold_until` (a time) keeps the camera on the wide opening view until that moment, so it does not close in on the first unit and pull back out as the rest come on; the glide starts then (Cowpens: 06:12, when Morgan's lines are on the map). **Since 5 Dec 2026 (SR-58) a battle with Follow and no camera plan is driven by the calm camera** (`camera.calm`, below): `min`, `margin`, `exclude`, `side_from`, `wait`, `hold_until` and `contact` keep their meaning; `lookahead`, `ease`, `glide_seconds` and `glide_rate` are read only where `camera.calm.on` is false.
| `follow.pause_seconds` | Optional (4 by default). Moving or zooming the map by hand pauses Follow for this long after the last touch; it then carries on, keeping the reader's zoom. On a fitted period map with no detail to stream, Follow comes no closer than about 2.5 screen pixels to a pixel of the picture. |
| `skip` | Optional list of `{from, to, after_seconds, note}`. While playing, after `after_seconds` (2) inside the stretch the clock jumps to `to`, showing `note` (Trenton: the night of the crossing). Moving the clock by hand is not affected. |
| `follow.side_from` | Optional. By side code, a time before which Follow leaves that side out of what it frames (Trenton: the garrison sleeps while the army crosses). |
| `views` | Named views as buttons, each a `preset` from `view.presets` with a `label` and `short` label. The first is the opening view. |
| `opening_zoom_out` | Optional. Since 24 Nov 2026 every battle opens zoomed out, at Morgan's request, so the reader sees the ground around the battle first: the page stands this many zoom levels wider than its first view (or than the whole battle, with no views), 1 unless set (twice as wide; 0 turns it off). Once play is pressed the camera eases in: by Follow where the battle has it, otherwise to the first view. A link to a moment or a view opens there, as before. Not on a picture not drawn to scale, which has no ground around it. Since 5 Dec 2026 (SR-58) a battle with Follow and no camera plan opens on the whole action instead (every unit, wherever it stands at any time in the playback), so this setting is read only without Follow, or where `camera.calm.on` is false. |
| `bases` | The maps the reader can put under the units, in button order (which one a battle opens on: see `start_base`). Each is the current map (`"current": true`), one period map (`"map": id`), the period map for the date on the timeline (`"series": true`: the maps that have `from` and `to`), aerial or satellite imagery (`"imagery": {...}`, below) or a reconstructed base map (`"recon": id`, one of the file's `reconstructions`: drawn by the page, never with the modern map under or around it, and with no fade slider). `backdrop` says what a period map lies on: `paper` or `current` (the current map shows around it). `clip` cuts the current map, or the imagery, to a period map's edge. `fade` adds the Fade map button. |
| `bases[].hidden`, `bases[].note` | Optional. `hidden: true` keeps a base off the Type of map menu; the map details (the i button) offer it instead, under "Other maps of this ground", with its `note` (a line on what it is) and a link to the original where its map's source has one. Opened that way, its own map details offer the way back to the main base. At least one base must be on the menu. Added 22 Nov 2026 (Manila: the Signal Corps map and the plain reconstruction). |
| `bases[].of` | Optional. Names another base. This base is not on the base bar: the 1:1 button on that base opens it where the reader is looking, and that base's button brings the reader back (Trenton: Faden's engraving as printed, behind the fitted 1777 map). Such a map carries a `lookup` table (place to picture pixel) for the hop. |
| `bases[].region` | Optional (since 27 Nov 2026, Morgan's option B). On a reconstructed battlefield base: the id of another base, a reconstruction with `terrain.extent` (usually `hidden`), drawn under it as the regional map. The reader can zoom out to the region's extent; the battlefield's lines and terrain fade in by the zoom, from where its terrain covers a quarter of the window's width to where it just covers the window, and the region's names give way to the field's. The regional reconstruction is one another playback of the war owns: the exporter includes it (first, so it is drawn underneath) and its names. With `groups` (one symbol a side when zoomed out) and an `opening_zoom_out` of about 4, a battle opened by Next starts on the region and eases in to the field. Points of the regional map and its names are checked against the region's extent, not the battle's. |
| `bases[].region_lines`, `bases[].region_zooms` | Optional (since 10 Dec 2026, the Greene brief). On a base with a `region`. `region_lines: "keep"` draws the field's lines at full strength at every zoom; only its terrain fades in. It is for a region that leaves the field's ground empty, so the two maps meet along a seam and read as one map (`seaboard-1776` round `sc-1775`). `region_zooms: [from, to]` moves the fade: zooms counted from where the field's terrain just covers the window (`[-2, 0]` unless set). No earlier page sets either. |
| `bases[].coast_from` | Optional (since 12 Dec 2026, Fix 1 of Morgan's review of the Greene lead-up). On a base with `recon`: the id of another of the file's `reconstructions`. The base draws that map's sea and coast (features of kind `sea` and `shore`) with its own, and nothing else of it. It is for a map that leaves part of the sea to another: `seaboard-1776` draws nothing inside its seam with `sc-1775`, so shown alone (the base `thr`: "the theater map alone") it drew the sea off the Carolinas as land. The check fails where a base's maps leave open sea off the Carolinas undrawn (`sea_drawn_rules` in `tools/consistency_check.py`; pixel by pixel in `tests/preview/check_preview.py --browser`). No other page sets it. |
| `bases[].lines_from` | Optional (since 14 Dec 2026, Fix 8 of Morgan's review of the Greene lead-up: "Show the borders of the colonies using dashed lines on all these maps"). On a base with `recon`: the id of another of the file's `reconstructions`. The base draws that map's colony and province lines (features of kind `boundary`, each with its own dates and record) with its own, and nothing else of it. It is for a map that leaves an area's lines to another: `seaboard-1776` draws no line inside its seam with `sc-1775` (the Carolinas), so the lead-up's theater map alone (`thr`, Views 1 and 3) names `sc-1775` here and draws its North Carolina, South Carolina and Georgia lines, and Virginia and North Carolina west of 77 W: Mouzon's where he draws them, elsewhere today's state lines, as sc-1775's own records say. Since Fix 8b (14 Dec 2026) the lead-up's `r75t` (View 4 and the gate) names `seaboard-1776` here, for the colony lines beyond sc-1775's sheet. Both kinds of line are drawn: the dashed `-bound` layer and, where the page sets `borders.unrun`, the dotted `-boundu` layer. The lines are not copied: where both maps are on screen (a base with that map as its `region` or its own) nothing is drawn twice. |
| `bases[].region_fade` | Optional (since 1 Dec 2026, the land battles of the Second Punic War). On a base with a `region`: a list of the regional map's line kinds (`["stream"]` at the four land battles; `["stream", "water", "bank"]` at Lake Trasimene since 3 Dec 2026, so that the region's coarse lake gives way to the sheet's own shore) that fade out as the field's own sheet fades in. A kind is matched against the start of the region's layer names (`stream`, `streambank`, `water`, `bank`). Without it the regional map's rivers stay drawn under the field, which is right where the field draws no river of its own and wrong where it draws the same river more finely: the two lines would show side by side. No earlier battle sets it. |
| `bases[].terrain` | Only on a base with `recon`: the terrain version of that reconstruction, which shows more of the ground the closer the reader looks. The page reads the elevation tiles of `hillshade` once, over `extent`, and a background worker cleans them and keeps the surface. From it come one relief picture (shading, a tint that deepens with height and, beyond the sheet, today's sea); contour lines for what is on screen, made afresh as the reader moves or zooms, sampled a few screen pixels apart so they stay smooth curves at any zoom; and spot heights for the summits on screen. `zoom` is the tile zoom read (12 by default, about 37 m a pixel at Manila: the cleaned surface holds nothing finer). `extent` is `[west, south, east, north]`: the ground worked. Left out, it is the reconstruction's `sheet`. Set wider than the sheet, the terrain runs on past the sheet's edge so the map fills a window of any shape; the sheet's frame gives way to a thin dotted line where the traced maps stop, and the reader can go no further out than where the extent just covers the window, nor past its edge. `open_m` takes off every bump narrower than that many metres before anything else (the tiles are a radar surface and carry buildings; 230 by default); `smooth_m` smooths what is left (60); `relief` exaggerates the heights for the shading (4); `tint: false` leaves the height tint out. `steps` is `[[zoom, metres, metres of the heavier lines], ...]`, lowest zoom first: from each zoom the contours close in to that interval (default `[[0,20,100],[11.2,10,50],[12.4,5,25],[13.4,2,10],[14.4,1,5],[15.6,0.5,5]]`; the third number is five times the second if left out). The heavier lines carry their heights; lines at half metres are drawn dashed, as form lines. `doubt` marks doubtful ground: a rise of more than `rise_m` (2.5) above ground lower than `below_m` (9) that is narrower than `across_m` (600) is, on a delta under a modern city, almost always a mass of buildings the cleaning could not take off, so its contours are drawn dotted, at whole metres only and without heights; `doubt: false` turns that off. `about` replaces the panel's account of what the heights are and how they were cleaned (the default is Manila's, a radar survey under a city), and `beyond` its sentence on the ground past the sheet's edge (Cowpens, 24 Nov 2026: the US tiles are a survey of the bare ground). `spots_from` is the zoom from which spot heights show (12.6); none is given on doubtful ground, nor where the cleaning took off more than 3 m on average. The map-details panel says what all this is: today's ground, cleaned, not a survey of 1899. Added 22 Nov 2026 (Manila); `extent`, the three-part `steps` and spot heights later the same day. |
| `bases[].terrain.picture` | Optional (since 23 Dec 2026, Morgan: the relief drawn once). `{"relief": file, "heights"?: file}`: this terrain's relief ready made, so the page need not work it out. `relief` is the picture the page would have painted, for every zoom. `heights` is the cleaned surface in one small file, from which the page draws contours and spot heights live, as it does without it; it is fetched only when the map is shown in its own right, and left out for a map that only ever lies under a field, which has no contours (a reader who opens that map alone, from the i button, gets its contours from the tiles). The page then asks for no elevation tile. Without the field, or where a file cannot be had or read, the page reads the tiles as described above. Not a setting: `tools/export_battles.py` writes it while the files in `assets/relief/` are up to date with the terrain's settings and with the relief code (`tools/make_relief.py`). The files are shared by the pages that use the same map. |
| `bases[].imagery` | Imagery streamed from a tile service while that base is shown: `tiles`, the https address of one tile with `{z}`, `{x}` and `{y}` in it (standard web-map tiles); `credit`, the provider's required attribution; `max_zoom`, the deepest level the service has (the map enlarges past it); and, for the map-details panel, `name`, `about`, `rights`, `date` and `link`. Names from the current map are drawn over it. The page needs no key for it, so only services free to use without one belong here. |
| `bounds` | A map id: the edge of the battle's own maps. The Fit button frames it, and without a `surround` the reader cannot zoom out past it. |
| `modern` | The modern map: today's topographic map from a tile service. It is what a `current` base shows, it shows through a period map that is turned down, and it lies around a period map where that ends, so the reader can zoom out past the edge of the sheet. `tiles`, `credit`, `max_zoom`, `name`, `about`, `rights` and `link` as for `bases[].imagery`; `reach` is how far out the reader can go, in widths of the bounds map (4 by default, or 2 widths of the battle's extent where there is no bounds map). Under a period map at full strength the tiles are asked for only while part of the screen lies beyond the picture. The battle's own `base` data is the fall-back: it is drawn in place of the modern map if the service cannot be reached (four failed tiles), so an offline copy still has a current map. On the modern map the battle's `road`, `water` and `town` labels are left off, since the map names those itself; landmarks, ridges, hills, places and woods are still named. A map that is not to scale cannot have the modern map around it. |
| `controls.options` | Optional (17 Dec 2026, Fix 17; every page, by the preset `all`). True: one Options button, at the top of the buttons on the right of the map, in place of the row of menus over it. It opens the text pane's place (a phone's text sheet) on Type of map, Follow the action, Map options and Battle options, one under another, less what the page does not have; the controls keep their names, keys and effects, and the address carries `map=` and `boxes=` as before. "Back to the text", the button again or Escape closes it, and so does anything that opens the pane on something to read (a unit, the i button, a gate, a summary). The camera and the info boxes keep clear the room the row took, so no view moves, and the stack of buttons is no taller with Options in it than without. Without it the row of menus is drawn as before |
| `start_base` | The id of the base a battle opens on. Left out, the exporter gives it the battle's first reconstructed map on the Type of map menu, if it has one (since 24 Nov 2026, SR-02); otherwise the rule is: a period map if it covers all of the opening view (the first of `views`, else the extent), otherwise the current map. |
| `zoom` | Zoom levels in screen pixels per metre: `max`; `follow_max`; `fold` (below it, units fold into their parent); `labels` (from it, level 1 names show); `towns_until`; `landmarks_from`; `woods_from`; `full_names` (from it, a place's other name shows); `minor_roads_from`; `force_names_from`; `phone_names` (on a phone, below it, artillery, detachments and other small parts show no name; default 0.6, or `full_names` for an operational battle). |
| `keep_names` | Place and wood names that are never dropped for want of room or for being zoomed out (D-613). Each stays in its usual place while free, else goes to the nearest free spot, with a thin line back to its dot, and never over a unit's symbol, name or line. `"Name (Other)"` shows the other name too. First Ypres only. |
| `fold` | `label` names the button that switches folding of tracks that have a `parent`. `formation: true` also hides a unit while its parent formation has a line of its own on the map and the reader is zoomed out; `sides` limits that to the sides listed. |
| `formations` | Optional. Zoomed out below `below` (screen pixels per metre), the units under each formation of the given `echelon` (`division` by default) are drawn as that formation: one symbol where theirs would sit, with their lines kept as its front. A unit is gathered by walking up its assignments at that moment; a unit that is itself of that echelon (a corps with its own track) is drawn as its own formation. Zooming in past `below`, or tapping the formation, breaks it out into its units. The reader turns it on and off in the Layers menu ("`label` when zoomed out"); `on` sets whether it starts on. |
| `formations.until`, `formations.also` | Optional. Before `until` the formations are drawn whatever the zoom (Trenton: Greene, Sullivan and Knox stay whole until the first shots). `also` names units that count as formations though not of the echelon (Knox's artillery). Where a formation has its own track, its symbol stands where that track is. |
| `trails` | Optional. `on` (true by default when the block is there) draws the routes taken: the road each unit has marched so far (its `via` routes), under the units and growing with the clock; `opacity` how strongly; `fade_after` (time units): once a unit has stood still this long, the routes it took to get there fade out, over `fade_over` (Trenton: 10 and 10 minutes). A route also fades, over a third of `fade_over`, once the unit moves on from its end by a step that has no route of its own (forming a line, a charge), so it is not left lying on the map apart from the unit. Layers menu: Routes taken, offered only where the battle has a route on record (since 24 Nov 2026). |
| `arrows` | Optional. Before a unit sets off on a long move, and while it is on it, an arrow runs from the unit to where the record next puts it, along the step's `via` (straight where there is none). On in every battle unless `on` is false. `min_km`: how long a move earns an arrow (20 unless set). `lead`: how long before the unit sets off the arrow appears, in the battle's time unit (3 days or 45 minutes unless set). The reader can switch the arrows off; the switch is offered only where some move is long enough. | `reach_minutes` (optional, since 24 Nov 2026): the arrow runs only so many minutes of the move ahead of the unit, so its head travels with the unit instead of standing at the far end of a long road (Cowpens: 6). **Since 6 Dec 2026 (C-12; Morgan, ME2):** on a phase clock (`rules.phase_moves` "start") a move takes its phase's blend (`rules.blend`, 25 minutes), not the gap between its rows (none there), and the reach is measured against that, so a reach shorter than the blend keeps the arrow a little ahead of the unit while its route is drawn in behind it (the Metaurus: `arrows.reach_seconds` 2). The other phase-clock battles' reach (30 minutes) is longer than their blend, so they are unchanged.
| `opening_ease` | Optional, for a battle without Follow (0.03 by default). When play is first pressed from the wide opening view, the camera eases in to the battle's own first view by this share of the way each frame: smaller is slower. Added 24 Nov 2026 (SR-04: First Ypres and Luzon take 0.006 from the preset `operational`, the rate Follow uses on the battlefields). |
| `day_pause` | Optional. A battle longer than two days can stop at the end of each day (or week) while it plays: the map stays where it is, the text pane shows the summary (`summaries`) and a Continue button goes on. Up to seven days the pauses are on each day; longer, the reader is asked the first time they press play. `false` never pauses; `"day"`, `"week"`, `"off"` or `"ask"` sets the starting choice. Days end at midnight (`time.zero` is a midnight); a battle followed by the day ends each day at nightfall. Battle options: Pause and summary. Battle options also offers *Where units began and ended each day* on any battle longer than a day and a half. |
| `orientation` | Optional, for a playback of style `orientation` (since 25 Nov 2026). `month_seconds` (1): seconds of play for a month at the opening speed. `event_seconds` (0.5): seconds added to a month for each event in it, so a busy month plays slower (Morgan, 25 Nov 2026). `speeds` ([2, 1, 0.5]): the speeds the step button offers, as seconds for a month; the back and forward buttons and the arrow keys always move a month. `gaps`: `[{from, to, text}]`, stretches where the list has nothing (a gap, not a quiet time): hatched on the timeline and named under the top of the map while the clock is in them. `phases`: `[{from?, until, event_seconds?, stop?, title?}]`, stretches played event by event: each event comes `event_seconds` (0.5) after the one before, however far apart their dates, and the stretch ends with a stop (unless `stop` is false) whose pane recaps the years it covered (their summaries, any gap, who held what) under `title`; Continue goes on month by month (Morgan, 25 Nov 2026, for South Carolina: 1775 to 1777 event by event, a stop at the end of 1777; set in that playback's own rows, not in the preset). The back and forward buttons move an event inside such a stretch. `reveal`: `{until, grow_seconds?, fade_seconds?, hold_seconds?, hold_many_seconds?, many?, shrink_seconds?, scale?, empty_seconds?, empty_text?, empty_hold_seconds?, months?, stop?, title?}`, a stretch played a year at a time (since 26 Nov 2026): the clock passes through each year in a moment and stops at its end; all of the year's clashes come on together, grow over `grow_seconds` (1.6) to `scale` (2.3) times their size with a ring, hold while a bubble beside each gives its date, name, result and a line on what happened (fading in and out over `fade_seconds`, 0.5, around `hold_seconds`, 3), then shrink over `shrink_seconds` (1.6) to their standard size; then the next year. On a narrow screen the bubbles give the date, the name and who won only. The clock shows the year, the pane lists the year's events, and the back and forward buttons move a year. A stop with `many` (3) or more bubbles lasts `hold_many_seconds` instead of `hold_seconds` (South Carolina: 5 seconds). `empty_text`: one box in the middle of the map at the start of a run of years with no clash, for `empty_hold_seconds` (3), before the run is crossed. `months` (true): after `until`, each month with a clash stops at its end with a bubble on each of its clashes (fading in and out around the hold; the symbols keep their size), as the years before; the last month of the playback, ended by its own stop, has none. With `empty_seconds` set, a year with no clash gets no reveal of its own: a run of such years is crossed steadily in that many seconds (South Carolina: 1777 and 1778 in 2 seconds). After the last year it stops (unless `stop` is false; South Carolina: false, so it goes straight on month by month) with the same recap as a phase, under `title` (Morgan, 26 Nov 2026, for South Carolina: 1775 to 1779; set in that playback's own rows). `flags`: `{from, fade_seconds?, hold_seconds?, dim?, scale?, sides: {side code: union-1606, stars-stripes-1777 or grand-union-1776}}` (since 26 Nov 2026; `grand-union-1776`, 25 Dec 2026, Morgan: "For Trenton use the 1776 flag": the Continental Colors, thirteen stripes with the Union flag of 1606 in the corner, for the Trenton views only: it marks who holds a town, not what a regiment carried; the exporter refuses a name the player does not draw): at the end of the day `from` the map stops; over `fade_seconds` (2) every clash so far fades to `dim` (the playback's `event_dim`, 0.7: SR-11) and each place a side in `sides` holds takes that side's small wavy flag on a staff (`scale`, 1: its size) in place of its square or circle (the Union flag of 1606, without St Patrick's cross, which came in 1801; the Stars and Stripes of the Flag Resolution of 14 June 1777, 13 stars in a ring); the stop holds `hold_seconds` (3) more, and the key and the pane's lists of who held what use the flags from then on. Clashes after it come on at full strength. Contested places keep their diamond (Morgan, 26 Nov 2026, for South Carolina: the end of 1780, the clashes at 40%, the flags 10% larger). `shapes`: `{side code: square, circle, triangle or diamond}` where the colour's own shape will not do. The clock shows the month ("August 1780"), and the day once stopped ("16 Aug 1780"). An orientation has no pauses during play (`day_pause` false, preset `orientation`): it stops once, at its end, where the pane shows the closing summary, the wins by side and year, and who held what. The pane shows the year's summary and the month's events while it plays; an event in the pane frames its clash on the map, and a symbol on the map opens its event. Battle options: Clashes and captures, Who held each place, Key to the symbols. The key sits above the date box and starts folded on a phone.  **Since 27 Nov 2026** (the South Carolina storyline; Morgan, "every orientation"): `move_day_seconds` (0.3): while a force is on the move (a track between two steps with a `via`) the clock runs a day at a time, this many seconds a day, and the clock shows the date; `move_tail_days` (5) more days at that pace after a move ends, so its route can fade; months again after. A reveal year with a force on the move plays its months (and its days in the move), and a clash a force marches to comes on as it is reached; the year's reveal stop follows at its end. `legs`: `{day_seconds?, hold_seconds?, hold_many_seconds?, many?, fade_seconds?}` for a campaign played in legs (Summaries kind `leg`): each leg plays at `day_seconds` (0.5) a day and ends in a stop with a bubble on each of its clashes and on each force whose waypoint in the leg carries a `callout` (3 s, 5 s with 3 or more bubbles), then runs on by itself; back and forward move a leg; the pane shows the leg's summary and events. `flags` now needs only `sides`: with no `from` the flags come at the closing stop, a moment before the end (every orientation, Morgan 27 Nov 2026; the preset gives `dim` 0.4 and `scale` 1.1). A force's symbol beyond the screen is shown at its edge, on the line from the middle, with its name and where it set out from (its first waypoint's place up to the first comma or colon). |
| `hillshade` | Optional. On a reconstructed base map the same elevation tiles are shaded in the map's own brown ink. Terrain shading drawn over today's map from elevation tiles, outside the muting, so ridges and valleys stay plain. On for every battle by default, from the Mapzen Terrain Tiles on AWS Open Data (Terrarium encoding). `false` turns it off; an object overrides `tiles`, `encoding`, `max_zoom`, `exaggeration` (0 to 1, default 0.8), `credit`, `link`. Layers menu: Terrain shading on today's map. |
| `shade_pictures` | Optional (since 23 Dec 2026). `[{"file", "level", "box": [west, south, east, north]}, ...]`: on a page that opens with the reconstructed map's live shading showing (a battlefield over a region, see `region_relief`), that shading ready made over the ground of its opening views, one picture for each level of the elevation tiles they use. While one holds the whole screen it stands in for the live shading and no tile is asked for; past it the live shading comes on. Written by the exporter, as `bases[].terrain.picture` is. |
| `arrival` | Optional, for the exporter (not read by the player). A unit first placed after the battle opens gets a stand-in first step `lead` days earlier (1 by default), marked as an approach not recorded: at the middle of its parent formation's line if that formation is already on the map, otherwise `km` (10) behind its own first position, towards the point `<side code>.lat, lon` or along `<side code>.bearing` (degrees from north). Tracks with `starts_from_row`, `part_of_track` or `off_map` are left alone. |
| `groups` | Zoomed out below `below`, the units of a `side` (but for `except`) are drawn as one symbol with this `label`. |
| `rear` | A unit's symbol sits behind its own line: on the side away from the nearest enemy within about 2.5 km (8 km for an operational battle). Where no enemy is that near, `rear` decides: a point (`at`) behind one `side`'s line, so that side's symbols sit on that side of their lines and the other side's on the far side. Failing both, symbols sit to the east. |
| `rules` | `blend`: minutes over which a unit shifts from one step to the next when they meet. `unfold` (true; SR-57, 4 Dec 2026, every war by the preset `all`): a line whose next row has a different number of points or runs the other way unfolds instead of being paired point by point. `phase_moves` ("start"; SR-45, 4 Dec 2026, the Punic Wars): on the phase clock the move into a phase's row plays in the first `blend` minutes of that phase rather than the last of the phase before. `frame_side` ("row"; SR-62, 5 Dec 2026, every war by the preset `all`): the side of its line a unit's frame sits on is set once for each row (away from the nearest enemy at the unit's first line row, then the side nearest the rear it had at the row before; a row with `about` the other side; between two rows whose rears differ the frame goes round from one to the other), never from where the enemy is in the frame drawn; without it, as before, away from the nearest enemy in each frame. `near`: metres within which no march is drawn. `pace`: march pace in metres a minute, one number or one per branch (`infantry`, `cavalry`, `artillery`), used for moves into a step marked `march`. For day battles, `lead` (the part of a day before nightfall in which the move happens) and `linger` (days a unit stays after the sources drop it, fading as they pass). `set_aside` ("slide"; D-453, 27 Dec 2026, Cowpens and Guilford Courthouse; D-541, 1 Jan 2027, Gettysburg, Trenton, Manila and First Ypres): on a battle followed by the clock and opened alone, a symbol moved aside to make room for its neighbours slides there and back, at 60 pixels a second at most, where it would jump in one frame, and it keeps the side it took unless the other is clearly nearer its place (14 pixels). The same slide takes a symbol round as its column opens into line. Only the box slides: the unit's place, its line and its dot stay where the rows put them, with the thin line between, and the clock and the camera are not touched. After a jump in time the box is put straight in its place. Unset, symbols are put aside at once, as before. From a chapter with a box of key events it does nothing: there `views.all.glide` does this (`docs/chapter-file.md`). `name_side` ("hold"; D-542, 31 Dec 2026, Cowpens and Guilford Courthouse; D-625, 1 Jan 2027, Gettysburg, Trenton, First Ypres, Manila, Zama, Cannae, Metaurus, Trasimene, Carthage and Trebia): on a battle opened alone, a unit's name keeps the side of its symbol it stands on (right, left, under or over) until something has covered it for 0.8 seconds on end, and then fades out and in again at a clear place, a quarter of a second each, where it would change sides in one frame. With no clear place it stays 1.2 seconds and then fades out until there is one. It fades and does not slide, because the way from one side to another runs over its own symbol. For up to those 0.8 or 1.2 seconds a name can lie over a neighbour. No symbol, line, place, clock or camera is touched; ships' names and names a view places (`label_side`) keep the old rule. Unset, or from a chapter with a box of key events, as before. |
| `texts`, `found` | Wording for this battle: the sentence under each state (`stated`, `inferred`, `moving`, `after`, `unplaced`, `offthis`, `lost`), and the words for how a place was found (`map_read`, `sketch_read` and so on). |
| `about` | The paragraphs under "About this prototype". |

Elsewhere in the file the player also reads:

- `nations`: `{"name", "short"}` gives a nation its own name in the panel ("Hessian"); with `code`, `colour` (and
  `dark`, `paper` for the dark theme and for period maps) its units get their own colour and the panel lists
  units by nation.
- On a label, `show`: `current` (the default: drawn where today's map shows), `period`, `both`, or `recon` (drawn only on a reconstructed base map, in period lettering: the names read from its source maps; a reconstructed base draws no other labels), or `far`: a place too far off to zoom out to (the nearest towns of the time, for orientation). While it is off screen it is named at the edge of the map, on the line from the middle of the screen towards it, with an arrow and its straight-line distance in miles from the middle of the screen; on screen it is drawn as a town. It is named on every base, a reconstruction too, kept clear of the buttons over the map, and turned off with place names. Its point is not checked against the battle's extent.
- On a step, `along: true`: the step's line is the path the unit moves along during the step.
- On a step, `march: true`: with nothing on record between the previous step and this one, the unit leaves when the previous step ends
  and moves here at the battle's `rules.pace`, then waits ("Arrived: time inferred"), instead of drifting slowly across the whole gap.
- `note`: anything the reader should know about the picture (a repair, a missing part), shown in the map details.
- On a map that is not to scale, `scale_note` (shown in place of the scale bar), `approx_m_per_px` (metres on the
  ground per pixel of `size` where the map is nearest to true: with it a rough scale bar is drawn, marked "about",
  and `scale_note` goes under it) and `off_note` (`until`, `text`: a note shown while the action is off that map).
- In `base`, `widths`: a river's width on the ground in metres, by name.

## The ancient world (30 Nov 2026, Session 1 of `claude/punic-wars-prompt.md`)

Everything below is optional; a file without it reads as before, and the format name stays `warmapper-battle/1`.

- **Dates before 1 CE.** Any date or time may carry an astronomical year with a sign and at least four digits: 216 BCE is `-0215-08-02`,
  `-0215-08-02T09:00`. The player prints a year of 0 or less as BCE ("2 Aug 216 BCE") and never with a weekday (the Roman calendar had no
  seven-day week). Day counts are a counting device: a conventional Roman-calendar date is never converted, and no elapsed time is stated from
  two such dates. Inside the Python tools such dates are carried shifted 10,000 years forward (`pipeline/battlefile.py`, `BCE_SHIFT`), so
  Python's `datetime` and text comparison work; the file is checked shifted and written unshifted. Years -9999 to -1 only. In the data every
  date is text (in a generated workbook too: Excel holds no date before 1900).
- **`precision` and `season`** on events and steps: `day` (or absent), `month`, `season` (with `season`: spring, summer, autumn, winter) or
  `year`. The date range still covers the whole span (`start`, `end`); the precision says how to print it ("summer 256 BCE", "Oct 218 BCE",
  "256 BCE"). Workbook columns `date_precision`, `season` (Events, Positions).
- **`time.calendar.note`**: whose conventional date it is and "Roman calendar, not converted", shown with the date (Playbacks `calendar_note`).
- **`time.phases`** (the phase clock): `[{n, id, title, text?, basis?, sources?, from, to}]`. A battle whose sources give the order of events
  and no hours: each phase is an equal stretch of the playback's own clock (`from`, `to`: an hour each from `time.zero`, only how the player
  counts, never shown). The clock reads "Phase 3 of 7" and the phase's title, the timeline is numbered by phase, and a step whose record has no
  times says which phase it belongs to. Steps' `start` and `end` stay null. Workbook: Playback settings `clock` = `phase`; the Phases rows of
  the playback's `record_battles`, in the order of a new column `n` (with `text`, `basis`); Positions and Events name `phase_from` and
  `phase_to` (phase ids).
- **Fleets.** Unit echelons `fleet` and `squadron` (no echelon mark). A step's `route_kind`: `sea` (a lane traced near the coast; drawn as a
  ship, `via_basis` `voyage`), `land`, `crossing` (a named short crossing on a land route), or since 4 Dec 2026 `strait`, `river`, `lake` (SR-53, below). Routes columns `kind` (`sea`, `land`, `voyage`, `strait`, `river`, `lake`)
  and `crossing`.
- **Sides.** A side's `colour` may be `purple` (Carthage). Orientation flags may be `pennant-red`, `pennant-purple`, `pennant-black`,
  `pennant-blue`: a plain pennant in the side's colour (no invented heraldry).
- **`names`** (the place-names index): `{default: ancient|modern|both, lead, places: {place id: {modern, country, ident, note, forms: [[name,
  language, kind (main, alt, earlier, later), valid_from, valid_to]]}}}`, only for the places the file names. `labels[].place` and
  `places[].place` name an index place; their text then follows Map options > Place names. From the shared sheets **Gazetteer** and **Name
  forms** (`Sources and notes.xlsx`); Labels and Control places gain `place_id`. Gazetteer columns (30 Nov 2026, Session 3): `place_id`, `kind`
  (city, town, port, fort, camp, gate, district, river, lake, island, archipelago, strait, sea, cape, mountain, plain, pass, region, state,
  people, battle site), `lat`, `lon`, `precision_m`, `ident_status` (certain, probable, disputed, unknown, area), `modern_name`,
  `modern_country`, `modern_admin`, `modern_note`, `pleiades_id`, `wikidata_id`, `geonames_id`, `source_ids`, `review_status`, `notes`,
  `ident_source_ids` (the sources that make the identification; for a battle site, that place it), `hypothesis_ids`, `point_set_by`. The
  file itself carries only `modern`, `country`, `ident`, `note` and the forms.
- **`alternatives`** (disputed ground): `[{id (a hypothesis), question, kind: route|site, side?, adopted, from?, to?, readings: [{label, at?:
  [[lon, lat], ...], mark?: [lon, lat]}], sources}]`. The adopted reading is the track or clash itself. No line is drawn for another reading: the
  map puts a small dagger (†) at its `mark` (else the middle of `at`), and the side pane lists every reading in a table with the sources (Morgan,
  30 Nov 2026). From Hypotheses rows with `alt_playback`, `alt_kind`, `alt_side`, `alt_readings` ("label: lat, lon; lat, lon @ lat, lon |
  label: ..."; after `@` the dagger's point), `alt_from`, `alt_to`; `adopted` from `adopted_reading` (a letter names the `reading_` column). `alt_kind` is `route`, `site` or (N-6, 9 Dec 2026) `formation`, a fleet's order of sailing (PWH-129, PWH-130); the player draws each the same way.
- **Reconstruction feature kind `region`**: an approximate area, with `side_colour` and `approximate`, shaded softly with a blurred edge and no
  line, dated like every feature.
- **Reconstruction feature kind `depth`** (30 Nov 2026, Session 6: the sea sheets of Mylae, Ecnomus and the Aegates): a depth line of today's sea
  floor, with `number` the depth in metres. Drawn thin and dashed in the water's ink. Always today's floor, never a sounding of the time.
- **`time.calendar.precision`** and **`season`** (30 Nov 2026, Session 6; Playbacks `date_precision`, `season`; optional): how closely the playback's own
  date is known (`day`, `month`, `season`, `year`). The phase block and the clock's tooltip print the date that closely and no closer. An orientation dated by `year` shows the year alone (1 Dec 2026); one dated by `month` shows the month alone on its clock and in its legs and
  bubbles (2 Dec 2026, the Punic Wars 2a).
- **`playback.symbols.elephants`** (1 Dec 2026; optional): `right` or `left`. Where it is set, a unit of branch `elephants` is drawn as an elephant facing that way (toward the enemy as the battle is drawn: `left` at Zama). Where it is not set, such a unit is the usual frame with no mark inside. The shape is for the Punic Wars only (Morgan, 1 Dec 2026: "Just for punic wars"), so each Punic Wars playback with elephants sets it and no preset does.
- **`playback.symbols.ship`** (30 Nov 2026, Session 6; optional): `galley` draws a naval unit as a low oared hull with a ram; without it the steamer
  of the Philippine War is drawn.
- **Ships never on land, in every war (SR-53 carried to every battle map, 12 Dec 2026; Morgan: "Naval units must either be in the ocean or a
  fresh body of water like a river or lake. To show a naval unit in a tightly contained space, have a line pointing to that location and
  the naval unit in the body of water").** It needs no setting: every battle that does not set `naval.offshore` (below: the Punic Wars' own
  build) gets it, and a battle with no ship is untouched. The exporter (`afloat_everywhere`, `pipeline/seamask.py` `Water`) works from **the
  water the battle's own map draws**: a reconstruction's sea, lakes and wide rivers (features of kind `sea`, `water`, `river` as areas) and its
  rivers drawn as lines (kind `stream`); where the battle has no reconstruction with water, its own cut of today's ground (`base` areas and
  lines of kind `water`). **A ship** is a naval unit at every step, and on an orientation a land force while it waits to sail or sails (what
  the player draws with a ship mark).
  - A ship whose place (`at`) is on the water, or on a river's line, stays there.
  - A ship whose place is on land (a port is a town's point; a harbour, a river mouth or a narrow bay is narrower than the traced coast shows)
    gets **`berth`**: the nearest water wide enough to hold its symbol, that is with half a symbol's width of water all round when the whole
    playback is in view (12 px where the extent just fits a map pane of 1000 by 640 px; `naval.clear_km` overrides), looked for within six
    times that and at least 15 km (`naval.reach_km`). Water near the port comes before wider water far off: the full room, then half of
    it, within three times the room; then the same out to the reach; then a quarter. The berth keeps a symbol's width (twice the room)
    from any other ship drawn at the same time and, on an orientation, clear (1.8 times the room) of every land force standing at the
    same time, so that the ship is not drawn into the ring round its own port. The player draws the ship there with the thin line and
    dot to its place, as for the Punic Wars; on a ring (SR-39) it takes a place over the water; its name is not written across its own line.
  - A ship at the end of a route of kind `river` or `lake`, or nearer a river's line than the sea (within 1.5 km), sits on **the river's own
    line** (`berth` is the nearest point of it), not beside it. A naval unit all of whose routes are of kind `river` or `lake` is a river
    flotilla: every step of it does (where the river's line lies within 3 km), and none is tested against the sea. Its routes follow
    the rivers' lines: all the way where both ends stand on rivers that join; from an end to its river's mouth where the recorded course
    then crosses open water (a bay, a lake), which is kept as recorded. Where the file traces no line for a river the step is left at its
    place and the check warns. So that Luzon's Army gunboats could be drawn and tested, the Pasig, the Pampanga, the Guagua and the Pasac
    were added to that battle's cut of today's ground from OpenStreetMap (`data/osm/luzon1899_rivers.txt`, 12 Dec 2026).
  - A route by water that starts or ends at a berth starts or ends there; waypoints nearer the port than the berth are dropped.
  - A land force coming in by sea is drawn as a ship while it is over the water and as its own frame from the shore to its place (the
    landing, SR-08): a ship mark is never drawn on land.
  The row's own place and ratings never change. The check `naval_rules_all` (`tools/consistency_check.py`) always fails on a ship drawn on
  land or a move by water that crosses it (the ends keep SR-46's allowance; a landing's last stretch is the frame's). Each war keeps its own
  ship mark: the galley is the Punic Wars' only.
- **Fleets never on land (SR-53, 4 Dec 2026, R-1 of Morgan's map review; the Punic Wars' own build, by the preset `punic-wars`).** Playback settings
  `naval.offshore` (true: the rule is on), `naval.berth_km` (8: how far off the coast a berth lies where the water allows) and `naval.strict`
  (true: the check fails rather than warns; set on the seven Chapter 1 playbacks until R-12 sweeps the rest). A step of a naval unit whose place
  (`at`) is on land gets **`berth`** (optional, `[lon, lat]`; since 4 Dec 2026): open water about `berth_km` off the nearest coast of the
  reconstruction's sea, as near the place as that allows (a narrow strait or bay gives less). The exporter works it out from the sea areas
  (`pipeline/seamask.py`); no workbook column. The player draws the fleet at the berth with a thin line and a dot to its place (`at` is unchanged,
  and the unit panel gives it), and a route (`via`) that starts or ends at such a step starts or ends at the berth. No berth is given to a step
  reached by a march on land (`route_kind` `land`: the fleet's men acting ashore) or to a place more than 15 km from the sea: the check names
  both (a ground track is wanted). Set out on a ring (SR-39), a fleet takes a place on the ring over the water. Route kinds **`strait`** (a sea
  route through a narrow strait: the check keeps SR-46's 1.5 km allowance all along), **`river`** and **`lake`** (the route follows the
  water's own line; not tested against the sea), each drawn as a voyage. **Two ship marks, each with one meaning** (Morgan, 4 Dec 2026: "you
  can have more than one ship icon, but tell me what each one is for"): where `symbols.ship` is `galley`, a naval unit on an orientation is
  always the galley, under way or not (before, it became the small sailing ship while afloat); a land force at sea, or waiting aboard at a place
  it will leave by sea, keeps its own frame with the small sailing ship under it, and is its frame alone once landed (SR-08). The orientation's
  key names both: "A fleet (galleys)", "Aboard ship, at sea". A force is aboard when its own track has a leg by sea (Routes `kind` sea or strait):
  no new column. Elsewhere (South Carolina's Clinton) a force at sea is still drawn as the ship, as before.
  **`aboard`** (optional step field, `true`; since 4 Dec 2026, R-7, Morgan: "Keep the ship mark"): the exporter sets it on a land force's step
  reached by sea (`route_kind` `sea` or `strait`) whose place is out at sea (the reconstruction's sea areas, no allowance): the army of 256 BCE
  on board off Ecnomus (`pw1-fleets`, T1c-RA-10). Standing there, the force keeps the small sailing ship under its frame (before, only while it
  sailed or waited to sail) and, set out on a ring (SR-39), takes a place over the water as a fleet does. No workbook column.
- **The calm camera (SR-58, 5 Dec 2026; every war).** A battle with `follow` and no camera plan is driven by it; no setting is needed.
  Optional `playback.camera.calm` (Playback settings rows `camera.calm.<key>`, each with a reason in `why`): `on` (false gives the battle the
  Follow camera of before 5 Dec 2026); `open_seconds` (2.5: how long the opening view is held once play is pressed); `hold_seconds` (25: a
  view must hold everything that happens in this much play); `ahead_seconds` (5: the camera moves when a unit would leave the screen within
  this much play); `band` (0.4: it closes in only where a view at least this much of a zoom level closer holds the next `hold_seconds`);
  `step` (0.3: it widens by at least this much, so a widening is made once); `dwell_seconds` (15: it does not close in this soon after
  widening); `in_seconds` (9), `out_seconds` (4) and `pan_seconds` (3): how long closing in, widening and a pan alone take (95 per cent of
  the way, with a smooth start and stop). It does not close in at the end of a playback (its last 15 per cent, or its last few seconds of play). The page opens on the whole action: every unit that `follow` frames, wherever it stands at any time
  in the playback (`follow.exclude` and units that get away left out), with `follow.min` and `follow.margin` around it. A hand-off still
  opens on the last map's view. A link to a moment, and Follow switched on again, open on that moment's own view. Seconds of play allow for
  the quiet-time speed-up (`pace.quiet`) and for a `skip`. Checked by `tests/orientation/pulse_check.py`.
- **The camera plan (SR-54, 4 Dec 2026, R-3 of Morgan's map review; the Punic Wars only, by the preset `punic-wars`: `camera.allowed`).**
  Optional `playback.camera`: `keyframes` `[{at, center, keep?, scale_km, ease_seconds, at_ref, centre_ref}]`, and optionally `fit` (true),
  `fit_seconds` (4), `ref_px` ([1068, 740]: the map's size at a 1440 by 900 window) and `bar_px` (90). `fit` false (C-4, 6 Dec 2026; set on
  `pw2-hannibal-march`): each keyframe shows its own ground with the margin clear of the boxes, never widened to the stretch's action. In the workbook, Playback settings rows
  `camera.keyframes.N.at`, `.centre`, `.scale_km` and `.ease_seconds`; the exporter (`resolve_camera`) writes the battle file's form:
  `at` is `phase:N` or `phase:<phase id>`, `leg:N` (the Nth leg summary), `event:<id>` or `clash:<id>`, or a date or time, and becomes a moment
  on the playback's clock (`at_ref` keeps what was written); `centre` is a names-index place, a control place of the playback, or "lat, lon",
  or several joined by ";" to keep all in view (`keep`), and becomes `center` `[lon, lat]` (their middle; `centre_ref` keeps what was written);
  `scale_km` is what the scale bar reads at a 1440 by 900 window (Morgan, 4 Dec 2026: one of 1, 2, 5, 10, 20, 50, 100, 200 ...), the same
  ground on a narrower window; `ease_seconds` (3) how long the camera takes to come to it. The page opens on the first keyframe (no wide
  opening, no glide from the region); the camera eases from keyframe to keyframe, panning before it closes in. **Between two keyframes it stands still (SR-58, 5 Dec 2026):** each
  keyframe's view is worked out once for its whole stretch, to the next keyframe: the keyframe's ground with the screen's margins round it (the bar reads the plan's scale), widened further
  only if the stretch's action (every unit drawn; on an orientation every force on the move and every clash) reaches beyond it, at most one
  bar step past the keyframe's scale (`fit`). The page opens on the first keyframe's view for its stretch. Going to a keyframe whose view is no closer
  than the camera's own, it never widens on the way (no dip out and back between two keyframes of one scale). With a plan, the Follow button
  switches the plan on and off, and + and - make its view closer or wider, as with Follow. A playback without a plan is unchanged.
  **`at` also takes `phase:N+minutes`** (R-11, 5 Dec 2026): `phase:3+25` is 25 minutes into phase 3's time of day (the sum stays in the same
  day; `leg`, `event` and `clash` take it too). A BCE date cannot be written as a literal, so this is how a moment inside a phase is named.
- **A mark on the map (SR-55 note, 5 Dec 2026, R-11 of Morgan's map review: AE3; set by `aegates` alone, read by every page).** Optional
  `playback.marks` `[{at, center, label, seconds, at_ref, centre_ref}]`; workbook rows `marks.N.at`, `.centre`, `.label`, `.seconds`
  (`resolve_marks`, the same `at` and `centre` forms as the camera plan). At its moment a dagger (†) and the label come on at the place for
  `seconds` (3) plus the 0.4 s fade in and 0.5 s out, the clock running on, then go. It is a pointer, not a precision ring, and it holds no
  data; the text that explains it goes in the pane (the phase's basis). A playback without marks is unchanged. `boxes.circle` was never used:
  the dashed circle on the Aegates page was the edge of the `finds` layer of the reconstruction (a drawn boundary), removed in R-11.
- **The quiet-time speed-up (SR-54, 4 Dec 2026, R-3; every war, by the preset `all`).** `playback.pace.quiet`: `factor` (4), `ramp_seconds` (1),
  `min_seconds` (2). Through a stretch where nothing moves, fights or begins, the clock runs up to `factor` times its pace, taking `ramp_seconds`
  to gather speed and to slow again before the next action; a stretch shorter than `min_seconds` of play is left alone. The page marks the
  stretches as it loads; no workbook column.
  **Since 5 Dec 2026 (C-3, the Punic Wars):** the preset `punic-wars` sets `min_seconds` 6, long enough for the clock to reach full speed and slow
  again, so a short gap between two moves gets no burst of speed (in June 217 the clock reached 1.7 times in a ten-day rest and braked at once).
- **One movement rate on the screen (SR-65, 8 Dec 2026, N-3 of Morgan's second map review; the Punic Wars, by the preset `punic-wars`).**
  Optional `playback.pace.move`: `land_px_second` (60), `ship_px_second` (85), `most` (2.5). While bodies move, the clock runs so the fastest
  of them crosses `land_px_second` screen pixels a second (`ship_px_second` for a naval unit, and on an orientation for a force on a sea route)
  at the opening speed, measured at the scale the camera shows at that moment (the camera plan's view for the stretch, else the calm camera's,
  else the page's own view; never the reader's own zoom), on a map 1068 pixels wide as at 1440 by 900. A faster move slows the clock; a slower
  one is brought up to the rate by running the clock at most `most` times its pace, gathering speed over half a second and never while a box,
  a stop, a hand-off or a summary is up. The speed the reader picks scales it. On a phase clock this replaces the fixed pace of a move
  (`rules.blend`, 25 minutes, about 5 s whatever its length); on an orientation it measures `orientation.march_px_second` and `voyage_px_second`
  at the camera plan's scale instead of the page's own view, with `pace.move`'s values, and brings a slow march up as well as capping a fast
  one. With it set, the quiet-time speed-up (`pace.quiet`) also changes in three ways: an orientation's events no longer count as action (what
  they put on the map, a clash, a force on the move, a stop, is marked busy on its own); a march is busy while it moves, and its tail (the line
  fading, no force moving) is quiet; and the speed-up no longer drops back to its pace when the map steps the clock twice in one frame (a fault
  of SR-54's speed-up on every page: 1a's quiet year reached 1.2 times, not 4), or after a slow frame, only after a pause of a second.
  In a battle an event is marked busy for half a second of play either side (its box holds the clock while it is read), and with a camera
  plan `follow.hold_until` is not marked (the plan, not Follow, moves the camera).
- **`pace.quiet.most_seconds` (D-103, 9 Dec 2026; the Punic Wars).** Optional. An empty gap (a quiet stretch and the empty run-in and
  run-out of the marks beside it) that at `pace.quiet.factor` would take longer than this many seconds of play gets a factor of its own, and
  where little time is left a shorter ramp, so the gap takes about this long; with it set, a mark keeps at most half a second of play empty
  on either side. Shorter gaps keep `factor`. Checked by `tools/consistency_check.py` (longer than the ramp). No workbook column; Playback presets rows `pace.move.*`. Without the
  setting a page plays as before. Checked by `tools/consistency_check.py` (`camera_rules`) and measured by `tests/orientation/pace_report.py`.
- **Info boxes read and placed (SR-66, 9 Dec 2026, N-2 of Morgan's second map review; the Punic Wars, by the preset `punic-wars`).** Optional
  `playback.boxes.read`: `words_second` (3), `floor_seconds` (4), `wait_seconds` (20); and `playback.boxes.long`: `km` (100), `phases` (1). With
  `read` set (and the lifecycle on), a box comes up when what it tells begins (a phase's event in a battle, to the next event or the phase's
  end; a move's callout or a retreat, from setting out to arriving; a clash on an orientation, an arrival, a merge or an exit, at its moment),
  stays to its end and until its words are read, and while it is unread the clock runs no faster than lets its span end as the reader finishes
  (a moment holds the clock); `boxes.<kind>.seconds` and `.hold` are then not used. Boxes and a stop's bubbles are placed by one set of costs
  (another box, the buttons, a symbol, an objective, the other side, a line, a name, land unless a fleet fights, distance) and see each other;
  one with no room waits with the clock held at its start, a read box giving way. With `long` set, a move longer than `km` on the ground (an
  orientation) or `phases` phases (a battle) shows its callout (a battle: else its row's activity) as a box from setting out to arriving.
  No workbook column; Playback presets rows `boxes.read.*`, `boxes.long.*`. Without them a page's boxes are as before. Checked by
  `tools/consistency_check.py` (`camera_rules`) and measured by `tests/orientation/box_check.py`.
- **Info boxes: a reader's switch (SR-68, 9 Dec 2026, N-2b of Morgan's second map review; every war, by the preset `all`).** Optional
  `playback.boxes.switch` (true). On a page with boxes (`lifecycle.on`, or an orientation), Battle options shows "Info boxes: Full / Headlines /
  Off". Full: the boxes as the page sets them. Headlines: each box in its short form (the words a phone shows), read in `boxes.read.floor_seconds`
  alone where `boxes.read` is set. Off: no box and no stop bubble, and the clock never waits for one; the pane, the daggers (`playback.marks`) and
  the clash marks stay, and a force that leaves fades on `boxes.<kind>.seconds`. The page's link reads and writes `boxes=full|short|off` in the
  address (`#at=1777-03-01&boxes=off`), written only when it is not the default (Full; Headlines on a phone, under 560 px), and the Next, Back
  and campaign links carry it. No browser storage. No workbook column; Playback presets row `boxes.switch`. Without it no switch shows and the page
  is as before.
- **Lines grow and go (SR-67, 9 Dec 2026, N-4 of Morgan's second map review; the Punic Wars, by the preset `punic-wars`).** Optional
  `playback.arrows.grow`: `"wait"` (an arrow ahead grows from its force to its head over the time it is shown before the force sets off, whole
  as it goes) or `"speed"` (its head runs out at the pace the force will march); unset, an arrow is put down whole, as before. Optional
  `playback.trails.gone_seconds` (seconds of play): once a force has reached the end of its line, or of the lines it goes straight on along, the
  line fades over that long and is gone, on a battle (in place of `fade_after` and `fade_over`) and on an orientation (in place of
  `arrive_fade_seconds`); counted on the clock at the opening pace and on the wall clock while the page plays, whichever is first. A track's
  `trail_keep` still holds. No workbook column; Playback presets rows `arrows.grow`, `trails.gone_seconds`. Checked by
  `tools/consistency_check.py` (`camera_rules`).
- **Levels follow the zoom (SR-69, 9 Dec 2026, N-5 of Morgan's second map review; the Punic Wars, by the preset `punic-wars`).** Optional
  `playback.levels`: `overlap` (a share of a mark, 0 to 1: on a battle page, units of one side whose marks overlap by more than this are drawn
  as the highest unit above them by their assignments, one mark with its name, or named by its parts when only some of them are in it
  (D-110), their lines kept) and `swap_seconds` (0.7: the slide in and out, on the wall clock; the clock is never held). Unset, nothing folds but by `groups`
  and SR-40, as before. A part a box is about, and the part picked, stay out. No battle-file field: Playback presets rows `levels.overlap`,
  `levels.swap_seconds`. Since 24 Dec 2026 (D-111, every war by the preset `all`) an optional `to`: "nearest" folds the marks into the nearest unit
  above them all, for a war whose units stand more than one level under their highest (corps, divisions, brigades); only marks that share
  their highest unit fold together; "army" or unset, the highest unit, as built (the preset `punic-wars`). Nothing folds on a battle with the
  box of key events (a chapter's Cowpens and Guilford). **Workbook:** two optional Positions columns, `phase_from_share` and `phase_to_share` (0 to 1), for a row on the phase
  clock that begins or ends part of the way through its phase; the exporter writes the row's `show` from them (the Trebia's columns, N-5).
- **One key, and the front line (SR-70, 9 Dec 2026, N-1 of Morgan's second map review; the Punic Wars, by the preset `punic-wars`).**
  Optional `playback.key.standard` (true: the standard key, in groups, for the chapter maps and the phase-clock battles alike; remembered for
  the visit only) and `playback.flot` (`on`; `gap_m`, the most metres between two sides' facing edges for a front line to be drawn, 1200;
  `strips`, 14): on a battle on the phase clock, a front line worked out midway between the lines that face each other. No battle-file field
  beyond these settings; no workbook column (Playback presets rows). Since 24 Dec 2026 (D-114, every war by the preset `all`): a battle followed by
  the clock takes the standard key too (it had no key), and draws the front line. `key.side_words` (true: the key names each side in the
  war's own words, the arms as Infantry, Cavalry and Artillery, and the size marks as a list from XXXX Army to I Company / Battery; false, the
  preset `punic-wars`: the ancient words as built). `key.shut` (true: the key starts shut on this page; Cowpens). The key also starts shut on
  a battle with the box of key events.
- **Reconstruction feature kind `lane`** (30 Nov 2026, Session 2: `med-ancient`): a sea lane the fleets kept to. Not drawn (Morgan: "Keep sea
  lanes hidden"); a Routes row of kind `sea` can follow one (`along_recon`). Its record says what the lane rests on; never a course a source gives.
- **Playback setting `routes.voyage_dots`** (preset `ancient`): a fleet's route (a step by sea, `via_basis` `voyage`) is drawn in dots, not
  dashes (Morgan, 30 Nov 2026: "Use dots for fleet routes").
- **A place founded in the period comes on with the clock** (30 Nov 2026, Session 2; SR-31 for names): a label that names an index place is
  drawn only from the earliest `valid_from` of the place's forms, when every form has one (a colony, a camp: Placentia from 218 BCE), and only
  to the latest `valid_to`, when every form has one. A place with an undated form is drawn throughout.
- **Playback settings** `region_relief.from_zoom` (a battle over a regional map: finer relief drawn from that zoom until the field has faded in),
  `opening_ease_gap.factor` (the camera eases through the middle zooms that many times faster), `orientation.march_px_second` and
  `voyage_px_second` (the pace on the screen at the playback's own view as the camera frames it, in place of the km values; every orientation since 30 Nov 2026), `checks.sea_land` (the check also fails a
  land route that crosses open sea), `names.default`, `names.lead`.

- **A phase with a date of its own** (2 Dec 2026, Session 14: the siege of Carthage, whose thirteen phases run from spring 147 to spring 146 BCE).
  `time.phases[].date`: `{first, last, precision, season}`, the span the sources give for that phase and how closely (`day`, `month`, `season`,
  `year`). The pane's phase block and the clock's tooltip then print that phase's date ("summer 147 BCE") in place of the playback's one date; a
  season or year that runs over the turn of the year prints both ("winter 147/146 BCE"). The dates are a record, not a clock: the playback still
  counts an hour a phase from `time.zero`. Workbook: Phases `start`, `end`, `date_precision`, `season` (the last two are new columns, on
  `Punic Wars.xlsx` only). A phase without them shows the playback's date, as before.
  Since 10 Dec 2026 (N-8) a battle may open with dated phases of the march that led to it and go on to its own undated phases: Lake
  Trasimene's four march phases (March to June 217) and its seven battle phases are one playback. No new field.
- **A work that comes on in its phase** (2 Dec 2026, Session 14; SR-31 on a phase clock). A reconstruction feature may carry `show`: `[from, to]`
  on the playback's own clock, and `phase`, the id of the phase it comes on in. The page draws it only between those moments, so siege lines, a
  mole in lengths and a new channel come onto the map as the phases play; its `from` and `to` stay the record (the span the sources give). In
  the GeoJSON the feature has `phase_from` (a phase id), optionally `phase_to` (else to the end) and `phase_share` (0 to 1: how far through the
  phase it comes on); the exporter turns them into `show`. Only on a phase clock (`time.phases`): the check refuses it elsewhere. Features
  without `show` in such a playback (the regional map's dated roads and harbours) are drawn if their dates cover the playback's date, as before.
  A tap on such a feature says "From phase n: title (date)" in place of a span of days.
- **`playback.follow.wait[].from`** (2 Dec 2026, Session 14): an entry of `follow.wait` may give `from`, a time from which its tracks are left out
  of the Follow frame, as well as or instead of `until`; with both, between the two (the siege of Carthage: the army stands in its lines for a
  year while the fight is at the harbour). An entry with `until` alone reads as before.
- **A wall written in two-point pieces.** The page fills the inside of any `wall` feature as a town (Manila's Intramuros), and MapLibre fills an
  open line as if it were closed. Where the inside of a wall is not known to be built over (Carthage: Megara was gardens), write the wall as a
  `MultiLineString` of two-point pieces: it is drawn as the same line, and nothing is filled.

## What is not in the file

Code. The page (`app/page.html`) and the player are the same for every battle; `tools/build.py` writes the
battle file into the page.

## The pages, and their status (29 Dec 2026)

A page is a row of a war's `Playbacks` sheet. The export makes from those rows the catalog, `catalog.json` (each page's war, campaigns, chapter, dates,
status and path; the chapters and the courses with their pages in order), and [`page-index.md`](page-index.md), the same for a person to read.
`tools/build.py` takes its lists of pages from the catalog. No page is listed by hand any more. Code: `tools/page_catalog.py`.

| `status` | The page |
|---|---|
| `final` | Readers are sent to it. |
| `draft` | Built and shown like a final page. Only marked, so that it can be kept off www.war-mapper.com. |
| `preview` | Belongs only to a chapter preview (SR-72): search engines are asked to leave it alone, and nothing but the preview links to it. |
| `retired` | Not built. A one-line pointer stands at its address, made from `retired_on`, `retired_to` and `retired_to_name`. Its rows stay. |

- **To add a page:** its row on `Playbacks`, with a `status`, and its data; then the export and the build. An empty or unknown status stops the export,
  which names the page and writes nothing. If the page is part of a chapter, add it to that chapter too: the `Chapters` sheet, or the course's `course.json`.
- **To change a status:** the `status` cell, then the export and the build. For `retired`, fill the three `retired_` cells as well.
- **Chapters** come from the `Chapters` sheet and from the `chapters` of `courses/<course>/course.json`. After a change to either, run the export too:
  `export_battles.py --check` fails while the catalog is out of date. A page may be in one chapter.
- **Campaign:** a series of battles and military operations to achieve a strategic end (Morgan, 29 Dec 2026). A page's `campaigns` cell
  names the ones it belongs to, by their id on the `Campaigns` sheet, the main one first: `PUN2-ITALY; PUN2-SPAIN`. A page may belong to several, or to
  none (Trenton's three pages: "Battle of Trenton" is not a campaign). `campaign_id` is something else: it says which rows of the data are the page's, and
  many rows of `Campaigns` exist only for that. For internal use: no page shows a campaign from here.

## Where each part comes from in the battle data

Every sheet below is a CSV file in each war's folder (`data/WarMapper battle data/csv/<war>/<sheet>.csv`), but for `Sources`, the presets and the names index, which are in `Sources and notes`. Its columns and their types are in `data/WarMapper battle data/schema/<sheet>.csv`. A playback setting's `value` is a number, true/false or text as `schema/settings.csv` says for that setting: `bases.N.short` is text even when it reads "1899".

| Part of the battle file | Sheet |
|---|---|
| `id`, `title`, `subtitle`, `time`, `view`, `opening`, `record` | `Playbacks`: one row per playback |
| `playback`, and `view.presets` | `Playback settings`: one setting per row. `bases.1.label` is the label of the first base; a value written `[..]` is a list. Since 24 Nov 2026 a battle's `based_on` row names its presets (`Playback presets` sheet of `Sources and notes.xlsx`), which the exporter lays on first; the battle's own rows win, and its `why` column says why a row differs. `bases.N.use` takes a standard map from the presets. Some values are worked out from the battle (arrow limit, arrow reach, fade times, the start map): see `docs/presets.md`. The battle file holds the result, so it reads as before |
| `sides` | `Sides`: the sides of the playback's war. A playback that needs its own words for a side sets `sides.<code>.short` and `sides.<code>.name` on `Playback settings` (since 23 Nov 2026: the Crown side is "Hessian and British" at Trenton and "British" at Cowpens); they replace the war's `short` and `name` in that playback's file and are not copied into its `playback` section |
| `nations` | `Nations` |
| `units` and their `assignments` | `Units`, `Assignments`: every unit of the campaign's war, but for units that only another playback of that war draws (Manila and Luzon 1899 share one war) |
| `tracks` | `Tracks`: one row per symbol. `rows` lists the `Positions` rows it follows; left empty, it follows every row of its unit. `starts_from_row`, `starts_at` and `start_route` (and `start_move_minutes`, how long it takes to reach its first row, such as a river crossing) give a symbol a stand-in start from a row of its division's (`start_route` may name several routes in order, `RT01; RT02`; `start_route_points` caps the points taken from the last) |
| steps | `Positions`. `show_from` and `show_to` are when the playback draws the row; left empty, it is drawn from its latest start to its earliest end. Where two rows of one symbol overlap, the earlier gives way. `arrive_at_pace` (yes) is the step's `march`. `callout` (since 27 Nov 2026): one sentence for a bubble on the symbol at a stop |
| a step's `via` | `Routes`: a route from one row to the next, where its `playback` column says yes; `along_recon` (since 27 Nov 2026): the feature id(s) of a traced road of a reconstruction to cut the route from |
| `events` | `Events`: those of the battles the playback's `record_battles` names. `timeline` is `name`, `dot` or `off`; `playback_at`, `playback_label` and `playback_text` are the playback's moment, short name and wording where they differ from the record's |
| `summaries` | `Summaries`: one row per day or week, or per year and one `end` for an orientation (`kind`, `from`, `to`, `title`, `text`, `source_ids`); since 27 Nov 2026 also `leg` rows, and a `bridge` column (the last paragraph of an end summary) |
| `views` | `Summaries` rows of kind `view` (in sheet order), Playback settings `stepper.N.*`, and `View lines` (since 12 Dec 2026) |
| `clashes` | `Clashes`: one row per clash or capture (`clash_id`, `playback_id`, `event_id`, `kind`, `won_by`, `result_method`, `result`, `captured`, `captured_by`, `ships`, `disputed`, `other_won_by`, `other_reading`, `other_source_ids`, `hypothesis_id`, `place`, `lat`, `lon`, and the coordinate and confidence columns of `Positions`) |
| `places` | `Control places`: one row per place (`cplace_id`, `playback_id`, `name`, `kind`, `lat`, `lon`, coordinate columns, `source_ids`); `Control`: one row each time a place changes hands (`control_id`, `cplace_id`, `from`, `held_by`, `basis`, `event_id`, `method`, `confidence`, `source_ids`) |
| `links` | `Links`: one row per campaign playback and battle playback inside it, both of one war (`campaign_playback`, `battle_playback`, `label`, `campaign_label`, `opens_at`). The dates come from each one's `Playbacks` row; and `Next links`: one row per pair of playbacks that follow one another in a course chapter, both of one war (`from_playback`, `to_playback`, `label`, `back_label`, `opens_at`, `back_opens_at`, `chapter`; since 25 Nov 2026). Since 27 Nov 2026 `to_playback` may be `course:<course id>`: the last of a chapter leads back to its course page |
| `sources` | `Sources`: only those the battle cites |
| `labels` | `Labels`; `recon` (since 27 Nov 2026): the reconstruction a name belongs to |
| `maps` | `Maps`: one row per picture; the `iiif_...` columns on a map's first picture |
| `reconstructions` | `Reconstructions`: one row per reconstructed base map (title, label, about, credit, file). `Recon layers`: one row per layer (title, kind, source_id, link, method, confidence, from, to, how_read). The lines are in the GeoJSON the row names (`data/recon/<id>.geojson`), where every feature repeats its own source, method, confidence and dates; the script that wrote it is in `pipeline/recon/` |
| `base` | Not in the workbook: `data/base/<playback>.json`, cut from OpenStreetMap by `pipeline/basemaps.py`. An orientation with no such file draws the modern map only (its fall-back is empty) |

**Settings of 29 Nov 2026** (the chapter review; standing rules SR-37 to SR-43, one file each in `docs/rules/`):
- `playback.handoff` (SR-41): `from` (the playback before in the chapter), `center` [lon, lat] and `zoom` (where this one opens),
  `hold_seconds`, `fade_seconds`, `settle_seconds`, and `units`: in the workbook a list of `{track, label, echelon}` naming tracks of the
  playback before; the exporter (`resolve_handoff`) adds `at` (where that track last stands), `side`, `branch`, `row`, `when`, `method`,
  `confidence` and `sources` from that playback's battle file.
- `playback.after` (SR-43): `from` (a moment on the clock), `grow_seconds`, `view` [w, s, e, n], and `routes`: each `{label, side, path,
  stops: [{at, text, far}], method, confidence, sources, basis}`.
- `playback.follow.wait`: `[{until, tracks}]`: tracks left out of the Follow frame until a time.
- `playback.orientation.march_km_day` (SR-32): the pace of a force between two places on record (default 25).
- `playback.orientation.march_km_second`, `voyage_km_second`, `march_ramp_seconds`, `stand_seconds`, `force_fade_seconds` (SR-32, 30 Nov 2026):
  the pace on the screen. While forces move the clock slows so the fastest crosses no more than `march_km_second` km of ground in a second
  of play (`voyage_km_second` at sea, twice the march unless set), taking `march_ramp_seconds` (0.6) to gather speed and to slow. A force
  on record only for a stand of under 3 days is on the map, placed, for at least `stand_seconds`. A force comes on over
  `force_fade_seconds` (0.8) whatever the clock is doing. The preset `orientation` sets them (35, 50, 0.6, 3); without `march_km_second` and
  `stand_seconds` an orientation plays at `move_day_seconds` a day, and its legs at `legs.day_seconds`, as before. They change no date and no place, only how long the clock takes to pass them.
- `playback.orientation.pass_days` (SR-63, 5 Dec 2026, C-3; every war by the preset `orientation`, 5): a force that reached a row by a route and
  goes on by a route, and would stand there less than this many days under the march at a pace, passes through the row without stopping: it sets
  out again as it arrives, so its march is one move through the row's place on the row's day. A row of more than a day, a row tied to a clash, and
  a longer stand keep their stop. 0 or absent: as before.
- `playback.lifecycle.close_clear` (SR-64, 5 Dec 2026, C-3; the preset `punic-wars`): on an orientation, from the page's last stop (the first stop
  on its last day) every route line finishes fading over `orientation.flags.fade_seconds` (2), and the forces whose last row is one of the battle
  ahead's rows (a clash with `ahead`, SR-60) come up to full strength, with the frame their row's confidence gives.
- `playback.camera.clear_boxes` (SR-54, 5 Dec 2026, C-3; the preset `punic-wars`, read only with a camera plan): each keyframe's view keeps every
  force drawn in its stretch, moving or standing, and every clash coming on, clear of the Key, the clock, the scale and the map's menus (`orkey`,
  `when`, `scale`, `ctl`): it pans just far enough (right, or up or down), or widens a quarter of a zoom level at a time, no further than the one
  bar step the plan allows.
- Reconstruction layer `province-lines` of `sc-1775` (SR-37): boundaries of the time where the traced map has none, method `interpolated`.
