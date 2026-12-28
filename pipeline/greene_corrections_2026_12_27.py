"""Morgan's corrections of 27 December 2026 to the HIST 340 Greene chapter (D-173, D-282, D-195, D-257, D-293, D-297, D-338, D-429).
Rows only, found by id or by their old words; safe to run twice.

  1. View 1 of the lead-up: the dated "14 Oct" line loses its dash and indent too (kind `plain`).
  2. The plan arrow toward Ninety Six (GL-MO-P2): its tip moves along the straight line to the town. No other place moves.
  3. The name SOUTH CAROLINA on Cowpens's regional map.
  4. Unit sizes: Tarleton at Cowpens III, Gen. Morgan's command X, Williams III, Lee's Legion (1781) III.
  5. Two lines of Guilford's box.
  6. "Draft" comes off the three pages' review notes, at his approval of the wording. No method, confidence or precision changes.
  7. "arrmy" to "army" in View 4 of the lead-up.

  python3 pipeline/greene_corrections_2026_12_27.py
"""
import os, re, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'tools'))
import data_io

RW, SN = 'Revolutionary War', 'Sources and notes'
LU, CP, CA, GU, SC = 'greene-lead-up-1780', 'cowpens', 'greene-carolina-campaign', 'guilford-courthouse', 'greene-sc-1781'
APPROVED = 'Approved by Morgan (27 Dec 2026)'


def rows(book, sheet):
    for s, head, rr in data_io.read(book):
        if s == sheet: return [r if isinstance(r, dict) else dict(zip(head, r)) for r in rr]
    raise KeyError(sheet)


def swap(table, key, col, old, new):
    """replace one piece of text in one cell; nothing to do if the new text is there already"""
    v = str(table.get(key)[col])
    if old not in v:
        assert new in v, '%s %s: neither the old nor the new text is there' % (key, col)
        return
    assert v.count(old) == 1, '%s %s: the old text is there %d times' % (key, col, v.count(old))
    table.set(key, **{col: v.replace(old, new)})


# ---- 1 and 7: the lead-up's box lines
V = data_io.table(RW, 'View lines')
V.set((LU, 1, 3), kind='plain')
swap(V, (LU, 4, 3), 'text', "The arrmy's location", "The army's location")

# ---- 2: the arrow toward Ninety Six
P = data_io.table(RW, 'Positions')
P.set('GL-MO-P2', lat=34.205, lon=-81.994,
      coordinate_basis="Schematic: no letter names a post. At Morgan's request of 27 Dec 2026 the arrow's tip stands just clear of Ninety Six, "
                       "on the straight line from Gen. Morgan's symbol to the town. It is not an ordered attack: the orders of 16 Dec name no post "
                       "and order none (GRH38). The arrow stands for the threat Gen. Morgan's command posed, which Cornwallis named himself (S166 p. 996)")
H = data_io.table(RW, 'Hypotheses')
swap(H, 'GRH38', 'adopted_reading', 'stopping half way', 'its tip just clear of the town (Morgan, 27 Dec 2026)')

# ---- 3: South Carolina on Cowpens's regional map, in the style of the same name on the other three pages. No `recon` cell: with one, every page
# that borrows the sc-1775 map would take the name too. pipeline/battlefile.py lets such a name lie on the regional map, far from the battlefield.
L = data_io.table(RW, 'Labels')
if not any(r['playback_id'] == CP and r['text'] == 'SOUTH CAROLINA' for r in rows(RW, 'Labels')):
    L.add({'playback_id': CP, 'text': 'SOUTH CAROLINA', 'lat': 33.22, 'lon': -80.8, 'level': 0, 'kind': 'area', 'show': 'recon'})

# ---- 4: unit sizes
U = data_io.table(RW, 'Units')
U.set('C-BR-TARL', echelon='Regiment', symbol_code='10061000171211000000')
U.set('C-US-MORGAN', echelon='Brigade', symbol_code='10031000181211000000')
U.set('GL-MO', echelon='Brigade')
U.set('GC-WL', echelon='Regiment')
U.set('GS-LE', echelon='Regiment')
T = data_io.table(RW, 'Tracks')
T.set((LU, 'GL-MO'), echelon='brigade')
T.set((CA, 'GC-WL'), echelon='regiment')
T.set((SC, 'GS-LE'), echelon='regiment')
S = data_io.table(RW, 'Playback settings')
swap(S, (CP, 'groups'), 'value', '"label": "Morgan\'s detachment", "echelon": "corps"', '"label": "Morgan\'s detachment", "echelon": "brigade"')
swap(S, (CP, 'groups'), 'value', '"label": "Tarleton\'s detachment", "echelon": "corps"', '"label": "Tarleton\'s detachment", "echelon": "regiment"')
swap(S, (CA, 'handoff.units'), 'value', '"label": "Morgan\'s detachment", "echelon": "corps"', '"label": "Morgan\'s detachment", "echelon": "brigade"')
swap(S, (CA, 'handoff.units'), 'value', '"label": "Tarleton", "echelon": "battalion"', '"label": "Tarleton", "echelon": "regiment"')
D = data_io.table(SN, 'Chapter display')
opening = ('hist-340-greene', CP, 'views.opening')
swap(D, opening, 'value', '"label": "Morgan", "field": true, "echelon": "corps"', '"label": "Morgan", "field": true, "echelon": "brigade"')
swap(D, opening, 'value', '"label": "Tarleton", "field": true, "echelon": "corps"', '"label": "Tarleton", "field": true, "echelon": "regiment"')
swap(D, ('hist-340-greene', CA, 'playback.symbols.split'), 'value', '"echelon": "corps"', '"echelon": "brigade"')

