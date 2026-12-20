"""Fix 21b (19 Dec 2026): historians' names out of the sentences of the chapter's pages. Sonnet 5.5.

Morgan, 19 Dec 2026 (SC-08): "put histornian names in info. In general for all screen sizes don't reference the historian in the info box.
Build out a reference section in the info button."  Fix 21 built the i button's "Sources for this page"; this changes the sentences.

TEXT ONLY. No id, position, route, event date, method, confidence, precision_m or quotation is changed, and no source_wording cell.
A name that stood in a sentence becomes "one account", "another account", a source number (S132) or the work's title.
Where a name stood in front of words it quotes, the quoted words are unchanged and the attribution is the source number in brackets.
Where a name goes and the row's source_ids did not hold that source, the source id is added (so the i button's list still holds the name).

Run once, from the repository's top folder:  python3 pipeline/greene_fix21b_historian_names_20261219.py
Rows it edits are the three preview-only pages' own rows (the lead-up, the operational brief and South Carolina 1781) and the chapter's own
sheets; no standard page's row is touched (tests/preview/check_preview.py proves it).
"""
import os, re, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'tools'))
import data_io

WAR = 'Revolutionary War'; SHARED = 'Sources and notes'
EDITS = []   # (book, sheet, key, column, [(old, new), ...])
ADDIDS = []  # (book, sheet, key, [ids])


def E(sheet, key, col, *pairs, book=None):
    EDITS.append((book or (SHARED if sheet.startswith('Chapter') else WAR), sheet, key, col, list(pairs)))


def A(sheet, key, *ids):
    ADDIDS.append((WAR, sheet, key, list(ids)))


CC = ('Coakley and Conn: ', 'a second account: ')

# ---- South Carolina 1781: positions
E('Positions', 'GS-GR-01', 'coordinate_basis', ('Johnson: Ramsay', 'One account: Ramsay'))
E('Positions', 'GS-GR-02', 'coordinate_basis', CC)
E('Positions', 'GS-GR-03', 'time_basis', ('Johnson: he stayed', 'One account: he stayed'))
E('Positions', 'GS-GR-03', 'coordinate_basis', ('Johnson: Saunders', 'One account: Saunders'))
E('Positions', 'GS-GR-03', 'notes', ("Johnson's way to Rugeley's Mill is up the main road (S182 p. 74)", "One account puts the way to Rugeley's Mill up the main road (S182 p. 74)"))
E('Positions', 'GS-GR-03B', 'coordinate_basis', ('Johnson: five miles', 'One account: five miles'))
E('Positions', 'GS-GR-03C', 'coordinate_basis', ('Johnson: encamped', 'One account: encamped'))
E('Positions', 'GS-GR-04', 'time_basis', ('McCrady: on 15 May', 'One account: on 15 May'))
E('Positions', 'GS-GR-04', 'coordinate_basis', ("McCrady: Ancrum", 'One account: Ancrum'))
E('Positions', 'GS-GR-06', 'coordinate_basis', ("McCrady: Tim's Ordinary", "One account: Tim's Ordinary"))
E('Positions', 'GS-GR-06', 'notes', ('his letter, as Moring prints it, S255 ch. 3', 'his letter, as a later account prints it, S255 ch. 3'))
A('Positions', 'GS-GR-06', 'S255')
E('Positions', 'GS-GR-07', 'coordinate_basis', ('Johnson: the ground', 'One account: the ground'))
E('Positions', 'GS-GR-07', 'notes', ('10 Jul (Johnson) or 12 Jul (Lee, from Greene\'s letter)', "10 Jul in one account or 12 Jul in another (from Greene's letter)"))
E('Positions', 'GS-GR-09', 'notes', ('Johnson: the detachments', 'One account: the detachments'),
  ("Gordon has Greene march in the second week of August (S254 p. 163); Johnson's 22 Aug is followed",
   "Another account has Greene march in the second week of August (S254 p. 163); the first account's 22 Aug is followed"))
