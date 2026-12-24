"""T1759: does a scribe's page lean reach two pages ahead, or only the next page?

Method: results/t1759/plan.md.

Usage: t1759_lag.py check
       t1759_lag.py counts DL OUT
       t1759_lag.py size DL OUT PART SCRATCH      then  t1759_lag.py merge size OUT SCRATCH
       t1759_lag.py forecast OUT PART SCRATCH     then  t1759_lag.py merge forecast OUT SCRATCH
       t1759_lag.py control OUT
       t1759_lag.py score DL OUT
       t1759_lag.py power DL OUT PART SCRATCH     then  t1759_lag.py merge power OUT SCRATCH
"""
import hashlib
import math
import random
import statistics
import sys
from collections import Counter
from itertools import groupby
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t1752_pool as p  # noqa: E402

t1747, t1736, t = p.t1747, p.t1736, p.t
ROOT = p.ROOT

NULL_SEED, FORECAST_SEED, CONTROL_SEED, SIZE_SEED, IID_SEED, POWER_SEED = 1759, 17591, 17592, 17593, 17594, 17595
RHO, LAG, LAGS, T1752_MEAN = 0.46, 2, (1, 2, 3, 4, 5), 7.73202907464181
PINS = {
    "scripts/t1752_pool.py": "95c69698211e4f831acef1537388de228152adc20d8c8b145bac37718bcd533c",
    "results/t1752/manuscripts.json": "a2147ec5b742b71add0e1fcf566b21c40315b4c46379dd105c22a4927d9352d3",
}


def check_pins():
    p.check_pins()
    for name, digest in PINS.items():
        if hashlib.sha256((ROOT / name).read_bytes()).hexdigest() != digest:
            raise SystemExit(f"{name}: unexpected SHA-256")


def block_labels(ms):
    """Each page's block and the number of pages with lines of more than one.

    A block is the scribe and work of most of the page's lines, numbered by first appearance."""
    contexts = [Counter() for _ in ms["pages"]]
    for line in ms["lines"]:
        if len(line) > 2:
            contexts[line[0]][line[2]] += 1
    numbers = {}
    labels = [numbers.setdefault(c.most_common(1)[0][0] if c else None, len(numbers)) for c in contexts]
    return labels, sum(len(c) > 1 for c in contexts)


def lagged(places, lag):
    """Place pairs (a, c) with c `lag` page turns after a."""
    step = {}
    for a, b in t1747.turns(places):
        step.setdefault(a, []).append(b)
    ends = [(a, a) for a in range(len(places))]
    for _ in range(lag):
        ends = list(dict.fromkeys((a, c) for a, b in ends for c in step.get(b, ())))
    return ends


class LagPool(p.Pool):
    """The pooled pairs at one lag of [(places, labels, scored)] and their shuffled orders.

    Pages are numbered through the manuscripts in turn, and no page leaves its block."""

    def __init__(self, manuscripts, lag, perms=p.PERMS, seed=NULL_SEED):
        base, pairs, flags, self.blocks = 0, [], [], []
        for places, labels, scored in manuscripts:
            groups = {}
            for i, label in enumerate(labels):
                groups.setdefault(label, []).append(base + i)
            self.blocks += groups.values()
            pairs += [(base + a, base + b) for a, b in lagged(places, lag) if labels[a] == labels[b]]
            flags += scored
            base += len(places)
        self.size, self.flags = base, flags
        order = list(range(base))

        def rebuilt():
            a, b = [], []
            for i, j in pairs:
                u, v = order[i], order[j]
                if flags[u] and flags[v]:
                    a.append(u)
                    b.append(v)
            return a, b

        self.pairs = rebuilt()
        self.observed = self.getter(*self.pairs)
        self.getters = []
        rng = random.Random(seed)
        for _ in range(perms):
            for block in self.blocks:
                moved = block[:]
                rng.shuffle(moved)
                for place, page in zip(block, moved):
                    order[place] = page
            self.getters.append(self.getter(*rebuilt()))

    def centered(self, z):
        """z less the mean of its block's scored pages."""
        out = [0.0] * self.size
        for block in self.blocks:
            scored = [i for i in block if self.flags[i]]
            if scored:
                mean = math.fsum(z[i] for i in scored) / len(scored)
                for i in scored:
                    out[i] = z[i] - mean
        return out


def chain(pool, rho, rng):
    """One AR(1) series per block along its pages in file order."""
    z = [0.0] * pool.size
    for block in pool.blocks:
        for page, x in zip(block, t1747.series(len(block), rho, rng)):
            z[page] = x
    return z


