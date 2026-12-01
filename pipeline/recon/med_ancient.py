"""The Mediterranean, 264 to 146 BCE: the reconstructed regional base map of the Punic Wars, to data/recon/med-ancient.geojson
(Session 2 of claude/punic-wars-prompt.md, 30 Nov 2026). One source of truth for every playback of the three chapters.

  NE_DIR=<natural-earth-vector/geojson> python3 -I pipeline/recon/med_ancient.py     writes data/recon/med-ancient.geojson

What this is. A WarMapper reconstruction, not a period map: no map of these years can be fitted to the ground, and the nearest ancient maps
(Ptolemy, the Peutinger Table) are centuries later (D6). Its lines are today's, from open data, corrected where an open, cited study puts the
coast or a lake of the time somewhere else; and the roads, colonies and sea lanes of the war's ground, each dated, so that the map follows
the clock (SR-31). Sheet: Morgan's window, 7.5 W to 23.5 E, 33 N to 46.5 N (Session 1, answer 13).

Layers (Recon layers rows: RECON_LAYERS below; the load sessions put them in the workbook with the Reconstructions row RECON_ROW):
  coast        today's coast (Natural Earth 1:10m land, S136, public domain), simplified to about 300 m, and the sea inside it; round
               Carthage and the Lake of Tunis, where Natural Earth's coast is some hundreds of metres out, from the elevation tiles (S185)
  corrections  the coast and lakes of the time where an open study places them: the Po delta, the eastern Rhone delta, the Ebro (an estuary
               then), the bay north of Utica, Carthage's harbours (from about 200 BCE), the Fucine lake (drained 1875-78). Each its own
               feature with its source, method, confidence and precision. Those the sources do not support are not drawn (NOT_DRAWN).
  rivers       Natural Earth's rivers of the war's ground (S136), and six it does not carry, followed downhill on today's elevation
               (pipeline/recon/med_ancient_dem_2026_11_30.py, S185): the Medjerda, Isere, Arc, Trebbia, Metauro and Liri. Cut where the
               coast of the time lies inland of today's.
  lakes        Natural Earth's natural lakes (no reservoirs), and the Fucine lake
  roads        the Roman roads of the war's ground, traced along Itiner-e (S198, CC BY 4.0) from station to station through Pleiades' places
               (S186, CC BY): pipeline/recon/med_ancient_roads_itinere_2026_11_30.py. Each from its building date where one is known; those
               dates need a second source (ROADS).
  lanes        sea lanes along the coasts the fleets used (Polybius, Book 1), offshore and never over land; a route of kind sea can follow one
               (Routes along_recon). Not drawn (Morgan, 30 Nov 2026: "Keep sea lanes hidden").

Colonies and forts that came on with the clock are in the names seed (pipeline/recon/med_ancient_names_seed_2026_11_30.py): a place's label
shows only from the date its first name form is valid (the player, since 30 Nov 2026).

Needs: shapely. NE_DIR (default ../dl/ne): the GeoJSON files of github.com/nvkelso/natural-earth-vector. Coordinates [lon, lat].
"""
import json, math, os, sys

from shapely.geometry import shape, box, Polygon, MultiPolygon, LineString, MultiLineString, Point, mapping
from shapely.ops import unary_union, linemerge

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
NE = os.environ.get('NE_DIR', os.path.join(os.path.dirname(ROOT), 'dl', 'ne')) + '/'
OUT = os.path.join(ROOT, 'data', 'recon', 'med-ancient.geojson')
DEM = {}
PLACES = {}   # Pleiades points used (S186), by Pleiades id: pipeline/recon/med_ancient_places.json, read in main()
SHEET = [-7.5, 33.0, 23.5, 46.5]
FROM, TO = '-0263-01-01', '-0145-12-31'      # 264 to 146 BCE (astronomical years)
TOL = 0.0035                                   # simplification, degrees (about 300-390 m)
REVIEW = 'Needs review'

S_NE, S_DEM, S_PL = 'S136', 'S185', 'S186'     # Natural Earth; the elevation tiles; Pleiades
S_UTICA, S_RHONE, S_PO, S_PO2, S_EBRO, S_EBRO2, S_CARTH, S_CARTH2, S_FUC, S_POLYB, S_STAG, S_IT = 'S187', 'S188', 'S189', 'S190', 'S191', 'S192', 'S193', 'S194', 'S195', 'S196', 'S197', 'S198'

KX = lambda lat: 111.32 * math.cos(math.radians(lat))
def km(a, b): return math.hypot((a[0] - b[0]) * KX((a[1] + b[1]) / 2), (a[1] - b[1]) * 110.9)
def r6(c): return [round(c[0], 6), round(c[1], 6)]


# ---------------------------------------------------------------- the coast and the corrections
def ne(name): return json.load(open(NE + name + '.geojson'))['features']


