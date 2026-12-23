"""The long runs that play every page are cut into shares, so that each share has a machine of its own on GitHub and none takes an hour (23 Dec 2026).

share(names, '2/5', 'camera') gives the second of five shares of the pages. Every page is in exactly one share: the longest page goes first, each
to the share with the least in it so far. A page not measured yet counts as a long one, so a new page is played, never skipped.
"""
SECONDS = {   # what a page takes on GitHub's machine, opening it included (measured 23 Dec 2026)
}
UNMEASURED = 700


def shares(names, n, kind):
    took = SECONDS.get(kind, {}); out = [[0, []] for _ in range(n)]
    for p in sorted(names, key=lambda q: (-took.get(q, UNMEASURED), q)):
        least = min(out, key=lambda b: b[0]); least[0] += took.get(p, UNMEASURED); least[1].append(p)
    return [sorted(b[1]) for b in out]


def share(names, part, kind):
    k, n = (int(x) for x in part.split('/')); assert 1 <= k <= n, 'a share is k/n with k from 1 to n: %s' % part
    return shares(names, n, kind)[k - 1]
