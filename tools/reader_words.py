"""What a reader may see (Morgan, 1 Jan 2027).

  D-615  No reader sees a working note anywhere: our ids (D-, SR-, PWH-, PN- and the like), Morgan as the project's owner, Claude and the model
         names, session numbers, "workbook" or "sheet" of ours, our fixes, audits and approvals. The notes stay in the CSV files.
  D-382  No historian's name and no source reference in a box or a label over a map (ancient writers count). The text pane keeps them.

Two functions, used by tools/export_battles.py and tools/build.py; nothing here changes a position, a time, a route or a rating, and no column
and no part of the battle file format changes.

  clean(text)  the text as any reader may see it (the pane, the boxes, the lists, the downloads)
  box(text)    the same text as a box or a label over the map shows it: without writers' names and references

Rules do the repeating shapes. What the rules cannot do well is written out by hand in tools/reader_words.json: {"notes": {sentence: words},
"box": {sentence: words}}. A sentence is looked up after the rules, so a changed cell in a CSV file falls back to the rules, and the check
(export_battles.py --check) fails if a note or a name is still there.
"""
import json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))


def _load():
    p = os.path.join(HERE, 'reader_words.json')
    d = json.load(open(p, encoding='utf-8')) if os.path.exists(p) else {}
    return d.get('notes', {}), d.get('box', {})


def _key(x):
    return x.strip().rstrip('. ')


NOTES, BOX = [{_key(k): v for k, v in d.items()} for d in _load()]

# ------------------------------------------------------------------------------------------------------------------- pieces of text
ABBR = r'(?:\b(?:pp?|vol|ch|n|St|Gen|Col|Lt|Capt|Mr|Mt|Ft|No|ff|cf|Cf|Lib|Hann|Fig|Maj|Brig|Sgt|Dr|Gov|Sir|approx|v|viz|[A-Z]))\.$'


def sentences(s):
    """[(sentence, the space after it)], splitting outside brackets and never after an abbreviation."""
    out, depth, start = [], 0, 0
    for m in re.finditer(r'[()\[\]]|(?<=[.!?])\s+(?=[A-Z\d("†\'*\[])|(?<=[.!?]["\'])\s+(?=[A-Z("†*\[])|\n+', s):
        t = m.group(0)
        if t in '([': depth += 1
        elif t in ')]': depth = max(0, depth - 1)
        elif '\n' in t or (not depth and not re.search(ABBR, s[start:m.start()])):
            out.append((s[start:m.start()], t)); start = m.end()
            if '\n' in t: depth = 0
    out.append((s[start:], ''))
    return out


def join(pairs):
    out = ''
    for x, sp in pairs:
        if x.strip(): out += x + sp
    return out.strip()


def brackets(s, fn):
    """Run fn over the inside of every pair of brackets, inner pairs first; fn returns the new inside, or '' to take the brackets away."""
    out, stack = [''], 0
    for ch in s:
        if ch == '(':
            out.append(''); stack += 1
        elif ch == ')' and stack:
            inner = out.pop(); stack -= 1
            new = fn(inner)
            if new: out[-1] += '(' + new + ')'
            else: out[-1] = re.sub(r'[ \t]+$', '', out[-1]) + '\x01'   # where brackets went: the space before them went too
        else:
            out[-1] += ch
    while stack:
        inner = out.pop(); out[-1] += '(' + inner; stack -= 1
    r = out[0]
    r = re.sub(r'^\x01[ \t]*', '', r)
    return r.replace('\x01', '')


def parts(inner, sep):
    out, depth, last = [], 0, 0
    for m in re.finditer(r'[()]|' + sep, inner):
        t = m.group(0)
        if t == '(': depth += 1
        elif t == ')': depth -= 1
        elif not depth: out.append(inner[last:m.start()]); last = m.end()
    out.append(inner[last:])
    return out


def tidy(new, old):
    new = re.sub(r'[ \t]{2,}', ' ', new)
    new = re.sub(r' +([,.;:!?])(?=\s|$|["\')\]])', r'\1', new)
    new = re.sub(r'([,;:])(?:\s*[,;:])+', r'\1', new)
    new = re.sub(r'[,;:]\s*([.!?])(?=\s|$)', r'\1', new)
    new = re.sub(r'(?<!\.)\.\.(?!\.)', '.', new)
    new = new.strip(' \t;,:')
    if new and new[0].islower() and old[:1].isupper(): new = new[0].upper() + new[1:]
    return new


# ------------------------------------------------------------------------------------------------------------------- working notes (D-615)
DATE = r'\d{1,2}(?:[-–]\d{1,2})? (?:Nov|Dec|Jan)[a-z]* 202[67]'
MODEL = r'(?:Claude|Opus|Fable|Sonnet)(?: \d\.\d)?'
OURID = r'(?:(?:PWH|PWG|PWP|PWE|PWC|SCC|SCH|CGH|GRH|SCG|GLE|GLF|BP|SR|TR|CGE|CGP|PN|ME|TS|HM)-?[A-Z0-9]*\d[A-Z0-9-]*|PN-[A-Z0-9-]+|D-\d+|(?:YG|YC|CH|CG|LZ)\d+|C\d\d)'
ROWID = r'(?:(?:PW-|T\d[a-z]?-|GB-|GL-|GBP|SC-)[A-Za-z0-9-]+|[MP]\d{1,3}\b|cut\d[A-Z]|CP\d+)'

