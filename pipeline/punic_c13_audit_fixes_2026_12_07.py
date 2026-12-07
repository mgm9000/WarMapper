"""The Opus audit of C-13 (`pw2-africa`), its fixes applied (7 Dec 2026, at Morgan's word: "run the audit").
Safe to run any number of times: rows are found by id and cells set to the same values each time.

  python3 pipeline/punic_c13_audit_fixes_2026_12_07.py
  python3 tools/export_battles.py && python3 tools/build.py

Run this, not pipeline/punic_c13_africa_2026_12_06.py: once these fixes are in, that script stops without writing, so a re-run
cannot bring back the wording the audit corrected.

The audit (a reviewer that had not seen C-13's work; claude/punic-wars-map-review-c13-audit.md) read the rows against the Loeb Livy
(Moore, S227: Perseus phi0914.phi001.perseus-eng1, with its notes; C-13 had quoted the Everyman text, eng3, as the Loeb), the Latin,
the Penguin Livy (S202), Lazenby (S226) and Goldsworthy (S199). One error:
  - Livy 30.19.5 reads "vixdum superata Sardinia ex volnere moritur": Mago died when the fleet had only just passed Sardinia. C-13 read it
    as before Sardinia was cleared and drew the point off the west coast (40.0 N, 7.7 E). Now just past the south-west of Sardinia
    (38.75 N, 8.35 E), and every text says so. The fleet's line (RPW-T2h-MG-09) crosses from Vada Sabatia to Cap Corse instead of coasting
    past Genua, Roman again by 203 (Livy 30.1.10), and the Etruscan shore; the army's copy follows it.
The rest are citations and wording: sections (28.17.13, 28.46.8, 29.5.8, 30.19.5), pages (Penguin pp. 519-521, 546-547, 571-572;
Goldsworthy pp. 243-244), what Lazenby actually says (he reports Livy's version of Mago's death without adopting it; he thinks most of
Mago's men reached Africa), Livy's "set out by night, then long marches" for the retreat, and the
camera's visit to north Italy centred a little further south to hold the new point. No rating changes.
"""
import os, sys, openpyxl
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W = os.path.join(ROOT, 'data', 'WarMapper battle data', 'Punic Wars.xlsx')
PB = 'pw2-africa'
BY = 'C-13 audit (7 Dec 2026): reviewed by an Opus subagent; fixes applied by Claude (Opus 5.5).'
PAST = (38.75, 8.35)  # at sea just past the south-west of Sardinia
WP = 'waypoints (lat, lon; ...)'

