"""3 Dec 2026: Morgan's decisions on P-5's open readings (register D-45 to D-49), as far as they touch the workbook. Safe to run twice:
every change finds its row by id and is skipped when it is already made.

  python3 pipeline/punic_p5_decisions_2026_12_03.py
  python3 tools/export_battles.py && python3 tools/build.py
  python3 -I pipeline/punic_p5_rows_2026_12_03.py        # the proposed rows read the names index, so they are written again

Morgan's words, 3 Dec 2026:
  "D-45: Use Lazenby"                          Gerunium: nothing in the workbook yet (PWH-54 is a proposed row)
  "D-46: Use Lazenby"                          the road to Rome in 211: nothing in the workbook yet (PWH-55 is a proposed row)
  "D-47: Use Lazenby. Adjust the names index"  Baecula at Bailen
  "D-48: Livy and Lazenby"                     Bomilcar at Locri in 215: nothing in the workbook yet (PWH-114 is a proposed row)
  "D-49: Yes"                                  the Great Plains row of the names index brought to Bou Salem

What it does:
  Sources and notes.xlsx, Gazetteer:
    PN-B-BAECULA    the battle site moves from the Cerro de las Albahacas (38.0153, -3.1145) to the hills east of Bailen (38.095, -3.740),
                    circle 5 km, 'disputed', decided by Morgan. Lazenby p. 141: the town 'probably' Bailen, the hill one of those east of it.
    PN-BAECULA      the town: the point does not move (it was already Pleiades' point by Bailen); the words say which reading is adopted.
    PN-CAMPI-MAGNI  the point moves from Pleiades' point (36.55667, 8.85816) to Bou Salem (36.61, 8.97), circle 15 km, which takes the old
                    point in; the modern name is the plain of Souk el Khemis (Bou Salem), as Lazenby p. 209 and Goldsworthy p. 295 have it.
  Punic Wars.xlsx, Hypotheses:
    PWH-14          Open -> Decided, b) near Bailen; the Cerro de las Albahacas becomes the other reading (the dagger); the playback it
                    belongs to is pw2-spain-and-italy (208 BCE), not pw2-the-long-war (the sections were cut again by P-6).
No playback's positions change: no loaded playback uses any of these three places.
"""
import os
import openpyxl

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE); FOLDER = os.path.join(ROOT, 'data', 'WarMapper battle data')
WAR = os.path.join(FOLDER, 'Punic Wars.xlsx'); SHARED = os.path.join(FOLDER, 'Sources and notes.xlsx')
done = []; skipped = []


def put(ws, id_col, rid, col, value, kind=str):
    h = [c.value for c in ws[1]]
    rs = [r for r in ws.iter_rows(min_row=2) if r[h.index(id_col)].value == rid]
    assert len(rs) == 1, '%s %s: %d rows' % (ws.title, rid, len(rs))
    c = rs[0][h.index(col)]
    same = (abs(float(c.value) - float(value)) < 1e-9) if kind is float and c.value not in (None, '') else c.value == value
    if same: skipped.append('%s %s %s' % (ws.title, rid, col))
    else: c.value = value; done.append('%s %s %s' % (ws.title, rid, col))


def get(ws, id_col, rid, col):
    h = [c.value for c in ws[1]]
    return [r for r in ws.iter_rows(min_row=2) if r[h.index(id_col)].value == rid][0][h.index(col)].value


