"""Punic Wars, P-7 (3 Dec 2026, Sonnet): the words of the five sections loaded in this session, and the rewritten bridges.

Every sentence below rests on rows that are settled in the workbook (Morgan's decisions of 3 Dec 2026 and the Opus audit of P-5's rows are in them).
Citations are copied from the `sources` column of the event the sentence rests on, by cite(): if an author is not in that event's sources, the
script stops, so a citation cannot be invented here. Nothing is quoted. Not yet reviewed by Morgan (register D-09).
"""
import csv, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
ROWS = os.path.join(HERE, 'punic_p5_rows')
EV = {}
for s in ('2c1', '2c2', '2e', '2f', '2h'):
    for r in csv.DictReader(open(os.path.join(ROWS, 'pw-ch2-%s-events-proposed.csv' % s), encoding='utf-8')): EV[r['id']] = r


def cite(eid, *authors):
    """The parts of an event's `sources` that name these authors, in the order asked, joined with '; '. The Penguin page numbers in brackets are left out here."""
    parts = [re.sub(r' \((?:pp?\. [0-9, \-]+)\)', '', p.strip()) for p in EV[eid]['sources'].split(';')]
    out = []
    for a in authors:
        hit = [p for p in parts if p.startswith(a)]
        assert hit, '%s has no %s in its sources: %s' % (eid, a, EV[eid]['sources'])
        out.append(hit[0])
    return '; '.join(out)


WRITTEN = 'Written by Claude (Sonnet 5.5) from the loaded rows, 3 Dec 2026 (P-7); not yet reviewed by Morgan'
WRITTEN_BRIDGE = 'Rewritten by Claude (Sonnet 5.5) so that it opens the section it leads to, 3 Dec 2026 (P-7); not yet reviewed by Morgan'

