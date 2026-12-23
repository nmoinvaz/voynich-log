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


def fields(body, keep_hand=False):
    body = re.sub(r"<!.*?>", "", body)
    if not keep_hand:
        body = re.sub(r"<@.*?>", "", body)
    start = int("<%>" in body)
    body = body.replace("<->", ".")
    body = re.sub(r"<[%$~]>", "", body)
    body = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", body)
    return start, re.split(r"[.,\s]+", body.translate(str.maketrans("", "", "{}'")).strip(" ., \t"))


def parse(lines, table, keep_hand=False):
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
        start, parts = fields(m[2], keep_hand)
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


def design(raw, table, keep_hand):
    groups, pages = parse(raw, table, keep_hand)
    return {fam: Estimate(groups[fam]) for fam in CODES}, pages


def stats(designs):
    s = {name: d.score(d.obs) for name, d in designs.items()}
    s["rare"] = math.fsum(s[k] for k in ("o", "y", "r"))
    return s


def simulated(designs, observed):
    rng = random.Random(1030)
    hits = Counter()
    for _ in range(10000):
        values = {f: d.simulate(rng) for f, d in designs.items()}
        values["rare"] = math.fsum(values[k] for k in ("o", "y", "r"))
        for f, x in values.items():
            hits[f] += x >= observed[f]
    rows = [["family", "S", "draws", "at_or_above", "p_plus_one"]]
    for f, x in observed.items():
        rows.append([f, f"{x:.12f}", 10000, hits[f], f"{(1+hits[f])/10001:.8f}"])
    return rows


def case_inventory(lines, passes):
    rows = [["family", "file_line", "locus", "opening", "type", "left", "right",
             "place", "start", "minority", "strip_size", "keep_size", "strip_K", "keep_K"]]
    for f in CODES:
        sets = [{k: slots for k, slots, _ in d[f].strata} for d in passes]
        for k in sorted(set(sets[0]) | set(sets[1])):
            a, b = (set(g.get(k, [])) for g in sets)
            for word, flag, ln in sorted(a ^ b):
                line = lines[ln-1]
                rows.append([f, f"GC2a-n.txt:{ln}", line.split(">")[0][1:],
                             line.partition(">")[2].strip().split(".")[0],
                             word, k[2], k[3], k[4], k[5], flag, len(a), len(b),
                             sum(t[1] for t in a), sum(t[1] for t in b)])
    return rows


def recount(folder, verify):
    src = folder / "ivtff/GC2a-n.txt"
    mapping = ROOT / "results/t442/t442b_tables.json"
    table = json.loads(mapping.read_bytes())["GC"]
    data = src.read_bytes()
    digest = hashlib.sha256(data).hexdigest()
    if not digest.startswith("b09570cb6c99"):
        fail("unexpected GC2a edition")
    raw = data.decode("latin-1").splitlines()
    for f in CODES:
        if set(c for c, v in table.items() if v == f) != {c for c in FAMILY if FAMILY[c][0] == f}:
            fail("mapping inventory " + f)
    quires = {}
    for i, line in enumerate(raw, 1):
        m = re.match(r"<(f\w+)>\s*<!.*?\$Q=(\w)", line)
        if m:
            quires[m[1]] = (m[2], i)
    if "".join(dict.fromkeys(q for q, _ in quires.values())) != QUIRES:
        fail("quire order")
    first, pages = design(raw, table, False)
    kept, other = design(raw, table, True)
    if pages != other or set(pages) != set(quires):
        fail("page inventory")
    output("inputs.csv", [["file", "sha256"], [src.name, digest],
                          [mapping.name, hashlib.sha256(mapping.read_bytes()).hexdigest()]], verify)
    output("halves.csv", [["page", "quire", "half", "line"]] +
           [[p, q, "AB"[pages[p]], ln] for p, (q, ln) in quires.items()], verify)
    cases = case_inventory(raw, [first, kept])
    output("cases.csv", cases, verify)
    changed = {(r[0], r[2].split(".")[0], *r[5:9]) for r in cases[1:]}
    summary = [["reading", "family", "mixed", "types", "covered", "variable", "strata", "S"]]
    checks = [["reading", "decides", "family", "measure", "expected", "actual", "pass", "case"]]
    def test(family, name, expected, observed):
        passed = expected == observed
        families = ("o", "y", "r") if family == "rare" else (family,)
        detail = "" if passed else " ".join(r[1] for r in cases[1:] if r[0] in families)
        checks.append([label, int(decides), family, name, expected, observed,
                       int(passed), detail or ("" if passed else "see strata.csv")])
    strata = [["reading", "family", "half", "page", "previous", "next", "place",
               "paragraph_start", "n", "other", "distinct", "eligible", "lines"]]
    for decides, label, designs in [(False, "strip_hand", first), (True, "keep_hand", kept)]:
        obs = stats(designs)
        for f, d in designs.items():
            fields = (d.total, d.size, d.covered)
            summary.append([label, f, *fields, len(d.weights), len(d.strata), f"{obs[f]:.12f}"])
            for metric, target, n in zip(("mixed", "types", "covered"), EXPECTED[f], fields):
                test(f, metric, target, n)
            for key, slots, counts in d.strata:
                if (f, *key[1:]) in changed:
                    strata.append([label, f, "AB"[key[0]], *key[1:], len(slots),
                                   sum(t[1] for t in slots), len(counts),
                                   sum(w in d.index for w, _, _ in slots),
                                   " ".join(str(i) for _, _, i in slots)])
        test("rare", "mixed", 30378, sum(designs[k].total for k in ["o", "y", "r"]))
        for f, target in (("sh", "-5.4"), ("rare", "13.3")):
            test(f, "S", target, f"{obs[f]:.1f}")
    output("counts.csv", summary, verify)
    output("checks.csv", checks, verify)
    output("strata.csv", strata, verify)
    output("simulation.csv", simulated(kept, stats(kept)), verify)
    print("supported" if all(row[6] for row in checks[1:] if row[1]) else "refuted")
    for row in checks[1:]:
        if not row[6]:
            print(*row)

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
