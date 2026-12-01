"""30 Nov 2026, Session 6 of claude/punic-wars-prompt.md: the three sea battles of the First Punic War (Chapter 1, sections 1b, 1d, 1g):
Mylae (260 BCE), Cape Ecnomus (256 BCE) and the Aegates Islands (10 March 241 BCE, Roman calendar). Run once.

  python3 pipeline/recon/punic_ch1_seas_2026_11_30.py     first: the three local sheets (data/recon/mylae-260, ecnomus-256, aegates-241)
  python3 pipeline/punic_ch1_battles_2026_11_30.py
  python3 tools/export_battles.py && python3 tools/build.py

It adds to `Punic Wars.xlsx` the columns the phase clock and the names index need, the campaign PUN1, the two sides, and for each battle its
Battles and Phases rows, order of battle (Units, Assignments), positions by phase, events, hypotheses, gaps, playback, settings, tracks,
labels and reconstruction; and to `Sources and notes.xlsx` the sources S214, S222 and S223 and one preset row. Run again it does nothing.

How the rows are rated (Morgan, 30 Nov 2026: low and inferred unless a cited source places the unit). No source gives a place on the water
for any squadron, so every position in a fight is `inferred`, `low`: the ORDER is Polybius's (who led, who stood behind whom, which wing
was by the land), the PLACE and the LENGTHS are drawn for the playback and say so on each row. Four rows are `stated`, `low`: Hanno at the
Holy Isle before and after the Aegates, Lutatius at Aegusa and at Lilybaeum, each an island or harbour Polybius names. Nothing is `high`.
Polybius is cited by book.chapter.section, read in the Greek of the Perseus edition for the section numbers and in Paton's translation (S196);
Lazenby (S214), Rankov in Hoyos (S201) and Goldsworthy (S199) by printed page. No hour is in any source: the clock counts phases (SR-45).

Corrected since (run these after this script): pipeline/punic_mylae_index_2026_12_01.py (the names index point for Mylae) and
pipeline/punic_ch1_audit_2026_12_01.py (the Opus audit of the position rows: 39 rows corrected; PW-AE14 is now inferred, so three rows are stated).
"""
import os, sys, json, math
import openpyxl

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, 'recon'))
import med_ancient as M
import punic_ch1_seas_2026_11_30 as SEA

ROOT = os.path.dirname(HERE)
FOLDER = os.path.join(ROOT, 'data', 'WarMapper battle data')
WAR = os.path.join(FOLDER, 'Punic Wars.xlsx'); SHARED = os.path.join(FOLDER, 'Sources and notes.xlsx')
CAMP, TODAY, REV = 'PUN1', '2026-11-30', 'Needs review'
ROM, CAR = 'PUN-ROM', 'PUN-CAR'
POLY, GOLD, HOY, LAZ, DEM, TUSA12, MASS, TUSA21, GRAV = 'S196', 'S199', 'S201', 'S214', 'S185', 'S204', 'S210', 'S222', 'S223'
NOHOUR = 'No hour is in any source read: the row is placed by phase, in the order Polybius tells it (SR-45).'

# ---------------------------------------------------------------- columns the workbook lacks (the other wars' workbooks have most of them)
NEW_COLUMNS = {'Phases': ['n', 'text', 'basis'], 'Positions': ['phase_from', 'phase_to', 'date_precision', 'season', 'callout'],
               'Events': ['phase_from', 'date_precision', 'season'], 'Playbacks': ['calendar_note', 'date_precision', 'season'],
               'Labels': ['recon', 'place_id'], 'Summaries': ['bridge'], 'Routes': ['crossing', 'along_recon']}

# ---------------------------------------------------------------- sources (Sources and notes.xlsx)
def S(sid, title, author, date, typ, citation, verified, url, rights, notes, kind, status, host, site, offset=None):
    return {'source_id': sid, 'title': title, 'author': author, 'date': date, 'type': typ, 'citation': citation, 'page verified?': verified, 'url': url, 'rights': rights, 'notes': notes,
            'used_for': 'Mylae, Ecnomus, the Aegates (Punic Wars, Session 6)', 'kind': kind, 'war': 'PUN', 'rights_status': status, 'may_host': host, 'rights_checked': TODAY, 'site': site,
            'local_copy': None, 'page_offset': offset, 'part_of': None}
SOURCES = [
    S(LAZ, 'The First Punic War: a military history', 'J. F. Lazenby', '1996', 'Modern scholarly secondary',
      'J. F. Lazenby, The First Punic War: a military history (London: UCL Press, 1996)',
      'yes (30 Nov 2026): the page number is printed at the foot of the page; chapter-opening and figure pages carry none (pp. 69 and 89 are figures)', None,
      'In copyright: cite by page, facts only; never host or copy. Morgan\'s copy came from a shadow library: never in the repository or the Project.',
      'Read 30 Nov 2026 for the three battles: Mylae pp. 66-72, Ecnomus pp. 81-96, the Aegates pp. 150-157. Printed page = PDF page - 19. The id and the citation are the ones Session 5 proposed '
      '(claude/pw-ch1-sources-proposed.csv); loaded here because the battles cite it: Session 7 skips it.', 'book', 'in copyright', 'no: cite', None, -19),
    S(TUSA21, 'The Battle of the Aegates Islands, 241 BC: mapping a naval encounter, 2005-2019',
      'Sebastiano Tusa, Peter Campbell, Mateusz Polakowski, William M. Murray, Francesca Oliveri, Cecilia A. Buccellato, Adriana Fresina and Valeria Li Vigni', '2021',
      'Modern scholarly study (underwater archaeology)',
      'S. Tusa, P. Campbell and others, The Battle of the Aegates Islands, 241 BC: mapping a naval encounter, 2005-2019, ch. 16 in J. Prag and others (eds), Trinacria, \'an island outside time\' '
      '(Oxford: Oxbow, 2021), pp. 167-180. Read as the authors\' accepted manuscript in Cranfield University\'s CERES repository: the book\'s own page numbers were not seen.',
      'no: the accepted manuscript has its own page numbers; cited by chapter', 'https://dspace.lib.cranfield.ac.uk/',
      'In copyright: cite, facts only.',
      'Read 30 Nov 2026 in summary through a web fetch, not page by page: a survey of 270 km2; the main concentration of battle wreckage over about 4 km2 at 70 to 90 m, between Marettimo and Levanzo; '
      '23 rams found from 2005 to 2019. No coordinates were read. To be read in full with Tusa and Royal 2012 (S204): PWG-11.', 'study', 'in copyright', 'no: cite', 'dspace.lib.cranfield.ac.uk'),
    S(GRAV, 'Archaeometric and microbiological study of a bronze ram from the Egadi Islands battle site (Frontiers in Marine Science 8:772499)', 'M. Gravina and others', '2021',
      'Modern scientific paper',
      'Frontiers in Marine Science 8 (2021), article 772499, DOI 10.3389/fmars.2021.772499 (the authors and title as the publisher lists them; only the passage on where ram 13 was raised was read)',
      'n/a (an online article)', 'https://doi.org/10.3389/fmars.2021.772499', 'Open access; the licence was not confirmed by the fetch: cite, facts only (PWG-14).',
      'Read 30 Nov 2026, one passage: a ram raised from between 75 and 95 m about 7 km north-west of the island of Levanzo. Used only as the second source for where the finds lie.',
      'study', 'not checked', 'no: cite', 'frontiersin.org'),
]
SOURCE_NOTES = {   # appended to the notes of sources already on the sheet: where each prints its page numbers, checked 30 Nov 2026
    POLY: ' Session 6, 30 Nov 2026: the sections of 1.20-28 and 1.59-61 were confirmed in the Greek of the Perseus edition (Buettner-Wobst\'s numbering); the Digireads file prints no chapter numbers, so Polybius is cited by book.chapter.section only, never by page.',
    GOLD: ' Session 6, 30 Nov 2026: the page number is printed at the foot of the page; printed page = PDF page - 4. Read: Mylae pp. 107-108, Ecnomus pp. 110-114 (map p. 110; the year of Mylae p. 105), the Aegates pp. 123-125.',
    HOY: ' Session 6, 30 Nov 2026: the page number is printed in the running head; printed page = PDF page - 21. Read again in Rankov: Mylae pp. 153-154, Ecnomus pp. 155-156, the Aegates p. 163.',
    TUSA12: ' Session 6, 30 Nov 2026: still not read past the opening (the journal\'s site needed an approval that was not given in time): PWG-11.',
}
PAGE_OFFSET = {GOLD: -4, HOY: -21}
PRESET_ROW = ('ancient', 'symbols.ship', 'galley', 'The symbol of a naval unit in a battle: galley (a low oared hull with a ram) in place of the steamer',
              'Session 6, 30 Nov 2026 (Claude; Morgan to confirm): the fleets of the Punic Wars were oared galleys; the steamer with a funnel was drawn for the Philippine War of 1899.')

# ---------------------------------------------------------------- the ground: a frame for each battle
def frame(lat0, lon0, bearing):
    """(x, y) in km -> (lat, lon): x along the bearing, y to its right."""
    b = math.radians(bearing); kx = 111.32 * math.cos(math.radians(lat0))
    def f(x, y):
        e = x * math.sin(b) + y * math.cos(b); n = x * math.cos(b) - y * math.sin(b)
        return (round(lat0 + n / 110.9, 5), round(lon0 + e / kx, 5))
    return f
FM = frame(38.268, 15.310, 250)   # Mylae: x toward Mylae from the east-north-east (the Roman course), y to seaward (north-north-west)
FE = frame(37.302, 13.313, 305)   # Ecnomus: x along the coast to the north-west (the Roman course), y toward the land (north-east)

POS = []; ROWS = {}   # ROWS: battle -> its position ids
def P(battle, pid, unit, ph, activity, place, geom, basis, src, wording, pages, cross, method='inferred', conf='low', prec=3000, cconf='low', csrc='estimate', via=None, notes=None, callout=None):
    """One Positions row. `ph` is (first phase, last phase); `geom` a (lat, lon) or a pair of them; `via` the bends of a line between its two ends."""
    line = isinstance(geom[0], tuple); a, b = (geom if line else (geom, None)); B = BATTLES[battle]
    POS.append(dict(pos_id=pid, campaign_id=CAMP, battle_id=battle, unit_id=unit, start_earliest=None, start_latest=None, end_earliest=None, end_latest=None, time_basis=NOHOUR, activity=activity,
                    place_description=place, geometry='line' if line else 'point', lat=a[0], lon=a[1], line_end_lat=b[0] if b else None, line_end_lon=b[1] if b else None,
                    via='; '.join('%.5f, %.5f' % v for v in via) if via else None, coord_source=csrc, coord_precision_m=prec, coordinate_basis=basis, coordinate_confidence=cconf, source_ids=src,
                    source_wording=wording, position_method=method, overall_confidence=conf, notes=notes, review_status=REV, source_pages=pages, cross_checked_by=cross,
                    phase_from=B['ph'] % ph[0], phase_to=B['ph'] % ph[1], date_precision=B['precision'], season=B['season'], callout=callout))
    ROWS.setdefault(battle, []).append(pid)

BATTLES = {
    'MYLAE': dict(pb='mylae', ph='PH-PW-MY%d', first='-0259-01-01', last='-0259-12-31', precision='year', season=None, recon='mylae-260', at=FM(0, 0), index='PN-B-MYLAE'),
    'ECNOMUS': dict(pb='ecnomus', ph='PH-PW-EC%d', first='-0255-06-01', last='-0255-08-31', precision='season', season='summer', recon='ecnomus-256', at=FE(1.5, 0), index='PN-B-ECNOMUS'),
    'AEGATES': dict(pb='aegates', ph='PH-PW-AE%d', first='-0240-03-10', last='-0240-03-10', precision='day', season=None, recon='aegates-241', at=(38.055, 12.270), index='PN-B-AEGATES'),
}

# ================================================================ MYLAE, 260 BCE
MY_DRAWN = ('Drawn for the playback in the gulf east of the Milazzo peninsula: Polybius places the fight only off the land of Mylae (1.23.2), and the Romans came from the east, from Messana '
            '(presumably Messana: Lazenby, S214 p. 70, and Rankov, S201 pp. 153-154, who puts Mylae about 25 miles away), so the gulf lay between them (PWH-41). No source gives a place on the water. ')
MY_LEN = 'The length of the line is drawn so it can be read, about 30 m a ship; Polybius gives the Romans no number and no formation (PWH-21, PWH-42). '
P('MYLAE', 'PW-MY01', 'PW-MY-ROM', (1, 1), 'Coming along the coast from Messana, on the news that the enemy is ravaging the land of Mylae', 'At sea east-north-east of Mylae (modern Milazzo)',
  (FM(-5, -1.5), FM(-5, 1.5)), MY_DRAWN + MY_LEN, 'S196; S201; S214', 'Polybius 1.23.2: Duilius learns the enemy is plundering the Mylaean land and sails with the whole fleet. He names no harbour: '
  'Lazenby (p. 70) and Rankov (p. 153) both say presumably Messana; Goldsworthy (p. 106) has the fleet there.', 'S196 1.23.2; S201 pp. 153-154; S214 p. 70', 'S214 p. 70; S199 pp. 106-108')
P('MYLAE', 'PW-MY02', 'PW-MY-ROM', (2, 4), 'Grappling and boarding over the ravens; then turning the ravens on ships that come at the sides and sterns; then holding the water with the prizes',
  'In the gulf east of the Milazzo peninsula', (FM(-0.6, -1.5), FM(-0.6, 1.5)), MY_DRAWN + MY_LEN, 'S196; S214; S199',
  'Polybius 1.23.6: whenever a ship closed, the raven fell and the soldiers boarded over it. 1.23.9-10: the ravens swung to meet attacks from every side, so that ships that came near were grappled.',
  'S196 1.23.5-10; S214 pp. 70-71', 'S214 pp. 70-72; S199 p. 108')
MY_VAN = ('Polybius 1.23.3: 130 ships, sailing straight at the enemy prow-on and in no order, as if to easy plunder. 1.23.5-7: the first to arrive attack; the thirty that first engage are taken '
          'with their crews, and with them the commander\'s ship.')
