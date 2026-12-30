"""The catalog of pages: which pages there are, and for each its war, campaign, chapter and status (29 Dec 2026).

It is made from the battle data and typed nowhere else: a page is a row of a war's Playbacks sheet, and its `status` column says what it is.
    final      a page readers are sent to
    draft      built and shown like a final page; marked so that it can be kept off www.war-mapper.com
    preview    belongs only to a chapter preview: search engines are asked to leave it alone, and nothing but the preview links to it
    retired    no longer built: a one-line pointer stands at its address, made from retired_on, retired_to and retired_to_name. Its data stays

tools/export_battles.py writes two files from it, and its --check fails if either is out of date:
    catalog.json          for programs: tools/build.py takes its three lists from it (BATTLES, PREVIEW_ONLY, RETIRED)
    docs/page-index.md    the same for a person to read, with a link to each page and to the CSV files that hold its words

Chapters come from two places: the Chapters sheet (Sources and notes), and the `chapters` of a course's course.json.
A campaign is a series of battles and military operations to achieve a strategic end (Morgan, 29 Dec 2026). A page's campaigns are those its
Playbacks cell `campaigns` names, the main one first: one, several or none (a battle that is part of none, such as Trenton). The column
`campaign_id` is something else: it says which rows of the data are the page's.
"""
import json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [p for p in (os.path.join(ROOT, 'tools'), os.path.join(ROOT, 'pipeline')) if p not in sys.path]
import data_io

SITE = 'https://mgm9000.github.io/WarMapper/'   # the draft site
LIVE_SITE = 'https://www.war-mapper.com/maps/'   # where a final page is once Publish has been pressed (hosting plan step 3)
CATALOG, INDEX = 'catalog.json', 'docs/page-index.md'
KINDS = {'tactical': 'battle', 'operational': 'operation', 'orientation': 'orientation'}   # the preset a page is based on, and the word for that kind of map
MONTHS = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']


def ids(v): return [x.strip() for x in str(v or '').replace(',', ';').split(';') if x.strip()]
def t(v): return str(v).strip() if v not in (None, '') else ''
def load_json(*p):
    with open(os.path.join(ROOT, *p), encoding='utf-8') as f: return json.load(f)


# ---- reading the catalog (tools/build.py)

def read():
    """The catalog as it stands in the repo."""
    p = os.path.join(ROOT, CATALOG)
    if not os.path.exists(p): raise SystemExit('%s is not there: run python3 tools/export_battles.py, which writes it' % CATALOG)
    return load_json(CATALOG)


def lists(doc):
    """(BATTLES, PREVIEW_ONLY, RETIRED) as tools/build.py uses them: the pages it builds, those of them that belong only to a preview, and the
    retired ones with the day, the words and the address of the pointer."""
    def day(s): y, m, d = s.split('-'); return '%d %s %s' % (int(d), MONTHS[int(m) - 1], y)
    P = doc['pages']
    return ([p['id'] for p in P if p['status'] != 'retired'], {p['id'] for p in P if p['status'] == 'preview'},
            {p['id']: {'on': day(p['retired']['on']), 'to': p['retired']['to'], 'to_name': p['retired']['to_name'], 'was': p['title']} for p in P if p['status'] == 'retired'})


# ---- making it from the data

def problems(W):
    """What is wrong with the pages' rows, as text; the export stops on any. Every row's status is one the schema allows, a retired row says when
    and to where, and a pointer leads to a page that is there."""
    rows = {r['playback_id']: r for r in W['Playbacks']}; out = []
    for pb, r in rows.items():
        out += ['Playbacks, %s: %s' % (pb, m) for m in data_io.page_rules(r)]
        camps = {c['campaign_id'] for c in W['Campaigns']}
        out += ['Playbacks, %s: campaigns names %s, which is not on Campaigns' % (pb, k) for k in ids(r.get('campaigns')) if k not in camps]
        m = re.match(r'\.\./([\w-]+)/', t(r.get('retired_to')))
        if t(r.get('status')) == 'retired' and m and (m.group(1) not in rows or t(rows[m.group(1)].get('status')) == 'retired'):
            out.append('Playbacks, %s: retired_to leads to %s, which is not a page that is built' % (pb, m.group(1)))
    return out


