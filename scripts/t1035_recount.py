"""Recount label keys and eligible words with an independent IVTFF reader."""
import argparse
import csv
import hashlib
import io
import os
from pathlib import Path
import re
from typing import NamedTuple

OUT = Path(__file__).resolve().parents[1] / 'results' / 't1035'
KINDS = ('duplicate', 'missing', 'unreadable', 'different', 'identical')
UNITS = re.compile(r'c[tkpf]h|[cs]h|[a-z]')
EXCLUDE = {('ZL', 'fRos', 110, '/L0'), ('IT', 'f89v2', 26, '!Lf')}


class Label(NamedTuple):
    stream: str
    pieces: int
    bad: int
    short: int
    words: int
    comma: bool


def read_labels(lines, reader, admit=False, mutate=False):
    by_key, excluded = {}, []
    for line in lines:
        head, sep, text = line.partition('>')
        if not sep or not head.startswith('<f') or ',' not in head:
            continue
        locus, locator = head[1:].split(',', 1)
        if not re.fullmatch(r'[^a-zA-Z0-9]?L\w*', locator):
            continue
        if locator[0] not in 'L@+=*&~/!':
            raise ValueError('Unrecognized label locator ' + locator)
        page, number = locus.rsplit('.', 1)
        key = page, int(number)
        text = re.sub(r'<![^>]*>', '', text.lstrip())
        text = re.sub(r'\[([^]:]*):[^]]*\]', r'\1', text)
        text = re.sub(r'<[^>]*>', '', text.replace('<->', '.'))
        text = text.replace('{', '').replace('}', '')
        parts = [w for w in text.replace(',', '' if mutate else '.').split('.') if w]
        valid = [w for w in parts if re.fullmatch('[a-z]+', w)]
        short = sum(len(UNITS.findall(w)) == 1 for w in valid)
        record = Label(''.join(parts), len(parts), len(parts)-len(valid),
                       short, len(valid)-short, ',' in text)
        full = (reader, *key, locator)
        if locator[0] in '/!':
            if full not in EXCLUDE:
                raise ValueError(full)
            excluded.append((*full, record.pieces, record.words))
            if not admit:
                continue
        by_key.setdefault(key, []).append(record)
    return by_key, excluded


def kind(left, right):
    if max(len(left), len(right)) > 1:
        return 'duplicate'
    if not left or not right:
        return 'missing'
    a, b = left[0].stream, right[0].stream
    if not all(re.fullmatch('[a-z]+', s) for s in (a, b)):
        return 'unreadable'
    return 'identical' if a == b else 'different'


def compare(zl, it, omit_comma=False):
    rows = []
    for key in sorted(zl.keys() | it.keys()):
        a, b = zl.get(key, []), it.get(key, [])
        if omit_comma and any(r.comma for r in a + b):
            continue
        z, i = (sum(r.words for r in group) for group in (a, b))
        raw, bad, short = (sum(getattr(r, col) for r in a) -
                           sum(getattr(r, col) for r in b)
                           for col in ('pieces', 'bad', 'short'))
        if z-i != raw-bad-short:
            raise ValueError(key)
        rows.append((*key, kind(a, b), z, i, z-i, raw, -bad, -short))
    return rows


def table(rows):
    buf = io.StringIO()
    csv.writer(buf, lineterminator='\n').writerows(rows)
    return buf.getvalue().encode()


def toy(mutate=False):
    a = ['<f1r.01,@L0> {aa},[bb:cc]<!note>', '<f1v.1,=L0> abc',
         '<f1r.2,@L0> a?.cth', '<f1r.3,@L0> xy<->zz',
         '<f1r.4,@L0> ch.ab', '<f1r.5,@L0> aa', '<f1r.5,+L0> bb',
         '<f1r.6,@L0> ..', '<fRos.110,/L0> kk', '<f1r.7,@P0> zz']
    b = ['<f1r.1,@L0> aabb', '<f1r.2,@L0> dd.ee', '<f1r.3,@L0> xxxx',
         '<f1r.4,@L0> chab', '<f1r.5,@L0> aa', '<f1r.6,@L0> cc',
         '<f89v2.26,!Lf> ckh']
    z, ze = read_labels(a, 'ZL', mutate=mutate)
    i, ie = read_labels(b, 'IT')
    rows = compare(z, i)
    expected = [('f1r', 1, 'identical', 2, 1), ('f1r', 2, 'unreadable', 0, 2),
                ('f1r', 3, 'different', 2, 1), ('f1r', 4, 'identical', 1, 1),
                ('f1r', 5, 'duplicate', 2, 1), ('f1r', 6, 'unreadable', 0, 1),
                ('f1v', 1, 'missing', 1, 0)]
    tests = {
        'keys and words': [r[:5] for r in rows] == expected,
        'nets': [sum(r[5] for r in rows if r[2] == k) for k in KINDS] == [1, 1, -3, 1, 1],
        'filters': rows[3][6:] == (1, 0, -1) and rows[1][6:] == (0, -1, -1),
        'locators': ze+ie == [('ZL', 'fRos', 110, '/L0', 1, 1), ('IT', 'f89v2', 26, '!Lf', 1, 0)],
        'comma': compare(z, i, True) == rows[1:],
        'reverse': compare(i, z) == [(*r[:3], r[4], r[3], *(-v for v in r[5:])) for r in rows],
        'self': all(not r[5] for x in (z, i) for r in compare(x, x)),
        'order': rows == compare(read_labels(reversed(a), 'ZL')[0], read_labels(reversed(b), 'IT')[0]),
    }
    failed = [name for name, ok in tests.items() if not ok]
    if failed:
        raise SystemExit('Gate failed on ' + ', '.join(failed))
    return table([('check', 'result')] + [(k, 'pass') for k in tests])


