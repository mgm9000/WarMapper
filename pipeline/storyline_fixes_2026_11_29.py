"""29 Nov 2026: Morgan's review of the HIST 340 South Carolina chapter (orientation, Cowpens, Greene's campaign, Guilford Courthouse).
Workbook changes only; safe to run again. Then: python3 tools/export_battles.py && python3 tools/build.py

1. The chapter's name: "South Carolina, 1775 to the Battle of Cowpens January 1781" (Morgan), on the orientation's title, page title,
   the Cowpens back button and the campaign row.
2. Place names without the second name in brackets (Morgan: "Remove the names that are in parenthesis on the maps"): Charleston, Fort
   Sullivan, Esseneca, Fort Granby, Fort Galphin, Cheraw, Halifax Court House. The other names stay in each row's notes.
3. Cowpens and Guilford Courthouse on the regional map (Morgan: "Show the location of Cowpens and Guilford Courthouse on the map"): a town
   name for Cowpens on the 1775 reconstruction, and the Guilford name spelt as the playbacks spell it.
4. The province lines of 1775 where Mouzon's traced lines stop (SR-37): the layer "province-lines" of sc-1775, written by
   pipeline/recon/province_lines_2026_11_29.py.
5. Hand-offs along the chapter (Morgan: Cowpens "should start zoomed out from the previous map showing Cowpens centered"; the campaign
   "Start with Cowpens in view ... Fade these units out. Fade in Greene and Cornwallis"; Guilford "Start the map from where the previous one
   left off with Greene and Cornwallis symbols on the map and the appropriate zoom"): playback.handoff on Cowpens, the campaign and
   Guilford Courthouse. The exporter places each symbol where the named track of the playback before ends (tools/export_battles.py).
   The campaign's regional terrain is read at tile zoom 9, as the orientation's, so the close view at Cowpens is not blurred.
6. Guilford Courthouse: the morning framed closer (Greene's camp left out of the Follow frame until 10:45, so the fights near New Garden
   are seen at about 500 yards to the inch), and what came next after 16:05 (playback.after): Greene's retreat over Reedy Fork to the iron
   works on Troublesome Creek (S140), and Cornwallis's march from 18 March by Bell's Mill and Cross Creek to Wilmington, 7 April (S183,
   S184), dashed and dated, inferred and low. Two new sources, S183 and S184.
"""
import os
import openpyxl

FOLDER = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'data', 'WarMapper battle data')
WB = {}


def book(name):
    if name not in WB: WB[name] = openpyxl.load_workbook(os.path.join(FOLDER, name + '.xlsx'))
    return WB[name]


def cols(ws):
    return {ws.cell(1, c).value: c for c in range(1, ws.max_column + 1) if ws.cell(1, c).value}


def rows(ws, **match):
    """Row numbers whose cells equal every value in match (by column heading)."""
    C = cols(ws); out = []
    for r in range(2, ws.max_row + 1):
        if all(ws.cell(r, C[k]).value == v for k, v in match.items()): out.append(r)
    return out


def put(sheet, match, col, value, wbname='Revolutionary War'):
    ws = book(wbname)[sheet]; C = cols(ws); rr = rows(ws, **match)
    assert len(rr) == 1, (sheet, match, len(rr))
    if col not in C:
        C[col] = ws.max_column + 1; ws.cell(1, C[col], col)
    ws.cell(rr[0], C[col], value)
    return rr[0]


NAME = 'South Carolina, 1775 to the Battle of Cowpens January 1781'

# 1. the chapter's name
put('Playbacks', {'playback_id': 'sc-orientation'}, 'title', NAME)
put('Playback settings', {'playback_id': 'sc-orientation', 'setting': 'page_title'}, 'value', NAME)
put('Next links', {'link_id': 'N01'}, 'back_label', NAME)
put('Campaigns', {'campaign_id': 'ARW-SC'}, 'name', NAME + ' (HIST 340 chapter)')

