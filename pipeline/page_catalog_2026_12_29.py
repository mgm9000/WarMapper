"""29 Dec 2026, the catalog of pages (hosting plan, step 2; claude/page-catalog-prompts.md, Prompt A). Adds to every war's Playbacks sheet the
column `status` and the three a retired page fills (retired_on, retired_to, retired_to_name), with the values tools/build.py kept in typed lists
until then; and to the Revolutionary War's Campaigns sheet the column `part_of`. Run once, on the data of main at 96f6d76. The record, not to be
run again.

Morgan, 29 Dec 2026: status, "All 32 final (Recommended)"; the campaign, "Trenton should be 'Battle of Trenton' not a Campaign. Campaigns should be
defined as a series of battles and military operations to achieve a strategic end."
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'tools'))
import data_io

TO = {'retired_to': '../greene-lead-up-1780/?chapter=hist-340-greene#vw=1', 'retired_to_name': 'the lead-up to Greene\u2019s campaign, View 1'}
RETIRED = {'sc-orientation': '2026-12-20', 'greene-operational-brief': '2026-12-23'}   # SC-20; D-426
BATTLE_OF_TRENTON = ('ARW-TP', 'ARW-TL', 'ARW-TA')

for war in data_io.books()[:-1]:
    T = data_io.table(war, 'Playbacks')
    T.add_column('status', after='playback_id', required='yes', allowed='final; draft; preview; retired',
                 notes='what the page is (29 Dec 2026). final: readers are sent to it. draft: built and shown like a final page; marked so that it can be kept off www.war-mapper.com. '
                       'preview: belongs only to a chapter preview, hidden from search engines and linked only from the preview. retired: not built; a pointer stands at its address. An empty or unknown status stops the export')
    T.add_column('retired_on', after='status', type='date', notes='a retired page only: the day it was retired; the pointer at its address gives it')
    T.add_column('retired_to', after='retired_on', notes='a retired page only: where the pointer leads, as an address seen from the page\'s own folder, e.g. ../trenton/')
    T.add_column('retired_to_name', after='retired_to', notes='a retired page only: what the pointer calls that page')
    for r in T.rows:
        pb = r[0]; T.set(pb, status='retired' if pb in RETIRED else 'final')
        if pb in RETIRED: T.set(pb, retired_on=RETIRED[pb], **TO)

C = data_io.table('Revolutionary War', 'Campaigns')
C.add_column('part_of', after='name', notes='filled only where Morgan has said the row is not a campaign: what its pages are part of instead, e.g. Battle of Trenton. The catalog then gives them no campaign (29 Dec 2026)')
for c in BATTLE_OF_TRENTON: C.set(c, part_of='Battle of Trenton')
p = os.path.join(data_io.schema_dir(), 'Campaigns.csv'); rows = data_io.read_file(p)
next(r for r in rows if r[0] == 'name')[5] = ('A campaign is a series of battles and military operations to achieve a strategic end (Morgan, 29 Dec 2026). Many rows are not that yet: '
                                             'they keep one page\'s rows apart from another\'s, and some names carry working notes. For internal use: readers do not see the name')
data_io.write_file(p, rows)
print('\n'.join(os.path.relpath(f, data_io.ROOT) for f in data_io.save()))
