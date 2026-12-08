#!/usr/bin/env python3
"""The guide's content tool. Reads content/ (sources.json, chapters.json, ui.json, topics/*.json).

  tools/content.py check [--research FILE ...]   check the content; exit 1 and name each fault
  tools/content.py js OUT                        write the app's data file (a QML JavaScript library)
  tools/content.py table write FILE              write the statements table: columns 1-4 from the content,
                                                 columns 5-6 kept from FILE by statement id
  tools/content.py table check FILE              fail when FILE's columns 1-4 differ from the content, a row is
                                                 missing or extra, a column 5 or 6 is empty, or a
                                                 column 5 is not R1:n, R2:n or V1: to V9:<finding id>

A plant's page is a topic with "plant": {"eat": true|false}. Its lines have the kinds names, fact (with a label:
where, when, marks, eat, dose, signs, do), lookalike, mark, bad, and the usual dont and note, in a fixed order;
{"drawing": NAME} shows content/plants/NAME.png, whose credit row is in content/plants.json and CREDITS.md. Only
the six plants of EDIBLE are marked to eat; a plant to eat needs a look-alike with its mark and how bad, a
poisonous plant a title that says so and its "what to do" line. A chapter may carry group headings ("heads").

The phone number check needs the research files the content was written from; they are not part of this
folder. Without --research the check looks for ../docs/research-survival-guide*.md next to this folder and,
when there are none, says the phone check did not run (exit 0 only with --no-research).
"""
import json, re, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
KINDS = {'step', 'dont', 'note', 'other', 'number', 'knot', 'names', 'fact', 'lookalike', 'mark', 'bad'}
PLANT_KINDS = {'names', 'fact', 'lookalike', 'mark', 'bad'}   # only on a plant's page
# The plants the guide names as food: the six of the second research round (1.2 "ready for the guide"), with the
# Latin name their names line must give. Any other plant named as food is a fault. A change of this list is a
# content decision, made with the research rows.
EDIBLE = {'nettle': 'Urtica dioica', 'dead-nettle': 'Lamium album', 'bilberry': 'Vaccinium myrtillus',
          'strawberry': 'Fragaria vesca', 'elder': 'Sambucus nigra', 'chestnut': 'Castanea sativa'}
POISON_TITLE = {'de': 'Giftig: ', 'en': 'Poisonous: '}   # the title of a poisonous plant's page starts so
# No mushroom is named in a chapter with plant pages: not as food, not as a look-alike.
MUSHROOM = re.compile(r'pilz|mushroom|fung(?:us|i)\b|toadstool', re.I)
# A plant page reads in this order: the names, the picture, where, when, the marks, what to eat and how, each
# look-alike (its name, its own picture if it has one right below the name, its marks, how bad a mix-up is), the
# dose, the signs, what to do, then the warnings. A fact line carries one of these labels.
FACTS = ('where', 'when', 'marks', 'eat', 'dose', 'signs', 'do')
RANK = {'names': 0, 'where': 2, 'when': 3, 'marks': 4, 'eat': 5, 'lookalike': 6, 'mark': 6, 'bad': 6, 'dose': 7,
        'signs': 8, 'do': 9, 'step': 10, 'dont': 10, 'note': 10}
