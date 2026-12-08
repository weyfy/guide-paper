#!/usr/bin/env python3
"""Guide's checks (./build.sh test). Each test names what it guards.

  - The content in content/ is clean, and each fault the content check knows is caught on a changed copy; for
    the plants: a plant to eat without its look-alikes, a mark or "how bad", a plant named as food that is not
    one of the six, a mushroom word, a poisonous page without "what to do" or without the word in its title,
    the chapter's order, a picture without its credit rows, a credit row without its picture, a picture over
    the limits.
  - Every first-aid topic whose sources put the emergency call in is marked "call" and has 112 among its first
    three steps; so has every heading that starts a second emergency in a topic, among the first three steps
    below it.
  - The statements table (../docs/guide-statements.md, outside this folder) matches the content; each table
    fault is caught on a changed copy.
  - The copy check finds a planted run of 8 words; with GUIDE_PAGES set to the saved source pages, it finds
    no run on a facts-only page.
  - No page can scroll: no Flickable, ListView, GridView or ScrollView in ui/.
  - The public-folder check finds no house detail here, and does find one planted in a copy.
  - install.sh and uninstall.sh against a fake tablet (a folder and a fake ssh): what they write, what they
    refuse, what they leave alone.
  - The QML tests of tools/qmltest/ (every page, both languages, upright and on its side) in the tools image.

Parts that need a file or a tool from outside this folder skip with the reason when it is not there.
"""
import copy, json, os, re, shutil, stat, subprocess, sys, tempfile, unicodedata, unittest
from pathlib import Path

APP = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(APP / 'tools'))
import content  # noqa: E402

RESEARCH = sorted((APP.parent / 'docs').glob('research-survival-guide*.md'))
TABLE = APP.parent / 'docs' / 'guide-statements.md'


class Copy:
    """A copy of content/ in a temporary folder: change it, then run the check on it."""

    def __init__(self, tmp):
        self.root = Path(tmp)
        shutil.copytree(APP / 'content', self.root / 'content')

    def path(self, name):
        return self.root / 'content' / name

    def read(self, name):
        return json.loads(self.path(name).read_text())

    def write(self, name, data):
        self.path(name).write_text(json.dumps(data, ensure_ascii=False, indent=1))

    def edit(self, name, fn):
        data = self.read(name)
        fn(data)
        self.write(name, data)

    def item(self, topic, sid):
        """(data, item) of one statement of topics/<topic>.json, for a change and a write."""
        data = self.read(f'topics/{topic}.json')
        return data, next(i for i in data['items'] if i.get('id') == sid)

    def faults(self):
        return content.check(self.root, [str(p) for p in RESEARCH] or None)


