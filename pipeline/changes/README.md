# Change files (working rule G, 29 Dec 2026)

One file per fix, named with the date and the fix's name: `2027-01-05-cowpens-road.csv`. It lists the fix's row changes; `tools/apply_changes.py` makes them.

```
python3 tools/apply_changes.py pipeline/changes/2027-01-05-cowpens-road.csv --dry-run   # list what would change
python3 tools/apply_changes.py pipeline/changes/2027-01-05-cowpens-road.csv             # make the changes
```

Then run the export, the build and the checks, as after any change of rows. Commit the change file with the fix: it is the record.

The first line is always:

```
action,war,sheet,row,column,old,new,source,d_id
```

| Column | What to write |
|---|---|
| `action` | `set` to change one cell; `add` for one cell of a new row |
| `war` | the war's folder in `data/WarMapper battle data/csv/`, or `Sources and notes` |
| `sheet` | the sheet, as its file is named (`Positions`) |
| `row` | the row's id. A key of several columns has ` + ` between its parts (`mylae + rate`) |
| `column` | the column |
| `old` | `set`: what the cell holds now, exactly. `add`: empty |
| `new` | what it is to hold (empty empties the cell) |
| `source` | where the change comes from: a source id and page, or Morgan's words and date |
| `d_id` | its D id |

A cell with a comma, a quotation mark or a line break is put in quotation marks, and a quotation mark inside it is doubled. Do not save the file from Excel.

A new row is one `add` line for each cell it fills, all with the same `war`, `sheet` and `row`. The id's own columns are not listed: they come from `row`. New rows go at the end of their sheet.

```
action,war,sheet,row,column,old,new,source,d_id
set,Punic Wars,Playback settings,mylae + rate,value,3,4,"Morgan, 5 Jan 2027",D-700
add,Punic Wars,Positions,M1a-HA-06,campaign_id,,PUN1-A,S196 p. 12,D-700
add,Punic Wars,Positions,M1a-HA-06,unit_id,,PW-M1a-HA,S196 p. 12,D-700
```

(An example of the form only: these values are made up.)

The tool writes nothing if any line is wrong, and names every problem. A file applies once: run again, its old values no longer match.

**Still a dated script in `pipeline/`:** bulk or computed changes; deleting a row; renaming an id; adding a column or a sheet; putting a new row anywhere but the end; the sheets with no row id (`Checks`, `Labels`) and the free-form ones (`Read me`, `Georeference`).