def land_today():
    W = box(*SHEET); parts = []
    for f in ne('ne_10m_land') + ne('ne_10m_minor_islands'):
        g = shape(f['geometry']).buffer(0)
        if g.intersects(W): parts.append(g.intersection(W))
    L = unary_union(parts)
    for P in DEM.get('coast_patches', []):   # a finer coast from the elevation tiles where Natural Earth's is too coarse (Carthage, 30 Nov 2026)
        pl = None
        for r in P['rings']:
            g = Polygon(r).buffer(0); pl = g if pl is None else pl.symmetric_difference(g)
        L = L.difference(box(*P['box'])).union(pl.intersection(box(*P['box'])))
    polys = [p for p in (L.geoms if hasattr(L, 'geoms') else [L]) if isinstance(p, Polygon)]
    keep = [p for p in polys if p.area * KX(p.centroid.y) * 110.9 >= 0.8]   # islands of at least 0.8 km2 (Levanzo, Zembra, Linosa are kept)
    out = unary_union(keep)
    fine = unary_union([box(*P['box']) for P in DEM.get('coast_patches', [])]) if DEM.get('coast_patches') else None
    if fine is None: return out.simplify(TOL, preserve_topology=True)
    u = out.difference(fine).simplify(TOL, preserve_topology=True).union(out.intersection(fine).simplify(0.0002, preserve_topology=True)).buffer(0)
    band = fine.boundary.buffer(0.003)   # where the two coasts meet at the patch's edge: close the seam
    return u.difference(band).union(u.intersection(band).buffer(0.0006, join_style=2).buffer(-0.0006, join_style=2)).buffer(0)


# Each correction: a polygon that was sea (or lagoon) then, where today there is land. Only its part on today's land is used.
def closed(line, *tail): return Polygon(line + list(tail) + [line[0]])
CORRECTIONS = [
    ('PO', 'The Po delta: the coast of the 3rd century BCE',
     closed([[12.30, 45.24], [12.26, 45.15], [12.22, 45.06], [12.23, 44.97], [12.21, 44.86], [12.19, 44.76], [12.20, 44.66], [12.23, 44.55], [12.27, 44.45], [12.30, 44.37]],
            [12.95, 44.37], [12.95, 45.24]),
     S_PO, 5000, 'The modern Po delta east of this line is younger than the wars. The Etruscan ports of Adria and Spina, on the delta\'s '
     'coast in the 6th to 4th centuries BCE, now lie well inland: the beach ridges of the Spina lobe are dated from about 750 BCE to 700 CE and '
     'show the coast advancing faster from the Roman period on (Juncker and others, Quaternary Science Reviews 388, 2026, S189); the modern '
     'lobes beyond date from the river\'s diversions of the 12th and 17th centuries (Cencini, Journal of Coastal Research 14, 1998, S190). The '
     'line is drawn a few km seaward of Adria, Spina and Ravenna-Classe, through the older ridges, not traced from a published map: good to about 5 km.'),
    ('RHONE', 'The eastern Rhone delta: the coast of the Roman period',
     closed([[4.60, 43.440], [4.70, 43.448], [4.80, 43.455], [4.902, 43.462], [4.95, 43.448], [5.00, 43.43]], [5.00, 43.15], [4.60, 43.15]),
     S_RHONE, 5000, 'East of the Saint-Ferreol mouth the delta of today is younger than the wars: a beach ridge at Pont Clapet dated 2330 +/- 180 BP '
     '(Roman period) lies about 43.46 N, 4.90 E, and the Ulmet lobe\'s Cabane Rouge ridge of the 8th century BCE about 43.46 N, 4.66 E (Vella and '
     'others, Marine Geology 222-223, 2005, S188). The line runs through the two and on to Fos; it is interpolated between them. West of 4.6 E the '
     'Saint-Ferreol coast of the time lay close to today\'s (its ridge is about 500 m inland), so nothing is changed there; the Petite Camargue '
     'is not corrected (no dated line for these years).'),
    ('EBRO', 'The Ebro: an estuary, not a delta',
     closed([[0.715, 40.822], [0.68, 40.77], [0.64, 40.72], [0.62, 40.68], [0.595, 40.63]], [0.60, 40.50], [1.10, 40.50], [1.10, 40.85]),
     S_EBRO, 6000, 'The Ebro was an estuary in Roman times and its delta formed mostly since the Middle Ages (Canicio and Ibanez, 1999, S191); '
     'models put the start of its fast growth at about 2100 BP and most of the delta in the last 2000 years (Nienhuis and others, Earth Surface '
     'Dynamics 5, 2017, S192). The coast is drawn across the delta\'s neck, from L\'Ampolla to Sant Carles de la Rapita, with the river\'s mouth '
     'near Amposta: an interpolated line, not a traced one. The naval battle of 217 BCE was fought at the river\'s mouth.'),
    ('UTICA', 'The sea north of Utica (Sinus Uticensis)',
     closed([[10.050, 37.062], [10.056, 37.090], [10.080, 37.120], [10.120, 37.150], [10.160, 37.166]], [10.32, 37.17], [10.32, 37.09],
            [10.160, 37.096], [10.120, 37.086], [10.085, 37.072]),
     S_UTICA, 3000, 'Utica, a port in Punic times, is now about 10 km inland. The Medjerda\'s fans had filled the ground south-east of the city, '
     'between it and the promontory of Kalaat el-Andalous (Castra Cornelia), by the Punic period, and the coast lay in the delta\'s northern part, '
     'reached from the city\'s north-west side by a sea corridor that narrowed until the 5th-6th century CE (Delile and others, Geoarchaeology 30, '
     '2015, S187). Drawn as that northern bay, from the text; the paper\'s map of the 4th century BCE to the 6th century CE was not seen. It '
     'narrowed through the wars: the outline is of their start.'),
]
NOT_DRAWN = [
    ('The Ofanto (Aufidus) at Cannae', 'Goldsworthy (p. 201) says the river\'s course has changed; no source read gives the old course at this scale. Today\'s river is drawn, rated low.'),
    ('Lake Trasimene\'s north shore', 'The shore at the defile is argued (G map p. 186); no open study read places it for 217 BCE. Today\'s shore is drawn.'),
    ('Lilybaeum and the Stagnone of Marsala', 'The lagoon was there and stayed under water for the last 3000 years (Basso and others, Journal of Coastal Research 24, 2008, S197); '
     'what changed (a submerged causeway to Motya, channels through Isola Grande) is below this map\'s scale. Today\'s coast is drawn.'),
    ('The Milazzo peninsula', 'The studies found are of uplift, not of a changed coast; nothing to draw. Today\'s coast is drawn.'),
    ('The western Rhone delta (Petite Camargue)', 'Its main growth began about 2000 years ago, but no dated line for these years was read. Today\'s coast is drawn.'),
    ('Carthage\'s lagoon and the earlier harbour channel', 'Before the enclosed harbours a channel about a kilometre long ran north through the lagoons (Hoyos, S194; Hurst and Stager 1978): '
     'too small and not placed closely enough to draw. The Lake of Tunis is today\'s.'),
    ('The Medjerda on its delta', 'The river reached the northern bay before the end of the Punic period (Delile, S187), but its course then is not placed: today\'s lower course is drawn, cut at the bay, rated low.'),
    ('The Tiber at Ostia, the Arno at Pisa, the Pontine marshes, Lake Kopais', 'Not in this session\'s list; today\'s coast and ground are drawn. To do where a playback needs them.'),
]


