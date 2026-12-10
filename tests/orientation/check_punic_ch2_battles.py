"""Open the four land battles of the Second Punic War in a browser and check what they show (1 Dec 2026, Sessions 10 and 11 of
claude/punic-wars-prompt.md): the same checks as the sea battles of Chapter 1 (tests/orientation/check_punic_battles.py): the clock counts
phases, no hour is shown anywhere (SR-45), the date is printed as closely as the sources give it and no closer (SR-44: "Dec 218 BCE",
"2 Aug 216 BCE", "22 Jun 207 BCE", "202 BCE"; since 3 Dec 2026 also Lake Trasimene, "Jun 217 BCE"; since N-8, 10 Dec 2026, its four march phases print their own month or season), the pane says what each phase rests on, both sides are on the map in every phase, and there
are no page errors. Pictures at phone and desktop widths go to --out (outside the repo: they carry map tiles).

  python3 tests/orientation/check_punic_ch2_battles.py --out DIR
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import check_punic_battles as C

C.WANT = {'trebia': ('Dec 218 BCE', 'Roman calendar'), 'trasimene': ('Jun 217 BCE', 'Roman calendar'), 'cannae': ('2 Aug 216 BCE', 'Roman calendar'), 'metaurus': ('22 Jun 207 BCE', 'Roman calendar'), 'zama': ('202 BCE', 'Roman calendar')}

if __name__ == '__main__':
    sys.exit(C.main(sys.argv[1:]))