H.set('GRH44', adopted_reading='A brigade, X',
      adopted_because="Morgan's word, 27 Dec 2026: make Morgan a brigade, X. The sources listed here say corps (reading a), detachment (reading b) "
                      "and division (reading c); none says brigade, so the rating stays low",
      status='Decided by Morgan, 27 Dec 2026', decided_by='Morgan', decided_on='2026-12-27', next_step='None',
      rows='GL-MO; C-US-MORGAN; GC-MO; cowpens groups, views.opening and handoff.units',
      history='Until 27 Dec 2026: XXX (reading a), at Morgan\'s word of 16 Dec 2026 (Fix 13; D-292)')
H.set('GRH45', adopted_reading='Reading b: III, a regiment',
      adopted_because="Morgan, 27 Dec 2026: Tarleton's force is a regiment, III, the size the Army staff ride prints (S95 p. 91). "
                      'Earlier, 16 Dec 2026, he kept XXX for a time: "keep the current size for Tarleton, but keep it an open item for decision to revisit later"',
      status='Decided by Morgan, 27 Dec 2026', decided_by='Morgan', decided_on='2026-12-27', next_step='None',
      history='Until 27 Dec 2026: XXX (reading a), at Morgan\'s word of 16 Dec 2026, left open')
H.set('GRH46', adopted_reading='Williams III (a regiment), Lee III (a regiment), Leslie X (a brigade)',
      adopted_because="Morgan's word, 27 Dec 2026. No source read prints a size mark for Williams or Lee, so the rating stays low; Leslie's is by strength",
      status='Decided by Morgan, 27 Dec 2026', decided_by='Morgan', decided_on='2026-12-27', next_step='None',
      history='Until 27 Dec 2026: reading a (Williams XXX, Lee II, Leslie X), proposed by Claude (Opus), Fix 13, 16 Dec 2026')

# ---- 5: Guilford's first two lines
G = data_io.table(SN, 'Chapter view lines')
G.set(('hist-340-greene', GU, 1, 1), text="**New Garden:** Lee fights Tarleton's advance guard.")
G.set(('hist-340-greene', GU, 1, 2), text='**Greene forms** two lines of militia and one of Continentals.')

# ---- 6: "draft" comes off the pages
swap(S, (LU, 'about'), 'value', 'The forces, the journey and the plans on this page are drafts placed in 12 Dec 2026; Morgan has not read their texts. ', '')

tracks = rows(RW, 'Tracks')
page_of_row = {i: t['playback_id'] for t in tracks for i in re.split(r'\s*;\s*', str(t.get('rows') or '')) if i}
page_of_place = {r['cplace_id']: r['playback_id'] for r in rows(RW, 'Control places')}
UNREAD = 'A draft: Morgan has not read it on the page.'


def fact(page, old):
    """what a review note said besides "draft" and "to review": it goes to the row's notes. None: leave the row as it is."""
    o = str(old or '')
    if page == LU and o.startswith('Draft'):
        f = re.sub(r'^Draft(\.|:)\s*', '', o)
        return re.sub(r';\s*Morgan has not read it( on the page)?', '', f)
    if page == LU and o.endswith(UNREAD): return o[:-len(UNREAD)].strip()
    if page == SC and 'a draft; Morgan to review' in o: return o.replace(': a draft; Morgan to review', '')
    if page == CA and o.endswith('; Morgan to review'): return o[:-len('; Morgan to review')]
    return None


counts = {}
for sheet, key, page in (('Positions', 'pos_id', lambda r: page_of_row.get(r['pos_id'])),
                         ('Clashes', 'clash_id', lambda r: r['playback_id']),
                         ('Control', 'control_id', lambda r: page_of_place.get(r['cplace_id']))):
    table = data_io.table(RW, sheet)
    for r in rows(RW, sheet):
        p = page(r); f = fact(p, table.get(r[key])['review_status'])
        if f is None: continue
        f = f.rstrip(' .'); f = f[0].upper() + f[1:] + '.'
        notes = str(table.get(r[key]).get('notes') or '').strip()
        if notes and not notes.endswith(('.', '"', ')')): notes += '.'
        table.set(r[key], review_status=APPROVED, notes=(notes + ' ' + f).strip())
        counts[(p, sheet)] = counts.get((p, sheet), 0) + 1

C = data_io.table(RW, 'Control places')
for i in ('GLP35', 'GLP36', 'GLP37'):
    v = str(C.get(i)['notes'])
    if v.endswith(UNREAD): C.set(i, notes=v[:-len(UNREAD)].strip())

data_io.save()
for k, n in sorted(counts.items()): print('%-26s %-10s %d rows now "%s"' % (k + (n, APPROVED)))
