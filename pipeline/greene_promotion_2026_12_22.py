"""22 Dec 2026: the HIST 340 Greene chapter is promoted to the course page (Session 7 of the Greene preview; Morgan's prompt
claude/hist-340-greene-promotion-prompt.md is the approval). Takes "preview" out of what a visitor reads and lets search engines
list the chapter. Words only: no position, route, method, confidence or precision_m. Run once, from the repo's root."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'tools'))
import data_io

C = data_io.table('Sources and notes', 'Chapters')
C.set('hist-340-greene', title="Greene's southern campaign, 1780 to 1781", noindex=False,
      notes=C.get('hist-340-greene')['notes'] + ' Promoted 22 Dec 2026 (Session 7; Morgan\'s prompt): listed on the HIST 340 course page in place of the three South Carolina items; "(preview)" removed.')

P = data_io.table('Revolutionary War', 'Playbacks')
for pid in ('greene-lead-up-1780', 'greene-sc-1781'):
    old = P.get(pid)['subtitle']; assert old.endswith(' (preview)'), old
    P.set(pid, subtitle=old[:-len(' (preview)')])

S = data_io.table('Revolutionary War', 'Playback settings')
for key, was, now in ((('greene-sc-1781', 'page_title'), ' (preview)', ''), (('greene-sc-1781', 'about'), ', as a preview for HIST 340', '')):
    old = S.get(key)['value']; assert old.count(was) == 1, (key, old)
    S.set(key, value=old.replace(was, now))

data_io.save()
