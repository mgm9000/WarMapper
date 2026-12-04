"""R-5 of Morgan's map review of 4 Dec 2026: `pw1-sicily` (section 1a), issues S1 to S12. Safe to run any number of times: every row is found
by its id and written with the same values; new rows are added once.

    python3 pipeline/punic_r5_sicily_2026_12_04.py

Morgan's answers (4 Dec 2026, 14:30 PT), after the report in claude/punic-wars-map-review-r5-outcome.md:
  "S6, S7, S12: agree with your recommendations. 1. agree 2. Agree 3. Yes, unless there is something contrary or if just being made up
   4. Yes. 5. Yes"
  1. Messana drawn as the sources have it: the crossing; the fight with Hiero; Hiero's retreat to Syracuse that night (dashed); the fight with
     the Carthaginians the next morning; their army leaves with a box (to the nearby towns, no source says which); their fleet stays off the
     strait (it is not a drawn force on this page). Diodorus's and Lazenby's readings go in PWH-19's table.
  2. The camps apart: Hiero's about 5 km south of Messana on the road from Syracuse, the Carthaginians' about 5 km north toward Cape Peloro
     (Lazenby p. 48, "perhaps" for both); the two fights between each camp and the city. All inferred, low.
  3. The second fight the morning after the first (Polybius 1.12.1; Goldsworthy p. 73: the next day). Ordering dates, never printed.
  4. Hanno's army of 262 arrives by sea from Carthage, with a box; no line from Messana (no source says where Hanno was in 263).
  5. The end of each of the 11 tracks as recommended, with the four exits approved (Claudius, Hiero, the Carthaginian army at Messana,
     Valerius and Otacilius).
Part B (S1, S2, S10): the camera plan (100 km with Rome at the top centre; after the landing at Messana a slow ease to 50 km on Sicily), the
264 pane title, a callout for every move the coverage check found unnamed; then lifecycle.strict on the page.
Sources read for this: Polybius 1.10-21 (Perseus); Diodorus 23.1-9 (Loeb vol. 11); Zonaras 8.9 (LacusCurtius, through a summarising reader);
Lazenby, The First Punic War, pp. 46-58; Goldsworthy, The Punic Wars, pp. 72-74, 79.
No rating is raised: every moved or new row is inferred, low (the sources place the forces at Messana, never the camps' ground).

Then: python3 tools/export_battles.py; python3 tools/build.py; python3 tools/export_battles.py --check; python3 tools/consistency_check.py."""
import os, math
import openpyxl

D = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'data', 'WarMapper battle data')
W = os.path.join(D, 'Punic Wars.xlsx')
NOTE = 'R-5 (4 Dec 2026, Opus): Morgan\'s map review S3-S8, decided 4 Dec 2026 14:30 PT.'
APPROVED = 'Morgan, 4 Dec 2026 (R-5: "agree with your recommendations")'
INF = "The playback's ordering inside the year the sources give; never printed as a day (date_precision year)."

MESSANA = (38.19225, 15.55663)
HIERO_CAMP = (38.152, 15.530)   # on the road from Syracuse, about 5 km south-west of the city
FIGHT_1 = (38.170, 15.540)      # between Hiero's camp and the city
PUNIC_CAMP = (38.235, 15.565)   # about 5 km north toward Cape Peloro, on land in the reconstruction
FIGHT_2 = (38.215, 15.555)      # between the Carthaginian camp and the city
CAMP_NOTE = ('Not located. Polybius 1.11.6-7 puts the Carthaginian army at Synes and Hiero on the Chalcidian mount, on the opposite side of '
             'Messana; Lazenby p. 48: Synes perhaps between Cape Pelorias and Messana, the mount perhaps south of the city. ')

