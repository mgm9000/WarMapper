"""Punic Wars, Session 15 (2 Dec 2026): Chapter 3's chain, as far as it can be built. Run once (it stops if its rows are loaded).

  python3 pipeline/punic_ch3_session15_2026_12_02.py      then: python3 tools/export_battles.py ; python3 tools/build.py

What it does. Section 3a (`pw3-war-declared`) has no rows: Session 13's list of 59 events was never approved and the step that places
3a's forces (Opus, project rule 1) was not run; Morgan chose, on 2 Dec 2026, to leave 3a for that step ("Settled part now; 3a waits for
Opus"). So this loads only what is settled:

  Summaries       an end summary and its bridge for `carthage-siege` (what the sources say of the fall and of what came next);
                  Zama's bridge loses "The Third Punic War is not built yet" (it is built in part)
  Next links      NPW13: the siege leads on to the course page (the last section of the story). No 3a link, since 3a is not built
  Hypotheses      PWH-93 (was the site cursed?), Session 13's row, read now on the page
  Gaps            PWG-40 (section 3a has no rows)
  courses/punic-wars/course.json   Chapter 3's text

Where the closing text comes from. Appian, Libyca 130-135 (White, Loeb 1912, S203), read on the page in the copy Morgan attached on 2 Dec 2026
(printed pp. 640-644); Goldsworthy pp. 353-354 (S199); Le Bohec in the Hoyos Companion, pp. 442-443 (S201). Polybius 38.20 for Hasdrubal's
surrender is as Session 14 cited it (S196). The wording is the playback's own; nothing is quoted. Not said on purpose: the salt (Session 13:
"no salt"; both books call it a later invention) and the weeping of Scipio.
"""
import json, os, sys
import openpyxl

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from punic_ch1_session7_2026_12_01 import Sheet

DIR = os.path.join(ROOT, 'data', 'WarMapper battle data')
WAR = os.path.join(DIR, 'Punic Wars.xlsx')
COURSE = os.path.join(ROOT, 'courses', 'punic-wars', 'course.json')
PB = 'carthage-siege'
TODAY = '2026-12-02'
WRITTEN = 'Written by Claude (Sonnet 5.5) from the loaded rows and, for the bridge, Appian 130-135, Goldsworthy pp. 353-354 and Hoyos pp. 442-443 read on the page, 2 Dec 2026 (Session 15); not yet reviewed by Morgan'

END_TITLE = 'Carthage: the fall, and what came next'
END_TEXT = ("On the seventh day suppliants come down from the temple of Eshmun, and about 50,000 men and women are let out of Byrsa by a narrow gate (Appian's figure). "
            "The 900 Roman and Italian deserters stay with Hasdrubal's family in the temple and set it on fire; Hasdrubal, the garrison's commander, goes to Scipio with an olive branch. "
            "In Appian's telling his wife, in sight of Scipio, kills her children and herself in the flames; Goldsworthy thinks the scene may be a literary invention (Appian 130-131; Polybius 38.20; Goldsworthy p. 353). "
            "Scipio gives his soldiers several days to plunder, keeps the gold, silver and temple offerings back, and burns the captured arms, engines and useless ships (Appian 133).")
END_BRIDGE = ("The Senate sends ten of its leading men to arrange Africa with Scipio. They order what is left of Carthage razed and forbid anyone to live there, with curses on anyone who settles on the site or at Megara; "
              "Appian says the ground itself was not declared accursed, while Le Bohec, after Macrobius, has Scipio consecrate it to the gods below (Appian 135; Hoyos p. 442). "
              "Towns that had stood with Carthage are to be destroyed; Utica is given the land from Carthage to Hippo; the rest pays a land tax and a tax on every person, and a praetor is to be sent from Rome each year to govern it. "
              "This is the creation of the Roman province of Africa, with Utica as its capital (Appian 135; Hoyos p. 443). "
              "Scipio sails home to the grandest triumph yet seen and takes the name Africanus, as his adoptive grandfather had (Appian 135; Goldsworthy p. 354; Hoyos p. 442). "
              "The war that began with an ultimatum in 149 is over. Next: back to the Punic Wars course page.")

ZAMA_OLD = 'The Third Punic War is not built yet. Next: back to the Punic Wars course page.'
ZAMA_NEW = ('In 149, more than fifty years later, Rome sends Carthage an ultimatum and the Third Punic War begins; of it, only the siege that ended it is built so far. '
            'Next: back to the Punic Wars course page.')


