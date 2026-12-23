#!/usr/bin/env python3
"""Recount how many word and label slots ZL3b's other bracketed readings touch.

Usage: t1288_recount.py IVTFF_FILE OUT_DIR [--convention]
"""
import collections
import csv
import hashlib
import pathlib
import re
import sys

UNIT = re.compile(r'@\d+;|cth|ckh|cph|cfh|ch|sh|.')
GROUP = re.compile(r'\[([^\[\]]*)\]')
CLOSERS = set('ynrlmsg')


def load(path):
    pages, loci, meta, order = {}, [], {}, []
    for number, raw in enumerate(path.read_text(encoding='latin-1').splitlines(), 1):
        head = re.match(r'<(f[^.>]+)>\s*<!(.*)>', raw)
        if head:
            meta = dict(re.findall(r'\$(\w)=(\w+)', head[2]))
            pages[head[1]] = meta
            order.append(head[1])
            continue
        match = re.match(r'<(f[^.>]+)\.(\w+),(.)(\w)(\w)>\s*(.*)', raw)
        if match:
            page, num, flag, kind, sub, body = match.groups()
            loci.append(dict(line=number, page=page, num=num, flag=flag, kind=kind,
                             body=body, locus=f'{page}.{num}',
                             start='<%>' in body, end='<$>' in body,
                             lang=pages[page].get('L'), quire=pages[page].get('Q')))
    return order, pages, loci


def parse(body, flip=None):
    """Return the slots, the slots each group touches, and whether a gap precedes each slot."""
    text = re.sub(r'<![^>]*>|<%>|<\$>|<@[^>]*>', '', body)
    text = re.sub(r'<->|<~>', '|', text)
    out, spans, count, last = [], [], 0, 0
    for index, match in enumerate(GROUP.finditer(text)):
        choices = match[1].split(':')
        choice = choices[flip[1]] if flip and flip[0] == index else choices[0]
        prefix = text[last:match.start()]
        out.append(prefix)
        count += len(prefix)
        spans.append((count, count + len(choice), len(choices)))
        out.append(choice)
        count += len(choice)
        last = match.end()
    out.append(text[last:])
    joined = ''.join(out)
    slots, ranges, gaps, gap = [], [], [], False
    for match in re.finditer(r'[^.,|]+|\|', joined):
        if match[0] == '|':
            gap = True
            continue
        word = re.sub(r'[{}\s]', '', match[0])
        if word:
            slots.append(word)
            ranges.append(match.span())
            gaps.append(gap)
            gap = False
    groups = []
    for start, stop, size in spans:
        hit = [i for i, (a, b) in enumerate(ranges) if start < b and a < max(stop, start + 1)]
        groups.append((hit, size))
    return slots, groups, gaps


def first_unit(word):
    return UNIT.findall(word)[0] if word else None


def closer(word):
    """None when not eligible, else class membership."""
    units = UNIT.findall(word)
    if '?' in word or len(units) < 2:
        return None
    return units[-1] in CLOSERS


