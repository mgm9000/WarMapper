"""R-11 of Morgan's map review of 4 Dec 2026: `aegates` (section 1g), issues AE1, AE2, AE3. Safe to run any number of times: every row is found by
its id and written with the same values; nothing is added twice.

    python3 pipeline/punic_r11_aegates_2026_12_05.py

What R-11 found first:
  AE1  The page opened over the whole Mediterranean (a 200 km bar, 259 km from the fight), held that view about 8 s, then glided in, closing
       faster than it panned; both fleets were off the screen for about 17 s of the first 18 (`camera_check.py aegates`, baseline).
  AE2  Once in, the camera held a 2 km bar through phases 2 to 4 and a 5 km bar in phase 5. Every movement of the page (Hanno from the Holy Isle,
       Lutatius from Aegusa, the two lines on the fight, Lutatius's voyage to Lilybaeum, Hanno's fleet back to the Holy Isle) lies inside
       12.09 to 12.41 E and 37.81 to 38.08 N: 28 km by 31 km. At a 5 km bar a 1440 by 900 window shows about 59 km by 41 km, so one view holds
       them all.
  AE3  The dashed circle is not a clash marker (the page has none) and not a unit's precision ring. It is the edge of the "finds" layer of the
       reconstruction `aegates-241`: AEG-FINDS-EDGE, a circle of the published area (4 km2) set about 7 km north-west of Levanzo, good to about 3 km
       (S222, S223), with the shaded circle AEG-FINDS and the label "rams found on the sea floor". Morgan, 5 Dec 2026: "Remove the circle
       reference. When the ships arrive there on the map show a dagger for 3 seconds, and show the text explaining the divers in the text pane."

This script writes:
  Playback settings (aegates)  camera.keyframes.1.* (AE1, AE2: opens on the fleets, 5 km throughout); groups (below 0.004, as Ecnomus: a phone at 5 km gathered each fleet into one symbol); marks.1.* (the dagger, 3 s, as the Roman
             line reaches the find ground, 25 minutes into phase 3); about.3 (the circle is no longer "shaded on the map").
  Recon layers / Labels / Reconstructions (aegates-241) and data/recon/aegates-241.geojson: the `finds` layer, its two features (AEG-FINDS,
             AEG-FINDS-EDGE) and the label are taken out; the reconstruction's about text and credit no longer name them.
             (pipeline/recon/punic_ch1_seas_2026_11_30.py would draw them again if it were run: it is not part of the build.)
  Phases     PH-PW-AE3 and PH-PW-AE4: the basis now says, in plain words, what the divers found and why the fight is drawn there (the pane text).
  Hypotheses PWH-16: the adopted reading's wording ("a soft area" is gone) and a history line.
  Positions  PW-AE03, PW-AE12, PW-AE13: the place words and the basis no longer say a circle is drawn.
No position moved, no rating changed, no new id.

Then: python3 tools/export_battles.py; python3 tools/build.py; python3 tools/export_battles.py --check; python3 tools/consistency_check.py."""
import json
import os
import openpyxl

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W = os.path.join(ROOT, 'data', 'WarMapper battle data', 'Punic Wars.xlsx')
GEO = os.path.join(ROOT, 'data', 'recon', 'aegates-241.geojson')
NOTE = "R-11 (5 Dec 2026, Sonnet): Morgan's map review AE3: the circle is gone; a dagger marks the find ground."
PB = 'aegates'

DIVERS = ('† The fleets meet on the ground where the battle\'s wreckage lies on the sea floor. Since 2005 survey ships and divers (the Soprintendenza '
          'del Mare of Sicily and the RPM Nautical Foundation) have found and raised bronze rams, helmets and amphoras there, between Marettimo and '
          'Levanzo at 70 to 90 m: 23 rams by 2019, the main concentration over about 4 square kilometres, and one ram raised about 7 km north-west of '
          'Levanzo (S222, S223). No coordinates were read, so the spot is drawn good to about 3 km, and the finds may mark one part of the fight only.')