A('Positions', 'GS-GR-09', 'S254')
E('Positions', 'GS-GR-10', 'time_basis', ('Moring gives 30 Aug (S255 ch. 4)', 'another account gives 30 Aug (S255 ch. 4)'))
E('Positions', 'GS-GR-10', 'coordinate_basis', ("McCrady: Howell", 'One account: Howell'))
E('Positions', 'GS-GR-11B', 'time_basis', ('Johnson: on the 5th', 'One account: on the 5th'))
E('Positions', 'GS-GR-11B', 'coordinate_basis', ('Johnson and McCrady: Henry', 'Two accounts: Henry'))
E('Positions', 'GS-GR-12', 'coordinate_basis', ("Johnson: Burdell", 'One account: Burdell'))
E('Positions', 'GS-GR-14', 'coordinate_basis', ("Johnson: Burdell", 'One account: Burdell'))
E('Positions', 'GS-GR-14', 'notes', ('Johnson: he withdrew', 'One account: he withdrew'))
E('Positions', 'GS-RW-02', 'coordinate_basis', CC)
E('Positions', 'GS-RW-03', 'notes', ("on 7 May (Lee; McCrady, from Rawdon's letter) or 6 May (Johnson): GRH17",
                                   "on 7 May (two accounts, one of them from Rawdon's letter) or 6 May (a third account): GRH17"))
E('Positions', 'GS-RW-05', 'time_basis', ("(McCrady, from Rawdon's letter to Cornwallis of that day)", "(one account, from Rawdon's letter to Cornwallis of that day)"))
E('Positions', 'GS-RW-06', 'time_basis', ('McCrady does not say where Rawdon was', 'The account read here does not say where Rawdon was'))
E('Positions', 'GS-RW-08', 'time_basis', ('a day McCrady does not name', 'a day the account does not name'))
E('Positions', 'GS-RW-08', 'coordinate_basis', ('McCrady: Rawdon did not extend', 'One account: Rawdon did not extend'))
E('Positions', 'GS-RW-09', 'time_basis', ('marched on 29 Jun (McCrady)', 'marched on 29 Jun (one account)'))
E('Positions', 'GS-RW-10', 'time_basis', ('McCrady: he hastened', 'One account: he hastened'))
E('Positions', 'GS-RW-10', 'coordinate_basis', ('McCrady names Granby (S132 p. 309); Gordon: the fort was also called the Congarees (S254 p. 152)',
                                               'One account names Granby (S132 p. 309); another: the fort was also called the Congarees (S254 p. 152)'))
E('Positions', 'GS-ST-02', 'time_basis', ('McCrady: Stewart moved', 'One account: Stewart moved'))
E('Positions', 'GS-ST-02', 'coordinate_basis', ('McCrady: camp in the hills', 'One account: camp in the hills'))
E('Positions', 'GS-ST-04', 'coordinate_basis', ('McCrady: Wantoot', 'One account: Wantoot'))
E('Positions', 'GS-LE-01', 'coordinate_basis', CC)
E('Positions', 'GS-LE-02', 'notes', ('From 8 May (McCrady; Coakley and Conn; Gordon). Moring has Marion and Lee arrive on 6 May (S255 ch. 3)',
                                   'From 8 May (three accounts: S132, S148, S254). Another account has Marion and Lee arrive on 6 May (S255 ch. 3)'))
E('Positions', 'GS-LE-04', 'coordinate_basis', CC)
E('Positions', 'GS-LE-06', 'time_basis', ('McCrady: Lee, with the cavalry', 'One account: Lee, with the cavalry'),
  ('Moring has the march back on 6 Jun (S255 ch. 3)', 'Another account has the march back on 6 Jun (S255 ch. 3)'))
E('Positions', 'GS-MA-01', 'coordinate_basis', CC)
E('Positions', 'GS-MA-02', 'notes', ('From 8 May (McCrady; Coakley and Conn; Gordon). Moring has Marion and Lee arrive on 6 May (S255 ch. 3)',
                                   'From 8 May (three accounts: S132, S148, S254). Another account has Marion and Lee arrive on 6 May (S255 ch. 3)'))
E('Positions', 'GS-MA-06', 'notes', ('30 Aug (Coakley and Conn) or 31 Aug (McCrady): GRH20. Gordon gives 13 Aug (S254 p. 163), a third day',
                                   '30 Aug (one account, S148) or 31 Aug (another, S132): GRH20. A third account gives 13 Aug (S254 p. 163), a third day'))
E('Positions', 'GS-MA-07', 'coordinate_basis', ('Johnson and McCrady: Henry', 'Two accounts: Henry'))