def recount():
    checks = [('check', 'expected', 'observed', 'status')]
    outputs = {}
    sources = [('reader', 'file', 'sha256')]
    samples, expanded, skipped = [], [], []
    for reader, name in [('ZL', 'ZL3b-n.txt'), ('IT', 'IT2a-n.txt')]:
        raw = (Path(os.environ['DATA'])/'ivtff'/name).read_bytes()
        sources.append((reader, name, hashlib.sha256(raw).hexdigest()))
        lines = raw.decode('utf-8-sig').splitlines()
        sample, excluded = read_labels(lines, reader)
        if not sample:
            raise SystemExit('No labels found in ' + name)
        samples.append(sample)
        expanded.append(read_labels(lines, reader, admit=True)[0])
        skipped.extend(excluded)
    outputs['inputs.csv'] = table(sources)
    outputs['excluded.csv'] = table([('reader', 'page', 'number', 'locator', 'pieces', 'eligible_if_admitted'),
                                     *skipped])
    if {row[:4] for row in skipped} != EXCLUDE or len(skipped) != len(EXCLUDE):
        raise SystemExit('Unexpected locator inventory')

    main_rows = compare(*samples)
    if compare(*reversed(samples)) != [(*r[:3], r[4], r[3], *(-v for v in r[5:])) for r in main_rows]:
        raise SystemExit('Reader reversal failed')
    for side in samples:
        if any(row[5] for row in compare(side, side)):
            raise SystemExit('Self-copy failed')
    outputs['keys.csv'] = table([('page', 'number', 'class', 'ZL', 'IT', 'net', 'raw',
                                  'rejection_effect', 'length_effect'), *main_rows])
    summary = [('sample', 'class', 'keys', 'ZL', 'IT', 'ZL_gain', 'IT_gain', 'net',
                'raw', 'rejection_effect', 'length_effect')]
    stats = {}
    for name, rows in [('main', main_rows), ('no_comma', compare(*samples, omit_comma=True)),
                       ('extra_locators', compare(*expanded))]:
        for group in (*KINDS, 'total'):
            part = [r for r in rows if group == 'total' or r[2] == group]
            z, i, net, raw, rejected, short = [sum(r[j] for r in part) for j in range(3, 9)]
            positive = sum(max(0, r[5]) for r in part)
            summary.append((name, group, len(part), z, i, positive, positive-net,
                            net, raw, rejected, short))
            if name == 'main':
                stats[group] = (len(part), net)
    outputs['summary.csv'] = table(summary)
    words = [sum(r.words for records in side.values() for r in records) for side in samples]
    if words != [sum(r[j] for r in main_rows) for j in (3, 4)]:
        raise SystemExit('Key sums do not reconcile to input')
    if sum(stats[k][1] for k in KINDS) != words[0] - words[1]:
        raise SystemExit('Class sums do not reconcile to input')

    for label, expected, actual in [
            ('ZL eligible', 1072, words[0]), ('IT eligible', 945, words[1]),
            ('same keys', 645, stats['identical'][0]),
            ('missing or duplicate', 156, stats['missing'][1] + stats['duplicate'][1]),
            ('unreadable', -8, stats['unreadable'][1]), ('different', -5, stats['different'][1]),
            ('identical D', -16, stats['identical'][1])]:
        checks.append((label, expected, actual, 'pass' if expected == actual else 'fail'))
    outputs['checks.csv'] = table(checks)
    return outputs, all(r[-1] == 'pass' for r in checks[1:])


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--mutate', action='store_true')
    p.add_argument('--verify', action='store_true')
    p.add_argument('--gate', action='store_true', help='run only synthetic checks')
    args = p.parse_args()
    gate = toy(args.mutate)
    if args.mutate:
        raise SystemExit('Mutation escaped')
    if (OUT/'gate.csv').read_bytes() != gate:
        raise SystemExit('Gate changed')
    if args.gate:
        print('Toy passed')
        return
    outputs, supported = recount()
    for name, content in outputs.items():
        if args.verify:
            if (OUT/name).read_bytes() != content:
                raise SystemExit('Replay mismatch in ' + name)
        else:
            (OUT/name).write_bytes(content)
    if not supported:
        raise SystemExit('Refuted. See checks.csv and keys.csv')
    print('Supported. All seven checks passed.')


if __name__ == '__main__':
    main()