# what makes a piece of a bracket a note and nothing else
PURE = [r'(?:register )?%s(?:\s*\(\d\))?(?: [a-z])?(?:,? ?(?:open|decided|low|on the day|[a-z]))?' % OURID,
        r'(?:see )?(?:rows? )?%s(?: (?:to|and) (?:%s|\d+))?' % (ROWID, ROWID),
        r'(?:D-\d+,? )?Morgan(?:\'s)?(?:,| on)? ?(?:D-\d+,? )?(?:%s)?(?:,? ?D-\d+(?: [a-z])?)?' % DATE,
        r'(?:D-\d+, )?Morgan: (?:yes|agreed)', r'(?:D-\d+, )?Morgan\'s (?:decision|choice|answer) ?\d*(?:, %s)?' % DATE,
        r'Morgan\'s (?:choice|word)(?: of)? %s' % DATE, r'Morgan(?: kept the arrow)?, \d{1,2} (?:Nov|Dec)(?: 202\d)?',
        r'(?:the )?(?:%s )?(?:audit)(?: of [A-Z]-\d+)?(?:,? %s)?' % (MODEL, DATE), r'[A-Z]-\d+ audit', r'after C-\d+\'s audit',
        r'%s(?:,? ?%s)?' % (MODEL, DATE), r'Claude \(%s\)' % MODEL, DATE, r'(?:Session \d+[a-z]?)(?: \(%s\))?(?:,? %s)?' % (MODEL, DATE),
        r'Session \d+[a-z]?(?: method| step \d+)?', r'connection rule', r'SR-\d+', r'[CNRPQFW]-\d+(?: [a-z])?', r'phase_from_share', r'pipeline/\S+', r'\S+\.(?:py|json|csv|md)',
        r'(?:Georeference|Places|Hypotheses|Conflicts|Battles) sheet', r'the sheet\'s NOT_DRAWN list', r'the gaps are listed in the session notes', r'CH\d\d open',
        r'NOT_DRAWN', r'Morgan after the audit', r'(?:its|the siege\'s) row %s' % ROWID, r'C-LZ\d+', r'A\d{3}', r'date_precision \w+', r'RPW-\S+', r'SC75-\S+', r"the event's playback_at",
        r'as the %s audit read it' % MODEL, r'decided by Morgan on %s' % DATE, r'Session \d+[a-z]? audit(?:, %s)?' % DATE, r'since %s' % DATE, r'Fix \d+[a-z]?', r'option [A-Z]', r'not yet on the sheet', r'to trace in Session \d+', r'SB\d\d\S*',
        r'see the Hypotheses sheet', r'Morgan\'s note', r'proposed %s' % OURID, r'W-\d+(?: [a-z])?', r'(?:conflicts? \d+|F\d|E\d|HM\d|TB\d|CN\d|ME\d|TT\d|SI\d|L\d)', r'gap %s' % OURID, r'rows? [A-Z0-9-]+(?: to [A-Z0-9-]+)?']
PURE_RE = re.compile(r'^(?:%s)$' % '|'.join(PURE))


def note_part(inner):
    """The inside of one bracket, without the pieces that are only ours."""
    if re.fullmatch(r'†|\d+', inner.strip()): return inner
    kept = []
    for p in parts(inner, r';\s*'):
        q = p.strip()
        q = re.sub(r'^Morgan\'s answer \d+: ', '', q)
        q = re.sub(r'^(?:the )?%s audit, %s: ' % (MODEL, DATE), '', q)
        q = re.sub(r'^Session \d+[a-z]?, ', '', q)
        q = re.sub(r'^(?:%s|%s)(?: [a-z])?: ' % (OURID, ROWID), '', q)
        q = re.sub(r'^%s: |^pipeline/\S+: |^Battles sheet \w+: ' % DATE, '', q)
        if PURE_RE.match(q.strip()): continue
        pieces = [x for x in parts(q, r',\s*')]
        left = [x for x in pieces if not PURE_RE.match(x.strip())]
        if not left: continue
        if len(left) < len(pieces): q = ', '.join(x.strip() for x in left)
        q = re.sub(r':\s*%s(?: [a-z])?$' % OURID, '', q)
        if PURE_RE.match(q): continue
        kept.append(q)
    return '; '.join(kept)


