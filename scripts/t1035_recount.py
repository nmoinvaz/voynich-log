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
        page, number = locus.rsplit('.', 1)
        key = page, int(number)
        text = re.sub(r'<![^>]*>', '', text.strip())
        text = re.sub(r'\[([^]:]*):[^]]*\]', r'\1', text)
        text = re.sub(r'<[^>]*>', '', text.replace('<->', '.'))
        text = text.replace('{', '').replace('}', '')
        parts = [w for w in text.replace(',', '' if mutate else '.').split('.') if w]
        valid = [w for w in parts if re.fullmatch('[a-z]+', w)]
        short = sum(len(UNITS.findall(w)) == 1 for w in valid)
        record = Label(''.join(parts), len(parts), len(parts)-len(valid),
                       short, len(valid)-short, ',' in text)
        full = (reader, *key, locator)
        if full in EXCLUDE:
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


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--mutate', action='store_true')
    p.add_argument('--verify', action='store_true')
    args = p.parse_args()
    gate = toy(args.mutate)
    if args.mutate:
        raise SystemExit('Mutation escaped')
    if args.verify:
        if (OUT/'gate.csv').read_bytes() != gate:
            raise SystemExit('Gate changed')
    else:
        (OUT/'gate.csv').write_bytes(gate)
    print('Toy passed')


if __name__ == '__main__':
    main()
