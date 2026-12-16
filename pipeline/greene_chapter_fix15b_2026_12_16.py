"""Fix 15b of Morgan's fifth review of the Greene chapter (16 Dec 2026): the other two Greene pages follow period roads.

  python3 pipeline/greene_chapter_fix15b_2026_12_16.py sc          # greene-sc-1781: a dry run, prints each route
  python3 pipeline/greene_chapter_fix15b_2026_12_16.py sc --write  # moves two places, exports, then writes the 34 Routes rows
  python3 pipeline/greene_chapter_fix15b_2026_12_16.py leadup [--write]    # greene-lead-up-1780: 15 Routes rows
then the export, the build and the checks.

Morgan, 16 Dec 2026, 13:32 PT, "Yes" to each: (1) load the 34 routes of greene-sc-1781; (2) move Laurens's plantation and Burdell's Tavern to
the south bank of the Santee; (3) the lead-up's 15 routes afterwards. Proposal: claude/greene-review5-fix15b-proposal.md.

THE TWO PLACES. Johnson (S182): Greene "moved slowly down the south bank" from Howell's Ferry (p. 217); Laurens's plantation was seventeen miles
above the enemy (p. 218), Burdell's Tavern on the Congaree road, seven miles from the Eutaws (p. 219). The rows had measured those miles on the
straight line from Eutaw Springs to Motte's, which lies over the river. Here they are measured along the inferred road between the two, with the
Santee a barrier (PLACES below, worked out by places()). Still inferred, low; the precisions (5 and 8 km) are unchanged.

Not touched: every other Positions row, and Tracks, Units, Events, Clashes and Control. Leslie's move from the bar to Charleston is by water and
keeps its line. Safe to run any number of times.
"""
import os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(ROOT, 'tools'))
import route_infer_period as P
from route_infer_period import ri, km

TAG = 'Fix 15b (16 Dec 2026)'
EUTAW, MOTTE = [-80.29917, 33.40833], [-80.6925, 33.73917]
PLACES = {'Burdell': (7, [-80.4019, 33.4146]), 'Laurens': (17, [-80.51, 33.5119])}      # miles from Eutaw Springs along the road; the point
ROWS = {'GS-GR-11B': 'Laurens', 'GS-MA-07': 'Laurens', 'GS-GR-12': 'Burdell', 'GS-GR-14': 'Burdell'}
BASIS = {'Laurens': "Johnson and McCrady: Henry Laurens's plantation, seventeen miles above the enemy (S182 p. 218; S132 p. 440); Greene came down the south bank (S182 p. 217). "
                    "Drawn seventeen miles (27.4 km) from Eutaw Springs along the inferred road to Motte's on the south bank (pipeline/route_infer_period.py); the plantation is not placed",
         'Burdell': "Johnson: Burdell's Tavern, on the Congaree road, seven miles from the Eutaws (S182 p. 219); Greene came down the south bank (p. 217). "
                    "Drawn seven miles (11.3 km) from Eutaw Springs along the inferred road to Motte's on the south bank (pipeline/route_infer_period.py); the tavern is not placed"}


def places():
    ri.RECON = os.path.join(ROOT, 'data', 'recon', 'sc-1775.geojson')
    line = P.ground_path(P.Period(ri.RECON), ri.Recon(), EUTAW, MOTTE, (), {'cross': [('SC75-RIV-SANTEE', None)]})[0]['line']; out = {}
    for name, (mi, _) in PLACES.items():
        left = mi * 1.609344
        for a, b in zip(line, line[1:]):
            d = km(a, b)
            if d >= left: out[name] = [round(a[i] + (b[i] - a[i]) * left / d, 4) for i in (0, 1)]; break
            left -= d
    return out


def sc(write):
    got = places(); assert got == {k: v[1] for k, v in PLACES.items()}, got
    if write:
        import data_io
        T = data_io.table('Revolutionary War', 'Positions')
        for rid, name in ROWS.items():
            was = T.get(rid)['review_status']; add = '; moved to the south bank of the Santee by Fix 15b (Opus), 16 Dec 2026, at Morgan\'s yes'
            T.set(rid, lat=repr(got[name][1]), lon=repr(got[name][0]), coordinate_basis=BASIS[name], review_status=was if add in was else was + add)
        data_io.save(); subprocess.run([sys.executable, os.path.join(ROOT, 'tools', 'export_battles.py')], check=True, stdout=subprocess.DEVNULL)      # the routes start from the exported points
    P.main(['--playback', 'greene-sc-1781', '--tag', TAG] + (['--write'] if write else []))


def leadup(write):
    north = 'GL-GR-01:GL-GR-02,GL-GR-05:GL-GR-06'; w = ['--write'] if write else []      # north of the Carolinas: the seaboard map's post roads and rivers
    P.main(['--playback', 'greene-lead-up-1780', '--tag', TAG, '--recon', 'seaboard-1776', '--only', north] + w)
    P.main(['--playback', 'greene-lead-up-1780', '--tag', TAG, '--skip', north + ',GL-LE-02:GL-LE-03'] + w)


if __name__ == '__main__':
    {'sc': sc, 'leadup': leadup}[sys.argv[1]]('--write' in sys.argv[2:])