def z_copies(pool, rho, seed, copies, part=0, parts=1):
    """Copies of this part with p below ALPHA, with z itself the planted series."""
    rng = random.Random(seed)
    below = 0
    for i in range(copies):
        z = chain(pool, rho, rng)
        if i % parts == part:
            below += pool.below_alpha(z)
    return below


def lean_copies(pool, plant, rho, seed, copies, part):
    """Copies of this part with p below ALPHA, with the planted series as page leans on the labels."""
    below = 0
    for i in range(part, copies, p.PARTS):
        rng = random.Random(seed * 100000 + i)
        leans = [p.LEAN_SD * x for x in chain(pool, rho, rng)]
        below += pool.below_alpha(plant(leans, rng))
    return below


# counts

def scored_of(pages, design):
    cells = t1747.cells_of(design)
    out = []
    for page in pages:
        tokens, _, _, v = cells.get(page["id"], (0, 0, 0.0, 0.0))
        out.append(tokens >= p.FLOOR and v > 0)
    return out


def committed(out):
    """The counts step's manuscripts as (key, places, labels, scored), from committed files alone."""
    check_pins()
    ours = t.load_json(out, "counts.json")["manuscripts"]
    theirs = t.load_json(ROOT / "results" / "t1747", "counts.json")
    keys = t.load_json(ROOT / "results" / "t1752", "manuscripts.json")["order"]
    return [(k, [tuple(c[1]) for c in theirs[k]["cells"]],
             [label for label, n in ours[k]["block_runs"] for _ in range(n)],
             p.scored_of(theirs[k]["cells"])) for k in keys]


def read_corpus(dl):
    """keys and [(manuscript, twins)] of T1752's manuscripts, checked against T1747's counts."""
    check_pins()
    keys = t.load_json(ROOT / "results" / "t1752", "manuscripts.json")["order"]
    counted = t.load_json(ROOT / "results" / "t1747", "counts.json")
    return keys, p.designs_of(dl, keys, [counted[k] for k in keys])


def pair_counts(manuscripts):
    return {str(k): len(LagPool(manuscripts, k, perms=0).pairs[0]) for k in LAGS}


def counts(dl, out):
    keys, designs = read_corpus(dl)
    listed = t.load_json(ROOT / "results" / "t1752", "manuscripts.json")["manuscripts"]
    ours, scribes, whole = {}, [], []
    for key, (ms, twins) in zip(keys, designs):
        places = t1747.places_of(ms)
        labels, mixed = block_labels(ms)
        scored = scored_of(ms["pages"], t1736.build(ms, twins))
        own, one = (places, labels, scored), (places, [0] * len(places), scored)
        if scored != p.scored_of(t.load_json(ROOT / "results" / "t1747", "counts.json")[key]["cells"]):
            raise ValueError(f"{key}: scored pages differ from T1747's")
        if len(LagPool([one], 1, perms=0).pairs[0]) != listed[key]["consecutive_pairs"]:
            raise ValueError(f"{key}: lag-one pairs differ from T1752's")
        scribes.append(own)
        whole.append(one)
        runs = [[label, len(list(group))] for label, group in groupby(labels)]
        per_block = [[n, sum(s for s, x in zip(scored, labels) if x == label)]
                     for label, n in sorted(Counter(labels).items())]
        ours[key] = {"block_runs": runs, "pages_and_scored_pages_per_block": per_block,
                     "pages_with_two_scribes_or_works": mixed, "pairs_per_lag": pair_counts([own]),
                     "pairs_per_lag_whole_manuscript": pair_counts([one])}
    t.dump(out, "counts.json", {"manuscripts": ours, "pairs_per_lag": pair_counts(scribes),
                                "pairs_per_lag_whole_manuscript": pair_counts(whole)})


# gates

def pool_of(out, lag=LAG):
    return LagPool([m[1:] for m in committed(out)], lag)


def size(dl, out, part, scratch):
    pool = pool_of(out)
    keys, designs = read_corpus(dl)
    plant = p.planter(designs)
    t.dump(scratch, f"size_{part}.json",
           {"leans": lean_copies(pool, plant, 0.0, SIZE_SEED, p.COPIES, part),
            "independent_z": z_copies(pool, 0.0, IID_SEED, p.COPIES, part, p.PARTS)})


