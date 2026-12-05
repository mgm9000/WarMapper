"""The Opus audit of R-5's rows in `pw1-sicily` (4 Dec 2026), applied at Morgan's word ("Yes. apply all these changes", 16:02 PT).
Safe to run any number of times: every cell is found by its row's id and written whole with the same value.

    python3 pipeline/punic_r5_audit_fixes_2026_12_04.py

The audit (an Opus subagent, report only; claude/punic-wars-map-review-r5-outcome.md, part 3) read Polybius with Walbank's Commentary vol. I
for the section numbers, Diodorus 23 (Loeb vol. 11), Zonaras 8.9 on the page (Loeb Dio vol. I, pp. 389-401), Lazenby pp. 43-67 and
Goldsworthy pp. 72-74. What this script does:
- Fixes: the Chalcidian mount is Polybius 1.11.8 (R-5 had 1.11.7, which is the treaty); Claudius's raid (CL-05): Polybius 1.12.4 has a siege
  of Syracuse, Goldsworthy p. 74 only a demonstration; Boodes at Panormus (BO-03) inferred, low: Polybius 1.21.8 says only that he went back
  to Hannibal; the Carthaginian fleet off the strait cited to Goldsworthy p. 74 and Polybius 1.16.7; the consuls of 262 arrive in Polybius
  1.17.6; Valerius and Otacilius go home in 1.17.6, Rome meant to keep two legions (1.17.1), the triumph from Lazenby p. 54.
- Morgan's two judgement calls, as recommended: the Carthaginian camp between the lagoons of Ganzirri and Faro (Zonaras 8.9's neck of land
  between the sea and marshes; Lazenby p. 43, perhaps on the coast; Walbank I on 1.11.6, after De Sanctis), about 7 km north of the city,
  still inferred, low, and the second fight between it and the city; Hanno's arrival in 262 gives Diodorus's account beside Polybius's.
- Polish: "sails back" to Rhegium; Hanno stripped of his civic rights and fined (Diodorus 23.9); Polybius 1.20.4, 1.17.6-8, 1.21.6, 9-11;
  HI-05's basis; HI-03 without Diodorus (no fight with Hiero there); the two clashes' source ids; Zonaras in PWH-19; the order of the
  Mamertines' appeal and the garrison's expulsion in the 264 summary; S216's note (Zonaras 8.9 read on the page in vol. I).
No rating is raised. Only pw1-sicily's files change (and S216's note in Sources and notes.xlsx, which no battle file carries)."""
import os
import openpyxl

D = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'data', 'WarMapper battle data')
NOTE = 'R-5 audit (4 Dec 2026, Opus subagent), applied at Morgan\'s word 16:02 PT.'
CAMP = (38.258, 15.610)     # between the lagoons of Ganzirri and Faro, on land in the reconstruction
FIGHT_2 = (38.235, 15.565)  # between that camp and the city
OLD_FIGHT_2 = (38.215, 15.555)

