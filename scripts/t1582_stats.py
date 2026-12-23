"""Items 6 and 10, bases and plants for the T1582 recount (blind reading)."""
import glob
import math
import os
import random
import re
from bisect import bisect_right
from operator import eq

from t1582_load import DL

OFFSETS = (-2, 0, 2)


def mean(x):
    return sum(x) / len(x)


def sd(x):
    m = mean(x)
    return math.sqrt(sum((v - m) ** 2 for v in x) / (len(x) - 1))


def pct(x, p):
    s = sorted(x)
    k = (len(s) - 1) * p / 100
    f = int(k)
    c = min(f + 1, len(s) - 1)
    return s[f] + (s[c] - s[f]) * (k - f)


def above(lines):
    """For every non-first word with a line above in its paragraph: (line, word, parity, upper line, covering word)."""
    out, prev, par = [], None, 0
    for i, ln in enumerate(lines):
        if prev is None or ln['page'] != prev['page'] or ln['start'] or prev['end']:
            par = 0
        else:
            par += 1
            starts, pos = [], 0
            for w in prev['words']:
                starts.append(pos)
                pos += len(w) + 1
            s = 0
            for j, w in enumerate(ln['words']):
                if j and s < pos - 1:
                    out.append((i, j, par % 2, i - 1, bisect_right(starts, s) - 1))
                s += len(w) + 1
        prev = ln
    return out