# --- Positions: changes to existing rows ------------------------------------------------------------------------------------------------
LOW = {'coordinate_confidence': 'low', 'position_method': 'inferred', 'overall_confidence': 'low'}
POS = {
    'M1a-HI-02': dict(LOW, lat=HIERO_CAMP[0], lon=HIERO_CAMP[1], coord_precision_m=5000, coord_source='estimate',
                      activity='Hiero camps on the Chalcidian mount, opposite the Carthaginians (PWE-01)',
                      place_description='The Chalcidian mount, before Messana (not located)',
                      coordinate_basis=CAMP_NOTE + 'Set on the road from Syracuse about 5 km south-west of the city',
                      source_ids='S196; S215; S214', source_pages='S196 1.11.7; S215 23.1.3; S214 p. 48',
                      callout='Hiero of Syracuse marches on Messana and camps on the Chalcidian mount, opposite the Carthaginians (Polybius 1.11.7).'),
    'M1a-HI-03': dict(LOW, lat=FIGHT_1[0], lon=FIGHT_1[1], coord_precision_m=5000, coord_source='estimate',
                      activity='Beaten by Claudius (PWC-01)', place_description='Outside Messana, between Hiero\'s camp and the city (not located)',
                      coordinate_basis='Not located: Polybius 1.11.10-14 has the fight outside Messana, Hiero\'s men driven back to their camp. Set between the camp and the city',
                      source_ids='S196; S215; S214; S199', source_pages='S196 1.11.10-15; S214 p. 50; S199 p. 73'),
    'M1a-CM-01': dict(LOW, lat=PUNIC_CAMP[0], lon=PUNIC_CAMP[1], coord_precision_m=5000, coord_source='estimate',
                      activity='The Carthaginian army camped at Synes; the fleet off Cape Pelorias (PWE-01)',
                      place_description='Synes, before Messana (not located)',
                      coordinate_basis=CAMP_NOTE + 'Set about 5 km north of the city, toward Cape Peloro. Zonaras 8.9 has the camp on a neck of land between the sea and a marsh (not drawn)',
                      source_ids='S196; S215; S214', source_pages='S196 1.11.6; S215 23.1.3; S214 p. 48'),
    'M1a-CM-02': dict(LOW, lat=FIGHT_2[0], lon=FIGHT_2[1], coord_precision_m=5000, coord_source='estimate',
                      start='-0263-08-21', activity='Beaten by Claudius the next morning (PWC-02); scatters to the nearby towns',
                      place_description='Outside Messana, between the Carthaginian camp and the city (not located)',
                      coordinate_basis='Not located: Polybius 1.12.1-3 has the fight outside Messana. Set between the camp and the city',
                      source_ids='S196; S215; S214; S199', source_pages='S196 1.12.1-3; S215 23.3; S214 p. 51; S199 p. 73'),
    'M1a-CL-02': dict(callout='Appius Claudius crosses the strait by night and gets into Messana (Polybius 1.11.9).'),
    'M1a-CL-03': dict(LOW, lat=FIGHT_1[0], lon=FIGHT_1[1], coord_precision_m=5000, coord_source='estimate',
                      activity='Against Hiero (PWC-01)', place_description='Outside Messana, before Hiero\'s camp (not located)',
                      coordinate_basis='Not located: Polybius 1.11.10-14; Goldsworthy p. 73 (Hiero\'s camp attacked). Set between the camp and the city',
                      source_ids='S196; S214; S199', source_pages='S196 1.11.10-15; S214 p. 50; S199 p. 73'),
    'M1a-CL-04': dict(LOW, lat=FIGHT_2[0], lon=FIGHT_2[1], coord_precision_m=5000, coord_source='estimate',
                      start='-0263-08-21', activity='Against the Carthaginians at dawn the next day (PWC-02)',
                      place_description='Outside Messana, before the Carthaginian camp (not located)',
                      coordinate_basis='Not located: Polybius 1.12.1-3 (the next morning); Goldsworthy p. 73. Set between the camp and the city',
                      source_ids='S196; S215; S214; S199', source_pages='S196 1.12.1-3; S214 p. 51; S199 p. 73'),
    'M1a-CL-05': dict(activity='A foray toward Syracuse, raiding its land',
                      callout='Claudius raids the land of Syracuse: a show of force rather than a siege (Polybius 1.12.4; Goldsworthy p. 74; Lazenby pp. 50-51).'),
    'M1a-V263-02': dict(callout='The consuls march inland and take Hadranum by storm (Diodorus 23.4.1).'),
    'M1a-V263-03': dict(callout='They besiege Centuripa; envoys come in from Halaesa and the other cities (Diodorus 23.4.1; Lazenby p. 52).'),
    'M1a-P262-02': dict(callout='Postumius and Mamilius march on Agrigentum and shut the Carthaginians in (Polybius 1.17.6-10).'),
    'M1a-HA-02': dict(callout='Hanno gathers his army at Heraclea Minoa and takes the Roman supply base at Herbesus (Polybius 1.18.8-9).'),
    'M1a-RF-03': dict(callout='The fleet waits at the strait for Duilius; Messana is presumed (Polybius 1.22.1; Lazenby p. 67).'),
    'M1a-HF-01': dict(start='-0259-04-01', activity='Panormus: Hannibal\'s base before Lipara (P 1.21.6)'),
}

