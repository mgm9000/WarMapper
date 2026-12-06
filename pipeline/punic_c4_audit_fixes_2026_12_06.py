"""The Opus audit of C-4's rows (D-83; claude/punic-wars-map-review-c4-audit.md), applied at Morgan's word on 6 Dec 2026:
"Yes, make these changes including the Optional one."

Every change is a citation, a wording, a coordinate's own confidence or source, or an event's earliest date: no point moves, no
position_method or overall_confidence changes. Safe to run any number of times (each cell is set to its final value; S240 is added once).

    python3 pipeline/punic_c4_audit_fixes_2026_12_06.py
    python3 tools/export_battles.py && python3 tools/build.py && python3 tools/export_battles.py --check && python3 tools/consistency_check.py

Not done here (Morgan's call, D-83 point 1): when Hasdrubal's command ends and Hannibal's begins. The rows keep March 221 (set before C-4);
Lazenby, Hannibal's War, p. 21 has Hasdrubal murdered in the late summer or autumn of 221.
"""
import os
import openpyxl

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W = os.path.join(ROOT, 'data', 'WarMapper battle data', 'Punic Wars.xlsx')
SN = os.path.join(ROOT, 'data', 'WarMapper battle data', 'Sources and notes.xlsx')
AUDIT = "The Opus audit of C-4's rows (D-83, 6 Dec 2026), applied at Morgan's word."

BARR = 'S240 Map 27 (directory pp. 445-446)'

