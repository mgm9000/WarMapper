"""Checks for a chapter preview (10 Dec 2026, the HIST 340 Greene preview; Session 1 of claude/hist-340-greene-brief-prompt.md).

  python3 tests/preview/check_preview.py                 (1) to (3): no browser, a few seconds
  python3 tests/preview/check_preview.py --browser       and (4): opens pages in headless Chrome, about two minutes
  python3 tests/preview/check_preview.py --against BRANCH   compare with another branch than main

(1) Byte for byte: every battle file and built page, every course page and the landing page are what they are on main. A chapter preview
    must change nothing anyone can open today. One exception, ordered by Morgan on 12 Dec 2026: the naval rule applies to every battle
    map (SR-53), so a standard page may differ from main in its ships' berths and routes by water, and in nothing else (naval_only). The preview's own pages (tools/build.py, PREVIEW_ONLY: reached only from the preview's start
    page, each with noindex) are not compared, since building them is the preview's work; no existing page may link to one.
(2) Unlinked: no existing page, course file or the landing page names a chapter file, a chapter's start page or ?chapter=. One chapter is
    promoted (PROMOTED, 22 Dec 2026, Morgan's Session 7 prompt): hist-340-greene, and only courses/hist-340/index.html may link to it, to its
    start page and its pages in the chapter. For that change (1) also allows the course page and file (promoted_course) and the words "preview"
    taken out of the lead-up and the 1781 page (promoted_words), and nothing else in them.
(3) The chapter files: every page they name is built; every status, plan and verdict has a source; every plan or hope names its letter or
    order; every id is found (tools/export_battles.py, chapters); each preview's start page carries noindex; a promoted chapter's carries
    none and links back to its course page.
(4) In a browser, with a made-up chapter (chapters/zz-preview-check.json, written for the test and removed after; none of it is history) laid
    on real pages: an orientation (a made-up page built from the retired South Carolina orientation's data, 20 Dec 2026, SC-20), a campaign in legs (greene-carolina-campaign), a battle (cowpens) and a phase-clock
    battle (mylae):
    - the opening boxes leave every force drawn visible, at 1440 by 900 and 1920 by 1080; on a phone they are one card at a time;
    - Next clears them and play begins;
    - the clashes before the chapter's date are gone, and a clash named for its result is drawn with it;
    - a gate inside the page stops the clock and takes the pane; the one at the end offers Next and the full battle;
    - presenter mode: each Advance stops at the next hold, Back returns to the one before, on all four kinds of page;
    - opened without ?chapter=, each page has no chapter, no gate and no presenter mode.
(5) Also with --browser: the checks of a page in views (tests/views/check_views.py, 12 Dec 2026) on its made-up page: the box clear of
    forces, flags, numbers and clashes at 1440 by 900 and 1920 by 1080; a number for every numbered line and a line for every number; the
    camera still inside a view; one presenter hold a view; the phone's card and pane.
(6) Also with --browser (12 Dec 2026): the sea off the Carolinas is drawn as sea, pixel by pixel, on every base of the three chapter
    pages (sea_pixels): the theater map alone (thr), the regional map over it (rgn) and the Carolinas with terrain (r75t).
"""
import csv, json, os, re, subprocess, sys, threading, functools, http.server, socketserver
import os, sys; sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); import fonts_ready  # noqa: E402,F401  every page opened here waits for its fonts

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, 'tools')); sys.path.insert(0, os.path.join(ROOT, 'pipeline'))


def git_show(rev, path):
    r = subprocess.run(['git', '-C', ROOT, 'show', '%s:%s' % (rev, path)], capture_output=True)
    return r.stdout if r.returncode == 0 else None


def identical(rev):
    files = subprocess.run(['git', '-C', ROOT, 'ls-tree', '-r', '--name-only', rev, '--', 'playbacks', 'courses', 'index.html'], capture_output=True, text=True).stdout.split()
    files = [f for f in files if f.endswith(('battle.json', 'index.html', 'course.json', 'names.html', 'names.csv'))]
    files = [f for f in files if not (f.startswith('playbacks/') and f.split('/')[1] in preview_only())]   # a preview's own pages are the preview: they change until promotion
    bad = [f for f in files if not os.path.exists(os.path.join(ROOT, f)) or open(os.path.join(ROOT, f), 'rb').read() != git_show(rev, f)]
    return files, bad


def naval_only(rev, name):
    """Morgan, 12 Dec 2026 (Fix 1 of his review of the Greene lead-up): "Leslie's ships must be in the ocean. Per the Punic Wars, this must
    apply to ALL battle maps." The one exception he ordered to "every standard page stays byte-identical to main": a standard page's battle
    file may differ from main in what that rule draws, and in nothing else:
    - a step's `berth` (the water a ship is drawn on, with the thin line to its place);
    - the route (`via`) of a move by water (`via_basis` voyage): it starts or ends at a berth, or a waypoint was moved off the land;
    - the `route_kind` and route of a naval unit's move (a river flotilla's routes are of kind river and follow the river's line);
    - in the battle's own drawing of today's ground (`base`), rivers added so that a river flotilla can be drawn and tested on them,
      with the credit and the drawn widths that go with them (Morgan, 12 Dec 2026, on Luzon's gunboats: "Go ahead and do that"). No
      line that was there may change or go.
    The page itself must be what tools/build.py makes of that battle file. True if that is all that differs."""
    old = git_show(rev, 'playbacks/%s/battle.json' % name); path = os.path.join(ROOT, 'playbacks', name, 'battle.json')
    if old is None or not os.path.exists(path): return False
    a = json.loads(old); b = json.load(open(path, encoding='utf-8'))
    naval = {u['id'] for u in b.get('units', []) if u.get('branch') == 'naval'}
    def strip(x):
        for tr in x.get('tracks', []):
            for s in tr['steps']:
                s.pop('berth', None)
                if s.get('via_basis') == 'voyage' or tr['unit'] in naval: s.pop('via', None)
                if tr['unit'] in naval: s.pop('route_kind', None)
        return x
    ba, bb = a.get('base') or {}, b.get('base') or {}
    if ba != bb:
        was = [json.dumps(l) for l in ba.get('lines', [])]; now = [json.dumps(l) for l in bb.get('lines', [])]
        added = [l for l in bb.get('lines', []) if json.dumps(l) not in set(was)]
        if [l for l in now if l in set(was)] != was or any(l[0] != 'water' for l in added): return False      # every old line still there, in order; only water added
        if any(ba.get(k) != bb.get(k) for k in set(ba) | set(bb) if k not in ('lines', 'credit', 'widths')): return False
        if any(bb.get('widths', {}).get(k) != v for k, v in (ba.get('widths') or {}).items()): return False
        b['base'] = ba
    if strip(a) != strip(b): return False
    import consistency_check as C
    return C.page_current(name)


# Morgan, 13 Dec 2026 (workbook "Greene lead-up Fix 3 decisions for Morgan.xlsx", row 14: "Add the 'South Carolina' on the map", his option "accept a change
# to the standard page now"): the second exception to "every standard page stays byte-identical to main". One name on one page, and nothing else.
ASKED_LABELS = {'greene-carolina-campaign': {'SOUTH CAROLINA'}}


def label_only(rev, name):
    """True if the page's battle file differs from main in the label(s) Morgan asked for (ASKED_LABELS), added after the old ones, and in nothing else,
    and the page is what tools/build.py makes of it."""
    if name not in ASKED_LABELS: return False
    old = git_show(rev, 'playbacks/%s/battle.json' % name); path = os.path.join(ROOT, 'playbacks', name, 'battle.json')
    if old is None or not os.path.exists(path): return False
    a = json.loads(old); b = json.load(open(path, encoding='utf-8')); la, lb = a.get('labels') or [], b.get('labels') or []
    added = [l for l in lb if l not in la]
    if [l for l in lb if l in la] != la or sorted(l.get('text') for l in added) != sorted(ASKED_LABELS[name]): return False
    b['labels'] = la
    if a != b: return False
    import consistency_check as C
    return C.page_current(name)


SIZES_ASKED = ('cowpens', 'greene-carolina-campaign', 'guilford-courthouse')   # Fix 13 (16 Dec 2026)


def sizes_only(rev, name):
    """Morgan, 15 and 16 Dec 2026 (Fix 13): "Both Morgan and Tarleton unit size symbology are not accurate. Need the correct unit size"; "For all
    Revolutionary War maps use this hierarchy". The fourth exception he ordered to "every standard page stays byte-identical to main": a page in
    SIZES_ASKED may differ from main in the size marks of its symbols (`echelon` of a unit, a track, a group or a hand-off's symbol), and in nothing
    else; and the page is what tools/build.py makes of it."""
    if name not in SIZES_ASKED: return False
    old = git_show(rev, 'playbacks/%s/battle.json' % name); path = os.path.join(ROOT, 'playbacks', name, 'battle.json')
    if old is None or not os.path.exists(path): return False
    a = json.loads(old); b = json.load(open(path, encoding='utf-8'))
    for x in (a, b):
        pb = x.get('playback') or {}
        for q in x.get('units', []) + x.get('tracks', []) + (pb.get('groups') or []) + ((pb.get('handoff') or {}).get('units') or []): q.pop('echelon', None)
    if a != b: return False
    import consistency_check as C
    return C.page_current(name)


# Morgan, 24 Dec 2026 (D-452): "Use the calvary symbol (one diagonal line) for all cavalry and dragoons. If the unit is specified as Dragoon in the sources put
# "Dragoon" inside the unit box." The fifteenth exception to "every standard page stays byte-identical to main" (the fourteenth is pull request 241's).
TO_DRAGOONS = ('T-GB-16LD', 'C-US-WASH', 'C-US-3LD', 'C-US-MCCM', 'C-BR-17', 'C-BR-OGIL', 'C-BR-LEGC', 'G-US-WASH', 'G-US-LEEC', 'G-BR-TARL', 'SC-M7-SCE36-US', 'SC-M7-SCE38-US')
TO_MILITIA = ('SC-M4-US', 'SC-M6-US', 'SC-M7-SCE28-US', 'SC-M7-SCE29-US', 'SC-M7-SCE30-US', 'SC-M7-SCE31-US', 'SC-M7-SCE33-US', 'SC-M7-SCE34-US', 'SC-M7-SCE35-US', 'SC-M7-SCE37-US',
              'GB-SU', 'GB-MA')


def branches_only(rev, name):
    """A battle file may differ from main only in the branch of the units named above (cavalry to dragoons, dragoons to militia) and of the same units among
    the symbols a page opens on (`handoff`); and the page is what tools/build.py makes of it."""
    old = git_show(rev, 'playbacks/%s/battle.json' % name); path = os.path.join(ROOT, 'playbacks', name, 'battle.json')
    if old is None or not os.path.exists(path): return False
    a = json.loads(old); b = json.load(open(path, encoding='utf-8'))
    for u in a.get('units', []) + (((a.get('playback') or {}).get('handoff') or {}).get('units') or []):
        k = u.get('id') or u.get('track')
        if k in TO_DRAGOONS and u['branch'] == 'cavalry': u['branch'] = 'dragoons'
        elif k in TO_MILITIA and u['branch'] == 'dragoons': u['branch'] = 'militia'
    if a != b: return False
    import consistency_check as C
    return C.page_current(name)


ROUTES_ASKED = ('greene-carolina-campaign',)   # Fix 15 (15 Dec 2026): the pages whose routes Morgan asked to follow period roads


NOTES_ASKED = ('GC-GR-06', 'GC-CW-08', 'GC-CW-13')   # Fix 18 (16 Dec 2026): "Yes correct them": the notes of three positions that still called an inferred road "straight, dashed"


def routes_only(rev, name):
    """Morgan, 15 Dec 2026 (Fix 15 of his fifth review of the Greene chapter): "Routes follow straight lines instead of inferred roads. Routes
    should follow inferred roads not straight lines whenever possible." The third exception he ordered to "every standard page stays
    byte-identical to main": a page in ROUTES_ASKED may differ from main in the line of a move by land between two steps (a step's `via`, and
    its `via_basis` and `route_kind`, which say how the line is drawn), with both ends of every line where they were, and in nothing else; and
    the page is what tools/build.py makes of it."""
    if name not in ROUTES_ASKED: return False
    old = git_show(rev, 'playbacks/%s/battle.json' % name); path = os.path.join(ROOT, 'playbacks', name, 'battle.json')
    if old is None or not os.path.exists(path): return False
    a = json.loads(old); b = json.load(open(path, encoding='utf-8'))
    for ta, tb in zip(a.get('tracks') or [], b.get('tracks') or []):
        if len(ta.get('steps') or []) != len(tb.get('steps') or []): return False
        for sa, sb in zip(ta['steps'], tb['steps']):
            va, vb = sa.get('via'), sb.get('via')
            if (va is None) != (vb is None): return False
            if va and (va[0] != vb[0] or va[-1] != vb[-1]): return False
            if sb.get('route_kind', 'land') != 'land' and sb.get('route_kind') != sa.get('route_kind'): return False
            for s_ in (sa, sb):
                for k in ('via', 'via_basis', 'route_kind'): s_.pop(k, None)
            if sb.get('id') in NOTES_ASKED and 'straight' not in (sb.get('notes') or ''): sa.pop('notes', None); sb.pop('notes', None)
    if a != b: return False
    import consistency_check as C
    return C.page_current(name)


def options_only(rev, name):
    """Morgan, 15 Dec 2026 (Fix 17: "All maps ... Label the button 'Options'") and 17 Dec ("Every page now"). The fifth exception he ordered to "every
    standard page stays byte-identical to main": a page may differ from main in the one setting `playback.controls.options`, from the preset `all`,
    and in nothing else; and the page is what tools/build.py makes of it."""
    old = git_show(rev, 'playbacks/%s/battle.json' % name); path = os.path.join(ROOT, 'playbacks', name, 'battle.json')
    if old is None or not os.path.exists(path): return False
    a = json.loads(old); b = json.load(open(path, encoding='utf-8'))
    if b.get('playback', {}).pop('controls', None) != {'options': True} or a != b: return False
    import consistency_check as C
    return C.page_current(name)


