"""3 Dec 2026 (Opus, register D-42): Kromayer's plan of Lake Trasimene (1922) added to the playback `trasimene` as another map.

Morgan's decision, D-42: "use as another map". Kromayer and Veith's plan of the battle (Schlachten-Atlas zur antiken Kriegsgeschichte,
1922, Römische Abteilung Blatt 4, map 2, 1:50,000; source S239) is fitted to the ground by
pipeline/georef/trasimene_kromayer_1922_2026_12_03.py (two islands and twelve summits with a printed spot height, matched to the
elevation tiles; a turn, uniform scale and shift) and added as Falbe's plan was added to the siege of Carthage on 3 Dec 2026
(pipeline/punic_p4_3a_and_carthage_maps_2026_12_03.py, falbe()): a Maps row, a base kept off the Type of map menu (SR-15) so that the map
details (the i button) offer it under "Other maps of this ground", the fit in the Georeference sheet, and S239 brought up to date.

Rights, read 3 Dec 2026: the work is in the public domain (1922; Kromayer died in 1934, Veith in 1925), and Heidelberg University
Library's scan carries the Public Domain Mark (the IIIF manifest's licence is creativecommons.org/publicdomain/mark/1.0). The library asks
for a credit naming the library, the title or shelfmark and the page. So the picture is kept beside the battle file, credited.

Writes Punic Wars.xlsx (Maps, Playback settings, Georeference) and Sources and notes.xlsx (Sources: S239). Saves a workbook only when a
cell changes, so a second run changes nothing. Run after pipeline/punic_trasimene_decisions_2026_12_03.py.
"""
import json
import os

import openpyxl

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, 'data', 'WarMapper battle data')
PW = os.path.join(DATA, 'Punic Wars.xlsx')
SN = os.path.join(DATA, 'Sources and notes.xlsx')
FIT = os.path.join(ROOT, 'pipeline', 'georef', 'trasimene_kromayer_1922_fit.json')
PB, MAP, FILE = 'trasimene', 'kromayer-1922', 'kromayer-1922.webp'
WHY = 'Opus, 3 Dec 2026 (register D-42): kept off the Type of map menu (SR-15); the map details offer it.'


class Sheet:
    """Rows keyed by one or more columns. Records whether any cell changed, so the workbook is saved only then."""
    changed = 0

    def __init__(self, wb, name, key):
        self.ws = wb[name]
        self.col = {c.value: i + 1 for i, c in enumerate(self.ws[1]) if c.value}
        self.key = key if isinstance(key, tuple) else (key,)
        self.single = not isinstance(key, tuple)
        self.rows = {}
        for r in range(2, self.ws.max_row + 1):
            k = tuple(self.ws.cell(r, self.col[c]).value for c in self.key)
            if any(x is not None for x in k):
                self.rows.setdefault(k[0] if self.single else k, r)

    def get(self, k, c):
        assert k in self.rows, 'no row %s' % (k,)
        return self.ws.cell(self.rows[k], self.col[c]).value

    def put(self, k, **vals):
        assert k in self.rows, 'no row %s' % (k,)
        for c, v in vals.items():
            assert c in self.col, 'no column %s' % c
            cell = self.ws.cell(self.rows[k], self.col[c])
            if cell.value != v:
                cell.value = v
                Sheet.changed += 1

    def add(self, k, **vals):
        if k not in self.rows:
            r = self.ws.max_row + 1
            for c, v in zip(self.key, (k,) if self.single else k):
                self.ws.cell(r, self.col[c]).value = v
            self.rows[k] = r
            Sheet.changed += 1
        self.put(k, **vals)


