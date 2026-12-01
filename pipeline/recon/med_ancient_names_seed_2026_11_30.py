"""The names on the Mediterranean reconstruction (med-ancient), from the seed list of claude/punic-wars-prompt.md as it stood on 30 Nov 2026
(Session 2). NOT the names index: Session 3 builds the Gazetteer and Name forms sheets, settles the identifications and replaces these rows.
Every place here is marked `check`; the identifications (C, P, D, A) are the seed list's, from general knowledge and one web pass.

Coordinates: Pleiades representative points (S186, CC BY 3.0) where a Pleiades place is named, else a point set by hand, marked approximate.
Ids PN-... are provisional (the gazetteer prefix of the prompt); Session 3 may renumber them.

A colony or fort founded in the wars has its first name form valid from its founding, so its label comes on with the clock (SR-31): the
player shows a place only from the start of its first dated form (Placentia and Cremona from 218 BCE, Carthago Nova from 228/227, Italica
206, Castra Cornelia 204, Aquileia 181 ...). Every such date needs a second source (listed in FOUNDED_CHECK).

  from med_ancient_names_seed_2026_11_30 import rows      ->  (gazetteer rows, name-form rows, label rows) for a playback
"""
import json, math, os

HERE = os.path.dirname(os.path.abspath(__file__))
_P = {}
def PL():
    if not _P: _P.update(json.load(open(os.path.join(HERE, 'med_ancient_places.json')))['places'])
    return _P
CERT = {'C': 'certain', 'P': 'probable', 'D': 'disputed', 'A': 'area', 'U': 'unknown'}

