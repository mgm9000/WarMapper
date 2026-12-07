"""The Opus audit of C-11 (`pw2-spain-and-italy`, 6 Dec 2026), run at Morgan's word, and its fixes. Safe to run any number of times.

  (after pipeline/punic_c11_spain_and_italy_2026_12_06.py, which then does nothing once this has run)
  python3 pipeline/punic_c11_audit_fixes_2026_12_06.py
  ITINERE=<itinere_roads.geojson> python3 pipeline/route_infer.py --routes RPW-T2f-HB-11,RPW-T2f-HB-08 --write
  python3 pipeline/punic_c11_audit_fixes_2026_12_06.py        # again: puts the stamp on the two notes route_infer.py wrote
  python3 tools/export_battles.py && python3 tools/build.py

The audit (claude/punic-wars-map-review-c11-audit.md) found:
  1. The Mont Cenis legs did not go over the Mont Cenis. Itiner-e's "Segusio-Bramans" segment, which the road method took, crosses the
     ridge by the Ambin at about 2,300 m, reaches the col from the south, and the leg to Placentia went back down it and over ground of
     about 3,260 m near the Clapier to Susa. Both legs are now the method's own relief path (computed by route_infer.relief_path, kept
     here as constants): up the Arc to Lanslebourg and over the col (2,085 m, the highest point), then down by Novalesa to Segusio, and
     from Segusio the roads to Placentia as before. A later run of route_infer.py on these two rows would take the road again: don't.
  2. Two source_ids cells short of what their source_pages cite (T2f-HB-03, T2f-HB-10).
  3. Wording and citation: an unmarked cut in a Livy quotation (T2f-HB-09); Lazenby's Arc valley is a suggestion, on a condition;
     the Penguin note at Livy 27.39 (p. 481) favours another, easier route; Scipio's force to the Pyrenees is Livy 27.20.1-2; Nero's coast
     road is inferred, not Livy's; PWH-127's argument against is the session's own; route notes stamped with route_infer.py's old date.
Morgan (6 Dec 2026, after the audit): add one inferred step inland at Ausa (Vic), so the march to the eastern pass keeps clear of
Scipio's coast (it passed 21 km from Tarraco, 16 km from Emporiae, 13 km from Barcino).
No rating raised. New ids: position T2f-HB-11, route RPW-T2f-HB-11.
"""
import os, openpyxl
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W = os.path.join(ROOT, 'data', 'WarMapper battle data', 'Punic Wars.xlsx')
PB = 'pw2-spain-and-italy'
WP = 'waypoints (lat, lon; ...)'
BY = "C-11's audit (6 Dec 2026, Opus subagent; fixes and Morgan's Ausa step applied by Claude, Opus 5.5)."
TS = "The playback's ordering inside the year, season or month the sources give; never printed as a day."
AUSA = (41.9302, 2.2543)   # Pleiades 246212, Auso

NEW_POS = {
    'T2f-HB-11': dict(start_earliest='-0207-08-25', start_latest='-0207-08-25', end_earliest='-0207-08-25', end_latest='-0207-08-25',
        unit_id='PW-T2f-HB',
        activity='North-east by the inland way to the Pyrenees, clear of Scipio\'s coast (no source gives the road)',
        place_description='Ausa (modern Vic), inland of the Roman coast',
        lat=AUSA[0], lon=AUSA[1], coord_source='estimate', coord_precision_m=30000,
        coordinate_basis=("No source gives his road to the pass. Scipio sent a force to the Pyrenees (Polybius 10.40.11; Livy 27.20.1-2, Penguin "
                          "p. 455), and Tarraco, his base, and Emporiae were Roman (Livy 26.19.11-20.1, Penguin pp. 380-381). Drawn by Ausa (Vic), "
                          "on the inland way to the coast pass, at Morgan's word (6 Dec 2026, after C-11's audit), so the line keeps about 50 km "
                          "from Tarraco and 30 km from Emporiae; Pleiades 246212 (S186), with a 30 km circle."),
        coordinate_confidence='low', source_ids='S196; S227; S202; S226; S186',
        source_wording='Polybius 10.40.11: dispatched a force to the pass over the Pyrenees to observe the movements of Hasdrubal.',
        position_method='inferred', overall_confidence='low',
        source_pages='S196 10.40.11; S227 26.19.11-20.1, 27.20.1-2; S202 pp. 380-381, 455; S226 p. 143',
        callout="Hasdrubal: North-east by the inland way to the Pyrenees, clear of Scipio's coast (the road is inferred).",
        notes='Tied to PWC-51 (he gets away north after Baecula). The end of the Pyrenees: PWH-127.'),
}
TRACK_ROWS = ('T2f-HB-01; T2f-HB-02; T2f-HB-07; T2f-HB-11; T2f-HB-08; T2f-HB-03; T2f-HB-09; T2f-HB-10; T2f-HB-04; T2f-HB-05; '
              'T2f-HB-06')

