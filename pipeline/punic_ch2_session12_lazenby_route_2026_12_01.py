"""Punic Wars, Session 12, part A, second step (1 Dec 2026): Hannibal's route as Lazenby draws it.

  python3 -I pipeline/punic_ch2_session12_lazenby_route_2026_12_01.py      after punic_ch2_session12_settled_2026_12_01.py

Morgan supplied Lazenby's Hannibal's War (S226) and was shown that Lazenby argues the Col du Clapier (pp. 45-46) and places every stage of
the route to it, with a diary of the march (Appendix III, pp. 275-277), but crosses the Rhone at Beaucaire-Tarascon (pp. 35-36) and puts the
Island at the Aygues (p. 38), rejecting the Isere (pp. 38-39). Morgan, 1 Dec 2026: "Lazenby's whole route". So PWH-07, PWH-08, PWH-09 and
PWH-47 change from this afternoon's readings to Lazenby's; PWH-10 (the Clapier) stands. The other readings become daggers.
Lazenby's printed page = PDF page - 20 at pp. 35-47, and at pp. 275-277 (checked on the page).
"""
import os, sys
import openpyxl
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from punic_ch2_session12_settled_2026_12_01 import WAR, SHARED, TODAY, rows, put, get

SAID = 'Morgan, 1 Dec 2026, Session 12: "Lazenby\'s whole route" (Lazenby, S226, argues the Clapier and places every stage of the way to it)'
HYP = {
    'PWH-07': dict(
        adopted_reading='b) Beaucaire-Tarascon, drawn; Roquemaure and Fourques-Arles are daggers.',
        adopted_because=SAID + '. Lazenby (S226 pp. 35-36): Polybius\'s four days from the sea rule out a crossing as far up as Avignon, let alone Roquemaure; '
                        'Beaucaire-Tarascon was the normal crossing of the route and lies at about the right distance. Torr (S207) agrees. Drawn inferred and low: no source names the place.',
        alt_readings='Near Roquemaure (Law; chosen at first on 1 Dec 2026): 44.05, 4.78 | Fourques-Arles: 43.690, 4.610',
        history_add=' Later the same day (Session 12): changed to Beaucaire-Tarascon at Morgan\'s word, with Lazenby\'s route.'),
    'PWH-08': dict(
        reading_c="c) Between the Rhone and the Aygues: Lazenby (S226 pp. 37-39), from the medieval names of the Aygues for Polybius's Skaras; the Penguin translator's note to Livy 21.31 (S202 p. 55) also reads Livy's river as probably the Aygues.",
        evidence_against="Lazenby (S226 pp. 38-39): the Isere rests on emending both texts; from Tarascon it is nearly 150 km to the Isere, 35 to 40 km a day for four days; the 600 stades read from 3.39.9 and 3.50.1 "
                         "measure from two different points; and the Rhone-Isere confluence is too near Italy for Polybius's distances to the plain.",
        adopted_reading='c) Between the Rhone and the Aygues, drawn; the Isere and the Durance (Torr) are daggers.',
        adopted_because=SAID + '. With the crossing at Beaucaire-Tarascon, the Aygues lies about 58 km on, four days\' march (Lazenby, S226 p. 276). Drawn inferred and low.',
        alt_readings='Between the Rhone and the Isere (chosen at first on 1 Dec 2026): 45.00, 4.88 | Between the Rhone and the Durance (Torr): 43.950, 4.900',
        history_add=' Later the same day (Session 12): changed to the Aygues at Morgan\'s word, with Lazenby\'s route.'),
    'PWH-09': dict(
        adopted_reading="a) The Durance, as the name. Lazenby (S226 pp. 40-41) reads Livy's crossing of it as misplaced, belonging just after the Rhone crossing, in the Durance's wide flood-plain near its mouth: the drawn line crosses it there. Livy's Tricastini and the edge of the Vocontii lie along the drawn line up the Rhone (p. 40).",
        adopted_because=SAID + '. The Drome route (the Penguin note) stays a dagger: Lazenby (p. 41) gives four objections to it.',
        alt_readings='Up the Drome to the Durance (the Penguin note): 44.750, 5.200',
        history_add=' Later the same day (Session 12): with Lazenby\'s route Livy\'s Druentia is on the drawn line, near the Durance\'s mouth.'),
    'PWH-47': dict(
        reading_a="a) Up the Rhone from the Aygues, then up the Isere to about St-Nazaire-en-Royans, then across the hills by the Gorges de la Bourne: Lazenby (S226 pp. 40-42), 142 km in ten days.",
        reading_b='b) The Rhone, as the natural meaning of "along the river" (Lazenby p. 39); c) up the Isere and the Arc from an Island at the Isere (the reading first chosen on 1 Dec 2026).',
        reading_c="d) The Durance: Livy's Druentia (21.32; PWH-09).",
        evidence_for="Polybius 3.50.1 (S196): 800 stades in ten days \"along the river\". Lazenby (S226 pp. 40-41): Livy's Tricastini and Vocontii describe the way up the Rhone to the Isere; the Allobroges, Polybius's first enemy, lived beyond the Isere.",
        adopted_reading="a) Lazenby's way: up the Rhone and the Isere, across by the Bourne to Villard-de-Lans, down to the Isere by Grenoble, up it to Pontcharra, then the Arc to the Clapier.",
        adopted_because=SAID + '. Drawn inferred and low.', source_ids='S196; S202; S217; S226',
        history_add=' Later the same day (Session 12): changed to Lazenby\'s way at Morgan\'s word.'),
}
GAZ = {
    'PN-B-RHONE': dict(lat=43.806, lon=4.660, precision_m=10000, point_set_by='Beaucaire-Tarascon, adopted by Morgan on 1 Dec 2026 with Lazenby\'s route (PWH-07; S226 pp. 35-36). The point stood at Roquemaure (44.05, 4.78) earlier that day.',
                       notes="One stream, about four days' march from the sea (Polybius 3.42.1). Candidates: Beaucaire-Tarascon (adopted), Roquemaure, Fourques-Arles (PWH-07).", source_ids='S196; S202; S207; S209; S226'),
    'PN-INSULA': dict(lat=44.12, lon=4.80, precision_m=15000, point_set_by="Set by hand between the Rhone and the Aygues, north of Orange: Lazenby's reading (S226 p. 38), adopted by Morgan on 1 Dec 2026 (PWH-08). The point stood between the Rhone and the Isere (45.1, 4.95) earlier that day.",
                      notes='Where Hannibal settles the quarrel of two brothers, four days from the crossing. Between the Rhone and the Aygues (adopted), the Isere, or the Durance (PWH-08).', source_ids='S196; S202; S207; S226'),
}


def main():
    wb = openpyxl.load_workbook(WAR); sw = openpyxl.load_workbook(SHARED); H = wb['Hypotheses']
    if (get(H, 'PWH-07', 'adopted_reading') or '').startswith('b)'): print('already done'); return
    for hid, kv in HYP.items():
        kv = dict(kv); ha = kv.pop('history_add', '')
        s = get(H, hid, 'source_ids') or ''
        if 'source_ids' not in kv: kv['source_ids'] = '; '.join([x.strip() for x in s.split(';') if x.strip()] + ([] if 'S226' in s else ['S226']))
        kv.update(history=(get(H, hid, 'history') or '') + ha, decided_on=TODAY, reviewed_on=TODAY, decided_by='Morgan', status='Decided')
        put(H, hid, **kv)
    for pid, kv in GAZ.items(): put(sw['Gazetteer'], pid, **kv)
    wb.save(WAR); sw.save(SHARED); print("Lazenby's route: PWH-07, 08, 09, 47 changed; PN-B-RHONE and PN-INSULA moved")


if __name__ == '__main__':
    main()
