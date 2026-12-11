"""HIST 340 Greene preview, Session 5 (Sonnet, 11 Dec 2026): load the settled rows of Sessions 3 and 4 into the master CSV files.

Written against tools/data_io.py (SR-23, D-124). Run once from the repository root:  python3 pipeline/greene_session5_load_2026_12_11.py
It reads the rows from pipeline/greene_session5_rows/ (copies of the Session 3 and 4 files in the WarMapper Project, claude/greene-chapter-session*.csv),
changes nothing it has already changed, and stops if an id is taken.

WHAT IT LOADS (all rows only: no column, schema line or setting is added)
  Sources and notes / Sources            S244 to S253 (the four known from snippets were fetched 11 Dec: notes say what was read)
  Sources and notes / Objectives         GOB-US1 to GOB-CR4 (9)
  Sources and notes / Chapter boxes      GB-A, GB-B, GB-C (the three big opening boxes)
  Sources and notes / Chapter gates      GRG0, GRG1, GRG2
  Sources and notes / Chapter plans      GRP0-US/CR, GRP1-US/CR, GRP2-US/CR
  Sources and notes / Objective status   the rows of Gates 0, I and II
  Revolutionary War / Hypotheses         GRH01 to GRH26 (GRH15 as settled in Session 4)
  Revolutionary War / Campaigns          ARW-GR1 (the 1781 page's campaign; no playback yet)
  Revolutionary War / Events             GSE01 to GSE40 (D-128, approved by Morgan 11 Dec 2026)

WHAT IT HOLDS BACK (and why), listed in HELD below
  Gates III and IV (GRG3, GRG4), their plans and status rows: a gate must name a playback that exists (Chapter gates.playback_id points to
  Playbacks), and greene-sc-1781 has no row yet, because nobody has placed Phases III and IV on the ground (units, positions, routes,
  clashes). That is the Opus step (project rule 1 and 5). The rows stay in pipeline/greene_session5_rows/ and load with the playback.
  The journey, concept and forces rows of Session 3: they need the Positions column `intent` (a change to the data layout: Opus) and
  coordinates from a gazetteer for West Point, Preakness, Head of Elk and Mount Vernon.
  The three 1780 N.C. clashes and Hammond's Store's date: Session 7 list (D-129); they would change sc-orientation.

Every text it writes says "Draft" in `how written`: Morgan has not read it on the page (D-09).
For the quotation check, GAPS below lists every text with a quotation as (id, text); run
  python3 pipeline/checks/quote_check.py greene_session5_load_2026_12_11 --pdf G=<gp6>:52 J=<johnson>:15 C=<cc>:14 --ids G=S244 J=S182 C=S148
"""
import csv, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), 'tools'))
ROWS = os.path.join(HERE, 'greene_session5_rows')
WHEN = 'Session 5 (Sonnet), 11 Dec 2026'
DRAFT = 'Draft: Morgan has not read it on the page.'
OLD = 'Proposed, Session 3 (Opus), 10 Dec 2026; not loaded'
NEW = 'Draft. Written in Session 3 (Opus), 10 Dec 2026, and loaded in %s; Morgan has not read it on the page' % WHEN

# Two quotations in Session 3's text were not Greene's own words. The words "starving with cold and hunger, without tents and camp equipage"
# are Gates's, in an extract of his letter to the Board of War that Greene enclosed on 7 Dec (S244 p. 543). Greene's own words for the same
# fact are in his letter to Jefferson of 6 Dec, "starving with Cold and Hunger" (S244 p. 530). Found by quote_check.py and read on the page, 11 Dec.
FIX = {
    ('GB-C', 'text'): ('At Charlotte on 2 Dec he found the troops "starving with cold and hunger, without tents and camp equipage." The militia',
                       'At Charlotte on 2 Dec he found the troops "starving with Cold and Hunger," he told Jefferson on 6 Dec. The militia'),
    ('GOS-0-US2', 'why'): ('Troops "starving with cold and hunger"; the country', 'Troops "starving with Cold and Hunger" (Greene to Jefferson, 6 Dec); the country'),
}
FIXED_NOTE = (' Quotation changed %s: Session 3 gave "starving with cold and hunger, without tents and camp equipage" as Greene\'s words, but they are Gates\'s, '
              'in the extract Greene enclosed on 7 Dec (S244 p. 543). The quoted words are now Greene\'s own, from his letter to Jefferson of 6 Dec (S244 p. 530). Morgan to confirm.' % '11 Dec 2026 (Session 5)')

HELD = {
    'gates': ['GRG3', 'GRG4'],
    'plans': ['GRP3-US', 'GRP3-CR', 'GRP4-US'],
    'status_prefix': ['GOS-3-', 'GOS-4-'],
}


def rows(name):
    with open(os.path.join(ROWS, name), encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f))


