"""The Cowpens result opens the campaign page (27 December 2026; D-171, and D-262 for this one link). Rows only; safe to run twice.

Morgan, 27 Dec 2026: "I agree with the proposal a", then "Also provide a link to the battle."; of three wordings he picked the one that does not
repeat number 1's "Leslie joins Cornwallis".

  1. Leg 1 of greene-carolina-campaign, opened from the HIST 340 Greene chapter, starts with one unnumbered paragraph (kind `plain`, order 0). The words are
     Gate I's own (GRG1), less "joined by Leslie". GRG1 and its scorecard rows are not changed.
  2. battle_links gives the page the link to Cowpens; the player shows it under that paragraph (app/player.js, vwFull).
  3. views.each, leg 1: read_first, so the map waits until the paragraph has been read.

  python3 pipeline/greene_cowpens_opens_campaign_2026_12_27.py
"""
import json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'tools'))
import data_io

SN, CH, CA = 'Sources and notes', 'hist-340-greene', 'greene-carolina-campaign'

L = data_io.table(SN, 'Chapter view lines')
line = {'kind': 'plain', 'text': "Morgan has destroyed Tarleton's force at Cowpens. Cornwallis is already marching into North Carolina.", 'at': '1781-01-17', 'source_ids': 'S148; S166',
        'how written': "Gate I's text (GRG1) without \"joined by Leslie\", which number 1 says; the wording picked by Morgan, 27 Dec 2026 (D-171)",
        'notes': 'Pages as GRG1: S148 pp. 74-76; S166 p. 996'}
if L.has((CH, CA, 1, 0)): L.set((CH, CA, 1, 0), **line)
else: L.add(dict({'chapter_id': CH, 'playback_id': CA, 'view': 1, 'order': 0}, **line))

D = data_io.table(SN, 'Chapter display')
if not D.has((CH, CA, 'battle_links')):
    D.add({'chapter_id': CH, 'playback_id': CA, 'setting': 'battle_links', 'value': '["cowpens"]',
           'why': 'D-171 (Morgan, 27 Dec 2026: "Also provide a link to the battle."): the one full-battle link of the chapter; it changes D-262 (15 Dec) for Cowpens only'})
key = (CH, CA, 'views.each'); each = json.loads(D.get(key)['value'])
if not each[0].get('read_first'):
    each[0]['read_first'] = True
    D.set(key, value=json.dumps(each), why=D.get(key)['why'] + '. 27 Dec 2026 (D-171): leg 1 waits until its opening paragraph has been read (read_first)')
data_io.save()
print('leg 1 opens with: %s' % line['text'])
