"""2 Dec 2026, Session 17 (Sonnet): the fixes Morgan approved in the register (claude/punic-wars-open-items.md, D-01 "approve all", and his answers
on D-02, D-06, D-08) from the Session 16 audit (claude/punic-wars-session16-audit.md).

  F1  the Rhodanus, Ticinus and Liris labels set on the rivers as drawn (C6)
  F2  ten 2a positions that cited only Pleiades: Polybius added where he names the place; five dropped to inferred, low; SE-01 gets Polybius
  F3  the 27 place texts in 2a that showed a citation, a cut-off bracket or Vigevano
  F4  PN-B-TICINUS: near Lomello
  F6  T1f-RJ-06: back at the camp, not "overland"
  F7  three Greek forms that are not in Polybius
  F8  PN-TAURASIA merged into PN-TAURINI-TOWN
  F9  Castra Cornelia's Greek form dated from 204 BCE
  F10 "Byrsa or Megara" (Appian, Libyca 135)
  F11 PWG-40: the list was approved
  C1-C5, C7, C8, C9 as Morgan answered (C1 and C5 checked in Goldsworthy, which he attached)
  D-06 PWH-04 low; D-08 PWH-63, 66, 67, 71 decided on Lazenby and Goldsworthy
F5 (the Po crossing) is a placement and was left for an Opus chat. Safe to run again.
Run: python3 pipeline/punic_session17_d01_fixes_2026_12_02.py, then python3 tools/export_battles.py
"""
import json, os
import openpyxl

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, 'data', 'WarMapper battle data')
PW = os.path.join(DATA, 'Punic Wars.xlsx')
SN = os.path.join(DATA, 'Sources and notes.xlsx')
WHO = 'Session 17 (2 Dec 2026)'


class Sheet:
    def __init__(self, wb, name):
        self.ws = wb[name]
        self.col = {c.value: i + 1 for i, c in enumerate(self.ws[1]) if c.value}
        self.rows = {}
        self.key = None

    def index(self, *keys):
        self.key = keys
        for r in range(2, self.ws.max_row + 1):
            k = tuple(self.ws.cell(r, self.col[c]).value for c in keys)
            self.rows[k if len(k) > 1 else k[0]] = r
        return self

    def row(self, k):
        assert k in self.rows, 'no row %s' % (k,)
        return self.rows[k]

    def get(self, k, col):
        return self.ws.cell(self.row(k), self.col[col]).value

    def put(self, k, **vals):
        r = self.row(k)
        for c, v in vals.items():
            c = c.replace('__', ' ')
            assert c in self.col, 'no column %s' % c
            self.ws.cell(r, self.col[c]).value = v

    def sub(self, k, col, old, new):
        """Replace old by new inside a cell; fails if old is not there and new is not either (safe to run again)."""
        v = self.get(k, col) or ''
        if old in v:
            self.put(k, **{col: v.replace(old, new)})
        else:
            assert new in v, '%s %s: "%s" not found' % (k, col, old)

    def delete(self, k):
        r = self.rows.pop(k)
        self.ws.delete_rows(r)
        for kk, rr in self.rows.items():
            if rr > r:
                self.rows[kk] = rr - 1


# ---------------------------------------------------------------- Sources and notes.xlsx
wb = openpyxl.load_workbook(SN)
gz = Sheet(wb, 'Gazetteer').index('place_id')
nf = Sheet(wb, 'Name forms')
nf_rows = {}
for r in range(2, nf.ws.max_row + 1):
    nf_rows[(nf.ws.cell(r, 1).value, nf.ws.cell(r, 2).value, nf.ws.cell(r, 3).value)] = r


def nf_put(k, **vals):
    r = nf_rows[k]
    for c, v in vals.items():
        nf.ws.cell(r, nf.col[c.replace('__', ' ')]).value = v