# --- Positions: new rows ----------------------------------------------------------------------------------------------------------------
SYR = (37.07008, 15.28334); HERACLEA = (37.39476, 13.2803); PANORMUS = (38.11123, 13.35244)
NEW = {
    'M1a-HI-04': dict(unit='PW-M1a-HI', start='-0263-08-26', lat=SYR[0], lon=SYR[1], coord_precision_m=1000, coord_source='modern_map',
                      activity='Back at Syracuse after the retreat by night', place_description='Syracuse (modern Siracusa)',
                      coordinate_basis='Syracuse (PN-SYRACUSAE): Polybius 1.11.15 and Diodorus 23.3 name it',
                      coordinate_confidence='medium', position_method='stated', overall_confidence='medium',
                      source_ids='S196; S215; S216; S214; S199', source_pages='S196 1.11.15; S215 23.3; S216 Zonaras 8.9; S214 p. 50; S199 p. 73',
                      callout='Hiero slips away by night and goes back to Syracuse (Polybius 1.11.15; Diodorus 23.3).'),
    'M1a-HI-05': dict(unit='PW-M1a-HI', start='-0262-07-01', lat=SYR[0], lon=SYR[1], coord_precision_m=1000, coord_source='modern_map',
                      activity='Syracuse: Hiero makes peace with Rome (PWP-02)', place_description='Syracuse (modern Siracusa)',
                      coordinate_basis='Syracuse (PN-SYRACUSAE): Polybius 1.16.4-10',
                      coordinate_confidence='medium', position_method='stated', overall_confidence='medium',
                      source_ids='S196; S215; S214', source_pages='S196 1.16.4-10; S215 23.4.1; S214 pp. 52-53'),
    'M1a-CL-06': dict(unit='PW-M1a-CL', start='-0263-11-15', lat=MESSANA[0], lon=MESSANA[1], coord_precision_m=1000, coord_source='modern_map',
                      activity='Back at Messana; Claudius leaves a garrison and sails home', place_description='Messana (modern Messina)',
                      coordinate_basis='Messana (PN-MESSANA): Diodorus 23.3 and Zonaras 8.9 have him fall back there',
                      coordinate_confidence='medium', position_method='stated', overall_confidence='low',
                      source_ids='S215; S216; S214; S199', source_pages='S215 23.3; S216 Zonaras 8.9; S214 pp. 50-51; S199 p. 74',
                      callout='Claudius falls back to Messana and leaves a garrison there (Diodorus 23.3; Zonaras 8.9).'),
    'M1a-HA-04': dict(unit='PW-M1a-HA', start='-0260-01-12', lat=HERACLEA[0], lon=HERACLEA[1], coord_precision_m=1000, coord_source='modern_map',
                      activity='The survivors at Heraclea Minoa', place_description='Heraclea Minoa',
                      coordinate_basis='Heraclea Minoa (PN-HERACLEA-MINOA): Polybius 1.19.11 names it',
                      coordinate_confidence='medium', position_method='stated', overall_confidence='medium',
                      source_ids='S196; S215; S214', source_pages='S196 1.19.11; S215 23.9.2; S214 p. 59',
                      callout='Some of the beaten army escape to Heraclea Minoa (Polybius 1.19.11).'),
    'M1a-BO-03': dict(unit='PW-M1a-BO', start='-0259-04-19', lat=PANORMUS[0], lon=PANORMUS[1], coord_precision_m=1000, coord_source='modern_map',
                      activity='Back at Panormus with the prizes', place_description='Panormus (modern Palermo)',
                      coordinate_basis='Panormus (PN-PANORMUS): Hannibal is there (Polybius 1.21.6); Polybius 1.21.8 has Boodes go back to him',
                      coordinate_confidence='medium', position_method='stated', overall_confidence='medium',
                      source_ids='S196; S214', source_pages='S196 1.21.6-8; S214 p. 66',
                      callout='Boodes takes the captured ships, and Scipio, back to Hannibal at Panormus (Polybius 1.21.8).'),
}
TRACK_ROWS = {   # each track's rows, in order
    'M1a-CL': ['M1a-CL-01', 'M1a-CL-02', 'M1a-CL-03', 'M1a-CL-04', 'M1a-CL-05', 'M1a-CL-06'],
    'M1a-HI': ['M1a-HI-01', 'M1a-HI-02', 'M1a-HI-03', 'M1a-HI-04', 'M1a-HI-05'],
    'M1a-HA': ['M1a-HA-01', 'M1a-HA-02', 'M1a-HA-03', 'M1a-HA-04'],
    'M1a-BO': ['M1a-BO-01', 'M1a-BO-02', 'M1a-BO-03'],
}

