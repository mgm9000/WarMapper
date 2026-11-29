"""SC storyline, Session 5 (29 Nov 2026, Sonnet): load 1a's movements and the whole of 1c into the Revolutionary War workbook.

  python3 -I pipeline/sc_storyline_session5_2026_11_29.py

The rows are the ones Sessions 3 and 4 proposed and Morgan approved on 28-29 Nov 2026 (pipeline/sc_storyline_session5_rows/*.csv, the
`claude/sc-1a-*` and `claude/sc-1c-*` files of the Project, retyped). The script changes no fact: it only lays the rows out the way the sheets
want them. Run it once on a clean checkout (it stops if its rows are already loaded). It writes:
  Revolutionary War.xlsx     Units, Tracks, Positions (new column `callout`), Routes (new column `along_recon`), Events (`pos_ids`, and the 1c events),
                             Clashes, Control places, Control, Hypotheses, Summaries (legs), Playbacks, Playback settings, Next links.
  Sources and notes.xlsx     Sources S153 to S182.
"""
import csv, json, os, re, sys
import openpyxl

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
ROWS = os.path.join(HERE, 'sc_storyline_session5_rows')
DIR = os.path.join(ROOT, 'data', 'WarMapper battle data')
WAR = os.path.join(DIR, 'Revolutionary War.xlsx'); SHARED = os.path.join(DIR, 'Sources and notes.xlsx')
PB1A, PB1C, C1A, C1C, BATTLE1C = 'sc-orientation', 'greene-carolina-campaign', 'ARW-SC', 'ARW-SOU', 'GRNE'
SIDE = {'US': 'ARW-US', 'CR': 'ARW-CR'}
NATION = {'US': 'United States', 'CR': 'Great Britain'}


def read(name): return list(csv.DictReader(open(os.path.join(ROWS, name), newline='')))
def heads(ws): return [c.value for c in ws[1]]
def ids_in(s): return list(dict.fromkeys(re.findall(r'\bS\d{2,3}\b', s or '')))
def blank(v): return v is None or v == ''
def num(v): return float(v) if not blank(v) else None


class Sheet:
    """A sheet by column heading: add rows, add a column the sheet lacks."""
    def __init__(self, wb, name):
        self.ws = wb[name]; self.h = heads(self.ws); self.name = name
    def col(self, name):
        if name not in self.h:
            self.ws.cell(1, len(self.h) + 1).value = name; self.h.append(name)
        return self.h.index(name) + 1
    def ids(self, key=None):
        return {str(r[0].value) for r in self.ws.iter_rows(min_row=2) if r[0].value not in (None, '')}
    def add(self, row):
        for k in row:
            if k not in self.h: self.col(k)
        self.ws.append([row.get(c) for c in self.h]); return self.ws.max_row
    def find(self, key, val, col=1):
        for r in self.ws.iter_rows(min_row=2):
            if r[col - 1].value == val: return r
    def set(self, r, col, val): r[self.h.index(col)].value = val


def when(s): return s if not blank(s) else None


