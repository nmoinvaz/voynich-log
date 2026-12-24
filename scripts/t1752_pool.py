"""T1752: do scribes' consecutive pages lean alike, with the page pairs of all manuscripts pooled?

Method: results/t1752/plan.md.

Usage: t1752_pool.py check
       t1752_pool.py list OUT
       t1752_pool.py size DL OUT PART SCRATCH        then  t1752_pool.py merge size OUT SCRATCH
       t1752_pool.py forecast OUT PART SCRATCH       then  t1752_pool.py merge forecast OUT SCRATCH
       t1752_pool.py control OUT
       t1752_pool.py score DL OUT
       t1752_pool.py power DL OUT PART SCRATCH       then  t1752_pool.py merge power OUT SCRATCH
"""
import hashlib
import math
import random
import sys
from operator import itemgetter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t1747  # noqa: E402

t1736, t = t1747.t1736, t1747.t
ROOT = t.t1731_load.ROOT

PERMS, NULL_SEED = 10000, 1752
FORECAST_SEED, CONTROL_SEED, SIZE_SEED, IID_SEED, POWER_SEED = 17521, 17522, 17523, 17524, 17525
RHO, LEAN_SD, COPIES, NEED_COPIES, MOST_FALSE = 0.3, 0.6, 1000, 970, 20
DRAWS, NEED_DRAWS, POWER_COPIES, FLOOR, MIN_PAGES, PARTS = 20, 18, 200, 5, 10, 2
ALPHA, REFUTE, SLACK, MIN_PAIRS = 0.01, 0.05, 1e-9, 3
# the most orders that may reach the observed with p still below ALPHA
MOST_HITS = math.ceil(ALPHA * (PERMS + 1) - 1) - 1
PINS = {
    "scripts/t1747.py": "c38e2afb511b83a2dc3117829046edd6c236309dd3ed0f5f9ba1db70a979b417",
    "scripts/t1736.py": "97ddb34f81e86467721cecfb4c360e4da6270a9b1059ac0482d8f473d968729a",
    "scripts/t1731.py": "e6b1fa1a1eaea51a0362cb6f468acc0057e604096e94abc4edd33008565eb3b6",
    "scripts/t1731_load.py": "178b61cefb55d442f6027544ca33be233254cff4f5a1029e66dc08b029847373",
    "scripts/t1663.py": "ceb4fcae58b4780503fe58564fdcc441f689fdd8658edc52a8c62537d2ddb137",
    "scripts/t1616_load.py": "af3251f0f4754e93714f0b47597dd0eba4ddc36b23d5ddb4bd7e5ddfadcc58db",
    "scripts/t1616_marks.py": "2e748b5486cefc0c1bed993af49afb431e1ab11ca524325e18234e080f425fb1",
    "results/t1747/counts.json": "2547bf7e33c619216b22fd25529d11098e32ee9e0ec5c35d51857007af5e4652",
    "results/t1747/order.json": "1feeef1d8d178915128470918a24b07ea701344db1a377a0b2dd0a1115b247a3",
    "results/t1736/forecast.json": "7110c210fea2ee0a1dc609346d574dbd83391e7f7231b617f52f5166e34ae85e",
}


def check_pins():
    for name, digest in PINS.items():
        if hashlib.sha256((ROOT / name).read_bytes()).hexdigest() != digest:
            raise SystemExit(f"{name}: unexpected SHA-256")


def scored_of(cells):
    return [c[2] >= FLOOR for c in cells]


def manuscript_of(entry):
    """(places, scored) of a T1747 counts entry."""
    return [tuple(c[1]) for c in entry["cells"]], scored_of(entry["cells"])


class Pool:
    """The pooled consecutive pairs of some manuscripts and their 10,000 page orders.

    Pages are numbered through the manuscripts in turn, and z is one list over those numbers."""

    def __init__(self, manuscripts, perms=PERMS, seed=NULL_SEED):
        base, self.spans, work = 0, [], []
        for places, scored in manuscripts:
            n = len(places)
            self.spans.append((base, n))
            work.append((list(range(base, base + n)), t1747.turns(places), base, scored))
            base += n
        self.size = base
        flags = [s for _, scored in manuscripts for s in scored]

        def pairs():
            a, b = [], []
            for pages, turns, start, _ in work:
                for i, j in turns:
                    u, v = pages[i], pages[j]
                    if flags[u] and flags[v]:
                        a.append(u)
                        b.append(v)
            return a, b

        self.pairs = pairs()
        self.observed = self.getter(*self.pairs)
        self.getters = []
        rng = random.Random(seed)
        for _ in range(perms):
            for pages, *_ in work:
                rng.shuffle(pages)
            self.getters.append(self.getter(*pairs()))

    @staticmethod
    def getter(a, b):
        return (itemgetter(*a), itemgetter(*b), len(a)) if len(a) >= MIN_PAIRS else None

    def mean(self, z, getters=None):
        """The mean product of consecutive pages' z."""
        x, y, n = getters or self.observed
        return math.sumprod(x(z), y(z)) / n

    def hits(self, z, observed, stop=None):
        """Orders with a mean at or above `observed`, counting up to `stop`."""
        out = 0
        for getters in self.getters:
            if getters is None or self.mean(z, getters) >= observed - SLACK:
                out += 1
                if out == stop:
                    break
        return out

    def below_alpha(self, z):
        return self.hits(z, self.mean(z), MOST_HITS + 1) <= MOST_HITS