PHASES = {
    'PH-PW-AE3': 'Polybius 1.60.10-1.61.1. ' + DIVERS,
    'PH-PW-AE4': ('Polybius 1.61.2-6. Other writers give other figures (PWH-36). The fight is drawn where the rams lie on the sea floor, the ground '
                  'marked † as the fleets reached it (S222, S223; see phase 3).'),
}
HYP = {
    'adopted_reading': ('a) the seabed site, marked with a dagger (†) for three seconds as the fleets reach it; no circle is drawn (Morgan, 5 Dec 2026), '
                        'and the pane tells what the divers found'),
}
HYP_HISTORY = ('R-11 (5 Dec 2026, Sonnet): Morgan asked for the dashed circle at the find ground to go ("Remove the circle reference"), a dagger for '
               '3 seconds as the ships arrive there, and the divers\' text in the pane; the layer and its label are out of aegates-241.')
SETTINGS = [
    ('camera.keyframes.1.at', 'phase:1', 'The page opens here, on the fleets: no glide in from the Mediterranean (AE1)'),
    ('camera.keyframes.1.centre', '37.944, 12.249', 'The middle of everything the page moves: Hanno at the Holy Isle, Lutatius at Aegusa, the two lines on the '
                                                   'find ground, Lutatius to Lilybaeum, Hanno back to the Holy Isle (12.09 to 12.41 E, 37.81 to 38.08 N)'),
    ('camera.keyframes.1.scale_km', 5, 'The bar reads 5 km at 1440 by 900 for the whole page (AE2); that window shows about 59 km by 41 km, so every movement is in view'),
    ('camera.keyframes.1.ease_seconds', 3, None),
    ('marks.1.at', 'phase:3+25', 'The Roman line has formed on the find ground: 25 minutes into phase 3, when the move into its row is done (rules.blend 25)'),
    ('marks.1.centre', '38.055, 12.27', 'The middle of the find ground, about 7 km north-west of Levanzo (the centre of the circle that was drawn)'),
    ('marks.1.label', 'Where the rams were found', 'The name beside the dagger'),
    ('marks.1.seconds', 3, 'Seconds of play the dagger stays on (Morgan, 5 Dec 2026)'),
    ('about.3', "The fight is drawn on the ground where survey ships and divers have found bronze rams and helmets on the sea floor since 2005: between "
                "Marettimo and Levanzo at 70 to 90 m, with one ram published as raised about 7 km north-west of Levanzo. A dagger (†) marks that ground "
                "for a few seconds as the fleets reach it, and the pane tells what was found. Its exact spot is good to about 3 km: no coordinates were read.", None),
]
POS = {
    'PW-AE03': ('North-west of Phorbantia (modern Levanzo), on the find ground', True),
    'PW-AE12': (None, True),
    'PW-AE13': ('North-west of Phorbantia (modern Levanzo), on the find ground', True),
}
OLD_BASIS = 'the line is centred on a circle of that area drawn 7 km north-west of Levanzo, good to about 3 km'
NEW_BASIS = 'the line is centred on the middle of that area, set 7 km north-west of Levanzo and good to about 3 km (a dagger marks it on the map as the fleets reach it)'


def heads(ws):
    return {c.value: i + 1 for i, c in enumerate(ws[1]) if c.value}


def find(ws, H, cond):
    return next((r for r in range(2, ws.max_row + 1) if cond(lambda k: ws.cell(r, H[k]).value)), None)