# ---- the lead-up and the operational brief: positions
E('Positions', 'GB-GR-08', 'notes', ('Ward has him at Hillsborough on 27 Nov (S92 p. 749)', 'A later account has him at Hillsborough on 27 Nov (S92 p. 749)'))
E('Positions', 'GB-SA-P1', 'notes', ('Ward has Kosciuszko report', 'A later account has Kosciuszko report'))
E('Positions', 'GB-LE-02', 'time_basis', ('and Gordon has the troops arrive on 8 Jan 1781 (S254 p. 128)', 'and a later account has the troops arrive on 8 Jan 1781 (S254 p. 128)'))
E('Positions', 'GL-LE-02', 'time_basis', ('and Gordon has the troops arrive on 8 Jan 1781 (S254 p. 128)', 'and a later account has the troops arrive on 8 Jan 1781 (S254 p. 128)'))
A('Positions', 'GL-LE-02', 'S254')
E('Positions', 'GB-CW-01', 'notes', ('McCrady has Rawdon writing to Clinton', 'One account has Rawdon writing to Clinton'))
E('Positions', 'GB-MA-01', 'time_basis', ('Coakley and Conn enter it under 26 Oct (S148 p. 124); Gordon has Marion at the camp before midnight on 25 Oct (S254 pp. 117-118)',
                                       'one account enters it under 26 Oct (S148 p. 124); another has Marion at the camp before midnight on 25 Oct (S254 pp. 117-118)'))
_MA2 = (('Coakley and Conn give 12 to 13 Dec (S148 p. 125) and Gordon 12 Dec (S254 pp. 124-125)', 'one account gives 12 to 13 Dec (S148 p. 125) and another 12 Dec (S254 pp. 124-125)'),
        ('McCrady, cited here for the place and for McLeroth, puts it', 'A third account, cited here for the place and for McLeroth, puts it'))
E('Positions', 'GB-MA-02', 'time_basis', *_MA2)
E('Positions', 'GL-MA-02', 'time_basis', *_MA2)
A('Positions', 'GL-MA-02', 'S132')
E('Positions', 'GL-LE-01', 'notes', ('Gordon (S254 p. 128) gives 1,500', 'One account (S254 p. 128) gives 1,500'))
A('Positions', 'GL-LE-01', 'S254')

# ---- control and the places
for k in ('CBP17-1', 'CBP18-1', 'CBP19-1', 'CBP20-1', 'CBP21-1', 'CBP23-1'):
    E('Control', k, 'basis', ('Coakley and Conn name the ports', 'one account names the ports'))
for k in ('GSP01-1', 'GSP02-1', 'GSP03-1', 'GSP04-1', 'GSP05-1', 'GSP06-1', 'GSP07-1', 'GSP08-1', 'GSP09-1', 'GSP10-1'):
    E('Control', k, 'basis', ('(Coakley and Conn)', '(one account, S148)'))
E('Control', 'GSP08-2', 'basis', ('(Johnson is the only source read for the day: GRH19)', '(one account is the only source read for the day: GRH19)'))
E('Control places', 'GSP02', 'coordinate_basis', CC)
E('Control places', 'GSP06', 'coordinate_basis', CC)

# ---- South Carolina 1781: clashes
E('Clashes', 'GSC01', 'coordinate_basis', CC)
E('Clashes', 'GSC02', 'coordinate_basis', CC)
E('Clashes', 'GSC06', 'coordinate_basis', CC)
E('Clashes', 'GSC11', 'other_reading', ('31 Aug (McCrady); 30 Aug (Coakley and Conn)', '31 Aug (S132); 30 Aug (S148)'))
E('Clashes', 'GSC12', 'other_reading', ('Johnson: "Both parties', 'One account (S182): "Both parties'),
  ('Coakley and Conn: Greene "was bested"', 'Another (S148): Greene "was bested"'))

# ---- South Carolina 1781: routes (the route's own words), events, units kept, settings
E('Routes', 'RT-GS-GR-11B-GS-GR-12', 'route_basis', ('Johnson: down the south bank (S182 p. 217)', 'One account: down the south bank (S182 p. 217)'))
E('Routes', 'RT-GS-GR-12-GS-GR-13', 'route_basis', ('Johnson: down the south bank (S182 p. 217)', 'One account: down the south bank (S182 p. 217)'))
E('Routes', 'RT-GS-GR-13-GS-GR-14', 'route_basis', ('Johnson: down the south bank (S182 p. 217)', 'One account: down the south bank (S182 p. 217)'))
E('Routes', 'RT-GS-MA-06-GS-MA-07', 'route_basis', ('Johnson: down the south bank (S182 p. 217)', 'One account: down the south bank (S182 p. 217)'))
E('Routes', 'RT-GS-RW-06-GS-RW-07', 'route_basis', ('(McCrady, S132 p. 297: by Orangeburg', '(one account, S132 p. 297: by Orangeburg'))
for k in ('RT-GS-GR-11B-GS-GR-12', 'RT-GS-GR-12-GS-GR-13', 'RT-GS-GR-13-GS-GR-14', 'RT-GS-MA-06-GS-MA-07'): A('Routes', k, 'S182')
A('Routes', 'RT-GS-RW-06-GS-RW-07', 'S132')
E('Events', 'GSE27', 'notes', ('Second source: Two (Johnson, McCrady)', 'Second source: Two (S182, S132)'))

