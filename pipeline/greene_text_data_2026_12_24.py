"""HIST 340 Greene: text and data rows from the Decision Register (24 Dec 2026).

Morgan, 24 Dec 2026: D-141 "per your recommendations"; the Session 6 audit rows and D-356, D-358 "approved"; D-359 "approved unless changes
something newer" (the newer change to line 7.2 is Fix 20's "Stewart", which is kept). Prompt: claude/decision-register-24dec-prompts.md,
session A. The audit rows' old ids clashed with Fix 8b, 9 and 11, so they are renumbered: D-251..D-254, D-259 (audit) are now D-445..D-449,
and D-265 (audit) is D-450 (a record only: no row here).

The draft line taken off greene-sc-1781 (D-141): "A draft: Morgan has not read its texts." (opening text) and "A draft, placed on 11 Dec 2026
from the event list Morgan approved that day; he has not read its texts." (About). The review_status of its rows is unchanged.

Run once, from the repo root: python3 pipeline/greene_text_data_2026_12_24.py
"""
import json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'tools'))
import data_io

SN, RW = 'Sources and notes', 'Revolutionary War'
TODAY = '24 Dec 2026'


def swap(T, key, col, old, new):
    text = T.get(key, col)
    assert text.count(old) == 1, '%s %s %s: expected %r once' % (T.sheet, key, col, old)
    T.set(key, {col: text.replace(old, new)})


def note(T, key, col, text):
    T.set(key, {col: (T.get(key, col) + ' ' + text).strip()})


# ---- D-141: the draft line on the 1781 page
P = data_io.table(RW, 'Playbacks')
swap(P, 'greene-sc-1781', 'opening_text', ' A draft: Morgan has not read its texts.', '')
S = data_io.table(RW, 'Playback settings')
about = json.loads(S.get(('greene-sc-1781', 'about'), 'value'))
old = 'A draft, placed on 11 Dec 2026 from the event list Morgan approved that day; he has not read its texts. '
assert sum(a.startswith(old) for a in about) == 1
S.set(('greene-sc-1781', 'about'), value=json.dumps([a.replace(old, '') for a in about], ensure_ascii=False))

# ---- D-445 (audit D-251): four data and text fixes
O = data_io.table(SN, 'Objective status')
swap(O, 'GOS-1-CR2', 'why', 'Cowpens cost him about 600 men and his light troops', 'Cowpens cost him over 900 men, 600 of them taken, and his light troops')
note(O, 'GOS-1-CR2', 'how written', '%s (D-445): 329 combat casualties and 600 captured unwounded (S148 p. 126).' % TODAY)
G = data_io.table(SN, 'Chapter gates')
swap(G, 'GRG0', 'verdict_why', "Greene's is smaller, only half Continental, and", "Greene's is smaller, with fewer than a thousand Continentals, and")
note(G, 'GRG0', 'how written', '%s (D-445): 949 Continentals of about 1,500 fit (S148 p. 74).' % TODAY)
M = data_io.table(RW, 'Summaries')
i = [r for r in M.rows if r[M.head.index('playback_id')] == 'greene-lead-up-1780' and '(10 to 25 Nov)' in r[M.head.index('text')]]
assert len(i) == 1
i[0][M.head.index('text')] = i[0][M.head.index('text')].replace('(10 to 25 Nov)', '(early to late November)')
Q = data_io.table(RW, 'Positions')
Q.set('GL-SA-01', end_earliest='1780-11-05', end_latest='1780-11-05')
Q.set('GL-SA-03', start_earliest='1780-11-28', start_latest='1780-11-28')
swap(Q, 'GL-SA-03', 'notes', 'Start 25 Nov is inferred', 'Start 28 Nov is inferred')

# ---- D-446 (audit D-252): two ratings
Q.set('GL-GR-P2', coordinate_confidence='low', overall_confidence='low')
Q.set('GL-SA-01', time_basis=('Both days are inferred. Gates sent the troops from Hillsborough toward the fords of the Yadkin in early November '
                              '(S244 p. 545 n. 2, the editors, after Rankin); the day they marched is not in the sources read: shown to 5 Nov. '
                              'The first draft had them here until 20 Nov, which the audit found wrong'))

# ---- D-447 (audit D-253): Gate IV's closing line. The historian is not named in the reader's text (Fix 21b); S148 is Coakley and Conn.
C = data_io.table(SN, 'Chapter plans')
assert C.get('GRP4-US', 'basis') == ''
C.set('GRP4-US', basis='One account (S148 p. 76)')

# ---- D-448 (audit D-254): Gate III
swap(O, 'GOS-3-US3', 'why', 'Partisans took', 'Marion, Sumter and Lee took')
note(O, 'GOS-3-US3', 'how written', "%s (D-448): Lee's Legion, a Continental corps, took Granby and shared Watson and Motte with Marion (S148 p. 129)." % TODAY)

# ---- D-449 (audit D-259): the credit of the lines on sc-1775. About half their length is today's state lines.
R = data_io.table(RW, 'Reconstructions')
swap(R, 'sc-1775', 'about', 'and the main roads and boundary lines carried with them.',
     "and the main roads and boundary lines carried with them. The boundary lines are Mouzon's where he draws them; elsewhere they are today's "
     "state lines (Natural Earth): the Savannah, the Tugaloo, and the lines west of the 1772 line and of 81.7 W.")
swap(R, 'sc-1775', 'credit', 'fitted with Natural Earth;', "fitted with Natural Earth; boundary lines he does not draw are today's state lines (Natural Earth);")

# ---- D-356, D-358, D-359: three lines of the 1781 page's boxes
V = data_io.table(SN, 'Chapter view lines')
k = lambda v, o: ('hist-340-greene', 'greene-sc-1781', v, o)
assert V.get(k(1, 2), 'at') == '1781-04-07'
V.set(k(1, 2), at='1781-04-19')
note(V, k(1, 2), 'how written', "%s (D-356): lit from 19 Apr, when Greene is before Camden, so the number stays off Rawdon's name." % TODAY)
assert 'Monck' in V.get(k(6, 1), 'text')
V.set(k(6, 1), text="**Biggin Church**, 16 Jul: the British sortie is beaten back; they burn their stores and leave Monck's Corner by night.")
note(V, k(6, 1), 'how written', '%s (D-358): the British left Monck\'s Corner; the sortie did not come from it.' % TODAY)
swap(V, k(7, 2), 'text', '**Rawdon sails**', '**Rawdon sails from Charleston**')
note(V, k(7, 2), 'how written', '%s (D-359).' % TODAY)

data_io.save()
