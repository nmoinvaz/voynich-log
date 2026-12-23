"""Recount the ZL B checks with explicit word coordinates and independent draws."""
import argparse
import csv
import io
import os
import random
import re
from collections import defaultdict
from pathlib import Path
from statistics import fmean

OUT = Path(__file__).resolve().parents[1] / 'results/t1112'
DRAWS = 999

# Generic seed expansion and raw generator from my T1031.
MASK = (1 << 32) - 1


def stream(seed):
    """PCG64 XSL-RR with a four-word SeedSequence pool for 64-bit integer seeds."""
    a = 0x43b0d7e5

    def absorb(x):
        nonlocal a
        x ^= a
        a = (a * 0x931e8875) & MASK
        x = (a * x) & MASK
        return x ^ (x >> 16)

    pool = [absorb((seed >> shift) & MASK) for shift in (0, 32, 64, 96)]
    for i in range(4):
        for j in range(4):
            if i != j:
                x = (0xca01f9dd * pool[j] - 0x4973f715 * absorb(pool[i])) & MASK
                pool[j] = x ^ (x >> 16)
    b, words = 0x8b51f9dd, []
    for v in pool * 2:
        x = v ^ b
        b = (b * 0x58f38ded) & MASK
        x = (x * b) & MASK
        words.append(x ^ (x >> 16))
    pairs = [lo + (hi << 32) for lo, hi in zip(words[::2], words[1::2])]
    init = pairs[0] << 64 | pairs[1]
    inc = (pairs[2] << 65 | pairs[3] << 1 | 1) % (1 << 128)
    mul = 47026247687942121848144207491837523525
    mask = (1 << 128) - 1
    low = (1 << 64) - 1
    state = ((inc + init) * mul + inc) & mask
    while True:
        state = (state * mul + inc) & mask
        x = (state ^ (state >> 64)) & low
        r = state >> 122
        yield ((x >> r) | (x << (64-r))) & low



def uniforms(arm):
    seed = random.Random(f'825 {arm} ZL B').getrandbits(64)
    return ((x >> 11) / 2**53 for x in stream(seed))


def emit(stem, rows, verify):
    buf = io.StringIO()
    csv.writer(buf, lineterminator='\n').writerows(rows)
    data = buf.getvalue().encode()
    path = OUT / (stem+'.csv')
    if stem == 'toy' and any(not r[-1] for r in rows[1:]):
        raise SystemExit(str([r for r in rows[1:] if not r[-1]]))
    if verify:
        if data != path.read_bytes():
            raise SystemExit('changed '+stem)
    else:
        path.write_bytes(data)
    fails = [r for r in rows[1:] if not r[-1]]
    if fails:
        raise SystemExit(str(fails))


def read(lines):
    page = None
    pages = defaultdict(list)
    for raw in lines:
        key, sep, tail = raw.partition('>')
        if not sep or not key.startswith('<f'):
            continue
        if re.fullmatch(r'<f\w+', key):
            page = key[1:] if '$L=B' in tail.partition('>')[0] else None
            continue
        if not page or not re.fullmatch(r'<'+page+r'\.\w+,[@+*=&~/!]P\w?', key):
            continue
        content = re.sub('<!.*?>', '', tail)
        gap = '<->' in content or '<~>' in content
        text = re.sub('<[^>]*>', lambda m: ' ' if m[0] in ('<->','<~>') else '', content)
        text = re.sub(r'\[([^]:]*):[^]]*\]', lambda m: m[1] or '?', text)
        slots = []
        col = 0
        for token in re.findall(r'[^.,\s]+', text):
            plain = token.translate(str.maketrans('', '', "{}'")) or '?'
            width = len(re.findall(r'@[0-9]+;|c[tkpf]h|[cs]h|.', plain))
            slots.append((col, None if '?' in plain else width))
            col += width + 1
        if slots:
            pages[page].append((slots, gap, '<%>' in content, '<$>' in content))
    return pages


def prepare(pages):
    values, positions, cells = [], defaultdict(list), defaultdict(list)
    pairs = []
    for page, lines in pages.items():
        free, inside = [], {}
        start = len(values)
        for j, (slots, gap, head, end) in enumerate(lines):
            inside[j] = []
            if not gap:
                free.append(j)
            for k, (col, width) in enumerate(slots):
                idx = len(values)
                values.append(width)
                if width is None:
                    continue
                role = 0 if not k else -1 if k == len(slots)-1 else k
                positions[role].append(idx)
                cells[page, role].append(idx)
                if role > 0:
                    inside[j].append((col, idx))
        good = [v for v in values[start:] if v is not None]
        if not good:
            continue
        avg = fmean(good)
        for i in range(start, len(values)):
            if values[i] is not None:
                values[i] -= avg
        if len(free) >= 3:
            for j in free:
                if j-1 in free and inside[j] and not lines[j][2] and not lines[j-1][3]:
                    pairs.append((inside[j], inside[j-1],
                                  [inside[k] for k in free if k not in (j-1,j)]))
    for ids in positions.values():
        offset = fmean(values[i] for i in ids)
        for i in ids:
            values[i] -= offset
    var = fmean(values[i]**2 for k, ids in positions.items() if k > 0 for i in ids)
    return values, var, list(cells.values()), pairs