def chapters_and_courses(W, pages):
    """The chapters and the courses, each with its pages in reading order. `pages`: the ids on the Playbacks sheets."""
    chapters = []; courses = []; sheet = {r['chapter_id']: r for r in W.get('Chapters', [])}
    def add(cid, title, course, order, path): chapters.append({'id': cid, 'title': title, 'course': course, 'path': path, 'pages': order})
    for cid, r in sheet.items(): add(cid, r['title'], t(r.get('course_id')) or None, [p for p in ids(r['order']) if p in pages], 'chapters/%s/' % cid)
    for name in sorted(os.listdir(os.path.join(ROOT, 'courses'))):
        if not os.path.exists(os.path.join(ROOT, 'courses', name, 'course.json')): continue
        c = load_json('courses', name, 'course.json'); order = []; mine = []
        for s in c['sections']:
            slot = {x['id']: x.get('playback') for x in s.get('playbacks', [])}; inside = set()
            for f in s.get('chapter_files', []): mine.append(f['id']); order += next(x['pages'] for x in chapters if x['id'] == f['id'])
            for ch in s.get('chapters', []):
                got = [slot[k] for k in ch['order'] if slot.get(k)]; inside |= set(ch['order']); mine.append(ch['id']); order += got
                add(ch['id'], ch['title'], c['id'], got, 'courses/%s/#chapter-%s' % (name, ch['id']))
            order += [p for k, p in slot.items() if p and k not in inside]
        courses.append({'id': c['id'], 'title': c['page']['title'], 'path': 'courses/%s/' % name, 'chapters': mine, 'pages': order})
    for what, xs in (('chapter', chapters), ('course', courses)):
        for x in xs:
            gone = [p for p in x['pages'] if p not in pages]
            assert not gone, '%s %s lists %s, not a row on Playbacks' % (what, x['id'], ', '.join(gone))
    return chapters, courses


def make(W):
    """The catalog, from the data as tools/export_battles.py load() gives it."""
    import battlefile as bf
    bad = problems(W); assert not bad, '\n  '.join(['the pages:'] + bad)
    wars = {r['war_id']: r for r in W['Wars']}; camps = {r['campaign_id']: r for r in W['Campaigns']}
    rows = {r['playback_id']: r for r in W['Playbacks']}
    based = {r['playback_id']: json.loads(r['value']) for r in W['Playback settings'] if r['setting'] == 'based_on'}
    chapters, courses = chapters_and_courses(W, rows); where = {}
    for ch in chapters:
        for n, p in enumerate(ch['pages'], 1):
            assert p not in where, '%s is in two chapters (%s and %s): the catalog gives a page one' % (p, where[p]['id'], ch['id'])
            where[p] = {'id': ch['id'], 'title': ch['title'], 'course': ch['course'], 'position': n, 'of': len(ch['pages'])}
    def dates(r):
        """The page's first and last day. On the phase clock the hours are made up, so the phases' own dates are taken where they have any."""
        ph = [q for q in W.get('Phases', []) if q['battle_id'] in ids(r.get('record_battles')) and t(q.get('start'))] if t(r.get('date_precision')) else []
        a = min([t(q['start']) for q in ph] or [t(r['time_start'])]); b = max([t(q.get('end')) or t(q['start']) for q in ph] or [t(r['time_end'])])
        return {'first': bf.unshift(a[:10]), 'last': bf.unshift(b[:10]), 'precision': t(r.get('date_precision')) or 'day'}
    out = []
    for pb, r in rows.items():
        c = camps[r['campaign_id']]; w = wars[c['war_id']]
        x = {'id': pb, 'title': r['title'], 'war': {'id': w['war_id'], 'name': w['name']},
             'campaigns': [{'id': k, 'name': camps[k]['name']} for k in ids(r.get('campaigns'))], 'chapter': where.get(pb),
             'kind': next((KINDS[k] for k in based.get(pb, []) if k in KINDS), None), 'dates': dates(r), 'status': t(r['status']), 'path': 'playbacks/%s/' % pb}
        if x['status'] == 'retired': x['retired'] = {'on': t(r['retired_on']), 'to': t(r['retired_to']), 'to_name': t(r['retired_to_name'])}
        out.append(x)
    # the website's tools (WarMapperWebPage, tools/check_links.py and sync_catalog.py) read pages, chapters and courses, and take this format name only
    return {'format': 'warmapper-catalog/1',
            'about': 'Generated by tools/export_battles.py from the battle data; do not edit. What each part means: tools/page_catalog.py. A year BCE is written as the data writes it: -0215 is 216 BCE.',
            'pages': out, 'chapters': chapters, 'courses': courses}


