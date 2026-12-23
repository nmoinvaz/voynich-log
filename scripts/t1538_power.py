"""Usage: t1538_power.py ZL3b OUTDIR

Power and false-alarm rows of T560, standard library only, under the reviewed code's conventions.
reader=logged skips the '/' locus marker as the reviewed regex does; reader=stated keeps it."""
import ctypes
import json
import math
import random
import sys
import time
from bisect import bisect_left, bisect_right
from operator import itemgetter, mul
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t1538_parse as P

READERS = {'logged': '/', 'stated': ''}
AMOUNT = {'none': lambda n: 0.0, '0.5': lambda n: 0.5, '1': lambda n: 1.0, 'step': lambda n: 0.5 * (n - 1)}
TOP6 = ['R2-ALL', 'R1-ALL', 'R4-ALL', 'R3-ALL', 'R4-noP', 'R1-noP']  # the logged screen's top six


def prep(runs):
    """Per run with 3+ readable labels: (n, readable slots, lengths, centred positions x2)."""
    out = []
    for r in runs:
        ix = [i for i, l in enumerate(r) if l['len'] is not None]
        if len(ix) >= 3:
            m = len(ix)
            out.append((len(r), ix, [r[i]['len'] for i in ix], [2 * k - m + 1 for k in range(m)]))
    return out


def pool(prepared, draws, seed):
    """Within-run permutations of the concatenated readable labels, one itemgetter per draw."""
    rnd = random.Random(seed).random
    offs = [k for k, (_, ix, _, _) in enumerate(prepared) for _ in ix]
    idx = range(len(offs))
    out = []
    for _ in range(draws):
        keys = [o + rnd() for o in offs]
        out.append(itemgetter(*sorted(idx, key=keys.__getitem__)))
    return out


def synth(prepared, amount, rnd):
    """One synthetic file as (weights, length ranks): labels shuffled, then early ones trimmed."""
    weights, ranks = [], []
    for n, ix, lens, pos in prepared:
        y = lens[:]
        rnd.shuffle(y)
        a = amount(n)
        if a:
            for k, i in enumerate(ix):
                c = a * (1 - i / (n - 1))
                cut = int(c) + (rnd.random() < c - int(c))
                if cut:
                    y[k] = max(1, y[k] - cut)
        m = len(y)
        s = sorted(y)
        rank = [bisect_left(s, v) + bisect_right(s, v) - m for v in y]
        saa = sum(v * v for v in rank)
        k = m / math.sqrt(saa * sum(v * v for v in pos)) if saa else 0.0
        weights += [k * v for v in pos]
        ranks += rank
    return weights, ranks


def hits_until(weights, ranks, perms, stop):
    """Permutations at least as extreme as observed (two-sided), counted up to `stop`."""
    bar = abs(sum(map(mul, weights, ranks))) - 1e-12 * len(ranks)
    hits = 0
    for perm in perms:
        if abs(sum(map(mul, weights, perm(ranks)))) >= bar:
            hits += 1
            if hits >= stop:
                break
    return hits


def row(prepared, name, files, draws, seed):
    """Share of synthetic files with p < .01 (and p > .2 when unplanted), p = (1 + hits)/(draws + 1)."""
    perms = pool(prepared, draws, seed + '-pool')
    detect = sum((1 + h) / (draws + 1) < .01 for h in range(draws + 1))  # smallest hit count that fails
    high = next(h for h in range(draws + 1) if (1 + h) / (draws + 1) > .2)
    stop = high if name == 'none' else detect
    found = above = 0
    for i in range(files):
        h = hits_until(*synth(prepared, AMOUNT[name], random.Random(f'{seed}-{i}')), perms, stop)
        found += h < detect
        above += h >= high
    res = dict(files=files, draws=draws, hits=found, share=found / files)
    if name == 'none':
        res.update(high_hits=above, high_share=above / files)
    return res


def main(zl, out):
    if sys.platform == 'win32':
        k32 = ctypes.windll.kernel32
        k32.GetCurrentProcess.restype = ctypes.c_void_p
        k32.SetPriorityClass.argtypes = [ctypes.c_void_p, ctypes.c_uint32]
        k32.SetPriorityClass(k32.GetCurrentProcess(), 0x4000)
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    res, start = {}, time.time()

    def run(reader, stage, arm, rows, files, draws):
        for name in rows:
            res.setdefault(reader, {}).setdefault(stage, {}).setdefault(arm, {})[name] = row(
                sel[reader][arm], name, files, draws, f'1538-{reader}-{stage}-{arm}-{name}')
            print(reader, stage, arm, name, res[reader][stage][arm][name]['share'],
                  f'{time.time() - start:.0f}s', file=sys.stderr, flush=True)

    sel = {}
    for reader, skip in READERS.items():
        pages, meta, _, ring_lines = P.load(zl, skip_marks=skip)
        sel[reader] = {a: prep(rs) for a, rs in P.arms(pages, meta, ring_lines).items()
                       if P.arm_row(rs)[1] >= 150}
    for reader in READERS:
        for arm in sel[reader]:
            run(reader, 'screen', arm, ('none', '0.5', 'step'), 150, 1000)
    screen = res['logged']['screen']
    mine = sorted(screen, key=lambda a: -screen[a]['0.5']['share'])[:6]
    for arm in TOP6 + [a for a in mine if a not in TOP6]:
        run('logged', 'full', arm, ('none', '0.5', '1', 'step'), 400, 2000)
    full = res['logged']['full']
    ok = [a for a in full if full[a]['none']['share'] <= .02]
    best = max(ok, key=lambda a: (full[a]['0.5']['share'], sum(len(x[1]) for x in sel['logged'][a])))
    for arm in dict.fromkeys(['R1-ALL', best]):
        run('logged', 'confirm', arm, ('none', '0.5', '1', 'step'), 400, 2000)
    for stage in ('full', 'confirm'):
        run('stated', stage, 'R1-ALL', ('none', '0.5', '1', 'step'), 400, 2000)
    res['choice'] = dict(screen_top6=mine, full_best=best)
    (out / 'power.json').write_text(json.dumps(res, indent=1) + '\n', encoding='utf-8', newline='\n')


if __name__ == '__main__':
    main(*sys.argv[1:])
