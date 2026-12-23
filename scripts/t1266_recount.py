"""T1266: recount of T677's opening pairs.
Usage: t1266_recount.py exact|draws REPO DL SRC LOG OUTDIR

exact writes exact.json: the opening pairs, their exact tests and the same-opening ratios.
draws writes draws.json: the power gate and the unplanted shuffles, with this script's own seeds."""
import json
import random
import sys
from collections import Counter
from fractions import Fraction
from functools import lru_cache
from itertools import permutations
from math import comb, sqrt
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t1266_texts as texts

PLANTS = 100      # planted draws per eligible pair
SHUFFLES = 1000   # unplanted shuffles per row
CODES = texts.CODES + texts.OTHER
SIZE = len(CODES)
CONTROL, ALIKE = 'Voynich ZL3b', 'Voynich ZL3b, panel classes'


def lower_priority():
    if sys.platform == 'win32':
        import ctypes
        k = ctypes.windll.kernel32
        k.GetCurrentProcess.restype = ctypes.c_void_p
        k.SetPriorityClass.argtypes = [ctypes.c_void_p, ctypes.c_uint32]
        if not k.SetPriorityClass(k.GetCurrentProcess(), 0x4000):
            raise OSError('could not lower the priority')


# ---------- one paragraph: types 0 = above, 1 = below, 2 = other; middle lines permuted ----------

@lru_cache(maxsize=None)
def walk(a, b, o, prev, right):
    """Ways to order the rest, by the number of above->below adjacencies from prev to right."""
    if not (a or b or o):
        return (0, 1) if prev == 0 and right == 1 else (1,)
    out = []
    for t, have in enumerate((a, b, o)):
        if not have:
            continue
        sub = walk(a - (t == 0), b - (t == 1), o - (t == 2), t, right)
        shift = 1 if prev == 0 and t == 1 else 0
        if len(out) < len(sub) + shift:
            out.extend([0] * (len(sub) + shift - len(out)))
        for i, n in enumerate(sub):
            out[i + shift] += n
    return tuple(out)


@lru_cache(maxsize=None)
def walk_both(a, b, o, prev, right):
    """The same orders by (above->below, below->above)."""
    def edge(x, y):
        return (x == 0 and y == 1, x == 1 and y == 0)
    if not (a or b or o):
        f, r = edge(prev, right)
        return {(int(f), int(r)): 1}
    out = Counter()
    for t, have in enumerate((a, b, o)):
        if have:
            f, r = edge(prev, t)
            for (i, j), n in walk_both(a - (t == 0), b - (t == 1), o - (t == 2), t, right).items():
                out[i + f, j + r] += n
    return dict(out)


def shape(p, a, b):
    """(fixed above->below count, walk arguments or None) for one coded paragraph."""
    if len(p) < 5:
        return sum(x == a and y == b for x, y in zip(p, p[1:])), None
    kind = lambda c: 0 if c == a else 1 if c == b else 2
    middle = p[2:-1]
    na, nb = middle.count(a), middle.count(b)
    return int(p[0] == a and p[1] == b), (na, nb, len(middle) - na - nb, kind(p[1]), kind(p[-1]))


def expected(paragraphs, a, b):
    whole, parts = 0, Counter()
    for p in paragraphs:
        if len(p) < 5:
            whole += sum(x == a and y == b for x, y in zip(p, p[1:]))
            continue
        middle = p[2:-1]
        n = len(middle)
        na, nb = middle.count(a), middle.count(b)
        whole += p[0] == a and p[1] == b
        parts[n] += (p[1] == a) * nb + (p[-1] == b) * na + na * nb
    return whole + sum(Fraction(v, n) for n, v in parts.items())


def convolve(x, y, cap):
    """Coefficients up to cap; higher ones never feed lower ones."""
    out = [0] * min(len(x) + len(y) - 1, cap + 1)
    for j, v in enumerate(y):
        if v:
            for i in range(min(len(x), len(out) - j)):
                out[i + j] += x[i] * v
    return out