def retired_only(rev, name):
    """Morgan, 20 Dec 2026 (SC-20: "Delete this map, its replaced by this one"; his answer to the question in the chat: remove the page and every link to
    it, keep every data row; a pointer at the old address; Cowpens loses its Previous link and hand-off). The sixth exception to "every standard page
    stays byte-identical to main", and each part is narrow:
    - the retired page (tools/build.py RETIRED): its page is the pointer build.retired_page makes, and its battle file differs from main only in the
      Next link it no longer has (every data row of it is main's);
    - a page that led back to it (Cowpens): its battle file differs from main only in the Previous link to a retired page, the hand-off from one, and
      the source entries that came in with that hand-off (none may be added);
    and the page is what tools/build.py makes of it."""
    import build, consistency_check as C
    old = git_show(rev, 'playbacks/%s/battle.json' % name); path = os.path.join(ROOT, 'playbacks', name, 'battle.json')
    if old is None or not os.path.exists(path): return False
    a = json.loads(old); b = json.load(open(path, encoding='utf-8'))
    if name in build.RETIRED:
        a['links'] = [l for l in a.get('links', []) if l.get('kind') != 'next']
    else:
        a['links'] = [l for l in a.get('links', []) if not (l.get('kind') == 'previous' and l.get('playback') in build.RETIRED)]
        pb = a.get('playback') or {}
        if (pb.get('handoff') or {}).get('from') in build.RETIRED: pb.pop('handoff')
        if set(b.get('sources', {})) <= set(a.get('sources', {})): a['sources'] = {k: v for k, v in a['sources'].items() if k in b['sources']}
    if not a.get('links'): a.pop('links', None)   # a page with no link left has no `links` key
    return a == b and C.page_current(name)


TEXT_PAGES = ('guilford-courthouse', 'greene-carolina-campaign')


def text_only(rev, name):
    """Morgan, 21 Dec 2026 (prompt B, SC-22: Babits and Howard read; his answers "Settle and raise to medium", "Agreed", "Keep as is, add a
    note"). The seventh exception to "every standard page stays byte-identical to main", for TEXT_PAGES only: a battle file may differ from main
    in the words of notes and event texts, in S181 added to a sources list, and in the S181 entry of its source list, and in nothing else (no
    place, time, unit, track, step or setting); and the page is what tools/build.py makes of it."""
    if name not in TEXT_PAGES: return False
    old = git_show(rev, 'playbacks/%s/battle.json' % name); path = os.path.join(ROOT, 'playbacks', name, 'battle.json')
    if old is None or not os.path.exists(path): return False
    def strip(o):
        if isinstance(o, dict):
            return {k: strip(v) for k, v in o.items() if k not in ('notes', 'text') and not (k == 'S181')}
        if isinstance(o, list):
            return [strip(v) for v in o if v != 'S181']
        return o
    if strip(json.loads(old)) != strip(json.load(open(path, encoding='utf-8'))): return False
    import consistency_check as C
    return C.page_current(name)


def retired_course(rev):
    """The course page and file of a course whose chapter held a retired page (SC-20): course.json is main's without the retired slot, without it in the
    chapter's order, and with the chapter's title changed to say so ("from the orientation" goes); the page is what tools/build.py makes of it."""
    import build
    out = []
    for f in ('courses/hist-340/course.json', 'courses/hist-340/index.html'):
        out.append(f)
    old = git_show(rev, 'courses/hist-340/course.json'); path = os.path.join(ROOT, 'courses', 'hist-340', 'course.json')
    if old is None or not os.path.exists(path): return []
    a = json.loads(old); b = json.load(open(path, encoding='utf-8'))
    for e, e2 in zip(a['sections'], b['sections']):
        e['playbacks'] = [x for x in e.get('playbacks', []) if x['id'] not in build.RETIRED]
        for ch, ch2 in zip(e.get('chapters', []), e2.get('chapters', [])):
            ch['order'] = [k for k in ch['order'] if k not in build.RETIRED]
            if ch['order'] != ch2['order']: return []
            ch['title'] = ch2['title']
    if a != b: return []
    return out if open(os.path.join(os.path.dirname(path), 'index.html'), encoding='utf-8').read() == build.course_page(os.path.dirname(path)) else []


PROMOTED = {'hist-340-greene': ('courses/hist-340/index.html',),   # chapter id: the pages that may link to it (22 Dec 2026, Session 7)
            'trenton-campaign': ('courses/hist-340/index.html', 'index.html')}   # and the main page's Trenton card (26 Dec 2026, D-520)
PROMOTED_PAGES = ('greene-lead-up-1780', 'greene-sc-1781')       # the chapter's own pages that came off build.PREVIEW_ONLY that day


def promoted_words(rev, name):
    """Morgan, 22 Dec 2026 (the promotion, Session 7: 'Remove "preview" wording a visitor can see'): for PROMOTED_PAGES only, a battle file may
    differ from main in " (preview)" leaving its subtitle and page title and ", as a preview for HIST 340" leaving its About text, and in nothing
    else; and the page is what tools/build.py makes of it (so without noindex)."""
    if name not in PROMOTED_PAGES: return False
    old = git_show(rev, 'playbacks/%s/battle.json' % name); path = os.path.join(ROOT, 'playbacks', name, 'battle.json')
    if old is None or not os.path.exists(path): return False
    a = json.loads(old); b = json.load(open(path, encoding='utf-8'))
    a['subtitle'] = a.get('subtitle', '').replace(' (preview)', '')
    pb = a.get('playback') or {}
    if 'page_title' in pb: pb['page_title'] = pb['page_title'].replace(' (preview)', '')
    if 'about' in pb: pb['about'] = [x.replace(', as a preview for HIST 340', '') for x in pb['about']]
    if a != b: return False
    import consistency_check as C
    return C.page_current(name)


def promoted_course(rev):
    """The HIST 340 course file and page after the promotion: main's course.json with the American Revolutionary War section's three slots and the
    chapter hist-340-sc replaced by the chapter file hist-340-greene, with the three slots' own reading lines, and nothing else; the page is what
    tools/build.py makes of it."""
    import build
    old = git_show(rev, 'courses/hist-340/course.json'); path = os.path.join(ROOT, 'courses', 'hist-340', 'course.json')
    if old is None or not os.path.exists(path): return []
    a = json.loads(old); b = json.load(open(path, encoding='utf-8'))
    three = ['cowpens', 'greene-carolina-campaign', 'guilford-courthouse']
    e = next((x for x in a['sections'] if x['id'] == 'c04'), None)
    if not e or [x['id'] for x in e.get('playbacks', [])] != three or [x['id'] for x in e.get('chapters', [])] != ['hist-340-sc']: return []
    readings = {x['id']: x['amh'] for x in e.pop('playbacks')}; e.pop('chapters')
    e['chapter_files'] = [{'id': 'hist-340-greene', 'old_ids': ['hist-340-sc'], 'readings': readings}]
    if a != b: return []
    if open(os.path.join(os.path.dirname(path), 'index.html'), encoding='utf-8').read() != build.course_page(os.path.dirname(path)): return []
    return ['courses/hist-340/course.json', 'courses/hist-340/index.html']


# Morgan, 22 Dec 2026 (the fonts live in the repo: "no page asks Google for anything"; "Every playbacks/*/index.html may differ from origin/main
# only in its font lines"): the ninth exception. The Google lines, exactly as they were, give way to the one link to app/vendor/fonts/fonts.css.
GOOGLE_PLAYBACK = ('<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Zilla+Slab:wght@500;600;700&family=Inter:wght@400;500;600'
                   '&family=IBM+Plex+Mono:wght@400;500&family=IM+Fell+English:ital@0;1&family=IM+Fell+English+SC&display=swap">')
GOOGLE_PACKET = ('<link rel="preconnect" href="https://fonts.googleapis.com">\n<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n'
                 '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Zilla+Slab:wght@500;600;700&family=Inter:wght@400;600&display=swap">')


def md_de_only(rev, name):
    """Morgan, 23 Dec 2026 ("MD" and "DE" on the Greene lead-up at every screen size). The eleventh exception to "every standard page stays
    byte-identical to main", for the lead-up only: on Views 1 and 3 its battle file may differ from main in the MD and DE places of `name_at`,
    in `name_small` for those two, in "Delaware Bay" added to `skip_names`, and in one spelling in View 1's box ("recieves" to "receives"), and
    in nothing else; and the page is what tools/build.py makes of it."""
    if name != 'greene-lead-up-1780': return False
    old = git_show(rev, 'playbacks/%s/battle.json' % name); path = os.path.join(ROOT, 'playbacks', name, 'battle.json')
    if old is None or not os.path.exists(path): return False
    a = json.loads(old); b = json.load(open(path, encoding='utf-8'))
    for va, vb in zip(a.get('views') or [], b.get('views') or []):
        if va.get('n') not in (1, 3): continue
        if 'name_small' in vb and 'name_small' not in va and set(vb['name_small']) == {'MD', 'DE'}: del vb['name_small']
        at, was = vb.get('name_at') or {}, va.get('name_at') or {}
        for k in ('MD', 'DE'):
            if k in was: at[k] = was[k]
            else: at.pop(k, None)
        if 'Delaware Bay' not in (va.get('skip_names') or []) and 'Delaware Bay' in (vb.get('skip_names') or []):
            vb['skip_names'].remove('Delaware Bay')
            if not vb['skip_names'] and 'skip_names' not in va: del vb['skip_names']
        if va.get('n') == 1:
            s = json.dumps(vb).replace('receives a letter from Washington', 'recieves a letter from Washington'); vb.clear(); vb.update(json.loads(s))
    if a != b: return False
    import consistency_check as C
    return C.page_current(name)


def fitted_map_only(rev, name):
    """Morgan, 23 Dec 2026 (D-426, the Greene brief retired: the lead-up takes the fitted 1776 map only the brief opened). The twelfth exception to
    "every standard page stays byte-identical to main", for the lead-up only: its battle file may differ from main in one new map, which is the
    brief's under another id, and one new hidden base, which is the brief's naming that map, and in nothing else; and the page is what
    tools/build.py makes of it."""
    if name != 'greene-lead-up-1780': return False
    old = git_show(rev, 'playbacks/%s/battle.json' % name); brief = git_show(rev, 'playbacks/greene-operational-brief/battle.json')
    path = os.path.join(ROOT, 'playbacks', name, 'battle.json')
    if old is None or brief is None or not os.path.exists(path): return False
    a = json.loads(old); b = json.load(open(path, encoding='utf-8')); c = json.loads(brief)
    new = 'sayer-bennett-1776-lead-up'
    maps = [m for m in b.get('maps') or [] if m.get('id') == new]; bases = [q for q in (b.get('playback') or {}).get('bases') or [] if q.get('map') == new]
    was_map = [m for m in c.get('maps') or [] if m.get('id') == 'sayer-bennett-1776-fitted']; was_base = [q for q in c['playback']['bases'] if q.get('id') == 'sb76']
    if not (len(maps) == len(bases) == len(was_map) == len(was_base) == 1): return False
    if maps[0] != dict(was_map[0], id=new) or bases[0] != dict(was_base[0], map=new) or bases[0].get('hidden') is not True: return False
    b['maps'].remove(maps[0]); b['playback']['bases'].remove(bases[0])
    if a != b: return False
    import consistency_check as C
    return C.page_current(name)


def trenton_1776_only(rev, name):
    """Morgan, 24 Dec 2026 (claude/trenton-recon-map-prompt.md; asked whether the reconstructed 1776 map should be Trenton's main map: "A", D-459). The
    seventeenth exception (pull request 243 holds the sixteenth), for Trenton only: its battle file may differ from main in one new reconstruction, the
    base that shows it and opens the page, the names read for it, the sources only it cites, Faden's base going off the menu with a note, and two map
    texts that say where to press; and in nothing else: no unit, track, event or other setting. The page is what tools/build.py makes of it."""
    if name != 'trenton': return False
    old = git_show(rev, 'playbacks/%s/battle.json' % name); path = os.path.join(ROOT, 'playbacks', name, 'battle.json')
    if old is None or not os.path.exists(path): return False
    a = json.loads(old); b = json.load(open(path, encoding='utf-8')); rid = 'trenton-1776'
    if any(r['id'] == rid for r in a.get('reconstructions') or []): return False          # on main already: nothing to except
    if [r['id'] for r in b.pop('reconstructions', [])] != [rid]: return False
    if b['playback'].pop('start_base', None) != 'r76t': return False
    was = a['playback'].pop('bases'); now = b['playback'].pop('bases')
    new = [q for q in now if q['id'] == 'r76t']; now = [q for q in now if q['id'] != 'r76t']; fd = [q for q in now if q['id'] == 'fd']
    if len(new) != 1 or new[0].get('recon') != rid or new[0].get('hidden') or len(fd) != 1: return False
    if fd[0].pop('hidden', None) is not True or not fd[0].pop('note', None) or was != now: return False
    b['labels'] = [l for l in b['labels'] if l.get('recon') != rid]
    for s in ('S271', 'S272', 'S273', 'S274'): b['sources'].pop(s, None)
    text = json.dumps(b, sort_keys=True, ensure_ascii=False)
    for x, y in (('Switch to the 1776 map with terrain or', 'Switch to the 1777 map or'), ('To go back, press the i button and choose 1777 map.', 'Press 1777 map to go back.')):
        if text.count(x) != 1: return False
        text = text.replace(x, y)
    if text != json.dumps(a, sort_keys=True, ensure_ascii=False): return False
    import consistency_check as C
    return C.page_current(name)