# new source: Livy 39-43, read for the colony dates (C8)
src = Sheet(wb, 'Sources').index('source_id')
if 'S233' not in src.rows:
    r = src.ws.max_row + 1
    row = {
        'source_id': 'S233',
        'title': 'Livy, History of Rome, Books 39-43, trans. Rev. Canon Roberts (Perseus edition), and the Latin text of Weissenborn and Muller',
        'author': 'Livy; W. Weissenborn and M. Muller (Latin text); Canon Roberts (translation)',
        'date': 'c. 25 BCE; translation 1912',
        'type': 'Ancient narrative history (text and translation)',
        'citation': 'Livy, Ab urbe condita, Books 39-43, as encoded by the Perseus Digital Library (Tufts), cited by book, chapter and section',
        'page verified?': 'n/a: cited by book, chapter and section',
        'url': 'https://github.com/PerseusDL/canonical-latinLit',
        'rights': 'The 1912 translation and the Latin text are public domain; the Perseus encoding is CC BY-SA. Used for section numbers and dates only: nothing is quoted or hosted.',
        'notes': 'Read in the Session 16 audit (2 Dec 2026) for the colony dates: Pisaurum 39.44.10, Parma and Mutina 39.55.6-7, Aquileia 40.34.2, Luna 41.13.4-5, Carteia 43.3.1-4.',
        'used_for': 'the names index: colony dates (Punic Wars, Session 17)',
        'kind': 'ancient text', 'war': 'PUN', 'rights_status': 'public domain', 'may_host': 'no: cite', 'rights_checked': '2026-12-02',
        'site': 'github.com',
    }
    for c, v in row.items():
        src.ws.cell(r, src.col[c], v)

# F1 and C6: labels on the rivers as drawn (data/recon/med-ancient.geojson)
gz.put('PN-RHODANUS', lat=44.437201, lon=4.677013,
       point_set_by='By hand, F1 of the Session 16 audit: a point on the Rhone as drawn on the regional map. Pleiades\' own point (148168; 45.129 N, 6.336 E) is the middle of the whole river, high in the Alps beside the Arc, about 80 km from the drawn Rhone')
gz.put('PN-TICINUS', lat=45.4219, lon=8.81593,
       point_set_by='By hand, C6 of the Session 16 audit: a point on the Ticino as drawn, south of Lake Maggiore. Pleiades\' own point (45.873 N, 8.799 E) lies 15 km from the drawn river')
gz.put('PN-LIRIS', lat=41.503949, lon=13.582535,
       point_set_by='By hand, C6 of the Session 16 audit: the nearest point on the Liri-Garigliano as drawn. Pleiades\' own point lies 8 km from it, nearer the Sacco')

# F4
gz.put('PN-B-TICINUS', modern_name='near Lomello (Laumellum), west of the Ticino',
       notes='The cavalry action of 218 BCE. Walbank p. 399 and Lazenby p. 53 put it near Lomello (adopted by Morgan, 2 Dec 2026: PWH-49); the translator\'s note to Polybius puts it near Vigevano (the dagger). Not settled.')

# F8: PN-TAURASIA into PN-TAURINI-TOWN
if 'PN-TAURASIA' in gz.rows:
    gz.delete('PN-TAURASIA')
for k in [k for k in nf_rows if k[0] == 'PN-TAURASIA']:
    nf.ws.delete_rows(nf_rows[k])
    del nf_rows[k]
    nf_rows = {kk: (rr - 1 if rr > nf_rows.get(k, 10 ** 9) else rr) for kk, rr in nf_rows.items()}
# (rebuild the row index after the delete)
nf_rows = {}
for r in range(2, nf.ws.max_row + 1):
    nf_rows[(nf.ws.cell(r, 1).value, nf.ws.cell(r, 2).value, nf.ws.cell(r, 3).value)] = r
gz.sub('PN-TAURINI-TOWN', 'notes', 'Added in Session 12 (2 Dec 2026).',
       'Added in Session 12 (2 Dec 2026). The earlier duplicate row PN-TAURASIA, which had no identifying source, was merged into this one in Session 17 (2 Dec 2026): Appian, Hann. 5, is the source of the name Taurasia; Livy 21.39 names only "the chief town" of the Taurini.')
nf_put(('PN-TAURINI-TOWN', 'Taurasia', 'Latin'), source_ids='S186; S203',
       notes='Appian, Hann. 5 (read in the Session 16 audit); Polybius and Livy name only the chief town of the Taurini')

# F9: Castra Cornelia's Greek form dated like the Latin one
nf_put(('PN-CASTRA-CORNELIA', 'Kastra Korneliou', 'Greek'), valid_from='-0203-01-01',
       notes='check: attested by Pleiades (Kastra Korneliou); no period given there, so dated from Scipio\'s camp of 204 BCE like the Latin form (F9 of the Session 16 audit); not checked against the ancient text.')