# ---- summaries (matched by the start of the text: the key is four columns)
SUMS = [
    ('greene-operational-brief', 'The dashed arrows are plans, not moves. Cornwallis, by his own later account',
     [('Coakley and Conn read the division as a deliberate gamble', 'One account reads the division as a deliberate gamble')]),
    ('greene-sc-1781', 'On 25 Apr Rawdon came out of Camden', [('(Johnson says 6 May)', '(one account says 6 May)')]),
    ('greene-sc-1781', 'Rawdon entered Ninety Six on 21 Jun', [('(Johnson is the only source read for the day)', '(one account is the only source read for the day)')]),
    ('greene-sc-1781', 'Stewart held the field at Eutaw Springs',
     [('Coakley and Conn: the British had to withdraw', 'One account (S148): the British had to withdraw')]),
    ('greene-lead-up-1780', 'The map is one picture, dated 31 Dec 1780', [
        ('Historians read the division in their own words, named here and not Greene\'s. Coakley and Conn: he would not engage',
         'Later accounts read the division in their own words, not Greene\'s. One: he would not engage'),
        ('Ward: he could neither offer battle', 'Another: he could neither offer battle'),
        ('Davis: his first and perhaps most important', 'A third: his first and perhaps most important'),
        ('Gordon: he needed time to build', 'A fourth: he needed time to build'),
        ('and Coakley and Conn (p. 74) print them', 'and S148 (p. 74) print them'),
        ("Johnson's first volume", 'the first volume of the Sketches of the Life and Correspondence of Nathanael Greene')]),
]
SUM_ADD = {'greene-lead-up-1780': ['S182']}

# ---- the setting that holds the page's "about" lines
ABOUT = ('greene-sc-1781', 'the dates rest on Johnson (1822), McCrady (1902), Lee\'s Memoirs, and Coakley and Conn\'s chronology.',
         'the dates rest on the Sketches of the Life and Correspondence of Nathanael Greene (1822), The History of South Carolina in the Revolution (1902), '
         'Memoirs of the War in the Southern Department, and the chronology in The War of the American Revolution (1975).')

# ---- the lead-up's clashes (copies of the orientation's, owned by the lead-up page)
S = 'S132'
E('Clashes', 'GLC01', 'notes', ('McCrady (vol. 1): landing', S + ' (vol. 1): landing'))
E('Clashes', 'GLC-17', 'notes', ('McCrady (vol. 1, pp. 467-468)', S + ' (vol. 1, pp. 467-468)'))
E('Clashes', 'GLC-18', 'notes', ('McCrady (vol. 1, pp. 494-495)', S + ' (vol. 1, pp. 494-495)'))
E('Clashes', 'GLC-20', 'notes', ('McCrady (vol. 1, about p. 588)', S + ' (vol. 1, about p. 588)'))
E('Clashes', 'GLC-21', 'notes', ('McCrady (vol. 1, pp. 597-599)', S + ' (vol. 1, pp. 597-599)'))
E('Clashes', 'GLC-22', 'notes', ('McCrady (vol. 1, pp. 624-625)', S + ' (vol. 1, pp. 624-625)'))
E('Clashes', 'GLC-23', 'notes', ('McCrady (vol. 1, pp. 624-625)', S + ' (vol. 1, pp. 624-625)'))
E('Clashes', 'GLC-24', 'notes', ('McCrady (vol. 1, pp. 626-631)', S + ' (vol. 1, pp. 626-631)'))
E('Clashes', 'GLC-26', 'notes', ('McCrady (vol. 1, p. 668)', S + ' (vol. 1, p. 668)'))
E('Clashes', 'GLC-28', 'other_reading',
  ("Wikipedia's infobox, McCrady's narrative) against 19 Aug (ABT, Wikipedia's lead, and McCrady's own tables: McCrady's table of 1780, vol. 1, p. 851; McCrady, vol. 2, Appendix B, pp. 745-746)",
   "Wikipedia's infobox, the narrative of S132) against 19 Aug (ABT, Wikipedia's lead, and the tables of S132: its table of 1780, vol. 1, p. 851; vol. 2, Appendix B, pp. 745-746)"))