def main():
    wb = openpyxl.load_workbook(WAR); sw = openpyxl.load_workbook(SHARED)
    S = {n: Sheet(wb, n) for n in ('Units', 'Tracks', 'Positions', 'Routes', 'Events', 'Clashes', 'Control places', 'Control', 'Hypotheses', 'Summaries',
                                  'Playbacks', 'Playback settings', 'Next links', 'Labels', 'Assignments')}
    src = Sheet(sw, 'Sources')
    assert 'S153' not in src.ids() and 'SCH19' not in S['Hypotheses'].ids() and 'CGE01' not in S['Events'].ids(), 'the Session 5 rows are already loaded'
    S['Positions'].col('callout'); S['Routes'].col('along_recon')
    log = {}

    # ------------------------------------------------------------------ sources and hypotheses
    for f in ('sc-1a-sources-proposed.csv', 'sc-1c-sources-proposed.csv'):
        for r in read(f): src.add(r)
    for f in ('sc-1a-hypotheses-proposed.csv', 'sc-1c-hypotheses-proposed.csv'):
        for r in read(f):
            r = dict(r); r.setdefault('battle_id', PB1A if r['hypothesis_id'].startswith('SCH') else PB1C)
            S['Hypotheses'].add(r)

    # ------------------------------------------------------------------ the movements (1a) and 1c's steps: one routine
    pos_rows = {}                 # pos_id -> (row number, step dict)
    event_steps = {}              # event_id -> [pos ids]
    tracks = {}                   # track id -> dict

    def load_steps(steps, playback, campaign, key, uid_of, unit_info, review):
        """steps: rows in file order; key(step) -> track id; each track becomes a Unit, a Track, Positions and Routes."""
        order = []
        for s in steps:
            t = key(s)
            if t not in tracks: tracks[t] = {'steps': [], 'playback': playback}; order.append(t)
            tracks[t]['steps'].append(s)
        for t in order:
            T = tracks[t]; first = T['steps'][0]; uid = uid_of(t)
            name, label, echelon, notes = unit_info(t, T['steps'])
            all_src = list(dict.fromkeys(i for s in T['steps'] for i in ids_in(s['sources_pages'])))
            S['Units'].add({'unit_id': uid, 'unit_name': name, 'map_label': label, 'side_id': SIDE[first['side']], 'nation': NATION[first['side']],
                            'branch': first['branch'].capitalize() if first['branch'] != 'dragoons' else 'Dragoons', 'echelon': echelon, 'symbol_code': None,
                            'wikidata_qid': None, 'source_ids': '; '.join(all_src), 'sourced?': 'yes', 'notes': notes})
            ids = []
            for n, s in enumerate(T['steps'], 1):
                pid = '%s-%02d' % (t, n); ids.append(pid); s['pos_id'] = pid
                forces = s['force']
                r = S['Positions'].ws.max_row + 1
                row = {'pos_id': pid, 'campaign_id': campaign, 'battle_id': None, 'unit_id': uid,
                       'unit_name': '=INDEX(Units!$B:$B,MATCH(D%d,Units!$A:$A,0))' % r, 'side': '=INDEX(Units!$D:$D,MATCH(D%d,Units!$A:$A,0))' % r,
                       'start_earliest': s['from'], 'start_latest': s['from'], 'end_earliest': s['to'], 'end_latest': s['to'],
                       'time_basis': 'Dates as the sources cited give them',
                       'activity': '%s (%s)' % (forces, s['size_label']) if s['size_label'] else forces, 'place_description': s['place'], 'geometry': 'point',
                       'lat': num(s['lat']), 'lon': num(s['lon']), 'coord_source': s['coord_source'], 'coord_precision_m': int(s['precision_m']),
                       'coordinate_basis': s['coord_basis'], 'coordinate_confidence': s['confidence'], 'source_ids': '; '.join(ids_in(s['sources_pages'])),
                       'position_method': s['method'], 'overall_confidence': s['confidence'], 'notes': s['note'] or None,
                       'review_status': review(s), 'source_pages': s['sources_pages'],
                       'map_link': '=IF(O%d="","",HYPERLINK("https://www.openstreetmap.org/?mlat="&O%d&"&mlon="&P%d&"#map=16/"&O%d&"/"&P%d,"Open map"))' % (r, r, r, r, r)}
                S['Positions'].add(row)
                if s.get('tie_event'): event_steps.setdefault(s['tie_event'], []).append(pid)
            S['Tracks'].add({'playback_id': playback, 'track_id': t, 'unit_id': uid, 'rows': '; '.join(ids), 'label': label,
                             'echelon': echelon.lower(), 'hide_after_last_row': 'yes' if playback == PB1A else None})
            # routes: a step whose note names a traced road ("along SC75-ROAD-...") takes the road from the step before it
            for i, s in enumerate(T['steps']):
                m = re.search(r'along\s+((?:SC75|NC75|VA51)-ROAD-[A-Z0-9-]+)', s['note'] or '')
                if not m: continue
                a, b = (T['steps'][i - 1], s) if i else (s, T['steps'][1])
                S['Routes'].add({'route_id': 'RT-%s-%s' % (a['pos_id'], b['pos_id']), 'campaign_id': campaign, 'unit_id': uid, 'from_pos_id': a['pos_id'],
                                 'to_pos_id': b['pos_id'], 'source_ids': None, 'confidence': 'low', 'playback': 'yes', 'along_recon': m.group(1),
                                 'notes': 'Along the traced road %s (Mouzon 1775); a road named only as the way the force went: inferred, low (SR-21)' % m.group(1)})

    # 1a: one Unit and one Track per movement and side
    steps_a = read('sc-1a-movement-steps-proposed.csv')

    def key_a(s): return 'SC-%s-%s' % (s['movement'], s['side'])
    def unit_a(t, steps):
        first = steps[0]; names = list(dict.fromkeys(s['force'] for s in steps))
        notes = first['size_label'] + ('. The same symbol later: ' + '; '.join(names[1:]) if len(names) > 1 else '')
        return names[0], first['commander'].split(',')[0].split(' (')[0], ('Army' if ' army' in names[0].lower() or 'garrison' in names[0].lower() else 'Detachment'), notes
    load_steps(steps_a, PB1A, C1A, key_a, lambda t: t, unit_a, lambda s: 'Approved by Morgan (28 Nov 2026)')
    n1a = len(steps_a)

    # M7: engagements with no route on record, drawn as standing pairs at the clash's own place (Session 3 research note)
    clash = {r[0].value: r for r in S['Clashes'].ws.iter_rows(min_row=2)}
    ch = S['Clashes'].h
    ev = {r[0].value: r for r in S['Events'].ws.iter_rows(min_row=2)}; eh = S['Events'].h
    def cval(cid, col): return clash[cid][ch.index(col)].value
    PAIRS = [  # event, clash, American symbol (branch), British or Loyalist symbol (branch), where each is named
        ('SCE17', 'SCC17', ("Huger's cavalry and militia", 'cavalry'), ("Tarleton's Legion", 'cavalry'), 'Session 3 note'),
        ('SCE18', 'SCC18', ("White's cavalry", 'cavalry'), ("Tarleton's patrol", 'cavalry'), 'Session 3 note'),
        ('SCE20', 'SCC20', ("McClure's Whigs (militia)", 'infantry'), ('Loyalist muster', 'infantry'), 'SCE20'),
        ('SCE21', 'SCC21', ("Bratton's and Lacey's militia", 'infantry'), ("Huck's detachment", 'infantry'), 'Session 3 note'),
        ('SCE22', 'SCC22', None, ("Turnbull's post at Rocky Mount", 'infantry'), 'Session 3 note'),
        ('SCE23', 'SCC23', ("Davie's North Carolina horse", 'cavalry'), ("Bryan's Loyalists", 'infantry'), 'Session 3 note'),
        ('SCE24', 'SCC24', None, ("Garden's provincials at Hanging Rock", 'infantry'), 'Session 3 note; McCrady p. 626'),
        ('SCE28', 'SCC28', ("Shelby, Clarke and Williams: about 200 mounted militia", 'dragoons'), ("Innes's provincials and Loyalists: about 500", 'infantry'), 'S131 pp. 688-694'),
        ('SCE29', 'SCC29', ("Marion's men (militia)", 'dragoons'), ("Guard of the 63rd Foot with the prisoners", 'infantry'), 'SCE29'),
        ('SCE30', 'SCC30', ("Marion's men (militia)", 'dragoons'), ('Loyalists', 'infantry'), 'SCE30'),
        ('SCE31', 'SCC31', ("Marion's men (militia)", 'dragoons'), ('Loyalist camp', 'infantry'), 'SCE31'),
        ('SCE33', 'SCC33', ("Marion's men (militia)", 'dragoons'), ("Tynes's Loyalists", 'infantry'), 'SCE33'),
        ('SCE34', 'SCC34', ("Sumter's brigade (militia)", 'dragoons'), ("Wemyss's 63rd and Legion detachment", 'infantry'), 'SCE34; HMDB 13685'),
        ('SCE35', 'SCC35', ("Sumter's brigade (militia)", 'dragoons'), ("Tarleton's Legion", 'cavalry'), 'SCE35; S92 p. 747'),
        ('SCE36', 'SCC36', ("Washington's dragoons", 'cavalry'), ("Rugeley's Loyalists", 'infantry'), 'SCE36'),
        ('SCE37', 'SCC37', ("Marion's men (militia)", 'dragoons'), ("McLeroth's detachment of the 64th", 'infantry'), 'SCE37'),
        ('SCE38', 'SCC38', ("Washington's dragoons and mounted militia (from Morgan's camp)", 'cavalry'), ('Loyalists from Georgia', 'infantry'), 'SCE38; S95 pp. 164-165'),
    ]
    pair_steps = []
    for eid, cid, us, cr, named in PAIRS:
        e = ev[eid]; d0, d1 = e[eh.index('time_earliest')].value, e[eh.index('time_latest')].value
        for side, spec in (('US', us), ('CR', cr)):
            if spec is None: continue                      # the American half of Rocky Mount and Hanging Rock II is Sumter's moving symbol
            force, branch = spec
            pair_steps.append({'movement': 'M7-' + eid, 'side': side, 'force': force, 'commander': force, 'branch': branch, 'size_label': '', 'from': str(d0)[:10],
                               'to': str(d1)[:10], 'place': cval(cid, 'place'), 'lat': cval(cid, 'lat'), 'lon': cval(cid, 'lon'), 'precision_m': cval(cid, 'coord_precision_m'),
                               'coord_basis': 'The clash row itself (%s): the symbol stands at the clash\'s own place' % cid, 'coord_source': cval(cid, 'coord_source'),
                               'method': 'stated', 'confidence': cval(cid, 'overall_confidence') or 'medium',
                               'sources_pages': cval(cid, 'source_ids') or '', 'tie_event': eid, 'tie_clash': cid,
                               'note': 'A standing pair at the clash, for the event\'s dates, with no approach on record. Named in %s.' % named})
    def key_p(s): return 'SC-%s-%s' % (s['movement'], s['side'])
    def unit_p(t, steps): s = steps[0]; return s['force'], s['force'].split(' (')[0].split(':')[0], 'Detachment', 'Standing pair at %s. Named in the Session 3 note.' % s['place']
    load_steps(pair_steps, PB1A, C1A, key_p, lambda t: t, unit_p, lambda s: 'Approved by Morgan (28 Nov 2026)')

    # ================================================================== 1c: Greene's campaign
    steps_c = read('sc-1c-steps-proposed.csv')
    UNITC = {'GC-GR': ("Greene's army (Morgan's detachment until 30 Jan)", 'Greene', 'Army',
                       "Morgan's detachment from the Cowpens; Greene takes command at Sherrill's Ford on 30 Jan 1781 (the step's note)"),
             'GC-CW': ("Cornwallis's army", 'Cornwallis', 'Army', 'Cornwallis, joined by Leslie on 18 Jan 1781'),
             'GC-WL': ("Williams's light corps", 'Williams', 'Detachment', "Williams's light troops, between the armies, 8 to 14 Feb 1781")}
    def key_c(s): return 'GC-' + s['track'][2:]
    def unit_c(t, steps): return UNITC[t]
    def review_c(s): return 'To review (Morgan, 29 Nov 2026): rated low' if s['confidence'] == 'low' and s['place'] != 'danrecross' else 'Approved by Morgan (29 Nov 2026)'
    load_steps(steps_c, PB1C, C1C, key_c, lambda t: t, unit_c, review_c)

    # callouts: a force's sentence goes on its step (Positions.callout); a clash's sentence is the clash's `result`, which its bubble shows
    MON = {'Jan': 1, 'Feb': 2, 'Mar': 3}; clash_say = {}; callouts = []; legs = read('sc-1c-legs-proposed.csv')
    pos_row = {r[0].value: r for r in S['Positions'].ws.iter_rows(min_row=2) if r[0].value}
    for c in read('sc-1c-callouts-proposed.csv'):
        if not c['on'].startswith('T-'): clash_say[c['on']] = c['sentence']; continue
        tr = 'GC-' + c['on'][2:]; st = tracks[tr]['steps']
        m = re.search(r'step (\d+)(?:-\d+)? (\w{3})', c['rows']); dl = re.match(r'(\d+) (\w{3}) 1781', c['date_line'])
        if m: iso = '1781-%02d-%02d' % (MON[m.group(2)], int(m.group(1))); cand = [x for x in st if x['from'] == iso]
        else:
            iso = '1781-%02d-%02d' % (MON[dl.group(2)], int(dl.group(1))); cand = [x for x in st if x['from'] <= iso <= x['to']] or [[x for x in st if x['from'] <= iso][-1]]
        assert len(cand) == 1, 'callout %s %s: %d steps match %s' % (c['leg'], c['on'], len(cand), iso)
        callouts.append((c, cand[0]))
    seen = {}
    for c, x in callouts:
        if x['pos_id'] in seen: print('  callout collision: %s and %s on %s' % (seen[x['pos_id']], c['leg'] + ' ' + c['on'], x['pos_id']))
        seen[x['pos_id']] = c['leg'] + ' ' + c['on']
        pos_row[x['pos_id']][S['Positions'].h.index('callout')].value = c['sentence']
    shown = set()   # the player shows one callout per force at a leg's stop: the latest waypoint in the leg (both ends inclusive) that carries one
    for L in legs:
        for tr in {x['track'] for _, x in callouts}:
            here = sorted((x['from'], c['leg'] + ' ' + c['on']) for c, x in callouts if x['track'] == tr and L['from'] <= x['from'] <= L['to'])
            if here: shown.add(here[-1][1] + here[-1][0])
    for c, x in callouts:
        if c['leg'] + ' ' + c['on'] + x['from'] not in shown:
            print('  CALLOUT NEVER SHOWN by the player: %s %s on the step of %s (%s): a later waypoint with a callout wins every leg it falls in' % (c['leg'], c['on'], x['from'], c['sentence'][:50]))
    callouts = len(callouts)

    # the five TRIAL clashes carry no hypothesis: what is in doubt is said in the row's own notes and coordinate basis, which is what the pane shows
    TRIAL_OTHER = {'CGC10': 'Historians differ on whether the bridge was over Second Creek or Grants Creek (NCpedia); the place is not located.',
                   'CGC11': "Undated in Graham; after the British reached Hillsborough on 20 Feb. Wikipedia's 17 Feb is too early.",
                   'CGC12': "Graham: the evening two days after Pyle (27 Feb), at Dickey's plantation on the Alamance; Babits: 26 Feb, at Fletcher's Mill. The place is not located.",
                   'CGC13': 'American accounts only.', 'CGC14': 'One source (Babits); the place is not located.'}
    # events, clashes
    hyp = {r['hypothesis_id']: r for r in read('sc-1c-hypotheses-proposed.csv')}
    n_ev = n_cl = 0
    S['Events'].col('notes')
    for e in read('sc-1c-events-proposed.csv'):
        eid = e['event_id']
        S['Events'].add({'event_id': eid, 'campaign_id': C1C, 'battle_id': BATTLE1C, 'time_earliest': e['from'], 'time_latest': e['to'], 'name': e['title'],
                         'summary': e['result'] or e['title'], 'source_ids': '; '.join(ids_in(e['source_ids'])), 'timeline': 'name',
                         'notes': ('Sources with pages: %s. %s' % (e['source_ids'], e['notes'])).strip()}); n_ev += 1
        if not e['clash_id']: continue
        hs = re.findall(r'CGH\d+', e['notes']); trial = 'TRIAL' in e['notes']; disp = bool(e['disputed'])
        other = ' '.join('%s: %s' % (hyp[h]['question'], hyp[h]['reading_b']) for h in hs[:1] if h in hyp and hyp[h]['reading_b']) or TRIAL_OTHER.get(e['clash_id'])
        prec = int(e['precision_m'])
        S['Clashes'].add({'clash_id': e['clash_id'], 'playback_id': PB1C, 'event_id': eid, 'kind': 'fight', 'won_by': e['won_by'], 'result_method': 'stated',
                          'result': clash_say.get(e['clash_id'], e['result']), 'captured': e['captured'] or None, 'captured_by': e['captured_by'] or None,
                          'disputed': 'yes' if disp else None, 'other_reading': other if disp else None,
                          'other_source_ids': ('; '.join(ids_in(hyp[hs[0]]['source_ids'])) if hs and hs[0] in hyp else '; '.join(ids_in(e['source_ids']))) if disp else None, 'hypothesis_id': hs[0] if hs else None,
                          'place': e['title'], 'lat': num(e['lat']), 'lon': num(e['lon']), 'coord_source': e['coord_source'], 'coord_precision_m': prec,
                          'coordinate_basis': e['coord_basis'], 'coordinate_confidence': 'low' if prec >= 3000 else 'medium',
                          'overall_confidence': 'low' if disp else 'medium', 'source_ids': '; '.join(ids_in(e['source_ids'])),
                          'notes': ('Sources with pages: %s. Dispute: %s. %s' % (e['source_ids'], e['disputed'], e['notes'])).strip() if disp else ('Sources with pages: %s. %s' % (e['source_ids'], e['notes'])).strip(),
                          'review_status': "TRIAL (Morgan's decision 7, 29 Nov 2026): Morgan to reconfirm" if trial else
                                           ('Proposed by Opus (Session 4); disputed; Morgan to review' if disp else 'Approved by Morgan (29 Nov 2026)')}); n_cl += 1

    for r in read('sc-1c-control-places-proposed.csv'):
        S['Control places'].add({'cplace_id': r['cplace_id'], 'playback_id': PB1C, 'name': r['name'], 'kind': r['kind'] if r['kind'] in ('city', 'town', 'village', 'fort', 'port', 'post', 'settlement') else 'town', 'lat': num(r['lat']), 'lon': num(r['lon']),
                                 'coord_source': r['coord_source'], 'coord_precision_m': int(r['coord_precision_m']), 'coordinate_basis': r['coordinate_basis'],
                                 'coordinate_confidence': 'low' if int(r['coord_precision_m']) >= 3000 else 'medium', 'source_ids': None,
                                 'notes': 'Kind in the proposed row: %s' % r['kind'] if r['kind'] not in ('city', 'town', 'village', 'fort', 'port', 'post', 'settlement') else None})
    for r in read('sc-1c-control-proposed.csv'):
        note = r['notes'] or None
        if r['control_id'] in ('CGP02-3', 'CGP03-3'):   # the town changed hands because the army left, not where the event is: the connection rule would compare Shallow Ford / the Alamance with it
            note = ('%s Session 5: event link %s cleared; the rule compares a step named by the event with the place (Shallow Ford is 46 km from Salisbury, the Alamance 39 km from Hillsborough), and the basis still names the event.' % (note or '', r['event_id'])).strip()
            r = dict(r, event_id='')
        S['Control'].add({'control_id': r['control_id'], 'cplace_id': r['cplace_id'], 'from': r['from'], 'held_by': r['held_by'], 'basis': r['basis'],
                          'event_id': r['event_id'] or None, 'method': r['method'], 'confidence': r['confidence'], 'source_ids': '; '.join(ids_in(r['source_ids'])),
                          'notes': note, 'review_status': 'Proposed by Opus (Session 4); Morgan to review'})

    # legs: the summaries that define the legs and are their pane text
    for r in read('sc-1c-legs-proposed.csv'):
        S['Summaries'].add({'playback_id': PB1C, 'kind': 'leg', 'from': r['from'], 'to': r['to'], 'title': r['title'], 'text': r['text'],
                            'source_ids': None, 'how written': "Session 4 (Opus) proposed wording, loaded unchanged in Session 5; not yet reviewed by Morgan"})

    # ---- the text (step 2 of the brief): written from rows already in the workbook and settled; no new fact, no dispute settled
    HOW = 'Written by Claude (Sonnet 5.5) from the rows, 29 Nov 2026 (Session 5); not yet reviewed by Morgan'
    OPEN_1C = ("17 Jan 1781, afternoon. Morgan's detachment has marched from the Cowpens with its prisoners and crosses the Broad River at Island Ford. "
               "Cornwallis is at Turkey Creek, where Leslie joins him. Press play: the map runs a day at a time.")
    sm = S['Summaries']; sh = sm.h; sm.col('bridge')
    end = [r for r in sm.ws.iter_rows(min_row=2) if r[0].value == PB1A and r[1].value == 'end'][0]
    end[sm.h.index('bridge')].value = ("Before daylight on 17 Jan 1781 a scout tells Morgan, at the Cowpens, that Tarleton has come within five miles of his camp. "
                                      "Next: the Battle of Cowpens.")
    sm.add({'playback_id': 'cowpens', 'kind': 'end', 'from': '1781-01-17', 'to': '1781-01-17', 'title': 'Cowpens: the result',
            'text': ("Tarleton's line breaks when Howard's Continentals face about, fire and charge with the bayonet. Washington's cavalry rides round the British right and "
                     "Pickens's militia come back round the American right, and the British infantry throw down their arms. Morgan counts over 500 prisoners, two guns and two "
                     "colours for 12 killed and about 60 wounded. Washington and Pickens follow Tarleton for 22 to 24 miles without catching him."),
            'source_ids': 'S95; S96; S98; S104; S105', 'how written': HOW,
            'bridge': "Morgan marches off the field the same day to get his prisoners away from Cornwallis. Next: Greene's campaign in the Carolinas, 17 Jan to 15 Mar 1781."})
    sm.add({'playback_id': PB1C, 'kind': 'end', 'from': '1781-03-15', 'to': '1781-03-15', 'title': 'Where things stood on 14 March 1781',
            'text': ("Greene camps at Guilford Court House on 14 Mar, with an army put at about 4,400 (the figure is disputed). Cornwallis is twelve miles off at the "
                     "Deep River meeting house, and sends his baggage to Bell's Mill on the 14th. His army's morning state on the 15th is about 1,900."),
            'source_ids': 'S139; S140; S144; S149; S179; S182', 'how written': HOW,
            'bridge': ("Cornwallis marches at daybreak on 15 Mar, with Tarleton's Legion cavalry, the Guards light infantry and the jägers in front, and meets Lee's Legion and "
                       "Campbell's riflemen on the road. Next: the Battle of Guilford Courthouse.")})
    sm.add({'playback_id': 'guilford-courthouse', 'kind': 'end', 'from': '1781-03-15', 'to': '1781-03-15', 'title': 'Guilford Courthouse: the result',
            'text': ("The Continentals go off in good order, with Green's regiment and Washington covering; Hawes's regiment, the last engaged, checks the 33rd. The four guns "
                     "are left, their horses killed. The British follow a short way and stop, and Cornwallis holds the field. The last fight of the day is Tarleton scattering the "
                     "riflemen who remain on the right."),
            'source_ids': 'S138; S139; S140; S141; S144', 'how written': HOW,
            'bridge': "Greene halts three miles off at the Reedy Fork, then marches to the iron works on Troublesome Creek. Next: back to the HIST 340 course page."})

    # the playback
    lats = [float(s['lat']) for s in steps_c]; lons = [float(s['lon']) for s in steps_c]
    south, north, west, east = min(lats) - 0.3, max(lats) + 0.3, min(lons) - 0.4, max(lons) + 0.4
    S['Playbacks'].add({'playback_id': PB1C, 'battle_file_id': 'greene-carolina-campaign-1781', 'campaign_id': C1C, 'record_battles': BATTLE1C,
                        'title': "Greene's campaign in the Carolinas, 17 January to 15 March 1781", 'subtitle': 'Morgan and Greene retreat to the Dan with Cornwallis behind them, then turn back',
                        'time_unit': 'day', 'time_zero': '1781-01-17', 'time_start': '1781-01-17', 'time_end': '1781-03-15', 'calendar_first': '1781-01-17', 'days_numbered': 'no',
                        'origin_lat': round((north + south) / 2, 2), 'origin_lon': round((east + west) / 2, 2), 'west': round(west, 2), 'south': round(south, 2),
                        'east': round(east, 2), 'north': round(north, 2), 'opening_label': 'After the Cowpens', 'opening_text': OPEN_1C})
    ps = {(r[0].value, r[1].value): r[2].value for r in S['Playback settings'].ws.iter_rows(min_row=2)}
    flags = json.loads(ps[(PB1A, 'orientation.flags')])
    terr = ps[('cowpens', 'bases.11.terrain')]
    for k, v in [('based_on', '["orientation", "us-maps"]'), ('page_title', "Greene's campaign in the Carolinas, 1781"), ('clock_title', 'Greene and Cornwallis 1781'),
                 ('bases.1.id', 'rgn'), ('bases.1.label', 'The Carolinas, 1775 to 1781'), ('bases.1.short', 'Region'), ('bases.1.recon', 'sc-1775'), ('bases.1.terrain', terr),
                 ('bases.2.use', 'current'), ('bases.2.id', 'mod'), ('sides.CR.short', ps[(PB1A, 'sides.CR.short')]), ('sides.CR.name', ps[(PB1A, 'sides.CR.name')]),
                 ('orientation.flags.sides', json.dumps(flags['sides'])),
                 ('about', json.dumps(["Greene's campaign between the Cowpens and Guilford Courthouse, 17 January to 15 March 1781. Each step on the map comes from a letter, a journal or a history that cites them, and the pane names its sources. Where the sources differ the event carries a dagger (†) and gives the other reading."]))]:
        S['Playback settings'].add({'playback_id': PB1C, 'setting': k, 'value': v})

    # the chain: Cowpens to the campaign to Guilford, and Guilford back to the course page
    r = S['Next links'].find('link_id', 'N02')
    for col, val in [('to_playback', PB1C), ('label', "Greene's campaign in the Carolinas"), ('back_label', 'Battle of Cowpens'), ('opens_at', '1781-01-17'),
                     ('notes', "HIST 340, 16 Jan: Cowpens leads on to Greene's campaign (Session 5, 29 Nov 2026; N02 led straight to Guilford Courthouse until then).")]:
        S['Next links'].set(r, col, val)
    S['Next links'].add({'link_id': 'N03', 'from_playback': PB1C, 'to_playback': 'guilford-courthouse', 'label': 'Battle of Guilford Courthouse',
                         'back_label': "Greene's campaign in the Carolinas", 'opens_at': '1781-03-15 08:00', 'chapter': 'hist-340-sc',
                         'notes': "HIST 340, 16 Jan: the campaign leads on to Guilford Courthouse (Session 5, 29 Nov 2026)."})
    S['Next links'].add({'link_id': 'N04', 'from_playback': 'guilford-courthouse', 'to_playback': 'course:hist-340', 'label': 'Back to the HIST 340 course page',
                         'back_label': None, 'chapter': 'hist-340-sc', 'notes': "The chapter's last section returns to the course page (Session 1, answer 12)."})

    # Session 4 / 3 carry-forward answers on the 1a control rows (Morgan, 28 Nov 2026, decisions 7 and 8)
    cr = {r[0].value: r for r in S['Control'].ws.iter_rows(min_row=2) if r[0].value}; ch_ = S['Control'].h
    r = cr['SCP02-3']
    for col, val in [('from', '1780-02-24'), ('method', 'inferred'), ('confidence', 'medium'), ('source_ids', 'S131; S160'), ('review_status', 'Approved by Morgan (28 Nov 2026)'),
                     ('basis', r[ch_.index('basis')].value + " Revised 28 Nov 2026 (Morgan approved): the Hessian grenadiers stood at Fort Johnson in Hinrichs's entry of 24 Feb, after the army crossed to James Island on 24-26 Feb (von Huyn); the 7 Apr date, the day McCrady gives for the fleet (in fact the 8th, SCH26), is dropped (S160 pp. 191-193, 373).")]:
        r[ch_.index(col)].value = val
    r = cr['SCP02-2']; r[ch_.index('notes')].value = "Prevost's army held James Island 16-29 May 1779 and took the party sent to spike the guns (Moultrie pp. 444-446); the British are not said to have garrisoned the fort, and the day they left is not read. No new row (Morgan, 28 Nov 2026)."

    # Morgan (28 Nov 2026): all militia are labelled as such on every map; the word 'Dragoons' becomes 'Militia', the horseshoe stays. The player prints no branch word
    # (only the symbol), so the word lives in the unit names; the branch value `dragoons` stays in the data (it draws the horseshoe). Proposed, not yet confirmed by Morgan.
    un = S['Units']; uh = un.h
    for uid, nm in [('SC-M4-US', "Sumter's brigade (mostly militia)"), ('SC-M6-US', 'Overmountain Men (militia)')]:
        r = [x for x in un.ws.iter_rows(min_row=2) if x[0].value == uid][0]; r[uh.index('unit_name')].value = nm
    # ties: each event names the steps that meet it. The connection rule (tools/consistency_check.py) allows an event to name a step only if the event is a
    # clash or a change of hands on the map, so the ties of 1c's plain events (a force leaving a camp, say) are not loaded
    ev_cols = S['Events'].h; ev_rows = {x[0].value: x for x in S['Events'].ws.iter_rows(min_row=2) if x[0].value}
    ok = {x[S['Clashes'].h.index('event_id')].value for x in S['Clashes'].ws.iter_rows(min_row=2)} | {x[ch_.index('event_id')].value for x in S['Control'].ws.iter_rows(min_row=2)}
    dropped = []
    for eid, pids in event_steps.items():
        if eid not in ok: dropped.append(eid); continue
        i = ev_cols.index('pos_ids'); r = ev_rows[eid]; r[i].value = '; '.join(([r[i].value] if r[i].value else []) + pids)
    print('  ties not loaded (plain events, not allowed by the connection rule): %s' % ', '.join(sorted(dropped)))

    wb.save(WAR); sw.save(SHARED)
    print('1a: %d movement steps, %d standing-pair steps' % (n1a, len(pair_steps)))
    print('1c: %d steps, %d callouts on steps, %d events, %d clashes; ties on %d events' % (len(steps_c), callouts, n_ev, n_cl, len(event_steps) - len(dropped)))


if __name__ == '__main__':
    main()
