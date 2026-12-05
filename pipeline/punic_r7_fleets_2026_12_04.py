"""R-7 of Morgan's map review of 4 Dec 2026: `pw1-fleets` (section 1c), issues F1 to F4. Safe to run any number of times: every row is found
by its id and written with the same values; nothing is added twice.

    python3 pipeline/punic_r7_fleets_2026_12_04.py

F1 (every movement and clash named on the page). R-2's coverage check found 13 moves of more than a symbol's width named by no event,
callout or retreat box, and two forces that come on after the opening with no origin. Every clash and change of hands already has its line in
the pane; the moves the pane did not name were Hannibal sailing home (T1c-CF-02), the fall back to the Lipari Islands (T1c-CF-05) and the new
Carthaginian fleet of 256 (T1c-CF-06). So: a callout on each of the 13 rows, one sentence in three leg texts, an origin for the Roman army and
for Hamilcar, and `lifecycle.strict` on the page. Every line is from rows already settled (their events, steps and sources); the passages of
Polybius named were read again for this (Perseus: Shuckburgh's translation, and the Greek for the section numbers, book 1, 24-26).

Morgan's answers (4 Dec 2026): T1c-CF-06 "Keep, say it": the stop at Carthage stays, and its box says that no source names where the fleet of
256 gathered. F3 "Keep the ship mark": the exporter marks a land force's step `aboard` where its place is out at sea (tools/export_battles.py,
offshore()); no workbook row is needed for it.

No position moves; no rating changes; no new id. The four end states stay `stays` (the section ends on the battle, with all four forces on
the map: the fleets and the army at Ecnomus, Hamilcar at Drepana).

Then: python3 tools/export_battles.py; python3 tools/build.py; python3 tools/export_battles.py --check; python3 tools/consistency_check.py."""
import os
import openpyxl

D = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'data', 'WarMapper battle data')
W = os.path.join(D, 'Punic Wars.xlsx')
NOTE = 'R-7 (4 Dec 2026): callout written for Morgan\'s map review F1, from the row\'s own event and sources.'

# --- F1: a callout on each move the coverage check found unnamed ---------------------------------------------------------------------------
CALLOUT = {
    'T1c-RF-03': 'Scipio goes on to Sardinia, scatters some Carthaginian ships and reaches Olbia; the sources differ on whether he took it (Zonaras 8.11; Lazenby p. 74).',
    'T1c-RF-06': 'The new Roman fleet, 330 decked ships under the consuls Lucius Manlius Vulso and Marcus Atilius Regulus, puts in at Messana (Polybius 1.25.7, 1.26.11).',
    'T1c-RF-07': 'Keeping Sicily on their right, they round Cape Pachynus (Polybius 1.25.8).',
    'T1c-RF-08': 'They put in at Ecnomus, where the army is waiting (Polybius 1.25.8).',
    'T1c-RA-04': 'The consuls Atilius and Sulpicius march on Panormus, where the Carthaginians are wintering, and offer battle; the enemy will not come out (Polybius 1.24.9-10).',
    'T1c-RA-08': 'Henna and other places Carthage held are retaken the same way (Polybius 1.24.12).',
    'T1c-RA-09': 'The army comes down to Ecnomus to meet the fleet; its best men go aboard the four squadrons (Polybius 1.25.8, 1.26.5).',
    'T1c-CA-04': 'Henna, too, is betrayed to Hamilcar (Diodorus 23.9.4).',
    'T1c-CF-02': 'Hannibal sails home to Carthage with the ships he has left (Polybius 1.24.5).',
    'T1c-CF-05': 'The rest of the Carthaginian ships fall back to the Lipari Islands (Polybius 1.25.4).',
    'T1c-CF-06': ('Carthage readies a new fleet of 350 decked ships (Polybius 1.25.5, 1.25.9). No source names where it gathered: it is drawn '
                  'at Carthage.'),
    'T1c-CF-07': "Carthage's 350 decked ships touch at Lilybaeum (Polybius 1.25.9).",
    'T1c-CF-08': "From Lilybaeum they sail on and anchor off Heraclea Minoa, across the Romans' road to Africa (Polybius 1.25.9).",
}
# the row T1c-CF-06 gets the passage that does speak of the fleet (its own notes said it had none of its own)
SOURCE_PAGES = {'T1c-CF-06': 'S196 1.25.5, 1.25.9 (the fleet; not the place)'}

