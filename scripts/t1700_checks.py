"""T1700: rerun under the reviewed code's conventions and compare every number. Run after the blind push.

usage: t1700_checks.py <dl> <repo> <outdir>

Conventions taken from the target: permutations deal only the scores of entered pages; language blocks
are shuffled in sorted order; strata are walked in sorted key order; a page shift is drawn for every
page with any locus, also when its SD is 0.
"""
import csv, hashlib, json, math, random, sys
from collections import Counter
from fractions import Fraction
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t1700 as T

SHA = {"IT2a": "7f27a8b0", "GC2a": "b09570cb", "ZL3b": "bf5b6d4a"}


class Model(T.Model):
    def __init__(self, toks, pages):
        super().__init__(sorted(toks, key=lambda t: (t[1], t[2], t[3], t[4])))
        order = {g: i for i, g in enumerate(pages)}
        self.pages = sorted(self.pages, key=order.get)
        self.all_pages = pages
        self.entered = sorted(self.entered, key=order.get)
        self.have = {p: sorted(v, key=order.get) for p, v in self.have.items()}
        self.strata.sort(key=lambda s: 0)
        ent = set(self.entered)
        self.have = {p: [g for g in v if g in ent] for p, v in self.have.items()}


class SortedDict(dict):
    def values(self):
        return [self[k] for k in sorted(self)]


class Null(T.Null):
    def __init__(self, m, lang=None):
        plain, T.defaultdict = T.defaultdict, lambda f: Blocks()
        try:
            super().__init__(m, pool="all", lang=lang)
        finally:
            T.defaultdict = plain


class Blocks(SortedDict):
    def __missing__(self, k):
        self[k] = []
        return self[k]


def copy_O(m, rng, sd, both=False):
    n = len(m.all_pages)
    theta = [rng.gauss(0, sd) for _ in range(n)]
    tilt = {p: theta for p in T.PAIRS}
    if both:
        tilt = {p: [s + rng.gauss(0, sd) for s in theta] for p in T.PAIRS}
    at = {g: i for i, g in enumerate(m.all_pages)}
    O, rand = Counter(), rng.random
    for p, pgs, lab in m.strata:
        N, K = len(pgs), sum(lab)
        if K == 0 or K == N:
            if K:
                for g in pgs:
                    O[g, p] += 1
            continue
        pr = []
        for g in pgs:
            o = K / (N - K) * math.exp(tilt[p][at[g]])
            pr.append(o / (1 + o))
        while True:
            hits = [g for g, q in zip(pgs, pr) if rand() < q]
            if len(hits) == K:
                break
        for g in hits:
            O[g, p] += 1
    return O