def main():
    wb = openpyxl.load_workbook(WAR)
    S = {n: Sheet(wb, n) for n in ('Summaries', 'Next links', 'Hypotheses', 'Gaps')}
    assert 'NPW13' not in S['Next links'].ids(), 'Session 15 is already loaded'
    assert 'PWH-93' not in S['Hypotheses'].ids() and 'PWG-40' not in S['Gaps'].ids()

    # the siege's end summary and bridge: dated at the end of its last phase (spring 146 BCE = astronomical -0145)
    e = '-0145-05-31'
    S['Summaries'].add({'playback_id': PB, 'kind': 'end', 'from': e, 'to': e, 'title': END_TITLE, 'text': END_TEXT, 'source_ids': 'S196; S199; S201; S203',
                        'how written': WRITTEN, 'bridge': END_BRIDGE})
    done = False
    for r in S['Summaries'].rows():
        if S['Summaries'].get(r, 'playback_id') == 'zama' and S['Summaries'].get(r, 'kind') == 'end':
            br = S['Summaries'].get(r, 'bridge'); assert ZAMA_OLD in br, br
            S['Summaries'].set(r, 'bridge', br.replace(ZAMA_OLD, ZAMA_NEW)); done = True
    assert done

    # Next: the last section of the story leads back to the course page
    S['Next links'].add({'link_id': 'NPW13', 'from_playback': PB, 'to_playback': 'course:punic-wars', 'label': 'Back to the Punic Wars course page', 'chapter': 'punic-3',
                         'notes': 'Chapter 3 (Session 15, 2 Dec 2026). The siege is the last section of the story, so Next returns to the course page. Section 3a is not built, so there is no link into the siege yet.'})

    S['Hypotheses'].add({'hypothesis_id': 'PWH-93', 'battle_id': 'CARTHAGE', 'question': 'Was the site of Carthage cursed after 146?',
        'reading_a': 'a) Appian: the ten commissioners forbade anyone to live on the site and put curses on anyone who settled there or at Megara, but the ground itself was not declared accursed (Libyca 135).',
        'reading_b': "b) Le Bohec, after Macrobius (Saturnalia 3.9.9-13): Scipio consecrated the soil to the gods of the Underworld, a gift that barred any mortal from settling on it (Hoyos p. 442).",
        'reading_c': 'c) The story that the ground was ploughed and sown with salt is a much later invention (Goldsworthy p. 354; Hoyos p. 443, who traces it to a Byzantine writer).',
        'evidence_for': 'Appian is the only continuous narrative of the settlement; Le Bohec cites Macrobius, a writer of about 400 CE.',
        'evidence_against': "The two readings differ on a point of religion, and neither can be tested; Zonaras (read only through a reader, PWG-30) is said to have the ground declared accursed. The Hoyos chapter's digs show the city abandoned, burnt and not dismantled (p. 443).",
        'adopted_reading': 'a) and b) both in the closing text, each with its author; no salt.',
        'adopted_because': "Session 13's proposal (the end summary says what each says), confirmed on the page in Session 15.",
        'confidence': 'low', 'status': 'Proposed', 'decided_by': 'Claude (session default); Morgan to confirm', 'decided_on': TODAY, 'reviewed_on': TODAY,
        'rows': 'carthage-siege: end summary and bridge', 'source_ids': 'S203; S199; S201',
        'next_step': 'Read Zonaras 9.30 and Macrobius 3.9 on the page (PWG-30).',
        'history': 'Session 13 (Opus), 2 Dec 2026: proposed in claude/punic-wars-session13-events.md. Session 15 (Sonnet), 2 Dec 2026: loaded with the end summary; Appian 135 (Loeb, printed p. 643), Goldsworthy pp. 353-354 and Hoyos pp. 442-443 read on the page.'})

    S['Gaps'].add({'gap_id': 'PWG-40', 'battle_id': 'CARTHAGE', 'gap': 'Section 3a (the consuls\' war, 149 to spring 147) has no rows',
        'effect on the data': "Chapter 3 is two sections and only the siege is built, so the chapter cannot be marked `gate` and the siege has no way back to a section before it. Session 13's list of 59 events (claude/punic-wars-session13-events.md) was never approved, and the step that places 3a's forces was not run.",
        'how to close it': "Morgan approves the list (Session 13, question 5); an Opus chat places 3a's forces, ties and legs (project rule 1); then 3a is loaded, the siege's opening text picks up 3a's bridge, and Chapter 3 is marked `gate`. 3a must end at Scipio's camp before Carthage in spring 147 (36.8625, 10.2350) and the Carthaginian camp five stades out (36.8640, 10.2540).",
        'status in v2': 'Open (new on 2 Dec 2026, Session 15).'})
    wb.save(WAR)

    c = json.load(open(COURSE, encoding='utf-8'))
    c['about'] = ("The three wars between Rome and Carthage, 264 to 146 BCE, told on maps in sections read in order (claude/punic-wars-prompt.md). Chapter 1 was built on 1 Dec 2026 (Session 7); "
                  "Chapter 2's four battles and Hannibal's march on 1 and 2 Dec 2026 (Sessions 10 to 12); its other campaigns are not built yet. Of Chapter 3 the Siege of Carthage was built on 2 Dec 2026 "
                  "(Session 14) and given its closing summary on the same day (Session 15); the section before it is not built. Edit this file, then run python3 tools/build.py courses.")
    ch = next(x for x in c['sections'][0]['chapters'] if x['id'] == 'punic-3')
    ch['about'] = ("Two sections, read in order. The Siege of Carthage is built and ends with a summary of the fall and of what came next, and Next returns to this page. "
                   "The campaign before it (the consuls' war of 149 to 147) is not built yet, so this chapter is not yet read start to finish.")
    open(COURSE, 'w', encoding='utf-8').write(json.dumps(c, ensure_ascii=False, indent=1))
    print('Session 15 loaded: siege end summary and bridge, Zama bridge, NPW13, PWH-93, PWG-40, course text')


if __name__ == '__main__':
    main()
