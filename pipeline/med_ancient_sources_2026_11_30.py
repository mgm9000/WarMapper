"""Sources of the Mediterranean reconstruction (med-ancient), added to the Sources sheet of "Sources and notes.xlsx" (Session 2 of
claude/punic-wars-prompt.md, 30 Nov 2026). Runs once: a source already there is left as it is.

  python3 pipeline/med_ancient_sources_2026_11_30.py      then python3 tools/export_battles.py (the CSV copies)

What was read of each is in its notes: for most of the studies, the abstract or the summary only, which is enough for a line rated low and
not for more. Polybius (Paton) is added here as S196 because the sea lanes cite him; the load sessions cite the same row.
"""
import os
import openpyxl

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BOOK = os.path.join(ROOT, 'data', 'WarMapper battle data', 'Sources and notes.xlsx')
D = '2026-11-30'
U = 'med-ancient (the Mediterranean reconstruction, Punic Wars)'
ROWS = [
    ('S185', 'Terrain Tiles on AWS (Terrarium encoding)', 'Mapzen, a Linux Foundation project; from USGS SRTM and GMTED2010, Copernicus EU-DEM, NOAA ETOPO1 and others',
     'accessed 2026-11-30', 'Elevation data (tiles)', 'Terrain Tiles was accessed on 30 Nov 2026 from https://registry.opendata.aws/terrain-tiles',
     'https://registry.opendata.aws/terrain-tiles', 'Open data, attribution required (github.com/tilezen/joerd docs/attribution.md): SRTM and GMTED2010 courtesy of the U.S. Geological '
     'Survey; Europe produced using Copernicus data and information funded by the European Union (EU-DEM); ETOPO1 from NOAA.',
     'The same tiles every WarMapper relief is shaded from. Used here to follow six rivers Natural Earth does not carry (Medjerda, Isere, Arc, Trebbia, Metauro, Liri) and the Fucine '
     'lake bed below 661 m (pipeline/recon/med_ancient_dem_2026_11_30.py).', 'dataset', 'open (attribution)', 'yes, with the credit (lines derived from it)', 'registry.opendata.aws'),
    ('S186', 'Pleiades: a gazetteer of past places', 'Pleiades contributors (Institute for the Study of the Ancient World, NYU; Ancient World Mapping Center)', 'GIS data of 2026-11-30',
     'Gazetteer (dataset)', 'Pleiades, pleiades.stoa.org; GIS data from github.com/isawnyu/pleiades.datasets (data/gis), downloaded 30 Nov 2026', 'https://pleiades.stoa.org/',
     'CC BY 3.0 ("Sharing and remixing permitted under terms of the Creative Commons Attribution 3.0 License"). Some of its points came to Pleiades from other projects (Barrington Atlas, '
     'DARMC, OpenStreetMap); Pleiades publishes them under CC BY.',
     'The representative points of 124 places (pipeline/recon/med_ancient_places.json): road stations, Carthage\'s two harbours, and the names on the map (seed list, all to check).',
     'dataset', 'open (CC BY)', 'yes, with the credit', 'pleiades.stoa.org'),
    ('S187', 'The Geoarchaeology of Utica, Tunisia: The Paleogeography of the Mejerda Delta and Hypotheses Concerning the Location of the Ancient Harbor',
     'H. Delile, A. Abichou, A. Gadhoum, J.-P. Goiran, E. Pleuger, J.-Y. Monchambert, A. Wilson, E. Fentress, J. Quinn, I. Ben Jerbania, F. Ghozzi', '2015', 'Modern scholarly study (geoarchaeology)',
     'Geoarchaeology 30 (2015), 291-306, doi 10.1002/gea.21514; open copy HAL halshs-01166837', 'https://halshs.archives-ouvertes.fr/halshs-01166837',
     'In copyright (open-access copy): cite, facts only.', 'Read 30 Nov 2026 (the text, through a reader; the maps not seen): the bay silted earlier than thought, probably before the end of the Punic period; '
     'the coast then in the delta\'s northern part, reached from Utica\'s north-west by a corridor; the ground between Utica and Kalaat el-Andalous too high for a Punic shore; Punic-Roman '
     'sea level several decimetres lower.', 'study', 'in copyright', 'no: cite', 'halshs.archives-ouvertes.fr'),
    ('S188', 'Evolution of the Rhone delta plain in the Holocene (title and pages to check)', 'C. Vella, T.-J. Fleury, G. Raccasi, M. Provansal, F. Sabatier, M. Bourcier', '2005',
     'Modern scholarly study (geomorphology)', 'Marine Geology 222-223 (2005) (to check)', 'https://ancientportsantiques.com/wp-content/uploads/Documents/PLACES/France/Camargue/Camargue-Vella&Provansal2005.pdf',
     'In copyright: cite, facts only.', 'Read 30 Nov 2026 through a reader: the dated beach ridges (Pont Clapet, Roman period, about 43.46 N 4.90 E; Cabane Rouge, 8th century BCE, about 43.46 N '
     '4.66 E; the Saint-Ferreol ridge about 500 m inland of today\'s coast). The online copy\'s title page was not read: the citation is to check.', 'study', 'in copyright', 'no: cite', 'ancientportsantiques.com'),
    ('S189', 'Chrono-spatial modelling of deltaic progradation: timing the evolution of the Po delta Spina lobe (ca. 750 BCE-700 CE)',
     'J. Juncker, F. Salomon, A. Gaucci, P. Mozzi, E. Zampieri, S. Ladouce-Godier and others', '2026', 'Modern scholarly study (geomorphology)',
     'Quaternary Science Reviews 388 (2026), 110057, doi 10.1016/j.quascirev.2026.110057', 'https://doi.org/10.1016/j.quascirev.2026.110057', 'In copyright: cite, facts only.',
     'Abstract only (30 Nov 2026): 176 dated beach ridges of the Spina lobe; progradation faster from the early Roman period.', 'study', 'in copyright', 'no: cite', 'doi.org'),
    ('S190', 'Physical Processes and Human Activities in the Evolution of the Po Delta, Italy', 'C. Cencini', '1998', 'Modern scholarly study (geography)',
     'Journal of Coastal Research 14 (1998), 774-793', 'https://journals.flvc.org/jcr/article/download/80667/77850/91309', 'In copyright: cite, facts only.',
     'Abstract and opening only (30 Nov 2026): several historical deltas; the ancient delta larger in area than the modern one.', 'study', 'in copyright', 'no: cite', 'journals.flvc.org'),
    ('S191', 'The Holocene evolution of the Ebre delta, Catalonia, Spain', 'A. Canicio and C. Ibanez', '1999', 'Modern scholarly study (geomorphology)',
     'Acta Geographica Sinica (1999)', 'https://www.geog.com.cn/EN/abstract/article/0375-5444/21239', 'In copyright: cite, facts only.',
     'Abstract only (30 Nov 2026): the delta formed mostly since the Middle Ages; in Roman times it was an estuary.', 'study', 'in copyright', 'no: cite', 'geog.com.cn'),
    ('S192', 'Large-scale coastal and fluvial models constrain the late Holocene evolution of the Ebro Delta', 'J. H. Nienhuis, A. D. Ashton, A. J. Kettner, L. Giosan', '2017',
     'Modern scholarly study (geomorphology)', 'Earth Surface Dynamics 5 (2017), 585-, doi 10.5194/esurf-5-585-2017', 'https://esurf.copernicus.org/articles/5/585/2017/',
     'CC BY 4.0 (open access).', 'Abstract only (30 Nov 2026): fast progradation from about 2100 BP; most of the delta grew in the last 2000 years.', 'study', 'open (CC BY)', 'yes, with the credit', 'esurf.copernicus.org'),
    ('S193', 'Excavations at Carthage 1977-8. Fourth Interim Report', 'H. Hurst', '1979', 'Excavation report', 'Antiquaries Journal (1979) (volume and pages to check)',
     'https://www.cambridge.org/core/journals/antiquaries-journal/article/abs/excavations-at-carthage-19778-fourth-interim-report1/0CE50F90B3D6B5382B01A8D76A55DB63', 'In copyright: cite, facts only.',
     'Summary only (30 Nov 2026): the island and the circular harbour were made with the stone ship-sheds, late 3rd or early 2nd century BCE.', 'report', 'in copyright', 'no: cite', 'cambridge.org'),
    ('S194', 'The Carthaginians, chapter "Cityscape: Carthage"', 'D. Hoyos', '2010', 'Modern scholarly secondary', 'D. Hoyos, The Carthaginians (London: Routledge, 2010)',
     'https://www.taylorfrancis.com/chapters/mono/10.4324/9780203851326-15/cityscape-carthage-dexter-hoyos', 'In copyright: cite by page, facts only.',
     'Chapter summary only (30 Nov 2026): the enclosed ports built at the north end of the old lagoon in the late 3rd or early 2nd century; before them a channel of nearly a kilometre.', 'book', 'in copyright', 'no: cite', 'taylorfrancis.com'),
    ('S195', 'Roman regulation and modern drainage of the Fucino, a karst lake in Abruzzo (Central Italy) (authors to check)', 'to check', '1995', 'Modern scholarly study (karst geology)',
     'Karstologia 26 (1995), doi 10.3406/karst.1995.2353', 'https://isidore.science/document/10.3406/karst.1995.2353', 'In copyright: cite, facts only.',
     'Abstract only (30 Nov 2026): the closed basin of Lake Fucino at about +660 m; Claudius\'s tunnel of 5,640 m; the lake drained in the 19th century.', 'study', 'in copyright', 'no: cite', 'isidore.science'),
    ('S196', 'Polybius, The Histories, trans. W. R. Paton', 'Polybius; W. R. Paton (translator)', 'c. 150 BCE; translation 1922-1927', 'Ancient author (translation)',
     'Polybius, The Histories, trans. W. R. Paton (Loeb Classical Library, 1922-1927); Morgan\'s copy: The Complete Histories (Digireads, 2010), which prints no chapter numbers',
     'https://penelope.uchicago.edu/Thayer/E/Roman/Texts/Polybius/home.html', 'Public domain (the Paton translation). Morgan\'s Digireads file came from a shadow library: cite only, never in the repository or the Project.',
     'Book 1 read in full, Book 3 in part (claude/punic-wars-source-notes.md). Chapter numbers in the lane notes (1.23, 1.25, 1.29, 1.36, 1.37, 1.52-54; 3.39) are to be confirmed on LacusCurtius or Perseus.',
     'ancient author', 'public domain', 'yes (the Paton text)', 'penelope.uchicago.edu'),
    ('S197', 'Environmental evolution of the Marsala Sound, Sicily, during the last 6000 years', 'D. Basso, M. P. Bernasconi, E. Robba, S. Marozzo', '2008', 'Modern scholarly study (geology)',
     'Journal of Coastal Research 24 (2008), 177-197, doi 10.2112/05-0619.1', 'https://boa.unimib.it/handle/10281/1569', 'In copyright: cite, facts only.',
     'Abstract only (30 Nov 2026): no sign that the sound emerged in the last 6000 years; a Phoenician road to Motya, now submerged; channels cut Isola Grande into islets. Cited for leaving the coast as today\'s.',
     'study', 'in copyright', 'no: cite', 'boa.unimib.it'),
    ('S198', 'A High-Resolution Dataset of Roads of the Roman Empire: Itiner-e static version 2024', 'P. de Soto, A. Pazout, T. Brughmans, P. Vahlstrup and others', '2025',
     'Dataset (Roman roads)', 'de Soto, P. et al. (2025), Itiner-e static version 2024, Zenodo, doi 10.5281/zenodo.17122148; described in Scientific Data 12, 1731 (2025)',
     'https://doi.org/10.5281/zenodo.17122148', 'CC BY 4.0 (Creative Commons Attribution 4.0 International): credit the authors.',
     'Downloaded 30 Nov 2026 (itinere_roads.geojson, 78.1 MB; not kept in the repo). The roads of the war\'s ground traced along it, station to station '
     '(pipeline/recon/med_ancient_roads_itinere_2026_11_30.py). Itiner-e draws the network of about 150 CE and rates most segments conjectured; it gives no building dates.',
     'dataset', 'open (CC BY)', 'yes, with the credit', 'zenodo.org'),
]


def main():
    wb = openpyxl.load_workbook(BOOK); ws = wb['Sources']
    hdr = [c.value for c in ws[1]]; have = {ws.cell(r, 1).value for r in range(2, ws.max_row + 1)}
    n = 0
    for sid, title, author, date, typ, cit, url, rights, notes, kind, rst, host, site in ROWS:
        if sid in have: continue
        row = {'source_id': sid, 'title': title, 'author': author, 'date': date, 'type': typ, 'citation': cit, 'page verified?': 'n/a', 'url': url, 'rights': rights, 'notes': notes,
               'used_for': U, 'kind': kind, 'war': 'PUN', 'rights_status': rst, 'may_host': host, 'rights_checked': D, 'site': site}
        ws.append([row.get(h) for h in hdr]); n += 1
    wb.save(BOOK); print('%d sources added' % n)


if __name__ == '__main__':
    main()
