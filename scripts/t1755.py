"""T1755: do two disjoint sets of a scribe's abbreviable words lean together on a page?

Method: results/t1755/plan.md.

Usage: t1755.py check
       t1755.py counts DL OUT
       t1755.py size|forecast DL OUT PART SCRATCH   then  t1755.py merge size|forecast OUT SCRATCH
       t1755.py control DL OUT
       t1755.py score DL OUT
"""
import hashlib
import math
import random
import sys
from operator import itemgetter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t1752_pool as prior  # noqa: E402

t1747, t1736, t = prior.t1747, prior.t1736, prior.t
ROOT = prior.ROOT

PERMS, NULL_SEED = 10000, 1755
FORECAST_SEED, CONTROL_SEED, SIZE_SEED = 17551, 17552, 17553
RHO, LEAN_SD, COPIES, NEED_COPIES, MOST_FALSE, DRAWS, NEED_DRAWS = 0.3, 0.6, 1000, 970, 20, 20, 18
MIN_TOKENS, PARTS, ALPHA, REFUTE, SLACK = 3, 2, 0.01, 0.05, 1e-9
# the most orders that may reach the observed with p still below ALPHA
MOST_HITS = math.ceil(ALPHA * (PERMS + 1) - 1) - 1
VOYNICH = {"T1712_IT2a_run_length_twins_mean_product": 1.042, "T1712_GC2a_mean_product": 0.932,
           "T1716_IT2a_glyph_pair_twins_mean_product": 0.413, "T1716_GC2a_mean_product": 0.411}
PINS = {
    "scripts/t1752_pool.py": "95c69698211e4f831acef1537388de228152adc20d8c8b145bac37718bcd533c",
    "results/t1752/manuscripts.json": "a2147ec5b742b71add0e1fcf566b21c40315b4c46379dd105c22a4927d9352d3",
}


def check_pins():
    prior.check_pins()
    for name, digest in PINS.items():
        if hashlib.sha256((ROOT / name).read_bytes()).hexdigest() != digest:
            raise SystemExit(f"{name}: unexpected SHA-256")


def split(twins):
    """The twins in two sets by odd and even rank of their mid-line token count."""
    ranked = sorted(twins, key=lambda w: (-sum(twins[w]), w))
    return [{w: twins[w] for w in ranked[start::2]} for start in (0, 1)]


def contexts(ms):
    """(scribe, work) of each page, () where the manuscript records neither."""
    out = [None] * len(ms["pages"])
    for line in ms["lines"]:
        page, context = line[0], line[2] if len(line) > 2 else ()
        if out[page] not in (None, context):
            raise ValueError("a page has two scribes or works")
        out[page] = context
    return [c or () for c in out]


class Unit:
    """One manuscript: a page cell per set, and the pages where both sets have enough tokens.

    `held` takes each twin's share within scribe and work, and `null_held` shuffles within them."""

    def __init__(self, key, ms, held=True, null_held=True, gt=None):
        self.key, self.pages = key, len(ms["pages"])
        self.sets = split(t.twins_of(ms))
        herne = ms["language"] == "Middle Dutch"
        self.designs = [t1736.build(ms, s, context=held and herne, gt=gt) for s in self.sets]
        self.strata = [t.stratum_groups(d) for d in self.designs]
        at = [{c["page"]: i for i, c in enumerate(d["cells"])} for d in self.designs]
        where = contexts(ms)
        self.cells, self.groups, self.rows = [[], []], [], []
        for number, page in enumerate(ms["pages"]):
            found = [a.get(page["id"]) for a in at]
            if None in found or any(d["cells"][c]["tokens"] < MIN_TOKENS
                                    for d, c in zip(self.designs, found)):
                continue
            for s in (0, 1):
                self.cells[s].append(found[s])
            self.groups.append((key, *(where[number] if null_held else ())))
            self.rows.append([page["id"], " | ".join(where[number]),
                              *(x for d, c in zip(self.designs, found)
                                for x in (d["cells"][c]["tokens"], d["cells"][c]["V"]))])

    def z(self, s, counts):
        d = self.designs[s]
        return [(counts[c] - d["E"][c]) / math.sqrt(d["V"][c]) for c in self.cells[s]]


def observed_z(units):
    """[z1, z2] over the units' scored pages."""
    return [[x for u in units for x in u.z(s, u.designs[s]["observed"])] for s in (0, 1)]


def planted_z(units, rho, rng):
    """[z1, z2] after each page draws one lean per set, the two correlating at rho."""
    out = [[], []]
    step = math.sqrt(1 - rho * rho)
    for u in units:
        first = [rng.gauss(0, 1) for _ in range(u.pages)]
        second = [rho * x + step * rng.gauss(0, 1) for x in first]
        for s, leans in enumerate((first, second)):
            counts = t.planted(u.designs[s], u.strata[s], [LEAN_SD * x for x in leans], rng)
            out[s] += u.z(s, counts)
    return out