POS = {
    'T2h-MA-01': dict(
        activity='Winters on the smaller Balearic island; takes picked young men from it to Italy (Livy 28.37.8-9, 28.46.7)',
        source_pages='S227 28.37.8-9, 28.46.7; S202 pp. 546-547, 563; S226 p. 155',
        callout="Mago's army: Ashore on Minorca for the winter; picked young men of the island will go with him to Italy (Livy 28.46.7)."),
    'T2h-MA-03': dict(
        activity='Savo, on the coast of the Alpine Ligurians: with the Ingauni against the Epanterii; Gauls flock to him (Livy 28.46.8-11)',
        coordinate_basis=('Names index PN-SAVO (Savona). Mago put in with his fleet on the coast of the Alpine Ligurians, kept his plunder at '
                          'Savo and made war with the Ingauni on the mountain Epanterii (Livy 28.46.8-11). Lazenby (p. 196) has Savona as his '
                          'base.'),
        source_wording='Livy 28.46.10 (Loeb): depositing his plunder at Savo.',
        source_pages='S227 28.46.8-11; S202 p. 563; S226 p. 196'),
    'T2h-MA-04': dict(
        coordinate_basis=('Livy 29.5.2: the ships from Carthage put in on the coast between the Ingauni (Albingaunum) and Genua, where Mago\'s '
                          'fleet happened to be; the Loeb\'s note reads it as Savo or Vada Sabatia. Drawn at Savo. Lazenby (p. 196) accepts the '
                          'force and that it reached Mago (Livy 29.5.2); Goldsworthy (p. 243) gives the same draft.'),
        source_pages='S227 29.4.6, 29.5.1-3, 29.5.8; S202 pp. 571-572; S226 p. 196; S199 p. 243',
        callout=("Mago's army: 6,000 foot, 800 horse and 7 elephants come from Carthage on 25 warships (Livy 29.4.6, 29.5.2); he hires Gauls "
                 "in secret (29.5.8).")),
    'T2h-MA-05': dict(
        activity=('Sets out by night and, by long marches as his wound allows, reaches the sea in the land of the Ingauni; envoys from Carthage '
                  'order him home (Livy 30.19.1-2)'),
        callout=("Mago's army: Off by night, then by long marches back to the sea in the land of the Ingauni; envoys from Carthage order him "
                 "home, as Hannibal is ordered (Livy 30.19.1-2).")),
    'T2h-MA-06': dict(
        activity='Aboard for Africa; Mago dies of his wound just after the fleet has passed Sardinia (Livy 30.19.5)',
        place_description='At sea just past Sardinia', lat=PAST[0], lon=PAST[1],
        coordinate_basis=('Livy 30.19.5: he embarked his troops and sailed, but had hardly passed Sardinia when he died (vixdum superata '
                          'Sardinia). No source gives the course: drawn at sea just past the south-west of Sardinia, with a wide circle.'),
        source_wording='Livy 30.19.5 (Loeb): he embarked his troops and sailed, but had hardly passed Sardinia when he died of his wound.',
        source_pages='S227 30.19.5; S202 p. 643; S226 p. 215; S199 pp. 243-244',
        callout="Mago's army: Aboard for Africa; Mago dies of his wound just after the fleet has passed Sardinia (Livy 30.19.5)."),
    'T2h-MG-07': dict(review_status='Moved to PW-T2h-MA and reworded in C-13 (6 Dec 2026); placed by Claude (Fable 5.2) in P-5, audited by Opus '
                                    'and decided by Morgan on 3 Dec 2026'),
    'T2h-MG-08': dict(
        activity='Off the coast of the Ingauni: the army embarks for Africa (Livy 30.19.1-5)',
        coordinate_basis=('Where Mago reached the sea and embarked (T2h-MA-05; Livy 30.19.1, 30.19.5; the Loeb\'s note: Vada Sabatia). Ten of his '
                          'warships were left at Savo in 205 (Livy 28.46.10); Livy does not say which ships took the army in 203.'),
        source_wording='Livy 30.19.5 (Loeb): he embarked his troops and sailed.',
        source_pages='S227 30.19.1-5; S202 pp. 642-643; S226 p. 215',
        callout="Mago's fleet: Takes the army aboard on the coast of the Ingauni (Livy 30.19.5)."),
    'T2h-MG-09': dict(
        activity=('Just past Sardinia: Mago dies; some ships, scattered at sea, are taken by the Roman fleet off Sardinia (Livy 30.19.5)'),
        place_description='At sea just past Sardinia', lat=PAST[0], lon=PAST[1],
        coordinate_basis=('Livy 30.19.5: Mago died when the fleet had hardly passed Sardinia, and a number of ships, scattered in the open sea, '
                          'were taken by the Roman fleet off Sardinia. No source gives the course: drawn just past the south-west of Sardinia, '
                          'with a wide circle.'),
        source_wording='Livy 30.19.5 (Loeb): a considerable number of the Carthaginian ships, being scattered in the open sea, were captured.',
        source_pages='S227 30.19.5; S202 p. 643; S226 p. 215',
        callout="Mago's fleet: Some ships, scattered at sea, are taken by the Roman fleet off Sardinia (Livy 30.19.5)."),
    'T2h-HG-09': dict(
        activity="Driven from Spain, comes into Syphax's harbour with seven warships just as Scipio does (Livy 28.17.13-18.12)",
        coordinate_basis=("Livy (28.17.13) names no town: the king's harbour, opposite New Carthage (28.17.5). Lazenby (p. 151; p. 294 n. 63, "
                          "after Walbank on Polybius 11.24a.4) and the Loeb's note on 28.17.12: probably Siga, modern Takembrit, west of Oran. "
                          "Drawn there. Livy says only that he was driven from Spain; he had fled to Gades after Ilipa (28.16.8-9)."),
        source_wording='Livy 28.17.13 (Penguin): Hasdrubal, driven from Spain, entered the harbour with seven triremes.',
        source_pages='S227 28.16.8-9, 28.17.12-18.12; S202 pp. 519-521; S226 p. 151, p. 294 n. 63',
        callout=("Hasdrubal son of Gisgo: Driven from Spain, he comes into Syphax's harbour with seven warships just as Scipio does, and "
                 "dines with him at the king's table (Livy 28.17.13-18.12).")),
    'T2h-HG-10': dict(
        callout=('Hasdrubal son of Gisgo: Home at Carthage; no source says when (an inference: in 204 he visits Syphax and sends to Carthage '
                 'for his daughter, Livy 29.23.4).')),
}
MG07_ADD = " The Loeb's note to 30.18.1 doubts that Mago got as far as Milan."