def series(spans, rho, rng):
    """One AR(1) series per manuscript along all its pages."""
    return [x for _, n in spans for x in t1747.series(n, rho, rng)]


def spans_of(manuscripts):
    base, out = 0, []
    for places, _ in manuscripts:
        out.append((base, len(places)))
        base += len(places)
    return out


# the list of manuscripts

def admitted(counted, order, t1736_forecast):
    """Manuscripts that passed T1736's forecast or have MIN_PAGES scored pages, in T1616's order."""
    out = {}
    for key in order:
        entry = counted[key]
        passed = t1736_forecast[key]["pass"]
        pages = sum(scored_of(entry["cells"])) if entry["order_read"] else 0
        if (passed or pages >= MIN_PAGES) and entry["order_read"]:
            places, scored = manuscript_of(entry)
            pairs = sum(scored[a] and scored[b] for a, b in t1747.turns(places))
            out[key] = {"language": entry["language"], "twins": entry["twins"], "pages": len(places),
                        "scored_pages": pages, "consecutive_pairs": pairs, "passed_T1736": passed,
                        "median_V": sorted(c[3] for c in entry["cells"] if c[2] >= FLOOR)[pages // 2]}
    return out


def list_step(out):
    check_pins()
    chosen = admitted(t.load_json(ROOT / "results" / "t1747", "counts.json"),
                      t.load_json(ROOT / "results" / "t1747", "order.json"),
                      t.load_json(ROOT / "results" / "t1736", "forecast.json"))
    t.dump(out, "manuscripts.json", {"order": list(chosen), "manuscripts": chosen,
                                     "pairs": sum(m["consecutive_pairs"] for m in chosen.values())})


def committed(out):
    """The admitted manuscripts' keys and T1747 counts entries."""
    check_pins()
    keys = t.load_json(out, "manuscripts.json")["order"]
    counted = t.load_json(ROOT / "results" / "t1747", "counts.json")
    return keys, [counted[k] for k in keys]


# planted labels

def designs_of(dl, keys, entries):
    """Each manuscript and its twins, after checking that the corpus gives the committed counts."""
    corpus = t.t1731_load.corpus(dl)
    out = []
    for key, entry in zip(keys, entries):
        ms = corpus[key]
        twins = t.twins_of(ms)
        if t1747.record(ms, twins) != entry:
            raise ValueError(f"{key}: counts differ from the committed file")
        out.append((ms, twins))
    return out


def z_of(pages, design, a_counts):
    """z per page in page order, 0 where a page has under FLOOR tokens."""
    at = {c["page"]: (c["tokens"], a, e, v)
          for c, a, e, v in zip(design["cells"], a_counts, design["E"], design["V"])}
    out = []
    for page in pages:
        tokens, a, e, v = at.get(page["id"], (0, 0, 0.0, 0.0))
        out.append((a - e) / math.sqrt(v) if tokens >= FLOOR else 0.0)
    return out


def planter(manuscripts):
    """A function of (leans, rng) that redeals every manuscript's labels and returns the pooled z."""
    built = []
    for ms, twins in manuscripts:
        design = t1736.build(ms, twins)
        built.append((ms["pages"], design, t.stratum_groups(design)))

    def plant(leans, rng):
        z, base = [], 0
        for pages, design, groups in built:
            z += z_of(pages, design, t.planted(design, groups, leans[base:base + len(pages)], rng))
            base += len(pages)
        return z

    return plant


def lean_copies(pool, plant, rho, seed, copies, part):
    """Copies of this part with p below ALPHA, with page leans of SD LEAN_SD and lag-one rho.

    Each copy has its own generator, so the parts do not depend on each other."""
    below = 0
    for i in range(part, copies, PARTS):
        rng = random.Random(seed * 100000 + i)
        leans = [LEAN_SD * x for x in series(pool.spans, rho, rng)]
        below += pool.below_alpha(plant(leans, rng))
    return below


def z_copies(pool, rho, seed, copies, part=0, parts=1):
    """Copies of this part with p below ALPHA, with z itself an AR(1) series."""
    rng = random.Random(seed)
    below = 0
    for i in range(copies):
        z = series(pool.spans, rho, rng)
        if i % parts == part:
            below += pool.below_alpha(z)
    return below


# gates

def size(dl, out, part, scratch):
    keys, entries = committed(out)
    pool = Pool([manuscript_of(e) for e in entries])
    plant = planter(designs_of(dl, keys, entries))
    t.dump(scratch, f"size_{part}.json",
           {"leans": lean_copies(pool, plant, 0.0, SIZE_SEED, COPIES, part),
            "independent_z": z_copies(pool, 0.0, IID_SEED, COPIES, part, PARTS)})


def forecast(out, part, scratch):
    keys, entries = committed(out)
    pool = Pool([manuscript_of(e) for e in entries])
    t.dump(scratch, f"forecast_{part}.json",
           {"below_alpha": z_copies(pool, RHO, FORECAST_SEED, COPIES, part, PARTS)})


def power(dl, out, part, scratch):
    keys, entries = committed(out)
    pool = Pool([manuscript_of(e) for e in entries])
    plant = planter(designs_of(dl, keys, entries))
    t.dump(scratch, f"power_{part}.json",
           {"below_alpha": lean_copies(pool, plant, RHO, POWER_SEED, POWER_COPIES, part)})


def merge(step, out, scratch):
    parts = [t.load_json(scratch, f"{step}_{part}.json") for part in range(PARTS)]
    total = {k: sum(p[k] for p in parts) for k in parts[0]}
    if step == "size":
        data = {"copies": COPIES, "most": MOST_FALSE, "below_alpha_page_leans": total["leans"],
                "below_alpha_independent_z": total["independent_z"],
                "pass": total["leans"] <= MOST_FALSE and total["independent_z"] <= MOST_FALSE}
    elif step == "forecast":
        data = {"copies": COPIES, "need": NEED_COPIES, "below_alpha": total["below_alpha"],
                "pass": total["below_alpha"] >= NEED_COPIES}
    else:
        data = {"copies": POWER_COPIES, "lean_sd": LEAN_SD, "rho": RHO, "below_alpha": total["below_alpha"]}
    t.dump(out, f"{step}.json", data)


def gates(out, names):
    for name in names:
        if not t.load_json(out, f"{name}.json")["pass"]:
            raise SystemExit(f"{name} missed its bar, so nothing more is run")


def control(out):
    gates(out, ("size", "forecast"))
    keys, entries = committed(out)
    pool = Pool([manuscript_of(e) for e in entries])
    planted = z_copies(pool, RHO, CONTROL_SEED, DRAWS)
    t.dump(out, "control.json", {"copies": DRAWS, "below_alpha": planted, "need": NEED_DRAWS,
                                 "pass": planted >= NEED_DRAWS})


# score

def reading(data, floor=FLOOR):
    """The pooled mean product of [(places, pages, design)] against its page orders."""
    manuscripts, z = [], []
    for places, pages, design in data:
        cells = t1747.cells_of(design)
        scored = []
        for page in pages:
            tokens, o, e, v = cells.get(page["id"], (0, 0, 0.0, 0.0))
            keep = (tokens >= floor and v > 0) if floor else v >= 2
            scored.append(keep)
            z.append((o - e) / math.sqrt(v) if keep else 0.0)
        manuscripts.append((places, scored))
    pool = Pool(manuscripts)
    out = {"scored_pages": sum(sum(s) for _, s in manuscripts), "consecutive_pairs": len(pool.pairs[0])}
    if pool.observed is None:
        return {**out, "mean_product": None, "p": None}
    observed = pool.mean(z)
    hits = pool.hits(z, observed)
    null = sorted(pool.mean(z, g) for g in pool.getters if g)
    a, b = pool.pairs
    r = t1747.pearson([z[i] for i in a], [z[i] for i in b])
    return {**out, "mean_product": observed, "r": r, "hits": hits, "p": (1 + hits) / (1 + PERMS),
            "null_median": t.t1663.quantile(null, 50), "null_q95": t.t1663.quantile(null, 95),
            "null_q99": t.t1663.quantile(null, 99), "null_orders_defined": len(null),
            "sum_of_products": observed * len(a)}


def verdict(p):
    return "supported" if p < ALPHA else "refuted" if p > REFUTE else "mixed"


def score(dl, out):
    gates(out, ("size", "forecast", "control"))
    keys, entries = committed(out)
    manuscripts = dict(zip(keys, designs_of(dl, keys, entries)))
    herne = [k for k in keys if manuscripts[k][0]["language"] == "Middle Dutch"]

    def data(chosen, **options):
        return [(t1747.places_of(manuscripts[k][0]), manuscripts[k][0]["pages"],
                 t1736.build(*manuscripts[k], **options)) for k in chosen]

    plain = data(keys)
    deciding = reading(plain)
    side = {
        "per_manuscript": {k: reading([d]) for k, d in zip(keys, plain)},
        "without_one_manuscript": {k: reading(plain[:i] + plain[i + 1:]) for i, k in enumerate(keys)},
        "herne_only": reading(data(herne)),
        "herne_scribe_and_work_held": reading(data(herne, context=True)),
        "herne_scribe_and_work_held_without_H1": reading(data([k for k in herne if k != "H1"], context=True)),
        "herne_hand_made_pages": reading(data(herne, gt=True)),
        "herne_htr_pages": reading(data(herne, gt=False)),
        "V_floor_2": reading(plain, floor=None),
    }
    total = deciding["sum_of_products"]
    side["share_of_sum_of_products"] = {
        k: v["sum_of_products"] / total for k, v in side["per_manuscript"].items() if v["p"] is not None}
    t.dump(out, "score.json", {"deciding": deciding, "verdict": verdict(deciding["p"]),
                               "not_deciding": side, "voynich_T1701_IT2a": t1747.VOYNICH})


def check():
    assert MOST_HITS == 99 and (1 + MOST_HITS) / (1 + PERMS) < ALPHA <= (2 + MOST_HITS) / (1 + PERMS)
    assert verdict(0.001) == "supported" and verdict(0.01) == "mixed" and verdict(0.05) == "mixed"
    assert verdict(0.0501) == "refuted"
    folios = [(i, i) for i in range(4)]
    pool = Pool([(folios, [True] * 4), (folios[:3], [True, True, False])], perms=50)
    assert pool.spans == [(0, 4), (4, 3)] and pool.pairs == ([0, 1, 2, 4], [1, 2, 3, 5])
    z = [1, 2, 3, 4, 5, 6, 7]
    assert pool.mean(z) == (2 + 6 + 12 + 30) / 4
    # a shuffle never pairs pages of two manuscripts
    for x, y, n in filter(None, pool.getters):
        assert all((i < 4) == (j < 4) and i != j for i, j in zip(x(range(7)), y(range(7)))) and n == len(x(z))
    counted = {"A": {"order_read": True, "language": "l", "twins": 2,
                     "cells": [[str(i), [i, i], 6 if i < 9 else 0, 1.0] for i in range(10)]},
               "B": {"order_read": True, "language": "l", "twins": 2,
                     "cells": [[str(i), [i, i], 6, 1.0] for i in range(4)]}}
    passed = {"A": {"pass": False}, "B": {"pass": True}}
    assert list(admitted(counted, ["A", "B"], passed)) == ["B"]
    # labels to z to the pooled test: the abbreviated count drifts slowly over 30 pages
    ones = [4, 5, 6, 8, 9, 11, 12, 14, 15, 16]
    lines, rows = [], []
    for page, k in enumerate(ones + ones[::-1] + ones):
        for i in range(20):
            middle = ("dē", True, "de") if i < k else ("de", False, None)
            lines.append((page, [("x", False, None), middle, ("y", False, None), ("x", False, None)],
                          ("s", "w")))
        rows.append({"id": f"H/{page // 2 + 1}{'rv'[page % 2]}/i", "gt": True})
    ms = {"language": "Middle Dutch", "pages": rows, "lines": lines, "stats": {}}
    twins = t.twins_of(ms)
    design = t1736.build(ms, twins)
    got = reading([(t1747.places_of(ms), rows, design)])
    assert got["consecutive_pairs"] == 29 and got["mean_product"] > 1 and got["p"] < ALPHA
    assert z_of(rows, design, design["observed"])[0] < 0 < z_of(rows, design, design["observed"])[9]
    plant = planter([(ms, twins), (ms, twins)])
    flat = plant([0.0] * 60, random.Random(1))
    assert len(flat) == 60 and abs(sum(flat[:30]) / 30) < 0.5
    assert max(map(abs, plant([3.0] * 30 + [-3.0] * 30, random.Random(1))[:30])) < 4
    two = Pool([(t1747.places_of(ms), [True] * 30)], perms=2000)
    rng = random.Random(3)
    false = [two.hits(x, two.mean(x)) <= 99 for x in (series(two.spans, 0.0, rng) for _ in range(100))]
    assert sum(false) <= 12, sum(false)
    print("check passed")


if __name__ == "__main__":
    phase, *args = sys.argv[1:]
    if phase == "check":
        check()
    elif phase == "list":
        list_step(args[0])
    elif phase in ("size", "power"):
        {"size": size, "power": power}[phase](args[0], args[1], int(args[2]), args[3])
    elif phase == "forecast":
        forecast(args[0], int(args[1]), args[2])
    elif phase == "merge":
        merge(*args)
    else:
        {"control": control, "score": score}[phase](*args)