ORDER = 'names, picture, where, when, marks, what to eat, look-alikes, dose, signs, what to do, warnings'
# The plant pictures (content/plants/<file>.png): at most this many bytes, and at most this size in pixels (the
# page shows them dot for dot; a wider column never stretches them).
PICTURE_BYTES = 400_000
PICTURE_SIZE = (760, 800)
COMMONS = 'https://commons.wikimedia.org/wiki/File:'
SENTENCE_MAX = 150          # characters in one sentence of a statement
DATE = re.compile(r'^\d{4}-\d{2}-\d{2}$')
# A sentence ends at . ! ? or : followed by a space and a capital letter or a digit.
SENTENCE_END = re.compile(r'(?<=[.!?])\s+(?=[A-ZÄÖÜ0-9])')
NUMBER = re.compile(r'\d+')
# Phone-like numbers in a text: a number from 0 with five or more digits (spaces, - and / may split it), and the
# short service numbers 11x, 116xxx and 14x. Every `tel` field counts as well.
PHONE_LONG = re.compile(r'(?<![\d.,])0\d(?:[ /-]?\d){4,}(?![\d.,])')
PHONE_SHORT = re.compile(r'(?<![\d.,])(?:116 ?\d{3}|11\d|14\d)(?![\d.,])')
RESEARCH_RUN = re.compile(r'\d(?:\d|[ /-]{1,3}(?=\d))*')
OTHER_DE = ('Deutsches Rotes Kreuz:', 'NHS (Großbritannien):')
OTHER_EN = ('German Red Cross:', 'NHS (UK):')
EMERGENCY = re.compile(r'(?<!\d)112(?!\d)')
CALL_WITHIN = 3             # a topic or heading marked "call": a step with 112 among its first three steps
# Column 5 of the statements table: a research row (R1/R2 and its line), a finding of the content review (V1), or
# a finding of the second content review (V2: N1 to N5, or "low" for its low points), a finding of the third
# content review (V3: P1 to P6), a finding of the fourth content review (V4: Q1 to Q3),
# a finding of the fifth content review (V5: T1 to T6), a finding of the sixth content review (V6: U1 to U6),
# a finding of the seventh content review (V7: W1 to W4), a finding of the eighth content review (V8: X1, X2),
# or a finding of the ninth content review (V9: Y1 to Y18).
# Each review has its own letter: a tag with the
# letter of another review is a fault. A later review gets one more alternative here and in the test.
TABLE_REF = re.compile(r'^(R[12]:\d+|V1:[HMLR]\d+|V2:(N\d+|low)|V3:P\d+|V4:Q\d+|V5:T\d+|V6:U\d+|V7:W\d+|V8:X\d+|V9:Y\d+)$')


def load(root=HERE):
    c = root / 'content'
    sources = json.loads((c / 'sources.json').read_text())
    chapters = json.loads((c / 'chapters.json').read_text())
    ui = json.loads((c / 'ui.json').read_text())
    topics = {}
    for p in sorted((c / 'topics').glob('*.json')):
        topics[p.stem] = json.loads(p.read_text())
    return sources, chapters, ui, topics


def png_size(path):
    """(width, height) from a PNG file's header, or None when it is not a PNG."""
    head = Path(path).read_bytes()[:24]
    if head[:8] != b'\x89PNG\r\n\x1a\n' or head[12:16] != b'IHDR':
        return None
    return int.from_bytes(head[16:20], 'big'), int.from_bytes(head[20:24], 'big')


def load_drawings(root=HERE):
    p = root / 'content' / 'plants.json'
    return json.loads(p.read_text()).get('drawings', []) if p.exists() else []


