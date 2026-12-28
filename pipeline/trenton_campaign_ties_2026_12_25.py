"""Trenton in four views, Prompt 4 part 2 (Opus, 25 Dec 2026): the connection rule (SR-33) on the two new pages. Data only; no position moves.
Run after trenton_campaign_rows and trenton_campaign_pages:  python3 pipeline/trenton_campaign_ties_2026_12_25.py   (safe to run again)

- An event that is a change of hands on the map is tied to the Control row that records it (Newport, Burlington).
- Two forces march and met no event: each gets one, shown as a dot, on a change of hands or a held post already on record (as the Greene lead-up).
- A plain event, with no clash and no change of hands, names no force (docs/rules/history/2026-11-28-answers-storyline-loaded.md, 29 Nov 2026: "Plain events carry no ties").
- Lee's division leaves the event of his capture: he slept apart from his men and was taken some 2 km from them (the note on TL-LE-01).
"""
import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(ROOT, 'tools'))
import data_io

RW = 'Revolutionary War'
WHY = 'New so that the force is tied to an event on the map (connection rule). Claude (Opus), 25 Dec 2026, from the rows and their cited sources; Morgan has not read it.'
E, K = data_io.table(RW, 'Events'), data_io.table(RW, 'Control')

NEW = [
    dict(event_id='TLE07', campaign_id='ARW-TL', time_earliest='1776-12-23', time_latest='1776-12-23', name='Donop takes Mount Holly',
         summary="Donop drives Griffin's militia out of Mount Holly and stays there.", pos_ids='TL-DO-03', source_ids='S59; S21; S275', timeline='dot',
         notes='S59 pp. 36-37; S21 pp. 69-70; S275 p. 38. ' + WHY),
    dict(event_id='TAE09', campaign_id='ARW-TA', time_earliest='1776-12-28 14:00', time_latest='1776-12-28 14:00', name='Donop reaches Princeton',
         summary="Donop's Hessians, back from Mount Holly by Crosswicks and Allentown, join Leslie at Princeton.", pos_ids='TA-DO-04; TA-LS-01', source_ids='S21; S275; S59', timeline='dot',
         notes='S21 p. 238; S275 p. 44; S59 p. 30 (Leslie). ' + WHY)]
for r in NEW:
    if E.has(r['event_id']): E.set(r['event_id'], **{k: v for k, v in r.items() if k != 'event_id'})
    else: E.add(r)
for e in ('TLE02', 'TLE05', 'TAE01', 'TAE03', 'TAE04', 'TAE06', 'TAE08'): E.set(e, pos_ids='')
for c, e in (('TLF02', 'TLE03'), ('TLF10', 'TLE07'), ('TAF08', 'TAE02'), ('TAF04', 'TAE09')): K.set(c, event_id=e)
data_io.save(); print('ties written')

# SR-73: Leslie's was a brigade of foot; the dragoons were with it, not of it (S21 p. 430; S273 PDF 229). The name says what it was, the note what was with it.
data_io.table(RW, 'Units').set('TL-LS', unit_name="Leslie's brigade (2nd British brigade)",
    notes='Two battalions of light infantry and a regiment of light dragoons lay with it (S273 PDF 229). A brigade of foot: S21 p. 430.')
data_io.save(); print('Leslie named')
