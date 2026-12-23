#!/usr/bin/env python3
"""Recount under the reviewed code's parse conventions and compare with the report.

Usage: t1288_convention.py IVTFF_FILE PLANT_PAIRS_CSV OUT_DIR
"""
import collections
import csv
import hashlib
import pathlib
import re
import sys

UNIT = re.compile(r'@\d+;|cth|ckh|cph|cfh|ch|sh|.')
GROUP = re.compile(r'\[([^\[\]]*)\]')
PLAIN = re.compile(r'[a-z]+')
CLOSERS = set('ynrlmsg')
SEVEN = {'yo', 'yd', 'oq', 'dq', 'sq', 'qC', 'qH'}
MARK = '\x01'
NATURAL = set()  # steps switched back to the blind reading, one at a time


def choose(body, group=None, branch=0, mark=False):
    index = -1

    def pick(match):
        nonlocal index
        index += 1
        choices = match[1].split(':')
        if index == group:
            return (MARK if mark else '') + choices[branch]
        return choices[0]

    return GROUP.sub(pick, body)


def split(text):
    """Return {split index: token}, the gap ordinals and the index holding the mark."""
    text = text.replace('<->', '.|.')
    if 'tilde_separates' in NATURAL:
        text = text.replace('<~>', '.|.')
    text = re.sub(r'<[^>]*>', '', text)
    text = re.sub(r'[{}]', '', text)
    slots, gaps, marked = {}, set(), None
    for j, word in enumerate(re.split(r'[.,]', text)):
        if MARK in word:
            marked = j
            word = word.replace(MARK, '')
        word = word.strip()
        if word == '|':
            gaps.add(len(slots))
        elif word:
            slots[j] = word
    return slots, gaps, marked


def load(path):
    order, meta, loci = [], {}, []
    for number, raw in enumerate(path.read_text(encoding='utf-8').splitlines(), 1):
        head = re.match(r'<(f[0-9a-zA-Z]+)>\s*<!(.*)>', raw)
        if head:
            order.append(head[1])
            meta[head[1]] = dict(re.findall(r'\$(\w)=(\w+)', head[2]))
            continue
        match = re.match(r'<(f\w+)\.(\d+),(.)(\w)\w?>\s*(.*)', raw)
        if match:
            page, num, flag, kind, body = match.groups()
            loci.append(dict(id=f'{page}.{num}', line=number, page=page, flag=flag,
                             kind=kind, body=body))
    return order, meta, loci


def units(word):
    return list(word) if 'single_chars' in NATURAL else UNIT.findall(word)


def plain(slots):
    if 'all_words' in NATURAL:
        return list(slots.items())
    return [(j, w) for j, w in slots.items() if PLAIN.fullmatch(w)]


def paragraphs(rows):
    """rows: (locus, plain words) of one page."""
    out, previous = [], None
    for row, words in rows:
        start = '<%>' in row['body'] or (row['flag'] == '@' and 'no_at_start' not in NATURAL)
        if previous is None or start or '<$>' in previous['body']:
            out.append([])
        out[-1].append((row, words))
        previous = row
    return out


def page_frame(rows):
    """Openers, within-paragraph opening pairs and T679 pairs of one A or B page."""
    first, pairs, seven = {}, {}, {}
    for para in paragraphs(rows):
        for row, words in para:
            first[row['id']] = words[0]
        for depth, ((hi, high), (lo, low)) in enumerate(zip(para, para[1:]), 1):
            key = f"{hi['id']}+{lo['id']}"
            pairs[key] = high[0], low[0]
            code = ''.join({'ch': 'C', 'sh': 'H'}.get(units(w)[0], units(w)[0])
                           for w in (high[0][1], low[0][1]))
            if depth >= 2 and code in SEVEN:
                seven[key] = high[0], low[0]
    return first, pairs, seven


def reader_page(page):
    return 'keep_fros' in NATURAL or bool(re.fullmatch(r'f\d+[rv]\d?', page))


def readable(row, slots):
    keep = ((lambda w: '?' not in w) if 'no_question_mark' in NATURAL else PLAIN.fullmatch)
    return {f"{row['id']}#{j + 1}": w for j, w in slots.items() if keep(w)}


