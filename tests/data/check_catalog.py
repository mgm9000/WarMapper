"""The catalog of pages does its work (29 Dec 2026; tools/page_catalog.py). No browser. On a throwaway copy of the repository, never the repository itself:

  1. the copy as it is exports to the same catalog.json and docs/page-index.md, and tools/build.py builds the pages they name;
  2. a page with no status, one with a status nobody knows, and a retired one with no address each stop the export, which names the page and writes nothing; --check fails too;
  3. a status changed without an export fails --check; after the export it passes, and `draft` has changed no page;
  4. `preview` asks search engines to leave the page alone; `retired` leaves a pointer at the page's address;
  5. one new row on Playbacks, then the export and the build, is enough: the page is built, in the catalog and in the list.

  python3 tests/data/check_catalog.py
"""
import json, os, shutil, subprocess, sys, tempfile
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import data_io
import draft_mark
FILES = ('catalog.json', 'docs/page-index.md'); PAGE, WAR = 'zama', 'Punic Wars'


def main():
    bad = []
    def ok(what, cond, more=''):
        print('  %s %s%s' % ('ok  ' if cond else 'FAIL', what, ': ' + more[-400:] if more and not cond else ''))
        if not cond: bad.append(what)
    with tempfile.TemporaryDirectory() as td:
        for d in ('tools', 'pipeline', 'data', 'playbacks', 'chapters', 'courses', 'for-students', 'wars-and-campaigns', 'app', 'docs', 'assets'):
            shutil.copytree(os.path.join(ROOT, d), os.path.join(td, d), ignore=shutil.ignore_patterns('__pycache__', 'legacy'))
        shutil.copy(os.path.join(ROOT, 'catalog.json'), td)
        data_io.use(os.path.join(td, 'data', 'WarMapper battle data'))
        def run(tool, *a):
            r = subprocess.run([sys.executable, os.path.join(td, 'tools', tool + '.py')] + list(a), cwd=td, capture_output=True, text=True); return r.returncode, r.stdout + r.stderr
        def read(f):
            with open(os.path.join(td, f), encoding='utf-8', newline='') as x: return x.read()
        def everything():   # what the export and the build write
            return {os.path.relpath(os.path.join(d, f), td): open(os.path.join(d, f), 'rb').read() for top in ('playbacks', 'chapters', 'courses', 'for-students', 'wars-and-campaigns') for d, _, fs in os.walk(os.path.join(td, top)) for f in fs if f.endswith(('.json', '.html', '.csv'))}
        def row(**cells): data_io.table(WAR, 'Playbacks').set(PAGE, **cells); data_io.save()
        def entry(p): return next((x for x in json.loads(read('catalog.json'))['pages'] if x['id'] == p), None)
        noindex = '<meta name="robots" content="noindex">'

        was = {f: read(f) for f in FILES}; pages = everything()
        rc, out = run('export_battles'); rc2, out2 = run('build')
        ok('the copy as it is: exported and built, and nothing changed', not rc and not rc2 and {f: read(f) for f in FILES} == was and everything() == pages, out + out2)

        for what, cells, says in (('no status', {'status': ''}, 'its status is empty'), ('a status nobody knows', {'status': 'finnal'}, "its status is 'finnal'"), ('retired, with no address', {'status': 'retired', 'retired_on': '2026-12-29'}, 'retired_to is empty')):
            row(**cells); a, out = run('export_battles'); b, out2 = run('export_battles', '--check')
            ok('%s: the export stops and names the page' % what, a and 'Playbacks, %s: ' % PAGE in out and says in out, out)
            ok('%s: nothing was written, and --check fails' % what, b and PAGE in out2 and {f: read(f) for f in FILES} == was and everything() == pages, out2)
            row(status='final', retired_on='')

        row(status='draft'); rc, out = run('export_battles', '--check')
        ok('a status changed and not exported: --check fails and names the catalog', rc and 'FAIL catalog.json is out of date' in out, out)
        rc, out = run('export_battles'); run('build'); rc2, out2 = run('export_battles', '--check')
        ok('exported: --check passes', not rc and not rc2 and entry(PAGE)['status'] == 'draft', out2)
        unmarked = lambda P: {k: draft_mark.strip(v.decode('utf-8')) for k, v in P.items()}   # the Draft ribbon links home from a page that is not final
        ok('draft changed no page but its Draft ribbon', unmarked(everything()) == unmarked(pages) and 'data-live="%smaps/' % draft_mark.LIVE not in read('playbacks/%s/index.html' % PAGE))

        html = 'playbacks/%s/index.html' % PAGE
        row(status='preview'); run('export_battles', PAGE); run('build')
        ok('preview: search engines are asked to leave the page alone, and no other page changed', draft_mark.strip(read(html)) == draft_mark.strip(pages[html].decode('utf-8')).replace('<meta charset="utf-8">', '<meta charset="utf-8">' + noindex, 1)
           and {k: v for k, v in everything().items() if k != html} == {k: v for k, v in pages.items() if k != html})
        row(status='final'); T = data_io.table(WAR, 'Playbacks')
        T.add(dict(T.get(PAGE), playback_id='test-page', battle_file_id='test-page', title='A page of the test')); data_io.save()
        a, out = run('export_battles'); b, out2 = run('build'); c, out3 = run('export_battles', '--check')
        ok('a new row, the export and the build: the page is built', not a and not b and not c and '<title>A page of the test</title>' in read('playbacks/test-page/index.html'), out + out2 + out3)
        ok('and it is in the catalog and in the list', entry('test-page') and entry('test-page')['status'] == 'final' and '| A page of the test |' in read(FILES[1]))
        ok('and no other page changed', {k: v for k, v in everything().items() if not k.startswith('playbacks/test-page/')} == pages)

        data_io.table(WAR, 'Playbacks').set('test-page', status='retired', retired_on='2026-12-29', retired_to='../zama/', retired_to_name='the Battle of Zama'); data_io.save()
        run('export_battles', 'test-page'); run('build'); t = read('playbacks/test-page/index.html')
        ok('retired: a pointer stands at the address', len(t) < 1000 and noindex in t and 'was retired on 29 Dec 2026. See <a href="../zama/">the Battle of Zama</a>' in t, t)
    data_io.use(os.path.join(ROOT, 'data', 'WarMapper battle data'))
    print('the catalog of pages: %s' % ('all kept' if not bad else '%d failure(s): %s' % (len(bad), '; '.join(bad))))
    return 1 if bad else 0


if __name__ == '__main__': sys.exit(main())
