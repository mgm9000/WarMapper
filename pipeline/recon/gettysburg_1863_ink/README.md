# Reading Warren's scan for the Gettysburg 1863 map (25 Dec 2026)

These are the working scripts behind `../gettysburg_1863_ink.json`. Nothing on the site runs them, and `../gettysburg_1863_cover.py` needs only the JSON.

To run them again, make an empty folder that holds `warren.jpg` (Library of Congress cw0353500 at full size, 8,878 x 9,845) and `raw/` (the park's layers, unzipped), and in it run the numbered scripts in order, `1_field.py` to `10b_house_sheets.py`, then `11_export.py <path of the JSON>`, then `12_park_inventory.py <figure 4 of the park's inventory, S303> <path of the JSON>` (26 Dec 2026: the wall, the thicket, McLean's grove and the edge of the seminary grove). They pass their results on as files in that folder. About ten minutes. Needs opencv, scipy, shapely, pyshp and scikit-learn.

Judged by eye, and written into the scripts: the pinned corners (`anchors.py`), the labels of 390 fence strips (`cls.py`, `6_kinds.py`), the woods and fences read by eye (`strips_trace.py`), the blocks that are houses (`picks.py`).

28 Dec 2026 (D-527): two farms added, Wm. Culp's and M. Bushman's; `picks.py` says why they had been missed. Only the `houses` list of the JSON was written again, by the same lines of `11_export.py`: the other 468 houses came out letter for letter as they were. The same day, 13 single houses on the edge of the town (D-560); one sliver of the town's blocks, now part of house 1043, was taken out of `town`.
