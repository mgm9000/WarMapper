"""Morgan, 30 Dec 2026: "there should be no reference to class dates or "Hist-340" or class schedules in public facing materials" and
"yes make these fixes". A dated script (not a change file), because it renames ids and edits free-text sheets:

  course id hist-340      -> us-military-history
  chapter id hist-340-greene -> greene-southern-campaign   (hist-340-sc, the chapter it replaced, too)

and rewords every data cell that named the course, a class number or a class date. Run once, from the top of the repository."""
import glob, os, sys
sys.path.insert(0, 'tools'); import data_io

COURSE, CHAPTER = 'us-military-history', 'greene-southern-campaign'
MAPS = 'U.S. Military History maps'

# Whole cells rewritten, by (book, sheet, key, column). Each must hold `has` now, or nothing is written.
CELLS = [
 ('Revolutionary War', 'Campaigns', 'ARW-GR0', 'notes', 'Phase 0 of the HIST 340', 'Phase 0 of the Greene preview chapter. Its rows come with Session 3.'),
 ('Revolutionary War', 'Campaigns', 'ARW-GL', 'notes', 'claude/hist-340', 'The lead-up page of the Greene chapter: four views, 1780. It replaces the operational brief (campaign ARW-GR0) in the chapter. Loaded in Session 3 (Sonnet), 12 Dec 2026.'),
 ('Revolutionary War', 'Gaps', 'GG09', 'how to close it', 'HIST 340', 'Run the Opus audit of the position rows if Morgan says yes.'),
 ('Revolutionary War', 'Next links', 'N02', 'notes', 'HIST 340, 16 Jan: ', "Cowpens leads on to Greene's campaign (Session 5, 29 Nov 2026; N02 led straight to Guilford Courthouse until then)."),
 ('Revolutionary War', 'Next links', 'N03', 'notes', 'HIST 340, 16 Jan: ', 'The campaign leads on to Guilford Courthouse (Session 5, 29 Nov 2026).'),
 ('Revolutionary War', 'Next links', 'N04', 'label', 'HIST 340', 'Back to the ' + MAPS),
 ('Revolutionary War', 'Next links', 'N04', 'notes', 'course page', "The chapter's last section returns to the page of maps (Session 1, answer 12)."),
 ('Sources and notes', 'Chapters', CHAPTER, 'notes', 'class 2 (16 Jan)', None),
 ('Sources and notes', 'Chapters', 'trenton-campaign', 'notes', 'HIST 340 course page', None),
 ('Sources and notes', 'Gaps', 'SCG06', 'gap', 'syllabus reading', "Ward, The War of the Revolution, vol. 2, ch. 68 ('Before Cowpens') was not read for the South Carolina orientation."),
 ('Sources and notes', 'Gaps', 'SCG06', 'how to close it', 'Canvas', "Read Morgan's copy (war_cowpens.pdf) against the Hypotheses rows SCH01-SCH17 and note agreement or difference by page."),
 ('Sources and notes', 'Source candidates', 'SC-ATL03', 'notes', 'syllabus', 'Primary source; Grant and Sherman letters are also in S93 and S94.'),
 ('Sources and notes', 'Sources', 'S85', 'notes', 'HIST 340', "Supplied by Morgan as a PDF (30-21.pdf). Used 23 Nov 2026 to find which chapters and pages cover Trenton, Cowpens, Guilford Courthouse, Gettysburg, the Atlanta campaign and Manila/Luzon. Chapter openers: ch. 3 p. 45, ch. 4 p. 75, ch. 9 p. 199, ch. 10 p. 223, ch. 11 p. 253, ch. 12 p. 283, ch. 13 p. 307. The link opens the Center of Military History file; Claude could not open that page from the workspace (not checked)."),
 ('Sources and notes', 'Sources', 'S85', 'used_for', 'HIST 340', 'background; GUIL'),
 ('Sources and notes', 'Sources', 'S86', 'used_for', 'syllabus', 'ARW: TREN (pp. 70-72)'),
 ('Sources and notes', 'Sources', 'S87', 'used_for', 'syllabus', "ARW: Cowpens (pp. 96-98, map 11 on p. 97), Greene's Carolina campaign (pp. 95-98), Guilford Courthouse (p. 98)"),
 ('Sources and notes', 'Sources', 'S88', 'notes', 'syllabus', 'Not read beyond the chapter opener. Listed because it bears on the Civil War battles.'),
 ('Sources and notes', 'Sources', 'S88', 'used_for', 'syllabus', 'ACW: background'),
 ('Sources and notes', 'Sources', 'S89', 'notes', 'syllabus', 'Not read beyond the chapter opener.'),
 ('Sources and notes', 'Sources', 'S89', 'used_for', 'syllabus', 'ACW: background'),
 ('Sources and notes', 'Sources', 'S90', 'notes', 'syllabus', 'Read 23 Nov 2026 for the page map. Gettysburg is in this chapter.'),
 ('Sources and notes', 'Sources', 'S90', 'used_for', 'syllabus', 'ACW: GETT (pp. 261-266)'),
 ('Sources and notes', 'Sources', 'S91', 'notes', 'syllabus', 'Read 23 Nov 2026 for the page map (Atlanta pp. 292-295). Battles not yet in the workbook.'),
 ('Sources and notes', 'Sources', 'S91', 'used_for', 'syllabus', 'ACW: Atlanta campaign (pp. 292-295)'),
 ('Sources and notes', 'Sources', 'S92', 'type', 'HIST 340', 'Secondary: scholarly history'),
 ('Sources and notes', 'Sources', 'S92', 'used_for', 'HIST 340', 'SC orientation, COWP and GUIL cross-checks (recorded in Hypotheses)'),
 ('Sources and notes', 'Sources', 'S93', 'type', 'HIST 340', 'Anthology of primary sources and essays'),
 ('Sources and notes', 'Sources', 'S93', 'citation', 'Canvas', 'Boston: Houghton Mifflin, 1999. Excerpts used: Washington 1783, Constitution and Bill of Rights, Lee and Davis, Grant and Sherman, Pershing'),
 ('Sources and notes', 'Sources', 'S93', 'rights', 'Canvas', 'Not confirmed; presume in copyright (published anthology). No link; not hosted.'),
 ('Sources and notes', 'Sources', 'S93', 'notes', 'syllabus', 'The Grant and Sherman documents bear on the Atlanta campaign. Not read.'),
 ('Sources and notes', 'Sources', 'S93', 'used_for', 'HIST 340', 'background'),
 ('Sources and notes', 'Sources', 'S94', 'type', 'HIST 340', 'Anthology of primary sources'),
 ('Sources and notes', 'Sources', 'S94', 'citation', 'Syllabus', 'Walter Millis, ed., American Military Thought (Indianapolis: Bobbs-Merrill, 1966). Pages 60-67 (Militia Act of 1792), 143-160 (Grant and Sherman letters)'),
 ('Sources and notes', 'Sources', 'S94', 'rights', 'Canvas', 'Not confirmed; presume in copyright. No link; not hosted.'),
 ('Sources and notes', 'Sources', 'S94', 'notes', 'syllabus', 'The Grant and Sherman letters bear on the Atlanta campaign. Not read.'),
 ('Sources and notes', 'Sources', 'S94', 'used_for', 'HIST 340', 'background'),
]

