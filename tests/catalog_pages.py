"""Which pages a chapter, a course or a war has, read from catalog.json (29 Dec 2026). The test code and tools/screenshots.py ask here, and type no
such list: tests/data/check_page_lists.py fails if one is typed again. catalog.json is made from the battle data (tools/page_catalog.py).
"""
import functools, json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


@functools.lru_cache(maxsize=None)
def catalog():
    with open(os.path.join(ROOT, 'catalog.json'), encoding='utf-8') as f: return json.load(f)


def _of(kind, x):
    got = next((c for c in catalog()[kind] if c['id'] == x), None)
    if got is None: raise KeyError('catalog.json has no %s %r' % (kind[:-1], x))
    return list(got['pages'])


def chapter(cid): return _of('chapters', cid)   # its pages, in reading order


def chapter_files():
    """{chapter id: its pages} for the chapters that are files under chapters/ (the Punic chapters are parts of a course page)"""
    return {c['id']: list(c['pages']) for c in catalog()['chapters'] if c['path'].startswith('chapters/')}


def war(war_id):
    """every page of a war, the retired ones too"""
    return [p['id'] for p in catalog()['pages'] if p['war']['id'] == war_id]


def punic():
    """the Punic Wars pages that are built: in the course's reading order, then any the course does not list"""
    mine = [p['id'] for p in catalog()['pages'] if p['war']['id'] == 'PUN' and p['status'] != 'retired']; course = _of('courses', 'punic-wars')
    return [p for p in course if p in mine] + [p for p in mine if p not in course]


def is_punic(p): return p in war('PUN')


def built():
    """every page that is built, as the catalog's own entry"""
    return [p for p in catalog()['pages'] if p['status'] != 'retired']