class ContentCheck(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.c = Copy(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def caught(self, words):
        faults = self.c.faults()
        self.assertTrue(any(words in f for f in faults), f'"{words}" not among the faults: {faults}')

    def change(self, topic, sid, fn):
        data, item = self.c.item(topic, sid)
        fn(item)
        self.c.write(f'topics/{topic}.json', data)

    def test_the_content_is_clean(self):
        if not RESEARCH:
            self.skipTest('the research files are not next to this folder; the phone number check cannot run')
        self.assertEqual(content.check(APP, [str(p) for p in RESEARCH]), [])

    def test_the_copy_is_clean_before_a_change(self):
        if not RESEARCH:
            self.skipTest('no research files')
        self.assertEqual(self.c.faults(), [])

    # Statements
    def test_numbers_that_differ_between_de_and_en(self):
        self.change('cpr-adult', 'cpr-adult.depth', lambda i: i.update(en=i['en'].replace('6', '7')))
        self.caught('numbers differ')

    def test_a_source_id_that_is_not_listed(self):
        self.change('burns', 'burns.cool', lambda i: i['sources'].append('no-such-source'))
        self.caught('source id "no-such-source" is not in sources.json')

    def test_a_statement_without_a_source(self):
        self.change('burns', 'burns.cool', lambda i: i.update(sources=[]))
        self.caught('no source id')

    def test_an_id_used_twice(self):
        data = self.c.read('topics/burns.json')
        items = [i for i in data['items'] if 'id' in i]
        items[1]['id'] = items[0]['id']
        self.c.write('topics/burns.json', data)
        self.caught('id used twice')

    def test_an_id_of_another_topic(self):
        self.change('burns', 'burns.cool', lambda i: i.update(id='heat.cool'))
        self.caught('the id does not start with "burns."')

    def test_an_unknown_kind(self):
        self.change('burns', 'burns.cool', lambda i: i.update(kind='tip'))
        self.caught('kind "tip" is unknown')

    def test_a_statement_without_german_or_english(self):
        self.change('burns', 'burns.cool', lambda i: i.update(de=''))
        self.caught('no DE text')
        self.change('burns', 'burns.home', lambda i: i.update(en=' '))
        self.caught('no EN text')

    def test_a_sentence_too_long_to_read_in_an_emergency(self):
        self.change('burns', 'burns.cool', lambda i: i.update(en='Cool ' + 'the burn ' * 20 + 'now.'))
        self.caught('a EN sentence has')

    def test_an_other_authority_line_without_its_authority(self):
        data = self.c.read('topics/cpr-child.json')
        other = next(i for i in data['items'] if i.get('kind') == 'other')
        other['en'] = other['en'].replace('German Red Cross: ', '')
        self.c.write('topics/cpr-child.json', data)
        self.caught('an other-authority line must start with its authority')

    def test_a_number_without_tel(self):
        self.change('numbers', 'numbers.110', lambda i: i.pop('tel'))
        self.caught('a number without tel')

    def test_a_phone_number_from_memory(self):
        if not RESEARCH:
            self.skipTest('no research files')
        # 0800 and six digits: in no research file. A changed digit in a real number is caught the same way.
        self.change('numbers', 'numbers.110', lambda i: i.update(tel='0800 123 456'))
        self.caught('phone number 0800123456 is in no research file')

    def test_a_knot_without_its_drawing(self):
        (self.c.path('pictures') / 'bowline.svg').unlink()
        self.caught('picture content/pictures/bowline.svg is missing')

    def test_a_heading_without_text(self):
        data = self.c.read('topics/knots.json')
        data['items'].insert(0, {'head': {'de': 'Knoten', 'en': ''}})
        self.c.write('topics/knots.json', data)
        self.caught('a heading without en text')

    # The emergency call
    def test_the_topics_marked_for_the_call(self):
        # The first-aid topics whose source pages put the call in (content review V1, part 1). Tick bites:
        # no page names the call. A change of this list is a content decision, made with the pages.
        _, chapters, _, topics = content.load(APP)
        firstaid = next(c['topics'] for c in chapters['chapters'] if c['id'] == 'firstaid')
        marked = sorted(t for t in firstaid if topics[t].get('call'))
        self.assertEqual(marked, sorted(['cpr-adult', 'cpr-child', 'recovery', 'choking', 'bleeding', 'shock',
                                         'burns', 'cold', 'heat', 'bone', 'wound', 'adder', 'sting', 'poison']))

    def test_every_marked_topic_has_112_among_its_first_three_steps(self):
        _, _, _, topics = content.load(APP)
        for tid, t in topics.items():
            if not t.get('call'):
                continue
            with self.subTest(tid):
                steps = [i for i in t['items'] if i.get('kind') == 'step'][:3]
                self.assertTrue(any(re.search(r'(?<!\d)112(?!\d)', i['de']) and re.search(r'(?<!\d)112(?!\d)', i['en'])
                                    for i in steps), [i['id'] for i in steps])

    def test_a_call_pushed_below_the_third_step(self):
        data = self.c.read('topics/bleeding.json')
        call = next(i for i in data['items'] if i.get('id') == 'bleeding.call')
        data['items'].remove(call)
        data['items'].append(call)
        self.c.write('topics/bleeding.json', data)
        self.caught('topic bleeding: marked "call", but no step with 112 among its first 3 steps')

    def test_a_call_mark_that_is_not_true_or_false(self):
        self.c.edit('topics/bleeding.json', lambda d: d.update(call='yes'))
        self.caught('topic bleeding: "call" is not true or false')

    def marked_headings(self):
        _, _, _, topics = content.load(APP)
        return {(tid, n): i for tid, t in topics.items() for n, i in enumerate(t['items'])
                if 'head' in i and i.get('call')}, topics

    def test_the_headings_marked_for_the_call(self):
        # A heading that starts a second emergency in a topic, where its pages ask for the call (content review
        # V2, N5). A change of this list is a content decision, made with the pages.
        marked, _ = self.marked_headings()
        self.assertEqual(sorted((tid, i['head']['en']) for (tid, _), i in marked.items()),
                         sorted([('sting', 'Severe allergic reaction'), ('cold', 'Frostbite'), ('choking', 'Baby'),
                                 ('heat', 'Heat exhaustion'), ('bone', 'Sprain')]))

    def test_every_marked_heading_has_112_among_the_first_three_steps_below_it(self):
        marked, topics = self.marked_headings()
        for (tid, n), head in marked.items():
            with self.subTest(f'{tid}: {head["head"]["en"]}'):
                steps = []
                for i in topics[tid]['items'][n + 1:]:
                    if 'head' in i:
                        break
                    if i.get('kind') == 'step':
                        steps.append(i)
                steps = steps[:3]
                self.assertTrue(any(re.search(r'(?<!\d)112(?!\d)', i['de']) and re.search(r'(?<!\d)112(?!\d)', i['en'])
                                    for i in steps), [i['id'] for i in steps])

    def test_a_marked_heading_without_its_call(self):
        data = self.c.read('topics/sting.json')
        data['items'] = [i for i in data['items'] if i.get('id') != 'sting.call']
        self.c.write('topics/sting.json', data)
        self.caught('topic sting: heading "Schwere allergische Reaktion" marked "call", but no step with 112 '
                    'among the first 3 steps below it')

    def test_a_call_pushed_below_the_third_step_under_its_heading(self):
        data = self.c.read('topics/sting.json')
        call = next(i for i in data['items'] if i.get('id') == 'sting.call')
        data['items'].remove(call)
        data['items'].append(call)
        self.c.write('topics/sting.json', data)
        self.caught('topic sting: heading "Schwere allergische Reaktion" marked "call", but no step with 112 '
                    'among the first 3 steps below it')

    def test_a_heading_call_mark_that_is_not_true_or_false(self):
        data = self.c.read('topics/sting.json')
        next(i for i in data['items'] if 'head' in i and i.get('call'))['call'] = 'yes'
        self.c.write('topics/sting.json', data)
        self.caught('topic sting: heading "Schwere allergische Reaktion": "call" is not true or false')

    # Topics and chapters
    def test_a_topic_no_chapter_lists(self):
        self.c.edit('chapters.json', lambda d: d['chapters'][-1]['topics'].pop())
        self.caught('no chapter lists this topic')

    def test_a_chapter_that_lists_a_missing_topic(self):
        self.c.edit('chapters.json', lambda d: d['chapters'][0]['topics'].append('nothing'))
        self.caught('lists topic nothing, which has no file')

    def test_a_topic_in_two_chapters(self):
        self.c.edit('chapters.json', lambda d: d['chapters'][1]['topics'].append(d['chapters'][0]['topics'][0]))
        self.caught('listed in two chapters')

    def test_a_topic_whose_chapter_field_disagrees(self):
        self.c.edit('topics/burns.json', lambda d: d.update(chapter='start'))
        self.caught('topic burns: chapter "start"')

    def test_a_topic_file_with_another_id(self):
        self.c.edit('topics/burns.json', lambda d: d.update(id='burn'))
        self.caught('topics/burns.json: id is "burn"')

    def test_a_topic_without_statements(self):
        self.c.edit('topics/burns.json', lambda d: d.update(items=[]))
        self.caught('topic burns: no statements')

    def test_a_chapter_without_a_title(self):
        self.c.edit('chapters.json', lambda d: d['chapters'][0]['title'].update(en=''))
        self.caught('no en title')

    def test_ui_texts_whose_numbers_differ(self):
        def bump(ui):
            key = next(k for k, v in ui.items() if re.search(r'\d', v.get('en', '')))
            ui[key]['en'] = re.sub(r'\d', '9', ui[key]['en'])
        self.c.edit('ui.json', bump)
        self.caught('the numbers in DE and EN differ')

    # Sources
    def test_sources(self):
        cases = [
            (lambda s: s.update(link='http://example.org/'), 'the link is not an https address'),
            (lambda s: s.update(kind='maybe'), 'kind is "maybe", not copy or check'),
            (lambda s: s.update(date='8 Dec 2026'), 'is not YYYY-MM-DD'),
            (lambda s: s.pop('licence'), 'no licence'),
        ]
        original = self.c.read('sources.json')
        for fn, words in cases:
            with self.subTest(words):
                data = copy.deepcopy(original)
                fn(data['sources'][0])
                self.c.write('sources.json', data)
                self.caught(words)
        data = copy.deepcopy(original)
        data['sources'].append(dict(data['sources'][0]))
        self.c.write('sources.json', data)
        self.caught('listed twice')


    # Plants: a plant to eat carries its look-alikes; only the six are food; a poisonous page says so and what to do
    def drop(self, topic, keep):
        self.c.edit(f'topics/{topic}.json', lambda d: d.update(items=[i for i in d['items'] if keep(i)]))

    def test_a_plant_to_eat_without_its_look_alikes(self):
        self.drop('nettle', lambda i: i.get('kind') not in ('lookalike', 'mark', 'bad'))
        self.caught('topic nettle: a plant to eat without a look-alike line')

    def test_a_look_alike_without_its_mark(self):
        self.drop('bilberry', lambda i: i.get('id') != 'bilberry.look1-mark')
        self.caught('a look-alike without a mark line right below it')

    def test_a_look_alike_without_how_bad(self):
        self.drop('bilberry', lambda i: i.get('id') != 'bilberry.look1-bad')
        self.caught('a look-alike without a "how bad" line after its marks')

    def test_a_mark_line_without_its_look_alike(self):
        self.drop('bilberry', lambda i: i.get('id') != 'bilberry.look2')
        self.caught('without its look-alike line above it')

    def test_a_plant_named_as_food_that_is_not_one_of_the_six(self):
        self.c.edit('topics/monkshood.json', lambda d: d.update(plant={'eat': True}))
        self.caught('topic monkshood: named as food, but it is not one of the six plants to eat')

    def test_the_six_plants_to_eat(self):
        self.assertEqual(set(content.EDIBLE), {'nettle', 'dead-nettle', 'bilberry', 'strawberry', 'elder', 'chestnut'})
        eat = {p.stem for p in (APP / 'content/topics').glob('*.json')
               if json.loads(p.read_text()).get('plant', {}).get('eat') is True}
        self.assertEqual(eat, set(content.EDIBLE))

    def test_a_names_line_without_the_latin_name(self):
        self.change('bilberry', 'bilberry.names', lambda i: i.update(en=i['en'].replace('Vaccinium myrtillus', 'V. m.')))
        self.caught('the EN names line does not give "Vaccinium myrtillus"')

    def test_a_plant_line_out_of_order(self):
        def swap(d):
            items = d['items']
            a = next(n for n, i in enumerate(items) if i.get('id') == 'bilberry.where')
            b = next(n for n, i in enumerate(items) if i.get('id') == 'bilberry.eat')
            items[a], items[b] = items[b], items[a]
        self.c.edit('topics/bilberry.json', swap)
        self.caught('statement bilberry.where (bilberry): out of order')

    def test_a_fact_line_with_an_unknown_label(self):
        self.change('bilberry', 'bilberry.where', lambda i: i.update(label='taste'))
        self.caught('a fact line with the label "taste"')

    def test_a_poisonous_page_without_what_to_do(self):
        self.drop('monkshood', lambda i: i.get('id') != 'monkshood.do')
        self.caught('topic monkshood: a poisonous plant without its "what to do" line')

    def test_a_poisonous_title_without_the_word(self):
        for lang, title in (('de', 'Blauer Eisenhut'), ('en', 'Monkshood')):
            with self.subTest(lang):
                self.c = Copy(tempfile.mkdtemp(dir=self.tmp.name))
                self.c.edit('topics/monkshood.json', lambda d: d['title'].update({lang: title}))
                self.caught(f'whose {lang.upper()} title does not start "{content.POISON_TITLE[lang]}"')

    def test_a_plant_to_eat_with_a_poisonous_title(self):
        self.c.edit('topics/elder.json', lambda d: d['title'].update(en='Poisonous: elder'))
        self.caught('topic elder: a plant to eat with a "poisonous" title')

    def test_a_mushroom_in_the_plants_chapter(self):
        self.change('nettle', 'nettle.where', lambda i: i.update(en=i['en'] + ' Also a mushroom.'))
        self.caught('statement nettle.where (nettle): names a mushroom')

    def test_the_plants_chapter_order(self):
        def rules_last(d):
            ts = next(c for c in d['chapters'] if c['id'] == 'plants')['topics']
            ts.append(ts.pop(0))
        def poison_first(d):
            ts = next(c for c in d['chapters'] if c['id'] == 'plants')['topics']
            ts.insert(1, ts.pop(ts.index('monkshood')))
        for fn, words in ((rules_last, 'the rules page (a topic without "plant") must come first'),
                          (poison_first, 'out of order (the rules, then the plants to eat, then the poisonous')):
            with self.subTest(words):
                self.c = Copy(tempfile.mkdtemp(dir=self.tmp.name))
                self.c.edit('chapters.json', fn)
                self.caught(words)

    def test_a_group_heading_before_a_topic_the_chapter_does_not_list(self):
        self.c.edit('chapters.json', lambda d: next(c for c in d['chapters'] if c['id'] == 'plants')['heads'][0]
                    .update(before='nothing'))
        self.caught('a group heading before "nothing", which the chapter does not list')

    # Plant drawings: each picture has its credit row, each credit row its picture, within the limits
    def test_a_picture_without_a_credit_row(self):
        shutil.copy(self.c.path('plants/nettle.png'), self.c.path('plants/stray.png'))
        self.caught('content/plants/stray.png: a picture without a credit row')

    def test_a_credit_row_without_a_picture(self):
        self.c.path('plants/nettle.png').unlink()
        self.caught('drawing nettle: a credit row without a picture')

    def test_a_credits_md_row_without_a_picture(self):
        p = self.c.path('CREDITS.md')
        p.write_text(p.read_text() + '| plants/ghost.png | x | x | x | 1900 | public domain | x |\n')
        self.caught('CREDITS.md: a credit row for plants/ghost.png, which is not there')

    def test_a_picture_without_its_credits_md_row(self):
        p = self.c.path('CREDITS.md')
        p.write_text('\n'.join(l for l in p.read_text().splitlines() if '| plants/foxglove.png |' not in l))
        self.caught('drawing foxglove: no row "| plants/foxglove.png |" in CREDITS.md')

    def test_a_drawing_that_is_not_public_domain(self):
        self.c.edit('plants.json', lambda d: d['drawings'][0].update(licence='CC BY-SA 4.0'))
        self.caught('licence "CC BY-SA 4.0", not "public domain"')

    def test_a_picture_larger_than_the_limit(self):
        import struct, zlib
        w, h = content.PICTURE_SIZE[0] + 1, 10
        def chunk(kind, data):
            return struct.pack('>I', len(data)) + kind + data + struct.pack('>I', zlib.crc32(kind + data))
        png = (b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 0, 0, 0, 0))
               + chunk(b'IDAT', zlib.compress(b'\0' * ((w + 1) * h))) + chunk(b'IEND', b''))
        self.c.path('plants/nettle.png').write_bytes(png)
        self.caught(f'content/plants/nettle.png: {w}x{h} pixels, larger than the limit')

    def test_a_picture_heavier_than_the_limit(self):
        p = self.c.path('plants/nettle.png')
        p.write_bytes(p.read_bytes() + b'\0' * content.PICTURE_BYTES)
        self.caught('bytes, larger than the limit')

    def test_a_drawing_no_page_shows(self):
        self.drop('foxglove', lambda i: 'drawing' not in i)
        self.caught('drawing foxglove: no page shows it')

    def test_a_drawing_on_a_page_that_is_not_a_plants(self):
        self.c.edit('topics/burns.json', lambda d: d['items'].append({'drawing': 'foxglove'}))
        self.caught('topic burns: a plant drawing on a page that is not a plant\'s')

    def test_a_look_alikes_drawing_away_from_its_name(self):
        def move(d):
            items = [i for i in d['items'] if i.get('drawing') != 'horse-chestnut']
            items.insert(next(n for n, i in enumerate(items) if i.get('id') == 'chestnut.look-bad') + 1,
                         {'drawing': 'horse-chestnut'})
            d['items'] = items
        self.c.edit('topics/chestnut.json', move)
        self.caught('topic chestnut: drawing horse-chestnut must follow the names line, or the line of its look-alike')

    def test_a_drawing_line_without_a_credit_row(self):
        self.c.edit('topics/foxglove.json', lambda d: next(i for i in d['items'] if 'drawing' in i)
                    .update(drawing='ghost'))
        self.caught('topic foxglove: drawing ghost has no credit row in content/plants.json')

