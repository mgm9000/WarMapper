"""29 Dec 2026, Morgan's three answers on the page catalog (claude/page-catalog-outcome.md): 1. "Yes. they should see Battle of Trenton"; 2. the campaigns
proposed there: "Yes"; 3. may a page belong to more than one campaign: "Yes". Run once, after pipeline/page_catalog_2026_12_29.py. The record, not to be run again.

- Playbacks gains `campaigns`: the campaigns a page belongs to, by Morgan's definition, the main one first. `campaign_id` stays what it was: how the exporter keeps one page's rows
  apart from another's. The Campaigns column `part_of`, put in hours earlier for Trenton alone, is no longer needed: Trenton's pages name no campaign.
- The campaigns that had no row get one on Campaigns; two names lose their working notes, which go to `notes`.
- "Battle of Trenton" is the title of the chapter and of its two pages in views, on the page, in the browser's tab and in the date box.
Two things Morgan's list did not settle, for him to look at. "Hannibal's invasion of Italy" was proposed as 218 to 216 BCE; pages to 207 belong to it too, and the data has Hannibal
recalled in 203, so it is named 218 to 203. And the long war's page shows seven events of the war in Sicily, 214 to 211, so a campaign is added for that.
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'tools'))
import data_io

DEF = 'A campaign by Morgan\'s definition (29 Dec 2026), named by the pages on Playbacks `campaigns`. No position or event row belongs to it.'
NEW = [('Revolutionary War', 'ARW', [('ARW-GREENE', 'Greene\'s southern campaign, 1780 to 1781', '')]),
       ('Punic Wars', 'PUN', [('PUN1-SICILY', 'The war for Sicily, 264 to 241 BCE', ''), ('PUN1-AFRICA', 'The Roman invasion of Africa, 256 to 255 BCE', ''),
                              ('PUN2-ITALY', 'Hannibal\'s invasion of Italy, 218 to 203 BCE', ' Proposed to Morgan as 218 to 216; 203 is the year the data has Hannibal recalled (page pw2-africa).'),
                              ('PUN2-SPAIN', 'The Roman campaign in Spain', ''), ('PUN2-SICILY', 'The war in Sicily, 214 to 210 BCE', ' Added for the page pw2-the-long-war, 29 Dec 2026: Morgan to look at. The years are those of the data\'s events, from Leontini to Agrigentum.'),
                              ('PUN2-HASDRUBAL', 'Hasdrubal\'s march to Italy, 207 BCE', ''), ('PUN2-SCIPIO-AFRICA', 'Scipio\'s invasion of Africa', ''),
                              ('PUN3-CARTHAGE', 'The campaign against Carthage, 149 to 146 BCE', '')])]
PAGES = {'ARW-GREENE': 'greene-lead-up-1780 cowpens greene-carolina-campaign guilford-courthouse greene-sc-1781', 'ACW-GETT': 'gettysburg', 'WW1-FL14': 'ypres', 'PHW-LUZ99': 'manila luzon1899',
         'PUN1-SICILY': 'pw1-sicily mylae pw1-fleets pw1-lilybaeum aegates', 'PUN1-AFRICA': 'ecnomus pw1-africa', 'PUN2-ITALY': 'pw2-hannibal-march trebia trasimene pw2-italy-217-216 cannae',
         'PUN2-SPAIN': 'pw2-spain-217', 'PUN2-HASDRUBAL': 'metaurus', 'PUN2-SCIPIO-AFRICA': 'zama', 'PUN3-CARTHAGE': 'pw3-war-declared carthage-siege'}
MORE = {'pw2-the-long-war': 'PUN2-ITALY; PUN2-SICILY; PUN2-SPAIN', 'pw2-spain-and-italy': 'PUN2-SPAIN; PUN2-ITALY; PUN2-HASDRUBAL', 'pw2-africa': 'PUN2-SPAIN; PUN2-SCIPIO-AFRICA'}
RENAME = {('World War I', 'WW1-FL14'): ('Flanders, October to November 1914', 'The end of the "Race to the Sea".'), ('Philippine War', 'PHW-LUZ99'): ('Luzon campaign of 1899', 'Central and northern Luzon.')}
TITLE = 'Battle of Trenton'

for book, war, rows in NEW:
    C = data_io.table(book, 'Campaigns')
    for cid, name, more in rows: C.add({'campaign_id': cid, 'war_id': war, 'name': name, 'notes': DEF + more})
for (book, cid), (name, note) in RENAME.items():
    C = data_io.table(book, 'Campaigns'); C.set(cid, name=name, notes=(note + ' ' + C.get(cid, 'notes')).strip())
C = data_io.table('Revolutionary War', 'Campaigns'); i = C.head.index('part_of')
for r in [C.head] + C.rows: del r[i]
p = os.path.join(data_io.schema_dir(), 'Campaigns.csv'); rows = [r for r in data_io.read_file(p) if r[0] != 'part_of']
next(r for r in rows if r[0] == 'name')[5] = ('A campaign is a series of battles and military operations to achieve a strategic end (Morgan, 29 Dec 2026). The campaigns by that definition are the rows that Playbacks `campaigns` names. '
                                             'The other rows only keep one page\'s rows apart from another\'s; readers do not see their names, and some carry working notes')
data_io.write_file(p, rows); data_io._schema.clear()

of = {pb: cid for cid, pbs in PAGES.items() for pb in pbs.split()}; of.update(MORE)
for book in data_io.books()[:-1]:
    T = data_io.table(book, 'Playbacks')
    T.add_column('campaigns', after='campaign_id', points_to='Campaigns.campaign_id (list)',
                 notes='the campaigns the page belongs to, by Morgan\'s definition (schema/Campaigns.csv, name), the main one first; empty if none. campaign_id is not this: it says which rows of the data are the page\'s')
    for r in T.rows:
        if r[0] in of: T.set(r[0], campaigns=of.pop(r[0]))
assert not of, of

T = data_io.table('Revolutionary War', 'Playbacks'); S = data_io.table('Revolutionary War', 'Playback settings')
for pb in ('trenton-lead-up-1776', 'trenton-aftermath-1777'):
    T.set(pb, title=TITLE); S.set((pb, 'page_title'), value=TITLE); S.set((pb, 'clock_title'), value=TITLE)
data_io.table(data_io.SHARED, 'Chapters').set('trenton-campaign', title=TITLE)
print('\n'.join(os.path.relpath(f, data_io.ROOT) for f in data_io.save()))