# F7: three Greek forms that are not in Polybius (the Greek was searched in the Session 16 audit)
nf_put(('PN-AEGATES', 'Aigatai', 'Greek'), source_ids='S204',
       notes='check: not in Polybius, who calls the islands the Aigoussai (1.44.2, 1.60.4); the author who has this form is still to be found')
nf_put(('PN-B-AEGATES', 'Aigatai', 'Greek'), source_ids='S204; S210',
       notes='check: not in Polybius, who calls the islands the Aigoussai (1.44.2, 1.60.4); the author who has this form is still to be found')
nf_put(('PN-BALEARES', 'Gymnesiai', 'Greek'), source_ids='S186',
       notes='check: not in Polybius, who names only the people, the Baliareis (1.67.7, 3.33.10); the author who has this form is still to be found')
nf_put(('PN-HIPPO-DIARRHYTUS', 'Hippou Akra', 'Greek'),
       notes='check: not in Polybius, who has the people, the Hippakritai (1.70.9, 1.73.3, 1.77.1, 1.82.8, 1.88.2); the author who has the form Hippou Akra is still to be found')

# C7 and C8: the colony dates, with Livy
gz.put('PN-MUTINA', source_ids='S186; S233',
       notes='A Roman stronghold by 218 BCE; a colony from 183 (Livy 39.55.6-7). Polybius 3.40.8 already calls it a Roman colony in 218, which does not agree with Livy\'s 183; both are kept as the sources have them (Session 16 audit, C7).')
nf_put(('PN-PISAURUM', 'Pisaurum', 'Latin'), source_ids='S186; S233', notes='colony of 184 BCE (Livy 39.44.10)')
nf_put(('PN-PARMA', 'Parma', 'Latin'), source_ids='S186; S233', notes='colony of 183 BCE (Livy 39.55.6-7)')
nf_put(('PN-AQUILEIA', 'Aquileia', 'Latin'), source_ids='S186; S233', notes='Latin colony of 181 BCE (Livy 40.34.2)')
nf_put(('PN-LUNA', 'Luna', 'Latin'), source_ids='S186; S233', notes='colony of 177 BCE (Livy 41.13.4-5)')
gz.sub('PN-CARTEIA', 'notes', 'A Latin colony from 171 BCE (to check)', 'A Latin colony from 171 BCE (Livy 43.3.1-4)')
gz.put('PN-CARTEIA', source_ids=(gz.get('PN-CARTEIA', 'source_ids') or 'S186') if 'S233' in (gz.get('PN-CARTEIA', 'source_ids') or '')
       else (gz.get('PN-CARTEIA', 'source_ids') or 'S186') + '; S233')
wb.save(SN)

# ---------------------------------------------------------------- Punic Wars.xlsx
wb = openpyxl.load_workbook(PW)
pos = Sheet(wb, 'Positions').index('pos_id')
ev = Sheet(wb, 'Events').index('event_id')
rt = Sheet(wb, 'Routes').index('route_id')
hy = Sheet(wb, 'Hypotheses').index('hypothesis_id')
gp = Sheet(wb, 'Gaps').index('gap_id')
sm = Sheet(wb, 'Summaries')

CN = 'Names index PN-CARTHAGO-NOVA (Cartagena; Pleiades representative point (S186))'
# F1 and C6: the label rows carry their own copy of the point (sheet Labels), so move them with the gazetteer
lab = Sheet(wb, 'Labels')
GZ = {'PN-RHODANUS': (44.437201, 4.677013), 'PN-TICINUS': (45.4219, 8.81593), 'PN-LIRIS': (41.503949, 13.582535)}
for r in range(2, lab.ws.max_row + 1):
    pid = lab.ws.cell(r, lab.col['place_id']).value
    if pid in GZ:
        lab.ws.cell(r, lab.col['lat']).value, lab.ws.cell(r, lab.col['lon']).value = GZ[pid]