POS = {
    'M1a-HI-02': dict(source_pages='S196 1.11.8; S215 23.1.3; S214 p. 48',
                      coordinate_basis=('Not located. Polybius 1.11.6-8 puts the Carthaginian army at Synes and Hiero on the Chalcidian mount, on the '
                                        'opposite side of Messana; Lazenby p. 48: the mount perhaps south of the city. Set on the road from Syracuse '
                                        'about 5 km south-west of the city'),
                      callout='Hiero of Syracuse marches on Messana and camps on the Chalcidian mount, opposite the Carthaginians (Polybius 1.11.8).'),
    'M1a-CM-01': dict(lat=CAMP[0], lon=CAMP[1], source_ids='S196; S216; S215; S214; S225',
                      source_pages='S196 1.11.6; S216 Zonaras 8.9; S215 23.1.3; S214 pp. 43, 48; S225 on 1.11.6',
                      coordinate_basis=('Not located. Polybius 1.11.6-8 puts the Carthaginian army at Synes, opposite Hiero; Zonaras 8.9 has its camp '
                                        'on a neck of land between the sea and marshes; Lazenby p. 43: perhaps on the coast; Walbank I on 1.11.6, after '
                                        'De Sanctis: between Ganzirri and Faro. Set between the two lagoons, about 7 km north of the city')),
    'M1a-CM-02': dict(lat=FIGHT_2[0], lon=FIGHT_2[1]),
    'M1a-CL-04': dict(lat=FIGHT_2[0], lon=FIGHT_2[1]),
    'M1a-CL-05': dict(callout=('Claudius raids the land of Syracuse. Polybius has him lay siege to the city (1.12.4); Goldsworthy (p. 74) thinks it '
                               'only a show of force, Lazenby (pp. 50-51) a tentative approach.')),
    'M1a-BO-03': dict(position_method='inferred', coordinate_confidence='medium', overall_confidence='low', source_pages='S196 1.21.6-8; S214 pp. 66-67',
                      coordinate_basis=('Panormus (PN-PANORMUS), presumably: Hannibal was there a few days before (Polybius 1.21.6); Polybius 1.21.8 '
                                        'says only that Boodes set off to rejoin him (Lazenby p. 67)'),
                      callout='Boodes takes the captured ships, and Scipio, back to Hannibal, presumably at Panormus (Polybius 1.21.6, 8).'),
    'M1a-CL-06': dict(coordinate_basis=('Messana (PN-MESSANA): Diodorus 23.3 has him withdraw there; Zonaras 8.9 implies it (a garrison left there '
                                        'before he sails back to Rhegium)'),
                      callout='Claudius falls back to Messana (Diodorus 23.3) and leaves a garrison there (Zonaras 8.9).'),
    'M1a-HI-05': dict(coordinate_basis=('Syracuse (PN-SYRACUSAE): Diodorus 23.4.1 has the consuls advance on Syracuse to besiege Hiero, who makes '
                                        'peace (Polybius 1.16.4-10)')),
    'M1a-P262-02': dict(callout='Postumius and Mamilius march on Agrigentum and shut the Carthaginians in (Polybius 1.17.6-8).'),
    'M1a-HI-03': dict(source_ids='S196; S214; S199'),
}
TRACKS = {
    'M1a-HI': dict(origin_text='Hiero leads his army out of Syracuse against Messana (Polybius 1.11.7-8).'),
    'M1a-BO': dict(end_text='Boodes rejoins Hannibal, presumably at Panormus, with the prizes (Polybius 1.21.6, 8; Lazenby p. 67).', end_sources='S196; S214'),
    'M1a-CM': dict(end_text=('The beaten Carthaginians scatter to the nearby towns; no source says which (Polybius 1.12.3; Lazenby p. 51). Their fleet '
                             'keeps up the blockade of the strait (Goldsworthy p. 74; Polybius 1.16.7).'), end_sources='S196; S214; S199'),
    'M1a-P262': dict(origin_text='The consuls of 262, Postumius and Mamilius, come to Sicily with their legions (Polybius 1.17.6); the port is not named.',
                     end_text='The army stays in Sicily under the consuls of 261 (Polybius 1.20.4).'),
    'M1a-V263': dict(end_text=('The consuls and their legions go home late in 263 (Polybius 1.17.6); Valerius triumphs in Rome (Lazenby p. 54). Rome '
                               'meant to keep only two legions in Sicily (Polybius 1.17.1).')),
    'M1a-HA': dict(origin_text=('Fresh troops and elephants are shipped from Carthage to Sicily. Polybius (1.18.8) has them join Hanno, already there; '
                                'Diodorus (23.8.1) has Hanno bring them himself and march out of Lilybaeum. Lazenby (p. 57) thinks him probably the '
                                'Hanno of Messana in 264; no source says where he was in 263.'),
                   end_text=('The survivors reach Heraclea Minoa (Polybius 1.19.11). Carthage strips Hanno of his civic rights, fines him 6,000 gold '
                             'pieces and sends Hamilcar in his place (Diodorus 23.9).')),
    'M1a-CL': dict(end_text=('Claudius sails back to Rhegium at the end of his year, leaving a garrison in Messana (Zonaras 8.9; Goldsworthy p. 74; '
                             'Lazenby pp. 50-51).')),
    'M1a-HN': dict(origin_text='Hannibal sets out, presumably from Panormus, with 50 ships to look at the Roman fleet (Polybius 1.21.6, 9-11).'),
}
ROUTES = {'RPW-M1a-BO-03': dict(route_basis=('the same coast back as RPW-M1a-BO-02, from berth to berth round the capes; Polybius 1.21.8 gives only '
                                             'the end, Hannibal (presumably at Panormus, 1.21.6); no source gives the course'))}