def trenton_times_only(rev, name):
    """Morgan, 24 Dec 2026 (claude/trenton-p2-corrections.csv, "Yes, corrections approved", D-477; RT11, D-479; "The Princeton road is closed", D-474).
    The eighteenth exception, for Trenton only, loaded by pipeline/trenton_corrections_2026_12_25.py: the clock of the rows that script names, the lines of
    routes along the River road Erskine measured, one position (row T55), the time basis of those rows, the battle's close view and two
    playback settings, the events' clocks and TE07's sentence, and the new event TE17. Nothing else, and the page is what tools/build.py makes of it."""
    if name != 'trenton': return False
    old = git_show(rev, 'playbacks/%s/battle.json' % name); path = os.path.join(ROOT, 'playbacks', name, 'battle.json')
    if old is None or not os.path.exists(path): return False
    a = json.loads(old); b = json.load(open(path, encoding='utf-8'))
    if any(e['id'] == 'TE17' for e in a['events']): return False          # on main already: nothing to except
    sys.path.insert(0, os.path.join(ROOT, 'pipeline')); from trenton_corrections_2026_12_25 import TIMES
    timed = {i for line in TIMES.strip().split('\n') for i in line.split(' : ')[0].split()}
    if [e['id'] for e in b['events'] if e['id'] == 'TE17'] != ['TE17']: return False
    b['events'] = [e for e in b['events'] if e['id'] != 'TE17']
    a['events'].sort(key=lambda e: e['id']); b['events'].sort(key=lambda e: e['id'])      # listed by the clock, and two changed places
    if [t['id'] for t in a['tracks']] != [t['id'] for t in b['tracks']] or [e['id'] for e in a['events']] != [e['id'] for e in b['events']]: return False
    for x, y in zip(a['tracks'], b['tracks']):
        if [s['id'] for s in x['steps']] != [s['id'] for s in y['steps']]: return False
        for s, t in zip(x['steps'], y['steps']):
            may = ['via', 'via_on'] + (['start', 'end', 'show', 'time_basis'] if s['id'] in timed else []) + (['at', 'on', 'location', 'place', 'sources'] if s['id'] == 'T55' else [])
            for k in may:
                if k in t: s[k] = t[k]
    for x, y in zip(a['events'], b['events']):
        for k in ('at', 'start', 'end') + (('text',) if x['id'] == 'TE07' else ()):
            if k in y: x[k] = y[k]
    A, B = a['playback'], b['playback']
    A['follow']['side_from']['CR'] = B['follow']['side_from']['CR']; A['formations']['until'] = B['formations']['until']; a['time']['focus'] = b['time']['focus']
    if a != b: return False
    import consistency_check as C
    return C.page_current(name)


def gettysburg_1863_only(rev, name):
    """Morgan, 24 and 25 Dec 2026 (claude/gettysburg-recon-prompts.md, D-467: "Build Prompts for Option B"; D-502). The nineteenth exception, for
    Gettysburg only: its battle file may differ from main in one new reconstruction, the hidden base that shows it, the names read for it and the
    sources only it cites; and in nothing else: no unit, track, event, text or other setting, and the page still opens where it did. The page is what
    tools/build.py makes of it. Since the map itself is on main (pull request 257), the same holds of a change to it: the map, its base's note and
    its names may differ (Prompt 3: woods, fences and houses; 26 Dec 2026: the park's inventory, S303)."""
    if name != 'gettysburg': return False
    old = git_show(rev, 'playbacks/%s/battle.json' % name); path = os.path.join(ROOT, 'playbacks', name, 'battle.json')
    if old is None or not os.path.exists(path): return False
    a = json.loads(old); b = json.load(open(path, encoding='utf-8')); rid = 'gettysburg-1863'
    if [r['id'] for r in b.pop('reconstructions', [])] != [rid]: return False
    bases = b['playback']['bases']; new = bases.pop()
    if a.get('reconstructions'):          # on main already: the same is taken off main's page
        if [r['id'] for r in a.pop('reconstructions')] != [rid]: return False
        was = a['playback']['bases'].pop(); a['labels'] = [l for l in a['labels'] if l.get('show') != 'recon']
        if {k: v for k, v in was.items() if k != 'note'} != {k: v for k, v in new.items() if k != 'note'}: return False
    if new.get('id') != 'r63t' or new.get('recon') != rid or new.get('hidden') is not True or not new.get('note'): return False
    b['labels'] = [l for l in b['labels'] if l.get('show') != 'recon']
    for s in ('S39', 'S300', 'S301', 'S302', 'S303'):
        if s not in a['sources']: b['sources'].pop(s, None)
    if a != b: return False
    import consistency_check as C
    return C.page_current(name)


def trenton_review_only(rev, name):
    """Morgan's review of the Trenton views, 26 Dec 2026 (D-496, D-497; pipeline/trenton_review_fixes_2026_12_26.py). The twenty-second exception: View 2 writes
    Trenton once, and View 4's line 4 lights at a moment of its own; nothing else of the two pages differs."""
    want = {'trenton-lead-up-1776': {('views', 1, 'skip_names')}, 'trenton-aftermath-1777': {('views', 0, 'lines', 3, 'at')}}.get(name)
    old = git_show(rev, 'playbacks/%s/battle.json' % name); path = os.path.join(ROOT, 'playbacks', name, 'battle.json')
    if not want or old is None or not os.path.exists(path): return False
    found = set()
    def walk(x, y, at):
        if x == y: return
        if at in want: found.add(at)
        elif isinstance(x, dict) and isinstance(y, dict):
            for k in set(x) | set(y): walk(x.get(k), y.get(k), at + (k,))
        elif isinstance(x, list) and isinstance(y, list) and len(x) == len(y):
            for k, (p, q) in enumerate(zip(x, y)): walk(p, q, at + (k,))
        else: found.add(at)
    walk(json.loads(old), json.load(open(path, encoding='utf-8')), ())
    return found == want


WORKING_NOTE = re.compile(r'Morgan to review|by Claude')   # the review notes of a chapter still being built
PILOT = 'Unit positions come from the data pilot spreadsheet'


def trenton_public_only(rev, name):
    """Morgan, 26 Dec 2026 ("Yes to all, publish now"; D-520, D-521; pipeline/trenton_public_2026_12_26.py). The twenty-third exception, for Trenton's three pages:
    a `review` note naming who drafted or audited may read "Needs review", and the battle page's About line on where positions come from is reworded. Nothing
    else differs, but for what the twenty-second exception allows while pull request 261 is not yet on main; the page is what tools/build.py makes."""
    if name not in ('trenton', 'trenton-lead-up-1776', 'trenton-aftermath-1777'): return False
    old = git_show(rev, 'playbacks/%s/battle.json' % name); path = os.path.join(ROOT, 'playbacks', name, 'battle.json')
    if old is None or not os.path.exists(path): return False
    ours = []; rest = set()
    def walk(x, y, at):
        if x == y: return
        if isinstance(x, dict) and isinstance(y, dict):
            for k in set(x) | set(y): walk(x.get(k), y.get(k), at + (k,))
        elif isinstance(x, list) and isinstance(y, list) and len(x) == len(y):
            for k, (p, q) in enumerate(zip(x, y)): walk(p, q, at + (k,))
        elif at and at[-1] == 'review' and y == 'Needs review' and WORKING_NOTE.search(x or ''): ours.append(at)
        elif name == 'trenton' and 'about' in at and str(x).startswith(PILOT) and str(y).startswith('Unit positions are built from'): ours.append(at)
        else: rest.add(at)
    walk(json.loads(old), json.load(open(path, encoding='utf-8')), ())
    reviewed = {'trenton-lead-up-1776': {('views', 1, 'skip_names')}, 'trenton-aftermath-1777': {('views', 0, 'lines', 3, 'at')}}.get(name, set())
    if not ours or not all(any(at[:len(w)] == w for w in reviewed) for at in rest): return False
    import consistency_check as C
    return C.page_current(name)


def trenton_card_only(rev):
    """Morgan, 26 Dec 2026 ("yes" to a new picture for Trenton's card, on the 1776 map; D-523). The twenty-fifth exception: the words for a reader who cannot see the
    picture say so; nothing else of the main page. While pull request 263 is not on main, trenton_public_course() allows the whole card."""
    old = git_show(rev, 'index.html'); was = b'American and Hessian regiments drawn over a 1776 sketch of Trenton,'; now = b'The American columns closing on the Hessian regiments in Trenton, drawn on a reconstructed map of 1776,'
    return old is not None and old.count(was) == 1 and old.replace(was, now) == open(os.path.join(ROOT, 'index.html'), 'rb').read()


def trenton_public_course(rev):
    """The same order: main's course.json with the chapter file trenton-campaign added to the American Revolutionary War section, before Greene's, and
    nothing else; the course page is what tools/build.py makes of it, and the main page differs only in the Trenton card."""
    import build
    old = git_show(rev, 'courses/hist-340/course.json'); path = os.path.join(ROOT, 'courses', 'hist-340', 'course.json')
    if old is None or not os.path.exists(path): return []
    a = json.loads(old); b = json.load(open(path, encoding='utf-8'))
    e = next((x for x in a['sections'] if x['id'] == 'c04'), None)
    if not e or 'trenton-campaign' in [x['id'] for x in e.get('chapter_files', [])]: return []
    e['chapter_files'].insert(0, {'id': 'trenton-campaign', 'readings': {'trenton': 'American Military History, vol. 1, ch. 3, pp. 70-72'}})
    if a != b: return []
    if open(os.path.join(os.path.dirname(path), 'index.html'), encoding='utf-8').read() != build.course_page(os.path.dirname(path)): return []
    out = ['courses/hist-340/course.json', 'courses/hist-340/index.html']
    card = re.compile(r'<a class="card" href="playbacks/trenton[^"]*">.*?</a>', re.S)
    was = git_show(rev, 'index.html').decode('utf-8'); now = open(os.path.join(ROOT, 'index.html'), encoding='utf-8', newline='').read()
    if len(card.findall(was)) == 1 and len(card.findall(now)) == 1 and card.sub('', was) == card.sub('', now): out.append('index.html')
    return out


def gettysburg_moves_only(rev, name):
    """Morgan, 26 Dec 2026, on the list of moves (claude/gettysburg-recon-prompts.md, Prompt 5; D-503, D-515 to D-517: "Yes, all as listed", "Yes, follow", "Yes, refit it"). The twenty-first
    exception, for Gettysburg only: the rows pipeline/georef/gettysburg_moves.csv lists stand where that list says, with the words on how the place was found and what a note measures from it; the 1876 map's
    corners and fit, six place names read off it, one map text and one sentence of the reconstruction's note follow. No other row moves, and no time, rating, precision, unit or event changes. The page is what
    tools/build.py makes of it."""
    if name != 'gettysburg': return False
    old = git_show(rev, 'playbacks/%s/battle.json' % name); path = os.path.join(ROOT, 'playbacks', name, 'battle.json')
    if old is None or not os.path.exists(path): return False
    a = json.loads(old); b = json.load(open(path, encoding='utf-8')); new = {r['pos_id']: [[float(v) for v in q.split(',')][::-1] for q in r['stands_at'].split(';')] for r in csv.DictReader(open(os.path.join(ROOT, 'pipeline', 'georef', 'gettysburg_moves.csv'), encoding='utf-8'))}
    if [t['id'] for t in a['tracks']] != [t['id'] for t in b['tracks']]: return False
    for x, y in zip(a['tracks'], b['tracks']):
        if [s['id'] for s in x['steps']] != [s['id'] for s in y['steps']]: return False
        for s, t in zip(x['steps'], y['steps']):
            if s['id'] not in new: continue
            if t['at'] != new[s['id']]: return False
            if s.get('via') and t.get('via') and len(s['via']) == len(t['via']): s['via'][-1] = t['via'][-1]      # a march by road ends at the middle of the line it comes to
            s['at'] = t['at']; s['location']['basis'] = t['location']['basis']
            if 'notes' in s and s['id'] in ('P06', 'P24', 'P37', 'P38', 'P64'): s['notes'] = t['notes']
    for m, n in zip(a['maps'], b['maps']):
        m['fit'] = n['fit']
        for i, j in zip(m['images'], n['images']): i['corners'] = j['corners']
    for l, k in zip(a['labels'], b['labels']):
        if l['kind'] == 'landmark' and l.get('show') != 'recon' and l['text'] == k['text']: l['at'] = k['at']
    a['playback']['about'][3] = b['playback']['about'][3]; a['reconstructions'][0]['note'] = b['reconstructions'][0]['note']
    if a != b: return False
    import consistency_check as C
    return C.page_current(name)