@unittest.skipUnless(TABLE.is_file(), 'the statements table is outside this folder (a public copy has none)')
class StatementsTable(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.t = Path(self.tmp.name) / 'table.md'
        self.text = TABLE.read_text()

    def tearDown(self):
        self.tmp.cleanup()

    def faults_of(self, text):
        self.t.write_text(text)
        return content.table_check(self.t, APP)

    def rows(self):
        return [l for l in self.text.splitlines(keepends=True) if l.startswith('| ') and not l.startswith('| id |')]

    def test_the_table_matches_the_content(self):
        self.assertEqual(content.table_check(TABLE, APP), [])

    def test_every_row_names_its_research_line_or_review_finding(self):
        for l in self.rows():
            self.assertRegex(l.split(' | ')[4], r'^(R[12]:\d+|V1:[HMLR]\d+|V2:(N\d+|low)|V3:P\d+|V4:Q\d+|V5:T\d+|V6:U\d+|V7:W\d+|V8:X\d+|V9:Y\d+)$', l[:60])

    def test_a_column_5_of_another_form(self):
        row = self.rows()[5]
        cells = row.split(' | ')
        cells[4] = 'line 12'
        faults = self.faults_of(self.text.replace(row, ' | '.join(cells)))
        self.assertTrue(any('not R1:n, R2:n or V1: to V9:<finding>' in f for f in faults), faults)

    def test_a_changed_statement(self):
        row = self.rows()[3]
        cells = row.split(' | ')
        cells[2] = cells[2] + ' Changed.'
        faults = self.faults_of(self.text.replace(row, ' | '.join(cells)))
        self.assertTrue(any('column EN differs' in f or 'differs from the content' in f for f in faults), faults)

    def test_a_missing_row(self):
        row = self.rows()[0]
        faults = self.faults_of(self.text.replace(row, ''))
        self.assertTrue(any('no row in the table' in f for f in faults), faults)

    def test_an_extra_row(self):
        row = self.rows()[0]
        extra = row.replace(row.split(' | ')[0], '| numbers.999', 1)
        faults = self.faults_of(self.text.replace(row, row + extra))
        self.assertTrue(any('row in the table, but no such statement' in f for f in faults), faults)

    def test_an_empty_research_cell(self):
        row = self.rows()[5]
        cells = row.split(' | ')
        cells[4] = ''
        faults = self.faults_of(self.text.replace(row, ' | '.join(cells)))
        self.assertTrue(any('research line or source sentence is empty' in f for f in faults), faults)

    def test_rows_out_of_order(self):
        a, b = self.rows()[0], self.rows()[1]
        faults = self.faults_of(self.text.replace(a + b, b + a))
        self.assertTrue(any('not in the order of the content' in f for f in faults), faults)


class NoScrolling(unittest.TestCase):
    def test_no_scroll_area_in_the_pages(self):
        found = [f'{p.name}: {m.group(0)}' for p in sorted((APP / 'ui').glob('*.qml'))
                 for m in re.finditer(r'\b(Flickable|ListView|GridView|TableView|ScrollView|PathView)\s*\{',
                                      p.read_text())]
        self.assertEqual(found, [])

    def test_no_network_and_no_timer(self):
        found = [f'{p.name}: {m.group(0)}' for p in sorted((APP / 'ui').glob('*.qml'))
                 for m in re.finditer(r'\b(Timer\s*\{|XMLHttpRequest|WebSocket|NetworkAccess|http://|https://)',
                                      p.read_text())]
        self.assertEqual(found, [])


class CopyCheck(unittest.TestCase):
    """tools/copy-check.py: no run of 8 words or more equals a facts-only source page."""

    def run_check(self, pages):
        return subprocess.run([sys.executable, '-B', str(APP / 'tools/copy-check.py'), str(pages)],
                              capture_output=True, text=True)

    def sentence(self, topic, sid, lang):
        data = json.loads((APP / 'content/topics' / f'{topic}.json').read_text())
        return next(i[lang] for i in data['items'] if i.get('id') == sid)

    def test_a_planted_run_is_caught_and_a_free_source_is_allowed(self):
        # The planted pages hold the guide's own sentences, wrapped in other words: no source text.
        with tempfile.TemporaryDirectory() as tmp:
            pages = Path(tmp)
            (pages / 'drk-wunde.txt').write_text(
                'Vorher etwas. ' + self.sentence('burns', 'burns.cool', 'de') + ' Danach etwas.\n')
            (pages / 'wikibooks-en-knots.txt').write_text(self.sentence('burns', 'burns.cool', 'en') + '\n')
            (pages / 'nhs-cuts.txt').write_text(' '.join(self.sentence('wound', 'wound.call', 'en').split()[:7]))
            r = self.run_check(pages)
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertRegex(r.stdout, r'RUN: \d+ words \| burns\.cool de \| drk-wunde ')
        self.assertRegex(r.stdout, r'allowed: \d+ words \| burns\.cool en \| wikibooks-en-knots \(CC BY-SA')
        self.assertNotIn('nhs-cuts', r.stdout)   # 7 words are under the limit

    def caught_on(self, page_text):
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / 'drk-wunde.txt').write_text('Vorher etwas. ' + page_text + ' Danach etwas.\n')
            r = self.run_check(Path(tmp))
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertRegex(r.stdout, r'RUN: \d+ words \| burns\.cool de \| drk-wunde ')

    def test_a_run_written_in_decomposed_letters_is_caught(self):
        # "ü" as "u" and a combining diaeresis (NFD) on the page, "ü" in the guide.
        text = self.sentence('burns', 'burns.cool', 'de')
        nfd = unicodedata.normalize('NFD', text)
        self.assertNotEqual(nfd, text, 'the sentence needs a letter with a mark')
        self.caught_on(nfd)

    def test_a_run_with_zero_width_characters_is_caught(self):
        # Each of the five inside the words of the guide's own sentence.
        text = self.sentence('burns', 'burns.cool', 'de')
        marked = (text.replace('e', 'e\u200b').replace('n', '\u200cn').replace('i', 'i\u200d')
                  .replace('a', '\u2060a').replace('l', 'l\ufeff'))
        self.assertNotEqual(marked, text)
        self.caught_on(marked)

    @unittest.skipUnless(os.environ.get('GUIDE_PAGES'),
                         'set GUIDE_PAGES to a folder of saved source pages (<source id>.txt) to run the copy check')
    def test_no_run_on_the_saved_pages(self):
        pages = Path(os.environ['GUIDE_PAGES'])
        self.assertTrue(any(pages.glob('*.txt')), f'no <source id>.txt in {pages}')
        r = self.run_check(pages)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)