def forecast(out, part, scratch):
    t.dump(scratch, f"forecast_{part}.json",
           {"below_alpha": z_copies(pool_of(out), RHO, FORECAST_SEED, p.COPIES, part, p.PARTS)})


def power(dl, out, part, scratch):
    pool = pool_of(out)
    keys, designs = read_corpus(dl)
    t.dump(scratch, f"power_{part}.json",
           {"below_alpha": lean_copies(pool, p.planter(designs), RHO, POWER_SEED, p.POWER_COPIES, part)})


def merge(step, out, scratch):
    parts = [t.load_json(scratch, f"{step}_{part}.json") for part in range(p.PARTS)]
    total = {k: sum(x[k] for x in parts) for k in parts[0]}
    if step == "size":
        data = {"copies": p.COPIES, "most": p.MOST_FALSE, "below_alpha_page_leans": total["leans"],
                "below_alpha_independent_z": total["independent_z"],
                "pass": total["leans"] <= p.MOST_FALSE and total["independent_z"] <= p.MOST_FALSE}
    elif step == "forecast":
        data = {"copies": p.COPIES, "rho": RHO, "need": p.NEED_COPIES, "below_alpha": total["below_alpha"],
                "pass": total["below_alpha"] >= p.NEED_COPIES}
    else:
        data = {"copies": p.POWER_COPIES, "lean_sd": p.LEAN_SD, "rho": RHO, "below_alpha": total["below_alpha"]}
    t.dump(out, f"{step}.json", data)


def control(out):
    p.gates(out, ("size", "forecast"))
    planted = z_copies(pool_of(out), RHO, CONTROL_SEED, p.DRAWS)
    t.dump(out, "control.json", {"copies": p.DRAWS, "below_alpha": planted, "need": p.NEED_DRAWS,
                                 "pass": planted >= p.NEED_DRAWS})


# score

def reading(manuscripts, z, lag, perms=p.PERMS):
    """The mean product and the block-centered r at one lag, each against the shuffled orders."""
    pool = LagPool(manuscripts, lag, perms)
    out = {"pairs": len(pool.pairs[0])}
    if pool.observed is None:
        return {**out, "mean_product": None, "p": None, "rho": None}
    observed = pool.mean(z)
    hits = pool.hits(z, observed)
    null = sorted(pool.mean(z, g) for g in pool.getters if g)
    out.update(mean_product=observed, hits=hits, p=(1 + hits) / (1 + perms),
               null_median=t.t1663.quantile(null, 50), null_q99=t.t1663.quantile(null, 99),
               null_orders_defined=len(null))
    c = pool.centered(z)
    x, y, _ = pool.observed
    r = t1747.pearson(x(c), y(c))
    shuffled = [v for v in (t1747.pearson(g[0](c), g[1](c)) for g in pool.getters if g) if v is not None]
    if r is None or not shuffled:
        return {**out, "r": r, "rho": None}
    median = statistics.median(shuffled)
    return {**out, "r": r, "r_null_median": median, "rho": r - median,
            "rho_null_q99": t.t1663.quantile(sorted(shuffled), 99) - median}


def curve(manuscripts, z, lags=LAGS, perms=p.PERMS):
    out = {str(k): reading(manuscripts, z, k, perms) for k in lags}
    first, before = out[str(lags[0])]["rho"], None
    for k in lags:
        entry = out[str(k)]
        rho = entry["rho"]
        entry["lag_one_rho_to_the_k"] = first ** k if first is not None else None
        entry["rho_over_previous_lag"] = rho / before if rho is not None and before else None
        before = rho
    return out


def verdict(value):
    return "supported" if value < p.ALPHA else "refuted" if value > p.REFUTE else "mixed"


def z_over(data):
    """One z per page over [(pages, design)], 0 where a page is not scored."""
    out = []
    for pages, design in data:
        cells = t1747.cells_of(design)
        for page, keep in zip(pages, scored_of(pages, design)):
            tokens, o, e, v = cells.get(page["id"], (0, 0, 0.0, 0.0))
            out.append((o - e) / math.sqrt(v) if keep else 0.0)
    return out