# --- Tracks: how each force comes on and how it leaves (Morgan's table) ------------------------------------------------------------------
E = lambda state, **k: dict(end_state=state, **k)
TRACKS = {
    'M1a-CL': dict(E('leaves', end_approved=APPROVED, end_sources='S216; S215; S199; S214',
                     end_text='Claudius sails home to Rhegium at the end of his year, leaving a garrison in Messana (Zonaras 8.9; Goldsworthy p. 74; Lazenby p. 51).'),
                   origin='arrives', origin_sources='S196; S214',
                   origin_text='The consul Appius Claudius comes from Rome to Rhegium with his army, sent to cross to Messana (Polybius 1.11.3; Lazenby p. 48).'),
    'M1a-HI': dict(E('leaves', end_event='PWP-02', end_approved=APPROVED, end_sources='S196; S214',
                     end_text="Hiero makes peace and becomes Rome's ally for the rest of the war (Polybius 1.16.9-10)."),
                   origin='raised', origin_sources='S196',
                   origin_text='Hiero leads his army out of Syracuse against Messana (Polybius 1.11.7).'),
    'M1a-CM': dict(E('leaves', end_event='PWC-02', end_approved=APPROVED, end_sources='S196; S214; S216',
                     end_text='The beaten Carthaginians scatter to the nearby towns; no source says which. Their fleet stays off the strait (Polybius 1.12.3; Lazenby p. 51).'),
                   origin='arrives', origin_sources='S215; S214; S196',
                   origin_text='Hanno, son of Hannibal, gathers the Carthaginian forces at Lilybaeum and comes by Solus to Messana (Diodorus 23.1.2-3; Lazenby pp. 46-47).'),
    'M1a-V263': dict(E('leaves', end_approved=APPROVED, end_sources='S196; S214',
                       end_text='The consuls and their legions go home at the end of 263; Valerius triumphs in Rome. Two legions stay in Sicily (Polybius 1.17.1-4; Lazenby p. 54).'),
                     origin='edge', origin_at='38.10928, 15.64393', origin_sources='S196; S214',
                     origin_text='Both consuls cross from Italy with four legions (Polybius 1.16.2); the port is not named.'),
    'M1a-P262': dict(E('stays', end_sources='S196',
                       end_text='The army stays in Sicily under the consuls of 261 (Polybius 1.20.3).'),
                     origin='edge', origin_at='38.10928, 15.64393', origin_sources='S196',
                     origin_text='The consuls of 262, Postumius and Mamilius, come to Sicily with their legions (Polybius 1.17.4); the port is not named.'),
    'M1a-HA': dict(E('retreats', end_sources='S196; S215',
                     end_text='The survivors reach Heraclea Minoa; Carthage strips Hanno of his command and sends Hamilcar (Polybius 1.19.11; Diodorus 23.9.2).'),
                   origin='edge', origin_at='36.85284, 10.32342', origin_sources='S196; S215; S214; S199',
                   origin_text=('Fresh troops and elephants are shipped from Carthage to join Hanno, already in Sicily (Polybius 1.18.8), landing at Lilybaeum '
                                '(Diodorus 23.8.1). Lazenby (p. 57) thinks him probably the Hanno of Messana in 264; no source says where he was in 263.')),
    'M1a-SC': dict(E('destroyed', end_event='PWC-04', end_sources='S196',
                     end_text='Trapped in the harbour of Lipara: Scipio and his 17 ships are taken (Polybius 1.21.7).'),
                   origin='arrives', origin_sources='S196; S214',
                   origin_text='Scipio sails ahead of the new fleet to Messana with 17 ships (Polybius 1.21.4).'),
    'M1a-BO': dict(E('merges', end_into='M1a-HF', end_sources='S196',
                     end_text='Boodes rejoins Hannibal at Panormus with the prizes (Polybius 1.21.8).'),
                   origin='continues', origin_track='M1a-HF', origin_sources='S196',
                   origin_text='Hannibal sends Boodes from Panormus with 20 ships (Polybius 1.21.6).'),
    'M1a-HN': dict(E('destroyed', end_event='PWC-05', end_sources='S196; S214',
                     end_text='Off the headland of Italy Hannibal loses most of his 50 ships and escapes with the rest (Polybius 1.21.11).'),
                   origin='continues', origin_track='M1a-HF', origin_sources='S196',
                   origin_text='Hannibal sets out from Panormus with 50 ships to look at the Roman fleet (Polybius 1.21.9).'),
    'M1a-RF': dict(E('stays', end_text='The fleet fights at Mylae: the battle is the next section (1b).'),
                   origin='edge', origin_at='39.40, 15.90', origin_sources='S196',
                   origin_text='The new Roman fleet, 100 quinqueremes and 20 triremes, sails down the coast of Italy for the strait (Polybius 1.20.9, 1.21.3, 1.21.9).'),
    'M1a-HF': dict(E('stays', end_text='The fleet fights at Mylae: the battle is the next section (1b).'),
                   origin='arrives', origin_sources='S196; S214',
                   origin_text="Hannibal's fleet is based at Panormus (Polybius 1.21.6; Lazenby p. 66)."),
}

