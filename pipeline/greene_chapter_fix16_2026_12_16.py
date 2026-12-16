"""HIST 340 Greene chapter, Fix 16 (Opus, 16 Dec 2026): South Carolina 1781 gets the numbered box a leg, from the chapter only.

Morgan, 15 Dec 2026, 18:44 PT: "Build an info box for all the events on the left side of the map with numbers like previous maps."
Reading f of the review 5 brief: "all the events" are the major events of each leg, as Fix 11 did for the campaign. Morgan, 16 Dec 2026, 13:56 PT,
to claude/greene-review5-fix16-proposal.md in the Project: "Yes, i approve the 31 event list".

The page is shown in views from the chapter, one view for each of its eight Summaries rows of kind leg, with Fix 11's settings (one steady pace,
2 s between numbers, the box 3 s after the last number then a 1 s fade, the next leg by itself, the pane's events). Gates III and IV are kept:
Gate III is a step of its own between legs 4 and 5 (app/player.js, Fix 16, D-320), Gate IV the step after leg 8. The page's battle file and page are
unchanged, so opened any other way it plays its legs and stops as before.
Built on Fix 15b (pull request 213): the page's routes follow period roads and Burdell's Tavern stands on the south bank, so each leg's
ground is worked out from those rows.

Run once from the repository root:
    python3 pipeline/greene_chapter_fix16_2026_12_16.py
Safe to run again: it sets the page's three display rows and writes its Chapter view lines rows afresh. Chapter sheets only: no row of any war's
sheets, and no position, method, confidence or precision_m, is touched. Each line's text comes from the event rows and the clash results already in
the data; its sources are its events' sources.
"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import data_io

S = 'Sources and notes'; CH = 'hist-340-greene'; PB = 'greene-sc-1781'
HOW = 'Proposed by Claude (Sonnet), Fix 16, 16 Dec 2026; approved as proposed by Morgan, 16 Dec 2026 (D-316)'
ALL = {'steady': True, 'pace': True, 'space_seconds': 2, 'grow_seconds': 0.9, 'ahead_seconds': 2, 'run_on': True, 'run_on_seconds': 3,
       'fade_out_seconds': 1, 'pane_events': 'In this leg', 'word': 'Leg'}   # Fix 11's, unchanged (D-267, D-268)

# (leg, text, tie, at, the event rows it is written from); numbers 1 to n inside each leg, in order of time
LINES = [
 (1, "**Ramsay's Mill**, 29 Mar: Greene resolves to carry the war into South Carolina.", 'GS-GR-01', '1781-03-29', ['GSE01']),
 (1, "**Greene marches on Camden**, 7 to 19 Apr: about 130 miles, held four days at the Pee Dee for boats.", 'route:GS-GR-02', '1781-04-07', ['GSE03']),
 (1, "**Fort Watson**, 23 Apr: Marion and Lee take it with Maham's log tower; about 120 surrender.", 'GSC01', '', ['GSE04']),
 (2, "**Hobkirk's Hill**, 25 Apr: Rawdon attacks with about 900; Greene's line gives way and the British hold the field.", 'GSC02', '', ['GSE06']),
 (2, "**Watson's column**, 7 May: about 500 to 600 evade Marion and reach Camden.", 'place:GSP01', '1781-05-07', ['GSE07']),
 (2, "**Camden evacuated**, 10 May: Rawdon leaves, burning stores, the jail and the courthouse.", 'GS-RW-03', '1781-05-10', ['GSE10']),
 (3, "**Orangeburg**, 11 May: Sumter takes the post; 15 regulars and 70 Loyalist militia are taken.", 'GSC04', '', ['GSE11']),
 (3, "**Fort Motte**, 12 May: the fortified house is set on fire; about 150 surrender.", 'GSC03', '', ['GSE09']),
 (3, "**Fort Granby**, 15 May: Lee's guns open and 340 men are paroled; Rawdon, a day's march off, turns back.", 'GSC05', '', ['GSE13', 'GSE12']),
 (3, "**Greene marches on Ninety Six**, 17 to 22 May: Granby, Motte, Orangeburg and Camden are to be levelled.", 'GS-GR-04', '1781-05-17', ['GSE14']),
 (3, "**Fort Galphin**, 21 May: Rudulph of Lee's Legion and the militia take it; 126 prisoners.", 'GSC06', '', ['GSE15']),
 (4, "**The siege of Ninety Six**, from 22 May: Greene, with about 1,000 Continentals, besieges Cruger's 550 Loyalists.", 'place:GSP08', '1781-05-22', ['GSE16']),
 (4, "**Augusta**, 5 Jun: under Maham-tower fire Browne capitulates; 334 Loyalists are captured.", 'GSC07', '', ['GSE18']),
 (4, "**Rawdon marches**, 7 Jun: about 1,700 foot and 150 horse leave Charleston to relieve Ninety Six.", 'GS-RW-06', '1781-06-07', ['GSE21']),
 (4, "**The assault on Ninety Six**, 18 Jun: the Star Fort attack fails at the ditch; Greene calls it off.", 'GSC08', '', ['GSE22']),
 (5, "**Greene lifts the siege**, 19 Jun: he crosses the Saluda and, on news of Rawdon, falls back to Tim's Ordinary.", 'route:GS-GR-06', '1781-06-19', ['GSE23']),
 (5, "**Rawdon reaches Ninety Six**, 21 Jun: he enters the town at 14:00.", 'GS-RW-07', '1781-06-21', ['GSE21']),
 (5, "**Rawdon pursues**, 24 to 25 Jun: about 2,000 follow as far as the Enoree, then turn back.", 'GS-RW-08', '1781-06-24', ['GSE24']),
 (5, "**Orangeburg**, 8 Jul: Rawdon and Stuart join; Rawdon holds the brick courthouse.", 'GS-RW-11', '1781-07-08', ['GSE27']),
 (5, "**Ninety Six evacuated**, 8 Jul: Cruger leaves with the Loyalist families for Orangeburg.", 'place:GSP08', '1781-07-08', ['GSE28']),
 (5, "**Greene offers battle**, 10 to 13 Jul: he judges the Orangeburg courthouse too strong and withdraws.", 'GS-GR-07', '1781-07-10', ['GSE29']),
 (6, "**Biggin Church**, 16 Jul: Coates's sortie is beaten back; he burns his stores and leaves Monck's Corner.", 'GSC09', '', ['GSE30']),
 (6, "**Quinby Bridge**, 17 Jul: Lee and Maham take Coates's rear guard, but the attack on him fails for want of ammunition.", 'GSC10', '', ['GSE31']),
 (7, "**The High Hills of Santee**, from 16 Jul: Greene's camp of repose, while detachments work on the British communications.", 'GS-GR-08', '1781-07-18', ['GSE32']),
 (7, "**Rawdon sails**, 21 Aug: Stuart, now in the field, camps near the mouth of the Congaree.", 'place:GSP10', '1781-08-21', ['GSE33']),
 (8, "**Greene breaks camp**, 22 Aug: he goes up the Wateree to cross at Camden, the swamps being flooded.", 'GS-GR-09', '1781-08-22', ['GSE35']),
 (8, "**Stuart falls back**, 28 Aug to 4 Sep: about 40 miles by forced marches to Eutaw Springs.", 'GS-ST-02', '1781-08-28', ['GSE36']),
 (8, "**Parker's Ferry**, 30 to 31 Aug: Marion ambushes Fraser's dragoons on the causeway, then draws off.", 'GSC11', '', ['GSE37']),
 (8, "**Burdell's Tavern**, 7 Sep: Greene camps seven miles from the Eutaws.", 'GS-GR-12', '1781-09-07', ['GSE38']),
 (8, "**Eutaw Springs**, 8 Sep: Greene attacks at dawn; the British hold the field, and both sides claim the victory.", 'GSC12', '', ['GSE39']),
 (8, "**Stuart retreats to Wantoot**, 9 Sep: Greene follows briefly, then sends Marion and Lee, who are too late.", 'GS-ST-04', '1781-09-09', ['GSE40']),
]


def ground(b):
    """Each leg's ground: where every force stands or moves during it, its clashes and the place of each numbered line, then room around it
    (10 per cent to the west and south, and a third of a degree more to the west, so a symbol and its name at the west edge stay clear of the box (Greene beside Lee at Ninety Six is drawn west of the town) and a number at the south edge clear of
    the bar; 14 and 8 per cent to the east and north for the names, as Fix 11 did). Every line with a position row as its tie has `at`: a position
    row's own moment is the day it starts, which is not the event's day (Camden evacuated, 10 May, would light before Watson's column, 7 May)."""
    legs = [x for x in b['summaries'] if x['kind'] == 'leg']; ev = {e['id']: e for e in b['events']}
    places = {p['id']: p['at'] for p in b['places']}; steps = {s['id']: s for tr in b['tracks'] for s in tr['steps']}
    clashes = {c['id']: c for c in b['clashes']}; out = []
    for i, lg in enumerate(legs, 1):
        t0, t1 = lg['from'], lg['to']; pts = []
        for tr in b['tracks']:
            for st in tr['steps']:
                if st['show'][0] <= t1 and st['show'][1] >= t0 and st.get('at'):
                    pts += [tuple(p) for p in st['at']] + [tuple(p) for p in st.get('via') or []]
        cl = [c['id'] for c in b['clashes'] if t0 <= ev[c['event']]['at'][:10] <= t1]
        pts += [tuple(clashes[c]['at']) for c in cl]
        for (leg, _, tie, _, _) in LINES:
            if leg != i: continue
            if tie.startswith('place:'): pts.append(tuple(places[tie[6:]]))
            elif tie.startswith('route:'): pts += [tuple(p) for p in steps[tie[6:]].get('via') or []]
            elif tie in steps: pts += [tuple(p) for p in steps[tie]['at']]
            elif tie in clashes: pts.append(tuple(clashes[tie]['at']))
        xs = [p[0] for p in pts]; ys = [p[1] for p in pts]; w, e, s_, n = min(xs), max(xs), min(ys), max(ys)
        dx, dy = max(e - w, 0.3), max(n - s_, 0.3)
        out.append({'fit': [round(w - 0.10 * dx - 0.35, 2), round(s_ - 0.10 * dy - 0.06, 2), round(e + 0.14 * dx + 0.06, 2), round(n + 0.08 * dy + 0.04, 2)], 'clashes': cl})
    return out


def main():
    b = json.load(open(os.path.join(ROOT, 'playbacks', PB, 'battle.json'), encoding='utf-8'))
    ev = {e['id']: e for e in b['events']}
    D = data_io.table(S, 'Chapter display')
    WHY = {'views.from': 'Fix 16, 16 Dec 2026 (D-317): from the chapter South Carolina 1781 is a page in views, one view for each of its eight legs; the standard page is unchanged',
           'views.all': "Fix 16 (D-318): Fix 11's settings (D-267, D-268): one steady pace (SR-65), 2 s between numbers (D-222), the box 3 s after the last number then a 1 s fade, the next leg by itself; the pane keeps the leg's events",
           'views.each': "Fix 16 (D-319): each leg's ground, from where the forces stand during it, its clashes and the place of each number"}
    VAL = {'views.from': 'legs', 'views.all': json.dumps(ALL), 'views.each': json.dumps(ground(b))}
    for k in ('views.from', 'views.all', 'views.each'):
        key = (CH, PB, k)
        if D.has(key): D.set(key, value=VAL[k], why=WHY[k])
        else: D.add({'chapter_id': CH, 'playback_id': PB, 'setting': k, 'value': VAL[k], 'why': WHY[k]})
    L = data_io.table(S, 'Chapter view lines')
    ci, pi = L.head.index('chapter_id'), L.head.index('playback_id')
    L.rows[:] = [r for r in L.rows if not (r[ci] == CH and r[pi] == PB)]
    n = {}
    for (leg, text, tie, at, evs) in LINES:
        n[leg] = n.get(leg, 0) + 1; src = []
        for e in evs:
            for s_ in ev[e]['sources']:
                if s_ not in src: src.append(s_)
        L.add({'chapter_id': CH, 'playback_id': PB, 'view': leg, 'order': n[leg], 'number': n[leg], 'kind': 'line', 'text': text, 'tie': tie, 'at': at,
               'source_ids': '; '.join(src), 'how written': HOW, 'notes': 'Written from ' + ', '.join(evs)})
    data_io.save(); print('Fix 16: 3 display rows, %d view lines' % len(LINES))


if __name__ == '__main__':
    main()
