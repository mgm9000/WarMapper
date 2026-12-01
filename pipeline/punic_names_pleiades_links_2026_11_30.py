"""The Wikidata and GeoNames ids of the places in the Punic Wars names index, read from each place's Pleiades record (S186, CC BY 3.0).

Wikidata itself (query.wikidata.org, www.wikidata.org) is not reachable from the workspace, but every Pleiades place record lists its links
to Wikidata and GeoNames among its references. This script reads the record of each Pleiades id the index uses, from the Pleiades
datasets on GitHub (github.com/isawnyu/pleiades.datasets, data/json/<d>/<d>/<d>/<d>/<id>.json), and keeps the ids, the title, the
description, the representative point and the Barrington Atlas directory note (the modern name the atlas gives). A place whose record is
not in the JSON tree is read from the datasets' places.csv instead (point and title only). Writes pipeline/punic_names_pleiades_links.json.

Run: python3 pipeline/punic_names_pleiades_links_2026_11_30.py   (30 Nov 2026; network)
"""
import json, os, re, sys, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import punic_names_data_2026_11_30 as D

OUT = os.path.join(HERE, 'punic_names_pleiades_links.json')
RAW = 'https://raw.githubusercontent.com/isawnyu/pleiades.datasets/main/data/json/%s/%s.json'
CSV = 'https://raw.githubusercontent.com/isawnyu/pleiades.datasets/main/data/gis/places.csv'


def ids():
    out = set()
    for row in D.PLACES:
        if isinstance(row[2], str): out.add(row[2])
    for row in D.AREAS:
        if isinstance(row[2], str): out.add(row[2])
    return sorted(out)


def fetch(pid):
    path = '/'.join(pid[:4]) if len(pid) >= 4 else '/'.join(pid)
    with urllib.request.urlopen(RAW % (path, pid), timeout=60) as r: return json.load(r)


def links(rec):
    wd = gn = None
    for ref in rec.get('references', []):
        u = ref.get('accessURI') or ''
        m = re.search(r'wikidata\.org/(?:wiki|entity)/(Q\d+)', u)
        if m and not wd: wd = m.group(1)
        m = re.search(r'geonames\.org/(\d+)', u)
        if m and not gn: gn = m.group(1)
    det = re.sub('<[^>]+>', ' ', rec.get('details') or '')
    batl = re.search(r'Barrington Atlas Directory notes:\s*([^<\n]+)', det)
    rp = rec.get('reprPoint') or [None, None]
    return {'title': rec.get('title'), 'lat': rp[1], 'lon': rp[0], 'wikidata': wd, 'geonames': gn, 'description': rec.get('description'),
            'batlas_note': batl.group(1).strip() if batl else None}


_CSV = {}
def from_csv(pid):
    if not _CSV:
        import csv, io
        csv.field_size_limit(10 ** 9)
        with urllib.request.urlopen(CSV, timeout=300) as r: text = r.read().decode('utf-8-sig')
        for row in csv.DictReader(io.StringIO(text)): _CSV[row['id']] = row
    row = _CSV[pid]
    f = lambda v: float(v) if v not in ('', None) else None
    return {'title': row['title'], 'lat': f(row['representative_latitude']), 'lon': f(row['representative_longitude']), 'wikidata': None, 'geonames': None,
            'description': row.get('description'), 'batlas_note': None, 'from': 'places.csv'}


def main():
    have = json.load(open(OUT)) if os.path.exists(OUT) else {}
    for pid in ids():
        if pid in have and 'lat' in have[pid]: continue
        try: have[pid] = links(fetch(pid))
        except Exception as e:
            try: have[pid] = from_csv(pid)
            except Exception as e2: have[pid] = {'error': '%s; %s' % (str(e)[:80], str(e2)[:80])}
        print(pid, have[pid].get('title'), have[pid].get('wikidata'), have[pid].get('geonames'), have[pid].get('error', ''))
    json.dump({k: have[k] for k in sorted(have)}, open(OUT, 'w'), indent=1, ensure_ascii=False)


if __name__ == '__main__':
    main()