# phrases taken out of, or changed inside, any text
SUBS = [
    (r'Estimated by Claude', 'Estimated'),
    (r'\s*\[MERGE-\d+[A-Z]+\] Added \d+ \w+ \d{4} so (?:that )?[^.]*\.', ''),
    (r'\s*\bv\d: this row now covers only the (days?) before the next dated sketch; its line is still from the text\.', r' Shown only for the \1 before the next dated sketch; the line is from the text.'),
    (r'\s*:? ?[Ss]ee %s on the Hypotheses sheet' % OURID, ''),
    (r', the (bank|site|reading) Morgan adopted on %s' % DATE, r' (the choice of \1 is inferred)'),
    (r', which Lazenby \(p\. 218\) calls a plausible hypothesis and Morgan chose on %s' % DATE, ', which Lazenby (p. 218) calls a plausible hypothesis (the choice is inferred)'),
    (r'Morgan\'s reading', 'Inferred'),
    (r',? as Session \d+ read (?:him|it|them)', ''),
    (r',? at Morgan\'s word(?: \((?:[^()]|\([^()]*\))*\))?', ''),
    (r'\s*Copy of [A-Z]+-[A-Z]+ for the lead-up page(?: \(Session \d+ \(%s\), %s\))?\.?' % (MODEL, DATE), ''),
    (r'\s*Session \d+ row \(Session \d+ \(%s\), %s\)\.?' % (MODEL, DATE), ''),
    (r'\s*Session \d+ row \(track [A-Za-z0-9-]+\)\.?', ''),
    (r'\s*Proposed by (?:Claude|Opus)[^;.]*; disputed', ' Disputed'),
    (r'\s*Proposed by (?:Claude|Opus)(?:\s*\((?:[^()]|\([^()]*\))*\))?[^.]*\.?', ''),
    (r'\s*\[T\d+\]', ''),
    # the names list: a place's point, said without our codes
    (r',? (?:proposed new index row|proposed for the index row,) (?:%s|low)' % OURID, ''),
    (r',? (?:at|by) the (?:point of the names index|names[ -]index point)(?: of [A-Z][A-Za-z ]+)? \(%s\)' % OURID, ''),
    (r'point of the modern town, to check against Pleiades or GeoNames(?: \(Session \d+ method\))?', 'point of the modern town, not yet checked against a gazetteer'),
    (r', where the names index puts', ', where WarMapper puts'),
    (r'\bfrom the names index\b', "from WarMapper's list of names"),
    # our tables
    (r'The positions come from the (?:Punic|Revolutionary) War[s]? workbook, built from', 'The positions are built from'),
    (r'Unit positions come from the Revolutionary War workbook(?: \([^()]*\))?, built from', 'Unit positions are built from'),
    (r'come from the Punic Wars workbook:', 'come from these sources:'),
    (r',? and the (?:workbook\'s )?Hypotheses sheet gives (?:them all|each reading(?: and says which one the playback follows)?)', ''),
    (r'[;,] the (?:workbook\'s )?Hypotheses sheet gives (?:them all|each reading(?: and says which one the playback follows)?)', ''),
    (r', the workbook\'s Hypotheses sheet gives each reading and says which one the playback follows', ', the map follows one reading'),
    (r'\s*\(Georeference sheet\)', ''),
    # our own page ids and the words of the data sheets
    (r'\s+Claude\.$', ''),
    (r' on the sheet [a-z]+-\d+\b', ' on the map'), (r'\bon their first rows\b', 'in their first positions'),
    (r'\bare row cut1L\b', 'are shown separately'), (r'\bthree section rows\b', 'three sections'), (r'\s*\(gap TG\d+\)', ''),
    (r'(9 a\.m\.; )this position still says 09:30', r'\g<1>09:30 is shown here'),
    (r'\bAs SCP\d+ \(sc-orientation\):\s*', ''), (r'\bAs SCP\d+ \([^()]*\) of sc-orientation, which', 'The point'),
    (r'\bAs clash SCC\d+ \(sc-orientation\): ', ''), (r'\bAs SCC\d+ \(sc-orientation\), with its sources\.?', ''),
    (r',? on sc-orientation\b', ', in the opening phase'), (r'\s*\((?:workbook )?Labels, sc-orientation[^()]*\)', ''),
    (r'\bThe "Not checked" row, now read: ', ''), (r'\bGUIL rows; ', ''),
    (r'\bThe exporter flags the pace \(', 'The pace is fast ('), (r'\bthe exporter works out\b', 'worked out'),
    (r'\bThe clash row itself\b', 'The clash itself'), (r'\b[Pp]osition rows?\b', 'positions'),
    (r'\b(the|this|The|This) row\b(?! (?:of|galley))', r'\1 position'), (r"(\w's) row\b(?! (?:of|galley))", r'\1 position'),
    (r'\b(own|other|corps|Corps) rows\b', r'\1 positions'), (r'\bthe corps row\b', "the corps's own line"),
    (r'\bthe opening rows of \w+', 'at the start of that battle'), (r'\bthe rows of the next phase\b', 'where they stand in the next phase'),
    (r'\bthe v1 point\b', 'the first point'),
    # our own list of battles
    (r',? ?\b(?:via|as) Morgan\'s list(?: reads it| gives (?:it|them))?(?=\s*[,.;)(])', ''),
    (r'Morgan\'s list for the ABT page', 'the ABT page'),
    (r'Read in Morgan\'s list,', 'Read in a list of the battles,'),
    # whose choice a reading is: "inferred", or the one drawn, never a plain fact
    (r':? ?Morgan chose this reading(?: on %s)?(?:, after the audit)?' % DATE, ': this is the reading drawn'),
    (r'which Morgan chose\b', 'which is the reading followed'),
    (r',? as Morgan asked(?: for [^.("]*[a-z])?(?: \("[^"]*"\))?(?=[.;,]|$)', ''),
    (r';? ?Raised to (\w+) by Morgan, \d+ (?:Nov|Dec)', ''),
    # ids left at the end of a sentence or a clause
    (r':\s*%s(?: \(\d\))?(?=[.;]|$)' % OURID, ''),
    (r';\s*see (?:the )?(?:%s|Conflicts sheet|Hypotheses sheet)(?=[.;]|$)' % OURID, ''),
    (r',? rows? P\d+ to P\d+', ''),
    (r'\bv2 reads it\b', 'it is read'),
    (r'lat/lon = (.+?); line_end = (.+?)\.?$', r'The line runs from the \1 to the \2.'),
    # change history
    (r',? (?:and )?since the refit of %s' % DATE, ''),
    (r'(extended to North Carolina|set on this same ground) on \d+ \w+ 2026', r'\1'),
    (r'read again (\d+ \w+ 2026) \(S121\) after the audit found the first reading about \d+ m off', r'read \1 (S121)'),
    (r'^Kind in the proposed row: court house ', ''),
    (r':? ?printed at Morgan\'s decision of \d+ \w+ \d{4}', ''),
    (r"read from the datasets' places\.csv", 'read from the Pleiades downloads'),
    (r"read from the place's JSON", "read from the place's record"),
    (r'\s*trail_keep_until .*$', ''),
    (r'[;:]\s*see %s(?: and %s)?(?=[.;]|$)' % (OURID, OURID), ''),
    (r'\bas these rows do\b', 'as this map does'), (r'\bthe reverse of these rows\b', 'the reverse of the order drawn here'),
    (r',? chosen by Morgan on %s' % DATE, ', the reading followed'),
    (r'\bthe (bank|site|reading) Morgan adopted on %s' % DATE, r'an inferred choice of \1'),
    (r',? adopted by Morgan on %s' % DATE, ' (inferred)'),
    (r':? ?the reading put to (?:Morgan|him)(?: in Session \d+)?', ''),
    (r'; Morgan chose (\w+), %s' % DATE, r'; \1 is taken (inferred)'),
    (r'\bthe names index point of (Placentia)', r"\1's point in WarMapper's list of names"),
    (r'\bnames[ -]index point\b', "point in WarMapper's list of names"),
    (r'\bthe names index\b', "WarMapper's list of names"),
    (r'\s*\((?:rows? (?:PW-[A-Za-z0-9-]*|[A-Z]\w*-?)|the opening rows of \w+)$', ''),
    (r'[;:]?\s*\bsee C-LZ\d+', ''), (r';?\s*recorded under CH\d+', ''), (r'\bv\d: (?=\w)', ''),
    (r"R-\d+'s sea lane", 'a sea lane'),
    (r':\s*pipeline/[\w./-]+\.(?:py|json)\b', ''), (r',? by pipeline/[\w./-]+\.(?:py|json)\b', ''),
    (r'\s*pipeline/[\w./-]+\.py \(Morgan: "[^"]*"\)\.?', ''), (r'\s*The head of the plan arrow GL-[^.]*\([^)]*\)\.', ''),
    (r" \(PWH-\d+'s candidate\)", ''), (r', as on the Places sheet\b', ''),
    (r'\s*(?:Before that (?:the point stood at )?|The point stood ).*?(?:in the water|in Session \d+\.|earlier that day)\.?', ''),
    (r'\blat/lon: ', 'First end: '), (r'\bline_end: ', 'Second end: '),
    (r',? and on which side of the battle it ran is the question of PWH-04', ', and which side of the battle it ran on is not known'),
    (r';? ?PWH-\d+ decided low', '; rated low'), (r', PWH-\d+, Open:', ':'), (r'\bthe adopted reading of PWH-\d+', 'the adopted reading'),
    (r'\bis PW-[A-Za-z0-9-]+', 'is shown separately'),
    (r'\bAt \w+\'s row T\w+-\w+-\d+: ', ''), (r'\bAs row T\d+ of the Trenton battle: ', 'As in the Trenton battle: '),
    (r'\bthe place row M\d+ gives', 'the place given'), (r' at Morgan\'s choice\b', ''),
    (r'\balready in this workbook for\b', 'used for'),
    (r'\bthe refit of \d+ \w+(?: 2026)?', 'the refit'), (r'\bthe fit of 26 Nov\b', 'the first fit'),
    (r'(?<![\w/-])sc-1775(?:\'s)?(?![\w/-])', lambda m: "the 1775 map's" if m.group(0).endswith("'s") else 'the 1775 map'),
]
SUBS = [(re.compile(a, re.M), b) for a, b in SUBS]

