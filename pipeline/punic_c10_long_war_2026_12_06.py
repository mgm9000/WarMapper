"""C-10 of the Chapter 2 map review (claude/punic-wars-map-review-ch2-prompts.md): `pw2-the-long-war` (2e), LW1, the camera plan.
Safe to run any number of times: rows are found by id; new rows are added once; cells are set to the same values each time.

  python3 pipeline/punic_c10_long_war_2026_12_06.py
  python3 tools/export_battles.py && python3 tools/build.py

LW1 (the prompt): "Open over Italy (about 100 km, Capua to Tarentum in view) for the first year, then widen to the whole theatre (200 km: Spain,
Italy, Sicily) when the action is in more than one place, and come back in when it is only in Italy. Tie each keyframe to an event (the first
Spanish or Sicilian row of a year)."

Before this page had no plan: it opened and stayed at the whole theatre (200 km), where the Scipios, Hasdrubal and Mago and Hasdrubal stood under
the Key for 6 to 21 seconds each (camera_check, 6 Dec 2026).

Read first (6 Dec 2026): every row of the 17 tracks, by year and by place (battle.json, from the workbook): where each force stands and when.
The rows by theatre, with the year the clock names (216 BCE is -0215 in the workbook, as everywhere):
  216 BCE (3 Aug to 31 Dec): Italy; Spain has two rows, both only where an army stands (T2e-SC-01 on 1 Sep, T2e-HB-01 on 1 Oct), no move, no clash.
  215 BCE: Italy; Spain from 1 Apr (Ibera, PWC-37: T2e-SC-02, T2e-HB-02), 1 Jul, 1 Oct; Carthage to Locri (Bomilcar, 5 Jul).
  214 BCE: Italy to 25 Aug; then Sicily (Marcellus, T2e-MA-08 "To Sicily", 25 Aug; T2e-MA-09 "Over the strait", 1 Sep; Leontini, 20 Sep; Syracuse, 5 Oct). No Spanish row.
  213 BCE: Sicily from 1 Apr (Syracuse assaulted, PWC-40; Himilco from Carthage, 1 May) to 1 Nov; Italy three rows (1 May, 1 Jun, 1 Jun). No Spanish row.
  212 BCE: Italy only to 31 Aug (Tarentum, the Hirpini, Capua); then Spain on 1 Sep (Saguntum retaken, PWP-57) and Sicily (Syracuse falls, 1 Oct).
  211 BCE: Italy only to 30 Apr (the lines at Capua); Spain from 1 May to 20 Jun (the two Scipios killed, PWC-44, PWC-45); Italy only from 1 Jul
  (Hannibal turns south to Rhegium, PWE-83).
The keyframes follow that, one to a change of theatre:
  - the opening is Italy at 100 km, "Capua to Tarentum" centred (the prompt);
  - Spain's two rows of 216 BCE are where two armies stand (no move, no clash), so the camera stays over Italy for the first year, as the prompt asks, and
    the two symbols stand at the screen's edge with their names (the page's own rule for a force beyond the screen) until the first Spanish row with
    an event: Ibera (PWC-37), the first widening;
  - the camera comes back in at the start of each year with no Spanish or Sicilian row to come before the next one (214 BCE, 212 BCE, 211 BCE) and, in 211 BCE,
    at the row that ends Spain's part (Hannibal turns south to Rhegium, PWE-83);
  - the widenings go on the first Spanish or Sicilian row of the year: Ibera (PWC-37, 1 Apr 215 BCE); Marcellus "To Sicily" (T2e-MA-08, 25 Aug 214 BCE), the
    row that starts the crossing, a week before "Over the strait" (T2e-MA-09, 1 Sep), so the camera is over the strait when he lands; Saguntum retaken
    (PWP-57, 1 Sep 212 BCE); the first Spanish rows of 211 BCE (T2e-HB-04, T2e-MG-01, T2e-PS-01, T2e-SC-05, all 1 May).
The 200 km keyframes ask for the middle of the theatre (40, 6): at 200 km the view is taller than the map's ground (13.5 degrees, TR-33), so the camera
cannot move and stands at 40.07 N, 6.0 E whatever centre is asked (measured 6 Dec 2026 with 39.6, 38.8 and 40.0). Known limit: in the 211 BCE Spanish
stretch Hasdrubal and Mago stand at the Key's top edge (the Key is at 10 to 163 px across, 489 to 607 down, at 1440 by 900) and are under it for 26 of
about 463 seconds (Publius for 1 more); the Scipios stand clear. Moving them needs a different view (a 100 km visit to Spain, as C-8 made) or a change to the Key.
`camera.fit` off (each keyframe shows its own ground): with it on, the stretch's own forces in Spain widen the Italian view by a step.
Nothing else changes; no row is edited, no rating raised.
"""
import os, openpyxl
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W = os.path.join(ROOT, 'data', 'WarMapper battle data', 'Punic Wars.xlsx')
PB = 'pw2-the-long-war'
WHY = "Morgan's map review of Chapter 2 (LW1); C-10 (6 Dec 2026)"
ITALY = 'PN-CAPUA; PN-TARENTUM'
THEATRE = '40.00, 6.00'