# F2: Polybius added where he names the place (stated stays)
for pid, add, base in [
    ('T2a-HA-03', 'Polybius 3.13.7: Hannibal winters at New Carthage. Point: ', CN),
    ('T2a-HA-07', 'Polybius 3.15.3: the army winters at New Carthage. Point: ', CN),
    ('T2a-HA-10', 'Polybius 3.33.5: the army winters at New Carthage. Point: ', CN),
    ('T2a-HA-08', 'Polybius 3.17.1-2: Hannibal marches from New Carthage on Saguntum and begins the siege. Point: ', 'Names index PN-SAGUNTUM (Sagunto; Pleiades representative point (S186))'),
    ('T2a-PS-01', 'Polybius 3.41.4: Scipio sails from Pisae. Point: ', 'Names index PN-PISAE (Pisa; Pleiades representative point (S186))'),
]:
    pos.put(pid, source_ids='S196; S186', coordinate_basis=add + base)
pos.put('T2a-SE-01', source_ids='S196; S225; S186',
        coordinate_basis='Polybius 3.41.3 and 3.61.9 put Sempronius at Lilybaeum. Point: Names index PN-LILYBAEUM (Marsala; Pleiades representative point (S186))')
# F2: dropped to inferred, low
for pid, why, base in [
    ('T2a-HA-01', 'Polybius 3.13.3-5 has the army choose him and names no place; New Carthage as his seat in 221 is inferred (inferred, low). Point: ', CN),
    ('T2a-HA-16', 'Polybius uses Narbo only as a distance mark (3.39.7-8) and Livy 21.24 names Iliberris and Ruscino on this road; Narbo as a stop is inferred (inferred, low). Point: ', 'Names index PN-NARBO (Narbonne; Pleiades representative point (S186))'),
    ('T2a-HD-02', 'Livy 21.61.1 has Hasdrubal cross the Ebro and names no place; Dertosa as the crossing is inferred (inferred, low). Point: ', 'Names index PN-DERTOSA (Tortosa; Pleiades representative point (S186))'),
    ('T2a-SE-02', 'Rhegium is the adopted reading of PWH-50 (Walbank, after De Sanctis), itself rated low; no source names the place (inferred, low). Point: ', 'Names index PN-RHEGIUM (Reggio Calabria; Pleiades representative point (S186))'),
    ('T2a-HD-01', 'Polybius 3.33.14 leaves Hasdrubal "in Spain" and neither he nor Livy names the place; New Carthage is inferred (inferred, low). Point: ', CN),
]:
    pos.put(pid, position_method='inferred', overall_confidence='low', coordinate_confidence='low', coordinate_basis=why + base)

# F3: the place the pane prints
PLACE = {
    'HA-06': 'On the Tagus, probably near Toledo (the ford is not located)',
    'CP-01': 'On the Tagus, probably near Toledo (the ford is not located)',
    'CP-02': 'On the Tagus, probably near Toledo (the ford is not located)',
    'HA-21': 'St-Nazaire-en-Royans, where the ascent begins (Lazenby\'s reading)',
    'HA-22': 'Gorges de la Bourne, by Choranche (Lazenby\'s reading)',
    'AL-02': 'Gorges de la Bourne, by Choranche (Lazenby\'s reading)',
    'HA-23': 'Villard-de-Lans, the Allobroges\' town (Lazenby\'s reading; others say Grenoble)',
    'AL-01': 'Villard-de-Lans, the Allobroges\' town (Lazenby\'s reading; others say Grenoble)',
    'HA-24': 'Near Tencin, up the Isere (Lazenby\'s reading)',
    'AG-01': 'Near Tencin, up the Isere (Lazenby\'s reading)',
    'HA-25': 'The gorge between Pontcharra and La Rochette (a possible site)',
    'AG-02': 'The gorge between Pontcharra and La Rochette (a possible site)',
    'HA-26': 'Aiguebelle, in the Maurienne (a possible rest-day site)',
    'HA-35': 'On the Po above the Ticinus (not located)',
    'HA-36': 'Hannibal\'s camp west of the Trebbia, by Campremoldo di Sopra (as drawn in the battle)',
    'HA-37': 'Hannibal\'s camp west of the Trebbia, by Campremoldo di Sopra (as drawn in the battle)',
    'PS-02': 'Off the mouth of the Arno, below Pisae',
    'PS-06': 'Off the mouth of the Arno, below Pisae',
    'PS-10': 'Scipio\'s camp some way west of Placentia (not located)',
    'PS-11': 'The Roman camp east of the Trebbia, near Rivergaro (as drawn in the battle)',
    'PS-12': 'The Roman camp east of the Trebbia, near Rivergaro (as drawn in the battle)',
    'SE-04': 'The Roman camp east of the Trebbia, near Rivergaro (as drawn in the battle)',
    'SE-06': 'The Roman camp east of the Trebbia, near Rivergaro (as drawn in the battle)',
    'RC-02': 'Between the Roman landing and Hannibal\'s camp (not located)',
    'NU-02': 'Between the Roman landing and Hannibal\'s camp (not located)',
    'HA-33': 'Ticinus (near Lomello, west of the Ticino)',
    'PS-09': 'Ticinus (near Lomello, west of the Ticino)',
}
for k, v in PLACE.items():
    pos.put('T2a-' + k, place_description=v)

