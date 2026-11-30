"""30 Nov 2026: the fixes Morgan approved from the Session 6 audit of the South Carolina storyline (claude/sc-storyline-session6-audit.md in the
Project). Workbook changes only; safe to run again. Then: python3 tools/export_battles.py && python3 tools/build.py

Wording (Morgan, 30 Nov: "Fix this"):
- A1  the campaign's dates on the course page read 17 January to 15 March 1781, as its playback does. (The chapter text that said the campaign
      "follows when it is built" was removed by pull request 93; nothing else needed.)
- A3  the Guilford end summary: Tarleton scatters the riflemen still fighting in the woods south of the road (the American left), not "on the right".
- B5  GC-CW-03 sits 4 miles (6.44 km) due west of Beattie's Ford, as Ward p. 767 has it (it was 5.0 km). Point only; the circle stays 4 km.
- B6  Bruce's Crossroads: the clash's text says Tarleton's advance was a day's march ahead of Cornwallis's army, which the map shows 27 km away.
- B7  the campaign's opening: Leslie joins the next day (18 Jan, S166; note on GC-CW-01).
- B8  leg 4: the Dan was crossed on 13 and 14 Feb (CGH11).
- B9  the campaign's end summary is titled for the morning of 15 March, the date it is shown at.
Bookkeeping (Morgan, 30 Nov: "Make the bookkeeping changes"):
- C1  sources on the six leg texts: the sources of the events and position rows in each leg's dates.
- C2  S96 (Morgan's report) on the orientation's end summary, whose bridge rests on it.
- C3  rights_status and may_host for S161 to S182, from their own rights text.
- C4  two short quotations in coordinate notes (GC-CW-04, GC-CW-01) put in our own words.
- C5  a source named on a row's page line is on its source list (Cowpens and Guilford).
- C6  the 116 Guilford positions: review status says Morgan confirmed them all rated low (27 Nov).
- C7  Next link N01's note says the chain is built.
Not done here (they need Morgan or Opus): A2, B1, B2, B3, B4, C8, CP104's missing cross-check, and the reading of Babits and Howard's battle chapters.
"""
import math, os, re
import openpyxl

FOLDER = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'data', 'WarMapper battle data')
WAR = openpyxl.load_workbook(os.path.join(FOLDER, 'Revolutionary War.xlsx'))
SRC = openpyxl.load_workbook(os.path.join(FOLDER, 'Sources and notes.xlsx'))
LOG = []


def cols(ws):
    return {ws.cell(1, c).value: c for c in range(1, ws.max_column + 1) if ws.cell(1, c).value}


def sub(ws, C, r, col, old, new, what):
    """Replace one phrase inside one cell, and say so; refuse if it is not there exactly once (so a second run changes nothing)."""
    cell = ws.cell(r, C[col]); v = cell.value or ''
    if new in v and old not in v: return
    assert v.count(old) == 1, '%s: "%s" not found once in %s' % (what, old, v[:120])
    cell.value = v.replace(old, new); LOG.append(what)


def setv(ws, C, r, col, new, what):
    cell = ws.cell(r, C[col])
    if cell.value != new:
        cell.value = new; LOG.append(what)


def ids(text):
    return re.findall(r'S\d+', str(text or ''))


def snum(s):
    return int(s[1:])


# ---------- Summaries ----------
ws = WAR['Summaries']; C = cols(ws)
SUM = {}
for r in range(2, ws.max_row + 1):
    SUM[(ws.cell(r, C['playback_id']).value, ws.cell(r, C['kind']).value, str(ws.cell(r, C['from']).value)[:10])] = r

# A3
r = [x for k, x in SUM.items() if k[0] == 'guilford-courthouse' and k[1] == 'end'][0]
sub(ws, C, r, 'text', 'Tarleton scattering the riflemen who remain on the right', 'Tarleton scattering the riflemen still fighting in the woods south of the road', 'A3 Guilford end summary')
# B8
r = SUM[('greene-carolina-campaign', 'leg', '1781-02-06')]
sub(ws, C, r, 'text', 'On 14 Feb the army and then the light troops cross the Dan', 'On 13 and 14 Feb the army and then the light troops cross the Dan', 'B8 leg 4')
# B9
r = SUM[('greene-carolina-campaign', 'end', '1781-03-15')]
sub(ws, C, r, 'title', 'Where things stood on 14 March 1781', 'Where things stood on the morning of 15 March 1781', 'B9 campaign end title')
# C2
r = [x for k, x in SUM.items() if k[0] == 'sc-orientation' and k[1] == 'end'][0]
have = ids(ws.cell(r, C['source_ids']).value)
if 'S96' not in have:
    ws.cell(r, C['source_ids']).value = '; '.join(sorted(set(have + ['S96']), key=snum)); LOG.append('C2 S96 on the orientation end summary')

# C1: sources for each leg text, from the events and the position rows in its dates
EV = WAR['Events']; EC = cols(EV)
PO = WAR['Positions']; PC = cols(PO)
for key, r in SUM.items():
    if key[0] != 'greene-carolina-campaign' or key[1] != 'leg': continue
    lo, hi = key[2], str(ws.cell(r, C['to']).value)[:10]
    if ws.cell(r, C['source_ids']).value: continue
    found = set()
    for e in range(2, EV.max_row + 1):
        pid = str(EV.cell(e, EC['event_id']).value or '')
        d = str(EV.cell(e, EC['time_earliest']).value or '')[:10]
        if pid.startswith('CGE') and lo <= d <= hi: found |= set(ids(EV.cell(e, EC['source_ids']).value))
    for p in range(2, PO.max_row + 1):
        if not str(PO.cell(p, PC['pos_id']).value or '').startswith('GC-'): continue
        a = str(PO.cell(p, PC['start_earliest']).value or '')[:10]; b = str(PO.cell(p, PC['end_latest']).value or '')[:10]
        if a and b and a <= hi and b >= lo: found |= set(ids(PO.cell(p, PC['source_ids']).value))
    ws.cell(r, C['source_ids']).value = '; '.join(sorted(found, key=snum)); LOG.append('C1 sources for the leg from %s' % lo)

