"""3 Dec 2026, P-4 (Opus): the check of section 3a against the on-the-page authors, and the 1897 plan of Carthage (W-02, W-03).

Section 3a (pw3-war-declared) was placed and loaded in Session 13 step 2 (pull request 117). P-4 read Appian, Libyca 74-114 (White, Loeb,
in Morgan's copy), Zonaras 9.26-30 (Cary's Loeb on LacusCurtius), Polybius 36.3-6 (Paton on LacusCurtius), Goldsworthy pp. 343-349 and the
Hoyos Companion, and checked every 3a position row against them. Most rows hold. These are put right here:

  A1  T3a-MA-11 and PWE-116 gave Manilius's foragers 4,000 horse. Appian 100 has 2,000: White prints "10,000 foot and 2000 horse", and the
      Greek has dischiliois. Session 13 step 2 had "corrected" the list's 2,000 to 4,000; that correction was itself the slip.
  A2  T3a-MA-13 (the fort on the shore, Appian 100-101) stood at 36.917, 10.290: on the line of Megara's west wall as the siege's sketch
      draws it, so inside the city the fort was built against. It moves 1.3 km to the open coast just outside the wall's north-west
      corner (36.927, 10.282), still the nearest open sea to Manilius's camp on the regional map 3a is drawn on (the Sebkha er-Riana is
      land there; PWG-33). Its two routes follow. Still inferred, low, 4 km. The other place it might have been, the Sebkha's shore at
      the north end of the isthmus, is named in the row.
  A3  Polybius 36.5.8 has the hostages handed over at Lilybaeum "through the consuls". So the consuls were at Lilybaeum: T3a-MA-01 and
      T3a-CE-01 (each consul's command) become stated, medium, citing Polybius. T3a-FL-01 (the fleet) gets the citation and stays
      inferred: Polybius names the consuls there, not the ships.
  A4  T3a-SC-02 (Scipio at Utica the evening the news came) was stated, medium on Pleiades alone (S186), against the rule. Appian 114
      and Goldsworthy p. 348 both put him at Utica that evening: they are now its sources. T3a-SC-04 and T3a-BI-01 also cited only
      Pleiades: Appian (114; 111) and Goldsworthy (p. 346) added; both stay inferred, low.
  A5  T3a-MA-21 (Manilius at Utica, stated): the page is given, Zonaras 9.27, Loeb vol. II p. 381 ("went to Utica and remained quiet").
  A6  T3a-HA-06 (Hasdrubal into the city, autumn 148) follows Goldsworthy p. 346 (he took the command in the city). The note now says that
      Appian 114 and Zonaras (Loeb pp. 391-393) both have him come in from the country only in spring 147, when Mancinus was on the wall.
      Lazenby wrote nothing on the Third War, so by the rule of 2 Dec the sheet follows Goldsworthy; nothing moves.
  A7  T3a-HA-07: Appian 114 and Goldsworthy p. 348 have the Carthaginians come out and fortify the camp, and Hasdrubal and Bithya join
      them there with 6,000 foot and about 1,000 horse. The row's words now say so.

The 1897 plan (W-03, PWG-36). Harvard's georeferenced copy of the French army's archaeological map of Carthage (Bordy, Delattre, Dolot,
Gauckler; 1:5,000; Harvard Map Collection, layer harvard-g8254-c3-1895-c3) was read: the layer's own record says "For educational,
non-commercial use only"; Harvard Library's policy on reproductions of US public-domain works waives copyright and asks for a citation.
WarMapper is a free educational guide, so both are met. The GeoTIFF Morgan downloaded (17,285,183 bytes, sha256 d7ea4886...) is already
fitted, in Web Mercator at 0.6 m a pixel; it is cropped to its frame, halved to 1.2 m a pixel and cut into four pictures, each placed by
the GeoTIFF's own georeference. Checked at four places with precise coordinates on Wikidata (CC0): 8 to 28 m, median 14 m (Harvard's
own figure: RMS 8 m). It is added to the siege as a map kept off the Type of map menu, so the map details (the i button) offer it under
"Other maps of this ground" with a link to Harvard's record. New source S234 (the id Session 13 reserved for it).

Falbe's plan (W-03). Session 13 named the Commons set btv1b8495511m; that holds Falbe's plates II to VI. The plan itself (plate I, BnF
btv1b530984294, public domain) was fetched from Commons on Morgan's Mac and fitted by a turn, uniform scale and shift on seven places it
shares with the 1897 survey or a precise modern point: RMS 35 m, at 1.359 m a pixel, Falbe's own 1:16,000. New source S238. It is added
to the siege beside the 1897 map, also kept off the menu. PWG-36 closes.

The pictures are made by pipeline/georef/carthage_bordy_1897_2026_12_03.py and carthage_falbe_1833_2026_12_03.py and sit beside the
siege's battle file.

Run after every script of 2 Dec. Safe to run again.
"""
import json
import os