P('MYLAE', 'PW-MY10', 'PW-MY-VAN', (1, 1), 'Putting out from the land of Mylae and racing ahead of the rest, in no order', 'Off the east shore of the Milazzo peninsula', (FM(3.6, -0.5), FM(3.6, 0.5)),
  MY_DRAWN + 'That thirty ships were ahead of the rest is Polybius\'s; how far ahead is drawn.', 'S196; S214', MY_VAN, 'S196 1.23.3, 1.23.5', 'S214 pp. 70-71; S199 p. 108')
P('MYLAE', 'PW-MY11', 'PW-MY-VAN', (2, 2), 'Held by the ravens, boarded and taken with their crews', 'In the gulf east of the Milazzo peninsula', (FM(-0.1, -0.5), FM(-0.1, 0.5)),
  MY_DRAWN + 'Drawn against the middle of the Roman line; which part of the line they struck is not in a source.', 'S196; S214', MY_VAN, 'S196 1.23.5-7', 'S214 p. 71; S199 p. 108',
  callout='The first thirty ships are held by the ravens and boarded: all thirty are taken with their crews.')
MY_FLAG = ('Polybius 1.23.4: Hannibal commanded in the seven-banked ship that had been King Pyrrhus\'s. 1.23.7: it was taken with the first thirty; Hannibal got away in the skiff. '
           'Lazenby (p. 71) has Zonaras 8.11 for the flagship fouling a Roman trireme.')
P('MYLAE', 'PW-MY15', 'PW-MY-FLAG', (1, 1), 'Leading the fleet out', 'Off the east shore of the Milazzo peninsula', FM(3.4, 0.0),
  MY_DRAWN + 'Placed with the leading ships because it was taken with them (1.23.7); where it sailed in the fleet is not said.', 'S196; S214', MY_FLAG, 'S196 1.23.4, 1.23.7; S214 p. 71', 'S214 p. 71; S199 p. 108')
P('MYLAE', 'PW-MY16', 'PW-MY-FLAG', (2, 2), 'Taken; Hannibal escapes in the ship\'s boat', 'In the gulf east of the Milazzo peninsula', FM(-0.1, 0.1),
  MY_DRAWN + 'Placed with the leading ships because it was taken with them (1.23.7).', 'S196; S214', MY_FLAG, 'S196 1.23.7; S214 p. 71', 'S214 p. 71; S199 p. 108')
MY_MAIN = ('Polybius 1.23.8-10: the rest of the Carthaginians, coming up and seeing what had happened to the leading ships, sheered off and, trusting their speed, sailed round to strike at '
           'the sides and the sterns; the ravens met them on every side, and they turned and fled, having lost fifty ships.')
P('MYLAE', 'PW-MY20', 'PW-MY-MAIN', (1, 1), 'Following the leading ships out, strung out behind them', 'Off the east shore of the Milazzo peninsula', (FM(5.0, -1.2), FM(5.0, 1.2)),
  MY_DRAWN + 'A hundred ships is 130 less the first thirty (1.23.3, 1.23.7): arithmetic on Polybius\'s two figures.', 'S196; S214', MY_VAN, 'S196 1.23.3', 'S214 pp. 70-71')
P('MYLAE', 'PW-MY21', 'PW-MY-MAIN', (2, 2), 'Coming up as the leading ships are boarded', 'In the gulf east of the Milazzo peninsula', (FM(1.8, -1.4), FM(1.8, 1.4)),
  MY_DRAWN + 'Drawn between its first place and the fight.', 'S196; S214', MY_MAIN, 'S196 1.23.8', 'S214 p. 71')
P('MYLAE', 'PW-MY22', 'PW-MY-MAIN', (3, 3), 'Sailing round the Roman line to ram from the side and the stern', 'Round the Roman line, in the gulf east of the Milazzo peninsula',
  (FM(-1.7, 2.4), FM(-1.7, -2.4)), MY_DRAWN + 'Drawn bent round both ends of the Roman line: Polybius says the sides and the sterns, not which end (1.23.8-9).', 'S196; S214', MY_MAIN,
  'S196 1.23.8-9', 'S214 p. 71; S199 p. 108', via=[FM(0.3, 2.1), FM(0.9, 0.0), FM(0.3, -2.1)])
P('MYLAE', 'PW-MY23', 'PW-MY-MAIN', (4, 4), 'Breaking off and making for the open sea', 'North of the cape of Milazzo', (FM(4.0, 3.6), FM(5.0, 5.0)),
  'Drawn. Polybius says only that they turned and fled (1.23.10): which way is not in a source read. Drawn to seaward, clear of the Roman line.', 'S196; S214', MY_MAIN, 'S196 1.23.10', 'S214 pp. 71-72',
  callout='The rest turn away. Polybius counts fifty Carthaginian ships lost in all, the first thirty among them.')

# ================================================================ ECNOMUS, summer 256 BCE
EC_DRAWN = ('Drawn for the playback off the coast south-east of Capo Bianco and Heraclea Minoa, the site Morgan adopted on 30 Nov 2026 (PWH-13 b: Rankov, S201 p. 156, after Zonaras 8.12). '
            'No source gives a place on the water. ')
EC_WEDGE = ('The order is Polybius\'s (1.26.11-16): the two sixes abreast in front, the first and second squadrons behind them in single file with the gap widening, the third squadron in line across '
            'the base towing the horse transports, the fourth in line behind them and overlapping both ends. The lengths are drawn so it can be read (legs and base of about 2.6 km). ')
EC_SIDE = 'The first squadron is drawn on the landward leg under Manlius and the second on the seaward leg under Regulus: Lazenby\'s reading (S214 p. 87: probably), not Polybius\'s words (PWH-40). '
EC_LINE = ('The order is Polybius\'s (1.27.3-6): three parts in one line with the right wing reaching out to sea, the fourth part on the left by the land and at an angle to the line; Hanno the right '
           'wing, Hamilcar the centre. The lengths are drawn (Lazenby, S214 p. 90: a main line of about 260 ships and a left wing of about 90). ')
W_APEX = 'Polybius 1.26.11: the two six-banked ships, in which the consuls Marcus Atilius and Lucius Manlius sailed, were placed in front, side by side.'
W_LEGS = 'Polybius 1.26.12: behind each of them the ships of the first and the second squadron in single file, each ship further out than the one ahead, prows pointing outward.'
W_PURSUIT = 'Polybius 1.27.7-9: the Romans, seeing the line thin, attacked the centre; it fled by order; the first and second squadrons pursued, and the third and fourth were left behind.'
W_TURN = 'Polybius 1.27.10-12: at a signal from Hamilcar\'s ship the Carthaginians all turned on their pursuers, and the fight there was close: the Carthaginians faster, the Romans grappling with the ravens.'
W_END1 = 'Polybius 1.28.6-7: Hamilcar\'s ships were forced back and fled; Lucius took the prizes in tow, and Marcus, with the undamaged ships of the second squadron, went to help the triarii and the transports.'
W_END2 = 'Polybius 1.28.10-12: Marcus and Lucius together went to the third squadron, which the Carthaginian left held shut in against the land; they took fifty ships with their crews, and a few slipped away along the shore.'
def E(pid, unit, ph, activity, place, geom, basis, wording, pages, cross, **kw): P('ECNOMUS', pid, unit, ph, activity, place, geom, basis, 'S196; S214', wording, pages, cross, **kw)
OFF = 'Off the coast south-east of Heraclea Minoa'
# the consuls' flagships
E('PW-EC01', 'PW-EC-MANL', (1, 1), 'At the apex of the wedge, abreast of the other six', OFF, FE(0, 0.2), EC_DRAWN + EC_WEDGE + EC_SIDE, W_APEX, 'S196 1.26.11; S214 p. 87', 'S214 pp. 86-88; S199 pp. 110-112')
E('PW-EC02', 'PW-EC-MANL', (2, 2), 'Leading the pursuit of the Carthaginian centre', OFF, FE(4.6, 0.2), EC_DRAWN + 'How far the pursuit ran is drawn.', W_PURSUIT, 'S196 1.27.7-9', 'S214 pp. 91-92; S199 p. 113')
E('PW-EC03', 'PW-EC-MANL', (3, 4), 'Fighting Hamilcar\'s ships; then taking the prizes in tow', OFF, FE(5.4, 0.6), EC_DRAWN + 'Drawn with the first squadron.', W_TURN + ' ' + W_END1, 'S196 1.27.10-12, 1.28.6-7', 'S214 pp. 92-93, 96')
E('PW-EC04', 'PW-EC-MANL', (5, 5), 'Coming up to free the third squadron', 'Inshore, south-east of Heraclea Minoa', FE(-1.2, 2.8), EC_DRAWN + 'Drawn with the first squadron.', W_END2, 'S196 1.28.10', 'S214 p. 96; S199 pp. 113-114')
E('PW-EC05', 'PW-EC-REG', (1, 1), 'At the apex of the wedge, abreast of the other six', OFF, FE(0, -0.2), EC_DRAWN + EC_WEDGE + EC_SIDE, W_APEX, 'S196 1.26.11; S214 p. 87', 'S214 pp. 86-88; S199 pp. 110-112')
E('PW-EC06', 'PW-EC-REG', (2, 2), 'Leading the pursuit of the Carthaginian centre', OFF, FE(4.6, -0.2), EC_DRAWN + 'How far the pursuit ran is drawn.', W_PURSUIT, 'S196 1.27.7-9', 'S214 pp. 91-92; S199 p. 113')
E('PW-EC07', 'PW-EC-REG', (3, 3), 'Fighting Hamilcar\'s ships', OFF, FE(5.4, -0.6), EC_DRAWN + 'Drawn with the second squadron.', W_TURN, 'S196 1.27.10-12', 'S214 pp. 92-93')
E('PW-EC08', 'PW-EC-REG', (4, 4), 'Gone back with the second squadron to help the triarii and the transports', OFF, FE(-0.4, -3.6), EC_DRAWN + 'Drawn with the second squadron.', W_END1, 'S196 1.28.7-8', 'S214 p. 96; S199 p. 113')
E('PW-EC09', 'PW-EC-REG', (5, 5), 'Coming up to free the third squadron', 'Inshore, south-east of Heraclea Minoa', FE(-3.0, 3.0), EC_DRAWN + 'Drawn with the second squadron.', W_END2, 'S196 1.28.10', 'S214 p. 96; S199 pp. 113-114')
# the first and second squadrons
E('PW-EC10', 'PW-EC-SQ1', (1, 1), 'The landward leg of the wedge, in single file behind Manlius\'s six', OFF, (FE(-0.3, 0.35), FE(-2.6, 1.4)), EC_DRAWN + EC_WEDGE + EC_SIDE, W_LEGS, 'S196 1.26.12; S214 p. 87', 'S214 pp. 86-88; S199 pp. 110-112')
E('PW-EC11', 'PW-EC-SQ1', (2, 2), 'Pursuing the Carthaginian centre', OFF, (FE(4.3, 0.35), FE(2.3, 1.3)), EC_DRAWN + 'How far the pursuit ran is drawn.', W_PURSUIT, 'S196 1.27.7-9', 'S214 pp. 91-92; S199 p. 113')
E('PW-EC12', 'PW-EC-SQ1', (3, 4), 'Fighting Hamilcar\'s ships, which have turned; then securing the prizes', OFF, (FE(5.4, 0.2), FE(5.4, 2.2)), EC_DRAWN + 'Drawn facing the Carthaginian centre.', W_TURN + ' ' + W_END1, 'S196 1.27.10-12, 1.28.6-7', 'S214 pp. 92-93, 96')
E('PW-EC13', 'PW-EC-SQ1', (5, 5), 'Falling on the Carthaginian left from seaward', 'Inshore, south-east of Heraclea Minoa', (FE(-0.4, 3.0), FE(-2.0, 3.2)), EC_DRAWN + 'Drawn to seaward of the Carthaginian left; from which side the consuls came is not said.', W_END2, 'S196 1.28.10-12', 'S214 p. 96; S199 pp. 113-114')
E('PW-EC20', 'PW-EC-SQ2', (1, 1), 'The seaward leg of the wedge, in single file behind Regulus\'s six', OFF, (FE(-0.3, -0.35), FE(-2.6, -1.4)), EC_DRAWN + EC_WEDGE + EC_SIDE, W_LEGS, 'S196 1.26.12; S214 p. 87', 'S214 pp. 86-88; S199 pp. 110-112')
E('PW-EC21', 'PW-EC-SQ2', (2, 2), 'Pursuing the Carthaginian centre', OFF, (FE(4.3, -0.35), FE(2.3, -1.3)), EC_DRAWN + 'How far the pursuit ran is drawn.', W_PURSUIT, 'S196 1.27.7-9', 'S214 pp. 91-92; S199 p. 113')
E('PW-EC22', 'PW-EC-SQ2', (3, 3), 'Fighting Hamilcar\'s ships, which have turned', OFF, (FE(5.4, -0.2), FE(5.4, -2.2)), EC_DRAWN + 'Drawn facing the Carthaginian centre.', W_TURN, 'S196 1.27.10-12', 'S214 pp. 92-93')
E('PW-EC23', 'PW-EC-SQ2', (4, 4), 'Its undamaged ships, under Regulus, attacking Hanno from the other side', OFF, (FE(-0.2, -2.8), FE(-0.8, -4.6)), EC_DRAWN + 'Drawn on the far side of Hanno\'s wing from the triarii: Polybius has Hanno caught between the two (1.28.8-9).',
  W_END1 + ' 1.28.8-9: Hanno, attacked in front and from behind, drew off to the open sea.', 'S196 1.28.7-9', 'S214 p. 96; S199 p. 113')
E('PW-EC24', 'PW-EC-SQ2', (5, 5), 'Falling on the Carthaginian left from seaward', 'Inshore, south-east of Heraclea Minoa', (FE(-2.2, 3.2), FE(-3.8, 3.4)), EC_DRAWN + 'Drawn to seaward of the Carthaginian left; from which side the consuls came is not said.', W_END2, 'S196 1.28.10-12', 'S214 p. 96; S199 pp. 113-114')
# the third squadron and the horse transports
W_BASE = 'Polybius 1.26.13-14: the third squadron in a single line abreast across the base, making a triangle; behind it the horse transports, towed by the ships of the third squadron.'
W_LEFT = ('Polybius 1.28.2: the Carthaginians by the land changed from their first order into line, prows to the enemy, and attacked the third squadron, which cast off the tows and fought. '
          '1.28.10-11: it was shut in against the land; the Carthaginians, afraid of the ravens, hemmed it in and kept off.')