class PublicFolder(unittest.TestCase):
    def run_check(self, folder):
        return subprocess.run([sys.executable, '-B', str(APP / 'tools/public-check.py'), str(folder)],
                              capture_output=True, text=True)

    def test_no_house_detail_in_this_folder(self):
        r = self.run_check(APP)
        if r.returncode == 3:
            self.skipTest(r.stdout.strip())
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_a_planted_detail_is_found(self):
        conf = APP.parent / 'bin/hosts.conf'
        if not conf.is_file():
            self.skipTest('outside the house repository')
        name = next(l.split('|', 1)[0].strip() for l in conf.read_text().splitlines()
                    if l.strip() and not l.lstrip().startswith('#'))
        address = '.'.join(['192', '168', '1', '7'])  # built here, so this file holds no address
        with tempfile.TemporaryDirectory() as tmp:
            for planted, kind in ((f'Copy it to {name} first.', 'host'), (f'Server at {address}.', 'address')):
                with self.subTest(kind):
                    shutil.rmtree(Path(tmp) / 'app', ignore_errors=True)
                    (Path(tmp) / 'app').mkdir()
                    (Path(tmp) / 'app/README.md').write_text(f'Guide.\n{planted}\n')
                    r = self.run_check(Path(tmp) / 'app')
                    self.assertEqual(r.returncode, 1, r.stdout)
                    self.assertIn('README.md', r.stdout)
            shutil.rmtree(Path(tmp) / 'app')
            (Path(tmp) / 'app').mkdir()
            (Path(tmp) / 'app/README.md').write_text('Guide. Anna and Ben.\n')
            self.assertEqual(self.run_check(Path(tmp) / 'app').returncode, 0)
            # The licence text is exempt from host words only while it is equal to the known text.
            text = (APP / 'content/LICENSE').read_text()
            (Path(tmp) / 'app/LICENSE').write_text(text)
            self.assertEqual(self.run_check(Path(tmp) / 'app').returncode, 0)
            (Path(tmp) / 'app/LICENSE').write_text(text + f'\nCopy it to {name}.\n')
            self.assertEqual(self.run_check(Path(tmp) / 'app').returncode, 1)