E('Clashes', 'GLC-28', 'notes', ("McCrady's narrative (vol. 1, pp. 688-689)", 'The narrative of S132 (vol. 1, pp. 688-689)'), ('his two tables say 19 Aug', 'its two tables say 19 Aug'))
E('Clashes', 'GLC-29', 'other_reading',
  ("and McCrady's tables (McCrady's table of 1780, vol. 1, p. 851; McCrady, vol. 2, Appendix B, pp. 745-746). 21 Aug: McCrady's narrative (vol. 1, p. 699)",
   "and the tables of S132 (its table of 1780, vol. 1, p. 851; vol. 2, Appendix B, pp. 745-746). 21 Aug: the narrative of S132 (vol. 1, p. 699)"))
E('Clashes', 'GLC-30', 'notes', ("Not in McCrady's pages read.", 'Not in the pages of S132 read.'))
E('Clashes', 'GLC-CH', 'other_reading', ('Coakley and Conn (S148 p. 124): Cornwallis', 'S148 (p. 124): Cornwallis'))
E('Clashes', 'GLC-31', 'other_reading',
  ("(McCrady, vol. 1, p. 748, following James's memoir; 14 Sep also in McCrady's table of 1780, vol. 1, p. 851 and McCrady, vol. 2, Appendix B, pp. 745-746)",
   "(S132, vol. 1, p. 748, following James's memoir; 14 Sep also in the table of 1780 in S132, vol. 1, p. 851 and vol. 2, Appendix B, pp. 745-746)"))
E('Clashes', 'GLC-31', 'notes', ("McCrady's 14 Sep is recorded, not followed, because he follows James", 'The 14 Sep of S132 is recorded, not followed, because it follows James'))
E('Clashes', 'GLC-33', 'other_reading', ("McCrady's table of 1780 (vol. 1, p. 851) dates", 'The table of 1780 in S132 (vol. 1, p. 851) dates'),
  ('and his Appendix B (vol. 2, pp. 745-746) September 1780; his narrative', 'and its Appendix B (vol. 2, pp. 745-746) September 1780; its narrative'))
E('Clashes', 'GLC-33', 'notes', ('Boatner places it near', 'S124 places it near'), ("McCrady's September follows James", 'The September of S132 follows James'))
E('Clashes', 'GLC-35', 'other_reading', ('McCrady (vol. 1, pp. 829-830) reports the claim', S + ' (vol. 1, pp. 829-830) reports the claim'))
E('Clashes', 'GLC-35', 'notes', ('Settled for the Americans by McCrady (vol. 1, pp. 829-830), who reads', 'Settled for the Americans by S132 (vol. 1, pp. 829-830), which reads'))
E('Clashes', 'GLC-36', 'captured', ('(Cornwallis, as McCrady quotes him, vol. 2, pp. 12-13)', '(Cornwallis, as S132 quotes him, vol. 2, pp. 12-13)'))
E('Clashes', 'GLC-36', 'notes', ('4 Dec 1780: McCrady, vol. 2,', '4 Dec 1780: S132, vol. 2,'), ("McCrady's narrative (vol. 2, pp. 12-13)", 'The narrative of S132 (vol. 2, pp. 12-13)'))
E('Clashes', 'GLC-37', 'other_reading', ('McCrady (vol. 2, pp. 101-104, following James)', S + ' (vol. 2, pp. 101-104, following James)'))
E('Clashes', 'GLC-37', 'notes', ('(McCrady, vol. 2, p. 101:', '(S132, vol. 2, p. 101:'), ("McCrady's February follows James", 'The February of S132 follows James'))
E('Clashes', 'GLC-38', 'other_reading', ("McCrady's narrative gives the 29th (vol. 2, p. 27); Ward (vol. 2, p. 752)", 'The narrative of S132 gives the 29th (vol. 2, p. 27); S92 (vol. 2, p. 752)'))
E('Clashes', 'GLC-38', 'notes', ("the Archives list and McCrady's own McCrady, vol. 2, Appendix B, pp. 745-746 agree", "the Archives list and the Appendix B of S132 (vol. 2, pp. 745-746) agree"))
for k in ('GLC01', 'GLC-17', 'GLC-18', 'GLC-20', 'GLC-21', 'GLC-22', 'GLC-23', 'GLC-24', 'GLC-26', 'GLC-28', 'GLC-29', 'GLC-30', 'GLC-31', 'GLC-33', 'GLC-35', 'GLC-38'):
    A('Clashes', k, 'S132')