class Test:
    """The mean of z1 x z2 over pages, against set 2's page z permuted within each group."""

    def __init__(self, units, perms=PERMS, seed=NULL_SEED):
        groups = [g for u in units for g in u.groups]
        self.n = len(groups)
        members = {}
        for i, g in enumerate(groups):
            members.setdefault(g, []).append(i)
        self.group_sizes = {" | ".join(g): len(ids) for g, ids in members.items()}
        self.getters = []
        if self.n < 2:
            return
        rng = random.Random(seed)
        shuffled = [(ids, list(ids)) for ids in members.values()]
        order = [0] * self.n
        for _ in range(perms):
            for ids, drawn in shuffled:
                rng.shuffle(drawn)
                for i, j in zip(ids, drawn):
                    order[i] = j
            self.getters.append(itemgetter(*order))

    def mean(self, z1, z2):
        return math.sumprod(z1, z2) / self.n

    def hits(self, z1, z2, observed, stop=None):
        """Orders with a mean at or above `observed`, counting up to `stop`."""
        out, least = 0, (observed - SLACK) * self.n
        for getter in self.getters:
            if math.sumprod(z1, getter(z2)) >= least:
                out += 1
                if out == stop:
                    break
        return out

    def below_alpha(self, z1, z2):
        return self.hits(z1, z2, self.mean(z1, z2), MOST_HITS + 1) <= MOST_HITS


def copies_below(test, units, rho, seed, numbers):
    """Planted copies with p below ALPHA. Each copy has its own generator."""
    return sum(test.below_alpha(*planted_z(units, rho, random.Random(seed * 100000 + i))) for i in numbers)


# data

def corpus_of(dl):
    """T1752's manuscripts and their corpus entries, checked against T1747's committed counts."""
    check_pins()
    keys, entries = prior.committed(ROOT / "results" / "t1752")
    return {k: ms for k, (ms, _) in zip(keys, prior.designs_of(dl, keys, entries))}


def set_record(ms):
    return {f"set{s + 1}": [[w, f, a] for w, (f, a) in chosen.items()]
            for s, chosen in enumerate(split(t.twins_of(ms)))}


def page_record(unit):
    return {"pages": unit.pages, "scored_pages": len(unit.rows), "groups": Test([unit], perms=0).group_sizes,
            "cells": unit.rows}


def committed_units(dl, out):
    """The deciding units, after checking that they give the committed sets and page counts."""
    manuscripts = corpus_of(dl)
    sets, pages = t.load_json(out, "sets.json"), t.load_json(out, "pages.json")
    units = [Unit(k, ms) for k, ms in manuscripts.items()]
    for u in units:
        if set_record(manuscripts[u.key]) != sets[u.key] or page_record(u) != pages[u.key]:
            raise ValueError(f"{u.key}: counts differ from the committed files")
    return manuscripts, units


def counts(dl, out):
    manuscripts = corpus_of(dl)
    t.dump(out, "sets.json", {k: set_record(ms) for k, ms in manuscripts.items()})
    t.dump(out, "pages.json", {k: page_record(Unit(k, ms)) for k, ms in manuscripts.items()})


# gates

def gate(step, dl, out, part, scratch):
    _, units = committed_units(dl, out)
    rho, seed = {"size": (0.0, SIZE_SEED), "forecast": (RHO, FORECAST_SEED)}[step]
    t.dump(scratch, f"{step}_{part}.json",
           {"below_alpha": copies_below(Test(units), units, rho, seed, range(part, COPIES, PARTS))})


def merge(step, out, scratch):
    below = sum(t.load_json(scratch, f"{step}_{part}.json")["below_alpha"] for part in range(PARTS))
    if step == "size":
        data = {"copies": COPIES, "rho": 0.0, "lean_sd": LEAN_SD, "below_alpha": below, "most": MOST_FALSE,
                "pass": below <= MOST_FALSE}
    else:
        data = {"copies": COPIES, "rho": RHO, "lean_sd": LEAN_SD, "below_alpha": below, "need": NEED_COPIES,
                "pass": below >= NEED_COPIES}
    t.dump(out, f"{step}.json", data)


def control(dl, out):
    prior.gates(out, ("size", "forecast"))
    _, units = committed_units(dl, out)
    below = copies_below(Test(units), units, RHO, CONTROL_SEED, range(DRAWS))
    t.dump(out, "control.json", {"copies": DRAWS, "rho": RHO, "below_alpha": below, "need": NEED_DRAWS,
                                 "pass": below >= NEED_DRAWS})


# score

def reading(units):
    test = Test(units)
    out = {"pages": test.n}
    if test.n < 2:
        return {**out, "mean_product": None, "p": None}
    z1, z2 = observed_z(units)
    observed = test.mean(z1, z2)
    hits = test.hits(z1, z2, observed)
    null = sorted(test.mean(z1, getter(z2)) for getter in test.getters)
    return {**out, "mean_product": observed, "r": t1747.pearson(z1, z2), "hits": hits,
            "p": (1 + hits) / (1 + PERMS), "null_mean": math.fsum(null) / len(null),
            "null_median": t.t1663.quantile(null, 50), "null_q95": t.t1663.quantile(null, 95),
            "null_q99": t.t1663.quantile(null, 99), "null_max": null[-1],
            "sum_of_products": observed * test.n}