FAKE_SSH = r'''#!/bin/bash
# A fake ssh for the install tests: ssh -o BatchMode=yes TARGET CMD runs CMD here, with /home/root and
# /usr/bin/xochitl moved into the fake tablet folder and a uname that says what the test wants.
[ "$1" = -o ] && [ "$2" = BatchMode=yes ] || { echo "fake ssh: no BatchMode" >&2; exit 90; }
echo "$3" >> "$FAKE/targets"
cmd=${4//\/home\/root/$FAKE\/home\/root}
cmd=${cmd//\/usr\/bin\/xochitl/$FAKE\/usr\/bin\/xochitl}
PATH="$FAKE/bin:$PATH" exec bash -c "$cmd"
'''


class InstallAndUndo(unittest.TestCase):
    """install.sh and uninstall.sh on a fake tablet: a folder with home/root, usr/bin/xochitl and a uname."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        t = Path(self.tmp.name)
        self.app, self.fake = t / 'app', t / 'tablet'
        self.app.mkdir()
        for f in ('install.sh', 'uninstall.sh'):
            shutil.copy(APP / f, self.app / f)
        dist = self.app / 'dist/guidepaper'
        dist.mkdir(parents=True)
        for f, data in (('manifest.json', '{"id": "guidepaper"}\n'), ('icon.png', 'icon'), ('resources.rcc', 'r' * 999)):
            (dist / f).write_text(data)
        self.apps = self.fake / 'home/root/xovi/exthome/appload'
        (self.apps / 'other').mkdir(parents=True)
        (self.apps / 'other/manifest.json').write_text('another app')
        (self.fake / 'home/root/.config/guidepaper').mkdir(parents=True)
        (self.fake / 'home/root/.config/other').mkdir()
        (self.fake / 'usr/bin').mkdir(parents=True)
        self.xochitl = self.fake / 'usr/bin/xochitl'
        self.xochitl.write_text('#!/bin/sh\n')
        self.xochitl.chmod(0o755)
        (self.fake / 'bin').mkdir()
        self.machine('aarch64')
        ssh = t / 'ssh'
        ssh.write_text(FAKE_SSH)
        ssh.chmod(0o755)
        self.env = {**os.environ, 'GUIDEPAPER_SSH': str(ssh), 'FAKE': str(self.fake)}

    def tearDown(self):
        self.tmp.cleanup()

    def machine(self, arch):
        u = self.fake / 'bin/uname'
        u.write_text(f'#!/bin/sh\necho {arch}\n')
        u.chmod(0o755)

    def run_sh(self, script, *args):
        return subprocess.run(['bash', str(self.app / script), *args], env=self.env, capture_output=True, text=True,
                              timeout=60)

    def installed(self):
        return self.apps / 'guidepaper'

    def test_install_writes_the_three_files_and_nothing_else(self):
        r = self.run_sh('install.sh', 'tablet')
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(sorted(p.name for p in self.installed().iterdir()), ['icon.png', 'manifest.json', 'resources.rcc'])
        self.assertEqual((self.installed() / 'resources.rcc').read_text(), 'r' * 999)
        self.assertEqual(sorted(p.name for p in self.apps.iterdir()), ['guidepaper', 'other'])
        self.assertEqual((self.apps / 'other/manifest.json').read_text(), 'another app')
        for p in [self.installed(), *self.installed().iterdir()]:
            self.assertFalse(p.stat().st_mode & (stat.S_IWGRP | stat.S_IWOTH), p)
        self.assertEqual(set((self.fake / 'targets').read_text().split()), {'tablet'})

    def test_a_second_install_replaces_the_first(self):
        self.assertEqual(self.run_sh('install.sh', 'tablet').returncode, 0)
        (self.app / 'dist/guidepaper/resources.rcc').write_text('new')
        r = self.run_sh('install.sh', 'tablet')
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual((self.installed() / 'resources.rcc').read_text(), 'new')
        self.assertFalse((self.apps / 'guidepaper.new').exists())

    def test_install_refuses_a_device_that_is_no_paper_pro(self):
        for broken in ('no xochitl', 'not aarch64'):
            with self.subTest(broken):
                if broken == 'no xochitl':
                    self.xochitl.unlink()
                else:
                    self.xochitl.write_text('#!/bin/sh\n')
                    self.xochitl.chmod(0o755)
                    self.machine('x86_64')
                r = self.run_sh('install.sh', 'tablet')
                self.assertEqual(r.returncode, 1)
                self.assertIn('Nothing written', r.stderr)
                self.assertFalse(self.installed().exists())

    def test_install_without_a_build(self):
        (self.app / 'dist/guidepaper/resources.rcc').unlink()
        r = self.run_sh('install.sh', 'tablet')
        self.assertEqual(r.returncode, 1)
        self.assertIn('run ./build.sh first', r.stderr)
        self.assertFalse((self.fake / 'targets').exists(), 'it called the tablet before the build check')

    def test_a_target_is_needed_and_is_no_option(self):
        for script in ('install.sh', 'uninstall.sh'):
            for args in ((), ('-oProxyCommand=x',), ('a', 'b')):
                with self.subTest(script=script, args=args):
                    r = self.run_sh(script, *args)
                    self.assertEqual(r.returncode, 2)
                    self.assertIn('usage', r.stderr)
        self.assertFalse((self.fake / 'targets').exists())

    def test_uninstall_removes_the_app_and_its_settings_and_nothing_else(self):
        self.assertEqual(self.run_sh('install.sh', 'tablet').returncode, 0)
        (self.apps / 'guidepaper.new').mkdir()
        r = self.run_sh('uninstall.sh', 'tablet')
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(sorted(p.name for p in self.apps.iterdir()), ['other'])
        self.assertEqual(sorted(p.name for p in (self.fake / 'home/root/.config').iterdir()), ['other'])

    def test_uninstall_refuses_a_device_that_is_no_remarkable(self):
        self.assertEqual(self.run_sh('install.sh', 'tablet').returncode, 0)
        self.xochitl.unlink()
        r = self.run_sh('uninstall.sh', 'tablet')
        self.assertEqual(r.returncode, 1)
        self.assertTrue(self.installed().is_dir())


class QmlPages(unittest.TestCase):
    def test_every_page_in_the_tools_image(self):
        if not shutil.which('docker'):
            self.skipTest('no docker')
        if subprocess.run(['docker', 'image', 'inspect', 'gamespaper-tools'], capture_output=True).returncode:
            self.skipTest('the image gamespaper-tools is missing (games-paper/tools/Dockerfile)')
        r = subprocess.run(['bash', str(APP / 'tools/qml-test.sh')], capture_output=True, text=True, timeout=170)
        self.assertEqual(r.returncode, 0, (r.stdout + r.stderr)[-4000:])
        self.assertIn('0 failed', r.stdout)


if __name__ == '__main__':
    unittest.main()