def glyph_view(value):
    if isinstance(value[0], int):
        return value[0], units(value[1])[0]
    return tuple(glyph_view(v) for v in value)


def measure(source, plant_path):
    order, meta, loci = load(source)
    for row in loci:
        row['slots'], row['gaps'], _ = split(choose(row['body']))
        row['groups'] = [m[1].split(':') for m in GROUP.finditer(row['body'])]
        row['hit'] = []
        for g in range(len(row['groups'])):
            j = split(choose(row['body'], g, 0, True))[2]
            if 'overlap_only' in NATURAL and not row['groups'][g][0]:
                j = None
            row['hit'].append(j if j in row['slots'] else None)
        row['flips'] = [(g, b, split(choose(row['body'], g, b))[0])
                        for g, choices in enumerate(row['groups'])
                        for b in range(1, len(choices))]

    values, cases = {}, []

    def record(name, value, keys=()):
        values[name] = value
        cases.extend((name, key) for key in sorted(keys))

    record('narrow_loci', sum(bool(re.search(r'\[[a-z]*:', r['body'])) for r in loci))
    record('group_loci', sum(bool(r['groups']) for r in loci))
    record('groups', sum(len(r['groups']) for r in loci))
    record('groups_two', sum(len(g) == 2 for r in loci for g in r['groups']))
    record('groups_three', sum(len(g) == 3 for r in loci for g in r['groups']))
    record('single_changes', sum(len(r['flips']) for r in loci))
    record('vx_lines', sum(r['kind'] == 'P' and bool(plain(r['slots']))
                           and reader_page(r['page']) for r in loci))

    total, touched = collections.Counter(), collections.defaultdict(list)
    for row in loci:
        n = len(row['slots'])
        for at, j in enumerate(row['slots']):
            names = ['all']
            if row['kind'] == 'L':
                names.append('label')
            if row['kind'] == 'P':
                names.append('paragraph')
                before, after = at + 1 in row['gaps'], at in row['gaps']
                if at == 0:
                    names.append('line_first')
                    if '<%>' in row['body']:
                        names.append('head')
                    if '<%>' in row['body'] or row['flag'] == '@':
                        names.append('head_at')
                if at == n - 1:
                    names.append('line_last')
                if before:
                    names.append('before_gap')
                if after:
                    names.append('after_gap')
                if before or after:
                    names.append('either_side')
            for name in names:
                total[name] += 1
                if j in row['hit']:
                    touched[name].append(f"{row['id']}#{at + 1}:L{row['line']}")
    for name in total:
        record(f'{name}_touched', len(touched[name]), touched[name])
        record(f'{name}_slots', total[name])

    # frozen keys: everything affected by at least one single change
    base = collections.defaultdict(dict)
    hit = collections.defaultdict(set)
    lost = collections.defaultdict(set)
    changed = collections.defaultdict(set)
    gained = collections.defaultdict(set)
    branch_changed = collections.defaultdict(set)

    def word_only(value):
        if isinstance(value, tuple) and len(value) == 2 and isinstance(value[0], int):
            return value[1]
        return tuple(word_only(v) for v in value) if isinstance(value, tuple) else value

    def compare(name, before, after, branch=None, view=lambda v: v):
        if 'ignore_index' in NATURAL and name.startswith(('opening', 'pair', 'seven')):
            inner = view
            view = lambda v: word_only(inner(v))
        for key in before.keys() | after.keys():
            if key not in before:
                gained[name].add(key)
            elif key not in after:
                lost[name].add(key)
                hit[name].add(key)
                branch_changed[name, branch].add(key)
            elif view(before[key]) != view(after[key]):
                changed[name].add(key)
                hit[name].add(key)
                branch_changed[name, branch].add(key)

    # tokens and labels
    def tokens(row, slots):
        return {f"{row['id']}#{j + 1}": w for j, w in plain(slots)}

    def closers(row, slots):
        if row['flag'] == '/':
            return {}
        return {f"{row['id']}#{j + 1}": units(w)[-1] in CLOSERS
                for j, w in plain(slots) if len(units(w)) >= 2}

    frame_rows = collections.defaultdict(list)
    for row in loci:
        if (row['kind'] == 'P' and meta[row['page']].get('L') in ('A', 'B')
                and reader_page(row['page'])):
            frame_rows[row['page']].append(row)
    for row in loci:
        sets = []
        if row['kind'] == 'L':
            sets += [('readable', readable), ('closer', closers)]
        if row in frame_rows.get(row['page'], []):
            sets.append(('ab_token', tokens))
        for name, make in sets:
            before = make(row, row['slots'])
            base[name].update(before)
            for _, branch, slots in row['flips']:
                compare(name, before, make(row, slots), branch)

    # openers, pairs, T679
    def frame(rows, flipped=None):
        kept = []
        for row in rows:
            slots = flipped[1] if flipped and flipped[0] is row else row['slots']
            if plain(slots):
                kept.append((row, plain(slots)))
        return page_frame(kept)

    for rows in frame_rows.values():
        first, pairs, seven = frame(rows)
        base['opening'].update(first)
        base['pair'].update(pairs)
        base['seven'].update(seven)
        for row in rows:
            for _, branch, slots in row['flips']:
                a, b, c = frame(rows, (row, slots))
                compare('opening', first, a, branch)
                compare('pair', pairs, b, branch)
                compare('seven', seven, c, branch)
                compare('opening_glyph', first, a, branch, glyph_view)
                compare('pair_glyph', pairs, b, branch, glyph_view)

    # T294 page transitions
    by_page = collections.defaultdict(list)
    for row in loci:
        if reader_page(row['page']):
            by_page[row['page']].append(row)
    pages = [p for p in order if any(plain(r['slots']) for r in by_page.get(p, []))]

    def side(page, flipped, full, head):
        def words(row):
            slots = flipped[1] if flipped and flipped[0] is row else row['slots']
            return [(row['id'], j, w) for j, w in plain(slots)]
        para = [ws for ws in (words(r) for r in by_page[page] if r['kind'] == 'P') if ws]
        if head:
            chosen = [x for ws in para for x in ws][:3]
        else:
            chosen = para[-1][-3:] if para else []
            if full:
                chosen = chosen + [x for r in by_page[page] if r['kind'] == 'L' for x in words(r)]
        size = (lambda w: len(units(w))) if 't294_units' in NATURAL else len
        return tuple(x for x in chosen if not full or size(x[2]) >= 4)

    for name, full in (('t294_paragraph', False), ('t294_full', True)):
        for left, right in zip(pages, pages[1:]):
            key = f'{left}>{right}'
            join = meta[left].get('Q') != meta[right].get('Q')
            names = [name] + ([f'{name}_joins'] if join else [])
            before = side(left, None, full, False), side(right, None, full, True)
            for n in names:
                base[n][key] = before
            for page in (left, right):
                for row in by_page[page]:
                    for _, branch, slots in row['flips']:
                        after = (side(left, (row, slots), full, False),
                                 side(right, (row, slots), full, True))
                        for n in names:
                            compare(n, {key: before}, {key: after}, branch)

    # T790 and T799 windows
    for page, rows in frame_rows.items():
        kept = sum(len(plain(r['slots'])) for r in rows)
        if meta[page].get('Q') == 'T' or (kept < 40 and 't790_no_minimum' not in NATURAL):
            continue
        names = ['t790_pooled'] + (['t790_b'] if meta[page]['L'] == 'B' else [])

        def windows(row, slots):
            words = [w for _, w in plain(slots)]
            return {f"{row['id']}#{i + 1}": tuple(words[i:i + 3]) for i in range(len(words) - 2)}

        for row in rows:
            before = windows(row, row['slots'])
            for n in names:
                base[n].update(before)
                for _, branch, slots in row['flips']:
                    compare(n, before, windows(row, slots), branch)

    for name in ('ab_token', 'opening', 'pair', 'seven', 'readable', 'closer',
                 't294_paragraph', 't294_full', 't294_full_joins', 't790_pooled', 't790_b'):
        record(f'{name}_original', len(base[name]))
        record(f'{name}_affected', len(hit[name]), hit[name])
    for name in ('opening_glyph', 'pair_glyph'):
        record(f'{name}_affected', len(hit[name]), hit[name])
    record('closer_category', len(changed['closer'] - lost['closer']), changed['closer'] - lost['closer'])
    record('closer_lost', len(lost['closer']), lost['closer'])
    record('closer_gained', len(gained['closer']), gained['closer'])
    third, second = branch_changed['ab_token', 2], branch_changed['ab_token', 1]
    record('ab_third_changed', len(third), third)
    record('ab_third_within_second', len(third & second))

    with open(plant_path, newline='') as f:
        plants = [r for r in csv.DictReader(f) if r['scored'] == '1']
    moved = {r['page'] for r in loci
             if any(tokens(r, s) != tokens(r, r['slots']) for _, _, s in r['flips'])}
    literal = [r for r in plants if r['unsupported'] == 'none']
    for name, rows in (('original', plants), ('literal', literal),
                       ('no_arum', [r for r in literal if r['group'] != 'arum'])):
        record(f'plant_{name}_pairs', len(rows))
        record(f'plant_{name}_touched', sum(r['left'] in moved or r['right'] in moved for r in rows))

    return values, cases