def corrections(land):
    out = []
    for cid, name, poly, src, prec, basis in CORRECTIONS:
        g = poly.intersection(land)
        out.append((cid, name, g, src, prec, basis))
    return out


def polys(g): return [p for p in (g.geoms if hasattr(g, 'geoms') else [g]) if isinstance(p, Polygon) and not p.is_empty]
def ring(c): return [r6(q) for q in c]


def feat(fid, layer, kind, name, geom, src, method, conf, prec, basis, frm=FROM, to=TO, **kw):
    p = {'id': fid, 'layer': layer, 'kind': kind, 'name': name, 'desc': name, 'from': frm, 'to': to, 'source_id': src, 'method': method,
         'confidence': conf, 'precision_m': prec, 'basis': basis, 'review': REVIEW}
    p.update({k: v for k, v in kw.items() if v is not None})
    return {'type': 'Feature', 'properties': p, 'geometry': geom}


def poly_geom(p): return {'type': 'Polygon', 'coordinates': [ring(p.exterior.coords)] + [ring(h.coords) for h in p.interiors]}


# ---------------------------------------------------------------- rivers and lakes
NE_RIVERS = {   # Natural Earth name -> (name drawn, width on the ground in m, min px, confidence)
    'Po': ('Po (Padus)', 300, 1.6, 'medium'), 'Ticino': ('Ticino (Ticinus)', 120, 1.0, 'medium'), 'Adda': ('Adda (Addua)', 100, 1.0, 'medium'),
    'Oglio': ('Oglio (Ollius)', 60, 0.8, 'medium'), 'Mincio': ('Mincio (Mincius)', 60, 0.8, 'medium'), 'Tanaro': ('Tanaro (Tanarus)', 80, 0.8, 'medium'),
    'Dora Baltea': ('Dora Baltea (Duria)', 60, 0.8, 'medium'), 'Adige': ('Adige (Athesis)', 150, 1.0, 'medium'), 'Reno': ('Reno (Rhenus)', 60, 0.8, 'medium'),
    'Tevere': ('Tiber (Tiberis)', 150, 1.4, 'medium'), 'Arno': ('Arno (Arnus)', 100, 1.0, 'medium'), 'Volturno': ('Volturno (Volturnus)', 100, 1.0, 'medium'),
    'Ofanto': ('Ofanto (Aufidus)', 60, 1.0, 'low'), 'Sacco': ('Sacco (Trerus)', 40, 0.8, 'medium'),
    'Rhône': ('Rhône (Rhodanus)', 400, 1.8, 'medium'), 'Durance': ('Durance (Druentia)', 150, 1.0, 'medium'), 'Aude': ('Aude (Atax)', 60, 0.8, 'medium'),
    'Ebro': ('Ebro (Iberus)', 250, 1.6, 'medium'), 'Segre': ('Segre (Sicoris)', 100, 0.8, 'medium'), 'Cinca': ('Cinca (Cinga)', 60, 0.6, 'medium'),
    'Júcar': ('Júcar (Sucro)', 80, 1.0, 'medium'), 'Turia': ('Turia (Turium)', 50, 0.8, 'medium'), 'Segura': ('Segura (Thader)', 60, 0.8, 'medium'),
    'Guadalquivir': ('Guadalquivir (Baetis)', 250, 1.4, 'medium'), 'Genil': ('Genil (Singilis)', 60, 0.8, 'medium'), 'Tajo': ('Tagus (Tajo)', 250, 1.2, 'medium'),
    'Guadiana': ('Guadiana (Anas)', 150, 1.0, 'medium'), 'Simeto': ('Simeto (Symaethus)', 50, 0.8, 'medium'),
}
DEM_WIDTH = {'medjerda': (120, 1.4), 'isere': (150, 1.2), 'arc': (60, 0.8), 'trebbia': (80, 1.0), 'metauro': (50, 1.0), 'liri': (80, 1.0)}
NE_LAKES_SKIP = ('Embalse', 'Dam', 'Kremaston', 'Plastiras', 'Sainte-Croix')


