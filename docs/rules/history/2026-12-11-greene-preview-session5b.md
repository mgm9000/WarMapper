## The HIST 340 Greene preview, Session 5b (11 Dec 2026, Fable): plans and hopes, the brief's forces, the 1781 page

Built on branch `claude/greene-session5b`, on top of Session 5's rows (pull request 188). Choices made in this session, proposed for Morgan's
review (none is a standing rule until he says so):
- **Plans and hopes (BP-50) are never steps.** A Positions row with `intent` (`plan` or `hope`) and `intent_basis` (its letter or order) goes to
  its track's `intents` in the battle file, not to its steps: no force moves along it, no route line is left, and no check of marches sees it.
  The page draws the standard dashed arrow ahead from the force to the place, with "plan" or "hope" at its head and a box headed "A plan, not
  a move" (`docs/battle-file.md`). `tools/data_io.py` and the format check fail one with no basis, no source, or a `stated` or `high` rating.
  Scope: any playback; used first on `greene-operational-brief` (retired on 23 Dec 2026, replaced by the lead-up). Every battle file without such rows is unchanged.
- **The preview's two new pages share a preset, `greene-preview`:** the camera plan, end states, lines that grow and go, one movement rate and
  the reading boxes (SR-54, SR-55, SR-65, SR-66, SR-67; Morgan, 10 Dec 2026, A3), without the Punic Wars' naval and ancient parts.
- **A preview's own pages are not held byte for byte to `main`** (`tools/build.py`, `PREVIEW_ONLY`; `tests/preview/check_preview.py`): building
  them is the preview's work. Every other battle file and page still is, and no existing page may link to a preview-only page.
- **The brief opens on 20 Oct 1780** (Greene at West Point, the day before he left), not 22 Oct, so that his first stop is on the map. (Retired on 23 Dec 2026, replaced by the lead-up, `greene-lead-up-1780`, View 1; D-426.)
- **Static forces on the brief are tied to the map as SR-33 asks** by a record of who held the place they stand at (Clinton at New York, the
  French at Newport, Cornwallis at Winnsboro, the Southern Army at Charlotte), and the partisans by four clashes of those weeks copied from
  `sc-orientation` with their sources (Tearcoat Swamp, Fish Dam Ford, Blackstock's, Halfway Swamp). (Retired on 23 Dec 2026, replaced by the lead-up, `greene-lead-up-1780`, View 1; D-426.)
- **On `greene-sc-1781` a camp, ferry or tavern the sources name but do not place** is drawn from a stated distance or from the traced rivers
  and roads of `sc-1775`, always `inferred` and `low` with a wide `precision_m`; no march has a named road, so each is a straight dashed line.
  Watson's column, Cruger's garrison, Pickens and Clarke are told in boxes and clashes, not drawn as symbols (one symbol a force, SR-32).
- **Three opening boxes of real length** did not fit side by side at 1440 by 900: the placer now tries narrower, taller boxes before it lets
  one lie on another. They still cover most of the forces until Next (in presenter mode they come up one at a time).
- **Morgan's answers, 11 Dec 2026 (after the first look):** Sumter leaves the map after Quinby Bridge with a box, since no source read places him
  afterwards (D-130: "Agreed Go with B"); Gate IV's verdict paraphrases Johnson and quotes no one, so the gates quote only Greene (D-132: "Use the
  paraphrase"); Orangeburg's flag stays British at the page's end, as the record has it (D-131); the three opening boxes are kept as they are for
  now (D-133); "Stewart", Johnson's spelling (D-134). On the roads ("there are no historical roads that can be used?"): eight of the 1781 marches
  follow roads traced from Mouzon 1775, each inferred and low; the rest stay straight lines until more of Mouzon's roads are traced.