def how(r, key='how written'):
    return (r.get(key) or '').replace(OLD, NEW) if OLD in (r.get(key) or '') else (r.get(key) or '')


def fix(r, idcol, add_pages):
    for (i, col), (a, b) in FIX.items():
        if r[idcol] == i:
            assert a in r[col], (i, col)
            r[col] = r[col].replace(a, b); r['source_ids'] = r['source_ids'] + '; ' + add_pages; r['how written'] = r['how written'].rstrip('. ') + '.' + FIXED_NOTE


def bare(r, *cols):
    """The chapter file takes bare source ids ('S148; S244'): the exporter splits these cells at ; and ,. Session 3 wrote the pages into them
    ('S148 pp. 70-74, 123'), so the pages move to `how written` (every date, quotation and figure keeps its page, SR-19) and the cell keeps the ids."""
    kept = []
    for c in cols:
        v = r.get(c) or ''
        ids = []
        for m in re.finditer(r'(?<![A-Za-z0-9-])S\d{1,3}(?![0-9A-Za-z])', v):
            if m.group(0) not in ids: ids.append(m.group(0))
        if v and v != '; '.join(ids): kept.append('%s: %s' % ('Pages' if c == 'source_ids' else 'Verdict pages', v))
        r[c] = '; '.join(ids)
    if kept: r['how written'] = ((r.get('how written') or '').rstrip('. ') + '. ' if r.get('how written') else '') + ' '.join(kept) + '.'


# ---- the Session 4 events: short names and the leg each belongs to (the legs are drafted in s5-leg-drafts, not loaded)
NAMES = {
    'GSE01': "Greene resolves to carry the war into South Carolina", 'GSE02': "Lee's Legion goes to join Marion", 'GSE03': "Greene marches on Camden",
    'GSE04': "Fort Watson surrenders", 'GSE05': "Greene at Hobkirk's Hill", 'GSE06': "Hobkirk's Hill", 'GSE07': "Watson's column reaches Camden",
    'GSE08': "Greene west of the Wateree; the Colonel's Creek standoff", 'GSE09': "Fort Motte falls", 'GSE10': "Camden evacuated",
    'GSE11': "Orangeburg falls", 'GSE12': "Rawdon crosses the Santee and falls back", 'GSE13': "Fort Granby falls", 'GSE14': "Greene marches on Ninety Six",
    'GSE15': "Fort Galphin falls", 'GSE16': "Siege of Ninety Six", 'GSE17': "Fort Grierson (Augusta)", 'GSE18': "Augusta falls (Fort Cornwallis)",
    'GSE19': "A fleet from Cork reaches the Charleston bar", 'GSE20': "Georgetown evacuated", 'GSE21': "Rawdon marches to Ninety Six",
    'GSE22': "The assault on Ninety Six", 'GSE23': "Greene lifts the siege and withdraws", 'GSE24': "Rawdon pursues to the Enoree",
    'GSE25': "Rawdon marches for the Congarees", 'GSE26': "Eggleston takes a foraging party", 'GSE27': "Rawdon and Stuart join at Orangeburg",
    'GSE28': "Ninety Six evacuated", 'GSE29': "Greene offers battle before Orangeburg", 'GSE30': "Sumter's raid to the lowcountry; Biggin Church",
    'GSE31': "Quinby Bridge", 'GSE32': "Camp of repose on the High Hills of Santee", 'GSE33': "Rawdon sails; Stuart moves to the Congaree",
    'GSE34': "Georgetown burned", 'GSE35': "Greene breaks camp for the Congaree", 'GSE36': "Stuart falls back to Eutaw Springs",
    'GSE37': "Parker's Ferry", 'GSE38': "Greene marches to Burdell's Tavern", 'GSE39': "Eutaw Springs", 'GSE40': "Stuart retreats to Wantoot",
}
MINOR = {'GSE08', 'GSE17', 'GSE26', 'GSE34'}      # D-128 (2): left off the main path
RESULT = {'US': 'American', 'CR': 'British'}