FIX = {
    ('Positions', 'T2a-HC-01'): {
        'coordinate_basis': ("Carthage (PN-CARTHAGO): Carthage sends him (Polybius 2.1.5); Hannibal left the city as a boy (Livy 30.35.10); "
                             "Appian, Iberica 5 has Hamilcar go to Spain straight from the war in Numidia; no source says where the army set out from"),
        'source_ids': 'S196; S202; S203',
        'source_pages': 'S196 2.1.5-6, 3.11.5-7; S202 21.1.4 (p. 23), 30.35.10 (p. 664); S203 Iberica 5 (p. 147)',
    },
    ('Positions', 'T2a-HC-03'): {
        'coordinate_basis': ('Appian, Iberica 5 (p. 147): he crossed the straits to Gades. Polybius 2.1.6 gives the straits only; Diodorus 25.10.1 '
                             '(p. 155) has him range by sea as far as Gadeira (the reading the route does not draw, PWH-125). Point: names index '
                             'PN-GADES (Pleiades 256177, Cadiz; the Loeb note: Gades is Cadiz)'),
        'coordinate_confidence': 'high',
        'source_ids': 'S203; S196; S215; S186',
        'source_pages': 'S203 Iberica 5 (p. 147); S196 2.1.6; S215 25.10.1 (p. 155); S186 256177',
        'callout': ("With his army and his son Hannibal, aged nine, Hamilcar crosses the straits (Polybius 2.1.6) to Gades (Appian, Iberica 5). "
                    "No source says how he came to the straits: overland along Africa, as drawn, or by sea along the coast, as Diodorus 25.10.1 "
                    "can be read (†)."),
    },
    ('Positions', 'T2a-HC-04'): {
        'coordinate_basis': ("Diodorus 25.10.3-4 (p. 157): before Helice, with most of his army wintering at Acra Leuce; Helice perhaps Ilici, "
                             "Elche (the Loeb note; Walbank p. 152, winter 229/8); the Barrington Atlas, Map 27, has Ilici/Helike at La Alcudia, "
                             "Elche. Livy 24.41.3 (Penguin p. 281) puts his death near the White Fort, Castrum Album, Alicante or in the Sierra "
                             "Morena near Castulo (Lazenby p. 129): a dagger (PWH-124). Goldsworthy p. 137: an ambush by the Oretani; no place"),
        'source_ids': 'S215; S225; S202; S226; S199; S240',
        'source_pages': 'S215 25.10.3-4 (p. 157); S225 p. 152; S202 24.41.3 (p. 281); S226 pp. 21, 129; S199 p. 137; ' + BARR,
    },
    ('Positions', 'T2a-HS-01'): {
        'coord_source': 'estimate',
        'coordinate_basis': ("Diodorus 25.12 (pp. 157-159): on news of the disaster Hasdrubal broke camp, made for Acra Leuce and was acclaimed "
                             "general. Acra Leuce is Alicante for Walbank p. 152 and Lazenby p. 129, and 'Akra Leuke?' in or near Alicante in the "
                             "Barrington Atlas, Map 27; Hoyos (Companion p. 215 and n. 11, p. 222) gives Lucentum and other sites: not certain"),
        'source_ids': 'S215; S225; S226; S196; S201; S240',
        'source_pages': 'S215 25.12 (pp. 157-159); S225 p. 152; S226 p. 129; S196 2.1.9; S201 p. 215, n. 11 (p. 222); ' + BARR,
    },
    ('Positions', 'T2a-HS-02'): {
        'coordinate_confidence': 'high',
        'source_ids': 'S196; S215; S225; S226; S186',
        'source_pages': 'S196 2.13.1-2; S215 25.12 (p. 159); S225 p. 167; S226 p. 21; S186 265849',
    },
    ('Clashes', 'PWC-80'): {
        'other_reading': ("Where: Diodorus has Helice, perhaps Ilici (Elche); Livy 24.41.3 (Penguin p. 281) the White Fort, Castrum Album, "
                          "Alicante or near Castulo (Lazenby p. 129); Goldsworthy p. 137 an ambush by the Oretani, with no place (PWH-124). "
                          "How: Appian, Iberica 5 (p. 147) has Spanish chiefs rout him with burning ox-wagons, with no place; Walbank p. 152 "
                          "finds it does not fit Diodorus."),
        'other_source_ids': 'S215; S202; S203; S225; S226; S199',
        'notes': ("Pages: Diodorus 25.10.3-4 (Loeb p. 157); Polybius 2.1.7-8; Livy 24.41.3 (Penguin p. 281); Appian, Iberica 5 (p. 147); "
                  "Walbank p. 152; Lazenby, Hannibal's War, pp. 21, 129; Goldsworthy p. 137. C-4 (6 Dec 2026). " + AUDIT),
    },
    ('Hypotheses', 'PWH-124'): {
        'reading_a': ("a) Before Helice, which he was besieging, perhaps Ilici (modern Elche): Diodorus 25.10.3-4 (Loeb p. 157 and its note); "
                      "Walbank p. 152 (winter 229/8; Tzetzes names the river the Iber); the Barrington Atlas, Map 27 (Ilici/Helike at La Alcudia)."),
        'reading_b': ("b) Near the White Fort, Castrum Album (Livy 24.41.3, Penguin p. 281), usually taken for Alicante, Diodorus's Acra "
                      "Leuce; Lazenby p. 129 notes it may have been in the Sierra Morena near Castulo."),
        'reading_c': ("c) Not placed: Goldsworthy p. 137 (an ambush by the Oretani, 229); Lazenby p. 21 (probably winter 229/8); Polybius "
                      "2.1.8 (in battle against a warlike people); Appian, Iberica 5 (p. 147: Spanish chiefs and burning ox-wagons)."),
        'evidence_for': ("Diodorus is the only account with a place; the Loeb note and Walbank suggest Helice is Ilici (Elche), 20 km from "
                         "Acra Leuce, and the Barrington Atlas places Ilici/Helike there; both are hedged."),
        'evidence_against': "Neither modern book chooses a place; Livy's Castrum Album may be near Castulo, about 255 km west.",
        'source_ids': 'S215; S225; S226; S199; S196; S202; S203; S240',
        'next_step': "Morgan's call (D-82). Livy 24.41.3 read on the page (Penguin p. 281). Not read: Tzetzes; Zonaras 8.19.",
        'history': "Proposed by C-4 (Opus 5.5, 6 Dec 2026). " + AUDIT,
    },
    ('Hypotheses', 'PWH-125'): {
        'evidence_for': ("Polybius and Appian name the crossing at the straits, which is consistent with the army coming to them by land."),
        'history': "Proposed and decided in C-4 (6 Dec 2026). " + AUDIT,
    },
    ('Hypotheses', 'PWH-126'): {
        'reading_b': ("b) Yes: Livy 21.3.2-4.2 (Penguin p. 25): Hasdrubal wrote home for the young man, Hanno spoke against it, and he was "
                      "sent to Spain. Livy gives no year, but 21.4.10 (p. 26) has him serve three years under Hasdrubal, so about 224."),
        'source_ids': 'S196; S215; S202; S199; S226',
        'alt_from': '-0224-01-01',
        'history': "Proposed and decided in C-4 (6 Dec 2026). " + AUDIT,
    },
    ('Events', 'PWE-156'): {
        'time_earliest': '-0228-12-01',
        'source_ids': 'S196; S215; S202; S203; S225; S226; S199',
        'notes': ("Sources with pages: Polybius 2.1.7-9; Diodorus 25.10.3-4, 25.12 (Loeb p. 157); Livy 21.2.1-3 (p. 24), 24.41.3 (p. 281); "
                  "Appian, Iberica 5 (p. 147); Walbank p. 152; Lazenby, Hannibal's War, pp. 21, 129; Goldsworthy p. 137 (229; an ambush by "
                  "the Oretani). The sources or the scholars differ (†). See PWH-124. C-4 (6 Dec 2026). The bridge row PWE-154 (PUN-BR) "
                  "tells the same, from the same earliest date. " + AUDIT),
    },
}