def lines_of(g): return [g] if isinstance(g, LineString) else [x for x in getattr(g, 'geoms', []) if isinstance(x, LineString)]


def rivers(land_then):
    out = []; W = box(*SHEET); got = {}
    for fname in ('ne_10m_rivers_lake_centerlines', 'ne_10m_rivers_europe'):
        for f in ne(fname):
            n = f['properties'].get('name')
            if n not in NE_RIVERS or f['properties'].get('featurecla') == 'Lake Centerline' and n == 'Rhne': continue
            g = shape(f['geometry'])
            if not g.intersects(W): continue
            got.setdefault(n, []).append(g)
    for n, gs in got.items():
        label, w, mp, conf = NE_RIVERS[n]
        u = unary_union(gs); g = (linemerge(u) if not isinstance(u, LineString) else u).simplify(TOL * 0.6).intersection(land_then.buffer(0.002))
        parts = [l for l in lines_of(g) if l.length * 111 > 2]
        if not parts: continue
        fid = 'MED-RIV-' + n.upper().replace(' ', '-').replace('Ú', 'U').replace('Ô', 'O').replace('Ê', 'E')
        geom = {'type': 'MultiLineString', 'coordinates': [ring(l.coords) for l in parts]} if len(parts) > 1 else {'type': 'LineString', 'coordinates': ring(parts[0].coords)}
        basis = ('Today\'s course, from Natural Earth 1:10m (S136, public domain), simplified to about 200 m. At this scale rivers keep their beds%s.' %
                 (', but this one is known to have moved near Cannae (Goldsworthy p. 201): rated low' if n == 'Ofanto' else
                  ' outside their deltas; where the coast of the time lay inland of today\'s, the river is cut there' if n in ('Po', 'Rhône', 'Ebro') else ''))
        out.append(feat(fid, 'rivers', 'stream', label, geom, S_NE, 'interpolated', conf, 1500 if conf == 'medium' else 3000, basis, width_m=w, min_px=mp))
    for r in DEM['rivers']:
        l = LineString(r['line']).intersection(land_then.buffer(0.002))
        parts = [x for x in lines_of(l) if x.length * 111 > 2]
        if not parts: continue
        w, mp = DEM_WIDTH[r['id']]
        delta = r['id'] == 'medjerda'
        geom = {'type': 'LineString', 'coordinates': ring(max(parts, key=lambda x: x.length).coords)}
        basis = ('Not in Natural Earth: followed downhill on today\'s elevation (Mapzen Terrain Tiles, S185) from a point on its upper course, cell by cell at about %d m '
                 '(pipeline/recon/med_ancient_dem_2026_11_30.py). Today\'s valley floor: good to a few hundred metres in a valley, a kilometre or more on a plain.%s' %
                 (120 if r['zoom'] >= 11 else 150, ' On its delta today\'s course is drawn, cut at the bay north of Utica; where it ran in the wars is not placed (Delile, S187).' if delta else ''))
        out.append(feat('MED-RIV-' + r['id'].upper(), 'rivers', 'stream', r['name'], geom, S_DEM, 'interpolated', 'low' if delta else 'medium', 3000 if delta else 1000, basis, width_m=w, min_px=mp))
    return out


def lakes():
    out = []; W = box(*SHEET); seen = []; done = []
    for fname in ('ne_10m_lakes_europe', 'ne_10m_lakes'):
        for f in ne(fname):
            p = f['properties']; n = p.get('name') or ''
            if p.get('featurecla') == 'Reservoir' or any(s in n for s in NE_LAKES_SKIP): continue
            g = shape(f['geometry']).buffer(0)
            if not g.intersects(W): continue
            g = g.intersection(W); a = g.area * KX(g.centroid.y) * 110.9
            if a < 15 or not n or n in seen or any(g.intersects(x) for x in done): continue   # unnamed: often a reservoir in Natural Earth; left out
            seen.append(n); done.append(g)
            for i, pp in enumerate(polys(g.simplify(TOL * 0.5, preserve_topology=True))):
                out.append(feat('MED-LAKE-%s%s' % (n.upper().replace(' ', '-').replace("'", ''), '-%d' % (i + 1) if i else ''), 'lakes', 'water', n, poly_geom(pp), S_NE, 'interpolated',
                                'low' if n == 'Trasimeno' else 'medium', 1000,
                                'Today\'s lake, from Natural Earth 1:10m (S136, public domain).' + (' Its north shore at the defile of 217 BCE is argued; no study read places it for the battle: today\'s shore is drawn.' if n == 'Trasimeno' else '')))
    F = DEM['lakes'][0]
    out.append(feat('MED-COR-FUCINUS', 'corrections', 'water', 'Lacus Fucinus (the Fucine lake)', {'type': 'Polygon', 'coordinates': [F['ring']]}, S_FUC, 'interpolated', 'low', 1500,
                    'Drained in 1875-78 and on no modern map. Its bed is read from today\'s elevation (Mapzen Terrain Tiles) as the ground below %.0f m round the basin\'s centre '
                    '(the lake\'s level before the drainage, about 660 m: Karstologia 26, 1995, S195): %.0f km2, against about 140 km2 given for it at its highest before the '
                    'Roman works. Its level rose and fell; the tunnel of Claudius (52 CE) came after these wars.' % (F['level_m'], F['area_km2'])))
    return out