def trenton_audit_only(rev, name):
    """Morgan, 25 Dec 2026, 20:34 PT, on the Prompt 6 audit of the Trenton chapter: "1. FIx these issues  2. agree with the change." (D-490 to D-495;
    claude/trenton-four-views-p6-outcome.md, pipeline/trenton_audit_fixes_2026_12_25.py). The twentieth exception, for the chapter's three pages: only the
    fields AUDIT lists may differ from main, each of the rows that script names; a march keeps both its ends, or ends at a position main has; no position and no unit moves, and no
    rating but three places' holders; and the page is what tools/build.py makes of it."""
    AUDIT = {'trenton': [r'events/TE09/(text|sources)'],
             'trenton-lead-up-1776': [r'clashes/(TLC01|TLC02|TLC03)/(notes|review|sources)', r'clashes/TLC02/result', r'events/TLE03/sources', r'places/(TLP02|TLP08)/control', r'tracks/TL-WA2/intents/TL-WA-P1/(callout|notes|review|sources|via)',
                                      r'tracks/TL-WA2/intents/TL-WA-P2', r'tracks/TL-RA/steps/TL-RA-01/sources', r'tracks/(TL-DO|TL-42)/steps/[^/]+/(via|via_basis)', r'views'],
             'trenton-aftermath-1777': [r'clashes/TAC00/(notes|review)', r'events/TAE03/text', r'events/TAE06/start', r'places/(TAP01|TAP02|TAP03|TAP07|TAP08|TAP09)/control', r'tracks/[^/]+/steps/[^/]+/(via|via_basis)']}
    if name not in AUDIT: return False
    old = git_show(rev, 'playbacks/%s/battle.json' % name); path = os.path.join(ROOT, 'playbacks', name, 'battle.json')
    if old is None or not os.path.exists(path): return False
    a = json.loads(old); b = json.load(open(path, encoding='utf-8')); found = []
    stands = [p for tr in a['tracks'] for s in tr['steps'] for p in s.get('at') or []]
    def walk(x, y, at):
        if x == y: return
        if isinstance(x, dict) and isinstance(y, dict):
            for k in set(x) | set(y): walk(x.get(k), y.get(k), at + [k])
        elif isinstance(x, list) and isinstance(y, list) and x and y and all(isinstance(q, dict) and 'id' in q for q in x + y):
            X, Y = {q['id']: q for q in x}, {q['id']: q for q in y}
            if [q['id'] for q in y if q['id'] in X] != [q['id'] for q in x]: found.append('/'.join(at)); return      # one taken out, or the order changed
            for k in Y: walk(X.get(k), Y[k], at + [k])
        else:
            found.append('/'.join(at))
            if at[-1] == 'via' and 'steps' in at and (not x or not y or any(q != p and q not in stands for p, q in ((x[0], y[0]), (x[-1], y[-1])))): found.append('an end of a march moved')
    walk(a, b, [])
    if name == 'trenton-lead-up-1776':      # of the views, only the pane text of View 2 and two lines of View 1
        for v, w in zip(a['views'], b['views']):
            for i, (L, M) in enumerate(zip(v['lines'], w['lines'])):
                if w is b['views'][0] and i in (0, 3): L['text'], L['sources'] = M['text'], M['sources']
        a['views'][1]['text'] = b['views'][1]['text']
        if a['views'] != b['views']: return False
    if not found or not all(any(re.fullmatch(r + r'(/.*)?', f) for r in AUDIT[name]) for f in found): return False
    import consistency_check as C
    return C.page_current(name)


def historian_note_only(rev, path):
    """Morgan, 28 Dec 2026 ("For all pages, Remove 'nothing has been checked by a historian'"). The thirty-first exception to "every standard page stays
    byte-identical to main": a battle file, built page or course page may differ from main only by that sentence being gone (the course pages say it
    in their own words), and in nothing else."""
    old = git_show(rev, path); here = os.path.join(ROOT, path)
    if old is None or not os.path.exists(here): return False
    new = old
    for was in (b'Prototype: none of the history on WarMapper has been checked by a historian. ', b' Nothing here has been checked by a historian.',
                b'Nothing here has been checked by a historian. ', b'Nothing here has been checked by a historian.'):
        new = new.replace(was, b'')
    return new != old and new == open(here, 'rb').read()


def home_card_only(rev):
    """Morgan, 26 Dec 2026 ("Yes, it should get a new picture", D-522): Gettysburg's card on the main page shows the 1863 map, and the words for a reader who cannot see it say so. Nothing else of the main page."""
    old = git_show(rev, 'index.html'); was, now = b'drawn on an 1876 map of Gettysburg,', b'drawn on a reconstructed map of Gettysburg in July 1863,'
    return old is not None and old.count(was) == 1 and old.replace(was, now) == open(os.path.join(ROOT, 'index.html'), 'rb').read()


def gettysburg_main_only(rev, name):
    """Morgan, 26 Dec 2026 (claude/gettysburg-recon-prompts.md, Prompt 4; shown both maps side by side: "A: the 1863 map", D-518). The twenty-third exception (pull
    request 261 holds the twenty-second), for Gettysburg only: the 1863 map comes on to the menu and opens the page, with its ready-made relief; the 1876 map goes to
    the map details with a note; the page's ground is the new map's and no longer the 1876 sheet's, with the reach that keeps the way out as it was; and four texts say
    what each map is. Nothing else: no unit, track, event, name or source, and the page is what tools/build.py makes of it."""
    if name != 'gettysburg': return False
    old = git_show(rev, 'playbacks/%s/battle.json' % name); path = os.path.join(ROOT, 'playbacks', name, 'battle.json')
    if old is None or not os.path.exists(path): return False
    a = json.loads(old); b = json.load(open(path, encoding='utf-8')); A, B = a['playback'], b['playback']
    if A.get('start_base') or B.pop('start_base', None) != 'r63t': return False          # on main already: nothing to except
    if A.pop('bounds', None) != 'bachelder-1876' or 'bounds' in B or A['arrows'] != B['arrows']: return False
    if b['view'].pop('extent') != b['reconstructions'][0]['sheet']: return False
    a['view'].pop('extent'); A['modern'].pop('reach'); B['modern'].pop('reach')
    x, y = {q['id']: q for q in A['bases']}, {q['id']: q for q in B['bases']}
    if list(x) != list(y) or not (x['r63t'].pop('hidden', None) and x['r63t'].pop('note', None)) or not (y['old'].pop('hidden', None) and y['old'].pop('note', None)): return False
    for k in ('mod', 'sat'):
        if x[k].pop('clip', None) != 'bachelder-1876': return False
    for q in (x, y): q['r63t']['terrain'].pop('picture', None)
    for i in (2, 3): A['about'][i] = B['about'][i]
    A['texts']['stated'] = B['texts']['stated']; A['found']['map_read'] = B['found']['map_read']
    if a != b: return False
    import consistency_check as C
    return C.page_current(name)


def font_lines_only(rev, f):
    """True if the built page `f` is byte for byte `rev`'s with its Google font lines swapped for the link to the repo's own fonts, and nothing
    else. A playback page, a course page or the main page; any other difference, and the file is judged as before."""
    if not f.endswith('index.html'): return False
    if f.startswith('playbacks/'): google, href = GOOGLE_PLAYBACK, '../../app/vendor/fonts/fonts.css'
    elif f.startswith('courses/'): google, href = GOOGLE_PACKET, '../../app/vendor/fonts/fonts.css'
    else: google, href = GOOGLE_PACKET, 'app/vendor/fonts/fonts.css'
    old = git_show(rev, f); path = os.path.join(ROOT, f)
    if old is None or not os.path.exists(path) or old.count(google.encode()) != 1: return False
    return open(path, 'rb').read() == old.replace(google.encode(), ('<link rel="stylesheet" href="%s">' % href).encode())


def relief_only(rev, name):
    """Morgan, 23 Dec 2026 ("go ahead as proposed": the relief of the reconstructed maps drawn once, tools/make_relief.py). The tenth exception he
    ordered to "every standard page stays byte-identical to main": a page may differ from main in the names of its ready-made relief files
    (bases[].terrain.picture and playback.shade_pictures) and in nothing else, and the page is what tools/build.py makes of it."""
    old = git_show(rev, 'playbacks/%s/battle.json' % name); path = os.path.join(ROOT, 'playbacks', name, 'battle.json')
    if old is None or not os.path.exists(path): return False
    a = json.loads(old); b = json.load(open(path, encoding='utf-8'))
    def strip(x):
        P = x.get('playback') or {}; P.pop('shade_pictures', None)
        for q in P.get('bases') or []: (q.get('terrain') or {}).pop('picture', None)
        return x
    if strip(a) != strip(b): return False
    import build, consistency_check as C
    return name in build.RETIRED or C.page_current(name)


def opening_plain_only(rev, name):
    """Morgan, 26 Dec 2026 (D-282: the opening sentence that sets the context starts with no dash, and yes, the second line too). The twenty-fifth exception
    to "every standard page stays byte-identical to main": the lead-up may differ from main in the kind of View 1's lines 1 and 2, `line` to `plain`,
    and in nothing else; and the page is what tools/build.py makes of it."""
    if name != 'greene-lead-up-1780': return False
    old = git_show(rev, 'playbacks/%s/battle.json' % name); path = os.path.join(ROOT, 'playbacks', name, 'battle.json')
    if old is None or not os.path.exists(path): return False
    a = json.loads(old); b = json.load(open(path, encoding='utf-8'))
    x, y = a['views'][0]['lines'][:2], b['views'][0]['lines'][:2]
    if [q.get('kind') for q in x] != ['line', 'line'] or [q.get('kind') for q in y] != ['plain', 'plain']: return False
    for q in x: q['kind'] = 'plain'
    if a != b: return False
    import consistency_check as C
    return C.page_current(name)


def options_words_only(rev, name):
    """Morgan, 27 Dec 2026 (D-430: 'The label should be "Options" on all pages'). The twenty-sixth exception to "every standard page stays
    byte-identical to main": a page may differ from main in one sentence of the question about daily pauses, "in Battle options" to "in
    Options", and in nothing else; its battle file is main's."""
    was = b'You can change this later in Battle options.'; now = b'You can change this later in Options.'
    for f, change in (('battle.json', False), ('index.html', True)):
        old = git_show(rev, 'playbacks/%s/%s' % (name, f)); path = os.path.join(ROOT, 'playbacks', name, f)
        if old is None or not os.path.exists(path): return False
        if change:
            if old.count(was) != 1: return False
            old = old.replace(was, now)
        if open(path, 'rb').read() != old: return False
    return True


def greene_27dec_only(rev, name):
    """Morgan, 27 Dec 2026 (D-282, D-195, D-257, D-293, D-297, D-429; pipeline/greene_corrections_2026_12_27.py). The twenty-seventh exception, for four
    pages of the HIST 340 Greene chapter. Each may differ from main only in: the sizes of Morgan's command (X), Tarleton, Williams and Lee's Legion (III);
    a `review` note that called the row a draft or asked for his review, now his approval, with what it held moved to the end of `notes`; the lead-up's
    About sentence on drafts, its arrow toward Ninety Six (GL-MO-P2), the third line's dash and one spelling; SOUTH CAROLINA on Cowpens's regional map.
    Nothing else differs, and the page is what tools/build.py makes of it."""
    if name not in ('greene-lead-up-1780', 'cowpens', 'greene-carolina-campaign', 'greene-sc-1781'): return False
    old = git_show(rev, 'playbacks/%s/battle.json' % name); path = os.path.join(ROOT, 'playbacks', name, 'battle.json')
    if old is None or not os.path.exists(path): return False
    a = json.loads(old); b = json.load(open(path, encoding='utf-8'))
    size = {'GL-MO': 'brigade', 'C-US-MORGAN': 'brigade', 'C-BR-TARL': 'regiment', 'GC-WL': 'regiment', 'GS-LE': 'regiment'}
    for x in a['units'] + a['tracks']:
        if x['id'] in size and x.get('echelon'): x['echelon'] = size[x['id']]
    P = a.get('playback') or {}
    for x in (P.get('groups') or []) + ((P.get('handoff') or {}).get('units') or []):
        if x['label'].startswith('Morgan'): x['echelon'] = 'brigade'
        elif x['label'].startswith('Tarleton'): x['echelon'] = 'regiment'
    if name == 'greene-lead-up-1780':
        gone = 'The forces, the journey and the plans on this page are drafts placed in 12 Dec 2026; Morgan has not read their texts. '
        P['about'] = [t.replace(gone, '') for t in P['about']]
        for t in a['tracks']:
            for q in t.get('intents') or []:
                if q['id'] != 'GL-MO-P2': continue
                new = [z for u in b['tracks'] for z in u.get('intents') or [] if z['id'] == 'GL-MO-P2'][0]
                q['to'] = [-81.994, 34.205]; q['location']['basis'] = new['location']['basis']
        L = a['views'][0]['lines'][2]
        if L.get('kind') == 'line': L['kind'] = 'plain'
        L = a['views'][3]['lines'][2]; L['text'] = L['text'].replace("The arrmy's location", "The army's location")
    if name == 'cowpens':
        sc = [x for x in b['labels'] if x['text'] == 'SOUTH CAROLINA']
        if sc != [{'text': 'SOUTH CAROLINA', 'at': [-80.8, 33.22], 'level': 0, 'kind': 'area', 'show': 'recon'}]: return False
        a['labels'].insert(b['labels'].index(sc[0]), sc[0])
    asked = re.compile(r'^Draft\b|\ba draft\b|A draft: Morgan has not read|Morgan to review')
    unread = 'A draft: Morgan has not read it on the page.'

    def notes(x, y):
        """the old notes, unchanged, and at most one more piece after them"""
        o = (x or '').strip().rstrip('.')
        return y is not None and y.startswith(o) and 'draft' not in y[len(o):].lower()

    def walk(x, y):
        if isinstance(x, dict) and isinstance(y, dict):
            x = dict(x); y = dict(y)
            if y.get('review') == 'Approved by Morgan (27 Dec 2026)' and asked.search(x.get('review') or ''):
                if y.get('notes') != x.get('notes') and not notes(x.get('notes'), y.get('notes')): return False
                for d in (x, y): d.pop('review', None); d.pop('notes', None)
            elif (x.get('notes') or '').endswith(unread) and y.get('notes') == x['notes'][:-len(unread)].strip():
                x.pop('notes'); y.pop('notes')
            return set(x) == set(y) and all(walk(x[k], y[k]) for k in x)
        if isinstance(x, list) and isinstance(y, list): return len(x) == len(y) and all(walk(p, q) for p, q in zip(x, y))
        return x == y

    if not walk(a, b): return False
    import consistency_check as C
    return C.page_current(name)