def contrast(lo, up, x, radius=2):
    total, used = 0., []
    for col, i in lo:
        near, far = [], []
        for other, j in up:
            distance = abs(other-col)
            if distance <= radius:
                near.append(x[j])
            elif distance >= 10:
                far.append(x[j])
        if near and far:
            total += x[i]*(fmean(near)-fmean(far))
            used.append(i)
    return total, used


def left(indices, x):
    return fmean(x[i]*x[i-1] for i in indices)


def excess(real, draws, scale):
    return ((real-fmean(draws))/scale,
            (1+sum(v >= real-1e-12 for v in draws))/(1+len(draws)))


def toy(mutate):
    checks = [('check', 'expected', 'actual', 'pass')]

    def check(key, target, got):
        checks.append((key, target, got, target == got))

    rows = read(['<f1v> <! $L=B>', '<f1v.1,@P0> cth,sh.ch.{ckh}.[cph:y].cfh.@12;.a?.b',
                 '<f1v.2,+P0> a<->b', '<f1v.3,+P0> a<~>b', '<f1v.4,+L0> yy'])
    check('coordinates', [(2*i,1) for i in range(7)]+[(14,None),(17,1)], rows['f1v'][0][0])
    check('gap flags', [False,True,True], [v[1] for v in rows['f1v']])
    base = ['<f1v> <! $L=B>'] + [f'<f1v.{i},+P0> a.{s}.aaa'
                                   for i,s in enumerate(['aa','aaaa','aaaa<$>','aa','<%>aa',
                                                         'aa<~>','aa','a<->a','aa'])]
    check('eligible edges', 2, len(prepare(read(base))[3]))
    x, var, _, _ = prepare(read(base[:3]))
    check('residuals', [0,-1,0,0,1,0], x)
    check('mean square', 1., var)
    score, used = contrast([(12,0)], [(10,1),(22,2),(9,3),(21,4)], [2,3,-1,8,10], 1 if mutate else 2)
    check('inclusive boundaries', (8,[0]), (score,used))
    z = [1,1,-1,-1]
    check('left plant', (2.,.01), excess(left([1,3],z), [left([1,3],[1,-1,1,-1])]*99, 1))
    lower = [(2,1),(13,3)]
    high = [(2,0),(13,2)]
    rev = [(2,2),(13,0)]
    check('vertical plant', (4.,.01), excess(contrast(lower,high,z)[0]/2,
                                              [contrast(lower,rev,z)[0]/2]*99, 1))
    for seed, expected in [(0,0xa30febcfd9c2825f), (0xdeadbeaf,0x60d24054e17a0698)]:
        check('raw draw '+str(seed), hex(expected), hex(next(stream(seed))))
    return checks


def run(verify):
    path = Path(os.environ['DATA']) / 'ivtff/ZL3b-n.txt'
    pages = read(path.read_text(encoding='latin1').splitlines())
    x, var, cells, pairs = prepare(pages)
    real = [contrast(lo, up, x) for lo, up, _ in pairs]
    indices = [i for _, used in real for i in used]
    earlier = [i for i in indices if x[i-1] is not None]
    rows = [('check', 'target', 'actual', 'tolerance', 'pass')]

    def compare(name, goal, value, tolerance):
        rows.append((name, goal, value, tolerance, abs(value-goal) <= tolerance))

    compare('lower words', 10237, len(indices), 0)
    draws = uniforms('neighbor')
    controls = []
    for _ in range(DRAWS):
        jitter = [next(draws) if v is not None else None for v in x]
        shuffled = x[:]
        for cell in cells:
            for target, source in zip(sorted(cell, key=jitter.__getitem__), cell):
                shuffled[target] = x[source]
        controls.append(left(earlier, shuffled))
    observed = left(earlier, x)
    tie, p = excess(observed, controls, var)
    compare('left', .124, tie, .0005)
    compare('left p', .001, p, .0005)
    ok = tie >= .06 and p <= .05
    compare('left prerequisite', True, ok, 0)
    if not ok:
        emit('checks', rows, verify)
        return
    pool = []
    for lo, _, others in pairs:
        pool.append([(s, len(words)) for s, words in
                     (contrast(lo, alt, x) for alt in others)])
    draws = uniforms('exchange')
    nulls = []
    for _ in range(DRAWS):
        score, n = 0., 0
        for choices in pool:
            add, count = choices[int(next(draws)*len(choices))]
            score += add
            n += count
        nulls.append(score/n/var)
    raw = sum(s for s, _ in real)/len(indices)/var
    w, tail = excess(raw, nulls, 1.)
    compare('W', -.005, w, .0005)
    compare('W p', .68, tail, .005)
    compare('refuted by original rule', True, w < .025 and tail > .05, 0)
    print('pages lines left pairs variance', len(pages), len(pairs), len(earlier), var)
    print('raw and null means', observed/var, fmean(controls)/var, raw, fmean(nulls))
    emit('checks', rows, verify)
    print('supported')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--toy', action='store_true')
    parser.add_argument('--mutate', action='store_true')
    parser.add_argument('--verify', action='store_true')
    args = parser.parse_args()
    emit('toy', toy(args.mutate), args.verify or not args.toy)
    if not args.toy:
        run(args.verify)