# 2. one name per place on the map
RENAME = {'SCP01': 'Charleston', 'SCP03': 'Fort Sullivan', 'SCP06': 'Esseneca', 'SCP13': 'Fort Granby', 'SCP14': 'Fort Galphin',
          'SCP17': 'Cheraw', 'CGP04': 'Halifax Court House', 'CGP06': 'Cheraw'}
ws = book('Revolutionary War')['Control places']; C = cols(ws)
for pid, new in RENAME.items():
    r = rows(ws, cplace_id=pid)[0]; old = ws.cell(r, C['name']).value
    if old == new: continue
    ws.cell(r, C['name'], new)
    note = ws.cell(r, C['notes']).value or ''
    alt = old[len(new):].strip()
    if alt and alt not in note: ws.cell(r, C['notes'], (note + ' ' if note else '') + 'Also called %s; the map shows one name (Morgan, 29 Nov 2026).' % alt.strip('()'))
put('Events', {'event_id': 'SCE10'}, 'name', 'Esseneca')

# 3. Cowpens and Guilford Courthouse on the regional map
if rows(book('Revolutionary War')['Labels'], playback_id='sc-orientation', text='Guilford Court House'):
    put('Labels', {'playback_id': 'sc-orientation', 'text': 'Guilford Court House'}, 'text', 'Guilford Courthouse')
ws = book('Revolutionary War')['Labels']; C = cols(ws)
if not rows(ws, playback_id='sc-orientation', text='Cowpens'):
    r = ws.max_row + 1
    for k, v in {'playback_id': 'sc-orientation', 'text': 'Cowpens', 'other_name': "Hannah's Cowpens", 'lat': 35.1345, 'lon': -81.8135,
                 'level': 0, 'kind': 'town', 'show': 'recon', 'recon': 'sc-1775'}.items():
        ws.cell(r, C[k], v)

# 4. the province lines
ws = book('Revolutionary War')['Recon layers']; C = cols(ws)
if not rows(ws, recon_id='sc-1775', layer_id='province-lines'):
    r = ws.max_row + 1
    for k, v in {'recon_id': 'sc-1775', 'layer_id': 'province-lines', 'order': 5, 'title': "The province lines where Mouzon's stop: South Carolina and Georgia, "
                 'North Carolina and South Carolina to the mountains, Virginia and North Carolina to the west', 'kind': 'boundary', 'source_id': 'S136',
                 'link': 'https://www.naturalearthdata.com/', 'link_label': 'Natural Earth (state lines)', 'method': 'interpolated', 'confidence': 'low',
                 'from': '1775-01-01', 'to': '1781-12-31',
                 'how_read': "Today's state lines (Natural Earth 1:10m), which follow the old surveys where they were run: the Savannah River (Georgia's charter of 1732, medium); "
                             'above its forks, west of the 1772 line and west of the Virginia line of 1749 the lines were not yet run in 1775 (low). '
                             'pipeline/recon/province_lines_2026_11_29.py (29 Nov 2026, Morgan: "The dotted line border should continue along the colonial borders of the time").',
                 'review_status': 'Needs review'}.items():
        ws.cell(r, C[k], v)

# 5. hand-offs
import json
HAND = {
    'cowpens': {'from': 'sc-orientation', 'center': [-81.8135, 35.1345], 'zoom': 7,
                'units': [{'track': 'SC-M8-US', 'label': "Morgan's detachment", 'echelon': 'detachment'},
                          {'track': 'SC-M8b-CR', 'label': "Tarleton's detachment", 'echelon': 'detachment'}]},
    'greene-carolina-campaign': {'from': 'cowpens', 'center': [-81.80, 35.127], 'zoom': 10.6,
                'units': [{'track': 'C-US-HQ', 'label': "Morgan's detachment", 'echelon': 'detachment'},
                          {'track': 'C-US-WASH', 'label': 'Washington'},
                          {'track': 'C-BR-HQ', 'label': 'Tarleton', 'echelon': 'detachment'}]},
    'guilford-courthouse': {'from': 'greene-carolina-campaign', 'center': [-79.8344, 36.1351], 'zoom': 7,
                'units': [{'track': 'GC-GR', 'label': "Greene's army", 'echelon': 'army'},
                          {'track': 'GC-CW', 'label': "Cornwallis's army", 'echelon': 'army'}]}}
