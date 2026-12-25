"""D-423 (b), 24 Dec 2026: Guilford's retreat a little slower, so that at 1920x1080 nothing moves over 8 px a frame (Fix 19's limit):
from 15:33 at 2.2 minutes a second (was 2.4; with the wider "Dragoon" boxes of pull request 242 the Legion infantry moved 8.3 px),
from 15:50 at 1.9 (was 2; Greene's figure moved 8.1 px), from 15:57 at 1.35 (was 1.5; the Legion infantry 8.7). Safe to run twice."""
import json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import data_io

T = data_io.table('Sources and notes', 'Chapter display')
key = ('hist-340-greene', 'guilford-courthouse', 'views.pace')
pace = json.loads(T.get(key, 'value'))
for at, was, now in (('1781-03-15T15:33', 2.4, 2.2), ('1781-03-15T15:50', 2, 1.9), ('1781-03-15T15:57', 1.5, 1.35)):
    row = [p for p in pace if p['from'] == at]
    assert len(row) == 1 and row[0]['rate'] in (was, now), (at, row)
    row[0]['rate'] = now
why = T.get(key, 'why')
if 'D-423' not in why: why += '; D-423, 24 Dec 2026: from 15:33 at 2.2 (was 2.4), from 15:50 at 1.9 (was 2) and from 15:57 at 1.35 (was 1.5), for the same 8 px limit at 1920x1080'
T.set(key, value=json.dumps(pace), why=why)
data_io.save()
