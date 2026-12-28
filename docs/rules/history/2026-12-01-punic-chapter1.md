## The Punic Wars, Chapter 1 (Session 7, 1 Dec 2026)

Chapter 1 is seven playbacks read in order (course `punic-wars`, chapter `punic-1`, marked `gate`): 1a `pw1-sicily` (orientation), 1b `mylae`,
1c `pw1-fleets`, 1d `ecnomus`, 1e `pw1-africa`, 1f `pw1-lilybaeum` (campaigns in legs), 1g `aegates`. The battles keep the rules of the
section above. For the four orientation pages, `tools/consistency_check.py` and `tests/orientation/check_punic_ch1.py` give:

| Rule | 1a | 1c | 1e | 1f | Enforced by |
|---|---|---|---|---|---|
| SR-02, SR-04 Open on the regional map, nothing drawn before play | A | A | A | A | check; browser test |
| SR-09 Credits in the i button | A | A | A | A | check |
| SR-15 One main map (the Mediterranean reconstruction) | A | A | A | A | check |
| SR-22 Rights recorded for every source | A | A | A | A | check (warning) |
| SR-25 No note under the clock | A | A | A | A | check |
| SR-28 Clashes by who won, sourced; disputed ones with the other reading | A | A | A | A | check |
| SR-29 Control of places, each change dated and sourced | A | A | A | A | check |
| SR-30 One stop at the end; legs run on by themselves | A | A | A | A | preset; browser test (no stop waits for a click) |
| SR-32 One symbol a side for each force on the move | A | A | A | A | data (Session 5) |
| SR-33 The connection rule (a storm may end a movement, Punic Wars only) | A | A | A | A | check (fails); the control case warns |
| SR-34 Campaigns in legs (a season a second) | N | A | A | A | Summaries kind `leg`; setting `orientation.legs.day_seconds` 0.011 |
| SR-35 The storyline gate (summary, bridge, Next, way back) | A | A | A | A | build (`chapter_gate`); browser test |
| SR-44 Years only, as the sources give them | A | A | A | A | player; browser test (no weekday, no hour) |
| SR-46 Fleets at sea, armies on land | A | A | A | A | check (`sea_land_rules`) |
| SR-47 Place names Ancient / Modern / Both | A | A | A | A | browser test (all three settings on one view) |
| SR-48 Other readings as daggers (Hercte in 1f) | N | N | N | A | player |

The control warnings left (Messana 264, Agrigentum 262, Panormus 258, Lilybaeum 249, Drepana 242) are forces besieging or camped beside a
place the other side holds, as Session 5 found (`claude/punic-wars-session5-research.md`, section 3): shown to Morgan, nothing changed.