def harbours():
    """Carthage's enclosed harbours: the circular naval harbour round its island, and the rectangular one to the south, from about 200 BCE."""
    def circle(c, r_m, n=48):
        return [[c[0] + r_m / 1000 / KX(c[1]) * math.cos(2 * math.pi * i / n), c[1] + r_m / 1000 / 110.9 * math.sin(2 * math.pi * i / n)] for i in range(n)] + [[c[0] + r_m / 1000 / KX(c[1]), c[1]]]
    def rect(c, w_m, h_m, ang):
        a = math.radians(ang); pts = []
        for dx, dy in ((-w_m / 2, -h_m / 2), (w_m / 2, -h_m / 2), (w_m / 2, h_m / 2), (-w_m / 2, h_m / 2), (-w_m / 2, -h_m / 2)):
            x = dx * math.cos(a) - dy * math.sin(a); y = dx * math.sin(a) + dy * math.cos(a)
            pts.append([c[0] + x / 1000 / KX(c[1]), c[1] + y / 1000 / 110.9])
        return pts
    circ = PLACES['836358555']; rectc = PLACES['458685459']
    basis = ('Hurst\'s excavations on the island of the circular harbour found that the island and the harbour were made with the stone ship-sheds in the late 3rd or early '
             '2nd century BCE (Antiquaries Journal 59, 1979, S193); Hoyos gives the same date (S194). Placed on the two lagoons that are their remains today (Pleiades: Carthage military '
             'harbor, Roman harbor at Carthage, S186); drawn to the sizes usually given, about 325 m across and about 150 by 400 m, not traced. From 200 BCE: when in those years is not settled.')
    o = [r6(q) for q in circle([circ['lon'], circ['lat']], 162)]; isl = [r6(q) for q in circle([circ['lon'], circ['lat']], 55)][::-1]
    return [feat('MED-COR-CARTH-COTHON', 'corrections', 'water', 'Carthage: the circular naval harbour', {'type': 'Polygon', 'coordinates': [o, isl]}, S_CARTH, 'interpolated', 'low', 150, basis, frm='-0199-01-01'),
            feat('MED-COR-CARTH-RECT', 'corrections', 'water', 'Carthage: the rectangular harbour', {'type': 'Polygon', 'coordinates': [[r6(q) for q in rect([rectc['lon'], rectc['lat']], 150, 400, -15)]]},
                 S_CARTH, 'interpolated', 'low', 200, basis, frm='-0199-01-01')]


# ---------------------------------------------------------------- roads
# id, name, class, from, to, Pleiades ids of the stations in order, what the date rests on
ROADS = [
    ('APPIA', 'Via Appia, Rome to Capua', 'main', '-0311-01-01', ['423025', '422844', '422927', '433143', '432855', '432839', '432940', '432763', '432754'],
     'Built by the censor Appius Claudius from 312 BCE (Livy 9.29; Diodorus 20.36): the date needs a second source read for this map.'),
    ('APPIA-E', 'The line of the Via Appia beyond Capua (Beneventum, Venusia, Tarentum, Brundisium)', 'minor', FROM, ['432754', '432773', '432721', '442451', '442847', '442796', '442810', '442839', '442509'],
     'A route of the time through these towns; when each stretch was built as the Via Appia is argued (to Beneventum after 268, to Brundisium by about 190 BCE are given): drawn as a route all through, rated low.'),
    ('LATINA', 'Via Latina, Rome to Casilinum', 'main', FROM, ['423025', '422833', '432830', '432852', '432846', '432695', '432764', '433146', '432739', '432763'],
     'An old route, in use before the wars; no building date is known.'),
    ('FLAMINIA', 'Via Flaminia, Rome to Ariminum', 'main', '-0219-01-01', ['423025', '413231', '413225', '413065', '413200', '413147', '413227', '413058', '413149', '413129', '413256', '393379'],
     'Built by the censor C. Flaminius in 220 BCE (Livy, Periochae 20; Strabo 5.1.11): before Trasimene. The date needs a second source read for this map. Its line '
     'through Carsulae and Mevania is the older one; the branch by Spoletium is later.'),
    ('AURELIA', 'Via Aurelia, Rome to Cosa', 'main', '-0240-01-01', ['423025', '422831', '433061', '432772', '413157', '413107'],
     'Usually put to the censor C. Aurelius Cotta, 241 BCE; not certain. The date needs a second source read for this map.'),
    ('AEMILIA', 'Via Aemilia, Ariminum to Placentia', 'main', '-0186-01-01', ['393379', '393397', '393420', '393424', '393421', '383715', '383755', '383737', '383648', '383741'],
     'Built by the consul M. Aemilius Lepidus in 187 BCE (Livy 39.2): after Zama, so on the map only in the third war. The date needs a second source read for this map.'),
    ('COAST', 'The coast route from New Carthage to the Rhône (the "Heraclean way")', 'minor', FROM,
     ['265849', '265922', '266018', '266021', '246369', '246349', '246343', '246382', '246348', '246347', '148056', '148142', '148223'],
     'Polybius gives the stages of Hannibal\'s march along it (New Carthage to the Ebro, the Ebro to Emporium, Emporium to Narbo, Narbo to the Rhône) and says the Romans had since '
     'measured it and set up milestones (3.39; Paton, S196). A route, not a built road, in these years (the Via Domitia and the Via Augusta came later): rated low.'),
]


