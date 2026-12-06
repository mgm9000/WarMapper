"""D-74 of the Punic Wars open items (Morgan, 5 Dec 2026): the first four unit fates the books settle.
Safe to run any number of times (a track already `stays` is left).

  python3 pipeline/punic_d74_fates_2026_12_05.py
  python3 tools/export_battles.py && python3 tools/build.py

The Opus audit of R-12 found 20 of the 41 `broken` end states wrong (claude/punic-wars-map-review-r12-audit.md); it had read Polybius, Appian and Livy but not
Lazenby or Goldsworthy. Morgan asked on 5 Dec 2026 that Lazenby and Goldsworthy be read for them. For four tracks both the audit and a book say the force did
not break, and `stays` needs no clash row, no route and no approval, so these four change; the others are in claude/punic-wars-map-review-d74-fates.md
for Morgan.
  trebia PW-TR-NUM       the Numidian horse: Lazenby, Hannibal's War, pp. 56-57: they fall on the Roman flanks with the skirmishers; none of the three accounts
                         has them break (Polybius 3.73.7).
  cannae PW-CN-NUM       the Numidian horse on the right: Lazenby pp. 83-84: they hold the allied cavalry in check, then Hasdrubal sends them in pursuit.
  carthage-siege PW-CA-BI    Bithya's supply ships: Goldsworthy, The Punic Wars, p. 349: a few ships kept getting through the blockade.
  carthage-siege PW-CA-GUL   Gulussa's Numidian horse: Goldsworthy p. 351: his men pursue the beaten army at Nepheris.
"""
import os, openpyxl
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WB = os.path.join(ROOT, 'data', 'WarMapper battle data', 'Punic Wars.xlsx')
TRACKS = {('trebia', 'PW-TR-NUM'), ('cannae', 'PW-CN-NUM'), ('carthage-siege', 'PW-CA-BI'), ('carthage-siege', 'PW-CA-GUL')}
wb = openpyxl.load_workbook(WB); ws = wb['Tracks']; C = {c.value: i + 1 for i, c in enumerate(ws[1]) if c.value}; n = 0
for i in range(2, ws.max_row + 1):
    if (ws.cell(i, C['playback_id']).value, ws.cell(i, C['track_id']).value) in TRACKS and ws.cell(i, C['end_state']).value != 'stays':
        assert ws.cell(i, C['end_state']).value == 'broken', 'the end state has changed: look at it'
        ws.cell(i, C['end_state'], 'stays'); n += 1
wb.save(WB); print('Tracks: %d end states set to stays' % n)