# cell edits: (sheet, key column, id, column) -> value, or (old, new) for a replacement inside the cell
SET = {
    ('Positions', 'pos_id', 'T2f-HB-03', 'source_ids'): 'S227; S202; S226; S199',
    ('Positions', 'pos_id', 'T2f-HB-10', 'source_ids'): 'S226; S227; S202; S203; S196; S228',
    ('Positions', 'pos_id', 'T2f-NP-04', 'callout'):
        "Nero's column: The Praetutii; on north toward Picenum (Livy 27.43.12); the coast road is inferred.",
}
REPLACE = {
    ('Positions', 'pos_id', 'T2f-HB-09', 'source_wording'):
        ("the formerly trackless mountain country had been, in most places,", "the formerly trackless mountain country … had been, in most places,"),
    ('Positions', 'pos_id', 'T2f-HB-09', 'coordinate_basis'):
        ("Lazenby (p. 182) has the two brothers share the route up the valley of the Arc, Hannibal turning off to the Clapier and Hasdrubal going on to the easier Mont Cenis.",
         "Lazenby (p. 182) suggests that, if Hannibal took the Clapier, the two brothers shared the route up the valley of the Arc and Hasdrubal went on to the easier Mont Cenis."),
    ('Positions', 'pos_id', 'T2f-HB-08', 'coordinate_basis'): ("Livy (27.20.1, Penguin p. 455)", "Livy (27.20.1-2, Penguin p. 455)"),
    ('Positions', 'pos_id', 'T2f-HB-08', 'source_pages'): ("S227 27.20.1;", "S227 27.20.1-2;"),
    ('Events', 'event_id', 'PWE-86', 'notes'): ("Livy 27.19.1, 27.20.1, ", "Livy 27.19.1, 27.20.1-2, "),
    ('Hypotheses', 'hypothesis_id', 'PWH-58', 'reading_b'):
        ("took the easier pass at its head.", "took the easier pass at its head. The Penguin note to Livy 27.39 (p. 481) also favours a different, easier route."),
    ('Hypotheses', 'hypothesis_id', 'PWH-127', 'reading_c'): ("Livy 27.19.1 and 27.20.1", "Livy 27.19.1 and 27.20.1-2"),
    ('Hypotheses', 'hypothesis_id', 'PWH-127', 'evidence_against'):
        ("Polybius's and Livy's single watched pass", "C-11's own inference, not a source's: Polybius's and Livy's single watched pass"),
    ('Hypotheses', 'hypothesis_id', 'PWH-127', 'adopted_reading'):
        ("a) The eastern coast pass (T2f-HB-08)", "a) The eastern coast pass (T2f-HB-08), reached by the inland way by Ausa (T2f-HB-11, Morgan after the audit)"),
    ('Hypotheses', 'hypothesis_id', 'PWH-127', 'rows'): ("T2f-HB-07; T2f-HB-08; RPW-T2f-HB-08", "T2f-HB-07; T2f-HB-11; T2f-HB-08; RPW-T2f-HB-11; RPW-T2f-HB-08"),
}