def plant_faults(tid, t):
    """Faults of a plant's page (a topic with "plant"): the six, the order of its lines, its look-alikes, the
    title and the "what to do" line of a poisonous plant."""
    p = t.get('plant')
    if not isinstance(p, dict) or not isinstance(p.get('eat'), bool):
        return [f'topic {tid}: "plant" needs "eat": true or false']
    faults, eat, items = [], p['eat'], t.get('items', [])
    lines = [i for i in items if 'drawing' not in i]
    if eat and tid not in EDIBLE:
        faults.append(f'topic {tid}: named as food, but it is not one of the six plants to eat ({", ".join(EDIBLE)})')
    if not eat and any(i.get('kind') == 'fact' and i.get('label') == 'eat' for i in lines):
        faults.append(f'topic {tid}: a line "what to eat" on a plant that is not marked to eat')
    if not lines or lines[0].get('kind') != 'names':
        faults.append(f'topic {tid}: the first line is not the names line')
    elif eat and tid in EDIBLE:
        for lang in ('de', 'en'):
            if EDIBLE[tid] not in lines[0].get(lang, ''):
                faults.append(f'topic {tid}: the {lang.upper()} names line does not give "{EDIBLE[tid]}"')
    last, prev = -1, None
    for n, i in enumerate(items):
        if 'drawing' in i:
            # a look-alike's drawing stands right below the look-alike's name, so no page shows it without the
            # words that say it is the look-alike (the pager keeps the two together)
            if n != 1 and not (prev and prev.get('kind') == 'lookalike'):
                faults.append(f'topic {tid}: drawing {i["drawing"]} must follow the names line, or the line of its '
                              f'look-alike')
            prev = i
            continue
        k = i.get('kind')
        key = i.get('label') if k == 'fact' else k
        r = RANK.get(key)
        if r is None:
            faults.append(f'statement {i.get("id")} ({tid}): kind "{key}" has no place on a plant page')
        elif r < last:
            faults.append(f'statement {i.get("id")} ({tid}): out of order (the order: {ORDER})')
        else:
            last = r
        prev = i
    groups = 0
    for n, i in enumerate(lines):
        k = i.get('kind')
        # a mark follows its look-alike or another mark; "how bad" follows a mark or another "how bad"
        if k in ('mark', 'bad') and (n == 0 or lines[n - 1].get('kind') not in
                                     (('lookalike', 'mark') if k == 'mark' else ('mark', 'bad'))):
            faults.append(f'statement {i.get("id")} ({tid}): a {"mark" if k == "mark" else "how bad"} line '
                          f'without its look-alike line above it')
        if k != 'lookalike':
            continue
        groups += 1
        j, marks, bads = n + 1, 0, 0
        while j < len(lines) and lines[j].get('kind') == 'mark':
            marks, j = marks + 1, j + 1
        while j < len(lines) and lines[j].get('kind') == 'bad':
            bads, j = bads + 1, j + 1
        if not marks:
            faults.append(f'statement {i.get("id")} ({tid}): a look-alike without a mark line right below it')
        if not bads:
            faults.append(f'statement {i.get("id")} ({tid}): a look-alike without a "how bad" line after its marks')
    if eat and not groups:
        faults.append(f'topic {tid}: a plant to eat without a look-alike line')
    title = t.get('title', {})
    if eat:
        if any(title.get(lang, '').startswith(POISON_TITLE[lang]) for lang in POISON_TITLE):
            faults.append(f'topic {tid}: a plant to eat with a "poisonous" title')
    else:
        for lang, word in POISON_TITLE.items():
            if not title.get(lang, '').startswith(word):
                faults.append(f'topic {tid}: a poisonous plant whose {lang.upper()} title does not start "{word}"')
        if not any(i.get('kind') == 'fact' and i.get('label') == 'do' for i in lines):
            faults.append(f'topic {tid}: a poisonous plant without its "what to do" line')
    return faults


def plant_chapter_faults(ch, topics):
    """A chapter with plant pages reads: the rules page (a topic without "plant") first, then the plants to eat,
    then the poisonous ones."""
    tids = [tid for tid in ch.get('topics', []) if tid in topics]
    group = [0 if 'plant' not in topics[tid] else (1 if topics[tid]['plant'].get('eat') is True else 2) for tid in tids]
    if not any(group):
        return []
    faults = []
    if group[0] != 0:
        faults.append(f'chapter {ch.get("id")}: the rules page (a topic without "plant") must come first')
    for n in range(1, len(group)):
        if group[n] < group[n - 1]:
            faults.append(f'chapter {ch.get("id")}: topic {tids[n]} out of order (the rules, then the plants to eat, '
                          f'then the poisonous plants)')
    return faults