# --- Clashes, events, the pane ------------------------------------------------------------------------------------------------------------
CLASH = {
    'PWC-01': dict(lat=FIGHT_1[0], lon=FIGHT_1[1], coord_source='estimate',
                   coordinate_basis='Outside Messana, before Hiero\'s camp (Polybius 1.11.10-14); not located. Set between the camp and the city (R-5)',
                   result='Claudius attacks Hiero first and drives him back to his camp; that night Hiero withdraws to Syracuse.',
                   notes='Sources with pages: S196 (1.11.10-15); S215 (23.3); S216 (Zonaras 8.9); S214 pp. 49-51; S199 p. 73. The sources differ (†): see PWH-19.'),
    'PWC-02': dict(lat=FIGHT_2[0], lon=FIGHT_2[1], coord_source='estimate',
                   coordinate_basis='Outside Messana, before the Carthaginian camp (Polybius 1.12.1-3); not located. Set between the camp and the city (R-5)',
                   result='At dawn the next day Claudius attacks the Carthaginians and drives them off; they scatter to the nearby towns. Messana is relieved.',
                   notes='Sources with pages: S196 (1.12.1-4); S215 (23.3); S216 (Zonaras 8.9); S214 pp. 50-51; S199 p. 73. The sources differ (†): see PWH-19.'),
}
EVENT_POS = {'PWP-02': 'M1a-V263-04; M1a-HI-05'}
EVENT_AT = {'PWC-02': '-0263-08-21'}   # the playback's moment for the second fight: the next morning (Polybius 1.12.1)
SUMMARY_264 = dict(
    title='264 BCE: Hiero and Hanno besiege Messana; Rome crosses',
    text=('The Mamertines of Messana (modern Messina) put out their Carthaginian garrison and call on Rome. Hiero of Syracuse and the '
          'Carthaginians under Hanno besiege the city from either side. The consul Appius Claudius crosses the strait by night and beats Hiero, '
          'who slips away to Syracuse that night; the next morning he drives off the Carthaginians. He then raids the land of Syracuse and goes home.'),
    source_ids='S196; S199; S214; S215; S216')