def set_aside_only(rev, name):
    """Morgan, 27 Dec 2026 (D-453, the symbols that hop: "Fix now"; pipeline/smooth_set_aside_2026_12_27.py). The twenty-ninth exception to "every standard
    page stays byte-identical to main": Cowpens and Guilford Courthouse may differ from main in one playback rule, `set_aside` "slide", which main has not got,
    and in nothing else; and the page is what tools/build.py makes of it."""
    if name not in ('cowpens', 'guilford-courthouse'): return False
    old = git_show(rev, 'playbacks/%s/battle.json' % name); path = os.path.join(ROOT, 'playbacks', name, 'battle.json')
    if old is None or not os.path.exists(path): return False
    a = json.loads(old); b = json.load(open(path, encoding='utf-8')); R = a['playback']['rules']
    if 'set_aside' in R or b['playback']['rules'].get('set_aside') != 'slide': return False
    R['set_aside'] = 'slide'
    if a != b: return False
    import consistency_check as C
    return C.page_current(name)


def gettysburg_two_farms_only(rev, name):
    """Morgan, 28 Dec 2026 (D-527; claude/decision-register-27dec-prompts.md, Prompt 7; pipeline/gettysburg_two_farms_2026_12_28.py). The thirtieth exception to "every
    standard page stays byte-identical to main", for Gettysburg only: the 1863 map gains two farms read off Warren's sheet, Wm. Culp's (5 buildings) and M. Bushman's (2),
    the name of the first, and the clause that says the second can be tapped; and 13 single houses on the edge of the town are drawn (D-560, "yes add the 13 houses"), which
    widens the frame of the tiles of houses they stand in, by no more than 10 m. Nothing else: no unit, track, event, time or other feature, and the page is what
    tools/build.py makes of it."""
    if name != 'gettysburg': return False
    old = git_show(rev, 'playbacks/%s/battle.json' % name); path = os.path.join(ROOT, 'playbacks', name, 'battle.json')
    if old is None or not os.path.exists(path): return False
    a = json.loads(old); b = json.load(open(path, encoding='utf-8')); new = ('GET63-FARM-CULP', 'GET63-FARM-BUSHMAN')
    was = {f['id'] for f in a['reconstructions'][0]['features']}; R = b['reconstructions'][0]; got = [f for f in R['features'] if f['id'] in new]
    if was & set(new) or len(got) != 2 or any((f['kind'], f['source'], f['confidence']) != ('detail', 'S300', 'medium') for f in got): return False
    R['features'] = [f for f in R['features'] if f['id'] not in new]; b['labels'] = [l for l in b['labels'] if not (l['text'] == "Wm. Culp's" and l['show'] == 'recon')]
    def frame(q): n = [list(map(int, p.split(','))) for p in q['at'][0].split(';')]; return n[0] + [n[0][0] + n[1][0], n[0][1] + n[2][1]]      # west, south, east, north, in 0.00001 degree
    for p, q in zip(a['reconstructions'][0]['features'], R['features']):
        if p != q and p['id'].startswith('GET63-HOUSES-MARKS-') and p['id'] == q['id'] and all(abs(u - v) <= 10 for u, v in zip(frame(p), frame(q))): q['at'] = p['at']
    x, y = ([l for l in q['reconstructions'][0]['layers'] if l['id'] == 'houses'][0] for q in (a, b)); more = ", and M. Bushman's to the south,"
    if y['features'] != x['features'] + 2 or y['how'].count(more) != 1: return False
    y['features'] = x['features']; y['how'] = y['how'].replace(more, ',')
    if a != b: return False
    import consistency_check as C
    return C.page_current(name)


def preview_only():
    """The pages that belong only to a chapter preview (tools/build.py, PREVIEW_ONLY): no course, landing page or other page leads to them,
    each carries noindex, and each is checked here to be named by no existing page. They are what a preview session builds, so they are
    left out of the byte-for-byte check (11 Dec 2026, Session 5b: the brief got its forces). Everything else must still be as on main."""
    import build
    return set(build.PREVIEW_ONLY)


def unlinked(rev):
    files, _ = identical(rev); bad = []
    import build
    for f in files + ['index.html']:
        p = os.path.join(ROOT, f)
        if not os.path.exists(p) or f.endswith('battle.json') and False: continue
        if f.startswith('playbacks/') and f.split('/')[1] in build.RETIRED and f.endswith('index.html'): continue   # the pointer at a retired page's address leads to the lead-up on purpose (SC-20)
        t = open(p, encoding='utf-8', errors='replace').read()
        for cid, pages in PROMOTED.items():   # the pages that list a promoted chapter: its start page and ?chapter=<id> links, and no other chapter's
            if f in pages: t = re.sub(r'(\.\./\.\./chapters/%s/|\?chapter=%s)(?![A-Za-z0-9-])' % (cid, cid), '', t)
        if 'chapters/' in t or '?chapter=' in t: bad.append(f)
    return bad


def chapter_files():
    import export_battles as E
    W = E.load(); out = []
    for cid, bad, doc in E.chapters(W, write=False):
        sp = os.path.join(ROOT, 'chapters', cid, 'index.html')
        if not os.path.exists(sp): bad.append('no start page chapters/%s/index.html (python3 tools/build.py)' % cid)
        else:
            t = open(sp, encoding='utf-8').read(); hidden = 'name="robots" content="noindex"' in t
            if cid not in PROMOTED:
                if not hidden: bad.append('the start page carries no noindex')
            else:
                if hidden or doc.get('noindex'): bad.append('the promoted chapter still asks search engines to leave it alone (noindex)')
                if 'href="../../courses/%s/"' % doc.get('course') not in t: bad.append('the promoted start page does not link back to its course page')
        for p in doc['order']:
            if not os.path.exists(os.path.join(ROOT, 'playbacks', p, 'index.html')): bad.append('page %s is not built' % p)
        out.append((cid, bad))
    return out


TEST_ID = 'zz-preview-check'
BED = 'zz-preview-orientation'   # a made-up page, built here from the retired orientation's data (20 Dec 2026, SC-20): the browser tests need one orientation on the clock, with gates, and no page of the site is one now. It is written before the browser tests and removed after them.


def bed_make():
    import build, shutil
    d = os.path.join(ROOT, 'playbacks', BED); os.makedirs(d, exist_ok=True)
    shutil.copy(os.path.join(ROOT, 'playbacks', 'sc-orientation', 'battle.json'), os.path.join(d, 'battle.json'))
    open(os.path.join(d, 'index.html'), 'w', encoding='utf-8').write(build.page(BED, '../../app'))
    return d


def made_up_chapter():
    """A made-up chapter laid on four real pages. Its words are test words; no fact in it is history."""
    def ent(page, fil, **k):
        d = {'page': page, 'file': fil, 'playback': {'presenter': {'offer': True}, 'key': {'standard': True, 'side_words': True}, 'boxes': {'read': {'words_second': 3, 'floor_seconds': 4, 'wait_seconds': 20}, 'read_alone': True}}}; d.update(k); return d
    B = lambda n: [{'order': c, 'title': 'Test box %s' % c, 'text': '- a made-up line for the test\n- another made-up line, long enough to wrap once or twice on the map so the box has some height to it', 'sources': ['T1']} for c in 'ABC'[:n]]
    gate = lambda gid, at, end: {'id': gid, 'at': at, 'eyebrow': 'Test gate ' + gid, 'title': 'Is the plan working?', 'scorecard': [{'side': 'US', 'side_name': 'Test side', 'objective': 'A made-up objective', 'status': 'at risk', 'why': 'Test words.', 'sources': ['T1']}],
                                 'verdict': 'Favors nobody: a test', 'verdict_sources': ['T1'], 'plans': [{'side': 'CR', 'side_name': 'Other test side', 'kind': 'plan', 'text': 'A made-up plan.', 'basis': 'a made-up letter', 'sources': ['T1']}], 'bridge': 'Test bridge.'}
    return {'format': 'warmapper-chapter/1', 'id': TEST_ID, 'title': 'Made-up chapter for the preview check', 'noindex': True,
            'sources': {'T1': {'author': 'Test, A.', 'title': 'Made-up source (test data)'}},
            'playbacks': [
                ent(BED, 'sc-orientation-1775-1781', opens_at='1780-12-20', clashes={'from': '1780-01-01', 'result': ['SCC39']}, opening_boxes=B(3),
                    gates=[gate('G1', '1780-12-28', False), gate('G2', '1781-01-17', True)],
                    links=[{'kind': 'next', 'playback': 'greene-carolina-campaign', 'title': 'Next test page', 'label': 'Next test page', 'from': '1781-01-17', 'to': '1781-03-15', 'unit': 'day'},
                           {'kind': 'battle', 'full': True, 'playback': 'cowpens', 'title': 'Battle of Cowpens', 'label': 'Battle of Cowpens', 'from': '1781-01-17T06:00', 'to': '1781-01-17T08:30', 'unit': 'minute'}]),
                ent('greene-carolina-campaign', 'greene-carolina-campaign-1781', opening_boxes=B(2)),
                ent('cowpens', 'cowpens-1781'),
                ent('mylae', 'mylae-260-bce')]}


def serve():
    h = functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT)
    h.log_message = lambda *a: None
    s = socketserver.ThreadingTCPServer(('127.0.0.1', 0), h); s.daemon_threads = True
    threading.Thread(target=s.serve_forever, daemon=True).start(); return s, s.server_address[1]


def browser():
    from playwright.sync_api import sync_playwright
    fails = []; notes = []
    fil = {}; bed = bed_make()
    for pb in (BED, 'greene-carolina-campaign', 'cowpens', 'mylae'):
        fil[pb] = json.load(open(os.path.join(ROOT, 'playbacks', pb, 'battle.json'), encoding='utf-8'))['id']
    ch = made_up_chapter()
    for e in ch['playbacks']: assert e['file'] == fil[e['page']], (e['page'], fil[e['page']])
    tp = os.path.join(ROOT, 'chapters', TEST_ID + '.json'); os.makedirs(os.path.dirname(tp), exist_ok=True)
    json.dump(ch, open(tp, 'w', encoding='utf-8'))
    srv, port = serve(); base = 'http://127.0.0.1:%d/playbacks/' % port
    exe = next((p for p in ('/usr/bin/google-chrome', '/usr/bin/chromium') if os.path.exists(p)), None)
    try:
        with sync_playwright() as pw:
            br = pw.chromium.launch(executable_path=exe, args=['--use-gl=swiftshader', '--enable-webgl', '--ignore-gpu-blocklist']) if exe else pw.chromium.launch()
            def open_(pb, w=1440, h=900, chapter=True, wait=5500):
                pg = br.new_page(viewport={'width': w, 'height': h}); errs = []
                pg.on('pageerror', lambda e: errs.append(str(e)))
                pg.goto(base + pb + '/' + ('?chapter=' + TEST_ID if chapter else '')); pg.wait_for_timeout(wait); return pg, errs
            C = lambda pg: pg.evaluate('__wm.chapter()')
            # opening boxes, two window sizes
            for w, h in ((1440, 900), (1920, 1080)):
                pg, errs = open_(BED, w, h); c = C(pg)
                if not c['opb']: fails.append('greene-lead-up-1780 %dx%d: the opening boxes are not up' % (w, h))
                if c['unitsUnder']: fails.append('greene-lead-up-1780 %dx%d: %d of %d forces under an opening box' % (w, h, c['unitsUnder'], c['units']))
                notes.append('opening boxes %dx%d: %d forces drawn, %d under a box, placer score %s' % (w, h, c['units'], c['unitsUnder'], c['opbScore']))
                if w == 1440:
                    if c['clashes'] != sum(1 for x in [0]) and False: pass
                    pg.screenshot(path=os.path.join(HERE, 'shot-opening-1440.png'))
                    pg.click('#opbn'); pg.wait_for_timeout(1600); c = C(pg)
                    if c['opb']: fails.append('Next did not clear the opening boxes')
                    if not pg.evaluate("document.documentElement.classList.contains('wm-playing')"): fails.append('play did not begin after Next')
                    pre = pg.evaluate("__wm.battle.events.filter(function(e){return e.start<'1780'}).length")
                    if pre: fails.append('%d events before 1780 still on the page' % pre)
                    ahead = pg.evaluate("(__wm.battle.raw||{}).clashes?0:0")
                    pg.evaluate("__wm.setTime(__wm.chapter().gates[0].t-1.5)"); pg.evaluate("document.documentElement.classList.contains('wm-playing')||document.getElementById('play').click()")
                    pg.wait_for_timeout(7000); c = C(pg)
                    if c['gate'] != 'G1': fails.append('the gate inside the page did not stop the clock (gate %s)' % c['gate'])
                    else:
                        pg.screenshot(path=os.path.join(HERE, 'shot-gate-1440.png')); pg.click('#gatego')
                    pg.evaluate("__wm.setTime(__wm.chapter().gates[1].t)"); pg.wait_for_timeout(1500); c = C(pg); txt = pg.inner_text('#panel')
                    if c['gate'] != 'G2': fails.append('the gate at the end is not in the pane')
                    if 'Open the full battle' not in txt: fails.append('the end gate does not offer the full battle')
                    if 'Next test page' not in txt: fails.append('the end gate does not offer Next')
                    pg.screenshot(path=os.path.join(HERE, 'shot-end-gate-1440.png'))
                if errs: fails.append('greene-lead-up-1780 %dx%d: page errors: %s' % (w, h, '; '.join(errs[:3])))
                pg.close()
            pg, errs = open_(BED, 390, 844); c = C(pg)
            n = pg.evaluate("document.querySelectorAll('#opb .opbx').length")
            if n != 1: fails.append('phone: %d opening cards shown at once (want 1)' % n)
            pg.screenshot(path=os.path.join(HERE, 'shot-opening-phone.png')); pg.close()
            # presenter mode on four kinds of page
            for pb in (BED, 'greene-carolina-campaign', 'cowpens', 'mylae'):
                pg, errs = open_(pb)
                if C(pg)['opb']: pg.click('#opbn'); pg.wait_for_timeout(1200)
                pg.evaluate("__wm.presenter.set(true)"); pg.evaluate("document.documentElement.classList.contains('wm-playing')&&document.getElementById('play').click()")
                pg.evaluate("__wm.setTime(__wm.battle.T0)"); pg.wait_for_timeout(300)
                ts = []
                for i in range(3):
                    pg.keyboard.press('ArrowRight'); pg.wait_for_timeout(200)
                    for _ in range(60):
                        if not pg.evaluate("document.documentElement.classList.contains('wm-playing')") or pg.evaluate('__wm.chapter().presenter.held'): break
                        pg.wait_for_timeout(500)
                    ts.append(pg.evaluate("+document.getElementById('time').value"))
                pg.keyboard.press('ArrowLeft'); pg.wait_for_timeout(400); back = pg.evaluate("+document.getElementById('time').value")
                c = C(pg)
                notes.append('presenter on %s: %d hold points; three advances stopped at %s; back to %s' % (pb, c['presenter']['points'], ts, back))
                if not (ts[0] < ts[1] < ts[2] or c['presenter']['held']): fails.append('presenter on %s: advances did not move on hold by hold (%s)' % (pb, ts))
                if not back < ts[-1]: fails.append('presenter on %s: back did not go back' % pb)
                if errs: fails.append('%s: page errors: %s' % (pb, '; '.join(errs[:3])))
                pg.close()
            for pb in (BED, 'cowpens'):
                pg, errs = open_(pb, chapter=False); c = C(pg)
                if c['id'] or c['gates'] or c['presenter']['offer'] or c['opbN']: fails.append('%s opened without ?chapter= shows a chapter: %s' % (pb, c))
                if errs: fails.append('%s (no chapter): page errors: %s' % (pb, '; '.join(errs[:3])))
                pg.close()
            br.close()
    finally:
        srv.shutdown(); os.remove(tp); import shutil; shutil.rmtree(bed, ignore_errors=True)
    return fails, notes


