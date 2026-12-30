"""The "Draft" mark on the draft site (mgm9000.github.io/WarMapper), hosting plan step 3 (29 Dec 2026).

Every page a reader can open on GitHub Pages carries two things, each between <!--wm-draft--> and <!--/wm-draft-->:
  - in its <head>, a tag asking search engines to leave the page alone;
  - a "Draft" ribbon that links to the same page on www.war-mapper.com (the home page when the page is not published there).
The website's publish step (WarMapperWebPage, tools/build_public.py) cuts both blocks out, so the public copy has neither.
tools/build.py writes them; tests/preview/check_preview.py allows exactly this difference from main and nothing else.
On a map page the ribbon stands in the right-hand margin of the title bar, so it cannot cover the map, a box, a unit or a control.
"""
import json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIVE = 'https://www.war-mapper.com/'
OPEN, CLOSE = '<!--wm-draft-->', '<!--/wm-draft-->'
ROBOTS = OPEN + '<meta name="robots" content="noindex">' + CLOSE
TIP = 'This is the draft copy. Open it on www.war-mapper.com'
FOLLOW = ' onclick="this.href=this.getAttribute(\'data-live\')+location.search+location.hash"'   # the same view of the same page
_BLOCK = re.compile(re.escape(OPEN) + r'.*?' + re.escape(CLOSE), re.S)


def _link(live, style, words):
    return '<a data-live="%s" href="%s"%s title="%s" aria-label="%s" style="%s">%s</a>' % (live, live, FOLLOW, TIP, TIP, style, words)


def _tab(live):
    """For a map page: written just inside <header class="bar gut">."""
    return (OPEN + '<style>.app>header.bar{position:relative}</style>'
            + _link(live, 'position:absolute;top:0;bottom:0;right:0;width:14px;display:flex;align-items:center;justify-content:center;'
                          'writing-mode:vertical-rl;font:700 8px/14px system-ui,sans-serif;letter-spacing:.02em;background:#8A5A0A;color:#fff;text-decoration:none;overflow:hidden', 'DRAFT')
            + CLOSE)


def _banner(live):
    """For a page that is read and scrolled: written just after <body>, so it takes its own line and covers nothing."""
    return (OPEN + _link(live, 'display:block;padding:4px 10px;text-align:center;font:600 13px/1.4 system-ui,sans-serif;background:#8A5A0A;color:#fff;text-decoration:none',
                         'Draft copy. Open this page on war-mapper.com &rarr;') + CLOSE)


def strip(text):
    """The page without its Draft blocks."""
    return _BLOCK.sub('', text)


COURSE_FOLDERS = ('for-students', 'wars-and-campaigns')   # where the course pages stand (30 Dec 2026)


def address(file):
    """Where a page of this repo (`file`, from the repo root) is published under www.war-mapper.com/. '' (the home page) if it is not."""
    parts = file.split('/')
    if parts[0] == 'playbacks' and len(parts) == 3:
        with open(os.path.join(ROOT, 'catalog.json'), encoding='utf-8') as f:
            final = {p['id'] for p in json.load(f)['pages'] if p['status'] == 'final'}
        return 'maps/playbacks/%s/' % parts[1] if parts[1] in final else ''
    if parts[0] in ('chapters', 'courses') + COURSE_FOLDERS and len(parts) == 3:
        return 'maps/%s/%s/%s' % (parts[0], parts[1], '' if parts[2] == 'index.html' else parts[2])
    return ''


def add(text, path=''):
    """`text` with the two blocks. `path` is the page's address under www.war-mapper.com/ ('' = the home page)."""
    out = strip(text)
    live = LIVE + path
    charset = re.search(r'<meta charset="utf-8">', out, re.I)
    assert charset, 'no charset tag to put the noindex tag after'
    out = out[:charset.end()] + ROBOTS + out[charset.end():]
    bar = re.search(r'<header class="bar gut">', out)
    if bar:
        return out[:bar.end()] + _tab(live) + out[bar.end():]
    body = re.search(r'<body[^>]*>', out)
    assert body, 'no body tag'
    return out[:body.end()] + _banner(live) + out[body.end():]