def score(dl, out):
    p.gates(out, ("size", "forecast", "control"))
    listed = committed(out)
    keys, designs = read_corpus(dl)
    plain = [(ms["pages"], t1736.build(ms, twins)) for ms, twins in designs]
    manuscripts = [m[1:] for m in listed]
    z = z_over(plain)
    decided = curve(manuscripts, z)
    deciding = decided[str(LAG)]
    herne = [i for i, (ms, _) in enumerate(designs) if ms["language"] == "Middle Dutch"]
    held = [(designs[i][0]["pages"], t1736.build(*designs[i], context=True)) for i in herne]
    held_manuscripts = [(manuscripts[i][0], manuscripts[i][1], scored_of(*d)) for i, d in zip(herne, held)]
    keep = [i for i, k in enumerate(keys) if k != "H1"]
    whole = [(places, [0] * len(places), scored) for places, _, scored in manuscripts]
    side = {
        "per_manuscript": {k: curve([manuscripts[i]], z_over([plain[i]])) for i, k in enumerate(keys)},
        "without_H1": curve([manuscripts[i] for i in keep], z_over([plain[i] for i in keep])),
        "whole_manuscript_blocks": curve(whole, z),
        "herne_scribe_and_work_held": curve(held_manuscripts, z_over(held), lags=(1, 2)),
    }
    got = side["whole_manuscript_blocks"]["1"]["mean_product"]
    if abs(got - T1752_MEAN) > 1e-9:
        raise ValueError(f"whole-manuscript lag-one mean product {got} differs from T1752's {T1752_MEAN}")
    t.dump(out, "score.json", {"lag": LAG, "deciding": deciding, "verdict": verdict(deciding["p"]),
                               "lag_curve": decided, "not_deciding": side})


def check():
    assert p.MOST_HITS == 99
    assert verdict(0.001) == "supported" and verdict(0.01) == "mixed" and verdict(0.0501) == "refuted"
    places = [(i, i) for i in range(5)] + [(9, 9)]
    assert lagged(places, 1) == [(0, 1), (1, 2), (2, 3), (3, 4)] and lagged(places, 2) == [(0, 2), (1, 3), (2, 4)]
    # an opening covering two sides is one page
    assert lagged([(1, 2), (3, 4), (5, 5)], 2) == [(0, 2)]
    ms = {"pages": [{}] * 3, "lines": [(0, [], "a"), (1, [], "b"), (1, [], "a"), (1, [], "a"), (2, [], "b")]}
    assert block_labels(ms) == ([0, 0, 1], 1)
    assert block_labels({"pages": [{}] * 2, "lines": [(0, [])]}) == ([0, 0], 0)
    # no pair and no shuffle crosses a block or a manuscript, and unscored pages drop their pairs
    two = [([(i, i) for i in range(6)], [0, 0, 0, 1, 1, 1], [True] * 6),
           ([(i, i) for i in range(4)], [0] * 4, [True, True, True, False])]
    pool = LagPool(two, 2, perms=50)
    assert pool.pairs == ([0, 3, 6], [2, 5, 8]) and pool.blocks == [[0, 1, 2], [3, 4, 5], [6, 7, 8, 9]]
    block = {i: n for n, pages in enumerate(pool.blocks) for i in pages}
    for x, y, _ in filter(None, pool.getters):
        assert all(block[i] == block[j] and i != j for i, j in zip(x(range(10)), y(range(10))))
    assert pool.centered([1, 2, 3, 4, 5, 6, 1, 2, 3, 9])[:4] == [-1, 0, 1, -1]
    # a step between two blocks is no lag-two likeness, a fading chain is
    one = [([(i, i) for i in range(400)], [0] * 200 + [1] * 200, [True] * 400)]
    rng = random.Random(5)
    step = [rng.gauss(10 if i < 200 else -10, 1) for i in range(400)]
    got = curve(one, step, lags=(1, 2), perms=999)
    assert got["2"]["p"] > 0.01 and abs(got["2"]["rho"]) < 0.15, got["2"]
    fading = curve(one, chain(LagPool(one, 2, perms=0), 0.7, random.Random(6)), lags=(1, 2), perms=999)
    assert fading["2"]["p"] < 0.01 and abs(fading["1"]["rho"] - 0.7) < 0.1, fading["1"]
    assert abs(fading["2"]["rho"] - 0.49) < 0.12 and 0.55 < fading["2"]["rho_over_previous_lag"] < 0.85
    print("check passed")


if __name__ == "__main__":
    phase, *args = sys.argv[1:]
    if phase == "check":
        check()
    elif phase in ("size", "power"):
        {"size": size, "power": power}[phase](args[0], args[1], int(args[2]), args[3])
    elif phase == "forecast":
        forecast(args[0], int(args[1]), args[2])
    else:
        {"counts": counts, "merge": merge, "control": control, "score": score}[phase](*args)