# --- F1: origins for the two forces that come on after the opening day ----------------------------------------------------------------------
TRACKS = {
    'T1c-RA': dict(origin='arrives', origin_sources='S196; S214',
                   origin_text='After Mylae the Romans put in on the coast of Sicily and march to relieve Segesta, close to falling (Polybius 1.24.1-2; Lazenby p. 72).'),
    'T1c-CA': dict(origin='arrives', origin_sources='S196',
                   origin_text='Hamilcar, who commands the Carthaginian land forces in Sicily, lies encamped near Panormus (Polybius 1.24.3).'),
}

# --- F1: a sentence in the leg texts for the moves no line of the pane named ----------------------------------------------------------------
LEG_ADD = {   # leg's `from` -> (sentence added, source ids)
    '-0259-06-15': ('Hannibal takes what is left of his fleet home to Carthage.', 'S196'),
    '-0256-01-01': ('The beaten Carthaginian ships fall back to the Lipari Islands.', 'S196'),
    '-0255-05-01': ("Carthage's new fleet is drawn putting out from Carthage: no source names where it gathered.", 'S196'),
}
HOW = 'R-7 (Opus), 4 Dec 2026: a sentence added for a move no line of the pane named (F1), from settled rows'


def main():
    wb = openpyxl.load_workbook(W)
    def heads(ws):
        return {c.value: i + 1 for i, c in enumerate(ws[1]) if c.value}
    def find(ws, H, key, val):
        return next((r for r in range(2, ws.max_row + 1) if ws.cell(r, H[key]).value == val), None)

    ws = wb['Positions']; H = heads(ws)
    for pid, text in CALLOUT.items():
        r = find(ws, H, 'pos_id', pid); assert r, pid
        ws.cell(r, H['callout'], text)
        if pid in SOURCE_PAGES: ws.cell(r, H['source_pages'], SOURCE_PAGES[pid])
        n = str(ws.cell(r, H['notes']).value or '')
        if NOTE not in n: ws.cell(r, H['notes'], (n + ' ' + NOTE).strip())
    print('Positions: %d callouts' % len(CALLOUT))

    ws = wb['Tracks']; H = heads(ws)
    for tid, ch in TRACKS.items():
        r = find(ws, H, 'track_id', tid); assert r, tid
        for k in ('origin', 'origin_track', 'origin_at', 'origin_text', 'origin_sources'): ws.cell(r, H[k], ch.get(k))
        assert ws.cell(r, H['end_state']).value == 'stays', tid
    print('Tracks: origins for %s' % ', '.join(TRACKS))

    ws = wb['Summaries']; H = heads(ws)
    for frm, (add, src) in LEG_ADD.items():
        r = next(r for r in range(2, ws.max_row + 1) if ws.cell(r, H['playback_id']).value == 'pw1-fleets'
                 and ws.cell(r, H['kind']).value == 'leg' and ws.cell(r, H['from']).value == frm)
        t = str(ws.cell(r, H['text']).value or '')
        if add not in t: ws.cell(r, H['text'], (t + ' ' + add).strip())
        s = [x.strip() for x in str(ws.cell(r, H['source_ids']).value or '').split(';') if x.strip()]
        if src not in s: ws.cell(r, H['source_ids'], '; '.join(s + [src]))
        h = str(ws.cell(r, H['how written']).value or '')
        if HOW not in h: ws.cell(r, H['how written'], (h + '; ' + HOW).strip('; '))
    print('Summaries: %d leg texts' % len(LEG_ADD))

    ws = wb['Playback settings']; H = heads(ws)
    key = 'lifecycle.strict'
    r = next((r for r in range(2, ws.max_row + 1) if ws.cell(r, H['playback_id']).value == 'pw1-fleets' and ws.cell(r, H['setting']).value == key), None)
    if r is None:
        r = max(r for r in range(2, ws.max_row + 1) if ws.cell(r, H['playback_id']).value == 'pw1-fleets') + 1; ws.insert_rows(r)
    for k, v in (('playback_id', 'pw1-fleets'), ('setting', key), ('value', True),
                 ('what it does', 'The lifecycle check (SR-55) fails, rather than warns, on a force with no origin or a move with no name'),
                 ('why', 'Morgan, map review of 4 Dec 2026 (F1); R-7 (4 Dec 2026)')): ws.cell(r, H[k], v)
    print('Playback settings: lifecycle.strict on pw1-fleets')
    wb.save(W)


if __name__ == '__main__':
    main()