# id, label kind, level (0 always; 1 only when zoomed in), [(form, language, kind, valid from, valid to)], modern name, modern country, ident, Pleiades id or (lat, lon), note
SEED = [
    # Africa
    ('PN-CARTHAGO', 'town', 0, [('Carthago', 'Latin', 'main', None, None), ('Karchedon', 'Greek', 'alt', None, None), ('Qart-hadasht', 'Punic', 'alt', None, None)], 'Carthage, near Tunis', 'Tunisia', 'C', '314921', None),
    ('PN-UTICA', 'town', 0, [('Utica', 'Latin', 'main', None, None), ('Itykê', 'Greek', 'alt', None, None)], 'Utique (now inland)', 'Tunisia', 'C', '315248', 'The sea has left it about 10 km inland.'),
    ('PN-HADRUMETUM', 'town', 0, [('Hadrumetum', 'Latin', 'main', None, None)], 'Sousse', 'Tunisia', 'C', '324716', None),
    ('PN-ASPIS', 'town', 1, [('Clupea', 'Latin', 'main', None, None), ('Aspis', 'Greek', 'alt', None, None)], 'Kélibia', 'Tunisia', 'C', '314892', None),
    ('PN-TUNES', 'town', 1, [('Tunes', 'Latin', 'main', None, None)], 'Tunis', 'Tunisia', 'C', '315233', None),
    ('PN-ZAMA', 'town', 1, [('Zama Regia', 'Latin', 'main', None, None)], 'Jama, Siliana', 'Tunisia', 'D', '315267', 'The battle\'s site is unknown (Goldsworthy p. 301); the name tradition kept is Jama.'),
    ('PN-NARAGGARA', 'town', 1, [('Naraggara', 'Latin', 'main', None, None)], 'Sakiet Sidi Youssef', 'Tunisia', 'P', '315091', 'Polybius\'s manuscripts give Magaron or Margaron; Paton prints Naragara.'),
    ('PN-NEPHERIS', 'town', 1, [('Nepheris', 'Latin', 'main', None, None)], 'site uncertain, south-east of Tunis', 'Tunisia', 'D', '315094', None),
    ('PN-CASTRA-CORNELIA', 'place', 1, [('Castra Cornelia', 'Latin', 'main', '-0203-01-01', None)], 'Kalaat el-Andalous promontory, near Utica', 'Tunisia', 'P', (37.065, 10.125),
     'Scipio\'s camp of 204 BCE; the promontory is Delile\'s (S187), the point set by hand.'),
    ('PN-HERMAEUM', 'place', 0, [('Hermaeum Promontorium', 'Latin', 'main', None, None), ('Hermaia Akra', 'Greek', 'alt', None, None)], 'Cape Bon (Ras ed-Drek)', 'Tunisia', 'P', '315036', None),
    ('PN-MENINX', 'place', 1, [('Meninx', 'Latin', 'main', None, None), ('Lotophagitis', 'Greek', 'alt', None, None)], 'Djerba', 'Tunisia', 'P', '344440', 'The island of the Lotus-eaters.'),
    # Sicily and the islands
    ('PN-MESSANA', 'town', 0, [('Messana', 'Latin', 'main', None, None), ('Messene', 'Greek', 'alt', None, None), ('Zancle', 'Greek', 'earlier', None, '-0488-12-31')], 'Messina', 'Italy', 'C', '462538',
     'Renamed from Zancle about 489-488 BCE (to check; the prompt\'s "c. 288" is the Mamertines\' seizure).'),
    ('PN-MYLAE', 'town', 1, [('Mylae', 'Latin', 'main', None, None), ('Mylai', 'Greek', 'alt', None, None)], 'Milazzo', 'Italy', 'C', '462379', None),
    ('PN-TYNDARIS', 'town', 1, [('Tyndaris', 'Latin', 'main', None, None)], 'Tindari', 'Italy', 'C', '462527', None),
    ('PN-AGRIGENTUM', 'town', 0, [('Agrigentum', 'Latin', 'main', None, None), ('Akragas', 'Greek', 'alt', None, None)], 'Agrigento', 'Italy', 'C', '462086', None),
    ('PN-ECNOMUS', 'place', 1, [('Ecnomus', 'Latin', 'main', None, None), ('Eknomos', 'Greek', 'alt', None, None)], 'near Licata', 'Italy', 'P', '462191',
     'Where the Roman land force gathered (Polybius 1.25.8), not a located battlefield (Rankov, Hoyos p. 156).'),
    ('PN-HERACLEA-MINOA', 'town', 1, [('Heraclea Minoa', 'Latin', 'main', None, None)], 'Eraclea Minoa', 'Italy', 'P', '462237', 'Rankov\'s candidate for the sea battle (Hoyos p. 156).'),
    ('PN-PANORMUS', 'town', 0, [('Panormus', 'Latin', 'main', None, None), ('Panormos', 'Greek', 'alt', None, None)], 'Palermo', 'Italy', 'C', '462410', None),
    ('PN-HERCTE', 'hill', 1, [('Hercte', 'Latin', 'main', None, None), ('Heirkte', 'Greek', 'alt', None, None)], 'Monte Pellegrino, Palermo', 'Italy', 'P', '462230', 'The translator\'s note to Polybius.'),
    ('PN-LILYBAEUM', 'town', 0, [('Lilybaeum', 'Latin', 'main', None, None), ('Lilybaion', 'Greek', 'alt', None, None)], 'Marsala', 'Italy', 'C', '462281', None),
    ('PN-DREPANA', 'town', 1, [('Drepana', 'Latin', 'main', None, None)], 'Trapani', 'Italy', 'C', '462187', None),
    ('PN-ERYX', 'town', 1, [('Eryx', 'Latin', 'main', None, None)], 'Erice', 'Italy', 'C', '462201', None),
    ('PN-AEGUSA', 'place', 1, [('Aegusa', 'Latin', 'main', None, None), ('Aigousa', 'Greek', 'alt', None, None)], 'Favignana', 'Italy', 'P', '462084', None),
    ('PN-HIERA', 'place', 1, [('Hiera', 'Greek', 'main', None, None)], 'Marettimo', 'Italy', 'P', '462243', 'The Holy Isle of Polybius; the identification is to check.'),
    ('PN-PHORBANTIA', 'place', 1, [('Phorbantia', 'Greek', 'main', None, None)], 'Levanzo', 'Italy', 'P', '462428', 'Not in the seed list: added for the battle of 241, which was fought off it.'),
    ('PN-SYRACUSAE', 'town', 0, [('Syracusae', 'Latin', 'main', None, None), ('Syrakousai', 'Greek', 'alt', None, None)], 'Siracusa', 'Italy', 'C', '462503', None),
    ('PN-CAMARINA', 'town', 1, [('Camarina', 'Latin', 'main', None, None)], 'Camarina (ruins)', 'Italy', 'C', '462126', 'Not in the seed list: the storm of 255.'),
    ('PN-PACHYNUM', 'place', 1, [('Pachynum Promontorium', 'Latin', 'main', None, None)], 'Capo Passero', 'Italy', 'P', '462405', 'Not in the seed list: the sea lanes round it.'),
    ('PN-LIPARA', 'town', 1, [('Lipara', 'Latin', 'main', None, None)], 'Lipari', 'Italy', 'C', '462283', 'Not in the seed list: Cn. Scipio taken there, 260.'),
    ('PN-SULCI', 'town', 1, [('Sulci', 'Latin', 'main', None, None)], 'Sant\'Antioco, Sardinia', 'Italy', 'C', '472024', None),
    ('PN-ALALIA', 'town', 1, [('Aleria', 'Latin', 'main', None, None), ('Alalia', 'Greek', 'alt', None, None)], 'Aléria, Corsica', 'France', 'C', '611814584', 'Placed at its Roman amphitheatre (Pleiades).'),
    # Italy
    ('PN-ROMA', 'town', 0, [('Roma', 'Latin', 'main', None, None)], 'Rome', 'Italy', 'C', '423025', None),
    ('PN-CAPUA', 'town', 0, [('Capua', 'Latin', 'main', None, None)], 'Santa Maria Capua Vetere', 'Italy', 'C', '432754', None),
    ('PN-CASILINUM', 'town', 1, [('Casilinum', 'Latin', 'main', None, None)], 'Capua', 'Italy', 'C', '432763', None),
    ('PN-TARENTUM', 'town', 0, [('Tarentum', 'Latin', 'main', None, None), ('Taras', 'Greek', 'alt', None, None)], 'Taranto', 'Italy', 'C', '442810', None),
    ('PN-BRUNDISIUM', 'town', 1, [('Brundisium', 'Latin', 'main', None, None)], 'Brindisi', 'Italy', 'C', '442509', 'A Latin colony from 244 BCE (to check); the town is older.'),
    ('PN-BENEVENTUM', 'town', 1, [('Beneventum', 'Latin', 'main', None, None), ('Maleventum', 'Latin', 'earlier', None, '-0268-12-31')], 'Benevento', 'Italy', 'C', '432721', 'Renamed when the colony was founded, 268 BCE (to check).'),
    ('PN-VENUSIA', 'town', 1, [('Venusia', 'Latin', 'main', None, None)], 'Venosa', 'Italy', 'C', '442847', None),
    ('PN-CANNAE', 'town', 0, [('Cannae', 'Latin', 'main', None, None)], 'Canne della Battaglia, near Barletta', 'Italy', 'C', '442523', 'The town is certain; the field is disputed.'),
    ('PN-ARIMINUM', 'town', 0, [('Ariminum', 'Latin', 'main', None, None)], 'Rimini', 'Italy', 'C', '393379', None),
    ('PN-PLACENTIA', 'town', 0, [('Placentia', 'Latin', 'main', '-0217-05-01', None)], 'Piacenza', 'Italy', 'C', '383741', 'Founded as a colony in spring 218 BCE (Polybius 3.40; to check).'),
    ('PN-CREMONA', 'town', 1, [('Cremona', 'Latin', 'main', '-0217-05-01', None)], 'Cremona', 'Italy', 'C', '383628', 'Founded with Placentia, 218 BCE (to check).'),
    ('PN-MUTINA', 'town', 1, [('Mutina', 'Latin', 'main', None, None)], 'Modena', 'Italy', 'C', '383715', 'A Roman stronghold by 218 (Polybius 3.40); a colony from 183 (to check).'),
    ('PN-BONONIA', 'town', 1, [('Bononia', 'Latin', 'main', '-0188-01-01', None), ('Felsina', 'Etruscan', 'earlier', None, '-0189-12-31')], 'Bologna', 'Italy', 'C', '393421', 'The Latin colony of 189 BCE (to check).'),
    ('PN-PARMA', 'town', 1, [('Parma', 'Latin', 'main', '-0182-01-01', None)], 'Parma', 'Italy', 'C', '383737', 'A colony of 183 BCE (to check).'),
    ('PN-AQUILEIA', 'town', 1, [('Aquileia', 'Latin', 'main', '-0180-01-01', None)], 'Aquileia', 'Italy', 'C', '187290', 'A Latin colony of 181 BCE (to check).'),
    ('PN-LUNA', 'town', 1, [('Luna', 'Latin', 'main', '-0176-01-01', None)], 'Luni', 'Italy', 'C', '403235', 'A colony of 177 BCE (to check).'),
    ('PN-PISAURUM', 'town', 1, [('Pisaurum', 'Latin', 'main', '-0183-01-01', None)], 'Pesaro', 'Italy', 'C', '413256', 'A colony of 184 BCE (to check).'),
    ('PN-SPOLETIUM', 'town', 1, [('Spoletium', 'Latin', 'main', None, None)], 'Spoleto', 'Italy', 'C', '413320', 'A Latin colony from 241 BCE (to check); it held out against Hannibal in 217.'),
    ('PN-NEAPOLIS', 'town', 1, [('Neapolis', 'Greek', 'main', None, None)], 'Napoli', 'Italy', 'C', '433014', None),
    ('PN-RHEGIUM', 'town', 1, [('Rhegium', 'Latin', 'main', None, None), ('Rhegion', 'Greek', 'alt', None, None)], 'Reggio Calabria', 'Italy', 'C', '452416', None),
    # Spain and Gaul
    ('PN-CARTHAGO-NOVA', 'town', 0, [('Carthago Nova', 'Latin', 'main', '-0227-01-01', None), ('Qart-hadasht', 'Punic', 'alt', '-0227-01-01', None)], 'Cartagena', 'Spain', 'C', '265849',
     'Founded by Hasdrubal, 228 or 227 BCE (Polybius 2.13; to check).'),
    ('PN-SAGUNTUM', 'town', 0, [('Saguntum', 'Latin', 'main', None, None), ('Arse', 'Iberian', 'alt', None, None)], 'Sagunto', 'Spain', 'C', '266021', None),
    ('PN-GADES', 'town', 0, [('Gades', 'Latin', 'main', None, None), ('Gadir', 'Punic', 'alt', None, None), ('Gadeira', 'Greek', 'alt', None, None)], 'Cádiz', 'Spain', 'C', '256177', None),
    ('PN-DERTOSA', 'town', 1, [('Dertosa', 'Latin', 'main', None, None)], 'Tortosa', 'Spain', 'C', '246369', None),
    ('PN-TARRACO', 'town', 0, [('Tarraco', 'Latin', 'main', None, None)], 'Tarragona', 'Spain', 'C', '246349', 'The Scipios\' base from 218 BCE; an Iberian town before.'),
    ('PN-EMPORIAE', 'town', 1, [('Emporiae', 'Latin', 'main', None, None), ('Emporion', 'Greek', 'alt', None, None)], 'Empúries', 'Spain', 'C', '246382', None),
    ('PN-NARBO', 'town', 1, [('Narbo', 'Latin', 'main', None, None)], 'Narbonne', 'France', 'C', '246347', 'A Celtic town in Polybius; the Roman colony is of 118 BCE.'),
    ('PN-MASSALIA', 'town', 0, [('Massilia', 'Latin', 'main', None, None), ('Massalia', 'Greek', 'alt', None, None)], 'Marseille', 'France', 'C', '148127', None),
    ('PN-ITALICA', 'town', 1, [('Italica', 'Latin', 'main', '-0205-01-01', None)], 'Santiponce, near Seville', 'Spain', 'C', '256231', 'Settled by Scipio for his wounded after Ilipa, 206 BCE (Appian, Iberica 38; to check).'),
    ('PN-ILIPA', 'town', 1, [('Ilipa', 'Latin', 'main', None, None)], 'Alcalá del Río', 'Spain', 'D', '256222', 'The town is probable; the field is argued.'),
    ('PN-BAECULA', 'town', 1, [('Baecula', 'Latin', 'main', None, None)], 'near Bailén (argued)', 'Spain', 'D', '265814', None),
    ('PN-CASTULO', 'town', 1, [('Castulo', 'Latin', 'main', None, None)], 'Cástulo, near Linares', 'Spain', 'C', '265855', None),
    ('PN-CORDUBA', 'town', 1, [('Corduba', 'Latin', 'main', '-0168-01-01', None)], 'Córdoba', 'Spain', 'C', '256128', 'The Roman foundation, 169 or 152 BCE (to check); a Turdetanian town nearby before.'),
    ('PN-CARTEIA', 'town', 1, [('Carteia', 'Latin', 'main', None, None)], 'San Roque, near Algeciras', 'Spain', 'C', '256063', 'A Latin colony from 171 BCE (to check); the town is older.'),
]
# rivers and lakes (label kind water): id, form, modern, country, river feature id in med-ancient, (lat, lon) near where the name goes, Pleiades id
WATERS = [
    ('PN-PADUS', 'Padus', 'Po', 'Italy', 'MED-RIV-PO', (45.07, 10.6), '393469'), ('PN-TREBIA', 'Trebia', 'Trebbia', 'Italy', 'MED-RIV-TREBBIA', (44.85, 9.52), '383802'),
    ('PN-TICINUS', 'Ticinus', 'Ticino', 'Italy', 'MED-RIV-TICINO', (45.35, 8.85), None), ('PN-RHODANUS', 'Rhodanus', 'Rhône', 'France', 'MED-RIV-RHÔNE', (44.35, 4.72), '148168'),
    ('PN-DRUENTIA', 'Druentia', 'Durance', 'France', 'MED-RIV-DURANCE', (43.85, 5.6), '148069'), ('PN-ISARA', 'Isara', 'Isère', 'France', 'MED-RIV-ISERE', (45.2, 5.6), '167793'),
    ('PN-IBERUS', 'Iberus', 'Ebro', 'Spain', 'MED-RIV-EBRO', (41.6, -0.6), '246418'), ('PN-BAETIS', 'Baetis', 'Guadalquivir', 'Spain', 'MED-RIV-GUADALQUIVIR', (37.75, -4.6), None),
    ('PN-TAGUS', 'Tagus', 'Tajo', 'Spain', 'MED-RIV-TAJO', (39.9, -4.3), None), ('PN-BAGRADAS', 'Bagradas', 'Medjerda', 'Tunisia', 'MED-RIV-MEDJERDA', (36.62, 9.35), '314899'),
    ('PN-AUFIDUS', 'Aufidus', 'Ofanto', 'Italy', 'MED-RIV-OFANTO', (41.1, 15.75), '442485'), ('PN-METAURUS', 'Metaurus', 'Metauro', 'Italy', 'MED-RIV-METAURO', (43.72, 12.75), '413199'),
    ('PN-TIBERIS', 'Tiberis', 'Tevere', 'Italy', 'MED-RIV-TEVERE', (42.5, 12.4), '423080'), ('PN-ARNUS', 'Arnus', 'Arno', 'Italy', 'MED-RIV-ARNO', (43.72, 10.95), '403181'),
    ('PN-VOLTURNUS', 'Volturnus', 'Volturno', 'Italy', 'MED-RIV-VOLTURNO', (41.2, 14.3), '433211'), ('PN-LIRIS', 'Liris', 'Liri', 'Italy', 'MED-RIV-LIRI', (41.5, 13.62), '432910'),
]
LAKES = [('PN-TRASIMENUS', 'Lacus Trasumennus', 'Lago Trasimeno', 'Italy', (43.14, 12.10), '413347', 'C', 'The lake is certain; the defile of 217 is disputed.'),
         ('PN-FUCINUS', 'Lacus Fucinus', 'Piana del Fucino (drained 1875-78)', 'Italy', (41.99, 13.56), None, 'C', None)]