E('PW-EC30', 'PW-EC-SQ3', (1, 1), 'The base of the wedge, in line abreast, towing the horse transports', OFF, (FE(-2.9, 1.4), FE(-2.9, -1.4)), EC_DRAWN + EC_WEDGE, W_BASE, 'S196 1.26.13-14', 'S214 pp. 86-88, 90; S199 pp. 110-112')
E('PW-EC31', 'PW-EC-SQ3', (2, 2), 'Left behind by the pursuit, still towing', OFF, (FE(-2.0, 1.4), FE(-2.0, -1.4)), EC_DRAWN + 'Drawn a little ahead of its first place: towing, it could not keep up (1.27.9).', W_PURSUIT, 'S196 1.27.9', 'S214 p. 92; S199 p. 113')
E('PW-EC32', 'PW-EC-SQ3', (3, 5), 'Tows cast off; fighting the Carthaginian left, then shut in against the shore', 'Close inshore, south-east of Heraclea Minoa', (FE(-1.2, 4.9), FE(-3.4, 5.1)),
  EC_DRAWN + 'Drawn about a kilometre off today\'s shore: Polybius says against the land (1.28.10), not where.', W_LEFT, 'S196 1.28.2, 1.28.10-11', 'S214 pp. 93, 96; S199 pp. 113-114',
  callout='The third squadron is pinned against the shore. The Carthaginians, wary of the ravens, hem it in but keep their distance.')
E('PW-EC40', 'PW-EC-TRAN', (1, 1), 'Under tow behind the third squadron', OFF, (FE(-3.4, 1.2), FE(-3.4, -1.2)), EC_DRAWN + EC_WEDGE, W_BASE, 'S196 1.26.14', 'S214 pp. 86-88; S199 pp. 110-112')
E('PW-EC41', 'PW-EC-TRAN', (2, 2), 'Under tow, left behind by the pursuit', OFF, (FE(-2.5, 1.2), FE(-2.5, -1.2)), EC_DRAWN + 'Drawn behind the third squadron.', W_PURSUIT, 'S196 1.27.9', 'S214 p. 92')
E('PW-EC42', 'PW-EC-TRAN', (3, 5), 'Cast off; with the triarii', OFF, (FE(-3.3, 0.8), FE(-3.5, -0.4)),
  EC_DRAWN + 'Drawn beside the fourth squadron: Polybius has Regulus go to the help of the triarii and the horse transports together (1.28.7). Where they lay once cast off is not said.',
  'Polybius 1.28.2: the third squadron cast off the tows. 1.28.7: Marcus hurried to the help of the triarii and the horse transports.', 'S196 1.28.2, 1.28.7', 'S214 pp. 93, 96')
# the fourth squadron (the triarii)
W_TRI = 'Polybius 1.26.15: behind the transports the fourth squadron, called the triarii, in a single line abreast, long enough to overlap the line in front at both ends.'
W_HANNO = 'Polybius 1.28.1: Hanno, with the right wing, which had kept its distance at the first onset, crossed the open sea and fell on the ships of the triarii, and pressed them hard.'
E('PW-EC50', 'PW-EC-SQ4', (1, 1), 'The rear of the fleet, in line abreast behind the transports', OFF, (FE(-3.9, 1.8), FE(-3.9, -1.8)), EC_DRAWN + EC_WEDGE, W_TRI, 'S196 1.26.15', 'S214 pp. 86-88; S199 pp. 110-112')
E('PW-EC51', 'PW-EC-SQ4', (2, 2), 'Left behind by the pursuit, covering the transports', OFF, (FE(-3.0, 1.8), FE(-3.0, -1.8)), EC_DRAWN + 'Drawn behind the transports.', W_PURSUIT, 'S196 1.27.9', 'S214 p. 92')
E('PW-EC52', 'PW-EC-SQ4', (3, 5), 'Turned to seaward against Hanno, and hard pressed until Regulus comes', OFF, (FE(-1.8, -1.6), FE(-4.6, -1.2)),
  EC_DRAWN + 'Drawn facing the open sea, the side Hanno came from (1.28.1).', W_HANNO, 'S196 1.28.1, 1.28.8', 'S214 pp. 93, 96; S199 p. 113')
# the Carthaginians
W_CLINE = ('Polybius 1.27.3-6: three parts in a single line, the right wing reaching out to the open sea, every prow to the enemy; the fourth part the left of the whole, at an angle toward the land. '
           'Hanno had the right wing, with the fastest quinqueremes; Hamilcar the left, fighting in the centre of the whole line.')
E('PW-EC60', 'PW-EC-CEN', (1, 1), 'The centre of the long line, deliberately thin, across the Roman course', OFF, (FE(3.0, 2.0), FE(3.0, -2.5)), EC_DRAWN + EC_LINE, W_CLINE, 'S196 1.27.3-6; S214 p. 90', 'S214 pp. 90-91; S199 pp. 112-113')
E('PW-EC61', 'PW-EC-CEN', (2, 2), 'Giving way by order, to draw the Roman van apart from the rest', OFF, (FE(6.5, 2.0), FE(6.5, -2.5)), EC_DRAWN + 'How far it fell back is drawn.',
  'Polybius 1.27.7-8: the Carthaginian centre, as it had been ordered, turned at once to flight, to break up the Roman order.', 'S196 1.27.7-8', 'S214 pp. 91-92; S199 p. 113')
E('PW-EC62', 'PW-EC-CEN', (3, 3), 'Turned on its pursuers at Hamilcar\'s signal', OFF, (FE(6.1, 2.2), FE(6.1, -2.4)), EC_DRAWN + 'Drawn facing the first and second squadrons.', W_TURN, 'S196 1.27.10-12', 'S214 pp. 92-93')
E('PW-EC63', 'PW-EC-CEN', (4, 4), 'Forced back, and in flight', 'Off Capo Bianco', (FE(9.5, 1.5), FE(9.5, -1.5)), EC_DRAWN + 'Drawn to the north-west, the way it had come (Lazenby, S214 p. 90: the fleet came down the coast from Heraclea); Polybius does not say which way it fled.',
  'Polybius 1.28.6: Hamilcar\'s ships were at last forced back and took to flight.', 'S196 1.28.6', 'S214 p. 96', callout='Hamilcar\'s ships break and flee: the first of the three fights is over.')
E('PW-EC70', 'PW-EC-HAN', (1, 2), 'The right wing, reaching out to sea; holding off at the first onset', 'Out to sea, south-east of Heraclea Minoa', (FE(3.0, -2.5), FE(3.0, -6.5)), EC_DRAWN + EC_LINE, W_CLINE, 'S196 1.27.3-5; S214 p. 90', 'S214 pp. 90-91; S199 pp. 112-113')
E('PW-EC71', 'PW-EC-HAN', (3, 4), 'Across the open sea and onto the triarii', OFF, (FE(-1.6, -2.6), FE(-4.8, -2.2)), EC_DRAWN + 'Drawn to seaward of the fourth squadron.', W_HANNO, 'S196 1.28.1', 'S214 p. 93; S199 p. 113')
E('PW-EC72', 'PW-EC-HAN', (5, 5), 'Drawing off to the open sea', 'Out to sea, south-east of Heraclea Minoa', (FE(-3.0, -6.5), FE(-5.0, -7.5)), EC_DRAWN + 'Drawn out to sea; how far is not said.',
  'Polybius 1.28.8-9: Hanno\'s ships, attacked in front and from behind and surrounded, gave way and withdrew toward the open sea.', 'S196 1.28.8-9', 'S214 p. 96; S199 p. 113')
E('PW-EC80', 'PW-EC-LEFT', (1, 2), 'The left of the whole, by the land and at an angle to the line', 'Inshore, south-east of Heraclea Minoa', (FE(3.0, 2.0), FE(1.6, 4.4)),
  EC_DRAWN + EC_LINE + 'Drawn angled forward of the line (Lazenby, S214 p. 93: the left was ahead of the centre). Polybius does not name its commander.', W_CLINE, 'S196 1.27.3-4; S214 pp. 90, 93', 'S214 pp. 90-93; S199 pp. 112-113')
E('PW-EC81', 'PW-EC-LEFT', (3, 4), 'In line against the third squadron, hemming it against the shore', 'Close inshore, south-east of Heraclea Minoa', (FE(-0.8, 3.9), FE(-3.4, 4.1)),
  EC_DRAWN + 'Drawn to seaward of the third squadron.', W_LEFT, 'S196 1.28.2, 1.28.10-11', 'S214 pp. 93, 96; S199 pp. 113-114')
E('PW-EC82', 'PW-EC-LEFT', (5, 5), 'Caught between the third squadron and the consuls; a few ships slip away along the shore', 'Close inshore, south-east of Heraclea Minoa', FE(1.6, 4.9),
  EC_DRAWN + 'The few that got away, drawn up the coast toward Heraclea: Polybius says along the shore (1.28.12), not which way.', W_END2, 'S196 1.28.12', 'S214 p. 96; S199 p. 114',
  callout='Fifty ships of the Carthaginian left are taken with their crews; a few slip away along the shore.')

# ================================================================ THE AEGATES ISLANDS, 10 March 241 BCE (Roman calendar)
def A(pid, unit, ph, activity, place, geom, basis, src, wording, pages, cross, **kw): P('AEGATES', pid, unit, ph, activity, place, geom, basis, src, wording, pages, cross, **kw)
AE_FIND = ('The fight is drawn on the ground where the survey found the rams: the main concentration of wreckage, about 4 km2 at 70 to 90 m (S222), about 7 km north-west of Levanzo (S223). '
           'No coordinates were read: the point is set from that distance and bearing, good to about 3 km. The lie and the length of the line are drawn, about 30 m a ship. ')
NAMED = 'The island Polybius names, at the point of the names index (%s); which shore the fleet lay off is not said, and the point is drawn off its %s side.'
A('PW-AE01', 'PW-AE-ROM', (1, 1), 'Lying at Aegusa with picked soldiers on board; the pilots told the fight will be next day', 'Off Aegusa (modern Favignana)', (37.957, 12.322),
  NAMED % ('PN-AEGUSA', 'north'), 'S196; S214; S201', 'Polybius 1.60.4-5: Lutatius took the best of the land force on board and sailed to the island of Aegusa, which lies before Lilybaeum; there he told the '
  'pilots there would be a battle the next day.', 'S196 1.60.4-5; S214 p. 155; S201 p. 163', 'S214 p. 155; S201 p. 163; S199 p. 124', method='stated', csrc='named_place', prec=4000)
A('PW-AE02', 'PW-AE-ROM', (2, 2), 'Putting out into a head sea, masts and sails left behind, to bar the way to Eryx', 'West of Phorbantia (modern Levanzo)', (37.998, 12.285),
  'Drawn between Aegusa and the find ground. The course is not in a source read (PWH-44).', 'S196; S214', 'Polybius 1.60.6-9: at dawn the wind blew strong and fair for the enemy and the sea was rough; '
  'Lutatius weighed fighting now, against ships still laden, or later against ships lightened and carrying Barca and his men; seeing the enemy under full sail, he put out.', 'S196 1.60.6-9; S214 pp. 155-156', 'S214 pp. 155-156; S199 p. 124')
A('PW-AE03', 'PW-AE-ROM', (3, 4), 'In a single line, prows to the enemy, across the Carthaginian course; then ramming and boarding', 'North-west of Phorbantia (modern Levanzo), where the rams lie',
  ((38.082, 12.279), (38.028, 12.273)), AE_FIND, 'S196; S222; S223; S214', 'Polybius 1.60.10-1.61.1: the crews mastered the swell and the fleet formed a single line, prows to the enemy. 1.61.3-5: the Roman '
  'ships were stripped for battle and their crews trained; the Carthaginian ships were laden and their crews raw.', 'S196 1.60.10-1.61.5; S214 p. 156; S222 ch. 16; S223', 'S214 p. 156; S199 pp. 124-125; S210',
  cconf='medium', csrc='survey', callout='A single Roman line bars the way. Fifty Carthaginian ships are sunk and seventy taken with their crews (Polybius).')
A('PW-AE04', 'PW-AE-ROM', (5, 5), 'To the army at Lilybaeum, with the prizes and the prisoners', 'Off Lilybaeum (modern Marsala)', (37.806, 12.405),
  'The harbour Polybius names, at the point of the names index (PN-LILYBAEUM), drawn just off the shore. The way there is drawn west and south of Aegusa (route RPW-AE1): not in a source.',
  'S196; S214', 'Polybius 1.61.8: the Roman commander sailed to Lilybaeum, to the army, and there saw to the captured ships and men: nearly ten thousand prisoners.', 'S196 1.61.8; S214 p. 157', 'S214 p. 157; S201 p. 163',
  method='stated', csrc='named_place', prec=4000)
A('PW-AE10', 'PW-AE-CAR', (1, 1), 'At anchor at the Holy Isle, laden with grain and stores for the army at Eryx', 'Off Hiera, the Holy Isle (modern Marettimo)', (37.975, 12.092),
  NAMED % ('PN-HIERA', 'east'), 'S196; S214; S201', 'Polybius 1.60.2-3: Hanno, the ships laden with grain and stores, put in at the island called Holy, meaning to cross unseen to Eryx, unload, '
  'take on the best mercenaries and Barca, and then fight.', 'S196 1.60.2-3; S214 p. 155; S201 p. 163', 'S214 p. 155; S201 p. 163; S199 pp. 123-124', method='stated', csrc='named_place', prec=4000)