def verdict(p):
    return "supported" if p < ALPHA else "refuted" if p > REFUTE else "mixed"


def score(dl, out):
    prior.gates(out, ("size", "forecast", "control"))
    manuscripts, units = committed_units(dl, out)
    herne = [k for k, ms in manuscripts.items() if ms["language"] == "Middle Dutch"]

    def build(chosen, **options):
        return [Unit(k, manuscripts[k], **options) for k in chosen]

    deciding = reading(units)
    side = {
        "per_manuscript": {u.key: reading([u]) for u in units},
        "without_H1": reading([u for u in units if u.key != "H1"]),
        "manuscript_only": reading(build(manuscripts, held=False, null_held=False)),
        "manuscript_shares_null_held": reading(build(manuscripts, held=False)),
        "herne_hand_made_pages": reading(build(herne, gt=True)),
        "herne_htr_pages": reading(build(herne, gt=False)),
    }
    side["share_of_sum_of_products"] = {
        k: v["sum_of_products"] / deciding["sum_of_products"]
        for k, v in side["per_manuscript"].items() if v["p"] is not None}
    t.dump(out, "score.json", {"deciding": deciding, "verdict": verdict(deciding["p"]),
                               "not_deciding": side, "voynich": VOYNICH})


# self-test on made-up pages

def made_up(rng, tie, blocks=False):
    """A Herne-like manuscript of 120 pages in two scribe blocks, with four twins of 12 tokens a page.

    `tie` makes both sets share one page lean. `blocks` moves both sets up in the second block."""
    words = ["an", "de", "en", "in"]
    lines, pages = [], []
    for page in range(120):
        context = ("s1" if page < 60 else "s2", "w")
        lean = rng.gauss(0, 1)
        leans = [lean, lean if tie else rng.gauss(0, 1)]
        for rank, word in enumerate(words):
            x = leans[rank % 2] + (1.5 if blocks and page >= 60 else 0)
            for _ in range(12 + (page % 7) * 4):
                if rng.random() < 1 / (1 + math.exp(-x)):
                    middle = (word[0] + "̄", True, word)
                else:
                    middle = (word, False, None)
                lines.append((page, [("x", False, None), middle, ("y", False, None), ("x", False, None)],
                              context))
        pages.append({"id": f"H/{page // 2 + 1}{'rv'[page % 2]}/i", "gt": page % 2 == 0})
    return {"language": "Middle Dutch", "pages": pages, "lines": lines, "stats": {}}


def check():
    assert MOST_HITS == 99 and (1 + MOST_HITS) / (1 + PERMS) < ALPHA <= (2 + MOST_HITS) / (1 + PERMS)
    assert verdict(0.001) == "supported" and verdict(0.01) == "mixed" and verdict(0.0501) == "refuted"
    twins = {"a": (5, 5), "b": (20, 20), "c": (30, 30), "d": (10, 10), "e": (5, 5)}
    assert [list(s) for s in split(twins)] == [["c", "d", "e"], ["b", "a"]]

    tied = Unit("H", made_up(random.Random(1), tie=True))
    assert [list(s) for s in tied.sets] == [["an", "en"], ["de", "in"]]
    assert len(tied.groups) == 120 and set(tied.groups) == {("H", "s1", "w"), ("H", "s2", "w")}
    got = reading([tied])
    assert got["pages"] == 120 and got["mean_product"] > 1 and got["p"] < ALPHA

    loose = made_up(random.Random(2), tie=False, blocks=True)
    held = Unit("H", loose)
    z1, z2 = observed_z([held])
    # shares held within scribe and work leave no block offset
    assert abs(sum(z1[60:]) / 60) < 0.6 and abs(sum(z2[60:]) / 60) < 0.6
    z1, z2 = observed_z([Unit("H", loose, held=False)])
    assert sum(z1[60:]) / 60 > 1.5 and sum(z2[60:]) / 60 > 1.5
    assert reading([held])["p"] > ALPHA

    test = Test([held], perms=200)
    for getter in test.getters:
        order = getter(list(range(120)))
        assert sorted(order) == list(range(120)) and all((i < 60) == (j < 60) for i, j in enumerate(order))
    wide = Test([held], perms=2000)
    false = sum(wide.hits(*z, wide.mean(*z)) <= 19 for z in
                (planted_z([held], 0.0, random.Random(i)) for i in range(100)))
    assert false <= 5, false
    true = copies_below(Test([held]), [held], 0.6, 1, range(10))
    assert true >= 9, true
    print("check passed")


if __name__ == "__main__":
    phase, *args = sys.argv[1:]
    if phase == "check":
        check()
    elif phase in ("size", "forecast"):
        gate(phase, args[0], args[1], int(args[2]), args[3])
    else:
        {"counts": counts, "merge": merge, "control": control, "score": score}[phase](*args)