# a whole sentence that is only about our own work
ONLY_OURS = [
    r'\(?Corrected %s:.*' % DATE, r'Added by [A-Z]-\d+.*', r'Added %s so .*' % DATE, r'A copy of [A-Z0-9-]+ (?:of|\().*', r'Copy of [A-Z0-9-]+ of .*',
    r'New on this page(?: only)?\b.*', r'Tied to GL.*', r'No new row.*', r'Morgan approved the audit list.*', r'Quotation checked against .*',
    r'Session \d+[a-z]?(?: \(%s\))?(?:, %s)?\.?' % (MODEL, DATE), r'Session \d+[a-z]? audit(?:, %s)?(?:;.*)?\.?' % DATE,
    r'Named in (?:the )?Session \d+ note(?:; McCrady p\. \d+)?\.?', r'(?:%s)(?:[,;] ?(?:%s))*\.?' % (OURID, OURID), r'%s(?: \(\d\))?(?: on the day)?\.?' % OURID,
    r'(?:[CN]-\d+) \(%s\)\.?' % DATE, r'(?:[CN]-\d+)\.', r'For Morgan.*', r'Note rewritten in Session .*',
    r'Audit of \d+ \w+ \d{4}: (?:both|moved)\b(?!.*(?:says|\bS\d+)).*', r'.*\bwhich the audit found wrong\.?', r'The audit found this stop missing.*',
    r'Before that the point stood at .*Session \d+\.\)?', r'Data pilot, \d+ \w+ \d{4}\.', r'Positions come from the data pilot spreadsheet.*',
    r'Unit positions come from the WarMapper battle data workbook.*', r'Each place is on the Places sheet\.',
    r'The events, the forces and who held what come from the Punic Wars workbook\.',
    r'R-\d+ (?:audit )?\([^()]*(?:\([^()]*\))?\): callout written .*', r'R-\d+ \(%s, %s\): Morgan\'s map review.*' % (DATE, MODEL), r'R-\d+ audit \(.*',
    r'N-7 .*callout added.*', r'N-7 \(.*Morgan\'s map review.*', r'N-7 audit \(.*', r'Until %s:? (?!.*\bputs\b).*' % DATE, r'Same result\.',
    r'\d+ \w+ 2026(?:, Morgan\'s review)?: (?:drawn|shown|moved)\b.*', r'Moved \d+ \w+ 2026, .*', r'The bars were read again .*', r'TRIAL\b.*',
    r'Session \d+: event link .*', r'Copied or written in Session .*', r'D-\d+ stop kept\.', r'trail_keep_until .*', r'Control %s.*' % OURID, r'The real row is .*',
    r'R-\d+ moved .*', r'In phase \d+, .*since R-\d+.*', r'Reached at 0\.\d+ of phase .*', r'Moved to seaward of .*', r'.*\bare row P\d+\.',
    r'Relief date: see \S+\.', r'The \w+ audit of .*, applied\.?', r'The names index point was brought .*', r'Morgan, \d+ \w+ 2026 \(.*\)\.?',
    r'[A-Z]-\d+ row \(track .*', r'Gap %s\.' % OURID, r'D-\d+ \([a-z]\).*(?:Morgan: "|ordering date moved).*', r'[A-Z]-\d+, \d+ \w+ 2026(?: \(Morgan.*\))?\.',
    r'Callout written for .*', r'Moved to the \w+ page \(pw2-.*', r'Replaces nothing the sources say: .*', r'The first draft (?:showed|drew) him .*', r'Without this position the brigade was drawn .*', r'Morgan, \d+ \w+ 2026(?:;.*)?\.?', r'A new slug: .*', r'The point in WarMapper\'s list of names was brought .*', r'Session \d+ step \d+ row .*', r'See (?:CH|YG|YC)\d+.*', r'Audit of \d+ \w+ 2026: .*no longer cited.*',
    r'The head of the plan arrow GL-.*', r'pipeline/.*', r'Morgan, "Where is .*', r'Moved about .* on \d+ \w+ 2026:.*', r'This page (?:joined|was part of) .*',
    r'Replaces the point of row M\d+ .*', r'Split from the linework layer .*', r'Morgan\'s map review.*', r'Marker on \S+ map, as Morgan\'s answer \d+', r'Settled:? .*Morgan\'s choice.*', r'Added by Morgan\'s decision .*']
DROP = re.compile(r'^(?:%s)$' % '|'.join(ONLY_OURS))

# a label in front of a sentence that says which of our steps wrote it
LEAD = re.compile(r'^(?:[A-Z]\d(?:/[A-Z]\d)? \(Session \d+ audit \(%s\), %s\): |%s audit,? %s: |(?:[A-Z]-\d+|%s)(?: audit)?(?: \((?:%s)[^()]*\))?(?:, %s)?(?: \((?:[^()]|\([^()]*\))*\))?: )'
                  % (MODEL, DATE, MODEL, DATE, DATE, MODEL, DATE))


ID2 = (r'(?:(?:PWH|PWG|PWP|PWE|PWC|SCC|SCH|SCE|SCP|CGH|CGP|CBP|GRH|GLE|GLF|GLP|GSE|TAE|TAH|TLH|TLF|GH|GP|TC|TG|CP|RC|RPW-AE|PW-CA)-?\d+(?:-\d+)?[A-Z]?'
       r'|(?:TA-CO|GC-GR|GL-GR|GL-CW|PW-CA|GLE|GB-[A-Z]{2})-[A-Z0-9]+|T2[a-z0-9]*-[A-Z]{2}-\d+|[CPT]\d\d|A\d{3})(?![\w-])')