# --------------------------------------------------------------------------- the five sections
# date_precision of the playback's printed dates; `about` says what the section rests on
SEC = {
    '2c1': dict(pb='pw2-to-trasimene', camp='PUN2-C1', file='pw2-to-trasimene-217-bce', prec='month', marker='B9-2c1', next='trasimene',
                title='Into Etruria, spring 217 BCE: the Apennines to Lake Trasimene',
                subtitle='The Apennines, the marshes of the Arno, past Flaminius to the lake',
                short='Into Etruria, 217 BCE', clock='Second Punic War', label='Po valley, winter 218/217 BCE', legs_word='two legs',
                opening=("Winter 218/217 BCE. Hannibal has wintered among the Celts of the Po valley (Polybius 3.77.3). Rome has new consuls, who bar the two roads south: "
                         "Flaminius at Arretium (modern Arezzo) in Etruria and Servilius at Ariminum (Rimini) on the Adriatic (Polybius 3.77.1-2). "
                         "Press play: the map runs in two legs, slower while a force is on the move; each leg ends with a short stop."),
                books='Polybius (Book 3, W. R. Paton\'s translation), Livy (Book 22, the Loeb text, with the Penguin translation\'s pages)',
                nations=('Rome', 'Carthage')),
    '2c2': dict(pb='pw2-italy-217-216', camp='PUN2-C2', file='pw2-italy-217-216-bce', prec='season', marker='B5-2c2', next='cannae',
                title='Italy, 217 to 216 BCE: Fabius, the Falernian plain and the road to Cannae',
                subtitle='Fabius, the Falernian plain, Gerunium and Minucius; the Scipios in Spain; the depot at Cannae',
                short='Italy, 217 to 216 BCE', clock='Second Punic War', label='After the lake, June 217 BCE', legs_word='four legs',
                opening=("June 217 BCE. At Lake Trasimene Hannibal has destroyed the army of the consul Flaminius. The other consul, Servilius, has sent his 4,000 horse ahead "
                         "under Gaius Centenius (Polybius 3.86.3). Press play: the map runs in four legs, slower while a force is on the move; each leg ends with a short stop."),
                books='Polybius (Book 3, W. R. Paton\'s translation), Livy (Book 22, the Loeb text, with the Penguin translation\'s pages), Appian (Hannibalic War 9-11)',
                nations=('Rome', 'Carthage')),
    '2e': dict(pb='pw2-the-long-war', camp='PUN2-E', file='pw2-the-long-war-216-211-bce', prec='year', marker=None, next='pw2-spain-and-italy',
               title='The long war, 216 to 211 BCE',
               subtitle='Capua, Nola, Syracuse, Tarentum, Herdonea, the Scipios in Spain; the march on Rome',
               short='The long war, 216 to 211 BCE', clock='Second Punic War', label='After Cannae, August 216 BCE', legs_word='six legs',
               opening=("August 216 BCE. Hannibal has destroyed the Roman army at Cannae. Capua, the second city of Italy, still holds to Rome, and so do Casilinum, Tarentum and Syracuse. "
                        "Italy, Sicily and Spain are shown together, each force at its full strength and labelled by its commander. "
                        "Press play: the map runs in six legs, one for each year from 216 to 211, slower while a force is on the move; each leg ends with a short stop."),
               books='Polybius (Books 7 to 9, W. R. Paton\'s translation), Livy (Books 23 to 26, the Loeb text, with the Penguin translation\'s pages)',
               nations=('Rome', 'Carthage')),
    '2f': dict(pb='pw2-spain-and-italy', camp='PUN2-F', file='pw2-spain-and-italy-211-207-bce', prec='year', marker='B6-2f', next='metaurus',
               title='Spain and Italy, 211 to 207 BCE',
               subtitle='Nero and the younger Scipio in Spain; New Carthage and Baecula; Tarentum, Marcellus, Hasdrubal; Nero\'s march',
               short='Spain and Italy, 211 to 207 BCE', clock='Second Punic War', label='Late 211 BCE', legs_word='four legs',
               opening=("Late 211 BCE. Capua has fallen and Hannibal has marched on Rome and gone back south. In Spain the Scipios are dead and Rome holds only the coast north of the Ebro. "
                        "Italy, Sicily and Spain are shown together, each force at its full strength and labelled by its commander. "
                        "Press play: the map runs in four legs, slower while a force is on the move; each leg ends with a short stop."),
               books='Polybius (Books 9 to 11, W. R. Paton\'s translation), Livy (Books 26 and 27, the Loeb text, with the Penguin translation\'s pages)',
               nations=('Rome', 'Carthage')),
    '2h': dict(pb='pw2-africa', camp='PUN2-H', file='pw2-africa-206-202-bce', prec='year', marker='B7-2h', next='zama',
               title='Spain and Africa, 206 to 202 BCE',
               subtitle='Ilipa, Scipio in Africa, the Great Plains, Syphax and Masinissa; Hannibal recalled; the road to Zama',
               short='Spain and Africa, 206 to 202 BCE', clock='Second Punic War', label='Spain, spring 206 BCE', legs_word='four legs',
               opening=("Spain, spring 206 BCE. Hasdrubal Barca is dead at the Metaurus. In Spain two Carthaginian generals, Hasdrubal son of Gisgo and Mago, gather an army by Ilipa to meet Scipio, "
                        "who has held New Carthage since 209 (Polybius 11.20; Livy 28.12). "
                        "Press play: the map runs in four legs, slower while a force is on the move; each leg ends with a short stop."),
               books='Polybius (Books 11, 14 and 15, W. R. Paton\'s translation), Livy (Books 28 to 30, the Loeb text, with the Penguin translation\'s pages)',
               nations=('Rome', 'Carthage', 'Independent peoples')),
}

