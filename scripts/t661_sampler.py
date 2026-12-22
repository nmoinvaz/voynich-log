"""Uniform independent paragraph openings given endpoints and all adjacent pair counts."""
from collections import Counter, defaultdict
from itertools import islice, permutations
from random import Random
import sys

LINKS = {"yo", "yd", "oq", "dq", "sq", "qC", "qH"}


def runs(p):
    chain = [p[i:i+2] in LINKS for i in range(len(p)-1)]
    return (sum(a and b for a, b in zip(chain, chain[1:])),
            sum(a and b and c for a, b, c in zip(chain, chain[1:], chain[2:])))


def edges(p):
    return Counter(zip(p, p[1:]))


def enumerate_trails(p):
    # Consume each distinct successor once per recursion branch.
    if len(p) < 5:
        yield p
        return
    left = edges(p[1:])
    targets = {a: sorted({b for x, b in left if x == a}) for a, _ in left}

    def visit(text):
        if len(text) == len(p):
            yield text
        else:
            a = text[-1]
            for b in targets.get(a, []):
                if left[a, b]:
                    left[a, b] -= 1
                    yield from visit(text + b)
                    left[a, b] += 1
    yield from visit(p[:2])


class Sampler:
    def __init__(self, p, limit=512):
        self.p = p
        self.inventory = edges(p)
        self.orders = list(islice(enumerate_trails(p), limit+1))
        if len(self.orders) > limit:
            self.orders = []
        self.values = [self.check(t) for t in self.orders]
        queues = defaultdict(list)
        for a, b in zip(p[1:], p[2:]):
            queues[a].append(b)
        self.queues = {a: sorted(v) for a, v in sorted(queues.items())}
        self.attempts = 0

    def check(self, text):
        if (text[:2] != self.p[:2] or text[-1] != self.p[-1] or edges(text) != self.inventory):
            raise ValueError("fixed positions or pair counts changed")
        return runs(text)

    def generate(self, rng):
        # Shuffle the successive destinations of each glyph by independent exchanges.
        # Discard a traversal if it gets stuck before using every edge.
        while True:
            self.attempts += 1
            queues = {a: v.copy() for a, v in self.queues.items()}
            for v in queues.values():
                rng.shuffle(v)
            t = list(self.p[:2])
            while options := queues.get(t[-1]):
                t.append(options.pop())
            if len(t) == len(self.p):
                text = "".join(t)
                return text, self.check(text)

    def draw(self, rng):
        if self.orders:
            i = rng.randrange(len(self.orders))
            return self.orders[i], self.values[i]
        return self.generate(rng)


def synthetic(mutation=""):
    rng = Random(661)
    examples = ["q", "qC", "yoqC", "yoqCqo", "yoqCoqHyo", "qoqCqHoqC", "yoydoqCyq"]
    for p in examples:
        all_orders = {p} if len(p) < 5 else {p[:2]+"".join(m)+p[-1] for m in permutations(p[2:-1])}
        feasible = {t for t in all_orders if sorted(zip(t, t[1:])) == sorted(zip(p, p[1:]))}
        sampler = Sampler(p)
        if set(sampler.orders) != feasible or len(sampler.orders) != len(feasible):
            raise ValueError("toy enumeration differs")
        if mutation == "edge":
            sampler.check(p+"o")
        for text in feasible:
            direct = tuple(sum(all(text[j:j+2] in LINKS for j in range(i, i+k-1))
                               for i in range(len(text)+1-k)) for k in (3, 4))
            if runs(text) != direct:
                raise ValueError("run count differs")
        if len(feasible) <= 1:
            continue
        sample = [sampler.generate(rng)[0] for _ in range(10000)]
        if mutation == "mix":
            sample = [sample[0]]*len(sample)
        counts = Counter(sample)
        expected = len(sample)/len(feasible)
        z = max(abs(counts[o]-expected) for o in feasible)/(expected*(1-1/len(feasible)))**.5
        stay = sum(a == b for a, b in zip(sample, sample[1:]))/(len(sample)-1)
        if z > 5 or abs(stay-1/len(feasible)) > .03:
            raise ValueError("independent sampler check failed")
        print(len(p), len(feasible), f"{z:.3f}", f"{stay:.4f}", sorted(set(sampler.values)))


if __name__ == "__main__":
    synthetic(next((s.split("=")[1] for s in sys.argv if s.startswith("--mutate=")), ""))
