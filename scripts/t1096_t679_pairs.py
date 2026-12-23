"""Measure repeated opening words while holding every initial class in place."""
from collections import Counter, defaultdict
from itertools import permutations, product
from pathlib import Path
from random import Random
from tempfile import TemporaryDirectory
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t637_openings as gc
import t658_screen as screen
from t636_roles import table, row
from t661_sampler import LINKS

ROOT = Path(__file__).resolve().parents[1] / "results/t1096/replay"
PAIRS = ("yo", "yd", "oq", "dq", "sq", "qC", "qH")
ROLES = screen.pos.study.roles
N = 10000


def label(pair):
    return "→".join(screen.NAME[x] for x in pair)


def role(i, n):
    if i == 0:
        return "only" if n == 1 else "first"
    if i == n-1:
        return "last"
    return "second" if i == 1 else "middle"


def load(path, name):
    rows, hdr = ROLES.lines_from(path), ROLES.headers(path)
    classes, pools, words, edges = [], [], [], []
    total = Counter()
    for lang in "AB":
        d = ROLES.original.D(lang, rows, hdr)
        index = 0
        for para in ROLES.original.T.build(rows, lang, hdr):
            lines = para["lines"]
            p = "".join(screen.classify(line[0][0]) for line in lines)
            classes.append(p)
            for j, line in enumerate(lines):
                r = role(j, len(lines))
                if r != ROLES.role(d, index):
                    raise ValueError("T636 role mismatch")
                index += 1
                pools.append((lang, r, p[j]))
                words.append("".join(line[0]))
                if j:
                    pair = p[j-1:j+1]
                    total[pair] += 1
                    if j >= 2 and pair in LINKS:
                        edges.append((len(words)-2, len(words)-1))
    if classes != screen.load(path, False):
        raise ValueError("T658 paragraph stream mismatch")
    tab = (screen.ROOT / "tables.md").read_text().split("## Replications")[1]
    col = {"ZL3b": 3, "GC2a": 6, "IT2a": 9}[name]
    for line in tab.splitlines():
        if "| excess |" in line:
            fields = [s.strip() for s in line.split("|")[1:-1]]
            key = screen.CODE[fields[0]] + screen.CODE[fields[1]]
            if key not in LINKS or total[key] != int(fields[col]):
                raise ValueError(f"T658 edge count mismatch for {name} {key}")
    if tab.count("| excess |") != len(PAIRS) or set(PAIRS) != LINKS:
        raise ValueError("T658 set changed")
    return Design(pools, words, edges)


class Design:
    def __init__(self, pools, words, edges):
        self.pools = pools
        self.edges = edges
        self.left, self.right = np.asarray(edges).T
        self.by = defaultdict(list)
        for i, key in enumerate(pools):
            self.by[key].append(i)
        self.types = defaultdict(list)
        for i, j in edges:
            self.types[pools[i][2] + pools[j][2]].append((i, j))
        extra = {g: screen.NAME[g] + "zzzzzzzz" for g in sorted(set("".join(PAIRS)))}
        if set(words).intersection(extra.values()):
            raise ValueError("invented opening conflicts with source")
        self.names = sorted(set(words).union(extra.values()))
        self.size = len(self.names)
        lookup = {w: i for i, w in enumerate(self.names)}
        self.words = np.array([lookup[w] for w in words], dtype=np.int32)
        self.extra = {g: lookup[w] for g, w in extra.items()}
        self.original = self.sorted(self.words)

    def sorted(self, words):
        canonical = words.copy()
        for ids in self.by.values():
            canonical[ids] = np.sort(words[ids])
        return canonical

    def order(self, rng):
        indices = list(range(len(self.pools)))
        for ids in self.by.values():
            perm = ids.copy()
            rng.shuffle(perm)
            for i, j in zip(ids, perm):
                indices[i] = j
        return indices

    def draws(self):
        # Only the source indices for tested endpoints are needed after a full draw.
        rng = Random(679)
        endpoints = np.array(self.edges, dtype=np.int32).T
        idx = np.empty((2, N, len(self.edges)), dtype=np.int32)
        for i in range(N):
            order = np.array(self.order(rng), dtype=np.int32)
            idx[:, i, :] = order[endpoints]
        return idx

    def plant(self, base, chosen, mutate=False):
        out = base.copy()
        for edge in chosen:
            for i in edge:
                out[i] = self.extra[self.pools[i][2]]
        if mutate:
            out[chosen[0][0]] = base[chosen[0][0]]
        selected = set(i for edge in chosen for i in edge)
        if not all(out[i] == self.extra[self.pools[i][2]] for i in selected):
            raise ValueError("plant endpoints differ")
        count = sum(i in selected and j in selected for i, j in self.edges)
        return out, count

    def expected(self):
        # Unlike opening classes guarantee independent draws for the two endpoints.
        freq = {}
        for key, ids in self.by.items():
            values, counts = np.unique(self.original[ids], return_counts=True)
            freq[key] = values, counts/len(ids)
        e = np.zeros((self.size, self.size))
        buckets = Counter((self.pools[i], self.pools[j]) for i, j in self.edges)
        for (a, b), count in buckets.items():
            if a == b:
                raise ValueError("same-pool pair")
            u, p = freq[a]
            v, q = freq[b]
            e[np.ix_(u, v)] += count*np.outer(p, q)
        if abs(e.sum()-len(self.edges)) > 1e-8:
            raise ValueError("expected mass differs")
        return e.ravel()

    def counts(self, assignment):
        return Counter((assignment[self.left]*self.size + assignment[self.right]).tolist())

    def null(self, canonical, draw, expected=None):
        raw = np.empty(N)
        extra = np.empty(N) if expected is not None else None
        for start in range(0, N, 500):
            batch = slice(start, start+500)
            ids = canonical[draw[0, batch]]*self.size + canonical[draw[1, batch]]
            a, b = top(ids, expected)
            raw[batch] = a
            if expected is not None:
                extra[batch] = b
        return raw, extra


