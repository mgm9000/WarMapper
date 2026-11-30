"""29 Nov 2026 (evening), Morgan: "May 1779 Moultrie and Prevost. There are no info boxes. Why not?" and "On 31 May 1780 units move around
Camden. Why is there no info box for that movement?" The orientation's forces had no callouts, so its month stops gave boxes to the clashes
only. One callout per force per month on its leading waypoint, each a sentence from that row's own activity and notes (already sourced on
the row); drafts for Morgan's review. Also:
- Cowpens framed closer during the fight (Morgan: "The map is zoomed too far out during the actual engagements from about 0650 to about
  0800"): Follow looks 4 minutes ahead (was 12), with a 40 m margin (was 70) and a smallest box of 420 by 320 m (was 620 by 460); Washington's
  cavalry, waiting in the rear, is left out of the frame until 07:30.
- Next from Cowpens and from the campaign opens the next map on its own opening, the hand-off (Morgan: "When starting the Greene Campaign map
  by clicking the link from Cowpens, it starts wrong"): opens_at cleared on N02 and N03.
Safe to run again. Then: python3 tools/export_battles.py && python3 tools/build.py
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from storyline_fixes_2026_11_29 import book, cols, rows, FOLDER   # the helpers (running the import re-applies that script's changes, which is safe)

CALLOUTS = {
    # M1, April to June 1779
    'SC-M1-CR-01': "Prevost's army, about 2,400, crosses the Savannah at Purrysburg into South Carolina.",
    'SC-M1a-US-01': "Moultrie's force, about 1,200, is left at Black Swamp when Lincoln marches for Augusta.",
    'SC-M1-CR-06': "Prevost crosses the Ashley and summons Charleston from his camp at Ashley Ferry on 11 May.",
    'SC-M1a-US-06': "Moultrie falls back past Jacksonborough and Dorchester and enters the Charleston lines on 9 May.",
    'SC-M1b-US-03': "Lincoln's army, about 1,200, comes down from the Edisto to Bacon's Bridge on 19 May.",
    # M2, February to May 1780
    'SC-M2-CR-02': "Clinton's army, about 8,500 from New York, lands on Simmons Island on 11 Feb.",
    'SC-M2-CR-05': "Clinton crosses the Ashley unopposed on 29 Mar, covered by galleys, and closes on the town.",
    # M3, May 1780
    'SC-M3-US-01': "Buford's detachment, 350 to 400 Virginians with two 6-pounders, is at Rugeley's Mill on 26 May.",
    'SC-M3-CR-02': "Tarleton's detachment, about 270, rides through Camden after Buford, who is about 20 miles ahead.",
    # M4 and M5, July and August 1780
    'SC-M4-US-01': "Sumter's brigade, about 300 South Carolinians, gathers at Land's Ford with Davie's men.",
    'SC-M5-US-01': "Gates's army, 3,052 rank and file fit for duty, marches from Deep River for Camden.",
    'SC-M4-US-06': "Sumter goes up the west bank of the Wateree after taking Cary's Fort.",
    'SC-M4b-CR-01': "Tarleton leaves Camden early on 17 Aug up the east bank after Sumter.",
    'SC-M5-US-02': "Gates reaches Rugeley's Mill on 13 Aug and marches by night on the 15th.",
    'SC-M5b-CR-01': "Cornwallis reaches Camden on the night of 13-14 Aug and takes over from Rawdon.",
    # M6, September and October 1780
    'SC-M6b-CR-01': "Ferguson's corps, about 1,000, is in and about Gilbert Town.",
    'SC-M6-US-03': "The Overmountain Men, about 1,040, cross the mountains; Cleveland and Winston join at Quaker Meadows.",
    'SC-M6-US-06': "At the Cowpens on 6 Oct, Williams's and Lacey's South Carolinians join the column.",
    'SC-M6b-CR-02': "Ferguson's corps spends two full days in camp at Tate's plantation.",
    # M8, December 1780 and January 1781
    'SC-M8-US-03': "Morgan's detachment leaves Charlotte on 21 Dec, crosses the Catawba and camps at Grindal Shoals.",
}
ws = book('Revolutionary War')['Positions']; C = cols(ws)
r9 = rows(ws, pos_id='SC-M1-CR-09')
if r9: ws.cell(r9[0], C['callout']).value = None   # a May stop shows each force's latest callout: Prevost's summons, not the Stono post
for pid, text in CALLOUTS.items():
    r = rows(ws, pos_id=pid); assert len(r) == 1, pid
    ws.cell(r[0], C['callout'], text)
PS = book('Revolutionary War')['Playback settings']; PC = cols(PS)
WHY = 'Morgan, 29 Nov 2026: "The map is zoomed too far out during the actual engagements from about 0650 to about 0800".'
for k, v in {'follow.lookahead': 4, 'follow.margin': 40, 'follow.min': '[420, 320]', 'follow.wait': '[{"until": "1781-01-17T07:30", "tracks": ["C-US-WASH"]}]'}.items():
    rr = rows(PS, playback_id='cowpens', setting=k); r = rr[0] if rr else PS.max_row + 1
    PS.cell(r, PC['playback_id'], 'cowpens'); PS.cell(r, PC['setting'], k); PS.cell(r, PC['value'], v); PS.cell(r, PC['why'], WHY)
NL = book('Revolutionary War')['Next links']; NC = cols(NL)
for lid in ('N02', 'N03'):
    r = rows(NL, link_id=lid)[0]; NL.cell(r, NC['opens_at']).value = None
book('Revolutionary War').save(os.path.join(FOLDER, 'Revolutionary War.xlsx')); print('callouts:', len(CALLOUTS))