A('PW-AE11', 'PW-AE-CAR', (2, 2), 'Under sail for Eryx with a strong following wind', 'North-east of Hiera (modern Marettimo)', (38.012, 12.150),
  'Drawn between the Holy Isle and the find ground. The course is not in a source read.', 'S196; S214', 'Polybius 1.60.6, 1.60.9: at dawn a strong wind blew fair for the Carthaginians, who were seen '
  'running under full sail. He does not say from which quarter (PWH-43).', 'S196 1.60.6, 1.60.9; S214 p. 155', 'S214 p. 155; S199 p. 124')
A('PW-AE12', 'PW-AE-CAR', (3, 3), 'Finding the way barred: masts lowered, closing with the Roman line', 'North-west of Phorbantia (modern Levanzo)', ((38.080, 12.218), (38.030, 12.212)),
  AE_FIND + 'Drawn a few kilometres short of the Roman line.', 'S196; S214', 'Polybius 1.61.1: the Carthaginians, seeing the Romans across their passage, lowered their masts, cheered one another on from ship to ship, and closed.',
  'S196 1.61.1; S214 p. 156', 'S214 p. 156; S199 pp. 124-125')
A('PW-AE13', 'PW-AE-CAR', (4, 4), 'Fighting laden, with raw crews; beaten', 'North-west of Phorbantia (modern Levanzo), where the rams lie', ((38.080, 12.262), (38.030, 12.256)),
  AE_FIND, 'S196; S222; S223; S214', 'Polybius 1.61.2-6: the laden ships and untrained crews were quickly worsted; fifty ships were sunk and seventy taken with their crews.',
  'S196 1.61.2-6; S214 p. 156; S222 ch. 16; S223', 'S214 p. 156; S199 p. 125; S210', cconf='medium', csrc='survey')
A('PW-AE14', 'PW-AE-CAR', (5, 5), 'The survivors, masts raised again, run back before a wind that has shifted', 'Off Hiera, the Holy Isle (modern Marettimo)', (37.975, 12.092),
  NAMED % ('PN-HIERA', 'east'), 'S196; S214', 'Polybius 1.61.7: the rest raised their masts and, with a fair wind, got back to the Holy Isle, the wind having by good luck gone round to help them.',
  'S196 1.61.7; S214 p. 156', 'S214 p. 156; S199 p. 125', method='stated', csrc='named_place', prec=4000)
ROUTES = [dict(route_id='RPW-AE1', campaign_id=CAMP, battle_id='AEGATES', unit_id='PW-AE-ROM', kind='sea', start=None, end=None, from_pos_id='PW-AE03', to_pos_id='PW-AE04',
               **{'waypoints (lat, lon; ...)': '38.05500, 12.27600; 37.97500, 12.23500; 37.89000, 12.26000; 37.84000, 12.36000; 37.80600, 12.40500'},
               source_ids='S196', source_wording='Polybius 1.61.8 says only that Lutatius sailed to Lilybaeum.', confidence='low',
               notes='Drawn west and south of Aegusa (Favignana), clear of the islands. Not from a source: a straight line would cross Favignana.', playback='yes')]

# ---------------------------------------------------------------- battles and phases
def battle_row(bid, name, lat, lon, src, notes, km):
    B = BATTLES[bid]
    return dict(battle_id=bid, campaign_id=CAMP, parent_battle_id=None, name=name, start_earliest=B['first'], start_latest=B['last'], end_earliest=B['first'], end_latest=B['last'], lat=lat, lon=lon,
                coord_precision='battle', coord_source=src, wikidata_qid=None, cdb90_id=None, war_atlas_slug=None, notes=notes, extent_km=km)
BATTLE_ROWS = [
    battle_row('MYLAE', 'Battle of Mylae', *BATTLES['MYLAE']['at'], 'Drawn in the gulf east of the Milazzo peninsula (PWH-41); the names index point PN-B-MYLAE is 8 to 9 km to the west-north-west, inside its own 10 km.',
               'Dated to the year only: the consulship of Duilius, 260 BCE (S199 p. 105; S201 p. 152). No season or day is in a source read. Wikidata id not looked up.', 14),
    battle_row('ECNOMUS', 'Battle of Cape Ecnomus', *BATTLES['ECNOMUS']['at'], 'Drawn off the coast south-east of Heraclea Minoa, the site Morgan adopted (PWH-13 b); the names index point PN-B-ECNOMUS is about 7 km away, inside its own 10 km.',
               'Dated to the summer of 256 BCE, the consulship of Manlius Vulso and Atilius Regulus (S214 pp. 81, 84; S201 p. 155); the summer is Lazenby\'s (p. 84) and rests on him alone. No day is in a source read. The battle keeps the name of the cape where the Roman army embarked. Wikidata id not looked up.', 18),
    battle_row('AEGATES', 'Battle of the Aegates Islands', *BATTLES['AEGATES']['at'], 'The ground where the survey found the rams (S222, S223; the names index point PN-B-AEGATES is within 600 m).',
               'Dated 10 March 241 BCE by the Roman calendar of the time (Eutropius 2.27.2, as Lazenby cites him, S214 p. 152; S201 p. 163; S199 p. 124); never converted (SR-44). Polybius gives no day. Wikidata id not looked up.', 30),
]
# phase id, n, label, text, basis, sources
PHASES = {
    'MYLAE': [
        (1, 'The fleets sight each other', 'Duilius brings the Roman fleet along the coast. The Carthaginians, who have been plundering the land of Mylae, put out with 130 ships and make straight for him in no order.',
         'Polybius 1.23.2-4. He gives the Romans no number. That the Romans came from Messana is presumed by Lazenby (p. 70) and Rankov (p. 153), not said by Polybius.', 'S196; S201; S214'),
        (2, 'The first thirty are boarded', 'The leading Carthaginian ships attack. The ravens, the Roman boarding bridges, drop onto their decks, and the soldiers cross. All thirty are taken with their crews, and Hannibal\'s flagship with them; he escapes in its boat.',
         'Polybius 1.23.5-7; Lazenby pp. 70-71.', 'S196; S214'),
        (3, 'The rest sail round', 'The rest of the Carthaginian fleet uses its speed to sail round the Roman ships and ram them from the side and the stern. The ravens swing to meet them.',
         'Polybius 1.23.8-9. A second Roman line behind the first is a modern suggestion, not in Polybius (Lazenby p. 71).', 'S196; S214'),
        (4, 'The Carthaginians break off', 'The Carthaginians give up and flee. Polybius counts fifty of their ships lost. He gives no Roman loss.',
         'Polybius 1.23.10. Later Roman writers give 31 taken and 13 or 14 sunk (Lazenby pp. 71-72).', 'S196; S214'),
    ],
    'ECNOMUS': [
        (1, 'The wedge and the long line', 'The Roman fleet, 330 ships on its way to Africa, comes up the coast in a wedge: two squadrons in file behind the consuls\' ships, a third across the base towing the horse transports, a fourth behind. '
         'The Carthaginians, 350 ships, meet it in one long line reaching out to sea, with their left wing by the land.', 'Polybius 1.25.7-9 and 1.26.10-1.27.6. The numbers are his; modern writers have thought them too high (Lazenby pp. 82-86).', 'S196; S214; S201'),
        (2, 'The centre gives way', 'The Romans drive at the thin Carthaginian centre. It runs, as ordered. The first two squadrons chase it; the third, towing, and the fourth are left behind.',
         'Polybius 1.27.7-9; Lazenby pp. 91-92.', 'S196; S214'),
        (3, 'Three fights at once', 'At a signal from Hamilcar the centre turns on its pursuers. Hanno\'s wing crosses the open sea and falls on the fourth squadron. The left wing attacks the third squadron, which casts off its tows. '
         'Three sea fights are going on, far apart.', 'Polybius 1.27.10-1.28.3; Lazenby p. 93.', 'S196; S214'),
        (4, 'Hamilcar flees; Regulus turns back', 'Hamilcar\'s ships break first. Manlius takes the prizes in tow; Regulus takes the sound ships of the second squadron back to the fourth. Hanno, now attacked from both sides, makes for the open sea.',
         'Polybius 1.28.6-9; Lazenby p. 96.', 'S196; S214'),
        (5, 'The third squadron freed', 'Both consuls come up to the third squadron, which the Carthaginian left has pinned against the shore but dares not close with. Fifty Carthaginian ships are taken there with their crews. '
         'In all Polybius counts 24 Roman ships sunk, and more than 30 Carthaginian sunk and 64 taken.', 'Polybius 1.28.10-14; Lazenby p. 96.', 'S196; S214'),
    ],
    'AEGATES': [
        (1, 'Hanno at the Holy Isle, Lutatius at Aegusa', 'A Carthaginian fleet under Hanno, laden with grain for the army at Eryx, puts in at the Holy Isle. Lutatius takes picked soldiers on board and crosses to Aegusa to stop it.',
         'Polybius 1.60.2-5. This is the day before the battle.', 'S196; S214; S201'),
        (2, 'Dawn: the wind and the decision', 'At dawn a strong wind blows fair for the Carthaginians, who come on under sail; the sea is rough. Lutatius decides to fight now, while their ships are still laden, and puts out.',
         'Polybius 1.60.6-9. He does not say which way the wind blew; Lazenby (p. 155) and Goldsworthy (p. 124) have it from the west.', 'S196; S214; S199'),
        (3, 'A line across their course', 'The Roman crews master the swell and form a single line, prows to the enemy. The Carthaginians lower their masts and close.',
         'Polybius 1.60.10-1.61.1.', 'S196; S214'),
        (4, 'The fight', 'The Roman ships are stripped for battle and their crews trained; the Carthaginian ships are laden and their crews raw. Fifty Carthaginian ships are sunk and seventy taken with their crews.',
         'Polybius 1.61.2-6. Other writers give other figures (PWH-36). The fight is drawn where the rams lie on the sea floor (S222, S223).', 'S196; S214; S222; S223'),
        (5, 'The wind shifts', 'The wind goes round, and the surviving Carthaginian ships raise their masts and run back to the Holy Isle. Lutatius sails to Lilybaeum with nearly ten thousand prisoners.',
         'Polybius 1.61.7-8; Lazenby pp. 156-157.', 'S196; S214'),
    ],
}

