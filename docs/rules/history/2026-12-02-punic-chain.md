## The Punic Wars, the chain of the whole story (Session 15, 2 Dec 2026)

**What the session could and could not do.** Session 15 was meant to load, write, assemble and check Chapter 3. Section 3a (`pw3-war-declared`, the
consuls' war of 149 to spring 147) has **no rows**: Session 13's list of 59 events was never approved, and the step that places 3a's forces
(Opus, project rule 1) was not run. Morgan chose "Settled part now; 3a waits for Opus" (2 Dec 2026). So this session did only what is settled
(PWG-40 records the rest). Chapter 2's four campaigns 2c, 2e (two sections) and 2g are also not built. **The course has 18 slots, not the 16 of
the prompt** (Chapter 1 has 7, Chapter 2 has 9 because 2e is two orientations, Chapter 3 has 2); 13 play.

| | Slots | Built | `gate` | Next from the last built section |
|---|---|---|---|---|
| Chapter 1 | 7 | 7 | yes (SR-35 enforced by `tools/build.py`) | to Hannibal's march (2a) |
| Chapter 2 | 9 | 5 (2a, the four battles) | no | Trebia, Cannae, Metaurus and Zama each return to the course page until the campaign after them is built |
| Chapter 3 | 2 | 1 (the siege) | no | the siege returns to the course page (NPW13): the story's last section |

- **The siege's closing summary and bridge** (Summaries kind `end`): the fall and the plunder, then what came next: the ten commissioners, the
  site, Utica's land, the tribute, the yearly praetor, the province of Africa, the triumph and the name Africanus. From Appian 130-135 (White,
  read on the page), Goldsworthy pp. 353-354 and Le Bohec in Hoyos pp. 442-443. The curse on the site is told as each author tells it (PWH-93:
  Appian says the ground was not declared accursed; Le Bohec, after Macrobius, has it consecrated to the gods below); **no salt** (both books call it
  a later invention). Zama's bridge no longer says the Third Punic War "is not built yet".
- **The chain check** (`tests/orientation/check_punic_chain.py`, new): reads the course and every playback file across all three chapters. A built
  section needs a closing summary with a bridge, a Next link whose target agrees with the bridge (the course page while the next slot is not built,
  the next section once it is), a way back that the section before agrees with, and dates that do not run backwards; a chapter is `gate` only if every
  slot is built. A slot not built is a **gap**, listed and not failed (`--strict` fails it). `--browser` opens every built section at its end, checks
  the pane, and clicks Next to see where it lands; `--time` plays each section from start to end and totals the time chapter by chapter.
- **Not changed:** no shared code, no format, no other playback (every other battle file and page is byte-identical to `main`).
- **When 3a is built:** its Next goes to the siege (a Next links row, with the siege's `previous`), the siege's opening text picks up 3a's bridge, 3a
  ends at Scipio's camp before Carthage (36.8625, 10.2350; the Carthaginian camp five stades out at 36.8640, 10.2540), and Chapter 3 is marked `gate`.