CLASH = {
    'PWC-01': dict(source_ids='S196; S215; S216; S214; S199'),
    'PWC-02': dict(source_ids='S196; S215; S216; S214; S199', lat=FIGHT_2[0], lon=FIGHT_2[1]),
}
PWH19_B = ("b) The Romans did not win so clearly. Philinus (in Polybius 1.15): worsted in both fights, yet both enemies left. Diodorus 23.3: no "
           "fight with Hiero, who left as soon as Claudius had crossed, thinking Carthage had let him through; the Carthaginians beaten; then a "
           "repulse at Echetla. Zonaras 8.9: Hiero beaten (the Roman horse lost, the foot won) and withdrew first to the hills, then to Syracuse; "
           "Claudius's first assault on the Carthaginians' neck of land failed, then their sally was beaten, and they kept to their camp while "
           "Claudius was in Messana. Lazenby pp. 49-51: perhaps an indecisive fight with Hiero that both claimed; the Carthaginians probably "
           "left later and scattered to the towns.")
SUMMARY_264 = ('The Mamertines of Messana (modern Messina) call on Rome and put out their Carthaginian garrison. Hiero of Syracuse and the '
               'Carthaginians under Hanno besiege the city from either side. The consul Appius Claudius crosses the strait by night and beats Hiero, '
               'who slips away to Syracuse that night; the next morning he drives off the Carthaginians. He then raids the land of Syracuse and goes home.')
S216_NOTE = ('R-5 audit, 4 Dec 2026: Zonaras 8.9 (264 BCE) read on the page in vol. I (Loeb 32), pp. 389-401, in the searchable copy on Morgan\'s Mac '
             '(Historical Info/Rome).')


def heads(ws): return {c.value: i + 1 for i, c in enumerate(ws[1]) if c.value}
def find(ws, H, key, val): r = next((r for r in range(2, ws.max_row + 1) if ws.cell(r, H[key]).value == val), None); assert r, val; return r
def put(ws, H, key, rows):
    for rid, ch in rows.items():
        r = find(ws, H, key, rid)
        for k, v in ch.items(): ws.cell(r, H[k], v)
        return_note(ws, H, r)
def return_note(ws, H, r):
    if 'notes' in H:
        n = str(ws.cell(r, H['notes']).value or '')
        if NOTE not in n: ws.cell(r, H['notes'], (n + ' ' + NOTE).strip())


def main():
    W = os.path.join(D, 'Punic Wars.xlsx'); wb = openpyxl.load_workbook(W)
    ws = wb['Positions']; put(ws, heads(ws), 'pos_id', POS)
    ws = wb['Tracks']; H = heads(ws)
    for tid, ch in TRACKS.items():
        r = find(ws, H, 'track_id', tid)
        for k, v in ch.items(): ws.cell(r, H[k], v)
    ws = wb['Routes']; H = heads(ws); put(ws, H, 'route_id', ROUTES)
    WP = 'waypoints (lat, lon; ...)'
    r = find(ws, H, 'route_id', 'RPW-M1a-CL-05')   # Claudius's foray now starts at the second fight's new place
    P = [tuple(float(x) for x in q.split(',')) for q in ws.cell(r, H[WP]).value.split(';') if q.strip()]
    if P[0] == OLD_FIGHT_2: P[0] = FIGHT_2
    elif P[0] != FIGHT_2: P = [FIGHT_2] + P
    ws.cell(r, H[WP], '; '.join('%.5f, %.5f' % p for p in P))
    ws = wb['Clashes']; H = heads(ws); put(ws, H, 'clash_id', CLASH)
    r = find(ws, H, 'clash_id', 'PWC-02')
    ws.cell(r, H['coordinate_basis'], 'Outside Messana, before the Carthaginian camp (Polybius 1.12.1-3); not located. Set between the camp, by the lagoons of Ganzirri and Faro, and the city (R-5 audit)')
    ws = wb['Hypotheses']; H = heads(ws); ws.cell(find(ws, H, 'hypothesis_id', 'PWH-19'), H['reading_b'], PWH19_B)
    ws = wb['Summaries']; H = heads(ws)
    r = next(r for r in range(2, ws.max_row + 1) if ws.cell(r, H['playback_id']).value == 'pw1-sicily' and ws.cell(r, H['from']).value == '-0263-01-01')
    ws.cell(r, H['text'], SUMMARY_264)
    wb.save(W)
    S = os.path.join(D, 'Sources and notes.xlsx'); wb = openpyxl.load_workbook(S); ws = wb['Sources']; H = heads(ws)
    r = find(ws, H, 'source_id', 'S216'); n = str(ws.cell(r, H['notes']).value or '')
    if S216_NOTE not in n: ws.cell(r, H['notes'], (n + ' ' + S216_NOTE).strip())
    wb.save(S)
    print('Positions %d, Tracks %d, Routes 2, Clashes 2, PWH-19, Summary 264, S216' % (len(POS), len(TRACKS)))


if __name__ == '__main__':
    main()