def fit_cell(F):
    """The Maps row's fit, in the form the map details read (as Manila's maps): method, points (a count), misfit_m, m_per_px and the
    rest. The control points themselves are in the fit file and the Georeference sheet."""
    used = [p for p in F['points'] if p['used']]
    return {'method': ("turned, scaled and shifted (one scale both ways) by least squares on the two islands and %d summits where the "
                       "plate prints a spot height, matched to today's elevation tiles; the lake shore kept back as a check, as the plate "
                       "draws the water at 259 m" % (len(used) - 2)),
            'points': len(used), 'misfit_m': F['rms_m'], 'rms_m': F['rms_m'], 'max_m': F['worst']['misfit_m'],
            'left_out_max_m': F['left_out']['max_m'], 'm_per_px': F['m_per_px_ground'], 'turn_deg': F['turn_deg'],
            'scale_bar': ('the plate\'s own bar: %.1f pixels a km, %.2f m a pixel; the fit is %.1f per cent from it'
                          % (F['scale_bar']['px_per_km'], F['scale_bar']['m_per_px'], F['scale_bar']['fit_against_bar_pct'])),
            'affine': 'tried: RMS %d m, worst left-out %d m; not used' % (F['affine']['rms_m'], F['affine']['left_out_max_m']),
            'script': 'pipeline/georef/trasimene_kromayer_1922_2026_12_03.py (fit file trasimene_kromayer_1922_fit.json)'}


def note(F):
    return ("Kromayer's plan of the battle, from Kromayer and Veith's Schlachten-Atlas (1922), at 1:50,000: the plan Walbank and Lazenby "
            "follow. The red blocks (Hannibal) and blue (the Romans) are Kromayer's own placing of the two armies, not WarMapper's. He has "
            "the heavy foot wait along the hill north of the pass above Torricella, where WarMapper keeps it on the rise behind Torricella; "
            "his cavalry waits behind the Montigeto hill and closes the road there, where WarMapper closes it at Passignano; and his Roman "
            "column is longer, its tail still outside the entrance. His lake is drawn at 259 m, higher than today's, so his water reaches "
            "past today's shore, by up to a few hundred metres on the flat stretches. Fitted to the ground on the two islands and twelve summits, to about %d m (RMS)."
            % F['rms_m'])


def maps(wb, F):
    M = Sheet(wb, 'Maps', ('playback_id', 'map_id', 'file'))
    (tl, tr, br, bl) = F['corners']
    I = F['iiif']
    M.add((PB, MAP, FILE),
          title=('Kromayer, Schlacht am Trasimenischen See 217 v. Chr. (Kromayer and Veith, Schlachten-Atlas zur antiken '
                 'Kriegsgeschichte, Röm. Abt. Blatt 4, map 2, 1922), 1:50,000'),
          short='Kromayer 1922', label="Kromayer's plan, 1922", credit='Kromayer, 1922 · Universitätsbibliothek Heidelberg',
          source_id='S239', fitted_to_ground='yes', tl_lat=tl[0], tl_lon=tl[1], tr_lat=tr[0], tr_lon=tr[1], br_lat=br[0], br_lon=br[1],
          bl_lat=bl[0], bl_lon=bl[1], fit=json.dumps(fit_cell(F), ensure_ascii=False), scale_note='1:50,000',
          approx_m_per_px=round(F['m_per_px_ground'], 2), note=note(F),
          iiif_service=I['service'], iiif_width=I['width'], iiif_height=I['height'], iiif_tile=I['tile'],
          iiif_scale_factors=json.dumps(I['scale_factors']), iiif_region=', '.join(str(v) for v in I['region']),
          iiif_reduced=I['reduced'])


def settings(wb):
    S = Sheet(wb, 'Playback settings', ('playback_id', 'setting'))
    for k, v in (('id', 'k22'), ('label', "Kromayer's plan, 1922"), ('short', '1922'), ('map', MAP), ('backdrop', 'current'),
                 ('hidden', True),
                 ('note', "Kromayer's plan of 1922 at 1:50,000, with his own placing of the two armies in red and blue, and the lake "
                          "drawn at 259 m, above today's.")):
        S.add((PB, 'bases.4.' + k), value=v, why=WHY if k == 'id' else None)


