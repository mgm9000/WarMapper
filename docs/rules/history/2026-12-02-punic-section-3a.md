## The Punic Wars, section 3a (Session 13 step 2, 2 Dec 2026)

`pw3-war-declared` (Chapter 3, section 3a: the consuls' war, early 149 to spring 147 BCE) is built from Session 13's list, which Morgan approved
"as written" on 2 Dec 2026 (`claude/punic-wars-session13-approval.md`). It is a campaign like 2a and keeps the rules every orientation keeps
(`tools/consistency_check.py`: all kept): SR-32 (one symbol a side, labelled by its commander), SR-33 (every force tied to the events it meets;
each ends at a clash, a change of hands, or the siege marker B8-3a, except Manilius, Censorinus, Phameas and Piso, whose symbols leave the map at
an event after their last clash), SR-44 (the clock prints the year; the pane prints each event's season or year; no day is in any source), SR-46
(ships on water, men on land: 57 routes, none crossing the other element) and SR-48 (La Marsa as the dagger for Mancinus's way in, PWH-83).

| | Slots | Built | `gate` | Next from the last built section |
|---|---|---|---|---|
| Chapter 3 | 2 | 2 (3a, the siege) | not yet (a Sonnet follow-up) | Zama now leads to 3a (NPW11), 3a to the siege (NPW14), the siege to the course page (NPW13) |

- **Ratings.** 82 position rows: 4 `stated`, `medium` (where Appian or Zonaras puts that force at that named town: Manilius and Piso at Utica,
  Piso at Aspis, Scipio at Utica); 78 `inferred`, `low`. Nothing is `high`. Every camp, assault point and march is drawn from Appian's
  description; Hippagreta is drawn at Bizerte, low (PWH-81, Morgan); Nepheris has a 5 km circle (PWH-12).
- **3a ends where the siege begins:** Scipio's camp (36.8625, 10.2350) and the Carthaginian camp five stades out (36.8640, 10.2540), spring 147.
- **Two named views** (as at Mylae and the Aegates): the whole sheet from Lilybaeum to Acholla, which the page opens on, and Carthage and its
  country, because nearly everything happens within 60 km of the city.
- **Read on the page for 3a** (public domain): Appian 74-117; Zonaras 9.26-29; Florus 1.31 and Orosius 4.22-23 (new sources S235, S236; PWG-30 now
  open for Diodorus only); the *Periochae* 49-51 in Latin (S237). Not drawn, and recorded in PWG-41: Orosius's Tezaga, the towns Manilius took in
  148 (*Periochae* 50), Aegimurus (Zonaras), Piso's town in the interior.
- **Still to do (Sonnet):** the siege's opening text picks up 3a's bridge, and Chapter 3 is marked `gate`.
- **Check:** `tests/orientation/check_punic_ch3.py` (a copy of the Chapter 2 check for Chapter 3): the end summary, bridge and Next, the daggers,
  no hour or weekday, at phone and desktop widths; 3a plays in about 196 s at 1440 by 900 (headless).