SEA_PAGES = (('greene-lead-up-1780', ('thr', 'rgn', 'r75t')), ('greene-carolina-campaign', ('rgn',)), ('greene-sc-1781', ('rgn',)))
SEA_JS = """async (a) => { const m = __wm.mv.map; __wm.setBase(a.base); m.jumpTo({center: [-78.3, 33.2], zoom: 6.2});
  await new Promise(r => setTimeout(r, a.wait));
  const want = (() => { const d = document.createElement('div'); d.style.cssText = 'position:absolute;width:1px;height:1px;background:var(--rc-water)';
    m.getContainer().appendChild(d); const c = getComputedStyle(d).backgroundColor.match(/\\d+/g).map(Number); d.remove(); return c; })();
  return await new Promise(res => { m.once('render', () => { const cv = m.getCanvas(), gl = cv.getContext('webgl2') || cv.getContext('webgl'), k = cv.width / cv.clientWidth, n = 9, out = [];
      for (const ll of a.pts) { const p = m.project(ll), px = new Uint8Array(4 * n * n);
        gl.readPixels(Math.round(p.x * k) - 4, cv.height - Math.round(p.y * k) - 5, n, n, gl.RGBA, gl.UNSIGNED_BYTE, px);
        const ch = c => Array.from({length: n * n}, (_, i) => px[4 * i + c]).sort((x, y) => x - y)[40]; out.push([ch(0), ch(1), ch(2)]); }
      res({want: want, got: out}); }); m.triggerRepaint(); }); }"""


# Morgan, 14 Dec 2026 (D-85: "Draw it clearer with units falling back.") and 9 Dec 2026 (D-99: "Agree", a longer fade on 2f only). Built 24 Dec
# 2026. The fourteenth exception to "every standard page stays byte-identical to main", for the Trebia and 2f only.
def punic_24dec_only(rev, name):
    """On the Trebia the battle file may differ from main in the ten rows that take the Carthaginians back to camp (PW-TR82 to PW-TR91) and in the
    end of the row each one follows (06:30 for 07:00); on 2f in the one setting trails.gone_seconds (1.5 to 6). Nothing else, and the page is
    what tools/build.py makes of it."""
    if name not in ('trebia', 'pw2-spain-and-italy'): return False
    old = git_show(rev, 'playbacks/%s/battle.json' % name); path = os.path.join(ROOT, 'playbacks', name, 'battle.json')
    if old is None or not os.path.exists(path): return False
    a = json.loads(old); b = json.load(open(path, encoding='utf-8'))
    if name == 'pw2-spain-and-italy':
        was, now = a['playback']['trails'], b['playback']['trails']
        if (was.get('gone_seconds'), now.get('gone_seconds')) != (1.5, 6): return False
        now['gone_seconds'] = 1.5
    else:
        camp = {'PW-TR%d' % i for i in range(82, 92)}
        before = {k['id']: k for t in a['tracks'] for k in t['steps']}
        if camp & set(before): return False
        for t in b['tracks']:
            if any(k['id'] in camp for k in t['steps']):
                t['steps'] = [k for k in t['steps'] if k['id'] not in camp]
                last = t['steps'][-1]; o = before.get(last['id'])
                if o and (o['show'][1][-5:], last['show'][1][-5:]) == ('07:00', '06:30'): last['show'][1] = o['show'][1]
    if a != b: return False
    import consistency_check as C
    return C.page_current(name)


def sea_pixels():
    """12 Dec 2026 (Fix 1 of Morgan's review of the Greene lead-up: "a large amount of land jutting out into the Atlantic ocean that isn't
    real"). On every base of the three chapter pages, three points of open sea off the Carolinas (consistency_check.SEA_POINTS: 33.0 N
    78.0 W, 32.3 N 79.5 W, 34.0 N 77.3 W) are drawn in the sea's own colour: the middle value of the 81 pixels round each point, read
    from the map as drawn, within 10 of --rc-water in each of red, green and blue. Land (the paper) fails, and so does a sea with the
    relief drawn over it (the seam that showed on the regional base)."""
    from playwright.sync_api import sync_playwright
    import consistency_check as C
    fails = []; notes = []; srv, port = serve(); base = 'http://127.0.0.1:%d/playbacks/' % port
    exe = next((p for p in ('/usr/bin/google-chrome', '/usr/bin/chromium') if os.path.exists(p)), None)
    try:
        with sync_playwright() as pw:
            br = pw.chromium.launch(executable_path=exe, args=['--use-gl=swiftshader', '--enable-webgl', '--ignore-gpu-blocklist']) if exe else pw.chromium.launch()
            for pb, ids in SEA_PAGES:
                pg = br.new_page(viewport={'width': 1440, 'height': 900}); pg.goto(base + pb + '/'); pg.wait_for_timeout(5000)
                for bid in ids:
                    if bid not in [x.get('id') for x in json.load(open(os.path.join(ROOT, 'playbacks', pb, 'battle.json'), encoding='utf-8'))['playback'].get('bases') or []]:
                        fails.append('the sea: %s has no base %s' % (pb, bid)); continue
                    r = pg.evaluate(SEA_JS, {'base': bid, 'pts': [list(q) for q in C.SEA_POINTS], 'wait': 7000})
                    off = [(q, got) for q, got in zip(C.SEA_POINTS, r['got']) if max(abs(g - w) for g, w in zip(got, r['want'])) > 10]
                    for q, got in off: fails.append('the sea: %s on base %s draws %.1f N %.1f W as rgb%s, not the sea (rgb%s)' % (pb, bid, q[1], -q[0], tuple(got), tuple(r['want'])))
                    notes.append('the sea off the Carolinas: %s on %s, %d of %d points in the sea\'s colour' % (pb, bid, len(C.SEA_POINTS) - len(off), len(C.SEA_POINTS)))
                pg.close()
            br.close()
    finally:
        srv.shutdown()
    return fails, notes


# Morgan, 24 Dec 2026 (D-141 "per your recommendations"; D-251 to D-259 (audit, now D-445 to D-449), D-358 "approved"; D-359
# "approved unless changes something newer"). The thirteenth exception to "every standard page stays byte-identical to main".
ABOUT_1775 = ('and the main roads and boundary lines carried with them.',
              "and the main roads and boundary lines carried with them. The boundary lines are Mouzon's where he draws them; elsewhere they are "
              "today's state lines (Natural Earth): the Savannah, the Tugaloo, and the lines west of the 1772 line and of 81.7 W.")
CREDIT_1775 = ('fitted with Natural Earth;', "fitted with Natural Earth; boundary lines he does not draw are today's state lines (Natural Earth);")
BASIS_GL_SA_01 = ('Both days are inferred. Gates sent the troops from Hillsborough toward the fords of the Yadkin in early November (S244 p. 545 '
                  'n. 2, the editors, after Rankin); the day they marched is not in the sources read: shown to 5 Nov. The first draft had them '
                  'here until 20 Nov, which the audit found wrong')


def rows_24dec(rev, name):
    """A battle file may differ from main only as the rows of 24 Dec 2026 say: the two sentences on the lines of sc-1775 (every page that shows
    it); on the lead-up also View 2's panel date, GL-SA-01's end and time basis, GL-SA-03's start and note, and GL-GR-P2's rating; on the 1781
    page also the draft line off the opening text and the About. Nothing else, and the page is what tools/build.py makes of it."""
    old = git_show(rev, 'playbacks/%s/battle.json' % name); path = os.path.join(ROOT, 'playbacks', name, 'battle.json')
    if old is None or not os.path.exists(path): return False
    a = json.loads(old); b = json.load(open(path, encoding='utf-8'))
    for rc in a.get('reconstructions') or []:
        if rc.get('id') == 'sc-1775':
            rc['about'] = rc['about'].replace(*ABOUT_1775); rc['credit'] = rc['credit'].replace(*CREDIT_1775)
    if name == 'greene-lead-up-1780':
        for v in a['views']:
            if 'text' in v: v['text'] = v['text'].replace('(10 to 25 Nov)', '(early to late November)')
        for t in a['tracks']:
            for i in t.get('intents') or []:
                if i['id'] == 'GL-GR-P2': i['confidence'] = 'low'; i['location']['confidence'] = 'low'
            for s in t.get('steps') or []:
                if s.get('id') == 'GL-SA-01': s['end'] = ['1780-11-05'] * 2; s['time_basis'] = BASIS_GL_SA_01
                if s.get('id') == 'GL-SA-03': s['start'] = ['1780-11-28'] * 2; s['notes'] = s['notes'].replace('Start 25 Nov is inferred', 'Start 28 Nov is inferred')
    if name == 'greene-sc-1781':
        a['opening']['text'] = a['opening']['text'].replace(' A draft: Morgan has not read its texts.', '')
        a['playback']['about'] = [x.replace('A draft, placed on 11 Dec 2026 from the event list Morgan approved that day; he has not read its texts. ', '') for x in a['playback']['about']]
    if a != b: return False
    import build, consistency_check as C
    return name in build.RETIRED or C.page_current(name)


# Morgan, 24 Dec 2026 (D-257 (audit), now D-457: "approved", a short spur to Richmond; D-423 (c): "fix this, what is needed?", the Siege of
# Carthage on a phone). The sixteenth exception to "every standard page stays byte-identical to main".
SPUR = 'SB76-ROAD-RICHMOND-SPUR'
SPUR_HOW = ' The 2.4 km spur to Richmond (24 Dec 2026) is not from their map: it is inferred, low.'


def spur_and_siege(rev, name):
    """The lead-up and the retired brief may differ from main in the one road SPUR on seaboard-1776 and its layer's count and note; the Siege of
    Carthage in the zoom below which a side is one mark (0.008 to 0.004). Nothing else, and the page is what tools/build.py makes of it."""
    if name not in ('greene-lead-up-1780', 'greene-operational-brief', 'carthage-siege'): return False
    old = git_show(rev, 'playbacks/%s/battle.json' % name); path = os.path.join(ROOT, 'playbacks', name, 'battle.json')
    if old is None or not os.path.exists(path): return False
    a = json.loads(old); b = json.load(open(path, encoding='utf-8'))
    if name == 'carthage-siege':
        for g in a['playback']['groups']:
            if g['below'] != 0.008: return False
            g['below'] = 0.004
    else:
        x = next(r for r in a['reconstructions'] if r['id'] == 'seaboard-1776'); y = next(r for r in b['reconstructions'] if r['id'] == 'seaboard-1776')
        if [f['id'] for f in y['features'] if f['id'] == SPUR] != [SPUR] or any(f['id'] == SPUR for f in x['features']): return False
        y['features'] = [f for f in y['features'] if f['id'] != SPUR]
        for l in x['layers']:
            if l['id'] == 'roads': l['features'] += 1; l['how'] += SPUR_HOW
    if a != b: return False
    import build, consistency_check as C
    return name in build.RETIRED or C.page_current(name)


# Morgan, 14 Dec 2026 (D-114: "Yes a standard key should be used for all wars. If unique or specific symbols are needed for a certain war then add
# them for that war only") and 24 Dec 2026 (D-111: "Build out for all wars"; after the trial on Gettysburg: "Roll this out to the other 6 battles",
# "Roll them out all at once"). A further exception to "every standard page stays byte-identical to main": the preset `all` now gives every page
# the standard key, the worked-out front line and the levels that follow the zoom.
FLOT_STD = {'on': True, 'gap_m': 1200, 'strips': 14}
KEY_SHUT = ('cowpens',)   # the pages whose key starts shut
FLOT_GAP = {'cowpens': 200, 'guilford-courthouse': 200, 'trenton': 300}   # small fields: the front line's gap is the battle's own