# Words and ids replaced in every cell of every sheet, longest first.
WORDS = [
 (' (HIST 340 chapter)', ''), ('(HIST 340 Greene preview)', '(Greene preview)'), ('(HIST 340 Greene lead-up)', '(Greene lead-up)'),
 ('Next: back to the HIST 340 course page.', 'Next: back to the %s.' % MAPS),
 ('(for HIST 340: the South Carolina orientation, then Cowpens)', '(the South Carolina orientation, then Cowpens)'),
 ('23 Nov 2026: HIST 340 course page (session 1).', '23 Nov 2026: the U.S. military history page of maps (session 1).'),
 ('the Canvas-only readings that bear', 'the other readings that bear'),
 ('claude/hist-340-greene-brief-prompt.md', 'the Greene brief prompt'), ('claude/hist-340-greene-lead-up-prompt.md', 'the Greene lead-up prompt'),
 ('course:hist-340', 'course:' + COURSE), ('hist-340-greene', CHAPTER), ('hist-340-sc', CHAPTER), ('hist-340', COURSE),
 ('HIST 340 ', ''), (' HIST 340', ''), ('HIST 340', 'U.S. military history'),
]

def reword(v):
    for a, b in WORDS: v = v.replace(a, b)
    return v

def main():   # not run on import: tests/pages/data_guard.py takes reword() from here
    S = data_io.sheets()
    changed = 0
    # 1. the cells rewritten whole, each checked against what it holds now
    for book, sheet, key, col, has, new in CELLS:
        T = data_io.table(book, sheet)
        if sheet == 'Chapters' and key == CHAPTER: key = 'hist-340-greene'
        old = T.get(key, col)
        assert has in old, '%s/%s %s %s no longer holds %r: %r' % (book, sheet, key, col, has, old)
        if new is None:   # the two chapter notes: only the phrases that name the course or the class
            new = old.replace('Preview chapter for HIST 340, class 2 (16 Jan).', 'Preview chapter.').replace('the HIST 340 course page', 'the U.S. Military History page of maps').replace('the course page', 'the page of maps')
        T.set(key, {col: new}); changed += 1
    # 2. ids and words everywhere (tables through the table object, free-text sheets row by row)
    for p in sorted(glob.glob(os.path.join(data_io.csv_dir(), '*', '*.csv'))):
        book, sheet = os.path.basename(os.path.dirname(p)), os.path.basename(p)[:-4]
        rows = data_io.table(book, sheet).rows if S[sheet]['kind'] == 'table' else data_io.read_file(p)
        n = 0
        for r in rows:
            for i, v in enumerate(r):
                w = reword(v)
                if w != v: r[i] = w; n += 1
        if n and S[sheet]['kind'] != 'table': data_io.write_file(p, rows)
        changed += n
    print('cells changed:', changed)
    print('sheets written by the table save:', len(data_io.save()))


if __name__ == '__main__':
    main()