# ---------------------------------------------------------------- order of battle
# unit_id, name, map label, side, nation, echelon, sources, notes, parent, commander, strength, assignment sources, battle
UNITS = [
    ('PW-MY-ROM', 'The Roman fleet under Duilius', 'Duilius', ROM, 'Rome', 'Fleet', 'S196; S214; S201', 'The first Roman battle fleet, its ships fitted with the raven (Polybius 1.22). Drawn as one symbol: Polybius gives it no squadrons and no formation.',
     None, 'C. Duilius, consul', 'Not given by Polybius, and none is put here. 100 quinqueremes and 20 triremes had been built (1.20.9) and 17 were lost at Lipara (1.21.4); Lazenby (p. 70) reasons that no more than 103 of the new ships can have been there, with prizes and allied ships besides.', 'S196; S214', 'MYLAE'),
    ('PW-MY-CAR', 'The Carthaginian fleet under Hannibal', 'Hannibal\'s fleet', CAR, 'Carthage', 'Fleet', 'S196; S214', 'Not drawn itself: its two parts are.', None, 'Hannibal', '130 ships (Polybius 1.23.3).', 'S196; S214', 'MYLAE'),
    ('PW-MY-VAN', 'The leading thirty Carthaginian ships', 'Leading thirty', CAR, 'Carthage', 'Squadron', 'S196; S214', 'Not a squadron by any ancient name: the thirty ships that reached the Romans first and were taken (Polybius 1.23.7).',
     'PW-MY-CAR', None, 'Thirty ships (Polybius 1.23.7).', 'S196', 'MYLAE'),
    ('PW-MY-FLAG', 'Hannibal\'s flagship, a seven', 'Hannibal', CAR, 'Carthage', 'Squadron', 'S196; S214', 'A seven-banked ship that had been King Pyrrhus\'s (Polybius 1.23.4). One ship.', 'PW-MY-CAR', 'Hannibal', 'One ship.', 'S196', 'MYLAE'),
    ('PW-MY-MAIN', 'The rest of the Carthaginian fleet', 'Carthaginian main body', CAR, 'Carthage', 'Squadron', 'S196; S214', 'The ships that came up after the first thirty (Polybius 1.23.8).', 'PW-MY-CAR', None,
     'A hundred ships: 130 less the first thirty (Polybius 1.23.3, 1.23.7).', 'S196', 'MYLAE'),
    ('PW-EC-ROM', 'The Roman fleet under the consuls Manlius and Regulus', 'Roman fleet', ROM, 'Rome', 'Fleet', 'S196; S214; S201', 'Not drawn itself: its squadrons are. Bound for Africa with the army on board.', None,
     'L. Manlius Vulso and M. Atilius Regulus, consuls', '330 decked ships (Polybius 1.25.7); about 140,000 men at 300 rowers and 120 soldiers a ship (1.26.7). Modern writers have thought the figures too high (Lazenby pp. 82-86): PWH-27.', 'S196; S214', 'ECNOMUS'),
    ('PW-EC-MANL', 'The flagship of the consul Manlius, a six', 'Manlius', ROM, 'Rome', 'Squadron', 'S196; S214', 'One of the two six-banked ships at the apex of the wedge (Polybius 1.26.11). One ship.', 'PW-EC-ROM', 'L. Manlius Vulso, consul', 'One ship.', 'S196', 'ECNOMUS'),
    ('PW-EC-REG', 'The flagship of the consul Regulus, a six', 'Regulus', ROM, 'Rome', 'Squadron', 'S196; S214', 'One of the two six-banked ships at the apex of the wedge (Polybius 1.26.11). One ship.', 'PW-EC-ROM', 'M. Atilius Regulus, consul', 'One ship.', 'S196', 'ECNOMUS'),
    ('PW-EC-SQ1', 'The first squadron (the first legion)', '1st squadron', ROM, 'Rome', 'Squadron', 'S196; S214', 'Polybius calls each of the four parts both a legion and a squadron (1.26.6).', 'PW-EC-ROM', 'L. Manlius Vulso (Lazenby p. 87, probably)',
     'Not given. Lazenby (p. 90) thinks the first and second the largest of the four.', 'S196; S214', 'ECNOMUS'),
    ('PW-EC-SQ2', 'The second squadron (the second legion)', '2nd squadron', ROM, 'Rome', 'Squadron', 'S196; S214', 'Polybius 1.26.6, 1.26.12.', 'PW-EC-ROM', 'M. Atilius Regulus (Lazenby p. 87, probably)',
     'Not given. Lazenby (p. 90) thinks the first and second the largest of the four.', 'S196; S214', 'ECNOMUS'),
    ('PW-EC-SQ3', 'The third squadron (the third legion), towing the horse transports', '3rd squadron', ROM, 'Rome', 'Squadron', 'S196; S214', 'Polybius 1.26.13-14.', 'PW-EC-ROM', None, 'Not given. Lazenby (p. 90) thinks it probably the smallest.', 'S196; S214', 'ECNOMUS'),
    ('PW-EC-TRAN', 'The horse transports', 'Horse transports', ROM, 'Rome', 'Squadron', 'S196; S214', 'Towed by the third squadron (Polybius 1.26.14); cast off when it was attacked (1.28.2).', 'PW-EC-ROM', None, 'Not given.', 'S196', 'ECNOMUS'),
    ('PW-EC-SQ4', 'The fourth squadron, called the triarii', '4th squadron (triarii)', ROM, 'Rome', 'Squadron', 'S196; S214', 'Named after the third line of a legion (Polybius 1.26.6, 1.26.15).', 'PW-EC-ROM', None, 'Not given.', 'S196', 'ECNOMUS'),
    ('PW-EC-CAR', 'The Carthaginian fleet under Hanno and Hamilcar', 'Carthaginian fleet', CAR, 'Carthage', 'Fleet', 'S196; S214; S201', 'Not drawn itself: its three bodies are.', None, 'Hanno and Hamilcar',
     '350 decked ships (Polybius 1.25.9); over 150,000 men by his reckoning (1.26.8). PWH-27.', 'S196; S214', 'ECNOMUS'),
    ('PW-EC-CEN', 'The Carthaginian centre under Hamilcar', 'Hamilcar (centre)', CAR, 'Carthage', 'Squadron', 'S196; S214', 'Polybius gives Hamilcar the left, fighting in the centre of the whole line (1.27.6).', 'PW-EC-CAR', 'Hamilcar',
     'Not given. Three of the fleet\'s four parts were in the long line (Polybius 1.27.3); how they were shared between the centre and Hanno\'s wing is not said.', 'S196; S214', 'ECNOMUS'),
    ('PW-EC-HAN', 'The Carthaginian right wing under Hanno', 'Hanno (right wing)', CAR, 'Carthage', 'Squadron', 'S196; S214', 'The fastest quinqueremes, placed to outflank (Polybius 1.27.5).', 'PW-EC-CAR', 'Hanno',
     'Not given. Three of the fleet\'s four parts were in the long line (Polybius 1.27.3); how they were shared between the centre and Hanno\'s wing is not said.', 'S196; S214', 'ECNOMUS'),
    ('PW-EC-LEFT', 'The Carthaginian left wing, by the land', 'Left wing', CAR, 'Carthage', 'Squadron', 'S196; S214', 'The fourth part of the fleet (Polybius 1.27.3-4). Its commander is not named.', 'PW-EC-CAR', None,
     'A quarter of the fleet (Polybius 1.27.3); about 90 ships as Lazenby reckons it (p. 90).', 'S196; S214', 'ECNOMUS'),
    ('PW-AE-ROM', 'The Roman fleet under Lutatius Catulus', 'Lutatius', ROM, 'Rome', 'Fleet', 'S196; S214; S201',
     'Built by private loans on the model of the blockade-runner called the Rhodian (Polybius 1.59.6-8). The praetor Q. Valerius Falto was with it and later claimed the command had been his on the day (Valerius Maximus 2.8.2, as Lazenby cites him, p. 156).',
     None, 'C. Lutatius Catulus (consul of 242), with the praetor Q. Valerius Falto', '200 quinqueremes (Polybius 1.59.8). Diodorus gives 300 warships and 700 transports (24.11.1, as Lazenby cites him, p. 150).', 'S196; S214', 'AEGATES'),
    ('PW-AE-CAR', 'The Carthaginian relief fleet under Hanno', 'Hanno', CAR, 'Carthage', 'Fleet', 'S196; S214; S199',
     'Laden with grain and stores for Hamilcar Barca\'s army at Eryx, with crews newly raised (Polybius 1.60.2-3, 1.61.4).', None, 'Hanno',
     'Not given by Polybius. Diodorus gives 250 warships (as Lazenby cites him, pp. 153-155; Goldsworthy p. 124); later Roman writers 400 ships. PWH-36.', 'S196; S214; S199', 'AEGATES'),
]
# track: unit, hide after its last row, loose
TRACKS = {'PW-MY-ROM': (None, None), 'PW-MY-VAN': ('yes', 'yes'), 'PW-MY-FLAG': ('yes', None), 'PW-MY-MAIN': (None, 'yes'),
          'PW-EC-MANL': (None, None), 'PW-EC-REG': (None, None), 'PW-EC-SQ1': (None, None), 'PW-EC-SQ2': (None, None), 'PW-EC-SQ3': (None, None), 'PW-EC-TRAN': (None, None), 'PW-EC-SQ4': (None, None),
          'PW-EC-CEN': ('yes', None), 'PW-EC-HAN': (None, None), 'PW-EC-LEFT': (None, None), 'PW-AE-ROM': (None, None), 'PW-AE-CAR': (None, None)}

# ---------------------------------------------------------------- events: id, battle, phase, name, summary, rows, sources, label
EVENTS = [
    ('PWE-MY1', 'MYLAE', 1, 'The fleets sight each other', 'Hearing that the Carthaginians are plundering the land of Mylae (modern Milazzo), the consul Duilius sails with the whole Roman fleet. Hannibal puts out with 130 ships and makes straight for him, prow-on and in no order.', 'PW-MY01; PW-MY10; PW-MY15; PW-MY20', 'S196; S214; S201', 'The fleets meet'),
    ('PWE-MY2', 'MYLAE', 2, 'The ravens: thirty ships taken', 'The first thirty Carthaginian ships to arrive are held fast by the ravens and boarded. All are taken with their crews, and Hannibal\'s seven-banked flagship with them; he gets away in its boat.', 'PW-MY02; PW-MY11; PW-MY16', 'S196; S214', 'Thirty taken'),
    ('PWE-MY3', 'MYLAE', 3, 'The rest sail round', 'The rest of the Carthaginian fleet, trusting its speed, sails round to ram the Romans from the side and the stern. The ravens swing round to meet them.', 'PW-MY02; PW-MY22', 'S196; S214', 'Sailing round'),
    ('PWE-MY4', 'MYLAE', 4, 'The Carthaginians break off', 'The Carthaginians turn and flee. Polybius counts fifty of their ships lost and gives no Roman loss: Rome\'s first victory at sea.', 'PW-MY02; PW-MY23', 'S196; S214', 'Flight'),
    ('PWE-EC1', 'ECNOMUS', 1, 'The wedge and the long line', 'The Roman fleet, on its way to Africa, comes up the coast in a wedge with its horse transports in tow. The Carthaginians, come down from Heraclea Minoa, spread across its course in one long line, the right wing far out to sea and the left by the land.', 'PW-EC01; PW-EC05; PW-EC10; PW-EC20; PW-EC30; PW-EC40; PW-EC50; PW-EC60; PW-EC70; PW-EC80', 'S196; S214; S201', 'The fleets meet'),
    ('PWE-EC2', 'ECNOMUS', 2, 'The centre gives way', 'The Romans attack the thin Carthaginian centre, which turns and runs as it was ordered to. The first two squadrons chase it; the third, towing the transports, and the fourth fall behind.', 'PW-EC02; PW-EC06; PW-EC11; PW-EC21; PW-EC61', 'S196; S214', 'The centre runs'),
    ('PWE-EC3', 'ECNOMUS', 3, 'Three fights at once', 'At Hamilcar\'s signal the centre turns on its pursuers. Hanno crosses the open sea and falls on the fourth squadron; the left wing attacks the third, which casts off the transports and is driven against the shore.', 'PW-EC12; PW-EC22; PW-EC62; PW-EC52; PW-EC71; PW-EC32; PW-EC81', 'S196; S214', 'Three fights'),
    ('PWE-EC4', 'ECNOMUS', 4, 'Hamilcar flees; Regulus turns back', 'Hamilcar\'s ships are the first to break. Manlius secures the prizes; Regulus takes the sound ships of the second squadron back to the fourth, and Hanno, attacked from both sides, draws off to the open sea.', 'PW-EC63; PW-EC03; PW-EC08; PW-EC23; PW-EC71', 'S196; S214', 'Hamilcar flees'),
    ('PWE-EC5', 'ECNOMUS', 5, 'The third squadron freed', 'Both consuls fall on the Carthaginian left, which has the third squadron pinned against the shore. Fifty ships are taken there. Polybius counts 24 Roman ships sunk, and over 30 Carthaginian sunk and 64 taken. The way to Africa is open.', 'PW-EC04; PW-EC09; PW-EC13; PW-EC24; PW-EC32; PW-EC82; PW-EC72', 'S196; S214', 'The end'),
    ('PWE-AE1', 'AEGATES', 1, 'Hanno at the Holy Isle, Lutatius at Aegusa', 'Hanno\'s fleet, laden with grain for the army at Eryx (modern Erice), puts in at the Holy Isle (modern Marettimo). Lutatius takes picked soldiers on board and crosses to Aegusa (modern Favignana) to bar the way.', 'PW-AE01; PW-AE10', 'S196; S214; S201', 'The eve'),
    ('PWE-AE2', 'AEGATES', 2, 'Dawn: the wind and the decision', 'At dawn the wind is strong and fair for the Carthaginians and the sea is rough. Lutatius decides it is better to fight laden ships now than lightened ships with Barca\'s soldiers later, and puts out.', 'PW-AE02; PW-AE11', 'S196; S214; S199', 'Lutatius puts out'),
    ('PWE-AE3', 'AEGATES', 3, 'A line across their course', 'The Roman fleet forms a single line, prows to the enemy. The Carthaginians, finding the way barred, lower their masts and close.', 'PW-AE03; PW-AE12', 'S196; S214', 'The way barred'),
    ('PWE-AE4', 'AEGATES', 4, 'The fight', 'The trained Roman crews, in ships stripped for battle, beat the laden Carthaginian ships quickly. Polybius counts fifty sunk and seventy taken with their crews.', 'PW-AE03; PW-AE13', 'S196; S214; S222; S223', 'The fight'),
    ('PWE-AE5', 'AEGATES', 5, 'The wind shifts', 'The wind goes round and the surviving Carthaginian ships run back to the Holy Isle. Lutatius sails to Lilybaeum (modern Marsala) with nearly ten thousand prisoners. Carthage can no longer supply its army in Sicily, and asks for peace.', 'PW-AE04; PW-AE14', 'S196; S214', 'The end'),
]

# ---------------------------------------------------------------- hypotheses
HIST = 'Session 6 (Fable), 30 Nov 2026: written with the battle rows.'
def Hy(hid, battle, qn, a, b, c, ev_for, ev_against, adopted, because, conf, rows, srcs, nxt, alt=None, status='Proposed', by='Claude (session default); Morgan to confirm', history=HIST):
    r = dict(hypothesis_id=hid, battle_id=battle, question=qn, reading_a=a, reading_b=b, reading_c=c, evidence_for=ev_for, evidence_against=ev_against, adopted_reading=adopted, adopted_because=because,
             confidence=conf, status=status, decided_by=by, decided_on=TODAY, reviewed_on=TODAY, rows=rows, source_ids=srcs, next_step=nxt, history=history)
    if alt: r.update(alt_playback=alt[0], alt_kind=alt[1], alt_readings=alt[2])
    return r
