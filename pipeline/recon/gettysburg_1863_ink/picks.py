# Blocks outside the town that are houses, judged by eye on sheets of cut-outs (numbers are houses.py's own)
NOT={605,2011,2281,2283,1483,1382,2746,828,1804,1876,1890,2822,2228,2415,2420,2284,1823,1956,1393,1981,2149,2537,1103,2460,333,2436,2234,1831,2683,2342,1967,2256,1398,692,2804,1284,1585,1949,2382,1436,281,1565,637,2156,746,2730,1276,1997,2056,2793,1631,1463}
YES={2441,2457,60,586,659,2109,728,2093,1620,1514,1929,1579,1626,34,236,1513,765,2797,1471,2121,65,1768,905,954,1891,2339,1511,352,747,1517,897,338,1075,1473,2711,1708,893,1426,1976,2277,1994,576,985,2789,1933,895,1674,1386,560,1836,935,1807,1980,28,2041,1073,1242,1460,680,583,2796,1239,2042,455,679,1469,2095,2795,1521,2033,2010,1516,535,1838,2027,253,2196,2708,2587,1244,2712,2404,1233,2224,660,1652,1935,875,
663,2360,915,1249,2229,1833,2647,2697,2416,2479,2650,1488,482,2315,1955,2489,688,571,1839,1996,574,1467,1629,2051,800,2087,2423,1820}
# In a wood nearly every block is a tree: only these are houses. Warren's signal stations are crossed flags, two black squares each (pixels).
IN_WOOD={1205,1386,1548,1555,1756,1888,2010,2338}
FLAGS=[(5323,5232),(5321,5608),(6074,5029),(6368,6471),(4944,8020)]
# Two farms left off until 28 Dec 2026 (D-527). Wm. Culp's: 10_houses.py takes all within 700 m east of the Diamond for the town and 11_export.py reads the town's blocks only as far as pixel 5920; the farm begins at pixel 5926, between the two.
FARM={1171,1182,1191,1211,1214}
# M. Bushman's: its house had been judged not a house (it runs into a stone wall), and its barn was among the doubtful blocks and passed over. Both stand askew, which the program's boxes do not show: their corners read by eye (pixels).
CORNERS={2441:[(3677.4,8323.6),(3688.2,8334.3),(3676.3,8346.9),(3665.6,8336.1)],2457:[(3672.4,8390.6),(3679.3,8396.7),(3668.6,8409.7),(3661.1,8403.7)],
    1043:[(4849,3735.5),(4856,3735.5),(4856,3728),(4864.5,3728),(4864.5,3746),(4849,3746)],1414:[(5331,4526.9),(5344.1,4531.9),(5341.6,4544),(5334.1,4542.8),(5328.8,4555),(5326.3,4564.4),(5318.5,4560.6),(5319.1,4553.7),(5326.6,4535.6)]}   # these two are L-shaped
# 13 single houses on the edge of the town (D-560, Morgan, 28 Dec 2026: "yes add the 13 houses"). 809, 1036, 1422, 1425 and 1435 had been read, and gettysburg_1863_cover.py dropped them with its own rectangle; 1043, 1104, 1172
# and 1414 fell between the two readings, as Culp's did; 956 was wiped with the railroad's line; 1423 had been judged not a house, and 1432 and 1433 were doubtful blocks passed over.
EDGE={809,956,1036,1043,1104,1172,1414,1422,1423,1425,1432,1433,1435}