def event_rows():
    out = []
    for r in rows('s4-events.csv'):
        i = r['event_id']
        date_to = r['date_to'] if len(r['date_to']) == 10 and '?' not in r['date_to'] else ''
        parts = ['Phase %s.' % r['phase']]
        parts.append('Main path: %s.' % ('no, off the main path (D-128 (2), Morgan, 11 Dec 2026)' if i in MINOR else r['main_path']))
        if r['won_by']:
            res = RESULT.get(r['won_by'].split()[0], r['won_by'])
            parts.append('Won by: %s.' % (r['won_by'] if i != 'GSE39' else 'the British (a tactical victory, D-128 (1), Morgan, 11 Dec 2026)'))
        if r['captured']: parts.append('Taken or changed: %s.' % r['captured'].rstrip('.'))
        if r['dagger']: parts.append('Dagger: sources disagree (%s).' % r['hypothesis_id'])
        elif r['hypothesis_id']: parts.append('See %s.' % r['hypothesis_id'])
        if i == 'GSE39': parts.append("The box carries Greene's own claim of 'a complete victory' (McCrady quotes it; not yet checked on Founders Online) beside Coakley and Conn's reading.")
        if r['second_source']: parts.append('Second source: %s.' % r['second_source'].rstrip('.'))
        if r['notes']: parts.append(r['notes'].rstrip('.') + '.')
        if i == 'GSE28': parts.append('Latest date left blank: the arrival at Orangeburg is not dated in any source read.')
        parts.append('Loaded %s from claude/greene-chapter-session4-events.csv; list approved by Morgan 11 Dec 2026 (D-128). Draft: placed on no map yet.' % WHEN)
        summary = r['what'] + ((' Replaces %s.' % r['was']) if r['was'] else '')
        out.append({'event_id': i, 'campaign_id': 'ARW-GR1', 'time_earliest': r['date_from'], 'time_latest': date_to, 'name': NAMES[i],
                    'summary': summary, 'source_ids': r['sources'], 'timeline': 'name', 'notes': ' '.join(parts)})
    return out


# ---- the texts that hold a quotation, for quote_check.py (id, text)
def _texts():
    t = []
    for name, idc, cols in (('s3-chapter-boxes.csv', 'box_id', ('text',)), ('s3-objectives.csv', 'objective_id', ('text', 'notes')),
                            ('s3-objective-status.csv', 'status_id', ('why',)), ('s3-chapter-plans.csv', 'plan_id', ('text', 'basis')),
                            ('s3-chapter-gates.csv', 'gate_id', ('text', 'verdict_why', 'bridge')), ('s4-events.csv', 'event_id', ('what', 'notes', 'captured'))):
        for r in rows(name):
            for (i, col), (a, b) in FIX.items():
                if r.get(idc) == i: r[col] = r[col].replace(a, b)
            t.append((r[idc],) + tuple(r[c] for c in cols))
    return t


GAPS = _texts()