# the short labels on the map: the commander or the people
LABEL = {
    'T2c1-HA': 'Hannibal', 'T2c1-FL': 'Flaminius', 'T2c1-SE': 'Servilius',
    'T2c2-HA': 'Hannibal', 'T2c2-MA': 'Maharbal', 'T2c2-CE': 'Centenius', 'T2c2-RO': 'Roman army', 'T2c2-MI': 'Minucius', 'T2c2-GS': 'Cn. Scipio', 'T2c2-HF': 'Hamilcar', 'T2c2-HD': 'Hasdrubal',
    'T2e-HA': 'Hannibal', 'T2e-HN': 'Hanno', 'T2e-MA': 'Marcellus', 'T2e-GR': 'Gracchus', 'T2e-FA': 'Fabius', 'T2e-CA': 'Consuls', 'T2e-FU': 'Fulvius', 'T2e-RC': 'Consuls at Rome',
    'T2e-SY': 'Syracusans', 'T2e-HI': 'Himilco', 'T2e-BO': 'Bomilcar', 'T2e-SC': 'Scipios', 'T2e-PS': 'P. Scipio', 'T2e-HB': 'Hasdrubal', 'T2e-MG': 'Mago and Hasdrubal',
    'T2e-SL': 'Sempronius', 'T2e-CN': 'Centenius', 'T2e-MR': 'Marcius',
    'T2f-HA': 'Hannibal', 'T2f-MA': 'Marcellus', 'T2f-FC': 'Fulvius', 'T2f-FA': 'Fabius', 'T2f-CR': 'Crispinus', 'T2f-LA': 'Laevinus', 'T2f-HS': 'Hanno', 'T2f-NS': 'Nero',
    'T2f-SC': 'Scipio', 'T2f-LF': 'Laelius', 'T2f-HB': 'Hasdrubal', 'T2f-LI': 'Livius', 'T2f-NE': 'Nero', 'T2f-NP': 'Nero\'s column',
    'T2h-SC': 'Scipio', 'T2h-HG': 'Hasdrubal', 'T2h-SY': 'Syphax', 'T2h-LM': 'Laelius', 'T2h-MS': 'Masinissa', 'T2h-HN': 'Hanno', 'T2h-CF': 'Carthaginian fleet', 'T2h-MG': 'Mago',
    'T2h-RG': 'Roman armies in Gaul', 'T2h-HA': 'Hannibal',
}
# forces that end (destroyed, killed, disbanded, taken, or handed on to another symbol): they leave the map after their last row. The others stay at their last place, marked as the last record.
HIDE = {'T2c1-SE', 'T2c2-MA', 'T2c2-CE', 'T2c2-MI', 'T2c2-HF', 'T2e-GR', 'T2e-FU', 'T2e-SY', 'T2e-HI', 'T2e-SC', 'T2e-PS', 'T2e-CN', 'T2e-SL', 'T2e-BO', 'T2e-RC',
        'T2f-FC', 'T2f-MA', 'T2f-HS', 'T2f-NS', 'T2h-HG', 'T2h-SY', 'T2h-HN', 'T2h-MG'}

