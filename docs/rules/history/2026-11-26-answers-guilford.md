## Answers from Morgan (26 Nov 2026): Guilford Courthouse

Session 4 of `claude/hist-340-build-prompt.md` (branch `guilford-courthouse`). Asked before building, as the carry-forward check requires.

- Main map: the reconstructed 1781 map, as at Cowpens (SR-02, SR-15). Scope: Guilford Courthouse; the rule itself is every battle's.
- Where it starts: with the morning fights near New Garden (Lee against Tarleton), not at the cannonade. Scope: Guilford Courthouse only.
- The four choices made for Cowpens were each asked again, and all four apply: places far off the map are shown at its edge with an arrow and a
  distance; the other maps are offered in the map details (the i button), not on the menu; units that break are taken off the map; a column
  on the march is one symbol until it deploys. Scope: Cowpens and Guilford Courthouse. Ask again for the next battle.
- The chapter: Cowpens leads on to Guilford Courthouse for now (`Next links` row N02). Morgan also asked for a map of Greene's and the British
  movements between the two battles: that is the campaign playback, to be built in Session 5 "as planned", when N02 is replaced by two rows.
- The "pilot report" on Cowpens could not be found (repo, Project, Morgan's folder). Morgan approved a list of its improvements rebuilt from the
  Cowpens follow-up work, to be used for every battle built for HIST 340 from now on:
  1. read the National Park Service's troop movement study first, and take positions from its plans where it has them;
  2. rate cautiously, and audit the ratings and the page citations before the pull request, not after;
  3. check where each source prints its page numbers (a scan that prints them at the foot shifts every citation by one);
  4. build the reconstructed map, the other maps, the opening hold and the column settings in the same session as the positions.
- Sources: Morgan downloaded the copies himself (`Historical Info/History 340/Guilford Courthouse`); Babits and Howard (2009) and Baker
  (1981) could not be had and were not read.

Decisions the session made, confirmed by Morgan on 27 Nov 2026 (Session 1 of `claude/sc-storyline-prompt.md`):
- Every Guilford position is rated low (the plans are good to about 75 m on today's ground, and none of the accounts fixes a place closer).
- The retreating Continentals are shown as one symbol on the Reedy Fork road ("a column on the march is one symbol", carried to the retreat).
- The reconstructed sheet has an empty margin south of New Garden, so its title does not lie on the morning fights.

Notes for whoever builds the next battle:
- Ids are shared by all the war workbooks: a new battle's phase, event and route ids must not repeat another war's (Gettysburg already uses
  `PH-G`, `GE` and `RG`; Guilford Courthouse uses `PH-GC`, `GCE` and `RGC`). The exporter stops and says so.
- `python3 pipeline/checks/quote_check.py` checks every quotation in a battle's script against the texts read, with its page (item 2 above).