def roads():
    out = []
    TR = json.load(open(os.path.join(HERE, 'med_ancient_roads.json')))['roads'] if os.path.exists(os.path.join(HERE, 'med_ancient_roads.json')) else {}
    for rid, name, cls, frm, st, basis in ROADS:
        pts = [[PLACES[s]['lon'], PLACES[s]['lat']] for s in st]
        stations = ', '.join(PLACES[s]['title'].split('/')[0] for s in st)
        t = TR.get(rid)
        if t:   # since 30 Nov 2026, evening (Morgan added zenodo.org): along Itiner-e (S198)
            ck = t['certainty_km']; tot = sum(ck.values()) or 1
            mix = ', '.join('%s %d%%' % (k.lower(), round(100 * v / tot)) for k, v in sorted(ck.items(), key=lambda x: -x[1]) if round(100 * v / tot))
            out.append(feat('MED-ROAD-' + rid, 'roads', 'road', name, {'type': 'LineString', 'coordinates': t['line']}, S_IT, 'traced', 'low', 2000,
                            basis + ' Traced along Itiner-e (S198, CC BY 4.0), the shortest way through its network from station to station (Pleiades\' places, S186: ' + stations + '); '
                            'Itiner-e rates the line it draws here ' + mix + ', and draws the network of about 150 CE, so the date is the ancient authors\'.' +
                            (' Left straight where Itiner-e has no joined way: ' + '; '.join(t['straight']) + '.' if t['straight'] else ''), cls=cls, frm=frm))
            continue
        out.append(feat('MED-ROAD-' + rid, 'roads', 'road', name, {'type': 'LineString', 'coordinates': [r6(p) for p in pts]}, S_PL, 'interpolated', 'low', 5000,
                        basis + ' Drawn straight from station to station through Pleiades\' places (S186, CC BY: ' + stations + '): '
                        'good to a few km, more between stations far apart.', cls=cls, frm=frm))
    for f in out: f['properties']['class'] = f['properties'].pop('cls')
    return out


# ---------------------------------------------------------------- sea lanes
LANES = [
    ('MESSANA-MYLAE', 'Sea lane: Messana round Cape Pelorus to Mylae', [[15.570, 38.205], [15.592, 38.225], [15.632, 38.245], [15.652, 38.262], [15.668, 38.288], [15.580, 38.314], [15.450, 38.300], [15.330, 38.272], [15.258, 38.238]],
     'Polybius 1.23 (Paton, S196): Duilius sailed from the strait to meet the Carthaginian fleet ravaging the land of Mylae. The lane keeps within sight of the coast, as fleets of '
     'oared ships did; its line is drawn, not given by the source.'),
    ('MESSANA-PACHYNUS', 'Sea lane: Messana down the east coast of Sicily to Cape Pachynus', [[15.570, 38.180], [15.530, 38.060], [15.430, 37.930], [15.330, 37.820], [15.250, 37.690],
     [15.190, 37.560], [15.170, 37.430], [15.260, 37.300], [15.330, 37.150], [15.340, 37.030], [15.270, 36.900], [15.210, 36.780], [15.180, 36.655]],
     'Polybius 1.25 (Paton, S196): before Ecnomus the Roman fleet sailed from Messana, keeping Sicily on its right, rounded Pachynus and came to Ecnomus. Drawn along the coast.'),
    ('PACHYNUS-LILYBAEUM', 'Sea lane: the south coast of Sicily, Cape Pachynus to Lilybaeum', [[15.180, 36.655], [15.060, 36.630], [14.850, 36.680], [14.620, 36.730], [14.500, 36.755], [14.380, 36.835],
     [14.280, 36.970], [14.050, 37.040], [13.900, 37.060], [13.700, 37.140], [13.520, 37.235], [13.300, 37.350], [13.080, 37.455], [12.850, 37.540], [12.700, 37.548], [12.600, 37.588], [12.500, 37.645], [12.440, 37.700], [12.395, 37.790]],
     'Polybius 1.25 to 1.27 (the fleet off Ecnomus), 1.37 (the storm off Camarina) and 1.52 to 1.54 (the convoy wrecked off Pachynus) (Paton, S196). Drawn along the coast.'),
    ('SICILY-HERMAEUM', 'Sea crossing: western Sicily to the Hermaeum (Cape Bon)', [[12.395, 37.790], [12.000, 37.570], [11.600, 37.350], [11.250, 37.160], [11.060, 37.100]],
     'Polybius 1.29 (Paton, S196): the fleet crossed from Sicily to Africa and made the Hermaeum, the headland before the Gulf of Carthage. Open sea, the shortest crossing (about 140 km): '
     'a crossing, not a lane along the coast.'),
    ('ASPIS-CARTHAGE', 'Sea lane: Aspis round the Hermaeum to Carthage', [[11.130, 36.845], [11.150, 36.950], [11.110, 37.060], [11.040, 37.110], [10.850, 37.040], [10.600, 36.950], [10.420, 36.880], [10.345, 36.850]],
     'Polybius 1.29 and 1.36 (Paton, S196): from the Hermaeum the fleet coasted to Aspis; the relief fleet of 255 met the Carthaginians off the Hermaeum. Drawn round the cape and '
     'across the gulf to Carthage.'),
]