def main():
    import data_io
    H = lambda cond, why: None if cond else sys.exit('stopped: ' + why)
    load = {}

    # Sources
    T = data_io.table('Sources and notes', 'Sources')
    fetched = {
        'S250': ('yes (fetched 11 Dec 2026, Session 5)', 'Fetched 11 Dec 2026: Rochambeau arrived off Newport on 11 Jul 1780 with an army of 450 officers and 5,300 men; Ternay sailed from Brest on 2 May with seven ships of the line, two frigates and two smaller warships, and 32 transports. (The page calls him the chevalier de Ternay.)'),
        'S251': ('yes (fetched 11 Dec 2026, Session 5; the page shows no printed page)', "Fetched 11 Dec 2026: Heath names seven sail of the line (two of 74 guns, one of 80, four of 64) and puts the force at about 5,000 land troops and 1,000 marines. The Founders page gives no printed page number for the letter."),
        'S252': ('partly (11 Dec 2026)', 'Marker O-3 (Ramsour\'s Mill) essay fetched 11 Dec 2026: 20 Jun 1780, Patriot militia under Col. Francis Locke beat Loyalists under Maj. John Moore, 400 yards west of the marker on US 321 in Lincolnton. L-18 (Charlotte) and L-94 (Wahab\'s Plantation) still known from search snippets only: fetch before the Session 7 clashes are loaded. Snippets: L-18: Charlotte taken after a fight with Davie\'s troops, 26 Sep 1780, at S. Tryon St between Trade and 4th. L-94: Davie\'s attack at James Wauchope\'s plantation, 3.5 mi NW of the marker; the marker says 20 Sep, its essay 21 Sep.'),
        'S253': ('partly (11 Dec 2026)', "NCpedia's Ramsour's Mill article fetched 11 Dec 2026: 20 Jun 1780, the Patriots defeated the Tories under Maj. John Moore, on the north side of present Lincolnton. The Wahab's Plantation article was not fetched (snippet only: 21 Sep 1780, between present Monroe, N.C., and Lancaster, S.C.)."),
    }
    for r in rows('s3-sources.csv'):
        if r['source_id'] in fetched: r['page verified?'], r['notes'] = fetched[r['source_id']]
        H(not T.has(r['source_id']), r['source_id'] + ' is taken')
        T.add({k: v for k, v in r.items() if v != ''})

    # Objectives
    T = data_io.table('Sources and notes', 'Objectives')
    for r in rows('s3-objectives.csv'): T.add({k: v for k, v in r.items() if v != ''})

    # Chapter boxes
    T = data_io.table('Sources and notes', 'Chapter boxes')
    for r in rows('s3-chapter-boxes.csv'):
        r['how written'] = how(r); fix(r, 'box_id', 'S244 p. 530'); bare(r, 'source_ids'); T.add({k: v for k, v in r.items() if v != ''})

    # Chapter gates (not III and IV)
    T = data_io.table('Sources and notes', 'Chapter gates')
    for r in rows('s3-chapter-gates.csv'):
        if r['gate_id'] in HELD['gates']: continue
        r['how written'] = how(r); bare(r, 'verdict_source_ids'); T.add({k: v for k, v in r.items() if v != ''})

    # Chapter plans
    T = data_io.table('Sources and notes', 'Chapter plans')
    for r in rows('s3-chapter-plans.csv'):
        if r['plan_id'] in HELD['plans']: continue
        r['how written'] = how(r); bare(r, 'source_ids'); T.add({k: v for k, v in r.items() if v != ''})

    # Objective status
    T = data_io.table('Sources and notes', 'Objective status')
    for r in rows('s3-objective-status.csv'):
        if r['status_id'].startswith(tuple(HELD['status_prefix'])): continue
        r['how written'] = how(r); fix(r, 'status_id', 'S244 p. 530'); bare(r, 'source_ids'); T.add({k: v for k, v in r.items() if v != ''})

    # Hypotheses: Session 3's, but GRH15 comes from Session 4 (settled there); then GRH17 to GRH26
    T = data_io.table('Revolutionary War', 'Hypotheses')
    decided_10dec = {'GRH02', 'GRH08', 'GRH14', 'GRH12', 'GRH16'}
    s4 = {r['hypothesis_id']: r for r in rows('s4-hypotheses.csv')}
    for r in rows('s3-hypotheses.csv'):
        if r['hypothesis_id'] == 'GRH15': r = s4['GRH15']
        if r['hypothesis_id'] in decided_10dec: r['decided_by'], r['decided_on'] = 'Morgan', '2026-12-10'
        T.add({k: v for k, v in r.items() if v != ''})
    for gid in sorted(s4):
        if gid == 'GRH15': continue
        r = s4[gid]; r['decided_by'], r['decided_on'] = 'Morgan', '2026-12-11'
        r['status'] = 'adopted: the event list was approved (D-128, 11 Dec 2026)'
        T.add({k: v for k, v in r.items() if v != ''})
    # GRH15 is settled and approved too
    T.set('GRH15', decided_by='Morgan', decided_on='2026-12-11', status='settled (D-128, 11 Dec 2026): 21 May')
    T.set('GRH19', status='adopted (D-128, 11 Dec 2026): Ninety Six left from 8 Jul, not 3 Jul')
    T.set('GRH21', adopted_reading='British (held the field), with the dagger and the strategic result in the box', status='settled (D-128 (1), 11 Dec 2026): British tactical victory')
    # the Session 3 hypotheses name forces and journey rows that live in the Project, not in the CSV files
    for gid in ('GRH01', 'GRH02', 'GRH03', 'GRH04', 'GRH05', 'GRH06', 'GRH07', 'GRH08', 'GRH09', 'GRH13', 'GRH14'):
        old = T.get(gid, 'history') or ''
        T.set(gid, history=(old + ' ' if old else '') + 'Rows F, J and C named under "rows" are Session 3 proposals (claude/greene-chapter-session3-*.csv in the Project); they are not loaded (they need Positions.intent and coordinates). Hypothesis loaded %s.' % WHEN)
    T.set('GRH01', history=T.get('GRH01', 'history') + ' Session 5: the NPS page was fetched (450 officers and 5,300 men, S250) and Heath (12 Jul 1780, S251) gives about 5,000 land troops and 1,000 marines: a third and fourth count near 5,300 to 6,000; AMH 4,000 stays the outlier.')

    # Campaign and events
    T = data_io.table('Revolutionary War', 'Campaigns')
    T.add({'campaign_id': 'ARW-GR1', 'war_id': 'ARW', 'name': "Greene in South Carolina, 29 March to 9 September 1781 (HIST 340 Greene preview)",
           'start_date': '1781-03-29', 'end_date': '1781-09-09',
           'notes': "Phases III and IV of the HIST 340 Greene preview (page id greene-sc-1781, decided 10 Dec 2026, A4). Events only: loaded 11 Dec 2026 (Session 5) from the list Morgan approved that day (D-128). No playback, unit, position or clash yet: placing the events on the ground is a later session. Each event names the SCE40 to SCE50 row it replaces (D-128 (3)); SCE40 to SCE50 stay in ARW-SC2 unchanged."})
    T = data_io.table('Revolutionary War', 'Events')
    for r in event_rows(): T.add({k: v for k, v in r.items() if v != ''})

    data_io.save()
    print('loaded; now run: python3 tools/export_battles.py && python3 tools/build.py && python3 tools/export_battles.py --check')


if __name__ == '__main__':
    main()