def top(ids, expected=None):
    # Encode runs in each sorted row as counts at their first positions.
    ids.sort(axis=1)
    starts = np.ones(ids.shape, dtype=bool)
    starts[:, 1:] = ids[:, 1:] != ids[:, :-1]
    idx = np.flatnonzero(starts)
    freq = np.zeros_like(ids)
    freq.ravel()[idx] = np.diff(np.append(idx, ids.size))
    extra = None
    if expected is not None:
        diffs = np.maximum(0., freq-expected[ids])
        mass = diffs.sum(axis=1)
        diffs.partition(-10, axis=1)
        extra = np.divide(diffs[:, -10:].sum(axis=1), mass,
                          out=np.full(len(mass), np.nan), where=mass > 0)
    freq.partition(-10, axis=1)
    return freq[:, -10:].sum(axis=1)/ids.shape[1], extra


def shares(counts, expected=None):
    raw = sum(sorted(counts.values(), reverse=True)[:10])/sum(counts.values())
    positive = {} if expected is None else {k: n-expected[k] for k, n in counts.items() if n > expected[k]}
    mass = sum(positive.values())
    excess = sum(sorted(positive.values(), reverse=True)[:10])/mass if mass else None
    return raw, excess, positive


def call(score, limits):
    lo, hi, q99 = limits
    if score > q99 and score >= .5:
        return "formula"
    if lo <= score <= hi or score <= .3:
        return "spread"
    return "mixed"


def limits(draws):
    return np.percentile(draws, [2.5, 97.5, 99])


def checks(mutation):
    g = [("A", "middle", x) for x in "yoqyoq"]
    d = Design(g, ["ya", "oa", "qa", "yb", "ob", "qb"], [(0, 1), (1, 2), (3, 4), (4, 5)])
    if [role(i, 4) for i in range(4)] != ["first", "second", "middle", "last"] or role(1, 2) != "last":
        raise ValueError("role mismatch")
    planted, affected = d.plant(d.original, [(0, 1), (1, 2)], mutation == "plant")
    if affected != 2 or sum(planted != d.original) != 3:
        raise ValueError("shared edge mutation")
    exact = np.zeros(d.size**2)
    for choice in product(*(permutations(indices) for indices in d.by.values())):
        assignment = d.original.copy()
        for target, source in zip(d.by.values(), choice):
            assignment[target] = d.original[list(source)]
        for k, n in d.counts(assignment).items():
            exact[k] += n/8
    if mutation == "expected":
        exact[0] += 1
    if not np.allclose(d.expected(), exact, rtol=0, atol=1e-12):
        raise ValueError("expected count fixture failed")
    ids = np.array([list(range(14))+[0, 1], [1]*16, list(range(16))])
    e = np.arange(16)/10
    raw, extra = top(ids.copy(), e)
    if mutation == "rank":
        raw[0] += 1
    for i, data in enumerate(ids):
        a, b, _ = shares(Counter(data.tolist()), e)
        if not np.allclose([a, b], [raw[i], extra[i]], rtol=0, atol=1e-12):
            raise ValueError("top-ten fixture failed")
    if [call(x, (.2, .35, .45)) for x in (.05, .32, .46, .5)] != ["spread", "spread", "mixed", "formula"]:
        raise ValueError("decision fixture failed")


