# Session 5 (Sonnet, 11 Dec 2026): rows NOT loaded, and why

Everything here is a DRAFT. Morgan has not read it.

## Held (not in the CSV master copy)
- Gates GRG3 and GRG4, plans GRP3-US, GRP3-CR, GRP4-US, status rows GOS-3-* and GOS-4-*: a gate's `playback_id` must name a Playbacks row, and `greene-sc-1781` has none yet (the exporter treats a missing playback as an error).
- Journey, concept, forces (Nov 1780) and 1780 clashes rows (Session 3 files): they need positions, and Positions has no `intent` column for plans and hopes. A new column is a data-layout change (project rule: Opus or Fable). Coordinates for West Point, Preakness, Head of Elk and Mount Vernon also still need a gazetteer.
- Legs for the 1781 page: `s5-leg-drafts-greene-sc-1781.csv`. A Summaries row needs its playback to exist.
- Held to Session 7 by D-129: Ramsour's Mill, Wahab's Plantation, Charlotte, and the date of Hammond's Store (GRH12).

## Corrections the held rows need before loading
- GRG4 verdict_why quotes "completely prostrated" (Johnson, S182 p. 232). That phrase is not in the Johnson text I extracted. Nearest wordings: "he, in this affair, prostrated the power of the enemy in the south" (about PDF p. 444, about Eutaw) and "prostrated though it was, at the Eutaws" (about PDF p. 263). Re-check against the book, then change the quote or drop it.
- GOS-3-US1 quotes "We fight get beat and fight again" (S245): not checked this session.
- GOB-CR2 quotes "without receiving any reinforcements" (S166): source text not available to me; quote_check could not find it. It is LOADED as a draft, so Morgan or Opus should check it.

## Corrected in the loaded rows
- "starving with cold and hunger, without tents and camp equipage" is Gates's wording in an extract Greene enclosed (Greene Papers VI p. 543), not Greene's. Greene's own words are "starving with Cold and Hunger" (to Jefferson, 6 Dec, p. 530). GB-C and GOS-0-US2 now say that. Morgan to confirm.
