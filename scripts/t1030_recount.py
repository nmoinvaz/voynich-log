"""Independent standard-library check of the published GC shape counts."""
import argparse
import csv
import hashlib
import io
import json
import math
import random
import re
from collections import Counter, defaultdict
from fractions import Fraction as F
from itertools import combinations, product
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/t1030"
QUIRES = "ABCDEFGHIJKLMNOQST"
CODES = {"sh": ("2", "35%+!"), "o": ("o", "A"), "y": ("9", "("), "r": ("y", "xY")}
FAMILY = {c: (k, int(c != main)) for k, (main, other) in CODES.items() for c in main + other}
EXPECTED = {"sh": (2499, 37, 1694), "o": (13948, 223, 9614),
            "y": (12379, 234, 8917), "r": (4051, 65, 2915)}


def encode(rows):
    buf = io.StringIO()
    csv.writer(buf, lineterminator="\n").writerows(rows)
    return buf.getvalue().encode()


def output(name, rows, verify):
    f = OUT / name
    raw = encode(rows)
    if verify:
        if raw != f.read_bytes():
            raise SystemExit("replay mismatch in " + name)
    else:
        f.write_bytes(raw)


def fields(body):
    body = re.sub(r"<!.*?>|<@.*?>", "", body)
    start = int("<%>" in body)
    body = body.replace("<->", ".")
    body = re.sub(r"<[%$~]>", "", body)
    body = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", body)
    return start, re.split(r"[.,\s]+", body.translate(str.maketrans("", "", "{}'")).strip(" ., \t"))


def parse(lines, table):
    """Keep the last matching slot on a line, then group slots by context."""
    groups = {k: defaultdict(list) for k in CODES}
    pages = {}
    for lineno, raw in enumerate(lines, 1):
        head = re.match(r"^<(f\w+)>\s*<!(.*?)>", raw)
        if head:
            q = re.search(r"\$Q=(\w)", head[2])
            if q:
                pages[head[1]] = QUIRES.index(q[1]) % 2
            continue
        m = re.match(r"^<(f\w+)\.[\w.]+,[@+*=&~/!]P\w?>\s*(.*)", raw)
        if not m:
            continue
        page = m[1]
        start, parts = fields(m[2])
        seen = {}
        for i, w in enumerate(parts):
            units = re.findall(r"@\d+;|.", w)
            if not units or any(c not in table or table[c] in ("?", None) for c in units):
                continue
            spelling = "".join(table[c] for c in units)
            pos = "first" if i == 0 else "last" if i+1 == len(parts) else "middle"
            at = 0
            for c in units:
                end = at + len(table[c])
                if c in FAMILY:
                    fam, minority = FAMILY[c]
                    before = spelling[at-1] if at else ""
                    after = spelling[end:end+1]
                    seen[fam, spelling, before, after] = (pos, minority)
                at = end
        for (fam, word, left, right), (pos, flag) in seen.items():
            key = (pages[page], page, left, right, pos, start)
            groups[fam][key].append((word, flag, lineno))
    return groups, pages


def moments(n, k, size, mutate=False):
    p = F(k, size)
    correction = 1 if mutate else F(size-n, size-1)
    return n*p, n*p*(1-p)*correction


class Estimate:
    def __init__(self, groups, mutate=False):
        self.strata = []
        counts = [Counter(), Counter()]
        self.total = 0
        for key, slots in sorted(groups.items()):
            times = Counter(word for word, _, _ in slots)
            if len(times) < 2:
                continue
            counts[key[0]].update(times)
            self.strata.append((key, slots, times))
            self.total += len(slots)
        self.types = sorted(w for w, n in (counts[0] & counts[1]).items() if n >= 3)
        self.covered = sum(c[w] for w in self.types for c in counts)
        self.index = {w: i for i, w in enumerate(self.types)}
        self.size = len(self.types)
        self.mean = [F(0)] * (2*self.size)
        self.var = self.mean.copy()
        self.obs = [0] * (2*self.size)
        self.fixed = self.obs.copy()
        self.draws = []
        for key, slots, times in self.strata:
            offset = key[0] * self.size
            k = sum(flag for w, flag, line in slots)
            size = len(slots)
            cells = []
            for w, flag, _ in slots:
                idx = offset + self.index[w] if w in self.index else -1
                cells.append(idx)
                if idx != -1:
                    self.obs[idx] += flag
            for w, n in times.items():
                if w not in self.index:
                    continue
                i = offset + self.index[w]
                mu, v = moments(n, k, size, mutate)
                self.mean[i] += mu
                self.var[i] += v
                if k == size:
                    self.fixed[i] += n
            if 0 < k < size and any(i >= 0 for i in cells):
                self.draws.append((cells, k))
        self.mu = list(map(float, self.mean))
        self.weights = [(i, i+self.size, 1/math.sqrt(a*b))
                        for i, (a, b) in enumerate(zip(self.var, self.var[self.size:])) if a*b]

    def score(self, counts):
        return math.fsum((counts[i]-self.mu[i])*(counts[j]-self.mu[j])*v
                         for i, j, v in self.weights)

    def simulate(self, rng):
        counts = self.fixed.copy()
        for cells, k in self.draws:
            for i in rng.sample(cells, k):
                if i >= 0:
                    counts[i] += 1
        return self.score(counts)