ws = book('Revolutionary War')['Playback settings']; C = cols(ws)
WHY = 'Morgan, 29 Nov 2026: each map of the chapter starts where the one before ended, with its last symbols, which fade as this one\'s come on.'
for pb, H in HAND.items():
    want = {'handoff.from': H['from'], 'handoff.center': json.dumps(H['center']), 'handoff.zoom': H['zoom'], 'handoff.units': json.dumps(H['units']),
            'handoff.hold_seconds': 2.5, 'handoff.fade_seconds': 1.5, 'handoff.settle_seconds': 2}
    for k, v in want.items():
        rr = rows(ws, playback_id=pb, setting=k)
        r = rr[0] if rr else ws.max_row + 1
        ws.cell(r, C['playback_id'], pb); ws.cell(r, C['setting'], k); ws.cell(r, C['value'], v)
        if k == 'handoff.from': ws.cell(r, C['why'], WHY)
r = rows(ws, playback_id='greene-carolina-campaign', setting='bases.1.terrain')[0]
ws.cell(r, C['value'], ws.cell(r, C['value']).value.replace('"zoom": 8', '"zoom": 9'))

# 6. Guilford: the morning framed closer, and what came next
CAMP = ['G-US-ARMY', 'G-US-HQ', 'G-US-EATON', 'G-US-BUTLER', 'G-US-SING', 'G-US-LYNCH', 'G-US-KIRK', 'G-US-WASH', 'G-US-LAWS', 'G-US-STEV',
        'G-US-GREEN', 'G-US-HAWES', 'G-US-FIN', 'G-US-1MD', 'G-US-2MD']
AFTER = {'from': '1781-03-15T16:05', 'grow_seconds': 6, 'view': [-80.02, 35.5, -79.0, 36.36], 'routes': [
    {'label': "Greene's retreat", 'side': 'ARW-US', 'method': 'inferred', 'confidence': 'low', 'sources': ['S140'],
     'basis': "Greene to Huntington, iron works, 16 Mar 1781 (S140): the army retired in good order to the Reedy Fork, crossed the ford about three miles "
              "from the field and halted to collect the stragglers, then went on to the iron works ten miles from Guilford. The ford is placed three miles "
              "north up the Reedy Fork road, the road beyond it is not traced: a straight dashed line. The iron works as on the campaign map (GC-GR-11).",
     'path': [[-79.836127, 36.138878], [-79.829, 36.18], [-79.79, 36.235], [-79.7378, 36.3072]],
     'stops': [{'at': [-79.829, 36.18], 'text': 'Reedy Fork ford, evening 15 Mar'}, {'at': [-79.7378, 36.3072], 'text': 'Iron works, 16 Mar', 'far': True}]},
    {'label': "Cornwallis's march to Wilmington", 'side': 'ARW-CR', 'method': 'inferred', 'confidence': 'low', 'sources': ['S183', 'S184'],
     'basis': "Cornwallis to Germain, Wilmington, 18 Apr 1781 (S183): marched from Guilford the morning of the 18th, at Bell's Mill the next day with two "
              "days' rest, on by Cross Creek, near Wilmington on the 7th. Cross Creek on 1 Apr: the state's marker I-9 (S184). Ramsey's Mill on the Deep "
              "River is named by the state's encyclopedia but not dated here. Places from today's maps (Bell's Mill and Ramsey's Mill within about 5-8 km); "
              "the roads are not traced: straight dashed lines.",
     'path': [[-79.8344, 36.1351], [-79.81, 35.75], [-79.105, 35.611], [-78.8799, 35.05313], [-77.95028, 34.23565]],
     'stops': [{'at': [-79.8344, 36.1351], 'text': 'Leaves Guilford, 18 Mar'}, {'at': [-79.81, 35.75], 'text': "Bell's Mill, 19 Mar"},
               {'at': [-79.105, 35.611], 'text': "Ramsey's Mill, late Mar"}, {'at': [-78.8799, 35.05313], 'text': 'Cross Creek, 1 Apr', 'far': True},
               {'at': [-77.95028, 34.23565], 'text': 'Wilmington, 7 Apr', 'far': True}]}]}