PWH19 = dict(
    reading_b=("b) The Romans did not win so clearly. Philinus (in Polybius 1.15): worsted in both fights, yet both enemies left. Diodorus 23.3: no "
               "fight with Hiero, who left as soon as Claudius had crossed, thinking Carthage had let him through; the Carthaginians beaten; then a "
               "repulse at Echetla. Zonaras 8.9: Hiero beaten (the Roman horse lost, the foot won); the Carthaginians beaten in a sally but kept to "
               "their camp while Claudius was in Messana. Lazenby pp. 49-51: perhaps an indecisive fight with Hiero that both claimed; the "
               "Carthaginians probably left later and scattered to the towns."),
    evidence_for=("Polybius's argument (1.15.6 ff.): the withdrawal of both enemies makes no sense if they had won (Lazenby p. 50). Goldsworthy pp. 72-73 "
                  "follows Polybius: Hiero's camp attacked and beaten, the Carthaginians driven off at dawn the next day; probably large skirmishes."),
    source_ids='S196; S215; S216; S214; S199',
    history=('Session 5 (Opus), 30 Nov 2026: readings laid out; Morgan agreed the recommendations the same evening. R-5 (Opus), 4 Dec 2026: '
             'Diodorus 23.1-3 read on the page, Zonaras 8.9 and Goldsworthy pp. 72-74 added to the table; the drawing follows reading a), as decided.'))

# --- Routes -------------------------------------------------------------------------------------------------------------------------------
def pts(s): return [tuple(float(v) for v in p.split(',')) for p in s.split(';') if p.strip()]
def txt(P): return '; '.join('%.5f, %.5f' % p for p in P)
def near(P, q): return min(range(len(P)), key=lambda i: (P[i][0] - q[0]) ** 2 + ((P[i][1] - q[1]) * math.cos(math.radians(q[0]))) ** 2)


