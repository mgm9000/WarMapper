"""What the page checks ask of the files alone, all of it, with no browser (28 Dec 2026).

  python3 tests/pages/formats.py

It is asked on every run on GitHub (the `files` group), whatever changed: several of these look over every page for a setting that belongs to one ("other pages carry the new
options"), so a page nobody meant to touch can fail them. (On 25 Dec 2026 the lead-up's did, on a change to the Trenton pages.)
"""
import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C

MODULES = ('standard', 'lead_up', 'cowpens', 'campaign', 'guilford', 'sc_1781', 'trenton_campaign', 'chapter')


def main():
    ok = True
    for name in MODULES:
        t = time.time(); rep = C.Report(name + ', the files'); __import__(name).formats(rep); ok &= rep.show(); print('    %.0f s' % (time.time() - t))
    return 0 if ok else 1


if __name__ == '__main__': sys.exit(main())