def georef(wb, F):
    ws = wb['Georeference']
    if any("Kromayer's plan of 1922" in str(c.value or '') for row in ws.iter_rows() for c in row):
        return
    r = ws.max_row + 2
    lines = [("Georeference: Lake Trasimene, Kromayer's plan of 1922 (S239, map kromayer-1922)",),
             ("Kromayer's plan (Schlachten-Atlas, Röm. Abt. Blatt 4, map 2, 1:50,000) was read on Heidelberg's scan at half size. No "
              "gazetteer could be reached (PWG-44), so the control points are the two islands and twelve summits where the plate prints a "
              "spot height, each matched to the top of the same hill on the Terrarium elevation tiles (S185) at zoom 13. A best-fit turn, "
              "uniform scale and shift (least squares) gives RMS %d m, worst %d m (%s), %.3f m a pixel (the plate's own scale bar: %.3f), "
              "turned %.1f degrees. Left out one at a time, no point falls more than %d m off. The affine fit is no clear gain (RMS %d m) "
              "and is not used. Script: pipeline/georef/trasimene_kromayer_1922_2026_12_03.py; every figure in "
              "pipeline/georef/trasimene_kromayer_1922_fit.json."
              % (F['rms_m'], F['worst']['misfit_m'], F['worst']['name'], F['m_per_px_ground'], F['scale_bar']['m_per_px'],
                 F['turn_deg'], F['left_out']['max_m'], F['affine']['rms_m']),),
             (),
             ('Control point', 'pixel x (half size)', 'pixel y (half size)', 'lat', 'lon', 'misfit (m)', 'left out (m)', 'used')]
    lines += [(p['name'], p['plate_px'][0], p['plate_px'][1], p['lat'], p['lon'], p['misfit_m'], p.get('left_out_m'),
               'yes' if p['used'] else 'check') for p in F['points']]
    lines += [(), (F['checks'],)]
    for i, row in enumerate(lines):
        for j, v in enumerate(row):
            ws.cell(r + i, j + 1).value = v
    Sheet.changed += 1


OLD_NOTE = ("The plate could be fitted to the ground and offered under the i button, as Walbank's map is based on it: not done (it needs "
            "Morgan's yes and the scan's terms read).")


def source(sn, F):
    S = Sheet(sn, 'Sources', 'source_id')
    S.put('S239',
          rights=("Public domain by age (1922; Kromayer died in 1934, Veith in 1925). Heidelberg University Library's scan "
                  "(doi:10.11588/diglit.7153, urn:nbn:de:bsz:16-diglit-71532) carries the Public Domain Mark; the IIIF manifest's "
                  "licence is http://creativecommons.org/publicdomain/mark/1.0/. The library's terms of use "
                  "(https://www.ub.uni-heidelberg.de/helios/digi/nutzung/Welcome.html) give the licence work by work and ask that "
                  "images be credited with the library, the title or shelfmark and the page. Read 3 Dec 2026 (D-42)."),
          rights_status='public domain (work); scan under the Public Domain Mark',
          may_host='yes, credited: Universitätsbibliothek Heidelberg, kromayer1922lfg1, page 0027 (Blatt 4)',
          used_for='Lake Trasimene (Punic Wars, P-6); map kromayer-1922 in trasimene (D-42)')
    new = ("Morgan, 3 Dec 2026 (register D-42): use the plate as another map. Map 2 of Blatt 4 (scan page 0027, "
           "https://digi.ub.uni-heidelberg.de/diglit/kromayer1922lfg1/0027) fitted to the ground on the two islands and twelve summits: "
           "RMS %d m, %.2f m a pixel (the plate's scale bar gives %.2f). The picture, from the half-size scan in Morgan's PDF (page 28), "
           "is kept beside the battle file with the library's credit; the full scan is offered as IIIF tiles. Shown in trasimene as a "
           "map kept off the Type of map menu (map kromayer-1922)." % (F['rms_m'], F['m_per_px_ground'], F['scale_bar']['m_per_px']))
    v = S.get('S239', 'notes') or ''
    if OLD_NOTE in v:
        S.put('S239', notes=v.replace(OLD_NOTE, new))
    elif 'register D-42' not in v:
        S.put('S239', notes=(v.strip() + ' ' + new).strip())


def main():
    F = json.load(open(FIT))
    wb = openpyxl.load_workbook(PW)
    Sheet.changed = 0
    maps(wb, F)
    settings(wb)
    georef(wb, F)
    n = Sheet.changed
    if n:
        wb.save(PW)
    sn = openpyxl.load_workbook(SN)
    Sheet.changed = 0
    source(sn, F)
    m = Sheet.changed
    if m:
        sn.save(SN)
    print('Punic Wars.xlsx: %d change(s)%s; Sources and notes.xlsx: %d change(s)%s'
          % (n, '' if n else ', not saved', m, '' if m else ', not saved'))


if __name__ == '__main__':
    main()