HYP_UPDATE = [   # rows already on the sheet (Session 3)
    Hy('PWH-13', 'ECNOMUS', 'Where was the sea battle called Ecnomus (256 BCE) fought?',
       'a) Off Ecnomus (Licata): the conventional reading; Goldsworthy\'s map (p. 110) draws it there.',
       'b) Off Heraclea Minoa: Rankov (Hoyos p. 156), after Zonaras 8.12; Polybius names Ecnomus only as where the Roman land force waited (1.25.8).', None,
       'Polybius 1.25.8: Ecnomus is where the army was. 1.25.9: the Carthaginian fleet anchored off Heraclea Minoa. 1.27.1-2: the Carthaginians embarked after their commanders had addressed them. Rankov (p. 156): the Romans would not have gone into battle towing horse transports with the enemy at hand, so the fight was up the coast, where Zonaras has it.',
       'Zonaras is a twelfth-century summary and was read here only as Rankov cites him. Rankov puts Heraclea 30 miles south-west of Selinus, a slip for south-east. The battle has always been called Ecnomus.',
       'b) off Heraclea Minoa, low', 'The only ancient placing (Zonaras) and the only scholar who argues the site from the texts (Rankov). Decided by Morgan, 30 Nov 2026. The battle keeps its name.', 'low',
       'PN-B-ECNOMUS; ' + '; '.join(p for p in ROWS['ECNOMUS']), 'S196; S201; S214; S199', 'Read Zonaras 8.12 itself (S216 comes with Session 7).',
       alt=('ecnomus', 'site', 'Off Ecnomus (Licata), as Goldsworthy draws it: 37.050, 13.920'), status='Decided', by='Morgan',
       history='Session 3 (Opus), 30 Nov 2026: readings laid out. Session 5 (Opus): Morgan decided b the same evening. Session 6 (Fable): the battle drawn there; every position rated low.'),
    Hy('PWH-16', 'AEGATES', 'Where was the battle of the Aegates Islands (241 BCE)?',
       'a) About 7 km north-west of Levanzo, at 70 to 95 m, where the rams and helmets lie: the survey of 2005-2019 (S222), Gravina and others (S223), Tusa and Royal 2012 (S204), MaSS (S210).',
       'b) Between Marettimo (Hiera) and Favignana (Aegusa), the reading taken from Polybius before the finds (cited by S204: not read).', None,
       'S222: the main concentration of battle wreckage over about 4 km2 at 70 to 90 m in a survey of 270 km2; 23 rams by 2019. S223: a ram raised about 7 km north-west of Levanzo. Polybius 1.60.3: Hanno meant to cross from Hiera to Eryx, a course that passes north of Levanzo.',
       'The finds may mark one part of the fight only. Polybius has Lutatius at Aegusa (Favignana), about 15 km south of the finds (PWH-44). No coordinates were read, and S204 and S222 are not yet read in full.',
       'a) the seabed site, drawn as a soft area of the published size', 'Physical evidence on the sea floor, published by the survey; two sources give the distance and the depth.', 'medium',
       'PN-B-AEGATES; PW-AE03; PW-AE12; PW-AE13', 'S196; S204; S210; S222; S223', 'Read Tusa and Royal 2012 and the 2021 chapter in full for the site plan (PWG-11).',
       alt=('aegates', 'site', 'Between Marettimo and Favignana (before the finds): 37.950, 12.200'),
       history='Session 3 (Opus), 30 Nov 2026: readings laid out. Session 6 (Fable): the survey\'s chapter of 2021 and a second source for the distance added; the find ground drawn on the local sheet.'),
]
HYP = [
    Hy('PWH-21', 'MYLAE', 'Mylae, 260: the fleets and the losses',
       'a) Carthaginian 130 ships (Polybius 1.23.3); Roman not given by Polybius: at most about 103 of the new ships, with prizes and allied ships besides (Lazenby p. 70). Losses: fifty Carthaginian ships, the first thirty among them (1.23.7, 1.23.10).',
       'b) 200 Carthaginian ships (Diodorus, as Goldsworthy reports him, p. 107, thinking 130 the likelier); Goldsworthy supposes the Romans had what was left of their first 120 (p. 107).',
       'c) Losses in later Roman writers: 31 taken and 13 or 14 sunk, 7,000 killed and 3,000 taken (Orosius 4.7.10 and Eutropius 2.20, as Lazenby cites them, pp. 71-72).',
       'Polybius is the earliest account and the one the modern books follow.', 'Polybius gives no Roman figure at all.',
       'a) Polybius. No Roman number is shown anywhere: the unit\'s record says why.', 'Morgan, 30 Nov 2026: do not invent a Roman figure.', 'low', 'PW-MY01; PW-MY10; PW-MY20', 'S196; S214; S199', 'Read Diodorus 23.10 itself when S215 is loaded (Session 7).',
       history='Session 5 (Opus), 30 Nov 2026: readings laid out for Session 6. ' + HIST),
    Hy('PWH-27', 'ECNOMUS', 'Ecnomus, 256: the size of the fleets',
       'a) 330 Roman and 350 Carthaginian decked ships (Polybius 1.25.7, 1.25.9). Lazenby argues for them (pp. 82-86) and takes them as correct (p. 84).',
       'b) About a hundred fewer on each side: modern reductions, reported by Lazenby (p. 82) and by Goldsworthy (p. 111), who allows the ancient figures may be inflated but finds no guide to the true ones.', 'c) 350 Roman (Appian, as Session 5 read him; not read again here).',
       'Polybius\'s own reckoning of the crews (1.26.7-8) follows from his ship numbers.', 'The numbers would make this the largest sea battle on record, which is why they have been doubted.',
       'a) Polybius, in the phase text and on the fleets\' records; no number on a squadron.', 'Lazenby accepts Polybius and Goldsworthy offers nothing to put in his place; no squadron\'s strength is in any source.', 'low', 'PW-EC10; PW-EC60', 'S196; S214; S199', 'None.',
       history='Session 5 (Opus), 30 Nov 2026: readings laid out for Session 6. ' + HIST),
    Hy('PWH-36', 'AEGATES', 'The Aegates, 241: the numbers and the day',
       'a) Polybius 1.61.6-8: fifty Carthaginian ships sunk and seventy taken with their crews; nearly 10,000 prisoners; no size for the Carthaginian fleet; no day. Roman fleet 200 quinqueremes (1.59.8).',
       'b) Diodorus (as Lazenby cites him, pp. 150, 153-156): 250 Carthaginian warships; 117 lost, 20 of them with their crews; Roman losses 30 sunk and 50 disabled; 300 Roman warships.',
       'c) Eutropius and Orosius (as Lazenby cites them, pp. 153-155): 400 ships, 63 taken, 125 sunk, 32,000 prisoners. The day, 10 March, is Eutropius\'s (2.27.2; Lazenby p. 152; Rankov p. 163; Goldsworthy p. 124).',
       'Polybius is the earliest; the day comes only from the later Roman tradition.', 'The seabed finds do not settle the numbers.',
       'a) Polybius for the losses; no Carthaginian total on the map; the day printed as 10 Mar 241 BCE with the words Roman calendar beside it (SR-44).', 'Morgan, 30 Nov 2026, on the date. The losses follow the earliest account.', 'low', 'PW-AE03; PW-AE13', 'S196; S214; S201; S199',
       'Read Diodorus 24.11 itself when S215 is loaded (Session 7).', history='Session 5 (Opus), 30 Nov 2026: readings laid out for Session 6. ' + HIST),
    Hy('PWH-40', 'ECNOMUS', 'Ecnomus: which squadron was on which side of the wedge, and which consul led it?',
       'a) The first squadron on the right, toward the land, behind Manlius; the second on the left, to seaward, behind Regulus (Lazenby p. 87: probably Manlius on the right).', 'b) The other way round.', None,
       'Polybius 1.28.7: at the end Regulus took the sound ships of the second squadron to the triarii, so the second was his. Lazenby (p. 96) writes of Manlius Vulso\'s first squadron.', 'Polybius 1.26.11-12 names the consuls and the squadrons in order but not their sides.',
       'a)', 'Lazenby\'s reading; it also fits the land being on the Roman right as they sailed up the coast.', 'low', 'PW-EC01; PW-EC05; PW-EC10; PW-EC20', 'S196; S214', 'None.'),
    Hy('PWH-41', 'MYLAE', 'Mylae: on which side of the Milazzo peninsula was the fight?',
       'a) In the gulf east of the peninsula, between the Romans coming from Messana and the land of Mylae.', 'b) North-west of the cape, where the names index set its point by hand (PN-B-MYLAE).', None,
       'Polybius 1.23.2-3: the Carthaginians were plundering the land of Mylae and put out when they saw the Romans. Lazenby (p. 70) and Rankov (p. 153): the Roman fleet was presumably at Messana. Rankov (p. 154): the Carthaginians had put in at Mylae, about 25 miles away. The Romans therefore came from the east.',
       'No source says where on the water. Nothing has been found on the sea floor (PWG-12).', 'a) the gulf, low', 'It follows from where each fleet came from; it is inference, not a source\'s placing.', 'low',
       'PN-B-MYLAE; ' + '; '.join(ROWS['MYLAE']), 'S196; S201; S214', 'If Morgan agrees, move the names index point into the gulf (PWG-13).', alt=('mylae', 'site', 'North-west of the cape (the names index point): 38.270, 15.200')),
    Hy('PWH-42', 'MYLAE', 'Mylae: how were the Roman ships drawn up?',
       'a) Not known: Polybius gives no formation. Drawn as one line.', 'b) Two lines, the second covering the sterns of the first (a modern suggestion Lazenby reports, p. 71, and does not find in Polybius).', None,
       'Polybius 1.23.9: the ravens met attacks from every side.', 'Nothing in Polybius.', 'a) one line, drawn', 'A second line would be a second invention.', 'low', 'PW-MY01; PW-MY02', 'S196; S214', 'None.'),
    Hy('PWH-43', 'AEGATES', 'The Aegates: which way did the wind blow?',
       'a) From the west at dawn, going round to the east afterwards (Lazenby pp. 155-156; Goldsworthy pp. 124-125).', 'b) Not stated: Polybius says only that it was fair for the Carthaginians and later shifted in their favour again (1.60.6, 1.61.7).', None,
       'A wind fair for a fleet sailing from Marettimo to Eryx blows from the west; one fair for the run back blows from the east.', 'It is a deduction from the courses, not a statement in Polybius.',
       'a) in the phase text, named as the modern books\' reading', 'Two modern books agree and the deduction is sound.', 'medium', 'PW-AE11; PW-AE14', 'S196; S214; S199', 'None.'),
    Hy('PWH-44', 'AEGATES', 'The Aegates: how did the Roman fleet come to fight north-west of Levanzo when Polybius has it at Aegusa?',
       'a) It lay at Aegusa (Favignana) overnight and put out at dawn to the north-west, past Levanzo (drawn).', 'b) It lay somewhere nearer the finds; the survey\'s publications discuss the anchorage (S204, S222: not read in full).', None,
       'Polybius 1.60.4 names Aegusa.', 'The finds lie about 15 km north of Favignana and 7 km north-west of Levanzo.', 'a) drawn, low', 'Polybius is the only source read on it.', 'low', 'PW-AE01; PW-AE02', 'S196; S222', 'Read S204 and S222 in full (PWG-11).'),
]
GAPS = [
    ('PWG-10', None, 'No shoals, and no depth lines shallower than 100 m, on the three sea sheets', 'The only sea floor that could be reached from the workspace is NOAA\'s ETOPO1 grid through the elevation tiles, a value about every 1.8 km: at the Aegates find ground it reads about 45 m where the survey measured 70 to 95 m. The 100 and 200 m lines are drawn, rated low, and may lie 2 to 3 km out.',
     'Fetch EMODnet bathymetry (about 115 m cells, CC BY) or read the nautical charts, and redraw the depth lines and the shoals off Trapani and Marsala.'),
    ('PWG-11', 'AEGATES', 'Tusa and Royal 2012 (S204) and the survey\'s 2021 chapter (S222) are not read in full', 'The find ground is a circle of the published area set from a published distance and bearing, good to about 3 km. The site plan, the sectors and the positions of the rams are not used.',
     'Read both (S204 is open on the journal\'s site, which needed an approval Morgan was not there to give; S222 is in Cranfield\'s repository) and set the find ground from the plan.'),
    ('PWG-12', None, 'No seabed evidence for Mylae or Ecnomus', 'Both sites rest on the texts alone; a search on 30 Nov 2026 found no published finds for either.', 'Search again when the chapter is revised.'),
    ('PWG-13', 'MYLAE', 'The names index point for Mylae (PN-B-MYLAE) is north-west of the cape; the battle is drawn in the gulf to its east', 'The two are 8 to 9 km apart, inside the index point\'s own 10 km, so the campaign playbacks and the battle agree to that precision but not on the side of the peninsula.',
     'Morgan to decide PWH-41; if a, move PN-B-MYLAE to about 38.268, 15.310 (Session 7).'),
    ('PWG-14', 'AEGATES', 'The licence of Gravina and others 2021 (S223) was not confirmed', 'It is cited for one fact only; nothing of it is hosted.', 'Open the article page and record the licence.'),
    ('PWG-15', None, 'No position row of the three battles has been audited by a second reader', 'Every row was written and rated in one session.', 'Run the Opus audit of the position rows (the project\'s review step) if Morgan says yes.'),
    ('PWG-16', None, 'Diodorus, Zonaras, Eutropius, Orosius and Valerius Maximus are cited through Lazenby and Rankov, not read', 'Their figures and the day of the Aegates are given as the modern books report them, and say so.', 'Read Diodorus 23-24 and Zonaras 8 when S215 and S216 are loaded (Session 7); LacusCurtius could not be reached from the workspace.'),
    ('PWG-17', None, 'The Mediterranean map (med-ancient) is listed under the playback mylae for now, and has no names of its own yet', 'The exporter needs a reconstruction to belong to a playback of the war. Zoomed out, the three battles show the regional map without town names.',
     'Session 7: move the Reconstructions row to the first chapter playback (pw1-sicily) and load its labels.'),
]

# ---------------------------------------------------------------- playbacks
REG = [[0, 250, 1000], [6.5, 100, 500], [8.6, 50, 250], [10.2, 20, 100]]
def terr(ext, z, steps, about): return json.dumps({'extent': ext, 'zoom': z, 'open_m': 300 if z < 9 else 60, 'smooth_m': 400 if z < 9 else 80, 'relief': 6 if z < 9 else 3, 'spots_from': 9.6 if z < 9 else 11.5, 'doubt': False, 'steps': steps, 'about': about})
T_LOCAL = ('Today\'s ground, from the Mapzen Terrain Tiles (SRTM and GMTED2010 courtesy of the U.S. Geological Survey; EU-DEM, Copernicus; ETOPO1, NOAA), smoothed. '
           'It is not a survey of the ancient ground, and at sea it shows nothing: the depth lines are drawn separately and are coarse.')