KF = [  # at, centre, scale_km, ease_seconds, what
    ('leg:1', ITALY, 100, 3,
     'The opening at 100 km: Italy from Capua to Tarentum, Hannibal after Cannae (3 Aug 216 BCE). The first year stays over Italy: the two armies that stand '
     'in Spain from September (T2e-SC-01, T2e-HB-01) have no move or clash yet'),
    ('event:PWC-37', THEATRE, 200, 4,
     'The first widening, to the whole theatre at 200 km (Spain, Italy, Sicily and Carthage): Ibera by the Ebro (1 Apr 215 BCE), the first Spanish row with an event; '
     'action in Spain and in Italy at once'),
    ('leg:3', ITALY, 100, 4,
     'Back in to Italy at 100 km at the start of 214 BCE: the year has no Spanish row and no Sicilian one until Marcellus crosses in August'),
    ('-0213-08-25', THEATRE, 200, 4,
     'Widening for Sicily at the first Sicilian crossing of the year: Marcellus "To Sicily" (T2e-MA-08, 25 Aug 214 BCE), a week before "Over the strait" '
     '(T2e-MA-09); Sicily, Italy and Africa in view to the fall of Syracuse and Himilco\'s landing, to the end of 213 BCE'),
    ('leg:5', ITALY, 100, 4,
     'Back in to Italy at 100 km at the start of 212 BCE: eight months with every row in Italy (Tarentum betrayed, Beneventum, Herdonea, Lucania)'),
    ('event:PWP-57', THEATRE, 200, 4,
     'Widening again at the first Spanish row of 212 BCE: Saguntum retaken (PWP-57, 1 Sep); Syracuse falls a month later (PWP-42)'),
    ('leg:6', ITALY, 100, 4,
     'Back in to Italy at 100 km at the start of 211 BCE: Capua\'s siege lines and Hannibal\'s attack on them (15 Apr)'),
    ('-0210-05-01', THEATRE, 200, 4,
     'Widening for Spain at the first Spanish rows of 211 BCE (1 May: T2e-HB-04, T2e-MG-01, T2e-PS-01, T2e-SC-05), as Hannibal marches on Rome: the two Scipios are killed (PWC-44, PWC-45)'),
    ('event:PWE-83', 'PN-CAPUA; PN-RHEGIUM', 100, 4,
     'Back in to Italy at 100 km when Hannibal turns south to Rhegium (PWE-83, 1 Jul 211 BCE): no Spanish or Sicilian row to the end (Capua surrenders, PWP-43)'),
]


def main():
    wb = openpyxl.load_workbook(W)

    def heads(ws): return {c.value: i + 1 for i, c in enumerate(ws[1]) if c.value}

    def find(ws, H, cond): return next((r for r in range(2, ws.max_row + 1) if cond(lambda k: ws.cell(r, H[k]).value)), None)
    ws = wb['Playback settings']; H = heads(ws)

    def put(key, val, what=None, why=None):
        r = find(ws, H, lambda g: g('playback_id') == PB and g('setting') == key)
        if r is None:
            r = max(x for x in range(2, ws.max_row + 1) if ws.cell(x, H['playback_id']).value == PB) + 1; ws.insert_rows(r)
            ws.cell(r, H['playback_id'], PB); ws.cell(r, H['setting'], key)
        ws.cell(r, H['value'], val)
        if what: ws.cell(r, H['what it does'], what)
        if why: ws.cell(r, H['why'], why)
    for r in reversed(range(2, ws.max_row + 1)):   # a keyframe numbered past the plan (an earlier draft of it) goes
        k = str(ws.cell(r, H['setting']).value or '')
        if ws.cell(r, H['playback_id']).value == PB and k.startswith('camera.keyframes.') and int(k.split('.')[2]) > len(KF): ws.delete_rows(r)
    for i, (at, c, km, ease, what) in enumerate(KF, 1):
        put('camera.keyframes.%d.at' % i, at, what, WHY)
        put('camera.keyframes.%d.centre' % i, c)
        put('camera.keyframes.%d.scale_km' % i, km)
        put('camera.keyframes.%d.ease_seconds' % i, ease)
    put('camera.fit', False, 'Off: each keyframe shows its own ground, not widened to take in Spain while the camera is over Italy',
        'C-10 (6 Dec 2026): Morgan\'s LW1, Italy at 100 km and the whole theatre at 200 km')
    print('Playback settings: %d keyframes and camera.fit for %s' % (len(KF), PB))
    wb.save(W)


if __name__ == '__main__':
    main()
