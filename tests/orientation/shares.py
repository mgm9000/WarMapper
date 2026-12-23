"""The long runs that play every page are cut into shares, so that each share has a machine of its own on GitHub and none takes an hour (23 Dec 2026).

share(names, '2/5', 'camera') gives the second of five shares of the pages. Every page is in exactly one share: the longest page goes first, each
to the share with the least in it so far. A page not measured yet counts as a long one, so a new page is played, never skipped.
"""
SECONDS = {   # what a page takes on GitHub's machine, opening it included (measured 23 Dec 2026; 0: a page the check skips)
    'camera': {
        'aegates': 253, 'cannae': 241, 'carthage-siege': 618, 'cowpens': 216, 'ecnomus': 177, 'gettysburg': 303, 'greene-carolina-campaign': 193,
        'greene-lead-up-1780': 0, 'greene-operational-brief': 236, 'greene-sc-1781': 435, 'guilford-courthouse': 456, 'luzon1899': 411, 'manila': 175,
        'metaurus': 148, 'mylae': 161, 'pw1-africa': 473, 'pw1-fleets': 350, 'pw1-lilybaeum': 389, 'pw1-sicily': 555, 'pw2-africa': 600,
        'pw2-hannibal-march': 703, 'pw2-italy-217-216': 278, 'pw2-spain-217': 147, 'pw2-spain-and-italy': 754, 'pw2-the-long-war': 1328,
        'pw3-war-declared': 498, 'sc-orientation': 0, 'trasimene': 305, 'trebia': 292, 'trenton': 236, 'ypres': 156, 'zama': 157},
    'lifecycle': {
        'aegates': 125, 'cannae': 229, 'carthage-siege': 476, 'ecnomus': 173, 'metaurus': 151, 'mylae': 121, 'pw1-africa': 447, 'pw1-fleets': 401,
        'pw1-lilybaeum': 355, 'pw1-sicily': 465, 'pw2-africa': 683, 'pw2-hannibal-march': 763, 'pw2-italy-217-216': 278, 'pw2-spain-217': 130,
        'pw2-spain-and-italy': 612, 'pw2-the-long-war': 1339, 'pw3-war-declared': 489, 'trasimene': 288, 'trebia': 236, 'zama': 185},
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