import openpyxl

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, 'data', 'WarMapper battle data')
PW = os.path.join(DATA, 'Punic Wars.xlsx')
SN = os.path.join(DATA, 'Sources and notes.xlsx')
WHO = 'P-4 (Opus), 3 Dec 2026'
WP = 'waypoints (lat, lon; ...)'
PIECES = os.path.join(ROOT, 'pipeline', 'georef', 'carthage_bordy_1897_pieces.json')


class Sheet:
    def __init__(self, wb, name, key):
        self.ws = wb[name]
        self.col = {c.value: i + 1 for i, c in enumerate(self.ws[1]) if c.value}
        keys = key if isinstance(key, tuple) else (key,)
        self.key = keys
        self.rows = {}
        for r in range(2, self.ws.max_row + 1):
            k = tuple(self.ws.cell(r, self.col[c]).value for c in keys)
            if any(x is not None for x in k):
                self.rows.setdefault(k if isinstance(key, tuple) else k[0], r)

    def get(self, k, c):
        assert k in self.rows, 'no row %s' % (k,)
        return self.ws.cell(self.rows[k], self.col[c]).value or ''

    def put(self, k, **vals):
        assert k in self.rows, 'no row %s' % (k,)
        for c, v in vals.items():
            c = WP if c == 'waypoints' else c
            assert c in self.col, 'no column %s' % c
            self.ws.cell(self.rows[k], self.col[c]).value = v

    def note(self, k, text, marker, c='notes', sep=' '):
        v = str(self.get(k, c))
        if marker not in v:
            self.put(k, **{c: (v.strip() + sep if v.strip() else '') + text})

    def swap(self, k, c, old, new):
        v = str(self.get(k, c))
        if old in v:
            self.put(k, **{c: v.replace(old, new)})

    def add(self, k, **vals):
        """Append a row keyed k (a tuple for a two-part key) unless it is there; then set its values."""
        if k not in self.rows:
            r = self.ws.max_row + 1
            for c, v in zip(self.key, k if isinstance(k, tuple) else (k,)):
                self.ws.cell(r, self.col[c]).value = v
            self.rows[k] = r
        self.put(k, **vals)


def add_id(cell, *sids):
    ids = [x.strip() for x in str(cell or '').split(';') if x.strip()]
    for s in sids:
        if s not in ids:
            ids.append(s)
    return '; '.join(ids)


