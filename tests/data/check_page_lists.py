"""No check and no tool types a chapter's or a war's page list (29 Dec 2026): they ask catalog.json (tests/catalog_pages.py). No browser.

It reads every .py file under tests/ and tools/ and fails on:
  1. a list, tuple or set, or a string of names with spaces or commas between them, that holds every page of a chapter, or every page of a war (two pages or more);
  2. a test of how a page's name begins that stands for a war's pages: .startswith(('pw', ...)).
And one question the other way round (31 Dec 2026, D-588; Morgan: "Add them: short page lists"): the three Punic Wars chapters hold the maps that
tests/data/punic_chapter_pages.csv lists, in that order. A map that fell out of a chapter in the data would leave catalog.json too, and nothing else
would notice. That list is data, typed on purpose, in that one place; change it when a chapter is meant to change.

Tables of facts, one line a page (a dict: a time measured, a gate expected, which check program a page has), are not page lists and are not asked about.

  python3 tests/data/check_page_lists.py
tests/data/check_full_tier.py asks the same on every run, so it is no piece of its own.
"""
import ast, csv, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); sys.path.append(os.path.join(ROOT, 'tests'))
import catalog_pages as CAT

LOOK = ('tests', 'tools')
# Files that keep a typed list on purpose, each with its reason.
ALLOWED = {
    'tests/preview/check_preview.py': 'its dated exceptions name the pages a past change touched: a record, which must not grow when a page is added',
    'tests/retired': 'retired checks: no run starts them',
}


def lists():
    """{what it is: its pages} for every chapter and war of two pages or more, with and without the retired pages of a war"""
    doc = CAT.catalog(); out = {}
    for c in doc['chapters']: out['chapter %s' % c['id']] = set(c['pages'])
    built = {p['id'] for p in CAT.built()}
    for w in dict.fromkeys(p['war']['id'] for p in doc['pages']):
        out['war %s' % w] = set(CAT.war(w)); out['war %s, the pages built' % w] = set(CAT.war(w)) & built
    return {k: v for k, v in out.items() if len(v) > 1}


def found(source):
    """[(line, what was typed)] in the text of one program"""
    L = lists(); pages = {p['id'] for p in CAT.catalog()['pages']}; out = []
    for n in ast.walk(ast.parse(source)):
        got = None
        if isinstance(n, (ast.List, ast.Tuple, ast.Set)): got = {x.value for x in n.elts if isinstance(x, ast.Constant) and isinstance(x.value, str)}
        elif isinstance(n, ast.Constant) and isinstance(n.value, str):
            words = set(re.split(r'[\s,;]+', n.value.strip()))
            if words <= pages: got = words   # a string of names and nothing else: a message that speaks of two pages is no list
        if got:
            whole = sorted(k for k, v in L.items() if v <= got)
            if whole: out.append((n.lineno, 'the page list of %s' % whole[0]))
        if isinstance(n, ast.Call) and getattr(n.func, 'attr', '') == 'startswith' and n.args and isinstance(n.args[0], (ast.Tuple, ast.List)):
            begins = [x.value for x in n.args[0].elts if isinstance(x, ast.Constant) and isinstance(x.value, str)]
            hit = {p for p in pages if p.startswith(tuple(begins))} if begins else set()
            wars = [w for w, v in L.items() if w.startswith('war ') and hit and hit <= v]
            if len(begins) > 1 and len(hit) >= 5 and wars: out.append((n.lineno, 'pages of %s told by how their names begin' % wars[0]))
    return out


KEPT = 'tests/data/punic_chapter_pages.csv'   # chapter, place, page


def kept():
    """{chapter: its pages in order}, as the list has them"""
    with open(os.path.join(ROOT, KEPT), encoding='utf-8', newline='') as f: rows = list(csv.DictReader(f))
    out = {}
    for r in sorted(rows, key=lambda r: (r['chapter'], int(r['place']))): out.setdefault(r['chapter'], []).append(r['page'])
    return out


def differs(chapter, listed, got):
    """what differs between the list and catalog.json for one chapter, one line each"""
    say = ': if this was meant, change the list too (%s)' % KEPT
    out = ['%s: %s is on the list and not in the chapter in catalog.json%s' % (chapter, p, say) for p in listed if p not in got]
    out += ['%s: %s is in the chapter in catalog.json and not on the list%s' % (chapter, p, say) for p in got if p not in listed]
    if not out and listed != got:
        i = next((i for i, (a, b) in enumerate(zip(listed, got)) if a != b), min(len(listed), len(got)))
        out = ['%s: place %d is %s in catalog.json and %s on the list%s' % (chapter, i + 1, (got + ['nothing'])[i], (listed + ['nothing'])[i], say)]
    return out


def chapter_failures():
    have = {c['id']: list(c['pages']) for c in CAT.catalog()['chapters']}; want = kept(); bad = []
    # it sees what it is for
    one = want['punic-1']
    for what, got, hit in (('a map dropped', one[1:], True), ('two maps swapped', [one[1], one[0]] + one[2:], True), ('a map twice', one + one[-1:], True), ('the list as it is', list(one), False)):
        if bool(differs('punic-1', one, got)) != hit: bad.append('the check itself, %s: %s' % (what, 'not seen' if hit else 'taken for a change'))
    for c in sorted(set(want) | {x for x in have if x.startswith('punic-')}): bad += differs(c, want.get(c, []), have.get(c, []))
    return bad


def failures():
    """what is wrong, one line each; tests/data/check_full_tier.py asks this on every run"""
    bad = chapter_failures()
    # it sees what it is for
    punic_1 = CAT.chapter('punic-1'); greene = CAT.chapter('greene-southern-campaign')
    for what, text, hit in (('a chapter typed as a list', 'X = %r' % greene, True), ('a chapter typed in another order', 'X = %r' % (tuple(reversed(punic_1)),), True),
                            ('a chapter typed as one string', 'X = %r.split()' % ' '.join(greene), True), ('the Punic pages told by their names', "p.startswith(('pw1-', 'pw2-', 'pw3-'))", True),
                            ('one page fewer than a chapter', 'X = %r' % greene[1:], False), ('a table of facts, one line a page', 'X = %r' % ({p: 1 for p in greene},), False),
                            ('asking the catalog', "X = catalog_pages.chapter('punic-1')", False)):
        if bool(found(text)) != hit: bad.append('the check itself, %s: %s' % (what, 'not seen' if hit else 'taken for a typed list'))
    for top in LOOK:
        for d, _, fs in os.walk(os.path.join(ROOT, top)):
            for f in sorted(fs):
                rel = os.path.relpath(os.path.join(d, f), ROOT).replace(os.sep, '/')
                if not f.endswith('.py') or any(rel == a or rel.startswith(a + '/') for a in ALLOWED): continue
                with open(os.path.join(d, f), encoding='utf-8') as x: text = x.read()
                bad += ['%s line %d types %s: ask tests/catalog_pages.py' % (rel, n, what) for n, what in found(text)]
    return bad


def main():
    bad = failures()
    for b in bad: print('  FAIL ' + b)
    print('page lists: %s' % ('none is typed, and the Punic chapters are as listed' if not bad else '%d failure(s)' % len(bad)))
    return 1 if bad else 0


if __name__ == '__main__': sys.exit(main())
