"""HIST 340 Greene chapter, Fix 10 (Sonnet, 15 Dec 2026): Cowpens and Guilford Courthouse join the chapter.

Morgan, 15 Dec 2026, 07:54 PT: "Add the other South Carolina Battle Maps into this sequence. Cowpens after 1. Guilford Courthouse."
Read as (reading c): lead-up, Cowpens, the campaign (which ends on Guilford), Guilford Courthouse, greene-sc-1781.
Run once from the repository root:
    python3 pipeline/greene_chapter_fix10_2026_12_15.py
Safe to run again: each change sets a cell to its new value, adds a row that is not there yet, or removes a row that is there. Chapter sheets only
(Chapters, Chapter display, Chapter gates); no row of any war's sheets and no position is touched.

Morgan's answers, 15 Dec 2026 (AskUserQuestion, after the chain was built):
  gates: "Gate II after Guilford (Recommended)": Gate II (GRG2) moves from the campaign's end to Guilford Courthouse's end; the campaign ends on a
         plain Next; no gate after Cowpens; Gate I (GRG1, at the campaign's first moment, where it never shows) is left as it is.
  links: "Remove both; Guilford shows \"battle ahead\" (Recommended)": the campaign's two "Open the full battle" links (battle_links) and its
         clashes.result (CGC09 drawn with its result) go, so Next and Back do the job and the mark is the standard "battle ahead" (SR-60).
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import data_io

S = 'Sources and notes'; CH = 'hist-340-greene'
ORDER = 'greene-lead-up-1780; cowpens; greene-carolina-campaign; guilford-courthouse; greene-sc-1781'
NOTE = (' Fix 10, 15 Dec 2026 (Morgan, 07:54 PT, "Add the other South Carolina Battle Maps into this sequence. Cowpens after 1. Guilford Courthouse."): '
        'cowpens and guilford-courthouse join the order (lead-up, Cowpens, campaign, Guilford Courthouse, greene-sc-1781); each opens on its own view.')
WHY = {
    'playback.key.standard': 'Fix 10, 15 Dec 2026: the chapter\'s key on every page of the chapter, this war\'s symbols (item 4 of 10 Dec 2026)',
    'playback.key.side_words': 'Fix 10, 15 Dec 2026: the key names the sides in this war\'s words (item 4), as the other pages',
    'playback.presenter.offer': 'Fix 10, 15 Dec 2026: presenter mode on every page of the preview (item 7), as the other pages',
}
PAGES = ('cowpens', 'guilford-courthouse')
CAMP = 'greene-carolina-campaign'
GUILFORD_END = '1781-03-15 16:15'   # Guilford Courthouse's last minute (its time.end 1781-03-15T16:15)


def main():
    ch = data_io.table(S, 'Chapters')
    cur = ch.get(CH, 'notes')
    cells = {'order': ORDER}
    if 'Fix 10, 15 Dec 2026' not in cur: cells['notes'] = cur.rstrip() + NOTE
    ch.set(CH, cells)
    t = data_io.table(S, 'Chapter display')
    for pb in PAGES:
        for setting, why in WHY.items():
            key = (CH, pb, setting)
            if t.has(key): t.set(key, {'value': 'True', 'why': why})
            else: t.add({'chapter_id': CH, 'playback_id': pb, 'setting': setting, 'value': 'True', 'why': why})
    for setting in ('battle_links', 'clashes.result'):   # the campaign's own "Open the full battle" links and Guilford's result mark: gone (Morgan's answer)
        if t.has((CH, CAMP, setting)): t.remove((CH, CAMP, setting))
    g = data_io.table(S, 'Chapter gates')   # Gate II: after the page whose events it scores (the scorecard reaches 15 Mar and its text gives Guilford's result)
    g.set('GRG2', {'playback_id': 'guilford-courthouse', 'at': GUILFORD_END})
    data_io.save()


if __name__ == '__main__':
    main()