IDS = r'%s(?:(?:, | and |/| to )%s)*' % (ID2, ID2)

SENT = [(re.compile(a), b) for a, b in [
    (r'^(?:Named in|Replaces) %s(?: \(part\))?(?:[.;]\s*|$)' % ID2, ''),
    (r'^(?:(?:No longer )?[Tt]ied to|The same event as|Carried from|Part of the|Added to keep your) %s\b.*' % ID2, ''),
    (r'^(?:Its strength|Strength|End|Arrival|Gap|At that point|The distance between the lines|Where the lane was):? (?:see )?%s\.?$' % ID2, ''),
    (r'^Disputed: see %s' % ID2, 'Disputed'),
    (r'^Control place %s(?: \([^()]*\))?$' % ID2, ''),
    (r'^(?:Control place|Clash) %s \([^()]*\) with a (wide|wider) circle' % ID2, r'Drawn with a \1 circle'),
    (r'^Control place %s(?: \([^()]*\))? with a (wide|wider) circle' % ID2, r'Drawn with a \1 circle'),
    (r'^Clash %s with a (wide|wider) circle' % ID2, r'Drawn with a \1 circle'),
    (r'^%s settled(?= by|:)' % ID2, 'Settled'), (r'^%s keeps (\d+ \w+ \d{4}):' % ID2, r'\1 is kept:'), (r'^%s \(([^()]*)\)$' % ID2, r'\1'),
    (r'\bPlace: %s \(([^()]*)\)' % ID2, r'Place: \1'), (r'\bTied to %s on this page; t' % ID2, 'T'), (r'\bEnds %s; n' % ID2, 'N'),
    (r'^The same point as the page\'s own positions .* \((.*)\)$', r'The same point as \1, elsewhere on this page'),
    (r'^As %s of the [^:]+: ' % ID2, ''), (r'^At \w+\'s (?:row|position) T\w+-\w+-\d+: ', ''), (r'; the army is %s\b' % ID2, ''),
    (r'^The clash the pane line %s already told, drawn' % ID2, 'Drawn'), (r'\b%s\'s window\b' % ID2, 'the window'),
    (r' from GL-CW-\d+,', ','), (r'\b%s is (the first British hold), (\d+ \w+)' % ID2, r'\1 is \2'), (r'\binferred from %s\b' % ID2, 'inferred'),
    (r'\b%s dates this\b' % ID2, 'another account dates this'), (r'; as %s(?=\.|$)' % ID2, ''), (r'(?<=\()%s: ' % ID2, ''),
    (r'\boffset slightly from P\d\d\b', 'offset slightly'), (r'^P\d\d split in two', 'Split in two'), (r'\bas clash %s records\b' % ID2, 'as recorded elsewhere'),
    (r'[:;,] (?:see )?%s(?:, settled(?: from Babits and Howard)?)?(?=[).;,]| \(|$)' % ID2, ''),
    (r'^(?:Tied to|See|see|As|as|Ends) %s(?: on this page| (?:on|for) its strength| \(the brief\))?\.?$' % IDS, ''),
    (r'^%s\.?$' % IDS, ''),
    (r'^As (?:clash )?%s \(the brief\): ' % ID2, ''),
    (r'^As (?:clash )?%s \(((?:[^()]|\([^()]*\))*)\)' % ID2, r'\1'),
    (r'^As (?:clash )?%s: ' % ID2, ''),
    (r'^(?:Clash )?%s \(the (.*)\)$' % ID2, r'The \1'),
    (r'^Place: %s \((.*)\)\.?$' % ID2, r'Place: \1.'),
    (r'^Ends %s; ' % ID2, ''),
    (r'\bthe position at Rome, %s\b' % ID2, 'at Rome'),
    (r'\s*\((?:(?:see|See|as|As|gap|route|its position|the siege\'s position|recon road|Tied to|tied to) )?%s\)' % IDS, ''),
    (r'[;,] (?:see|gap|route) %s(?=[).;])' % IDS, ''),
    (r'(?<=\()(?:see |gap |route )?%s[;,] ' % IDS, ''),
    (r'\b(?:S[CG]|NC)75-ROAD-[A-Z-]+[A-Z]', 'the traced road'), (r'\bTRE76-ROAD-[A-Z-]+[A-Z]', 'the traced road'),
    (r'[,;] (?:NC|SC)75-RIV-[A-Z-]+[A-Z]', ''),
    (r'\bthe end of route %s\b' % ID2, 'the end of the route'), (r'\bfrom CP\d+\b', 'from its last point'),
    (r'\bthe same point as %s\b' % ID2, 'the same point as elsewhere on this page'), (r'^Same point as %s\b' % ID2, 'Same point as elsewhere on this page'),
    (r'^Audit of %s: (?:(?:both(?: confidences)? |overall |and overall )?`medium` to `low`|was `stated`|moved back[^:]*)[:;] ' % DATE, ''),
    (r'^Audit of %s: (?=wayside)' % DATE, ''),
    (r'^%s(?: \(\d\))?(?:[;.:]\s+| (?=Names index|Proposed))' % OURID, ''),
    (r'^(?:New in [A-Z]-\d+|[A-Z]\d(?:/[A-Z]\d)?(?: \(Session [^)]*\))?|[CNRPQ]-\d+(?: \([^()]*\))?): ', ''),
    (r'^Morgan\'s answer \w+: ', ''),
    (r'^At Morgan\'s request of %s the' % DATE, 'The'),
    (r'^(?:Re-traced|Second pass,) %s: ' % DATE, ''),
    (r'^Second pass, %s: ' % DATE, ''),
    (r'^Since %s,? also ' % DATE, 'Also '),
    (r'^Since %s,? ' % DATE, ''),
    (r'^Date moved .*?: ', ''),
    (r' Revised \d+ \w+ 2026(?: \([^()]*\))?:', '.'),
    (r'^Morgan chose (\w+) as the start', r'\1 is taken as the start (inferred)'),
    (r'^Morgan\'s choice: ', 'Inferred: '),
    (r'^50,000\+ \((?:Morgan\'s choice, )?%s: ' % DATE, '50,000+ (inferred: '),
    (r'^50,000\+ at the lake \((?:Morgan, )?%s; ' % DATE, '50,000+ at the lake (inferred; '),
    (r'are drafts placed on %s; Morgan has not read their texts' % DATE, 'are drafts, not yet reviewed'),
]]


