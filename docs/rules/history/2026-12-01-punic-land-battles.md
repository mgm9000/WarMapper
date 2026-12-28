## The land battles of the Second Punic War (Sessions 10 and 11, 1 Dec 2026)

`trebia`, `cannae`, `metaurus` and `zama` are not yet columns of the table above (Session 12 adds them with the chapter's other playbacks).
They are tactical battles on the phase clock and keep the rules every tactical battle keeps (`tools/consistency_check.py`: all kept), with
these besides: SR-36 (the Mediterranean map under each), SR-44 (the date at the precision the sources give: "Dec 218 BCE", "2 Aug 216 BCE",
"22 Jun 207 BCE", "202 BCE": no source read gives Zama a day or a season), SR-45 (phases, no hours), SR-47 (labels carry `place_id`) and
SR-48 (the other bank at the Trebia and at Cannae, three other sites of the Metaurus and two of Zama as daggers). Every position in a fight
is `inferred` and `low`; six rows at a town an ancient writer names are `stated` and `low`; nothing is `high` (Morgan, 30 Nov 2026).

New here, each gated so that no earlier battle changes (all are byte-identical):
- A branch of unit, `elephants`, drawn as an elephant with no frame (the first mark, an arch in the usual frame, could not be found on the map:
  Morgan, 1 Dec 2026, "Where are the elephants?"). `symbols.elephants` = `left` turns them to face west (Zama). At Zama they are three groups.
- The Opus audit of 1 Dec 2026 (`claude/punic-wars-session10-11-audit.md`): its clear findings are made by
  `pipeline/punic_ch2_audit_fixes_2026_12_01.py`; no rating was raised.
- **The elephant shape is for the Punic Wars only** (Morgan, 1 Dec 2026: "Just for punic wars", asked "all maps or just this one?").
  It is the setting `symbols.elephants` (`right` or `left`) on each Punic Wars playback that has elephants. A later Punic Wars battle
  with elephants must set it; a battle of another war gets the plain frame until Morgan says otherwise.
- **Morgan's decisions on the audit's open questions** (1 Dec 2026; `pipeline/punic_ch2_morgan_decisions_2026_12_01.py`):
  - The Trebia: "West bank, but make a note" (PWH-06). The note is on the row and in the page's notes.
  - Cannae: "The end of the Roman left should rest on the base of the hill" (PWH-75). The foot of the hill is taken from the elevation
    tiles; the Roman right stays on today's river; the drawing is four fifths the first one's size and faces south-west by south.
  - The Metaurus: "Stay with Polybius" (PWH-69). The elephants stand before the Spaniards on the right, where Nero strikes.
  - Zama: "Keep the second line back" (PWH-74). "Use Appian's numbers and make a note" (PWH-73).
- `bases[].region_fade`: the regional map's rivers fade out as a field's own sheet fades in, so one river is not drawn twice.
- The loader refuses a row that lies across the river from the adopted bank (`pipeline/punic_ch2_battles_2026_12_01.py --check`), as the
  sea battles' loader refused a row on land.
- Zama's sheet is an illustration of a possible field and says so in its title, its details, its opening text and a label on the map.
- The scale bar is in kilometres and a move takes 25 minutes of a phase, as in the sea battles.

**2 Dec 2026, Session 12 (Chapter 2, section 2a, Hannibal's march):**
- A third side for **peoples acting for themselves** (`PUN-IND`, black triangle; Morgan, 2 Dec 2026), each force labelled by its people: the
  Volcae, the Allobroges, the tribes of the gorge, the Vaccaei, the Carpetani, the peoples north of the Ebro. Gauls or Spaniards serving in an army
  are drawn with that army. A unit on a black side is drawn in black (before, it fell back to blue: Hiero's army in 1a changes colour).
- The storyline gate (SR-35) lets a chapter's last section lead on to the next chapter's first section once that is built, instead of the
  course page: the Aegates now leads on to Hannibal's march (`tools/build.py`, `chapter_gate`).
- The route over the Alps is Lazenby's (Morgan, 1 Dec 2026); every other reading is a dagger at its point with a short name (SR-48). The
  decisions and the scholarship behind them: `claude/punic-wars-session12-decisions-2a.md`.
