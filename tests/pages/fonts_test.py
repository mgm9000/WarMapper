import sys, os, subprocess, tempfile; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C, standard as S
def copy(rev):
    d = tempfile.mkdtemp(); subprocess.run('git archive %s app chapters playbacks courses index.html | tar -x -C %s' % (rev, d), shell=True, cwd=C.ROOT, check=True); return d
old, new = copy('8511c3d'), copy('f171846'); br = C.Browser(); p = 'pw2-hannibal-march'
for k in range(5):
    A = S.drawn_frames(br, new, p, 1440, 900, ''); Z = S.drawn_frames(br, old, p, 1440, 900, ''); D = [S.differs(x, y) for x, y in zip(A, Z)]; n = sum(not d['same'] for d in D)
    print('pair', k + 1, ':', n, 'frames differ; worst symbol %.2f px, camera %.7f' % (max(d['worst'] for d in D), max(d['camera'] for d in D)), S.told_apart(p, D, A, 'the repo fonts', 'the Google fonts') if n else '', flush=True)
br.close()