def clean_sentence(x):
    old = x
    m = LEAD.match(x)
    if m:
        x = x[m.end():]
        if re.fullmatch(r'(?:low|high|medium)\.?', x.strip()): return ''
    for rx, rep in SENT: x = rx.sub(rep, x)
    x = unindex(x)
    up = x.strip()[:1].upper() + x.strip()[1:]
    if DROP.match(x.strip()) or (x != old and DROP.match(up)): return ''
    return tidy(x, old) if x != old else old


def unindex(s):
    """"Names index PN-X (where it is ...)" without our code and the brackets round it."""
    m = re.match(r'(?:%s )?(?:Proposed )?[Nn]ames index PN-[A-Z0-9-]+ \(' % OURID, s)
    if m:
        depth = 1
        for i in range(m.end(), len(s)):
            depth += {'(': 1, ')': -1}.get(s[i], 0)
            if not depth:
                body = s[m.end():i] + s[i + 1:]
                if body.rstrip().endswith(':'): body = body.rstrip()[:-1] + '.'
                body = re.sub(r'^([^():;]{3,60}):', r'\1:', body)
                return body[:1].upper() + body[1:]
    s = re.sub(r'^Point: [Nn]ames index PN-[A-Z0-9-]+ \((.*)\)$', r'Point: \1', s)
    s = re.sub(r'^Point: [Nn]ames index PN-[A-Z0-9-]+$', "Point: from WarMapper's list of names.", s)
    return re.sub(r'^(?:Proposed )?[Nn]ames index PN-[A-Z0-9-]+\.?$', "From WarMapper's list of names.", s)


def clean(s):
    if not isinstance(s, str) or not (re.search(r'\s', s) or re.fullmatch(OURID + r'\.', s)): return s   # a lone word (an id the player reads) is left
    new = unindex(s)
    for rx, rep in SUBS[:3]: new = rx.sub(rep, new)
    for rx, rep in SUBS[3:]: new = rx.sub(rep, new)
    new = '\n'.join(brackets(line, note_part) for line in new.split('\n'))
    for rx, rep in SUBS[3:]: new = rx.sub(rep, new)
    pairs = []
    for x, sp in sentences(new):
        y = clean_sentence(x.strip())
        y = NOTES.get(_key(y), y)
        if y and y == x.strip(): y = x   # untouched: keep its own spacing
        pairs.append((y, sp))
    out = join(pairs)
    if out == s.strip(): return s
    out = tidy(out, s)
    if out and s.rstrip().endswith('.') and not re.search(r'[.!?]["\')\]]*$', out): out += '.'
    return out


def review(s):
    """The Review line: "Accepted" where the record says it was approved or decided, "Needs review" for everything else."""
    if not isinstance(s, str) or not s.strip() or s in ('Needs review', 'Accepted'): return s
    if re.search(r'\b(?:to review|To review|TRIAL|to reconfirm)\b', s): return 'Needs review'
    if re.search(r'(?:[Aa]pproved|[Dd]ecided|[Cc]onfirmed)(?: as proposed)? by Morgan|and approved by Morgan|; approved by Morgan', s): return 'Accepted'
    if re.match(r'(?:Proposed|Audited|Settled|Placed|Added|Moved|Read|Written|Copied|Cross-checked|Loaded|Drafted|Checked)\b', s) or re.search(r'\b(?:Claude|Opus|Fable|Sonnet|Session)\b', s): return 'Needs review'
    return clean(s)


# ------------------------------------------------------------------------------------------------------------------- the battle file
# the parts of a battle file no reader is shown, or that are not our words (a source's wording): left as they are
SKIP_KEYS = {'skip_names', 'centre_ref', 'at_ref',   # settings the player matches on: never reworded
             'record', 'script', 'sources', 'hypothesis', 'approved', 'file', 'images', 'id', 'unit', 'kind', 'format', 'format_version'}


# our own remarks that the general rules do not reach
MORE = [(re.compile(a), b) for a, b in [
    (r', so by the rule of \d{1,2} (?:Nov|Dec) the sheet follows (\w+)', r', so \1 is followed'),
    (r'\bME\d: (?=a point)', ''), (r'\bLine \d+, number \d+\.\s*', ''), (r'\s*End cut to \d{1,2} (?:Nov|Dec|Jan) for this page\.', ''),
]]
# a quoted passage is the source's wording: only our record codes come out of it
CODES = [(re.compile(a), b) for a, b in [(r'\s*\((?:as )?(?:GP\d+|LZ\d+|PWH-\d+)\)', ''), (r':\s*PWH-\d+(?=\.)', '')]]


def swap(rules, text):
    for rx, sub in rules: text = rx.sub(sub, text)
    return text


def walk(node, key=None, skip=SKIP_KEYS):
    if isinstance(node, dict):
        return {k: (v if k in skip else walk(v, k, skip)) for k, v in node.items()}
    if isinstance(node, list):
        return [walk(v, key, skip) for v in node]
    if isinstance(node, str):
        if key in ('review', 'review_status'): return review(node)
        if key in ('basis', 'notes') and re.fullmatch(OURID + r'\.?', node): return ''
        if key == 'quote': return swap(CODES, node)
        return swap(MORE, clean(node))
    return node