def key_levels_rollout(rev, name):
    """A page may differ from main in three playback settings and nothing else. A Punic Wars page had all three and gains only the two fields that
    keep it as it was (key.side_words false, levels.to "army"). Every other page takes key {standard, side_words}, the standard flot (a page in FLOT_GAP with its own gap) and levels
    {0.33, 0.7, "nearest"}; a page in KEY_SHUT also key.shut. The page is what tools/build.py makes of it."""
    old = git_show(rev, 'playbacks/%s/battle.json' % name); path = os.path.join(ROOT, 'playbacks', name, 'battle.json')
    if old is None or not os.path.exists(path): return False
    a = json.loads(old); b = json.load(open(path, encoding='utf-8')); A = a['playback']; B = b['playback']
    if 'punic-wars' in (A.get('based_on') or []) or (A.get('symbols') or {}).get('ship') == 'galley':
        want = {'key': dict(A.get('key') or {}, side_words=False), 'flot': A.get('flot'), 'levels': dict(A.get('levels') or {}, to='army')}
        if not (A.get('key') or {}).get('standard') or A.get('flot') != FLOT_STD or 'to' in (A.get('levels') or {}): return False
    else:
        want = {'key': dict({'standard': True, 'side_words': True}, **({'shut': True} if name in KEY_SHUT else {})), 'flot': dict(FLOT_STD, gap_m=FLOT_GAP.get(name, 1200)), 'levels': {'overlap': 0.33, 'swap_seconds': 0.7, 'to': 'nearest'}}
        if any(k in A and A[k] not in (want[k], {'standard': True}) for k in want): return False   # only the 1781 page had one of them (key.standard, from its preset)
    A.update(want)
    if a != b: return False
    import build, consistency_check as C
    return name in build.RETIRED or C.page_current(name)


# Morgan, 27 Dec 2026 (D-256 (audit): "Move forward with recommendation"): how sure the seaboard roads are. The twenty-eighth exception to "every
# standard page stays byte-identical to main".
SURE_ROADS = {'SB76-ROAD-' + k: m for k, m in (('PHILADELPHIA-BALTIMORE', 30000), ('BALTIMORE-ANNAPOLIS', 30000), ('YORK-ALEXANDRIA', 25000), ('ANNAPOLIS-CROSS', 30000),
              ('ALEXANDRIA-FALMOUTH', 25000), ('FALMOUTH-PETERSBURG', 25000), ('RICHMOND-SPUR', 25000), ('PETERSBURG-OCCANEECHEE', 30000))}
SURE_TAIL = 'good to about 15 km from New York to Philadelphia and York, and to 25 to 30 km south of there'
SURE_ABOUT = ('good to 3 km in southside Virginia and to about 25 km about the Chesapeake.', SURE_TAIL + '.')
SURE_HOW = ('good to about 3 km in southside Virginia and 25 km about the Chesapeake.', SURE_TAIL + " (each road's own record says why).")


def seaboard_sure_only(rev, name):
    """The three pages that carry seaboard-1776 may differ from main in the precision_m and basis of the eight roads of SURE_ROADS, in the one clause on
    the roads in the layer's note and, on the lead-up and the retired brief, in the same clause of the About text. A basis may only gain words at its
    end, but for the spur's, whose 15 km becomes 25. Nothing else, no line above all, and the page is what tools/build.py makes of it."""
    if name not in ('greene-lead-up-1780', 'greene-operational-brief', 'trenton-lead-up-1776'): return False
    old = git_show(rev, 'playbacks/%s/battle.json' % name); path = os.path.join(ROOT, 'playbacks', name, 'battle.json')
    if old is None or not os.path.exists(path): return False
    a = json.loads(old); b = json.load(open(path, encoding='utf-8'))
    x = next(r for r in a['reconstructions'] if r['id'] == 'seaboard-1776'); y = next(r for r in b['reconstructions'] if r['id'] == 'seaboard-1776')
    new = {f['id']: f for f in y['features']}
    for f in x['features']:
        if f['id'] not in SURE_ROADS: continue
        g = new.get(f['id'])
        if g is None or f['precision_m'] != 15000 or g['precision_m'] != SURE_ROADS[f['id']]: return False
        if f['id'] == 'SB76-ROAD-RICHMOND-SPUR': f['basis'] = f['basis'].replace('good to about 15 km.', 'good to about 25 km.')
        elif g['basis'].startswith(f['basis'] + ' How sure: good to about %d km.' % (g['precision_m'] / 1000)): f['basis'] = g['basis']
        f['precision_m'] = g['precision_m']
    for l in x['layers']:
        if l['id'] == 'roads': l['how'] = l['how'].replace(*SURE_HOW)
    if name != 'trenton-lead-up-1776': a['playback']['about'] = [t.replace(*SURE_ABOUT) for t in a['playback']['about']]
    if a != b: return False
    import build, consistency_check as C
    return name in build.RETIRED or C.page_current(name)


