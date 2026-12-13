"""Fix 1 of Morgan's review of the Greene lead-up (12 Dec 2026): the naval rule for every war (SR-53), and the sea off the Carolinas.

Prompt: claude/hist-340-greene-lead-up-fixes-prompt.md in the WarMapper Project (Fix 1). Decisions D-180 to D-184 are in
claude/greene-chapter-decisions-update-lead-up-fixes.md. Written against tools/data_io.py (SR-23). Run once from the repository root:
    python3 pipeline/naval_every_war_2026_12_12.py
It is safe to run again: each change sets a cell to its new value, and a row is added only if its key is free.

What it changes, and nothing else:
1. Playback settings (Revolutionary War): the base "thr" (seaboard-1776 alone) of greene-lead-up-1780 and greene-operational-brief gets
   `coast_from` = sc-1775, so it draws the sea and the coast off the Carolinas, which seaboard-1776 leaves to sc-1775. Its note says so.
1b. Recon layers (Revolutionary War): the seaboard's coast layer says that the sea off Tybee is now drawn (the map file itself is changed
   by pipeline/recon/seaboard_1776_sea_gap_2026_12_12.py, which needs Natural Earth and shapely and is run once, before this script).
2. Routes (Philippine War): the six routes of the Army gunboats (LZ-US-GUNB) are of kind `river`, not `voyage`. They run up the Pasig to
   Laguna de Bay, up the Guagua River and up the Rio Grande de Pampanga (S65 pp. 189-200, the wording already on each row). The Luzon
   file's own drawing of today's ground (Natural Earth) traces neither river, so a `voyage` there reads as a ship crossing land. SR-53's
   exception for a river is the honest reading: the route follows the water's own line and is not tested against the sea. No waypoint,
   date, source or rating changes; a note on each row says what was done.
3. schema/settings.csv: the three new optional settings (bases.N.coast_from, naval.clear_km, naval.reach_km).
2b. Routes: one waypoint moved on RL30 and RL31 (Wheaton's convoy, Philippine War) and two added on RT-GB-LE-01 (Leslie's convoy on the
   brief page, Revolutionary War), where a course by sea clipped the traced coast. Ends, dates, sources and ratings are kept.
No position row is touched. The berths are worked out by the exporter (tools/export_battles.py, afloat_everywhere), not stored.
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import data_io

WHY = "Fix 1 (12 Dec 2026): Morgan, \"a large amount of land jutting out into the Atlantic ocean that isn't real\""
NOTE = 'The theater map alone, without the regional map of the Carolinas over it; the sea and the coast off the Carolinas are the regional map\'s (Mouzon, 1775).'


def setting(book, pb, name, value, what='', why=''):
    t = data_io.table(book, 'Playback settings')
    if t.has((pb, name)): t.set((pb, name), value=value)
    else: t.add({'playback_id': pb, 'setting': name, 'value': value, 'what it does': what, 'why': why})


# ---- 1. the sea off the Carolinas on the theater map alone
PS = data_io.table('Revolutionary War', 'Playback settings')
for pb in ('greene-lead-up-1780', 'greene-operational-brief'):
    assert PS.get((pb, 'bases.2.id'))['value'] == 'thr' and PS.get((pb, 'bases.2.recon'))['value'] == 'seaboard-1776', pb
    if not PS.has((pb, 'bases.2.coast_from')):
        PS.add({'playback_id': pb, 'setting': 'bases.2.coast_from', 'value': 'sc-1775',
                'what it does': 'This base also draws the sea and the coast of sc-1775, which seaboard-1776 leaves out off the Carolinas', 'why': WHY},
               after=(pb, 'bases.2.recon'))
    PS.set((pb, 'bases.2.note'), value=NOTE)

# ---- 1b. the sliver of sea off Tybee (data/recon/seaboard-1776.geojson, by pipeline/recon/seaboard_1776_sea_gap_2026_12_12.py): the layer's row says so
RL = data_io.table('Revolutionary War', 'Recon layers')
HOW = ("Today's coast and sea (Natural Earth 1:10m), drawn where Sayer & Bennett draw the coast; left out off the Carolinas, where sc-1775 draws its own. "
       "Since 12 Dec 2026 the sea off Tybee, between the seam and sc-1775's own closing line at the mouth of the Savannah, is drawn here: neither map drew it, "
       "and a wedge of land colour ran 12 km out to sea.")
RL.set(('seaboard-1776', 'coast'), how_read=HOW)

# ---- 2. the Army gunboats' routes are by river and lake
RT = data_io.table('Philippine War', 'Routes')
ADD = ('Kind river since 12 Dec 2026 (SR-53 for every war; was voyage): the Pasig and Laguna de Bay, the Guagua River and the Rio Grande de Pampanga, '
       'which the Luzon file\'s own drawing of today\'s ground does not trace. Waypoints unchanged.')
for rid in ('RL51', 'RL52', 'RL53', 'RL54', 'RL55', 'RL56'):
    r = RT.get(rid); assert r['unit_id'] == 'LZ-US-GUNB' and r['kind'] in ('voyage', 'river'), (rid, r['unit_id'], r['kind'])
    cur = r['notes'] or ''
    RT.set(rid, kind='river', notes=cur if ADD in cur else (cur + ' ' + ADD).strip())

# ---- 2b. two courses by sea that clipped the traced coast (ends, dates, sources and ratings kept; a note on each row)
WP = 'waypoints (lat, lon; ...)'


def reroute(book, rid, old, new, note):
    t = data_io.table(book, 'Routes'); r = t.get(rid); cur = r[WP]
    if new in cur: return
    assert old in cur, (rid, old); n = r['notes'] or ''
    t.set(rid, {WP: cur.replace(old, new), 'notes': n if note in n else (n + ' ' + note).strip()})


# Wheaton's convoy to San Fabian (S74: the track is not in the report): the last waypoint but one lay 3 km inside the traced coast of La Union
for rid in ('RL30', 'RL31'):
    reroute('Philippine War', rid, '16.32000, 120.36000', '16.32000, 120.30000',
            'Waypoint 16.32, 120.36 moved to 16.32, 120.30 on 12 Dec 2026 (SR-53 for every war): it lay 3 km inside the coast as the Luzon file traces it (Natural Earth).')
# Leslie's convoy out of Hampton Roads on the brief page: the first leg ran along 36.95 N across Willoughby Spit as the seaboard map traces it
reroute('Revolutionary War', 'RT-GB-LE-01', '36.95, -76.4; 36.95, -75.8', '36.95, -76.4; 36.985, -76.33; 36.98, -76.1; 36.95, -75.8',
        'Two waypoints added on 12 Dec 2026 (SR-53 for every war) so the course leaves Hampton Roads by the channel north of Willoughby Spit, not across it; schematic as before.')

data_io.save()

# ---- 3. the new settings' types (schema/settings.csv: one line each, in the file's own order)
p = os.path.join(data_io.schema_dir(), 'settings.csv'); rows = data_io.read_file(p); have = {r[0] for r in rows}
NEW = [('bases.N.coast_from', 'text', 'another reconstruction of the file whose sea and coast this base also draws (12 Dec 2026: seaboard-1776 alone, off the Carolinas)', 'bases.N.clip'),
       ('naval.clear_km', 'number', "SR-53 for every war: the water a ship's symbol needs all round its berth; half a symbol at the opening view unless set", 'naval.berth_km'),
       ('naval.reach_km', 'number', 'SR-53 for every war: how far from its place a berth is looked for; six times clear_km, at least 15 km, unless set', 'naval.offshore')]
for name, typ, note, after in NEW:
    if name in have: continue
    i = next(k for k, r in enumerate(rows) if r[0] == after); rows.insert(i + 1, [name, typ, note])
data_io.write_file(p, rows)
print('done')