T_REG = 'Today\'s ground, from the Mapzen Terrain Tiles, read at tile zoom 6 and smoothed: not a survey of the ancient ground.'
WHY = 'Session 6, 30 Nov 2026 (Claude; Morgan to confirm)'
PB = {
    'MYLAE': dict(title='Battle of Mylae, 260 BCE', subtitle='Rome\'s first victory at sea: the raven', page='Battle of Mylae (260 BCE) Playback', clock='Mylae', label='260 BCE', base='260 BCE',
                  note='Roman calendar: the year of Duilius\'s consulship. No season or day is in the sources.', hold=(FM(-5.5, 0), FM(5.5, 0)), follow='[9000, 6500]',
                  opening='Rome has built its first battle fleet and fitted each ship with a boarding bridge, the raven. Its consul Duilius hears that a Carthaginian fleet under Hannibal is plundering the land of Mylae (modern Milazzo), '
                          'on the north coast of Sicily, and sails to meet it. Press play: the battle is told in four phases. No source gives an hour or a place on the water, so every position is drawn and marked doubtful.',
                  site='The fight is drawn in the gulf east of the Milazzo peninsula, because the Romans came from Messana in the east and the Carthaginians put out from the land of Mylae; no source says where on the water it was fought, and nothing has been found on the sea floor.',
                  numbers='Polybius gives the Carthaginians 130 ships and the Romans no number at all, so none is shown for them.'),
    'ECNOMUS': dict(title='Battle of Cape Ecnomus, summer 256 BCE', subtitle='The wedge and the long line: Rome opens the way to Africa', page='Battle of Cape Ecnomus (256 BCE) Playback', clock='Ecnomus', label='256 BCE', base='256 BCE',
                    note='Roman calendar: the summer of the consulship of Manlius and Regulus. No day is in the sources.', hold=(FE(-4.5, 0), FE(4.0, -6.5), FE(3.0, 4.4)), follow='[13000, 9500]',
                    opening='Rome means to carry the war to Africa. Its two consuls have embarked the army at Ecnomus and are sailing west along the south coast of Sicily with 330 ships, horse transports in tow. '
                            'A Carthaginian fleet of 350 has come down from Heraclea Minoa to stop them. Press play: the battle is told in five phases. No source gives an hour or a place on the water, so every position is drawn and marked doubtful.',
                    site='The battle keeps the name of Cape Ecnomus, where the Roman army embarked, but it is drawn off Heraclea Minoa, some 55 km up the coast: the one ancient writer who places it puts it there, and Boris Rankov argues the same from Polybius. '
                         'The usual site, off Ecnomus itself (modern Licata), is marked with a dagger at the edge of the map and set out in the disputed points.',
                    numbers='The ship numbers are Polybius\'s, 330 and 350; modern writers have thought them too high. No source gives the strength of any squadron.'),
    'AEGATES': dict(title='Battle of the Aegates Islands, 10 March 241 BCE', subtitle='The last battle of the First Punic War', page='Battle of the Aegates Islands (241 BCE) Playback', clock='The Aegates', label='241 BCE', base='241 BCE',
                    note='The day is the Roman calendar\'s, from the later Roman tradition, and is not converted to ours.', hold=((37.975, 12.092), (37.957, 12.322), (38.082, 12.279)), follow='[13000, 9500]',
                    opening='After twenty-three years of war Rome has built one more fleet, 200 ships paid for by its citizens. Carthage sends a fleet under Hanno, laden with grain, to supply Hamilcar Barca\'s army on Mount Eryx. '
                            'It has reached the Holy Isle, the outermost of the Aegates Islands; the Roman commander Lutatius waits at Aegusa. Press play: the battle is told in five phases. No source gives an hour.',
                    site='The fight is drawn where divers and survey ships have found bronze rams and helmets on the sea floor since 2005, about 7 km north-west of Levanzo at 70 to 95 m. That ground is shaded on the map. '
                         'The exact spot is good to about 3 km: no coordinates were read.',
                    numbers='Polybius gives the Romans 200 ships and the Carthaginians no number; other ancient writers give 250 or 400, so none is shown for them.'),
}
def playback_rows(bid):
    B = BATTLES[bid]; X = PB[bid]; rid = B['recon']; sheet = next(s for s in SEA.SEAS if s[0] == rid)[1]; n = len(PHASES[bid]); d = B['first']
    row = dict(playback_id=B['pb'], battle_file_id='%s-%d-bce' % (B['pb'], 1 - int(d[:5])), campaign_id=CAMP, record_battles=bid, title=X['title'], subtitle=X['subtitle'], time_unit='minute', time_zero=d + ' 00:00', time_start=d + ' 00:00',
               time_end='%s %02d:00' % (d, n), focus_start=None, focus_end=None, calendar_first=d, days_numbered='no', calendar_days=None, calendar_note=X['note'], date_precision=B['precision'], season=B['season'],
               origin_lat=B['at'][0], origin_lon=B['at'][1], west=sheet[0], south=sheet[1], east=sheet[2], north=sheet[3], opening_label='Before the battle', opening_text=X['opening'])
    lats = [p[0] for p in X['hold']]; lons = [p[1] for p in X['hold']]; field = [round(min(lons) - 0.06, 3), round(min(lats) - 0.04, 3), round(max(lons) + 0.06, 3), round(max(lats) + 0.04, 3)]
    S = [
        ('page_title', X['page'], None, None),
        ('based_on', '["tactical", "world-maps", "ancient", "punic-wars"]', 'The presets this battle is based on (Playback presets sheet in Sources and notes.xlsx), laid on in turn after "all"; this battle\'s own rows win over them', None),
        ('clock_title', X['clock'], None, None), ('clock', 'phase', 'The clock counts phases, not hours: the sources give the order of events and no times (SR-45)', 'Morgan, 30 Nov 2026 (Session 1): a phase clock for the Punic Wars.'),
        ('rules.blend', 25, 'Minutes of a phase (each is an hour of the playback\'s own counting) over which a unit moves to its next place', WHY + ': on a phase clock a move should take a good part of the phase to be seen; the preset\'s 4 minutes would make the fleets jump.'),
        ('scale_bar', 'km', 'The scale bar\'s unit', WHY + ': a sea battle tens of kilometres across; the tactical preset\'s yards suit a field of a mile or two.'),
        ('follow.min', X['follow'], 'Smallest box the camera frames, metres', None), ('follow.margin', 140, None, None),
        ('follow.hold_until', '%sT00:12' % d, 'The camera stays on the whole ground until the fleets have been seen on it, then eases in (the opening hold)', WHY + ': Guilford lesson, set with the positions.'),
        ('preset.field', json.dumps(field), 'A named view: [west, south, east, north]', None), ('preset.sea', json.dumps(sheet), None, None),
        ('views.1.preset', 'field', 'Named views; the first is the one the page opens on', None), ('views.1.label', 'The fight', None, None), ('views.1.short', 'Fight', None, None),
        ('views.2.preset', 'sea', None, None), ('views.2.label', 'The whole sheet', None, None), ('views.2.short', 'Sheet', None, None),
        ('opening_zoom_out', 7, 'The page opens this many zoom levels wider than the battle\'s first view, on the Mediterranean map, and eases in', 'Morgan, 30 Nov 2026 (Session 1): option B, the regional map under each battle.'),
        ('groups', json.dumps([{'side': 'ROM', 'below': 0.008, 'label': 'Roman fleet', 'echelon': 'fleet', 'branch': 'nav'}, {'side': 'CAR', 'below': 0.008, 'label': 'Carthaginian fleet', 'echelon': 'fleet', 'branch': 'nav'}]),
         'Zoomed right out (below this many screen pixels to a metre) each side is one symbol', WHY + ': 0.008 keeps the squadrons apart on the whole local sheet and gathers them on the regional map.'),
        ('texts.stated', 'Polybius names the island or harbour where this fleet lay. Which shore it lay off is not said.', None, None),
        ('texts.inferred', 'The order is from Polybius: who led, who was behind whom, which wing was by the land. No source gives a place on the water, a distance or a length, so the place and the size are drawn for this playback.', None, None),
        ('texts.moving', 'No source records this stretch. The unit is drawn moving between two places.', None, None),
        ('texts.after', 'The last record for this unit.', None, None), ('texts.lost', 'Not shown any more: its ships were taken, or fled. Its last record is below.', None, None),
        ('found.estimate', 'drawn for this playback from the order Polybius gives; no source gives the place', None, None),
        ('found.named_place', 'the island or harbour Polybius names, from the names index', None, None),
        ('found.survey', 'the ground where the survey found the rams on the sea floor (published distance and depth; no coordinates read)', None, None),
        ('about.1', 'The positions come from the Punic Wars workbook, built from Polybius (Book 1, in W. R. Paton\'s translation, the sections checked in the Greek), J. F. Lazenby\'s The First Punic War (1996), Boris Rankov\'s chapter in A Companion to the Punic Wars (2011) and Adrian Goldsworthy\'s The Punic Wars (2000). Nothing here has been checked by a historian.', None, None),
        ('about.2', 'No ancient writer gives an hour, so the clock counts phases: each phase is one stretch of the battle in the order Polybius tells it, and the pane says what each rests on. ' + X['note'], None, None),
        ('about.3', X['site'], None, None),
        ('about.4', 'Every squadron is drawn where the story needs it, not where a source puts it: Polybius gives the order of the ships, not places, distances or lengths. So every position in the fight is rated low and carries a question mark, and the lines are drawn long enough to read, at about 30 metres of line for each ship. ' + X['numbers'], None, None),
        ('about.5', 'Rome is red and Carthage purple. A line is a body of ships drawn up side by side or in file; a ship symbol alone is a single flagship or a fleet too far off to show its line. Ships that are taken or flee are removed from the map.', None, None),
        ('about.6', 'The map is a WarMapper reconstruction: today\'s coast from elevation data, with depth lines at 100 and 200 m that are coarse and may lie 2 to 3 km out. No shoals are drawn. Zoomed out, it sits on the reconstruction of the Mediterranean for these wars. The i button lists each line with its source.', None, None),
        ('about.7', 'Where the sources or the modern books disagree, the workbook\'s Hypotheses sheet gives each reading and says which one the playback follows.', None, None),
        ('bases.1.id', 'sea', None, None), ('bases.1.label', '%s with terrain' % X['base'], None, None), ('bases.1.short', X['base'], None, None), ('bases.1.recon', rid, None, None),
        ('bases.1.terrain', terr([round(sheet[0] - 0.1, 2), round(sheet[1] - 0.08, 2), round(sheet[2] + 0.1, 2), round(sheet[3] + 0.08, 2)], 10, [[0, 100, 500], [10.2, 50, 250], [11.6, 20, 100]], T_LOCAL), None, None),
        ('bases.1.region', 'rgn', 'The regional map this sheet lies on: drawn round it and when zoomed out', None),
        ('bases.2.id', 'mod', None, None), ('bases.2.use', 'current', 'A standard map from the presets (base.current)', None),
        ('bases.3.id', 'rgn', None, None), ('bases.3.label', 'The Mediterranean, 264-146 BCE', None, None), ('bases.3.short', 'Region', None, None), ('bases.3.recon', 'med-ancient', None, None), ('bases.3.hidden', True, None, None),
        ('bases.3.note', 'The reconstruction of the Mediterranean the battle\'s own sheet lies on.', None, None), ('bases.3.terrain', terr(M.SHEET, 6, REG, T_REG), None, None),
    ]
    return row, S

# labels: battle -> (text, other name, (lat, lon), level, kind, show, approximate, place_id)
LABELS = {
    'MYLAE': [('Mylae', 'Milazzo', (38.21937, 15.24038), 0, 'town', 'both', None, 'PN-MYLAE'), ('Messana', 'Messina', (38.19225, 15.55663), 0, 'town', 'both', None, 'PN-MESSANA'),
              ('Tyndaris', 'Tindari', (38.14272, 15.04456), 1, 'town', 'both', None, 'PN-TYNDARIS'), ('Lipara', 'Lipari', (38.4674, 14.95396), 1, 'town', 'both', None, 'PN-LIPARA'),
              ('Cape Pelorus', 'Capo Peloro', (38.26785, 15.65308), 1, 'place', 'both', None, 'PN-PELORUS')],
    'ECNOMUS': [('Heraclea Minoa', 'Eraclea Minoa', (37.39476, 13.2803), 0, 'town', 'both', None, 'PN-HERACLEA-MINOA'), ('Agrigentum', 'Agrigento', (37.29059, 13.58548), 0, 'town', 'both', None, 'PN-AGRIGENTUM'),
                ('Ecnomus, where the Roman army embarked', 'Licata', (37.10587, 13.90747), 0, 'town', 'far', 'yes', 'PN-ECNOMUS')],
    'AEGATES': [('Hiera (the Holy Isle)', 'Marettimo', (37.9695, 12.05864), 0, 'place', 'both', None, 'PN-HIERA'), ('Aegusa', 'Favignana', (37.93108, 12.32861), 0, 'place', 'both', None, 'PN-AEGUSA'),
                ('Phorbantia', 'Levanzo', (37.9872, 12.33907), 1, 'place', 'both', None, 'PN-PHORBANTIA'), ('Drepana', 'Trapani', (38.01713, 12.51782), 0, 'town', 'both', None, 'PN-DREPANA'),
                ('Eryx', 'Erice', (38.03652, 12.58361), 0, 'town', 'both', None, 'PN-ERYX'), ('Lilybaeum', 'Marsala', (37.80273, 12.42966), 0, 'town', 'both', None, 'PN-LILYBAEUM'),
                ('rams found on the sea floor', None, (38.078, 12.270), 1, 'area', 'recon', 'yes', None)],
}
ABOUT = ('This is a WarMapper reconstruction, not a period map: no map of these years can be fitted to the ground. The coast is today\'s, read from elevation data; where it has changed since (cliffs cut back, harbours silted, salt pans made) '
         'it is not corrected. The depth lines are today\'s sea floor from a coarse grid. Nothing here has been checked by a historian.')
def recon_rows(bid):
    B = BATTLES[bid]; rid, sheet, span, pre, title = next(s for s in SEA.SEAS if s[0] == B['recon'])
    row = dict(playback_id=B['pb'], recon_id=rid, title=title, label='%s (reconstructed)' % PB[bid]['base'], about=ABOUT + (' The shaded ground north-west of Levanzo is where the survey found the rams.' if bid == 'AEGATES' else ''),
               file='data/recon/%s.geojson' % rid, style=None, made=TODAY, review_status=REV,
               notes='Coast good to about 150 m where nothing has changed; depth lines to 2 to 3 km. Not drawn: ' + '; '.join(n[0][0].lower() + n[0][1:] for n in SEA.NOT_DRAWN) + ' (pipeline/recon/punic_ch1_seas_2026_11_30.py, NOT_DRAWN).',
               credit='WarMapper reconstruction from the Mapzen Terrain Tiles (USGS, Copernicus EU-DEM, NOAA ETOPO1)' + ('; the find ground after Tusa, Campbell and others (2021)' if bid == 'AEGATES' else ''))
    layers = [dict(recon_id=rid, layer_id=l[0], order=l[1], title=l[2], kind=l[3], source_id=l[4], link=l[5], link_label=l[6], method=l[7], confidence=l[8], **{'from': span[0], 'to': span[1]}, how_read=l[9], review_status=REV)
              for l in SEA.layers(rid)]
    return row, layers