def drawing_faults(root, topics):
    """Every plant picture has a credit row (content/plants.json, shown on the sources page, and a row in
    CREDITS.md), every credit row has its picture, every picture is shown and within the limits."""
    c = root / 'content'
    faults, entries = [], {}
    try:
        drawings = load_drawings(root)
    except ValueError as e:
        return [f'content/plants.json cannot be read: {e}']
    credits = (c / 'CREDITS.md').read_text() if (c / 'CREDITS.md').exists() else ''
    for d in drawings:
        name = d.get('file', '')
        if not name:
            faults.append('content/plants.json: a drawing without "file"')
            continue
        if name in entries:
            faults.append(f'drawing {name}: listed twice in content/plants.json')
        entries[name] = d
        for field in ('short', 'author', 'work', 'year', 'licence', 'page'):
            if not str(d.get(field, '')).strip():
                faults.append(f'drawing {name}: no {field}')
        for lang in ('de', 'en'):
            if not d.get('plant', {}).get(lang, '').strip():
                faults.append(f'drawing {name}: no {lang} plant name')
        if d.get('licence') and d['licence'] != 'public domain':
            faults.append(f'drawing {name}: licence "{d["licence"]}", not "public domain"')
        if d.get('page') and not str(d['page']).startswith(COMMONS):
            faults.append(f'drawing {name}: the page is not a Wikimedia Commons file page')
        png = c / 'plants' / f'{name}.png'
        if not png.is_file():
            faults.append(f'drawing {name}: a credit row without a picture (content/plants/{name}.png is missing)')
        else:
            size = png_size(png)
            if size is None:
                faults.append(f'content/plants/{name}.png is not a PNG')
            elif size[0] > PICTURE_SIZE[0] or size[1] > PICTURE_SIZE[1]:
                faults.append(f'content/plants/{name}.png: {size[0]}x{size[1]} pixels, larger than the limit '
                              f'{PICTURE_SIZE[0]}x{PICTURE_SIZE[1]}')
            if png.stat().st_size > PICTURE_BYTES:
                faults.append(f'content/plants/{name}.png: {png.stat().st_size} bytes, larger than the limit '
                              f'{PICTURE_BYTES}')
        if d.get('page') and f'| plants/{name}.png |' not in credits:
            faults.append(f'drawing {name}: no row "| plants/{name}.png |" in CREDITS.md')
        elif d.get('page') and d['page'] not in credits:
            faults.append(f'drawing {name}: CREDITS.md does not give its file page {d["page"]}')
    for f in sorted((c / 'plants').glob('*')) if (c / 'plants').is_dir() else []:
        if f.suffix != '.png' or f.stem not in entries:
            faults.append(f'content/plants/{f.name}: a picture without a credit row in content/plants.json')
    for m in re.finditer(r'^\| plants/([^ |]+)\.png \|', credits, re.M):
        if not (c / 'plants' / f'{m.group(1)}.png').is_file():
            faults.append(f'CREDITS.md: a credit row for plants/{m.group(1)}.png, which is not there')
        if m.group(1) not in entries:
            faults.append(f'CREDITS.md: a credit row for plants/{m.group(1)}.png, which content/plants.json '
                          f'does not list')
    shown = set()
    for tid, t in topics.items():
        for i in t.get('items', []):
            if 'drawing' not in i:
                continue
            shown.add(i['drawing'])
            if set(i) != {'drawing'}:
                faults.append(f'topic {tid}: a drawing line holds more than "drawing"')
            if 'plant' not in t:
                faults.append(f'topic {tid}: a plant drawing on a page that is not a plant\'s')
            if i['drawing'] not in entries:
                faults.append(f'topic {tid}: drawing {i["drawing"]} has no credit row in content/plants.json')
    for name in entries:
        if name not in shown:
            faults.append(f'drawing {name}: no page shows it')
    return faults


def statements(chapters, topics):
    """All statements in reading order: chapter by chapter, topic by topic."""
    out = []
    for ch in chapters['chapters']:
        for tid in ch['topics']:
            if tid in topics:
                out += [(tid, i) for i in topics[tid]['items'] if 'id' in i]
    return out


def sentences(text):
    return [s for s in SENTENCE_END.split(text.strip()) if s]


def phones(item):
    found = []
    if item.get('tel'):
        found.append(item['tel'])
    for lang in ('de', 'en'):
        t = item.get(lang, '')
        found += PHONE_LONG.findall(t) + PHONE_SHORT.findall(t)
    return [re.sub(r'\D', '', f) for f in found]


def research_digits(files):
    runs = set()
    for f in files:
        for m in RESEARCH_RUN.finditer(Path(f).read_text()):
            runs.add(re.sub(r'\D', '', m.group()))
    return runs


def has_call(steps):
    """True when one of the steps names 112 in German and in English."""
    return any(EMERGENCY.search(i.get('de', '')) and EMERGENCY.search(i.get('en', '')) for i in steps)


def below(items, n):
    """The steps under the heading at items[n], up to the next heading."""
    out = []
    for i in items[n + 1:]:
        if 'head' in i:
            break
        if i.get('kind') == 'step':
            out.append(i)
    return out


def heading_call(tid, items, n):
    """Faults of the call mark of the heading at items[n]: a heading that starts a second emergency in a topic
    carries "call": true, and then a step with 112 stands among the first CALL_WITHIN steps below it."""
    i = items[n]
    if 'call' not in i:
        return []
    name = i['head'].get('de', '')
    if not isinstance(i['call'], bool):
        return [f'topic {tid}: heading "{name}": "call" is not true or false']
    if i['call'] and not has_call(below(items, n)[:CALL_WITHIN]):
        return [f'topic {tid}: heading "{name}" marked "call", but no step with 112 among the first {CALL_WITHIN} '
                f'steps below it']
    return []


