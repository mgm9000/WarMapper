## Answers from Morgan (26 Nov 2026): corrections to the South Carolina map

After his first look at the live orientation.
1. Towns show from the beginning (SR-29).
2. Asked what the black solid and dashed lines are: the solid lines are the main roads of 1775 traced from Mouzon; the dash-dot lines are
   the boundaries (the Cherokee line of 1766-67, gone after the cession of May 1777, and the lines with North Carolina of 1764 and 1772).
3. and 4. 1775 to 1779: each year's events at once, growing into a large circle, a 3-second stop with dated bubbles, then shrinking (SR-30).
5. The key loses the ship and the dagger; the dagger is explained in the side pane (SR-28).
6. The 1780 symbols "pulse": the month's clashes swelled and shrank each month, and on the reconstructed map their rings were drawn as dark
   discs (SR-28). Fixed.
Scope: the year reveal is South Carolina's own setting. Towns from the start, the shorter key and the steady month-by-month symbols apply to
every orientation (Morgan's answer the same morning: "yes" to all future orientations).

Later the same morning (26 Nov 2026):
- 1777 and 1778 crossed steadily in 2 seconds; no Continue stop at the end of 1779; 1779 revealed like the years before; 1780 month by month (SR-30).
- The key loses "Ring: this month" and "Town, no side on record yet" (SR-28; all orientations, as his earlier answer).
- Asked whether clicking a battle showing nothing in the pane was by design: no, a bug. On the reconstructed map the click was taken over
  by the traced river or road under the symbol, and where a battle sat on a town the town won. Fixed for every orientation: a battle is
  picked first, then a place, and a traced line only when neither is under the click.

Afternoon (26 Nov 2026): the 1775 base map re-traced and refitted (Morgan: "yes do that job"; run on Opus, project rule 2).
- Asked why some roads took odd angles (above the Catawba Nation): the tracing was right; Session 4's fit of Mouzon's map folded the ground
  over on itself there (303 points along the traced lines, 26 on roads). The refit (`pipeline/georef/sc_mouzon_refit_2026_11_26.py`) drops
  the pairs on 20th-century reservoirs and on the Pee Dee, Little Pee Dee, Waccamaw and Black, stiffens the fit, and adds seven towns as
  controls and two ties across the eastern gap of the scan. No road turns back on itself now.
- The trade: every control is held within 0.5 km (Georgetown and Winyah Bay a few km), but left out in turn a control is found again a
  median 5 km off (Session 4: 1.1 km, folds and all). Roads are now given as good to about 1 km at the towns and 3-5 km between them
  (`precision_m` 4000, confidence low); the Pee Dee, Little Pee Dee and Waccamaw drop to low.
- All 13 roads snapped to Mouzon's double lines from end to end (two had followed a river or a creek); road ends joined to the town or road
  they meet; each river one line across the scan's mounted sections (Lynches Creek was in three pieces).
- Still open: the Congarees. Mouzon's "Old Fort" lies north-west of the Broad and Saluda's meeting as traced, Fort Granby south of it on the
  ground; the meeting or the fort is misread, so the Congarees is not a control and the roads there end some 9 km from the workbook's Granby.

Midday (26 Nov 2026), after pull request 84 was merged: "At end of 1780. Fade out all the actions to the default fade %. Show which towns
are controlled by British with a small Union Jack wavy flag, or the Americans with the original American wavy flag."
- Built as `playback.orientation.flags` (South Carolina's own row, from 1780-12-31). At the end of 1780, after December's bubbles, the map
  stops: the clashes so far fade to the standard 70% (SR-11's `event_dim`), and each place held by one side takes its flag. The British flag
  is the Union flag as it was in 1780 (no St Patrick's cross until 1801); the American is the Stars and Stripes of 14 June 1777, 13 stars in a
  ring. Contested places keep the grey diamond. Forts and posts take flags too, like the towns. Clashes of January 1781 come on at full strength.
- Later the same day: "Fade the action symbol more. Make the flags 10% bigger." The clashes now fade to 40% (`dim` 0.4, South Carolina's
  own value, not the battles' 70%) and the flags are drawn 10% larger (`scale` 1.1).
- Scope: South Carolina only for now (Morgan: "for now do this just for South Carolina but keep it as an open question").
- **Open question:** should every orientation fade its clashes and fly flags at the end of its last full year? **Answered 27 Nov 2026:
  every orientation, at its closing stop** (South Carolina keeps its stop at the end of 1780). Built in the preset `orientation` (clashes to
  40%, flags 10% larger); a playback names its sides' flags.