TRACKS = {
    'T2h-MA': dict(
        end_text=("Mago dies of his wound just after the fleet has passed Sardinia (Livy 30.19.5; Goldsworthy pp. 243-244). Lazenby (p. 215) "
                  "thinks most of his men reached Africa; Goldsworthy (p. 302) sees them in Hannibal's first line at Zama. Other writers tell "
                  "Mago's end otherwise (†)."),
        end_sources='S227; S202; S226; S199',
        origin_text=("Mago's men come ashore on Minorca for the winter; picked young men of the island will go with him to Italy (Livy "
                     "28.37.8-9, 28.46.7).")),
    'T2h-MG': dict(end_text=("Some of Mago's ships, scattered at sea, are taken by the Roman fleet off Sardinia (Livy 30.19.5); the rest carry "
                             "the army on to Africa (Lazenby p. 215).")),
}
HYP = dict(
    reading_a=('a) Of his wound, at sea just after the fleet had passed Sardinia, on the way home in 203: Livy 30.19.5 ("vixdum superata '
               'Sardinia"); Goldsworthy pp. 243-244; Lazenby p. 215 reports Livy\'s version ("Livy believed").'),
    adopted_reading='a) Proposed: his end at sea just past Sardinia, as the end of his army and fleet (T2h-MA, T2h-MG).',
    adopted_because=('D-08: Goldsworthy follows Livy; Lazenby reports Livy\'s version without contesting it; the prompt for C-13 asks for it '
                     'if the sources agree.'),
    history=('New in C-13 (Opus 5.5, 6 Dec 2026), from the reading for AF3. Audit, 7 Dec 2026: reading a) corrected to "just after the fleet '
             'had passed Sardinia" (the Latin); what Lazenby says made exact.'))

ROUTE_NOTES = {
    'RPW-T2h-MA-03': ("C-13 (6 Dec 2026): with the fleet along the coast to Savo (Livy 28.46.8: he put in with his fleet on the coast of the "
                      "Alpine Ligurians): the fleet's own line (RPW-T2h-MG-06), copied."),
    'RPW-T2h-MA-05': ("C-13 (6 Dec 2026): Mago sets out by night and by long marches reaches the sea in the land of the Ingauni (Livy 30.19.1). "
                      "No source gives the way: the roads of his march out (RPW-T2h-MG-07, Itiner-e for about 150 CE) taken back to Savo, then "
                      "5.6 km along the shore to Vada Sabatia, the Loeb's note's reading. The line passes Genua, which the Romans held again; "
                      "the real way may have kept inland."),
    'RPW-T2h-MG-09': ("C-13 (6 Dec 2026): from Liguria for Africa; Mago dies just after the fleet has passed Sardinia (Livy 30.19.5). No source "
                      "gives the course. Audit (7 Dec 2026): it now crosses from Vada Sabatia to Cap Corse instead of coasting past Genua, "
                      "Roman again by 203 (Livy 30.1.10), and the Etruscan shore, then follows the route method's line down the west of Corsica "
                      "and Sardinia, round the south-west cape (652 km, all at sea, at most 76 km from land)."),
    'RPW-T2h-HG-10': ("C-13 (6 Dec 2026): Hasdrubal son of Gisgo leaves Spain for Syphax's harbour with seven warships (Livy 28.17.13). No "
                      "source gives the course."),
}
MG09_BASIS = ("by hand on the route method's line: open water from Vada Sabatia to Cap Corse (about 190 km), then the method's coastal line down "
              "the west of Corsica and Sardinia and round the south-west cape; no source gives the course")
MG08_BASIS = "straight: the leg (6 km) is shorter than the places' own precision (15 km)"