def lanes(land_then):
    out = []
    for lid, name, pts, basis in LANES:
        L = LineString(pts)
        # the check: offshore everywhere but at the ports at either end (within 3 km of them)
        bad = [p for p in (L.interpolate(i / 200, normalized=True) for i in range(201)) if land_then.contains(p) and min(km((p.x, p.y), pts[0]), km((p.x, p.y), pts[-1])) > 3]
        if bad: print('  lane %s crosses land at %s' % (lid, [(round(p.x, 3), round(p.y, 3)) for p in bad[:5]]))
        out.append(feat('MED-LANE-' + lid, 'lanes', 'lane', name, {'type': 'LineString', 'coordinates': [r6(p) for p in pts]}, S_POLYB, 'interpolated', 'low', 5000, basis,
                        crossing=True if 'HERMAEUM' in lid else None))
    return out


# ---------------------------------------------------------------- the rows of the workbook for this reconstruction
RECON_ROW = {'recon_id': 'med-ancient', 'title': 'The Mediterranean, 264 to 146 BCE: a WarMapper reconstruction', 'label': '264-146 BCE (reconstructed)',
             'about': 'This is a WarMapper reconstruction, not a period map: no map of these years can be fitted to the ground. Its coast, rivers and lakes are today\'s (Natural Earth, '
                      'and today\'s elevation where Natural Earth has no line), corrected where an open study puts the coast or a lake of the time elsewhere: the Po and eastern Rhone '
                      'deltas, the Ebro (an estuary then), the bay north of Utica, Carthage\'s harbours, the Fucine lake. The roads follow Itiner-e\'s lines between the towns '
                      'they joined, each from its building date; and, unseen, the sea lanes the fleets\' routes follow. The relief is today\'s ground. Nothing here has been checked by a historian.',
             'file': 'data/recon/med-ancient.geojson', 'style': None, 'made': '2026-11-30', 'review_status': REVIEW,
             'notes': 'Good to about 1-2 km for the coast and the main rivers where nothing changed; 3-6 km for the corrected coasts; about 2 km for the roads, which Itiner-e mostly rates conjectured.',
             'credit': 'WarMapper reconstruction from Natural Earth (public domain), the Mapzen Terrain Tiles (USGS, Copernicus EU-DEM, NOAA), Pleiades (CC BY) and the studies named on each line'}
RECON_LAYERS = [
    ('coast', 1, 'Today\'s coast and the sea (Natural Earth 1:10m)', 'shore', S_NE, 'https://www.naturalearthdata.com/', 'Natural Earth', 'interpolated', 'medium',
     'Natural Earth 1:10m land and minor islands (public domain), cut to the sheet, islands under 0.8 km2 left out, simplified to about 300 m; the sea is the sheet less the land. '
     'Sea level was a little lower then (several decimetres at Gammarth about 200 CE: Delile, S187): below this map\'s scale on rocky coasts.'),
    ('corrections', 2, 'The coast and lakes of the time where a study places them', 'sea', S_PO, None, None, 'interpolated', 'low',
     'Each correction is its own line, with its study: the Po delta (S189, S190), the eastern Rhone delta (S188), the Ebro (S191, S192), the bay north of Utica (S187), Carthage\'s '
     'harbours from about 200 BCE (S193, S194), the Fucine lake (S195). Drawn from the points and descriptions the studies give, not traced from their maps.'),
    ('rivers', 3, 'Rivers: today\'s courses', 'stream', S_NE, 'https://www.naturalearthdata.com/', 'Natural Earth', 'interpolated', 'medium',
     'Natural Earth 1:10m rivers (public domain); the Medjerda, Isere, Arc, Trebbia, Metauro and Liri followed downhill on today\'s elevation (S185). Cut where the coast of the time lay inland.'),
    ('lakes', 4, 'Lakes: today\'s natural lakes', 'water', S_NE, 'https://www.naturalearthdata.com/', 'Natural Earth', 'interpolated', 'medium', 'Natural Earth 1:10m lakes, reservoirs left out.'),
    ('roads', 5, 'Roads of the war\'s ground, each from its building date', 'road', S_IT, 'https://doi.org/10.5281/zenodo.17122148', 'Itiner-e (Zenodo)', 'traced', 'low',
     'Traced along Itiner-e (CC BY 4.0) from station to station (Pleiades\' places, CC BY 3.0); building dates from the ancient authors as usually given, each to be checked against a second source.'),
    ('lanes', 6, 'Sea lanes along the coasts the fleets used', 'lane', S_POLYB, None, None, 'interpolated', 'low',
     'Offshore along the coasts Polybius has the fleets follow (Book 1). Not drawn on the map; a route of kind sea can follow one, and a fleet\'s route is drawn in dots.'),
]