def main():
    wb = openpyxl.load_workbook(W)

    ws = wb['Playback settings']; H = heads(ws)
    for key, val, what in SETTINGS:
        r = find(ws, H, lambda g: g('playback_id') == PB and g('setting') == key)
        if r is None:
            r = ws.max_row + 1; ws.cell(r, H['playback_id'], PB); ws.cell(r, H['setting'], key)
        ws.cell(r, H['value'], val)
        if what: ws.cell(r, H['what it does'], what)
    print('Playback settings (aegates): camera plan (one keyframe: 5 km from phase 1), marks.1 (the dagger), about.3, groups')
    # R-8's fix for Ecnomus, for the same reason: at a 5 km bar a phone shows the same ground in a narrower window, so the two fleets
    # (below 0.008) were gathered into one symbol each and check_punic_battles counted no side drawn. 0.004 keeps the ships apart.
    r = find(ws, H, lambda g: g('playback_id') == PB and g('setting') == 'groups'); assert r
    v = ws.cell(r, H['value']).value
    ws.cell(r, H['value'], v.replace('"below": 0.008', '"below": 0.004'))

    ws = wb['Phases']; H = heads(ws)
    for pid, basis in PHASES.items():
        r = find(ws, H, lambda g: g('phase_id') == pid); assert r, pid
        ws.cell(r, H['basis'], basis)
    print('Phases: PH-PW-AE3, PH-PW-AE4 (basis)')

    ws = wb['Hypotheses']; H = heads(ws)
    r = find(ws, H, lambda g: g('hypothesis_id') == 'PWH-16'); assert r
    for k, v in HYP.items(): ws.cell(r, H[k], v)
    hist = ws.cell(r, H['history']).value or ''
    if HYP_HISTORY not in hist: ws.cell(r, H['history'], (hist + ' ' if hist else '') + HYP_HISTORY)
    print('Hypotheses: PWH-16 (adopted reading wording, history)')

    ws = wb['Positions']; H = heads(ws)
    for pid, (place, _) in POS.items():
        r = find(ws, H, lambda g: g('pos_id') == pid); assert r, pid
        if place: ws.cell(r, H['place_description'], place)
        cb = ws.cell(r, H['coordinate_basis']).value or ''
        assert OLD_BASIS in cb or NEW_BASIS in cb, pid
        ws.cell(r, H['coordinate_basis'], cb.replace(OLD_BASIS, NEW_BASIS))
        rn = ws.cell(r, H['reviewer_notes']).value or ''
        if NOTE not in rn: ws.cell(r, H['reviewer_notes'], (rn + ' ' if rn else '') + NOTE)
    print('Positions: PW-AE03, PW-AE12, PW-AE13 (wording only)')

    ws = wb['Recon layers']; H = heads(ws)
    r = find(ws, H, lambda g: g('recon_id') == 'aegates-241' and g('layer_id') == 'finds')
    if r: ws.delete_rows(r)
    print('Recon layers: aegates-241 / finds %s' % ('removed' if r else 'already gone'))

    ws = wb['Labels']; H = heads(ws)
    r = find(ws, H, lambda g: g('playback_id') == PB and g('text') == 'rams found on the sea floor')
    if r: ws.delete_rows(r)
    print('Labels: "rams found on the sea floor" %s' % ('removed' if r else 'already gone'))

    ws = wb['Reconstructions']; H = heads(ws)
    r = find(ws, H, lambda g: g('playback_id') == PB and g('recon_id') == 'aegates-241'); assert r
    a = ws.cell(r, H['about']).value or ''
    ws.cell(r, H['about'], a.replace(' The shaded ground north-west of Levanzo is where the survey found the rams.', ''))
    c = ws.cell(r, H['credit']).value or ''
    ws.cell(r, H['credit'], c.replace('; the find ground after Tusa, Campbell and others (2021)', ''))
    print('Reconstructions: aegates-241 about and credit')
    wb.save(W)

    g = json.load(open(GEO, encoding='utf-8')); n = len(g['features'])
    g['features'] = [f for f in g['features'] if (f.get('properties') or {}).get('layer') != 'finds']
    json.dump(g, open(GEO, 'w', encoding='utf-8'), separators=(',', ':'), ensure_ascii=False)
    print('aegates-241.geojson: %d features, %d taken out' % (len(g['features']), n - len(g['features'])))


if __name__ == '__main__':
    main()