def positions(wb):
    P = Sheet(wb, 'Positions', 'pos_id')
    R = Sheet(wb, 'Routes', 'route_id')
    E = Sheet(wb, 'Events', 'event_id')

    # A1: 2,000 horse, not 4,000 (Appian 100)
    P.swap('T3a-MA-11', 'activity', '10,000 foot and 4,000 horse', '10,000 foot and 2,000 horse')
    P.put('T3a-MA-11', source_pages='Appian 100')
    P.note('T3a-MA-11', 'P-4, 3 Dec 2026: Appian 100 gives 2,000 horse (White; the Greek has dischiliois), not 4,000.', 'dischiliois',
           c='reviewer_notes')
    E.swap('PWE-116', 'summary', '10,000 foot and 4,000 horse', '10,000 foot and 2,000 horse')
    E.note('PWE-116', 'P-4, 3 Dec 2026: the horse corrected to 2,000 (Appian 100; the Greek has dischiliois).', 'dischiliois')

    # A2: the shore fort, outside the wall
    P.put('T3a-MA-13', lat=36.927, lon=10.282, coord_precision_m=4000,
          place_description="Manilius's fort on the shore (not located): drawn on the open coast just outside Megara's wall",
          coordinate_basis=("Manilius's fort on the shore where his supply ships came in (Appian 100-101; Goldsworthy p. 344); not located. "
                            "Drawn on the open coast just outside the north-west corner of Megara's wall as the siege's sketch draws it, "
                            "the nearest open sea to his camp on the regional map 3a is drawn on. If the Sebkha er-Riana was open water "
                            "(not known: PWG-33), the fort may rather have stood on its shore at the north end of the isthmus, about "
                            "36.884, 10.252"),
          source_pages='Appian 100-101; Goldsworthy p. 344')
    P.note('T3a-MA-13', ('P-4, 3 Dec 2026: moved 1.3 km from 36.917, 10.290, which lay on the line of Megara\'s west wall in the '
                         'siege\'s sketch (carthage-146, CAR-WALL-SEA at 10.2897 E), so inside the city the fort was built against.'),
           'line of Megara', c='reviewer_notes')
    R.put('RPW-T3a-MA-13', waypoints='36.86500, 10.23800; 36.92700, 10.28200')
    R.put('RPW-T3a-MA-14', waypoints='36.92700, 10.28200; 36.86500, 10.23800')

    # A3: the consuls at Lilybaeum (Polybius 36.5.8)
    for pid, what in (('T3a-MA-01', 'Manilius'), ('T3a-CE-01', 'Censorinus')):
        P.put(pid, position_method='stated', overall_confidence='medium', coordinate_confidence='medium', coord_source='modern_map',
              source_ids=add_id(P.get(pid, 'source_ids'), 'S196'), source_pages='Polybius 36.5.8 (Loeb); Appian 76-77')
        P.put(pid, activity=('At Lilybaeum, where the hostages are handed over "through the consuls" (Polybius 36.5.8); '
                             'Appian 76-77 names only Sicily'))
        P.note(pid, 'P-4, 3 Dec 2026: stated, medium on Polybius 36.5.8, which has the consuls at Lilybaeum (was inferred, low).',
               'Polybius 36.5.8', c='reviewer_notes')
    P.put('T3a-FL-01', source_ids=add_id(P.get('T3a-FL-01', 'source_ids'), 'S196'), source_pages='Polybius 36.5.8; Appian 75-76')
    P.note('T3a-FL-01', ('P-4, 3 Dec 2026: Polybius 36.5.8 puts the consuls at Lilybaeum, not the ships; Appian 75 has them sail to '
                         'Sicily in 50 quinqueremes. Stays inferred.'), 'not the ships', c='reviewer_notes')

    # A4: no row stated on Pleiades alone; pages
    P.put('T3a-SC-02', source_ids=add_id('S203; S199', 'S186'), source_pages='Appian 114; Goldsworthy p. 348')
    P.note('T3a-SC-02', 'P-4, 3 Dec 2026: was stated on Pleiades (S186) alone; Appian 114 and Goldsworthy p. 348 put Scipio at Utica that evening.',
           'Pleiades (S186) alone', c='reviewer_notes')
    P.put('T3a-SC-04', source_ids=add_id('S203; S199', *[s for s in str(P.get('T3a-SC-04', 'source_ids')).split('; ') if s]),
          source_pages='Appian 114; Goldsworthy p. 348')
    P.put('T3a-BI-01', source_ids=add_id('S203; S199', *[s for s in str(P.get('T3a-BI-01', 'source_ids')).split('; ') if s]),
          source_pages='Appian 111; Goldsworthy p. 346')
    P.put('T3a-MA-21', source_pages='Zonaras 9.27 (Loeb vol. II p. 381); Appian 109')

    # A6, A7: Hasdrubal
    P.note('T3a-HA-06', ('P-4, 3 Dec 2026: follows Goldsworthy p. 346 (he took the command within the city). Appian 114 calls him the '
                         'commander in the country when he joins the camp outside the walls, and Zonaras (Loeb vol. II pp. 391-393) has '
                         'him enter Carthage only while Mancinus held Megalia, in spring 147. Lazenby wrote nothing on the Third War, so '
                         'by the rule of 2 Dec the sheet follows Goldsworthy.'), 'pp. 391-393')
    P.put('T3a-HA-06', source_ids=add_id(P.get('T3a-HA-06', 'source_ids'), 'S216'), source_pages='Appian 111, 114; Goldsworthy p. 346')
    P.put('T3a-HA-07', activity=('The Carthaginians fortify a camp five stades outside the walls; Hasdrubal and Bithya join it with '
                                 '6,000 foot and about 1,000 horse (Appian 114; Goldsworthy p. 348)'),
          source_pages='Appian 114; Goldsworthy p. 348')