# F6
pos.put('T1f-RJ-06', activity='Back at the camp before Lilybaeum (P 1.55.5)')
# C4
pos.put('T2a-SE-03', activity='Ariminum: Polybius has the forty days from Lilybaeum (3.68.14); Walbank reckons them from Rhegium (p. 396; Lazenby p. 55)')

# C1, C2, C3
ev.sub('PWE-44', 'summary', 'given the command at twenty-six,', 'given the command at twenty-six (Goldsworthy),')
ev.sub('PWE-44', 'notes', 'Goldsworthy p. 394;', 'Goldsworthy pp. 137, 144 (the age of 26; checked in his text, 2 Dec 2026);')
ev.sub('PWE-46', 'summary', 'Hannibal marches from New Carthage with 37 elephants and an army Polybius puts at 90,000 foot and 12,000 horse, figures historians doubt.',
       'Hannibal marches from New Carthage with an army Polybius puts at 90,000 foot and 12,000 horse, figures historians doubt; by the Rhone he has 37 elephants (Polybius 3.42.11).')
ev.sub('PWE-55', 'summary', 'On the ninth day he reaches the pass', 'On the ninth day of the final climb (as Lazenby reads it) he reaches the pass')

# C5: Sempronius's army passes Rome (Polybius 3.68.12; Goldsworthy p. 173)
rt.put('RPW-T2a-SE-03',
       **{'waypoints (lat, lon; ...)': '38.10928, 15.64393; 38.33000, 15.86000; 38.75000, 16.22000; 38.84000, 16.25000; 39.50000, 16.13000; 40.12000, 15.76000; 41.13000, 14.78000; 41.10000, 14.30000; 41.89000, 12.60000; 42.73000, 12.74000; 44.05896, 12.56319',
          'source_ids': 'S196; S199',
          'notes': 'land, computed path round the sea, passing Rome (Polybius 3.68.12 has the legions march through Rome; Goldsworthy p. 173: through, or more probably past, the city and outside the sacred boundary). Only the passing of Rome is from the sources; the rest is computed, inferred, low, and only keeps the march off the sea (Session 12; Session 17, C5).'})

# F10 and PWH-93
for r in range(2, sm.ws.max_row + 1):
    for c in range(1, sm.ws.max_column + 1):
        v = sm.ws.cell(r, c).value
        if isinstance(v, str) and 'on the site or at Megara' in v:
            sm.ws.cell(r, c).value = v.replace('curses on anyone who settles on the site or at Megara', 'curses on anyone who rebuilds Byrsa or Megara')
hy.sub('PWH-93', 'reading_a', 'put curses on anyone who settled there or at Megara', 'put curses on anyone who rebuilt Byrsa or Megara')

# F11
gp.sub('PWG-40', 'effect on the data',
       "Session 13's list of 59 events (claude/punic-wars-session13-events.md) was never approved, and the step that places 3a's forces was not run.",
       "Morgan approved Session 13's list of 59 events about noon on 2 Dec 2026 (claude/punic-wars-session13-approval.md); the step that places 3a's forces has not been run.")
gp.sub('PWG-40', 'how to close it', "Morgan approves the list (Session 13, question 5); an Opus chat places", "An Opus chat places")

# D-06
hy.put('PWH-04', confidence='low')
hy.put('PWH-04', history=(hy.get('PWH-04', 'history') or '') + ' Session 17 (Sonnet), 2 Dec 2026: Morgan set the confidence to low (register item D-06), as every other site reading is low.'
       if 'D-06' not in (hy.get('PWH-04', 'history') or '') else hy.get('PWH-04', 'history'))

# D-08: Morgan, 2 Dec 2026: "Go with Lazenby and Goldsworthy"
ED = 'Morgan, 2 Dec 2026 (register item D-08): go with Lazenby and Goldsworthy.'