def main():
    wb = openpyxl.load_workbook(W)
    def heads(ws, need=()):
        H = {c.value: i + 1 for i, c in enumerate(ws[1]) if c.value}
        for n in need:
            if n not in H: H[n] = ws.max_column + 1; ws.cell(1, H[n], n)
        return H
    def find(ws, H, key, val):
        return next((r for r in range(2, ws.max_row + 1) if ws.cell(r, H[key]).value == val), None)

    # Positions
    ws = wb['Positions']; H = heads(ws)
    for pid, ch in POS.items():
        r = find(ws, H, 'pos_id', pid); assert r, pid
        for k, v in ch.items():
            if k == 'start':
                for c in ('start_earliest', 'start_latest', 'end_earliest', 'end_latest'): ws.cell(r, H[c], v)
            else: ws.cell(r, H[k], v)
        n = str(ws.cell(r, H['notes']).value or '')
        if NOTE not in n: ws.cell(r, H['notes'], (n + ' ' + NOTE).strip())
    tmpl = find(ws, H, 'pos_id', 'M1a-HI-03')
    for pid, ch in NEW.items():
        r = find(ws, H, 'pos_id', pid)
        if r is None:
            r = ws.max_row + 1
            for c in range(1, ws.max_column + 1): ws.cell(r, c, None)
        vals = {'pos_id': pid, 'campaign_id': 'PUN1-A', 'unit_id': ch['unit'], 'time_basis': INF, 'geometry': 'point', 'date_precision': 'year',
                'unit_name': '=INDEX(Units!$B:$B,MATCH(D%d,Units!$A:$A,0))' % r, 'side': '=INDEX(Units!$D:$D,MATCH(D%d,Units!$A:$A,0))' % r,
                'map_link': '=IF(O%d="","",HYPERLINK("https://www.openstreetmap.org/?mlat="&O%d&"&mlon="&P%d&"#map=9/"&O%d&"/"&P%d,"Open map"))' % ((r,) * 5),
                'review_status': 'Proposed by Opus (R-5), 4 Dec 2026, on Morgan\'s answers of the same day', 'notes': NOTE}
        for k, v in ch.items():
            if k == 'unit': continue
            if k == 'start':
                for c in ('start_earliest', 'start_latest', 'end_earliest', 'end_latest'): vals[c] = v
            else: vals[k] = v
        for k, v in vals.items(): ws.cell(r, H[k], v)
    print('Positions: %d changed, %d new' % (len(POS), len(NEW)))

    # Routes
    ws = wb['Routes']; H = heads(ws); WP = 'waypoints (lat, lon; ...)'
    def route(rid): r = find(ws, H, 'route_id', rid); assert r, rid; return r
    def put(rid, base, **v):
        r = find(ws, H, 'route_id', rid)
        if r is None:
            r = ws.max_row + 1
            for c in range(1, ws.max_column + 1): ws.cell(r, c, ws.cell(base, c).value)
        v.setdefault('notes', NOTE)
        for k, x in dict(v, route_id=rid).items(): ws.cell(r, H[k], x)
    # Hiero's march in now ends at his camp on the road (the road passes the camp's point; cut there).
    r = route('RPW-M1a-HI-02'); P = pts(ws.cell(r, H[WP]).value)
    if P[-1] != HIERO_CAMP:
        i = near(P, HIERO_CAMP); P = P[:i + 1] + [HIERO_CAMP]
        ws.cell(r, H[WP], txt(P)); ws.cell(r, H['notes'], (str(ws.cell(r, H['notes']).value or '') + ' ' + NOTE + ' Ends at the camp, south of the city.').strip())
    road = P[:-1]
    put('RPW-M1a-HI-04', r, kind='land', from_pos_id='M1a-HI-03', to_pos_id='M1a-HI-04', retreat='yes', confidence='low',
        source_ids='S196; S215; S198', source_wording=None, route_method='road',
        route_basis=('the same roads back as RPW-M1a-HI-02 (Itiner-e, S198: Katane-Zancle Messana and Syracusae-Katane, BAtlas 47); Polybius 1.11.15 '
                     'and Diodorus 23.3 give only the end, Syracuse. No road of these years is dated: the likely line, not a source\'s'))
    ws.cell(find(ws, H, 'route_id', 'RPW-M1a-HI-04'), H[WP], txt([FIGHT_1] + road[::-1]))
    # Claudius's foray starts from the second fight; his way back is the same road.
    r = route('RPW-M1a-CL-05'); P = pts(ws.cell(r, H[WP]).value)
    if P[0] != FIGHT_2: P = [FIGHT_2] + P; ws.cell(r, H[WP], txt(P))
    put('RPW-M1a-CL-06', r, from_pos_id='M1a-CL-05', to_pos_id='M1a-CL-06', retreat=None, confidence='low', source_ids='S215; S216; S198',
        source_wording=None, route_method='road',
        route_basis=('the same roads back as RPW-M1a-CL-05 (Itiner-e, S198); Diodorus 23.3 and Zonaras 8.9 give only the end, Messana. '
                     'No road of these years is dated: the likely line, not a source\'s'))
    ws.cell(find(ws, H, 'route_id', 'RPW-M1a-CL-06'), H[WP], txt([p for p in P if p != FIGHT_2][::-1]))
    # Hanno's survivors to Heraclea: the road he came by.
    r = route('RPW-M1a-HA-03'); P = pts(ws.cell(r, H[WP]).value)
    put('RPW-M1a-HA-04', r, from_pos_id='M1a-HA-03', to_pos_id='M1a-HA-04', retreat='yes', confidence='low', source_ids='S196; S198',
        source_wording=None, route_method='road',
        route_basis=('the same road back as RPW-M1a-HA-03 (Itiner-e, S198: Akragas-Lilybaeum, Morton 2014); Polybius 1.19.11 gives only the end, '
                     'Heraclea. No road of these years is dated: the likely line, not a source\'s'))
    ws.cell(find(ws, H, 'route_id', 'RPW-M1a-HA-04'), H[WP], txt(P[::-1]))
    # Boodes back to Panormus: the coast he came by.
    r = route('RPW-M1a-BO-02'); P = pts(ws.cell(r, H[WP]).value)
    put('RPW-M1a-BO-03', r, from_pos_id='M1a-BO-02', to_pos_id='M1a-BO-03', retreat=None, confidence='low', source_ids='S196',
        source_wording=None, route_method='coast',
        route_basis=('the same coast back as RPW-M1a-BO-02, from berth to berth round the capes; Polybius 1.21.8 gives only the end, Hannibal at '
                     'Panormus; no source gives the course'))
    ws.cell(find(ws, H, 'route_id', 'RPW-M1a-BO-03'), H[WP], txt(P[::-1]))
    print('Routes: RPW-M1a-HI-02 and CL-05 reshaped; RPW-M1a-HI-04, CL-06, HA-04, BO-03 written')

    # Tracks
    ws = wb['Tracks']; H = heads(ws)
    for tid, ch in TRACKS.items():
        r = find(ws, H, 'track_id', tid); assert r, tid
        for k in ('end_state', 'end_event', 'end_into', 'end_edge', 'end_text', 'end_sources', 'end_approved',
                  'origin', 'origin_track', 'origin_at', 'origin_text', 'origin_sources'):
            ws.cell(r, H[k], ch.get(k))
        if tid in TRACK_ROWS: ws.cell(r, H['rows'], '; '.join(TRACK_ROWS[tid]))
    print('Tracks: %d end states and origins written' % len(TRACKS))

    # Clashes, events, the pane, PWH-19
    ws = wb['Clashes']; H = heads(ws)
    for cid, ch in CLASH.items():
        r = find(ws, H, 'clash_id', cid); assert r, cid
        for k, v in ch.items(): ws.cell(r, H[k], v)
    ws = wb['Events']; H = heads(ws)
    for eid, v in EVENT_POS.items(): ws.cell(find(ws, H, 'event_id', eid), H['pos_ids'], v)
    for eid, v in EVENT_AT.items(): ws.cell(find(ws, H, 'event_id', eid), H['playback_at'], v)
    ws = wb['Summaries']; H = heads(ws)
    r = next(r for r in range(2, ws.max_row + 1) if ws.cell(r, H['playback_id']).value == 'pw1-sicily' and ws.cell(r, H['from']).value == '-0263-01-01')
    for k, v in SUMMARY_264.items(): ws.cell(r, H[k], v)
    ws.cell(r, H['how written'], 'Session 5 (Opus) proposed wording, 30 Nov 2026; title and text rewritten by R-5 (Opus), 4 Dec 2026, to match the order on the map (S2); not yet reviewed by Morgan')
    ws = wb['Hypotheses']; H = heads(ws)
    r = find(ws, H, 'hypothesis_id', 'PWH-19')
    for k, v in PWH19.items(): ws.cell(r, H[k], v)
    print('Clashes PWC-01, PWC-02; Events PWP-02, PWC-02; Summaries 264 BCE; Hypotheses PWH-19')

    # Playback settings: the camera plan and lifecycle.strict
    ws = wb['Playback settings']; H = heads(ws)
    SET = [
        ('camera.keyframes.1.at', '-0263-01-01', 'The page opens here'),
        ('camera.keyframes.1.centre', '38.85, 12.50', 'Rome at the top centre; all of Sicily in view'),
        ('camera.keyframes.1.scale_km', 100, 'The bar reads 100 km at 1440 by 900'),
        ('camera.keyframes.1.ease_seconds', 3, None),
        ('camera.keyframes.2.at', '-0263-08-02', 'The day after Claudius lands at Messana'),
        ('camera.keyframes.2.centre', '37.60, 14.20', 'Sicily, with Lipara, the Italian headland and Mylae in view'),
        ('camera.keyframes.2.scale_km', 50, 'The bar reads 50 km at 1440 by 900'),
        ('camera.keyframes.2.ease_seconds', 8, 'A slow ease from 100 km'),
        ('lifecycle.strict', True, 'The lifecycle check (SR-55) fails, rather than warns, on a force with no origin or a move with no name'),
    ]
    why = 'Morgan, map review of 4 Dec 2026 (S1, S10); R-5 (4 Dec 2026)'
    for key, val, what in SET:
        r = next((r for r in range(2, ws.max_row + 1) if ws.cell(r, H['playback_id']).value == 'pw1-sicily' and ws.cell(r, H['setting']).value == key), None)
        if r is None:
            r = max(r for r in range(2, ws.max_row + 1) if ws.cell(r, H['playback_id']).value == 'pw1-sicily') + 1; ws.insert_rows(r)
        for k, v in (('playback_id', 'pw1-sicily'), ('setting', key), ('value', val), ('what it does', what), ('why', why)): ws.cell(r, H[k], v)
    print('Playback settings: camera plan (2 keyframes) and lifecycle.strict on pw1-sicily')
    wb.save(W)


if __name__ == '__main__':
    main()