# --------------------------------------------------------------------------- the end summaries and their bridges (what came next, ending "Next: ...")
END = {
    '2c1': dict(date='-0216-06-21', title='The eve of Lake Trasimene', sids='S196; S227; S202; S226; S199',
        text=("Hannibal has crossed the Apennines by the short way, through the flooded marshes of the Arno: four days and three nights in water, in which he loses most of his pack animals and the sight of an eye (%s). "
              "He has marched past the consul Flaminius at Arretium (modern Arezzo), burning the country to draw him on, and Flaminius has followed without waiting for his colleague (%s). "
              "Servilius, the other consul, is at Ariminum on the Adriatic (%s). On the evening before the battle the Roman army camps by Lake Trasimene (Lago Trasimeno) and Hannibal's army on a rise at the far end of the shore road; "
              "neither camp has been found, and both are drawn as possible sites.") % (cite('PWE-65', 'Polybius', 'Livy', 'Lazenby'), cite('PWE-66', 'Polybius', 'Livy'), cite('PWE-64', 'Polybius')),
        bridge=("By morning Hannibal's light troops, Celts and horse have taken their places in the hills above the shore road (Polybius 3.83.2-5; Livy 22.4.1-4); at first light "
                "the Roman column, a day behind him, marches in. Next: Battle of Lake Trasimene.")),
    '2c2': dict(date='-0215-08-02', title='The eve of Cannae', sids='S196; S227; S202; S226; S199',
        text=("Fabius would not fight Hannibal. Hannibal got out of the Falernian plain by night, by the trick of the burning oxen (%s), and wintered at Gerunium in Apulia (%s). In early summer 216 he left Gerunium and seized the citadel of Cannae, where the Romans kept the grain of the country round Canusium (%s). "
              "Rome sent out both consuls, Paullus and Varro, with eight legions, the largest army it had ever put in the field (%s). "
              "In Spain Gnaeus Scipio beat Hamilcar's fleet off the Ebro in the summer of 217, and in the autumn he and his brother Publius crossed the river for the first time and camped near Saguntum (%s; %s). "
              "On the Aufidus (modern Ofanto) Paullus camped with two thirds of the army, and put the other third across the river in a smaller camp (%s).")
             % (cite('PWC-31', 'Polybius', 'Livy'), cite('PWP-28', 'Polybius', 'Livy'), cite('PWP-29', 'Polybius'), cite('PWE-75', 'Polybius', 'Goldsworthy'), cite('PWC-34', 'Polybius', 'Livy'), cite('PWE-73', 'Polybius', 'Livy'), cite('PWE-76', 'Polybius', 'Livy')),
        bridge=("On the second of August it is Varro's turn to command. He leads the army out of both camps just after sunrise, takes the men of the larger camp over the river and forms facing south; "
                "Hannibal crosses at two places and forms opposite (Polybius 3.113.1-7, 3.114.5-8; Livy 22.45.5-46.9). Next: Battle of Cannae.")),
    '2e': dict(date='-0210-12-31', title='Where things stood at the end of 211 BCE', sids='S196; S227; S202; S226; S199',
        text=("By the end of 211 Rome has taken Syracuse and Capua and lost both Scipios in Spain. Syracuse fell to Marcellus in the autumn of 212 (%s). "
              "Capua, ringed by Roman lines, was not relieved: Hannibal's attack on the lines failed, his march on Rome did not draw the legions off, and the city surrendered (%s; %s; %s). "
              "In Spain the Scipios, who had divided their army, were killed twenty-nine days apart and Rome kept only the coast north of the Ebro (%s; %s). "
              "Hannibal, who had destroyed two Roman armies in 212, at Herdonea in Apulia and in Lucania (%s; %s), turned south from Rome toward Rhegium (%s).")
             % (cite('PWP-42', 'Polybius', 'Livy'), cite('PWC-46', 'Polybius', 'Livy'), cite('PWE-82', 'Polybius'), cite('PWP-43', 'Livy', 'Goldsworthy'), cite('PWC-44', 'Livy', 'Goldsworthy'), cite('PWC-45', 'Livy', 'Lazenby'), cite('PWC-43', 'Livy', 'Lazenby'), cite('PWC-75', 'Livy', 'Lazenby'), cite('PWE-83', 'Polybius')),
        bridge=("With Capua taken, Rome ships Claudius Nero from Puteoli to Tarraco in the last months of 211 with 6,000 Roman foot and 300 horse and as many Latin foot and 800 horse, to hold the line of the Ebro (%s). "
                "The next year the younger Scipio, son and nephew of the two dead generals, lands at Emporiae (%s). Next: Spain and Italy, 211 to 207 BCE.")
               % (cite('PWE-84', 'Livy', 'Lazenby'), cite('PWE-85', 'Livy', 'Lazenby'))),
    '2f': dict(date='-0206-06-22', title='Where things stood in June 207 BCE', sids='S196; S227; S202; S226; S199',
        text=("In Spain Scipio stormed New Carthage in a day in 209 and beat Hasdrubal Barca at Baecula in 208; Hasdrubal then left Spain for Italy (%s; %s). "
              "In Italy Fabius retook Tarentum in 209 and Marcellus was killed in an ambush in 208 (%s; %s). "
              "In the spring of 207 Hasdrubal crossed the Alps (%s), besieged Placentia and gave it up (%s), and sent six riders with a letter to his brother; they were taken near Tarentum and the letter was brought to Nero near Canusium (%s). "
              "Nero picked 6,000 foot and 1,000 horse and marched north, and entered Livius's camp by Sena at night (%s).")
             % (cite('PWP-46', 'Polybius', 'Livy'), cite('PWC-51', 'Polybius', 'Livy'),
                cite('PWP-47', 'Livy', 'Goldsworthy'), cite('PWC-52', 'Livy', 'Lazenby'), cite('PWE-86', 'Livy', 'Lazenby'), cite('PWC-53', 'Livy', 'Goldsworthy'), cite('PWE-87', 'Livy', 'Lazenby'), cite('PWE-88', 'Livy', 'Goldsworthy')),
        bridge=("Hasdrubal, hearing the trumpet sound twice in the consul's camp, guesses that a second consul has joined the army facing him by Sena, and in the night he marches for the Metaurus "
                "(Livy 27.46.4-47.11). Next: Battle of the Metaurus.")),
    '2h': dict(date='-0201-10-15', title='The eve of Zama', sids='S196; S227; S202; S226; S199',
        text=("Scipio beat the Carthaginian army at Ilipa in 206 and drove Carthage out of Spain; Gades, the last town, went over to Rome that autumn (%s; %s). "
              "He landed by Utica in 204 (%s), burned the two camps of Hasdrubal and Syphax by night in the spring of 203 and beat them on the Great Plains (%s; %s). "
              "Syphax was taken, and Cirta opened its gates to Masinissa (%s). Hannibal was recalled from Italy (%s). The armistice was broken in the winter of 203/202, and in 202 Scipio stormed the towns of the Bagradas valley (%s; %s). "
              "Hannibal marched inland from Hadrumetum and camped at Zama (%s). Masinissa joined Scipio with his horse and foot, and Hannibal came up to a hill 30 stades from the Roman camp (%s).")
             % (cite('PWC-55', 'Polybius', 'Livy'), cite('PWP-48', 'Livy', 'Goldsworthy'), cite('PWE-94', 'Livy', 'Lazenby'), cite('PWC-57', 'Polybius', 'Livy'),
                cite('PWC-58', 'Polybius', 'Livy'), cite('PWP-51', 'Livy', 'Lazenby'), cite('PWE-96', 'Livy', 'Goldsworthy'), cite('PWE-97', 'Polybius', 'Livy'), cite('PWE-98', 'Polybius', 'Goldsworthy'), cite('PWE-99', 'Polybius', 'Livy'), cite('PWE-100', 'Polybius', 'Livy')),
        bridge=("Scipio forms his three lines with the maniples one behind another, with Laelius and the Italian horse on the left and Masinissa and the Numidians on the right. "
                "Hannibal puts more than eighty elephants in front, then the mercenaries, then the Libyans and Carthaginians, and, more than a stade behind them, the veterans he brought from Italy "
                "(Polybius 15.9.2, 15.9.6-10, 15.11.1-3; Livy 30.32.11-33.7). Next: Battle of Zama.")),
}