def decide(pid, adopted=None, because=None, note=None):
    kw = dict(status='Decided', decided_by='Morgan', decided_on='2026-12-02', reviewed_on='2026-12-02')
    if adopted:
        kw['adopted_reading'] = adopted
    if because:
        kw['adopted_because'] = because
    h = hy.get(pid, 'history') or ''
    if 'D-08' not in h:
        kw['history'] = (h + ' ' if h else '') + 'Session 17 (Sonnet), 2 Dec 2026: ' + (note or ED)
    hy.put(pid, **kw)


decide('PWH-63', because=(hy.get('PWH-63', 'adopted_because') or '') + ' ' + ED + ' Both books are followed: Goldsworthy\'s sites lead, Lazenby\'s are named beside them.')
decide('PWH-66', because=(hy.get('PWH-66', 'adopted_because') or '') + ' ' + ED + ' The reading is theirs.')
decide('PWH-71', because='The earlier writer; and ' + ED + ' Lazenby (p. 222) leaves the Macedonians out; Goldsworthy (p. 302) says they are usually rejected because Polybius does not mention them.')
decide('PWH-67',
       adopted="b) The armies as Polybius gives them (about 80,000 Roman foot and 6,000 horse against Hannibal's 40,000 foot and 10,000 horse, as Goldsworthy p. 196 has them); the Roman dead as Livy gives them (45,500 foot and 2,700 horse), with Polybius's totals beside.",
       because=ED + ' Goldsworthy (S199 p. 213) finds Polybius\'s Roman figures confused and Livy\'s dead more plausible; Lazenby (S226 p. 84) prefers Livy\'s lower figures. Hannibal\'s own dead are Polybius\'s (about 5,700), which Goldsworthy also gives.',
       note='Morgan, 2 Dec 2026 (D-08): go with Lazenby and Goldsworthy, who prefer Livy\'s Roman dead; the two Cannae texts now lead with Livy\'s figures.')
ev.put('PWE-CN7', summary='Surrounded, the Roman foot is cut down where it stands. Livy counts 45,500 Roman foot and 2,700 horse dead, the lower figures that Goldsworthy and Lazenby prefer; Polybius counts about 70,000 dead and some 10,000 taken who had not fought in the battle, most of them in the camp. Hannibal loses about 5,700, most of them Celts.')
for r in range(2, sm.ws.max_row + 1):
    if sm.ws.cell(r, sm.col['playback_id']).value == 'cannae' and sm.ws.cell(r, sm.col['kind']).value == 'end':
        sm.ws.cell(r, sm.col['text']).value = ev.get('PWE-CN7', 'summary')
wb.save(PW)

# ---------------------------------------------------------------- the course page (C9)
CP = os.path.join(ROOT, 'courses', 'punic-wars', 'course.json')
c = json.load(open(CP, encoding='utf-8'))
for p in c['sections'][0]['playbacks']:
    if p['id'] == 'pw3-war-declared':
        p['amh'] = 'Appian, Libyca, sections 74 to 113'
    if p['id'] == 'carthage-siege':
        p['amh'] = 'Appian, Libyca, sections 114 to 135'
refs = c['page']['references']
have = {r['text'] for r in refs}
for t in [
    'Livy. *The War with Hannibal*. Translated by Aubrey de Selincourt. Harmondsworth: Penguin, 1965.',
    'Livy. *Ab urbe condita*. Books 21-30, edited and translated by B. O. Foster and F. G. Moore, Loeb Classical Library, 1929-1949; Books 39-43, translated by Canon Roberts, 1912. As encoded by the Perseus Digital Library, Tufts University.',
    'Lazenby, J. F. *Hannibal\'s War: A Military History of the Second Punic War*. Warminster: Aris and Phillips, 1978.',
    'Walbank, F. W. *A Historical Commentary on Polybius*. Vol. 1, *Commentary on Books I-VI*. Oxford: Clarendon Press, 1957.',
    'O\'Connell, Robert L. *The Ghosts of Cannae: Hannibal and the Darkest Hour of the Roman Republic*. New York: Random House, 2010.',
]:
    if t not in have:
        refs.append({'text': t})
refs.sort(key=lambda r: r['text'].lower().lstrip('*'))
json.dump(c, open(CP, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
open(CP, 'a', encoding='utf-8').write('\n')
print('done')