def main():
    wb = openpyxl.load_workbook(W)

    def heads(ws): return {c.value: i + 1 for i, c in enumerate(ws[1]) if c.value}

    def find(ws, H, col, val): return next(r for r in range(2, ws.max_row + 1) if ws.cell(r, H[col]).value == val)

    def note(ws, H, r, col, add):
        n = str(ws.cell(r, H[col]).value or '')
        if add.strip() not in n: ws.cell(r, H[col]).value = (n + ' ' + add.strip()).strip()

    ws = wb['Positions']; H = heads(ws)
    for pid, vals in POS.items():
        r = find(ws, H, 'pos_id', pid)
        for k, v in vals.items(): ws.cell(r, H[k]).value = v
        note(ws, H, r, 'reviewer_notes', BY)
    r = find(ws, H, 'pos_id', 'T2h-MG-07'); note(ws, H, r, 'coordinate_basis', MG07_ADD)
    print('Positions: %d rows' % len(POS))

    ws = wb['Routes']; H = heads(ws)
    r = find(ws, H, 'route_id', 'RPW-T2h-MG-09')
    pts = [tuple(float(x) for x in p.split(',')) for p in str(ws.cell(r, H[WP]).value).split(';') if p.strip()]
    i = next(k for k, p in enumerate(pts) if abs(p[0] - 42.45994) < 1e-4 and abs(p[1] - 8.61877) < 1e-4)
    j = next(k for k, p in enumerate(pts) if abs(p[0] - 40.25857) < 1e-4 and abs(p[1] - 8.04749) < 1e-4)
    new = [(44.27060, 8.43570), (44.28640, 8.54260), (42.60, 8.55)] + pts[i:j + 1] + [(39.60, 8.15), (39.10, 8.15), PAST]
    if pts[0] == (44.2706, 8.4357) and len(pts) > 3 and abs(pts[2][1] - 8.55) < 1e-6:
        new = pts   # already redrawn
    line = '; '.join('%.5f, %.5f' % p for p in new)
    ws.cell(r, H[WP]).value = line; ws.cell(r, H['route_method']).value = 'open-sea'; ws.cell(r, H['route_basis']).value = MG09_BASIS
    r2 = find(ws, H, 'route_id', 'RPW-T2h-MA-06'); ws.cell(r2, H[WP]).value = line
    ws.cell(r2, H['route_method']).value = 'open-sea'; ws.cell(r2, H['route_basis']).value = MG09_BASIS
    for rid, n in ROUTE_NOTES.items(): ws.cell(find(ws, H, 'route_id', rid), H['notes']).value = n
    ws.cell(find(ws, H, 'route_id', 'RPW-T2h-MG-08'), H['route_basis']).value = MG08_BASIS
    print('Routes: RPW-T2h-MG-09 and MA-06 redrawn (%d points); notes of MA-03, MA-05, MG-09, HG-10; MG-08 basis' % len(new))

    ws = wb['Tracks']; H = heads(ws)
    for tid, vals in TRACKS.items():
        r = next(x for x in range(2, ws.max_row + 1) if ws.cell(x, H['playback_id']).value == PB and ws.cell(x, H['track_id']).value == tid)
        for k, v in vals.items(): ws.cell(r, H[k]).value = v
    ws = wb['Hypotheses']; H = heads(ws)
    r = find(ws, H, 'hypothesis_id', 'PWH-128')
    for k, v in HYP.items(): ws.cell(r, H[k]).value = v
    ws.cell(r, H['reviewed_on']).value = '2026-12-07'
    print('Tracks: T2h-MA, T2h-MG; Hypotheses: PWH-128')

    # the visit to north Italy: centred between the battle (45.45 N) and the new point just past Sardinia (38.75 N)
    ws = wb['Playback settings']; H = heads(ws)
    r = next(x for x in range(2, ws.max_row + 1) if ws.cell(x, H['playback_id']).value == PB
             and ws.cell(x, H['setting']).value == 'camera.keyframes.10.centre')
    ws.cell(r, H['value']).value = '42.10, 8.90'
    r = next(x for x in range(2, ws.max_row + 1) if ws.cell(x, H['playback_id']).value == PB
             and ws.cell(x, H['setting']).value == 'camera.keyframes.10.at')
    ws.cell(r, H['what it does']).value = ('AF3: a short visit to north Italy and Sardinia at 100 km: Mago beaten in the land of the Insubres '
                                           '(PWC-61), back to the coast, and dead at sea just past Sardinia (centre moved south by the audit, '
                                           '7 Dec 2026)')
    print('Playback settings: camera.keyframes.10 (centre 42.10, 8.90)')
    wb.save(W)


if __name__ == '__main__':
    main()