# regions and seas (label kind area): approximate points for the name; no boundary is drawn
AREAS = [
    ('PN-R-AFRICA', 'Africa', 'northern Tunisia', 'Tunisia', (36.1, 9.9), 'Carthage\'s own territory; a Roman province only from 146 BCE.'),
    ('PN-R-NUMIDIA', 'Numidia', 'north-east Algeria and part of Tunisia', 'Algeria', (35.9, 7.2), None),
    ('PN-R-SICILIA', 'Sicilia', 'Sicily', 'Italy', (37.55, 14.2), 'Rome\'s first province from 241 BCE.'),
    ('PN-R-SARDINIA', 'Sardinia', 'Sardinia', 'Italy', (40.1, 9.0), None), ('PN-R-CORSICA', 'Corsica', 'Corsica', 'France', (42.15, 9.1), None),
    ('PN-R-HISPANIA', 'Hispania', 'Spain and Portugal', 'Spain', (39.6, -3.6), None), ('PN-R-GALLIA', 'Gallia', 'southern France', 'France', (44.7, 3.3), None),
    ('PN-R-GALLIA-CIS', 'Gallia Cisalpina', 'the Po valley', 'Italy', (45.35, 10.2), None), ('PN-R-ETRURIA', 'Etruria', 'Tuscany and northern Lazio', 'Italy', (43.05, 11.4), None),
    ('PN-R-LATIUM', 'Latium', 'southern Lazio', 'Italy', (41.7, 13.1), None), ('PN-R-CAMPANIA', 'Campania', 'Campania', 'Italy', (40.95, 14.6), None),
    ('PN-R-SAMNIUM', 'Samnium', 'Molise and inland Campania', 'Italy', (41.55, 14.55), None), ('PN-R-APULIA', 'Apulia', 'Puglia', 'Italy', (41.25, 15.95), None),
    ('PN-R-BRUTTIUM', 'Bruttium', 'Calabria', 'Italy', (39.15, 16.4), None),
    ('PN-S-TYRRHENUM', 'Mare Tyrrhenum', 'Tyrrhenian Sea', None, (39.9, 12.2), None), ('PN-S-HADRIATICUM', 'Mare Hadriaticum', 'Adriatic Sea', None, (43.2, 14.7), None),
    ('PN-S-IONIUM', 'Mare Ionium', 'Ionian Sea', None, (37.9, 18.6), None), ('PN-S-AFRICUM', 'Mare Africum', 'Strait of Sicily', None, (36.7, 12.9), None),
    ('PN-S-IBERICUM', 'Mare Ibericum', 'Balearic Sea', None, (39.9, 2.0), None), ('PN-S-SARDOUM', 'Mare Sardoum', 'Sea of Sardinia', None, (39.6, 6.5), None),
]
LEFT_OUT = ['Zeugitana and Byzacium: names of later Roman Africa (Zeugitana is late imperial), not of 264-146 BCE; left off the map, for Session 3.',
            'Margaron, Adys, Akra Leuke: no point to place (sites unknown); in the index only.',
            'The states (Carthage, the Roman Republic, Syracuse, Numidia, Macedon): areas without boundaries, for the regions of SR-49, not labels.',
            'The Alpine pass and "the Island": disputed; daggers in the playbacks (SR-48), not names on the base.']