for k, v in {'follow.wait': json.dumps([{'until': '1781-03-15T10:45', 'tracks': CAMP}]), 'after.from': AFTER['from'], 'after.grow_seconds': AFTER['grow_seconds'],
             'after.view': json.dumps(AFTER['view']), 'after.routes': json.dumps(AFTER['routes'])}.items():
    rr = rows(ws, playback_id='guilford-courthouse', setting=k); r = rr[0] if rr else ws.max_row + 1
    ws.cell(r, C['playback_id'], 'guilford-courthouse'); ws.cell(r, C['setting'], k); ws.cell(r, C['value'], v)
    if k in ('follow.wait', 'after.from'):
        ws.cell(r, C['why'], 'Morgan, 29 Nov 2026: ' + ('"At approximately 1000 ... The map should zoom in ... approximately 500 yards per inch"' if k == 'follow.wait'
                                                       else '"At the 1605 continue to show Greene\'s route of retreat ... And show Cornwallis retreating back towards Wilmington" (a dated arrow, his choice)'))
SN = book('Sources and notes')['Sources']; SC = cols(SN)
NEW = [{'source_id': 'S183', 'title': 'Cornwallis to Lord George Germain, Wilmington, 18 April 1781 (the march from Guilford)', 'author': 'Lt. Gen. Charles, Earl Cornwallis',
        'date': '1781-04-18', 'type': "Primary: commander's report", 'citation': 'The Colonial and State Records of North Carolina, vol. 17 (Documenting the American South, csr17-0314)',
        'url': 'https://docsouth.unc.edu/csr/index.php/document/csr17-0314', 'rights': 'Public domain', 'rights_status': 'public domain', 'may_host': 'yes', 'rights_checked': '2026-11-29',
        'notes': "Read 29 Nov 2026 online (an extract): marched from Guilford the morning of 18 Mar, Bell's Mill the next day, two days' rest; Cross Creek; arrived near Wilmington the 7th.",
        'used_for': 'GUIL (after the battle)', 'kind': 'letter', 'war': 'ARW', 'site': 'docsouth.unc.edu'},
       {'source_id': 'S184', 'title': 'North Carolina Highway Historical Marker I-9, "Cornwallis" (Fayetteville)', 'author': 'North Carolina Department of Natural and Cultural Resources',
        'date': '1938 (text online 2023)', 'type': 'State historical marker and its essay', 'citation': 'NC Highway Historical Marker Program, I-9',
        'url': 'https://www.dncr.nc.gov/blog/2023/12/29/cornwallis-i-9', 'rights': 'Facts only, not copied', 'rights_status': 'not confirmed', 'may_host': 'no', 'rights_checked': '2026-11-29',
        'notes': 'Read 29 Nov 2026: after Guilford Greene went to the Troublesome ironworks; Cornwallis stayed on the field two days, entered Cross Creek and halted there on 1 Apr, then followed the Cape Fear to Wilmington.',
        'used_for': 'GUIL (after the battle)', 'kind': 'marker', 'war': 'ARW', 'site': 'dncr.nc.gov'}]
for row in NEW:
    if rows(SN, source_id=row['source_id']): continue
    r = SN.max_row + 1
    for k, v in row.items(): SN.cell(r, SC[k], v)

if __name__ == '__main__':
    for n, wb in WB.items():
        wb.save(os.path.join(FOLDER, n + '.xlsx')); print(n, 'saved')