A('Clashes', 'GLC-38', 'S92')

# ---- the chapter's own sheets
E('Chapter boxes', 'GB-C', 'text', ('Coakley and Conn read his decision as:', 'One account reads his decision as:'))
E('Chapter gates', 'GRG4', 'verdict_why', ('Johnson (1822) judged that Eutaw', 'One account (1822) judged that Eutaw'))
E('Chapter plans', 'GRP2-CR', 'basis', ("Coakley and Conn's account; Johnson on Cornwallis's own avowal", "One account (S148); another, on Cornwallis's own avowal (S182)"))
E('Chapter plans', 'GRP3-US', 'basis', ("as printed by Johnson.", 'as printed in one account (S182).'))
E('Chapter plans', 'GRP3-CR', 'basis', ("Johnson's account of Rawdon's orders", "One account (S182) of Rawdon's orders"))
CH_ADD = {('Chapter boxes', 'GB-C'): ['S148'], ('Chapter gates', 'GRG4'): ['S182'], ('Chapter plans', 'GRP2-CR'): ['S148', 'S182'],
          ('Chapter plans', 'GRP3-US'): ['S182'], ('Chapter plans', 'GRP3-CR'): ['S182']}


def add_ids(cell, ids, sep='; '):
    have = re.findall(r'S\d+', cell)
    new = [i for i in ids if i not in have]
    return cell if not new else (cell + (sep if cell.strip() else '') + sep.join(new))


def run():
    tables = {}; changed = []
    def T(book, sheet):
        if (book, sheet) not in tables: tables[(book, sheet)] = data_io.table(book, sheet)
        return tables[(book, sheet)]
    for book, sheet, key, col, pairs in EDITS:
        t = T(book, sheet); cell = t.get(key, col); new = cell
        for old, nw in pairs:
            assert new.count(old) == 1, '%s %s %s %s: %r found %d times' % (sheet, key, col, pairs.index((old, nw)), old[:50], new.count(old))
            new = new.replace(old, nw)
        t.set(key, {col: new}); changed.append((sheet, key, col))
    for book, sheet, key, ids in ADDIDS:
        t = T(book, sheet); cell = t.get(key, 'source_ids'); new = add_ids(cell, ids)
        if new != cell: t.set(key, {'source_ids': new}); changed.append((sheet, key, 'source_ids'))
    for (sheet, key), ids in CH_ADD.items():
        t = T(SHARED, sheet); col = {'Chapter gates': 'verdict_source_ids', 'Chapter boxes': 'source_ids', 'Chapter plans': 'source_ids'}[sheet]
        cell = t.get(key, col); new = add_ids(cell, ids)
        if new != cell: t.set(key, {col: new}); changed.append((sheet, key, col))
    # summaries
    t = T(WAR, 'Summaries'); ci = t.head.index('text'); pi = t.head.index('playback_id'); si = t.head.index('source_ids')
    for pb, start, pairs in SUMS:
        hits = [r for r in t.rows if r[pi] == pb and r[ci].startswith(start)]
        assert len(hits) == 1, (pb, start, len(hits))
        r = hits[0]; new = r[ci]
        for old, nw in pairs:
            assert new.count(old) == 1, (pb, old[:50], new.count(old)); new = new.replace(old, nw)
        r[ci] = new; changed.append(('Summaries', pb + ' | ' + start[:30], 'text'))
        if pb in SUM_ADD: r[si] = add_ids(r[si], SUM_ADD[pb]); changed.append(('Summaries', pb + ' | ' + start[:30], 'source_ids'))
    # the about setting
    t = T(WAR, 'Playback settings'); pi = t.head.index('playback_id'); vi = t.head.index('value')
    hits = [r for r in t.rows if r[pi] == ABOUT[0] and ABOUT[1] in r[vi]]
    assert len(hits) == 1, len(hits)
    hits[0][vi] = hits[0][vi].replace(ABOUT[1], ABOUT[2]); changed.append(('Playback settings', 'greene-sc-1781 about', 'value'))
    data_io.save()
    for c in changed: print('  edited', *c)
    print(len(changed), 'cells')


if __name__ == '__main__':
    run()