# ---------- Playbacks (B7) ----------
ws = WAR['Playbacks']; C = cols(ws)
for r in range(2, ws.max_row + 1):
    if ws.cell(r, C['playback_id']).value == 'greene-carolina-campaign':
        sub(ws, C, r, 'opening_text', 'where Leslie joins him.', 'where Leslie joins him the next day.', 'B7 campaign opening')

# ---------- Clashes (B6) ----------
ws = WAR['Clashes']; C = cols(ws)
for r in range(2, ws.max_row + 1):
    if ws.cell(r, C['clash_id']).value == 'CGC05':
        sub(ws, C, r, 'result', "Lee's dragoons cut up Tarleton's advanced guard and take an officer prisoner.",
            "Lee's dragoons cut up Tarleton's advanced guard, a day's march ahead of Cornwallis's army, and take an officer prisoner.", 'B6 Bruce\'s Crossroads clash text')

# ---------- Positions ----------
ws = WAR['Positions']; C = cols(ws)
BEATTIE_LAT, BEATTIE_LON = 35.4823, -80.9476   # Davidson College archives, as the row's own basis has it
for r in range(2, ws.max_row + 1):
    pid = ws.cell(r, C['pos_id']).value
    if pid == 'GC-CW-03':   # B5: 4 miles (6.437 km) due west
        lon = round(BEATTIE_LON - 4 * 1.609344 / (111.320 * math.cos(math.radians(BEATTIE_LAT))), 4)
        setv(ws, C, r, 'lon', lon, 'B5 GC-CW-03 moved to %.4f (4 miles due west of Beattie\'s Ford)' % lon)
    if pid == 'GC-CW-04':   # C4
        sub(ws, C, r, 'coordinate_basis', "('the dam was probably built partially on the ford')", "(the dam stands on or beside the old ford)", 'C4 GC-CW-04 note')
    if pid == 'GC-CW-01':   # C4
        v = str(ws.cell(r, C['coordinate_basis']).value)
        if "'camped here briefly in January 1781'" in v:
            sub(ws, C, r, 'coordinate_basis', "Cornwallis 'camped here briefly in January 1781'", 'it records a brief camp of Cornwallis here in January 1781', 'C4 GC-CW-01 note')
    # C5: a source on the page line is on the source list (Cowpens and Guilford)
    if str(pid).startswith(('CP', 'GP')):
        have = ids(ws.cell(r, C['source_ids']).value)
        extra = [s for s in ids(ws.cell(r, C['source_pages']).value) if s not in have]
        if extra:
            ws.cell(r, C['source_ids']).value = '; '.join(sorted(set(have + extra), key=snum)); LOG.append('C5 %s gains %s' % (pid, ', '.join(sorted(set(extra), key=snum))))
    # C6: Guilford
    if str(pid).startswith('GP'):
        setv(ws, C, r, 'review_status', 'Rated low, confirmed by Morgan (27 Nov 2026)', 'C6 %s review status' % pid)

# ---------- Next links (C7) ----------
ws = WAR['Next links']; C = cols(ws)
for r in range(2, ws.max_row + 1):
    if ws.cell(r, C['link_id']).value == 'N01':
        sub(ws, C, r, 'notes', "Greene's campaign and Guilford Courthouse join the chain when they are built (Cowpens to the campaign, the campaign to Guilford). Session 5, 25 Nov 2026.",
            "The chain now runs from the orientation to Cowpens, to Greene's campaign, to Guilford Courthouse (all built by 29 Nov 2026). Session 5, 25 Nov 2026.", 'C7 N01 note')

# ---------- Sources (C3) ----------
ws = SRC['Sources']; C = cols(ws)
NO, PD = ('in copyright', 'no: link and cite'), ('public domain', 'yes (the text)')
RIGHTS = {}
for s in (169, 170, 171, 172, 174, 175, 177, 181): RIGHTS['S%d' % s] = NO
for s in (161, 166, 167, 168, 173, 179, 180, 182): RIGHTS['S%d' % s] = PD
for s in (162, 163, 164, 165, 176): RIGHTS['S%d' % s] = ("public domain (the letter); the editors' notes are in copyright", "yes (the letter only); notes: no, link and cite")
RIGHTS['S178'] = ('open licence (Open Government Licence)', 'yes, with credit')
for r in range(2, ws.max_row + 1):
    sid = ws.cell(r, C['source_id']).value
    if sid in RIGHTS and not ws.cell(r, C['rights_status']).value:
        ws.cell(r, C['rights_status']).value, ws.cell(r, C['may_host']).value = RIGHTS[sid]; LOG.append('C3 rights of %s' % sid)

WAR.save(os.path.join(FOLDER, 'Revolutionary War.xlsx'))
SRC.save(os.path.join(FOLDER, 'Sources and notes.xlsx'))
print('\n'.join(LOG)); print(len(LOG), 'changes')
