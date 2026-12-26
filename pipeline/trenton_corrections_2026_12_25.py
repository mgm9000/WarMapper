"""Trenton in four views, Prompt 5 (25 Dec 2026): the three corrections to the battle's data, the jägers' escape and the new event, as Morgan approved
the rows (claude/trenton-p2-corrections.csv; D-477, D-479, D-474). They change Trenton for every reader. Run from the repo root:

  python3 pipeline/trenton_corrections_2026_12_25.py

Then tools/export_battles.py, tools/build.py. Every value below is copied from the file's `proposed` column.
"""
import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(ROOT, 'tools'))
import data_io

RW, DAY = 'Revolutionary War', '1776-12-26 '
COUNT = {'values': 0, 'rows': set()}


def put(sheet, key, **cells):
    T = data_io.table(RW, sheet)
    assert T.has(key), '%s has no row %r' % (sheet, key)
    T.set(key, **cells); COUNT['values'] += len(cells); COUNT['rows'].add((sheet, str(key)))


# ---- Positions: the clock. se/sl start earliest/latest, ee/el end earliest/latest, sf/st shown from/to
COL = dict(se='start_earliest', sl='start_latest', ee='end_earliest', el='end_latest', sf='show_from', st='show_to')
TIMES = """
T19 : sl=08:15 ee=08:00 el=08:20 sf=08:00 st=08:10
T20 : se=08:00 sl=08:20 ee=08:15 el=08:30 sf=08:10 st=08:22:30
T21 : se=08:15 sl=08:30 ee=08:30 el=08:45 sf=08:22:30 st=08:37:30
T24 T25 T26 T57 : se=08:05 sl=08:25 ee=09:15 sf=08:15 st=09:45
T27 : se=08:05 sl=08:25 ee=08:30 el=08:50 sf=08:15 st=08:40
T28 T29 : se=08:10 sl=08:30 ee=08:40 el=09:00 sf=08:20 st=08:50
T58 T59 : se=08:40 sl=09:00 ee=09:15 sf=08:50 st=09:45
T30 : se=08:15 sl=08:35 ee=09:15 sf=08:25 st=09:45
T31 T32 T33 : se=08:00 sl=08:20 ee=08:25 el=08:40 sf=08:10 st=08:32:30
T35 : se=08:15 sl=08:35 ee=08:20 el=08:45 sf=08:24 st=08:31
T60 : se=08:20 sl=08:35 ee=08:30 el=08:50 sf=08:27:30 st=08:40
T36 : se=08:30 sl=08:50 ee=08:50 el=09:15 sf=08:40 st=09:02:30
T37 T38 : se=08:25 sl=08:40 ee=08:40 el=09:00 sf=08:32:30 st=08:50
T61 : se=08:25 sl=08:40 ee=08:45 el=09:05 sf=08:32:30 st=08:55
T39 T40 : se=08:40 sl=09:00 ee=08:50 el=09:15 sf=08:50 st=09:02:30
T41 T42 : se=08:50 sl=09:15 ee=09:00 sf=09:02:30 st=09:37:30
T43 : se=08:50 sl=09:15 ee=09:15 sf=09:02:30 st=09:45
T44 : se=08:30 sl=09:00 ee=09:00 el=09:45 sf=08:45 st=09:22:30
T45 : se=08:35 sl=09:00 ee=09:00 el=09:45 sf=08:47:30 st=09:22:30
T46 T47 : se=08:20 sl=08:40 ee=08:45 el=09:15 sf=08:30 st=09:00
T48 : se=08:25 sl=08:55 ee=09:15 sf=08:40 st=09:45
T49 : se=08:40 sl=09:00 ee=09:15 sf=08:50 st=10:00
T50 : se=08:45 sl=09:05 ee=09:00 el=09:30 sf=08:55 st=09:15
T51 : se=09:00 sl=09:30 ee=09:15 sf=09:15 st=10:00
T56 : se=08:30 sl=08:55 ee=09:15 sf=08:42:30 st=09:45
T64 : se=09:15 sl=09:45 ee=09:30 el=10:00 sf=09:30 st=09:40
T07 T14 T15 T16 : ee=08:00 el=08:20 st=08:10
T17 : ee=08:00 el=08:30 st=08:15
T10 : ee=08:15 st=08:15
T11 : ee=08:25 el=09:00 st=08:42:30
T12 : ee=08:25 st=08:25
T05 : sf=07:45 st=08:00 el=08:15
T06 : st=08:00 el=08:15
T62 : se=09:30 sf=10:00
T63 : se=10:15 sf=11:05
T22 : sl=08:11 ee=08:03 el=08:18 sf=08:03 st=08:10
T23 : se=08:03 sl=08:18 ee=08:23 el=08:38 sf=08:22 st=08:30:30
T55 : se=07:58 sl=08:18 ee=08:13 el=08:33 sf=08:08 st=08:23
T08 : el=08:13 st=08:04
T09 : el=08:18 st=08:07
T52 : se=08:08 sl=08:08 sf=08:08
T18 : el=08:25 ee=08:05 st=08:17
T34 : se=08:10 sl=08:25 ee=08:20 el=08:40 sf=08:19 st=08:28
"""