def sources(wb):
    S = Sheet(wb, 'Sources', 'source_id')
    S.add('S234',
          title="Carte archéologique et topographique des ruines de Carthage (Harvard's georeferenced copy)",
          author="Bordy (survey), with Delattre, Dolot and Gauckler; Service géographique de l'armée; georeferenced by the Harvard Map Collection",
          date='ca. 1895-1897; layer 2012',
          type='Period map: 1:5,000 survey of the ruins and the ground, with the archaeological sites overprinted in red',
          citation=("Carte archéologique et topographique des ruines de Carthage, dressée d'après les relevés de M. l'adjoint du génie Bordy, "
                    "avec le concours de MM. le R. P. Delattre, le général Dolot, P. Gauckler. Paris: Service géographique de l'armée, ca. 1895 "
                    "(1897). 1:5,000. Georeferenced raster: Harvard Map Collection, Harvard College Library, layer harvard-g8254-c3-1895-c3 "
                    "(GeoTIFF, Web Mercator, 0.6 m a pixel; RMS 7.98 m by Harvard's own control points)."),
          **{'page verified?': 'n/a (a map)'},
          url='https://hgl.harvard.edu/catalog/harvard-g8254-c3-1895-c3',
          rights=("The map: public domain (France, 1895-97; Service géographique de l'armée). Harvard's layer: its record (FGDC metadata, "
                  "2012) says 'Use Restrictions: For educational, non-commercial use only'; Harvard Library's Policy on Access to Digital "
                  "Reproductions of Works in the Public Domain waives copyright in openly available reproductions of US public-domain works "
                  "and asks for a citation and that Harvard's name not be used in a title. Read 3 Dec 2026 (P-4)."),
          notes=("Approved by Morgan, 2 Dec 2026 (Session 13, question 2). Licence read 3 Dec 2026 (P-4): WarMapper is a free educational "
                 "guide, so it meets the stricter of the two terms; if WarMapper is ever sold, the 2012 line is a question for Harvard. "
                 "Downloaded by Morgan from https://hgl.harvard.edu/data/public/G8254_C3_1895_C3.tif (17,285,183 bytes). Fitted by its own "
                 "georeference; checked at four places (8 to 28 m). Shown in the siege as a map kept off the Type of map menu."),
          used_for='Punic Wars: the siege of Carthage (carthage-siege), map bordy-1897',
          kind='period map', war='PUN', rights_status='public domain (map); educational, non-commercial (Harvard layer record)',
          may_host='yes, credited, for a free educational guide', rights_checked='2026-12-03', site='hgl.harvard.edu')


