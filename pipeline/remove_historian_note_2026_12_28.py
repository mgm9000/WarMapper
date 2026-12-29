"""28 Dec 2026 (Morgan): "For all pages, Remove 'nothing has been checked by a historian'".
Takes the one sentence out of every map's About text (Playback settings) and reconstructed-map note (Reconstructions)."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'tools'))
import data_io

SENTENCE = 'Nothing here has been checked by a historian.'

def strip(s):
    return ' '.join(p.strip() for p in s.split(SENTENCE) if p.strip())

count = 0
books = sorted(b for b in os.listdir(data_io.csv_dir()))
for book in books:
    for sheet, keys, col in (('Playback settings', ('playback_id', 'setting'), 'value'),
                             ('Reconstructions', ('recon_id',), 'about')):
        p = data_io.path(book, sheet)
        if not os.path.exists(p):
            continue
        rows = data_io.read_file(p)
        head = rows[0]
        for r in rows[1:]:
            d = dict(zip(head, r))
            if SENTENCE not in d.get(col, ''):
                continue
            key = tuple(d[k] for k in keys)
            data_io.table(book, sheet).set(key if len(key) > 1 else key[0], **{col: strip(d[col])})
            count += 1
data_io.save()
print(count, 'cells changed')
