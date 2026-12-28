## The Siege of Carthage (Session 14, 2 Dec 2026)

`carthage-siege` (Chapter 3, section 3b) is not yet a column of the table above (Chapter 3's columns wait for section 3a: Session 15 chained what is built, see the next section). It is a
tactical playback on the phase clock and keeps the rules every tactical battle keeps (`tools/consistency_check.py`: all kept), with these
besides: SR-31 (the works of the siege come on in their phases), SR-36 (the Mediterranean map under it), SR-44 (each phase's date at the
precision the sources give; no day of the siege is in any source read), SR-45 (thirteen phases, no hours), SR-46 (ships on water, men on land:
the loader refuses a row that is not), SR-47 (labels carry `place_id`; Megara, the taenia and the lake are new in the index) and SR-48 (Hurst's
seafront as the dagger for the quay, PWH-87).

- **The plan of the city is a WarMapper sketch, every line low** (Morgan, 2 Dec 2026: "Sketch + Falbe + Harvard"): `carthage-146`, written by
  `pipeline/recon/punic_ch3_carthage_2026_12_02.py`. Only the two harbours and the hill of Byrsa are known on the ground. Falbe's plan of 1833
  and the French army map of 1897 are not fitted yet (PWG-36: an Opus task, project rule 2).
- **Every position is low.** 9 of 51 rows are `stated` (Appian names the place the body was at: the lines, the mole, the quay, the round
  harbour, the forum, the temple on Byrsa, Nepheris); the rest are `inferred`. Four rows have their place rated `medium`, all at the round
  harbour or on Byrsa. Nothing is `high`.
- **New in the shared code, each gated so that no earlier playback changes** (all are unchanged against `main`): a phase's own date; a
  reconstruction feature that comes on in its phase; `follow.wait[].from`. See `docs/battle-file.md`, "The ancient world".
- **Where the books disagreed with the drawing, and what Morgan decided (2 Dec 2026, after the audit).** Goldsworthy's sketch map (p. 342)
  puts the triple wall, and so the Roman lines and Megara's wall, about 3 km nearer the city than the drawing, which sets it where today's
  isthmus is 25 stades wide: Morgan keeps the drawing as it is (PWH-79). Goldsworthy has the quay attacked from the mole (p. 351): Morgan
  moved the quay from the seafront (Hurst), his first choice, to the sea front beside the old harbour mouth, and the seafront is now the
  dagger (PWH-87).
- **The position rows were audited by Opus the same day** (the project's review step; Morgan said yes). Nothing was rated too high and no
  body moved. A `stated` row now covers only the phase in which Appian names the place: the army in its lines after phase 3 and the 4,000 on
  the brick wall after phase 8 are separate `inferred` rows (PW-CA49, PW-CA50), and the fleet has a row from phase 1 (PW-CA51). The quay
  force's label lost its "(4,000)", which is the number on the wall, not of the attack. Cross-checks no longer cite Polybius 38.20-21 for
  the harbour, the forum or the streets, which those fragments do not reach, nor any book for Laelius's march, which is in Appian alone.
- **Zonaras, the Periochae and Polybius 38 were read on the page** in the copies Morgan attached the same day: Zonaras 9.29-30 (Loeb Dio II
  pp. 391-397), Livy's *Periochae* 51 (Lendering's translation; new source S229) and Polybius 38 (Loeb VI pp. 403-409, 433-439). Zonaras
  and the *Periochae* are cross-checks only: no row is placed or rated from them. PWG-30 stays open for Florus, Orosius and Diodorus. Both ancient accounts have the Megara
  attack by land at night (PWH-84); both say the old harbour mouth was closed, where Appian says only that Scipio meant to close it; Zonaras
  has Laelius against a fortress held by Bithias and names no Nepheris, and has the Carthaginians give up all but the Cothon and Byrsa
  straight after the night attack, where Appian has Scipio withdraw. The Loeb's chapter numbers for Polybius 38 are as cited.
- **Settings Claude set, each with its why on the row:** the scale bar in kilometres; a move taking 25 minutes of a phase; `follow.wait` for
  the army, the garrison, the fleet and the two columns for Nepheris; terrain at tile zoom 12 with buildings cleaned off, as Manila.
- **Check:** `tests/orientation/check_punic_siege.py` opens the page at phone and desktop widths, checks each phase's date, that no hour or day
  is shown, that both sides are drawn in every phase and that the works come on in their phases.