def check(root=HERE, research=None):
    """Returns the list of faults (empty when the content is clean)."""
    faults = []
    try:
        sources, chapters, ui, topics = load(root)
    except (OSError, ValueError) as e:
        return [f'content cannot be read: {e}']
    src = {}
    for s in sources.get('sources', []):
        sid = s.get('id', '')
        if not sid:
            faults.append('a source has no id')
            continue
        if sid in src:
            faults.append(f'source {sid}: listed twice')
        src[sid] = s
        for field in ('short', 'title', 'publisher', 'link', 'section', 'kind', 'licence', 'date'):
            if not str(s.get(field, '')).strip():
                faults.append(f'source {sid}: no {field}')
        if s.get('link') and not str(s['link']).startswith('https://'):
            faults.append(f'source {sid}: the link is not an https address')
        if s.get('kind') and s['kind'] not in ('copy', 'check'):
            faults.append(f'source {sid}: kind is "{s["kind"]}", not copy or check')
        if s.get('date') and not DATE.match(s['date']):
            faults.append(f'source {sid}: date "{s["date"]}" is not YYYY-MM-DD')
    listed = {}
    for ch in chapters.get('chapters', []):
        for f in ('de', 'en'):
            if not ch.get('title', {}).get(f, '').strip():
                faults.append(f'chapter {ch.get("id")}: no {f} title')
        for tid in ch.get('topics', []):
            if tid in listed:
                faults.append(f'topic {tid}: listed in two chapters')
            listed[tid] = ch['id']
            if tid not in topics:
                faults.append(f'chapter {ch["id"]} lists topic {tid}, which has no file')
        for h in ch.get('heads', []):
            if h.get('before') not in ch.get('topics', []):
                faults.append(f'chapter {ch.get("id")}: a group heading before "{h.get("before")}", which the '
                              f'chapter does not list')
            for f in ('de', 'en'):
                if not str(h.get(f, '')).strip():
                    faults.append(f'chapter {ch.get("id")}: a group heading without {f} text')
        faults += plant_chapter_faults(ch, topics)
    for tid in topics:
        if tid not in listed:
            faults.append(f'topics/{tid}.json: no chapter lists this topic')
    for key, v in ui.items():
        for f in ('de', 'en'):
            if not str(v.get(f, '')).strip():
                faults.append(f'ui {key}: no {f} text')
        if sorted(NUMBER.findall(v.get('de', ''))) != sorted(NUMBER.findall(v.get('en', ''))):
            faults.append(f'ui {key}: the numbers in DE and EN differ')
    plant_chapters = {ch.get('id') for ch in chapters.get('chapters', [])
                      if any('plant' in topics.get(tid, {}) for tid in ch.get('topics', []))}
    seen = set()
    numbers = []
    research_runs = research_digits(research) if research else None
    for tid, t in topics.items():
        if t.get('id') != tid:
            faults.append(f'topics/{tid}.json: id is "{t.get("id")}"')
        if listed.get(tid) and t.get('chapter') != listed[tid]:
            faults.append(f'topic {tid}: chapter "{t.get("chapter")}", but listed in "{listed[tid]}"')
        for f in ('de', 'en'):
            if not t.get('title', {}).get(f, '').strip():
                faults.append(f'topic {tid}: no {f} title')
        if not t.get('items'):
            faults.append(f'topic {tid}: no statements')
        if 'call' in t and not isinstance(t['call'], bool):
            faults.append(f'topic {tid}: "call" is not true or false')
        if t.get('call') is True:
            steps = [i for i in t.get('items', []) if i.get('kind') == 'step'][:CALL_WITHIN]
            if not has_call(steps):
                faults.append(f'topic {tid}: marked "call", but no step with 112 among its first {CALL_WITHIN} steps')
        if 'plant' in t:
            faults += plant_faults(tid, t)
        if listed.get(tid) in plant_chapters:
            for i in t.get('items', []):
                for f in ('de', 'en'):
                    if MUSHROOM.search(str(i.get(f, ''))):
                        faults.append(f'statement {i.get("id")} ({tid}): names a mushroom; the plants chapter names '
                                      f'none, never as food')
        items = t.get('items', [])
        for n, i in enumerate(items):
            if 'drawing' in i:
                continue        # drawing_faults
            if 'head' in i:
                for f in ('de', 'en'):
                    if not i['head'].get(f, '').strip():
                        faults.append(f'topic {tid}: a heading without {f} text')
                faults += heading_call(tid, items, n)
                continue
            sid = i.get('id', '')
            where = f'statement {sid or "(no id)"} ({tid})'
            if not sid:
                faults.append(f'{where}: no id')
            elif not sid.startswith(tid + '.'):
                faults.append(f'{where}: the id does not start with "{tid}."')
            if sid in seen:
                faults.append(f'{where}: id used twice')
            seen.add(sid)
            if i.get('kind') not in KINDS:
                faults.append(f'{where}: kind "{i.get("kind")}" is unknown')
            de, en = i.get('de', '').strip(), i.get('en', '').strip()
            if not de:
                faults.append(f'{where}: no DE text')
            if not en:
                faults.append(f'{where}: no EN text')
            if not i.get('sources'):
                faults.append(f'{where}: no source id')
            for s in i.get('sources', []):
                if s not in src:
                    faults.append(f'{where}: source id "{s}" is not in sources.json')
            nde, nen = sorted(NUMBER.findall(de)), sorted(NUMBER.findall(en))
            if nde != nen:
                only_de = sorted(set(nde) - set(nen)) or nde
                only_en = sorted(set(nen) - set(nde)) or nen
                faults.append(f'{where}: numbers differ, DE {only_de} / EN {only_en}')
            for lang, text in (('DE', de), ('EN', en)):
                for s in sentences(text):
                    if len(s) > SENTENCE_MAX:
                        faults.append(f'{where}: a {lang} sentence has {len(s)} characters (limit {SENTENCE_MAX})')
            if i.get('kind') == 'other':
                if not de.startswith(OTHER_DE) or not en.startswith(OTHER_EN):
                    faults.append(f'{where}: an other-authority line must start with its authority '
                                  f'({" / ".join(OTHER_DE)} | {" / ".join(OTHER_EN)})')
            if i.get('kind') in PLANT_KINDS and 'plant' not in t:
                faults.append(f'{where}: a {i["kind"]} line on a page that is not a plant\'s')
            if i.get('kind') == 'fact' and i.get('label') not in FACTS:
                faults.append(f'{where}: a fact line with the label "{i.get("label")}", not one of {", ".join(FACTS)}')
            if i.get('kind') == 'number' and not i.get('tel'):
                faults.append(f'{where}: a number without tel')
            if i.get('kind') == 'knot':
                pic = root / 'content' / 'pictures' / f'{i.get("picture", "")}.svg'
                if not pic.is_file():
                    faults.append(f'{where}: picture content/pictures/{i.get("picture")}.svg is missing')
            for p in phones(i):
                numbers.append((where, p))
    faults += drawing_faults(root, topics)
    if research_runs is not None:
        for where, p in numbers:
            if not any(p in run for run in research_runs):
                faults.append(f'{where}: phone number {p} is in no research file')
    return faults


