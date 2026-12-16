"""HIST 340 Greene chapter, Fix 13 (Opus, 16 Dec 2026): unit sizes and the Militia mark.

Morgan, 15 Dec 2026, 18:44 PT: "Morgan's unit size appears to be one dot, a platoon. That is wrong. Marion's unit size is incorrect too. Why is Marion
labeled as artillery unit symbol? Put 'Militia' inside the unit box, with no unit size symbol above unless it's known." "Make Morgan's unit symbol a corps:
'XXX' unless scholarship disputes this." Cowpens: "Both Morgan and Tarleton unit size symbology are not accurate. Need the correct unit size."
Morgan, 16 Dec 2026, 06:30 PT, to the questions: "XXXX = Army (Greene), XXX = Corps (Morgan), XX = Division, X = Brigade, II = Battalion (Marion). Militia and
Partisans are not normal military units and can either have no symbol or use 'II'. For all Revolutionary War maps use this hierarchy"; Morgan and Tarleton at
Cowpens both XXX; the Militia mark on all militia in this chapter (the standard pages keep their marks).

1. Schemas: Units.branch "Militia", Units.echelon and Tracks.echelon "Unstated" (a militia body with no size mark), Tracks.echelon "corps", Chapter display
   "playback.symbols.marks".
2. Sizes, on the chapter's five pages: no force is left with a dot or a cavalry body with two dots, which are not in Morgan's hierarchy.
3. The Militia mark: in the rows of the two preview-only pages (Marion, Sumter); on Cowpens and Guilford by the chapter file only.
4. GL-MO's note, which carried the Southern Army's strength (a slip of the Session 3 copy), says Morgan's own.
5. Hypotheses GRH44 to GRH46: each mark's basis and the readings against it.
6. The chapter's key on the lead-up, so that its key says what the marks mean.
Run once from the repository root; safe to run again. No position, method, confidence or precision_m is touched.
"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import data_io

REV = 'Revolutionary War'; SN = 'Sources and notes'; CH = 'hist-340-greene'
MARKS = {   # drawn as militia when the page is opened from the chapter; a body the rows call a battalion keeps II, one they call a brigade or a regiment has no mark
    'cowpens': {'C-US-PICK': 'unstated', 'C-US-BRAN': 'unstated', 'C-US-THOM': 'unstated', 'C-US-HAYS': 'unstated',
                'C-US-MCD': 'battalion', 'C-US-CUN': 'battalion', 'C-US-TRIP': 'battalion'},
    'guilford-courthouse': {'G-US-EATON': 'unstated', 'G-US-BUTLER': 'unstated', 'G-US-LAWS': 'unstated', 'G-US-STEV': 'unstated'}}
WHY = {'cowpens': 'Fix 13, 16 Dec 2026 (Morgan: "All militia in this chapter"): the bodies the sources call militia or state volunteers (S95 pp. 92-93, 139) are drawn in the Militia frame from the chapter only',
       'guilford-courthouse': 'Fix 13, 16 Dec 2026 (Morgan: "All militia in this chapter"): the four militia brigades (S138 pp. 34, 132) are drawn in the Militia frame from the chapter only'}


def schema():
    def add(sheet, col, words, note=None):
        p = os.path.join(data_io.schema_dir(), sheet + '.csv'); rows = data_io.read_file(p)
        for r in rows:
            if r[0] != col: continue
            have = [x.strip() for x in r[3].split(';')]
            for w in words:
                if w not in have: have.append(w)
            r[3] = '; '.join(have if sheet == 'Chapter display' else sorted(have, key=str.lower))
            if note and note not in r[5]: r[5] = (r[5] + '; ' if r[5] else '') + note
        data_io.write_file(p, rows)
    add('Units', 'branch', ['Militia'], 'Militia: the word Militia in the frame (Fix 13, 16 Dec 2026)')
    add('Units', 'echelon', ['Unstated'], 'Unstated: a militia body whose size no source states; no size mark (Fix 13, 16 Dec 2026)')
    add('Tracks', 'echelon', ['corps', 'unstated'])
    add('Chapter display', 'setting', ['playback.symbols.marks'])
    data_io._schema.clear(); data_io._tables.clear()


def main():
    schema()
    U = data_io.table(REV, 'Units'); T = data_io.table(REV, 'Tracks'); S = data_io.table(REV, 'Playback settings')
    # sizes
    for u in ('C-US-MORGAN', 'C-BR-TARL'):
        code = U.get(u)['symbol_code']; U.set(u, {'echelon': 'Corps', 'symbol_code': code[:8] + '22' + code[10:]})
    for u in ('C-US-WASH', 'C-US-3LD', 'C-BR-LEGC', 'G-US-WASH', 'G-US-LEEC', 'G-BR-TARL'): U.set(u, {'echelon': 'Battalion'})
    for page, u, e in (('greene-carolina-campaign', 'GC-WL', 'Corps'), ('greene-lead-up-1780', 'GL-MO', 'Corps'), ('greene-lead-up-1780', 'GL-LE', 'Brigade'),
                       ('greene-lead-up-1780', 'GL-MA', 'Battalion'), ('greene-sc-1781', 'GS-LE', 'Battalion'), ('greene-sc-1781', 'GS-MA', 'Battalion'),
                       ('greene-sc-1781', 'GS-SU', 'Battalion')):
        U.set(u, {'echelon': e}); T.set((page, u), {'echelon': e.lower()})
    for u in ('GL-MA', 'GS-MA', 'GS-SU'): U.set(u, {'branch': 'Militia'})
    U.set('GL-MO', {'notes': '320 light infantry, 200 Virginia militia and about 80 horse when it marched (S244 p. 590 n. 2; S92 p. 755): GRH33. Its size mark: GRH44'})
    # the two pages' group symbols and hand-offs
    def j(key, f):
        v = json.loads(S.get(key)['value']); f(v); S.set(key, {'value': json.dumps(v, ensure_ascii=False)})
    j(('cowpens', 'groups'), lambda v: [x.update(echelon='corps') for x in v])
    j(('cowpens', 'handoff.units'), lambda v: [x.update(echelon='corps') for x in v])
    def camp(v):
        for x in v:
            if x['track'] == 'C-US-HQ': x['echelon'] = 'corps'
            if x['track'] == 'C-BR-HQ': x['echelon'] = 'battalion'   # what got away with him was Legion cavalry
    j(('greene-carolina-campaign', 'handoff.units'), camp)
    # the Militia mark on the two standard battles, from the chapter only
    D = data_io.table(SN, 'Chapter display')
    for p, m in MARKS.items():
        val = json.dumps({u: {'branch': 'militia', 'echelon': e} for u, e in m.items()})
        row = {'chapter_id': CH, 'playback_id': p, 'setting': 'playback.symbols.marks', 'value': val, 'why': WHY[p]}
        if not D.has((CH, p, row['setting'])): D.add(row)
        else: D.set((CH, p, row['setting']), {'value': val, 'why': WHY[p]})
    k = (CH, 'greene-lead-up-1780', 'playback.key.standard')   # the lead-up's key had no row for forces, so it could not say what a size mark or the Militia frame is
    if not D.has(k): D.add({'chapter_id': k[0], 'playback_id': k[1], 'setting': k[2], 'value': 'True', 'why': "Fix 13, 16 Dec 2026: the chapter's key on the lead-up too, as on the other pages (Fix 10); it carries the size marks and the Militia frame"})
    H = data_io.table(REV, 'Hypotheses')
    by = dict(confidence='low', status='Adopted at Morgan\'s word, 16 Dec 2026 (Fix 13); the evidence read by Claude (Opus)', decided_by='Morgan', decided_on='2026-12-16', battle_id='')
    for h in (
        dict(hypothesis_id='GRH44', question='What size mark should Morgan\'s command carry, December 1780 to January 1781?',
             reading_a='A corps, XXX: "Morgan\'s corps" (Ward, S92 p. 755; Tarleton, S97, and Cornwallis, 18 Dec 1780, in S95 pp. 113 and 172); "light corps" and "corps of light infantry and dragoons" (Skinner, S144 pp. 8 and 155)',
             reading_b='A detachment: "The object of this detachment" (Greene\'s orders, 16 Dec, S244 p. 589); "a large detachment from this Army" (to Few, S244 p. 586); the editors, p. 588',
             reading_c='A division: "I shall be with the Division upon the Pedee, and Genl Morgan will command the other" (Greene, 18 Dec, S244 p. 599)',
             evidence_for='No source read disputes the word corps. It is the word of both British commanders, of Ward and of Skinner.',
             evidence_against='In 1780 corps meant any body of troops, not a formation of divisions. In Greene\'s orders "a Corps of Light Infantry" is one part of the command, beside the militia and Washington\'s dragoons (S244 p. 589). He also called it "a flying army" (S244 p. 588). Its strength was about 600 when it marched (GRH33) and 800 to 1,100 at the Cowpens (CH03), a regiment by modern numbers.',
             adopted_reading='Reading a: XXX, as a mark of rank; the key says the marks are not head-counts',
             adopted_because='Morgan\'s hierarchy for the Revolutionary War maps (16 Dec 2026)', rows='GL-MO; C-US-MORGAN; cowpens groups and handoff.units', source_ids='S244; S92; S95; S97; S144', next_step='None', **by),
        dict(hypothesis_id='GRH45', question='What size mark should Tarleton\'s force at the Cowpens carry?',
             reading_a='A corps, XXX, like Morgan\'s: Ward has Morgan "nearly equal in numbers to Tarleton\'s corps" (S92 p. 755); "Tarleton\'s corps" (Bearss, S107 p. 7); "the corps of light troops" (Tarleton, S97, in S95 p. 188)',
             reading_b='A regiment, III: the Army staff ride\'s order of battle, 1,126 men (S95 p. 91)', reading_c='A detachment (S95 p. 27; the rows until Fix 13)',
             evidence_for='About 1,100 men against about 1,040 (S92 p. 755): the same word and nearly the same strength on both sides, so the same mark',
             evidence_against='S95 p. 91 is the one source read that prints a size mark for the whole force, and it prints III. The same charts give III to Howard (350), Pickens (650) and Washington (72 and 45) (S95 pp. 92-94); the page draws Howard and Washington II.',
             adopted_reading='Reading a: XXX, as a mark of rank', adopted_because='Morgan, 16 Dec 2026: both XXX. Told of the staff ride\'s III, he kept it for now: "keep the current size for Tarleton, but keep it an open item for decision to revisit later"',
             rows='C-BR-TARL; cowpens groups and handoff.units', source_ids='S92; S95; S97; S107', next_step='OPEN: Morgan to revisit. XXX like Morgan\'s, or the staff ride\'s III (and then whether Morgan\'s own mark should match)', **dict(by, status='OPEN, for Morgan to revisit (16 Dec 2026); XXX drawn meanwhile')),
        dict(hypothesis_id='GRH46', question='What size marks should Williams\'s light corps, Lee\'s Legion and Leslie\'s expedition carry, which were drawn with a dot?',
             reading_a='Williams XXX (the "light corps", 700 men: Ward, S92 p. 773), Lee II (a legion of horse and foot), Leslie X (2,500 men: S148 p. 73; S92 p. 753)', reading_b='No mark', reading_c='',
             evidence_for='The dot is not in Morgan\'s hierarchy of 16 Dec 2026, which he set for every Revolutionary War map; Williams took over the light corps when Morgan went home (S181 p. 69)',
             evidence_against='No source read prints a size mark for any of the three. Leslie\'s is by strength, not by a word in a source.',
             adopted_reading='Reading a', adopted_because='The nearest rank in Morgan\'s hierarchy', rows='GC-WL; GS-LE; GL-LE', source_ids='S92; S148; S181',
             next_step='Morgan to confirm: these three are Claude\'s readings of his hierarchy', **dict(by, status='Proposed by Claude (Opus), Fix 13, 16 Dec 2026', decided_by='', decided_on=''))):
        if H.has(h['hypothesis_id']): H.set(h['hypothesis_id'], {k: v for k, v in h.items() if k != 'hypothesis_id'})
        else: H.add(h)
    data_io.save()


if __name__ == '__main__':
    main()