def main():
    source, out = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    order, pages, loci = load(source)
    for row in loci:
        row['slots'], row['groups'], row['gaps'] = parse(row['body'])
        row['flips'] = []
        for index, (_, size) in enumerate(row['groups']):
            for branch in range(1, size):
                slots, groups, _ = parse(row['body'], (index, branch))
                row['flips'].append((index, branch, slots, groups))

    values = {}
    cases = []

    def record(name, value, keys=()):
        values[name] = value
        cases.extend((name, key) for key in sorted(keys))

    record('loci_in_file', len(loci))
    record('group_loci', sum(bool(r['groups']) for r in loci))
    record('groups', sum(len(r['groups']) for r in loci))
    record('groups_two', sum(s == 2 for r in loci for _, s in r['groups']))
    record('groups_three', sum(s == 3 for r in loci for _, s in r['groups']))
    record('single_changes', sum(len(r['flips']) for r in loci))
    narrow = [r for r in loci if re.search(r'\[[a-z]*:', r['body'])]
    record('narrow_loci', len(narrow))

    positions = collections.defaultdict(lambda: [0, 0, []])

    def add(name, row, i, hit):
        entry = positions[name]
        entry[1] += 1
        if i in hit:
            entry[0] += 1
            entry[2].append(f"{row['locus']}#{i + 1}:L{row['line']}")

    for row in loci:
        hit = {i for slots, _ in row['groups'] for i in slots}
        n = len(row['slots'])
        for i in range(n):
            add('all', row, i, hit)
            if row['kind'] == 'L':
                add('label', row, i, hit)
            if row['kind'] != 'P':
                continue
            add('paragraph', row, i, hit)
            if i == 0:
                add('line_first', row, i, hit)
            if i == n - 1:
                add('line_last', row, i, hit)
            before = i + 1 < n and row['gaps'][i + 1]
            if before:
                add('before_gap', row, i, hit)
            if row['gaps'][i] and i:
                add('after_gap', row, i, hit)
            if before or (row['gaps'][i] and i):
                add('either_side', row, i, hit)
            if i == 0 and row['start']:
                add('head', row, i, hit)
            if i == 0 and (row['start'] or row['flag'] == '@'):
                add('head_at', row, i, hit)
    for name, (touched, total, keys) in positions.items():
        record(f'{name}_touched', touched, keys)
        record(f'{name}_slots', total)

    # opening words and pairs
    frame = [r for r in loci if r['kind'] == 'P' and r['lang'] in ('A', 'B') and r['slots']]
    record('ab_token_slots', sum(len(r['slots']) for r in frame))
    changed = []
    for row in frame:
        keys = set()
        for index, _, slots, _ in row['flips']:
            for i in row['groups'][index][0]:
                if len(slots) != len(row['slots']) or slots[i] != row['slots'][i]:
                    keys.add(i)
        changed += [f"{row['locus']}#{i + 1}" for i in keys]
    record('ab_token_affected', len(changed), changed)

    def opener(row, glyph):
        view = first_unit if glyph else (lambda w: w)
        base = view(row['slots'][0])
        return any(not s or view(s[0]) != base for _, _, s, _ in row['flips'])

    paragraphs, current, page = [], [], None
    for row in [r for r in loci if r['kind'] == 'P']:
        if current and (row['start'] or row['page'] != page):
            paragraphs.append(current)
            current = []
        page = row['page']
        current.append(row)
        if row['end']:
            paragraphs.append(current)
            current = []
    if current:
        paragraphs.append(current)
    pairs = [(a, b) for p in paragraphs for a, b in zip(p, p[1:])
             if a['lang'] in ('A', 'B') and a['slots'] and b['slots']]
    record('opening_lines', len(frame))
    record('opening_pairs', len(pairs))
    for label, glyph in (('word', False), ('glyph', True)):
        hit = {r['locus'] for r in frame if opener(r, glyph)}
        record(f'opening_{label}_affected', len(hit), hit)
        pair_hit = [f"{a['locus']}+{b['locus']}" for a, b in pairs
                    if a['locus'] in hit or b['locus'] in hit]
        record(f'pair_{label}_affected', len(pair_hit), pair_hit)

    # labels
    readable, spelled = 0, []
    eligible, closers, gains = 0, [], []
    lost = changed_class = 0
    for row in loci:
        if row['kind'] != 'L':
            continue
        for i, word in enumerate(row['slots']):
            key = f"{row['locus']}#{i + 1}:L{row['line']}"
            others = []
            for index, _, slots, _ in row['flips']:
                if i in row['groups'][index][0]:
                    others.append(slots[i] if len(slots) == len(row['slots']) else '')
            if '?' not in word:
                readable += 1
                if any(o != word for o in others):
                    spelled.append(key)
            if row['flag'] == '/' and row['page'] == 'fRos':
                continue
            base = closer(word)
            new = [closer(o) for o in others]
            if base is None:
                if any(c is not None for c in new):
                    gains.append(key)
                continue
            eligible += 1
            if None in new:
                lost += 1
                closers.append(key)
            elif any(c != base for c in new):
                changed_class += 1
                closers.append(key)
    record('readable_labels', readable)
    record('readable_labels_affected', len(spelled), spelled)
    record('closer_eligible', eligible)
    record('closer_affected', len(closers), closers)
    record('closer_lost', lost)
    record('closer_changed', changed_class)
    record('closer_gained', len(gains), gains)

    # page transitions
    def side(words):
        return tuple(w for w in words if len(UNIT.findall(w)) >= 4 and '?' not in w)

    by_page = collections.defaultdict(list)
    for row in loci:
        by_page[row['page']].append(row)

    def sides(page, flipped, labels, head):
        def words(row):
            return flipped[1] if flipped and flipped[0] is row else row['slots']
        para = [r for r in by_page[page] if r['kind'] == 'P']
        if head:
            return side([w for r in para for w in words(r)][:3])
        foot = list(words(para[-1])[-3:]) if para else []
        if labels:
            foot += [w for r in by_page[page] if r['kind'] == 'L' for w in words(r)]
        return side(foot)

    text_pages = [p for p in order if by_page[p]]
    record('text_pages', len(text_pages))
    for name, labels in (('t294_paragraph', False), ('t294_full', True)):
        total, hit, joins, join_hit = 0, [], 0, []
        for left, right in zip(text_pages, text_pages[1:]):
            total += 1
            join = pages[left].get('Q') != pages[right].get('Q')
            joins += join
            touched = False
            for page, head, use in ((left, False, labels), (right, True, False)):
                base = sides(page, None, use, head)
                for row in by_page[page]:
                    for _, _, slots, _ in row['flips']:
                        if base and sides(page, (row, slots), use, head) != base:
                            touched = True
            if touched:
                hit.append(f'{left}>{right}')
                if join:
                    join_hit.append(f'{left}>{right}')
        record(f'{name}_transitions', total)
        record(f'{name}_affected', len(hit), hit)
        record(f'{name}_joins', joins)
        record(f'{name}_joins_affected', len(join_hit), join_hit)

    # three-word windows
    for name, langs in (('t790_pooled', ('A', 'B')), ('t790_b', ('B',))):
        total, hit = 0, []
        for row in frame:
            if row['lang'] not in langs or row['quire'] == 'T':
                continue
            base = row['slots']
            for i in range(len(base) - 2):
                total += 1
                if any(s[i:i + 3] != base[i:i + 3] for _, _, s, _ in row['flips']):
                    hit.append(f"{row['locus']}#{i + 1}")
        record(f'{name}_windows', total)
        record(f'{name}_affected', len(hit), hit)

    with open(out / 'values.csv', 'w', newline='') as f:
        writer = csv.writer(f, lineterminator='\n')
        writer.writerow(('name', 'value'))
        writer.writerows(values.items())
    with open(out / 'cases.csv', 'w', newline='') as f:
        writer = csv.writer(f, lineterminator='\n')
        writer.writerow(('name', 'key'))
        writer.writerows(cases)
    print('sha256', hashlib.sha256(source.read_bytes()).hexdigest())
    for name, value in values.items():
        print(name, value)


main()