S240 = {
    'source_id': 'S240',
    'title': 'Barrington Atlas of the Greek and Roman World: Map-by-Map Directory',
    'author': 'R. J. A. Talbert (ed.); Map 27 (Carthago Nova) by its compilers',
    'date': '2000',
    'type': 'Modern scholarly secondary (atlas directory)',
    'citation': ("R. J. A. Talbert (ed.), Barrington Atlas of the Greek and Roman World: Map-by-Map Directory (Princeton: Princeton "
                 "University Press, 2000); cited by map and page."),
    'page verified?': "yes (6 Dec 2026, the Opus audit of C-4): Map 27's directory on pp. 445-446",
    'rights': 'In copyright: cite by map and page, facts only; never host or copy.',
    'notes': ("On Morgan's Mac in WarMapper/Historical Info/Rome (the directory; the map plates are not in the file). Read by F-1 for "
              "Map 15 (the Rhone mouth, pp. 219, 223) and by the audit of C-4 for Map 27 (Ilici/Helike at La Alcudia, Elche; "
              "'Akra Leuke?' at or near Alicante; 'Olcades?'). Pleiades (S186) carries many of its points."),
    'used_for': 'Punic Wars: pw2-hannibal-march (T2a-HC-04, T2a-HS-01, PWH-124)',
    'kind': 'book', 'war': 'PUN', 'rights_status': 'in copyright', 'may_host': 'no: cite', 'rights_checked': '2026-12-06',
}


def edit(wb, sheet, key, vals):
    ws = wb[sheet]
    H = {c.value: i + 1 for i, c in enumerate(ws[1]) if c.value}
    for r in range(2, ws.max_row + 1):
        if ws.cell(r, 1).value == key:
            for k, v in vals.items():
                if k not in H:
                    raise SystemExit('no column %s on %s' % (k, sheet))
                ws.cell(r, H[k]).value = v
            return
    raise SystemExit('%s not found on %s' % (key, sheet))


def main():
    wb = openpyxl.load_workbook(W)
    for (sheet, key), vals in FIX.items():
        edit(wb, sheet, key, vals)
    wb.save(W)
    sn = openpyxl.load_workbook(SN)
    ws = sn['Sources']
    H = [c.value for c in ws[1]]
    if not any(ws.cell(r, 1).value == 'S240' for r in range(2, ws.max_row + 1)):
        ws.append([S240.get(h) for h in H])
    sn.save(SN)
    print('applied %d rows; S240 present' % len(FIX))


if __name__ == '__main__':
    main()
