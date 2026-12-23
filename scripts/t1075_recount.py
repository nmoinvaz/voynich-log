"""Recount pooled ring-start controls without retaining real ring outcomes."""
import argparse
from collections import defaultdict
import csv
from fractions import Fraction
import io
import os
from pathlib import Path
from random import Random
import re

OUT = Path(__file__).resolve().parents[1]/'results'/'t1075'
LOCUS = re.compile(r'<(f\d+[rv]\d?)\.\d+[a-z]?,([@+*=~&]?)([PRC])\w>\s*(.*)')
PLAIN = re.compile('[a-z]+')
OPENERS = ('y', 't', 'ch')


def margins(lines, mutate=False):
    # Per page keep ring count, line count and hits, later count and hits.
    pages = defaultdict(lambda: [0]*5)
    for line in lines:
        m = LOCUS.match(line)
        if not m:
            continue
        page, marker, kind, raw = m.groups()
        if mutate and marker == '+' and kind == 'C':
            continue
        text = re.sub(r'\[([^]]*)\]', lambda v: v[1].partition(':')[0], raw)
        text = re.sub('<[^>]*>', '', text.replace('<->', '.'))
        text = re.sub(r'\{([^}]*)\}', r'\1', text)
        parts = [s for s in re.split('[.,]', text) if s]
        if not parts:
            continue
        counts = pages[page]
        if PLAIN.fullmatch(parts[0]):
            if kind in 'RC':
                counts[0] += 1
            elif marker != '@' and '<%>' not in raw:
                counts[1] += 1
                counts[2] += parts[0].startswith(OPENERS)
        for s in parts[1:]:
            if PLAIN.fullmatch(s):
                counts[3] += 1
                counts[4] += s.startswith(OPENERS)
    return dict(sorted(pages.items()))


def terms(a, n, b, m):
    return a*(m-b)/(n+m), (n-a)*b/(n+m)


def odds(rows):
    top, bottom = map(sum, zip(*rows))
    return top/bottom if bottom else None


MASK32, MASK64, MASK128 = (2**n - 1 for n in (32, 64, 128))
MULT = 0x2360ED051FC65DA44385DF649FCCF645


def seed_pair(seed):
    """Expand a 64-bit integer using the four-word SeedSequence pool."""
    def fold(x):
        x &= MASK32
        return x ^ (x >> 16)

    factor = 0x43B0D7E5

    def stir(x):
        nonlocal factor
        value = x ^ factor
        factor = (factor * 0x931E8875) & MASK32
        return fold(value * factor)

    pool = [stir((seed >> shift) & MASK32) for shift in range(0, 128, 32)]
    for src in range(4):
        for dst in range(4):
            if dst != src:
                pool[dst] = fold(0xCA01F9DD*pool[dst] - 0x4973F715*stir(pool[src]))
    factor = 0x8B51F9DD
    blocks = []
    for x in pool * 2:
        y = factor ^ x
        factor = (factor * 0x58F38DED) & MASK32
        blocks.append(fold(y * factor))
    return [sum(v << shift for v, shift in zip(words, (64, 96, 0, 32)))
            for words in (blocks[:4], blocks[4:])]


def stream(seed):
    a, b = seed_pair(seed)
    inc = ((b << 1) + 1) & MASK128
    state = ((a + inc) * MULT + inc) & MASK128
    while True:
        state = (state * MULT + inc) & MASK128
        value = (state ^ (state >> 64)) & MASK64
        rot = state >> 122
        yield ((value >> rot) | (value << (64-rot))) & MASK64


def words32(seed):
    for v in stream(seed):
        yield v & MASK32
        yield v >> 32


def index(draws, bound):
    if bound == 1:
        return 0
    while True:
        product = bound*next(draws)
        if product & MASK32 >= (1 << 32) % bound:
            return product >> 32


def toy(mutate):
    example = """<f1r.1,@P0> y.aa
<f1r.2,+P0> chy,x
<f1r.3,+P0> <%>to.cho
<f1r.4,@Ri> ok.[to:aa]
<f1r.5,+Cc> yz<->?
<f1r.6,@Ro> ?.to
<f1r.7,@L0> y.y
<f2v.1,@Ro> ok.aa""".splitlines()
    a = margins(example, mutate)
    b = margins([s.replace('yz', 'oo').replace('ok.', 'ch.') for s in example], mutate)
    # Page contributions 3/4 and 1/4, then 1/3 and 1/3.
    paired = [terms(*map(Fraction, row)) for row in [(3, 4, 2, 4), (1, 2, 2, 4)]]
    tests = {
        'ring and continuation': a['f1r'][0] == 2 and a['f2v'][0] == 1,
        'line start filter': a['f1r'][1:3] == [1, 1],
        'later readable words': a['f1r'][3:] == [5, 3],
        'blind to ring opening': a == b,
        'exact odds': odds(paired) == Fraction(13, 7),
        'stream': next(stream(42)) == 14276969152011380360,
    }
    failed = [k for k, ok in tests.items() if not ok]
    if failed:
        raise SystemExit('Toy failed: '+str(failed))
    return [('check', 'status')] + [(k, 'pass') for k in tests]


def emit(name, rows, verify):
    buf = io.StringIO()
    csv.writer(buf, lineterminator='\n').writerows(rows)
    data = buf.getvalue().encode()
    path = OUT/(name+'.csv')
    if verify:
        if path.read_bytes() != data:
            raise SystemExit('Mismatch in '+name)
    else:
        path.write_bytes(data)


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--verify', action='store_true')
    p.add_argument('--mutate', action='store_true')
    opts = p.parse_args()
    emit('toy', toy(opts.mutate), opts.verify)
    print("Toy passed")