def positions():
    for line in TIMES.strip().split('\n'):
        ids, cells = line.split(' : ')
        for i in ids.split():
            put('Positions', i, **{COL[k]: DAY + v for k, v in (c.split('=') for c in cells.split())})
    put('Positions', 'T19', time_basis='08:00: Washington has the upper division at the advanced post "exactly at eight OClock" (S20). Other sources spread from shortly '
        'after 07:30 (Piel, in S21) to between 08:00 and 09:00 (Hessian court of inquiry, S273). See TC01')
    # Sullivan's one position that moves: onto the River road Erskine measured
    put('Positions', 'T55', lat='40.22587', lon='-74.77640', coord_source='map_read', source_ids='S21; S22; S36; S271', place_description='River road, at the edge of the town',
        coordinate_basis="On the River road as Robert Erskine measured it in 1779 (S271; recon road TRE76-ROAD-RIVER-S, good to about 60 m), at the point nearest the place "
        "read before from today's street map; 163 m north of West State Street. Where on that road the column stood at this moment is an estimate")


W = 'waypoints (lat, lon; ...)'
ROAD = '40.22961, -74.78427; 40.22886, -74.78273; 40.22846, -74.78022; 40.22748, -74.77878; 40.22669, -74.77828; 40.22587, -74.77640'


def routes():
    put('Routes', 'RT04', **{W: '40.26605, -74.81902; 40.25666, -74.81597; 40.25284, -74.81521; 40.25049, -74.81385; 40.24886, -74.81219; 40.24251, -74.80730; '
        '40.24011, -74.80396; 40.23578, -74.79737; 40.23352, -74.79249; 40.23223, -74.78955; 40.23179, -74.78865; ' + ROAD},
        source_ids='S21; S22; S39; S271', end=DAY + '08:08',
        notes="To 40.243 N along today's Bear Tavern Road and Sullivan Way; from there along the River road Erskine measured in 1779 (S271), which today's West State Street no longer follows.")
    put('Routes', 'RT07', **{W: '40.22587, -74.77640; 40.22549, -74.77554; 40.22239, -74.76849; 40.22186, -74.76826; 40.22052, -74.76810; 40.22030, -74.76589; '
        '40.21938, -74.76606; 40.21898, -74.76418; 40.21816, -74.76413'}, source_ids='S21; S22; S39; S271', start=DAY + '08:08', end=DAY + '08:45',
        notes='Along the River road Erskine measured in 1779 (S271) to the bend by the barracks. Which streets the column used inside the town is not settled: Stryker sends Sullivan by '
        'Front Street and St. Clair by Second Street (S21, p. 168).')
    put('Routes', 'RT11', **{W: '40.22770, -74.78340; 40.22886, -74.78273; 40.22846, -74.78022; 40.22748, -74.77878; 40.22669, -74.77828; 40.22587, -74.77640; '
        '40.22549, -74.77554; 40.22239, -74.76849; 40.22186, -74.76826; 40.22052, -74.76810; 40.21948, -74.76850; 40.21816, -74.76413'},
        source_ids='S21; S20; S271', start=DAY + '08:03', end=DAY + '08:38',
        notes="Along the River road Erskine measured in 1779 (S271) to the barracks, then to the bridge. The road to Bordentown is off the map.")
    for i, a, b in (('RT03', None, '07:45'), ('RT05', '07:45', '08:00'), ('RT06', '08:00', '08:25'), ('RT08', '08:25', '08:40'), ('RT09', '08:40', '09:00'), ('RT10', '08:50', '09:15'),
                    ('RT12', '08:15', '10:00'), ('RT13', '08:30', '11:05'), ('RT14', '09:40', None)):
        put('Routes', i, **{k: DAY + v for k, v in (('start', a), ('end', b)) if v})