# --------------------------------------------------------------------------- the bridges of the battles, rewritten so each opens the section it leads to
# Each battle's bridge already tells what the next section opens with (checked against that section's opening text); what changes is its closing sentences,
# which said "not built yet" and sent the reader back to the course page. OLD must occur exactly once in the bridge.
BRIDGE_TAIL = {
    'trebia': ("The next section, the Apennines to Lake Trasimene in the spring of 217 BCE, is not built yet. Next: back to the Punic Wars course page.",
               "Next: Into Etruria, spring 217 BCE: the Apennines to Lake Trasimene."),
    'trasimene': ("The next section, Fabius, the Falernian plain and the road to Cannae, is not built yet. Next: back to the Punic Wars course page.",
                  "Next: Italy, 217 to 216 BCE: Fabius, the Falernian plain and the road to Cannae."),
    'cannae': ("The long war, 216 to 211 BCE, the next section, is not built yet. Next: back to the Punic Wars course page.",
               "Next: The long war, 216 to 211 BCE."),
    'metaurus': ("Spain and Africa, 206 to 202 BCE, the next section, is not built yet. Next: back to the Punic Wars course page.",
                 "Next: Spain and Africa, 206 to 202 BCE."),
    # Zama leads into 3a, whose opening says: fifty years after Zama Carthage went to war with Masinissa without Rome's leave and its army starved near Oroscopa (Appian 70-73)
    'zama': ("In 149, more than fifty years later, Rome declares war again and sends both consuls to Africa (Appian 74-75).",
             "Fifty years later Carthage goes to war with Masinissa without Rome's leave, and in 150 its army is surrounded near Oroscopa and starved; in 149 Rome declares war again and sends both consuls to Africa (Appian 70-75)."),
}