# A source's record: the citation stays as written; only what is about our copy and our work goes (D-615)
OURS_IN_SOURCE = r"shadow librar|the (?:public )?repository|the Project\b|Morgan supplied|supplied by Morgan|Morgan's own"
SOURCE_SUBS = [(re.compile(a), b) for a, b in [
    (r"; Morgan's copy: (.*)$", r'; the copy read is \1'), (r"; Morgan's PDF is ", '; the copy read is '), (r"; Morgan's PDF\b", ''),
    (r'\bscan supplied by Morgan\b', 'scan'), (r',? supplied by Morgan(?=,)', ''), (r'^claude/\S+ in the WarMapper Project.*$', ''),
    (r'\s*Cite by page; do not host(?: or quote at length)?\.', ''),
    (r':? cite(?:,)? facts(?: only|; do not copy)\.?', '.'), (r';? cite them, do not host them', ''),
    (r'\s*Cite the \d{4} pages; [^.]*front matter is not used\.?', ''), (r', but no licence was read', ''),
    (r'; the licence was not confirmed by the fetch\b', '; the licence was not confirmed'),
    (r'\s*\((?:PWG|P|D)-\d+\)', ''), (r'\s*\(data/osm/\)', ''),
    (r'\s*The \d{4} Overmountain Press reprint is a separate edition and is not the copy used\.', ''),
    (r'\s*\d{1,2} Nov 2026: the title page reads .*$', ''),
    (r'; used for one place on [^;]*?, rated low\b', ''), (r' \(not used\)', ''),
    (r'\bnamed in each row\b', 'named with each position'), (r'\bgiven in the row\b', 'given with it'), (r'\(marker numbers in the row\)', '(with their marker numbers)'),
    (r'\b([Ii]n copyright)[:.]?\s*(?:[Cc]ite|[Cc]ited)\b.*$', r'\1.'),
    (r'\bdownloaded by Morgan\b', 'downloaded'), (r'\bfrom scans supplied by Morgan\b', 'from scans'), (r"\bfrom Morgan's (transcription)\b", r'from a \1'),
    (r"\bfrom Morgan's page images\b", 'from page images'), (r"\s*\(Morgan's source list\)", ''), (r'^Morgan \(compiled from (.*)\)$', r'Compiled from \1'),
    (r" Morgan's copy carries no copyright notice\.", ''), (r'\s*\((?:Fix \d+|GRH\d+)\)', ''),
    (r'\bItems used are named in pipeline/\S+ and in each position row\b', 'Items used are named with each position'),
]]


def source(text):
    for rx, sub in SOURCE_SUBS: text = rx.sub(sub, text)
    keep = [(x, sp) for x, sp in sentences(text) if not re.search(OURS_IN_SOURCE, x)]
    out = join(keep)
    return out if out != text.strip() else text


def clean_battle(doc):
    out = walk(doc)
    # the source list is the reader's bibliography: never a title or a citation reworded, only our own notes in them taken out
    for sid, src in (out.get('sources') or {}).items():
        for k in ('title', 'author', 'citation', 'rights', 'notes', 'note'):
            if isinstance(src.get(k), str): src[k] = source(src[k])
        if str(src.get('url', '')).startswith('https://claude.ai'): del src['url']   # our own address is no source's
    return out


# ------------------------------------------------------------------------------------------------------------------- boxes and labels (D-382)
ANCIENT = r'(?:Polybius|Livy|Appian|Zonaras|Diodorus|Nepos|Plutarch|Frontinus|Florus|Eutropius|Orosius|Silius(?: Italicus)?|Cassius Dio|Dio|Polyaenus|Justin|Coelius|Fabius Pictor|Valerius Maximus|Pliny|Philinus|Periochae)'
MODERN = (r"(?:Goldsworthy|Lazenby|Walbank|O'Connell|Hoyos|Rankov|Meltzer|Scullard|Lancel|Le Bohec|Hurst|Kromayer|Veith|Gsell|Lenschau|Daly|Tipps|Steinby|Lendering|De Sanctis|"
          r'Babits|Bearss|Buchanan|Pancake|Golway|Carbone|Piecuch|Boatner|Borick|Ramsay|McCrady|Landers|Wilson 2005|Ward|Pfanz|Coddington|Stryker|Fischer|Skinner|Paton|Shuckburgh|Loeb|Penguin)')
PLACE_NOT_WRITER = r"McPherson|Wilson Street|Pliny's|Howard|Graham"   # words that look like a name above and are not a writer there
WRITER = re.compile(r'\b(?:%s|%s)\b' % (ANCIENT, MODERN))
REF = re.compile(r'\b(?:pp?\. ?\d|S\d{2,3}\b|\d{1,2}\.\d{1,3}\.\d|Book \d|Map \d|Plate [IVX]+)|\b%s\b|\b(?:%s) (?:\d+[.-]?\d*)' % (r'(?:PWH|PWG|CGH|GRH)-?\d+', ANCIENT))


def box_part(inner):
    """A bracket in a box: a reference goes, whole; other words stay."""
    if inner.strip() == '†': return inner
    if not (WRITER.search(inner) or REF.search(inner)) and not re.fullmatch(r'\s*\d{1,3}(?:\.\d{1,3})+(?:[-–]\d{1,3})*\s*', inner): return inner
    kept = [p.strip() for p in parts(inner, r';\s*') if not (WRITER.search(p) or REF.search(p) or re.fullmatch(r'\s*\d{1,3}(?:\.\d{1,3})+(?:[-–]\d{1,3})*\s*', p))]
    return '; '.join(kept)


def box(s):
    if not isinstance(s, str): return s
    new = '\n'.join(brackets(line, box_part) for line in s.split('\n'))
    pairs = []
    for x, sp in sentences(new):
        y = BOX.get(_key(x))
        pairs.append((x if y is None else y, sp))
    out = join(pairs)
    if out == s.strip(): return s
    return tidy(out, s)


def box_pairs(strings):
    """What the player must change in the text it writes on the map: [[bracket, words], ...] then [[sentence, words], ...]."""
    br, se = {}, {}
    for s in strings:
        def part(inner):
            kept = box_part(inner)
            if kept != inner:
                br[' (%s)' % inner] = ' (%s)' % kept if kept else ''
                br['(%s)' % inner] = '(%s)' % kept if kept else ''
            return kept
        t = '\n'.join(brackets(line, part) for line in s.split('\n'))
        for x, _ in sentences(t):
            k = _key(x)
            if k in BOX and BOX[k].rstrip('. ') != k: se[k] = BOX[k].rstrip('. ')
    order = lambda d: sorted(([a, b] for a, b in d.items()), key=lambda p: (-len(p[0]), p[0]))
    return [order(br), order(se)]


