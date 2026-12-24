"""The dragoon rule (D-452, 24 Dec 2026): which units are dragoons, and which are militia.

Morgan, 24 Dec 2026 (D-300): "Drop standing rule that a horseshoe indicated militia. Make a rule that a horseshoe inside a cross line infantry unit
symbol represents a dragoon. Apply to all battles when dragoons were a military unit." Asked the same day which units that is, he changed the mark:
"Use the calvary symbol (one diagonal line) for all cavalry and dragoons. If the unit is specified as Dragoon in the sources put "Dragoon" inside the
unit box." And of Lee's Legion on the 1781 map (GS-LE, horse and foot in one symbol): "Stay cavalry".

Until now the branch Dragoons was on militia only (12 units, on two retired pages), and every true dragoon was Cavalry. Here:
  1. the 12 militia units become Militia (the word Militia in the frame). Their size marks are not touched (D-299 is open);
  2. the units a source on their own rows calls dragoons become Dragoons (the words are quoted below).
No place, time, route, method or rating is touched. The battle file format is unchanged: `dragoons` and `militia` are both values it had.

Run once, from the repo root: python3 pipeline/dragoon_rule_2026_12_24.py
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'tools'))
import data_io

MILITIA = ['SC-M4-US', 'SC-M6-US', 'SC-M7-SCE28-US', 'SC-M7-SCE29-US', 'SC-M7-SCE30-US', 'SC-M7-SCE31-US', 'SC-M7-SCE33-US', 'SC-M7-SCE34-US',
           'SC-M7-SCE35-US', 'SC-M7-SCE37-US',   # sc-orientation (retired 20 Dec 2026)
           'GB-SU', 'GB-MA']                     # greene-operational-brief (retired 23 Dec 2026)

DRAGOONS = {   # unit: where its own rows have a source call it dragoons
    'T-GB-16LD': "its name, 16th Light Dragoons (S21, S22); T17, T62: the twenty dragoons got away over the bridge (S21, S59)",
    'C-US-WASH': "the 3d Continental Light Dragoons; Morgan's report: \"the dragoons\" (S96, CP32); 72 dragoons and 45 mounted militia (S95 p. 94)",
    'C-US-3LD': "its name (S95 p. 94); drawn as part of C-US-WASH",
    'C-US-MCCM': "enrolled as dragoons the night before (McJunkin, S101; S103 pp. 64-65); drawn as part of C-US-WASH",
    'C-BR-17': "its name, 17th Light Dragoons (S95 p. 76, S97)",
    'C-BR-OGIL': "Tarleton: fifty dragoons on each flank (S97, CP43); the 50 British Legion dragoons under Ogilvie (S104 p. 63, CP42)",
    'C-BR-LEGC': "Tarleton: about two hundred dragoons forsook their leader (S97, CP112)",
    'G-US-WASH': "the 1st and 3rd Continental Light Dragoons; Greene: \"the dragoons of the 1st and 3rd regiments\" (S140, GP07)",
    'G-US-LEEC': "Lee's dragoons (S144 p. 74, GP23)",
    'G-BR-TARL': "Loyalist dragoons unhorsed (S144 p. 74, GP111)",
    'SC-M7-SCE36-US': "its name, Washington's dragoons (S131, S132); retired page",
    'SC-M7-SCE38-US': "its name, Washington's dragoons and mounted militia (S132, S95); retired page",
}

T = data_io.table('Revolutionary War', 'Units')
for u in MILITIA:
    assert T.get(u, 'branch') == 'Dragoons' and 'ilitia' in T.get(u, 'unit_name'), u
    T.set(u, branch='Militia')
for u in DRAGOONS:
    assert T.get(u, 'branch') == 'Cavalry', u
    T.set(u, branch='Dragoons')
data_io.save()
print('%d units to Militia, %d to Dragoons' % (len(MILITIA), len(DRAGOONS)))