def gate(mutate):
    result = [["check", "expected", "actual", "pass"]]

    def check(name, want, got):
        ok = (math.isclose(want, got, abs_tol=1e-12) if isinstance(got, float) else want == got)
        result.append([name, want, got, int(ok)])
        if not ok:
            raise SystemExit(f"gate failed at {name}: expected {want}, got {got}")

    table = {"o": "o", "A": "o", "l": "l", "a": "a", "r": "r", "2": "sh"}
    source = []
    for page, q in (("f1r", "A"), ("f2r", "B")):
        source.append(f"<{page}> <! $Q={q} >")
        for i, token in enumerate(["alAl", "alAl", "alAl", "rlol", "rlol", "rlol"], 1):
            source.append(f"<{page}.{i},+P0> r,{token}<->a")
        source.append(f"<{page}.7,+P0> ol.ol<$>")
    groups, pages = parse(source, table)
    d = Estimate(groups["o"], mutate)
    check("two mixed strata", 2, len(d.strata))
    check("mixed positions", 12, d.total)
    check("eligible spellings", ["alol", "rlol"], d.types)
    check("covered", 12, d.covered)
    check("one below cutoff", ["rlol"], Estimate({k:v[1:] for k,v in groups["o"].items()}).types)
    check("both below cutoff", 0, Estimate({k:v[1:-1] for k,v in groups["o"].items()}).size)
    check("clean markup", (1, ["al", "o", "ol", "al"]),
          fields("<%>a{l}',[o:A]<->o<!comment>l.al<$>"))
    one, _ = parse(["<f1r> <! $Q=A >", "<f1r.1,@P0> r.alo'l.alAl.r"], table)
    check("last duplicate wins", [("alol", 1, 2)], next(iter(one["o"].values())))
    check("mean", F(3, 2), d.mean[0])
    check("finite variance", F(9, 20), d.var[0])
    check("aligned", 10, d.score(d.obs))
    switched = [s.replace("alAl", "alol").replace("rlol", "rlAl")
                if s.startswith("<f2r.") else s for s in source]
    rev = Estimate(parse(switched, table)[0]["o"])
    check("reversed", -10, rev.score(rev.obs))
    poss = [sum(j < 3 for j in sel) for sel in combinations(range(6), 3)]
    check("enumerated mean", d.mean[0], F(sum(poss), len(poss)))
    check("enumerated variance", d.var[0], sum((x-d.mean[0])**2 for x in poss)/len(poss))
    exact = []
    for a, b in product(poss, repeat=2):
        s = F(10, 9)*(2*a-3)*(2*b-3)
        if not math.isclose(d.score([a, 3-a, b, 3-b]), s, abs_tol=1e-12):
            raise SystemExit("gate failed on toy allocation")
        exact.append(s)
    check("allocations", 400, len(exact))
    check("null mean", 0, sum(exact)/len(exact))
    check("null variance", 4, sum(x*x for x in exact)/len(exact))
    return result

def main():
    p = argparse.ArgumentParser()
    p.add_argument("phase", choices=["gate", "score"])
    p.add_argument("folder", type=Path, nargs="?")
    p.add_argument("--verify", action="store_true")
    p.add_argument("--mutate", action="store_true")
    args = p.parse_args()
    output("gate.csv", gate(args.mutate), args.verify or args.phase == "score")
    if args.phase == "score":
        recount(args.folder, args.verify)
    else:
        print("gate passed")


if __name__ == "__main__":
    main()
