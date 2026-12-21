"""Guilford Courthouse: Babits and Howard's battle chapters applied (prompt B, SC-22; Morgan's answers of 21 Dec 2026).

Babits and Howard, Long, Obstinate, and Bloody (2009) = S181 was read on 21 Dec 2026, chs. 3-8, appendixes A-B and the notes
(report: claude/guilford-babits-howard-report.md in the WarMapper Project). Morgan, 21 Dec 2026:
  1 "Settle and raise to medium"   GH04, GH11 and GH08 settled on the reading already drawn, confidence medium; GCE14's last sentence (D-414 to D-416)
  2 "Agreed"                       GH07 adopts reading C, six guns (D-417)
  3 "Keep as is, add a note."      the end of the battle (about 14:30 in the book) stays a note under GH01; the clock is not changed (D-418)
The book's readings on GH01-GH03, GH06, GH09 and GH10 are recorded as evidence, adopted readings unchanged (D-419), and the S181 row
records the pages read.

No row of Positions, Tracks, Routes or Places changes place or time, so no symbol moves. Text only: Hypotheses (GH01-GH04, GH06-GH11),
Events GCE14 (summary), Units (G-US-EATON, -BUTLER, -LAWS, -STEV, G-BR-RA: notes, S181 added to source_ids), Positions GP02, GP03, GP210, GP212 (notes, S181
added to source_ids), Sources S181.

Run from the repository root (safe to run again: each appended sentence is added once):
    python3 pipeline/guilford_babits_howard_2026_12_21.py   then tools/export_battles.py and tools/build.py.
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'tools'))
import data_io

WAR = 'Revolutionary War'
DAY = '2026-12-21'


def add(T, key, col, extra, sep=' '):
    """Append a sentence to a cell once."""
    old = T.get(key, col) or ''
    if extra in old:
        return
    T.set(key, **{col: (old + sep + extra) if old else extra})


def add_src(T, key, sid='S181'):
    old = T.get(key, 'source_ids') or ''
    ids = [s.strip() for s in old.split(';') if s.strip()]
    if sid not in ids:
        T.set(key, source_ids='; '.join(ids + [sid]))


def main():
    H = data_io.table(WAR, 'Hypotheses')

    # 1. GH04, GH11, GH08: settled on the reading drawn, medium (Morgan: "Settle and raise to medium")
    add(H, 'GH04', 'evidence_for',
        "S181 Babits and Howard, pp. 59-61: Eaton's Halifax District brigade north of the road (from the right: Williams's Warren and "
        "P. Eaton's Franklin militia, then Linton's Nash, Edgecombe and Halifax men); Butler's Hillsborough District brigade south of it "
        "(Moore's Caswell men by the road, then Granville, the two Orange regiments, the small companies, Rowan, Mecklenburg and Guilford). "
        "Map 7, p. 105, the same. p. 110: the brigade next to Lee's Legion on the south flank was Butler's; p. 113: a Caswell man names Butler "
        "as his general; p. 108: a Granville man on the left of the line. Notes 17 and 19 (p. 247): from Greene's papers, Lee, the veterans' "
        "statements to Caruthers and pension declarations (participants' sworn statements, given about fifty years later).", sep='\n')
    add(H, 'GH04', 'evidence_against',
        "Rejected (21 Dec 2026): Ward and Davis cite no report for the placing, and the staff ride's own map and p. 93 contradict its p. 87.", sep='\n')
    H.set('GH04', adopted_because="Babits and Howard place each regiment from the veterans' pension declarations and Greene's papers "
          "(S181 pp. 59-61, n. 17, 19), with Hatch and the staff ride's map. Settled on Morgan's yes, 21 Dec 2026 (D-414). The positions "
          "stay rated low: their coordinates still come from Hatch's plan.",
          confidence='medium', status='Settled', decided_by='Morgan, 21 Dec 2026 (D-414), on Babits and Howard (S181)',
          decided_on=DAY, reviewed_on=DAY, next_step='None.')
    add_src(H, 'GH04')
    add(H, 'GH04', 'history', '21 Dec 2026 (D-414): settled on reading A from Babits and Howard; confidence low to medium.')

    add(H, 'GH11', 'evidence_for',
        "S181 Babits and Howard, pp. 65-67: Lawson's brigade north of the road (Randolph on the right, Holcombe, Skipwith by the road); "
        "Stevens's south (Perkins by the road, Cocke, Moffett under Pope, McDowell under Stuart). Map 7, p. 105, the same. p. 118: Lawson "
        "sent Randolph's and Holcombe's regiments against the 23rd's left flank; p. 124: the 2nd Guards straddled the road against Stevens; "
        "p. 126: Stevens fell near Perkins's regiment, by the road. Ch. 6 nn. 1-5, 9 (p. 257): St. George Tucker's letters of 17 and 18 Mar "
        "1781 (a major in Lawson's brigade); n. 17, 24: Houston's journal (Stevens's brigade); pension declarations. Reports.", sep='\n')
    add(H, 'GH11', 'evidence_against',
        "S181 p. 122: Howard (to Marshall, 1804) wrote that Cornwallis broke Stevens's men north of the road; Babits and Howard read it as "
        "Howard taking Lawson for Stevens, or the Guards fighting on both sides of the road. Ward and Davis follow that line.", sep='\n')
    H.set('GH11', adopted_reading='A', adopted_because="Tucker's letters, written two days after the battle, put Lawson's regiments "
          "north of the road against the British left; Houston and the pension declarations put Stevens's south (S181 pp. 65-67, 118, 124, "
          "126). Reading B traces to Howard's letter of 1804. Settled on Morgan's yes, 21 Dec 2026 (D-415).",
          confidence='medium', status='Settled', decided_by='Morgan, 21 Dec 2026 (D-415), on Babits and Howard (S181)',
          decided_on=DAY, reviewed_on=DAY, next_step='None.')
    add_src(H, 'GH11')
    add(H, 'GH11', 'history', '21 Dec 2026 (D-415): settled on reading A from Babits and Howard; status Open to Settled, confidence low to medium.')

    add(H, 'GH08', 'evidence_against',
        "S181 Babits and Howard, pp. 161-162: Cornwallis reported the guns drove off Washington's cavalry, and Fauntleroy's wound fits that "
        "fire; the story of the order through the Guards first appears in Lee's Memoirs, and Lee was more than a quarter mile away in his own "
        "fight; no participant recorded it; the wounded O'Hara could not have reached the guns before the cavalry. Their reading: the guns "
        "fired on the dragoons and some fleeing Guards were possibly hit. Ch. 8 n. 35 (p. 261): Howard to Marshall, 1804; Cornwallis to "
        "Germain, 17 Mar 1781; Armstrong to Gist, 17 Mar 1781. n. 36: Lee, Memoirs 1:348, 353.", sep='\n')
    H.set('GH08', adopted_because="Cornwallis's report, Howard's and Armstrong's letters (S181 pp. 161-162, n. 35): the guns fired on "
          "Washington's dragoons; the deliberate order is Lee's story, and Lee did not see it. Settled on Morgan's yes, 21 Dec 2026 (D-416).",
          confidence='medium', status='Settled', decided_by='Morgan, 21 Dec 2026 (D-416), on Babits and Howard (S181)',
          decided_on=DAY, reviewed_on=DAY, next_step='None.')
    add_src(H, 'GH08')
    add(H, 'GH08', 'history', "21 Dec 2026 (D-416): settled on reading B from Babits and Howard; confidence low to medium; GCE14's last sentence reworded.")

    # 2. GH07: reading C (Morgan: "Agreed")
    add(H, 'GH07', 'evidence_for',
        "S181 Babits and Howard, pp. 92-95, 219-220: four 6-pounders and two 3-pounders of the 4th Battalion, Royal Artillery, in three "
        "two-gun sections (McLeod, A. O'Hara, Smith; 3 lieutenants, 7 sergeants, 40 matrosses); which guns fought the opening duel is not "
        "known (Tarleton's map shows three; Cornwallis's report points to the 6-pounders); p. 161: two 3-pounders under McLeod at the third "
        "line. n. 29 (p. 255): the British orderly book, the field returns and Cornwallis's letters. Reports.", sep='\n')
    H.set('GH07', adopted_reading='C', adopted_because="The orderly book and field returns (S181 pp. 92-93, n. 29): six guns, four 6-pdr "
          "and two 3-pdr; reading B stands for what was in the opening duel. The playback draws one symbol for the guns. Adopted on Morgan's "
          "yes, 21 Dec 2026 (D-417).",
          confidence='medium', status='Settled', decided_by='Morgan, 21 Dec 2026 (D-417), on Babits and Howard (S181)',
          decided_on=DAY, reviewed_on=DAY, next_step='None.')
    add_src(H, 'GH07')
    add(H, 'GH07', 'history', '21 Dec 2026 (D-417): reading C adopted from Babits and Howard; confidence low to medium.')

    # 3. GH01: the end of the battle as a note (Morgan: "Keep as is, add a note.")
    add(H, 'GH01', 'evidence_against',
        "S181 Babits and Howard, p. 96: the British started forward shortly after noon (reading C; the paragraph's note, n. 33 p. 255, "
        "cites only Du Buy's letter of 18 Apr 1781); p. 95: the cannonade at least twenty minutes; p. 100: the militia had waited nearly "
        "two hours.", sep='\n')
    add(H, 'GH01', 'next_step',
        "Note (D-418, Morgan 21 Dec 2026: keep as is): Babits and Howard end the battle by about 14:30 (S181 p. 169; n. 51, p. 262: "
        "Josiah Grigg's pension gives Col. Beverley Randolph's watch, 2 hours 27 minutes including the outpost skirmishes). The data's "
        "retreat stays 15:00-16:00 (GCE15), after the staff ride and Cornwallis; the clock is not changed. To read: Du Buy's letter and Grigg's pension.")
    add_src(H, 'GH01')
    add(H, 'GH01', 'history', "21 Dec 2026 (D-418, D-419): Babits and Howard recorded under C; the end of the battle noted; adopted reading unchanged.")

    # Record only (D-419): adopted readings unchanged
    add(H, 'GH02', 'evidence_against',
        "S181 Babits and Howard, pp. 53-56 and Map 4, p. 55 (7:00-10:00 a.m.): the lane fight about 07:30-08:00 (Rife, a Legion sergeant, "
        "sun about an hour high; Lee; sunrise 06:30; n. 4, 7, p. 246); the whole morning nearly two hours, ending near 10:00.", sep='\n')
    add_src(H, 'GH02'); add(H, 'GH02', 'history', '21 Dec 2026 (D-419): Babits and Howard recorded; adopted reading unchanged.')
    add(H, 'GH03', 'evidence_against',
        "S181 Babits and Howard, pp. 56, 100: Greene deployed during the two and a half hours Lee won him; the militia waited nearly two "
        "hours for the British.", sep='\n')
    add_src(H, 'GH03'); add(H, 'GH03', 'history', '21 Dec 2026 (D-419): Babits and Howard recorded; adopted reading unchanged.')
    add(H, 'GH06', 'evidence_for',
        "S181 Babits and Howard, pp. 219-221: Americans 4,000-4,400; British 1,900-2,200 (from the field return of 15 Mar and the morning "
        "report); p. 223: losses, British 93 killed, 413 wounded, 26 missing (Cornwallis); Americans 79 killed, 184 wounded, 1,046 missing (Williams).", sep='\n')
    add_src(H, 'GH06'); add(H, 'GH06', 'history', '21 Dec 2026 (D-419): Babits and Howard recorded; adopted reading unchanged.')
    add(H, 'GH09', 'evidence_for',
        "S181 Babits and Howard, p. 65: the Virginians about 300 yards behind the North Carolinians (p. 117 says 400); p. 68: the third line "
        "more than 500 yards behind the Virginians. No report cited for the figures.", sep='\n')
    add_src(H, 'GH09'); add(H, 'GH09', 'history', '21 Dec 2026 (D-419): Babits and Howard recorded; adopted reading unchanged.')
    add(H, 'GH10', 'evidence_for',
        "S181 Babits and Howard, pp. 51-54 and Map 4, p. 55: the lane, the meeting house (about four miles west of the courthouse) and "
        "'Cross Roads', about 0.7 mile east of the meeting house along the road, with Ballenger Road marked (the staff ride: 0.6 mile north; "
        "to measure).", sep='\n')
    add_src(H, 'GH10'); add(H, 'GH10', 'history', '21 Dec 2026 (D-419): Babits and Howard recorded; adopted reading unchanged.')

    # GCE14: the last sentence (D-416)
    E = data_io.table(WAR, 'Events')
    s = E.get('GCE14', 'summary')
    old = "Whether he fired knowingly into his own Guards, over O'Hara's protest, is disputed (GH08)."
    new = ("The story that he ordered it knowing it would hit his own Guards, over O'Hara's protest, first appears in Lee's memoirs; "
           "no one present recorded it (GH08).")
    if old in s:
        E.set('GCE14', summary=s.replace(old, new))
    add_src(E, 'GCE14')

    # Units and positions: notes that said "disputed"
    U = data_io.table(WAR, 'Units')
    for uid, a, b in (
        ('G-US-EATON', 'Which side of the road it held is disputed: GH04.', 'North of the road: GH04, settled (S181 pp. 59-60).'),
        ('G-US-BUTLER', 'GH04.', 'South of the road: GH04, settled (S181 pp. 60-61).'),
        ('G-US-LAWS', 'Which side of the road: GH11.', 'North of the road: GH11, settled (S181 pp. 65-66).'),
        ('G-US-STEV', 'Which side of the road: GH11.', 'South of the road: GH11, settled (S181 pp. 66-67); Babits and Howard put the marksmen ten yards behind (p. 66).'),
        ('G-BR-RA', 'How many guns, and of what weight, is disputed: GH07.', 'Four 6-pounders and two 3-pounders in three sections: GH07 (S181 pp. 92-93); drawn as one symbol.'),
    ):
        n = U.get(uid, 'notes')
        if a in n and b not in n:
            U.set(uid, notes=n.replace(a, b) if uid != 'G-US-BUTLER' else n[:n.rfind(a)] + b)
        add_src(U, uid)
    P = data_io.table(WAR, 'Positions')
    for pid, a, b in (
        ('GP02', 'Which brigade stood north of the road is disputed (GH04): Hatch, and the staff ride\'s Map 16, put Eaton here.',
                 'Eaton north of the road: GH04, settled from Babits and Howard (S181 pp. 59-60), with Hatch and the staff ride\'s Map 16.'),
        ('GP03', 'GH04.', 'Butler south of the road: GH04, settled (S181 pp. 60-61).'),
        ('GP210', 'How many guns: GH07.', 'Six guns in all, four 6-pdr and two 3-pdr: GH07.'),
        ('GP212', 'GH08.', 'Fired on Washington\'s dragoons; the deliberate order through the Guards is Lee\'s story: GH08, settled.'),
    ):
        n = P.get(pid, 'notes')
        if n == a or (a in n and b not in n):
            P.set(pid, notes=n.replace(a, b))
        add_src(P, pid)

    # Sources: S181
    S = data_io.table('Sources and notes', 'Sources')
    S.set('S181', citation="Babits and Howard (Chapel Hill: University of North Carolina Press, 2009), ch. 1 pp. 13-36, ch. 2 pp. 37-51, "
          "chs. 3-8 pp. 52-169 (Map 7, p. 105), appendixes A-B pp. 219-225, A Note on Sources pp. 235-237, notes pp. 240-262",
          **{'page verified?': "yes: read by printed page from Morgan's PDF, 21 Dec 2026 (PDF page = printed page + 21); Map 7 read from the page image"},
          page_offset='21')
    add(S, 'S181', 'used_for',
        "Guilford (21 Dec 2026, prompt B): GH04 Eaton north, Butler south (pp. 59-61); GH11 Lawson north, Stevens south (pp. 65-67, 118-126); "
        "GH08 the guns on the dragoons (pp. 161-162); GH07 four 6-pdr, two 3-pdr (pp. 92-95); GH01 shortly after noon, over by 14:30 "
        "(pp. 96, 169); GH02, GH03, GH06, GH09, GH10 recorded; order of battle and losses (pp. 219-225).", sep='; ')
    data_io.save()


if __name__ == '__main__':
    main()