FALBE = os.path.join(ROOT, 'pipeline', 'georef', 'carthage_falbe_1833_fit.json')
FALBE_NOTE = ("Falbe's survey of the site, made in 1831 by the Danish consul-general and published in 1833 at 1:16,000: the peninsula, the "
              "isthmus to La Goulette, the two harbour lagoons and every ruin he could see. It shows Carthage as it was in 1831, not in "
              "146 BCE. The plate is turned about 34 degrees; it is fitted by seven places it shares with the 1897 survey or a modern "
              "point, to 35 m (RMS), at its own scale.")


def falbe(wb, sn):
    F = json.load(open(FALBE))
    S = Sheet(sn, 'Sources', 'source_id')
    S.add('S238',
          title="Plan du terrain et des ruines de Carthage, levé et dessiné en 1831 par Falbe",
          author='C. T. Falbe, captain in the Danish navy and consul-general at Tunis',
          date='surveyed 1831; published 1833',
          type='Period map: survey of the site of Carthage and its ruins, 1:16,000 (plate I of his Recherches sur l\'emplacement de Carthage)',
          citation=("C. T. Falbe, Plan du terrain et des ruines de Carthage, levé et dessiné en 1831 (Paris: A. Desmadryl et Hancké, for "
                    "Recherches sur l'emplacement de Carthage, Imprimerie royale, 1833), 1:16,000. Bibliothèque nationale de France, "
                    "Cartes et plans, Ge C 9088 (Gallica btv1b530984294); the scan on Wikimedia Commons, 7129 x 8870 pixels."),
          **{'page verified?': 'n/a (a map)'},
          url='https://gallica.bnf.fr/ark:/12148/btv1b530984294',
          rights='Public domain (1833; the BnF scan on Wikimedia Commons is marked public domain).',
          notes=("Approved by Morgan, 2 Dec 2026 (Session 13, question 2). Session 13 named the Commons set btv1b8495511m: that holds "
                 "Falbe's plates II to VI, not the plan. The plan is Commons 'Plan du terrain et des ruines de Carthage - levé et dessiné "
                 "en 1831 par Falbe... - btv1b530984294.jpg'. Fitted 3 Dec 2026 (P-4): turn, scale and shift on seven places, RMS %d m, "
                 "%.3f m a pixel (1:16,000 at 300 dpi). Shown in the siege as a map kept off the Type of map menu." % (F['rms_m'], F['m_per_px_ground'])),
          used_for='Punic Wars: the siege of Carthage (carthage-siege), map falbe-1833',
          kind='period map', war='PUN', rights_status='public domain', may_host='yes', rights_checked='2026-12-03',
          site='commons.wikimedia.org')
    M = Sheet(wb, 'Maps', ('playback_id', 'map_id', 'file'))
    (tl, tr, br, bl) = F['corners']
    fit = {'method': ('turn, uniform scale and shift by least squares on 7 places shared with the 1897 survey (map bordy-1897) or a '
                      'modern point; Sidi Bou Said kept back as a check'),
           'm_per_px': round(F['m_per_px_ground'] * 2, 3), 'turn_deg': F['turn_deg'], 'rms_m': F['rms_m'], 'points': F['points'],
           'check': F['cape']}
    M.add(('carthage-siege', 'falbe-1833', 'falbe-1833.webp'),
          title='Falbe, Plan du terrain et des ruines de Carthage, levé et dessiné en 1831 (1833), 1:16,000',
          short='Falbe 1833', label="Falbe's plan, 1833", credit='Falbe, 1833 · Bibliothèque nationale de France', source_id='S238',
          fitted_to_ground='yes', tl_lat=tl[0], tl_lon=tl[1], tr_lat=tr[0], tr_lon=tr[1], br_lat=br[0], br_lon=br[1],
          bl_lat=bl[0], bl_lon=bl[1], fit=json.dumps(fit, ensure_ascii=False), scale_note='1:16,000',
          approx_m_per_px=round(F['m_per_px_ground'] * 2, 2), note=FALBE_NOTE)
    P = Sheet(wb, 'Playback settings', ('playback_id', 'setting'))
    for k, v in (('id', 'f33'), ('label', "Falbe's plan, 1833"), ('short', '1833'), ('map', 'falbe-1833'), ('backdrop', 'current'),
                 ('hidden', True),
                 ('note', "Falbe's survey of the site in 1831 (published 1833, 1:16,000): the peninsula, the isthmus and the harbour "
                          "lagoons as they were then, not the city of 146 BCE.")):
        P.add(('carthage-siege', 'bases.5.' + k), value=v,
              why=('P-4, 3 Dec 2026 (W-03, PWG-36): kept off the Type of map menu (SR-15); the map details offer it.' if k == 'id' else None))
    ws = wb['Georeference']
    if not any('Falbe' in str(c.value or '') for row in ws.iter_rows() for c in row):
        r = ws.max_row + 2
        lines = [("Georeference: Carthage, Falbe's plan of 1833 (S238)",),
                 ("Falbe's plate is turned about %.0f degrees from north. Seven places drawn on it and on the 1897 survey (read off "
                  "bordy-1897, itself checked to 8-28 m), or with a precise modern point, give a best-fit turn, uniform scale and shift "
                  "(least squares). The scale comes out at %.3f m a pixel, which is Falbe's 1:16,000 at the scan's 300 dpi. RMS %d m. "
                  "Script: pipeline/georef/carthage_falbe_1833_2026_12_03.py." % (F['turn_deg'], F['m_per_px_ground'], F['rms_m']),),
                 (),
                 ('Control point', 'pixel x', 'pixel y', 'lat', 'lon', 'misfit (m)', 'from', 'used')]
        lines += [(q['name'], q['falbe_px'][0], q['falbe_px'][1], q['lat'], q['lon'], q['misfit_m'], q['from'],
                   'yes' if q['used'] else 'check') for q in F['points']]
        lines += [(), (F['cape'] + '.',)]
        for i, row in enumerate(lines):
            for j, v in enumerate(row):
                ws.cell(r + i, j + 1).value = v