class Null:
    """Exact null distribution of one pair's count, held up to cap."""

    def __init__(self, paragraphs, a, b, mean, observed=0):
        self.cap = max(int(3 * mean) + 30, observed)
        shift, total, dist = 0, 1, [1]
        for p in paragraphs:
            fixed, args = shape(p, a, b)
            shift += fixed
            if args is not None:
                one = walk(*args)
                total *= sum(one)
                if len(one) > 1:
                    dist = convolve(dist, one, self.cap)
                elif one[0] != 1:
                    dist = [n * one[0] for n in dist]
        dist = ([0] * shift + dist)[:self.cap + 1]
        self.total = total
        cum, run = [], 0
        for n in dist:
            run += n
            cum.append(run)
        self.cum = cum

    def counts(self, k):
        """Orders with at least k and with at most k."""
        below = self.cum[min(k - 1, len(self.cum) - 1)] if k > 0 else 0
        return self.total - below, self.cum[min(k, len(self.cum) - 1)]

    def two_sided_count(self, k):
        return min(self.total, 2 * min(self.counts(k)))

    def rank(self, k, m):
        """Smallest BH rank at which this count passes at .05 among m tests."""
        return max(1, -(-20 * m * self.two_sided_count(k) // self.total))


def bh_cut(ranks):
    """Largest rank K with at least K values needing rank K or less."""
    seen = [0] * (len(ranks) + 1)
    for r in ranks:
        if r <= len(ranks):
            seen[r] += 1
    run = cut = 0
    for k in range(1, len(ranks) + 1):
        run += seen[k]
        if run >= k:
            cut = k
    return cut


def bh_adjusted(ps):
    order = sorted(range(len(ps)), key=lambda i: ps[i])
    out, best = [Fraction(1)] * len(ps), Fraction(1)
    for rank in range(len(ps), 0, -1):
        i = order[rank - 1]
        best = min(best, ps[i] * len(ps) / rank)
        out[i] = best
    return out


def orientation_upper(paragraphs, a, b, observed):
    """P(above->below >= observed) with each paragraph's total in both directions held."""
    total, dist = 1, [1]
    for p in paragraphs:
        if a not in p or b not in p:
            continue
        both = sum((x, y) in ((a, b), (b, a)) for x, y in zip(p, p[1:]))
        if len(p) < 5:
            one = {sum(x == a and y == b for x, y in zip(p, p[1:])): 1}
        else:
            fixed, args = shape(p, a, b)
            head = (fixed, int(p[0] == b and p[1] == a))
            one = {f + head[0]: n for (f, r), n in walk_both(*args).items() if f + head[0] + r + head[1] == both}
        total *= sum(one.values())
        vector = [0] * (max(one) + 1)
        for f, n in one.items():
            vector[f] = n
        dist = convolve(dist, vector, observed)
    return Fraction(total - sum(dist[:observed]), total)


def eligible(paragraphs):
    means = {(a, b): expected(paragraphs, a, b) for a, b in permutations(CODES, 2)}
    return [k for k, v in means.items() if v >= 5], means


def seen_pairs(paragraphs):
    return Counter(e for p in paragraphs for e in zip(p, p[1:]))


def score(classes, paragraphs, pairs):
    names = dict(zip(texts.CODES, classes))
    label = lambda c: names.get(c, 'other')
    seen = seen_pairs(paragraphs)
    means = {k: expected(paragraphs, *k) for k in pairs}
    ps, nulls = [], {}
    for k in pairs:
        nulls[k] = Null(paragraphs, *k, means[k], seen[k])
        ps.append(Fraction(nulls[k].two_sided_count(seen[k]), nulls[k].total))
    adjusted = bh_adjusted(ps)
    hits = {k for k, q in zip(pairs, adjusted) if q <= Fraction(1, 20)}
    cut = bh_cut([nulls[k].rank(seen[k], len(pairs)) for k in pairs])
    if hits != {k for k in pairs if nulls[k].rank(seen[k], len(pairs)) <= cut}:
        raise ValueError('the two BH forms differ')
    p_of = dict(zip(pairs, ps))
    excess = {k for k in hits if seen[k] > means[k]}
    hidden = {}
    for a, b in hits:
        if seen[a, b] >= means[a, b]:
            continue
        stronger = [(p_of[h], h) for h in excess if (h[0] == a or h[1] == b) and p_of[h] < p_of[a, b]]
        if stronger:
            hidden[a, b] = min(stronger)[1]
    rows = []
    for k, q in zip(pairs, adjusted):
        n, e, null = seen[k], means[k], nulls[k]
        up, low = null.counts(n)
        rows.append(dict(above=label(k[0]), below=label(k[1]), observed=n, expected=f'{float(e):.6f}',
                         ratio=f'{float(n / e):.4f}' if e else '—', upper=up / null.total,
                         lower=low / null.total, two=float(p_of[k]), bh=float(q), **{'pass': k in hits},
                         orientation=float(orientation_upper(paragraphs, *k, n)),
                         displaced='→'.join(map(label, hidden[k])) if k in hidden else '—'))
    return dict(eligible=len(pairs), excess=len(excess),
                short=sum(k not in excess and k not in hidden for k in hits),
                displaced=len(hidden), pairs=rows)


# ---------- draws ----------

class Text:
    """Coded paragraphs split into the fixed adjacencies and the lines that move."""

    def __init__(self, paragraphs):
        self.base = [0] * (SIZE * SIZE)
        self.moving = []
        for p in paragraphs:
            q = [CODES.index(c) for c in p]
            if len(q) < 5:
                for x, y in zip(q, q[1:]):
                    self.base[x * SIZE + y] += 1
                continue
            self.base[q[0] * SIZE + q[1]] += 1
            self.moving.append((q[1], q[2:-1], q[-1]))

    def shuffled_counts(self, rand, planted=None):
        out = self.base.copy()
        key = lambda _: rand()
        for i, (left, middle, right) in enumerate(self.moving):
            order = planted[i] if planted and i in planted else None
            if order is None:
                order = sorted(middle, key=key)
            prev = left
            for c in order:
                out[prev * SIZE + c] += 1
                prev = c
            out[prev * SIZE + right] += 1
        return out


class Plant:
    """Uniform orders of the middle lines, given that one pair occurs exactly goal times."""

    def __init__(self, text, pair, goal):
        x, y = (CODES.index(c) for c in pair)
        self.x, self.y = x, y
        need = goal - text.base[x * SIZE + y]
        self.free = []
        for i, (left, middle, right) in enumerate(text.moving):
            kind = lambda c: 0 if c == x else 1 if c == y else 2
            na, nb = middle.count(x), middle.count(y)
            args = (na, nb, len(middle) - na - nb, kind(left), kind(right))
            dist = walk(*args)
            support = [k for k, n in enumerate(dist) if n]
            if len(support) == 1:
                need -= support[0]
                continue
            total = sum(dist)
            self.free.append((i, args, [n / total for n in dist]))
        self.need = need
        self.tail = [None] * (len(self.free) + 1)
        self.tail[-1] = [1.0] + [0.0] * need
        for j in range(len(self.free) - 1, -1, -1):
            after, probs, row = self.tail[j + 1], self.free[j][2], [0.0] * (need + 1)
            for k, pr in enumerate(probs[:need + 1]):
                if pr:
                    for r in range(k, need + 1):
                        row[r] += pr * after[r - k]
            self.tail[j] = row
        if need < 0 or not self.tail[0][need]:
            raise ValueError('goal outside the support')

    def draw(self, text, rand):
        out, need = {}, self.need
        for j, (i, args, probs) in enumerate(self.free):
            after = self.tail[j + 1]
            weights = [pr * after[need - k] for k, pr in enumerate(probs[:need + 1])]
            k = pick(weights, rand)
            need -= k
            out[i] = self.order(text.moving[i], args, k, rand)
        return out

    def order(self, paragraph, args, k, rand):
        left, middle, right = paragraph
        a, b, o, prev, end = args
        others = sorted((c for c in middle if c != self.x and c != self.y), key=lambda _: rand())
        out = []
        while a or b or o:
            weights = []
            for t, have in enumerate((a, b, o)):
                w = 0
                if have:
                    rest = k - (prev == 0 and t == 1)
                    sub = walk(a - (t == 0), b - (t == 1), o - (t == 2), t, end)
                    if 0 <= rest < len(sub):
                        w = sub[rest]
                weights.append(w)
            t = pick(weights, rand)
            k -= prev == 0 and t == 1
            prev = t
            if t == 0:
                out.append(self.x)
                a -= 1
            elif t == 1:
                out.append(self.y)
                b -= 1
            else:
                out.append(others.pop())
                o -= 1
        return out


def pick(weights, rand):
    ticket = rand() * sum(weights)
    last = None
    for i, w in enumerate(weights):
        if w:
            last = i
            if ticket < w:
                return i
            ticket -= w
    return last


def check_sampler():
    """The planted sampler against enumeration on a small paragraph."""
    paragraphs = ['oqCoqCqoo']
    text = Text(paragraphs)
    orders = Counter()
    for mid in permutations(paragraphs[0][2:-1]):
        p = paragraphs[0][:2] + ''.join(mid) + paragraphs[0][-1]
        if sum(e == ('q', 'C') for e in zip(p, p[1:])) == 2:
            orders[tuple(CODES.index(c) for c in mid)] += 1
    plant, rand = Plant(text, ('q', 'C'), 2), random.Random(1266).random
    draws = 200 * len(orders)
    seen = Counter(tuple(plant.draw(text, rand)[0]) for _ in range(draws))
    chi = sum((seen[k] - 200) ** 2 / 200 for k in orders)
    n = len(orders) - 1
    if set(seen) != set(orders) or chi > n + 4 * sqrt(2 * n):
        raise ValueError(f'sampler is not uniform: {chi:.1f} on {n}')
    brute = Counter()
    for mid in permutations(paragraphs[0][2:-1]):
        p = paragraphs[0][:2] + ''.join(mid) + paragraphs[0][-1]
        brute[sum(e == ('q', 'C') for e in zip(p, p[1:]))] += 1
    null = Null(paragraphs, 'q', 'C', expected(paragraphs, 'q', 'C'))
    for k in range(4):
        if Fraction(null.counts(k)[1], null.total) != Fraction(sum(v for i, v in brute.items() if i <= k),
                                                               sum(brute.values())):
            raise ValueError('null differs from enumeration')
    if expected(paragraphs, 'q', 'C') != Fraction(sum(i * v for i, v in brute.items()), sum(brute.values())):
        raise ValueError('mean differs from enumeration')


def draw_row(name, paragraphs, pairs, means):
    text = Text(paragraphs)
    m = len(pairs)
    nulls = {k: Null(paragraphs, *k, means[k]) for k in pairs}
    ranks = [[nulls[k].rank(n, m) for n in range(nulls[k].cap + 1)] for k in pairs]
    slots = [CODES.index(a) * SIZE + CODES.index(b) for a, b in pairs]

    def passing(counts):
        need = [r[counts[s]] if counts[s] < len(r) else 1 for r, s in zip(ranks, slots)]
        return need, bh_cut(need)

    found = []
    for i, k in enumerate(pairs):
        goal = int(means[k] * Fraction(17, 10) + Fraction(1, 2))
        hits = 0
        try:
            plant = Plant(text, k, goal)
        except ValueError:
            plant = None
        if plant:
            rand = random.Random(f't1266 plant {name} {k[0]}{k[1]}').random
            for _ in range(PLANTS):
                counts = text.shuffled_counts(rand, plant.draw(text, rand))
                if counts[slots[i]] != goal:
                    raise ValueError(f'{name} {k}: planted {counts[slots[i]]}, wanted {goal}')
                need, cut = passing(counts)
                hits += need[i] <= cut and goal > means[k]
        found.append(hits)
    powers = []
    for hits in found:
        q = (hits + .5) / (PLANTS + 1)
        powers.append(sum(comb(20, j) * q ** j * (1 - q) ** (20 - j) for j in range(16, 21)))
    rand = random.Random(f't1266 clean {name}').random
    calls = []
    for _ in range(SHUFFLES):
        need, cut = passing(text.shuffled_counts(rand))
        calls.append(sum(r <= cut for r in need))
    r = (calls.count(0) + .5) / (SHUFFLES + 1)
    mean = sum(calls) / SHUFFLES
    spread = sum((c - mean) ** 2 for c in calls) / (SHUFFLES - 1)
    rate = (sum(calls) + .5) / (SHUFFLES + 1)
    return dict(name=name, plants=PLANTS, shuffles=SHUFFLES, found=found,
                found_centre=sum(powers), found_sd=sqrt(sum(p * (1 - p) for p in powers)),
                quiet=calls.count(0), clean_centre=20 * r, clean_sd=sqrt(20 * r * (1 - r)),
                calls=sum(calls), calls_centre=20 * rate, calls_sd=sqrt(20 * max(spread, rate * (1 - rate))))


# ---------- rows ----------

def build(repo, dl, src, log):
    """Every row's classes and paragraphs, and the same-opening ratios."""
    voynich = texts.voynich_readings(repo, dl, log)
    rows, ratios = {}, {}
    for name, (classes, paragraphs) in voynich.items():
        rows[name] = (0, list(classes), paragraphs)
    for stage, name, lines in texts.panel_lines(repo, dl, src, log):
        ratios[name] = texts.same_opening(lines)
        if stage:
            rows[name] = (stage, *texts.classify_ranked(texts.paragraphs_of(lines)))
    return rows, ratios


def dump(out, name, value):
    (out / name).write_text(json.dumps(value, ensure_ascii=False, indent=1) + '\n', encoding='utf-8', newline='\n')


def main(phase, repo, dl, src, log, out):
    lower_priority()
    check_sampler()
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    rows, ratios = build(repo, dl, src, log)
    control = eligible(rows[CONTROL][2])[0]
    result = []
    for name, (stage, classes, paragraphs) in rows.items():
        pairs, means = eligible(paragraphs)
        if phase == 'exact':
            # GC2a and IT2a are tested on ZL's eligible pairs
            if name in ('Voynich GC2a', 'Voynich IT2a'):
                pairs = control
            result.append(dict(name=name, stage=stage, classes=classes, paragraphs=len(paragraphs),
                               lines=sum(map(len, paragraphs)), **score(classes, paragraphs, pairs)))
            r = result[-1]
            print(name, r['paragraphs'], r['lines'], r['eligible'], r['excess'], r['short'], r['displaced'],
                  flush=True)
        elif name not in ('Voynich GC2a', 'Voynich IT2a'):
            result.append(draw_row(name, paragraphs, pairs, means))
            r = result[-1]
            print(name, f"found {r['found_centre']:.1f} +- {r['found_sd']:.2f}, quiet {r['quiet']}, "
                        f"calls {r['calls']}", flush=True)
    if phase == 'exact':
        dump(out, 'exact.json', dict(rows=result, same_opening=ratios))
    else:
        dump(out, 'draws.json', dict(rows=result))


if __name__ == '__main__':
    main(*sys.argv[1:])
