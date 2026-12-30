r"""What only the chapter "Battle of Trenton" is asked (tests/pages/tables/chapters/trenton-campaign.csv holds the rest; 29 Dec 2026, prompt 4; until then tests/pages/trenton_campaign.py).

  - its two pages in views carry forces that are on no other page (SR-72);
  - the connection rule still bites on them (25 Dec 2026, SR-33);
  - the audit of its rows (Morgan, 25 Dec 2026: "FIx these issues", D-490 to D-492);
  - the end line of the battle in the words approved for View 4 (D-476).
"""
import os, sys
import common as C

LU, AF = 'trenton-lead-up-1776', 'trenton-aftermath-1777'
END_LINE = '26 Dec: Washington recrosses the Delaware with 900 prisoners.'   # View 3's last words: View 4's line 1, as approved (D-476)


def files(rep, table):
    page3 = C.battle('trenton')['playback']['skip']; mine = table.by['trenton']['playback']['skip']; rep.ok(mine[0]['note'] == page3[0]['note'] and mine[1]['note'] == END_LINE, "files: View 3's two notes are %s" % [x['note'] for x in mine])
    ours = {t['unit'] for p in (LU, AF) for t in C.battle(p)['tracks']}
    for p in sorted(os.listdir(os.path.join(C.ROOT, 'playbacks'))):
        if p in (LU, AF) or not os.path.exists(os.path.join(C.ROOT, 'playbacks', p, 'battle.json')): continue
        got = sorted(u['id'] for u in C.battle(p)['units'] if u['id'] in ours and u['id'].startswith(('TL-', 'TA-'))); rep.ok(not got, "files: %s carries the chapter's forces: %s" % (p, got[:4]))
    connection(rep); audit(rep)


def connection(rep):
    """The connection rule still bites (25 Dec 2026): a standing force needs no event on a page in views but must say why it stood
    there, a marching one needs its event, and a tie must meet its place"""
    sys.path.insert(0, os.path.join(C.ROOT, 'tools')); import consistency_check as CC
    def fails(b): f = []; CC.movement_rules(b, f, []); return f
    for p in (LU, AF): rep.ok(not fails(C.battle(p)), 'connection: %s fails as it stands: %s' % (p, fails(C.battle(p))[:2]))
    cut = lambda b, e: [x.update(steps=[]) for x in b['events'] if x['id'] == e]
    b = C.battle(LU); cut(b, 'TLE07'); rep.ok(any('TL-DO' in f for f in fails(b)), 'connection: Donop marches with no event and nothing fails')
    b = C.battle(LU); del b['views']; rep.ok(any('TL-HE' in f for f in fails(b)), 'connection: off a page in views, a standing force with no event passes')
    b = C.battle(LU); [s.update(at=[[q[0] + 0.5, q[1]] for q in s['at']]) for t in b['tracks'] for s in t['steps'] if s['id'] == 'TL-CL-01']
    rep.ok(any('TL-CL-01' in f for f in fails(b)), 'connection: Clinton stands 40 km from Newport and nothing fails')
    for what, change in (('no purpose', lambda s: s.update(notes='Marched there.')), ('a purpose with no source', lambda s: s.update(notes='Purpose: to guard the river.')),
                         ('a purpose from a source the row does not cite', lambda s: s.update(sources=['S1']))):
        b = C.battle(LU); [change(s) for t in b['tracks'] for s in t['steps'] if s['id'] == 'TL-HE-01']
        rep.ok(any('TL-HE' in f for f in fails(b)), 'connection: a standing force with %s passes' % what)
    rep.ok(CC.chapter_next(LU) == 'trenton' and CC.chapter_next('mylae') is None, 'connection: the lead-up leads to %s in its chapter' % CC.chapter_next(LU))


def audit(rep, lead=None, after=None):
    """The audit of the chapter's rows (Morgan, 25 Dec 2026: "FIx these issues", D-490 to D-492): the marches keep to the roads the map draws, no place
    flies a flag its army has left, and the plan for Trenton is two columns under number 4"""
    b, a = lead or C.battle(LU), after or C.battle(AF)
    for f, w in ((b, 'lead-up'), (a, 'aftermath')):
        road = [s for t in f['tracks'] for s in t['steps'] if s.get('via_basis') == 'road']
        rep.ok(all(len(s['via']) > 3 for s in road) and len(road) >= {'lead-up': 3, 'aftermath': 19}[w], 'audit: %s: %d marches follow the roads (%s)' % (w, len(road), [s['id'] for s in road if len(s['via']) <= 3]))
    def holder(p, when):
        c = [x for x in next(q for q in a['places'] if q['id'] == p)['control'] if x['from'] <= when]; return c[-1]['held_by'] if c else None
    for p, when, who in (('TAP02', '1777-01-02T12:00', 'CR'), ('TAP02', '1777-01-03T10:30', 'US'), ('TAP02', '1777-01-03T14:00', 'CR'), ('TAP02', '1777-01-03T18:00', 'US'),
                         ('TAP01', '1777-01-03T10:00', 'CR'), ('TAP01', '1777-01-03T12:00', 'US')):
        rep.ok(holder(p, when) == who, 'audit: %s is held by %s at %s (%s wanted)' % (p, holder(p, when), when, who))
    plans = [i for t in b['tracks'] if t['id'] == 'TL-WA2' for i in t.get('intents') or []]
    rep.ok([i['id'] for i in plans] == ['TL-WA-P1', 'TL-WA-P2'], "audit: Washington's plan is %s (two columns wanted)" % [i['id'] for i in plans])