def the_rest():
    for track, n in (('T-US-STCL', '6'), ('T-US-STARK', '6'), ('T-US-GLOV', '9'), ('T-US-ADVF', '12'), ('T-US-MOUL', '6')):
        put('Tracks', ('trenton', track), start_route_points=n)
    put('Tracks', ('trenton', 'T-HE-KNYPX'), starts_at=DAY + '09:15')
    ev = lambda i, **c: put('Events', i, **{k: (DAY + v if k in ('playback_at', 'time_earliest', 'time_latest') else v) for k, v in c.items()})
    ev('TE06', playback_at='08:00', time_latest='08:05')
    ev('TE07', playback_at='08:03', time_latest='08:11', summary='Three minutes later the lower column strikes the jäger picket at the Hermitage.')
    ev('TE08', playback_at='08:15', time_earliest='08:05', time_latest='08:25')
    ev('TE15', playback_at='08:23', time_earliest='08:13', time_latest='08:33')
    ev('TE09', playback_at='08:28', time_earliest='08:20', time_latest='08:40')
    ev('TE10', playback_at='08:33', time_earliest='08:25', time_latest='08:40')
    ev('TE11', playback_at='08:53', time_earliest='08:40', time_latest='09:15')
    ev('TE12', playback_at='09:05', time_earliest='09:00')
    ev('TE13', playback_at='09:20', time_earliest='09:15')
    put('Playback settings', ('trenton', 'follow.side_from.CR'), value='1776-12-26T07:15')
    put('Playback settings', ('trenton', 'formations.until'), value='1776-12-26T08:00')
    put('Playbacks', 'trenton', focus_start=DAY + '07:45', focus_end=DAY + '10:15')
    put('Phases', 'PH-T2', end=DAY + '08:00')
    put('Phases', 'PH-T3', start=DAY + '07:45', end=DAY + '08:25')
    put('Phases', 'PH-T4', start=DAY + '08:15', end=DAY + '09:45')
    put('Hypotheses', 'TC01', adopted_reading='B: 08:00, and 08:03 for Sullivan', status='Decided', decided_by='Morgan', decided_on='2026-12-24', rows='T19; T22; TE06; TE07',
        source_ids='S20; S21; S22; S34; S59; S61; S273',
        adopted_because="Washington, who was there and wrote the next day, gives eight o'clock exactly for the upper division and three minutes more for the lower (S20). "
        'The earlier times stay in the range.')
    H = data_io.table(RW, 'Hypotheses').get('TC16')
    put('Hypotheses', 'TC16', adopted_reading='A: row T11 ends at 08:42:30, some 40 minutes after the first shots', source_ids='S21; S59; S61; S273', confidence='medium',
        evidence_for=H['evidence_for'].split('\nS21 Stryker')[0] + "\nS21 Stryker, p. 163: the gunners of the Rall regiment ran for the bridge after losing their guns and got over it; "
        'pp. 172-173: when Rall, before his attack into the town, sent Lt. Piel to see whether the bridge was open, the Americans had it.',
        evidence_against=H['evidence_against'].split('\nS273 Fischer')[0] + "\nS273 Fischer, n. to the Hessian retreat: Sgt. Müller's testimony puts the attack on his guard, by about "
        "three battalions, some half an hour after Major von Dechow's visit, itself about half an hour into the fight: near 09:00.",
        adopted_because='The order is settled by two witnesses: after the guns were lost, before Rall was shot. The minute is not.')
    T = data_io.table(RW, 'Events')
    if not T.has('TE17'):
        T.add(dict(event_id='TE17', campaign_id='ARW-TP', battle_id='TREN', time_earliest=DAY + '08:25', time_latest=DAY + '08:50', name='The Princeton road is closed',
                   summary="Washington sees the Hessians making for the road to Princeton and throws Hand's riflemen and the German Battalion, of Fermoy's brigade, across it. "
                           "Stephen's brigade stands beside them.",
                   pos_ids='T29; T28', source_ids='S20; S21; S59; S273', timeline='dot', playback_at=DAY + '08:38', playback_label='Princeton road closed',
                   notes='D-474 (Morgan, 24 Dec 2026: "Yes, add it"). S20 (printed in S21, p. 218): Washington, 27 Dec, on the two units he threw in the way; S21 p. 163: both brigades '
                         'were sent up the road from the start; S59 p. 48. Time inferred from the order of events: after the regiments form east of the town (TE10), before the '
                         'counterattack (TE11).'), after='TE10')


if __name__ == '__main__':
    positions(); routes(); the_rest(); data_io.save()
    print('%d values set in %d rows, and the new event TE17' % (COUNT['values'], len(COUNT['rows'])))