def find_research(args):
    if '--research' in args:
        return args[args.index('--research') + 1:]
    found = sorted((HERE.parent / 'docs').glob('research-survival-guide*.md'))
    return [str(p) for p in found] or None


def js_text(root=HERE):
    sources, chapters, ui, topics = load(root)
    drawings = {}
    for d in load_drawings(root):
        w, h = png_size(root / 'content' / 'plants' / f'{d["file"]}.png')
        drawings[d['file']] = dict(d, w=w, h=h)
    data = {'sources': sources['sources'], 'read': sources.get('read', ''), 'chapters': chapters['chapters'],
            'ui': ui, 'topics': topics, 'drawings': drawings}
    return ('.pragma library\n// Made by tools/content.py from content/ (CC BY-SA 4.0). Do not edit.\n'
            'var guide = ' + json.dumps(data, ensure_ascii=False, separators=(',', ':')) + ';\n')


# The statements table: | id | DE | EN | source id and link | research file:line or review | source sentence |
HEAD = ('| id | DE | EN | source id and link | research file:line or review | source sentence |\n'
        '|---|---|---|---|---|---|\n')


def cell(s):
    return s.replace('|', '\\|').replace('\n', ' ')


def first_four(root=HERE):
    sources, chapters, _, topics = load(root)
    src = {s['id']: s for s in sources['sources']}
    rows = []
    for _, i in statements(chapters, topics):
        refs = '<br>'.join(f'{s} {src[s]["link"]}' if s in src else s for s in i['sources'])
        rows.append((i['id'], cell(i['de']), cell(i['en']), cell(refs)))
    return rows