def maps(wb):
    pieces = json.load(open(PIECES))
    M = Sheet(wb, 'Maps', ('playback_id', 'map_id', 'file'))
    fit = {'method': ("Harvard Map Collection's own georeference (2012; UTM 32N, RMS 7.98 m), in the Web Mercator GeoTIFF Harvard serves; "
                      "cropped to the sheet's frame and halved to 1.2 m a pixel, nothing re-warped"),
           'harvard_rms_m': 7.98, 'm_per_px': 1.2,
           'check': ('Four places with precise coordinates on Wikidata (CC0), found on the sheet by eye: '
                     'the amphitheatre 10 m, the basilica of Damous el-Karita 17 m, the theatre 8 m, the island of the round harbour 28 m'),
           'check_median_m': 14, 'check_points': json.load(open(PIECES.replace('pieces', 'checks')))}
    note = ("The French army's survey of the site, drawn by Bordy with Father Delattre, General Dolot and Paul Gauckler and published about "
            "1895-97 at 1:5,000: the ground, the two harbour lagoons, the ruins and the excavations known then (in red). It shows Carthage "
            "as it was in the 1890s, not in 146 BCE; it covers the peninsula only, not the isthmus where the Roman lines stood. Fitted by "
            "Harvard's own georeference and checked at four places to 8-28 m.")
    for p in pieces:
        (tl, tr, br, bl) = p['corners']
        M.add(('carthage-siege', 'bordy-1897', p['file']),
              title=("Bordy and others, Carte archéologique et topographique des ruines de Carthage (Service géographique de l'armée, "
                     "ca. 1895-97), 1:5,000"),
              short='1897 survey', label="French army survey, 1897", credit='Bordy, 1897 · Harvard Map Collection', source_id='S234',
              fitted_to_ground='yes', tl_lat=tl[0], tl_lon=tl[1], tr_lat=tr[0], tr_lon=tr[1], br_lat=br[0], br_lon=br[1],
              bl_lat=bl[0], bl_lon=bl[1], fit=json.dumps(fit, ensure_ascii=False), scale_note='1:5,000', approx_m_per_px=1.2, note=note)


