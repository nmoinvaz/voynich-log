"""Exact triple-count frequencies by marking and contracting consecutive edges."""
from collections import Counter
from functools import lru_cache
from math import comb, factorial, prod

from t661_sampler import LINKS, Sampler, edges


def determinant(matrix):
    denom = 1
    sign = 1
    for i in range(len(matrix)-1):
        if not matrix[i][i]:
            j = next((j for j in range(i+1, len(matrix)) if matrix[j][i]), None)
            if j is None:
                return 0
            matrix[j], matrix[i] = matrix[i], matrix[j]
            sign = -sign
        pivot = matrix[i][i]
        for j in range(i+1, len(matrix)):
            for k in range(i+1, len(matrix)):
                matrix[j][k] = (matrix[j][k]*pivot - matrix[j][i]*matrix[i][k])//denom
        denom = pivot
    return sign*matrix[-1][-1] if matrix else 1


@lru_cache(None)
def ways(arcs, end):
    # Last exits form a tree pointing toward the final class.
    counts = Counter(arcs)
    degree = Counter(u for u, v in arcs)
    nodes = sorted(set(degree) - {end})
    lap = [[(degree[u] if u == v else 0)-counts[u, v] for v in nodes] for u in nodes]
    return determinant(lap)*factorial(degree[end])*prod(factorial(degree[u]-1) for u in nodes)


@lru_cache(None)
def law(prev_special, current, end, remaining):
    # The dummy edge represents the preceding, already fixed transition.
    arcs = (("!", current),) + remaining
    special = [i for i, (a, b) in enumerate(arcs) if (a+b in LINKS if i else prev_special)]
    options = [(i, [j for j in special if arcs[i][1] == arcs[j][0]]) for i in special]
    options = [(i, js) for i, js in options if js]
    after, used = {}, set()
    moments = Counter()

    def visit(k):
        if k == len(options):
            short = []
            for idx, (a, _) in enumerate(arcs):
                if idx not in used:
                    while idx in after:
                        idx = after[idx]
                    short.append((a, arcs[idx][1]))
            moments[len(after)] += ways(tuple(sorted(short)), end)
            return
        i, next_ids = options[k]
        visit(k+1)
        for j in next_ids:
            if j not in used:
                after[i] = j
                used.add(j)
                visit(k+1)
                used.remove(j)
                del after[i]

    visit(0)
    # A trail with r qualifying triples has C(r,k) ways to mark k of them.
    result = {}
    multiplicity = prod(factorial(n) for n in Counter(remaining).values())
    for k in reversed(range(max(moments)+1)):
        n, rem = divmod(moments[k], multiplicity)
        if rem:
            raise ValueError("nonintegral count after removing repeated labels")
        n -= sum(v*comb(r, k) for r, v in result.items())
        if n < 0:
            raise ValueError("negative exact count")
        if n:
            result[k] = n
    return result


def exact(text):
    if len(text) <= 2:
        return {0: 1}
    return law(text[:2] in LINKS, text[1], text[-1], tuple(sorted(edges(text[1:]).elements())))


def weighted(items, rng):
    ticket = rng.randrange(sum(v for _, v in items))
    for key, weight in items:
        if ticket < weight:
            return key
        ticket -= weight
    raise ValueError("empty conditional sample")


def conditioned(sampler, target, rng):
    if sampler.orders:
        text = rng.choice([p for p, v in zip(sampler.orders, sampler.values) if v[0] == target])
    else:
        # Uniform rejection for common cases, exact suffix weights for rare targets.
        for _ in range(10):
            t, v = sampler.generate(rng)
            if v[0] == target:
                return t
        text = sampler.p[:2]
        remaining = edges(sampler.p[1:])
        need = target
        while len(text) < len(sampler.p):
            options = []
            for a, b in sorted(remaining):
                if a != text[-1] or not remaining[a, b]:
                    continue
                flag = a+b in LINKS
                rest = need - int(flag and text[-2:] in LINKS)
                remaining[a, b] -= 1
                n = law(flag, b, sampler.p[-1], tuple(sorted(remaining.elements()))).get(rest, 0)
                remaining[a, b] += 1
                if n:
                    options.append(((b, rest), n))
            b, need = weighted(options, rng)
            remaining[text[-1], b] -= 1
            text += b
    if sampler.check(text)[0] != target:
        raise ValueError("conditional plant missed target")
    return text


def verify(mutation=""):
    for text in ["q", "qo", "yoq", "yoqCoqHyo", "yyodqCyoqH", "oqoqHqCoqyo", "ydqoCyqHqoC"]:
        s = Sampler(text, limit=100000)
        actual = Counter(v[0] for v in s.values)
        if mutation == "mass":
            actual[0] += 1
        if exact(text) != actual:
            raise ValueError("contraction count differs from enumeration")