# ---- the same, for a person

def index(doc, W):
    """docs/page-index.md."""
    q = lambda s: s.replace(' ', '%20'); cell = lambda s: str(s).replace('|', '\\|')
    csv = lambda book, sheet: '[%s](../data/WarMapper%%20battle%%20data/csv/%s/%s.csv)' % (sheet, q(book), q(sheet))
    book = {r[head.index('war_id')]: b for b in data_io.books() for s, head, rows in data_io.read(b) if s == 'Wars' for r in rows}
    rows = {r['playback_id']: r for r in W['Playbacks']}; title = {p['id']: p['title'] for p in doc['pages']}; ch_of = {c['id']: c for c in doc['chapters']}
    def has(sheet, pb, *cols): return any(pb == r.get(c) for r in W.get(sheet, []) for c in cols)
    def words(p):
        """The CSV files that hold the page's words, by what to look for in them."""
        pb = p['id']; b = book[p['war']['id']]; r = rows[pb]; battles = ids(r.get('record_battles')); L = []
        mine = ['Playbacks'] + [s for s, cols in (('Summaries', ['playback_id']), ('View lines', ['playback_id']), ('Labels', ['playback_id']), ('Clashes', ['playback_id']),
                                                  ('Next links', ['from_playback', 'to_playback'])) if has(s, pb, *cols)]
        L.append('`%s`: %s' % (pb, ', '.join(csv(b, s) for s in mine)))
        mine = [s for s in ('Events', 'Positions') if has(s, r['campaign_id'], 'campaign_id')]
        if mine: L.append('`%s`: %s' % (r['campaign_id'], ', '.join(csv(b, s) for s in mine)))
        mine = [k for k in battles if has('Phases', k, 'battle_id')]
        if mine: L.append('%s: %s' % (', '.join('`%s`' % k for k in mine), csv(b, 'Phases')))
        mine = [s for s in ('Chapter gates', 'Chapter view lines', 'Chapter boxes') if has(s, pb, 'playback_id')]
        if mine: L.append('in its chapter, `%s`: %s' % (pb, ', '.join(csv(data_io.SHARED, s) for s in mine)))
        return '<br>'.join(L)
    def chapter(p):
        c = p['chapter']
        return '[%s](%s%s), %d of %d' % (cell(c['title']), SITE, ch_of[c['id']]['path'], c['position'], c['of']) if c else 'none'
    def status(p):
        if p['status'] != 'retired': return p['status']
        r = p['retired']; m = re.match(r'\.\./([\w-]+)/', r['to']); return 'retired %s; its address points to %s' % (r['on'], '`%s`' % m.group(1) if m else r['to'])
    n = {}
    for p in doc['pages']: n[p['status']] = n.get(p['status'], 0) + 1
    out = ['# Every page, and where its words are', '',
           '**Do not edit anything under `playbacks/`: those files are generated, and the next build writes over them.** The same goes for `catalog.json`, `chapters/`, each course\'s `index.html` and this list itself.', '',
           'This list is made from the battle data by `tools/export_battles.py`. %d pages: %s. The draft links open the pages on the draft site, mgm9000.github.io/WarMapper. The live links open them on www.war-mapper.com, where a change shows only after Publish.' % (len(doc['pages']), ', '.join('%d %s' % (n[s], s) for s in data_io.statuses() if s in n)), '',
           '## To change a few words', '',
           '1. Find the page below and open the CSV file that holds the words. The name in front of the files (`mylae`, say) is what to search for in them: it is on every row that belongs to the page. A name in capitals belongs to a campaign or a battle, and other pages may share its rows.',
           '2. On GitHub, press the pencil and change the words only. Leave every comma and quotation mark between the cells as it is. If your new words have a comma in them, the whole cell must stand between double quotation marks.',
           '3. Do not open the file in Excel and save it: Excel damages the dates.',
           '4. **The page does not change by itself.** Ask a Claude session to run the export and the build. Until then the checks on GitHub are red, because the page no longer matches its data.', '',
           'The words on the units\' symbols are in each war\'s `Units.csv`. The list of the Punic chapters is in [courses/punic-wars/course.json](../courses/punic-wars/course.json); the other chapters are on the ' + csv(data_io.SHARED, 'Chapters') + ' sheet.', '',
           '## What a status means', '',
           '| Status | Meaning |', '|---|---|',
           '| final | A page readers are sent to. |',
           '| draft | Built and shown like a final page. Marked so that it can be kept off www.war-mapper.com. |',
           '| preview | Belongs only to a chapter preview. Search engines are asked to leave it alone. |',
           '| retired | No longer built. Its address holds one line that points to the page that replaced it. |', '',
           'The status is the `status` column of each war\'s `Playbacks` sheet.', '']
    for w in dict.fromkeys(p['war']['id'] for p in doc['pages']):
        P = [p for p in doc['pages'] if p['war']['id'] == w]; order = {c['id']: i for i, c in enumerate(doc['chapters'])}
        P.sort(key=lambda p: (p['status'] == 'retired', order.get((p['chapter'] or {}).get('id'), len(order)), (p['chapter'] or {}).get('position', 0)))   # the chapters in turn, then the pages in none, then the retired
        out += ['## ' + P[0]['war']['name'], '', '| Page | Campaign | Chapter | Status | Draft link | Live link | Where its words are |', '|---|---|---|---|---|---|---|']
        live = lambda p: '[open](%s%s)' % (LIVE_SITE, p['path']) if p['status'] == 'final' else 'not published'
        out += ['| %s | %s | %s | %s | [%s](%s%s) | %s | %s |' % (cell(p['title']), cell('<br>'.join(c['name'] for c in p['campaigns']) or 'none'), chapter(p), status(p), p['id'], SITE, p['path'], live(p), words(p)) for p in P] + ['']
    return '\n'.join(out)


