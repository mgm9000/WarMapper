"""R-4 of Morgan's map review (4 Dec 2026): routes that follow the ground. Safe to run any number of times.

  ITINERE=<itinere_roads.geojson> python3 pipeline/punic_r4_routes_2026_12_04.py

1. Morgan approved the method on the sample (4 Dec 2026, 13:44 PT: "I approve the method"), the two Routes columns route_method and
   route_basis, and the S5 reading "per your recommendation": Valerius and Otacilius march from Messana to Hadranum in 263 BCE by the coast
   road to Catana and round the south of Etna (Itiner-e's roads), with the way up the Alcantara valley round the north of Etna as a dagger.
   That dagger is Hypotheses row PWH-123 (written here, found by id).
2. The method (pipeline/route_infer.py) is run on every Chapter 1 campaign route (PUN1-A, PUN1-C, PUN1-E, PUN1-F). Rows of a battle
   (battle_id set: the Aegates squadrons) are hand-drawn courses and are left alone.
"""
import os, subprocess, sys
import openpyxl

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
WB = os.path.join(ROOT, 'data', 'WarMapper battle data', 'Punic Wars.xlsx')

PWH_123 = {
    'hypothesis_id': 'PWH-123', 'battle_id': None,
    'question': 'By which way did Valerius and Otacilius march from Messana to Hadranum in 263 BCE?',
    'reading_a': 'a) along the coast road to Catana, then inland round the south of Etna by the road to Hybla and Hadranum (Itiner-e\'s roads of '
                 'about 150 CE: Katane-Zancle Messana, Barrington 47; Enna-Katane and Centuripae-Hybla Gereatis, Morton 2014), about 131 km',
    'reading_b': 'b) along the coast to Naxos, then up the Alcantara valley round the north of Etna by Randazzo and Bronte, about 109 km (the relief; '
                 'no road in Itiner-e). Hadranum is then the first town reached, as Diodorus 23.4.1 has it taken first, and Catana, whose envoys '
                 'came only while Centuripa was besieged (Lazenby p. 52), is not passed',
    'evidence_for': 'No source gives the way. Diodorus 23.4.1 gives the order: Hadranum taken by storm, Centuripa besieged, the embassies, the '
                    'advance on Syracuse; Lazenby pp. 51-52 follows it and adds Catana among the cities that sent envoys (Pliny NH 7.214, '
                    'Eutropius 2.19.1). Polybius 1.16.2-3 and Goldsworthy p. 73 name no towns.',
    'evidence_against': 'a) passes Catana and Hiero\'s Tauromenium before Hadranum; b) has no road on record and climbs about 1,000 m.',
    'adopted_reading': 'a) the roads by Catana; b) as a dagger in the Alcantara valley',
    'adopted_because': 'Morgan, 4 Dec 2026 (R-4): "Per your recommendation". The route method (SR-56) follows the roads of record where '
                       'no source gives the way; neither reading is in a source.',
    'confidence': 'low', 'status': 'Decided', 'decided_by': 'Morgan', 'decided_on': '2026-12-04', 'reviewed_on': '2026-12-04',
    'rows': 'RPW-M1a-V263-02; M1a-V263-01; M1a-V263-02', 'source_ids': 'S196; S215; S214; S199; S198',
    'next_step': 'Decided. Zonaras 8.9 not read on the page (cited through Lazenby).',
    'history': 'Proposed by R-4 (Opus 5.5, 4 Dec 2026) with the route sample; decided by Morgan the same day.',
    'alt_playback': 'pw1-sicily', 'alt_kind': 'route', 'alt_side': None,
    'alt_readings': 'By the Alcantara valley, north of Etna: 38.19225, 15.55663; 37.85, 15.27; 37.90, 15.137; 37.876, 14.95; 37.66197, 14.83337 @ 37.895, 15.06',
    'alt_from': '-0262-04-15', 'alt_to': '-0262-07-01',
}


def hypothesis():
    wb = openpyxl.load_workbook(WB); ws = wb['Hypotheses']; C = {c.value: i + 1 for i, c in enumerate(ws[1])}
    at = next((i for i in range(2, ws.max_row + 1) if ws.cell(i, 1).value == PWH_123['hypothesis_id']), None)
    if at is None: at = ws.max_row + 1
    for k, v in PWH_123.items(): ws.cell(at, C[k], v)
    wb.save(WB); print('Hypotheses: PWH-123 at row %d' % at)


if __name__ == '__main__':
    hypothesis()
    subprocess.check_call([sys.executable, os.path.join(HERE, 'route_infer.py'), '--campaigns', 'PUN1-A,PUN1-C,PUN1-E,PUN1-F', '--skip-battles',
                           '--out', os.path.join(os.environ.get('TMPDIR', '/tmp'), 'route_infer_chapter1.json'), '--write'])
