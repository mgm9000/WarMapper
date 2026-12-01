"""The Pleiades places the Mediterranean reconstruction uses (road stations, Carthage's harbours, the names on the map), cut from the
Pleiades GIS data into pipeline/recon/med_ancient_places.json, so the build does not need the whole gazetteer (S186; Pleiades, CC BY 3.0:
"Sharing and remixing permitted under terms of the Creative Commons Attribution 3.0 License"). Session 2, 30 Nov 2026.

  PLEIADES_DIR=<pleiades.datasets/data/gis> python3 -I pipeline/recon/med_ancient_places_2026_11_30.py

Each place keeps its title, its representative point, Pleiades' own word on its precision, and its address. Some Pleiades points came to
Pleiades from other projects (the Barrington Atlas, DARMC, OpenStreetMap); Pleiades publishes them under CC BY.
"""
import csv, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import med_ancient as M, med_ancient_names_seed_2026_11_30 as S
csv.field_size_limit(10 ** 9)
D = os.environ.get('PLEIADES_DIR', os.path.expanduser('~/dl/pleiades/pd/data/gis'))
want = set(S.PLEIADES_IDS) | {s for r in M.ROADS for s in r[4]} | {'836358555', '458685459'}
out = {}
for r in csv.DictReader(open(os.path.join(D, 'places.csv'), encoding='utf-8-sig')):
    if r['id'] in want:
        out[r['id']] = {'title': r['title'], 'lat': round(float(r['representative_latitude']), 6), 'lon': round(float(r['representative_longitude']), 6),
                        'precision': r['location_precision'], 'uri': r['uri']}
miss = sorted(want - set(out))
assert not miss, 'not in Pleiades: %s' % miss
json.dump({'note': 'Cut from the Pleiades gazetteer (pleiades.stoa.org, CC BY 3.0), GIS data of github.com/isawnyu/pleiades.datasets, 30 Nov 2026.', 'places': dict(sorted(out.items()))},
          open(os.path.join(HERE, 'med_ancient_places.json'), 'w'), indent=0, ensure_ascii=False)
print(len(out), 'places')