# ---- writing and checking

def texts(W):
    """{file: its text} for the two files."""
    doc = make(W)
    return {CATALOG: json.dumps(doc, ensure_ascii=False, indent=1) + '\n', INDEX: index(doc, W)}


def stands(f):
    p = os.path.join(ROOT, f)
    if not os.path.exists(p): return None
    with open(p, encoding='utf-8', newline='') as x: return x.read()


def write(W, out=print):
    """Write the two files where they would change. The number of failures: a chapter or a course the catalog cannot take in."""
    try: T = texts(W)
    except AssertionError as x: out('catalog: not written: %s' % x); return 1
    for f, text in T.items():
        if stands(f) != text:
            os.makedirs(os.path.dirname(os.path.join(ROOT, f)), exist_ok=True)
            with open(os.path.join(ROOT, f), 'w', encoding='utf-8', newline='') as x: x.write(text)
        out('%s: written' % f)
    return 0


def check(W, out=print):
    """The number of failures: the pages' rows, then each file against what the data gives."""
    bad = problems(W); T = {}
    if not bad:
        try: T = texts(W)
        except AssertionError as x: bad = [str(x)]
    if not bad: bad = ['%s is out of date (run python3 tools/export_battles.py)' % f if stands(f) is not None else '%s is not there (run python3 tools/export_battles.py)' % f
                       for f, text in T.items() if stands(f) != text]
    out('catalog: %d pages, %s' % (len(W['Playbacks']), 'as the data has them' if not bad else '%d problem(s)' % len(bad)))
    for b in bad: out('  FAIL ' + b)
    return len(bad)