def main():
    sh = openpyxl.load_workbook(SHARED); GZ = sh['Gazetteer']
    g = lambda rid, col, v, kind=str: put(GZ, 'place_id', rid, col, v, kind)

    # D-47: the battle of Baecula, at Bailen
    B = 'PN-B-BAECULA'
    g(B, 'lat', 38.095, float); g(B, 'lon', -3.74, float); g(B, 'precision_m', 5000, float)
    g(B, 'ident_status', 'disputed')
    g(B, 'modern_name', 'the hills east of Bailen (Jaen)')
    g(B, 'source_ids', 'S196; S202; S205; S212; S226')
    g(B, 'review_status', 'decided by Morgan, 3 Dec 2026: see Hypotheses')
    g(B, 'notes', "The field is argued. Morgan, 3 Dec 2026 (D-47): near Bailen, as Lazenby has it (p. 141: the town 'probably' Bailen, Hasdrubal's hill "
                  "one of those east of the town, with the Guadiel in front). The other reading is the Cerro de las Albahacas by Santo Tome, 55 km to the "
                  "east, where the University of Jaen's battlefield archaeology puts it (Bellon et al. 2016, S205; not read in full in this project): "
                  "the point of this row until 3 Dec 2026 (38.0153, -3.1145, from S212). Goldsworthy (pp. 277-279) names no site (PWH-14).")
    g(B, 'ident_source_ids', 'S226')
    g(B, 'point_set_by', "set by hand on the hills east of Bailen, between the town and the Guadiel (Lazenby p. 141); the two streams he names "
                         "(the Arroyo de la Muela and the Arroyo de Canada Baeza) were not found on a map, so the circle is 5 km")
    T = 'PN-BAECULA'
    g(T, 'modern_name', 'Bailen (probable; Turrunuelos near Santo Tome is also argued)')
    g(T, 'source_ids', 'S186; S196; S205; S226')
    g(T, 'review_status', 'decided by Morgan, 3 Dec 2026: see Hypotheses')
    g(T, 'notes', "Point: Pleiades' proposal (\"Baecula?\") by Bailen, which is also Lazenby's reading (p. 141: 'probably'), adopted by Morgan on "
                  "3 Dec 2026 (D-47). The Jaen team proposes the Iberian town at Turrunuelos, near the battlefield it found by Santo Tome (PWH-14).")

    # D-49: the Great Plains, at Bou Salem
    C = 'PN-CAMPI-MAGNI'
    g(C, 'lat', 36.61, float); g(C, 'lon', 8.97, float); g(C, 'precision_m', 15000, float)
    g(C, 'modern_name', 'the plain of Souk el Khemis (Bou Salem)')
    g(C, 'modern_admin', 'Jendouba')
    g(C, 'source_ids', 'S186; S196; S199; S202; S226')
    g(C, 'review_status', 'two sources')
    g(C, 'notes', "The Great Plains of 203 BCE, five days' march from Utica (Polybius 14.8.2; Livy 30.8.3). Lazenby (p. 209) and Goldsworthy (p. 295) "
                  "both say probably the plain of Souk el Khemis, the modern Bou Salem, on the middle Bagradas: Morgan, 3 Dec 2026 (D-49). Where on the "
                  "plain the battle was is not known. Until 3 Dec 2026 the point was Pleiades' point for the plain (36.55667, 8.85816), 11 km to the "
                  "west-south-west, and the modern name 'the plain of Souk el-Arba (Jendouba) and Bou Salem'.")
    g(C, 'ident_source_ids', 'S186; S199; S226')
    g(C, 'point_set_by', "set by hand at Bou Salem (Souk el Khemis), on the Medjerda; the circle of 15 km takes in Pleiades' point for the plain (S186)")
    sh.save(SHARED)

    # PWH-14 decided
    wb = openpyxl.load_workbook(WAR); HY = wb['Hypotheses']
    p = lambda col, v: put(HY, 'hypothesis_id', 'PWH-14', col, v)
    hist = get(HY, 'hypothesis_id', 'PWH-14', 'history') or ''
    add = ' Morgan decided b) on 3 Dec 2026 (D-47: "Use Lazenby. Adjust the names index").'
    p('reading_b', "b) Near Bailen: Lazenby p. 141 (the town 'probably' Bailen; Hasdrubal's hill one of those east of the town). The Barrington Atlas "
                   "keeps Bailen for the town (through Pleiades, S186). Goldsworthy pp. 277-279 names no site.")
    p('adopted_reading', 'b) near Bailen, on the hills east of the town.')
    p('adopted_because', 'Morgan, 3 Dec 2026 (register D-47): use Lazenby. By his book rule (D-08) Lazenby gives a place and Goldsworthy gives none. '
                         'The battlefield archaeology behind a) (S205) has not been read in full in this project; a) stays on the map as the other reading.')
    p('confidence', 'low')
    p('status', 'Decided'); p('decided_by', 'Morgan'); p('decided_on', '2026-12-03')
    p('source_ids', 'S186; S196; S199; S202; S205; S212; S226')
    p('next_step', 'Decided. The names index is changed; the clash of 208 (PWC-51, proposed by P-5) is drawn at b). Bellon et al. 2016 is still to read in full.')
    if add.strip() not in hist: p('history', hist + add)
    else: skipped.append('Hypotheses PWH-14 history')
    p('alt_playback', 'pw2-spain-and-italy')
    p('alt_readings', 'The Cerro de las Albahacas, Santo Tome (the battlefield archaeology of 2016): 38.0153, -3.1145')
    wb.save(WAR)

    print("P-5, Morgan's decisions: %d cells changed, %d already as they should be" % (len(done), len(skipped)))
    for d in done: print('  ', d)


if __name__ == '__main__':
    main()