# ---------------------------------------------------------------- checks before anything is written: every row at sea, every move at sea
def sea_check():
    from shapely.geometry import shape, Point, LineString
    from shapely.ops import unary_union
    bad = []
    for bid, B in BATTLES.items():
        G = json.load(open(os.path.join(ROOT, 'data', 'recon', B['recon'] + '.geojson'), encoding='utf-8'))
        sea = unary_union([shape(f['geometry']) for f in G['features'] if f['properties']['kind'] == 'sea'])
        def pts(p):
            out = [(p['lon'], p['lat'])]
            if p['via']: out += [tuple(reversed([float(v) for v in q.split(',')])) for q in p['via'].split(';')]
            if p['line_end_lat'] is not None: out.append((p['line_end_lon'], p['line_end_lat']))
            return out
        rows = [p for p in POS if p['battle_id'] == bid]; by = {}
        for p in rows:
            g = pts(p); by.setdefault(p['unit_id'], []).append(p)
            if not (sea.contains(LineString(g)) if len(g) > 1 else sea.contains(Point(g[0]))): bad.append('%s is not wholly at sea' % p['pos_id'])
        for u, ps in by.items():
            ps.sort(key=lambda p: p['phase_from'])
            for a, b in zip(ps, ps[1:]):
                ca = [sum(q[0] for q in pts(a)) / len(pts(a)), sum(q[1] for q in pts(a)) / len(pts(a))]; cb = [sum(q[0] for q in pts(b)) / len(pts(b)), sum(q[1] for q in pts(b)) / len(pts(b))]
                rt = next((r for r in ROUTES if r['from_pos_id'] == a['pos_id'] and r['to_pos_id'] == b['pos_id']), None)
                path = [tuple(reversed([float(v) for v in q.split(',')])) for q in rt['waypoints (lat, lon; ...)'].split(';')] if rt else [ca, cb]
                if not sea.contains(LineString(path)): bad.append('%s to %s crosses land' % (a['pos_id'], b['pos_id']))
    return bad

# ---------------------------------------------------------------- writing
def header(ws): return [c.value for c in ws[1]]
def last_row(ws):
    r = ws.max_row
    while r > 1 and ws.cell(r, 1).value in (None, ''): r -= 1
    return r
def add(ws, row):
    h = header(ws); r = last_row(ws) + 1
    for k in row: assert k in h, '%s: no column %r' % (ws.title, k)
    for c, name in enumerate(h, 1):
        v = row.get(name)
        if v is not None: ws.cell(r, c, v)
    return r


def main():
    bad = sea_check()
    assert not bad, '\n'.join(bad)
    wb = openpyxl.load_workbook(WAR)
    if any(row[0].value == 'mylae' for row in wb['Playbacks'].iter_rows(min_row=2)): print('mylae is already in the workbook: nothing done'); return
    for sheet, cols in NEW_COLUMNS.items():
        ws = wb[sheet]; h = header(ws)
        for c in cols:
            if c not in h: ws.cell(1, len(h) + 1, c); h.append(c)
    # ---- Sources and notes.xlsx
    sh = openpyxl.load_workbook(SHARED); ws = sh['Sources']; h = header(ws); have = {r[0].value for r in ws.iter_rows(min_row=2)}
    for s in SOURCES:
        assert s['source_id'] not in have, s['source_id']; add(ws, s)
    for row in ws.iter_rows(min_row=2):
        sid = row[0].value
        if sid in SOURCE_NOTES: c = row[h.index('notes')]; c.value = (c.value or '') + SOURCE_NOTES[sid]
        if sid in PAGE_OFFSET: row[h.index('page_offset')].value = PAGE_OFFSET[sid]; row[h.index('page verified?')].value = 'yes (30 Nov 2026): the printed page numbers checked against the file'
        if sid in (POLY, GOLD, HOY, DEM, TUSA12, MASS):
            c = row[h.index('used_for')]
            if 'Session 6' not in (c.value or ''): c.value = ((c.value + '; ') if c.value else '') + 'Mylae, Ecnomus, the Aegates (Session 6)'
    ws = sh['Playback presets']; ph = header(ws); r = last_row(ws) + 1
    for k, v in zip(('preset', 'setting', 'value', 'what it does', 'why'), PRESET_ROW): ws.cell(r, ph.index(k) + 1, v)
    rm = sh['Read me']; rm.insert_rows(1, 3)
    rm.cell(1, 1, 'What changed on 30 November 2026: the three sea battles of the First Punic War (Punic Wars, Session 6)')
    rm.cell(2, 1, 'Punic Wars.xlsx: Mylae (260 BCE), Cape Ecnomus (256 BCE) and the Aegates Islands (10 March 241 BCE, Roman calendar), playbacks "mylae", "ecnomus" and "aegates" on the phase clock: %d units, %d position rows, %d events, '
                  '1 route, hypotheses PWH-21, PWH-27, PWH-36 and PWH-40 to PWH-44 (PWH-13 decided, PWH-16 updated) and gaps PWG-10 to PWG-17. Sources S214 (Lazenby 1996, the id Session 5 proposed), S222 and S223 (the Aegates survey). '
                  'The page offsets of S199 and S201 recorded. One preset row: ancient, symbols.ship = galley. Every position in a fight is inferred and low; four rows at a named island or harbour are stated and low. '
                  'Written by pipeline/punic_ch1_battles_2026_11_30.py and pipeline/recon/punic_ch1_seas_2026_11_30.py.' % (len(UNITS), len(POS), len(EVENTS)))
    # ---- the war workbook
    add(wb['Campaigns'], dict(campaign_id=CAMP, war_id='PUN', name='The First Punic War', start_date='-0263-01-01', end_date='-0240-12-31',
                              notes='264 to 241 BCE (astronomical years -0263 to -0240). Session 6 loads its three sea battles; the chapter\'s orientation playbacks come with Session 7.'))
    add(wb['Sides'], dict(side_id=ROM, war_id='PUN', name='Rome and its allies', frame='red', colour='B02A1C', code='ROM', short='Rome', notes='Morgan, 30 Nov 2026 (Session 1): Rome red. The colour value is the red the other wars use.'))
    add(wb['Sides'], dict(side_id=CAR, war_id='PUN', name='Carthage and its allies', frame='purple', colour='6B3FA0', code='CAR', short='Carthage', notes='Morgan, 30 Nov 2026 (Session 1): Carthage purple. The third side of the chapter (Syracuse) comes with Session 7.'))
    for b in BATTLE_ROWS: add(wb['Battles'], b)
    for bid, rows in PHASES.items():
        for n, label, text, basis, src in rows:
            add(wb['Phases'], dict(phase_id=BATTLES[bid]['ph'] % n, battle_id=bid, label=label, start=None, end=None, source_ids=src, notes=None, n=n, text=text, basis=basis))
    n = 0
    for name in os.listdir(FOLDER):
        if name.endswith('.xlsx') and not name.startswith('~') and name != os.path.basename(SHARED):
            o = openpyxl.load_workbook(os.path.join(FOLDER, name), read_only=True)
            n = max([n] + [int(r[0][1:]) for r in o['Assignments'].iter_rows(min_row=2, values_only=True) if r and r[0]])
    for (uid, name, label, side, nation, ech, src, notes, parent, cmd, strength, asrc, bid) in UNITS:
        add(wb['Units'], {'unit_id': uid, 'unit_name': name, 'map_label': label, 'side_id': side, 'nation': nation, 'branch': 'Naval', 'echelon': ech, 'source_ids': src, 'sourced?': 'yes', 'notes': notes})
        n += 1; B = BATTLES[bid]
        add(wb['Assignments'], {'assign_id': 'A%03d' % n, 'unit_id': uid, 'parent_unit_id': parent, 'commander': cmd, 'strength / equipment': strength, 'valid_from': B['first'], 'valid_to': B['last'], 'source_ids': asrc})
    ws = wb['Positions']
    for p in POS:
        r = last_row(ws) + 1
        add(ws, dict(p, unit_name='=INDEX(Units!$B:$B,MATCH(D%d,Units!$A:$A,0))' % r, side='=INDEX(Units!$D:$D,MATCH(D%d,Units!$A:$A,0))' % r,
                     map_link='=IF(O%d="","",HYPERLINK("https://www.openstreetmap.org/?mlat="&O%d&"&mlon="&P%d&"#map=11/"&O%d&"/"&P%d,"Open map"))' % (r, r, r, r, r)))
    for rt in ROUTES: add(wb['Routes'], rt)
    ids = {p['pos_id'] for p in POS}
    for (eid, bid, ph, name, summary, rows, src, label) in EVENTS:
        B = BATTLES[bid]
        for x in rows.split('; '): assert x in ids, (eid, x)
        add(wb['Events'], dict(event_id=eid, campaign_id=CAMP, battle_id=bid, time_earliest=B['first'], time_latest=B['last'], name=name, summary=summary, pos_ids=rows, source_ids=src, timeline='name', playback_label=label,
                               phase_from=B['ph'] % ph, date_precision=B['precision'], season=B['season']))
    ws = wb['Hypotheses']; hh = header(ws)
    for u in HYP_UPDATE:
        row = next(r for r in ws.iter_rows(min_row=2) if r[0].value == u['hypothesis_id'])
        for k, v in u.items(): row[hh.index(k)].value = v
    for hrow in HYP: add(ws, hrow)
    for gid, bid, gap, effect, close in GAPS: add(wb['Gaps'], {'gap_id': gid, 'battle_id': bid, 'gap': gap, 'effect on the data': effect, 'how to close it': close, 'status in v2': 'Open (new on 30 Nov 2026, Session 6).'})
    add(wb['Reconstructions'], dict(M.RECON_ROW, playback_id='mylae'))
    for lid, order, title, kind, src, link, link_label, method, conf, how in M.RECON_LAYERS:
        add(wb['Recon layers'], {'recon_id': 'med-ancient', 'layer_id': lid, 'order': order, 'title': title, 'kind': kind, 'source_id': src, 'link': link, 'link_label': link_label, 'method': method, 'confidence': conf,
                                 'from': M.FROM, 'to': M.TO, 'how_read': how, 'review_status': M.REVIEW})
    titles = {r[0]: r[1] for r in sh['Sources'].iter_rows(min_row=2, values_only=True)}
    for bid, B in BATTLES.items():
        row, settings = playback_rows(bid); add(wb['Playbacks'], row)
        for s in settings: add(wb['Playback settings'], {'playback_id': B['pb'], 'setting': s[0], 'value': s[1], 'what it does': s[2], 'why': s[3]})
        add(wb['Nations'], dict(playback_id=B['pb'], name='Rome', short='Roman')); add(wb['Nations'], dict(playback_id=B['pb'], name='Carthage', short='Carthaginian'))
        for u in UNITS:
            if u[12] == bid and u[0] in TRACKS:
                hide, loose = TRACKS[u[0]]; add(wb['Tracks'], dict(playback_id=B['pb'], track_id=u[0], unit_id=u[0], rows='; '.join(p['pos_id'] for p in POS if p['unit_id'] == u[0]), hide_after_last_row=hide, loose=loose))
        for (text, other, ll, level, kind, show, approx, place) in LABELS[bid]:
            # a reconstructed map carries only the names read for it (show recon); "both" here means a row for the sheet and, for the main places, one for today's map
            for where in (['recon'] + (['current'] if level == 0 else []) if show == 'both' else [show]):
                add(wb['Labels'], dict(playback_id=B['pb'], text=text, other_name=other, lat=ll[0], lon=ll[1], level=level, kind=kind, show=where, approximate=approx, recon=B['recon'] if where == 'recon' else None, place_id=place))
        rrow, layers = recon_rows(bid); add(wb['Reconstructions'], rrow)
        for l in layers: add(wb['Recon layers'], l)
        used = sorted({s.strip() for p in POS if p['battle_id'] == bid for s in p['source_ids'].split(';')} | {DEM} | ({TUSA12, MASS} if bid == 'AEGATES' else set()), key=lambda s: int(s[1:]))
        ws = wb['Source uses']
        for sid in used:
            r = last_row(ws) + 1
            add(ws, dict(source_id=sid, title=titles[sid], campaign_id=CAMP, playback_id=B['pb'],
                         positions='=COUNTIFS(Positions!$X:$X,"*"&$A%d&"*",Positions!$C:$C,"%s")' % (r, bid), events='=COUNTIFS(Events!$I:$I,"*"&$A%d&"*",Events!$C:$C,"%s")' % (r, bid),
                         routes='=COUNTIFS(Routes!$K:$K,"*"&$A%d&"*",Routes!$C:$C,"%s")' % (r, bid), units='=COUNTIFS(Units!$J:$J,"*"&$A%d&"*",Units!$A:$A,"PW-%s-*")' % (r, bid[:2]),
                         period_maps='=COUNTIFS(Maps!$G:$G,$A%d,Maps!$A:$A,$D%d)' % (r, r), total='=SUM(E%d:I%d)' % (r, r)))
    r2 = wb['Read me']
    for row in r2.iter_rows(min_row=1):
        if row[0].value and str(row[0].value).startswith('What is here so far'):
            row[1].value = ('The Wars row; the campaign PUN1 (the First Punic War) and the sides Rome and Carthage; the three sea battles of Chapter 1, Mylae, Ecnomus and the Aegates (Session 6: battles, phases, units, positions PW-MY.., PW-EC.., PW-AE.., '
                            'events PWE-MY1 to PWE-AE5, one route, playbacks mylae, ecnomus and aegates with their settings, labels and reconstructions); the Hypotheses rows PWH-01 to PWH-18, PWH-21, PWH-27, PWH-36 and PWH-40 to PWH-44; the gaps PWG-10 to PWG-17. '
                            'The chapter\'s orientation playbacks, their events, control and clashes come with Session 7 (claude/punic-wars-prompt.md). The names index (Gazetteer, Name forms) is in "Sources and notes.xlsx", shared by every war.')
    wb.save(WAR); sh.save(SHARED)
    print('Punic Wars, Chapter 1 battles: %d units, %d positions (%d stated, %d inferred; all low), %d events, %d hypotheses new and 2 updated, %d gaps, %d sources' % (
        len(UNITS), len(POS), sum(p['position_method'] == 'stated' for p in POS), sum(p['position_method'] == 'inferred' for p in POS), len(EVENTS), len(HYP), len(GAPS), len(SOURCES)))


if __name__ == '__main__':
    if '--check' in sys.argv: print('\n'.join(sea_check()) or 'every row and every move is at sea')
    else: main()