def at(p):
    if isinstance(p, tuple): return p, True
    q = PL()[p]; return (q['lat'], q['lon']), False


def angle_on(recon, fid, near):
    """A river's name follows the river: the point of feature `fid` nearest `near`, and the river's direction there (degrees, screen)."""
    f = [x for x in recon['features'] if x['properties']['id'] == fid]
    if not f: return near, 0
    g = f[0]['geometry']; ls = [g['coordinates']] if g['type'] == 'LineString' else g['coordinates']
    k = math.cos(math.radians(near[0])); best = None
    for l in ls:
        for a, b in zip(l, l[1:]):
            m = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2]; d = math.hypot((m[0] - near[1]) * k, m[1] - near[0])
            if best is None or d < best[0]: best = (d, m, a, b)
    _, m, a, b = best
    ang = -math.degrees(math.atan2(b[1] - a[1], (b[0] - a[0]) * k))
    if ang > 90: ang -= 180
    if ang < -90: ang += 180
    return (m[1], m[0]), round(ang)


def rows(recon, playback_id, recon_id='med-ancient', source='S186'):
    G, N, L = [], [], []
    def gaz(pid, kind, ll, prec, ident, modern, country, note, pl):
        G.append({'place_id': pid, 'kind': kind, 'lat': round(ll[0], 5), 'lon': round(ll[1], 5), 'precision_m': prec, 'ident_status': CERT[ident], 'modern_name': modern,
                  'modern_country': country, 'modern_admin': None, 'modern_note': note, 'pleiades_id': pl, 'source_ids': source, 'review_status': 'check'})
    for pid, kind, lvl, forms, modern, country, ident, p, note in SEED:
        ll, approx = at(p)
        gaz(pid, {'town': 'city', 'place': 'cape', 'hill': 'mountain'}[kind], ll, 3000 if approx else 1000, ident, modern, country, note, None if approx else p)
        for f in forms: N.append({'place_id': pid, 'name': f[0], 'language': f[1], 'kind': f[2], 'valid_from': f[3], 'valid_to': f[4], 'source_ids': source})
        L.append({'playback_id': playback_id, 'text': forms[0][0], 'other_name': None, 'lat': round(ll[0], 5), 'lon': round(ll[1], 5), 'angle': None, 'level': lvl, 'kind': kind,
                  'show': 'recon', 'approximate': 'yes' if approx else None, 'recon': recon_id, 'place_id': pid})
    for pid, form, modern, country, fid, near, pl in WATERS:
        ll, ang = angle_on(recon, fid, near)
        gaz(pid, 'river', ll, 2000, 'C', modern, country, None, pl)
        N.append({'place_id': pid, 'name': form, 'language': 'Latin', 'kind': 'main', 'valid_from': None, 'valid_to': None, 'source_ids': source})
        L.append({'playback_id': playback_id, 'text': form, 'other_name': None, 'lat': round(ll[0], 5), 'lon': round(ll[1], 5), 'angle': ang, 'level': 0, 'kind': 'water',
                  'show': 'recon', 'approximate': None, 'recon': recon_id, 'place_id': pid})
    for pid, form, modern, country, ll, pl, ident, note in LAKES:
        gaz(pid, 'lake', ll, 2000, ident, modern, country, note, pl)
        N.append({'place_id': pid, 'name': form, 'language': 'Latin', 'kind': 'main', 'valid_from': None, 'valid_to': None, 'source_ids': source})
        L.append({'playback_id': playback_id, 'text': form, 'other_name': None, 'lat': ll[0], 'lon': ll[1], 'angle': 0, 'level': 1, 'kind': 'water', 'show': 'recon', 'approximate': None,
                  'recon': recon_id, 'place_id': pid})
    for pid, form, modern, country, ll, note in AREAS:
        gaz(pid, 'region' if pid.startswith('PN-R') else 'sea', ll, 50000, 'A', modern, country, note, None)
        N.append({'place_id': pid, 'name': form, 'language': 'Latin', 'kind': 'main', 'valid_from': None, 'valid_to': None, 'source_ids': source})
        L.append({'playback_id': playback_id, 'text': form, 'other_name': None, 'lat': ll[0], 'lon': ll[1], 'angle': None, 'level': 0, 'kind': 'area', 'show': 'recon',
                  'approximate': 'yes', 'recon': recon_id, 'place_id': pid})
    return G, N, L


PLEIADES_IDS = sorted({p for *_, p, _n in SEED if isinstance(p, str)} | {w[6] for w in WATERS if w[6]} | {l[5] for l in LAKES if l[5]})