# the Mont Cenis legs: route_infer.relief_path, 6 Dec 2026 (lat, lon)
HB10 = [(45.276, 6.345), (45.26764, 6.36452), (45.26667, 6.3755), (45.26087, 6.38374), (45.26087, 6.38924), (45.25507, 6.40022),
        (45.25507, 6.40846), (45.24734, 6.42082), (45.24734, 6.42494), (45.23573, 6.44417), (45.22219, 6.45103), (45.21736, 6.47301),
        (45.21155, 6.47987), (45.21058, 6.51146), (45.20671, 6.52519), (45.20768, 6.56914), (45.20188, 6.59386), (45.20284, 6.61446),
        (45.19704, 6.6227), (45.19026, 6.64192), (45.1922, 6.6584), (45.20188, 6.67213), (45.20962, 6.69273), (45.20962, 6.70372),
        (45.21349, 6.71059), (45.21349, 6.72707), (45.21639, 6.73531), (45.22606, 6.74355), (45.22703, 6.75316), (45.23187, 6.76277),
        (45.2512, 6.78886), (45.26184, 6.80809), (45.26764, 6.81496), (45.27247, 6.81496), (45.28407, 6.83281), (45.286, 6.8438),
        (45.28503, 6.88362), (45.27537, 6.89735), (45.26667, 6.89735), (45.2603, 6.9008)]
MC_SUSA = [(45.2603, 6.9008), (45.2558, 6.90456), (45.25338, 6.90456), (45.24951, 6.91006), (45.24951, 6.91212), (45.22534, 6.94714),
           (45.2234, 6.94714), (45.21615, 6.95675), (45.21228, 6.95675), (45.20599, 6.96362), (45.20502, 6.96705), (45.20357, 7.00207),
           (45.20115, 7.00619), (45.19776, 7.00619), (45.19147, 7.01443), (45.16921, 7.01237), (45.16534, 7.01374), (45.1634, 7.01649),
           (45.15662, 7.01717), (45.14742, 7.03022), (45.14742, 7.03297), (45.13919, 7.04258), (45.13835, 7.04836)]
SUSA = (45.138348, 7.048364)
STAMP_OLD = 'R-4 (4 Dec 2026, SR-56 proposed)'
STAMP_NEW = 'R-4 (the method of 4 Dec 2026, run by C-11 on 6 Dec 2026; SR-56 proposed)'
STAMP_AUDIT = "R-4 (the method of 4 Dec 2026, run by C-11's audit on 6 Dec 2026; SR-56 proposed)"
C11_ROUTES = ('RPW-T2f-HB-02', 'RPW-T2f-HB-07', 'RPW-T2f-HB-11', 'RPW-T2f-HB-08', 'RPW-T2f-HB-03', 'RPW-T2f-HB-09', 'RPW-T2f-NP-03',
              'RPW-T2f-NP-04', 'RPW-T2f-NP-05')
ROUTE_NOTE = ("C-11 (6 Dec 2026; SI1, Morgan's answers): Hasdrubal's march from Baecula to Italy is drawn (it was stored and not drawn under "
              "PWH-58). The line is the route method's (SR-56); no source gives the road.")
HB02_NOTE = "C-11 (6 Dec 2026): drawn again by the route method (it was a straight line); no source gives the road."
B10 = ("lowest-cost path over today's relief (walking time by slope, rivers as friction, the sea and the drawn lakes barriers; 0.11 km cells): "
       "up the Arc to Lanslebourg and over the Col du Mont-Cenis, its highest point (2,085 m). The road method's line (Itiner-e's Segusio-Bramans "
       "segment) was set aside by C-11's audit: it crosses the ridge by the Ambin at about 2,300 m and reaches the col from the south, not by "
       "the Mont Cenis")