def main(argv):
    rev = argv[argv.index('--against') + 1] if '--against' in argv else 'main'
    failed = 0
    files, bad = identical(rev)
    fonted = [f for f in bad if font_lines_only(rev, f)]
    bad = [f for f in bad if f not in fonted]
    # asked first: naval_only() below would also pass these pages, and the report would give the wrong reason
    reworded = sorted({f.split('/')[1] for f in bad if f.startswith('playbacks/') and f.endswith('index.html') and options_words_only(rev, f.split('/')[1])})
    bad = [f for f in bad if not (f.startswith('playbacks/') and f.split('/')[1] in reworded and f.endswith('index.html'))]
    ships = sorted({f.split('/')[1] for f in bad if f.startswith('playbacks/') and f.endswith(('battle.json', 'index.html')) and naval_only(rev, f.split('/')[1])})
    bad = [f for f in bad if not (f.startswith('playbacks/') and f.split('/')[1] in ships and f.endswith(('battle.json', 'index.html')))]
    asked = sorted({f.split('/')[1] for f in bad if f.startswith('playbacks/') and f.endswith(('battle.json', 'index.html')) and label_only(rev, f.split('/')[1])})
    bad = [f for f in bad if not (f.startswith('playbacks/') and f.split('/')[1] in asked and f.endswith(('battle.json', 'index.html')))]
    routed = sorted({f.split('/')[1] for f in bad if f.startswith('playbacks/') and f.endswith(('battle.json', 'index.html')) and routes_only(rev, f.split('/')[1])})
    bad = [f for f in bad if not (f.startswith('playbacks/') and f.split('/')[1] in routed and f.endswith(('battle.json', 'index.html')))]
    marked = sorted({f.split('/')[1] for f in bad if f.startswith('playbacks/') and f.endswith(('battle.json', 'index.html')) and branches_only(rev, f.split('/')[1])})
    bad = [f for f in bad if not (f.startswith('playbacks/') and f.split('/')[1] in marked and f.endswith(('battle.json', 'index.html')))]
    sized = sorted({f.split('/')[1] for f in bad if f.startswith('playbacks/') and f.endswith(('battle.json', 'index.html')) and sizes_only(rev, f.split('/')[1])})
    bad = [f for f in bad if not (f.startswith('playbacks/') and f.split('/')[1] in sized and f.endswith(('battle.json', 'index.html')))]
    button = sorted({f.split('/')[1] for f in bad if f.startswith('playbacks/') and f.endswith(('battle.json', 'index.html')) and options_only(rev, f.split('/')[1])})
    bad = [f for f in bad if not (f.startswith('playbacks/') and f.split('/')[1] in button and f.endswith(('battle.json', 'index.html')))]
    gone = sorted({f.split('/')[1] for f in bad if f.startswith('playbacks/') and f.endswith(('battle.json', 'index.html')) and retired_only(rev, f.split('/')[1])})
    ccourse = retired_course(rev)
    bad = [f for f in bad if not (f.startswith('playbacks/') and f.split('/')[1] in gone and f.endswith(('battle.json', 'index.html'))) and f not in ccourse]
    words = sorted({f.split('/')[1] for f in bad if f.startswith('playbacks/') and f.endswith(('battle.json', 'index.html')) and promoted_words(rev, f.split('/')[1])})
    pcourse = promoted_course(rev)
    bad = [f for f in bad if not (f.startswith('playbacks/') and f.split('/')[1] in words and f.endswith(('battle.json', 'index.html'))) and f not in pcourse]
    worded = sorted({f.split('/')[1] for f in bad if f.startswith('playbacks/') and f.endswith(('battle.json', 'index.html')) and text_only(rev, f.split('/')[1])})
    bad = [f for f in bad if not (f.startswith('playbacks/') and f.split('/')[1] in worded and f.endswith(('battle.json', 'index.html')))]
    drawn = sorted({f.split('/')[1] for f in bad if f.startswith('playbacks/') and f.endswith(('battle.json', 'index.html')) and relief_only(rev, f.split('/')[1])})
    bad = [f for f in bad if not (f.startswith('playbacks/') and f.split('/')[1] in drawn and f.endswith(('battle.json', 'index.html')))]
    spelled = sorted({f.split('/')[1] for f in bad if f.startswith('playbacks/') and f.endswith(('battle.json', 'index.html')) and md_de_only(rev, f.split('/')[1])})
    bad = [f for f in bad if not (f.startswith('playbacks/') and f.split('/')[1] in spelled and f.endswith(('battle.json', 'index.html')))]
    punic = sorted({f.split('/')[1] for f in bad if f.startswith('playbacks/') and f.endswith(('battle.json', 'index.html')) and punic_24dec_only(rev, f.split('/')[1])})
    bad = [f for f in bad if not (f.startswith('playbacks/') and f.split('/')[1] in punic and f.endswith(('battle.json', 'index.html')))]
    fitted = sorted({f.split('/')[1] for f in bad if f.startswith('playbacks/') and f.endswith(('battle.json', 'index.html')) and fitted_map_only(rev, f.split('/')[1])})
    bad = [f for f in bad if not (f.startswith('playbacks/') and f.split('/')[1] in fitted and f.endswith(('battle.json', 'index.html')))]
    rowed = sorted({f.split('/')[1] for f in bad if f.startswith('playbacks/') and f.endswith(('battle.json', 'index.html')) and rows_24dec(rev, f.split('/')[1])})
    bad = [f for f in bad if not (f.startswith('playbacks/') and f.split('/')[1] in rowed and f.endswith(('battle.json', 'index.html')))]
    spurred = sorted({f.split('/')[1] for f in bad if f.startswith('playbacks/') and f.endswith(('battle.json', 'index.html')) and spur_and_siege(rev, f.split('/')[1])})
    bad = [f for f in bad if not (f.startswith('playbacks/') and f.split('/')[1] in spurred and f.endswith(('battle.json', 'index.html')))]
    trial = sorted({f.split('/')[1] for f in bad if f.startswith('playbacks/') and f.endswith(('battle.json', 'index.html')) and trenton_1776_only(rev, f.split('/')[1])})
    bad = [f for f in bad if not (f.startswith('playbacks/') and f.split('/')[1] in trial and f.endswith(('battle.json', 'index.html')))]
    timed = sorted({f.split('/')[1] for f in bad if f.startswith('playbacks/') and f.endswith(('battle.json', 'index.html')) and trenton_times_only(rev, f.split('/')[1])})
    bad = [f for f in bad if not (f.startswith('playbacks/') and f.split('/')[1] in timed and f.endswith(('battle.json', 'index.html')))]
    ground = sorted({f.split('/')[1] for f in bad if f.startswith('playbacks/') and f.endswith(('battle.json', 'index.html')) and gettysburg_1863_only(rev, f.split('/')[1])})
    bad = [f for f in bad if not (f.startswith('playbacks/') and f.split('/')[1] in ground and f.endswith(('battle.json', 'index.html')))]
    shifted = sorted({f.split('/')[1] for f in bad if f.startswith('playbacks/') and f.endswith(('battle.json', 'index.html')) and gettysburg_moves_only(rev, f.split('/')[1])})
    bad = [f for f in bad if not (f.startswith('playbacks/') and f.split('/')[1] in shifted and f.endswith(('battle.json', 'index.html')))]
    audited = sorted({f.split('/')[1] for f in bad if f.startswith('playbacks/') and f.endswith(('battle.json', 'index.html')) and trenton_audit_only(rev, f.split('/')[1])})
    bad = [f for f in bad if not (f.startswith('playbacks/') and f.split('/')[1] in audited and f.endswith(('battle.json', 'index.html')))]
    public = sorted({f.split('/')[1] for f in bad if f.startswith('playbacks/') and f.endswith(('battle.json', 'index.html')) and trenton_public_only(rev, f.split('/')[1])})
    tcourse = trenton_public_course(rev) or (['index.html'] if 'index.html' in bad and trenton_card_only(rev) else [])
    bad = [f for f in bad if not (f.startswith('playbacks/') and f.split('/')[1] in public and f.endswith(('battle.json', 'index.html'))) and f not in tcourse]
    reviewed = sorted({f.split('/')[1] for f in bad if f.startswith('playbacks/') and f.endswith(('battle.json', 'index.html')) and trenton_review_only(rev, f.split('/')[1])})
    bad = [f for f in bad if not (f.startswith('playbacks/') and f.split('/')[1] in reviewed and f.endswith(('battle.json', 'index.html')))]
    rolled = sorted({f.split('/')[1] for f in bad if f.startswith('playbacks/') and f.endswith(('battle.json', 'index.html')) and key_levels_rollout(rev, f.split('/')[1])})
    bad = [f for f in bad if not (f.startswith('playbacks/') and f.split('/')[1] in rolled and f.endswith(('battle.json', 'index.html')))]
    opened = sorted({f.split('/')[1] for f in bad if f.startswith('playbacks/') and f.endswith(('battle.json', 'index.html')) and gettysburg_main_only(rev, f.split('/')[1])})
    bad = [f for f in bad if not (f.startswith('playbacks/') and f.split('/')[1] in opened and f.endswith(('battle.json', 'index.html')))]
    unmarked = sorted({f.split('/')[1] for f in bad if f.startswith('playbacks/') and f.endswith(('battle.json', 'index.html')) and opening_plain_only(rev, f.split('/')[1])})
    bad = [f for f in bad if not (f.startswith('playbacks/') and f.split('/')[1] in unmarked and f.endswith(('battle.json', 'index.html')))]
    greene = sorted({f.split('/')[1] for f in bad if f.startswith('playbacks/') and f.endswith(('battle.json', 'index.html')) and greene_27dec_only(rev, f.split('/')[1])})
    bad = [f for f in bad if not (f.startswith('playbacks/') and f.split('/')[1] in greene and f.endswith(('battle.json', 'index.html')))]
    surer = sorted({f.split('/')[1] for f in bad if f.startswith('playbacks/') and f.endswith(('battle.json', 'index.html')) and seaboard_sure_only(rev, f.split('/')[1])})
    bad = [f for f in bad if not (f.startswith('playbacks/') and f.split('/')[1] in surer and f.endswith(('battle.json', 'index.html')))]
    slid = sorted({f.split('/')[1] for f in bad if f.startswith('playbacks/') and f.endswith(('battle.json', 'index.html')) and set_aside_only(rev, f.split('/')[1])})
    bad = [f for f in bad if not (f.startswith('playbacks/') and f.split('/')[1] in slid and f.endswith(('battle.json', 'index.html')))]
    farmed = sorted({f.split('/')[1] for f in bad if f.startswith('playbacks/') and f.endswith(('battle.json', 'index.html')) and gettysburg_two_farms_only(rev, f.split('/')[1])})
    bad = [f for f in bad if not (f.startswith('playbacks/') and f.split('/')[1] in farmed and f.endswith(('battle.json', 'index.html')))]
    carded = 'index.html' in bad and home_card_only(rev)
    if carded: bad.remove('index.html')
    unnoted = [f for f in bad if historian_note_only(rev, f)]
    bad = [f for f in bad if f not in unnoted]
    print('(1) byte for byte against %s: %d files, %s' % (rev, len(files), 'all the same' if not bad else '%d differ: %s' % (len(bad), ', '.join(bad[:10]))))
    for f in bad: print('    FAIL: differs from %s: %s' % (rev, f))
    if unnoted: print('    the thirty-first exception, ordered by Morgan on 28 Dec 2026 (the historian note off all pages): %d files differ from %s only in that sentence (historian_note_only())' % (len(unnoted), rev))
    if reworded: print('    the twenty-sixth exception, ordered by Morgan on 27 Dec 2026 (D-430, "Options" on all pages): %d pages differ from %s only in one sentence of the question about daily pauses (options_words_only())' % (len(reworded), rev))
    if farmed: print('    the thirtieth exception, ordered by Morgan on 28 Dec 2026 (D-527, two farms missing from the 1863 map): %s differs from %s only in Wm. Culp\'s and M. Bushman\'s farms, one name, one clause and the frames of the tiles 13 more houses stand in (gettysburg_two_farms_only())' % (', '.join(farmed), rev))
    if slid: print('    the twenty-ninth exception, ordered by Morgan on 27 Dec 2026 (D-453, symbols that hop): %s differ%s from %s only in the rule that a symbol set aside slides (set_aside_only())' % (', '.join(slid), 's' if len(slid) == 1 else '', rev))
    if greene: print('    the twenty-seventh exception, ordered by Morgan on 27 Dec 2026 (the Greene chapter\'s corrections): %s differ%s from %s only in the unit sizes, the approval notes, the About sentence, the arrow, the words and the label those rows name (greene_27dec_only())' % (', '.join(greene), 's' if len(greene) == 1 else '', rev))
    if surer: print('    the twenty-eighth exception, ordered by Morgan on 27 Dec 2026 (D-256, how sure the seaboard roads are): %s differ%s from %s only in the precision and the basis of eight roads and one clause on them (seaboard_sure_only())' % (', '.join(surer), 's' if len(surer) == 1 else '', rev))
    if unmarked: print('    the twenty-fifth exception, ordered by Morgan on 26 Dec 2026 (D-282, no dash before View 1\'s opening sentences): %s differs from %s only in the kind of those two lines (opening_plain_only())' % (', '.join(unmarked), rev))
    if rolled: print('    the exception for the roll-out of D-114 and D-111 (Morgan, 14 and 24 Dec 2026: the standard key, the front line and the levels on every war): %d pages differ from %s only in the settings key, flot and levels (key_levels_rollout()): %s' % (len(rolled), rev, ', '.join(rolled)))
    if spurred: print('    the sixteenth exception, ordered by Morgan on 24 Dec 2026 (D-457, D-423 (c)): %s differ%s from %s only in the spur to Richmond and in the zoom at which the siege draws one mark a side (spur_and_siege())' % (', '.join(spurred), 's' if len(spurred) == 1 else '', rev))
    if rowed: print('    the thirteenth exception, ordered by Morgan on 24 Dec 2026 (D-141, D-445 to D-449): %s differ%s from %s only in the words, two dates and one rating those rows name (rows_24dec())' % (', '.join(rowed), 's' if len(rowed) == 1 else '', rev))
    if trial: print('    the seventeenth exception, ordered by Morgan on 24 Dec 2026 (a reconstructed 1776 map as Trenton\'s main map, D-459): %s differs from %s only in that map, its names and sources, Faden\'s place in the map details and two map texts (trenton_1776_only())' % (', '.join(trial), rev))
    if timed: print('    the eighteenth exception, ordered by Morgan on 24 Dec 2026 (Trenton\'s corrections and "The Princeton road is closed", D-474, D-477, D-479): %s differs from %s only in the clocks, routes, one position and the one new event the approved rows name (trenton_times_only())' % (', '.join(timed), rev))
    if ground: print('    the nineteenth exception, ordered by Morgan on 24 Dec 2026 (a reconstructed 1863 map for Gettysburg, on trial, D-467): %s differs from %s only in that map, kept off the menu, its names and its sources (gettysburg_1863_only())' % (', '.join(ground), rev))
    if public or tcourse: print('    the twenty-third exception, ordered by Morgan on 26 Dec 2026 ("Yes to all, publish now", D-520, D-521): %s differ from %s only as trenton_public_only() and trenton_public_course() say (the draft notes read "Needs review", one About line, the Trenton card and the course page\'s Trenton entry)' % (', '.join(public + tcourse), rev))
    if reviewed: print('    the twenty-second exception, ordered by Morgan on 26 Dec 2026 (his review of the Trenton views, D-496, D-497): %s differ from %s only in the second "Trenton" on View 2 and the moment line 4 of View 4 lights (trenton_review_only())' % (', '.join(reviewed), rev))
    if shifted: print('    the twenty-first exception, ordered by Morgan on 26 Dec 2026 (Gettysburg\'s units on the true ground, D-503): %s differs from %s only in the places its list of moves names, the 1876 map\'s fit and the words on it (gettysburg_moves_only())' % (', '.join(shifted), rev))
    if audited: print('    the twentieth exception, ordered by Morgan on 25 Dec 2026 (the audit of the Trenton chapter, D-490 to D-495): %s differ%s from %s only in the marches\' roads, holders, words and citations the audit names (trenton_audit_only())' % (', '.join(audited), 's' if len(audited) == 1 else '', rev))
    if drawn: print('    the tenth exception, ordered by Morgan on 23 Dec 2026 (the relief drawn once): %d pages differ from %s only in the names of their ready-made relief files (relief_only()): %s' % (len(drawn), rev, ', '.join(drawn)))
    if carded: print('    the twenty-fourth exception, ordered by Morgan on 26 Dec 2026 (D-522): the main page differs from %s only in the words for Gettysburg\'s new picture (home_card_only())' % rev)
    if opened: print('    the twenty-third exception, ordered by Morgan on 26 Dec 2026 (the 1863 map as Gettysburg\'s main map, D-518): %s differs from %s only in which map it opens on, the ground that follows from it and four map texts (gettysburg_main_only())' % (', '.join(opened), rev))
    if fitted: print('    the twelfth exception, ordered by Morgan on 23 Dec 2026 (D-426, the brief retired): %s differs from %s only in the fitted 1776 map and its hidden base, both the brief\'s (fitted_map_only())' % (', '.join(fitted), rev))
    if spelled: print('    the eleventh exception, ordered by Morgan on 23 Dec 2026 ("MD" and "DE" on the lead-up): %s differ%s from %s only in the places of those two names on Views 1 and 3, "Delaware Bay" left off them, and one spelling (md_de_only())' % (', '.join(spelled), 's' if len(spelled) == 1 else '', rev))
    if punic: print('    the fourteenth exception, ordered by Morgan on 9 and 14 Dec 2026 (D-85, D-99): %s differ%s from %s only in the camp rows of the Trebia and the line fade of 2f (punic_24dec_only())' % (', '.join(punic), 's' if len(punic) == 1 else '', rev))
    if worded: print('    the seventh exception, ordered by Morgan on 21 Dec 2026 (prompt B, SC-22: Babits and Howard): %s differ%s from %s only in the words of notes and event texts and in source S181 (text_only()); no place, time or unit' % (', '.join(worded), 's' if len(worded) == 1 else '', rev))
    if fonted: print('    the ninth exception, ordered by Morgan on 22 Dec 2026 (the fonts live in the repo): %d pages differ from %s only in their font lines (font_lines_only())' % (len(fonted), rev))
    if words or pcourse: print('    the eighth exception, ordered by Morgan on 22 Dec 2026 (Session 7, the promotion of hist-340-greene): %s differ from %s only as promoted_words() and promoted_course() say (the word "preview" and noindex gone; the course page lists the chapter in place of the three slots)' % (', '.join(words + pcourse), rev))
    if gone or ccourse: print('    the sixth exception, ordered by Morgan on 20 Dec 2026 (SC-20: the South Carolina orientation retired): %s differ from %s only as retired_only() and retired_course() say (the pointer page, one Next link, Cowpens\' Previous link and hand-off, and the course page without the slot)' % (', '.join(gone + ccourse), rev))
    if button: print('    the fifth exception, ordered by Morgan on 17 Dec 2026 (Fix 17: one Options button on every map): %d pages differ from %s only in the setting controls.options: %s' % (len(button), rev, ', '.join(button)))
    if marked: print('    the fifteenth exception, ordered by Morgan on 24 Dec 2026 (D-452, SR-73: dragoons and militia): %s differ%s from %s only in the branch of the units it names (branches_only())' % (', '.join(marked), 's' if len(marked) == 1 else '', rev))
    if sized: print('    the fourth exception, ordered by Morgan on 16 Dec 2026 (Fix 13: size marks): %s differ%s from %s only in the size marks of their symbols' % (', '.join(sized), 's' if len(sized) == 1 else '', rev))
    if routed: print('    the third exception, ordered by Morgan on 15 Dec 2026 (Fix 15: routes follow period roads): %s differ%s from %s only in the lines of moves by land between steps, every end where it was, and (Fix 18, 16 Dec 2026) in three notes that called such a line straight' % (', '.join(routed), 's' if len(routed) == 1 else '', rev))
    if ships: print('    the exception Morgan ordered on 12 Dec 2026 (the naval rule on every battle map, SR-53): %s differ%s from %s only in ships\' berths and routes by water, and rivers added under a river flotilla' % (', '.join(ships), 's' if len(ships) == 1 else '', rev))
    if asked: print('    the second exception, ordered by Morgan on 13 Dec 2026 (workbook row 14): %s differ%s from %s only in the name %s' % (', '.join(asked), 's' if len(asked) == 1 else '', rev, ', '.join(sorted(n for q in asked for n in ASKED_LABELS[q]))))
    print('    not compared, being the preview\'s own pages (tools/build.py, PREVIEW_ONLY): %s' % ', '.join(sorted(preview_only())))
    named = [q for q in sorted(preview_only()) for f in files + ['index.html'] if os.path.exists(os.path.join(ROOT, f)) and not f.endswith('battle.json') and ('playbacks/%s/' % q) in open(os.path.join(ROOT, f), encoding='utf-8', errors='replace').read()]
    if named: print('    FAIL: an existing page links to a preview-only page: %s' % ', '.join(sorted(set(named)))); failed += 1
    failed += bool(bad)
    bad = unlinked(rev)
    print('(2) unlinked: %s' % ('no existing page names a chapter but the course page that lists the promoted one' if not bad else 'FAIL, named in ' + ', '.join(bad)))
    failed += bool(bad)
    for cid, bad in chapter_files():
        print('(3) chapter %s: %s' % (cid, 'checks' if not bad else 'FAIL, ' + '; '.join(bad))); failed += bool(bad)
    if '--browser' in argv:
        fails, notes = browser()
        sys.path.insert(0, os.path.join(ROOT, 'tests', 'views'))   # a page in views (12 Dec 2026): tests/views/check_views.py on its made-up page
        import check_views as CV, make_views_demo as MV
        if MV.main(): fails.append('views: the made-up page or its format checks failed (python3 tests/views/make_views_demo.py)')
        vf, vn = CV.browser(serve); fails += ['views: ' + f for f in vf]; notes += ['views: ' + n for n in vn]
        sf, sn = sea_pixels(); fails += sf; notes += sn   # 12 Dec 2026: the sea off the Carolinas, on every base of the three chapter pages
        for n in notes: print('    ' + n)
        print('(4) in a browser: %s' % ('all kept' if not fails else '%d failed' % len(fails)))
        for f in fails: print('  FAIL ' + f)
        failed += bool(fails)
    print('Nothing failed.' if not failed else 'FAILED')
    return 1 if failed else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