def groups(lines, pairs, d):
    g = {}
    for i, j, par, u, k in pairs:
        up = lines[u]['words']
        if not 0 <= k + d < len(up):
            continue
        ln = lines[i]
        key = (ln['page'], min(4, 5 * j // len(ln['words'])), par)
        a, b = g.setdefault(key, ([], []))
        a.append(up[k + d][0])
        b.append(ln['words'][j][0])
    return g


def exact_oe(g):
    obs = exp = 0
    for a, b in g.values():
        obs += sum(map(eq, a, b))
        exp += sum(a.count(c) * b.count(c) for c in set(b)) / len(b)
    return obs / exp


def fast_peak(lines):
    pairs = above(lines)
    oe = {d: exact_oe(groups(lines, pairs, d)) for d in OFFSETS}
    return oe[0] - (oe[-2] + oe[2]) / 2


def measure(lines, perms=1000):
    rng = random.Random(358)
    pairs = above(lines)
    res = {}
    for d in OFFSETS:
        g = list(groups(lines, pairs, d).values())
        n = sum(len(a) for a, _ in g)
        obs = sum(sum(map(eq, a, b)) for a, b in g)
        live = [(a, list(b)) for a, b in g if len(b) > 1]
        fixed = sum(a == b for a, b in (x for x in g if len(x[1]) == 1) for a, b in [(a[0], b[0])])
        sims = []
        for _ in range(perms):
            t = fixed
            for a, b in live:
                rng.shuffle(b)
                t += sum(map(eq, a, b))
            sims.append(t)
        m, s = mean(sims), sd(sims)
        res[d] = dict(n=n, oe=obs / m, z=(obs - m) / s, se=obs / m * s / m / math.sqrt(perms))
    peak = res[0]['oe'] - (res[-2]['oe'] + res[2]['oe']) / 2
    se = math.sqrt(res[0]['se'] ** 2 + (res[-2]['se'] ** 2 + res[2]['se'] ** 2) / 4)
    return dict(n=res[0]['n'], oe0=res[0]['oe'], oe_m2=res[-2]['oe'], oe_p2=res[2]['oe'], z0=res[0]['z'],
                peak=peak, se_peak=se, se_oe0=res[0]['se'], se_m2=res[-2]['se'], se_p2=res[2]['se'])


def copy_lines(lines):
    return [dict(ln, words=list(ln['words'])) for ln in lines]


def shuffled_base(lines, seed):
    rng = random.Random(seed)
    out = copy_lines(lines)
    g = {}
    for ln in out:
        for j in range(1, len(ln['words'])):
            g.setdefault((ln['page'], min(4, 5 * j // len(ln['words']))), []).append((ln, j))
    for slots in g.values():
        ws = [ln['words'][j] for ln, j in slots]
        rng.shuffle(ws)
        for (ln, j), w in zip(slots, ws):
            ln['words'][j] = w
    return out


def plant_echo(lines, frac, seed):
    rng = random.Random(seed)
    out = copy_lines(lines)
    pages = {}
    for i, ln in enumerate(out):
        for j in range(1, len(ln['words'])):
            pages.setdefault(ln['page'], []).append((i, j))
    upper = {(i, j): (u, k) for i, j, _, u, k in above(out)}
    for slots in pages.values():
        for n, (i, j) in enumerate(slots):
            if (i, j) not in upper:
                continue
            u, k = upper[i, j]
            g = out[u]['words'][k][0]
            w = out[i]['words'][j]
            if w[0] == g or rng.random() >= frac:
                continue
            later = [(a, b) for a, b in slots[n + 1:] if out[a]['words'][b][0] == g]
            if later:
                a, b = rng.choice(later)
                out[i]['words'][j], out[a]['words'][b] = out[a]['words'][b], w
    return out


def calibrate(lines, target):
    bases = [shuffled_base(lines, 691000 + i) for i in range(3)]
    f0 = [fast_peak(b) for b in bases]

    def added(f):
        return mean([fast_peak(plant_echo(b, f, 691000 + i)) - f0[i] for i, b in enumerate(bases)])

    lo, hi = 0.0, 1.0
    for _ in range(14):
        mid = (lo + hi) / 2
        if added(mid) < target:
            lo = mid
        else:
            hi = mid
    f = (lo + hi) / 2
    return f, added(f)


def window_values(words, windows=200, size=150):
    rng = random.Random(402)
    out = []
    for _ in range(windows):
        s = rng.randrange(max(1, len(words) - size + 1))
        win = words[s:s + size]
        total, final = {}, {}
        for w in win:
            for c in w:
                total[c] = total.get(c, 0) + 1
            final[w[-1]] = final.get(w[-1], 0) + 1
        out.append(sum(final[w[-1]] / total[w[-1]] for w in win) / len(win))
    return out


def lock(words):
    return mean(window_values(words))


def base10(words, seed):
    rng = random.Random(seed)
    out = []
    for w in words:
        g = list(w)
        rng.shuffle(g)
        out.append(''.join(g))
    return out


def plant10(words, base, q, seed):
    rng = random.Random(seed)
    return [w if rng.random() < q else b for w, b in zip(words, base)]


def calibrate10(words, real):
    bases = [base10(words, 720900 + i) for i in range(5)]
    bv = [lock(b) for b in bases]
    target = (mean(bv) + real) / 2

    def planted(q):
        return [lock(plant10(words, b, q, 721900 + i)) for i, b in enumerate(bases)]

    lo, hi = 0.0, 1.0
    for _ in range(14):
        mid = (lo + hi) / 2
        if mean(planted(mid)) < target:
            lo = mid
        else:
            hi = mid
    q = (lo + hi) / 2
    p = planted(q)
    slope = (mean(planted(min(1, q + .05))) - mean(planted(q - .05))) / .1
    return dict(q=q, planted=mean(p), base=mean(bv), base_sd=sd(bv), target=target,
                se_q=math.sqrt((sd(p) ** 2 + sd(bv) ** 2 / 4) / 5) / slope, planted_sd=sd(p))


def bible(name, n=40000):
    with open(os.path.join(DL, 'bible', name + '.xml'), encoding='utf-8') as fh:
        text = fh.read()
    out = []
    for seg in re.findall(r"<seg[^>]*>(.*?)</seg>", text, re.S):
        out += [w for w in re.findall(r'[^\W\d_]+', seg.lower()) if len(w) >= 2]
        if len(out) >= n:
            break
    return out[:n]