def main():
    DEM.update(json.load(open(os.path.join(HERE, 'med_ancient_dem.json'))))
    PLACES.update(json.load(open(os.path.join(HERE, 'med_ancient_places.json')))['places'])
    land = land_today()
    cors = corrections(land)
    cut = unary_union([g for _, _, g, _, _, _ in cors])
    land_then = land.difference(cut).buffer(0)
    W = box(*SHEET)
    FE = []
    # the sea: the sheet less today's land, one feature per body of water
    sea_now = W.difference(land)
    for i, p in enumerate(sorted(polys(sea_now), key=lambda p: -p.area)):
        if p.area * 111 * 111 < 5: continue
        FE.append(feat('MED-SEA-%d' % (i + 1), 'coast', 'sea', 'The sea' if i == 0 else 'The sea (%d)' % (i + 1), poly_geom(p), S_NE, 'interpolated', 'medium', 1000,
                       'The sheet less today\'s land (Natural Earth 1:10m, S136).'))
    # the coast: today's, except where a correction moves it
    shore_now = land.boundary.difference(W.exterior.buffer(1e-6)).difference(cut.buffer(1e-4))
    big = [p for p in polys(land) if p.area * KX(p.centroid.y) * 110.9 > 3000]
    groups = {}
    for l in lines_of(linemerge(shore_now) if not isinstance(shore_now, LineString) else shore_now):
        if l.length * 111 < 0.6: continue   # a scrap left where two coasts meet (the edge of the Carthage patch)
        k = next((j for j, p in enumerate(big) if p.buffer(0.01).contains(l)), 'small')
        groups.setdefault(k, []).append(l)
    for k, ls in groups.items():
        nm = 'Today\'s coast' + (' (the small islands)' if k == 'small' else '')
        FE.append(feat('MED-COAST-%s' % (k if k == 'small' else '%02d' % (k + 1)), 'coast', 'shore', nm, {'type': 'MultiLineString', 'coordinates': [ring(l.coords) for l in ls if len(l.coords) > 1]},
                       S_NE, 'interpolated', 'medium', 1000, 'Today\'s coast (Natural Earth 1:10m land, S136, public domain), simplified to about 300 m. On rocky coasts the coast of the '
                       'time is the same at this scale; on low coasts and at river mouths not corrected here it may have lain inland (the gaps are listed in the session notes).'))
    for cid, name, g, src, prec, basis in cors:
        ps = polys(g)
        if not ps: print('  correction %s: nothing on land' % cid); continue
        FE.append(feat('MED-COR-%s' % cid, 'corrections', 'sea', name, {'type': 'MultiPolygon', 'coordinates': [poly_geom(p)['coordinates'] for p in ps]} if len(ps) > 1 else poly_geom(ps[0]),
                       src, 'interpolated', 'low', prec, basis))
        sh = unary_union([p.exterior for p in ps]).intersection(land_then.buffer(1e-4)).difference(W.exterior.buffer(1e-6))
        sl = [l for l in lines_of(linemerge(sh) if not isinstance(sh, LineString) else sh) if l.length * 111 > 0.3]
        if sl: FE.append(feat('MED-COR-%s-SHORE' % cid, 'corrections', 'shore', name + ' (its shore)', {'type': 'MultiLineString', 'coordinates': [ring(l.coords) for l in sl]},
                              src, 'interpolated', 'low', prec, basis))
        a = sum(p.area for p in ps) * KX(ps[0].centroid.y) * 110.9
        print('  correction %-6s %6.0f km2 of today\'s land was sea' % (cid, a))
    FE += harbours()
    FE += lakes()
    FE += rivers(land_then)
    FE += roads()
    FE += lanes(land_then)
    G = {'type': 'FeatureCollection', 'name': 'med-ancient', 'title': RECON_ROW['title'], 'note': 'A WarMapper reconstruction, not a period map. See pipeline/recon/med_ancient.py. [longitude, latitude].',
         'sheet': SHEET, 'features': FE}
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    json.dump(G, open(OUT, 'w'), separators=(',', ':'))
    from collections import Counter
    n = sum(len(json.dumps(f['geometry']['coordinates'])) for f in FE)
    print(OUT, '%d KB' % (os.path.getsize(OUT) // 1024), len(FE), dict(Counter(f['properties']['layer'] for f in FE)))


if __name__ == '__main__':
    main()