def read_table(path):
    rows = {}
    order = []
    for line in Path(path).read_text().splitlines():
        if not line.startswith('| ') or line.startswith('| id |'):
            continue
        cells = [c.strip() for c in re.split(r'(?<!\\)\|', line)[1:-1]]
        if len(cells) != 6:
            continue
        rows[cells[0]] = cells
        order.append(cells[0])
    return rows, order


TABLE_INTRO = """# Guide Paper: statements and their sources

Not public. One row per statement of `guide-paper/content/`. Columns 1 to 4 are written by
`guide-paper/tools/content.py table write docs/guide-statements.md` from the content; columns 5 and 6 are kept by
statement id and filled by hand: the research row (R1 = `docs/research-survival-guide.md`, R2 =
`docs/research-survival-guide-2.md`, line number) and the sentence that row quotes from the source; or, for a
statement written or changed after the content review (`docs/review-guide-s1-content.md`), `V1:` and the
review's finding id, and the sentences read on the saved source pages, each after its source id; for a statement
written or changed after the second content review, `V2:` and its finding id (N1 to N5, or `low`), the same way;
after the third content review, `V3:` and its finding id (P1 to P6), the same way; after the fourth, `V4:` and
its finding id (Q1 to Q3), the same way; after the fifth, `V5:` and its finding id (T1 to T6); after the sixth, `V6:` and its finding id (U1 to U6); after the seventh, `V7:` and its finding id (W1 to W4); after the eighth, `V8:` and its finding id (X1, X2); after the ninth, `V9:` and its finding id (Y1 to Y18). The sentence
is a lead for the review, not proof, and never goes into `guide-paper/`. The test
`guide-paper/tests/test_guide.py` fails when columns 1 to 4 differ from the content.

"""


def table_write(path, root=HERE):
    old = read_table(path)[0] if Path(path).exists() else {}
    out = [TABLE_INTRO, HEAD]
    for r in first_four(root):
        keep = old.get(r[0], ['', '', '', '', '', ''])
        out.append('| ' + ' | '.join(list(r) + [keep[4], keep[5]]) + ' |\n')
    Path(path).write_text(''.join(out))


def table_check(path, root=HERE):
    faults = []
    rows, order = read_table(path)
    want = first_four(root)
    ids = [r[0] for r in want]
    for r in want:
        have = rows.get(r[0])
        if have is None:
            faults.append(f'{r[0]}: no row in the table')
            continue
        for n, name in ((1, 'DE'), (2, 'EN'), (3, 'source id and link')):
            if have[n] != r[n]:
                faults.append(f'{r[0]}: column {name} differs from the content')
        if not have[4] or not have[5]:
            faults.append(f'{r[0]}: research line or source sentence is empty')
        elif not TABLE_REF.match(have[4]):
            faults.append(f'{r[0]}: column 5 is "{have[4]}", not R1:n, R2:n or V1: to V9:<finding>')
    for sid in order:
        if sid not in ids:
            faults.append(f'{sid}: row in the table, but no such statement')
    if not faults and order != ids:
        faults.append('the rows are not in the order of the content')
    return faults


def main(argv):
    if not argv:
        sys.exit(__doc__)
    if argv[0] == 'check':
        research = find_research(argv)
        faults = check(research=research)
        if research is None:
            print('content: the research files are not here; the phone number check did not run')
            if '--no-research' not in argv:
                faults.append('no research files (give --research FILE ..., or --no-research)')
        for f in faults:
            print('content:', f)
        if not faults:
            sources, chapters, _, topics = load()
            print(f'content: clean ({len(statements(chapters, topics))} statements, {len(topics)} topics, '
                  f'{len(sources["sources"])} sources)')
        return 1 if faults else 0
    if argv[0] == 'js' and len(argv) == 2:
        Path(argv[1]).write_text(js_text())
        return 0
    if argv[0] == 'table' and len(argv) == 3 and argv[1] in ('write', 'check'):
        if argv[1] == 'write':
            table_write(argv[2])
            return 0
        faults = table_check(argv[2])
        for f in faults:
            print('table:', f)
        if not faults:
            print('table: matches the content')
        return 1 if faults else 0
    sys.exit(__doc__)


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