def settings(wb):
    S = Sheet(wb, 'Playback settings', ('playback_id', 'setting'))
    why = 'P-4, 3 Dec 2026 (W-03, PWG-36): kept off the Type of map menu (SR-15); the map details offer it with its note.'
    for k, v in (('id', 'b97'), ('label', 'French army survey, 1897'), ('short', '1897'), ('map', 'bordy-1897'),
                 ('backdrop', 'current'), ('hidden', True),
                 ('note', "The French army's 1:5,000 survey of the ruins (about 1895-97): the ground, the harbour lagoons and the "
                          "excavations of the 1890s, not the city of 146 BCE. It covers the peninsula only.")):
        S.add(('carthage-siege', 'bases.4.' + k), value=v, why=why if k == 'id' else None)


def georef(wb):
    ws = wb['Georeference']
    if any('Bordy' in str(c.value or '') for row in ws.iter_rows() for c in row):
        return
    checks = json.load(open(PIECES.replace('pieces', 'checks')))
    r = ws.max_row + 2
    lines = [
        ("Georeference: Carthage, the French army's survey of 1897 (Harvard's copy, S234)",),
        ("How the 1897 survey was put on the ground. Harvard's Map Collection georeferenced it in 2012 (UTM 32N, RMS 7.98 m on its own control "
         "points) and serves it as a Web Mercator GeoTIFF at 0.6 m a pixel. Nothing was re-warped: the sheet was cropped to its frame "
         "(scan pixels 520-10040 across, 820-12300 down), halved and cut into four pictures, each placed by that georeference. The check "
         "below takes four places whose coordinates are given precisely on Wikidata (CC0) and finds each on the sheet by eye.",),
        (),
        ('Check point', 'scan pixel x', 'scan pixel y', 'lat', 'lon', 'misfit (m)', 'Wikidata'),
    ]
    lines += [(c['name'], c['scan_px'][0], c['scan_px'][1], c['lat'], c['lon'], c['misfit_m'], c['wikidata']) for c in checks]
    lines += [(), ("Median misfit 14 m, largest 28 m. Not used: Wikidata's Cothon point (Q132156407, 80 m off, in the lagoon's water) and "
                   "the points given only to 0.01 degree. Today's coast from the elevation tiles (S185) lies 15 to 140 m from the 1897 coast, "
                   "mostly seaward along the harbour front; the tiles are too coarse to check a fit by.",)]
    for i, row in enumerate(lines):
        for j, v in enumerate(row):
            ws.cell(r + i, j + 1).value = v


def gaps(wb):
    G = Sheet(wb, 'Gaps', 'gap_id')
    G.put('PWG-36', **{'v9 update': (
        "Closed, P-4, 3 Dec 2026. Harvard's licence read (its record: educational, non-commercial use; Harvard's public-domain policy: free "
        "with a citation). Both plans fitted and added to the siege, offered in the map details under Other maps of this ground: the 1897 "
        "survey (map bordy-1897, S234; Harvard's own georeference, checked at four places to 8-28 m) and Falbe's plan (map falbe-1833, "
        "S238; seven control points, RMS 35 m). The Commons set Session 13 named for Falbe holds his plates II to VI; the plan is "
        "btv1b530984294. Against the 1897 survey the forum (moved by X-36) lies 100-250 m west of the merchant harbour's lagoon, inside "
        "its 400 m circle: no change.")})


def main():
    wb = openpyxl.load_workbook(PW)
    positions(wb)
    maps(wb)
    settings(wb)
    georef(wb)
    gaps(wb)
    wb.save(PW)
    sn = openpyxl.load_workbook(SN)
    falbe(wb, sn)
    wb.save(PW)
    sources(sn)
    sn.save(SN)
    print('done')


if __name__ == '__main__':
    main()