STEPS = (
    ('tilde_separates', 'scripts/t807_branches.py:49', '<~> is dropped with the other markup, joining the two words beside it',
     '<~> separates words, as <-> does (IVTFF: drawing interruption)'),
    ('overlap_only', 'scripts/t807_branches.py:101', 'an empty first choice touches the word it abuts',
     'only characters of a first choice touch a word (blind pass bug)'),
    ('keep_fros', 'scripts/t763_units.py:43', 'paragraph readers take pages f<n>r/v only, so fRos is left out',
     'every page with $L A or B'),
    ('all_words', 'scripts/t763_units.py:54', 'frames keep words of a-z only; ?, rare codes and apostrophes are skipped',
     'every nonempty slot is a word'),
    ('no_at_start', 'scripts/t763_units.py:47', 'the @ locus flag also starts a paragraph',
     'only <%> starts a paragraph'),
    ('ignore_index', 'scripts/t807_units.py:20', 'a unit is compared with its slot index, so a shifted word counts',
     'compare the spelling alone'),
    ('no_question_mark', 'scripts/t807_units.py:59', 'a readable label is a word of a-z only',
     'a readable label has no ?'),
    ('single_chars', 'scripts/vx.py:75', 'ch, sh, cth, ckh, cph and cfh are one glyph each',
     'one EVA character is one glyph, as in the T442 units the plan names for lengths'),
    ('t294_units', 'scripts/t807_findings.py:87', 'the four-letter minimum counts characters',
     'it counts native glyph units'),
    ('t790_no_minimum', 'scripts/t790_phrase.py:9', 'T790 pages need 40 words',
     'no page minimum'),
)


