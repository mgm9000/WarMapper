# pipeline/

Scripts that prepare data: map fitting (`georef/`), reconstructed maps (`recon/`), base maps, checks, and the dated scripts each session wrote to change the battle data.

**The dated scripts written before 10 Dec 2026 are a record, not tools.** Each one (`*_2026_11_*.py`, `*_2026_12_0*.py`, and those in `legacy/`) opened an Excel workbook in `data/WarMapper battle data/`, found rows by id and set cells. Since D-124 (SR-23) the master copy of the battle data is the CSV files in `data/WarMapper battle data/csv/`, and those workbooks are frozen in `data/legacy/workbooks-2026-12/`. The scripts' results are in the CSV files and in git. They are kept so that what a session did, and why, can still be read. Do not run them.

**Ordinary row changes are a change file, not a script** (29 Dec 2026): a list in `changes/` that `tools/apply_changes.py` applies (`changes/README.md`).

**A session's script, for bulk or computed changes,** changes rows through `tools/data_io.py` (its first lines show how): find a row by its key, set cells, add rows at the end, `data_io.save()`. Then `python3 tools/export_battles.py`, `python3 tools/build.py`, `python3 tools/export_battles.py --check` and `python3 tools/consistency_check.py --against main`.

Still live: `battlefile.py` (the format and its checks), `route_infer.py` (routes that follow the ground; reads and writes the Routes sheet through `data_io`), `seamask.py`, `basemaps.py`, `pictures.py`. `d124_csv_master_2026_12_10.py` is the one-time script that wrote the schema files and made the switch.
