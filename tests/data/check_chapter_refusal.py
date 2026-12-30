"""A chapter with a problem is not written (22 Dec 2026, code review section 4 item 3). No browser. On a throwaway copy of the data, one gate
of the Greene chapter loses its verdict's source; export_battles.py and export_battles.py --check must both fail, and
chapters/greene-southern-campaign.json must stay byte for byte as it was. The repository itself is not touched.

  python3 tests/data/check_chapter_refusal.py
"""
import csv, glob, io, json, os, shutil, subprocess, sys, tempfile
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CID = 'greene-southern-campaign'


def main():
    bad = []
    with tempfile.TemporaryDirectory() as td:
        for d in ('tools', 'pipeline', 'data', 'playbacks', 'chapters', 'courses', 'for-students', 'wars-and-campaigns', 'app'):
            shutil.copytree(os.path.join(ROOT, d), os.path.join(td, d), ignore=shutil.ignore_patterns('__pycache__'))
        chapter = os.path.join(td, 'chapters', CID + '.json')
        def read(): return open(chapter, 'rb').read()
        def export(*a):
            r = subprocess.run([sys.executable, os.path.join(td, 'tools', 'export_battles.py')] + list(a), cwd=td, capture_output=True, text=True)
            return r.returncode, r.stdout + r.stderr
        was = read()
        rc, out = export()   # the copy as it is exports cleanly, so a failure below is the broken gate's
        if rc or read() != was: bad.append('the untouched copy: exit %d, chapter %s: %s' % (rc, 'unchanged' if read() == was else 'changed', out[-300:]))
        gate = next(g['id'] for e in json.loads(was)['playbacks'] for g in e.get('gates', []) if g.get('verdict'))
        hit = 0
        for f in glob.glob(os.path.join(td, 'data', '*', 'csv', '*', 'Chapter gates.csv')):
            rows = list(csv.reader(io.StringIO(open(f, encoding='utf-8-sig', newline='').read())))
            H = rows[0]
            for r in rows[1:]:
                if r[H.index('chapter_id')] == CID and r[H.index('gate_id')] == gate: r[H.index('verdict_source_ids')] = ''; hit += 1
            with open(f, 'w', encoding='utf-8', newline='') as o: csv.writer(o, lineterminator='\n').writerows(rows)
        if hit != 1: bad.append('gate %s: %d rows emptied (1 wanted)' % (gate, hit))
        for a in ((), ('--check',)):
            rc, out = export(*a); name = ' '.join(('export_battles.py',) + a)
            if not rc: bad.append('%s: exit 0 with gate %s without a source' % (name, gate))
            if 'gate %s: the verdict has no source' % gate not in out: bad.append('%s: does not name gate %s: %s' % (name, gate, out[-300:]))
            if read() != was: bad.append('%s: chapters/%s.json was changed' % (name, CID))
    for b in bad: print('  FAIL ' + b)
    print('a broken chapter is not written: %s' % ('kept (gate %s)' % gate if not bad else '%d failure(s)' % len(bad)))
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