def main():
    source, plant_path = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
    out = pathlib.Path(sys.argv[3])
    out.mkdir(parents=True, exist_ok=True)
    values, cases = measure(source, plant_path)
    effects = []
    for key, where, reviewed, natural in STEPS:
        NATURAL.add(key)
        other, _ = measure(source, plant_path)
        NATURAL.clear()
        moved = [f'{n} {values[n]}>{other[n]}' for n in values if values[n] != other[n]]
        effects.append((key, where, reviewed, natural, '; '.join(moved) or 'none'))
    write(out / 'unstated.csv', ('step', 'convention_at', 'reviewed', 'natural', 'effect'), effects)
    write(out / 'values.csv', ('name', 'value'), values.items())
    write(out / 'cases.csv', ('name', 'key'), cases)
    failures = compare_report(values, out)
    print('sha256', hashlib.sha256(source.read_bytes()).hexdigest())
    print('failures', failures)


def write(path, header, rows):
    with open(path, 'w', newline='') as f:
        writer = csv.writer(f, lineterminator='\n')
        writer.writerow(header)
        writer.writerows(rows)


def compare_report(v, out):
    """Each entry: name, stated value, recounted value, deciding, README line."""
    rows = []

    def add(name, stated, got, deciding, line):
        rows.append((name, stated, got, 'exact', 'yes' if deciding else 'no',
                     'yes' if str(stated) == str(got) else 'no',
                     f'results/t807/README.md:{line}', 'F897' if deciding else ''))

    def share(n, d):
        return f'{100 * v[n] / v[d]:.2f}%'

    for name, stated, line, deciding in (
            ('narrow_loci', 658, 20, False), ('group_loci', 728, 21, True),
            ('groups', 817, None, True), ('groups_two', 814, 22, False),
            ('groups_three', 3, 23, False), ('single_changes', 820, 24, False),
            ('vx_lines', 4118, 25, False)):
        if line:
            add(name, stated, v[name], deciding, line)
        else:
            rows.append((name, stated, v[name], 'exact', 'yes',
                         'yes' if stated == v[name] else 'no', 'findings.csv:898', 'F897'))
    add('t130_lines', 4118, v['vx_lines'], False, 26)
    add('t328_lines', 4023, v['opening_original'], False, 27)

    deciding = {'all', 'label'}
    for line, name, touched, slots, percent in (
            (43, 'all', 809, 39020, '2.07%'), (44, 'paragraph', 650, 35069, '1.85%'),
            (45, 'line_first', 107, 4130, '2.59%'), (46, 'line_last', 138, 4130, '3.34%'),
            (47, 'before_gap', 21, 746, '2.82%'), (48, 'after_gap', 16, 746, '2.14%'),
            (49, 'either_side', 33, 1411, '2.34%'), (50, 'head', 18, 740, '2.43%'),
            (51, 'head_at', 18, 744, '2.42%'), (52, 'label', 70, 1199, '5.84%')):
        d = name in deciding
        add(f'{name}_touched', touched, v[f'{name}_touched'], d, line)
        add(f'{name}_slots', slots, v[f'{name}_slots'], d, line)
        add(f'{name}_share', percent, share(f'{name}_touched', f'{name}_slots'), d, line)

    for line, label, affected, original, n, d, percent, decides in (
            (61, 'ab_token', 571, 34190, 'ab_token_affected', 'ab_token_original', '1.67%', False),
            (62, 'line_opening_word', 103, 4023, 'opening_affected', 'opening_original', '2.56%', True),
            (63, 'line_opening_glyph', 30, 4023, 'opening_glyph_affected', 'opening_original', '0.75%', True),
            (64, 'paired_opening_word', 166, 3311, 'pair_affected', 'pair_original', '5.01%', True),
            (65, 'paired_opening_glyph', 49, 3311, 'pair_glyph_affected', 'pair_original', '1.48%', True),
            (66, 't679_seven', 37, 624, 'seven_affected', 'seven_original', '5.93%', False),
            (67, 'readable_label', 59, 1159, 'readable_affected', 'readable_original', '5.09%', True),
            (68, 't409_closer', 13, 1072, 'closer_affected', 'closer_original', '1.21%', True),
            (69, 't294_paragraph', 23, 225, 't294_paragraph_affected', 't294_paragraph_original', '10.22%', False),
            (70, 't294_full', 47, 225, 't294_full_affected', 't294_full_original', '20.89%', False),
            (71, 't294_quire_joins', 6, 17, 't294_full_joins_affected', 't294_full_joins_original', '35.29%', False),
            (72, 't790_pooled', 1029, 17512, 't790_pooled_affected', 't790_pooled_original', '5.88%', False),
            (73, 't790_b', 503, 9425, 't790_b_affected', 't790_b_original', '5.34%', False)):
        add(f'{label}_affected', affected, v[n], decides, line)
        add(f'{label}_original', original, v[d], decides, line)
        add(f'{label}_share', percent, share(n, d), decides, line)

    add('t409_category_changes', 4, v['closer_category'], False, 75)
    add('t409_losses', 9, v['closer_lost'], False, 75)
    add('t409_gains', 8, v['closer_gained'], False, 76)
    add('ab_third_choice_positions', 3, v['ab_third_changed'], False, 77)
    add('ab_third_within_second', 3, v['ab_third_within_second'], False, 77)
    for name, size, line in (('original', 14, 89), ('literal', 13, 89), ('no_arum', 12, 89)):
        add(f'plant_{name}_pairs_touched', size, v[f'plant_{name}_touched'], False, line)
    write(out / 'checks.csv',
          ('name', 'T807', 'recount', 'tolerance', 'deciding', 'pass', 'source', 'ledger'), rows)
    return [r[0] for r in rows if r[5] == 'no']


main()