def copies(m, null, seed, n, sd, both=False):
    rng = random.Random(seed)
    means, passed = [], 0
    for _ in range(n):
        _, mean, _, hit = null.test(m.z(copy_O(m, rng, sd, both)), stop=100)
        passed += hit <= 99
        means.append(mean)
    means.sort()
    return dict(p_below_01=passed, mean_r_min=means[0], mean_r_median=means[(n - 1) // 2], mean_r_max=means[-1])


def null_summary(m, z, null):
    """Null mean, 95th and 99th percentile per pair and of the mean."""
    r = null.observed(z)[0]
    v = null.values(z)
    cols = [[], [], [], []]
    for perm in null.perms:
        q = [T.pearson(perm[k][0](v[a]), perm[k][1](v[b])) for k, (a, b) in enumerate(T.COMBOS)]
        for k in range(3):
            cols[k].append(q[k])
        cols[3].append(math.fsum(q) / 3)
    out = []
    for c in cols:
        s = sorted(c)
        out.append((math.fsum(c) / len(c), s[math.ceil(len(s) * 95 / 100) - 1], s[math.ceil(len(s) * 99 / 100) - 1]))
    return out


def pages_of(dl, name):
    out = []
    for raw in open(dl / "ivtff" / name, encoding="utf-8"):
        m = T.LOCUS.match(raw.rstrip("\n"))
        if m:
            out.append(m[1])
    return list(dict.fromkeys(out))


def main():
    dl, repo, out = map(Path, sys.argv[1:4])
    for name, head in SHA.items():
        got = hashlib.sha256((dl / "ivtff" / f"{name}-n.txt").read_bytes()).hexdigest()
        assert got.startswith(head), name
    tgt_dir = repo / "results/t1680"
    J = lambda rel: json.loads((tgt_dir / rel).read_text())
    table = json.loads((repo / "results/t442/t442b_tables.json").read_text())["GC"]
    twins = T.twin_lists(T.load(dl, "GC2a-n.txt", table)[1])
    rows = []

    def add(name, deciding, target, yours, tol="exact", match=None):
        if match is None:
            match = target == yours
        rows.append((name, "yes" if deciding else "no", target, yours, tol, "yes" if match else "no"))

    def num(name, deciding, target, yours):
        add(name, deciding, f"{target:.6g}", f"{yours:.6g}", "6 digits", math.isclose(target, yours, rel_tol=1e-9, abs_tol=1e-12))

    def draw(name, deciding, ht, nt, ho, no, share=False):
        a, b = ht / nt, ho / no
        if a in (0, 1) or b in (0, 1) or min(a, b) <= 1 / (min(nt, no) + 1):
            a = b = (ht + ho + 1) / (nt + no + 2)
        tol = 4 * math.sqrt(a * (1 - a) / nt + b * (1 - b) / no) * no + .5
        add(name, deciding, ht, ho, f"{tol:.1f}", abs(ht - ho) <= tol)

    premise = J("premise.json")
    for name in ("IT2a", "ZL3b"):
        meta, lines = T.load(dl, name + "-n.txt")
        pages = pages_of(dl, name + "-n.txt")
        kept = T.tokens(meta, lines, twins, None)
        kc = Counter(t[2] for t in kept)
        for p in T.PAIRS:
            add(f"{name} tokens, shared kept, {p}", False, premise[name]["tokens_per_pair_shared_kept"][p], kc[p])
        for order, sub in (("named", ""), ("count", "count_order/")):
            deciding = name == "IT2a" and order == "named"
            tag = f"{name} {order}"
            res, cells = J(f"{sub}result_{name}.json"), J(f"{sub}cells_{name}.json")
            m = Model(T.tokens(meta, lines, twins, T.ORDERS[order]), pages)
            z = m.z(m.observed())
            null = Null(m)
            s = T.summary(m, z, null)
            tc = Counter(t[2] for t in T.tokens(meta, lines, twins, T.ORDERS[order]))
            for p in T.PAIRS:
                add(f"{tag} tokens counted {p}", False, cells["dropped"]["tokens_counted"][p], tc[p])
                add(f"{tag} entered cells {p}", False, cells["cells_per_pair"][p], len(m.have[p]))
                add(f"{tag} pages with a score {p}", False, cells["dropped"]["pages"]["pages_with_a_score"][p],
                    len(Model.__mro__[1](T.tokens(meta, lines, twins, T.ORDERS[order])).have[p]))
            add(f"{tag} entered pages", False, cells["pages"], len(m.entered))
            add(f"{tag} tokens in strata", False, cells["tokens_in_strata"], sum(tc.values()))
            stored = {(c["page"], c["pair"]): c for c in J(f"{sub}cells_{name}.json")["cells"]}
            mine = {(g, p): m.V[g, p] for p in T.PAIRS for g in m.have[p]}
            add(f"{tag} cell V, {len(stored)} cells", False, len(stored),
                sum(k in mine and math.isclose(float(mine[k]), c["V"], rel_tol=1e-12) for k, c in stored.items()))
            sc = {(c["page"], c["pair"]): c["z"] for c in J(f"{sub}scores_{name}.json")["scores"]}
            add(f"{tag} page scores within 1e-9", deciding, len(sc),
                sum(k in z and abs(z[k] - v) < 1e-9 for k, v in sc.items()), "count of equal",
                len(sc) == sum(map(len, m.have.values())) and all(k in z and abs(z[k] - v) < 1e-9 for k, v in sc.items()))
            ns = null_summary(m, z, null)
            keys = ("ch o", "ch t", "o t")
            for k, key in enumerate(keys):
                a = res["all"][key]
                dec = deciding
                add(f"{tag} pages {key}", dec, a["pages"], s["pages"][k])
                num(f"{tag} r {key}", dec, a["r"], s["r"][k])
                draw(f"{tag} permutations at or above, {key}", False, a["hits"], 10000, round(s["p_each"][k] * 10001) - 1, 10000)
                add(f"{tag} same sign {key}", False, J(f"{sub}agreement_{name}.json")[key]["all"]["agree"], s["same"][k])
            num(f"{tag} mean r", deciding, res["all"]["mean"]["r"], s["mean"])
            num(f"{tag} p of mean r", deciding, res["all"]["mean"]["p"], s["p"])
            add(f"{tag} call", deciding, res["verdict"], "supported" if s["p"] < .01 else "refuted" if s["p"] > .05 else "mixed")
            draw(f"{tag} permutations at or above, mean", deciding, res["all"]["mean"]["hits"], 10000, s["hits"], 10000)
            for k, key in enumerate(keys + ("mean",)):
                for i, field in enumerate(("null_mean", "null_q95", "null_q99")):
                    num(f"{tag} {field} {key}", False, res["all"][key][field], ns[k][i])
            add(f"{tag} all-three pages", False, res["agreement"]["all"]["pages"], s["all3"])
            add(f"{tag} all-three same sign", False, res["agreement"]["all"]["agree"], s["same3"])
            b = T.summary(m, z, Null(m, lang="B"))
            tb = res["languages"]["B"]
            for k, key in enumerate(keys):
                add(f"{tag} Currier B pages {key}", False, tb[key]["pages"], b["pages"][k])
                num(f"{tag} Currier B r {key}", False, tb[key]["r"], b["r"][k])
                draw(f"{tag} Currier B at or above, {key}", False, tb[key]["hits"], 10000, round(b["p_each"][k] * 10001) - 1, 10000)
            num(f"{tag} Currier B mean r", False, tb["mean"]["r"], b["mean"])
            draw(f"{tag} Currier B at or above, mean", False, tb["mean"]["hits"], 10000, b["hits"], 10000)
            for k, c in enumerate(T.COMBOS):
                key = keys[k]
                add(f"{tag} Currier A shared pages {key}", False,
                    res["languages"]["A"]["too_few_shared_pages"][key], len(m.shared(*c, lang="A")))
            fm = Model(T.tokens(meta, lines, twins, T.ORDERS[order], fine=True), pages)
            fz = fm.z(fm.observed())
            f = T.summary(fm, fz, Null(fm))
            tf = res["section_hand_not_deciding"]
            for k, key in enumerate(keys):
                add(f"{tag} section+hand pages {key}", False, tf[key]["pages"], f["pages"][k])
                num(f"{tag} section+hand r {key}", False, tf[key]["r"], f["r"][k])
                draw(f"{tag} section+hand at or above, {key}", False, tf[key]["hits"], 10000, round(f["p_each"][k] * 10001) - 1, 10000)
            num(f"{tag} section+hand mean r", False, tf["mean"]["r"], f["mean"])
            draw(f"{tag} section+hand at or above, mean", False, tf["mean"]["hits"], 10000, f["hits"], 10000)

            fc, ctl = J(f"{sub}forecast_{name}.json"), J(f"{sub}control_{name}.json")
            arms = [("forecast", fc, 16801, 1000, .6, False, deciding),
                    ("control", ctl["positive"], 16802, 20, .6, False, deciding),
                    ("null arm", ctl["null_arm_not_deciding"], 16803, 20, 0.0, False, deciding),
                    ("both arm", res["both_arm_not_deciding"], 16804, 200, .6, True, False)]
            for label, t, seed, n, sd, both, dec in arms:
                g = copies(m, null, seed, n, sd, both)
                draw(f"{tag} {label}, copies of {n} with p below .01", dec, t["p_below_01"], n, g["p_below_01"], n)
                for field in ("mean_r_min", "mean_r_median", "mean_r_max"):
                    num(f"{tag} {label} {field}", False, t[field], g[field])
            print(tag, "done", flush=True)

    with open(out / "checks.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(("number", "deciding", "target", "yours", "tolerance", "match"))
        w.writerows(rows)
    bad = [r for r in rows if r[5] == "no"]
    print(len(rows), "numbers,", sum(r[1] == "yes" for r in rows), "deciding,", len(bad), "mismatches")
    for r in bad:
        print(r)


if __name__ == "__main__":
    main()