# ------------------------------------------------------------------------------------------- the check (part of export_battles.py --check)
# What is a working note, said once more and apart from the rules above, so that a rule that misses cannot pass its own test. General Daniel
# Morgan is in the story: only the words that mean the project's owner are caught.
NOTE = re.compile(
    r"(?:[Aa]pproved|[Dd]ecided|[Cc]hosen|[Aa]dopted|[Cc]onfirmed|[Rr]aised|[Rr]ead|[Aa]sked) (?:as proposed )?by Morgan"
    r"|\bMorgan(?:'s)? (?:reading|answer \w|request of|list (?:reads|gives)|map review|decision \d|word\b(?!s))"
    r"|\b(?:at|At|as|via) Morgan's (?:word|request|list|choice)|\bMorgan (?:chose|adopted|approved|to (?:reconfirm|confirm))"
    r"|(?<!to )\bMorgan, \d{1,2} (?:Nov|Dec)\b|\b(?:Claude|Opus|Fable)\b|\bSessions? \d|\b[Ww]orkbook\b|\bHypotheses\b|\bAudit of \d|\b[Nn]ames[ -]index\b"
    r"|\b(?:SR|PWH|PWP|PWE|PWC|PWG|CGH|CGP|CBP|SCP|SCC|SCE|SCH|GRH|TLH|TAH)-?\d+\b|\bPN-[A-Z]|\bD-\d{2,3}\b|\bsc-orientation\b|\bpipeline/|\brow CN?\d"
    r"|\bGP\d{2,3}\b|\bLZ\d{3}\b|\(ME\d|\(P-\d\)|\brule of \d|\bEnd cut to\b|\bLine \d+, number\b|\b(?:in|given in) (?:each|the) row\b|\bdata/osm"
    r"|\bdo not (?:host|copy)\b|\bthe fetch\b|\bclaude/|\bWarMapper Project\b|\.xlsx\b")


def _strings(node, path='', skip=SKIP_KEYS):
    if isinstance(node, dict):
        for k, v in node.items():
            if k not in skip: yield from _strings(v, path + '.' + k, skip)
    elif isinstance(node, list):
        for v in node: yield from _strings(v, path + '[]', skip)
    elif isinstance(node, str) and ' ' in node.strip():
        yield path, node


# the parts of a battle or chapter file the player writes over the map, in a box or as a label
ON_MAP = re.compile(r'(?:steps\[\]\.(?:callout|activity)|events\[\]\.(?:text|name|label)|clashes\[\]\.result|end\.text|origin\.text|intents\[\]\.(?:callout|basis|label)'
                    r'|summaries\[\]\.(?:text|bridge|title)|empty_text|lines\[\]\.text|plans\[\]\.(?:text|basis)|scorecard\[\]\.why|views\[\]\.(?:text|title)|labels\[\]\.text'
                    r'|readings\[\]\.label|opening\.text|boxes\[\]\.(?:text|title)|verdict_why|marks\[\]\.label|stops\[\]\.text|routes\[\]\.label|skip\[\]\.note'
                    r'|phases\[\]\.text|forces\[\]\.(?:label|name)|gates\[\]\.(?:text|bridge))$')
NOT_A_WRITER = re.compile(r"Ramsay's Mill|McPherson|Wilson Street|Howard")


def on_map(text, pairs):
    """`text` as the player writes it on the map, given the page's WM_BOX."""
    for group in pairs:
        if group:
            m = dict(group)
            text = re.sub('|'.join(re.escape(a) for a, _ in group), lambda x: m[x.group(0)], text)
    return text


def page_pairs(root, page):
    """The WM_BOX of a built page: what its player changes in the text it writes on the map ([] where there is nothing to change)."""
    with open(os.path.join(root, 'playbacks', page, 'index.html'), encoding='utf-8') as f: m = re.search(r'<script>window\.WM_BOX=(.*?);</script>\n', f.read())
    return json.loads(m.group(1).replace('<\\/', '</')) if m else []


def problems(root):
    """[what a reader would see and should not], over every page as built."""
    bad = []
    rd = lambda *p: open(os.path.join(root, *p), encoding='utf-8').read()
    ours = re.compile(OURS_IN_SOURCE + r"|Morgan's (?:copy|PDF|page images|transcription|source list)|by Morgan\b|\bpipeline/")

    def sources(name, d):
        for sid, src in (d.get('sources') or {}).items():
            for k, v in src.items():
                if isinstance(v, str) and ours.search(v): bad.append('%s source %s %s: a working note: %s' % (name, sid, k, v[:160]))
    chapters = [json.loads(rd('chapters', f)) for f in sorted(os.listdir(os.path.join(root, 'chapters'))) if f.endswith('.json')]
    for c in chapters:
        sources('chapter ' + c['id'], c)
        for p, s in _strings(c):
            x = NOTE.search(s)
            if x: bad.append('chapter %s %s: a working note (%s): %s' % (c['id'], p, x.group(0), s[:160]))
    for page in sorted(os.listdir(os.path.join(root, 'playbacks'))):
        if not os.path.exists(os.path.join(root, 'playbacks', page, 'battle.json')): continue
        doc = json.loads(rd('playbacks', page, 'battle.json'))
        sources(page, doc)
        for p, s in _strings(doc):
            x = NOTE.search(s)
            if x: bad.append('%s %s: a working note (%s): %s' % (page, p, x.group(0), s[:160]))
        if not os.path.exists(os.path.join(root, 'playbacks', page, 'index.html')): continue
        pairs = page_pairs(root, page)
        docs = [doc] + [x for c in chapters for x in c.get('playbacks', []) if x.get('page') == doc.get('id')]
        for d in docs:
            for p, s in _strings(d):
                if not ON_MAP.search(p): continue
                t = NOT_A_WRITER.sub('', on_map(s, pairs))
                if WRITER.search(t) or REF.search(t): bad.append('%s %s: a historian or a reference on the map: %s' % (page, p, on_map(s, pairs)[:160]))
    for d, _, files in os.walk(root):
        if os.path.relpath(d, root).split(os.sep)[0] not in ('wars-and-campaigns', 'for-students', 'courses'): continue
        for f in files:
            if f.endswith(('.html', '.csv')):
                text = re.sub(r'<(script|style)\b.*?</\1>|<!--.*?-->', ' ', rd(d, f), flags=re.S)
                for x in NOTE.finditer(text): bad.append('%s: a working note: %s' % (os.path.relpath(os.path.join(d, f), root), text[max(0, x.start() - 60):x.end() + 60].replace('\n', ' ')))
    code = re.sub(r'/\*.*?\*/|(?<![:\\\'"])//[^\n]*', ' ', rd('app', 'player.js'), flags=re.S)   # the player's own fixed words
    for x in NOTE.finditer(code): bad.append('app/player.js: a working note: %s' % code[max(0, x.start() - 60):x.end() + 40].replace('\n', ' '))
    return bad