def coverage(name, d):
    table(name+" · opening classes", "Pair A B Pooled")
    for pair in PAIRS:
        counts = Counter(d.pools[i][0] for i, _ in d.types[pair])
        row(label(pair), counts["A"], counts["B"], sum(counts.values()))
    row("All", *(sum(d.pools[i][0] in lg for i, _ in d.edges) for lg in ("A", "B", "AB")))


def controls(name, d, draw, null):
    rng, single = Random(1679), Random(2679)
    cutoff = limits(null)
    size = len(d.edges)
    target = (3*size + 2)//5
    small = (size+2)//5
    common = max(PAIRS, key=lambda k: len(d.types[k]))
    feasible = len(d.types[common]) >= small
    print(f"\n{name} has {size} later edges. Plant {target} and separately {small} in "
          f"{label(common)} (capacity {len(d.types[common])}).")
    table(name+" · control trials", "Trial Clean Clean-call Affected Plant P99 Plant-call Single P99 Single-call")
    flags = Counter()
    for i in range(1, 21):
        base = d.original[d.order(rng)]
        clean = shares(d.counts(base))[0]
        c = call(clean, cutoff)
        flags["clean"] += c == "formula"
        values = [i, f"{clean:.5f}", c]
        for key, count, selected in [("plant", target, rng.sample(d.edges, target)),
                                     ("single", small, single.sample(d.types[common], small) if feasible else [])]:
            if not selected:
                values.extend(["—", "—", "infeasible"])
                continue
            assignment, affected = d.plant(base, selected)
            if key == "plant":
                values.append(affected)
            score = shares(d.counts(assignment))[0]
            critical = limits(d.null(d.sorted(assignment), draw)[0])
            verdict = call(score, critical)
            flags[key] += verdict == "formula"
            values.extend([f"{score:.5f}", f"{critical[-1]:.5f}", verdict])
        row(*values)
        sys.stdout.flush()
    sensitivity = f"{flags['single']}/20" if feasible else "infeasible"
    print(f"\nFormula calls for {name} · clean {flags['clean']}/20, planted {flags['plant']}/20, single {sensitivity}.")
    if flags["clean"] > 1 or flags["plant"] < 18:
        raise SystemExit("formula controls failed")


def observed(readings):
    table("Concentration", "Reading Measure Edges Types Top-ten Total Share P2.5 P97.5 P99 Upper Verdict")
    details = []
    for name, d, raw, excess in readings:
        counts = d.counts(d.words)
        e = d.expected()
        a, b, positive = shares(counts, e)
        for tag, vals, score, reference in (("Raw", counts, a, raw), ("Excess", positive, b, excess)):
            order = sorted(vals, key=lambda k: (-vals[k], k))[:10]
            lim = limits(reference)
            tail = (1 + np.count_nonzero(reference >= score))/(N+1)
            row(name, tag, len(d.edges), len(vals), f"{sum(vals[k] for k in order):.4f}",
                f"{sum(vals.values()):.4f}", f"{score:.6f}", *(f"{x:.6f}" for x in lim),
                f"{tail:.6f}", call(score, lim))
            for rank, k in enumerate(order, 1):
                u, v = divmod(k, d.size)
                details.append((name, tag, rank, d.names[u], d.names[v], counts[k],
                                f"{e[k]:.5f}", f"{counts[k]-e[k]:+.5f}"))
    table("Highest counts and positive differences", "Reading Ranking Rank Above Below Observed Expected Difference")
    for record in details:
        row(*record)


def main(repo, dl, mutation):
    checks(mutation)
    gc.shares.old.vx.setup(repo, dl)
    print("# T679 · Concentration of first-word pairs")
    group = []
    with TemporaryDirectory(dir=ROOT) as tmp:
        converted = Path(tmp) / "GC-eva.txt"
        gc.iv.render(dl / "ivtff/GC2a-n.txt", gc.mapping.tables()["GC"], converted)
        for name in ("ZL3b", "IT2a", "GC2a"):
            path = converted if name == "GC2a" else repo / f"voynich_20261028/data/{name}-n.txt"
            design = load(path, name)
            coverage(name, design)
            draws = design.draws()
            raw, extra = design.null(design.original, draws, design.expected())
            controls(name, design, draws, raw)
            group.append((name, design, raw, extra))
    observed(group)


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[4]),
         next((x.split("=", 1)[1] for x in sys.argv if x.startswith("--mutate=")), ""))