# the Chapter 1 to 2 bridge (the Aegates), from P-4's rows PWE-141 to 154: it ends where section 2a opens (Spain, 221 BCE; Hannibal chosen general)
AEGATES_OLD_TAIL = "Twenty years later Hannibal, son of Hamilcar Barca, is chosen to command Carthage's army in Spain (Polybius 3.13). Next: Hannibal's march, 221 to 218 BCE."
AEGATES_NEW_TAIL = ("Carthage's own war is not over. The mercenaries, shipped home from Sicily and kept unpaid, march on the city and camp at Tunis, and with the Libyan towns about 70,000 men rise against it "
                    "(Polybius 1.66-70, 1.73; Goldsworthy p. 134). Hamilcar and Hanno put the revolt down; it has lasted three years and four months (Polybius 1.87-88; Hoyos p. 210). "
                    "In 237 Rome takes Sardinia and 1,200 talents more (Polybius 1.88.8-12). Late in 237 Hamilcar crosses to Spain with his army and his son Hannibal, then nine years old, and lands at Gades "
                    "(Polybius 2.1.5-6; Appian, Iberica 5). He is killed in battle after about nine years, and Hasdrubal, his son-in-law, takes the command (Polybius 2.1.7-9). "
                    "In 221 the army in Spain chooses Hannibal as its general (Polybius 3.13). Next: Hannibal's march, 221 to 218 BCE.")

# the siege's opening text begins with 3a's bridge (Scipio clears the traders out of the camp, then attacks Megara by night: Appian 115-117), so the siege opens where 3a ends
SIEGE_OLD = "Carthage has been at war with Rome for two years and has held out against three consuls."
SIEGE_NEW = ("Spring 147 BCE, where the last section left off. Scipio drives the traders out of his camp and restores discipline; then, one night, he attacks Megara, the great suburb of gardens inside the walls (Appian 115-117). "
             "Carthage has been at war with Rome for two years and has held out against three consuls.")


def about(sec):
    m = SEC[sec]
    p = ["The events, the forces and who held what come from the Punic Wars workbook: %s; F. W. Walbank's commentary on Polybius, J. F. Lazenby's Hannibal's War (1978), Adrian Goldsworthy's The Punic Wars (2000) and the Hoyos Companion to the Punic Wars (2011). Each item in the pane names its sources." % m['books'],
         "Dates are printed as closely as the sources give them: a year, a season or a month. Inside them the order of events is the playback's, never printed as a day. Roman calendar, not converted. "
         "Two of the books and the ancient writers sometimes differ by a year; the pane says which year the playback follows.",
         ("Italy, Sicily and Spain are shown at once, as the South Carolina orientation shows August 1780: every force at its full strength, labelled by its commander, and each town in the colours of the side that held it. "
          if sec in ('2e', '2f') else
          "Each force is one symbol, labelled by its commander or by its people. ") +
         "A route between two places is drawn straight unless a straight line would cross land or sea; no source gives these routes, so they are inferred and low. A force that is destroyed or handed on to another symbol leaves the map after its last record.",
         "Where the sources or the modern books disagree, a small cross (†) marks the item and the Hypotheses sheet gives each reading and says which one the playback follows. Where no source places a force, it is drawn inferred and low, with a wide circle.",
         "The map is a WarMapper reconstruction of the Mediterranean, not a period map. Names are the ancient ones, with today's beneath when zoomed in (Map options > Place names)."]
    if sec == '2h':
        p.insert(3, "Syphax and Masinissa fought for themselves before they sided with Rome or Carthage: each is a black triangle, labelled by king, until the sources put him with an army.")
    return p