B04 = ("lowest-cost path over today's relief from the Col du Mont-Cenis down by Novalesa to Segusio (0.05 km cells; 20 km), then along the "
       "roads Itiner-e draws for about 150 CE (S198): Augusta Taurinorum-Segusio (main, Luccarini 2002); Augusta Taurinorum-Hasta (main, "
       "Luccarini 2002); Hasta-Dertona (main, Luccarini 2002); Dertona-Placentia (main, Luccarini 2002). The road method's line from the col "
       "(back down the Segusio-Bramans segment and over ground of about 3,260 m by the Clapier) was set aside by C-11's audit. No road of these "
       "years is dated: the likely line, not a source's")


def main():
    wb = openpyxl.load_workbook(W)

    def heads(ws): return {c.value: i + 1 for i, c in enumerate(ws[1]) if c.value}

    def find(ws, H, cond): return next((r for r in range(2, ws.max_row + 1) if cond(lambda k: ws.cell(r, H[k]).value)), None)

    def note(ws, H, r, col, add):
        n = str(ws.cell(r, H[col]).value or '')
        if add not in n: ws.cell(r, H[col]).value = (n + ' ' + add).strip()

    # the Ausa step
    ws = wb['Positions']; H = heads(ws)
    tmpl = find(ws, H, lambda g: g('pos_id') == 'T2f-HB-07'); assert tmpl
    for pid, vals in NEW_POS.items():
        r = find(ws, H, lambda g: g('pos_id') == pid) or ws.max_row + 1
        for k in ('campaign_id', 'geometry'): ws.cell(r, H[k]).value = ws.cell(tmpl, H[k]).value
        ws.cell(r, H['pos_id']).value = pid; ws.cell(r, H['time_basis']).value = TS
        ws.cell(r, H['unit_name']).value = '=INDEX(Units!$B:$B,MATCH(D%d,Units!$A:$A,0))' % r
        ws.cell(r, H['side']).value = '=INDEX(Units!$D:$D,MATCH(D%d,Units!$A:$A,0))' % r
        ws.cell(r, H['map_link']).value = ('=IF(O%d="","",HYPERLINK("https://www.openstreetmap.org/?mlat="&O%d&"&mlon="&P%d&"#map=9/"&O%d&"/"&P%d,"Open map"))'
                                          % ((r,) * 5))
        for k, v in vals.items(): ws.cell(r, H[k]).value = v
        ws.cell(r, H['review_status']).value = "Proposed by Opus (C-11's audit), 6 Dec 2026; the step inland is Morgan's choice"
        ws.cell(r, H['reviewer_notes']).value = BY
    P = {ws.cell(r, H['pos_id']).value: (ws.cell(r, H['lat']).value, ws.cell(r, H['lon']).value) for r in range(2, ws.max_row + 1)}

    ws = wb['Tracks']; H = heads(ws)
    r = find(ws, H, lambda g: g('playback_id') == PB and g('track_id') == 'T2f-HB'); assert r
    ws.cell(r, H['rows']).value = TRACK_ROWS

    # Routes: the new leg to Ausa, the leg from Ausa to the pass, the two Mont Cenis legs, the notes
    ws = wb['Routes']; H = heads(ws)
    src = find(ws, H, lambda g: g('route_id') == 'RPW-T2f-HB-08'); assert src
    r = find(ws, H, lambda g: g('route_id') == 'RPW-T2f-HB-11')
    if r is None:
        r = ws.max_row + 1
        for c in range(1, ws.max_column + 1): ws.cell(r, c).value = ws.cell(src, c).value
        ws.cell(r, H['route_id']).value = 'RPW-T2f-HB-11'
    for rid, a, b in (('RPW-T2f-HB-11', 'T2f-HB-07', 'T2f-HB-11'), ('RPW-T2f-HB-08', 'T2f-HB-11', 'T2f-HB-08')):
        r = find(ws, H, lambda g: g('route_id') == rid); assert r
        ws.cell(r, H['from_pos_id']).value = a; ws.cell(r, H['to_pos_id']).value = b
        cur = [p for p in str(ws.cell(r, H[WP]).value or '').split(';') if p.strip()]
        f = [float(x) for x in cur[0].split(',')]; l = [float(x) for x in cur[-1].split(',')]
        if max(abs(f[0] - P[a][0]), abs(f[1] - P[a][1]), abs(l[0] - P[b][0]), abs(l[1] - P[b][1])) > 1e-4:
            ws.cell(r, H[WP]).value = '%.5f, %.5f; %.5f, %.5f' % (P[a][0], P[a][1], P[b][0], P[b][1])
            ws.cell(r, H['route_method']).value = None; ws.cell(r, H['route_basis']).value = None
            ws.cell(r, H['notes']).value = ROUTE_NOTE
    r = find(ws, H, lambda g: g('route_id') == 'RPW-T2f-HB-10'); assert r
    ws.cell(r, H[WP]).value = '; '.join('%.5f, %.5f' % p for p in HB10)
    ws.cell(r, H['route_method']).value = 'relief'; ws.cell(r, H['route_basis']).value = B10
    ws.cell(r, H['notes']).value = '%s %s: relief (%s).' % (ROUTE_NOTE, STAMP_AUDIT, B10)
    r = find(ws, H, lambda g: g('route_id') == 'RPW-T2f-HB-04'); assert r
    cur = [tuple(float(x) for x in p.split(',')) for p in str(ws.cell(r, H[WP]).value).split(';') if p.strip()]
    if cur[1] != MC_SUSA[1]:   # not yet fixed: keep the roads from Segusio on
        i = min(range(len(cur)), key=lambda k: (cur[k][0] - SUSA[0]) ** 2 + ((cur[k][1] - SUSA[1]) * 0.7) ** 2)
        line = MC_SUSA + cur[i + 1:]
        ws.cell(r, H[WP]).value = '; '.join('%.5f, %.5f' % p for p in line)
    ws.cell(r, H['route_method']).value = 'road'; ws.cell(r, H['route_basis']).value = B04
    ws.cell(r, H['notes']).value = '%s %s: road (%s).' % (ROUTE_NOTE, STAMP_AUDIT, B04)
    for rid in C11_ROUTES:
        r = find(ws, H, lambda g: g('route_id') == rid); assert r, rid
        n = str(ws.cell(r, H['notes']).value or '')
        if STAMP_OLD in n: ws.cell(r, H['notes']).value = n.replace(STAMP_OLD, STAMP_NEW)
    r = find(ws, H, lambda g: g('route_id') == 'RPW-T2f-HB-02'); n = str(ws.cell(r, H['notes']).value or '')
    if HB02_NOTE not in n:   # before the R-4 line, so a later run of the method keeps it
        k = n.find('R-4 (')
        ws.cell(r, H['notes']).value = (n[:k] + HB02_NOTE + ' ' + n[k:]) if k >= 0 else (n + ' ' + HB02_NOTE)

    # cells
    for (sheet, key, rid, col), v in SET.items():
        ws = wb[sheet]; H = heads(ws); r = find(ws, H, lambda g: g(key) == rid); assert r, rid
        ws.cell(r, H[col]).value = v
    for (sheet, key, rid, col), (old, new) in REPLACE.items():
        ws = wb[sheet]; H = heads(ws); r = find(ws, H, lambda g: g(key) == rid); assert r, rid
        n = str(ws.cell(r, H[col]).value or '')
        if new not in n:
            assert old in n, (rid, col, old)
            ws.cell(r, H[col]).value = n.replace(old, new)
    ws = wb['Positions']; H = heads(ws)
    for pid in ('T2f-HB-03', 'T2f-HB-08', 'T2f-HB-09', 'T2f-HB-10', 'T2f-NP-04'):
        r = find(ws, H, lambda g: g('pos_id') == pid); note(ws, H, r, 'reviewer_notes', BY)
    print('C-11 audit fixes: T2f-HB-11 and RPW-T2f-HB-11 (new); RPW-T2f-HB-08, -10, -04; %d cells set, %d replaced' % (len(SET), len(REPLACE)))
    wb.save(W)


if __name__ == '__main__':
    main()
